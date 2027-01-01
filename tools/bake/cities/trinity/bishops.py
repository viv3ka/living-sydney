"""Bishops' (1878), Trinity College:
dark brick banded in red and cream; a bell tower under a tall slate cap with iron cresting, a gable with a two-storey bay, two gablets, an eight-sided
corner bay.

Surveyed as structure 815064, its middle range (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
import numpy as np
from shapely.geometry import Polygon, Point
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, POLY, SLATE, LEAD

TOP, PLOT, MOST = 63.8, (43.0, 61.7, 29.1, 68.1), 45000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def bishops():
    k = Kit(); F = k.F; wall, cream, red, slate, lead = k.c(POLY), k.c('#d9c79f'), k.c('#b25a42'), k.c(SLATE), k.c(LEAD); G = 41.8
    W0, E0, EAVE = 47.6, 58.9, 51.55; S0, N0 = 30.0, 67.35
    F.block(wall, (W0, E0, 37, N0), G, EAVE); F.block(wall, (48.9, 60.4, S0, 38), G, EAVE)
    F.hip(slate, (W0 - .3, 53.35, 31.5, N0 + .3), EAVE, 53.95); F.hip(slate, (53.15, E0 + .3, 31.5, N0 + .3), EAVE, 53.95); F.hip(slate, (48.6, 60.7, S0 - .3, 37.5), EAVE, 53.85); F.block(lead, (53.0, 53.5, 36.5, 64.5), 51.4, 51.95)
    def light(X, w0, w1, hw=.42, u=0.0, d=0.0):
        """A round-shouldered light under a head of red and cream stones."""
        X = k.at(X, u); s0 = w1 - 1.1 * hw; o = pointed(0, w0, w1, hw, 5); ring = pointed(0, s0, w1 + .5, hw + .32, 5).difference(pointed(0, s0 - 1, w1, hw, 5)); X.relief(cream, ring, d + .12, d - .1)
        X.relief(red, ring.intersection(Polygon([(-.55 * hw - .3, w1 + 1), (-.3 * hw, s0), (-hw - .01, s0), (-hw - 1, w1 - .1)])), d + .2, d); X.relief(red, ring.intersection(Polygon([(.55 * hw + .3, w1 + 1), (.3 * hw, s0), (hw + .01, s0), (hw + 1, w1 - .1)])), d + .2, d)
        X.relief(k.gl, o, d + .09, d - .1); X.box(k.iron, -hw, hw, (w0 + s0) / 2 - .05, (w0 + s0) / 2 + .05, d, d + .15); X.box(cream, -hw - .2, hw + .2, w0 - .2, w0, d - .1, d + .22)
    def bands(q, zs=((44.9, .25), (46.7, .35), (49.0, .25)), g=.07): [F.block(cream, q, z, z + h, g) for z, h in zs]
    bands((W0, E0, 37.5, N0)); bands((48.9, 60.4, S0, 37.9)); F.block(red, (W0, E0, 37.5, N0), 50.9, 51.05, .08)
    for W, u0, u1 in ((F.wall(W0, 0, 'W'), -N0, -44.7), (F.wall(E0, 0, 'E'), 38, N0), (F.wall(0, S0, 'S'), 48.9, 60.4)): k.dentils(W, u0, u1, 51.2, wall, .42, .22, .22)
    W = F.wall(W0, 0, 'W')
    for z0, z1 in ((43.5, 45.9), (47.9, 50.3)):
        [light(W, z0, z1, u=-a) for a in (64.8, 56.5, 51.5, 46.7)]; [light(W, z0, z1, .36, u=-(a + e), d=.14) for a in (53.9, 49.1) for e in (-.55, .55)]; [light(F.wall(E0, 0, 'E'), z0, z1, u=a) for a in (40.5, 43.5, 46.5, 55.0, 58.0, 61.0, 64.2)]; [light(F.wall(0, S0, 'S'), z0, z1, u=b) for b in (52.9, 55.2, 59.4)]; light(F.wall(48.9, 31.7, 'W'), z0, z1)
    for a in (53.9, 49.1):                                                                     # the two gablets
        X = F.wall(W0, a, 'W'); X.relief(wall, Polygon([(-1.45, G), (1.45, G), (1.45, 51.6), (0, 54.3), (-1.45, 51.6)]), .14, -.5); X.relief(cream, Polygon([(-1.6, 51.3), (0, 54.28), (1.6, 51.3), (1.6, 51.65), (0, 54.65), (-1.6, 51.65)]), .26, -.55); F.frustum(slate, (W0 + .3, 50.6, a - 1.5, a + 1.5), (W0 + .3, 51.2, a - .04, a + .04), 51.3, 54.2); [X.box(cream, -1.45, 1.45, z, z + .25, .1, .22) for z in (46.72, 49.0)]; X.relief(cream, pointed(0, 51.6, 53.0, .5, 5).difference(pointed(0, 51.6, 52.7, .28, 5)), .24, 0); X.relief(k.dark, pointed(0, 51.6, 52.7, .28, 5), .2, 0)
    # the eight-sided bay to the north, where the front turns
    ring = [(47.7, 57.7), (46.9, 57.7), (45.2, 59.05), (45.2, 61.25), (46.9, 62.5), (47.7, 62.5)]; F.plan(wall, ring, G, 51.4); [F.plan(cream, [(b - .07, a + .07 * np.sign(a - 60.1)) for b, a in ring], z, z + h) for z, h in ((44.9, .25), (46.7, .35), (49.0, .25), (51.2, .25))]; F.frustum(slate, (44.9, 50.8, 57.4, 62.8), (47.6, 51.4, 60.0, 60.2), 51.4, 54.0)
    for z0, z1 in ((43.5, 45.9), (47.9, 50.3)): light(F.wall(45.2, 60.15, 'W'), z0, z1, d=.06); light(F.wall(46.05, 61.87, 306.3), z0, z1, .36, d=.06); light(F.wall(46.05, 58.38, 231.5), z0, z1, .36, d=.06)
    # the great gable and its bay of two storeys
    g = (45.3, 37.6, 44.6); c = 41.1; F.block(wall, (45.3, 48, 37.6, 44.6), G, 52.4); k.gabled(slate, (45.5, 53.3, 37.6, 44.6), 52.4, 56.4, 'b', .2); X = F.wall(45.3, c, 'W'); k.gable(X, 0, 3.5, 52.4, 56.4, wall, cream, .4, 1.0); k.finial(k.iron, 45.5, c, 56.7, 1.5); [X.box(cream, -3.5, 3.5, z, z + .3, -.1, .09) for z in (46.7, 52.2)]; X.relief(cream, pointed(0, 53.2, 55.2, .75, 5).difference(pointed(0, 53.4, 54.7, .4, 5)), .2, -.1); X.relief(k.dark, pointed(0, 53.4, 54.7, .4, 5), .12, -.1)
    bay = (43.75, 45.5, 38.7, 43.5); F.block(wall, bay, G, 50.9); [F.block(cream, bay, z, z + h, .08) for z, h in ((42.9, .25), (46.75, .4), (50.6, .3))]; F.frustum(lead, (43.55, 45.6, 38.5, 43.7), (44.6, 45.6, 39.6, 42.6), 50.9, 52.1); Y = F.wall(43.75, c, 'W')
    for z0, z1 in ((43.5, 46.0), (47.7, 50.1)): [light(Y, z0, z1, .36, u=u) for u in (-1.75, -.58, .58, 1.75)]; light(F.wall(44.6, 38.7, 'S'), z0, z1, .3); light(F.wall(44.6, 43.5, 'N'), z0, z1, .3)
    Y.relief(wall, Polygon([(-1.15, 50.9), (1.15, 50.9), (0, 52.5)]), .1, -1.2); Y.relief(cream, Polygon([(-1.35, 50.75), (0, 52.55), (1.35, 50.75), (1.35, 51.05), (0, 52.9), (-1.35, 51.05)]), .18, -1.2); Y.relief(cream, Point(0, 51.4).buffer(.32, 3), .2, 0)
    F.block(wall, (E0, 60.9, 48.7, 53.0), G, 50.3); F.block(lead, (E0, 60.9, 48.7, 53.0), 50.25, 50.5, .12); [k.window(F.wall(60.9, 50.85, 'E'), z, z + 2, .6, cream, head='seg', lights=2) for z in (43.8, 47.6)]
    # ---- the bell tower
    b, a = 47.58, 35.55; q = lambda h: (b - h, b + h, a - h, a + h); h = 2.02; F.block(wall, q(h), G, 55.5); [F.block(cream, q(h), z, z + t, g) for z, t, g in ((42.6, .3, .1), (46.7, .35, .09), (49.3, .28, .07), (51.9, .3, .1), (52.75, .22, .07))]; F.block(red, q(h), 52.2, 52.34, .08)
    k.turned(cream, b, a, [((h + .28), 55.1), ((h + .28), 55.3), (h - .1, 55.62)], 4); h1 = 1.88; F.block(wall, q(h1), 55.5, 57.75); F.block(cream, q(h1), 56.0, 56.25, .07); F.block(red, q(h1), 57.45, 57.6, .08)
    for e in range(4): F.block(cream, [(b - h, b - h + .5, a - h, a - h + .5), (b + h - .5, b + h, a - h, a - h + .5), (b - h, b - h + .5, a + h - .5, a + h), (b + h - .5, b + h, a + h - .5, a + h)][e], 52.0, 52.6, .12)
    for sd in 'WSNE':
        X = F.wall(b, a, sd).moved(d=h)
        if sd in 'WS':
            X.relief(cream, pointed(0, G, 46.3, 1.3, 6).difference(pointed(0, 40, 45.85, 1.0, 6)), .14, -.1); X.relief(red, pointed(0, 44.3, 46.55, 1.52, 6).difference(pointed(0, 40, 46.3, 1.3, 6)), .2, -.1); X.relief(k.dark, pointed(0, 42.9 if sd == 'W' else G, 45.85, 1.0, 6), .09, -.1)
            if sd == 'W': X.box(cream, -1.3, 1.3, 42.7, 42.95, -.1, .24); X.box(cream, -.09, .09, 42.9, 45.0, .05, .3); X.box(cream, -1, 1, 44.9, 45.05, .05, .2)
            else: [F.block(k.c('#9a9a98'), (b - 1.1, b + 1.1, a - h - .4 - .32 * i, a - h), G, 42.95 - .16 * i) for i in range(4)]
            [light(X, 48.1, 50.6, .36, u=u) for u in (-.58, .58)]; X.box(cream, -1.0, 1.0, 47.15, 47.7, -.1, .13)
        elif sd == 'N': pass
        if sd != 'E': [light(X, 53.0, 54.35, .22, u=u) for u in (-1.2, -.45, .45, 1.2)]
        Y = X.moved(d=h1 - h); [(light(Y, 56.0, 57.2, .34, u=u), [k.at(Y, u).box(k.iron, -.33, .33, 56.1 + .2 * i, 56.18 + .2 * i, .08, .17) for i in range(4)]) for u in (-.72, .72)]
    k.turned(slate, b, a, [(h1 + .42, 57.65), (h1 + .38, 57.85), (h1 - .1, 58.9), (.5, 62.95)], 4); k.turned(lead, b, a, [(.58, 62.85), (.6, 63.0), (.5, 63.1)], 4)
    for sd, X, hh in F.faces(q(.5)):                                                            # the iron cresting, and a louvred lucarne on each slope
        X.box(k.iron, -.5, .5, 63.2, 63.25, -.06, 0); [(X.box(k.iron, u - .025, u + .025, 63.05, 63.55, -.05, 0), X.relief(k.iron, Polygon([(u - .08, 63.5), (u, 63.38), (u + .08, 63.5), (u, 63.75)]), 0, -.05)) for u in (-.4, 0, .4)]
        Z = F.wall(b, a, sd).moved(d=1.62); Z.relief(slate, Polygon([(-.38, 59.2), (.38, 59.2), (.38, 60.2), (0, 61.1), (-.38, 60.2)]), .05, -.9); Z.relief(k.dark, pointed(0, 59.35, 60.35, .2, 4), .13, 0); Z.relief(lead, Polygon([(-.5, 60.0), (0, 61.1), (.5, 60.0), (.5, 60.14), (0, 61.3), (-.5, 60.14)]), .16, -.9)
    for cb, ca, x, y, z in ((50.8, 54.9, .5, .75, 55.9), (50.8, 47.6, .5, .75, 55.6), (48.9, 62.1, .42, .42, 54.9), (58.2, 58.6, .5, .6, 54.9), (58.2, 42.6, .5, .6, 54.9)): k.chimney(wall, cream, cb, ca, x, y, 51.5, z)
    k.chimney(wall, cream, 57.3, 30.5, .62, .5, G, 55.0, (50.5, .18)); k.turned(wall, 50.9, 30.35, [(.75, G), (.75, 52.3), (.5, 53.2), (.5, 55.2), (.66, 55.4), (.66, 55.7), (.4, 55.75)], 8)
    return k.out("Bishops'")
