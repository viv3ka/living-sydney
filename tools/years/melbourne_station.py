"""Flinders Street Station through the years: what stood on its site from 1854, and its own building from 1906.

`pieces()` gives (vertices, faces, (tint, r, g, b), from, to, rises): each lot of triangles, the year it was up, the year it had
gone (0 for never), and whether it goes up over that year or is simply there, as new paint is.

The present building is the map's own model (tools/bake/cities/melbourne_station.py), cut and sorted by where each triangle is, so
that it is the same to the centimetre once all of it is up. The order comes from a panorama of 1908 on Wikimedia Commons
("Flinders Street Station 1908"): the west wing has its walls and top floor, they fall away eastward, the corner is foundations behind a
fence, and the platforms already have their separate roofs. Wikipedia's article, read 2 January 2027, gives the rest: building began at the
Elizabeth Street end in 1905; clock tower 1906-07; dome begun 1906; finished but for its verandah and concourse roof by the middle of 1909,
opened 1910, those two after it; the concourse taken west over the tracks in the works of 1982-85; electric trains 1919; repainted
1993, and in 2017 in the colours of 1910, in place of mustard.

Before it, in the same article, the Melbourne Seafood Centre's history and two photographs there:
  1854  weatherboard train sheds and one platform of 30 m, beside the market on the corner.
  1865  the Fish Market, Swanston and Flinders Streets (opened 23 December; the fishmongers left in 1891-92, the railways cleared it in
        1900). "Old Flinders Street Station" shows two of its sides: a rendered storey of round arches over a brick one, a deep cornice
        between, a low hipped roof.
  1877  a second platform and two footbridges. 1879 more buildings of timber and corrugated iron.
  1892  three more platforms on market land. "Flinders Street Station - Melbourne LCCN2004707413" (1895) shows their low hipped
        awnings on posts, a long curved iron roof on the street side, and the timber ramps.
  1894  The booking hall on Swanston Street, its curved gable boarded and lettered, with seven clocks under it ("Old Flinders Street Station"). It names the
        Coburg and Essendon trains, which came from 1894; when the hall itself was built is not known.
  1904  the old buildings cleared; a gabled timber shed on the corner for an entrance while the work went on (the 1908 panorama).
Measured off the photographs by the people standing in them, to about a fifth: the booking hall, the market's height, the awnings. Guessed: the market's
depth, the sheds of 1854 and 1879 but for the platform's length, and every colour. Left out, for want of a date or a place that
sources agree on: the timber water tower with the first clock, and the signal boxes.
"""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon
from cities.melbourne_station import AXIS, T, BRICK, CREAM, PALE, SHADE, FRONT, BACK, flinders_street_station
from cities.painted import DARK, GLASS, LIT, Paint, rgb
from cities.classical import Frame, arch, gon

BASE = 5.0                                  # the street's height, m AHD: what goes up goes up from here
MUSTARD = {CREAM: '#c06d16', PALE: '#cb7d26', SHADE: '#965410'}
CUTS = (-50.1, 10.8, 40.3, 100.9)           # where one year's work on the long building stops


def split(v, f, axis, at):
    """Triangles cut along the plane where v·axis = at, so that none lies on both sides."""
    d = v @ axis - at; s = d[f]; over = (s.min(1) < -.01) & (s.max(1) > .01)
    if not over.any(): return v, f
    V, F, n = [v], [f[~over]], len(v)
    for t in f[over]:
        P, D = v[t], d[t]; low, high = [], []
        for i in range(3):
            j = (i + 1) % 3
            if D[i] <= 0: low.append(P[i])
            if D[i] >= 0: high.append(P[i])
            if D[i] * D[j] < 0: q = P[i] + (P[j] - P[i]) * (D[i] / (D[i] - D[j])); low.append(q); high.append(q)
        for g in (low, high):
            if len(g) > 2: V.append(np.array(g)); F.append(np.array([[n, n + k, n + k + 1] for k in range(1, len(g) - 1)])); n += len(g)
    return np.concatenate(V), np.concatenate(F)


def when(b, a, z, colour):
    """The year the present building had what is at b south and a east of its middle, z m AHD."""
    if a > 120 and colour in CANOPY: return 1911
    platforms = b > -3.8 and a < 86 or colour in (rgb('#c3c5c2'), rgb('#6b332c')) and a < 86
    if a < -129.75 and z < 10.3: return 1910                                  # the milk dock
    if b < -17.6 and a < 115 and z < 10.7 and a > -101.5: return 1911        # the verandah
    if a > 120.4 and b > 14.4 or a > 131 and b > 4: return 1911               # the canopy on Swanston Street and what is under it
    if platforms:
        if a < 60 and (z > 11.5 or colour == rgb('#6b332c') and any(abs(a - k) < .2 and min(abs(b - q) for q in (1.4, 22.5, 40.0, 60.2 + k * .07, 88 + k * .07)) < .2 for k in (57.6, 40.2, 15.6, -8.0))): return 1919   # the wires' portals
        if z > 10.1: return 2007                                               # glazed stairs and escalators
        return 1906
    if b > 14.4 or a > 75 and b > -3 and a < 100.8: return 1985               # the concourse as it is
    if abs(a + 75.4) < 5.2 and abs(b + 12.9) < 5.2 and z > 26: return 1907   # the clock tower
    if a > 100.85: return 1909     # but for the dome (dome)
    return 1906 if a < CUTS[0] else 1907 if a < CUTS[1] else 1908 if a < CUTS[2] else 1909


CANOPY = {rgb(c) for c in ('#c3c5c2', '#d8b877', '#eadcb8', '#3a4442', '#3c5044')}
def dome(v, f, F):
    """Which triangles are the great dome's or its drum's: whole pieces that stand over the corner's roof about the dome's middle."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    w = np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel()[f]; n = w.max() + 1
    k = connected_components(coo_matrix((np.ones(2 * len(w)), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (n, n)), directed=False)[1][w[:, 0]]; out = np.zeros(len(f), bool)
    cb, ca = T([(-1.8, 116.5)])[0]
    for i in np.unique(k):
        p = v[f[k == i]].reshape(-1, 3) - F.O; b, a = p @ F.B, p @ F.A; far = np.hypot(b - cb, a - ca).max()
        out[k == i] = p[:, 2].min() > 26.4 and far < 9.3
    return out


def present(F):
    out = []; paint = {rgb(k): rgb(m) for k, m in MUSTARD.items()}
    for _, _, v, f, _, tint, c in flinders_street_station():
        v = np.asarray(v, 'f8'); f = np.asarray(f); o = v - F.O
        for at in CUTS: v, f = split(v - F.O, f, F.A, at); v = v + F.O
        m = v[f].mean(1) - F.O; ys = np.array([when(p @ F.B, p @ F.A, p[2], tuple(c)) for p in m]); ys[dome(v, f, F)] = 1910
        for y in np.unique(ys):
            g = f[ys == y]; u, i = np.unique(g, return_inverse=True); w = v[u], i.reshape(-1, 3)
            if tuple(c) in paint and tint != LIT: out += [(*w, (tint, *c), y, 1993, True), (*w, (tint, *paint[tuple(c)]), 1993, 2017, False), (*w, (tint, *c), 2017, 0, False)]
            else: out.append((*w, (tint, *c), y, 0, True))
    return out


def before(F):
    """What has gone, as {(from, to): Paint}."""
    era = {}; E = lambda a, b: era.setdefault((a, b), Paint(1.15))   # colours as a photograph would show them
    ext = lambda m, box4, z0, z1: F.block(m, box4, z0, z1)
    def gabled(p, box4, z0, eave, ridge, wall='#a8987a', iron='#7f8384', open_=False):
        """A weatherboard shed with a gabled iron roof, its ridge running east and west."""
        b0, b1, a0, a1 = box4; w, r, d = p(wall, DARK), p(iron, DARK), p('#4a4034', DARK)
        if open_:
            for a in np.arange(a0 + .4, a1, 4.6): [F.block(d, (b - .12, b + .12, a - .12, a + .12), z0, eave) for b in (b0 + .3, b1 - .3)]
        else:
            F.block(w, box4, z0, eave)
            for z in np.arange(z0 + .9, eave - .1, .9): F.block(d, (b0 - .03, b1 + .03, a0 - .03, a1 + .03), z, z + .05)
        m = (b0 + b1) / 2
        for a, s in ((a0, 'S'), (a1, 'N')): X = F.wall(m, a, s); X.relief(w, Polygon([(b0 - m, eave), (b1 - m, eave), (0, ridge - .15)]), 0, -.15)
        F.frustum(r, (b0 - .5, b1 + .5, a0 - .4, a1 + .4), (m - .05, m + .05, a0 - .4, a1 + .4), eave - .1, ridge)
    def platform(p, b0, b1, a0, a1): F.block(p('#8a8172', DARK), (b0, b1, a0, a1), 3.5, 5.9); F.block(p('#b0a58f', DARK), (b0 - .1, b1 + .1, a0, a1), 5.85, 6.0)
    def awning(p, b0, b1, a0, a1, top=9.9):
        """A low hipped iron roof on timber posts, over an island platform."""
        post, m = p('#4a4034', DARK), (b0 + b1) / 2; F.block(p('#c2b594', DARK), (b0 - .6, b1 + .6, a0, a1), top - 1.35, top - .95); F.frustum(p('#85898a', DARK), (b0 - .8, b1 + .8, a0 - .2, a1 + .2), (m - .3, m + .3, a0 + 4, a1 - 4), top - .95, top + .35)
        for a in np.arange(a0 + 1.5, a1, 5.2): [F.block(post, (b - .11, b + .11, a - .11, a + .11), 6, top - 1.3) for b in (m - 1.7, m + 1.7)]
    def footbridge(p, a, b0, b1):
        t, d = p('#6b5a44', DARK), p('#4a4034', DARK); F.block(t, (b0, b1, a - 1.3, a + 1.3), 10.6, 10.9)
        for e in (-1.3, 1.2): F.block(t, (b0, b1, a + e, a + e + .1), 11.8, 11.95); [F.block(d, (b, b + .1, a + e, a + e + .1), 10.9, 11.9) for b in np.arange(b0, b1, 1.5)]
        for b in np.linspace(b0 + .5, b1 - .5, 4): [F.block(d, (b - .15, b + .15, a + e - .15, a + e + .15), 4, 10.6) for e in (-1.1, 1.1)]
        for b, s in ((b0, 'E'), (b1, 'W')): F.steps(t, b - 2 if s == 'W' else b, b if s == 'W' else b + 2, a + 1.3, a + 9, 6, 10.9, 14, 'N', 5.5)

    # ---- 1854: the terminus
    p = E(1854, 1879); platform(p, 15.5, 19.5, 92, 122); gabled(p, (14.5, 27, 90, 124), 5.0, 9.6, 12.6)
    # ---- 1865: the Fish Market
    p = E(1865, 1900); q = (-16, 13.2, 86, 130); brick, rend, dark, trim, iron = p('#6a3a2a', DARK), p('#c9bca0', DARK), p('#1f1d1b', DARK), p('#a89a80', DARK), p('#7c8082', DARK)
    F.block(brick, q, 4.5, 10.3); F.block(trim, q, 9.5, 9.9, .25); F.block(trim, q, 10.3, 10.75, .6); F.block(trim, q, 10.75, 12.0, .15); F.block(rend, q, 12.0, 15.2, -.15); F.block(trim, q, 15.2, 15.6, .35); F.hip(iron, (q[0] - .3, q[1] + .3, q[2] - .3, q[3] + .3), 15.6, 19.2)
    for _, X, half in F.faces(q):
        n = max(3, round(2 * half / 4.9)); s = 2 * half / n
        for i in range(n):
            u = -half + (i + .5) * s; X.box(trim, u - s / 2 - .3, u - s / 2 + .3, 4.5, 9.5, -.1, .22); X.relief(trim, arch(u, 5, 9.1, 1.75, 11), .1, -.1); X.relief(dark, arch(u, 5, 8.85, 1.5, 11), .14, -.1)
            X.box(dark, u - 1.1, u + 1.1, 11.05, 11.7, .1, .2)
            Y = X.moved(d=-.15); Y.relief(trim, arch(u, 12.2, 14.45, 1.4, 11), .08, -.1); Y.relief(dark, arch(u, 12.3, 14.25, 1.2, 11), .12, -.1)
            if i: Y.relief(dark, Polygon(gon(u - s / 2, 13.5, .5, 12)), .1, -.1)
    for side, w in (('W', (-130, -86)), ('N', (-13.2, 16))):                                   # shop verandahs on both streets
        X = F.wall(-16 if side == 'W' else 0, 0 if side == 'W' else 130, side); u0, u1 = w; X.box(iron, u0, u1, 8.0, 8.15, 0, 3.0); [X.box(p('#4a4034', DARK), u - .08, u + .08, 4.6, 8, 2.8, 2.95) for u in np.arange(u0 + .5, u1, 4.5)]
    # ---- 1877: a second platform and two footbridges; 1879: timber and iron
    p = E(1877, 1904); platform(p, 30, 35, 20, 110); [footbridge(p, a, 21, 37) for a in (48, 100)]
    p = E(1879, 1904); platform(p, 15.5, 21, -40, 122); gabled(p, (2.5, 14.5, 20, 84), 5.0, 9.4, 12.0); gabled(p, (3.5, 13.5, -30, 12), 5.0, 8.8, 11.2, '#9a8c70')
    # the long curved iron roof on the street side
    iron, t = p('#8b8f90', DARK), np.linspace(0, math.pi, 11); X = F.wall(18.2, -38, 'S'); X.relief(iron, Polygon([(5.6 * math.cos(k), 9.6 + 2.5 * math.sin(k)) for k in t] + [(-5.3 * math.cos(k), 9.6 + 2.2 * math.sin(k)) for k in t]), 0, -120)
    for a in np.arange(-37, 82, 6): [F.block(p('#4a4034', DARK), (b - .12, b + .12, a - .12, a + .12), 5, 9.7) for b in (13, 23.4)]
    # ---- 1892: three platforms on market land
    p = E(1892, 1906)
    for b0, b1, a0, a1 in ((42, 49, -60, 96), (55, 62, -60, 92), (68, 75, -60, 88)): platform(p, b0, b1, a0, a1); awning(p, b0, b1, a0 + 12, a0 + 78)
    # ---- the booking hall on Swanston Street
    p = E(1894, 1904); h, w = 5.6, 5.4; m = 20.5; board, trim, iron, dark, white = p('#c6b690', DARK), p('#d8ccb0', DARK), p('#85898a', DARK), p('#171614', DARK), p('#ded6c2', DARK); k = np.linspace(0, math.pi, 21); bow = lambda r, z, hi: [(r * math.cos(q), z + hi * math.sin(q)) for q in k]
    F.block(board, (m - h, m + h, 100, 129), 4.8, 8.0); F.wall(m, 100, 'S').relief(iron, Polygon(bow(h + .3, 9.4, 2.9)), 0, -29.6); F.block(board, (m - h, m + h, 100, 129), 8.0, 9.5)
    X = F.wall(m, 129.5, 'N'); X.relief(board, Polygon(bow(h, 9.2, 2.8)), .2, -.3); X.relief(trim, Polygon(bow(h + .45, 9.3, 3.2)).difference(Polygon(bow(h - .05, 9.1, 2.8))), .4, -.3); X.box(dark, -h + .5, h - .5, 4.9, 7.5, -.4, .12); X.box(trim, -h, h, 9.1, 9.3, 0, .32)
    for i in range(7): u = (i - 3) * 1.45; X.box(board, u - .68, u + .68, 7.5, 8.95, 0, .22); X.relief(white, Polygon(gon(u - .2, 8.1, .36, 14)), .3, .1); X.box(dark, u - .22, u - .18, 8.1, 8.36, .28, .33)
    X.relief(dark, Polygon(gon(0, 10.75, .68, 16)), .34, .1); X.relief(white, Polygon(gon(0, 10.75, .52, 16)), .38, .1)
    for u0, u1, z in ((-3.6, 3.6, 11.55), (-4.7, -1.5, 10.95), (-4.7, -1.2, 10.35), (1.4, 4.7, 10.5), (1.2, 4.9, 9.95), (-4.5, -1.1, 9.75)):    # its lettering, as lines
        n = int((u1 - u0) / .34); [X.box(p('#6e5f48', DARK), u0 + i * .34, u0 + i * .34 + .2, z - .17, z + .17, .1, .24) for i in range(n) if i % 7 != 6]
    for u in (-2.6, .3, 3.0): F_ = X.moved(d=1.3); F_.relief(p('#e8d9a8', LIT), Polygon([(u - .2, 9.0), (u + .2, 9.0), (u + .32, 9.5), (u - .32, 9.5)]), .2, -.2); X.box(dark, u - .03, u + .03, 9.55, 9.6, 0, 1.3)
    # ---- 1904: a shed on the corner while the work went on
    p = E(1904, 1909); gabled(p, (-12, -2, 112, 127), 5.6, 9.4, 12.2, '#b3a588', open_=True); gabled(p, (6, 18, 92, 108), 5.4, 9.2, 10.6, '#8d7f66')
    for a in np.arange(104, 130, 2.4): F.block(p('#9d8f76', DARK), (-16.2, -16.05, a, a + 2.3), 5, 7.1)                                             # the fence
    for b in np.arange(-16, 14, 2.4): F.block(p('#9d8f76', DARK), (b, b + 2.3, 130.2, 130.35), 5.8, 7.9)
    # ---- the concourse as it opened, a third of today's depth
    p = E(1911, 1985); q = (14.2, 105.4, 107.5, 120.5); F.block(p('#a39a8b', DARK), q, 9.3, 14.4); F.block(p('#8b8f90', DARK), q, 14.4, 14.8, .25)
    X = F.wall(59.8, 107.5, 'S'); [X.box(p('#4d5c60', GLASS), u, u + 2.6, 10.4, 13.4, -.1, .12) for u in np.arange(-44, 42, 3.55)]
    return era


def pieces():
    F = Frame(144.96590, -37.81822, AXIS); out = present(F)
    for (y0, y1), p in before(F).items():
        for (c, tint), m in p.m.items():
            if m.n: out.append((*m.arrays(), (tint, *c), y0, y1, True))
    # the end of each year's work on the long building, which the next year's hides
    p = Paint()
    for y, a in zip((1906, 1907, 1908), CUTS): F.block(p(BRICK, DARK), (FRONT + .05, BACK - .05, a - .3, a - .05), 4.5, 26.0); v, f = p.m.popitem()[1].arrays(); out.append((v, f, (DARK, *rgb(BRICK)), y, 0, True))
    return out
