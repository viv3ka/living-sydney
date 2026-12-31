"""Forum Melbourne (John Eberson with Bohringer, Taylor and Johnson, 1929; the State Theatre until 1962): hand-built as painted
pieces (cities/painted.py), on the corner of Flinders and Russell Streets.

A picture palace dressed as a Moorish fantasy in cement render: the clock tower on the corner, each face of its shaft sunk under a
lobed head, with a lantern hung between tall pierced screens, barley-sugar columns at its corners, a parapet on scrolled brackets
and a jewelled copper dome over the four clocks; a tall eight-sided minaret at the west end of the Flinders Street front and two
lesser ones on the piers either side of the entrance bay; walls crossed by fillets in diamonds under a cornice of hanging arches,
a blind arcade and leaf-shaped merlons; griffins on columns beside horseshoe windows; and a turret where the Russell Street front
gives way to the plain stage end.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), about seven points to the square metre: the walls' lines and their tops, the
    tower's stages (a shaft 8.6 m square, the parapet 10 m, the clocks' octagon 6.9 m, the dome's top at 56.0 m AHD), the minarets'
    places, stages and tops, the piers' plans (eight-sided, half in the wall), the turret, the roofs, the awnings' steps up Russell
    Street and the street's own levels.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 806370: the plan, 36.5 m by 55.7 m, which the point cloud agrees with.
  Marriner Group (the owner), "Forum Melbourne history": the clock tower rose 49 m from the street. The point cloud stops at the dome;
    a photograph puts the finial's tip 3.3 m above it, 48.2 m above the kerb at the corner. Its tip is drawn at 59.5 m AHD.
  Victorian Heritage Register H0438, as its statement is quoted in search results (its pages refuse automated reading): "a jewelled clock
    tower with a copper clad Saracenic dome, minarets and barley sugar columns and rich pressed cement decoration".
  Photographs on Wikimedia Commons: "Melbourne (AU), Forum Melbourne -- 2019 -- 1585" (the corner, its verticals upright: the levels of
    the tower and of both fronts are read off it between the surveyed kerb, parapets and dome, each at its own distance from the camera,
    which stood on the corner's diagonal some 40 m off; and, at full size, the tower's stars, chevrons, corner shafts and lions); "AUS Melbourne, Central Business District, Flinders Street 032" (close under
    the Flinders Street front: the outlines of the windows' heads, the cornice's arches and corbels, the blind arcade, the lattice and
    where its fillets meet in the arches, and the griffins, its heights scaled between levels the first photograph gives, since it looks steeply up); "Melbourne, Australia -
    panoramio (30)" (the entrance bay: its piers' bands and lattice, the loggia's shafts and capitals, the hanging arches under it) and
    "Melbourne, Australia - panoramio (34)" (Russell Street from the north).

Levels on the two fronts are good to about 0.4 m, and the arches' outlines to a few centimetres in a metre. Estimated: how far the
awnings stand out, the ground floor under them, the windows of the stage end, and everything toward Hosier Lane and Rutledge Lane,
which no photograph here shows. On the tower each spandrel has its star of eight points, under a band of chevrons; the carving between
the rays, the scrolls on the cornice's blocks and the screens' interlace are left out (the screens are one dark brown, with the
small bronze masks set in them). The lions and griffins are blocked out: a lion's mane, snout, open mouth and jaw; a griffin's body,
beak, forelegs and two swept-back wings. The night lighting (the fronts floodlit, the sign and the awnings' bulbs lit) is a guess.

The smallest parts here (the blind arcade's arches are a hand wide, the lattice's fillets 8 cm) need the finer points of fine.py,
a sixty-fourth of a metre: `repeat` keeps to whatever grid the bake has, and on sixteenths of a metre those parts come out rough.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely import union_all
from cities.painted import Paint, DARK, GLASS, LIT
from cities.classical import Frame, gon
from cities.melbourne_station import _clock
from cities.sydney_landmarks import Mesh, UP, wind_outward

LON, LAT, AXIS = 144.9693879, -37.8164860, 340.0     # the middle of the surveyed plan; +a runs up Russell Street, +b east along Flinders Street
U0, U1, V0, V1 = -18.4, 18.8, -27.75, 28.0           # the walls: on Hosier Lane, Russell Street, Flinders Street and Rutledge Lane
TOWER, HALF = (14.6, -23.55), 4.3                    # the clock tower's axis and half its shaft
WEST = (-16.7, -26.7)                                # the tall minaret's axis
PIERS = (-5.5, .4)                                   # the two eight-sided piers of the entrance bay, each under a minaret
TURRET = 4.3                                         # where the turret's pier stands along Russell Street
# m AHD. The kerb is 10.6 to 11.2 along Flinders Street and climbs Russell Street from 11.7 to 15.4
AWNING, BELT, SILL, ARCH, FRIEZE, CAP, TOP = 15.0, 17.1, 19.3, 29.5, 32.0, 33.8, 34.5
ARCH_DROP = FRIEZE - .3 - 1.23 - ARCH                # how far the cornice's corbels hang below its arches' springing: to ARCH
PEAK = 30.65                                         # where the lattice's fillets meet in each of those arches, a little over its springing
SHAFT, BLOCK, DECK, DRUM, SPRING, CROWN, TIP = 41.7, 43.8, 45.7, 50.6, 50.6, 56.0, 59.5          # the tower: its brackets' foot, the parapet's block, its deck, the clocks' drum, the dome
# cement render, as it photographs in sun; and the tower's screens
RENDER, PALE, LINE, DEEP, SCREEN = '#c6b08e', '#d6c4a4', '#a48d6c', '#6b5a46', '#43362c'          # the screens are pierced render over the dark: brown in sun, black in shade
CARVED = '#b8a27f'                                   # render carved all over in low relief, which reads a tone down
# copper gone to patina, the pale blue-green of verdigris: the small domes and finials, the cast griffins and lions, and on the great dome
# the panels a tone deeper than the ribs that cross them
COPPER, BRONZE, PANEL, RIB, JEWEL = '#86b8a6', '#7fae9d', '#5f9584', '#a8d0c0', '#e4e2d4'
ZINC = '#a9bcc4'                                     # the spikes over the windows
try: from fine import Q as _Q, FINE as _FINE; GRID = 1 / (_Q * _FINE)          # what the baked city keeps a painted model's point to: 1/64 m with fine.py
except ImportError: GRID = 1 / 16                                                # and 1/16 m (bake.py's Q) before it


def snap(q): return np.round(np.asarray(q, 'f8') / GRID) * GRID


def repeat(m, W, u0, u1, pitch, one, rise=0.0):
    """Copies of one part side by side along a wall from u0 to u1, about `pitch` apart; one(mesh, wall, step) draws it about that wall's
    u = 0. Each copy is the first moved by whole steps of the bake's grid along the compass axis the wall mostly follows (and `rise` up each
    time), so the bake rounds every copy alike and they stay evenly spaced in the baked city, where parts drawn one by one at their own
    places are each rounded differently. The step so drawn is a little off `pitch`, and the run is centred between u0 and u1. Returns the
    middle of each."""
    w = W.U * pitch; a = int(np.abs(w[:2]).argmax()); w = w * (max(1, round(abs(w[a]) / GRID)) * GRID / abs(w[a])); s = float(np.linalg.norm(w[:2])); dz = float(snap(rise))
    n = max(1, int((u1 - u0) / s + .5)); first = (u0 + u1 - (n - 1) * s) / 2; t = Mesh(); one(t, W.moved(u=first), s); v, f = t.arrays()
    for i in range(n): m.add(v + [*snap(w[:2] * i), dz * i], f)
    return [first + i * s for i in range(n)]


def sym(right): return Polygon(right + [(-u, w) for u, w in right[::-1]])            # an outline from its right half, crown first
def moved(q, u=0.0, w=0.0, k=1.0): return Polygon([(u + x * k, w + y * k) for x, y in q.exterior.coords[:-1]])
def octo(b, a, ap): return gon(b, a, ap / math.cos(math.pi / 8), 8)                  # an eight-sided plan by the distance to its faces, a face square to each of the frame's axes
def half_round(r, n=5, gad=0.0):
    """Half a ring standing on a wall, in (u, d): n points, every other one drawn in by `gad` for a dome gathered in gores."""
    return [(r * (1 - gad * (i % 2)) * math.cos(t), r * (1 - gad * (i % 2)) * math.sin(t)) for i, t in enumerate(np.linspace(0, math.pi, n))]


# The Forum's arches. None is a plain pointed arch: openings are horseshoes that come to a point, the cornice hangs on keel arches, the
# minarets' stages are cusped, and each face of the tower is sunk under a lobed head (drawn where it is used).
def horseshoe(u, w0, w1, hw, swell=.2, point=1.3, n=7):
    """A pointed horseshoe's outline about u: jambs hw either side up from w0, then a head that swells wider than they stand before its two
    arcs close to a point at w1, `point` times its half width above its widest line. The windows' are 1.54 by 0.18 (read off "Flinders Street
    032", its heights scaled by the levels the survey gives); a round horseshoe is 1. The head is about 2.3 hw tall: give it room."""
    X = hw * (1 + swell); e = (point * point - 1) * X / 2; R = X + e; t1 = math.acos(e / R); t0 = -math.acos(min(1, (hw + e) / R)); c = w1 - R * math.sin(t1)
    right = [(-e + R * math.cos(t), c + R * math.sin(t)) for t in np.linspace(t0, t1, n)]; right[0] = (hw, right[0][1]); right[-1] = (0, w1)
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + x, y) for x, y in right] + [(u - x, y) for x, y in right[-2::-1]])
def impost(w1, hw, swell=.2, point=1.3):
    """The level such a head springs from, where its jambs end."""
    X = hw * (1 + swell); e = (point * point - 1) * X / 2; R = X + e; return w1 - math.sqrt(R * R - e * e) - math.sqrt(max(0, R * R - (hw + e) ** 2))


KEEL = [(1, 0), (.97, .3), (.82, .58), (.52, .79), (.24, .89), (.08, .95), (0, 1)]          # half a keel arch: (out from its middle, up), each as a share
# a griffin's wing, from its shoulder: (out along its slant, up), the feathers' ends down its trailing edge
WING = [(0, .7), (.08, .62), (.22, .6), (.26, .74), (.4, .78), (.36, .95), (.48, 1.02), (.4, 1.2), (.5, 1.3), (.44, 1.5), (.42, 1.78), (.3, 1.62), (.12, 1.3), (0, 1.02)]
HUNG = [(1, 0), (.9, .22), (.74, .43), (.48, .64), (.21, .86), (0, 1)]                        # half an arch of the cornice, as the same photograph has it: nearly straight, a little full below
KEEL4 = [(1, 0), (.9, .5), (.42, .86), (0, 1)]                                                 # the same for one a hand wide
CUSP = [(1, 0), (1, .2), (.92, .42), (.76, .54), (.58, .52), (.5, .46), (.56, .62), (.6, .8), (.52, 1.02), (.32, 1.22), (.12, 1.36), (0, 1.45)]   # half a three-lobed arch, in half widths
def keel(u, w0, w1, hw, rise, shape=KEEL):
    """A keel arch's outline: upright sides from w0, then each curving in and, near the top, turning up to a point at w1, `rise` above its springing."""
    right = [(hw * x, w1 - rise + rise * y) for x, y in shape]
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + x, y) for x, y in right] + [(u - x, y) for x, y in right[-2::-1]])


def cusped(u, w0, w1, hw):
    """A three-lobed arch's outline: a pointed lobe over a cusp each side, its point at w1."""
    right = [(hw * x, w1 + hw * (y - 1.45)) for x, y in CUSP]
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + x, y) for x, y in right] + [(u - x, y) for x, y in right[-2::-1]])


def twist(m, F, b, a, r, z0, z1, turn=1.7, n=6, per=6):
    """A barley-sugar column: one solid whose two-lobed section turns once every `turn` metres as it climbs."""
    k = max(2, round((z1 - z0) / turn * per)); x = np.arange(n) * 2 * math.pi / n; v = []
    for z in np.linspace(z0, z1, k + 1):
        t = 2 * math.pi * (z - z0) / turn; v += [F.O + (F.B * math.cos(q) + F.A * math.sin(q)) * r * (1 + .24 * math.cos(2 * (q - t))) + F.B * b + F.A * a + UP * z for q in x]
    c = F.O + F.B * b + F.A * a; v += [c + UP * z0, c + UP * z1]; lo, hi = len(v) - 2, len(v) - 1; f = []
    for i in range(k):
        for j in range(n): p, q = i * n + j, i * n + (j + 1) % n; f += [(p, q, q + n), (p, q + n, p + n)]
    for j in range(n): f += [(lo, (j + 1) % n, j), (hi, k * n + j, k * n + (j + 1) % n)]
    v = np.array(v); m.add(v, wind_outward(v, np.array(f)))


def faceted(m, F, b, a, prof, n=16):
    """A dome as one solid through rings of n points at (radius, height), each turned half a step from the one below, so that its faces
    are the triangles of a lattice of diamonds. Returns the rings."""
    c = F.O + F.B * b + F.A * a; R = [np.array([c + (F.B * math.cos(t) + F.A * math.sin(t)) * r + UP * z for t in (np.arange(n) + .5 * (j % 2)) * 2 * math.pi / n]) for j, (r, z) in enumerate(prof)]
    v = np.concatenate(R + [[c + UP * prof[0][1]], [c + UP * prof[-1][1]]]); lo, hi = len(v) - 2, len(v) - 1; f = []
    for j in range(len(prof) - 1):
        for i in range(n):
            p, q = j * n + i, j * n + (i + 1) % n
            f += [(p, q, p + n), (p + n, q, q + n)] if j % 2 == 0 else [(p, q, q + n), (p, q + n, p + n)]
    k = (len(prof) - 1) * n
    for i in range(n): f += [(lo, (i + 1) % n, i), (hi, k + i, k + (i + 1) % n)]
    m.add(v, wind_outward(v, np.array(f))); return R


def loft(m, rings):
    """One closed solid through rings of as many points each, from the foot up, capped at both ends: a turned piece's whole profile, where a
    prism for each step of it would spend half its triangles on the faces between them."""
    R = [np.asarray(r, 'f8') for r in rings]; n = len(R[0]); v = np.concatenate(R); k = (len(R) - 1) * n; f = [(0, j + 1, j) for j in range(1, n - 1)] + [(k, k + j, k + j + 1) for j in range(1, n - 1)]
    for i in range(len(R) - 1):
        for j in range(n): p, q = i * n + j, i * n + (j + 1) % n; f += [(p, q, q + n), (p, q + n, p + n)]
    m.add(v, wind_outward(v, np.array(f)))


def jewel(m, c, r):
    """A small eight-faced stud about a point."""
    m.add(c + r * np.array([[1., 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]), [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])


def diaper(u0, u1, z0, at, du, dz=1.65, clear=None, w=.08):
    """The fillets that cross a wall in diamonds du wide and dz tall, from z0 up between u0 and u1, each a strip of its own, stopped where
    `clear` is left bare. `at` is one of their topmost crossings, (u, z): du is half the cornice's pitch and `at` the middle of one of its
    arches, so the fillets run up into every arch and come to a point there (and to one behind every corbel), and nothing is cut off flat.
    (One outline of them all has rows of points in line, which Wall.relief cannot close.)"""
    k = dz / du; c, z = at; lift = w / 2 * math.hypot(1, k); n = int(((u1 - u0) + (z - z0) / k) / du) + 3; out = []
    roof = [(c + i * du / 2, z + lift - (dz / 2 if i % 2 else 0)) for i in range(2 * n, -2 * n - 1, -1)]          # the zigzag the topmost fillets make, a point over each crossing
    area = Polygon([(c - n * du, z0 - 1), (c + n * du, z0 - 1), *roof]).intersection(rect(u0, z0, u1, z + 1))
    if clear is not None: area = area.difference(clear)
    for i in range(-n, n + 1):
        for e in (-1, 1):
            g = LineString([(c + i * du - 60, z - e * 60 * k), (c + i * du + 60, z + e * 60 * k)]).buffer(w / 2, cap_style='flat').intersection(area)
            out += [q.simplify(.001) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .01]
    return out


def forum():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.3); wall, trim, line, deep, screen = (p(c) for c in (RENDER, PALE, LINE, DEEP, SCREEN))
    back, roof, grey = p(RENDER, DARK), p('#8b9093', DARK), p('#6f7376', DARK)                    # the lanes' walls and the roofs stand in the dark
    copper, bronze, panel, rib, stud, zinc, carved = (p(c) for c in (COPPER, BRONZE, PANEL, RIB, JEWEL, ZINC, CARVED)); gl = p('#2b3238', GLASS)
    S, E, Wl = F.wall(0, V0, 'S'), F.wall(U1, 0, 'E'), F.wall(U0, 0, 'W')                          # Flinders Street (u runs east), Russell Street (u runs north), Hosier Lane
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    def turned(m, b, a, prof, n=8):
        """A turned piece about (b, a): n sides through (radius, height) from its foot up, as one solid."""
        loft(m, [[at(x, y, z) for x, y in gon(b, a, r, n)] for r, z in prof])
    def eight(m, b, a, prof):
        """The same for an eight-sided piece whose faces are square to the frame, given by the distance to a face."""
        loft(m, [[at(x, y, z) for x, y in octo(b, a, r)] for r, z in prof])
    def half(m, W, prof, n=5, gad=0.0):
        """And for half a turned piece standing on a wall, about the wall's own origin."""
        loft(m, [[W.P(u, z, d) for u, d in half_round(r, n, gad)] for r, z in prof])

    # ---- what both fronts are dressed in
    def belt(W, u0, u1):
        """The band over the ground storey: a blind balustrade between two mouldings, and a plain frieze."""
        W.box(trim, u0, u1, BELT, BELT + .3, 0, .3); W.box(line, u0, u1, BELT + .3, BELT + 1.0, 0, .08); W.box(trim, u0, u1, BELT + 1.0, BELT + 1.3, 0, .34); W.box(trim, u0, u1, BELT + 1.3, SILL, 0, .1)
        repeat(trim, W, u0, u1, .5, lambda t, X, s: X.box(t, -.09, .09, BELT + .3, BELT + 1.0, .08, .22))
    def merlons(W, u0, u1, z, d=.12, k=1.0):
        """Leaf-shaped merlons standing on a parapet: a foot, a swelling, and a point."""
        leaf = sym([(0, .72), (.23, .34), (.16, .1), (.2, 0)])
        repeat(trim, W, u0, u1, .55 * k, lambda t, X, s: X.relief(t, moved(leaf, 0, z, k), d + .26, d))
    def hung(W, u0, u1, pitch, top, rise, drop, foot, out):
        """A row of pointed arches hanging from `top`, `rise` to their springing: between each two a block, and under it a corbel `foot` wide
        that steps in, tier by tier, to a drop `drop` below the springing. The cornice's, and the same under each balcony."""
        tiers = ((.38, .96, .92), (.21, .76, .78), (.21, .55, .62), (.12, .38, .48))          # of the drop, of half the foot, of how far the block stands out
        def bay(t, X, s):
            sp = top - rise; z = sp; X.relief(t, rect(-s / 2, sp, s / 2, top).difference(union_all([keel(e * s / 2, sp - 9, top - .06 * rise, (s - foot) / 2, .94 * rise, HUNG) for e in (-1, 1)])), out, 0)
            for h, a, d in tiers: X.box(t, -a * foot / 2, a * foot / 2, z - h * drop, z, 0, d * out); z -= h * drop
            X.prism(t, [(-.012, 0), (.012, 0), (.012, .03), (-.012, .03)], sp - drop, z, .19 * foot / .012, about=(0, 0))
        return repeat(trim, W, u0, u1, pitch, bay)
    def cornice(W, u0, u1, arches=True):
        """The parapet's dress. A row of hanging arches; a moulding; a blind arcade of little keel arches in pairs, each pair between two shafts
        with a drop hanging where they meet; a cap; and the merlons. Returns where the corbels hang, for the wall's lattice to be set out by."""
        hang = hung(W, u0, u1, 1.33, FRIEZE - .3, 1.23, ARCH_DROP, .48, .28) if arches else None
        W.box(trim, u0, u1, FRIEZE - .3, FRIEZE, 0, .45); W.box(line, u0, u1, FRIEZE, CAP - .4, 0, .14); W.box(trim, u0, u1, CAP - .4, CAP, 0, .5)
        def pair(t, X, s):
            hw = s / 4 - .045; open_ = union_all([keel(e * s / 4, FRIEZE + .12, FRIEZE + .97, hw, .32, KEEL4) for e in (-1, 1)] + [Polygon([(-s / 4, FRIEZE + .12), (s / 4, FRIEZE + .12), (s / 4, FRIEZE + .62), (.045, FRIEZE + .62), (0, FRIEZE + .48), (-.045, FRIEZE + .62), (-s / 4, FRIEZE + .62)])])          # the drop between the two comes to a point
            X.relief(t, rect(-s / 2, FRIEZE, s / 2, CAP - .4).difference(open_).simplify(.002), .3, .14)
        repeat(trim, W, u0, u1, .5, pair)
        merlons(W, u0, u1, CAP); return hang
    def lights(W, c, z0, z1, hw=.333, gap=1.04, rise=.3, d=0.0):
        """Three lights about u = c, the middle one `rise` taller. Each is a stilted horseshoe that comes to a point: a window from the floor to a
        timber transom, and a pierced screen from there into its head, in a moulding that follows it. A slim shaft stands between each two,
        climbs past their heads and ends in a zinc spike."""
        A = [horseshoe(c + i * gap, z0, z1 + (0 if i else rise), hw, .18, 1.54) for i in (-1, 0, 1)]; holes = union_all(A); H = z1 - z0; a, b = z0 + .51 * H, z0 + .58 * H; cap = impost(z1, hw, .18, 1.54)
        W.relief(trim, union_all([q.buffer(.12, join_style='mitre') for q in A] + [rect(c - 1.5 * gap - .06, z0 - .14, c + 1.5 * gap + .06, z0)]).difference(holes).simplify(.002), d + .2, d - .1)
        for q in A: W.relief(gl, q.intersection(rect(c - 9, z0 - 1, c + 9, a)), d + .07, d - .1); W.relief(deep, q.intersection(rect(c - 9, a, c + 9, b)), d + .12, d - .1); W.relief(screen, q.intersection(rect(c - 9, b, c + 9, z1 + 9)), d + .07, d - .1)
        for x in (-1.5, -.5, .5, 1.5):
            u = c + x * gap; W.box(trim, u - .07, u + .07, z0, z1 + .75, d + .2, d + .3); W.box(trim, u - .11, u + .11, cap - .22, cap, d + .2, d + .34); W.relief(zinc, Polygon([(u - .05, z1 + .75), (u + .05, z1 + .75), (u, z1 + 1.75)]), d + .3, d + .22)
    def loggia(W, c, z0, z1, hw=.5, gap=1.34, jamb=.6):
        """Three pointed arches open to the dark in a square frame: slim shafts between them, each under a tall carved capital that the
        arches spring from, and an iron balustrade across their feet."""
        cap = impost(z1 - .1, hw, .06, 1.5); h = gap + jamb + .12
        holes = union_all([horseshoe(c + i * gap, cap - .75, z1 - .1, hw, .06, 1.5) for i in (-1, 0, 1)] + [rect(c + i * gap - jamb, z0 - .05, c + i * gap + jamb, cap - .75) for i in (-1, 0, 1)])
        W.box(deep, c - h, c + h, z0, z1, 0, .07); W.relief(trim, rect(c - h, z0, c + h, z1 + .4).difference(holes).simplify(.002), .22, 0)
        for e in (-1, 1): x = c + e * gap / 2; W.box(trim, x - .15, x + .15, z0, z0 + .3, .07, .3); W.box(trim, x - .2, x + .2, cap - .75, cap - .62, .22, .3); W.box(trim, x - .2, x + .2, cap - .1, cap, .22, .3)
        W.box(screen, c - h + .12, c + h - .12, z0 + .12, z0 + 1.1, .1, .17); W.box(trim, c - h + .12, c + h - .12, z0 + 1.1, z0 + 1.2, .08, .2)
    def balcony(W, c, z, half_, out=.75):
        """A balcony with its floor at z: a slab on a row of hanging arches, a pierced front between two ends, and a rail."""
        W.box(trim, c - half_, c + half_, z - .25, z, 0, out + .06); W.box(screen, c - half_ + .16, c + half_ - .16, z, z + .95, out - .16, out - .04); W.box(trim, c - half_, c + half_, z + .95, z + 1.1, out - .22, out + .06)
        for e in (-1, 1): W.box(trim, c + e * half_ - .16, c + e * half_ + .16, z, z + .95, 0, out + .04)
        hung(W, c - half_, c + half_, 1.1, z - .25, .5, 1.15, .34, out - .2)
    def griffin(W, u, z, d=.32, k=1.0):
        """A griffin sitting upright d out from the wall, chest forward: one body from haunches to head, a beak, two forelegs, and a wing
        from each shoulder, raised and swept back toward the wall on its own slant."""
        G = W.moved(u=u, w=z, d=d); ring = lambda h, a, d0, d1: [G.P(x * k, h * k, y * k) for x, y in ((-a, d0), (a, d0), (a, d1), (-a, d1))]
        loft(bronze, [ring(0, .22, -.28, .12), ring(.42, .2, -.24, .16), ring(.92, .15, -.12, .2), ring(1.06, .1, -.03, .19), ring(1.13, .1, -.03, .27), ring(1.3, .08, 0, .22)])
        G.moved(turn=90).relief(bronze, Polygon([(x * k, w * k) for x, w in ((.2, 1.24), (.34, 1.2), (.43, 1.1), (.4, 1.02), (.33, 1.1), (.2, 1.08))]), .04 * k, -.04 * k)          # its hooked beak, in profile
        for e in (-1, 1): G.box(bronze, (e * .05 - .025) * k, (e * .05 + .025) * k, 1.28 * k, 1.42 * k, .02 * k, .1 * k)                                                          # and its ears
        for e in (-1, 1):
            G.box(bronze, (e * .11 - .05) * k, (e * .11 + .05) * k, 0, .62 * k, .1 * k, .22 * k)
            G.moved(u=e * .13 * k, d=-.02 * k, turn=-50 * e).relief(bronze, Polygon([(e * x * k, w * k) for x, w in WING]), .035, -.035)
    def perch(W, u, z, k=1.0):
        """A griffin on a bowl that hangs from the wall: a drop, a stem, the bowl and its rim."""
        half(trim, W.moved(u=u), [(.03 * k, z - 1.15 * k), (.1 * k, z - 1.0 * k), (.07 * k, z - .88 * k), (.2 * k, z - .7 * k), (.4 * k, z - .36 * k), (.48 * k, z - .12 * k), (.52 * k, z - .1 * k), (.52 * k, z)]); griffin(W, u, z, .28 * k, k)
    def post(W, u, z0, z1, d=.32):
        """A griffin on a slim column of its own: a base, a shaft with a ring half way, and a bell under the slab it sits on."""
        b, a = ((W.P(u, 0, d) - F.O) @ F.B, (W.P(u, 0, d) - F.O) @ F.A); m = (z0 + z1) / 2
        turned(trim, b, a, [(.26, z0), (.26, z0 + .16), (.2, z0 + .3), (.22, z0 + .44), (.165, z0 + .56), (.165, m - .08), (.2, m), (.165, m + .08), (.16, z1 - .5), (.2, z1 - .42), (.17, z1 - .34), (.3, z1 - .1), (.34, z1 - .08), (.34, z1)])
        griffin(W, u, z1, d)
    def minaret(b, a):
        """What ends a pier above the parapet: a ring swelling out on corbels, an open lantern of eight horseshoes, an eave and a copper dome."""
        eight(trim, b, a, [(.86, TOP + .1), (.95, TOP + .3), (1.2, TOP + .55), (1.38, TOP + .72), (1.38, TOP + 1.5), (1.3, TOP + 1.56)]); eight(wall, b, a, [(.8, TOP + 1.56), (.8, TOP + 2.78)])
        eight(trim, b, a, [(.84, TOP + 2.72), (1.0, TOP + 2.84), (1.0, TOP + 2.94), (.9, TOP + 3.0)])
        for k in range(8): X = F.wall(b, a, k * 45); X.moved(d=.8).relief(deep, horseshoe(0, TOP + 1.66, TOP + 2.62, .19, .2, 1.3, 5), .08, -.1)
        turned(copper, b, a, [(.86, TOP + 3.0), (.98, TOP + 3.22), (1.0, TOP + 3.45), (.9, TOP + 3.7), (.62, TOP + 3.95), (.3, TOP + 4.12), (.12, TOP + 4.22), (.15, TOP + 4.38), (.07, TOP + 4.5), (.11, TOP + 4.7), (.03, TOP + 5.4)])

    # ---------------------------------------------------------------- the body, its parapet walls and the roofs
    tb, ta = TOWER; q = lambda k: (tb - k, tb + k, ta - k, ta + k)                                                           # the tower stands in the corner, and the walls stop against it
    F.extrude(wall, rect(U0, V0, U1, 5.6).difference(rect(tb - HALF, ta - HALF, tb + HALF, ta + HALF)), 10.0, 27.5); F.block(back, (U0, U1, 5.6, V1), 10.0, 27.5); Wl.box(back, -5.6, 24.4, 10.0, 27.5, 0, .09)
    F.block(wall, (U0, tb - HALF, V0, V0 + .7), 27.5, CAP); F.block(wall, (U1 - .7, U1, ta + HALF, 5.6), 27.5, CAP); F.block(wall, (U1 - .6, U1, 5.6, 19.0), 27.5, 29.7)
    for a0, a1, z in ((V0 + .7, -19.0, 34.0), (-19.0, -3.0, 32.4), (-3.0, 7.0, 30.1), (7.0, 19.3, 28.0)): F.block(back, (U0, U0 + .6, a0, a1), 27.5, z)        # Hosier Lane's wall steps down with the roof
    b0, b1, a0, a1 = U0 + .6, U1 - .6, V0 + .7, 17.5; mid = (b0 + b1) / 2                                                     # the auditorium's roof: its ridge falls toward the stage
    v = np.array([at(b, a, z) for a, eave, ridge in ((a0, 33.4, 38.2), (a1, 28.3, 32.8)) for b, z in ((b0, 27.4), (b1, 27.4), (b1, eave), (mid, ridge), (b0, eave))])
    f = [(i, (i + 1) % 5, 5 + (i + 1) % 5) for i in range(5)] + [(i, 5 + (i + 1) % 5, 5 + i) for i in range(5)] + [(0, 2, 1), (0, 3, 2), (0, 4, 3), (5, 6, 7), (5, 7, 8), (5, 8, 9)]; roof.add(v, wind_outward(v, np.array(f)))
    for part, z, m in (((-10.6, 12.0, 17.5, V1), 34.0, back), ((U0, -10.6, 19.3, V1), 36.4, back), ((12.0, U1, 19.0, V1), 38.7, wall)):      # the stage end and the blocks at its corners
        F.block(m, part, 27.5, z); F.block(roof, part, z, z + .08, -.5); F.block(trim, part, z - .4, z + .12, .12) if m is wall else None

    # ---------------------------------------------------------------- the clock tower
    corners = [(x, y) for x in (-1, 1) for y in (-1, 1)]; foot = SILL + .4; PANELS, BAND = 40.95, 41.5        # the screens' sill; the top of the carved panels, and of the chevrons over them
    F.block(wall, q(HALF), 10.0, SILL); F.block(wall, q(HALF - .25), SILL, SHAFT)
    def lion(W, z):
        """A lion's head roaring from the wall: the mane, the brow and a snout drawn out in one piece toward its nose, the mouth open wide and
        dark under the snout, and the jaw dropped below it."""
        ring = lambda d, a, h, c: [W.P(a * math.cos(t), z + c + h * math.sin(t), d) for t in (np.arange(8) + .5) * math.pi / 4]
        loft(bronze, [ring(0, .3, .56, .57), ring(.16, .33, .6, .58), ring(.26, .26, .5, .6), ring(.38, .17, .2, .72), ring(.5, .12, .13, .7)])
        W.box(deep, -.12, .12, z + .26, z + .52, .16, .4); loft(bronze, [ring(.12, .14, .1, .16), ring(.3, .13, .08, .19), ring(.44, .1, .05, .2)])
    # each face is sunk under a lobed head: a pointed lobe over the lantern's dome, and a shoulder each side that sweeps down in a double curve
    opening = sym([(0, 40.95), (.5, 40.78), (.92, 40.4), (1.08, 39.98), (1.0, 39.72), (1.3, 39.62), (1.62, 39.38), (1.8, 39.1), (2.0, 38.85), (2.3, 38.35), (2.56, 37.7), (2.9, 37.08), (3.12, 36.7), (3.3, 36.42), (3.3, SILL - 1)])
    rim = opening.buffer(.16, join_style='round', quad_segs=1).difference(opening)          # its moulding (a mitred one throws a spike at each cusp)
    for side in 'SENW':
        X = F.wall(tb, ta, side).moved(d=HALF - .25); lo = foot if side in 'SE' else 31.0; base = SILL if side in 'SE' else lo      # the other two faces show only above the roofs
        field = rect(-HALF, base, HALF, PANELS + .09).difference(opening); X.relief(carved, field, .25, -.05); X.relief(trim, rim.intersection(rect(-HALF, base, HALF, PANELS + .09)).simplify(.002), .33, .25)      # the lobe's point comes just short of the panels' top
        for e in (-1, 1):                                       # in each spandrel one star of eight sharp points, each point drawn out to the panel's edge
            c = np.array([e * 2.42, 39.95]); room = field.intersection(rect(min(0, e * 3.68), 37.3, max(0, e * 3.68), PANELS - .1)).difference(rim); star = []
            for k in range(8):
                d, n = (np.array([math.cos(t), math.sin(t)]) for t in (k * math.pi / 4, (k + .5) * math.pi / 4)); reach = LineString([c, c + d * 6]).intersection(room)
                reach = next(g for g in getattr(reach, 'geoms', [reach]) if g.geom_type == 'LineString' and g.distance(Point(c)) < 1e-6)
                star += [c + d * (max(math.dist(q, c) for q in reach.coords) - .03), c + n * .2]
            X.relief(trim, Polygon(star), .33, .2)
        # over the panels a band of chevrons between two fillets, under the brackets
        X.box(trim, -HALF, HALF, PANELS + .09, SHAFT, -.05, .25); X.box(trim, -3.75, 3.75, PANELS, PANELS + .09, .2, .34); X.box(trim, -3.75, 3.75, BAND - .09, BAND, .2, .33)
        repeat(trim, X.moved(d=.2), -3.72, 3.72, 1.06, lambda t, Y, s: Y.relief(t, Polygon([(-s / 2, PANELS + .09), (0, BAND - .09), (s / 2, PANELS + .09), (s / 2 - .13, PANELS + .09), (0, BAND - .27), (-s / 2 + .13, PANELS + .09)]), .13, 0))
        strips = [(-2.05, lo, 36.5), (2.05, lo, 36.5)] + ([(0, foot, 29.9)] if side in 'SE' else [])
        for u, z0, z1 in strips:                                # the pierced screens, a small bronze mask set in them every so often
            X.relief(screen, horseshoe(u, z0, z1, .5, .2, 1.15), .09, -.1)
            for n, z in enumerate(np.arange(z0 + 1.5, z1 - 1.3, 2.3)): X.box(bronze, u + (n % 2 - .5) * .3 - .1, u + (n % 2 - .5) * .3 + .1, z, z + .24, .09, .18)
        if side in 'SE':
            belt(X.moved(d=.25), -HALF, HALF); X.box(trim, -3.3, 3.3, SILL, foot, -.05, .16)
            for e in (-1, 1):                                   # between the screens a pier with a sunk panel and a moulded cap, and a lion's head on it
                Y = X.moved(u=e * 1.05); Y.box(trim, -.26, .26, foot, 25.62, -.05, .3); Y.relief(trim, rect(-.26, foot, .26, 25.62).difference(rect(-.13, foot + .5, .13, 25.3)), .38, .25)
                Y.box(trim, -.3, .3, 25.62, 25.76, -.05, .37); Y.box(trim, -.34, .34, 25.76, 25.9, -.05, .43); lion(Y, 25.9)
        # the lantern that hangs on each face: a drop, a fluted bowl, a pierced bay between shafts, a little balcony on a row of corbel arches, and its gathered dome
        half(trim, X, [(.05, 30.1), (.16, 30.3), (.1, 30.45), (.3, 30.8), (.7, 31.5), (1.05, 32.2), (1.2, 32.45), (1.24, 32.5), (1.24, 32.72), (1.1, 32.8), (1.1, 33.0)], 9, .08); X.prism(screen, half_round(1.0), 33.0, 36.2)
        for u, d in half_round(1.0)[1:4]: X.box(trim, u - .1, u + .1, 33.0, 36.2, d - .1, d + .1)
        half(trim, X, [(1.06, 36.2), (1.12, 36.28), (1.2, 36.34), (1.2, 36.8), (1.46, 36.82), (1.5, 36.9), (1.42, 36.98), (1.42, 37.6), (1.34, 37.7), (1.1, 37.75)])
        for t in (-67.5, -22.5, 22.5, 67.5):
            Y = X.moved(turn=t); merlons(Y.moved(d=1.42 * math.cos(math.pi / 8) - .3), -.5, .5, 37.6, k=.62)
            for e in (-1, 1): Y.moved(d=1.2 * math.cos(math.pi / 8)).relief(deep, horseshoe(e * .21, 36.38, 36.76, .11, .2, 1.0, 5), .07, -.05)
        half(copper, X, [(1.05, 37.75), (1.26, 38.0), (1.3, 38.3), (1.16, 38.62), (.8, 38.92), (.4, 39.1), (.14, 39.2), (.2, 39.42), (.09, 39.6), (.14, 39.9), (.03, 40.3)], 9, .09)
    for x, y in corners:
        c = (tb + x * (HALF - .1), ta + y * (HALF - .1)); lo = 35.0 if (x, y) == (-1, 1) else SILL          # the corner toward the roofs is hidden below them
        turned(trim, *c, [(.6, lo - .9), (.6, lo - .6), (.5, lo - .45), (.56, lo - .2), (.44, lo)]); twist(trim, F, *c, .42, lo, 39.4); turned(trim, *c, [(.44, 39.4), (.5, 39.5), (.44, 39.6), (.38, 39.66)])
        eight(trim, *c, [(.34, 39.66), (.34, 41.72), (.4, 41.8), (.46, 41.86)])                          # over each column an eight-sided shaft with a sunk lancet in each face
        for k in range(8): F.wall(*c, k * 45).moved(d=.34).relief(deep, keel(0, 39.85, 41.6, .085, .3, KEEL4), .07, -.05)
        F.block(trim, (c[0] - .52, c[0] + .52, c[1] - .52, c[1] + .52), 41.86, 42.4)                     # and a square cap, under the bracket that carries the corner
    # the parapet on its scrolled brackets, with a block on a stepped pendant and a pinnacle at each corner
    F.block(line, q(HALF - .1), SHAFT, BLOCK); F.block(trim, q(4.95), BLOCK, DECK); F.block(wall, q(5.02), BLOCK, BLOCK + .3); F.block(wall, q(5.04), DECK - .4, DECK)
    ring = Polygon(gon(0, (BLOCK + DECK) / 2 - .05, .62, 8)).difference(Polygon(gon(0, (BLOCK + DECK) / 2 - .05, .42, 8))); bracket = Polygon([(0, SHAFT), (.12, SHAFT), (.18, SHAFT + .3), (.3, SHAFT + .8), (.48, SHAFT + 1.25), (.74, SHAFT + 1.6), (.74, BLOCK), (0, BLOCK)])
    for side in 'SENW':
        X = F.wall(tb, ta, side)
        repeat(trim, X.moved(d=HALF - .1), -HALF + .4, HALF - .4, .86, lambda t, Y, s: Y.moved(turn=90).relief(t, bracket, .16, -.16))
        repeat(wall, X.moved(d=4.95), -4.1, 4.1, 1.4, lambda t, Y, s: Y.relief(t, ring, .1, -.05)); merlons(X.moved(d=4.95 - .42), -4.3, 4.3, DECK, k=1.15)
    for x, y in corners:
        c = (tb + x * 4.95, ta + y * 4.95); sq = lambda k: (c[0] - k, c[0] + k, c[1] - k, c[1] + k)
        turned(trim, *c, [(.05, 42.0), (.16, 42.2), (.1, 42.32), (.34, 42.6), (.62, 42.95), (.9, 43.3), (.99, 43.5)], 4); F.block(trim, sq(.7), 43.5, 46.0); F.block(wall, sq(.7), 43.5, 43.72, .07); F.block(wall, sq(.7), 45.72, 46.0, .08)
        turned(trim, *c, [(.4, 46.0), (.4, 46.14), (.3, 46.26), (.3, 48.5), (.36, 48.56), (.42, 48.66), (.42, 48.78), (.3, 48.82)]); F.plan(deep, gon(*c, .25, 8), 48.82, 49.5); F.plan(trim, gon(*c, .31, 8), 49.08, 49.2)
        turned(copper, *c, [(.3, 49.5), (.43, 49.56), (.43, 49.66), (.3, 49.78), (.2, 50.15), (.1, 50.6), (.05, 50.85), (.11, 50.98), (.05, 51.1), (.02, 51.5)], 6)
    # the four clocks in an eight-sided drum, a slim spire at each of its corners
    o = lambda r: octo(tb, ta, r); white, hand = p('#f1efe2', LIT), p('#20211f', DARK)
    F.plan(wall, o(3.45), DECK - .2, DRUM); eight(trim, tb, ta, [(3.47, DRUM - .34), (3.62, DRUM - .18), (3.62, DRUM - .06), (3.5, DRUM)])
    gable = sym([(0, 51.75), (.16, 51.5), (.42, 51.36), (.6, 51.42), (.86, 51.2), (1.2, 50.62), (1.42, 50.1), (1.56, 49.5), (1.56, DECK + .1)]).difference(Polygon(gon(0, 48.7, 1.2, 20)))
    for side in 'SENW': X = F.wall(tb, ta, side).moved(d=3.45); X.relief(trim, gable, .2, -.1); _clock(X, 0, 48.7, 1.0, trim, white, hand)
    for k in range(8):
        t = (k + .5) * math.pi / 4; c = (tb + 3.9 * math.cos(t), ta + 3.9 * math.sin(t)); turned(trim, *c, [(.3, DECK), (.3, DECK + .12), (.22, DECK + .22), (.22, DRUM + .1), (.3, DRUM + .2), (.3, DRUM + .3)], 6); turned(copper, *c, [(.32, DRUM + .3), (.24, DRUM + .5), (.15, DRUM + 1.05), (.07, DRUM + 1.55), (.11, DRUM + 1.66), (.03, DRUM + 2.1)], 6)
    # the dome: a lattice of ribs over copper a tone deeper, a jewel where they cross
    R = faceted(panel, F, tb, ta, [(3.2, SPRING), (3.36, 51.5), (3.3, 52.4), (2.95, 53.3), (2.3, 54.1), (1.45, 54.8), (.6, 55.45)]); axis = at(tb, ta, 0)
    for j, (A, B) in enumerate(zip(R[:5], R[1:6])):
        for i in range(16):
            for k in ((i, (i - 1) % 16) if j % 2 else (i, (i + 1) % 16)):
                a, b = (A[k], B[i]) if j % 2 == 0 else (A[i], B[(k + 1) % 16]); out = (a + b) / 2 - axis; out[2] = 0; out /= np.linalg.norm(out); rib.beam(a + out * .04, b + out * .04, out, .1, .13)
    for A in R[:6]:
        for c in A: out = c - axis; out[2] = 0; jewel(stud, c + out / np.linalg.norm(out) * .08, .15)
    eight(rib, tb, ta, [(3.24, SPRING - .04), (3.34, SPRING + .06), (3.24, SPRING + .16)])
    turned(copper, tb, ta, [(.75, 55.35), (.5, 55.7), (.34, CROWN), (.44, 56.12), (.44, 56.26), (.26, 56.4), (.36, 56.62), (.3, 56.8), (.14, 57.0), (.2, 57.45), (.2, 57.6), (.1, 57.78), (.07, 58.75)]); F.ball(p('#c9b06a'), tb, ta, 58.7, .17); F.plan(copper, gon(tb, ta, .06, 4), 59.0, TIP, taper=.2, about=(tb, ta))
    # the sign down the corner: a letter a box, read from both streets
    cb, ca = tb + HALF, ta - HALF; box_, neon = p('#1d2238', DARK), p('#f6f2e4', LIT)
    glyph = dict(F=[[(0, 0), (0, 1), (.8, 1)], [(0, .52), (.6, .52)]], O=[[(.15, 0), (.65, 0), (.8, .15), (.8, .85), (.65, 1), (.15, 1), (0, .85), (0, .15), (.15, 0)]],
                 R=[[(0, 0), (0, 1)], [(0, 1), (.6, 1), (.8, .85), (.8, .62), (.6, .48), (0, .48)], [(.45, .48), (.8, 0)]], U=[[(0, 1), (0, .15), (.15, 0), (.65, 0), (.8, .15), (.8, 1)]], M=[[(0, 0), (0, 1), (.4, .45), (.8, 1), (.8, 0)]])
    for i, ch in enumerate('FORUM'):
        z = 28.6 - i * 2.1; D = F.wall(cb, ca, 225); D.box(box_, .45, 1.95, z, z + 1.6, -.25, .25); D.box(box_, 0, .45, z + .7, z + .86, -.07, .07)
        for X, x in ((D, .78), (F.wall(cb, ca, 45), -1.62)):
            for st in glyph[ch]: X.relief(neon, LineString([(x + 1.05 * a, z + .28 + 1.05 * b) for a, b in st]).buffer(.085, cap_style='square', join_style='mitre').simplify(.001), .33, .25)

    # ---------------------------------------------------------------- the tall minaret at the west end of Flinders Street
    mb, ma = WEST                                                                                        # an eight-sided shaft half in the corner, on a corbel over the footpath, narrowing as it climbs
    eight(trim, mb, ma, [(.3, 15.5), (.5, 15.75), (.42, 15.95), (.9, 16.4), (1.4, 16.85), (1.68, BELT), (1.74, BELT + .1), (1.74, BELT + 1.2), (1.64, BELT + 1.3)]); eight(wall, mb, ma, [(1.6, BELT + 1.3), (1.45, 33.7)])
    eight(trim, mb, ma, [(1.45, 33.7), (1.52, 33.85), (1.48, 34.0), (1.7, 34.35), (1.95, 34.7), (2.05, 34.9), (2.05, 35.95), (1.95, 36.0)])
    for k in range(8): X = F.wall(mb, ma, k * 45); X.moved(d=1.47).relief(deep, cusped(0, 31.5, 33.3, .36), .1, -.1); merlons(X.moved(d=2.05 - .34), -.8, .8, 35.95, k=.85)
    for r, z0, z1, hw in ((1.42, 36.0, 38.4, .33), (1.1, 39.75, 42.3, .27)):                               # two open stages of cusped arches, each under a ring that swells out
        eight(wall, mb, ma, [(r, z0), (r, z1)]); eight(trim, mb, ma, [(r, z1), (r * 1.1, z1 + .1), (r * 1.1, z1 + .5), (r * 1.3, z1 + .56), (r * 1.34, z1 + .64), (r * 1.3, z1 + .72), (r * 1.3, z1 + 1.26), (r * 1.2, z1 + 1.35)])
        for k in range(8):
            X = F.wall(mb, ma, k * 45); X.moved(d=r).relief(deep, cusped(0, z0 + .45, z1 - .3, hw), .08, -.1)
            for e in (-1, 1): X.moved(d=r * 1.1).relief(deep, horseshoe(e * .21 * r, z1 + .14, z1 + .46, .11 * r, .2, 1.0, 5), .07, -.05)          # the ring stands on a row of corbel arches
    turned(panel, mb, ma, [(1.08, 43.65), (1.3, 43.95), (1.42, 44.3), (1.4, 44.75), (1.22, 45.25), (.9, 45.75), (.52, 46.2), (.26, 46.55), (.16, 46.9)])
    turned(copper, mb, ma, [(.16, 46.9), (.28, 47.05), (.28, 47.2), (.12, 47.35), (.2, 47.6), (.09, 47.8), (.14, 48.1), (.03, 49.0)], 6)
    for k in range(8): t = (k + .5) * math.pi / 4; jewel(stud, at(mb + 1.47 * math.cos(t), ma + 1.47 * math.sin(t), 44.45), .14)

    # ---------------------------------------------------------------- Flinders Street: a bay each side of the entrance bay
    w0, w1, e0, e1 = mb + 1.75, PIERS[0] - 1.0, PIERS[1] + 1.0, tb - HALF; c0 = (PIERS[0] + PIERS[1]) / 2
    belt(S, w0, w1); belt(S, e0, tb - HALF)
    for u0, u1 in ((w0, w1), (e0, e1)):
        c = (u0 + u1) / 2; hang = cornice(S, u0, u1); du = (hang[1] - hang[0]) / 2          # the lattice: two diamonds to an arch, its fillets meeting at a point in each
        for g in diaper(u0 + .1, u1 - .1, SILL + .2, (hang[0] + du, PEAK), du, clear=rect(c - 2.3, SILL, c + 2.3, 25.0)): S.relief(line, g, .09, 0)
        lights(S, c, 21.0, 24.5); balcony(S, c, 21.0, 2.05); post(S, c - 3.05, BELT + 1.3, 22.7); post(S, c + 3.05, BELT + 1.3, 22.7)
    for b in PIERS:                                                                                           # the two eight-sided piers, half in the wall: from a corbel over the awning up through the belt to a minaret
        c = (b, V0 + .35); eight(trim, *c, [(.4, 15.15), (.62, 15.3), (.56, 15.45), (1.0, 15.9)]); eight(wall, *c, [(1.0, 15.9), (1.0, BELT)])
        eight(trim, *c, [(1.0, BELT), (1.07, BELT + .08), (1.07, BELT + .3), (1.02, BELT + .34), (1.02, BELT + 1.0), (1.08, BELT + 1.06), (1.08, BELT + 1.3), (1.0, BELT + 1.34)])          # the belt carried round it
        eight(wall, *c, [(1.0, BELT + 1.34), (1.0, 21.6)]); eight(trim, *c, [(1.0, 21.6), (1.1, 21.75), (1.1, 22.0), (1.04, 22.1), (1.04, 22.55), (1.1, 22.62), (1.0, 22.7)])
        eight(wall, *c, [(1.0, 22.7), (1.0, 25.6)]); eight(trim, *c, [(1.0, 25.6), (1.1, 25.72), (1.1, 25.86), (.95, 26.05), (.85, 26.4)]); eight(wall, *c, [(.85, 26.4), (.85, TOP + .1)])
        for k in (135, 180, 225):                                                                             # on each face that shows: a blind arch at the foot, the lattice, a lancet at the windows' level, the lattice again
            X = F.wall(*c, k); X.moved(d=1.0).relief(line, horseshoe(0, 15.95, 16.95, .26, .1, 1.3, 5), .07, -.05); X.moved(d=1.02).box(line, -.3, .3, BELT + .4, BELT + .94, 0, .07)
            X.moved(d=1.0).relief(deep, horseshoe(0, 22.9, 25.35, .17, .18, 1.54, 5), .08, -.1)
            for g in diaper(-.37, .37, BELT + 1.5, (0, 21.45), .66, 1.4): X.moved(d=1.0).relief(line, g, .07, 0)
            for g in diaper(-.31, .31, 26.6, (0, 34.3), .56, 1.4): X.moved(d=.85).relief(line, g, .07, 0)
        minaret(*c)
    # between them: a loggia of three arches over a row of hanging ones, a carved band, three tall lights, and griffins on bowls in the niche above
    loggia(S, c0, BELT, 20.95); S.box(trim, w1 + 1.0, e0 - 1.0, BELT - .55, BELT, 0, .3); hung(S, w1 + 1.0, e0 - 1.0, 1.34, BELT - .55, .8, .55, .3, .3)
    S.box(carved, w1 + 1.0, e0 - 1.0, 21.4, 22.2, 0, .16); lights(S, c0, 22.3, 25.2, .38, 1.2, .35); S.relief(line, keel(c0, 26.6, 32.7, 1.6, 2.6), .08, 0)
    perch(S, c0 - 1.0, 28.6, .8); perch(S, c0 + 1.0, 28.6, .8); perch(S, c0, 30.3, .8)
    cornice(S, w1 + 1.0, e0 - 1.0, False); S.relief(trim, sym([(0, TOP + 1.25), (.2, TOP + 1.05), (.34, TOP + .7), (.7, TOP + .5), (.95, TOP + .12), (1.1, TOP)]), .42, .12); F.ball(trim, c0, V0 - .27, TOP + 1.2, .2)

    # ---------------------------------------------------------------- Russell Street: three bays between barley-sugar columns, the turret, and the plain stage end
    n0 = ta + HALF; cols = (-13.2, -2.0); cm = sum(cols) / 2; belt(E, n0, TURRET - 1.0); hang = cornice(E, n0, TURRET - 1.0); du = (hang[1] - hang[0]) / 2
    for a in cols:
        c = (U1 + .3, a); turned(trim, *c, [(.5, BELT + 1.3), (.5, BELT + 1.6), (.4, BELT + 1.75), (.46, BELT + 2.0), (.36, SILL)]); twist(trim, F, *c, .34, SILL, 29.0); turned(trim, *c, [(.36, 29.0), (.42, 29.12), (.38, 29.22), (.54, ARCH)])
        c = (U1 - .12, a); turned(trim, *c, [(.3, TOP - .1), (.3, TOP + .04), (.2, TOP + .14), (.2, 36.0), (.28, 36.1), (.28, 36.2)], 6); turned(copper, *c, [(.3, 36.2), (.22, 36.4), (.12, 36.85), (.05, 37.1), (.09, 37.2), (.02, 37.5)], 6)        # a pinnacle on the parapet over each
    for u0, u1, clear in ((n0, cols[0] - .4, None), (cols[0] + .4, cols[1] - .4, rect(cm - 2.6, SILL, cm + 2.6, 27.9)), (cols[1] + .4, TURRET - 1.0, None)):
        for g in diaper(u0 + .1, u1 - .1, SILL + .2, (hang[0] + du, PEAK), du, clear=clear): E.relief(line, g, .09, 0)
    loggia(E, cm, 19.2, 22.3); E.box(carved, cm - 2.06, cm + 2.06, 22.75, 23.5, 0, .16); lights(E, cm, 23.6, 26.7, .38, 1.2, .3); perch(E, cm - 4.2, 26.3); perch(E, cm + 4.2, 26.3); post(E, -16.2, BELT + 1.3, 25.9); post(E, .7, BELT + 1.3, 25.9)
    c = (U1 - .35, TURRET); eight(trim, *c, [(.3, 16.5), (.5, 16.75), (.42, 16.95), (.8, 17.6), (.92, BELT + 1.3)]); eight(wall, *c, [(.85, BELT + 1.3), (.85, TOP + .1)]); minaret(*c)        # the turret: an eight-sided pier on a corbel
    E.box(trim, TURRET + 1.0, 15.5, 29.2, 29.7, 0, .22); lights(E, 12.1, 22.4, 25.6); balcony(E, 12.1, 22.4, 2.1); E.box(grey, 7.0, 8.6, 24.2, 26.8, 0, .09)
    E.relief(wall, Polygon([(15.5, 29.6), (19.0, 29.6), (19.0, 33.6), (18.5, 32.3), (17.6, 31.2), (16.6, 30.5)]), 0, -.6)       # the wall sweeps up to the block at the stage end
    for a in (19.4, 22.0, 24.6, 27.6): E.box(trim, a - .28, a + .28, 20.4, 38.2, 0, .22); turned(trim, U1 - .2, a, [(.34, 38.7), (.34, 38.82), (.2, 38.95), (.28, 39.2), (.2, 39.45), (.05, 39.75)], 6)
    E.relief(trim, moved(sym([(0, 2.0), (.3, 1.6), (.55, 1.05), (.9, .95), (1.1, .6), (1.4, .5), (1.5, 0)]), 23.3, 38.7), 0, -.4)       # its gable, in two scrolls
    for a in (20.7, 23.3, 26.1):
        for z in (22.6, 26.6, 30.6): E.relief(gl, horseshoe(a, z, z + 2.3, .3, .18, 1.4, 5), .08, 0)

    # ---------------------------------------------------------------- the ground storey under its awnings
    tile, shop, fascia, bulbs = p('#c2a25a'), p('#2a2f33', GLASS), p('#7d6f5e', DARK), p('#ffcf7a', LIT)
    S.box(tile, U0, U1, 10.0, AWNING - .6, 0, .08); S.box(fascia, U0 - .3, U1 + 3.2, AWNING - .65, AWNING, 0, 3.2); S.box(bulbs, U0 - .3, U1 + 3.2, AWNING - .62, AWNING - .5, 3.2, 3.3)
    repeat(shop, S, U0 + .6, U1 - .6, 4.4, lambda t, X, s: X.box(t, -s / 2 + .5, s / 2 - .5, 11.4, 13.9, .08, .16))
    steps = ((V0, -20.0, 15.55), (-20.0, -13.0, 16.3), (-13.0, -4.0, 17.2), (-4.0, 4.0, 17.6), (4.0, 11.5, 18.3), (11.5, 18.5, 19.0), (18.5, V1, 19.8))            # Russell Street's awnings step up the hill
    for a0, a1, z in steps: E.box(tile, a0, a1, 10.0, z - .6, 0, .08); E.box(fascia, a0, a1, z - .65, z, 0, 3.2); E.box(bulbs, a0, a1, z - .62, z - .5, 3.2, 3.3)
    repeat(shop, E, V0 + .6, V1 - .6, 4.4, lambda t, X, s: X.box(t, -s / 2 + .5, s / 2 - .5, 12.5, 14.8, .08, .16), rise=4.4 * 3.7 / 55.75)
    return p.models('Forum Melbourne')
