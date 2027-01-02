"""The Regent Theatre, Melbourne, on the south side of Collins Street (Cedric Ballantyne, 1929; rebuilt within after the fire of 1945, and reopened
in 1996): hand-built as painted pieces (cities/painted.py).

A narrow palace front to a picture palace that widens behind it. Three floors of buff blocks stand over a broad arched canopy: a screen of windows set
back behind two pairs of Ionic columns, under a coffered arch that breaks through the first floor's cornice; a window bay each side; a cut corner at the
west, with the theatre's second sign and an urn on its ledge; a deep bracketed cornice with a lion's head over every other bracket; and an attic with the
name between two carved urns. On Flinders Lane stands the fly tower, old brick below and newer pale walls above, and between the two lies the
auditorium's broad low roof.

The front was set out in feet, and is drawn so: its window openings are 4 feet wide, its lions 4 feet apart and its brackets 2, its dentils 6 inches apart.

The carving, as the photographs show it. In the middle of the upper screen a fluted basin of leaves on two dolphins tied with drapery, and under it the
muses' lyre between acanthus scrolls. On the top floor two large panels, each a cartouche holding a burning lamp, hung with a garland between shells;
six narrow strips of flowers in basins over scrolls; a wreath in each corner over the arch. Under the first floor's windows a shell between tendrils.
The urns are carved all over with scrolls and shields, and the one on the corner bears an R, which is too small to draw here.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), about seven points to the square metre: the front's place and width, the roofs, the fly tower, the
    canopy's reach and the street's levels.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 805367: the plan, 96 m by 35 m.
  Photographs on Wikimedia Commons: "Regent Theatre, Melbourne" (2012, nearly square on), "AUS Melbourne, Central Business District, Collins Street 032"
    (2023, from the west), "Regent Theatre in Collin Street, Melbourne" (2023), "Regent Theatre June 2014" (the cut corner and the lane's wall), "Regent
    Theatre Melbourne" (2005) and "Melbourne Regent Theatre entrance" (the vestibule); and "Exterior of Regent Theatre, Melbourne, 1924 - 1934". The cameras
    of five were solved together, from the window openings' corners, to about a hand's breadth at the front; each part of the front was then read off the
    pictures flattened on to its own plane, and its depth from two of them.
  Marriner Group (the owner), "Regent Theatre history": its front was floodlit in 1929. Time Out Melbourne's photograph of it at dusk: REGENT in red neon,
    the bulbs under the canopy lit.

On the front, widths and levels are good to about 5 cm and depths to about 20. Estimated: what the blocks are made of, which no source here says; the
wall under the canopy and the vestibule behind it, whose depth is a guess; the auditorium's side walls; the doors on Flinders Lane; and the front's
floodlight at night, which is 1929's. Left out: the billboards on the canopy, the shows' banners, the curtains, and the coffers' rosettes.
"""
import math
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import Polygon, LineString, box as rect
from shapely import union_all
from cities.painted import Paint, DARK, GLASS, LIT, BRICK
from cities.classical import Frame, gon
from cities.melbourne_forum import repeat, loft
from cities.sydney_landmarks import Mesh, UP, wind_outward

LON, LAT, AXIS = 144.9678023, -37.8157991, 340.1         # the middle of the surveyed plan; +a runs to Collins Street, +b east along it
CENTRE, FRONT, LEVEL = -6.5, 54.9, 29.0                  # the front's own origin: under the arch's keystone, on the wall's face, at the heads of the first floor's windows
FOOT = -15.5
STONE, STONE2, JOINT, SOOT, CARVE = '#d4b899', '#ccb090', '#a98d6c', '#85775f', '#bea07c'
CANOPY, CANOPY2, GOLD, MARBLE, COPPER = '#8c6c61', '#75594f', '#dcc486', '#b5aa9a', '#7d5843'
BEDS = [.47, .02] + [-.43 - .4525 * k for k in range(13)]


def prism3(m, rows, close=True): loft(m, rows)


def sweep(m, X, path, sec):
    """One solid: a moulding's section, [(how far out, level)], carried along a path in the wall's plan, [(u, d)], from left to right as someone facing
    it sees, and mitred at every turn."""
    p = np.array(path, 'f8'); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); q, s = len(p), len(sec); v = []
    for i in range(q):
        a, b = n[max(i - 1, 0)], n[min(i, q - 2)]; t = (a + b) / (1 + a @ b); v += [X.P(p[i][0] + t[0] * o, z, p[i][1] + t[1] * o) for o, z in sec]
    f = [t for i in range(q - 1) for j in range(s) for A, B, C, D in [(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j)] for t in ((A, B, C), (A, C, D))]
    r = np.array(sec, 'f8'); cap = earcut.triangulate_float64(r, np.array([s], 'u4')).reshape(-1, 3); e, g = r[cap[:, 1]] - r[cap[:, 0]], r[cap[:, 2]] - r[cap[:, 0]]
    cap = np.where((e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0] < 0)[:, None], cap[:, ::-1], cap)
    if sum(r[i, 0] * r[(i + 1) % s, 1] - r[(i + 1) % s, 0] * r[i, 1] for i in range(s)) < 0: f = [t[::-1] for t in f]
    v, f = np.array(v), np.array(f + [tuple(t[::-1]) for t in cap] + [tuple(t + (q - 1) * s) for t in cap]); e = v[f] - v[0]
    if np.einsum('ij,ij->i', e[:, 0], np.cross(e[:, 1], e[:, 2])).sum() < 0: f = f[:, ::-1]
    m.add(v, f)


# ---- carving, each piece a solid with a ridge or a crown, so that light finds it: a stem, a leaf, a berry, a curl
def stem(m, X, pts, w, d, h):
    """A stem along a line, from w[0] to w[-1] wide, its edges at d and its ridge h before them."""
    p = np.array(pts, 'f8')
    if 4 <= len(p) <= 15:                                    # traced points, joined by a curve through them
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); p = np.array([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(q, q[1:], q[2:], q[3:]) for t in (0, .5)] + [p[-1]])
    n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); k = np.column_stack([-t[:, 1], t[:, 0]]) * w[:, None] / 2
    v = [X.P(x, y, z) for a, b, c in zip(p + k, p - k, p) for x, y, z in ((*a, d), (*b, d), (*c, d + h))]; f = [(0, 1, 2), (3 * n - 3, 3 * n - 1, 3 * n - 2)]
    for i in range(n - 1):
        for j in range(3): a, b = 3 * i + j, 3 * i + (j + 1) % 3; f += [(a, a + 3, b + 3), (a, b + 3, b)]
    v = np.array(v); m.add(v, wind_outward(v, np.array(f)))


def curl(cx, cy, r, a0, turns, n=9, end=.28):
    """Points of a scroll that winds in on (cx, cy) from r out at a0 degrees; turns below nought wind clockwise."""
    t = np.linspace(0, 1, n); a = math.radians(a0) + 2 * math.pi * turns * t; q = r * (1 - (1 - end) * t); return list(zip(cx + q * np.cos(a), cy + q * np.sin(a)))


def leaf(m, X, p, q, w, d, h):
    """A leaf from its stalk p to its tip q, w at the widest, with a raised rib."""
    p, q = np.array(p, 'f8'), np.array(q, 'f8'); t = q - p; k = np.array([-t[1], t[0]]) / np.hypot(*t) * w / 2; c = p + t * .42
    v = np.array([X.P(*x, d) for x in (p, c - k, q, c + k)] + [X.P(*(p + t * .5), d + h)]); m.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])))


def berry(m, X, u, w, r, d, h, n=6, ry=None):
    """A round boss: a ring, a smaller ring, and a crown."""
    ry = ry or r; t = (np.arange(n) + .5) * 2 * math.pi / n; v = [X.P(u + r * math.cos(a) * s, w + ry * math.sin(a) * s, d + z) for s, z in ((1, 0), (.72, h * .72)) for a in t] + [X.P(u, w, d + h)]
    f = [(0, j + 1, j) for j in range(1, n - 1)] + [x for j in range(n) for x in ((j, (j + 1) % n, n + (j + 1) % n), (j, n + (j + 1) % n, n + j), (n + j, n + (j + 1) % n, 2 * n))]; v = np.array(v); m.add(v, wind_outward(v, np.array(f)))


def both(fn):
    """A carving drawn by its right half, and its mirror."""
    for e in (1, -1): fn(lambda pts, e=e: [(e * x, y) for x, y in pts])


GLYPH = dict(T=(.8, [[(.4, 0), (.4, 1)], [(0, .95), (.8, .95)]]), H=(.9, [[(.12, 0), (.12, 1)], [(.78, 0), (.78, 1)], [(.12, .5), (.78, .5)]]), E=(.72, [[(.12, 0), (.12, 1)], [(.0, .05), (.7, .05)], [(0, .95), (.68, .95)], [(.12, .52), (.52, .52)]]),
             R=(.84, [[(.12, 0), (.12, 1)], [(.0, .95), (.48, .95), (.66, .84), (.68, .7), (.58, .56), (.44, .5), (.12, .5)], [(.4, .5), (.78, .03)]]), G=(.92, [[(.8, .78), (.66, .93), (.45, .96), (.22, .87), (.1, .66), (.08, .42), (.18, .17), (.4, .05), (.62, .07), (.8, .18), (.8, .46)], [(.58, .46), (.9, .46)]]),
             N=(.94, [[(.14, 0), (.14, 1)], [(.14, .97), (.78, .05)], [(.78, 0), (.78, 1)]]), A=(.86, [[(.07, 0), (.43, 1)], [(.43, 1), (.8, 0)], [(.2, .34), (.66, .34)]]), P=(.76, [[(.12, 0), (.12, 1)], [(0, .95), (.5, .95), (.68, .84), (.7, .68), (.6, .54), (.46, .48), (.12, .48)]]),
             L=(.7, [[(.12, 0), (.12, 1)], [(0, .05), (.66, .05), (.66, .22)]]), Z=(.78, [[(.08, .78), (.08, .95), (.7, .95), (.06, .05), (.7, .05), (.7, .22)]]),
             M=(1.06, [[(.14, 0), (.14, 1)], [(.14, .97), (.53, .12), (.92, .97)], [(.92, 0), (.92, 1)]]), J=(.56, [[(.42, 1), (.42, .2), (.34, .07), (.2, .04), (.06, .14)]]), Y=(.84, [[(.06, 1), (.42, .5), (.78, 1)], [(.42, 0), (.42, .5)]]),
             I=(.28, [[(.14, 0), (.14, 1)]]), K=(.84, [[(.12, 0), (.12, 1)], [(.72, 1), (.14, .42)], [(.34, .62), (.78, 0)]]), D=(.9, [[(.12, 0), (.12, 1)], [(.13, .95), (.42, .95), (.66, .84), (.78, .62), (.78, .38), (.66, .16), (.42, .05), (.13, .05)]]),
             C=(.86, [[(.78, .76), (.66, .92), (.46, .96), (.24, .88), (.11, .68), (.08, .48), (.14, .24), (.3, .08), (.5, .04), (.68, .1), (.78, .26)]]),
             O=(.96, [[(.48 + .4 * math.cos(t), .5 + .46 * math.sin(t)) for t in [i * math.pi / 8 for i in range(17)]]]), U=(.88, [[(.14, 1), (.14, .32), (.24, .1), (.44, .04), (.64, .1), (.74, .32), (.74, 1)]]),
             S=(.74, [[(.66, .8), (.54, .94), (.32, .96), (.14, .86), (.12, .68), (.26, .55), (.5, .46), (.64, .33), (.62, .15), (.44, .04), (.22, .05), (.08, .2)]]))
STEMS = dict(K=(.12,), T=(.4,), H=(.12, .78), E=(), R=(.12,), N=(.14,), A=(.08, .79), P=(.12,), L=(), G=(), Z=(), M=(), J=(), Y=(.42,), O=(), U=(), C=(), I=(.14,), D=(.12,), S=())


def letters(m, place, word, h, d0, d1, gap=.2, w=.13, serif=True):
    """Roman capitals h tall, their strokes flat strips with serifs; place(x) is the Wall a letter stands on whose middle is x along the word."""
    wide = [GLYPH[c][0] if c in GLYPH else .25 for c in word]; total = sum(wide) + gap * (len(word) - 1); x = -total / 2
    for c, k in zip(word, wide):
        X = place((x + k / 2) * h); x += k + gap
        if c == ' ': continue
        if c == '.': X.relief(m, Polygon([(-.06 * h, .5 * h), (0, .44 * h), (.06 * h, .5 * h), (0, .56 * h)]), d1, d0); continue
        for i, s in enumerate(GLYPH[c][1]): X.relief(m, LineString([((a - k / 2) * h, b * h) for a, b in s]).buffer(w * h / 2, cap_style='flat', join_style='mitre', mitre_limit=2).simplify(.001), d1 - .004 * (i % 2), d0)
        if serif:
            for a in STEMS[c]:
                for b in ((0, .07),) + (((.93, 1),) if c in 'HN' else ()): X.box(m, (a - k / 2 - .15) * h, (a - k / 2 + .15) * h, b[0] * h, b[1] * h, d0, d1 - .008)


def regent():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.25); W = F.wall(CENTRE, FRONT, 'N', LEVEL)
    stone, stone2, joint, soot, carve = (p(c) for c in (STONE, STONE2, JOINT, SOOT, CARVE)); timber, bar, gl = p('#5a4333'), p('#b9a78f'), p('#2a3138', GLASS)
    b_ = lambda u: CENTRE - u                                                                             # the front's u, as the frame's b
    def at(u, d=0.0, turn=0.0, w=0.0): return W.moved(u=u, d=d, w=w, turn=turn)
    def turned(m, X, prof, n=8, d=0.0, u=0.0):
        """A turned piece standing before a wall: n sides through (radius, level) about (u, d)."""
        t = (np.arange(n) + .5) * 2 * math.pi / n; loft(m, [[X.P(u + r * math.cos(a), z, d + r * math.sin(a)) for a in t] for r, z in prof])
    rng = np.random.default_rng(1929)
    def face(m, X, v, w, a, b, d=0.0, back=.45):
        """A block of which only the face is seen: it tapers to a point inside the wall."""
        m.add(X.P([v, w, w, v, (v + w) / 2], [a, a, b, b, (a + b) / 2], [d, d, d, d, d - back]), [0, 1, 2, 0, 2, 3, 1, 0, 4, 2, 1, 4, 3, 2, 4, 0, 3, 4])
    def lay(X, cuts, w0, w1, holes=(), beds=BEDS, size=.95, g=.02, end=None):
        """A wall's blocks in courses. cuts: where upright joints always fall, such as a window's architrave; holes: (u0, u1, w0, w1) left open. Between two cuts
        a course is one block, or two whose joint shifts from course to course. end: the corner that turns, (its u, +1 or -1), whose blocks are one with the next wall's."""
        zs = sorted({w0, w1} | {z for z in beds if w0 + .1 < z < w1 - .1})
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            odd = (round((b - .02) / .4525)) % 2
            for v, w in zip(cuts, cuts[1:]):
                if any(v < h1 - .01 and w > h0 + .01 and a < z1 - .05 and b > z0 + .05 for h0, h1, z0, z1 in holes): continue
                n = max(1, round((w - v) / size)); q = [v] + [v + (w - v) * (j + (.5 if not odd else .32 if j % 2 else .68) if n > 1 or odd else 1) / max(n, 1) for j in range(n)] + [w]; q = sorted(set(np.round([x for x in q if v <= x <= w], 3)))
                for x0, x1 in zip(q, q[1:]):
                    if x1 - x0 < .07: continue
                    m = stone2 if rng.random() < .35 else stone
                    if end and abs(x1 - end[0]) < .01 and end[1] > 0: X.prism(m, [(x1, 0), (x0 + g / 2, 0), (x1, -(.42 if odd else .7))], a + g / 2, b - g / 2)
                    elif end and abs(x0 - end[0]) < .01 and end[1] < 0: X.prism(m, [(x0, 0), (x1 - g / 2, 0), (x0, -.24)], a + g / 2, b - g / 2)
                    else: face(m, X, x0 + g / 2, x1 - g / 2, a + g / 2, b - g / 2)
    def frame(m, X, u0, u1, w0, w1, t, d0, d1, foot=True):
        """A mitred frame of four sides, each one solid."""
        o, i = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)], [(u0 + t, w0 + t * foot), (u1 - t, w0 + t * foot), (u1 - t, w1 - t), (u0 + t, w1 - t)]
        for k in range(0 if foot else 1, 4): j = (k + 1) % 4; X.relief(m, Polygon([o[k], o[j], i[j], i[k]]), d1, d0)
    def sash(X, u0, u1, w0, w1, lights=2, trans=.31, d=-.47, back=-1.1):
        """A timber window: leaded lights over a transom, casements under it; the glass is one box that runs on behind the wall."""
        X.box(gl, u0 - .1, u1 + .1, w0 - .05, w1 + .1, back, d); t = w1 - trans * (w1 - w0); f = .055
        for a, b in ((u0, u0 + f), (u1 - f, u1)): X.box(timber, a, b, w0, w1, d - .1, d + .06)
        for a, b in ((w1 - f, w1), (w0, w0 + f)): X.box(timber, u0 + f, u1 - f, a, b, d - .1, d + .05)
        X.box(timber, u0 + f, u1 - f, t - .07, t + .07, d - .1, d + .08); X.box(carve, u0 + f, u1 - f, t - .025, t + .025, d + .05, d + .1)
        for i in range(1, lights): u = u0 + (u1 - u0) * i / lights; X.box(timber, u - .035, u + .035, w0 + f, t - .07, d - .1, d + .045); X.box(timber, u - .025, u + .025, t + .07, w1 - f, d - .1, d + .045)
        for w in (t + .2 * (w1 - t), t - .2): X.box(bar, u0 + f, u1 - f, w - .011, w + .011, d - .1, d + .03)                          # the leads: a line across near the head of each, and one down each side
        for u in (u0 + .2, u1 - .2): X.box(bar, u - .011, u + .011, w0 + f, t - .07, d - .1, d + .025); X.box(bar, u - .011, u + .011, t + .07, w1 - f, d - .1, d + .025)

    # ================================================================ what stands behind: each part at the survey's levels
    wall, roof, lane, pale, brick, lead = p('#b3a68f', DARK), p('#84898b', DARK), p('#9a9182', DARK), p('#cfcac0', DARK), p('#a4705a', BRICK), p('#6f7578', DARK)
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    def capped(m, b0, b1, a0, a1, z0, z1, rim=.35):
        """A block with a parapet round a roof a little sunk in it."""
        B(m, b0, b1, a0, a1, z0, z1 - .3); B(roof, b0 + .3, b1 - .3, a0 + .3, a1 - .3, z1 - .4, z1 - .2)
        for q in ((b0, b1, a0, a0 + .3), (b0, b1, a1 - .3, a1), (b0, b0 + .3, a0 + .3, a1 - .3), (b1 - .3, b1, a0 + .3, a1 - .3)): B(m, *q, z1 - .3, z1)
    Z0 = LEVEL + FOOT
    B(wall, -15.66, 2.36, 37.6, 46.0, Z0, 30.3); B(wall, -15.66, -.1, 37.6, 52.0, 30.3, 36.6); B(roof, -15.4, 2.0, 46.0, 52.9, 36.3, 36.75); B(roof, -15.4, -.3, 37.6, 46.0, 36.5, 36.75); B(roof, 0, 2.2, 37.8, 43.4, 30.2, 30.4)
    B(wall, -15.66, -.1, 26.5, 37.6, Z0, 38.3); B(roof, -15.4, -.3, 26.7, 37.6, 38.2, 38.5); B(wall, -.1, 2.36, 26.5, 37.6, Z0, 30.2); B(roof, 0, 2.2, 26.6, 37.6, 30.1, 30.35)
    capped(wall, -.8, 2.36, 43.6, 48.9, 30.2, 41.4); capped(wall, -15.66, -11.4, 31.0, 39.2, 38.2, 41.9); capped(wall, -15.66, -7.0, 26.5, 31.0, 38.2, 42.1); capped(wall, -15.66, 2.6, 19.4, 26.5, Z0, 44.2)
    # the auditorium: a broad low gable across the site, its ridge at a -10.4, clipped back along both sides toward the stage
    a0, a1, am, lo = -27.9, 19.4, -10.4, 35.6; slope = lambda a: 43.15 - (.241 * (a - am) if a > am else .262 * (am - a)); b0, b1 = -15.5, 19.3
    F.block(lane, (b0, b1, a0, a1), Z0, lo)
    def hull(m, pts, faces): v = np.array([F.O + F.B * b + F.A * a + UP * z for b, a, z in pts]); m.add(v, wind_outward(v, np.array(faces)))
    BOX = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    for u, v in ((a0, am), (am, 6.6)):
        hull(roof, [(b0 + 4.5, u, lo), (b1 - 4.5, u, lo), (b1 - 4.5, v, lo), (b0 + 4.5, v, lo), (b0 + 4.5, u, slope(u)), (b1 - 4.5, u, slope(u)), (b1 - 4.5, v, slope(v)), (b0 + 4.5, v, slope(v))], BOX)
        for x, y in ((b0, b0 + 4.5), (b1, b1 - 4.5)): hull(roof, [(x, u, lo), (y, u, lo), (y, v, lo), (x, v, lo), (x, u, lo + .25), (y, u, slope(u)), (y, v, slope(v)), (x, v, lo + .25)], BOX)
    hull(roof, [(b0, 6.6, lo), (b1, 6.6, lo), (b1, 15.8, lo), (b0, 15.8, lo), (b0, 6.6, slope(6.6)), (b1, 6.6, slope(6.6)), (b1, 15.8, slope(15.8)), (b0, 15.8, slope(15.8))], BOX)
    B(roof, b0, b1, 15.8, 19.4, lo, 37.2); B(lane, b0, b1, 19.1, 19.4, 37.2, 38.3)
    for x in (b0 + .09, b1 - .09): hull(lane, [(x - .15, 6.6, lo), (x + .15, 6.6, lo), (x + .15, 15.8, lo), (x - .15, 15.8, lo), (x - .15, 6.6, slope(6.6) + .25), (x + .15, 6.6, slope(6.6) + .25), (x + .15, 15.8, slope(15.8) + .25), (x - .15, 15.8, slope(15.8) + .25)], BOX)
    # the fly tower on Flinders Lane, brick below and the newer pale walls over it
    B(brick, -15.5, 19.3, -41.4, -27.9, 12.0, 38.0); B(pale, -15.5, 19.3, -41.4, -27.9, 38.0, 50.9); B(roof, -15.1, 18.9, -41.0, -28.3, 50.9, 51.0)
    for q in ((-15.5, 19.3, -41.4, -41.1), (-15.5, 19.3, -28.2, -27.9), (-15.5, -15.2, -41.1, -28.2), (19.0, 19.3, -41.1, -28.2)): B(pale, *q, 50.9, 51.35)
    capped(pale, -3.9, 8.0, -41.0, -28.0, 51.0, 56.8); capped(pale, -12.0, -6.6, -27.9, -24.6, 35.0, 48.2); capped(pale, 11.0, 17.4, -27.9, -22.4, 35.0, 49.8)
    R = F.wall(2, -41.4, 'S'); cream, dark = p('#d9cfae', DARK), p('#3a3a3c', DARK); R.box(cream, -11.6, 12.2, 13.0, 21.6, 0, .12); R.box(cream, -11.8, 12.4, 21.4, 21.8, 0, .9)
    for u in (-9.5, -4.5, .5, 5.5, 10.0): R.box(dark, u - 1.3, u + 1.3, 15.0, 19.4, .05, .2)

    # ================================================================ the front's core, and the wall's own openings
    east, west = -8.88, 9.25; S = -1.1                                                                      # S: how far back the core stands behind the openings
    plan = lambda q, z0, z1, m=joint: F.plan(m, [(b_(u), FRONT + d) for u, d in q], LEVEL + z0, LEVEL + z1)
    vest = (-6.38, 4.6)                                                                                      # the open vestibule under the canopy's arch
    wi = west - .14; plan([(east, -9), (vest[0], -9), (vest[0], -.7), (east, -.7)], FOOT, -7.3); plan([(vest[1], -9), (wi, -9), (wi, -2.2), (7.9, -.8), (7.9, -.7), (vest[1], -.7)], FOOT, -7.3)
    plan([(vest[0], -9), (vest[1], -9), (vest[1], -7.0), (vest[0], -7.0)], FOOT, -7.3)
    plan([(east, -9), (wi, -9), (wi, -2.2), (7.9, -.8), (7.9, S), (east, S)], -7.3, 1.45); plan([(east, -9), (wi, -9), (wi, -2.4), (7.9, -2.4), (7.9, S), (east, S)], 1.45, 7.0)
    E = .035;                                                                                                 # the blocks stand this far before the joints' bed
    def skin(u0, u1, w0, w1, holes, d=-E):
        """The bed the blocks are set on, as plain boxes round the openings."""
        zs = sorted({w0, w1} | {min(max(z, w0), w1) for h in holes for z in h[2:]})
        for a, b in zip(zs, zs[1:]):
            x = u0
            for h in sorted(h for h in holes if h[2] < b - .01 and h[3] > a + .01):
                if h[0] > x + .01: W.box(joint, x, h[0], a, b, S - .1, d)
                x = h[1]
            if u1 > x + .01: W.box(joint, x, u1, a, b, S - .1, d)
    HALFW, REC, BAL = .61, 4.68, -5.9
    for e in (-1, 1):
        c = e * 6.22; mid, low, top = (c - HALFW, c + HALFW, -2.14, 0.0), (c - HALFW, c + HALFW, BAL, -3.73), (c - HALFW, c + HALFW, 1.5, 3.87); out = 8.0 * e
        a, b = sorted((REC * e, out)); skin(a, b, -7.3, 1.45, [mid, low]); cut = sorted([REC * e, c - .92, c - HALFW, c + HALFW, c + .92, out])
        lay(W, cut, BAL, .47, [mid, low], end=(8.0, 1) if e > 0 else (-8.0, -1))
        a, b = sorted((2.03 * e, out)); skin(a, b, 1.45, 4.45, [top], -.1)
        cut = sorted(e * x for x in (4.06, 4.6)) ; lay(W, cut, 1.5, 4.24, beds=[2.04, 2.5, 2.97, 3.43, 3.9])
        lay(W, sorted(e * x for x in (5.14, 5.3, 5.61, 6.83, 7.14, 7.24)), 1.5, 4.24, [top], beds=[2.04, 2.5, 2.97, 3.43, 3.87]); lay(W, sorted((7.76 * e, out)), 1.5, 4.24, beds=[2.04, 2.5, 2.97, 3.43, 3.9], end=(8.0, 1) if e > 0 else (-8.0, -1))
        W.box(stone, *sorted((2.38 * e, 2.5 * e)), 1.5, 4.24, -.3, 0)
        for h, t in ((mid, 1), (low, 1), (top, 1)):
            sash(W, h[0], h[1], h[2], h[3]); X = at(c)
            for z in ((.34,) if h is mid else (-3.28,) if h is low else (4.2,)):                                # the architrave's two fillets round each window, eared at the head
                foot = max(h[2], -2.14 if h is mid else -9); inner = h[3] + .07
                for o, q, dd in ((.92, z, .035), (HALFW + .09, inner, .03)):
                    for s in (-1, 1): X.box(stone, *sorted((s * o, s * (o - .045))), foot, q, -.1, dd)
                    X.box(stone, -o, o, q, q + .045, -.1, dd + .006)
            X.box(stone, -HALFW - .02, HALFW + .02, h[3], h[3] + .03, S, .01)
        # the sill cornice, carved apron and shelf between the two windows, on scrolled brackets
        X = at(c); P = [(-1.03, 0), (1.03, 0)]
        sweep(stone, X, [(-.96, -.1), (-.96, .08), (.96, .08), (.96, -.1)], [(-.05, -2.5), (.05, -2.5), (.05, -2.44), (.1, -2.4), (.16, -2.34), (.2, -2.32), (.2, -2.27), (.0, -2.235), (-.05, -2.235)])
        X.box(stone, -.94, .94, -2.95, -2.48, -.1, .13); frame(stone, X, -.8, .8, -2.86, -2.52, .035, .1, .165)
        for s in (-1, 1):
            X.relief(stone, Polygon([(s * x, y) for x, y in ((.84, -2.5), (.96, -2.5), (.96, -2.62), (.93, -2.72), (1.0, -2.78), (1.03, -2.86), (1.0, -2.94), (.84, -2.94))]), .2, .1)
            stem(carve, X, [(s * x, y) for x, y in curl(.94, -2.86, .085, 100, -1.1)], [.05, .03], .19, .04); berry(carve, X, s * .92, -2.56, .035, .19, .035)
        both(lambda e_: (stem(carve, X, e_([(.06, -2.72), (.15, -2.76), (.25, -2.68), (.34, -2.63)]), [.05, .035], .125, .035), stem(carve, X, e_(curl(.36, -2.69, .07, 90, -1.1)), [.04, .02], .125, .035), stem(carve, X, e_([(.34, -2.76), (.45, -2.74), (.55, -2.65), (.62, -2.64)]), [.03, .03], .125, .03),
                         stem(carve, X, e_(curl(.63, -2.7, .06, 90, -1.1)), [.035, .02], .125, .03), leaf(carve, X, *e_([(.45, -2.72), (.47, -2.62)]), .06, .125, .03)))
        for k in range(-2, 3): leaf(carve, X, (0, -2.77), (.1 * math.sin(k * .62), -2.77 + .14 * math.cos(k * .62)), .05, .125, .045)          # the shell in the middle of it
        sweep(stone, X, [(-1.0, -.1), (-1.0, .06), (1.0, .06), (1.0, -.1)], [(-.05, -3.2), (.06, -3.2), (.1, -3.14), (.17, -3.1), (.24, -3.08), (.27, -3.0), (.27, -2.97), (.0, -2.93), (-.05, -2.93)])
        for s in (-1, 1):
            Y = at(c + s * .96, turn=90); Y.relief(stone, Polygon([(0, -3.2), (.27, -3.2), (.28, -3.28), (.22, -3.38), (.12, -3.5), (.09, -3.66), (.15, -3.72), (.16, -3.8), (.1, -3.87), (0, -3.87)][::1]), .075, -.075)
            for q in (-.03, .03): X.box(carve, s * .96 + q - .012, s * .96 + q + .012, -3.66, -3.3, .05, .17)
            berry(carve, X, s * .96, -3.9, .06, .02, .1); leaf(carve, X, (s * .96, -3.9), (s * .96, -4.04), .07, .02, .05)
        X.box(stone, -.92, .92, -3.24, -2.9, -.1, .0)
    # the narrow bay toward the lane on the east, set back a hand's breadth, with its slit windows
    N = at(0, d=-.25); slit = [(-8.72, -8.38, -2.2, 0.0), (-8.72, -8.38, BAL, -3.75)]
    zs = [-7.3, BAL, -3.75, -2.2, 0, 7.0]
    for a, b in zip(zs, zs[1:]):
        for u0, u1 in (((east + .02, -8.72), (-8.38, -7.9)) if (a, b) in ((BAL, -3.75), (-2.2, 0)) else ((east + .02, -7.9),)): W.box(joint, u0, u1, a, b, S - .1, -.25 - E)
    lay(N, [east, -8.72, -8.38, -8.0], BAL, .47, slit); lay(N, [east, -8.0], 1.5, 4.3, beds=[2.04, 2.5, 2.97, 3.43, 3.9], size=.9); frame(stone, N, -8.8, -8.1, 1.75, 4.16, .04, -.1, .03)
    for h in slit: sash(N, *h, lights=1, d=-.3, back=-.95)
    frame(stone, N, -8.74, -8.36, -3.55, -2.45, .035, -.1, .03)
    # the cut corner on the west, and the wall along the lane behind it
    K = at(8.625, d=-1.405, turn=-45); L = at(west, d=-2.03, turn=-90); half = .884
    K.box(joint, -half, half, -7.3, 1.4, -.6, -E); L.box(joint, 0, 7.0, FOOT, 7.0, -.6, -E)
    lay(K, [-half + .01, -.12, half - .01], BAL, .47); Q = at(8.0, d=0, turn=-90); Q.box(joint, .05, 2.25, 1.4, 4.45, -.5, -E); Q.box(joint, .05, .8, -7.3, 1.4, -.5, -E); lay(Q, [.71, 2.2], 1.5, 4.3, beds=[2.04, 2.5, 2.97, 3.43, 3.9], size=.8); lay(Q, [.71, .8], BAL, .47)
    frame(stone, Q, .9, 2.05, 1.9, 4.1, .04, -.1, .03); T = at(0, d=-2.2); T.box(joint, 8.0, west, 1.4, 4.45, -.5, -E); lay(T, [8.02, west], 1.5, 4.3, beds=[2.04, 2.5, 2.97, 3.43, 3.9], size=.7); T.box(stone, 8.15, 9.1, 3.9, 4.0, -.1, .1)
    wm, wt = (1.75, 2.97, -2.14, 0.0), (1.9, 3.12, 1.5, 3.87)
    lay(L, [0, .83, 1.44, 1.75, 2.97, 3.28, 5.0, 6.9], BAL, .47, [wm]); lay(L, [0.2, .6, 1.14, 1.59, 1.9, 3.12, 3.43, 3.6, 4.14, 5.0, 6.9], 1.5, 4.3, [wt, (.6, 1.14, 0, 9), (3.6, 4.14, 0, 9)], beds=[2.04, 2.5, 2.97, 3.43, 3.9])
    for h in (wm, wt): L.box(gl, h[0], h[1], h[2], h[3], -E - .05, 0.012); frame(timber, L, *h, .06, -.05, .03); L.box(timber, h[0], h[1], h[2] + .66 * (h[3] - h[2]), h[2] + .72 * (h[3] - h[2]), -.05, .035); L.box(timber, (h[0] + h[1]) / 2 - .03, (h[0] + h[1]) / 2 + .03, *h[2:], -.05, .03)
    sweep(stone, L, [(1.4, -.1), (1.4, .08), (3.32, .08), (3.32, -.1)], [(-.05, -2.5), (.05, -2.5), (.1, -2.4), (.2, -2.32), (.2, -2.27), (.0, -2.235), (-.05, -2.235)])

    # ================================================================ mouldings that run round the whole front
    turn = [(8.0, 0), (8.0, -.77), (west, -2.03), (west, -7.0)]; back = [(8.0, 0), (8.0, -2.2), (west, -2.2), (west, -7.0)]; first = [(east, -.25), (-8.0, -.25), (-8.0, 0)]
    MID = [(-.3, .40), (.02, .40), (.02, .56), (.045, .56), (.045, .69), (.07, .69), (.10, .75), (.10, .79), (.03, .80), (.03, 1.08), (.07, 1.10), (.07, 1.29), (.12, 1.31), (.14, 1.34), (.30, 1.35), (.30, 1.43), (.33, 1.44), (.36, 1.51), (.36, 1.54), (-.3, 1.58)]
    ARCH = 2.0
    for path in (first + [(-ARCH, 0), (-ARCH, -.9)], [(ARCH, -.9), (ARCH, 0)] + turn): sweep(stone, W, path, MID)
    BAND = [(-.2, -6.2), (.04, -6.2), (.06, -6.1), (.1, -6.06), (.1, -5.99), (.05, -5.95), (-.2, -5.9)]; LOW = [(-.2, -7.34), (.28, -7.34), (.30, -7.26), (.36, -7.22), (.36, -7.16), (.28, -7.12), (.28, -6.86), (-.2, -6.82)]
    for path in (first, turn): sweep(stone, W, path, BAND)
    sweep(stone, W, first + turn, LOW)
    CROWNLO = [(-.3, 4.3), (.0, 4.3), (.03, 4.33), (.03, 4.36), (.0, 4.38), (.0, 4.45), (.05, 4.47), (.07, 4.51), (.07, 4.90), (.13, 4.92), (.2, 4.97), (.24, 5.04), (.24, 5.09), (-.3, 5.09)]
    CROWN = [(-.3, 5.09), (.70, 5.09), (.70, 5.25), (.74, 5.27), (.74, 5.30), (.78, 5.33), (.82, 5.42), (.86, 5.45), (.86, 5.50), (.1, 5.58), (-.3, 5.58)]; small = [(o * .45 if o > 0 else o, z) for o, z in CROWN]
    main = [(-8.0, -1.0), (-8.0, 0)] + back
    sweep(stone, W, [(east, -.25), (-8.0, -.25)], CROWNLO); sweep(stone, W, main, CROWNLO); sweep(soot, W, main, CROWN); sweep(soot, W, [(east, -.25), (-8.0, -.25)], small)
    DIE = [(-.45, 5.5), (-.1, 5.5), (-.1, 6.78), (-.45, 6.78)]; RAIL = [(-.45, 6.78), (-.1, 6.78), (-.06, 6.8), (-.02, 6.86), (-.02, 7.02), (-.08, 7.05), (-.08, 7.24), (-.45, 7.24)]
    wb = [(west, -7.0)]
    sweep(stone, W, [(-7.86, 0), (-2.7, 0)], DIE); sweep(stone, W, [(2.7, 0)] + back[:-1] + wb, DIE); sweep(stone, W, [(-7.86, 0)] + back[:-1] + wb, RAIL); sweep(stone, W, [(east, -.22), (-7.86, -.22)], [(-.45, 5.3), (-.1, 5.3), (-.1, 6.72), (-.02, 6.8), (-.02, 6.95), (-.08, 7.0), (-.08, 7.14), (-.45, 7.14)])
    # dentils: six inches from one to the next under the crown, four under the first floor's cornice
    dent = lambda X, u0, u1, d=0.0: repeat(stone, X.moved(d=d), u0, u1, .1525, lambda t, Y, s: Y.box(t, -.047, .047, 4.56, 4.88, 0, .18))
    dent(W, -8.0, 8.05); dent(Q, .1, 2.0); dent(T, 8.3, west); dent(L, .2, 4.9)
    dentil = lambda X, u0, u1, d=0.0: repeat(stone, X.moved(d=d), u0, u1, .1, lambda t, Y, s: Y.box(t, -.03, .03, 1.13, 1.27, .03, .15))
    dentil(W, -7.9, -ARCH); dentil(W, ARCH, 7.95); dentil(N, east, -8.05); dentil(K, -half + .1, half - .05); dentil(L, .05, 4.9)
    bracket = Polygon([(.2, 5.09), (.66, 5.09), (.66, 5.02), (.6, 4.96), (.5, 4.94), (.42, 4.98), (.34, 4.92), (.2, 4.8)])
    def modillion(t, Y, s): Y.moved(turn=90).relief(t, bracket, .07, -.07); leaf(t, Y, (0, 5.05), (0, 4.82), .1, .6, .07)
    def lion(t, Y, s):
        """A lion's head on the gutter: the mane, the brow, a snout drawn out, and the jaw under it."""
        g = lambda d, r, c, q=1.15: [Y.P(r * math.cos(a), 5.38 + c + r * q * math.sin(a), .78 + d) for a in (np.arange(8) + .5) * math.pi / 4]
        loft(t, [g(0, .115, 0), g(.07, .135, 0), g(.13, .1, .02, 1.0), g(.2, .06, -.01, .8), g(.23, .045, -.015, .7)]); leaf(t, Y.moved(d=.8), (0, 5.33), (0, 5.19), .1, 0, .12)
    ft = 1.2192
    repeat(soot, W, -6.5 * ft - .01, 6.5 * ft + .01, ft / 2, modillion); repeat(soot, W, -7 * ft, 7 * ft, ft, lion)
    for X, u0, u1, n in ((Q, .0, 1.9, 2), (T, 8.55, 10.0, 1), (L, -.3, 4.9, 4)): repeat(soot, X, u0, u1, ft / 2, modillion); repeat(soot, X, u0, u1, ft, lion)

    # ================================================================ the recess: a screen of windows behind two pairs of Ionic columns, under the arch
    D = -.85; C = at(0, d=D)                                                                                 # the screen's own plane
    for e in (-1, 1): W.box(stone, *sorted((e * REC, e * (REC - .03))), BAL - .1, .42, S, -.0)                # the jambs at each end
    for e in (-1, 1): W.box(stone, *sorted((e * 2.03, e * REC)), .40, .44, S, .0)                            # the soffit over the columns
    rows = ((-2.15, .11), (-5.95, -3.72)); cols = ((-.955, .955, 3), (1.18, 1.69, 1), (-1.69, -1.18, 1), (3.05, 3.55, 1), (-3.55, -3.05, 1))
    for (w0, w1) in rows:
        for u0, u1, n in cols: sash(C, u0, u1, w0, w1, n, d=-.1, back=-.5)
    solid = lambda u0, u1, w0, w1, d=0.0, m=stone: C.box(m, u0, u1, w0, w1, -.5, d)
    for s in (-1, 1):                                                                                        # its piers, cut into blocks with the wall's beds
        for u0, u1 in ((.955, 1.18), (1.69, 2.1), (3.55, 4.68), (2.1, 3.05)):
            u0, u1 = sorted((s * u0, s * u1)); hi = 1.45 if abs(u0 + u1) < 4 else .42; C.box(joint, u0, u1, BAL - .1, hi, -.5, -E); lay(C, [u0, u1], BAL, hi, size=.8)
        for u0, u1 in ((1.18, 1.69), (3.05, 3.55)): u0, u1 = sorted((s * u0, s * u1)); solid(u0, u1, -3.72, -2.15); solid(u0, u1, .11, 1.45 if abs(u0) < 2.5 else .42)
    solid(-.955, .955, -3.72, -2.15); solid(-.955, .955, .11, 1.45)
    for u in (-1.76, -1.05, 1.05, 1.76): w = .05 if abs(u) < 1.5 else .035; C.box(carve, u - w, u + w, BAL, 1.42, -.05, .035); repeat(carve, C.moved(u=u, turn=0), -w * .2, w * .2, 1, lambda t, Y, s: None) if 0 else None
    for u in (-1.05, 1.05): [leaf(carve, C, (u - .03, z), (u + .03, z + .16), .05, .035, .025) for z in np.arange(BAL + .1, 1.3, .24)]          # a running leaf up each mullion
    for u0, u1, n in cols:                                                                                    # a guilloche under the upper windows
        if abs(u0) > 3 or 1: C.box(stone, u0, u1, -2.43, -2.25, -.1, .03); k = round((u1 - u0) / .13); [berry(carve, C, u0 + (u1 - u0) * (i + .5) / k, -2.34, .05, .03, .03, 6) for i in range(k)]
    sweep(stone, C, [(-1.95, 0), (1.95, 0)], [(-.3, 1.34), (.04, 1.34), (.05, 1.42), (.1, 1.45), (.1, 1.5), (.16, 1.56), (.16, 1.66), (.0, 1.70), (-.3, 1.70)])
    repeat(carve, C, -1.9, 1.9, .14, lambda t, Y, s: berry(t, Y, 0, 1.38, .04, .035, .025, 6))

    def lyre(X, z):
        """The muses' lyre between two scrolls of acanthus: over the lower window."""
        frame(stone, X, -.87, .87, z - .52, z + .46, .05, -.05, .04)
        X.box(carve, -.25, .25, z + .36, z + .4, 0, .06); X.box(carve, -.1, .1, z + .07, z + .1, 0, .05); [X.box(carve, x - .008, x + .008, z + .08, z + .38, 0, .03) for x in (-.06, -.02, .02, .06)]; stem(carve, X, [(-.16, z + .06), (-.1, z - .04), (0, z - .08), (.1, z - .04), (.16, z + .06)], [.07, .09, .07], 0, .06)
        X.box(carve, -.12, .12, z - .42, z - .33, 0, .1); berry(carve, X, 0, z - .22, .1, 0, .1, 6); berry(carve, X, 0, z - .1, .045, .03, .05)
        def half_(q):
            stem(carve, X, q([(.24, z + .38), (.17, z + .3), (.15, z + .18), (.17, z + .06), (.14, z - .03)]), [.05, .05, .045], 0, .06); berry(carve, X, *q([(.24, z + .38)])[0], .035, 0, .06); berry(carve, X, *q([(.06, z + .41)])[0], .04, .03, .05)
            leaf(carve, X, *q([(.05, z - .3), (.27, z - .06)]), .13, .02, .08); leaf(carve, X, *q([(.1, z - .32), (.26, z - .2)]), .09, .02, .06); leaf(carve, X, *q([(.2, z + .12), (.28, z + .2)]), .06, 0, .04); leaf(carve, X, *q([(.18, z + .0), (.3, z + .08)]), .06, 0, .04)
            stem(carve, X, q([(.16, z - .34), (.3, z - .4), (.5, z - .44), (.68, z - .4), (.78, z - .28), (.8, z - .14), (.74, z - .02), (.6, z + .04), (.47, z - .0), (.41, z - .12), (.46, z - .23), (.56, z - .25), (.62, z - .18), (.58, z - .11)]), [.03, .07, .09, .08, .03], 0, .065); berry(carve, X, *q([(.545, z - .15)])[0], .045, .0, .07)
            stem(carve, X, q([(.16, z - .32), (.3, z - .25), (.42, z - .18)]), [.03, .05], 0, .04); leaf(carve, X, *q([(.45, z - .33), (.6, z - .28)]), .1, 0, .04); leaf(carve, X, *q([(.7, z - .03), (.5, z + .08)]), .07, .02, .05)
            stem(carve, X, q([(.3, z + .1), (.4, z + .16), (.44, z + .27), (.38, z + .36), (.3, z + .33), (.31, z + .26)]), [.03, .06, .04], 0, .05)
            for x, y, r in ((.56, .33, .05), (.64, .36, .05), (.74, .35, .05), (.6, .24, .045), (.7, .24, .045), (.66, .14, .04), (.77, .18, .045), (.5, .2, .045), (.77, .06, .035)): berry(carve, X, *q([(x, z + y)])[0], r, 0, .05, 5)
            for i in range(5): berry(carve, X, *q([(.66, z - .08 - .075 * i)])[0], .022, .03, .045, 4)
        both(half_)
    def basin(X, z):
        """A fluted basin of leaves on two dolphins tied with drapery: over the upper window."""
        frame(stone, X, -.87, .87, z - .42, z + .46, .05, -.05, .04)
        loft(carve, [[X.P(r * math.cos(t), z + y, .005 + r * .55 * math.sin(t)) for t in np.linspace(0, math.pi, 7)] for r, y in ((.03, -.06), (.05, -.03), (.03, 0), (.09, .03), (.17, .1), (.2, .14), (.18, .16), (.19, .26), (.22, .3), (.22, .33))])
        for i in range(-4, 5): leaf(carve, X, (i * .05, z + .33), (i * .062, z + .47 - .012 * i * i / 2), .05, .03, .05)
        for h in (0, .045, .09): stem(carve, X, [(x, z - .17 + h * .8 + (.16 - h * .4) * (x / .33) ** 2) for x in np.linspace(-.33, .33, 9)], [.03, .055, .03], .01 + h * .2, .06)
        X.box(carve, -.11, .11, z - .3, z - .24, 0, .09)
        def half_(q):
            X.box(carve, *sorted(x for x, _ in q([(.2, 0), (.26, 0)])), z + .2, z + .28, 0, .07)
            stem(carve, X, q([(.3, z - .0), (.4, z - .08), (.5, z - .06), (.55, z + .04), (.5, z + .14), (.4, z + .15), (.33, z + .1)]), [.05, .11, .1, .05], 0, .09); berry(carve, X, *q([(.43, z + .05)])[0], .05, .02, .07)
            stem(carve, X, q([(.14, z - .27), (.3, z - .28), (.47, z - .25), (.58, z - .14), (.62, z + .02), (.59, z + .18), (.6, z + .3), (.67, z + .35), (.71, z + .3)]), [.03, .06, .06, .05, .05, .03], 0, .05)
            leaf(carve, X, *q([(.35, z + .2), (.5, z + .36)]), .12, 0, .05); [berry(carve, X, *q([(x, z + y)])[0], .045, .01, .05, 5) for x, y in ((.42, .33), (.5, .37), (.56, .31))]; leaf(carve, X, *q([(.2, z + .06), (.3, z + .17)]), .07, 0, .05)
            leaf(carve, X, *q([(.15, z - .22), (.42, z - .2)]), .07, 0, .04); leaf(carve, X, *q([(.4, z - .24), (.5, z - .12)]), .08, 0, .04)
            for y in (.07, -.07): [leaf(carve, X, *q([(.71, z + y), (.71, z + y + s * .07)]), .09, 0, .04) for s in (-1, 1)]
            stem(carve, X, q([(.55, z - .22), (.66, z - .2), (.72, z - .24)]), [.02, .03], 0, .03)
        both(half_)
    lyre(C, -2.98); basin(C, .87 - .15)
    def spray(X, c, z):
        """A narrow spray of leaves in a diamond of stems."""
        Y = X.moved(u=c, w=z)
        both(lambda q: (stem(carve, Y, q([(.09, .28), (.05, .33), (.02, .28), (.06, .2), (.1, .1), (.04, 0), (0, -.06)]), [.02, .03, .02], 0, .035), stem(carve, Y, q([(.0, .02), (.09, -.08), (.05, -.2), (.03, -.28), (.07, -.33), (.1, -.28)]), [.02, .03, .02], 0, .035), leaf(carve, Y, *q([(0, -.05), (.1, .02)]), .06, 0, .035), leaf(carve, Y, *q([(0, -.12), (.09, -.16)]), .05, 0, .03)))
        leaf(carve, Y, (0, .02), (0, .2), .08, 0, .045); leaf(carve, Y, (0, -.04), (0, -.3), .07, 0, .045); frame(stone, Y, -.19, .19, -.5, .47, .035, -.05, .03)
    for s in (-1, 1): spray(C, s * 1.435, .76); spray(C, s * 1.435, -2.98); spray(C, s * 3.3, -2.98)

    # the columns: smooth shafts in three drums, on bases that stand on the balcony's pedestals
    AXIS_D, r0, r1 = -.38, .36, .295
    for e in (-1, 1):
        for u in (2.36, 4.22):
            X = at(e * u, d=AXIS_D); X.box(stone, -.46, .46, BAL, -5.78, -.46, .46); turned(stone, X, [(.44, -5.78), (.47, -5.74), (.47, -5.68), (.42, -5.65), (.4, -5.62), (.42, -5.59), (.42, -5.56), (.37, -5.52)], 20)
            ent = lambda z: r0 - (r0 - r1) * max(0, (z + 5.5) / 5.4) ** 1.7
            for a, b, m in ((-5.52, -3.72, stone), (-3.71, -1.80, stone2), (-1.79, -.18, stone)): turned(m, X, [(ent(z), z) for z in np.linspace(a, b, 3)], 20)
            turned(stone, X, [(r1 - .01, -3.75), (r1 - .01, -.15)], 8)
            turned(stone, X, [(r1, -.18), (r1 + .025, -.16), (r1 + .025, -.13), (r1, -.11), (r1 - .01, .06), (r1 + .03, .12), (r1 + .05, .18)], 20); X.box(stone, -.34, .34, .17, .25, -.36, .36)
            sweep(stone, X, [(-.33, -.35), (-.33, .35), (.33, .35), (.33, -.35)], [(-.3, .28), (.02, .28), (.05, .33), (.08, .36), (.08, .41), (-.3, .41)])
            for s in (-1, 1):                                                                                # each volute rolls from front to back, and its spiral shows on both faces
                v = [(s * .315 + .145 * math.cos(t), .105 + .145 * math.sin(t)) for t in (np.arange(12) + .5) * math.pi / 6]; X.relief(stone, Polygon(v), .36, -.36)
                stem(stone, X, [(s * x, z) for x, z in [(0, .27), (.2, .262)] + curl(.315, .105, .135, 88, -2.0, 17, .2)], [.035, .035, .03, .022], .355, .035); berry(stone, X, s * .315, .105, .03, .36, .03)
            for i in range(-2, 3): leaf(carve, X, (i * .055, .2), (i * .065, .09), .055, .33, .035)
            for i in range(-2, 3): leaf(carve, X, (i * .02, -.1), (.16 * math.sin(i * .6), -.1 + .17 * math.cos(i * .6)), .05, r1 - .015, .03)
    # the balcony: pedestals under the columns and windows, and turned balusters between them
    PED = [(-.2, -6.83), (.0, -6.83), (.0, -6.2), (.03, -6.18), (.05, -6.1), (.09, -6.06), (.09, -5.99), (.06, -5.95), (-.2, -5.9)]
    def pedestal(c, h, hole=None):
        if hole: [W.box(stone, *sorted((c + s * h, c + s * hole)), -6.83, -5.9, -.1, .3) for s in (-1, 1)]; W.box(stone, c - hole, c + hole, -6.10, -5.9, .0, .3)
        else: W.box(stone, c - h, c + h, -6.83, -5.9, -.9, .3)
        sweep(stone, W, [(c - h, -.1), (c - h, .3), (c + h, .3), (c + h, -.1)], [(-.05, -6.16), (.03, -6.16), (.05, -6.09), (.09, -6.05), (.09, -5.98), (.06, -5.94), (-.05, -5.88)])
    for e in (-1, 1): [pedestal(e * u, .49) for u in (2.36, 4.22)]; pedestal(e * 6.22, .94, .62)
    def baluster(t, Y, s): loft(t, [[Y.P(r * math.cos(a), z, r * math.sin(a)) for a in (np.arange(6) + .5) * math.pi / 3] for r, z in ((.05, -6.82), (.05, -6.76), (.03, -6.7), (.055, -6.55), (.05, -6.48), (.028, -6.3), (.045, -6.22), (.045, -6.14), (.045, -6.1))])
    dark2 = p('#6d5c44')
    for u0, u1, n in ((-1.84, 1.84, 24), (2.88, 3.7, 5), (-3.7, -2.88, 5), (5.62, 6.82, 8), (-6.82, -5.62, 8)):
        repeat(stone, W.moved(d=.17), u0, u1, (u1 - u0) / n, baluster); W.box(dark2, u0, u1, -6.84, -6.0, -.9 if abs(u0 + u1) < 9 else -.1, -.02 if abs(u0 + u1) < 9 else -.03)
        if abs(u0 + u1) < 9: W.box(stone, u0, u1, -6.1, -5.96, .05, .28); sweep(stone, W, [(u0, .22), (u1, .22)], [(-.2, -6.0), (.04, -6.0), (.08, -5.97), (.08, -5.92), (-.2, -5.88)]); W.box(stone, u0, u1, -5.98, -5.9, -.9, .1)
    for e in (-1, 1): lay(W, sorted((e * 7.16, e * 8.0)), -6.83, -6.2, end=(8.0, 1) if e > 0 else (-8.0, -1)); lay(W, sorted((e * 4.71, e * 5.28)), -6.83, -6.2)
    lay(N, [east, -8.0], -6.83, -6.2); lay(K, [-half + .01, half - .01], -6.83, -6.2, size=1.0); lay(L, [0, 1.2, 2.4, 3.6, 5.0, 6.9], -6.83, -6.2)
    W.box(joint, -8.0, 8.0, -7.34, -6.82, S, -.02)

    # ================================================================ the arch
    zc, ro, ri = 1.85, 2.36, 2.03; arc = lambda r, n=25, c=zc, a0=0, a1=180: [(r * math.cos(t), c + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]
    ringed = lambda r0, r1, c=zc: Polygon([(r1, 1.5)] + arc(r1, c=c) + [(-r1, 1.5), (-r0, 1.5)] + arc(r0, c=c)[::-1] + [(r0, 1.5)])
    half_plane = [rect(0, -9, 9, 9), rect(-9, -9, 0, 9)]
    def ring(m, X, r0, r1, d1, d0, c=zc, n=24):
        """A ring of the arch as stones side by side, so that it holds its shape far off."""
        t = np.radians(np.linspace(0, 180, n + 1))
        for a, b in zip(t, t[1:]): X.relief(m, Polygon([(r1 * math.cos(a), c + r1 * math.sin(a)), (r1 * math.cos(b), c + r1 * math.sin(b)), (r0 * math.cos(b), c + r0 * math.sin(b)), (r0 * math.cos(a), c + r0 * math.sin(a))]), d1, d0)
        for s in (-1, 1): X.box(m, *sorted((s * r0, s * r1)), 1.45, c, d0, d1)
    band = union_all([rect(-2.5, 1.5, 2.5, 4.46)]).difference(Polygon(arc(ro - .02) + [(-ro + .02, 1.4), (ro - .02, 1.4)]))
    for h in half_plane: W.relief(p('#937b5a'), band.intersection(h).simplify(.001), -.06, S)
    for h in half_plane: W.relief(stone, ringed(ri, ro + .02).intersection(h), -.02, S); W.relief(stone, ringed(ri + .01, ri + .19).intersection(h), .03, -.1); W.relief(stone, ringed(ro - .1, ro).intersection(h), .07, -.1)
    for t in np.radians(np.arange(3, 178, 3.1)): berry(stone, W, (ri + .22) * math.cos(t), zc + (ri + .22) * math.sin(t), .018, -.02, .035, 4)          # the bead round it
    W.box(stone, -2.5, 2.5, 4.24, 4.31, -.3, .0)
    X = W; X.relief(stone, Polygon([(-.2, 3.74), (.2, 3.74), (.265, 4.36), (-.265, 4.36)]), .17, -.5); X.box(stone, -.3, .3, 4.36, 4.47, -.1, .24)          # the keystone: a scroll under a leaf
    for s in (-1, 1): stem(carve, X, [(s * x, z) for x, z in curl(.17, 4.27, .075, 90, 1.2)], [.04, .025], .16, .05)
    for i in range(-1, 2): leaf(carve, X, (i * .04, 4.3), (i * .09, 3.85), .12, .16, .06)
    # the fan window under it, in a ring of its own
    V = at(0, d=D); rw, zw = 1.64, 1.70
    for h in half_plane: V.relief(stone, Polygon(arc(ri + .02, c=zc) + [(-ri - .02, 1.5), (ri + .02, 1.5)]).difference(Polygon(arc(rw, c=zw) + [(-rw, 1.4), (rw, 1.4)])).intersection(h).simplify(.001), -.02, -.5)
    V.relief(gl, Polygon(arc(rw + .05, 17, zw)), -.14, -.5); rib = p('#7a6852')
    for r0_, r1_, dd in ((1.56, 1.66, .03), (.92, 1.1, .04), (.34, .4, 0)): [V.relief(rib, Polygon(arc(r1_, 13, zw, a, a + 90) + arc(r0_, 13, zw, a, a + 90)[::-1]), dd - .05, -.3) for a in (0, 90)]
    for i in range(1, 8): t = math.pi * i / 8; V.relief(rib, LineString([(.38 * math.cos(t), zw + .38 * math.sin(t)), (.95 * math.cos(t), zw + .95 * math.sin(t))]).buffer(.018, cap_style='flat'), -.08, -.3)
    for i in range(0, 17): t = math.pi * i / 16; V.relief(rib, LineString([(1.08 * math.cos(t), zw + .02 + 1.08 * math.sin(t)), (1.6 * math.cos(t), zw + .02 + 1.6 * math.sin(t))]).buffer(.012, cap_style='flat'), -.09, -.3)
    for r in (1.24, 1.42): [V.relief(rib, Polygon(arc(r + .011, 13, zw, a, a + 90) + arc(r - .011, 13, zw, a, a + 90)[::-1]), -.095, -.3) for a in (0, 90)]
    # eight-sided coffers in its soffit
    for i in range(9):
        t = math.pi * (i + .5) / 9; Y = W.moved(u=(ri - .0) * math.cos(t), w=zc + (ri - .0) * math.sin(t)); n_ = np.array([-math.cos(t), -math.sin(t)]); tt = np.array([-n_[1], n_[0]])
        for rr, rq, h in ((.27, .21, .03),):
            a = (np.arange(8) + .5) * math.pi / 4; pt = lambda r, h: [W.P(ri * math.cos(t) + n_[0] * h + tt[0] * r * math.cos(x), zc + ri * math.sin(t) + n_[1] * h + tt[1] * r * math.cos(x), -.43 + r * math.sin(x)) for x in a]
            o0, o1, i1, i0 = pt(rr, -.05), pt(rr, h), pt(rq, h), pt(rq, -.05); v = np.array([*o0, *o1, *i1, *i0]); f = []
            for j in range(8):
                k = (j + 1) % 8
                for A, B_ in ((0, 8), (8, 16), (16, 24), (24, 0)): f += [(A + j, A + k, B_ + k), (A + j, B_ + k, B_ + j)]
            m_ = stone; f = np.array(f); e_ = v[f] - v.mean(0); vol = np.einsum('ij,ij->i', e_[:, 0], np.cross(e_[:, 1], e_[:, 2])).sum(); m_.add(v, f if vol > 0 else f[:, ::-1])

    # ================================================================ the carved panels of the top floor
    def hood(c, h, z1=4.13):
        """What frames a sunk panel: a moulded head, and a plain bead down each side."""
        sweep(stone, W, [(c - h, -.08), (c + h, -.08)], [(-.05, z1 - .02), (.05, z1 - .02), (.09, z1 + .03), (.12, z1 + .05), (.12, z1 + .09), (-.05, z1 + .1)]); [W.box(stone, *sorted((c + s * h, c + s * (h - .035))), 1.55, z1, -.2, .0) for s in (-1, 1)]
    P0 = -.06; ground = p('#937b5a')
    for X, c, h in [(W, e * u, q) for e in (-1, 1) for u, q in ((3.27, .735), (4.87, .23), (7.5, .23))] + [(L, .87, .23), (L, 3.87, .23)]: X.box(ground, c - h, c + h, 1.52, 4.14, -.3, P0)
    def trophy(c):
        """The large panels: a cartouche holding a burning lamp, hung with a garland between two shells, in scrolls that end in acanthus."""
        hood(c, .77); X = at(c, d=P0); h = .06
        for i in range(-2, 3): X.relief(carve, Polygon([(-.13 + .0, 3.24), (.13, 3.24), (.09, 3.2), (-.09, 3.2)]), .08, 0) if i == 0 else None
        X.relief(carve, Polygon([(.15, 3.66), (.09, 3.5), (.2, 3.36), (.32, 3.32), (.29, 3.1), (.3, 2.95), (.17, 2.72), (.17, 2.56), (.0, 2.44), (-.17, 2.56), (-.17, 2.72), (-.3, 2.95), (-.29, 3.1), (-.32, 3.32), (-.2, 3.36), (-.09, 3.5), (-.15, 3.66)]), .035, -.05)          # the cartouche's field
        X.box(carve, -.16, .16, 3.6, 3.66, 0, .09)
        loft(carve, [[X.P(r * math.cos(t), z, .03 + r * .5 * math.sin(t)) for t in np.linspace(0, math.pi, 6)] for r, z in ((.02, 2.52), (.05, 2.6), (.04, 2.72), (.05, 2.76), (.045, 3.0), (.07, 3.1), (.1, 3.14), (.1, 3.2), (.15, 3.26), (.15, 3.3), (.1, 3.31))])
        for x, z, w in ((0, 3.55, .09), (-.1, 3.46, .07), (.1, 3.46, .07), (-.05, 3.5, .06), (.05, 3.5, .06)): leaf(carve, X, (x * .3, 3.29), (x, z), w, .04, .07)
        for z in (3.05, 2.9): stem(carve, X, [(-.12, z + .04), (0, z), (.12, z + .04)], [.02, .03, .02], .08, .03)
        for i in range(-3, 4): berry(carve, X, i * .085, 3.72 + .018 * i * i, .05, .03, .07, 6)                # the garland
        for i in range(-2, 3): leaf(carve, X, (i * .03, 2.05), (i * .1, 2.44 - .05 * i * i), .1, .0, .07)
        berry(carve, X, 0, 1.88, .06, 0, .07, 6, .1); leaf(carve, X, (0, 2.06), (0, 2.5), .09, .03, .07)
        def half_(q):
            f = lambda *a: q(list(a)); B_ = lambda x, z, r, hh=.07, n=6: berry(carve, X, *f((x, z))[0], r, 0, hh, n)
            for i in range(7): t = math.pi * i / 6; leaf(carve, X, *f((.52 + .04 * math.cos(t), 3.92 + .03 * math.sin(t)), (.52 + .165 * math.cos(t), 3.93 + .17 * math.sin(t))), .075, 0, .06)          # the shell
            B_(.52, 3.89, .05, .09); B_(.18, 3.94, .08, .09); leaf(carve, X, *f((.24, 3.85), (.28, 4.0)), .06, 0, .05); leaf(carve, X, *f((.13, 3.85), (.08, 4.0)), .06, 0, .05); B_(.3, 3.8, .05, .07)
            B_(.4, 3.86, .05, .07)
            stem(carve, X, f((.34, 3.78), (.48, 3.82), (.62, 3.76), (.7, 3.62), (.68, 3.47), (.58, 3.39), (.45, 3.4), (.37, 3.5), (.39, 3.61), (.48, 3.67), (.56, 3.63), (.56, 3.55), (.49, 3.52)), [.05, .09, .1, .09, .05], 0, .09); leaf(carve, X, *f((.62, 3.72), (.72, 3.84)), .08, 0, .06)
            stem(carve, X, f((.12, 3.62), (.13, 3.5), (.2, 3.4), (.33, 3.35)), [.05, .06], .02, .06); leaf(carve, X, *f((.2, 3.42), (.24, 3.58)), .08, .02, .05); leaf(carve, X, *f((.66, 3.42), (.72, 3.2)), .08, 0, .06)
            stem(carve, X, f((.33, 3.34), (.31, 3.15), (.31, 2.98)), [.05, .05], .0, .06); stem(carve, X, f((.31, 2.97), (.2, 2.82), (.165, 2.68), (.2, 2.58)), [.03, .08, .05], .01, .08)
            X.relief(carve, Polygon(f((.33, 3.33), (.44, 3.36), (.42, 3.2), (.46, 3.04), (.34, 3.03))), .06, 0); stem(carve, X, f((.37, 3.3), (.38, 3.06)), [.02, .02], .06, .02)
            leaf(carve, X, *f((.53, 3.3), (.53, 3.02)), .1, .0, .09); [B_(x, z, r) for x, z, r in ((.43, 3.03, .045), (.64, 3.03, .045), (.53, 2.98, .04), (.47, 2.76, .05), (.62, 2.76, .05))]; leaf(carve, X, *f((.53, 2.97), (.53, 2.74)), .1, .0, .08)
            stem(carve, X, f((.27, 2.8), (.35, 2.72), (.28, 2.66), (.36, 2.6)), [.03, .04, .03], 0, .05)
            stem(carve, X, f((.68, 2.3), (.72, 2.45), (.7, 2.62), (.6, 2.72), (.47, 2.7), (.41, 2.58), (.48, 2.48), (.58, 2.5), (.6, 2.58)), [.05, .07, .08, .05], 0, .08); B_(.53, 2.58, .06, .09)
            stem(carve, X, f((.22, 2.57), (.27, 2.45), (.36, 2.37), (.5, 2.36), (.62, 2.42)), [.04, .05, .04], 0, .06); B_(.2, 2.6, .05, .08); B_(.67, 2.31, .05, .08)
            stem(carve, X, f((.66, 2.27), (.56, 2.12), (.44, 2.0), (.3, 1.9), (.14, 1.86)), [.07, .07, .05], .0, .07); stem(carve, X, f((.68, 2.18), (.7, 2.02), (.62, 1.88), (.48, 1.82), (.3, 1.82)), [.04, .06, .05], 0, .06)
            B_(.43, 2.18, .08, .1); stem(carve, X, f(*curl(.43, 2.13, .13, 30, -.8)), [.05, .03], 0, .07); leaf(carve, X, *f((.55, 1.9), (.7, 1.82)), .07, 0, .05)
            B_(.17, 2.27, .05, .07); B_(.25, 2.17, .05, .07); leaf(carve, X, *f((.1, 2.1), (.26, 2.3)), .08, 0, .06); berry(carve, X, *f((.08, 1.98))[0], .07, 0, .1, 6)
        both(half_)
    def candelabrum(c, W=W):
        """The narrow strips: a basin of flowers over scrolls, and a second under it."""
        X = W.moved(u=c, d=P0)
        for i, (x, z) in enumerate(((0, 4.05), (-.1, 4.01), (.1, 4.01), (-.05, 3.94), (.05, 3.94), (-.16, 3.93), (.16, 3.93), (0, 2.52), (-.06, 2.44), (.06, 2.44), (0, 2.37))): berry(carve, X, x, z, .05, 0, .07, 5)
        for z, r in ((3.78, .16), (1.99, .15)): loft(carve, [[X.P(r * q * math.cos(t), z + y, r * .5 * q * math.sin(t)) for t in np.linspace(0, math.pi, 6)] for q, y in ((.35, -.1), (.9, -.03), (1, .03), (1.05, .07), (1.05, .1))])
        X.box(carve, -.19, .19, 2.86, 2.92, 0, .08); X.box(carve, -.13, .13, 2.94, 2.97, 0, .06); leaf(carve, X, (0, 3.5), (0, 3.2), .1, 0, .06); leaf(carve, X, (0, 2.84), (0, 2.62), .12, 0, .07); leaf(carve, X, (0, 1.9), (0, 1.76), .12, 0, .06)
        both(lambda q: (stem(carve, X, q([(.05, 3.64), (.13, 3.62), (.18, 3.52), (.16, 3.38), (.09, 3.26), (.05, 3.15), (.08, 3.02), (.14, 2.99), (.16, 3.05)]), [.03, .05, .04, .03], 0, .05), leaf(carve, X, *q([(.03, 3.58), (.15, 3.47)]), .09, 0, .06),
                        stem(carve, X, q([(.03, 2.83), (.1, 2.82), (.17, 2.76), (.17, 2.67), (.11, 2.64), (.08, 2.7), (.12, 2.74)]), [.04, .06, .04], 0, .06), berry(carve, X, *q([(.16, 2.56)])[0], .03, 0, .05, 5), berry(carve, X, *q([(.15, 2.4)])[0], .03, 0, .05, 5),
                        stem(carve, X, q([(.02, 2.27), (.08, 2.32), (.16, 2.3), (.18, 2.21), (.13, 2.16), (.09, 2.21)]), [.05, .07, .04], 0, .07), leaf(carve, X, *q([(.05, 1.86), (.17, 1.8)]), .07, 0, .05), stem(carve, X, q([(.17, 2.1), (.17, 1.92)]), [.03, .02], 0, .04)))
        hood(c, .265) if W is W0 else None
    W0 = W
    def spandrel(s):
        """Either side of the arch: a wreath, and a stem that runs each way from it along the curve, scroll by scroll."""
        X = at(0, d=P0); q = lambda *a: [(s * x, z) for x, z in a]
        for i in range(11): t = 2 * math.pi * i / 11; berry(carve, X, s * (2.05 + .14 * math.cos(t)), 3.82 + .14 * math.sin(t), .045, 0, .08, 5)
        berry(carve, X, s * 2.05, 3.82, .1, .0, .05, 8); leaf(carve, X, *q((1.95, 3.95), (2.0, 4.1)), .08, 0, .05); leaf(carve, X, *q((2.18, 3.95), (2.28, 4.08)), .08, 0, .06); leaf(carve, X, *q((2.2, 3.72), (2.3, 3.6)), .07, 0, .05)
        stem(carve, X, q((1.88, 3.66), (1.72, 3.72), (1.58, 3.84), (1.57, 3.97), (1.67, 4.02), (1.76, 3.95), (1.72, 3.87)), [.04, .08, .07, .03], 0, .07); stem(carve, X, q((1.57, 3.87), (1.48, 3.97), (1.4, 4.02), (1.32, 3.98), (1.34, 3.92), (1.4, 3.94)), [.03, .04, .03], 0, .05); stem(carve, X, q((1.36, 4.02), (1.22, 4.0), (1.14, 4.04)), [.03, .02], 0, .04)
        stem(carve, X, q((1.95, 3.62), (2.0, 3.45), (2.12, 3.34), (2.24, 3.36), (2.27, 3.48), (2.18, 3.55), (2.12, 3.48)), [.04, .08, .07, .03], 0, .07); stem(carve, X, q((2.14, 3.32), (2.25, 3.26), (2.28, 3.15), (2.22, 3.09), (2.17, 3.15), (2.22, 3.19)), [.03, .04, .03], 0, .05); stem(carve, X, q((2.27, 3.1), (2.27, 2.95), (2.3, 2.85)), [.03, .02], 0, .04)
        for a, b, w in (((1.62, 3.9), (1.74, 3.74), .1), ((2.05, 3.42), (2.2, 3.46), .09), ((1.62, 4.0), (1.52, 4.08), .07), ((1.74, 3.98), (1.84, 4.07), .07), ((1.66, 3.78), (1.84, 3.78), .08), ((1.52, 3.94), (1.44, 3.86), .06), ((1.42, 4.0), (1.5, 4.08), .05), ((1.28, 4.0), (1.2, 3.93), .05),
                        ((2.12, 3.36), (2.02, 3.28), .07), ((2.24, 3.52), (2.31, 3.6), .07), ((2.06, 3.56), (2.2, 3.62), .08), ((2.2, 3.28), (2.12, 3.2), .05), ((2.27, 3.06), (2.2, 2.98), .05), ((1.92, 3.98), (1.86, 4.1), .07), ((2.06, 3.97), (2.1, 4.11), .07), ((2.2, 3.86), (2.33, 3.88), .07)): leaf(carve, X, *q(a, b), w, 0, .055)
        sweep(stone, W, [(-2.4, -.08), (-.95, -.08)] if s < 0 else [(.95, -.08), (2.4, -.08)], [(-.05, 4.1), (.05, 4.1), (.09, 4.15), (.12, 4.17), (.12, 4.21), (-.05, 4.23)])
    for e in (-1, 1): trophy(e * 3.27); candelabrum(e * 4.87); candelabrum(e * 7.5); spandrel(e)
    candelabrum(.87, L); candelabrum(3.87, L)

    # ================================================================ over the cornice: the balustrade, the attic with the name, scrolls and urns
    for s in (-1, 1): W.box(stone, *sorted((s * 1.83, s * 2.72)), 5.5, 7.5, -.95, -.02); sweep(stone, W, [(s * 2.275 - .44, -.9), (s * 2.275 - .44, -.05), (s * 2.275 + .44, -.05), (s * 2.275 + .44, -.9)], [(-.05, 7.44), (.03, 7.44), (.06, 7.5), (.06, 7.56), (-.05, 7.6)]); W.box(stone, s * 2.275 - .42, s * 2.275 + .42, 7.5, 7.6, -.9, -.06)
    W.box(stone, -1.84, 1.84, 5.5, 5.72, -.45, -.1)
    repeat(stone, W.moved(d=-.28), -1.83, 1.83, .305, lambda t, Y, s: loft(t, [[Y.P(r * math.cos(a), z, r * math.sin(a)) for a in (np.arange(8) + .5) * math.pi / 4] for r, z in ((.09, 5.72), (.09, 5.8), (.055, 5.86), (.1, 6.08), (.09, 6.2), (.05, 6.5), (.08, 6.64), (.08, 6.72), (.1, 6.73), (.1, 6.79))]))
    A = at(0, d=-1.0); top = [(u, 9.3 + .09 * (1 - (u / 2.62) ** 2)) for u in np.linspace(2.62, -2.62, 13)]
    for h in half_plane: A.relief(stone, Polygon([(3.27, 7.0), (3.27, 9.05), (2.62, 9.05), *top, (-2.62, 9.05), (-3.27, 9.05), (-3.27, 7.0)]).intersection(h.buffer(0) if h.bounds[0] == 0 else h).simplify(.0005), 0, -.5)
    sweep(stone, A, [(-3.27, 0), (3.27, 0)], [(-.05, 8.96), (.03, 8.96), (.06, 9.0), (.06, 9.05), (-.05, 9.07)]); W.box(stone, -4.85, 4.85, 7.0, 8.02, -1.5, -.98); A.box(stone, -1.72, 1.72, 8.14, 8.2, -.1, .03)
    letters(stone, lambda x: at(x, d=-1.0, w=8.3), 'THE.REGENT', .42, -.02, .05, .24)
    for s in (-1, 1):
        q = lambda *a: [(s * x, z) for x, z in a]
        for pts, w in ((((3.3, 8.2), (3.32, 8.42), (3.5, 8.55), (3.75, 8.52), (3.98, 8.4), (4.18, 8.22), (4.38, 8.12), (4.58, 8.12), (4.72, 8.22), (4.74, 8.36), (4.66, 8.45), (4.54, 8.43), (4.48, 8.34), (4.54, 8.26), (4.62, 8.29)), [.12, .14, .12, .11, .09, .05]), (((3.3, 8.25), (3.36, 8.1), (3.5, 8.04), (3.65, 8.11), (3.68, 8.25), (3.6, 8.36), (3.48, 8.35), (3.44, 8.26), (3.5, 8.2)), [.11, .1, .09, .05])): stem(stone, at(0, d=-1.1), q(*pts), w, 0, .09); stem(stone, at(0, d=-1.1, turn=0), q(*pts), w, -.25, .25)
        A.relief(stone, Polygon(q((3.27, 8.0), (4.7, 8.0), (4.55, 8.12), (4.3, 8.14), (4.1, 8.28), (3.8, 8.5), (3.5, 8.5), (3.27, 8.3))), -.14, -.35); [leaf(carve, A, *q((3.72, 8.34), (3.78 + .1 * k, 8.07 + .06 * k)), .12, -.14, .06) for k in range(3)]
    def urn(X, z, d):
        """A two-handled urn: a fluted foot, a bowl carved all over with scrolls and shields, a plain shoulder, a carved neck, and a wide lip."""
        prof = [(.2, z), (.2, z + .05), (.13, z + .1), (.16, z + .14), (.3, z + .26), (.395, z + .42), (.42, z + .6), (.4, z + .74), (.34, z + .86), (.27, z + .93), (.245, z + 1.0), (.25, z + 1.12), (.3, z + 1.24), (.36, z + 1.3), (.36, z + 1.35), (.28, z + 1.36)]
        turned(stone, X, prof, 14, d=d)
        for k in range(8):                                                                                   # round the bowl a shield and a pair of scrolls by turns
            t = k * 45; c = math.radians(t); Y = X.moved(u=.405 * math.sin(-c), d=d + .405 * math.cos(c), turn=t)
            if k % 2: stem(stone, Y, [(.0, z + .82), (.1, z + .72), (.11, z + .56), (.0, z + .38), (-.11, z + .56), (-.1, z + .72), (0, z + .82)], [.045, .045], -.02, .05); [stem(stone, Y, [(-.07, z + .7 - h), (.07, z + .67 - h)], [.03, .03], -.02, .04) for h in (0, .08, .16)]
            else: [(stem(stone, Y, [(s * x, y) for x, y in curl(.075, z + .62, .07, 100, -1.2)], [.04, .03], -.02, .05), stem(stone, Y, [(s * x, y) for x, y in curl(.07, z + .44, .06, 260, 1.1)], [.035, .025], -.05, .05), berry(stone, Y, s * .07, z + .77, .05, -.03, .05, 6)) for s in (-1, 1)]
        for k in range(6): t = k * 60; c = math.radians(t); Y = X.moved(u=.25 * math.sin(-c), d=d + .25 * math.cos(c), turn=t); stem(stone, Y, curl(0, z + 1.08, .08, 90, 1.3), [.04, .025], -.02, .05)
        for s in (-1, 1): stem(stone, X.moved(d=d - .05), [(s * x, y) for x, y in ((.33, z + .8), (.42, z + .88), (.47, z + .98), (.42, z + 1.1), (.42, z + 1.28), (.46, z + 1.38), (.4, z + 1.45), (.33, z + 1.4), (.35, z + 1.32))], [.08, .07, .1, .07, .07, .06], 0, .1); stem(stone, X.moved(d=d + .05, turn=180), [(-s * x, y) for x, y in ((.33, z + .8), (.42, z + .88), (.47, z + .98), (.42, z + 1.1), (.42, z + 1.28), (.46, z + 1.38), (.4, z + 1.45), (.33, z + 1.4), (.35, z + 1.32))], [.08, .07, .1, .07, .07, .06], .1, .1)
    for s in (-1, 1): urn(at(s * 2.275), 7.58, -.42)
    K.box(stone, -.33, .33, 1.5, 1.66, -.55, .1); urn(K, 1.64, -.22)

    # ================================================================ the signs, lit at night
    white, red, neon, lamp = p('#f0ede2'), p('#c4232b'), p('#ff3b2a', LIT), p('#ffe2a0', LIT); glow = p('#fff6e6', LIT)
    G = at(-7.52, turn=90); G.box(white, .32, 1.45, -6.35, 1.35, -.13, .13); G.relief(white, Polygon([(.45, -6.35), (1.45, -6.35), (1.45, -6.7), (1.28, -6.7), (1.28, -6.85), (1.08, -6.85), (1.08, -6.95), (.8, -6.95), (.45, -6.6)]), .12, -.12)          # REGENT, on a blade that stands out from the wall: read from both ways along the street
    G.relief(white, Polygon([(.5, 1.35), (1.45, 1.35), (1.5, 1.6), (1.3, 1.72), (1.2, 1.95), (.95, 2.0), (.7, 1.9), (.6, 1.65)]), .12, -.12)
    for side in (1, -1):
        Y = at(-7.52, turn=90 if side > 0 else -90); mid_ = .9 * (1 if side > 0 else -1); Y.relief(red, Polygon([(mid_ + x, z) for x, z in ((-.38, -6.4), (.42, -6.4), (.42, -6.62), (.25, -6.8), (-.1, -6.8), (-.38, -6.5))] if side > 0 else [(mid_ - x, z) for x, z in ((-.38, -6.4), (.42, -6.4), (.42, -6.62), (.25, -6.8), (-.1, -6.8), (-.38, -6.5))]), .15, 0)
        for i, ch in enumerate('REGENT'): Z_ = lambda x, i=i: Y.moved(u=mid_ + x, w=.28 - i * 1.19); letters(neon, Z_, ch, .84, .1, .19, w=.15)
        for x in (-.28, 0, .28): Y.relief(red, Polygon([(mid_ + x - .1, 1.5), (mid_ + x + .1, 1.5), (mid_ + x * 1.25, 1.88)]), .15, 0)          # the crown over the name
        Y.box(red, mid_ - .36, mid_ + .36, 1.42, 1.52, 0, .16)
    for z in np.arange(-6.2, 1.3, .2): berry(lamp, at(-7.52, d=1.45), 0, z, .045, 0, .07, 4)
    shape = Polygon([(-.4, .05), (-.5, .15), (-.52, .33), (-.42, .48), (-.28, .5), (-.2, .62), (0, .7), (.2, .62), (.28, .5), (.42, .48), (.52, .33), (.5, .15), (.4, .05), (.4, -5.35), (.48, -5.45), (.48, -5.68), (.35, -5.8), (.2, -5.8), (.12, -5.88), (-.12, -5.88), (-.2, -5.8), (-.35, -5.8), (-.48, -5.68), (-.48, -5.45), (-.4, -5.35)])
    K.relief(red, shape, .12, -.02); rim = shape.difference(shape.buffer(-.09, join_style='mitre')).simplify(.002)
    for h in (rect(0, -9, 9, 9), rect(-9, -9, 0, 9)): K.relief(white, rim.intersection(h).simplify(.002), .2, .05)
    line = shape.buffer(-.045).exterior; [berry(glow, K, *line.interpolate(t).coords[0], .035, .2, .06, 4) for t in np.arange(0, line.length, .19)]
    for i, ch in enumerate('PLAZA'): letters(glow, lambda x, i=i: K.moved(u=x, w=-.72 - i * 1.13), ch, .86, .08, .22, w=.2)

    # ================================================================ the canopy: a broad arch between two posts, and a flat wing each side, stepping down with the street
    can, can2, gold = p(CANOPY), p(CANOPY2), p(GOLD); DC = 6.05; cu = -.85; und = p('#6a4536')
    def arc_at(u, crown, rise, half_): x = (u - cu) / half_; return crown - rise * x * x
    US = np.linspace(-6.3, 4.62, 17); tp = lambda u: arc_at(u, -7.92, .93, 5.45); bt = lambda u: arc_at(u, -8.46, 1.22, 5.45)
    for a, b in zip(US, US[1:]):                                                                             # its fascia, and the vault behind, in strips: each holds its shape at any distance
        W.relief(can, Polygon([(a, bt(a)), (b, bt(b)), (b, tp(b)), (a, tp(a))]), DC, DC - .25); W.relief(can, Polygon([(a, tp(a) - .1), (b, tp(b) - .1), (b, tp(b) + .03), (a, tp(a) + .03)]), DC + .08, DC - .3); W.relief(can, Polygon([(a, bt(a) - .02), (b, bt(b) - .02), (b, bt(b) + .07), (a, bt(a) + .07)]), DC + .06, DC - .3)
    for a, b in zip(US[::2], US[2::2]): W.relief(und, Polygon([(a, bt(a) + .02), (b, bt(b) + .02), (b, bt(b) + .3), (a, bt(a) + .3)]), DC - .25, .2); W.relief(lead, Polygon([(a, tp(a) - .3), (b, tp(b) - .3), (b, tp(b) - .12), (a, tp(a) - .12)]), DC - .25, .2)
    slope_ = lambda f, u: math.degrees(math.atan((f(u + .05) - f(u - .05)) / .1))
    def tilt(u, w, d, ang):
        """A Wall standing at (u, w, d) and leaning `ang` degrees in its own plane, for a letter on the arch."""
        Y = W.moved(u=u, w=w, d=d); t = math.radians(ang); U, V_ = Y.U.copy(), UP.copy(); c, k = math.cos(t), math.sin(t)
        class T(type(Y)):
            def P(s, u, w, d): u, w, d = (np.asarray(x, 'f8')[..., None] for x in np.broadcast_arrays(u, w, d)); return s.O + (U * c + V_ * k) * u + (V_ * c - U * k) * w + s.N * d
        Z_ = T.__new__(T); Z_.O, Z_.N, Z_.U = Y.O, Y.N, Y.U; return Z_
    def onarch(x): u = -.72 + x; w = (tp(u) + bt(u)) / 2 - .17; return tilt(u, w, DC, slope_(lambda v: (tp(v) + bt(v)) / 2, u))
    letters(gold, onarch, 'REGENT  THEATRE', .36, -.02, .05, .3)
    def flat(u0, u1, z1, z0, left):
        W.box(can, u0, u1, z0, z1, DC - .2, DC); W.box(can, u0, u1, z1 - .1, z1 + .04, DC - .25, DC + .09); W.box(can, u0, u1, z0 - .03, z0 + .07, DC - .25, DC + .06); W.box(can, *((u0, u0 + .2) if left else (u1 - .2, u1)), z0, z1, .2, DC - .2)
        W.box(und, u0 + .1, u1 - .1, z0 + .05, z0 + .2, .2, DC - .2); W.box(lead, u0 + .1, u1 - .1, z1 - .3, z1 - .15, .2, DC - .2)
    WL, WR = (-9.42, -6.92, -8.95, -9.6), (5.26, 9.4, -9.96, -10.6); flat(*WL, True); flat(*WR, False)
    letters(gold, lambda x: at(7.35 + x, d=DC, w=-10.45), 'PLAZA', .36, -.02, .05, .3)
    for c, z0 in ((-6.62, -9.78), (4.94, -10.85)):                                                             # the posts: a sunk panel with a shouldered head, and a low pyramid
        W.box(can, c - .3, c + .3, z0, -8.66, DC - .35, DC + .16); W.box(can2, c - .34, c + .34, z0 - .02, z0 + .12, DC - .38, DC + .2); W.box(can, c - .37, c + .37, -8.7, -8.58, DC - .42, DC + .24); loft(can, [[W.P(c + x * k, z, DC - .09 + y * k) for x, y in ((-.33, -.3), (.33, -.3), (.33, .3), (-.33, .3))] for k, z in ((1, -8.58), (.15, -8.42), (.05, -8.4))])
        for s in (-1, 1): W.box(can2, *sorted((c + s * .3, c + s * .2)), z0 + .15, -8.8, DC + .1, DC + .2)
        W.box(can2, c - .3, c + .3, -8.84, -8.72, DC + .1, DC + .2)
    lip = p('#a9a49a')
    def tongues(u0, u1, f):
        """The glazed tongues that hang along its edge, a metal tab between each two."""
        n = round((u1 - u0) / .215)
        for i in range(n):
            u = u0 + (u1 - u0) * (i + .5) / n; z = f(u) - .02; W.relief(lip, Polygon([(u - .085, z), (u + .085, z), (u + .085, z - .12), (u + .05, z - .19), (u - .05, z - .19), (u - .085, z - .12)]), DC + .01, DC - .03); W.box(can2, u + .09, u + .125, z - .14, z, DC - .04, DC + .03)
    tongues(-6.25, 4.6, bt); tongues(WL[0], WL[1], lambda u: WL[3]); tongues(WR[0], WR[1], lambda u: WR[3])
    def bulb(u, z, d): v = np.array([W.P(u, z, d)]) + .05 * np.array([[1, 0, 0], [-.5, .87, 0], [-.5, -.87, 0], [0, 0, -1.3], [0, 0, 1.]]); lamp.add(v, wind_outward(v, np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)])))
    for u in np.linspace(-6.0, 4.35, 19):
        for d in np.linspace(.7, 5.6, 11): bulb(u, bt(u) - .06, d)
    for q, n in ((WL, 5), (WR, 8)):
        for u in np.linspace(q[0] + .3, q[1] - .2, n):
            for d in np.linspace(.7, 5.6, 11): bulb(u, q[3] - .02, d)
    stay = p('#8f8b82', DARK)
    for u in (-5.2, -2.6, .9, 3.4): stay.beam(W.P(u, tp(u) - .05, 5.2), W.P(u, -6.95, .3), W.U, .05, .05)

    # ================================================================ the street floor: marble piers, copper showcases, and the vestibule's stairs
    marble, copper, door = p(MARBLE), p(COPPER), p('#3d2a1f'); warm, warm2, tread = p('#6f4d2b'), p('#4c3320'), p('#6f685e'); glass = p('#20262b', GLASS); cands = p('#ffcf7a', LIT)
    lo = FOOT
    low_ = at(0, d=.25); W.box(joint, east + .02, vest[0], -9.8, -7.3, S, .25 - E); W.box(joint, vest[1], 8.0, -10.5, -7.3, S, .25 - E); LOWB = [-7.3 - .62 * i for i in range(7)]
    us = np.linspace(east + .02, 8.0, 15)
    for i, (w1, w0) in enumerate(zip(LOWB, LOWB[1:])):                                                       # the wall over the canopy, in larger blocks
        x = [u + (us[1] - us[0]) * .5 * (i % 2) for u in us]; x = [us[0]] + [u for u in x if us[0] + .2 < u < 7.8] + [8.0]
        for a, b in zip(x, x[1:]):
            f0 = max(w0, -9.8 if b < vest[0] + .01 else -10.5 if a > vest[1] - .01 else max(bt(max(vest[0], min(vest[1], a))), bt(max(vest[0], min(vest[1], b)))) + .1)
            if w1 - f0 > .1: face(stone2 if (i * 7 + round(a * 3)) % 3 == 0 else stone, low_, a + .012, b - .012, f0 + .012, w1 - .012)
    for h in range(8): a, b = np.linspace(vest[0], vest[1], 9)[h:h + 2]; W.relief(joint, Polygon([(a, bt(a) + .1), (b, bt(b) + .1), (b, -7.3), (a, -7.3)]), .25 - E, S)
    for (u0, u1, z1) in ((east + .02, vest[0], -9.8), (vest[1], 8.0, -10.5)):
        for a, b in ((u0, u0 + .72), (u1 - .72, u1)):
            W.box(marble, a, b, lo, z1 + .1, -.5, .28); c = (a + b) / 2; zf = -13.55 if u0 < 0 else -14.0
            W.box(copper, c - .44, c + .44, zf, zf + 2.25, .2, .46); W.box(glass, c - .33, c + .33, zf + .14, zf + 2.05, .3, .5); W.box(copper, c - .48, c + .48, zf + 2.15, zf + 2.3, .2, .52); W.box(copper, c - .4, c + .4, zf - .14, zf, .2, .5)
        W.box(marble, u0 + .72, u1 - .72, z1 - 1.0, z1 + .1, -.5, .22); W.box(door, u0 + .72, u1 - .72, lo, z1 - 1.0, -.6, -.35); m_ = (u0 + u1) / 2; [W.box(glass, m_ + s * .42 - .33, m_ + s * .42 + .33, z1 - 3.25, z1 - 1.2, -.5, -.28) for s in (-1, 1)]
    K.box(marble, -half, half, lo, -7.3, -.6, .02); K.box(door, -.62, .62, lo, -11.6, -.3, .06)
    sign = p('#5b3a2a'); K.relief(sign, Polygon([(.72 * math.cos(t), -11.55 + .72 * math.sin(t)) for t in np.linspace(.15, math.pi - .15, 9)] + [(.5 * math.cos(t), -11.55 + .5 * math.sin(t)) for t in np.linspace(math.pi - .2, .2, 7)]), .16, -.02)
    # inside: a flight of marble between ochre walls, the doors under a band of panels, a leaded window over them, and the lanterns
    V0, V1 = vest; W.box(warm, V0 - .1, V0 + .12, lo, bt(V0) + .2, -7.1, .1); W.box(warm, V1 - .12, V1 + .1, lo, bt(V1) + .2, -7.1, .0); W.box(warm, V0, V1, -12.3, -7.5, -7.2, -6.9); W.box(warm2, V0, V1, -8.1, -7.6, -7.0, S); W.box(tread, V0, V1, lo, -13.75, -7.0, -.2)
    n = 12; prof = [(-.55, lo)] + [q for i in range(n) for q in ((-.55 - .33 * i, -13.75 + .15 * (i + 1) - .15 * (0 if i else 0)), (-.55 - .33 * (i + 1), -13.75 + .15 * (i + 1)))] + [(-7.0, -13.75 + .15 * n), (-7.0, lo)]
    Y = W.moved(u=(V0 + V1) / 2, turn=90); Y.relief(tread, Polygon(prof), (V1 - V0) / 2 - .13, -(V1 - V0) / 2 + .13)
    zl = -13.75 + .15 * n
    for i in range(10): u = V0 + .7 + (V1 - V0 - 1.4) * (i + .5) / 10; W.box(door, u - .47, u + .47, zl, zl + 2.3, -7.0, -6.8); W.box(cands if 0 else glass, u - .3, u + .3, zl + .5, zl + 2.1, -6.9, -6.76)
    W.box(warm2, V0 + .2, V1 - .2, zl + 2.35, zl + 2.95, -7.0, -6.7); W.box(warm2, cu - 2.2, cu + 2.2, zl + 3.0, zl + 4.3, -7.0, -6.82)
    for i in range(7): u = cu + (i - 3) * .6; W.box(glass, u - .23, u + .23, zl + 3.1, zl + 4.15, -6.9, -6.78)
    def lantern(u, z, d, k=1.0):
        turned(copper, W, [(.04 * k, z + .75 * k), (.2 * k, z + .62 * k), (.24 * k, z + .55 * k), (.2 * k, z + .5 * k)], 6, d=d, u=u); turned(cands, W, [(.16 * k, z + .05 * k), (.18 * k, z + .5 * k)], 6, d=d, u=u); turned(copper, W, [(.03, z - .35 * k), (.1 * k, z - .2 * k), (.3 * k, z - .02 * k), (.3 * k, z + .04 * k)], 6, d=d, u=u)
        for t in np.arange(8) * math.pi / 4: turned(cands, W, [(.02, z + .06 * k), (.035, z + .18 * k), (.008, z + .3 * k)], 4, d=d + .36 * k * math.sin(t), u=u + .36 * k * math.cos(t))
    for u in (cu - 2.9, cu + 2.9): lantern(u, zl + 2.95, -6.3, 1.0)
    lantern(cu, zl + 2.3, -4.0, 1.2); W.box(copper, cu - .02, cu + .02, zl + 3.15, -8.2, -4.02, -3.98)
    return p.models('Regent Theatre')
