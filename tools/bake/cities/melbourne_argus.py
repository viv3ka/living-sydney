"""The Argus Building, 284 to 294 La Trobe Street, on the corner of Elizabeth Street (Godfrey and Spowers, 1924 to 1926): hand-built as painted pieces (cities/painted.py).

Built for The Argus newspaper, which was printed here until 1957. A long six-storey front in cement render on Elizabeth Street, its broad end bay stepping forward, its windows in pairs over a bracketed ledge and a row of
tall ones; a corner rounded off in three windows; and over the corner a square lantern tower with its corners cut, pairs of columns on every face, and a small balustrade under each window. The wall to La Trobe Street is plain.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls, the corner's curve, the tower's widths (top 61.6 m AHD), the cornices, and every window on Elizabeth Street, which show in its colours: one broad bay, then pairs five metres
    apart. In that year something white, a hoist or a sign, hid the first pair, which the photograph shows.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 817886: the plan.
  Wikimedia Commons, for measurement only. "Argus Centre photo 3.JPG" (CC BY-SA 3.0): the corner, the tower, the ornament, from the crossing. It is the only photograph to hand, and its camera could be solved only to 13 pixels in 2,600
    (0.3 m), so the heights rest on the survey.

How sure. Measured to about 0.3 m: Elizabeth Street's two upper thirds and the tower. Likely: the small windows of La Trobe Street, read aslant. A guess: everything below 23 m on Elizabeth Street, which trees hide, drawn as a plain storey of shop windows; the north end and
the lane wall; what has changed since 2018, when the building stood empty.
"""
import math
from shapely.geometry import Polygon, box as rect
from cities.corner_parts import Kit, balusters, band, frame, run, tier, wall
from cities.painted import Paint, ASHLAR, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, stroke

AT = (144.96100, -37.81040); AXIS = 339.8                              # +a up Elizabeth Street, whose front faces +b; La Trobe Street's faces -a
E, S, N, W = 16.85, 12.95, 77.0, -12.9
CB, CA, R = 12.0, 17.45, 4.5                                           # the rounded corner: its centre and radius
TB, TA = 7.0, 18.5                                                     # the tower's middle
PAIRS = [27.35 + 5.0 * i for i in range(10)]


def argus_building():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F); at = K.at
    st, trim, panel, glass, steel, roof, dark, shop = p('#c3b8a4', DARK), p('#cabfab', DARK), p('#b5aa96', DARK), p('#465257', GLASS), p('#3c403f', DARK), p('#8d8b86', DARK), p('#6c6558', DARK), p('#2f373c', GLASS)
    ash = p('#c3b8a4', ASHLAR)

    def sash(X, u, hw, z0, z1, d, lights=1, tr=None): X.box(glass, u - hw, u + hw, z0, z1, d - .4, d); frame(X, steel, u - hw, u + hw, z0, z1, d, lights, tr, .07)
    def plaque(X, u, hw, z0, z1, d, bars=True):
        """The sunk panel under a window, with its crossed rods."""
        X.relief(trim, rect(u - hw, z0, u + hw, z1).difference(rect(u - hw + .09, z0 + .09, u + hw - .09, z1 - .09)), d + .05, d - .05)
        if bars: m = (z0 + z1) / 2; X.relief(panel, Polygon([(u - .55, m + .16), (u, m - .2), (u + .55, m + .02), (u + .5, m - .06), (u, m - .3), (u - .58, m + .08)]), d + .05, d - .05); [X.relief(panel, rect(u + e * (hw - .35) - .13, m - .16, u + e * (hw - .35) + .13, m + .16).difference(rect(u + e * (hw - .35) - .06, m - .09, u + e * (hw - .35) + .06, m + .09)), d + .05, d - .05) for e in (-1, 1)]
    def swag(X, u, hw, z, d):
        """A garland between two rosettes, at a pier's head."""
        X.box(trim, u - hw, u + hw, z + .42, z + .56, d - .1, d + .08); X.box(trim, u - hw, u + hw, z - .5, z - .42, d - .1, d + .06); g = [(u - hw + .55 + (2 * hw - 1.1) * i / 8, z + .15 - .38 * math.sin(math.pi * i / 8)) for i in range(9)]
        X.relief(panel, Polygon(g + [(x, y + .1 + .1 * math.sin(math.pi * i / 8)) for i, (x, y) in reversed(list(enumerate(g)))]), d + .1, d - .05); [X.relief(panel, Polygon(gon(u + e * (hw - .35), z, .24, 9)), d + .1, d - .05) for e in (-1, 1)]

    X, L = F.wall(E, 0, 'E'), F.wall(0, S, 'S')
    # ---- the body and the roof
    F.block(st, (W + .4, E - 1.2, CA, N - .5), 13.0, 46.9); F.block(st, (W + .4, CB - .2, S + .55, CA + .1), 13.0, 46.9); F.block(roof, (W + .5, E - .8, CA + .5, N - .6), 46.8, 47.05); F.block(roof, (W + .5, CB - .3, S + .5, CA + .6), 46.8, 47.04); F.block(st, (-3.4, 5.1, 30.0, 44.7), 46.9, 50.0); F.block(roof, (-3.6, 5.3, 29.8, 44.9), 50.0, 50.15)
    Y = F.wall(0, N, 'N'); Y.box(st, -E, -W, 13.0, 48.5, -.5, 0); Z = F.wall(W, 0, 'W'); wall(Z, st, -N, -S, 13.0, 47.4, [([-N + 4 + 5 * i for i in range(12)], z, z + 2.3, .7) for z in (20.0, 25.0, 30.0, 34.0, 38.6, 43.2)]); [Z.box(glass, -N + 4 + 5 * i - .7, -N + 4 + 5 * i + .7, z, z + 2.3, -.9, -.4) for i in range(12) for z in (20.0, 25.0, 30.0, 34.0, 38.6, 43.2)]

    # ---- La Trobe Street: a plain wall, small windows, and the raised part under the tower
    ws = [8.75, 7.25, 4.75, 3.25, .2, -1.3, -3.4, -4.9, -7.0, -8.5, -10.6, -12.0]; rows = [(z0, z1) for z0, z1 in ((24.0, 26.2), (28.5, 30.8), (33.3, 36.3), (38.5, 41.0), (43.0, 45.8))]
    wall(L, st, W, 11.6, 13.0, 47.2, [(ws, a, b, .42) for a, b in rows]); [(sash(L, u, .42, a, b, -.3, 1, a + (b - a) * .55), L.box(trim, u - .55, u + .55, a - .14, a, -.1, .08)) for u in ws for a, b in rows]
    L.box(st, 2.0, 11.75, 47.1, 50.3, -.5, .04); run(L, trim, 2.0, 11.75, band(46.9, 47.1, .1)); run(L, trim, 2.0, 11.75, band(50.3, 50.6, .15, .3), 1, 0); run(L, trim, 2.0, 11.75, band(50.9, 51.3, .28, .5), 1, 0); L.box(st, 2.0, 11.75, 50.5, 51.5, -.5, .1)
    run(L, trim, W, 2.0, band(46.9, 47.1, .12)); run(L, trim, W, 2.0, band(47.8, 48.1, .14, .3)); run(L, trim, W, 2.0, band(48.1, 48.5, .5, .68)); L.box(st, W, 2.0, 47.0, 49.0, -.5, .06)

    # ---- the rounded corner, its three windows to a floor
    P = lambda o, t: (CB + (R + o) * math.sin(t), CA - (R + o) * math.cos(t))
    def round_(m, o0, o1, z0, z1, t0=0.0, t1=math.pi / 2, n=10):
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        for a, b in zip(ts, ts[1:]): loft(m, [[at(*q, z) for q in (P(o0, a), P(o0, b), P(o1, b), P(o1, a))] for z in (z0, z1)])
    F.plan(st, [(CB - .3, CA - 3.3), (CB + 2.3, CA - 2.3), (CB + 3.3, CA + .2), (CB - .3, CA + .2)], 13.0, 46.9)                   # a plain core, which holds the corner's shape from far off
    levels = [(15.0, 21.5), (24.3, 26.0), (26.2, 30.6), (33.3, 36.3), (38.5, 41.0), (43.0, 45.8)]; cs = [math.pi / 2 * (.5 + d) for d in (-.27, 0, .27)]; h = .155; cut = [0.0] + [c + e * h for c in cs for e in (-1, 1)] + [math.pi / 2]
    for a, b in zip([13.0] + [q[1] for q in levels], [q[0] for q in levels] + [47.0]): round_(st, -.6, -.1, a, b)
    for a, b in levels:
        for t0, t1 in zip(cut[::2], cut[1::2]): round_(st, -.6, -.1, a, b, t0, t1, 2)
        round_(glass, -1.0, -.5, a - .02, b + .02); [(round_(steel, -.55, -.38, a, b, c + e * h - .008 * (1 + e), c + e * h + .008 * (1 - e), 1)) for c in cs for e in (-1, 1)]
    for c in cs:
        G = F.wall(*P(-.1, c), 180 - math.degrees(c))
        for a, b in levels[3:]: G.box(trim, -.78, .78, a - .14, a, -.1, .1); plaque(G, 0, .68, a - 1.75, a - .5, 0, False); G.relief(panel, rect(-.3, a - 1.3, .3, a - .95).difference(rect(-.17, a - 1.2, .17, a - 1.05)), .04, -.05)
    for t in (.05, math.pi / 2 - .05): G = F.wall(*P(-.1, t), 180 - math.degrees(t)); G.box(st, -.28, .28, 13.0, 46.9, -.4, .12); G.box(panel, -.3, .3, 45.2, 46.0, 0, .2)
    for o0, z0, z1 in ((.06, 46.0, 46.25), (.16, 46.25, 46.5), (.05, 46.5, 48.4), (.22, 48.4, 48.65), (.55, 48.65, 48.85), (.72, 48.85, 49.25), (.3, 49.25, 49.55)): round_(trim if o0 > .1 else st, -.6, o0, z0, z1)
    for o0, z0, z1 in ((.3, 22.2, 22.5), (.12, 31.6, 32.1)): round_(trim, -.4, o0, z0, z1)

    # ---- Elizabeth Street: the broad bay, which stands forward, and the ten that follow
    a0, a1 = CA, 25.1; u = 21.75; D = .3; B = X.moved(d=D)
    bw = [(15.8, 20.8), (24.3, 30.6), (33.3, 36.4), (38.5, 41.0), (43.0, 45.8)]; wall(B, st, a0, a1, 13.0, 46.2, [([u], a, b, 1.6) for a, b in bw], 0, .8)
    for a, b in bw: sash(B, u, 1.55, a, b, -.4, 1, b - .95); [B.box(steel, u + e * .8 - .09, u + e * .8 + .09, a, b, -.5, -.3) for e in (-1, 1)]; B.box(trim, u - 1.7, u + 1.7, a - .14, a, -.2, .1); plaque(B, u, 1.55, a - 1.65, a - .35, 0) if a > 25 else None
    for v, w in ((18.85, 1.2), (24.25, .8)): B.box(st, v - w, v + w, 22.6, 44.9, -.1, .14); swag(B, v, w, 45.45, .14)
    for z0, z1, o, o1 in ((46.0, 46.25, .2, .2), (46.25, 46.5, .3, .36), (48.4, 48.65, .26, .4), (48.65, 48.85, .7, .7), (48.85, 49.3, .74, .95), (49.3, 49.6, .4, .4)): run(B, trim, a0 + .2, a1, band(z0, z1, o, o1), 0, 1)
    B.box(st, a0, a1, 46.2, 49.6, -.8, .12); run(B, trim, a0 + .2, a1, band(31.5, 32.1, .16, .26), 0, 1); run(B, trim, a0 + .2, a1, band(22.2, 22.6, .2, .4), 0, 1)
    M = X.moved(d=-.15); up = [(38.5, 41.0), (43.0, 45.7)]; cuts = [a1] + [(x + y) / 2 for x, y in zip(PAIRS, PAIRS[1:])] + [N]
    for v, lo, hi in zip(PAIRS, cuts, cuts[1:]):
        for a, b in up:
            [sash(M, v + e * .95, .62, a, b, -.35, 1, a + (b - a) * .5) for e in (-1, 1)]; M.box(trim, v - 1.75, v + 1.75, a - .14, a, -.2, .1)
        wall(M, st, lo, hi, 37.9, 46.1, [([v - .95, v + .95], a, b, .62) for a, b in up], 0, .7); plaque(M, v, 1.6, 41.35, 42.7, 0)
        for e, x in ((-1, lo), (1, hi)): M.box(st, *sorted((x, x - e * .62)), 37.9, 46.0, -.1, .14)
        wall(X, st, lo, hi, 31.0, 37.95, [([v], 33.5, 36.1, 1.62)], .1, .8); sash(X, v, 1.6, 33.5, 36.1, -.3, 1, 35.3); [X.box(steel, v + e * .8 - .08, v + e * .8 + .08, 33.5, 36.1, -.4, -.2) for e in (-1, 1)]                     # the windows under the ledge
        for e in (-1, 1): X.relief(trim, rect(v + e * 2.02 - .26, 33.5, v + e * 2.02 + .26, 36.0).difference(rect(v + e * 2.02 - .18, 33.58, v + e * 2.02 + .18, 35.92)), .15, 0); X.relief(panel, Polygon(gon(v + e * 2.02, 35.4, .15, 9)), .15, 0)
        for x in (lo + .35, hi - .35): X.moved(u=x, turn=90).relief(panel, Polygon([(.05, 36.5), (.3, 36.55), (.36, 36.9), (.62, 37.2), (.62, 37.5), (.05, 37.5)]), .17, -.17)
        wall(X, st, lo, hi, 22.5, 31.1, [([v], 23.2, 30.7, 1.75)], -.1, .8); sash(X, v, 1.75, 23.2, 30.7, -.6, 4, 28.6); X.box(panel, v - 1.75, v + 1.75, 26.5, 27.3, -.9, -.45); X.box(st, lo, lo + .6, 23.0, 31.0, -.3, .16); X.box(st, hi - .6, hi, 23.0, 31.0, -.3, .16)
        wall(X, st, lo, hi, 13.0, 22.6, [([v], 15.8, 20.8, 1.95)], 0, .8); sash(X, v, 1.95, 15.8, 20.8, -.5, 3, 19.6)
    for z0, z1, o, o1 in ((31.1, 31.35, .2, .2), (31.9, 32.1, .3, .36), (32.7, 33.1, .5, .72), (36.15, 36.35, .18, .24), (37.5, 37.75, .66, .8), (37.75, 37.95, .84, .9), (22.2, 22.6, .2, .4)): run(X, trim, a1, N, band(z0, z1, o, o1))
    X.box(st, a1, N, 31.1, 33.0, -.3, .2); M.box(st, a1, N, 46.0, 49.2, -.7, .06)
    for z0, z1, o, o1 in ((46.0, 46.25, .16, .16), (46.25, 46.5, .26, .32), (48.0, 48.25, .2, .36), (48.25, 48.45, .62, .62), (48.45, 48.85, .66, .86), (48.85, 49.15, .35, .35)): run(M, trim, a1, N, band(z0, z1, o, o1))

    # ---- the tower over the corner
    sq = lambda m, h, z0, z1: F.block(m, (TB - h, TB + h, TA - h, TA + h), z0, z1)
    cut8 = lambda h, c: [(TB + x, TA + y) for x, y in ((-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c))]
    sq(st, 5.9, 46.8, 53.0); sq(trim, 6.25, 51.0, 51.4); sq(st, 5.75, 52.9, 53.55); sq(trim, 5.95, 53.4, 53.7); F.plan(st, cut8(4.45, 1.5), 53.6, 60.0)
    for h, z0, z1 in ((4.6, 59.6, 59.9), (4.75, 59.9, 60.1), (4.55, 60.1, 60.7), (4.95, 60.7, 60.95), (5.1, 60.95, 61.25), (4.6, 61.2, 61.55)): F.plan(trim if h != 4.55 else st, cut8(h, 1.5), z0, z1)
    for s in 'SWNE':
        V = F.wall(TB, TA, s).moved(d=4.45); sash(V, 0, .85, 55.6, 58.9, .04, 3, 57.2); V.relief(trim, rect(-1.2, 54.0, 1.2, 59.3).difference(rect(-.9, 54.2, .9, 59.0)), .18, -.05); V.box(steel, -.85, .85, 54.1, 55.1, -.1, .05); V.box(st, -.9, .9, 55.1, 55.6, -.1, .12)
        V.box(trim, -1.35, 1.35, 53.5, 53.75, .2, 1.45); V.box(trim, -1.35, 1.35, 54.55, 54.72, 1.15, 1.45); [V.box(trim, *sorted((e * 1.1, e * 1.35)), 53.7, 54.6, .9, 1.43) for e in (-1, 1)]; balusters(V, trim, -1.05, 1.05, 53.75, 54.56, 1.3, .24, .08)
        for e in (-1, 1):
            for x in (1.75, 2.85):                                                                                                   # its columns, in pairs, under a piece of entablature that comes forward with them
                Rg = lambda r, z, n=10: [V.P(e * x + r * math.cos(t), z, .55 + r * math.sin(t)) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]
                V.box(trim, e * x - .42, e * x + .42, 53.6, 53.85, .1, .97); loft(trim, [Rg(.4, 53.85), Rg(.4, 53.98), Rg(.33, 54.1)]); loft(st, [Rg(.32, 54.1), Rg(.315, 55.8), Rg(.27, 59.2)]); loft(trim, [Rg(.28, 59.18), Rg(.36, 59.38), Rg(.38, 59.5)]); V.box(trim, e * x - .4, e * x + .4, 59.5, 59.66, .1, .95)
            q = sorted((e * 1.3, e * 3.3)); V.box(st, *q, 59.64, 60.72, 0, .9); V.box(trim, *q, 59.9, 60.05, 0, .97); V.box(trim, q[0] - .15, q[1] + .15, 60.7, 60.95, 0, 1.25); V.box(trim, q[0] - .25, q[1] + .25, 60.95, 61.25, 0, 1.4); V.box(st, *q, 61.2, 61.6, -.3, .95)
    F.plan(roof, cut8(4.3, 1.4), 61.3, 61.62)
    return p.models('Argus Building')
