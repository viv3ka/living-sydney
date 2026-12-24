"""Cape Byron Lighthouse (designed by Charles Harding, drawings signed by C. W. Darley 22 November 1899; lit 1 December
1901): the white tower on the cape with its castellated annexe, hand-built as painted pieces (cities/painted.py).

What it is, from the outside. A stout cylindrical tower of precast concrete blocks, white, standing in the middle of the
seaward (east) wall of a single-storey annexe, so that half the tower's foot bulges out of that wall. The annexe is a store
room either side of a passage, flat-roofed behind a crenellated parapet, with an octagonal turret at each corner and a
moulded cornice; its base course is painted blue. A porch with the entrance door and two more turrets stands on the
landward (west) side, in line with the tower. On the annexe roof a small block with two little turrets holds the door from
the tower's stair. The shaft ends in a roll moulding, a plain band and a concave cove that carries the gallery, whose
balustrade is a wall of unpainted Bowral trachyte with sunk panels: the one dark band on the building. On the gallery
stands the lantern: a white iron base, a catwalk with a light handrail round the foot of the glazing, three tiers of curved
panes, and a part-spherical copper dome, painted white, with a drum ventilator and a wind vane.

Sources
  [DRG] "New Light-house & Keepers' Quarters etc., Cape Byron, Drawing No. 6" (1899; National Archives of Australia, public
    domain; commons.wikimedia.org/wiki/File:Cape_Byron_Light_-_tower_with_annexe_elevation_and_details,_1899.jpg): ground
    and first-floor plans, east, north and west elevations at 1/8 inch to the foot, and a section of the tower. Written on it:
    the tower 11 ft 10 1/2 in across inside, its wall 3 ft 0 in at the ground, 2 ft 9 in at the first floor and 2 ft 6 in at
    the top; the gallery 20 ft 9 in across inside its balustrade, which is 9 in thick; storeys of 14 ft, 14 ft and 15 ft;
    the passage and porch 6 ft 0 in wide. Everything else from it is scaled: the elevations at 13.3 pixels to the foot of
    the scan, checked against the section's written figures (the shaft scales 17.6 ft across where the figures give
    17 ft 10 1/2 in at the foot and 16 ft 10 1/2 in at the top) and against the height below.
  [HMP] AMSA, Cape Byron Lighthouse Heritage Management Plan 2020 (legislation.gov.au F2020L01271): 22 m high; 13.5 m from
    base to balcony; focal plane 118 m above the sea; the balustrade a "solid stone wall of Bowral trachyte, with sunk panels
    and engaged piers"; curved rectangular glass in three tiers; a "part-spherical dome of copper sheets"; a drum ventilator
    with a wind vane; the catwalk on openwork cast-iron brackets; a first-order lantern of 12 ft inside (its appendix says
    13 ft); a Henry-Lepaute first-order lens of 920 mm focal radius.
  Lighthouses of Australia Inc. (lighthouses.org.au/nsw/cape-byron-lighthouse) and Wikipedia ("Cape Byron Light", from the
    State Heritage Register's entry 5053293): 22 m; white with blue trim along the bottom; crenellated parapets; a cedar door.
  OpenStreetMap (New South Wales extract in the bake cache): the building's outline, whose rectangle (13.4 by 6.7 m, its
    long side bearing 7.7 degrees) is the annexe. Its circle for the tower stands 3 m too far south: the drawing and the
    photograph from the air both put the tower in the middle of the east wall, and it is drawn there.
  NSW Spatial Services orthophoto (NSW_Imagery, 13 cm a pixel here): the annexe 13.8 by 7.4 m over its cornice, the tower's
    foot bulging from the middle of its east wall, the porch on the west, the gallery 6.5 to 7.2 m across.
  NSW 5 m elevation model: 98.7 m at the tower (so the focal plane stands near 98.7 + 19.5 = 118.2 m, as published).
  Photographs on Wikimedia Commons, matched by eye: "Top of Cape Byron Lighthouse" (the cove, the trachyte balustrade and
    its paired sunk panels, the catwalk, the glazing, the dome and ventilator), "Byron Bay Lighthouse Northern view" (the
    roof door's turrets, the turrets' rounded caps), "Cape Byron Lighthouse. - Flickr - Bernard Spragg" and "Lighthouse -
    Cape Byron" (the west front, the blue base course), "Aerial view of Cape Byron Lighthouse, Cape Byron State
    Conservation Area" (the whole from above).

What is measured and what is estimated
  Written on the drawing or published: the tower's widths, the gallery's inside width and balustrade thickness, the
    overall height (22 m; the model's vane stands higher), the lens's radius, the three tiers of glazing.
  Scaled from the drawing, to about 0.15 m: the annexe (42.9 by 21.7 ft, 13.08 by 6.60 m), the porch (9.7 ft wide, 7.0 ft
    out), the tower's centre 0.55 ft inside the east wall's face, the cornice (15.4 to 16.4 ft), the parapet (18.4 ft) and its
    merlons (19.9 ft), the turrets (3.4 ft across, corbelled out from 9.5 ft, caps to 21 ft), the windows, the roll moulding
    (42 ft), the gallery floor (48.2 ft; [HMP]'s 13.5 m to the balcony with the base course), the balustrade's top
    (51.5 ft), the cove's lip (23 ft across), the lantern (13.1 ft across; glazing from 55.8 to 65 ft; dome to 72.3 ft;
    ventilator to 73.5 ft) and the tower's windows and roof door.
  Estimated from photographs: every colour; the sixteen bays of the balustrade with two sunk panels each and of the glazing
    (counted on "Top of Cape Byron Lighthouse", where about half the round shows); the catwalk (0.5 m wide, its rail 1 m
    high); the vane (0.8 m); the turrets' caps, drawn as low pyramids where the built ones are rounded.
Simplified: the shaft's three widths are one even taper (5.45 m at the foot to 5.14 m under the roll); block joints are not
drawn; the sunk panels are dark squares; the catwalk's brackets, the lightning conductor, the downpipes, the date panel
and the steps are left out; the lens is a plain drum, lit at night; the panes are left open so that it shows.

The ground. The apron round the building (6 ft wide on the drawing) is drawn as a level terrace at FLOOR with its sides run
down to BASE, because the bake draws the ground on a 31 m grid, which makes this hilltop a pyramid falling about 3 m across
the building. So the terrace stands some 4 m proud on the seaward side, where the real ground is nearly level.
"""
import math
import numpy as np
from shapely.geometry import Point, box as rect
from shapely.ops import unary_union
from cities.sydney_landmarks import wind_outward
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS

FT = 0.3048
NAME = 'Cape Byron Lighthouse'
# ---- the frame: u north along the annexe, d east toward the sea, w up from FLOOR; the origin is the tower's centre.
# The middle of the east side of OpenStreetMap's rectangle, which bears 7.7 degrees; the tower's centre is 0.17 m inside it.
EAST_WALL_MID, SEAWARD = (153.6363675, -28.6385583), 97.7
FLOOR = 98.0     # m AHD: the apron. The elevation model has 98.7 here; the ground as the bake draws it peaks at 97.9 beside the porch
BASE = 90.0      # the terrace's sides run down to here (the drawn ground at its seaward edge is about 93.5)

# ---- plan (m)
EAST = 0.55 * FT                       # the annexe's east face, east of the tower's centre [DRG, scaled]
HALF, DEEP = 42.9 * FT / 2, 21.7 * FT  # the annexe: half its length, its depth [DRG, scaled; OSM 13.4 by 6.7]
WEST = EAST - DEEP
PORCH_HALF, PORCH_OUT = 9.7 * FT / 2, 7.0 * FT
APRON = 6 * FT                         # [DRG] "6'0""
R_FOOT, R_TOP = (11.875 + 6) * FT / 2, (11.875 + 5) * FT / 2   # the shaft: 17 ft 10 1/2 in and 16 ft 10 1/2 in across [DRG]
R_BAL_IN, BAL_T = 20.75 * FT / 2, 0.75 * FT                    # the balustrade's inside radius and thickness [DRG]
R_LIP = 23.0 * FT / 2                  # the cove's lip under the gallery [DRG, scaled]
R_LANTERN = 13.1 * FT / 2              # the lantern, outside [DRG, scaled; HMP 12 ft inside]
R_LENS = 0.92                          # [HMP] 920 mm focal radius

# ---- heights above FLOOR (m) [DRG, scaled, unless said]
BLUE = 0.75                            # the base course
CORNICE, CORNICE_TOP, PARAPET, MERLON = 15.4 * FT, 16.4 * FT, 18.4 * FT, 19.9 * FT
ROOF = 5.1
TURRET_FOOT, TURRET_TOP, TURRET_CAP, TURRET_R = 9.5 * FT, 19.5 * FT, 21.0 * FT, 0.56
ROLL, COVE, GALLERY, BAL_TOP = 42.0 * FT, 13.7, 48.2 * FT, 51.5 * FT
GLAZING, DOME_FOOT, DOME_TOP, VENT_TOP = 55.8 * FT, 65.0 * FT, 72.3 * FT, 73.5 * FT
BAYS = 16

WHITE = '#f3f2ec'          # painted concrete and iron
TRACHYTE = '#463e36'       # the balustrade: unpainted Bowral trachyte, weathered brown-grey
SUNK = '#231f1c'           # its sunk panels, in shadow
BLUE_C = '#2f5f9f'         # the base course
ROOF_C = '#a7a59d'         # the flat concrete roof and the gallery's floor
APRON_C = '#b8b4a8'        # the apron's concrete
CEDAR = '#6a3f27'          # the entrance door
PANE = '#27313b'           # window glass
MESH = '#c8c8c3'           # the catwalk's iron
LENS = '#dbe9dc'           # the lens, lit at night


def _wall():
    w = Wall(*EAST_WALL_MID, SEAWARD, FLOOR); return w.moved(d=-EAST)


def lathe(W, m, prof, n=48, loop=False):
    """A solid turned about the tower's axis from a profile of (radius, height); `loop` joins its last point to its first
    (a ring), otherwise its ends are capped."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = np.cos(a), np.sin(a)
    rings = [W.P(r * c, np.full(n, float(w)), r * s) for r, w in prof]
    for lo, hi in zip(rings, rings[1:] + (rings[:1] if loop else [])): m.loft(lo, hi)
    if not loop:
        for (r, _), ring in ((prof[0], rings[0]), (prof[-1], rings[-1])):
            if r > 0.05: m.cap(ring)


def rbox(W, m, az, r0, r1, hw, w0, w1):
    """A box at azimuth az (radians, from north toward the sea) from radius r0 to r1, hw either side, between two heights."""
    e, t = np.array([math.cos(az), math.sin(az)]), np.array([-math.sin(az), math.cos(az)])
    q = np.array([e * r0 - t * hw, e * r1 - t * hw, e * r1 + t * hw, e * r0 + t * hw])
    lo, hi = W.P(q[:, 0], w0, q[:, 1]), W.P(q[:, 0], w1, q[:, 1]); m.loft(lo, hi); m.cap(lo); m.cap(hi)


def octagon(u, d, r): return [(u + r * math.cos(math.radians(22.5 + 45 * k)), d + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def turret(W, p, u, d, r=TURRET_R, foot=TURRET_FOOT, top=TURRET_TOP, cap=TURRET_CAP):
    """An octagonal turret corbelled out of the wall, with a cap [DRG; the built caps are rounded]."""
    m = p(WHITE); W.prism(m, octagon(u, d, r * .45), foot - .5, foot, 1 / .45); W.prism(m, octagon(u, d, r), foot, top)
    W.prism(m, octagon(u, d, r + .09), top, top + .14); W.prism(m, octagon(u, d, r + .02), top + .14, cap, .25)


def plan():
    """The annexe and porch as one outline (u, d), and the apron round them and the tower."""
    house = unary_union([rect(-HALF, WEST, HALF, EAST), rect(-PORCH_HALF, WEST - PORCH_OUT, PORCH_HALF, WEST + .1)])
    apron = unary_union([house, Point(0, 0).buffer(R_FOOT, 24)]).buffer(APRON, 6)
    return house, apron


def ring_of(g): return [tuple(c) for c in np.asarray(g.exterior.coords)[:-1]]


def annexe(W, p):
    house, apron = plan(); white = p(WHITE)
    W.prism(white, ring_of(house), 0.0, ROOF)
    W.prism(p(BLUE_C), ring_of(house.buffer(.06, join_style=2)), 0.0, BLUE)
    W.prism(white, ring_of(house.buffer(.07, join_style=2)), CORNICE - .45, CORNICE - .33)       # the string under the frieze
    W.prism(white, ring_of(house.buffer(.24, join_style=2)), CORNICE, CORNICE_TOP)
    W.prism(p(ROOF_C, DARK), ring_of(house.buffer(-.3, join_style=2)), ROOF, ROOF + .08)
    # the parapet, edge by edge, with its merlons (0.57 m wide, 1.26 m apart)
    r = np.array(ring_of(house)); c = r.mean(0)
    for a, b in zip(r, np.roll(r, -1, axis=0)):
        L = float(np.linalg.norm(b - a)); e = (b - a) / L; n = np.array([-e[1], e[0]]); n = n if np.dot(n, c - (a + b) / 2) > 0 else -n
        W.prism(white, [tuple(a), tuple(b), tuple(b + n * .3), tuple(a + n * .3)], ROOF, PARAPET)
        k = max(1, int(round((L - 1.3) / 1.26)))
        for i in range(k):
            s = L / 2 + (i - (k - 1) / 2) * 1.26
            if L > 1.6: W.prism(white, [tuple(a + e * (s - .285)), tuple(a + e * (s + .285)), tuple(a + e * (s + .285) + n * .3), tuple(a + e * (s - .285) + n * .3)], PARAPET, MERLON)
    for u in (-HALF, HALF):
        for d in (WEST, EAST): turret(W, p, u, d)
    for u in (-PORCH_HALF, PORCH_HALF): turret(W, p, u, WEST - PORCH_OUT)
    # windows: one to each store room in the west and east fronts and in each end; a slit in each side of the porch
    g, sill, head, hw = p(PANE, GLASS), 5.6 * FT, 11.6 * FT, 0.43
    for u in (-(HALF - 7.35 * FT), HALF - 7.35 * FT):
        for d in (WEST, EAST): W.box(g, u - hw, u + hw, sill, head, d - .04, d + .04)
    for u in (-HALF, HALF): W.box(g, u - .04, u + .04, sill, head, (WEST + EAST) / 2 - hw, (WEST + EAST) / 2 + hw)
    for u in (-PORCH_HALF, PORCH_HALF): W.box(g, u - .04, u + .04, 1.5, 2.9, WEST - PORCH_OUT / 2 - .25, WEST - PORCH_OUT / 2 + .25)
    # the entrance: a cedar door under a glazed head
    d = WEST - PORCH_OUT
    W.box(p(CEDAR), -.6, .6, 0.0, 2.35, d - .04, d + .04); W.box(g, -.6, .6, 2.35, 2.85, d - .04, d + .04)
    # the door from the stair to the roof, in its block with two little turrets [DRG west elevation, the Northern view]
    W.box(white, -1.0, 1.0, ROOF, 7.55, -R_FOOT - 1.35, -R_FOOT + .6)
    W.box(p(SUNK, DARK), -.4, .4, ROOF + .65, 7.2, -R_FOOT - 1.39, -R_FOOT - 1.31)
    for u in (-1.0, 1.0): turret(W, p, u, -R_FOOT - 1.35, r=.3, foot=ROOF + .9, top=7.75, cap=8.3)


def tower(W, p):
    white = p(WHITE)
    cove = [(2.60 + .75 * (1 - math.cos(t)), COVE + .75 * math.sin(t)) for t in np.radians(np.linspace(0, 90, 7))]
    lathe(W, white, [(R_FOOT, 0), (R_TOP, ROLL - .2), (R_TOP + .13, ROLL - .2), (R_TOP + .13, ROLL + .05), (R_TOP, ROLL + .05),
                     (R_TOP, COVE - .15), (R_TOP + .09, COVE - .15), (R_TOP + .09, COVE), *cove, (R_LIP - .06, GALLERY - .25), (R_LIP - .06, GALLERY - .1)])
    # the gallery: its floor, and the trachyte balustrade with its base and coping, piers and sunk panels
    lathe(W, p(ROOF_C, DARK), [(.02, GALLERY - .1), (R_BAL_IN, GALLERY - .1), (R_BAL_IN, GALLERY), (.02, GALLERY)], loop=True)
    ro = R_BAL_IN + BAL_T; stone = p(TRACHYTE, DARK)
    lathe(W, stone, [(R_BAL_IN, GALLERY - .1), (R_LIP, GALLERY - .1), (R_LIP, GALLERY + .08), (ro, GALLERY + .08), (ro, BAL_TOP - .1), (ro + .05, BAL_TOP - .1), (ro + .05, BAL_TOP), (R_BAL_IN, BAL_TOP)], loop=True)
    step = 2 * math.pi / BAYS
    for k in range(BAYS):
        az = k * step; rbox(W, stone, az, ro - .02, ro + .06, .1, GALLERY + .08, BAL_TOP - .1)
        for s in (-.26, .26):
            a2 = az + step / 2 + s / ro
            rbox(W, p(SUNK, DARK), a2, ro - .02, ro + .02, .17, GALLERY + .42, GALLERY + .76)
            rbox(W, p(SUNK, DARK), a2, R_BAL_IN - .02, R_BAL_IN + .02, .17, GALLERY + .42, GALLERY + .76)
    # windows [DRG elevations]: two on the seaward side at staggered heights and slits below them, one high on the west
    g = p(PANE, GLASS)
    def window(az_deg, w0, w1, hw=.17):
        r = R_FOOT + (R_TOP - R_FOOT) * ((w0 + w1) / 2) / (ROLL - .2); rbox(W, g, math.radians(az_deg), r - .12, r + .04, hw, w0, w1)
    window(90 - 28, 30.2 * FT, 33.9 * FT); window(90 + 28, 24.9 * FT, 29.0 * FT); window(90 + 25, 7.9 * FT, 11.25 * FT); window(90 - 30, 5.6 * FT, 9.75 * FT)
    window(270, 35.4 * FT, 39.2 * FT, .22); window(8, 26.0 * FT, 29.5 * FT)


def lantern(W, p):
    white = p(WHITE); R = R_LANTERN
    lathe(W, white, [(R, GALLERY), (R, GLAZING - .1), (R + .08, GLAZING - .1), (R + .08, GLAZING), (R - .1, GLAZING)])       # the iron base
    # the catwalk at the foot of the glazing, and its rail (photographs)
    iron = p(MESH)
    lathe(W, iron, [(R, GLAZING - .2), (R + .5, GLAZING - .2), (R + .5, GLAZING - .12), (R, GLAZING - .12)], loop=True)
    for w in (GLAZING + .35, GLAZING + .8): lathe(W, iron, [(R + .42, w), (R + .5, w), (R + .5, w + .08), (R + .42, w + .08)], n=32, loop=True)
    for k in range(BAYS): rbox(W, iron, (k + .5) * 2 * math.pi / BAYS, R + .42, R + .5, .04, GLAZING - .12, GLAZING + .88)
    # the glazing's bars: sixteen uprights and three tiers [HMP]; the panes are left open and the lens stands within
    for k in range(BAYS): rbox(W, white, k * 2 * math.pi / BAYS, R - .1, R, .05, GLAZING, DOME_FOOT)
    for t in (1, 2):
        w = GLAZING + (DOME_FOOT - GLAZING) * t / 3; lathe(W, white, [(R - .1, w - .04), (R, w - .04), (R, w + .04), (R - .1, w + .04)], loop=True)
    lathe(W, p(LENS, LIT), [(R_LENS, GLAZING + .35), (R_LENS, DOME_FOOT - .3)], n=24)
    lathe(W, p(SUNK, DARK), [(.45, GLAZING), (.45, GLAZING + .35)], n=16)                                                      # its pedestal
    # the cornice and gutter, the copper dome, the drum ventilator and the vane
    h = DOME_TOP - (DOME_FOOT + .35); t1 = math.acos(.72 / (R + .05))
    dome = [((R + .05) * math.cos(t), DOME_FOOT + .35 + h * math.sin(t) / math.sin(t1)) for t in np.linspace(0, t1, 8)]
    lathe(W, white, [(R - .1, DOME_FOOT), (R + .18, DOME_FOOT), (R + .18, DOME_FOOT + .2), (R + .05, DOME_FOOT + .35), *dome[1:],
                     (.72, VENT_TOP - .2), (.8, VENT_TOP - .2), (.8, VENT_TOP - .14), (.45, VENT_TOP), (.03, VENT_TOP + .05)])
    W.box(iron, -.04, .04, VENT_TOP, VENT_TOP + .8, -.04, .04); W.box(iron, -.5, .5, VENT_TOP + .55, VENT_TOP + .63, -.04, .04); W.box(iron, -.04, .04, VENT_TOP + .55, VENT_TOP + .63, -.5, .5)


def terrace(W, p):
    """The apron as a terrace down to BASE. It bears no name, so the lighthouse's height and ground are its own."""
    W.prism(p(APRON_C, DARK), ring_of(plan()[1].simplify(.05)), BASE - FLOOR, 0.0)


def byron_lighthouse():
    W, p, t = _wall(), Paint(), Paint(); annexe(W, p); tower(W, p); lantern(W, p); terrace(W, t)
    return [(n, k, v, wind_outward(v, f), *rest) for n, k, v, f, *rest in p.models(NAME) + t.models('')]
