"""Leeper (Leonard Terry, 1870-72), first the Warden's lodge, Trinity College:
two gabled ranges of brown Tasmanian sandstone side by side, a wing to the east, bays at the foot of its gables, and a chimney that
climbs the whole west front.

Surveyed as structure 815064, its south-east range (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import Polygon, box as rect
from cities.painted import DARK
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, SAND, WARM, BLUESTONE

TOP, PLOT, MOST = 59.8, (74.4, 92.0, -4.7, 24.9), 45000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def leeper():
    k = Kit(); F = k.F; wall, dress, slate = k.c(SAND), k.c('#c9b288'), k.c('#786a5c'); G, EAVE, RIDGE = 42.3, 53.95, 57.1
    WR, ER, SE = (75.7, 82.2, -2.8, 24.1), (82.0, 87.85, 2.2, 24.1), (82.0, 90.1, .25, 7.0)
    for q in (WR, ER, SE): F.block(wall, q, G, EAVE); F.block(k.c(BLUESTONE), q, G, 43.45, .1); F.block(dress, q, EAVE - .45, EAVE - .3, .14)
    k.gabled(slate, WR, EAVE, RIDGE, 'a', .25); k.gabled(slate, ER, EAVE, RIDGE, 'a', .25); k.gabled(slate, (84.9, *SE[1:]), EAVE, RIDGE - .05, 'b', .25)
    Ww, Ee, S, N = F.wall(75.7, 0, 'W'), F.wall(87.85, 0, 'E'), F.wall(0, -2.8, 'S'), F.wall(0, 24.1, 'N'); k.gable(S, 78.95, 3.25, EAVE, RIDGE, wall, dress); k.gable(N, -78.95, 3.25, EAVE, RIDGE, wall, dress); k.gable(N, -84.92, 2.93, EAVE, RIDGE, wall, dress); k.gable(F.wall(90.1, 0, 'E'), 3.62, 3.38, EAVE, RIDGE - .05, wall, dress)
    for W, u0, u1 in ((Ww, -24.1, 2.8), (Ee, 7.0, 24.1), (F.wall(0, .25, 'S'), 82.2, 90.1), (F.wall(0, 7.0, 'N'), -90.1, -87.85)): k.dentils(W, u0, u1, EAVE - .3, dress, .7, .28, .26)
    def pair(X, w0, w1, n=2, hw=.3, d=0.0):
        """n round-headed lights in a square stone frame under a hood."""
        t = n * hw + (n - 1) * .09 + .22; us = [(i - (n - 1) / 2) * (2 * hw + .18) for i in range(n)]; f = rect(-t, w0, t, w1 + .3)
        for u in us: f = f.difference(pointed(u, w0 - 1, w1, hw, 5))
        X.relief(dress, f, d + .17, d - .1); [X.relief(k.gl, pointed(u, w0, w1, hw, 5), d + .08, d - .1) for u in us]; X.box(dress, -t - .1, t + .1, w0 - .2, w0, d - .1, d + .24); X.box(dress, -t - .12, t + .12, w1 + .3, w1 + .42, d - .1, d + .27); [X.box(dress, e * (t + .05) - .07, e * (t + .05) + .07, w1 - .05, w1 + .3, d - .1, d + .26) for e in (-1, 1)]
    # the west front: small single lights and pairs, the door, and the great stack
    for a, n in ((22.0, 2), (18.9, 1), (15.9, 2), (12.2, 2)): pair(k.at(Ww, -a), 50.4, 52.4, n)
    for a, n in ((22.0, 1), (18.9, 1), (15.9, 1), (12.6, 1), (4.9, 2)): pair(k.at(Ww, -a), 44.6, 46.5, n)
    for a in (7.6, 4.4): pair(k.at(Ww, -a), 50.4, 52.4, 2)
    for a, n in ((20.5, 1), (17.2, 1), (9.9, 2)): pair(k.at(Ww, -a), 47.9, 49.2, n, .24)
    X = k.at(Ww, -8.3); X.relief(dress, pointed(0, G, 46.4, 1.0, 6).difference(pointed(0, 41, 45.95, .7, 6)), .2, -.1); X.relief(k.p('#27303f', DARK), pointed(0, G, 45.95, .7, 6), .18, -.1); X.box(k.c('#8a8783'), -1.1, 1.1, G, 43.25, .1, .6)
    st = (75.0, 76.0, .2, 2.5); F.block(wall, st, G, 52.6); F.block(wall, st, 52.6, 57.0, -.12); [F.block(dress, st, z, z + .22, .1) for z in (47.3, 52.5)]; F.block(dress, st, 56.9, 57.2, .02)
    for a in (.85, 1.85): k.turned(dress, 75.5, a, [(.4, 57.1), (.4, 57.35), (.3, 57.45), (.3, 58.3), (.42, 58.45), (.42, 58.7), (.24, 58.72)])
    # the south gable: three long lights over a bay
    X = F.wall(78.95, -2.8, 'S'); pair(X, 50.1, 52.9, 3, .33); X.relief(dress, rect(-.12, 54.6, .12, 56.0), .16, 0)
    def bay(W, out, half, top):
        ring = [(-half, -.3), (half, -.3), (half, out * .25), (half - out * .6, out), (-half + out * .6, out), (-half, out * .25)]; W.prism(wall, ring, G, top - .75); W.prism(k.c(BLUESTONE), ring, G, 43.4, 1.06); W.prism(dress, ring, top - .8, top - .5, 1.06); W.prism(dress, ring, top - .55, top - .2, 1.02); X = W.moved(d=out); m = half - out * .6
        k.crenels(X, -m, m, top - .45, dress, .35, .75, .05, .3); pair(X, 44.3, 46.3, 3, .28); X.box(dress, -.3, .3, top - .5, top + .2, -.3, .14); X.relief(k.c(WARM), Polygon([(0, top - .45), (.2, top - .15), (.2, top + .08), (-.2, top + .08), (-.2, top - .15)]), .22, .1)
    bay(X, 1.15, 2.2, 48.2); E = F.wall(90.1, 3.6, 'E'); pair(E, 50.1, 52.6, 3, .33); bay(E, 1.1, 2.25, 48.2)
    for z0, z1 in ((44.6, 46.5), (50.4, 52.4)): [pair(k.at(Ee, a), z0, z1) for a in (9.4, 12.6, 16.2, 19.6, 22.4)]; pair(F.wall(86.3, .25, 'S'), z0, z1); [pair(k.at(N, -b), z0 + .3, z1 + .3) for b in (78.95, 84.9) if z0 > 48]
    for b, a, z in ((84.7, 19.5, 59.8), (84.55, 13.2, 59.75), (84.7, 6.3, 58.8)): F.block(wall, (b - .5, b + .5, a - .8, a + .8), 55.5, z - 1.9); F.block(dress, (b - .5, b + .5, a - .8, a + .8), z - 1.95, z - 1.7, .1); [k.turned(dress, b, a + e, [(.38, z - 1.75), (.3, z - 1.6), (.3, z - .45), (.42, z - .3), (.42, z - .05), (.22, z)]) for e in (-.4, .4)]
    return k.out('Leeper')
