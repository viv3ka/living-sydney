"""Federation Square's roofs from the City of Melbourne's 3D Point Cloud 2018 (CC BY 4.0): writes tools/bake/cities/
melbourne_federation_square_roofs.json, which cities/melbourne_federation_square.py reads.

  CITY=melbourne .geo/venv/bin/python tools/dev/square_roofs.py <folder holding the two .las tiles; see square_levels.py>

Each building gets the outline of its roof as the survey shows it, and the flat facets the roof is folded into. The facets are found
by halving: a roof is cut along whichever straight line lets two planes fit its points best, and each piece again, until a cut gains
little. The planes meet or step at the cuts as the points say.
"""
import json, math, os, sys
import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, box as rect
from shapely.ops import split
from shapely.geometry.polygon import orient
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from square_levels import points, S

STEP = .5
# building: (roof points stand above this level, most facets, the outline is taken from the survey)
ROOFS = dict(SHARD=(24, 2, True), DEAKIN_NW=(33.8, 1, True), DEAKIN_W=(28, 5, True), DEAKIN_E=(28, 4, True), SLOT=(27, 2, False), ATRIUM=(27, 5, True), CROSSBAR=(28, 1, True), EDGE=(22, 3, True),
             NGV=(30, 9, True), YARRA=(26, 3, False), YARRA_TOP=(30, 1, False), HOTEL_W=(21, 2, True), HOTEL_TALL=(26, 1, True), PASSAGE_ROOF=(14.6, 4, False))


def plane(P):
    """The plane (z at the middle, slope along b, slope along a) under most of the points, the middle, and what each point misses it by."""
    c = P[:, :2].mean(0); A = np.column_stack([np.ones(len(P)), P[:, :2] - c]); w = np.ones(len(P))
    for _ in range(8): k = np.linalg.lstsq(A * w[:, None], P[:, 2] * w, rcond=None)[0]; r = P[:, 2] - A @ k; w = 1 / np.sqrt(1 + (r / .15) ** 2)
    return k, c, r


def cost(r): return np.minimum(abs(r), 1.0).sum()


def best_cut(P):
    """The line (normal's angle, offset) that lets two planes fit best, and the cost left."""
    best = (np.inf, None); Z = P[np.random.default_rng(1).permutation(len(P))[:1500]]
    for t in np.radians(np.arange(0, 180, 7.5)):
        u = Z[:, 0] * math.cos(t) + Z[:, 1] * math.sin(t)
        for q in np.linspace(.08, .92, 22):
            o = np.quantile(u, q); m = u < o
            if m.sum() < 60 or (~m).sum() < 60: continue
            k = cost(quick(Z[m])) + cost(quick(Z[~m]))
            if k < best[0]: best = (k, (t, o))
    return best[1], best[0] * len(P) / len(Z)


def quick(P):
    A = np.column_stack([np.ones(len(P)), P[:, :2] - P[:, :2].mean(0)]); k = np.linalg.lstsq(A, P[:, 2], rcond=None)[0]; r = P[:, 2] - A @ k
    m = abs(r) < 2.5 * np.median(abs(r)) + .05; k = np.linalg.lstsq(A[m], P[m, 2], rcond=None)[0]; return P[:, 2] - A @ k


def facets(ring, P, most):
    """The roof's pieces: [polygon, plane, middle, points]."""
    out = [[Polygon(ring), *plane(P)[:2], P]]
    while len(out) < most:
        gain = []
        for i, (q, k, c, p) in enumerate(out):
            if len(p) < 200 or q.area < 60: gain.append((0, i, None)); continue
            cut, left = best_cut(p); gain.append((cost(p[:, 2] - np.column_stack([np.ones(len(p)), p[:, :2] - c]) @ k) - left, i, cut))
        g, i, cut = max(gain, key=lambda e: e[0])
        if cut is None or g < 12: break
        q, _, _, p = out.pop(i); t, o = cut; n = np.array([math.cos(t), math.sin(t)]); d = np.array([-n[1], n[0]]); two = [h for h in shapely.get_parts(split(q, LineString([n * o + d * 400, n * o - d * 400]))) if h.area > 3]
        for h in two:
            m = shapely.contains_xy(h, p[:, 0], p[:, 1])
            if m.sum() > 20: out.append([h, *plane(p[m])[:2], p[m]])
    return out


def outline(Q, name, low, rings):
    """The edge of what stands above low, near the building's old ring and no nearer to another's."""
    old = Polygon(rings[name]); b0, a0, b1, a1 = old.buffer(4).bounds; nb, na = int((b1 - b0) / STEP), int((a1 - a0) / STEP); X, Y = np.meshgrid(b0 + (np.arange(nb) + .5) * STEP, a0 + (np.arange(na) + .5) * STEP)
    T = cKDTree(Q[:, :2]); d, i = T.query(np.column_stack([X.ravel(), Y.ravel()]), k=3); up = (np.median(Q[i, 2], axis=1) > low).reshape(X.shape); pt = shapely.points(X, Y)
    mine = shapely.distance(old, pt); near = np.min([shapely.distance(Polygon(r), pt) for n, r in rings.items() if n != name], axis=0); up &= (mine < 3.5) & (mine <= near)
    if name == 'DEAKIN_W': up |= shapely.contains_xy(Polygon(rings['DEAKIN_NW']), X, Y)
    up = ndimage.binary_closing(np.pad(up, 4), iterations=2)[4:-4, 4:-4]; up = ndimage.binary_opening(up, iterations=2)
    g = shapely.union_all([rect(b0 + i * STEP, a0 + j * STEP, b0 + (i + 1) * STEP, a0 + (j + 1) * STEP) for j, i in zip(*np.nonzero(up))]); g = max(shapely.get_parts(g), key=lambda h: h.area)
    g = Polygon(g.exterior).buffer(1, join_style='mitre').buffer(-2, join_style='mitre').buffer(1, join_style='mitre'); return orient(max(shapely.get_parts(g), key=lambda h: h.area).simplify(1.1))


if __name__ == '__main__':
    Q = points(sys.argv[1]); rings = {n: S.OLD[n] for n in ROOFS}; out = {}
    for name, (low, most, traced) in ROOFS.items():
        ring = outline(Q, name, low, rings) if traced else Polygon(rings[name]); inner = ring.buffer(-.9)
        P = Q[shapely.contains_xy(inner, Q[:, 0], Q[:, 1]) & (Q[:, 2] > low)]
        if name == 'YARRA': P = P[P[:, 1] > -46]                       # trees overhang its south side
        if name in ('DEAKIN_W', 'YARRA'): top = S.OLD['DEAKIN_NW' if name == 'DEAKIN_W' else 'YARRA_TOP']; P = P[~shapely.contains_xy(Polygon(top).buffer(1), P[:, 0], P[:, 1])]
        fs = facets(ring, P, most); r = np.concatenate([plane(p)[2] for *_, p in fs]); old = Polygon(rings[name])
        out[name] = dict(ring=[[round(v, 1) for v in c] for c in ring.exterior.coords[:-1]], facets=[dict(ring=[[round(v, 1) for v in c] for c in orient(q).exterior.coords[:-1]], at=[round(float(v), 2) for v in c], z=round(float(k[0]), 2), slope=[round(float(v), 4) for v in k[1:]]) for q, k, c, _ in fs])
        print('%-13s corners %2d, area %5.0f (was %5.0f), facets %d, half the points within %.2f m, nine in ten within %.2f' % (name, len(ring.exterior.coords) - 1, ring.area, old.area, len(fs), *np.quantile(abs(r), (.5, .9))), 'levels', [f['z'] for f in out[name]['facets']])
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake', 'cities', 'melbourne_federation_square_roofs.json')
    s = json.dumps(out, separators=(',', ':')).replace('},"', '},\n"'); open(here, 'w').write(s + '\n'); print(len(s), 'bytes')
