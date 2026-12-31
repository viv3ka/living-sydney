"""Sydney Tower (Centrepoint Tower; AMP Tower; Sydney Tower Eye), Market Street between Pitt Street Mall and Castlereagh
Street (Donald Crone & Associates, architects; Wargon Chapman & Associates, structural engineers; tower 1975-81), with the
Westfield Sydney block it rises from, hand-built as painted pieces (cities/painted.py).

What it is, from the outside: a slender shaft of weathering steel stands on the roof of the Centrepoint office block (now
100 Market Street) and carries a gold turret of nine storeys. The turret is a tapered drum banded with four rows of windows
(the two revolving restaurants, the function room and the observation deck), cantilevered on a dark ribbed soffit; on its
roof stand a narrower drum carrying the lettering (here LIVING SYDNEY, in light), a white ribbed cove, a gold upper drum (plant and
telecommunications, over the tuned-mass water tank) and a white cap, and from the cap the spire: a fluted white base, a
mast, an antenna frame and the lightning rod. The Skywalk walks round the edge of the turret's roof. 56 cables in two
families, one twisting each way, run from a ring under the turret, are drawn in to a collar on the shaft about 40 m lower
to form the waist, open out again to the intermediate anchorage ring (a dish 17 m across about 133 m up) and fan out from
it to a ring of anchors on the office block's roof. The office block (dark glass between gold fins since its refit) and
its lower wings stand on Westfield Sydney's retail podium, which fills the block north to the elliptical office tower
(85 Castlereagh Street, its top cut off by a sloping glazed plane) and the office building on the north-east.

Sources
  Engineering Heritage Australia, nomination of Sydney Tower (2023), after Wargon, "Design and Construction of Sydney Tower",
    The Structural Engineer 61A no. 9 (1983): 309 m from the bottom of the tower to the tip of the spire, 324.8 m above the
    harbour; shaft 6.8 m across; "guyed by two families of cables, one extending right to left and the other left to right";
    56 cables of 235 wires of 7 mm; a nine-storey turret (two restaurant levels, the observation deck, two transmission and
    three plant levels); 46 barrel units of the shaft stacked from "the 74m high workplace" on the Centrepoint building's
    roof; "drawing the cables in to form a waist".
  Sydney Tower Eye fact sheet (Merlin, 2020): 309 m from street level to the top; the observation deck at 250 m; shaft 6.7 m
    and turret "approximately 31 meters" across; turret levels 1 to 4 (two revolving restaurants, function room, observation
    deck); 420 windows; a red beacon at the very top; 162,000 l water tank above the windows.
  Wikipedia "Sydney Tower" and CTBUH (Skyscraper Center 9416): 309 m to the tip, 305 m architectural (the 1998 lightning rod
    added 4 m), Skywalk at 268 m, observation deck 250 m (CTBUH has 260 m). Link REIT: 100 Market Street is a ten-storey office
    building over the shopping centre. Wardle (Westfield Sydney City commercial tower): an elliptical tower of about thirty
    storeys, its top "cut diagonally".
  OpenStreetMap (fetched 2026-12): way 214485654 "Westfield Sydney" (the outline this model replaces) and its parts: 197801072
    (the turret, a circle 29.3 m across, 240-270 m), 197801074 and 273960049 (the shaft and spire), 197801073 (the office
    block and its wings, 12 levels), 538119417 / 335687882 (the elliptical tower, 32 levels, 62.7 x 37.5 m), 335687875 (the
    north-east building, 19 levels). The turret's circle gives the tower's centre, TOWER_C.
  NSW 5 m elevation model (bare earth): 19.9 m AHD at the tower; Market Street 18.4 m at Pitt Street, 21.6 m at Castlereagh
    Street; Pitt Street Mall 17.1 m at the block's north end, Castlereagh Street 21.9 m.
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery): the office block's roof (43 x 44 m, the anchor ring on it), the wings'
    sawtooth skylights, the elliptical tower's glazed top, the atrium skylight across the north podium.
  Photographs on Wikimedia Commons: "Sydney Tower (6)" (side on with a long lens, from the west: the main source of the
    profile), "Sydney Tower March 2022" (from the Domain), "Westfield Tower with Skywalk (22792729678)" (the turret's roof),
    "Centrepoint looking up" (the soffit and the cable net from below), "SydneyTowerBase3640" (the office block's roof and the
    anchors), "AUS Sydney, Central Business District, Market Street 001" (the office block and podium from Pitt and Market),
    "Sydney Tower seen from Hyde Park, Sydney, 2021, 01", "Sydney Tower views from The Domain, Sydney, May 2021, 01",
    "Sydney tower evening" and "The Sydney Tower Eye -- 8 January 2025" (the lit sign at dusk).

What is published and what is read off photographs
  Published: the tip (309 m above the street), the observation deck's floor (250 m), the shaft's 6.8 m (the engineers' figure;
    the operator's 6.7 m is a round-off), the turret's 31 m, the 56 cables in two families, the roof the tower stands on (74 m
    above the tower's foot, which 324.8 - 309 puts at 15.8 m AHD, 4 m below the street: the roof is at 89.8 m AHD, 70 m above
    Market Street), the four turret levels and the 420 windows (105 to a row).
  Read off "Sydney Tower (6)", scaled vertically by the tip and the deck (8.34 px a metre) and across by the turret's 31 m,
    good to about a metre: every level of the turret and spire (TURRET, SPIRE), the cable ring under the turret, the collar
    (the waist) and the intermediate ring (CABLES). The figures disagree by a few per cent between the two scales; the
    published ones are kept and the photograph only splits the heights between them. The Skywalk's 268 m does not fit: its
    walkway is on the turret's roof, which the photographs put at 254 m above the street (268 m may be measured from the
    harbour); the walkway is drawn where the photographs show it. The cables' twist (40 degrees between rings each way) is
    matched to the count of crossings in "Centrepoint looking up" and "Sydney Tower (6)".
  The block: the office block and its wings are placed from OSM and the orthophoto; their heights are judged, not measured:
    the office block's roof from the published 74 m, the wings two storeys lower ("SydneyTowerBase3640"), the retail podium's
    street front 24 m (five retail levels, the fact sheet's), the north podium 36 m, the north-east building's 19 levels at
    3.7 m, the elliptical tower's cut from 139 m at its east end to 82 m at its west end (read off "Sydney Tower (6)" against
    the turret). These are good to a storey or two.
Simplified: the shaft's 46 barrel units and its slits (a fluted cylinder), the turret's soffit (32 ribs), the window cleaning
gantry, the rooftop dishes and aerials (a few poles), the sign (the real drum carries "Westfield" in red script, twice, facing east and west as the
photographs from the Domain and from the west show; this one says LIVING SYDNEY in Pixelify Sans, in light, in the same two places), the Skywalk (a railed walkway and two glass platforms), the
podium's patterned panels and canopies (flat), the shops, the office block's louvred bay. The podium is plain massing.

Levels of detail (tools/bake/lod.py): the coarse levels keep solids, not pieces, so the model is built for them. The turret's
barrel and its stages on the roof are single gold and white bodies with the windows laid on them as panes, which the far level
drops; the spire has two hidden square bars longer than 32 m (the mast's core and the lightning rod), so the far level keeps it
to its full 309 m; every fourth cable of each family is drawn in pieces over 32 m and the rest in halves, so the far level keeps
a net of 14; fins, spandrel bands, rails and mullions are separate short pieces that the far level drops.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from geo import fwd
from cities.painted import Paint, LIT, DARK, GLASS
from cities.plan import rail as bent          # `rail` here is a railing
from cities.sydney_landmarks import Mesh, wind_outward

TOWER_C = (151.2089473, -33.8704903)      # centre of OSM 197801072, the turret's circle (lon, lat)
G = 19.9                                  # ground at the tower, m AHD (NSW 5 m elevation model)
ZB = 15.0                                 # every wall goes down to here: 2 m below the lowest street round the block (17.1)
H = lambda h: G + h                       # h metres above the street at the tower

# ---- the tower: heights above the street (m) and radii (m)
TIP = 309.0                               # published
SHAFT_R = 3.4                             # 6.8 m across (EHA)
ROOF = 70.0                               # the office block's roof: 74 m above the tower's foot at 15.8 m AHD
SLEEVE = (4.4, 14.0)                      # the fluted sleeve at the shaft's foot on the roof: radius, height (SydneyTowerBase3640)
# the turret, read off "Sydney Tower (6)": (radius, h) up its outside
SOFFIT = [(SHAFT_R, 224.0), (5.2, 227.4), (7.9, 229.6), (12.7, 231.6), (13.4, 232.3), (13.55, 235.3)]   # dark, under the barrel
BARREL = [(13.55, 235.3), (14.3, 240.0), (14.9, 245.0), (15.3, 250.0), (15.5, 254.4)]                   # gold, 31 m at the top
FLOORS = (236.0, 240.6, 245.3, 250.0)     # levels 1-4 (level 4, the observation deck, at the published 250 m)
WINDOW = (0.45, 2.85)                     # each row of windows above its floor
ROWS = 105                                # 420 windows in four rows (fact sheet)
TERRACE = (11.2, 254.4, 258.0)            # the setback round the sign drum on the turret's roof: radius, from, to
SKYWALK = (13.9, 15.5, 255.2)             # the walkway on the turret's roof: inner and outer radius, its deck
SIGN_DRUM = (9.3, 258.0, 267.6)           # the drum the signs are on
COVE = [(7.9, 267.6), (7.9, 268.6), (8.3, 270.2), (8.9, 271.2)]   # the white ribbed cove under the upper drum
UPPER = (8.9, 271.2, 275.4)               # the gold upper drum
CAP = (8.6, 275.4, 277.2)                 # the white cap
SPIRE = dict(base=(1.6, 1.15, 277.2, 287.4), collar=(2.05, 287.4, 288.4), mast=(0.85, 0.75, 288.4, 304.8),
             frame=(1.9, 304.8, 307.8), rod=(0.08, 307.8, TIP))
# the cables: 28 of each hand, through four rings: (radius, h) at the turret's ring, the collar (the waist), the intermediate
# ring's rim and the anchors on the roof; the twist between the first three rings each way, degrees
CABLES = [(7.6, 229.9), (4.55, 188.8), (8.6, 133.3), (14.0, ROOF)]
TWIST = 40.0
COLLAR = (4.3, 187.3, 190.3)              # the collar at the waist
DISH = (8.5, 132.1, 134.5, 3.6, 128.6)    # the intermediate ring: rim radius, its bottom and top; the dish meets the shaft here

# ---- the block (metres east and north of the tower's centre), from OSM
OUTLINE = [(51.6, 99.6), (11.3, 103.2), (6.2, 103.6), (4.5, 103.7), (-4.5, 104.2), (-4.5, 97.2), (-52.4, 100.5), (-52.9, 72.6),
           (-54.6, -18.5), (8.6, -18.7), (11.9, -18.6), (22.9, -18.5), (25.4, -18.4), (28.3, -18.4), (40.5, -18.2), (42.6, 5.6),
           (43.4, 15.2), (44.1, 22.9), (32.5, 23.7), (32.6, 28.5), (44.6, 28.1), (46.8, 48.8), (47.6, 57.2), (44.7, 57.5),
           (45.5, 68.3), (48.3, 68.0)]                                                               # way 214485654
OFFICE = [(-51.5, 22.4), (-53.4, -12.5), (-29.3, -15.8), (-29.2, -14.3), (-5.8, -17.3), (16.3, -17.5), (16.4, -15.5),
          (22.9, -15.7), (22.8, -16.8), (39.7, -16.4), (41.6, 18.6), (24.2, 20.6), (24.3, 14.9), (16.9, 15.5), (17.3, 25.4),
          (-26.7, 27.5), (-27.5, 17.5), (-34.6, 17.6), (-34.4, 23.6)]                                # part 197801073
CORE_X = (-26.9, 17.1)                    # the office block proper within it (the orthophoto: 43 m wide); the rest are wings
NORTH_EAST = [(4.5, 103.7), (6.2, 103.6), (11.3, 103.2), (51.6, 99.6), (48.3, 68.0), (45.5, 68.3), (16.2, 71.0), (16.2, 72.4),
              (3.1, 73.5)]                                                                         # part 335687875
ELLIPSE = [(-11.0, 65.2), (-6.1, 66.7), (-0.1, 67.6), (6.4, 67.6), (11.5, 67.1), (17.3, 66.2), (22.1, 64.6), (27.7, 62.4),
           (32.1, 60.2), (36.4, 57.5), (39.5, 54.5), (41.7, 51.7), (43.0, 49.0), (43.1, 46.5), (42.8, 43.9), (41.4, 41.3),
           (38.8, 38.8), (34.4, 36.2), (30.0, 34.2), (23.9, 32.1), (16.4, 30.6), (10.7, 30.2), (4.7, 30.3), (-1.1, 31.0),
           (-6.7, 32.5), (-11.0, 34.1), (-15.0, 37.0), (-17.3, 39.9), (-19.2, 44.3), (-19.5, 48.9), (-19.4, 53.7), (-18.4, 57.4),
           (-15.4, 62.2)]                                                                            # part 538119417
BLOCK_H = dict(front=24.0, north=36.0, wings=60.0, office=ROOF, north_east=70.0, storey=3.7, cut=(139.0, 82.0))
SHOPS = 5.8                               # the shopfronts' glass and the canopy over the pavement

GOLD = '#c9a864'                          # the turret's anodised gold in the sun ("Sydney Tower (6)": #c2a35f to #e3b977)
GOLD_DARK = '#9c8454'                     # the terrace's frames and stairs, in their own shade
SOFFIT_C = '#2e2c2c'                      # the turret's underside and the dark band round its foot
WHITE = '#e8e5dc'                         # the cove, the cap and the spire (#ede7d6)
SHAFT_C = '#3d2f29'                       # weathering steel: dark brown, red-brown in low sun
CABLE_C = '#bdb7aa'                       # the cables catch the light: pale grey
RING_C = '#ada390'                        # the collar's and the intermediate ring's rims
TURRET_GLASS = '#3b3a3e'
SIGN = '#fff1cf'                          # the lettering: warm white light
BEACON = '#ff2a1a'
DECK = '#8a8274'                          # the Skywalk's grating and the roof decks
OFFICE_GLASS = '#272832'                  # the office block and wings: dark glass ("Market Street 001": #272630)
FIN = '#b8a173'                           # their gold-bronze fins
PANEL = '#646a64'                         # the podium's patterned panels
SHOP_GLASS = '#2f3438'
ELLIPSE_GLASS = '#33506a'                 # the elliptical tower ("Sydney Tower (6)": #2a4156)
ELLIPSE_BAND = '#7f93a0'
STONE = '#c6b9a0'                         # the north-east building's spandrels
ROOF_C = '#9a9890'
PLANT = '#c9cbc6'


# ------------------------------------------------------------------ helpers
def revolve(m, prof, n=32, a0=0.0, cx=0.0, cy=0.0, loop=False):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the bottom up. Unless loop (a ring
    whose profile closes on itself), the ends are closed on the axis. Wound outward."""
    prof = list(prof)
    if not loop:
        if prof[0][0] > 1e-6: prof.insert(0, (0.0, prof[0][1]))
        if prof[-1][0] > 1e-6: prof.append((0.0, prof[-1][1]))
    t = a0 + np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, z in prof:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, z)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, z))); rings.append(list(range(k, k + n)))
    F = []
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if loop else [])
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(f)) == 3: F.append(f)
    m.add(np.array(V), np.array(F))


def ring(m, r0, r1, z0, z1, n=32, a0=0.0):
    """An annulus from radius r0 to r1, z0 to z1."""
    revolve(m, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], n, a0, loop=True)


def fluted(m, r, z0, z1, k=24, depth=0.12, r1=None):
    """A fluted column: a star of k flutes, from radius r at z0 to r1 at z1."""
    r1 = r if r1 is None else r1
    t = np.arange(2 * k) * np.pi / k; f = np.where(np.arange(2 * k) % 2, 1 - depth / r, 1.0)
    lo = np.column_stack([r * f * np.cos(t), r * f * np.sin(t)]); hi = lo * (r1 / r)
    solid(m, lo, z0, z1, hi)


def solid(m, ring_, z0, z1, top=None, ztop=None):
    """A closed prism on a plan ring (x, y) from z0 to z1 (or to ztop(x, y) at each corner); `top` a ring of the same count to
    loft to. Wound outward."""
    import mapbox_earcut as earcut
    r = np.asarray(ring_, 'f8')
    if Polygon(r).exterior.is_ccw is False: r = r[::-1]; top = None if top is None else np.asarray(top)[::-1]
    t = np.asarray(r if top is None else top, 'f8'); k = len(r); a = np.arange(k); j = (a + 1) % k
    zt = np.full(k, z1) if ztop is None else np.array([ztop(x, y) for x, y in t])
    lo = np.column_stack([r, np.full(k, z0)]); hi = np.column_stack([t, zt])
    tri = earcut.triangulate_float64(r, np.array([k], 'u4')).reshape(-1, 3)
    e = r[tri]; ccw = ((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) > 0
    tri = np.where(ccw[:, None], tri, tri[:, ::-1])
    m.add(np.vstack([lo, hi]), np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3), tri[:, ::-1], tri + k]))


def poly_solid(m, poly, z0, z1, ztop=None):
    for p in getattr(poly, 'geoms', [poly]):
        if p.geom_type == 'Polygon' and p.area > .05:
            if p.interiors: raise ValueError('holes')
            solid(m, np.asarray(p.exterior.coords)[:-1], z0, z1, ztop=ztop)


def box(m, x0, x1, y0, y1, z0, z1): solid(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def polar(r, a, z): return np.array([r * math.cos(a), r * math.sin(a), z])


def along(poly, step, inset=0.0):
    """Points every `step` metres round a polygon's outline, each with its outward normal: (x, y, nx, ny)."""
    p = poly if poly.exterior.is_ccw else Polygon(list(poly.exterior.coords)[::-1])
    c = np.asarray(p.exterior.coords); out = []
    for a, b in zip(c[:-1], c[1:]):
        d = b - a; L = float(np.hypot(*d))
        if L < step * .8: continue
        u = d / L; n = np.array([u[1], -u[0]]); k = int(L / step)
        for i in range(1, k + 1):
            q = a + u * (L * i / (k + 1)); out.append((*q, *n))
    return out


# ------------------------------------------------------------------ the tower
def turret(C):
    z = lambda p: [(r, H(h)) for r, h in p]
    revolve(C['soffit'], z(SOFFIT), 40)
    for k in range(24):                                                    # the soffit's ribs ("Centrepoint looking up")
        a = 2 * math.pi * (k + .5) / 24; u = np.array([-math.sin(a), math.cos(a), 0.])
        C['soffit'].beam(polar(7.7, a, H(229.3)), polar(13.2, a, H(231.4)), u, .3, .5)
    ring(C['soffit'], 7.3, 8.2, H(228.6), H(230.6), 20)                     # the cables' ring
    # the barrel: one gold body (what it reads as from across the city), each row of windows laid on it in panes of five
    # windows (too slight to keep at the far level, kept as boxes at the middle one), a fin between every two windows
    r_at = lambda h: float(np.interp(h, [b[1] for b in BARREL], [b[0] for b in BARREL]))
    revolve(C['gold'], [(r_at(h), H(h)) for _, h in BARREL], 70)
    k5 = ROWS // 5; half = math.pi / k5
    for f in FLOORS:
        h0, h1 = f + WINDOW[0], f + WINDOW[1]
        for k in range(k5):
            a = 2 * math.pi * (k + .5) / k5; n = np.array([math.cos(a), math.sin(a), 0.]); u = np.array([-n[1], n[0], 0.])
            w = 2 * r_at(h0) * math.sin(half) - .1
            p0, p1 = (polar(r_at(h) * math.cos(half) + .02, a, H(h)) for h in (h0, h1))
            C['tglass'].beam(p0, p1, u, w, .5)
    for k in range(ROWS):
        a = 2 * math.pi * k / ROWS; u = np.array([-math.sin(a), math.cos(a), 0.])
        hs = sorted({h for _, h in BARREL} | {(BARREL[0][1] + BARREL[1][1]) / 2})       # pieces slight enough for the middle level to drop
        P = [polar(r_at(h) + .06, a, H(h)) for h in hs]
        bent(C['gold'], P, u, .08, .14)
    revolve(C['gold'], [(15.5, H(254.3)), (15.65, H(254.3)), (15.65, H(254.9)), (14.9, H(254.9))], 48)   # the roof's edge
    # the stages on the roof, as two solids that keep their form at a distance: the gold one (the terrace round the sign
    # drum, the sign drum, the upper drum, joined by a core inside the cove) and the white one (the cove, the cap)
    r_t, ht0, ht1 = TERRACE; rs, hs0, hs1 = SIGN_DRUM; ru, hu0, hu1 = UPPER; rc, hc0, hc1 = CAP
    revolve(C['gold'], [(r_t, H(ht0)), (r_t, H(ht1)), (rs, H(ht1)), (rs, H(hs1)), (COVE[0][0] - .2, H(hs1)),
                        (COVE[0][0] - .2, H(hu0)), (ru, H(hu0)), (ru, H(hu1))], 40)
    revolve(C['white'], [(r, H(h)) for r, h in COVE] + [(rc, H(hu0 + .2)), (rc, H(hc1)), (rc - .4, H(hc1 + .3))], 40)
    r0, r1, hd = SKYWALK; ring(C['deck'], r0, r1, H(hd - .25), H(hd), 64)
    for rr in (r0, r1 - .05): rail(C['rail'], rr, H(hd), H(hd + .78), 32)
    for a in (math.pi / 2, -math.pi / 2):                                  # two glass-floored platforms (t6, skywalk)
        cxy = polar(r1 + 1.0, a, 0)[:2]; u = np.array([-math.sin(a), math.cos(a)]); n = np.array([math.cos(a), math.sin(a)])
        q = [cxy + u * s * 2.6 + n * t for s, t in ((-1, -2.0), (1, -2.0), (1, 2.0), (-1, 2.0))]
        solid(C['gdark'], q, H(hd - .7), H(hd - .25)); solid(C['rail'], q, H(hd - .25), H(hd))
        for (p0, p1) in zip(q, q[1:] + q[:1]):
            mid = (p0 + p1) / 2
            if np.dot(mid - cxy, n) < -1.9: continue
            C['rail'].beam(np.r_[p0, H(hd + .55)], np.r_[p1, H(hd + .55)], np.r_[n, 0.], 1.1, .06)
    # the sign drum's rail; the cove's ribs; the cap's rail and aerials
    r, h0, h1 = SIGN_DRUM; rail(C['rail'], r, H(h1), H(h1 + .78), 24)
    for k in range(48):                                                    # the cove's ribs (skywalk.jpg)
        a = 2 * math.pi * k / 48; u = np.array([-math.sin(a), math.cos(a), 0.])
        C['white'].beam(polar(8.0, a, H(268.6)), polar(8.75, a, H(271.1)), u, .15, .25)
    r, h0, h1 = CAP; rail(C['rail'], r - .26, H(h1 + .3), H(h1 + 1.08), 24)
    for k in range(10):                                                    # aerials and dishes round the cap's rim
        a = 2 * math.pi * (k + .3) / 10; hgt = (2.5, 4.0, 1.8, 3.2)[k % 4]
        C['white'].beam(polar(7.4, a, H(277.4)), polar(7.4, a, H(277.4 + hgt)), np.array([0, 0, 1.]) * 0 + [1, 0, 0], .18, .18)
        if k % 3 == 0:
            p = polar(7.6, a, H(278.4)); n = np.array([math.cos(a), math.sin(a), 0.]); C['white'].beam(p - n * .15, p + n * .15, np.array([-n[1], n[0], 0.]), 1.1, 1.1)
    signs(C['sign'])


# Pixelify Sans (Stefie Justprince; SIL Open Font License, Google Fonts), regular: each capital on its 5 by 7 grid of pixels
# (I is 3 wide), read off the font as a browser draws it, top row first. Letters advance 6.42 pixels, I 4.43.
PIXELIFY = dict(L=('#....', '#....', '#....', '#....', '#....', '#...#', '.###.'), I=('###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'),
                V=('#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'), N=('#...#', '##..#', '#.#.#', '#.#.#', '#.#.#', '#..##', '#...#'),
                G=('.###.', '#...#', '#...#', '#.#..', '#..##', '#...#', '.###.'), S=('.###.', '#...#', '#....', '.###.', '....#', '#...#', '.###.'),
                Y=('#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'), D=('###..', '#..#.', '#...#', '#...#', '#...#', '#..#.', '###..'),
                E=('.###.', '#...#', '#....', '###..', '#....', '#...#', '.###.'))
SIGN_WORDS, SIGN_PX, SIGN_GAP = ('LIVING', 'SYDNEY'), 0.55, 1.0     # the two lines, a pixel's side (m), and the pixels between the lines


def signs(m):
    """LIVING over SYDNEY, each line centred, in Pixelify Sans and written in light: this city's own name where the real
    drum carries its owner's. Two signs back to back, facing east and west, as the real ones do, each about 125 degrees of
    the drum. A pixel is SIGN_PX square. Each letter is laid as bars, upright runs of pixels first and then the runs across
    that are left, every bar its own box sunk into the drum: a bar of two pixels or more is 0.9 m deep, so the middle
    tiles keep it (tools/bake/lod.py), and the far tiles drop the lettering."""
    px = SIGN_PX; R1, R0 = SIGN_DRUM[0] + .25, SIGN_DRUM[0] - .65; adv = lambda ch: 4.43 if ch == 'I' else 6.42
    tall = (14 + SIGN_GAP) * px; base = H((SIGN_DRUM[1] + SIGN_DRUM[2]) / 2) - tall / 2
    def bar(c, u0, u1, w0, w1):
        """A box on the drum from u0 to u1 metres along it (rightward to someone facing the sign) and w0 to w1 up."""
        a0, a1 = c + u0 / R1, c + u1 / R1
        v = [polar(r, a, z) for r in (R1, R0) for z in (w0, w1) for a in ((a0, a1) if z == w0 else (a1, a0))]
        m.add(v, [0, 1, 2, 0, 2, 3, 5, 4, 7, 5, 7, 6, 1, 5, 6, 1, 6, 2, 4, 0, 3, 4, 3, 7, 3, 2, 6, 3, 6, 7, 4, 5, 1, 4, 1, 0])
    for centre in (0.0, math.pi):                                          # the signs' middles, anticlockwise from east
        for line, word in enumerate(SIGN_WORDS):
            u = -(sum(adv(ch) for ch in word) - 1.42) * px / 2; top = base + tall - line * (7 + SIGN_GAP) * px
            for ch in word:
                g = [list(r) for r in PIXELIFY[ch]]; nx = len(g[0])
                for i in range(nx):                                         # upright runs of two pixels or more
                    j = 0
                    while j < 7:
                        k = j
                        while k < 7 and g[k][i] == '#': k += 1
                        if k - j >= 2:
                            bar(centre, u + i * px, u + (i + 1) * px, top - k * px, top - j * px)
                            for q in range(j, k): g[q][i] = '.'
                        j = max(k, j + 1)
                for j in range(7):                                          # what is left, in runs across
                    i = 0
                    while i < nx:
                        k = i
                        while k < nx and g[j][k] == '#': k += 1
                        if k > i: bar(centre, u + i * px, u + k * px, top - (j + 1) * px, top - j * px)
                        i = max(k, i + 1)
                u += adv(ch) * px


def spire(C):
    r0, r1, h0, h1 = SPIRE['base']; fluted(C['white'], r0, H(h0), H(h1), 16, .15, r1)
    r, h0, h1 = SPIRE['collar']; revolve(C['white'], [(r, H(h0)), (r, H(h1))], 16)
    r0, r1, h0, h1 = SPIRE['mast']; revolve(C['white'], [(r0, H(h0)), (r1, H(h1))], 12)
    r, h0, h1 = SPIRE['frame']
    revolve(C['white'], [(r, H(h0)), (r, H(h0 + .3))], 12)                       # the antenna frame: a platform, posts, a ring
    revolve(C['white'], [(r * .9, H(h1 - .25)), (r * .9, H(h1))], 12)
    for k in range(6):
        a = k * math.pi / 3; C['white'].beam(polar(r * .85, a, H(h0 + .3)), polar(r * .85, a, H(h1)), np.array([-math.sin(a), math.cos(a), 0]), .14, .14)
        if k % 2 == 0: C['white'].beam(polar(r * .95, a + .3, H(h0 - 1.5)), polar(r * .95, a + .3, H(h1 + .6)), np.array([1., 0, 0]), .1, .1)   # dipoles
    revolve(C['white'], [(.3, H(h1)), (.3, H(h1 + .3)), (.1, H(h1 + .4))], 8)
    # the spire's core, two square bars each longer than 32 m so that the coarse levels keep the whole spire (lod.py drops a
    # slight solid shorter than that): one inside the mast from the cap to the frame, and the lightning rod, carried down
    # inside it to the cap
    up, x_ = np.array([0, 0, 1.]), np.array([1., 0, 0])
    C['white'].beam(np.array([0, 0, H(CAP[1] - .4)]), np.array([0, 0, H(SPIRE['frame'][2])]), x_, .96, .96)
    C['white'].beam(np.array([0, 0, H(CAP[1] - .4)]), np.array([0, 0, H(TIP)]), x_, 2 * SPIRE['rod'][0] + .14, 2 * SPIRE['rod'][0] + .14)
    r, h0, h1 = SPIRE['rod']
    # the aviation lights: the beacon at the top, on the frame, round the mast's collar and the cap's rim
    lights = [(0, 0, h1 - .5, .4)] + [(SPIRE['frame'][0] * .9, a, SPIRE['frame'][2] - .1, .3) for a in (0, math.pi)] + \
             [(2.2, a, SPIRE['collar'][2] + .2, .3) for a in np.arange(4) * math.pi / 2 + math.pi / 4] + \
             [(8.0, a, CAP[2] + .5, .35) for a in np.arange(4) * math.pi / 2]
    for rr, a, h, s in lights:
        x, y, z_ = polar(rr, a, H(h)); box(C['beacon'], x - s / 2, x + s / 2, y - s / 2, y + s / 2, z_ - s / 2, z_ + s / 2)


def shaft(C):
    fluted(C['shaft'], SHAFT_R, H(ROOF - .5), H(SOFFIT[0][1] + .5), 32, .1)
    fluted(C['shaft'], SLEEVE[0], H(ROOF - .5), H(ROOF + SLEEVE[1]), 24, .18)
    revolve(C['shaft'], [(SLEEVE[0], H(ROOF + SLEEVE[1])), (SHAFT_R, H(ROOF + SLEEVE[1] + 2.0))], 24)
    r, h0, h1 = COLLAR; revolve(C['ring'], [(r, H(h0)), (r + .15, H(h0 + .3)), (r + .15, H(h1 - .3)), (r, H(h1))], 32)
    for k in range(28):                                                    # the collar's clamps (t6: a row of bright knuckles)
        a = 2 * math.pi * (k + .5) / 28; C['ring'].beam(polar(r + .1, a, H(h0 + .4)), polar(r + .1, a, H(h1 - .4)), np.array([-math.sin(a), math.cos(a), 0]), .35, .45)
    r, h0, h1, rs, hs = DISH
    revolve(C['soffit'], [(rs, H(hs)), (r - .2, H(h0)), (r, H(h0))][::1] + [(r, H(h0 + .05))], 48)   # the dish under the ring
    revolve(C['ring'], [(r + .1, H(h0)), (r + .1, H(h1))], 48)                 # the ring itself, solid across (the shaft passes through)
    for k in range(24):                                                    # the dish's ribs ("Market Street 001")
        a = 2 * math.pi * (k + .5) / 24; C['soffit'].beam(polar(rs + .2, a, H(hs + .2)), polar(r - .3, a, H(h0 + .1)), np.array([-math.sin(a), math.cos(a), 0]), .25, .4)


def cables(C):
    """56 cables: each straight between rings, its angle at the collar TWIST degrees round from the turret's ring and as much
    again at the intermediate ring, one family turning each way; from the intermediate ring straight down to the roof."""
    tw = math.radians(TWIST)
    for fam in (1, -1):
        for k in range(28):
            a = 2 * math.pi * (k + (.25 if fam > 0 else .75)) / 28
            angs = [a, a + fam * tw, a + 2 * fam * tw, a + 2 * fam * tw]
            P = [polar(r, t, H(h)) for (r, h), t in zip(CABLES, angs)]
            whole = k % 4 == 0                  # every fourth cable of each family is drawn in long straight pieces, which the
            for p0, p1 in zip(P, P[1:]):        # far level keeps; the rest in halves, too short for it (a net of 14 from afar)
                d = p1 - p0; side = np.cross(d, [0, 0, 1.]); side /= np.linalg.norm(side)
                cuts = [p0, p1] if whole else [p0, (p0 + p1) / 2, p1]
                for q0, q1 in zip(cuts, cuts[1:]): C['cable'].beam(q0, q1, side, .2, .2)
    # the anchors on the roof: a ring curb and a block under each cable
    ring(C['deck'], CABLES[-1][0] - .9, CABLES[-1][0] + .9, H(ROOF), H(ROOF + .5), 56)
    for fam in (1, -1):
        for k in range(28):
            a = 2 * math.pi * (k + (.25 if fam > 0 else .75)) / 28 + 2 * fam * tw
            x, y, _ = polar(CABLES[-1][0], a, 0); box(C['ring'], x - .45, x + .45, y - .45, y + .45, H(ROOF + .4), H(ROOF + 1.1))


# ------------------------------------------------------------------ the block
def facade_fins(C, poly, z0, z1, step=1.6, depth=.45, colour='fin'):
    """Fins every `step` metres round an outline, each in pieces under 32 m (the far level drops them; the body under them is
    the colour the facade reads as from afar)."""
    k = int((z1 - z0) // 30) + 1; zs = np.linspace(z0, z1, k + 1)
    for x, y, nx, ny in along(poly, step):
        n = np.array([nx, ny, 0.])
        for a, b in zip(zs, zs[1:]): C[colour].beam(np.r_[x, y, a] + n * depth / 2, np.r_[x, y, b] + n * depth / 2, n, depth, .14)


def rail(m, r, z0, z1, n=32):
    """A railing round a circle: a chord of glass or bars between each of n posts, each its own slight solid."""
    bent(m, [polar(r, 2 * math.pi * k / n, (z0 + z1) / 2) for k in range(n)], np.array([0, 0, 1.]), z1 - z0, .08, closed=True)


def block(C):
    O = Polygon(OUTLINE).buffer(0); NE = Polygon(NORTH_EAST).buffer(0); OF = Polygon(OFFICE).buffer(0)
    south = O.intersection(rect(-60, -30, 60, 0)).union(OF.buffer(.6, join_style=2)).intersection(O).difference(NE.buffer(.2, join_style=2))
    north = O.difference(south).difference(NE.buffer(.2, join_style=2)).buffer(-.15, join_style=2)
    core = OF.intersection(rect(CORE_X[0], -30, CORE_X[1], 40)); wings = OF.difference(rect(CORE_X[0] - .2, -30, CORE_X[1] + .2, 40))
    f = BLOCK_H
    # the retail podium: shopfronts set back under a canopy, patterned panels over; the south front to 24 m, the north to 36 m
    for part, top in ((south, f['front']), (north, f['north'])):
        poly_solid(C['shop'], part.buffer(-.5, join_style=2), ZB, H(SHOPS))
        poly_solid(C['panel'], part, H(SHOPS), H(f['front']))
        if top > f['front']:                                                # the north podium's top storeys: a glazed band, a panelled attic
            poly_solid(C['shop'], part.buffer(-.5, join_style=2), H(f['front']), H(top - 4.5))
            poly_solid(C['panel'], part, H(top - 4.5), H(top))
        poly_solid(C['roof'], part.buffer(-.4, join_style=2), H(top), H(top + .3))
    edge = Polygon([(-54.6, -18.5), (40.5, -18.2), (40.5, -21.7), (-54.6, -22.0)])                      # the canopy over Market Street
    poly_solid(C['canopy'], edge, H(SHOPS), H(SHOPS + .35))
    mall = Polygon([(-54.6, -18.5), (-54.15, 2.0), (-57.35, 2.1), (-57.8, -18.4)])                     # and round the corner into Pitt Street Mall
    poly_solid(C['canopy'], mall, H(SHOPS), H(SHOPS + .35))
    # the office block and its wings: dark glass and gold fins; the office block's parapet; the wings' sawtooth skylights
    for part, top in ((core, f['office']), (wings, f['wings'])):
        poly_solid(C['oglass'], part.buffer(-.3, join_style=2), H(f['front'] - .2), H(top))
        for p in getattr(part, 'geoms', [part]): facade_fins(C, p.buffer(-.3, join_style=2), H(f['front']), H(top + .6), 2.6)
        poly_solid(C['roof'], part.buffer(-.9, join_style=2), H(top), H(top + .2))
    for p in getattr(wings, 'geoms', [wings]):
        x0, y0, x1, y1 = p.buffer(-3).bounds
        for y in np.arange(y0, y1 - 3, 4.5):
            W = Polygon([(x0, y), (x1, y), (x1, y + 3.6), (x0, y + 3.6)]).intersection(p.buffer(-2.5))
            if W.area > 4: poly_solid(C['sky'], W, H(f['wings'] + .2), H(f['wings'] + 1.6), ztop=lambda x, yy, y=y: H(f['wings'] + .2 + 1.4 * (yy - y) / 3.6))
    for k, (x, y) in enumerate([(-20, 16), (-15, 18.5), (8, 16), (12.5, 18), (-20, -11), (10, -12)]):    # cooling towers on the roof
        box(C['plant'], x - 2, x + 2, y - 2, y + 2, H(ROOF), H(ROOF + 3.4))
    # the north-east building: storeys of glass between stone spandrels, a plant room on top
    ne = NE.buffer(-.15, join_style=2); s = f['storey']; n = int(f['north_east'] / s)
    poly_solid(C['shop'], ne.buffer(-.4, join_style=2), ZB, H(SHOPS))
    poly_solid(C['stone'], ne, H(SHOPS), H(n * s))                          # one stone body: what it reads as from afar
    q = np.asarray(ne.exterior.coords)
    if not Polygon(q).exterior.is_ccw: q = q[::-1]
    for i in range(1, n):                                                    # and a band of windows on each face, each storey
        for p0, p1 in zip(q[:-1], q[1:]):
            L = float(np.hypot(*(p1 - p0)))
            if L < 2: continue
            d = (p1 - p0) / L; nn = np.array([d[1], -d[0], 0.]); k = int(L // 30) + 1
            for j in range(k):
                a0, a1 = p0 + d * (L * j / k + .3), p0 + d * (L * (j + 1) / k - .3)
                C['nglass'].beam(np.r_[a0, H(i * s + 1.2 + 1.25)] + nn * .05, np.r_[a1, H(i * s + 1.2 + 1.25)] + nn * .05, np.array([0, 0, 1.]), 2.5, .3)
    poly_solid(C['stone'], ne, H(n * s), H(f['north_east'] + 1.0))
    poly_solid(C['plant'], ne.buffer(-8, join_style=2), H(f['north_east'] + 1.0), H(f['north_east'] + 5.0))
    # the atrium skylight across the north podium (orthophoto)
    poly_solid(C['sky'], Polygon([(-50, 22), (-20, 22), (-20, 27), (-50, 27)]).intersection(north.buffer(-1)), H(f['north'] + .3), H(f['north'] + 1.8))
    ellipse_tower(C)


def ellipse_tower(C):
    """85 Castlereagh Street: storeys of blue glass between pale bands, up to a plane that cuts the top off, falling 57 m from
    the east end to the west ("Sydney Tower (6)"), glazed, with a pale deck at its top and a stair down it."""
    E = Polygon(ELLIPSE); xs = np.asarray(E.exterior.coords)[:, 0]; xw, xe = xs.min(), xs.max(); (he, hw) = BLOCK_H['cut']
    cut = lambda x, y: H(hw + (he - hw) * (x - xw) / (xe - xw))
    s = BLOCK_H['storey']; z0 = BLOCK_H['north']
    Ei = E.buffer(-.15)
    solid(C['eglass'], np.asarray(Ei.exterior.coords)[:-1], H(z0 - .5), 0, ztop=cut)
    # the spandrel bands, a box on each side of the outline as far as the cut lets them: separate short pieces, which the far
    # level drops (the body is the tower's colour from afar) and the middle one keeps
    q = np.asarray(Ei.exterior.coords)
    if not Polygon(q).exterior.is_ccw: q = q[::-1]
    q = np.vstack([q[:-1:2], q[:1]])                                         # every other corner: 17 sides
    e = np.diff(q, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.column_stack([e[:, 1], -e[:, 0]]); before = np.roll(n, 1, 0)
    r = q[:-1] + .3 * (n + before) / (1 + (n * before).sum(1))[:, None]; ends = np.array([cut(*p) for p in q[:-1]]); K = len(r)          # the bands' line, .3 out of the wall
    for h in np.arange(z0 + s, he, s):
        on = [min(ends[k], ends[(k + 1) % K]) >= H(h + 1.0) for k in range(K)]; first = on.index(False) if not all(on) else 0; line = []
        if all(on): bent(C['eband'], np.column_stack([r, np.full(K, H(h + .45))]), np.array([0, 0, 1.]), .9, .8, closed=True); continue
        for k in range(first, first + K + 1):          # from a gap round to it again: a band for each stretch between gaps
            if on[k % K]: line = line or [r[k % K]]; line.append(r[(k + 1) % K])
            elif line: bent(C['eband'], np.column_stack([np.array(line), np.full(len(line), H(h + .45))]), np.array([0, 0, 1.]), .9, .8); line = []
    # the glazed face on the cut, the pale deck at its high end, the stair
    face = np.asarray(E.buffer(-.4).exterior.coords)[:-1]
    m = Mesh(); solid(m, face, 0, 0, ztop=lambda x, y: cut(x, y) + .25)
    v, f_ = m.arrays(); v[:len(face), 2] = [cut(x, y) - .05 for x, y in face]; C['cut'].add(v, wind_outward(v, f_))
    deck = E.buffer(-.4).intersection(rect(xe - 10, -1e3, 1e3, 1e3))
    m = Mesh(); dr = np.asarray(deck.exterior.coords)[:-1]; solid(m, dr, 0, 0, ztop=lambda x, y: cut(x, y) + .45)
    v, f_ = m.arrays(); v[:len(dr), 2] = [cut(x, y) + .2 for x, y in dr]; C['plant'].add(v, wind_outward(v, f_))
    y_ = 48.0; p0 = np.array([xe - 10, y_, cut(xe - 10, y_) + .6]); p1 = np.array([xw + 14, y_ + 3, cut(xw + 14, y_) + .6])
    C['fin'].beam(p0, p1, np.array([0, 1., 0]), 1.6, .5)


# ------------------------------------------------------------------ the model
def sydney_tower():
    t, b = Paint(), Paint()
    C = dict(gold=t(GOLD), gdark=t(GOLD_DARK), soffit=t(SOFFIT_C), white=t(WHITE), shaft=t(SHAFT_C), cable=t(CABLE_C),
             ring=t(RING_C), tglass=t(TURRET_GLASS, GLASS), sign=t(SIGN, LIT), beacon=t(BEACON, LIT), deck=t(DECK),
             rail=t('#d9dcd8'))
    turret(C); spire(C); shaft(C); cables(C)
    D = dict(oglass=b(OFFICE_GLASS, GLASS), fin=b(FIN), panel=b(PANEL), shop=b(SHOP_GLASS, GLASS), roof=b(ROOF_C),
             plant=b(PLANT), sky=b('#5d6e78', GLASS), canopy=b('#a9b4b4'), stone=b(STONE), nglass=b('#3a4248', GLASS),
             eglass=b(ELLIPSE_GLASS, GLASS), eband=b(ELLIPSE_BAND), cut=b('#2d4458', GLASS))
    block(D)
    o = np.array([float(v) for v in fwd(*TOWER_C)] + [0.])
    out = []
    for name, kind, V, F, style, tint, col in t.models('Sydney Tower') + b.models('Westfield Sydney'):
        out.append((name, kind, V + o, F, style, tint, col))
    return out
