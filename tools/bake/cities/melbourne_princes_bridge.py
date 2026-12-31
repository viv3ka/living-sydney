"""Princes Bridge (1888), for the bake: three flat iron arches between bluestone piers, with everything that makes it that bridge.

John Grainger's design, built by David Munro and opened on 4 October 1888. It is painted a pale blue-grey, its spandrels a deep
red behind cast-iron scrollwork, with a white roundel of arms at each springing; squat half-columns of Harcourt granite stand on
the bluestone cutwaters and carry the twin-globed green lamps put there in 1926, the city's arms on their bases. Each arch is
ten ribs evenly spaced, the two at the faces among them: girders of riveted plate bent to the arch, a web between two flanges,
cut square to their curve where they land on the piers, and braced one to the next by frames that run across the bridge,
face to face. The piers are rock-faced bluestone in small courses that the river has stained gold: the iron in the stone has
rusted where it stands in the water and near it. Dark runs come down them where water falls from the deck, they are round at
each end, and they stand on a paler footing the tide washes. The dressed stone over them is sandstone, a golden brown, and
the granite a warm grey-buff.

Measured or published:
  plan       OpenStreetMap's outline of the bridge (way 70955791, ODbL), which draws the bulge of each half-column: piers 34.4 m
             apart along the axis, on lines 15 degrees askew to it, the faces 30.8 m apart. It is given as 30 m wide and 120 m
             long, with spans of 33 m (Wikipedia, citing the City of Melbourne).
  height     the City of Melbourne's 2023 footprints put its highest masonry at 11.5 m AHD (structure 817391, CC BY 4.0). That
             is taken for the tops of the drums over the piers, and gives the scale for the levels below.
  iron       The Argus of 3 October 1888, as Garryowen's Chronicles of Early Melbourne (1888) condenses it and POI Australia
             ("Prince's Bridge c 1845") quotes that, read there on 31 December 2026: three spans of 100 ft, segmental
             arches rising 10 ft, each "formed of 10 ribs constructed of plate and angle iron" 3 ft deep at the springing
             and 2 ft 6 in at the crown, under a top boom and a spandrel filling of angle, T and plate iron; over the ribs,
             cross girders 12 in deep and about 5 ft 3 in apart carry the floor's bent plates. The face-work is cast iron.
             Between the parapets 99 ft: 63 ft of road and two footways of 18 ft. Ten ribs evenly across that stand 3.3 m
             (11 ft) apart. A land span of 24 ft at the south end. The bridge "very strongly resembles" Blackfriars in London.
  stone      the same account: bluestone ashlar; Malmsbury stone, "a finer, softer, and cleaner species of basalt, used for
             the carving and the more finely-finished work"; and Harcourt granite, each column one polished stone.
             From the map's author, who knows the bridge: the piers' bluestone has an unusual amount of staining, the
             dressed stone over them is sandstone, and the granite is a warm, speckled grey-buff (drawn here without its
             speckle). The dressed stone is painted as the author has it, a golden brown, not as The Argus's basalt.
  girders    from the map's author too: each rib has a girder's section, the ten are evenly spaced, the bracing runs across
             from rib to rib and on to the faces, and a rib meets the pier's stone at the small angle the square end of a
             bent girder makes, not plumb.
Read off photographs, scaled by that height and good to a few tenths of a metre: every other level here, the rhythm of posts and
brackets, the ornament and the colours. The photographs are on Wikimedia Commons.
  arches     "Princes Bridge, Melbourne, northwest view 20230219 1", at full size. The rise is the published 10 ft; where it
             stands is read here: an arch's soffit lands level with the foot of the column's base, on stone that leans with
             the rib's square end, and at the crown the rib comes up to the lowest string of the cornice, 1.1 m under the
             footway's edge. The cast-iron face tapers as the ribs do, about 0.9 m at the springing and 0.75 m at the crown.
             Scaled between the water and the drums' tops, the springing is 4.8 to 5.0 m and the crown 7.8 to 7.95 m.
  under      Marcus Wong's "Princes Bridge (Melbourne) underside" (2008, CC BY-SA 3.0): the ribs are riveted girders with a
             broad flange, here 0.4 m, and the frames between them a strut from rib to rib at the top of the ribs and a
             lighter one at the bottom, both running on across the bridge, with two bars aslant between them in each bay.
  piers      a photograph from the water's edge, looking up under an arch in evening light, gives their colour's hue and
             the frames every four metres or so, here 4.4 m. In the 2023 photograph, in plain daylight, the same stone is
             dark grey with pale lichen and patches of ochre. A photograph the map's author supplied (Unsplash+; the east
             face from the south bank, early on a December morning) gives the stone as it is drawn: rock-faced courses of
             about 0.4 m, in that sun a third to a half as bright as the white-painted iron beside them, dark runs down
             them from the deck, a paler course at the waterline, and cutwaters round on plan. The paint is set by that
             ratio and not by the photograph's own colours, which its copy here did not keep.
  the rest   "Melbourne (2299206671)", "Princes Bridge Melbourne 01a", "Princes Bridge Melbourne lamp" and "Melbourne (AU),
             Princes Bridge -- 2019 -- 1418" and "1428".
Not claimed: which arms are in which roundel. They are those of the councils that paid for the bridge, with Victoria's and the
Crown's, and nothing open to this file says where each hangs; so every roundel is drawn alike, a wreathed shield. The scrollwork
is a likeness of its density, not a tracing. So is the piers' stone: its courses are 0.5 m and a stone's face about 1.4 m
long, both larger than the bridge's, each face is two flat triangles, and where the stain is pale or dull and where a run
comes down is chance. The abutments' faces to the river are drawn in courses of a metre. Where each frame of bracing stands
along a rib is a guess at an even spacing. A rib's web is drawn 6 cm thick, several times the plate's, to be seen.
Left out, for the bridges' count of triangles: the top boom and the spandrel filling over each rib, a lattice plain in the
photograph near the springings; the ribs' stiffeners; the cross girders under the floor; and finer stone, which is why
the abutments' courses are twice the piers'.
Not settled: the deck against the columns. In the 2023 photograph the rail's top is about 0.15 m under the drums' tops; here it
is 0.7 m under. Either the deck here is half a metre low or the drums are half a metre high, and the point cloud would say
which. The deck here also falls 0.3 m from the middle arch's crown to the side arches', more than the photograph shows, so
the cornice cuts the top of the side arches' ribs at their crowns. The south span here is 34.5 m, where each is given as
100 ft (30.5 m).
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect, Point
from cities.bridge_parts import Bridge, Paint, LIT, DARK, arc, ring, turn, ellipse, bar

IRON, IRON_LIGHT, IRON_SHADE = '#a7b4c1', '#bcc7d1', '#8d9aa8'      # the arches, the mouldings that catch the light, what is set back
SCROLL, PANEL = '#a8433f', '#4a1f20'                                 # the spandrels' cast iron, and the shadow behind it
GREEN, BOSS, GOLD = '#22392f', '#6f8f78', '#c09a4a'                   # lamps and the balustrade's rail; the ribs' bosses; the lamps' gilding
RIB = '#5d3533'                                                      # the ribs under the deck, red lead gone brown
BLUESTONE, COURSE, GRANITE, SANDSTONE, LEAF = '#6e6a63', '#5d5953', '#b3a68d', '#9d7c4e', '#7f6440'      # LEAF: sandstone in its own shadow
# The piers' stone is paint as the bake stores it, which the app shows far lighter: in a low sun '#403c1d' is seen as about '#a0834a'.
STAINED = ('#403c1d', '#524b23', '#282512')                           # their bluestone gone gold with the river's iron: most of it, where it has bleached, and where it is dull
RUNS, FOOTING, JOINT = ('#0a0704', '#050403'), '#565030', '#0c0a08'   # where water runs down it from the deck, dark and darker; the course the tide washes; the joints
WHITE, PAVING, SHIELD = '#ece8de', '#a59f95', '#77716a'

AXIS = ((436.9, -578.0), (472.2, -675.5))      # the north and south abutments' faces, on the axis
#        t of the two abutments' faces and the two piers' middles
PIERS = (32.8, 67.2); LENGTH = 103.7
PIER, DRUM = 1.95, 11.5                        # half a pier's thickness; the tops of the drums
SPRING, CROWN = 4.85, 7.9                      # the arches' soffits at the springing and the crown: a rise of 10 ft
SEAT = SPRING + .85                            # the top of a rib's end, where it lands
CORNICE = 1.1                                  # from the footway's edge down to the string the arches' crowns come up to
FACE = 15.05                                   # the ribs' faces, from the axis
RIB_SPRING, RIB_CROWN = .914, .762             # a rib's depth at the springing (3 ft) and at the crown (2 ft 6 in), the two at the faces too
RIBS = np.linspace(-FACE + .15, FACE - .15, 10)[1:-1]      # the eight between the faces, spaced evenly with them: 3.31 m (11 ft) apart
BRACES = 6                                     # the frames of bracing from rib to rib, in each span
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
    h, R, zc, th = arch(a, b); back = RIB_SPRING * math.sin(th) + .02       # how far the rib's end leans back into the pier, and a little into its stone
    drop = ((R + RIB_CROWN)**2 - (R + RIB_SPRING)**2) / (2 * ((R + RIB_SPRING) * math.cos(th) - (R + RIB_CROWN)))       # the rib's back is a flatter circle, its centre this far under the soffit's
    disc = lambda k: Point(cu, zc).buffer(R + k, 40); over = lambda k: Point(cu, zc - drop).buffer(R + RIB_CROWN + drop + k, 40); top = dk - CORNICE + .03
    fan = Polygon([(cu, zc)] + [(cu + k * 2 * R * math.sin(th), zc + 2 * R * math.cos(th)) for k in (-1, 1)])      # between the radii through the springings
    body = rect(cu - h - back, SPRING - .75, cu + h + back, top).intersection(fan)
    web = body.difference(disc(0)); rib = body.intersection(over(0)).difference(disc(0))
    # the spandrels: the corner over each springing, framed, down to a point where rib and cornice close on it
    corner = rect(cu - h + .55, SPRING, cu + h - .55, top - .2).difference(over(.3)); corners = [g for g in getattr(corner, 'geoms', [corner]) if g.area > .4]
    holes = [g.intersection(rect(cu - h, 0, cu - h * .42, 99) if g.centroid.x < cu else rect(cu + h * .42, 0, cu + h, 99)) for g in corners]
    F.relief(p(IRON), web.difference(holes[0]).difference(holes[-1]), FACE, FACE - .3)
    F.relief(p(IRON_LIGHT), rib, FACE + .14, FACE)
    F.relief(p(IRON_SHADE), body.intersection(disc(.1)).difference(disc(0)), FACE + .2, FACE + .14)
    for g in holes:
        F.relief(p(PANEL), g, FACE - .22, FACE - .3); F.relief(p(GREEN), g.difference(g.buffer(-.07)).simplify(.002), FACE + .05, FACE - .22)
        s = 1 if g.centroid.x < cu else -1; e = g.bounds[0] if s > 0 else g.bounds[2]; mid = lambda x: (lambda q: (q.bounds[1], q.bounds[3]) if not q.is_empty else (0, 0))(g.intersection(rect(x - .01, 0, x + .01, 99)))
        lo, hi = mid(e + s * 1.0); r = min(.74, (hi - lo) / 2 - .06); m = (e + s * (r + .12), hi - r - .1)
        x = m[0] + s * (r + .42); inner = g.buffer(-.07)
        scroll = []                                           # scrolls that shrink toward the point, joined by a stem
        while True:
            lo, hi = mid(x); q = (hi - lo) / 2 - .08
            if q < .13: break
            for k in ((lo + hi) / 2,) if q < .4 else ((3 * lo + hi) / 4, (lo + 3 * hi) / 4): rr = min(q, .36) if q < .4 else q / 2; scroll += [ring(x, k, rr * .6, rr, 6), ellipse(x, k, rr * .3, rr * .3, 4)]
            x += s * max(1.75 * min(q, .4), 2.1 * rr, .3)           # a scroll's own width on, where the panel is tall
        lo, hi = g.bounds[1], g.bounds[3]; scroll += [ring(m[0], m[1] - 1.75 * r, .16, .3, 7), ring(m[0] + s * .62, m[1] - 1.45 * r, .16, .3, 7)]
        for q in scroll:
            q = q.intersection(inner)
            if q.area > .01: F.relief(p(SCROLL), q, FACE - .06, FACE - .2)
        disc_ = lambda k, n=14: ellipse(*m, k, k, n)
        F.relief(p(SCROLL), disc_(r), FACE + .06, FACE - .2); F.relief(p(WHITE), disc_(r * .84), FACE + .12, FACE + .06)
        F.relief(p(BOSS), ring(*m, r * .52, r * .68, 12), FACE + .16, FACE + .12)
        F.relief(p(SHIELD), Polygon([(m[0] - r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] + r * .34), (m[0] + r * .3, m[1] - r * .05), (m[0], m[1] - r * .42), (m[0] - r * .3, m[1] - r * .05)]), FACE + .19, FACE + .12)
    for x, z in arc(h, CROWN - SPRING, 18)[1:-1]:                    # the bosses along each rib
        v = np.array([x, z + SPRING - zc]); v = v / np.hypot(*v) * (R + (RIB_CROWN + (RIB_SPRING - RIB_CROWN) * (math.atan2(*v) / th)**2) / 2); F.relief(p(BOSS), ellipse(cu + v[0], zc + v[1], .12, .12, 4), FACE + .24, FACE + .14)
    # cornice: a string over the spandrels, paired mouldings, and scrolled brackets under the footway's edge
    ts = np.linspace(a - back, b + back, 9); W = lambda d0, d1: (side * d0, side * d1)
    along = lambda col, d0, d1, z0, z1: B.run(p(col), ts, *W(d0, d1), lambda t: B.deck(t) + z0, lambda t: B.deck(t) + z1)
    along(IRON_LIGHT, FACE - .3, FACE + .1, -CORNICE, -CORNICE + .12); along(IRON, FACE - .3, FACE, -CORNICE + .12, -.35); along(IRON_LIGHT, FACE, FACE + .1, -.75, -.66)
    along(IRON_LIGHT, FACE - .3, FACE + .42, -.35, -.02); along(IRON, FACE - .1, FACE + .22, -.02, .22)
    n = 16; bay = (b - a) / n; pitch = lambda t: float(B.deck(t))
    for k in range(n):
        t = a + (k + .5) * bay; z = pitch(t)
        F.box(p(IRON_LIGHT), U(t) - .13, U(t) + .13, z - .62, z - .35, FACE, FACE + .36); F.box(p(IRON_SHADE), U(t) - .1, U(t) + .1, z - .95, z - .62, FACE, FACE + .17)
    # balustrade: cast balusters between posts, under a green rail
    along(GREEN, FACE - .06, FACE + .2, 1.06, 1.17); along(IRON, FACE + .02, FACE + .12, .86, .95)
    for k in range(n + 1):
        t = min(max(a + k * bay, a + .1), b - .1); z = pitch(t); B.post(p(IRON_LIGHT), t, side * (FACE + .08), .2, .24, z + .22, z + 1.06)
        if k < n:
            for j in range(1, 5): B.post(p(IRON), t + bay * j / 5, side * (FACE + .07), .12, .09, z + .22, z + .88)
    if plate:       # the name, on both faces of the middle arch
        F.box(p(WHITE), cu - .9, cu + .9, CROWN + .03, CROWN + .73, FACE + .14, FACE + .32)
        for z0, w0, n0 in ((.36, .7, 9), (.1, .28, 4)):
            for k in range(n0): x = cu - w0 + (k + .5) * 2 * w0 / n0; F.box(p('#2b2d30', DARK), x - w0 / n0 * .6, x + w0 / n0 * .6, CROWN + z0 + .08, CROWN + z0 + .24, FACE + .32, FACE + .34)


def under(p, a, b):
    """What carries the deck between the faces: eight ribs evenly spaced with the two at the faces, each a girder bent to the
    arch, a web between two flanges, deepest at the springings and square to its curve at its ends; frames that brace rib to
    rib across the bridge at every seventh of the span, a strut above and a lighter one below with two bars aslant between
    them in each bay; and the plate over them."""
    B = BRIDGE; c = (a + b) / 2; h, R, zc, th = arch(a, b); e = RIB_SPRING * math.sin(th) + .02; m = p(RIB); n = 8
    depth = lambda q: RIB_CROWN + (RIB_SPRING - RIB_CROWN) * (q / th)**2
    x = np.array([-.2, .2, .05, .05, .2, -.2, -.05, -.05])      # a girder's section, across: flange, web, flange
    q = np.linspace(-th, th, n + 1)[:, None]; r = np.array([0, 0, .09, -.09, 0, 0, -.09, .09]) + np.array([0, 0, 0, 1, 1, 1, 1, 0]) * depth(q)     # and out from the soffit
    i = np.arange(n)[:, None] * 8; j = np.arange(8); k = (j + 1) % 8
    sides = np.stack([i + j, i + k, i + 8 + k, i + j, i + 8 + k, i + 8 + j], -1).reshape(-1, 3); end = np.array([0, 1, 2, 0, 2, 7, 7, 2, 3, 7, 3, 6, 6, 3, 4, 6, 4, 5]).reshape(-1, 3)
    for w in RIBS: m.add(B.P(c + (R + r) * np.sin(q), w + x, zc + (R + r) * np.cos(q)), np.concatenate([sides, end[:, ::-1], end + n * 8]))
    ws = [-FACE + .28, *RIBS, FACE - .28]                       # from the back of one face to the back of the other
    for t in np.linspace(a, b, BRACES + 2)[1:-1]:
        d = depth(math.asin((t - c) / R)); lo, hi = zc + math.sqrt(R**2 - (t - c)**2) + .14, zc + math.sqrt((R + d)**2 - (t - c)**2) - .14
        bar(m, B.P(t, ws[0], hi), B.P(t, ws[-1], hi), .1, .12); bar(m, B.P(t, ws[0], lo), B.P(t, ws[-1], lo), .1, .1)
        for w0, w1 in zip(ws, ws[1:]): bar(m, B.P(t, w0, hi), B.P(t, (w0 + w1) / 2, lo), .1, .1); bar(m, B.P(t, (w0 + w1) / 2, hi), B.P(t, w1, lo), .1, .1)
    # the floor: at a side arch's crown it rests on the ribs, as the cross girders do
    B.run(p(RIB, DARK), np.linspace(a - e, b + e, 7), -FACE + .3, FACE - .3, lambda t: B.deck(t) - .8, lambda t: B.deck(t) - .55)
    B.run(p(PAVING), np.linspace(a - e, b + e, 7), -FACE + .1, FACE - .1, lambda t: B.deck(t) - .55, lambda t: B.deck(t) - .14)


def rough(m, rng, q, out, back, zs, d):
    """Rock-faced stone as one solid: along the wall's line q in (t, w), the way out of it at each point in `out`, in courses
    between the heights zs, closed behind on the two points `back` deep in the wall. d is how far out each corner stands, a row
    for each height and a column for each point of q; its first and last rows are level, the beds the solid closes on. Within
    it each corner sits a little to one side too, as the stone split, so no two faces of it lie alike."""
    B = BRIDGE; q, out, back = (np.asarray(a, 'f8') for a in (q, out, back)); zs = np.asarray(zs, 'f8'); c, r = len(q) - 1, len(zs) - 1
    e = np.gradient(q, axis=0); e /= np.hypot(*e.T)[:, None]; slip = np.zeros((r + 1, c + 1)); slip[1:-1, 1:-1] = rng.uniform(-.3, .3, (r - 1, c - 1))
    g = q + out * d[..., None] + e * slip[..., None]; k = [0, 1, 0, 1, 0, 1]; zm = (zs[0] + zs[-1]) / 2
    v = np.vstack([B.P(g[..., 0], g[..., 1], zs[:, None]).reshape(-1, 3), B.P(back[k, 0], back[k, 1], [zs[0], zs[0], zs[-1], zs[-1], zm, zm])])
    F = lambda i, j: i * (c + 1) + j; b00, b01, b10, b11, m0, m1 = (r + 1) * (c + 1) + np.arange(6); f = []
    for i in range(r):
        for j in range(c):        # a stone's face is two triangles, split one way or the other
            f += [(F(i, j), F(i, j + 1), F(i + 1, j + 1)), (F(i, j), F(i + 1, j + 1), F(i + 1, j))] if rng.random() < .5 else [(F(i, j), F(i, j + 1), F(i + 1, j)), (F(i, j + 1), F(i + 1, j + 1), F(i + 1, j))]
    for j in range(c): f += [(b00, F(0, j + 1), F(0, j)), (b10, F(r, j), F(r, j + 1))]
    for i in range(r): f += [(m0, F(i, 0), F(i + 1, 0)), (m1, F(i + 1, c), F(i, c))]             # its ends fan from the middle of the back, which sees every course
    f = np.array(f + [(b00, b01, F(0, c)), (b10, F(r, c), b11), (m0, b00, F(0, 0)), (m0, F(r, 0), b10), (m1, F(0, c), b01), (m1, b11, F(r, c)),
                      (b00, m0, m1), (m0, b10, b11), (m0, b11, m1), (b00, m1, b01)]); t = v[f] - v.mean(0)
    m.add(v, f if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > 0 else f[:, ::-1])


def beds(rng, zs):
    """How far out each course's bed lies, from the bottom up: in at a joint and out at the belly of the stone between two,
    turn about, so each course leans its own way and takes the light as a band."""
    return np.where(np.arange(len(zs)) % 2, .17, .07) + np.r_[0, rng.uniform(-.03, .03, len(zs) - 2), 0]


def rock_face(p, rng, at, out, w0, w1, zs, lie, pitch, span=4.2):
    """A rock-faced wall from w0 to w1, `at(w)` its line in (t, w), `out` the way out of it and `lie` its courses' beds:
    stretches of stone a few metres long, each one shade of the river's stain, and between most of them a run where water
    comes down from the deck: a dark strip set back among the stones, some to the water and some that die out part of the
    way down."""
    B = BRIDGE; u = np.asarray(out, 'f8'); n = max(2, round((w1 - w0) / span)); r = len(zs) - 1; w = w0; last = lie
    runs = np.where(rng.random(n - 1) < .9, rng.uniform(.3, .8, n - 1), 0.); wide = rng.uniform(.6, 1.4, n); wide *= (w1 - w0 - runs.sum()) / wide.sum()
    for k in range(n):
        c = max(2, round(wide[k] / pitch)); q = np.array([at(x) for x in np.linspace(w, w + wide[k], c + 1)]); w += wide[k]
        d = lie[:, None] + rng.uniform(-.09, .09, (r + 1, c + 1)); d[[0, -1]] = lie[[0, -1], None]; d[:, 0] = last; d[:, -1] = lie if k == n - 1 else d[:, -1]; last = d[:, -1]
        rough(p(STAINED[rng.choice(3, p=(.45, .3, .25))]), rng, q, u, [q[0] - 1.3 * u, q[-1] - 1.3 * u], zs, d)
        if k == n - 1 or not runs[k]: continue
        a, b = at(w), at(w + runs[k]); w += runs[k]; i = int(rng.integers(0, r - 1)); x = rng.uniform(.02, .08, 4); last = lie
        slab = lambda d0, d1: [a - .2 * u, a + d0 * u, b + d1 * u, b - .2 * u]
        B.frustum(p(RUNS[rng.choice(2)]), slab(x[0], x[1]), slab(x[2], x[3]), zs[i], zs[-1])
        if i: B.frustum(p(STAINED[2]), slab(x[2], x[3]), slab(x[0], x[1]), zs[0], zs[i])


def nose(t, k, l, e=17.0, n=6):
    """A pier's plan in (t, w): k to each side of its middle, and round at each end, l beyond e."""
    a = np.linspace(0, math.pi, n + 1); return [(t + k * math.cos(x), e + l * math.sin(x)) for x in a] + [(t - k * math.cos(x), -e - l * math.sin(x)) for x in a]


def pier(p, t, th):
    """A pier across the river's line: rock-faced courses round at each end, on a footing the tide washes, a seat for the arches
    that land on it, and a half-column with its lamp on each end. th: the angle each of the two arches lands at, the one before
    the pier first."""
    B = BRIDGE; e = 17.0; k = PIER + .12; zs = np.linspace(.7, 4.75, 9); rng = np.random.default_rng(int(t * 10)); lie = beds(rng, zs)
    B.frustum(p(FOOTING), nose(t, k + .36, 1.85), nose(t, k + .3, 1.8), -3.0, zs[0]); B.block(p(JOINT), t - k + .4, t + k - .4, -e, e, zs[0], zs[-1])
    for s in (-1, 1):
        rock_face(p, rng, lambda w: np.array([t + s * k, w]), (s, 0), -e, e, zs, lie, 1.4)
        a = np.linspace(math.pi, 0, 7)[:, None]; q = np.hstack([t + k * np.cos(a), s * (e + 1.5 * np.sin(a))]); out = np.hstack([1.5 * np.cos(a), s * k * np.sin(a)]); out /= np.hypot(*out.T)[:, None]
        d = lie[:, None] + rng.uniform(-.09, .09, (len(zs), 7)); d[[0, -1]] = lie[[0, -1], None]; d[:, [0, -1]] = lie[:, None]
        rough(p(STAINED[rng.choice((0, 2), p=(.6, .4))]), rng, q, out, [(t - k + 1, s * (e - .5)), (t + k - 1, s * (e - .5))], zs, d)
    B.frustum(p(SANDSTONE), nose(t, PIER, 1.45), nose(t, PIER - .25, .2), 4.75, 5.25)                # weathered back to the columns
    # the seat: the stone leans back with the ribs' ends, which are square to their curves, and stands plumb from the top of them
    seat = lambda z: (lambda k0, k1: [(t - k0, -FACE - .2), (t + k1, -FACE - .2), (t + k1, FACE + .2), (t - k0, FACE + .2)])(*(PIER - (z - SPRING) * math.tan(q) for q in th))
    B.frustum(p(BLUESTONE), seat(SPRING - .05), seat(SEAT), SPRING - .05, SEAT); k = seat(SEAT)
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
    low = SPRING - .05; B.frustum(p(BLUESTONE), seat(low), seat(SEAT), low, SEAT)
    zs = np.linspace(.7, low, 5); rng = np.random.default_rng(end); B.block(p(FOOTING), *order(T(-.3), T(3)), -H - .1, H + .1, -3.0, zs[0]); B.block(p(JOINT), *order(T(.4), T(3)), -H, H, zs[0], low)
    rock_face(p, rng, lambda w: np.array([T(0), w]), (-d, 0), -H, H, zs, beds(rng, zs), 3.0, 5.0)           # its face to the river, in larger stones than the piers'
    B.run(p(BLUESTONE), ts, -H + .05, H - .05, 0.0, lambda t: B.deck(t) - .45)              # the approach between the walls
    B.run(p(PAVING), ts, -H + .3, H - .3, lambda t: B.deck(t) - .45, lambda t: B.deck(t) - .3)
    for side in (-1, 1):
        W = lambda a, b: (side * a, side * b)
        B.run(p(COURSE), ts, *W(H - .1, H + .12), -1.0, lambda t: B.deck(t) - .3); B.run(p(SANDSTONE), ts0, *W(H - .3, H + .28), lambda t: B.deck(t) - .3, lambda t: B.deck(t) + .05)
        B.run(p(BLUESTONE), ts0, *W(H - .3, H + .08), lambda t: B.deck(t) + .05, lambda t: B.deck(t) + .95); B.run(p(GRANITE), ts0, *W(H - .4, H + .18), lambda t: B.deck(t) + .95, lambda t: B.deck(t) + 1.12)
        for k in (1.45, 9.0):                                  # square pillars, their courses cut deep from the springing up
            c = T(k); B.block(p(STAINED[0]), c - 1.3, c + 1.3, *W(H - .6, H + .95), -3, low); step = (9.7 - low) / 6
            for i in range(6): B.block(p(GRANITE if i % 2 else BLUESTONE), c - 1.05 - .08 * (i % 2), c + 1.05 + .08 * (i % 2), *W(H - .6, H + .62 + .08 * (i % 2)), low + i * step, low + (i + 1) * step)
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
