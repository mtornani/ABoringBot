"""TED API v3 award fetcher + cleaner (pure Python, no Apify dependency).
Logic ported from ted_check/fetch_awards.py and ted_check/clean.py."""
import datetime, time, requests

API = "https://api.ted.europa.eu/v3/notices/search"
FIELDS = ["publication-number", "buyer-name", "buyer-country", "winner-name", "tender-value", "tender-value-cur",
          "estimated-value-lot", "estimated-value-cur-lot", "estimated-value-proc", "estimated-value-cur-proc",
          "BT-759-LotResult", "BT-1451-Contract", "publication-date", "classification-cpv", "notice-title",
          "framework-agreement-lot", "framework-maximum-value-lot"]
ISO3 = {"AT":"AUT","BE":"BEL","BG":"BGR","HR":"HRV","CY":"CYP","CZ":"CZE","DK":"DNK","EE":"EST","FI":"FIN","FR":"FRA",
        "DE":"DEU","GR":"GRC","EL":"GRC","HU":"HUN","IE":"IRL","IT":"ITA","LV":"LVA","LT":"LTU","LU":"LUX","MT":"MLT",
        "NL":"NLD","PL":"POL","PT":"PRT","RO":"ROU","SK":"SVK","SI":"SVN","ES":"ESP","SE":"SWE","NO":"NOR","IS":"ISL",
        "LI":"LIE","CH":"CHE"}
LANG = {"ITA":"ita","ESP":"spa","DEU":"deu","AUT":"deu","FRA":"fra","BEL":"fra","LUX":"fra","NLD":"nld","PRT":"por",
        "POL":"pol","CZE":"ces","SVK":"slk","SVN":"slv","HRV":"hrv","HUN":"hun","ROU":"ron","BGR":"bul","GRC":"ell",
        "CYP":"ell","SWE":"swe","FIN":"fin","DNK":"dan","EST":"est","LVA":"lav","LTU":"lit","MLT":"mlt","IRL":"eng",
        "NOR":"nor","CHE":"deu"}
ATTRIBUTION = "Source: TED, European Union; modified from the original"
LICENCE = "Commission Decision 2011/833/EU"

def L(x): return x if isinstance(x, list) else ([] if x is None else [x])
def names(m, pref):
    if not m: return []
    if isinstance(m, list): return m
    for k in pref + list(m):
        if k in m: return L(m[k])
def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None
def d(x):
    x = L(x); return x[0][:10] if x else None

def _post(body, attempts=5, pause=5, session=None):
    """POST to TED with retries on 429, 5xx and network errors (timeout, reset).
    Raises the last error after the final attempt, without a useless last sleep."""
    post = (session or requests).post
    last = None
    for a in range(attempts):
        try:
            r = post(API, json=body, timeout=90)
        except (requests.ConnectionError, requests.Timeout) as e:
            last = e
        else:
            if r.status_code != 429 and r.status_code < 500:
                r.raise_for_status()
                return r
            last = requests.HTTPError(f"TED answered {r.status_code}", response=r)
        if a < attempts - 1:
            time.sleep(pause * (a + 1))
    raise last

def fetch(countries, cpvs, date_from, date_to, log=print, max_notices=None):
    """date_from/date_to: 'YYYYMMDD'. Returns raw notices tagged with _c, _cpv, _retrieved_at."""
    raw = []
    for c in countries:
        for cpv in cpvs:
            q = (f"notice-type IN (can-standard) AND buyer-country IN ({c}) AND classification-cpv IN ({cpv}*) "
                 f"AND publication-date>={date_from} AND publication-date<={date_to}")
            tok, n_q = None, 0
            while True:
                b = {"query": q, "fields": FIELDS, "limit": 250, "paginationMode": "ITERATION"}
                if tok: b["iterationNextToken"] = tok
                r = _post(b)
                data = r.json()
                ts = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
                for n in data.get("notices", []):
                    n["_c"], n["_cpv"], n["_retrieved_at"] = c, cpv, ts
                    raw.append(n); n_q += 1
                tok = data.get("iterationNextToken")
                if not tok or not data.get("notices") or (max_notices and len(raw) >= max_notices): break
                time.sleep(0.7)
            log(f"{c} CPV {cpv}*: {n_q} notices")
            if max_notices and len(raw) >= max_notices: return raw
    return raw

def clean(raw):
    seen = {}
    for n in raw:
        p = n["publication-number"]
        if p in seen: seen[p]["_cpvs"].add(n["_cpv"])
        else: n["_cpvs"] = {n["_cpv"]}; seen[p] = n
    rows = []
    for p, n in seen.items():
        lang = LANG.get(n["_c"], "eng")
        buyer = (names(n.get("buyer-name"), [lang, "eng"]) or [None])[0]
        W = names(n.get("winner-name"), [lang, "eng"]) or []
        V = [num(v) for v in L(n.get("tender-value"))]; C = L(n.get("tender-value-cur"))
        E = [num(v) for v in L(n.get("estimated-value-lot"))]; EC = L(n.get("estimated-value-cur-lot"))
        if not E and n.get("estimated-value-proc"):
            E = [num(v) for v in L(n.get("estimated-value-proc"))]; EC = L(n.get("estimated-value-cur-proc"))
        B = [int(float(b)) for b in L(n.get("BT-759-LotResult")) if b not in (None, "")]
        AD = L(n.get("BT-1451-Contract"))
        aligned = len(W) == len(V) and (len(E) in (0, 1, len(V)))
        k = len(W) if aligned else (1 if len(W) <= 1 and len(V) <= 1 else max(len(W), 1))
        k = max(k, 1)
        FA = [x for x in L(n.get("framework-agreement-lot")) if x]
        fa = any(x != "none" for x in FA) or bool(L(n.get("framework-maximum-value-lot")))
        for i in range(k):
            w = W[i] if i < len(W) else None
            v = V[i] if i < len(V) and len(V) == k else (V[0] if len(V) == 1 and k == 1 else None)
            cur = (C[i] if i < len(C) else (C[0] if C else None)) if v is not None else None
            e = E[i] if len(E) == len(V) == k and i < len(E) else (E[0] if len(E) == 1 and k == 1 else None)
            ecur = (EC[i] if i < len(EC) else (EC[0] if EC else None)) if e is not None else None
            b = B[i] if len(B) == k else (B[0] if len(B) == 1 and k == 1 else None)
            ph = []
            if v is not None and v <= 1: ph.append("awarded_value_placeholder"); v = None
            if e is not None and e <= 1: ph.append("estimated_value_placeholder"); e = None
            if b is not None and b < 0: ph.append("tenders_placeholder"); b = None
            cur = cur if v is not None else None; ecur = ecur if e is not None else None
            eur = v if cur == "EUR" else None; eeur = e if ecur == "EUR" else None
            disc = round(100 * (eeur - eur) / eeur, 1) if eur is not None and eeur and not fa else None
            ev = "complete" if (w and eur is not None and b is not None and not fa) else ("partial" if (w or v is not None) else "minimal")
            ad = AD[i][:10] if len(AD) == k and AD[i] else (d(AD) if len(set(AD)) <= 1 else None)
            flags = list(ph)
            if disc is not None and abs(disc) > 60: flags.append("discount_abs_gt_60pct")
            if b is not None and b > 50: flags.append("bids_gt_50")
            rows.append(dict(
                notice_id=p, url=f"https://ted.europa.eu/en/notice/-/detail/{p}", row=i + 1, rows_in_notice=k,
                country=n["_c"], cpv_division=sorted(n["_cpvs"]), buyer=buyer, winner=w,
                awarded_value=v, awarded_currency=cur, awarded_value_eur=eur,
                estimated_value=e, estimated_currency=ecur, estimated_value_eur=eeur,
                discount_pct=disc, tenders_received=b, publication_date=d(n.get("publication-date")), award_date=ad,
                framework_agreement=fa, lot_alignment="direct" if k == 1 or aligned else "ambiguous",
                completeness=ev, is_complete=ev == "complete", outlier=bool(flags), outlier_flags=flags,
                retrieved_at=n.get("_retrieved_at"), source=ATTRIBUTION, licence=LICENCE))
    return flag_same_value(rows)

def flag_same_value(rows):
    """Flag rows whose awarded EUR value (>= 1 M) is shared by a different (notice, winner)."""
    big = {}
    for r in rows:
        x = r["awarded_value_eur"]
        if x is not None and x >= 1_000_000: big.setdefault(x, set()).add((r["notice_id"], r["winner"]))
    for r in rows:
        x = r["awarded_value_eur"]
        if x is not None and len(big.get(x, ())) > 1 and "same_value_other_winner" not in r["outlier_flags"]:
            r["outlier_flags"].append("same_value_other_winner"); r["outlier"] = True
    return rows

def resolve_dates(inp, today=None):
    today = today or datetime.date.today()
    if inp.get("dateFrom"):
        f = datetime.date.fromisoformat(inp["dateFrom"])
        t = datetime.date.fromisoformat(inp["dateTo"]) if inp.get("dateTo") else today
    else:
        t = today; f = today - datetime.timedelta(days=int(inp.get("lastNDays", 7)))
    if f > t: raise ValueError("dateFrom is after dateTo")
    return f.strftime("%Y%m%d"), t.strftime("%Y%m%d")

def run(inp, log=print):
    countries = []
    for c in inp.get("countries") or ["IT", "ES", "DE"]:
        c = c.strip().upper(); c3 = ISO3.get(c, c if len(c) == 3 else None)
        if not c3: raise ValueError(f"Unknown country code: {c}")
        countries.append(c3)
    cpvs = [str(x).strip().rstrip("*") for x in (inp.get("cpvPrefixes") or ["45", "72"])]
    for x in cpvs:
        if not x.isdigit() or not 2 <= len(x) <= 8: raise ValueError(f"Bad CPV prefix: {x}")
    f, t = resolve_dates(inp)
    log(f"Query: countries={countries} cpv={cpvs} dates={f}..{t}")
    rows = clean(fetch(countries, cpvs, f, t, log, inp.get("maxNotices")))
    if inp.get("convertToEur", True):
        try:
            from . import fx as _fx
        except ImportError:
            import fx as _fx
        _fx.convert_rows(rows, _fx.EcbRates(cache_dir=inp.get("fxCacheDir")))
        flag_same_value(rows)
    mv = inp.get("minValue")
    if mv: rows = [r for r in rows if r["awarded_value_eur"] is not None and r["awarded_value_eur"] >= mv]
    if inp.get("excludeFrameworkAgreements", True): rows = [r for r in rows if not r["framework_agreement"]]
    if inp.get("onlyCompleteRows", False): rows = [r for r in rows if r["is_complete"]]
    return rows
