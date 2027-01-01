"""Clarke's (Edmund Blacket, 1883-87), Trinity College:
dark Hawthorn brick and pale Waurn Ponds stone under a double roof; a cloister all along the south front, broken by a gabled entrance.

Surveyed as structure 815064, its north range, and the bow of 815065 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import box as rect
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, RED, HAWTHORN, DRESS, SLATE, LEAD

TOP, PLOT, MOST = 57.5, (-6.5, 68.0, 65.1, 85.3), 45000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def clarkes():
    k = Kit(); F = k.F; wall, stone, slate, pale, red = k.c(HAWTHORN), k.c(DRESS), k.c(SLATE), k.c('#bda87f'), k.c(RED); G = 41.6
    SR, NR, E0, E1 = (1.5, 55.2, 70.15, 75.7), (1.5, 55.2, 75.7, 81.15), 51.95, 55.35                                            # the two parallel roofs
    F.block(wall, (1.5, 62.0, 70.15, 81.15), G, 51.9); k.gabled(slate, SR, E0, 55.5, 'b'); k.gabled(slate, NR, 51.8, 55.15, 'b')
    F.block(wall, (-4.0, 1.5, 70.15, 80.9), G, 51.5); F.block(k.c(LEAD), (-3.7, 1.5, 70.5, 80.6), 51.4, 51.65); F.block(pale, (-4.0, 1.5, 70.15, 80.9), 51.3, 51.5, .12)
    W = F.wall(1.5, 0, 'W'); k.gable(W, -72.92, 2.77, E0, 55.5, wall, stone); k.gable(W, -78.43, 2.72, 51.8, 55.15, wall, stone)
    def head(X, w0=48.1, w1=50.25, hw=.36):
        """Clarke's window: a narrow light between colonnettes in a pale pointed surround, a red brick arch over it."""
        o = pointed(0, w0, w1 + .55, hw + .34, 5); X.relief(red, pointed(0, w1 - .5, w1 + .8, hw + .5, 5).difference(pointed(0, w0, w1 + .55, hw + .34, 5)), .1, -.1); X.relief(stone, o.difference(rect(-hw, w0, hw, w1 - .2)), .17, -.1); X.box(k.gl, -hw, hw, w0, w1 - .2, -.1, .09); X.box(stone, -hw - .45, hw + .45, w0 - .22, w0, -.1, .26); [X.box(pale, e * (hw + .12) - .06, e * (hw + .12) + .06, w0, w1 - .5, .1, .27) for e in (-1, 1)]; X.box(k.iron, -hw, hw, (w0 + w1) / 2 - .1, (w0 + w1) / 2, 0, .14)
    S, N = F.wall(0, 70.15, 'S'), F.wall(0, 81.15, 'N'); GB = (25.9, 31.1)
    west = [1.5 + 2.05 * (i + .5) for i in range(12)]; west = [u - .1 for u in west if u < 25.3]; east = [GB[1] + .6 + 2.05 * (i + .5) for i in range(11)]; [head(k.at(S, u)) for u in west + [e for e in east if e < 54.6]]
    for W, u0, u1, z in ((S, -4, 62, 51.12), (N, -62, 4, 51.0)): k.dentils(W, u0, u1, z, wall, .4, .22, .17); W.box(wall, u0, u1, z + .2, z + .32, -.1, .24)
    for u in [-3.2 - 3.3 * i for i in range(17)]:
        if not (-32.3 < u < -24.8 or u < -54.5): X = k.at(N, u); k.window(X, 48.3, 50.5, .5, stone, head='seg'); k.window(X, 43.6, 46.0, .5, stone, head='seg')
    N.box(stone, -62, 4, 47.1, 47.3, -.1, .12)
    # the cloister, in two lengths either side of the entrance, under a battlemented stone parapet
    for b0, b1, n in ((-5.9, GB[0], 9), (GB[1], 47.0, 5)):
        W = F.wall(0, 66.75, 'S'); p = (b1 - b0) / n; mid = k.arcade(W, b0, b1, n, 43.1, 47.2, p / 2 - .27, 46.3, wall, stone, .45, 45.2, False); W.box(stone, b0, b1, G, 43.15, -.45, .06); F.block(k.c('#8a7a6e'), (b0, b1, 67, 70.2), G, 42.55); F.block(k.c('#8d9092'), (b0, b1, 67.15, 70.3), 46.75, 47.15)
        for i in range(n + 1):                                                            # colonnettes of pale stone under carved capitals
            b = b0 + i * p; b = min(max(b, b0 + .2), b1 - .2); k.turned(stone, b, 66.97, [(.27, 43.1), (.27, 43.28), (.17, 43.4), (.155, 44.75), (.3, 45.08), (.3, 45.22)], 8)
        W.box(stone, b0, b1, 46.95, 47.15, -.5, .16); k.crenels(W, b0, b1, 47.2, stone, .42, 1.25); [k.window(k.at(S, u), 43.5, 45.4, .5, stone, head='seg') for u in mid[::2]]; [(lambda X: X.relief(k.dark, pointed(0, 42.5, 45.2, .6, 4), .08, -.1))(k.at(S, u)) for u in mid[1::2]]
    # the entrance: a gabled bay forward of the cloister, with its twin to the north
    F.block(wall, (*GB, 66.45, 71), G, 52.6); k.gabled(slate, (*GB, 66.7, 74.5), 52.6, 55.9, 'a', .2); c = sum(GB) / 2; h = (GB[1] - GB[0]) / 2
    W = F.wall(c, 66.45, 'S'); k.gable(W, 0, h, 52.6, 55.9, wall, stone); k.finial(k.iron, c, 66.7, 56.2); [head(k.at(W, u), 48.6, 50.9, .34) for u in (-.78, .78)]; W.box(stone, -h, h, 47.9, 48.1, -.1, .12); W.relief(stone, pointed(0, 52.3, 54.0, .75, 5).difference(pointed(0, 52.3, 53.7, .52, 5)), .2, -.1); W.relief(k.dark, pointed(0, 52.3, 53.7, .52, 5), .12, -.1)
    W.relief(stone, pointed(0, G, 46.6, 1.5, 7).difference(pointed(0, 40, 46.15, 1.15, 7)), .2, -.1); W.relief(k.dark, pointed(0, G, 46.15, 1.15, 7), .09, -.1); [k.buttress(W, e * (h - .3), G, ((.75, 46.6), (.5, 50.4)), .32, wall, stone) for e in (-1, 1)]
    F.block(wall, (*GB, 80, 82.35), G, 52.5); k.gabled(slate, (*GB, 77.5, 82.1), 52.5, 55.9, 'a', .2); W = F.wall(c, 82.35, 'N'); k.gable(W, 0, h, 52.5, 55.9, wall, stone); [head(k.at(W, u), 48.3, 50.6, .34) for u in (-.78, .78)]; [k.window(k.at(W, u), 43.6, 46.0, .45, stone, head='seg') for u in (-.9, .9)]
    # the east pavilion, its roof across the others, with a bow to the north, and the low wing beyond
    Q = (55.0, 62.0, 70.0, 82.3); F.block(wall, Q, G, 52.3); k.gabled(slate, Q, 52.3, 56.1, 'a', .25); [(k.gable(W, c, 3.5, 52.3, 56.1, wall, stone), [head(k.at(W, c + u), 48.4, 50.8) for u in (-1.2, 1.2)]) for W, c in ((F.wall(0, 70.0, 'S'), 58.5), (F.wall(0, 82.3, 'N'), -58.5))]
    bow = [(56.2, 82), (56.2, 83.1), (57.6, 84.5), (59.7, 84.5), (61.0, 83.2), (61.0, 82)]; F.plan(wall, bow, G, 51.6); F.plan(stone, bow, 47.1, 47.3, 1.04); F.plan(slate, bow, 51.55, 52.9, .25, (58.6, 82.2)); [k.window(F.wall(58.65, 84.5, 'N'), z, z + 2.2, .6, stone, head='seg', lights=2) for z in (43.6, 48.3)]
    E = F.wall(62.0, 0, 'E'); [head(k.at(E, a), 48.9, 50.9) for a in (72.2, 75.1, 78.0, 80.6)]
    F.block(wall, (61.8, 67.2, 66.8, 82.35), G, 47.2); F.block(pale, (61.8, 67.2, 66.8, 82.35), 47.1, 47.35, .1); E = F.wall(67.2, 0, 'E'); [k.window(k.at(E, a), 43.9, 45.9, .55, stone, head='seg') for a in (69.0, 72.4, 75.8, 79.2)]
    for b in (9.5, 20.5, 36.3, 47.2): k.chimney(wall, pale, b, 72.95, .75, .42, 54.2, 56.9)
    k.chimney(wall, pale, 24.9, 72.95, .42, .42, 54.2, 56.9); return k.out("Clarke's")
