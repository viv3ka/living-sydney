"""Bake settings for Greater Melbourne. See cities/__init__.py for what each name means.

OpenStreetMap and Overture as for Sydney; suburbs from Vicmap's localities; the ground from Vicmap's 10 m bare-earth model.
Inside the City of Melbourne the buildings are the council's own 2023 footprints, each tier at its own measured heights
(cities/melbourne_com.py), which hide Overture's outlines beneath them; elsewhere Overture's. No route lines yet: they wait
for Melbourne's transit shapes (docs/melbourne/handoff-bake.md).
"""
import json, math, os, re, sys, time

OSM = [('https://download.openstreetmap.fr/extracts/oceania/australia/victoria-latest.osm.pbf', None)]
OSM_CLIP = True
# The City of Melbourne's 2023 building footprints (CC BY 4.0): one row per tier of each structure, its bottom and top in metres AHD
COM_FOOTPRINTS = 'com_footprints_2023.geojson'
MISC = {COM_FOOTPRINTS: 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/2023-building-footprints/exports/geojson'
                        '?select=structure_id,footprint_type,roof_type,footprint_min_elevation,footprint_max_elevation,structure_min_elevation,structure_max_elevation,geo_shape'}
I3S = False
def MODELS():
    # bake.py calls this with its own arguments: sys.argv[1] is the city's bake cache
    from cities.melbourne_com import council_models
    from cities.melbourne_landmarks import landmarks
    from cities.melbourne_bridges import bridges
    return council_models(sys.argv[1]) + landmarks() + bridges()
# The boardwalks at South Wharf lie level with the quay, 2.5 to 2.7 m AHD all along in the City of Melbourne's 3D Point Cloud 2018 (CC BY 4.0). With no height
# in OpenStreetMap the bake took them for bridges and stood them 5 m over the water, so that the promenade climbed past Shed 4. The ground as drawn puts the quay
# at 1.4 to 1.9 m, so they lie just clear of it, never lower than QUAY_LEVEL, and will rise with a better ground.
QUAY_WALKS, QUAY_LEVEL = {639381756, 16172472, 28317280, 28317275, 991043338, 991682091, 447050877}, 1.5
def deck_level(way, cl, p, z, zg):
    import numpy as np
    if way in QUAY_WALKS: return np.maximum(QUAY_LEVEL, zg + .12)
    if way in HAND_DRAWN: from cities.melbourne_polly_woodside import gangway; return gangway(p)
    from cities.melbourne_bridges import deck_level as f; return f(way, cl, p, z, zg)
def carried(p): from cities.melbourne_bridges import carried as f; return f(p)
# The two gangways up to the Polly Woodside's rail, which her model draws (melbourne_polly_woodside.py)
HAND_DRAWN = {679141930, 679141933}
def approaches(): from cities.melbourne_bridges import approaches as f; return f()
HAG = None
# Route shapes come with the transit workstream's branch, which names the network in the city's definition and teaches
# server/src/adapters/transit/_shapes.ts to write Melbourne's (from PTV's timetable, fetched there; no gtfs.zip in MISC: PTV's is a
# zip of zips). Without it that script would fetch Boston's routes, so the shapes wait until the definition names Melbourne's.
from geo import CITY as _DEF
TRANSIT_SHAPES = _DEF.get('transit') == 'Transport Victoria'
HEIGHT_POLYS = None
LIGHTS = None
# Vicmap's ground reaches 633 m on Mount Dandenong; the shared default keeps only ground below 300 m
GROUND_RANGE = (-15, 1000)

UA = {'User-Agent': 'open-data-client/1.0'}
# Gazetted localities, Vicmap Admin (CC BY 4.0). The service wants the envelope as JSON, and times out on pages of a thousand
# outlines, so they come a hundred at a time.
LOCALITIES = 'https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Admin/FeatureServer/11/query'
def fetch_hoods(path, box):
    import requests
    s, w, n, e = box; fs = []; P = 100
    env = json.dumps(dict(xmin=w, ymin=s, xmax=e, ymax=n, spatialReference=dict(wkid=4326)))
    while True:
        for k in range(5):
            try:
                r = requests.get(LOCALITIES, params=dict(where='1=1', geometry=env, geometryType='esriGeometryEnvelope', inSR=4326, spatialRel='esriSpatialRelIntersects',
                                 outFields='locality_name', outSR=4326, geometryPrecision=6, maxAllowableOffset=0.00003, orderByFields='OBJECTID', resultOffset=len(fs),
                                 resultRecordCount=P, f='geojson'), headers=UA, timeout=180)
                r.raise_for_status(); page = r.json()['features']; break
            except Exception as x:
                if k == 4: raise
                print('localities retrying:', x, flush=True); time.sleep(10 * (k + 1))
        fs += page
        if len(page) < P: break
    print('localities', len(fs), flush=True)
    json.dump(dict(type='FeatureCollection', features=fs), open(path, 'w'))
# River banks, Vicmap Hydro's watercourse areas (CC BY 4.0): two to three times as many points along a bank as OpenStreetMap's
# outline has. The Yarra is one polygon, so the outlines come a few at a time.
RIVERS = 'https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Hydro/FeatureServer/1/query'
def fetch_banks(path, box):
    import requests
    s, w, n, e = box; fs = []; P = 20
    env = json.dumps(dict(xmin=w - .02, ymin=s - .02, xmax=e + .02, ymax=n + .02, spatialReference=dict(wkid=4326)))
    while True:
        for k in range(5):
            try:
                r = requests.get(RIVERS, params=dict(where="feature_type_code LIKE 'watercourse_area%'", geometry=env, geometryType='esriGeometryEnvelope', inSR=4326,
                                 spatialRel='esriSpatialRelIntersects', outFields='name,feature_type_code', outSR=4326, geometryPrecision=7, orderByFields='OBJECTID',
                                 resultOffset=len(fs), resultRecordCount=P, f='geojson'), headers=UA, timeout=180)
                r.raise_for_status(); page = r.json()['features']; break
            except Exception as x:
                if k == 4: raise
                print('river banks retrying:', x, flush=True); time.sleep(10 * (k + 1))
        fs += page
        if len(page) < P: break
    print('river banks', len(fs), flush=True)
    with open(path + '.part', 'w') as f: json.dump(dict(type='FeatureCollection', features=fs), f)
    os.replace(path + '.part', path)
def hood_name(p):
    # the register is in capitals; bake.py prefers OpenStreetMap's spelling of the same name when it has one
    n = (p.get('locality_name') or '?').title()
    return re.sub(r'\bMc(\w)', lambda m: 'Mc' + m.group(1).upper(), n)

# Bare-earth ground: Vicmap Elevation's 10 m DEM (CC BY 4.0), served only as LERC1 tiles in Web Mercator. Zoom 14 (7.5 m
# here) matches its 10 m cells. Each 256-pixel tile carries 257 samples, its corners shared with its neighbours. Water is no
# data, and AusBathyTopo's 250 m grid (Geoscience Australia, CC BY 4.0) lies under it so that no land is left to Terrarium,
# a surface model over the city centre. Its file name sorts first, so Vicmap's ground wins wherever it has a value.
DEM = 'https://tiles-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_10m_DEM/ImageServer/tile/{z}/{row}/{col}'
BATHY = ('https://warehouse.ausseabed.gov.au/geoserver/ows?service=WCS&version=2.0.1&request=GetCoverage'
         '&coverageId=ausseabed__AusBathyTopo__Australia__Bathymetry__250m_2026_OV&format=image/tiff&subset=Long({w},{e})&subset=Lat({s},{n})')
Z, ORIGIN, RES0, BLOCK = 14, 20037508.342787, 156543.033928, 8
# Geoscience Australia's 5 m bare-earth model from laser surveys (Digital Elevation Model of Australia derived from LiDAR 5 Metre
# Grid, CC BY 4.0), for the railways' cuttings (cuttings.py). Its map service answers requests for a piece of it, though not for its
# directory. Pieces of 0.04 degrees at the model's own spacing, kept as fine_*.tif.
GA5 = 'https://services.ga.gov.au/gis/services/DEM_LiDAR_5m_2025/MapServer/WCSServer'
def fetch_fine(path, box):
    import requests, rasterio
    D = .04; RX, RY = 5.5063478185957097e-05, 5.16012325277870332e-05; m = 3e-4   # a margin, so that neighbours overlap
    for j in range(math.floor((box[0] - .005) / D), math.floor((box[2] + .005) / D) + 1):
        for i in range(math.floor((box[1] - .005) / D), math.floor((box[3] + .005) / D) + 1):
            f = f'{path}/fine_{i}_{j}.tif'
            if os.path.exists(f): continue
            r = requests.get(GA5, headers=UA, timeout=300, params=dict(service='WCS', version='1.0.0', request='GetCoverage', coverage='1', format='GeoTIFF', crs='EPSG:4283',
                             bbox=f'{i * D - m:.6f},{j * D - m:.6f},{(i + 1) * D + m:.6f},{(j + 1) * D + m:.6f}', width=round((D + 2 * m) / RX), height=round((D + 2 * m) / RY)))
            r.raise_for_status(); open(f + '.part', 'wb').write(r.content)
            with rasterio.open(f + '.part') as g: assert g.crs, 'not a georeferenced grid'
            os.replace(f + '.part', f); print('fine ground', i, j, len(r.content), 'bytes', flush=True)
def fetch_dtm(path, box):
    import requests, numpy as np, rasterio
    from rasterio.transform import Affine
    from concurrent.futures import ThreadPoolExecutor
    from lerc1 import decode
    s, w, n, e = box[0] - .02, box[1] - .02, box[2] + .02, box[3] + .02
    b = f'{path}/ausbathytopo250_dtm.tif'
    if not os.path.exists(b):
        r = requests.get(BATHY.format(s=s - .01, w=w - .01, n=n + .01, e=e + .01), headers=UA, timeout=300); r.raise_for_status()
        open(b + '.part', 'wb').write(r.content)
        with rasterio.open(b + '.part') as g: assert g.crs, 'not a georeferenced grid'
        os.replace(b + '.part', b); print('bathymetry', len(r.content), 'bytes', flush=True)
    R = 6378137.0; res = RES0 / 2 ** Z; T = 256 * res
    col = lambda lon: math.floor((math.radians(lon) * R + ORIGIN) / T)
    row = lambda lat: math.floor((ORIGIN - R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))) / T)
    tiles = [(y, x) for y in range(row(n), row(s) + 1) for x in range(col(w), col(e) + 1)]
    raw = f'{path}/lerc{Z}'; os.makedirs(raw, exist_ok=True)
    ses = requests.Session(); ses.headers.update(UA)
    def one(t):
        f = f'{raw}/{t[0]}_{t[1]}.lerc'
        for k in range(5):
            try:
                r = ses.get(DEM.format(z=Z, row=t[0], col=t[1]), timeout=60)
                if r.status_code == 404: open(f, 'wb').close(); return   # outside Victoria: kept, empty, as a sign it was asked
                r.raise_for_status()
                if not r.content.startswith(b'CntZImage'): raise ValueError('not a LERC1 tile')
                open(f + '.part', 'wb').write(r.content); os.replace(f + '.part', f); return
            except Exception as x:
                if k == 4: raise
                print('ground tile', t, 'retrying:', x, flush=True); time.sleep(10 * (k + 1))
    todo = [t for t in tiles if not os.path.exists(f'{raw}/{t[0]}_{t[1]}.lerc')]
    if todo: print('ground tiles to fetch', len(todo), 'of', len(tiles), flush=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, todo))
    # mosaic BLOCK x BLOCK tiles into one GeoTIFF; a block is written again when it has gained tiles
    blocks = {}
    for y, x in tiles: blocks.setdefault((y // BLOCK, x // BLOCK), []).append((y, x))
    made = 0
    for (by, bx), ts in blocks.items():
        f = f'{path}/vicmap10_dtm_z{Z}_{by}_{bx}.tif'; have = f + '.tiles'
        key = ' '.join(f'{y}_{x}' for y, x in sorted(ts))
        # a block of open water has no file, and its key file says so
        if os.path.exists(have) and open(have).read() == key + ('' if os.path.exists(f) else ' empty'): continue
        a = np.full((BLOCK * 256 + 1, BLOCK * 256 + 1), np.nan, 'f4')
        for y, x in ts:
            d = open(f'{raw}/{y}_{x}.lerc', 'rb').read()
            if not d: continue
            v = decode(d); i, j = (y - by * BLOCK) * 256, (x - bx * BLOCK) * 256
            a[i:i + 257, j:j + 257] = np.where(np.isfinite(v), v, a[i:i + 257, j:j + 257])
        if np.isfinite(a).any():
            # the samples sit on the tile corners, so each pixel is centred on one
            x0 = -ORIGIN + bx * BLOCK * T - res / 2; y0 = ORIGIN - by * BLOCK * T + res / 2
            with rasterio.open(f + '.part', 'w', driver='GTiff', width=a.shape[1], height=a.shape[0], count=1, dtype='float32', crs='EPSG:3857',
                               transform=Affine(res, 0, x0, 0, -res, y0), nodata=float('nan'), compress='deflate', predictor=3, tiled=True) as g: g.write(a, 1)
            os.replace(f + '.part', f); open(have, 'w').write(key)
        else:
            if os.path.exists(f): os.remove(f)
            open(have, 'w').write(key + ' empty')
        made += 1
    if made: print('ground blocks written', made, 'of', len(blocks), flush=True)

# Bluestone and stucco in the Hoddle Grid, brick and stucco terraces in the inner ring, brick veneer and weatherboard beyond,
# glass in the towers.
STONE = {'Melbourne', 'East Melbourne'}
TERRACE = {'Carlton', 'Carlton North', 'Fitzroy', 'Fitzroy North', 'Collingwood', 'Abbotsford', 'Richmond', 'Cremorne', 'East Melbourne', 'North Melbourne',
           'West Melbourne', 'Parkville', 'Kensington', 'South Melbourne', 'Albert Park', 'Middle Park', 'Port Melbourne', 'St Kilda', 'St Kilda West',
           'Prahran', 'Windsor', 'South Yarra', 'Brunswick', 'Brunswick East', 'Northcote', 'Clifton Hill', 'Williamstown', 'Footscray', 'Seddon', 'Yarraville',
           'Flemington', 'Princes Hill', 'Burnley'}
def style(hood, h, area, cls, sub, rnd):
    if cls in ('industrial', 'warehouse', 'factory', 'hangar') or sub == 'industrial': return 'industrial'
    if cls in ('church', 'cathedral', 'chapel', 'civic', 'government', 'library', 'museum', 'courthouse', 'university', 'college', 'school', 'hospital') or sub in ('civic', 'religious', 'education', 'medical'):
        return 'glass' if h > 60 and rnd < .4 else ('stone' if rnd < .3 else 'brick' if rnd < .65 else 'civic')
    if h > 70: return 'glass' if rnd < .66 else ('concrete' if rnd < .86 else 'modern')
    if h > 28: return 'glass' if rnd < .3 else 'modern' if rnd < .58 else 'concrete' if rnd < .85 else 'brick'
    if hood in STONE: return 'stone' if rnd < .4 else 'brick' if rnd < .75 else 'civic'
    if hood in TERRACE: return 'brick' if rnd < .55 else 'civic' if rnd < .85 else 'wood'
    if h < 14.5 and area < 420: return 'brick' if rnd < .58 else 'wood' if rnd < .95 else 'civic'
    if area > 1800 and h < 13: return 'industrial' if rnd < .6 else 'concrete'
    return 'brick' if rnd < .45 else 'concrete' if rnd < .75 else 'modern'
# tints, read by the building shader: 1 gilded dome · 2 mirror glass · 3 white steeple · 5 ballpark green · 6 lit sign · 9 white structure
# (10 to 14 are the Opera House's and the Harbour Bridge's; 15 to 17 are paint, a hand-built piece's own colour: cities/painted.py)
LANDMARKS = [(re.compile(p, re.I), sty, tint) for p, sty, tint in [
    (r"^parliament house|state library victoria|^general post office|melbourne town hall|^st paul.s cathedral|^st patrick.s cathedral|old treasury|"
     r"supreme court of victoria|^shrine of remembrance|old melbourne gaol|^customs house|^block arcade|^royal arcade|^royal exhibition building", 'stone', 0),
    (r'^flinders street (railway )?station', 'civic', 0),
    (r'^eureka tower$|australia 108|^rialto towers?$|^120 collins|^101 collins|collins arch|aurora melbourne central|^prima pearl|^melbourne square$|^west side place tower|^victoria one', 'glass', 2),
    (r'^melbourne star', 'structure', 9)]]
PITCHED, HIP = {'wood', 'brick'}, .8
# one storey and a pitched roof for a house, a little more for anything bigger
def default_height(area): return 3.0 if area < 40 else 6.0 if area < 300 else 7.5 if area < 1200 else 9
# whole words, so that Moonee Ponds Creek and Patterson Lakes' harbour, both tidal, are not taken for a pond and a lake
FRESH = re.compile(r'\b(Lake|Reservoir|Wetlands?|Pond|Basin|Billabong|Dam)\b')
def fresh(n): return bool(n) and n not in TIDAL and bool(FRESH.search(n))
WATER_LEVELS = {}
# OpenStreetMap's coastline runs along Port Phillip's shore, so the bay and Hobsons Bay arrive as ocean, and it closes across
# the Yarra's mouth. The tidal Yarra (to Burnley here; the tide reaches Dights Falls), Victoria Harbour and the docks, the lower
# Maribyrnong, Moonee Ponds and Stony creeks, the Patterson River and Patterson Lakes, Mordialloc and Kananook creeks and the
# lower Werribee are inland water, mostly in unnamed sections of which only the mouths touch the coastline. These names catch
# the named pieces; TIDAL_JOINED carries the sea up every low section joined to it (tools/bake/bake.py).
TIDAL = {'Yarra River', 'Maribyrnong River', 'Victoria Harbour', 'Swanson Dock', 'Appleton Dock', 'Webb Dock', 'Alfred Graving Dock', 'Dukes Dock',
         'Burnley Harbour', 'Moonee Ponds Creek', 'Stony Creek', 'Stony Creek Backwash', 'Kororoit Creek', 'Patterson River', 'Patterson Lakes Inner Harbour',
         'Mordialloc Creek', 'Kananook Creek', 'Werribee River', 'Hobsons Bay', 'Port Phillip'}
TIDAL_JOINED = True
def tidal(n, td): return td == 'yes' or (td != 'no' and n in TIDAL)
# The high crossings' decks, laid along their lines from published clearances (cities/melbourne_landmarks.py)
from cities.melbourne_landmarks import decks
DECKS = decks()
import cities.melbourne_federation_square as _square, cities.melbourne_federation_wharf as _wharf
RAISED = _square.raised() + _wharf.raised()       # Federation Square's floor, over the railway, and the two levels of the river bank south of it
CUT = _wharf.cut()                                 # the lower of them
SEATED = tuple(n for n, *_ in _wharf.BARS)         # the venues whose tables they are
SEATS = _wharf.seats()                             # the wharf bars' tables, which the model draws and people sit at
# Overture has a machine-drawn building of 1,600 m2 on the open gravel between the Royal Exhibition Building and Melbourne Museum;
# the council's 2023 survey and Vicmap's aerial show nothing there
NOT_THERE = [(-37.80421, 144.97220)]
# The councils' own trees, as the tree contract asks (docs/NATURAL_WORLD_PLAN.md): ten open inventories read, named and given
# heights in cities/melbourne_trees.py; their files join MISC so `inputs.py misc` fetches them into the cache. After them,
# Vicmap's trees found from the air, and where that survey reaches (cities/vicmap_trees.py, fetched on its own)
from cities.melbourne_trees import TREE_SOURCES, TREES, TREE_COVER, stands_in, FILES as _TREE_FILES
MISC.update(_TREE_FILES)
