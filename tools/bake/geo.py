"""Local metric frame shared with shared/geo.ts. x = east, n = north, metres from CENTER."""
import json, math, os, numpy as np
# The city CITY names (sydney when unset), as shared/cities/chosen.ts and tools/city.sh choose it.
CITY_ID = os.environ.get('CITY') or 'sydney'
if not CITY_ID.replace('-', '').isalnum() or not CITY_ID[:1].isalpha() or CITY_ID != CITY_ID.lower(): raise SystemExit(f'CITY={CITY_ID} is not a city id')
CITY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared', 'cities', CITY_ID + '.json'), encoding='utf-8'))
LAT0, LON0 = CITY['center']['lat'], CITY['center']['lon']
_p = math.radians(LAT0)
M_LAT = 111132.954 - 559.822 * math.cos(2 * _p) + 1.175 * math.cos(4 * _p)
M_LON = 111412.84 * math.cos(_p) - 93.5 * math.cos(3 * _p) + 0.118 * math.cos(5 * _p)
S, W, N, E = (CITY['bounds'][k] for k in ('south', 'west', 'north', 'east'))
# BAKE_BOX=south,west,north,east bakes a smaller box for development; the frame stays centred on CENTER
if os.environ.get('BAKE_BOX'): S, W, N, E = (float(v) for v in os.environ['BAKE_BOX'].split(','))
TILE = 1000
def fwd(lon, lat): return (np.asarray(lon) - LON0) * M_LON, (np.asarray(lat) - LAT0) * M_LAT
def inv(x, n): return np.asarray(x) / M_LON + LON0, np.asarray(n) / M_LAT + LAT0
def to_local(geom):
    import shapely
    return shapely.transform(geom, lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
X0, N0 = (float(v) for v in fwd(W, S)); X1, N1 = (float(v) for v in fwd(E, N))
TX0, TY0, TX1, TY1 = math.floor(X0 / TILE), math.floor(N0 / TILE), math.floor(X1 / TILE), math.floor(N1 / TILE)
# global height grid: 32 cells per tile
CELL = TILE / 32
GX0, GN0 = TX0 * TILE, TY0 * TILE
GW, GH = (TX1 - TX0 + 1) * 32 + 1, (TY1 - TY0 + 1) * 32 + 1
