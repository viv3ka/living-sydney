"""The Sharwood Room, built about 1886 as the college's laboratory: one tall brick room, its four windows a side in quoined stone between buttresses."""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.kit import BLUESTONE
from cities.trinity.hall_parts import face, solid, sash, core, coping, cambered, over, disc, worn, laid

Q = (69.35, 76.55, 82.1, 92.87); MID, RIDGE, SLOPE, G = 72.95, 52.5, .98, 42.6


def sharwood(k, cabinet=True):
    F = k.F; brick, course, soft, pale, grey, slate, black = laid(k, '#7c5346'), k.c('#7c5346'), k.c('#8a5345'), worn(k, '#c6b28a'), worn(k, '#8b8778'), k.c('#6c594f'), k.c('#26282c'); blue = k.c(BLUESTONE); door = k.p('#23283a', 17); grey2 = worn(k, '#b8ad95')
    b0, b1, a0, a1 = Q; h = (b1 - b0) / 2; eave = RIDGE - SLOPE * h; core(k, brick, Q, G, 48.6, (MID, RIDGE - .3)); F.block(blue, Q, G, 43.68, .09)
    def pent(x, top, lo=G): return Polygon([(-x, lo), (x, lo), (x, top - SLOPE * x), (0, top), (-x, top - SLOPE * x)])
    def quoined(u, w0, w1, x, out, rise, course=.36):
        """A stone surround to an opening: a pointed head, and jambs of long and short stones by turns."""
        s = w1 - rise; parts = [over(cambered(u, w0, w1, x, rise), s - .02, .27)]; n = round((s - w0) / course); c = (s - w0) / n
        for i in range(n): d = out if i % 2 else out - .14; parts.append(rect(u - x - d, w0 + i * c - .002, u + x + d, w0 + (i + 1) * c + .002))
        return unary_union(parts).simplify(.004)
    # ---- the sides: windows with a blind panel in their heads, buttresses, a dentilled brick cornice
    at = (83.75, 86.25, 88.75, 91.25); legs = (82.42, 85.0, 87.5, 90.0, 92.55)
    for side, b, e in (('E', b1, 1), ('W', b0, -1)):
        W = F.wall(b, 0, side); us = [e * a for a in at]; u0, u1 = sorted((e * a0, e * a1))
        face(W, rect(max(u0, -a1 + .34), G, min(u1, a1 - .34), eave - .05), brick, [cambered(u, 45.12, 47.94, .43, .45) for u in us], [(pale, quoined(u, 45.12, 47.94, .43, .26, .45)) for u in us] + [(pale, rect(u - .78, 44.86, u + .78, 45.12)) for u in us])
        for u in us: sash(k, W, u, 45.12, 47.35, .43, 46.25); W.box(k.c('#a5805a'), u - .45, u + .45, 47.35, 47.96, -.32, -.24); W.box(k.iron, u - .43, u + .43, 47.3, 47.4, -.3, -.17)
        k.row(W, [e * a for a in legs], lambda X: leg(k, X, brick, grey))
        W.box(k.c('#5f4438'), u0, u1, 48.6, 48.76, -.05, .05); k.dentils(W, u0 + .1, u1 - .1, 48.62, course, .25, .12, .13); W.box(course, u0, u1, 48.74, 48.9, -.05, .16); W.box(k.iron, u0, u1 if e < 0 else u1 + .2, 48.8, 48.95, .12, .3)
    if cabinet: F.wall(b0, 0, 'W').box(k.c('#c9c9c4'), -89.1, -88.4, 43.8, 44.8, .02, .2)                                                     # a white cabinet under the third window
    # ---- the roof
    F.frustum(slate, (b0 + .3, b1 - .3, a0 + .6, a1 - .6), (MID - .03, MID + .03, a0 + .6, a1 - .6), 48.72, RIDGE - .22)                       # what the far map shows once the slates are too thin for it
    for s in (-1, 1): solid(k, slate, [(MID, 82.45, RIDGE), (MID, 93.12, RIDGE), (MID + s * (h + .22), 93.12, RIDGE - SLOPE * (h + .22)), (MID + s * (h + .22), 82.45, RIDGE - SLOPE * (h + .22))][::s], .18)
    F.block(k.c('#a7a49e'), (MID - .1, MID + .1, 82.5, 93.1), RIDGE - .07, RIDGE + .05)
    # ---- north: two windows and a loft door under brick arches, black bargeboards
    N = F.wall(MID, a1, 'N'); wins = (-1.45, 1.45)
    face(N, pent(h, RIDGE - .2), laid(k, '#6f493e'), [cambered(u, 44.5, 47.8, .48, .42) for u in wins] + [cambered(0, 50.72, 51.9, .36, .36, 0)],
         [(pale, Polygon([(u - .08, 47.84), (u + .08, 47.84), (u + .15, 48.17), (u - .15, 48.17)])) for u in wins] + [(soft, over(cambered(u, 44.5, 47.8, .48, .42), 47.38, .25)) for u in wins] + [(pale, rect(u - .8, 44.2, u + .8, 44.5)) for u in wins] + [(soft, over(cambered(0, 50.72, 51.9, .36, .36, 0), 51.54, .22)), (soft, rect(-.55, 50.58, .55, 50.72))])
    for u in wins: sash(k, N, u, 44.5, 47.1, .48, 45.85); N.box(k.c('#8a6a4c'), u - .5, u + .5, 47.1, 47.82, -.32, -.24); N.box(k.iron, u - .48, u + .48, 47.04, 47.16, -.3, -.17)
    N.box(black, -.38, .38, 50.7, 51.92, -.3, -.2); [N.box(k.iron, u - .02, u + .02, 50.72, 51.5, -.24, -.14) for u in (-.24, -.08, .08, .24)]
    x = h + .25; [N.relief(black, Polygon([(0, RIDGE + .06), (s * x, RIDGE + .06 - SLOPE * x), (s * x, RIDGE - .17 - SLOPE * x), (0, RIDGE - .17)]), .32, .2) for s in (-1, 1)]
    # ---- south: a coped gable on stone kneelers, two roundels, and the porch
    S = F.wall(MID, a0, 'S'); slits = [Polygon([(s * 2.34, 50.35), (s * 2.0, 50.35), (s * 2.0, 50.72)]) for s in (-1, 1)] + [Polygon([(s * 1.12, 51.55), (s * .78, 51.55), (s * .78, 51.92)]) for s in (-1, 1)]; eye = unary_union([disc(0, 51.5, .36, 16), rect(-.5, 51.38, .5, 51.62), rect(-.12, 51.0, .12, 52.0)]).simplify(.003)
    face(S, pent(h, RIDGE + .12), brick, [disc(0, 51.5, .17, 12)], [(pale, eye), (pale, Polygon([(-.3, RIDGE + .12 - .3), (.3, RIDGE + .12 - .3), (0, RIDGE + .12)]))] + [(pale, q) for q in slits] + [(grey2, rect(min(s * 3.02, s * h), 48.45, max(s * 3.02, s * h), 48.85)) for s in (-1, 1)])
    S.box(k.iron, -.19, .19, 51.31, 51.69, -.3, -.2); coping(S, 0, h - .1, h - .1, eave + .18, RIDGE + .1, eave + .18, k.c('#57594f'), .2, .1, -.5)
    for s in (-1, 1): K = S.moved(u=s * h); g = lambda pts: Polygon([(s * x, z) for x, z in pts]); K.relief(grey2, g([(-.2, 48.4), (.02, 48.34), (.12, 48.44), (.17, 48.66), (.17, 49.6), (-.2, 49.6)]), .04, -.46); K.relief(worn(k, '#77765c'), g([(-.34, 49.58), (.21, 49.58), (.21, 49.72), (-.1, 49.86), (-.34, 49.86)]), .1, -.5)
    k.row(S, [-3.34, 3.34], lambda X: leg(k, X, brick, grey, .18))
    P = S.moved(u=.06, d=.34); wall = Polygon([(-1.55, G), (1.55, G), (1.55, 46.45), (0, 47.95), (-1.55, 46.45)]); opening = cambered(.1, G, 46.47, .72, .48); ring = [cambered(.1, 45.9, 46.82, 1.03, .74)] + [rect(.1 - 1.03 - d, 43.5 + .48 * i - .002, .1 + 1.03 + d, 43.98 + .48 * i + .002) for i, d in enumerate((.3, 0, .28, 0, .26))]
    jamb = unary_union(ring).intersection(wall).simplify(.004); corner = [rect(min(s * 1.14, s * 1.55), z0, max(s * 1.14, s * 1.55), z1) for s in (-1, 1) for z0, z1 in ((45.75, 46.4), (45.3, 45.6))]; lug = unary_union([disc(.1, 47.26, .41, 16), rect(-.38, 47.17, .58, 47.35)]).simplify(.003)
    face(P, wall, brick, [opening, disc(.1, 47.26, .17, 12)], [(pale, jamb), (pale, lug), (pale, Polygon([(-.2, 47.75), (.2, 47.75), (0, 47.95)]))] + [(pale, c) for c in corner])
    coping(P, 0, 1.55, 1.55, 46.45, 47.95, 46.45, k.c('#77756a'), .16, .12, -.44); P.box(k.iron, -.08, .28, 47.08, 47.44, -.3, -.18)
    for s in (-1, 1):
        for z, d in ((44.3, .2), (45.2, .1)): P.relief(pale, Polygon([(s * 1.5, z), (s * (1.55 + d), z), (s * (1.55 + d), z + .06), (s * 1.55, z + .3), (s * 1.5, z + .3)]), .02, -.3); P.box(brick, min(s * 1.5, s * (1.55 + d)), max(s * 1.5, s * (1.55 + d)), G, z + .01, -.3, -.02) if d == .2 else None
    for s in (-1, 1):
        L = (.1 - .72, .1 - .02) if s < 0 else (.1 + .02, .1 + .72); P.box(door, *L, G, 46.0, -.3, -.2); P.relief(door, Polygon([(L[0], 45.98), (L[1], 45.98), (L[1], 46.1 if s > 0 else 46.46), (L[0], 46.1 if s < 0 else 46.46)]), -.2, -.3)
        for i in range(4): P.box(k.p('#39405a', 17), L[0] + .1, L[1] - .1, 43.55 + .58 * i, 43.95 + .58 * i, -.22, -.12)
    S.box(blue, -.75, .95, G, 43.42, 0, .7)


def leg(k, X, m, cap, w=.28):
    """A buttress in two stages, each with a weathered stone head."""
    X.box(m, -w, w, G, 45.5, -.1, .55); X.box(m, -w, w, 45.5, 47.85, -.1, .34); X.box(k.c(BLUESTONE), -w - .05, w + .05, G, 43.68, -.1, .64); Y = X.moved(turn=90)
    Y.relief(cap, Polygon([(.28, 45.48), (.61, 45.48), (.61, 45.58), (.28, 45.86)]), w + .04, -w - .04); Y.relief(cap, Polygon([(-.1, 47.83), (.4, 47.83), (.4, 47.95), (-.1, 48.34)]), w + .04, -w - .04)
