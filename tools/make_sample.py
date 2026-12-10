"""Build the downloadable sample (CSV + JSON) from the live TED API.

Usage: python tools/make_sample.py OUTDIR [DATE_FROM DATE_TO]
Writes OUTDIR/awards_sample.csv, awards_sample.json and awards_sample.meta.json
(only rows with completeness == "complete"). Nothing is published by this script.
"""
import csv, datetime, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apify", "ted-eu-contract-awards-clean", "src"))
from ted import run  # noqa: E402

COLS = ["notice_id", "url", "country", "buyer", "winner", "awarded_value_eur", "estimated_value_eur", "discount_pct",
        "tenders_received", "publication_date", "award_date", "outlier_flags", "retrieved_at", "source", "licence"]


def main(out, date_from=None, date_to=None):
    inp = {"countries": ["IT", "ES", "DE"], "cpvPrefixes": ["45", "72"], "onlyCompleteRows": True,
           "excludeFrameworkAgreements": True}
    if date_from:
        inp.update(dateFrom=date_from, dateTo=date_to)
    else:
        inp["lastNDays"] = 14
    rows = run(inp)
    rows = [r for r in rows if not r["outlier"]]
    rows.sort(key=lambda r: (r["country"], r["notice_id"], r["row"]))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "awards_sample.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for r in rows:
            w.writerow([";".join(r[c]) if isinstance(r[c], list) else r[c] for c in COLS])
    json.dump([{c: r[c] for c in COLS} for r in rows], open(os.path.join(out, "awards_sample.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    meta = {"rows": len(rows), "input": inp, "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "note": "Only complete rows without outlier flags. Source: TED, European Union; modified from the original."}
    json.dump(meta, open(os.path.join(out, "awards_sample.meta.json"), "w"), indent=1)
    print(json.dumps(meta))


if __name__ == "__main__":
    main(*sys.argv[1:4]) if len(sys.argv) > 1 else sys.exit(__doc__)
