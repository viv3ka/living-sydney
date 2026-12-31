"""Customs House, 31 Alfred Street, Circular Quay (Mortimer Lewis 1844-45; rebuilt and enlarged by James Barnet 1883-89;
two storeys and the second verandah added by W. L. Vernon 1896-1903; a further storey and the attic by George Oakeshott
1915-17; restaurant pavilion and glazed atrium roof 1996-99): the building between Alfred, Loftus and Young Streets and
Customs House Lane, hand-built as painted pieces (cities/painted.py) in the shared sandstone palette (cities/heritage.py).

What it is, from the outside. A six-storey sandstone block, nearly square (44.7 m along Alfred Street, 39 to 42 m deep),
facing the harbour across Customs House Square. Its front: two corner pavilions, a storey taller than the rest, banded
(rusticated) from the plinth to their main cornice, each one window wide, with an attic storey over the cornice carrying a
carved cartouche either side of its window, and a parapet of roundel panels with a pedestal at each corner. Between them,
set back 3 m, the centre of seven bays: on the ground floor and the first floor Vernon's two-storey verandah of paired
polished granite columns (Tuscan below, Ionic above) carrying balustraded balconies, with in its middle a pedimented
portico round the round-arched entrance and, standing on the pediment, the royal arms; over the verandah the second floor
behind its balcony, a frieze of carved panels, the third floor with the clock in the middle bay (carved dolphins and
tridents round it), the main cornice, the attic of 1917 and a balustrade. Behind that balustrade the roof terrace and the
glass restaurant pavilion (Cafe Sydney) under a thin dark overhanging roof plate. The side fronts to Loftus Street (west)
and Young Street (east) carry the pavilions' bands and cornice on round the corner: a pavilion bay with the same parapet,
then ten bays of plain windows under the cornice, an attic storey and a balustrade. Within: the wings' hipped roofs of
Marseilles tiles, and between them the flat roofs over the courtyard infill of 1917 round the glazed atrium roof.

Sources
  OpenStreetMap (fetched 2026-12-22 through the main API, Overpass being down): way 351374509 "Customs House", 6 levels and
    a roof level; its outline gives the plan (PLAN below) and the 3 m recess of the centre between the pavilions.
  NSW Spatial Services orthophoto (NSW_Imagery, about 7.5 cm a pixel), resampled onto the building's own axes on a 1 m grid:
    the pavilions' inner edges (u = 9.0 and 35.7; OSM has 8.9 and 36.1), the pavilions' depth (their parapet pedestals 6.5
    to 7 m back from the front), the tiled wing roofs (u 0 to 8.5 and 36 to 44), the roof terrace, the restaurant's roof
    plate (u 7 to 38, v 7 to 20.5), the atrium's glazing (u 16 to 31, v 21 to 37) and the plant rooms. The photograph leans:
    roofs stand about 1.5 m north of their walls (the parapets overhang OSM's front by that), more for the restaurant's
    plate; positions read off the roofs are corrected for it, to about a metre.
  NSW 5 m elevation model (bare earth, m AHD), sampled on an 11 m grid: Customs House Square 3.0 to 3.2 along the front;
    Loftus Street rising from 2.6 at the north-west corner to 4.1 at the lane, Young Street from 2.9 to 4.8 (GROUND_W,
    GROUND_E).
  Australian Heritage Database, Commonwealth Heritage List 105436 (Sydney Customs House (former)): six storeys, mainly
    sandstone; the two-storey verandah of polished Moruya granite columns; the clock of 1899 with dolphins and tridents;
    1885 three-storey building with two rear wings round an open court; 1899 two storeys and a second verandah floor added
    to the front (Vernon); 1917 a further storey to the front wing, two to the side wings, the attic storey and a six-storey
    infill of the court. Wikipedia ("Customs House, Sydney") and the City of Sydney's history page agree on the stages.
  Photographs on Wikimedia Commons, matched by eye: "Customs House, Sydney, 2023 02" (the front square on, from far off),
    "Customs House, Sydney 01"/"02" (the front close to, and the portico), "AUS Sydney, Central Business District, Customs
    House Square 002/003", "Customs House in Circular Quay", "Sydney Buildings 40" and "Customs House - Sydney, NSW" (the
    front), "Customs House seen from Circular Quay railway station, Sydney, 2023, 01/02" (the front from above, and the
    Loftus Street side from the north-west: the only good view of a side), "Customs House, Sydney, 2023 01" (the front from
    above, the restaurant behind its terrace) and "AUS Sydney, CBD, Loftus Street 002" and "... Cahill Expressway 002" (the
    attic and the restaurant from the expressway). The tiles' colour is a guess from the orthophoto (dark, warm).

What is measured and what is read off photographs
  From OSM and the orthophoto, to about half a metre: the plan, the recess, the pavilions' widths and depths, the roofs.
  No published heights were found. All heights are ratios measured in "Customs House, Sydney, 2023 02" (taken square on from
    about 70 m, so nearly an elevation), scaled by the front's 44.7 m between its outer corners (36.5 px a metre), and checked
    in "Customs House in Circular Quay" (26.6 px a metre): they agree to within 0.3 m. Above the verandah floor (3.8 m AHD):
    the pavilions' parapet 24.1 m (their corner pedestals 24.7), their main cornice 17.8 to 18.6, their upper cornice 22.0;
    the centre's main cornice 16.6 to 17.1, its attic to 20.6 and balustrade 21.5; the ground verandah's entablature 4.5,
    the first floor's balustrade 4.8 to 5.8 and its entablature 10.3, the second floor's balustrade to 11.1; the clock's
    centre 13.9 and its dial 2.1 m across. The restaurant's roof plate stands about 1.8 m over the pavilions' parapets
    (allowing for its set-back), 25.1 to 25.9, good to about half a metre. Window sizes and the columns (0.55 m, in pairs
    0.66 m apart) are read off the same photograph, to about 0.1 m. The bays: seven in the centre, 3.7 m apart (3.45 m as
    measured on the recessed wall, which stands 3 m further from the camera than the verandah's columns; the pairs of
    columns, on the front line, fall midway between the bays once that is allowed for).
  The Loftus Street side is counted from the one north-west view: the pavilion bay, then ten windows (nine seen, one
    behind a tree); the Young Street side is taken to mirror it (no photograph of it was found). The back, to Customs
    House Lane, was not found photographed at all: it is modelled plainly, with the sides' storeys and windows and a plain
    parapet, as a guess.
Simplified: the carving (the arms, the clock's dolphins, the cartouches and frieze panels are low reliefs of their outline),
the column capitals (blocks), the balusters (square), the window joinery (a meeting rail), the steel and glass of the
restaurant (its walls, a few posts and its roof plate), the plant on the roofs, the umbrellas and awnings.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from geo import fwd
from cities.sydney_landmarks import wind_outward, UP
from cities.painted import Paint, Wall, LIT, DARK, GLASS
from cities.heritage import STONE, LEAD, IRON, WINDOW, DOOR

# ---- the frame. u along the front (+ east, along Alfred Street), v back from it (+ south); ORIGIN is the north-west corner
# of the OSM outline and FRONT the bearing of +u, from the outline's front edge (273.2 degrees west to east, reversed).
ORIGIN, FRONT = (151.2106356, -33.8620037), 93.2
FLOOR = 3.8                    # m AHD: the verandah's floor, four steps up from the square (3.05 to 3.2 in front)
BASE = 0.0                     # every wall runs down to here: 2.6 below the lowest ground at the building (2.6, north-west)
SQUARE = 3.05                  # the square at the foot of the steps
# the ground along each side, (v, m AHD), from the elevation model
GROUND_W = [(0, 2.6), (10, 2.85), (20, 3.0), (30, 3.35), (42, 4.1)]
GROUND_E = [(0, 2.9), (10, 3.0), (20, 3.2), (30, 3.7), (42, 4.8)]
GROUND_S = [(-2, 4.1), (44, 4.9)]                                   # along the lane, by u

# ---- the plan (u, v), from OSM way 351374509, the recess's ends from the orthophoto
NW, NE = (0.0, 0.0), (44.68, 0.0)
W_MID, SW, SE = (-0.58, 15.49), (-1.46, 39.32), (42.95, 42.09)
PAV_W, PAV_E, RECESS, PAV_D = 9.0, 35.7, 3.0, 7.0      # the pavilions' inner edges, the centre's set-back, the pavilions' depth
UC = (PAV_W + PAV_E) / 2                               # the centre line of the front (the clock, the door)
BAY = 3.7                                              # the centre's bays, seven of them

# ---- heights above FLOOR (photographs, see above)
PAV_CORNICE, PAV_UPPER, PAV_TOP = 18.2, 22.0, 24.1     # pavilions: main cornice's top, upper cornice's top, parapet
C_CORNICE, ATTIC, BAL_TOP = 17.1, 20.6, 21.5           # centre: main cornice's top, attic's top, its balustrade's top
SIDE_CORNICE = 18.2                                    # the sides carry the pavilions' cornice round
V1, V1_BAL, V2, V2_BAL = 4.5, 4.8, 10.3, 11.1          # the verandah: entablatures and balcony floors
CLOCK = 13.9, 1.05                                     # the clock's centre above FLOOR, the dial's radius
# window rows (sill, head) above FLOOR, read off the pavilions and the Loftus Street side
ROWS = dict(g=(1.0, 3.4), f=(5.9, 8.5), s=(10.4, 12.5), t=(14.3, 16.4), a=(18.9, 20.2))
R_C = dict(s=(10.6, 12.2), t=(13.7, 15.6), a=(17.6, 19.1))   # the centre's rows (2nd floor behind the balcony, 3rd, attic)
REST = (11.0, 34.0, 9.0, 19.0), 25.0                   # the restaurant's glass walls (u0, u1, v0, v1), their top
PLATE = (6.6, 38.4, 7.2, 20.6), 25.1, 25.9             # its roof plate, under side and top
ATRIUM = (16.0, 31.0, 20.8, 36.6), 22.7                # the atrium's glazed roof, its ridge
PLANT = [((3.6, 8.4, 23.5, 35.0), 22.6), ((31.4, 36.4, 31.0, 38.6), 23.2), ((9.5, 15.0, 36.8, 40.0), 22.2)]

CH_STONE = '#dccbaa'       # Customs House's walls: cleaned Pyrmont stone, paler and greyer than heritage.STONE_LIGHT (medians
                           # #deceb5 and #dfcdb0 on the pavilion and centre in "2023 02", overcast; #e7d6b6 sunlit, from the NE)
PALE = '#e6d9bf'           # its carved and projecting stone: cornices, surrounds, balustrades, catching the light
GRANITE = '#b4b5ae'        # the polished Moruya granite columns
PLINTH = '#8f908b'         # the grey granite plinth and steps
TILE = '#7a4b3c'           # Marseilles tiles, weathered dark (the orthophoto shows them a dark warm brown, darker than lead)
PLATE_C = '#3b4547'        # the restaurant's dark roof plate and posts (measured on "2023 02")
CLOCK_FACE, CLOCK_RING = '#f3efe4', '#a8392c'


def _frame():
    x, n = fwd(*ORIGIN); t = math.radians(FRONT)
    U = np.array([math.sin(t), math.cos(t), 0.]); V = np.array([-U[1], U[0], 0.]) * -1   # V: +u turned clockwise, south
    return np.array([float(x), float(n), 0.]), U, V


def at(u, v, z=0.0):
    O, U, V = _frame(); return O + U * u + V * v + UP * z


def edge(p, q, z=FLOOR):
    """The Wall along frame points p to q at height z: u along p to q, facing to the left of someone walking from p to q
    seen from above with north up (so walk the outline anticlockwise: the front east to west, Loftus Street north to south,
    the lane west to east, Young Street south to north). Returns (wall at the middle, half its length)."""
    a, b = at(*p, z), at(*q, z); w = Wall.__new__(Wall); w.O = (a + b) / 2
    L = float(np.linalg.norm(b - a)); w.U = (b - a) / L; w.N = np.array([w.U[1], -w.U[0], 0.]); return w, L / 2


PLAN_W = None
def plan(m, pts, z0, z1, taper=1.0, about=None):
    """A solid on a ring of frame points (u, v), from z0 to z1 above FLOOR."""
    global PLAN_W
    if PLAN_W is None: PLAN_W, _ = edge((1, 0), (0, 0))                  # faces -v: its u is -u, its d is -v (about u = 0.5)
    PLAN_W.prism(m, [(.5 - u, -v) for u, v in pts], z0, z1, taper, None if about is None else (.5 - about[0], -about[1]))


def ring(u0, u1, v0, v1, g=0.0): return [(u0 - g, v0 - g), (u1 + g, v0 - g), (u1 + g, v1 + g), (u0 - g, v1 + g)]
def lerp(tab, x): xs, ys = zip(*tab); return float(np.interp(x, xs, ys))
def west_u(v): return float(np.interp(v, [0, 15.49, 39.32], [0, -.58, -1.46]))
def east_u(v): return 44.68 + (42.95 - 44.68) * v / 42.09


def hip(m, quad, z0, rise):
    """A hipped roof on a quad of frame points whose first and third edges are its ends, from z0 above FLOOR, rising `rise`."""
    c = [np.array(q, 'f8') for q in quad]; m0, m1 = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
    d = (m1 - m0) / np.linalg.norm(m1 - m0); hw = min(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[3] - c[2])) / 2
    r0, r1 = m0 + d * hw, m1 - d * hw
    v = np.array([at(*p, FLOOR + z0) for p in c] + [at(*r0, FLOOR + z0 + rise), at(*r1, FLOOR + z0 + rise)])
    f = np.array([[0, 1, 4], [1, 2, 5], [1, 5, 4], [2, 3, 5], [3, 0, 4], [3, 4, 5], [0, 2, 1], [0, 3, 2]])
    m.add(v, wind_outward(v, f))


def oval(u, w, a, b, n=16): return Polygon([(u + a * math.cos(t), w + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


def arched(u, w0, w1, hw, n=8):
    """An opening from w0 to w1, half width hw, with a semicircular head."""
    t = np.linspace(0, math.pi, n); s = w1 - hw
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + hw * math.cos(a), s + hw * math.sin(a)) for a in t])


class House:
    def __init__(s):
        s.p = Paint()
        s.wall, s.pale, s.stone = s.p(CH_STONE), s.p(PALE), s.p(STONE)
        s.granite, s.plinth = s.p(GRANITE), s.p(PLINTH)
        s.glass, s.void, s.door = s.p(WINDOW, GLASS), s.p(DOOR, DARK), s.p(DOOR)
        s.lead, s.tile, s.iron, s.plate = s.p(LEAD), s.p(TILE), s.p(IRON), s.p(PLATE_C)

    # ------------------------------------------------------------------ openings and their dressings
    def window(s, W, u, w0, w1, hw, arch=False, frame=.17, hood=None, sill=True, d=0.0, rail=True, m=None):
        """A window on W's face at depth d: a moulded surround standing 0.3 proud, the glass in it 0.12 proud of the wall
        (so a reveal of 0.18), a meeting rail, a sill, and a hood: 'cornice' or 'pediment'."""
        m = m or s.pale
        hole = arched(u, w0, w1, hw) if arch else rect(u - hw, w0, u + hw, w1)
        out = arched(u, w0, w1 + frame, hw + frame) if arch else rect(u - hw - frame, w0, u + hw + frame, w1 + frame)
        W.relief(m, out.difference(hole), d + .3, d - .1)
        W.relief(s.glass, hole, d + .12, d - .1)
        if rail: W.box(m, u - hw, u + hw, (w0 + w1 - (hw if arch else 0)) / 2 - .08, (w0 + w1 - (hw if arch else 0)) / 2 + .08, d - .05, d + .22)
        if sill: W.box(m, u - hw - frame - .12, u + hw + frame + .12, w0 - .22, w0, d - .1, d + .32)
        if hood == 'cornice':
            W.box(m, u - hw - frame - .2, u + hw + frame + .2, w1 + frame, w1 + frame + .28, d - .1, d + .42)
        elif hood == 'pediment':
            b = w1 + frame; e = hw + frame + .25
            W.box(m, u - e, u + e, b, b + .22, d - .1, d + .42)
            W.relief(m, Polygon([(u - e, b + .22), (u + e, b + .22), (u, b + .22 + e * .38)]), d + .36, d - .1)
        return out

    def balustrade(s, W, u0, u1, w0, h=1.0, d=0.0, t=.5, posts=3.4, m=None):
        """A balustrade from u0 to u1 on W at depth d (its front), from w0, h tall, t deep: plinth, square balusters, rail,
        and a pedestal about every `posts` metres."""
        m = m or s.pale; L = u1 - u0
        W.box(m, u0, u1, w0, w0 + .22, d - t, d); W.box(m, u0 - .05, u1 + .05, w0 + h - .2, w0 + h, d - t - .03, d + .05)
        k = max(1, int(round(L / posts))); step = L / k
        for i in range(k + 1):
            c = u0 + i * step; W.box(m, max(u0, c - .3), min(u1, c + .3), w0, w0 + h - .2, d - t, d)
            if i == k: break
            a, b = c + .3, c + step - .3; n = max(1, int((b - a) / .4))
            for j in range(n):
                x = a + (b - a) * (j + .5) / n; W.box(m, x - .09, x + .09, w0 + .22, w0 + h - .2, d - t + .12, d - .12)

    def bands(s, W, u0, u1, w0, w1, holes, d=0.0, step=.75, gap=.18, m=None):
        """Banded rustication: horizontal blocks 0.1 proud between channels `gap` wide, every `step`, cut round `holes`."""
        m = m or s.wall; strips = []
        w = w0
        while w + step - gap <= w1 + 1e-6:
            strips.append(rect(u0, w, u1, w + step - gap)); w += step
        if not strips: return
        from shapely.ops import unary_union
        shape = unary_union(strips)
        if holes: shape = shape.difference(unary_union([h.buffer(.12, join_style=2) for h in holes]))
        W.relief(m, shape, d + .1, d - .05)

    def column(s, W, u, d, w0, w1, r=.275, ionic=False, m=None):
        """A column on W centred u along it and d out of it, from w0 to w1: base, a twelve-sided shaft tapering, capital."""
        m = m or s.granite
        sq = lambda h: [(u - h, d - h), (u + h, d - h), (u + h, d + h), (u - h, d + h)]
        W.prism(s.pale, sq(r + .1), w0, w0 + .3)
        W.prism(m, [(u + r * math.cos(a), d + r * math.sin(a)) for a in np.radians(np.arange(0, 360, 30) + 15)], w0 + .3, w1 - .35, .88, (u, d))
        if ionic:
            W.box(s.pale, u - r - .18, u + r + .18, w1 - .35, w1 - .05, d - r * .9, d + r * .9)
            W.prism(s.pale, sq(r + .12), w1 - .05, w1 + .1)
        else:
            W.prism(s.pale, sq(r * .85), w1 - .35, w1 - .2); W.prism(s.pale, sq(r + .1), w1 - .2, w1)

    def cartouche(s, W, u, w, hw, hh, d=0.0, m=None):
        """A carved panel: a framed field with an oval shield on it."""
        m = m or s.pale; out = rect(u - hw, w - hh, u + hw, w + hh)
        W.relief(m, out.difference(out.buffer(-.14, join_style=2)), d + .16, d - .05)
        W.relief(m, oval(u, w, hw * .42, hh * .7), d + .3, d - .05)

    # ------------------------------------------------------------------ a plain run of front: storeys of windows
    def storeys(s, W, half, us, rows, ground, rust=True, hoods=None, skip=()):
        """Windows at the u's in `us` on each row (sill, head, half width); `ground` the ground level (above FLOOR) at
        each u for the ground floor's sills; banded from the plinth to under the cornice."""
        holes = []; low = max(ground(-half), ground(half)) + 1.0       # a row's sills are level, clear of the plinth
        for key, (w0, w1, hw) in rows.items():
            for u in us:
                if (key, u) in skip: continue
                a = max(w0, low) if key == 'g' else w0
                if a > w1 - .8: continue
                holes.append(s.window(W, u, a, w1, hw, hood=(hoods or {}).get(key), rail=False))
        return holes


def front_centre(h):
    """The centre of the front: the recessed wall, the two-storey verandah, the portico and arms, the clock, the attic."""
    W, half = edge((PAV_E, RECESS), (PAV_W, RECESS))                  # the recessed wall, facing north; u is -(u - UC)
    bays = [BAY * k for k in range(-3, 4)]                            # the bays' centres, west to east mirrored
    # second floor, behind the balcony; frieze; third floor with the clock; pilasters between the bays
    for c in bays:
        h.window(W, c, R_C['s'][0], R_C['s'][1], .55, hood=None, sill=False)
        if c: h.window(W, c, R_C['t'][0], R_C['t'][1], .58, sill=True)
        h.window(W, c, R_C['a'][0], R_C['a'][1], .55, sill=True)
    for c in bays[:-1]:
        m = c + BAY / 2; W.box(h.wall, m - .28, m + .28, V2_BAL, C_CORNICE - .55, -.1, .22)   # pilaster strips
    for c in bays:
        if c: W.relief(h.pale, rect(c - 1.45, 12.55, c + 1.45, 13.35).difference(rect(c - 1.3, 12.68, c + 1.3, 13.22)), .14, -.05)
    for c in bays:
        if c: W.relief(h.pale, oval(c, 12.95, .3, .36, 12), .22, -.05)
    # attic: framed panels between the windows
    for c in bays[:-1]:
        m = c + BAY / 2; o = rect(m - 1.0, R_C['a'][0] + .1, m + 1.0, R_C['a'][1] - .1); W.relief(h.pale, o.difference(o.buffer(-.13, join_style=2)), .12, -.05)
    # string courses and cornices on the recessed wall
    W.box(h.pale, -half, half, R_C['t'][0] - .55, R_C['t'][0] - .3, -.1, .18)
    W.box(h.pale, -half, half, C_CORNICE - .5, C_CORNICE - .25, -.1, .35)                    # bed moulding, modillion band
    W.box(h.pale, -half, half, C_CORNICE - .25, C_CORNICE, -.1, .85)                         # the cornice
    for k in range(int(2 * half / .9)):
        x = -half + .45 + k * .9; W.box(h.pale, x - .1, x + .1, C_CORNICE - .55, C_CORNICE - .25, .3, .7)   # modillions
    W.box(h.pale, -half, half, ATTIC - .35, ATTIC + .06, -.1, .4)
    h.balustrade(W, -half, half, ATTIC, BAL_TOP - ATTIC, d=.3, t=.55)
    # ---- the clock: a carved surround (cartouche with crown, dolphins below), a red ring and the white dial lit from behind
    cu, cw = 0.0, CLOCK[0]; r = CLOCK[1]
    sur = Point(cu, cw).buffer(r + .55, 12).union(rect(cu - 1.5, cw - 1.75, cu + 1.5, cw - .2)).union(
        Polygon([(cu - .55, cw + r + .3), (cu + .55, cw + r + .3), (cu + .4, cw + r + 1.05), (cu - .4, cw + r + 1.05)]))
    W.relief(h.pale, sur, .3, -.05)
    W.relief(h.p(CLOCK_RING), Point(cu, cw).buffer(r + .12, 12), .45, .2)
    W.relief(h.p(CLOCK_FACE, LIT), Point(cu, cw).buffer(r - .05, 12), .56, .4)
    W.box(h.door, cu - .08, cu + .08, cw - .1, cw + r * .78, .56, .72)                      # the hands (twenty past twelve)
    W.relief(h.door, Polygon([(cu - .1, cw - .05), (cu + .55, cw - .32), (cu + .62, cw - .12), (cu, cw + .14)]), .72, .56)
    for e in (-1, 1):                                                                       # the dolphins and tridents beside it
        W.relief(h.pale, Polygon([(cu + e * (r + .4), cw - 1.7), (cu + e * (r + .9), cw - 1.2), (cu + e * (r + .75), cw + .4),
                                  (cu + e * (r + .35), cw + .9), (cu + e * (r + .2), cw - .4)]), .5, .1)
    # ---- the two-storey verandah (v 0 to RECESS)
    Wf, _ = edge((PAV_E, 0), (PAV_W, 0))                                                 # its front line
    pairs = [e * (BAY / 2 + BAY * k) for k in (1, 2) for e in (-1, 1)]                    # pairs midway between the bays
    cols = [x + e * .33 for x in pairs for e in (-1, 1)]
    dcol = -.45                                                                            # columns' centre, 0.45 m back
    for x in cols + [e * x for x in (1.52, 2.18) for e in (-1, 1)]:                        # and over the portico's pairs
        h.column(Wf, x, dcol, V1_BAL + .85, V2 - .95, ionic=True)
    for x in cols:
        h.column(Wf, x, dcol, 0, V1 - .9)
    # responds against the pavilions
    for e in (-1, 1):
        u = e * (half - .3); Wf.box(h.wall, u - .3, u + .3, 0, V2 - .95, -.9, 0)
    # back wall of the verandah: ground floor doors and shopfronts (dark), first floor arched windows
    for c in bays:
        if c: W.box(h.void, c - .85, c + .85, 0, 3.0, -.1, .05)
        h.window(W, c, 5.4, 8.6, .62 if c else .7, arch=True, sill=False, rail=False)
        if c: W.relief(h.pale, arched(c, 8.0, 9.05, 1.0).difference(arched(c, 7.9, 8.85, .82)).difference(rect(c - 2, 0, c + 2, 8.0)), .2, -.05)
    W.box(h.pale, -half, half, 0, .3, -.1, .1)                                            # the wall's plinth
    # entablatures, ceilings and balcony floors
    for (w0, w1, t) in ((V1 - .9, V1, 0), (V2 - .95, V2, 0)):
        Wf.box(h.pale, -half, half, w0, w1, -.95, .15)                                     # architrave and frieze
        Wf.box(h.pale, -half - .1, half + .1, w1 - .22, w1, -.95, .45)                     # cornice
        Wf.box(h.wall, -half, half, w1 - .35, w1 - .05, -RECESS + .05, -.9)                # the ceiling over the verandah
    Wf.box(h.pale, -half, half, V1, V1_BAL, -RECESS + .05, .3)                             # first floor's balcony floor
    Wf.box(h.pale, -half, half, V2, V2 + .2, -RECESS + .05, .5)
    h.balustrade(Wf, -half + .6, -3.0, V1_BAL, 1.0, d=.2, posts=3.55); h.balustrade(Wf, 3.0, half - .6, V1_BAL, 1.0, d=.2, posts=3.55)
    h.balustrade(Wf, -half, half, V2 + .2, V2_BAL - V2 + .2, d=.45, t=.5, posts=BAY)
    for x in pairs + [-1.85, 1.85]:                                                          # pedestals under the upper pairs
        Wf.box(h.pale, x - .7, x + .7, V1_BAL, V1_BAL + .85, -.85, .05)
    # ---- the portico: paired granite columns either side of the arched door, an entablature, a pediment; the arms on top
    for e in (-1, 1):
        for x in (1.52, 2.18): h.column(Wf, e * x, .5, 0, V1 - .9, r=.29)
    Wf.relief(h.pale, rect(-1.25, 0, 1.25, V1 - .9).difference(arched(0, 0, 3.65, .95)), .3, -.6)   # the arch's wall
    Wf.relief(h.pale, arched(0, 2.0, 3.95, 1.25).difference(arched(0, 2.0, 3.65, .95)).difference(rect(-2, 0, 2, 2.7)), .45, .25)
    Wf.relief(h.void, arched(0, -.1, 3.6, .92), -.55, -.7)                                   # the doorway, in shadow
    Wf.box(h.pale, -.2, .2, 3.35, 3.95, .3, .55)                                           # the keystone's head
    Wf.box(h.pale, -2.75, 2.75, V1 - .9, V1, -.3, 1.05)
    Wf.box(h.pale, -2.95, 2.95, V1 - .2, V1, -.3, 1.25)
    ped = Polygon([(-2.95, V1), (2.95, V1), (0, V1 + 1.7)])                                  # the pediment, its raking cornice
    Wf.relief(h.pale, Polygon([(-2.5, V1), (2.5, V1), (0, V1 + 1.38)]), 1.0, -.3)
    Wf.relief(h.pale, ped.difference(Polygon([(-2.5, V1 - .1), (2.5, V1 - .1), (0, V1 + 1.38)])), 1.25, -.3)
    Wf.relief(h.pale, oval(0, V1 + .55, .55, .42, 12), 1.2, .9)
    # the royal arms (lion, shield and unicorn) on a block behind the pediment's apex, in the first floor's middle bay
    Wf.box(h.pale, -1.4, 1.4, V1_BAL, V1_BAL + .7, -.95, .1)
    half_arms = [(1.85, V1_BAL + .7), (1.8, 6.4), (1.55, 7.2), (1.15, 7.75), (.8, 7.6), (.55, 8.1), (.3, 8.55), (0, 8.7)]
    arms = Polygon(half_arms + [(-x, y) for x, y in half_arms[-2::-1]])     # lion and unicorn rampant about the crowned shield
    Wf.relief(h.pale, arms, .05, -.7)
    Wf.relief(h.pale, oval(0, 6.75, .5, .62), .3, 0)    # the shield
    for e in (-1, 1): Wf.relief(h.pale, Polygon([(e * .65, 5.85), (e * 1.75, 5.85), (e * 1.6, 7.0), (e * 1.15, 7.5), (e * .85, 7.35), (e * .6, 6.7)]), .25, 0)
    Wf.box(h.pale, -1.9, 1.9, V1_BAL + .7, 5.95, -.7, .3)                                        # the motto's scroll
    # ---- the podium and its steps down to the square
    plan(h.plinth, ring(PAV_W - 5.0, PAV_E + 5.0, -1.4, RECESS - .2), BASE - FLOOR, -.02)
    for k in range(4):
        rise = (FLOOR - SQUARE) / 4
        plan(h.plinth, ring(PAV_W - 5.4 - .3 * k, PAV_E + 5.4 + .3 * k, -1.4 - .36 * (k + 1), -1.4), BASE - FLOOR, -rise * (k + 1) - .02)


def pavilion(h, west):
    """A corner pavilion: banded to its main cornice, an attic with two cartouches, the upper cornice and the parapet of
    roundels with pedestals at its corners, a tiled roof within. Its front and its outer side alike, its inner side plain."""
    pts = [(0, 0), (PAV_W, 0), (PAV_W, PAV_D), (west_u(PAV_D), PAV_D)] if west else [(PAV_E, 0), (44.68, 0), (east_u(PAV_D), PAV_D), (PAV_E, PAV_D)]
    plan(h.wall, pts, ATTIC - .4, PAV_UPPER)
    g = lambda u: max(lerp(GROUND_W if west else GROUND_E, 0), SQUARE) - FLOOR
    faces = [edge(pts[1], pts[0]), edge(pts[0], pts[3]) if west else edge(pts[2], pts[1]),
             edge(pts[2], pts[1]) if west else edge(pts[0], pts[3]), edge(pts[3], pts[2]) if west else edge(pts[2], pts[3])]
    # faces: front, outer side, inner side (toward the centre), back
    for k, (W, half) in enumerate(faces):
        top = PAV_TOP
        if k in (0, 1):
            holes = []
            holes.append(h.window(W, 0, max(ROWS['g'][0], g(0) + 1.0), ROWS['g'][1], .62, hood='cornice'))
            holes.append(h.window(W, 0, 5.85, 8.7, .68, arch=True, sill=False))
            W.relief(h.pale, arched(0, 7.9, 9.15, .95).difference(arched(0, 7.9, 8.9, .7)).difference(rect(-2, 0, 2, 8.02)), .3, -.05)
            W.box(h.pale, -1.3, 1.3, 5.6, 5.85, -.1, .55); h.balustrade(W, -1.2, 1.2, 5.85, .85, d=.5, t=.4, posts=2.4)
            W.box(h.pale, -1.1, 1.1, 5.2, 5.6, -.1, .4)                                             # the balcony's corbel
            holes.append(h.window(W, 0, *ROWS['s'], .6, hood='pediment'))
            holes.append(h.window(W, 0, *ROWS['t'], .58))
            h.window(W, 0, *ROWS['a'], .55)
            for e in (-1, 1): h.cartouche(W, e * 2.55, (ROWS['a'][0] + ROWS['a'][1]) / 2 + .1, 1.0, .75)
            h.bands(W, -half, half, .5, PAV_CORNICE - 1.15, holes)
        elif k == 2:                                                    # inner side: open over the verandah from v 0 to RECESS
            ua, ub = (half - RECESS, half) if west else (-half, -half + RECESS); c = (ua + ub) / 2
            holes = [h.window(W, c, *R_C['t'], .45), h.window(W, c, *R_C['s'], .45, sill=False)]
            h.bands(W, ua, ub, V2_BAL, PAV_CORNICE - 1.15, holes)
        # main cornice (wrapping all four sides of the pavilion above the centre's attic), upper cornice, parapet
        if k in (0, 1): W.box(h.plinth, -half, half, BASE - FLOOR, .45, -.3, .14)
        if k != 3:
            W.box(h.pale, -half - .05, half + .05, PAV_CORNICE - 1.15, PAV_CORNICE - .8, -.1, .3)
            W.box(h.pale, -half - .6, half + .6, PAV_CORNICE - .8, PAV_CORNICE - .3, -.1, .55)
            W.box(h.pale, -half - 1.0, half + 1.0, PAV_CORNICE - .3, PAV_CORNICE, -.1, 1.0)
            for j in range(int(2 * half / .85)):
                x = -half + .45 + j * .85; W.box(h.pale, x - .11, x + .11, PAV_CORNICE - .8, PAV_CORNICE - .3, .5, .9)
        W.box(h.pale, -half - .1, half + .1, PAV_UPPER - .55, PAV_UPPER - .3, -.1, .2)
        W.box(h.pale, -half - .3, half + .3, PAV_UPPER - .3, PAV_UPPER + .06, -.1, .4)
        # the parapet: a wall with three roundel panels, coping
        W.box(h.wall, -half, half, PAV_UPPER, top - .3, -.45, 0)
        n = 3 if half > 3.5 else 2; step = 2 * half / n
        for j in range(n):
            c = -half + step * (j + .5); o = rect(c - step / 2 + .35, PAV_UPPER + .35, c + step / 2 - .35, top - .65)
            W.relief(h.pale, o.difference(o.buffer(-.12, join_style=2)), .12, -.05)
            W.relief(h.pale, Point(c, (PAV_UPPER + top - .3) / 2).buffer(.42, 10).difference(Point(c, (PAV_UPPER + top - .3) / 2).buffer(.27, 10)), .2, -.05)
        W.box(h.pale, -half - .15, half + .15, top - .3, top, -.6, .15)
    # pedestals at the parapet's corners (orthophoto and every front photograph)
    mu, mv = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
    for (u, v) in pts:
        cu, cv = u + math.copysign(.55, mu - u), v + math.copysign(.55, mv - v)
        plan(h.pale, ring(cu - .55, cu + .55, cv - .55, cv + .55), PAV_TOP, PAV_TOP + .35)
        plan(h.stone, ring(cu - .42, cu + .42, cv - .42, cv + .42), PAV_TOP + .35, PAV_TOP + .55)
        plan(h.stone, ring(cu - .42, cu + .42, cv - .42, cv + .42), PAV_TOP + .55, PAV_TOP + .8, taper=.35, about=(cu, cv))
    # the roof inside the parapet: a low tiled hip
    a, b = min(p[0] for p in pts) + .6, max(p[0] for p in pts) - .6
    hip(h.tile, [(a, .6), (a, PAV_D - .6), (b, PAV_D - .6), (b, .6)], PAV_UPPER - .1, 1.5)


def sides_and_back(h):
    """The Loftus Street and Young Street sides behind the pavilions, and the back to the lane."""
    us_side = lambda half: [-half + 1.9 + (2 * half - 3.8) * (k + .5) / 10 for k in range(10)]
    rows = {k: (ROWS[k][0], ROWS[k][1], .55) for k in ('g', 'f', 's', 't', 'a')}
    # the west side is two runs (it bends at W_MID); windows spaced over its whole length
    Wn, hn = edge((west_u(PAV_D), PAV_D), W_MID); Ws, hs = edge(W_MID, SW); We, he = edge(SE, (east_u(PAV_D), PAV_D))
    L = 2 * hn + 2 * hs
    def west_ground(v): return lerp(GROUND_W, v) - FLOOR
    for (W, half, v0, v1) in ((Wn, hn, PAV_D, W_MID[1]), (Ws, hs, W_MID[1], SW[1])):
        us = [-half + (x - (v0 - PAV_D)) for x in [1.9 + (L - 3.8) * (k + .5) / 10 for k in range(10)] if v0 - PAV_D <= x < v1 - PAV_D]
        # u along the run from its north end: the wall's u is centred, so shift
        g = lambda u, v0=v0, half=half: west_ground(v0 + u + half)
        holes = h.storeys(W, half, us, rows, g, hoods=dict(f='cornice', s='cornice'))
        h.bands(W, -half, half, max(.45, west_ground(v1) + .5), SIDE_CORNICE - 1.15, holes)
        side_top(h, W, half, ground=g, v_end=v1)
    us = us_side(he)
    g = lambda u: lerp(GROUND_E, PAV_D + (he - u)) - FLOOR                                         # We runs south to north
    holes = h.storeys(We, he, us, rows, g, hoods=dict(f='cornice', s='cornice'))
    h.bands(We, -he, he, max(.45, lerp(GROUND_E, 42) - FLOOR + .5), SIDE_CORNICE - 1.15, holes)
    side_top(h, We, he, ground=g)
    # the back, to Customs House Lane (not photographed: plain, its storeys and windows as the sides')
    Wb, hb = edge(SW, SE)
    us = [-hb + 2.2 + (2 * hb - 4.4) * (k + .5) / 13 for k in range(13)]
    gb = lambda u: lerp(GROUND_S, u + hb) - FLOOR
    holes = h.storeys(Wb, hb, us, rows, gb)
    h.bands(Wb, -hb, hb, gb(hb) + .5, SIDE_CORNICE - 1.15, holes)
    side_top(h, Wb, hb, ground=gb, balustrade=False)


def side_top(h, W, half, ground, v_end=None, balustrade=True):
    """A side's plinth, sill string, cornice with its modillions, the attic's cornice and the balustrade (or a parapet)."""
    W.box(h.plinth, -half, half, BASE - FLOOR, max(ground(-half), ground(half)) + .55, -.3, .14)
    W.box(h.pale, -half, half, 5.05, 5.35, -.1, .2)                                              # first floor string
    W.box(h.pale, -half - .05, half + .05, SIDE_CORNICE - 1.15, SIDE_CORNICE - .8, -.1, .3)
    W.box(h.pale, -half - .1, half + .1, SIDE_CORNICE - .8, SIDE_CORNICE - .3, -.1, .55)
    W.box(h.pale, -half - .1, half + .1, SIDE_CORNICE - .3, SIDE_CORNICE, -.1, 1.0)
    for j in range(int(2 * half / .85)):
        x = -half + .45 + j * .85; W.box(h.pale, x - .11, x + .11, SIDE_CORNICE - .8, SIDE_CORNICE - .3, .5, .9)
    W.box(h.pale, -half, half, ATTIC - .35, ATTIC + .06, -.1, .4)
    if balustrade: h.balustrade(W, -half, half, ATTIC, BAL_TOP + .1 - ATTIC, d=.3, t=.55)
    else: W.box(h.wall, -half, half, ATTIC, BAL_TOP - .2, -.45, .05); W.box(h.pale, -half - .1, half + .1, BAL_TOP - .2, BAL_TOP, -.55, .15)


def roofs(h):
    """The wings' tiled hips, the flat roofs between, the atrium's glazing, the restaurant and its roof plate, the plant."""
    # the body: the whole plan from BASE to the attic's top (the faces above are dressed by the fronts)
    body = [(0, 0), (PAV_W, 0), (PAV_W, RECESS), (PAV_E, RECESS), (PAV_E, 0), NE, SE, SW, W_MID]
    plan(h.wall, body, BASE - FLOOR, ATTIC)
    plan(h.lead, ring(PAV_W + .05, PAV_E - .05, RECESS + .5, 36.0), ATTIC - .2, ATTIC + .12)               # the terrace and flat roofs
    plan(h.lead, [(west_u(36.5) + .6, 36.5), (east_u(36.5) - .6, 36.5), (east_u(41.5) - .6, 41.4), (west_u(39.5) + .6, 39.6)], ATTIC - .2, ATTIC + .12)
    # the wings' tiled hips, from behind the pavilions to the back range
    hip(h.tile, [(PAV_W - .3, PAV_D + .4), (west_u(PAV_D) + .6, PAV_D + .4), (west_u(36.5) + .6, 36.5), (PAV_W - .3, 36.5)], ATTIC - .1, 1.6)
    hip(h.tile, [(east_u(PAV_D) - .6, PAV_D + .4), (PAV_E + .3, PAV_D + .4), (PAV_E + .3, 38.0), (east_u(38.0) - .6, 38.0)], ATTIC - .1, 1.6)
    # the atrium: a glazed ridge roof over the court, on a low lead kerb
    (a0, a1, b0, b1), ridge = ATRIUM
    plan(h.lead, ring(a0 - .4, a1 + .4, b0 - .4, b1 + .4), ATTIC + .12, ATTIC + .6)
    hip(h.glass, [(a1, b0), (a0, b0), (a0, b1), (a1, b1)], ATTIC + .6, ridge - ATTIC - .6)
    # plant rooms and the lift tower
    for (u0, u1, v0, v1), top in PLANT: plan(h.iron, ring(u0, u1, v0, v1), ATTIC - .3, top)
    # the restaurant: glass walls on a low base, posts, and the dark roof plate overhanging all round, its ends drawn in
    (r0, r1, s0, s1), rt = REST
    plan(h.lead, ring(r0, r1, s0, s1), ATTIC + .12, ATTIC + .5)
    plan(h.glass, ring(r0 + .1, r1 - .1, s0 + .1, s1 - .1), ATTIC + .5, rt)
    for k in range(9):
        u = r0 + (r1 - r0) * k / 8
        for v in (s0, s1): plan(h.plate, ring(u - .12, u + .12, v - .12, v + .12), ATTIC + .5, rt + .1)
    plan(h.plate, ring(r0, r1, s0, s1), rt - .25, rt + .1)                                        # the head beam
    (p0, p1, q0, q1), z0, z1 = PLATE
    plate = [(p0 + 2.6, q0), (p1 - 2.6, q0), (p1, q0 + 3.0), (p1 - 1.2, q1), (p0 + 1.2, q1), (p0, q0 + 3.0)]
    plan(h.plate, plate, z0, z1)
    for k in range(6):                                                                            # its ribs underneath
        u = p0 + 3.5 + (p1 - p0 - 7) * k / 5; plan(h.plate, ring(u - .12, u + .12, q0 + 1.0, q1 - .6), z0 - .35, z0 + .02)
    # the retractable awning along the restaurant's front, pale (photographs)
    plan(h.p('#d9d6cc'), [(r0 + 3, s0 - 2.4), (r1 - 3, s0 - 2.4), (r1 - 3, s0), (r0 + 3, s0)], rt - 1.6, rt - 1.4)


def customs_house():
    h = House()
    roofs(h)
    front_centre(h)
    pavilion(h, True); pavilion(h, False)
    sides_and_back(h)
    return h.p.models('Customs House')
