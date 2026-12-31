"""Princes Bridge (1888), for the bake: three flat iron arches between bluestone piers, with everything that makes it that bridge.

John Grainger's design, built by David Munro and opened on 4 October 1888. It is painted a pale blue-grey, its spandrels a deep
red behind cast-iron scrollwork, with a white roundel of arms at each springing; squat half-columns of Harcourt granite stand on
the bluestone cutwaters and carry the twin-globed green lamps put there in 1926, the city's arms on their bases. Each arch is
ten ribs evenly spaced, the two at the faces among them: girders of riveted plate bent to the arch, a web between two flanges,
cut square to their curve where they land on the piers, and braced one to the next by crossed bars that run across the
bridge, face to face. The piers are rock-faced bluestone that the river has stained gold: the iron in the stone has rusted
where it stands in the water and near it. The dressed stone over them is sandstone, a golden brown, and the granite a warm
grey-buff.

Measured or published:
  plan       OpenStreetMap's outline of the bridge (way 70955791, ODbL), which draws the bulge of each half-column: piers 34.4 m
             apart along the axis, on lines 15 degrees askew to it, the faces 30.8 m apart. It is given as 30 m wide and 120 m
             long, with spans of 33 m (Wikipedia, citing the City of Melbourne).
  height     the City of Melbourne's 2023 footprints put its highest masonry at 11.5 m AHD (structure 817391, CC BY 4.0). That
             is taken for the tops of the drums over the piers, and gives the scale for the levels below.
  ribs       ten to an arch, of plate and angle iron, 3 ft deep at the crown: a description of the time quoted by POI Australia
             ("Prince's Bridge c 1845"), read only as a search result gave it on 31 December 2026, the page being down.
             Ten evenly across the bridge stand 3.3 m (11 ft) apart.
  stone      from the map's author, who knows the bridge: bluestone piers with an unusual amount of staining, dressed sandstone
             over them, and the half-columns' Harcourt granite a warm, speckled grey-buff (drawn here without its speckle).
  girders    from the map's author too: each rib has a girder's section and matches the arch at the face, the ten are evenly
             spaced, the bracing runs across from rib to rib and on to the faces, and a rib meets the pier's stone at the
             small angle the square end of a bent girder makes, not plumb.
Read off photographs, scaled by that height and good to a few tenths of a metre: every other level here, the rhythm of posts and
brackets, the ornament and the colours. A photograph from the water's edge, looking up under an arch in evening light, gives
the piers' colour and the crossed bars between the ribs every four metres or so, here 4.4 m. The ribs' depth is the 0.98 m
read for the arch at the face, which the 3 ft above bears out. Their section, 0.4 m across the flanges, is drawn after a
second photograph that looks to be of Blackfriars Bridge in London (1869), whose main features this bridge follows closely
(Victorian Heritage Database); its sizes are not taken. The other photographs are on Wikimedia Commons: "Princes Bridge,
Melbourne, northwest view 20230219 1", "Melbourne (2299206671)", "Princes Bridge Melbourne 01a", "Princes Bridge Melbourne
lamp" and "Melbourne (AU), Princes Bridge -- 2019 -- 1418" and "1428".
Not claimed: which arms are in which roundel. They are those of the councils that paid for the bridge, with Victoria's and the
Crown's, and nothing open to this file says where each hangs; so every roundel is drawn alike, a wreathed shield. The scrollwork
is a likeness of its density, not a tracing. So is the piers' stone: its blocks are larger than the bridge's, and which of
them the rust has taken is chance. Where each frame of bracing stands along a rib is a guess at an even spacing, and each
bay of it is drawn as one pair of crossed bars. A rib's web is drawn 6 cm thick, several times the plate's, to be seen.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect, Point
from cities.bridge_parts import Bridge, Paint, LIT, DARK, arc, ring, turn, ellipse, bar
from cities.painted import rgb

IRON, IRON_LIGHT, IRON_SHADE = '#a7b4c1', '#bcc7d1', '#8d9aa8'      # the arches, the mouldings that catch the light, what is set back
SCROLL, PANEL = '#a8433f', '#4a1f20'                                 # the spandrels' cast iron, and the shadow behind it
GREEN, BOSS, GOLD = '#22392f', '#6f8f78', '#c09a4a'                   # lamps and the balustrade's rail; the ribs' bosses; the lamps' gilding
RIB = '#5d3533'                                                      # the ribs under the deck, red lead gone brown
BLUESTONE, COURSE, GRANITE, SANDSTONE, LEAF = '#6e6a63', '#5d5953', '#b3a68d', '#9d7c4e', '#7f6440'      # LEAF: sandstone in its own shadow
RUST, PALE, DEEP = '#8f7038', '#a98c52', '#594224'                    # the river's stain on the bluestone; where it is thin and bleached, and where it runs dark
WHITE, PAVING, SHIELD = '#ece8de', '#a59f95', '#77716a'

AXIS = ((436.9, -578.0), (472.2, -675.5))      # the north and south abutments' faces, on the axis
#        t of the two abutments' faces and the two piers' middles
PIERS = (32.8, 67.2); LENGTH = 103.7
PIER, DRUM = 1.95, 11.5                        # half a pier's thickness; the tops of the drums
SPRING, CROWN = 5.15, 7.5                      # the arches' soffits at the springing and the crown
FACE = 15.05                                   # the ribs' faces, from the axis
DEPTH = .98                                    # a rib's depth across its curve: the two at the faces and the eight between them alike
RIBS = np.linspace(-FACE + .15, FACE - .15, 10)[1:-1]      # the eight between the faces, spaced evenly with them: 3.31 m (11 ft) apart
BRACES = 6                                     # the frames of crossed bars from rib to rib, in each span
BRIDGE = Bridge('Princes Bridge', *AXIS, 15.4, [(0, 9.3), (LENGTH / 2, 9.75), (LENGTH, 9.3)], skew=.27, reach=(42, 42), fall=.02,
                ways=(52137278, 52137279, 59341393, 71076652))
SPANS = ((0.0, PIERS[0] - PIER), (PIERS[0] + PIER, PIERS[1] - PIER), (PIERS[1] + PIER, LENGTH))


def arch(a, b):
    """The circle of an arch's soffit: half its span, its radius, the height of its centre, and the angle from the crown to a
    springing. A rib is cut square to its curve there, as a bent girder ends, so its end leans back from the plumb by that angle."""
    h = (b - a) / 2; R = (h * h + (CROWN - SPRING)**2) / (2 * (CROWN - SPRING)); return h, R, CROWN - R, math.asin(h / R)


def span(p, side, a, b, plate=False):
    """One face of one arch, from springing a to springing b."""
    B = BRIDGE; F = B.face(side); c = (a + b) / 2; dk = float(B.deck(c)); cu = float(B.at(side, c)); U = lambda t: float(B.at(side, t))
    h, R, zc, th = arch(a, b); back = DEPTH * math.sin(th) + .02    # how far the rib's end leans back into the pier, and a little into its stone
    disc = lambda k: Point(cu, zc).buffer(R + k, 90); top = dk - 1.42
    fan = Polygon([(cu, zc)] + [(cu + k * 2 * R * math.sin(th), zc + 2 * R * math.cos(th)) for k in (-1, 1)])      # between the radii through the springings
    body = rect(cu - h - back, SPRING - .75, cu + h + back, top).intersection(fan)
    web = body.difference(disc(0)); rib = body.intersection(disc(DEPTH)).difference(disc(0))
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
        F.relief(p(SHIELD), Polygon([(m[0] - r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] - r * .05), (m[0], m[1] - r * .42), (m[0] - r * .3, m[1] - r * .05)]), FACE + .19, FACE + .12)
    for x, z in arc(h, CROWN - SPRING, 18)[1:-1]:                    # the bosses along each rib
        v = np.array([x, z + SPRING - zc]); v = v / np.hypot(*v) * (R + .54); F.relief(p(BOSS), ellipse(cu + v[0], zc + v[1], .12, .12, 4), FACE + .24, FACE + .14)
    # cornice: a string over the spandrels, paired mouldings, and scrolled brackets under the footway's edge
    ts = np.linspace(a - back, b + back, 9); W = lambda d0, d1: (side * d0, side * d1)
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
    """What carries the deck between the faces: eight ribs like the two at the faces and evenly spaced with them, each a girder
    bent to the arch, a web between two flanges, its ends square to its curve; crossed bars from each rib to the next, face to
    face across the bridge, at every seventh of the span; and the plate over them."""
    B = BRIDGE; c = (a + b) / 2; h, R, zc, th = arch(a, b); e = DEPTH * math.sin(th) + .02; m = p(RIB); n = 8
    x, r = np.array([(-.2, 0), (.2, 0), (.03, .09), (.03, DEPTH - .09), (.2, DEPTH), (-.2, DEPTH), (-.03, DEPTH - .09), (-.03, .09)]).T   # a girder's section: across, and out from the soffit
    q = np.linspace(-th, th, n + 1)[:, None]; i = np.arange(n)[:, None] * 8; j = np.arange(8); k = (j + 1) % 8
    sides = np.stack([i + j, i + k, i + 8 + k, i + j, i + 8 + k, i + 8 + j], -1).reshape(-1, 3); end = np.array([0, 1, 2, 0, 2, 7, 7, 2, 3, 7, 3, 6, 6, 3, 4, 6, 4, 5]).reshape(-1, 3)
    for w in RIBS: m.add(B.P(c + (R + r) * np.sin(q), w + x, zc + (R + r) * np.cos(q)), np.concatenate([sides, end[:, ::-1], end + n * 8]))
    ws = [-FACE + .28, *RIBS, FACE - .28]                       # from the back of one face to the back of the other
    for t in np.linspace(a, b, BRACES + 2)[1:-1]:
        lo, hi = zc + math.sqrt(R**2 - (t - c)**2) + .16, zc + math.sqrt((R + DEPTH)**2 - (t - c)**2) - .16
        for w0, w1 in zip(ws, ws[1:]): bar(m, B.P(t, w0 + .02, lo), B.P(t, w1 - .02, hi), .06, .11); bar(m, B.P(t, w0 + .02, hi), B.P(t, w1 - .02, lo), .06, .11)
    B.run(p(RIB, DARK), np.linspace(a - e, b + e, 7), -FACE + .3, FACE - .3, lambda t: B.deck(t) - 1.3, lambda t: B.deck(t) - .95)
    B.run(p(PAVING), np.linspace(a - e, b + e, 7), -FACE + .1, FACE - .1, lambda t: B.deck(t) - .95, lambda t: B.deck(t) - .14)


def stone(z, dark=False, tone=None):
    """The paint of bluestone at height z over the river: rusted most in the courses at the waterline, and less with each one
    above. A course is one shade (dark is every other one); a block on it may be bleached (tone 1) or run dark (2)."""
    k = round(float(np.clip(1.05 - z / 5.5, .25, 1)) * 4) / 4; c = np.array(rgb(COURSE if dark else BLUESTONE), 'f8'); c += (np.array(rgb(RUST)) - c) * .9 * k
    if tone: c += (np.array(rgb(PALE if tone == 1 else DEEP)) - c) * (.3 + .4 * k)
    return tuple(int(round(v)) for v in c)


SEAT = SPRING + .94                             # the top of a rib's end, where it lands


def pier(p, t, th):
    """A pier across the river's line: rock-faced courses with a cutwater at each end, a seat for the arches that land on it, and
    a half-column with its lamp on each end. th: the angle each of the two arches lands at, the one before the pier first."""
    B = BRIDGE; e = 17.0
    plan = lambda k, l: [(-k, -e), (-k * .62, -e - l), (k * .62, -e - l), (k, -e), (k, e), (k * .62, e + l), (-k * .62, e + l), (-k, e)]
    at = lambda r: [(t + a, b) for a, b in r]
    zs = np.linspace(-3.0, 4.75, 11); rng = np.random.default_rng(int(t * 10))
    for i in range(10):                                        # each course stands a little in or out of the next, as rock-faced stone does
        k = PIER + .22 - .03 * i + (.06 if i % 2 else 0); r = at(plan(k, 1.5 + (.05 if i % 2 else 0))); z = (zs[i] + zs[i + 1]) / 2; B.frustum(p(stone(z, i % 2)), r, r, zs[i], zs[i + 1])
        if zs[i] < 0: continue
        for s in (-1, 1):                                      # and so does each block of it, left rough as it was split: no two faces lie alike
            w = -e + .1
            while w < e - .1:
                n = min(w + rng.uniform(2.6, 5.0), e - .1); n = e - .1 if e - .1 - n < 1.6 else n; d = rng.uniform(.03, .17, 4); f = t + s * (k - .05)
                ring_ = lambda a, b: [(f, w + .03), (f + s * (.05 + a), w + .03), (f + s * (.05 + b), n - .03), (f, n - .03)]
                B.frustum(p(stone(z, i % 2, rng.choice(3, p=(.45, .3, .25)))), ring_(d[0], d[1]), ring_(d[2], d[3]), zs[i] + .03, zs[i + 1] - .03); w = n
            c = np.array([(t - k, s * e), (t - .62 * k, s * (e + 1.5)), (t + .62 * k, s * (e + 1.5)), (t + k, s * e)])
            for a, b in zip(c, c[1:]):                         # the cutwater's three faces, a block each
                u = (b - a) / np.hypot(*(b - a)); o = np.array([-u[1], u[0]]) * s; d = rng.uniform(.03, .15, 4)
                ring_ = lambda x, y: [a + u * .03 - o * .05, a + u * .03 + o * x, b - u * .03 + o * y, b - u * .03 - o * .05]
                B.frustum(p(stone(z, i % 2, rng.choice(3, p=(.45, .3, .25)))), ring_(d[0], d[1]), ring_(d[2], d[3]), zs[i] + .03, zs[i + 1] - .03)
    B.frustum(p(SANDSTONE), at(plan(PIER, 1.45)), at(plan(PIER - .25, .2)), 4.75, 5.25)              # weathered back to the columns
    # the seat: the stone leans back with the ribs' ends, which are square to their curves, and stands plumb from the top of them
    seat = lambda z: (lambda k0, k1: [(t - k0, -FACE - .2), (t + k1, -FACE - .2), (t + k1, FACE + .2), (t - k0, FACE + .2)])(*(PIER - (z - SPRING) * math.tan(q) for q in th))
    B.frustum(p(BLUESTONE), seat(5.2), seat(SEAT), 5.2, SEAT); k = seat(SEAT)
    B.block(p(BLUESTONE), k[0][0], k[1][0], -FACE - .2, FACE + .2, SEAT, lambda x: B.deck(x) - .3); B.block(p(PAVING), t - PIER, t + PIER, -FACE + .3, FACE - .3, lambda x: B.deck(x) - .3, lambda x: B.deck(x) - .14)
    for side in (-1, 1): column(p, t, side)


def column(p, t, side):
    B = BRIDGE; w = side * 15.55; c = B.xy(t, w); F = B.face(side); u = float(B.at(side, t))
    B.block(p(BLUESTONE), t - 1.55, t + 1.55, side * (FACE - .4), side * (FACE + .3), 5.2, DRUM - .55)
    turn(p(SANDSTONE), *c, [(1.45, 5.0), (1.45, 5.4), (1.3, 5.5), (1.36, 5.7), (1.12, 5.95)], 12)     # the base's rolls
    turn(p(GRANITE), *c, [(1.06, 5.9), (1.02, 8.75)], 12)                                            # the shaft
    turn(p(SANDSTONE), *c, [(1.1, 8.7), (1.08, 9.0), (1.34, 9.65), (1.42, 9.85)], 12)                  # the capital, carved with leaves
    for k in range(10): a = 2 * math.pi * k / 10; q = c + 1.27 * np.array([math.cos(a), math.sin(a)]); turn(p(LEAF), *q, [(.1, 9.0), (.17, 9.45), (.06, 9.72)], 4)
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


def abutment(p, end, th):
    """An end of the bridge: the face the last arch springs from and its seat, which leans as a pier's does (th: the angle the
    arch lands at), wing walls back along the approach, and the pillars on them."""
    B = BRIDGE; o, d, back = (0.0, -1, 43.0) if end == 0 else (LENGTH, 1, 43.0); T = lambda k: o + d * k; order = lambda a, b: (min(a, b), max(a, b))
    lean = lambda z: (z - SPRING) * math.tan(th); H = 15.35
    ts0 = np.linspace(*order(T(0), T(back)), 7); ts = np.linspace(*order(T(lean(SEAT)), T(back)), 7)     # what stands over the face, and what stands behind the ribs' ends
    seat = lambda z: [(T(lean(z)), -H - .12), (T(1.2), -H - .12), (T(1.2), H + .12), (T(lean(z)), H + .12)]
    B.frustum(p(BLUESTONE), seat(5.2), seat(SEAT), 5.2, SEAT)
    zs = np.linspace(-3, 5.2, 9)
    for i in range(8): B.block(p(stone((zs[i] + zs[i + 1]) / 2, i % 2)), *order(T(-.05 if i % 2 else 0), T(3)), -H - (.05 if i % 2 else 0), H + (.05 if i % 2 else 0), zs[i], zs[i + 1])
    B.run(p(BLUESTONE), ts, -H + .05, H - .05, 0.0, lambda t: B.deck(t) - .45)              # the approach between the walls
    B.run(p(PAVING), ts, -H + .3, H - .3, lambda t: B.deck(t) - .45, lambda t: B.deck(t) - .3)
    for side in (-1, 1):
        W = lambda a, b: (side * a, side * b)
        B.run(p(COURSE), ts, *W(H - .1, H + .12), -1.0, lambda t: B.deck(t) - .3); B.run(p(SANDSTONE), ts0, *W(H - .3, H + .28), lambda t: B.deck(t) - .3, lambda t: B.deck(t) + .05)
        B.run(p(BLUESTONE), ts0, *W(H - .3, H + .08), lambda t: B.deck(t) + .05, lambda t: B.deck(t) + .95); B.run(p(GRANITE), ts0, *W(H - .4, H + .18), lambda t: B.deck(t) + .95, lambda t: B.deck(t) + 1.12)
        for k in (1.35, 9.0):                                  # square pillars, their courses cut deep
            c = T(k); B.block(p(COURSE), c - 1.3, c + 1.3, *W(H - .6, H + .95), -3, 5.2)
            for i in range(6): B.block(p(GRANITE if i % 2 else BLUESTONE), c - 1.05 - .08 * (i % 2), c + 1.05 + .08 * (i % 2), *W(H - .6, H + .62 + .08 * (i % 2)), 5.2 + i * .75, 5.2 + (i + 1) * .75)
            B.block(p(SANDSTONE), c - 1.3, c + 1.3, *W(H - .75, H + .85), 9.7, 10.05); B.block(p(BLUESTONE), c - 1.1, c + 1.1, *W(H - .6, H + .65), 10.05, 10.95); B.block(p(GRANITE), c - 1.25, c + 1.25, *W(H - .72, H + .8), 10.95, 11.2)
    if end:                                                    # Southbank Promenade goes through the south abutment
        for side in (-1, 1): B.face(side).box(p('#211f1e', DARK), *order(float(B.at(side, T(3.2))), float(B.at(side, T(7.2)))), 1.0, 5.0, H + .1, H + .2)


def princes_bridge():
    p = Paint()
    for i, (a, b) in enumerate(SPANS):
        under(p, a, b)
        for side in (-1, 1): span(p, side, a, b, plate=i == 1)
    th = [arch(a, b)[3] for a, b in SPANS]
    for i, t in enumerate(PIERS): pier(p, t, th[i:i + 2])
    abutment(p, 0, th[0]); abutment(p, 1, th[-1])
    return p.models('Princes Bridge', 'Bridge')
