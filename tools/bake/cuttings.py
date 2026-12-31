"""Finer ground where a railway runs in a cutting or on a bank.

The ground is drawn on a 31.25 m grid (bake.py), wider than most cuttings, so a railway 6 m down came out level with the street
over it, and stopped at each road that crossed it. Where a finer ground model differs from the drawn ground beside a railway,
the cells there are drawn in K by K smaller ones; everywhere else the ground is as it was. A fine cell's edge against a coarse
one keeps the coarse one's straight line, so no gap opens between them.

Fine(idx, z): idx, the grid's cells (row = north, column = east), each -1 or its number; z (cells, K + 1, K + 1), its nodes.
`height` is the ground as drawn over both. cuts.bin, written for the client (web/src/engine/cuts.ts) and shapes.py: 'LBC1', K and
the number of cells (u4 each), each cell's south-west node in height.bin's grid (u4), then every cell's nodes in 1/16 m (i2), rows south to north.
"""
import glob, gzip, os, struct
import numpy as np, shapely
from scipy import ndimage
from conform import tri

K = 8            # 3.9 m cells: about the 5 m of the ground model they are read from
NEAR = 25.0      # metres from a railway's line that a cell must come within
DEEP = 1.5       # metres the fine ground must differ from the drawn ground, somewhere in the cell
EDGE = 0.75      # and the metres it may still differ by at the edge of the fine cells, or they reach one cell further,
GROW = 2         # this many times at most
LID = 120.0      # the longest tunnel taken for a street over a cutting
HALF = 9.0       # metres either side of a track that a lid covers
WALL = 5.6       # metres past a lid's ends that its walls stand, clear of the bank the fine cells make there
BANK, FALL = 14.0, 0.6   # metres beside a lid, along its tracks, that earth is banked up to it, and how steeply that falls
SLAB = np.linspace(0, WALL + 5, 6)   # the strips, in from the wall, that a lid's top there is laid in: a fine cell past the lid's own edge, where the ground is up to the street
STEP = 4.0       # metres between the points a road's or a track's grade is read at
ASIDE = 5.0      # metres from its middle, away from a railway close beside it, that a road's level is read
INWARD = 8.0     # metres towards the track beside it that a track's level is read: Richmond's bank is blurred that far in
EASE = 5.0       # metres past a road's or a track's edge in which its grade gives way to the ground beside it
BLEND = 14.0     # metres in from the fine cells' edge over which they come away from the coarse ground


class Fine:
    def __init__(s, idx, z): s.idx, s.z, s.k = idx, z, z.shape[1] - 1

    def cells(s, i, j):
        """The numbers of cells (column i, row j), -1 where the ground is coarse or outside the grid."""
        i, j = np.asarray(i, int), np.asarray(j, int); ok = (i >= 0) & (j >= 0) & (i < s.idx.shape[1]) & (j < s.idx.shape[0])
        return np.where(ok, s.idx[np.clip(j, 0, s.idx.shape[0] - 1), np.clip(i, 0, s.idx.shape[1] - 1)], -1)


def height(G, fine, cell, ox, on, x, n):
    """Height of the ground as drawn from grid G and its fine cells."""
    h = tri(G, cell, ox, on, x, n)
    if fine is None: return h
    fx, fn = (np.asarray(x, float) - ox) / cell, (np.asarray(n, float) - on) / cell; i, j = np.floor(fx).astype(int), np.floor(fn).astype(int); c = fine.cells(i, j)
    if not (c >= 0).any(): return h
    a, b = (fx - i) * fine.k, (fn - j) * fine.k; u, v = np.minimum(a.astype(int), fine.k - 1), np.minimum(b.astype(int), fine.k - 1); a, b = a - u, b - v; z, q = fine.z, np.maximum(c, 0)
    h00, h10, h01, h11 = z[q, v, u], z[q, v, u + 1], z[q, v + 1, u], z[q, v + 1, u + 1]
    return np.where(c >= 0, np.where(a + b > 1, h11 + (a - 1) * (h11 - h01) + (b - 1) * (h11 - h10), h00 + a * (h10 - h00) + b * (h01 - h00)), h)


def sampler(files, inv):
    """The ground model's height at (east, north), NaN where no file covers it. Files in degrees, as the WCS gives them."""
    import rasterio
    R = []
    for f in files:
        with rasterio.open(f) as r: a = r.read(1).astype('f8'); a[(a < -50) | (a > 3000) | (a == 0)] = np.nan   # the model gives 0 to the metre where it was not surveyed, and says so nowhere: taken for ground, it sank railways to the sea
        if np.isfinite(a).any(): R.append((a, ~r.transform, r.bounds))
    def at(x, n):
        lon, lat = inv(np.asarray(x, float), np.asarray(n, float)); out = np.full(np.shape(lon), np.nan)
        if not lon.size: return out
        w, e, s, t = lon.min(), lon.max(), lat.min(), lat.max()
        for a, T, b in R:
            if w > b.right or e < b.left or s > b.top or t < b.bottom: continue   # a city has hundreds of files, and a cell lies in one or two
            c, r = T * (lon, lat); c, r = c - .5, r - .5; ok = (c >= 0) & (r >= 0) & (c < a.shape[1] - 1) & (r < a.shape[0] - 1) & np.isnan(out)
            c, r = np.where(ok, c, 0), np.where(ok, r, 0); i, j = c.astype(int), r.astype(int); u, v = c - i, r - j
            out = np.where(ok, (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v, out)
        return out
    return at


def lids(rails):
    """Railway tunnels that are only a street carried over a cutting: up to LID metres, and no part of a longer one. OpenStreetMap
    maps South Yarra's crossings so, with no bridge on the street, and a bare-earth model has the street's deck taken off.
    rails: (line, kind, bridge, tunnel, ...). Trams' are left out."""
    T = [r[0] for r in rails if r[3] and r[1] not in ('tram', 'light_rail')]; key = lambda c: (round(c[0], 1), round(c[1], 1)); ends = {}
    for g in T:
        for c in (g.coords[0], g.coords[-1]): ends[key(c)] = ends.get(key(c), 0) + 1
    return [g for g in T if g.length <= LID and all(ends[key(c)] == 1 for c in (g.coords[0], g.coords[-1]))]


class Lids:
    """The streets carried over cuttings: the ground each covers (P), that with the walls at its ends (outer), and their level."""
    def __init__(s, lids):
        s.lines = list(lids); U = shapely.union_all([g.buffer(HALF, cap_style='flat') for g in lids]) if lids else shapely.Polygon()
        # tracks side by side are under one street, whose edges run straight across them all
        s.P = [p.convex_hull for p in shapely.get_parts(U.buffer(2).buffer(-2)) if not p.is_empty]; s.known = [None] * len(s.P); s.outer = []; s.side = []   # side: the ground beside each, not past its ends
        for p in s.P:
            E = [_longer(g, WALL) for g in lids if g.intersects(p)]; s.outer.append(shapely.union_all([p] + [g.buffer(HALF, cap_style='flat') for g in E]).convex_hull)
            s.side.append(shapely.union_all([g.buffer(HALF + BANK, cap_style='flat') for g in lids if g.intersects(p)]))
        for p in s.P + s.outer + s.side: shapely.prepare(p)

    def level(s, k, x, n):
        """The level of street k at (east, north): that of the roads over it, or of its banks if it has none."""
        kx, kn, kz = s.known[k]; x, n = np.asarray(x, float), np.asarray(n, float)
        w = 1 / ((x[..., None] - kx) ** 2 + (n[..., None] - kn) ** 2 + 4) ** 1.5; return (w * kz).sum(-1) / w.sum(-1)


def _longer(g, d):
    """Line g carried straight on d metres past both ends."""
    c = shapely.get_coordinates(g)[:, :2]; a, b = c[0] - c[1], c[-1] - c[-2]
    return shapely.LineString(np.vstack([c[0] + a / np.hypot(*a) * d, c, c[-1] + b / np.hypot(*b) * d]))


def _points(g):
    """Points along line g, STEP metres apart or a little less."""
    return shapely.get_coordinates(shapely.line_interpolate_point(g, np.linspace(0, g.length, max(2, int(np.ceil(g.length / STEP)) + 1))))


class _Near:
    """Shapes to be asked which of them lie near another, in the order given."""
    def __init__(s, of):
        s.of = list(of); s.tree = shapely.STRtree(s.of); b = shapely.total_bounds(s.of) if s.of else np.zeros(4); s.span = float(np.hypot(b[2] - b[0], b[3] - b[1])) + 1 if s.of else 0.0

    def within(s, g, d): return np.sort(s.tree.query(g, predicate='dwithin', distance=d)).tolist() if s.of else []


def _grade(g, at, across, median, sigma, tracks=None, beside=None):
    """Points along line g every STEP metres and the level it runs at: the ground model's, its wobble from point to point smoothed
    out, and straight across what the model has wrong there: a lid, where it has the cutting's floor, or a railway bridge.
    tracks: beside one of these the level is read up to ASIDE metres further from it, as the model blurs the cutting into the street.
    beside: the other tracks and bridges, but for the one it runs onto, for a track: its level is read up to INWARD metres towards the nearest, off the edge of the bank or the cutting's foot."""
    p = r = _points(g); m = len(p)
    if tracks is not None:
        l = shapely.shortest_line(shapely.points(p), tracks); d = shapely.length(l); t = shapely.get_coordinates(l).reshape(m, 2, 2)[:, 1]
        r = p + (p - t) / np.maximum(d, 1e-6)[:, None] * (np.clip((20 - d) / 8, 0, 1) * (d > HALF / 2) * ASIDE)[:, None]
    if beside is not None and not beside.is_empty:
        v = np.diff(shapely.get_coordinates(shapely.shortest_line(shapely.points(p), beside)).reshape(m, 2, 2), axis=1)[:, 0]; u = np.gradient(p, axis=0); u /= np.hypot(*u.T)[:, None] + 1e-9
        v -= (v * u).sum(1)[:, None] * u; d = np.hypot(*v.T); r = p + v * (np.minimum(d, INWARD) / np.maximum(d, 1e-6) * (d < 12))[:, None]
    z = np.array(at(r[:, 0], r[:, 1]), float)
    q = shapely.points(p); bad = ~np.isfinite(z)
    for a in across: bad |= shapely.dwithin(q, a, 6)
    if bad.all(): return p, None
    i = np.arange(m); z = np.interp(i, i[~bad], z[~bad])
    return p, ndimage.gaussian_filter1d(ndimage.median_filter(z, min(median, m) | 1, mode='nearest'), sigma, mode='nearest')


def _along(at, tracks, reach=30.0, sigma=6.0):
    """at, averaged along the nearest track within reach of it, so a bank or a wall runs evenly beside the railway, as built, and
    keeps its shape across it."""
    if not tracks: return at
    tree = shapely.STRtree(tracks); D = np.arange(-12, 13, 4.0); W = np.exp(-(D / sigma) ** 2 / 2)
    def f(x, n):
        z = np.array(at(x, n), float); x, n = np.broadcast_arrays(np.asarray(x, float), np.asarray(n, float)); X, N, out = x.ravel(), n.ravel(), z.ravel().copy()
        a, b = tree.query_nearest(shapely.points(X, N), max_distance=reach, all_matches=False)
        if not len(a): return z
        g = np.array(tracks, object)[b]; s = shapely.line_locate_point(g, shapely.points(X[a], N[a])); L = shapely.length(g)
        s0, s1 = np.maximum(s - 4, 0), np.minimum(s + 4, L); u = shapely.get_coordinates(shapely.line_interpolate_point(g, s1)) - shapely.get_coordinates(shapely.line_interpolate_point(g, s0)); u /= np.hypot(*u.T)[:, None] + 1e-9
        v = at(X[a, None] + u[:, :1] * D, N[a, None] + u[:, 1:] * D); ok = np.isfinite(v)
        m = np.where(ok, v, 0) @ W / np.maximum(ok @ W, 1e-9); out[a] = np.where(np.isfinite(out[a]) & ok.any(1), m, out[a]); return out.reshape(z.shape)
    return f


def graded(at, lids, roads, tracks, over=()):
    """at, with the ground under roads and tracks laid to a smooth grade, level across, and the streets over cuttings put back.
    roads: (line, width, class: 0 a motorway) on the ground, near the tracks; tracks: the open tracks' lines; over: the
    railway bridges', under which the model may smear a bank across the street, so a street's grade runs straight through there."""
    R = [(g, *m) for m in sorted({(w, c) for _, w, c in roads}) for g in shapely.get_parts(shapely.line_merge(shapely.union_all([g for g, w, c in roads if (w, c) == m])))]
    T = list(shapely.get_parts(shapely.line_merge(shapely.union_all(tracks)))) if tracks else []; Gd = [(g, w / 2 + 1, 5, 3) for g, w, c in R] + [(g, 2.6, 11, 5) for g in T]
    # each line is graded by what lies near it, so that a whole city takes minutes: the rest could not change it
    over = list(over); P = _Near(lids.P); O = _Near(over); N = _Near(T + lids.lines); A = _Near(T + over)
    def beside_(k, g):
        """The other tracks and bridges that are the nearest to some point of track k."""
        d = 100.0; q = shapely.points(_points(g))
        while True:
            U = shapely.union_all([A.of[i] for i in A.within(g, d) if i != k and (i < len(T) or A.of[i].distance(g) > 1)])
            if d >= A.span: return U
            far = np.inf if U.is_empty else shapely.distance(q, U).max()
            if far <= d: return U
            d = min(d * 4 if far == np.inf else far + 1, A.span)
    def grade(k, g, a, b):
        across = [O.of[i] for i in O.within(g, 6)]
        if k >= len(R): return _grade(g, at, across, a, b, None, beside_(k - len(R), g))
        n = N.within(g, 21); return _grade(g, at, [P.of[i] for i in P.within(g, 21)] + across, a, b, shapely.union_all([N.of[i] for i in n]) if len(n) else None)
    pr = [grade(k, g, a, b) for k, (g, h, a, b) in enumerate(Gd)]; ends = {}
    for k, (p, z) in enumerate(pr[:len(R)]):
        if z is not None:
            for e in (0, -1): ends.setdefault((round(p[e, 0], 1), round(p[e, 1], 1)), []).append((k, e))
    roadtree = shapely.STRtree([g for g, w, c in R]) if R else None; meet = []
    for c, v in ends.items():   # where roads meet, the main one keeps its level and the others ease to it: a side street that falls away does not take it down
        thru = [int(k) for k in roadtree.query(shapely.Point(c), predicate='dwithin', distance=.2) if pr[k][1] is not None and k not in {k for k, _ in v}]
        if len(v) + len(thru) > 1: meet.append((min(R[k][2] for k in thru + [k for k, _ in v]), c, v, thru))
    for w, c, v, thru in sorted(meet, key=lambda m: m[:2]):
        q = shapely.Point(c); known = [pr[k][1][e] for k, e in v if R[k][2] == w] + [np.interp(R[k][0].project(q), np.linspace(0, R[k][0].length, len(pr[k][1])), pr[k][1]) for k in thru if R[k][2] == w]
        level = float(np.mean(known))
        for k, e in v:
            z = pr[k][1]; i = np.arange(len(z)); i = i if e == 0 else i[::-1]; z += (level - z[e]) * np.clip(1 - i / min(8, len(z) - 1), 0, 1)
    use = [k for k in range(len(Gd)) if pr[k][1] is not None]; tree = shapely.STRtree([Gd[k][0] for k in use])
    for m, p in enumerate(lids.P):   # a street's own road gives its level
        q = [np.column_stack([a, z])[shapely.intersects(p, shapely.points(a))] for a, z in (pr[k] for k in range(len(R))) if z is not None]; q = np.concatenate(q) if q else np.zeros((0, 3))
        if not len(q):
            x0, n0, x1, n1 = p.buffer(16).bounds; x, n = (v.ravel() for v in np.meshgrid(np.arange(x0, x1, 3), np.arange(n0, n1, 3))); c = shapely.points(x, n); z = at(x, n)
            k = shapely.dwithin(c, p, 16) & ~shapely.dwithin(c, p, 4) & np.isfinite(z)
            if tracks: k &= ~shapely.dwithin(c, shapely.union_all([g for g in tracks if g.dwithin(p, 60)]), HALF + 4)
            q = np.column_stack([x, n, z])[k]
        lids.known[m] = q.T if len(q) else np.array([[0.], [0.], [np.nan]])
    beside = _along(at, T); box_ = [shapely.union(a, b).bounds for a, b in zip(lids.P, lids.side)]
    def f(x, n):
        raw = np.array(beside(x, n), float); x, n = np.broadcast_arrays(np.asarray(x, float), np.asarray(n, float)); q = shapely.points(x.ravel(), n.ravel()); z = raw.ravel().copy()
        if not len(q): return raw
        x0, x1, n0, n1 = x.min(), x.max(), n.min(), n.max(); here = [k for k, b in enumerate(box_) if x0 <= b[2] and x1 >= b[0] and n0 <= b[3] and n1 >= b[1]]
        for k, p in ((k, lids.P[k]) for k in here):   # a tunnel on a hillside has earth against its flank, not a wall; the tracks and roads beside it are laid after
            m = np.nonzero(shapely.intersects(lids.side[k], q) & ~shapely.intersects(p, q))[0]
            if len(m) and np.isfinite(lids.known[k][2]).all(): z[m] = np.maximum(z[m], lids.level(k, x.ravel()[m], n.ravel()[m]) - FALL * shapely.distance(p, q[m]))
        if len(use):
            a, b = tree.query(q, predicate='dwithin', distance=14)
            if len(a):
                top, num, den = np.zeros(len(q)), np.zeros(len(q)), np.zeros(len(q))
                for t in np.unique(b):
                    k = use[t]; g, h, *_ = Gd[k]; m = a[b == t]; d = shapely.distance(q[m], g); w = np.clip(1 - (d - h) / EASE, 0, 1); l = pr[k][1]
                    v = np.interp(shapely.line_locate_point(g, q[m]), np.linspace(0, g.length, len(l)), l); u = w / (d + 1); top[m] = np.maximum(top[m], w); num[m] += u * v; den[m] += u
                m = den > 0; z[m] = z[m] * (1 - top[m]) + top[m] * num[m] / den[m]
        for k, p in ((k, lids.P[k]) for k in here):
            m = shapely.intersects(p, q)
            if m.any() and np.isfinite(lids.known[k][2]).all(): z[m] = lids.level(k, x.ravel()[m], n.ravel()[m])
        return z.reshape(raw.shape)
    return f


def find(G, cell, ox, on, lines, at, wet=None, q=16.0):
    """The fine cells of grid G along railway lines, their heights from at(east, north). wet: geometry no fine cell may touch,
    whose shores are laid on the coarse ground."""
    gh, gw = G.shape; near = set()
    for g in lines:
        x0, n0, x1, n1 = g.bounds
        i, j = np.meshgrid(np.arange(int((x0 - NEAR - ox) // cell), int((x1 + NEAR - ox) // cell) + 1), np.arange(int((n0 - NEAR - on) // cell), int((n1 + NEAR - on) // cell) + 1))
        i, j = i.ravel(), j.ravel(); ok = (i >= 0) & (j >= 0) & (i < gw - 1) & (j < gh - 1); i, j = i[ok], j[ok]
        hit = shapely.dwithin(shapely.box(ox + i * cell, on + j * cell, ox + (i + 1) * cell, on + (j + 1) * cell), g, NEAR); near |= set(zip(j[hit].tolist(), i[hit].tolist()))
    if not near: return None
    t = np.arange(K + 1) / K; memo = {}
    def read(c):
        """A cell's fine heights and how far they are from the drawn ground, or None where the model or the land runs out."""
        if c not in memo:
            j, i = c; memo[c] = None
            if 0 <= i < gw - 1 and 0 <= j < gh - 1:
                x, n = np.meshgrid(ox + (i + t) * cell, on + (j + t) * cell); z = at(x, n)
                if np.isfinite(z).all() and not (wet is not None and wet(ox + i * cell, on + j * cell, ox + (i + 1) * cell, on + (j + 1) * cell)): memo[c] = (z, z - tri(G, cell, ox, on, x, n))
        return memo[c]
    keep = {c for c in near if read(c) and np.abs(read(c)[1]).max() > DEEP}
    for _ in range(GROW):   # past an edge where the two still differ, so the bank is not cut short
        more = set()
        for j, i in keep:
            d = np.abs(read((j, i))[1])
            for e, c in ((d[0], (j - 1, i)), (d[-1], (j + 1, i)), (d[:, 0], (j, i - 1)), (d[:, -1], (j, i + 1))):
                if c not in keep and e.max() > EDGE and read(c): more.add(c)
        if not more: break
        keep |= more
    if not keep: return None
    order = sorted(keep); idx = np.full((gh - 1, gw - 1), -1, 'i4'); z = np.empty((len(order), K + 1, K + 1))
    for m, (j, i) in enumerate(order): idx[j, i] = m
    for m, (j, i) in enumerate(order):
        a, d = read((j, i)); x, n = np.meshgrid(t, t); far = np.full(x.shape, BLEND)
        for b in (-1, 0, 1):   # how far each node is from the nearest coarse cell: none at the edge they share, so no gap opens
            for c in (-1, 0, 1):
                if (j + b, i + c) not in keep: far = np.minimum(far, cell * np.hypot(np.maximum(np.maximum(c - x, x - c - 1), 0), np.maximum(np.maximum(b - n, n - b - 1), 0)))
        w = far / BLEND; g = a - d; z[m] = np.where(w > 0, np.round((g + d * w) * q) / q, g)
    return Fine(idx, z)


def steep(fine, cell, ox, on, slope=0.85, least=30.0):
    """The banks of the fine cells too steep for earth, as polygons with their steps smoothed: these are drawn as walls."""
    h = cell / fine.k; Z = fine.z; gx = (np.diff(Z, axis=2)[:, 1:] + np.diff(Z, axis=2)[:, :-1]) / 2 / h; gn = (np.diff(Z, axis=1)[:, :, 1:] + np.diff(Z, axis=1)[:, :, :-1]) / 2 / h
    m, v, u = np.nonzero(np.hypot(gx, gn) > slope); J, I = np.nonzero(fine.idx >= 0); at = np.empty((len(Z), 2), int); at[fine.idx[J, I]] = np.column_stack([I, J])
    if not len(m): return []
    x, n = ox + at[m, 0] * cell + u * h, on + at[m, 1] * cell + v * h
    g = shapely.union_all(shapely.box(x - .01, n - .01, x + h + .01, n + h + .01)).buffer(3).buffer(-5).buffer(2.4).simplify(.8)
    return [p for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > least]


def portals(lids, ground, roads=None):
    """The walls at the ends of each street over a cutting, for the structures' mesh: (corners (4, 3), kind) with kind 'wall',
    'top' (the street carried out to the wall) or 'mouth' (the dark way in over each track). ground(east, north) is as drawn;
    roads: the carriageways' ground, on which no wall, slab or mouth is drawn."""
    out = []
    if roads is not None: shapely.prepare(roads)
    for k, (p, o) in enumerate(zip(lids.P, lids.outer)):
        if not np.isfinite(lids.known[k][2]).all(): continue
        c = shapely.get_coordinates(shapely.geometry.polygon.orient(o).exterior)[:, :2]
        for a, b in zip(c[:-1], c[1:]):
            L = np.hypot(*(b - a))
            if L < .5: continue
            s = np.linspace(0, 1, max(2, int(np.ceil(L / 3)) + 1)); e = a + (b - a) * s[:, None]; u = (b - a) / L; nrm = np.array([u[1], -u[0]])   # outward of a ring that runs anticlockwise
            top = lids.level(k, e[:, 0], e[:, 1]) + .06; foot = np.array(ground(*(e + nrm * .5).T), float); open_ = top - foot > 1.0
            for i in np.nonzero(open_[:-1] | open_[1:])[0]:
                q0, q1 = e[i], e[i + 1]; t0, t1 = top[i], top[i + 1]; r0, r1 = q0 - nrm * .4, q1 - nrm * .4; rise = 1.0; v = lambda q, z: (q[0], q[1], z)
                if roads is not None and shapely.intersects(roads, shapely.LineString([q0, q1])): continue
                out += [(np.array([v(q0, foot[i] - 1.5), v(q1, foot[i + 1] - 1.5), v(q1, t1 + rise), v(q0, t0 + rise)]), 'wall'), (np.array([v(q0, t0 + rise), v(q1, t1 + rise), v(r1, t1 + rise), v(r0, t0 + rise)]), 'wall'),
                        (np.array([v(r0, t0 + rise), v(r1, t1 + rise), v(r1, t1 - .5), v(r0, t0 - .5)]), 'wall')]
                for d0, d1 in zip(SLAB[:-1], SLAB[1:]):
                    c4 = np.array([q0 - nrm * d0, q1 - nrm * d0, q1 - nrm * d1, q0 - nrm * d1])
                    if roads is None or not shapely.intersects(roads, shapely.Point(c4.mean(0))): out.append((np.column_stack([c4, lids.level(k, c4[:, 0], c4[:, 1]) + .06]), 'top'))
            edge = shapely.LineString([a, b])
            for g in lids.lines:
                if not g.intersects(p): continue
                x = _longer(g, WALL + 6).intersection(edge)
                if x.geom_type != 'Point': continue
                m = np.array(x.coords[0]) + nrm * .12; d = edge.project(x); t = float(lids.level(k, *m)); z = float(ground(*(m + nrm * .5)))
                hi = min(z + 5.2, t - .5); l, r = max(-2.4, .4 - d), min(2.4, L - d - .4)
                q0, q1 = m + u * l, m + u * r
                if hi - z > 1.5 and r - l > 2 and (roads is None or not shapely.intersects(roads, shapely.LineString([q0, q1]))): out.append((np.array([(*q0, z - .2), (*q1, z - .2), (*q1, hi), (*q0, hi)]), 'mouth'))
    return out


def write(path, fine, q=16.0):
    """cuts.bin.gz, as the module's notes give it."""
    j, i = np.nonzero(fine.idx >= 0); at = (j * (fine.idx.shape[1] + 1) + i).astype('<u4'); z = np.round(fine.z[fine.idx[j, i]] * q).astype('<i2')
    with open(path, 'wb') as f: f.write(gzip.compress(b'LBC1' + struct.pack('<2I', fine.k, len(at)) + at.tobytes() + z.tobytes(), 9, mtime=0))


def load(path, gw, gh, q=16.0):
    """The fine cells of a baked city, or None if it has none."""
    if not os.path.exists(path): return None
    b = gzip.open(path).read(); assert b[:4] == b'LBC1'; k, m = struct.unpack_from('<2I', b, 4); idx = np.full((gh - 1, gw - 1), -1, 'i4')
    at = np.frombuffer(b, '<u4', m, 12); idx[at // gw, at % gw] = np.arange(m); return Fine(idx, np.frombuffer(b, '<i2', m * (k + 1) ** 2, 12 + 4 * m).reshape(m, k + 1, k + 1) / q)


def files(d): return sorted(glob.glob(d + '/fine*.tif'))
