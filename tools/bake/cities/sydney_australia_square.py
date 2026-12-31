"""Australia Square, 264 George Street (Harry Seidler and Associates, with Pier Luigi Nervi as consulting engineer; the Plaza
Building 1961-64, the tower 1962-67): the whole city block between George, Bond, Pitt and Hunter Streets, hand-built as
painted pieces (cities/painted.py): the round tower, the plaza it stands on, which steps down from George Street to Pitt
Street, and the 13-storey Plaza Building on Pitt Street.

What it is, from the outside: a cylinder 42 m across and 170 m high, of white quartz-faced precast concrete. Twenty columns
stand proud of it, each a tapering fin (a flat face with splayed sides) that runs the full height and narrows as it rises; the
precast casings were the formwork for the concrete behind them. Between the columns the floors are rings: a band of glass of
four panes a bay, under it a darker sill band, over it a pale spandrel. The ground storey is an open colonnade: the lobby's
glass wall stands well back and the columns rise free from the plaza. The two storeys over it are taller than the rest. Two
plant floors break the rings with a deep dark recess, about a third and two thirds of the way up; at the top a taller band of
dark glass (the restaurant level) sits back between the columns under a plain coping that caps them all. The tower stands on
an upper plaza a little above George Street, over a two-storey podium; east of it the podium drops some 3.6 m to a lower plaza
with a round fountain, open to Pitt Street and to the Plaza Building, a slab on raking pilotis. Calder's black steel stabile
Crossed Blades (1967) stands on the upper plaza between the tower and the corner of George and Bond Streets.

Sources
  OpenStreetMap (fetched 2026-12 through the API's map call: Overpass was refusing work): the tower, way 26303631 (building:part,
    50 levels, height 170; a circle of radius 20.35 m fitted to its 42 nodes to within 0.06 m, whose centre is CENTRE); the
    podium and upper plaza, way 685763567 (building=retail, "Australia Square"), with the semicircular stairwell cut out of its
    George Street side (retaining wall 1238800899); the Plaza Building, way 279958931 (87-95 Pitt Street, 13 levels); the
    fountain's pool, way 544677633 (natural=water, 6.4 m across); two round planters, 1238800897 and 1238800898; the semicircle
    on the upper plaza's east side, 1238800906, and the walls round the car park ramp off Bond Street, 1238800902; Calder's
    Crossed Blades, node 11074387111. Overture's footprints here are these same OSM outlines (building 13200372-..., the
    podium; 89e47c7b-..., the Plaza Building; part 97264917-..., the tower).
  NSW 5 m elevation model (m AHD, sampled on a 10 m grid over the block, 2026-12): the upper plaza is flat at 12.45 (Z0) from
    George Street to 25 m east of the tower's centre; the lower plaza at 8.6 to 8.9 (ZL); George Street beside the tower 11.9 to
    12.2; Pitt Street 7.1 (Bond Street end) to 8.3 (Hunter Street end); Bond Street falls from 11.7 at George Street to 7.2 at
    Pitt Street, Hunter Street from 12.2 to 8.3. (The model is bare earth, but here the decks are what it calls ground.)
  Height, size and counts: 170 m high and 42 m across, 50 storeys, a 20 m core, 20 columns (Wikipedia, citing the NSW heritage
    listing and Seidler's office); 170 m to the top, 46 floors above ground and 4 below, highest occupied floor 153 m (CTBUH);
    171 m (Docomomo Australia). 170 m is used, from George Street (12.0 AHD) to the top of the coping. The diameter, 42 m, is
    taken across the columns' faces at the base: OSM's circle (20.35 m) is the spandrels' line within a few tenths. The restaurant
    (The Summit, now O Bar) is on level 47 and the observation floor 48 in the published numbering; the heritage listing puts
    both on 48. Crossed Blades is 36 ft 1 in (11.0 m) high (Calder Foundation); its 1967 maquette is 216 x 196 x 185 cm, so the
    full work stands on about 10 by 9.4 m. The Plaza Building is 13 storeys (Wikipedia; OSM).
  Photographs on Wikimedia Commons, matched by eye: "Australia Square building in George Street Sydney" and "Australia sq
    sydney" (2010, from the corner of George and Bond Streets: the floor count, the bands, the base, the Calder), "Australia
    Square 001" to "005" (2019: the columns' faces, the spandrels' two tones, the lobby soffit, Crossed Blades and its plaque),
    "(1)Australia Square-1", "(1)Australia Square and Calder statue", "Australia Square Sydney 2007" (the base from under the
    plaza's screen wall), "68-257 Australia Square Tower Sydney 1968" (the top, from the north-east), "68-09 Australia Square
    1 Sydney 1968" (the fountain and the Plaza Building's raking pilotis), "69-02 Australia Square 1, Sydney 1969" and "70-783
    Australia Square Sydney 1970" (the lower plaza, its walls, the pilotis), "Australia Square 1970 and 2023 (53261952434)"
    (the fountain then and now: its granite rim and jets), "Australia square" (the columns from below), "Sydney NSW 2000,
    Australia - panoramio (111)" (Bond Street: the podium's white screen wall and the Plaza Building's banded front).

What is measured and what is read off photographs
  Published: the height, the diameter, the column count; Crossed Blades' height. Plan and ground: from OpenStreetMap and the
    elevation model, to about half a metre.
  Counted off the 2010 photographs from George Street (scaled by the column pitch, 6.6 m at the base, and by the 170 m):
    the ground storey and two tall storeys over it; 11 typical floors; a plant floor; 15 typical floors; a second plant floor;
    13 typical floors; the restaurant band; the coping. That is 45 levels above the plaza against CTBUH's 46. The published
    numbers (level 47 for the restaurant) must count levels below the plaza or skip some; this does not try to follow them.
    The plant floors are where the photographs put them, about a third and two thirds of the way up. Floor-to-floor of the
    typical floors, 3.40 m, is what is left of the 170 m when the ground storey (9.0), the two tall storeys (5.6, 4.4), the
    plant floors (5.8, 5.0) and the crown (7.4) are taken off: each of those read off the photographs against the typical
    floors beside it, good to perhaps half a metre. The colonnade's height, 8.0 m to its
    soffit, is scaled in the George Street photograph by Crossed Blades' 11.0 m beside it.
  Read off photographs, good to a few tenths of a metre: the columns (a face 1.3 m wide at the base and 0.68 m at the top,
    standing 0.8 m proud of the spandrels at the base and 0.45 m at the top; read at the base, the middle and the top against
    the bay pitch), the band heights in a storey (sill 0.65, glass 1.55, spandrel 1.2), the lobby's glass 3.5 m behind the
    spandrels, the coping 2 m deep, the restaurant band 5.1 m.
Coarser forms (tools/bake/lod.py): the tower's floors are bays between the columns over a pale body, so that the middle form
keeps the spandrels on the body and the far one is the body itself, a pale drum, with its columns, the two dark plant floors
and the dark restaurant band; the Plaza Building keeps its floor slabs, pale, at every level.
Simplified or uncertain: the columns taper evenly, without the joints of the casings; the glass is one sheet a zone with the
mullions laid on it; no lobby fit-out (the Le Corbusier and Vasarely tapestries show through the glass in photographs). Which
way the columns stand is not published: one is put on each of the block's axes. The roof's plant, below the coping, is not seen
from the street and is a low drum here. The two U-shaped walls OSM draws, on George Street and east of the tower, are taken
to be stairwells down to the food court under the upper plaza, each open to the west; how the upper plaza steps down to the
lower one is not in OSM or the photographs found, and the podium's east face is left a plain wall with a seat along it (1970).
The Plaza Building's height is not published: 13 storeys, its open ground storey 6.3 m on raking V pilotis and twelve office
floors of 3.35 m, with a band and a ledge at each floor, is read off the 1968-70 photographs and Bond Street; its front is a
guess at a distance. Crossed Blades is four plates and an arch of the right size and stance.
The plaza's trees are left to the city's tree inventory.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.plan import snap

# ---- where it stands: the centre of the circle fitted to OSM way 26303631 (lon, lat). The model is built in a frame centred
# there, X east and Y north in metres (geo.fwd's axes), z in metres AHD; the plan points below were taken from OSM in it.
CENTRE = (151.2078120, -33.8649263)
Z0 = 12.45                      # the upper plaza (elevation model), the tower's ground floor
ZL = 8.85                       # the lower plaza (elevation model)
ZB = 5.0                        # every wall goes down to here: 2 m below the lowest street beside the block (Pitt at Bond, 7.1)
STREET_BOND_E = 6.95            # Bond Street at the car park ramp (elevation model)

# the podium and upper plaza (OSM 685763567), and the lower plaza between it, Bond and Hunter Streets and the Plaza Building
PODIUM = [(-28.06, 25.84), (-30.15, -1.68), (-26.07, -1.91), (-25.17, -2.32), (-24.44, -3.0), (-23.96, -3.92), (-23.81, -4.95),
          (-24.02, -5.97), (-24.56, -6.86), (-25.36, -7.52), (-26.34, -7.88), (-30.61, -7.68), (-31.71, -22.21), (-30.06, -22.36),
          (28.89, -27.75), (29.22, -23.78), (30.86, -3.45), (32.51, 16.88), (33.08, 23.81), (-23.75, 25.7)]
LOWER = [(33.08, 23.81), (46.55, 23.08), (48.03, 17.13), (49.44, 11.01), (59.62, 10.13), (60.96, 20.87), (79.88, 18.15),
         (73.71, -30.56), (54.85, -28.16), (54.9, -30.05), (28.89, -27.75), (29.22, -23.78), (30.86, -3.45), (32.51, 16.88)]
RAMP = [(46.55, 23.08), (60.96, 20.87), (59.62, 10.13), (49.44, 11.01), (48.03, 17.13)]     # inside retaining wall 1238800902
NICHE = [(-30.15, -1.68), (-26.07, -1.91), (-25.17, -2.32), (-24.44, -3.0), (-23.96, -3.92), (-23.81, -4.95), (-24.02, -5.97),
         (-24.56, -6.86), (-25.36, -7.52), (-26.34, -7.88), (-30.61, -7.68)]          # the George Street stairwell (1238800899)
WELL_E = [(22.17, -0.13), (25.53, -0.32), (26.28, -0.67), (26.87, -1.22), (27.27, -1.99), (27.39, -2.83), (27.22, -3.67),
          (26.77, -4.4), (26.11, -4.95), (25.3, -5.24), (21.8, -5.07)]               # the U of wall east of the tower (1238800906)
FOUNTAIN = (38.5, -4.85, 3.2)   # OSM 544677633: centre and radius
PLANTERS = [(46.25, -19.9, 1.95), (48.9, -26.6, 1.95)]                                  # OSM 1238800897, 1238800898
CALDER = (-21.8, 15.4, 35.0)    # Crossed Blades: its middle (OSM's node, 2 m nearer the tower, is on its tower side) and the
                                # bearing its arch runs along, square to the tower (photographs)

# ---- the tower
R_FACE0, R_FACE1 = 21.0, 20.65  # the columns' faces at the base (42 m across, published) and at the top (photographs)
R_SPAN = 20.2                   # the spandrels' face (OSM's circle, 20.35, is drawn round the whole)
R_SILL = 20.08                  # the darker sill band, a little behind
R_GLASS = 19.95                 # the glass
R_IN = 19.85                    # the spandrels' back, inside the glass
R_PLANT = 19.4                  # plant floors' louvres, deep in shadow
R_CROWN = 19.3                  # the restaurant's glass
R_LOBBY = 17.5                  # the lobby's glass wall, 3.5 m behind the columns' faces
N_COL = 20                      # columns (published)
A_COL = math.radians(-4.34)     # a column on the block's axes (George Street runs 4.34 deg west of north): not published
COL_FACE = (1.3, 0.68)          # the columns' face, base and top (photographs)
COL_BACK = (2.2, 1.2)           # their width where they meet the spandrels
TOP = 169.6                     # the top of the coping above Z0: 170 m above George Street (12.0)
T = 3.395                       # typical floor-to-floor: what the rest of the 170 m leaves (see the header)
# storeys above Z0: (floor, height, kind); the ground storey is the colonnade
STOREYS = [(9.0, 5.6, 'tall'), (14.6, 4.4, 'tall')]
_f = 19.0
for _kind, _n, _h in (('typ', 11, T), ('plant', 1, 5.8), ('typ', 15, T), ('plant', 1, 5.0), ('typ', 13, T)):
    for _ in range(_n): STOREYS.append((_f, _h, _kind)); _f += _h
CROWN = (_f, TOP)               # the restaurant band and the coping: 162.2 to 169.6 above Z0
LOBBY_TOP = 8.0                 # the colonnade's soffit; its band runs to the first floor, 9.0
SILL, GLASS_H = 0.65, 1.55      # in a typical storey: the sill band, then the glass, then the spandrel to the next floor

# ---- the Plaza Building (OSM 279958931): its corners, (X, Y) in the frame above
PB = dict(sw=(54.85, -28.16), se=(73.71, -30.56), nw=(60.96, 20.87), ne=(79.88, 18.15))
PB_W, PB_L = 19.0, 49.1         # across (west to east) and along (south to north)
PB_OPEN = 6.3                   # the open ground storey on its pilotis (photographs)
PB_FLOOR, PB_FLOORS = 3.35, 12  # twelve office floors over it (13 storeys, published)

# ---- colours, matched by eye to the photographs (2010 and 2019, sun and cloud)
COLUMN = '#ccc7b9'              # the quartz-faced precast columns: pale warm grey
SPANDREL = '#c3beb1'            # the spandrels, a shade darker
SILL_BAND = '#7b7870'           # the textured sill band under each window
SOFFIT = '#dad3c3'              # the colonnade's soffit and the coping's underside
TOWER_GLASS = '#2d3945'         # dark blue-grey glass
BODY = '#cdc9be'                # the body behind the bays: what the facade averages to from far off, pale, lit at night
MULLION = '#a7aaa9'             # silver mullions
LOUVRE = '#2a2c2e'              # plant floors' louvres, in shadow
CROWN_GLASS = '#394048'         # the restaurant's glass
ROOF = '#8d8c88'
CONCRETE = '#d3cfc4'            # the podium's white screen walls and the lower plaza's walls (Bond Street, 1970)
GRANITE = '#8e8b86'             # George Street's grey granite wall
PAVING = '#a0968b'              # porphyry pavers (2003)
ASPHALT = '#4a4a4c'
PB_CONCRETE = '#bab4a7'         # the Plaza Building's precast bands and pilotis
PB_GLASS = '#30363a'            # its darker glass
CALDER_BLACK = '#1d1d1f'
WATER = '#47626a'
JET = '#e6ecee'                 # the fountain's jets, white water
BRONZE = '#5f4b33'
PLANTING = '#56703f'
BEACON = '#ff2a1a'              # obstruction lights on the coping


def lwall(X, Y, N, z=0.0):
    """A Wall (cities/painted.py) in the local frame: standing at (X, Y), facing N (a unit (X, Y) vector), w above z."""
    o = Wall.__new__(Wall); o.O = np.array([X, Y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


def seg_wall(a, b):
    """The Wall along a line from a to b in plan (u from a toward b, facing its right-hand side, w is z AHD), and its length."""
    d = np.subtract(b, a); L = float(np.hypot(*d)); return lwall(a[0], a[1], (d[1] / L, -d[0] / L)), L


PLAN = lwall(0, 0, (0, -1), 0.0)    # a frame whose (u, -d) is (X, Y) and w is z AHD: for prisms drawn in plan


def plan_prism(m, ring, z0, z1, taper=1.0):
    ring = list(ring.exterior.coords)[:-1] if isinstance(ring, Polygon) else ring
    PLAN.prism(m, [(x, -y) for x, y in ring], z0, z1, taper)


def sweep(m, cx, cy, loop, n=40, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy), n facets round, its first corner at angle a0: loop is its
    profile (radius, z), a closed loop running out along the bottom and back along the top (a ring: inner bottom, outer bottom,
    outer top, inner top); a point of radius 0 is on the axis. Wound outward."""
    t = a0 + np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, zz in loop:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, zz)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, zz))); rings.append(list(range(k, k + n)))
    F = []
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(f)) == 3: F.append(f)
    m.add(np.array(V), np.array(F))


def disc(m, cx, cy, r, z0, z1, n=24, a0=0.0): sweep(m, cx, cy, [(0, z0), (r, z0), (r, z1), (0, z1)], n, a0)
def annulus(m, cx, cy, r0, r1, z0, z1, n=40, a0=0.0): sweep(m, cx, cy, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], n, a0)


def loft(m, lo, hi):
    """A closed solid between two horizontal rings of the same count, each anticlockwise seen from above: walls and caps."""
    import mapbox_earcut as earcut
    lo, hi = np.asarray(lo, 'f8'), np.asarray(hi, 'f8'); k = len(lo); a = np.arange(k); j = (a + 1) % k
    t = earcut.triangulate_float64(lo[:, :2], np.array([k], 'u4')).reshape(-1, 3)
    e = lo[t, :2]; up = ((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) > 0
    t = np.where(up[:, None], t, t[:, ::-1])                       # each looks up
    m.add(np.vstack([lo, hi]), np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3), t[:, ::-1], t + k]))


def polar(r, a): return np.array([r * math.cos(a), r * math.sin(a)])


# ------------------------------------------------------------------ the tower
def bays(m, z0, z1, r0, r1, h):
    """A band from z0 to z1 across each bay, a flat solid from the column beside it to the next, its back at r0 and its face
    at r1 at the bay's middle, its ends inside the columns (whose width at the spandrels is taken at h above Z0). Being
    under 0.8 m deep and a bay long, each of these is dropped from the far form, and the sills and the glass (in courses
    under 0.8 m) from the middle one too (tools/bake/lod.py), leaving the body behind them and the spandrels."""
    wb = COL_BACK[0] + (COL_BACK[1] - COL_BACK[0]) * h / TOP; hw = R_SPAN * math.sin(math.pi / N_COL) - wb / 2 + .15
    for k in range(N_COL):
        a = A_COL + 2 * math.pi * (k + .5) / N_COL; e, n = polar(1, a), polar(1, a + math.pi / 2)
        q = [e * r0 - n * hw, e * r1 - n * hw, e * r1 + n * hw, e * r0 + n * hw]
        loft(m, [(*p, z0) for p in q], [(*p, z1) for p in q])


def tower(C):
    z = lambda h: Z0 + h
    ang = [A_COL + 2 * math.pi * k / N_COL for k in range(N_COL)]
    # the colonnade: the lobby's glass wall and its mullions, the soffit over it
    disc(C['glass'], 0, 0, R_LOBBY, Z0 - .1, z(STOREYS[0][0]), 80, A_COL)
    for k in range(80):
        if k % 4 == 0: continue
        a = A_COL + 2 * math.pi * k / 80; p, q = polar(R_LOBBY - .05, a), polar(R_LOBBY + .08, a)
        C['mullion'].beam(np.array([*p, Z0]), np.array([*p, z(LOBBY_TOP)]), np.array([*(q - p), 0.]), .14, .2)
    annulus(C['soffit'], 0, 0, R_LOBBY - .2, R_SPAN, z(LOBBY_TOP), z(STOREYS[0][0]), 40, A_COL)
    # the storeys. Behind everything, a pale body a zone tall (between the plant floors), glass by its tint, which is all the
    # far form keeps of them; on it, bay by bay between the columns, a sill band, the glass and a spandrel, each a flat solid
    # too slight for the coarser forms (bays() says why). Plant floors' louvres stand deep behind, in place of the body.
    zones, start = [], STOREYS[0][0]
    for f, h, kind in STOREYS:
        sill = .5 if kind == 'tall' else .6 if kind == 'plant' else SILL
        head = 1.2 if kind == 'tall' else (2.0 if h > 5.5 else 1.8) if kind == 'plant' else h - SILL - GLASS_H
        bays(C['sill'], z(f), z(f + sill), R_IN, R_SILL, f)
        bays(C['spandrel'], z(f + h - head), z(f + h), R_IN, R_SPAN, f)
        if kind == 'plant':
            zones.append((start, f)); start = f + h
            disc(C['louvre'], 0, 0, R_PLANT, z(f), z(f + h), 40, A_COL)
        else:
            g0, g1 = f + sill, f + h - head; k = math.ceil((g1 - g0) / .78)
            for i in range(k): bays(C['glass'], z(g0 + (g1 - g0) * i / k), z(g0 + (g1 - g0) * (i + 1) / k), R_IN, R_GLASS, f)
    zones.append((start, CROWN[0]))
    for z0, z1 in zones:
        disc(C['body'], 0, 0, R_IN - .05, z(z0), z(z1), 40, A_COL)
        k = math.ceil((z1 - z0) / 30)                # mullions at the panes' joints, four panes a bay, in lengths under 30 m
        for i in range(k):
            w0, w1 = z(z0 + (z1 - z0) * i / k), z(z0 + (z1 - z0) * (i + 1) / k)
            for j in range(80):
                if j % 4 == 0: continue
                a = A_COL + 2 * math.pi * j / 80; p, q = polar(R_GLASS + .02, a), polar(R_GLASS + .17, a)
                C['mullion'].beam(np.array([*p, w0]), np.array([*p, w1]), np.array([*(q - p), 0.]), .07, .15)
    # the crown: a sill, the restaurant's glass set back between the columns and its mullions, the coping over all
    c0, c1 = CROWN; coping = c1 - 2.0
    bays(C['sill'], z(c0), z(c0 + .3), R_IN, R_SILL, c0)
    disc(C['crown'], 0, 0, R_CROWN, z(c0), z(coping), 80, A_COL)
    for k in range(80):
        if k % 4 == 0: continue
        a = A_COL + 2 * math.pi * k / 80; p, q = polar(R_CROWN - .03, a), polar(R_CROWN + .08, a)
        C['mullion'].beam(np.array([*p, z(c0 + .3)]), np.array([*p, z(coping)]), np.array([*(q - p), 0.]), .08, .11)
    sweep(C['column'], 0, 0, [(R_CROWN - .3, z(coping)), (R_FACE1 + .05, z(coping)), (R_FACE1 + .05, z(c1)), (R_CROWN - .3, z(c1))], 80, A_COL)
    sweep(C['soffit'], 0, 0, [(R_CROWN - .1, z(coping) - .15), (R_FACE1 - .05, z(coping) - .15), (R_FACE1 - .05, z(coping) + .05), (R_CROWN - .1, z(coping) + .05)], 80, A_COL)
    disc(C['roof'], 0, 0, R_CROWN - .2, z(coping) - .2, z(c1 - .6), 40, A_COL)
    disc(C['roof'], 0, 0, 9.0, z(c1 - .6), z(c1 - .2), 24)              # plant over the core, hidden behind the coping
    for k in range(4):                             # obstruction lights
        p = polar(R_FACE1 - .3, A_COL + math.pi / 2 * k + math.pi / N_COL)
        C['beacon'].beam(np.array([*p, z(c1)]), np.array([*p, z(c1 + .5)]), np.array([1., 0, 0]), .3, .3)
    # the columns: a flat face and splayed sides, tapering evenly from the plaza to the coping; at the colonnade a blade back
    # to the lobby's glass
    for a in ang:
        e, n = polar(1, a), polar(1, a + math.pi / 2)
        def section(h):
            t = h / TOP; wf = COL_FACE[0] + (COL_FACE[1] - COL_FACE[0]) * t; wb = COL_BACK[0] + (COL_BACK[1] - COL_BACK[0]) * t
            rf = R_FACE0 + (R_FACE1 - R_FACE0) * t
            pts = [e * (R_IN - .2) - n * wb / 2, e * R_SPAN - n * wb / 2, e * rf - n * wf / 2, e * rf + n * wf / 2, e * R_SPAN + n * wb / 2, e * (R_IN - .2) + n * wb / 2]
            return [(*p, z(h)) for p in pts]
        lo, hi = section(-.3), section(coping + .1)
        loft(C['column'], lo, hi)
        b = [e * (R_LOBBY - .1) - n * .4, e * (R_IN - .1) - n * .4, e * (R_IN - .1) + n * .4, e * (R_LOBBY - .1) + n * .4]
        loft(C['column'], [(*p, Z0 - .3) for p in b], [(*p, z(LOBBY_TOP)) for p in b])
        # its head under the soffit flares out along the ring ("Australia Square Sydney 2007")
        hd = lambda w: [e * (R_LOBBY - .1) - n * w, e * (R_SPAN - .1) - n * w, e * (R_SPAN - .1) + n * w, e * (R_LOBBY - .1) + n * w]
        loft(C['soffit'], [(*p, z(LOBBY_TOP - 1.8)) for p in hd(.45)], [(*p, z(LOBBY_TOP) + .01) for p in hd(1.5)])


# ------------------------------------------------------------------ the plazas
def plazas(C):
    up = Polygon(PODIUM); well = Polygon(WELL_E)
    deck = up.difference(well)
    plan_prism(C['concrete'], deck, ZB, Z0 - .05); plan_prism(C['paving'], deck, Z0 - .05, Z0)
    # the upper plaza's parapets on its street sides and over the lower plaza, with openings for the ways in
    edge = deck.exterior.difference(rect(-40, -19, -29, -9)).difference(rect(-21, 20, -10, 30))       # George Street, Bond Street
    edge = edge.difference(Polygon(NICHE).buffer(.6)).difference(well.buffer(.3))
    for seg in getattr(edge, 'geoms', [edge]):
        wall = seg.buffer(.18, cap_style=2).intersection(up.buffer(.05))
        for w in getattr(wall, 'geoms', [wall]):
            if w.area > .05: plan_prism(C['concrete'], w, Z0 - .1, Z0 + 1.1)
    for a, b in ((PODIUM[0], PODIUM[1]), (PODIUM[11], PODIUM[12])):
        Wg, L = seg_wall(a, b); Wg.box(C['granite'], 0, L, ZB, Z0 + 1.15, -.05, .12)            # George Street: the granite face
    # the two stairwells down to the food court under the upper plaza, each open to the west inside a U of wall
    stairwell(C, NICHE, Z0 - .3, Z0 - 3.4)
    stairwell(C, WELL_E, Z0, Z0 - 2.8)
    # the lower plaza (under the Plaza Building too), its seat ledge along the podium, parapets to Bond and Hunter Streets
    low = Polygon(LOWER)
    plan_prism(C['concrete'], low, ZB, ZL - .05); plan_prism(C['paving'], low, ZL - .05, ZL)
    east = [(28.89, -27.75), (29.22, -23.78), (30.86, -3.45), (32.51, 16.88), (33.08, 23.81)]
    for (x0, y0), (x1, y1) in zip(east, east[1:]):
        Ws, L = seg_wall((x0, y0), (x1, y1)); Ws.box(C['concrete'], 0, L, ZL - .05, ZL + .45, 0, .5)            # facing east
    for a, b in (((33.08, 23.81), (46.55, 23.08)), ((54.9, -30.05), (28.89, -27.75))):
        Wp, L = seg_wall(a, b); Wp.box(C['concrete'], .3, L - .3, ZL - .1, ZL + 1.0, 0, .3)
    # the car park ramp off Bond Street, inside its retaining walls
    plan_prism(C['asphalt'], Polygon(RAMP), ZB, STREET_BOND_E)
    path = RAMP[1:] + RAMP[:1]
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        Wr, L = seg_wall((x0, y0), (x1, y1)); Wr.box(C['concrete'], 0, L, STREET_BOND_E - .2, ZL + 1.0, 0, .3)
    # the fountain (1968; "Australia Square 1969 and 2023"): a round pool with a broad granite rim for a seat, jets in a ring
    # about a cluster of taller ones, rising from bronze nozzles
    fx, fy, fr = FOUNTAIN
    annulus(C['granite'], fx, fy, fr - .5, fr, ZL - .1, ZL + .45, 32)
    disc(C['water'], fx, fy, fr - .45, ZL - .1, ZL + .3, 32)
    disc(C['bronze'], fx, fy, .5, ZL + .2, ZL + .45, 12)
    for k in range(16):
        a = 2 * math.pi * k / 16; x, y = fx + 1.55 * math.cos(a), fy + 1.55 * math.sin(a)
        sweep(C['jet'], x, y, [(0, ZL + .25), (.07, ZL + .25), (.05, ZL + .8), (0, ZL + .95)], 5)
    for k in range(7):
        a = 2 * math.pi * k / 7; x, y = fx + .45 * math.cos(a), fy + .45 * math.sin(a)
        sweep(C['jet'], x, y, [(0, ZL + .3), (.12, ZL + .3), (.08, ZL + 1.6), (0, ZL + 1.9)], 6)
    for px, py, pr in PLANTERS:
        annulus(C['concrete'], px, py, pr - .2, pr, ZL - .1, ZL + .5, 24); disc(C['planting'], px, py, pr - .15, ZL, ZL + .75, 16)


def stairwell(C, chain, z0, z1, run=.453125):
    """Steps inside a U of wall (a chain of points, open between its ends, which face west): from z0 at the open end down
    eastward to a landing at z1 against the U's head."""
    poly = Polygon(chain); x0 = max(chain[0][0], chain[-1][0]); x1 = poly.bounds[2]
    k = max(1, int((x1 - 1.6 - x0) / run)); rise = float(snap((z1 - z0) / k))          # each a whole number of grid units, so the steps are alike
    for i in range(k + 1):
        a = x0 - .6 + (i > 0) * (.6 + (i - 1) * run); b = x0 + i * run if i < k else x1 + .1
        st = poly.intersection(rect(a, -99, b, 99))
        for q in getattr(st, 'geoms', [st]):
            if q.geom_type == 'Polygon' and q.area > .02: plan_prism(C['paving'], q, ZB, z0 + rise * i)
    plan_prism(C['concrete'], LineString(chain).buffer(.15, cap_style=2), ZB, Z0 + 1.1)


# ------------------------------------------------------------------ Crossed Blades
def calder(C):
    """Alexander Calder's stabile (1967), 11.0 m high on about 10 by 9.4 m (Calder Foundation; its maquette): black steel plates.
    Read off "Australia Square 001" and the George Street photographs: a pair of tall pointed blades crossing like opened
    shears, a broad plate across them, a shorter blade, and an arch that springs from one foot, rises to about 8.8 m and comes
    down onto the cluster. Each plate is 0.12 m thick; the ribs, the bolts and the gussets at the feet are left off."""
    m = C['calder']; cx, cy, br = CALDER; t = math.radians(br)                   # br: the arch's direction, a bearing
    def plate(poly, turn, off=0.0):
        a = t + math.radians(turn); U = np.array([math.sin(a), math.cos(a)]); N = np.array([U[1], -U[0]])
        W = lwall(cx + N[0] * off, cy + N[1] * off, N, Z0); W.relief(m, Polygon(poly), .06, -.06)
    plate([(.4, 0), (3.0, 0), (.3, 7.4), (-1.0, 11.0), (-.8, 6.0)], 0, -.25)     # the tall blades, crossing
    plate([(-2.6, 0), (-.2, 0), (.9, 6.4), (2.2, 10.3), (-.2, 6.8)], 0, .25)
    plate([(-3.1, 0), (3.4, 0), (1.6, 5.0), (.4, 8.4), (-.6, 4.6)], 80)            # the broad plate across them
    plate([(-1.8, 0), (.4, 0), (2.8, 8.0), (.3, 4.0)], 125, .4)                    # the shorter blade
    # the arch: a band along a curve from its foot to the cluster, narrowing as it rises
    s = np.linspace(0, 1, 15); u = -7.0 + 7.8 * s
    w = np.where(s < .58, 8.8 * np.sin(s / .58 * np.pi / 2) ** .7, 8.8 - (s - .58) / .42 * 1.6)
    wd = 1.6 - .6 * s
    tang = np.gradient(np.column_stack([u, w]), axis=0); tang /= np.linalg.norm(tang, axis=1)[:, None]; nrm = np.column_stack([-tang[:, 1], tang[:, 0]])
    top = np.column_stack([u, w]) + nrm * wd[:, None] / 2; bot = np.column_stack([u, w]) - nrm * wd[:, None] / 2
    bot[0] = (u[0] + .7, 0); top[0] = (u[0] - .7, 0)
    plate(list(map(tuple, top)) + list(map(tuple, bot[::-1])), 0, .9)


# ------------------------------------------------------------------ the Plaza Building
def plaza_building(C):
    """Built in its own frame, X across (0 at the plaza front, PB_W at Pitt Street) and Y along (0 at Hunter Street, PB_L at
    Bond Street), then mapped onto its footprint's corners (pb_warp). Its open ground storey stands on raking V pilotis (1968,
    1969 photographs): from bases 3 m in from each long front, two legs splay out and along to the first floor's edge; behind
    them the lobby's glass and a concrete core. Over it twelve office floors: at each a precast band with a ledge on top, the
    windows set back, light fins at 1.6 m; a parapet and a plant room on the roof."""
    p = Paint()
    D = dict(concrete=p(PB_CONCRETE), glass=p(PB_GLASS, GLASS))
    z1 = ZL + PB_OPEN; top = z1 + PB_FLOORS * PB_FLOOR
    W, L = PB_W, PB_L
    def box(m, x0, x1, y0, y1, z0, z1_): plan_prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1_)
    # ground storey: lobby glass and core, the pilotis
    box(D['glass'], 4.0, W - 4.0, 3.0, L - 3.0, ZL - .1, z1 - .9)
    box(D['concrete'], 4.2, W - 4.2, 20.0, 30.0, ZL - .1, z1 - .9)
    for yb in np.arange(4.5, L - 2, 8.0):
        for xb, xt in ((3.0, .5), (W - 3.0, W - .5)):
            for dy in (-2.7, 2.7):
                D['concrete'].beam(np.array([xb, yb, ZL - .1]), np.array([xt, yb + dy, z1 - .8]), np.array([0, 0, 1.]), .75, .75)
    # floors
    box(D['concrete'], 0, W, 0, L, z1 - .9, z1)                                   # the first floor's slab and soffit
    box(D['glass'], .6, W - .6, .6, L - .6, z1, top)
    for i in range(PB_FLOORS):
        zf = z1 + i * PB_FLOOR
        ring = [(0, 0), (W, 0), (W, L), (0, L)]
        band = Polygon(ring).difference(Polygon([(.5, .5), (W - .5, .5), (W - .5, L - .5), (.5, L - .5)]))
        plan_prism(D['concrete'], band, zf, zf + 1.0)
        ledge = Polygon([(-.55, -.55), (W + .55, -.55), (W + .55, L + .55), (-.55, L + .55)]).difference(Polygon(ring).buffer(-.3, join_style=2))
        plan_prism(D['concrete'], ledge, zf + .85, zf + 1.0)
    for xs, y0, y1, ax in ((0, 0, L, 'y'), (W, 0, L, 'y'), (0, 0, W, 'x'), (L, 0, W, 'x')):
        k = int((y1 - y0) / 1.6)
        for v in np.linspace(y0, y1, k + 1)[1:-1]:
            if ax == 'y': x, y, out = xs, v, (-1 if xs == 0 else 1, 0)
            else: x, y, out = v, xs, (0, -1 if xs == 0 else 1)
            for w0, w1 in ((z1, (z1 + top) / 2), ((z1 + top) / 2, top)):       # in two lengths, under the far form's 32 m
                a = np.array([x + out[0] * .12, y + out[1] * .12, w0]); D['concrete'].beam(a, a + [0, 0, w1 - w0], np.array([out[0], out[1], 0.]), .14, .3)
    # roof: parapet and plant room
    band = Polygon([(0, 0), (W, 0), (W, L), (0, L)]).difference(Polygon([(.4, .4), (W - .4, .4), (W - .4, L - .4), (.4, L - .4)]))
    plan_prism(D['concrete'], band, top, top + 1.1)
    box(D['concrete'], .4, W - .4, .4, L - .4, top - .1, top + .3)
    box(D['concrete'], 4.0, W - 4.0, L / 2 - 10, L / 2 + 8, top, top + 4.2)
    return pb_warp(p.models('Plaza Building'))


def pb_warp(pieces):
    """From the Plaza Building's frame to the model's: bilinear between its footprint's four corners."""
    sw, se, nw, ne = (np.array(PB[k], 'f8') for k in ('sw', 'se', 'nw', 'ne'))
    out = []
    for name, kind, V, F, style, tint, col in pieces:
        u = (V[:, 0] / PB_W)[:, None]; v = (V[:, 1] / PB_L)[:, None]
        xy = (1 - u) * (1 - v) * sw + u * (1 - v) * se + (1 - u) * v * nw + u * v * ne
        out.append((name, kind, np.column_stack([xy, V[:, 2]]), F, style, tint, col))
    return out


def australia_square():
    p = Paint()
    C = dict(column=p(COLUMN), spandrel=p(SPANDREL), sill=p(SILL_BAND), soffit=p(SOFFIT), glass=p(TOWER_GLASS, GLASS), body=p(BODY, GLASS), mullion=p(MULLION),
             louvre=p(LOUVRE, DARK), crown=p(CROWN_GLASS, GLASS), roof=p(ROOF), beacon=p(BEACON, LIT), concrete=p(CONCRETE), granite=p(GRANITE),
             paving=p(PAVING), asphalt=p(ASPHALT), calder=p(CALDER_BLACK), water=p(WATER), jet=p(JET), bronze=p(BRONZE), planting=p(PLANTING))
    tower(C); plazas(C); calder(C)
    pieces = p.models('Australia Square') + plaza_building(C)
    ox, oy = (float(v) for v in fwd(*CENTRE))
    return [(name, kind, V + np.array([ox, oy, 0.]), F, style, tint, col) for name, kind, V, F, style, tint, col in pieces]
