"""Governor Phillip Tower and Governor Macquarie Tower, 1 Farrer Place, Sydney (Denton Corker Marshall; Governor Phillip
Tower 1990-93, Governor Macquarie Tower 1994; engineers Ove Arup & Partners, builder Grocon): the two towers, the podium
round the lower one, the glazed atrium and the entrance canopy between them. Hand-built as painted pieces
(cities/painted.py), one for each colour and light. The Museum of Sydney and the terraces on Phillip and Young Streets
belong to the same complex but have their own footprints, which the ordinary bake handles; they are left alone.

What it is, from the outside: Governor Phillip Tower is a sheer rectangular shaft, 36.6 m across (east-west) and 49 m
long, its faces a grid of polished grey granite: three bays a short face and four a long one between broad granite piers,
each bay a band of windows a floor under a granite spandrel, thin stainless steel mullions running through each group of
three floors and a stainless line across the face between the groups. One pale band of plant floors breaks the grid near
the top. The shaft stands on a solid block of zinc cladding in standing seams, ten storeys of it, which rises behind the
museum; on Young Street it is cut back over the foyer and stands on legs. On the shaft's top, set back from the granite, a
glass crown three storeys high in a ring of glazed boxes, one a bay, and in the slots between them, on every bay line,
the "milk crate": ten stainless steel blades, one at each end of the five lines of the grid, each rising from the parapet
at the face to the top and falling inward along a sloping top edge to the crown's roof. A mast stands on the roof. Governor
Macquarie Tower, south of it and lower, has the same granite grid on a staggered plan, three flat roofs with cooling
towers on the eastern one; it rises from a sandstone podium whose roof is a terrace by Young Street.

Sources
  OpenStreetMap (fetched 2026-12): "Governor Phillip Tower" (way 232511784, 62 levels, height 227), "Governor Macquarie
    Tower" (way 232511783, 41 levels, height 145: its outline is the roof's, three slabs as the orthophoto shows them), the
    podium round it (way 625501633, building=office, height 9), the atrium between the towers (way 625501636,
    building:part, 9 to 48 m) and the canopy over the Phillip Street entrance (way 625501634, building=roof, 5 m). Their
    edges all lie on one grid, 5.5 degrees east of north (ROT); the plans below are those outlines in that grid (a across,
    b along, metres from C). The museum (way 409035048) and the terraces (ways 625501635, 1537669495-1537669502) are not
    modelled.
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery, read at 12 px/m in the towers' grid): Governor Phillip Tower's roof,
    36.6 by 49 m inside its parapet; the blades on the bay lines (12.2 m apart), the crown's ring of glazed boxes, the
    plant on its roof; Governor Macquarie Tower's three roofs and cooling towers; the podium's terrace. The roof is drawn a
    little north of the base by the camera's lean; the tower is placed with its north face on OSM's line and its south
    face 2.4 m short of OSM's (the strip between is the foyer).
  NSW 5 m elevation model (bare earth, m AHD): DEM, sampled on a 10 m grid: 15.0 at Young and Bridge Streets, 21 to 22.5
    on Phillip Street beside the tower, 24.6 at Farrer Place.
  CTBUH Skyscraper Center: 227 m architectural, 254.1 m to the tip, 54 floors above ground. Wikipedia "Governor Phillip
    Tower": 227 m, 62 floors, grey granite and glass, zinc-plated transfer beams, the tower ten floors above the street on
    a four-level podium, the "milk crate" of steel blades; Governor Macquarie Tower 41 storeys, the same facade on a
    staggered form with no crown. Denton Corker Marshall, project page: polished grey granite shaft, a cap of slender
    stainless steel fins. Freyssinet, "One Farrer Place: GPT rooftop fins" (2024): one fin repaired and the remaining nine,
    ten in all. Dexus: typical floors 1,200 to 1,460 m2 (rectangular, which the 36.6 by 49 m plan agrees with).
  Photographs on Wikimedia Commons, matched by eye: "Governor Phillip Tower Sydney 04" and "GPT from the Botanic Gardens"
    (east and north faces, the crown, the plant band), "AUS Sydney, Central Business District, Bridge Street 002" (the
    crown from the north-west, close: the blades, the glazed boxes, the mullions, seven windows a bay), "Quay Quarter
    Tower, Governor Phillip Tower, Sydney, 2023, 01" and "03", "AMP Centre and Governor Phillip Tower", "Big End of Town -
    panoramio", "... with their heads in the clouds. - panoramio" (the mast), "AUS Sydney, Central Business District,
    Phillip Street 001" (the east face square on, for the crown's heights), "Window Cleaners - panoramio" (the grid
    close), "Govenor phillip tower 1" and "Govenor Phillip Tower" (the crown), "Sydney NSW 2000, Australia - panoramio
    (374)" and "Museum of Sydney 2010", "Museum of Sydney (1)" (the zinc block over the museum), "Governor Phillip Tower
    from Circular Quay" (the porch and a leg on Young Street, from below).

What is measured and what is read off photographs
  Published: the blades' top 227 m and the mast's tip 254.1 m, taken from the foyer level on Phillip Street (ZF, 22.5 m
    AHD); the ten blades; the plan (orthophoto and OSM, to about a metre); OSM's heights for the atrium (48 m), the
    canopy (5 m), the podium (9 m) and Governor Macquarie Tower (145 m, taken from Farrer Place: 168.5 m AHD).
  Read off photographs, scaled by the faces' widths and by the floors: the crown (the granite stops 21 m below the
    blades' tops, the glass top 12.5 m over it, the blades' tops falling about 8.5 m over 7.5 m inward); the zinc block to
    the first office floor 41.5 m over the foyer, which with Wikipedia's ten floors and CTBUH's 54 leaves 45 office
    floors of 3.66 m in fifteen groups of three; the windows (1.85 m of each floor, seven a bay on Governor Phillip Tower,
    four on Governor Macquarie Tower), the piers (1.2 m), the plant band (the 36th and 37th office floors).
  Estimated with nothing better than a judgement: the porch on Young Street (12 m high, 5 m deep, three legs); Governor
    Macquarie Tower's floors (its lowest office floor over the podium at 33 m AHD) and its three roofs at one height (no
    photograph shows it whole; the stagger is the plan's); the podium's roof at 31 m AHD; the plant on the roofs.
Simplified: the windows are one band a floor with mullions laid on it, not cut panes; spandrels and glass are bands of
triangular section (an upright face and a sloped back), which cost two thirds of a box; the granite's joints, the
blades' structure and the glazed boxes' panels are left out; the foyer and the shops at the foot are glass walls. For the
coarse levels (lod.py) the shafts' bodies carry the colour granite and glass average to from afar, the bands run half a
face so the far level drops them, and the blades, piers and mast are whole solids that it keeps.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS

# ---- the frame: metres east (x) and north (y) of ORIGIN, z metres AHD; shifted into the city's frame at the end
ORIGIN = (151.2116, -33.8638)
# ground, m AHD: the NSW 5 m elevation model sampled on a 10 m grid over the site (rows by y, columns by x)
DEM_X = [-60, -50, -40, -30, -20, -10, 0, 10]
DEM_Y = [-120, -110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10]
DEM = [[21.7, 22.1, 22.5, 23.0, 23.5, 24.3, 24.7, 24.8],
       [21.4, 21.8, 22.1, 22.5, 23.3, 24.1, 24.5, 24.5],
       [20.7, 21.1, 21.6, 22.3, 23.1, 24.0, 24.3, 24.2],
       [20.1, 20.6, 21.3, 22.1, 22.9, 23.7, 24.0, 24.0],
       [19.7, 20.3, 21.0, 21.8, 22.6, 23.3, 23.7, 23.7],
       [19.3, 19.8, 20.6, 21.4, 22.1, 23.0, 23.5, 23.5],
       [18.8, 19.2, 19.9, 20.6, 21.4, 22.4, 23.2, 23.2],
       [18.3, 18.7, 19.4, 20.0, 20.7, 21.9, 22.9, 22.9],
       [17.7, 18.2, 18.8, 19.5, 20.2, 21.0, 22.2, 22.6],
       [17.0, 17.4, 18.2, 19.0, 19.9, 20.6, 21.6, 22.2],
       [16.4, 16.6, 17.4, 18.3, 19.3, 19.9, 21.0, 21.8],
       [15.9, 15.8, 16.6, 17.7, 18.6, 19.2, 20.4, 21.2],
       [15.4, 15.5, 16.3, 17.2, 18.0, 18.5, 19.9, 20.7],
       [15.0, 15.3, 15.6, 16.9, 17.5, 17.8, 18.8, 20.0]]
ZB = 14.5                       # every wall goes down to here, 1.4 m below the lowest ground the site touches (Young St, north)

# ---- the towers' own frame: a across (east-south-east), b along (north-north-east), metres from C (see the header)
ROT = 5.5                       # bearing of b, degrees east of north
C = (-28.99, -25.32)            # Governor Phillip Tower's centre, metres from ORIGIN
# ---- Governor Phillip Tower
HA, HB = 18.3, 24.5             # half its width (a) and length (b): 36.6 by 49.0 m
ZF = 22.5                       # the foyer floor, level with Phillip Street beside it
TOP = ZF + 227.0                # the blades' tops, 227 m up (CTBUH, Wikipedia)
MAST = ZF + 254.1               # the mast's tip (CTBUH)
PT = TOP - 21.0                 # the granite shaft's top
GT = PT + 12.5                  # the glass crown's roof
Z1 = 64.0                       # the lowest office floor; the shaft's base band below it
NF = 45                         # office floors, in fifteen groups of three
SILL, HEAD = 1.0, 2.85          # window sill and head above each floor
F = (PT - SILL - Z1) / NF       # floor to floor (3.66 m)
PLANT = (35, 36)                # the pale plant band (the floors from the bottom of the shaft, 0 the lowest)
BAY = 12.2                      # bay width: three bays across, four along
WIN = 6                         # windows a bay a floor (Governor Phillip Tower)
PORCH, PORCH_D = ZF + 12.0, 5.0  # the porch under the shaft on Young Street: its soffit, its depth
MAST_AT = (1.5, 5.0)            # the mast's foot on the crown's roof
LF = 7.5                        # a blade's run in from the face to where its top meets the crown's roof
# ---- Governor Macquarie Tower, its podium, the atrium and the canopy between the towers (OSM outlines in the a, b frame)
GMT = [(-6.65, -34.1), (18.65, -34.0), (18.65, -38.6), (32.75, -38.5), (32.55, -79.7), (18.65, -80.0), (18.65, -75.7),
       (6.15, -75.7), (6.15, -67.8), (-6.65, -67.8)]
GMT_TOP = 168.5                 # 145 m (OSM) above Farrer Place
GZ1 = 33.0                      # its lowest office floor, over the podium
PODIUM_TOP = 31.0               # the podium's roof terrace
ATRIUM_TOP = ZF + 45.5          # the atrium between the towers (OSM: 9 to 48 m)
CANOPY_Z = ZF + 5.0             # the canopy over the Phillip Street entrance (OSM: 5 m)
GPT_SITE = [(-17.95, -26.9), (18.35, -26.9), (18.45, -24.3), (18.35, -21.8), (23.55, -21.9), (24.35, 2.2), (24.85, 17.8),
            (34.05, 17.5), (34.45, 25.6), (-17.95, 24.7)]
PODIUM = [(-17.95, -26.7), (-2.85, -27.0), (-2.85, -34.1), (-6.65, -34.1), (-6.65, -67.8), (6.15, -67.8), (6.15, -75.7),
          (18.65, -75.7), (18.65, -80.0), (32.55, -79.7), (32.65, -85.3), (30.35, -86.3), (28.35, -87.1), (25.75, -87.9),
          (22.35, -88.5), (19.25, -88.9), (-15.45, -60.7), (-18.05, -60.5)]
ATRIUM = [(-2.85, -27.0), (8.85, -27.2), (8.85, -34.1), (-2.85, -34.1)]
CANOPY = [(8.85, -27.2), (32.75, -27.2), (32.75, -34.4), (18.65, -34.0), (8.85, -34.1)]

GRANITE = '#8c8681'             # the grey granite, honed ("GPT from the Botanic Gardens", sunlit north face: #a9a5a1; shade #6e6a67)
BODY = '#7b7a7b'                # the shaft under its cladding: granite and glass as they average from afar
TGLASS = '#2f4258'              # the windows, blue in the sky's reflection
LOUVRE = '#a19d98'              # the plant floors' panels
STEEL = '#c9cdd0'               # stainless steel lines and edges
FIN = '#b3bcc3'                 # the crown's stainless steel blades
CGLASS = '#28394c'              # the crown's glass
ZINC = '#9a9ea1'                # the zinc cladding of the block under the shaft and its legs ("Museum of Sydney 2010", in sun)
DARKC = '#22282e'               # the crown's core and slots, in shadow
JOINT = '#7d8285'               # the zinc's standing seams, in their own shade
FAN = '#55595c'                 # the cooling towers' fans
SOFFIT = '#4f5256'              # the soffits under the shaft
FGLASS = '#3b4a55'              # the foyer's and the atrium's glass
SAND = '#c8b48f'                # the sandstone podium
DECK = '#7f7d79'                # roofs
PLANTRM = '#9a9894'             # roof plant
PAVING = '#9e9a92'
GREEN = '#5d7444'
BEACON = '#ff3b2b'

R = math.radians(ROT)
EA = np.array([math.cos(R), -math.sin(R)])          # the a axis on the map
EB = np.array([math.sin(R), math.cos(R)])           # the b axis


def xy(a, b): return np.asarray(C) + np.multiply.outer(a, EA) + np.multiply.outer(b, EB) if np.ndim(a) else np.asarray(C) + a * EA + b * EB


def ground(x, y):
    """Ground (m AHD) at a map point, bilinear in the elevation model's grid."""
    gx = np.interp(x, DEM_X, np.arange(len(DEM_X))); gy = np.interp(y, DEM_Y, np.arange(len(DEM_Y)))
    i, j = min(int(gx), len(DEM_X) - 2), min(int(gy), len(DEM_Y) - 2); s, t = gx - i, gy - j; D = DEM
    return (D[j][i] * (1 - s) + D[j][i + 1] * s) * (1 - t) + (D[j + 1][i] * (1 - s) + D[j + 1][i + 1] * s) * t


def gab(a, b): return float(ground(*xy(a, b)))


def frame(p, N):
    """A Wall (cities/painted.py) standing at map point p, facing the map direction N, w the height in m AHD."""
    o = Wall.__new__(Wall); o.O = np.array([p[0], p[1], 0.]); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


def face(p0, p1):
    """The wall along an edge of a plan drawn anticlockwise in (a, b): u runs from p0 to p1, d outward. Returns it and its length."""
    p0, p1 = np.asarray(p0, 'f8'), np.asarray(p1, 'f8'); t = p1 - p0; L = float(np.hypot(*t)); t = t / L
    n = np.array([t[1], -t[0]])                                       # outward, for an anticlockwise plan
    N = n[0] * EA + n[1] * EB; W = frame(xy(*p0), N)
    if np.dot(W.U[:2], t[0] * EA + t[1] * EB) < 0: raise ValueError('plan not anticlockwise')
    return W, L


class Flat(Wall):
    """A frame lying on the map: u is x, w is y and d is z, so relief() extrudes a plan (holes and all) between heights."""
    def __init__(s): pass
    def P(s, u, w, d):
        u, w, d = (np.asarray(v, 'f8') for v in np.broadcast_arrays(u, w, d)); return np.stack([u, w, d], -1)


FLAT = Flat()


def plan(pts):
    """A plan given in (a, b) as a map polygon."""
    return Polygon([tuple(xy(a, b)) for a, b in pts]).buffer(0)


def slab(m, poly, z0, z1):
    if not poly.is_empty: FLAT.relief(m, poly, z1, z0)


def abox(m, a0, a1, b0, b1, z0, z1): slab(m, plan([(a0, b0), (a1, b0), (a1, b1), (a0, b1)]), z0, z1)


def edges(pts):
    pts = list(pts); return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


WEDGE = np.array([[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]])


def wedge(m, W, u, w0, w1, d0, d1, hw):
    """A mullion of triangular section on a wall: its base 2hw wide on the plane d0, its edge at d1, from w0 to w1. Eight
    triangles where a box takes twelve; its base is hidden against what it stands on."""
    V = W.P([u - hw, u + hw, u, u - hw, u + hw, u], [w0, w0, w0, w1, w1, w1], [d0, d0, d1, d0, d0, d1]).reshape(6, 3)
    f = WEDGE[:, ::-1] if np.dot(np.cross(V[1] - V[0], V[2] - V[0]), V[3] - V[0]) < 0 else WEDGE
    m.add(V, f)


def band(m, W, u0, u1, w0, w1, d, back):
    """A band across a wall from u0 to u1, its face upright at depth d from w0 to w1, of triangular section: its upper
    edge runs back to the depth `back`, its lower edge is a knife. Eight triangles where a box takes twelve; what it
    leaves open (a sliver under its lower edge) is hidden by the band below it."""
    V = W.P([u0, u0, u0, u1, u1, u1], [w0, w1, w1, w0, w1, w1], [d, d, back, d, d, back]).reshape(6, 3)
    f = WEDGE[:, ::-1] if np.dot(np.cross(V[1] - V[0], V[2] - V[0]), V[3] - V[0]) < 0 else WEDGE
    m.add(V, f)


# ------------------------------------------------------------------ the granite-and-glass grid (both towers)
def grid_face(C, W, L, z1, nf, win=WIN, plant=()):
    """One face of a shaft: bays about BAY wide between granite piers that stand proud; in each bay, each floor, a band of
    `win` windows under a granite spandrel, with stainless mullions between them that run on through the spandrels and stop
    at every third floor, where a stainless line crosses the face. Cut for the coarse levels (lod.py): the glass and the
    spandrels run half a face at most and the mullions a floor, so the middle level keeps the bands and the far one only
    the body behind them, in the colour they average to."""
    nb = max(1, round(L / BAY)); piers = [k * L / nb for k in range(nb + 1)]
    halves = [(0.0, L)] if L < 30 else [(0.0, L / 2), (L / 2, L)]
    for k in range(nf):
        z = z1 + k * F; top = z1 + (k + 1) * F + SILL
        for u0, u1 in halves:
            band(C['granite'], W, u0, u1, z + HEAD, top, 0, -.36)                                      # spandrel
            band(C['louvre' if k in plant else 'glass'], W, u0, u1, z + SILL, z + HEAD, -.2, -.36)      # windows
        if k % 3 == 0:
            for u0, u1 in halves: W.box(C['steel'], u0, u1, z - .07, z + .07, -.36, .04)
        if k in plant: continue
        w1 = z + (HEAD if k % 3 == 2 or k == nf - 1 else F + SILL)
        for p0, p1 in zip(piers, piers[1:]):                                                        # mullions
            n = max(2, round((p1 - p0) / BAY * win))
            for i in range(1, n):
                wedge(C['steel'], W, p0 + .6 + (p1 - p0 - 1.2) * i / n, z + SILL, w1, -.2, .1, .1)
    for u0, u1 in halves: W.box(C['granite'], u0, u1, z1 - 1.6, z1 + SILL, -.36, 0)               # the base band
    for u0, u1 in halves: W.box(C['steel'], u0, u1, z1 - 1.75, z1 - 1.55, -.36, .05)
    for i, u in enumerate(piers):                                                                  # piers, the shaft's height
        a, b = (u - .6, u + .6) if 0 < i < nb else ((-.3, .9) if i == 0 else (L - .9, L + .3))
        W.box(C['granite'], a, b, z1 - 1.6, z1 + nf * F + SILL, -.36, .25)


def shaft(C, pts, z1, nf, win=WIN, plant=()):
    """A shaft on an anticlockwise plan in (a, b): its body in the averaged colour, the grid on every face."""
    P = plan(pts); slab(C['body'], P.buffer(-.36, join_style=2), z1 - 1.6, z1 + nf * F + SILL)
    for p0, p1 in edges(pts):
        W, L = face(p0, p1); grid_face(C, W, L, z1, nf, win, plant)


# ------------------------------------------------------------------ Governor Phillip Tower
def ring_cut(inset0, inset1, slots, slot_w):
    """The band between two insets of the tower's plan, cut across at the blades' lines: a list of map polygons."""
    o = rect(-HA + inset0, -HB + inset0, HA - inset0, HB - inset0); i = rect(-HA + inset1, -HB + inset1, HA - inset1, HB - inset1)
    cut = union_all([rect(a - slot_w / 2, -HB - 1, a + slot_w / 2, HB + 1) for a in slots[0]] +
                    [rect(-HA - 1, b - slot_w / 2, HA + 1, b + slot_w / 2) for b in slots[1]])
    g = o.difference(i).difference(cut)
    return [plan(list(q.exterior.coords)[:-1]) for q in getattr(g, 'geoms', [g])]


def gpt_crown(C):
    """The crown: the granite's coping; over it, set back, a glass top three storeys high in a band of glazed boxes, one a
    bay, with dark slots between them where the blades stand; a plant deck on its roof and the mast; and ten stainless
    steel blades on the bay lines, one at each end of each line, each rising from the parapet at the face to the top and
    falling inward along its top edge until it meets the crown's roof."""
    abox(C['granite'], -HA - .1, HA + .1, -HB - .1, HB + .1, PT - .7, PT)                         # the parapet's coping
    slots = ((-BAY / 2, BAY / 2), (-BAY, 0.0, BAY))
    abox(C['dark'], -HA + 3.0, HA - 3.0, -HB + 3.0, HB - 3.0, PT, GT - .3)                         # the core behind the boxes
    for q in ring_cut(1.0, 3.05, slots, 1.8): slab(C['cglass'], q, PT, GT)                         # the glazed boxes
    for q in ring_cut(.9, 1.3, slots, 1.8): slab(C['steel'], q, GT - .45, GT)                      # their copings
    for q in ring_cut(.95, 1.2, slots, 1.8): slab(C['steel'], q, PT + 4.4, PT + 4.8)               # a transom
    for p0, p1 in edges([(-HA + 1, -HB + 1), (HA - 1, -HB + 1), (HA - 1, HB - 1), (-HA + 1, HB - 1)]):
        W, L = face(p0, p1)
        for u in np.arange(1.5, L - 1, 1.5):                                                       # its mullions, in two lengths
            for w0, w1 in ((PT, PT + 4.4), (PT + 4.8, GT - .45)): wedge(C['steel'], W, u, w0, w1, 0, .12, .08)
    abox(C['deck'], -HA + 1.3, HA - 1.3, -HB + 1.3, HB - 1.3, GT - .3, GT + .2)
    abox(C['plant'], -8.5, 8.5, -11, 9, GT + .2, GT + 3.6)                                          # plant rooms on the deck
    abox(C['plant'], -4, 4, 9, 15, GT + .2, GT + 5.0)
    prof = Polygon([(-.35, PT - .7), (-.35, TOP), (LF, GT + .3), (LF, PT)])
    for bf in slots[1]:                                                                            # on the long faces' bay lines
        for s in (1, -1): frame(xy(s * HA, bf), s * EB).relief(C['fin'], prof, .3, -.3)          # u runs inward
    for af in slots[0]:                                                                            # on the short faces'
        for s in (1, -1): frame(xy(af, s * HB), -s * EA).relief(C['fin'], prof, .3, -.3)
    p = xy(*MAST_AT); C['steel'].beam(np.array([*p, GT]), np.array([*p, MAST]), np.array([1., 0, 0]), .7, .7)
    C['beacon'].beam(np.array([*p, MAST - .1]), np.array([*p, MAST + .6]), np.array([1., 0, 0]), .6, .6)
    q = xy(-6.0, -4.0); C['steel'].beam(np.array([*q, GT]), np.array([*q, GT + 14.0]), np.array([1., 0, 0]), .3, .3)


def gpt_base(C):
    """The zinc-clad block under the shaft that carries it, ten storeys of it, solid but for the porch on Young Street:
    there it is cut back over the foyer's glass wall and stands on three zinc legs, a soffit under the overhang."""
    zt = Z1 - 1.6
    abox(C['zinc'], -HA + .4, HA - .4, -HB + .4, HB - .4, PORCH, zt)
    abox(C['zinc'], -HA + PORCH_D, HA - .4, -HB + .4, HB - .4, ZB, PORCH)
    abox(C['soffit'], -HA + .4, -HA + PORCH_D, -HB + .4, HB - .4, PORCH - .4, PORCH + .02)
    abox(C['fglass'], -HA + PORCH_D - .3, -HA + PORCH_D + .1, -HB + .6, HB - .6, ZB, PORCH - .3)
    for b in (-HB + 1.9, 0.0, HB - 1.9):
        abox(C['zinc'], -HA + .6, -HA + 3.4, b - 1.4, b + 1.4, ZB, PORCH)
    for p0, p1 in edges([(-HA + .4, -HB + .4), (HA - .4, -HB + .4), (HA - .4, HB - .4), (-HA + .4, HB - .4)]):
        W, L = face(p0, p1)                                                                         # the zinc's standing seams
        for u in np.arange(1.2, L - .6, 2.4):
            for w0, w1 in ((PORCH, (PORCH + zt) / 2), ((PORCH + zt) / 2, zt)): wedge(C['joint'], W, u, w0, w1, 0, .12, .1)


# ------------------------------------------------------------------ Governor Macquarie Tower and the podium
def gmt(C):
    """Governor Macquarie Tower: the same grid on a staggered plan, the parapet and a plant screen over its roofs, the
    cooling towers on the east one; its foot glazed under the podium."""
    nf = int((GMT_TOP - 3.5 - SILL - GZ1) // F)
    shaft(C, GMT, GZ1, nf, 4)
    zt = GZ1 + nf * F + SILL; P = plan(GMT)
    slab(C['granite'], P.buffer(.1, join_style=2), zt - .6, zt + .3)
    slab(C['deck'], P.buffer(-.6, join_style=2), zt, zt + .4)
    slab(C['granite'], P.difference(P.buffer(-.6, join_style=2)), zt, GMT_TOP - 2.0)
    for q in ([(-6.65, -34.1), (6.15, -34.1), (6.15, -67.8), (-6.65, -67.8)], [(6.15, -34.0), (18.65, -34.0), (18.65, -75.7), (6.15, -75.7)]):
        slab(C['steel'], plan(q).exterior.buffer(.25, cap_style=2).intersection(P), zt, GMT_TOP - 2.0)   # the parapets between the roofs
    abox(C['plant'], 19.6, 31.8, -40.0, -54.0, zt, GMT_TOP)                                         # plant room
    abox(C['plant'], 19.6, 31.8, -55.0, -78.8, zt, GMT_TOP - 2.6)                                   # cooling towers
    for b in np.linspace(-57.5, -76.0, 6):
        for a in (23.0, 28.2): revolve(C['fan'], *xy(a, b), [(1.9, GMT_TOP - 2.65), (1.9, GMT_TOP - 1.6)], 10)
    abox(C['plant'], 9.0, 16.0, -45.0, -50.0, zt, zt + 4.0)
    slab(C['fglass'], P.buffer(-1.5, join_style=2), ZB, GZ1 - 1.5)


def revolve(m, cx, cy, prof, n=12):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) up its side (cf. sydney_mlc_centre)."""
    prof = [(0.0, prof[0][1])] + list(prof) + [(0.0, prof[-1][1])]
    t = np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, z in prof:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, z)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, z))); rings.append(list(range(k, k + n)))
    Fs = []
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            for f in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                if len(set(f)) == 3: Fs.append(f)
    m.add(np.array(V), np.array(Fs))


def podium(C):
    """What stands round the towers on their footprints: the podium round Governor Macquarie Tower, sandstone, with
    planters on its roof terrace by Young Street; the glazed atrium between the towers; the canopy over the Phillip Street
    entrance; the low sandstone podium between Governor Phillip Tower and the Phillip Street terraces; the foyer's glass
    strip south of the tower."""
    P = plan(PODIUM).difference(plan(GMT)).difference(plan(ATRIUM))
    slab(C['sand'], P, ZB, PODIUM_TOP); slab(C['paving'], P.buffer(-.5, join_style=2), PODIUM_TOP, PODIUM_TOP + .15)
    slab(C['sand'], P.difference(P.buffer(-.5, join_style=2)), PODIUM_TOP, PODIUM_TOP + 1.1)
    T = plan([(-17.4, -36.0), (-7.2, -36.0), (-7.2, -60.0), (-17.4, -60.0)]).intersection(P)
    for b in np.arange(-38.0, -59.0, -4.0):                                                         # planters on the terrace
        slab(C['green'], plan([(-16.6, b - 1.2), (-14.8, b - 1.2), (-14.8, b + 1.2), (-16.6, b + 1.2)]).intersection(T), PODIUM_TOP, PODIUM_TOP + 1.4)
    G = plan(GPT_SITE).difference(plan([(-HA, -HB), (HA, -HB), (HA, HB), (-HA, HB)]))
    south = G.intersection(plan([(-HA - 1, -HB - 5), (HA + 1, -HB - 5), (HA + 1, -HB), (-HA - 1, -HB)]))
    slab(C['fglass'], south, ZB, ZF + 9.0); slab(C['deck'], south, ZF + 9.0, ZF + 9.3)
    east = G.difference(south)
    slab(C['sand'], east, ZB, ZF + 7.5); slab(C['deck'], east.buffer(-.4, join_style=2), ZF + 7.5, ZF + 7.8)
    slab(C['fglass'], plan(ATRIUM), ZB, ATRIUM_TOP)
    A = plan(ATRIUM)
    for k in range(1, 12):                                                                         # the atrium's transoms
        z = ZF + (ATRIUM_TOP - ZF) * k / 12
        slab(C['steel'], A.buffer(.12, join_style=2).difference(A.buffer(-.1, join_style=2)), z - .08, z + .08)
    slab(C['steel'], plan(CANOPY), CANOPY_Z, CANOPY_Z + .5)


def governor_phillip_tower():
    p = Paint()
    C = dict(granite=p(GRANITE), body=p(BODY), glass=p(TGLASS, GLASS), louvre=p(LOUVRE), steel=p(STEEL), fin=p(FIN),
             cglass=p(CGLASS, GLASS), dark=p(DARKC, DARK), zinc=p(ZINC), joint=p(JOINT), soffit=p(SOFFIT, DARK),
             fglass=p(FGLASS, GLASS), sand=p(SAND), deck=p(DECK), plant=p(PLANTRM), fan=p(FAN), paving=p(PAVING),
             green=p(GREEN), beacon=p(BEACON, LIT))
    shaft(C, [(-HA, -HB), (HA, -HB), (HA, HB), (-HA, HB)], Z1, NF, WIN, PLANT)
    gpt_crown(C); gpt_base(C); gmt(C); podium(C)
    ox, oy = (float(v) for v in fwd(*ORIGIN))
    return [(n, k, V + np.array([ox, oy, 0.]), Fc, *rest) for n, k, V, Fc, *rest in p.models('Governor Phillip Tower')]
