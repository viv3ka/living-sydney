"""The Sydney Conservatorium of Music: Francis Greenway's castellated stables for Government House (1817-21, Old Colonial
Gothick), its courtyard filled in 1913-15 with Verbrugghen Hall, and what stands above ground of the 1997-2001 extension.

Painted pieces, one for each colour and light (cities/painted.py), in the building's own frame: x along its long axis toward
the east-south-east (bearing CON_AXIS), y toward the north-north-east, z metres above CON_GROUND, origin at the middle of the
rectangle its outer walls make. The stables are a rectangle of two-storey rendered ranges round the hall, parapeted all round
with battlements and broken by sixteen octagonal towers: one on each corner, a pair flanking a carriage arch toward each end of
the two long sides, and a bigger pair on each short side flanking a projecting centre bay (the Conservatorium Road front, to
the west-north-west, carries CONSERVATORIUM OF MUSIC 1915 over its traceried window). None is square, and there is no single
gatehouse tower: photographs from every side and the orthophoto agree on that. The hall's hipped slate roof, with a small
ventilation gable at each end and three copper ventilators on its ridge, rises well above the battlements; its walls above
the ranges are rendered a dark olive grey, with small louvres and lamps on brackets, as every photograph shows them. The
ranges' roofs are grey standing-seam metal falling from the hall to the parapets, with skylights, and a glazed strip runs
along the foot of the hall's south wall (orthophoto). Around the stables the 2001 work is mostly underground: above it stand
the entry wing to the south-south-west, the round lightwell in the forecourt, the curved glazed rooflight along the east
front, and four light scoops in the east lawn.

Measured or published:
  plan          OpenStreetMap way 16750738 (the "Greenway Building", 2 levels): outer walls 51.8 m by 39.3 m on a long axis of
                114.8 degrees, fitted to its wall runs to 0.2 m; Kitchen's description of 1821 gives 174 ft by 130 ft (53.0 m by
                39.6 m), the same within the towers' projection. The towers' positions and sizes are the way's own (octagons
                4.0 to 4.1 m across on corners and long sides, 4.8 m on the short sides, the centre bays projecting about 2 m),
                checked against the NSW orthophoto (maps.six.nsw.gov.au NSW_Imagery, 0.12 m a pixel), which also gives the
                second pair on the north-north-east side that the way leaves out (mirrored from the south-south-west side, as
                the orthophoto shows them), the hall's eaves (36.2 m by 20.8 m), its ridge and the three ventilators on it.
  ground        NSW 5 m elevation model: 21.3 to 21.7 m all round the stables and in the old courtyard; the garden rises to
                26.5 m south-south-west of the 2001 wing, whose roof (24.3 to 25.7 m) it reads as smoothed ground. Walls go down to
                18.5 m.
  extension     OpenStreetMap way 1269039522 (the 2001 entry wing south-south-west of the stables, holding the library).
                The NSW State Heritage Inventory's listing (Conservatorium of Music) and Wikipedia: "two storey rendered brick
                ... castellated wall featuring octagonal towers, and central Auditorium structure with broken hipped slate clad
                roof", "ventilation gables at the east and west ends, and copper-clad lanterns"; entries through "wide pointed
                arch openings" on the north and south sides; the 2001 additions "basement level", with "a new entry structure
                to the south of the former stables". Daryl Jackson Robin Dyke's project page (djrd.com.au, with the Government
                Architect, 2001): "new terraced buildings surrounding the historical building" and "a dramatic three storey
                foyer linking old and new"; its photographs show the entry wing at dusk from the forecourt (a glass wall under
                a pale roof that runs out as a tilted canopy on raked dark struts, sandstone cladding inside), an aerial from
                the south-east (the east front as the west's twin, the light scoops, the wing's long pale roof) and the
                curving glazed rooflight from the corridor beneath it, with a tower seen through the glass.
  2001 ground   The orthophoto (re-read at 0.13 m a pixel for this pass) gives the outline of the curved rooflight (ARC; its
                3 m width and slope are estimates) and the four light scoops (SCOOPS: about 23 m by 5 m, true east-west); the
                elevation model puts the east lawn at 21.5 to 21.7 m, level with the forecourt, so nothing there is raised
                but the scoops' walls (about 0.7 to 1 m, from their shadows) and the rooflight's kerb.
Read off photographs, scaled by the towers' 9.8 m spacing on the west front, good to about half a metre in height and a
quarter of a metre in the size of openings: every height (the short sides' flanks 7.6 m, the long sides' middle ranges 7.2 m
and their stretches from the inner towers out 7.9 m, from photographs square on to the north side where the parapet steps up
at the inner towers, the towers' 10.1 m and the front pair's 10.3 m, the centre bay's 8.6 m, the hall's eaves 12.3 m and its
27 degree pitch), the ventilators' stages, the bays of windows (six on each long side's middle range; three in each flank of
the short sides, tall ground-floor windows 1.2 m by 2.6 m under labels with drops and 0.65 m by 1.0 m windows over them,
from sunlit views of the west front), the carriage arches, lancets (on two faces of most towers, at both floors) and the
west window. The hall's eaves are the least sure: distant views of the west front put them at 12.3 to 13.5 m, a wide-angle
view of the north side nearer 11 m; 12.3 m fits the former best and the orthophoto's hips with the measured pitch. The
ventilators are scaled by their stems, which the close photograph shows nearly as wide (1.9 m) for all three. Photographs:
Wikimedia Commons "Conservatorium of Music (31767970165)" (west front), "Sydney Conservatorium of Music, Conservatorium Road
(2011-03-09)" (north side), "(1)Conservatorium of Music Sydney", "1 Conservatorium a" and
"Syd con music" (west front), "Sydney Conservatorium of Music - University of Sydney (13907859958)" (a long side square on),
"Syd2007 RBG Conservatorium 1 and 2", "Conservatorium of Music - Sydney, NSW (7890012646)" (south-west, with the 2001 wing),
"(1)Conservatorium" (the ventilators close up), "Conservatorium of Music, Sydney - East0093" (a long side before 2001)
and the 1930s view "Sydney Conservatorium of Music (12076890453)". The east front is drawn as the west front's twin, without
the inscription; the architects' aerial confirms the same projecting bay with a pointed window between its pair of towers and
three bays in each flank, but no photograph shows it close. The west window has two lights with Y tracery and glazing bars in
a sandstone surround under a hood mould with label stops; dressings round the big pointed windows are sandstone-coloured,
everything else is painted. The 2001 wing's roof is put 4.8 m over the forecourt (26.2 m), between the elevation model's smoothed
24.3 to 25.7 m and the garden's 26.5 m, where photographs show a glass wall about 4.5 m high under it;
its glazing is simplified to glass walls with mullions under the overhang, the canopy and struts to a few planes and beams.
Colours are matched to photographs (the walls to sunlit ones, about #e3dbc2); the shared ones are cities/heritage.py's.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from geo import fwd
from cities.painted import Paint, Wall
from cities.plan import rail
from cities.sydney_landmarks import wind_outward, UP
from cities.heritage import PAINT, DARK, GLASS, STONE, STONE_LIGHT, LEAD, WINDOW, DOOR, TIMBER

CON_CENTRE = (151.2143547, -33.8634783)   # middle of the outer walls' rectangle (lon, lat), fitted to OpenStreetMap way 16750738
CON_AXIS = 114.8                          # bearing of the long sides
CON_GROUND = 21.4                         # the forecourt and the old courtyard, NSW 5 m elevation model
BASE = -2.9                               # every wall starts here: 2.5 m below the lowest ground near the stables
HX, HY = 25.9, 19.65                      # half the outer walls' length and width
# towers: (x, y, apothem, top); corners on the walls' corners, long sides' pairs centred on the wall line, the short sides'
# bigger pairs on the front of their centre bays (way 16750738; the east pair stands 0.4 m less proud than the west)
T_TOP, T_FRONT_TOP = 10.1, 10.3
LONG_TOWERS = (10.75, 19.45)              # |x| of the pairs on the long sides
FRONT_TOWER_Y = 4.9                       # |y| of the short sides' pairs
BAYS = {'W': (-1, 2.1, 1.95), 'E': (1, 1.8, 1.55)}   # side: (sign of x, how far the centre bay stands out, the towers' centres out)
RANGE_TOP, CRENEL, STRING = 7.6, 7.15, (6.55, 6.8)   # battlements of the short sides' flanks, the bottom of their crenels, the string course
# the long sides' parapets step: their middle ranges stand lower than the stretches from the inner towers out to the corners
# (photographs square on to the north side: 0.70 and 0.78 of the towers' height)
MID_TOP, MID_CRENEL, MID_STRING = 7.2, 6.75, (6.15, 6.4)
END_TOP, END_CRENEL, END_STRING = 7.9, 7.45, (6.85, 7.1)
BAY_TOP, BAY_CRENEL = 8.6, 8.15
FLANK_BAYS = (9.4, 12.5, 15.6)            # |u| of the three bays in each flank of the short sides
# Verbrugghen Hall: walls, eaves outline (x0, x1, half width), eaves height, pitch, the gablets' faces on the ridge and their half
# width; the ventilators on the ridge (orthophoto)
HALL_WALLS = (-15.5, 19.5, 9.8)
HALL_EAVES, HALL_EAVE_Z, HALL_PITCH = (-16.1, 20.1, 10.4), 12.3, 27.0
GABLETS, GABLET_HALF = (-7.4, 11.9), 2.3
VENTS = (-4.3, 2.0, 8.3)
RANGE_ROOF = (6.5, 8.7)                   # the ranges' roofs, at the parapets and against the hall
SKYLIGHTS = [(-16.0, 16.1), (-13.3, 16.1), (13.5, 16.1), (16.4, 16.1), (-16.4, -16.3), (-13.7, -16.3), (13.4, -16.3), (16.3, -16.3),
             (-20.8, 4.6), (-21.0, 0.0), (-20.8, -4.6)]   # in the ranges' roofs (orthophoto)
# the 2001 entry wing (OpenStreetMap way 1269039522, without its 1 m wide tail along the garden path) and the round lightwell
# in the forecourt (orthophoto: 8.2 m across)
WING = [(151.2138017, -33.8636372), (151.2138403, -33.8636056), (151.2138563, -33.8635925), (151.2139465, -33.8635997),
        (151.2140672, -33.8636093), (151.2145416, -33.8637808), (151.2147325, -33.8638612), (151.2147491, -33.863868),
        (151.2147271, -33.8638861), (151.2147062, -33.8639032), (151.2146437, -33.8638831), (151.2146352, -33.8639051),
        (151.2139155, -33.8636994), (151.213922, -33.8636814)]
WING_ROOF = (4.8, -23.5, 0.02)            # roof height at y = -23.5 and its fall toward the garden, metres a metre (photographs; estimate)
WING_CANOPY = 4.5                         # how far the entry canopy reaches out over the forecourt (Daryl Jackson's photograph)
DRUM, DRUM_R = (151.2137533, -33.8634796), 4.1
# the east lawn (21.6 to 21.7 m, as the forecourt): the curved glazed rooflight between it and the stables' east front, which
# lights the curving corridor below (its outer edge, orthophoto), and the four light scoops of the rehearsal rooms under the
# lawn, each a concrete trough with glass in it (corners, orthophoto: west-south-west and east-north-east ends)
ARC = [(151.2147524, -33.8634052), (151.2147659, -33.8634580), (151.2147600, -33.8635150),
       (151.2147450, -33.8635860), (151.2147143, -33.8636507), (151.2146786, -33.8637079), (151.2146429, -33.8637507),
       (151.2146180, -33.8637760)]
SCOOPS = [((151.2147743, -33.8632607), (151.2150214, -33.8632550), 5.0), ((151.2147857, -33.8634371), (151.2150857, -33.8634343), 5.0),
          ((151.2147743, -33.8636121), (151.2150286, -33.8636150), 5.0), ((151.2147429, -33.8637807), (151.2150071, -33.8637921), 5.0)]

CREAM = '#e3dbc2'          # the stables' painted render: pale cream, matched to sunlit photographs of the west front
GRIME = '#bdb5a0'          # the foot of the walls, darker with splash and damp
HALL_WALL = '#5e6152'      # the hall's walls above the ranges, rendered dark olive grey
HALL_SLATE = '#848a91'     # its roof: grey slates in a diamond pattern, paler than the ranges' metal (photographs, orthophoto)
RANGE_METAL = '#6f7878'    # the ranges' roofs: grey standing-seam metal (photographs over the parapets; pale in the orthophoto)
VENT = '#8f5444'           # the ventilators' copper, still brown
PIPE = '#5a4033'           # downpipes and rainheads
GILT = '#b4914c'           # the gilded letters over the west window
STEEL = '#3e4448'          # the 2001 wing's raked struts and mullions
WING_METAL = '#bfc2be'     # its roof: pale zinc-grey metal (orthophoto)
CONCRETE = '#b3afa4'


def local(lon, lat):
    """(x, y) of a point in the building's frame."""
    t = math.radians(CON_AXIS); X = np.array([math.sin(t), math.cos(t)]); Y = np.array([-X[1], X[0]])
    g = np.array(fwd(lon, lat), 'f8') - np.array(fwd(*CON_CENTRE), 'f8'); return float(g @ X), float(g @ Y)


def octagon(cx, cy, ap):
    """An octagon about (cx, cy), its flats facing along the axes, `ap` from the middle to each."""
    r = ap / math.cos(math.pi / 8); return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.radians(22.5 + 45 * np.arange(8))]


def pointed(uc, w0, ws, h, rise, n=7):
    """An opening from w0 up, `h` either side of uc, springing at ws into a pointed arch `rise` high (a segmental one if lower
    than h)."""
    if rise >= h:
        c = (rise * rise - h * h) / (2 * h); r = h + c; a = math.acos(c / r)
        right = [(uc - c + r * math.cos(t), ws + r * math.sin(t)) for t in np.linspace(0, a, n)]
    else:
        right = [(uc + h * math.cos(t), ws + rise * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)]
    left = [(2 * uc - u, w) for u, w in right[::-1]]
    return Polygon([(uc - h, w0), (uc + h, w0)] + right + left[1:])


class Frame:
    """The building's frame on the map: P(x, y, z), and Walls standing in it."""
    def __init__(s):
        s.G = Wall(*CON_CENTRE, CON_AXIS + 90, CON_GROUND)       # u along x, d toward -y
    def prism(s, m, pts, z0, z1, taper=1.0, about=None):
        s.G.prism(m, [(x, -y) for x, y in pts], z0, z1, taper, None if about is None else (about[0], -about[1]))
    def face(s, mx, my, nx, ny):
        """A Wall standing at (mx, my) and looking along (nx, ny)."""
        return s.G.moved(u=mx, d=-my, turn=math.degrees(math.atan2(-nx, -ny)))
    def P(s, x, y, z): return s.G.P(x, z, -np.asarray(y))
    def solid(s, m, v, f):
        v = np.asarray(v, 'f8'); f = np.asarray(f, 'i8').reshape(-1, 3); m.add(v, wind_outward(v, f))


def box(F, m, u0, u1, w0, w1, da, db):
    """A box on a Wall, its depths in either order."""
    F.box(m, min(u0, u1), max(u0, u1), min(w0, w1), max(w0, w1), min(da, db), max(da, db))


def merlons(F, m, u0, u1, skips, w0, w1, d0, d1, mw=0.55, gap=0.35):
    """Battlements along a wall from u0 to u1, leaving out the stretches in `skips` (towers), each run ending in a merlon."""
    runs = [(u0, u1)]
    for a, b in skips:
        runs = [r for lo, hi in runs for r in ((lo, min(hi, a)), (max(lo, b), hi)) if r[1] - r[0] > 0.3]
    for lo, hi in runs:
        n = max(1, round((hi - lo + gap) / (mw + gap))); w = (hi - lo - (n - 1) * gap) / n
        for i in range(n): box(F, m, lo + i * (w + gap), lo + i * (w + gap) + w, w0, w1, d1, d0)


def tower(fr, p, cx, cy, ap, top, upper, low):
    """An octagonal tower: a stone plinth, the rendered shaft, a band of pointed corbels under a parapet that stands out over
    them, battlements of a merlon on each corner and one on each face, and a low lead roof inside. Faces are numbered from 0
    looking along +x, anticlockwise in eighths; lancets light the upper floor on the faces `upper` and the lower on the faces `low`."""
    corb = top - 1.4; para = top - 0.45; ring = lambda a: octagon(cx, cy, a)
    fr.prism(p(GRIME), ring(ap + 0.1), BASE, 0.4); fr.prism(p(CREAM), ring(ap), 0.3, corb + 0.3)
    fr.prism(p(LEAD), ring(ap - 0.2), corb, para - 0.15); fr.prism(p(LEAD), ring(ap - 0.2), para - 0.15, para + 0.2, taper=0)
    k8 = math.tan(math.pi / 8)
    def seg(k, t0, t1, a0, a1):
        n = np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)]); e = np.array([-n[1], n[0]]); c = np.array([cx, cy])
        return [tuple(c + a * n + t * a * k8 * e) for a, t in ((a0, t0), (a0, t1), (a1, t1), (a1, t0))]
    for k in range(8):
        n = (math.cos(k * math.pi / 4), math.sin(k * math.pi / 4))
        fr.prism(p(CREAM), seg(k, -1, 1, ap - 0.3, ap + 0.28), corb + 0.25, para)
        for t0, t1 in ((-1, -0.64), (-0.33, 0.33), (0.64, 1)): fr.prism(p(CREAM), seg(k, t0, t1, ap - 0.25, ap + 0.28), para, top)
        F = fr.face(cx + ap * n[0], cy + ap * n[1], *n); s = 2 * ap * k8
        for i in range(4):                                      # the pointed corbels, standing out less than the parapet over them
            uc = -s / 2 + (i + 0.5) * s / 4
            F.relief(p(CREAM), Polygon([(uc - s / 8 + 0.02, corb + 0.3), (uc + s / 8 - 0.02, corb + 0.3), (uc, corb - 0.25)]), 0.15, -0.1)
        if k in upper:
            window(F, p, pointed(0, 4.75, 5.4, 0.24, 0.42), 4.75)
        if k in low:
            window(F, p, pointed(0, 0.9, 1.5, 0.22, 0.38), 0.9)


def window(F, p, hole, sill):
    """A small window on a rendered face: glass in a reveal that stands out round it, and a sill."""
    F.relief(p(CREAM), hole.buffer(0.15, join_style='mitre').difference(hole), 0.24, -0.1)
    F.relief(p(WINDOW, GLASS), hole, 0.11, -0.1)
    u0, _, u1, _ = hole.bounds; box(F, p(CREAM), u0 - 0.12, u1 + 0.12, sill - 0.16, sill, 0.3, -0.1)


def front(fr, p, F, half, holes, deep=(), steps=(), top=CRENEL):
    """A rendered wall 0.5 m thick from u = -half to half, up to the bottom of its crenels, or to w over the stretches
    (u0, u1, w) in `steps`, with its openings cut through and glass set back in them; `deep` openings (doorways) get their
    glass further in."""
    from shapely import union_all
    wall = union_all([rect(-half, BASE, half, top)] + [rect(u0, BASE, u1, w) for u0, u1, w in steps])
    for h in list(holes) + list(deep): wall = wall.difference(h)
    F.relief(p(CREAM), wall, 0.0, -0.5)
    for h, d in [(h, -0.28) for h in holes] + [(h, -0.45) for h in deep]:
        u0, w0, u1, w1 = h.bounds; box(F, p(WINDOW, GLASS), u0 - 0.05, u1 + 0.05, w0 - 0.05, w1 + 0.05, d, -0.75)


def bars(F, p, hole, cols, rows):
    """Painted glazing bars in a window: `cols` - 1 mullions and `rows` - 1 transoms, just in front of its glass."""
    u0, w0, u1, w1 = hole.bounds
    for k in range(1, cols): u = u0 + (u1 - u0) * k / cols; box(F, p(TIMBER), u - 0.075, u + 0.075, w0, w1, -0.36, -0.2)
    for k in range(1, rows): w = w0 + (w1 - w0) * k / rows; box(F, p(TIMBER), u0, u1, w - 0.075, w + 0.075, -0.36, -0.2)


def sash(F, p, u, sill, half, head, cols=2, rows=3, labelled=True):
    """A rectangular window of the ranges: glass behind glazing bars, an architrave and sill, and over a ground-floor window
    a label mould with drops (photographs of the west front and north side)."""
    h = rect(u - half, sill, u + half, head); bars(F, p, h, cols, rows); frame(F, p, h)
    if labelled: label(F, p, u, head + 0.15, half, 0.6)


def label(F, p, u, w, half, drop=0.4):
    """A square label mould over a window: a bar and two short drops."""
    m = p(CREAM); box(F, m, u - half - 0.3, u + half + 0.3, w, w + 0.22, 0.2, -0.1)
    for s in (-1, 1): box(F, m, u + s * (half + 0.3) - 0.1, u + s * (half + 0.3) + 0.1, w - drop, w, 0.2, -0.1)


def tracery(F, p, opening, uc, ws, lights):
    """Stone tracery set back in a pointed window: mullions dividing it into `lights`, each with a pointed head just under
    the main arch's springing, and over them a Y (two lights) or a small round light (three)."""
    from shapely.geometry import LineString, Point
    from shapely import union_all
    u0, w0, u1, w1 = opening.bounds; half = (u1 - u0) / 2; lw = 2 * half / lights; head = ws - 0.25
    bars = [LineString([(u0 + k * lw, w0), (u0 + k * lw, head)]) for k in range(1, lights)]
    for k in range(lights):
        c = u0 + (k + 0.5) * lw; bars.append(LineString([(c - lw / 2, head)] + [(c + (lw / 2) * math.cos(t) * -1, head + lw * 0.9 * math.sin(t)) for t in (0.6, 1.1)] + [(c, head + lw * 0.95)]))
        bars.append(LineString([(c + lw / 2, head)] + [(c + (lw / 2) * math.cos(t), head + lw * 0.9 * math.sin(t)) for t in (0.6, 1.1)] + [(c, head + lw * 0.95)]))
    top = head + lw * 0.95
    if lights == 2: bars += [LineString([(uc, top), (uc - half * 0.8, w1 - 0.1)]), LineString([(uc, top), (uc + half * 0.8, w1 - 0.1)])]
    shape = union_all([b.buffer(0.08, cap_style='flat') for b in bars])
    if lights == 3: oc = (top + w1) / 2 - 0.05; shape = shape.union(Point(uc, oc).buffer(0.3, 8).difference(Point(uc, oc).buffer(0.15, 8)))
    F.relief(p(STONE_LIGHT), shape.intersection(opening), -0.12, -0.35)


def frame(F, p, hole):
    """A plain architrave round a window, and its sill."""
    F.relief(p(CREAM), hole.buffer(0.15, join_style='mitre').difference(hole), 0.1, -0.1)
    u0, w0, u1, _ = hole.bounds; box(F, p(CREAM), u0 - 0.24, u1 + 0.24, w0 - 0.2, w0 - 0.02, 0.16, -0.1)


def hood(F, p, opening, d=0.14, width=0.2):
    """A moulding round the top of an arched opening, down to its springing."""
    u0, w0, u1, w1 = opening.bounds; band = opening.buffer(width, join_style='mitre').difference(opening)
    ws = w0 + (w1 - w0) * 0.55
    F.relief(p(STONE), band.intersection(rect(u0 - 1, ws, u1 + 1, w1 + 1)), d, -0.1)
    for s in (-1, 1): box(F, p(STONE), (u0 if s < 0 else u1) - s * 0.02, (u0 if s < 0 else u1) + s * (width + 0.22), ws - 0.18, ws, d, -0.1)   # the label stops


def pipe(F, p, u, d, top):
    box(F, p(PIPE), u - 0.08, u + 0.08, 0.0, top, d + 0.16, d - 0.05); box(F, p(PIPE), u - 0.18, u + 0.18, top - 0.1, top + 0.3, d + 0.24, d - 0.05)


def long_side(fr, p, sy):
    """A long side: the middle range of six bays under the lower parapet, a carriage arch between each pair of towers, a
    traceried lancet beside each corner, and the higher parapet from the inner towers out."""
    F = fr.face(0, sy * HY, 0, sy); holes, deep = [], []; t0 = LONG_TOWERS[0]
    for s in (-1, 1):
        for u in (1.45, 4.35, 7.25):
            holes += [rect(s * u - 0.6, 0.9, s * u + 0.6, 3.6), rect(s * u - 0.3, 4.9, s * u + 0.3, 5.6)]
        g = s * sum(LONG_TOWERS) / 2; deep.append(pointed(g, 0.0, 2.9, 1.75, 1.85)); holes.append(pointed(s * 22.7, 1.0, 3.3, 0.65, 1.13))
    front(fr, p, F, HX, holes, deep, steps=[(-HX, -t0, END_CRENEL), (t0, HX, END_CRENEL)], top=MID_CRENEL)
    for s in (-1, 1):
        for u in (1.45, 4.35, 7.25):
            sash(F, p, s * u, 0.9, 0.6, 3.6); sash(F, p, s * u, 4.9, 0.3, 5.6, 1, 2, False)
        g = s * sum(LONG_TOWERS) / 2; hood(F, p, pointed(g, 0.0, 2.9, 1.75, 1.85), width=0.22)
        lan = pointed(s * 22.7, 1.0, 3.3, 0.65, 1.13); hood(F, p, lan, width=0.18)
        tracery(F, p, lan, s * 22.7, 3.3, 2)
        box(F, p(STONE), s * 22.7 - 0.8, s * 22.7 + 0.8, 0.84, 1.0, 0.14, -0.1)
        for u in (8.5, 21.7): pipe(F, p, s * u, 0.0, MID_STRING[0] if u < t0 else END_STRING[0])
    plinth = rect(-HX, BASE, HX, 0.3).difference(rect(13.3, -5, 16.9, 5)).difference(rect(-16.9, -5, -13.3, 5))
    F.relief(p(GRIME), plinth, 0.1, -0.1)
    F.relief(p(CREAM), rect(-t0, MID_STRING[0], t0, MID_STRING[1]), 0.12, -0.1)
    for s in (-1, 1): F.relief(p(CREAM), rect(min(s * t0, s * HX), END_STRING[0], max(s * t0, s * HX), END_STRING[1]), 0.12, -0.1)
    sk = [(s * t - 2.0, s * t + 2.0) for t in LONG_TOWERS for s in (-1, 1)] + [(-HX - 1, -HX + 1.9), (HX - 1.9, HX + 1)]
    merlons(F, p(CREAM), -t0, t0, sk, MID_CRENEL, MID_TOP, 0.0, -0.45)
    for s in (-1, 1): merlons(F, p(CREAM), min(s * t0, s * HX), max(s * t0, s * HX), sk, END_CRENEL, END_TOP, 0.0, -0.45)


def short_side(fr, p, side, words=False):
    """A short side: the centre bay standing out between its pair of towers, with the big pointed window, and a flanking range
    of three bays either side, a tall window with a label on the ground floor and a smaller one over it."""
    sx, bay, tw = BAYS[side]; F = fr.face(sx * HX, 0, sx, 0); holes = []
    for s in (-1, 1):
        for u in FLANK_BAYS: holes += [rect(s * u - 0.6, 0.9, s * u + 0.6, 3.5), rect(s * u - 0.33, 4.95, s * u + 0.33, 5.95)]
    front(fr, p, F, HY, holes)
    for s in (-1, 1):
        for u in FLANK_BAYS: sash(F, p, s * u, 0.9, 0.6, 3.5); sash(F, p, s * u, 4.95, 0.33, 5.95, 2, 2, False)
        pipe(F, p, s * 7.5, 0.0, STRING[0])
    F.relief(p(GRIME), rect(-HY, BASE, HY, 0.3), 0.1, -0.1); F.relief(p(CREAM), rect(-HY, STRING[0], HY, STRING[1]), 0.12, -0.1)
    merlons(F, p(CREAM), -HY, HY, [(-6.4, 6.4), (-HY - 1, -HY + 1.9), (HY - 1.9, HY + 1)], CRENEL, RANGE_TOP, 0.0, -0.45)
    # the centre bay: a two-light window with Y tracery in a sandstone surround under a hood mould with label stops, over it
    # the date and the gilded name on a band, and the bay's own string course and battlements
    B = F.moved(d=bay); win = pointed(0, 1.2, 3.65, 0.8, 1.4)
    box(F, p(CREAM), -3.6, 3.6, BASE, BAY_CRENEL - 0.3, -0.6, bay - 0.5)
    B.relief(p(CREAM), rect(-2.6, BASE, 2.6, BAY_CRENEL).difference(win), 0.0, -0.5)
    box(B, p(WINDOW, GLASS), -0.85, 0.85, 1.15, 5.1, -0.3, -0.75)
    tracery(B, p, win, 0.0, 3.65, 2); bars(B, p, rect(-0.8, 1.2, 0.8, 3.3), 1, 5)
    B.relief(p(STONE), win.buffer(0.25, join_style='mitre').difference(win).intersection(rect(-5, 1.0, 5, 9)), 0.12, -0.1)
    hood(F.moved(d=bay + 0.12), p, win.buffer(0.25, join_style='mitre'), width=0.16)
    box(B, p(STONE), -1.15, 1.15, 1.0, 1.2, 0.2, -0.1)
    B.relief(p(GRIME), rect(-2.6, BASE, 2.6, 0.3), 0.1, -0.1)
    box(B, p(CREAM), -2.6, 2.6, 7.45, 7.65, 0.12, -0.1)
    if words:                                                                                 # CONSERVATORIUM OF MUSIC, 1915
        box(B, p(CREAM), -2.3, 2.3, 6.45, 7.05, 0.12, -0.1); box(B, p(GILT), -1.95, 1.95, 6.62, 6.88, 0.22, 0.0)
        box(B, p(GILT), -0.3, 0.3, 5.75, 5.97, 0.1, -0.1)
    box(B, p(LEAD), -2.45, 2.45, BAY_CRENEL - 0.4, BAY_CRENEL - 0.25, -0.4, -2.6)
    merlons(B, p(CREAM), -2.6, 2.6, [], BAY_CRENEL, BAY_TOP, 0.0, -0.45, mw=0.45, gap=0.33)
    for s in (-1, 1): pipe(B, p, s * 2.38, 0.0, 7.0)


def hall(fr, p):
    """Verbrugghen Hall: its walls above the ranges, louvred vents in them, and the hipped roof with a ventilation gable at
    each end of the ridge and three copper ventilators along it."""
    x0, x1, hw = HALL_WALLS
    fr.prism(p(HALL_WALL), [(x0, -hw), (x1, -hw), (x1, hw), (x0, hw)], BASE, HALL_EAVE_Z + 0.05)
    for sy in (-1, 1):
        F = fr.face((x0 + x1) / 2, sy * hw, 0, sy)
        for u in (-12, -6, 0, 6, 12): box(F, p(DOOR, DARK), u - 0.55, u + 0.55, 10.2, 10.9, 0.12, -0.1); box(F, p(HALL_WALL), u - 0.65, u + 0.65, 10.05, 10.2, 0.2, -0.1)
    for sx, x in ((-1, x0), (1, x1)):
        F = fr.face(x, 0, sx, 0)
        for u in (-2.5, 2.5): box(F, p(DOOR, DARK), u - 0.55, u + 0.55, 10.2, 10.8, 0.12, -0.1); box(F, p(HALL_WALL), u - 0.65, u + 0.65, 10.05, 10.2, 0.2, -0.1)
    lamps = [((x0 + x1) / 2, sy * hw, 0, sy, u) for sy in (-1, 1) for u in (-14.0, 14.0)] + [(x, 0, sx, 0, u) for sx, x in ((-1, x0), (1, x1)) for u in (-7.5, 7.5)]
    for mx, my, nx, ny, u in lamps:                         # lamps on iron brackets high on the hall's walls (photographs)
        F = fr.face(mx, my, nx, ny); box(F, p(PIPE), u - 0.08, u + 0.08, 10.6, 10.8, 0.6, -0.1); box(F, p(DOOR, DARK), u - 0.3, u + 0.3, 10.0, 10.9, 1.1, 0.5)
        box(F, p(PIPE), u - 0.38, u + 0.38, 10.9, 11.1, 1.18, 0.42)
    # the roof: a convex solid, its fascia under the eaves
    (ex0, ex1, ew), E = HALL_EAVES, HALL_EAVE_Z; k = math.tan(math.radians(HALL_PITCH)); zr = E + ew * k
    (g0, g1), wg = GABLETS, GABLET_HALF; zg = zr - wg * k; F0 = E - 0.3
    V = [(ex0, -ew, F0), (ex1, -ew, F0), (ex1, ew, F0), (ex0, ew, F0), (ex0, -ew, E), (ex1, -ew, E), (ex1, ew, E), (ex0, ew, E),
         (g0, -wg, zg), (g1, -wg, zg), (g1, wg, zg), (g0, wg, zg), (g0, 0, zr), (g1, 0, zr)]
    polys = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 13, 12, 8), (6, 7, 11, 12, 13, 10),
             (5, 6, 10, 9), (7, 4, 8, 11), (8, 12, 11), (9, 10, 13)]
    f = [(q[0], q[i], q[i + 1]) for q in polys for i in range(1, len(q) - 1)]
    fr.solid(p(HALL_SLATE), np.array([fr.P(x, y, z) for x, y, z in V]).reshape(-1, 3), f)
    for sx, g in ((-1, g0), (1, g1)):                                                      # the gablets: louvres and bargeboards
        F = fr.face(g, 0, sx, 0); tri = Polygon([(-wg, zg), (wg, zg), (0, zr)])
        F.relief(p(DOOR, DARK), tri.buffer(-0.22), 0.12, -0.1)
        F.relief(p(VENT), tri.difference(tri.buffer(-0.2)).union(rect(-wg - 0.1, zg - 0.18, wg + 0.1, zg)), 0.2, -0.1)
    for i, x in enumerate(VENTS):
        ventilator(fr, p, x, zr, big=i == 1)


def ventilator(fr, p, x, zr, big):
    """A copper ventilator on the ridge: a square stem, a cornice, a louvred lantern between corner posts, a flared eave and a
    tall spire (the middle one) or a low pyramid (the two others), and a spike. Stages from the close photograph, scaled by
    the stems' width, which the orthophoto gives (the eaves about 2.8 m across)."""
    sq = lambda h, cx=x, cy=0.0: [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    c = p(VENT); a, stem, lan, ea = (0.95, 1.55, 1.0, 1.4) if big else (0.9, 0.9, 0.45, 1.45)
    fr.prism(c, sq(a), zr - 1.2, zr + stem); z = zr + stem
    fr.prism(c, sq(a + 0.1), z, z + 0.25); z += 0.25
    fr.prism(p(DOOR, DARK), sq(a - 0.25), z, z + lan)
    for cx in (x - a + 0.22, x + a - 0.22):
        for cy in (-a + 0.22, a - 0.22): fr.prism(c, sq(0.12, cx, cy), z, z + lan)
    for k in (-1, 1): fr.prism(c, sq(0.08, x, k * (a - 0.22)), z, z + lan); fr.prism(c, sq(0.08, x + k * (a - 0.22), 0), z, z + lan)
    z += lan
    if big:
        fr.prism(c, sq(ea), z, z + 0.3, taper=(a - 0.2) / ea); fr.prism(c, sq(a - 0.2), z + 0.3, z + 2.3, taper=0.1); tip = z + 4.1
    else:
        fr.prism(c, sq(ea), z, z + 0.15, taper=0.9); fr.prism(c, sq(ea * 0.9), z + 0.15, z + 0.6, taper=0.12); tip = z + 1.9
    fr.prism(c, sq(0.08), z + 0.5, tip)


def rect_on(a, b, half, t0=0.0, t1=1.0):
    """The rectangle `half` either side of the line from a to b, between fractions t0 and t1 of the way along it."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
    p0, p1 = a + e * t0, a + e * t1; return [tuple(p0 - n * half), tuple(p1 - n * half), tuple(p1 + n * half), tuple(p0 + n * half)]


def slab(fr, m, F, u0, u1, d0, d1, w0, w1, thick):
    """A flat slab on Wall F from u0 to u1 and from d0 (its top at w0) out to d1 (its top at w1)."""
    c = [F.P(u, w - k, d) for k in (thick, 0.0) for u, d, w in ((u0, d0, w0), (u1, d0, w0), (u1, d1, w1), (u0, d1, w1))]
    fr.solid(m, np.array(c).reshape(-1, 3), [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
                                             (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])


def wing(fr, p):
    """The 2001 entry wing (Daryl Jackson Robin Dyke with the Government Architect): a long low building south-south-west of the
    stables, cut into the garden's slope, its walls clad in sandstone and its flat roof of pale metal. Toward the forecourt and
    the stables it is a wall of glass under the roof's overhang, held by raked dark steel struts; toward the forecourt the roof
    runs out as a canopy that tilts up over the entrance (the architects' photograph at dusk)."""
    pts = [local(*q) for q in WING]; h0, y0, fall = WING_ROOF; top = lambda y: h0 + (y - y0) * fall
    import mapbox_earcut as earcut
    n = len(pts); t = earcut.triangulate_float64(np.array(pts), np.array([n], 'u4')).reshape(-1, 3); a = np.arange(n); j = (a + 1) % n
    f = np.concatenate([t, t + n, np.column_stack([a, j, n + j, a, n + j, n + a]).reshape(-1, 3)])
    for m, z0, z1 in ((p(STONE), lambda y: BASE, lambda y: top(y) - 0.5), (p(WING_METAL), lambda y: top(y) - 0.4, top)):   # body, roof
        fr.solid(m, np.array([fr.P(x, y, z0(y)) for x, y in pts] + [fr.P(x, y, z1(y)) for x, y in pts]).reshape(-1, 3), f)
    c = np.mean(pts, 0)
    for i in (0, 1, 2, 3, 4, 5):                           # the edges facing the forecourt, the stables and the east lawn
        (ax, ay), (bx, by) = pts[i], pts[i + 1]; L = math.hypot(bx - ax, by - ay); ex, ey = (bx - ax) / L, (by - ay) / L
        nx, ny = ey, -ex
        if nx * (ax - c[0]) + ny * (ay - c[1]) < 0: nx, ny = -nx, -ny
        F = fr.face((ax + bx) / 2, (ay + by) / 2, nx, ny); zt = top((ay + by) / 2)
        box(F, p(WINDOW, GLASS), -L / 2 + 0.15, L / 2 - 0.15, BASE, zt - 0.5, 0.2, -0.1)
        for u in np.arange(-L / 2 + 1.2, L / 2 - 0.5, 1.8): box(F, p(STEEL), u - 0.08, u + 0.08, 0.0, zt - 0.4, 0.36, 0.1)   # mullions
        out = WING_CANOPY if i in (2, 3) else 1.4
        lift = 1.0 if i in (2, 3) else 0.0
        slab(fr, p(WING_METAL), F, -L / 2 - (0.0 if i in (0, 1) else 0.3), L / 2 + 0.3, -0.1, out, zt, zt + lift, 0.4)
        k = max(1, round(L / 5.5))                          # the raked struts, from the ground out and up to the roof's edge
        for q in range(k):
            u = -L / 2 + (q + 0.5) * L / k
            p(STEEL).beam(F.P(u - 0.7, 0.0, out * 0.55), F.P(u + 0.7, zt + lift * 0.8 - 0.45, out * 0.85), UP, 0.22, 0.22)


def terraces(fr, p):
    """What shows above the east lawn of the 2001 work below ground: the curved glazed rooflight hugging the stables' east
    front, with a concrete kerb and steel ribs, and the four light scoops, concrete troughs with glass at their ends."""
    pts = np.array([local(*q) for q in ARC])
    inner = []
    for i, q in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        if nrm @ (-q) < 0: nrm = -nrm                      # toward the building
        inner.append(q + nrm * 2.6)
    g = p(WINDOW, GLASS); k = p(CONCRETE); r = p(STEEL)
    for i in range(len(pts) - 1):
        a, b, ia, ib = pts[i], pts[i + 1], inner[i], inner[i + 1]
        V = [fr.P(x, y, z) for (x, y), z in ((a, 0.75), (b, 0.75), (ib, 0.25), (ia, 0.25), (a, 0.95), (b, 0.95), (ib, 0.45), (ia, 0.45))]
        fr.solid(g, np.array(V).reshape(-1, 3), [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2),
                                                 (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)])
    rail(k, [np.ravel(fr.P(*(q - (iq - q) * 0.06), -0.8)) for q, iq in zip(pts, inner)], UP, 3.6, 0.3)
    for q, iq in zip(pts, inner):                           # ribs over the glass
        r.beam(fr.P(*q, 1.02), fr.P(*iq, 0.52), UP, 0.15, 0.15)
    for w, e, half in SCOOPS:
        a, b = np.array(local(*w)), np.array(local(*e)); half = half / 2
        fr.prism(k, rect_on(a, b, half), BASE, 0.5)                                    # the trough's floor, at the lawn
        e = (b - a) / np.linalg.norm(b - a); n = np.array([-e[1], e[0]])
        for sd, h in ((-1, 1.25), (1, 1.0)):                                            # its side walls, the southern one higher
            fr.prism(k, rect_on(a + n * sd * (half - 0.15), b + n * sd * (half - 0.15), 0.15), 0.5, h)
        for t0, t1 in ((0.0, 0.03), (0.97, 1.0)): fr.prism(k, rect_on(a, b, half, t0, t1), 0.5, 1.25)
        fr.prism(k, rect_on(a, b, half * 0.88, 0.3, 0.75), 0.5, 1.1)                    # the paved middle
        for t0, t1 in ((0.03, 0.3), (0.75, 0.97)): fr.prism(g, rect_on(a, b, half * 0.88, t0, t1), 0.5, 0.85)


def drum(fr, p):
    """The forecourt's round lightwell into the basement: a concrete drum with a dark rim and a low glass top."""
    x, y = local(*DRUM); ring = lambda r: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    fr.prism(p(CONCRETE), ring(DRUM_R), BASE, 0.8); fr.prism(p(STEEL), ring(DRUM_R + 0.05), 0.8, 1.05)
    fr.prism(p(WINDOW, GLASS), ring(DRUM_R - 0.1), 1.05, 1.35, taper=0.8)


def conservatorium():
    fr, p = Frame(), Paint()
    # the ranges behind their fronts, and their roofs falling from the hall to the parapets
    fr.prism(p(CREAM), [(-HX + 0.7, -HY + 0.7), (HX - 0.7, -HY + 0.7), (HX - 0.7, HY - 0.7), (-HX + 0.7, HY - 0.7)], BASE, 6.3)
    o, i = (HX - 0.45, HY - 0.45), HALL_WALLS
    out = [(-o[0], -o[1]), (o[0], -o[1]), (o[0], o[1]), (-o[0], o[1])]; inn = [(i[0], -i[2]), (i[1], -i[2]), (i[1], i[2]), (i[0], i[2])]
    z0, z1 = RANGE_ROOF
    V = [fr.P(x, y, z0 - 0.15) for x, y in out] + [fr.P(x, y, z0) for x, y in out] + [fr.P(x, y, z1) for x, y in inn]
    f = [(0, 2, 1), (0, 3, 2), (8, 9, 10), (8, 10, 11)] + [t for a in range(4) for b in [(a + 1) % 4]
                                                        for t in ((a, b, 4 + b), (a, 4 + b, 4 + a), (4 + a, 4 + b, 8 + b), (4 + a, 8 + b, 8 + a))]
    fr.solid(p(RANGE_METAL), np.array(V).reshape(-1, 3), f)
    for x, y in SKYLIGHTS:                                   # a lead kerb and a glass light, where the roof's planes put them
        z = min(z0 + (z1 - z0) * d / r for d, r in ((x + o[0], o[0] + i[0]), (o[0] - x, o[0] - i[1]), (y + o[1], o[1] - i[2]), (o[1] - y, o[1] - i[2])))
        sq = lambda h: [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
        fr.prism(p(LEAD), sq(0.6), z - 0.3, z + 0.25); fr.prism(p(WINDOW, GLASS), sq(0.45), z + 0.1, z + 0.4)
    fr.prism(p(WINDOW, GLASS), [(-13.5, -11.3), (17.5, -11.3), (17.5, -10.0), (-13.5, -10.0)], 8.0, 9.05)   # the glazed strip along the hall's south wall
    for sy in (-1, 1): long_side(fr, p, sy)
    short_side(fr, p, 'W', words=True); short_side(fr, p, 'E')
    for sx in (-1, 1):
        kx = 0 if sx > 0 else 4
        for sy in (-1, 1):
            ky = 2 if sy > 0 else 6; tower(fr, p, sx * HX, sy * HY, 2.0, T_TOP, (kx, ky), (kx, ky))
            for x in LONG_TOWERS: tower(fr, p, sx * x, sy * HY, 2.05, T_TOP, (ky,), (ky,))
    for side, (sx, bay, tw) in BAYS.items():
        kx = 0 if sx > 0 else 4
        for sy in (-1, 1): tower(fr, p, sx * (HX + tw), sy * FRONT_TOWER_Y, 2.4, T_FRONT_TOP, (kx, (kx - sx * sy) % 8), (kx, (kx - sx * sy) % 8))
    hall(fr, p)
    wing(fr, p); drum(fr, p); terraces(fr, p)
    return p.models('Sydney Conservatorium of Music')
