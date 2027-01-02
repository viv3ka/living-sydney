"""Mitchell House, 352 to 362 Lonsdale Street, on the corner of Elizabeth Street (Harry Norris, 1937): hand-built as painted pieces (cities/painted.py).

A streamlined office block in cream render: bands of steel windows run round a curved corner, between spandrels lined with three fine grooves, under a parapet in five rolls. Beside the corner on Elizabeth Street
a fluted tower breaks through them with the name in yellow letters, its stem starting over a bowed balcony; a second fluted slab closes the Lonsdale Street front.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): walls, parapet (37.4 m AHD), tower and slab (40.3), the awning, the low wing to the north.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 818107: the plan.
  Wikimedia Commons, for measurement only.
    "Mitchell House,Elizabeth Street, Melbourne Australia' (4565685840).jpg" (CC BY 2.0): Elizabeth Street; its camera was solved from the survey, and gives the floors, the tower and the lettering.
    "Mitchell House, Elizabeth and Lonsdale Streets, Melbourne.jpg" (CC BY-SA 2.0) and "Mitchell House 2022.jpg" (CC BY-SA 4.0): the corner and Lonsdale Street.

How sure. Measured to about 0.25 m: Elizabeth Street. Likely: the windows' divisions on Lonsdale Street. A guess: the older wing at the west, which no photograph here shows, drawn plain; the shopfronts. The badge on the balcony is
drawn as a plain shield with a green wreath: its words ("The Victor", an advertisement) are left out, as are shop signs.
"""
import math
from shapely.geometry import LineString, Polygon
from cities.corner_parts import LETTERS, Kit, words
from cities.painted import Paint, DARK, GLASS, LIT
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft

AT = (144.961857, -37.812114); AXIS = 339.94                          # +a up Elizabeth Street, whose front faces +b; Lonsdale Street's faces -a
E, S, N, W = 11.65, -14.65, 5.0, -11.6
T0, T1, SLAB, R = -11.2, -4.2, -6.0, 2.6                               # the tower along Elizabeth Street; where the slab on Lonsdale Street ends; the corner's radius
FLOORS = ((17.6, 19.75), (21.6, 23.45), (25.2, 27.2), (29.1, 31.15), (33.25, 35.25))


def mitchell_house():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F); at = K.at
    st, groove, glass, steel, roof, yellow, black, green, awn, shop, old = p('#cdc8bb', DARK), p('#8b8779', DARK), p('#4b5860', GLASS), p('#3a4247', DARK), p('#8f8d88', DARK), p('#e0c84e', LIT), p('#2c2d2f', DARK), p('#3e7a5c', DARK), p('#3a3a3c', DARK), p('#2e363b', GLASS), p('#bdb6a8', DARK)

    def path(o):
        """The front's line from the slab on Lonsdale Street round the corner to the tower, o out from the wall."""
        c = (E - R, S + R); return [(SLAB, S - o)] + [(c[0] + (R + o) * math.sin(t), c[1] - (R + o) * math.cos(t)) for t in (i * math.pi / 16 for i in range(9))] + [(E + o, T0 + .1)]
    def sweep(m, o0, o1, z0, z1, pts=None):
        """A band along that line, in one piece to each stretch, from o0 to o1 out and from z0 to z1."""
        A, B = path(o0), path(o1)
        for (a, b), (c, d) in zip(zip(A, B), zip(A[1:], B[1:])): loft(m, [[at(*q, z) for q in (a, b, d, c)] for z in (z0, z1)])
    X, L = F.wall(E, 0, 'E'), F.wall(0, S, 'S')
    sides = ((X, T1, N), (X, N, 12.7))                                                                                                 # north of the tower, and the low wing
    def every(m, o0, o1, z0, z1, low=False, high=True):
        if high or low: sweep(m, o0, o1, z0, z1); X.box(m, T1 - .1, N, z0, z1, o0, o1)
        if low: X.box(m, N, 12.7, z0, z1, o0, o1)
    # ---- the plain body: floors, windows and spandrels by turns
    F.block(st, (W + .5, 9.0, -11.6, N - .1), 9.8, 36.9); F.block(st, (8.9, E - .6, T0, N - .1), 9.8, 36.9); F.block(st, (-1.2, E - .6, N - .2, 12.6), 9.8, 20.4)
    for i, (a, b) in enumerate(FLOORS):
        top = FLOORS[i + 1][0] if i < 4 else 35.25; low = i == 0
        every(glass, -.65, -.22, a, b, low); lo = 15.7 if low else None
        if low: every(st, -.6, 0, 15.6, a, True)
        if i < 4:
            every(st, -.6, 0, b, top, low) if not low else (every(st, -.6, 0, b, top), X.box(st, N, 12.7, b, 21.0, -.6, 0)); m = (b + top) / 2 + .1                      # the spandrel, with a lip over the windows and three grooves
            every(st, 0, .1, b, b + .16, low); every(st, 0, .05, b + .16, b + .34, low); every(st, 0, .06, top - .12, top, False)
            for k in range(3): every(groove, 0, .035, m + .13 * k - .1, m + .13 * k - .05, low)
        every(steel, -.24, -.1, a, a + .07, low); every(steel, -.24, -.1, b - .07, b, low); h = (b - a) / 3; [every(steel, -.24, -.14, a + h * k - .02, a + h * k + .02, low) for k in (1, 2)]
        def post(G, u, w=.05): G.box(steel, u - w, u + w, a, b, -.3, -.08)
        n = 11
        for k in range(n + 1): post(L, SLAB + (E - R - SLAB) * k / n, .07 if k % 2 == 0 else .035)
        for k in (2, 4, 6): t = k * math.pi / 16; Y = F.wall(E - R + R * math.sin(t), S + R - R * math.cos(t), 180 - math.degrees(t)); post(Y, 0, .05)
        for k in range(10): post(X, T1 + (N - T1) * k / 9, .07 if k % 3 == 0 else .035)
        if low: [post(X, N + 7.6 * k / 7, .05) for k in range(8)]
    for k in range(3): every(groove, 0, .035, 16.35 + .13 * k, 16.4 + .13 * k, True)
    for k in range(5): z = 35.25 + .42 * k; every(st, -.6, .06 + .05 * (k == 0), z, z + .36); every(st, -.6, -.02, z + .34, z + .44)                                 # the parapet's five rolls
    every(st, -.6, .0, 37.3, 37.45); X.box(st, N, 12.7, 20.95, 21.15, -.6, .05); F.block(roof, (W + .4, 9.2, -12.0, N - .3), 36.8, 36.95); F.block(roof, (-1.0, E - .5, N, 12.5), 20.4, 20.55)
    Y = F.wall(0, N, 'N'); Y.box(st, -E + .05, -4.0, 20.5, 37.4, -.4, 0); Y.box(st, -4.0, -W, 15.0, 37.4, -.4, 0); F.wall(W, 0, 'W').box(st, -N, 3.7, 15.0, 37.4, -.5, 0)

    # ---- the tower on Elizabeth Street
    V = X.moved(d=.42); F.block(st, (4.4, E + .1, T0, T1), 36.5, 40.3)
    for a, b in ((T0, -9.55), (-5.85, T1)):                                                                                             # its fluted sides, unbroken from the balcony to the top
        V.box(st, a, b, 21.4, 40.05, -1.0, -.1); n = 5; w = (b - a) / n
        for i in range(n): u = a + (i + .5) * w; loft(st, [[V.P(u + x, z, y) for x, y in ((-w * .44, -.2), (w * .44, -.2), (w * .3, 0), (-w * .3, 0))] for z in (21.5, 39.9 + .28 * math.sin(math.pi * (.5 if a < -9 and i > 1 or a > -9 and i < 3 else .2 + .15 * (i if a < -9 else 4 - i))))])
    V.box(st, -9.6, -5.8, 35.7, 40.3, -1.0, -.06); V.box(st, -10.6, -4.8, 39.9, 40.32, -1.0, -.1); V.box(st, -8.1, -7.6, 21.4, 35.75, -1.2, -.12); V.box(st, -9.6, -5.8, 21.4, 35.8, -1.5, -.85)
    for k in range(4): V.box(groove, -10.0 + .14 * k, -5.4 - .14 * k, 36.25 + .36 * k, 36.37 + .36 * k, -.3, .03); V.box(st, -10.0 + .14 * k, -5.4 - .14 * k, 36.37 + .36 * k, 36.45 + .36 * k, -.3, .1)
    for a, b in FLOORS[1:]:
        for u in (-8.85, -6.72): hw = .7; V.box(glass, u - hw, u + hw, a, b, -1.3, -.83); [V.box(steel, *s, -1.0, -.78) for s in ((u - hw, u - hw + .06, a, b), (u + hw - .06, u + hw, a, b), (u - .03, u + .03, a, b), (u - hw, u + hw, a, a + .06), (u - hw, u + hw, b - .06, b), (u - hw, u + hw, b - .65, b - .59))]; [V.box(groove, u - .72, u + .72, b + .75 + .13 * k, b + .8 + .13 * k, -.9, -.82) for k in range(3)] if b < 33 else None
    arc = lambda o, k=9: [(-7.7 + 3.6 * math.sin(t), -.42 + (1.45 + o) * math.cos(t)) for t in (math.pi / 2 - i * math.pi / (k - 1) for i in range(k))]                          # the bowed balcony it grows from
    ring = lambda m, z0, z1, o=0: loft(m, [[V.P(x, z, y) for x, y in arc(o)] for z in (z0, z1)])
    ring(st, 20.0, 21.7); ring(st, 19.8, 20.1, .1); [ring(groove, 20.65 + .13 * k, 20.7 + .13 * k, .035) for k in range(3)]; ring(st, 15.6, 17.5, -.1)
    for a, b in ((T0, -9.5), (-5.9, T1)):
        V.box(st, a, b, 15.6, 19.9, -.9, .1); w = (b - a) / 6; [loft(st, [[V.P(a + (i + .5) * w + x, z, y) for x, y in ((-w * .4, 0), (w * .4, 0), (w * .22, .2), (-w * .22, .2))] for z in (17.5, 19.85)]) for i in range(6)]
    V.box(glass, -9.5, -5.9, 17.5, 19.8, -.9, -.4); [V.box(steel, u - .05, u + .05, 17.5, 19.8, -.5, -.3) for u in (-9.45, -8.6, -6.8, -5.95)]; [V.box(steel, -9.5, -5.9, z - .03, z + .03, -.5, -.32) for z in (17.55, 18.6, 19.2)]
    B = V.moved(u=-6.55, d=.0); B.relief(st, Polygon([(-.55, 21.6), (.55, 21.6), (.55, 20.35), (.3, 20.1), (-.3, 20.1), (-.55, 20.35)]), 1.3, .5); B.relief(green, Polygon(gon(0, 20.95, .38, 12)).difference(Polygon(gon(0, 20.95, .25, 12))), 1.36, 1.2)
    words(V, yellow, 'MITCHELL', -7.75, 38.95, 1.66, -.02, .1, .055, 5.6, .16); words(V, yellow, 'HOUSE', -7.75, 37.93, .68, -.02, .09, .042, 3.3, .2)
    words(X, black, 'MITCHELL', 1.5, 20.25, .74, 0, .16, .045, 4.9, .3); words(X, black, 'HOUSE', 9.2, 20.25, .74, 0, .16, .045, 3.3, .3); words(L, black, 'MITCHELL', -2.9, 20.25, .74, 0, .16, .045, 4.4, .3); words(L, black, 'HOUSE', 3.2, 20.25, .74, 0, .16, .045, 3.2, .3)

    # ---- the slab on Lonsdale Street, fluted from top to foot, with one column of windows
    F.block(st, (W, SLAB - .1, S - .1, -3.7), 36.5, 40.1); Z = L.moved(d=.45); Z.box(st, W, SLAB, 9.8, 16.0, -1.0, -.1)
    for a, b in ((W, -9.6), (-7.9, SLAB)):
        Z.box(st, a, b, 15.9, 40.0, -1.0, -.1); n = max(4, round((b - a) / .36)); w = (b - a) / n; [loft(st, [[Z.P(a + (i + .5) * w + x, z, y) for x, y in ((-w * .44, -.2), (w * .44, -.2), (w * .3, 0), (-w * .3, 0))] for z in (10.0, 39.85)]) for i in range(n)]
    Z.box(st, -9.6, -7.9, 35.5, 40.0, -1.0, -.1); [loft(st, [[Z.P(-9.6 + (i + .5) * .34 + x, z, y) for x, y in ((-.15, -.2), (.15, -.2), (.1, 0), (-.1, 0))] for z in (35.6, 39.85)]) for i in range(5)]; Z.box(st, -9.6, -7.9, 15.9, 35.6, -1.4, -.75)
    for a, b in FLOORS: Z.box(glass, -9.5, -8.0, a, b, -1.3, -.72); [Z.box(steel, *s, a, b, -.9, -.66) for s in ((-9.5, -9.42), (-8.79, -8.71), (-8.08, -8.0))]; Z.box(steel, -9.5, -8.0, b - .65, b - .59, -.9, -.67)
    loft(st, [[Z.P(x, z, y) for x, y in ((W, -4.0), (SLAB, -4.0), (SLAB, -.15), (W, -.15))] for z in (39.9, 40.3)]); F.block(st, (W + .1, -7.7, -2.2, N - .2), 36.8, 39.0)

    # ---- the older wing to the west, the awning and the shops
    for q, z in (((-25.0, -15.6, S, 13.7), 29.3), ((-28.8, -13.1, 13.6, 21.0), 29.3), ((-15.7, W, -7.4, 1.2), 28.8), ((-15.7, W, S, -7.3), 16.5), ((W, -1.2, N, 12.7), 16.5)): F.block(old, q, 9.8, z); F.block(roof, (q[0] + .3, q[1] - .3, q[2] + .3, q[3] - .3), z, z + .08)
    F.frustum(roof, (-24.6, -16.0, S + .4, 13.5), (-20.4, -20.2, S + 4, 9.5), 29.3, 31.5)
    F.block(black, (W, 10.8, S + 1.0, 12.6), 9.8, 15.7); L.box(black, SLAB, 9.0, 9.8, 15.75, -1.3, -.3); X.box(black, S + 2.6, 12.7, 9.8, 15.75, -1.1, -.3); round_ = [F.wall(E - R + (R - .35) * math.sin(t), S + R - (R - .35) * math.cos(t), 180 - math.degrees(t)).box(black, -.55, .55, 9.8, 15.75, -.6, 0) for t in (math.pi / 8 * k for k in (.5, 1.5, 2.5, 3.5))]; [X.box(shop, a + .2, b - .2, 9.8, 14.2, -1.0, -.2) for a, b in ((T0, -7.7), (-7.7, T1), (T1, .4), (.4, N), (N, 8.9), (8.9, 12.7))]; [L.box(shop, a + .2, b - .2, 9.8, 14.2, -1.2, -.2) for a, b in ((-5.8, -2), (-2, 1.8), (1.8, 5.5), (5.5, 9.0))]
    X.box(awn, T0 - 1.0, 12.7, 14.7, 15.65, -.3, 5.3); X.box(st, T0 - 1.1, 12.8, 15.58, 15.72, -.3, 5.4); X.box(st, T0 - 1.1, 12.8, 14.6, 14.74, -.3, 5.4)
    K.ring(7.0, -5.0, [(.07, 40.2), (.04, 45.5)], st, 6); K.ring(-3.0, -9.0, [(.45, 36.9), (.45, 41.2)], st, 10); K.ring(-.8, -6.0, [(.45, 36.9), (.45, 40.6)], st, 10)
    return p.models('Mitchell House')
