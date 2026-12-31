"""Bake settings for Greater Sydney. See cities/__init__.py for what each name means.

Milestone 1 uses OpenStreetMap, Overture, NSW suburbs, NSW's 5 m ground model and Transport for NSW's timetables for route
shapes (with TFNSW_API_KEY in .env): no official 3D model exists, and LiDAR heights (NSW ELVIS) come later.
"""
import json, math, os, re, time

# BBBike's weekly Sydney extract covers the inner city and is enough for a development box; the full bounds need the state.
OSM = [('https://download.bbbike.org/osm/bbbike/Sydney/Sydney.osm.pbf', (-34.06, 150.83, -33.68, 151.33)),
       ('https://download.openstreetmap.fr/extracts/oceania/australia/new_south_wales-latest.osm.pbf', None)]
OSM_CLIP = True
MISC = {}
I3S = False
def MODELS():
    # the Opera House, the Harbour Bridge and Luna Park's entrance, built from published dimensions, drawings and photographs:
    # no open 3D model of any of them exists
    # and the bridge's cycleway ramp at Milsons Point, with the viaduct it stands against
    from cities.sydney_cycle_ramp import cycle_ramp
    # and the old town's sandstone, each from its footprint, the ground model, published measures and photographs
    # (cities/heritage.py has what they share): OpenStreetMap gives these an outline and a height, and no more
    import importlib
    from cities.sydney_landmarks import all_landmarks
    # and the modern city's landmarks, each built the same way from drawings, published measures and photographs
    return all_landmarks() + cycle_ramp() + [e for m, f in HERITAGE + MODERN for e in getattr(importlib.import_module('cities.sydney_' + m), f)()]
HERITAGE = [('qvb', 'qvb'), ('state_theatre', 'state_theatre'), ('government_house', 'government_house'), ('parliament_house', 'parliament_house'), ('conservatorium', 'conservatorium'), ('st_marys', 'st_marys'), ('town_hall', 'town_hall'), ('lands', 'lands'), ('customs_house', 'customs_house'), ('gpo', 'gpo'), ('st_andrews', 'st_andrews'), ('walsh_bay', 'walsh_bay'), ('old_government_house', 'old_government_house'), ('st_patricks', 'st_patricks'), ('mint', 'mint')]
MODERN = [('sydney_tower', 'sydney_tower'), ('toaster', 'toaster'), ('mlc_centre', 'mlc_centre'), ('crown_sydney', 'crown_sydney'), ('aurora_place', 'aurora_place'), ('australia_square', 'australia_square'), ('anzac_bridge', 'anzac_bridge'), ('deutsche_bank_place', 'deutsche_bank_place'), ('one_central_park', 'one_central_park'), ('quay_quarter_tower', 'quay_quarter_tower'), ('chifley_tower', 'chifley_tower'), ('governor_phillip_tower', 'governor_phillip_tower'), ('brickpit_ring', 'brickpit_ring')]
# NSW's 2019-20 classified point clouds (CC BY 4.0), ordered through ELVIS and unzipped or not into .geo/sydney/lidar:
# lidar_hag.py makes the heights above ground NSW does not publish. Without them the city bakes as before.
HAG = 'laz'
HAG_TOP = 330       # Sydney Tower stands 309 m
LIDAR_FIRST = True  # Overture's heights here are Microsoft's, which stop near 27 m
TRANSIT_SHAPES = True
# How deep the Metro runs (tunnels.py): (place, lat, lon, 'below' the ground there or at a 'level' above the sea, metres, metres
# each side that lie level). Places are OpenStreetMap's platforms. Depths are as published, for a station as a whole and rounded:
#   Waterloo 25 the Chatswood to Sydenham EIS (2016); Central 27 "digging deep at Central Station", the box's floor; Gadigal 20
#   and Martin Place 26 (25 to 27) their Sydney Metro pages; Barangaroo 25 Architectus; Victoria Cross 31 Sydney Metro's 2017
#   modification report; Crows Nest 25, Hills Showground 25, Castle Hill 25 and Norwest 22 Wikipedia. Sydney Metro has also
#   given Hills Showground's platforms as about 20 m down, and its precinct plan 16.6 m.
#   The harbour: "at their deepest point, the tunnels are 40 metres beneath sea level" (sydneymetro.info, 9 December 2019);
#   that this is midway between Barangaroo and Blues Point is a guess.
# No published depth was found for the four from North Ryde to Epping: 25 m is a guess, from the others.
TUNNELS = {'metro': [
    ('Waterloo', -33.89773, 151.20034, 'below', 25, 90), ('Central', -33.88417, 151.20640, 'below', 27, 90), ('Gadigal', -33.87395, 151.20857, 'below', 20, 90),
    ('Martin Place', -33.86726, 151.21024, 'below', 26, 90), ('Barangaroo', -33.85970, 151.20264, 'below', 25, 90), ('the harbour', -33.8535, 151.2030, 'level', -40, 0),
    ('Victoria Cross', -33.83612, 151.20748, 'below', 31, 90), ('Crows Nest', -33.82576, 151.19928, 'below', 25, 90),
    ('North Ryde', -33.79421, 151.13792, 'below', 25, 90), ('Macquarie Park', -33.78506, 151.12835, 'below', 25, 90), ('Macquarie University', -33.77750, 151.11809, 'below', 25, 90), ('Epping', -33.77374, 151.08250, 'below', 25, 90),
    ('Castle Hill', -33.73147, 151.00784, 'below', 25, 90), ('Hills Showground', -33.72785, 150.98724, 'below', 25, 90), ('Norwest', -33.73423, 150.96400, 'below', 22, 90)]}
HEIGHT_POLYS = None
LIGHTS = None

# Gazetted suburb and locality boundaries, NSW Spatial Services (CC BY 4.0)
SUBURBS = 'https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Administrative_Boundaries_Theme/FeatureServer/2/query'
def fetch_hoods(path, box):
    import requests
    s, w, n, e = box; fs = []
    while True:
        r = requests.get(SUBURBS, params=dict(where='1=1', geometry=f'{w},{s},{e},{n}', geometryType='esriGeometryEnvelope', inSR=4326, spatialRel='esriSpatialRelIntersects',
                         outFields='suburbname,postcode', outSR=4326, geometryPrecision=6, maxAllowableOffset=0.00003, orderByFields='rid', resultOffset=len(fs), resultRecordCount=500, f='geojson'), timeout=180)
        r.raise_for_status(); page = r.json()['features']; fs += page
        if len(page) < 500: break
    print('suburbs', len(fs), flush=True)
    json.dump(dict(type='FeatureCollection', features=fs), open(path, 'w'))
# Bare-earth ground: NSW Spatial Services' 5 m elevation model (from stereo imagery, buildings and trees removed), keyless.
# Terrarium alone is a surface model in the city centre and would put Martin Place near 66 m. Fetched at about 10 m in 10 km tiles,
# three at a time: a 15 km tile takes the server close to a minute and fails under load.
# The tiles sit on a fixed grid, numbered from where the first bake began (GRID: its west and south edges, and the latitude that
# set its scale), so tiles already fetched keep their names when the bounds grow. West or south of that origin the numbers go negative.
DEM = 'https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_5M_Elevation/ImageServer/exportImage'
GRID = (150.83, -34.12, -33.85)
def fetch_dtm(path, box):
    import requests, rasterio
    from concurrent.futures import ThreadPoolExecutor
    s, w, n, e = box[0] - .02, box[1] - .02, box[2] + .02, box[3] + .02; R = 6378137.0
    mx = lambda lon: math.radians(lon) * R; my = lambda lat: R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    ax, ay = mx(GRID[0]), my(GRID[1]); px = 10 / math.cos(math.radians(GRID[2])); P = 1000; T = P * px   # web-mercator units per pixel, for 10 m on the ground
    lo = lambda v: math.floor(round(v, 6)); hi = lambda v: math.ceil(round(v, 6))   # an edge that sits on the grid must not spill a row over rounding
    tiles = [(i, j) for i in range(lo((mx(w) - ax) / T), hi((mx(e) - ax) / T)) for j in range(lo((my(s) - ay) / T), hi((my(n) - ay) / T))]
    def one(t):
        i, j = t; f = f'{path}/nsw5m_dtm_{P}_{i}_{j}.tif'; bb = (ax + i * T, ay + j * T, ax + (i + 1) * T, ay + (j + 1) * T)
        for k in range(5):
            try:
                r = requests.get(DEM, params=dict(bbox=','.join(f'{v:.2f}' for v in bb), bboxSR=3857, imageSR=3857, size=f'{P},{P}', format='tiff', pixelType='F32',
                                 noData=-9999, interpolation='RSP_BilinearInterpolation', compression='LZ77', f='image'), timeout=600)
                r.raise_for_status(); open(f + '.part', 'wb').write(r.content)
                with rasterio.open(f + '.part') as g: assert g.crs and g.width == P, 'not a georeferenced tile'
                os.replace(f + '.part', f); return
            except Exception as x:
                if k == 4: raise
                print('ground tile', t, 'retrying:', x, flush=True); time.sleep(15 * (k + 1))
    todo = [t for t in tiles if not os.path.exists(f'{path}/nsw5m_dtm_{P}_{t[0]}_{t[1]}.tif')]
    if todo: print('ground tiles to fetch', len(todo), 'of', len(tiles), flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, todo))
def hood_name(p):
    # the register is in capitals; bake.py prefers OpenStreetMap's spelling of the same name when it has one
    return re.sub(r'\bMc(\w)', lambda m: 'Mc' + m.group(1).upper(), (p.get('suburbname') or '?').title())

# Sandstone in the old town, brick and stucco terraces in the inner ring, brick and weatherboard houses beyond, glass in the towers.
SANDSTONE = {'The Rocks', 'Millers Point', 'Dawes Point', 'Sydney'}
TERRACE = {'Paddington', 'Surry Hills', 'Darlinghurst', 'Woolloomooloo', 'Potts Point', 'Elizabeth Bay', 'Rushcutters Bay', 'Woollahra', 'Glebe', 'Forest Lodge',
           'Annandale', 'Camperdown', 'Newtown', 'Enmore', 'Stanmore', 'Erskineville', 'Redfern', 'Chippendale', 'Darlington', 'Waterloo', 'Pyrmont', 'Ultimo',
           'Balmain', 'Balmain East', 'Birchgrove', 'Rozelle', 'Lilyfield', 'Petersham', 'Haymarket', 'North Sydney', 'Kirribilli', 'Milsons Point', 'Lavender Bay', 'McMahons Point'}
def style(hood, h, area, cls, sub, rnd):
    if cls in ('industrial', 'warehouse', 'factory', 'hangar') or sub == 'industrial': return 'industrial'
    if cls in ('church', 'cathedral', 'chapel', 'civic', 'government', 'library', 'museum', 'courthouse', 'university', 'college', 'school', 'hospital') or sub in ('civic', 'religious', 'education', 'medical'):
        return 'glass' if h > 60 and rnd < .4 else ('stone' if rnd < .35 else 'brick' if rnd < .65 else 'civic')
    if h > 70: return 'glass' if rnd < .7 else ('concrete' if rnd < .87 else 'stone')
    if h > 28: return 'glass' if rnd < .3 else 'modern' if rnd < .58 else 'concrete' if rnd < .85 else 'brick'
    if hood in SANDSTONE: return 'stone' if rnd < .55 else 'brick' if rnd < .85 else 'concrete'
    if hood in TERRACE: return 'brick' if rnd < .6 else 'civic' if rnd < .85 else 'stone'
    if h < 14.5 and area < 420: return 'brick' if rnd < .62 else 'wood' if rnd < .95 else 'stone'
    if area > 1800 and h < 13: return 'industrial' if rnd < .6 else 'concrete'
    return 'brick' if rnd < .45 else 'concrete' if rnd < .75 else 'modern'
# tints, read by the building shader: 1 gilded dome · 2 mirror glass · 3 white steeple · 5 ballpark green · 6 lit sign · 9 white structure
# (10 to 14 are the Opera House's and the Harbour Bridge's; 15 to 19 are paint, a hand-built piece's own colour: cities/painted.py)
LANDMARKS = [(re.compile(p, re.I), sty, tint) for p, sty, tint in [
    (r'queen victoria building|sydney town hall|general post office|^customs house|st mary.s cathedral|st andrew.s cathedral|state library of new south wales|'
     r'art gallery of new south wales|australian museum|central station|sydney terminal|strand arcade|lands department|chief secretary|museum of sydney|'
     r'^government house|sydney conservatorium|hyde park barracks|st james. church', 'stone', 0),
    (r'chifley tower|governor phillip tower|deutsche bank place|aurora place|international towers?|crown sydney|salesforce tower|quay quarter tower|one sydney harbour', 'glass', 2)]]
PITCHED, HIP = {'wood', 'brick'}, .75
# one storey and a pitched roof for a house, a little more for anything bigger
def default_height(area): return 3.0 if area < 40 else 6.0 if area < 300 else 7.5 if area < 1200 else 9
def fresh(n): return any(k in (n or '') for k in ('Pond', 'Reservoir', 'Dam', 'Lake Parramatta', 'Wetland'))
WATER_LEVELS = {}
# OpenStreetMap closes the coastline across the heads, so the harbours, bays and estuaries are inland water; these are the sea
TIDAL = {'Port Jackson', 'Sydney Harbour', 'Middle Harbour', 'North Harbour', 'Parramatta River', 'Lane Cove River', 'Hen and Chicken Bay', 'Iron Cove',
         'Botany Bay', 'Georges River', 'Woronora River', 'Kogarah Bay', 'Cooks River', 'Woolooware Bay', 'Quibray Bay', 'Weeney Bay',
         'Port Hacking', 'Pittwater', 'Cowan Water', 'Berowra Creek', 'Hawkesbury River'}
def tidal(n, td): return td == 'yes' or (td != 'no' and n in TIDAL)
# Until LiDAR gives deck heights, the high harbour crossings: (lat, lon, radius m, deck metres above sea level), from published clearances
DECKS = [(-33.8523, 151.2108, 620, 53),   # Sydney Harbour Bridge, 49 m clearance
         (-33.8414, 151.1474, 320, 45)]   # Gladesville Bridge, 41 m
# the Anzac Bridge's deck follows its real profile, 31 m at mid-span falling to 28 m at the towers and on down to the
# abutments, as a chain of small circles along its line (cities/sydney_anzac_bridge.py, which builds the towers and stays to it)
# Ways moved from where OpenStreetMap has them: way -> (lon, lat) of a line's two ends and (metres along it from the first,
# metres to the right of someone walking it) pairs; a vertex of the way moves sideways by the amount its place along the line
# gives, none before the first pair or after the last (osm_extract.py).
# The Harbour Bridge's cycleway, on its western edge. Bradfield's deck is 160 ft wide: a 57 ft roadway in the middle, a pair
# of tracks each side of it (the eastern pair now two more lanes) and a 10 ft footway outside each, the cycleway the western
# one. The map's roads, tracks and eastern footway fit that about one centre line (sydney_landmarks.py BRIDGE_S), and NSW
# Spatial Services' centre lines put the tracks where the map does, 16.2 and 23.7 m west of the pylons' line; but the map
# draws the cycleway 24.5 to 25.3 m west of it, 1.5 m from the outer track's middle and under its bed as the bake draws it,
# where the footway's middle is 27.3 m west. The cycleway and the approach that carries it on to the south are moved out to
# that, easing in from where each leaves the span. The line is the pylons' as the map has them, not the bridge's moved one.
_SHB_CYCLEWAY = ((151.20930, -33.854548), (151.21212, -33.850035), [(-64, 0), (-14, -2.8), (11, -2.8), (552, -2.0), (585, -2.0), (638, 0)])
WAY_SHIFTS = {142518156: _SHB_CYCLEWAY, 169914141: _SHB_CYCLEWAY}
def _anzac_deck():
    from cities.sydney_anzac_bridge import deck_profile
    return deck_profile()
DECKS += _anzac_deck()
# The Harbour Bridge's northern approach, from the pylons past Milsons Point station, and the cycleway's ramp there: their
# decks' heights, the two ways the model draws itself (the ramp and the stairs beside it), the lines on the cycle paths that lead
# to it, and the new path on Alfred Street, built out where the street is drawn wider than it now is (cities/sydney_cycle_ramp.py)
def deck_level(way, cl, p, z, zg):
    from cities.sydney_cycle_ramp import deck_level as f
    from cities.sydney_brickpit_ring import deck_level as ring
    a = ring(way, p); return f(way, cl, p, z, zg) if a is None else a
HAND_DRAWN = {1221288557, 153296507}
# and the outside stairs and landings of Walsh Bay's sheds, which their model draws (cities/sydney_walsh_bay.py, STAIR_WAYS)
HAND_DRAWN |= {1383471688, 1383471689, 1383471690, 1383471691, 1383471693, 1383471695, 1383471696, 1383471701, 1383471702, *range(1594573007, 1594573022)}
# and the Brickpit Ring with its two bridges (cities/sydney_brickpit_ring.py)
HAND_DRAWN |= {287001201, 526598894, 526598895}
# The State Brickworks' pit under it, 19 m below the sea at its deepest: the lake in it stood 22 m under the ring's deck when photographed
PITS = [([(151.07031, -33.83994), (151.07096, -33.83913), (151.07366, -33.839), (151.07485, -33.83967), (151.0755, -33.84022), (151.07583, -33.84121), (151.07583, -33.84202), (151.07518, -33.84278), (151.07474, -33.84305), (151.07355, -33.84328), (151.07323, -33.84378), (151.0715, -33.84396), (151.07096, -33.84337), (151.07053, -33.84229)], -19.0)]
OVER_ROAD = {1377140437, 1377140442, 1377140443, 994441027}
_CENTRE, _CROSSING = [(.1, 2, 0)], [(2.4, 3, 0)]   # junctions.py's patterns: 2 a broken line, 3 two along a strip's edges
PAINTED_WAYS = {**{w: _CENTRE for w in (1240421948, 1459444639, 1459444640, 1460031640, 1377140437, 994441027, 994441025)},
                **{w: _CROSSING for w in (1377140438, 1377140441)}}
# The council's own trees, as the tree contract asks (docs/NATURAL_WORLD_PLAN.md): the City of Sydney's open inventory, read,
# named and given heights in cities/sydney_trees.py, which fetches it into the cache itself (a paged layer, not one file)
from cities.sydney_trees import TREES
# Sydney's bush: a likely species for each tree the bake finds where the State Vegetation Type Map shows native
# vegetation, from its plant community's trees in BioNet's plots (cities/sydney_bush.py; estimated, and labelled so). Its
# TREE_SOURCES are the council's first, then one per community
from cities.sydney_bush import TREE_SOURCES, TREE_POOLS
