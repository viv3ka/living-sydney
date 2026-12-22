"""Transit geometry with elevation: rail/ferry lines (tunnels, viaducts) and bus route shapes.  -> city/shapes.json"""
import sys, os, json, pickle, csv, io, zipfile, gzip, collections, numpy as np, shapely
from shapely import STRtree
from scipy import ndimage
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
from roadwidth import carriageway
from rules import C
import tunnels
GEO, SHAPES, OUT = sys.argv[1:4]
L = pickle.load(open(GEO + '/osm/layers.pkl', 'rb')); rails = L['rail']; roads = [r for r in L['road'] if r[3] or r[4]]
_h = gzip.open(OUT + '/height.bin.gz').read()
if _h[:4] == b'LBH2':
    _n = GH * GW; _z = np.frombuffer(_h, 'u1', _n, 4).astype('i4') | (np.frombuffer(_h, 'u1', _n, 4 + _n).astype('i4') << 8); _d = ((_z >> 1) ^ -(_z & 1)).astype('i2').astype('i4')
    HG = np.cumsum(np.cumsum(_d).astype('i2').astype('i4').reshape(GH, GW), axis=1).astype('i2') / 16
else: HG = np.frombuffer(_h, '<i2').reshape(GH, GW) / 16
def height(x, n):
    fx = np.clip((np.asarray(x) - GX0) / CELL, 0, GW - 1.001); fn = np.clip((np.asarray(n) - GN0) / CELL, 0, GH - 1.001); i, j = fx.astype(int), fn.astype(int); a, b = fx - i, fn - j
    return (HG[j, i] * (1 - a) + HG[j, i + 1] * a) * (1 - b) + (HG[j + 1, i] * (1 - a) + HG[j + 1, i + 1] * a) * b
# LiDAR height above ground lifts viaducts and bridges where no deck is drawn (on_decks, below)
HAG = np.load(GEO + '/ras/hag2.npy', mmap_mode='r') if os.path.exists(GEO + '/ras/hag2.npy') else None; N_END = (TY1 + 1) * TILE
def hag(x, n):
    if HAG is None: return np.zeros(len(x))
    c = np.clip(((x - GX0) / 2).astype(int), 0, HAG.shape[1] - 1); r = np.clip(((N_END - n) / 2).astype(int), 0, HAG.shape[0] - 1); v = HAG[r, c] / 10.0; return np.where(v > 6000, 0, v)
# The decks as drawn: the bridges and viaducts in the ground tiles' structure section (bake.py), read back as triangles. A city
# without LiDAR has no height above ground to lift a route onto a bridge, and LiDAR has none over water either, so trains and
# buses crossed the Harbour Bridge at the water (12 December 2026). A route on a bridge now stands on the deck drawn there.
def _tile(tx, ty, memo={}):
    if (tx, ty) in memo: return memo[tx, ty]
    f = f'{OUT}/g/{tx}_{ty}.bin.gz'; memo[tx, ty] = None
    if not os.path.exists(f): return None
    b = gzip.open(f).read()
    if b[:4] != b'LBT2': return None
    k = int.from_bytes(b[4:8], 'little'); s = json.loads(b[8:8 + k])['s']; o = 8 + k
    if 'sp' not in s or 'si' not in s: return None
    def i2(off, cnt, c):   # tools/bake/codec.py's byte planes of zigzag deltas, a column at a time
        r = cnt // c; out = np.empty((r, c), 'i4')
        for j in range(c):
            lo = np.frombuffer(b, 'u1', r, o + off + j * 2 * r).astype('i4'); hi = np.frombuffer(b, 'u1', r, o + off + j * 2 * r + r).astype('i4'); z = lo | (hi << 8)
            out[:, j] = np.cumsum((z >> 1) ^ -(z & 1)).astype('i2')
        return out
    def u(off, cnt, w):
        z = sum(np.frombuffer(b, 'u1', cnt, o + off + q * cnt).astype('i8') << (8 * q) for q in range(w)); return np.cumsum((z >> 1) ^ -(z & 1)) & ((1 << (8 * w)) - 1)
    off, cnt, t, c = s['sp']; P = i2(off, cnt, c) / 16; off, cnt, t, _ = s['si']; I = u(off, cnt, int(t[1])).reshape(-1, 3)
    V = np.column_stack([P[:, 0] + tx * TILE + TILE / 2, P[:, 2] * -1 + ty * TILE + TILE / 2, P[:, 1]])[I]   # (east, north, height) per corner
    d = (V[:, 1, 1] - V[:, 2, 1]) * (V[:, 0, 0] - V[:, 2, 0]) + (V[:, 2, 0] - V[:, 1, 0]) * (V[:, 0, 1] - V[:, 2, 1]); keep = np.abs(d) > 1e-3   # not the decks' upright sides
    V, d = V[keep], d[keep]; memo[tx, ty] = (V, d, V[:, :, 0].min(1), V[:, :, 0].max(1), V[:, :, 1].min(1), V[:, :, 1].max(1)); return memo[tx, ty]
def decks_at(x, n):
    """The heights of every deck drawn over (east, north), as the client's deck() finds the top one."""
    T = _tile(int(np.floor(x / TILE)), int(np.floor(n / TILE)))
    if T is None: return []
    V, d, x0, x1, n0, n1 = T; m = np.nonzero((x0 <= x) & (x <= x1) & (n0 <= n) & (n <= n1))[0]
    if not len(m): return []
    A, B, C, D = V[m, 0], V[m, 1], V[m, 2], d[m]
    a = ((B[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (n - C[:, 1])) / D; b = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (n - C[:, 1])) / D
    k = (a >= 0) & (b >= 0) & (a + b <= 1); return list(a[k] * A[k, 2] + b[k] * B[k, 2] + (1 - a[k] - b[k]) * C[k, 2])
RING = [(r * np.cos(t), r * np.sin(t)) for r in (3, 6, 9, 12) for t in np.arange(12) * np.pi / 6]   # a route drawn a little off its deck's line
def deck_near(x, n):
    return decks_at(x, n) or [h for dx, dn in RING for h in decks_at(x + dx, n + dn)]
def on_decks(p, on, z, may=None, gap=3, step=4.0):
    """Heights for points p along a line: where `on` (a bridge), the drawn deck there, else z. Along each run of bridge points the
    deck followed is the one nearest the last point's, starting from the ground where the run begins, so a bridge that passes
    under another stays on its own deck. Runs `gap` points apart or less are one bridge (a route that strays from the bridge's
    line for a point or two), a point between two of a run's points on a deck takes its height from them, and the deck a run is on
    carries on past its ends while the deck it is on does, within `step` metres a point and above the ground: OpenStreetMap
    tags an approach viaduct a bridge or not, and the route on it should not drop to the ground and climb again. `may` limits where
    a run may carry on to (not into a tunnel). Returns the heights and where the line is on a deck."""
    z = np.array(z, float); on = np.array(on, bool); m = len(p); may = np.ones(m, bool) if may is None else np.asarray(may, bool)
    w = np.nonzero(on)[0]
    for a, b in zip(w[:-1], w[1:]):
        if 1 < b - a <= gap + 1: on[a:b] = True
    i = 0
    while i < m:
        if not on[i]: i += 1; continue
        j = i
        while j < m and on[j]: j += 1
        prev, got = z[i], np.zeros(j - i, bool)
        for k in range(i, j):
            c = deck_near(*p[k])
            if c: prev = z[k] = min(c, key=lambda h: abs(h - prev)); got[k - i] = True
        if got.any():
            g0, g1 = i + np.argmax(got), j - 1 - np.argmax(got[::-1]); s = np.arange(g0, g1 + 1); hit = got[g0 - i:g1 - i + 1]
            z[g0:g1 + 1][~hit] = np.interp(s[~hit], s[hit], z[g0:g1 + 1][hit])
            for k0, d in ((g0, -1), (g1, 1)):
                k, prev = k0 + d, z[k0]
                while 0 <= k < m and (i <= k < j or not on[k]) and may[k]:
                    c = deck_near(*p[k]); h = min(c, key=lambda h: abs(h - prev)) if c else None
                    if h is None or abs(h - prev) > step or h < z[k] + 1: break
                    prev = z[k] = h; on[k] = True; k += d
        i = j
    return z, on
# which OpenStreetMap railways a line's tunnels and bridges are read from
FAM = {'subway': {'subway', 'light_rail'}, 'lightrail': {'light_rail', 'tram', 'subway'}, 'commuter': {'rail'}, 'silverline': set(),
       'metro': {'subway', 'rail'}, 'suburban': {'rail'}, 'intercity': {'rail'}}
# how far a line's shape may stray from the mapped track: TfNSW's run up to ~40 m off it in the city tunnels
REACH = {'suburban': 45, 'intercity': 45, 'metro': 45}
def flags(p, typ):
    if typ == 'silverline': src = [(g, br, tn) for g, c, link, br, tn, *_ in roads]
    else: src = [(g, br, tn) for g, k, br, tn, *_ in rails if k in FAM.get(typ, {'rail'})]
    t = STRtree([s[0] for s in src]); pts = shapely.points(p); idx = t.query_nearest(pts, max_distance=9 if typ == 'silverline' else REACH.get(typ, 22), all_matches=False); u = np.zeros(len(p), bool); b = np.zeros(len(p), bool)
    for i, k in idx.T:
        b[i], u[i] = src[k][1] and not src[k][2], src[k][2]
    return u, b
out = {}
for s in json.load(open(SHAPES)):
    a = np.array(s['path']); x, n = fwd(a[:, 1], a[:, 0]); g = shapely.LineString(np.column_stack([x, n])); typ = s['type']
    if typ == 'ferry': q = np.column_stack([x, n, np.zeros(len(x))]); fl = np.zeros(len(x), int)
    else:
        m = max(2, int(g.length / 18) + 1); p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(0, g.length, m))); z = height(p[:, 0], p[:, 1]); u, b = flags(p, typ)
        u = ndimage.binary_closing(ndimage.binary_opening(u, iterations=1), iterations=3); h = ndimage.median_filter(np.clip(hag(p[:, 0], p[:, 1]), 0, 45), 5); z = on_decks(p, b & ~u, z + np.where(b & ~u, h, 0), ~u)[0]; y = tunnels.levels(p, u, z, tunnels.known_for(C, fwd, typ)); z = np.where(~np.isnan(y), y, np.where(u, np.minimum(z - 12, 3 if typ in ('subway', 'metro') else z - 8), z + 0.3)); z = ndimage.gaussian_filter1d(z, 2.2, mode='nearest')
        q = np.column_stack([p, z]); fl = u.astype(int) + 2 * (b & ~u)
        keep = np.ones(m, bool)   # drop collinear points
        for k in range(1, m - 1):
            d1, d2 = q[k] - q[k - 1], q[k + 1] - q[k]
            if fl[k] == fl[k - 1] == fl[k + 1] and k % 4 and abs(d1[0] * d2[1] - d1[1] * d2[0]) < 1.2 and abs(d1[2] - d2[2]) < .15: keep[k] = False
        q, fl = q[keep], fl[keep]
    # dirs: each line's direction_id (its trips run along it in order), or -1 for a line drawn once for both directions
    R = out.setdefault(s['route'], dict(color=s['color'], name=s['name'], type=typ, lines=[], dirs=[])); R['lines'].append([round(float(v), 1) for r in zip(q[:, 0], -q[:, 1], q[:, 2], fl) for v in r]); R['dirs'].append(int(s.get('dir', -1)))
BR = [g for g, c, link, br, tn, *_ in L['road'] if br and not tn and c <= 5]; BT = STRtree(BR)
# Where a bus keeps: Australians drive on the left, and a bus in the kerbside lane. A route's shape runs down the road's middle,
# both directions along one line, so each point carries how far left of it the kerbside lane's middle lies on the road there, as
# the ground draws it (roadwidth.py): half the carriageway less 1.7 m, at least 1.6 m. The client sets the bus that far to the left
# of its way. Busways, tunnels and bridges count; paths and plazas do not.
def _cw(r):   # a road's (geometry, width, ...), from as many of osm_extract.py's fields as the layer has
    g, c, link = r[:3]; f = lambda i: r[i] if len(r) > i else ''
    return (g, *carriageway(c, link, f(7), f(8), f(9), f(12), r[15] if len(r) > 15 and isinstance(r[15], dict) else {}))
DR = [_cw(r) for r in L['road'] if r[1] <= 6 or (len(r) > 12 and r[12] == 'busway')]
DT = STRtree([d[0] for d in DR])
def kerb(p):
    k = np.full(len(p), 1.8); i, d = DT.query_nearest(shapely.points(p), max_distance=12, return_distance=True, all_matches=False)
    for (j, r) in i.T: k[j] = min(15, max(1.6, DR[r][1] / 2 - 1.7))
    return ndimage.median_filter(k, 5, mode='nearest')
# Bus routes from the city's GTFS, if the bake has one: MBTA's typical route patterns, or else each route and direction's busiest shapes
GZ = GEO + '/misc/gtfs.zip'; z = zipfile.ZipFile(GZ) if os.path.exists(GZ) else None; rd = lambda f: csv.DictReader(io.TextIOWrapper(z.open(f), 'utf-8-sig'))
BUS = {'3', '700', '701', '702', '704', '714', '715'}   # bus and the extended bus types, not school services (712)
routes = {r['route_id']: r for r in rd('routes.txt')} if z else {}; sh = collections.defaultdict(set); PER = 5
if z and 'route_patterns.txt' in z.namelist():
    pat = {r['representative_trip_id']: r for r in rd('route_patterns.txt') if r['route_pattern_typicality'] in ('1', '2', '3')}
    for t in rd('trips.txt'):
        if t['trip_id'] in pat and t['route_id'] not in out: sh[t['shape_id']].add((t['route_id'], t['direction_id']))
elif z:
    PER = 2; use = collections.Counter((t['route_id'], t['direction_id'] or '0', t['shape_id']) for t in rd('trips.txt') if t['shape_id'] and t['route_id'] not in out and routes.get(t['route_id'], {}).get('route_type') in BUS)
    top = collections.defaultdict(list)
    for (rid, d, shp), k in use.most_common(): top[rid, d].append(shp)
    for (rid, d), l in top.items():
        for shp in l[:4]: sh[shp].add((rid, d))
pts = collections.defaultdict(list)
for r in (rd('shapes.txt') if z else []):
    if r['shape_id'] in sh: pts[r['shape_id']].append((int(r['shape_pt_sequence']), float(r['shape_pt_lon']), float(r['shape_pt_lat'])))
bus = {}; busk = {}; seen = collections.defaultdict(list); XE, NE = GX0 + (GW - 1) * CELL, GN0 + (GH - 1) * CELL
for sid, v in pts.items():
    a = np.array(sorted(v)); x, n = fwd(a[:, 1], a[:, 2])
    if not ((x > GX0) & (x < XE) & (n > GN0) & (n < NE)).any(): continue   # a route elsewhere in the state
    g = shapely.LineString(np.column_stack([x, n])).simplify(3)
    for rid, d in sh[sid]:
        if routes[rid]['route_type'] not in BUS: continue
        if any(g.hausdorff_distance(o) < 25 for o in seen[rid, d]) or len(seen[rid, d]) >= PER: continue
        seen[rid, d].append(g); m = max(2, int(g.length / 30) + 1); ds = np.linspace(0, g.length, m); p = shapely.get_coordinates(shapely.line_interpolate_point(g, ds)); sp = shapely.points(p); on = np.zeros(m, bool)
        near = BT.query_nearest(sp, max_distance=9, all_matches=False)
        for i, k in near.T:
            e = BR[k]; s0 = e.project(sp[i]); q0, q1 = e.interpolate(max(0, s0 - 5)), e.interpolate(min(e.length, s0 + 5)); d1 = np.array([q1.x - q0.x, q1.y - q0.y]); d2 = p[min(i + 1, m - 1)] - p[max(i - 1, 0)]
            on[i] = abs(d1 @ d2) > 0.9 * (np.hypot(*d1) * np.hypot(*d2) + 1e-9)
        yy, on = on_decks(p, on, height(p[:, 0], p[:, 1]) + ndimage.median_filter(np.clip(hag(p[:, 0], p[:, 1]), 0, 50), 3)); yy += .3; vs = [(shapely.line_locate_point(g, shapely.points(c)), c, -1) for c in shapely.get_coordinates(g)] + [(ds[i], p[i], yy[i]) for i in np.where(on)[0]]; vs.sort(key=lambda v: v[0]); L_ = []
        for sd, c, y in vs:
            j = int(round(sd / g.length * (m - 1))); y = y if y >= 0 else (yy[j] if on[j] else -1); L_ += [int(round(c[0])), int(round(-c[1])), round(float(y), 1) if y >= 0 else -1]
        bus.setdefault(rid, []).append([int(d)] + L_); busk.setdefault(rid, []).append([int(round(v * 10)) for v in kerb(np.array(L_).reshape(-1, 3)[:, :2] * [1, -1])])
# the bus routes by id: a shape several routes share gives them in a set's order, which changes from run to run
bus = dict(sorted(bus.items())); busk = {k: busk[k] for k in bus}
# kerb: for each bus line, at each of its points, the kerbside lane's distance left of the line, in tenths of a metre
json.dump(dict(rail=out, bus=bus, kerb=busk), open(OUT + '/shapes.json', 'w'), separators=(',', ':')); print(len(out), len(bus), sum(len(b) for v in bus.values() for b in v))
