"""What every city's council tree inventories share: cities/<id>_trees.py reads its councils' files with these.

A council's file becomes, row by row, either a `Tree` (a tree that stands, as the council records it) or the reason it was
dropped. Names go through tools/bake/trees/names.csv, one table for both cities: a council's spelling, cleaned and compared
without case, to the accepted botanical name, a common name, its rank (species or genus) and how the match was made. Heights
come from the council's measurement, else the middle of its height class; what is left is the city's to fill (Vicmap's
measured points in Melbourne), then a fit of height on trunk diameter made from the councils' own measured trees, then the
USFS Urban Tree Database's equations from trunk diameter, then the median of the genus among measured trees.

Standard library only, so that the readers' pure functions can be tested without the bake's environment.
"""
import collections, csv, io, math, os, re, statistics, struct, unicodedata, zipfile
from typing import NamedTuple, Optional

NAMES_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trees', 'names.csv')
NAMES_COLUMNS = ['spelling', 'name', 'common', 'rank', 'how', 'sources']
# a species' common name as the councils give it, city by city, where it is not the one names.csv gives (common_names.py)
COMMON_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trees', 'common-names.csv')


class Tree(NamedTuple):
    """One standing tree as a council records it. `h` is set when the council gives a height: hhow 'measured', or 'class'
    for the middle of a height class. `planted` (a year, or 0) is used only to refuse a LiDAR height measured before the
    tree was planted; it is never written out, since councils' planting years are often placeholders."""
    lon: float
    lat: float
    spelling: str               # the council's name for the tree, botanical or common, as written
    common: str = ''            # the council's common name, where it gives one beside the botanical
    h: Optional[float] = None
    hhow: str = ''
    crown: Optional[float] = None   # crown diameter (spread) in metres
    dbh: Optional[float] = None     # trunk diameter at breast height, cm
    planted: int = 0


# ---- reading files

def text(path):
    """A council's CSV as text: UTF-8 where it is, else Windows-1252 (Port Phillip's and Yarra's quotes and ×)."""
    with open(path, 'rb') as f: b = f.read()
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode('cp1252')


def rows_csv(path):
    return csv.DictReader(io.StringIO(text(path)))


def rows_dbf(zpath):
    """The records of the one .dbf in a zipped shapefile, as dicts of trimmed strings (dBASE III, character fields)."""
    z = zipfile.ZipFile(zpath); n = next(i.filename for i in z.infolist() if i.filename.lower().endswith('.dbf'))
    with z.open(n) as h:
        head = h.read(32); count, hlen, rlen = struct.unpack('<IHH', head[4:12]); desc = h.read(hlen - 32); fields = []
        for k in range(0, len(desc) - 1, 32):
            d = desc[k:k + 32]
            if d[0] == 0x0D: break
            fields.append((d[:11].split(b'\0')[0].decode('latin-1'), d[16]))
        for _ in range(count):
            rec = h.read(rlen)
            if len(rec) < rlen: break
            if rec[:1] == b'*': continue   # deleted
            o = 1; row = {}
            for name, ln in fields: row[name] = rec[o:o + ln].decode('latin-1').strip(); o += ln
            yield row


def num(s):
    """A positive number from a council's cell, or None: '', '0', 'None', 'Not Specified' and the like are no value."""
    if s is None: return None
    if isinstance(s, (int, float)): v = float(s)
    else:
        m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:m|cm)?\s*', str(s))
        if not m: return None
        v = float(m.group(1))
    return v if v > 0 and math.isfinite(v) else None


def middle(s, classes):
    """The middle of a class such as '06-10', '5.1 - 10 m' or '15+m', in the class's own units. `classes` gives the open top
    class's value (the lower bound plus half the width of the class below), since an open class has no middle."""
    if s is None: return None
    s = str(s).strip()
    if s in classes: return classes[s]
    m = re.fullmatch(r'<?\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*(?:m|mm|cm|metres)?', s)
    if not m: return None
    a, b = float(m.group(1)), float(m.group(2))
    return (a + b) / 2 if b > a else None


# ---- names

def clean(s):
    """A council's spelling tidied, not changed: Unicode composed, curly quotes straightened, the City of Melbourne's broken
    quotes ('Ÿ??') read as quotes, spaces collapsed."""
    s = unicodedata.normalize('NFC', str(s or ''))
    s = s.replace('Ÿ??', "'").replace('‘', "'").replace('’', "'").replace('“', '"').replace('”', '"').replace('`', "'")
    return re.sub(r'\s+', ' ', s).strip()


def key(s):
    return clean(s).casefold()


# A council's word for no tree or no name: these map to nothing in names.csv (the tree, if it stands, keeps no taxon)
NOT_A_NAME = re.compile(r'^(unknown( (sp\.?|species))?|unkown|unidentified( sp\.?)?|not specified|not applicable|n/?a|none|'
                        r'to be determined|to define|tbd|tbc|no common name|no details|-+|\?+|x|'
                        r'natives?(\s*-?\s*mixed)?|ornamentals?(\s*-?\s*mixed)?|conifers?|powerline trees?|mixed( planting| species)?|'
                        r'various|shrubs?|hedge|vacant.*|stump.*|dead.*|removed.*)$', re.I)
STOP = {'sp', 'spp', 'species', 'cv', 'var', 'subsp', 'ssp', 'hybrid', 'hyb', 'unknown', 'cultivar', 'mixed', 'grafted', 'form', 'f', 'group',
        'not', 'specified', 'applicable', 'sp.', 'spp.', 'cv.', 'var.', 'subsp.', 'ssp.', 'f.'}


def binomial(s):
    """The genus, and the species epithet where there is one, from a council's botanical spelling, as a query for name
    matching: 'Genus epithet', 'Genus x epithet' for a named hybrid, or 'Genus' (also for a hybrid written as a formula of
    its parents). Cultivars, subspecies and varieties fold into their species. None when the spelling does not begin with a genus-like word (a common name, or no name)."""
    s = clean(s)
    if not s or NOT_A_NAME.match(s): return None
    s = re.sub(r"'[^']*('|$)", ' ', s)          # cultivar names in quotes, closed or not
    s = re.sub(r'"[^"]*("|$)', ' ', s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    t = s.split()
    if not t: return None
    # an intergeneric hybrid's marker before the genus: 'x Cupressocyparis', 'XCupressocyparis', '× Chitalpa'
    if t[0] in ('x', 'X', '×') and len(t) > 1: t = t[1:]
    elif re.fullmatch(r'[Xx×][A-Z][a-z]{2,}', t[0]): t[0] = t[0][1:]
    g = t[0]
    if not re.fullmatch(r'[A-Za-z][a-z]{2,}|[A-Z]{3,}', g): return None
    g = g.capitalize()
    rest = t[1:]
    hybrid = False
    if rest and rest[0] in ('x', 'X', '×'): hybrid, rest = True, rest[1:]
    # the marker run into the epithet ('xacerifolia', 'Xblireana'), but not an epithet that begins with x ('xanthocarpa')
    elif rest and re.fullmatch(r'[xX×][a-z]{3,}', rest[0]) and not re.match(r'[xX](anth|er|y|iph)', rest[0]):
        hybrid, rest = True, [rest[0][1:]] + rest[1:]
    if not rest: return g
    e = rest[0]
    if e.lower().rstrip('.') in {w.rstrip('.') for w in STOP}: return g
    e = re.split(r'-(?=[A-Z])', e)[0]               # 'leucoxylon-Dwarf'
    e = e.rstrip('.,;:')
    if not re.fullmatch(r'[A-Za-z][A-Za-z\-]{2,}', e): return g
    if any(w in ('x', 'X', '×') for w in rest[1:]): return g   # a hybrid formula ('Acer truncatum x A. platanoides'): the genus
    return f'{g} {"x " if hybrid else ""}{e.lower()}'


def display(name):
    """An accepted name as written for people: the Atlas's hybrid 'x' as '×'."""
    name = re.sub(r'(?<=\s)x(?=\s)', '×', name or '')
    return re.sub(r'^x(?=\s)', '×', name)


def trait_key(name):
    """The trait table's key for an accepted name (docs/NATURAL_WORLD_PLAN.md, the tree contract): lower case, ASCII,
    hyphens; '×' as 'x'."""
    s = unicodedata.normalize('NFKD', (name or '').replace('×', 'x')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def load_names(path=NAMES_CSV):
    """names.csv as {key(spelling): (name, common, rank)}; a spelling that maps to nothing gives ('', '', '')."""
    out = {}
    if not os.path.exists(path): return out
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f): out[key(r['spelling'])] = (r['name'], r['common'], r['rank'])
    return out


def load_common(city, path=COMMON_CSV):
    """common-names.csv for `city`: {accepted name: the common name its councils, or both cities' councils, give it}."""
    out = {}
    if not os.path.exists(path): return out
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['city'] == city: out[r['name']] = r['common']
    return out


def with_common(nm, city, path=COMMON_CSV):
    """(name, common, rank) for each tree, a species' common name taken from common-names.csv where it gives one for `city`;
    a genus's, and a species' the table leaves out, as names.csv gives it."""
    c = load_common(city, path)
    return [(n, c.get(n, cm) if rk == 'species' else cm, rk) for n, cm, rk in nm]


def genus(name):
    n = (name or '').replace('×', ' ').split()
    return n[0] if n else ''


# ---- heights from trunk diameter: the USFS Urban Tree Database (McPherson, van Doorn and Peper 2016, RDS-2016-0005)

# The regions whose climate is nearest Melbourne's (mild, oceanic, about 650 mm of rain): first the Californian coasts, then
# the Pacific Northwest and the Sacramento and inland valleys. A species takes the first region that has an equation for it.
UTD_REGIONS = ['NoCalC', 'SoCalC', 'PacfNW', 'SacVal', 'InlVal', 'InlEmp']


def utd_equations(zpath, regions=UTD_REGIONS):
    """{species binomial, lower case: (region, form, coefficients, lowest, highest)} for tree height from trunk diameter."""
    z = zipfile.ZipFile(zpath)
    n = next(i.filename for i in z.infolist() if i.filename.endswith('TS6_Growth_coefficients.csv'))
    rows = list(csv.DictReader(io.StringIO(z.read(n).decode('latin-1'))))
    out = {}
    for reg in regions:
        for r in rows:
            comp = (r.get('Predicts component ') or r.get('Predicts component') or '').strip()
            if r['Region'] != reg or r['Independent variable'].strip() != 'dbh' or comp != 'tree ht': continue
            k = binomial(r['Scientific Name'])
            if not k: continue
            k = k.lower()
            if k in out: continue
            co = [float(r[c]) if r[c].strip() else 0.0 for c in 'abcde']
            out[k] = (reg, r['EqName'].strip(), co, float(r['Apps min']), float(r['Apps max']))
    return out


def utd_height(eq, dbh):
    """A tree's height in metres from its trunk diameter in cm, by the database's equation, kept inside the range of heights
    the database says the equation can be applied to. The log and exponential forms carry the model's mean squared error in
    coefficient c (the database's own note); loglogw1 adds mse/2 outside the logarithm, as the other forms do."""
    _, form, (a, b, c, d, e), lo, hi = eq
    x = dbh
    if form == 'lin': y = a + b * x
    elif form == 'quad': y = a + b * x + c * x * x
    elif form == 'cub': y = a + b * x + c * x * x + d * x ** 3
    elif form == 'quart': y = a + b * x + c * x * x + d * x ** 3 + e * x ** 4
    elif form.startswith('loglogw'):
        m = {'1': 1, '2': math.sqrt(x), '3': x, '4': x * x}[form[-1]]
        y = math.exp(a + b * math.log(math.log(x + 1)) + m * c / 2)
    elif form.startswith('expow'):
        m = {'1': 1, '2': math.sqrt(x), '3': x, '4': x * x}[form[-1]]
        y = math.exp(a + b * x + m * c / 2)
    else: return None
    return min(max(y, lo), hi)


# ---- heights from trunk diameter: a fit of the councils' own trees

def _line(pts):
    """Least squares (a, b) of y = a + b x through `pts`, or None if the x do not vary."""
    n = len(pts)
    if n < 2: return None
    mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    if sxx < 1e-9: return None
    b = sum((x - mx) * (y - my) for x, y in pts) / sxx
    return my - b * mx, b


def _pct(sorted_v, p):
    return sorted_v[min(len(sorted_v) - 1, max(0, round(p / 100 * (len(sorted_v) - 1))))]


def fit_heights(pairs, least=50):
    """Height from trunk diameter, genus by genus, from trees measured for both: log height = a + b log diameter, by least
    squares, fitted again twice without the trees that lie more than 2.5 robust deviations off the line (a diameter in the
    wrong units, a height mistyped). `pairs` is (genus, diameter in cm, height in m). Returns genus -> (a, b, d1, d99, h1,
    h99), the last four the diameters and heights at the 1st and 99th percentiles of the trees kept, which hold a prediction
    inside what was measured. A genus needs `least` trees, after the outliers are dropped, and a slope between 0 and 1.5."""
    by = collections.defaultdict(list)
    for g, d, h in pairs:
        if g and d and h and d > 0 and h > 0: by[g].append((math.log(d), math.log(h)))
    out = {}
    for g, v in by.items():
        if len(v) < least: continue
        keep = v
        for _ in range(3):
            line = _line(keep)
            if line is None: break
            a, b = line
            res = [y - a - b * x for x, y in keep]
            c = statistics.median(res); mad = 1.4826 * statistics.median(abs(e - c) for e in res) or 1e-6
            keep = [(x, y) for x, y in v if abs(y - a - b * x - c) <= 2.5 * mad]
        line = _line(keep) if len(keep) >= least else None
        if line is None or not 0 < line[1] < 1.5: continue
        ds, hs = sorted(math.exp(x) for x, _ in keep), sorted(math.exp(y) for _, y in keep)
        out[g] = (line[0], line[1], _pct(ds, 1), _pct(ds, 99), _pct(hs, 1), _pct(hs, 99))
    return out


def fitted(f, dbh):
    """A height in metres from a trunk diameter in cm by a genus's fit (fit_heights), the diameter held inside the range the
    fit was made on and the height inside the heights it was made from."""
    a, b, d1, d99, h1, h99 = f
    return min(max(math.exp(a + b * math.log(min(max(dbh, d1), d99))), h1), h99)


# ---- the same tree in two files

def dedupe(trees, srcs, genera, prio, metres=2.0):
    """Indexes of trees to drop because another file lists the same tree: a tree of another file (or of the same council's
    other file) within `metres`, of the same genus where both are named. Of a pair the one with the higher `prio` stays.
    Also drops one of two records of one file at one place (within 0.2 m) with the same name, the lower `prio`. Returns
    ({index: reason}, number of pairs across files, number of repeats within a file)."""
    lat0 = statistics.median(t.lat for t in trees) if trees else 0
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110574
    cell = collections.defaultdict(list)
    xy = [(t.lon * kx, t.lat * ky) for t in trees]
    for i, (x, y) in enumerate(xy): cell[(int(x // metres), int(y // metres))].append(i)
    drop = {}; across = within = 0
    for i, (x, y) in enumerate(xy):
        if i in drop: continue
        cx, cy = int(x // metres), int(y // metres)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in cell.get((cx + dx, cy + dy), ()):
                    if j <= i or j in drop or i in drop: continue
                    dd = math.hypot(xy[j][0] - x, xy[j][1] - y)
                    if dd > metres: continue
                    same_file = srcs[i] == srcs[j]
                    if same_file:
                        if dd <= 0.2 and key(trees[i].spelling) == key(trees[j].spelling): drop[j if prio[i] >= prio[j] else i] = 'listed twice in one file'; within += 1
                        continue
                    if genera[i] and genera[j] and genera[i] != genera[j]: continue
                    lose = j if prio[i] >= prio[j] else i
                    drop[lose] = 'listed by two files'; across += 1
    return drop, across, within


def cut(t, bounds):
    """The trees of `t` (the contract's arrays, by name) inside `bounds`, (south, west, north, east)."""
    S, W, N, E = bounds
    ok = [S <= la <= N and W <= lo <= E for lo, la in zip(t['lon'], t['lat'])]
    return {k: v[ok] if hasattr(v, 'shape') else [x for x, o in zip(v, ok) if o] for k, v in t.items()}
