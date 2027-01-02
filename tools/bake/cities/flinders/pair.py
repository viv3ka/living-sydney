"""The two three-storey fronts beside Degraves Street.

244-248 Flinders Street (about 1920, refronted in the 1930s): a broad parapet stepped up to the middle over a moulded panel with rounded ends, and two rows of five lights
between cream piers, each light framed by little ladders of square panes.
250-254 Flinders Street (about 1910): a warehouse front in grey render. Giant pilasters part bays of two, three and two lights through two storeys; over a cornice, pairs of
small arches stand either side of a great one; above that a dentilled cornice, a pediment in the middle, an attic and ball finials.

Both are read off "Melbourne (AU), View from Eureka Tower, Flinders Street Railway Station -- 2019 -- 1462" at full size and, for what stands out of
what, "Flinders Street Melbourne CBD April 24, 2025 ... IMG 3548", close under them; levels are set by the point cloud (the cornices at 19.4 and 24.6, the attic at 27.5, the steps at 22.7, 23.7 and 24.7 m AHD) and good to about 0.3 m
between. Plans and roofs: the council's (801339, 805487). Estimated: the shopfronts, boarded in 2019, and the sides' windows.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT, repeat


def stepped():
    K = Kit(); B, A0, A1 = -47.5, 40.3, 60.3; W = K.front(B); blue, cream, lilac = K.c('#8f9bab'), K.c('#d3cdb9'), K.c('#aab2bd'); frame = K.c('#5b6268'); dark = K.c('#4b4f55')
    K.block(K.c('#8d8b86'), -92.7, -72.5, A0 + .05, 56.6, FOOT, 28.4); K.block(K.lead, -92.5, -72.7, A0 + .2, 56.4, 28.4, 28.55); K.block(K.c('#c9c5ba'), -92.7, -85.4, A0 + .05, 45.7, 28.4, 30.7); K.plant([(-83, -79, 48, 54, 28.5, 29.6), (-77.5, -74, 46, 52, 28.5, 29.5)], K.c('#a9a7a1'))
    K.block(K.c('#8d8b86'), -72.5, B - .5, A0 + .05, A1 - .1, FOOT, 21.2); K.F.frustum(K.c('#c9ccce'), (-72.0, B - .6, A0 + .1, A1 - .2), (-72.0, B - .6, 50.1, 50.2), 21.2, 24.9)
    Q = K.front(-72.5)
    for x in np.arange(41.6, 56, 2.4): Q.box(K.glass, x - .7, x + .7, 25.6, 27.2, -.05, .05)
    n = 5; u0, u1 = 41.5, 59.1; k = (u1 - u0) / n; rows = [(11.4, 14.0), (16.0, 18.5)]
    for z0, z1 in rows:
        K.pierced(W, blue, A0, A1, {11.4: 10.3, 16.0: 14.75}[z0], {11.4: 14.75, 16.0: 20.0}[z0], [(u0, u1, z0, z1)], 0, -.5); W.box(K.glass, u0, u1, z0, z1, -.45, -.3)
        for i in range(n):
            a, b = u0 + i * k, u0 + (i + 1) * k; l = a + (.42 if i else 0); r = b - (.42 if i < n - 1 else 0)
            if i: W.box(cream, a - .42, a + .42, z0, z1, -.4, .02)
            for s, e in ((l, 1), (r, -1)):                                        # the ladders of panes at each side
                for x in (.06, .46): W.box(frame, *sorted((s + e * (x - .035), s + e * (x + .035))), z0, z1, -.34, -.14)
                repeat_up(K, W, frame, *sorted((s + e * .06, s + e * .46)), z0, z1, 7)
            for z in (z0 + .05, z0 + .42, z1 - .42, z1 - .05): W.box(frame, l, r, z - .035, z + .035, -.34, -.16)
        W.box(cream, u0 - .1, u1 + .1, z0 - .16, z0 + .035, -.3, .14)
    K.course(W, lilac, A0, A1, [(14.25, 14.45, .14), (14.45, 14.75, .28), (15.0, 15.14, .1)], (0, 0)); W.box(blue, A0, A1, 14.5, 15.9, -.5, .0); K.course(W, cream, A0, A1, [(18.85, 19.0, .12), (19.0, 19.2, .24)], (0, 0)); K.course(W, lilac, A0, A1, [(19.55, 19.75, .2), (19.75, 20.0, .36)], (0, 0))
    for x in (A0 + .45, A1 - .45): W.box(lilac, x - .4, x + .4, 10.3, 22.9, -.5, .1); W.box(cream, x - .4, x + .4, 14.5, 15.1, 0, .22)
    c = (A0 + A1) / 2; W.box(cream, A0, A1, 20.0, 21.0, -.5, .02); W.box(blue, A0, A1, 21.0, 22.45, -.5, .0)
    for a, b, z in ((A0, A1, 22.45), (c - 6.9, c + 6.9, 23.3), (c - 4.3, c + 4.3, 24.45)): W.box(cream, a - .05, b + .05, z, z + .26, -.55, .12); W.box(blue, a, b, 21.5, z, -.5, .0) if z > 22.5 else None
    W.box(lilac, c - 4.3, c + 4.3, 21.9, 23.2, 0, .05); r = .45; z = 21.35
    for g, m, d in ((.14, cream, .16), (0, lilac, .22)): R = r + g; W.relief(m, Polygon([(c + 2.6 + R * math.cos(t), z + R * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 7)] + [(c - 2.6 - R * math.cos(t), z + R * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 7)]), d, 0)
    K.shops(W, A0, A1, 9.9, K.c('#8c8a84'), 4); W.box(blue, A0, A1, 9.7, 10.35, -.5, .05); K.awning(W, A0, A1, 10.05, K.c('#aeb4b8'), t=.4)
    N = K.back(-92.7); N.box(K.c('#8d6b5c'), -56.6, -A0, FOOT, 28.5, -.2, .05)
    for z in (11, 15, 19, 23):
        for x in np.arange(-55, -41, 2.8): N.box(K.glass, x - .7, x + .7, z, z + 1.8, 0, .12)
    return K.p.models('244 Flinders Street')


def repeat_up(K, W, m, a, b, z0, z1, n):
    s = (z1 - z0) / n
    for i in range(1, n): W.box(m, a, b, z0 + i * s - .03, z0 + i * s + .03, -.34, -.16)


def warehouse():
    K = Kit(); B, A0, A1 = -47.4, 27.3, 40.25; W = K.front(B); g, light, deep = K.c('#8e8d8c'), K.c('#b9b3b6'), K.c('#77767a'); frame = K.c('#3a3b3e'); c = (A0 + A1) / 2
    K.block(K.c('#a39a91'), -92.8, B - .5, A0 + .15, A1 - .1, FOOT, 24.1); K.roof(K.lead, -92.6, B - .8, A0 + .4, A1 - .3, 24.1); K.plant([(-71, -67, 35.6, 39.8, 24.2, 26.6), (-63, -59, 30, 33, 24.2, 25.1), (-80, -77, 31, 34, 24.2, 25.2), (-87, -84, 29.5, 32, 24.2, 25.1)])
    P = [A0 + .36, c - 2.55, c + 2.55, A1 - .36]; bays = [(P[i] + .34, P[i + 1] - .34, (2, 3, 2)[i]) for i in range(3)]
    for z0, z1, lo, hi in ((11.0, 13.9, 10.2, 14.5), (14.9, 17.6, 14.5, 18.2)):
        K.pierced(W, g, A0, A1, lo, hi, [(a, b, z0, z1) for a, b, n in bays], -.05, -.5)
        for a, b, n in bays:
            s = (b - a) / n; W.box(K.glass, a, b, z0, z1, -.45, -.3)
            for i in range(n + 1): x = a + i * s; x0, x1 = max(a, x - .17), min(b, x + .17); W.box(light, x0, x1, z0, z1 - .24, -.36, -.06); W.box(light, x0 - .05 * (i > 0), x1 + .05 * (i < n), z1 - .24, z1 - .04, -.38, .0); W.box(light, x0 - .04 * (i > 0), x1 + .04 * (i < n), z0, z0 + .2, -.38, -.02)
            for i in range(n): W.box(frame, a + i * s + .17, a + (i + 1) * s - .17, (z0 + z1) / 2 + .2, (z0 + z1) / 2 + .27, -.34, -.24)
            W.box(light, a, b, z0 - .5, z0 - .1, -.1, .0)
    for x in P: W.box(g, x - .34, x + .34, 10.2, 18.1, -.5, .18); W.box(g, x - .2, x + .2, 11.3, 17.5, 0, .24); W.box(g, x - .42, x + .42, 17.75, 18.1, -.1, .28); W.box(g, x - .42, x + .42, 10.2, 10.95, -.1, .28)
    K.course(W, deep, A0, A1, [(18.1, 18.4, .22), (18.75, 18.9, .5), (18.9, 19.15, .66)], (.3, .1)); K.row(W, deep, A0 + .1, A1 - .1, .36, 18.4, 18.75, .36, .45)
    # the arches
    small = [(c + e * o - .46, c + e * o + .46, 19.9, 21.45) for e in (-1, 1) for o in (3.66, 5.02)]; big = (c - 1.6, c + 1.6, 19.9, 21.95)
    K.pierced(W, light, A0, A1, 19.1, 23.6, small + [big], -.05, -.5)
    for a, b, z0, z1 in small: K.head(W, light, a, b, z1 - .46, z1, -.05); K.sash(W, frame, a, b, z0, z1, [], [z1 - .46], -.32); K.ring(W, g, (a + b) / 2, z1 - .46, .46, .16, .08, -.1, 9)
    a, b, z0, z1 = big; K.head(W, light, a, b, z1 - 1.5, z1, -.05, n=10); K.sash(W, frame, a, b, z0, z1, [c - .55, c + .55], [20.5], -.32); K.ring(W, g, c, z1 - 1.5, 1.6, .24, .14, -.1, 15, rise=1.5); W.relief(g, Polygon([(c - .12, 21.9), (c + .12, 21.9), (c + .18, 22.4), (c - .18, 22.4)]), .26, 0)
    for x in P: W.box(g, x - .32, x + .32, 19.1, 23.6, -.1, .14); W.box(g, x - .4, x + .4, 20.75, 20.95, -.1, .22)
    W.box(g, A0, A1, 19.15, 19.45, -.1, .1); K.course(W, g, A0, A1, [(23.3, 23.5, .14), (23.86, 24.0, .5), (24.0, 24.25, .68)], (.4, .1)); K.row(W, g, A0 + .05, A1 - .05, .34, 23.5, 23.86, .34, .45)
    W.relief(g, Polygon([(c - 2.5, 24.2), (c + 2.5, 24.2), (c, 25.25)]), .1, -.4); K.raking(W, g, c, 2.6, 24.2, 1.05, .2, .6); W.box(g, A0, A1, 24.2, 25.0, -.5, .0); W.box(light, A0 + .7, c - 2.9, 24.35, 24.9, 0, .05); W.box(light, c + 2.9, A1 - .7, 24.35, 24.9, 0, .05); W.box(g, A0, A1, 24.95, 25.1, -.55, .12)
    W.box(light, c - 2.0, c + 2.0, 25.0, 26.9, -.6, -.06); W.box(g, c - 2.25, c + 2.25, 26.85, 27.05, -.7, .1); K.row(W, g, c - 1.6, c + 1.6, .32, 27.05, 27.4, -.2, .5, -.45); W.box(g, c - 2.25, c + 2.25, 27.4, 27.55, -.6, .05)
    for x in (c - 2.3, c + 2.3, A0 + .36, A1 - .36):
        z = 26.0 if abs(x - c) < 3 else 25.1; W.box(g, x - .32, x + .32, 24.2, z, -.62, .12); W.box(g, x - .4, x + .4, z, z + .14, -.7, .2); K.turned(g, B - .25, x, [(.14, z + .1), (.1, z + .25), (.24, z + .4), (.3, z + .6), (.24, z + .8), (.08, z + .95), (.03, z + 1.2)], 8)
    K.shops(W, A0, A1, 9.9, K.c('#4c4a49'), 3); W.box(g, A0, A1, 9.7, 10.25, -.5, .1); K.awning(W, A0 - .4, A1, 10.0, K.c('#8a5443'), t=.35)
    X = K.west(A0 + .15); K.grid(X, K.c('#b7aca2'), frame, -92.8, B - .45, FOOT, 24.4, [(x, x + 1.25) for x in np.arange(-90.5, -50, 3.6)], [(11.2, 13.2), (15.3, 17.3), (19.8, 21.6)], d=.15, sill=light); X.box(g, -92.8, B, 24.3, 24.55, -.3, .25)
    N = K.back(-92.8); N.box(K.c('#a0735f'), -A1 + .1, -A0 - .2, FOOT, 24.4, -.2, .05)
    for z in (11, 15.2, 19.5):
        for x in (-38.5, -35.3, -32.1, -29): N.box(K.glass, x - .6, x + .6, z, z + 1.9, 0, .12)
    return K.p.models('250 Flinders Street')
