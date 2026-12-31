"""Arts Centre Melbourne (Roy Grounds, 1973-84): the Theatres Building under its spire, and Hamer Hall beside the river, hand-built
as painted pieces (cities/painted.py).

The spire is an open steel shaft of eight legs that flares at its foot into a skirt. The four corner legs come down to four
nodes; from each of the four legs between them, at its foot, two tubes run down to the nodes either side. From the nodes eight pairs of
white tubes run out to the skirt's tips: two meet at each of the four low tips (north, east, south, west) and one ends at each of
the four high ones between. A lattice of gold tubes in triangles hangs from all this: four diamonds, from the shaft's foot to
the low tips, and eight wings, whose free edges arch up between the tips and curl down. The whole is the same turned half round.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the nodes, the tips, the tubes' lines and the skirt's surface, whose two
    halves agree within about 0.2 m; the shaft's plan up to 60 m; the levels and outlines of Hamer Hall's roofs and terrace.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 810427 and 813491: the plans of the two buildings' tiers.
  Vicmap aerial imagery (State of Victoria): the lattice's pattern, the skirt's outer edge and the roofs.
  Arts Centre Melbourne, media release, October 2024: 162 m above the street, of which the mast is 10 m.
  Photographs on Wikimedia Commons: "Arts Centre, Melbourne, north view 20230219 1" (the shaft's widths and bracing, the drum's levels),
    "Art Centre Spire Detail" (two: the lattice, its double edge, the pipe between the nodes), "Mantra Southbank views - top of Arts
    to MCG" (the west side) and "Hamer Hall from Princes Bridge".

The footprints give the spire's top as 159.5 m AHD, 150 m above the street. A camera fitted to the north photograph by the surveyed nodes and
tips puts it between 169 and 176 m, so the published height is used: 171.5 m AHD.
Estimated: the curl of the wings' edges (to about 1 m), the sizes of the tubes, the shaft's bracing above 60 m, and the walls on the
building's east and west sides, which the skirt hides. The lattice's triangles are the real size, about 1.5 m, but not each in its place.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.painted import Paint, DARK, GLASS, LIT, BEAM, WASH
from cities.classical import Frame, gon
from cities.sydney_landmarks import UP

SPIRE = (144.968427, -37.821463)                     # the shaft's axis; everything here is metres east and north of it, and m AHD
HALL = (144.967981, -37.820134)                      # the middle of Hamer Hall's roof
STREET, TIP, MAST = 9.5, 171.5, 10.0
# half of the skirt; the other half is this turned half round. Nodes A (north-west) and B (north-east), the tips and the shaft's feet
A, B = np.array([-6.55, 11.25, 39.8]), np.array([11.45, 7.65, 39.5])
TIP_N, TIP_E = np.array([11.9, 48.4, 21.7]), np.array([28.1, -6.6, 20.6]); TIP_NW, TIP_NE = np.array([-14.4, 32.4, 27.8]), np.array([26.0, 21.0, 28.4])
FOOT_N, FOOT_E = np.array([1.25, 5.65, 52.0]), np.array([5.7, -2.4, 52.0])
# the surface down the middle of the north and the east diamond: (metres from the axis, level)
SPINE_N = [(5.8, 52), (7, 49.7), (10, 46), (13, 42.8), (16, 40), (19, 37.8), (22, 35.8), (25, 34), (28, 32.2), (31, 30.6), (34, 29.3), (37, 28), (40, 26.6), (43, 25.3), (46, 24), (49.8, 21.7)]
SPINE_E = [(6.2, 52), (7, 48.7), (10, 42.6), (13, 38.4), (16, 34.6), (19, 31), (22, 27.4), (25, 24.4), (28.9, 20.6)]
# the shaft: (level, a corner leg's distance from the axis)
SHAFT = [(39.7, 13.2), (43, 10.7), (46, 8.8), (49, 7.3), (52, 6.2), (56, 4.85), (60, 4.15), (65, 3.75), (81, 2.95), (102, 2.45), (118, 1.95), (133, 1.6), (149, 1.12), (161.5, .55)]
CELL = 1.5                                           # a side of the lattice's triangles
GOLD, WHITE, PIPE = '#806945', '#e6e7e6', '#7d8280'      # the lattice is called gold but photographs as a dull bronze, close to the roof and walls behind it: the white steel is what stands out
BLUE = '#0a2ed0'                                     # the light on the shaft after dark, as paint: it changes in life, and is blue in most photographs
METAL, SEAM, CONC, CONC2, BASE, ROOF, PANE = '#98938a', '#5f5b55', '#aba193', '#8f867a', '#5d4c43', '#575152', '#1d252b'
turn = lambda p: np.asarray(p, 'f8') * [-1, -1, 1]


def tube(m, pts, r, k=3, r1=None):
    """A closed tube of k sides along a line of points, r thick at the start and r1 at the end."""
    p = np.asarray(pts, 'f8'); n = len(p); e = np.gradient(p, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]
    ref = np.array([0, 0, 1.]) if abs(e[:, 2]).max() < .9 else np.array([1., 0, 0]) if abs(e[:, 0]).max() < .9 else np.array([0, 1., 0])
    x = np.cross(ref, e); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(e, x); t = np.arange(k) * 2 * np.pi / k + np.pi / 2; q = np.linspace(r, r if r1 is None else r1, n)[:, None, None]
    v = (p[:, None] + q * (np.cos(t)[None, :, None] * x[:, None] + np.sin(t)[None, :, None] * y[:, None])).reshape(-1, 3); f = []
    for i in range(n - 1):
        for a in range(k): b = (a + 1) % k; u = i * k; f += [[u + a, u + b, u + k + b], [u + a, u + k + b, u + k + a]]
    for a in range(1, k - 1): f += [[0, a + 1, a], [(n - 1) * k, (n - 1) * k + a, (n - 1) * k + a + 1]]
    m.add(v, f)


def lerp(a, b, t): return a + (b - a) * t


class Skirt:
    """The gold surface as rows of points. A row is (points, how far along it each stands from 0 to 1)."""
    @staticmethod
    def rows(at, n):
        """Rows of a panel from at(s, u), n of them, each cut into CELL lengths; odd and even rows take odd and even counts, so the
        points of one stand over the gaps of the next and the lattice comes out in triangles."""
        out = []
        for i in range(n + 1):
            s = i / n; q = at(s, np.linspace(0, 1, 17)); w = float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()); c = int(round(w / CELL))
            if w < .3: c = 0
            elif c % 2 != i % 2: c = c + 1 if w / CELL > c else c - 1
            u = np.linspace(0, 1, max(c, 1 if w >= .3 else 0) + 1); out.append((at(s, u), u))
        return out
    @staticmethod
    def spine(prof, axis, r): return float(np.interp(r, [a for a, _ in prof], [z for _, z in prof]))
    @classmethod
    def diamond(k, foot, n0, n1, tip, prof, push):
        """A diamond from the shaft's foot to a low tip, in two parts that meet on the line between the nodes."""
        ax = tip[:2] / np.hypot(*tip[:2]); r0, r1 = foot[:2] @ ax, (n0 + n1)[:2] @ ax / 2; rt = tip[:2] @ ax
        def row(a, b, r, u):
            u = np.asarray(u)[:, None]; bow = 4 * u * (1 - u); q = lerp(a, b, u); mid = (a + b) / 2; out = r - mid[:2] @ ax
            z = k.spine(prof, ax, r); q[:, :2] += bow * out * ax; q[:, 2:] += bow * (z - mid[2]); return q
        upper = lambda s, u: row(lerp(foot, n0, s), lerp(foot, n1, s), lerp(r0, r1, s) + push * s, u)
        lower = lambda s, u: row(lerp(n0, tip, s), lerp(n1, tip, s), lerp(r1, rt, s) + push * (1 - s) ** 2, u)
        return [upper, lower]
    @staticmethod
    def wing(node, t0, t1, out, curl):
        """A wing from a node to the edge between two tips: `out` is how far the edge's middle stands beyond the line between them,
        and curl how far it hangs down there."""
        m = (t0 + t1) / 2; Rm = float(np.hypot(*(m - node)[:2])) + out; bend = min(curl, 3.0) * .75; arc = .85 * (curl + bend); cut = 1 - arc / (1.12 * (Rm - bend) + arc)    # rows keep their spacing round the bend
        def at(s, u):
            u = np.asarray(u); bell = 4 * u * (1 - u); e = lerp(t0, t1, u[:, None]); d = e[:, :2] - node[:2]; chord = np.hypot(*d.T); d = d / chord[:, None]
            R = chord + out * bell; Rb = R - bend * bell                     # where the edge starts to turn down
            th = max(0., (s - cut) / (1 - cut)) * math.pi / 2; r = Rb * s / cut if s <= cut else Rb + (R - Rb) * math.sin(th)
            t = r / chord; z = node[2] + (e[:, 2] - node[2]) * t + 4.7 * bell * t * t - curl * bell * (1 - math.cos(th))
            return np.column_stack([node[:2] + d * r[:, None] if np.ndim(r) else node[:2] + d * r, z])
        at.cut, at.rows = cut, int(round((1.12 * (Rm - bend) + arc) / (CELL * .92))); return at


def panels():
    """(surface, rows, free edge) for half the skirt."""
    C = turn(A); K = Skirt; n = lambda a, b, c=CELL * .92: max(3, int(round(float(np.linalg.norm(np.asarray(b) - a)) / c)))
    up, lo = K.diamond(FOOT_N, B, A, TIP_N, SPINE_N, 4.0); ue, le = K.diamond(FOOT_E, C, B, TIP_E, SPINE_E, 2.0)
    return [(up, n(FOOT_N, A), 0), (lo, n(A, TIP_N), 0), (ue, n(FOOT_E, B), 0), (le, n(B, TIP_E), 0),
            *((w, w.rows, 1) for w in (K.wing(A, TIP_N, TIP_NW, 4.0, 1.8), K.wing(B, TIP_NE, TIP_N, 6.0, 1.8), K.wing(B, TIP_E, TIP_NE, 7.0, 6.5), K.wing(A, TIP_NW, turn(TIP_E), 6.0, 6.5)))]


def spire(p, F):
    gold, white, pipe, shaft = p(GOLD), p(WHITE), p(PIPE, DARK), p(BLUE, BEAM); at = lambda q: F.O + np.asarray(q, 'f8') @ np.array([F.B, F.A, UP]); nodes = []
    T = lambda m, pts, r, k=3, r1=None: tube(m, [at(q) for q in pts], r, k, r1)
    for half in (np.asarray, turn):
        H = lambda q: np.asarray(q, 'f8') if half is np.asarray else np.asarray(q, 'f8') * [-1, -1, 1]
        for surf, n, edge in panels():
            R = Skirt.rows(surf, n); nodes += [H(q) for q, _ in R]
            for i, (q, u) in enumerate(R):
                last = i == len(R) - 1
                if len(q) > 1 and not (last and not edge) and i: T(gold, H(q), .1 if last and edge else .064)
                if last: break
                q1, u1 = R[i + 1]; a = b = 0                                               # the slanting members between this row and the next
                while True:
                    if (a, b) not in ((0, 0), (len(u) - 1, len(u1) - 1)): T(gold, H([q[a], q1[b]]), .058)
                    if a == len(u) - 1 and b == len(u1) - 1: break
                    if b == len(u1) - 1 or (a < len(u) - 1 and u[a + 1] < u1[b + 1]): a += 1
                    else: b += 1
            if edge:                                                                      # the double edge: a second line inside the first, and a zigzag to it
                e, u = R[-1]; v = (u[:-1] + u[1:]) / 2; g = surf(1., v); g += (surf(surf.cut, v) - g) * .35; g[:, :2] -= 1.1 * g[:, :2] / np.hypot(*g[:, :2].T)[:, None]
                T(gold, H(g), .095)
                for i in range(len(g)): T(gold, H([e[i], g[i]]), .062); T(gold, H([g[i], e[i + 1]]), .062)
        # the white tubes from the nodes to the tips, just under the lattice, each with a blunt nose past the last of it
        for a, b in ((A, TIP_N), (B, TIP_N), (A, TIP_NW), (B, TIP_NE), (B, TIP_E), (turn(A), TIP_E)):
            d = (b - a) / np.linalg.norm(b - a); lo = np.array([0, 0, -.3]); T(white, H([a + lo, b + lo]), .46, 6, .36); T(white, H([b + lo - d * .3, b + lo + d * .7, b + lo + d * 1.3]), .5, 6, .22)
        for f, ends in ((FOOT_N, (A, B)), (FOOT_E, (B, turn(A)))):
            for e in ends: T(shaft, H([f, e]), .36, 6, .42)
        for q in (A, B): F.plan(white, gon(*H(q)[:2], .75, 8), q[2] - .8, q[2] + .6)
        ring = [A, B, turn(A)]
        for a, b in zip(ring, ring[1:]): T(pipe, H([a - [0, 0, .7], b - [0, 0, .7]]), .24, 5)
    # ---------------------------------------------------------------- the shaft
    top = SHAFT[-1][0]; rad = lambda z: float(np.interp(z, [a for a, _ in SHAFT], [r for _, r in SHAFT])); az = lambda q: math.atan2(q[1], q[0])
    az0 = [az(B), az(FOOT_N), az(A), az(turn(FOOT_E)), az(turn(B)) + 2 * math.pi, az(turn(FOOT_N)) + 2 * math.pi, az(turn(A)) + 2 * math.pi, az(FOOT_E) + 2 * math.pi]    # corner, side, corner, ... anticlockwise
    def leg(i, z):
        r = rad(z) * (1 if i % 2 == 0 else float(np.interp(z, [52, 57, top], [1., .84, .84]))); return np.array([r * math.cos(az0[i]), r * math.sin(az0[i]), z])
    lv = [52.0]
    while lv[-1] < top - 1.2: lv.append(min(top, lv[-1] + max(1.7, 1.02 * rad(lv[-1]))))
    lv[-1] = top; thick = lambda z: float(np.interp(z, [40, 60, top], [.3, .24, .13]))
    for i in range(8):
        zs = ([39.7, 43, 46, 49] if i % 2 == 0 else []) + lv
        for z0, z1 in zip(zs[::6], zs[6::6] + [top]):                                     # in lengths, so that each keeps its thickness
            s = [z for z in zs if z0 <= z <= z1]
            if len(s) > 1: T(shaft, [leg(i, z) for z in s], thick(z0), 4, thick(z1))
        j = (i + 1) % 8
        for k, z in enumerate(lv):
            T(shaft, [leg(i, z), leg(j, z)], .6 * thick(z))
            if k + 1 < len(lv): lo, hi = (i, j) if (i + k) % 2 else (j, i); T(shaft, [leg(lo, z), leg(hi, lv[k + 1])], .6 * thick(z))
    feet = {1: FOOT_N, 3: turn(FOOT_E), 5: turn(FOOT_N), 7: FOOT_E}; nds = {0: B, 2: A, 4: turn(B), 6: turn(A)}
    for i, f in feet.items():                                                             # under the shaft's foot, rungs from the corner legs to the splayed tubes
        for j in ((i - 1) % 8, (i + 1) % 8):
            prev = None
            for t in (.3, .6): q = lerp(f, nds[j], t); c = leg(j, float(q[2])); T(shaft, [q, c], .14); prev is not None and T(shaft, [prev, q], .12); prev = c
    F.plan(shaft, gon(0, 0, .75, 8), top - .4, top + .5); T(p('#5b4a4a', DARK), [(0, 0, top), (0, 0, TIP - .3)], .2, 5, .09); F.plan(p('#ff4a36', LIT), gon(0, 0, .16, 6), TIP - .4, TIP)
    return np.concatenate(nodes)


# ---------------------------------------------------------------- the Theatres Building, from the survey's tiers
LOWER = [(28.5, 25.7), (27.6, 34.5), (25.1, 39.9), (21.3, 44.4), (13.7, 48.8), (7.9, 49.9), (-0.9, 48.6), (-8.4, 43.9), (-12.1, 39.3), (-14.4, 33.9), (-16.8, 24.3), (-18.8, 24.8), (-29.8, -21.2), (-27.5, -21.7), (-28.6, -29.9), (-26.2, -38.4),
         (-22.8, -43.2), (-18.3, -46.9), (-12.9, -49.3), (-7.0, -50.2), (1.6, -48.6), (6.7, -45.6), (10.9, -41.4), (13.7, -36.2), (14.7, -31.9), (17.0, -32.4), (20.3, -18.3), (23.1, -18.9), (29.0, 5.9), (25.7, 6.7), (28.1, 13.6), (25.9, 14.1)]
UPPER = [(23.7, 33.6), (21.4, 38.1), (15.5, 43.3), (10.6, 45.2), (5.3, 45.7), (0.2, 44.6), (-4.3, 42.2), (-7.8, 38.5), (-10.4, 32.4), (-12.6, 32.9), (-16.4, 17.0), (-21.4, 14.2), (-25.5, -3.2), (-22.6, -7.8), (-26.3, -23.3), (-24.0, -23.8), (-24.8, -29.6),
         (-22.4, -36.9), (-19.1, -40.9), (-14.8, -43.9), (-7.0, -45.8), (0.7, -44.3), (7.0, -39.8), (9.6, -35.4), (10.6, -32.1), (12.8, -32.6), (16.5, -17.1), (21.4, -14.4), (25.4, 3.1), (22.4, 7.7), (26.2, 23.7), (24.0, 24.2), (24.6, 28.6)]


def rounded(ring, step=2.0):
    """An outline's drums, drawn as curves again, and its points every step or so, anticlockwise."""
    g = Polygon(ring).buffer(2.5, 4).buffer(-5, 4).buffer(2.5, 4); e = g.exterior; n = int(e.length / step); q = np.array([e.interpolate(i / n, normalized=True).coords[0] for i in range(n)]); return q if Polygon(q).exterior.is_ccw else q[::-1]


def theatres(p, F, skirt):
    from scipy.spatial import cKDTree
    tree = cKDTree(skirt[:, :2]); metal, seam, conc, conc2, roof, pane = p(METAL), p(SEAM), p(CONC), p(CONC2), p(ROOF, DARK), p(PANE, GLASS)
    def under(b, a, gap=1.9):
        """The highest the building may stand at (b, a): clear of the lattice over it."""
        d, i = tree.query((b, a), k=4); return float(skirt[i, 2].min()) - gap if d[0] < 3 else 99.
    lower, upper = Polygon(LOWER), rounded(UPPER); at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    F.extrude(p(BASE), lower.buffer(-2.2), 7.5, 15.8); F.extrude(conc, lower, 15.7, 18.2); F.extrude(pane, Polygon(upper).buffer(-.35), 18.1, 20.0)
    # the walls of metal panels: low at the two ends, higher toward the middle, and the tiled roof rising from them to the plant room under the shaft
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    ease = lambda z: uniform_filter1d(minimum_filter1d(np.asarray(z), 7, mode='wrap'), 7, mode='wrap')          # no higher anywhere than it may be, and no notches
    rim = ease([min(float(np.interp(abs(a), [14, 45], [27.6, 24.2])), under(b, a, 2.2)) for b, a in upper]); n = len(upper); ks = (0, .12, .3, .5, .7, .86, 1.); rings = []
    top = upper * .2
    for k in ks:
        q = lerp(upper, top, k); z = ease([min(lerp(r, 37.6, k ** .92), under(*c)) for r, c in zip(rim, q)]); rings.append(np.column_stack([q, z]))
    wall = [np.column_stack([upper, np.full(n, 19.9)]), np.column_stack([upper, rim + .5]), np.column_stack([upper * .985, rim + .5]), np.column_stack([upper * .985, np.full(n, 20.1)])]; a = np.arange(n); j = (a + 1) % n
    def shell(m, rs):
        """A closed solid through rings of the same points, bottom to top, its two ends capped."""
        v = np.concatenate([[at(*c) for c in r] for r in rs]); f = [np.concatenate([np.column_stack([o + a, o + j, o + n + j]), np.column_stack([o + a, o + n + j, o + n + a])]) for o in range(0, n * (len(rs) - 1), n)]
        for r, o, up in ((rs[0], 0, 0), (rs[-1], n * (len(rs) - 1), 1)):                 # a fan from the middle, which every outline here has a clear line to
            mid = np.full(n, len(v)); v = np.vstack([v, at(*np.asarray(r).mean(0))]); f.append(np.column_stack([o + a, o + j, mid] if up else [o + j, o + a, mid]))
        m.add(v, np.concatenate(f))
    shell(metal, wall); shell(roof, [np.column_stack([rings[0][:, :2] * .98, np.full(n, 21.)]), np.column_stack([rings[0][:, :2] * .98, rim + .35])] + [r + [0, 0, .3] for i, r in enumerate(rings[1:], 1)])
    for i in range(0, n):
        b, a_ = upper[i]; d = upper[(i + 1) % n] - upper[i - 1]; t = math.degrees(math.atan2(d[1], -d[0])); o = np.array([d[1], -d[0]]) / np.hypot(*d)
        W = F.wall(b, a_, math.degrees(math.atan2(o[0], o[1])))
        if abs(a_) > 12: W.box(seam, -.05, .05, 20.0, rim[i] + .3, -.1, .06)
        else: W.box(conc, -1.05, 1.05, 18.1, min(rim[i] + .6, 25.5), -.3, .35); i % 2 and W.box(pane, -.8, .8, 20.6, 23.2, 0, .42)
    # the plant room, half in the dark of the shaft's foot
    F.block(conc2, (-5.5, 5.5, -5.5, 5.5), 36, 38.6)


# ---------------------------------------------------------------- Hamer Hall
TERRACE = [(2.7, -34.9), (13.3, -32.3), (20.4, -28.4), (27.1, -22.4), (32.6, -13.2), (34.7, -5.5), (34.6, 5.7), (31.4, 15.6), (24.8, 24.8), (18.5, 29.7), (11.5, 33.0), (3.9, 34.7), (-2.2, 34.8), (-45.2, 26.9), (-51.2, 23.7), (-55.0, 18.8), (-56.2, 14.2), (-55.3, 8.0),
           (-52.9, 4.0), (-32.6, -17.1), (-21.1, -27.6), (-17.1, -30.2), (-8.3, -34.1)]


def hamer_hall():
    F = Frame(*HALL, 0); p = Paint(1.3); beige, joint, dark, copper, copper2, brick, lawn = p('#a89b88'), p('#6f6557'), p('#1e2224', GLASS), p('#94a79c', DARK), p('#7b9086', DARK), p('#8f6754', DARK), p('#6d8748', DARK)
    R, N = 31.1, 72; t0 = 2 * math.pi / N; ring = lambda r, n=N: Polygon([(r * math.cos((i + .5) * 2 * math.pi / n), r * math.sin((i + .5) * 2 * math.pi / n)) for i in range(n)])
    T = Polygon(TERRACE).buffer(4, 6).buffer(-8, 6).buffer(4, 6)
    # the foyers' glass behind, the terrace over them with its deep edge, brick paving round the outside and a lawn to the west
    F.extrude(p('#5b5148'), T.buffer(-5.4), 7.0, 9.7); F.extrude(dark, T.buffer(-5), 9.6, 13.3); F.extrude(beige, T, 13.2, 14.6); F.extrude(beige, T.difference(T.buffer(-.45)), 14.5, 15.5); F.extrude(brick, T.buffer(-.4), 14.5, 14.75); F.extrude(lawn, T.buffer(-4.6).difference(ring(R + .6)).buffer(-.6).buffer(.6), 14.6, 15.1)
    # the drum: courses of precast concrete, a band of deep openings under its rim, windows here and there below
    # after dark lamps along the terrace wash up it, near white at the foot and deeper blue in each course above
    for z0, z1, c in ((14.5, 17.3, '#5056a5'), (17.3, 19.5, '#20257d'), (19.5, 21.8, '#0d1150'), (21.8, 25.4, '#060832')): F.extrude(p(c, WASH), ring(R), z0, z1)
    F.extrude(copper, ring(R - 1.0), 25.3, 25.6); F.extrude(copper2, ring(25.2), 25.5, 26.9)
    for r0, r1, z0, z1 in ((25.4, 24.9, 26.8, 27.2), (24.9, 12.5, 27.2, 27.65), (12.5, .3, 27.65, 27.95)): F.plan(copper, gon(0, 0, r0, 48), z0, z1, taper=r1 / r0, about=(0, 0))
    for i in range(24):
        W = F.wall(R * math.cos(t0 / 2) * math.sin(math.radians(i * 15)), R * math.cos(t0 / 2) * math.cos(math.radians(i * 15)), i * 15.0)
        for e in (-1, 0, 1):                                                              # a bay is three of the ring's flat sides
            V = F.wall(R * math.cos(t0 / 2) * math.sin(math.radians(i * 15 + e * 5)), R * math.cos(t0 / 2) * math.cos(math.radians(i * 15 + e * 5)), i * 15.0 + e * 5); h = 1.36
            for z in (17.3, 19.5, 21.8): V.box(joint, -h, h, z - .05, z + .05, -.1, .02)
            V.box(dark, -h if e > -1 else -h + .75, h if e < 1 else h - .75, 22.3, 24.0, -.1, .04)
            if e == (i * 5) % 3 - 1 and i % 5 != 2: V.box(dark, -h + .1, h - .1, 19.65, 21.2, -.1, .05)
            if e == (i * 7 + 1) % 3 - 1 and i % 4 != 1: V.box(dark, -h + .1, h - .1, 15.6, 17.1, -.1, .05)
            if e == 1: V.box(joint, h - .05, h + .05, 15, 25.3, -.1, .04)
    return p.models('Hamer Hall')


def arts_centre():
    F = Frame(*SPIRE, 0); p = Paint(1.3); skirt = spire(p, F); theatres(p, F, skirt); return p.models('Arts Centre Melbourne')
