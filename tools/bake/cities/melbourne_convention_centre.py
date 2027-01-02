"""Melbourne Convention Centre, South Wharf (Woods Bagot and NH Architecture, 2009), and the hotel that stands on its western end, the Pan Pacific, first the Hilton.

The Convention Centre is a great folded roof, pale above and black beneath, that sails seven to thirteen metres out past the glass it covers. The glass
leans outward on silver mullions two metres apart, and the black soffit comes steeply down to meet it. Toward the river the building turns a shallow
corner; there the eave of the eastern wing dips and the western wing's prow stands over it. A band of dark metal rises like a stair across the
glass beside the entrance, over a red sign. West of it a glazed block under a strip of pale stone joins it to the hotel, two slabs side by side, chequered in pale and
deep blue glass between dark bands.

Sources, and what each gave:
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): the roof, as a table of its heights every 12 m; its edge; the lean of the glass and the slope
    of the soffit in twelve cross-sections; the steps; the hotel's two roofs, 87 and 80.5 m AHD. Good to 0.25 m on the roof, and to about
    a metre under it, where the cloud runs the glass and the soffit together.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 808421: the plan.
  Photographs on Wikimedia Commons: "Melbourne Conference Centre December 2012", "Melbourne - Flickr - odako1 (1)", "Melbourne Convention Centre front view"
    and "Melbourne Convention Centre": the mullions, where glass meets soffit, the band, the sign, the glazed block, the roof's outline from the river;
    "Melbourne, Australia - panoramio (115)": the hotel's floors, seventeen in sight, and its chequer.
  "The Boatbuilders Yard", Heritage Council of Victoria's case study, whose first photograph shows the glass at night, lit warm from inside.

Estimated: the level where glass meets soffit, to a metre; the southern and eastern walls; the hotel's western face; which of its panes are pale.
Left out: what is inside, the bent lamp-posts of the forecourt, the letters on the sign but for their line.
"""
import math
import numpy as np
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from shapely.geometry import Polygon
import shapely
from cities.melbourne_exhibition_centre import Hall, GLYPH as LETTERS, WIDE
from cities.painted import Paint, DARK, GLASS
from cities.sydney_landmarks import wind_outward

PLACE = (144.9535, -37.8255, 0.0)                 # b east and a north of this point, z metres AHD
ROOF, SOFFIT, FASCIA, WALL, MULLION, BAND, STEP = '#b9bcbe', '#2e2d2f', '#37363a', '#5d6064', '#c3c9cc', '#57535a', '#9a9a96'
PANE, STONE, METAL, RED, WHITE = '#31444a', '#c9bb9f', '#48454a', '#c8402c', '#f0efea'
BLUE, PALE, SLAB = '#2f5788', '#86a9cb', '#3c3a40'
# the roof's height (x east, y north, z)
HEIGHTS = [(-136, -50, 16.9), (-136, -38, 18.1), (-124, -38, 19.1), (-136, -26, 19.0), (-124, -26, 19.6), (-112, -26, 20.5), (-100, -26, 21.7), (-148, -14, 19.8), (-136, -14, 20.2), (-124, -14, 20.9), (-112, -14, 21.9), (-100, -14, 22.9), (-88, -14, 23.7),
    (-148, -2, 21.1), (-136, -2, 21.9), (-124, -2, 22.9), (-112, -2, 23.6), (-100, -2, 24.4), (-88, -2, 25.0), (-76, -2, 25.5), (-160, 10, 21.9), (-148, 10, 22.5), (-136, 10, 23.2), (-124, 10, 24.1), (-112, 10, 24.7), (-100, 10, 25.4), (-88, 10, 26.1),
    (-76, 10, 26.8), (-64, 10, 27.4), (-52, 10, 28.1), (-160, 22, 22.2), (-148, 22, 23.2), (-136, 22, 24.2), (-124, 22, 25.0), (-112, 22, 25.9), (-100, 22, 26.6), (-88, 22, 27.2), (-76, 22, 27.8), (-64, 22, 28.6), (-52, 22, 29.5), (-40, 22, 30.1),
    (-160, 34, 23.3), (-148, 34, 24.2), (-136, 34, 25.2), (-124, 34, 26.1), (-112, 34, 26.9), (-100, 34, 27.7), (-88, 34, 28.4), (-76, 34, 29.0), (-64, 34, 29.8), (-52, 34, 30.3), (-40, 34, 29.8), (-28, 34, 29.5), (-16, 34, 29.3), (-160, 46, 25.0),
    (-148, 46, 25.6), (-136, 46, 26.6), (-124, 46, 27.3), (-112, 46, 28.0), (-100, 46, 28.9), (-88, 46, 29.6), (-76, 46, 30.2), (-64, 46, 29.9), (-52, 46, 29.4), (-40, 46, 29.1), (-28, 46, 28.8), (-16, 46, 28.4), (-88, 58, 29.6), (-76, 58, 29.1),
    (-64, 58, 28.3), (-52, 58, 28.6), (-40, 58, 28.5), (-148, 70, 31.3), (-136, 70, 31.1), (-124, 70, 30.7), (-112, 70, 30.5), (-100, 70, 29.9), (-88, 70, 28.3), (-76, 70, 28.9), (-64, 70, 28.6), (-160, 82, 31.0), (-148, 82, 30.6), (-136, 82, 30.4),
    (-124, 82, 30.1), (-112, 82, 30.0), (-100, 82, 29.5), (-88, 82, 28.0), (-160, 94, 30.3), (-148, 94, 29.8), (-136, 94, 29.3), (-124, 94, 29.4), (-112, 94, 29.3), (-100, 94, 28.9),
    (-155, 54.2, 32.0), (-140, 56.6, 31.3), (-125, 59, 30.9), (-112, 61, 30.4), (-155, 52.6, 25.6), (-140, 55.0, 27.3), (-125, 57.4, 28.4), (-112, 59.4, 29.3)]
# the edge away from the river, from the eastern tip round to the western wing
BACK = [(9.9, 44.1, 28.1), (-11, 29.4, 29.3), (-27.3, 15.5, 30.2), (-32.1, 18.7, 30.2), (-50, 4.9, 28.1), (-78, -16.8, 24.3), (-106, -38.5, 20.4), (-125, -53.2, 17.7), (-141.2, -65.8, 15.7), (-148.6, -35, 18.2), (-156.5, -5.8, 20.4), (-168.7, -1.8, 20.3),
        (-174, 24, 22.2), (-179.2, 49.1, 24.2), (-164.3, 51.9, 25.0), (-163.6, 53.2, 32.2), (-168.5, 76, 31.6), (-173.2, 98, 30.5)]
# the two river fronts: a line on the plan, and along it s the eave (d out from the line, z), the glass's head (d, z) and its foot (d)
WEST = ((-177, 112), (-90, 103), [(0, 3.0, 29.8, -6.0, 16.8, -12.5, -1), (11, 2.9, 29.7, -7.5, 16.8, -14, -2), (33, 2.0, 29.5, -12.0, 17.0, -13.9, -4), (55, 2.0, 28.7, -5.8, 17.0, -9.0, -3), (77, 2.0, 28.2, -3.4, 17.0, -4.6, 2), (86.5, 1.7, 28.1, -3.0, 17.0, -4.3, 3)])
EAST = ((-90, 103), (8, 45), [(1.5, .2, 23.4, -.8, 16.0, -1.6, 4), (10, .5, 24.0, -1.6, 16.0, -3.6, 3), (21, 1.0, 25.0, -3.0, 16.4, -6.3, 2), (36, 2.0, 27.0, -4.0, 17.0, -8.0, 2), (50, 2.3, 28.0, -3.7, 17.6, -8.0, 2), (64, 2.0, 28.0, -4.4, 17.8, -8.5, 1.4),
        (78, 1.6, 28.0, -5.0, 17.8, -8.9, 0), (93, 1.0, 28.0, -5.8, 17.8, -10.0, -2), (107, .6, 28.0, -7.2, 17.8, -10.2, -4), (113, .5, 28.1, -7.6, 17.8, -10.4, -5)])


class Front:
    """A river front: where each of its lines stands at s along it."""
    def __init__(s, P, Q, rows):
        s.P, Q = np.array(P, 'f8'), np.array(Q, 'f8'); s.e = (Q - s.P) / np.linalg.norm(Q - s.P); s.n = np.array([-s.e[1], s.e[0]]); s.r = np.array(rows, 'f8').T; s.s0, s.s1 = s.r[0][0], s.r[0][-1]
    def at(s, x, k): return float(np.interp(x, s.r[0], s.r[k]))
    def plan(s, x, d): return tuple(s.P + s.e * x + s.n * d)
    def eave(s, x, d=0.0, z=0.0): return (*s.plan(x, s.at(x, 1) + d), s.at(x, 2) + z)
    def head(s, x, d=0.0, z=0.0): return (*s.plan(x, s.at(x, 3) + d), s.at(x, 4) + z)
    def foot(s, x, d=0.0, z=4.25): return (*s.plan(x, s.at(x, 5) + d), z)
    def face(s, x, z, d=0.0):
        """A point of the glass at level z."""
        k = (z - 4.25) / (s.at(x, 4) - 4.25); return (*s.plan(x, s.at(x, 5) + k * (s.at(x, 3) - s.at(x, 5)) + d), z)


class Fold(Hall):
    def field(s, m, edge, inner, lo, drop=0.0):
        """A solid under a surface through the points of its edge and those inside it, `drop` lower; its underside at lo, or lo(x, y, z)."""
        e = []
        for p, q in zip(edge, edge[1:] + edge[:1]): k = max(1, round(math.dist(p[:2], q[:2]) / 7)); e += [tuple(np.array(p) + (np.array(q) - np.array(p)) * i / k) for i in range(k)]
        P = Polygon([x[:2] for x in e]); room = P.buffer(-3.2); pts = np.array(e + [x for x in inner if room.covers(shapely.Point(x[:2]))], 'f8'); t = Delaunay(pts[:, :2]).simplices
        c = pts[t][:, :, :2].mean(1); u, w = pts[t[:, 1], :2] - pts[t[:, 0], :2], pts[t[:, 2], :2] - pts[t[:, 0], :2]; ar = np.abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]); t = t[shapely.contains_xy(P, c) & (ar > 1e-3)]
        n = len(pts); hi = pts - [0, 0, drop]; low = pts.copy(); low[:, 2] = [lo(*x) if callable(lo) else lo for x in pts]
        cnt = {}
        for a, b, q in t:
            for x, y in ((a, b), (b, q), (q, a)): cnt.setdefault((min(x, y), max(x, y)), []).append((x, y))
        rim = [v[0] for v in cnt.values() if len(v) == 1]; f = [*t, *(t[:, ::-1] + n)] + [x for a, b in rim for x in ((a, a + n, b + n), (a, b + n, b))]
        v = np.array([s.at(*x) for x in np.concatenate([hi, low])]); used, g = np.unique(np.array(f), return_inverse=True); v = v[used]; m.add(v, wind_outward(v, g.reshape(-1, 3)))
    def skin(s, m, rows):
        """A closed solid through rings of (b, a, z), one after another."""
        k = len(rows[0]); v = np.array([s.at(*x) for r in rows for x in r]); n = len(rows); f = []
        for i in range(n - 1):
            for c in range(k): d = (c + 1) % k; f += [(i * k + c, i * k + d, (i + 1) * k + d), (i * k + c, (i + 1) * k + d, (i + 1) * k + c)]
        f += [(0, c, c + 1) for c in range(1, k - 1)] + [((n - 1) * k, (n - 1) * k + c + 1, (n - 1) * k + c) for c in range(1, k - 1)]; m.add(v, wind_outward(v, np.array(f)))


def convention_centre():
    F = Fold(*PLACE); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l); W, E = Front(*WEST), Front(*EAST); S = lambda R: np.unique(np.r_[R.r[0], np.linspace(R.s0, R.s1, int((R.s1 - R.s0) / 8) + 1)])
    eaves = [W.eave(x) for x in S(W)] + [E.eave(x) for x in S(E)]
    F.field(c(ROOF), eaves + BACK, HEIGHTS, lambda x, y, z: z - .7)
    known = np.array(HEIGHTS + BACK + eaves); plane = LinearNDInterpolator(known[:, :2], known[:, 2])
    def z(a, b): h = float(plane(a, b)); return h if h == h else float(known[np.hypot(known[:, 0] - a, known[:, 1] - b).argmin(), 2])            # past the outline, the nearest height
    inner = [(*R.plan(x, R.at(x, 5) - .5),) for R in (W, E) for x in S(R)]; core = [(a, b, float(z(a, b))) for a, b in inner] + [q for q in BACK[1:]]
    F.field(c(WALL), core, HEIGHTS, 1.3, drop=3.2)                     # well under the roof, so that neither breaks through the other when they are thinned with distance
    mid = np.array([-95., 30.]); pull = lambda q, d: tuple(np.array(q[:2]) + (mid - q[:2]) / np.linalg.norm(mid - q[:2]) * d)
    for q, r in zip(BACK, BACK[1:]): F.skin(c(WALL), [[(*pull(k, .25), k[2] - .6), (*pull(k, .9), k[2] - .6), (*pull(k, .9), k[2] - 3.9), (*pull(k, .25), k[2] - 3.9)] for k in (q, r)])      # its walls on up to the eaves
    for R in (W, E):
        # the fascia and the soffit, folded down from the eave to the head of the glass
        F.skin(c(FASCIA), [[R.eave(x, .25, .12), R.eave(x, -.9, .15), R.eave(x, -.9, -.75), R.eave(x, .25, -.75)] for x in S(R)])
        F.skin(c(SOFFIT), [[R.eave(x, -.05, -.6), R.eave(x, -2.2, -.72), (*R.plan(x, min(R.at(x, 3), R.at(x, 1) - 2.3) - 1.6), R.at(x, 4) + .1), R.head(x, .35, -.1)] for x in S(R)])
        F.skin(c(PANE, GLASS), [[R.head(x), R.head(x, -.5), R.foot(x, -.5, 4.2), R.foot(x, 0, 4.2)] for x in S(R)])
        for x in np.arange(R.s0 + .6, R.s1, 2.0): F.hexa(c(MULLION), [R.foot(x - .06, -.02), R.foot(x + .06, -.02), R.foot(x + .06, .3), R.foot(x - .06, .3)], [R.head(x - .06, -.02, .1), R.head(x + .06, -.02, .1), R.head(x + .06, .3, .1), R.head(x - .06, .3, .1)])
        for h in (8.6, 12.9): F.skin(c('#67757b'), [[R.face(x, h, -.05), R.face(x, h, .12), R.face(x, h + .1, .12), R.face(x, h + .1, -.05)] for x in S(R)])
        for k, h in ((0, 4.25), (.8, 3.75), (1.6, 3.25)): F.skin(c(STEP), [[R.foot(x, -.45, h), (*R.plan(x, max(R.at(x, 6), R.at(x, 5) + 1.5) + k), h), (*R.plan(x, max(R.at(x, 6), R.at(x, 5) + 1.5) + k), 1.3), R.foot(x, -.45, 1.3)] for x in S(R)])          # the forecourt's steps
    # the crease where the two fronts meet
    x, y = W.s1, E.s0; F.skin(c(PANE, GLASS), [[R.head(q), R.head(q, -.8), R.foot(q, -.8, 4.2), R.foot(q, 0, 4.2)] for R, q in ((W, x - .1), (E, y + .1))])
    F.skin(c(SOFFIT), [[(*R.plan(q, R.at(q, 1) - .1), 22.9), (*R.plan(q, R.at(q, 3) - 1.5), 22.9), (*R.plan(q, R.at(q, 3) - 1.5), 15.8), R.head(q, .3, -.05)] for R, q in ((W, x - .1), (E, y + .1))])
    line = [(84.5, 4.3), (77, 6.73), (66, 10.3), (55, 10.3), (44, 10.3), (33, 10.3), (18, 10.3)]                                                # the dark band, a stair's underside and a landing
    F.skin(c(BAND), [[W.face(x, h, .55), W.face(x, h + 1.7, .55), W.face(x, h + 1.7, -.3), W.face(x, h, -.3)] for x, h in line])
    F.skin(c('#16181a', GLASS), [[W.face(x, 4.3, .2), W.face(x, h, .2), W.face(x, h, -.2), W.face(x, 4.3, -.2)] for x, h in ((78, 6.3), (77, 6.6), (66, 10.2), (55, 10.2), (44, 10.2), (33, 10.2), (18, 10.2))])
    F.skin(c(RED), [[W.face(x, 7.6, .7), W.face(x, 9.2, .7), W.face(x, 9.2, .5), W.face(x, 7.6, .5)] for x in (63.6, 59, 55, 49.6)])
    text = 'MELBOURNE CONVENTION CENTRE'; w = sum(WIDE.get(ch, 3.6) + 1.3 for ch in text); k = 11.6 / w; u = 0                     # read from the river, its first letter to the east
    glyph = {**LETTERS, 'V': [(0, 6, 1.8, 0), (1.8, 0, 3.6, 6)]}
    for ch in text:
        for x0, y0, x1, y1 in glyph.get(ch, ()): F.bar(c(WHITE), W.face(62.4 - (u + x0) * k, 8.02 + y0 * .125, .74), W.face(62.4 - (u + x1) * k, 8.02 + y1 * .125, .74), .07, .06)
        u += WIDE.get(ch, 3.6) + 1.3
    for x in (22, 31, 40): q = W.plan(x, W.at(x, 5) + 2.2); F.plan(c('#a7a9a8'), [(q[0] + .42 * math.cos(t), q[1] + .42 * math.sin(t)) for t in np.arange(8) * math.pi / 4], 4.2, 10.4)
    # ---- the block between it and the hotel: glass over an open ground floor, a strip of stone, dark metal above
    block = Polygon([(-224.8, 58.8), (-181.7, 67.9), (-193.9, 126.2), (-247.5, 115.6), (-235.1, 107.9)]); F.extrude(c(METAL), block, 20.6, 31.0); F.extrude(c('#8f9294'), block.buffer(-.8), 31.0, 31.25)
    F.extrude(c('#34363a'), block.buffer(-2.5, join_style='mitre'), 1.3, 9.0)
    link = Polygon([(-181.7, 67.9), (-164.3, 52.2), (-176.4, 112.0), (-180.2, 127.4), (-193.5, 125.0)]); F.extrude(c(WALL), link.buffer(-.1), 1.3, 24.9); F.extrude(c('#8f9294'), link.buffer(-.1), 24.9, 25.2)
    def strip(a, b, z0, z1, out, back, m):
        """A slab standing on the line from a to b, its face `out` in front of it."""
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); e = (b - a) / np.linalg.norm(b - a); n = np.array([-e[1], e[0]])
        F.extrude(m, Polygon([tuple(a + n * out), tuple(b + n * out), tuple(b - n * back), tuple(a - n * back)]), z0, z1)
    a, b = (-226, 119.8), (-180.2, 129.0)
    strip(a, b, 9.6, 19.4, -.1, 4, c(PANE, GLASS)); strip(a, b, 8.6, 9.7, .35, 6, c(METAL)); strip(a, b, 19.3, 20.8, .35, 5, c(STONE)); strip((-181.0, 128.2), (-176.6, 113.5), 9.6, 20.8, .1, 1, c(PANE, GLASS))
    u = np.array(b) - np.array(a); L = np.linalg.norm(u); u /= L
    for x in np.arange(.8, L, 2.0): q = np.array(a) + u * x; strip(q, q + u * .12, 9.7, 19.3, .15, .1, c(MULLION))
    strip(a, b, 14.3, 14.6, .12, .1, c('#67757b'))
    for x in np.arange(3, L, 8.0): q = np.array(a) + u * x + np.array([u[1], -u[0]]) * 1.2; F.plan(c(BAND), [(q[0] + .4 * math.cos(t), q[1] + .4 * math.sin(t)) for t in np.arange(8) * math.pi / 4], 1.3, 8.7)
    strip((-257.2, 114.1), (-226.2, 120.3), 5.6, 22.0, .9, 12, c(STONE)); strip((-247, 116.15), (-236, 118.35), 9.5, 17.5, 1.02, .5, c(PANE, GLASS)); strip((-257, 113.8), (-226.4, 119.9), 1.3, 5.7, -1.0, 9, c('#34363a'))
    return p.models('Melbourne Convention Centre')


def pan_pacific():
    """The hotel's two slabs, the western one six metres the taller."""
    F = Fold(*PLACE); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l)
    whole = Polygon([(-258.1, 113.5), (-241.7, 35.8), (-220.8, 40.1), (-235.1, 107.9), (-247.5, 110.8)]); west = Polygon([(-258.1, 113.5), (-241.7, 35.8), (-232.5, 37.7), (-234.7, 48.1), (-231.2, 48.8), (-240.3, 92.0), (-243.4, 91.4), (-247.5, 110.8)])
    east = whole.difference(west.buffer(.02)); east = max(east.geoms, key=lambda g: g.area) if hasattr(east, 'geoms') else east
    F.extrude(c(SLAB), west, 1.3, 86.9); F.extrude(c('#8f9294'), west.buffer(-.9), 86.9, 87.15); F.extrude(c(SLAB), east, 1.3, 31.0); F.extrude(c(BLUE, GLASS), east.buffer(-.3, join_style='mitre'), 31.0, 78.6)
    F.extrude(c(SLAB), east, 78.6, 80.6); F.extrude(c('#8f9294'), east.buffer(-.9), 80.6, 80.85)
    n, h = 17, (78.6 - 31.0) / 17
    for i in range(n): F.extrude(c(SLAB), east, 31.0 + i * h, 31.0 + i * h + .62)
    def panes(a, b, z0, rows, w, lift, base=None):
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); L = np.linalg.norm(b - a); e = (b - a) / L; o = np.array([e[1], -e[0]]); k = round(L / w); w = L / k
        for i in range(rows):
            for j in range(k):
                pale = (i * 3 + j + (i // 4)) % 2 == 0
                if base is None and not pale: continue
                q = [a + e * (j * w + .1) + o * lift, a + e * ((j + 1) * w - .1) + o * lift, a + e * ((j + 1) * w - .1) - o * .15, a + e * (j * w + .1) - o * .15]
                F.extrude(c(PALE if pale else base, GLASS), Polygon([tuple(x) for x in q]), z0 + i * h + .66, z0 + (i + 1) * h - .04)
    for a, b in (((-220.8, 40.1), (-235.1, 107.9)), ((-235.1, 107.9), (-247.0, 110.6))): panes(a, b, 31.0, n, 3.9, -.12)
    for a, b in (((-241.7, 35.8), (-233.0, 37.6)), ((-248.5, 111.2), (-257.6, 113.4)), ((-258.1, 113.5), (-241.7, 35.8))): panes(a, b, 31.0, n + 1, 3.9, .1, BLUE)
    a, e = np.array([-220.8, 40.1]), np.array([-14.3, 67.8]); e = e / np.linalg.norm(e); text, u, k = 'PAN PACIFIC', 0, .26
    glyph = {**LETTERS, 'P': [(0, 0, 0, 6), (0, 6, 3.4, 6), (3.4, 6, 3.4, 3), (3.4, 3, 0, 3)], 'A': [(0, 0, 1.8, 6), (1.8, 6, 3.6, 0), (.7, 2.2, 2.9, 2.2)], 'F': [(0, 0, 0, 6), (0, 6, 3.2, 6), (0, 3, 2.7, 3)]}
    from cities.painted import LIT
    for ch in text:                                                                             # seen from the east its first letter is at the southern end
        for x0, y0, x1, y1 in glyph.get(ch, ()): q0, q1 = a + e * (2.2 + (u + x0) * k) + [.25, .05], a + e * (2.2 + (u + x1) * k) + [.25, .05]; F.bar(c(WHITE, LIT), (*q0, 78.75 + y0 * k), (*q1, 78.75 + y1 * k), .2, .16)
        u += WIDE.get(ch, 3.6) + 1.3
    return p.models('Pan Pacific Melbourne')
