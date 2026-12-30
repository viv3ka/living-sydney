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
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 806667, 805928, 805929, 816359, 812338 and 816815: which
    building stands where. 809180 and 818825: Zinc and the terrace east of Russell Street. OpenStreetMap (ODbL): Russell Street's lanes, the stairs by the river and Zinc's outline.
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), good to 25 cm: the floor's height everywhere, by tools/dev/square_levels.py, and the
    lines and heights of the walls, the court's awning and the steps down to the river; and, by tools/dev/square_roofs.py, each building's
    outline and the folds of its roof (the outlines below only say which building is which).
  Vicmap aerial imagery (State of Victoria), about 16 cm a pixel, turned to the frame: the Atrium's edges of glass, the bands of red stone in the floor and the umbrellas.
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
DECK = [(-110, -20), (-107, -47), (-70, -51), (-60, -50), (-58.6, -40), (-50.4, -40), (-50.2, -47.5), (-37, -50.5), (-19, -53), (-2.6, -58.5), (4.5, -58.5), (12.6, -65), (31.5, -69.4), (36.2, -52.4), (50, -52.4), (56.5, -55), (58, -59), (64, -60.3), (74, -61), (80, -62.3),
        (86, -64.3), (91.8, -65.5), (93.5, -68.4), (101, -68.4), (101.6, -71), (122, -71), (144, -71.5), (151, -73), (196, -75.8), (213, -79), (222, -82), (259.5, -81.5), (259.5, -65), (242.7, -63), (242.7, -39.8), (121, -39.5), (119.8, -36.5), (116.4, -21), (115.7, -14), (115.7, 80), (65, 80),
        (65, 76), (59, 72.4), (38, 73.6), (-17, 72.4), (-58, 70.4), (-68, 70.4), (-111, 70.4)]


# where the floor breaks: the ledge between the square and the sunken court, and the wall the terrace ends at, both from the north-west end
LEDGE = [(-88.5, 38.5), (-86.5, 33), (-83, 26), (-78.5, 18), (-73.5, 12.3)]
WALL = [(-67.6, 11.5), (-66.6, 18), (-65.6, 24), (-64.0, 31), (-63.0, 38), (-62.4, 44), (-61.9, 49.2)]
STAIRS = (-58.5, -50.5, -49, -40), (8.4, 13.8, -61, -32.5)                      # down to the river, in notches cut from the deck
FLIGHTS = [(-49, 8.4), (-42, 11.8), (-40, 12.0)], [(-61, 6.7), (-60, 6.7), (-52.5, 9.2), (-47, 9.3), (-40.4, 12.6), (-36, 12.6), (-32.5, 14.2)]   # and their level along a: flights and landings
PASSAGE = [(35, -53), (49, -53), (50.5, -30), (54, -19.5), (46, -17), (38, -42)]          # between the Edge and the gallery, level with the promenade
RAMPS = [((47.5, -52.2), (48.2, -59.5), 4.0, 12.6, 8.8), ((256, -65), (257, -46.5), 5.0, 13.4, 5.0), ((89.4, -64.6), (90, -70), 3.0, 12.5, 9.4), ((88.2, -70.8), (99.8, -70.9), 4.6, 9.4, 9.4), ((99.2, -72), (104.4, -77.4), 2.6, 9.4, 4.5)]   # stairs outside the deck, and the ramp at the terrace's far end: top, foot, width, levels
RUSSELL = [(106, 80), (106, -16), (110.8, -34), (115.5, -45), (117, -49), (117, -54), (114, -60), (109, -62), (105, -62), (101, -60), (97, -57), (96, -51), (97, -45), (101, -33), (106, -16)]   # the street, and the loop it turns in
LANES = [(116, -47), (155, -47), (236, -46), (239, -48), (240, -50.8)], [(155, -47), (146, -50), (125, -51), (117, -54)], [(151, -46), (151, -60), (155, -63), (256, -72), (256, -65)], [(240, -50), (239, -70)]
FUNCTION = [(87, -63), (85, -72), (96, -71), (95, -79), (94, -87), (87, -86), (82, -85), (74, -82), (67, -80), (64, -79), (61, -78), (50, -75), (52, -57), (60, -58), (60, -59)]   # Zinc, the function centre under the promenade: its roof is a terrace
AROUND = [(-132.7, 18.2, 10.2), (-114, -21.9, 10.6), (-124.7, -51.2, 10.1), (-92.6, 36.9, 9.9), (-95.3, -61.9, 9.9), (-65.9, -72.6, 8.7), (-55.3, -43.2, 8.3), (-25.9, -53.9, 8.3), (-36.6, -83.3, 6.5), (3.5, -64.6, 6.5), (-7.2, -94, 5.3),
          (32.8, -75.3, 5.8), (43.5, -45.9, 9.4), (72.9, -56.6, 8.5), (115.6, 60.8, 9.6)]   # nodes of the bake's ground that lie well under the survey, by Swanston Street and on the river's bank: (b, a, m AHD)
PASSAGE_ROOF = [(20, 16.5), (24, 14), (22, 8), (20.5, 1), (22, -5), (26, -8), (32.5, -4), (34, 34.5), (22.5, 34.5), (22.6, 25)]
OLD = dict(SHARD=SHARD, DEAKIN_W=DEAKIN_W, DEAKIN_NW=DEAKIN_NW, DEAKIN_E=DEAKIN_E, SLOT=SLOT, ATRIUM=ATRIUM, CROSSBAR=CROSSBAR, EDGE=EDGE, NGV=NGV, YARRA=YARRA, YARRA_TOP=YARRA_TOP, HOTEL_W=HOTEL_W, HOTEL_TALL=HOTEL_TALL, PASSAGE_ROOF=PASSAGE_ROOF)
BUILDINGS = SHARD, DEAKIN_W, DEAKIN_E, SLOT, ATRIUM, CROSSBAR, EDGE, NGV, YARRA, HOTEL_LOW, HOTEL_TALL


@functools.lru_cache(None)
def stone():
    """The sandstone floor in plan: the square and the terrace behind the wall. The rest of the deck is bluestone."""
    return Polygon(LEDGE + WALL + [(-59, 58.5), (-41.2, 58.5), (-36, 72.4), (38, 73.6), (59, 72.4), (65, 76), (87.6, 67), (100.4, 56), (93, 29), (92.5, 8), (97.4, -17), (87, -57), (70, -52), (48, -43.2), (38, -44), (31.5, -69.4), (12.6, -65), (4.5, -58.5), (-2.6, -58.5), (-19, -53), (-37, -50.5), (-66, -50), (-71, -50.5), (-76, -36), (-84, -15), (-90, -4.5), (-94.5, 3), (-96.5, 10), (-93, 13.5), (-100, 24.5)]).difference(Polygon(PASSAGE))


@functools.lru_cache(None)
def street():
    """The deck east and south of the square: the promenade by the river, Russell Street and the terrace beyond it."""
    return Polygon(DECK).difference(union_all([stone(), rect(-130, -90, 30, 90)])).buffer(-.02).buffer(.02, join_style='mitre')


def court(): return rect(-126, -50, -40, 84).difference(stone())


@functools.lru_cache(1)
def _floors():
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'melbourne_federation_square_levels.json')))
    return {k: (v['b0'], v['a0'], v['step'], np.array(v['dm']) / 10) for k, v in d.items()}


@functools.lru_cache(None)
def _roofs(): return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'melbourne_federation_square_roofs.json')))


def _read(grid, b, a):
    b0, a0, s, h = grid; x, y = np.clip((np.asarray(b, 'f8') - b0) / s, 0, h.shape[1] - 1.001), np.clip((np.asarray(a, 'f8') - a0) / s, 0, h.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; return (h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v


def _plane(x, n):
    F = Frame(LON, LAT, AXIS); x, n = np.asarray(x) - F.O[0], np.asarray(n) - F.O[1]; return x * F.B[0] + n * F.B[1], x * F.A[0] + n * F.A[1]


@functools.lru_cache(None)
def _edge(): return Polygon(DECK)


@functools.lru_cache(None)
def deck(): return Polygon(DECK).difference(union_all([rect(b0, a0 - 9, b1, a1) for b0, b1, a0, a1 in STAIRS]))


def floor(x, n):
    """The floor's height, m AHD, on the deck and down its two flights of stairs."""
    b, a = _plane(x, n); g, st, dk = _floors(), stone(), _edge(); h = np.where(contains_xy(st, b, a), _read(g['square'], b, a), np.where(b > 30, _read(g['street'], b, a), _read(g['court'], b, a)))
    for (b0, b1, a0, a1), q in zip(STAIRS, FLIGHTS): h = np.where((b > b0) & (b < b1) & (a > a0) & (a < a1), np.interp(a, *zip(*q)), h)
    for (b0, a0), (b1, a1), w, hi, lo in RAMPS:
        d = (b1 - b0, a1 - a0); L2 = d[0] ** 2 + d[1] ** 2; t = ((b - b0) * d[0] + (a - a0) * d[1]) / L2; off = abs((b - b0) * d[1] - (a - a0) * d[0]) / math.sqrt(L2)
        h = np.where((t >= 0) & (t <= 1) & (off <= w / 2) & ~contains_xy(dk, b, a), hi + (lo - hi) * t, h)
    return h


def under(x, n):
    """What the bake's ground is raised to: a hand's breadth under the lowest floor in reach of a node, since its facets are too
    large to follow the walls. It is never seen; people stand on `floor`. East of the gallery it stays down with the railway, which comes
    out from under the deck there."""
    x, n = np.asarray(x, 'f8'), np.asarray(n, 'f8'); d, h = deck(), np.full(np.shape(x), np.inf)
    for i in np.linspace(-CELL, CELL, 11):
        for j in np.linspace(-CELL, CELL, 11): b, a = _plane(x + i, n + j); h = np.where(contains_xy(d, b, a), np.minimum(h, floor(x + i, n + j)), h)
    b, a = _plane(x, n); return np.where(np.isfinite(h) & (b < 90) & ~((b > 20) & (a < -40)), h - .15, -99.)


def around(x, n):
    """The surveyed level of the nearest of AROUND."""
    b, a = _plane(x, n); g = np.array(AROUND); return g[np.argmin((np.asarray(b)[..., None] - g[:, 0]) ** 2 + (np.asarray(a)[..., None] - g[:, 1]) ** 2, axis=-1), 2]


def raised():
    """The city's RAISED (cities/__init__.py)."""
    F = Frame(LON, LAT, AXIS); q = union_all([deck()] + [rect(b0, a0, b1, a1) for b0, b1, a0, a1 in STAIRS] + [LineString(q[:2]).buffer(q[2] / 2, cap_style='flat') for q in RAMPS]).buffer(.01); at = lambda c: F.O[:2] + F.B[:2] * c[:, :1] + F.A[:2] * c[:, 1:]
    return [(transform(q, at), under, floor), (transform(union_all([Point(q[:2]).buffer(6) for q in AROUND]), at), around, None)]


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
    names = 'SHARD', 'DEAKIN_NW', 'DEAKIN_W', 'DEAKIN_E', 'SLOT', 'ATRIUM', 'CROSSBAR', 'EDGE', 'NGV', 'YARRA', 'YARRA_TOP', 'HOTEL_W', 'HOTEL_TALL', 'PASSAGE_ROOF'
    rings = {n: [tuple(c) for c in _roofs()[n]['ring']] for n in names}; SHARD, DEAKIN_NW, DEAKIN_W, DEAKIN_E, SLOT, ATRIUM, CROSSBAR, EDGE, NGV, YARRA, YARRA_TOP, HOTEL_W, HOTEL_TALL, PASSAGE_ROOF = (rings[n] for n in names)
    def plane(t): return lambda b, a: t['z'] + (b - t['at'][0]) * t['slope'][0] + (a - t['at'][1]) * t['slope'][1]
    def eaves(name, over):
        """The level over a roof's edge at (b, a): the facet nearest there, and so much more."""
        fs = [(Polygon(t['ring']), plane(t)) for t in _roofs()[name]['facets']]; return lambda b, a: min(fs, key=lambda t: t[0].distance(Point(b, a)))[1](b, a) + over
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
    def edge_line(W, L, top, step=2.5):
        """The wall's outline from low down to the roof's edge above it, whose level changes along the wall."""
        O = W.P(0, 0, 0); X = W.P(1, 0, 0) - O; us = np.linspace(0, L, 1 + max(1, round(L / step))); q = np.array([O + X * u for u in us]) - F.O
        e = np.asarray(LineString([(u, top(float(v @ F.B), float(v @ F.A))) for u, v in zip(us, q)]).simplify(.04).coords); return e[:, 0], e[:, 1]       # no points along a straight edge: they make slivers
    def clad(ring, z1, low, seed, stone=.55, glass=.0, fold=1.1, only=None, size=1.85, z0=8.0):
        """Folded walls of triangles from about the level `low` up to z1. stone and glass: the share of the wall that is sandstone and window;
        only(b, a): which sides to clad. What the triangles leave out shows the dark glass behind."""
        tiles = pinwheel(size, -3 - 7.3 * (seed % 5), z0 - 4); hills, hue, holes, edge = Chance(seed, 7.0), Chance(seed + 1, 6.0), Chance(seed + 2, 5.0), Chance(seed + 3, 4.0); rnd = np.random.default_rng(seed).random((len(tiles), 2))
        cen = np.array([(t[0] + t[1] + t[2]) / 3 for t in tiles]); fam = np.array([t[3] for t in tiles]); n = np.bincount(fam); fc = np.column_stack([np.bincount(fam, cen[:, i]) / n for i in (0, 1)])[fam]
        ncut = lambda c, share: np.quantile(c(fc[:, 0], fc[:, 1] - z0), 1 - share) if share > 0 else 9.0
        stony, holed = hue(fc[:, 0], fc[:, 1] - z0) > ncut(hue, stone), holes(fc[:, 0], fc[:, 1] - z0) > ncut(holes, glass)
        for W, L, s, (b, a) in sides(ring):
            if L < .8 or only and not only(b, a): continue
            us, zs = edge_line(W, L, z1); sheet = Polygon([(0, low - 3), (L, low - 3), *zip(us[::-1], zs[::-1])]); by = {}
            d = lambda u, v, L=L, s=s: .18 + fold * hills(u + s, v - z0) * np.clip(np.minimum(u, L - u) / 3.0, 0, 1)
            for i in np.nonzero((cen[:, 0] > s - 4) & (cen[:, 0] < s + L + 4) & (cen[:, 1] < zs.max() + 3) & (cen[:, 1] > low + 2.6 * edge(cen[:, 0], cen[:, 1] * 0) - 1.6))[0]:
                q = Polygon(np.array(tiles[i][:3]) - (s, 0)); q = q if sheet.contains(q) else q.intersection(sheet)
                if q.is_empty or q.geom_type != 'Polygon' or q.area < .05: continue
                if holed[i] and low + 1.5 < fc[i, 1] < zs.min() - 3.5:
                    if rnd[i, 1] < .5: by.setdefault(id(zinc), (zinc, []))[1].append(q.difference(q.buffer(-.13)))
                    continue
                m = (sand if rnd[i, 0] < .7 else sand2) if stony[i] else perf if rnd[fam[i] % len(rnd), 1] < .24 else zinc if rnd[i, 0] < .62 else zinc2
                by.setdefault(id(m), (m, []))[1].append(q)
            for m, qs in by.values():
                import shapely; W.relief(m, shapely.MultiPolygon([g for q in qs for g in get_parts(q) if g.geom_type == 'Polygon']), d, -.12)
    def glazed(name, z0, seed, only=None, size=4.3):
        """Glass walls hung on a frame of the same triangles, larger, up to the roof's edge."""
        ring = rings[name]; tiles = pinwheel(size, -5 - seed, z0 - 3, 5); [slab(green, Polygon(ring).buffer(-.05).intersection(Polygon(t['ring']).buffer(.03)), z0, lambda b, a, t=t: plane(t)(b, a) - .25) for t in _roofs()[name]['facets']]
        for W, L, s, (b, a) in sides(ring):
            if L < 2 or only and not only(b, a): continue
            us, zs = edge_line(W, L, eaves(name, .1), 5.0); sheet = Polygon([(0, z0 + 3.4), (L, z0 + 3.4), *zip(us[::-1], zs[::-1])])
            for t in tiles:
                q = Polygon(np.array(t[:3]) - (s, 0)).intersection(sheet)
                if q.geom_type == 'Polygon' and q.area > .4: W.relief(frame, q.difference(q.buffer(-.1, join_style='mitre')), .3, -.05)
            for i in range(int(L / 4) + 1): W.box(frame, min(i * 4., L - .2), min(i * 4., L - .2) + .2, z0, z0 + 3.5, -.1, .25)
            W.relief(roof2, Polygon([*zip(us, zs - .5), *zip(us[::-1], zs[::-1] + .15)]), .5, -.3)
    def folded(name, inset=.3, thick=1.2):
        """The roof in its surveyed facets."""
        ring = Polygon(rings[name]).buffer(-inset, join_style='mitre')
        for i, t in enumerate(_roofs()[name]['facets']): slab((roof, roof2)[i % 2], Polygon(t['ring']).intersection(ring), min(plane(t)(b, a) for b, a in t['ring']) - thick, plane(t))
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
    ground = deck(); hidden = union_all([Polygon(q).buffer(-.8) for n, q in rings.items() if n != 'PASSAGE_ROOF'] + [Polygon(HOTEL_LOW).buffer(-.8)])
    lay(p(PAVE), ground.intersection(sandstone).difference(hidden), 'square'); lay(p(BLUESTONE), ground.difference(sandstone).difference(hidden).intersection(rect(-130, -90, 30, 90)), 'court')
    # ---------------------------------------------------------------- round the gallery: the promenade, Russell Street and the terrace over the railway
    outer = street(); road = union_all([LineString(RUSSELL[:2]).buffer(4.6, cap_style='flat'), LineString(RUSSELL[1:]).buffer(3.1)]).intersection(outer); lanes = union_all([LineString(q).buffer(2.6) for q in LANES]).intersection(outer).difference(road)
    gravel = outer.intersection(rect(121, -90, 260, 0)).difference(lanes); lay(p('#6f7173'), outer.difference(union_all([hidden, road, lanes, gravel])), 'street'); lay(p('#7d7466'), gravel, 'street'); lay(p('#33363a'), union_all([road, lanes]), 'street', -.12)
    white = p('#c4c8ca'); [lay(white, rect(105.93, a, 106.07, a + 3), 'street', -.1, .1) for a in np.arange(-12, 74, 9.0)]
    coping = p('#8d8a84'); lay(coping, LineString([(115.5, 79), (115.5, -14), (116.2, -21), (119.5, -36)]).buffer(.2, cap_style='flat'), 'street', 1.05, 1.4); lay(coping, LineString([(121, -39.8), (242.4, -40.1), (242.4, -62.8)]).buffer(.2, cap_style='flat'), 'street', 1.05, 1.4)
    rail = lambda c: lay(p('#5b7f7c', GLASS), LineString(c).buffer(.04, cap_style='flat'), 'street', 1.05, 1.15)
    rail([(50, -51.6), (56.4, -54.8), (57.9, -58.8), (64, -60.1), (74, -60.8), (80, -62.1), (86, -64.1), (87.6, -64.4)]); rail([(91.9, -65.6), (93.6, -68.2), (101.2, -68.2), (101.8, -70.8), (122, -70.8), (144, -71.3), (151, -72.8), (196, -75.6), (213, -78.8), (222, -81.8), (259.3, -81.3), (259.3, -65.2)])
    for a0, a1 in ((-27, -13), (-11, 0), (1, 10), (11, 20), (28, 40), (41, 53), (54, 65)): F.block(black, (115.4, 115.85 + max(0, min(1.0, (-13 - a0) * .09)), a0, a1), 4.2, 10.4)                 # the mouths the trains come out of
    for (b0, a0), (b1, a1), w, hi, lo in RAMPS:
        n = max(1, round((hi - lo) / .17)) if w != 5 else 24; at = lambda t: (b0 + (b1 - b0) * t, a0 + (a1 - a0) * t)
        for k in range(n): slab(coping if w != 5 else p('#33363a'), LineString([at(k / n), at((k + 1) / n)]).buffer(w / 2, cap_style='flat'), 3.5, lambda b, a, k=k: hi - (hi - lo) * (k + .5) / n + 0 * b if w != 5 else hi - (hi - lo) * np.clip(((b - b0) * (b1 - b0) + (a - a0) * (a1 - a0)) / ((b1 - b0) ** 2 + (a1 - a0) ** 2), 0, 1))
    # Zinc: glass toward the river, under a terrace a step down from the promenade
    top = lambda b, a: 11.05 + .035 * np.clip(-62 - a, 0, 30); zn = Polygon(FUNCTION).difference(union_all([Polygon(DECK), rect(84, -80, 100, -69.9)])); slab(pane, zn.buffer(-.5), 3.5, lambda b, a: 10.4 + 0 * b); slab(p('#85827c'), zn, 10.3, top)
    for W, L, s, (b, a) in sides(max(get_parts(zn.buffer(-.5)), key=lambda g: g.area).exterior.coords):
        if a < -63: [W.box(roof2, u, u + .14, 3.5, 10.3, -.05, .12) for u in np.arange(0, L, 2.0)]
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
    for c, (b0, b1, _, _), q in zip((BLUESTONE, PAVE), STAIRS, FLIGHTS):
        for (a0, lo), (a1, hi) in zip(q, q[1:]): F.steps(p(c), b0, b1, a0, a1, lo, hi, max(2, round((hi - lo) / .17)), 'S', 3) if hi - lo > .2 else F.block(p(c), (b0, b1, a0, a1), 3, (lo + hi) / 2)
    F.steps(p(BLUESTONE), -16, 0, 72.3, 76, 9.7, 10.7, 6, 'N', 7.5)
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
    body(SHARD, 7.5, 30.9, zinc); slab(roof, Polygon(SHARD).buffer(-.2), 30, lambda b, a: 31.25 + 0 * b); seams(SHARD, 11, 30.8, zinc2); slits(SHARD, 13, 30, 3)
    # ---------------------------------------------------------------- the Alfred Deakin Building, its glazed slot between two wings
    body(DEAKIN_W, 7.5, 29.8); clad(DEAKIN_W, eaves('DEAKIN_W', .6), 17.8, 11, .26, .2); folded('DEAKIN_W')
    body(DEAKIN_NW, 24, 35.5, zinc); seams(DEAKIN_NW, 24, 35.4, zinc2); slits(DEAKIN_NW, 28, 35, 8); slab(roof, Polygon(DEAKIN_NW).buffer(-.2), 35, lambda b, a: 35.8 + 0 * b); F.block(pane, (-38.4, -34.8, 54, 63), 35.5, 36.1)
    body(DEAKIN_E, 7.5, 30.2); clad(DEAKIN_E, eaves('DEAKIN_E', .6), 18.2, 12, .34, .1); folded('DEAKIN_E')
    glazed('SLOT', 8, 2)
    # between that wing and the Atrium, a low roof the survey shows; what it is made of is an estimate
    slab(p('#33464a', GLASS), Polygon(PASSAGE_ROOF).buffer(-.7), 10, lambda b, a: 18.6 + 0 * b); folded('PASSAGE_ROOF', 0, .5)
    F.block(pane, (15, 21, 29.5, 56), 12, 22.5); F.block(roof2, (14.8, 21.4, 29.3, 56.3), 22.4, 22.8); F.block(p('#c9cdcf'), (19.5, 27.5, 38, 58), 14.9, 15.3); [F.block(louvre, (26.6, 26.9, y, y + .3), 10.5, 15.0) for y in (39, 45, 51, 57)]
    # ---------------------------------------------------------------- the Atrium, the Edge, and the Crossbar that ties them to the gallery
    glazed('ATRIUM', 9, 7, lambda b, a: b < 45 or a > 70); folded('ATRIUM', .1)
    glazed('EDGE', 4.3, 4); folded('EDGE', .1)
    body(CROSSBAR, 15.6, 31.0, louvre); body(Polygon(CROSSBAR).buffer(-1.6).exterior.coords, 8, 15.7)
    slate = p('#343a3f', DARK)
    for W, L, s, (b, a) in sides(CROSSBAR):
        for z in np.arange(16.4, 31.6, 1.15): W.box(slate, .05, L - .05, z, z + .22, -.05, .22)
        rng = np.random.default_rng(int(L * 10)); [W.box(pane, u, u + w, z, z + .75, 0, .16) for u, w, z in ((rng.uniform(.5, max(.6, L - 5)), rng.uniform(1.5, 4), 16.7 + 1.15 * rng.integers(0, 12)) for _ in range(int(L * .7)) if L > 8)]
        for u in np.arange(1.5, L - 1, 6.0): W.box(slate, u, u + .5, 8, 15.7, -.9, -.4)
    F.extrude(roof2, Polygon(CROSSBAR).buffer(-.5), 30.7, 31.1); F.extrude(louvre, Polygon(CROSSBAR).difference(Polygon(CROSSBAR).buffer(-.5)), 30.9, 32.0)
    F.extrude(louvre, Polygon([(10.4, -15.6), (16.7, -15.4), (17.7, -29), (13.2, -33.4)]), 31, 35.1); F.block(roof, (34, 39.5, -15, -10.4), 31, 33.4)
    white = p('#c4c8ca')
    for b, a, r, h in ((47.5, .5, 2.5, 34.5), (28.5, -7.3, 1.9, 34.6), (20.6, -12.4, 2.9, 35.6), (43, -6.5, 1.5, 33.4)):
        F.block(slate, (b - .3, b + .3, a - .3, a + .3), 31, h - r * .3); e = F.wall(b, a, 330)                                               # a dish, tipped to the north
        for (r0, d0), (r1, d1) in (((r, .55 * r), (r * .7, .2 * r)), ((r * .7, .2 * r), (.12 * r, 0))):
            n = 12; t = np.arange(n) * 2 * math.pi / n; cy = lambda rr, d: np.column_stack([rr * np.cos(t), rr * np.sin(t) * .78 + d * .6, d - rr * np.sin(t) * .6]); A, B = cy(r0, d0), cy(r1, d1)
            V = np.vstack([e.P(q[:, 0], h + q[:, 1], q[:, 2]) for q in (A, B, A - (0, .1, .16), B - (0, .1, .16))]); i = np.arange(n); j = (i + 1) % n; k = lambda a, b, c: np.column_stack([a, b, c])
            white.add(V, np.vstack([k(i, j, n + j), k(i, n + j, n + i), k(2 * n + j, 2 * n + i, 3 * n + i), k(2 * n + j, 3 * n + i, 3 * n + j), k(j, i, 2 * n + i), k(j, 2 * n + i, 2 * n + j), k(n + i, n + j, 3 * n + j), k(n + i, 3 * n + j, 3 * n + i)]))
    # ---------------------------------------------------------------- the Ian Potter Centre: NGV Australia
    body(NGV, 3.5, 31.6, p('#2a3136', GLASS)); clad(NGV, eaves('NGV', .6), 12.6, 21, .46, .04, .8, lambda b, a: not (b < 60 and a > -9)); folded('NGV'); high = eaves('NGV', .9)
    for q in ([(83, 30), (89, 31), (91, 52), (88, 52)], [(72, -30), (75, -10), (73.5, -10), (70.5, -30)], [(84, -42), (87, -22), (85.5, -22), (82.5, -42)]): c = np.mean(q, 0); slab(p('#8fa5a5', GLASS), Polygon(q), 32, lambda b, a, z=high(*c): z + 0 * b)
    F.extrude(zinc, Polygon([(80.5, 5.2), (90.4, 5.2), (96.2, 8.2), (91.2, 21), (86.4, 18.6)]), 4, 30.6)
    # ---------------------------------------------------------------- the Yarra Building
    body(YARRA, 4.5, 27.2); clad(YARRA, eaves('YARRA', .5), 17.2, 31, .3, .24, 1.3); folded('YARRA')
    body(YARRA_TOP, 26, 32.1, zinc); slab(roof, Polygon(YARRA_TOP).buffer(-.2), 31.5, lambda b, a: 32.4 + 0 * b); slits(YARRA_TOP, 28.5, 32, 14)
    F.block(roof2, (-37, -28.5, -26.8, -17.6), 17.0, 17.25); [F.block(louvre, (b, b + .2, a, a + .2), 12, 17.05) for b in (-36.8, -28.9) for a in (-26.6, -18)]
    # ---------------------------------------------------------------- the Transport Hotel by Princes Bridge
    body(HOTEL_LOW, 5, 15.6); F.extrude(roof2, Polygon(HOTEL_LOW).buffer(.4), 15.5, 16.0)
    for W, L, s, _ in sides(HOTEL_LOW): [W.box(slate, u, u + .15, 7, 15.6, -.05, .12) for u in np.arange(.2, L, 1.8)]
    body(HOTEL_W, 15.8, 24.1, louvre); slab(roof, Polygon(HOTEL_W).buffer(-.3), 23.6, lambda b, a: 24.45 + 0 * b)
    for W, L, s, _ in sides(HOTEL_W): [W.box(slate, .05, L - .05, z, z + .2, -.05, .15) for z in np.arange(16.6, 24.0, 1.1)]; W.box(pane, .6, L - .6, 18.8, 20.6, -.05, .2) if L > 6 else None
    body(HOTEL_TALL, 6, 27.8, zinc); seams(HOTEL_TALL, 11, 27.7, zinc2); slab(roof, Polygon(HOTEL_TALL).buffer(-.2), 27.4, lambda b, a: 28.15 + 0 * b); slits(HOTEL_TALL, 13, 20, 16); plum = p('#4b3d42')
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
