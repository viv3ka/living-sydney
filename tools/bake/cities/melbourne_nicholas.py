"""The Nicholas Building, 31 to 41 Swanston Street, on the corner of Flinders Lane (Harry Norris, 1925 to 1926): hand-built as painted pieces
(cities/painted.py).

Ten storeys in a grey-brown terracotta made to look like granite, in the grand manner of American city blocks. Two giant orders stand one on the other: over the awning fluted
Doric columns between channelled piers, with red-painted window frames and small bowed balconies behind them that carry the Nicholas monogram; then, over a low storey
and a band with the building's name, Ionic pilasters five storeys high. The end bays are framed by pairs of square piers hung with ladder-like straps and a pyramid. Under the roof an
attic, its piers hung with wreaths, sits in the shadow of a great bracketed cornice of dark metal.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls, every pilaster's place on both streets, the cornice's reach (to 48.4 m AHD), the roof, its tanks and the sign on it.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 811467: the plan.
  Wikimedia Commons, for measurement only.
    "Nicholas Building.jpg" (CC BY 2.0): Swanston Street; its camera was solved from the survey (rms 4 pixels in 3,800) and gives every level. Straps, wreaths, name and monogram were read from it.
    "Nicholas Building, Melbourne.jpg" (CC BY-SA 4.0): the corner, and Flinders Lane above its second storey.

How sure. Measured to about 0.3 m: Swanston Street. The photographs' cameras put most levels 2 to 5 m too low, so every level is set to the survey, whose colours show each row of windows (`READ`, `TRUE`). To about 0.3 m: Flinders Lane's upper storeys. Likely: Flinders Lane below the name band, which trees hide past its first bays, drawn as Swanston Street's. A guess:
the back and the south wall, drawn plain, and the shopfronts. The sign on the roof is drawn as its bare frame and panel. Left out: shop signs, wires, lamps.
"""
import math
from shapely.geometry import LineString, Polygon, box as rect
from cities.corner_parts import balusters, band, frame, Kit, LETTERS, levelled, run, scroll, SQ, tier, wall, words
from cities.painted import Paint, FAIENCE, DENTILS, FLUTED, CHANNELLED, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, stroke

AT = (144.96670, -37.81672); AXIS = 339.84                            # +a up Swanston Street, whose front faces +b; Flinders Lane's faces +a
EX, NX, SX, WX = 16.95, 10.3, -16.2, -18.5                             # the walls behind the pilasters
TOPS = [26.2 + 3.7 * i for i in range(5)]                              # the heads of the windows between the Ionic pilasters


# the levels as the photograph gave them, and as the survey does: the awning, the Doric order, its cornice, the low storey, the name, the five rows of windows, the entablature, the attic
READ = (0, 7.5, 8.5, 9.35, 9.6, 10.42, 12.85, 13.05, 13.95, 14.2, 17.46, 18.4, 19.3, 20.25, 20.6, 21.95, 22.35, 24.1, 24.4, 26.2, 29.9, 33.6, 37.3, 41.0, 41.9, 43.7, 43.95, 45.1, 45.55, 46.0, 48.42, 49.6, 70)
TRUE = (0, 7.5, 11.95, 12.75, 13.3, 14.6, 18.3, 18.6, 19.7, 19.95, 21.2, 21.95, 22.6, 23.85, 24.35, 25.95, 26.15, 27.8, 28.0, 30.0, 33.4, 36.8, 40.2, 43.6, 44.45, 46.0, 46.2, 47.3, 47.4, 47.6, 48.95, 49.8, 70)


def nicholas_building():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F)
    st, plain, rust, teeth, fl, orn = p('#a79785', FAIENCE), p('#a6968a', DARK), p('#a79785', CHANNELLED), p('#9c8c7a', DENTILS), p('#a39381', FLUTED), p('#988873', DARK)
    metal, soffit, glass, bar, red, green, awn, shop, dark, render, roof, white = p('#383b39', DARK), p('#4b4a44', DARK), p('#414b50', GLASS), p('#54362e', DARK), p('#7a3a31', DARK), p('#6c7a6c', DARK), p('#cfc39b', DARK), p('#2e363b', GLASS), p('#2f3133', DARK), p('#a89f92', DARK), p('#85837f', DARK), p('#c9cccd', DARK)

    shop_ = p('#3f494e', GLASS)                                        # the shops' upper windows, which are lit whole

    def window(W, u, hw, z0, z1, lights, d=-.35, cross=True, g=None):
        """A steel window, its top lights crossed."""
        W.box(g or glass, u - hw, u + hw, z0, z1, d - .4, d); t = z1 - .72; frame(W, bar, u - hw, u + hw, z0, z1, d, lights, t if cross else None, .06)
        if cross:
            s = 2 * hw / lights
            for i in range(lights): a, b = u - hw + i * s + .05, u - hw + (i + 1) * s - .05; W.relief(bar, stroke((a, t + .05), (b, z1 - .08), .035), d + .05, d - .05); W.relief(bar, stroke((a, z1 - .08), (b, t + .05), .035), d + .035, d - .065)
    def square(W, u, d, hw=.66):
        """One of the paired square piers: a fluted foot, and straps, a fluted block and a pyramid hung under its cap."""
        W.box(st, u - hw, u + hw, 24.4, 41.5, -.5, d); W.box(teeth, u - hw - .05, u + hw + .05, 24.9, 25.9, -.4, d + .06); W.box(plain, u - hw - .09, u + hw + .09, 24.5, 24.9, -.4, d + .1); W.box(plain, u - hw - .05, u + hw + .05, 25.9, 26.05, -.4, d + .08)
        for i in range(4): x = u - hw + .2 + i * (2 * hw - .4) / 3; W.relief(plain, Polygon([(x - .11, 26.05), (x + .11, 26.05), (x, 26.25)]), d + .09, d - .1)
        for e in (-1, 1):
            x = u + e * (hw - .15); W.box(orn, x - .14, x + .14, 38.15, 41.45, d - .1, d + .07)
            for i in range(10): W.box(orn, x - .11, x + .11, 38.5 + i * .27, 38.63 + i * .27, d, d + .15)
            for z in (38.3, 41.28): W.relief(orn, Polygon(gon(x, z, .1, 7)), d + .15, d)
            q = u + e * (hw - .02); W.box(orn, min(q, q + e * .07), max(q, q + e * .07), 38.15, 41.45, d - .45, d - .12)
        W.box(teeth, u - .33, u + .33, 40.95, 41.45, d - .1, d + .2); loft(plain, [[W.P(u + x * .36, 40.55 + y * .36, d - .05) for x, y in SQ], [W.P(u + x * .36, 40.55 + y * .36, d + .03) for x, y in SQ], [W.P(u + x * .01, 40.55 + y * .01, d + .24) for x, y in SQ]])
        tier(W, plain, u, ((hw + .06, d + .08, 41.45), (hw + .06, d + .08, 41.65), (hw + .2, d + .24, 41.9), (hw + .2, d + .24, 42.05)), -.5)
    def ionic(W, u, d, hw=.62, side=0):
        """A giant Ionic pilaster; side: -1 or 1 for the halves that stand against the square piers."""
        hw = .3 if side else hw; a, b = (u - hw if side <= 0 else u - .25), (u + hw if side >= 0 else u + .25); W.box(st, a, b, 24.4, 41.2, -.5, d); W.box(plain, a - .09, b + .09, 24.45, 24.75, -.4, d + .1); W.box(plain, a - .05, b + .05, 24.75, 24.9, -.4, d + .05); W.box(orn, a, b, 41.1, 41.5, -.5, d + .1)
        for e in (-1, 1):
            if side and e != side: continue
            x = u + e * (hw + .05); scroll(W, plain, x, 41.2, .34, d + .16, d - .55)
        W.box(plain, a - .2 * (side <= 0), b + .2 * (side >= 0), 41.52, 41.66, -.5, d + .24); W.box(plain, a - .12 * (side <= 0), b + .12 * (side >= 0), 41.66, 41.9, -.5, d + .14)
    def doric(W, u, d, r=.56, side=0):
        """A giant fluted Doric column on its block."""
        R = lambda q, z, n=16: [W.P(u + q * math.cos(t), z, d + q * math.sin(t)) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]
        W.box(plain, u - r * 1.45, u + r * 1.45, 10.4, 10.9, d - r * 1.45, d + r * 1.3); loft(plain, [R(r * 1.25, 10.9), R(r * 1.28, 11.02), R(r * 1.1, 11.12), R(r * 1.14, 11.22), R(r * 1.02, 11.3)]); loft(fl, [R(r, 11.28), R(r * .98, 13.6), R(r * .84, 17.5)])
        loft(plain, [R(r * .88, 17.46), R(r * .88, 17.6), R(r * .95, 17.66), R(r * 1.3, 17.98), R(r * 1.34, 18.05)]); W.box(plain, u - r * 1.45, u + r * 1.45, 18.05, 18.4, d - r * 1.3, d + r * 1.45)
    def front(W, d, pairs, ions, ends, name=None):
        """One street's front. d: how far the pilasters stand before the wall; pairs: the square piers' middles; ions: the Ionic pilasters'."""
        (p0, p1), (p2, p3) = pairs; u0, u1 = ends; bays = [((a + b) / 2, (b - a) / 2 - .72, 5) for a, b in zip(ions, ions[1:])]; k = (ions[-2] - ions[1]) / (len(ions) - 3); bays[0] = (ions[1] - k / 2, k / 2 - .72, 5); bays[-1] = (ions[-2] + k / 2, k / 2 - .72, 5); sides = [((a + b) / 2, (b - a) / 2 - .74, 4) for a, b in pairs]
        rows = lambda us, hw: [(us, t - 2.35, t, hw) for t in TOPS]
        marks = sorted([c for c, _, _ in bays + sides]); cuts = [u0] + [(a + b) / 2 for a, b in zip(marks, marks[1:])] + [u1]
        for (c, hw, n), a, b in zip(sorted(bays + sides), cuts, cuts[1:]):                                                            # the wall with its windows, bay by bay
            wall(W, st, a, b, 23.0, 42.0, rows([c], hw)); [(window(W, c, hw, t - 2.35, t, n), W.box(plain, c - hw - .1, c + hw + .1, t - 2.5, t - 2.35, -.2, .12)) for t in TOPS]
            wall(W, st, a, b, 20.2, 23.0, [([c], 20.6, 21.95, hw)], .1); window(W, c, hw, 20.6, 21.95, n, -.25)
            wall(W, st, a, b, 43.6, 46.0, [([c], 43.95, 45.1, hw)], .25, .6); window(W, c, hw, 43.95, 45.1, n, -.3)
        for u in (p0, p1, p2, p3): square(W, u, d)
        for i, u in enumerate(ions): ionic(W, u, d - (.12 if i in (0, len(ions) - 1) else 0), side=1 if i == 0 else -1 if i == len(ions) - 1 else 0)
        # the low storey's channelled piers and the band with the name
        for u, h in [(x, .7) for x in (p0, p1, p2, p3)] + [(x, .66) for x in ions[1:-1]] + [(ions[0] + .2, .5), (ions[-1] - .2, .5)]: W.box(rust, u - h, u + h, 20.2, 22.4, -.3, d)
        W.box(st, p1 - .2, p2 + .2, 22.35, 24.1, -.3, d + .12); W.box(plain, p1 + .5, p2 - .5, 24.05, 24.4, -.3, d + .22); W.box(teeth, p1 + .75, p2 - .75, 22.44, 22.58, 0, d + .17); W.box(teeth, p1 + .75, p2 - .75, 23.86, 24.0, 0, d + .17)
        for i in range(9): x = p1 + 1.1 + i * (p2 - p1 - 2.2) / 8; [W.relief(plain, Polygon(gon(x, z, .11, 8)), d + .22, d) for z in (22.51, 23.93)]
        if name: words(W, metal, name, (p1 + p2) / 2 + .1, 22.86, .78, d + .1, d + .2, .055, 14.7)
        # the balconies over the end bays
        for a, b in pairs:
            l, r = a - .78, b + .78; W.box(plain, l, r, 23.4, 23.66, -.2, d + 1.08); W.box(plain, l, r, 24.56, 24.74, d + .78, d + 1.1); [W.box(plain, x - .25, x + .25, 23.6, 24.6, d + .75, d + 1.06) for x in (l + .28, r - .28)]; [W.box(plain, *q, 23.6, 24.7, -.1, d + .9) for q in ((l, l + .16), (r - .16, r))]
            s = (r - l - 1.1) / 3
            for i in range(3): x0 = l + .55 + i * s; W.relief(plain, stroke((x0, 23.68), (x0 + s, 24.54), .09), d + 1.0, d + .88); W.relief(plain, stroke((x0, 24.54), (x0 + s, 23.68), .09), d + .98, d + .86); W.box(plain, x0 - .05, x0 + .05, 23.62, 24.58, d + .86, d + 1.0); W.box(soffit, x0, x0 + s, 23.62, 24.58, d + .78, d + .84)
            for x in (a - .2, b + .2): W.moved(u=x, turn=90).relief(orn, Polygon([(d - .1, 22.45), (d + .16, 22.5), (d + .22, 22.75), (d + .5, 22.95), (d + .85, 23.1), (d + .9, 23.42), (d - .1, 23.42)]), .17, -.17)
        # the lower order: channelled piers at the ends, Doric columns between, and the red frames behind them
        for u in (p0, p1, p2, p3): W.box(rust, u - .72, u + .72, 9.6, 18.4, -.6, d + .12); tier(W, plain, u, ((.78, d + .18, 18.0), (.86, d + .26, 18.25), (.86, d + .26, 18.42)), -.5)
        W.box(st, u0, u1, 18.4, 19.5, -1.0, d + .14); W.box(plain, u0, u1, 9.6, 10.42, -1.0, d + .2)
        for i, u in enumerate(ions): doric(W, u + (.25 if i == 0 else -.25 if i == len(ions) - 1 else 0), d - .5)
        for u in ions[1:-1]: W.relief(orn, Polygon(gon(u, 18.95, .28, 12)).difference(Polygon(gon(u, 18.95, .18, 12))), d + .2, d)
        for c, hw, n in bays + sides:
            h = hw + .35; main = n == 5; W.box(red if main else plain, c - h, c + h, 10.4, 18.4, -1.1, -.55); window(W, c, hw * .86, 14.2, 18.0, 3, -.5, g=shop_); window(W, c, hw, 10.5, 12.85, 2, -.5, g=shop_); W.box(red if main else st, c - h, c + h, 12.9, 14.1, -.6, -.42)
            if main:
                arc = lambda o, k=7: [(c + (hw * .72 + o) * math.sin(t), -.45 + (.95 + o) * math.cos(t)) for t in (math.pi / 2 - i * math.pi / (k - 1) for i in range(k))]                                     # the bowed balcony
                P = lambda o, z: [W.P(x, z, y) for x, y in arc(o)]; loft(green, [P(-.1, 12.72), P(.02, 12.85), P(.02, 13.05)])
                for z in (13.15, 13.95): loft(red, [P(0, z), P(0, z + .05)])
                q = arc(0); [W.box(red, x - .025, x + .025, 13.05, 13.95, y - .04, y) for x, y in q[1:-1]]
                W.relief(red, Polygon(gon(c, 13.55, .33, 12)), .53, .46); W.relief(white, Polygon(gon(c, 13.55, .33, 12)).difference(Polygon(gon(c, 13.55, .29, 12))), .56, .5)
                for ch, x in (('N', c - .1), ('B', c + .09)): [W.relief(white, LineString([(x + (g - .5) * .24, 13.55 + (v - .5) * .36) for g, v in l]).buffer(.02, cap_style='flat', join_style='bevel').simplify(.004), .57 if ch == 'N' else .58, .5) for l in LETTERS[ch]]
        # the attic's piers: panels at the ends, wreaths between hanging strings over the pilasters
        for u in (p0, p1, p2, p3): W.box(st, u - .68, u + .68, 43.6, 46.0, -.3, d + .02); W.relief(plain, rect(u - .4, 44.0, u + .4, 45.5).difference(rect(u - .32, 44.08, u + .32, 45.42)), d + .06, d - .05)
        for i, u in enumerate(ions):
            W.box(st, u - .62, u + .62, 43.6, 46.0, -.3, d - .1); mid = 0 < i < len(ions) - 1
            for e in ((-1, 1) if mid else (0,)): x = u + e * .47; W.box(orn, x - .12, x + .12, 45.15, 45.45, d - .2, d + .08); [W.relief(orn, Polygon(gon(x, 45.05 - k * .17, .1 - k * .006, 6)), d + .02, d - .15) for k in range(7)]
            if mid: W.relief(orn, Polygon([(u + .3 * math.cos(t), 44.62 + .45 * math.sin(t)) for t in (k * math.pi / 7 for k in range(14))]).difference(Polygon([(u + .17 * math.cos(t), 44.68 + .32 * math.sin(t)) for t in (k * math.pi / 7 for k in range(14))])), d + .04, d - .15)

    # ---- the body, and the roof with its tanks and sign
    F.block(render, (WX, 15.8, SX, 9.3), 7.5, 47.0); F.block(roof, (WX + .2, 17.0, SX + .2, 10.4), 46.9, 47.35); F.block(render, (WX, 17.9, SX - .02, SX + .35), 7.5, 48.0); F.block(render, (WX, WX + .35, SX, 11.1), 20.0, 48.0)
    F.block(render, (2.7, 10.8, -6.9, 0), 47.0, 56.0); F.block(render, (-18.2, -8.8, 6.5, 10.9), 47.0, 50.3); F.block(dark, (-4.8, 1.0, -6.4, -.5), 47.3, 47.42)
    F.block(white, (1.9, 17.6, -15.75, -15.6), 49.6, 57.4)                                                                          # the sign: a panel on a raking frame
    S = F.wall(0, -15.6, 'N')
    for i in range(6): x = -17.4 + i * 3.06; S.moved(u=x, turn=90).relief(white, Polygon([(0, 57.2), (.12, 57.2), (2.1, 47.4), (1.9, 47.4), (.0, 56.4)]), .05, -.05); S.box(white, x - .05, x + .05, 47.4, 57.3, 0, .12)
    for z in (49.8, 52.3, 54.8, 57.1): S.box(white, -17.5, -1.95, z, z + .1, 0, .12)

    # ---- the two fronts
    E, N = F.wall(EX, 0, 'E'), F.wall(0, NX, 'N')
    front(E, .95, ((-15.45, -11.85), (6.5, 10.25)), (-10.95, -6.9, -2.5, 1.9, 5.8), (SX, 10.9), 'NICHOLAS  BUILDING')
    front(N, .88, ((-16.9, -13.3), (14.5, 17.85)), (-12.6, -8.8, -4.3, .3, 4.9, 9.4, 13.6), (-17.6, -WX))
    F.block(st, (16.2, 17.9, 9.6, 11.18), 24.4, 41.4); F.block(rust, (16.2, 18.02, 9.55, 11.3), 9.6, 18.3); F.block(rust, (16.2, 17.9, 9.6, 11.18), 20.2, 22.4); F.block(st, (16.2, 17.9, 9.6, 11.18), 43.6, 46.0)                                     # the corner they share

    # ---- the mouldings round both fronts: the lower cornice, the entablature, and the great metal cornice
    Q = [(WX, SX), (EX + 1.1, SX), (EX + 1.1, NX + 1.0), (WX, NX + 1.0)]; skip = (0, 3)
    for pr in (band(19.3, 19.5, .1, .25), band(19.5, 19.72, .62), band(19.72, 20.25, .68, .92)): K.belt(plain, Q, pr, skip)
    F.block(plain, (WX, EX + 1.1, SX, NX + 1.0), 19.9, 20.22)
    F.block(st, (WX, EX + 1.05, NX - .2, NX + .95), 41.9, 43.65); F.block(st, (EX - .3, EX + 1.05, SX, NX + .9), 41.9, 43.65)
    for pr in (band(41.9, 42.35, .05), band(42.35, 42.5, .1, .2), band(42.5, 42.95, .12), band(42.95, 43.1, .18, .3), band(43.35, 43.7, .32, .6)): K.belt(plain, Q, pr, skip)
    K.belt(metal, Q, band(45.55, 46.0, .05, .25, -.6), skip); K.belt(metal, Q, band(46.0, 46.3, .3, None, -.6), skip); K.belt(metal, Q, band(46.3, 47.3, .35, .75, -.6), skip); K.belt(soffit, Q, band(47.3, 47.62, 1.25, 1.28, -.6), skip)
    K.belt(metal, Q, band(47.62, 48.05, 1.34, None, -.6), skip); K.belt(metal, Q, band(48.05, 48.42, 1.38, 1.46, -.6), skip); K.brackets(soffit, Q, .95, .16, ((.5, 46.75), (1.1, 47.12), (1.2, 47.32)), skip); K.brackets(metal, Q, .48, .1, ((.42, 46.02), (.42, 46.28)), skip)
    for i in range(3): K.ring(EX + .2, -11.0 + i * 9.5, [(.06, 47.3), (.04, 52.3)], white, 6)

    # ---- the street
    F.block(dark, (WX, 16.9, SX, 10.2), 7.5, 9.6)
    for V, u0, u1, o in ((E, SX, 11.2, .9), (N, -17.9, -WX, .85)):
        n = round((u1 - u0) / 4.5); s = (u1 - u0) / n
        for i in range(n): u = u0 + i * s; V.box(shop, u + .3, u + s - .3, 7.5, 9.5, -.1, o - .2); V.box(red, u - .25, u + .25, 7.5, 9.6, -.1, o)
        V.box(dark, u0, u1, 9.3, 9.65, -.2, o + .1)
    F.extrude(awn, Polygon([(WX, NX), (WX, 13.1), (20.9, 13.1), (20.9, SX), (EX, SX), (EX, NX)]), 8.6, 9.35); F.extrude(soffit, Polygon([(WX, NX), (WX, 12.9), (20.7, 12.9), (20.7, SX + .1), (EX, SX + .1), (EX, NX)]), 8.5, 8.62)
    return levelled(p.models('Nicholas Building'), READ, TRUE)
