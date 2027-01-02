"""The Empire Building, 268 Flinders Street (Nahum Barnet, 1906, as the Empire Arcade; gutted by fire in 1923 and rebuilt): four storeys of grey cement render over the shops. Only a
section at the front was kept when flats rose behind it in 2006 (ClarkeHopkinsClarke); they are a model of their own, `apartments`, with the glass storeys they put on the Mutual Store, so that each
has its own year. A great arch fanned with voussoirs between rusticated piers; above it two storeys under one order, three Ionic columns between two
end pavilions, each with a round oriel two storeys high hung on a half bowl and a broken segmental pediment over it.

Dates and architects: Wikipedia, "Empire Building (Melbourne)". Read off "AUS Melbourne, Central Business District, Flinders Street 027", its camera solved from the survey's corners, the awning and the neighbour's
cornice (within 0.1 m, the neighbour's 0.3) and the front flattened to scale. The point cloud agrees on the oriels' depth (1.05 m), the cornice's top (23.0 m AHD) and the
parapets (24.7 and 25.7). The tower's plan and height are the council's (structure 806304); its south face is read off the same photograph, whose
lower floors alone it shows, and the rest are taken to repeat. Estimated: the tower's other faces. The leaves on the spandrels are blocked out.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT, LIT
from cities.classical import gon

B, A0, A1, MID = -47.35, -20.2, -.05, -10.0
ORIEL = 7.68                                                           # from the middle to each oriel's axis
CEMENT, DEEP, MAROON = '#8f887c', '#726b61', '#6a3238'


def empire():
    K = Kit(); W = K.front(B); g, deep, red = K.c(CEMENT), K.c(DEEP), K.c(MAROON); granite = K.c('#59473a')
    K.block(K.c('#85807a'), -53.3, B - 1.2, A0 + .1, A1 - .1, FOOT, 23.4); K.block(K.c('#85807a'), -97.3, -53.2, -17.65, -6, FOOT, 23.4); K.block(K.c('#85807a'), -93.3, -53.2, -17.65, -3.1, FOOT, 23.4)
    K.roof(K.lead, -53.0, B - .7, A0 + .5, A1 - .5, 23.4)
    c = MID; o = ORIEL
    # ---- the first floor: two-light windows under the oriels, narrow ones, and the arch
    holes = [(c + e * o - 1.1, c + e * o + 1.1, 10.8, 13.4) for e in (-1, 1)] + [(c + e * 4.3 - .4, c + e * 4.3 + .4, 10.8, 13.75) for e in (-1, 1)] + [(c - 2.75, c + 2.75, 10.8, 13.6)]
    K.pierced(W, g, A0, A1, 10.0, 15.0, holes, 0, -.75); K.head(W, g, c - 2.75, c + 2.75, 10.85, 13.6, 0, -.75, 12)
    for h in holes[:2]:
        m = (h[0] + h[1]) / 2; K.sash(W, red, *h, [], [12.4], -.3); W.box(red, m - .09, m + .09, 10.8, 13.4, -.35, -.05); W.box(red, h[0], h[1], 12.32, 12.48, -.35, -.1); W.box(red, m - .14, m + .14, 12.55, 12.7, -.3, .0)
    for h in holes[2:4]: K.sash(W, red, *h, [], [12.4], -.34)
    W.box(K.glass, c - 2.7, c + 2.7, 10.75, 13.55, -.72, -.5); W.box(red, c - 2.7, c + 2.7, 12.3, 12.5, -.55, -.3); K.ring(W, red, c, 10.85, 2.62, .13, -.3, -.55, 15, rise=2.62)
    for e in (-1, 1): W.box(red, c + e * 1.08 - .1, c + e * 1.08 + .1, 10.8, 13.2, -.55, -.25); W.box(red, c + e * 1.08 - .15, c + e * 1.08 + .15, 12.5, 12.64, -.5, -.2)
    # voussoirs, parted by grooves, running into the fan over the crown
    n = 17; t = np.linspace(0, math.pi, n + 1)
    for i, (a, b) in enumerate(zip(t, t[1:])):
        gap = .012; a, b = a + gap, b - gap; mid = (a + b) / 2; far = 3.5 if abs(math.cos(mid)) > .55 else min(3.9 / max(math.sin(mid), .2), 4.35)
        p = lambda r, x: (c + r * math.cos(x), 10.85 + r * math.sin(x)); q = Polygon([p(2.78, a), p(far, a), p(far, b), p(2.78, b)]).intersection(Polygon([(c - 3.6, 10.8), (c + 3.6, 10.8), (c + 3.6, 14.72), (c - 3.6, 14.72)]))
        W.relief(g, q.simplify(.002), .1, -.3)
    W.relief(g, Polygon([(c - .2, 13.64), (c + .2, 13.64), (c + .42, 14.98), (c - .42, 14.98)]), .26, -.1)
    for e in (-1, 1): W.box(g, c + e * 2.55 - .36, c + e * 2.55 + .36, 14.1, 14.95, -.1, .2); K.volute(W, g, c + e * 2.55 - .2, 13.95, .15, .22, 0); K.volute(W, g, c + e * 2.55 + .2, 13.95, .15, .22, 0)
    # rusticated piers in even courses, those of the pavilions capped with a small order
    piers = [(A0 + .1, c - o - 1.22), (c - o + 1.3, c - 5.25), (c + 5.25, c + o - 1.3), (c + o + 1.22, A1 - .1)]; field = [(c - 3.85, c - 2.95), (c + 2.95, c + 3.85)]
    for i in range(6):
        z = 10.85 + i * .46
        for a, b in piers: W.box(g, a, b, z + .03, z + .43, -.1, .2)
        if i < 5:
            for a, b in field:
                x = math.sqrt(max(0, 3.52 ** 2 - (z + .43 - 10.85) ** 2)) if z + .43 - 10.85 < 3.5 else 0; a, b = (a, min(b, c - x)) if a < c else (max(a, c + x), b)
                if b - a > .12: W.box(g, a, b, z + .03, z + .43, -.1, .1)
    for a, b in piers:
        W.box(g, a - .06, b + .06, 13.66, 13.78, -.1, .28); K.row(W, g, a, b, .26, 13.78, 13.92, .3, .6); W.box(g, a - .1, b + .1, 13.92, 14.06, -.1, .36); W.box(g, a, b, 14.06, 15.0, -.1, .18)
    K.course(W, g, A0, A1, [(10.45, 10.62, .32), (10.62, 10.8, .22)], (.5, .5)); K.course(W, g, A0, A1, [(14.95, 15.08, .24), (15.08, 15.24, .4)], (.4, .4), -.75)
    # ---- two storeys under one order
    lights = [(c - 4.48, c - 2.95), (c - 1.95, c - .4), (c + .4, c + 1.95), (c + 2.95, c + 4.48)]; r0, r1 = c - 5.05, c + 5.05
    rec = -.55; K.pierced(W, g, r0, r1, 15.2, 21.7, [(a, b, z0, z1) for a, b in lights for z0, z1 in ((15.25, 17.68), (19.05, 21.3))], rec, -1.1)
    for a, b in lights:
        for z0, z1, tr in ((15.25, 17.68, 16.9), (19.05, 21.3, 20.48)):
            K.sash(W, red, a, b, z0, z1, [], [tr], rec - .14, t=.1); W.box(red, (a + b) / 2 - .05, (a + b) / 2 + .05, z0, z1, rec - .2, rec - .0); W.box(red, a, b, tr - .06, tr + .06, rec - .2, rec - .0)
        W.box(g, a - .2, b + .2, 17.86, 18.0, rec - .1, rec + .2); W.box(g, a - .2, b + .2, 18.22, 18.36, rec - .1, rec + .16); W.box(deep, a - .18, b + .18, 18.4, 18.92, rec - .1, rec + .06); W.box(g, a - .2, b + .2, 18.95, 19.05, rec - .1, rec + .18)
        for e in (-1, 1): leaves(W, g, (a + b) / 2 + e * .42, 18.66, rec + .15, e)
    for e in (-1, 0, 1): column(K, W, g, c + e * 2.45)
    for e in (-1, 1):
        x = c + e * 5.02; W.box(g, x - .36, x + .36, 15.24, 15.5, -.6, .16); W.box(g, x - .28, x + .28, 15.5, 21.15, -.6, .1)
        for i in range(4): W.box(g, x - .24 + i * .14, x - .18 + i * .14, 20.65, 21.1, .1, .13)
        for k in (-1, 1): K.volute(W, g, x + k * .22, 21.32, .15, .2, -.1)
        W.box(g, x - .36, x + .36, 21.45, 21.58, -.6, .2)
    W.box(g, r0, r1, 21.55, 23.0, -1.1, .0); K.course(W, g, r0, r1, [(21.68, 21.78, .06), (21.78, 21.9, .14)], (0, 0))
    for e in (-1, 0, 1):
        x = c + e * 2.5; W.relief(g, Polygon([(x + .2 * math.cos(q), 22.17 + .24 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 11)[:-1]]), .2, -.05); W.relief(g, Polygon([(x - .36, 22.45), (x - .2, 22.3), (x + .2, 22.3), (x + .36, 22.45), (x + .2, 22.54), (x, 22.5), (x - .2, 22.54)]), .24, 0)
        for k in (-1, 1): K.volute(W, g, x + k * .33, 22.38, .09, .25, 0, 6); W.relief(g, Polygon([(x + k * .22, 22.0), (x + k * .34, 22.24), (x + k * .28, 22.3), (x + k * .18, 22.12)]), .2, 0)
    K.row(W, g, r0 + .1, r1 - .1, .58, 22.52, 22.74, .62, .36); K.course(W, g, r0, r1, [(22.44, 22.52, .18), (22.74, 22.86, .8), (22.86, 23.04, .95)], (0, 0))
    # the balustrade of square balusters
    W.box(g, r0, r1, 23.0, 23.45, -.5, .0); W.box(g, r0 - .1, r1 + .1, 24.44, 24.7, -.55, .1)
    for i in range(5):
        x = r0 + (r1 - r0) * i / 4; W.box(g, x - .28, x + .28, 23.4, 24.5, -.45, .03)
        if i < 4: K.row(W, g, x + .42, x + (r1 - r0) / 4 - .42, .33, 23.4, 24.5, -.08, .42, -.34)
    for e in (-1, 1): pavilion(K, W, g, deep, red, c + e * o, e)
    # ---- shops and awning
    K.shops(W, A0, A1, 9.5, granite, 6, d=.02, hw=.45, fascia=K.c('#2c2a28')); K.awning(W, -21.4, -12.3, 9.8, K.c('#5a4030'), t=.55); K.awning(W, -12.3, A1, 9.8, K.c('#35363b'), t=.55)
    from cities.flinders.kit import letters
    letters(W, K.p('#e2633e', LIT), 'EMPIRE', -18.9, 9.38, .26, 3.625, 3.6); K.block(K.c('#6b665e'), -52.9, B - .2, A1 - .1, A1 - .02, 15, 24.4)
    return K.p.models('The Empire Building')


def apartments():
    """The flats of 2006 behind the Empire Building and over the Mutual Store."""
    from cities.flinders.mutual import glass_storeys
    K = Kit(); tower(K); glass_storeys(K); return K.p.models('The Empire Apartments')


def leaves(W, m, u, w, d, e):
    for x, y, r in ((-.24, -.04, .15), (0, .06, .17), (.22, -.05, .14)):
        W.relief(m, Polygon([(u + e * (x - r), w + y - .1), (u + e * x, w + y - .14), (u + e * (x + r), w + y + .03), (u + e * (x + r * .3), w + y + .08), (u + e * (x + r * .5), w + y + .18), (u + e * (x - r * .4), w + y + .1)]), d, d - .12)


def column(K, W, m, u):
    b = B - .18; P = lambda r, z: (r, z); W.box(m, u - .5, u + .5, 15.2, 15.42, -.62, .36); W.box(m, u - .42, u + .42, 15.42, 15.52, -.55, .24)
    K.turned(m, b, u, [(.38, 15.5), (.4, 15.58), (.34, 15.66), (.345, 15.74), (.31, 15.8), (.315, 17.6), (.275, 20.98), (.31, 21.02), (.31, 21.1), (.28, 21.14)], 12)
    for i in range(7): t = math.radians(-66 + 22 * i); W.moved(u=u + .285 * math.sin(t), d=-.18 + .285 * math.cos(t), turn=-math.degrees(t)).box(m, -.028, .028, 20.5, 20.92, -.02, .025)
    for e in (-1, 1): W.moved(u=u + e * .33, d=-.18).prism(m, [(.17 * math.cos(t), .17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 21.15, 21.2); K.volute(W, m, u + e * .3, 21.3, .19, .16, -.5); K.volute(W, m, u + e * .3, 21.12, .09, .14, -.4, 6)
    W.box(m, u - .34, u + .34, 21.1, 21.44, -.5, .14); W.box(m, u - .46, u + .46, 21.44, 21.56, -.64, .24)


def half(u, rx, ry, n=9, d=0.0): return [(u + rx * math.cos(t), d + ry * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(u - rx, d - .3), (u + rx, d - .3)]


def pavilion(K, W, g, deep, red, c, e):
    """An end bay: the wall, its round oriel, the brackets, the parapet and the broken pediment."""
    u0, u1 = c - 2.47, c + 2.47; W.box(g, u0, u1, 15.0, 23.0, -1.1, .05)
    from cities.melbourne_forum import loft
    bowl = [(.08, 13.62), (.45, 13.72), (.8, 13.95), (1.05, 14.28), (1.2, 14.65), (1.27, 15.0)]
    loft(g, [[np.array(W.P(x, z, y)) for x, y in half(c, r, r * .84)] for r, z in bowl])
    def belt(z0, z1, k, m=g): W.prism(m, half(c, 1.27 + k, 1.03 + k), z0, z1)
    belt(15.0, 15.1, .1); belt(15.1, 15.26, .18); belt(15.26, 15.4, .05)
    for z0, z1, tr in ((15.4, 18.15, 17.35), (19.62, 22.0, 21.2)):
        W.prism(K.glass, half(c, 1.1, .87), z0, z1)
        for x in np.linspace(0, math.pi, 6): q = W.moved(u=c + 1.2 * math.cos(x), d=.96 * math.sin(x), turn=math.degrees(x) - 90 if 0 else -(90 - math.degrees(x))); q.box(g, -.085, .085, z0, z1, -.13, .06)
        for x in (np.linspace(0, math.pi, 6)[:-1] + math.pi / 10):
            q = W.moved(u=c + 1.13 * math.cos(x), d=.9 * math.sin(x), turn=-(90 - math.degrees(x)))
            for y in (-.24, .24): q.box(red, y - .03, y + .03, z0, z1, -.1, -.0)
            for y in (-.08, .08): q.box(red, y - .012, y + .012, z0, z1, -.1, -.015)
            for z in [z0 + .05, tr - .16, tr + .16, z1 - .05] : q.box(red, -.25, .25, z - .03, z + .03, -.1, -.005)
            for z in np.linspace(z0 + .05, tr - .16, 5)[1:-1]: q.box(red, -.25, .25, z - .012, z + .012, -.1, -.015)
        belt(tr - .11, tr - .03, .02); belt(tr - .03, tr + .08, .08)
    belt(18.15, 18.26, .04); belt(18.26, 18.55, -.01); belt(18.55, 18.65, .06); belt(18.65, 18.78, .16); belt(18.78, 19.38, -.02); belt(19.38, 19.5, .08); belt(19.5, 19.62, .02)
    for x in (.72, 2.42): q = W.moved(u=c + 1.25 * math.cos(x), d=1.01 * math.sin(x), turn=-(90 - math.degrees(x))); leaves(q, g, 0, 19.08, .09, 1); q.box(deep, -.33, .33, 18.86, 19.32, -.05, .005)
    belt(22.0, 22.12, .03); belt(22.12, 22.24, .1); belt(22.24, 23.15, -.01); belt(23.15, 23.27, .08); belt(23.27, 23.45, .17); belt(23.45, 23.62, .03)
    W.prism(g, half(c, 1.22, .98), 23.62, 24.0, .5, (c, 0))
    # scrolled brackets either side, and the cornice that stops against the oriel
    for k in (-1, 1):
        x = c + k * 1.98; q = W.moved(u=x); K.scrolled(g, q, .2, 21.9, 22.72, .62); W.box(g, x - .28, x + .28, 21.72, 21.9, 0, .3); W.relief(g, Polygon([(x - .2, 21.72), (x + .2, 21.72), (x + .1, 21.45), (x, 21.3), (x - .1, 21.45)]), .18, 0); K.volute(W, g, x, 22.52, .13, .68, .5)
        a, b = sorted((c + k * 1.25, c + k * 2.47)); q0, q1 = (0, 1) if k > 0 else (1, 0); K.course(W, g, a, b, [(22.72, 22.86, .85), (22.86, 23.05, 1.0)], (q0 * .35, q1 * .35), -.2)
    # the parapet: two blocks, balusters between, a stepped top; and the pediment's two arcs before it
    W.box(g, u0, u1, 23.0, 23.6, -.6, .05); W.relief(g, Polygon([(u0 + .1, 25.3), (u1 - .1, 25.3), (u1 - .1, 25.5), (c, 26.0), (u0 + .1, 25.5)]), .0, -.5)
    for k in (-1, 1):
        x = c + k * 2.02; W.box(g, x - .43, x + .43, 23.5, 25.58, -.62, .1); W.box(g, x - .5, x + .5, 25.5, 25.68, -.68, .18); K.row(W, g, *sorted((c + k * .42, c + k * 1.5)), .34, 23.6, 25.32, -.12, .42, -.34)
    W.box(g, c - .2, c + .2, 23.9, 26.1, -.55, .2); W.box(g, c - .28, c + .28, 26.05, 26.28, -.6, .24)
    top = K.raking(W, g, c, 2.35, 23.1, 1.72, .26, .78, gap=.55, curved=True, n=8); K.raking(W, g, c, 2.3, 22.98, 1.66, .2, .5, gap=.6, curved=True, n=8)
    for k in (-1, 1):
        for x in (.85, 1.3, 1.75): z = top(x); W.relief(g, Polygon([(c + k * (x - .09), z - .32), (c + k * (x + .09), z - .36), (c + k * (x + .09), z - .1), (c + k * (x - .09), z - .06)][::k]), .6, 0)


def tower(K):
    """The flats: white balustrades stepping across dark glass, a louvred shaft between two blue-grey fins."""
    white, pane, blue, lou = K.c('#dcdcd8'), K.p('#22303c', GLASS), K.c('#9fb0bd'), K.c('#5c6064'); top = 44.2
    K.block(K.c('#c9cac8'), -60.5, -53.7, A0 + .1, -5.5, 23.3, top); K.block(K.c('#c9cac8'), -97.0, -60.4, -17.4, -6.1, 23.3, top); K.block(K.c('#c9cac8'), -93.0, -58.4, -6.2, -3.3, 23.3, top)
    W = K.front(-53.7); W.box(pane, A0 + .15, -5.45, 23.6, top - .5, -.1, .08); n = 7; h = (top - .2 - 23.3) / n
    for i in range(n):
        z = 23.3 + i * h; W.box(white, A0 + .1, -5.4, z, z + .22, -.1, .32)
        a, b = (-17.3, -14.9) if i % 2 else (-16.7, -14.9); W.box(white, A0 + .1, a + .9, z + .2, z + 1.05, .05, .4)
        m = -7.9 if i % 2 else -8.4; W.box(white, -10.7, m, z + .2, z + .95, .05, .42); W.box(white, -5.95, -5.4, z + .2, z + .95, .0, .3)
        for x in (-17.8, -16.2, -9.6, -7.9, -6.6): W.box(K.dark, x - .04, x + .04, z + .2, z + h, .05, .14)
    for a, b in ((-14.95, -14.45), (-11.3, -10.75)): W.box(blue, a, b, 23.3, top + .6, -.1, .55)
    W.box(K.dark, -14.5, -11.25, 23.5, top, 0, .12); k = 2 * n * 3
    for i in range(k): z = 23.6 + i * (top - 23.9) / k; W.box(lou, -14.45, -11.3, z, z + .1, .1, .5)
    K.block(K.zinc, -90, -60, -15.5, -7.5, top, top + 1.4); W.box(white, A0 + .1, -5.4, top - .15, top + .35, -.3, .36)
    for X, a, b in ((K.west(-17.4), -96.5, -61), (K.east(-3.3), 59, 92.5), (K.back(-97.0), 6.5, 17)):
        for i in range(n):
            z = 23.3 + i * h; X.box(pane, a + .4, b - .4, z + 1.0, z + 2.5, -.1, .05)
            for x in np.linspace(a + .4, b - .4, max(3, round((b - a) / 3))): X.box(white, x - .2, x + .2, z + .9, z + 2.6, 0, .1)
