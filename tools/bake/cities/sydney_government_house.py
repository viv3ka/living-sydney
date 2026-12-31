"""Government House, Sydney (Edward Blore, designed 1834-36, built 1837-45 under Mortimer Lewis; Gothic Revival): the house
and its attached wings in the Domain above Farm Cove, hand-built as painted pieces (cities/painted.py) in the shared
sandstone palette (cities/heritage.py).

What it is, from the outside. A castellated two-storey sandstone house, long north-south (its axis runs 12 degrees west of
north). The main block is a double pile of two hipped slate roofs hidden behind a crenellated parapet, with clusters of tall
chimney shafts on the ridges. Along its east front, to the harbour, runs the arcaded verandah of 1879: pointed arches of pale
stone carrying an open balcony, the first-floor windows above it under little pent hoods, two of them in shallow bays that
carry the battlements forward. The entrance is at the south end, under a tower with a great traceried window, a stepped gable
carrying the royal arms between two tall octagonal turrets, and in front of it the porte-cochere of 1873: a square stone porch
with an octagonal turret at each corner, carriage arches east and west and a traceried window to the south. West of the
entrance stand a two-storey block with a tall one-storey traceried bay in front of it and a two-storey oriel on its west
face, the ballroom range (with its bay window to the west) and a hall block, and behind them a square tower. North of the house the lower service ranges run on toward
Bennelong Point round a yard: a link block, a long range north-south, a cross range and a short wing to the west. (The brief
that asked for this model put the service courts south of the house; the plan and the orthophoto put them north, as here.)

Sources
  OpenStreetMap (fetched 2026-12-21): way 156581638 (Government House, the house and service ranges in one outline) and its
    building:part 625461201; way 625461203 (the covered way to the west, left out) and 62264939 (a separate building, left
    out). OSM's outline sits about 1.5 m east and 1 m south of the NSW orthophoto's roofs; the orthophoto is followed.
  NSW Spatial Services orthophoto (maps.six.nsw.gov.au NSW_Imagery, about 6 cm a pixel), rotated onto the house's axis and
    measured on a 2 m grid: every wall line and roof ridge in PLAN, to about 0.5 m, and the chimney stacks and turrets seen
    from above.
  NSW 5 m elevation model (bare earth, m AHD), sampled on a 6 m grid round the house: the ground is a level platform at 16.0
    to 16.3 m, falling to 15.8 m on the eastern terrace (GROUND, TERRACE).
  Wikipedia, "Government House, Sydney", and the State Heritage Register listing it follows: two storeys, stone with slate
    roofs, crenellated battlements and turrets; porte-cochere 1873; the eastern verandah (colonnade) 1879-80; the open
    cloister on the east front forms a verandah with Gothic arches and an open balcony above; ballroom extended 1899-1901.
  Photographs on Wikimedia Commons, matched by eye: "Sydney-Australia11" and "-12" (entrance front from the south-west and
    the porte-cochere from the south), "Government House, Sydney, Australia" (from the south), "Government House 2" and
    "Government House Sydney 28 January 2024 PA02/PA12" (from the drive, south-west), "Government House of NSW - panoramio"
    (the east arcade from the north-east), "Government House Sydney 28 January 2024 PA03/PA04" (the east front square on,
    across the fountain), "Government House 1" (from the south-east lawn), "Government House 3" (the traceried windows close to) and "5" (the
    arcade square on), and the State Library's "Government House
    (4266956487/493/501)" and "Government House Sydney NSW (8742077019)" (the same fronts about 1900).

What is measured and what is read off photographs
  From the orthophoto and the elevation model, to about half a metre: the plan of every part (PLAN), the porte-cochere's
    9 m square, the arcade's 4 m depth, where the turrets and chimney stacks stand.
  No published heights were found (the 1997 conservation management plan, which would have them, is not online). All
    heights are read off photographs and are good to about a metre. A refinement pass (2026-12-21) re-measured them from
    ratios within single photographs, which do not depend on the lens: on the entrance front ("Government House 2", taken
    nearly square on from the drive, and "Sydney-Australia11"/"-12"), scaled by the porte-cochere's front (8.7 m between its
    turrets' centres in the orthophoto, its west face's foreshortening allowed for) and checked against two people at its
    arch; on the garden front ("PA03"/"PA04", square on across the fountain), scaled by the arcade's bays. Those ratios
    agree between photographs to within 10 per cent and gave: the porte-cochere's parapet 8.6 m (was 6.4: it is about as
    tall as it is wide) and its turrets 13.0 m (was 10.8); the entrance tower's turrets 21.0 m (was 19.5), its stepped gable
    17.4 m (was 14.7) and its side parapets 15.4 m; the block west of the tower 13.4 m and its traceried bay 8.8 m (was 5.4:
    a tall single storey, its windows 6 m high, as tall as the porte-cochere's arch and more); the main parapet 13.0 m
    (12.6 before; the entrance front's ratios say 13.1, the garden front's 11 to 12); the arcade's balcony 4.9 m and its
    parapet's top 6.1 m (was 5.6 and 6.85: the arcade is half the garden front's height in PA04, not more); the chimney
    shafts 16.6 to 17.2 m. The square tower (16.5 m), the ballroom, hall and service ranges keep the first pass's figures.
  The arcade: seven pointed arches, not eight, counted on "Government House 5" (square on across the lily pond), PA04 and
    the panoramio view: an arch at each end, then a broad pier carrying a carved shield, then five arches on slim piers;
    their apexes at about 4.0 m. The main roof's valley is at b = 9.9 (the line between the east-facing slope in shadow and
    the sunlit west-facing one in the orthophoto, where the first pass had 11.2); the two glazed lanterns on the west range
    are read off the orthophoto (one pale green, one dark), their height estimated.
  Colour: heritage.STONE (#c9ad80) matches the sunlit piers in "Government House 3" (a median of #c8af81) and sits between
    the cleaned garden front (paler, #d1c8af in PA04) and the weathered, rosier entrance front in "Sydney-Australia11"
    (#ad8163, late light); so the shared colour is kept.
Simplified: the carving (the arms, the panels in the spandrels, crockets), the tracery (mullions, a transom and a few bars),
the iron balcony railing, the awnings and the rooftop plant. The wings west of the house are read from above and from the few
photographs that show them past the trees; their windows are rows of one design. The service ranges' yard and light well are
roofed over. The porte-cochere's stone is the greyer stone it was built of (GREY_STONE); the arcade is the paler stone.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from geo import fwd
from cities.sydney_landmarks import wind_outward, UP
from cities.painted import Paint, Wall, DARK, GLASS
from cities.heritage import STONE, STONE_LIGHT, STONE_DARK, SLATE, LEAD, WINDOW, DOOR

# ---- the frame. The model is built in the house's own frame: b across it (+ toward the harbour, east-north-east), a along
# it (+ toward Bennelong Point, north-north-west), from ORIGIN; AXIS is the bearing of +a, from the long east wall in the
# orthophoto (OpenStreetMap's east wall gives 347.8 too).
ORIGIN, AXIS = (151.2150, -33.8600), 347.8
GROUND, TERRACE = 16.1, 15.9          # m AHD: the platform round the house, and the eastern terrace (elevation model)
BASE = TERRACE - 2.7                  # every wall runs down to here, 2.5 m below the lowest ground at the house (15.8)
FLOOR = 0.4                           # the ground floor above GROUND (steps at every door in the photographs)

# ---- the plan: (b0, b1, a0, a1) of each part, metres in the frame (orthophoto, to about 0.5 m), and its parapet top above
# GROUND (photographs, to about a metre)
MAIN = (3.2, 20.9, -24.7, 18.1), 13.0         # the house: two hipped ranges side by side, valley at b = 9.9
MAIN_VALLEY = 9.9                             # the valley between the dark (east-facing) and sunlit slopes in the orthophoto
SKYLIGHTS = [(6.4, 9.9, -16.9, -12.0), (6.4, 9.9, 3.0, 8.2)]   # glazed lanterns on the west range's east slope (orthophoto)
ARCADE = (20.9, 25.0, -15.0, 17.0), 4.9       # the verandah of 1879: balcony floor 4.9, seven arches
TOWER = (3.2, 10.9, -27.6, -20.9), 15.4       # the entrance tower; its stepped gable rises 2.0 above this
PORCH = (2.9, 11.9, -36.3, -27.6), 8.6        # the porte-cochere of 1873
SW_BLOCK = (-4.8, 3.2, -24.9, -16.5), 13.4    # two storeys west of the tower
SW_BAY = (-4.0, 2.8, -29.3, -24.9), 8.8       # its tall one-storey traceried bay to the south
BALLROOM = (-2.2, 3.2, -16.5, -0.8), 10.7     # the ballroom range, glazed along its ridge
BALL_BAY = (-4.4, -2.2, -11.0, -6.2), 9.4     # the ballroom's bay window to the west
HALL = (-5.1, 3.2, -0.8, 9.0), 11.4
SQUARE = (-2.2, 4.2, 9.0, 14.8), 16.5         # the square tower, flat-roofed
LINK = (-4.6, 4.4, 14.5, 24.6), 10.4          # first of the service ranges, north of the house
SERVICE = [((-2.8, 7.9, 24.6, 53.0), 8.8),    # the long range on to the north
           ((-15.2, -2.8, 31.5, 46.0), 8.8),  # the cross range
           ((-24.6, -15.2, 29.6, 36.9), 7.8)] # the short west wing
# turrets: (b, a, radius, top above GROUND), octagonal, crenellated. Main corners from the orthophoto and the east front's
# photographs; the entrance tower's pair flank its gable; the porch has one at each corner.
TURRETS = [(20.9, 18.1, .9, 15.2), (20.9, -24.7, .9, 15.2), (21.0, -15.0, .75, 14.6), (3.2, 18.1, .8, 14.4),
           (3.6, -27.4, 1.0, 21.0), (10.5, -27.4, 1.0, 21.0), (3.6, -21.2, .7, 17.0), (10.6, -21.2, .7, 17.0),
           (-4.8, -24.9, .85, 16.0), (-4.8, -16.5, .7, 15.4), (-5.1, -0.8, .7, 12.6), (-5.1, 9.0, .7, 12.6), (-4.6, 24.1, .7, 11.6),
           (25.0, -15.0, .55, 7.0), (25.0, 17.0, .55, 7.0)]
PORCH_TURRETS = .8, 13.0
# chimney stacks: (b, a, shafts, top above GROUND); along the ridges, from the orthophoto
CHIMNEYS = [(15.2, 9.0, 3, 17.2), (15.2, 4.0, 2, 17.2), (15.2, -8.8, 2, 17.2), (15.2, -18.0, 2, 17.0), (9.9, 1.0, 2, 16.8),
            (6.8, -12.4, 3, 16.8), (3.6, 0.4, 3, 17.0), (3.6, -16.1, 2, 16.6), (6.8, 12.0, 2, 16.8), (-1.4, 17.9, 2, 14.0),
            (2.6, 38.0, 2, 12.0), (-9.0, 39.0, 2, 12.0), (2.6, 48.0, 2, 12.0)]
FLAGPOLES = [(.9, 11.9, 15.0, 24.0), (3.6, -27.4, 20.5, 26.5), (10.5, -27.4, 20.5, 26.5)]   # on the square tower and the tower's turrets
POLE = '#e6e4dc'
GREY_STONE = '#c3baa7'     # the porte-cochere's stone, greyer than the house's (Sydney-Australia12, Government House, Sydney, Australia)
TOWER_ROOF = '#8a5a4c'     # the red-oxide metal roofs of the entrance and square towers, as the orthophoto shows them
PORCH_ROOF = '#9fb19a'     # the porte-cochere's green roof, seen from above


def _frame():
    x, n = fwd(*ORIGIN); t = math.radians(AXIS); A = np.array([math.sin(t), math.cos(t), 0.]); B = np.array([A[1], -A[0], 0.])
    return np.array([float(x), float(n), 0.]), A, B


def wall(b, a, facing, z=GROUND):
    """The Wall at frame point (b, a), height z, facing 'N', 'E', 'S' or 'W' of the frame (or degrees clockwise from +a)."""
    O, A, B = _frame(); t = math.radians(facing if not isinstance(facing, str) else 'NESW'.index(facing) * 90)
    w = Wall.__new__(Wall); w.O = O + B * b + A * a + UP * z; w.N = A * math.cos(t) + B * math.sin(t); w.U = np.array([-w.N[1], w.N[0], 0.]); return w


def _ba(W, u, d):
    """The frame point (b, a) at u along wall W and d out of it."""
    O, A, B = _frame(); p = W.P(u, 0, d) - O; return float(p @ B), float(p @ A)


def faces(box4, z=GROUND):
    """The four faces of a part (b0, b1, a0, a1): (side, Wall at the face's middle, half its length)."""
    b0, b1, a0, a1 = box4; bm, am = (b0 + b1) / 2, (a0 + a1) / 2
    return [('S', wall(bm, a0, 'S', z), (b1 - b0) / 2), ('E', wall(b1, am, 'E', z), (a1 - a0) / 2),
            ('N', wall(bm, a1, 'N', z), (b1 - b0) / 2), ('W', wall(b0, am, 'W', z), (a1 - a0) / 2)]


PLAN = None
def plan(m, pts, z0, z1, taper=1.0, about=None):
    """A solid on a ring of frame points (b, a), from z0 to z1 above GROUND (Wall.prism in the frame)."""
    global PLAN
    if PLAN is None: PLAN = wall(0, 0, 'N')                       # u = -b, d = a
    PLAN.prism(m, [(-b, a) for b, a in pts], z0, z1, taper, None if about is None else (-about[0], about[1]))


def rect_ring(b0, b1, a0, a1, grow=0.0): return [(b0 - grow, a0 - grow), (b1 + grow, a0 - grow), (b1 + grow, a1 + grow), (b0 - grow, a1 + grow)]
def octagon(b, a, r): return [(b + r * math.cos(t), a + r * math.sin(t)) for t in np.radians(22.5 + 45 * np.arange(8))]


def hip_roof(m, box4, z0, pitch=32.0, overhang=0.0):
    """A hipped roof over (b0, b1, a0, a1) from z0 above GROUND, its ridge along the longer side."""
    O, A, B = _frame(); b0, b1, a0, a1 = box4; b0 -= overhang; b1 += overhang; a0 -= overhang; a1 += overhang
    hw = min(b1 - b0, a1 - a0) / 2; h = hw * math.tan(math.radians(pitch)); bm, am = (b0 + b1) / 2, (a0 + a1) / 2
    P = lambda b, a, z: O + B * b + A * a + UP * (GROUND + z)
    if a1 - a0 >= b1 - b0: r = [P(bm, a0 + hw, z0 + h), P(bm, a1 - hw, z0 + h)]
    else: r = [P(b0 + hw, am, z0 + h), P(b1 - hw, am, z0 + h)]
    c = [P(b0, a0, z0), P(b1, a0, z0), P(b1, a1, z0), P(b0, a1, z0)]
    v = np.array(c + r)
    if a1 - a0 >= b1 - b0: f = [[0, 1, 4], [1, 2, 5], [1, 5, 4], [2, 3, 5], [3, 0, 4], [3, 4, 5], [0, 2, 1], [0, 3, 2]]
    else: f = [[0, 1, 5], [0, 5, 4], [1, 2, 5], [2, 3, 4], [2, 4, 5], [3, 0, 4], [0, 2, 1], [0, 3, 2]]
    f = np.array(f); m.add(v, wind_outward(v, f))
    return z0 + h


def parch(u, w0, hw, h, n=8):
    """A pointed arch's outline from the left springing (u - hw, w0) over the crown (u, w0 + h) to the right one: two-centred
    when the rise h is at least the half width hw, else four-centred (Tudor): a quarter ellipse rising from each springing to
    a shoulder at 60 degrees, then straight to the crown, the two meeting in the same slope."""
    if h >= hw:
        c = (h * h - hw * hw) / (2 * hw); R = hw + c; t0 = math.atan2(h, -c)
        left = [(u + c + R * math.cos(t), w0 + R * math.sin(t)) for t in np.linspace(math.pi, t0, n)]
    else:
        left = [(u - hw * math.cos(t), w0 + .866 * h * math.sin(t)) for t in np.linspace(0, math.pi / 3, n)] + [(u, w0 + h)]
    return left + [(2 * u - x, y) for x, y in left[-2::-1]]


def opening(u, w0, w1, hw, kind):
    """The outline of an opening from w0 to w1, half width hw: 'rect', 'arch' (pointed head) or 'tudor' (flat-pointed head)."""
    if kind == 'rect': return Polygon([(u - hw, w0), (u + hw, w0), (u + hw, w1), (u - hw, w1)])
    rise = hw * {'arch': 1.25, 'pointed': 1.2, 'tudor': .8}[kind]
    return Polygon([(u - hw, w0), (u + hw, w0)] + parch(u, w1 - rise, hw, rise)[::-1])


class House:
    """The pieces of the house by colour, and the shapes it is made of."""
    def __init__(s):
        s.p = Paint()
        s.stone, s.light, s.dark, s.grey = s.p(STONE), s.p(STONE_LIGHT), s.p(STONE_DARK), s.p(GREY_STONE)
        s.glass, s.void, s.door = s.p(WINDOW, GLASS), s.p(DOOR, DARK), s.p(DOOR)
        s.slate, s.lead = s.p(SLATE), s.p(LEAD)

    def body(s, box4, top, m=None, plinth=True, course=True, mid=None):
        """A part's walls from BASE to the foot of its parapet, a plinth, the string course under the parapet (and at `mid`,
        the first floor's sill string, if given); returns the height of the parapet's foot."""
        m = m or s.stone; foot = top - 1.25
        plan(m, rect_ring(*box4), BASE - GROUND, foot)
        if plinth: plan(s.dark, rect_ring(*box4, grow=.15), BASE - GROUND, FLOOR + .3)
        if course: plan(s.light, rect_ring(*box4, grow=.18), foot - .45, foot - .15)
        if mid: plan(s.light, rect_ring(*box4, grow=.14), mid - .25, mid)
        return foot

    def parapet(s, box4, top, m=None, skip=(), merlon=.85, gap=.55, thick=.45):
        """The crenellated parapet round a part: a solid wall to 0.6 below the top, merlons above. skip: sides left open."""
        m = m or s.stone; foot = top - 1.25
        for side, W, half in faces(box4):
            if side in skip: continue
            W.box(m, -half, half, foot, top - .6, -thick, .1)
            k = max(1, int(round((2 * half + gap) / (merlon + gap)))); step = (2 * half + gap) / k
            for i in range(k):
                u0 = -half + i * step; W.box(m, u0, u0 + step - gap, top - .65, top, -thick, .1)
            W.box(s.light, -half - .2, half + .2, top - .78, top - .5, -thick - .1, .2)                         # the coping

    def turret(s, b, a, r, top, m=None, z0=None):
        """An octagonal turret from BASE (or z0) to `top`: shaft, corbelled cap, crenellated."""
        m = m or s.stone; z0 = BASE - GROUND if z0 is None else z0
        plan(m, octagon(b, a, r), z0, top - 1.3)
        if top - 3.2 > z0 + 4: plan(s.light, octagon(b, a, r + .14), top - 3.2, top - 2.9)          # a string ring at the parapets' height
        plan(s.light, octagon(b, a, r), top - 1.3, top - .9, taper=1.22, about=(b, a))
        plan(m, octagon(b, a, r * 1.22), top - .9, top - .5)
        for k in range(0, 8, 2):
            W = wall(b, a, 45 * k); W.box(m, -r * .45, r * .45, top - .55, top, r * 1.12 - .3, r * 1.12)

    def chimney(s, b, a, n, top):
        """A stack of n octagonal shafts on a base, with their caps."""
        base = top - 3.6; plan(s.stone, rect_ring(b - .42 * n, b + .42 * n, a - .5, a + .5), top - 6.5, base)
        plan(s.light, rect_ring(b - .42 * n, b + .42 * n, a - .5, a + .5, grow=.1), base, base + .25)
        for i in range(n):
            c = b + (i - (n - 1) / 2) * .85
            plan(s.stone, octagon(c, a, .36), base + .25, top - .3)
            plan(s.light, octagon(c, a, .46), top - .3, top)

    def pinnacle(s, b, a, z0, top, r=.3):
        plan(s.stone, rect_ring(b - r, b + r, a - r, a + r), z0, top - 1.2)
        plan(s.light, rect_ring(b - r, b + r, a - r, a + r, grow=.06), top - 1.2, top, taper=0)

    def window(s, W, u, w0, w1, hw, kind='rect', lights=2, transoms=1, hood=True, m=None, d=0.0, pent=False):
        """A window on wall W's face (at depth d): a stone surround, the glass set back in it, mullions and transoms, and a
        label (hood) mould over it; pent: the little lead pent hood the east front's upper windows have."""
        m = m or s.light; hole = opening(u, w0, w1, hw, kind); out = opening(u, w0 - .2, w1 + .2, hw + .2, kind)
        W.relief(m, out.difference(hole), d + .28, d - .1)
        W.relief(s.glass, hole, d + .12, d - .1)
        for i in range(1, lights):
            x = u - hw + 2 * hw * i / lights; top = w1 if kind == 'rect' else w1 - hw * .4
            W.box(m, x - .08, x + .08, w0, top, d - .05, d + .22)
        tw = [w0 + (w1 - w0) * k / (transoms + 1) for k in range(1, transoms + 1)] if kind == 'rect' else \
             [w0 + (w1 - w0 - hw * 1.1) * k / (transoms + 1) for k in range(1, transoms + 1)]
        for t in tw: W.box(m, u - hw, u + hw, t - .08, t + .08, d - .05, d + .22)
        if kind != 'rect':                                                  # a bar of tracery across the head
            W.box(m, u - hw, u + hw, w1 - hw * 1.1 - .08, w1 - hw * 1.1 + .08, d - .05, d + .22)
        if hood and kind == 'rect':
            W.box(m, u - hw - .35, u + hw + .35, w1 + .2, w1 + .42, d - .1, d + .42)
            for e in (-1, 1): W.box(m, u + e * (hw + .2) - .15, u + e * (hw + .2) + .15, w1 - .2, w1 + .2, d - .1, d + .4)
        if pent: W.relief(s.lead, Polygon([(u - hw - .45, w1 + .42), (u + hw + .45, w1 + .42), (u + hw + .45, w1 + .62), (u - hw - .45, w1 + .62)]), d + .75, d - .1)
        if hood and kind != 'rect':
            W.relief(m, out.buffer(.22, join_style=2).difference(out).intersection(rect(u - hw - 1, w1 - hw * 1.3, u + hw + 1, w1 + 1)), d + .4, d - .1)

    def row(s, W, half, w0, w1, n, hw, margin=1.2, hidden=None, **k):
        """n windows evenly along a face of half length `half` (bar those where hidden(u) says a neighbour stands)."""
        for i in range(n):
            u = -half + margin + (2 * half - 2 * margin) * (i + .5) / n
            if not (hidden and hidden(u)): s.window(W, u, w0, w1, hw, **k)


def government_house():
    h = House()
    # ---------------------------------------------------------------- the main block
    G1, G2 = (FLOOR + 1.0, FLOOR + 4.2), (FLOOR + 6.0, FLOOR + 9.3)          # ground and first floor windows: sill, head
    box4, top = MAIN; foot = h.body(box4, top, mid=G2[0] - .35)
    h.parapet(box4, top)
    hip_roof(h.slate, (box4[0] + .5, MAIN_VALLEY, box4[2] + .5, box4[3] - .5), foot - .1, 26)
    hip_roof(h.slate, (MAIN_VALLEY, box4[1] - .5, box4[2] + .5, box4[3] - .5), foot - .1, 26)
    for b0, b1, a0, a1 in SKYLIGHTS:                                         # the glazed lanterns, hipped, on a lead kerb
        plan(h.lead, rect_ring(b0, b1, a0, a1), foot - .1, foot + 1.0)
        plan(h.glass, rect_ring(b0 + .1, b1 - .1, a0 + .1, a1 - .1), foot + 1.0, foot + 1.9, taper=.45)
    for side, W, half in faces(box4):
        if side == 'E':
            a0 = ARCADE[0][2] - (box4[2] + box4[3]) / 2; a1 = ARCADE[0][3] - (box4[2] + box4[3]) / 2
            bay = (a1 - a0) / 8
            for i in range(8):                                               # first floor over the arcade, one window a bay
                u = a0 + bay * (i + .5)
                if i in (2, 5):                                              # the two shallow bays that carry the battlements forward
                    W.box(h.stone, u - 1.7, u + 1.7, ARCADE[1] + .2, foot, -.2, .6)
                    for z in (foot - .45, G2[0] - .6): W.box(h.light, u - 1.85, u + 1.85, z, z + .3, -.2, .78)
                    W.box(h.stone, u - 1.7, u + 1.7, foot, top - .6, -.2, .6)
                    for k in range(3): W.box(h.stone, u - 1.7 + k * 1.3, u - 1.7 + k * 1.3 + .8, top - .65, top, -.2, .6)
                    W.box(h.light, u - 1.8, u + 1.8, top - .78, top - .5, -.2, .7)
                    h.window(W, u, *G2, 1.3, lights=4, d=.6, pent=True)
                else: h.window(W, u, *G2, 1.0, lights=3, pent=True)
            for u in (-half + 1.8, -half + 5.2):                             # south of the arcade
                h.window(W, u, *G1, .7, lights=2); h.window(W, u, *G2, .7, lights=2, pent=True)
        elif side == 'N':
            for u in (-5.0, 0.0, 5.0):
                h.window(W, u, *G1, .75, lights=3); h.window(W, u, *G2, .75, lights=3)
        elif side == 'S':                                                    # east of the entrance tower
            for u in (half - 2.6, half - 6.4):
                h.window(W, u, G1[0], G1[1] + .6, .75, kind='arch', lights=2); h.window(W, u, *G2, .75, lights=2)
    # ---------------------------------------------------------------- the east arcade and its balcony
    # Seven pointed arches (photographs: Government House 5, PA04, panoramio): at each end an arch, then a broad pier
    # carrying a carved shield, and five arches between on slim piers with shafts.
    (b0, b1, a0, a1), deck = ARCADE
    plan(h.light, rect_ring(b0, b1, a0, a1), BASE - GROUND, FLOOR - .05)               # its floor, up the steps from the terrace
    W = wall(b1, (a0 + a1) / 2, 'E'); half = (a1 - a0) / 2; t = .6
    piers = [1.0, 1.8] + [.9] * 4 + [1.8, 1.0]; span = (2 * half - sum(piers)) / 7; hw = span / 2; top_ = deck - .9
    us, u = [], -half + piers[0]
    for i in range(7): us.append(u + hw); u += span + (piers[i + 1] if i < 6 else 0)
    holes = [opening(c, FLOOR, top_, hw, 'pointed') for c in us]
    front = Polygon([(-half, FLOOR - .05), (half, FLOOR - .05), (half, deck), (-half, deck)])
    for hl in holes: front = front.difference(hl)
    W.relief(h.light, front, 0, -t)
    for c, hl in zip(us, holes):                                            # each arch's moulded surround
        ring = opening(c, FLOOR, top_ + .22, hw + .22, 'pointed').difference(hl).intersection(rect(c - hw - 1, top_ - 1.08 * hw - .1, c + hw + 1, top_ + 1))
        W.relief(h.light, ring, .14, -.1)
    edges = [-half] + [c + e * hw for c in us for e in (-1, 1)] + [half]
    for k in range(8):                                                       # the piers' plinths, shafts and the two shields
        p0, p1 = edges[2 * k], edges[2 * k + 1]; pm = (p0 + p1) / 2
        W.box(h.light, p0 - .1, p1 + .1, FLOOR - .05, FLOOR + .6, -t - .1, .2)
        if 0 < k < 7 and p1 - p0 < 1.2: W.box(h.light, pm - .25, pm + .25, FLOOR + .6, top_ - 1.08 * hw, -.1, .16)
        if p1 - p0 > 1.5: W.relief(h.light, Polygon([(pm - .45, 2.0), (pm + .45, 2.0), (pm + .45, 2.8), (pm, 3.3), (pm - .45, 2.8)]), .2, -.1)
    W.box(h.light, -half - .2, half + .2, deck - .75, deck - .5, -t, .18)                 # the string over the arches
    for side, Ws, hs in faces((b0 + t, b1 - t, a0, a1)):                    # the ends of the arcade, open in one arch each
        if side not in ('N', 'S'): continue
        end = Polygon([(-hs - t, FLOOR - .05), (hs + t, FLOOR - .05), (hs + t, deck), (-hs - t, deck)]).difference(opening(0, FLOOR, top_, hs - .4, 'pointed'))
        Ws.relief(h.light, end, 0, -t)
    plan(h.light, rect_ring(b0, b1, a0, a1), deck - .6, deck)                # the balcony's floor (the arcade's ceiling)
    Wb = wall(b0, (a0 + a1) / 2, 'E')                                        # behind the arches: the house's wall in shadow, its doors
    Wb.box(h.void, -half, half, FLOOR, deck - .6, 0, .12)
    for c in us: Wb.box(h.glass, c - .8, c + .8, FLOOR, FLOOR + 3.0, .12, .25)
    # the balcony's parapet: a low crenellated stone wall (the iron railing on it is left out)
    Wp = wall(b1, (a0 + a1) / 2, 'E')
    Wp.box(h.light, -half, half, deck, deck + .7, -.35, 0); Wp.box(h.light, -half - .1, half + .1, deck + .7, deck + .85, -.45, .1)
    k = 16
    for i in range(k): u = -half + (2 * half) * (i + .25) / k; Wp.box(h.light, u, u + (2 * half) / k / 2, deck + .85, deck + 1.25, -.4, .05)
    for side, Ws, hs in faces((b0, b1, a0, a1)):
        if side in ('N', 'S'): Ws.box(h.light, -hs, hs, deck, deck + .85, -.35, 0)
    # ---------------------------------------------------------------- the entrance tower
    box4, top = TOWER; foot = h.body(box4, top); h.parapet(box4, top, skip=('S',))
    plan(h.p(TOWER_ROOF), rect_ring(box4[0] + .4, box4[1] - .4, box4[2] + .4, box4[3] - .4), foot - .2, foot + .25)
    for side, W, half in faces(box4):
        if side == 'S':
            # the great window over the porch roof, and the stepped gable with the arms between the two turrets
            h.window(W, 0, PORCH[1] + .3, foot - .55, 2.2, kind='pointed', lights=4, transoms=1, m=h.light)
            g = Polygon([(-half + 1.0, foot - .2), (half - 1.0, foot - .2), (half - 1.0, top - .3), (2.1, top - .3), (2.1, top + .7), (1.1, top + .7),
                         (1.1, top + 2.0), (-1.1, top + 2.0), (-1.1, top + .7), (-2.1, top + .7), (-2.1, top - .3), (-half + 1.0, top - .3)])
            W.relief(h.stone, g, .1, -.45); W.relief(h.light, g.exterior.buffer(.12, cap_style=2).intersection(rect(-half, top - .5, half, top + 2.5)), .25, -.5)
            W.relief(h.light, Polygon([(-.85, top - .6), (.85, top - .6), (.85, top + .9), (0, top + 1.5), (-.85, top + .9)]), .3, 0)    # the arms
        elif side in ('E', 'W'):                                              # only their southern ends show
            h.window(W, -1.9 if side == 'E' else 1.9, *G2, .7, lights=2)
    # ---------------------------------------------------------------- the porte-cochere: open arches east and west, a window south
    box4, top = PORCH; foot = top - 1.25; b0, b1, a0, a1 = box4; t = .7
    for side, W, half in faces(box4):
        if side == 'N': continue                                            # against the tower
        shape = Polygon([(-half, BASE - GROUND), (half, BASE - GROUND), (half, foot), (-half, foot)])
        if side in ('E', 'W'): shape = shape.difference(opening(0, 0, 5.9, 1.9, 'pointed'))
        W.relief(h.grey, shape, 0, -t)
        if side == 'S':                                                     # the traceried window in a great moulded arch
            h.window(W, 0, 1.3, 6.0, 1.6, kind='pointed', lights=4, transoms=1, m=h.grey)
            W.relief(h.grey, opening(0, .6, 6.75, 2.75, 'pointed').difference(opening(0, .6, 6.5, 2.5, 'pointed')).difference(rect(-4, -1, 4, .65)), .22, -.1)
            for e in (-1, 1): W.relief(h.grey, rect(e * 2.05 - .3, 1.3, e * 2.05 + .3, 4.2), .12, -.1)     # the blind tracery panels
        if side in ('E', 'W'): W.relief(h.grey, opening(0, 0, 6.15, 2.15, 'pointed').difference(opening(0, 0, 5.9, 1.9, 'pointed')).difference(rect(-3, -1, 3, .05)), .2, -.1)
    plan(h.void, rect_ring(b0 + t + .1, b1 - t - .1, a0 + t + .1, a1 - t - .1), 0, foot - .7)   # its vault in shadow
    plan(h.dark, rect_ring(b0 + t, b1 - t, a0 + t, a1 - t), -.3, 0)
    plan(h.grey, rect_ring(b0, b1, a0, a1), foot - .7, foot)
    plan(h.light, rect_ring(b0, b1, a0, a1, grow=.18), foot - .45, foot - .15)
    plan(h.p(PORCH_ROOF), rect_ring(b0 + .5, b1 - .5, a0 + .5, a1 - .5), foot, foot + .35)
    h.parapet(box4, top, m=h.grey, skip=('N',))
    r, tt = PORCH_TURRETS
    for b, a in ((b0, a0), (b1, a0), (b0, a1), (b1, a1)): h.turret(b, a, r, tt, m=h.grey)
    # ---------------------------------------------------------------- west of the entrance: the two-storey block and its bay
    box4, top = SW_BLOCK; foot = h.body(box4, top, mid=G2[0] - .35); h.parapet(box4, top); hip_roof(h.slate, (box4[0] + .5, box4[1] - .5, box4[2] + .5, box4[3] - .5), foot - .1, 32)
    for side, W, half in faces(box4):
        if side == 'S':                                                     # over the bay's parapet: a small window, a carved panel
            h.window(W, 0, SW_BAY[1] + .7, foot - 1.0, .75, lights=2, transoms=0)
            W.relief(h.light, Polygon([(-.8, foot - .1), (.8, foot - .1), (.8, foot + .5), (0, foot + .85), (-.8, foot + .5)]), .55, 0)
        if side == 'W':                                                     # the oriel, two storeys, crenellated
            W.box(h.stone, -1.4, 1.4, FLOOR + .3, G2[1] + .8, -.1, .8); W.box(h.light, -1.55, 1.55, G2[1] + .8, G2[1] + 1.05, -.1, .95)
            W.box(h.light, -1.55, 1.55, G2[0] - .6, G2[0] - .3, -.1, .95)
            for k in range(3): W.box(h.stone, -1.4 + k * 1.1, -.8 + k * 1.1, G2[1] + 1.05, G2[1] + 1.6, .2, .8)
            h.window(W, 0, *G1, .85, lights=3, d=.8); h.window(W, 0, *G2, .85, lights=3, d=.8)
    box4, top = SW_BAY; foot = h.body(box4, top); h.parapet(box4, top, skip=('N',))
    plan(h.lead, rect_ring(box4[0] + .4, box4[1] - .4, box4[2] + .4, box4[3]), foot - .1, foot + .1)
    for side, W, half in faces(box4):
        if side == 'S':
            for u in (-1.75, 1.75): h.window(W, u, FLOOR + 1.0, foot - .45, 1.2, kind='arch', lights=3, transoms=2)
            for u in (-half, 0, half): W.box(h.stone, u - .3, u + .3, BASE - GROUND, foot - 1.0, -.1, .45)     # the buttresses under the pinnacles
        if side == 'W': h.window(W, 0, FLOOR + 1.0, foot - .6, .8, kind='arch', lights=2, transoms=2)
    for b in (SW_BAY[0][0], (SW_BAY[0][0] + SW_BAY[0][1]) / 2, SW_BAY[0][1]): h.pinnacle(b, SW_BAY[0][2], foot, top + 1.8)
    # ---------------------------------------------------------------- the ballroom range, the hall block, the square tower
    box4, top = BALLROOM; foot = h.body(box4, top); h.parapet(box4, top, skip=('E',))
    z = hip_roof(h.slate, (box4[0] + .5, box4[1] + .3, box4[2] + .5, box4[3] - .5), foot - .1, 30)
    plan(h.glass, rect_ring((box4[0] + box4[1]) / 2 - .6, (box4[0] + box4[1]) / 2 + .6, box4[2] + 3, box4[3] - 3), z - .5, z + .5, taper=.4)
    W = faces(box4)[3][1]; half = faces(box4)[3][2]
    for u in (-6.0, 6.0): h.window(W, u, G1[0], G2[1] - 1.5, .8, kind='arch', lights=2, transoms=2)
    box4, top = BALL_BAY; foot = h.body(box4, top); h.parapet(box4, top, skip=('E',))
    W, half = faces(box4)[3][1], faces(box4)[3][2]; h.window(W, 0, G1[0], G2[1] - 1.5, 1.5, kind='arch', lights=4, transoms=2)
    for side, W, half in faces(box4):
        if side in ('N', 'S'): h.window(W, -.2, G1[0], G2[1] - 1.5, .5, kind='arch', lights=1, transoms=2)
    box4, top = HALL; foot = h.body(box4, top); h.parapet(box4, top, skip=('E',)); hip_roof(h.slate, (box4[0] + .5, box4[1] + .3, box4[2] + .3, box4[3] - .5), foot - .1, 32)
    W, half = faces(box4)[3][1], faces(box4)[3][2]
    for u in (-2.5, 2.5): h.window(W, u, *G1, .75, lights=2); h.window(W, u, *G2, .75, lights=2)
    box4, top = SQUARE; foot = h.body(box4, top); h.parapet(box4, top)
    plan(h.p(TOWER_ROOF), rect_ring(box4[0] + .4, box4[1] - .4, box4[2] + .4, box4[3] - .4), foot - .2, foot + .2)
    for side, W, half in faces(box4):
        if side in ('W', 'S', 'N'): h.window(W, 0, foot - 3.2, foot - 1.0, .6, lights=2, transoms=0)
        if side == 'W': h.window(W, 0, *G2, .7, lights=2)
    for b, a in rect_ring(*box4): h.turret(b, a, .5, top + 1.0, z0=top - 3.2)          # the bartizans corbelled out at its corners
    # ---------------------------------------------------------------- the service ranges to the north
    box4, top = LINK; foot = h.body(box4, top); h.parapet(box4, top); hip_roof(h.slate, (box4[0] + .5, box4[1] - .5, box4[2] + .5, box4[3] - .5), foot - .1, 32)
    for side, W, half in faces(box4):
        if side in ('W', 'E'): h.row(W, half, G1[0], G1[1] - .6, 2, .6, lights=2); h.row(W, half, G2[0] - .6, G2[1] - 1.2, 2, .6, lights=2)
    for box4, top in SERVICE:
        foot = h.body(box4, top); h.parapet(box4, top, merlon=.7, gap=.6)
        hip_roof(h.slate, (box4[0] + .5, box4[1] - .5, box4[2] + .5, box4[3] - .5), foot - .1, 26)
        for side, W, half in faces(box4):
            if (box4[0] == -15.2 and side == 'E') or (box4[1] == -15.2 and side == 'E') or (box4[2] == 24.6 and side == 'S'): continue   # against a neighbour
            n = int(2 * half // 3.4); W0 = SERVICE[2][0]
            hid = (lambda u, W=W: _ba(W, u, 0)[1] < W0[3] + .8) if (box4[0] == W0[1] and side == 'W') else None   # behind the west wing
            if n: h.row(W, half, FLOOR + .9, FLOOR + 3.2, n, .55, lights=2, margin=.8, hood=False, hidden=hid); h.row(W, half, FLOOR + 4.6, FLOOR + 6.6, n, .55, lights=2, margin=.8, hood=False, hidden=hid)
    # ---------------------------------------------------------------- turrets and chimneys
    for b, a, r, tt in TURRETS: h.turret(b, a, r, tt)
    for b, a, z0, z1 in FLAGPOLES: plan(h.p(POLE), octagon(b, a, .1), z0, z1)
    for b, a, n, tt in CHIMNEYS: h.chimney(b, a, n, tt)
    return h.p.models('Government House')
