#!/usr/bin/env python3
"""Build shared/nature/trees.json, the trait table the page draws each tree from, from the sources fetch.py cached.

    python3 -I tools/nature/trees/build.py --cache DIR [--cache DIR2 ...] [--out shared/nature/trees.json] [--report FILE]
    python3 -I tools/nature/trees/build.py --cache DIR --check     # rebuild and compare with the committed file

Inputs, all in this folder unless named: species.json (the 100 species), rules.json (every mapping from a source's words to the table's
values, written down once), cells.json (the passages read by hand: each one quoted, and the quote checked against the cached
text), photos.json (photographs measured with photos.py for autumn colour and for how much of a crown its blossom covers). Nothing else is read, so a value with no source
in the cache cannot reach the table: a cell nobody can source is null. Two files from the repository weigh what is planted:
docs/natural-world/melbourne-tree-taxa.csv (Melbourne's ten council inventories by accepted name, rules.json tally) and
tools/bake/trees/names.csv (the Atlas's names for the councils' spellings). Stdlib only.
"""
import argparse, collections, colorsys, csv, gzip, html, io, json, math, os, re, statistics, sys, urllib.parse, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SPECIES = json.load(open(os.path.join(HERE, "species.json")))["species"]
RULES = json.load(open(os.path.join(HERE, "rules.json")))
CELLS = json.load(open(os.path.join(HERE, "cells.json")))
PHOTOS = json.load(open(os.path.join(HERE, "photos.json")))
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FORMS = RULES["forms"]
BARKS = RULES["barks"]
PROBLEMS = []          # things a person must look at; printed and written to the report
WORD_ROWS = {}         # (group, word): what the rows saying that word alone measure, for the report
PALETTES = {}          # the foliage words' colours, group by group, as build() derived them; written to the report
FOLIAGE_FEW = []       # taxa with foliage photographs, but fewer than rules.json foliage_photo.min_photos; written to the report


def problem(msg):
    PROBLEMS.append(msg)


# ------------------------------------------------------------------------------------------------------------------ the cache
class Cache:
    def __init__(self, roots):
        self.roots = roots
        self.manifest = {}
        for r in roots:
            p = os.path.join(r, "manifest.json")
            if os.path.exists(p):
                for k, v in json.load(open(p)).items():
                    # a later cache's response replaces an earlier one's, unless it failed and the earlier one did not
                    if v["status"] == 200 or (self.manifest.get(k) or {}).get("status") != 200:
                        self.manifest[k] = {**v, "root": r}

    def path(self, rel):
        m = self.manifest.get(rel)
        if m: return os.path.join(m["root"], rel)
        for r in self.roots:
            if os.path.exists(os.path.join(r, rel)): return os.path.join(r, rel)
        return None

    def ok(self, rel):
        m = self.manifest.get(rel)
        return bool(m and m["status"] == 200 and self.path(rel))

    def json(self, rel):
        return json.load(open(self.path(rel))) if self.ok(rel) else None

    def url(self, rel):
        return (self.manifest.get(rel) or {}).get("url")

    def date(self, rel):
        return ((self.manifest.get(rel) or {}).get("fetched") or "")[:10]


def clean(s):
    """HTML to plain text, as quotes are matched against it."""
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def squash(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def slug(s):
    return "".join(c if c.isalnum() else "_" for c in s.replace("×", "x"))


def names_of(sp):
    return [sp["name"]] + [a for a in sp["aliases"] if "'" not in a and "‘" not in a and "cv." not in a]


def months_str(ms):
    return ", ".join(MONTHS[m - 1] for m in ms)


def hist_str(h):
    return " ".join(f"{MONTHS[i]} {v}" for i, v in enumerate(h))


# ------------------------------------------------------------------------------------------------------------ species by name
def binomial(s):
    """A council's spelling to 'genus epithet' (or 'genus x epithet'), lower case, cultivars and varieties dropped."""
    s = s.replace("×", " x ").replace("‘", "'").replace("’", "'")
    s = re.sub(r"'[^']*'?", " ", s)
    w = [x for x in re.split(r"\s+", s.strip()) if x]
    if len(w) < 2: return None
    g = w[0].capitalize()
    g = RULES["genus_synonyms"].get(g, g)
    if w[1].lower() == "x" and len(w) > 2: return f"{g} x {w[2].lower()}".lower()
    return f"{g} {w[1].lower()}".lower()


KEY_BY_BINOMIAL = {}
for _sp in SPECIES:
    for _n in names_of(_sp) + [c["spelling"] for v in _sp["council"].values() for c in v]:
        b = binomial(_n)
        if b: KEY_BY_BINOMIAL.setdefault(b, _sp["key"])
for _sp_spelling, _key in RULES["inventory_spellings"].items():
    if binomial(_sp_spelling): KEY_BY_BINOMIAL[binomial(_sp_spelling)] = _key


EXACT = {x["spelling"].lower(): s["key"] for s in SPECIES for v in s["council"].values() for x in v}
EXACT.update({k.lower(): v for k, v in RULES["inventory_spellings"].items()})
GENUS_BY_KEY = {s["key"]: s["name"].split()[0] for s in SPECIES}


def key_of(spelling):
    if (spelling or "").strip().lower() in EXACT: return EXACT[spelling.strip().lower()]
    b = binomial(spelling or "")
    return KEY_BY_BINOMIAL.get(b) if b else None


def genus_of(spelling):
    """The genus a council's spelling names, after rules.json genus_synonyms."""
    w = (spelling or "").replace("×", " ").split()
    if not w: return None
    g = w[0].strip().capitalize()
    return RULES["genus_synonyms"].get(g, g)


def number(s):
    m = re.match(r"\s*(\d+(?:\.\d+)?)", s or "")
    return float(m.group(1)) if m else None


# ---------------------------------------------------------------------------------------------------------------- inventories
def load_inventories(c):
    inv = {"sydney": [], "melbourne": [], "portphillip": []}
    d = os.path.dirname(c.path("inventories/cos/count.json"))
    for f in sorted(os.listdir(d)):
        if f.startswith("page_"):
            for ft in json.load(open(os.path.join(d, f)))["features"]:
                a = ft["attributes"]
                inv["sydney"].append((a.get("SpeciesName") or "", a.get("CommonName") or "", a.get("TreeHeight")))
    for r in c.json("inventories/com/trees.json"):
        inv["melbourne"].append((r.get("scientific_name") or "", r.get("common_name") or "", None))
    raw = open(c.path("inventories/portphillip/trees.csv"), "rb").read().decode("cp1252")
    for r in csv.DictReader(io.StringIO(raw)):
        inv["portphillip"].append((r["species"] or "", r["common"] or "", number(r["height"])))
    return inv


def inventory_facts(c, inv):
    """Counts, common names and measured heights by species key and by genus."""
    f = {"count": collections.defaultdict(collections.Counter), "common": collections.defaultdict(lambda: collections.defaultdict(collections.Counter)),
         "height": collections.defaultdict(lambda: collections.defaultdict(list)), "genus": collections.defaultdict(collections.Counter),
         "gheight": collections.defaultdict(lambda: collections.defaultdict(list)), "unmatched": collections.defaultdict(collections.Counter)}
    nm = load_names_csv()
    for city, rows in inv.items():
        for sp, cn, h in rows:
            # a spelling species.json does not read is read through names.csv, as planted_members reads it
            k = key_of(sp) or ROW_OF_NAME.get(trait_key(nm.get(spelling_key(sp), "")))
            # a spelling that names a species row counts to that row's genus, so a slip in the genus ("Harpulia pendula")
            # or an old one ("Caesalpinia ferrea") counts where its species does
            g = GENUS_BY_KEY.get(k) or genus_of(sp)
            if g: f["genus"][city][g] += 1
            if g and h and h > 0: f["gheight"][g][city].append(h)
            if not k:
                f["unmatched"][city][sp] += 1; continue
            f["count"][city][k] += 1
            if cn.strip(): f["common"][k][city][cn.strip()] += 1
            if h and h > 0: f["height"][k][city].append(h)
    # the top fifty of each research inventory, as spelt, against species.json
    for city in ("sydney", "melbourne"):
        top = collections.Counter(sp for sp, _, _ in inv[city]).most_common(50)
        listed = {x["spelling"] for s in SPECIES for x in s["council"][city]}
        for sp, n in top:
            if sp not in listed and key_of(sp) is None: problem(f"{city}: '{sp}' ({n} trees) is now in the top fifty but not in species.json")
        now = {sp for sp, _ in top}
        for sp in sorted(listed - now): problem(f"{city}: '{sp}' is in species.json but no longer in the inventory's top fifty")
    return f


# ---------------------------------------------------------------------------------------------------------------------- names
def name_src(c, sp):
    parts, ok = [], False
    want = sp["name"].replace("×", "x").replace(" ", "").lower()
    spellings = [(city, x["spelling"]) for city, v in sp["council"].items() for x in v]
    for city, q in spellings + [("", sp["name"])]:
        a = c.json(f"names/ala/{slug(q)}.json") or {}
        if a.get("success"):
            sci = a.get("scientificName", "")
            core = re.sub(r"\s*'[^']*'", "", sci).replace("×", "x").replace(" ", "").lower()
            if core == want: ok = True
            if q != sp["name"] or not parts:
                parts.append(f"'{q}'{' (' + ('City of Sydney' if city == 'sydney' else 'City of Melbourne') + ')' if city else ''} → {sci}"
                             f" ({a.get('matchType')}{', ' + a['synonymType'] if a.get('synonymType') else ''})")
    w = c.json(f"names/wcvp/{slug(sp['name'])}.json") or {}
    u = w.get("usage") or {}
    wtxt = ""
    if u:
        acc = u["name"] if u.get("status") == "accepted" else next((x["name"] for x in u.get("classification", []) if x.get("status") == "accepted" and x.get("rank") == u.get("rank")), "")
        if u.get("status") != "accepted":
            acc = (w.get("usage", {}).get("accepted") or {}).get("name") or acc
        wtxt = f"; WCVP 16 (ChecklistBank dataset 2232): {u['name']} {u.get('status')}" + (f", accepted name {acc}" if acc and acc != u["name"] else "")
        if u.get("status") == "accepted" and u["name"].replace("×", "x").replace(" ", "").lower() == want: ok = True
    if not ok: problem(f"name {sp['name']}: neither the APC (ALA) nor WCVP match returns it as written")
    if sp.get("tally"):
        how = f". Accepted name as Melbourne's tally gives it from the Atlas of Living Australia ({RULES['tally']['path']}: {sp['tally']:,} trees)"
    elif sp.get("bush_ha") is not None or sp.get("cos_trees") is not None:
        how = ". Accepted name as " + " and ".join(x for x in (
            f"Sydney's bush tally gives it from BioNet's names through the Atlas of Living Australia ({RULES['bush']['path']}: {sp['bush_ha']:,.0f} ha)"
            if sp.get("bush_ha") is not None else "",
            f"the City of Sydney's tally gives it from the Atlas of Living Australia (docs/natural-world/sydney-tree-taxa.csv: {sp['cos_trees']:,} trees)"
            if sp.get("cos_trees") is not None else "") if x)
    else:
        how = ". Accepted name as research-plants.md section 2.7 matched it"
    return "APC by the ALA's name matching (api.ala.org.au/namematching): " + "; ".join(dict.fromkeys(parts)) + wtxt + how


# ------------------------------------------------------------------------------------------------------------------ austraits
AT_TRAITS = {"leaf_phenology", "flowering_time", "flower_colour", "plant_height", "plant_growth_form", "bark_morphology_eucalyptus", "plant_canopy_form"}


def load_austraits(c, genera, extra=None):
    """AusTraits' observed means for each species (and, with extra {name: key}, for other planted species), and by genus."""
    want = {n.replace("×", "x"): k for n, k in (extra or {}).items()}
    for sp in SPECIES:
        for n in names_of(sp): want[n.replace("×", "x")] = sp["key"]
    out = collections.defaultdict(dict)
    gout = collections.defaultdict(lambda: collections.defaultdict(list))
    with gzip.open(c.path("austraits/austraits-8.0.0-observed-means.csv.gz"), "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["trait_name"] not in AT_TRAITS: continue
            k = want.get(r["taxon_name"].replace("×", "x"))
            if k:
                prev = out[k].get(r["trait_name"])
                # several spellings of one species (the plane has six): keep the one with the most records
                if not prev or int(r["n_records"] or 0) > int(prev["n_records"] or 0):
                    out[k][r["trait_name"]] = r
            if r["genus"] in genera and r["taxon_rank"] == "species":
                gout[r["genus"]][r["trait_name"]].append(r)
    return out, gout


def at_counts(r):
    """'deciduous (3); semi_deciduous (1)' -> {'deciduous': 3, 'semi_deciduous': 1}"""
    out = {}
    for part in (r.get("value_count") or "").split(";"):
        m = re.match(r"\s*(.+?)\s*\((\d+)\)\s*$", part)
        if m: out[m.group(1)] = int(m.group(2))
    return out


def at_src(r, what):
    return f"AusTraits 8.0.0, {r['trait_name']} of {r['taxon_name']}: {what} (n_records {r['n_records']}; dataset_id {r['dataset_id']})"


# ---------------------------------------------------------------------------------------------------------------------- texts
def load_texts(c):
    """Flora of Australia profiles (by attribute) and VicFlora profiles, as plain text, for species and genera."""
    foa, vf = {}, {}
    for rel in c.manifest:
        if rel.startswith("foa/profile/") and c.ok(rel):
            p = c.json(rel); p = p.get("profile", p)
            key = rel.split("/")[-1][:-5]
            att = {a.get("title"): clean(a.get("text")) for a in p.get("attributes", []) if a.get("text")}
            foa[key] = {"uuid": p.get("uuid"), "name": p.get("scientificName"), "att": att, "url": f"https://profiles.ala.org.au/opus/foa/profile/{p.get('uuid')}"}
        if rel.startswith("vicflora/profile/") and c.ok(rel):
            d = (c.json(rel) or {}).get("data") or {}
            key = rel.split("/")[-1][:-5]
            profs = d.get("taxonConceptProfiles") or []
            vf[key] = {"text": clean(profs[0]["profile"]) if profs else "", "phen": d.get("taxonConceptPhenology") or [],
                       "id": json.loads(c.manifest[rel]["post"])["variables"]["id"], "described": bool(profs) and 'class="description"' in profs[0]["profile"]}
    # a page that only points to a subspecies, variety or form, or defers its description to its subspecies' pages, gives way
    # to that taxon's page, the typical subspecies' in the second case (fetch.py infra)
    for rel in sorted(c.manifest):
        if rel.startswith("foa/infra/") and c.ok(rel):
            key = rel.split("/")[2]
            d = (foa.get(key) or {}).get("att", {}).get("Description", "")
            defers = not d.startswith("See ") and re.search(r"see subspecies (?:profiles|descriptions)", d, re.I)
            if not (d.startswith("See ") or defers): continue
            p = c.json(rel); p = p.get("profile", p)
            att = {a.get("title"): clean(a.get("text")) for a in p.get("attributes", []) if a.get("text")}
            if att.get("Description"):
                # a page that only points elsewhere gives way; one that has a description of its own keeps it, and the
                # typical subspecies' page is kept beside it as 'subsp_<key>', for a passage in cells.json to name in 'of'
                foa["subsp_" + key if defers else key] = {
                    "uuid": p.get("uuid"), "name": p.get("scientificName"), "att": att,
                    "url": f"https://profiles.ala.org.au/opus/foa/profile/{p.get('uuid')}", "for": foa[key]["name"]}
        if rel.startswith("vicflora/infra/") and c.ok(rel):
            key = rel.split("/")[2]
            if key not in vf or vf[key]["described"]: continue
            d = (c.json(rel) or {}).get("data") or {}
            profs = d.get("taxonConceptProfiles") or []
            if profs and 'class="description"' in profs[0]["profile"]:
                vf[key] = {"text": clean(profs[0]["profile"]), "phen": d.get("taxonConceptPhenology") or [], "described": True,
                           "id": json.loads(c.manifest[rel]["post"])["variables"]["id"], "name": rel.split("/")[3][:-5].replace("__", ". ").replace("_", " ")}
    return foa, vf


def first_sentence(t):
    """Up to the first full stop that ends a sentence (followed by a capital or the end), so 'to c. 15 m' stays whole."""
    m = re.match(r"(.+?\.)(?=\s+[A-Z(]|\s*$)", t or "")
    return m.group(1) if m else (t or "")


def text_of(src, key, attr, foa, vf):
    if src == "foa": return (foa.get(key) or {}).get("att", {}).get(attr or "Description", "")
    if src == "vicflora": return (vf.get(key) or {}).get("text", "")
    return ""


def cite_text(src, key, attr, quote, foa, vf):
    if src == "foa":
        p = foa[key]
        return f"Flora of Australia online, {p['name']} ({p['url']}), {attr or 'Description'}: '{quote}'"
    if src == "vicflora":
        return f"VicFlora, {vf[key].get('name') or key_name(key)} (taxon concept {vf[key]['id']}), profile: '{quote}'"
    raise ValueError(src)


def key_name(key):
    if key.startswith(("genus_", "family_")): return key.split("_", 1)[1]
    return next(s["name"] for s in SPECIES if s["key"] == key)


# ---------------------------------------------------------------------------------------------------------------- inaturalist
def hist(c, rel):
    d = c.json(rel)
    if not d: return None
    h = d["results"]["month_of_year"]
    return [int(h.get(str(m), 0)) for m in range(1, 13)]


def peak_months(h, frac):
    """Months whose count, smoothed over the months either side (weights 1, 2, 1, around the year), is at least frac of
    the smoothed peak: so that a month's gap in a few dozen observations does not split one season into two."""
    if not h or not max(h): return []
    sm = [(h[i - 1] + 2 * h[i] + h[(i + 1) % 12]) / 4 for i in range(12)]
    top = max(sm)
    return [m + 1 for m, v in enumerate(sm) if v >= frac * top]


def circ_mean(h):
    """The count-weighted circular mean month, 1 to 12.99."""
    x = sum(v * math.cos(2 * math.pi * i / 12) for i, v in enumerate(h))
    y = sum(v * math.sin(2 * math.pi * i / 12) for i, v in enumerate(h))
    return (math.atan2(y, x) / (2 * math.pi) * 12) % 12 + 1


def circ_diff(a, b):
    d = abs(a - b) % 12
    return min(d, 12 - d)


INAT_PLACES = "places 142327 (Greater Sydney Area), 7858 (Melbourne) and 6825, 7830, 12986 (New South Wales, Victoria, Australian Capital Territory)"


def inat_cite(c, rel, what, h):
    return f"iNaturalist observations histogram ({c.url(rel)}, fetched {c.date(rel)}): {what}, observations by month {hist_str(h)}"


# ----------------------------------------------------------------------------------------------------------- months from text
SEASON = {k: v for k, v in RULES["seasons"].items() if k != "about"}
MONTH_WORDS = {m.lower(): i + 1 for i, m in enumerate(MONTHS)}
MONTH_WORDS.update({w.lower(): i + 1 for i, w in enumerate("January February March April May June July August September October November December".split())})
MONTH_WORDS.update({"sept": 9})


def term_months(t):
    """'late summer' -> [2]; 'spring' -> [9, 10, 11]; 'October' -> [10]. Returns (first, last) month numbers or None."""
    t = t.strip().lower().rstrip(".")
    m = re.match(r"(early|mid|late)?[\s-]*(summer|autumn|winter|spring)$", t)
    if m:
        s = SEASON[m.group(2)]
        if m.group(1) == "early": return (s[0], s[0])
        if m.group(1) == "mid": return (s[1], s[1])
        if m.group(1) == "late": return (s[2], s[2])
        return (s[0], s[2])
    m = re.match(r"(early|mid|late)?[\s-]*([a-z]+)$", t)
    if m and m.group(2) in MONTH_WORDS:
        x = MONTH_WORDS[m.group(2)]; return (x, x)
    return None


def span(a, b):
    out, m = [], a
    while True:
        out.append(m)
        if m == b: return out
        m = m % 12 + 1


def parse_months(phrase):
    """'July–October (–November)' -> [7, 8, 9, 10]; 'late summer–autumn' -> [2, 3, 4, 5]; 'winter–spring' -> [6..11].
    Parenthesised months (the occasional ones) are left out; 'and' and commas join ranges."""
    p = re.sub(r"\([^)]*\)", " ", phrase)
    p = p.replace("—", "–").replace("-", "–") if "–" not in p else p.replace("—", "–")
    out = []
    for part in re.split(r",|\band\b|\bor\b|;", p):
        part = part.strip().strip(".")
        if not part: continue
        ends = [x for x in re.split(r"\s*–\s*|\s+to\s+", part) if x.strip()]
        tm = [term_months(x) for x in ends]
        if not tm or any(x is None for x in tm): return None
        a, b = tm[0][0], tm[-1][1]
        for m in span(a, b):
            if m not in out: out.append(m)
    return sorted(out) or None


# --------------------------------------------------------------------------------------------------------------------- colours
def hex2rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def rgb2hex(c):
    return "#" + "".join(f"{max(0, min(255, round(x * 255))):02x}" for x in c)


def lin(x):
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def gam(x):
    return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055


def mix(hexes):
    """The mean of palette colours in linear light."""
    cs = [[lin(v) for v in hex2rgb(h)] for h in hexes]
    return rgb2hex([gam(sum(c[i] for c in cs) / len(cs)) for i in range(3)])


def lab(hexc):
    """CIELAB (D65) of an sRGB colour."""
    r, g, b = [lin(v) for v in hex2rgb(hexc)]
    xyz = (0.4124 * r + 0.3576 * g + 0.1805 * b, 0.2126 * r + 0.7152 * g + 0.0722 * b, 0.0193 * r + 0.1192 * g + 0.9505 * b)
    f = lambda t: t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = (f(v / n) for v, n in zip(xyz, (0.95047, 1.0, 1.08883)))
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def lch(hexc):
    L, a, b = lab(hexc)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def from_lch(L, C, h):
    """sRGB hex of a CIELAB lightness, chroma and hue, clipped to the gamut."""
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    fy = (L + 16) / 116
    finv = lambda t: t ** 3 if t > 6 / 29 else 3 * (6 / 29) ** 2 * (t - 4 / 29)
    X, Y, Z = 0.95047 * finv(fy + a / 500), finv(fy), 1.08883 * finv(fy - b / 200)
    rgb = (3.2406 * X - 1.5372 * Y - 0.4986 * Z, -0.9689 * X + 1.8758 * Y + 0.0415 * Z, 0.0557 * X - 0.2040 * Y + 1.0570 * Z)
    return rgb2hex([gam(max(0.0, min(1.0, v))) for v in rgb])


def lch_middle(hexes, weights=None):
    """The middle of colours in CIELAB: the median of their lightness and chroma (with weights, the weighted mean), and their
    mean hue weighted by chroma, so that colours of different hue do not meet in a grey that none of them is."""
    w = weights or [1.0] * len(hexes)
    ls = [lch(h) for h in hexes]
    if weights is None:
        L, C = statistics.median(l[0] for l in ls), statistics.median(l[1] for l in ls)
    else:
        L, C = (sum(wi * l[i] for wi, l in zip(w, ls)) / sum(w) for i in (0, 1))
    x = sum(wi * l[1] * math.cos(math.radians(l[2])) for wi, l in zip(w, ls))
    y = sum(wi * l[1] * math.sin(math.radians(l[2])) for wi, l in zip(w, ls))
    return from_lch(L, C, math.degrees(math.atan2(y, x)) % 360)


def palette_words(text, palette):
    """Palette words found in text, longest first, each place used once, in order of appearance."""
    found, taken = [], [False] * len(text)
    low = text.lower()
    for w in sorted(palette, key=len, reverse=True):
        for m in re.finditer(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low):
            if any(taken[m.start():m.end()]): continue
            for i in range(m.start(), m.end()): taken[i] = True
            found.append((m.start(), w))
    return [w for _, w in sorted(found)]


# ---------------------------------------------------------------------------------------------------------------- hand passages
def checked_cell(key, col, foa, vf):
    """A passage read by hand from cells.json: check the quote against the cached text, and return (cell, citation)."""
    cell = (CELLS.get(key) or {}).get(col)
    if not cell: return None, None
    txt = text_of(cell["src"], key if not cell.get("of") else cell["of"], cell.get("attr"), foa, vf)
    quotes = cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]]
    for q in quotes:
        if squash(q) not in squash(txt):
            problem(f"{key}.{col}: the quote is not in {cell['src']} {cell.get('attr') or ''}: '{q}'"); return None, None
    cite = " … ".join(cite_text(cell["src"], cell.get("of") or key, cell.get("attr"), q, foa, vf) for q in quotes)
    return cell, cite


def check_words(key, col, cell, value, rules):
    """The words a hand passage maps through must all be in its quote, and a rule in rules.json must map exactly those words
    to the value given."""
    q = squash(" ".join(cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]]))
    words = [w.lower() for w in cell.get("words") or []]
    if not words: problem(f"{key}.{col}: no words given for the mapping"); return False
    for w in words:
        if w not in q: problem(f"{key}.{col}: word '{w}' is not in the quote"); return False
    hit = [r for r in rules if sorted(r["words"]) == sorted(words)]
    if not hit or hit[0]["value"] != value:
        problem(f"{key}.{col}: rules.json maps {words} to {hit[0]['value'] if hit else 'nothing'}, not {value}"); return False
    return True


# --------------------------------------------------------------------------------------------------------------------- the rows
def common_name(key, foa, facts, wd):
    """A common name the councils use that a reference also gives: the Flora of Australia's, else Wikidata's. Failing that,
    the Flora's first name; else the councils' own name if they give it to at least half the species' trees (so a
    cultivar's name does not stand for the species); else Wikidata's first English name."""
    norm = lambda n: re.sub(r"[^a-z]+", " ", n.lower().replace("’", "'").replace("'", "")).strip()
    bad = lambda n: " or " in n.lower() or "'" in n or "‘" in n or not re.search(r"[a-z]", n) or norm(n) in ("not applicable", "x", "unknown")
    inv = {"sydney": "City of Sydney trees (cos-trees), CommonName", "melbourne": "City of Melbourne trees (com-trees), common_name",
           "portphillip": "City of Port Phillip trees, common"}
    council, where, total = collections.Counter(), {}, 0
    for city in ("melbourne", "sydney", "portphillip"):
        for n, k in facts["common"][key][city].items():
            total += k
            if bad(n): continue
            council[norm(n)] += k
            where.setdefault(norm(n), (city, n))
    def used(names):
        for n, k in council.most_common():
            for x in names:
                if norm(x) == n or norm(x).startswith(n + " "):
                    return (x if norm(x) == n else where[n][1]), n, k
        return None
    p = foa.get(key)
    cn = (p or {}).get("att", {}).get("Common Name")
    fnames = [x.strip() for x in re.split(r"[;,.]", cn) if x.strip()] if cn else []
    w = wd.get(key) or {}
    wnames = w.get("common") or []
    for names, ref in ((fnames, f"Flora of Australia online, {p['name']} ({p['url']}), Common Name: '{cn}'" if p else ""),
                       (wnames, f"Wikidata {w.get('item')} ({w.get('name')}), taxon common names (P1843, en): {wnames}")):
        hit = names and used(names)
        if hit:
            x, n, k = hit
            city, spelt = where[n]
            return sentence_case(x), f"{ref}; '{x}' is the one the councils use most ({k:,} trees; {inv[city]}: '{spelt}')"
    if fnames:
        return sentence_case(fnames[0]), f"Flora of Australia online, {p['name']} ({p['url']}), Common Name: '{cn}', the first named"
    if council:
        n, k = council.most_common(1)[0]
        if k >= total / 2:
            city, spelt = where[n]
            return sentence_case(spelt), f"{inv[city]}: '{spelt}' on {k:,} of the inventories' {total:,} trees of this species, the commonest name"
    if wnames:
        return sentence_case(wnames[0]), f"Wikidata {w['item']} ({w['name']}), taxon common name (P1843, en): '{wnames[0]}', the first given"
    return None, None


def sentence_case(s):
    keep = {w.lower(): w for w in RULES["proper_words"]}
    ws = re.split(r"(\s+|-)", s.strip())
    out = []
    for i, w in enumerate(ws):
        lw = w.lower()
        if lw in keep: out.append(keep[lw])
        elif i == 0: out.append(w[:1].upper() + w[1:].lower())
        else: out.append(lw)
    return "".join(out)


def decide_evergreen(sp, at, foa, vf, wd, utd):
    """Votes on whether the tree keeps its leaves, weighted: the floras' own words for the species count 2; AusTraits, Wikidata's
    foliage type, the Urban Tree Database's tree type (its row for the genus, 'Genus spp.', where it has none for the species) and
    a genus-level passage read by hand (cells.json) count 1 each. A planted species with no row takes the genus- or family-level
    passage of its genus's species rows, unless that passage says semi-deciduous. A species a flora's own sentence calls
    semi-deciduous, or that a genus passage read by hand calls so where no flora sentence for the species says otherwise, is
    'semi': null, with the months its crown thins in `semi`. Deciduous needs at least two sources and more weight than
    evergreen; evergreen needs more weight than deciduous; a tie is null."""
    k = sp["key"]
    votes = collections.defaultdict(list)          # value -> [(source, weight, citation)]
    r = at.get(k, {}).get("leaf_phenology")
    if r:
        cnt = at_counts(r)
        if cnt:
            top = max(cnt.values()); best = [x for x, v in cnt.items() if v == top]
            if len(best) == 1:
                v = {"evergreen": "evergreen", "deciduous": "deciduous", "semi_deciduous": "semi", "facultatively_deciduous": "semi"}.get(best[0])
                if v: votes[v].append(("austraits", 1, at_src(r, r["value_count"])))
    for src, txt in (("foa", first_sentence((foa.get(k) or {}).get("att", {}).get("Description", ""))),
                     ("vicflora", first_sentence((vf.get(k) or {}).get("text", "")))):
        if not txt: continue
        low = txt.lower()
        v = None
        if re.search(r"semi[\s-]*-?\s*deciduous|s emi-deciduous", low): v = "semi"
        # 'sometimes deciduous' (or occasionally, rarely) says the tree mostly keeps its leaves without saying it does: no vote
        elif re.search(r"(?<!sometimes )(?<!occasionally )(?<!rarely )\bdeciduous\b", low): v = "deciduous"
        elif re.search(r"\bevergreen\b", low): v = "evergreen"
        if v: votes[v].append((src, 2, cite_text(src, k, "Description" if src == "foa" else None, txt, foa, vf)))
    w = wd.get(k) or {}
    for ft in (w.get("foliage") or []):
        v = {"evergreen plant": "evergreen", "deciduous plant": "deciduous", "semi-deciduous plant": "semi"}.get(ft.lower())
        if v: votes[v].append(("wikidata", 1, f"Wikidata {w['item']} ({w['name']}), foliage type (P10906): {ft}"))
    u = utd.get(k) or utd.get("genus_" + k.split("-")[0].capitalize())
    if u:
        v = {"BD": "deciduous", "BE": "evergreen", "CE": "evergreen", "CD": "deciduous", "PE": "evergreen"}.get(u["code"][:2])
        of = "" if u is utd.get(k) else ", the database's row for the genus, since it has none for the species"
        if v: votes[v].append(("utd", 1, f"USFS Urban Tree Database (RDS-2016-0005), {u['file']}: {u['name']} tree type {u['code']}{of}"))
    cell, cite = checked_cell(k, "evergreen", foa, vf)
    if not cell and k not in {s["key"] for s in SPECIES}:
        # a planted species with no row of its own: the genus or family passage its genus's species rows use
        for sk in sorted(CELLS):
            ev = (CELLS[sk].get("evergreen") if isinstance(CELLS[sk], dict) else None) or {}
            if sk.split("-")[0] == k.split("-")[0] and ev.get("of") and ev.get("value") != "semi" and sk in {s["key"] for s in SPECIES}:
                cell, cite = checked_cell(sk, "evergreen", foa, vf)
                break
    if cell:
        votes[cell["value"]].append((cell["src"] + ":" + (cell.get("of") or k), 1 if (cell.get("of") or "").startswith(("genus_", "family_")) else 2, cite))
    own = [x for x in votes["deciduous"] + votes["evergreen"] if x[1] == 2]
    sem = [x for x in votes["semi"] if x[1] == 2 or (x[0].startswith(("foa:", "vicflora:")) and not own)]
    if sem:
        word = cos_vote(k)[2]
        if word: COS_NOTES["evergreen_semi"].append((k, word))
        others = [c for v in ("deciduous", "evergreen") for _, _, c in votes[v]]
        return "semi", ("Null, because semi-deciduous: neither evergreen nor bare holds, and `semi` gives the months the crown thins. "
                        + "; ".join(c for _, _, c in votes["semi"]) + (". Also: " + "; ".join(others) if others else "")), votes
    v, txt = settle(votes)
    lv, lcite, word = cos_vote(k)
    if word:
        if v is None and lv:
            votes[lv].append(("cos_list", 1, lcite))
            v2, txt2 = settle(votes)
            if v2 is not None:
                COS_NOTES["evergreen_filled"].append((k, v2, word))
                return v2, txt2, votes
            votes[lv].pop()
            COS_NOTES["evergreen_open"].append((k, word, txt or "no other source"))
        elif v is None:
            COS_NOTES["evergreen_open"].append((k, word, txt or "no other source"))
        else:
            agree = lv is not None and (lv == "evergreen") == v
            COS_NOTES["evergreen_agree" if agree else "evergreen_disagree"].append((k, v, word))
    return v, txt, votes


def settle(votes):
    """The value the votes give, and its citation: deciduous needs at least two sources and more weight than evergreen;
    evergreen needs more weight than deciduous; else null."""
    D = sum(w for _, w, _ in votes["deciduous"]); E = sum(w for _, w, _ in votes["evergreen"])
    nD = len({s for s, _, _ in votes["deciduous"]})
    dtxt = "; ".join(c for _, _, c in votes["deciduous"]); etxt = "; ".join(c for _, _, c in votes["evergreen"])
    if D > E and nD >= 2:
        return False, f"Deciduous (weight {D} to {E}): " + dtxt + (f". Against: {etxt}" if etxt else "")
    if E > D:
        return True, f"Evergreen (weight {E} to {D}): " + etxt + (f". Against: {dtxt}" if dtxt else "")
    if D or E:
        return None, f"Left null: the sources do not settle it (deciduous {D}, evergreen {E}, from {nD} source(s) for deciduous). " + \
            "; ".join(x for x in (("Deciduous: " + dtxt) if dtxt else "", ("Evergreen: " + etxt) if etxt else "") if x)
    return None, None


def months_from_text(k, foa, vf):
    """Flowering months from VicFlora's 'Flowers …' sentence, else the Flora of Australia's Phenology."""
    t = (vf.get(k) or {}).get("text", "")
    # VicFlora abbreviates months with a full stop ('Flowers Oct.–Dec.'): such a stop does not end the sentence when a range goes on
    m = re.search(r"Flowers? (?:mainly |mostly |chiefly |usually )?((?:early |mid |late |mid-|late-|early-)?(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|spring|summer|autumn|winter)"
                  r"(?:[^.;]|(?<=Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.(?=\s*(?:–|-|—|to\b|and\b|or\b|,)))*)", t)
    if m:
        ms = parse_months(m.group(1))
        if ms: return ms, cite_text("vicflora", k, None, m.group(0).strip(), foa, vf)
    p = (foa.get(k) or {}).get("att", {}).get("Phenology", "")
    m = re.search(r"Flowers? (?:mainly |mostly |chiefly |usually |recorded )?(\(?[^.;]*)", p)
    if m:
        ms = parse_months(m.group(1))
        if ms: return ms, cite_text("foa", k, "Phenology", m.group(0).strip(), foa, vf)
    return None, None


def flower_cell(sp, at, foa, vf, c, flowers=None):
    k = sp["key"]
    pal = RULES["palettes"]["flower"]
    cell, cite = checked_cell(k, "flower", foa, vf)
    colour = csrc = None
    if cell and cell.get("none"):
        return None, f"Null: the flowers do not show from a distance ({cell['none']}): {cite}"
    if cell:
        ws = cell.get("words") or palette_words(" ".join(cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]]), pal)
        for w in ws:
            if w not in pal: problem(f"{k}.flower: '{w}' is not in the flower palette")
        ws = [w for w in ws if w in pal]
        if not ws: problem(f"{k}.flower: no palette word in the quote"); return None, None
        if pal[ws[0]] is None:
            return None, f"Null: the flowers are {ws[0]} (rules.json: a green flower does not show from a distance): {cite}"
        colour, csrc = pal[ws[0]], f"colour '{ws[0]}' → {pal[ws[0]]} (rules.json flower palette; the first colour named): {cite}"
    else:
        r = at.get(k, {}).get("flower_colour")
        if r:
            cnt = at_counts(r)
            top = max(cnt.values()) if cnt else 0
            best = [x for x, v in cnt.items() if v == top]
            if len(best) == 1:
                v = RULES["palettes"]["austraits_flower"].get(best[0], "missing")
                if v == "missing": problem(f"{k}.flower: AusTraits class {best[0]} not in rules.json")
                elif v is None:
                    return None, "Null: " + at_src(r, f"{r['value_count']}; rules.json: a {best[0]} flower does not show from a distance")
                else: colour, csrc = v, f"class '{best[0]}' → {v} (rules.json): " + at_src(r, r["value_count"])
    if not colour and not cell:
        colour, csrc = photo_flower(k, flowers or {})
    if not colour: return None, None
    # months: iNaturalist in south-eastern Australia where it has enough, else the floras' text, else AusTraits
    hs = {p: hist(c, f"inat/hist/{k}/flowers_{p}.json") for p in ("se", "sydney", "melbourne")}
    T = RULES["thresholds"]
    months = msrc = None
    if hs["se"] and sum(hs["se"]) >= T["flower_inat_min"]:
        months = peak_months(hs["se"], T["flower_peak_fraction"])
        msrc = inat_cite(c, f"inat/hist/{k}/flowers_se.json", "annotated Flowers, New South Wales, Victoria and the ACT", hs["se"]) + \
            f"; months whose count, smoothed 1-2-1 over the months either side, is at least {T['flower_peak_fraction']:.0%} of the smoothed peak"
    if not months:
        months, msrc = months_from_text(k, foa, vf)
    if not months:
        r = at.get(k, {}).get("flowering_time")
        if r and r.get("value_mode") and len(r["value_mode"].split()[0]) == 12:
            s = r["value_mode"].split()[0]
            months = [i + 1 for i, ch in enumerate(s) if ch == "y"]
            msrc = at_src(r, f"'{s}', the months at least half the records mark") if months else None
    if not months:
        return None, f"Null: a colour is known ({csrc}) but no open source gives the months"
    out = {"months": months, "colour": colour}
    cities = None
    if all(hs[p] and sum(hs[p]) >= T["flower_city_min"] for p in ("sydney", "melbourne")):
        ms = {p: peak_months(hs[p], T["flower_peak_fraction"]) for p in ("sydney", "melbourne")}
        d = circ_diff(circ_mean(hs["sydney"]), circ_mean(hs["melbourne"]))
        if ms["sydney"] != ms["melbourne"] and d >= T["city_split_months"]:
            cities = ms
            msrc += f"; the cities apart by {d:.1f} months (count-weighted mean month), so each has its own: " + "; ".join(
                inat_cite(c, f"inat/hist/{k}/flowers_{p}.json", f"annotated Flowers, {p.title()}", hs[p]) + f" → {months_str(ms[p])}" for p in ("sydney", "melbourne"))
    if cities: out["cities"] = cities
    return out, f"Months {months_str(months)}: {msrc}. Colour {csrc}"


def pool_months(c, name, frac):
    out = {}
    for p in ("se", "sydney", "melbourne"):
        h = hist(c, f"inat/pool/{name}_{p}.json")
        out[p] = (h, peak_months(h, frac) if h else [])
    return out


POOL_DESC = None


def bare_cell(sp, foa, vf, c):
    k = sp["key"]
    cell, cite = checked_cell(k, "bare", foa, vf)
    if cell:
        ms = parse_months(cell["season"])
        if not ms: problem(f"{k}.bare: cannot read '{cell['season']}'"); return None, None
        if cell["season"].lower() not in " ".join(cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]]).lower():
            problem(f"{k}.bare: '{cell['season']}' is not in the quote")
        return ms, f"'{cell['season']}' → {months_str(ms)} (rules.json: seasons as the Bureau of Meteorology divides them): {cite}"
    h = hist(c, f"inat/hist/{k}/nolive_se.json")
    T = RULES["thresholds"]
    if h and sum(h) >= T["bare_inat_min"]:
        ms = peak_months(h, 0.5)
        return ms, inat_cite(c, f"inat/hist/{k}/nolive_se.json", "annotated Leaves: No Live Leaves, New South Wales, Victoria and the ACT", h) + "; months whose count, smoothed 1-2-1 over the months either side, is at least half the smoothed peak"
    pool = pool_months(c, "nolive", 0.5)
    h, ms = pool["se"]
    return ms, ("The deciduous genera of this table pooled (" + ", ".join(RULES["deciduous_pool_genera"]) + "), " +
                inat_cite(c, "inat/pool/nolive_se.json", "annotated Leaves: No Live Leaves, New South Wales, Victoria and the ACT", h) +
                "; months whose count, smoothed 1-2-1 over the months either side, is at least half the smoothed peak. No source gives this tree its own months")


def semi_cell(sp, foa, vf, c):
    """The months a semi-deciduous crown thins. No open source gives them, so they are the months bare_cell gives a deciduous
    tree, from the same evidence: the tree's own 'No Live Leaves' annotations where it has enough, else the pooled genera's."""
    ms, s = bare_cell(sp, foa, vf, c)
    if not ms: return None, None
    return {"months": ms}, (f"Months {months_str(ms)}, when the crown thins but does not stand bare. No source gives the months a "
                            f"semi-deciduous tree thins, so they are the months a deciduous tree of this table stands bare, from the "
                            f"same evidence as bare: " + s)


def with_semi(row, semi, s):
    """The row with `semi` after `bare`, and its src."""
    if not semi: return row
    out = {}
    for k, v in row.items():
        out[k] = v
        if k == "bare": out["semi"] = semi
    if s: out["src"]["semi"] = s
    return out


def autumn_cell(sp, foa, vf, c, measured):
    k = sp["key"]
    pal = RULES["palettes"]["autumn"]
    cell, cite = checked_cell(k, "autumn", foa, vf)
    colour = csrc = None
    if cell:
        q = " ".join(cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]])
        q2 = re.split(r"\b(?:sometimes|occasionally|rarely)\b", q)[0]
        ws = palette_words(q2, pal)
        if not ws: problem(f"{k}.autumn: no autumn palette word in '{q2}'"); return None, None
        colour = mix([pal[w] for w in ws])
        csrc = f"words {', '.join(repr(w) for w in ws)} → {colour} (rules.json autumn palette, mixed in linear light; words after 'sometimes' left out): {cite}"
    elif measured.get(k):
        m = measured[k]
        colour = m["colour"]
        csrc = f"Measured from photographs (photos.py): the median of {len(m['photos'])} photographs' mean leaf colour, " + "; ".join(
            f"Wikimedia Commons '{p['file']}' ({p['licence']}{', ' + p['artist'] if p.get('artist') else ''}) {p['colour']}" for p in m["photos"])
    if not colour:
        return None, "Null: no open source gives this tree's autumn colour"
    T = RULES["thresholds"]
    h = hist(c, f"inat/hist/{k}/colored_se.json")
    if h and sum(h) >= T["autumn_inat_min"]:
        ms = peak_months(h, 0.5)
        return {"months": ms, "colour": colour}, f"Months {months_str(ms)}: " + inat_cite(
            c, f"inat/hist/{k}/colored_se.json", "annotated Leaves: Colored Leaves, New South Wales, Victoria and the ACT", h) + "; months whose count, smoothed 1-2-1 over the months either side, is at least half the smoothed peak. Colour " + csrc
    pool = pool_months(c, "colored", 0.5)
    out = {"months": pool["se"][1], "colour": colour}
    msrc = ("The deciduous genera of this table pooled (" + ", ".join(RULES["deciduous_pool_genera"]) + "), " +
            inat_cite(c, "inat/pool/colored_se.json", "annotated Leaves: Colored Leaves, New South Wales, Victoria and the ACT", pool["se"][0]) +
            "; months whose count, smoothed 1-2-1 over the months either side, is at least half the smoothed peak")
    hs, hm = pool["sydney"][0], pool["melbourne"][0]
    if hs and hm and sum(hs) >= T["autumn_city_min"] and sum(hm) >= T["autumn_city_min"]:
        d = circ_diff(circ_mean(hs), circ_mean(hm))
        if pool["sydney"][1] != pool["melbourne"][1] and d >= T["city_split_months"]:
            out["cities"] = {"sydney": pool["sydney"][1], "melbourne": pool["melbourne"][1]}
            msrc += f"; the cities apart by {d:.1f} months, so each has its own: " + "; ".join(
                inat_cite(c, f"inat/pool/colored_{p}.json", f"the same, {p.title()}", pool[p][0]) + f" → {months_str(pool[p][1])}" for p in ("sydney", "melbourne"))
    return out, f"Months {months_str(out['months'])}: {msrc}. No source gives this species its own months. Colour {csrc}"


def height_cell(key, facts, at, gkey=None):
    T = RULES["thresholds"]
    hs = facts["gheight"][gkey] if gkey else facts["height"][key]
    pool = hs["sydney"] + hs["portphillip"]
    if len(pool) >= T["height_min_trees"]:
        med = statistics.median(pool)
        what = f"genus {gkey}" if gkey else "this species"
        return round(med), (f"Median measured height of {what} in the open inventories that measure it: {med:.1f} m over "
                            f"{len(hs['sydney']):,} City of Sydney trees (cos-trees, TreeHeight) and {len(hs['portphillip']):,} City of Port Phillip trees "
                            f"(height, 2022). Typical as planted, not the largest")
    if gkey: return None, None
    r = at.get(key, {}).get("plant_height")
    if r and r.get("value"):
        v = float(r["value"])
        return round(v), at_src(r, f"geometric mean {v:.1f} m (maximum {r['value_max']} m)") + \
            f"; fewer than {T['height_min_trees']} measured trees in the inventories ({len(hs['sydney'])} Sydney, {len(hs['portphillip'])} Port Phillip)"
    return None, None


def form_cell(sp, at, foa, vf):
    k, g = sp["key"], sp["name"].split()[0]
    cell, cite = checked_cell(k, "form", foa, vf)
    if cell:
        if cell["value"] not in FORMS: problem(f"{k}.form: {cell['value']} not a form")
        if not check_words(k, "form", cell, cell["value"], RULES["form_rules"]): return None, None
        return cell["value"], f"'{', '.join(cell.get('words') or [])}' → {cell['value']} (rules.json form words): {cite}"
    if g in RULES["form_by_genus"]:
        f = RULES["form_by_genus"][g]
        r = at.get(k, {}).get("plant_growth_form")
        habit = first_sentence((foa.get(k) or {}).get("att", {}).get("Description", "")) or first_sentence((vf.get(k) or {}).get("text", ""))
        src = "foa" if (foa.get(k) or {}).get("att", {}).get("Description") else "vicflora"
        if habit and re.match(r"(?i)\s*tree\b", habit):
            return f, f"{f}: the contract's word for a gum (rules.json form_by_genus, {g}), and the flora calls it a tree: " + cite_text(src, k, "Description" if src == "foa" else None, habit, foa, vf)
        if r and "tree" in at_counts(r) and max(at_counts(r), key=at_counts(r).get) == "tree":
            return f, f"{f}: the contract's word for a gum (rules.json form_by_genus, {g}), and " + at_src(r, r["value_count"])
    return None, None


def form_with_list(sp, at, foa, vf):
    """form_cell's form; where it gives none, the City of Sydney list's. Where both give one and they differ, the flora's
    (or the rule for gums) is kept, and the difference goes to the report."""
    k = sp["key"]
    v, s = form_cell(sp, at, foa, vf)
    lv, ls, word = cos_form(k)
    if v and lv:
        COS_NOTES["form_agree" if lv == v else "form_disagree"].append(
            (k, v, "the rule for gums" if "form_by_genus" in s else "the flora", lv, word))
        return v, s
    if v: return v, s
    if lv:
        COS_NOTES["form_filled"].append((k, lv, word))
        return lv, ls
    if word: COS_NOTES["form_none"].append((k, word))
    return None, None


FORM_BY_SOURCES = {}   # key → (form, src) as the sources gave it, for a row whose form is set by a verdict (rules.json form_verdicts)


def form_decided(sp, at, foa, vf):
    """form_with_list's form, unless rules.json form_verdicts sets this row's form by Viveka's judgement of the drawn trees:
    then the verdict's, with her words, the date and the sheet, and what the sources gave kept in the src. The sources'
    form is kept aside too, so that a genus row takes what its species rows' sources share and a verdict moves one row."""
    k = sp["key"]
    v, s = form_with_list(sp, at, foa, vf)
    vd = RULES["form_verdicts"]["rows"].get(k)
    if not vd: return v, s
    f = vd["form"]
    if f not in FORMS: problem(f"form_verdicts: {k} {f} not a form"); return v, s
    if COS_NOTES["form_filled"] and COS_NOTES["form_filled"][-1][0] == k:
        COS_NOTES["form_verdict"].append(COS_NOTES["form_filled"].pop() + (f,))
    elif v == f:
        problem(f"form_verdicts: {k} {f} is what the sources give already")
    FORM_BY_SOURCES[k] = (v, s)
    return f, (f"{f}: {vd['by']}'s verdict on the drawn trees (rules.json form_verdicts), {vd['date']}, on {vd['sheet']}: "
               f"'{vd['words']}' {vd['note']} What the sources give, set aside: " + (s if v else "none"))


def bark_cell(sp, at, foa, vf):
    k = sp["key"]
    cell, cite = checked_cell(k, "bark", foa, vf)
    if cell:
        if cell["value"] not in BARKS: problem(f"{k}.bark: {cell['value']} not a bark")
        if not check_words(k, "bark", cell, cell["value"], RULES["bark_rules"]): return None, None
        return cell["value"], f"'{', '.join(cell.get('words') or [])}' → {cell['value']} (rules.json bark words): {cite}"
    r = at.get(k, {}).get("bark_morphology_eucalyptus")
    if r:
        cnt = at_counts(r)
        top = max(cnt.values()); best = [x for x, v in cnt.items() if v == top]
        if len(best) == 1 and RULES["austraits_bark"].get(best[0]):
            v = RULES["austraits_bark"][best[0]]
            return v, f"'{best[0]}' → {v} (rules.json austraits_bark): " + at_src(r, r["value_count"])
    return None, None


def hsl(hexc):
    """Hue in degrees, saturation and lightness, as CSS gives them."""
    h, l, sat = colorsys.rgb_to_hls(*hex2rgb(hexc))
    return h * 360, sat, l


def hsl_str(hexc):
    h, sat, l = hsl(hexc)
    return f"hue {h:.0f}°, saturation {sat:.2f}, lightness {l:.2f}"


def photo_foliage(k, fol):
    """A crown's colour in daylight from at least rules.json foliage_photo.min_photos photographs: the middle of their colours
    (lch_middle), with the spread between them."""
    F = RULES["foliage_photo"]
    v = fol.get(k)
    if not v: return None, None
    ph = v["photos"]
    if len(ph) < F["min_photos"]:
        FOLIAGE_FEW.append(f"{k}: {len(ph)} ({', '.join(p['colour'] for p in ph)})"); return None, None
    colour = lch_middle([p["colour"] for p in ph])
    hs = [hsl(p["colour"]) for p in ph]
    rng = lambda i, f: f"{f(min(x[i] for x in hs))}–{f(max(x[i] for x in hs))}"
    return colour, (f"from photographs of the crown in daylight (photos.py, rules.json foliage_photo): the middle of {len(ph)} "
                    f"photographs' colours (the median of their CIELAB lightness and chroma, their mean hue), each the mean, in linear light, of the lit leaf pixels (the brighter "
                    f"{1 - F['lit_quantile']:.0%} by luminance) inside a crop to the crown; {colour} is {hsl_str(colour)}, and the "
                    f"photographs range over hue {rng(0, lambda x: f'{x:.0f}')}°, saturation {rng(1, lambda x: f'{x:.2f}')} and "
                    f"lightness {rng(2, lambda x: f'{x:.2f}')}: " + "; ".join(
                        f"Wikimedia Commons '{p['file']}' ({p['licence']}{', ' + p['artist'] if p.get('artist') else ''}"
                        f"{', ' + taken(p.get('date')) if taken(p.get('date')) else ''}{', crop ' + json.dumps(p['crop']) if p.get('crop') else ''}) "
                        f"{p['colour']}" for p in ph))


def taken(d):
    """The date a photograph was taken, as far as its file page gives a year, month and day."""
    m = re.match(r"\d{4}(-\d\d){0,2}", (d or "").strip())
    return m.group(0) if m else ""


def foliage_agree(measured, words):
    """Whether a measured colour and a palette word's colour agree (rules.json foliage_photo.agree), and how far apart they are."""
    A = RULES["foliage_photo"]["agree"]
    (h1, s1, l1), (h2, s2, l2) = hsl(measured), hsl(words)
    dh = (h1 - h2 + 180) % 360 - 180
    hue_counts = min(s1, s2) >= A["hue_min_s"]
    ok = (abs(dh) <= A["hue"] or not hue_counts) and abs(s1 - s2) <= A["s"] and abs(l1 - l2) <= A["l"]
    return ok, (f"hue {dh:+.0f}°{'' if hue_counts else ' (not counted: below saturation ' + str(A['hue_min_s']) + ' hue is not stable)'}, "
                f"saturation {s1 - s2:+.2f}, lightness {l1 - l2:+.2f}")


def foliage_group(key):
    """Which of rules.json foliage_photo.palette's groups a species row's foliage words are read in."""
    return "sclerophyll" if GENUS_BY_KEY.get(key) in RULES["foliage_photo"]["palette"]["sclerophyll"] else "other"


def foliage_palettes(fol):
    """The foliage words' colours for each group, as a crown looks in daylight (rules.json foliage_photo.palette). The anchor word
    is measured: the middle (lch_middle) of the group's rows whose flora says only that word (or a word the general palette gives
    the same colour), each the middle of its photographs, where at least min_taxa such rows have photographs; else of all the
    group's rows with photographs. Every other word is the measured anchor moved, in CIELAB, as the general palette moves the
    word from the anchor, so that the words keep their order (a 'dark green' darker than a 'green'), which rows of one or two
    photographs each are too few to keep. Returns {group: {word: (hex, how)}}; WORD_ROWS gets, for the report, what the rows
    saying each other word alone measure."""
    P = RULES["foliage_photo"]["palette"]
    gen = RULES["palettes"]["foliage"]
    same = collections.defaultdict(list)
    for w, h in gen.items(): same[h].append(w)
    a = gen[P["anchor"]]
    out = {}
    for grp in ("sclerophyll", "other"):
        rows = collections.defaultdict(list)
        for k, cell in CELLS.items():
            ws = ((cell.get("foliage") or {}).get("words") or []) if isinstance(cell, dict) else []
            if k.startswith("genus_") or len(ws) != 1 or ws[0] not in gen or foliage_group(k) != grp or not fol.get(k): continue
            rows[gen[ws[0]]].append((k, lch_middle([p["colour"] for p in fol[k]["photos"]]), len(fol[k]["photos"])))
        for h, rs in rows.items():
            if h != a: WORD_ROWS[(grp, "/".join(same[h]))] = (lch_middle([r[1] for r in rs]), sorted(rs))
        rs = sorted(rows.get(a, []))
        if len(rs) >= P["min_taxa"]:
            anchor = lch_middle([r[1] for r in rs])
            how = (f"measured: the middle (CIELAB lightness, chroma and hue) of the {len(rs)} {grp} rows whose flora says only "
                   f"'{'/'.join(same[a])}' and that have photographs, each the middle of its photographs (")
        else:
            rs = sorted((k, lch_middle([p["colour"] for p in fol[k]["photos"]]), len(fol[k]["photos"])) for k in fol
                        if foliage_group(k) == grp and not k.startswith("genus_"))
            if len(rs) < P["min_taxa"]:
                out[grp] = {w: (h, f"the general palette: fewer than {P['min_taxa']} {grp} rows have photographs") for w, h in gen.items()}
                continue
            anchor = lch_middle([r[1] for r in rs])
            how = (f"measured: fewer than {P['min_taxa']} {grp} rows whose flora says only '{P['anchor']}' have photographs, so the "
                   f"middle (CIELAB lightness, chroma and hue) of all {len(rs)} {grp} rows with photographs, whatever their words, "
                   f"each the middle of its photographs (")
        pal = {a: (anchor, how + ", ".join(f"{key_name(r[0])} {r[1]}, {r[2]}" for r in rs) + ")")}
        L0, C0, h0 = lch(a); La, Ca, ha = lch(anchor)
        for h in same:
            if h == a: continue
            L1, C1, h1 = lch(h)
            dh = (h1 - h0 + 180) % 360 - 180
            pal[h] = (from_lch(La + L1 - L0, Ca * C1 / C0, ha + dh),
                      f"the measured '{P['anchor']}' {anchor} moved as the general palette moves '{same[h][0]}' {h} from "
                      f"'{P['anchor']}' {a}: lightness {L1 - L0:+.0f}, chroma ×{C1 / C0:.2f}, hue {dh:+.0f}° (CIELAB)")
        out[grp] = {w: pal[h] for w, h in gen.items()}
    return out


def foliage_cell(sp, foa, vf, fol, pals):
    """The crown's colour in daylight: measured from photographs where at least foliage_photo.min_photos serve, else the flora's
    words through the palette of the row's group (foliage_palettes). Where both are there the words are given beside the
    measurement, which is kept, with whether they agree."""
    k = sp["key"]
    grp = foliage_group(k)
    pal = pals[grp]
    wcol = wsrc = None
    cell, cite = checked_cell(k, "foliage", foa, vf)
    if cell:
        ws = cell.get("words") or []
        q = " ".join(cell["quote"] if isinstance(cell["quote"], list) else [cell["quote"]]).lower()
        bad = [f"'{w}' not in the foliage palette" for w in ws if w not in pal] + [f"'{w}' not in the quote" for w in ws if w not in q]
        if not ws: bad.append("no words")
        for b in bad: problem(f"{k}.foliage: {b}")
        if not bad:
            wcol = mix([pal[w][0] for w in ws])
            wsrc = (f"'{', '.join(ws)}' → {wcol}" + (" (mixed in linear light)" if len(ws) > 1 else "") + f", rules.json foliage_photo.palette, "
                    f"the {grp} palette: " + "; ".join(f"'{w}' {pal[w][0]}, {pal[w][1]}" for w in ws) + f". Words from {cite}")
    pcol, psrc = photo_foliage(k, fol)
    if pcol:
        s = "Measured " + psrc
        if wcol:
            ok, d = foliage_agree(pcol, wcol)
            s += (f". The flora's words {'agree' if ok else 'disagree'}: {wsrc}; the measurement less the words' colour, {d}"
                  + ("" if ok else "; the measurement is kept, as rules.json foliage_photo says"))
        return pcol, s
    return wcol, wsrc


def genus_foliage(g, members, facts, council, bush, trees, ha):
    """A genus row's foliage: the weighted middle, in CIELAB, of its species rows' colours. Each row weighs its share of the
    genus in each measure the genus is common by (its trees in the councils, its hectares in the bush), the measures counting
    alike; the rows with a colour must cover rules.json thresholds.genus_cover of each."""
    have = [r for r in members if r.get("foliage")]
    if not have: return None, None
    T = RULES["thresholds"]
    ms = []
    if council: ms.append(("trees in the City of Sydney and Melbourne's ten council inventories", trees,
                           lambda r: facts["count"]["sydney"][r["key"]] + tally_trees(r["key"])))
    if bush: ms.append(("ha in Sydney's bush tally", ha, lambda r: bush_ha(r["key"])))
    w = {r["key"]: 0.0 for r in have}
    cover = []
    for label, tot, f in ms:
        cov = sum(f(r) for r in have)
        cover.append(f"{cov / tot:.0%} of its {tot:,.0f} {label}" if tot else f"none of its {label}")
        if not tot or cov / tot < T["genus_cover"]: return None, None
        for r in have: w[r["key"]] += f(r) / cov / len(ms)
    colour = lch_middle([r["foliage"] for r in have], [w[r["key"]] for r in have])
    measured = sum(w[r["key"]] for r in have if r["src"].get("foliage", "").startswith("Measured"))
    top = sorted(have, key=lambda r: -w[r["key"]])
    return colour, (f"The weighted middle, in CIELAB (the weighted mean of lightness and chroma, the mean hue weighted by chroma), of its {len(have)} species rows with a foliage colour, which cover "
                    + " and ".join(cover) + f"; each weighs its share of the genus by " + (" and by ".join(x[0].split(' in ')[0] for x in ms))
                    + (", the two counting alike" if len(ms) > 1 else "") + f". {colour} is {hsl_str(colour)}; {measured:.0%} of the weight "
                    f"is measured from photographs, the rest from the floras' words: " + "; ".join(
                        f"{r['name']} {r['foliage']} ({w[r['key']]:.0%}, {'measured' if r['src'].get('foliage', '').startswith('Measured') else 'words'})"
                        for r in top))


# --------------------------------------------------------------------------------------------------------------- other sources
def load_wikidata(c):
    d = c.json("wikidata/traits.json")
    out = {}
    if not d: return out
    keys = {}
    for sp in SPECIES:
        for n in names_of(sp): keys[n.replace(" x ", " × ")] = sp["key"]
    for b in d["results"]["bindings"]:
        n = b["name"]["value"]
        k = keys.get(n) or ("genus_" + n if " " not in n else None)
        if not k: continue
        item = b["item"]["value"].split("/")[-1]
        ft = [x for x in b.get("foliage_type", {}).get("value", "").split("|") if x]
        cn = [x for x in b.get("common_en", {}).get("value", "").split("|") if x]
        if k in out and not ft and not cn: continue
        out[k] = {"item": item, "name": n, "foliage": ft, "common": cn}
    return out


def load_utd(c, extra=None):
    """Tree types from the Urban Tree Database's species table (B/C/P broadleaf, conifer, palm; D/E deciduous, evergreen)."""
    p = c.path("utd/RDS-2016-0005.zip")
    out = {}
    if not p: return out
    want = {n.replace("×", "x").replace(" x ", " ").lower(): k for n, k in (extra or {}).items()}
    for sp in SPECIES:
        for n in names_of(sp): want[n.replace("×", "x").replace(" x ", " ").lower()] = sp["key"]
    z = zipfile.ZipFile(p)
    for name in z.namelist():
        if not name.lower().endswith(".csv"): continue
        raw = z.read(name).decode("latin-1")
        rd = csv.DictReader(io.StringIO(raw))
        cols = rd.fieldnames or []
        sc = next((x for x in cols if x.lower() in ("scientificname", "scientific name", "scientific_name")), None)
        tt = next((x for x in cols if x.lower().replace(" ", "") in ("treetype", "tree_type")), None)
        if not sc or not tt: continue
        for r in rd:
            n = (r[sc] or "").replace("×", "x").replace(" x ", " ").strip().lower()
            k = want.get(n)
            if not k and n.endswith(" spp."): k = "genus_" + n.split()[0].capitalize()     # the database's row for a genus
            if k and re.match(r"^[BCP][DE][SML]?$", (r[tt] or "").strip()) and k not in out:
                out[k] = {"code": r[tt].strip(), "file": name.split("/")[-1], "name": r[sc].strip()}
    return out


def load_measured(c):
    """Autumn colours measured by photos.py; a species needs at least three photographs."""
    p = c.path("photos/measured.json")
    m = json.load(open(p)) if p and os.path.exists(p) else {}
    for k, v in m.items():
        if len(v["photos"]) < 3: problem(f"{k}: autumn colour measured from {len(v['photos'])} photographs, fewer than three; not used")
    return {k: v for k, v in m.items() if len(v["photos"]) >= 3}


def load_flowers(c):
    """Flower colours measured by photos.py from photographs of a species' flowers."""
    p = c.path("photos/measured_flower.json")
    return json.load(open(p)) if p and os.path.exists(p) else {}


def photo_flower(k, flowers):
    """A flower colour from at least rules.json flower_photo.min_photos photographs whose hue windows agree: the per-channel
    median of their colours."""
    F = RULES["flower_photo"]
    v = flowers.get(k)
    if not v: return None, None
    ph = v["photos"]
    if len(ph) < F["min_photos"]:
        problem(f"{k}: flower colour measured from {len(ph)} photographs, fewer than {F['min_photos']}; not used"); return None, None
    x = sum(math.cos(math.radians(p["hue"])) for p in ph); y = sum(math.sin(math.radians(p["hue"])) for p in ph)
    mean = math.degrees(math.atan2(y, x)) % 360
    far = [p["file"] for p in ph if abs((p["hue"] - mean + 180) % 360 - 180) > F["agree"]]
    if far:
        problem(f"{k}: the photographs' flower hues do not agree within {F['agree']} degrees ({', '.join(far)}); not used"); return None, None
    cs = [hex2rgb(p["colour"]) for p in ph]
    colour = rgb2hex([statistics.median(c[i] for c in cs) for i in range(3)])
    return colour, (f"measured from photographs (photos.py, rules.json flower_photo): the per-channel median of {len(ph)} photographs' "
                    f"flower colour, each the mean of the commonest {F['window']}-degree window of hues among the lit, saturated pixels "
                    f"that are not leaf (windows centred on {', '.join(str(p['hue']) for p in ph)} degrees): " + "; ".join(
                        f"Wikimedia Commons '{p['file']}' ({p['licence']}{', ' + p['artist'] if p.get('artist') else ''}"
                        f"{', crop ' + json.dumps(p['crop']) if p.get('crop') else ''}) {p['colour']}" for p in ph))


def load_foliage(c):
    """Crowns in daylight measured by photos.py: each photograph's colour and the taxon's median."""
    p = c.path("photos/measured_foliage.json")
    return json.load(open(p)) if p and os.path.exists(p) else {}


def load_shown(c):
    """Whole trees in flower measured by photos.py: leaf pixels and a hue histogram of the other saturated pixels."""
    p = c.path("photos/measured_show.json")
    return json.load(open(p)) if p and os.path.exists(p) else {}


def show_cell(key, flower, foa, vf, shown):
    """flower.show: 'mass' where the blossom colours the whole crown from a distance. From a flora's words, through a passage
    in cells.json and a rule in rules.json; else measured from photographs of the whole tree in flower; else left out."""
    if not flower:
        if (CELLS.get(key) or {}).get("show") or key in shown: problem(f"{key}.show: given, but the row has no flower to show")
        return None, None
    cell, cite = checked_cell(key, "show", foa, vf)
    if cell:
        if cell.get("value") not in ("mass", "some"): problem(f"{key}.show: {cell.get('value')} is not mass or some"); return None, None
        if not check_words(key, "show", cell, cell["value"], RULES["show"]["words"]): return None, None
        return cell["value"], f"'{', '.join(cell['words'])}' → {cell['value']} (rules.json show words): {cite}"
    m = shown.get(key)
    if not m: return None, None
    P = RULES["show"]["photo"]
    hue, sat, _ = colorsys.rgb_to_hsv(*hex2rgb(flower["colour"]))
    hue *= 360
    if sat < P["colour_min_s"]:
        problem(f"{key}.show: photographs given, but the flower colour {flower['colour']} is too pale to measure (rules.json show.photo)"); return None, None
    lo, hi = P["band_clear_of"]
    hw = P["blossom_hue_halfwidth"]
    out = lambda h: not (lo <= h % 360 <= hi)
    clear = sum(out(hue + d) for d in range(-hw, hw + 1)) / (2 * hw + 1)
    if clear < P["band_clear_min"]:
        problem(f"{key}.show: photographs given, but the flower colour {flower['colour']} (hue {hue:.0f}°) lies too near olive leaf, bark "
                f"and dry grass to measure: {clear:.0%} of its band is clear of them (rules.json show.photo band_clear_of, band_clear_min)"); return None, None
    near = lambda i: abs((i * 5 + 2.5 - hue + 180) % 360 - 180) <= hw and out(i * 5 + 2.5)
    shares = []
    for ph in m["photos"]:
        bl = sum(n for i, n in enumerate(ph["hue_hist"]) if near(i))
        shares.append(bl / (bl + ph["leaf"]) if bl + ph["leaf"] else 0.0)
    if len(shares) < P["min_photos"]:
        problem(f"{key}.show: {len(shares)} photographs, fewer than {P['min_photos']}; not used"); return None, None
    med = statistics.median(shares)
    v = "mass" if med >= P["mass_share"] else "some"
    return v, (f"Measured from photographs of the whole tree in flower (photos.py; rules.json show.photo): inside a crop to the crown, "
               f"blossom is a pixel within {P['blossom_hue_halfwidth']}° of the row's flower colour {flower['colour']} (hue {hue:.0f}°)"
               + (f", outside hues {lo}–{hi}° (olive leaf, bark, dry grass)" if clear < 1 else "") + " and leaf a "
               f"green one; the median share of blossom in blossom and leaf is {med:.0%} over {len(shares)} photographs, "
               f"{'at least' if v == 'mass' else 'under'} the {P['mass_share']:.0%} that 'mass' needs: "
               + "; ".join(f"Wikimedia Commons '{ph['file']}' ({ph['licence']}, {ph['artist']}) {sh:.0%}" for ph, sh in zip(m["photos"], shares)))


# -------------------------------------------------------------------------------------------------------------------- genus
def genus_row(g, rows, facts, foa, vf, wd, at_genus, c, planted, utd):
    """What holds for the genus as planted in these cities: a value its species rows share, where they cover at least the
    share of the genus's trees that rules.json asks; else null."""
    key = re.sub(r"[^a-z0-9]+", "-", g.lower())
    members = [r for r in rows if r["name"].split()[0] == g]
    trees = facts["genus"]["sydney"][g] + TALLY_GENUS[g]
    covered = sum(facts["count"]["sydney"][r["key"]] + tally_trees(r["key"]) for r in members)
    share = covered / trees if trees else 0
    # the measures by which the genus is common: its trees in the councils, its hectares in the bush, or both
    common = any(facts["genus"][city][g] >= RULES["genus_min_trees"] for city in ("sydney", "melbourne")) or \
        TALLY_GENUS[g] >= RULES["tally"]["genus_min_trees"]
    ha = BUSH_GENUS[g]
    bush = ha >= RULES["bush"]["genus_min_ha"]
    # a genus that has its row only because a species of it has one is measured, like a common genus, by its trees
    council = common or not bush
    bshare = sum(bush_ha(r["key"]) for r in members) / ha if ha else 0
    row = {"key": key, "rank": "genus", "name": g, "common": None, "form": None, "evergreen": None, "bare": [], "flower": None,
           "autumn": None, "height": None, "bark": None, "foliage": None, "src": {}}
    src = row["src"]
    src["name"] = (f"Genus as the councils spell it, after rules.json genus_synonyms, or of the species row a spelling names: {facts['genus']['sydney'][g]:,} City of Sydney trees (cos-trees) "
                   f"and {TALLY_GENUS[g]:,} in Melbourne's ten council inventories ({RULES['tally']['path']})"
                   + (f", and {ha:,.0f} ha in Sydney's bush tally ({RULES['bush']['path']})" if ha else "")
                   + ("; a common genus, with at least " if common or bush else "; not a common genus (at least ")
                   + f"{RULES['genus_min_trees']} trees in the City of Sydney or the City of Melbourne, "
                   f"{RULES['tally']['genus_min_trees']:,} in Melbourne's ten or {RULES['bush']['genus_min_ha']:,} ha in Sydney's bush"
                   + ("" if common or bush else "), but a species of it has a row"))
    w = wd.get("genus_" + g)
    if w and w["common"]:
        row["common"] = sentence_case(w["common"][0]); src["common"] = f"Wikidata {w['item']} ({g}), taxon common name (P1843, en): '{w['common'][0]}'"
    T = RULES["thresholds"]
    mlist = ", ".join(r["name"] for r in members)
    why = f"its species rows in this table ({mlist}) cover " + " and ".join(x for x in (
        f"{share:.0%} of the genus's {trees:,} trees in the City of Sydney and Melbourne's ten council inventories" if council else "",
        f"{bshare:.0%} of its {ha:,.0f} ha in Sydney's bush tally" if bush else "") if x)
    agreed = "Its one species row has it" if len(members) == 1 else f"All {len(members)} species rows agree"
    if members and (share >= T["genus_cover"] or not council) and (bshare >= T["genus_cover"] or not bush):
        def got(r, col):
            """A species row's value, or for a form set by a verdict, what its sources give (FORM_BY_SOURCES)."""
            return FORM_BY_SOURCES[r["key"]][0] if col == "form" and r["key"] in FORM_BY_SOURCES else r.get(col)
        def said(r, col):
            return FORM_BY_SOURCES[r["key"]][1] if col == "form" and r["key"] in FORM_BY_SOURCES else r["src"].get(col)
        for col in ("form", "evergreen", "bare", "semi", "flower", "autumn", "bark"):
            vals = [json.dumps(got(r, col), sort_keys=True) for r in members]
            if any(got(r, col) is None for r in members) and col not in ("bare",):
                continue
            if len(set(vals)) == 1:
                if col == "semi":
                    row = with_semi(row, members[0]["semi"], None)
                    src = row["src"]
                    src["evergreen"] = ("Null, because semi-deciduous, as " + ("its one species row is" if len(members) == 1 else
                                        f"all {len(members)} species rows are") + f": {why}. See semi")
                else:
                    row[col] = got(members[0], col)
                if row[col] not in (None, []):
                    src[col] = f"{agreed}: {why}. From " + "; ".join(f"{r['name']}: {said(r, col)}" for r in members[:1]) + \
                        ("" if len(members) == 1 else f" (and the same for {', '.join(r['name'] for r in members[1:])})")
                    vd = [r for r in members if col == "form" and r["key"] in FORM_BY_SOURCES]
                    if vd:
                        src[col] += "; " + ", ".join(f"{r['name']} is drawn {r['form']} by {RULES['form_verdicts']['rows'][r['key']]['by']}'s verdict"
                                                    for r in vd) + " (rules.json form_verdicts), and the genus takes what the sources give"
                    if col == "flower" and row[col].get("show"):
                        src["show"] = f"{agreed}, flower and show: {why}. From {members[0]['name']}: {members[0]['src']['show']}"
        if row["evergreen"] is None: row["bare"] = []
    elif members:
        src["note"] = f"Left mostly null: {why}, under the {T['genus_cover']:.0%} rules.json asks"
    else:
        src["note"] = "No species of this genus has a row of its own, so only what a genus-level source, or what is planted, gives is filled"
    # genus-level flora text, checked against a second source, may fill what the species rows do not
    for col in ("evergreen", "form", "bark"):
        cell, cite = checked_cell("genus_" + g, col, foa, vf)
        if not cell or row[col] not in (None, []): continue
        if col == "evergreen":
            second = cell.get("second")
            ok = False
            if isinstance(second, dict):
                # a second flora's genus page saying the same
                CELLS.setdefault("genus_" + g, {})["evergreen_second"] = second
                c2, cite2 = checked_cell("genus_" + g, "evergreen_second", foa, vf)
                if c2 and re.search(r"\b" + ("evergreen" if cell["value"] == "evergreen" else "deciduous") + r"\b", c2["quote"].lower()) and c2["src"] != cell["src"]:
                    ok = True
                    cite += "; and " + cite2
            elif second == "utd":
                u = utd.get("genus_" + g)
                if u and {"D": "deciduous", "E": "evergreen"}.get(u["code"][1:2]) == cell["value"]:
                    ok = True
                    cite += f"; USFS Urban Tree Database (RDS-2016-0005), {u['file']}: {u['name']} tree type {u['code']}"
            elif second == "austraits":
                rs = at_genus.get(g, {}).get("leaf_phenology", [])
                agree = [r for r in rs if at_counts(r) and max(at_counts(r), key=at_counts(r).get) == cell["value"]]
                if rs and len(agree) == len(rs):
                    ok = True
                    cite += f"; AusTraits 8.0.0 leaf_phenology agrees for all {len(rs)} species of {g} it holds ({', '.join(r['taxon_name'] for r in rs)}; dataset_id {', '.join(sorted({d for r in rs for d in r['dataset_id'].split('; ')}))})"
            if not ok: problem(f"genus {g}: the genus text's {cell['value']} has no second source"); continue
            row["evergreen"] = cell["value"] == "evergreen"
            src["evergreen"] = ("Evergreen: " if row["evergreen"] else "Deciduous: ") + cite
            if not row["evergreen"]:
                row["bare"], src["bare"] = bare_cell({"key": "genus_" + g}, foa, vf, c)
        else:
            if cell["value"] not in (FORMS if col == "form" else BARKS): problem(f"genus {g}.{col}: {cell['value']} is not in the contract's list")
            table = RULES["form_rules"] if col == "form" else RULES["bark_rules"]
            if not check_words("genus_" + g, col, cell, cell["value"], table): continue
            row[col] = cell["value"]; src[col] = f"'{', '.join(cell.get('words') or [])}' → {cell['value']} (rules.json): {cite}"
    # a gum genus whose species rows do not share a form (a mallee among trees, or a row with no habit) takes the contract's
    # word for a gum, as each of its tree species does
    if row["form"] is None and g in RULES["form_by_genus"]:
        row["form"] = RULES["form_by_genus"][g]
        src["form"] = (f"{row['form']}: the contract's word for a gum (rules.json form_by_genus, {g}), as for each of its species rows "
                       "that the flora calls a tree; its species rows do not all share one form" if members else
                       f"{row['form']}: the contract's word for a gum (rules.json form_by_genus, {g})")
    # a genus whose species rows leave evergreen open, none of them deciduous or semi-deciduous: evergreen where AusTraits
    # holds at least two of its species and all agree
    rs = at_genus.get(g, {}).get("leaf_phenology", [])
    if row["evergreen"] is None and not row.get("semi") and len(rs) >= 2 and \
            not any(r["evergreen"] is False or r.get("semi") for r in members):
        tops = [max(at_counts(r), key=at_counts(r).get) for r in rs if at_counts(r)]
        if len(tops) == len(rs) and set(tops) == {"evergreen"}:
            row["evergreen"] = True
            src["evergreen"] = (f"Evergreen: AusTraits 8.0.0 leaf_phenology gives evergreen for all {len(rs)} species of {g} it holds ("
                                + ", ".join(r["taxon_name"] for r in rs[:12]) + (", …" if len(rs) > 12 else "")
                                + f"; dataset_id {', '.join(sorted({d for r in rs for d in r['dataset_id'].split('; ')}))})")
    # what the species rows cannot settle, what is planted may: the genus's planted trees, species by species
    if row["evergreen"] is None and not row.get("semi") and planted.get(g):
        v, s = planted_cell(g, planted[g])
        if v == "semi":
            src["evergreen"] = s
            row = with_semi(row, *semi_cell({"key": "genus_" + g}, foa, vf, c))
        elif v is not None:
            row["evergreen"], src["evergreen"] = v, s
            if v is False: row["bare"], src["bare"] = bare_cell({"key": "genus_" + g}, foa, vf, c)
        elif s:
            src["evergreen"] = s
    h, hs = height_cell(None, facts, None, gkey=g)
    if h: row["height"], src["height"] = h, hs
    v, s = genus_foliage(g, members, facts, council, bush, trees, ha)
    if v: row["foliage"], src["foliage"] = v, s
    return row


# ------------------------------------------------------------------------------------------- the City of Sydney's species list
COS = {}               # row or planted-species key -> [entry]: what the City of Sydney Tree Species List says of it
COS_NOTES = collections.defaultdict(list)   # what the list gave, where it disagreed and which value was kept: for the report
COS_REL = "inventories/cos_list/list.json"


def cos_name():
    """How a cell names the list, with its licence, which a cell resting on it must carry (rules.json cos_list)."""
    return RULES["cos_list"]["cite"]


def load_cos_list(c):
    """The City of Sydney Tree Species List (fetch.py cos_list), keyed as the table keys: the species row whose name, synonym
    or council spelling (species.json) the list's genus and species give, else the row of the name names.csv gives that
    spelling, else the planted species of that name. A cross of two species ('saligna x botryoides') meets no row. Each entry
    keeps the list's own words: OBJECTID_1, name, variety (a cultivar, or None for the species itself), family, F_Shape and
    Dormancy."""
    d = c.json(COS_REL)
    if not d:
        problem("no City of Sydney Tree Species List in the cache: run fetch.py --only cos_list"); return
    nm = load_names_csv()
    for f in d["features"]:
        a = f["attributes"]
        g, sp_, var = clean(a.get("Genus")), clean(a.get("Species")), clean(a.get("Variety")).strip("' /") or None
        sp_ = re.sub(r"\s*\bcv\.?$", "", sp_).strip()
        name = f"{g} {sp_}".strip()
        e = {"id": a["OBJECTID_1"], "name": name, "variety": var, "family": clean(a.get("Family")),
             "shape": clean(a.get("F_Shape")), "dormancy": clean(a.get("Dormancy"))}
        if re.search(r"\w\s+x\s+\w", sp_):
            COS_NOTES["unmatched"].append(f"{name} (a cross of two species)"); continue
        k = key_of(name)
        if not k:
            acc = nm.get(spelling_key(name))
            k = (key_of(acc) or trait_key(acc)) if acc else None
        if not k and binomial(name):
            w = binomial(name).split()
            k = trait_key(" ".join(w))
        if not k:
            COS_NOTES["unmatched"].append(name); continue
        COS.setdefault(k, []).append(e)


def cos_value(k, field):
    """The list's word for a key's field ('shape' or 'dormancy'), and the entries it rests on: the species' own entry (no
    variety) where the list has one, else its cultivars' entries where they all say the same; None where they differ."""
    es = COS.get(k) or []
    own = [e for e in es if not e["variety"]]
    use = own or es
    vals = {e[field] for e in use if e[field]}
    if len(vals) != 1:
        note = f"{k}: " + "; ".join(f"{e['name']}{' ' + repr(e['variety']) if e['variety'] else ''} '{e[field]}'" for e in use)
        if len(vals) > 1 and note not in COS_NOTES[field + "_split"]: COS_NOTES[field + "_split"].append(note)
        return None, []
    return vals.pop(), use


def cos_cite(k, field, use):
    """The cells' citation: the list, its licence, and the entries by OBJECTID_1, with the list's own word."""
    head = cos_name() + f", layer {RULES['cos_list']['layer']}"
    what = {"shape": "F_Shape", "dormancy": "Dormancy"}[field]
    ents = "; ".join(f"OBJECTID_1 {e['id']} {e['name']}" + (f" '{e['variety']}'" if e["variety"] else "") + f", {what} '{e[field]}'" for e in use)
    of = "" if not any(e["variety"] for e in use) else ", its cultivars, the list having no entry for the species itself, all saying the same"
    return f"{head}: {ents}{of}"


def cos_form(k):
    """The contract's form for the list's F_Shape (rules.json cos_list.forms, written once): its narrow shapes ('Pyramidal',
    'Conical/Columnar/Upright') are conical for a conifer (a family of cos_list.conifer_families) and oval for a broadleaf;
    'Irregular' gives none."""
    v, use = cos_value(k, "shape")
    if not v: return None, None, None
    m = RULES["cos_list"]["forms"].get(v, "missing")
    if m == "missing":
        problem(f"cos_list: F_Shape '{v}' has no form in rules.json cos_list.forms"); return None, None, v
    why = ""
    if isinstance(m, dict):
        fam = ", ".join(sorted({e["family"] for e in use if e["family"]})) or "no family given"
        con = any(e["family"] in RULES["cos_list"]["conifer_families"] for e in use)
        m = m["conifer" if con else "broadleaf"]
        why = f", {m} for {'a conifer' if con else 'a broadleaf'} ({fam})"
    if not m: return None, None, v
    return m, f"{m}: the list's F_Shape '{v}'{why} (rules.json cos_list.forms): " + cos_cite(k, "shape", use), v


def cos_vote(k):
    """The list's dormancy as a vote of weight 1, like Wikidata's or the Urban Tree Database's: 'Evergreen' for evergreen,
    'Deciduous Winter' for deciduous; 'Deciduous Other' (bare in another season, its months not given) is no vote."""
    v, use = cos_value(k, "dormancy")
    if not v: return None, None, None
    m = RULES["cos_list"]["dormancy"].get(v, "missing")
    if m == "missing":
        problem(f"cos_list: Dormancy '{v}' has no value in rules.json cos_list.dormancy"); return None, None, v
    return m, cos_cite(k, "dormancy", use), v


# ---------------------------------------------------------------------------------------------------------- what is planted
def load_tally():
    """Melbourne's ten council inventories by accepted name (rules.json tally.path): rows by key, and trees by genus."""
    rows = list(csv.DictReader(open(os.path.join(ROOT, RULES["tally"]["path"]), encoding="utf-8")))
    genus = collections.Counter()
    for r in rows: genus[r["genus"]] += int(r["trees"])
    return {r["key"]: r for r in rows}, genus


TALLY, TALLY_GENUS = load_tally()


def load_bush():
    """Sydney's bush tally (rules.json bush.path): hectares by taxon key, and by genus."""
    rows = list(csv.DictReader(open(os.path.join(ROOT, RULES["bush"]["path"]), encoding="utf-8")))
    genus = collections.Counter()
    for r in rows: genus[r["name"].split()[0]] += float(r["ha"])
    return {re.sub(r"[^a-z0-9]+", "-", r["name"].replace("×", "x").lower()).strip("-"): float(r["ha"]) for r in rows}, genus


BUSH, BUSH_GENUS = load_bush()


def trait_key(name):
    return re.sub(r"[^a-z0-9]+", "-", (name or "").replace("×", "x").lower()).strip("-")


ROW_OF_NAME = {trait_key(n): sp["key"] for sp in SPECIES for n in names_of(sp)}


def tally_trees(key):
    """A species' trees in Melbourne's tally, under its name or a synonym species.json gives."""
    sp = next((s for s in SPECIES if s["key"] == key), None)
    ks = {trait_key(n) for n in names_of(sp)} if sp else {key}
    return sum(int(TALLY[k]["trees"]) for k in ks if k in TALLY)


def bush_ha(key):
    """A species' hectares in Sydney's bush tally, under its name or a synonym species.json gives."""
    sp = next((s for s in SPECIES if s["key"] == key), None)
    ks = {trait_key(n) for n in names_of(sp)} if sp else {key}
    return sum(BUSH[k] for k in ks if k in BUSH)


def load_names_csv():
    """tools/bake/trees/names.csv: a council's spelling (compared as tree_inventory.key() compares it) to the Atlas's name."""
    out = {}
    p = os.path.join(ROOT, "tools/bake/trees/names.csv")
    if not os.path.exists(p): return out
    for r in csv.DictReader(open(p, encoding="utf-8", newline="")):
        if r["rank"] == "species": out[spelling_key(r["spelling"])] = r["name"]
    return out


def spelling_key(s):
    s = (s or "").replace("‘", "'").replace("’", "'").replace("`", "'")
    return re.sub(r"\s+", " ", s).strip().casefold()


def planted_members(inv):
    """{genus: {key: [name, trees, row key or None]}}: every species of a genus that the City of Sydney's inventory or
    Melbourne's tally names, with its trees in both. A City of Sydney spelling is read as species.json reads it, else
    through names.csv, else cut to its binomial; the tally's names are the Atlas's already."""
    nm = load_names_csv()
    out = collections.defaultdict(dict)
    def add(name, n):
        k = trait_key(name)
        row = ROW_OF_NAME.get(k)
        if row: name = next(s["name"] for s in SPECIES if s["key"] == row); k = row
        g = name.split()[0]
        m = out[g].setdefault(k, [name, 0, row])
        m[1] += n
    for sp, _, _ in inv["sydney"]:
        k = key_of(sp)
        if k: add(next(s["name"] for s in SPECIES if s["key"] == k), 1); continue
        name = nm.get(spelling_key(sp))
        if not name:
            b = binomial(sp)
            if not b: continue
            w = b.split()
            name = w[0].capitalize() + (" × " + w[2] if w[1] == "x" else " " + w[1])
        add(name, 1)
    for r in TALLY.values():
        if r["rank"] == "species": add(r["name"], int(r["trees"]))
    return out


def load_wikidata_members(c):
    out = {}
    for rel in sorted(r for r in c.manifest if r.startswith("wikidata/members_")):
        for b in (c.json(rel) or {}).get("results", {}).get("bindings", []):
            n = b["name"]["value"]
            ft = [x for x in b.get("foliage_type", {}).get("value", "").split("|") if x]
            k = trait_key(n)
            if k in out and not ft: continue
            out[k] = {"item": b["item"]["value"].split("/")[-1], "name": n, "foliage": ft, "common": []}
    return out


def load_member_texts(c, names):
    """The Flora of Australia's and VicFlora's pages for planted species with no row (fetch.py planted), keyed as the table keys."""
    foa, vf = {}, {}
    for rel in c.manifest:
        k = rel.split("/")[-1][:-5]
        if rel.startswith("foa/member/") and c.ok(rel):
            p = c.json(rel); p = p.get("profile", p)
            att = {a.get("title"): clean(a.get("text")) for a in p.get("attributes", []) if a.get("text")}
            foa[k] = {"uuid": p.get("uuid"), "name": p.get("scientificName"), "att": att, "url": f"https://profiles.ala.org.au/opus/foa/profile/{p.get('uuid')}"}
        if rel.startswith("vicflora/member/") and c.ok(rel):
            d = (c.json(rel) or {}).get("data") or {}
            profs = d.get("taxonConceptProfiles") or []
            vf[k] = {"text": clean(profs[0]["profile"]) if profs else "", "phen": d.get("taxonConceptPhenology") or [], "name": names.get(k, k),
                     "id": json.loads(c.manifest[rel]["post"])["variables"]["id"], "described": bool(profs) and 'class="description"' in profs[0]["profile"]}
    return foa, vf


def decide_members(planted, rows, at, foa, vf, wd, utd):
    """Each planted species' evergreen: its row's where it has one, else the same votes decide_evergreen counts."""
    by_key = {r["key"]: r for r in rows}
    for g, ms in planted.items():
        for k, m in ms.items():
            name, n, row = m
            if row:
                m += ["semi" if by_key[row].get("semi") else by_key[row]["evergreen"], "its row"]
                continue
            v, s, votes = decide_evergreen({"key": k}, at, foa, vf, wd, utd)
            used = sorted({x[0].split(":")[0] for vs in votes.values() for x in vs})
            m += [v, ("by " + ", ".join(SOURCE_WORD.get(u, u) for u in used)) if used else "no source"]
            m.append(s)


SOURCE_WORD = {"austraits": "AusTraits", "foa": "Flora of Australia", "vicflora": "VicFlora", "wikidata": "Wikidata", "utd": "Urban Tree Database",
               "cos_list": "the City of Sydney Tree Species List (CC BY-SA 4.0)"}


def mark_genus(row, rows, planted):
    """A genus cell that rests on a species row's cell, or on a planted species' value, that rests on the City of Sydney
    list says so, naming the list and its licence; and so do its bare and autumn cells where its evergreen does."""
    name = RULES["cos_list"]["name"]
    g, src = row["name"], row["src"]
    members = [r for r in rows if r["name"].split()[0] == g]
    for col in ("form", "evergreen", "semi", "bare", "autumn"):
        t = src.get(col)
        if not t or name in t: continue
        why = []
        if t.startswith(("Its one species row", "All ", "Null, because semi-deciduous, as")):
            why = [r["name"] for r in members if name in (r["src"].get(col) or "")]
        if "by what is planted" in t:
            why += [m[0] for m in (planted.get(g) or {}).values() if len(m) > 4 and SOURCE_WORD["cos_list"] in (m[4] or "")]
        if col in ("bare", "autumn") and name in (src.get("evergreen") or ""):
            why = why or ["the genus's evergreen cell"]
        if why:
            src[col] = t + f". {', '.join(dict.fromkeys(why))} rest{'s' if len(why) == 1 else ''} on the {cos_name()}"


def planted_cell(g, ms):
    """The genus's value where the species decided one way hold thresholds.planted_share of its planted trees (named to a
    species, in the City of Sydney and Melbourne's ten); a species left undecided counts against both."""
    tot = sum(m[1] for m in ms.values())
    if not tot: return None, None
    by = {True: 0, False: 0, None: 0, "semi": 0}
    for m in ms.values(): by[m[3]] += m[1]
    T = RULES["thresholds"]["planted_share"]
    word = {True: "evergreen", False: "deciduous", None: "undecided", "semi": "semi-deciduous"}
    ranked = sorted(ms.items(), key=lambda x: (-x[1][1], x[1][0]))
    big = [(k, m) for k, m in ranked if m[1] >= 0.01 * tot]
    rest = [(k, m) for k, m in ranked if m[1] < 0.01 * tot]
    def one(k, m):
        cite = f"; {m[5]}" if len(m) > 5 and m[5] else ""
        return f"{m[0]} {m[1]:,} {word[m[3]]} ({m[4]}{cite})"
    parts = [one(k, m) for k, m in big]
    if rest:
        rc = collections.Counter()
        for _, m in rest: rc[word[m[3]]] += m[1]
        parts.append(f"and {len(rest)} species under 1% each, {sum(m[1] for _, m in rest):,} trees: " + ", ".join(f"{v:,} {w}" for w, v in rc.most_common()))
    shares = ", ".join(f"{by[v] / tot:.1%} {word[v]}" for v in (False, "semi", True, None) if by[v])
    detail = f"{tot:,} trees of {g} named to a species in the City of Sydney's inventory and Melbourne's ten council inventories: {shares}. " + "; ".join(parts)
    for v in (False, True):
        if by[v] / tot >= T:
            return v, (f"{word[v].capitalize()} by what is planted: {by[v] / tot:.1%} of the genus's planted trees are of species decided {word[v]}, "
                       f"at least the {T:.0%} rules.json thresholds.planted_share asks. Of the " + detail)
    # no full crown in winter: deciduous and semi-deciduous together hold the share, though neither alone does
    if by["semi"] and (by[False] + by["semi"]) / tot >= T:
        return "semi", (f"Semi-deciduous by what is planted: {(by[False] + by['semi']) / tot:.1%} of the genus's planted trees are of species "
                        f"decided deciduous ({by[False] / tot:.1%}) or semi-deciduous ({by['semi'] / tot:.1%}), at least the {T:.0%} rules.json "
                        f"thresholds.planted_share asks, though neither alone does. So at least {T:.0%} of its planted trees thin or stand "
                        f"bare in winter, but fewer than {T:.0%} stand bare: the genus is null, with `semi`. Of the " + detail)
    return None, (f"Left null: what is planted divides, with neither value reaching the {T:.0%} rules.json thresholds.planted_share asks. Of the " + detail)


# ----------------------------------------------------------------------------------------------------------------------- main
def build(c):
    inv = load_inventories(c)
    facts = inventory_facts(c, inv)
    tal = {city: facts["genus"][city] for city in ("sydney", "melbourne")}
    genera = sorted({g for city in tal for g, n in tal[city].items()
                     if n >= RULES["genus_min_trees"] and g and g[0].isupper() and g not in RULES["not_a_genus"]} |
                    {g for g, n in TALLY_GENUS.items() if n >= RULES["tally"]["genus_min_trees"] and g and g[0].isupper()} |
                    {g for g, n in BUSH_GENUS.items() if n >= RULES["bush"]["genus_min_ha"]} |
                    {sp["name"].split()[0] for sp in SPECIES})
    planted = {g: v for g, v in planted_members(inv).items() if g in genera}
    extra = {m[0]: k for ms in planted.values() for k, m in ms.items() if not m[2]}
    at, at_genus = load_austraits(c, set(genera), extra)
    foa, vf = load_texts(c)
    wd = load_wikidata(c)
    utd = load_utd(c, extra)
    wdm = load_wikidata_members(c)
    foam, vfm = load_member_texts(c, {k: n for n, k in extra.items()})
    measured = load_measured(c)
    shown = load_shown(c)
    flowers = load_flowers(c)
    fol = load_foliage(c)
    pals = foliage_palettes(fol)
    PALETTES.update(pals)
    load_cos_list(c)
    rows = []
    for sp in SPECIES:
        k = sp["key"]
        row = {"key": k, "rank": "species", "name": sp["name"], "common": None, "form": None, "evergreen": None, "bare": [],
               "flower": None, "autumn": None, "height": None, "bark": None, "foliage": None, "src": {}}
        src = row["src"]
        src["name"] = name_src(c, sp)
        row["common"], s = common_name(k, foa, facts, wd)
        if s: src["common"] = s
        row["form"], s = form_decided(sp, at, foa, vf)
        if s: src["form"] = s
        ev, s, votes = decide_evergreen(sp, at, foa, vf, wd, utd)
        row["evergreen"] = None if ev == "semi" else ev
        if s: src["evergreen"] = s
        if ev == "semi":
            row = with_semi(row, *semi_cell(sp, foa, vf, c))
        if ev is False or ev == "semi":
            if ev is False:
                row["bare"], s = bare_cell(sp, foa, vf, c)
                src["bare"] = s
            row["autumn"], s = autumn_cell(sp, foa, vf, c, measured)
            if s: src["autumn"] = s
        elif ev is True:
            src["bare"] = "Empty: evergreen (see evergreen)"
        if any(x[0] == "cos_list" for vs in votes.values() for x in vs):
            for col in ("bare", "autumn"):
                if src.get(col): src[col] += f". It rests on the evergreen cell, which rests on the {cos_name()}"
        row["flower"], s = flower_cell(sp, at, foa, vf, c, flowers)
        if s: src["flower"] = s
        v, s = show_cell(sp["key"], row["flower"], foa, vf, shown)
        if v: row["flower"]["show"], src["show"] = v, s
        row["height"], s = height_cell(k, facts, at)
        if s: src["height"] = s
        row["bark"], s = bark_cell(sp, at, foa, vf)
        if s: src["bark"] = s
        row["foliage"], s = foliage_cell(sp, foa, vf, fol, pals)
        if s: src["foliage"] = s
        rows.append(row)
    decide_members(planted, rows, at, {**foa, **foam}, {**vf, **vfm}, {**wd, **wdm}, utd)
    for k in sorted(set(RULES["form_verdicts"]["rows"]) - {r["key"] for r in rows}):
        problem(f"form_verdicts: {k} has no species row")
    grows = [genus_row(g, rows, facts, foa, vf, wd, at_genus, c, planted, utd) for g in genera]
    for r in grows: mark_genus(r, rows, planted)
    for k in CELLS:
        if k == "about": continue
        if k.startswith("genus_") and k[6:] not in genera: problem(f"cells.json has {k}, which is not a common genus")
        if not k.startswith("genus_") and k not in {s['key'] for s in SPECIES}: problem(f"cells.json has unknown key {k}")
    # the pool of deciduous genera must be the genera of the deciduous rows
    dg = {r["name"].split()[0] for r in rows + grows if r["evergreen"] is False}
    pooled = {r["name"].split()[0] for r in rows + grows if r["evergreen"] is False and "pooled" in r["src"].get("bare", "")}
    ids = json.load(open(c.path("inat/ids.json"))) if c.path("inat/ids.json") else {}
    want = ",".join(str(ids.get("pool_genera", {}).get(g)) for g in RULES["deciduous_pool_genera"])
    for rel in [r for r in c.manifest if r.startswith("inat/pool/")]:
        got = urllib.parse.parse_qs(urllib.parse.urlparse(c.manifest[rel]["url"]).query).get("taxon_id", [""])[0]
        if got != want: problem(f"{rel} was counted over another pool of genera than rules.json names: run fetch.py --only inat")
    if pooled - set(RULES["deciduous_pool_genera"]) or set(RULES["deciduous_pool_genera"]) - dg:
        problem(f"rules.json deciduous_pool_genera {sorted(RULES['deciduous_pool_genera'])} should be the genera of the deciduous rows "
                f"({sorted(dg)}) that take pooled months ({sorted(pooled)})")
    out = {
        "about": "Traits for drawing each tree as its species, for both cities. Built by tools/nature/trees/build.py from the open sources "
                 "fetch.py caches; every non-null cell has a src naming the source and the place in it, and a cell nobody can source is "
                 "null. Months are 1 to 12 as observed in south-eastern Australia. A semi-deciduous row has evergreen null, bare empty and "
                 "semi: { months }, the months its crown thins without standing bare. See docs/natural-world/handoff-trait-table.md.",
        "forms": FORMS, "barks": BARKS,
        "sources": RULES["sources"],
        "rows": rows + grows,
    }
    return out, facts, genera, planted


def report(out, facts, genera):
    lines = []
    cols = ["common", "form", "evergreen", "bare", "semi", "flower", "autumn", "height", "bark", "foliage"]
    for rank in ("species", "genus"):
        rs = [r for r in out["rows"] if r["rank"] == rank]
        lines.append(f"## {rank}: {len(rs)} rows")
        for col in cols:
            filled = [r for r in rs if r.get(col) not in (None, [])]
            lines.append(f"- {col}: {len(filled)} filled, {len(rs) - len(filled)} null or empty")
        shows = collections.Counter((r["flower"] or {}).get("show") for r in rs if r["flower"])
        lines.append(f"- flower.show: {shows['mass']} mass, {shows['some']} some, {shows[None]} left out")
    lines.append("\n## foliage palettes (rules.json foliage_photo.palette)")
    for grp, pal in PALETTES.items():
        for h in dict.fromkeys(v[0] for v in pal.values()):
            ws = [w for w, v in pal.items() if v[0] == h]
            lines.append(f"- {grp} {', '.join(repr(w) for w in ws)} → {h} ({hsl_str(h)}; general {RULES['palettes']['foliage'][ws[0]]}): {pal[ws[0]][1]}")
    lines.append("\n## what the rows saying each other word alone measure (not used: the words move from the anchor)")
    for (grp, w), (h, rs) in sorted(WORD_ROWS.items()):
        lines.append(f"- {grp} '{w}': {h} ({hsl_str(h)}) from {len(rs)} rows: " + ", ".join(f"{key_name(r[0])} {r[1]} ({r[2]})" for r in rs))
    lines.append("\n## foliage photographs, too few to use (taxon: photographs, their colours)")
    lines += ["- " + p for p in FOLIAGE_FEW] or ["- none"]
    lines.append("\n## the City of Sydney Tree Species List (rules.json cos_list)")
    rowkeys = {r["key"] for r in out["rows"] if r["rank"] == "species"}
    on = sum(len(v) for v in COS.values())
    lines.append(f"- {on + len(COS_NOTES['unmatched'])} list entries: {sum(len(v) for k, v in COS.items() if k in rowkeys)} meet "
                 f"{len([k for k in COS if k in rowkeys])} species rows; {sum(len(v) for k, v in COS.items() if k not in rowkeys)} name "
                 f"{len([k for k in COS if k not in rowkeys])} species with no row; {len(COS_NOTES['unmatched'])} meet nothing: "
                 + "; ".join(COS_NOTES["unmatched"]))
    def kn(k): return key_name(k) if k in rowkeys else k + " (no row)"
    lines.append(f"- form filled from the list ({len(COS_NOTES['form_filled'])}): " + "; ".join(f"{kn(k)} {v} ('{w}')" for k, v, w in COS_NOTES["form_filled"]))
    lines.append(f"- form: the list agrees with the table for {len(COS_NOTES['form_agree'])} rows and differs for {len(COS_NOTES['form_disagree'])}, "
                 "where the table's is kept: " + "; ".join(f"{kn(k)} {v} from {fr}, list '{w}' ({lv})" for k, v, fr, lv, w in COS_NOTES["form_disagree"]))
    lines.append(f"- form set aside by a verdict (rules.json form_verdicts) ({len(COS_NOTES['form_verdict'])}): " + "; ".join(f"{kn(k)} {f}, the list's {v} ('{w}')" for k, v, w, f in COS_NOTES["form_verdict"]))
    lines.append(f"- form: the list's word gives none ({len(COS_NOTES['form_none'])}): " + "; ".join(f"{kn(k)} '{w}'" for k, w in COS_NOTES["form_none"]))
    word = {True: "evergreen", False: "deciduous", None: "null"}
    lines.append(f"- evergreen settled by the list ({len(COS_NOTES['evergreen_filled'])}): " + "; ".join(f"{kn(k)} {word[v]} ('{w}')" for k, v, w in COS_NOTES["evergreen_filled"]))
    def both(xs): return f"{sum(x[0] in rowkeys for x in xs)} species rows and {sum(x[0] not in rowkeys for x in xs)} species with no row"
    lines.append(f"- evergreen: the list agrees for {both(COS_NOTES['evergreen_agree'])}, and differs for {both(COS_NOTES['evergreen_disagree'])}, where the "
                 "table's is kept: " + "; ".join(f"{kn(k)} {word[v]}, list '{w}'" for k, v, w in COS_NOTES["evergreen_disagree"]))
    lines.append(f"- evergreen left null though the list speaks ({len(COS_NOTES['evergreen_open'])}): " + "; ".join(f"{kn(k)} '{w}' ({t[:160]})" for k, w, t in COS_NOTES["evergreen_open"]))
    lines.append(f"- semi-deciduous rows the list speaks of, kept semi ({len(COS_NOTES['evergreen_semi'])}): " + "; ".join(f"{kn(k)} '{w}'" for k, w in COS_NOTES["evergreen_semi"]))
    for f in ("shape", "dormancy"):
        lines.append(f"- {f}: entries that differ, so no value ({len(COS_NOTES[f + '_split'])}): " + " | ".join(COS_NOTES[f + "_split"]))
    marked = collections.Counter(r["rank"] + " " + col for r in out["rows"] for col, t in r["src"].items() if RULES["cos_list"]["name"] in t)
    lines.append("- cells whose src names the list: " + ", ".join(f"{v} {k}" for k, v in sorted(marked.items())))
    lines.append("\n## problems")
    lines += ["- " + p for p in PROBLEMS] or ["- none"]
    lines.append("\n## unmatched inventory names (top 15 each)")
    for city, cnt in facts["unmatched"].items():
        lines.append(f"- {city}: " + "; ".join(f"{n} {k}" for n, k in cnt.most_common(15)))
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", action="append", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "shared/nature/trees.json"))
    ap.add_argument("--report")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    c = Cache([os.path.abspath(x) for x in a.cache])
    out, facts, genera, planted = build(c)
    text = json.dumps(out, indent=1, ensure_ascii=False) + "\n"
    rep = report(out, facts, genera)
    if a.report: open(a.report, "w").write(rep + "\n")
    print(rep)
    if a.check:
        same = os.path.exists(a.out) and open(a.out).read() == text
        print("trees.json is " + ("up to date" if same else "NOT what the sources give: rebuild it"))
        sys.exit(0 if same else 1)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w").write(text)
    print("wrote", a.out, len(out["rows"]), "rows")
