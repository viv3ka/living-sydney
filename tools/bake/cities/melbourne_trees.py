"""Melbourne's council trees: ten councils' open inventories as one table for the bake (the tree contract in
docs/NATURAL_WORLD_PLAN.md).

cities/melbourne.py names `TREE_SOURCES` and `TREES` from here, and adds `FILES` to its `MISC`, so that tools/bake/inputs.py
downloads each file into .geo/melbourne/misc. Each council has a reader: a pure function from one row in its file's own shape
to a `Tree` (tree_inventory.py) or the reason the row is dropped (removed, dead, a stump, a vacant site, a proposed or test
record). `TREES(geo, bounds)` reads them all from the cache, keeps what lies inside the map, names each tree through
tools/bake/trees/names.csv, drops one of any pair that two files both list, and gives every tree a height: the council's
measurement; the middle of its class; the nearest of Vicmap's measured tree points within a few metres (fetched once, only
around the trees that need one, into .geo/melbourne/misc/vicmap-trees/), unless the tree's own trunk and genus contradict
it (plausible()); a fit of height on trunk diameter, genus by genus,
from the councils that measured both; the USFS Urban Tree Database's equation from trunk diameter; the median of its genus
among measured trees. All of that is done over the whole map, so that a tree's height does not depend on the box baked; only
then are the trees cut to `bounds`. Only the councils' open files are read: none of the unlicensed copies. After the
councils' trees, `TREES` returns every tree Vicmap found from the air inside `bounds` (cities/vicmap_trees.py, the source
the contract calls `kind: "aerial"`), and `TREE_COVER` says where that survey reaches; both read the whole layer, fetched
once for the map with `python tools/bake/cities/vicmap_trees.py fetch .geo/melbourne`.

While any council's file can be neither fetched nor found in the archive (data.gov.au serves eight of them, and was down on
30 December 2026), `TREES` takes all the councils' trees from the last whole bake instead: the table city_trees.py read back
from its tiles, kept in the archive. It is all ten councils' or none, since the City of Melbourne's heights come partly from
the trunks four of the others measured, and a tile does not keep a trunk.

  python tools/bake/cities/melbourne_trees.py .geo/melbourne   fetch what is missing and print what TREES() makes of it

No personal detail is carried: of each row only its place, its names and its measures are read.
"""
import collections, datetime, json, math, os, random, re, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cities.tree_inventory import (Tree, rows_csv, rows_dbf, num, middle, clean, key, load_names, with_common, genus,
                                   utd_equations, utd_height, dedupe, fit_heights, fitted, cut, NOT_A_NAME)
from cities import city_trees

UA = {'User-Agent': 'open-data-client/1.0'}

# Each council's open file, as MISC downloads it into .geo/melbourne/misc. The Opendatasoft exports ask only for the columns
# the readers use (Casey's and the City of Melbourne's files carry addresses, wards and work zones besides).
ODS = '/exports/csv?delimiter=%2C&select='
FILES = {
    'trees-com.csv': 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/trees-with-species-and-dimensions-urban-forest'
                     + ODS + 'com_id,scientific_name,common_name,genus,diameter_breast_height,year_planted,age_description,located_in,latitude,longitude',
    'trees-casey.csv': 'https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets/council_trees_pt_t1eam'
                       + ODS + 'assetnumber,geo_point_2d,description,treetype,shortdescription,treeage,treehealth,treeheight_m,diameterbreast_hcm,canopyewwidth_m,canopynswidth_m',
    'trees-brimbank-street-2019.zip': 'https://data.gov.au/data/dataset/f918f178-90f5-4c9d-b15a-9447301a381e/resource/0072de55-3e43-4d0e-9a5e-7a9449b828fc/download/brimbank-street-trees.zip',
    'trees-brimbank-open-space-2019.zip': 'https://data.gov.au/data/dataset/7a57b5a1-2ca3-4171-be91-0d371cefd250/resource/0df2776c-4432-4dcc-9cfd-1ea3efad2cfc/download/brimbank-open-space-trees.zip',
    'trees-hobsons-bay-2019.csv': 'https://data.gov.au/data/dataset/80051ffe-04d5-4602-b15b-60e0d0e3d153/resource/339238b6-3c2c-4649-aa49-501ee12a6c84/download/hbcc_street_and_park_trees.csv',
    'trees-manningham.csv': 'https://data.gov.au/data/dataset/1aef5123-24ff-4084-a0f1-a52ca71e9e99/resource/4797e8de-9750-4ed7-9d84-ea318302b881/download/manningham_street_trees.csv',
    'trees-port-phillip-2022.csv': 'https://data.gov.au/data/dataset/6b72d22b-d824-4281-bd08-ab62e3c38415/resource/dd8aa3f7-d5c2-459b-af5c-9b31a6848455/download/city-of-port-phillip-trees.csv',
    'trees-glen-eira-2021.json': 'https://data.gov.au/data/dataset/ed15e3ea-48dc-47d2-afa6-518e6f5276e1/resource/85c2d44c-8ccf-4a32-9881-872f1a511ef7/download/streetandparktrees.json',
    'trees-yarra-2019.csv': 'https://data.gov.au/data/dataset/f3c88ce7-504b-4ef7-907f-686037f7420c/resource/ade7df10-867a-42a7-adeb-99570c36ae83/download/yarra-street-and-park-trees.csv',
    'trees-wyndham-2018.csv': 'https://data.gov.au/data/dataset/0254dee0-5b26-484f-a5ae-5ca3cab46601/resource/e48ca190-fe8e-4018-84f8-a4eff69d26be/download/tree-inspect-2018.csv',
    'trees-geelong.csv': 'https://www.geelongdataexchange.com.au/api/explore/v2.1/catalog/datasets/plaprodplacestreepoints_prod'
                         + ODS + 'tree_id,geo_point_2d,genus,species,common,unittype,age,height,crown_width,dbh,plant_year,height_range',
    # USFS Urban Tree Database (RDS-2016-0005): heights from trunk diameter
    'usfs-utd-RDS-2016-0005.zip': 'https://www.fs.usda.gov/rds/archive/products/RDS-2016-0005/RDS-2016-0005.zip',
}


# ---- small parsers

def coord(s):
    try: v = float(str(s).strip())
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) and v != 0 else None


def latlon_pair(s):
    """'-37.79, 144.99' (Opendatasoft's geo_point_2d, Yarra's 'lat, lon') as (lat, lon)."""
    p = str(s or '').split(',')
    return (coord(p[0]), coord(p[1])) if len(p) == 2 else (None, None)


def year(s):
    m = re.search(r'(1[89]\d\d|20\d\d)', str(s or ''))
    return int(m.group(1)) if m else 0


def mga_lonlat(e, n, zone=55):
    """Map Grid of Australia easting and northing (GRS80, transverse Mercator) to longitude and latitude, by Krüger's series
    to the third order: well under a millimetre inside a zone. The datum is the file's (GDA94 or GDA2020)."""
    a, f = 6378137.0, 1 / 298.257222101
    nn = f / (2 - f); A = a / (1 + nn) * (1 + nn ** 2 / 4 + nn ** 4 / 64)
    beta = [nn / 2 - 2 * nn ** 2 / 3 + 37 * nn ** 3 / 96, nn ** 2 / 48 + nn ** 3 / 15, 17 * nn ** 3 / 480]
    delta = [2 * nn - 2 * nn ** 2 / 3 - 2 * nn ** 3, 7 * nn ** 2 / 3 - 8 * nn ** 3 / 5, 56 * nn ** 3 / 15]
    xi = (n - 10000000) / (0.9996 * A); eta = (e - 500000) / (0.9996 * A)
    xp = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(beta, 1))
    ep = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(beta, 1))
    chi = math.asin(math.sin(xp) / math.cosh(ep))
    lat = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    return zone * 6 - 183 + math.degrees(math.atan2(math.sinh(ep), math.cos(xp))), math.degrees(lat)


def both(g, s, none=('not specified', 'unknown', 'not applicable', '')):
    """A name from a genus column and a species column: 'Genus species', the genus alone, or the genus column's own word."""
    g, s = clean(g), clean(s)
    if g.casefold() in none: return g or 'Unknown'
    if s.casefold() in none or re.sub(r'\W', '', s).casefold() == re.sub(r'\W', '', g).casefold(): return g     # 'NATIVE', 'NATIVE'
    return s if s.casefold().startswith(g.casefold() + ' ') else f'{g} {s}'                                    # 'Malus', 'Malus ioensis'


# ---- one reader per council: a row in the file's own shape -> Tree, or the reason it is dropped

def com_row(r):
    """City of Melbourne (Opendatasoft export): no height; trunk diameter in cm; planting year 1900 is its placeholder."""
    lat, lon = coord(r.get('latitude')), coord(r.get('longitude'))
    if lat is None or lon is None: return 'no position'
    y = year(r.get('year_planted'))
    return Tree(lon, lat, clean(r.get('scientific_name')), clean(r.get('common_name')), dbh=num(r.get('diameter_breast_height')),
                planted=y if y > 1900 else 0)


def casey_row(r):
    """City of Casey (Opendatasoft export): one name column, botanical or common ('Eucalypt', 'Kanooka'); height in m, 0
    where not measured; canopy widths east-west and north-south, 0 where not measured."""
    d = clean(r.get('description'))
    if re.match(r'(dead|stump|vacant|removed)\b', d, re.I): return re.match(r'\w+', d).group(0).lower()
    if clean(r.get('shortdescription')).casefold() == 'testing': return 'test record'
    lat, lon = latlon_pair(r.get('geo_point_2d'))
    if lat is None or lon is None: return 'no position'
    h = num(r.get('treeheight_m'))
    cw = [v for v in (num(r.get('canopyewwidth_m')), num(r.get('canopynswidth_m'))) if v]
    return Tree(lon, lat, d, '', h, 'measured' if h else '', sum(cw) / len(cw) if cw else None, num(r.get('diameterbreast_hcm')))


BRIMBANK_M = {'>20': 22.5}           # height and canopy classes in metres
BRIMBANK_CM = {'<10': 5.0, '>90': 100.0}


def brimbank_row(r):
    """Brimbank (zipped shapefiles, street and open space; a DBF record): Status Existing or Removed; height, canopy and
    trunk classes ('06-10' m, '10-30' cm); 'Not Specified' for no value."""
    if clean(r.get('Status')).casefold() != 'existing': return clean(r.get('Status')).lower() or 'no status'
    lat, lon = coord(r.get('Lat')), coord(r.get('Long'))
    if lat is None or lon is None: return 'no position'
    h = middle(r.get('height'), BRIMBANK_M)
    return Tree(lon, lat, both(r.get('Genus'), r.get('Species')), '', h, 'class' if h else '',
                middle(r.get('canopy') or r.get('Canopy'), BRIMBANK_M), middle(r.get('dbh'), BRIMBANK_CM))


HB_MM = {'1200-1500': 1350.0}


def hobsons_bay_row(r):
    """Hobsons Bay (CSV of 2019): type Street, Park or Council Property Tree, or Vacant, Stump, Do Not Plant; MGA zone 55
    easting and northing; trunk class in mm; genus and species apart, 'Unknown' and 'sp.' where not known; no height."""
    t = clean(r.get('type'))
    if t.casefold() in ('vacant', 'stump', 'do not plant'): return {'vacant': 'vacant site', 'do not plant': 'do-not-plant site'}.get(t.casefold(), t.lower())
    if clean(r.get('Genus')).casefold() == 'dead': return 'dead'
    e, n = coord(r.get('easting')), coord(r.get('northing'))
    if e is None or n is None: return 'no position'
    lon, lat = mga_lonlat(e, n, 55)
    mm = middle(r.get('dbh_mm'), HB_MM)
    return Tree(lon, lat, both(r.get('Genus'), r.get('Species')), '', dbh=mm / 10 if mm else None)


MANN_M = {'0-2m': 1.0, '2-5m': 3.5, '5-10m': 7.5, '10-15m': 12.5, '15+m': 17.5}
MANN_MM = {'0 - 100mm': 50.0, '100 - 250mm': 175.0, '250 - 500mm': 375.0, '500 - 1000mm': 750.0, '1000mm+': 1250.0}


def manningham_row(r):
    """Manningham (CSV, street trees surveyed 2008 to 2018): 'Vacant Planting' and 'Stump' in the species column; height
    and trunk classes."""
    s = clean(r.get('species'))
    if s.casefold().startswith('vacant'): return 'vacant site'
    if s.casefold() == 'stump': return 'stump'
    lat, lon = coord(r.get('lat')), coord(r.get('lon'))
    if lat is None or lon is None: return 'no position'
    h = MANN_M.get(clean(r.get('height')))
    mm = MANN_MM.get(clean(r.get('dbh')))
    return Tree(lon, lat, s, '', h, 'class' if h else '', dbh=mm / 10 if mm else None)


def port_phillip_row(r):
    """Port Phillip (CSV of 2022): measured height (0 for none, '25+'), crown and trunk; planting dates are placeholders
    (1/01/1970) as often as not."""
    lat, lon = coord(r.get('lat')), coord(r.get('lon'))
    if lat is None or lon is None: return 'no position'
    s = clean(r.get('species'))
    if re.match(r'(vacant|stump|dead)\b', s, re.I): return s.split()[0].lower()
    h = num(r.get('height'))
    c = clean(r.get('common'))
    return Tree(lon, lat, s, '' if c.casefold() == 'x' else c, h, 'measured' if h else '', num(r.get('crown')), num(r.get('dbh')),
                year(r.get('planted')))


def glen_eira_row(f):
    """Glen Eira (GeoJSON of 2020-21; a feature): Botanical and Common_Name; Height, Spread and DBH measured, 0 for none."""
    p = f.get('properties') or {}; g = f.get('geometry') or {}
    c = g.get('coordinates') or [None, None]
    if g.get('type') != 'Point' or coord(c[0]) is None: return 'no position'
    s = clean(p.get('Botanical'))
    if re.match(r'(vacant|stump|dead)\b', s, re.I): return s.split()[0].lower()
    h = num(p.get('Height'))
    cn = clean(p.get('Common_Name'))
    return Tree(float(c[0]), float(c[1]), s, '' if cn.casefold() == 'not applicable' else cn, h, 'measured' if h else '',
                num(p.get('Spread')), num(p.get('DBH')))


def yarra_row(r):
    """Yarra (CSV of 2019): 'lat, lon' in one column; the species written with the genus abbreviated ('P. x acerifolia'),
    expanded here; 'Stump' as a genus; height and trunk measured."""
    g = clean(r.get('genus'))
    if g.casefold() in ('stump', 'vacant', 'dead'): return g.lower()
    lat, lon = latlon_pair(r.get('lat, lon'))
    if lat is None or lon is None: return 'no position'
    s = clean(r.get('species'))
    m = re.match(r'([A-Z])\.\s*(.*)', s)
    if m and g[:1].upper() == m.group(1): s = f'{g} {m.group(2)}'
    elif not s: s = g
    elif not s.lower().startswith(g.lower()): s = f'{g} {s}'
    h = num(r.get('height'))
    return Tree(lon, lat, s, clean(r.get('common')), h, 'measured' if h else '', num(r.get('crown')), num(r.get('dbh')))


WYN_M = {'<1 m': 0.5, '20 m +': 22.5}


def _when(s):
    """A Wyndham date, written any of its three ways ('2014-06-12 01:08:26', '15/09/2016 4:26:03 PM', '10-May-16'), as
    (year, month, day), or (0, 0, 0)."""
    s = clean(s)
    for f in ('%Y-%m-%d %H:%M:%S', '%d/%m/%Y %I:%M:%S %p', '%d-%b-%y', '%d/%m/%Y', '%Y-%m-%d'):
        try: d = datetime.datetime.strptime(s, f); return (d.year, d.month, d.day)
        except ValueError: pass
    return (0, 0, 0)


def wyndham_rows(misc):
    """Wyndham's file is a log of inspections, with no tree number: a tree inspected four times is four rows at one position
    under one name. Every row is yielded, those of an earlier inspection marked, so that a tree is judged by its latest
    (by inspection date, then by date updated): dead at its last inspection, it is dropped; alive, kept."""
    rows = list(rows_csv(os.path.join(misc, 'trees-wyndham-2018.csv'))); last = {}
    def tree(r): return (coord(r.get('TreeInspect_latitude')) or 0) // 1e-7, (coord(r.get('TreeInspect_longitude')) or 0) // 1e-7, key(r.get('TreeInspect_tree_botanical'))
    for i, r in enumerate(rows):
        w = (_when(r.get('TreeInspect_inspection_date')), _when(r.get('TreeInspect_DateUpdated')), i)
        k = tree(r)
        if k not in last or w > last[k]: last[k] = w
    for i, r in enumerate(rows):
        if last[tree(r)][2] != i: r = dict(r, _earlier=True)
        yield r


def wyndham_row(r):
    """Wyndham (CSV, 'Tree Inspection Data - 2018'): 'Removed', 'Stump' and 'Vacant' in the botanical column, health 'Dead';
    height in m, or a class ('5.1 - 10 m'); canopy width and trunk measured. A row of an earlier inspection of a tree
    inspected again (marked by wyndham_rows) is dropped."""
    if r.get('_earlier'): return 'an earlier inspection of the same tree'
    p = lambda k: r.get('TreeInspect_' + k)
    b = clean(p('tree_botanical'))
    if re.match(r'(removed|stump|vacant)', b, re.I): return {'vacant': 'vacant site'}.get(re.match(r'[a-z]+', b, re.I).group(0).lower(), re.match(r'[a-z]+', b, re.I).group(0).lower())
    hl = clean(p('Health')).casefold()
    if hl in ('dead', 'vacant', 'stump'): return {'vacant': 'vacant site'}.get(hl, hl)
    lat, lon = coord(p('latitude')), coord(p('longitude'))
    if lat is None or lon is None: return 'no position'
    h, how = num(p('Height')), 'measured'
    if h is None: h, how = middle(p('Height'), WYN_M), 'class'
    return Tree(lon, lat, b, clean(p('tree_common')), h, how if h else '', num(p('CanopyWidth')), num(p('Dbh')))


GEEL_M = {'< 5 metres': 2.5, '> 20 metres': 22.5}


def geelong_row(r):
    """Greater Geelong (Opendatasoft export): genus and species in capitals; unit type NOTREE, age 'Stump' or 'Tree Request'
    for no tree; height and crown in m, else a height range; trunk class in metres ('0.2 - 0.4')."""
    if clean(r.get('unittype')).upper() == 'NOTREE': return 'no tree (NOTREE)'
    a = clean(r.get('age')).casefold()
    if a == 'stump': return 'stump'
    if a == 'tree request': return 'proposed'
    lat, lon = latlon_pair(r.get('geo_point_2d'))
    if lat is None or lon is None: return 'no position'
    h, how = num(r.get('height')), 'measured'
    if h is None: h, how = middle(r.get('height_range'), GEEL_M), 'class'
    d = middle(r.get('dbh'), {})
    return Tree(lon, lat, both(r.get('genus'), r.get('species')), clean(r.get('common')), h, how if h else '', num(r.get('crown_width')),
                round(d * 100, 1) if d else None, year(r.get('plant_year')))


# ---- the councils, in the order of TREE_SOURCES

def _csv(name): return lambda misc: rows_csv(os.path.join(misc, name))


def _geojson(name): return lambda misc: json.load(open(os.path.join(misc, name), encoding='utf-8'))['features']


def _dbf(name): return lambda misc: rows_dbf(os.path.join(misc, name))


# (registry id, name, as of, licence, [(file, reader of rows, row function)])
COUNCILS = [
    ('com-trees', 'City of Melbourne', '2025', 'CC BY 4.0', [('trees-com.csv', _csv('trees-com.csv'), com_row)]),
    ('casey-council-trees', 'City of Casey', '2026', 'CC BY 3', [('trees-casey.csv', _csv('trees-casey.csv'), casey_row)]),
    ('brimbank-trees-2019', 'Brimbank City Council', '2019', 'CC BY 2.5 AU',
     [('trees-brimbank-street-2019.zip', _dbf('trees-brimbank-street-2019.zip'), brimbank_row),
      ('trees-brimbank-open-space-2019.zip', _dbf('trees-brimbank-open-space-2019.zip'), brimbank_row)]),
    ('hobsons-bay-trees-2019', 'Hobsons Bay City Council', '2019', 'CC BY 2.5 AU',
     [('trees-hobsons-bay-2019.csv', _csv('trees-hobsons-bay-2019.csv'), hobsons_bay_row)]),
    ('manningham-street-trees', 'Manningham City Council', '2008–2018', 'CC BY 3.0 AU',
     [('trees-manningham.csv', _csv('trees-manningham.csv'), manningham_row)]),
    ('port-phillip-trees-2022', 'City of Port Phillip', '2022', 'CC BY 2.5 AU',
     [('trees-port-phillip-2022.csv', _csv('trees-port-phillip-2022.csv'), port_phillip_row)]),
    ('glen-eira-trees-2021', 'Glen Eira City Council', '2020–21', 'CC BY 2.5 AU',
     [('trees-glen-eira-2021.json', _geojson('trees-glen-eira-2021.json'), glen_eira_row)]),
    ('yarra-trees-2019', 'City of Yarra', '2019', 'CC BY 4.0', [('trees-yarra-2019.csv', _csv('trees-yarra-2019.csv'), yarra_row)]),
    ('wyndham-trees-2018', 'Wyndham City Council', '2018', 'CC BY 2.5 AU', [('trees-wyndham-2018.csv', wyndham_rows, wyndham_row)]),
    ('geelong-trees', 'City of Greater Geelong', '2026', 'CC BY 3', [('trees-geelong.csv', _csv('trees-geelong.csv'), geelong_row)]),
]
# and after the councils, Vicmap's trees found from the air (cities/vicmap_trees.py), the contract's `kind: "aerial"`
from cities import vicmap_trees
TREE_SOURCES = [dict(id=i, name=n, asof=a, licence=l) for i, n, a, l, _ in COUNCILS] + [dict(vicmap_trees.SOURCE)]
AERIAL = len(COUNCILS)   # Vicmap's index in TREE_SOURCES


def read(misc, box=None):
    """Every council's standing trees inside `box` (south, west, north, east), with the file each came from, and a count of
    what was dropped and why, by source id."""
    trees, src, files = [], [], []
    drops = collections.defaultdict(collections.Counter); total = collections.Counter()
    for i, (sid, _, _, _, parts) in enumerate(COUNCILS):
        for fname, rows, fn in parts:
            for raw in rows(misc):
                total[sid] += 1
                t = fn(raw)
                if isinstance(t, str): drops[sid][t] += 1; continue
                if box and not (box[0] <= t.lat <= box[2] and box[1] <= t.lon <= box[3]): drops[sid]['outside the map'] += 1; continue
                trees.append(t); src.append(i); files.append(fname)
    return trees, src, files, drops, total


# ---- Vicmap Vegetation Tree Urban: measured heights near the trees that have none

VICMAP = 'https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Vegetation_Tree_Urban/FeatureServer/0/query'
CELL = (0.005, 0.004)          # degrees of longitude and latitude: about 440 by 445 m
NEAR = 3.0                     # metres: the farthest a Vicmap point may lie from a council's tree and lend it its height
TALLEST = 50.0                 # metres: no height or crown above this is believed (Vicmap's 99.99th percentile here is 45 m)
THICKEST = 300.0               # cm: no trunk wider than this is believed
LOWEST = 1.0                   # metres: Vicmap's lower points (1% under 0.3 m, some below the ground) lend no height
# the councils whose trees, measured for both height and trunk diameter, make the fit of one on the other. Casey's diameters
# do not follow its heights (its trees of 5 cm and of 250 cm both stand 2 to 4 m at the median; it has heaps at 100, 150,
# 200, 250 and 300 that look like millimetres), so they neither make the fit nor take a height from it or from the USFS's
# equations; Geelong's are classes, and few
FIT_FROM = ('port-phillip-trees-2022', 'glen-eira-trees-2021', 'yarra-trees-2019', 'wyndham-trees-2018')
NO_DBH = ('casey-council-trees',)
# Vicmap's point is doubted where the tree's own trunk contradicts it (the LiDAR often measured a taller crown above or beside
# it: a magnolia under a plane): its height is taken only between BAND times the fit for that trunk and genus, and for a tree
# with no trunk to go by, only up to the tallest 1% of its genus's trees in the fit. On the trees kept back from the fit these
# made the heights nearest the councils' own (fit_check). A doubted point lends neither height nor crown; the next way is tried
BAND = (0.5, 1.25)
# how a tree's height is known, for `hsrc`: 0 the source's own (a number, or the middle of its class), 1 another survey's
# measurement of that tree (Vicmap's point), 2 estimated (the fit, an equation or a median)
HSRC = {'measured': 0, 'class': 0, 'vicmap': 1}


def cells_for(points, margin=NEAR + 1):
    """The Vicmap cells within `margin` metres of each point, so that a tree near a cell's edge is matched across it."""
    out = set(); mx, my = margin / 88000, margin / 111000
    for lon, lat in points:
        for x in {math.floor((lon - mx) / CELL[0]), math.floor((lon + mx) / CELL[0])}:
            for y in {math.floor((lat - my) / CELL[1]), math.floor((lat + my) / CELL[1])}: out.add((x, y))
    return out


def fetch_vicmap(cache, cells, limit=4000):
    """Vicmap's tree points in each cell not yet cached, a page of 2,000 at a time, one request after another. Each cell is
    kept as [[lon, lat, height m, canopy radius m, year of the LiDAR], ...]. Refuses past `limit` requests."""
    import requests
    os.makedirs(cache, exist_ok=True)
    todo = sorted(c for c in cells if not os.path.exists(os.path.join(cache, f'{c[0]}_{c[1]}.json')))
    if len(todo) > limit: raise SystemExit(f'vicmap: {len(todo)} cells to fetch, more than the {limit} allowed; fetch them on purpose')
    if todo: print(f'vicmap: fetching {len(todo)} of {len(cells)} cells', flush=True)
    ses = requests.Session(); ses.headers.update(UA); asked = 0
    for k, (x, y) in enumerate(todo):
        env = json.dumps(dict(xmin=x * CELL[0], ymin=y * CELL[1], xmax=(x + 1) * CELL[0], ymax=(y + 1) * CELL[1], spatialReference=dict(wkid=4326)))
        pts, off = [], 0
        while True:
            for t in range(5):
                try:
                    r = ses.get(VICMAP, params=dict(where='1=1', geometry=env, geometryType='esriGeometryEnvelope', inSR=4326, spatialRel='esriSpatialRelIntersects',
                                                    outFields='height_m,canopy_radius_m,height_end_date', returnGeometry='true', outSR=4326, orderByFields='OBJECTID',
                                                    resultOffset=off, resultRecordCount=2000, f='json'), timeout=120)
                    asked += 1; r.raise_for_status(); d = r.json()
                    if 'error' in d: raise ValueError(d['error'])
                    break
                except Exception as e:
                    if t == 4: raise
                    print('vicmap retrying:', e, flush=True); time.sleep(10 * (t + 1))
            fs = d.get('features') or []
            for f in fs:
                a, g = f['attributes'], f.get('geometry') or {}
                if g.get('x') is None: continue
                yr = time.gmtime(a['height_end_date'] / 1000).tm_year if isinstance(a.get('height_end_date'), (int, float)) else year(a.get('height_end_date'))
                pts.append([round(g['x'], 7), round(g['y'], 7), a.get('height_m'), a.get('canopy_radius_m'), yr])
            off += len(fs)
            if not d.get('exceededTransferLimit') and len(fs) < 2000: break
        f = os.path.join(cache, f'{x}_{y}.json')
        json.dump(pts, open(f + '.part', 'w')); os.replace(f + '.part', f)
        if (k + 1) % 100 == 0: print(f'vicmap: {k + 1} of {len(todo)} cells, {asked} requests', flush=True)
        time.sleep(0.1)
    return asked


def vicmap_nearest(cache, points, near=NEAR):
    """For each (lon, lat), the nearest cached Vicmap point with a believable height (LOWEST to TALLEST) within `near` metres
    (at most 8) as (distance m, height m, canopy radius m, LiDAR year), or None."""
    by = collections.defaultdict(list); loaded = set()
    def load(c):
        if c in loaded: return
        loaded.add(c); f = os.path.join(cache, f'{c[0]}_{c[1]}.json')
        if not os.path.exists(f): return
        for p in json.load(open(f)):
            by[(round(p[0] / 0.0001), round(p[1] / 0.0001))].append(p)   # buckets of about 9 by 11 m
    out = []
    for lon, lat in points:
        for c in cells_for([(lon, lat)], margin=near + 1): load(c)
        kx, ky = round(lon / 0.0001), round(lat / 0.0001); best = None; mx = 111320 * math.cos(math.radians(lat))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for p in by.get((kx + dx, ky + dy), ()):
                    d = math.hypot((p[0] - lon) * mx, (p[1] - lat) * 110574)
                    if d <= near and p[2] and LOWEST <= p[2] <= TALLEST and (best is None or d < best[0]): best = (d, p[2], p[3], p[4])
        out.append(best)
    return out


def plausible(v, dbh, fit):
    """Whether Vicmap's height `v` (m) may stand for a tree whose trunk is `dbh` cm (None when not given or not believed) and
    whose genus has `fit` (fit_heights; None when it has none): within BAND of the fit for that trunk, or for a tree with no
    trunk, no taller than the tallest 1% of its genus's trees in the fit. With no fit for the genus, nothing contradicts it."""
    if fit is None: return True
    if dbh: p = fitted(fit, dbh); return BAND[0] * p <= v <= BAND[1] * p
    return v <= fit[5]


# ---- the table

def named(misc, box):
    """The standing trees inside `box` (south, west, north, east), each named through names.csv as (name, common, rank),
    with heights, crowns and trunks beyond any tree's unbelieved and one of any pair listed twice dropped: what build()
    measures, and what tools/bake/trees/common_names.py counts the councils' common names on."""
    trees, src, files, drops, total = read(misc, box)
    names = load_names(); missing = collections.Counter()
    nm = []
    for t in trees:
        k = key(t.spelling)
        if k not in names: missing[t.spelling] += 1
        nm.append(names.get(k, ('', '', '')))
    gen = [genus(n[0]) for n in nm]
    # a height or crown beyond any tree's is a slip of units (5,250 m, 2,000 m): not believed, so the next way is tried
    taller = collections.Counter()
    for i, t in enumerate(trees):
        if t.h and t.h > TALLEST: trees[i] = t = t._replace(h=None, hhow=''); taller[COUNCILS[src[i]][0]] += 1
        if t.crown and t.crown > TALLEST: trees[i] = t = t._replace(crown=None)
        if t.dbh and t.dbh > THICKEST: trees[i] = t._replace(dbh=None)
    # of a pair listed by two files, keep the measured, then the newer survey
    newer = {i: int(re.match(r'\d{4}', c[2]).group(0)) for i, c in enumerate(COUNCILS)}
    prio = [(2 if t.hhow == 'measured' else 1 if t.hhow else 0) * 10000 + newer[s] for t, s in zip(trees, src)]
    gone, across, within = dedupe(trees, files, gen, prio)
    for i, why in gone.items(): drops[COUNCILS[src[i]][0]][why] += 1
    keep = [i for i in range(len(trees)) if i not in gone]
    trees = [trees[i] for i in keep]; src = [src[i] for i in keep]; nm = [nm[i] for i in keep]; gen = [gen[i] for i in keep]
    return trees, src, drops, total, nm, gen, missing, taller, across, within


def build(geo=None, fetch=True, check=False):
    """The trees inside the map, named and measured, as the contract's arrays, and a report of how they were got. With
    `check`, the report also sets Vicmap's heights beside the councils' own measurements, where both exist."""
    import numpy as np
    from geo import CITY
    b = CITY['bounds']   # the whole map, also in a BAKE_BOX bake
    geo = geo or sys.argv[1]; misc = os.path.join(geo, 'misc')
    trees, src, drops, total, nm, gen, missing, taller, across, within = named(misc, (b['south'], b['west'], b['north'], b['east']))
    # a species' common name as the councils of this city, or of both, give it most often (common_names.py)
    nm = with_common(nm, CITY['id'])

    h = [t.h for t in trees]; how = [t.hhow for t in trees]; crown = [t.crown for t in trees]
    # a fit of height on trunk diameter, genus by genus, from the councils that measured both
    utd = utd_equations(os.path.join(misc, 'usfs-utd-RDS-2016-0005.zip'))
    from cities.tree_inventory import binomial
    def usfs(i):
        for cand in (nm[i][0], binomial(trees[i].spelling) or ''):
            eq = utd.get(cand.replace('×', 'x').lower())
            if eq: return utd_height(eq, trees[i].dbh), cand.replace('×', 'x')
        return None, None
    fit_i = [i for i in range(len(trees)) if how[i] == 'measured' and COUNCILS[src[i]][0] in FIT_FROM and trees[i].dbh and gen[i]]
    fits = fit_heights([(gen[i], trees[i].dbh, h[i]) for i in fit_i])
    # Vicmap's measured points, for the trees with no height of their own
    need = [i for i, v in enumerate(h) if v is None]
    cache = os.path.join(misc, 'vicmap-trees'); asked = refused = 0; dist = collections.Counter(); doubted = collections.Counter()
    if need:
        cells = cells_for([(trees[i].lon, trees[i].lat) for i in need])
        if fetch: asked = fetch_vicmap(cache, cells)
        for i, m in zip(need, vicmap_nearest(cache, [(trees[i].lon, trees[i].lat) for i in need], near=8)):
            dist[math.ceil(m[0]) if m else 'none'] += 1
            if not m or m[0] > NEAR: continue
            if trees[i].planted and m[3] and trees[i].planted > m[3]: refused += 1; continue   # planted after the LiDAR flew
            if not plausible(float(m[1]), trees[i].dbh if COUNCILS[src[i]][0] not in NO_DBH else None, fits.get(gen[i])):
                doubted[COUNCILS[src[i]][0]] += 1; continue
            h[i], how[i] = float(m[1]), 'vicmap'
            if crown[i] is None and m[2]: crown[i] = 2 * float(m[2])
    vm = dict(cells=len(cells_for([(trees[i].lon, trees[i].lat) for i in need])) if need else 0, requests=asked, refused=refused,
              doubted=dict(doubted),
              distance={str(k): v for k, v in sorted(dist.items(), key=lambda x: (isinstance(x[0], str), x[0]))})
    if check:
        # where a council measured a tree that lies in a fetched cell: Vicmap's height for the same tree, beside the council's
        meas = [i for i in range(len(trees)) if how[i] == 'measured']
        cached = {tuple(map(int, f[:-5].split('_'))) for f in os.listdir(cache) if f.endswith('.json')} if os.path.isdir(cache) else set()
        meas = [i for i in meas if (math.floor(trees[i].lon / CELL[0]), math.floor(trees[i].lat / CELL[1])) in cached]
        vh = {i: m[1] for i, m in zip(meas, vicmap_nearest(cache, [(trees[i].lon, trees[i].lat) for i in meas])) if m}
        pairs = [(h[i], vh[i], COUNCILS[src[i]][0]) for i in meas if i in vh]
        if pairs:
            diff = [b - a for a, b, _ in pairs]
            vm['check'] = dict(trees=len(meas), matched=len(pairs), median_difference=statistics.median(diff),
                               median_absolute=statistics.median(abs(d) for d in diff), within_2m=sum(abs(d) <= 2 for d in diff) / len(diff),
                               by=dict(collections.Counter(c for _, _, c in pairs)))
    if check: vm['fit'] = fit_check(fit_i, trees, h, gen, usfs, vh)
    # the fit before the USFS's equations: on trees kept back from it the fit is nearer (fit_check)
    for i, t in enumerate(trees):
        if h[i] is not None or not t.dbh or COUNCILS[src[i]][0] in NO_DBH or gen[i] not in fits: continue
        h[i], how[i] = fitted(fits[gen[i]], t.dbh), 'fit'
    if check:
        # the City of Melbourne's trees that took Vicmap's height and give a trunk: the fit beside Vicmap, on the trees it serves
        d = [h[i] - fitted(fits[gen[i]], t.dbh) for i, t in enumerate(trees) if how[i] == 'vicmap' and src[i] == 0 and t.dbh and gen[i] in fits]
        if d: vm['fit']['com_vicmap'] = dict(trees=len(d), median_difference=statistics.median(d), within_2m=sum(abs(x) <= 2 for x in d) / len(d))
    # the USFS equations, by the accepted name or the council's own binomial, for the genera with no fit
    utd_used = collections.Counter()
    for i, t in enumerate(trees):
        if h[i] is not None or not t.dbh or COUNCILS[src[i]][0] in NO_DBH: continue
        v, cand = usfs(i)
        if v is not None: h[i], how[i] = v, 'usfs'; utd_used[cand] += 1
    # the median of the genus among the trees the councils measured; then of them all
    by_genus = collections.defaultdict(list)
    for i, t in enumerate(trees):
        if how[i] == 'measured' and gen[i]: by_genus[gen[i]].append(h[i])
    med = {g: statistics.median(v) for g, v in by_genus.items() if len(v) >= 5}
    allmed = statistics.median([h[i] for i in range(len(trees)) if how[i] == 'measured'])
    # the rest have no genus with a fit or a median: a fit of all the trees together where a trunk is given, else the median
    # of all the measured trees
    every = fit_heights([('*', trees[i].dbh, h[i]) for i in fit_i]).get('*')
    for i, t in enumerate(trees):
        if h[i] is not None: continue
        if gen[i] in med: h[i], how[i] = med[gen[i]], 'genus median'
        elif every and t.dbh and COUNCILS[src[i]][0] not in NO_DBH: h[i], how[i] = fitted(every, t.dbh), 'fit of all'
        else: h[i], how[i] = allmed, 'median of all'
    out = dict(lon=np.array([t.lon for t in trees], 'f8'), lat=np.array([t.lat for t in trees], 'f8'), h=np.array(h, 'f4'),
               crown=np.array([c if c else np.nan for c in crown], 'f4'), name=np.array([n[0] for n in nm], object),
               common=np.array([n[1] for n in nm], object), basis=np.full(len(trees), 2, 'u1'), src=np.array(src, 'u1'),
               hsrc=np.array([HSRC.get(w, 2) for w in how], 'u1'))
    rep = dict(total=total, drops=drops, across=across, within=within, missing=missing, asked=asked, refused=refused,
               heights=collections.Counter(how), heights_by=collections.Counter((COUNCILS[s][0], w) for s, w in zip(src, how)),
               rank=collections.Counter(n[2] or 'none' for n in nm), rank_by=collections.Counter((COUNCILS[s][0], n[2] or 'none') for s, n in zip(src, nm)),
               utd=utd_used, taller=taller, kept=collections.Counter(COUNCILS[s][0] for s in src), spellings=collections.Counter(key(t.spelling) for t in trees),
               genus_medians=med, all_median=allmed, fits=sorted(fits), vicmap=vm)
    return out, rep


def fit_check(fit_i, trees, h, gen, usfs, vh, seed=20261205):
    """How well the fit holds on trees kept back from it: a fifth of the trees it is made from, drawn at random, predicted
    from a fit of the other four fifths, beside their genus's median among those four fifths, the USFS's equation where there
    is one, and Vicmap's point within 3 m where one was fetched: alone, and where plausible() lets it stand (else the fit;
    and, as for a tree with no trunk, else the genus's median)."""
    test = set(random.Random(seed).sample(range(len(fit_i)), len(fit_i) // 5))
    train = [i for j, i in enumerate(fit_i) if j not in test]
    f80 = fit_heights([(gen[i], trees[i].dbh, h[i]) for i in train])
    by = collections.defaultdict(list)
    for i in train: by[gen[i]].append(h[i])
    med = {g: statistics.median(v) for g, v in by.items() if len(v) >= 5}
    def score(e):
        return dict(trees=len(e), median_absolute=statistics.median(abs(x) for x in e), within_2m=sum(abs(x) <= 2 for x in e) / len(e),
                    median_difference=statistics.median(e)) if e else None
    e_fit, e_med, both_u, both_v, no_trunk = [], [], [[], []], [[], [], []], [[], [], []]
    for j, i in enumerate(fit_i):
        if j not in test or gen[i] not in f80: continue
        p = fitted(f80[gen[i]], trees[i].dbh) - h[i]; e_fit.append(p)
        if gen[i] in med: e_med.append(med[gen[i]] - h[i])
        u, _ = usfs(i)
        if u is not None: both_u[0].append(p); both_u[1].append(u - h[i])
        if i in vh:
            v = vh[i]; both_v[0].append(p); both_v[1].append(v - h[i])
            both_v[2].append((v if plausible(v, trees[i].dbh, f80[gen[i]]) else p + h[i]) - h[i])
            if gen[i] in med:
                no_trunk[0].append(v - h[i]); no_trunk[1].append((v if plausible(v, None, f80[gen[i]]) else med[gen[i]]) - h[i])
                no_trunk[2].append(med[gen[i]] - h[i])
    # the fit of all the trees together beside the median of all, on the same kept-back trees
    every = fit_heights([('*', trees[i].dbh, h[i]) for i in train]).get('*'); allmed = statistics.median(h[i] for i in train)
    e_all = [(fitted(every, trees[i].dbh) - h[i], allmed - h[i]) for j, i in enumerate(fit_i) if j in test] if every else []
    return dict(made_from=len(fit_i), genera=len(f80), kept_back=len(test), fit=score(e_fit), genus_median=score(e_med),
                fit_of_all=score([a for a, _ in e_all]), median_of_all=score([b for _, b in e_all]),
                where_usfs=dict(fit=score(both_u[0]), usfs=score(both_u[1])),
                where_vicmap=dict(fit=score(both_v[0]), vicmap=score(both_v[1]), vicmap_where_plausible=score(both_v[2])),
                where_vicmap_no_trunk=dict(vicmap=score(no_trunk[0]), vicmap_where_plausible=score(no_trunk[1]), genus_median=score(no_trunk[2])))


def stands_in(name):
    """Whether the bake can do without the file `name` of MISC: a council's, while the last bake's table is kept."""
    return name in FILES and city_trees.kept('melbourne') is not None


def council_trees(geo):
    """Every council's trees over the whole map and how their heights are known: read from the councils' files or, while any
    of those is missing, as the last whole bake had them."""
    gone = [f for f in FILES if not os.path.exists(os.path.join(geo, 'misc', f))]
    if gone and stands_in(gone[0]):
        t, said = city_trees.load('melbourne', [c[0] for c in COUNCILS])
        print(f'trees: WITHOUT {", ".join(gone)}; every council\'s trees are those of {said}', file=sys.stderr, flush=True)
        return t, collections.Counter(('the source\'s', 'another survey\'s', 'estimated')[k] for k in t['hsrc'].tolist())
    t, rep = build(geo)
    return t, rep['heights']


def TREES(geo, bounds):
    """The tree contract's hook (tools/bake/tree_hook.py): lon, lat, h (m), crown (m across, or NaN), name (accepted botanical
    name, or ''), common, basis (2, observed), src (an index into TREE_SOURCES, from 0) and hsrc (how the height is known: 0
    the source's own, 1 Vicmap's measurement of the tree, 2 estimated) for every council tree inside `bounds` (south, west,
    north, east), and after them every tree Vicmap found from the air there (vicmap_trees.trees: no name, its height its own).
    The councils' heights are got over the whole map first, so a box bakes the trees it holds as the whole city would. The
    bake drops one of Vicmap's within 3 m of a council's tree, and masks them; neither is done here."""
    import numpy as np
    t, heights = council_trees(geo)
    out = cut(t, bounds)
    print('trees from councils', len(out['lon']), 'of', len(t['lon']), 'in the map;', dict(heights), flush=True)
    air = vicmap_trees.trees(geo, bounds, AERIAL)
    print('trees from the air (Vicmap)', len(air['lon']), flush=True)
    return {k: np.concatenate([out[k], air[k]]) for k in out}


def TREE_COVER(geo, bounds):
    """Where Vicmap's survey reaches over `bounds`, for the bake to place none of its own trees there (vicmap_trees.cover)."""
    return vicmap_trees.cover(geo, bounds)


if __name__ == '__main__':
    t, rep = build(sys.argv[1])
    print(json.dumps({k: (dict(v) if isinstance(v, collections.Counter) else {a: dict(b) for a, b in v.items()} if k == 'drops' else v)
                      for k, v in rep.items() if k not in ('heights_by', 'rank_by', 'genus_medians', 'missing', 'utd', 'spellings')}, indent=1, default=str))
    print('trees', len(t['lon']), 'not in names.csv', sum(rep['missing'].values()), 'spellings', len(rep['missing']))
