"""The parts Farran Hall, the servery, the Kitchens and the Sharwood Room are drawn with: walls with real openings in them, and roofs as slabs.

A wall here is one solid with its openings cut through (`face`), standing REVEAL proud of a plain core, and its stone heads, brick arches, sills and quoins are let into it,
each in a hole of its own shape: nothing lies on anything else, so nothing flickers, and a window is sunk as deep as it is in the building.
"""
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.melbourne_cathedral import pointed
from cities.sydney_landmarks import wind_outward

REVEAL = .34


def cambered(u, w0, w1, x, rise=.24, bow=.08):
    """An opening with a low pointed head, its two sides bowed a little from springing to crown."""
    s = w1 - rise; return Polygon([(u - x, w0), (u + x, w0), (u + x, s), (u + .8 * x, s + (.2 + 1.5 * bow) * rise), (u + .42 * x, s + (.58 + 1.6 * bow) * rise), (u, w1), (u - .42 * x, s + (.58 + 1.6 * bow) * rise), (u - .8 * x, s + (.2 + 1.5 * bow) * rise), (u - x, s)])
def over(q, s, t):
    """The arch of bricks or stones, t deep, over an opening q that springs at level s."""
    u0, _, u1, w1 = q.bounds; return q.buffer(t, join_style='mitre', mitre_limit=1.6).intersection(rect(u0 - 2 * t, s, u1 + 2 * t, w1 + 2 * t)).simplify(.004)
def rounded(u, w0, w1, x, n=8): t = np.linspace(0, np.pi, n); return Polygon([(u - x, w0), (u + x, w0)] + [(u + x * np.cos(q), w1 - x + x * np.sin(q)) for q in t])
def disc(u, w, r, n=12): t = (np.arange(n) + .5) * 2 * np.pi / n; return Polygon(np.column_stack([u + r * np.cos(t), w + r * np.sin(t)]))


def face(W, outline, wall, opens=(), inlays=()):
    """A wall on W: `outline` less its openings and its inlays. opens: outlines cut right through. inlays: (paint, outline), each let in flush, less any opening and any inlay before it. Every
    piece is drawn in by a millimetre and a half, so that none meets itself or a neighbour at a single point."""
    cut = [q.buffer(0) for q in opens]; done = unary_union(cut) if cut else Polygon(); rest = outline
    for m, q in inlays:
        q = q.difference(done).buffer(-.0015, join_style='mitre').simplify(.002)
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'Polygon' and g.area > .004: W.relief(m, g, .012, -REVEAL)
        done = unary_union([done, q])
    rest = rest.difference(done).buffer(-.0015, join_style='mitre').simplify(.002)
    for g in getattr(rest, 'geoms', [rest]):
        if g.geom_type == 'Polygon' and g.area > .01: W.relief(wall, g, 0, -REVEAL)


def solid(k, m, top, drop):
    """A slab under the flat convex ring `top` of (b, a, z), `drop` thick straight down: a roof slope."""
    n = len(top); v = np.array([k.P(*p) for p in top] + [k.P(b, a, z - drop) for b, a, z in top]); f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i + 1, n + i) for i in range(1, n - 1)]
    for i in range(n): j = (i + 1) % n; f += [(i, n + i, n + j), (i, n + j, j)]
    m.add(v, wind_outward(v, np.array(f)))


def sash(k, W, u, w0, w1, x, rail=None, frame=None, d=-.27, t=.05):
    """What fills an opening: glass, a frame round its jambs and foot, and a meeting rail."""
    W.box(k.gl, u - x - .02, u + x + .02, w0 - .02, w1 + .02, d - .05, d); f = frame or k.iron
    for a, b, c, e in ((u - x, u - x + t, w0, w1), (u + x - t, u + x, w0, w1), (u - x + t, u + x - t, w0, w0 + t * 1.5)): W.box(f, a, b, c, e, d - .02, d + .08)
    if rail: W.box(f, u - x + t, u + x - t, rail - .03, rail + .03, d - .02, d + .08)


def core(k, m, q, z0, z1): k.F.block(m, (q[0] + REVEAL - .02, q[1] - REVEAL + .02, q[2] + REVEAL - .02, q[3] - REVEAL + .02), z0, z1)
