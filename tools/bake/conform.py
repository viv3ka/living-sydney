"""Lay meshes on the drawn ground.

The ground is drawn as flat triangles: the height grid's nodes, each cell cut on its diagonal from (x1, n0) to
(x0, n1). A road or pavement whose corners sit on that surface still cuts through it wherever a triangle of the
road spans a crease of the ground, and its long ribbons span many. `conform` cuts every triangle of a mesh along
the ground's cell edges and diagonals, so each piece lies inside one ground triangle, and gives every corner the
ground's height there: the mesh then lies in the ground's planes instead of passing above and below them.
"""
import numpy as np


def tri(G, cell, ox, on, x, n):
    """Height of the ground drawn from grid G (row = north, column = east; nodes cell apart from ox, on)."""
    gh, gw = G.shape
    fx = np.clip((np.asarray(x, float) - ox) / cell, 0, gw - 1.000001); fn = np.clip((np.asarray(n, float) - on) / cell, 0, gh - 1.000001)
    i, j = np.minimum(fx.astype(int), gw - 2), np.minimum(fn.astype(int), gh - 2); a, b = fx - i, fn - j
    h00, h10, h01, h11 = G[j, i], G[j, i + 1], G[j + 1, i], G[j + 1, i + 1]
    return np.where(a + b > 1, h11 + (a - 1) * (h11 - h01) + (b - 1) * (h11 - h10), h00 + a * (h10 - h00) + b * (h01 - h00))


def _clip(P, c, d):
    """Clip convex polygons P (m, K, D), c corners each, to where d >= 0 (d: (m, K), its value at each corner).
    Keeps each polygon's winding. Returns (m, K + 1, D) and the new counts."""
    m, K, D = P.shape
    e = np.arange(K)[None, :]; valid = e < c[:, None]
    nx = np.where(e + 1 < c[:, None], e + 1, 0)
    Pn = np.take_along_axis(P, nx[..., None], 1); dn = np.take_along_axis(d, nx, 1)
    ins = d >= 0; cross = valid & (ins != (dn >= 0))
    t = np.where(cross, d / np.where(cross, d - dn, 1), 0)
    X = P + (Pn - P) * t[..., None]
    cand = np.stack([P, X], 2).reshape(m, 2 * K, D); keep = np.stack([valid & ins, cross], 2).reshape(m, 2 * K)
    order = np.argsort(~keep, axis=1, kind='stable')[:, :K + 1]
    return np.take_along_axis(cand, order[..., None], 1), np.minimum(keep.sum(1), K + 1)


def _slabs(P, c, r, g):
    """Cut polygons into the unit slabs k <= g < k + 1 of the linear function g (of a polygon array)."""
    v = g(P); valid = np.arange(P.shape[1])[None, :] < c[:, None]
    lo = np.floor(np.where(valid, v, np.inf).min(1)); hi = np.ceil(np.where(valid, v, -np.inf).max(1))
    cnt = np.maximum(hi - lo, 1).astype(int)
    if (cnt == 1).all(): return P, c, r
    k_ = np.repeat(np.arange(len(P)), cnt); k = lo[k_] + (np.arange(len(k_)) - np.repeat(np.cumsum(cnt) - cnt, cnt))
    P, c, r = P[k_], c[k_], r[k_]
    P, c = _clip(P, c, g(P) - k[:, None]); P, c = _clip(P, c, (k + 1)[:, None] - g(P))
    ok = c >= 3
    return P[ok], c[ok], r[ok]


def _quads(V, A, I):
    """Join each two triangles in a row that share an edge and make a convex quad, as a ribbon's do: cut whole, a quad
    gives fewer pieces than its two halves. Returns corners (t, 4) with counts (3 or 4) and each polygon's first triangle."""
    t = len(I); G = np.zeros((t, 4), 'i8'); G[:, :3] = I; c = np.full(t, 3); first = np.arange(t)
    if t < 2: return G, c, first
    a, b = I[:-1], I[1:]
    same = (A[a[:, 0]][:, [0, 2, 3]] == A[b[:, 0]][:, [0, 2, 3]]).all(1)
    inb = (a[:, :, None] == b[:, None, :]).any(2)           # which of a's corners b also has
    two = inb.sum(1) == 2
    e = np.argmax(inb & np.roll(inb, -1, 1), 1)             # a's shared edge runs from corner e to e + 1
    u = b[np.arange(len(b)), np.argmax(~(b[:, :, None] == a[:, None, :]).any(2), 1)]   # b's corner off it
    k = np.arange(len(a))[:, None]
    Q = np.stack([a[k[:, 0], e], u, a[k[:, 0], (e + 1) % 3], a[k[:, 0], (e + 2) % 3]], 1)
    X = V[Q, :2]; d = np.roll(X, -1, 1) - X; cr = d[:, :, 0] * np.roll(d, -1, 1)[:, :, 1] - d[:, :, 1] * np.roll(d, -1, 1)[:, :, 0]
    sa = np.sign(cr.sum(1))
    ok = same & two & (inb & np.roll(inb, -1, 1)).any(1) & (cr * sa[:, None] > 0).all(1)
    # greedy from the left: in a run of joinable neighbours take every other pair
    st = ok & ~np.concatenate([[False], ok[:-1]]); idx = np.arange(len(ok))
    rs = np.maximum.accumulate(np.where(st, idx, 0)); take = ok & ((idx - rs) % 2 == 0)
    G[:-1][take] = Q[take]; c[:-1][take] = 4
    keep = np.ones(t, bool); keep[1:][take] = False
    return G[keep], c[keep], first[keep]


def conform(V, A, I, cell, ox, on, zf, q=16.0, up=True, min_area=1e-4, fine=None):
    """V (m, 4): x, n, z, along. A (m, 4) u1: material, across, width, info. I: triangle indices.
    Cuts the triangles on the lines x = ox + i cell, n = on + j cell and x + n = ox + on + k cell, interpolates
    along and across, keeps each triangle's material, width and info, and sets z = zf(x, n) at every corner,
    at positions already rounded to the 1/q m the tiles store. up: round heights up rather than to the nearest,
    so an overlay never sits under the ground it lies on. fine: the cells drawn in smaller ones (cuttings.Fine), whose pieces
    are cut again on those. Returns the new V, A, I, corners shared."""
    I = np.asarray(I, 'i8').reshape(-1, 3)
    if not len(I): return V[:0], A[:0], I.reshape(-1)
    G, c, r = _quads(V, A, I)
    P = np.empty(G.shape + (4,))
    P[..., 0] = (V[G, 0] - ox) / cell; P[..., 1] = (V[G, 1] - on) / cell; P[..., 2] = V[G, 3]; P[..., 3] = A[G, 1]
    P, c, r = _slabs(P, c, r, lambda P: P[..., 0])
    P, c, r = _slabs(P, c, r, lambda P: P[..., 1])
    P, c, r = _slabs(P, c, r, lambda P: P[..., 0] + P[..., 1])
    if fine is not None and len(P):
        valid = np.arange(P.shape[1])[None, :] < c[:, None]; mid = [np.where(valid, P[..., a], 0).sum(1) / c for a in (0, 1)]
        f = fine.cells(np.floor(mid[0]), np.floor(mid[1])) >= 0
        if f.any():
            F, cf, rf, k = P[f].copy(), c[f], r[f], fine.k; F[..., :2] *= k
            for g in (lambda P: P[..., 0], lambda P: P[..., 1], lambda P: P[..., 0] + P[..., 1]): F, cf, rf = _slabs(F, cf, rf, g)
            F[..., :2] /= k; w = max(P.shape[1], F.shape[1]); pad = lambda X: np.pad(X, ((0, 0), (0, w - X.shape[1]), (0, 0)))
            P, c, r = np.concatenate([pad(P[~f]), pad(F)]), np.concatenate([c[~f], cf]), np.concatenate([r[~f], rf])
            o = np.argsort(r, kind='stable'); P, c, r = P[o], c[o], r[o]
    T, R, O = [], [], []   # overlays are drawn in painter's order, so the pieces keep their triangles' order
    for k in range(1, P.shape[1] - 1):
        s = c > k + 1
        if s.any(): T.append(np.stack([P[s, 0], P[s, k], P[s, k + 1]], 1)); R.append(r[s]); O.append(np.nonzero(s)[0] * P.shape[1] + k)
    if not T: return V[:0], A[:0], np.zeros(0, 'i8')
    o = np.argsort(np.concatenate(O), kind='stable'); T = np.concatenate(T)[o]; R = np.concatenate(R)[o]
    ar = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    s = np.abs(ar) * cell * cell / 2 > min_area; T, R, sg = T[s], R[s], np.sign(ar[s])
    T = T.reshape(-1, 4); R = np.repeat(R, 3)
    x = np.round((ox + T[:, 0] * cell) * q); n = np.round((on + T[:, 1] * cell) * q)
    a0 = A[I[R, 0]]
    key = np.column_stack([x, n, np.round(T[:, 2]), np.clip(np.round(T[:, 3]), 0, 255), a0[:, 0], a0[:, 2], a0[:, 3]]).astype('i8')
    key, inv = np.unique(key, axis=0, return_inverse=True)
    xs, ns = key[:, 0] / q, key[:, 1] / q; z = np.asarray(zf(xs, ns), float)
    z = (np.ceil(z * q - 1e-6) if up else np.round(z * q)) / q
    V2 = np.column_stack([xs, ns, z, key[:, 2]]).astype(float)
    A2 = np.column_stack([key[:, 4], key[:, 3], key[:, 5], key[:, 6]]).astype('u1')
    J = inv.reshape(-1, 3); T = key[J, :2]   # slivers that rounding made flat, or turned over, go
    ar = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    J = J[np.sign(ar) == sg].reshape(-1)
    # corners numbered in the order the triangles first use them, as the meshes came: the tiles' delta coding packs that tightly
    first = np.full(len(V2), len(J)); np.minimum.at(first, J, np.arange(len(J)))
    used = np.nonzero(first < len(J))[0]; order = used[np.argsort(first[used], kind='stable')]
    new = np.empty(len(V2), 'i8'); new[order] = np.arange(len(order))
    return V2[order], A2[order], new[J]


def split_line(c, cell, ox, on):
    """Polyline c (k, 2) with a corner added wherever it crosses a ground cell's edge or diagonal, so a wall hung
    from it (a seawall's top) follows the ground's edge."""
    c = np.asarray(c, float)
    if len(c) < 2: return c
    out = [c[:1]]
    u, w = (c[:, 0] - ox) / cell, (c[:, 1] - on) / cell
    for k in range(len(c) - 1):
        ts = []
        for g0, g1 in ((u[k], u[k + 1]), (w[k], w[k + 1]), (u[k] + w[k], u[k + 1] + w[k + 1])):
            if g0 == g1: continue
            lo, hi = min(g0, g1), max(g0, g1)
            for v in np.arange(np.floor(lo) + 1, np.ceil(hi)):
                ts.append((v - g0) / (g1 - g0))
        ts = np.unique(np.clip(ts, 0, 1)) if ts else np.zeros(0)
        ts = ts[(ts > 1e-9) & (ts < 1 - 1e-9)]
        out.append(c[k] + np.outer(ts, c[k + 1] - c[k])); out.append(c[k + 1:k + 2])
    return np.concatenate(out)
