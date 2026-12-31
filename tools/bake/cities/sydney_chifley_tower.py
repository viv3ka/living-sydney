"""Chifley Tower, 2 Chifley Square, Sydney (Kohn Pedersen Fox with Travis McEwen / Travis Partners, project architect John
Rayner; structure WSP Flack + Kurtz; built by Multiplex, 1988-92), and beside it on the south of the same site Chifley South
(Bates Smart, for Charter Hall), topped out in November 2026. Hand-built as painted pieces (cities/painted.py), one for
each colour and light; the two towers are two models, so each answers to its own name when picked.

What Chifley Tower is, from the outside: a postmodern stone-and-glass tower in the manner of the 1930s New York skyscraper,
put together from distinct volumes on an irregular site between Phillip, Bent and Hunter Streets. A stone base block rises
85 m; its top storey under the east side is an open colonnade of round columns. On it stands the shaft: pinkish granite
with a regular grid of punched windows, and on its east side, toward Macquarie Street, a great bow of blue glass banded at
every floor, running from the colonnade to 183 m. The north (Bent Street) and south faces each have a full-height glazed bay
up their middle, the south one ending under a semicircular fan. Along Phillip Street a narrower stone wing rises to 135 m,
and against it, facing Chifley Square, a glass cylinder topped by a horizontal wheel. Above the bow the stone shaft goes on
to 195 m, then the crown: a lantern of green glass with deep horizontal fins (195-210 m), a stone pedestal through its
middle stepping up to the roof at 216 m with a grooved spine on its north face, and on the pedestal a lattice mast to 244 m.
At the foot, the stone podium (Chifley Plaza) along Phillip Street and round a drum on Bent Street: a dark granite plinth,
pink granite piers, white marble piers between two-storey glass bays, a pink granite band and a colonnade under a flat
cantilevered canopy.

Chifley South: the old podium's southern half, with the curved front to Chifley Square that completed the half-circle with
Qantas House, was demolished from 2023, and the new tower built in its place. Its podium, to RL 61.1, has a stone frame round
recessed glass and a curved front on the square's arc; the tower over it is set back 6 m from the square and 8 m from Hunter
Street, its north and south faces masonry with punched windows, its east and west faces (the west one curved) pale glass
with silver mullions, the glass stepping down in planted terraces under the south masonry at the top.

Sources
  OpenStreetMap (fetched 2026-12): way 544269333 "Chifley Tower" (building, 5 levels, height 31: the whole site and the old
    podium), and building:parts 1024542734 (height 85: the base block, BASE), 232505740 (85 to 183, 53 levels: the shaft with
    the bow, SHAFT), 544269335 (195: MAIN), 544269336 (210: LANTERN), 544269337 (217: PEDESTAL) and 1024542733 (135: the
    Phillip Street wing with the cylinder's lobe, WEDGE, CYL). The bow's outline, five points in OSM, is fitted by a circle of
    62.4 m radius through three of them (the other two lie 0.3 and 0.8 m inside it). MAIN's south edge, 3 to 4 m behind
    SHAFT's in OSM, is carried out to it: "Chifley Tower 2017" shows the south face rising unbroken to the top, its bay and
    fan included. Chifley South is not yet in OSM: the site's way still carries the old podium.
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery, before the demolition): the roofs: the bow's dark roof, the plant deck on
    MAIN's south half, the pedestal's pale roof, the wheel on the cylinder, the podium's roofs and the drum on Bent Street.
  NSW 5 m elevation model (bare earth, m AHD): GROUND. Phillip Street and Chifley Square 25.7-26.5, Bent Street 25.6-27.7,
    Hunter Street 26.5 (west) to 31.7 (east).
  Wikipedia "Chifley Tower": roof 216 m, tip 244 m (241 m until a 3 m lightning rod was added in 2000), 53 storeys, the
    podium's curved south-west front mirroring Qantas House, the 400-tonne pendulum damper near the roof (not visible).
  CTBUH Skyscraper Center: 244 m architectural and to tip, occupied 189 m, 50 floors above ground, all-steel, 1992.
  City of Sydney, Central Sydney Planning Committee 7 December 2023, D/2023/453 (2 Chifley Square): Chifley South by Bates
    Smart, a 41-storey tower on the southern portion of the site, maximum height 193.8 m (RL 221.8 at the plant), podium to
    RL 61.1 matching the existing podium datum and following the curve of Qantas House, tower set back 6 m from Chifley Square
    and 8 m from Hunter Street, a curved glazed western facade, north and south masonry elevations bookending the glazed east
    and west ones, a through-site link from Hunter to Bent Street and a new laneway on the east; the ground floor at Chifley
    Square RL 26.47 and the Hunter Street entries RL 30.5-31.5 (its Attachment B, drawings). CTBUH: Chifley South 168 m,
    40 floors above ground, structurally topped out. The Urban Developer and Real Estate Source (November 2026): topped out
    on 10 November 2026, 37 storeys, completion mid to late 2027.
  Photographs, matched by eye: Wikimedia Commons "Chifley Tower 2017" (from Chifley Square: the cylinder and its wheel, the
    south face's glazed bay and fan, the podium's colonnade and canopy), "Chifley Tower Plaza 2017", "(1)Chifley Plaza Hunter
    Street" (the podium's granites and marble); a Commons photograph from Macquarie Street to the north-east, beside Aurora
    Place (the bow, the colonnade under it, the north bay, the sloping roof over the bow, the crown and mast: the clearest
    picture of the building; its title was not kept), and views from the harbour and the Domain; the construction
    photographs on Bates Smart's Chifley South page (the curved west facade being glazed, its silver mullions, the stone
    podium frame beside Chifley North) and its renders; the owner's skyline image from the south-east (chifley.com.au,
    2026: Chifley South complete beside the tower, its masonry south face and glazed east face with terraces stepping down
    at the top). "Chifley Square (2049714941)" (2003) shows a white-gridded tower with an open frame and a flagpole on top:
    not this one (most likely Deutsche Bank Place, then building across Hunter Street), so its crown is not used.

What is measured and what is read off photographs
  Published: the roof (216 m) and tip (244 m), taken from Phillip Street at the tower's entry (26.5 m AHD); the tiers' heights
    are OSM's (85, 135, 183, 195, 210; 217 for the roof is taken as Wikipedia's 216). The bow's roof slopes from its parapet
    up to the shaft (the north-east photograph), not flat as OSM tags it. Plans: OSM, to about a metre. Chifley
    South's podium (RL 61.1) and setbacks: the planning report. Its top: CTBUH's 168 m above the square, RL 194.5, at the
    masonry ends; the planning report's RL 221.8 is the approved envelope's highest point, and the photographs show the
    built tower well under Chifley Tower's 195 m shoulder.
  Read off photographs, scaled by the published heights: floor to floor 4.0 m (27 rows of windows from the colonnade to the
    shoulder), windows 1.7 by 2.1 m in bays of about 3.2 m; the colonnade (7 m, columns 3.5 m apart); the bays (6 m wide, 1 m
    proud); the fan (3 m radius); the cylinder (10 m across, its wheel 1.5 m over its roof); the lantern's fins (four, 3.75 m
    apart) and the pedestal's spine; the mast (two legs 1.8 m apart, braced, 28 m over the roof); the podium's storeys
    (plinth 1.2 m, shop storey to 6.5, granite band to 8, marble and glass to 19, band to 21.5, colonnade to 28, canopy to
    29.5, parapet 31); Chifley South's podium bays (6 on the square, as the report says), its mullions (about 1.5 m apart; drawn 3 m apart) and terraces.
  Colours: sampled from the photographs in sunlight: the tower's granite is a pale warm pink-beige, the bow's glass mid blue,
    the lantern green; the podium's pink granite, white marble and dark granite plinth; Chifley South's stone paler and
    yellower than Chifley Tower's, its glass pale blue.
Simplified: the punched windows are vertical glass strips behind a stone spandrel a floor (so a window's jambs show the
    body's colour, which is the face's average: see `punched`); mullions and the bow's mullions are left out, the bow's
    glass is a body with a pale band a floor; the bays' and cylinder's glazing likewise. The podium's shopfronts are a pane a
    bay. Chifley South is drawn as complete, though its facade, fit-out and plaza were still being finished at the end of 2026
    and a crane may stand on it; its terraces' planting is a strip of green. The roofs' plant is a box or two. The through-site
    link and laneway are not cut through. Uncertain: where the old podium was cut (taken along BASE's south edges), the
    wedge's height at its south end, Chifley South's terraces and top.

Coarser levels (tools/bake/lod.py): every body is a closed solid in the colour its face averages to from afar (the granite
    faces' stone and window glass by area, the bow's glass and bands); the windows, spandrels, bands and fins over it are cut
    into pieces under 28 m long, which the far level drops, so the far tower is the right colour block by block. The mast's
    legs and rod start inside the pedestal so each is over 32 m long, which the far level keeps.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.geometry.polygon import orient
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, ellipse, PAINT, LIT, DARK, GLASS

# ---- the frame: metres east (x) and north (y) of ORIGIN, z metres AHD; shifted into the city's frame at the end
ORIGIN = (151.2118, -33.8656)
# ground, m AHD: the NSW 5 m elevation model on a 10 m grid (x from -60 to 50, y from 30 down to -100)
GX, GY = np.arange(-60, 51, 10), np.arange(30, -101, -10)
GROUND = np.array([
    [24.50, 25.30, 25.53, 25.60, 26.01, 26.58, 26.97, 27.34, 27.76, 28.24, 28.73, 29.35],
    [24.99, 25.63, 25.64, 25.77, 26.25, 26.91, 27.40, 27.73, 28.13, 28.58, 29.06, 29.66],
    [25.11, 25.69, 25.74, 25.95, 26.35, 26.82, 27.40, 28.05, 28.55, 28.92, 29.40, 29.91],
    [25.24, 25.68, 25.88, 26.13, 26.53, 26.95, 27.38, 27.89, 28.58, 29.24, 29.73, 30.24],
    [25.59, 25.84, 26.00, 26.28, 26.62, 26.96, 27.28, 27.65, 28.23, 29.21, 30.06, 30.62],
    [25.80, 25.94, 26.09, 26.30, 26.59, 26.88, 27.19, 27.76, 28.54, 29.38, 30.44, 31.25],
    [25.80, 25.96, 26.08, 26.19, 26.47, 26.78, 27.30, 28.08, 28.89, 29.71, 30.78, 31.65],
    [25.75, 25.95, 25.99, 26.21, 26.56, 27.20, 28.01, 28.82, 29.63, 30.53, 31.65, 31.95],
    [25.77, 25.84, 25.88, 26.13, 26.73, 27.53, 28.35, 29.16, 29.97, 30.85, 31.96, 32.18],
    [25.58, 25.68, 25.79, 26.21, 27.01, 27.83, 28.65, 29.48, 30.30, 31.13, 32.07, 32.32],
    [25.70, 25.86, 25.87, 26.34, 27.25, 28.11, 28.97, 29.83, 30.64, 31.26, 32.01, 32.41],
    [26.37, 26.88, 26.83, 27.15, 27.87, 28.60, 29.44, 30.24, 30.89, 31.42, 32.13, 32.43],
    [26.53, 27.22, 27.77, 28.19, 28.65, 29.23, 29.86, 30.50, 31.12, 31.58, 32.19, 32.47],
    [26.67, 27.48, 27.88, 28.33, 28.87, 29.46, 30.10, 30.70, 31.24, 31.73, 32.17, 32.43]])
ZB = 24.0                       # every wall goes down to here, 1.6 m below the lowest ground on the site (Phillip Street)
Z0 = 26.5                       # the tower's entry on Phillip Street and Chifley Square (RL 26.47): heights below are above it
# ---- plans (OSM, metres from ORIGIN; see the header)
SITE = [(-21.7, 18.8), (-15.7, 16.0), (-15.7, 19.0), (-13.5, 18.6), (-11.3, 21.8), (-9.0, 23.8), (-6.3, 24.9), (-3.3, 25.1),
        (0.0, 24.1), (2.2, 22.5), (4.1, 20.1), (5.3, 16.3), (7.5, 16.0), (7.2, 13.6), (14.8, 12.4), (14.2, 6.8), (17.2, 6.4),
        (15.8, -4.7), (24.4, -5.4), (19.7, -45.7), (36.9, -47.8), (35.0, -64.9), (30.9, -84.7), (28.8, -84.3), (28.1, -87.4),
        (26.7, -87.2), (26.1, -91.4), (-18.6, -84.4), (-18.3, -71.1), (-19.1, -66.1), (-21.3, -57.1), (-26.3, -49.1),
        (-31.3, -42.6), (-37.3, -37.4), (-45.3, -32.5)]
BASE = [(7.5, 16.0), (-15.7, 19.0), (-16.1, 11.3), (-20.3, 11.8), (-26.1, -29.3), (-0.5, -32.9), (-2.7, -51.2), (9.8, -52.7),
        (17.2, 6.4), (14.2, 6.8), (14.8, 12.4), (7.2, 13.6)]
BOW_C, BOW_R = (-47.24, -15.81), 62.37          # the circle through OSM's bow points (12.3, -34.4), (15.0, -11.7), (9.5, 10.1)
BOW_A = (math.degrees(math.atan2(-34.4 + 15.81, 12.3 + 47.24)), math.degrees(math.atan2(10.1 + 15.81, 9.5 + 47.24)))
BOW_N = 10                      # segments of the bow
SPLIT = [(2.0, -40.0), (7.5, 16.0)]             # MAIN's east edge, produced: the line between the stone shaft and the bow
MAIN = [(-15.7, 19.0), (-16.1, 11.3), (-21.3, -29.9), (2.7, -33.1), (7.5, 16.0)]   # its south edge carried out to SHAFT's (see the header)
LANTERN = [(-10.0, 18.2), (-12.7, -1.0), (0.0, -2.7), (2.6, 16.6)]
PEDESTAL = [(-7.9, 17.9), (-10.2, 0.5), (-1.7, -0.6), (0.5, 16.9)]
WEDGE = [(-15.7, 16.0), (-21.0, 16.5), (-34.4, -9.4), (-29.2, -19.9), (-30.4, -22.4), (-25.5, -24.3), (-20.3, 11.8), (-16.1, 11.3)]
CYL = (-31.3, -16.0, 5.0)       # the cylinder: OSM's lobe on WEDGE, 9 m across, widened to the 10 m of the photographs
DRUM = (-3.3, 18.3, 6.9)        # the drum on Bent Street: SITE's lobe, centre and radius
# ---- heights above Z0 (OSM's parts and Wikipedia; see the header)
H = dict(podium=31.0, base=85.0, wedge=135.0, bow=183.0, main=195.0, lantern=210.0, top=216.0, tip=244.0)
F, L0 = 4.0, 9.0                # floor to floor; the lobby's height: the first window sill is L0 + 0.9 above Z0
SILL, WIN = 0.9, 2.1            # a window's sill above its floor and its height
COLON = 7.0                     # the colonnade storey over the base block, under the bow
# ---- Chifley South (planning report, CTBUH, photographs)
CUT = [(-70.0, -31.5), (-26.1, -29.3), (-0.5, -32.9), (-2.7, -51.2), (9.8, -52.7), (40.0, -55.0)]   # where the old podium was cut
CS_POD = 61.1                   # the podium's top, RL
CS_F = 4.0
CS_TOPS = [194.5, 190.5, 186.5, 182.5]          # the roofs of the tower's strips from south to north: the south masonry 8 m deep
                                                # at 168 m over the square, the rest in three terraces a storey apart
HUNTER = [(-18.6, -84.4), (26.1, -91.4)]        # the Hunter Street boundary

STONE = '#cdbcab'               # Chifley Tower's granite in sun ("Chifley Tower 2017", the north-east view): #c9b6a3 to #d8c6b4
TGLASS = '#2e3a48'              # its punched windows, dark blue
AVG = '#bbaea2'                 # a granite face from afar: stone and window glass by area (72 : 28)
BOWGLASS = '#58779a'            # the bow's blue glass
BOWBAND = '#b9c1c7'             # the bow's pale spandrel bands
BOWAVG = '#6f88a4'              # the bow from afar
BAYGLASS = '#7d9db6'            # the glazed bays, paler and more reflective
MULLION = '#e3e1da'             # the bays' white frames and bands
CYLGLASS = '#8aaec6'            # the cylinder
LANTERN_G = '#5e8f87'           # the lantern's green glass
STEEL = '#c8cbcc'               # mast, wheel, fins' edges
ROOF = '#8a867f'
BOWROOF = '#7b8086'              # the bow's sloping roof: ribbed metal, grey (north-east view; darker in the orthophoto's shade)
PLANT = '#a9a7a0'
PINK = '#c3a392'                # the podium's pink granite ("(1)Chifley Plaza Hunter Street")
MARBLE = '#e5e3de'              # its white marble piers
PLINTH = '#5f5852'              # its dark granite plinth
PGLASS = '#33404c'              # its glass
CANOPY = '#3d3f43'              # its canopy
CS_STONE = '#dacdb6'            # Chifley South's stone (Bates Smart's photographs: paler, yellower)
CS_GLASS = '#93b3ca'            # its pale blue glass
CS_FIN = '#c3c8cb'              # its silver mullions
CS_AVG = '#c9bfad'              # its masonry faces from afar
CS_GAVG = '#9fb8c9'             # its glass faces from afar
GREEN = '#5d7246'               # terraces' planting
BEACON = '#ff3b2b'              # the aviation light on the mast


def ground(x, y):
    """Ground (m AHD) at a point: bilinear in the elevation model's grid."""
    i = np.clip((x - GX[0]) / 10, 0, len(GX) - 1.001); j = np.clip((GY[0] - y) / 10, 0, len(GY) - 1.001)
    i0, j0 = int(i), int(j); a, b = i - i0, j - j0; g = GROUND
    return (g[j0, i0] * (1 - a) + g[j0, i0 + 1] * a) * (1 - b) + (g[j0 + 1, i0] * (1 - a) + g[j0 + 1, i0 + 1] * a) * b


def frame(x, y, N, z=0.0):
    """A Wall (cities/painted.py) in the model's frame, standing at (x, y) and facing N (a unit (x, y) vector), w above z."""
    o = Wall.__new__(Wall); o.O = np.array([x, y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


class Flat(Wall):
    """A frame lying on the ground: u is x, w is y and d is z, so relief() extrudes a plan (holes and all) between heights."""
    def __init__(s): pass
    def P(s, u, w, d):
        u, w, d = (np.asarray(v, 'f8') for v in np.broadcast_arrays(u, w, d)); return np.stack([u, w, d], -1)


FLAT = Flat()


def slab(m, poly, z0, z1):
    """A plan outline (a shapely Polygon or MultiPolygon, holes allowed) extruded from z0 to z1."""
    if not poly.is_empty: FLAT.relief(m, poly, z1, z0)


def ring(m, cx, cy, r0, r1, z0, z1, n=24):
    """A round wall between radii r0 and r1, from z0 to z1."""
    slab(m, Point(cx, cy).buffer(r1, n // 4).difference(Point(cx, cy).buffer(r0, n // 4)), z0, z1)


def largest(g):
    """The largest polygon of a shapely result (an intersection may bring stray lines and slivers)."""
    ps = [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon'] or [q for h in getattr(g, 'geoms', [g]) for q in getattr(h, 'geoms', []) if q.geom_type == 'Polygon']
    return max(ps, key=lambda q: q.area)


def edges(poly, outer=None, least=2.5, inside=False, hide=None):
    """The outward faces of a plan: (Wall frame at the edge's start, length) for each edge of its outline (anticlockwise)
    at least `least` long and, given `outer`, lying on outer's outline (so faces between two volumes are left out), or with
    inside, not on it; given `hide`, faces looking into it are left out."""
    P = orient(Polygon(poly) if not isinstance(poly, Polygon) else poly, 1.0); c = np.asarray(P.exterior.coords)
    out = []
    for a, b in zip(c[:-1], c[1:]):
        L = float(np.hypot(*(b - a)))
        if L < least: continue
        if outer is not None and (outer.exterior.distance(Point((a + b) / 2)) > .3) != inside: continue
        t = (b - a) / L
        if hide is not None and hide.contains(Point((a + b) / 2 + np.array([t[1], -t[0]]) * 1.0)): continue
        out.append((frame(a[0], a[1], (t[1], -t[0])), L))
    return out


def chunks(u0, u1, most=28.0):
    """[u0, u1] cut into equal pieces no longer than `most` (the far level drops pieces under 32 m: see the header)."""
    n = max(1, math.ceil((u1 - u0) / most - 1e-9)); s = np.linspace(u0, u1, n + 1); return list(zip(s[:-1], s[1:]))


def floors(z0, z1, f=F):
    """Floor levels from z0 by f, each with a whole storey under z1."""
    return [z0 + k * f for k in range(int((z1 - z0) / f + 1e-6))]


def punched(C, region, outer, z0, z1, zf, bay=3.2, win=1.7, keys=('avg', 'tglass', 'stone'), body=True, f=F, sill=SILL, wh=WIN, inside=False, hide=None):
    """A granite face with punched windows over `region` (a plan) from z0 to z1, floors from zf: a body in the face's
    average colour set 0.25 m back, on each outer face a glass strip for each column of windows (cut every seven floors)
    and over them a stone spandrel a floor, the stone sill course under the first windows and the parapet over the last.
    With inside, the faces are those not on outer's outline (above a podium, say), and no body."""
    avg, tg, st = (C[k] for k in keys); R = Polygon(region) if not isinstance(region, Polygon) else region
    if body: slab(avg, R.buffer(-.25, join_style=2), z0, z1)
    fl = floors(zf, z1 - 1.0, f)
    if not fl: return
    top = fl[-1] + sill + wh
    for W, L in edges(R, outer, inside=inside, hide=hide):
        n = max(1, round(L / bay)); b = L / n; w = min(win, b - .9)
        for k in range(n):
            c = (k + .5) * b
            for g0, g1 in chunks(fl[0] + sill - .05, top + .05, 7 * f):
                W.box(tg, c - w / 2, c + w / 2, g0, g1, -.25, -.12)
        for u0, u1 in chunks(0.0, L):
            W.box(st, u0, u1, z0, fl[0] + sill, -.25, .03)                                    # below the first windows
            for zz in fl[:-1]: W.box(st, u0, u1, zz + sill + wh, zz + f + sill, -.25, .03)    # spandrels
            W.box(st, u0, u1, top, z1, -.25, .03)                                             # the parapet


def bands(C, W, L, z0, z1, zf, f=F, band=.75, key='bowband', most=6.0):
    """Pale bands a floor across a glass face (bow, bays, cylinder): each over the floor slab, under 0.8 m tall and cut
    into pieces under 6.4 m, so the middle level (tools/bake/lod.py) drops them and keeps the glass body's own colour."""
    for zz in floors(zf, z1, f):
        for u0, u1 in chunks(0.0, L, most): W.box(C[key], u0, u1, zz - band / 2, zz + band / 2, -.05, .1)


# ------------------------------------------------------------------ Chifley Tower
def shaft_plan():
    """SHAFT (OSM 232505740) with its bow drawn as an arc, and the bow's part east of SPLIT."""
    t = np.radians(np.linspace(BOW_A[1], BOW_A[0], BOW_N + 1)); arc = [(BOW_C[0] + BOW_R * math.cos(a), BOW_C[1] + BOW_R * math.sin(a)) for a in t]
    S = Polygon([(-20.3, 11.8), (-16.1, 11.3), (-15.7, 19.0), (7.5, 16.0), (7.2, 13.6), (9.9, 13.1)] + arc + [(-26.1, -29.3)]).buffer(0)
    (ax, ay), (bx, by) = SPLIT; d = np.array([bx - ax, by - ay]); d /= np.linalg.norm(d); n = np.array([d[1], -d[0]])      # n points east
    east = Polygon([np.array(SPLIT[0]) - d * 50, np.array(SPLIT[1]) + d * 50, np.array(SPLIT[1]) + d * 50 + n * 60, np.array(SPLIT[0]) - d * 50 + n * 60])
    return S, largest(S.intersection(east)), largest(S.difference(east))


def base_block(C):
    """The base block to 85 m (BASE), punched granite; the colonnade storey over it under the bow."""
    B = Polygon(BASE); site = Polygon(SITE)
    punched(C, B, site, ZB, Z0 + H['base'], Z0 + L0)
    punched(C, B, site, Z0 + H['podium'], Z0 + H['base'], Z0 + L0 + 6 * F, body=False, inside=True, hide=Polygon(WEDGE))     # the faces over the podium
    slab(C['stone'], B.buffer(.35, join_style=2).difference(B.buffer(-.3, join_style=2)), Z0 + H['base'] - 1.2, Z0 + H['base'])   # cornice


def shaft(C):
    """The shaft from the base block's top: granite with punched windows to 183 m west of the bow, and on to 195 m on MAIN;
    the bow, blue glass banded a floor, over a colonnade of round columns; the glazed bays up the north and south faces."""
    S, bow, stone = shaft_plan(); M = Polygon(MAIN); z85, z183, z195 = Z0 + H['base'], Z0 + H['bow'], Z0 + H['main']
    zf = Z0 + L0 + 19 * F                                                    # the floor at 85 m
    punched(C, stone, S, z85, z183, zf)
    punched(C, M, M, z183, z195, zf + 24 * F)
    # the bow: a glass body from the colonnade's top, a band a floor; the colonnade under it
    zc = z85 + COLON
    slab(C['bowavg'], bow.buffer(-.2, join_style=2), zc, z183 - 2.0)
    slab(C['stone'], bow.difference(bow.buffer(-.8, join_style=2)), z183 - 2.0, z183)   # the bow's parapet band
    # its roof: dark ribbed metal sloping up from the parapet to the stone shaft (orthophoto; the north-east view)
    (ax, ay), (bx, by) = SPLIT; d = np.array([bx - ax, by - ay]); d /= np.linalg.norm(d); n = np.array([d[1], -d[0]])
    far = max(float((np.array(q) - SPLIT[0]) @ n) for q in bow.exterior.coords)
    rise = lambda x, y: z183 - .6 + (z195 - 2.0 - z183 + .6) * np.clip(1 - ((np.asarray(x) - ax) * n[0] + (np.asarray(y) - ay) * n[1]) / far, 0, 1)
    FLAT.relief(C['bowroof'], bow.buffer(-.7, join_style=2), rise, z183 - 2.0, g=3.0)
    slab(C['stone'], bow.buffer(-.2, join_style=2), zc - 1.2, zc)            # the floor over the colonnade
    slab(C['pglass'], bow.buffer(-2.8, join_style=2), z85, zc - 1.2)          # the glass wall behind the columns
    for W, L in edges(bow, S, least=1.0):
        bands(C, W, L, zc, z183 - 2.0, zc + F)
        n = max(1, round(L / 3.5))
        for k in range(n + 1):                                               # round columns, 1 m across, 1 m in from the face
            p = W.P((k / n) * L, 0, -1.0)
            C['stone'].beam(p + [0, 0, z85], p + [0, 0, zc - 1.2], np.array([1., 0, 0]), .9, .9)
    # the glazed bays up the middle of the north and south faces: a glass body 6 m wide, 1 m proud, chamfered, white bands
    for (m, (a, b)), z1, fan in ((((-4.1, 17.5), ((-15.7, 19.0), (7.5, 16.0))), z183, False), (((-9.3, -31.5), ((12.3, -34.4), (-26.1, -29.3))), z195 - 5.0, True)):
        a, b, m = np.array(a), np.array(b), np.array(m); t = (b - a) / np.linalg.norm(b - a); n = np.array([t[1], -t[0]])
        q = [m - t * 3.0 - n * .3, m - t * 3.0 + n * .4, m - t * 2.4 + n * 1.0, m + t * 2.4 + n * 1.0, m + t * 3.0 + n * .4, m + t * 3.0 - n * .3]
        P = Polygon(q); slab(C['bayglass'], P, z85, z1); slab(C['mullion'], P.buffer(.12, join_style=2), z1, z1 + 1.0)
        for W, L in edges(P, least=1.0): bands(C, W, L, zf, z1, zf, key='mullion', band=.5)
        W = frame(m[0], m[1], n)
        for s in (-1.2, 1.2):                                                # two white mullions up the bay's face
            for g0, g1 in chunks(z85, z1, 26.0): W.box(C['mullion'], s - .15, s + .15, g0, g1, 1.0, 1.12)
        if fan:                                                              # the south bay's fan: a half disc of glass in a stone arch
            W.relief(C['bayglass'], ellipse(0, z1 + 1.0, 3.0, 3.0, 16, 0, 180), .25, -.1)
            W.relief(C['stone'], ellipse(0, z1 + 1.0, 3.6, 3.6, 16, 0, 180).difference(ellipse(0, z1 + 1.0, 3.0, 3.0, 16, 0, 180)), .35, -.1)
    # roofs: the bow's and the west strip's at 183 m, MAIN's at 195 m with its plant deck
    slab(C['roof'], S.difference(M).buffer(-.6, join_style=2), z183 - 1.0, z183 - .4)
    slab(C['roof'], M.buffer(-.6, join_style=2).difference(Polygon(LANTERN)), z195 - 1.0, z195 - .4)
    slab(C['plant'], Polygon([(-17.0, -25.0), (-1.5, -26.6), (-0.2, -7.0), (-14.8, -5.2)]), z195 - 1.0, z195 + 1.8)


def wedge(C):
    """The Phillip Street wing to 135 m (WEDGE), punched granite, and the glass cylinder against it from the podium's roof,
    banded a floor, its wheel over its roof."""
    Wd = Polygon(WEDGE); cx, cy, r = CYL; cyl = Point(cx, cy).buffer(r, 4)
    punched(C, Wd.difference(cyl), Polygon(SITE), ZB, Z0 + H['wedge'], Z0 + L0)
    punched(C, Wd.difference(cyl), Polygon(SITE), Z0 + H['podium'], Z0 + H['wedge'], Z0 + L0 + 6 * F, body=False, inside=True, hide=Polygon(BASE).union(cyl))
    z0, z1 = Z0 + H['podium'], Z0 + H['wedge']
    slab(C['cylglass'], cyl, z0, z1 - 1.0); slab(C['stone'], Point(cx, cy).buffer(r + .3, 4), z1 - 1.0, z1)
    for W, L in edges(cyl, least=.5): bands(C, W, L, z0, z1 - 2.0, Z0 + L0 + 6 * F, band=.5)
    # the wheel: a steel ring 6 m across on four posts, four spokes to a hub
    zw = z1 + 1.5
    ring(C['steel'], cx, cy, 2.75, 3.05, zw - .2, zw + .2, 24)
    for k in range(4):
        a = math.radians(45 + 90 * k); e = np.array([math.cos(a), math.sin(a), 0.])
        C['steel'].beam(np.array([cx, cy, zw]), np.array([cx, cy, zw]) + e * 2.9, np.array([0, 0, 1.]), .22, .22)
        p = np.array([cx, cy, 0.]) + e * 2.9; C['steel'].beam(p + [0, 0, z1], p + [0, 0, zw - .1], e, .2, .2)
    slab(C['steel'], Point(cx, cy).buffer(.5, 2), zw - .3, zw + .3)


def crown(C):
    """The crown over MAIN: the lantern's green glass with four deep fins, the stone pedestal through it to the roof, the
    grooved spine on its north face, the lattice mast and its rod."""
    Lt, Pd = Polygon(LANTERN), Polygon(PEDESTAL); z195, z210, z216 = Z0 + H['main'], Z0 + H['lantern'], Z0 + H['top']
    slab(C['lantern'], Lt.buffer(-.9, join_style=2), z195, z210)
    for k in range(1, 5):
        zz = z195 + k * 3.75
        slab(C['mullion'], Lt.buffer(.4 if k < 4 else .2, join_style=2).difference(Pd), zz - .35, zz)
    slab(C['stone'], Pd, z195, z216)
    slab(C['stone'], Pd.buffer(-1.5, join_style=2), z216, z216 + 3.0)        # the top step, carrying the mast
    slab(C['roof'], Lt.buffer(-1.0, join_style=2).difference(Pd), z210 - .3, z210 + .2)
    # the spine: the north bay carried on up in stone from the bow's top to the mast's step, 1 m proud of the shaft and the
    # pedestal, a grid of small windows at its foot and two grooves above (the north-east view)
    (ax, ay), (bx, by) = (-15.7, 19.0), (7.5, 16.0); t = np.array([bx - ax, by - ay]); L = float(np.linalg.norm(t)); t /= L
    W = frame(ax, ay, (t[1], -t[0])); c = L / 2; z183 = Z0 + H['bow']
    W.box(C['stone'], c - 2.6, c + 2.6, z183, z216 + 3.0, -.5, 1.0)
    for i in (-1, 0, 1):
        for k in range(4): W.box(C['tglass'], c + i * 1.4 - .4, c + i * 1.4 + .4, z183 + 2.0 + k * 2.6, z183 + 3.4 + k * 2.6, .9, 1.08)
    for s_ in (-.7, .7): W.box(C['roof'], c + s_ - .15, c + s_ + .15, z183 + 13.0, z216 + 2.5, .95, 1.1)
    # the mast: two legs 1.8 m apart, braced, each run down into the pedestal so it is over 32 m long; the rod between them
    cx, cy = np.array(PEDESTAL).mean(0); e = np.array([t[0], t[1], 0.]); zt = Z0 + H['tip']   # the legs side by side, east to west
    for s in (-.9, .9):
        p = np.array([cx, cy, 0.]) + e * s; C['steel'].beam(p + [0, 0, z216 - 14.0], p + [0, 0, zt - 3.0], e, .45, .45)
    zz = z216 + 3.0; k = 0
    while zz < zt - 6.0:
        s = 1 if k % 2 == 0 else -1; p0 = np.array([cx, cy, zz]) - e * .9 * s; p1 = np.array([cx, cy, zz + 3.0]) + e * .9 * s
        C['steel'].beam(p0, p1, np.array([0, 0, 1.]), .2, .2); C['steel'].beam(p1 - e * 1.8 * s, p1, np.array([0, 0, 1.]), .2, .2)
        zz += 3.0; k += 1
    C['steel'].beam(np.array([cx, cy, z216 - 10.0]), np.array([cx, cy, zt]), e, .25, .25)
    slab(C['beacon'], Point(cx, cy).buffer(.35, 2), zt - 3.6, zt - 3.0)


def podium(C):
    """What is left of the old podium (Chifley Plaza) north of the cut: along Phillip Street, round the base block's east
    side and the drum on Bent Street, to 31 m: plinth, pink granite piers and shopfronts, granite band, marble piers between
    two-storey glass bays, granite band, colonnade, canopy, parapet. Its roof a deck."""
    site = Polygon(SITE); cut = Polygon(CUT + [(40.0, 60.0), (-70.0, 60.0)])
    Ps = site.intersection(cut).difference(Polygon(BASE)).difference(Polygon(WEDGE)).buffer(-.05, join_style=2).buffer(0)
    for P in (q for q in getattr(Ps, 'geoms', [Ps]) if q.geom_type == 'Polygon' and q.area > 4.0): podium_part(C, P, site.intersection(cut).buffer(0))


def podium_part(C, P, outer):
    """One piece of the podium (see podium())."""
    z = lambda h: Z0 + h; zt = z(H['podium'])
    slab(C['podavg'], P.buffer(-.4, join_style=2), ZB, zt - 1.0)
    slab(C['canopy'], P.buffer(-.4, join_style=2), zt - 1.0, zt - .6)
    for W, L in edges(P, outer, least=1.5):
        n = max(1, round(L / 6.5)); b = L / n
        for u0, u1 in chunks(0.0, L):
            W.box(C['plinth'], u0, u1, ZB, z(1.2), -.4, .15)
            W.box(C['pink'], u0, u1, z(6.5), z(8.0), -.4, .15)
            W.box(C['pink'], u0, u1, z(19.0), z(21.5), -.4, .15)
            W.box(C['canopy'], u0, u1, z(27.6), z(29.0), -.4, .35)             # the canopy's edge
            W.box(C['pink'], u0, u1, z(29.0), zt, -.4, .1)                    # parapet
        for k in range(n):
            c = (k + .5) * b; w = b - 1.6
            W.box(C['pglass'], c - w / 2, c + w / 2, z(1.2), z(6.5), -.4, -.2)
            W.box(C['pglass'], c - w / 2, c + w / 2, z(8.0), z(19.0), -.4, -.2)
            W.box(C['pglass'], c - w / 2 - .2, c + w / 2 + .2, z(21.5), z(27.6), -2.0, -1.8)   # behind the colonnade
        for k in range(n + 1):
            u = min(max(k * b, .6), L - .6)
            W.box(C['pink'], u - .6, u + .6, z(1.2), z(6.5), -.4, .1)
            W.box(C['marble'], u - .6, u + .6, z(8.0), z(19.0), -.4, .1)
            W.box(C['marble'], u - .5, u + .5, z(21.5), z(27.6), -1.0, 0.0)  # the colonnade's piers
    slab(C['roof'], P.buffer(-1.0, join_style=2), zt - .6, zt - .3)


# ------------------------------------------------------------------ Chifley South
def south_plans():
    site = Polygon(SITE); cut = Polygon(CUT + [(40.0, -120.0), (-70.0, -120.0)])
    lot = site.intersection(cut).buffer(0)
    (ax, ay), (bx, by) = HUNTER; t = np.array([bx - ax, by - ay]); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]])      # n points north
    hunter = Polygon([np.array(HUNTER[0]) - t * 80 + n * 8.0, np.array(HUNTER[1]) + t * 80 + n * 8.0, np.array(HUNTER[1]) + t * 80 + n * 80, np.array(HUNTER[0]) - t * 80 + n * 80])
    T = lot.buffer(-6.0, join_style=2).intersection(hunter).intersection(rect(-60, -120, 27.0, -57.5)).buffer(0)
    T = largest(T)
    return lot, T.simplify(.2)


def chifley_south(C):
    """Chifley South (see the header): the podium to RL 61.1, a stone frame round recessed glass; the tower to RL 194.5 at
    its masonry north and south ends, between them the glass east and west faces with silver mullions, the glass stepping
    down northward at the top in planted terraces."""
    lot, T = south_plans(); x0, y0, x1, y1 = T.bounds
    # the podium: a body, glass a storey pair in each bay behind stone piers and floor bands
    slab(C['cs_avg'], lot.buffer(-.4, join_style=2), ZB, CS_POD)
    slab(C['cs_stone'], lot.buffer(-.4, join_style=2).difference(T.buffer(.3, join_style=2)), CS_POD - .2, CS_POD + .4)
    lvls = [Z0 + 7.5] + [Z0 + 7.5 + 4.5 * k for k in range(1, 7)]
    for W, L in edges(lot, Polygon(SITE), least=1.5):
        n = max(1, round(L / 7.0)); b = L / n
        for k in range(n):
            c = (k + .5) * b
            for g0, g1 in ((ZB, Z0 + 7.5), (Z0 + 7.5, Z0 + 21.0), (Z0 + 21.0, CS_POD - 1.5)):
                W.box(C['cs_glass'], c - b / 2 + .7, c + b / 2 - .7, g0, g1, -.4, -.25)
        for k in range(n + 1):
            u = min(max(k * b, .7), L - .7)
            for g0, g1 in chunks(ZB, CS_POD + .4, 26.0): W.box(C['cs_stone'], u - .7, u + .7, g0, g1, -.4, .3)
        for u0, u1 in chunks(0.0, L, 6.0):                                      # floor bands, dropped at the middle level
            for zz in lvls[1:]: W.box(C['cs_stone'], u0, u1, zz - .35, zz + .35, -.4, .15)
        for u0, u1 in chunks(0.0, L): W.box(C['cs_stone'], u0, u1, CS_POD - 1.5, CS_POD + .4, -.4, .3)
    # the tower, in strips from south to north, the south one the highest and the others stepping down in terraces; its
    # north and south faces masonry, its east and west faces glass
    edgesT = [y0] + [y0 + 8.0 + (y1 - y0 - 8.0) * k / 3 for k in range(4)]
    strips = [largest(T.intersection(rect(-80, a, 80, b))) for a, b in zip(edgesT[:-1], edgesT[1:])]
    for i, (S_, top) in enumerate(zip(strips, CS_TOPS)):
        slab(C['cs_gavg'], S_, CS_POD, top)
        slab(C['cs_stone'], S_.buffer(.15, join_style=2), top, top + .6)                        # the terrace's stone edge
        if i: slab(C['green'], S_.buffer(-1.2, join_style=2).intersection(rect(-80, -200, 80, S_.bounds[1] + 3.0)), top + .6, top + 1.3)
        nxt = CS_TOPS[i + 1] if i + 1 < len(CS_TOPS) else CS_POD
        for W, L in edges(S_, least=1.0):
            n = W.N[:2]; on = T.exterior.distance(Point(W.P(L / 2, 0, 0)[:2])) < .3
            if not on and n[1] < .5: continue                                    # faces between strips other than risers
            z0 = CS_POD if on else nxt
            if on and abs(n[1]) > .6:                                            # masonry: stone backing, windows, spandrels
                W.box(C['cs_avg'], 0, L, z0, top, -.05, .2)
                fl = floors(CS_POD + 1.0, top - 1.0, CS_F); nb = max(1, round(L / 3.0)); bw = L / nb
                for k in range(nb):
                    for g0, g1 in chunks(fl[0] + .6, fl[-1] + 3.4, 7 * CS_F): W.box(C['cs_glass'], (k + .5) * bw - .75, (k + .5) * bw + .75, g0, g1, .2, .32)
                for u0, u1 in chunks(0.0, L):
                    W.box(C['cs_stone'], u0, u1, z0, fl[0] + .6, .2, .45)
                    for zz in fl[:-1]: W.box(C['cs_stone'], u0, u1, zz + 3.4, zz + CS_F + .6, .2, .45)
                    W.box(C['cs_stone'], u0, u1, fl[-1] + 3.4, top, .2, .45)
            else:                                                                # glass: a band a floor, a silver mullion every 3 m
                bands(C, W, L, z0, top, CS_POD + CS_F, f=CS_F, band=.6, key='cs_stone') if on else None
                for k in range(1, int(L / 3.0)):
                    for g0, g1 in chunks(z0, top, 7 * CS_F): W.box(C['cs_fin'], k * 3.0 - .1, k * 3.0 + .1, g0, g1, -.05, .3)
    # roof plant on the south strip
    slab(C['plant'], strips[0].buffer(-2.5, join_style=2), CS_TOPS[0] + .6, CS_TOPS[0] + 3.0)


def chifley_tower():
    p = Paint()
    C = dict(stone=p(STONE), avg=p(AVG), tglass=p(TGLASS, GLASS), bowavg=p(BOWAVG), bowband=p(BOWBAND), bayglass=p(BAYGLASS, GLASS),
             mullion=p(MULLION), cylglass=p(CYLGLASS, GLASS), lantern=p(LANTERN_G, GLASS), steel=p(STEEL), roof=p(ROOF), bowroof=p(BOWROOF), plant=p(PLANT),
             pink=p(PINK), marble=p(MARBLE), plinth=p(PLINTH), pglass=p(PGLASS, GLASS), canopy=p(CANOPY), beacon=p(BEACON, LIT),
             podavg=p(PINK))
    base_block(C); shaft(C); wedge(C); crown(C); podium(C)
    q = Paint()
    S = dict(cs_stone=q(CS_STONE), cs_glass=q(CS_GLASS, GLASS), cs_fin=q(CS_FIN), cs_avg=q(CS_AVG), cs_gavg=q(CS_GAVG, GLASS),
             green=q(GREEN), plant=q(PLANT))
    chifley_south(S)
    ox, oy = (float(v) for v in fwd(*ORIGIN))
    return [(n, k, V + np.array([ox, oy, 0.]), Fc, *rest) for n, k, V, Fc, *rest in p.models('Chifley Tower') + q.models('Chifley South')]
