"""The Horsfall Chapel (Alexander North, 1911-17), Trinity College:
red brick that tapers as it rises; six turrets with stone spirelets, a great west window sunk in rings of moulded brick over a stone porch, a low
vestry to the north, and a green copper fleche.

Surveyed as structure 815054 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
from shapely.geometry import Polygon, Point, box as rect
from cities.painted import DARK, GLASS
from cities.melbourne_cathedral import pointed
from cities.trinity.kit import Kit, RED, SAND, DRESS, LEAD, COPPER

TOP, PLOT, MOST = 67.9, (-22.4, 10.8, -60.5, -41.9), 45000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def chapel():
    """The Horsfall Chapel. Its front faces west; C is its middle line, and G the ground."""
    k = Kit(); F = k.F; brick, deep, stone, slate, copper = k.c(RED), k.c('#96402f'), k.c(DRESS), k.c('#8a7f78'), k.c(COPPER); C, G = -53.7, 40.2
    NAVE, CHOIR, EAVE, RIDGE = (-18.3, 2.3, C - 5.2, C + 5.2), (2.3, 9.2, C - 4.4, C + 4.4), 51.9, 57.75; slope = (RIDGE - EAVE) / 5.2; eave2 = RIDGE - 4.4 * slope
    BODY = (-17.6, *NAVE[1:]); F.block(brick, BODY, G, EAVE); F.block(brick, CHOIR, G, eave2); k.gabled(slate, BODY, EAVE, RIDGE, 'b'); k.gabled(slate, CHOIR, eave2, RIDGE - .04, 'b'); F.block(stone, (-17.7, 9.2, C - .12, C + .12), RIDGE - .15, RIDGE + .14)
    for q, z in ((BODY, EAVE), (CHOIR, eave2)): F.block(stone, q, G, 41.3, .12); F.block(stone, q, z - .55, z - .2, .1)
    def turret(b, a, big=1.0, top=55.0):
        """One of the six: eight-sided, drawn in as it climbs, under a little battlement and a stone spirelet."""
        r = 1.2 * big; k.turned(brick, b, a, [(r * 1.5, G), (r * 1.42, 46.6), (r * 1.22, 47.5), (r * 1.18, 51.0), (r, 51.9), (r, top)]); k.turned(stone, b, a, [(r * 1.52, G), (r * 1.5, 41.2), (r * 1.44, 41.35)])
        k.turned(stone, b, a, [(r + .02, top - .02), (r + .16, top + .15), (r + .16, top + .45), (r * .75, top + .46)]); k.turned(stone, b, a, [(r * .74, top + .3), (.05, top + 2.95)])
        for i in range(8):
            X = F.wall(b, a, i * 45).moved(d=r + .16); X.box(stone, -.24 * big, .24 * big, top + .45, top + .68, -.24, 0)
            if i % 2 == 0 and big >= 1: X = X.moved(d=-.16); X.relief(deep, Polygon([(-.13, 51.4), (.13, 51.4), (.13, 53.3), (0, 53.9), (-.13, 53.3)]), .18, -.1)     # the brick fillet that runs up into each face
    for b, a, g in ((-18.0, C + 4.35, 1.08), (-18.0, C - 4.35, 1.08), (2.1, C + 4.25, .95), (2.1, C - 4.25, .95), (8.5, C + 3.7, .98), (8.5, C - 3.7, .98)): turret(b, a, g)
    # ---- the west front: five rings of brick sinking to the great window
    W = F.wall(-19.05, C, 'W'); body = Polygon([(-4.6, G), (4.6, G), (4.6, 52.9), (0, 58.0), (-4.6, 52.9)]); HW, CR = 3.15, 54.2; n = 5
    big = pointed(0, 47.1, CR, HW, 9); W.relief(brick, body.difference(rect(-2.35, 44, 2.35, 47.3).union(big)), 0, -1.35)
    for i in range(n):
        h0, h1 = HW - i * .17, HW - (i + 1) * .17; W.relief(deep if i % 2 else brick, pointed(0, 47.1, CR - i * .34, h0, 9).difference(pointed(0, 46, CR - (i + 1) * .34, h1, 9)), -.17 * (i + 1), -1.35)
    W.relief(deep, pointed(0, 50.2, CR + .32, HW + .2, 9).difference(pointed(0, 46, CR, HW, 9)), .12, -.1); [W.box(stone, e * 3.3 - .2, e * 3.3 + .2, 49.9, 50.4, -.1, .3) for e in (-1, 1)]; [W.box(stone, min(e * 2.3, e * 3.6), max(e * 2.3, e * 3.6), 46.95, 47.25, -.9, .07) for e in (-1, 1)]
    hw, cr = HW - n * .17, CR - n * .34; X = W.moved(d=-1.05); X.relief(k.p('#3d524e', GLASS), pointed(0, 47.3, cr, hw, 9), 0, -.3)
    bars = lambda q, d=.16: [X.relief(stone, g, d, -.05) for g in getattr(q, 'geoms', [q]) if g.area > .004]
    win = pointed(0, 47.3, cr, hw, 9); bars(win.difference(pointed(0, 46, cr - .2, hw - .13, 9)))
    for u in (-1.41, -.47, .47, 1.41): bars(rect(u - .07, 47.3, u + .07, 50.6))
    for u in (-1.88, -.94, .94, 1.88): bars(pointed(u, 49.7, 50.95, .47, 4).difference(pointed(u, 49.0, 50.75, .36, 4)).intersection(win))      # five tall lights, cusped and cut into the head above
    bars(pointed(0, 50.3, 51.3, .47, 4).difference(pointed(0, 49.0, 51.1, .36, 4)))
    for u in (-1.41, 1.41): bars(pointed(u, 50.6, 51.9, .5, 4).difference(pointed(u, 49, 51.7, .38, 4)).intersection(win)); bars(rect(u - .05, 50.7, u + .05, 52.0).intersection(win))
    bars(Point(0, 51.95).buffer(.42, 3).difference(Point(0, 51.95).buffer(.28, 3)).intersection(win)); [bars(rect(u - .05, 50.9, u + .05, 52.2).intersection(win)) for u in (-.55, .55)]
    X.box(stone, -2.35, 2.35, 47.05, 47.32, -.1, .35); X.box(stone, -2.35, 2.35, 45.3, 47.05, -.2, .1)                                          # and under it a row of four small ones
    for u in (-1.8, -1.0, 1.0, 1.8): X.relief(k.gl, pointed(u, 45.5, 46.8, .28, 4), .2, 0)
    # its gable: a stone arcade, and chequers of brick and stone over it
    W.relief(stone, Polygon([(-3.05, 54.75), (3.05, 54.75), (2.2, 55.7), (-2.2, 55.7)]), .1, -.1); W.box(stone, -3.1, 3.1, 54.6, 54.78, -.1, .2)
    for u in (-2.1, -1.6, -1.1, -.6, .6, 1.1, 1.6, 2.1): W.relief(k.dark, pointed(u, 54.8, 55.5, .17, 4), .18, 0)
    for z in (55.95, 56.55): h = (58.0 - z) / 1.108 - .35; W.box(stone, -h, h, z, z + .3, -.1, .08)
    W.box(deep, -.16, .16, 54.8, 57.0, -.1, .26); W.relief(k.dark, pointed(0, 56.25, 57.1, .11, 4), .34, .2); k.gable(W, 0, 4.6, 52.9, 58.0, None, stone, 1.3, .1, -.02, .22)
    # the porch
    Q = W.moved(d=1.5); Q.relief(stone, Polygon([(-1.95, G), (1.95, G), (1.95, 44.3), (0, 46.7), (-1.95, 44.3)]).difference(pointed(0, G - 1, 44.75, 1.45, 7)), 0, -1.6); Q.relief(stone, Polygon([(-2.15, 44.05), (0, 46.7), (2.15, 44.05), (2.15, 44.35), (0, 47.05), (-2.15, 44.35)]), .14, -1.55)
    for i, h in enumerate((1.45, 1.28, 1.11)): Q.relief(k.c(SAND) if i == 1 else stone, pointed(0, G, 44.75 - i * .28, h, 7).difference(pointed(0, G - 1, 44.47 - i * .28, h - .17, 7)), -.18 * (i + 1), -1.5)
    Q.relief(k.p('#1f2836', DARK), pointed(0, G, 43.95, .94, 7), -.9, -1.4); Q.box(stone, -.95, .95, 43.0, 43.12, -1, -.82); Q.relief(k.gl, pointed(0, 43.14, 43.8, .8, 5), -.84, -1)
    for e in (-1, 1):
        q = sorted((e * 1.9, e * 2.65)); Q.box(stone, *q, G, 44.0, -1.5, .25); Q.moved(turn=0).relief(stone, Polygon([(q[0] - .05, 44.0), (q[1] + .05, 44.0), (q[1] + .05, 44.15), (sum(q) / 2, 45.1), (q[0] - .05, 44.15)]), .3, -1.5)
        q = sorted((e * 2.6, e * 3.4)); W.box(stone, *q, 43.9, 44.5, -.1, .14); [W.box(stone, e * (2.78 + .4 * i) - .1, e * (2.78 + .4 * i) + .1, 44.5, 44.72, -.1, .14) for i in range(2)]
    F.block(k.c('#9a9a98'), (-21.9, -19, C - 1.9, C + 1.9), G, 40.85); F.block(k.c('#9a9a98'), (-21.55, -19, C - 1.6, C + 1.6), 40.8, 41.05); [Q.moved(u=e * 1.45, d=1.0).box(k.iron, -.03, .03, 40.9, 42.0, -.9, -.84) for e in (-1, 1)]
    # ---- the east end: a gable over a tall window
    E = F.wall(9.3, C, 'E'); k.gable(E, 0, 3.6, 53.6, 57.9, brick, stone, .6, 1.6); E.box(brick, -3.3, 3.3, G, 53.0, -.4, .05)
    E.relief(deep, pointed(0, 46.2, 54.0, 2.1, 8).difference(pointed(0, 46, 53.5, 1.75, 8)), .2, -.1); k.window(E, 46.6, 53.3, 1.55, stone, lights=3, d=.05)
    # ---- its sides: buttresses, and a pair of lancets in each bay
    for e, side in ((1, 'N'), (-1, 'S')):
        Wn = F.wall(0, C + e * 5.2, side); U = lambda b: -e * b; bays = [(-16.3, -12.9), (-12.9, -9.4), (-9.4, -5.9), (-5.9, -2.4), (-2.4, 1.0)]
        for b0, b1 in bays:
            for d in (-.72, .72): k.window(k.at(Wn, U((b0 + b1) / 2) + d), 47.0, 50.7, .42, stone)
            if b0 > -16: k.buttress(Wn, U(b0), G, ((.95, 45.9), (.55, 50.2)), .34, brick, stone)
        V = F.wall(5.4, C + e * 4.4, side); [k.window(k.at(V, d), 47.0, 51.2, .42, stone) for d in (-.72, .72)]
    # the vestry and the cloister beside it, along the north side
    B = brick; F.block(B, (-14.8, 5.8, C + 5.1, -42.9), G, 44.1); F.block(stone, (-14.8, 5.8, C + 5.1, -42.9), 43.95, 44.15, .14); F.block(k.c(LEAD), (-14.5, 5.5, C + 5.1, -43.2), 44.1, 44.35); Wn = F.wall(0, -42.9, 'N')
    for q in ((-14.8, -14.5, -48.4, -42.9), (5.5, 5.8, -48.4, -42.9), (-14.8, 5.8, -43.2, -42.9)): F.block(B, q, 44.1, 44.6); F.block(stone, q, 44.6, 44.75, .07)
    F.block(B, (-11.75, -7.7, -48.5, -42.8), G, 47.3); k.gabled(slate, (-11.75, -7.7, -48.5, -42.9), 47.3, 49.35, 'a'); k.gable(F.wall(-9.72, -42.8, 'N'), 0, 2.03, 47.3, 49.35, B, stone); k.window(F.wall(-9.72, -42.72, 'N'), 45.2, 46.9, .55, stone, lights=2); k.window(F.wall(-9.72, -42.72, 'N'), 41.9, 43.6, .55, stone, lights=2, head='seg')
    k.row(Wn, [-2.45 * i for i in (-2, -1, 0, 1, 2)], lambda X: (X.relief(stone, pointed(0, 41.0, 43.35, .95, 6).difference(pointed(0, 40, 43.05, .75, 6)), .12, -.1), X.relief(k.gl, pointed(0, 41.0, 43.05, .75, 6), .05, -.1)))
    V = F.wall(-14.8, -45.6, 'W'); V.relief(stone, pointed(0, G, 43.1, .85, 6).difference(pointed(0, 39, 42.75, .6, 6)), .14, -.1); V.relief(k.p('#1f2836', DARK), pointed(0, G, 42.75, .6, 6), .05, -.1); k.window(k.at(Wn, 13.2), 41.8, 43.3, .5, stone, head='seg')
    # ---- the fleche
    b, a = -9.65, C; q = lambda h: (b - h, b + h, a - h, a + h); F.block(copper, q(1.3), 55.9, 58.3); F.block(k.c(LEAD), q(1.3), 58.25, 58.45, .12); F.block(k.dark, q(.85), 58.4, 60.3)
    for x in (-1, 1):
        for y in (-1, 1): F.block(copper, (b + x * .95 - .17, b + x * .95 + .17, a + y * .95 - .17, a + y * .95 + .17), 58.4, 60.5); k.turned(k.c(DRESS), b + x * 1.22, a + y * 1.22, [(.15, 58.3), (.15, 60.4), (.21, 60.5), (.02, 61.9)], 6)
    for sd, X, _ in F.faces(q(1.05)):
        X.relief(copper, rect(-1.05, 58.4, 1.05, 60.6).difference(pointed(0, 58, 60.25, .55, 5)), 0, -.15); [X.box(copper, -.6, .6, 58.6 + i * .33, 58.72 + i * .33, -.18, -.04) for i in range(5)]
        X.relief(copper, Polygon([(-.6, 60.5), (.6, 60.5), (0, 62.0)]), .1, -.6)
    k.turned(copper, b, a, [(1.12, 60.5), (.82, 61.3), (.1, 66.2)]); k.turned(k.c(LEAD), b, a, [(.1, 66.0), (.2, 66.2), (.08, 66.4), (.16, 66.65), (.05, 66.85), (.02, 67.9)], 6)
    return k.out('Horsfall Chapel')
