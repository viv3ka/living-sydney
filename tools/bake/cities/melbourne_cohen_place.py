"""Cohen Place, Chinatown, Melbourne: the Facing Heaven Archway with its pair of lions, and the statue of Dr Sun Yat-sen behind it: hand-built as painted pieces
(cities/painted.py), the archway's board, the fishes' scales and the statue's plate drawn by the app as pictures (pictures.py).

The archway was made in China as a copy of the Lingxing Gate of the Chaotian Palace in Nanjing, a gift of Jiangsu province, Victoria's sister state, and put together here (1985 by most
accounts, 1979 by one). Its board says so, in old seal letters read from the right: ling xing men, signed, as it seems, Chen Dayu. Four round posts of dark red timber stand on granite blocks; the middle
bay is higher than the two beside it. Between the posts are beams framing pierced panels, in each a pair of creatures facing among scrolls; over them close ranks of brackets step out
to carry three roofs of golden glazed tile, whose hips sweep up into horns. On each ridge's ends a dragon-fish bites the tiles, its tail curled over its head and the hilt of a
sword in its back to hold it there: a charm against fire. Two marble lions sit before it, the male (east) with a paw on a ball and the female on a cub. The statue, of bronze,
2011, has him in the buttoned tunic named after him, a stick in his right hand and his book in his left.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the archway's place, the spread and depth of its roofs, the ridges' and eaves' levels, the paving's.
  Photographs on Wikimedia Commons: "Chinese Museum, Melbourne - www.joyofmuseums.com - exterior", whose camera was solved from the posts, beams and ridges, and everything on the
    archway's south face read and traced from it squared up; "Chinese Gates Cohen Place (4324646873)" for the roofs' ends; "Dr. Sun Yat Sen Statue".
  S. Geng and others, Journal of Architecture and Urbanism 47(1), 2023: what it copies. Wikipedia, "Statue of Sun Yat-sen (Melbourne)": its date, height (3 m) and what he holds.

Measured: the archway's widths and levels to about 0.15 m; all of it is raised 0.7 m, and the statue as much, to stand on the map's ground, which is higher here than the survey's paving. Estimated: how the brackets are put together in the shade under the eaves, drawn as nine sets in the middle and six at each side; the
lions, modelled by eye; the statue's place, to about a metre, since the survey did not catch it. The north side is taken to be the south's likeness, its board too, though no photograph here shows
it. Left out: the small beasts on the hips but one, the ring of lanterns hung behind the archway, the bollards and the standing stones.
"""
import json, math, os
import numpy as np, shapely
from PIL import Image
from shapely.geometry import Polygon, box as rect
from shapely import affinity
from geo import fwd, inv
from pictures import Canvas, Place, hang, soft
from cities.painted import Paint, DARK, LIT
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.sydney_landmarks import UP, wind_outward

AXIS = 340.2                                             # +a runs up Cohen Place, away from Little Bourke Street; +b east along the archway
_H = Frame(144.9695499, -37.8109387, AXIS); ORIGIN = tuple(float(v) for v in inv(*(_H.O - 28.7 * _H.B - 26.7 * _H.A)[:2]))          # the archway's middle, read off the point cloud in Her Majesty's frame
INNER, OUTER, PLINTH = 2.47, 5.88, 21.36                 # the posts' middles either side; the top of their granite blocks (m AHD)
_F = Frame(*ORIGIN, AXIS); _at = lambda b, a: tuple((_F.O + _F.B * b + _F.A * a)[:2])
LIFT = .7                                                # the map's ground stands about this much above the survey's paving here: the archway is raised by it, so that its stones show
STATUE = (.95, 11.7, 21.72)                              # the statue: east of the archway's middle, north of it, the ground's level on the map
MID = dict(r=(-3.0, 3.0), e=(-4.12, 4.12), D=1.45, zr=30.42, ze=29.42, zc=30.5, uc=2.3)          # the middle roof: its ridge, its eaves' corners, its half depth, levels of ridge, eave and corner, and where the eave begins to lift
SIDE = dict(r=(None, 6.25), e=(None, 7.2), D=1.18, zr=28.42, ze=27.46, zc=28.55, uc=5.5)          # the east roof, which dies against the inner post; the west one is its mirror
PLACES = [Place('ling xing men', _at(0, 0), 26.83 + LIFT, .012), Place('fish', _at(0, 0), 30.24 + LIFT, .05, 1.97), Place('fish', _at(0, 0), 28.24 + LIFT, .05, 5.2), Place('sun yat-sen', _at(STATUE[0], STATUE[1]), STATUE[2] + .2, .006)]
MAROON, POST, TILE, TILE2, WOOD, GRANITE, MARBLE, BRONZE = '#5d2a2f', '#74303a', '#c8923c', '#a06c28', '#452126', '#8b8884', '#dcd7cb', '#6a4433'


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_cohen_place.png')))
    a = Canvas(2.46, .74, 210, '#ab2222', .2); a.labels(im[:888, :3021], -1.23, .74, 3021 / 2.46, {1: '#e8e2d2', 10: '#e2b64e'}, {1: .4, 10: 1})
    f = Canvas(1.06, 1.08, 270, TILE, .5); f.labels(im[:1299, 3021:], -.53, 1.08, 1200, {21: '#8a5a20', 22: '#ad7529', 23: '#cf9a40', 24: '#eecb7a'}, {21: 0, 22: .35, 23: .7, 24: 1})
    s = Canvas(.92, .55, 270, '#b4562e', .3); s.labels(im[1299:1739, :736], -.46, .55, 800, {10: '#ecd3a6'}, {10: 1}); return {'ling xing men': a, 'fish': f.soften(), 'sun yat-sen': s}


def _clean(q):
    """A traced outline thinned to fewer corners and drawn in until no corner of it is used twice, as where a hole would touch its edge."""
    for t in (.0025, .003, .0035, .004, .0045, .005, .006, .007):
        g = q.buffer(0).buffer(-t, join_style='mitre', mitre_limit=2).simplify(.004); out = [x for x in getattr(g, 'geoms', [g]) if x.geom_type == 'Polygon' and x.area > .0003]; pts = [c for x in out for r in (x.exterior, *x.interiors) for c in r.coords[:-1]]
        if len({(round(a * 256), round(b * 256)) for a, b in pts}) == len(pts) and all(x.is_valid and x.buffer(-.001).geom_type == 'Polygon' for x in out): return out
    return out


def art(): return {k: [q for p in v for q in _clean(Polygon(p[0], p[1:]))] for k, v in json.load(open(os.path.join(os.path.dirname(__file__), 'melbourne_cohen_place.json'))).items()}


# ---------------------------------------------------------------- solids in the round
def limb(m, X, pts, rs, n=8):
    """A tube through (u, w, d) points with a radius at each, its ends closed: a limb, a tail, a ridge that curves. A radius may be a pair, across and along."""
    c = np.array([X.P(*p) for p in pts], 'f8'); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; ref = np.array([.21, .13, .97]) if abs(t[:, 2]).mean() < .8 else X.U + .1 * X.N; rings = []
    for p, q, r in zip(c, t, rs):
        a = np.cross(q, ref); a /= np.linalg.norm(a); b = np.cross(q, a); ra, rb = r if isinstance(r, tuple) else (r, r); rings.append([p + a * ra * math.cos(k) + b * rb * math.sin(k) for k in (np.arange(n) + .5) * 2 * math.pi / n])
    loft(m, rings)


def blob(m, X, c, r, n=10, k=5):
    """An ellipsoid about (u, w, d) with half axes r along the same three."""
    u, w, d = c; loft(m, [[X.P(u + r[0] * math.cos(t) * math.cos(a), w + r[1] * math.sin(t), d + r[2] * math.cos(t) * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n] for t in np.radians(np.linspace(-80, 80, k))])


def lion(m, X, ball, h=1.0, carved=None):
    """A guardian lion seated on w = 0, looking out of X: the male with his paw on a ball, the female with hers on a cub. The paw is the one toward the archway's middle on neither: it is the
    lion's right for the ball and left for the cub, as the photographs show. h is its height."""
    class S:          # the same wall, every length scaled
        U, N = X.U, X.N
        @staticmethod
        def P(u, w, d): return X.P(u * h, w * h, d * h)
    s = -1 if ball else 1; L = lambda *a, **k: limb(m, S, *a, **k); B = lambda *a, **k: blob(m, S, *a, **k)
    for e in (-1, 1): B((e * .2, .17, -.16), (.15, .19, .24)); L([(e * .26, .12, -.1), (e * .29, .06, .02), (e * .28, .035, .12)], [.07, .05, .045]); B((e * .28, .04, .13), (.06, .04, .07), 8, 4)          # haunches and hind feet
    L([(0, .1, -.24), (0, .3, -.18), (0, .48, -.03), (0, .6, .06)], [.17, (.24, .2), (.25, .2), .17], n=12); B((0, .44, .1), (.22, .2, .15))          # the back, and the chest
    L([(-s * .17, .52, .08), (-s * .21, .32, .2), (-s * .2, .14, .2), (-s * .2, .05, .22)], [.1, .085, .065, .065]); B((-s * .2, .045, .27), (.085, .05, .1), 9, 4)          # the leg that stands
    L([(s * .17, .52, .09), (s * .22, .36, .22), (s * .19, .25, .3)], [.1, .08, .06]); B((s * .18, .23, .33), (.085, .05, .09), 9, 4)
    for x0, w, d, q in ((-s * .2, .05, .35, 1), (s * .18, .225, .41, 1)): [B((x0 + e * .032, w - .005, d), (.019, .028, .025), 6, 3) for e in (-1.55, -.5, .55, 1.6)]          # toes
    if ball: B((s * .18, .105, .33), (.11, .105, .11), 12, 6); [L([(s * .18 + .113 * math.cos(t) * c0, .105 + .11 * math.sin(t), .33 + .113 * math.cos(t) * s0) for t in np.radians(np.linspace(-60, 60, 7))], [.012] * 7, n=5) for c0, s0 in ((.6, .8), (-.6, .8))]
    else: B((s * .18, .07, .31), (.075, .06, .12)); B((s * .18, .14, .39), (.06, .055, .055), 8, 4); B((s * .18, .125, .44), (.035, .025, .025), 6, 3); [B((s * .18 + e * .05, .03, .41), (.025, .03, .05), 6, 3) for e in (-1, 1)]
    # the head: a broad skull, heavy brows, a blunt muzzle over an open mouth, ears, and the mane in rows of curls
    B((0, .78, .1), (.18, .18, .18), 12, 6); B((0, .755, .245), (.125, .05, .1)); B((0, .655, .2), (.1, .035, .1)); B((0, .8, .325), (.05, .035, .035), 8, 4); L([(-.11, .72, .2), (-.06, .7, .31), (0, .715, .34), (.06, .7, .31), (.11, .72, .2)], [.022] * 5, n=6)
    for e in (-1, 1): B((e * .075, .85, .235), (.04, .032, .035), 8, 4); L([(e * .02, .875, .26), (e * .08, .905, .24), (e * .15, .87, .17)], [.022, .03, .02], n=6); B((e * .19, .86, .09), (.03, .05, .045), 7, 4); [B((e * (.03 + .03 * i), .722, .315 - .02 * i), (.011, .02, .011), 5, 3) for i in range(2)]
    B((0, .76, .0), (.215, .215, .19), 12, 6); B((0, .6, -.02), (.21, .16, .17))
    for i, (w, r, arc, k) in enumerate(((.955, .09, 220, 6), (.895, .165, 225, 10), (.815, .205, 232, 12), (.73, .215, 235, 13), (.645, .215, 235, 13), (.565, .21, 210, 11))):
        for t in np.radians(np.linspace(-90 - arc / 2, -90 + arc / 2, k) + (7 if i % 2 else 0)): B((r * math.cos(t), w, .05 + r * .85 * math.sin(t)), (.047, .048, .045), 7, 4)
    L([(-.2, .6, .06), (-.13, .53, .2), (0, .5, .255), (.13, .53, .2), (.2, .6, .06)], [.022] * 5, n=6); B((0, .45, .255), (.04, .045, .035), 8, 4)          # the collar and its bell
    L([(0, .08, -.38), (0, .22, -.42), (0, .4, -.36), (0, .55, -.27)], [.05, .06, .075, .03]); [B((e * .06, .42 + .04 * abs(e), -.37), (.05, .07, .05), 7, 4) for e in (-1, 1)]


def figure(m, cane, X):
    """Dr Sun Yat-sen, 2.1 m, standing on w = 0: a buttoned tunic and trousers, a stick in the right hand and a book held against the left forearm."""
    L = lambda *a, **k: limb(m, X, *a, **k); B = lambda *a, **k: blob(m, X, *a, **k)
    for e, toe in ((-1, .0), (1, .1)):
        L([(e * .13 + e * .03, .03, 0), (e * .13, .25, -.01), (e * .115, .52, .0), (e * .1, .8, 0), (e * .1, 1.02, 0)], [(.09, .1), (.088, .095), (.1, .105), (.12, .125), (.13, .14)], n=10)
        L([(e * .15, .045, -.09), (e * .15 + toe * .4, .05, .06), (e * .15 + toe * .8, .04, .17), (e * .15 + toe, .032, .23)], [(.05, .045), (.058, .05), (.055, .04), (.03, .025)], n=8)
    loft(m, [[X.P(a * math.cos(t), w, b * math.sin(t) + c) for t in np.arange(16) * math.pi / 8] for w, a, b, c in ((.9, .275, .185, 0), (1.0, .27, .18, 0), (1.14, .245, .165, 0), (1.35, .265, .175, .01), (1.5, .285, .17, .0), (1.6, .27, .14, -.01), (1.67, .19, .11, -.015), (1.73, .085, .085, 0))])
    L([(0, 1.7, 0), (0, 1.82, .01)], [.078, .07], n=10); loft(m, [[X.P(r * math.cos(t), w, r * 1.02 * math.sin(t)) for t in np.arange(12) * math.pi / 6] for w, r in ((1.69, .1), (1.745, .088))])
    loft(m, [[X.P(a * math.cos(t), w, b * math.sin(t) + c) for t in np.arange(14) * math.pi / 7] for w, a, b, c in ((1.775, .045, .05, .05), (1.8, .075, .085, .035), (1.87, .092, .108, .02), (1.95, .1, .12, .01), (2.02, .095, .112, 0), (2.075, .066, .08, -.01), (2.1, .025, .03, -.01))])
    B((0, 1.9, .13), (.018, .035, .022), 6, 4); B((0, 1.865, .125), (.05, .012, .02), 8, 3); [B((e * .1, 1.9, .005), (.018, .035, .025), 6, 3) for e in (-1, 1)]; [B((e * .038, 1.94, .115), (.028, .01, .015), 6, 3) for e in (-1, 1)]          # nose, moustache, ears, brows
    [B((e * .255, 1.56, -.005), (.105, .1, .11), 10, 5) for e in (-1, 1)]; L([(-.24, 1.58, -.01), (-.35, 1.35, -.01), (-.37, 1.2, .03), (-.33, 1.05, .12)], [.088, .08, .07, .055], n=10); B((-.315, .99, .15), (.045, .06, .05), 8, 4)          # the right arm, down to the stick
    L([(.24, 1.58, -.01), (.36, 1.36, -.0), (.38, 1.22, .05), (.31, 1.25, .18), (.24, 1.3, .24)], [.088, .08, .075, .06, .045], n=10); B((.21, 1.315, .255), (.045, .055, .045), 8, 4)
    Y = X.moved(u=.24, w=1.32, d=.2, turn=-35); Y.relief(m, affinity.rotate(rect(-.09, -.14, .09, .2), -18, origin=(0, 0)), .03, -.03)          # the book
    for e in (-1, 1): X.box(m, *sorted((e * .07, e * .19)), 1.3, 1.44, .1, .185); X.box(m, *sorted((e * .065, e * .195)), 1.42, 1.46, .1, .195); X.box(m, *sorted((e * .08, e * .22)), .94, 1.1, .1, .187); X.box(m, *sorted((e * .075, e * .225)), 1.08, 1.13, .1, .197)          # pockets and their flaps
    [B((0, w, .183 if w < 1.5 else .165), (.013, .013, .012), 6, 3) for w in (1.02, 1.14, 1.26, 1.38, 1.5, 1.6)]
    limb(cane, X, [(-.33, .0, .2), (-.315, .93, .16)], [.011, .013], n=6); limb(cane, X, [(-.345, 1.0, .08), (-.315, 1.02, .15), (-.3, .97, .2)], [.014, .016, .012], n=6)


# ---------------------------------------------------------------- the archway
def slab(m, grid, t=.1):
    """A sheet through a grid of points, t thick, closed."""
    a = np.asarray(grid, 'f8'); I, J = a.shape[:2]; v = np.concatenate([a.reshape(-1, 3), (a - UP * t).reshape(-1, 3)]); k = lambda i, j, b=0: b * I * J + i * J + j; f = []
    for i in range(I - 1):
        for j in range(J - 1): f += [(k(i, j), k(i + 1, j), k(i + 1, j + 1)), (k(i, j), k(i + 1, j + 1), k(i, j + 1)), (k(i, j, 1), k(i + 1, j + 1, 1), k(i + 1, j, 1)), (k(i, j, 1), k(i, j + 1, 1), k(i + 1, j + 1, 1))]
    rim = [(i, 0) for i in range(I)] + [(I - 1, j) for j in range(1, J)] + [(i, J - 1) for i in range(I - 2, -1, -1)] + [(0, j) for j in range(J - 2, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1]): f += [(k(*q), k(*p), k(*p, 1)), (k(*q), k(*p, 1), k(*q, 1))]
    m.add(v, wind_outward(v, np.array(f)))


def roof(F, tile, pan, boss, under, R, mirror):
    """A hipped roof whose hips sweep up to horned corners: sheets of pan tile, rows of round ones down each slope to a boss at the eave, and the hips' own ridges. Where r is None the roof stops against a post."""
    (r0, r1), (e0, e1), D, zr, ze, zc, uc = (R[k] for k in ('r', 'e', 'D', 'zr', 'ze', 'zc', 'uc')); in_ = r0 is None; lo = INNER + .2 if in_ else e0 + .03; g = -1 if mirror else 1
    P = lambda u, y, z: F.O + F.B * u * g - F.A * y + UP * z          # y toward the street
    def eave(u): return ze + (zc - ze) * max(0, (abs(u) - uc) / (e1 - uc)) ** 2.3
    hip = lambda s: zr + (zc + .03 - zr) * s - 1.25 * s * (1 - s)
    bend = lambda z0, z1, q: z1 + (z0 - z1) * (1 - q) ** 1.35
    def line(u):          # down the front: (y, z) from ridge or hip to eave
        s = max(0, (abs(u) - r1) / (e1 - r1)); y0, z0 = (.04, zr) if s == 0 else (D * s, hip(s)); return [(y0 + (D - y0) * q, bend(z0, eave(u), q)) for q in (0, .3, .6, .85, 1)]
    def end(y):           # down the end
        s = abs(y) / D; u0 = r1 + (e1 - r1) * s; ez = ze + .1 + (zc - ze - .1) * s ** 2.3; return [(u0 + (e1 - u0) * q, bend(hip(s) if s else zr, ez, q)) for q in (0, .35, .7, 1)]
    us = np.r_[np.linspace(lo, r1, 9 if in_ else 15), np.linspace(r1, e1 - .03, 8)[1:]] if in_ else np.r_[np.linspace(-e1 + .03, -r1, 8)[:-1], np.linspace(-r1, r1, 13), np.linspace(r1, e1 - .03, 8)[1:]]
    for y in (-1, 1): slab(pan, [[P(u, y * b, z) for b, z in line(u)] for u in us])
    for e in ((1,) if in_ else (-1, 1)): slab(pan, [[P(e * u, y, z) for u, z in end(y)] for y in np.linspace(-D + .03, D - .03, 13)])
    for y in (-1, 1): slab(under, [[P(u, y * b, z - .14) for b, z in line(u)] for u in us], .03)
    for e in ((1,) if in_ else (-1, 1)): slab(under, [[P(e * u, y, z - .14) for u, z in end(y)] for y in np.linspace(-D + .03, D - .03, 13)], .03)
    def row(path, side):          # a run of round tiles along path, each section across `side`
        path = np.array(path); loft(tile, [[p + side * .055 * c + UP * (.06 * s + .0) for c, s in ((1, -.2), (.7, .75), (-.7, .75), (-1, -.2))] for p in path])
        q = path[-1]; t = path[-1] - path[-2]; t[2] = 0; t /= max(np.linalg.norm(t), 1e-6); ring = [q + side * .066 * math.cos(a) + UP * (.01 + .066 * math.sin(a)) for a in np.arange(8) * math.pi / 4]; loft(boss, [[p - t * .02 for p in ring], [p + t * .035 for p in ring]])
    step = .205; k0 = math.ceil((lo + .08) / step); k1 = math.floor((e1 - .1) / step)
    for k in range(k0, k1 + 1):
        for y in (-1, 1):
            l = line(k * step)
            if l[-1][0] - l[0][0] > .08: row([P(k * step, y * b, z) for b, z in l], F.B)
    n = int((D - .1) / step)
    for e in ((1,) if in_ else (-1, 1)):
        for k in range(-n, n + 1):
            l = end(k * step)
            if l[-1][0] - l[0][0] > .08: row([P(e * u, k * step, z) for u, z in l], F.A)
    for e in ((1,) if in_ else (-1, 1)):          # the hips' ridges, and the horns they end in
        for y in (-1, 1):
            p = [P(e * (r1 + (e1 - r1) * s), y * D * s, hip(s) + .07) for s in np.linspace(.0, 1, 9)] + [P(e * (e1 + .07), y * (D + .06), zc + .24), P(e * (e1 + .09), y * (D + .09), zc + .5)]; w = [.085] * 9 + [.05, .018]; h = [.12] * 9 + [.08, .03]; rings = []
            for i, q in enumerate(p): t = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; t = t / np.linalg.norm(t); a = np.cross(t, UP); a /= np.linalg.norm(a); b = np.cross(a, t); rings.append([q + a * w[i] * c + b * h[i] * s for c, s in ((1, -1), (1, .4), (.45, 1), (-.45, 1), (-1, .4), (-1, -1))])
            loft(tile, rings)
    u0, u1 = (lo, r1 + .1) if in_ else (-r1 - .1, r1 + .1); loft(tile, [[P(u, y, zr + z) for y, z in ((.13, -.1), (.13, .1), (.09, .13), (.09, .24), (.12, .27), (.05, .33), (-.05, .33), (-.12, .27), (-.09, .24), (-.09, .13), (-.13, .1), (-.13, -.1))] for u in (u0, u1)])
    return P


FISH = [(.1, .0), (.75, .0), (.76, .28), (.87, .35), (.87, .6), (.83, .65), (.72, .66), (.7, .69), (.72, .8), (.69, .97), (.57, .97), (.52, .8), (.54, .65), (.46, .66), (.35, .74), (.36, .83), (.31, .96), (.2, 1.0), (.1, .95), (.03, .82), (.0, .68), (.06, .57), (.05, .52), (.02, .5), (-.01, .44), (.03, .38), (.09, .33), (.09, .2)]          # the dragon-fish from its nose out: tail curled over its head, a sword's hilt in its back; metres from the middle ridge's fish's nose and up


def archway():
    F = Frame(*ORIGIN, AXIS); p = Paint(seen=1.2); wood, dwood, post, tile, pan, boss = p(soft(MAROON)), p(soft(WOOD), DARK), p(soft(POST)), p(soft(TILE)), p(soft(TILE2)), p(soft('#dcae58')); granite, dark = p(GRANITE), p('#1f1418', DARK); A = art()
    S, N = F.wall(0, 0, 'S'), F.wall(0, 0, 'N'); circle = lambda b, r, z, n=14: [F.O + F.B * (b + r * math.cos(t)) + F.A * r * math.sin(t) + UP * z for t in np.arange(n) * 2 * math.pi / n]
    for e in (-1, 1):
        for b, top in ((INNER, 28.52), (OUTER, 26.95)): F.block(granite, (e * b - .48, e * b + .48, -.48, .48), 20.3, PLINTH); loft(post, [circle(e * b, r, z) for r, z in ((.27, PLINTH - .01), (.27, PLINTH + .05), (.235, PLINTH + .12), (.235, PLINTH + 2.6), (.2, top))])
    def pierced(X, c, z, k, w):
        for q in A[k]: X.moved(u=c, w=z).relief(dwood, shapely.transform(q, lambda v: np.column_stack([v[:, 0] * w + .0009 * np.sin(900 * v[:, 1]), v[:, 1] + .0009 * np.sin(700 * v[:, 0])])), .028, -.028)          # stirred by a millimetre: `relief` cannot close an outline with three corners in a line
    def lattice(u0, u1, rows, t, mids):
        """A frame of beams: rows of (foot, head, [(middle, half width)]) openings between solid rails from rows' foot to head."""
        for z0, z1, holes in rows:
            x = u0
            for c, h in holes: S.box(wood, x, c - h, z0, z1, -t, t); x = c + h
            S.box(wood, x, u1, z0, z1, -t, t)
        zs = sorted(z for r in rows for z in r[:2]); edges = [mids[0]] + zs + [mids[1]]
        for a, b in zip(edges[::2], edges[1::2]): S.box(wood, u0, u1, a, b, -t - .03, t + .03)
    five = [-1.77, -.885, 0, .885, 1.77]; short = [(c, .36) for c in five]; i = INNER - .15
    lattice(-i, i, [(26.27, 26.55, short), (26.81, 27.6, [(-1.77, .355), (0, 1.245), (1.77, .355)]), (27.87, 28.15, short)], .09, (26.0, 28.5))
    for c in five: pierced(S, c, 26.41, 'short', 1.05); pierced(S, c, 28.01, 'short', 1.05)
    for c in (-1.77, 1.77): pierced(S, c, 27.205, 'tall', 1.05)
    S.box(hang(p, ROW), -1.235, 1.235, 26.82, 27.59, -.04, .04)
    for e in (-1, 1):
        E = lambda a, b: sorted((e * a, e * b)); lo, hi = E(INNER + .15, OUTER - .15); c3 = sorted(e * c for c in (3.2, 4.17, 5.14)); lattice(lo, hi, [(25.72, 26.0, [(c, .42) for c in c3]), (26.25, 26.62, [((lo + hi) / 2, 1.35)])], .08, (25.47, 26.92)); S.box(wood, (lo + hi) / 2 - 1.36, (lo + hi) / 2 + 1.36, 26.24, 26.63, -.04, .04)
        for c in c3: pierced(S, c, 25.86, 'short', 1.22)
    # the brackets, close-set, stepping out five times under each eave to carry it: on every set an arm across each step and a beak thrust out
    def brackets(u0, u1, z0, z1, d, n, tiers, out):
        loft(dwood, [[F.O + F.B * b + F.A * a + UP * z for b, a in ((x0, -y), (x1, -y), (x1, y), (x0, y))] for x0, x1, y, z in ((u0, u1, .14, z0 - .02), (u0 - out[0] * .6, u1 + out[1] * .6, d * .66, z1 - .1), (u0 - out[0], u1 + out[1], d * .9, z1 + .07))])
        for X, g in ((S, 1), (N, -1)):
            a, b = (u0, u1) if g > 0 else (-u1, -u0)
            for t in range(tiers):
                k = (t + .5) / tiers; z = z0 + (z1 - z0) * k; y = .14 + (d * .84 - .14) * (k + .08)
                repeat(wood, X, a - .0, b + .0, (b - a) / n, lambda m, Y, s, z=z, y=y: (Y.box(m, -s * .36, s * .36, z - .045, z + .03, y - .1, y + .05), Y.moved(turn=90).relief(m, Polygon([(-y - .2, z + .05), (-y - .17, z + .1), (-y, z + .03), (-y, z - .06), (-y - .1, z - .04)]), .035, -.035)))
    brackets(-INNER, INNER, 28.5, 29.33, 1.3, 9, 5, (.75, .75)); brackets(INNER + .2, OUTER, 26.92, 27.38, 1.05, 6, 4, (0, .7)); brackets(-OUTER, -INNER - .2, 26.92, 27.38, 1.05, 6, 4, (.7, 0))
    for R, mirror in ((MID, False), (SIDE, False), (SIDE, True)): roof(F, tile, pan, boss, dwood, R, mirror)
    for X in (S,):
        for row, u, z in ((ROW + 1, 2.03, 30.24), (ROW + 2, 5.26, 28.24)):
            for e in (-1, 1): X.relief(hang(p, row), Polygon([(e * (u + x), z + y + .02) for x, y in FISH]), .165, -.165)
            for e in (-1, 1): [limb(boss, X.moved(d=d), [(e * (u + .98), z + .28, 0), (e * (u + .99), z + .5, 0), (e * (u + 1.0), z + .66, 0), (e * (u + .97), z + .8, 0)], [.07, .055, .05, .015], n=6) for d in (0,)]          # the small beast behind it
    marble, shade = p(MARBLE), p('#aaa294')
    for b, a, ball, z, turn in ((3.98, -2.25, True, 21.93 - LIFT, 0), (-4.02, -2.3, False, 21.5 - LIFT, 0)): _stand(marble, shade, F.wall(b, a, 'S', z), .86); lion(marble, F.wall(b, a, 'S', z + .8), ball, 1.0)
    return [(*e[:2], e[2] + UP * LIFT, *e[3:]) for e in p.models('Facing Heaven Archway')]


def _stand(m, shade, X, w):
    """A lion's pedestal: a foot cut into cloud-shaped feet, and above it a block under a cloth whose corners hang over its edge."""
    h = w / 2; corner = [(x, y) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]; R = lambda g, z: [X.P(x * (1 + g / h), z, y * (1 + g / h)) for x, y in corner]
    loft(m, [R(.03, -.3), R(.03, .07), R(.0, .08), R(-.03, .09)]); loft(shade, [R(-.03, .08), R(-.03, .37)]); loft(m, [R(-.03, .355), R(.0, .4), R(-.02, .45), R(-.06, .455)]); loft(shade, [R(-.06, .45), R(-.06, .74)]); loft(m, [R(-.035, .52), R(-.035, .49), R(-.02, .48), R(-.02, .44)][::-1]); loft(m, [R(-.06, .735), R(-.03, .76), R(-.03, .805)])
    for t in range(4):
        Y = X.moved(d=0, turn=90 * t); n = 7; lobes = [(-h * .96, .07), (-h * .96, .36)] + [(h * .96, .36), (h * .96, .07)]; u = h * .96; prof = [(u - .03, .07), (u - .12, .1), (u - .15, .17), (u - .22, .19), (u - .25, .25), (u - .31, .26), (.07, .27), (0, .21), (-.07, .27), (-u + .31, .26), (-u + .25, .25), (-u + .22, .19), (-u + .15, .17), (-u + .12, .1), (-u + .03, .07)]; Y.relief(m, Polygon([(-u, .071), (-u, .355), (u, .355), (u, .071)] + prof), h + .012, h - .06)
        for c in (-.21, .0, .21): Y.relief(m, Polygon([(c - .1, .735), (c, .52 if c == 0 else .58), (c + .1, .735)]), h - .035, h - .1)


def statue():
    F = Frame(*ORIGIN, AXIS); p = Paint(seen=1.2); b, a, z = STATUE; X = F.wall(b, a, 'S', z); granite, bronze, stick = p('#a9a9a6'), p(soft(BRONZE)), p('#4a3626'); h = .575
    loft(granite, [[X.P(x * r, w, y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, r in ((-.5, h), (.83, h), (.86, h - .03))]); X.box(hang(p, ROW + 3), -.46, .46, .2, .75, h - .02, h + .012)
    figure(bronze, stick, X.moved(w=.86, d=-.05)); return p.models('Dr Sun Yat-sen')


ROW = 16                                                 # these pictures' rows follow the gates' (pictures.py)


def cohen_place(): return archway() + statue()
