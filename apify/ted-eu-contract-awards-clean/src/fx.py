"""EUR conversion of non-EUR award values with the ECB euro reference rate of the award day.

Rules
- Rate = ECB reference rate, units of the foreign currency for 1 EUR (series EXR.D.<CUR>.EUR.SP00.A).
  EUR value = original value / rate.
- Reference day = award date (contract conclusion date, BT-1451). If the notice has no award date, the
  publication date is used and the row is flagged fx_date_is_publication_date.
- If there is no rate on that day (weekend, TARGET holiday), the last previous day with a rate is used.
  A gap longer than max_gap_days (default 7) is not used: the EUR value stays null.
- Nothing is guessed: unknown currency, missing rate or API failure leaves the EUR value null and adds a flag.
- Cache: one JSON file per currency under cache_dir (default: env ABORINGBOT_FX_CACHE, else ./fx_cache),
  with the ECB observations and a fetch timestamp. A cache entry is refreshed when it does not cover the
  requested dates.
"""
import csv, datetime, io, json, os, time
import requests

ECB = "https://data-api.ecb.europa.eu/service/data/EXR/D.{cur}.EUR.SP00.A"
SOURCE = "ECB euro reference rate (data-api.ecb.europa.eu, series EXR.D.{cur}.EUR.SP00.A)"
LOOKBACK_DAYS = 10


def _d(s):
    return datetime.date.fromisoformat(s[:10])


class EcbRates:
    def __init__(self, cache_dir=None, session=None, max_gap_days=7, pause=0.3, today=None):
        self.cache_dir = cache_dir or os.environ.get("ABORINGBOT_FX_CACHE") or "fx_cache"
        self.session = session or requests
        self.max_gap_days = max_gap_days
        self.pause = pause
        self.today = today or datetime.date.today()
        self.mem = {}
        self.stats = {"requests": 0, "cache_hits": 0, "errors": 0}

    def _path(self, cur):
        return os.path.join(self.cache_dir, f"{cur}.json")

    def _load(self, cur):
        if cur in self.mem:
            return self.mem[cur]
        entry = {"obs": {}, "covered_from": None, "covered_to": None}
        try:
            with open(self._path(cur), encoding="utf-8") as f:
                entry = json.load(f)
        except (OSError, ValueError):
            pass
        self.mem[cur] = entry
        return entry

    def _save(self, cur, entry):
        os.makedirs(self.cache_dir, exist_ok=True)
        tmp = self._path(cur) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(entry, f)
        os.replace(tmp, self._path(cur))

    def _fetch(self, cur, start, end):
        url = ECB.format(cur=cur)
        params = {"startPeriod": start.isoformat(), "endPeriod": end.isoformat(), "format": "csvdata"}
        last = None
        for a in range(3):
            try:
                self.stats["requests"] += 1
                r = self.session.get(url, params=params, timeout=60)
                if r.status_code == 404:
                    return {}
                if r.status_code == 429 or r.status_code >= 500:
                    last = f"HTTP {r.status_code}"
                else:
                    r.raise_for_status()
                    obs = {}
                    for row in csv.DictReader(io.StringIO(r.text)):
                        try:
                            obs[row["TIME_PERIOD"][:10]] = float(row["OBS_VALUE"])
                        except (KeyError, TypeError, ValueError):
                            continue
                    return obs
            except (requests.ConnectionError, requests.Timeout) as e:
                last = str(e)[:80]
            if a < 2:
                time.sleep(self.pause * (a + 1) * 3)
        raise RuntimeError(f"ECB unavailable: {last}")

    def _ensure(self, cur, day):
        entry = self._load(cur)
        need_from = day - datetime.timedelta(days=self.max_gap_days)
        cf, ct = entry.get("covered_from"), entry.get("covered_to")
        if cf and ct and _d(cf) <= need_from and _d(ct) >= day:
            self.stats["cache_hits"] += 1
            return entry
        start = min(need_from, _d(cf)) if cf else need_from - datetime.timedelta(days=LOOKBACK_DAYS)
        end = max(day, _d(ct)) if ct else day
        end = min(end, self.today)
        obs = self._fetch(cur, start, end)
        entry["obs"].update(obs)
        entry["covered_from"], entry["covered_to"] = start.isoformat(), end.isoformat()
        entry["fetched_at_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        self._save(cur, entry)
        return entry

    def rate(self, cur, day):
        """Return (rate, rate_date) or (None, None). day: 'YYYY-MM-DD' or date."""
        cur = (cur or "").upper()
        day = day if isinstance(day, datetime.date) else _d(day)
        if cur == "EUR":
            return 1.0, day.isoformat()
        if len(cur) != 3 or not cur.isalpha():
            return None, None
        try:
            entry = self._ensure(cur, day)
        except (RuntimeError, requests.HTTPError):
            self.stats["errors"] += 1
            return None, None
        for back in range(self.max_gap_days + 1):
            k = (day - datetime.timedelta(days=back)).isoformat()
            if k in entry["obs"]:
                return entry["obs"][k], k
        return None, None


def convert_rows(rows, fx):
    """Fill *_eur for non-EUR values in place and add fx_* provenance fields. Returns rows."""
    for r in rows:
        day, basis = r.get("award_date"), "award_date"
        if not day:
            day, basis = r.get("publication_date"), "publication_date"
        info = {}
        for side, val_k, cur_k, eur_k in (("awarded", "awarded_value", "awarded_currency", "awarded_value_eur"),
                                          ("estimated", "estimated_value", "estimated_currency", "estimated_value_eur")):
            val, cur = r.get(val_k), r.get(cur_k)
            if val is None or cur is None or cur == "EUR":
                continue
            rate, rdate = fx.rate(cur, day) if day else (None, None)
            if rate:
                r[eur_k] = round(val / rate, 2)
                info[side] = {"currency": cur, "rate": rate, "rate_date": rdate}
            else:
                r["outlier_flags"].append(f"fx_rate_unavailable_{side}")
        r["fx_rate"] = r["fx_rate_date"] = r["fx_source"] = r["fx_date_basis"] = None
        if info:
            first = info.get("awarded") or info.get("estimated")
            r["fx_rate"], r["fx_rate_date"] = first["rate"], first["rate_date"]
            r["fx_source"] = SOURCE.format(cur=first["currency"])
            r["fx_date_basis"] = basis
            if basis == "publication_date":
                r["outlier_flags"].append("fx_date_is_publication_date")
            if "awarded" in info and "estimated" in info and info["awarded"]["currency"] != info["estimated"]["currency"]:
                r["outlier_flags"].append("fx_mixed_currencies")
        # recompute what depends on the EUR values
        eur, eeur = r["awarded_value_eur"], r["estimated_value_eur"]
        if r["discount_pct"] is None and eur is not None and eeur and not r["framework_agreement"]:
            r["discount_pct"] = round(100 * (eeur - eur) / eeur, 1)
            if abs(r["discount_pct"]) > 60 and "discount_abs_gt_60pct" not in r["outlier_flags"]:
                r["outlier_flags"].append("discount_abs_gt_60pct")
        ev = ("complete" if (r["winner"] and eur is not None and r["tenders_received"] is not None and not r["framework_agreement"])
            else ("partial" if (r["winner"] or r["awarded_value"] is not None) else "minimal"))
        r["completeness"], r["is_complete"] = ev, ev == "complete"
        r["outlier"] = bool(r["outlier_flags"])
    return rows
