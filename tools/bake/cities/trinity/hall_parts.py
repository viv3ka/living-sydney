"""The parts Farran Hall, the servery, the Kitchens and the Sharwood Room are drawn with: walls with real openings in them, and roofs as slabs.

A wall here is one solid with its openings cut through (`face`), standing REVEAL proud of a plain core, and its stone heads, brick arches, sills and quoins are let into it,
each in a hole of its own shape: nothing lies on anything else, so nothing flickers, and a window is sunk as deep as it is in the building.
"""
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities import painted
from cities.melbourne_cathedral import pointed
from cities.sydney_landmarks import wind_outward

REVEAL = .34


def _faced(k, h, paint, soft=.32):
    """A colour softened as Kit.c softens it, in one of the app's stone or brick paints, or in plain paint where the checkout has none."""
    q = painted.rgb(h); g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return k.p(tuple(round(v + (g - v) * soft) for v in q), getattr(painted, paint, painted.DARK))
def hewn(k, h): return _faced(k, h, 'ROUGH')                                                          # a face left as it was split
def worn(k, h): return _faced(k, h, 'DRESSED')                                                        # a dressed face, weathered
def laid(k, h, bond='ENGLISHBRICK'): return _faced(k, h, bond)                                        # a flat wall of brick in courses


def cambered(u, w0, w1, x, rise=.24, bow=.08):
    """An opening with a low pointed head, its two sides bowed a little from springing to crown."""
    s = w1 - rise; return Polygon([(u - x, w0), (u + x, w0), (u + x, s), (u + .8 * x, s + (.2 + 1.5 * bow) * rise), (u + .42 * x, s + (.58 + 1.6 * bow) * rise), (u, w1), (u - .42 * x, s + (.58 + 1.6 * bow) * rise), (u - .8 * x, s + (.2 + 1.5 * bow) * rise), (u - x, s)])
def over(q, s, t):
    """The arch of bricks or stones, t deep, over an opening q that springs at level s."""
    u0, _, u1, w1 = q.bounds; return q.buffer(t, join_style='mitre', mitre_limit=1.6).intersection(rect(u0 - 2 * t, s, u1 + 2 * t, w1 + 2 * t)).simplify(.004)
def rounded(u, w0, w1, x, n=8): t = np.linspace(0, np.pi, n); return Polygon([(u - x, w0), (u + x, w0)] + [(u + x * np.cos(q), w1 - x + x * np.sin(q)) for q in t])
def disc(u, w, r, n=12): t = (np.arange(n) + .5) * 2 * np.pi / n; return Polygon(np.column_stack([u + r * np.cos(t), w + r * np.sin(t)]))


def face(W, outline, wall, opens=(), inlays=()):
    """A wall on W: `outline` less its openings and its inlays. opens: outlines cut right through. inlays: (paint, outline), each let in flush, less any opening and any inlay before it.
    An inlay laps its hole by a hair, since the bake rounds the two apart. The wall is plain upright blocks between square holes, and only what is left round a shaped hole is cut to its shape, in
    courses less than 0.8 m high. So the long thin triangles that would fan out from an arch, and catch the light each its own way once the bake has rounded them, have nowhere to go; and the map's
    coarser levels (lod.py) keep each block whole, drop the small pieces, and show `core` behind them in the wall's own colour."""
    cut = [q.buffer(0) for q in opens]; done = unary_union(cut) if cut else Polygon()
    for m, q in inlays:
        q = q.difference(done)
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Polygon' and g.area > .004: _courses(W, m, g.buffer(.008, join_style='mitre').intersection(outline), .012)
        done = unary_union([done, q])
    done = done.buffer(.0006, join_style='mitre').buffer(-.0006, join_style='mitre').simplify(.002); rest = outline.difference(done); boxes = []
    for g in getattr(done, 'geoms', [done]):
        if g.is_empty: continue
        x0, y0, x1, y1 = g.bounds
        if abs(g.area - (x1 - x0) * (y1 - y0)) > .002: boxes.append(rect(x0 - .1, y0 - .1, x1 + .1, y1 + .1))
    while True:                                                                                    # panels that touch become one
        u = unary_union(boxes) if boxes else Polygon(); new = [rect(*g.bounds) for g in getattr(u, 'geoms', [u]) if not g.is_empty]
        if len(new) == len(boxes): break
        boxes = new
    for q in boxes: _courses(W, wall, rest.intersection(q), 0)
    blocks(W, wall, rest.difference(unary_union(boxes)) if boxes else rest, 0, -REVEAL)


def blocks(W, m, q, front, back):
    """An outline with holes as upright blocks of four sides, cut wherever it has a corner."""
    for g in getattr(q, 'geoms', [q]):
        if g.geom_type != 'Polygon' or g.area < .004: continue
        _, y0, _, y1 = g.bounds; xs = []
        for x in sorted(c[0] for r in [g.exterior, *g.interiors] for c in r.coords):
            if not xs or x - xs[-1] > .006: xs.append(x)
        for x0, x1 in zip(xs, xs[1:]):
            s = g.intersection(rect(x0, y0 - 1, x1, y1 + 1))
            for p in getattr(s, 'geoms', [s]):
                if p.geom_type == 'Polygon' and p.area > .0008: W.relief(m, p.simplify(.004), front, back)


def _courses(W, m, q, d, h=.72):
    for g in getattr(q, 'geoms', [q]):
        if g.geom_type != 'Polygon' or g.area < .002: continue
        x0, y0, x1, y1 = g.bounds; n = int(np.ceil((y1 - y0) / h)) if min(y1 - y0, x1 - x0) > h else 1
        for i in range(n):
            s = g.intersection(rect(x0 - 1, y0 + (y1 - y0) * i / n, x1 + 1, y0 + (y1 - y0) * (i + 1) / n))
            for p in getattr(s, 'geoms', [s]):
                if p.geom_type != 'Polygon' or p.area < .002: continue
                p = p.simplify(.002); ring = [p.exterior, *p.interiors]
                if any(a.distance(b) < .001 for i, a in enumerate(ring) for b in ring[:i]): p = p.buffer(-.0015, join_style='mitre')                                 # a hole that only touches
                for v in getattr(p, 'geoms', [p]): W.relief(m, v, d, -REVEAL)


def chip(m, W, q, front, back=-.3):
    """A stone or slate of which only the face is seen: an outline tapering to a point inside the wall, half the triangles of a closed block (6 for a square one). front(u, w): how far it stands out.
    The idea is Behan's."""
    import mapbox_earcut as earcut
    v = np.asarray(q.exterior.coords)[:-1]; v = v if q.exterior.is_ccw else v[::-1]; n = len(v); t = earcut.triangulate_float64(v, np.array([n], 'u4')).reshape(-1, 3); e = v[t]; ab, ac = e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]
    t = np.where((ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0] < 0)[:, None], t[:, ::-1], t); c = q.centroid; i = np.arange(n)
    m.add(W.P(np.r_[v[:, 0], c.x], np.r_[v[:, 1], c.y], np.r_[[front(*p) for p in v], back]), np.concatenate([t, np.column_stack([(i + 1) % n, i, np.full(n, n)])]))


def ashlar(W, paints, region, z0, h, lengths, seed, front=(.016, .038), back=-.06):
    """A wall's split-faced stones, every one a block of its own, over `region` of W (an outline with its openings cut out). They are laid as the photographs show: courses h high in pairs, from z0 up; in
    every pair, now and then, a stone two courses deep, and between two of those the courses run each to its own joints, which never meet. Each face swells toward its foot, so it throws a shadow on the
    stone below it. Only the stones at the ends of the wall, which show a side at the corner, are closed blocks; the rest are `chip`s. paints: (paint, share)."""
    r = np.random.default_rng(seed); ps = [p for p, _ in paints]; share = [s for _, s in paints]; u0, _, u1, top = region.bounds; unit = lengths[1] - lengths[0]; n = [round(l / unit) for l in lengths]; z = z0; g = .004
    def fill(run):                                                                                 # stones that make up a run exactly, as the places of their joints
        while True:
            s, out = 0, []
            while s < run: s += n[r.integers(len(n))]; out.append(s)
            if s == run: return out
    def lay(a, b, lo, hi, deep):
        q = region.intersection(rect(a + g, lo + g, b - g, hi - g)); lip = front[1] + r.uniform(-.01, .012)
        for v in getattr(q, 'geoms', [q]):
            if v.geom_type != 'Polygon' or v.area < .006 or min(v.bounds[2] - v.bounds[0], v.bounds[3] - v.bounds[1]) < .05: continue
            m, v = ps[r.choice(len(ps), p=share)], v.simplify(.003); out = (lambda u, w: front[0] + .012 + (hi - w) / (hi - lo) * .012) if deep else (lambda u, w: front[0] + (hi - w) / (hi - lo) * (lip - front[0]))
            if v.bounds[0] < u0 + .03 or v.bounds[2] > u1 - .03 or v.convex_hull.area > v.area * 1.001: W.relief(m, v, out, back)
            else: chip(m, W, v, out)
    while z < top:
        u = u0 - unit * r.integers(0, 6)
        while u < u1:
            run = int(r.integers(2 * n[0] + 2, 3 * n[-1] + 1)); A = fill(run)
            for _ in range(40):
                B = fill(run)
                if not set(A[:-1]) & set(B[:-1]): break
            for c, J in enumerate((A, B)):
                for a, b in zip([0, *J], J): lay(u + a * unit, u + b * unit, z + c * h, z + (c + 1) * h, False)
            u += run * unit; l = n[r.integers(len(n))] * unit; lay(u, u + l, z, z + 2 * h, True); u += l
        z += 2 * h


def solid(k, m, top, drop):
    """A slab under the flat convex ring `top` of (b, a, z), `drop` thick straight down: a roof slope."""
    n = len(top); v = np.array([k.P(*p) for p in top] + [k.P(b, a, z - drop) for b, a, z in top]); f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)]
    for i in range(n): j = (i + 1) % n; f += [(i, n + i, n + j), (i, n + j, j)]
    m.add(v, wind_outward(v, np.array(f)))


def sash(k, W, u, w0, w1, x, rail=None, frame=None, d=-.27, t=.05):
    """What fills an opening: glass (run on behind the wall to 0.82 m, for the map's middle distance to keep), a frame round its jambs and foot, and a meeting rail."""
    g = max(x + .02, .41); W.box(k.gl, u - g, u + g, w0 - .02, w1 + .02, d - .05, d); f = frame or k.iron
    for a, b, c, e in ((u - x, u - x + t, w0, w1), (u + x - t, u + x, w0, w1), (u - x + t, u + x - t, w0, w0 + t * 1.5)): W.box(f, a, b, c, e, d - .02, d + .08)
    if rail: W.box(f, u - x + t, u + x - t, rail - .03, rail + .03, d - .02, d + .08)


def core(k, m, q, z0, z1, ridge=None, along='a', inset=REVEAL + .01):
    """The body behind a building's faces, in the wall's own colour, with the space under a ridged roof filled in."""
    b0, b1, a0, a1 = q; i = inset; r = (b0 + i, b1 - i, a0 + i, a1 - i); k.F.block(m, r, z0, z1)
    if ridge: c, top = ridge; k.F.frustum(m, r, (c - .03, c + .03, a0 + i, a1 - i) if along == 'a' else (b0 + i, b1 - i, c - .03, c + .03), z1 - .01, top)


def coping(W, c, h0, h1, z0, apex, z1, m, rise, front, back, out=.1):
    """A gable's coping as two straight stones, from (c - h0, z0) and (c + h1, z1) up to the apex."""
    for s, h, z in ((-1, h0, z0), (1, h1, z1)): g = (apex - z) / h; W.relief(m, Polygon([(c + s * (h + out), z - out * g), (c, apex), (c, apex + rise), (c + s * (h + out), z - out * g + rise)]), front, back)
