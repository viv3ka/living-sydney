"""Behan (1933-35), Trinity College:
three floors of Barrabool sandstone under a steep roof, six chimneys, a cloister of nine arches to the east, two gabled stair bays to the west.

Surveyed as structure 815064, its west range (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import Polygon, box as rect
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, BARRABOOL, WARM, BROWNSLATE, LEAD, COPPER

TOP, PLOT, MOST = 62.0, (-22.7, -0.7, 18.2, 65.7), 45000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def behan():
    k = Kit(); F = k.F; wall, dress, slate, green, top = k.c(BARRABOOL), k.c(WARM), k.c(BROWNSLATE), k.c(COPPER), k.c('#c2b08c')
    G, EAVE, RIDGE = 41.5, 54.25, 60.05; M = (-17.1, -6.7, 19.05, 65.0); F.block(wall, M, G, EAVE); k.gabled(slate, M, EAVE + .1, RIDGE, 'a', .3); F.block(green, (-12.05, -11.75, 19.4, 64.6), RIDGE - .12, RIDGE + .12)
    for W, c in ((F.wall(0, 19.05, 'S'), -11.9), (F.wall(0, 65.0, 'N'), 11.9)): k.gable(W, c, 5.2, EAVE, RIDGE, wall, dress, .4, 1.0)
    S = F.wall(-11.9, 19.0, 'S')
    for z0, z1 in ((43.6, 45.2), (47.7, 49.2), (50.7, 52.6)): [k.window(k.at(S, u), z0, z1, .55, dress, head='flat', lights=2) for u in (-2.6, 2.6)]
    k.window(S, 55.4, 57.0, .4, dress, head='flat')
    def storeys(W, us, low=True):
        """A bay of the upper floors: a wide three-light window over a lower one."""
        for u in us:
            X = k.at(W, u); k.window(X, 50.55, 52.55, .95, dress, head='flat', lights=3, f=.2); k.window(X, 48.0, 49.3, .9, dress, head='flat', lights=3, f=.2)
            if low: k.window(X, 43.6, 45.3, .9, dress, head='flat', lights=3, f=.2)
    n, a0, a1 = 9, 24.5, 65.0; p = (a1 - a0) / n; E = F.wall(-6.7, 0, 'E'); mid = [a0 + (i + .5) * p for i in range(n)]; storeys(E, mid, False)
    [k.window(k.at(E, u), 50.55, 52.55, .55, dress, head='flat', lights=2) for u in (20.5, 22.9)]; [k.window(k.at(E, u), z, z + 1.5, .55, dress, head='flat', lights=2) for u in (20.5, 22.9) for z in (43.6, 47.8)]
    for i in range(n): X = k.at(E, a0 + i * p); X.box(wall, -.36, .36, 47, 53.5, -.1, .3); X.box(dress, -.4, .4, 49.55, 49.9, -.1, .46); X.box(wall, -.36, .36, 47, 49.55, -.1, .42)
    for W, u0, u1 in ((E, 19.05, 65.0), (F.wall(-17.1, 0, 'W'), -65.0, -19.05)):
        W.box(dress, u0, u1, 53.45, 53.6, -.1, .12); k.dentils(W, u0, u1, 53.65, dress, .42, .28, .24); W.box(dress, u0, u1, 53.95, 54.12, -.1, .32); W.box(green, u0, u1, 53.98, 54.16, .34, .48)
    for u in (28.9, 42.5, 51.5, 60.4): X = k.at(E, u); X.box(green, .5, .62, 47.6, 53.9, .05, .17); X.box(green, .42, .7, 53.5, 53.85, .03, .26)
    # the cloister: nine arches between buttresses, a parapet with two shields, a flat roof
    F.block(wall, (-6.9, -3.1, a0 - .15, a1), 46.35, 46.85); F.block(k.c('#8e8577'), (-6.9, -3.3, a0 - .15, a1), G, 42.6); F.block(k.c(LEAD), (-6.7, -3.5, a0 + .3, a1), 46.8, 47.0)
    W = F.wall(-3.1, 0, 'E'); k.arcade(W, a0, a1, n, G, 47.1, 1.6, 45.85, wall, dress, .55, 44.5); W.box(dress, a0, a1, 46.45, 46.6, -.1, .14); W.box(dress, a0, a1, 47.1, 47.3, -.5, .14); V = F.wall(0, a0, 'S'); V.relief(wall, rect(-6.7, G, -3.1, 47.1).difference(rect(-5.9, G - 1, -4.2, 45.0)), .14, -.4); V.box(dress, -6.7, -3.1, 47.1, 47.3, -.4, .24)
    k.dentils(W, a0, a1, 46.2, dress, .42, .22, .15)
    for i in range(n + 1):
        X = k.at(W, min(a0 + i * p, a1 - .45) if i else a0 + .35); X.box(wall, -.42, .42, G, 45.7, -.1, .6); Y = X.moved(turn=90); Y.relief(dress, Polygon([(0, 45.7), (.66, 45.7), (.66, 45.85), (0, 46.5)]), .46, -.46); X.box(dress, -.47, .47, G, 42.5, -.1, .72)
    for i in (2, 7): X = k.at(W, mid[i]); X.box(wall, -2.6, 2.6, 47.1, 47.65, -.45, .05); X.box(dress, -2.7, 2.7, 47.6, 47.78, -.5, .12); X.box(dress, -.5, .5, 46.75, 48.0, -.4, .2); X.relief(wall, Polygon([(0, 46.95), (.3, 47.3), (.3, 47.75), (-.3, 47.75), (-.3, 47.3)]), .3, .1); [X.box(k.c('#77726a'), -1.7, 1.7, G, 42.5 - .22 * j, .4, .9 + .33 * j) for j in range(4)]
    for i, u in enumerate(mid):
        X = k.at(E, u)
        if i in (2, 7): X.relief(k.dark, pointed(0, 42.6, 45.2, .8, 5), .1, -.1); X.relief(dress, pointed(0, 42.6, 45.5, 1.0, 5).difference(pointed(0, 42, 45.2, .8, 5)), .2, -.1)
        else: k.window(X, 43.5, 45.2, .9, dress, head='flat', lights=3)
    # the west side, with its two stair bays
    W = F.wall(-17.1, 0, 'W'); storeys(W, [-u for u in (22.0, 28.0, 41.3, 45.0, 48.6, 61.6)])
    for a in (54.9, 34.85):
        F.block(wall, (-20.9, -16.5, a - 2.65, a + 2.65), G, 54.4); k.gabled(slate, (-20.7, -13.6, a - 2.65, a + 2.65), 54.4, 57.15, 'b', .15); F.block(wall, (-20.9, -17, a - 3.3, a + 3.3), G, 49.2); F.frustum(dress, (-21.0, -17, a - 3.4, a + 3.4), (-20.9, -17, a - 2.6, a + 2.6), 49.15, 50.1)
        X = F.wall(-20.9, a, 'W'); k.gable(X, 0, 2.65, 54.4, 57.15, wall, dress, .4, 1.0); foot = [(-20.8, a + 2.3), (-21.9, a + 1.3), (-21.9, a - 1.3), (-20.8, a - 2.3)]; F.plan(wall, foot, G, 46.9); F.plan(dress, foot, 46.85, 47.1, 1.05); F.plan(slate, foot, 47.1, 47.9, .5, (-20.8, a))
        for u in (-.85, .85): k.window(k.at(X, u), 48.4, 52.6, .5, dress, head='flat', lights=2, transom=50.6)
        k.window(F.wall(-21.9, a, 'W'), 43.6, 46.0, .8, dress, head='flat', lights=3)
    for a in (25.1, 44.9, 63.9):
        k.chimney(wall, top, -14.2, a, .48, .62, 55, 61.6, (58.1, .18)); k.chimney(wall, top, -9.55, a, .48, .62, 55, 62.0, (58.3, .18))
    return k.out('Behan')
