"""Jeopardy, the Memorial Building (1958), Trinity College:
three floors of cream brick, strips of windows and green tile, a glazed stair to the north.

Surveyed as structure 815049 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from cities.painted import GLASS
from cities.trinity.kit import Kit, CREAMBRICK

TOP, PLOT, MOST = 54.4, (72.4, 86.5, -79.8, -25.8), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def jeopardy():
    k = Kit(); F = k.F; brick, cop, frame, tile = k.c(CREAMBRICK), k.c('#55514c'), k.c('#3a3c3e'), k.c('#5f8f78'); G = 41.3; Q = (73.9, 83.7, -79.2, -31.0); F.block(brick, Q, G, 51.95); F.block(cop, Q, 51.9, 52.05, .06); F.block(k.c('#aeaca4'), (74.3, 83.3, -78.8, -31.4), 51.95, 52.1); F.block(brick, (83.5, 85.9, -79.2, -72.8), G, 51.9); F.block(cop, (83.5, 85.9, -79.2, -72.8), 51.85, 52.02, .06); F.block(brick, (72.9, 74, -75.5, -72.4), G, 51.6)
    def bands(W, edge, sg, n):
        """Strips of windows and green tile, set out from the north corner."""
        u = 0
        while u < n:
            for w, kind in ((4.35, 'w4'), (1.3, 't'), (2.5, 'w2'), (1.3, 't')):
                if u + w > n: return
                for z in (43.15, 46.1, 48.95):
                    X = k.at(W, edge + sg * (u + w / 2))
                    if kind == 't': X.box(tile, -w / 2, w / 2, z, z + 1.05, -.1, .08)
                    else:
                        X.box(frame, -w / 2, w / 2, z - .06, z + 1.1, -.1, .13); m = int(kind[1]); p = w / m
                        for i in range(m): c = -w / 2 + (i + .5) * p; X.box(k.gl, c - p / 2 + .07, c + p / 2 - .07, z + .04, z + 1.0, 0, .21)
                u += w
    bands(F.wall(73.9, 0, 'W'), 31.5, 1, 40.6); bands(F.wall(83.7, 0, 'E'), -31.5, -1, 40.6)
    F.block(k.p('#5b6a70', GLASS), (74.5, 82.8, -31.1, -26.6), G, 51.1); F.block(brick, (74.4, 82.9, -26.7, -26.35), G, 51.3); F.block(cop, (74.3, 83.0, -31, -26.3), 51.1, 51.4)
    for b, side in ((74.5, 'W'), (82.8, 'E')): W = F.wall(b, -28.85, side); k.row(W, [-2.1 + .7 * i for i in range(7)], lambda X: X.box(k.c('#c9c6bd'), -.04, .04, G, 51.1, -.05, .14)); [W.box(frame, -2.2, 2.2, z, z + .18, -.05, .1) for z in (44.6, 47.8)]
    F.block(k.c('#c4d2d6'), (75.9, 81.1, -50.2, -44.9), 52, 54.3); F.block(cop, (75.9, 81.1, -50.2, -44.9), 54.25, 54.4, .05); F.block(brick, (76, 77.9, -62.0, -60.2), 52, 52.8); F.block(cop, (76, 77.9, -62.0, -60.2), 52.75, 52.9, .05)
    return k.out('Jeopardy')
