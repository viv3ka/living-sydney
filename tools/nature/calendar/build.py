#!/usr/bin/env python3
"""Build shared/nature/calendar/<city>.json: each bird's weeks of the year, from eBird's records in the Atlas of Living Australia.

    python3 -I tools/nature/calendar/build.py --city sydney --cache DIR [--refresh]

For each of 52 weeks and each of the years 2006 to 2025 it asks the Atlas how many eBird records (CC0) of every species fall
inside the city's bounds: 72 requests a city, a request every two seconds. Answers are kept in DIR, outside the repository, so
a second run asks for nothing. No key or account; requests carry a generic client name. Stdlib only.

eBird alone, because records measure looking as much as birds. One source with one way of looking can be divided by its own
effort: a species' share of a week's records over its share of the year's. Survey archives (BioNet, the VBA) mixed in put
aviary finches and one moth's survey at the top of a week.
"""
import argparse, json, os, re, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
URL = "https://api.ala.org.au/occurrences/occurrences/search"
FROM, TO = 2006, 2025
WEEKS = 52
# A species enters the table with this many records in all, in this many of the years, and no single year holding more than this
# share: a vagrant that hundreds of people went to see one winter is no part of the usual year.
MIN_RECORDS, MIN_YEARS, MAX_YEAR_SHARE = 300, 12, 0.35


def days(week):
    """Days of the year in a week, 0 to 51; the last runs on to the year's end (day 365 or 366)."""
    return range(week * 7 + 1, 367 if week == WEEKS - 1 else week * 7 + 8)


class Atlas:
    def __init__(self, cache, box, refresh):
        self.cache, self.refresh, self.last = cache, refresh, 0.0
        self.wkt = "POLYGON((%s))" % ",".join("%s %s" % p for p in [
            (box["west"], box["south"]), (box["east"], box["south"]), (box["east"], box["north"]), (box["west"], box["north"]), (box["west"], box["south"])])
        os.makedirs(cache, exist_ok=True)

    def facets(self, name, fq, fields):
        q = [("q", "*:*"), ("wkt", self.wkt), ("pageSize", 0), ("flimit", -1), ("facets", ",".join(fields))]
        q += [("fq", f) for f in ["dataResourceUid:dr2009", "license:CC0", "occurrenceStatus:PRESENT", *fq]]
        url, path = URL + "?" + urllib.parse.urlencode(q), os.path.join(self.cache, name + ".json")
        if not self.refresh and os.path.exists(path):
            kept = json.load(open(path))
            if kept["url"] == url: return kept
        for attempt in range(5):
            time.sleep(max(0, self.last + 2 - time.time())); self.last = time.time()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "open-data-client/1.0"}), timeout=90) as r: d = json.load(r)
                break
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt == 4: raise
                print(name, e, "- waiting"); time.sleep(20 * (attempt + 1))
        got = {f["fieldName"]: [[x["label"], x["count"]] for x in f["fieldResult"]] for f in d["facetResults"]}
        kept = {"url": url, "total": d["totalRecords"], "facets": [got.get(f, []) for f in fields]}
        if d["totalRecords"] and not kept["facets"][0]: raise SystemExit(f"{name}: no {fields[0]} facet; it sent {list(got)}")
        json.dump(kept, open(path, "w")); return kept


def binomial(name):
    """'Cacatua (Cacatua) galerita' as the species facet writes it: 'Cacatua galerita'."""
    return re.sub(r"\s*\([^)]*\)", "", name).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--city", required=True); ap.add_argument("--cache", required=True); ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    city = json.load(open(os.path.join(ROOT, "shared/cities", a.city + ".json")))
    atlas = Atlas(os.path.join(a.cache, a.city), city["bounds"], a.refresh)
    span = f"year:[{FROM} TO {TO}]"
    counts, names = {}, {}
    for w in range(WEEKS):
        d = atlas.facets(f"week-{w:02d}", [span, "startDayOfYear:(%s)" % " OR ".join('"%d"' % n for n in days(w))], ["species", "names_and_lsid"])
        for s, n in d["facets"][0]:
            if " " in s and s != "Not supplied": counts.setdefault(s, [0] * WEEKS)[w] = n
        for label, n in d["facets"][1]:
            p = label.split("|")
            if len(p) == 5 and p[2]: names.setdefault(binomial(p[0]), p[2])
    years = {}
    for y in range(FROM, TO + 1):
        for s, n in atlas.facets(f"year-{y}", [f"year:{y}"], ["species"])["facets"][0]: years.setdefault(s, {})[y] = n
    effort = [sum(c[w] for c in counts.values()) for w in range(WEEKS)]
    species = []
    for s, c in sorted(counts.items()):
        y = years.get(s, {}); n = sum(c)
        if s not in names or n < MIN_RECORDS or len(y) < MIN_YEARS or max(y.values()) > MAX_YEAR_SHARE * sum(y.values()): continue
        species.append({"name": names[s], "species": s, "weeks": c})
    out = {
        "about": "eBird records of each bird in each week of the year (week 0 is 1 to 7 January; week 51 runs to 31 December), "
                 f"{FROM} to {TO}, inside the city's bounds. `effort` is every species' records that week. Made by tools/nature/calendar/build.py.",
        "source": "eBird Australia (Cornell Lab of Ornithology, CC0) through the Atlas of Living Australia",
        "city": a.city, "years": [FROM, TO], "records": sum(effort), "effort": effort, "species": species}
    path = os.path.join(ROOT, "shared/nature/calendar", a.city + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    head = json.dumps({k: v for k, v in out.items() if k != "species"}, ensure_ascii=False, indent=1)[:-2]
    with open(path, "w") as f: f.write(head + ',\n "species": [\n  ' + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in species) + "\n ]\n}\n")
    print(f"{a.city}: {sum(effort):,} records, {len(counts)} species, {len(species)} kept; {os.path.getsize(path):,} bytes")


if __name__ == "__main__": main()
