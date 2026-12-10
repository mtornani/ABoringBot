"""Measure, on real TED data, how many winners carry an identifier and how many resolve to a LEI by exact registry id.

Read-only probe (no enrichment is added to the Actor). Usage: python tools/probe_winner_ids.py SAMPLE_JSON [MAX_LOOKUPS]
Matches are reported as "exact_registry_id" only when GLEIF's entity.registeredAs equals the TED identifier AND the
legal-address country equals the TED winner country. Name-only matching is never done.
"""
import json, re, sys, time, collections, datetime, requests

TED = "https://api.ted.europa.eu/v3/notices/search"
GLEIF = "https://api.gleif.org/api/v1/lei-records"
ISO3_2 = {"ITA": "IT", "ESP": "ES", "DEU": "DE"}
NATURAL_IT = re.compile(r"^[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]$")  # Italian personal tax code: never looked up


def main(sample, max_lookups=60):
    ids = sorted({r["notice_id"] for r in json.load(open(sample))})
    rows = []
    for i in range(0, len(ids), 100):
        q = "publication-number IN (" + " ".join(ids[i:i + 100]) + ")"
        r = requests.post(TED, json={"query": q, "fields": ["publication-number", "winner-name", "winner-identifier", "winner-country"], "limit": 250}, timeout=90)
        r.raise_for_status()
        rows += r.json()["notices"]
        time.sleep(0.7)
    pairs, notices_aligned, notices = [], 0, 0
    for n in rows:
        notices += 1
        names = n.get("winner-name"); names = next(iter(names.values())) if isinstance(names, dict) else (names or [])
        wid = n.get("winner-identifier") or []; wc = n.get("winner-country") or []
        if len(wid) == len(wc) and len(wid) > 0:
            notices_aligned += 1
        for k, x in enumerate(wid):
            pairs.append((n["publication-number"], x, wc[k] if k < len(wc) else None))
    st = collections.Counter()
    st["notices"] = notices; st["notices_with_id"] = sum(1 for n in rows if n.get("winner-identifier")); st["winner_ids"] = len(pairs)
    uniq = sorted({(x, c) for _, x, c in pairs if x and c})
    st["distinct_ids"] = len(uniq)
    natural = [u for u in uniq if NATURAL_IT.match(u[0])]
    st["skipped_natural_person_codes"] = len(natural)
    todo = [u for u in uniq if u not in natural and u[1] in ISO3_2][:int(max_lookups)]
    found, parents = {}, collections.Counter()
    for ident, c3 in todo:
        r = requests.get(GLEIF, params={"filter[entity.registeredAs]": ident, "filter[entity.legalAddress.country]": ISO3_2[c3], "page[size]": 5}, timeout=60)
        time.sleep(0.5)
        if r.status_code != 200:
            st["gleif_errors"] += 1; continue
        d = r.json().get("data", [])
        if len(d) == 1:
            lei = d[0]["id"]; found[(ident, c3)] = lei
        elif len(d) > 1:
            st["gleif_ambiguous"] += 1
    st["lookups"] = len(todo); st["lei_exact"] = len(found)
    by_country = collections.Counter(c for (_, c) in found)
    parent_of = {}
    for (ident, c3), lei in found.items():
        r = requests.get(f"{GLEIF}/{lei}/ultimate-parent", timeout=60); time.sleep(0.5)
        if r.status_code == 200:
            parent_of[lei] = r.json()["data"]["id"]
        elif r.status_code == 404:
            parent_of[lei] = None
        else:
            st["parent_errors"] += 1
    st["with_ultimate_parent_record"] = sum(1 for v in parent_of.values() if v)
    byparent = collections.Counter(v for v in parent_of.values() if v)
    st["parents_with_2plus_winners"] = sum(1 for v in byparent.values() if v > 1)
    print(json.dumps({"run_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **st,
                      "lei_exact_by_country": by_country, "lookups_by_country": collections.Counter(c for _, c in todo)}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3]) if len(sys.argv) > 1 else sys.exit(__doc__)
