"""The Rocke Tompsitt Building, 292-298 Flinders Street (1908): a warehouse of wholesale druggists, five storeys in cream render and terracotta. Paired Ionic pilasters part seven
lights on every floor; each cornice carries three broken pediments, curved and straight by turns from floor to floor, with a shell or a shield in
each; the parapet has a shell in an arch over "A.D. 1908".

Read off "AUS Melbourne, Central Business District, Flinders Street 023", its camera solved from the walls' corners and the four cornices the point cloud
gives (they come back within 0.2 m), flattened to scale; places good to 0.1 m. Plan and roof storey: the council's tiers (structure 816565) and the cloud. The side toward Hosies
off "Flinders Street station Elizabeth Street tram stop 2015-04-12": plain render, the firm's name painted high up, which is left out. Estimated: the back,
and the west side, which the next building hides. Shells, shields and the anthemion strips are blocked out in low relief.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT, letters, repeat

B, A0, A1 = -47.15, -131.25, -113.6
CREAM, TERRA, PALE = '#d8bd86', '#8a4b3d', '#d9cfae'
LIGHTS = [(-129.86, -128.62), (-127.66, -126.4), (-125.44, -124.2), (-123.26, -121.44), (-120.52, -119.26), (-118.34, -117.06), (-116.12, -114.82)]
PAIRS = [-128.16, -126.04, -123.72, -121.0, -118.74, -116.6]                          # the middle of each pair of pilasters
# each storey: its lights' sill and head, the capitals' top, and the cornice over it (foot, top)
FLOORS = [(11.05, 13.3, 13.66, 13.94, 14.25), (15.25, 17.45, 17.9, 18.28, 18.6), (19.4, 21.35, 21.85, 22.28, 22.62), (23.35, 25.35, 25.95, 26.85, 27.45)]
CURVED = [(0, 1, 0), (1, 0, 1), (0, 1, 0)]                                          # which of each cornice's three pediments are straight


def rocke():
    K = Kit(); W = K.front(B); cr, te, pa = K.c(CREAM, .35), K.c(TERRA, .42), K.c(PALE); blue = K.c('#6c6f74'); frame = K.c('#d8cba6'); side = K.c('#cfa95f')
    K.block(side, -76.5, B - .5, A0 + .02, A1 - .3, FOOT, 27.5); K.roof(K.lead, -76.2, B - .9, A0 + .4, A1 - .7, 27.5)
    lo = 10.05
    for zs, zh, zc, c0, c1 in FLOORS:
        K.pierced(W, cr, A0, A1, lo, c0, [(a, b, zs, zh) for a, b in LIGHTS], 0, -.5)
        for a, b in LIGHTS:
            m = (a + b) / 2; K.sash(W, frame, a, b, zs, zh, [], [], -.26, t=.1); W.box(frame, m - .07, m + .07, zs, zh, -.3, -.12); W.box(frame, a, b, zs + (zh - zs) * .64 - .05, zs + (zh - zs) * .64 + .05, -.3, -.13); W.box(cr, a - .06, b + .06, zs - .12, zs, -.2, .1)
            anthemion(W, pa, K.c('#c2a46c'), a + .02, b - .02, lo + .33, lo + .66)
        top = zc; ped = zs - .18
        def pilaster(x, hw, d, wreath=False):
            W.box(cr, x - hw - .05, x + hw + .05, lo, ped, -.1, d + .05); W.box(cr, x - hw, x + hw, ped, top - .26, -.1, d); W.box(cr, x - hw - .07, x + hw + .07, ped - .05, ped + .08, -.1, d + .09)
            zb = zs + (top - zs) * .5; W.box(pa, x - hw - .02, x + hw + .02, zb - .11, zb + .11, 0, d + .04); k = 4
            for i in range(k): y = x - hw + (i + .5) * 2 * hw / k; W.box(cr, y - .03, y + .03, ped + .12, zb - .14, d - .01, d + .035)
            W.box(te, x - hw - .05, x + hw + .05, top - .1, top, -.1, d + .12); W.box(te, x - hw, x + hw, top - .26, top - .1, -.1, d + .05)
            for e in (-1, 1): K.volute(W, te, x + e * (hw - .01), top - .17, .09, d + .07, 0, 6)
        for i, x in enumerate(PAIRS): e = 1 if i % 2 else -1; pilaster(x + e * .17, .2, .1); pilaster(x - e * .13, .24, .24); 
        for x0, x1 in ((A0, A0 + .95), (A1 - .95, A1)):
            for x in (x0 + .24, x1 - .24): pilaster(x, .2, .16)
            W.box(te, (x0 + x1) / 2 - .035, (x0 + x1) / 2 + .035, ped + .1, top - .3, 0, .05)
        W.box(cr, A0, A1, top, top + .1, -.1, .12)
        last = c0 > 26
        if not last:
            for i, x in enumerate(PAIRS): e = 1 if i % 2 else -1; W.box(pa, x - e * .13 - .13, x - e * .13 + .13, top + .1, c0 - .02, 0, .2 if c0 - top > .2 else .1)
            K.course(W, te, A0, A1, [(c0, c0 + .06, .2), (c0 + .16, c0 + .24, .42), (c0 + .24, c1, .5)], (.3, .3)); K.row(W, te, A0 + .05, A1 - .05, .27, c0 + .06, c0 + .16, .34, .5)
        lo = c1
    # the broken pediments on the three cornices, each over its light, with what stands in it
    for f, (zs, zh, zc, c0, c1) in enumerate(FLOORS[:3]):
        for j, i in enumerate((1, 3, 5)):
            m = (LIGHTS[i][0] + LIGHTS[i][1]) / 2; hw = 1.72 if j == 1 else 1.42; straight = CURVED[f][j]; h = .82
            K.raking(W, te, m, hw, c1 - .1, h, .15, .5, gap=.36, curved=not straight, n=6); K.raking(W, te, m, hw - .12, c1 - .12, h - .1, .1, .36, gap=.4, curved=not straight, n=6); shell(K, W, pa, m, c1, h, straight)
            for e in (-1, 1): W.relief(pa, Polygon([(m + e * .3, c1), (m + e * (hw - .45), c1), (m + e * .75, c1 + .16), (m + e * .36, c1 + .34)]), .2, .0)
    # the cornice under it all, on six corbels, with the great curved pediment over the middle light
    W.box(cr, A0, A1, 8.9, 9.72, -.5, .02); K.course(W, te, A0, A1, [(9.66, 9.74, .2), (9.84, 9.92, .42), (9.92, 10.05, .5)], (.3, .3)); K.row(W, te, A0 + .05, A1 - .05, .27, 9.74, 9.84, .34, .5)
    for x in PAIRS: W.relief(te, Polygon([(x - .34, 9.66), (x - .34, 9.48), (x - .2, 9.12), (x + .2, 9.12), (x + .34, 9.48), (x + .34, 9.66)]), .34, 0); W.box(te, x - .4, x + .4, 9.48, 9.68, 0, .42); W.box(te, x - .46, x + .46, 9.9, 10.07, 0, .6)
    m = (LIGHTS[3][0] + LIGHTS[3][1]) / 2; K.raking(W, te, m, 2.05, 9.95, .82, .17, .56, curved=True, n=9); K.raking(W, te, m, 1.9, 9.95, .7, .12, .4, curved=True, n=9)
    R = (1.75 ** 2 + .55 ** 2) / 1.1; W.relief(K.c('#c2a46c'), Polygon([(m + x, 10.05 + max(.01, .55 - R + math.sqrt(R * R - x * x))) for x in np.linspace(1.7, -1.7, 9)] + [(m - 1.7, 10.04), (m + 1.7, 10.04)]), .12, 0)
    W.relief(pa, Polygon([(m + .24 * math.cos(t), 10.28 + .15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]]), .26, .1)
    for e in (-1, 1):
        for x, r in ((.45, .15), (.78, .13), (1.1, .1)): K.volute(W, pa, m + e * x, 10.2 - .03 * (x > 1), r, .2, .1, 7)
    # the main cornice and the parapet
    K.course(W, cr, A0, A1, [(26.05, 26.15, .06), (26.15, 26.28, .14)], (0, 0)); W.box(cr, -128.8, -116.3, 26.28, 26.85, -.1, .1)
    for a, b, d in ((A0, A1, 0), (-128.9, -116.2, .12)): K.course(W, te, a, b, [(26.85, 26.95, .24 + d), (27.13, 27.24, .62 + d), (27.24, 27.45, .74 + d)], (.35, .35)); K.row(W, te, a + .05, b - .05, .33, 26.95, 27.13, .5 + d, .52)
    W.box(cr, A0 + .1, A1 - .1, 27.45, 28.85, -.45, .0); parapet(K, W, cr, te, pa, m)
    # bluestone piers over the awning and under it
    H = [(-129.95, -127.6), (-126.75, -124.0), (-123.05, -121.45), (-120.55, -118.15), (-117.35, -114.7)]; K.pierced(W, blue, A0, A1, FOOT, 8.9, [(a, b, FOOT, 8.78) for a, b in H], .04, -.5)
    for i, x in enumerate([A0 + .6, -127.17, -123.52, -121.0, -117.75, A1 - .55]): W.box(blue, x - .48, x + .48, 8.62, 8.92, -.1, .12)
    for a, b in H:
        g = 3.75; K.sash(W, frame, a, b, 7.85, 8.78, np.linspace(a, b, 4)[1:-1], [], -.25); W.box(K.shop, a - .05, b + .05, g + .4, 7.1, -.45, -.3); W.box(K.dark, a - .02, b + .02, FOOT, g + .4, -.45, -.2); W.box(blue, a, b, 7.1, 7.85, -.45, -.2)
        for x in np.linspace(a, b, 4)[1:-1]: W.box(K.dark, x - .04, x + .04, g + .4, 7.1, -.35, -.22)
    K.awning(W, A0 - .2, A1 + .3, 7.75, K.c('#d8c9a2'), out=2.95, t=.4); rod = K.c('#9a5c4c')
    for x in np.linspace(A0 + .5, A1 - .5, 9):
        p, q = W.P(x, 9.05, 0), W.P(x - .2, 7.75, 2.5)
        from cities.flinders.kit import Mesh
        stay(rod, p, q)
    # the side toward the corner, and the storey added on the roof
    E = K.east(A1 - .25); E.box(side, 47.3, 68.6, FOOT, 28.4, -.1, .1); E.box(side, 47.3, 50.4, 28.4, 28.9, -.35, .1); E.box(cr, 47.2, 68.6, 28.3, 28.48, -.3, .18)
    for x in (52.6, 56.2, 59.8):
        K.ring(E, cr, x, 24.6, .8, .16, .2, 0, 9, legs=1.8, rise=.32); E.box(K.glass, x - .8, x + .8, 22.8, 24.75, 0, .13); E.box(frame, x - .04, x + .04, 22.8, 24.85, 0, .17); E.box(frame, x - .8, x + .8, 24.0, 24.07, 0, .17); E.box(cr, x - .95, x + .95, 22.62, 22.8, 0, .24)
    K.block(K.c('#8b969c'), -76.3, -51.1, A0 + .15, -117.2, 27.6, 32.4); K.roof(K.lead, -76.5, -50.6, A0 + .1, -117.0, 32.4); R = K.front(-51.1)
    R.box(K.p('#33424c', GLASS), -130.9, -117.5, 29.0, 31.6, -.1, .08)
    for x in np.linspace(-130.9, -117.5, 9): R.box(K.c('#6f7a80'), x - .06, x + .06, 27.8, 32.3, 0, .14)
    N = K.back(-76.5); K.grid(N, side, frame, -A1, -A0, FOOT, 27.5, [(x, x + 1.3) for x in np.arange(115.5, 129.5, 2.9)], [(11.3, 13.2), (15.5, 17.4), (19.6, 21.3), (23.5, 25.3)], d=.4)
    return K.p.models('The Rocke Tompsitt Building')


def stay(m, p, q, r=.03):
    from cities.sydney_landmarks import wind_outward
    v = q - p; v = v / np.linalg.norm(v); a = np.cross(v, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(v, a); o = [a * r, b * r, -a * r, -b * r]
    V = np.array([p + x for x in o] + [q + x for x in o]); f = [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)] + [t for i in range(4) for t in ((i, (i + 1) % 4, 4 + (i + 1) % 4), (i, 4 + (i + 1) % 4, 4 + i))]; m.add(V, wind_outward(V, np.array(f)))


def anthemion(W, pale, ground, a, b, z0, z1):
    """The strip under each light: palmettes in low relief on a deeper ground."""
    W.box(ground, a, b, z0, z1, -.05, .05); h = z1 - z0
    repeat(pale, W, a + .03, b - .03, .21, lambda t, w, st: w.relief(t, Polygon([(-.018, z0 + .03), (.018, z0 + .03), (.085, z0 + .3 * h), (.09, z0 + .62 * h), (.045, z0 + .84 * h), (0, z0 + .94 * h), (-.045, z0 + .84 * h), (-.09, z0 + .62 * h), (-.085, z0 + .3 * h)]), .09, .03))


def shell(K, W, m, u, z, h, shield):
    if shield:
        W.relief(m, Polygon([(u + x * .3, z + .05 + y * (h + .05)) for x, y in ((0, 0), (.6, .14), (.95, .42), (.95, .72), (.55, .78), (.4, .98), (-.4, .98), (-.55, .78), (-.95, .72), (-.95, .42), (-.6, .14))]), .42, 0); W.relief(m, Polygon([(u + .15 * math.cos(t), z + .46 + .2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), .52, .4)
    else:
        for i, t in enumerate(np.radians([20, 48, 76, 104, 132, 160])): c, s = math.cos(t), math.sin(t); W.relief(m, Polygon([(u + .05 * s, z + .3 - .05 * c), (u + .36 * c + .07 * s, z + .3 + .46 * s - .07 * c), (u + .42 * c, z + .3 + .54 * s), (u + .36 * c - .07 * s, z + .3 + .46 * s + .07 * c), (u - .05 * s, z + .3 + .05 * c)]), .46 if i % 2 else .42, 0)
        for e in (-1, 1): K.volute(W, m, u + e * .22, z + .2, .15, .4, 0, 7)


def parapet(K, W, cr, te, pa, m):
    for x0, x1 in ((A0 + .15, A0 + .95), (A1 - .95, A1 - .15)):
        W.box(cr, x0, x1, 27.45, 28.75, -.55, .12); W.box(te, x0 - .08, x1 + .08, 28.68, 28.84, -.6, .2); c = (x0 + x1) / 2; W.prism(cr, [(c - .3, -.5), (c + .3, -.5), (c + .3, .08), (c - .3, .08)], 28.84, 29.2, .7); W.box(cr, c - .3, c + .3, 29.2, 29.36, -.5, .1)
    for a, b in ((A0 + 1.0, -128.55), (-125.6, -124.05), (-120.7, -119.1), (-116.25, A1 - 1.0)):
        W.box(K.c('#c2a46c'), a, b, 27.72, 28.45, -.05, .04); W.box(te, a, b, 28.66, 28.82, -.5, .1)
        repeat(pa, W, a + .05, b - .05, .42, lambda t, w, st: [w.relief(t, Polygon([(x + .11 * k * math.cos(q), 28.08 + y + .11 * k * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)[:-1]]), .13, .02) for x, y, k in ((-.1, .18, 1), (.1, -.18, 1), (.1, .16, .8), (-.1, -.16, .8))])
    for c in (-127.03, -117.7):
        W.box(cr, c - 1.45, c + 1.45, 27.45, 29.3, -.5, .06); W.box(K.c('#cdb078'), c - .62, c + .62, 27.75, 28.55, .05, .09)
        for e in (-1, 1):
            x = c + e * 1.05; W.box(cr, x - .28, x + .28, 27.5, 28.8, 0, .2); [W.box(cr, x + k - .03, x + k + .03, 27.9, 28.75, .19, .24) for k in (-.16, 0, .16)]; W.box(pa, x - .3, x + .3, 28.8, 29.02, 0, .22); W.box(te, x - .38, x + .38, 29.02, 29.14, 0, .3)
        W.box(te, c - 1.5, c + 1.5, 29.14, 29.3, -.55, .4); W.box(te, c - 1.56, c + 1.56, 29.3, 29.42, -.6, .5)
        R = (1.5 ** 2 + .8 ** 2) / 1.6; arc = [(c + x, 29.42 + max(.01, .8 - R + math.sqrt(R * R - x * x))) for x in np.linspace(1.5, -1.5, 11)]; W.relief(cr, Polygon(arc + [(c - 1.5, 29.41), (c + 1.5, 29.41)]), .1, -.5); K.raking(W, te, c, 1.5, 29.4, .8, .16, .46, curved=True, back=-.55, n=7)
        for t in np.radians([25, 51, 77, 103, 129, 155]): x, s = math.cos(t), math.sin(t); W.relief(pa, Polygon([(c + .03 * s, 30.36 - .03 * x), (c + .24 * x + .055 * s, 30.36 + .38 * s - .055 * x), (c + .28 * x, 30.36 + .44 * s), (c + .24 * x - .055 * s, 30.36 + .38 * s + .055 * x), (c - .03 * s, 30.36 + .03 * x)]), .34, .05)
    x0, x1 = -124.2, -120.55; W.box(cr, x0, x1, 27.45, 30.15, -.5, .1); W.box(te, x0 - .1, x1 + .1, 30.15, 30.28, -.55, .24); W.box(te, x0 - .2, x1 + .2, 30.28, 30.45, -.65, .36); W.box(te, x0, x1, 28.66, 28.84, 0, .24)
    for x in (x0 + .3, x1 - .3): W.box(cr, x - .22, x + .22, 28.84, 30.15, 0, .22); W.box(cr, x - .28, x + .28, 27.5, 28.66, 0, .22)
    K.ring(W, pa, m, 28.9, .62, .24, .28, 0, 13); W.relief(K.c('#cdb078'), Polygon([(m + .62 * math.cos(t), 28.86 + .62 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]), .13, 0)
    for t in np.radians(np.linspace(12, 168, 9)): c, s = math.cos(t), math.sin(t); W.relief(pa, Polygon([(m + .1 * c + .02 * s, 28.9 + .1 * s - .02 * c + .01), (m + .5 * c + .06 * s, 28.9 + .5 * s - .06 * c + .01), (m + .57 * c, 28.9 + .57 * s), (m + .5 * c - .06 * s, 28.9 + .5 * s + .06 * c), (m + .1 * c - .02 * s, 28.9 + .1 * s + .02 * c)]), .22, .1)
    letters(W, pa, 'A.D.', m, 28.25, .24, .18, .08); letters(W, pa, '1908', m, 27.86, .26, .18, .08)
    for e in (-1, 1): x = m + e * 1.85; W.relief(cr, Polygon([(x, 28.84), (x + e * .72, 28.84), (x + e * .7, 29.15), (x + e * .42, 29.35), (x + e * .2, 29.5), (x + e * .1, 29.85), (x, 29.9)]), .04, -.35); K.volute(W, pa, x + e * .42, 29.05, .2, .1, -.3); K.volute(W, pa, x + e * .14, 29.65, .13, .1, -.3)
