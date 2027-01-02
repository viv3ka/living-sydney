"""Bake the city CITY names (shared/cities/<id>.json) into quantized binary tiles for the renderer. City rules: cities/<id>.py.

  web/public/<id>/city/
    meta.json                     frame constants, tile list, labels, places
    height.bin                    int16 (1/16 m) terrain grid
    g/{x}_{y}.bin                 ground, 1 km
    f/{x}_{y}.bin                 ground, 4 km far LOD
    b/{x}_{y}.bin  m/  l/         buildings: full, mid, far (4 km)
    t/{x}_{y}.bin                 trees + street lights; what each tree is and how that is known (tree_hook.py)
    p/{x}_{y}.bin                 the walking and riding network, 1 km (paths.py, ptile.py)
    trees.json                    the taxa and sources a tree tile's sections index, when the city hands the bake its trees
    stations.json                 the network's nodes people leave each station, stop group and wharf by (paths.py), named in meta.json
    corridors.json                each walked corridor's and lift's place, and the places' opening_hours as the map gives them (paths.py),
                                  named in meta.json
"""
import sys, os, json, struct, pickle, gzip, math, time, collections, traceback, re, functools, fine
import numpy as np, shapely, mapbox_earcut as earcut
from conform import tri, conform, split_line
from shapely.geometry import box, Polygon, LineString
from shapely import STRtree
from shapely.ops import substring
from scipy import ndimage
from rasterio.features import rasterize
from rasterio.transform import Affine
from multiprocessing import get_context
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
from rules import C
import geo as _geo, headroom, tree_hook, junctions, traced, lod, decks, underground, cuttings, roofs, banks

GEO, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ''
Q = fine.Q
for d in 'gfbmlt': os.makedirs(f'{OUT}/{d}', exist_ok=True)
MAT = {k: i for i, k in enumerate(['land', 'park', 'wood', 'grass', 'pitch', 'cemetery', 'golf', 'beach', 'wetland', 'rock', 'residential', 'commercial', 'industrial', 'campus', 'railyard', 'construction', 'parking', 'plaza', 'aerodrome', 'apron', 'pier', 'seawall', 'track', 'playground', 'scrub', 'reserve', 'pool', 'sidewalk', 'footpath', 'service', 'street', 'avenue', 'highway', 'runway', 'taxiway', 'rail', 'breakwater', 'water', 'deckside', 'busway', 'concourse', 'paint'])}
t0 = time.time()
def log(*a): print(f'[{time.time() - t0:6.1f}]', *a, flush=True)

# ------------------------------------------------------------------ inputs
L = pickle.load(open(GEO + '/osm/layers.pkl', 'rb'))
import duckdb
con = duckdb.connect()
ov = con.execute(f"select subtype, class, name, is_salt, wkb from '{GEO}/overture/water.parquet' where subtype not in ('physical','human_made')").fetchall()
ocean = [to_local(shapely.from_wkb(bytes(r[4]))) for r in ov if r[0] == 'ocean']
ocean = [g if g.is_valid else g.buffer(0) for g in ocean]
inland = [(g, n, td, w) for g, w, n, s, td in L['water'] if g.area > 250 and w not in ('wastewater',)]
big_ocean = shapely.union_all(ocean)
shapely.prepare(big_ocean)
# rivers and streams: their banks from the city's survey where it has one and it agrees with the map, then rounded (banks.py)
def river_banks():
    rk = [i for i, w in enumerate(inland) if w[3] in banks.RIVER]
    if not rk: return
    items = [banks.ok(inland[i][0]) for i in rk]; was = banks.join(items); now = was; f = f'{GEO}/misc/banks.geojson'
    if os.path.exists(f):
        from shapely.geometry import shape
        sv = banks.join([to_local(shape(x['geometry'])) for x in json.load(open(f))['features'] if x['geometry']])
        dry = [r[0] for r in L['road'] if not r[3] and not r[4]] + [r[0] for r in L['rail'] if not r[2] and not r[3]]
        dry += [to_local(shapely.from_wkb(bytes(r[0]))) for r in con.execute(f"select wkb from '{GEO}/overture/building.parquet'").fetchall()]
        now = banks.follow(was, sv, STRtree(dry)); log('river banks from the survey: ground moved, m2', round(shapely.symmetric_difference(was, now).area), 'of', round(was.area))
    other = shapely.union_all([banks.ok(g) for i, (g, *_) in enumerate(inland) if inland[i][3] not in banks.RIVER] + [g for g in ocean])
    now = banks.round_banks(now, other)
    if getattr(C, 'CUT', None): now = banks.hold(was, now, C.CUT)
    new, slivers = banks.share(items, was, now)
    for i, g in zip(rk, new): inland[i] = (g, *inland[i][1:])
    grown = banks.cover([a[0] for a in L['area']], slivers)
    for k, g in grown.items(): L['area'][k] = (g, *L['area'][k][1:])
    log('river banks', len(items), 'sections, points', shapely.get_num_coordinates(was), '->', shapely.get_num_coordinates(now), 'areas grown to them', len(grown))
river_banks(); inland = [w[:3] for w in inland if not w[0].is_empty]
piers = [g for g, k, fl in L['pier'] if fl != 'yes' and g.area > 30]
log('water', len(ocean), len(inland), 'piers', len(piers))

# height grid: smooth DTM, water filled from nearest shore
# the ground, with a survey's corrections where the city has one (survey_ground.py)
dtm = np.load(GEO + ('/ras/dtm10s.npy' if os.path.exists(GEO + '/ras/dtm10s.npy') else '/ras/dtm10f.npy')); H10, W10 = dtm.shape; N_END = (TY1 + 1) * TILE
T10 = Affine(10, 0, GX0, 0, -10, N_END)
wet = rasterize([(g, 1) for g in ocean + [g for g, *_ in inland] if not g.is_empty], out_shape=dtm.shape, transform=T10, dtype='u1', all_touched=True).astype(bool)
pier_r = rasterize([(g, 1) for g in piers], out_shape=dtm.shape, transform=T10, dtype='u1').astype(bool) if piers else np.zeros_like(wet)
wet &= ~pier_r
PITS = [(shapely.Polygon(np.column_stack(fwd(*np.array(ring_, 'f8').T))), level_) for ring_, level_ in getattr(C, 'PITS', [])]
deep = rasterize([(g, 1) for g, _ in PITS], out_shape=dtm.shape, transform=T10, dtype='u1').astype(bool) if PITS else np.zeros_like(wet)
gx = GX0 + np.arange(GW) * CELL; gn = GN0 + np.arange(GH) * CELL
def nodes(dtm):
    """The height grid's nodes off a 10 m ground model [row=north, col=east]."""
    dtm = dtm.copy(); dtm[pier_r & (dtm < 2.2)] = 2.6
    idx = ndimage.distance_transform_edt(wet, return_distances=False, return_indices=True)
    land10 = ndimage.gaussian_filter(dtm[idx[0], idx[1]], 0.9)
    floor_ = np.max([np.where(rasterize([(g, 1)], out_shape=dtm.shape, transform=T10, dtype='u1') > 0, -1e3 if l is None else l + .5, -1e3) for g, l in PITS], 0) if PITS else dtm
    land10 = np.where(deep, np.maximum(ndimage.gaussian_filter(dtm, 0.6), floor_), np.maximum(land10, 1.15))   # land stands clear of the sea, which the app draws under all of it, but in a pit known to go deeper
    return ndimage.map_coordinates(land10, np.meshgrid((N_END - gn) / 10 - .5, (gx - GX0) / 10 - .5, indexing='ij'), order=1, mode='nearest').astype('f4')
HG = nodes(dtm)
# which water the tide reaches is told by how low its banks are (2.2 m) on the ground model that rule was set on, not on a survey's truer and higher ones
TIDE = nodes(np.load(GEO + '/ras/dtm10f.npy')) if os.path.exists(GEO + '/ras/dtm10s.npy') else HG
for area_, level_, _ in getattr(C, 'RAISED', None) or []:   # a deck the ground model looks beneath: its nodes come up to it
    jj, ii = np.nonzero(shapely.contains_xy(area_, *np.meshgrid(gx, gn))); HG[jj, ii] = np.maximum(HG[jj, ii], level_(gx[ii], gn[jj])) if len(jj) else HG[jj, ii]
HG = np.round(HG * Q) / Q
LOWG = ndimage.minimum_filter(ndimage.gaussian_filter(HG, 1), 13); LOWG = ndimage.gaussian_filter(LOWG, 4)
log('height grid', HG.shape, HG.min(), HG.max())
def bil(G, x, n):
    fx = np.clip((np.asarray(x) - GX0) / CELL, 0, GW - 1.001); fn = np.clip((np.asarray(n) - GN0) / CELL, 0, GH - 1.001)
    i, j = fx.astype(int), fn.astype(int); a, b = fx - i, fn - j
    return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b
STEEP, PORTALS = [], []   # the cuttings' walls, and those at the ends of the streets carried over them
FINE = LIDS = None   # the ground's finer cells along railways' cuttings, found once the railways are read, and the streets carried over them
def height(x, n): return cuttings.height(HG, FINE, CELL, GX0, GN0, x, n)   # the ground as drawn: flat triangles, not bil's curved cells
FLOORS = [(area_, floor_) for area_, _, floor_ in getattr(C, 'RAISED', None) or [] if floor_]
def stand(x, n):
    """What a thing at (x, n) stands on: the ground as drawn, or the floor of a raised deck, which follows its own slopes."""
    h = height(x, n)
    for area_, floor_ in FLOORS:
        on = shapely.contains_xy(area_, x, n)
        if on.any(): h = np.array(h); h[on] = floor_(x[on], n[on])
    return h
HG4 = HG[::4, ::4]   # the far tiles' 125 m grid, on every fourth node (GX0, GN0 are whole kilometres)
def far_height(x, n): return tri(HG4, CELL * 4, GX0, GN0, x, n)
# LiDAR height above ground, if the city has it; without it every cell reads as no data
HAS_HAG = os.path.exists(GEO + '/ras/hag2.npy')
HAG = np.load(GEO + '/ras/hag2.npy', mmap_mode='r') if HAS_HAG else np.full((1, 1), 65535, 'u2')
def hag_at(x, n):
    c = np.clip(((np.asarray(x) - GX0) / 2).astype(int), 0, HAG.shape[1] - 1); r = np.clip(((N_END - np.asarray(n)) / 2).astype(int), 0, HAG.shape[0] - 1)
    v = HAG[r, c].astype('f4') / 10; return np.where(v > 6000, np.nan, v)

# water levels
def tide(x, n): return tri(TIDE, CELL, GX0, GN0, x, n)
def water_level(g, height=height):
    b = shapely.get_coordinates(g.exterior if g.geom_type == 'Polygon' else g.geoms[0].exterior); h = height(b[:, 0], b[:, 1]) if len(b) else np.array([2.])
    p10, p60 = np.percentile(h, [8, 60]); return float(p10), float(p60)
# a city may name tidal water the coastline leaves inland (a harbour behind its heads)
TIDAL = getattr(C, 'tidal', lambda n, td: False)
W_ITEMS = []
for g, n, td in inland:
    for p in shapely.get_parts(g):
        lo, hi = water_level(p); tidal = False
        if water_level(p, tide)[0] < 2.2 and p.area > 3000 and p.distance(big_ocean) < 12: tidal = p.intersection(big_ocean.buffer(12) if False else p.buffer(0)).area > 0 and p.buffer(8).intersection(big_ocean).area > 20
        lvl = None if (hi - lo > 5 and p.area > 60000) else lo - 0.5
        W_ITEMS.append((p, lvl, tidal or TIDAL(n, td), n))
# a city may also take as sea the low water that joins it, piece by piece: OpenStreetMap maps some rivers' tidal reaches as
# unnamed sections, of which only the mouth touches the coastline. Water the city's rules call fresh does not carry it on.
if getattr(C, 'TIDAL_JOINED', False):
    jt = STRtree([w[0] for w in W_ITEMS]); front = [i for i, w in enumerate(W_ITEMS) if w[2] and not C.fresh(w[3])]; seen = set(front)
    while front:
        nxt = []
        for i in front:
            for k in jt.query(W_ITEMS[i][0].buffer(6), predicate='intersects'):
                if k not in seen and not C.fresh(W_ITEMS[k][3]) and water_level(W_ITEMS[k][0], tide)[0] < 2.2: seen.add(k); nxt.append(k)
        front = nxt
    log('tidal by joining the sea', len(seen) - sum(1 for w in W_ITEMS if w[2]))
    W_ITEMS = [(p, lvl, tidal or i in seen, n) for i, (p, lvl, tidal, n) in enumerate(W_ITEMS)]
names = [w[3] for w in W_ITEMS if w[2]]; log('tidal inland polys', len(names), [x for x in names if x][:20])
# water the city's rules call fresh is never tidal; held water (a dammed basin) keeps its level
W_ITEMS = [(p, (C.WATER_LEVELS[n] if n in C.WATER_LEVELS and height(*p.representative_point().coords[0]) < 6 else lvl), tidal and not C.fresh(n), n) for p, lvl, tidal, n in W_ITEMS]
if PITS: W_ITEMS = [(p, next((l for g, l in PITS if l is not None and p.area > 5000 and g.contains(p.representative_point())), lvl), tidal, n) for p, lvl, tidal, n in W_ITEMS]
wt_geo = [w[0] for w in W_ITEMS]
ocean_parts = [p for g in ocean for p in shapely.get_parts(g)]
wt_tree, oc_tree, pier_tree = STRtree(wt_geo), STRtree(ocean_parts), STRtree(piers)
area_order = ['residential', 'commercial', 'industrial', 'campus', 'aerodrome', 'railyard', 'cemetery', 'reserve', 'park', 'golf', 'wetland', 'wood', 'scrub', 'grass', 'beach', 'rock', 'construction', 'parking', 'apron', 'plaza', 'track', 'pitch', 'playground', 'pool']
AREAS = sorted([(p, c) for g, c, n, s in L['area'] for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > 20], key=lambda a: (area_order.index(a[1]), -a[0].area))
ar_tree = STRtree([a[0] for a in AREAS])
log('areas', len(AREAS))

# ------------------------------------------------------------------ roads
from roadwidth import WIDTH, DEFL, lanes, width_tag, carriageway   # the carriageway's width, shared with shapes.py
def key(c): return (round(c[0] * 4), round(c[1] * 4))
ROADS = []; JROADS = []; CROSS_DIR = {}
for g, c, link, br, tn, ly, name, ln, ow, svc, ref, sw, hw, ms, _tl, *more in L['road']:
    x = more[0] if more else {}
    if c == 8 and x.get('footway') == 'crossing':   # which way a footway crosses the road, at each of its nodes
        e = shapely.get_coordinates(g); u = e[-1] - e[0]; nu = math.hypot(*u)
        if nu > 0.5: CROSS_DIR.update({key(q): u / nu for q in e})
    if tn: continue
    w, one, n = carriageway(c, link, ln, ow, svc, hw, x)
    mat = {0: 'highway', 1: 'highway', 2: 'avenue', 3: 'avenue', 4: 'street', 5: 'street', 6: 'service', 7: 'plaza', 8: 'footpath', 9: 'footpath'}[c]
    if hw == 'busway': mat = 'busway'
    try: lyr = int(float(ly))
    except Exception: lyr = 0
    if hw == 'footway' and g.length < 4: continue
    ROADS.append((g, c, MAT[mat], w, br, lyr, one, n, name, link))
    # junctions join carriageways at ground level; a bridge's deck, a driveway and a car park's aisle are not one of them
    drive = 1 if ow in ('yes', '1', 'true') or (ow != 'no' and (x.get('junction') in ('roundabout', 'circular') or hw == 'motorway')) else -1 if ow == '-1' else 0
    JROADS.append(junctions.Road(g, w, c, drive, n, name, ok=not br and c <= 6 and svc not in ('driveway', 'parking_aisle', 'drive-through')))
rd_tree = STRtree([r[0] for r in ROADS])
RAILS = [(g, k, br, tn, n, s) for g, k, br, tn, ly, n, s, u in L['rail'] if not tn]
def layer(v):
    try: return int(float(v))
    except Exception: return 0
RAIL_LAYER = [layer(ly) for g, k, br, tn, ly, n, s, u in L['rail'] if not tn]
rl_tree = STRtree([r[0] for r in RAILS])
# Railway cuttings and banks drawn finer than the grid, on trial: only with CUTTINGS=1, and a fine ground model in hag/fine*.tif
if os.environ.get('CUTTINGS') == '1' and cuttings.files(GEO + '/hag'):
    # nor any the city raises to a deck or cuts out for a model: the ground model looks beneath Federation Square, to the railway
    _wet = STRtree(ocean_parts + wt_geo + piers + [r[0] for r in getattr(C, 'RAISED', None) or []] + list(getattr(C, 'CUT', None) or []))
    _open = [r[0] for r in RAILS if r[1] not in ('tram', 'light_rail')]; _lids = cuttings.Lids(cuttings.lids(L['rail'])); _t = STRtree(_open + _lids.lines)
    _near = [(r[0], r[3], r[1]) for r in ROADS if not r[4] and r[1] <= 6 and len(_t.query(r[0], predicate='dwithin', distance=90))]
    FINE = cuttings.find(HG, CELL, GX0, GN0, _open + _lids.lines, cuttings.graded(cuttings.sampler(cuttings.files(GEO + '/hag'), inv), _lids, _near, [r[0] for r in RAILS if not r[2] and r[1] not in ('tram', 'light_rail')],
                         [r[0].buffer(4, cap_style='flat') for r in RAILS if r[2] and r[1] not in ('tram', 'light_rail')]),
                         lambda *b: len(_wet.query(box(*b), predicate='intersects')) > 0, Q)
    if FINE is not None:
        STEEP = cuttings.steep(FINE, CELL, GX0, GN0); MAT['mouth'] = len(MAT)
        if _lids.P: LIDS = shapely.union_all(_lids.outer); PORTALS = cuttings.portals(_lids, height, shapely.union_all([g.buffer(w / 2 + .5, cap_style='flat') for g, w, c in _near]))
    log('cells of finer ground', 0 if FINE is None else len(FINE.z), 'streets carried over', len(_lids.P), 'walls', len(STEEP))
def stands_on(c):
    """The ground a building with corners c stands on: the lowest of it, but beside a cutting no more than 3 m under the
    middle one, so a corner mapped over the bank's edge does not take the building down with it (walls go on 4 m below)."""
    h = height(c[:, 0], c[:, 1]); return float(max(h.min(), np.median(h) - 3) if by_cutting(c) else h.min())
def by_cutting(p):
    """Does a line of points stand over finer ground?"""
    return FINE is not None and bool((FINE.cells(np.floor((p[:, 0] - GX0) / CELL), np.floor((p[:, 1] - GN0) / CELL)) >= 0).any())
RUN = [(g, k, (float(w) if w.replace('.', '').isdigit() else (45 if k == 'runway' else 22))) for g, k, r, w in L['runway']]
rn_tree = STRtree([r[0] for r in RUN])
# OpenStreetMap splits a viaduct into ways wherever a tag changes, and now and then leaves a piece of it untagged: a carriageway
# from one bridge's end to another's, with nothing else meeting it but paths. On the ground it pulled both decks down to meet
# it, and the ramp broke in two (in Southbank the ramps between the West Gate Freeway and Power Street, 7 December 2026). Such
# a piece, or a run of them, is part of the deck: up to 120 m, or 250 m when its layer puts it above the ground. A longer one
# is a road between two bridges: Commercial Road in Prahran runs 384 m on the ground between two 10 m ones.
def untagged_decks():
    ends = collections.defaultdict(list)   # node: the roads (i) and the rails (-1 - i) that end there
    for i, r in enumerate(ROADS):
        for c in (r[0].coords[0], r[0].coords[-1]): ends[key(c)].append(i)
    for i, r in enumerate(RAILS):
        for c in (r[0].coords[0], r[0].coords[-1]): ends[key(c)].append(-1 - i)
    deck = lambda k: k >= 0 and ROADS[k][4]
    piece = lambda k: k >= 0 and not ROADS[k][4] and ROADS[k][1] <= 5
    holds = lambda k: (k < 0 and not RAILS[-1 - k][2]) or (k >= 0 and not ROADS[k][4] and ROADS[k][1] <= 7)   # a way on the ground, not a path
    seen, out = set(), []
    for i in range(len(ROADS)):
        if i in seen or not piece(i): continue
        run, ln, at_ends = {i}, ROADS[i][0].length, []
        for e in (0, -1):   # along the run both ways, through nodes where it meets only paths
            j, c = i, ROADS[i][0].coords[e]
            while True:
                at = [k for k in ends[key(c)] if k != j]; nxt = [k for k in at if piece(k)]
                if len(nxt) != 1 or nxt[0] in run or ln > 250 or any(deck(k) or holds(k) for k in at if k != nxt[0]): at_ends.append(at); break
                j = nxt[0]; run.add(j); ln += ROADS[j][0].length; g = ROADS[j][0]; c = g.coords[-1] if key(g.coords[0]) == key(c) else g.coords[0]
        seen |= run
        if ln <= (250 if all(ROADS[k][5] >= 1 for k in run) else 120) and all(any(deck(k) for k in at) and not any(holds(k) for k in at if k not in run) for at in at_ends): out += run
    return out
LIFTED = untagged_decks()
for k in LIFTED: ROADS[k] = ROADS[k][:4] + (True,) + ROADS[k][5:]
log('roads', len(ROADS), 'rails', len(RAILS), 'untagged pieces of decks', len(LIFTED))

# Without LiDAR a deck's height comes from what it crosses, and near the city's listed high crossings from that list
DECKS = [(*(float(v) for v in fwd(lon, lat)), r, z) for lat, lon, r, z in getattr(C, 'DECKS', [])]
# A listed crossing lifts its carriageways and its rails, and a path only if it runs with them somewhere: the walkway and the
# cycleway on the deck, and their ramps. Any other path inside the circle is at the crossing's foot: under the Harbour Bridge
# the Milsons Point wharf gangways and Luna Park's boardwalk and service bridge stood 53 m up on poles. In Sydney's three
# crossings every path on a deck comes within 30 m of a carriageway and no other comes within 48 m (5 December 2026).
DECK_WAYS = STRtree([r[0] for r in ROADS if r[4] and r[1] <= 5] + [r[0] for r in RAILS if r[2]])
def deck_guess(g, p, zg, path=False):
    over = any(ROADS[k][1] <= 6 and not ROADS[k][4] for k in rd_tree.query(g, predicate='crosses')) or any(not RAILS[k][2] for k in rl_tree.query(g, predicate='crosses'))
    wet = len(wt_tree.query(g, predicate='intersects')) + len(oc_tree.query(g, predicate='intersects')) > 0
    h = np.full(len(p), 6.5 if over else 5.0 if wet else min(6.5, 0.1 * g.length))
    if path and not len(DECK_WAYS.query(g.buffer(40), predicate='intersects')): return h
    for cx, cn, r, z in DECKS:
        w = np.clip((r - np.hypot(p[:, 0] - cx, p[:, 1] - cn)) / (0.35 * r), 0, 1); h = np.maximum(h, w * (z - zg))
    return h
# bridge deck profiles: LiDAR first returns over decks, median filtered, tied to neighbours
def profile(g, br, path=False):
    ll = g.length; m = max(2, int(math.ceil(ll / 8)) + 1); s = np.linspace(0, ll, m)
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); z = height(p[:, 0], p[:, 1])
    if not br: return s, p, z
    if not HAS_HAG and by_cutting(p):
        # Over a cutting a deck runs from bank to bank, and is raised only where that leaves too little room over what it crosses
        z = np.interp(s, [0, ll], z[[0, -1]]); up = 0.0
        for q in [shapely.intersection(g, a[k][0]) for a, t in ((ROADS, rd_tree), (RAILS, rl_tree)) for k in t.query(g, predicate='crosses') if not (a[k][4] if a is ROADS else a[k][2]) and (a is RAILS or a[k][1] <= 6)]:
            for c in shapely.get_coordinates(q): up = max(up, float(height(*c)) + 5.5 - float(np.interp(g.project(shapely.Point(c)), s, z)))
        return s, p, z + up
    if not HAS_HAG: return s, p, z + deck_guess(g, p, z, path)
    d = (p[min(1, m - 1)] - p[0]) if m < 3 else np.gradient(p, axis=0); d = np.broadcast_to(d, p.shape); nn = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    o = np.column_stack([-d[:, 1], d[:, 0]]) / nn
    S = np.stack([hag_at(p[:, 0] + o[:, 0] * k, p[:, 1] + o[:, 1] * k) for k in (-3, -1.5, 0, 1.5, 3)])
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore')
        h = np.nanmedian(S, axis=0)
    h = np.where(np.isfinite(h), h, np.nan)
    if np.isfinite(h).sum() == 0: h[:] = 0
    else:
        bad = ~np.isfinite(h); h[bad] = np.interp(s[bad], s[~bad], h[~bad])
    h = ndimage.median_filter(h, size=9, mode='nearest') if m > 4 else np.full(m, np.median(h))
    h = np.clip(h, 0, 62)
    return s, p, z + h
NODES = collections.defaultdict(list)
BR = [i for i, r in enumerate(ROADS) if r[4]]
BRR = [i for i, r in enumerate(RAILS) if r[2]]
PROF = {}
for tag, idxs, arr in (('r', BR, ROADS), ('t', BRR, RAILS)):
    for i in idxs:
        s, p, z = profile(arr[i][0], True, tag == 'r' and arr[i][1] >= 6); PROF[(tag, i)] = [s, p, z]
        NODES[key(p[0])].append((tag, i, 0)); NODES[key(p[-1])].append((tag, i, -1))
# Guessed, every deck that crosses a road stands 6.5 m up, so where one passes over another by its layer the two met at one
# height and ran into each other. The upper is lifted where they cross to 5.5 m over the lower, easing back at 6 in 100, the
# lowest layers first so a third deck clears the second's lift. A bridge with no layer is on layer 1, as OpenStreetMap reads it.
# Lines that cross at less than 25 degrees are one deck's parts drawn side by side. Paths keep their own guess: BridgeClimb's
# route over the Harbour Bridge's arch is a path on layer 3, and a lift would only stand it 5 m over the deck it crosses.
def heading(g, d):
    a, b = g.interpolate(max(d - 2, 0)), g.interpolate(min(d + 2, g.length)); return math.atan2(b.y - a.y, b.x - a.x)
if not HAS_HAG:
    DK = [(t, i) for t, i in PROF if t == 't' or ROADS[i][1] <= 5]; DG = [(ROADS if t == 'r' else RAILS)[i][0] for t, i in DK]
    DL = [max(1, ROADS[i][5] if t == 'r' else RAIL_LAYER[i]) for t, i in DK]; dtree = STRtree(DG); lifts = 0
    for a in sorted(range(len(DK)), key=lambda a: DL[a]):
        for b in dtree.query(DG[a], predicate='crosses'):
            if DL[b] >= DL[a]: continue
            s, p, z = PROF[DK[a]]; sb, pb, zb = PROF[DK[b]]
            for q in shapely.get_parts(shapely.intersection(DG[a], DG[b])):
                if q.geom_type != 'Point': continue
                da, db = DG[a].project(q), DG[b].project(q); turn = abs(math.sin(heading(DG[a], da) - heading(DG[b], db)))
                if turn < math.sin(math.radians(25)): continue
                need = min(float(np.interp(db, sb, zb)) + 5.5, float(height(q.x, q.y)) + 62)
                PROF[DK[a]][2] = np.maximum(PROF[DK[a]][2], need - 0.06 * np.abs(s - da)); lifts += 1
    log('decks lifted over lower ones', lifts)
PROF0 = {k: v[2] for k, v in PROF.items()}
# reconcile heights at shared nodes; where a bridge meets the ground, meet the ground. A path or a service lane that ends where
# two road decks join does not hold them down: a stair, or a footway drawn to the deck's node.
road_decks = collections.Counter(k for k, ends in NODES.items() for t, i, e in ends if t == 'r' and ROADS[i][1] <= 5)
ground_nodes = set()
for r in ROADS:
    if not r[4]:
        for c in (r[0].coords[0], r[0].coords[-1]):
            if r[1] <= 5 or road_decks[key(c)] < 2: ground_nodes.add(key(c))
for r in RAILS:
    if not r[2]:
        for c in (r[0].coords[0], r[0].coords[-1]): ground_nodes.add(key(c))
# Where decks meet, a measured deck takes the middle of their heights; a guessed one takes the highest, the guess of whichever
# piece crosses something, so a short piece that crosses nothing does not pull a viaduct down to its own 0.1 m a metre.
NH = {}
for k, ends in NODES.items():
    zs = [PROF[(t, i)][2][e] for t, i, e in ends]; x, n = k[0] / 4, k[1] / 4; zg = float(height(x, n))
    NH[k] = zg if (k in ground_nodes) else float(np.median(zs) if HAS_HAG else np.max(zs))
def settle(t, i):
    s, p, _ = PROF[(t, i)]; z = PROF0[(t, i)]
    a, b = NH[key(p[0])], NH[key(p[-1])]; LN = max(s[-1], 1e-6)
    # a guessed deck between two others is no lower than the lower of them: one structure carries on across it
    if not HAS_HAG: zg = height(p[:, 0], p[:, 1]); z = np.maximum(z, zg + min(a - zg[0], b - zg[-1]))
    da, db = a - z[0], b - z[-1]; R = min(LN / 2, 90)
    z = z + da * np.clip(1 - s / R, 0, 1) + db * np.clip(1 - (LN - s) / R, 0, 1)
    if len(z) > 5: z = ndimage.gaussian_filter1d(z, 1.6, mode='nearest'); z[0], z[-1] = a, b
    if len(z) <= 5: z = np.interp(s, [0, LN], [a, b]) if LN < 40 else z
    PROF[(t, i)][2] = z
for k in PROF: settle(*k)
# A ramp may join a road deck at one of the deck's middle nodes rather than at an end, and a rail deck may join another so.
# Settled with nothing but its own guess there the ramp stepped up or down to the deck; it now takes the deck's height at the
# node. Footbridges are left as they were: joined in networks to their stairs and boardwalks, at heights no guess can know.
TEES = collections.defaultdict(set)
for tag, idxs, arr in (('r', [i for i in BR if ROADS[i][1] <= 5], ROADS), ('t', BRR, RAILS)):
    nk = [k for k, ends in NODES.items() if k not in ground_nodes and any(t == tag and (t == 't' or ROADS[i][1] <= 5) for t, i, e in ends)]
    if not nk or not idxs: continue
    pn, pd = STRtree([arr[i][0] for i in idxs]).query(shapely.buffer(shapely.points(np.array(nk) / 4), 0.5), predicate='intersects')
    for a_, b_ in zip(pn, pd):
        k, j = nk[a_], idxs[b_]; g = arr[j][0]
        if any(t == tag and i == j for t, i, e in NODES[k]) or k not in {key(c) for c in g.coords}: continue
        s, p, z = PROF[(tag, j)]; h = float(np.interp(shapely.line_locate_point(g, shapely.points(k[0] / 4, k[1] / 4)), s, z))
        NH[k] = max(NH[k], h) if TEES[k] else h; TEES[k].add((tag, j))
for k in TEES:
    for t, i, e in NODES[k]: settle(t, i)
# A wide bridge is mapped as several ways side by side, each a deck of its own here with its own guess or measure of its
# height, and each draws a slab a little wider than itself under its surface (ground_tile): where one way stood more than a
# few centimetres over its neighbour its slab came up through the neighbour's lanes, in teeth along the Harbour Bridge's
# roadway, up to 0.54 m there. Decks that run side by side within reach of each other's slabs, within 25 degrees and 3 m of
# height (decks one over another stand 5.5 m apart), are one deck and are brought to one height: each point moves toward its
# neighbours' heights beside it, the nearer in height the more, so a ramp peeling away lets go smoothly. A path's deck follows
# the road or railway beside it within 1.2 m and does not move it: a stair climbing beside a viaduct should neither bend far
# to it nor drag it down. Then every way's ends are put back on what they join.
def level_decks():
    keys = list(PROF); G = [(ROADS if t == 'r' else RAILS)[i][0] for t, i in keys]; W = [ROADS[i][3] if t == 'r' else 3.6 for t, i in keys]
    if not keys: return 0
    tree = STRtree(G); links = []; Z = [np.array(PROF[k][2], float) for k in keys]; path = [t == 'r' and ROADS[i][1] >= 6 for t, i in keys]
    def turn(pts): d = np.gradient(pts, axis=0) if len(pts) > 2 else np.broadcast_to(pts[-1] - pts[0], pts.shape); return np.arctan2(d[:, 1], d[:, 0])
    for a, ka in enumerate(keys):
        sa, pa, _ = PROF[ka]; ha = turn(np.asarray(pa)); P = shapely.points(pa)
        for b in tree.query(G[a].buffer(W[a] / 2 + 16)):
            if b == a or (path[b] and not path[a]): continue
            sb, pb, _ = PROF[keys[b]]; reach = (W[a] + W[b]) / 2 + 3; d = shapely.distance(P, G[b]); m = d < reach
            if not m.any(): continue
            at = shapely.line_locate_point(G[b], P[m]); q0 = shapely.get_coordinates(shapely.line_interpolate_point(G[b], np.maximum(at - 1, 0)))
            q1 = shapely.get_coordinates(shapely.line_interpolate_point(G[b], np.minimum(at + 1, G[b].length))); hb = np.arctan2(q1[:, 1] - q0[:, 1], q1[:, 0] - q0[:, 0])
            ok = (np.abs(np.sin(ha[m] - hb)) < math.sin(math.radians(25))) & (at > 0.01) & (at < G[b].length - 0.01); i = np.where(m)[0][ok]
            if len(i): links.append((a, b, i, at[ok], np.asarray(sb), 1.2 if path[a] else 3.0))
    if not links: return 0
    for _ in range(30):
        num = [z.copy() for z in Z]; den = [np.ones(len(z)) for z in Z]
        for a, b, i, at, sb, band in links:
            zb = np.interp(at, sb, Z[b]); w = np.clip(1 - np.abs(zb - Z[a][i]) / band, 0, 1); np.add.at(num[a], i, w * zb); np.add.at(den[a], i, w)
        Z = [n_ / d_ for n_, d_ in zip(num, den)]
    # the ends: on the ground where they meet it, on a deck where they tee into one, else at the middle of what meets there
    at_ = {k: n for n, k in enumerate(keys)}; end = {}
    for k, ends in NODES.items():
        if k in ground_nodes: end[k] = NH[k]
        elif TEES.get(k): end[k] = max(float(np.interp(shapely.line_locate_point(G[at_[d]], shapely.points(k[0] / 4, k[1] / 4)), PROF[d][0], Z[at_[d]])) for d in TEES[k])
        else: end[k] = float(np.mean([Z[at_[(t, i)]][e] for t, i, e in ends]))
    moved = 0
    for n, k in enumerate(keys):
        s_, p_, z0 = PROF[k]; z = Z[n]; LN = max(s_[-1], 1e-6); R = min(LN / 2, 90); da, db = end[key(p_[0])] - z[0], end[key(p_[-1])] - z[-1]
        z = z + da * np.clip(1 - s_ / R, 0, 1) + db * np.clip(1 - (LN - s_) / R, 0, 1); moved += int(np.abs(z - z0).max() > 0.05); PROF[k][2] = z
    return moved
log('bridges', len(BR), len(BRR), 'ramps that join a deck between its ends', len(TEES), 'decks levelled with those beside them', level_decks())
# Decks whose heights the city's rules know better than a guess: deck_level(way, class, points, heights so far, ground there)
# gives them, or None to leave the deck be. HAND_DRAWN names the ways a hand-built model draws: riders keep to their heights,
# but no deck is laid for them here.
WAY = {id(m[0]): m[-1][0] for m in L['road'] if isinstance(m[-1], tuple)}
HAND_DRAWN = getattr(C, 'HAND_DRAWN', set()); OVER_ROAD = getattr(C, 'OVER_ROAD', set())
# open ground a city's rules keep the bake's own trees off (cities/__init__.py CLEAR); none, and nothing here changes
CLEAR = [g for g in (C.CLEAR() if hasattr(C, 'CLEAR') else []) if not g.is_empty]
if hasattr(C, 'deck_level'):
    known = 0
    for (tag, i), pr in PROF.items():
        g, cl = (ROADS[i][0], ROADS[i][1]) if tag == 'r' else (RAILS[i][0], None)
        z = C.deck_level(WAY.get(id(g)) if tag == 'r' else None, cl, pr[1], pr[2], height(pr[1][:, 0], pr[1][:, 1]))
        if z is not None: pr[2] = z; known += 1
    log('decks at heights the city gives', known)
# Decks a model carries: the bake lays the road and footways on them, and leaves the parapets, girders and piers to the model.
CARRIED = {k for k, pr in PROF.items() if C.carried(pr[1]) is not None} if hasattr(C, 'carried') else set()
# Where those bridges' roads run on past their ends above the ground as drawn: (area, whether a line there is on it, its height
# given the ground's). What is laid there is a deck, in the structure section, so all that travels on it keeps to it.
APPROACHES = C.approaches() if hasattr(C, 'approaches') else []
if CARRIED or APPROACHES: log('decks on models', len(CARRIED), 'approaches', len(APPROACHES))
# Where decks overlap at one height each place is given to one of them (decks.py)
SKIRT = 1.3   # metres from a road's or a railway's slab down to its underside
def deck_widths(k):
    """A deck's surface and slab widths, and whether the slab is its footways."""
    if k[0] == 't': return 3.6, 4.4, False
    _, cl, _, w, *_ = ROADS[k[1]]; sw = cl in (2, 3, 4, 5); return w, w + (3.0 if sw else 0.8), sw
is_path = lambda k: k[0] == 'r' and ROADS[k[1]][1] >= 6
DECKS_CUT = decks.Decks([(k, np.asarray(pr[1])[:, :2], pr[2], *deck_widths(k)[:2], 0 if k[0] == 't' else 1e4 * (1 + is_path(k)) - ROADS[k[1]][3])
                         for k, pr in PROF.items() if k[0] == 't' or WAY.get(id(ROADS[k[1]][0])) not in HAND_DRAWN])

# junctions (junctions.py), worked out once for the city: their surfaces, how far back each road is cut, and the painted lines
JN = junctions.build(JROADS, L.get('sign', []), CROSS_DIR)
# junctions someone has traced from a photograph (traced.py) take the place of the bake's own there
TRACES = traced.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traces', _geo.CITY_ID), fwd)
traced.apply(JN, JROADS, TRACES, skip={k for k, r in enumerate(ROADS) if r[4]})
TRACED = shapely.union_all(JN.traced) if JN.traced else None
# lines a city paints along a way: way -> (width, pattern, metres to its left), as a cycle path's centre line
for m in L['road']:
    for w_, pat_, off_ in getattr(C, 'PAINTED_WAYS', {}).get(m[-1][0], []):
        g_ = shapely.offset_curve(m[0], off_) if off_ else m[0]; JN.paint.append((shapely.get_coordinates(g_)[:, :2], w_, pat_, 8))
jn_tree = STRtree([g for g, _ in JN.polys])
jp_tree = STRtree([shapely.points((p[0] + p[-1]) / 2) for p, _, _, _ in JN.paint])
JMAT = {0: 'highway', 1: 'highway', 2: 'avenue', 3: 'avenue', 4: 'street', 5: 'street', 6: 'service'}
log('junctions', dict(JN.stats), 'surfaces', len(JN.polys), 'painted lines', len(JN.paint))
if 'sign' not in L: log('the layers have no signs or crossings: delete osm/layers.pkl to extract them again')
def drawn(k):
    """Road k as it is drawn: (from, to, plain, flags) in metres along it, the junctions' cuts taken out, plain where no lines
    go, and flags where its edge line breaks (junctions.EDGE_LEFT, EDGE_RIGHT)."""
    n = ROADS[k][0].length; cut = JN.cut.get(k, []); plain = JN.plain.get(k, []); edge = JN.edge.get(k, [])
    if not cut and not plain and not edge: return [(0.0, n, False, 0)]
    keep, at = [], 0.0
    for a, b in cut:
        if a > at: keep.append((at, min(a, n)))
        at = max(at, b)
    if at < n: keep.append((at, n))
    out = []
    for a, b in keep:
        cuts = sorted({a, b} | {x for p in plain for x in p if a < x < b} | {x for e in edge for x in e[:2] if a < x < b})
        for x0, x1 in zip(cuts, cuts[1:]):
            mid = (x0 + x1) / 2
            if x1 - x0 > 0.05: out.append((x0, x1, any(p0 <= mid <= p1 for p0, p1 in plain), functools.reduce(lambda f, e: f | (e[2] if e[0] <= mid <= e[1] else 0), edge, 0)))
    return out

# ------------------------------------------------------------------ mesh helpers
class Mesh:
    def __init__(s): s.v = []; s.a = []; s.i = []; s.n = 0
    def add(s, xyz, attr, idx):
        s.v.append(xyz); s.a.append(attr); s.i.append(np.asarray(idx, 'i8').reshape(-1) + s.n); s.n += len(xyz)
    def arrays(s, ox, on):
        if not s.n: return None
        v = np.concatenate(s.v); a = np.concatenate(s.a); i = np.concatenate(s.i).astype('u4')
        p = np.empty((len(v), 4), 'i2'); p[:, 0] = np.clip(np.round((v[:, 0] - ox) * Q), -32767, 32767); p[:, 1] = np.clip(np.round(v[:, 2] * Q), -32767, 32767)
        p[:, 2] = np.clip(np.round(-(v[:, 1] - on) * Q), -32767, 32767); p[:, 3] = np.clip(v[:, 3], -32767, 32767)
        return p, a.astype('u1'), i
    def lay(s, cell, zf, up=True):
        """Lay the whole mesh in the drawn ground's planes (conform.py): cut on its cells' edges and diagonals, heights from zf."""
        if not s.n: return s
        V, A, I = conform(np.concatenate(s.v), np.concatenate(s.a), np.concatenate(s.i), cell, GX0, GN0, zf, Q, up, fine=FINE if cell == CELL else None)
        s.v, s.a, s.i, s.n = [V], [A], [I], len(V); return s
    def take(s, o):
        if o.n: s.add(np.concatenate(o.v), np.concatenate(o.a), np.concatenate(o.i))
        return s
def write(path, head, secs):
    """secs: name -> ndarray. 4-byte aligned."""
    body = b''; tab = {}
    for k, a in secs.items():
        if a is None: continue
        b = np.ascontiguousarray(a).tobytes(); tab[k] = [len(body), a.size, a.dtype.str[1:], int(a.shape[-1]) if a.ndim > 1 else 1]; body += b + b'\0' * (-len(b) % 4)
    h = json.dumps({**head, 's': tab}, separators=(',', ':'), ensure_ascii=True).encode(); h += b' ' * (-len(h) % 4)
    d = struct.pack('<4sI', b'LBT1', len(h)) + h + body
    with open(path + '.gz', 'wb') as f: f.write(gzip.compress(d, 6))
def secs(prefix, mesh, ox, on):
    r = mesh.arrays(ox, on)
    if r is None: return {}
    p, a, i = r
    if len(p) < 65536: i = i.astype('u2')
    return {prefix + 'p': p, prefix + 'a': a, prefix + 'i': i}
def tri_poly(p):
    ext = np.asarray(p.exterior.coords)[:-1, :2]; rings = [ext] + [np.asarray(r.coords)[:-1, :2] for r in p.interiors]
    v = np.concatenate(rings); e = np.cumsum([len(r) for r in rings]).astype('u4')
    return v, earcut.triangulate_float64(v, e).reshape(-1, 3)
def polys(g):
    if g is None or g.is_empty: return
    for p in shapely.get_parts(g):
        if p.geom_type == 'Polygon' and p.area > 0.05: yield p
        elif p.geom_type == 'GeometryCollection': yield from polys(p)
def grid_cells(x0, n0, size, k):
    s = size / k; i, j = np.meshgrid(np.arange(k), np.arange(k)); i, j = i.ravel(), j.ravel()
    return shapely.box(x0 + i * s, n0 + j * s, x0 + (i + 1) * s, n0 + (j + 1) * s)
def drape(mesh, g, cells, ctree, mat, hf, rnd=0, parts=None):
    """Triangulate polygon g over terrain cells. parts: a mesh for the cells g only partly covers, to lay on the ground apart
    from the whole cells, which are the ground's own triangles already."""
    for p in polys(g):
        hit = ctree.query(p, predicate='intersects')
        if not len(hit): continue
        shapely.prepare(p)
        full = shapely.contains_properly(p, cells[hit])
        if FINE is not None and parts is not None and len(hit):   # a whole cell of finer ground is laid, and so cut, like a part of one
            b = shapely.bounds(cells[hit]); full &= ~((b[:, 2] - b[:, 0] < CELL + 1) & (FINE.cells(np.floor((b[:, 0] + b[:, 2]) / 2 / CELL - GX0 / CELL), np.floor((b[:, 1] + b[:, 3]) / 2 / CELL - GN0 / CELL)) >= 0))
        for c in hit[full]:
            v = shapely.get_coordinates(cells[c])[:4]; z = hf(v[:, 0], v[:, 1])
            mesh.add(np.column_stack([v, z, np.zeros(4)]), np.tile([mat, 128, 0, rnd], (4, 1)), [0, 1, 2, 0, 2, 3])
        for q in shapely.intersection(p, cells[hit[~full]]):
            for r in polys(q):
                try: v, t = tri_poly(r)
                except Exception: continue
                if not len(t): continue
                # earcut may emit either winding; force CCW seen from above
                A = v[t]; cr = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0])
                t = np.where((cr < 0)[:, None], t[:, ::-1], t)
                (mesh if parts is None else parts).add(np.column_stack([v, hf(v[:, 0], v[:, 1]), np.zeros(len(v))]), np.tile([mat, 128, 0, rnd], (len(v), 1)), t)
def densify(c, step):
    d = np.hypot(*np.diff(c, axis=0).T); n = np.maximum(1, np.ceil(d / step).astype(int)); out = [c[0]]
    for k in range(len(d)):
        for j in range(1, n[k] + 1): out.append(c[k] + (c[k + 1] - c[k]) * (j / n[k]))
    return np.asarray(out)
def ribbon(mesh, c, w, mat, z, info=0, cap=True, along0=0.0, plain=False):
    """c: (k,2) centreline, z: (k,) heights. across stored 0..255, along in 1/4 m. cap: round ends, both or (start, end).
    plain: no lines and no cars painted on it (its width is stored as 0, which the ground shader reads as plain)."""
    if len(c) < 2: return
    d = np.diff(c, axis=0); ln = np.hypot(d[:, 0], d[:, 1]); ok = ln > 0.02
    if not ok.all():
        keep = np.concatenate([[True], ok]); c, z = c[keep], z[keep]
        if len(c) < 2: return
        d = np.diff(c, axis=0); ln = np.hypot(d[:, 0], d[:, 1])
    u = d / ln[:, None]; hw = w / 2
    l, r = decks.sides(c, w); s = along0 + np.concatenate([[0], np.cumsum(ln)]); sv = np.mod(s, 8000) * 4
    if s[-1] - s[0] < 8000 and sv[-1] < sv[0]: sv = s * 4 - (s[0] // 8000) * 32000
    N = len(c); w8 = 0 if plain else min(255, int(round(w * 4))); caps = cap if isinstance(cap, tuple) else (cap, cap)
    v = np.empty((2 * N, 4)); v[0::2, :2] = l; v[1::2, :2] = r; v[0::2, 2] = v[1::2, 2] = z; v[0::2, 3] = v[1::2, 3] = sv
    at = np.empty((2 * N, 4)); at[:] = [mat, 0, w8, info]; at[0::2, 1] = 0; at[1::2, 1] = 255
    i = np.arange(N - 1) * 2; idx = np.column_stack([i + 1, i + 3, i, i, i + 3, i + 2])
    mesh.add(v, at, idx)
    if caps[0] or caps[1]:
        for e, sg in ((0, -1), (N - 1, 1)):
            if not caps[0 if e == 0 else 1]: continue
            dirv = u[0 if e == 0 else -1] * sg; nv = np.array([-dirv[1], dirv[0]]); th = np.linspace(0, math.pi, 5)
            pts = c[e] + hw * (np.outer(np.cos(th), nv) * -1 + np.outer(np.sin(th), dirv)); V = np.column_stack([pts, np.full(5, z[e]), np.full(5, sv[e])])
            ac = np.tile([mat, 128, w8, info], (5, 1)); ac[:, 1] = np.clip(127.5 - 127.5 * np.cos(th) * 1, 0, 255)
            mesh.add(V, ac, [0, 1, 2, 0, 2, 3, 0, 3, 4])
def deck_edges(mesh, k, c, w, z, skirt, parapet):
    """A deck's sides, with a parapet 0.75 m high where nothing carries on beyond them (decks.py), and its underside."""
    ok = np.concatenate([[True], np.hypot(*np.diff(c, axis=0).T) > 0.02]); c, z = c[ok], z[ok]
    if len(c) < 2: return
    l, r = decks.sides(c, w); N = len(c); att = lambda n: np.tile([MAT['deckside'], 128, 0, 0], (n, 1)); solid = (lambda o: True) if is_path(k) else (lambda o: not is_path(o))
    for side, sg in ((l, 1), (r, -1)):
        for q, h, wall in DECKS_CUT.edge(k, side, z - decks.SLAB, solid):
            h = h + decks.SLAB; top = h + (0.75 if parapet and wall else 0)
            mesh.add(np.column_stack([np.repeat(q, 2, 0), np.column_stack([top, h - skirt]).reshape(-1), np.zeros(4)]), att(4), [0, 1, 2, 1, 3, 2] if sg > 0 else [0, 2, 1, 1, 2, 3])
    V = np.empty((2 * N, 4)); V[0::2, :2] = l; V[1::2, :2] = r; V[0::2, 2] = V[1::2, 2] = z - skirt; V[:, 3] = 0; i = np.arange(N - 1) * 2
    mesh.add(V, att(2 * N), np.column_stack([i, i + 3, i + 1, i, i + 2, i + 3]))
def clip_lines(g, bx):
    r = shapely.intersection(g, bx)
    for p in shapely.get_parts(r):
        if p.geom_type == 'LineString' and p.length > 0.1: yield p
        elif p.geom_type in ('MultiLineString', 'GeometryCollection'): yield from clip_lines(p, bx)
def lay_line(ov_, ap, bx, c, w, mat, info=0, cap=True, along0=0.0, plain=False, lay=0):
    """A ribbon on the ground, and where its line runs up a bridge's approach (ap: APPROACHES with four meshes each), on that
    instead. lay: 0 to 3, what lies over what there."""
    rest = [(c, along0, cap if isinstance(cap, tuple) else (cap, cap))]
    for a, on, hf, ms in ap:
        left = []
        for q, s0, cp in rest:
            g = LineString(q)
            if not a.intersects(g) or not on(q): left.append((q, s0, cp)); continue
            for h, up in ((shapely.intersection(g, a), True), (shapely.difference(g, a), False)):
                for p in clip_lines(h, bx.buffer(0.01)):
                    k = shapely.get_coordinates(p)[:, :2]; s = float(g.project(shapely.Point(k[0]))); cs = (cp[0] and s < .05, cp[1] and s + p.length > g.length - .05)
                    if up: ribbon(ms[lay], k, w, mat, height(k[:, 0], k[:, 1]), info, cs, s0 + s, plain=plain)
                    else: left.append((k, s0 + s, cs))
        rest = left
    for q, s0, cp in rest: ribbon(ov_, q, w, mat, height(q[:, 0], q[:, 1]), info, cp, s0, plain=plain)


CUT = shapely.union_all(C.CUT) if getattr(C, 'CUT', None) else None   # ground a hand-built model draws in its place, at its own level
def land_water(bx, simp=0):
    """The box's land, sea, inland water, its inland waters apart and its piers; simp: the waters simplified to that many metres.
    They are simplified past the box's edge and cut to it afterwards. Simplified after the cut, the sea lost its corner where
    a shore meets the edge and drew back from the edge by centimetres, and the hair of land left there got a seawall: an
    upright sheet in open water (one stood 970 m along a far tile's edge west of the Harbour Bridge)."""
    cut = bx.buffer(4 * simp, join_style='mitre') if simp else bx
    oc = [shapely.intersection(ocean_parts[k], cut) for k in oc_tree.query(cut, predicate='intersects')]
    wt, tid, inl = [], [], []
    for k in wt_tree.query(cut, predicate='intersects'):
        q = shapely.intersection(wt_geo[k], bx); qc = shapely.intersection(wt_geo[k], cut) if simp else q
        if W_ITEMS[k][2]: oc.append(qc)
        else: inl.append(qc)
        if not q.is_empty: (tid if W_ITEMS[k][2] else wt).append((q, k))
    oc = shapely.union_all(oc or [Polygon()]); inl = shapely.union_all(inl or [Polygon()])
    pr = shapely.union_all([shapely.intersection(piers[k], bx) for k in pier_tree.query(bx, predicate='intersects')] or [Polygon()])
    if simp:
        oc, inl = oc.simplify(simp), inl.simplify(simp); oc = oc if oc.is_valid else oc.buffer(0); inl = inl if inl.is_valid else inl.buffer(0)
        oc, inl = shapely.intersection(oc, bx), shapely.intersection(inl, bx)
    land = bx.difference(oc).difference(inl)
    if not simp and CUT is not None: land, pr = land.difference(CUT), pr.difference(CUT)
    return land, oc, inl, wt, pr
def pit_floor(p):
    """A metre under the lake in a pit (PITS) at each point, for its banks to reach; far above any bank elsewhere."""
    z = np.full(len(p), 1e4)
    for g, l in PITS:
        if l is not None: z[shapely.contains_xy(g, p[:, 0], p[:, 1])] = l - 1
    return z
def skirt_edges(mesh, g, bx, hf, depth, mat, cell=0):
    """Vertical faces along every shore edge that is not a tile edge."""
    x0, n0, x1, n1 = bx.bounds
    for p in polys(g):
        for r in [p.exterior] + list(p.interiors):
            c = np.asarray(shapely.geometry.polygon.orient(Polygon(r)).exterior.coords)[:, :2]
            if r is not p.exterior: c = c[::-1]
            if cell: c = split_line(c, cell, GX0, GN0)
            m = (c[1:] + c[:-1]) / 2; e = 0.02
            on = (abs(m[:, 0] - x0) < e) | (abs(m[:, 0] - x1) < e) | (abs(m[:, 1] - n0) < e) | (abs(m[:, 1] - n1) < e)
            k = np.where(~on)[0]
            if not len(k): continue
            a, b = c[k], c[k + 1]; za, zb = hf(a[:, 0], a[:, 1]), hf(b[:, 0], b[:, 1]); n = len(k); V = np.empty((4 * n, 4)); V[:, 3] = 0
            fa, fb = np.minimum(za - depth, pit_floor(a)), np.minimum(zb - depth, pit_floor(b))
            V[0::4] = np.column_stack([a, za, 0 * za]); V[1::4] = np.column_stack([b, zb, 0 * zb]); V[2::4] = np.column_stack([a, fa, 0 * za]); V[3::4] = np.column_stack([b, fb, 0 * zb])
            o = np.arange(n) * 4; mesh.add(V, np.tile([mat, 128, 0, 0], (4 * n, 1)), np.column_stack([o, o + 2, o + 1, o + 1, o + 2, o + 3]))
def coarse(g):  # height function for the far LOD, sampled on 125 m nodes so neighbours agree
    return lambda x, n: height(x, n)

def ground_tile(tx, ty):
    x0, n0 = tx * TILE, ty * TILE; bx = box(x0, n0, x0 + TILE, n0 + TILE)
    if not bx.intersects(LIMIT): return None
    land, oc, inl, wt, pr = land_water(bx)
    hasland = not land.is_empty and land.area > 1 or pr.area > 1
    if not hasland and inl.area < 1: return None
    cells = grid_cells(x0, n0, TILE, 32); ct = STRtree(cells)
    base, ov_, st, wa = Mesh(), Mesh(), Mesh(), Mesh()
    AP = [(a, on, hf, [Mesh() for _ in range(4)]) for a, on, hf in APPROACHES if a.intersects(bx)]
    laid = functools.partial(lay_line, ov_, AP, bx)
    shore = Mesh(); drape(base, land, cells, ct, MAT['land'], height, parts=shore); base.take(shore.lay(CELL, height, up=False))
    skirt_edges(base, land, bx, height, 7, MAT['seawall'], CELL)
    po = pr.difference(land).buffer(0)
    pz = lambda x, n: np.maximum(height(x, n), 2.5)
    if not po.is_empty: pm = Mesh(); drape(pm, po, cells, ct, MAT['pier'], pz); base.take(pm.lay(CELL, pz, up=False)); skirt_edges(base, po, bx, pz, 1.6, MAT['pier'], CELL)
    for q, k in wt:
        lvl = W_ITEMS[k][1]; hf = (lambda x, n, l=lvl: np.full(np.shape(x), l)) if lvl is not None else (lambda x, n: np.maximum(bil(LOWG, x, n) - 0.4, 0.75))
        drape(wa, q.buffer(0), cells, ct, MAT['water'], hf)
    # overlays, painter's order
    seen_land = land if land.area < TILE * TILE - 1 else None
    byc = collections.defaultdict(list)
    for k in ar_tree.query(bx, predicate='intersects'): byc[AREAS[k][1]].append(k)
    for c in area_order:
        for k in sorted(byc.get(c, [])):
            q = shapely.intersection(AREAS[k][0], bx)
            if seen_land is not None and not q.is_empty: q = shapely.intersection(q, seen_land)
            drape(ov_, q, cells, ct, MAT[c], height, rnd=k % 256)
    for g in STEEP:
        if g.intersects(bx): drape(ov_, shapely.intersection(g, bx), cells, ct, MAT['seawall'], height)
    rk = [k for k in rd_tree.query(bx.buffer(20), predicate='intersects')]
    surf = sorted([k for k in rk if not ROADS[k][4]], key=lambda k: (-ROADS[k][1], k))
    def pieces(k, whole=False):
        """Road k's pieces in this tile: (centreline, metres along the road where it starts, caps, plain)."""
        g = ROADS[k][0]
        for a, b, plain, flags in ([(0.0, g.length, False, 0)] if whole else drawn(k)):
            sub = g if a <= 0 and b >= g.length else substring(g, a, b)
            if CUT is not None and sub.intersects(CUT): sub = sub.difference(CUT)
            for p in clip_lines(sub, bx.buffer(0.01)):
                c = shapely.get_coordinates(p)[:, :2]   # no need to add corners for the ground's sake: lay cuts it on the ground's triangles
                if len(c) < 2: continue
                s0 = float(shapely.line_locate_point(g, shapely.points(c[0]))); s1 = float(shapely.line_locate_point(g, shapely.points(c[-1])))
                # a round end where the road ends or the tile cuts it, a square one where a junction cuts it back
                yield c, s0, (a <= 0 or abs(s0 - a) > 0.02, b >= g.length or abs(s1 - b) > 0.02), plain, flags
    for k in surf:   # sidewalk casings under everything, whole through the junctions, whose corners they make
        _, cl, mat, w, _, _, one, nl, _, link = ROADS[k]
        if cl in (2, 3, 4, 5) and not link:
            for c, s0, *_ in pieces(k, True):
                # no casing where a junction is traced: its kerbs are drawn, and the footpaths there are the mapped ones
                if TRACED is not None and TRACED.intersects(LineString(c)): parts = [(shapely.get_coordinates(q)[:, :2], False) for q in clip_lines(LineString(c).difference(TRACED), bx.buffer(0.01))]
                else: parts = [(c, True)]
                for c, cap in parts:
                    if len(c) > 1: laid(c, w + (4.4 if cl < 5 else 3.4), MAT['sidewalk'], cap=cap)
    for k in surf:   # paths, then the junctions' surfaces, then the carriageways over them
        if ROADS[k][1] >= 7:
            info = min(ROADS[k][7], 15) | (16 if ROADS[k][6] else 0) | (32 if ROADS[k][9] else 0)
            for c, s0, caps, *_ in pieces(k): laid(c, ROADS[k][3], ROADS[k][2], info, along0=s0, cap=caps, lay=1)
    for n in jn_tree.query(bx, predicate='intersects'):
        g, cl = JN.polys[n]; drape(ov_, shapely.intersection(g, bx), cells, ct, MAT[JMAT.get(cl, 'street')], height)
    for k in surf:
        _, cl, mat, w, _, _, one, nl, _, link = ROADS[k]; info = min(nl, 15) | (16 if one else 0) | (32 if link else 0)
        if cl >= 7: continue
        for c, s0, caps, plain, flags in pieces(k): laid(c, w, mat, info | flags, along0=s0, cap=caps, plain=plain, lay=2)
    for g in JN.islands:   # a traced junction's raised islands, over the roads
        if g.intersects(bx): drape(ov_, shapely.intersection(g, bx), cells, ct, MAT['sidewalk'], height)
    for k in rk:   # a path built out into a street that is drawn wider than it is (the city's OVER_ROAD) lies over its edge
        if WAY.get(id(ROADS[k][0])) in OVER_ROAD:
            for p in clip_lines(ROADS[k][0], bx): c = shapely.get_coordinates(p)[:, :2]; ribbon(ov_, c, ROADS[k][3], ROADS[k][2], height(c[:, 0], c[:, 1]))
    for n in jp_tree.query(bx, predicate='intersects'):   # painted lines, each in the tile its middle is in
        p, w, pat, cl = JN.paint[n]; m = (p[0] + p[-1]) / 2
        if not (x0 <= m[0] < x0 + TILE and n0 <= m[1] < n0 + TILE): continue
        laid(p, w, MAT['paint'], pat, cap=False, lay=3)
    for k in rn_tree.query(bx.buffer(40), predicate='intersects'):
        g, kd, w = RUN[k]
        if kd == 'taxiway':
            for p in clip_lines(g, bx): c = shapely.get_coordinates(p)[:, :2]; ribbon(ov_, c, w, MAT['taxiway'], height(c[:, 0], c[:, 1]))
    for k in rn_tree.query(bx.buffer(40), predicate='intersects'):
        g, kd, w = RUN[k]
        if kd == 'runway':
            for p in clip_lines(g, bx): c = shapely.get_coordinates(p)[:, :2]; ribbon(ov_, c, max(w, 30), MAT['runway'], height(c[:, 0], c[:, 1]), 0, cap=False, along0=float(shapely.line_locate_point(g, shapely.points(c[0]))))
    for k in rl_tree.query(bx, predicate='intersects'):
        g, kd, br, tn, nm, sv = RAILS[k]   # a track in a cutting stops at the foot of the bank under a street
        if br: continue
        for p in clip_lines(g if LIDS is None or kd in ('light_rail', 'tram') else shapely.difference(g, LIDS), bx): c = shapely.get_coordinates(p)[:, :2]; laid(c, 3.0, MAT['rail'], 1 if kd in ('light_rail', 'tram') else 0, cap=False, along0=float(shapely.line_locate_point(g, shapely.points(c[0]))), lay=3)
    ov_.lay(CELL, height)
    for a, on, hf, ms in AP:   # each layer a sixteenth of a metre, the least a tile can store, over the last
        for j, m in enumerate(ms): m.lay(CELL, lambda x, n, hf=hf, j=j: hf(x, n, height(x, n)) + j / Q); st.take(m)
    for q, kd in PORTALS:   # each in the tile its middle is in
        m = q.mean(0)
        if x0 <= m[0] < x0 + TILE and n0 <= m[1] < n0 + TILE: st.add(np.column_stack([q, np.zeros(4)]), np.tile([MAT[{'wall': 'seawall', 'top': 'sidewalk', 'mouth': 'mouth'}[kd]], 128, 0, 0], (4, 1)), [0, 1, 2, 0, 2, 3])
    # elevated structures, assigned to the tile containing their midpoint
    for tag, arr, tree in (('r', ROADS, rd_tree), ('t', RAILS, rl_tree)):
        for k in tree.query(bx, predicate='intersects'):
            if (tag, k) not in PROF or tag == 'r' and WAY.get(id(ROADS[k][0])) in HAND_DRAWN: continue
            s, p, z = PROF[(tag, k)]; m = p[len(p) // 2]
            if not (x0 <= m[0] < x0 + TILE and n0 <= m[1] < n0 + TILE): continue
            if tag == 'r': mat, info = ROADS[k][2], min(ROADS[k][7], 15) | (16 if ROADS[k][6] else 0); cl = ROADS[k][1]
            else: mat, info, cl = MAT['rail'], 0, 2
            w, wide, sw_ = deck_widths((tag, k)); on_model = (tag, k) in CARRIED
            def lay(width, mt, up_, inf=0, slab=False):   # what no other deck covers of a surface or a slab's top
                m = Mesh(); ribbon(m, p, width, mt, z + up_, inf, cap=False)
                if m.n:
                    V_, A_, I_ = DECKS_CUT.cut((tag, k), np.concatenate(m.v), np.concatenate(m.a), np.concatenate(m.i), slab)
                    if len(I_): st.add(V_, A_, I_)
            if on_model:
                if sw_: lay(wide, MAT['sidewalk'], decks.SLAB, slab=True)
                lay(w, mat, decks.TOP + (0.0625 if tag == 't' else 0), info); continue
            lay(wide, MAT['sidewalk'] if sw_ else MAT['deckside'], decks.SLAB, slab=True); deck_edges(st, (tag, k), p, wide, z + decks.SLAB, SKIRT if cl < 6 else 0.5, cl < 6)
            lay(w, mat, decks.TOP, info)
            zg = height(p[:, 0], p[:, 1]); up = z - zg
            if cl < 6 or tag == 't':
                for j in range(3, len(p) - 3, 4 if cl > 1 else 5):
                    if up[j] > 4.5 and up[j] < 30:
                        d = p[j + 1] - p[j - 1]; d = d / (np.hypot(*d) + 1e-9); o = np.array([-d[1], d[0]])
                        for off in ([0] if w < 9 else [-w * .3, w * .3]):
                            q = p[j] + o * off; r = 0.8; V = []
                            for sx, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                                e = q + d * r * sx + o * r * sn; V += [[e[0], e[1], zg[j] - 5, 0], [e[0], e[1], z[j] - 1.0, 0]]
                            I = []
                            for f in range(4): a_, b_ = f * 2, ((f + 1) % 4) * 2; I += [a_, b_, a_ + 1, b_, b_ + 1, a_ + 1]
                            st.add(np.array(V), np.tile([MAT['deckside'], 128, 0, 0], (8, 1)), I)
    S_ = {**secs('b', base, x0 + 500, n0 + 500), **secs('o', ov_, x0 + 500, n0 + 500), **secs('s', st, x0 + 500, n0 + 500), **secs('w', wa, x0 + 500, n0 + 500)}
    if not S_: return None
    write(f'{OUT}/g/{tx}_{ty}.bin', {}, S_)
    return (tx, ty, base.n, ov_.n, st.n)

def far_tile(tx, ty):
    SZ = 4000; x0, n0 = tx * SZ, ty * SZ; bx = box(x0, n0, x0 + SZ, n0 + SZ)
    if not bx.intersects(LIMIT): return None
    bx = bx.intersection(LIMIT)
    land, oc, inl, wt, pr = land_water(bx, 6)
    if land.is_empty and inl.is_empty: return None
    cells = grid_cells(x0, n0, SZ, 32); ct = STRtree(cells); base, ov_, wa, up = Mesh(), Mesh(), Mesh(), Mesh()
    shore = Mesh(); drape(base, land, cells, ct, MAT['land'], far_height, parts=shore); base.take(shore.lay(CELL * 4, far_height, up=False)); skirt_edges(base, land, bx, far_height, 7, MAT['seawall'], CELL * 4)
    for q, k in wt:
        if q.area < 3000: continue
        lvl = W_ITEMS[k][1]; hf = (lambda x, n, l=lvl: np.full(np.shape(x), l)) if lvl is not None else (lambda x, n: np.maximum(bil(LOWG, x, n) - 0.4, 0.75))
        drape(wa, q.simplify(5).buffer(0), cells, ct, MAT['water'], hf)
    byc = collections.defaultdict(list)
    for k in ar_tree.query(bx, predicate='intersects'):
        if AREAS[k][0].area > 4000 and AREAS[k][1] not in ('parking', 'pitch', 'track', 'playground', 'pool') or AREAS[k][0].area > 15000: byc[AREAS[k][1]].append(k)
    for c in area_order:
        for k in byc.get(c, []):
            g = AREAS[k][0].simplify(8); q = shapely.intersection(g if g.is_valid else g.buffer(0), bx); q = shapely.intersection(q, land); drape(ov_, q, cells, ct, MAT[c], far_height, rnd=k % 256)
    for k in sorted(rd_tree.query(bx, predicate='intersects'), key=lambda k: -ROADS[k][1]):
        g, cl, mat, w, br, ly, one, nl, _, link = ROADS[k]
        if cl > 5: continue
        for p in clip_lines(g.simplify(4), bx):
            c = densify(shapely.get_coordinates(p)[:, :2], 125); z = far_height(c[:, 0], c[:, 1])
            if ('r', k) in PROF: s, pp, zz = PROF[('r', k)]; z = np.maximum(z, np.interp([shapely.line_locate_point(g, shapely.points(q)) for q in c], s, zz))
            ribbon(up if ('r', k) in PROF else ov_, c, w + (2.5 if cl < 5 else 1.0), mat, z, min(nl, 15) | (16 if one else 0), cap=False)   # a bridge keeps its own heights
    for k in rl_tree.query(bx, predicate='intersects'):
        if RAILS[k][0].length < 40 or RAILS[k][5]: continue
        for p in clip_lines(RAILS[k][0].simplify(4), bx): c = densify(shapely.get_coordinates(p)[:, :2], 125); ribbon(ov_, c, 4, MAT['rail'], far_height(c[:, 0], c[:, 1]), 0, cap=False)
    for k in rn_tree.query(bx, predicate='intersects'):
        g, kd, w = RUN[k]
        for p in clip_lines(g, bx): c = densify(shapely.get_coordinates(p)[:, :2], 125); ribbon(ov_, c, w, MAT[kd], far_height(c[:, 0], c[:, 1]), 0, cap=False)
    ov_.lay(CELL * 4, far_height).take(up)
    S_ = {**secs('b', base, x0 + 2000, n0 + 2000), **secs('o', ov_, x0 + 2000, n0 + 2000), **secs('w', wa, x0 + 2000, n0 + 2000)}
    # int16/16 covers ±2047 m; the 4 km tile spans ±2000
    if not S_: return None
    write(f'{OUT}/f/{tx}_{ty}.bin', {}, S_)
    return (tx, ty, base.n, ov_.n)

# ------------------------------------------------------------------ buildings
LIMIT = box(X0, N0, X1, N1)
STY = {k: i for i, k in enumerate(['wood', 'brick', 'brownstone', 'stone', 'concrete', 'glass', 'industrial', 'civic', 'structure', 'modern'])}; STYN = list(STY)
hoods = json.load(open(GEO + '/misc/hoods.geojson')) if os.path.exists(GEO + '/misc/hoods.geojson') else {'features': []}
# a register's capitals give way to OpenStreetMap's spelling of the same place; parts of one neighbourhood become one
spelt = {n.upper(): n for x, y, k, n, pop in L['place']}; HOODS = {}
for f in hoods['features']:
    if not f['geometry']: continue
    g = to_local(shapely.geometry.shape(f['geometry'])); g = g if g.is_valid else g.buffer(0); n = C.hood_name(f['properties']); n = spelt.get(n.upper(), n)
    HOODS[n] = shapely.union(HOODS[n], g) if n in HOODS else g
HOODS = list(HOODS.items())
HTREE = STRtree([g for _, g in HOODS])
I3S = pickle.load(open(GEO + '/i3s_tiles.pkl', 'rb')) if C.I3S else {}
# hand-built models join the official model with the style and tint they are built in, their triangles shared out by tile so
# each tile hides the footprints under its own part (a bridge spans several)
# A painted model also brings its coarser forms for the middle and far tiles (lod.py), shared out among the same tiles.
def by_tile(v_, f_, keys=None):
    out = {}; f_ = np.asarray(f_).reshape(-1, 3)
    if not len(f_): return out
    k_ = np.floor(v_[f_].mean(1)[:, :2] / TILE).astype(int)
    if keys is not None:    # a coarser face whose middle falls in a tile the model has no part in goes to the nearest that has
        K = np.array(keys); k_ = K[np.abs(k_[:, None, :] - K[None]).sum(2).argmin(1)]
    for key in np.unique(k_, axis=0):
        u_, inv_ = np.unique(f_[(k_ == key).all(1)], return_inverse=True); out[(int(key[0]), int(key[1]))] = (v_[u_], inv_.reshape(-1, 3).astype('i4'))
    return out
# A model is selected by its box and height (web/src/engine/tiles.ts pick, buildings.ts buildingSel), so every tile's share of
# one, and every piece that bears its name, records the whole model's: a bridge over four tiles is then one thing to click.
WHOLE = {}
for e in (C.MODELS() if hasattr(C, 'MODELS') else []):
    if e[0]:
        v_ = np.asarray(e[2], 'f8'); w_ = WHOLE.get(e[0]); WHOLE[e[0]] = (v_.min(0), v_.max(0)) if w_ is None else (np.minimum(w_[0], v_.min(0)), np.maximum(w_[1], v_.max(0)))
for e in (C.MODELS() if hasattr(C, 'MODELS') else []):
    full_ = by_tile(np.asarray(e[2], 'f8'), e[3]); lv_ = {}
    if len(e) > 6 and e[1] != 'Building': lv_ = {k: by_tile(*m, list(full_)) for k, m in lod.levels(e[2], e[3]).items()}
    for key, (v_, f_) in full_.items():
        I3S.setdefault(key, []).append((e[0], e[1], v_, f_, *e[4:], *([{k: m.get(key) for k, m in lv_.items()}] if lv_ else [])))
CB = []   # polygons that give a building's top above ground
if C.HEIGHT_POLYS:
    hf_, hk_ = C.HEIGHT_POLYS
    for f in json.load(open(GEO + '/misc/' + hf_))['features']:
        p = f['properties']
        if f['geometry'] and p.get(hk_) and p[hk_] > 1.5:
            g = to_local(shapely.geometry.shape(f['geometry'])); CB.append((g if g.is_valid else g.buffer(0), float(p[hk_])))
CTREE = STRtree([c[0].representative_point() for c in CB])
rows = con.execute(f"select height, num_floors, min_height, roof_shape, subtype, class, has_parts, name, wkb, id from '{GEO}/overture/building.parquet'").fetchall()
bg = shapely.from_wkb([bytes(r[8]) for r in rows]); bg = shapely.transform(bg, lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
# What is mapped as a building under the ground (a station's concourse beneath a park, a covered reservoir) is not raised, and is
# no building to anything after this: no footprint that clears the trees over it or takes room from a plaza (underground.py)
if 'underground' not in L: log('the layers have no underground buildings: delete osm/layers.pkl to extract them again')
UNDER = underground.below(bg, L.get('underground', [])); rows = [r for r, u in zip(rows, UNDER) if not u]; bg = bg[~UNDER]
cent = shapely.get_coordinates(shapely.centroid(bg)); bt = np.floor(cent / TILE).astype(int); BYT = collections.defaultdict(list)
for k, (a, b) in enumerate(bt): BYT[(int(a), int(b))].append(k)
BAREA = shapely.area(bg)
# a city whose tagged heights are mostly machine-learned (Sydney's, from Overture) takes LiDAR's over them where LiDAR has one
LIDAR_FIRST = getattr(C, 'LIDAR_FIRST', False)
STOREY, TOP = 3.3, 330   # metres a storey; no building is taller than TOP (Sydney Tower, the tallest in either city, is 309 m)
def by_levels(n): return n * STOREY + 1
# OpenStreetMap's building parts (Simple 3D Buildings): a low outline and the towers on it, each part from its own bottom
# (min_height, or min_floor storeys) to its own top (height, or num_floors storeys). Building row -> [(polygon, bottom, top or None)].
PARTS = collections.defaultdict(list)
if os.path.exists(f'{GEO}/overture/building_part.parquet'):
    row_of = {r[9]: k for k, r in enumerate(rows)}
    for bid, hp, mh, nf, mf, und, wkb in con.execute(f"select building_id, height, min_height, num_floors, min_floor, is_underground, wkb from '{GEO}/overture/building_part.parquet'").fetchall():
        k = row_of.get(bid)
        if k is None or und: continue
        top = float(hp) if hp and hp > 0 else by_levels(nf) if nf and nf > 0 else None
        bot = float(mh) if mh is not None and mh > 0 else mf * STOREY if mf and mf > 0 else 0.0
        PARTS[k].append((to_local(shapely.from_wkb(bytes(wkb))), bot, top))
# parts with no heights at all (the Opera House's shells) say nothing the outline does not, and the building keeps its outline
PARTS = {k: v for k, v in PARTS.items() if any(t is not None or b > 0 for _, b, t in v)}
NB = [(g.representative_point(), n, b, g.area) for g, n, b, h, wd in L['named_building']]; NBT = STRtree([x[0] for x in NB])
# Ships moored as museums are mapped as buildings (building=ship); the live map draws them as ships where they lie
# (shared/cities/<id>.json `hulks`), so no building stands in their outline
SHIPS = [g for g, n, b, h, wd in L['named_building'] if b == 'ship']; ON_SHIP = np.zeros(len(rows), bool)
if SHIPS: ON_SHIP[STRtree(SHIPS).query(shapely.points(cent), predicate='within')[0]] = True
# Outlines a machine drew where nothing stands: the city names a point inside each, and no building that holds one is built
FALSE = np.zeros(len(rows), bool)
if getattr(C, 'NOT_THERE', None):
    x_, n_ = fwd(*np.array([(lo, la) for la, lo in C.NOT_THERE]).T); FALSE[STRtree(bg).query(shapely.points(x_, n_), predicate='within')[1]] = True
log('overture buildings', len(rows), 'under the ground and not raised', int(UNDER.sum()), 'with parts', len(PARTS), sum(len(v) for v in PARTS.values()), 'height polygons', len(CB), 'hoods', len(HOODS), 'official models', sum(len(v) for v in I3S.values()), 'lidar', HAS_HAG)
DEF_NAME = set(['', '<Null>', 'None'])
def hood_at(x, n):
    r = HTREE.query(shapely.points(x, n), predicate='within'); return HOODS[r[0]][0] if len(r) else ''
style, LANDMARKS = C.style, C.LANDMARKS
def landmark(nm):
    for rx, sty, tint in LANDMARKS:
        if rx.search(nm or ''): return sty, tint
    return None
def cluster(v, f, g):
    """Vertex-cluster simplification: keeps silhouettes and setbacks at a fraction of the triangles."""
    key = np.round(v / g).astype('i8'); u, inv_ = np.unique(key, axis=0, return_inverse=True); inv_ = inv_.reshape(-1); cnt = np.bincount(inv_, minlength=len(u)).astype('f8')
    nv = np.column_stack([np.bincount(inv_, weights=v[:, k], minlength=len(u)) / cnt for k in range(3)]); nv[:, 2] = np.where(np.bincount(inv_, weights=(v[:, 2] <= v[:, 2].min() + .01), minlength=len(u)) > 0, v[:, 2].min(), nv[:, 2])
    f2 = inv_[f]; ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2]); f2 = f2[ok]
    if len(f2) < 4 or len(f2) > .9 * len(f): return v, f
    _, ui = np.unique(np.sort(f2, axis=1), axis=0, return_index=True); return nv, f2[np.sort(ui)].astype('i4')
def rnd01(x, n): return (math.sin(x * 12.9898 + n * 78.233) * 43758.5453) % 1.0
def hit_boxes(v, f, g=12.0):
    """Boxes that hold a model's surface, for a click to be tried against in place of the box round the whole model, which for
    a bridge running askew is mostly open water and for a tower with a spire mostly sky (web/src/engine/tiles.ts pick): the
    cells of a g-metre grid its triangles pass through, each column's cells one above another joined. Rows x0, n0, x1, n1, z0, z1."""
    t = np.asarray(v, 'f8')[np.asarray(f).reshape(-1, 3)]
    if not len(t): return np.zeros((0, 6))
    n = np.clip(np.ceil(np.maximum.reduce([np.linalg.norm(t[:, a] - t[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))]) / (g / 2)), 1, 64).astype(int); cells = []
    for k in np.unique(n):
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); m = i + j <= k; a, b = i[m] / k, j[m] / k; T = t[n == k]
        P = T[:, None, 0] * (1 - a - b)[None, :, None] + T[:, None, 1] * a[None, :, None] + T[:, None, 2] * b[None, :, None]
        cells.append(np.unique(np.floor(P.reshape(-1, 3) / g).astype('i8'), axis=0))
    c = np.unique(np.concatenate(cells), axis=0)   # sorted by x, then north, then height
    new = np.r_[True, (np.diff(c[:, :2], axis=0) != 0).any(1) | (np.diff(c[:, 2]) != 1)]; a = np.where(new)[0]; b = np.r_[a[1:], len(c)] - 1
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0); r = np.column_stack([c[a, 0], c[a, 1], c[a, 0] + 1, c[a, 1] + 1, c[a, 2], c[b, 2] + 1]) * g
    return np.clip(r, [*lo[:2], *lo[:2], lo[2], lo[2]], [*hi[:2], *hi[:2], hi[2], hi[2]])   # no wider than the model itself
OPEN_ROOF = 7   # the tint of a roof without walls: plain metal, no windows (web/src/engine/buildings.ts); not one of paint's, 15 to 41 (cities/painted.py)
class BMesh:
    def __init__(s): s.p = []; s.a = []; s.i = []; s.n = 0; s.info = []
    def add(s, v, base, sty, rnd, idx, top, ox, on, tint=0):
        q = np.empty((len(v), 4), 'i2'); q[:, 0] = np.clip(np.round((v[:, 0] - ox) * Q), -32767, 32767); q[:, 1] = np.clip(np.round(v[:, 2] * Q), -32767, 32767)
        q[:, 2] = np.clip(np.round(-(v[:, 1] - on) * Q), -32767, 32767); q[:, 3] = np.clip(np.round((v[:, 2] - base) * 8), -32767, 32767)
        if isinstance(tint, tuple): q = fine.pack(np.column_stack([v[:, 0] - ox, v[:, 2], -(v[:, 1] - on)]), v[:, 2] - base)      # finer than the rest of the city
        # a painted piece's tint is (tint, red, green, blue): its colour rides where a building's style, chance and height do,
        # and the building shader draws it flat (web/src/engine/buildings.ts)
        a = np.tile(np.array([*tint[1:], tint[0]] if isinstance(tint, tuple) else [sty, int(rnd * 255), min(255, int(round(top - base))), tint], 'u1'), (len(v), 1))
        s.p.append(q); s.a.append(a); s.i.append(np.asarray(idx, 'i8').reshape(-1) + s.n); s.n += len(v)
    def secs(s, pre=''):
        if not s.n: return {}
        i = np.concatenate(s.i).astype('u4'); i = i.astype('u2') if s.n < 65536 else i
        return {pre + 'p': np.concatenate(s.p), pre + 'a': np.concatenate(s.a), pre + 'i': i}
def stated(k, g, h=None):
    """Building k's height where the map, or a city's height polygons, give one over the LiDAR's h (None without)."""
    hgt, fl = rows[k][:2]; fl = None if fl == 1 and rows[k][5] == 'roof' else fl   # one storey says nothing of a roof's height
    if hgt and hgt > 2 and not (LIDAR_FIRST and h is not None): return float(hgt)
    cq = CTREE.query(g, predicate='contains')
    if len(cq): return max(CB[j][1] for j in cq)
    return by_levels(fl) if fl and (h is None or h < fl * 2.4) else h
def outline(c): return Polygon(c).buffer(0) if len(c) > 3 and np.allclose(c[0], c[-1]) else LineString(c).buffer(2)
# What a building's guessed height must fit under (headroom.py): roads' and railways' decks, but no railway's by a platform, where a
# station's buildings stand on the deck and not beneath it
PLATFORMS = STRtree([outline(m[3]) for m in L.get('stop', []) if m[0] == 'platform' and m[3] is not None and len(m[3]) > 1 and (m[5].get('railway') == 'platform' or m[5].get('train') == 'yes')])
HEADROOM = headroom.Headroom([(np.asarray(pr[1])[:, :2], pr[2], deck_widths(k)[1], k[0] == 't') for k, pr in PROF.items()
                              if not is_path(k) and (k[0] == 't' or WAY.get(id(ROADS[k[1]][0])) not in HAND_DRAWN)], SKIRT - decks.SLAB, lambda g: len(PLATFORMS.query(g, predicate='dwithin', distance=40)) > 0)
def fit(k, h):
    """Building k's guessed height and its footprint, kept clear of the decks over it."""
    if landmark(rows[k][7]) or k in PARTS: return h, [bg[k]]
    return HEADROOM.fit(bg[k], float(stands_on(shapely.get_coordinates(bg[k]))), h)
# Roofs without walls (roofs.py): a slab on posts, over what they stand on
if 'roof' not in L: log('the layers have no roofs: delete osm/layers.pkl to extract them again')
ROOF = [k for k, r in enumerate(rows) if r[5] == 'roof']; ROOF_TAGS = dict(zip(ROOF, roofs.tags_of(bg[ROOF], L.get('roof', []))))
SOLID = [k for k, r in enumerate(rows) if r[5] != 'roof' and BAREA[k] >= 12 and not ON_SHIP[k]]
def solid_top(i):
    k = SOLID[i]; c = shapely.get_coordinates(bg[k]); h = stated(k, bg[k]) or fit(k, C.default_height(BAREA[k]))[0]
    return float(stands_on(c) + min(max([h] + [t for _, _, t in PARTS.get(k, []) if t]), TOP))
UNDER_ROOFS = roofs.Levels(height,
    [(r[0], *(PROF[('t', i)][::2] if r[2] else (None, None)), 3.6, max(1, RAIL_LAYER[i])) for i, r in enumerate(RAILS)],
    [(ROADS[i][0], *PROF[('r', i)][::2], ROADS[i][3], max(1, ROADS[i][5]), ROADS[i][1] >= 6) for i in BR],
    [outline(m[3]) for m in L.get('stop', []) if m[0] == 'platform' and m[3] is not None and len(m[3]) > 1 and (m[5].get('railway') == 'platform' or m[5].get('train') == 'yes')],
    bg[SOLID], solid_top)
def no_post(q, z, lanes=True):
    """Where a roof's post may not stand: on a track, on a road (a service lane too, with lanes) unless on a deck over it, or
    at a building's wall, which holds the roof up instead."""
    P = shapely.points(q); on_ground = z - height(q[:, 0], q[:, 1]) < 0.5; out = np.zeros(len(q), bool)
    out[rl_tree.query(P, predicate='dwithin', distance=roofs.TRACK)[0]] = True
    for i, k in zip(*rd_tree.query(P, predicate='dwithin', distance=20)): out[i] |= on_ground[i] and not ROADS[k][4] and ROADS[k][1] <= 5 + lanes and ROADS[k][0].distance(P[i]) < ROADS[k][3] / 2 + 0.3
    held = np.zeros(len(q), bool); held[UNDER_ROOFS.bt.query(P, predicate='dwithin', distance=0.8)[0]] = True; return out | held & on_ground
def extrude(p, z0, z1, below=4.0, floor=False):
    """Walls from z0 - below to z1 and a roof; floor: an underside too, for a part that does not reach the ground."""
    ext = [np.asarray(shapely.geometry.polygon.orient(p).exterior.coords)[:-1, :2]] + [np.asarray(r.coords)[:-1, :2] for r in shapely.geometry.polygon.orient(p).interiors]
    V, I, n = [], [], 0
    for r in ext:
        k = len(r); V.append(np.column_stack([r, np.full(k, z0 - below)])); V.append(np.column_stack([r, np.full(k, z1)])); j = (np.arange(k) + 1) % k; a = np.arange(k)
        I.append(np.column_stack([n + a, n + j, n + k + a, n + j, n + k + j, n + k + a])); n += 2 * k
    v = np.concatenate(ext); t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in ext]).astype('u4')).reshape(-1, 3)
    if len(t):
        A = v[t]; cr = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0]); t = np.where((cr < 0)[:, None], t[:, ::-1], t)
        V.append(np.column_stack([v, np.full(len(v), z1)])); I.append(t + n)
        if floor: V.append(np.column_stack([v, np.full(len(v), z0 - below)])); I.append(t[:, ::-1] + n + len(v))
    return np.concatenate(V), np.concatenate([x.reshape(-1) for x in I])
def obb(p):
    r = shapely.minimum_rotated_rectangle(p)
    if r.geom_type != 'Polygon': return None
    c = np.asarray(shapely.geometry.polygon.orient(r).exterior.coords)[:4, :2]; a, b = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))
    if a < b: c = np.roll(c, -1, axis=0); a, b = b, a
    return c, a, b, r.area
def gable(c, z0, eave, ridge, hip, below=4.0):
    m1, m2 = (c[1] + c[2]) / 2, (c[3] + c[0]) / 2; d = m2 - m1; m1, m2 = m1 + d * hip, m2 - d * hip
    V = np.array([[*q, z0 - below] for q in c] + [[*q, eave] for q in c] + [[*m1, ridge], [*m2, ridge]])
    I = []
    for k in range(4): j = (k + 1) % 4; I += [k, j, 4 + k, j, 4 + j, 4 + k]
    I += [4, 5, 8, 4, 8, 9, 6, 7, 9, 6, 9, 8, 5, 6, 8, 7, 4, 9]
    return V, np.array(I)
def building_tile(tx, ty):
    x0, n0 = tx * TILE, ty * TILE; ox, on = x0 + 500, n0 + 500; B, M = BMesh(), BMesh(); names = {}; info = []; tall = []; hits = []
    mask = np.zeros((520, 520), bool); T = Affine(2, 0, x0 - 20, 0, -2, n0 + TILE + 20)
    def emit_mid(foot, z0, top, sty, r, tint=0, lo=None):
        """z0: the ground the building stands on; lo: the bottom of a part that floats above it."""
        o = obb(foot)
        if o is None: return
        c, a, b, ar = o; fl = lo is not None; lo, below = (lo, 0) if fl else (z0, 3)
        if foot.area / max(ar, 1) > 0.72 or foot.area < 350: v, i = extrude(Polygon(c), lo, top, below, fl)
        else:
            s = foot.simplify(2.5)
            if not s.is_valid or s.geom_type != 'Polygon': s = Polygon(c)
            v, i = extrude(Polygon(s.exterior), lo, top, below, fl)
        M.add(v, z0, sty, r, i, top, ox, on, tint); tall.append((v, z0, sty, r, i, top, foot.area, tint))
    def rec(x_0, n_0, x_1, n_1, z0, top, name):
        k = 0
        if name: k = names.setdefault(name, len(names) + 1)
        info.append([round((x_0 - ox) * 4), round((n_0 - on) * 4), round((x_1 - ox) * 4), round((n_1 - on) * 4), round(z0 * 4), round(top * 4), k])
    def hit(v, f):   # the last record is clicked by these faces
        hb = hit_boxes(v, f); hits.append(np.column_stack([np.full(len(hb), len(info) - 1), (hb[:, 0] - ox) * 4, (hb[:, 1] - on) * 4, (hb[:, 2] - ox) * 4, (hb[:, 3] - on) * 4, hb[:, 4] * 4, hb[:, 5] * 4]))
    # official model first
    for e in I3S.get((tx, ty), []):
        nm, ty_, v, f = e[:4]
        lo, hi = v.min(0), v.max(0); cx, cn = (lo[:2] + hi[:2]) / 2; z0, top = float(lo[2]), float(hi[2]); r = rnd01(cx, cn); struct_ = ty_ != 'Building'
        wlo, whi = WHOLE.get(nm, (lo, hi)) if len(e) > 4 else (lo, hi); whole = float(whi[2] - wlo[2]) - (top - z0)   # what the model stands above this share of it
        if whole: r = rnd01(*((wlo[:2] + whi[:2]) / 2))
        tri = v[f][:, :, :2]; c = ((tri - [x0 - 20, n0 - 20]) / 2)
        area2 = 0.5 * np.abs((tri[:, 1, 0] - tri[:, 0, 0]) * (tri[:, 2, 1] - tri[:, 0, 1]) - (tri[:, 1, 1] - tri[:, 0, 1]) * (tri[:, 2, 0] - tri[:, 0, 0])); ok = area2 > 2
        feet = shapely.polygons(tri[ok]) if ok.any() else []
        if len(feet) and ty_ != 'Ground': rasterize([(g, 1) for g in feet], out=(tmp := np.zeros((520, 520), 'u1')), transform=T, all_touched=False); mask[:] |= tmp.astype(bool)
        fa = float(min(area2.sum(), (hi[0] - lo[0]) * (hi[1] - lo[1])))
        sty = 'structure' if struct_ else style(hood_at(cx, cn), top - z0, fa, '', '', r); lm = landmark(nm); tint = 0
        if lm: sty, tint = lm
        if len(e) > 4: sty, tint = e[4], e[5]
        if len(e) > 6: tint = (tint, *e[6])                 # painted: the colour goes with the tint to every level of detail
        # sink the base so nothing floats on the smoothed terrain
        v2 = v.copy(); b = v2[:, 2] < z0 + 0.35
        if not struct_: v2[b, 2] -= 4.0
        base = z0 if not struct_ else min(z0, float(height(cx, cn)))
        if np.abs(v2[:, :2] - [ox, on]).max() > 2040: continue
        topw = base + float(whi[2] - wlo[2]) if whole else top   # the height the vertices carry is the whole model's, as the record's is
        B.add(v2, base, STY[sty], r, f, topw, ox, on, tint); nm = '' if nm in DEF_NAME else nm
        rec(wlo[0], wlo[1], whi[0], whi[1], float(wlo[2]), float(whi[2]), '' if nm.isupper() and len(nm) < 3 else nm.replace('-', ' ') if struct_ else nm)
        if len(e) > 4:   # a hand-built model is clicked by its shape (hit_boxes): the record's row, then a box
            hit(v, f)
        if struct_:
            # every level keeps the model's own form; a painted one's middle and far tiles take its coarser forms (lod.py)
            lv = e[7] if len(e) > 7 else {}; md, fr = lv.get('mid', (v2, f)), lv.get('far', (v2, f))
            if md is not None: M.add(md[0], base, STY[sty], r, md[1], topw, ox, on, tint)
            if fr is not None: tall.append((fr[0], base, STY[sty], r, fr[1], topw, 1e6, tint))
            continue
        if top - z0 > 2.5 and fa > 20:
            if top - z0 > 26 or fa > 2200 or (len(f) > 300 and top - z0 > 14) or tint:
                # anything that shapes the skyline keeps its real form at every distance
                vs, fs_ = cluster(v2, f, 1.1 if top - z0 > 60 else 1.5) if len(f) > 120 else (v2, f)
                M.add(vs, base, STY[sty], r, fs_, topw, ox, on, tint); tall.append((vs, base, STY[sty], r, fs_, topw, fa, tint))
            else:
                foot = shapely.convex_hull(shapely.multipoints(v[:, :2]))
                if foot is not None and foot.geom_type == 'Polygon' and foot.area > 5: emit_mid(foot, z0, z0 + (top - z0) * .94, STY[sty], r, tint)
    ks = BYT.get((tx, ty), [])
    if ks:
        gs = [bg[k] for k in ks]; lab = rasterize([(g, i + 1) for i, g in enumerate(gs)], out_shape=(520, 520), transform=T, dtype='i4')
        r0 = int((N_END - (n0 + TILE + 20)) / 2); c0 = int((x0 - 20 - GX0) / 2); H = np.full((520, 520), 65535, 'u2')
        rr, cc = slice(max(r0, 0), min(r0 + 520, HAG.shape[0])), slice(max(c0, 0), min(c0 + 520, HAG.shape[1]))
        if HAS_HAG: H[rr.start - r0:rr.stop - r0, cc.start - c0:cc.stop - c0] = HAG[rr, cc]
        order = np.argsort(lab, axis=None, kind='stable'); sl = lab.ravel()[order]; sh = H.ravel()[order]; sm = mask.ravel()[order]
        for i, k in enumerate(ks):
            hgt, fl, minh, rs, sub, cls, _hp, name, _, _id = rows[k]; g = gs[i]; a, b = np.searchsorted(sl, [i + 1, i + 2]); cell = sh[a:b]; ms = sm[a:b]; x, n = cent[k]
            if BAREA[k] < 12 or ON_SHIP[k] or FALSE[k]: continue
            if len(ms) and ms.mean() > 0.22: continue           # already in the official model
            if not len(ms):
                q = int((x - x0 + 20) / 2), int((n0 + TILE + 20 - n) / 2)
                if 0 <= q[0] < 520 and 0 <= q[1] < 520 and mask[q[1], q[0]]: continue
            cell = cell[cell != 65535] / 10.0; h = None; eave = None; est = False
            if len(cell) >= 2:
                p30, p60, p92 = np.percentile(cell, [30, 60, 92]); med = cell[cell > 2.0]
                if p60 > 2.2: h = float(p92 if BAREA[k] < 350 else np.percentile(cell, 80)); eave = float(p30)
            h = stated(k, g, h); is_roof = cls == 'roof'
            if h is None: h = (roofs.height if is_roof else C.default_height)(BAREA[k]); est = True
            h = float(np.clip(h, 2.4, TOP)); r = rnd01(x, n); parts_ = list(polys(g))
            if est and not is_roof: h, shape = fit(k, h); parts_ = [p for q in shape for p in polys(q)]
            hs, sa = h, None
            pp = PARTS.get(k)
            if pp:
                # every part stands on the outline's lowest ground; one with neither height nor levels takes the outline's height.
                # The building takes one style, from its tallest part.
                c = shapely.get_coordinates(g); zg = stands_on(c)
                pp = [(q, lo, min(hi if hi is not None else h, TOP)) for q, lo, hi in pp]; hs, sa = max([h] + [hi for _, _, hi in pp]), BAREA[k]
                lm = landmark(name); sty = STY[lm[0]] if lm else STY[style(hood_at(x, n), hs, sa, cls or '', sub or '', r)]; tint = lm[1] if lm else 0
                if all(hi - lo < 0.5 for _, lo, hi in pp): pp = []   # no part can be raised: the outline stands as it is
                for q, lo, hi in pp:
                    if hi - lo < 0.5: continue
                    aloft = lo > 0
                    for p in polys(q):
                        ps = p.simplify(0.35); ps = ps if ps.geom_type == 'Polygon' and ps.is_valid else p
                        v, tr = extrude(ps, zg + lo, zg + hi, 0 if aloft else 4.0, aloft); B.add(v, zg, sty, r, tr, zg + hi, ox, on, tint)
                        rec(*p.bounds, zg + lo, zg + hi, name or ''); emit_mid(p, zg, zg + hi, sty, r, tint, zg + lo if aloft else None)
                # the outline stands only where no part reaches the ground: the podium the towers rise from, or all of it under parts that float
                gr = [q if q.is_valid else q.buffer(0) for q, lo, _ in pp if lo == 0]
                if gr:
                    rest = (g if g.is_valid else g.buffer(0)).difference(shapely.union_all(gr)).buffer(-1.5, join_style='mitre').buffer(1.5, join_style='mitre')
                    parts_ = [p for p in polys(rest) if p.area >= 12]
            if is_roof:
                lv = UNDER_ROOFS.of(g, roofs.layer(ROOF_TAGS[k])); top = min(lv.top(h, BAREA[k], not est), lv.low + TOP); under = top - roofs.thick(BAREA[k]); sty = STY['industrial']
                if minh and top - 3 < lv.low + minh < under: under = lv.low + minh
                for p in parts_:
                    ps = p.simplify(0.35); ps = ps if ps.geom_type == 'Polygon' and ps.is_valid else p; z0 = lv.low
                    v, t = extrude(ps, under, top, 0); q = roofs.posts(ps, lambda q, lanes: no_post(q, lv.at(q), lanes))
                    rec(*p.bounds, z0, top, roofs.called(name, ROOF_TAGS[k], lv.platform))   # clicked by the slab, not the air under it
                    hit(v, t)
                    if len(q): v1, t1 = roofs.shafts(q, lv.at(q) - 0.3, under, 0.3 if BAREA[k] < 300 else 0.4); t = np.concatenate([t, t1 + len(v)]); v = np.concatenate([v, v1])
                    B.add(v, z0, sty, r, t, top, ox, on, OPEN_ROOF); emit_mid(p, z0, top, sty, r, OPEN_ROOF, under)   # far off, the slab alone
                continue
            for p in parts_:
                c = shapely.get_coordinates(p); z0 = stands_on(c); area = p.area; sty = STY[style(hood_at(x, n), hs, sa or area, cls or '', sub or '', r)]; o = obb(p); lm = landmark(name); tint = lm[1] if lm else 0
                if lm: sty = STY[lm[0]]
                if o is None: continue
                rec(*p.bounds, z0, z0 + h, name or '')
                if STYN[sty] in C.PITCHED and not tint and area < 420 and o[3] and area / o[3] > 0.6 and 4 < h < 14 and o[2] > 4:
                    # LiDAR gives ridge height; pitch is representative
                    rise = min(o[2] * .42, h * .42, 4.2) * (0.55 + r * .45); rise = min(rise, max(1.0, h - 2.6)); hip = 0.0 if r < 1 - C.HIP else min(.3, o[2] / o[1] * .4)
                    ps = p.simplify(0.6); 
                    if area / o[3] > 0.83: v, t = gable(o[0], z0, z0 + h - rise, z0 + h, hip)
                    else:
                        v, t = extrude(ps if ps.geom_type == 'Polygon' and ps.is_valid else p, z0, z0 + h - rise); v1, t1 = gable(o[0] * .86 + o[0].mean(0) * .14, z0, z0 + h - rise - .1, z0 + h, hip, 0); t = np.concatenate([t, t1 + len(v)]); v = np.concatenate([v, v1])
                    B.add(v, z0, sty, r, t, z0 + h, ox, on)
                else:
                    ps = p.simplify(0.35)
                    if ps.geom_type != 'Polygon' or not ps.is_valid: ps = p
                    v, t = extrude(ps, z0, z0 + h); B.add(v, z0, sty, r, t, z0 + h, ox, on, tint)
                    if h > 18 and area > 250:   # plant room
                        q = p.buffer(-max(3, math.sqrt(area) * .2)); q = max(polys(q), key=lambda e: e.area, default=None)
                        if q is not None and q.area > 30: v, t = extrude(q.simplify(1), z0 + h, z0 + h + 3.2, 0.1); B.add(v, z0, sty, r, t, z0 + h, ox, on)
                emit_mid(p, z0, z0 + (h if sty else h * .88), sty, r, tint)
        mask |= lab > 0
    out = None
    if B.n:
        nl = [''] * (len(names) + 1)
        for k, v in names.items(): nl[v] = k
        write(f'{OUT}/b/{tx}_{ty}.bin', {'names': nl}, {**B.secs(), 'info': np.clip(np.array(info), -32767, 32767).astype('i2'), 'hit': np.clip(np.round(np.concatenate(hits)), -32767, 32767).astype('i2') if hits else None}); write(f'{OUT}/m/{tx}_{ty}.bin', {}, M.secs()) if M.n else None
        out = (tx, ty, B.n, M.n)
    # ---- trees from LiDAR canopy maxima
    r0 = int((N_END - (n0 + TILE)) / 2); c0 = int((x0 - GX0) / 2); pts = np.zeros((0, 4)); sat = bm = None
    if r0 >= 0 and c0 >= 0 and r0 + 500 <= HAG.shape[0] and c0 + 500 <= HAG.shape[1]:
        H = HAG[r0:r0 + 500, c0:c0 + 500].astype('f4') / 10; H[H > 6000] = 0; bm = ndimage.binary_dilation(mask[10:510, 10:510], iterations=1); bx = box(x0, n0, x0 + TILE, n0 + TILE)
        T2 = Affine(2, 0, x0, 0, -2, n0 + TILE)
        kill = [g for g in (shapely.intersection(ocean_parts[k], bx) for k in oc_tree.query(bx, predicate='intersects')) if not g.is_empty] + [wt_geo[k] for k in wt_tree.query(bx, predicate='intersects')]
        kill += [ROADS[k][0].buffer(ROADS[k][3] / 2 + 5) for k in rd_tree.query(bx, predicate='intersects') if ROADS[k][4]] + [ROADS[k][0].buffer(ROADS[k][3] / 2 + 1) for k in rd_tree.query(bx, predicate='intersects') if ROADS[k][1] < 2] + [RUN[k][0].buffer(RUN[k][2] / 2 + 30) for k in rn_tree.query(bx, predicate='intersects')] + [RAILS[k][0].buffer(4) for k in rl_tree.query(bx, predicate='intersects')] + [AREAS[k][0] for k in ar_tree.query(bx, predicate='intersects') if AREAS[k][1] in ('aerodrome', 'pitch', 'apron')]
        kill += [g for g in CLEAR if g.intersects(bx)]
        if kill: bm |= rasterize([(g, 1) for g in kill if not g.is_empty], out_shape=(500, 500), transform=T2, dtype='u1').astype(bool)
        H = np.where(bm, 0, H); S = ndimage.gaussian_filter(H, .8); peak = (S == ndimage.maximum_filter(S, size=5)) & (H > 3.4) & (H < 34) & (S > 1.6)
        rr, cc = np.where(peak); pts = np.column_stack([cc * 2 + 1 + (np.sin(rr * 12.9 + cc * 7.7) * .9), 1000 - (rr * 2 + 1) + (np.cos(rr * 3.3 + cc * 9.1) * .9), H[rr, cc], np.zeros(len(rr))])
        if len(pts) > 5200: pts = pts[np.argsort((rr * 7919 + cc * 104729) % 100003)[:5200]]
        sat = tree_setting(area_classes(x0, n0, EDGE), EDGE)
        if len(pts): pts[:, 3] = sat(pts[:, 0], pts[:, 1])
    elif not HAS_HAG: pts, sat, bm = osm_trees(tx, ty, x0, n0, mask)
    # every one of the city's own trees, when it gives them; those found from the air under the mask the bake's own were
    # placed under; none of the bake's own where the city's survey from the air reaches; pools' species for the rest (tree_hook.py)
    pts = HOOK.merge(tx, ty, pts, sat, tree_hook.mask_at(bm, TILE) if bm is not None else None)
    tr = np.zeros((len(pts), 4), 'i2')
    if len(pts):
        z = stand(pts[:, 0] + x0, pts[:, 1] + n0); tr[:, 0] = np.round((pts[:, 0] - 500) * Q); tr[:, 1] = np.round(z * Q); tr[:, 2] = np.round(-(pts[:, 1] - 500) * Q); tr[:, 3] = np.round(pts[:, 2] * 10)
        perm = np.random.default_rng((tx + 100) * 1000 + ty + 100).permutation(len(tr)); tr, pts = tr[perm], pts[perm]
    li = LIGHTS.get((tx, ty)); la = np.zeros((0, 4), 'i2')
    if li is not None:
        z = stand(li[:, 0], li[:, 1]); la = np.zeros((len(li), 4), 'i2'); la[:, 0] = np.round((li[:, 0] - ox) * Q); la[:, 1] = np.round(z * Q); la[:, 2] = np.round(-(li[:, 1] - on) * Q)
    if len(tr) or len(la): write(f'{OUT}/t/{tx}_{ty}.bin', {}, {'t': tr if len(tr) else None, 'l': la if len(la) else None, **(tree_hook.sections(tr, pts) if len(tr) else {})})
    keep = [t for t in tall if t[5] - t[1] > 11 or t[6] > 380]
    return (tx, ty, B.n, M.n, len(tr), len(la), keep)
import csv as _csv
LIGHTS = collections.defaultdict(list)
for r in (_csv.DictReader(open(GEO + '/misc/' + C.LIGHTS[0])) if C.LIGHTS else []):
    try: x, n = fwd(float(r[C.LIGHTS[1]]), float(r[C.LIGHTS[2]]))
    except Exception: continue
    LIGHTS[(int(x // TILE), int(n // TILE))].append((float(x), float(n)))
LIGHTS = {k: np.array(v) for k, v in LIGHTS.items()}
# Without LiDAR, trees are OpenStreetMap's mapped trees and a sparse stylized scatter by land use: (per m², lowest, tallest)
TREE_LAND = {'wood': (1 / 50, 9, 20), 'reserve': (1 / 70, 8, 16), 'scrub': (1 / 250, 3, 7), 'park': (1 / 500, 7, 15), 'cemetery': (1 / 700, 6, 12), 'golf': (1 / 900, 7, 14), 'residential': (1 / 600, 5, 12), 'campus': (1 / 1500, 6, 12)}
TREE_LUT = np.array([(0, 0, 0)] + [TREE_LAND.get(c, (0, 0, 0)) for c in area_order], 'f4')
TREES = collections.defaultdict(list)
for x, y, lt, ht in ([] if HAS_HAG else L['tree']):
    try: th = float(str(ht).split()[0])
    except (ValueError, IndexError): th = 0.0
    TREES[(int(x // TILE), int(y // TILE))].append((x, y, th))
def osm_trees(tx, ty, x0, n0, mask):
    bx = box(x0, n0, x0 + TILE, n0 + TILE); T2 = Affine(2, 0, x0, 0, -2, n0 + TILE); rng = np.random.default_rng((tx + 100) * 1000 + ty + 100)
    bm = ndimage.binary_dilation(mask[10:510, 10:510], iterations=1)
    kill = [g for g in (shapely.intersection(ocean_parts[k], bx) for k in oc_tree.query(bx, predicate='intersects')) if not g.is_empty] + [wt_geo[k] for k in wt_tree.query(bx, predicate='intersects')]
    kill += [ROADS[k][0].buffer(ROADS[k][3] / 2 + 1) for k in rd_tree.query(bx, predicate='intersects') if ROADS[k][1] <= 7] + [ROADS[k][0].buffer(ROADS[k][3] / 2 + 2) for k in rd_tree.query(bx, predicate='intersects') if WAY.get(id(ROADS[k][0])) in HAND_DRAWN] + [RAILS[k][0].buffer(4) for k in rl_tree.query(bx, predicate='intersects')] + [RUN[k][0].buffer(RUN[k][2] / 2 + 30) for k in rn_tree.query(bx, predicate='intersects')]
    kill += [g for g in CLEAR if g.intersects(bx)]
    if kill: bm |= rasterize([(g, 1) for g in kill if not g.is_empty], out_shape=(500, 500), transform=T2, dtype='u1').astype(bool)
    wide = area_classes(x0, n0, EDGE); ci = wide[EDGE:EDGE + 500, EDGE:EDGE + 500]
    dens = TREE_LUT[ci, 0] * 4; dens[bm] = 0
    rr, cc = np.where(rng.random((500, 500)) < dens); lo, hi = TREE_LUT[ci[rr, cc], 1], TREE_LUT[ci[rr, cc], 2]
    pts = np.column_stack([cc * 2 + 1 + rng.uniform(-.9, .9, len(rr)), 1000 - (rr * 2 + 1) + rng.uniform(-.9, .9, len(rr)), lo + (hi - lo) * rng.random(len(rr))])
    pts = pts[rng.permutation(len(pts))]   # so the cap thins a dense tile evenly
    t = np.array(TREES.get((tx, ty), []), 'f8').reshape(-1, 3)
    if len(t):
        t[:, :2] -= [x0, n0]; c_, r_ = np.clip((t[:, 0] / 2).astype(int), 0, 499), np.clip(((1000 - t[:, 1]) / 2).astype(int), 0, 499); t = t[~bm[r_, c_]]
        t[:, 2] = np.where((t[:, 2] > 3) & (t[:, 2] < 40), t[:, 2], 6 + 6 * rng.random(len(t))); pts = np.concatenate([t, pts])
    # where each tree stands, for the city's default mix; the cap (tree_hook.CAP) is the merge's, on the bake's own trees alone
    at = tree_setting(wide, EDGE)
    return np.column_stack([pts, at(pts[:, 0], pts[:, 1]) if len(pts) else np.zeros(0)]), at, bm

# cells of land use read beyond a tile's edges, so that the city's trees just across one have a setting too (tree_hook.merge)
EDGE = math.ceil(tree_hook.REACH / 2)
def area_classes(x0, n0, m=0):
    """A tile's land use on a 2 m grid, m cells beyond each edge: 0 none, else area_order's index + 1. Its cells are the
    tile's own grid, so [m:m + 500, m:m + 500] is the tile alone."""
    bx = box(x0 - 2 * m, n0 - 2 * m, x0 + TILE + 2 * m, n0 + TILE + 2 * m); T2 = Affine(2, 0, x0 - 2 * m, 0, -2, n0 + TILE + 2 * m); n = 500 + 2 * m
    ks = sorted(ar_tree.query(bx, predicate='intersects'))   # in painter's order, so the most specific land use wins
    return rasterize([(AREAS[k][0], area_order.index(AREAS[k][1]) + 1) for k in ks], out_shape=(n, n), transform=T2, dtype='u1') if ks else np.zeros((n, n), 'u1')

def tree_setting(ci, m=0):
    """Where a tree at (x, y) metres in the tile (or up to m cells beyond it) stands, for the city's default mix and the merge
    (tools/bake/tree_hook.py), from area_classes(..., m)."""
    sr = tree_hook.setting_raster(ci, area_order); top = sr.shape[0] - 1
    return lambda x, y: sr[np.clip(np.floor((1000 - y) / 2).astype(int) + m, 0, top), np.clip(np.floor(x / 2).astype(int) + m, 0, top)]

HOOK = tree_hook.Hook(tree_hook.hook_module(C), GEO, (_geo.S, _geo.W, _geo.N, _geo.E), fwd, TILE)
if HOOK.on: log('trees from the city', len(HOOK.all), 'taxa', len(HOOK.taxa), 'with a trait row', sum(1 for t in HOOK.taxa if t['k']), 'sources', len(HOOK.sources))
if HOOK.has_air: log('of them from the air', HOOK.n_aerial, 'after', HOOK.replaced, 'gave way to an inventory\'s within', tree_hook.REPLACE, 'm and', HOOK.replaced_under, 'to one under the crown')
if HOOK.cover is not None: log('the survey from the air covers', int(HOOK.cover.g.sum()), 'of', HOOK.cover.g.size, 'cells')
if HOOK.pools is not None: log('pools', HOOK.n_pools, 'over', int((HOOK.pools.g > 0).sum()), 'of', HOOK.pools.g.size, 'cells; entries by stratum', HOOK.n_strata)
def run(job):
    k, tx, ty = job
    try: return k, {'g': ground_tile, 'f': far_tile, 'b': building_tile}[k](tx, ty)
    except Exception: print('ERR', job, traceback.format_exc()[-900:], flush=True); return k, None
if __name__ == '__main__':
    jobs = []
    rng = [(tx, ty) for tx in range(TX0, TX1 + 1) for ty in range(TY0, TY1 + 1)]
    if ONLY == 'core': rng = [(x, y) for x, y in rng if -4 <= x <= 5 and -4 <= y <= 4]
    jobs += [('b', *t) for t in rng] + [('g', *t) for t in rng]
    fr = sorted({(math.floor(x / 4), math.floor(y / 4)) for x, y in rng}); jobs += [('f', *t) for t in fr]
    jobs.sort(key=lambda j: (abs(j[1]) + abs(j[2])) * (4 if j[0] == 'f' else 1))
    man = {'g': [], 'f': [], 'b': [], 'm': [], 'l': [], 't': []}; far = collections.defaultdict(list); tot = collections.Counter()
    # fork, so workers share the inputs loaded above instead of loading them again (macOS and newer Pythons default to spawn)
    with get_context('fork').Pool(min(18, os.cpu_count() or 4)) as p:
        for c, (k, r) in enumerate(p.imap_unordered(run, jobs, chunksize=1)):
            if c % 400 == 0: log(c, '/', len(jobs), dict(tot))
            if r is None: continue
            if k == 'g': man['g'].append(r[:2]); tot['gbase'] += r[2]; tot['gover'] += r[3]
            elif k == 'f': man['f'].append(r[:2]); tot['fover'] += r[3]
            else:
                tx, ty, bn, mn, tn, ln, keep = r; tot['bv'] += bn; tot['mv'] += mn; tot['trees'] += tn
                if bn: man['b'].append((tx, ty))
                if mn: man['m'].append((tx, ty))
                if tn or ln: man['t'].append((tx, ty))
                far[(math.floor(tx / 4), math.floor(ty / 4))] += keep
    for (tx, ty), items in far.items():
        B = BMesh(); ox, on = tx * 4000 + 2000, ty * 4000 + 2000
        for v, z0, sty, r, i, top, a, tint in items: B.add(v, z0, sty, r, i, top, ox, on, tint)
        if B.n: write(f'{OUT}/l/{tx}_{ty}.bin', {}, B.secs()); man['l'].append((tx, ty)); tot['lv'] += B.n
    pickle.dump([p for p, lvl, tidal, n in W_ITEMS if tidal], open(GEO + '/tidal.pkl', 'wb'), protocol=5)   # sea, for shore.py
    HG16 = np.round(HG * Q).astype('<i2')
    open(f'{OUT}/height.bin.gz', 'wb').write(gzip.compress(HG16.tobytes(), 6))
    if FINE is not None: cuttings.write(f'{OUT}/cuts.bin.gz', FINE, Q)
    places = [dict(n=n, k=k, x=round(x), y=round(y)) for x, y, k, n, pop in L['place'] if k in ('city', 'town', 'suburb', 'neighbourhood', 'village', 'hamlet', 'quarter', 'island', 'islet', 'locality', 'square')]
    islands = []
    poi = [dict(n=n, k=f'{k}={v}', x=round(x), y=round(y), a=round(a), w=1 if wd else 0) for x, y, k, v, n, wd, a, oid in L['poi'] if X0 < x < X1 and N0 < y < N1]
    hd = [dict(n=n, x=round(g.representative_point().x), y=round(g.representative_point().y), a=round(g.area), r=[[round(a), round(b)] for a, b in max(polys(g), key=lambda p: p.area).simplify(12).exterior.coords]) for n, g in HOODS]
    import streets
    import paths   # the walking and riding network (p tiles), from what was prepared above; it changes nothing written so far
    man['p'] = paths.bake(sys.modules[__name__], OUT)
    from codec import tile_lists   # in one order, not the order the pool finished them in
    json.dump(dict(lat0=LAT0, lon0=LON0, mLat=M_LAT, mLon=M_LON, tile=TILE, cell=CELL, gx0=GX0, gn0=GN0, gw=GW, gh=GH, mats=list(MAT), styles=list(STY), tiles=tile_lists(man), hoods=hd, built=time.strftime('%Y-%m-%d'), trees=HOOK.on, fine=True, **({'cuts': len(FINE.z)} if FINE is not None else {}), **paths.META), open(f'{OUT}/meta.json', 'w'), separators=(',', ':'))
    json.dump(dict(places=places, poi=poi, streets=streets.streets(streets.of_layers(L))), open(f'{OUT}/places.json', 'w'), separators=(',', ':'))
    if HOOK.on: json.dump(HOOK.json(), open(f'{OUT}/trees.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    log('done', dict(tot), {k: len(v) for k, v in man.items()})
