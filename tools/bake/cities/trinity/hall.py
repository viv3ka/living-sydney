"""A C C Farran Hall (the 1880 hall, widened in 1925 and 1954, rebuilt by Hayball with Lovell Chen, 2025) and its neighbours, Trinity College:
the servery behind its green rods, the lower kitchens, the Kitchens (c. 1891)
and the Sharwood Room (after 1885).

Surveyed as structure 815064, in part, and 815065 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
import numpy as np
from shapely.geometry import Polygon, Point
from cities.painted import DARK
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, RED, DRESS, BLUESTONE, LEAD

TOP, PLOT, MOST = 56.5, (59.9, 90.2, 25.9, 94.1), 35000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def hall():
    """Farran Hall, its servery, the lower kitchens, the Kitchens and the Sharwood Room."""
    k = Kit(); F = k.F; stone, dress, slate, metal, glass = k.c('#b9a88a'), k.c(DRESS), k.c('#6d7076'), k.c('#5a5d60'), k.gl; brick, red, pale = k.c('#8f6250'), k.c(RED), k.c(DRESS); G = 42.2
    # ---- the hall: one broad slate roof between Bishops' and the lawn, a strip of glass along its ridge, a blank stone gable to the east
    b0, b1, a0, a1 = 60.4, 89.6, 26.75, 41.0; c, top = 33.7, 51.55; ends = Polygon([(a0, G), (a1, G), (a1, 47.1), (c, top), (a0, 46.55)]); E = F.wall(b1, 0, 'E'); E.relief(stone, ends, 0, -(b1 - b0 - .02))
    for sg, x, z in ((-1, a0, 46.55), (1, a1, 47.1)): m = (top - z) / abs(x - c); E.relief(slate, Polygon([(c, top + .02), (x + sg * .4, z - .4 * m + .02), (x + sg * .4, z - .4 * m + .27), (c, top + .27)][::-sg]), -.1, -(b1 - b0 - .02))
    F.block(metal, (66.8, 79.9, 32.35, 34.7), 50.5, 52.75); [W.box(glass, -5.9 if s in 'NS' else -.8, 5.9 if s in 'NS' else .8, 51.65 if s in 'NS' else 51.9, 52.45, -.1, .09) for s, W, _ in F.faces((66.8, 79.9, 32.35, 34.7))]; F.block(metal, (66.8, 79.9, 32.35, 34.7), 52.6, 52.8, .25); E.box(glass, c + .5, c + .78, 47.2, 49.5, -.1, .08)
    for z in np.arange(43.2, 50.2, .9): lo = a0 + max(0, (z - 46.5) / .72); hi = a1 - max(0, (z - 47.0) / .61); E.box(dress, lo + .1, hi - .1, z, z + .08, -.1, .08) if hi - lo > 1 else None
    S = F.wall(0, a0, 'S')
    def triple(X): X.box(dress, -1.15, 1.15, 43.7, 46.05, -.1, .16); [X.relief(glass, pointed(u, 43.9, 45.8, .27, 4), .24, .05) for u in (-.72, 0, .72)]
    k.row(S, [66.6, 70.6, 74.0], triple); X = k.at(S, 62.4); X.relief(dress, pointed(0, G, 45.3, .95, 5).difference(pointed(0, 41, 44.95, .7, 5)), .16, -.1); X.relief(k.c('#6f8189'), pointed(0, G, 44.95, .7, 5), .08, -.1); [k.row(F.wall(0, a1, 'N'), [-88.1], lambda X: X.box(glass, -.9, .9, G, 45.2, -.1, .08))]
    # ---- the servery: timber and glass behind green rods
    q = (61.0, 75.2, 41.0, 51.6); F.block(k.c('#b98a5c'), q, G, 47.0); F.block(metal, q, 47.0, 47.4, .15); N = F.wall(68.1, 51.6, 'N'); N.box(glass, -7.0, 7.0, 42.9, 45.9, -.1, .09); N.box(glass, -7.0, 7.0, 46.05, 46.8, -.1, .09)
    k.row(N, [-7.0 + i * 1.4 for i in range(11)], lambda X: X.box(k.c('#b98a5c'), -.09, .09, G, 47.0, -.05, .24)); k.row(N, [-7.0 + i * 2.8 for i in range(6)], lambda X: X.box(k.iron, -.05, .05, 45.0, 49.0, .9, 1.0)); M = N.moved(d=.95)
    for i in range(24): M.box(k.c('#7c8a3e') if i > 7 else k.c('#a98a50'), -7.1, 7.1, 45.15 + i * .16, 45.2 + i * .16, .06, .14)
    [X.box(k.iron, -.06, .06, G, 49.0, .85, .97) for X in (k.at(N, u) for u in (-3.5, .7))]
    # ---- the lower kitchens: two roofs side by side and a steep gable across them, facing the lawn
    F.block(brick, (76.0, 86.3, 41.35, 56.2), G, 47.5); [k.gabled(slate, (x0, x1, 41.35, 56.2), 47.5, 50.3, 'a', .2) for x0, x1 in ((76.0, 81.15), (81.15, 86.3))]; c = 49.2; F.block(brick, (81, 86.9, c - 3.6, c + 3.6), G, 47.7); k.gabled(slate, (77.5, 86.8, c - 3.6, c + 3.6), 47.7, 51.9, 'b', .2)
    X = F.wall(86.9, c, 'E'); k.gable(X, 0, 3.6, 47.7, 51.9, brick, pale); [k.window(k.at(X, u), 43.9, 46.4, .42, pale) for u in (-2.1, 2.1)]; k.window(X, 43.9, 48.2, .55, pale, lights=2); [k.window(F.wall(86.3, a, 'E'), 43.5, 45.4, .4, red, head='seg') for a in (42.9, 44.5, 54.3)]; k.gable(F.wall(0, 41.35, 'S'), 78.6, 2.57, 47.5, 50.3, brick, pale); k.gable(F.wall(0, 41.35, 'S'), 83.7, 2.57, 47.5, 50.3, brick, pale); [k.window(F.wall(76.0, a, 'W'), 43.6, 45.6, .4, red, head='seg') for a in (53.3, 54.8)]
    b, a = 80.6, c; F.block(k.c('#4b4a48'), (b - .55, b + .55, a - .55, a + .55), 51, 53.1); F.block(k.c(LEAD), (b - .55, b + .55, a - .55, a + .55), 53.0, 53.15, .15); [W.box(k.c(LEAD), -.5, .5, 52.1 + .2 * i, 52.18 + .2 * i, -.05, .08) for s, W, _ in F.faces((b - .55, b + .55, a - .55, a + .55)) for i in range(5)]; k.turned(k.c(LEAD), b, a, [(.68, 53.1), (.08, 55.0)], 4); k.finial(k.iron, b, a, 55.0, 1.2)
    # ---- the Kitchens, once the maids' quarters: a square house with a flat top to its roof
    q = (75.15, 86.95, 56.15, 73.9); F.block(brick, q, G, 51.75); F.block(red, q, 51.2, 51.35, .09); F.block(k.c(BLUESTONE), q, G, 43.2, .06); F.frustum(k.c('#8b7566'), (74.7, 87.4, 55.7, 74.35), (78.1, 84.0, 59.1, 70.9), 51.85, 54.65); F.block(k.iron, q, 51.7, 51.95, .5); F.block(k.c(LEAD), (78.0, 84.1, 59.0, 71.0), 54.6, 54.78)
    for z in (47.0, 47.5): F.block(pale, q, z, z + .14, .09)
    for s, W, h in F.faces(q):
        k.dentils(W, -h, h, 51.45, brick, .42, .2, .2)
        for u in ([-7.0, -3.5, 0, 3.0, 5.9] if s in 'WE' else [-3.6, 0, 3.6]): X = k.at(W, u); k.window(X, 48.3, 50.4, .42, pale, head='seg', f=.24); k.window(X, 44.0, 46.4, .42, pale, head='seg', f=.24) if s != 'S' else None
    for b in (77.8, 83.6): k.chimney(brick, pale, b, 68.2, .42, .8 if b > 80 else .45, 53, 56.5)
    # ---- the Sharwood Room: one tall gabled room
    q = (69.3, 76.5, 82.1, 92.9); F.block(brick, q, G, 49.0); k.gabled(slate, q, 49.0, 52.35, 'a', .25); F.block(k.c(BLUESTONE), q, G, 43.7, .1)
    for s, a in (('S', 82.1), ('N', 92.9)):
        X = F.wall(72.9, a, s); k.gable(X, 0, 3.6, 49.0, 52.35, brick, pale); [X.box(pale, e * 3.45 - .35, e * 3.45 + .35, 48.4, 49.6, -.5, .2) for e in (-1, 1)]; [k.buttress(X, e * 3.3, G, ((.6, 47.2),), .3, brick, pale) for e in (-1, 1)]; X.relief(pale, Point(0, 50.9).buffer(.42, 3).difference(Point(0, 50.9).buffer(.24, 3)), .18, -.1); X.relief(k.dark, Point(0, 50.9).buffer(.24, 3), .12, -.1)
        if s == 'S': X.relief(brick, Polygon([(-1.5, G), (1.5, G), (1.5, 46.6), (0, 48.1), (-1.5, 46.6)]), .3, -.1); X.relief(slate, Polygon([(-1.65, 46.45), (0, 48.1), (1.65, 46.45), (1.65, 46.6), (0, 48.3), (-1.65, 46.6)]), .42, -.1); Y = X.moved(d=.3); Y.relief(pale, pointed(0, G, 46.55, 1.0, 6).difference(pointed(0, 41, 46.15, .74, 6)), .14, -.1); Y.relief(k.p('#27303f', DARK), pointed(0, G, 46.15, .74, 6), .06, -.1); Y.relief(pale, Point(0, 47.2).buffer(.33, 3).difference(Point(0, 47.2).buffer(.17, 3)), .14, 0)
        else: k.window(X, 45.0, 48.6, 1.1, pale, lights=3)
    for s, W, h in F.faces(q):
        if s in 'EW': [k.window(k.at(W, u), 44.8, 47.9, .8, pale, lights=2) for u in (-3.5, 0, 3.5)]; [k.buttress(W, u, G, ((.6, 47.2),), .3, brick, pale) for u in (-1.75, 1.75)]
    return k.out('A C C Farran Hall and the Kitchens')
