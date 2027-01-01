"""Cowan (1963-65), Trinity College:
four floors of brown brick; two gabled stairs cross it.

Surveyed as structure 815060 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from cities.painted import GLASS
from cities.trinity.kit import Kit, TAN

TOP, PLOT, MOST = 56.0, (-31.7, -16.9, -40.6, 6.6), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def cowan():
    k = Kit(); F = k.F; brick, cop, frame = k.c(TAN), k.c('#6a6259'), k.c('#3c3f42'); G = 40.2; Q = (-28.4, -18.05, -40.05, 6.05); F.block(brick, Q, G, 51.8); F.block(cop, Q, 51.7, 52.0, .08); F.block(k.c('#a8a7a2'), (-28, -18.4, -39.6, 5.6), 51.9, 52.05)
    rows = (43.0, 45.45, 47.9, 50.25)
    for side, b, sg in (('E', -18.05, 1), ('W', -28.4, -1)):
        W = F.wall(b, 0, side)
        for z in rows:
            k.row(W, [sg * a for a in [-38.6, -36.65, -34.7, -32.75] + [-22.9 + 1.95 * i for i in range(7)] + [-1.1, .85, 2.8, 4.7]], lambda X: (X.box(frame, -.62, .62, z - .08, z + 1.42, -.1, .12), X.box(k.gl, -.5, .5, z + .04, z + 1.3, 0, .2)))
    for a in (-6.25, -27.8):                                                                   # the two stairs: a gable across the roof, a blind brick half and an open one
        h = 3.35; q = (-30.9, -17.7, a - h, a + h); F.block(brick, (q[0], q[1], a - h, a + h), G, 51.9); k.gabled(k.c('#77706a'), q, 51.9, 55.55, 'b', .12)
        for side, b, e in (('E', -17.7, 1), ('W', -30.9, -1)):
            W = F.wall(b, a, side); k.gable(W, 0, h, 51.9, 55.55, brick, cop, .4, .5, .1, .14); X = W.moved(u=e * 1.6); X.box(k.dark, -1.05, 1.05, 41, 51.6, -.1, .09)
            for i in range(4): z = 43.4 + i * 2.45; X.box(frame, -1.05, 1.05, z - .15, z, 0, .25); X.box(k.p('#8e8354', GLASS), -.95, -.1, z + .1, min(z + 1.9, 51.5), 0, .17); X.box(frame, -1.05, 1.05, z + 1.0, z + 1.06, .1, .25)
    k.turned(k.c('#e6e6e4'), -21.0, -16.4, [(.05, 52), (.05, 56)], 6); return k.out('Cowan')
