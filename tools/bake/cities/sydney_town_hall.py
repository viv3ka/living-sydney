"""Sydney Town Hall, George Street (J. H. Willson, 1868-80, the vestibule, offices and clock tower; T. Sapsford, then J.
Hennessy and G. McRae, 1883-89, the Centennial Hall behind; the George Street portico and stair 1934): the most elaborate
Second Empire building in Australia, hand-built as painted pieces (cities/painted.py) in the shared sandstone palette
(cities/heritage.py). Town Hall House to the west and St Andrew's Cathedral to the south are not part of it.

What it is, from the outside. The first stage faces George Street (east): a front of two tall storeys over a basement,
46 m long, of round-arched windows between coupled columns and pilasters, a deep cornice and a balustrade; at each end a
square corner pavilion carrying a steep slate mansard with a dormer to each face, little domed turrets at its corners and
maroon iron cresting round its flat top. In the middle a projecting two-storey portico (1934): a loggia of paired columns
on each storey, a balcony between them, a pediment with the city's arms, attic blocks with urns either side; in front of it
the grand stair, flanked by sweeping walls, down to the forecourt. Behind the portico rises the clock tower, 55 m: a square
shaft with an arched window to each face, a belfry stage of three tall arches a face between clustered corner columns, a
narrower clock stage with a clock to each face under a curved head, urns at its corners, then a round open lantern of
columns and a scaled stone dome with a spike. The two side wings of the first stage run back 23 m along Druitt Street
(north) and the square (south), with slate mansards and dormers behind their balustrades, and end in a second pair of
mansard pavilions. Behind them all is the Centennial Hall: a great hall, its clerestory walls rising above flat-roofed
corridors either side, under a broad hipped slate roof (gabled with a pediment to the east), raised along the middle into a
dormered lantern; the north slope carries the solar array. Halfway along each side a pedimented entrance pavilion with
two-storey loggias, a double stair down to the street and a curved metal roof capped by a brick vent. The ground falls 5 m
from George Street to the west end along Druitt Street, so the basement shows more and more toward the west.

Sources
  OpenStreetMap (fetched 2026-12, through the editing API's map call, Overpass being overloaded): the footprint, way
    104948253, and the tower's parts 1577336299-1577336301 (its base 8.3 by 9.1 m). The model is built in the building's
    own frame (X toward George Street, bearing 96.6; Y toward Druitt Street), fitted to the footprint (its sides are
    square to within half a degree); the footprint's outline gives every wall line below (to about 0.5 m: it was traced
    from Bing imagery).
  NSW 5 m elevation model (bare earth, m AHD), sampled round the building: GROUND_N, GROUND_S, GROUND_E, GROUND_W.
  NSW orthophoto (NSW_Imagery, 2026, 15 px a metre): roof plan. Tall things lean north in it by about 0.055 m a metre of
    height (the lantern's top stands 3.2 m north of the tower's base); the plan below is corrected for that.
  City of Sydney, "Sydney Town Hall restoration" (cityofsydney.nsw.gov.au): the clock tower 55 m tall, the clock 2.5 m in
    diameter, 240 solar panels on the northern roof. The Museums of History NSW clock tower tour gives the same 55 m. The
    brief's 57 m is not borne out: 55 m is used, to the top of the spike above George Street.
  NSW State Heritage Register, Sydney Town Hall (SHR 01452; physical description): yellowblock sandstone walls, slate to the
    pitched roofs, corrugated steel to the curved pavilion roofs, membrane to the flats, four eastern pavilions, the hall's
    steel-girdered pitched roof, the oval glass dome over the vestibule under its 1990s protective roof.
  Photographs on Wikimedia Commons, named below by the tag in brackets: [front] "Sydney Town Hall from George Street"
    (square on, from across George Street), [front2] "Sydney Town Hall, 2022, 01" to "05" and "AUS Sydney, Central
    Business District, Sydney Town Hall 001", [se] "Sydney Town Hall (2)" and "Sydney Town Hall (1)" (the south-east
    pavilion from St Andrew's square), [ne] "Sydney Town Hall, George Street" and "Town Hall, Sydney" (from Druitt Street),
    [south] "Sydney Town Hall - Panorama", "Sydney Town Hall - Sydney, NSW (7849629416)" and "(7849630734)" (the south
    entrance pavilion and its stair), [aerial] "Sydney (AU), View from Sydney Tower, Town Hall -- 2019 -- 3161" (the great
    roof), [1900] "Town Hall, Sydney (3064651992)" and Kerry's "Druitt St" (the Druitt Street side and its stair).

What is measured and what is read off photographs
  Published: the tower's 55 m and the clock's 2.5 m. Footprint and ground: OpenStreetMap and the elevation model.
  Read off [front] (square on; scaled by the clock's 2.5 m on the tower, 14.8 px a metre there, and by the 17.7 m width of the
    portico in the footprint, 16.5 to 18 px a metre on the front), good to about half a metre to a metre: the tower's stages
    (shaft to 30.9 m above George Street, belfry to 37.9, clock stage to 43.8 with the clock's centre at 40.6, lantern
    46.5 to 49.5, dome to the ball at 52.9), the front's storeys (stair 2.6 m; first-floor entablature 9.6 to 10.2 m; main
    cornice 17.6 m; the pavilions' mansards from 18.8 to 22.9 m, cresting to 23.8 m), the portico's orders and pediment
    (20 m), the widths of pavilions (9 to 10 m), links and tower stages. The side pavilions' heights from [south] by their
    15.5 m width (loggia floor 3.9 m above the square, cornice 16.4 m, pediment 19.6 m, curved roof to about 22 m).
  Estimated, with nothing better than a judgement: the Centennial Hall's walls and roof (eaves 44.5 m AHD, a 27 degree
    pitch to a flat top at 48.5 m, the lantern to 51 m: low enough to be hidden from George Street, as the photographs show
    it is), the vestibule and chambers' roofs, the west end (seen in no photograph found), the north stair (rebuilt in the
    1970s; drawn like the south one).
Simplified: all carving (pediments' arms are a boss), the Corinthian capitals (flared blocks), the balustrades (a shadowed
panel between plinth and rail, balusters only on the portico's balcony), the rustication, the window joinery (a sheet of
glass behind each front, seen at the back of every opening's reveal), the cresting's tracery (posts and rails). The north
side's 1970s two-storey wing is left out.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import union_all
from geo import fwd
from cities.painted import Paint, Wall, PAINT, LIT, DARK, GLASS
from cities.plan import flight
from cities.heritage import STONE, STONE_LIGHT, STONE_DARK, SLATE, LEAD, WINDOW, DOOR
from cities.sydney_landmarks import wind_outward

# ---- where it stands. The frame's origin: the tower's centre (OSM 1577336301's centroid, moved 0.45 m north onto the
# footprint's line of symmetry), (lon, lat); X runs toward George Street at bearing 96.6, Y toward Druitt Street.
ORIGIN = (151.2065654, -33.8732467)
BEARING = 96.6
# footprint corners in that frame (OSM way 104948253): George Street front X = 4.5, |Y| <= 23.15 (151.2066425 -33.8730441,
# 151.2065849 -33.8734587); west end X = -84.5, |Y| <= 18.3 (151.2056809 -33.8729953, 151.2056355 -33.8733231)
# ground, m AHD (NSW 5 m elevation model): along Druitt Street (Y = 31) and the square to the south (Y = -31) by X
GROUND_N = [(-90, 16.88), (-75, 18.18), (-60, 19.07), (-45, 19.93), (-30, 20.76), (-15, 21.07), (0, 21.60), (15, 22.29)]
GROUND_S = [(-90, 18.17), (-75, 20.86), (-60, 21.54), (-45, 21.81), (-30, 22.28), (-15, 22.58), (0, 22.71), (15, 23.13)]
GROUND_E = 22.2                 # the forecourt at the foot of the George Street stair (X = 16: 21.3 to 22.2)
GROUND_W = 17.9                 # the lane at the west end (X = -90: 17.5 to 18.0)
Z0 = 22.2                       # George Street datum: heights read off [front] are above it
ZB = 14.6                       # every wall goes down to here, 2.8 m below the lowest ground (Druitt Street's west end)

# levels, m AHD: floor; ground-floor windows (sill, springing); entablature; pedestal band; first-floor windows; frieze,
# cornice's bed, cornice's top; parapet's top. A: the first stage (George Street and its side wings); B: the hall's wings.
LV = dict(A=dict(gf=24.8, w1=(25.8, 29.9), e1=(31.4, 32.4), s2=(32.4, 33.2), w2=(33.4, 36.9), corn=(38.0, 39.0, 39.8), par=40.8, ww=1.6, mould=True),
          B=dict(gf=25.6, w1=(26.4, 30.0), e1=(31.0, 31.8), s2=(31.8, 32.5), w2=(32.6, 36.1), corn=(37.0, 37.9, 38.6), par=39.6, ww=1.5, mould=False))
MANSARD = (41.0, 45.1, 46.2)    # corner pavilions: mansard's foot and top, cresting's top ([front]: 18.8, 22.9, 23.8 m above Z0)
# the tower (centre 0, 0): [front], scaled to the published 55 m; (half width, foot, top) of each stage
TOWER = dict(shaft=(4.7, 38.0, 52.6), shaft_corn=(5.0, 52.6, 53.3), belfry=(4.4, 53.3, 59.4), belfry_corn=(5.1, 59.4, 60.1),
             clock=(3.4, 60.1, 65.4), clock_corn=(3.8, 65.4, 66.0), clock_c=62.8, dial=1.25, lantern=(68.7, 71.1), dome=(71.7, 75.1), top=77.2)
HALL = dict(x=(-79.8, -19.5), y=(-10.2, 10.8), eaves=44.5, flat=48.5, pitch=27.0)   # the great hall's walls and roof (estimated)
TH_SLATE = '#56555f'            # the mansards' slate: bluer and more purple than heritage.SLATE ([front], [se])
CRESTING = '#7a2b34'            # the mansards' iron cresting and their band of red ornament, a deep maroon ([se], [front2])
STEEL = '#a2a6a1'               # the side pavilions' curved roofs: corrugated steel ([south]: #a1a5a0 in daylight)
FLAT = '#b8b7af'                # membrane flats and the corridor roofs, pale grey ([aerial])
BRICK = '#97583f'               # the brick vent boxes on the curved roofs ([south])
SOLAR = '#24313f'               # the photovoltaic array on the great roof's north slope ([aerial])
DIAL = '#f2eee0'                # the clock faces, lit from behind at night
HAND = '#1d1b19'                # the clock hands and the iron spike
GLASS_ROOF = '#9aa3a6'          # the vestibule's protective roof over its glass dome


def ground(X, Y):
    """Ground (m AHD) at a point in the building's frame."""
    n, s = np.interp(X, *zip(*GROUND_N)), np.interp(X, *zip(*GROUND_S)); t = np.clip((Y + 31) / 62, 0, 1)
    return float(s + (n - s) * t)


# ------------------------------------------------------------------ frames and solids
def lwall(X, Y, N):
    """A Wall in the building's frame standing at (X, Y) and facing N, its w metres AHD."""
    o = Wall.__new__(Wall); N = np.asarray(N, 'f8') / np.linalg.norm(N); o.O = np.array([X, Y, 0.0]); o.N = np.array([N[0], N[1], 0.]); o.U = np.array([-o.N[1], o.N[0], 0.]); return o


def edge_wall(a, b):
    """The Wall along the edge a -> b of a plan polygon drawn anticlockwise: u from 0 at a to L at b, facing out."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); L = float(np.hypot(*(b - a))); U = (b - a) / L
    return lwall(a[0], a[1], (U[1], -U[0])), L


PLAN = lwall(0, 0, (0, -1))     # (u, -d) is (X, Y): for prisms drawn in plan


def plan_prism(m, ring, z0, z1, taper=1.0):
    PLAN.prism(m, [(x, -y) for x, y in ring], z0, z1, taper)


def rbox(m, x0, x1, y0, y1, z0, z1): plan_prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def solid(m, v, f):
    v = np.asarray(v, 'f8'); m.add(v, wind_outward(v, np.asarray(f, 'i8').reshape(-1, 3)))


def stack(m, rings):
    """A closed solid through horizontal rings of 3D points (same count, corresponding), capped at both ends."""
    import mapbox_earcut as earcut
    R = [np.asarray(r, 'f8') for r in rings]; k = len(R[0]); V = np.concatenate(R); F = []
    a = np.arange(k); j = (a + 1) % k
    for i in range(len(R) - 1):
        F.append(np.column_stack([a + i * k, j + i * k, j + (i + 1) * k, a + i * k, j + (i + 1) * k, a + (i + 1) * k]).reshape(-1, 3))
    for i in (0, len(R) - 1):
        r = R[i]
        if np.ptp(r[:, 0]) * np.ptp(r[:, 1]) < 1e-6: continue
        F.append(earcut.triangulate_float64(r[:, :2], np.array([k], 'u4')).reshape(-1, 3) + i * k)
    F = np.concatenate(F); e = V[F]; ok = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) > 1e-9
    solid(m, V, F[ok])


def rect_ring(x0, x1, y0, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def hip(m, x0, x1, y0, y1, z0, z1, ix, iy=None, ends=(1, 1, 1, 1)):
    """A hipped roof (or a frustum) over a rectangle from z0 to z1, its top inset ix along X and iy along Y; ends (west,
    east, south, north) at 0 rise straight up as a gable instead."""
    iy = ix if iy is None else iy; w, e, s, n = ends
    stack(m, [rect_ring(x0, x1, y0, y1, z0), rect_ring(x0 + ix * w, x1 - ix * e, y0 + iy * s, y1 - iy * n, z1)])


def revolve(m, cx, cy, prof, n=12, a0=0.0):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the bottom up."""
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
    solid(m, V, F)


def sphere(m, cx, cy, zc, r, n=8, k=4):
    revolve(m, cx, cy, [(r * math.sin(a), zc - r * math.cos(a)) for a in np.linspace(0, np.pi, k + 1)], n)


def arched(u0, u1, w0, spring, k=6):
    c, r = (u0 + u1) / 2, (u1 - u0) / 2
    return Polygon([(u0, w0), (u1, w0)] + [(c + r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, np.pi, k + 1)])


def half_ring(c, spring, r0, r1, k=8):
    a = np.linspace(0, np.pi, k + 1)
    return Polygon([(c + r1 * math.cos(t), spring + r1 * math.sin(t)) for t in a] + [(c + r0 * math.cos(t), spring + r0 * math.sin(t)) for t in a[::-1]])


def column(m, W, u, d, w0, w1, r, n=6):
    """A round column standing before a wall at (u, d), from w0 to w1 AHD: a base, the shaft and a flared capital."""
    x, y, _ = W.P(u, 0, d)
    revolve(m, x, y, [(r + .13, w0), (r + .13, w0 + .35), (r, w0 + .35), (r, w1 - .45), (r + .2, w1 - .15), (r + .2, w1)], n, math.pi / n)


def urn(m, x, y, z, s=1.0):
    revolve(m, x, y, [(.28 * s, z), (.18 * s, z + .25 * s), (.42 * s, z + .6 * s), (.36 * s, z + .95 * s), (.16 * s, z + 1.1 * s), (.24 * s, z + 1.25 * s), (.06 * s, z + 1.7 * s)], 8)


# ------------------------------------------------------------------ fronts
DEPTH = 0.6                     # a front's thickness: the depth of every window's reveal
PLATE = (-0.85, -0.7)           # the glass sheet behind a front, clear of its back
CORE = 0.95                     # cores stand this far behind the fronts


def bays_for(kind, L):
    """The bays (u0, u1, treatment) of one straight front of the given kind and length."""
    if kind in ('pav', 'link', 'bay'): return [(0, L, 'pav' if kind == 'pav' else 'bay')]
    if kind == 'ret': return [(0, L, 'bay' if L > 2.3 else 'blank')]
    span = dict(wing=3.5, hwing=3.4, west=3.6).get(kind, 3.5); n = max(1, int(round(L / span)))
    e = np.linspace(0, L, n + 1); return [(e[i], e[i + 1], 'bay') for i in range(n)]


def front(C, W, L, kind, lv, columns=False, parapet=True):
    """One straight front from u = 0 to L: the wall with its windows cut, a rusticated basement proud of it, pilasters (or
    coupled columns at a pavilion's corners), arch mouldings and sills, the entablature, pedestal band, frieze, cornice and
    a balustraded parapet; the glass behind."""
    gf, w1, e1, s2, w2, corn, par, ww = (lv[k] for k in ('gf', 'w1', 'e1', 's2', 'w2', 'corn', 'par', 'ww'))
    holes, base_holes, edges = [], [], set()
    for u0, u1, k in bays_for(kind, L):
        c = (u0 + u1) / 2; gx, gy, _ = W.P(c, 0, 1.0); g = ground(gx, gy)
        if k == 'blank': continue
        w = ww * (1.3 if k == 'pav' else 1.0); w = min(w, u1 - u0 - 1.0)
        if w < .8: continue
        for sill, spring in (w1, w2):
            holes.append(arched(c - w / 2, c + w / 2, sill, spring, 5))
            if lv['mould']: W.relief(C['light'], half_ring(c, spring, w / 2, w / 2 + .28, 5), .14, -.1)       # the arch's moulding
            W.box(C['light'], c - w / 2 - .2, c + w / 2 + .2, sill - .22, sill, -.1, .16)                       # its sill
        if gf - g > 3.0:                                                                                     # basement windows
            base_holes.append(rect(c - .55, gf - 2.6, c + .55, gf - .5))
        if k == 'pav' and columns:                                                                           # coupled columns
            for uu in (u0 + .45, u0 + 1.15, u1 - .45, u1 - 1.15):
                column(C['light'], W, uu, .2, gf, e1[0], .3); column(C['light'], W, uu, .2, e1[1] + .05, corn[0], .27)
        else:
            for e in (u0, u1): edges.add(round(min(max(e, .35), L - .35), 2))
    for e in sorted(edges):                                                                                  # pilasters
        W.box(C['light'], e - .3, e + .3, gf, e1[0], -.1, .22); W.box(C['light'], e - .27, e + .27, s2[1], corn[0], -.1, .2)
    # the wall: basement (proud, darker) and the storeys above
    W.relief(C['dark'], rect(0, ZB, L, gf).difference(union_all(base_holes)) if base_holes else rect(0, ZB, L, gf), .14, -DEPTH)
    W.relief(C['stone'], rect(0, gf, L, corn[1]).difference(union_all(holes)) if holes else rect(0, gf, L, corn[1]), 0, -DEPTH)
    if base_holes: W.box(C['glass'], .3, L - .3, ZB, gf - .4, *PLATE) if L > 1.0 else None
    if holes and L > 1.6: W.box(C['glass'], .7, L - .7, gf - .3, corn[0] - .1, *PLATE)
    # bands, returned round the ends by their projection
    for w0_, w1_, d, col in ((gf - .3, gf + .15, .3, 'light'), (e1[0], e1[1], .38, 'light'), (s2[0], s2[1], .12, 'stone'),
                             (corn[0], corn[1], .16, 'stone'), (corn[1] - .05, corn[1] + .3, .42, 'light'), (corn[1] + .3, corn[2], .75, 'light')):
        W.box(C[col], -d, L + d, w0_, w1_, -DEPTH + .1, d)
    if parapet: balustrade(C, W, -.05, L + .05, corn[2], par, piers=[0, L] + sorted(edges))


def balustrade(C, W, u0, u1, w0, w1, piers=(), d=0.0, balusters=False):
    """A balustrade on a wall's top (its face at d): plinth, a shadowed panel where the balusters stand (or the balusters
    themselves), the rail, and piers."""
    W.box(C['light'], u0, u1, w0, w0 + .22, d - .55, d + .05)
    if balusters:
        W.box(C['dark'], u0, u1, w0 + .22, w1 - .2, d - .45, d - .3)
        for u in np.arange(u0 + .3, u1 - .15, .36): W.box(C['light'], u - .09, u + .09, w0 + .22, w1 - .2, d - .3, d - .1)
    else: W.box(C['dark'], u0, u1, w0 + .22, w1 - .2, d - .45, d - .25)
    W.box(C['light'], u0, u1, w1 - .2, w1, d - .58, d + .08)
    for p in piers:
        p = min(max(p, u0 + .3), u1 - .3); W.box(C['light'], p - .3, p + .3, w0, w1 + .06, d - .6, d + .1)


# ------------------------------------------------------------------ plan: the two sections, anticlockwise, each edge's kind
SEC_A = [((4.5, -23.15), 'pav'), ((4.5, -13.6), 'ret'), ((4.0, -13.6), 'link'), ((4.0, 13.6), 'ret'), ((4.5, 13.6), 'pav'),
         ((4.5, 23.15), 'pav'), ((-4.5, 23.15), 'ret'), ((-4.5, 21.35), 'wing'), ((-18.5, 21.35), 'ret'), ((-18.5, 23.3), 'pav'),
         ((-26.5, 23.3), None), ((-26.5, -23.3), 'pav'), ((-18.5, -23.3), 'ret'), ((-18.5, -21.35), 'wing'), ((-4.5, -21.35), 'ret'),
         ((-4.5, -23.15), 'pav')]
SEC_B = [((-26.5, -23.3), None), ((-26.5, 23.3), 'ret'), ((-26.5, 26.15), 'hwing'), ((-32.9, 26.15), 'ret'), ((-32.9, 27.95), 'hpav'),
         ((-48.4, 27.95), 'ret'), ((-48.4, 26.15), 'hwing'), ((-55.5, 26.15), 'ret'), ((-55.5, 22.6), 'hwing'), ((-62.8, 22.6), 'ret'),
         ((-62.8, 18.3), 'west'), ((-84.5, 18.3), 'west'), ((-84.5, -18.3), 'west'), ((-62.8, -18.3), 'ret'), ((-62.8, -22.6), 'hwing'),
         ((-55.5, -22.6), 'ret'), ((-55.5, -26.15), 'hwing'), ((-48.4, -26.15), 'ret'), ((-48.4, -27.95), 'hpav'), ((-32.9, -27.95), 'ret'),
         ((-32.9, -26.15), 'hwing'), ((-26.5, -26.15), 'ret')]
PAVS = dict(ne=(-4.5, 4.5, 13.6, 23.15), se=(-4.5, 4.5, -23.15, -13.6), nw=(-26.5, -18.5, 15.3, 23.3), sw=(-26.5, -18.5, -23.3, -15.3))
HPAV = (-48.4, -32.9)           # the hall's entrance pavilions, along X; they reach from |Y| = 16.4 to the front at 27.95


def section(C, ring, lv, special):
    """Every front of one section, its core and its flat roof."""
    pts = [p for p, k in ring]
    for i, (a, k) in enumerate(ring):
        b = pts[(i + 1) % len(pts)]
        if k is None: continue
        W, L = edge_wall(a, b)
        if k in special: special[k](C, W, L, lv); continue
        front(C, W, L, k, lv, columns=(k == 'pav'))
    return Polygon(pts)


def roof_flat(C, poly, lv, bridge=None, cuts=()):
    """A section's core, standing clear of its fronts' glass, and its flat roof. cuts: (plan rectangle, z0, z1), rooms open
    to the front (the loggias) where the core stops short below z1 and above z0 only."""
    core = poly.buffer(-CORE, join_style=2); slab = poly.buffer(-.5, join_style=2)
    if bridge is not None: core, slab = core.union(bridge), slab.union(bridge)
    top = lv['corn'][2]
    for r, z0, z1 in cuts:
        core = core.difference(r); k = r.intersection(poly.buffer(-CORE, join_style=2))
        for g in getattr(k, 'geoms', [k]): plan_prism(C['stone'], list(g.exterior.coords)[:-1], ZB + .5, z0); plan_prism(C['stone'], list(g.exterior.coords)[:-1], z1, top - .3)
    for g in getattr(core, 'geoms', [core]): plan_prism(C['stone'], list(g.exterior.coords)[:-1], ZB + .5, top - .3)
    for g in getattr(slab, 'geoms', [slab]): plan_prism(C['flat'], list(g.exterior.coords)[:-1], top - .3, top - .05)


# ------------------------------------------------------------------ the George Street front's portico and stair
def portico(C):
    """The 1934 portico ([front]): X 4.0 to 8.4, |Y| <= 8.85. Outer bays with arched windows between coupled corner columns
    and pilasters, a loggia in the middle on each storey with two pairs of columns, a balcony on the lower entablature,
    the upper entablature, the pediment (|Y| <= 6, apex 20 m above George Street) and attic blocks with urns; the stair."""
    A = LV['A']; gf = A['gf']; x0, x1, hw = 4.0, 8.4, 8.85
    W = lwall(x1, -hw, (1, 0))          # u = Y + hw: from the south end to the north
    def U(y): return y + hw
    holes = [rect(U(3.7), gf, U(-3.7), 31.3), rect(U(3.7), 33.3, U(-3.7), 37.9)]
    for s in (-1, 1):
        for sill, spring in ((25.9, 29.6), (33.6, 36.5)):
            c = U(s * 6.0); holes.append(arched(c - .75, c + .75, sill, spring, 6)); W.relief(C['light'], half_ring(c, spring, .75, 1.0, 6), .14, -.1)
    W.relief(C['stone'], rect(0, ZB, 2 * hw, 38.0).difference(union_all(holes)), 0, -DEPTH)
    W.box(C['glass'], .7, 2 * hw - .7, gf, 37.9, -.9, -.75)
    # the loggias: dark inside, doors at the back; columns in pairs at |Y| 1.3 to 2.5 and coupled at the corners
    rbox(C['recess'], x0 - .2, x1 - DEPTH - .05, -3.6, 3.6, gf, 31.3); rbox(C['recess'], x0 - .2, x1 - DEPTH - .05, -3.6, 3.6, 33.3, 37.9)
    for y in (-2.45, -1.35, 1.35, 2.45):
        column(C['light'], W, U(y), .1, gf, 31.4, .36); column(C['light'], W, U(y), .1, 32.6, 38.0, .32)
    for y in (-8.25, -7.55, 7.55, 8.25, -4.15, 4.15):
        column(C['light'], W, U(y), .25, gf, 31.4, .34); column(C['light'], W, U(y), .25, 32.6, 38.0, .3)
    # entablatures, balcony, upper entablature, cornice
    W.box(C['light'], -.4, 2 * hw + .4, 31.4, 32.5, -DEPTH, .55); W.box(C['stone'], -.5, 2 * hw + .5, 32.5, 32.75, -DEPTH, .75)
    balustrade(C, W, -.4, 2 * hw + .4, 32.75, 33.85, piers=[.3, U(3.7), U(-3.7), 2 * hw - .3], d=.7, balusters=True)
    W.box(C['stone'], -.4, 2 * hw + .4, 38.0, 39.0, -DEPTH, .45); W.box(C['light'], -.6, 2 * hw + .6, 39.0, 39.8, -DEPTH, .85)
    # the sides (|Y| = 8.85): one arched window a storey
    for s in (-1, 1):
        Ws, L = edge_wall((x1, hw), (x0, hw)) if s > 0 else edge_wall((x0, -hw), (x1, -hw))
        hs = [arched(L / 2 - .7, L / 2 + .7, 25.9, 29.6, 6), arched(L / 2 - .7, L / 2 + .7, 33.6, 36.5, 6)]
        Ws.relief(C['stone'], rect(0, ZB, L, 38.0).difference(union_all(hs)), 0, -DEPTH); Ws.box(C['glass'], .7, L - .7, gf, 37.9, -.9, -.75)
        for w0_, w1_, d in ((31.4, 32.5, .55), (38.0, 39.0, .45), (39.0, 39.8, .85)): Ws.box(C['light'], 0, L + d, w0_, w1_, -DEPTH, d)
        Ws.relief(C['dark'], rect(0, ZB, L, gf), .14, -DEPTH)
    W.relief(C['dark'], rect(0, ZB, 2 * hw, gf), .14, -DEPTH)
    rbox(C['stone'], x0 - .5, x1 - CORE, -hw + CORE, hw - CORE, ZB + .5, 39.5)
    # the pediment and the roof behind it, back to the tower; the attic blocks and their urns
    P = lwall(x1 + .2, 0, (1, 0))
    P.relief(C['stone'], Polygon([(-6.0, 39.8), (6.0, 39.8), (0, 42.0)]), 0, -(x1 + .2 - 4.6))
    P.relief(C['light'], Polygon([(-6.5, 39.75), (6.5, 39.75), (0, 42.25), (0, 42.25)]).difference(Polygon([(-5.7, 40.1), (5.7, 40.1), (0, 41.85)])), .35, -.2)
    P.box(C['light'], -.9, .9, 40.25, 41.3, 0, .3)                                                                  # the arms
    for s in (-1, 1):
        rbox(C['stone'], x0, x1, *sorted((s * 6.25, s * hw)), 39.8, 41.9); rbox(C['light'], x0 - .1, x1 + .15, *sorted((s * 6.1, s * (hw + .1))), 41.9, 42.3)
        for x in (x0 + .9, x1 - .6): urn(C['light'], x, s * 7.55, 42.3, 1.2)
    # the stair: fifteen steps from the forecourt (GROUND_E) up to the loggia's floor, between sweeping walls
    n = 15; rise = (gf - GROUND_E) / n; run = 3.8 / n
    flight(C['light'], (x1, -7.1), (0, 14.2), (-run, 0), ZB, gf, rise, n, landing=1, to=placed)
    for s in (-1, 1):                   # the flanking walls, sweeping down from the loggia to the forecourt (u runs east: -s)
        Ws = lwall(x1, s * 7.0, (0, s)); k = -s
        wall = Polygon([(0, ZB), (k * 4.1, ZB), (k * 4.1, GROUND_E + .9), (k * 2.4, GROUND_E + 1.5), (0, gf + 1.0)])
        cope = Polygon([(0, gf + 1.0), (k * 2.4, GROUND_E + 1.5), (k * 4.1, GROUND_E + .9), (k * 4.1, GROUND_E + 1.15), (k * 2.4, GROUND_E + 1.75), (0, gf + 1.25)])
        Ws.relief(C['stone'], wall, .8, 0); Ws.relief(C['light'], cope, .9, -.1)


# ------------------------------------------------------------------ pavilions' mansards
def mansard(C, x0, x1, y0, y1, z0=MANSARD[0], z1=MANSARD[1], turrets=True):
    """A pavilion's attic and slate mansard ([front], [se]): a bell-cast foot, steep sides, a flat top ringed by maroon
    cresting with spikes at its corners; a pedimented dormer to each face, little domed turrets at the corners."""
    A = LV['A']; top = A['corn'][2]
    i = .55; rbox(C['stone'], x0 + .3, x1 - .3, y0 + .3, y1 - .3, top - .45, z0)                                   # the attic
    for (a, b, c_, d_) in ((x0 + .2, x1 - .2, y0 + .2, y0 + .55), (x0 + .2, x1 - .2, y1 - .55, y1 - .2), (x0 + .2, x0 + .55, y0 + .2, y1 - .2), (x1 - .55, x1 - .2, y0 + .2, y1 - .2)):
        rbox(C['light'], a, b, c_, d_, top - .1, top + .5)
    ins = [(.25, z0), (.6, z0 + .35), (1.15, z0 + 2.4), (1.55, z1 - .15), (1.6, z1)]
    stack(C['mansard'], [rect_ring(x0 + q, x1 - q, y0 + q, y1 - q, z) for q, z in ins])
    rbox(C['lead'], x0 + 1.62, x1 - 1.62, y0 + 1.62, y1 - 1.62, z1 - .3, z1 + .15)                               # the flat top, lead
    for (a, b, c_, d_) in ((x0 + 1.45, x1 - 1.45, y0 + 1.45, y0 + 1.7), (x0 + 1.45, x1 - 1.45, y1 - 1.7, y1 - 1.45), (x0 + 1.45, x0 + 1.7, y0 + 1.7, y1 - 1.7), (x1 - 1.7, x1 - 1.45, y0 + 1.7, y1 - 1.7)):
        rbox(C['cresting'], a, b, c_, d_, z1 - .45, z1 + .1)                                                        # its band of red ornament
    # cresting: posts and rails round the top, spikes at the corners
    q = 1.75; xs, ys = (x0 + q, x1 - q), (y0 + q, y1 - q); zc = MANSARD[2] - MANSARD[1]
    for (ax, ay), (bx, by) in (((xs[0], ys[0]), (xs[1], ys[0])), ((xs[1], ys[0]), (xs[1], ys[1])), ((xs[1], ys[1]), (xs[0], ys[1])), ((xs[0], ys[1]), (xs[0], ys[0]))):
        L = math.hypot(bx - ax, by - ay); k = max(2, int(L / 1.1))
        for t in np.linspace(0, 1, k + 1)[:-1]:
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t; rbox(C['cresting'], px - .08, px + .08, py - .08, py + .08, z1 + .1, z1 + zc)
        for zz in (z1 + .35, z1 + zc - .15): C['cresting'].beam(np.array([ax, ay, zz]), np.array([bx, by, zz]), np.array([0, 0, 1.]), .16, .16)
    for px in xs:
        for py in ys: revolve(C['cresting'], px, py, [(.14, z1 + .1), (.14, z1 + zc + .2), (.05, z1 + zc + 1.0)], 4)
    # a dormer to each face: an arched window under a pediment, its cheeks in stone
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for N, half, o in (((1, 0), (y1 - y0) / 2, x1), ((-1, 0), (y1 - y0) / 2, x0), ((0, 1), (x1 - x0) / 2, y1), ((0, -1), (x1 - x0) / 2, y0)):
        Wd = lwall(cx + N[0] * ((x1 - x0) / 2), cy + N[1] * ((y1 - y0) / 2), N)
        Wd.box(C['light'], -1.0, 1.0, z0 + .4, z0 + 2.6, -1.6, -.45)
        Wd.relief(C['glass'], arched(-.55, .55, z0 + .7, z0 + 1.9, 5), -.3, -.5)
        Wd.relief(C['light'], Polygon([(-1.2, z0 + 2.6), (1.2, z0 + 2.6), (0, z0 + 3.35)]), -.3, -1.6)
    if turrets:
        for px in (x0 + .55, x1 - .55):
            for py in (y0 + .55, y1 - .55):
                revolve(C['light'], px, py, [(.68, top - .1), (.68, top + .9), (.55, top + 1.0), (.55, z0 + 2.0), (.72, z0 + 2.15), (.72, z0 + 2.4),
                                             (.6, z0 + 2.6), (.4, z0 + 3.05), (.15, z0 + 3.3), (.18, z0 + 3.55), (.08, z0 + 4.1)], 8)
                revolve(C['recess'], px, py, [(.58, top + 1.3), (.58, z0 + 1.8)], 8)   # the turret's open middle, in shadow


# ------------------------------------------------------------------ the clock tower
def tower(C):
    T = TOWER; m = C
    h, z0, z1 = T['shaft']
    plan_prism(C['stone'], [(-h, -h), (h, -h), (h, h), (-h, h)], z0, z1)
    for N in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        W = lwall(N[0] * h, N[1] * h, N)
        W.relief(C['glass'], arched(-.85, .85, 45.7, 51.0, 6), .05, -.2)                                         # the arched window
        W.relief(C['light'], half_ring(0, 51.0, .85, 1.25, 6), .2, -.1); W.box(C['light'], -1.25, 1.25, 51.0 - .25, 51.0, 0, .22)
        W.box(C['light'], -1.15, 1.15, 45.45, 45.7, 0, .25)
        for s in (-1, 1): W.box(C['light'], s * h - .5 - (.0 if s < 0 else 0), s * h + .5, z0, z1, -.4, .3)       # corner buttresses
        W.box(C['light'], -h - .3, h + .3, 46.8, 47.1, -.2, .12)
    h, z0, z1 = T['shaft_corn']; hip(C['light'], -h, h, -h, h, z0, z1, -.0)
    # the belfry: three tall arches a face between clustered corner columns, a dark chamber behind
    h, z0, z1 = T['belfry']; plan_prism(C['recess'], [(-h + .6, -h + .6), (h - .6, -h + .6), (h - .6, h - .6), (-h + .6, h - .6)], z0, z1)
    for N in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        W = lwall(N[0] * h, N[1] * h, N); ar = [arched(u - .5, u + .5, 54.3, 57.9, 5) for u in (-1.55, 0, 1.55)]
        W.relief(C['stone'], rect(-h, z0, h, z1).difference(union_all(ar)), 0, -.6)
        for u in (-1.55, 0, 1.55): W.relief(C['light'], half_ring(u, 57.9, .5, .7, 5), .12, -.1)
        for u in (-.78, .78): column(C['light'], W, u, -.05, 54.0, 58.0, .17, 6)
        for s in (-1, 1): column(C['light'], W, s * (h - .1), .1, z0, z1 - .1, .36, 8); column(C['light'], W, s * (h - .85), .05, z0, z1 - .1, .26, 6)
        W.box(C['light'], -h, h, 53.85, 54.3, 0, .15)
    h, z0, z1 = T['belfry_corn']; stack(C['light'], [rect_ring(-h + .5, h - .5, -h + .5, h - .5, z0), rect_ring(-h, h, -h, h, z0 + .45), rect_ring(-h, h, -h, h, z1)])
    # the clock stage: a clock to each face under a curved head
    h, z0, z1 = T['clock']; plan_prism(C['stone'], [(-h, -h), (h, -h), (h, h), (-h, h)], z0, z1)
    zc, r = T['clock_c'], T['dial']
    for N in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        W = lwall(N[0] * h, N[1] * h, N)
        W.relief(C['light'], Point(0, zc).buffer(r + .35, 6), .2, -.1)                                          # the dial's stone ring
        W.relief(C['dial'], Point(0, zc).buffer(r, 6), .34, .15)                                                # the dial, lit
        W.box(C['hand'], -.09, .09, zc - .1, zc + r * .82, .34, .5)                                             # minute hand at twelve
        W.relief(C['hand'], Polygon([(-.08, zc - .05), (.62, zc - .45), (.7, zc - .32), (0, zc + .08)]), .5, .34)   # hour hand
        W.relief(C['light'], half_ring(0, 64.1, 1.9, 2.35, 8), .25, -.1)                                       # the curved head
        for s in (-1, 1): W.box(C['light'], s * h - .45, s * h + .45, z0, z1, -.3, .25)
        W.box(C['light'], -h - .2, h + .2, z0, z0 + .5, -.3, .2)
    h, z0, z1 = T['clock_corn']; stack(C['light'], [rect_ring(-h + .4, h - .4, -h + .4, h - .4, z0), rect_ring(-h, h, -h, h, z0 + .35), rect_ring(-h, h, -h, h, z1)])
    for sx in (-1, 1):
        for sy in (-1, 1): urn(C['light'], sx * (h - .55), sy * (h - .55), z1, 1.15)
    # the lantern: pedestal, eight columns round a dark core, entablature; the scaled dome, ball and spike
    zl0, zl1 = T['lantern']; zd0, zd1 = T['dome']
    revolve(C['light'], 0, 0, [(2.45, z1), (2.45, z1 + .35), (2.15, z1 + .5), (2.1, zl0 - .4), (2.3, zl0 - .25), (2.3, zl0)], 16)
    revolve(C['recess'], 0, 0, [(1.35, zl0), (1.35, zl1)], 12)
    for k in range(8):
        t = 2 * math.pi * (k + .5) / 8; revolve(C['light'], 1.75 * math.cos(t), 1.75 * math.sin(t), [(.24, zl0), (.24, zl0 + .2), (.17, zl0 + .3), (.17, zl1 - .3), (.26, zl1)], 6)
    revolve(C['light'], 0, 0, [(1.95, zl1), (2.15, zl1 + .3), (2.15, zd0 - .1), (1.9, zd0)], 16)
    revolve(C['light'], 0, 0, [(1.75, zd0), (1.75, zd0 + .3), (1.68, zd0 + 1.0), (1.45, zd0 + 1.8), (1.05, zd0 + 2.5), (.55, zd0 + 3.0), (.25, zd1 - .1), (.18, zd1)], 16)
    sphere(C['light'], 0, 0, zd1 + .3, .32, 8, 4)
    revolve(C['hand'], 0, 0, [(.12, zd1 + .55), (.12, T['top'] - .6), (0, T['top'])], 6)


# ------------------------------------------------------------------ the first stage's roofs
def roofs_a(C):
    """[aerial] and the orthophoto: the front range's mansard either side of the tower, with a dormer to each link; the
    side wings' mansards with four dormers each; the Council Chamber's and Reception Room's hipped roofs; the vestibule's
    protective roof over its glass dome."""
    top = LV['A']['corn'][2]
    for s in (-1, 1):
        y0, y1 = sorted((s * 4.8, s * 13.5))
        stack(C['mansard'], [rect_ring(-5.5, 3.3, y0, y1, top - .1), rect_ring(-5.0, 2.1, y0, y1, 42.9), rect_ring(-4.6, 1.9, y0, y1, 43.1)])
        Wd = lwall(3.3, s * 11.25, (1, 0)); Wd.box(C['light'], -.9, .9, top + .2, top + 2.5, -1.4, -.5); Wd.relief(C['glass'], arched(-.5, .5, top + .55, top + 1.75, 5), -.35, -.55)
        Wd.relief(C['light'], Polygon([(-1.1, top + 2.5), (1.1, top + 2.5), (0, top + 3.2)]), -.35, -1.4)
        # the side wings: mansard rising from behind the balustrade, its dormers facing out
        ya, yb = sorted((s * 14.8, s * 20.4))
        stack(C['mansard'], [rect_ring(-18.5, -5.0, ya, yb, top - .1), rect_ring(-18.5, -5.0, ya + (0 if s > 0 else 1.1), yb - (1.1 if s > 0 else 0), 42.8)])
        for x in np.linspace(-16.6, -6.9, 4):
            Wd = lwall(x, s * 20.4, (0, s)); Wd.box(C['light'], -.8, .8, top + .1, top + 2.3, -1.3, -.35)
            Wd.relief(C['glass'], arched(-.45, .45, top + .4, top + 1.5, 5), -.25, -.45)
            Wd.relief(C['light'], half_ring(0, top + 2.15, .0, .85, 5).union(rect(-.85, top + 2.0, .85, top + 2.2)), -.25, -1.3)
        # the chambers' hipped roofs
        y0, y1 = sorted((s * 4.6, s * 14.8)); hip(C['slate'], -18.6, -5.6, y0, y1, top - .1, 44.6, 4.6, 4.4)
    hip(C['groof'], -18.0, -6.2, -4.6, 4.6, top - .1, 42.6, 3.0, 3.0)
    for name, (x0, x1, y0, y1) in PAVS.items(): mansard(C, x0, x1, y0, y1)


# ------------------------------------------------------------------ the Centennial Hall
def hpav(C, W, L, lv):
    """An entrance pavilion's front ([south]: the south one; the north one is drawn the same): a loggia on each storey
    behind two pairs of columns, coupled pilasters at the ends, arched doors at the back of the lower loggia, the upper one
    glazed; a pediment across the whole front; the double stair down to the street with an arched passage under its
    landing."""
    gf, e1, corn = lv['gf'], lv['e1'], lv['corn']; c = L / 2; g = ground(*W.P(c, 0, 4.0)[:2])
    holes = [rect(c - 5.8, gf, c + 5.8, e1[0]), rect(c - 5.8, e1[1] + .7, c + 5.8, corn[0])]
    W.relief(C['stone'], rect(0, gf, L, corn[1]).difference(union_all(holes)), 0, -DEPTH)
    W.relief(C['dark'], rect(0, ZB, L, gf), .14, -DEPTH)
    back = W.moved(d=-2.2)
    doors = union_all([arched(c + u - .8, c + u + .8, gf, gf + 3.0, 5) for u in (-3.4, 0, 3.4)])
    back.relief(C['stone'], rect(c - 6.0, gf, c + 6.0, e1[0]).difference(doors), 0, -.4); back.relief(C['door'], doors, -.2, -.35)
    back.box(C['glass'], c - 6.0, c + 6.0, e1[1] + .7, corn[0], -.2, 0)
    W.box(C['recess'], c - 6.0, c + 6.0, e1[0] - .02, corn[0] + .02, -2.25, -2.15) if False else None
    rbox_w = lambda d0, d1, w0, w1: W.box(C['stone'], c - 6.0, c + 6.0, w0, w1, d0, d1)
    rbox_w(-2.6, -DEPTH, e1[0], e1[1] + .7)                                                                    # the floor between
    for u in (-2.9, -2.1, 2.1, 2.9):
        column(C['light'], W, c + u, -.3, gf, e1[0], .33); column(C['light'], W, c + u, -.3, e1[1] + .7, corn[0], .3)
    for u in (.45, 1.15, L - 1.15, L - .45):
        W.box(C['light'], u - .3, u + .3, gf, e1[0], -.1, .25); W.box(C['light'], u - .28, u + .28, e1[1], corn[0], -.1, .23)
    for w0_, w1_, d in ((gf - .3, gf + .15, .3), (e1[0], e1[1], .4), (corn[0], corn[1], .16), (corn[1] - .05, corn[1] + .3, .42), (corn[1] + .3, corn[2], .75)):
        W.box(C['light'] if d > .2 else C['stone'], -d, L + d, w0_, w1_, -DEPTH + .1, d)
    balustrade(C, W, c - 5.9, c + 5.9, e1[1], e1[1] + 1.05, piers=[c - 5.9, c - 2.5, c + 2.5, c + 5.9], d=.35, balusters=True)
    W.relief(C['stone'], Polygon([(.2, corn[2]), (L - .2, corn[2]), (c, corn[2] + 3.0)]), -.1, -1.4)               # the pediment
    W.relief(C['light'], Polygon([(-.3, corn[2] - .05), (L + .3, corn[2] - .05), (c, corn[2] + 3.35)]).difference(Polygon([(.6, corn[2] + .3), (L - .6, corn[2] + .3), (c, corn[2] + 2.75)])), .55, -.2)
    W.box(C['light'], c - 1.2, c + 1.2, corn[2] + .5, corn[2] + 1.7, -.1, .2)
    # the stair: a landing before the loggia on a vaulted base, two flights down along the front to the street
    land = (c - 6.3, c + 6.3); out = 3.6
    W.box(C['light'], land[0], land[1], ZB, gf, 0, out); W.box(C['recess'], c - 1.6, c + 1.6, g, g + 2.6, out - .2, out + .05) if gf - g > 3.2 else None
    if gf - g > 3.2: W.relief(C['recess'], arched(c - 1.6, c + 1.6, g, g + 2.0, 5), out + .1, out - .05)
    balustrade(C, W, land[0], land[1], gf, gf + 1.05, piers=[land[0], c - 1.8, c + 1.8, land[1]], d=out, balusters=False)
    n = max(4, int((gf - g) / .17)); run = .32
    for s in (-1, 1):
        flight(C['light'], W.P(land[1] if s > 0 else land[0], 0, out), -W.N * 2.4, -s * run * W.U, ZB, gf, (gf - g) / n, n, to=placed)
        ue = (land[1] if s > 0 else land[0]) + s * n * run
        Wp = W
        Wp.relief(C['stone'], Polygon([(land[1] if s > 0 else land[0], gf + 1.0), (ue, g + 1.0), (ue, g), (land[1] if s > 0 else land[0], g)]) if s > 0 else
                  Polygon([(land[0], g), (ue, g), (ue, g + 1.0), (land[0], gf + 1.0)]), out + .3, out)


def hall(C):
    """The Centennial Hall: clerestory walls over the corridors' flat roofs, arched windows between pilasters, a cornice;
    the great roof (gabled east under a pediment, hipped west) to a flat top, the dormered lantern along it, two vents, the
    solar array on the north slope."""
    (x0, x1), (y0, y1), ze, zf = HALL['x'], HALL['y'], HALL['eaves'], HALL['flat']; base = LV['B']['corn'][2] - .3
    rbox(C['stone'], x0 + CORE, x1, y0 + CORE, y1 - CORE, base - .15, ze - .2)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        W, L = edge_wall(a, b); n = int(L / 6.0); us = (np.arange(n) + .5) * L / n
        holes = [arched(u - .9, u + .9, base + 1.3, ze - 2.6, 6) for u in us]
        W.relief(C["stone"], rect(0, base - .12, L, ze - .6).difference(union_all(holes)), 0, -DEPTH)
        W.box(C['glass'], .7, L - .7, base, ze - 1.0, *PLATE)
        for u in us: W.relief(C['light'], half_ring(u, ze - 2.6, .9, 1.15, 6), .12, -.1)
        for u in np.linspace(0, L, n + 1): u = min(max(u, .35), L - .35); W.box(C["light"], u - .35, u + .35, base - .12, ze - .6, -.1, .2)
        W.box(C['light'], -.5, L + .5, ze - .6, ze - .2, -DEPTH, .35); W.box(C['light'], -.7, L + .7, ze - .2, ze + .05, -DEPTH, .6)
    # the great roof: slate, the east end a gable
    run = (ze - zf) / -math.tan(math.radians(HALL['pitch']))
    hip(C['slate'], x0 - .2, x1, y0 - .2, y1 + .2, ze, zf, run, run, ends=(1, 0, 1, 1))
    # the east gable's pediment, standing over the first stage's roofs
    P = lwall(x1, (y0 + y1) / 2, (1, 0)); hw = (y1 - y0) / 2 + .2; ft = hw - run
    P.relief(C['stone'], Polygon([(-hw, ze - 5.0), (hw, ze - 5.0), (hw, ze), (ft, zf), (-ft, zf), (-hw, ze)]), .3, 0)
    P.relief(C['light'], Polygon([(-hw - .3, ze - .1), (-ft - .1, zf + .15), (ft + .1, zf + .15), (hw + .3, ze - .1), (hw + .3, ze + .35), (ft + .2, zf + .55), (-ft - .2, zf + .55), (-hw - .3, ze + .35)]), .55, 0)
    P.relief(C['light'], Point(0, ze + 1.3).buffer(.9, 6).difference(Point(0, ze + 1.3).buffer(.6, 6)), .45, .25)
    P.relief(C['recess'], Point(0, ze + 1.3).buffer(.6, 6), .3, .1)
    P.box(C['light'], -hw - .3, hw + .3, ze - .55, ze - .1, .2, .7)
    # the lantern along the top, with pedimented dormers and two arched ones a side; the two vents to the west
    ly0, ly1 = .5 - 2.8, .5 + 2.8; lx0, lx1 = -52.3, -28.3
    rbox(C['slate'], lx0, lx1, ly0, ly1, zf - .2, zf + 1.6); hip(C['slate'], lx0 - .2, lx1 + .2, ly0 - .2, ly1 + .2, zf + 1.6, zf + 2.6, 2.0, 2.0)
    for s, yy in ((-1, ly0), (1, ly1)):
        for x, k in ((-49.8, 'p'), (-45.3, 'a'), (-40.3, 'p'), (-35.3, 'a'), (-30.8, 'p')):
            Wd = lwall(x, yy, (0, s))
            if k == 'p': Wd.box(C['light'], -.9, .9, zf - .1, zf + 1.6, -.4, .35); Wd.relief(C['light'], Polygon([(-1.05, zf + 1.6), (1.05, zf + 1.6), (0, zf + 2.4)]), .4, -.4)
            else: Wd.relief(C['light'], arched(-.8, .8, zf - .1, zf + 1.3, 6), .35, -.4)
            Wd.relief(C['recess'], arched(-.45, .45, zf + .2, zf + .95, 4) if k == 'p' else arched(-.5, .5, zf + .2, zf + 1.1, 4), .5, .2)
    for x in (-69.5, -58.5): hip(C['slate'], x - 1.0, x + 1.0, -.5, 1.5, zf - .2, zf + 1.3, .85, .85)
    # the solar array on the north slope: two fields of panels laid 0.15 m proud of the slate
    t = math.radians(HALL['pitch']); n = np.array([0, math.sin(t), math.cos(t)])
    for xa, xb in ((-70.5, -54.0), (-50.5, -22.0)):
        for f0, f1 in ((.12, .47), (.53, .88)):
            ya, yb = y1 + .2 - run * f1, y1 + .2 - run * f0; za, zb = ze + (zf - ze) * f1, ze + (zf - ze) * f0
            lo = [np.array(p) for p in ((xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb))]
            ring0 = [p + n * .02 for p in lo]; ring1 = [p + n * .2 for p in lo]
            stack(C['solar'], [ring0, ring1])


def hall_pavilion_roofs(C):
    """The entrance pavilions' curved roofs of corrugated steel ([south], [aerial]): a cushion dome over each, rising from
    behind the pediment to a brick vent box."""
    (xa, xb), top = HPAV, LV['B']['corn'][2]
    for s in (-1, 1):
        y0, y1 = sorted((s * 16.4, s * 27.45)); rings = []
        for a in np.linspace(0, np.pi / 2, 7):
            q = 4.6 * (1 - math.cos(a)) + .3; z = top - .1 + 5.0 * math.sin(a)
            rings.append(rect_ring(xa + .5 + q, xb - .5 - q, y0 + q * .62, y1 - q * .62, z))
        stack(C['steel'], rings)
        cy = (y0 + y1) / 2; rbox(C['brick'], -41.4, -39.9, cy - .75, cy + .75, top + 4.6, top + 6.0); rbox(C['light'], -41.6, -39.7, cy - .95, cy + .95, top + 6.0, top + 6.25)


# ------------------------------------------------------------------ the whole
def town_hall():
    p = Paint()
    C = dict(stone=p(STONE), light=p(STONE_LIGHT), dark=p(STONE_DARK), glass=p(WINDOW, GLASS), recess=p(DOOR, DARK), door=p('#2e2219', DARK),
             mansard=p(TH_SLATE), slate=p(SLATE), cresting=p(CRESTING), steel=p(STEEL), flat=p(FLAT), brick=p(BRICK), solar=p(SOLAR),
             dial=p(DIAL, LIT), hand=p(HAND), groof=p(GLASS_ROOF), lead=p(LEAD))
    pa = section(C, SEC_A, LV['A'], {})
    pb = section(C, SEC_B, LV['B'], {'hpav': hpav})
    bridge = rect(-27.6, -22.3, -25.4, 22.3)
    lb = LV['B']; cx = sum(HPAV) / 2
    loggias = [(rect(cx - 6.0, s * 25.6, cx + 6.0, s * 27.1) if s > 0 else rect(cx - 6.0, -27.1, cx + 6.0, -25.6), lb['gf'], lb['corn'][0]) for s in (1, -1)]
    roof_flat(C, pa, LV['A']); roof_flat(C, pb, lb, bridge, loggias)
    portico(C); tower(C); roofs_a(C); hall(C); hall_pavilion_roofs(C)
    return place(p.models('Sydney Town Hall'))


def placed(q): return place([(0, 0, np.column_stack([q, q[:, 0] * 0]), 0, 0, 0, 0)])[0][2][:, :2]          # `place` for (X, Y) points


def place(pieces):
    """From the building's frame to the city's: turned to its bearing and moved onto its origin."""
    ox, on = (float(v) for v in fwd(*ORIGIN)); a = math.radians(BEARING - 90); c, s = math.cos(a), math.sin(a)
    out = []
    for name, kind, V, F, style, tint, col in pieces:
        X, Y = V[:, 0], V[:, 1]
        out.append((name, kind, np.column_stack([ox + X * c + Y * s, on - X * s + Y * c, V[:, 2]]), F, style, tint, col))
    return out
