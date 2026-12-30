"""Federation Square, Melbourne (Lab Architecture Studio with Bates Smart, 2002): hand-built as painted pieces (cities/painted.py),
on its deck over the railway between Flinders Street and the Yarra.

The square's sandstone floor climbs six metres from Swanston Street to the buildings round it, and higher still behind a long wall whose
foot is a sunken bluestone court with a café in it; steps to sit on go down from the square into the court. Round the floor stand the zinc-clad West Shard; the two long wings of the
Alfred Deakin Building (ACMI and SBS) with a glazed slot between; the glass Atrium and, past the dark louvred Crossbar, the glass
theatre called the Edge; the Ian Potter Centre (NGV Australia) on the east; the Yarra Building; and the Transport Hotel by the bridge.
The folded walls are clad in triangles of zinc, perforated zinc and sandstone laid out in a pinwheel grid: a right triangle with sides
1 : 2 : root 5 divides into five of its own shape, and those into five more. `pinwheel` here makes that same grid, so the pattern
has the right rule and grain, but which triangle is stone, zinc or window is drawn by chance, thickened where photographs show it.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 806667, 805928, 805929, 816359, 812338 and 816815: every outline
    and the levels of roofs, m AHD.
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), good to 25 cm: the floor's height everywhere, by tools/dev/square_levels.py, and the
    lines and heights of the walls, the court's awning and the steps down to the river.
  Vicmap aerial imagery (State of Victoria), about 16 cm a pixel, turned to the frame: the roofs' folds, the Atrium's edges of glass,
    the dishes on the Crossbar, the bands of red stone in the floor and the umbrellas.
  Photographs on Wikimedia Commons: "Fed Square August 2007", "Federation Square Overview Melbourne", "Fed Square Melbourne west view
    20230219", "... north view 20230219", "ACMI aerial view (photo by Phoebe Powell)", "SBS building in Federation Square".

Structure 814434 in the 2023 survey, up to 27 m tall at the corner of Swanston and Flinders Streets, was the shed the Metro Tunnel's
builders worked under. It is gone, and Town Hall station's entrance stands there, open since 2025. The government's accounts call
it a light-filled canopy, mostly glass; no measured drawing or free photograph of it was found, so the pavilion here is an estimate of
its place and size, kept plain.
"""
import functools, json, math, os
import numpy as np
from shapely import contains_xy, constrained_delaunay_triangles, get_parts, transform, union_all
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import split
from geo import CELL
from cities.painted import Paint, LIT, DARK, GLASS
from cities.classical import Frame, gon

LON, LAT, AXIS = 144.96920, -37.81785, 340.0        # +a up toward Flinders Street, +b east along it
# linear light, as melbourne_station.py explains
ZINC, ZINC2, PERF, SAND, SAND2, ROOF, ROOF2 = '#4a555b', '#59656b', '#708488', '#b8906f', '#a57c5e', '#6b7072', '#5c6164'
PAVE, REDPAVE, BLUESTONE, GREEN, FRAME, LOUVRE = '#96796a', '#6e3a31', '#5b5f62', '#1f4f45', '#4c7f72', '#23272b'

SHARD = [(-58.1, 70.0), (-67.6, 68.1), (-64.9, 60.0), (-68.5, 48.5), (-61.6, 48.5), (-59.7, 58.8), (-57.8, 58.1)]
DEAKIN_W = [(-14.8, 33.5), (-14.8, 46.1), (-12.7, 51.8), (-13.4, 62.8), (-17.1, 72.2), (-40.2, 69.9), (-40.8, 67.9), (-40.7, 60.4), (-42.7, 52.5), (-41.3, 51.5), (-44.2, 41.0), (-45.3, 32.9), (-41.4, 16.8), (-25.8, 17.1), (-11.1, 16.0)]
DEAKIN_NW = [(-41.3, 51.5), (-34.7, 47.2), (-32.6, 57.5), (-32.7, 66.7), (-40.8, 67.9), (-40.7, 60.4), (-42.7, 52.5)]
DEAKIN_E = [(21.0, 29.1), (15.1, 28.2), (14.5, 40.1), (14.6, 55.5), (19.8, 58.9), (18.6, 70.4), (6.7, 68.7), (-8.3, 68.7), (-7.8, 53.6), (-6.2, 26.3), (-3.9, 13.1), (7.9, 12.9), (21.9, 15.9)]
SLOT = [(-14.9, 66), (-13.4, 62.8), (-12.7, 51.8), (-14.8, 46.1), (-14.8, 33.5), (-11.3, 19), (-5.2, 19), (-6.2, 26.3), (-7.8, 53.6), (-8.2, 66)]
ATRIUM = [(32.5, -5.0), (56, 5), (59, 19), (57.9, 55.7), (58.8, 72.0), (38.0, 73.2)]
CROSSBAR = [(3.8, -17.0), (9.3, -29.5), (11.3, -34.7), (17.3, -30), (17.3, -26.2), (60.1, -8.2), (56.5, 6.0)]
EDGE = [(13.1, -64.3), (31.0, -68.9), (45.0, -14.8), (17.3, -26.4), (17.4, -30.2), (14.1, -35.0)]
NGV = [(65.4, 75.7), (62.0, 68.2), (57.9, 55.7), (59, 19), (56.5, 6.0), (60.1, -8.2), (54.7, -19.3), (50.2, -31.3), (47.9, -42.7), (64.8, -48.2), (65.1, -43.7), (70.3, -47.7), (69.6, -51.5), (86.6, -56.5), (88.0, -51.6), (96.8, -16.5), (95.2, -15.3), (91.8, 7.7), (90.5, 5.2), (80.0, 5.1), (86.2, 18.6), (92.3, 29.8), (96.9, 42.2), (99.9, 55.6), (85.0, 60.8), (87.2, 66.4)]
YARRA = [(-36.8, -49.7), (-18.4, -49.7), (-18.7, -52.0), (-2.6, -58.0), (4.2, -58.2), (7.3, -48.8), (8.4, -48.7), (8.5, -40.5), (0.3, -36.7), (-1.5, -27.3), (-7.2, -28.1), (-16.2, -27.6), (-32.5, -28.4), (-34.2, -36.8)]
YARRA_TOP = [(0.3, -36.7), (-2.3, -35.5), (-5.3, -43.9), (-7.8, -44.0), (-7.9, -50.0), (8.4, -48.7), (8.5, -40.5)]
HOTEL_W = [(-89.1, -27.9), (-101.2, -26.3), (-101.8, -43.2), (-94.3, -45.8), (-79.7, -48.6), (-74.7, -47.8), (-74.6, -40.3), (-87.4, -37.9)]
HOTEL_TALL = [(-74.6, -40.3), (-74.7, -37.0), (-84.3, -17.2), (-90.7, -18.2), (-90.3, -20.7), (-87.4, -37.9)]
HOTEL_LOW = [(-100.9, -43.5), (-94.3, -45.8), (-80.6, -50.5), (-70.9, -49.3), (-72.4, -40.8), (-89, -30), (-89.7, -24.6), (-99.8, -20.6), (-106.5, -20.7), (-106.3, -37.4), (-107.5, -46.9), (-101.8, -48.4)]
DECK = [(-110, -20), (-107, -47), (-70, -51), (-66, -34), (-37, -50.5), (-19, -53), (-2.6, -58.5), (4.5, -58.5), (12.6, -65), (31.5, -69.4), (38, -44), (48, -43.2), (70, -52), (87, -57), (97.4, -17), (92.5, 8), (93, 29), (100.4, 56), (87.6, 67), (65, 76), (59, 72.4), (38, 73.6), (-17, 72.4), (-58, 70.4), (-68, 70.4), (-111, 70.4)]


# where the floor breaks: the ledge between the square and the sunken court, and the wall the terrace ends at, both from the north-west end
LEDGE = [(-88.5, 38.5), (-86.5, 33), (-83, 26), (-78.5, 18), (-73.5, 12.3)]
WALL = [(-67.6, 11.5), (-66.6, 18), (-65.6, 24), (-64.0, 31), (-63.0, 38), (-62.4, 44), (-61.9, 49.2)]
STAIRS = (-58.5, -50.5, -49.5, -42.5), (8.4, 13.8, -61, -36)                      # down to the river, in notches cut from the deck
STAIR_LEVELS = (8.5, 11.8), (6.9, 14.0)
BUILDINGS = SHARD, DEAKIN_W, DEAKIN_E, SLOT, ATRIUM, CROSSBAR, EDGE, NGV, YARRA, HOTEL_LOW, HOTEL_TALL


def stone():
    """The sandstone floor in plan: the square and the terrace behind the wall. The rest of the deck is bluestone."""
    return Polygon(LEDGE + WALL + [(-59, 58.5), (-41.2, 58.5), (-36, 72.4), (38, 73.6), (59, 72.4), (65, 76), (87.6, 67), (100.4, 56), (93, 29), (92.5, 8), (97.4, -17), (87, -57), (70, -52), (48, -43.2), (38, -44), (31.5, -69.4), (12.6, -65), (4.5, -58.5), (-2.6, -58.5), (-19, -53), (-37, -50.5), (-66, -50), (-71, -50.5), (-76, -36), (-84, -15), (-90, -4.5), (-94.5, 3), (-96.5, 10), (-93, 13.5), (-100, 24.5)])


def court(): return rect(-126, -50, -40, 84).difference(stone())


@functools.lru_cache(1)
def _floors():
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'melbourne_federation_square_levels.json')))
    return {k: (v['b0'], v['a0'], v['step'], np.array(v['dm']) / 10) for k, v in d.items()}


def _read(grid, b, a):
    b0, a0, s, h = grid; x, y = np.clip((np.asarray(b, 'f8') - b0) / s, 0, h.shape[1] - 1.001), np.clip((np.asarray(a, 'f8') - a0) / s, 0, h.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; return (h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v


def _plane(x, n):
    F = Frame(LON, LAT, AXIS); x, n = np.asarray(x) - F.O[0], np.asarray(n) - F.O[1]; return x * F.B[0] + n * F.B[1], x * F.A[0] + n * F.A[1]


def deck(): return Polygon(DECK).difference(union_all([rect(b0, a0 - 9, b1, a1) for b0, b1, a0, a1 in STAIRS]))


def floor(x, n):
    """The floor's height, m AHD, on the deck and down its two flights of stairs."""
    b, a = _plane(x, n); g, st = _floors(), stone(); h = np.where(contains_xy(st, b, a), _read(g['square'], b, a), _read(g['court'], b, a))
    for (b0, b1, a0, a1), (lo, hi) in zip(STAIRS, STAIR_LEVELS): h = np.where((b > b0) & (b < b1) & (a > a0) & (a < a1), lo + (hi - lo) * (a - a0) / (a1 - a0), h)
    return h


def under(x, n):
    """What the bake's ground is raised to: a hand's breadth under the lowest floor in reach of a node, since its facets are too
    large to follow the walls. It is never seen; people stand on `floor`."""
    x, n = np.asarray(x, 'f8'), np.asarray(n, 'f8'); d, h = deck(), np.full(np.shape(x), np.inf)
    for i in np.linspace(-CELL, CELL, 11):
        for j in np.linspace(-CELL, CELL, 11): b, a = _plane(x + i, n + j); h = np.where(contains_xy(d, b, a), np.minimum(h, floor(x + i, n + j)), h)
    return np.where(np.isfinite(h), h - .15, -99.)


def raised():
    """The city's RAISED (cities/__init__.py)."""
    F = Frame(LON, LAT, AXIS); q = union_all([deck()] + [rect(b0, a0, b1, a1) for b0, b1, a0, a1 in STAIRS]).buffer(.01); at = lambda c: F.O[:2] + F.B[:2] * c[:, :1] + F.A[:2] * c[:, 1:]
    return [(transform(q, at), under, floor)]


def pinwheel(s, u0, v0, n=6):
    """Conway's pinwheel tiling with triangles of sides s, 2s and root 5 s, over a right triangle whose square corner is at (u0, v0):
    (corners, the family of five it belongs to, and the family of five of those)."""
    k = s * math.sqrt(5) ** n; out = [(np.array([u0, v0]), np.array([u0 + 2 * k, v0]), np.array([u0, v0 + k]), 0, 0)]
    for _ in range(n):
        new = []
        for i, (o, a, b, fam, _g) in enumerate(out):               # the square corner, the long side's end, the short side's
            f = b + (a - b) / 5; p, q, r = (f + o) / 2, (f + a) / 2, (o + a) / 2
            new += [(*t, i, fam) for t in ((f, o, b), (p, r, o), (q, a, r), (f, q, p), (r, p, q))]
        out = new
    return out


class Chance:
    """Smooth noise on a wall, from 0 to 1, the same in every bake."""
    def __init__(s, seed, size): s.g, s.k = np.random.default_rng(seed).random((90, 14)), size
    def __call__(s, u, v):
        x, y = np.asarray(u, 'f8') / s.k % 89, np.clip(np.asarray(v, 'f8') / s.k, 0, 12.99); i, j = np.minimum(x.astype(int), 88), y.astype(int); a, b = x - i, y - j
        return (s.g[i, j] * (1 - a) + s.g[i + 1, j] * a) * (1 - b) + (s.g[i, j + 1] * (1 - a) + s.g[i + 1, j + 1] * a) * b


def federation_square():
    F = Frame(LON, LAT, AXIS); p = Paint(); zinc, zinc2, perf, sand, sand2, roof, roof2 = (p(c) for c in (ZINC, ZINC2, PERF, SAND, SAND2, ROOF, ROOF2))
    pane, green, frame, louvre, black = p('#1b2328', GLASS), p(GREEN, GLASS), p(FRAME), p(LOUVRE, DARK), p('#14171a', DARK)
    from cities.melbourne_com import prism
    def slab(m, poly, z0, top):
        """A solid on a plan in (b, a) whose top is the surface top(b, a)."""
        for q in get_parts(poly):
            if q.geom_type != 'Polygon' or q.area < .05: continue
            v, f = prism(q, 0.0, 1.0, True); _, at, to = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True); v = v[at]; f = to.reshape(-1)[f]
            z = np.where(v[:, 2] > .5, top(v[:, 0], v[:, 1]), z0); m.add(F.O + F.B * v[:, :1] + F.A * v[:, 1:2] + np.array([0, 0, 1.]) * z[:, None], f)
    def sides(ring):
        """(the wall along each side seen from outside, u starting at 0 on its left; its length; how far round the ring it starts)."""
        r = np.asarray(orient(Polygon(ring)).exterior.coords); s = 0.0
        for (b0, a0), (b1, a1) in zip(r, r[1:]):
            L = math.hypot(b1 - b0, a1 - a0)
            if L > .05: yield F.wall(b0, a0, math.degrees(math.atan2(a1 - a0, b0 - b1))), L, s, ((b0 + b1) / 2, (a0 + a1) / 2)
            s += L
    def clad(ring, z1, low, seed, stone=.55, glass=.0, fold=1.1, only=None, size=1.85, z0=8.0):
        """Folded walls of triangles from about the level `low` up to z1. stone and glass: the share of the wall that is sandstone and window;
        only(b, a): which sides to clad. What the triangles leave out shows the dark glass behind."""
        tiles = pinwheel(size, -3 - 7.3 * (seed % 5), z0 - 4); hills, hue, holes, edge = Chance(seed, 7.0), Chance(seed + 1, 6.0), Chance(seed + 2, 5.0), Chance(seed + 3, 4.0); rnd = np.random.default_rng(seed).random((len(tiles), 2))
        cen = np.array([(t[0] + t[1] + t[2]) / 3 for t in tiles]); fam = np.array([t[3] for t in tiles]); n = np.bincount(fam); fc = np.column_stack([np.bincount(fam, cen[:, i]) / n for i in (0, 1)])[fam]
        ncut = lambda c, share: np.quantile(c(fc[:, 0], fc[:, 1] - z0), 1 - share) if share > 0 else 9.0
        stony, holed = hue(fc[:, 0], fc[:, 1] - z0) > ncut(hue, stone), holes(fc[:, 0], fc[:, 1] - z0) > ncut(holes, glass)
        for W, L, s, (b, a) in sides(ring):
            if L < .8 or only and not only(b, a): continue
            sheet = rect(0, low - 3, L, z1); by = {}
            d = lambda u, v, L=L, s=s: .18 + fold * hills(u + s, v - z0) * np.clip(np.minimum(u, L - u) / 3.0, 0, 1)
            for i in np.nonzero((cen[:, 0] > s - 4) & (cen[:, 0] < s + L + 4) & (cen[:, 1] < z1 + 3) & (cen[:, 1] > low + 2.6 * edge(cen[:, 0], cen[:, 1] * 0) - 1.6))[0]:
                q = Polygon(np.array(tiles[i][:3]) - (s, 0)); q = q if sheet.contains(q) else q.intersection(sheet)
                if q.is_empty or q.geom_type != 'Polygon' or q.area < .05: continue
                if holed[i] and low + 1.5 < fc[i, 1] < z1 - 3.5:
                    if rnd[i, 1] < .5: by.setdefault(id(zinc), (zinc, []))[1].append(q.difference(q.buffer(-.13)))
                    continue
                m = (sand if rnd[i, 0] < .7 else sand2) if stony[i] else perf if rnd[fam[i] % len(rnd), 1] < .24 else zinc if rnd[i, 0] < .62 else zinc2
                by.setdefault(id(m), (m, []))[1].append(q)
            for m, qs in by.values():
                import shapely; W.relief(m, shapely.MultiPolygon([g for q in qs for g in get_parts(q) if g.geom_type == 'Polygon']), d, -.12)
    def glazed(ring, z0, z1, seed, only=None, size=3.7):
        """Glass walls hung on a frame of the same triangles, larger."""
        F.extrude(green, Polygon(ring), z0, z1); tiles = pinwheel(size, -5 - seed, z0 - 3, 5)
        for W, L, s, (b, a) in sides(ring):
            if L < 2 or only and not only(b, a): continue
            sheet = rect(0, z0 + 3.4, L, z1)
            for t in tiles:
                q = Polygon(np.array(t[:3]) - (s, 0)).intersection(sheet)
                if q.geom_type == 'Polygon' and q.area > .4: W.relief(frame, q.difference(q.buffer(-.1, join_style='mitre')), .3, -.05)
            for i in range(int(L / 4) + 1): W.box(frame, min(i * 4., L - .2), min(i * 4., L - .2) + .2, z0, z0 + 3.5, -.1, .25)
            W.box(roof2, 0, L, z1 - .5, z1 + .1, -.3, .5)
    def roofs(ring, z, seed, cuts, rise=1.1, inset=.35, m=(None, None)):
        """A zinc roof folded along the cuts, each piece tilted its own way, with a rim of skylight here and there."""
        rng = np.random.default_rng(seed); parts = [Polygon(ring).buffer(-inset, join_style='mitre')]
        for c in cuts: parts = [g for q in parts for g in get_parts(split(q, LineString(c))) if g.geom_type == 'Polygon']
        for i, q in enumerate(parts):
            t = rng.uniform(0, 2 * math.pi); g = np.array([math.cos(t), math.sin(t)]); c = np.asarray(q.exterior.coords) @ g; lo, span = c.min(), max(np.ptp(c), 1.)
            slab((roof, roof2)[i % 2], q, z - 1.5, lambda b, a, g=g, lo=lo, span=span: z - .3 + rise * (b * g[0] + a * g[1] - lo) / span)
    def body(ring, z0, z1, m=None): F.extrude(m or pane, Polygon(ring), z0, z1)

    # ---------------------------------------------------------------- the deck and the square's floor, climbing from Swanston Street
    grids, sandstone = _floors(), stone()
    def level(b, a): return np.where(contains_xy(sandstone, b, a), _read(grids['square'], b, a), _read(grids['court'], b, a))
    def lay(m, poly, which, off=0.0, thick=None):
        """The surveyed floor over a plan as one closed solid: down to 4 m, or thick."""
        b0, a0, st, h = grids[which]; tri = []
        for q in get_parts(poly):
            if q.geom_type != 'Polygon': continue
            x0, y0, x1, y1 = q.bounds
            for i in range(int((x0 - b0) // st), int((x1 - b0) // st) + 1):
                for j in range(int((y0 - a0) // st), int((y1 - a0) // st) + 1):
                    c = q.intersection(rect(b0 + i * st, a0 + j * st, b0 + (i + 1) * st, a0 + (j + 1) * st))
                    for g in get_parts(c):
                        if g.geom_type == 'Polygon' and g.area > .02: tri += [np.asarray(orient(t).exterior.coords)[:3, :2] for t in get_parts(constrained_delaunay_triangles(g))]
        v, f = np.unique(np.round(np.vstack(tri), 3), axis=0, return_inverse=True); f = f.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); has = {tuple(k) for k in e}; rim = np.array([k for k in e if (k[1], k[0]) not in has]); n = len(v)
        z = _read(grids[which], v[:, 0], v[:, 1]) + off; lo = z - thick if thick else np.full(n, 4.0); P = F.O + F.B * v[:, :1] + F.A * v[:, 1:]; up = np.array([0, 0, 1.])
        m.add(np.vstack([P + up * z[:, None], P + up * lo[:, None]]), np.vstack([f, f[:, ::-1] + n, np.column_stack([rim[:, 0] + n, rim[:, 1] + n, rim[:, 1]]), np.column_stack([rim[:, 0] + n, rim[:, 1], rim[:, 0]])]))
    def sheet(m, q, t=.08):
        """A pane or board through four corners (b, a, z), anticlockwise seen from above."""
        v = np.array([F.O + F.B * b + F.A * a + np.array([0, 0, z]) for b, a, z in q]); m.add(np.vstack([v, v - (0, 0, t)]), np.array([(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)] + [x for i in range(4) for j in [(i + 1) % 4] for x in ((4 + i, 4 + j, j), (4 + i, j, i))]))
    ground = deck(); hidden = union_all([Polygon(q).buffer(-.8) for q in BUILDINGS])
    lay(p(PAVE), ground.intersection(sandstone).difference(hidden), 'square'); lay(p(BLUESTONE), ground.difference(sandstone).difference(hidden), 'court')
    red = [[(-83.2, 4.6), (-75, 4.6), (-70.7, 3.6), (-72.9, 2.1), (-80.7, 2.1)], [(-81.4, .7), (-75, -2.1), (-65.7, -7.9), (-68.6, -9.3), (-73.6, -7.1), (-79.3, -4.3), (-82.5, -1.8)], [(-83.6, -2.9), (-81, -5), (-76.8, -11.1), (-78.2, -12.1), (-82.1, -8.2), (-84.6, -4.3)],
           [(-69.3, -2.1), (-59.3, -2.9), (-44.3, -3.2), (-43.6, -5.7), (-53.6, -7.5), (-60.7, -5.4), (-66.4, -4.6)], [(-59.3, 0), (-55.7, 5), (-52.9, 10), (-46.4, 5), (-43.6, 2.9), (-46.4, -1.1), (-53.6, -.7)]]            # traced from the aerial imagery
    # the seating: broad ledges across the slope between the street and the court, the paving red on every second one
    low, high = (lambda t: (-100 + 9.3 * t, 24.5 - 11.5 * t)), (lambda t: (-87 + 13.5 * t, 34 - 21.7 * t)); mix = lambda P, Q, t: (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t); pale = p('#cbb091')
    ledge = lambda c, w, h: lay(pale, LineString(c).buffer(w, cap_style='flat').intersection(sandstone), 'square', h, h + .3)
    for k in range(6):
        t, u = k / 6, (k + 1) / 6
        if k % 2 == 0: red += [[mix(low(t), high(t), .3), mix(low(u), high(u), .3), mix(low(u), high(u), .97), mix(low(t), high(t), .97)]]
        else: red += [[mix(low(t), high(t), .03), mix(low(u), high(u), .03), mix(low(u), high(u), .4), mix(low(t), high(t), .4)]]
        if k: ledge([mix(low(t), high(t), .02 if k % 2 else .3), mix(low(t), high(t), .7 if k % 2 else .97)], .25, .38)
    ragged = Chance(41, 2.6)                                                              # the bands' edges wander, as stones do
    for i, q in enumerate(red):
        q = Polygon(q)
        if i < 5: e = np.asarray(q.segmentize(1.5).exterior.coords)[:-1]; q = Polygon(e + np.column_stack([ragged(e[:, 0] + 150 + 40 * i, e[:, 1] * .3 + 16), ragged(e[:, 0] + 120, e[:, 1] * .3 + 14)]) * 1.2 - .6).buffer(0)
        lay(p(REDPAVE), q.intersection(sandstone), 'square', .06, .3)
    ledge(LEDGE[1:], .5, .1); ledge([(-100, 24.3), (-93.4, 14)], .3, .2); garden = Polygon([(-95.2, 9), (-94, 3), (-90, -3.6), (-88.6, -2.8), (-91.5, 4), (-90, 9.5)]); lay(p('#3c4a24', DARK), garden, 'square', .45, .8); lay(pale, garden.buffer(.3, join_style='mitre').difference(garden), 'square', .5, .9)
    # the wall the terrace ends at: solid at both ends, a glass rail between them, and the café behind glass under it
    crown = lambda b, a: np.interp(a, (11, 20, 40, 44, 49), (15.2, 15.9, 17.0, 17.1, 15.3)); line = LineString(WALL); part = lambda a0, a1, w, d=0.0: LineString([(np.interp(a, [q[1] for q in WALL], [q[0] for q in WALL]) - d, a) for a in np.linspace(a0, a1, 1 + max(1, round((a1 - a0) / 6)))]).buffer(w, cap_style='flat')
    for a0, a1, m, less in ((11.0, 21, pale, 0), (21, 37, pale, .75), (37, 44.2, pale, 0), (44.2, 49.6, p(SAND2), 0)): slab(m, part(a0, a1, .35), 9.0, lambda b, a, less=less: crown(b, a) - less)
    slab(p('#5b7f7c', GLASS), part(21, 37, .05), 13, lambda b, a: crown(b, a) - .05)
    slab(pane, part(22, 42.5, .1, .38), 9.5, lambda b, a: crown(b, a) - 2.6); slab(louvre, part(13.8, 19.5, .1, .38), 9.5, lambda b, a: 13.4 + 0 * b)
    for a in np.arange(23, 42.5, 2.4): b = float(np.interp(a, [q[1] for q in WALL], [q[0] for q in WALL])); F.block(frame, (b - .65, b - .4, a - .06, a + .06), 9.5, float(crown(b, a)) - 2.7); sheet(frame, [(b - 4.4, a - .07, 12.5), (b - .3, a - .07, 14.2), (b - .3, a + .07, 14.2), (b - 4.4, a + .07, 12.5)], .16)
    for a0, a1 in zip((22.6, 30, 36), (30, 36, 42)):
        b0, b1 = (float(np.interp(a, [q[1] for q in WALL], [q[0] for q in WALL])) for a in (a0, a1)); sheet(p('#4d7472', GLASS), [(b0 - 4.4, a0, 12.52), (b0 - .3, a0, 14.22), (b1 - .3, a1, 14.22), (b1 - 4.4, a1, 12.52)])
    for c in ([(-79.6, 37.6), (-75.6, 29.5), (-71.6, 22)], [(-79.6, 37.6), (-74.5, 39.6)]): q = LineString(c).buffer(.45, cap_style='square'); lay(p('#8f4a22'), q, 'court', .55, .8); lay(p('#39491f', DARK), q.buffer(-.1), 'court', 1.15, .7)
    [F.steps(p(c), *q, *z, n, 'S', 3) for c, q, z, n in zip((BLUESTONE, PAVE), STAIRS, STAIR_LEVELS, (12, 28))]; F.steps(p(BLUESTONE), -16, 0, 72.3, 76, 9.7, 10.7, 6, 'N', 7.5)
    for b0, b1, a0, a1, h in ((-47, -20, 12.5, 15.6, .9), (-49, -22, 10.8, 12.5, .45), (-8, 3, 4, 9, .6), (-14, -5, -16, -9, .6)): F.block(p(SAND), (b0, b1, a0, a1), 10, float(level((b0 + b1) / 2, (a0 + a1) / 2)) + h)
    # ---------------------------------------------------------------- the West Shard: folded zinc, slits for windows
    def slits(ring, z0, z1, seed, m=pane, every=26.0, big=1.0):
        rng = np.random.default_rng(seed)
        for W, L, s, _ in sides(ring):
            if L < 3: continue
            for i in range(int(L * (z1 - z0) / every)):
                w, h = rng.uniform(.8, 2.6) * big, rng.uniform(.3, .75) * big; u, v = rng.uniform(.4, max(.5, L - w - .4)), rng.uniform(z0 + 1, z1 - 1.5); W.relief(m, Polygon([(u, v), (u + min(w, L - u - .3), v + .15), (u + min(w, L - u - .3), v + h), (u + .2, v + h - .1)]), .07, -.1)
    def seams(ring, z0, z1, m, gap=2.2):
        for W, L, s, _ in sides(ring):
            for z in np.arange(z0 + gap, z1, gap): W.box(m, .02, L - .02, z, z + .1, -.05, .05)
    body(SHARD, 7.5, 32.2, zinc); slab(roof, Polygon(SHARD).buffer(-.2), 30, lambda b, a: 32.2 + .02 * (a - 48)); seams(SHARD, 11, 32, zinc2); slits(SHARD, 13, 31, 3)
    # ---------------------------------------------------------------- the Alfred Deakin Building, its glazed slot between two wings
    body(DEAKIN_W, 7.5, 31.6); clad(DEAKIN_W, 33.0, 17.8, 11, .26, .2); roofs(DEAKIN_W, 32.3, 5, ([(-60, 38), (0, 28)], [(-30, 80), (-26, 0)], [(-50, 55), (0, 50)]))
    body(DEAKIN_NW, 24, 36.6, zinc); seams(DEAKIN_NW, 24, 36.5, zinc2); slits(DEAKIN_NW, 28, 36, 8); slab(roof, Polygon(DEAKIN_NW).buffer(-.2), 36, lambda b, a: 36.7 + 0 * b); F.block(pane, (-38.4, -34.8, 54, 63), 36.5, 37.1)
    body(DEAKIN_E, 7.5, 31.6); clad(DEAKIN_E, 33.0, 18.2, 12, .34, .1); roofs(DEAKIN_E, 32.3, 6, ([(-20, 35), (30, 33)], [(-20, 52), (30, 56)], [(9, 0), (4, 80)]))
    glazed(SLOT, 8, 29.6, 2); slab(green, Polygon(SLOT), 29, lambda b, a: 30.4 + 0 * b)
    F.block(pane, (15, 21, 29.5, 56), 12, 22.5); F.block(roof2, (14.8, 21.4, 29.3, 56.3), 22.4, 22.8); F.block(p('#c9cdcf'), (19.5, 27.5, 38, 58), 14.9, 15.3); [F.block(louvre, (26.6, 26.9, y, y + .3), 10.5, 15.0) for y in (39, 45, 51, 57)]
    # ---------------------------------------------------------------- the Atrium, the Edge, and the Crossbar that ties them to the gallery
    glazed(ATRIUM, 9, 30.4, 7, lambda b, a: b < 45 or a > 70); roofs(ATRIUM, 31.6, 7, ([(30, 20), (62, 34)], [(30, 48), (62, 40)], [(48, -10), (48, 80)]), 1.6, 1.4)
    glazed(EDGE, 4.3, 27.6, 4); roofs(EDGE, 28.8, 8, ([(10, -45), (50, -35)], [(20, -80), (32, 0)]), 1.6, 1.6)
    body(CROSSBAR, 15.6, 34.4, louvre); body(Polygon(CROSSBAR).buffer(-1.6).exterior.coords, 8, 15.7)
    slate = p('#343a3f', DARK)
    for W, L, s, (b, a) in sides(CROSSBAR):
        for z in np.arange(16.4, 34.2, 1.15): W.box(slate, .05, L - .05, z, z + .22, -.05, .22)
        rng = np.random.default_rng(int(L * 10)); [W.box(pane, u, u + w, z, z + .75, 0, .16) for u, w, z in ((rng.uniform(.5, max(.6, L - 5)), rng.uniform(1.5, 4), 16.7 + 1.15 * rng.integers(0, 14)) for _ in range(int(L * .7)) if L > 8)]
        for u in np.arange(1.5, L - 1, 6.0): W.box(slate, u, u + .5, 8, 15.7, -.9, -.4)
    F.extrude(roof2, Polygon(CROSSBAR).buffer(-.5), 33.5, 34.0); F.extrude(louvre, Polygon(CROSSBAR).difference(Polygon(CROSSBAR).buffer(-.5)), 34.0, 35.2); F.block(roof, (17, 25, -24, -17), 33.5, 36.5)
    white = p('#c4c8ca')
    for b, a, r, h in ((49.5, 0.0, 2.5, 38), (34.5, -8.0, 1.9, 37), (27.0, -11.5, 2.9, 38.5), (48.0, -8.0, 1.5, 36.4)):
        F.block(slate, (b - .3, b + .3, a - .3, a + .3), 34, h - r * .3); e = F.wall(b, a, 330)                                               # a dish, tipped to the north
        for (r0, d0), (r1, d1) in (((r, .55 * r), (r * .7, .2 * r)), ((r * .7, .2 * r), (.12 * r, 0))):
            n = 12; t = np.arange(n) * 2 * math.pi / n; cy = lambda rr, d: np.column_stack([rr * np.cos(t), rr * np.sin(t) * .78 + d * .6, d - rr * np.sin(t) * .6]); A, B = cy(r0, d0), cy(r1, d1)
            V = np.vstack([e.P(q[:, 0], h + q[:, 1], q[:, 2]) for q in (A, B, A - (0, .1, .16), B - (0, .1, .16))]); i = np.arange(n); j = (i + 1) % n; k = lambda a, b, c: np.column_stack([a, b, c])
            white.add(V, np.vstack([k(i, j, n + j), k(i, n + j, n + i), k(2 * n + j, 2 * n + i, 3 * n + i), k(2 * n + j, 3 * n + i, 3 * n + j), k(j, i, 2 * n + i), k(j, 2 * n + i, 2 * n + j), k(n + i, n + j, 3 * n + j), k(n + i, 3 * n + j, 3 * n + i)]))
    # ---------------------------------------------------------------- the Ian Potter Centre: NGV Australia
    body(NGV, 3.5, 33.2, p('#2a3136', GLASS)); clad(NGV, 34.8, 12.6, 21, .46, .04, .8, lambda b, a: not (b < 60 and a > -9))
    roofs(NGV, 34.0, 9, ([(50, 4), (110, 0)], [(76, 90), (66, 0)], [(60, 30), (110, 44)], [(74, 4), (80, -70)], [(40, -22), (110, -30)], [(55, 60), (100, 52)]), 2.2)
    for q in ([(83, 30), (89, 31), (91, 52), (88, 52)], [(70, 38), (74, 55), (73, 56), (69, 39)], [(66, 45), (69, 52), (68, 53), (64.5, 46)], [(72, -30), (75, -10), (73.5, -10), (70.5, -30)], [(84, -42), (87, -22), (85.5, -22), (82.5, -42)]): slab(p('#8fa5a5', GLASS), Polygon(q), 33, lambda b, a: 36.0 + 0 * b)
    F.extrude(zinc, Polygon([(80.5, 5.2), (90.4, 5.2), (96.2, 8.2), (91.2, 21), (86.4, 18.6)]), 4, 30.6)
    # ---------------------------------------------------------------- the Yarra Building
    body(YARRA, 4.5, 27.2); clad(YARRA, 28.6, 17.2, 31, .3, .24, 1.3); roofs(YARRA, 28.0, 10, ([(-20, -70), (-15, -20)], [(-50, -40), (10, -44)]), 1.0)
    body(YARRA_TOP, 26, 33.3, zinc); slab(roof, Polygon(YARRA_TOP).buffer(-.2), 33, lambda b, a: 33.4 + .06 * (b + 8)); slits(YARRA_TOP, 28.5, 33, 14)
    F.block(roof2, (-37, -28.5, -26.8, -17.6), 17.0, 17.25); [F.block(louvre, (b, b + .2, a, a + .2), 12, 17.05) for b in (-36.8, -28.9) for a in (-26.6, -18)]
    # ---------------------------------------------------------------- the Transport Hotel by Princes Bridge
    body(HOTEL_LOW, 5, 15.6); F.extrude(roof2, Polygon(HOTEL_LOW).buffer(.4), 15.5, 16.0)
    for W, L, s, _ in sides(HOTEL_LOW): [W.box(slate, u, u + .15, 7, 15.6, -.05, .12) for u in np.arange(.2, L, 1.8)]
    body(HOTEL_W, 15.8, 24.6, louvre); slab(roof, Polygon(HOTEL_W).buffer(-.3), 24, lambda b, a: 24.8 + .05 * (b + 100))
    for W, L, s, _ in sides(HOTEL_W): [W.box(slate, .05, L - .05, z, z + .2, -.05, .15) for z in np.arange(16.6, 24.4, 1.1)]; W.box(pane, .6, L - .6, 18.8, 20.6, -.05, .2) if L > 6 else None
    body(HOTEL_TALL, 6, 28.6, zinc); seams(HOTEL_TALL, 11, 28.5, zinc2); slab(roof, Polygon(HOTEL_TALL).buffer(-.2), 28, lambda b, a: 28.8 - .03 * (a + 17)); slits(HOTEL_TALL, 13, 20, 16); plum = p('#4b3d42')
    for W, L, s, (b, a) in sides(HOTEL_TALL):
        if L < 6: continue
        if b > -84 and a > -30: W.box(black, L / 2 - 6, L / 2 + 6, 18.6, 25.6, -.1, .6); W.box(p('#5d7f9c', LIT), L / 2 - 5.7, L / 2 + 5.7, 18.9, 25.3, .5, .7)       # the big screen over the stage
        rng = np.random.default_rng(int(L * 7)); [W.box(plum, u, u + .8, z, z + h, -.05, .1) for u, z, h in ((u, rng.uniform(13, 18), rng.uniform(3, 9)) for u in np.arange(.8, L - 1, 1.5)) if not (b > -84 and a > -30)]
    slab(louvre, Polygon([(-84.1, -17.2), (-74.7, -37), (-68.4, -30.6), (-77.8, -15.9)]), 16.6, lambda b, a: 18.2 + 0 * b); [F.block(slate, (b - .2, b + .2, a - .2, a + .2), 10, 16.7) for b, a in ((-77.8, -17), (-73, -24), (-69.4, -30.4))]
    # ---------------------------------------------------------------- Town Hall station's entrance (an estimate), and the tram shelter on Swanston Street
    hall = [(-106, 49), (-88, 47), (-84, 58), (-90, 67), (-106, 66)]; lid = Polygon(hall).buffer(1.8, join_style='mitre'); F.extrude(p('#3c4d52', GLASS), Polygon(hall), 9.5, 15.0); slab(zinc2, lid, 14.9, lambda b, a: 15.8 + .06 * (b + 106)); F.extrude(p('#ffe9c4', LIT), Polygon(hall).buffer(.9), 14.75, 14.95)
    for W, L, s, _ in sides(hall): [W.box(slate, u, u + .16, 9.5, 14.8, -.1, .14) for u in np.arange(0, L, 2.4)]
    F.block(p('#cfe0e2', GLASS), (-124.6, -124.4, -27.5, 20.4), 10.2, 12.6); F.block(slate, (-125.2, -123.2, -27.7, 20.6), 12.6, 12.85)
    # ---------------------------------------------------------------- umbrellas, light masts and the wires of lamps over the square
    def brolly(b, a, r, m, h=2.7, n=8): z = float(level(b, a)); F.block(slate, (b - .06, b + .06, a - .06, a + .06), z, z + h); F.plan(m, gon(b, a, r, n), z + h - .1, z + h + .75, taper=.06, about=(b, a))
    dark, gold = p('#1f2125', DARK), p('#c8741a')
    for b, a in ((-50.5, 3), (-38.5, 4), (-28.5, 5), (-18, 6), (-4, 2.5), (-44, -7), (-33, -7), (-23, -7), (-50.5, -13)): brolly(b, a, 2.4, dark)
    for b, a in ((-76.5, 35.7), (-72.9, 34.4), (-74.2, 30.9), (-70.9, 29.7), (-71.8, 26.4)): z = float(level(b, a)); F.block(slate, (b - .06, b + .06, a - .06, a + .06), z, z + 2.6); F.plan(gold, gon(b, a, 2.5, 4), z + 2.3, z + 3.3, taper=.06, about=(b, a))
    mast, lamp = p('#5d6468'), p('#fff0cf', LIT); tops = [(-88, 14, 24.0), (-70, -8, 24.0), (-54, 12, 24.0)]
    for b, a, z in tops: F.plan(mast, gon(b, a, .22, 6), 9.8, z, taper=.6, about=(b, a)); [F.block(lamp, (b - .45, b + .45, a - .3, a + .3), z - k, z - k + .4) for k in (.3, 1.4, 2.5)]
    P = lambda b, a, z: F.O + F.B * b + F.A * a + np.array([0, 0, z])
    for (b0, a0, z0), (b1, a1, z1) in ((tops[0], (-43, 30, 30)), (tops[0], (-86, -20, 27)), (tops[1], (-34, -31, 27)), (tops[2], (-36, 17.5, 30)), (tops[2], (-10, -28, 27)), (tops[1], (6, -19, 31)), (tops[2], (6, -17, 31))):
        q = [(b0 + (b1 - b0) * t, a0 + (a1 - a0) * t, z0 + (z1 - z0) * t - 10 * t * (1 - t) * .8) for t in np.linspace(0, 1, 9)]
        for u, v in zip(q, q[1:]): mast.beam(P(*u), P(*v), np.array([0, 0, 1.]), .07, .07); F.block(lamp, (v[0] - .14, v[0] + .14, v[1] - .14, v[1] + .14), v[2] - .75, v[2] - .25)
    return p.models('Federation Square')
