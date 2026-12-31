"""St Paul's Cathedral, Melbourne (William Butterfield, 1880-91; its spires John Barr, 1926-32): hand-built as painted pieces
(cities/painted.py), on the corner of Swanston and Flinders Streets.

A long Gothic church of brown sandstone banded in paler stone, its ritual west front turned south to Flinders Street: a gable between
two towers, chequered above the porch, with a great four-light window. The spires came forty years later in redder Sydney stone,
and the colour changes in a line across the towers. The tallest, over the crossing, reaches about 95 m from the street.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 819362: the plan, and the levels 10.1 (the terrace), 21.2 (the
    aisles), 37.7 (the roofs), 61.7 (the two front spires' tips) and 101.3 m AHD (the crossing spire's).
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the church's axis.
  Photographs on Wikimedia Commons: "St. Paul's Cathedral Tower" (square on to the front: every level there is read off it, between
    the surveyed terrace and tips), "St. Paul's Cathedral (16191479786)" (from Eureka Tower: the roofs and the Swanston Street side)
    and "St Paul's Cathedral, Melbourne, AU" (the north end, the transept and the crossing tower's stages).

The front's levels are good to about 0.4 m, the crossing tower's to about 1.5 m. The east side, which none of these shows, follows
the west. Simplified: tracery, crockets and the pinnacles' ornament.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from cities.painted import Paint, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_cathedral import pointed

LON, LAT, AXIS, MID = 144.96785, -37.81700, 339.45, -12.25       # +a runs north up the church, +b east; MID is its centre line's b
STONE, DRESS, BAND, RED, RED2, TILE, TILE2 = '#705a40', '#b09468', '#8c7250', '#a5532e', '#87401f', '#6b5140', '#5a4436'   # linear light, as melbourne_station.py explains
G, TERR, EAVE, RIDGE, SPLIT = 7.5, 10.1, 29.6, 36.6, 32.5        # m AHD: the walls' foot, the terrace, the high roofs, and where the red stone starts


def st_pauls():
    F = Frame(LON, LAT, AXIS); F.O = F.O + F.B * MID; F._plan = F.wall(0, 0, 'N'); p = Paint(); stone, dress, band, red, red2, tile, tile2 = (p(c) for c in (STONE, DRESS, BAND, RED, RED2, TILE, TILE2))
    gl, lou, verd, step = p('#20272d', GLASS), p('#2a211c', DARK), p('#5f8a76'), p('#5d6062', DARK); Pt = lambda b, a, z: F.O + F.B * b + F.A * a + np.array([0, 0, z])
    def cone(m, b, a, r0, r1, z0, z1, n=8): F.plan(m, gon(b, a, r0 / math.cos(math.pi / n), n), z0, z1, taper=r1 / r0, about=(b, a))
    def opening(W, u, w0, w1, hw, lights=2, m=None, fill=None, f=.3, d=0.0):
        """A pointed window in a stone frame, with its mullions and, if it is large, a round of tracery in the head."""
        m = m or dress; W = W.moved(d=d); o = pointed(u, w0, w1, hw); W.relief(m, pointed(u, w0 - .2, w1 + f * 1.5, hw + f).difference(o), .3, -.1); W.relief(fill or gl, o, .14, -.1)
        for i in range(1, lights): x = u - hw + 2 * hw * i / lights; W.box(m, x - .1, x + .1, w0, w1 - 1.2 * hw, 0, .26)
        if hw > 1.0: c = w1 - 1.0 * hw; W.relief(m, Point(u, c).buffer(.52 * hw, 3).difference(Point(u, c).buffer(.34 * hw, 3)), .26, 0)
    def roundel(W, u, w, r, m=None): W.relief(m or dress, Point(u, w).buffer(r + .45, 4).difference(Point(u, w).buffer(r, 4)), .3, -.1); W.relief(gl, Point(u, w).buffer(r, 4), .14, -.1)
    def courses(W, u0, u1, z0, z1, every=2.1):
        """The paler courses that band the brown walls."""
        for z in np.arange(z0, z1 - .4, every): W.box(band, u0, u1, z, z + .42, -.1, .1)
    def string(q, z, m=None, out=.25, h=.35): F.block(m or dress, q, z, z + h, out)
    def pinnacle(b, a, z, h, r=.42, m=None):
        """A square shaft under a gabled cap and a spirelet."""
        m = m or red; F.block(m, (b - r, b + r, a - r, a + r), z - .4, z + .36 * h); F.block(red2 if m is red else m, (b - r, b + r, a - r, a + r), z + .32 * h, z + .4 * h, .14); F.plan(m, gon(b, a, r * 1.35, 8), z + .4 * h, z + h - .4, taper=.1, about=(b, a)); F.block(red2 if m is red else m, (b - .16, b + .16, a - .16, a + .16), z + h - .7, z + h)
    def gableroof(q, z0, z1, m=tile, over=.3):
        b0, b1, a0, a1 = q
        if b1 - b0 < a1 - a0: c = (b0 + b1) / 2; F.frustum(m, (b0 - over, b1 + over, a0, a1), (c - .06, c + .06, a0, a1), z0, z1); F.block(tile2, (c - .18, c + .18, a0, a1), z1 - .2, z1 + .15)
        else: c = (a0 + a1) / 2; F.frustum(m, (b0, b1, a0 - over, a1 + over), (b0, b1, c - .06, c + .06), z0, z1); F.block(tile2, (b0, b1, c - .18, c + .18), z1 - .2, z1 + .15)
    def buttress(b, a, side, z0, tops, w=.55, m=None):
        """A stepped buttress standing out from (b, a) toward a side: (depth, top) pairs from the foot up, each with a sloped head."""
        W = F.wall(b, a, side); lo = z0
        for d, z in tops: W.box(m or dress, -w, w, lo, z, -.2, d); W.relief(m or dress, rect(-w, z - .05, w, z + .5), lambda u, v, z=z, d=d: np.where(v > z + .2, .05, d), -.2); lo = z
    def spire(b, a, r0, z0, z1, gap, n=8):
        """An eight-sided spire, a crocketed rib up every angle, its finial and a green cross."""
        cone(red, b, a, r0, .16, z0, z1); q0, q1 = gon(b, a, r0 / math.cos(math.pi / 8), 8), gon(b, a, .17, 8)
        for (x0, y0), (x1, y1) in zip(q0, q1):
            out = F.B * (x0 - b) + F.A * (y0 - a); red2.beam(Pt(x0, y0, z0), Pt(x1, y1, z1), out / np.linalg.norm(out), .22, .3); k = int((z1 - z0) / gap)
            for i in range(1, k): t = i / k; c = .2 * (1 - .4 * t); x, y = x0 + (x1 - x0) * t * .985 + (x0 - b) * .03, y0 + (y1 - y0) * t * .985 + (y0 - a) * .03; F.block(red2, (x - c, x + c, y - c, y + c), z0 + (z1 - z0) * t - .14, z0 + (z1 - z0) * t + .16)
        cone(red2, b, a, .42, .42, z1 - .5, z1 - .1, 6); cone(red2, b, a, .3, .3, z1 - .1, z1 + .3, 6); F.plan(verd, gon(b, a, .1, 4), z1 + .2, z1 + 2.7); X = F.wall(b, a, 'S'); X.box(verd, -.55, .55, z1 + 1.6, z1 + 1.78, -.08, .08); X.relief(verd, Point(0, z1 + 1.69).buffer(.42, 3).difference(Point(0, z1 + 1.69).buffer(.27, 3)), .07, -.07)

    # ---------------------------------------------------------------- nave, choir and transepts under their high roofs; the aisles
    HW, AW, S0, XS, XN, N1 = 6.1, 10.9, -10.4, 39.9, 53.7, 69.7       # half widths of nave and aisles; the front, the crossing and the north end
    NAVE, CHOIR, TRANS = (-HW, HW, S0, XS), (-HW, HW, XN, N1), (-14.2, 16.6, XS + .3, XN - .3)
    for q in (NAVE, CHOIR, TRANS): F.block(stone, q, G, EAVE); F.block(dress, q, EAVE - .7, EAVE - .25, .15); F.block(band, q, EAVE - .25, EAVE + .1, .3)
    gableroof(NAVE, EAVE, RIDGE); gableroof(CHOIR, EAVE, RIDGE); gableroof(TRANS, EAVE, RIDGE)
    def aisle(s, a0, a1, bays):
        """An aisle on side s: its wall and lean-to roof, and by each bay a pair of lancets, a buttress and the clerestory above."""
        q = tuple(sorted((s * HW, s * AW))) + (a0, a1); F.block(stone, q, G, 17.6); F.block(dress, q, 17.0, 17.4, .14); F.block(band, q, 17.4, 17.8, .3); hi = tuple(sorted((s * HW, s * (HW + .1)))) + (a0, a1); F.frustum(tile2, (q[0] - (.3 if s < 0 else 0), q[1] + (.3 if s > 0 else 0), a0, a1), hi, 17.7, 22.6)
        W, C = F.wall(s * AW, 0, 'E' if s > 0 else 'W'), F.wall(s * HW, 0, 'E' if s > 0 else 'W'); n = bays; k = (a1 - a0) / n; ends = sorted((s * a0, s * a1)); courses(W, *ends, 11.6, 16.6); courses(C, *ends, 23.6, 28.6, 1.9); string(q, 11.0, dress, .2)
        for i in range(n):
            m = a0 + (i + .5) * k
            for e in (-.95, .95): opening(W, s * m + e, 12.2, 16.2, .55, 1, d=.02)
            for e in (-1.15, 1.15): opening(C, s * m + e, 23.7, 28.2, .8, 2, d=.02)
            if i: buttress(s * AW, a0 + i * k, 'E' if s > 0 else 'W', G, ((1.5, 12.2), (.95, 16.4)))
            C.box(dress, s * (a0 + i * k) - .22, s * (a0 + i * k) + .22, 22.6, EAVE - .3, -.1, .22)
    for s in (-1, 1): aisle(s, -2.9, XS, 8); aisle(s, XN, 62.0, 2)
    # ---------------------------------------------------------------- the gabled ends: transepts and the north end
    def gable(W, h, apex, z0=EAVE, m=stone):
        W.relief(m, Polygon([(-h, z0 - .1), (h, z0 - .1), (0, apex)]), .25, -.9); W.relief(dress, Polygon([(-h - .1, z0 - .3), (0, apex - .3), (h + .1, z0 - .3), (h + .1, z0 + .45), (0, apex + .5), (-h - .1, z0 + .45)]), .5, -.95); W.box(dress, -.16, .16, apex + .3, apex + 2.0, -.55, -.25); W.box(dress, -.6, .6, apex + 1.1, apex + 1.4, -.55, -.25); roundel(W, 0, z0 + 3.2, .62)
    def corner(b, a, side_b, side_a, top=30.6, cap=6.4):
        """The corner of a gabled end: a buttress each way and a stone pinnacle."""
        for sd in (side_b, side_a): buttress(b, a, sd, G, ((1.7, 13.4), (1.2, 21.4), (.7, 27.4)), .75)
        F.block(dress, (b - .75, b + .75, a - .75, a + .75), 26, top); pinnacle(b, a, top, cap, .6, dress)
    for sd, b in (('W', TRANS[0]), ('E', TRANS[1])):
        W = F.wall(b, (TRANS[2] + TRANS[3]) / 2, sd); h = (TRANS[3] - TRANS[2]) / 2; gable(W, h, 38.6); courses(W, -h, h, 11.6, 28.8); W.box(dress, -h, h, 17.4, 17.8, -.1, .3)
        opening(W, 0, 18.6, 30.4, 3.0, 3, f=.55, d=.02); [opening(W, u, 11.2, 15.8, .7, 1, d=.02) for u in (-3.6, -1.2, 1.2, 3.6)]
        for e, sa in ((TRANS[2] + .5, 'S'), (TRANS[3] - .5, 'N')): corner(b + (.5 if b < 0 else -.5), e, sd, sa)
        for sa, a in (('S', TRANS[2]), ('N', TRANS[3])): V = F.wall((b + (AW if b > 0 else -AW)) / 2, a, sa); opening(V, 0, 19.6, 26.4, .8, 2, d=.02)
    cone(stone, -12.2, XS - .4, 1.5, 1.5, G, 31.0); cone(dress, -12.2, XS - .4, 1.65, 1.65, 30.6, 31.2); cone(tile2, -12.2, XS - .4, 1.7, .05, 31.2, 36.4)     # the stair turret by the west transept
    W = F.wall(0, N1, 'N'); gable(W, HW, 39.0); courses(W, -HW, HW, 11.6, 28.8); W.box(dress, -HW, HW, 17.4, 17.8, -.1, .3); opening(W, 0, 18.8, 30.6, 1.5, 2, f=.4, d=.02); [opening(W, u, 18.8, 28.0, 1.1, 2, f=.35, d=.02) for u in (-3.6, 3.6)]
    for s in (-1, 1): corner(s * (HW - .5), N1 - .5, 'E' if s > 0 else 'W', 'N'); W = F.wall(s * HW, 0, 'E' if s > 0 else 'W'); [opening(W, s * 65.9 + e, 19.4, 28.0, .85, 2, d=.02) for e in (-1.4, 1.4)]
    # ---------------------------------------------------------------- the front to Flinders Street
    W = F.wall(0, S0, 'S'); H = 4.95; F.block(stone, (-H, H, S0 - .2, S0 + 2), EAVE - .5, 36.0); cells = lambda W, z0, z1, keep, k=.62: [W.box(dress if (i + j) % 2 else p('#5a4630'), i * k, (i + 1) * k, z0 + j * k, z0 + (j + 1) * k, -.1, .12) for i in range(-8, 8) for j in range(int((z1 - z0) / k + .5)) if not keep.intersects(rect(i * k, z0 + j * k, (i + 1) * k, z0 + (j + 1) * k))]
    big = pointed(0, 19, 31.2, 3.2).union(rect(-H, 19, H, 27.6)).union(pointed(-4.0, 19, 28.6, 1.0)).union(pointed(4.0, 19, 28.6, 1.0)); W = W.moved(d=.2); cells(W, 27.2, 32.3, big)
    opening(W, 0, 20.0, 30.9, 2.8, 4, f=.5, d=.05); [opening(W, u, 20.0, 28.2, .72, 1, f=.32, d=.05) for u in (-4.05, 4.05)]
    W.box(dress, -H, H, 32.3, 32.8, -.1, .45); W.box(p('#54422f'), -H, H, 32.8, 35.6, -.1, .1)                 # the arcade across the top, and the gable that breaks it
    for u in (-4.5, -3.6, -2.7, -1.8, 1.8, 2.7, 3.6, 4.5): W.box(dress, u - .13, u + .13, 32.8, 34.6, 0, .4); W.relief(dress, rect(u - .45, 34.4, u + .45, 35.5).difference(pointed(u - .45, 34, 35.2, .33)).difference(pointed(u + .45, 34, 35.2, .33)), .4, 0)
    [W.box(dress, min(e * 1.45, e * H), max(e * 1.45, e * H), 35.5, 36.4, -.6, .5) for e in (-1, 1)]; W.relief(dress, Polygon([(-2.9, 36.2), (-1.5, 36.2), (-1.5, 32.8), (1.5, 32.8), (1.5, 36.2), (2.9, 36.2), (0, 39.4)]).difference(pointed(0, 32.9, 36.6, 1.15)), .55, -.6); W.relief(gl, pointed(0, 32.9, 36.6, 1.15), .2, -.1); W.box(dress, -.12, .12, 32.9, 35.2, .1, .4)
    W.box(dress, -.17, .17, 39.0, 41.8, -.25, .1); W.box(dress, -.75, .75, 40.4, 40.75, -.25, .1)
    F.block(stone, (-H, H, S0 - 1.9, S0 + .5), G, 17.4); F.frustum(tile2, (-H, H, S0 - 2.0, S0), (-H, H, S0 - .35, S0 - .15), 17.3, 19.8); P = F.wall(0, S0 - 1.9, 'S'); cells(P, 13.4, 17.0, pointed(0, 9, 16.2, 2.6)); P.box(dress, -H, H, 13.0, 13.35, -.1, .3); P.box(dress, -H, H, 17.0, 17.4, -.1, .35)
    for r, d in ((2.55, .45), (2.1, .3)): P.relief(dress if r > 2.3 else band, pointed(0, TERR, 11.4 + r * 1.82, r).difference(pointed(0, TERR - 1, 11.4 + (r - .45) * 1.82, r - .45)), d, -.1)
    P.relief(p('#4a1714'), pointed(0, TERR, 14.4, 1.65), .12, -.1); P.box(p('#2b1412'), -.06, .06, TERR, 14.0, 0, .2); [(roundel(P, u, 12.0, .42), P.box(dress, u * .74 - .35, u * .74 + .35, G, 16.6, -.1, .6)) for u in (-3.9, 3.9)]
    # ---------------------------------------------------------------- its two towers
    for s in (-1, 1):
        b, a = s * 9.25, -7.35; h = 4.2; q = (b - h, b + h, a - h, a + h); F.block(stone, q, G, SPLIT); F.block(red, q, SPLIT, 37.6)
        for z in (14.1, 23.2): string(q, z)
        string(q, 28.2, band, .2, .3); string(q, SPLIT - .1, red2, .4, .5); string(q, 37.2, red2, .35, .5)
        for sd, X, _ in F.faces(q):
            courses(X, -h, h, 16.0, 22.8, 2.3); courses(X, -h, h, 24.6, 28.2, 1.75)
            if sd == 'W' and s < 0 or sd == 'E' and s > 0: X.relief(dress, pointed(0, G, 14.0, 2.0).difference(pointed(0, G - 1, 13.0, 1.35)), .5, -.1); X.relief(p('#1d1715', DARK), pointed(0, G, 13.0, 1.35), .12, -.1); X.relief(dress, Polygon([(-2.6, 13.4), (2.6, 13.4), (0, 16.2)]).difference(pointed(0, G, 14.0, 2.0)), .6, -.1); opening(X, 0, 17.4, 22.2, 1.0, 2, d=.02)
            else: opening(X, 0, 15.0, 21.5, 1.15, 2, f=.45, d=.02)
            for u in (-1.2, 1.2): opening(X, u, 24.7, 27.6, .5, 1, d=.02)
            roundel(X, 0, 30.4, .95)
            for u in (-2.6, 2.6): opening(X, u, 34.2, 36.8, .42, 1, red2, lou, .2, .02)
            for u in (-.8, .8): opening(X, u, 34.2, 37.0, .55, 2, red2, lou, .2, .02)
            X.box(red2, -h, h, 38.6, 38.9, -.35, .1); X.box(red, -h, h, 37.6, 37.9, -.35, .1)               # the pierced parapet
            for i in range(9): u = -2.9 + i * .725; X.relief(red, Polygon([(u - .36, 37.9), (u - .2, 37.9), (u + .36, 38.6), (u + .2, 38.6)]), .05, -.25)
            for u in (-1.5, 1.5): X.box(red, u - .22, u + .22, 37.6, 40.0, -.3, .2); X.relief(red2, Polygon([(u - .3, 40.0), (u + .3, 40.0), (u, 41.0)]), .2, -.3)
            L = F.wall(b, a, sd).moved(d=2.9); L.relief(red, Polygon([(-.95, 38.5), (.95, 38.5), (.95, 42.6), (0, 44.6), (-.95, 42.6)]), .2, -2.2); L.relief(lou, pointed(0, 39.9, 42.9, .5), .34, 0); L.box(red2, -.09, .09, 39.9, 42.3, .2, .42); L.box(red2, -.12, .12, 44.4, 45.3, -.2, .04)
        for x in (-1, 1):
            for y in (-1, 1):
                cx, cy = b + x * (h - .35), a + y * (h - .35)
                for z0, z1, r, m in ((G, 14.4, 1.35, dress), (14.4, 23.4, 1.1, dress), (23.4, SPLIT, .92, dress), (SPLIT, 37.4, .85, red), (37.4, 40.4, .72, red)): F.block(m, (cx - r, cx + r, cy - r, cy + r), z0, z1)
                for z, r in ((14.3, 1.45), (23.3, 1.2)): F.block(dress, (cx - r, cx + r, cy - r, cy + r), z, z + .3)
                F.block(red2, (cx - .72, cx + .72, cy - .72, cy + .72), 40.2, 40.6, .14); cone(red, cx, cy, .72, .08, 40.6, 44.8); F.block(red2, (cx - .2, cx + .2, cy - .2, cy + .2), 44.3, 45.2)
        spire(b, a, 3.25, 37.6, 61.7, 1.15)
    # ---------------------------------------------------------------- the crossing tower and the great spire
    ca = (XS + XN) / 2; h = 6.3; q = (-h, h, ca - h, ca + h); F.block(stone, (-h - .4, h + .4, ca - h - .4, ca + h + .4), 28, 39.0); string((-h - .4, h + .4, ca - h - .4, ca + h + .4), 38.6, dress, .3, .5); F.block(red, q, 38.9, 62.4)
    for z, m in ((40.4, red2), (51.2, red2), (53.0, red2), (61.8, red2)): string(q, z, m, .3, .4)
    for sd, X, _ in F.faces(q):
        X.moved(d=.4).box(band, -h, h, 33.6, 34.0, -.1, .12); [opening(X, u, 33.4, 37.2, .6, 1, d=.42) for u in (-4.2, 4.2)]
        opening(X, 0, 42.6, 49.4, 1.05, 2, red2, lou, .4, .02); [X.relief(red2, pointed(u, 42.6, 48.4, .8).difference(pointed(u, 42.9, 47.8, .55)), .16, -.1) for u in (-3.4, 3.4)]
        opening(X, 0, 54.0, 61.2, 1.05, 2, red2, lou, .3, .02); [opening(X, u, 54.0, 60.8, .72, 2, red2, lou, .28, .02) for u in (-3.0, 3.0)]
        for i in range(10): u = -4.3 + i * .956; X.box(red2, u - .14, u + .14, 62.4, 63.8, -.3, .1)
        X.box(red2, -h, h, 63.7, 64.1, -.4, .18); X.box(red, -h, h, 51.6, 53.0, -.1, .12); X.box(red, -h, h, 62.2, 62.7, -.4, .1)
        L = F.wall(0, ca, sd).moved(d=4.75); L.relief(red, Polygon([(-1.35, 62.5), (1.35, 62.5), (1.35, 70.0), (0, 73.4), (-1.35, 70.0)]), .25, -3.4); opening(L, 0, 64.8, 70.4, .72, 2, red2, lou, .25, .27); L.box(red2, -.14, .14, 73.1, 74.4, -.3, 0)
        for u in (-2.2, 2.2): cx = F.wall(0, ca, sd).moved(d=5.2).P(u, 0, 0) - F.O; pinnacle(float(cx @ F.B), float(cx @ F.A), 62.6, 6.4, .36)
        L = F.wall(0, ca, sd).moved(d=2.75); L.relief(red, Polygon([(-.4, 80.5), (.4, 80.5), (.4, 83.0), (0, 84.6), (-.4, 83.0)]), .3, -1.0); L.box(lou, -.16, .16, 81.2, 82.9, .2, .42)
    for x in (-1, 1):
        for y in (-1, 1):
            cx, cy = x * (h - .5), ca + y * (h - .5); F.block(stone, (cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2), 28, 38.9); F.block(red, (cx - .95, cx + .95, cy - .95, cy + .95), 38.9, 64.6); pinnacle(cx, cy, 64.6, 4.8, .62)
            F.block(red2, (min(cx, cx + x * 1.9), max(cx, cx + x * 1.9), cy - .2, cy + .2), 61.6, 62.1)
            ix, iy = x * 4.3, ca + y * 4.3; F.block(red, (ix - .7, ix + .7, iy - .7, iy + .7), 62.4, 71.0); F.block(red2, (ix - .7, ix + .7, iy - .7, iy + .7), 70.6, 71.1, .16); pinnacle(ix, iy, 71.0, 8.0, .5)
    spire(0, ca, 4.9, 62.4, 101.3, 1.3)
    # ---------------------------------------------------------------- the terrace to Flinders Street, its walls, beds and steps; Matthew Flinders on Swanston Street
    T0, T1 = -17.4, S0 - .9; F.block(step, (-16.2, 18.8, T0, T1), 7.5, TERR - .1)
    for b0, b1 in ((-16.2, -3.0), (3.0, 18.8)): F.block(p('#4d5052', DARK), (b0, b1, T0 - .3, T0 + .3), 7.5, TERR + .5); F.block(p('#46562f', DARK), (b0, b1, T0 - 2.4, T0 - .3), 7.5, 9.4); F.block(p('#4d5052', DARK), (b0, b1, T0 - 2.7, T0 - 2.4), 7.5, 9.15)
    F.steps(step, -2.9, 2.9, T0 - 3.4, T0 + .3, 8.6, TERR - .1, 8, 'S', 7.5)
    b, a = -22.3, 13.0; F.block(p('#77736c', DARK), (b - 1.7, b + 1.7, a - 2.2, a + 2.2), 7.8, 9.6); F.block(p('#77736c', DARK), (b - 1.0, b + 1.0, a - 1.0, a + 1.0), 9.5, 11.8); bronze = p('#343b35')
    for z0, z1, r0, r1 in ((11.8, 13.2, .42, .36), (13.2, 14.1, .42, .3), (14.15, 14.55, .18, .16)): F.plan(bronze, gon(b, a, r0, 8), z0, z1, taper=r1 / r0, about=(b, a))
    W = F.wall(b - 1.1, a, 'W'); W.relief(bronze, Polygon([(-2.1, 9.6), (1.4, 9.6), (2.4, 11.1), (1.9, 11.1), (1.1, 10.5), (-2.1, 10.4)]), .5, -.5); [F.plan(bronze, gon(b - 1.3, a + y, .28, 6), 9.6, 11.6, taper=.6, about=(b - 1.3, a + y)) for y in (-1.5, 1.6)]
    return p.models("St Paul's Cathedral")
