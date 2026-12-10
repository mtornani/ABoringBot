"""Build the downloadable sample (CSV + JSON) from the live TED API.

Usage: python tools/make_sample.py OUTDIR [DATE_FROM DATE_TO]
Writes OUTDIR/awards_sample.csv, awards_sample.json and awards_sample.meta.json
(complete rows without outlier flags, including rows whose EUR value was converted with the ECB rate).
Also writes OUTDIR/site_stats.json: counts over ALL rows of the window (for the site's Evidence block).
Nothing is published by this script.
"""
import csv, datetime, json, os, sys, collections

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apify", "ted-eu-contract-awards-clean", "src"))
from ted import run  # noqa: E402

COUNTRIES = ["IT", "ES", "DE", "PL"]
CPVS = ["45", "72"]
COLS = ["notice_id", "url", "country", "buyer", "winner",
        "awarded_value", "awarded_currency", "awarded_value_eur",
        "estimated_value", "estimated_currency", "estimated_value_eur",
        "fx_rate", "fx_rate_date", "fx_date_basis", "fx_source",
        "discount_pct", "tenders_received", "publication_date", "award_date", "outlier_flags",
        "retrieved_at", "source", "licence"]


def main(out, date_from=None, date_to=None):
    base = {"countries": COUNTRIES, "cpvPrefixes": CPVS, "excludeFrameworkAgreements": True,
            "fxCacheDir": os.path.join(os.path.dirname(__file__), "..", "cache", "fx")}
    if date_from:
        base.update(dateFrom=date_from, dateTo=date_to)
    else:
        base["lastNDays"] = 14
    all_rows = run(dict(base))
    rows = [r for r in all_rows if r["is_complete"] and not r["outlier"]]
    rows.sort(key=lambda r: (r["country"], r["notice_id"], r["row"]))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "awards_sample.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for r in rows:
            w.writerow([";".join(r[c]) if isinstance(r[c], list) else r[c] for c in COLS])
    json.dump([{c: r[c] for c in COLS} for r in rows], open(os.path.join(out, "awards_sample.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    by_c = collections.defaultdict(collections.Counter)
    for r in all_rows:
        c = by_c[r["country"]]
        c["rows"] += 1
        c["complete"] += r["is_complete"]
        c["with_eur_value"] += r["awarded_value_eur"] is not None
        c["with_bids"] += r["tenders_received"] is not None
        c["converted_to_eur"] += bool(r.get("fx_rate"))
    stats = {"window_input": base, "rows": len(all_rows), "notices": len({r["notice_id"] for r in all_rows}),
             "complete": sum(r["is_complete"] for r in all_rows),
             "with_eur_value": sum(r["awarded_value_eur"] is not None for r in all_rows),
             "with_bids": sum(r["tenders_received"] is not None for r in all_rows),
             "converted_to_eur": sum(bool(r.get("fx_rate")) for r in all_rows),
             "by_country": {k: dict(v) for k, v in sorted(by_c.items())},
             "sample_rows": len(rows),
             "sample_by_country": dict(collections.Counter(r["country"] for r in rows)),
             "sample_converted_rows": sum(bool(r.get("fx_rate")) for r in rows),
             "sample_awarded_eur_sum": round(sum(r["awarded_value_eur"] for r in rows), 2),
             "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    json.dump(stats, open(os.path.join(out, "site_stats.json"), "w"), indent=1)
    meta = {"rows": len(rows), "input": base, "generated_at": stats["generated_at_utc"],
            "note": "Complete rows without outlier flags, framework agreements excluded. Non-EUR values converted with the ECB euro reference rate of the award day (publication day if no award date). Source: TED, European Union; modified from the original."}
    json.dump(meta, open(os.path.join(out, "awards_sample.meta.json"), "w"), indent=1)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4]) if len(sys.argv) > 1 else sys.exit(__doc__)
