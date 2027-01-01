"""The Evan Burge Building (1995-96), Trinity College:
the Leeper Library under a shallow vault with a strip of glass along its crown.

Surveyed as structure 815048 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import Polygon
from cities.painted import GLASS
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 53.9, (95.7, 114.7, -80.2, -37.7), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def evan_burge():
    k = Kit(); F = k.F; wall, pale, roof, frame = k.c('#b9a98c'), k.c('#cdc4b0'), k.c('#9a9fa1'), k.c('#4a4d50'); G = 41.6
    Q = (99.9, 113.9, -79.6, -38.7); F.block(wall, (96.45, 100, -79.6, -38.7), G, 49.75); F.block(roof, (96.45, 100, -79.6, -38.7), 49.7, 49.95, .08); F.block(wall, Q, G, 50.0); F.block(pale, (96.45, 113.9, -79.6, -38.7), 45.6, 45.8, .08)
    arc = [(-7.25, 50.0), (-5.6, 51.35), (-4, 52.1), (-2.2, 52.85), (0, 53.4), (2.2, 52.85), (4, 52.1), (5.6, 51.35), (7.25, 50.0)]; S = F.wall(106.9, -74.9, 'S'); S.relief(roof, Polygon([(u, z + .0) for u, z in arc][::-1]), .3, -36.6); F.block(roof, (99.9, 113.9, -79.6, -74.9), 50.0, 50.6); F.block(k.p('#6f8088', GLASS), (106.1, 107.7, -73, -41), 52.9, 53.85)
    for X in (S.moved(d=.3), F.wall(106.9, -38.3, 'N')): X.relief(k.gl, Polygon([(u * .72, 50.3 + (z - 50.0) * .78) for u, z in arc][::-1]), .09, -.1)
    for side, b, sg in (('W', 96.45, -1), ('E', 113.9, 1)): W = F.wall(b, 0, side); k.row(W, [sg * (-77 + 3.4 * i) for i in range(12)], lambda X: [(X.box(frame, -1.1, 1.1, z, z + 1.7, -.1, .12), X.box(k.gl, -1.0, -.05, z + .1, z + 1.6, 0, .2), X.box(k.gl, .05, 1.0, z + .1, z + 1.6, 0, .2)) for z in (43.0, 47.0)])
    W = F.wall(105.2, -38.7, 'N'); [W.box(k.gl, u - 1.2, u + 1.2, z, z + 2.0, -.1, .1) for u in (-6.5, -2.5, 1.5, 5.5) for z in (43.0, 47.0)]; return k.out('Evan Burge Building')
