"""The MLC Centre, now 25 Martin Place, Sydney (Harry Seidler & Associates with Pier Luigi Nervi; podium 1975, tower 1972-77,
opened 1978): the white octagonal office tower set diagonally to the street grid at the King Street end of an L-shaped site,
and the plaza and podium buildings between it and Martin Place, as they stand after the retail redevelopment (Woods Bagot
with Harry Seidler & Associates, built 2019-2023). Hand-built as painted pieces (cities/painted.py), one for each colour and
light.

What it is, from the outside: a square tower with broad chamfered corners, 42.6 m across its four broad faces (which face
north-east, south-east, south-west and north-west) and 48.4 m across the chamfers (which face the four streets' directions).
Eight massive white quartz columns stand at its eight corners; they are thickest and turned outward at the base and grow
slender as they rise, until near the top they are flush with the faces. Between them each face is a stack of precast
I-beam spandrels, one a floor, each with a long dished oval where its web thins at mid-span, over a band of dark glass set
back in their shade: strong horizontal banding. Twice up the shaft the spandrels give way to a double-height plant floor,
a dark lens-shaped opening across every face. The base is open: the columns come down past a high glass vestibule to the
upper plaza. The top is a plain parapet band; on the roof, inside it, a low deck with the plant room and cooling towers.
Around the tower: the plaza, with a round pool where the oculus over the lower concourse was, rises by a stepped ramp from
Martin Place and by a flight of stairs on the tower's axis to the tower's forecourt. On the Martin Place and Castlereagh
Street corner stands the Commercial Travellers' Club, the 'mushroom': a three-band drum on one fluted, flaring stem. On King
Street, two more round forms: the Theatre Royal's drum and a smaller half-mushroom carrying a plaza court; and at the King
and Castlereagh corner the new cylindrical entrance. Either side of the plaza, the new podium buildings of 2019-23: three
storeys of glass, cream precast bands and wavy ribbons of vertical silver rods.

Sources
  OpenStreetMap (fetched 2026-12): way 52751202 "25 Martin Place" (the tower: building:part, 67 levels, height 228, traced
    from Nearmap) gives the plan: its chamfers lie at 6 degrees east of the street grid's north (which is the grid's own
    turn: Castlereagh Street runs at 354 degrees), its centre TOWER_C, the chamfers 11.8 to 12.4 m and the broad faces 25.3 to
    26.2 m long. Way 548822770 "25 Martin Place" (building, 2 levels, fixme: shape needs improvement) is the whole site, SITE;
    its building:parts are 548822773 (the podium, 3 levels), 1432609343 (the new west building, WEST), 548822767 (the
    Commercial Travellers Business Club, a circle 20.2 m across: MUSH) and the tower. The east building, EAST, is the
    east arm of 548822773.
  NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery, 2020, read at 10 and 14.5 px/m): the tower's roof, 47.9 m across the
    chamfers inside its parapet and 25.9 m and 11.4 m along a broad face and a chamfer, which with OSM's outline gives the
    plan used (48.4 m across the chamfers); the parapet about 2.4 m wide, the roof deck inside it, the plant room and eight
    cooling-tower fans; the column bases showing up to 3 to 5 m outside the roof's outline; the round forms on King Street
    (centres and radii in KING_DRUMS); the mushroom's planted roof and the small drum on it; the oculus (POOL). The podium
    was under construction when it was flown.
  NSW 5 m elevation model (bare earth, m AHD): GROUND_MARTIN, GROUND_KING (Castlereagh Street agrees with their ends: 21.2
    at Martin Place, 22.6 halfway, 23.3 at King Street).
  CTBUH Skyscraper Center: 228 m to the architectural top (244 m to the tip, its masts of the 1980s-2000s, gone by 2020's
    orthophoto), 60 floors above ground. Wikipedia "25 Martin Place": 228 m, 67 storeys, octagonal plan, eight corner columns
    tapering slightly toward the top, exposed aggregate precast; renamed and the MLC name removed in June 2021.
  City of Sydney heritage inventory, "MLC Centre complex" (SHI 2423910, 2020): a 67-storey tower on about 20% of the site, a
    square with chamfered corners; the columns thicken and turn outwards at the lower levels and finish flush at the top;
    I-beam spandrels, full depth at the columns and thinner at mid-span, with the glazing set back in their shade; white
    quartz finish; the tower's vestibule is level 8 of the complex, two levels above Martin Place, its forecourt the upper
    plaza reached by stairs on the tower's axis; the lower plaza (level 7), the oculus; the CTA 'mushroom' at the north-east
    corner, two levels on a single curved tapered column; on King Street the Theatre Royal's cylindrical vestibule and the
    Nervi 'half-mushroom' carrying a plaza court; new plaza buildings of levels 7 to 10 and a cylindrical extension at the
    King and Castlereagh corner, under construction in 2020. State Library of NSW, "MLC Centre, Sydney": the same.
  Australian Institute of Architects, 2024 awards: "25 Martin Place Retail Redevelopment", Woods Bagot with Harry Seidler &
    Associates (forms along Castlereagh Street, Martin Place and King Street).
  Photographs on Wikimedia Commons, matched by eye: "MLCTower 2025" (a broad face from its foot, 2025: the count of floors
    and plant floors), "25MartinPlace podium" and "25MartinPlace podium west" (the new podium buildings and pools, 2023-24),
    "MLC Centre Podium 2017", "MLC Centre on Martin Place", "Mlc center syd", "MLC Centre skyscraper", "(1)MLC Centre 002"
    (the mushroom and the tower from Martin Place), "MLC Centre Sydney" (a chamfer square on), "MLC Centre in Sydney" (from
    Sydney Tower: the faces, the plant floors, the roof), "MLC Tower - panoramio" (from King Street).
  So the podium is modelled as in the photographs of 2023-25; the tower is unchanged since 1977 but for its sign and masts.

What is measured and what is read off photographs
  Published: the height (228 m, taken from King Street at the tower, 22.0 m AHD, to the parapet: 250.0 m AHD), the plan
    (above), the eight columns. Floors: the 2025 photograph counts 60 storeys from the vestibule to the roof, with the plant
    floors 17 and 45 storeys up, each two storeys tall; with a 9 m vestibule, 60 floors of 3.5 m and a 4 m parapet that
    makes the 228 m. The 67 storeys of the listing count the podium's levels under the vestibule.
  Read off photographs (scaled by the floor height and the faces' published widths): the spandrel's depth (2.2 m of the
    3.5 m floor), its dish (about 85% of the span, half its depth), the columns' widths (about 1.9 m along each face at
    the top, 3.5 m at the base) and their projection (flush at the top, 3.2 m out at the base, most of it in the lowest
    third), the plant floors' openings; the plaza levels (lower plaza 23.0 m AHD, about 4 m above Martin Place; the upper
    plaza and vestibule 27.0 m, two levels up); the mushroom (stem 5 m across, the drum's underside 10.6 m above the corner,
    three bands of precast and two of windows, 9.4 m), the podium buildings' storeys and ribbons, the King Street drums'
    heights.
Simplified: the glazing (one sheet behind each face; no mullions), the columns' faceting (six-sided in plan, their
    section blended smoothly from base to top), the vestibule (a glass octagon), the podium's lower levels and shopfronts
    (solid, with glass where the streets see it), the ribbons (a silver band with rods proud of it, at 0.9 m: the real rods
    are closer), the stepped ramp and stairs (steps 0.5 m high), the Theatre Royal (its drum only: the auditorium is below
    ground), the roof plant (two blocks and the fans). The plaza's trees, umbrellas and artworks are left out. Uncertain:
    the plaza levels, the King Street drums' heights and the new corner cylinder's, and the pools' outlines, which the
    photographs show only in part.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, ellipse, PAINT, LIT, DARK, GLASS
from cities.sydney_landmarks import UP

# ---- the frame: metres east (x) and north (y) of ORIGIN, z metres AHD; shifted into the city's frame at the end
ORIGIN = (151.2093, -33.8683)
# ground, m AHD (NSW 5 m elevation model at the kerbs): Martin Place (y = 58) and King Street (y = -71), by x
GROUND_MARTIN = [(-50, 16.6), (-45, 16.8), (-25, 17.7), (0, 19.1), (10, 19.7), (20, 20.2), (30, 20.8), (40, 21.2)]
GROUND_KING = [(-50, 18.5), (-40, 19.0), (-30, 19.5), (-20, 20.1), (-10, 20.7), (0, 21.3), (10, 22.0), (25, 22.9), (40, 23.3)]
ZB = 17.0                       # everything goes down to here, 1.5 m below the lowest ground the site touches (King St, west end)
PL, PU = 23.0, 27.0             # the lower plaza (level 7) and the upper plaza and tower vestibule (level 8): photographs
# ---- the tower (OSM way 52751202 and the orthophoto; see the header)
TOWER_C = (-1.5, -42.45)        # the midpoint between opposite chamfers' midpoints, OSM
ROT = 6.0                       # bearing of the north chamfer's normal, degrees east of north
DC = 24.2                       # centre to a chamfer (48.4 m across)
LC = 11.8                       # a chamfer's length; so a broad face is 21.28 m from the centre and 25.9 m long
TOP = 250.0                     # the parapet's top: 228 m above King Street at the tower (22.0 m AHD)
Z1, F = 36.0, 3.5               # the first floor over the 9 m vestibule; floor to floor
FLOORS = 60                     # storeys above the vestibule, the plant floors among them (the 2025 photograph)
PLANT = (17, 45)                # the plant floors: the lowest storey of each double-height band
SPANDREL = 2.2                  # an I-beam spandrel's depth, of the 3.5 m floor; dark glass the 1.3 m above it
SP_D, GL_D = 1.0, 1.1           # the spandrel's depth into the face, the glass sheet's setback
COL = dict(w=(2.4, 4.2), p=(0.12, 3.6))     # column: width along each face, projection out of it; (top, base)
# ---- the site (OSM way 548822770, simplified to 0.3 m), metres from ORIGIN
SITE = [(36.1, 22.5), (30.9, -28.5), (29.7, -32.4), (29.8, -34.2), (31.2, -37.8), (30.4, -45.0), (23.5, -44.2), (22.8, -51.4),
        (2.3, -68.3), (-11.2, -66.7), (-14.0, -63.3), (-16.7, -65.5), (-20.9, -66.4), (-24.7, -65.4), (-27.6, -63.1), (-29.5, -59.8),
        (-29.8, -57.0), (-29.0, -54.2), (-32.4, -52.6), (-35.5, -55.5), (-39.7, -57.0), (-43.8, -56.6), (-45.9, -55.5), (-48.9, -51.5),
        (-49.6, -46.6), (-49.1, -44.4), (-46.5, -40.7), (-45.0, -39.5), (-42.6, -38.5), (-42.0, -34.5), (-47.5, -33.5), (-44.6, -16.3),
        (-43.8, -16.4), (-40.8, 3.4), (-18.1, 1.4), (-14.1, 33.6), (-17.6, 34.0), (-17.1, 38.8), (-9.4, 37.9), (-8.9, 43.5), (0.9, 42.3),
        (2.5, 56.0), (31.1, 52.9), (35.2, 50.9), (37.5, 47.9), (38.4, 45.5), (38.6, 41.4), (37.2, 37.7), (35.5, 35.6), (31.6, 33.3),
        (33.2, 30.3), (34.3, 29.5), (36.8, 29.0)]
# the new west building (OSM way 1432609343) and the east one (the east arm of way 548822773, ended at y = -14 where the
# orthophoto shows the new work stop, short of the tower)
WEST = [(-25.7, -24.2), (-26.5, -26.6), (-30.6, -29.2), (-32.2, -32.1), (-32.0, -35.5), (-30.2, -39.0), (-29.9, -40.7), (-30.5, -42.4),
        (-31.7, -43.1), (-33.5, -43.2), (-37.2, -42.0), (-39.7, -39.0), (-40.0, -37.5), (-39.1, -32.5), (-42.3, -25.9), (-42.7, -22.3),
        (-42.1, -18.6), (-39.7, -12.3), (-40.0, -4.9), (-39.4, -3.5), (-38.3, -2.6), (-35.5, -2.1), (-28.6, -2.9), (-25.5, -2.2),
        (-22.1, -2.3), (-18.6, -3.7), (-16.0, -6.3), (-14.4, -11.7), (-14.7, -13.6), (-15.9, -16.7), (-17.0, -17.5), (-21.2, -17.3),
        (-24.1, -18.5), (-25.7, -21.0)]
EAST = [(15.6, -14.0), (17.3, 18.8), (16.0, 23.0), (16.3, 26.2), (18.7, 30.1), (21.6, 31.7), (26.3, 31.6), (29.8, 29.9), (32.0, 27.0),
        (32.7, 22.9), (36.1, 22.5), (32.4, -14.0)]
# podium buildings' levels above PL (photographs "25MartinPlace podium" and "podium west"): the plaza storey's glass, the
# cream band over it, the terrace storey, the ribbon of rods round the upper storeys, the top storey set back, the roof
POD = dict(glass=4.6, band=(4.6, 5.8), terrace=(5.8, 9.0), ribbon=(7.6, 12.2), top=(12.2, 15.2), roof=15.4)
# the Commercial Travellers' Club (OSM way 548822767: a circle 20.2 m across), from its foot on the Martin Place and
# Castlereagh Street corner: (radius, height above the foot) up the stem to the rim, then the drum's bands and windows
MUSH = dict(c=(28.5, 43.05), z=21.0, r=10.1, stem=[(2.5, -1.0), (2.5, 3.2), (2.7, 4.8), (3.4, 6.6), (4.8, 8.4), (6.8, 9.7), (8.8, 10.4), (10.1, 10.6)],
            bands=[(10.6, 13.0), (14.1, 16.5), (17.6, 20.0)], top=20.0, drum=(3.2, 2.8))
# round forms on King Street (orthophoto and OSM's lobes of way 548822770): (x, y, radius, kind, foot, top)
KING_DRUMS = [(-41.0, -48.0, 7.8, 'theatre', 19.0, 30.6),       # the Theatre Royal's drum, a roof court on top
              (-21.9, -60.3, 6.3, 'half', 20.1, 27.0),          # the Nervi half-mushroom, carrying a plaza court
              (17.0, -63.0, 7.0, 'corner', 22.4, 29.6)]         # the new entrance at the King and Castlereagh corner
POOL = (5.5, 25.5, 7.5)         # the round pool over the old oculus (orthophoto; "25MartinPlace podium")
POOL2 = (-8.0, -9.0, 4.2)       # the second pool, by the west building ("25MartinPlace podium west"): placed by eye

QUARTZ = '#dcd7cc'              # the precast quartz spandrels and parapet in sun and shade ("MLCTower 2025": #d4d0c6 to #e6e2da)
COLUMN = '#e3dfd5'              # the columns, a little lighter: their broad faces catch more light
DISH = '#b9b4a8'                # the spandrels' dished webs, in their own shade
TGLASS = '#2b2f33'              # the tower's glass, dark in the spandrels' shade
PLANTROOM = '#35342f'           # the plant floors' openings
DECK = '#8d887c'                # the roof deck (orthophoto)
ROOFPLANT = '#d8d8d3'           # the plant room and cooling towers, white (orthophoto)
FAN = '#5e6366'                 # the cooling towers' fans
CONCRETE = '#cbc4b6'            # the 1970s precast of the mushroom and the drums, greyer than the tower's
RODS = '#c3c6c6'                # the podium's ribbons of silver rods
PGLASS = '#39413f'              # the podium's glass
PAVING = '#a3a19a'              # the plaza's granite
GREEN = '#58703f'               # planting on the roofs and terraces
WATER = '#7eaeb7'               # the pools
STEEL = '#b6b8b5'               # the pools' rims
BEACON = '#ff3b2b'              # aviation lights on the roof plant


def ground(x, y):
    """Ground (m AHD) at a point, between the Martin Place and King Street kerbs."""
    t = np.clip((y + 71) / 129, 0, 1)
    return np.interp(x, *zip(*GROUND_KING)) * (1 - t) + np.interp(x, *zip(*GROUND_MARTIN)) * t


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


def revolve(m, cx, cy, prof, n=16, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the axis at the bottom, out and
    up and back to the axis at the top (as in cities/sydney_qvb.py). Wound outward."""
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


def ring(m, cx, cy, r0, r1, z0, z1, n=32):
    """A round wall between radii r0 and r1 (a tube), from z0 to z1."""
    slab(m, Point(cx, cy).buffer(r1, n // 4).difference(Point(cx, cy).buffer(r0, n // 4)), z0, z1)


# ------------------------------------------------------------------ the tower
def octagon(d=0.0):
    """The tower's plan offset d metres outward (inward if negative): a list of (x, y), and each face as (normal, start,
    end), anticlockwise. The chamfers' normals are at ROT + 0, 90, 180, 270 degrees; the broad faces' between them."""
    cx, cy = TOWER_C; DB = (LC / 2 + DC) * math.sqrt(.5)
    lines = []
    for k in range(8):
        b = math.radians(ROT + 45 * k); n = np.array([math.sin(b), math.cos(b)]); lines.append((n, (DC if k % 2 == 0 else DB) + d))
    pts = []
    for k in range(8):
        (n1, d1), (n2, d2) = lines[k], lines[(k + 1) % 8]
        pts.append(np.linalg.solve(np.array([n1, n2]), np.array([d1, d2])) + (cx, cy))
    # pts[k] is the corner between face k and face k + 1 (clockwise); anticlockwise order for shapely
    faces = [(lines[k][0], pts[k - 1], pts[k]) for k in range(8)]
    return [tuple(p) for p in pts[::-1]], faces


def col_t(z): return np.clip((z - PU) / (TOP - PU), 0, 1)


def col_w(z): t = col_t(z); return COL['w'][0] + (COL['w'][1] - COL['w'][0]) * (1 - t) ** 2


def col_p(z): t = col_t(z); return COL['p'][0] + (COL['p'][1] - COL['p'][0]) * (1 - t) ** 2.2


def columns(m):
    """The eight corner columns, each six-sided in plan: its sides run back from the faces at the width col_w, its outer
    faces stand col_p proud of the faces they continue and meet on the corner's bisector. Lofted through sections from the
    footings to the top, so the shape changes as they rise."""
    _, faces = octagon()
    zs = [ZB, PU] + list(np.linspace(PU, TOP, 15)[1:])
    for k in range(8):
        (n1, a1, v), (n2, v2, b2) = faces[k], faces[(k + 1) % 8]      # face k ends at corner v, where face k + 1 starts
        e1, e2 = (a1 - v) / np.linalg.norm(a1 - v), (b2 - v) / np.linalg.norm(b2 - v)
        bis = (n1 + n2) / np.linalg.norm(n1 + n2); half = math.cos(math.radians(22.5))
        secs = []
        for z in zs:
            w, p = col_w(z), col_p(z)
            q = [v + e1 * w, v + e1 * w + n1 * p, v + bis * p / half, v + e2 * w + n2 * p, v + e2 * w, v - bis * 2.5]
            secs.append(np.column_stack([np.array(q), np.full(6, z)]))
        # q runs clockwise seen from above (e1 side, out, round to the e2 side, back in): reverse for an outward loft
        secs = [s[::-1] for s in secs]
        for lo, hi in zip(secs, secs[1:]): m.loft(lo, hi)
        m.cap(secs[-1]); m.add(secs[0], [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 5, 4]])


def opening(c, half, w0, spring, crown, k=12):
    """A plant floor's opening: straight sides and sill across the bay, its head a flat segmental arch rising from the
    sides to the crown at the middle (the plant floors in "MLC Centre skyscraper" and "Mlc center syd")."""
    return Polygon([(c - half, w0), (c + half, w0)] + [(c + half * t, spring + (crown - spring) * (1 - t * t)) for t in np.linspace(1, -1, k + 1)])


def facades(C):
    """Each face between its columns: a white body set back, a band of glass laid on it for each floor, and in front a
    spandrel a floor with its dish; the plant floors' double-height panels with their openings; the parapet. The body is
    white because from afar the face averages to its spandrels' colour: the coarse levels (tools/bake/lod.py) drop the
    spandrels, the glass and the plant panels' strips, all under 4 m in their second side, and keep the body, the plant
    floors' dark backs and the columns, so the far tower is white, banded twice, between its columns."""
    _, faces = octagon()
    for n, a, b in faces:
        L = float(np.linalg.norm(b - a)); W = frame(a[0], a[1], n)        # u runs from a to b (U is N turned left)
        if np.dot(W.U[:2], b - a) < 0: W = frame(b[0], b[1], n)
        W.box(C['quartz'], 0.5, L - .5, Z1 - .2, TOP - 3.9, -GL_D - .4, -GL_D - .2)          # the body
        k = 0
        while k < FLOORS:
            z = Z1 + k * F; w = col_w(z + F / 2); u0, u1 = w - .3, L - w + .3; span = L - 2 * w
            if k in PLANT:                                           # a plant floor: two storeys, one opening
                hole = opening(L / 2, span / 2 - .25, z + F * .35, z + F * 1.15, z + F * 1.75)
                for q in (rect(u0, z, u1, z + F * .35), rect(u0, z + F * 1.15, u1, z + 2 * F).difference(hole),
                          rect(u0, z + F * .35, w + .25, z + F * 1.15), rect(L - w - .25, z + F * .35, u1, z + F * 1.15)):
                    W.relief(C['quartz'], q, 0, -SP_D)                # sill, head and posts: each under 4 m deep
                W.box(C['plant'], L / 2 - span / 2, L / 2 + span / 2, z + F * .3, z + F * 1.8, -SP_D - .06, -SP_D - .02)
                k += 2; continue
            deep = 1.0 if k == 0 else 0.0                            # the lowest spandrel is the deeper transfer beam
            W.box(C['quartz'], u0, u1, z - deep, z + SPANDREL, -SP_D, 0)
            W.relief(C['dish'], ellipse(L / 2, z + SPANDREL * .5, span * .43, SPANDREL * .22, 10), .03, -.1)
            top = Z1 + (k + 1) * F - (1.0 if k + 1 == 0 else 0.0)
            W.box(C['glass'], 0.5, L - .5, z + SPANDREL - .1, top + .1, -GL_D - .15, -GL_D)               # the floor's glass
            k += 1
        W.box(C['quartz'], col_w(TOP) - .3, L - col_w(TOP) + .3, TOP - 4.0, TOP, -SP_D, 0)          # the parapet band


def vestibule(C):
    """The open base: the vestibule's glass octagon set back 3 m behind the faces from the upper plaza to the first floor,
    its soffit; below the plaza, the podium's shopfronts under the tower, and the floor slab between the columns."""
    pts, _ = octagon(-3.0); slab(C['pglass'], Polygon(pts), ZB, Z1 - .6)
    pts, _ = octagon(-.8); slab(C['quartz'], Polygon(pts), Z1 - .7, Z1)
    pts, _ = octagon(0.0); slab(C['paving'], Polygon(pts).difference(Polygon(octagon(-3.05)[0])), PU - .6, PU)


def roof(C):
    """The roof inside the parapet (orthophoto): the deck, the plant room along the north-east/south-west axis, the cooling
    towers and their eight fans, a lift motor room, two aviation lights."""
    pts, _ = octagon(-.9); slab(C['deck'], Polygon(pts), TOP - 5.0, TOP - 2.4)
    slab(C['quartz'], Polygon(octagon(0.0)[0]).difference(Polygon(octagon(-2.4)[0])), TOP - .6, TOP + .05)     # the parapet's coping, 2.4 m wide
    cx, cy = TOWER_C; a = math.radians(ROT + 45)                     # along the broad faces' normal (north-east)
    def rbox(m, x, y, L, W, z0, z1, t=a):
        e, f = np.array([math.sin(t), math.cos(t)]), np.array([math.cos(t), -math.sin(t)])
        q = [np.array([x, y]) + e * i * L / 2 + f * j * W / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        slab(m, Polygon(q), z0, z1)
    rbox(C['rplant'], cx + 1.0, cy - 3.0, 12.0, 26.0, TOP - 2.6, TOP + 2.4)      # cooling towers (orthophoto: 12 x 26 m)
    rbox(C['rplant'], cx - 7.5, cy + 5.0, 10.0, 9.0, TOP - 2.6, TOP + 4.2)       # the lift motor room
    e, f = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    for i in (-1, 1):
        for j in (-1.5, -.5, .5, 1.5):
            x, y = np.array([cx + 1.0, cy - 3.0]) + e * i * 3.0 + f * j * 6.1
            revolve(C['fan'], x, y, [(2.6, TOP + 2.3), (2.6, TOP + 3.2)], 12)
    for i in (-1, 1):
        x, y = np.array([cx - 7.5, cy + 5.0]) + f * i * 3.5
        revolve(C['beacon'], x, y, [(.35, TOP + 4.1), (.35, TOP + 4.7), (0, TOP + 5.0)], 6)


# ------------------------------------------------------------------ the podium and plaza
def plazas(C):
    """The podium under the plazas, solid, its sides cream, the paving on top: the lower plaza at PL, the tower's forecourt
    (the upper plaza, 6 m round the tower) at PU, the stepped ramp up from Martin Place and the stairs on the tower's axis."""
    site = Polygon(SITE).buffer(0); tower = Polygon(octagon()[0])
    blds = union_all([Polygon(WEST), Polygon(EAST), Point(*MUSH['c']).buffer(MUSH['r'], 12)] + [Point(x, y).buffer(r, 8) for x, y, r, *_ in KING_DRUMS])
    upper = Polygon(octagon(6.0)[0]).intersection(site).difference(tower)
    # the stepped ramp: from Martin Place's kerb line (y = 56) up to the lower plaza, between the site's corner and the club
    ramp = rect(2.0, 36.0, 19.0, 57.0).intersection(site).difference(blds)
    steps = 8; tread = (56.0 - 38.0) / steps
    for i in range(steps):
        y1 = 56.0 - i * tread; z = float(ground(10, 56)) + (PL - float(ground(10, 56))) * (i + 1) / steps
        q = ramp.intersection(rect(-20, y1 - tread, 40, y1 + (1.5 if i == 0 else 0)))
        slab(C['concrete'], q, ZB, z - .15); slab(C['paving'], q, z - .15, z)
    # the stairs from the lower plaza to the forecourt, on the tower's axis (its north chamfer), 12 m wide
    cx, cy = TOWER_C; b = math.radians(ROT); n = np.array([math.sin(b), math.cos(b)]); t = np.array([n[1], -n[0]])
    e0 = np.array([cx, cy]) + n * (DC + 6.0); k = 8; run = .55
    stairs = []
    for i in range(k):
        a0 = e0 + n * (k - i) * run; q = Polygon([a0 - t * 6, a0 + t * 6, a0 + t * 6 - n * run * (k - i + .02), a0 - t * 6 - n * run * (k - i + .02)])
        stairs.append(q); z = PL + (PU - PL) * (i + 1) / (k + 1)
        q = q.intersection(site).difference(upper).difference(blds)
        slab(C['concrete'], q, ZB, z - .15); slab(C['paving'], q, z - .15, z)
    lower = site.difference(upper).difference(tower).difference(ramp).difference(union_all(stairs)).difference(blds)
    for part, z in ((lower, PL), (upper, PU)):
        slab(C['concrete'], part, ZB, z - .15); slab(C['paving'], part, z - .15, z)
    # a low parapet along the forecourt's edge to the lower plaza, broken by the stairs
    edge = upper.exterior.difference(site.exterior.buffer(.3)).difference(union_all(stairs).buffer(.4))
    slab(C['quartz'], edge.buffer(.2, cap_style=2).intersection(upper.buffer(.05)), PU, PU + 1.0)
    # the pools: stainless rims, water a little below
    for x, y, r in (POOL[:3], POOL2):
        ring(C['steel'], x, y, r - .3, r, PL, PL + .7, 40); slab(C['water'], Point(x, y).buffer(r - .29, 10), PL, PL + .55)


def podium_building(C, outline):
    """A new podium building of 2019-23 on the lower plaza: the plaza storey glazed behind the cream band over it, the
    terrace storey glazed and set back behind the band's balustrade, the ribbon of silver rods wrapping the upper storeys
    and swelling out past the outline, the top storey set back again, a planted roof edge. Its walls carried down to the
    street where it meets one."""
    P = Polygon(outline).buffer(0); z = lambda h: PL + h
    slab(C['pglass'], P.buffer(-1.2, join_style=2), ZB, z(POD['glass']))                       # plaza storey, recessed under the band
    slab(C['quartz'], P.buffer(-1.0, join_style=2), ZB, PL - .3)                               # the base below the plaza, to the street
    slab(C['quartz'], P.difference(P.buffer(-1.2)), z(POD['band'][0]), z(POD['band'][1]))      # the cream band
    slab(C['quartz'], P.buffer(-1.4, join_style=2), z(POD['band'][0]), z(POD['band'][1]) + .02)   # the floor behind it
    slab(C['pglass'], P.buffer(-2.2, join_style=2), z(POD['terrace'][0]), z(POD['ribbon'][1]))
    rib = P.buffer(.6)
    slab(C['rods'], rib.difference(rib.buffer(-.35)), z(POD['ribbon'][0]), z(POD['ribbon'][1]))  # the ribbon's backing band
    line = rib.exterior; Lr = line.length
    for s in np.arange(0, Lr, .9):                                                             # the rods, proud of it
        p = np.array(line.interpolate(s).coords[0]); q = np.array(line.interpolate(s + .05).coords[0]); tng = (q - p) / max(np.linalg.norm(q - p), 1e-6)
        out = np.array([tng[1], -tng[0]]) * .12; p = p + out
        C['rods'].beam(np.array([p[0], p[1], z(POD['ribbon'][0]) - .3]), np.array([p[0], p[1], z(POD['ribbon'][1]) + .2]), np.array([tng[0], tng[1], 0.]), .1, .14)
    top = P.buffer(-3.0, join_style=2)
    slab(C['quartz'], P.buffer(.4, join_style=2), z(POD['ribbon'][1]), z(POD['top'][0]) + .3)   # the floor the top storey stands on
    slab(C['pglass'], top, z(POD['top'][0]), z(POD['top'][1]))
    slab(C['deck'], top.buffer(.3, join_style=2), z(POD['top'][1]), z(POD['roof']))
    slab(C['green'], P.buffer(.3, join_style=2).difference(top.buffer(.5)), z(POD['top'][0]) + .3, z(POD['top'][0]) + .9)   # planters on the terrace


def mushroom(C):
    """The Commercial Travellers' Club ("MLC Centre on Martin Place", "(1)MLC Centre 002"): a fluted stem flaring into the
    underside of a drum of three precast bands and two of windows, sixteen ribs fanning up the flare; on the roof a garden
    and a small round lift and stair house."""
    (cx, cy), z0, R = MUSH['c'], MUSH['z'], MUSH['r']
    revolve(C['concrete'], cx, cy, [(r, z0 + h) for r, h in MUSH['stem']] + [(0, z0 + 10.6)], 24)
    slab(C['paving'], Point(cx, cy).buffer(R, 12).intersection(Polygon(SITE).buffer(0)), ZB, z0)          # the court it stands in, at the corner's level
    for k in range(16):                                                                         # the ribs up the stem and flare
        t = 2 * math.pi * (k + .5) / 16; c, s = math.cos(t), math.sin(t)
        P = [np.array([cx + c * (r + .18), cy + s * (r + .18), z0 + h]) for r, h in MUSH['stem'][1:-1]] + [np.array([cx + c * (R - .7), cy + s * (R - .7), z0 + 10.55])]
        for p0, p1 in zip(P, P[1:]): C['concrete'].beam(p0, p1, np.array([-s, c, 0.]), .32, .36)
    for h0, h1 in MUSH['bands']: ring(C['concrete'], cx, cy, R - 1.0, R, z0 + h0, z0 + h1, 32)
    for (a0, a1), (b0, b1) in zip(MUSH['bands'], MUSH['bands'][1:]):                          # the windows between, set back
        slab(C['pglass'], Point(cx, cy).buffer(R - .45, 12), z0 + a1 - .02, z0 + b0 + .02)
    slab(C['concrete'], Point(cx, cy).buffer(R - .95, 12), z0 + 10.6, z0 + MUSH['top'] - .5)
    slab(C['green'], Point(cx, cy).buffer(R - 1.0, 12).difference(Point(cx, cy).buffer(MUSH['drum'][0] + .5, 6)), z0 + MUSH['top'] - .5, z0 + MUSH['top'] - .1)
    r, h = MUSH['drum']; revolve(C['concrete'], cx, cy, [(r, z0 + MUSH['top'] - .5), (r, z0 + MUSH['top'] + h)], 24)


def king_drums(C):
    """The round forms on King Street: the Theatre Royal's drum, banded, with a strip of windows and a court on its roof;
    the half-mushroom, a stem flaring to a rim that carries a plaza court; the new corner entrance, glass under a cream band."""
    for x, y, r, kind, foot, top in KING_DRUMS:
        if kind == 'theatre':
            ring(C['concrete'], x, y, r - 1.0, r, ZB, top, 40); slab(C['concrete'], Point(x, y).buffer(r - .95, 10), ZB, top - 1.2)
            slab(C['pglass'], Point(x, y).buffer(r + .02, 10).difference(Point(x, y).buffer(r - .6, 10)), top - 4.2, top - 3.2)
            slab(C['paving'], Point(x, y).buffer(r - .95, 10), top - 1.25, top - 1.05)
        elif kind == 'half':
            revolve(C['concrete'], x, y, [(1.8, ZB), (1.8, foot + 2.0), (2.4, foot + 3.6), (3.8, foot + 4.8), (5.4, top - 2.1), (r, top - 1.9), (r, top + 1.1), (0, top + 1.1)], 28)
            slab(C['paving'], Point(x, y).buffer(r - .4, 10), top + 1.1, top + 1.2)
        else:
            slab(C['pglass'], Point(x, y).buffer(r - .8, 10), ZB, top - 2.0)
            ring(C['quartz'], x, y, r - 1.0, r, top - 2.2, top, 40); slab(C['quartz'], Point(x, y).buffer(r - .95, 10), top - 2.2, top - .6)
            slab(C['green'], Point(x, y).buffer(r - 1.0, 10), top - .6, top - .2)


def mlc_centre():
    p = Paint()
    C = dict(quartz=p(QUARTZ), column=p(COLUMN), dish=p(DISH), glass=p(TGLASS, GLASS), plant=p(PLANTROOM, DARK), deck=p(DECK),
             rplant=p(ROOFPLANT), fan=p(FAN), concrete=p(CONCRETE), rods=p(RODS), pglass=p(PGLASS, GLASS), paving=p(PAVING),
             green=p(GREEN), water=p(WATER), steel=p(STEEL), beacon=p(BEACON, LIT))
    columns(C['column']); facades(C); vestibule(C); roof(C)
    plazas(C); podium_building(C, WEST); podium_building(C, EAST); mushroom(C); king_drums(C)
    ox, oy = (float(v) for v in fwd(*ORIGIN))
    return [(n, k, V + np.array([ox, oy, 0.]), Fc, *rest) for n, k, V, Fc, *rest in p.models('25 Martin Place')]
