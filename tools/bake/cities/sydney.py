"""Bake settings for Greater Sydney. See cities/__init__.py for what each name means.

Milestone 1 uses OpenStreetMap, Overture and Terrarium terrain only: no official 3D model exists, LiDAR heights (NSW ELVIS)
come later, and transit shapes (TfNSW GTFS) are not wired up yet.
"""
import json, re

# BBBike's weekly Sydney extract covers the inner city and is enough for a development box; the full bounds need the state.
OSM = [('https://download.bbbike.org/osm/bbbike/Sydney/Sydney.osm.pbf', (-34.06, 150.83, -33.68, 151.33)),
       ('https://download.openstreetmap.fr/extracts/oceania/australia/new_south_wales-latest.osm.pbf', None)]
OSM_CLIP = True
MISC = {}
I3S = False
HAG = None
TRANSIT_SHAPES = False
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
LANDMARKS = [(re.compile(p, re.I), sty, tint) for p, sty, tint in [
    (r'^sydney opera house', 'structure', 9),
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
         (-33.8690, 151.1858, 420, 31),   # Anzac Bridge, 27 m
         (-33.8414, 151.1474, 320, 45)]   # Gladesville Bridge, 41 m
