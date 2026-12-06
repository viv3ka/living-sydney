"""Sydney's bush: a likely species for each of the bake's own trees that stands in mapped native vegetation, estimated from
the community the NSW State Vegetation Type Map puts there and labelled so (the tree contract's pools, "Two more hooks", in
docs/NATURAL_WORLD_PLAN.md; workstream F, item 2).

cities/sydney.py names `TREE_SOURCES` and `TREE_POOLS` from here. Two sources, both CC BY 4.0, both fetched once into the
bake's cache (.geo/sydney/misc), never into the repository:

- The State Vegetation Type Map, extant, release C2.0.M2.2 (`nsw-svtm-extant-pct`): where each plant community type (PCT)
  stands. Its polygon layer is paged by object id, 1,000 polygons a request, simplified to about 3 m (`maxAllowableOffset`),
  only the polygons of native vegetation ('Not classified', PCT 0, is cleared or built land), into misc/svtm/; then traced
  onto a grid of 1/10,000 of a degree each way (about 11 m north to south and 9 m east to west), misc/svtm-pct.npz.
- BioNet's Vegetation Classification (`bionet-vegclass-pct-growthform`): each community's species from the survey plots that
  define it, with how often each is found (frequency) and its median cover score, into misc/bionet/.

What is drawn from them is a table in the repository, tools/bake/trees/sydney-bush.json: for each community that has trees,
its trees by accepted name (tools/bake/trees/names.csv) with a weight, frequency times the cover a tree of that score has on
average, the long tail cut. `TREE_SOURCES` is the City of Sydney's inventory first (cities/sydney_trees.py) and then one
source a community, in the table's order; `TREE_POOLS(geo, bounds)` gives the contract's grid and pools from the cache.

  python tools/bake/cities/sydney_bush.py fetch .geo/sydney    fetch what is missing (about 110 + 20 requests, once)
  python tools/bake/cities/sydney_bush.py grid .geo/sydney     trace the cached polygons onto the grid
  python tools/bake/cities/sydney_bush.py fetch-strata .geo/sydney   BioNet's strata and descriptions and AusTraits (28 requests)
  python tools/bake/cities/sydney_bush.py build .geo/sydney    the pools table, names.csv's new rows, the strata and the tally
  python tools/bake/cities/sydney_bush.py strata .geo/sydney   the strata alone, into the table as it stands, and what they give
  python tools/bake/cities/sydney_bush.py pools .geo/sydney    what TREE_POOLS gives for the whole map, and how long it takes

Requests carry a generic client name and nothing else; one at a time, a second apart at least.
"""
import collections, csv, gzip, json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..')
TABLE = os.path.join(HERE, '..', 'trees', 'sydney-bush.json')
TALLY = os.path.join(ROOT, 'docs', 'natural-world', 'sydney-bush-taxa.csv')
UA = {'User-Agent': 'open-data-client/1.0'}

SVTM = 'https://mapprod3.environment.nsw.gov.au/arcgis/rest/services/VIS/SVTM_NSW_Extant_PCT/MapServer/3/query'
SVTM_ID, SVTM_NAME, SVTM_ASOF, SVTM_RELEASE, LICENCE = 'nsw-svtm-extant-pct', 'State Vegetation Type Map', '2025', 'C2.0.M2.2', 'CC BY 4.0'
BIONET = 'https://data.bionet.nsw.gov.au/biosvcapp/odata/'
BIONET_ID = 'bionet-vegclass-pct-growthform'
PAGE = 1000                    # polygons a request: the layer's maxRecordCount
SIMPLIFY = 0.00003             # degrees, about 3 m: a third of a cell, and less than the map's own 5 m pixel
CELL = 1e-4                    # degrees each way: about 11 m north to south and 9 m east to west at Sydney
MOST_BYTES = 500_000_000       # stop and report, as the brief asks, before one source passes this
MOST_REQUESTS = 400


def _read(path):
    with open(path, encoding='utf-8') as f: return json.load(f)


def _write(path, obj, indent=None):
    with open(path, 'w', encoding='utf-8') as f: json.dump(obj, f, indent=indent)


def city_bounds():
    """The whole map's (south, west, north, east), from shared/cities/sydney.json: the grid always covers it, also in a
    BAKE_BOX bake, so a box takes the cells the whole city would."""
    b = _read(os.path.join(ROOT, 'shared', 'cities', 'sydney.json'))['bounds']
    return b['south'], b['west'], b['north'], b['east']


class Polite:
    """GET and POST, one at a time, each request starting a second or more after the last, retried with a pause on failure;
    counts requests and bytes, and refuses past MOST_REQUESTS or MOST_BYTES."""
    def __init__(self, gap=1.05):
        import requests
        self.s = requests.Session(); self.s.headers.update(UA); self.gap = gap; self.last = 0.0; self.n = 0; self.bytes = 0

    def __call__(self, method, url, **kw):
        if self.n >= MOST_REQUESTS or self.bytes >= MOST_BYTES:
            raise SystemExit(f'stopped at {self.n} requests and {self.bytes:,} bytes: more than the brief allows without asking')
        for t in range(5):
            time.sleep(max(0.0, self.gap - (time.time() - self.last))); self.last = time.time(); self.n += 1
            try:
                r = self.s.request(method, url, timeout=300, **kw)
                if r.status_code in (429, 500, 502, 503, 504): raise IOError(f'{r.status_code}')
                r.raise_for_status(); self.bytes += len(r.content)
                d = r.json()
                if isinstance(d, dict) and 'error' in d: raise IOError(str(d['error'])[:300])
                return d, len(r.content)
            except Exception as e:
                if t == 4: raise
                print('retrying after', e, flush=True); time.sleep(15 * (t + 1))


# ---- the State Vegetation Type Map

def _where(box):
    s, w, n, e = box
    return dict(where='PCTID>0', geometry=f'{w},{s},{e},{n}', geometryType='esriGeometryEnvelope', inSR=4326,
                spatialRel='esriSpatialRelIntersects')


def fetch_svtm(misc, box=None, get=None):
    """The map's native vegetation in `box` (the whole map by default): first the communities in it with their polygons'
    count and area (one request), then every polygon's id (one), then the polygons, 1,000 ids a request, each page kept
    as misc/svtm/page-NNNN.json.gz as it comes, so that a broken run resumes. Returns (requests, bytes) asked this time."""
    box = box or city_bounds(); d = os.path.join(misc, 'svtm'); os.makedirs(d, exist_ok=True)
    get = get or Polite(); n0, b0 = get.n, get.bytes
    meta = os.path.join(d, 'communities.json')
    if not os.path.exists(meta):
        stats = [dict(statisticType='count', onStatisticField='OBJECTID', outStatisticFieldName='polygons'),
                 dict(statisticType='sum', onStatisticField='Shape_Area', outStatisticFieldName='area')]
        r, nb = get('GET', SVTM, params=dict(_where(box), groupByFieldsForStatistics='PCTID,PCTName,vegClass,vegForm',
                                              outStatistics=json.dumps(stats), f='json'))
        rows = sorted((f['attributes'] for f in r['features']), key=lambda a: a['PCTID'])
        _write(meta, dict(fetched=time.strftime('%Y-%m-%d'), release=SVTM_RELEASE, box=box, bytes=nb, communities=rows), indent=0)
    ids_path = os.path.join(d, 'ids.json')
    if not os.path.exists(ids_path):
        r, nb = get('GET', SVTM, params=dict(_where(box), returnIdsOnly='true', f='json'))
        _write(ids_path, dict(fetched=time.strftime('%Y-%m-%d'), box=box, bytes=nb, ids=sorted(r['objectIds'])))
    ids = _read(ids_path)['ids']
    pages = [ids[i:i + PAGE] for i in range(0, len(ids), PAGE)]
    for k, page in enumerate(pages):
        path = os.path.join(d, f'page-{k:04d}.json.gz')
        if os.path.exists(path): continue
        r, nb = get('POST', SVTM, data=dict(objectIds=','.join(map(str, page)), outFields='OBJECTID,PCTID', returnGeometry='true',
                                             outSR=4326, maxAllowableOffset=SIMPLIFY, geometryPrecision=6, f='json'))
        got = {f['attributes']['OBJECTID'] for f in r['features']}
        if got != set(page): raise IOError(f'page {k}: asked for {len(page)} polygons, got {len(got)}')
        with gzip.open(path + '.part', 'wt', encoding='utf-8') as f:
            json.dump(dict(fetched=time.strftime('%Y-%m-%d'), bytes=nb, features=[[f['attributes']['OBJECTID'], f['attributes']['PCTID'], f['geometry']['rings']] for f in r['features']]), f)
        os.replace(path + '.part', path)
        print(f'svtm page {k + 1}/{len(pages)}: {len(page)} polygons, {nb:,} bytes; {get.bytes - b0:,} bytes in {get.n - n0} requests so far', flush=True)
    return get.n - n0, get.bytes - b0


def svtm_pages(misc):
    """The cached polygons as (PCT id, rings) in object-id order; each ring a list of [lon, lat]."""
    d = os.path.join(misc, 'svtm'); ids = _read(os.path.join(d, 'ids.json'))['ids']
    for k in range((len(ids) + PAGE - 1) // PAGE):
        with gzip.open(os.path.join(d, f'page-{k:04d}.json.gz'), 'rt', encoding='utf-8') as f:
            for oid, pct, rings in json.load(f)['features']: yield pct, rings


# ---- BioNet's Vegetation Classification

def _q(s): return "'" + str(s).replace("'", "''") + "'"


def odata(get, entity, flt, select, top=None):
    """Every row of an OData entity set that `flt` selects, following the service's next links; ([rows], bytes)."""
    rows, nb = [], 0
    params = {'$filter': flt, '$select': select}
    if top: params['$top'] = top
    url = BIONET + entity
    while url:
        d, b = get('GET', url, params=params); nb += b; rows += d.get('value', [])
        url, params = d.get('@odata.nextLink'), None
    return rows, nb


GF_FIELDS = 'PCTID,PCTName,status,primaryGrowthFormGroup,scientificName,speciesFrequency,medianCoverScore'
DEF_FIELDS = ('PCTID,PCTName,status,classificationType,vegetationClass,vegetationFormation,totalNumberOfReplicates,'
              'numberOfPrimaryReplicates,dcterms_modified')
SP_FIELDS = ('scientificName,taxonRank,isCurrent,currentScientificName,vernacularName,currentVernacularName,primaryGrowthForm,'
             'primaryGrowthFormGroup,secondaryGrowthForms,secondaryGrowthFormGroups,establishmentMeans')


def fetch_bionet(misc, get=None, batch=8):
    """For every community the cached map holds: its definition (name, class, formation, plots) and every species of its
    growth-form table, all growth forms, in misc/bionet/; then BioNet's own record of each species that is a tree or of
    the group 'Other' (where palms are), for its current name, common name and growth forms. One full record of each
    entity set is kept too, for its rights statement. Returns (requests, bytes) asked this time."""
    d = os.path.join(misc, 'bionet'); os.makedirs(d, exist_ok=True)
    get = get or Polite(); n0, b0 = get.n, get.bytes
    pcts = [c['PCTID'] for c in _read(os.path.join(misc, 'svtm', 'communities.json'))['communities'] if c['PCTID'] > 0]
    groups = [pcts[i:i + batch] for i in range(0, len(pcts), batch)]
    for name, entity, fields in (('definitions', 'VegetationClassification_PCTDefinition', DEF_FIELDS),
                                 ('growthform', 'VegetationClassification_PCTGrowthForm', GF_FIELDS)):
        path = os.path.join(d, name + '.json')
        if os.path.exists(path): continue
        rows, nb = [], 0
        for g in groups:
            r, b = odata(get, entity, ' or '.join(f'PCTID eq {p}' for p in g), fields); rows += r; nb += b
            print(f'bionet {name}: {len(rows)} rows, {nb:,} bytes', flush=True)
        _write(path + '.part', dict(fetched=time.strftime('%Y-%m-%d'), bytes=nb, requests=len(groups), rows=rows))
        os.replace(path + '.part', path)
    path = os.path.join(d, 'rights.json')
    if not os.path.exists(path):
        out = {}
        for entity in ('VegetationClassification_PCTDefinition', 'VegetationClassification_PCTGrowthForm', 'SpeciesNames'):
            r, b = get('GET', BIONET + entity, params={'$top': 1}); v = r['value'][0]
            out[entity] = {k: v.get(k) for k in v if k.startswith('dcterms') or k in ('institutionCode', 'collectionCode', 'datasetName')}
        _write(path, dict(fetched=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), records=out), indent=1)
    path = os.path.join(d, 'species.json')
    if not os.path.exists(path):
        gf = _read(os.path.join(d, 'growthform.json'))['rows']
        names = sorted({r['scientificName'] for r in gf if r['primaryGrowthFormGroup'] in ('Tree (TG)', 'Other (OG)')})
        rows, nb = [], 0
        for i in range(0, len(names), 15):
            r, b = odata(get, 'SpeciesNames', ' or '.join(f'scientificName eq {_q(n)}' for n in names[i:i + 15]), SP_FIELDS); rows += r; nb += b
        print(f'bionet species: {len(rows)} records for {len(names)} names, {nb:,} bytes', flush=True)
        _write(path + '.part', dict(fetched=time.strftime('%Y-%m-%d'), bytes=nb, rows=rows))
        os.replace(path + '.part', path)
    return get.n - n0, get.bytes - b0


ST_FIELDS = ('PCTID,PCTName,dominantStratum,emergentStratumSpeciesList,upperStratumSpeciesList,midStratumSpeciesList,'
             'upper1HeightData,mid1HeightData')
DESC_FIELDS = 'PCTID,PCTName,vegetationDescription'


def fetch_strata(misc, get=None, batch=8):
    """For each pooled tree's stratum: every one of BioNet's stratum records that names a species in an emergent, upper or
    mid stratum, into misc/bionet/strata.json (only the types before 2022 have any; the map's have none), and the
    description of every community the cached map holds, into misc/bionet/descriptions.json. Returns (requests, bytes)."""
    d = os.path.join(misc, 'bionet'); os.makedirs(d, exist_ok=True)
    get = get or Polite(); n0, b0 = get.n, get.bytes
    path = os.path.join(d, 'strata.json')
    if not os.path.exists(path):
        rows, nb = odata(get, 'VegetationClassification_PCTStratumData', 'emergentStratumSpeciesList ne null or '
                         'upperStratumSpeciesList ne null or midStratumSpeciesList ne null', ST_FIELDS)
        print(f'bionet strata: {len(rows)} records, {nb:,} bytes', flush=True)
        _write(path + '.part', dict(fetched=time.strftime('%Y-%m-%d'), bytes=nb, rows=rows)); os.replace(path + '.part', path)
    path = os.path.join(d, 'descriptions.json')
    if not os.path.exists(path):
        pcts = [c['PCTID'] for c in _read(os.path.join(misc, 'svtm', 'communities.json'))['communities'] if c['PCTID'] > 0]
        rows, nb = [], 0
        for i in range(0, len(pcts), batch):
            r, b = odata(get, 'VegetationClassification_PCTDefinition', ' or '.join(f'PCTID eq {p}' for p in pcts[i:i + batch]), DESC_FIELDS)
            rows += r; nb += b
        print(f'bionet descriptions: {len(rows)} communities, {nb:,} bytes', flush=True)
        _write(path + '.part', dict(fetched=time.strftime('%Y-%m-%d'), bytes=nb, rows=rows)); os.replace(path + '.part', path)
    return get.n - n0, get.bytes - b0


# ---- the grid: which community stands where

def spans(rings, south, west, rows, cols, cell=CELL):
    """The cells one polygon covers, as (row, first column, column after the last), row 0 at the north edge of a grid of
    `rows` × `cols` cells of `cell` degrees whose south-west corner is (south, west). A cell is covered when its centre is
    inside the polygon by the even-odd rule over all its rings, so a hole is a hole and an Esri polygon's several outer
    rings need no sorting; an edge counts for the rows whose centre line it reaches from below but not above, so a vertex
    on a centre line is counted once."""
    north = south + rows * cell; hits = collections.defaultdict(list)
    for ring in rings:
        pts = [((lon - west) / cell - 0.5, (north - lat) / cell - 0.5) for lon, lat in ring]
        if pts and pts[0] != pts[-1]: pts.append(pts[0])
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
            if v0 == v1: continue
            lo, hi = (v0, v1) if v0 < v1 else (v1, v0)
            r0, r1 = max(math.ceil(lo), 0), min(math.ceil(hi), rows)
            if r0 >= r1: continue
            k = (u1 - u0) / (v1 - v0)
            for r in range(r0, r1): hits[r].append(u0 + (r - v0) * k)
    out = []
    for r in sorted(hits):
        xs = sorted(hits[r])
        for a, b in zip(xs[0::2], xs[1::2]):
            c0, c1 = max(math.ceil(a), 0), min(math.ceil(b), cols)
            if c0 < c1: out.append((r, c0, c1))
    return out


def grid_shape(box, cell=CELL):
    s, w, n, e = box
    return round((n - s) / cell), round((e - w) / cell)


def trace(polygons, box, cell=CELL):
    """Every (PCT id, rings) traced onto a grid over `box` (south, west, north, east): a 2-D uint16 array of PCT ids, 0 where
    no native vegetation is mapped, rows from north to south. Where two polygons overlap, the later one's id stands."""
    import numpy as np
    rows, cols = grid_shape(box, cell); g = np.zeros((rows, cols), 'u2')
    for k, (pct, rings) in enumerate(polygons):
        for r, c0, c1 in spans(rings, box[0], box[1], rows, cols, cell): g[r, c0:c1] = pct
        if k and k % 20000 == 0: print('traced', k, 'polygons', flush=True)
    return g


GRID = 'svtm-pct.npz'


def grid_path(geo):
    """Where the traced grid is: the city's cache, also for a BAKE_BOX bake (whose folder sits inside the city's)."""
    for d in (geo, os.path.dirname(os.path.abspath(geo))):
        p = os.path.join(d, 'misc', GRID)
        if os.path.exists(p): return p
    return os.path.join(geo, 'misc', GRID)


def make_grid(geo):
    """Trace the cached polygons (fetching what is missing) onto the whole map's grid, and keep it as misc/svtm-pct.npz."""
    import numpy as np
    misc = os.path.join(geo, 'misc'); box = city_bounds()
    if not os.path.exists(os.path.join(misc, 'svtm', 'ids.json')) or len(os.listdir(os.path.join(misc, 'svtm'))) < 3: fetch_svtm(misc, box)
    else: fetch_svtm(misc, box)   # resumes a broken run; asks nothing when every page is there
    t = time.time(); g = trace(svtm_pages(misc), box)
    path = os.path.join(misc, GRID)
    np.savez_compressed(path + '.part.npz', pct=g, box=np.array(box, 'f8'), cell=np.array(CELL, 'f8'),
                        polygons=np.array(len(_read(os.path.join(misc, 'svtm', 'ids.json'))['ids'])))
    os.replace(path + '.part.npz', path)
    print(f'grid {g.shape[0]} x {g.shape[1]} cells traced in {time.time() - t:.0f} s; {int((g > 0).sum()):,} cells of native vegetation', flush=True)
    return path


def load_grid(geo):
    """(PCT grid, (south, west, north, east), cell) from the cache, traced first if it is not there."""
    import numpy as np
    p = grid_path(geo)
    if not os.path.exists(p): p = make_grid(geo)
    z = np.load(p)
    return z['pct'], tuple(float(v) for v in z['box']), float(z['cell'])


def cell_areas(box, rows, cell=CELL):
    """Each row's cell area in hectares (an ellipsoid's metres per degree at the row's latitude)."""
    out = []
    for r in range(rows):
        p = math.radians(box[2] - (r + 0.5) * cell)
        m_lat = 111132.954 - 559.822 * math.cos(2 * p) + 1.175 * math.cos(4 * p)
        m_lon = 111412.84 * math.cos(p) - 93.5 * math.cos(3 * p) + 0.118 * math.cos(5 * p)
        out.append(cell * m_lat * cell * m_lon / 1e4)
    return out


def areas(g, box, cell=CELL):
    """Hectares of each PCT id in the grid."""
    import numpy as np
    ha = np.zeros(int(g.max()) + 1)
    for r, a in enumerate(cell_areas(box, g.shape[0], cell)): ha += np.bincount(g[r], minlength=len(ha)) * a
    return {int(p): float(ha[p]) for p in np.nonzero(ha)[0]}


# ---- the pools: each community's trees, weighted

# BioNet's median cover score for a species (data standard 2.5, Table 21): 1 under 5% and uncommon, 2 under 5% and common,
# 3 5 to 20%, 4 over 20 to 50%, 5 over 50 to 75%, 6 over 75%. As a cover, the mean a tree of that score has in NSW's plots
# (McNellie et al. 2019, as tabulated for the six-class system 'Cover 1 to 6' and trees in DPIE 2019, Floristic data audit
# and preparation for data driven benchmarks, Table 12), not the class's middle: within a class, cover is skewed low.
COVER = {'1': 1.0, '2': 1.8, '3': 10.8, '4': 36.0, '5': 62.8, '6': 82.1}
TREE_GROUP = 'Tree (TG)'
# the Atlas's synonym types that do not name one species: the old name was split, or used for something else
SPLIT = {'PRO_PARTE_SYNONYM', 'MISAPPLIED', 'PRO_PARTE_MISAPPLIED'}
# BioNet files palms under 'Other (OG)' with palm lilies, the Gymea lily, the walking-stick palm and a climbing cane: the two
# native palms that stand as trees are taken as trees, the rest not
PALMS = {'Livistona australis', 'Archontophoenix cunninghamiana'}
FLOOR = 0.01           # a taxon carrying less than this share of its community's weight is dropped: not one tree in a hundred
LEAST_TREES = 0.5      # a community whose plots hold fewer tree species than this on average has no pool: its trees are strays


def is_tree(row):
    return row.get('primaryGrowthFormGroup') == TREE_GROUP or (row.get('scientificName') or '').strip() in PALMS


def parts(spelling):
    """The species one of BioNet's names stands for, each with its share of the name's weight, as BioNet spells them: a
    subspecies or variety folded into its species ('Ficus macrophylla subsp. macrophylla'), a named hybrid kept
    ('Eucalyptus x kirtoniana'), an intergrade or an unnamed hybrid of two species half to each ('Eucalyptus botryoides
    <--> saligna', 'Eucalyptus haemastoma x racemosa')."""
    s = re.sub(r'\s+', ' ', (spelling or '').strip()).rstrip('.')
    m = re.fullmatch(r'([A-Z][a-z]+) ([a-z\-]+) (?:<-->|x|×) ([a-z\-]+)(?: .*)?', s)
    if m: return [(f'{m[1]} {m[2]}', 0.5), (f'{m[1]} {m[3]}', 0.5)]
    m = re.fullmatch(r'([A-Z][a-z]+) (?:x|×) ([a-z\-]+)(?: .*)?', s)
    if m: return [(f'{m[1]} x {m[2]}', 1.0)]
    m = re.match(r'([A-Z][a-z]+) ([a-z][a-z\-]+)\b', s)
    if m and m[2] not in ('sp', 'spp', 'subsp', 'var'): return [(f'{m[1]} {m[2]}', 1.0)]
    return []


def weigh(rows):
    """One community's growth-form rows to its trees: {species as BioNet spells it: weight}, the weight its frequency in the
    community's plots times the mean cover of a tree of its median cover score, summed where several rows fold into one
    species; and the sum of its trees' frequencies, the tree species a plot holds on average."""
    w = collections.defaultdict(float); f = 0.0
    for r in rows:
        if not is_tree(r): continue
        fr = float(r.get('speciesFrequency') or 0); f += fr
        for sp, share in parts(r['scientificName']): w[sp] += share * fr * COVER.get(str(r.get('medianCoverScore')), COVER['1'])
    return dict(w), f


def cut(taxa, floor=FLOOR):
    """[(name, common, weight)] merged by name, largest first, each under `floor` of the whole dropped, the rest scaled to
    sum to 1; and the share of the weight dropped."""
    m = collections.OrderedDict()
    for n, c, w in taxa:
        if n in m: m[n] = (m[n][0] or c, m[n][1] + w)
        else: m[n] = (c, w)
    tot = sum(w for c, w in m.values())
    if tot <= 0: return [], 1.0
    keep = [(n, c, w) for n, (c, w) in m.items() if w >= floor * tot]
    kt = sum(w for n, c, w in keep)
    keep.sort(key=lambda t: (-t[2], t[0]))
    return [(n, c, round(w / kt, 4)) for n, c, w in keep], round(1 - kt / tot, 4)


def has_trees(trees_per_plot, taxa):
    return bool(taxa) and trees_per_plot >= LEAST_TREES


# ---- what the bake reads: sources, and the pools on the grid

def load_table(path=TABLE):
    return _read(path) if os.path.exists(path) else {'communities': []}


def pooled(table):
    """The communities that have a pool, in pool order (1, 2, …): the table's order, by PCT id."""
    return [c for c in table['communities'] if c.get('taxa')]


def sources(table, council):
    """TREE_SOURCES: the council's first, then one for each community with a pool, in pool order."""
    m = table.get('map', {})
    return list(council) + [dict(id=SVTM_ID, name=m.get('name', SVTM_NAME), asof=m.get('asof', SVTM_ASOF), licence=m.get('licence', LICENCE),
                                 kind='map', community=c['name']) for c in pooled(table)]


def pools(table, first):
    """The contract's pools, by number: [None, {src, taxa: [(name, common, weight, stratum)]}, …], the stratum ('canopy',
    'small' or 'mangrove') left off an entry that has none; `first` is the source index of pool 1."""
    return [None] + [dict(src=first + i, taxa=[(t['name'], t['common'], t['weight']) + ((t['stratum'],) if t.get('stratum') else ())
                                               for t in c['taxa']]) for i, c in enumerate(pooled(table))]


def window(box, cell, bounds, shape):
    """The rows and columns of a grid over `box` that cover `bounds`, snapped outward to whole cells and held to the grid:
    (r0, r1, c0, c1) and the window's own (south, west, north, east)."""
    rows, cols = shape; s, w, n, e = bounds; eps = 1e-9
    r0 = max(0, math.floor((box[2] - n) / cell + eps)); r1 = min(rows, math.ceil((box[2] - s) / cell - eps))
    c0 = max(0, math.floor((w - box[1]) / cell + eps)); c1 = min(cols, math.ceil((e - box[1]) / cell - eps))
    r1, c1 = max(r0, r1), max(c0, c1)
    rd = lambda v: round(v, 7)
    return (r0, r1, c0, c1), (rd(box[2] - r1 * cell), rd(box[1] + c0 * cell), rd(box[2] - r0 * cell), rd(box[1] + c1 * cell))


from cities.sydney_trees import TREE_SOURCES as COUNCIL_SOURCES
TABLE_NOW = load_table()
TREE_SOURCES = sources(TABLE_NOW, COUNCIL_SOURCES)


def TREE_POOLS(geo, bounds):
    """The tree contract's hook for estimated species (docs/NATURAL_WORLD_PLAN.md, "Pools for estimated species"):
    { south, west, north, east, grid, pools } over `bounds` (south, west, north, east), snapped outward to the grid's
    cells (1/10,000 of a degree) and held to the map. `grid` is a 2-D uint16 numpy array of pool numbers, rows from north
    to south and columns from west to east, 0 where the map shows no native vegetation or a community with no trees;
    `pools[k]` is pool k's { src, taxa }, `src` an index into TREE_SOURCES and `taxa` a list of (accepted botanical name,
    common name, weight, stratum), the weights summing to 1 and the stratum 'canopy', 'small' or 'mangrove' (the table's
    word for that taxon in that community: see "each pooled tree's stratum" below); `pools[0]` is None. Read from the
    cache (the traced grid) and the table in the repository; the grid is traced first if it is not cached."""
    import numpy as np
    t = time.time()
    g, box, cell = load_grid(geo)
    comm = pooled(TABLE_NOW)
    lut = np.zeros(max([int(g.max())] + [c['pct'] for c in comm]) + 1, 'u2')
    for i, c in enumerate(comm, 1): lut[c['pct']] = i
    (r0, r1, c0, c1), (s, w, n, e) = window(box, cell, bounds, g.shape)
    grid = lut[g[r0:r1, c0:c1]]
    out = dict(south=s, west=w, north=n, east=e, grid=grid, pools=pools(TABLE_NOW, len(COUNCIL_SOURCES)))
    print(f'pools from the vegetation map: {len(comm)} communities, grid {grid.shape[0]} x {grid.shape[1]}, '
          f'{int((grid > 0).sum()):,} cells with a pool, in {time.time() - t:.1f} s', flush=True)
    return out


# ---- making the table: names, pools, the tally (python sydney_bush.py build .geo/sydney)

def bionet_names(records):
    """From BioNet's species records: ({species as parts() spells it: its common name in BioNet}, {the same: BioNet's
    current name for it}). A species' own record is preferred to a subspecies' ('Ficus macrophylla' to 'Ficus macrophylla
    subsp. macrophylla'); the current name's common name to the record's own."""
    vern, cur = {}, {}
    for r in sorted(records, key=lambda r: (r.get('taxonRank') != 'Species', r['scientificName'])):
        p = parts(r['scientificName'])
        if len(p) != 1: continue
        s = p[0][0]; v = (r.get('currentVernacularName') or r.get('vernacularName') or '').strip()
        if v: vern.setdefault(s, v)
        if r.get('currentScientificName'): cur.setdefault(s, r['currentScientificName'].strip())
    return vern, cur


def name_all(spellings, vern, current, geo):
    """Each species as BioNet spells it (folded by parts()) to (accepted name, common name, rank, how, new row or None).
    A spelling names.csv holds keeps its row. Otherwise the Atlas's name matching is asked (cached in <geo>/names/ala.json,
    a second apart), as match_names.py asks it for the councils' spellings; where it matches no species, or gives only a
    pro parte synonym (a name split between species, so naming none of them), BioNet's own current name is taken. The
    common name is the one names.csv gives the accepted name already (the councils' or the Atlas's), else BioNet's for
    any spelling of it (its own spelling first), else the Atlas's."""
    sys.path.insert(0, os.path.join(HERE, '..', 'trees'))
    import match_names as mn
    from cities.tree_inventory import NAMES_CSV, binomial, clean, display, key
    with open(NAMES_CSV, encoding='utf-8') as f: rows = list(csv.DictReader(f))
    by_key = {key(r['spelling']): r for r in rows}
    had = collections.defaultdict(collections.Counter)
    for r in rows:
        if r['name'] and r['common']: had[r['name']][r['common']] += 1
    table_common = {n: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for n, c in had.items()}
    atlas = mn.Atlas(os.path.join(geo, 'names', 'ala.json'))
    todo = sorted({binomial(s) for s in spellings if key(s) not in by_key} - {None})
    atlas.prefetch('searchByClassification', 'scientificName', todo)
    out, fresh = {}, {}
    for s in sorted(spellings):
        r = by_key.get(key(s))
        if r:
            out[s] = (r['name'], r['common'], r['rank'], r['how'], None); continue
        q = binomial(s); d = atlas.sci(q) if q else None; j = mn.judge(q, d, atlas) if q else None
        if j and j[0] == 'species' and d.get('synonymType') not in SPLIT:
            n, how = display(j[1]), j[2]
            q2 = n.replace('×', 'x'); d2 = atlas.sci(q2); jj = mn.judge(q2, d2, atlas)
            av = clean(d2.get('vernacularName') or '') if jj and jj[0] == 'species' else ''
        elif j and j[0] == 'species':
            n, how, av = display(binomial(current.get(s, '')) or s), f'bionet: its current name (the Atlas has it only as a pro parte synonym of {d["scientificName"]})', ''
        else:
            n, how, av = display(binomial(current.get(s, '')) or s), 'bionet: its current name (the Atlas matched no species)', ''
        if re.search(r"'[A-Z]", av) or av.startswith('The '): av = ''
        fresh[s] = (n, how, av)
    # one common name for each accepted name, whichever of its spellings brought it
    spell = collections.defaultdict(list)
    for s, (n, how, av) in fresh.items(): spell[n].append(s)
    for n, ss in spell.items():
        ss.sort(key=lambda s: (s != n, s))
        c, cs = table_common.get(n, ''), 'names.csv'
        if not c: c, cs = next(((vern[s], 'BioNet') for s in ss if vern.get(s)), ('', ''))
        if not c: c, cs = next(((fresh[s][2], 'the Atlas') for s in ss if fresh[s][2]), ('', ''))
        for s in ss:
            how = fresh[s][1] + (f'; common name from {cs}' if c and cs != 'names.csv' else '')
            out[s] = (n, c, 'species', how, dict(spelling=s, name=n, common=c, rank='species', how=how, sources=BIONET_ID))
    atlas.save()
    print('names: asked the Atlas', atlas.n, 'times;', sum(1 for v in out.values() if v[4]), 'new rows of', len(out), flush=True)
    return out


def write_names(named):
    """names.csv with the bush's rows added and BioNet's id added to the sources of the rows it shares; nothing else
    changes."""
    from cities.tree_inventory import NAMES_CSV, NAMES_COLUMNS, key
    with open(NAMES_CSV, encoding='utf-8') as f: rows = {key(r['spelling']): r for r in csv.DictReader(f)}
    for s, (n, c, rk, how, new) in named.items():
        k = key(s)
        if k in rows:
            src = set(rows[k]['sources'].split()) | {BIONET_ID}; rows[k]['sources'] = ' '.join(sorted(src))
        elif new: rows[k] = new
    with open(NAMES_CSV + '.part', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, NAMES_COLUMNS, extrasaction='ignore', lineterminator='\n'); w.writeheader()
        for k in sorted(rows, key=lambda k: (rows[k]['spelling'].casefold(), rows[k]['spelling'])): w.writerow(rows[k])
    os.replace(NAMES_CSV + '.part', NAMES_CSV)


def trait_rows():
    from cities.tree_inventory import trait_key
    t = _read(os.path.join(ROOT, 'shared', 'nature', 'trees.json'))
    keys = {r['key']: r['rank'] for r in t['rows'] if r.get('key')}
    def row(name):
        k = trait_key(name)
        if k in keys: return 'species', k
        g = trait_key(name.replace('×', ' ').split()[0])
        return ('genus', g) if g in keys else ('none', '')
    return row


def build(geo):
    """The table (tools/bake/trees/sydney-bush.json), names.csv's new rows and the tally (docs/natural-world/
    sydney-bush-taxa.csv), from the cache; prints what the hand-over reports."""
    from cities.tree_inventory import with_common
    misc = os.path.join(geo, 'misc')
    meta = _read(os.path.join(misc, 'svtm', 'communities.json'))
    comm = {c['PCTID']: c for c in meta['communities'] if c['PCTID'] > 0}
    defs = {d['PCTID']: d for d in _read(os.path.join(misc, 'bionet', 'definitions.json'))['rows']}
    gfj = _read(os.path.join(misc, 'bionet', 'growthform.json')); gf = collections.defaultdict(list)
    for r in gfj['rows']: gf[r['PCTID']].append(r)
    spj = _read(os.path.join(misc, 'bionet', 'species.json'))
    rights = _read(os.path.join(misc, 'bionet', 'rights.json'))
    vern, current = bionet_names(spj['rows'])
    g, box, cell = load_grid(geo); ha = areas(g, box, cell)
    weighed = {p: weigh(gf.get(p, [])) for p in comm}
    named = name_all({s for w, f in weighed.values() for s in w}, vern, current, geo)
    write_names(named)
    nm = {s: (v[0], v[1], v[2]) for s, v in named.items()}
    sp = sorted(nm); common = dict(zip(sp, [c for n, c, rk in with_common([nm[s] for s in sp], 'sydney')]))
    out = []
    for p in sorted(comm):
        c = comm[p]; d = defs.get(p, {}); w, f = weighed[p]
        rows = [(nm[s][0], common[s], x) for s, x in sorted(w.items(), key=lambda t: -t[1])]
        taxa, dropped = cut(rows)
        src = collections.defaultdict(list)
        for r in gf.get(p, []):
            if is_tree(r):
                for s, share in parts(r['scientificName']): src[nm[s][0]].append([r['scientificName'], float(r['speciesFrequency']), r['medianCoverScore']] + ([share] if share != 1 else []))
        e = dict(pct=p, name=c['PCTName'], cls=c['vegClass'], formation=c['vegForm'], status=d.get('status', ''), plots=d.get('totalNumberOfReplicates'),
                 ha=round(ha.get(p, 0.0), 1), trees_per_plot=round(f, 2))
        if not gf.get(p): e['none'] = 'BioNet gives it no species (a decommissioned type)' if d.get('status') == 'Decommissioned' else 'BioNet gives it no species'
        elif not w: e['none'] = 'no tree in its plots'
        elif not has_trees(f, taxa): e['none'] = f'fewer than {LEAST_TREES} tree species a plot ({f:.2f}): its trees are strays'
        else:
            e['dropped'] = dropped
            e['taxa'] = [dict(name=n, common=cm, weight=x, bionet=src[n]) for n, cm, x in taxa]
        out.append(e)
    table = dict(about='Sydney\'s bush: each plant community type in the map with its trees, weighted by frequency times mean cover, '
                       'for the tree contract\'s pools. Made by tools/bake/cities/sydney_bush.py build; see docs/natural-world/handoff-sydney-bush.md.',
                 map=dict(id=SVTM_ID, name=SVTM_NAME, release=SVTM_RELEASE, asof=SVTM_ASOF, licence=LICENCE, fetched=meta['fetched'],
                          polygons=len(_read(os.path.join(misc, 'svtm', 'ids.json'))['ids']), cell=CELL, simplified=SIMPLIFY),
                 bionet=dict(id=BIONET_ID, licence=LICENCE, fetched=gfj['fetched'],
                             modified=rights['records'].get('VegetationClassification_PCTGrowthForm', {}).get('dcterms_modified', '')),
                 cover=COVER, floor=FLOOR, least_trees=LEAST_TREES, palms=sorted(PALMS), communities=out)
    rows, info = add_strata(table, geo)
    write_table(table); write_strata(rows)
    tally(table)
    return table


def tally(table, path=TALLY):
    """docs/natural-world/sydney-bush-taxa.csv: each taxon in the pools, the hectares of bush it is weighted over (each
    community's area times the taxon's weight there, summed), the communities it is drawn in, and its trait row."""
    row = trait_rows(); ha = collections.Counter(); n = collections.Counter(); cm = {}
    for c in pooled(table):
        for t in c['taxa']: ha[t['name']] += c['ha'] * t['weight']; n[t['name']] += 1; cm.setdefault(t['name'], t['common'])
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['name', 'common', 'ha', 'communities', 'trait', 'key'])
        for name in sorted(ha, key=lambda k: (-ha[k], k)):
            r, k = row(name); w.writerow([name, cm[name], f'{ha[name]:.1f}', n[name], r, k])


# ---- each pooled tree's stratum (python sydney_bush.py strata .geo/sydney)
#
# The tree contract lets a pool's entry carry a fourth word, its stratum: 'small' (drawn 3 to 10 m), 'mangrove' (2 to 10 m)
# or 'canopy' (the bake's height for the land use), so that an understorey species does not stand in the canopy. BioNet
# gives the map's communities no strata, so the word comes from what the sources say of the taxon, in this order:
#
#   decided    by hand, from the sources, for the doubtful taxa: tools/bake/trees/sydney-bush-strata-decided.csv, a row for
#              every pool (where blank), for one community (its PCT id) or for a formation as the map names it; and, with
#              the name '*', for every taxon of one community, where its description says its trees are mallees or low
#   mangrove   by name
#   habit      small where AusTraits records the taxon mostly as a mallee or a shrub, or its recorded heights average under
#              SMALL_HEIGHT: a mallee heath's eucalypts are its upper stratum and stand 2 to 6 m
#   strata     the types before 2022, whose stratum records list each stratum's species: small where a taxon is listed in a
#              mid stratum more often than in an upper or emergent one, canopy otherwise
#   described  for a taxon those lists never name, the descriptions of the communities it is pooled in: small where they
#              put it in a mid stratum more often than in a canopy, canopy where they put it in a canopy
#   shrub      small where BioNet gives the species Shrub as a secondary growth form
#   tree       canopy where AusTraits records it mostly as a tree, or it is a eucalypt
#
# and no word, keeping the bake's height, where none of these speaks. tools/bake/trees/sydney-bush-strata.csv is the table,
# a taxon a row, with the word, which step gave it and the tally behind it; the word is also written into each pool's
# entries in sydney-bush.json, which TREE_POOLS reads.

AUSTRAITS_RECORD = 'https://zenodo.org/api/records/24543275'     # AusTraits 8.0.0, CC BY 4.0, as tools/nature/trees/fetch.py reads it
AUSTRAITS_FILE = 'austraits-8.0.0-observed-means.csv.gz'
STRATA_CSV = os.path.join(HERE, '..', 'trees', 'sydney-bush-strata.csv')
DECIDED_CSV = os.path.join(HERE, '..', 'trees', 'sydney-bush-strata-decided.csv')
STRATA = ('canopy', 'small', 'mangrove')
MANGROVES = {'Avicennia marina', 'Aegiceras corniculatum', 'Bruguiera gymnorhiza', 'Rhizophora stylosa', 'Excoecaria agallocha'}
CANOPY_GENERA = {'Eucalyptus', 'Corymbia', 'Angophora'}
SMALL_HEIGHT = 6.0     # metres: AusTraits' mean of a taxon's recorded heights under which it is a small tree wherever it stands
# a stratum named in a description, nearest before a species in its sentence: the words the descriptions use
STRATUM_WORDS = re.compile(r'sub-?\s?canopy|mid-?\s?stratum|mid-?\s?storey|smaller trees|small trees?|understorey|shrub canopy|'
                           r'shrub (?:layer|stratum)|lower (?:shrub )?(?:layer|stratum)|ground (?:layer|cover|stratum)|tree canopy|'
                           r'canopy|upper stratum|tallest strat\w*|overstorey|emergents?', re.I)


def fetch_austraits(misc, get=None):
    """AusTraits' observed means (one file, about 20 MB, its checksum checked against the record), into misc/austraits/.
    Returns (requests, bytes)."""
    import hashlib
    d = os.path.join(misc, 'austraits'); path = os.path.join(d, AUSTRAITS_FILE)
    if os.path.exists(path): return 0, 0
    os.makedirs(d, exist_ok=True); get = get or Polite(); n0, b0 = get.n, get.bytes
    rec, nb = get('GET', AUSTRAITS_RECORD)
    f = next(f for f in rec['files'] if f['key'] == AUSTRAITS_FILE)
    time.sleep(get.gap); r = get.s.get(f['links']['self'], timeout=600); r.raise_for_status()
    get.n += 1; get.bytes += len(r.content); get.last = time.time()
    if 'md5:' + hashlib.md5(r.content).hexdigest() != f['checksum']: raise IOError(f'{AUSTRAITS_FILE}: checksum differs from the record')
    with open(path + '.part', 'wb') as fo: fo.write(r.content)
    os.replace(path + '.part', path)
    _write(os.path.join(d, 'record.json'), dict(fetched=time.strftime('%Y-%m-%d'), doi=rec.get('doi'), version=rec['metadata'].get('version'),
                                                licence=(rec['metadata'].get('license') or {}).get('id'), file=AUSTRAITS_FILE, checksum=f['checksum']), indent=1)
    return get.n - n0, get.bytes - b0


def austraits_of(path, taxa):
    """{taxon: {'forms': {growth form: records}, 'height': (mean, greatest, records)}} for the names in `taxa`, from
    AusTraits' observed means (one row a taxon and trait)."""
    out = {}
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as f:
        for d in csv.DictReader(f):
            t = d['taxon_name']
            if t not in taxa: continue
            if d['trait_name'] == 'plant_growth_form':
                out.setdefault(t, {})['forms'] = {k: int(v) for k, v in re.findall(r'([a-z][a-z_ ]*?) \((\d+)\)', d['value_count'] or '')}
            elif d['trait_name'] == 'plant_height' and d['arithmetic_mean']:
                out.setdefault(t, {})['height'] = (round(float(d['arithmetic_mean']), 1), float(d['value_max'] or 'nan'), int(d['n_records'] or 0))
    return out


def layer_tally(rows, accepted):
    """{accepted name: {'emergent': n, 'upper': n, 'mid': n}}: in how many of BioNet's stratum records each taxon is listed in
    each stratum, once a record; `accepted(spelling)` gives the accepted names a spelling stands for."""
    out = collections.defaultdict(collections.Counter)
    for r in rows:
        for st in ('emergent', 'upper', 'mid'):
            seen = set()
            for s in (r.get(st + 'StratumSpeciesList') or '').split(';'):
                if s.strip(): seen |= accepted(s.strip())
            for n in seen: out[n][st] += 1
    return {n: dict(c) for n, c in out.items()}


def _sentences(text):
    t = re.sub(r'\b(subsp|var|sp|spp|ssp|e\.g|i\.e|cf|aff|f)\.', lambda m: m.group(1) + '․', text or '')
    return [s.replace('․', '.') for s in re.split(r'(?<=[.;])\s+(?=[A-Z])', t)]


def described(text, names):
    """Where a community's description puts a species, by the first sentence after the first (which gives the structure)
    that names it, in full or as 'E. piperita': 'mid', 'canopy', 'emergent' or 'ground' by the stratum named nearest before
    it in that sentence; 'named' if none is; None if no sentence names it."""
    ss = _sentences(text); ss = ss[1:] or ss
    pats = []
    for n in names:
        w = n.split()
        if len(w) >= 2 and w[1] != 'x': pats.append(r'\b(?:' + re.escape(w[0]) + r'|' + re.escape(w[0][0]) + r'\.)\s*' + re.escape(w[1]) + r'\b')
    if not pats: return None
    pat = re.compile('|'.join(pats))
    for s in ss:
        m = pat.search(s)
        if not m: continue
        before = list(STRATUM_WORDS.finditer(s[:m.start()]))
        if not before: return 'named'
        k = before[-1].group(0).lower()
        if k.startswith('ground'): return 'ground'
        if k.startswith('emergent'): return 'emergent'
        if re.match(r'sub-?\s?canopy|mid|small|understorey|shrub|lower', k): return 'mid'
        return 'canopy'
    return None


def stratum_by_rule(name, layers=None, said=(), austraits=None, secondary=()):
    """The word the rule gives a taxon, and the step that gave it: ('small', 'habit') and so on, or (None, 'none').
    `layers` is its layer_tally() entry, `said` what the descriptions of its communities say (described()'s words),
    `austraits` its austraits_of() entry, `secondary` BioNet's secondary growth forms for it."""
    if name in MANGROVES: return 'mangrove', 'mangrove'
    a = austraits or {}; forms = a.get('forms') or {}; h = a.get('height')
    if forms.get('mallee', 0) + forms.get('shrub', 0) > forms.get('tree', 0) or (h and h[0] < SMALL_HEIGHT): return 'small', 'habit'
    l = layers or {}; up = l.get('upper', 0) + l.get('emergent', 0); mid = l.get('mid', 0)
    if up or mid: return ('small' if mid > up else 'canopy'), 'strata'
    said = collections.Counter(said); can = said['canopy'] + said['emergent']
    if said['mid'] > can: return 'small', 'described'
    if can: return 'canopy', 'described'
    if any('Shrub' in (s or '') for s in secondary): return 'small', 'shrub'
    if forms and forms.get('tree', 0) * 2 > sum(forms.values()) or name.split()[0] in CANOPY_GENERA: return 'canopy', 'tree'
    return None, 'none'


def load_decided(path=DECIDED_CSV):
    """The hand-kept decisions: {(name, where): (stratum, why)}, where '' for every pool, a PCT id, or a formation."""
    out = {}
    if not os.path.exists(path): return out
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if not r['name'].strip(): continue
            s = r['stratum'].strip() or None
            if s is not None and s not in STRATA: raise ValueError(f'{path}: {r["name"]} {r["where"]}: no stratum {s!r}')
            out[(r['name'].strip(), r['where'].strip())] = (s, r['why'].strip())
    return out


def decided_for(decided, name, pct, formation):
    """A decision for this taxon in this community, the narrowest that applies: for it in this community (its PCT id), for
    every taxon of this community (name '*'), for it in this formation, for it in every pool. ((stratum, why), (name,
    where)) or None."""
    for k in ((name, str(pct)), ('*', str(pct)), (name, formation), (name, '')):
        if k[1] is not None and k in decided: return decided[k], k
    return None


def add_strata(table, geo, decided=None):
    """Write each pool entry's stratum into `table` (the pools table, changed in place) and return the table of taxa
    (STRATA_CSV's rows), from the cache: BioNet's stratum records and descriptions (fetch_strata), its species records
    (fetch_bionet) and AusTraits (fetch_austraits)."""
    from cities.tree_inventory import NAMES_CSV, key
    misc = os.path.join(geo, 'misc'); bio = os.path.join(misc, 'bionet')
    for p in ('strata.json', 'descriptions.json'):
        if not os.path.exists(os.path.join(bio, p)): raise SystemExit(f'{bio}/{p} is missing: run  sydney_bush.py fetch-strata {geo}')
    aus_path = os.path.join(misc, 'austraits', AUSTRAITS_FILE)
    if not os.path.exists(aus_path): raise SystemExit(f'{aus_path} is missing: run  sydney_bush.py fetch-strata {geo}')
    decided = load_decided() if decided is None else decided
    with open(NAMES_CSV, encoding='utf-8') as f: names = {key(r['spelling']): r['name'] for r in csv.DictReader(f)}
    comm = pooled(table); taxa = {t['name'] for c in comm for t in c['taxa']}
    def accepted(spelling):
        return {n for s, _ in parts(spelling) for n in [names.get(key(s)) or (s if s in taxa else None)] if n}
    layers = layer_tally(_read(os.path.join(bio, 'strata.json'))['rows'], accepted)
    desc = {r['PCTID']: r.get('vegetationDescription') or '' for r in _read(os.path.join(bio, 'descriptions.json'))['rows']}
    aus = austraits_of(aus_path, taxa)
    secondary = collections.defaultdict(set)
    for r in _read(os.path.join(bio, 'species.json'))['rows']:
        for n in accepted(r['scientificName']): secondary[n].add(r.get('secondaryGrowthForms') or '')
    said = collections.defaultdict(list); where_said = {}
    for c in comm:
        for t in c['taxa']:
            w = described(desc.get(c['pct'], ''), {t['name']} | {' '.join(b[0].split()[:2]) for b in t.get('bionet', [])})
            where_said[(c['pct'], t['name'])] = w
            if w: said[t['name']].append(w)
    rule = {n: stratum_by_rule(n, layers.get(n), said[n], aus.get(n), secondary[n]) for n in taxa}
    used = set(); entries = collections.defaultdict(collections.Counter); ha = collections.Counter(); cm = {}
    where_word = collections.defaultdict(dict)
    for c in comm:
        for t in c['taxa']:
            n = t['name']; d = decided_for(decided, n, c['pct'], c.get('formation'))
            if d: used.add(d[1])
            s = d[0][0] if d else rule[n][0]
            kept = {k: v for k, v in t.items() if k != 'stratum'}; t.clear()
            for k, v in kept.items():
                t[k] = v
                if k == 'weight' and s: t['stratum'] = s
            entries[n][s or 'none'] += 1; ha[n] += c['ha'] * t['weight']; cm.setdefault(n, t['common']); where_word[n][c['pct']] = s or 'none'
    unused = sorted(k for k in decided if k not in used)
    rows = []
    for n in sorted(taxa, key=lambda k: (-ha[k], k)):
        l = layers.get(n, {}); a = aus.get(n, {}); h = a.get('height'); s, by = rule[n]
        d = decided.get((n, '')); s0 = d[0] if d else s
        other = collections.defaultdict(list)
        for p, w in sorted(where_word[n].items()):
            if w != (s0 or 'none'): other[w].append(str(p))
        why = ' | '.join(f'{w or "everywhere"}: {ds or "no word"}, {y}' for (m, w), (ds, y) in sorted(decided.items(), key=lambda kv: (kv[0][1] != '', kv[0][1])) if m == n)
        rows.append(dict(name=n, common=cm[n], stratum=s0 or '', by='decided' if d else by, rule=s or '', entries='; '.join(f'{k} {v}' for k, v in sorted(entries[n].items())),
                         elsewhere='; '.join(f'{w} in {", ".join(ps)}' for w, ps in sorted(other.items())), ha=f'{ha[n]:.1f}', upper=l.get('upper', 0), emergent=l.get('emergent', 0), mid=l.get('mid', 0),
                         described='; '.join(f'{k} {v}' for k, v in sorted(collections.Counter(said[n]).items())),
                         austraits_forms='; '.join(f'{k} {v}' for k, v in sorted((a.get('forms') or {}).items())),
                         austraits_height=f'{h[0]:g}' if h else '', austraits_greatest=f'{h[1]:g}' if h and h[1] == h[1] else '', austraits_records=h[2] if h else '',
                         bionet_secondary='; '.join(sorted(x for x in secondary[n] if x)), why=why))
    return rows, dict(layers=layers, said=where_said, rule=rule, unused=unused)


STRATA_COLUMNS = ['name', 'common', 'stratum', 'by', 'rule', 'entries', 'elsewhere', 'ha', 'upper', 'emergent', 'mid', 'described', 'austraits_forms',
                  'austraits_height', 'austraits_greatest', 'austraits_records', 'bionet_secondary', 'why']


def write_strata(rows, path=STRATA_CSV):
    with open(path + '.part', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, STRATA_COLUMNS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    os.replace(path + '.part', path)


def report_strata(table, rows, info):
    """What the strata step prints: entries and hectares by word, by step, and the decisions that matched nothing."""
    by = collections.Counter(); ha = collections.Counter(); steps = collections.Counter()
    for c in pooled(table):
        for t in c['taxa']: by[t.get('stratum', 'none')] += 1; ha[t.get('stratum', 'none')] += c['ha'] * t['weight']
    for r in rows: steps[(r['by'], r['stratum'] or 'none')] += 1
    print('pool entries by stratum:', dict(by), '| hectares:', {k: round(v) for k, v in ha.items()})
    print('taxa by step and word:', dict(sorted(steps.items())))
    if info['unused']: print('decisions that matched no pool entry:', info['unused'])


def write_table(table, path=TABLE):
    with open(path + '.part', 'w', encoding='utf-8') as fo: json.dump(table, fo, indent=1, ensure_ascii=False); fo.write('\n')
    os.replace(path + '.part', path)


if __name__ == '__main__':
    what, geo = sys.argv[1], sys.argv[2]
    misc = os.path.join(geo, 'misc')
    if what == 'fetch':
        get = Polite()
        print('svtm', fetch_svtm(misc, get=get))
        print('bionet', fetch_bionet(misc, get=get))
        print('bionet strata and descriptions', fetch_strata(misc, get=get))
        print('austraits', fetch_austraits(misc, get=get))
    elif what == 'bionet':
        print('bionet', fetch_bionet(misc))
    elif what == 'fetch-strata':
        get = Polite()
        print('bionet strata and descriptions', fetch_strata(misc, get=get))
        print('austraits', fetch_austraits(misc, get=get))
    elif what == 'grid':
        make_grid(geo)
    elif what == 'build':
        build(geo)
    elif what == 'strata':
        table = load_table(); rows, info = add_strata(table, geo)
        write_table(table); write_strata(rows)
        report_strata(table, rows, info)
    elif what == 'pools':
        t = time.time(); p = TREE_POOLS(geo, city_bounds())
        print({k: p[k] for k in ('south', 'west', 'north', 'east')}, p['grid'].shape, p['grid'].dtype, f'{p["grid"].nbytes:,} bytes',
              len(p['pools']) - 1, 'pools', f'{time.time() - t:.1f} s')
