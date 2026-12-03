"""Bake settings for Greater Boston, the upstream city. See cities/__init__.py for what each name means."""
import re

OSM = [('https://download.geofabrik.de/north-america/us/massachusetts-latest.osm.pbf', None)]
OSM_CLIP = False
MISC = {
    'cambridge_buildings.geojson': 'https://raw.githubusercontent.com/cambridgegis/cambridgegis_data/main/Basemap/Buildings/BASEMAP_Buildings.geojson',
    'streetlights.csv': 'https://data.boston.gov/dataset/52b0fdad-4037-460c-9c92-290f5774ab2b/resource/c2fcc1e3-c38f-44ad-a0cf-e5ea2a6585b5/download/streetlight-locations.csv',
    'hoods.geojson': 'https://data.boston.gov/dataset/bf1a7b50-4c72-4637-b0fa-11d632e3aff1/resource/e5849875-a6f6-4c9c-9d8a-5048b0fbd03e/download/boston_neighborhood_boundaries.geojson',
    'gtfs.zip': 'https://cdn.mbta.com/MBTA_GTFS.zip',
}
I3S = True
HAG = 'usgs-3dep'
TRANSIT_SHAPES = True
HEIGHT_POLYS = ('cambridge_buildings.geojson', 'TOP_GL')
LIGHTS = ('streetlights.csv', 'Long', 'Lat')
def hood_name(p): return p.get('name') or p.get('Name') or p.get('neighborhood') or '?'

BRICK = {'Back Bay', 'South End', 'Beacon Hill', 'North End', 'Charlestown', 'Bay Village', 'Leather District', 'Chinatown', 'Fenway', 'Longwood', 'Mission Hill', 'West End'}
def style(hood, h, area, cls, sub, rnd):
    if cls in ('industrial', 'warehouse', 'factory', 'hangar') or sub == 'industrial': return 'industrial'
    if cls in ('church', 'cathedral', 'chapel', 'civic', 'government', 'library', 'museum', 'courthouse', 'university', 'college', 'school', 'hospital') or sub in ('civic', 'religious', 'education', 'medical'):
        return 'glass' if h > 60 and rnd < .4 else ('brick' if rnd < .5 else 'civic')
    if h > 70: return 'glass' if rnd < .62 else ('concrete' if rnd < .8 else 'stone')
    if h > 28: return 'brick' if (hood in BRICK and rnd < .55) else ('modern' if rnd < .45 else 'concrete' if rnd < .65 else 'brick' if rnd < .85 else 'glass')
    if hood in ('South Boston Waterfront',): return 'modern' if rnd < .6 else 'glass' if rnd < .8 else 'brick'
    if hood in BRICK: return 'brownstone' if (hood in ('Back Bay', 'South End') and rnd < .35) else ('brick' if rnd < .93 else 'stone')
    if hood == 'Downtown': return 'stone' if rnd < .45 else 'brick' if rnd < .8 else 'concrete'
    if h < 14.5 and area < 420: return 'wood' if rnd < .9 else 'brick'
    if area > 1800 and h < 13: return 'industrial' if rnd < .6 else 'brick'
    return 'brick' if rnd < .62 else 'concrete' if rnd < .82 else 'modern'
# Named landmarks in the City's model get the material they are known for. (pattern, style, tint)
# tints, read by the building shader: 1 gilded dome · 2 mirror glass · 3 white steeple · 5 ballpark green · 6 lit sign · 9 white structure
LANDMARKS = [(re.compile(p, re.I), sty, tint) for p, sty, tint in [
    (r'john hancock tower', 'glass', 2), (r'^1 dalton|millennium tower|115 winthrop square', 'glass', 0), (r'prudential redevelopment', 'modern', 0),
    (r'^state house$', 'brick', 1), (r'old north church|park street church', 'brick', 3), (r'custom house$|^60 state st|^1 lincoln st|^100 federal st|boston public library|quincy market|christian science church|south station|museum of fine arts', 'stone', 0),
    (r'trinity church|old south church', 'brownstone', 0), (r'faneuil hall|old state house|symphony hall|rowes wharf|old south meeting house|old city hall', 'brick', 0),
    (r'^city hall$|john f\. kennedy building|^28 state st', 'concrete', 0), (r'fenway park', 'industrial', 5), (r'citgo sign', 'modern', 6), (r'zakim', 'structure', 9)]]
PITCHED, HIP = {'wood'}, .3
def default_height(area): return 3.2 if area < 40 else 7.5 if area < 400 else 8
# the dammed Charles and Mystic basins are never tidal
def fresh(n): return any(k in (n or '') for k in ('Charles River', 'Mystic Lake', 'Muddy River', 'Pond', 'Reservoir', 'Leverett'))
WATER_LEVELS = {'Charles River': 0.75}
