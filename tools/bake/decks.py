"""Bridge decks that overlap, cut so that no two are drawn in one place.

OpenStreetMap draws a wide bridge as several ways side by side: the Harbour Bridge's deck is five carriageways, two railways, a
cycleway and a footway, each drawn here as a slab (a kerb or an edge, with a parapet each side) and a surface on it. bake.py
brings them to one height, and their widths are guesses that overlap, so two or three surfaces lay in one plane and which was
seen changed with every move of the camera: broken lane lines, half-sunk cars, ballast in teeth over the road (24 December
2026). Heights are stored to 1/16 m, so stepping one a few centimetres over another does not settle it. Instead each place on a
deck is given to one way: a railway before a road, the wider road before the narrower, a road before a path. The others are cut
back to its edge, slabs are cut away under every surface, and parapets go where another road or railway carries on beyond them.
Ways more than NEAR apart in height, one bridge over another or a ramp that has climbed clear, are left alone."""
import numpy as np, shapely, mapbox_earcut as earcut
from shapely import STRtree

NEAR = 0.6
TOP, SLAB = 0.05, -0.06   # a surface and its slab, over the way's profile


def sides(c, w):
    """The left and right edges of a ribbon w wide along the line c (k, 2), mitred at its bends; no two points the same."""
    d = np.diff(c, axis=0); u = d / np.hypot(d[:, 0], d[:, 1])[:, None]; nrm = np.column_stack([-u[:, 1], u[:, 0]])
    a = np.vstack([nrm[:1], nrm]); b = np.vstack([nrm, nrm[-1:]]); m = a + b; ml = np.hypot(m[:, 0], m[:, 1])
    m = np.where(ml[:, None] < 0.3, b, m / np.maximum(ml, 1e-6)[:, None]); k = np.clip(1 / np.maximum((m * b).sum(1), 0.5), 1, 1.8)[:, None]
    return c + m * (w / 2) * k, c - m * (w / 2) * k


class Decks:
    """ways: (name, line (k, 2), heights (k,), surface width, slab width, rank): lower ranks keep the place they share."""
    def __init__(s, ways):
        s.rank = {}; s.path = {}; Q, s.own, s.slab, s.seg, s.z = [], [], [], [], []
        for name, c, z, w, wide, rank in ways:
            s.rank[name] = rank; ok = np.concatenate([[True], np.hypot(*np.diff(c, axis=0).T) > 0.02]); c, z = c[ok], np.asarray(z)[ok]
            if len(c) < 2: continue
            for slab, ww in ((False, w), (True, wide)):
                l, r = sides(c, ww)
                for i in range(len(c) - 1): Q.append([l[i], r[i], r[i + 1], l[i + 1]]); s.own.append(name); s.slab.append(slab); s.seg.append((c[i], c[i + 1])); s.z.append((z[i], z[i + 1]))
        s.q = shapely.polygons(np.array(Q)) if Q else np.empty(0, object)
        bad = ~shapely.is_valid(s.q); s.q[bad] = shapely.convex_hull(s.q[bad]); s.tree = STRtree(s.q); s.seg = np.array(s.seg); s.z = np.array(s.z)

    def _over(s, name, g, zat, want):
        """The pieces of other ways that lie at g's height where they meet it, of those want(way, whether its slab) asks for."""
        out = []
        for j in s.tree.query(g, predicate='intersects'):
            if s.own[j] == name or not want(s.own[j], s.slab[j]): continue
            m = shapely.intersection(g, s.q[j])
            if m.is_empty: continue
            p = np.array(m.centroid.coords[0]); a, b = s.seg[j]; d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
            if abs(s.z[j][0] + t * (s.z[j][1] - s.z[j][0]) - zat(p)) < NEAR: out.append(s.q[j])
        return shapely.union_all(out) if out else None

    def cut(s, name, V, A, I, slab):
        """A way's surface, or its slab's top, less what other ways cover. V (n, 4): x, n, z, along. A (n, 4): material, across,
        width, info. Triangles nothing covers come back as they were."""
        first = lambda o: (s.rank[o], o) < (s.rank[name], name); want = (lambda o, sl: not sl or first(o)) if slab else (lambda o, sl: not sl and first(o))
        lift = SLAB if slab else TOP; I = np.asarray(I, 'i8').reshape(-1, 3); keep = []; NV, NA, NI = [V], [np.asarray(A, float)], []; n = len(V)
        for t in I:
            P = V[t]; g = shapely.Polygon(P[:, :2]); M = np.column_stack([P[:, :2], np.ones(3)])
            if g.area < 1e-6: continue
            inv = np.linalg.inv(M); u = s._over(name, g, lambda p: float(np.array([p[0], p[1], 1]) @ inv @ P[:, 2]) - lift, want)
            if u is None: keep.append(t); continue
            for q in shapely.get_parts(shapely.difference(g, u)):
                if q.geom_type != 'Polygon' or q.area < 0.02: continue
                q = shapely.normalize(q); rings = [np.array(r.coords)[:-1] for r in (q.exterior, *q.interiors)]; v = np.concatenate(rings)
                k = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3).astype('i8')
                x = v[k]; ar = (x[:, 1, 0] - x[:, 0, 0]) * (x[:, 2, 1] - x[:, 0, 1]) - (x[:, 1, 1] - x[:, 0, 1]) * (x[:, 2, 0] - x[:, 0, 0]); k[ar < 0] = k[ar < 0][:, ::-1]
                B = np.column_stack([v, np.ones(len(v))]) @ inv; a = np.repeat(np.asarray(A[t[0]], float)[None], len(v), 0); a[:, 1] = np.clip(np.round(B @ np.asarray(A, float)[t, 1]), 0, 255)
                NV.append(np.column_stack([v, B @ P[:, 2:]])); NA.append(a); NI.append(k + n); n += len(v)
        V, A, I = np.concatenate(NV), np.concatenate(NA), np.concatenate([np.array(keep, 'i8').reshape(-1, 3)] + NI)
        used, inv = np.unique(I, return_inverse=True); return V[used], A[used], inv.reshape(-1)

    def edge(s, name, side, z, solid):
        """A slab's edge in stretches: (points, heights, whether a parapet stands there). None does where a way solid() accepts
        carries on past the edge at that height."""
        for i in range(len(side) - 1):
            a, b = side[i], side[i + 1]; g = shapely.LineString([a, b]); L = g.length
            if L < 1e-6: continue
            u = s._over(name, g, lambda p: z[i] + (z[i + 1] - z[i]) * np.hypot(*(p - a)) / L, lambda o, sl: sl and solid(o)); cuts = [0.0, 1.0]
            if u is not None:
                for q in shapely.get_parts(shapely.intersection(g, u)): cuts += [np.hypot(*(np.array(c) - a)) / L for c in shapely.get_coordinates(q)]
            cuts = np.unique(np.round(cuts, 4))
            for t0, t1 in zip(cuts[:-1], cuts[1:]):
                t = np.array([t0, t1]); m = a + (b - a) * (t0 + t1) / 2
                yield a + (b - a) * t[:, None], z[i] + (z[i + 1] - z[i]) * t, u is None or (t1 - t0) * L > 0.3 and not shapely.dwithin(u, shapely.points(m), 1e-3)
