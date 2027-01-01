"""Gourlay, the "Woodheap" (2006-07), Trinity College:
student rooms and flats in the corner between Behan and Janet Clarke Hall.

Surveyed as structure 815064, its north-west corner, and 815056 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 56.2, (-31.9, -3.4, 68.9, 95.7), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def gourlay():
    k = Kit(); F = k.F; wall, metal, frame = k.c('#c2b596'), k.c('#8b8f90'), k.c('#45484a'); G = 41.5; F.block(wall, (-31.25, -7.3, 69.6, 81.55), G, 51.5); F.block(wall, (-30.6, -7.3, 69.6, 79.5), 51.5, 52.0); F.block(metal, (-28.5, -4.3, 69.9, 79.3), 51.4, 55.6); F.block(wall, (-7.3, -3.9, 70.4, 77.0), G, 51.4); F.block(metal, (-28.5, -4.3, 69.9, 79.3), 55.5, 55.7, .35); F.block(metal, (-27.5, -8, 71.6, 74.0), 55.6, 56.2)
    for side, a, sg, z5 in (('N', 81.55, -1, 79.3), ('S', 69.6, 1, 69.9)):
        W = F.wall(0, a, side); X5 = F.wall(0, z5, side); us = [sg * (-29.4 + 3.05 * i) for i in range(8)]
        for z in (43.0, 45.9, 48.8): k.row(W, us, lambda X: (X.box(frame, -.95, .95, z - .05, z + 1.75, -.1, .12), X.box(k.gl, -.85, .25, z + .05, z + 1.65, 0, .2), X.box(k.gl, .35, .85, z + .05, z + 1.65, 0, .2)))
        k.row(X5, us[1:], lambda X: (X.box(frame, -.95, .95, 52.4, 54.6, -.1, .12), X.box(k.gl, -.85, .85, 52.5, 54.5, 0, .2)))
    W = F.wall(-31.25, 75.5, 'W'); [W.box(k.gl, u - .5, u + .5, z, z + 1.7, -.1, .1) for u in (-3.2, 0, 3.2) for z in (43.0, 45.9, 48.8)]; F.block(k.c('#a7a294'), (-30.0, -18.15, 89.2, 95.0), 41.5, 44.2); k.gabled(metal, (-30.0, -18.15, 89.2, 95.0), 44.2, 45.4, 'b', .2); return k.out('Gourlay')
