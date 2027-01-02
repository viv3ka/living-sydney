"""The T&G Building, 161 Collins Street, on the corner of Russell Street (A. & K. Henderson, 1928, carried on in the same manner down Russell Street by 1939 and later): hand-built as
painted pieces (cities/painted.py).

The Melbourne house of the Australasian Temperance and General Mutual Life Assurance Society. Three storeys of channelled granite, with arched windows and one great arched door, carry
eight floors of rendered piers, broad and single-windowed by turns with narrow slots of ochre between them. Under deep bracketed eaves the top floor has round-headed windows on
balconies with scrolled brackets. Over the door on Collins Street a tower rises in three steps to a stepped pyramid, with the letters T & G down its middle windows.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): every wall, the slots between the piers on both streets, the eaves, the tower's stages (apex 93.0 m AHD), the roof and its plant, the awnings.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 810258: the plan.
  Wikimedia Commons, for measurement only, each through a camera solved with the survey's points (rms 8 and 10 pixels in 3,900).
    "AUS Melbourne, Central Business District, Collins Street 035.jpg" (CC BY-SA 4.0): Collins Street and the tower, square on: every level.
    "T&G Building, Collins Street, Melbourne.jpg" (CC BY-SA 4.0): the corner, Russell Street, the balconies and eaves.

How sure. Measured to about 0.2 m: Collins Street, the tower, and the spacing on Russell Street. The photograph put the two cornices 1 m too high, and the levels are set to the survey (`levelled`). Likely: windows in pairs in the two broadest bays of Russell Street, which the photograph shows only aslant;
the first half of the name under the eaves, which a tree hides and which is taken from the Society's own name. A guess: Flinders Lane, drawn as Collins Street without its door and tower; the glass block to the
west (1990s), drawn plain. Left out: shop signs, blinds, lights.
"""
import math
from shapely.geometry import Polygon, box as rect
from cities.corner_parts import SQ, Kit, balusters, band, frame, levelled, run, tier, wall, words
from cities.painted import Paint, CHANNELLED, FLUTED, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_gpo import arch, rim
from cities.melbourne_manchester_unity import loft

AT = (144.968779, -37.815407); AXIS = 339.84                          # +a toward Collins Street, whose front faces +a; Russell Street's faces +b
E, N, S, W = 28.05, 44.35, -50.5, -10.7                                # the faces of the piers, and the west end
TB, TA = 10.15, 39.15                                                  # the tower's middle
SLOTS_E = (-44.0, -35.7, -24.1, -12.1, -3.6, 6.1, 13.6, 21.8, 29.6, 37.2)    # the narrow slots between the broad piers
SLOTS_N = (-7.8, -2.2, 4.2, 16.1, 22.5)
HEADS = [37.2 + 3.54 * i for i in range(7)]                            # the windows' heads, floor by floor; each is 2.05 m high


def tandg_building():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F); at = K.at
    st, flute, ochre, gran, plain, cap = p('#bcbba8', DARK), p('#b6b5a2', FLUTED), p('#b39f7c', DARK), p('#b5b1a9', CHANNELLED), p('#b9b5ae', DARK), p('#a9a897', DARK)
    glass, steel, black, awn, lead, roof, white, teal, shop, gold = p('#4b5a66', GLASS), p('#6d706c', DARK), p('#303436', DARK), p('#b5ab87', DARK), p('#6e7672', DARK), p('#8d8b85', DARK), p('#dfe2e0', DARK), p('#3c6a66', GLASS), p('#2f383d', GLASS), p('#8a6f3c', DARK)

    high = p('#495864', GLASS)                                         # the tower's, which is lit whole

    def pane(X, u, hw, z0, z1, d=-.3, lights=3):
        X.box(glass, u - hw, u + hw, z0, z1, d - .4, d); frame(X, steel, u - hw, u + hw, z0, z1, d, lights, z1 - .62, .05)
    def arched(X, u, hw, z0, spring, d=0.0, m=None, back=-.3, trim=True, g=None):
        """A round-headed window, its head cut from the wall above."""
        X.relief(m or st, rect(u - hw - .02, spring - .02, u + hw + .02, spring + hw + .12).difference(arch(u, z0, spring, hw, 11)), d, d - .5); X.box(g or glass, u - hw, u + hw, z0, spring + hw, d + back - .4, d + back)
        for i in (-1, 0, 1): X.box(steel, u + i * hw * .5 - .025, u + i * hw * .5 + .025, z0, spring + hw * (.98 if i == 0 else .84), d + back - .1, d + back + .05)
        X.box(steel, u - hw, u + hw, spring - .03, spring + .03, d + back - .1, d + back + .05)
        if trim: X.relief(m or st, rim(u, spring, hw, hw + .22, 11), d + .07, d - .1)
    def broad(X, u0, u1, us, corner=0):
        """A broad pier from u0 to u1 with its windows, steps down its edges, the arched window on its balcony above and below."""
        rows = [(us, h - 2.05, h, .64) for h in HEADS]; wall(X, st, u0 + .42, u1 - .42, 34.6, 58.9, rows)
        for e, x in ((1, u0), (-1, u1)):
            for o, d in ((0, -.24), (.21, -.12)): X.box(st, *sorted((x + e * o, x + e * (o + .21))), 34.6, 58.9, -.6, d)
        for u in us:
            for i, h in enumerate(HEADS):
                pane(X, u, .64, h - 2.05, h)
                if i < 6: X.box(flute, u - .5, u + .5, h + .12, h + 1.4, -.1, .04)
        # the top floor: channelled piers, and round-headed windows behind balconies
        wall(X, gran, u0, u1, 58.9, 63.1, [(us, 59.3, 62.05, .74)], -.55); X.box(st, u0 - .05, u1 + .05, 58.75, 58.98, -1.0, .06)
        for u in us:
            arched(X, u, .74, 59.3, 61.25, -.55, plain, trim=False); l, r = max(u0 + .1, u - 1.5), min(u1 - .1, u + 1.5)
            X.box(st, l, r, 58.55, 58.95, -.4, 1.0); X.box(st, l + .08, r - .08, 58.4, 58.56, -.3, .9); X.box(st, l, r, 59.72, 59.9, .74, 1.02); X.box(st, l, l + .2, 58.95, 59.72, -.5, .98); X.box(st, r - .2, r, 58.95, 59.72, -.5, .98); balusters(X, st, l + .3, r - .3, 58.95, 59.72, .88, .3)
            for e in (-1, 1): X.moved(u=u + e * 1.0, turn=90).relief(cap, Polygon([(-.05, 56.75), (.18, 56.7), (.3, 56.85), (.28, 57.1), (.2, 57.4), (.42, 57.7), (.78, 57.9), (.86, 58.15), (.78, 58.42), (-.05, 58.42)]), .17, -.17)
    def slot(X, u):
        """A narrow slot: windows with ochre panels between, and over them a window with a balustrade."""
        X.box(ochre, u - .85, u + .85, 34.6, 58.9, -1.1, -.95)
        for h in HEADS: pane(X, u, .54, h - 2.05, h, -.85, 2); X.box(cap, u - .8, u + .8, h - 2.2, h - 2.05, -1.0, -.72)
        wall(X, plain, u - .9, u + .9, 58.9, 63.1, [([u], 59.5, 62.2, .56)], -.95, .3); pane(X, u, .56, 59.5, 62.2, -1.1, 2); X.box(st, u - .8, u + .8, 58.75, 59.0, -1.0, -.3); X.box(st, u - .8, u + .8, 59.55, 59.7, -.62, -.38); balusters(X, st, u - .7, u + .7, 59.0, 59.55, -.5, .3)
    def base(X, u0, u1, us, slots, foot, skip=None):
        """The granite storeys: shops and a mezzanine, a string, and arched windows over it."""
        cut = [u0] + sorted(slots) + [u1]; pier = -.95
        g = lambda u: foot(u)
        for a, b in zip(cut, cut[1:]):
            a_, b_ = a + (.85 if a != u0 else 0), b - (.85 if b != u1 else 0); ws = [u for u in us if a_ < u < b_]
            if skip and a_ < skip < b_: continue
            wall(X, gran, a_, b_, 29.2, 34.2, [(ws, 30.5, 32.5, .84)] if ws else [], .12, .6); [arched(X, u, .84, 30.5, 31.6, .12, gran, -.35) for u in ws]; [X.box(plain, u - 1.0, u + 1.0, 30.3, 30.5, -.2, .24) for u in ws]
            X.box(gran, a_, a_ + .9, 18.6, 29.2, -.6, .14); X.box(gran, b_ - .9, b_, 18.6, 29.2, -.6, .14); w = b_ - a_ - 1.8
            X.box(shop, a_ + .9, b_ - .9, g((a + b) / 2) - .5, 28.75, -.6, -.25); n = max(1, round(w / 1.6)); [X.box(black, a_ + .9 + w * i / n - .05, a_ + .9 + w * i / n + .05, 18.6, 28.8, -.3, -.15) for i in range(n + 1)]; X.box(plain, a_, b_, 28.7, 29.22, -.6, .1); X.box(awn, a_ + .9, b_ - .9, 27.0, 27.6, -.4, -.12)
            l, r = (max(a_ + .05, (ws[0] if ws else 0) - 2.1), min(b_ - .05, (ws[-1] if ws else 0) + 2.1)) if ws else (a_, b_)
            X.box(plain, a_, b_, 34.15, 34.4, -.5, .3)
            if ws: X.box(plain, l, r, 34.1, 34.42, -.3, 1.0); X.box(plain, l, r, 34.95, 35.12, .72, 1.02); [X.box(plain, *q, 34.4, 35.0, -.3, .99) for q in ((l, l + .35), (r - .35, r))]; balusters(X, plain, l + .45, r - .45, 34.42, 34.96, .87, .3); [X.moved(u=q, turn=90).relief(plain, Polygon([(0, 33.3), (.25, 33.35), (.35, 33.7), (.85, 33.9), (.85, 34.12), (0, 34.12)]), .17, -.17) for q in (l + .3, r - .3)]
        for u in slots:
            wall(X, gran, u - .86, u + .86, 29.2, 34.2, [([u], 30.5, 32.4, .6)], -.25); pane(X, u, .6, 30.5, 32.4, -.6); X.box(plain, u - .75, u + .75, 30.35, 30.5, -.4, -.1)
            wall(X, gran, u - .86, u + .86, 18.6, 29.2, [([u], g(u) - .4, 26.6, .6), ([u], 27.7, 28.75, .6)], -.25); X.box(shop, u - .6, u + .6, g(u) - .5, 28.75, -.9, -.6); X.box(plain, u - .9, u + .9, 34.15, 34.4, -.6, .05); X.box(plain, u - .86, u + .86, 34.95, 35.1, -.4, -.05); balusters(X, plain, u - .75, u + .75, 34.4, 34.95, -.2, .3)
        for lo, hi in ((u0, (skip or 1e3) - 5.1), ((skip or 1e3) + 5.1, u1)):
            if hi > u1: hi = u1
            if lo < hi: run(X, plain, lo, hi, band(29.15, 29.35, .2, .3), 1 if lo == u0 else 0, 1 if hi == u1 else 0)

    # ---- the body, the roof and its plant
    for q in ((W, 26.9, S + 1.2, 43.1), (-32.7, -10.6, -33.0, 42.6)): F.block(st, q, 18.5, 63.0)
    F.block(roof, (-32.6, 26.8, -33.0, 42.4), 62.9, 63.35); F.block(roof, (W, 26.8, S + .6, -32.0), 62.9, 63.35)
    for q, z in (((-29.2, 24.4, -29.6, 29.6), 68.9), ((-10.8, 6.8, -33.6, 24.4), 71.1), ((-12.7, 8.5, -17.3, 8.1), 77.4), ((8.0, 24.0, -46.5, -33.5), 67.4)): F.block(lead, q, 63.2, z); F.block(roof, (q[0] + .3, q[1] - .3, q[2] + .3, q[3] - .3), z, z + .05)
    F.block(roof, (-32.8, -14.9, -52.4, -34.0), 18.5, 47.4); X = F.wall(0, 43.1, 'N')                                                   # the glass block to the west
    for i in range(10): z = 27.0 + 3.6 * i; X.box(teal, 10.9, 32.6, z + .7, min(z + 3.3, 62.9), -.5, .05); X.box(black, 10.8, 32.7, z, z + .7, -.5, .2)
    for i in range(8): X.box(black, 10.8 + i * 3.1, 11.05 + i * 3.1, 22.0, 63.3, -.5, .3)
    X.box(shop, 10.9, 32.6, 21.5, 26.8, -.5, .05)

    # ---- the three fronts
    RE, CN, FL = F.wall(E, 0, 'E'), F.wall(0, N, 'N'), F.wall(0, S, 'S'); groundE = lambda u: 21.9 + u * .047
    cuts = [S] + list(SLOTS_E) + [N]; usE = []
    for a, b in zip(cuts, cuts[1:]):
        a_, b_ = a + (.85 if a != S else 0), b - (.85 if b != N else 0); m = (a_ + b_) / 2 + (-.5 if b == N else .5 if a == S else 0); us = [m - 2.6, m + 2.6] if b_ - a_ > 9 else [m]; usE += us; broad(RE, a_, b_, us)
    for u in SLOTS_E: slot(RE, u)
    base(RE, S, N, usE, SLOTS_E, groundE)
    for X, e, door in ((CN, -1, True), (FL, 1, False)):
        xs = sorted(e * v for v in SLOTS_N); ends = sorted((e * W, e * E)); cuts = [ends[0]] + xs + [ends[1]]; us = []
        for a, b in zip(cuts, cuts[1:]):
            a_, b_ = a + (.85 if a != ends[0] else 0), b - (.85 if b != ends[1] else 0); m = (a_ + b_) / 2
            if door and a_ < e * TB < b_: continue
            if b_ - a_ < 2.4: X.box(st, a_, b_, 34.6, 63.1, -.9, 0); continue
            if b_ - a_ > 9: u = [m - 3.0, m, m + 3.0]
            else: u = [m + (.35 if abs(a) > 27 else -.35 if abs(b) > 27 else 0)]
            us += u; broad(X, a_, b_, u)
        for u in xs: slot(X, u)
        base(X, ends[0], ends[1], us, xs, (lambda u: 23.0) if door else (lambda u: 19.3), e * TB if door else None)
    # the name under the eaves, on the side the photograph shows whole and on the other from the Society's own name
    words(CN, cap, 'MUTUAL LIFE ASSURANCE SOCIETY', 2.9, 62.5, .42, -.56, -.46, .03, 11.6); words(CN, cap, 'AUSTRALASIAN TEMPERANCE & GENERAL', -21.6, 62.5, .42, -.56, -.46, .03, 10.6)

    # ---- the eaves, broken by the tower
    Q = [(W, S), (E, S), (E, N), (W, N)]
    for m, pr in ((plain, band(62.95, 63.15, -.35, -.2, -1.2)), (st, band(63.1, 63.4, -.3, -.1, -1.2)), (cap, band(63.4, 63.62, 1.5, 1.55, -1.2)), (st, band(63.62, 63.95, 1.62, None, -1.2)), (cap, band(63.95, 64.15, 1.66, 1.75, -1.2))): K.belt(m, Q, pr, (2, 3)); run(CN, m, -E, -TB - 5.25, pr, 1); run(CN, m, -TB + 5.25, -W, pr, 0, 1)
    for q in (Q[:3], [Q[2], (TB + 5.25, N)], [(TB - 5.25, N), Q[3]]): K.brackets(st, q, 1.55, .3, ((.2, 62.95), (1.05, 63.2), (1.2, 63.42)), (len(q) - 1,), -.5)

    # ---- the tower: its shaft over the door, then three stages and a stepped pyramid
    sq = lambda m, h, z0, z1: F.block(m, (TB - h, TB + h, TA - h, TA + h), z0, z1); u = -TB
    sq(st, 4.55, 62.5, 71.0); wall(CN, st, u - 5.1, u + 5.1, 34.6, 66.9, [([u - 2.72, u, u + 2.72], h - 2.05, h, .68) for h in HEADS + [62.0, 66.2 - .55]], .0, .7)
    for h in HEADS + [62.0, 65.65]:
        for x in (-2.72, 0, 2.72):
            pane(CN, u + x, .68, h - 2.05, h, -.32, 4)
            if h < 62: CN.box(flute, u + x - .62, u + x + .62, h + .12, h + 1.4, -.1, .05)
    for x in (-1.36, 1.36): CN.box(st, u + x - .36, u + x + .36, 35.0, 66.8, -.1, .07)
    for e in (-1, 1): [CN.box(st, *sorted((u + e * (5.1 + o), u + e * (5.25 + o))), 34.6, 63.0, -.7, -.1 - o) for o in (0, .15)]
    for s in 'SWNE':
        X = F.wall(TB, TA, s); Y = X.moved(d=5.2); wall(Y, gran, -5.2, 5.2, 66.6, 70.3, [([-2.72, 0, 2.72], 67.0, 69.75, .72)], 0, .7); [arched(Y, x, .72, 67.0, 69.0, 0, st, -.35, g=high) for x in (-2.72, 0, 2.72)]; Y.box(st, -5.2, 5.2, 62.9, 66.7, -.7, 0) if s != 'N' else None
        Y.box(st, -5.25, 5.25, 66.62, 66.8, -.5, .1); [balusters(Y, st, x - .65, x + .65, 66.2, 66.62, .02, .22, .06) for x in (-2.72, 0, 2.72)]; [Y.relief(cap, Polygon(gon(x, 70.0, .2, 10)), .08, -.05) for x in (-3.9, -1.36, 1.36, 3.9)]
        Z = X.moved(d=3.85)                                                        # the second stage, with its slits and lettered window
        for a, b in ((-3.85, -2.25), (2.25, 3.85)): Z.box(gran, a, b, 71.9, 79.3, -.8, 0)
        for a, b in ((-1.65, -.72), (.72, 1.65)): Z.box(st, a, b, 71.9, 79.3, -.8, -.05)
        Z.box(st, -2.3, 2.3, 71.9, 73.3, -.8, -.08); Z.box(st, -2.3, 2.3, 78.6, 79.3, -.8, -.06); Z.box(high, -2.3, 2.3, 73.3, 78.6, -1.2, -.55)
        for i in range(5): Z.box(steel, -.72, .72, 73.3 + i * 1.06, 73.36 + i * 1.06, -.6, -.45)
        if s in 'NE': [words(Z, white, c, 0, z, 1.0, -.45, -.3, .09) for c, z in (('T', 77.2), ('&', 75.6), ('G', 74.0))]
        V = X.moved(d=2.65); wall(V, gran, -2.65, 2.65, 80.6, 86.0, [([0], 81.4, 85.2, .74)], 0, .6); V.relief(st, rect(-.76, 84.3, .76, 85.22).difference(arch(0, 81, 84.4, .74, 13)), 0, -.6); V.relief(st, rim(0, 84.4, .74, .98, 13), .09, -.05); V.box(black, -.74, .74, 81.4, 85.2, -1.3, -1.2); V.box(st, -1.0, 1.0, 81.2, 81.4, -.3, .12)
        for x in (-1.75, 1.75): V.relief(cap, Polygon(gon(x, 85.2, .22, 10)), .08, -.05)
    sq(black, 1.35, 80.5, 86.2); sq(st, 3.1, 71.0, 72.4); sq(st, 2.65, 79.0, 81.0); sq(st, 2.2, 85.4, 87.0)
    for h, z, t in ((5.2, 70.25, .0), (3.85, 79.1, .0), (2.65, 85.95, .0)):
        k = h / 5.2 * .55 + .1; sq(st, h + .1, z, z + .25); sq(cap, h + k * .55, z + .22, z + .5); sq(st, h + k, z + .48, z + .95); sq(cap, h + k * .6, z + .93, z + 1.2); sq(st, h - .1, z + 1.15, z + 1.5)
    for s in 'SWNE': F.wall(TB, TA, s).moved(d=2.45).box(flute, -1.0, 1.0, 87.5, 87.95, -.3, .12)
    for i, (h, z) in enumerate(((2.45, 87.2), (2.3, 88.0), (2.0, 88.7), (1.7, 89.4), (1.4, 90.1), (1.1, 90.8), (.8, 91.5), (.5, 92.2))): sq(st, h, z, z + .74); sq(cap, h + .06, z + .6, z + .72)
    K.ring(TB, TA, [(.16, 92.9), (.12, 93.3), (.05, 99.5)], white, 6)

    # ---- the great arched door on Collins Street, its oculi, its pediment on iron, and the awnings
    R = CN.moved(d=.12); R.relief(gran, rect(u - 5.1, 29.0, u + 5.1, 34.2).difference(arch(u, 20, 29.55, 2.5, 21)).difference(Polygon(gon(u - 3.7, 31.85, .38, 12))).difference(Polygon(gon(u + 3.7, 31.85, .38, 12))), 0, -.9)
    for e in (-1, 1): R.box(gran, *sorted((u + e * 2.5, u + e * 5.1)), 20.5, 29.05, -.9, 0); R.box(glass, u + e * 3.7 - .41, u + e * 3.7 + .41, 31.4, 32.3, -1.2, -.4); R.relief(plain, Polygon(gon(u + e * 3.7, 31.85, .5, 14)).difference(Polygon(gon(u + e * 3.7, 31.85, .38, 14))), .08, -.05)
    R.box(glass, u - 2.5, u + 2.5, 27.5, 32.06, -1.3, -.85); R.box(shop, u - 2.5, u + 2.5, 22.5, 27.5, -1.3, -.85); R.relief(plain, Polygon([(u - .28, 31.95), (u + .28, 31.95), (u + .42, 33.6), (u - .42, 33.6)]), .15, -.3)
    for i in range(7): x = u - 1.8 + .6 * i; R.box(black, x - .02, x + .02, 27.5, 29.5 + math.sqrt(2.5 ** 2 - (1.8 - .6 * i) ** 2), -.9, -.78)
    for z in (28.4, 29.3, 30.2): R.box(black, u - 2.45, u + 2.45, z - .02, z + .02, -.9, -.78)
    for x in (-1.6, 0, 1.6): R.box(gold, u + x - .72, u + x + .72, 22.5, 26.2, -.9, -.8); R.box(shop, u + x - .55, u + x + .55, 23.3, 26.0, -.84, -.76)
    R.box(plain, u - 5.3, u + 5.3, 34.1, 34.42, -.3, 1.15); R.box(plain, u - 5.3, u + 5.3, 34.95, 35.12, .85, 1.17)
    for a, b in ((-5.3, -4.0), (-1.95, -.8), (.8, 1.95), (4.0, 5.3)): R.box(plain, u + a, u + b, 34.4, 35.0, .8, 1.14)
    for a, b in ((-4.0, -1.95), (-.8, .8), (1.95, 4.0)): balusters(R, plain, u + a, u + b, 34.42, 34.96, .98, .3)
    for x in (-5.0, -1.9, 1.9, 5.0): R.moved(u=u + x, turn=90).relief(plain, Polygon([(0, 33.1), (.25, 33.15), (.35, 33.6), (1.0, 33.85), (1.0, 34.12), (0, 34.12)]), .22, -.22)
    O = F.wall(0, 48.6, 'N'); T = Polygon([(u - 3.75, 28.95), (u + 3.75, 28.95), (u, 30.5)]); O.relief(awn, Polygon([(u - 3.5, 28.95), (u + 3.5, 28.95), (u, 30.4)]), 0, -4.0); O.relief(lead, T.difference(Polygon([(u - 2.9, 29.12), (u + 2.9, 29.12), (u, 30.24)])), .14, -4.1); O.box(lead, u - 3.8, u + 3.8, 28.72, 28.96, -4.1, .16); O.box(awn, u - 3.65, u + 3.65, 28.2, 28.72, -4.1, .05)
    O.relief(lead, Polygon(gon(u, 29.55, .33, 16)).difference(Polygon(gon(u, 29.55, .26, 16))), .07, -.05); words(O, lead, 'G', u, 29.4, .3, 0, .07, .03); words(O, lead, 'T', u, 29.34, .42, 0, .05, .02)
    for e in (-1, 1): O.box(black, u + e * 3.5 - .06, u + e * 3.5 + .06, 27.3, 28.2, -3.6, -.1)
    for a, b in ((-28.0, u - 3.9), (u + 3.9, 10.4)): O.box(awn, a, b, 26.95, 27.55, -4.0, -.3); O.box(lead, a, b, 27.5, 27.62, -4.0, -.22); O.box(lead, a, b, 26.85, 27.0, -4.1, -.25)
    for a0, a1, z in ((30.5, 48.3, 27.0), (-.5, 29.0, 25.5), (-29.5, -1.0, 25.4), (-50.0, -31.0, 24.0)): F.block(awn, (E, 31.7, a0, a1), z, z + .55); F.block(lead, (E, 31.78, a0 - .05, a1 + .05), z + .5, z + .62); F.block(lead, (E, 31.78, a0 - .05, a1 + .05), z - .1, z + .05)
    return levelled(p.models('T&G Building'), (0, 16, 35.45, 64.4, 68, 200), (0, 16, 34.45, 63.35, 68, 200))                  # the photograph's levels set to the survey's cornices
