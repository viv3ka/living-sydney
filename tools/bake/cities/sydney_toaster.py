"""East Circular Quay: the Bennelong Apartments at 1 Macquarie Street ("the Toaster"; Andrew Andersons of Peddle Thorp &
Walker, 1998), and the rest of the same development, which stands as one wall along the quay from the Opera House forecourt
to the Cahill Expressway: 3-7 Macquarie Street (Opera Quays), joined to No. 1 by a bridge at level 10, and the Quay Grand
at 61 Macquarie Street (PTW with HPA, 1999; now the Pullman Quay Grand). Hand-built as painted pieces (cities/painted.py).

What it is, from the outside: three long blocks of apartments over a colonnade 6 m deep that runs the whole length of the
promenade, with shops, cafes and restaurants behind it. Between the blocks are slots: between No. 1 and Opera Quays a low
podium with a garden roof, under the glazed bridge; between Opera Quays and the Quay Grand an open stair from Macquarie
Street down to the quay. The quay fronts are pale and gridded: deep horizontal bands, recessed balconies, dark glazing.
No. 1 is the solid one: a cream stone attic over ten storeys of white bands, a round glass tower at its quay corner by the
slot, a tall stone blade at its north-west corner, and a north end that curves round toward the Opera House and steps down.
Opera Quays is a lighter white frame of balconies with metal rails over a colonnade of paired round columns, bowed out
in its middle, with a box of plant at its north end and an oval canopy on its roof at the south. The Quay Grand has a
cream stone grid with square stone columns two storeys high under it, glass balustrades, blue steel columns and long
white sunshades on its top floors, a stone south wall with its name on it, and a glass lift at its north-west corner.
Macquarie Street, behind, falls from 11.4 m at the Quay Grand to 3 m at the forecourt, so the blocks are up to three
storeys shorter on the street side at the south end and about as tall at the north end.

Sources
  OpenStreetMap (fetched 2026-12): "Bennelong Apartments" (way 191626163, 1 Macquarie Street, 15 levels), the slot
    between it and Opera Quays (way 1395893898, building=yes, no name), "Opera Quays" (way 23717448, housenumber 1A,
    12 levels: OSM's name for 3-7 Macquarie Street and its retail colonnade), "Pullman Quay Grand Sydney" (way 23717454,
    61 Macquarie Street, 15 levels), and the glass canopy at the north-west corner (way 1118329030, building=roof). These
    five are the row and the model replaces them. Way 554462358, "Opera Residences" (71 Macquarie Street, 19 levels), is
    not part of it: Tzannes' tower of 2021 on the site south of the Quay Grand, and it is left to the ordinary bake.
    The footprints are used as OSM draws them, simplified to 0.6 m; No. 1's rounded corner at the slot is the round tower
    (a circle fitted to OSM's nodes: 6.2 m radius).
  NSW 5 m elevation model (bare earth, m AHD): the promenade 2.55 to 3.4 along the whole front (ZQ = 2.7 is used);
    Macquarie Street 6 m east of the street fronts, GROUND_MACQUARIE.
  Council on Tall Buildings (Skyscraper Center, "Bennelong Apartments"): 45 m, 15 storeys, 1999, Peddle Thorp & Walker.
  e-architect, "East Circular Quay (Quay Grand)": the colonnade 7 m high and 6 m wide; the promenade over 200 m long;
    98 serviced apartments and 31 penthouses in the Quay Grand; a three-storey change of level between Macquarie Street and
    the quay; glass and steel canopies at the north and south ends.
  MPN (the structural engineers), "East Circular Quay": prestressed flat slabs; a colonnade the full length of the sites;
    the "Skybridge" between Nos. 1 and 3 at level 10.
  City of Sydney, Central Sydney Planning Committee, 4 December 2014, item 10 (71-79 Macquarie Street): the Quay Grand is
    15 storeys; its colonnade 6 m wide. (It gives the colonnade as 3.2 m high, which is its inner part behind the shops'
    terraces; the 7 m of the architects' description is the height of the columns in every photograph, and is used.)
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery): the roofs. No. 1's curved north end and its roof of solar panels and
    plant; the garden over the slot podium and the bridge across it; Opera Quays' plant box at its north end and its
    terraces; the Quay Grand's roof of solar panels.
  Photographs, Wikimedia Commons: "Bennelong Apartments, 1-7 Macquarie Street, Sydney, New South Wales (2011-03-23) 01" (the
    whole row from across the cove) and "02" (the Quay Grand square on, from the quay), "The Toaster" (No. 1 from the
    north-west), "AUS Sydney, Central Business District, Circular Quay 005" and "006", "From the Cahill Expressway -
    panoramio", "View from Cahill Expressway above Circular Quay - panoramio (1)", "Circular Quay - panoramio - Alistair
    Cunningham (2)" (the row from the north-west across the cove), "Sydney NSW 2000, Australia - panoramio (173)",
    "1 Macquarie Street, Sydney" (its Macquarie Street entrance at night).

What is measured and what is read off photographs
  Published: No. 1's 45 m and 15 storeys (taken from the promenade to the top of its attic: 47.7 m AHD), the colonnade's
    7 m and 6 m, the bridge at level 10. Plan and ground from OpenStreetMap and the elevation model, to about half a metre.
  Read off photographs, scaled by No. 1's 45 m (the row from across the cove, all three at about the same distance) and by
    people on the promenade (1.7 m) in the Quay Grand square on: the Quay Grand's top 45 m above the promenade and Opera
    Quays' 37 m; floor to floor about 2.9 m (2.85 m in the Quay Grand: twelve floors over its two-storey podium); the
    storeys of each block (No. 1: colonnade, ten banded floors, a glazed floor and the attic; Opera Quays: colonnade, nine
    framed floors and a set-back top floor; the Quay Grand: colonnade and glazed mezzanine, nine floors in the stone grid,
    two behind blue columns and sunshades, and a set-back top floor); bay widths (the Quay Grand's seven bays of 6.4 m beside a 6.6 m core; Opera Quays' frame
    about 7 m; No. 1's columns 8.5 m apart and its thin piers about 13 m); the attic's fins, the sunshades, the blue
    columns, the bridge's height (37.6 to 41.8 m AHD), the canopy on Opera Quays' roof (about 14 by 10 m).
Simplified: one storey height for each block; balconies, rails and balustrades as continuous bands; the colonnade's shops
as one glass wall 6 m behind the columns; no signs, awnings over cafes, umbrellas or palms; the Macquarie Street fronts in
the quay fronts' manner over a stone base (no photographs of them but one at night); the Quay Grand's south canopy and the
stair down from Macquarie Street (they stand outside the footprints) left out. The roofs' plant and solar panels are laid
out as the orthophoto shows them, roughly.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, GLASS, ellipse

# ---- where it stands: OpenStreetMap's nodes (lon, lat), simplified to 0.6 m, each ring anticlockwise or not as OSM has it
BENNELONG = [(151.2132666, -33.8594685), (151.2133370, -33.8592211), (151.2133881, -33.8591045), (151.2133768, -33.8591009),
             (151.2133760, -33.8590333), (151.2133260, -33.8589327), (151.2132774, -33.8588968), (151.2132590, -33.8589132),
             (151.2132271, -33.8589032), (151.2132039, -33.8589471), (151.2131831, -33.8589412), (151.2131770, -33.8589548),
             (151.2131334, -33.8589417), (151.2130444, -33.8591495), (151.2129967, -33.8593329),                       # way 191626163
             (151.2129773, -33.8594335), (151.2130713, -33.8594519), (151.2130859, -33.8594701), (151.2131079, -33.8594777),
             (151.2131598, -33.8594692), (151.2131643, -33.8594443), (151.2131813, -33.8594469), (151.2131797, -33.8594555)]
SLOT = [(151.2132666, -33.8594685), (151.2132435, -33.8596077), (151.2131648, -33.8596021), (151.2131679, -33.8595831),   # way 1395893898
        (151.2130977, -33.8595996), (151.2130362, -33.8595711), (151.2130309, -33.8595875), (151.2129545, -33.8595816),
        (151.2129773, -33.8594335), (151.2130713, -33.8594519), (151.2130859, -33.8594701), (151.2131079, -33.8594777),
        (151.2131598, -33.8594692), (151.2131643, -33.8594443), (151.2131813, -33.8594469), (151.2131797, -33.8594555)]
OPERA_QUAYS = [(151.2132435, -33.8596077), (151.2131905, -33.8599303), (151.2131729, -33.8599282), (151.2131758, -33.8599737),  # way 23717448
               (151.2131907, -33.8599754), (151.2131657, -33.8601410), (151.2131510, -33.8601389), (151.2131350, -33.8601754),
               (151.2131532, -33.8601769), (151.2131540, -33.8601929), (151.2131017, -33.8605348), (151.2129109, -33.8605175),
               (151.2129160, -33.8604694), (151.2128757, -33.8604653), (151.2128339, -33.8604146), (151.2128701, -33.8601589),
               (151.2128950, -33.8601549), (151.2128895, -33.8601229), (151.2128860, -33.8600909), (151.2128867, -33.8600580),
               (151.2128897, -33.8600264), (151.2128994, -33.8599705), (151.2129286, -33.8599023), (151.2129092, -33.8599002),
               (151.2129545, -33.8595816), (151.2130309, -33.8595875), (151.2130362, -33.8595711), (151.2130977, -33.8595996),
               (151.2131679, -33.8595831), (151.2131648, -33.8596021)]
QUAY_GRAND = [(151.2130332, -33.8610967), (151.2131027, -33.8606348), (151.2128167, -33.8606069), (151.2127512, -33.8610699)]  # way 23717454
CANOPY_N = [(151.2130919, -33.8589352), (151.2130490, -33.8589208), (151.2130060, -33.8590092), (151.2130488, -33.8590236)]  # way 1118329030
TOWER = ((151.2130137, -33.8593867), 6.2)       # No. 1's round glass tower: a circle fitted to OSM's nodes of the rounded corner
BRIDGE = [(151.2129985, -33.8594440), (151.2131095, -33.8594600), (151.2131190, -33.8596000), (151.2130080, -33.8595920)]
# (the bridge at level 10 across the slot, from the orthophoto: about 10 m wide, its west side 2 m behind the quay fronts)

# ---- ground, m AHD (NSW 5 m elevation model)
ZQ = 2.7                        # the promenade (2.55 to 3.4 along the fronts)
ZB = 1.0                        # every wall goes down to here, 1.6 m under the promenade
GROUND_MACQUARIE = [(-33.86105, 11.5), (-33.86078, 10.8), (-33.86051, 9.9), (-33.86024, 9.5), (-33.85997, 9.0), (-33.85974, 8.1),
                    (-33.85956, 6.7), (-33.85942, 5.6), (-33.85924, 4.4), (-33.85908, 3.3), (-33.85894, 3.0), (-33.85886, 2.9)]
# (latitude, ground) 6 m east of the street fronts: Macquarie Street falls 8.6 m from the Quay Grand to the forecourt

# ---- heights, m AHD (published and read off photographs: see the header)
FLOOR = 2.9                     # floor to floor, Nos. 1 and 3-7
B = dict(col=ZQ + 7.2,          # No. 1: top of the colonnade (7 m published; 7.2 to the soffit read off the photograph)
         base=11.2,             # its first banded floor (the stone band over the colonnade)
         n=10,                  # ten banded floors
         glazed=40.2, attic=42.6, top=ZQ + 45.0,   # the glazed floor under the attic; the attic; its top (45 m, CTBUH)
         pier=13.2, col_gap=8.5)                   # thin piers along the quay; the columns' spacing
OQ = dict(col=ZQ + 7.0, base=10.7, n=9, top_floor=36.8, roof=39.8, blade=40.2, plant=44.0, col_gap=6.8, bay=7.0)
QG = dict(col=ZQ + 7.0,         # the Quay Grand: the colonnade's 7 m
          mezz=(10.4, 13.2),    # the glazed mezzanine between the columns
          base=13.7, floor=2.85, n=12, grid=9,    # twelve floors of 2.85 m; the stone grid stops at the ninth
          core=6.6, bays=7, blade=48.3)           # the north core's width, the bays of the quay front
STONE_PROJ = .2                 # the Quay Grand's grid stands this far before its slab edges' line

# ---- colours, matched by eye to the photographs in afternoon sun
WHITE = '#e9e6dc'               # No. 1's bands and Opera Quays' frame: off-white render and painted metal
CREAM = '#ddd3bf'               # No. 1's attic and blade: pale limestone-coloured cladding
QG_STONE = '#d4c4a5'            # the Quay Grand's grid and columns: warm sandstone-coloured cladding
COLUMN = '#d9cdb5'              # the colonnade's columns and soffits along Nos. 1 and 3-7
GRANITE = '#a39d93'             # the Macquarie Street bases: grey granite (No. 1's entrance at night)
BALUSTRADE = '#a7c3bd'          # glass balustrades: pale green-grey glass with the sky in it
RAIL = '#aab2b4'                # Opera Quays' metal rails
BLUE = '#2f5fa5'                # the Quay Grand's steel columns on the top floors
BLIND = '#56585a'               # the mezzanine's blinds
ROOF = '#a8a59d'                # roof membranes and pavers
SOLAR = '#2a3446'               # solar panels
PLANT = '#c3c0b7'               # plant rooms and lift overruns
GARDEN = '#5f7c46'              # the slot podium's garden roof
CANOPY = '#c3d6d6'              # glass canopies seen from above and below
WINDOW = '#4f6f74'              # apartment glazing (GLASS)
SHOP = '#33403f'
BODY_B = '#97a2a2'              # the bodies behind the fronts, in the tone each front averages to from a distance: No. 1's
BODY_OQ = '#a3acad'             # white bands and glass about 2 to 3; Opera Quays' white frame, pale rails and glass about
BODY_QG = '#97a29a'             # half and half; the Quay Grand's stone, pale balustrades and glass                # shopfronts in the colonnade's shade (GLASS)


# ------------------------------------------------------------------ geometry
def xy(ll): return np.array([[float(v) for v in fwd(*p)] for p in ll])


def poly(ll, simp=.6):
    p = Polygon(xy(ll)).buffer(0).simplify(simp)
    return Polygon(p.exterior.coords[::-1]) if not p.exterior.is_ccw else p


def ring(p): return np.asarray(p.exterior.coords)[:-1]


def lwall(X, Y, N, z=0.0):
    """A Wall (cities/painted.py) standing at (X, Y) in the local frame, facing N (a unit (x, n) vector)."""
    o = Wall.__new__(Wall); o.O = np.array([X, Y, z], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


PLAN = lwall(0, 0, (0, -1), 0.0)    # a frame whose (u, -d) is (x, n) and w is z AHD: for prisms drawn in plan


def prism(m, r, z0, z1, taper=1.0):
    if isinstance(r, Polygon): r = ring(r)
    PLAN.prism(m, [(x, -y) for x, y in r], z0, z1, taper)


def solid(m, g, z0, z1):
    """Every polygon of a shapely geometry as a prism from z0 to z1."""
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > .05: prism(m, Polygon(q.exterior.coords).simplify(.05), z0, z1)


def offset(r, d):
    """The ring r (anticlockwise) moved d metres outward, its corners mitred: the same count of corners, so that its edges
    stay paired with r's."""
    n = len(r); out = np.empty_like(r)
    e = np.roll(r, -1, 0) - r; L = np.linalg.norm(e, axis=1)[:, None]; N = np.column_stack([e[:, 1], -e[:, 0]]) / L
    for i in range(n):
        a, b = N[i - 1], N[i]; k = 1 + a @ b
        out[i] = r[i] + d * (a + b) / max(k, .35)
    return out


def edges(r):
    """Each edge of an anticlockwise ring: its start and end, its outward normal, its length."""
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]; e = b - a; L = float(np.hypot(*e))
        if L > .05: yield i, a, b, np.array([e[1], -e[0]]) / L, L


def band(m, r, d0, d1, z0, z1, keep=lambda N, L: True):
    """A band round the ring between d0 and d1 outward (closed wedge-mitred blocks, edge by edge), from z0 to z1, on the
    edges `keep` accepts."""
    A, Bq = offset(r, d1), offset(r, d0)
    for i, a, b, N, L in edges(r):
        if keep(N, L): j = (i + 1) % len(r); prism(m, [A[i], A[j], Bq[j], Bq[i]], z0, z1)


def along(m, a, b, N, us, w, d0, d1, z0, z1):
    """Boxes standing on the edge a-b at distances us along it, w wide, from d0 to d1 outward of it, z0 to z1."""
    U = (b - a) / np.hypot(*(b - a))
    for u in us:
        c = [a + U * (u - w / 2) + N * d1, a + U * (u + w / 2) + N * d1, a + U * (u + w / 2) + N * d0, a + U * (u - w / 2) + N * d0]
        prism(m, c, z0, z1)


def spaced(L, gap, ends=False):
    """Points along a length L at about `gap` apart (the ends included or not)."""
    k = max(1, round(L / gap)); return list(np.linspace(0, L, k + 1)[(0 if ends else 1):(k + 1 if ends else k)])


def revolve(m, cx, cy, prof, n=16, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the bottom out and up and back
    to the axis (as in cities/sydney_qvb.py). Wound outward."""
    prof = list(prof)
    if prof[0][0] > 1e-6: prof.insert(0, (0.0, prof[0][1]))
    if prof[-1][0] > 1e-6: prof.append((0.0, prof[-1][1]))
    t = a0 + np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, z in prof:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, z)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, z))); rings.append(list(range(k, k + n)))
    F = []
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(f)) == 3: F.append(f)
    m.add(np.array(V), np.array(F))


def west(N, L=0): return N[0] < -.55                      # an edge facing the quay (west-north-west to west-south-west)
def street(N, L=0): return N[0] > .55                     # an edge facing Macquarie Street
def ground_east(y):
    """Macquarie Street's ground (m AHD) beside a point with local northing y."""
    lat, z = zip(*GROUND_MACQUARIE); n = [float(fwd(151.2131, a)[1]) for a in lat]
    return float(np.interp(y, n, z))


def axis_cut(p, origin, bearing, s_max):
    """The part of a polygon south of a line square to `bearing` (degrees east of north), s_max metres along it from origin:
    for stepping the north ends back."""
    t = math.radians(bearing); d = np.array([math.sin(t), math.cos(t)]); q = np.array([d[1], -d[0]]); o = xy([origin])[0]
    big = Polygon([o + d * s_max + q * 300, o + d * s_max - q * 300, o + d * (s_max - 600) - q * 300, o + d * (s_max - 600) + q * 300])
    g = p.intersection(big)
    if g.geom_type != 'Polygon': g = max(getattr(g, 'geoms', [g]), key=lambda h: h.area)
    g = g.simplify(.3); return Polygon(g.exterior.coords[::-1]) if not g.exterior.is_ccw else g


# ------------------------------------------------------------------ the colonnade, shared
def colonnade(C, p, col_top, beam_top, kind, gap, size, z_mezz=None, stations=None):
    """The colonnade along a block's quay edges: columns on the face line from the promenade to the soffit, the shops 6 m
    behind them (one wall of glass, with a stone frame at its top), the soffit and beam over it. Elsewhere the block comes
    down to the ground as a stone base, with the street's shopfronts or entrances let into it."""
    r = ring(p); strips = []
    for i, a, b, N, L in edges(r):
        if not west(N): continue
        strips.append(Polygon([a + N * .5, b + N * .5, b - N * 6.0, a - N * 6.0]))
        us = stations(L) if stations else spaced(L, gap, ends=True)
        for u in us:
            U = (b - a) / L; c = a + U * min(max(u, size / 2), L - size / 2) - N * size / 2
            if kind == 'square':
                prism(C['column'], [c + U * size / 2 + N * size / 2, c - U * size / 2 + N * size / 2, c - U * size / 2 - N * size / 2, c + U * size / 2 - N * size / 2], ZB, beam_top)
            else:                                   # a pair of round columns, a base and a capital
                for s in (-.75, .75):
                    q = c + U * s * (1 if 0 < u < L else 0)
                    revolve(C['column'], q[0], q[1], [(size / 2 + .12, ZB), (size / 2 + .12, ZQ + .3), (size / 2, ZQ + .4), (size / 2, col_top - .5),
                                                     (size / 2 + .15, col_top - .2), (size / 2 + .15, col_top)], 10)
    inner = p.difference(union_all(strips)) if strips else p
    solid(C['shop'], inner, ZB, col_top)                                                        # the shopfronts,
    if col_top - ZQ > 6: solid(C['column'], inner.buffer(.25, join_style=2), ZQ + 3.9, ZQ + 4.4)  # in two storeys
    solid(C['column'], p.difference(p.buffer(-.4)).difference(union_all(strips)) if strips else p.difference(p.buffer(-.4)), ZB, col_top)
    if z_mezz is not None:                      # a glazed mezzanine between the columns, its blinds half down
        m0, m1 = z_mezz
        prism(C['column'], p, col_top, m0); prism(C['column'], p, m1, beam_top)
        solid(C['window'], p.buffer(-.5, join_style=2), m0, m1)
        for i, a, b, N, L in edges(r):
            if west(N): prism(C['blind'], [a - N * .3, b - N * .3, b - N * .55, a - N * .55], m1 - 1.1, m1)
    else: prism(C['column'], p, col_top, beam_top)                                               # soffit and beam
    # the street fronts: a stone base to the first floor, with shopfronts or entrances on the street
    for i, a, b, N, L in edges(r):
        if west(N): continue
        g = ground_east((a[1] + b[1]) / 2) if street(N) else ZQ
        prism(C['granite'], [a + N * .15, b + N * .15, b - N * .5, a - N * .5], ZB, min(beam_top, max(g + 4.0, col_top)))
        if L > 6 and beam_top - g > 3.5:
            us = spaced(L, 7.0); w = min(4.2, L / max(1, len(us)) - 1.5)
            along(C['shop'], a, b, N, us, w, .1, .25, g + .2, g + 3.1)


# ------------------------------------------------------------------ the blocks
def body(C, key, q, inset, z0, z1, panes):
    """A block's body behind its fronts, in the colour its front averages to from a distance (bands and glass together),
    and its glazing laid over it storey by storey (panes: (bottom, top) of each). The coarse forms the bake makes for the
    middle and far tiles drop the panes and the bands and keep the body, so the block keeps its tone far off."""
    g = q.buffer(-inset, join_style=2); g = max(getattr(g, 'geoms', [g]), key=lambda h: h.area)
    g = Polygon(g.exterior.coords[::-1]) if not g.exterior.is_ccw else Polygon(g.exterior.coords)
    solid(C[key], g, z0, z1); r = ring(g.simplify(.05)); A = offset(r, .06)
    for i, a, b, N, L in edges(r):              # on a short edge (under 4 m: a jog, a facet of a curve) one pane, the full height
        if L < 3.9: j = (i + 1) % len(r); prism(C['window'], [A[i], A[j], b, a], panes[0][0], panes[-1][1])
    for lo, hi in panes:                        # on the rest a pane a storey, each under 30 m long, so none outlasts the rest far off
        for i, a, b, N, L in edges(r):
            if L < 3.9: continue
            j = (i + 1) % len(r); k = math.ceil(L / 30)
            for t0, t1 in zip(np.linspace(0, 1, k + 1), np.linspace(0, 1, k + 1)[1:]):
                prism(C['window'], [A[i] + (A[j] - A[i]) * t0, A[i] + (A[j] - A[i]) * t1, a + (b - a) * t1, a + (b - a) * t0], lo, hi)


def floors_banded(C, p, zs, proj, t, upstand, edge_col, keep=lambda N, L: True):
    """Floor plates projecting `proj` from the face, each with an upstand (a spandrel or a balustrade) at its edge in the
    colour edge_col(N) picks."""
    for k, z in enumerate(zs):
        q = p(k) if callable(p) else p; r = ring(q)
        prism(C['white'], offset(r, proj), z - t, z)
        A, Bq = offset(r, proj), offset(r, proj - .1)
        for i, a, b, N, L in edges(r):
            col = edge_col(N)
            if col is None or not keep(N, L): continue
            j = (i + 1) % len(r); prism(C[col], [A[i], A[j], Bq[j], Bq[i]], z, z + upstand)


def bennelong(C):
    """No. 1 (photographs: the row across the cove, scaled at 6.5 px a metre by the 45 m; "The Toaster" from the north-
    west): a stone colonnade of square columns; ten floors of white bands 1.15 m deep (slab and spandrel), glass between;
    a glazed floor and a cream attic of two storeys with a screen of fins in its middle; a tall cream blade at the north-west
    corner; the round glass tower at the quay corner by the slot; the north end curving round and its top floors stepped
    back toward the forecourt; granite on Macquarie Street."""
    p = poly(BENNELONG); r = ring(p)
    cx, cy = (float(v) for v in fwd(*TOWER[0])); R = TOWER[1]
    colonnade(dict(C, column=C['column']), p, B['col'], B['base'], 'square', B['col_gap'], 1.2)
    # the north end steps back: the top banded floors and the attic stop short of the prow (its curve, OSM, is kept)
    steps = {B['n'] - 2: 60.0, B['n'] - 1: 56.5}
    origin, bearing = BENNELONG[15], 16.0                                          # the quay front's line runs at 16 degrees
    def at(k): return axis_cut(p, origin, bearing, steps[k]) if k in steps else p
    zs = [B['base'] + k * FLOOR for k in range(B['n'] + 1)]
    body(C, 'body_b', p, .6, B['base'] - .1, zs[-3], [(z + .8, z + FLOOR - .35) for z in zs[:-3]])
    for k in (B['n'] - 2, B['n'] - 1): body(C, 'body_b', at(k), .6, zs[k] - .1, zs[k + 1], [(zs[k] + .8, zs[k + 1] - .35)])
    floors_banded(C, at, zs[:-1], 1.0, .35, .8, lambda N: 'granite' if street(N) else 'white')
    # thin piers along the quay, and mullions on every front (full height behind the bands)
    for i, a, b, N, L in edges(r):
        if west(N) and L > 20: along(C['white'], a, b, N, spaced(L, B['pier']), .5, -.6, 1.0, B['base'], zs[-2])
        for z in zs[:-3:2]:                     # (in lengths of two storeys: too slight to keep beyond the near tiles)
            if L > 3: along(C['mullion'], a, b, N, spaced(L, 2.2), .12, -.62, -.45, z, min(z + 2 * FLOOR, zs[-3]))
    # the glazed floor and the attic (its top 45 m above the promenade), stopping short of the prow
    top = axis_cut(p, origin, bearing, 52.5)
    solid(C['window'], top.buffer(-1.6, join_style=2), zs[-2] - .1, B['attic'])
    prism(C['white'], offset(ring(top), .6), zs[-2] - .35, zs[-2])
    att = top.buffer(-.3, join_style=2); ra = ring(Polygon(att.exterior.coords[::-1]) if not att.exterior.is_ccw else att)
    band(C['cream'], ra, -.5, 0, B['attic'], B['top'])
    prism(C['roof'], att.buffer(-.5, join_style=2), B['attic'], B['top'] - .9)
    prism(C['cream'], offset(ra, .25), B['attic'] - .3, B['attic'])
    for i, a, b, N, L in edges(ra):                      # the screen of fins in the middle of the quay front
        if west(N) and L > 25:
            along(C['cream'], a, b, N, [u for u in spaced(L, 2.2) if .2 * L < u < .8 * L], .3, 0, .55, B['attic'] + .7, B['top'] - 1.0)
            along(C['cream'], a, b, N, [L / 2], .6 * L + .4, 0, .6, B['attic'] + .4, B['attic'] + .7)
            along(C['cream'], a, b, N, [L / 2], .6 * L + .4, 0, .6, B['top'] - 1.0, B['top'] - .7)
    # the prow's top: the stepped floors' roofs, with a rail
    for k in (B['n'] - 2, B['n'] - 1):
        q = at(k); prism(C['roof'], q.buffer(-.1), zs[k + 1] - .3, zs[k + 1]); band(C['balustrade'], ring(q), 0, .08, zs[k + 1], zs[k + 1] + 1.0)
    # the blade at the north-west corner (the photograph across the cove: 4 m wide, standing to the attic's top)
    a, b = xy([BENNELONG[12], BENNELONG[13]]); U = (b - a) / np.hypot(*(b - a)); Nn = np.array([U[1], -U[0]])
    prism(C['cream'], [a + Nn * 1.2, a + U * 4.5 + Nn * 1.2, a + U * 4.5 - Nn * 3.0, a - Nn * 3.0], ZB, B['top'] + .6)
    prism(C['window'], [a + U * 4.5 + Nn * .9, a + U * 5.4 + Nn * .9, a + U * 5.4 - Nn * 2.0, a + U * 4.5 - Nn * 2.0], B['base'], B['top'] - 1.5)
    # the round glass tower: glass, a white ring at each floor, a cap a storey over the bands (the photographs)
    revolve(C['window'], cx, cy, [(R - .5, B['col'] - .5), (R - .5, B['attic'] + 1.2)], 16)
    revolve(C['white'], cx, cy, [(R - .2, B['col'] - .5), (R - .2, B['base'])], 16)
    revolve(C['column'], cx, cy, [(1.0, ZB), (1.0, B['col'])], 10)                    # the column under its middle
    for z in zs[:-1] + [zs[-1]]:
        revolve(C['white'], cx, cy, [(R + .05, z - .3), (R + .05, z + .25)], 16)
        revolve(C['balustrade'], cx, cy, [(R - .05, z + .25), (R - .05, z + 1.05)], 16)
    revolve(C['white'], cx, cy, [(R + .5, B['attic'] + 1.2), (R + .5, B['attic'] + 1.6)], 16)
    for t in np.linspace(0, 2 * np.pi, 9)[:-1]:          # mullions round it
        q = np.array([cx + (R - .4) * math.cos(t), cy + (R - .4) * math.sin(t)])
        revolve(C['mullion'], q[0], q[1], [(.08, B['base']), (.08, B['attic'] + 1.2)], 4)
    # the roof: plant and solar panels inside the attic's parapet (the orthophoto)
    roofs(C, att.buffer(-2.5, join_style=2), B['top'] - .9, plant=[(.45, .35, 9, 7), (.62, .55, 7, 6)])


def slot(C):
    """The slot between Nos. 1 and 3-7: a podium of shops two storeys high under a garden, the bridge at level 10 (37.6 to
    41.8 m AHD, read off the photograph across the cove), glazed between white frames."""
    p = poly(SLOT, .3).buffer(0)
    p = max(getattr(p, 'geoms', [p]), key=lambda h: h.area)
    p = Polygon(p.exterior.coords[::-1]) if not p.exterior.is_ccw else p
    top = ZQ + 9.8
    colonnade(C, p, ZQ + 7.2, top - 1.0, 'square', 6.0, 1.0)
    prism(C['column'], p, top - 1.0, top)
    prism(C['garden'], p.buffer(-1.0, join_style=2), top, top + .5)
    band(C['white'], ring(p), -.3, 0, top, top + 1.1)
    for x, y in ((.35, .4), (.6, .6), (.3, .7)):                                    # planters
        q = p.buffer(-1.5).centroid; prism(C['garden'], Point(q.x + (x - .45) * 12, q.y + (y - .55) * 8).buffer(1.3, 4), top + .5, top + 1.6)
    q = poly(BRIDGE, 0); r = ring(q)
    prism(C['window'], q.buffer(-.25, join_style=2), 37.9, 41.5)
    prism(C['white'], q, 37.6, 38.1); prism(C['white'], q, 41.3, 41.8)
    for i, a, b, N, L in edges(r):
        along(C['white'], a, b, N, spaced(L, 2.5, ends=True), .2, -.3, 0, 38.1, 41.3)


def opera_quays(C):
    """Nos. 3-7 (the photographs across the cove and from the Cahill Expressway, scaled at 7 px a metre): paired round
    columns to 7.2 m; an entablature; nine floors of white frame, the slabs 1.4 m out as balconies with metal rails, piers
    about 7 m apart; a top floor set back 1.5 m under a thin roof blade; a box of plant at the north end; an oval canopy on
    the roof at the south end."""
    p = poly(OPERA_QUAYS); r = ring(p)
    colonnade(C, p, OQ['col'], OQ['base'], 'round', OQ['col_gap'], .9)
    zs = [OQ['base'] + k * FLOOR for k in range(OQ['n'] + 1)]
    body(C, 'body_oq', p, .4, OQ['base'] - .1, OQ['top_floor'], [(z, z + FLOOR - .45) for z in zs[:-1]])
    floors_banded(C, p, zs, 1.4, .45, 1.05, lambda N: 'rail' if not street(N) else 'balustrade')
    prism(C['white'], offset(r, 1.4), OQ['top_floor'] - .3, OQ['top_floor'])
    for i, a, b, N, L in edges(r):
        if L > 12: along(C['white'], a, b, N, spaced(L, OQ['bay'], ends=True), .45, -.4, 1.4, OQ['base'], OQ['top_floor'])
        for z in zs[:-1:2]:
            if L > 3: along(C['mullion'], a, b, N, spaced(L, 1.75), .1, -.42, -.3, z, min(z + 2 * FLOOR, OQ['top_floor']))
    # the top floor, set back, and its blade
    t = p.buffer(-1.5, join_style=2); t = Polygon(t.exterior.coords[::-1]) if not t.exterior.is_ccw else t
    solid(C['window'], t, OQ['top_floor'], OQ['roof'])
    for i, a, b, N, L in edges(ring(t)):
        if L > 3: along(C['white'], a, b, N, spaced(L, 3.5), .15, -.05, .1, OQ['top_floor'], OQ['roof'])
    band(C['rail'], r, 1.3, 1.4, OQ['top_floor'], OQ['top_floor'] + 1.05)
    prism(C['roof'], r, OQ['roof'] - .1, OQ['blade'] - .1); band(C['white'], r, -.6, 1.2, OQ['roof'], OQ['blade'])
    # plant at the north end (the orthophoto: a box about 9 by 9 m), lift overruns, the oval canopy at the south end
    a, b = xy([OPERA_QUAYS[0], OPERA_QUAYS[24]])                                    # the north front's ends
    n0 = (a + b) / 2; S = np.array([0.12, -.99]); E = np.array([.99, .12])
    prism(C['plant'], [n0 + S * 6 - E * 4.5, n0 + S * 6 + E * 4.5, n0 + S * 15 + E * 4.5, n0 + S * 15 - E * 4.5], OQ['blade'], OQ['plant'])
    prism(C['white'], [n0 + S * 5.6 - E * 4.9, n0 + S * 5.6 + E * 4.9, n0 + S * 15.4 + E * 4.9, n0 + S * 15.4 - E * 4.9], OQ['plant'], OQ['plant'] + .35)
    sw, se = xy([OPERA_QUAYS[14], OPERA_QUAYS[10]]); c = sw + (se - sw) * .42 - S * 10.5
    h = ellipse(0, 0, 7.0, 5.0, 24); h = Polygon(np.asarray(h.exterior.coords)[:, 0:1] * E + np.asarray(h.exterior.coords)[:, 1:2] * -S + c)
    prism(C['white'], h, 42.6, 43.0)
    for t2 in np.linspace(0, 2 * np.pi, 7)[:-1]:
        q = c + E * 5.6 * math.cos(t2) - S * 3.8 * math.sin(t2); revolve(C['white'], q[0], q[1], [(.15, OQ['blade']), (.15, 42.6)], 6)
    roofs(C, p.buffer(-3.0, join_style=2).difference(h.buffer(1)).difference(Polygon([n0 + S * 5 - E * 6, n0 + S * 5 + E * 6, n0 + S * 16 + E * 6, n0 + S * 16 - E * 6])),
          OQ['blade'], plant=[(.5, .3, 5, 4)], base=OQ['roof'])


def quay_grand(C):
    """The Quay Grand (the photograph from the quay square on, scaled by people at 23 px a metre and by its seven bays; the
    row across the cove): square stone columns to 7 m with a glazed mezzanine between them; a stone grid of seven bays
    beside a stone core at the north end, its piers 0.9 m wide standing 1.8 m before the glazing, glass balustrades at the
    slab edges; over the ninth floor blue steel columns instead of piers, and long white sunshades; the top floor set back
    under a roof blade; a stone south wall; a glass lift at the north-west corner."""
    p = poly(QUAY_GRAND, .1); r = ring(p)
    colonnade(C, p, QG['col'] + .5, QG['base'], 'square', 6.4, 1.3, z_mezz=QG['mezz'],
              stations=lambda L: [0, QG['core']] + [QG['core'] + (L - QG['core']) * k / QG['bays'] for k in range(1, QG['bays'] + 1)])
    zs = [QG['base'] + k * QG['floor'] for k in range(QG['n'] + 1)]
    body(C, 'body_qg', p, 1.6, QG['base'] - .1, zs[-2], [(z, z + QG['floor'] - .45) for z in zs[:-2]])
    for k, z in enumerate(zs[:-1]):
        prism(C['qg'], offset(r, STONE_PROJ), z - .45, z)
    for z in zs[:-1]: band(C['balustrade'], r, STONE_PROJ - .1, STONE_PROJ - .05, z, z + 1.05)
    for i, a, b, N, L in edges(r):
        if west(N):
            us = [QG['core']] + [QG['core'] + (L - QG['core']) * k / QG['bays'] for k in range(1, QG['bays'] + 1)]
            us[-1] = L - .45
            along(C['qg'], a, b, N, us, .9, -1.7, STONE_PROJ + .1, QG['base'], zs[QG['grid']])
            along(C['blue'], a, b, N, us[1:-1], .4, -.6, -.2, zs[QG['grid']], zs[-1])
            along(C['qg'], a, b, N, [QG['core'] / 2], QG['core'], -1.7, STONE_PROJ + .1, QG['base'], zs[-1] + .5)    # the core
            for k in (10, 11):                                                                     # the sunshades
                along(C['blade'], a, b, N, [(us[1] + us[-2]) / 2], us[-2] - us[1], -.5, 1.6, zs[k] + 2.1, zs[k] + 2.35)
            lift = a + (b - a) / L * 1.2                                                            # the glass lift
            prism(C['window'], [lift + N * 2.6, lift + (b - a) / L * 3.6 + N * 2.6, lift + (b - a) / L * 3.6 - N * .2, lift - N * .2], QG['base'], zs[-1] + 2.5)
            prism(C['white'], [lift + N * 2.7, lift + (b - a) / L * 3.7 + N * 2.7, lift + (b - a) / L * 3.7 - N * .3, lift - N * .3], zs[-1] + 2.5, zs[-1] + 2.8)
        elif street(N):
            us = spaced(L, 6.4, ends=True); us[0] += .45; us[-1] -= .45
            along(C['qg'], a, b, N, us, .9, -1.7, STONE_PROJ + .1, QG['base'], zs[-2])
        else:                                       # the ends: the south wall solid stone (its name on it), the north a core with a slot
            prism(C['qg'], [a + N * .3, b + N * .3, b - N * 2.0, a - N * 2.0], QG['base'], zs[-1] + .5)
            s = 0.5 if N[1] > 0 else 0.8
            along(C['window'], a, b, N, [L * s], 2.2, .3, .35, QG['base'] + 1, zs[-2] - 1)
    # the top floor set back, curved glass under the blade (simplified to straight)
    t = p.buffer(-1.2, join_style=2); t = Polygon(t.exterior.coords[::-1]) if not t.exterior.is_ccw else t
    solid(C['window'], t, zs[-2], zs[-1])
    prism(C['qg'], offset(r, STONE_PROJ), zs[-1] - .4, zs[-1])
    prism(C['roof'], r, zs[-1] - .1, QG['blade'] - .1); band(C['blade'], r, 0, 1.5, zs[-1] + .1, QG['blade'])
    band(C['blue'], r, .9, 1.0, zs[-1], zs[-1] + .1)
    roofs(C, p.buffer(-2.5, join_style=2), QG['blade'], plant=[(.5, .55, 8, 6), (.3, .25, 5, 5)])


def roofs(C, area, z, plant=(), base=None):
    """Plant rooms (at fractions of the roof's extent, with their size in metres) and rows of solar panels on the rest."""
    x0, y0, x1, y1 = area.bounds; boxes = []
    for fx, fy, w, d in plant:
        c = (x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy); q = rect(c[0] - w / 2, c[1] - d / 2, c[0] + w / 2, c[1] + d / 2).intersection(area)
        if q.area > 4: solid(C['plant'], q, z - .5, z + 2.4); boxes.append(q.buffer(1.0))
    free = area.difference(union_all(boxes)) if boxes else area
    for y in np.arange(y0 + .5, y1, 3.6):               # rows of panels in arrays about 18 m long
        for x in np.arange(x0 + .5, x1, 19.0): solid(C['solar'], rect(x, y, x + 18.0, y + 2.0).intersection(free).buffer(-.3, join_style=2), z, z + .45)


def canopy_n(C):
    """The glass canopy at the north-west corner (OSM way 1118329030), on four posts: about 4.5 m up, read off "The Toaster"."""
    p = poly(CANOPY_N, 0); r = ring(p)
    prism(C['canopy'], p, ZQ + 4.4, ZQ + 4.6)
    for q in offset(r, -.4): revolve(C['steel'], q[0], q[1], [(.1, ZB), (.1, ZQ + 4.4)], 6)


def toaster():
    p = Paint()
    C = dict(white=p(WHITE), cream=p(CREAM), qg=p(QG_STONE), column=p(COLUMN), granite=p(GRANITE), balustrade=p(BALUSTRADE),
             rail=p(RAIL), blue=p(BLUE), blind=p(BLIND), roof=p(ROOF), solar=p(SOLAR), plant=p(PLANT), garden=p(GARDEN),
             canopy=p(CANOPY), window=p(WINDOW, GLASS), body_b=p(BODY_B), body_oq=p(BODY_OQ), body_qg=p(BODY_QG), shop=p(SHOP, GLASS), mullion=p('#6d7477'), steel=p('#7d8487'), blade=p('#efeee9'))
    bennelong(C); slot(C); opera_quays(C); quay_grand(C); canopy_n(C)
    return p.models('Bennelong Apartments')
