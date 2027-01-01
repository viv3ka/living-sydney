"""The Summer House, Trinity College:
one stone room under a tiled gable in the garden east of Leeper.

Surveyed as structure 901430 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import Polygon
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 47.0, (99.0, 105.5, 12.9, 19.2), 4000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def summer_house():
    k = Kit(); F = k.F; stone, tile = k.c('#a89b82'), k.c('#9c5f47'); q = (99.5, 105.0, 13.9, 18.2); F.block(stone, q, 42.8, 45.5); k.gabled(tile, q, 45.5, 46.95, 'b', .45); [W.relief(stone, Polygon([(-2.15, 45.4), (2.15, 45.4), (0, 46.85)]), .02, -.3) for s, W, _ in F.faces(q) if s in 'EW']
    for s, W, _ in F.faces(q):
        if s == 'N': W.box(k.gl, -.9, .9, 43.5, 45.3, -.1, .08); [W.box(k.iron, u - .05, u + .05, 43.5, 45.35, 0, .14) for u in (-.9, 0, .9)]; W.box(k.iron, -.95, .95, 45.3, 45.4, 0, .14)
        if s == 'S': [W.box(k.gl, u - .35, u + .35, 44.1, 45.2, -.1, .08) for u in (-1.9, 1.3)]
    return k.out('Summer House')
