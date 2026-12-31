"""Princes Bridge (1888), for the bake: three flat iron arches between bluestone piers, with everything that makes it that bridge.

John Grainger's design, built by David Munro and opened on 4 October 1888. It is painted a pale blue-grey, its spandrels a deep
red behind cast-iron scrollwork, with a white roundel of arms at each springing; squat half-columns of Harcourt granite stand on
the bluestone cutwaters and carry the twin-globed green lamps put there in 1926, the city's arms on their bases.

Measured or published:
  plan       OpenStreetMap's outline of the bridge (way 70955791, ODbL), which draws the bulge of each half-column: piers 34.4 m
             apart along the axis, on lines 15 degrees askew to it, the faces 30.8 m apart. It is given as 30 m wide and 120 m
             long, with spans of 33 m (Wikipedia, citing the City of Melbourne).
  height     the City of Melbourne's 2023 footprints put its highest masonry at 11.5 m AHD (structure 817391, CC BY 4.0). That
             is taken for the tops of the drums over the piers, and gives the scale for the levels below.
Read off photographs, scaled by that height and good to a few tenths of a metre: every other level here, the rhythm of posts and
brackets, the ornament and the colours. The photographs are on Wikimedia Commons: "Princes Bridge, Melbourne, northwest view
20230219 1", "Melbourne (2299206671)", "Princes Bridge Melbourne 01a", "Princes Bridge Melbourne lamp" and "Melbourne (AU),
Princes Bridge -- 2019 -- 1418" and "1428".
Not claimed: which arms are in which roundel. They are those of the councils that paid for the bridge, with Victoria's and the
Crown's, and nothing open to this file says where each hangs; so every roundel is drawn alike, a wreathed shield. The scrollwork
is a likeness of its density, not a tracing.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect, Point
from cities.bridge_parts import Bridge, Paint, LIT, DARK, arc, ring, turn, ellipse

IRON, IRON_LIGHT, IRON_SHADE = '#a7b4c1', '#bcc7d1', '#8d9aa8'      # the arches, the mouldings that catch the light, what is set back
SCROLL, PANEL = '#a8433f', '#4a1f20'                                 # the spandrels' cast iron, and the shadow behind it
GREEN, BOSS, GOLD = '#22392f', '#6f8f78', '#c09a4a'                   # lamps and the balustrade's rail; the ribs' bosses; the lamps' gilding
RIB = '#5d3533'                                                      # the girders under the deck, red lead gone brown
BLUESTONE, COURSE, GRANITE, CARVED = '#6e6a63', '#5d5953', '#a89f90', '#77716a'
WHITE, PAVING = '#ece8de', '#a59f95'

AXIS = ((436.9, -578.0), (472.2, -675.5))      # the north and south abutments' faces, on the axis
#        t of the two abutments' faces and the two piers' middles
PIERS = (32.8, 67.2); LENGTH = 103.7
PIER, DRUM = 1.95, 11.5                        # half a pier's thickness; the tops of the drums
SPRING, CROWN = 5.15, 7.5                      # the arches' soffits at the springing and the crown
FACE = 15.05                                   # the ribs' faces, from the axis
BRIDGE = Bridge('Princes Bridge', *AXIS, 15.4, [(0, 9.3), (LENGTH / 2, 9.75), (LENGTH, 9.3)], skew=.27, reach=(42, 42), fall=.02,
                ways=(52137278, 52137279, 59341393, 71076652))
SPANS = ((0.0, PIERS[0] - PIER), (PIERS[0] + PIER, PIERS[1] - PIER), (PIERS[1] + PIER, LENGTH))


def span(p, side, a, b, plate=False):
    """One face of one arch, from springing a to springing b."""
    B = BRIDGE; F = B.face(side); c = (a + b) / 2; h = (b - a) / 2; dk = float(B.deck(c)); cu = float(B.at(side, c)); U = lambda t: float(B.at(side, t))
    sof = arc(h, CROWN - SPRING, 18); R = (h * h + (CROWN - SPRING)**2) / (2 * (CROWN - SPRING)); zc = CROWN - R      # the soffit's circle
    disc = lambda k: Point(cu, zc).buffer(R + k, 90); top = dk - 1.42; body = rect(cu - h, SPRING - .75, cu + h, top)
    web = body.difference(disc(0)); rib = body.intersection(disc(.98)).difference(disc(0))
    # the spandrels: the corner over each springing, framed, down to a point where rib and cornice close on it
    corner = rect(cu - h + .55, SPRING, cu + h - .55, top - .2).difference(disc(1.28)); corners = [g for g in getattr(corner, 'geoms', [corner]) if g.area > .4]
    holes = [g.intersection(rect(cu - h, 0, cu - h * .42, 99) if g.centroid.x < cu else rect(cu + h * .42, 0, cu + h, 99)) for g in corners]
    F.relief(p(IRON), web.difference(holes[0]).difference(holes[-1]), FACE, FACE - .3)
    F.relief(p(IRON_LIGHT), rib, FACE + .14, FACE)
    F.relief(p(IRON_SHADE), body.intersection(disc(.1)).difference(disc(0)), FACE + .2, FACE + .14)
    for g in holes:
        F.relief(p(PANEL), g, FACE - .22, FACE - .3); F.relief(p(GREEN), g.difference(g.buffer(-.07)), FACE + .05, FACE - .22)
        s = 1 if g.centroid.x < cu else -1; e = g.bounds[0] if s > 0 else g.bounds[2]; mid = lambda x: (lambda q: (q.bounds[1], q.bounds[3]) if not q.is_empty else (0, 0))(g.intersection(rect(x - .01, 0, x + .01, 99)))
        lo, hi = mid(e + s * 1.0); r = min(.74, (hi - lo) / 2 - .06); m = (e + s * (r + .12), hi - r - .1)
        x = m[0] + s * (r + .42); inner = g.buffer(-.07)
        scroll = []                                           # scrolls that shrink toward the point, joined by a stem
        while True:
            lo, hi = mid(x); q = (hi - lo) / 2 - .08
            if q < .13: break
            for k in ((lo + hi) / 2,) if q < .4 else ((3 * lo + hi) / 4, (lo + 3 * hi) / 4): rr = min(q, .36) if q < .4 else q / 2; scroll += [ring(x, k, rr * .6, rr, 7), ellipse(x, k, rr * .3, rr * .3, 4)]
            x += s * max(1.75 * min(q, .4), .3)
        lo, hi = g.bounds[1], g.bounds[3]; scroll += [ring(m[0], m[1] - 1.75 * r, .16, .3, 7), ring(m[0] + s * .62, m[1] - 1.45 * r, .16, .3, 7)]
        for q in scroll:
            q = q.intersection(inner)
            if q.area > .01: F.relief(p(SCROLL), q, FACE - .06, FACE - .2)
        disc_ = lambda k, n=14: ellipse(*m, k, k, n)
        F.relief(p(SCROLL), disc_(r), FACE + .06, FACE - .2); F.relief(p(WHITE), disc_(r * .84), FACE + .12, FACE + .06)
        F.relief(p(BOSS), ring(*m, r * .52, r * .68, 12), FACE + .16, FACE + .12)
        F.relief(p(CARVED), Polygon([(m[0] - r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] - r * .05), (m[0], m[1] - r * .42), (m[0] - r * .3, m[1] - r * .05)]), FACE + .19, FACE + .12)
    for x, z in arc(h, CROWN - SPRING, 18)[1:-1]:                    # the bosses along each rib
        v = np.array([x, z + SPRING - zc]); v = v / np.hypot(*v) * (R + .54); F.relief(p(BOSS), ellipse(cu + v[0], zc + v[1], .12, .12, 4), FACE + .24, FACE + .14)
    # cornice: a string over the spandrels, paired mouldings, and scrolled brackets under the footway's edge
    ts = np.linspace(a, b, 9); W = lambda d0, d1: (side * d0, side * d1)
    along = lambda col, d0, d1, z0, z1: B.run(p(col), ts, *W(d0, d1), lambda t: B.deck(t) + z0, lambda t: B.deck(t) + z1)
    along(IRON_LIGHT, FACE - .3, FACE + .1, -1.45, -1.3); along(IRON, FACE - .3, FACE, -1.3, -.35); along(IRON_LIGHT, FACE, FACE + .1, -.92, -.82)
    along(IRON_LIGHT, FACE - .3, FACE + .42, -.35, -.02); along(IRON, FACE - .1, FACE + .22, -.02, .22)
    n = 16; bay = (b - a) / n; pitch = lambda t: float(B.deck(t))
    for k in range(n):
        t = a + (k + .5) * bay; z = pitch(t)
        F.box(p(IRON_LIGHT), U(t) - .13, U(t) + .13, z - .62, z - .35, FACE, FACE + .36); F.box(p(IRON_SHADE), U(t) - .1, U(t) + .1, z - 1.12, z - .62, FACE, FACE + .17)
    # balustrade: cast balusters between posts, under a green rail
    along(GREEN, FACE - .06, FACE + .2, 1.06, 1.17); along(IRON, FACE + .02, FACE + .12, .86, .95)
    for k in range(n + 1):
        t = min(max(a + k * bay, a + .1), b - .1); z = pitch(t); B.post(p(IRON_LIGHT), t, side * (FACE + .08), .2, .24, z + .22, z + 1.06)
        if k < n:
            for j in range(1, 5): B.post(p(IRON), t + bay * j / 5, side * (FACE + .07), .12, .09, z + .22, z + .88)
    if plate:       # the name, on both faces of the middle arch
        F.box(p(WHITE), cu - 1.05, cu + 1.05, CROWN + .3, CROWN + 1.08, FACE + .14, FACE + .32)
        for z0, w0, n0 in ((.62, .8, 9), (.4, .3, 4)):
            for k in range(n0): x = cu - w0 + (k + .5) * 2 * w0 / n0; F.box(p('#2b2d30', DARK), x - w0 / n0 * .6, x + w0 / n0 * .6, CROWN + z0 + .08, CROWN + z0 + .24, FACE + .32, FACE + .34)


def under(p, a, b):
    """The girders that carry the deck, seven between the faces, and the plate over them."""
    B = BRIDGE; c = (a + b) / 2; h = (b - a) / 2; q = arc(h, CROWN - SPRING, 8); sof = lambda t: np.interp(t, c + q[:, 0], SPRING + q[:, 1])
    for w in np.linspace(-13, 13, 7): B.run(p(RIB), c + q[:, 0], w - .17, w + .17, lambda t: sof(t) + .04, lambda t: np.minimum(sof(t) + .8, B.deck(t) - .9))
    B.run(p(RIB, DARK), np.linspace(a, b, 7), -FACE + .3, FACE - .3, lambda t: B.deck(t) - 1.3, lambda t: B.deck(t) - .95)
    B.run(p(PAVING), np.linspace(a, b, 7), -FACE + .1, FACE - .1, lambda t: B.deck(t) - .95, lambda t: B.deck(t) - .14)


def pier(p, t):
    """A pier across the river's line: rock-faced courses with a cutwater at each end, and a half-column with its lamp on each."""
    B = BRIDGE; e = 17.0
    plan = lambda k, l: [(-k, -e), (-k * .62, -e - l), (k * .62, -e - l), (k, -e), (k, e), (k * .62, e + l), (-k * .62, e + l), (-k, e)]
    at = lambda r: [(t + a, b) for a, b in r]
    zs = np.linspace(-3.0, 4.75, 11)
    for i in range(10):                                        # each course stands a little in or out of the next, as rock-faced stone does
        k = PIER + .22 - .03 * i + (.06 if i % 2 else 0); r = at(plan(k, 1.5 + (.05 if i % 2 else 0))); B.frustum(p(COURSE if i % 2 else BLUESTONE), r, r, zs[i], zs[i + 1])
    B.frustum(p(CARVED), at(plan(PIER, 1.45)), at(plan(PIER - .25, .2)), 4.75, 5.25)              # weathered back to the columns
    B.block(p(BLUESTONE), t - PIER + .05, t + PIER - .05, -FACE - .2, FACE + .2, 5.2, lambda x: B.deck(x) - .3); B.block(p(PAVING), t - PIER, t + PIER, -FACE + .3, FACE - .3, lambda x: B.deck(x) - .3, lambda x: B.deck(x) - .14)
    for side in (-1, 1): column(p, t, side)


def column(p, t, side):
    B = BRIDGE; w = side * 15.55; c = B.xy(t, w); F = B.face(side); u = float(B.at(side, t))
    B.block(p(BLUESTONE), t - 1.55, t + 1.55, side * (FACE - .4), side * (FACE + .3), 5.2, DRUM - .55)
    turn(p(CARVED), *c, [(1.45, 5.0), (1.45, 5.4), (1.3, 5.5), (1.36, 5.7), (1.12, 5.95)], 12)     # the base's rolls
    turn(p(GRANITE), *c, [(1.06, 5.9), (1.02, 8.75)], 12)                                            # the shaft
    turn(p(CARVED), *c, [(1.1, 8.7), (1.08, 9.0), (1.34, 9.65), (1.42, 9.85)], 12)                  # the capital, carved with leaves
    for k in range(10): a = 2 * math.pi * k / 10; q = c + 1.27 * np.array([math.cos(a), math.sin(a)]); turn(p(COURSE), *q, [(.1, 9.0), (.17, 9.45), (.06, 9.72)], 4)
    turn(p(BLUESTONE), *c, [(1.46, 9.85), (1.46, 10.1), (1.3, 10.2), (1.3, 11.15)], 12); turn(p(GRANITE), *c, [(1.44, 11.15), (1.44, DRUM)], 12)
    lamp(p, t, w, DRUM)


def lamp(p, t, w, z):
    """The 1926 lamps: a scrolled base with the City of Melbourne's arms on both faces, and two globes on one arm."""
    B = BRIDGE; c = B.xy(t, w); g = p(GREEN)
    B.block(g, t - .62, t + .62, w - .42, w + .42, z, z + .12); B.block(g, t - .48, t + .48, w - .34, w + .34, z + .12, z + .72)
    for s in (-1, 1): B.frustum(g, [(t + s * .46, w - .3), (t + s * .46, w + .3), (t + s * .64, w + .3), (t + s * .64, w - .3)], [(t + s * .46, w - .3), (t + s * .46, w + .3), (t + s * .52, w + .3), (t + s * .52, w - .3)], z + .12, z + .62)
    B.block(p(GOLD), t - .57, t + .57, w - .43, w + .43, z + .72, z + .78)
    B.frustum(g, [(t - .55, w - .41), (t + .55, w - .41), (t + .55, w + .41), (t - .55, w + .41)], [(t - .17, w - .17), (t + .17, w - .17), (t + .17, w + .17), (t - .17, w + .17)], z + .78, z + 1.2)
    turn(g, *c, [(.17, z + 1.15), (.09, z + 1.36), (.15, z + 1.55), (.13, z + 1.72), (.08, z + 1.8), (.1, z + 2.1), (.26, z + 2.3)], 8)
    turn(p(GOLD), *c, [(.16, z + 1.5), (.17, z + 1.6), (.14, z + 1.7)], 8)
    B.block(g, t - .52, t + .52, w - .11, w + .11, z + 2.28, z + 2.38); turn(g, *c, [(.16, z + 2.38), (.05, z + 2.46), (.02, z + 2.6)], 6)
    for s in (-1, 1):
        q = B.xy(t + s * .42, w); turn(g, *q, [(.02, z + 1.98), (.06, z + 2.28)], 5); turn(g, *q, [(.11, z + 2.38), (.08, z + 2.46), (.13, z + 2.54)], 8)
        turn(p(WHITE, LIT), *q, [(.14, z + 2.54), (.21, z + 2.74), (.19, z + 2.92), (.12, z + 3.0)], 6); turn(g, *q, [(.16, z + 3.0), (.12, z + 3.1), (.05, z + 3.18), (.1, z + 3.24), (.01, z + 3.36)], 6)
    for side in (-1, 1):                                       # the arms: a red cross on white in a gilt wreath, the motto's blue ribbon
        F = B.face(side); u = float(B.at(side, t)); d = side * w + .34; b = z + .44
        F.relief(p(GOLD), ring(u, b, .2, .27, 10), d + .02, d - .02); F.relief(p(WHITE), Polygon([(u - .15, b + .17), (u + .15, b + .17), (u + .15, b - .06), (u, b - .2), (u - .15, b - .06)]), d + .03, d - .02)
        F.box(p('#b0302b'), u - .035, u + .035, b - .17, b + .17, d + .03, d + .045); F.box(p('#b0302b'), u - .15, u + .15, b - .02, b + .05, d + .03, d + .045)
        F.relief(p('#5b8fb5'), Polygon([(u - .42, b - .2), (u - .2, b - .27), (u + .2, b - .27), (u + .42, b - .2), (u + .42, b - .1), (u + .2, b - .17), (u - .2, b - .17), (u - .42, b - .1)]), d + .05, d - .02)


def abutment(p, end):
    """An end of the bridge: the face the last arch springs from, wing walls back along the approach, and the pillars on them."""
    B = BRIDGE; o, d, back = (0.0, -1, 43.0) if end == 0 else (LENGTH, 1, 43.0); T = lambda k: o + d * k; order = lambda a, b: (min(a, b), max(a, b))
    ts = np.linspace(*order(T(0), T(back)), 7); H = 15.35
    zs = np.linspace(-3, 5.2, 9)
    for i in range(8): B.block(p(COURSE if i % 2 else BLUESTONE), *order(T(-.05 if i % 2 else 0), T(3)), -H - (.05 if i % 2 else 0), H + (.05 if i % 2 else 0), zs[i], zs[i + 1])
    B.run(p(BLUESTONE), ts, -H + .05, H - .05, 0.0, lambda t: B.deck(t) - .45)              # the approach between the walls
    B.run(p(PAVING), ts, -H + .3, H - .3, lambda t: B.deck(t) - .45, lambda t: B.deck(t) - .3)
    for side in (-1, 1):
        W = lambda a, b: (side * a, side * b)
        B.run(p(COURSE), ts, *W(H - .1, H + .12), -1.0, lambda t: B.deck(t) - .3); B.run(p(CARVED), ts, *W(H - .3, H + .28), lambda t: B.deck(t) - .3, lambda t: B.deck(t) + .05)
        B.run(p(BLUESTONE), ts, *W(H - .3, H + .08), lambda t: B.deck(t) + .05, lambda t: B.deck(t) + .95); B.run(p(GRANITE), ts, *W(H - .4, H + .18), lambda t: B.deck(t) + .95, lambda t: B.deck(t) + 1.12)
        for k in (1.35, 9.0):                                  # square pillars, their courses cut deep
            c = T(k); B.block(p(COURSE), c - 1.3, c + 1.3, *W(H - .6, H + .95), -3, 5.2)
            for i in range(6): B.block(p(GRANITE if i % 2 else BLUESTONE), c - 1.05 - .08 * (i % 2), c + 1.05 + .08 * (i % 2), *W(H - .6, H + .62 + .08 * (i % 2)), 5.2 + i * .75, 5.2 + (i + 1) * .75)
            B.block(p(CARVED), c - 1.3, c + 1.3, *W(H - .75, H + .85), 9.7, 10.05); B.block(p(BLUESTONE), c - 1.1, c + 1.1, *W(H - .6, H + .65), 10.05, 10.95); B.block(p(GRANITE), c - 1.25, c + 1.25, *W(H - .72, H + .8), 10.95, 11.2)
    if end:                                                    # Southbank Promenade goes through the south abutment
        for side in (-1, 1): B.face(side).box(p('#211f1e', DARK), *order(float(B.at(side, T(3.2))), float(B.at(side, T(7.2)))), 1.0, 5.0, H + .1, H + .2)


def princes_bridge():
    p = Paint()
    for i, (a, b) in enumerate(SPANS):
        under(p, a, b)
        for side in (-1, 1): span(p, side, a, b, plate=i == 1)
    for t in PIERS: pier(p, t)
    abutment(p, 0); abutment(p, 1)
    return p.models('Princes Bridge', 'Bridge')
