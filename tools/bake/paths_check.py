"""Checks of the walking and riding network in a baked city's p tiles (paths.py; docs/ACTIVE_TRAVEL_PLAN.md, workstream N).

  python tools/bake/paths_check.py CITY_DIR STATE [OUT.json]

Routes each of the city's ROUTES on the graph the tiles make, and the same route on OpenStreetMap's own ways (their centrelines,
joined where OpenStreetMap joins them, with the same rules for who may go where), which is the map-measured length: a route on
the network should be within 5% of it. Says how much of the walking network hangs together. STATE is the bake state paths.py
keeps (`paths.py state`), for OpenStreetMap's ways.
"""
import collections, glob, json, math, os, pickle, sys
import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptile, paths

# (mode, what, from (lat, lon), to, through (lat, lon) or None)
ROUTES = {
    'sydney': [
        ('walk', 'Town Hall station to the Opera House forecourt', (-33.87318, 151.20694), (-33.85830, 151.21452), None),
        ('walk', 'across the Harbour Bridge on its eastern walkway', (-33.85700, 151.20640), (-33.84720, 151.21180), (-33.85090, 151.21110)),
        ('ride', 'across the Harbour Bridge on its western cycleway', (-33.85905, 151.20600), (-33.84530, 151.21140), (-33.85060, 151.21060)),
    ],
    'melbourne': [
        ('walk', 'Flinders Street Station to the MCG over William Barak Bridge', (-37.81782, 144.96702), (-37.81880, 144.98270), (-37.81845, 144.97820)),
    ],
}
THROUGH = {   # a route's `through` point must be on the way of this name (OpenStreetMap) or within 6 m of it (the network)
    'across the Harbour Bridge on its eastern walkway': 142518149,
    'across the Harbour Bridge on its western cycleway': 142518156,
    'Flinders Street Station to the MCG over William Barak Bridge': 8038239,
}
SNAP = 60.0   # metres: a route starts and ends at the nearest node that its mode may use within this


def load(city):
    links = []
    for f in sorted(glob.glob(f'{city}/p/*.bin.gz')): links += ptile.unpack(f)
    return links


class Graph:
    def __init__(g, nodes, a, b, w, xy, info=None):
        """Edges a -> b of length w (the shortest where two join the same nodes); info[(a, b)] says what each edge is."""
        n = len(nodes); g.xy = xy; g.n = n; g.info = info or {}
        best = {}
        for u, v, d in zip(a, b, w):
            if (u, v) not in best or d < best[u, v]: best[u, v] = d
        k = np.array(list(best.keys()), int).reshape(-1, 2); g.w = best
        g.M = coo_matrix((np.array(list(best.values())), (k[:, 0], k[:, 1])), shape=(n, n)).tocsr()

    def line(g, path):
        """The route's points on the map (east, north): each edge's own line where it has one."""
        out = []
        for u, v in zip(path, path[1:]):
            c = g.info.get((u, v)); out.append(c if c is not None else np.array([g.xy[u], g.xy[v]]))
        return np.vstack(out) if out else np.zeros((0, 2))

    def route(g, s, t):
        d, pred = dijkstra(g.M, indices=s, return_predecessors=True, limit=20000)
        if not np.isfinite(d[t]): return None, []
        path = [t]
        while path[-1] != s: path.append(pred[path[-1]])
        return float(d[t]), path[::-1]

    def nearest(g, xy, ok=None):
        dd = np.hypot(*(g.xy - xy).T)
        if ok is not None: dd = np.where(ok, dd, np.inf)
        i = int(np.argmin(dd)); return (i, float(dd[i])) if dd[i] <= SNAP else (None, float(dd[i]))


def network(links, mode):
    """The graph of the links a mode may use: nodes are (key, east, height, south), each link an edge as long as its walk."""
    ids = {}; a, b, w = [], [], []; info = {}
    def node(L, e):
        p = L['line'][0 if e == 0 else -1]; k = (L['ends'][e], p[0], p[1], p[2])
        if k not in ids: ids[k] = len(ids)
        return ids[k]
    for L in links:
        if not L[mode]: continue
        u, v = node(L, 0), node(L, 1); ln = L['line'][-1][3]; c = np.array(L['line'])[:, [0, 2]] * [1, -1]
        a.append(u); b.append(v); w.append(max(ln, 1e-3)); info[u, v] = c
        if mode == 'walk' or not L['oneway']: a.append(v); b.append(u); w.append(max(ln, 1e-3)); info[v, u] = c[::-1]
    xy = np.zeros((len(ids), 2))
    for (k, e, h, s), i in ids.items(): xy[i] = (e, -s)
    return Graph(ids, np.array(a), np.array(b), np.array(w), xy, info), ids


def osm_graph(S, mode):
    """OpenStreetMap's own ways as a graph (their centrelines, joined at shared nodes), for the map-measured length."""
    keys = {}; a, b, w = [], [], []
    for r in S['road']:
        g, c, link, br, tn, ly, name, ln, ow, svc, ref, sw_, hw, ms, tl, x, pt = r[:17]
        oid, t = pt
        if c <= 6:
            bike, foot = t.get('bicycle'), t.get('foot'); closed = t.get('access') in ('no', 'private')
            if mode == 'walk': ok = (c >= 2 or paths.yes(foot)) and foot not in paths.NO and not (closed and not paths.yes(foot)) and hw != 'busway'
            else: ok = paths.yes(bike) or (bike not in paths.NO and not closed and c != 0 and hw != 'busway')
            dr = paths.drive(ow, x, hw) if mode == 'ride' and t.get('oneway:bicycle') != 'no' else 0
        else:
            wk, rd = paths.access(hw, t); ok = wk if mode == 'walk' else rd and hw != 'steps'
            o1 = t.get('oneway:bicycle') or t.get('oneway', '')
            dr = 0 if mode == 'walk' else 1 if o1 in ('yes', '1', 'true') else -1 if o1 == '-1' else 0
        if not ok: continue
        co = shapely.get_coordinates(g)
        for p, q in zip(co[:-1], co[1:]):
            u = keys.setdefault(paths.vk(*p), len(keys)); v = keys.setdefault(paths.vk(*q), len(keys)); d = float(np.hypot(*(q - p)))
            if dr >= 0: a.append(u); b.append(v); w.append(max(d, 1e-3))
            if dr <= 0: a.append(v); b.append(u); w.append(max(d, 1e-3))
    xy = np.zeros((len(keys), 2))
    for (kx, ky), i in keys.items(): xy[i] = (kx / 16, ky / 16)
    return Graph(keys, np.array(a), np.array(b), np.array(w), xy)


def way_points(S, oid):
    for r in S['road']:
        if r[16][0] == oid: return shapely.get_coordinates(r[0])
    return None


def run(G, A, B, V=None):
    """Route A -> (V ->) B on graph G: (metres, path of nodes)."""
    stops = [A] + ([V] if V is not None else []) + [B]; total, path = 0.0, []
    for s, t in zip(stops, stops[1:]):
        d, p = G.route(s, t)
        if d is None: return None, []
        total += d; path += p if not path else p[1:]
    return total, path


def check(city, ST, out=None):
    from geo import fwd
    cid = os.environ.get('CITY') or 'sydney'
    S = pickle.load(open(ST, 'rb')); links = load(city)
    rep = {'links': len(links), 'routes': [], 'walking': {}}
    graphs = {}
    for mode, what, A, B, V in ROUTES.get(cid, []):
        if mode not in graphs: graphs[mode] = (network(links, mode)[0], osm_graph(S, mode))
        G, O = graphs[mode]
        pa, pb = np.array(fwd(A[1], A[0]), float), np.array(fwd(B[1], B[0]), float)
        pv = np.array(fwd(V[1], V[0]), float) if V else None
        oid = THROUGH.get(what)
        if oid:   # the through point, on the named way: its nearest vertex there
            wp = way_points(S, oid)
            if wp is not None and pv is not None: pv = wp[np.argmin(np.hypot(*(wp - pv).T))]
        r = {'mode': mode, 'what': what}
        for name, g in (('network', G), ('map', O)):
            a, da = g.nearest(pa); b, db = g.nearest(pb)
            if a is None or b is None:
                r[name] = {'error': f'no node within {SNAP} m', 'snap': [da, db]}; continue
            d, path = run(g, a, b)
            r[name] = {'metres': None if d is None else round(d, 1), 'snap': [round(da, 1), round(db, 1)], 'nodes': len(path)}
            if path and pv is not None:   # how near the route passes to the through point (on the bridge's own way)
                r[name]['through'] = round(float(shapely.distance(shapely.linestrings(g.line(path)), shapely.points(pv))), 1)
        n, m = r['network'].get('metres'), r['map'].get('metres')
        if n and m: r['ratio'] = round(n / m, 4); r['within 5%'] = abs(n / m - 1) <= 0.05
        if pv is not None: r['passes through'] = r['network'].get('through', 99) <= 8.0 and r['map'].get('through', 99) <= 8.0
        rep['routes'].append(r); print(json.dumps(r), flush=True)
    # how much of the walking network hangs together
    G, ids = network(links, 'walk')
    nc, lab = connected_components(G.M, directed=False)
    length = collections.Counter()
    for L in links:
        if L['walk']:
            p = L['line'][0]; length[lab[ids[(L['ends'][0], p[0], p[1], p[2])]]] += L['line'][-1][3]
    tot = sum(length.values()); big = length.most_common(1)[0][1] if length else 0
    rep['walking'] = {'km': round(tot / 1000, 1), 'components': int(nc), 'share in the largest': round(big / max(tot, 1), 4),
                      'components under 100 m': sum(1 for v in length.values() if v < 100)}
    print(json.dumps(rep['walking']), flush=True)
    geo = S['GEO']
    if os.path.exists(f'{geo}/paths/councils.pkl'): rep['councils'] = councils(links, f'{geo}/paths/councils.pkl')
    if os.path.exists(f'{geo}/paths/waverley.pkl') and os.path.exists(f'{geo}/paths/councils.pkl'):
        rep['waverley'] = waverley(links, f'{geo}/paths/waverley.pkl', f'{geo}/paths/councils.pkl'); print(json.dumps(rep['waverley']), flush=True)
    rep['size'] = {'p tiles': len(glob.glob(f'{city}/p/*.bin.gz')), 'MB': round(sum(os.path.getsize(f) for f in glob.glob(f'{city}/p/*.bin.gz')) / 1e6, 2)}
    print(json.dumps(rep['size']), flush=True)
    if out: json.dump(rep, open(out, 'w'), indent=1)
    return rep


def flat(L):
    """A link's line on the map, (east, north)."""
    return np.array(L['line'])[:, [0, 2]] * [1, -1]


def councils(links, path):
    """Kilometres of footpath beside streets in each council area: mapped as their own ways, from a tag on the street, and
    inferred; and the other walking ways, for scale. A link counts where its middle is."""
    C = pickle.load(open(path, 'rb'))['councils']; tree = shapely.STRtree([g for n, g in C])
    W = [L for L in links if L['walk']]
    mids = shapely.points(np.array([flat(L)[len(L['line']) // 2] for L in W]))
    where = np.full(len(W), -1); pi, ci = tree.query(mids, predicate='within'); where[pi] = ci
    rows = collections.defaultdict(collections.Counter)
    for L, c in zip(W, where):
        name = C[c][0] if c >= 0 else '(outside a council area)'; km = L['line'][-1][3] / 1000
        if L['kind'] == 'footpath': rows[name][('mapped', 'tagged', 'inferred')[2 - L['mapped']]] += km
        else: rows[name]['other walking ways'] += km
    out = {n: {k: round(v, 1) for k, v in sorted(r.items())} for n, r in sorted(rows.items(), key=lambda kv: -sum(kv[1].values()))}
    tot = collections.Counter()
    for r in rows.values(): tot.update(r)
    out['(all)'] = {k: round(v, 1) for k, v in sorted(tot.items())}
    print(json.dumps(out['(all)']), flush=True)
    return out


def waverley(links, path, cpath):
    """The footpaths the network infers in Waverley, measured against the council's own register of its footpaths (their
    outlines): how much of the inferred length lies on a registered footpath (within REACH of its outline), and how much of
    the register's area has a footpath of the network (any) or an inferred one running in it."""
    REACH = 1.5
    reg = pickle.load(open(path, 'rb'))['footpaths']; C = dict(pickle.load(open(cpath, 'rb'))['councils'])
    wav = C.get('Waverley')
    polys = []
    for f in reg:
        g = shapely.polygons(f['c']) if len(f['c']) >= 4 else None
        if g is None: continue
        polys.append((g if g.is_valid else g.buffer(0), f['width']))
    R = shapely.union_all([g for g, w in polys]); near = R.buffer(REACH)
    x0, y0, x1, y1 = wav.bounds; shapely.prepare(wav)
    foot = [L for L in links if L['kind'] == 'footpath']
    mid = np.array([flat(L)[len(L['line']) // 2] for L in foot]).reshape(-1, 2)
    foot = [L for L, (x, y) in zip(foot, mid) if x0 - 500 < x < x1 + 500 and y0 - 500 < y < y1 + 500]
    foot = [L for L, hit in zip(foot, shapely.intersects(wav, [shapely.linestrings(flat(L)) for L in foot])) if hit]
    def km(ls, within=None):
        g = shapely.union_all([shapely.intersection(shapely.linestrings(flat(L)), wav) for L in ls]) if ls else shapely.GeometryCollection()
        return g.length / 1000 if within is None else shapely.intersection(g, within).length / 1000
    out = {'register': {'footpaths': len(polys), 'square km': round(R.area / 1e6, 3)}}
    for name, m in (('inferred', 0), ('tagged', 1), ('mapped', 2)):
        ls = [L for L in foot if L['mapped'] == m]; tot = km(ls)
        out[name] = {'km': round(tot, 1), 'on a registered footpath': round(km(ls, near) / tot, 3) if tot else None}
    walk = [L for L in links if L['walk'] and L['kind'] in ('footpath', 'path', 'shared', 'mall')]
    wm = np.array([flat(L)[len(L['line']) // 2] for L in walk]).reshape(-1, 2)
    walk = [L for L, (x, y) in zip(walk, wm) if x0 - 500 < x < x1 + 500 and y0 - 500 < y < y1 + 500]
    for name, ls in (('any footpath or path', walk), ('inferred', [L for L in foot if L['mapped'] == 0])):
        cover = shapely.union_all([shapely.buffer(shapely.linestrings(flat(L)), REACH) for L in ls]) if ls else shapely.GeometryCollection()
        hit = sum(1 for g, w in polys if g.intersection(cover).area > 0.5 * g.area)
        out['register'][f'footpaths at least half within {REACH} m of ' + name] = round(hit / len(polys), 3)
    # widths: what the register says where the network infers a 2.2 m or 1.7 m footpath
    wd = collections.defaultdict(list); tree = shapely.STRtree([g for g, w in polys])
    for L in foot:
        if L['mapped'] != 0 or not L['width']: continue
        m = shapely.points(flat(L)[len(L['line']) // 2]); j = tree.query_nearest(m, max_distance=REACH)
        if len(j) and polys[int(j[0])][1]: wd[L['width']].append(polys[int(j[0])][1])
    out['widths'] = {f'inferred {w} m': {'links': len(v), "register's median": round(float(np.median(v)), 2)} for w, v in wd.items()}
    return out


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    check(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
