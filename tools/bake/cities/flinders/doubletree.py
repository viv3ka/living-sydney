"""270-272 Flinders Street (1977), now the DoubleTree by Hilton: a slab one plot wide and fifteen storeys high, bands of windows nine lights across between bands of precast, closed by flanks of red brick.

Plan and height: the council's (813650) and the point cloud (roof 64.2 m AHD, the two top floors standing 0.9 m further out). The lower floors' bands are read off "AUS Melbourne, Central
Business District, Flinders Street 026", its camera solved (within 0.2 m) and the front flattened; the rest repeat at the 3.7 m the cloud shows, and the top is off the 2019 photograph from Eureka
Tower. The flanks' few windows off "Melbourne Flinders Street Swanston Street intersection 2017-10-10"; the back is estimated. The hotel's name is left out.
"""
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT, LIT
from cities.painted import BRICK

B, A0, A1 = -47.5, -32.45, -20.28


def doubletree():
    K = Kit(); W = K.front(B); tan, cream, bronze = K.c('#9c9482'), K.c('#b3a78c'), K.c('#4b443e'); brick = K.c('#a2604e', .45, BRICK); pale = K.c('#cfcabf')
    K.block(K.c('#8b8577'), -91.7, B - .5, A0 + .3, A1 - .3, FOOT, 63.3); K.roof(K.lead, -91.4, B - .8, A0 + .5, A1 - .5, 63.3)
    u0, u1 = -31.8, -20.75; step = 3.71; lo = 9.9
    for i in range(14):
        z0 = 10.85 + i * step; z1 = z0 + 1.76; plain = i < 3; m = tan if plain else cream; a, b = (A0, A1) if plain else (u0 - .08, u1 + .08); d = 0 if i < 12 else .85
        if i == 12: break
        W.box(m, a, b, lo, z0, -.6, .0 if plain else .06); W.box(K.glass, u0, u1, z0, z1, -.5, -.3); n = 9
        for j in range(n + 1): x = u0 + (u1 - u0) * j / n; W.box(bronze, x - .05, x + .05, z0, z1, -.4, -.18)
        W.box(bronze, u0, u1, z0, z0 + .07, -.4, -.14); W.box(bronze, u0, u1, z1 - .07, z1, -.4, -.14)
        if plain:
            for a, b in ((A0, u0), (u1, A1)): W.box(tan, a, b, z0, z1, -.6, 0)
        lo = z1
    top = 10.85 + 11 * step + 1.76; base = 10.85 + 2 * step + 1.76
    for a, b in ((A0, u0 - .08), (u1 + .08, A1)): W.box(brick, a, b, base, 63.9, -.6, .0)
    # the two top floors, glass balconies and all, and the deep head over them
    W.box(cream, u0 - .08, u1 + .08, top, top + 1.1, -.6, .06); green = K.p('#55706c', GLASS)
    for i in range(2):
        z = top + 1.1 + i * 3.6; W.box(K.glass, u0, u1, z, z + 2.7, -.6, -.1); W.box(pale, u0 - .1, u1 + .1, z - .35, z, -.6, .9); W.box(green, u0 - .05, u1 + .05, z, z + 1.05, .78, .86); W.box(bronze, u0 - .05, u1 + .05, z + 1.05, z + 1.1, .74, .9)
        for j in range(5): x = u0 + (u1 - u0) * j / 4; W.box(bronze, x - .05, x + .05, z, z + 2.9, -.3, .05)
    z = top + 1.1 + 2 * 3.6 - .9; W.box(pale, A0, A1, z, 64.1, -1.2, .95)
    for X, e, r in ((K.east(A1 - .3), 1, (47.9, 91.7)), (K.west(A0 + .3), -1, (-91.7, -47.9))):
        X.box(brick, *r, FOOT, 59.5, -.2, .25); X.box(pale, *r, 59.5, 63.95, -.2, .33)
        if e > 0: X.box(pale, 61.5, 73.5, 44.5, 59.5, .2, .34)
        for z in [14.5 + 3.71 * i for i in range(12)]:
            for b in (52.0, 76.5, 88.0) if z > 45 or e < 0 else (): x = e * b; X.box(K.glass, x - .6, x + .6, z, z + 1.6, .2, .36); X.box(bronze, x - .65, x + .65, z - .08, z, .2, .4)
    N = K.back(-91.7); N.box(pale, -A1, -A0, FOOT, 64.1, -.3, .05)
    for i in range(13):
        for x in (30.3, 28.0, 25.0, 22.6): N.box(K.glass, x - .8, x + .8, 14.5 + i * 3.71, 16.1 + i * 3.71, 0, .12)
    K.plant([(-58, -53.5, -26.5, -21, 63.4, 66.2), (-62, -59, -31, -28, 63.4, 64.8), (-75, -68, -30, -24, 63.4, 65.2), (-89, -84, -31, -27, 63.4, 64.9)], pale)
    # the entrance under its bowed awning
    K.shops(W, A0, A1, 9.0, K.c('#2d2a29'), 3, hw=.25); W.box(tan, A0, A1, 8.9, 9.95, -.6, 0); dark = K.c('#2b292c')
    x = np.linspace(A0 - .3, A1 + .3, 9); c = (A0 + A1) / 2; h = lambda u: 9.15 + .85 * (1 - ((u - c) / 6.4) ** 2); W.relief(dark, Polygon([(u, h(u) - .55) for u in x] + [(u, h(u)) for u in x[::-1]]), 3.5, 3.38)
    for a, b in zip(x, x[1:]): W.relief(dark, Polygon([(a, h(a) - .12), (b, h(b) - .12), (b, h(b) - .02), (a, h(a) - .02)]), 3.4, 0)
    for u in np.linspace(A0 + 1, A1 - 1, 6): W.box(K.p('#fff1d8', LIT), u - .08, u + .08, h(u) - .18, h(u) - .13, 1.6, 1.76)
    return K.p.models('DoubleTree Flinders Street')
