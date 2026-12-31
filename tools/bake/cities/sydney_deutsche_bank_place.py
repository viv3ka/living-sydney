"""Deutsche Bank Place, 126 Phillip Street, on the corner of Hunter Street (Foster + Partners with Hassell; Arup, structure;
Bovis Lend Lease, builder; 2003-05): the office tower with its stepped crown of exposed steel and two spires, its offset
core on Phillip Street and the covered plaza under it. Hand-built as painted pieces (cities/painted.py), one for each colour
and light.

What it is, from the outside: a slab of offices 64 m long (north-south) and 21.8 m wide, square to the street grid (which
runs 5.85 degrees east of north), on the east side of its site, lifted 15 m over a covered plaza that opens onto Hunter
Street. Its long east face, over the roofs of the Macquarie Street buildings toward the Domain and the Botanic Garden, and
its north face to Hunter Street are clear glass in a silver grid: seven bays of 9.15 m between the columns of the east face
(the north face spans its 21.8 m without a column), and a band every three storeys, so the grid's cells are about 9 by
12 m; inside each cell the glass is hung on close-set mullions. The south end steps down three cells in three setbacks, one
a bay, to keep the slab under the sun plane over Martin Place. Above the roof the structure goes on as a frame of steel
tubes, silver: in the planes of the east and west faces the columns rise as posts to a sloping chord that runs from the top
of the lowest step up through every step's corner to the north-east corner; rungs and diagonals between the posts; across
the north end a ladder of rungs with crossed diagonals between two corner masts, and above them two spires, the north-east
one the taller: 240 m to its tip, the tallest part of the silhouette. On the east face at the roof, the bank's name and
its logo. The services core stands on Phillip Street, apart from the offices, with a glazed atrium between them: a long
block clad in grey metal and dark glass. The plaza is 15 m high, between the columns of the slab carried down to the ground,
with glass walls along both sides (shops one side, the lobby the other), a slatted soffit and a long raised pool.

Sources
  OpenStreetMap (fetched 2026-12, from the bake's extract of 2026-12-21; the public Overpass servers were refusing queries):
    way 232513268, "Deutsche Bank Plaza" (addr:housename "Deutsche Bank Place", building=commercial, 39 levels, height 160,
    wikidata Q54492) is the whole site and has no building:parts. In the frame below its outline is exactly the slab
    (X 0 to 21.84, Y 0 to 64.03) and, west of it, a strip 14.64 m wide on Phillip Street from Y 4.93 to 62.78: the core
    and the atrium. That one way is what the model replaces. Its neighbours, which it does not touch: Park House and the
    other Macquarie Street buildings to the east (588857921-588857923), and way 1451599956 to the south.
  NSW 5 m elevation model (identify at points, m AHD): Hunter Street at the site 28.3 (Phillip Street corner) to 30.5
    (east end), 29.9 at the plaza's mouth; Phillip Street 27.9 to 28.3; inside the site 28.1 to 28.9.
  Council on Tall Buildings (Skyscraper Center, "Deutsche Bank Place"): 240 m architectural and to the tip (the spires),
    148 m to the highest occupied floor, 39 floors above ground and 3 below; concrete-steel composite; the grid of the
    facade continues above the roof's staggered setbacks into an exoskeletal structure ending in twin spires; the offset
    core, the full-height atrium, the glass lifts on an open steel framework.
  Wikipedia "Deutsche Bank Place": 240 m to the spire, 160 m to the roof, 39 storeys (its infobox says 34), 2005.
  ArchitectureAU, "Deutsche Bank Place" (2006): floor plates 64 by 21 m, column-free, at the east of the site; the lift core
    on the west boundary with no setback, the atrium between with scenic lifts; a covered plaza 15 m high with retail one
    side, the lobby the other and a raised linear water element; the structure a braced frame of three-storey chevrons;
    the crown a triangulated exoskeleton whose angle is set by the solar access plane to Martin Place; the lift core clad
    in dark glazing; the facades not shaded. Foster + Partners' completion notice (2005, quoted in search results; its
    pages refused this client): the offset core, the four-storey "assembly" under the tower, triangular silver aluminium
    cladding on the columns.
  Photographs on Wikimedia Commons, matched by eye, named by the tag in brackets: [Domain] "City views from The Domain,
    Sydney, May 2021, 02" (the east face nearly square on: the seven bays, the steps and the chord); [garden] "AUS Sydney,
    Central Business District, Hunter Street 002" and "003" (from the Botanic Garden, the east and north faces); [library]
    "Deutsche Bank Place (30855148452)" and "Deutsche Bank Place skyscraper" (from Macquarie Street, the crown close up);
    [east] "Deutsche bank place" and "D bank place 1"; [Hunter] "Deutsche Bank building - Sydney" (the north face and the
    plaza from Hunter Street); [plaza] "Deutsche Bank Place Plaza 2017"; "Deutsche Bank Place" (with the State Library).

What is measured and what is read off photographs
  Published: the plan (OSM; ArchitectureAU's 64 by 21 m), the plaza's 15 m, the roof at 160 m and the north-east spire's tip
    at 240 m, both taken above the plaza floor (Z0, 29.6 m AHD, between Hunter Street's 29.2 and 29.9 at the plaza mouth).
  Read off photographs: the seven bays of the east face; twelve cells of the grid from the plaza to the roof, so a cell is
    (160 - 15) / 12 = 12.08 m, three storeys of 4.03 m (which gives 36 office storeys; with the plaza's levels about the
    published 39), [garden] scaled by the bays: 11.7 m; the steps (bays 1, 2 and 3 three, two and one cells under the roof,
    [Domain], [garden]); the chord, through every step's corner, rising one cell a bay to meet the north-east corner four
    cells over the roof; rungs a cell apart and the masts five cells over the roof ([garden]: 56 m, [Domain]: 52 to 60 m);
    the north-west spire about 8 m shorter than the north-east one ([library] and [east]: 7 to 12 m); the members' sizes
    (posts and chord about 0.9 m, rungs flat and wide); the mullions, about 1.2 m apart; the core's top level with the
    slab's at each step (sky shows behind the steps in [Domain] and [east]); the sign over bays 4 to 6 and the logo at the
    top of bay 7; the plaza's columns, walls, soffit and pool ([Hunter], [plaza]).
Where sources disagree: Foster's notice gives 31 storeys, the article 31 levels, CTBUH and Wikipedia 39; the grid's twelve
cells of three storeys are what the photographs show and are used. The brief this was made from mentions horizontal
sunshades on the east and north faces: no photograph shows any and ArchitectureAU says the facades are unshaded, so there
are none.
Simplified: the chevron braces inside the glass (not seen from outside), the glass in each cell (one pane between the
mullions; the storeys as thin transoms), the columns' triangular cladding (a nose on each east column), the atrium (glass
ends and roof; the lifts and bridges inside are not drawn), the core's cladding (grey metal panels with storey joints on its
ends, dark glass with grey ribs and bands on Phillip Street: no photograph here shows that face; ArchitectureAU's dark
glazing is followed), the roof plant (one block). Uncertain: the core's west face, the plaza's inner walls' lines, the
height of the north-west spire.

Levels of detail (tools/bake/lod.py): every member of the crown and every column is one long solid (a column runs from
the ground to the chord in one piece, the masts to the frame's top, the chord its whole 106 m), so the far form keeps the
frame's outline and both spires to full height; the bands of the long faces are whole too. The glass body of each bay is a
box, so the faces keep their colour when the mullions and transoms are dropped.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.sydney_landmarks import UP

# ---- the frame: X across the slab (0 its west face, + east), Y along it (0 its south end, + north), z metres AHD.
# ORIGIN is the slab's south-west corner (OSM way 232513268's node there); Y runs at BEARING, the street grid's bearing
# (the slab's east face in OSM: 5.85 degrees east of north over its 64 m).
ORIGIN = (151.2115855, -33.8671216)
BEARING = 5.85
W, L = 21.84, 64.03             # the slab (OSM; ArchitectureAU 64 by 21 m)
NB = 7; BAY = L / NB            # seven bays of the east face ([Domain]): 9.15 m
CORE = (-14.64, -3.46, 4.93, 62.78)     # the core: X from Phillip Street to the atrium, Y (OSM's west strip)
ATRIUM = (-3.46, 0.0, 6.0, 62.78)       # the atrium between core and slab (OSM's jog at X -3.46 marks its south end)
# ---- heights
Z0 = 29.6                       # the plaza floor, m AHD (Hunter Street at the plaza mouth 29.9, at the core 28.3)
ZB = 26.5                       # walls go down to here: 1.4 m below the lowest ground on the site (Phillip Street, 27.93)
ZP = Z0 + 15.0                  # the underside of the slab over the plaza (ArchitectureAU: 15 m)
T = Z0 + 160.0                  # the roof (Wikipedia, CTBUH's figures: 160 m)
C = (T - ZP) / 12               # a cell of the grid: three storeys (twelve cells from the plaza to the roof: 12.08 m)
STEP = [3, 2, 1, 0, 0, 0, 0]    # cells each bay's top is under the roof, south to north ([Domain], [garden])
TOP = [T - s * C for s in STEP]
MAST = T + 5 * C                # the corner masts' top and the north ladder's top rung (photographs: 52 to 60 m over the roof)
TIP_NE, TIP_NW = Z0 + 240.0, Z0 + 232.0   # the spires: 240 m published; the north-west one about 8 m shorter (photographs)
# ---- members (read off the crown close up, [library], against the 9.15 m bays)
COL = 1.0                       # a column, square, centred on the face line (the posts above the roof continue it)
CHORD = 0.9; RUNG = (1.3, 0.55); DIAG = 0.5; CROSS = (0.5, 0.8)
BAND = (0.8, 0.7)               # a band of the grid: height, depth (centred on the face line)
GL = 0.3                        # the glass's setback behind the face line
MULL = 1.2                      # mullion spacing ([library]: six or seven a bay)

GLASS_T = '#3b4351'             # the slab's glass: dark blue-grey, sky in it ([library]: #2a3141 shaded, #484749 lit)
SILVER = '#c6c9cc'              # columns and bands, silver aluminium ([library]: #c0c1c3, #eff2f0 in full sun)
FRAME = '#d3d6d9'               # the crown's tubes, painted silver-white
MULLION = '#9a9ea3'             # mullions and the storeys' transoms
CORE_GREY = '#c1c4c5'           # the core's metal panels ([library]: #c9cac8, #505053 shaded)
CORE_GLASS = '#30353d'          # the core's dark glazing on Phillip Street (ArchitectureAU)
JOINT = '#8c9093'               # joints between the core's panels
ATRIUM_GLASS = '#56616c'        # the atrium's ends and roof, clearer than the slab's
ROOF = '#8e9295'                # roofs
PLANT = '#a9adaf'               # the roof's plant room
SOFFIT = '#4f4b40'              # the plaza's slatted soffit ([plaza]: #524e3c)
BEAM = '#c9cbca'                # the soffit's cross beams and the plaza's column casings ([plaza]: #999c9b in shade)
PAVING = '#b4b1ac'              # the plaza's floor ([plaza]: #b4b1b2)
PGLASS = '#4a5560'              # the plaza's glass walls
POOL = '#2c3034'                # the pool's black stone
WATER = '#49586d'
SIGN = '#2a4a9a'                # the bank's blue, lit at night
BEACON = '#ff3b2b'              # aviation lights on the spires


# ------------------------------------------------------------------ helpers in the building's frame
BOXF = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])


def box(m, x0, x1, y0, y1, z0, z1):
    """An axis-aligned box, wound outward."""
    m.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], BOXF)


def frustum(m, a, b, r0, r1):
    """A square tube from a to b, its half side r0 at a and r1 at b (a spire): twelve triangles, wound outward."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = (b - a) / np.linalg.norm(b - a)
    p = np.cross(e, [1., 0, 0] if abs(e[0]) < .9 else [0, 1., 0]); p /= np.linalg.norm(p); q = np.cross(e, p)
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    m.add([a + (p * i + q * j) * r0 for i, j in sq] + [b + (p * i + q * j) * r1 for i, j in sq], BOXF)


def tri_prism(m, pts, z0, z1):
    """A vertical prism on a triangle in plan (a mullion, a column's nose): eight triangles, wound outward."""
    p = np.asarray(pts, 'f8')
    if (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0]) < 0: p = p[::-1]
    v = [(x, y, z0) for x, y in p] + [(x, y, z1) for x, y in p]
    m.add(v, [[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]])


def face(X, Y, N):
    """A Wall (cities/painted.py) in the building's frame standing at (X, Y) and facing N, w metres AHD."""
    o = Wall.__new__(Wall); o.O = np.array([X, Y, 0.], 'f8'); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


def beam(m, a, b, side, w, d): m.beam(np.asarray(a, 'f8'), np.asarray(b, 'f8'), np.asarray(side, 'f8'), w, d)


def bay_top(y):
    """The top of the slab over Y (the bay it is in)."""
    return TOP[min(NB - 1, max(0, int(y // BAY)))]


def chord_z(y): return T - 3 * C + y / BAY * C       # the sloping chord: through the top of the lowest step, a cell a bay


# ------------------------------------------------------------------ the slab
def slab(P):
    """The glass body bay by bay, its roof, the columns from the ground to the chord, the bands of the grid, the mullions
    and the storeys' transoms, on the east face, the north face, the south face and the risers of the steps. The west face
    stands inside the atrium: its columns and bands only."""
    for k in range(NB):
        y0, y1 = k * BAY + (GL if k == 0 else 0), (k + 1) * BAY - (GL if k == NB - 1 else 0)
        box(P['glass'], GL, W - GL, y0, y1, ZP, TOP[k])                               # the glass, one box a bay
        box(P['roof'], GL, W - GL, y0, y1, TOP[k], TOP[k] + .35)
    # the columns: each one solid from the ground to the chord (the posts of the crown); the corner masts to MAST
    for X in (0.0, W):
        for k in range(NB + 1):
            y = k * BAY; z1 = MAST if k == NB else chord_z(y)
            box(P['silver'] if X == W else P['frame'], X - COL / 2, X + COL / 2, y - COL / 2, y + COL / 2, ZB, z1)
    for k in range(NB + 1):                                                         # the east columns' triangular noses
        y = k * BAY; z1 = TOP[min(k, NB - 1)] if k < NB else T
        if 0 < k < NB: z1 = max(TOP[k - 1], TOP[k])
        tri_prism(P['silver'], [(W + COL / 2, y - .5), (W + COL / 2, y + .5), (W + COL / 2 + .45, y)], ZP - .4, z1 - .2)
    # bands, a cell apart, from the slab's underside to each top; on the long faces each band is one piece its whole run
    hb, db = BAND
    for j in range(13):
        z = ZP + j * C; ys = next(k * BAY for k in range(NB) if TOP[k] >= z - .01)
        for X in (0.0, W): box(P['silver'], X - db / 2, X + db / 2, ys, L, z - hb / 2 if j else z - 1.2, z + hb / 2)
        box(P['silver'], 0, W, L - db / 2, L + db / 2, z - hb / 2 if j else z - 1.2, z + hb / 2)          # north face
        if z <= TOP[0] + .01: box(P['silver'], 0, W, -db / 2, db / 2, z - hb / 2 if j else z - 1.2, z + hb / 2)   # south face
    for k in range(1, 4):                                                             # the risers' top bands
        box(P['silver'], 0, W, k * BAY - db / 2, k * BAY + db / 2, TOP[k] - hb / 2, TOP[k] + hb / 2)
    # mullions and transoms inside each cell: east face, north face, south face and risers
    cells = []                                                                      # (wall frame, u0, u1, z0, z1)
    E = face(W, 0, (1, 0))                                                          # u = Y
    for k in range(NB):
        for j in range(12):
            z = ZP + j * C
            if z + C <= TOP[k] + .01: cells.append((E, k * BAY, (k + 1) * BAY, z, z + C))
    Nf = face(W, L, (0, 1))                                                         # u = W - X
    for j in range(12): cells.append((Nf, 0, W, ZP + j * C, ZP + (j + 1) * C))
    S = face(0, 0, (0, -1))                                                         # u = X
    for j in range(9): cells.append((S, 0, W, ZP + j * C, ZP + (j + 1) * C))
    for k in range(1, 4): cells.append((face(0, k * BAY, (0, -1)), 0, W, TOP[k - 1], TOP[k]))
    for F, u0, u1, z0, z1 in cells:
        a, b = u0 + COL / 2 + .05, u1 - COL / 2 - .05; n = max(1, round((b - a) / MULL))
        for u in np.linspace(a, b, n + 1)[1:-1]:
            p = [F.P(u - .06, 0, -GL - .02), F.P(u + .06, 0, -GL - .02), F.P(u, 0, .05)]
            tri_prism(P['mullion'], [q[:2] for q in p], z0 + hb / 2, z1 - hb / 2)
        for s in (1, 2):                                                            # two storeys' transoms inside the cell
            zt = z0 + s * C / 3; c0, c1 = F.P(a, 0, -GL - .02), F.P(b, 0, -GL + .1)
            box(P['mullion'], min(c0[0], c1[0]), max(c0[0], c1[0]), min(c0[1], c1[1]), max(c0[1], c1[1]), zt - .17, zt + .17)
    # the plant room on the main roof
    box(P['plant'], 4.0, W - 4.0, 4 * BAY + 3, L - 4.0, T + .3, T + 3.4)


# ------------------------------------------------------------------ the crown
def crown(P):
    """The frame over the roof ([library] close up, [Domain], [garden]): in the planes of the east and west faces the chord
    from the top of the lowest step to the north corner, four cells over the roof, the posts (the columns, drawn by slab()),
    rungs a cell apart from the chord to the north corner and a diagonal in every cell under it, falling northward; across
    the north end, rungs between the masts and crossed diagonals; cross beams between the two planes at each post's rungs;
    the spires on the masts."""
    m = P['frame']; X_ = (1., 0, 0); Y_ = (0, 1., 0)
    for X in (0.0, W):
        beam(m, (X, 0, chord_z(0)), (X, L, chord_z(L)), X_, CHORD, CHORD)                          # the chord, one piece
        for j in (1, 2, 3):                                                                         # rungs
            z = T + j * C; y0 = (3 + j) * BAY
            beam(m, (X, y0, z), (X, L, z), X_, RUNG[0], RUNG[1])
        for k in (4, 5, 6):                                                                         # diagonals
            for j in range(1, k - 2):
                beam(m, (X, k * BAY, T + j * C), (X, (k + 1) * BAY, T + (j - 1) * C), X_, DIAG, DIAG)
    for j in range(1, 6):                                                                           # the north ladder
        beam(m, (0, L, T + j * C), (W, L, T + j * C), Y_, RUNG[0], RUNG[1])
        z0, z1 = T + (j - 1) * C, T + j * C
        beam(m, (0, L, z0), (W, L, z1), Y_, DIAG, DIAG); beam(m, (W, L, z0), (0, L, z1), Y_, DIAG, DIAG)
    for k in (4, 5, 6):                                                                             # cross beams
        for j in range(1, k - 2):
            beam(m, (0, k * BAY, T + j * C), (W, k * BAY, T + j * C), Y_, CROSS[0], CROSS[1])
    for X, tip in ((W, TIP_NE), (0, TIP_NW)):     # the spires: each 36 m from its foot, hidden in the mast, so the far form keeps it
        frustum(m, (X, L, tip - 36), (X, L, tip), .48, .08)
    for X, tip in ((W, TIP_NE), (0, TIP_NW)):
        box(P['beacon'], X - .25, X + .25, L - .25, L + .25, tip - 1.2, tip - .6)


# ------------------------------------------------------------------ the sign
FONT = {'D': ['1110', '1001', '1001', '1001', '1001', '1001', '1110'], 'e': ['0000', '0000', '0110', '1001', '1111', '1000', '0111'],
        'u': ['0000', '0000', '1001', '1001', '1001', '1001', '0111'], 't': ['0100', '0100', '1110', '0100', '0100', '0100', '0011'],
        's': ['0000', '0000', '0111', '1000', '0110', '0001', '1110'], 'c': ['0000', '0000', '0111', '1000', '1000', '1000', '0111'],
        'h': ['1000', '1000', '1110', '1001', '1001', '1001', '1001'], 'B': ['1110', '1001', '1001', '1110', '1001', '1001', '1110'],
        'a': ['0000', '0000', '0110', '0001', '0111', '1001', '0111'], 'n': ['0000', '0000', '1110', '1001', '1001', '1001', '1001'],
        'k': ['1000', '1000', '1001', '1010', '1100', '1010', '1001'], ' ': ['0000'] * 7}


def sign(P):
    """'Deutsche Bank' along the east face's top from bay 4 into bay 7, its letters 2.4 m tall standing on the roof's edge
    band, and the logo, a square 4.2 m across with a slash, at the end of it by the north-east corner ([library], [east],
    "Deutsche Bank Place"; lit at night)."""
    F = face(W + .45, 0, (1, 0)); px = 2.4 / 7; u = 3.9 * BAY; z0 = T + .45
    for ch in 'Deutsche Bank':
        g = FONT[ch]; cells = [rect(u + i * px, z0 + (6 - r) * px, u + (i + 1) * px, z0 + (7 - r) * px) for r in range(7) for i in range(4) if g[r][i] == '1']
        if cells: F.relief(P['sign'], union_all(cells).buffer(.01, join_style=2), .25, 0)
        u += 5 * px
    c, s, z = 6.62 * BAY, 4.2, T + .45                                                # the logo
    ring = rect(c - s / 2, z, c + s / 2, z + s).difference(rect(c - s / 2 + .45, z + .45, c + s / 2 - .45, z + s - .45))
    slash = Polygon([(c - 1.3, z + .6), (c - .7, z + .6), (c + 1.3, z + s - .6), (c + .7, z + s - .6)])
    F.relief(P['sign'], union_all([ring, slash]), .3, 0)


# ------------------------------------------------------------------ the core and the atrium
def core(P):
    """The core on Phillip Street, its top following the slab's steps: grey metal panels on its ends, with a joint every
    storey; dark glass on Phillip Street between grey ribs, with a grey band every storey. The atrium: glass between it and
    the slab, on the same steps."""
    x0, x1, y0, y1 = CORE; ax0, ax1, ay0, ay1 = ATRIUM; st = C / 3
    for k in range(NB):
        a, b = max(k * BAY, y0), min((k + 1) * BAY, y1)
        if b <= a: continue
        box(P['core'], x0, x1, a, b, ZB, TOP[k] + .6)
        box(P['roof'], x0 + .4, x1 - .4, a, b, TOP[k] + .6, TOP[k] + .9)
        a2 = max(a, ay0)
        if b > a2: box(P['atrium'], ax0, ax1 + .35, a2, b, Z0, TOP[k])
    for y, s in ((y0, -1), (y1, 1)):                                                  # panel joints on the ends, 0.1 m proud
        top = bay_top(y - s * .1); a, b = sorted((y - s * .05, y + s * .1))
        for z in np.arange(Z0 + st, top, st): box(P['joint'], x0 + .2, x1 - .2, a, b, z - .06, z + .06)
    # Phillip Street: the dark glass sheet, ribs a bay apart, storey bands in four runs
    for k in range(NB):
        a, b = max(k * BAY, y0), min((k + 1) * BAY, y1)
        if b <= a: continue
        box(P['cglass'], x0 - .12, x0 + .1, a + .3, b - .3, ZP - 6, TOP[k] - .4)
        for z in np.arange(ZP - 6 + st, TOP[k] - .5, st): box(P['core'], x0 - .2, x0 + .1, a + .3, b - .3, z - .15, z + .15)
    for y in np.arange(y0 + .3, y1, BAY / 2):
        box(P['core'], x0 - .4, x0 + .1, y - .3, y + .3, ZB, bay_top(y) + .6)
    box(P['core'], x0 - .4, x0 + .1, y1 - .6, y1, ZB, bay_top(y1 - .1) + .6)
    # the atrium's north and south ends: mullions on the glass
    for y in (ay0, ay1):
        top = bay_top(y - .1 if y == ay1 else y + .1); s = 1 if y == ay1 else -1
        for x in np.linspace(ax0, ax1, 4)[1:-1]: box(P['mullion'], x - .06, x + .06, y + s * .05 - .1, y + s * .05 + .1, Z0, top)


# ------------------------------------------------------------------ the plaza
def plaza(P):
    """The plaza under the slab ([Hunter], [plaza]): its floor, the columns' casings, glass walls along both sides inside the
    columns and across the south end, a slatted soffit between cross beams, and the raised pool down its middle."""
    box(P['paving'], 0, W, 0, L, ZB, Z0)
    for X in (0.0, W):
        for k in range(NB + 1):
            y = min(max(k * BAY, .8), L - .8); box(P['beam'], X - .8, X + .8, y - .8, y + .8, Z0 - .2, ZP)
    for x0, x1 in ((.85, 1.15), (W - 1.15, W - .85)):                                 # glass walls, the lobby (west) and shops (east)
        box(P['pglass'], x0, x1, .9, L - 3.0, Z0, ZP - .6)
        for y in np.arange(.9, L - 3.0, 1.5): box(P['mullion'], x0 - .08, x1 + .08, y - .05, y + .05, Z0, ZP - .6)
        for z in (Z0 + 3.9, Z0 + 7.6, Z0 + 11.2): box(P['mullion'], x0 - .08, x1 + .08, .9, L - 3.0, z - .08, z + .08)
    box(P['pglass'], 1.15, W - 1.15, .6, .9, Z0, ZP - .6)                             # the south end
    for x in np.arange(2.0, W - 1.5, 1.5): box(P['mullion'], x - .05, x + .05, .9, 1.0, Z0, ZP - .6)
    box(P['soffit'], .9, W - .9, .6, L, ZP - .6, ZP - .05)                            # the soffit, and its cross beams
    for y in np.arange(BAY / 2, L, BAY / 2): box(P['beam'], .9, W - .9, y - .3, y + .3, ZP - 1.4, ZP - .5)
    box(P['pool'], W / 2 - 1.7, W / 2 + 1.7, 12.0, 50.0, Z0, Z0 + .8)                 # the pool
    box(P['water'], W / 2 - 1.45, W / 2 + 1.45, 12.25, 49.75, Z0 + .8, Z0 + .85)


def deutsche_bank_place():
    p = Paint()
    P = dict(glass=p(GLASS_T, GLASS), silver=p(SILVER), frame=p(FRAME), mullion=p(MULLION), core=p(CORE_GREY), cglass=p(CORE_GLASS, GLASS),
             joint=p(JOINT), atrium=p(ATRIUM_GLASS, GLASS), roof=p(ROOF), plant=p(PLANT), soffit=p(SOFFIT, DARK), beam=p(BEAM),
             paving=p(PAVING), pglass=p(PGLASS, GLASS), pool=p(POOL), water=p(WATER), sign=p(SIGN, LIT), beacon=p(BEACON, LIT))
    slab(P); crown(P); sign(P); core(P); plaza(P)
    ox, oy = (float(v) for v in fwd(*ORIGIN)); t = math.radians(BEARING)
    ex, ey = np.array([math.cos(t), -math.sin(t)]), np.array([math.sin(t), math.cos(t)])
    out = []
    for name, kind, V, F, *rest in p.models('Deutsche Bank Place'):
        xy = V[:, :1] * ex + V[:, 1:2] * ey + (ox, oy)
        out.append((name, kind, np.column_stack([xy, V[:, 2]]), F, *rest))
    return out
