#!/usr/bin/env python3
"""Fetch the open sources behind shared/nature/trees.json into a cache directory outside the repository.

    python3 -I tools/nature/trees/fetch.py --cache DIR [--only inventories,names,austraits,foa,vicflora,infra,inat,wikidata,utd,planted,cos_list] [--refresh]

Every response is kept as it came, under DIR, with its address, HTTP status, date, size and SHA-256 in DIR/manifest.json, so
that build.py can cite the place a value comes from and anyone can fetch the same thing again. Nothing here needs a key or an
account. Requests carry a generic client name and nothing about the project or its owner. iNaturalist asks for at most 100
requests a minute; this script makes about one a second. Stdlib only.
"""
import argparse, csv, gzip, hashlib, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import archive
UA = "living-city-trees/0.1"
SPECIES = json.load(open(os.path.join(HERE, "species.json")))["species"]
RULES = json.load(open(os.path.join(HERE, "rules.json")))

# Places as iNaturalist numbers them: the two cities, and south-eastern Australia as New South Wales, Victoria and the ACT.
PLACES = {"sydney": "142327", "melbourne": "7858", "se": "6825,7830,12986"}

COS_TREES = "https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/Trees/FeatureServer/0"
COM_TREES = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/trees-with-species-and-dimensions-urban-forest"
PORT_PHILLIP = ("https://data.gov.au/data/dataset/6b72d22b-d824-4281-bd08-ab62e3c38415/resource/"
                "dd8aa3f7-d5c2-459b-af5c-9b31a6848455/download/city-of-port-phillip-trees.csv")
AUSTRAITS = "https://zenodo.org/api/records/24543275"
UTD = "https://www.fs.usda.gov/rds/archive/products/RDS-2016-0005/RDS-2016-0005.zip"
# the City of Sydney's list of the species it plants, with each one's crown shape and dormancy (CC BY-SA 4.0)
COS_LIST_ITEM = "https://www.arcgis.com/sharing/rest/content/items/2aad56707de6411baa30819cc3128455"
COS_LIST = "https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/City_of_Sydney_Tree_Species_List/FeatureServer/0"


class Cache:
    def __init__(self, root, refresh):
        self.root, self.refresh = root, refresh
        os.makedirs(root, exist_ok=True)
        self.mpath = os.path.join(root, "manifest.json")
        self.manifest = json.load(open(self.mpath)) if os.path.exists(self.mpath) else {}
        self.last = 0.0

    def save(self):
        json.dump(self.manifest, open(self.mpath, "w"), indent=1, sort_keys=True)

    def get(self, rel, url, data=None, headers=None, pause=1.0, retries=4):
        """Fetch url into rel (relative to the cache) unless it is there already; return the bytes, or None on an HTTP error."""
        path = os.path.join(self.root, rel)
        m = self.manifest.get(rel)
        # reuse a cached response only for the same request: a changed query or pool is fetched again, and so is a refusal
        # that may pass (rate limits, server errors, timeouts)
        if not self.refresh and m and os.path.exists(path) and m["url"] == url and m.get("post") == (data.decode() if data else None) \
                and m["status"] not in (0, 429, 500, 502, 503, 504):
            return open(path, "rb").read() if self.manifest[rel]["status"] == 200 else None
        os.makedirs(os.path.dirname(path), exist_ok=True)
        h = {"User-Agent": UA, **(headers or {})}
        for attempt in range(retries):
            wait = self.last + pause - time.time()
            if wait > 0: time.sleep(wait)
            self.last = time.time()
            try:
                req = urllib.request.Request(url, data=data, headers=h)
                with urllib.request.urlopen(req, timeout=180) as r:
                    body, status = r.read(), r.status
                break
            except urllib.error.HTTPError as e:
                body, status = e.read(), e.code
                if status in (429, 502, 503, 504) and attempt < retries - 1:
                    ra = e.headers.get("Retry-After")
                    time.sleep(min(max(int(ra) if ra and ra.isdigit() else 10 * (attempt + 1), pause), 120)); continue
                break
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < retries - 1: time.sleep(10 * (attempt + 1)); continue
                body, status = str(e).encode(), 0
        # a file the project keeps a copy of (tools/archive.py) stands in while its site is down; the manifest says so
        kept = archive.find(url) if data is None and status in (0, 429, 500, 502, 503, 504) else None
        if kept: body, status = open(kept["path"], "rb").read(), 200
        open(path, "wb").write(body)
        self.manifest[rel] = {"url": url, "post": data.decode() if data else None, "status": status, "bytes": len(body),
                              "sha256": hashlib.sha256(body).hexdigest(),
                              "fetched": kept["fetched"] if kept else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                              **({"archived": True} if kept else {})}
        self.save()
        print(f"{status} {len(body):>10} {rel}", flush=True)
        return body if status == 200 else None

    def json(self, rel, url, **kw):
        b = self.get(rel, url, **kw)
        return json.loads(b) if b else None


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s.replace("×", "x"))


def names_of(sp):
    return [sp["name"]] + [a for a in sp["aliases"] if "'" not in a and "‘" not in a and "cv." not in a]


def genus_of(name):
    return name.split()[0]


# ---------------------------------------------------------------------------------------------------------------- inventories
def inventories(c):
    """Both inventories in full (species, common name and height only), and Port Phillip's, which measures height."""
    cnt = c.json("inventories/cos/count.json", COS_TREES + "/query?" + urllib.parse.urlencode({"where": "1=1", "returnCountOnly": "true", "f": "json"}))
    n = cnt["count"]
    c.json("inventories/cos/layer.json", COS_TREES + "?f=json")
    for off in range(0, n, 2000):
        q = {"where": "1=1", "outFields": "OBJECTID,SpeciesName,CommonName,TreeHeight,TreeCanopyNS,Tree_Status,TreeType",
             "returnGeometry": "false", "orderByFields": "OBJECTID", "resultOffset": off, "resultRecordCount": 2000, "f": "json"}
        c.json(f"inventories/cos/page_{off:06d}.json", COS_TREES + "/query?" + urllib.parse.urlencode(q))
    c.json("inventories/com/dataset.json", COM_TREES)
    c.get("inventories/com/trees.json", COM_TREES + "/exports/json?" + urllib.parse.urlencode({"select": "com_id,scientific_name,common_name,genus"}))
    c.get("inventories/portphillip/trees.csv", PORT_PHILLIP)
    c.json("inventories/portphillip/package.json", "https://data.gov.au/data/api/3/action/package_show?id=6b72d22b-d824-4281-bd08-ab62e3c38415")


def cos_list(c):
    """The City of Sydney Tree Species List: its item (title, owner, licence), its layer and its 297 rows, in one query."""
    c.json("inventories/cos_list/item.json", COS_LIST_ITEM + "?f=json")
    c.json("inventories/cos_list/layer.json", COS_LIST + "?f=json")
    c.json("inventories/cos_list/list.json", COS_LIST + "/query?" + urllib.parse.urlencode(
        {"where": "1=1", "outFields": "*", "returnGeometry": "false", "orderByFields": "OBJECTID_1", "f": "json"}))


def tallies(cache_root):
    """Trees per accepted genus in each inventory, after the synonyms in rules.json."""
    syn = RULES["genus_synonyms"]
    out = {"sydney": {}, "melbourne": {}}
    for f in sorted(os.listdir(os.path.join(cache_root, "inventories/cos"))):
        if not f.startswith("page_"): continue
        for ft in json.load(open(os.path.join(cache_root, "inventories/cos", f)))["features"]:
            g = (ft["attributes"].get("SpeciesName") or "").split(" ")[0].strip()
            g = syn.get(g, g)
            out["sydney"][g] = out["sydney"].get(g, 0) + 1
    for r in json.load(open(os.path.join(cache_root, "inventories/com/trees.json"))):
        g = (r.get("scientific_name") or "").split(" ")[0].strip()
        g = syn.get(g, g)
        out["melbourne"][g] = out["melbourne"].get(g, 0) + 1
    return out


def tally():
    """Melbourne's ten council inventories by accepted name (docs/natural-world/melbourne-tree-taxa.csv, from the repository)."""
    return list(csv.DictReader(open(os.path.join(ROOT, RULES["tally"]["path"]), encoding="utf-8")))


def common_genera(cache_root):
    t = tallies(cache_root)
    keep = set()
    for city, d in t.items():
        tot = sum(d.values())
        for g, n in d.items():
            if g and g[0].isupper() and g not in RULES["not_a_genus"] and n >= RULES["genus_min_trees"]: keep.add(g)
    by = {}
    for r in tally():
        by[r["genus"]] = by.get(r["genus"], 0) + int(r["trees"])
    keep |= {g for g, n in by.items() if n >= RULES["tally"]["genus_min_trees"]}
    # and the genus of every species row, so that each species row has a genus row to fall back to
    return sorted(keep | set(bush_genera()) | {sp["name"].split()[0] for sp in SPECIES})


def bush_genera():
    """The genera of Sydney's bush tally (rules.json bush) whose taxa carry at least bush.genus_min_ha hectares."""
    ha = {}
    for r in csv.DictReader(open(os.path.join(ROOT, RULES["bush"]["path"]), encoding="utf-8")):
        g = r["name"].split()[0]
        ha[g] = ha.get(g, 0.0) + float(r["ha"])
    return sorted(g for g, h in ha.items() if h >= RULES["bush"]["genus_min_ha"])


def binomial(s):
    """'Genus epithet' or 'Genus × epithet' from a council's spelling; None for a genus alone or 'sp.'."""
    s = (s or "").replace("×", " x ").replace("‘", "'").replace("’", "'")
    w = [x for x in re.split(r"\s+", re.sub(r"'[^']*'?", " ", s).strip()) if x]
    if len(w) < 2 or not w[0][:1].isalpha(): return None
    g = RULES["genus_synonyms"].get(w[0].capitalize(), w[0].capitalize())
    if w[1].lower() == "x" and len(w) > 2: return f"{g} × {w[2].lower()}"
    if w[1].lower().rstrip(".") in ("sp", "spp", "species", "cv", "var", "subsp") or not w[1][:1].isalpha(): return None
    return f"{g} {w[1].lower()}"


def members(cache_root):
    """Every species of each common genus that the City of Sydney's inventory or the Melbourne tally names, with its trees in both:
    the species a genus row is weighed over when it is decided by what is planted. {genus: {name: trees}}."""
    gs = set(common_genera(cache_root))
    out = {g: {} for g in gs}
    for f in sorted(os.listdir(os.path.join(cache_root, "inventories/cos"))):
        if not f.startswith("page_"): continue
        for ft in json.load(open(os.path.join(cache_root, "inventories/cos", f)))["features"]:
            b = binomial(ft["attributes"].get("SpeciesName"))
            if b and b.split()[0] in gs: out[b.split()[0]][b] = out[b.split()[0]].get(b, 0) + 1
    for r in tally():
        if r["rank"] == "species" and r["genus"] in gs: out[r["genus"]][r["name"]] = out[r["genus"]].get(r["name"], 0) + int(r["trees"])
    return out


# ---------------------------------------------------------------------------------------------------------------------- names
def names(c):
    """Each council spelling and accepted name through the ALA's name matching (APC) and WCVP 16 on ChecklistBank."""
    for sp in SPECIES:
        qs = {sp["name"]} | {x["spelling"] for v in sp["council"].values() for x in v}
        for q in sorted(qs):
            c.json(f"names/ala/{slug(q)}.json", "https://api.ala.org.au/namematching/api/search?" + urllib.parse.urlencode({"q": q}), pause=0.5)
            c.json(f"names/wcvp/{slug(q)}.json", "https://api.checklistbank.org/dataset/2232/match/nameusage?" + urllib.parse.urlencode({"q": q}), pause=0.5)


# ------------------------------------------------------------------------------------------------------------------ austraits
def austraits(c):
    rec = c.json("austraits/record.json", AUSTRAITS)
    want = {"austraits-8.0.0-observed-means.csv.gz", "austraits-8.0.0-observed-means-dictionary.csv", "README.md", "NEWS.md"}
    for f in rec["files"]:
        if f["key"] in want:
            c.get("austraits/" + f["key"], f["links"]["self"], pause=2)


# ------------------------------------------------------------------------------------------------------------------------ foa
def foa_hit(c, qs):
    """The Flora of Australia's profile for the first of qs it holds by that exact name (or that name with a cultivar after it)."""
    norm = lambda n: n.replace("×", "x").replace(" ", "").lower()
    for wild in ("false", "true"):
        for q in dict.fromkeys(n.replace("×", "x") for n in qs):   # FoA writes hybrids with x
            res = c.json(f"foa/search/{'w_' if wild == 'true' else ''}{slug(q)}.json", "https://profiles.ala.org.au/profile/search/scientificName?" +
                         urllib.parse.urlencode({"opusId": "foa", "scientificName": q, "useWildcard": wild, "sortBy": "name"}), pause=0.7)
            for x in res if isinstance(res, list) else []:
                n = x.get("scientificName", "")
                # the exact name, or (by wildcard) the name with a cultivar after it: FoA keeps the plane as P. x hispanica 'Acerifolia'
                if x.get("rank") not in ("genus", "family") and (norm(n) == norm(q) or (wild == "true" and re.sub(r"\s*'[^']*'$", "", n) != n and norm(re.sub(r"\s*'[^']*'$", "", n)) == norm(q))):
                    return x
    return None


def foa(c):
    """Flora of Australia online, through the ALA's Profiles: the search by name, then the profile's JSON."""
    for sp in SPECIES:
        hit = foa_hit(c, names_of(sp))
        if hit:
            c.json(f"foa/profile/{sp['key']}.json", "https://profiles.ala.org.au/opus/foa/profile/%s/json" % hit["profileId"], pause=0.7)
    for fam in RULES.get("foa_families", []):
        res = c.json(f"foa/search/family_{fam}.json", "https://profiles.ala.org.au/profile/search/scientificName?" +
                     urllib.parse.urlencode({"opusId": "foa", "scientificName": fam, "useWildcard": "false", "sortBy": "name"}), pause=0.7)
        for x in res if isinstance(res, list) else []:
            if x.get("scientificName", "") == fam and x.get("rank") == "family":
                c.json(f"foa/profile/family_{fam}.json", "https://profiles.ala.org.au/opus/foa/profile/%s/json" % x["profileId"], pause=0.7)
                break
    for g in common_genera(c.root):
        res = c.json(f"foa/search/genus_{g}.json", "https://profiles.ala.org.au/profile/search/scientificName?" +
                     urllib.parse.urlencode({"opusId": "foa", "scientificName": g, "useWildcard": "false", "sortBy": "name"}), pause=0.7)
        for x in res if isinstance(res, list) else []:
            if x.get("scientificName", "") == g and x.get("rank") == "genus":
                c.json(f"foa/profile/genus_{g}.json", "https://profiles.ala.org.au/opus/foa/profile/%s/json" % x["profileId"], pause=0.7)
                break


# ------------------------------------------------------------------------------------------------------------------- vicflora
def gql(c, rel, query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    return c.json(rel, "https://vicflora.rbg.vic.gov.au/graphql", data=body, headers={"Content-Type": "application/json"}, pause=0.7)


def vf_hit(c, qs):
    for q in qs:
        d = gql(c, f"vicflora/search/{slug(q)}.json",
                "query($q: String!){ taxonConceptAutocomplete(q: $q){ id taxonName { fullName } taxonRank taxonomicStatus acceptedConcept { id taxonName { fullName } } } }",
                {"q": q.replace(" x ", " × ")})
        for x in ((d or {}).get("data") or {}).get("taxonConceptAutocomplete") or []:
            fn = x["taxonName"]["fullName"].replace("×", "x").replace(" ", "").lower()
            if fn == q.replace("×", "x").replace(" ", "").lower():
                return x
    return None


def vf_profile(c, rel, hit):
    cid = hit["acceptedConcept"]["id"] if hit["taxonomicStatus"] != "ACCEPTED" and hit.get("acceptedConcept") else hit["id"]
    gql(c, rel, "query($id: ID!){ taxonConceptPhenology(taxonConceptId: $id){ month total buds flowers fruit } taxonConceptProfiles(taxonConceptId: $id){ profile } }",
        {"id": cid})


def vicflora(c):
    """VicFlora's text (CC BY 4.0) and specimen phenology through its GraphQL; never its images."""
    todo = [(sp["key"], names_of(sp)) for sp in SPECIES] + [("genus_" + g, [g]) for g in common_genera(c.root)]
    for key, qs in todo:
        hit = vf_hit(c, qs)
        if hit: vf_profile(c, f"vicflora/profile/{key}.json", hit)


def infra(c):
    """Where a flora's page for a species only points to a subspecies, variety or form ('See Schinus molle var. areira',
    'See … profile for description', 'Profile provided under form'), or defers its description to its subspecies' pages
    ('see subspecies profiles'; then the typical subspecies, the autonym), fetch that taxon's page as well, into
    foa/infra/<key>/ and vicflora/infra/<key>/; build.py reads it in place of the pointer. Run after foa and vicflora."""
    rank = r"(?:subsp\.|var\.|f\.)"
    def full(n, sp):
        n = re.sub(r"(&nbsp;|\s)+", " ", n).strip()
        g = sp["name"].split()[0]
        return re.sub(r"^[A-Z]\.\s", g + " ", n)
    for sp in SPECIES:
        k = sp["key"]
        p = os.path.join(c.root, f"foa/profile/{k}.json")
        if os.path.exists(p) and c.manifest.get(f"foa/profile/{k}.json", {}).get("status") == 200:
            prof = json.load(open(p)); prof = prof.get("profile", prof)
            d = next((a.get("text") or "" for a in prof.get("attributes", []) if a.get("title") == "Description"), "")
            m = re.match(r"\s*(?:<[^>]+>\s*)*See\s+((?:<[^>]+>|[^<(])+?)\s*\(", d)
            # a page that defers its description to its subspecies' pages ('see subspecies profiles', '[See subspecies
            # descriptions …]'): the typical subspecies, whose epithet repeats the species'
            auto = re.search(r"see subspecies (?:profiles|descriptions)", re.sub(r"<[^>]+>", "", d), re.I)
            if (m and re.search(rank, m.group(1))) or auto:
                n = full(re.sub(r"<[^>]+>", "", m.group(1)), sp) if m and re.search(rank, m.group(1)) else \
                    f"{sp['name']} subsp. {sp['name'].split()[-1]}"
                res = c.json(f"foa/search/infra_{slug(n)}.json", "https://profiles.ala.org.au/profile/search/scientificName?" +
                             urllib.parse.urlencode({"opusId": "foa", "scientificName": n, "useWildcard": "false", "sortBy": "name"}), pause=0.7)
                for x in res if isinstance(res, list) else []:
                    if x.get("scientificName", "").replace(" ", "") == n.replace(" ", ""):
                        c.json(f"foa/infra/{k}/{slug(n)}.json", "https://profiles.ala.org.au/opus/foa/profile/%s/json" % x["profileId"], pause=0.7)
                        break
        rel = f"vicflora/profile/{k}.json"
        p = os.path.join(c.root, rel)
        if not (os.path.exists(p) and c.manifest.get(rel, {}).get("status") == 200): continue
        profs = ((json.load(open(p)) or {}).get("data") or {}).get("taxonConceptProfiles") or []
        t = profs[0]["profile"] if profs else ""
        if 'class="description"' in t or not t: continue
        names = [full(re.sub(r"<[^>]+>", "", x), sp) for x in re.findall(r'<span class="scientific_name">(.*?)</span>', t)]
        names = [n for n in dict.fromkeys(names) if re.search(r"\s" + rank + r"\s", n)]
        q = names[0] if names else sp["name"]
        d = gql(c, f"vicflora/search/infra_{slug(q)}.json",
                "query($q: String!){ taxonConceptAutocomplete(q: $q){ id taxonName { fullName } taxonRank taxonomicStatus acceptedConcept { id taxonName { fullName } } } }",
                {"q": q})
        hits = [x for x in ((d or {}).get("data") or {}).get("taxonConceptAutocomplete") or []
                if x["taxonomicStatus"] == "ACCEPTED" and re.search(r"\s" + rank + r"\s", x["taxonName"]["fullName"])
                and (not names or x["taxonName"]["fullName"].replace(" ", "") == q.replace(" ", ""))]
        for x in hits:
            gql(c, f"vicflora/infra/{k}/{slug(x['taxonName']['fullName'])}.json",
                "query($id: ID!){ taxonConceptPhenology(taxonConceptId: $id){ month total buds flowers fruit } taxonConceptProfiles(taxonConceptId: $id){ profile } }",
                {"id": x["id"]})


# ---------------------------------------------------------------------------------------------------------------- inaturalist
INAT = "https://api.inaturalist.org/v1"


def inat_taxon(c, rel, name, ranks):
    d = c.json(rel, INAT + "/taxa?" + urllib.parse.urlencode({"q": name, "per_page": 30}), pause=1.1)
    for r in (d or {}).get("results", []):
        if r.get("rank") in ranks and (r.get("matched_term", "").lower() == name.lower() or r["name"].lower() == name.lower()):
            return r
    return None


def histogram(c, rel, taxon_ids, place, term=None):
    q = {"taxon_id": taxon_ids, "place_id": place, "interval": "month_of_year", "date_field": "observed", "verifiable": "any"}
    if term: q.update({"term_id": term[0], "term_value_id": term[1]})
    return c.json(rel, INAT + "/observations/histogram?" + urllib.parse.urlencode(q), pause=1.1)


def inat(c):
    """Counts of observations by month: annotated Flowers (12=13) for every species, and annotated Colored Leaves (36=39),
    No Live Leaves (36=40) and Breaking Leaf Buds (36=37) for the deciduous genera pooled. Counts only, never records."""
    ids = {}
    for sp in SPECIES:
        t = None
        for q in names_of(sp):
            t = inat_taxon(c, f"inat/taxa/{slug(q)}.json", q.replace(" x ", " × "), ("species", "hybrid", "variety", "subspecies"))
            if t: break
        if not t: print("no iNaturalist taxon for", sp["name"]); continue
        ids[sp["key"]] = t["id"]
        for pk, pid in PLACES.items():
            histogram(c, f"inat/hist/{sp['key']}/flowers_{pk}.json", t["id"], pid, (12, 13))
        histogram(c, f"inat/hist/{sp['key']}/colored_se.json", t["id"], PLACES["se"], (36, 39))
        histogram(c, f"inat/hist/{sp['key']}/nolive_se.json", t["id"], PLACES["se"], (36, 40))
    gids = {}
    for g in RULES["deciduous_pool_genera"]:
        t = inat_taxon(c, f"inat/taxa/genus_{g}.json", g, ("genus",))
        if t: gids[g] = t["id"]
        else: print("no iNaturalist genus", g)
    pool = ",".join(str(gids[g]) for g in RULES["deciduous_pool_genera"] if g in gids)
    for pk, pid in PLACES.items():
        for name, term in (("colored", (36, 39)), ("nolive", (36, 40)), ("buds", (36, 37))):
            histogram(c, f"inat/pool/{name}_{pk}.json", pool, pid, term)
    json.dump({"species": ids, "pool_genera": gids}, open(os.path.join(c.root, "inat/ids.json"), "w"), indent=1)


# ------------------------------------------------------------------------------------------------------------------- wikidata
# On 5 December 2026 the Wikidata Query Service limited every client to one request a minute ("created during active wdqs
# outage"); a query waits a minute after the last request, and a refusal is retried a minute or more later.
WDQS_PAUSE = 61


def wikidata(c):
    names = set()
    for sp in SPECIES: names |= set(n.replace(" x ", " × ") for n in names_of(sp))
    names |= set(common_genera(c.root))
    vals = " ".join('"%s"' % n for n in sorted(names))
    q = """SELECT ?name ?item
  (GROUP_CONCAT(DISTINCT ?ftL; separator="|") AS ?foliage_type)
  (GROUP_CONCAT(DISTINCT ?cn; separator="|") AS ?common_en)
  (GROUP_CONCAT(DISTINCT ?fcL; separator="|") AS ?flower_colour)
WHERE {
  VALUES ?name { %s }
  ?item wdt:P225 ?name .
  OPTIONAL { ?item wdt:P10906 ?ft . ?ft rdfs:label ?ftL . FILTER(LANG(?ftL)="en") }
  OPTIONAL { ?item wdt:P1843 ?cn . FILTER(LANG(?cn)="en") }
  OPTIONAL { ?item wdt:P2827 ?fc . ?fc rdfs:label ?fcL . FILTER(LANG(?fcL)="en") }
} GROUP BY ?name ?item ORDER BY ?name""" % vals
    c.json("wikidata/traits.json", "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}),
           headers={"Accept": "application/sparql-results+json"}, pause=WDQS_PAUSE)


def utd(c):
    c.get("utd/RDS-2016-0005.zip", UTD, pause=2)


# ---------------------------------------------------------------------------------------------------------------- the planted
def trait_key(name):
    return re.sub(r"[^a-z0-9]+", "-", name.replace("×", "x").lower()).strip("-")


def member_list(cache_root):
    """(key, name, genus, trees) for each species of a common genus that the inventories plant and species.json does not hold."""
    have = {trait_key(n) for sp in SPECIES for n in names_of(sp)}
    out = []
    for g, d in sorted(members(cache_root).items()):
        for n, t in sorted(d.items(), key=lambda x: (-x[1], x[0])):
            if trait_key(n) not in have: out.append((trait_key(n), n, g, t))
    return out


def planted(c):
    """For the genus rows decided by what is planted: each other planted species of a common genus, its foliage type in Wikidata,
    and, where it has at least tally.member_min_trees trees, its Flora of Australia and VicFlora pages (into foa/member/ and
    vicflora/member/). Run after inventories."""
    ms = member_list(c.root)
    names = sorted({n for _, n, _, _ in ms})
    for i in range(0, len(names), 150):
        vals = " ".join('"%s"' % n for n in names[i:i + 150])
        q = """SELECT ?name ?item (GROUP_CONCAT(DISTINCT ?ftL; separator="|") AS ?foliage_type)
WHERE {
  VALUES ?name { %s }
  ?item wdt:P225 ?name .
  OPTIONAL { ?item wdt:P10906 ?ft . ?ft rdfs:label ?ftL . FILTER(LANG(?ftL)="en") }
} GROUP BY ?name ?item ORDER BY ?name""" % vals
        c.json(f"wikidata/members_{i // 150}.json", "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}),
               headers={"Accept": "application/sparql-results+json"}, pause=WDQS_PAUSE)
    for k, n, g, t in ms:
        if t < RULES["tally"]["member_min_trees"]: continue
        hit = foa_hit(c, [n])
        if hit: c.json(f"foa/member/{k}.json", "https://profiles.ala.org.au/opus/foa/profile/%s/json" % hit["profileId"], pause=0.7)
        hit = vf_hit(c, [n])
        if hit: vf_profile(c, f"vicflora/member/{k}.json", hit)


PARTS = {"inventories": inventories, "names": names, "austraits": austraits, "foa": foa, "vicflora": vicflora, "infra": infra,
         "inat": inat, "wikidata": wikidata, "utd": utd, "planted": planted, "cos_list": cos_list}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--only", default=",".join(PARTS))
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    c = Cache(os.path.abspath(a.cache), a.refresh)
    for p in a.only.split(","):
        print("==", p, flush=True)
        PARTS[p](c)
    if "inventories" in a.only.split(","):
        print("common genera:", " ".join(common_genera(c.root)))
