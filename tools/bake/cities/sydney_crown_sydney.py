"""Crown Sydney (One Barangaroo), 1 Barangaroo Avenue (WilkinsonEyre, 2016-20): the tower, its hotel wing and the podium,
hand-built as painted pieces (cities/painted.py).

What it is, from the outside: the tallest building in Sydney, 271 m to its crown and 75 storeys (71 above ground), on the
waterfront at the north end of Barangaroo. A glass tower whose plan is three overlapping petals, each petal's edge standing
proud of the next in a seam where balconies are stacked; the plan turns about 60 degrees from the podium to the top and
narrows like a bullet, so the seams run up the tower in long dark spirals with the fine silver floor lines across them. At the
top the petals' glass rises past the roof as an open crown, each petal in a rounded arch curling in at its top, with clefts
between them, the highest with the gilt Crown logo. On the tower's south-east side a lower wing, the hotel ("one petal tailing off and spreading out", the assessment report),
rises to RL 105.6 with a pointed plan, its walls swelling a little as they rise like a vase, a regular grid of glass with
vertical fins, a glass parapet and a second logo. Under both, a four-storey podium fills the block: terraces round glass walls,
veiled on the harbour and the Watermans Cove fronts by white wavering fins; its top storey set back behind a planted terrace;
pools on its roof. At the north-west the tower comes down to the ground past the podium in a glazed wedge; elsewhere it rises
out of the podium's roof and the hotel wing.

Sources
  OpenStreetMap (fetched 2026-12): the podium's footprint, way 581013658 ("Crown Sydney Hotel Resort", PODIUM), and two
    building:parts on it, 786410713 (the tower, 271 m, 75 levels) and 786410714 (the hotel, 110 m), both tagged by their
    mappers as traced roughly; they are not used for the plan, which is taken from the drawings below.
  NSW 5 m elevation model (identify at points): the promenade and Barangaroo Avenue round the podium at 2.16 to 2.86 m AHD.
  NSW Department of Planning and Environment, "Assessment Report: Crown Sydney Hotel Resort, Barangaroo South (SSD 6957)",
    March 2016, from the Major Projects portal (the document OpenStreetMap's source:height cites): table 6, the podium's roof RL
    39.61, the hotel wing's ("mid-rise tower") RL 105.60, the tower RL 275 (271.1 m above ground), the podium 120 by 51.2 m;
    figure 10, the ground floor at RL 3.7; figure 12, the site plan, which with the OpenStreetMap podium fixes how the drawings
    are turned (PAGE_LEFT); figure 31, level 34's floor plan at RL 137.4 (traced: P34); figure 32, a hotel floor (traced: PH);
    the text: a central core with columns that turn with the twist, three facade types (recessed balconies, a triangulated
    skin where the curvature is greatest, a rectilinear grid with glass fins on the hotel), the tower coming to ground at the
    north end of the west front as a curved glazed wedge, the porte-cochere about 8 m high.
  WilkinsonEyre's project page: three petals that twist and rise together, "a 60-degree twist in the outer skin", helical
    perimeter columns, a four-storey podium with terraces veiled in marble sections. Wikipedia: 271.3 m, 75 floors (71 above
    ground), levels 6-32 hotel, 33-69 residential and villas, the observation level at about 250 m.
  NSW orthophoto (NSW_Imagery) and Esri World Imagery: the crown's ring (ANCHOR), the hotel roof's point (HOTEL_TIP), the
    blue strip along the hotel's south-west foot, the pools, planting, plant and blue roof on the podium.
  Photographs on Wikimedia Commons, matched by eye: "Crown Sydney" (from the west-south-west, across the water), "Sydney Crown
    Sydney seen from the observatory" (north-east), "Crown Sydney from Millers Point, NSW, May 2021, 02" (north), "Crown Sydney
    from Barangaroo Wharf 2025" and "Crown Sydney at Barangaroo" (the podium and hotel from the south-west), "Crown Sydney
    Barangaroo", "Crown Sydney, Barangaroo", "View of Barangaroo - Crown Sydney", "Crown Sydney - November 2020", "Crown Hotel
    Barangaroo Sydney 08" (the porte-cochere), "Looking towards Barangaroo at night".

What is measured and what is read off photographs
  Published: every RL above (ground floor, podium, hotel roof, level 34, the highest tip), the twist's 60 degrees, the storey
    count. Level 34's plan and the hotel floor are traced from the drawings, scaled by their 8 m dimension arrows and the
    photographs (PX34, PXH); the tower's floor to floor (3.37 m) is level 34's RL less the podium's over 29 storeys.
  Fitted: how the drawings are turned and which way the twist runs; settled as follows.
    The tower (level 34) is turned as the site plan is, 352.4 degrees (PAGE_LEFT): that plan is fitted to the OpenStreetMap
    podium at three corners, and the floor plans carry the same north arrow. Turned 332.4 instead, the tower's widths in the
    three photographs fit no twist better than 3 m RMS.
    The twist turns clockwise (seen from above) as it rises. Three things decided it against the other sense, which fits the
    widths a little better (2.0 m RMS against 2.75): the balconies' spirals climb clockwise in the photographs from the north,
    north-east and west-south-west; turned clockwise the petal whose tip is the north-west lobe of level 34 comes down at
    the podium at a bearing of 290 degrees from the tower's middle, where figure 12 draws the tower's envelope coming to ground
    past the west front (287 degrees), where turned anticlockwise it would come down to the north (342); and drawn over the
    NSW orthophoto, which looks nearly straight down here, the clockwise plans from RL 45 to 137 lie on the tower's body, their
    south-west face along the blue strip at its foot, where the anticlockwise ones spill 5 to 8 m over the podium's terraces.
    The scale at each height (TAPER) is the best fit to the three photographs' widths with that twist.
    The hotel floor (figure 32) is turned 20 degrees from the site plan (HOTEL_PAGE_LEFT = 332.4): only so does its point
    fall on the hotel roof's point in the orthophoto and its south-west face along the blue strip; turned 352.4 its head
    would stand past the podium's north edge, which nothing in the orthophoto or the photographs shows. The drawing must be
    on a grid of its own; the 20 degrees is not explained by anything published.
    The tower's centroid stands south-east of the crown's at its foot (AXIS), clear of the podium roof's north terraces.
  Read off photographs: the crown's lower tips (RL 270 and 271) and its clefts (RL 264.6; RL 267.5 in the photograph from the
    west-south-west), the arch of each petal and its curl over the top, the hotel's twenty storeys, its swell and 4 m parapet,
    the podium's four storeys and its set-back top storey.
Simplified, for about 18,000 triangles in nine pieces: a glass ring every third storey and a floor line every third storey
(the real lines are every storey); the triangulated glass, mullions and spandrels; the balconies a dark strip in each seam;
the twist taken as even from the podium to the roof; the petals' plan kept the same at every height, only turned and scaled
(the real plan changes, the third petal spreading into the hotel below its roof: here, up to the hotel roof, the tower's plan
is drawn back onto the hotel floor except at the north-west wedge); the veil's fins plain and sparser than built, leaning by a
rule; the porte-cochere, entrances, balustrades, the terraces' trees, the podium roof's planting and plant, and the glazed
south-east corner's diagonal grid left out; each logo one gilt plate in the outline of a crown.
Levels of detail (tools/bake/lod.py): the floor lines are short closed lengths and the seams short narrow solids, so that the
far level drops them rather than crumpling them; the podium's glass is drawn lighter than it looks close to, toward the grey
its white veil and dark glass average to from a distance, since the far level drops the veil.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.sydney_landmarks import Mesh

# ---- where it stands
ANCHOR = (151.2009916, -33.8620588)     # the tower's plan centroid at level 34; the model's frame is metres east (x) and north (y) of it
# the podium: OpenStreetMap way 581013658 ("Crown Sydney Hotel Resort"), (lon, lat), the waterfront promenade to the west
PODIUM = [(151.2007154, -33.8618148), (151.2007229, -33.8618641), (151.2007322, -33.8619022), (151.2007444, -33.8619373), (151.2007744, -33.8620052),
          (151.2007662, -33.8620261), (151.2007808, -33.8620443), (151.2008178, -33.8620698), (151.2008508, -33.862081), (151.20084, -33.8621504),
          (151.2007747, -33.8621525), (151.2007715, -33.8622215), (151.2007736, -33.8622919), (151.2007811, -33.8623677), (151.2008008, -33.8624671),
          (151.2008424, -33.8624523), (151.2008606, -33.8624769), (151.2008837, -33.862508), (151.200815, -33.8625636), (151.2008198, -33.8627139),
          (151.2008361, -33.8628057), (151.2008589, -33.862893), (151.2008874, -33.8629086), (151.2008856, -33.8629317), (151.2009588, -33.8629545),
          (151.2010301, -33.8629739), (151.2011147, -33.8629866), (151.2012397, -33.8629892), (151.2013003, -33.8630247), (151.2013957, -33.8630703),
          (151.2013963, -33.8629754), (151.2013854, -33.8628994), (151.2013968, -33.8628982), (151.2013976, -33.8628508), (151.2013856, -33.8626642),
          (151.2013869, -33.8626057), (151.2013812, -33.8624723), (151.2013884, -33.8624083), (151.2013645, -33.8622466), (151.2013683, -33.8621172),
          (151.2013624, -33.8620399), (151.2013539, -33.86199), (151.2013409, -33.8619411), (151.2013065, -33.8619347), (151.2012511, -33.8619379),
          (151.2012056, -33.8619502), (151.201177, -33.8619206), (151.2011611, -33.8619097), (151.2011321, -33.8618898), (151.2010997, -33.8618658),
          (151.2010212, -33.8618347), (151.2009788, -33.8618243), (151.2009018, -33.8618108), (151.2008462, -33.8617933), (151.2007702, -33.8617734),
          (151.2007122, -33.8617635)]

# ---- heights, m AHD
ZG = 3.7                # ground floor (SSD 6957 ground floor plan: lobby "RL +3.7m"); the promenade and Barangaroo Avenue are 2.2 to 2.9
ZB = 0.5                # every wall goes down to here, 1.7 m below the lowest ground round the podium (NSW 5 m elevation model: 2.16)
PODIUM_LEVELS = [ZG, 12.7, 21.7, 30.7]      # four storeys (DAP: "a curvilinear four storey podium"), split evenly to its roof
Z_PODIUM = 39.6         # podium roof, RL 39.61 (SSD 6957 assessment report, table 6)
Z_HOTEL = 105.6         # roof of the hotel wing ("mid-rise tower"), RL 105.60 (table 6)
Z_L34 = 137.4           # level 34 (the typical floor plan in the assessment report, figure 31, "RL +137.4m")
FTF = (Z_L34 - Z_PODIUM) / 29               # 3.372 m floor to floor in the tower, level 5 on the podium's roof to level 34
TOWER_FLOORS = [Z_PODIUM + k * FTF for k in range(67)]  # levels 5 to 71: 71 storeys above ground (Wikipedia, the assessment report)
Z_ROOF = TOWER_FLOORS[-1] + 3.4             # the tower's roof (levels 70-71 are plant)
Z_CROWN = Z_ROOF - 3.0                      # the crown's glass stands free of the floors from here: the roof inside it is drawn here
Z_CLEFT = Z_ROOF - 1.0                      # the bottom of the clefts between the petals' tips (photograph from the west-south-west: RL 267.5 there)
HOTEL_FLOORS = [Z_PODIUM + k * 3.3 for k in range(20)]  # the hotel wing: twenty storeys to its roof (counted off photographs)
# the tops of the crown's three petals, named for the petals' colours in figure 31: RL 275 the highest (table 6), its top at
# the south-west, right of the cleft from the west-south-west and highest from the north; the others off the same photographs
Z_TIPS = dict(yellow=275.0, green=271.0, purple=270.0)
ARCH = (0.6, 1.2)        # the shape of each petal's arch: how far along it peaks (s ** a = 1/2), how round its top (sin ** b)
CURL = 0.025            # the petals' tips curl in over the top, like fingertips: this much of their radius for each metre above the roof

# ---- the tower's plan: level 34 as drawn (assessment report, figure 31), its floor glass line traced in the drawing's pixels
# (a render at 6 px a point), clockwise on the page. Named corners are the seams, where one petal's edge stands proud of the
# next with balconies in the recess between, and the tips of the petals; the runs between them are smooth curves.
P34 = [(460, 1450, 'lobe'), (450, 1420), (465, 1360), (495, 1320), (535, 1293, 'c'), (650, 1200, 'c'), (650, 1060, 'c'), (515, 1055, 'c'),
       (495, 1000), (515, 900), (555, 800), (590, 700), (630, 600), (665, 530, 'green'), (740, 580, 'c'), (860, 410, 'c'), (800, 350, 'c'),
       (860, 260), (950, 170), (1050, 105), (1150, 60), (1265, 35, 'purple'), (1410, 150, 'c'), (1420, 300, 'c'), (1625, 300, 'c'), (1630, 180, 'c'),
       (1700, 200), (1800, 235), (1900, 280), (1945, 300), (2000, 330), (2100, 390), (2170, 460), (2220, 520), (2305, 620), (2360, 700),
       (2400, 780), (2440, 880), (2460, 950), (2480, 1000), (2500, 1100, 'c'), (2460, 1160), (2400, 1200), (2300, 1245), (2200, 1290),
       (2100, 1325), (2000, 1350), (1900, 1355), (1800, 1345), (1700, 1320), (1620, 1290, 'yellow'), (1245, 1290, 'c'), (1200, 1360),
       (1100, 1430), (1000, 1465), (850, 1500), (700, 1510), (550, 1490)]
PX34 = 38.7             # drawing pixels a metre: the plan's 8 m dimension arrows (about 310 px), and its width 53 m, which is what
                        # the photographs give at level 34 (51 to 53 m from the west-south-west, 44 m from the north)
# the balconies stacked in the seams (the brown rooms in figure 31), as chords of the plan: they run up the tower in spirals
SEAMS = [((650, 1200), (650, 1060)), ((740, 580), (860, 410)), ((1420, 300), (1625, 300)), ((2090, 470), (2300, 700))]
# the hotel wing's plan: a hotel floor as drawn (figure 32), the same way; its head is the tower's, its point the hotel's
PH = [(330, 75), (470, 90), (590, 125), (610, 100), (800, 65), (1000, 45), (1200, 40), (1400, 50), (1600, 80), (1800, 125), (2000, 180),
      (2200, 250), (2420, 390), (2250, 560), (2100, 690), (1900, 810), (1700, 880), (1500, 920), (1300, 950), (1100, 955), (900, 945),
      (700, 925), (640, 950), (600, 1080), (560, 1200), (500, 1300), (400, 1335), (260, 1320), (190, 1290), (230, 1140), (120, 1000),
      (80, 900), (65, 700), (80, 500), (140, 350), (230, 230)]
PXH = 34.0              # drawing pixels a metre: its point lands on the hotel roof's point in the orthophoto, its rooms 5.1 m wide
HOTEL_TIP = (34.0, -43.5)   # the point of the hotel wing's roof (NSW orthophoto), metres from ANCHOR
CUT = 1.5
WEDGE = 16.0            # the north-west wedge: the tower's plan at the podium's roof within this many metres of the petal's tip
LOGOS = (('yellow', 7.0), ('green', 6.0))   # the logos' petals and widths (photographs from the west-south-west and north-east)
LOGO_AT = 6             # points round the ring from the petal's end to its logo
VEIL_STEP = 3.2         # the veil's fins, metres apart along the front (photographs: 2.4 m; drawn sparser)
GLAZED = (14.0, -55.0)  # the podium's south-east block, east of x and south of y (metres from ANCHOR), is glazed without the veil
# How the drawings are turned to the site: the bearing of their page-left (where their north arrows point). Level 34 as the
# site plan (figure 12, fitted to the OpenStreetMap podium); the hotel floor 20 degrees further, to fit the orthophoto (see the
# module's docstring for the evidence).
PAGE_LEFT = 352.4
HOTEL_PAGE_LEFT = 332.4

# ---- the twist and the taper
TWIST = 60.0            # degrees, clockwise seen from above as it rises, podium to roof (WilkinsonEyre: "a 60-degree twist in the
                        # outer skin"); its sense from the photographs, figure 12 and the orthophoto (see the docstring)
# the plan's scale by height (m AHD, scale), level 34 = 1, fitted to the tower's widths in three photographs, each scaled by the
# tip's height: from the west-south-west (Commons "Crown Sydney": 56, 50, 39.5, 29.6 and 24.6 m at RL 105, 151, 198, 244, 267),
# from the north ("Crown Sydney from Millers Point, NSW, May 2021, 02": 44.6, 40, 34, 27.5, 23.8 m at RL 108, 153, 198, 242, 264)
# and from the north-east ("Sydney Crown Sydney seen from the observatory": 52, 50, 45.7, 36, 25 m at RL 131, 168, 205, 242, 267)
TAPER = [(ZB, 0.97), (Z_PODIUM, 1.0), (75.0, 1.03), (110.0, 1.027), (150.0, 0.986), (200.0, 0.877), (242.0, 0.717), (265.0, 0.584), (280.0, 0.56)]
# the plan's centroid by height (m AHD, metres east and north of ANCHOR): the crown's ring sits on ANCHOR in the orthophoto,
# which looks nearly straight down here; the lower floors stand to the south-east of it, clear of the podium roof's north
# terraces and with their south-west face along the long blue strip at their foot, both of which show in the orthophoto
AXIS = [(ZB, 8.0, -3.0), (Z_HOTEL, 7.0, -2.5), (Z_L34, 4.5, -1.5), (Z_ROOF, 0.0, 0.0)]
# the hotel wing swells as it rises, like a vase, and is cut off flat (the same photograph: its point 3 m further out at the top)
HOTEL_TAPER = [(Z_PODIUM, 0.95), (60.0, 0.98), (80.0, 1.0), (Z_HOTEL + 4, 1.0)]

# ---- colours, matched by eye to daylight photographs: nine pieces
GLASS_SKIN = '#5d7998'      # the tower and the hotel wing: silver-blue glass, sky in it
FLOOR_LINE = '#b3bfc9'      # slab edges and spandrels: the fine silver floor lines
SEAM = '#28313b'            # the balconies' recesses, in shadow
PODIUM_GLASS = '#6d7882'    # the podium's glass behind its terraces, lightened toward the white veil it averages to at a distance
SLAB = '#7d848a'            # the terraces' slab edges, grey; the tower's roof inside its crown
VEIL = '#ebe8e1'            # the podium's veil: white fins, marble-clad (WilkinsonEyre: "a veil of marble sections")
DECK = '#d8d3c9'            # the podium's and the hotel's roofs: pale stone and pale roofing (orthophoto)
POOL = '#4f9cc4'            # the pools and the blue roof on the podium
GOLD = '#e0b85c'            # the Crown logos, lit at night


def interp(table, z):
    return float(np.interp(z, *zip(*table)))


def page_axes(left=None):
    """Unit vectors (east, north) of a drawing's page-right and page-up, its page-left at bearing `left`."""
    left = PAGE_LEFT if left is None else left; r, u = math.radians(left + 180), math.radians(left + 90)
    return np.array([math.sin(r), math.cos(r)]), np.array([math.sin(u), math.cos(u)])


def catmull(P, k):
    """k points on the Catmull-Rom curve through P (an open run), from its first point to its last."""
    P = np.asarray(P, 'f8')
    if len(P) < 3: return np.array([P[0] + (P[-1] - P[0]) * t for t in np.linspace(0, 1, k)])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for t in np.linspace(0, len(P) - 1, k):
        i = min(int(t), len(P) - 2); s = t - i; p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        out.append(.5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (3 * p1 - p0 - 3 * p2 + p3) * s ** 3))
    return np.array(out)


def outline(traced, n):
    """A closed traced outline as n points, smooth between its corners and sharp at them, spaced evenly by length. Returns the
    points and, for each, the name of the corner it is (or None)."""
    pts = np.array([p[:2] for p in traced], 'f8'); names = [p[2] if len(p) > 2 else None for p in traced]
    cs = [i for i, nm in enumerate(names) if nm]
    runs = [list(range(a, (b if b > a else b + len(pts)) + 1)) for a, b in zip(cs, cs[1:] + cs[:1])]
    curves = [catmull(pts[[i % len(pts) for i in r]], 200) for r in runs]
    lens = [np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c in curves]
    straight = np.array([len(r) == 2 for r in runs]); lens = np.array(lens)
    ks = np.maximum(1, np.round(lens / sum(lens) * n).astype(int)); ks[straight] = 1
    while ks.sum() > n: ks[np.argmax(np.where(straight, 0, ks))] -= 1
    while ks.sum() < n: ks[np.argmax(np.where(straight, 0, lens / ks))] += 1
    out, tags = [], []
    for c, k, a in zip(curves, ks, cs):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        for j, s in enumerate(np.linspace(0, d[-1], k + 1)[:-1]):
            out.append([np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1])]); tags.append(names[a] if j == 0 else None)
    return np.array(out), tags


def tower_xy(px, z):
    """Points of the level 34 drawing (pixels) carried to height z: scaled by the taper, turned by the twist about the plan's
    centroid, and leaned; metres from ANCHOR."""
    ER, EU = page_axes(); c = np.asarray(Polygon([p[:2] for p in P34]).centroid.coords[0])
    d = (np.asarray(px, 'f8') - c) / PX34; q = d[:, :1] * ER - d[:, 1:] * EU          # page y runs down
    t = math.radians(TWIST * (max(z, Z_PODIUM) - Z_L34) / (Z_ROOF - Z_PODIUM))   # held below the podium's roof
    R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])         # clockwise seen from above
    a = np.array([np.interp(z, [r[0] for r in AXIS], [r[k] for r in AXIS]) for k in (1, 2)])
    return (q @ R.T) * interp(TAPER, z) + a


def hotel_plan():
    """The hotel wing's plan in metres from ANCHOR, cut back inside the tower (the tower at the hotel's middle height, 1.5 m
    in), and its centroid, about which it swells."""
    ER, EU = page_axes(HOTEL_PAGE_LEFT); d = (np.asarray(PH, 'f8') - PH[12]) / PXH
    fish = Polygon(d[:, :1] * ER - d[:, 1:] * EU + np.array(HOTEL_TIP))
    tw = Polygon(tower_ring(160, 72.0)[0]).buffer(-CUT)
    wing = fish.difference(tw); wing = max(getattr(wing, 'geoms', [wing]), key=lambda g: g.area).simplify(0.05)
    return wing, np.asarray(fish.centroid.coords[0])


def ccw(r):
    return r if Polygon(r).exterior.is_ccw else r[::-1]


def solid(m, rings):
    """A closed solid lofted through rings of 3D points (each anticlockwise seen from above, all the same count), capped at
    both ends; wound outward."""
    import mapbox_earcut as earcut
    rings = [np.array(r, 'f8') for r in rings]
    for r in rings:                                     # a point in line with its neighbours stands 5 mm out, so that no
        a, b = np.roll(r, 1, 0) - r, np.roll(r, -1, 0) - r   # cap triangle is of zero area
        flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) < 1e-4
        if flat.any(): r[flat, :2] += normals(r[:, :2])[flat] * .005
    for lo, hi in zip(rings, rings[1:]): m.loft(lo, hi)
    for r, up in ((rings[0], False), (rings[-1], True)):
        r = np.asarray(r, 'f8'); t = earcut.triangulate_float64(r[:, :2], np.array([len(r)], 'u4')).reshape(-1, 3)
        e = r[t][:, :, :2]; a = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])
        t = np.where(((a > 0) == up)[:, None], t, t[:, ::-1]); m.add(r, t)


def normals(xy):
    """Outward unit normals of an anticlockwise ring, at its points."""
    t = np.roll(xy, -1, 0) - np.roll(xy, 1, 0); n = np.column_stack([t[:, 1], -t[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def band(m, xy, z, out=0.18, h=0.5, back=0.08, arc=4):
    """A floor line round an anticlockwise ring of plan points xy at height z: of triangular section, its apex `out` proud of
    the ring and its back `back` inside it, in closed lengths of `arc` points (about 8 to 12 m). Kept short and slight, the
    lengths drop out of the far level of detail (tools/bake/lod.py) instead of crumpling there."""
    n = normals(xy); k = len(xy)
    A = np.column_stack([xy + n * out, np.full(k, z)]); B = np.column_stack([xy - n * back, np.full(k, z + h / 2)]); C = np.column_stack([xy - n * back, np.full(k, z - h / 2)])
    for a in range(0, k, arc):
        i = np.arange(a, min(a + arc, k - 1) + 1) % k
        if len(i) < 2: continue
        for p, q in ((C, A), (A, B), (B, C)): m.loft(p[i], q[i], closed=False)
        m.add([C[i[0]], A[i[0]], B[i[0]]], [[0, 1, 2]]); m.add([C[i[-1]], A[i[-1]], B[i[-1]]], [[0, 2, 1]])   # the ends, wound to close the lofts


def shell(m, xy, z0, ztop, th=0.35, curl=0.0):
    """A screen of thickness th standing on an anticlockwise ring xy from z0 up to ztop (one height for each point), its top
    drawn in toward the ring's middle by `curl` of its radius for each metre of its height."""
    n = normals(xy); k = len(xy); I = xy - n * th; c = xy.mean(0); f = (1 - curl * (np.asarray(ztop) - z0))[:, None]
    O0, O1 = np.column_stack([xy, np.full(k, z0)]), np.column_stack([c + (xy - c) * f, ztop])
    I1, I0 = np.column_stack([c + (I - c) * f, ztop]), np.column_stack([I, np.full(k, z0)])
    m.loft(O0, O1); m.loft(O1, I1); m.loft(I1, I0); m.loft(I0, O0)


def plan_prism(m, xy, z0, z1):
    xy = ccw(np.asarray(xy, 'f8')); k = len(xy); solid(m, [np.column_stack([xy, np.full(k, z0)]), np.column_stack([xy, np.full(k, z1)])])


def lwall(x, y, N, z=0.0):
    """A Wall (cities/painted.py) at (x, y) in the model's frame, facing N (a unit (x, y) vector), w above z."""
    o = Wall.__new__(Wall); o.O = np.array([x, y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


# ------------------------------------------------------------------ the tower
N_GLASS, N_LINE = 84, 44        # points round the glass and round each floor line (about 2 m apart at level 34; the
                                # notches' corners are kept, the straight runs between them get no points of their own)
EVERY = 3                       # a glass ring and a floor line every third storey


def tower_ring(n, z):
    """The tower's plan at height z as n points, anticlockwise seen from above, and the corner names. Up to the hotel's roof
    the tower is the head of the hotel floor (figure 32): what of it would stand out past the hotel floor is drawn back onto
    the hotel's faces, all but the north-west petal, which runs on down to the ground (photographs: from the west-south-west
    the hotel's face hides the tower's foot from 31 m right of its edge; from the north the hotel stands 18 m clear of it)."""
    px, tags = outline(P34, n); xy = tower_xy(px[::-1], z); tags = tags[::-1]
    if z <= Z_HOTEL + .1:
        f, a, b = fish(); keep = np.linalg.norm(xy - xy[tags.index('lobe')], axis=1) < WEDGE + 4
        c = np.asarray(f.centroid.coords[0]); g = f.buffer(-.3)
        for j, i in enumerate(np.nonzero(~keep)[0]):
            if not f.contains(Point(xy[i])):                 # along the line toward the floor's middle, to its face,
                hit = LineString([xy[i], c]).intersection(g.exterior)
                pts = [np.asarray(q.coords[0]) for q in getattr(hit, 'geoms', [hit]) if not q.is_empty]
                if pts:                                      # every other point 2 cm further in, so none lie in a line
                    q = min(pts, key=lambda q: np.linalg.norm(q - xy[i])); xy[i] = q + (c - q) / np.linalg.norm(c - q) * .02 * (j % 2)
    return xy, tags


def fish():
    """The hotel floor (figure 32) in metres from ANCHOR, and the ends of the chord along its south-west face."""
    ER, EU = page_axes(HOTEL_PAGE_LEFT); d = (np.asarray(PH, 'f8') - PH[12]) / PXH
    xy = d[:, :1] * ER - d[:, 1:] * EU + np.array(HOTEL_TIP)
    return Polygon(xy), xy[22], xy[12]


def crown_heights(tags, z0):
    """The top edge of the crown at each point of a ring: over each petal a rounded arch, from the seam where it starts up
    to its top and down again into the cleft at the next seam."""
    ends = [i for i, t in enumerate(tags) if t in Z_TIPS]; k = len(tags); h = np.empty(k)
    for a, b in zip(ends, ends[1:] + [ends[0] + k]):  # the ring runs backward along the drawing: a petal from its end on
        idx = np.arange(a, b) % k; s = np.linspace(0, 1, len(idx) + 1)[:-1] + .5 / len(idx)
        h[idx] = z0 + (Z_TIPS[tags[a]] - z0) * np.sin(np.pi * s ** ARCH[0]) ** ARCH[1]
    return h


def tower(C):
    zs = sorted({Z_PODIUM - 1.0, *[z for z in TOWER_FLOORS[EVERY::EVERY] if z < Z_CROWN - 1], Z_HOTEL, Z_HOTEL + .6, Z_CROWN})
    solid(C['glass'], [np.column_stack([tower_ring(N_GLASS, z)[0], np.full(N_GLASS, z)]) for z in zs])
    for z in TOWER_FLOORS[EVERY::EVERY]:
        if abs(z - Z_HOTEL) > 1.5 and z < Z_CROWN - 1: band(C['line'], tower_ring(N_LINE, z)[0], z, .22, .6)
    # the wedge at the north-west where the tower comes to the ground (assessment report: "at the northern end of the western
    # facade, the tower 'comes to ground' in the form of a curved, glazed wedge"); elsewhere it rises out of the podium's roof
    xy, tags = tower_ring(N_GLASS, Z_PODIUM)
    w = Polygon(xy).intersection(Point(xy[tags.index('lobe')]).buffer(WEDGE)).simplify(.2)
    plan_prism(C['glass'], np.asarray(w.exterior.coords)[:-1], ZB, Z_PODIUM - .5)
    # the balconies: a dark strip on each seam's chord, a little proud of the glass, turning with the tower
    # (each storey-group its own short solid: the far level of detail drops them rather than crumpling a long twisted one)
    for a, b in SEAMS:
        rings = []
        for z in [Z_HOTEL + 1] + [z for z in TOWER_FLOORS[EVERY::EVERY] if Z_HOTEL + 2 < z < Z_CROWN - 1] + [Z_CROWN - .5]:
            p = tower_xy(np.array([a, b], 'f8'), z); t = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); n = np.array([t[1], -t[0]])
            e = np.linspace(0, 1, int(np.linalg.norm(p[1] - p[0]) // 3.4) + 2)        # in widths under 3.4 m, for the same reason
            rings.append([np.column_stack([ccw(np.array([p0 - n * 1.2, p1 - n * 1.2, p1 + n * .15, p0 + n * .15])), np.full(4, z)])
                          for p0, p1 in zip(p[0] + np.outer(e[:-1], p[1] - p[0]), p[0] + np.outer(e[1:], p[1] - p[0]))])
        for lo, hi in zip(rings, rings[1:]):
            for l, h in zip(lo, hi): solid(C['seam'], [l, h])
    # the crown: the petals' glass rises past the roof, each in a rounded arch curling in at its top, clefts between; the roof
    xy, tags = tower_ring(N_GLASS, Z_CROWN); c = xy.mean(0)
    ztop = crown_heights(tags, Z_CLEFT); shell(C['glass'], xy, Z_CROWN - .5, ztop, .4, CURL)
    plan_prism(C['slab'], c + (xy - c) * .97, Z_CROWN - .3, Z_CROWN + .3)
    # the logos: a gilt plate high on the highest petal, facing out, and one on the petal opposite it
    for name, w in LOGOS:
        i = tags.index(name); j = (i + LOGO_AT) % len(xy); n = normals(xy)[j]; z = ztop[j] - 6.5
        f = 1 - CURL * (z + 2.5 - Z_CROWN + .5); logo(C['gold'], c + (xy[j] - c) * f + n * .12, n, z, w)


def logo(m, p, n, z, w):
    """The Crown logo as one gilt plate, w wide, on a face whose outward normal is n, standing at p (x, y) with its base at
    z: a band under a crown of three points, which at a distance is what its fan of gilt balls reads as."""
    W = lwall(p[0], p[1], n, z); h = w * .75
    W.relief(m, Polygon([(-w * .3, 0), (w * .3, 0), (w * .5, h * .8), (w * .25, h * .55), (0, h), (-w * .25, h * .55), (-w * .5, h * .8)]), .3, 0)


# ------------------------------------------------------------------ the hotel wing
def hotel(C):
    wing, c = hotel_plan(); xy0 = ccw(np.asarray(wing.simplify(.3).exterior.coords)[:-1])
    def at(z): return c + (xy0 - c) * interp(HOTEL_TAPER, z)
    zs = sorted({Z_PODIUM - 1.0, *HOTEL_FLOORS[EVERY::EVERY], Z_HOTEL})
    solid(C['glass'], [np.column_stack([at(z), np.full(len(xy0), z)]) for z in zs])
    for z in HOTEL_FLOORS[EVERY::EVERY]: band(C['line'], at(z), z, .2, .5)
    # the parapet: a glass screen 4 m high round the roof (photographs from the south-west), a deep band under it
    band(C['line'], at(Z_HOTEL), Z_HOTEL, .25, 1.0)
    shell(C['glass'], at(Z_HOTEL), Z_HOTEL, np.full(len(xy0), Z_HOTEL + 4.0), .25)
    plan_prism(C['deck'], at(Z_HOTEL), Z_HOTEL - .5, Z_HOTEL + .3)                       # its roof, pale (orthophoto)
    # the logo at the top of the wing's point, on its west face
    k = int(np.argmin(np.linalg.norm(xy0 - np.array(HOTEL_TIP), axis=1))); i = (k + 2) % len(xy0)
    p = (at(Z_HOTEL)[i] + at(Z_HOTEL)[(i + 1) % len(xy0)]) / 2; t = at(Z_HOTEL)[(i + 1) % len(xy0)] - at(Z_HOTEL)[i]
    n = np.array([t[1], -t[0]]) / np.linalg.norm(t); logo(C['gold'], p + n * .3, n, Z_HOTEL - 4.5, 4.5)


# ------------------------------------------------------------------ the podium
def podium_xy():
    ax, ay = (float(v) for v in fwd(*ANCHOR)); p = np.array([[float(v) for v in fwd(lon, lat)] for lon, lat in PODIUM]) - [ax, ay]
    return ccw(p)


def podium(C):
    """Four storeys of glass behind terraces: the slabs run out to the outline, the glass stands 3.5 m back, and on the slabs'
    edges the veil of white fins rises from the pavement to the fourth floor's terrace; the top storey is set back again behind
    the terrace (photographs from the harbour, south-west). The south-east corner block is glazed, without the veil."""
    poly = Polygon(podium_xy()).simplify(.4); xy = ccw(np.asarray(poly.exterior.coords)[:-1])
    inset = lambda d: ccw(np.asarray(poly.buffer(-d, join_style=2).simplify(.4).exterior.coords)[:-1])
    plan_prism(C['pglass'], inset(3.5), ZB, PODIUM_LEVELS[-1])
    plan_prism(C['pglass'], inset(7.0), PODIUM_LEVELS[-1], Z_PODIUM - .6)
    for z in PODIUM_LEVELS[1:]: plan_prism(C['slab'], xy, z - .9, z)                  # the terraces' slabs
    plan_prism(C['slab'], xy, ZB, ZG + .1)                                             # the ground slab and steps
    plan_prism(C['deck'], inset(5.5), Z_PODIUM - 1.4, Z_PODIUM)                        # the roof deck
    # the veil: white fins standing on the slabs' edges, leaning a little this way and that (by a rule, not a survey)
    tw = Polygon(tower_ring(N_GLASS, 20.0)[0]).buffer(1.0)
    edge = np.vstack([xy, xy[:1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    for k, s in enumerate(np.arange(.8, d[-1], VEIL_STEP)):
        i = min(np.searchsorted(d, s) - 1, len(xy) - 1); t = edge[i + 1] - edge[i]; t = t / np.linalg.norm(t); n = np.array([t[1], -t[0]])
        p0 = np.array([np.interp(s, d, edge[:, 0]), np.interp(s, d, edge[:, 1])]) - n * .35
        if tw.contains(Point(p0)) or (p0[0] > GLAZED[0] and p0[1] < GLAZED[1]): continue
        lean = .6 * math.sin(k * 2.39)
        C['veil'].beam(np.array([*p0, ZG - .2]), np.array([*(p0 + t * lean), PODIUM_LEVELS[-1] - .9]), np.array([*n, 0.]), .5, .5)
    # the roof: the infinity pool to the harbour, the lap pool, and the blue roof at the south end (NSW orthophoto)
    for ring, h in (([(-10.3, -35), (.8, -35), (.8, -69), (-10.3, -69)], .15), ([(2.6, -46.6), (9.1, -46.6), (9.1, -66.9), (2.6, -66.9)], .15),
                    ([(19.8, -59.5), (35.0, -59.5), (35.0, -90.0), (19.8, -90.0)], .3)):
        plan_prism(C['pool'], ring, Z_PODIUM - .2, Z_PODIUM + h)


def crown_sydney():
    p = Paint()
    C = dict(glass=p(GLASS_SKIN, GLASS), line=p(FLOOR_LINE), seam=p(SEAM, DARK), pglass=p(PODIUM_GLASS, GLASS), slab=p(SLAB),
             veil=p(VEIL), deck=p(DECK), pool=p(POOL), gold=p(GOLD, LIT))
    tower(C); hotel(C); podium(C)
    ax, ay = (float(v) for v in fwd(*ANCHOR)); out = []
    for name, kind, V, F, style, tint, col in p.models('Crown Sydney'):
        out.append((name, kind, V + np.array([ax, ay, 0.]), F, style, tint, col))
    return out
