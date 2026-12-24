"""Bake settings for the Northern Rivers about Byron Bay, a test model for graphics performance (docs/PERFORMANCE_PLAN.md).
See cities/__init__.py for what each name means.

OpenStreetMap, Overture, NSW's suburbs and NSW's 5 m ground model, as Sydney's first bake had them: one hand-built
landmark (the lighthouse), no LiDAR heights, no council trees and no route shapes. The sliver of Queensland north of the border has no
OpenStreetMap here (the extract is New South Wales's) and its ground is Terrarium's.
"""
OSM = [('https://download.openstreetmap.fr/extracts/oceania/australia/new_south_wales-latest.osm.pbf', None)]
OSM_CLIP = True
MISC = {}
I3S = False
def MODELS():
    # Cape Byron Lighthouse, from its 1899 drawing, published measures and photographs: no open 3D model of it exists
    from cities.byron_lighthouse import byron_lighthouse
    return byron_lighthouse()
def CLEAR():
    # the paved ground the lighthouse stands on: the bake's own trees would stand at its door
    from cities.byron_lighthouse import clear
    return clear()
HAG = None
TRANSIT_SHAPES = False
HEIGHT_POLYS = None
LIGHTS = None
# Wollumbin (Mount Warning) stands 1,157 m; the shared default keeps only ground below 300 m
GROUND_RANGE = (-15, 1300)
# NSW's suburbs and ground, fetched as Sydney's are (the ground tiles keep Sydney's grid, so their numbers here are large)
from cities.sydney import fetch_hoods, fetch_dtm, hood_name

def style(hood, h, area, cls, sub, rnd):
    if cls in ('industrial', 'warehouse', 'factory', 'hangar') or sub == 'industrial': return 'industrial'
    if cls in ('church', 'cathedral', 'chapel', 'civic', 'government', 'library', 'museum', 'courthouse', 'university', 'college', 'school', 'hospital') or sub in ('civic', 'religious', 'education', 'medical'):
        return 'brick' if rnd < .5 else 'civic'
    if h > 28: return 'modern' if rnd < .5 else 'concrete' if rnd < .8 else 'glass'
    if h < 14.5 and area < 420: return 'wood' if rnd < .55 else 'brick' if rnd < .95 else 'stone'
    if area > 1800 and h < 13: return 'industrial' if rnd < .6 else 'concrete'
    return 'brick' if rnd < .45 else 'concrete' if rnd < .75 else 'modern'
LANDMARKS = []
PITCHED, HIP = {'wood', 'brick'}, .75
def default_height(area): return 3.0 if area < 40 else 6.0 if area < 300 else 7.5 if area < 1200 else 9
def fresh(n): return any(k in (n or '') for k in ('Pond', 'Reservoir', 'Dam', 'Lake Ainsworth', 'Wetland'))
WATER_LEVELS = {}
# estuaries OpenStreetMap maps as inland water, which are the sea
TIDAL = {'Richmond River', 'Tweed River', 'Brunswick River', 'Evans River', 'Terranora Creek', 'Terranora Broadwater', 'Cobaki Broadwater', 'Cobaki Creek',
         'Cudgen Creek', 'Cudgera Creek', 'Mooball Creek', 'Marshalls Creek', 'Simpsons Creek', 'Belongil Creek', 'North Creek', 'Emigrant Creek', 'Rous River'}
def tidal(n, td): return td == 'yes' or (td != 'no' and n in TIDAL)
