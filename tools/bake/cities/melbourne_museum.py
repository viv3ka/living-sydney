"""Melbourne Museum, Carlton Gardens (Denton Corker Marshall, 2000): hand-built as painted pieces (cities/painted.py), because
it stands behind the Royal Exhibition Building in every view of it.

What it is, from the outside. A long glass front under flat pale roofs, facing the Exhibition Building across a paved court,
with a white steel grid carried over the whole of it at 14 m centres. Two thin canopies, the blades, run out along the front
from the entrance and climb as they go. Behind the entrance a third and larger blade climbs north over the Forest Gallery,
open in slats to the sky, on tall white posts, with a living forest under it. The galleries lie either side, and round
them stand separate things: the Children's Gallery, a tilted cube in a patchwork of colours; a half-round and a quarter-round
hall in zinc; a yellow shaft and a grey one; and two leaning metal wedges at the ends of the front.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 802412, 802411, 901486, 808165 and 808166: the plans, and
    the levels 49.9 m AHD (the court walls), 54.0 and 56.8 (the wedges and the galleries), 60.1 (the front's roof), 61.5 and 62.0
    (the canopies' outer ends), 60.5 (the cube), 65.5 and 68.0 (the shafts) and 80.7 (the head of the Forest Gallery's blade).
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the building's axis (7.5 degrees): the grid's lines,
    the slats, the roofs' colours, the solar panels, the plant and the cube's colours.
  Photographs on Wikimedia Commons: "Northern face of Melbourne Museum 2012", "Back of melbourne museum", "Melbourne Museum and
    Royal Exhibition building 2012", "AUS Melbourne, Melbourne, Melbourne Museum 001" and "Childrens area Melbourne Museum 2012".

Estimated, from the photographs: the blades' lower ends, how far the northern one runs past its survey outline (about 15 m, off
the aerial), the cube's tilt, the grid's height, and the glazing's divisions. The forest is a stand of simple trees, and the
fine mesh round it is drawn as rails, since a painted piece cannot be seen through. The plant is boxes where the plant is.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, DARK, GLASS
from cities.classical import Frame, gon
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.97173104, -37.80327502, 7.5          # +a north, +b east
FOOT, ROOF, GALLERY, GRID = 41.0, 60.1, 56.8, 61.7         # m AHD
PALE, WHITE, STEEL, METAL, ZINC, BROWN, PLANT, PANEL = '#cfd4d3', '#e4e7e6', '#b9c0c3', '#c3c8ca', '#a9b1b5', '#74584b', '#9aa1a4', '#2d3440'
GLAZE, MULLION, UNDER, YELLOW, SHAFT, RUST, WALL = '#3f6d76', '#6f7c80', '#7c8083', '#e2bd2c', '#6c7175', '#7a4634', '#8b8f90'
PATCH = ['#d8393c', '#3f7fc0', '#e6cf3a', '#2f8f57', '#e79ab4', '#a9cfe0', '#23262b', '#e9e6dc', '#d9763a', '#63b7ad']

FRONT = [(-71.5, .5), (-71.5, -10.6), (-97.4, -10.5), (-97.4, -28.0), (-88.4, -28.1), (-88.5, -40.8), (-68.8, -40.8), (-68.8, -43.9), (71.2, -44.2), (71.2, -41.4),
         (90.9, -41.4), (91.0, -28.6), (104.6, -28.7), (115.7, -11.1), (74.1, -11.0), (74.2, .4)]
WEDGES = [([(-97.4, -17.8), (-118.1, -20.0), (-103.2, -58.0), (-62.5, -54.6), (-65.3, -40.9), (-88.5, -40.8), (-88.4, -28.1), (-97.4, -28.0)], 56.8),
          ([(69.6, -41.4), (69.6, -53.4), (106.9, -55.3), (104.6, -28.7), (91.0, -28.6), (90.9, -41.4)], 54.0)]


def melbourne_museum():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.15); k = lambda c: p(c, DARK); gl = p(GLAZE, GLASS)
    P = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    pale, white, steel, metal, zinc, brown, plant, panel, mul, under = (k(c) for c in (PALE, WHITE, STEEL, METAL, ZINC, BROWN, PLANT, PANEL, MULLION, UNDER))
    def slab(m, b0, b1, a0, a1, z, t):
        """A thin plate over a rectangle, its top at height z(b, a) and t thick."""
        q = [(b0, a0), (b1, a0), (b1, a1), (b0, a1)]; v = np.array([P(b, a, z(b, a) - t) for b, a in q] + [P(b, a, z(b, a)) for b, a in q])
        f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [t3 for i in range(4) for j in [(i + 1) % 4] for t3 in ([i, j, 4 + j], [i, 4 + j, 4 + i])]; m.add(v, wind_outward(v, np.array(f)))
    def rail(m, b0, a0, z0, b1, a1, z1, w=.3): m.beam(P(b0, a0, z0), P(b1, a1, z1), F.A if abs(b1 - b0) > abs(a1 - a0) else F.B, w, w)
    def post(m, b, a, z0, z1, r=.16): F.block(m, (b - r, b + r, a - r, a + r), z0, z1)
    # ---------------------------------------------------------------- the front: its glass, its roof and the panels on it
    front = Polygon(FRONT); F.extrude(k('#a7adae'), front, FOOT, ROOF - .5); F.extrude(pale, front.buffer(.35, join_style='mitre'), ROOF - .7, ROOF)
    def glaze(W, u0, u1, z0, z1, step, bands):
        n = max(1, round((u1 - u0) / step)); s = (u1 - u0) / n; h = (z1 - z0) / bands; W.box(mul, u0, u1, z0 - .2, z1 + .2, -.1, .06)
        for i in range(n):
            for j in range(bands): W.box(gl, u0 + i * s + .07, u0 + (i + 1) * s - .07, z0 + j * h + .1, z0 + (j + 1) * h - .1, -.05, .14)
        for i in range(0, n + 1, 4): W.box(mul, u0 + i * s - .09, u0 + i * s + .09, z0, z1, 0, .4)
    glaze(F.wall(0, -44.05, 'S'), -68.6, 71.0, 42.5, ROOF - 1.0, 3.5, 4)
    glaze(F.wall(-97.4, -19.2, 'W'), -8.4, 8.4, 50, ROOF - 1.0, 3.5, 2); glaze(F.wall(-84.5, -10.55, 'N'), -12.6, 12.6, 51, ROOF - 1.0, 3.5, 2); glaze(F.wall(94.9, -11.05, 'N'), -20.2, 20.2, 51, ROOF - 1.0, 3.5, 2)
    F.block(steel, (-23, 24, -50.5, -44), 47.0, 47.4)                                    # the entrance's awning
    for b in (-22, -11, 0, 11, 23): post(steel, b, -50, FOOT, 47.1)
    for i in range(-7, 8):
        b = i * 14 + 7
        for a0, a1 in ((-42, -30), (-26, -16.5), (-13.5, -2)):
            q = rect(b - 5.7, a0, b + 5.7, a1)
            if abs(b) < 14.5 or not front.buffer(-1).contains(q): continue
            for a in np.arange(a0 + .7, a1 - .4, 1.9): slab(panel, b - 5.6, b + 5.6, a, a + 1.25, lambda _, y, a=a: ROOF + .15 + (y - a) * .2, .08)
    F.block(k('#3a3f43'), (-5.6, 5.4, -24, -18), ROOF, ROOF + .12); F.block(white, (-6.2, 6, -24.6, -17.4), ROOF - .05, ROOF + .08)
    # ---------------------------------------------------------------- the galleries behind, brown-roofed, with the plant between them
    for b0, b1 in ((-76.6, -17.7), (20.4, 79.3)):
        q = (b0, b1, .4, 37.5); F.block(k(WALL), q, FOOT, GALLERY - .4); F.block(steel, q, GALLERY - .7, GALLERY - .1, .15); F.block(brown, q, GALLERY - .3, GALLERY, -.2)
        for e, c in ((b0, 1), (b1, -1)):                                                 # white louvres down both edges
            for a in np.arange(2, 36.5, 1.7): F.block(white, tuple(sorted((e + c * .3, e + c * 7))) + (a, a + .7), GALLERY + .5, GALLERY + .75)
            for x in (.5, 6.8): post(white, e + c * x, 1.6, GALLERY - .1, GALLERY + .5); post(white, e + c * x, 36.2, GALLERY - .1, GALLERY + .5)
        for m in (.29, .71):
            c = b0 + m * (b1 - b0)
            for x, y, w, d, h in ((-3, 5, 9, 6, 2.6), (4, 9, 4, 12, 1.8), (-4, 13, 6, 5, 3.0), (1, 19, 12, 3.4, 1.6), (-5, 21.5, 5, 6, 2.4), (5, 22, 5, 5, 3.0)): F.block(plant, (c + x - w / 2, c + x + w / 2, y - d / 2, y + d / 2), GALLERY - .1, GALLERY + h)
        if b0 < 0:
            for x0, x1 in ((-68, -50), (-46, -30)):
                for a in np.arange(29.5, 36, 1.9): slab(panel, x0, x1, a, a + 1.25, lambda _, y, a=a: GALLERY + .2 + (y - a) * .2, .08)
    # ---------------------------------------------------------------- the Forest Gallery: the great blade on its posts, and the forest
    b0, b1 = -12.5, 15.0; top = lambda b, a: float(np.interp(a, [-14, 0, 30, 78], [60.9, 61.6, 68.6, 80.7]))
    F.block(k(WALL), (b0, b1, .4, 62.4), FOOT, 46.2); F.block(k('#46603a'), (b0, b1, .4, 62.4), 46.0, 46.35, -.5)
    runs = [(-14, 0), (0, 3.0), (63, 70), (70, 78)]
    for a0, a1 in runs: slab(zinc, b0 - .6, b1 + .6, a0, a1, top, 1.1)
    for a0, a1 in ((3.0, 30), (30, 63)):
        for x0, x1 in ((b0 - .6, b0 + 3.4), (b1 - 3.4, b1 + .6)): slab(zinc, x0, x1, a0, a1, top, 1.1)
    for a in np.linspace(5.4, 61, 22): slab(white, b0 + 3.4, b1 - 3.4, a - .3, a + .3, top, .9)
    for x in (b0, b1):
        for a in np.arange(1, 64, 7.75): post(white, x, a, 46, top(0, a) - 1.0, .2)
        for z in np.arange(49, 77, 2.4):                                                 # the mesh round it, as rails up to the blade
            a0 = next((a for a in np.arange(.5, 63, .5) if top(0, a) - 1.2 > z), None)
            if a0 is not None: rail(steel, x, a0, z, x, 62.8, z, .12)
    for x in np.linspace(b0, b1, 5): post(white, x, 62.8, 46, 76.6, .2)
    for z in np.arange(49, 76, 2.4): rail(steel, b0, 62.8, z, b1, 62.8, z, .12)
    for x in (b0 + 2.5, b1 - 2.5): F.block(white, (x - .3, x + .3, 62, 63), 60, 77)
    rng = np.random.default_rng(3); leaf = [k('#4f6b3a'), k('#5d7a45'), k('#43603a')]; trunk = k('#6b5d4e')
    for i in range(26):
        b, a = rng.uniform(b0 + 3, b1 - 3), 3.5 + i * 2.25; h = min(rng.uniform(8, 19), top(b, a) - 49.5); r = rng.uniform(2.0, 3.3); m = leaf[i % 3]
        F.plan(trunk, gon(b, a, .22, 5), 46.2, 46.2 + h * .8)
        for z0, z1, r0, r1 in ((h * .55, h * .78, .55, 1.0), (h * .78, h, 1.0, .35)): F.plan(m, gon(b, a, r * r0, 7), 46.2 + z0, 46.2 + z1, taper=r1 / r0, about=(b, a))
    # ---------------------------------------------------------------- the canopies either side of the entrance
    for e, x0, x1, z1 in ((-1, 10.0, 134.9, 61.5), (1, 12.2, 137.2, 62.0)):
        rise = lambda b, a, x0=x0, x1=x1, z1=z1: 49.0 + (z1 - 49.0) * ((abs(b) - x0) / (x1 - x0)) ** .85
        X = np.linspace(x0, x1, 10)
        for u0, u1 in zip(X, X[1:]):
            q = sorted((e * u0, e * u1)); slab(pale, *q, -70.6, -59.1, rise, .25); slab(under, *q, -70.3, -59.4, lambda b, a: rise(b, a) - .24, .4)
            for a in (-70.6, -59.3): slab(white, *q, a, a + .2, lambda b, a: rise(b, a) + .25, .9)
        for u in X[1:-1]: slab(white, *sorted((e * (u - .12), e * (u + .12))), -70.6, -59.1, lambda b, a: rise(b, a) + .22, .3)
    # ---------------------------------------------------------------- the grid over it all
    B, A = np.arange(-112, 113, 14.0), np.arange(-70, 29, 14.0); solid = [front, rect(-76.6, .4, -17.7, 37.5), rect(20.4, .4, 79.3, 37.5)] + [Polygon(q) for q, _ in WEDGES]
    forest = lambda b, a: -18 < b < 20 and a > 0
    for a in A:
        for x0, x1 in ([(-112, 112)] if a <= 0 else [(-112, -14), (28, 112)]): rail(steel, x0, a, GRID, x1, a, GRID, .3)
    for b in B:
        a1 = 0 if forest(b, 14) else 28; rail(steel, b, -70, GRID, b, a1, GRID, .3)
        for a in A:
            if a > a1: continue
            on = next((i for i, s in enumerate(solid) if s.buffer(.5).contains(rect(b - .1, a - .1, b + .1, a + .1))), None)
            z = FOOT if on is None else (ROOF, GALLERY, GALLERY, 56.6, 53.9)[on]; post(steel, b, a, z - .1, GRID + .15, .17)
    # ---------------------------------------------------------------- the wedges at the ends of the front, their walls leaning out
    for q, z in WEDGES:
        s = Polygon(q); F.extrude(metal, s.buffer(-1.2, join_style='mitre'), FOOT, 46); F.extrude(metal, s.buffer(-.8, join_style='mitre'), 46, 50); F.extrude(metal, s.buffer(-.4, join_style='mitre'), 50, z - 3); F.extrude(k('#d3d6d7'), s, z - 3, z)
    # ---------------------------------------------------------------- the halls, shafts and courts on the garden side
    arc = [(-32.1, 72.2), (-64.9, 52.1), (-61.2, 47.6), (-57.3, 44.8), (-52.8, 43.2), (-48.0, 42.8), (-43.2, 43.6), (-38.8, 45.5), (-35.0, 48.6), (-32.0, 52.5), (-30.1, 56.9), (-29.3, 61.7), (-29.8, 66.6)]
    half = Polygon(arc); F.extrude(k('#8f979b'), half.buffer(-.4), FOOT, 57.3); F.extrude(zinc, half, 57.2, 57.9)
    F.extrude(k(WALL), Polygon([(-64, 37.4), (-53.2, 44.5), (-36.4, 47.6), (-28.7, 37.4)]), FOOT, 54.0)
    low = Polygon([(20.7, 57.5), (22.0, 73.4), (28.6, 70.5), (34.7, 66.6), (40.2, 62.0), (45.0, 56.7), (49.0, 50.8), (54.8, 42.1), (59.2, 37.2), (20.5, 37.2)]); F.extrude(k(SHAFT), low, FOOT, 49.6); F.extrude(k('#4e5458'), low.buffer(-.4), 49.5, 49.95)
    quarter = [(33.0, 45.7), (34.2, 57.2), (38.7, 54.7), (43.1, 52.0), (47.2, 48.9), (53.3, 43.5), (58.3, 38.3), (64.4, 30.2), (31.8, 33.4)]; F.extrude(k('#8f979b'), Polygon(quarter).buffer(-.3), 49, 56.9)
    v = np.array([P(b, a, 56.8) for b, a in quarter] + [P(b, a, 57.6 + (a - 30.2) / 27 * 5.9) for b, a in quarter]); n = len(quarter)      # its roof climbs to the north
    import mapbox_earcut as earcut
    r = np.array(quarter); tri = earcut.triangulate_float64(r, np.array([n], 'u4')).reshape(-1, 3); i = np.arange(n); j = (i + 1) % n
    zinc.add(v, wind_outward(v, np.concatenate([tri, tri + n, np.column_stack([i, j, n + j]), np.column_stack([i, n + j, n + i])])))
    F.block(k(YELLOW), (21.6, 31.2, 36.4, 45.8), FOOT, 68.0); F.block(k('#4a4334'), (21.6, 31.2, 36.4, 45.8), 67.9, 68.05, -.6)
    F.block(k(SHAFT), (-25.1, -17.7, 37.5, 47.2), FOOT, 65.5); F.block(k('#30353a'), (-25.1, -17.7, 37.5, 47.2), 65.4, 65.56, -.7)
    for c in ((26.4, 41.1, 68.05, 7), (-21.4, 42.3, 65.55, 3)):
        for x in np.linspace(-1, 1, 4):
            for y in np.linspace(-1, 1, c[3] // 2 + 1): F.plan(plant, gon(c[0] + 2.8 * x, c[1] + 3.0 * y, .45, 6), c[2] - .1, c[2] + .8)
    for q in ([(-72, -8.5), (-80, -7.5), (-92, -5), (-101, -1), (-105.5, 3), (-104.9, 3.6), (-100.6, -.2), (-91.8, -4.2), (-80, -6.7), (-72, -7.7)], [(79.4, 16.4), (86.1, 15.4), (94.6, 13.3), (100.4, 11.4), (100.2, 10.7), (94.4, 12.6), (86, 14.6), (79.4, 15.6)]): F.extrude(k(WALL), Polygon(q), FOOT, 49.9)
    dish = Polygon([(100.4, 7.3), (102.8, 4.6), (105.8, 1.9), (108.5, -.3), (111.3, -2.2), (113.0, 1.7), (114.2, 5.7), (115.1, 9.8), (115.7, 14.0), (110.9, 16.7), (107.5, 15.8), (104.6, 14.6), (103.3, 13.9)]); F.extrude(k(RUST), dish, FOOT, 54.1); F.extrude(k('#3c3331'), dish.buffer(-1.2), 54.0, 54.15)
    # ---------------------------------------------------------------- the Children's Gallery: a cube tipped on one edge, in patches
    q = np.array([(-100.0, 7.7), (-109.8, 25.9), (-127.8, 15.6), (-117.9, -2.8)]); mid = q.mean(0); s = 10.3; e = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
    X = F.B * e[0] + F.A * e[1]; Y = np.cross(UP, X); t = math.radians(9); Y, Z = Y * math.cos(t) + UP * math.sin(t), UP * math.cos(t) - Y * math.sin(t)
    C = P(*mid, 60.5 - s * (math.cos(t) + math.sin(t))); core = k(PATCH[6]); ax = (X, Y, Z)
    def cell(m, U, V, N, u0, u1, v0, v1, d0, d1):
        c = np.array([C + U * u + V * w + N * d for d in (d0, d1) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]); f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [t3 for i in range(4) for j in [(i + 1) % 4] for t3 in ([i, j, 4 + j], [i, 4 + j, 4 + i])]
        m.add(c, wind_outward(c, np.array(f)))
    cell(core, X, Y, Z, -s + .1, s - .1, -s + .1, s - .1, -s + .1, s - .1); g = 2 * s / 5
    for fi, (U, V, N) in enumerate(((X, Y, Z), (X, Z, Y), (X, Z, -Y), (Y, Z, X), (Y, Z, -X))):
        for i in range(5):
            for j in range(5): cell(k(PATCH[int(rng.integers(len(PATCH)))]), U, V, N, -s + i * g, -s + (i + 1) * g, -s + j * g, -s + (j + 1) * g, s - .15, s)
    return p.models('Melbourne Museum')
