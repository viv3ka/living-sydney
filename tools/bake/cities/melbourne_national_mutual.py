"""The former National Mutual Life Association building, now Goode House, 389 to 399 Collins Street, on the corner of Queen Street (Wright, Reed and Beaver, 1891 to 1893; carried up and
along in the same manner in 1903): hand-built as painted pieces (cities/painted.py).

A Gothic office block of golden sandstone on a grey stone basement, seven storeys and steep gables. Broad bays and narrow sunk ones take turns. Each broad bay has a deep arch three storeys high, its back a
diaper of tiles, and ends in a gable with another arch and a quatrefoil. Two oriels four storeys high hang over Queen Street. On Collins Street the door stands in an arch of many orders
on shafts of dark granite. At the corner a round shaft turns into an eight-sided turret, with an open crown of little columns and a stone spire.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): each bay's place and depth on both streets, every gable and dormer, the turret, the roofs.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 805552: the plan.
  Wikimedia Commons, for measurement only. Both cameras were solved from the gables' surveyed points (rms 6 and 7 pixels).
    "A.C. Goode House@0.5x.jpg" (CC BY-SA 4.0): Queen Street and the turret, every level. "Goode House (former National Mutual Building) (4520045691).jpg" (CC BY 2.0): the whole from the crossing.
    "Former National Mutual Life Association Building 2.jpg" and "Collins and Queen Streets, Melbourne.jpg" (CC BY-SA 4.0): the door. "Queen Street Melbourne Heritage Buildings.jpg" (CC BY-SA 4.0): the oriels.
  Architects and dates as commonly given, not checked against the heritage register.

How sure. Measured to about 0.2 m: the bays, gables and turret. To about 0.4 m: the levels. Likely: the western half of Collins Street, which trees hide below its top floors, drawn as the eastern. A guess: the
walls to the lane and the light well, drawn plain. The carved bands are drawn as plain darker ones with a row of bosses, since no photograph shows their leaves one by one.
"""
import math
from shapely import get_parts
from shapely.geometry import Polygon, box as rect
from cities.corner_parts import SQ, Kit, band, frame, run, tier, wall
from cities.painted import Paint, ASHLAR, FACETED, DENTILS250, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, stroke

AT = (144.961430, -37.817316); AXIS = 340.2                            # +a toward Collins Street, whose front faces +a; Queen Street's faces +b
E, N, S, W = 12.8, 20.0, -19.7, -12.4
TB, TA = 12.0, 19.2                                                    # the corner turret's middle


def pointed(u, z0, spring, crown, hw, n=6):
    """An opening under a pointed arch of any rise: each side one arc that leaves its jamb upright."""
    h = crown - spring; R = (hw * hw + h * h) / (2 * hw); t = math.asin(min(1, h / R)); right = [(u + hw - R + R * math.cos(t * i / n), spring + R * math.sin(t * i / n)) for i in range(n + 1)]
    return Polygon([(u - hw, z0), (u + hw, z0)] + right + [(2 * u - x, z) for x, z in right[-2::-1]])


def national_mutual():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F); at = K.at
    st, trim, carve, diaper, grey, gtrim, shaft = p('#b4a58c', ASHLAR), p('#bcad95', DARK), p('#9c8d74', DARK), p('#a59678', FACETED), p('#8f8d88', ASHLAR), p('#9a9892', DARK), p('#6f564a', DARK)
    glass, frm, slate, render, iron, door, dark, corb = p('#39434a', GLASS), p('#3f3a35', DARK), p('#5b5d66', DARK), p('#b3a78f', DARK), p('#2f3a40', DARK), p('#2d2a28', DARK), p('#55565a', DARK), p('#a99a7d', DENTILS250)

    def ring(X, m, u, z0, spring, crown, hw, w, front, back=-.1):
        """The moulding round a pointed arch, down to its spring."""
        X.relief(m, pointed(u, spring, spring, crown + w * 1.1, hw + w).difference(pointed(u, spring - .5, spring, crown, hw)), front, back)
    def light(X, u, hw, sill, spring, crown, d=0.0, w=.2, shafts=True, hood=True, m=None, deep=.5):
        """A pointed window: its head filled from a square hole, glass, shafts at its jambs and a hood."""
        X.relief(m or st, rect(u - hw - .01, spring - .01, u + hw + .01, crown + .12).difference(pointed(u, sill - 1, spring, crown, hw)), d, d - deep); X.box(glass, u - max(hw, .41), u + max(hw, .41), sill, crown + .05, d - .8, d - .36)
        X.box(frm, u - hw, u + hw, spring - .05, spring + .02, d - .45, d - .3); X.box(frm, u - .025, u + .025, sill, spring, d - .45, d - .3)
        if shafts:
            for e in (-1, 1): x = u + e * (hw + w * .5); X.box(shaft, x - .07, x + .07, sill + .15, spring - .16, d - .1, d + .1); X.box(carve, x - .12, x + .12, spring - .18, spring + .03, d - .1, d + .15); X.box(trim, x - .1, x + .1, sill, sill + .16, d - .1, d + .13)
        if hood: ring(X, trim, u, sill, spring, crown, hw, w, d + .1, d - .05)
    def rows(us, hw, sill, crown): return ([*us], sill, crown + .1, hw)
    def square(X, us, hw, lo, hi, d=0.0, arch=False):
        """Square windows side by side with a shaft between."""
        for u in us: X.box(glass, u - max(hw, .41), u + max(hw, .41), lo, hi, d - .8, d - .34); frame(X, frm, u - hw, u + hw, lo, hi, d - .32, 1, None, .05)
        X.box(trim, min(us) - hw - .12, max(us) + hw + .12, lo - .14, lo, d - .2, d + .12)
        for a, b in zip(us, us[1:]): m = (a + b) / 2; X.box(shaft, m - .07, m + .07, lo, hi, d - .1, d + .08)
    def base(X, u0, u1, u, d=0.0, gable=True, foot=8.4):
        """The basement and the ground and first floors of one bay."""
        X.box(grey, u0, u1, foot, 11.35, -.6, d + .12); run(X, gtrim, u0, u1, band(11.1, 11.4, d + .16, d + .24)); X.box(grey, u0, u1, 11.35, 11.6, -.6, d + .05)
        for i in range(6): x = u - .85 + .34 * i; X.box(dark, x - .07, x + .07, 10.55, 11.0, d + .05, d + .135)
        hw = .78 if u1 - u0 > 4 else .62; wall(X, st, u0, u1, 11.55, 16.3, [rows([u], hw, 11.75, 14.75)], d, .6); light(X, u, hw, 11.75, 13.55, 14.75, d, .34, m=st); ring(X, trim, u, 11.7, 13.55, 15.15, hw + .36, .14, d + .16)
        for e in (-1, 1): [X.box(shaft, x - .06, x + .06, 11.9, 13.4, d - .1, d + .12 - .03 * k) for k, x in ((0, u + e * (hw + .1)), (1, u + e * (hw + .3)))]
        if gable: T = Polygon([(u - 1.55, 14.9), (u + 1.55, 14.9), (u, 17.3)]); X.relief(trim, T.difference(Polygon([(u - 1.18, 15.02), (u + 1.18, 15.02), (u, 16.85)])).difference(pointed(u, 13, 13.55, 15.15, hw + .36)), d + .22, d - .05); X.relief(carve, Polygon(gon(u, 15.85, .3, 10)), d + .1, d); X.relief(trim, Polygon([(u - .1, 17.2), (u + .1, 17.2), (u + .22, 17.45), (u, 17.75), (u - .22, 17.45)]), d + .2, d)
        X.box(carve, u0, u1, 16.28, 16.62, -.5, d + .1); run(X, trim, u0, u1, band(16.62, 16.82, d + .14, d + .28)); wall(X, st, u0, u1, 16.6, 21.95, [rows([u], hw, 17.25, 19.9)], d, .6)
        X.box(trim, u - 1.3, u + 1.3, 17.0, 17.25, -.2, d + .14); light(X, u, hw, 17.25, 19.1, 19.9, d, .34, m=st); ring(X, trim, u, 17.2, 19.1, 20.7, hw + .4, .16, d + .16)
        for e in (-1, 1): x = u + e * (hw + .34); X.box(shaft, x - .07, x + .07, 17.35, 18.95, d - .1, d + .13); X.box(carve, x - .13, x + .13, 18.95, 19.15, d - .1, d + .18); pass
        q = min(hw + 1.0, (u1 - u0) / 2 - .08); X.relief(trim, rect(u - q, 19.5, u + q, 21.6).difference(rect(u - q + .1, 19.4, u + q - .1, 21.5)), d + .1, d - .05); [X.relief(carve, g, d + .05, d - .05) for g in get_parts(rect(u - q + .1, 19.5, u + q - .1, 21.5).difference(pointed(u, 17, 19.1, 20.98, hw + .58))) if g.area > .02]
        X.box(carve, u0, u1, 21.9, 22.3, -.5, d + .14); run(X, trim, u0, u1, band(22.3, 22.5, d + .18, d + .32)); n = max(2, round((u1 - u0) / .5)); [X.relief(trim, Polygon(gon(u0 + (i + .5) * (u1 - u0) / n, 22.1, .11, 6)), d + .2, d) for i in range(n)]
    def broad(X, u0, u1, u, door=False, foot=8.4):
        """A broad bay above the first floor: paired lancets, the tall arch, square windows and the gable."""
        if not door: base(X, u0, u1, u, foot=foot)
        wall(X, st, u0, u1, 22.4, 26.5, [rows([u - .68, u + .68], .46, 22.75, 24.8)], 0, .6); [light(X, u + e * .68, .46, 22.75, 24.0, 24.8, 0, .18) for e in (-1, 1)]; run(X, trim, u0, u1, band(22.55, 22.75, .05, .14))
        for e in (-1, 1): X.relief(trim, Polygon([(u + e * .68 - .08, 25.05), (u + e * .68 + .08, 25.05), (u + e * .68 + .16, 25.25), (u + e * .68, 25.5), (u + e * .68 - .16, 25.25)]), .14, -.05)
        run(X, trim, u0, u1, band(26.4, 26.62, .1, .2)); h = 1.7                                                                                      # the tall arch
        for a, b in ((u0, u - h), (u + h, u1)): X.box(st, a, b, 26.55, 36.3, -.9, 0)
        X.relief(st, rect(u - h - .02, 33.4, u + h + .02, 36.3).difference(pointed(u, 26, 33.4, 35.9, h, 8)), 0, -.9); ring(X, trim, u, 26.6, 33.4, 35.9, h, .3, .14, -.4); ring(X, trim, u, 26.6, 33.4, 35.45, h - .22, .24, -.18, -.6)
        for e in (-1, 1): x = u + e * (h - .1); X.box(trim, x - .09, x + .09, 26.9, 33.3, -.4, -.02); X.box(carve, x - .15, x + .15, 33.2, 33.45, -.45, .05); X.box(trim, *sorted((u + e * (h + .3), u + e * (h + .46))), 26.6, 33.4, -.1, .1)
        d = -.6; wall(X, st, u - h, u + h, 26.55, 30.35, [([u - .7, u + .7], 27.35, 28.95, .5)], d, .4); square(X, (u - .7, u + .7), .5, 27.35, 28.95, d); [ring(X, trim, u + e * .7, 28, 29.0, 29.95, .52, .2, d + .16, d - .05) for e in (-1, 1)]; X.box(trim, u - h, u + h, 27.1, 27.3, d - .2, d + .3)
        X.box(diaper, u - h, u + h, 30.3, 31.75, d - .4, d + .05); wall(X, st, u - h, u + h, 31.7, 33.9, [([u - .7, u + .7], 32.0, 33.5, .5)], d, .4); square(X, (u - .7, u + .7), .5, 32.0, 33.5, d); X.relief(diaper, pointed(u, 33.85, 33.9, 35.9, h), d + .03, d - .35)
        wall(X, st, u0, u1, 36.25, 39.2, [([u - .85, u + .85], 36.6, 38.35, .5)], 0, .6); square(X, (u - .85, u + .85), .5, 36.6, 38.35); run(X, trim, u0, u1, band(36.2, 36.4, .04, .14))
        for x in (u0 + .25, u1 - .25): X.box(trim, x - .2, x + .2, 26.6, 38.0, -.1, .16); loft(trim, [[X.P(x + q * r, z, y) for q, y in ((-1, -.1), (1, -.1), (1, .24), (-1, .24))] for z, r in ((38.0, .26), (38.9, .03))])
        X.box(corb, u0, u1, 39.0, 39.6, -.5, .2); run(X, trim, u0, u1, band(38.8, 39.0, .06, .14)); run(X, trim, u0, u1, band(39.6, 39.95, .28, .42)); a = 1.62                                          # the gable
        for q in ((u0, u - a), (u + a, u1)): X.box(st, *q, 39.9, 45.15, -.9, .04)
        G = Polygon([(u0, 45.1), (u1, 45.1), (u + .12, 48.0), (u - .12, 48.0)]); X.relief(st, rect(u - a - .01, 43.4, u + a + .01, 45.12).difference(pointed(u, 39, 43.4, 46.5, a, 8)), .04, -.9); X.relief(st, G.difference(pointed(u, 39, 43.4, 46.5, a, 8)).buffer(0), .04, -.9)
        ring(X, trim, u, 40, 43.4, 46.5, a, .28, .16, -.5); d = -.62; wall(X, st, u - a, u + a, 39.9, 43.5, [([u - .55, u + .55], 40.2, 42.6, .46)], d, .35); square(X, (u - .55, u + .55), .46, 40.2, 42.6, d); X.relief(st, pointed(u, 43.45, 43.5, 46.5, a), d, d - .35)
        for i in range(4): t = math.pi / 2 * i; X.relief(dark, Polygon(gon(u + .2 * math.cos(t), 44.2 + .2 * math.sin(t), .2, 8)), d + .03 + .004 * i, d - .1)
        X.relief(trim, Polygon(gon(u, 44.2, .62, 14)).difference(Polygon(gon(u, 44.2, .5, 14))), d + .1, d - .05); X.relief(carve, Polygon(gon(u, 47.1, .17, 8)), .1, -.05)
        for e, q in ((-1, u0), (1, u1)):
            lo, hi = (q + e * .14, 44.95), (u, 48.3); X.relief(trim, Polygon([lo, (q + e * .14, 45.25), (u, 48.35), (u, 48.02)][::-e]), .2, -1.0); x = u + e * (a + .16); X.box(trim, x - .09, x + .09, 40.2, 43.3, -.1, .14); X.relief(carve, Polygon(gon(x, 43.4, .2, 8)), .2, -.1)
        X.box(trim, u - .07, u + .07, 48.2, 48.75, -.5, -.36); X.relief(trim, Polygon(gon(u, 48.85, .17, 8)), -.34, -.52); m = X.P(u, 0, -.9); R = lambda y: [X.P(x, z, y) for x, z in ((u0, 45.0), (u1, 45.0), (u, 48.1))]; loft(slate, [R(-4.5), R(-.85)])
    def narrow(X, u0, u1, u, foot=8.4):
        """A sunk bay: a lancet to each of the two lower floors, pairs above, an arched loggia, and a dormer."""
        base(X, u0, u1, u, gable=False, foot=foot); k = .56; us = (u - k, u + k); hw = .4
        wall(X, st, u0, u1, 22.4, 26.0, [rows(us, hw, 22.75, 24.8)], 0, .6); [light(X, x, hw, 22.75, 24.1, 24.8, 0, .15) for x in us]; wall(X, st, u0, u1, 26.0, 31.2, [rows(us, hw, 27.0, 30.0)], 0, .6); [light(X, x, hw, 27.0, 29.1, 30.0, 0, .15) for x in us]; run(X, trim, u0, u1, band(25.7, 25.9, .05, .15)); run(X, trim, u0, u1, band(30.9, 31.1, .05, .15))
        wall(X, st, u0, u1, 31.15, 39.1, [(us, 31.9, 33.8, hw), (us, 36.3, 38.3, hw)], 0, .6); square(X, us, hw, 31.9, 33.8); square(X, us, hw, 36.3, 38.3); run(X, trim, u0, u1, band(35.5, 35.7, .05, .15)); X.relief(carve, Polygon(gon(u, 34.5, .22, 8)), .08, -.05)
        X.box(corb, u0, u1, 39.0, 39.55, -.5, .16); run(X, trim, u0, u1, band(39.55, 39.85, .22, .34)); a = min(1.45, (u1 - u0) / 2 - .15)
        for q in ((u0, u - a), (u + a, u1)): X.box(st, *q, 39.8, 43.9, -.9, 0)
        X.relief(st, rect(u - a - .01, 42.0, u + a + .01, 43.9).difference(pointed(u, 39, 42.0, 43.0, a, 7)), 0, -.9); ring(X, trim, u, 40, 42.0, 43.0, a, .2, .1, -.3); wall(X, st, u - a, u + a, 39.8, 42.6, [rows(us, hw, 40.5, 42.2)], -.6, .35); [light(X, x, hw, 40.5, 41.6, 42.2, -.6, .14, deep=.35) for x in us]; X.relief(st, pointed(u, 42.3, 42.3, 43.0, a), -.6, -.95)
        for i in range(round((u1 - u0) / .42)): x = u0 + .21 + i * .42; X.box(trim, x - .07, x + .07, 43.95, 44.4, -.2, .02)
        X.box(trim, u0, u1, 43.85, 43.98, -.35, .12); X.box(trim, u0, u1, 44.38, 44.6, -.35, .1); dormer(X, u)
    def dormer(X, u, d=-.6, z=44.3):
        wall(X, st, u - .68, u + .68, z, z + 1.75, [([u], z + .3, z + 1.7, .34)], d, .5); light(X, u, .34, z + .3, z + 1.3, z + 1.65, d, .12, False, deep=.4); G = Polygon([(u - .82, z + 1.7), (u + .82, z + 1.7), (u, z + 2.75)]); X.relief(st, G, d, d - .5); [X.relief(trim, Polygon([(u + e * .95, z + 1.55), (u + e * .95, z + 1.75), (u, z + 2.98), (u, z + 2.72)][::-e]), d + .12, d - .6) for e in (-1, 1)]
        loft(slate, [[X.P(x, h, y) for x, h in ((u - .8, z + 1.6), (u + .8, z + 1.6), (u, z + 2.72))] for y in (d - 2.2, d - .45)]); X.box(st, u - .62, u + .62, z, z + 1.6, d - 2.0, d - .45); X.relief(trim, Polygon(gon(u, z + 3.1, .12, 7)), d - .1, d - .35)
    def oriel(X, u, hw=2.2, out=.95, lo=20.7, floors=((22.0, 25.5), (26.8, 30.3), (31.3, 35.0), (36.2, 38.4)), top=39.3):
        """A tall bay window hung on a corbel: three lights in front and one on each cant, a floor at a time."""
        c = .62; Q = lambda g, z, y0=-.3: [X.P(u + x, z, y) for x, y in ((-hw - g, y0), (hw + g, y0), (hw + g, .1), (hw - c + g * .6, out + g), (-hw + c - g * .6, out + g), (-hw - g, .1))]
        loft(carve, [[X.P(u + x * s, z, y) for x, y in ((-hw, -.3), (hw, -.3), (hw, .1), (hw - c, .1 + (out - .1) * s), (-hw + c, .1 + (out - .1) * s), (-hw, .1))] for z, s in ((lo, .35), (lo + .5, .7), (lo + 1.1, .97))]); loft(trim, [Q(.1, lo + 1.05), Q(.14, lo + 1.25)])
        cants = [X.moved(u=u + e * (hw - c / 2), d=.1 + (out - .1) / 2, turn=-e * math.degrees(math.atan2(out - .1, c))) for e in (-1, 1)]; L = math.hypot(c, out - .1) / 2; cants = [q if float(q.N @ X.N) > 0 and float(q.N @ X.U) * e > 0 else X.moved(u=u + e * (hw - c / 2), d=.1 + (out - .1) / 2, turn=e * math.degrees(math.atan2(out - .1, c))) for q, e in zip(cants, (-1, 1))]
        loft(dark, [Q(-.75, lo + 1.2), Q(-.75, top)])
        for i, (a, b) in enumerate(floors):
            loft(st, [Q(0, a - (.02 if i else .0) - .55), Q(0, a)]) if i == 0 else None; panel0 = floors[i - 1][1] if i else a
            if i: loft(st, [Q(0, panel0), Q(0, a)]); X.box(carve, u - hw + c + .12, u + hw - c - .12, panel0 + .32, a - .3, out - .1, out + .06); [q.box(carve, -L + .1, L - .1, panel0 + .32, a - .3, -.1, .06) for q in cants]; loft(trim, [Q(.08, panel0), Q(.1, panel0 + .18)]); loft(trim, [Q(.06, a - .16), Q(.12, a)])
            f = hw - c; w = 2 * f / 3; X.box(glass, u - f, u + f, a, b, out - .7, out - .3)
            for j in range(4): x = u - f + j * w; X.box(trim, x - .1, x + .1, a, b, out - .4, out)
            for q in cants: q.box(glass, -L, L, a, b, -.65, -.28); [q.box(trim, *s, a, b, -.35, 0) for s in ((-L, -L + .13), (L - .13, L))]; q.box(trim, -L, L, b - .22, b, -.35, 0); 0 if i == 3 else q.box(trim, -L, L, b - 1.05, b - .93, -.35, -.03)
            for j in range(3):
                x = u - f + (j + .5) * w
                if i == 0: X.relief(trim, rect(x - w / 2, b - .9, x + w / 2, b).difference(pointed(x, a, b - .9, b - .25, w / 2 - .1)), 0 + out, out - .4)
                else: X.box(trim, x - w / 2, x + w / 2, b - .2, b, out - .4, out); 0 if i == 3 else X.box(trim, x - w / 2, x + w / 2, b - 1.05, b - .93, out - .4, out - .03)
        loft(corb, [Q(.1, floors[-1][1]), Q(.16, floors[-1][1] + .5)]); loft(trim, [Q(.2, floors[-1][1] + .48), Q(.3, top - .12)]); loft(st, [Q(.05, top - .15), Q(.05, top + .15)])
        for j in range(4): x = u - hw + c + (j + .2) * (2 * (hw - c)) / 3.4; X.box(st, x - .22, x + .22, top + .1, top + .5, out - .3, out + .05)
    def oriels(X, us, u0, u1, foot=8.4):
        """Queen Street's middle: the two oriels, a loggia of three arches over each, and two dormers."""
        for a, b, u in ((u0, 0, us[0]), (0, u1, us[1])):
            hw = .5; X.box(grey, a, b, foot, 11.6, -.6, .12); run(X, gtrim, a, b, band(11.1, 11.4, .16, .24)); wall(X, st, a, b, 11.55, 16.3, [rows([u], .85, 11.75, 14.9)], 0, .6); light(X, u, .85, 11.75, 13.5, 14.9, 0, .34); ring(X, trim, u, 11.7, 13.5, 15.35, 1.22, .15, .16)
            T = Polygon([(u - 1.8, 14.9), (u + 1.8, 14.9), (u, 17.6)]); X.relief(trim, T.difference(Polygon([(u - 1.4, 15.02), (u + 1.4, 15.02), (u, 17.12)])).difference(pointed(u, 13, 13.5, 15.35, 1.22)), .22, -.05); X.relief(carve, Polygon(gon(u, 16.05, .32, 10)), .1, 0); X.box(carve, a, b, 16.28, 16.62, -.5, .08); run(X, trim, a, b, band(16.62, 16.82, .12, .24))
            wall(X, st, a, b, 16.6, 39.5, [rows([u - .75, u + .75], .5, 17.25, 19.6)], 0, .6); [light(X, u + e * .75, .5, 17.25, 18.9, 19.6, 0, .2) for e in (-1, 1)]; oriel(X, u)
            wall(X, st, a, b, 39.4, 43.9, [rows([u - 1.2, u, u + 1.2], .46, 40.45, 42.45)], 0, .6)
            for e in (-1, 0, 1): x = u + e * 1.2; light(X, x, .46, 40.45, 41.75, 42.45, 0, .16)
            for i in range(11): x = a + (i + .5) * (b - a) / 11; X.box(trim, x - .07, x + .07, 43.95, 44.4, -.2, .02)
            X.box(trim, a, b, 43.85, 43.98, -.35, .12); X.box(trim, a, b, 44.38, 44.6, -.35, .1); dormer(X, u - .9); dormer(X, u + .9)
        X.box(iron, -.07, .07, 16.9, 43.5, 0, .14)

    # ---- the body, the steep roofs with their iron crest, the rooms on top
    for q in ((-7.3, 11.3, S, 18.6), (W, -7.0, 7.2, 18.6)): F.block(render, q, 8.3, 44.9)
    for q, r in (((-7.3, 11.9, S, 19.1), (-5.5, 10.2, S + .2, 17.4)), ((W, -7.2, 7.3, 19.1), (W + .1, -5.4, 9.0, 17.4))): F.frustum(slate, q, r, 44.2, 49.2)
    for X, u0, u1 in ((F.wall(10.2, 0, 'E'), S + .3, 17.4), (F.wall(0, 17.4, 'N'), -10.2, -W - .2)):
        X.box(iron, u0, u1, 49.25, 49.3, -.05, .0); X.box(iron, u0, u1, 49.75, 49.8, -.05, 0); n = round((u1 - u0) / .62)
        for i in range(n): u = u0 + (i + .5) * (u1 - u0) / n; X.relief(iron, Polygon([(u - .05, 49.2), (u + .05, 49.2), (u + .05, 49.9), (u + .1, 50.0), (u, 50.25), (u - .1, 50.0), (u - .05, 49.9)]), 0, -.05)
    F.block(render, (-7.3, 5.8, -14.2, 5.0), 48.9, 52.6); F.block(dark, (-7.3, 2.8, 5.0, 11.0), 48.9, 52.8); F.block(render, (-1.2, 7.4, S, -14.3), 48.9, 55.0); F.block(render, (-7.3, -.8, -5.0, 5.1), 52.5, 55.0)

    # ---- Queen Street from the lane to the corner, Collins Street from the corner to its west end
    Q, D = F.wall(E, 0, 'E'), F.wall(0, N, 'N'); narrow(F.wall(12.15, 0, 'E'), -14.3, -10.3, -12.3); narrow(F.wall(12.15, 0, 'E'), 10.7, 14.2, 12.4)
    broad(Q, S + .5, -14.3, -16.75); broad(Q, -10.3, -5.1, -7.7); oriels(F.wall(12.45, 0, 'E'), (-2.55, 2.55), -5.1, 5.3); broad(Q, 5.3, 10.7, 8.05); broad(Q, 14.2, 18.9, 16.6)
    narrow(F.wall(0, 19.4, 'N'), -6.4, -3.6, -5.0, 9.8); narrow(F.wall(0, 19.4, 'N'), 3.3, 6.3, 4.8, 9.8); broad(D, -11.7, -6.4, -9.15, foot=9.8); broad(D, 6.3, -W, 9.0, foot=9.8)
    Q.box(st, S, S + .5, 8.3, 45.5, -.6, 0); [(X.box(st, a, b, 11.5, 44.5, -.9, -.05), X.box(grey, a, b, 8.3, 11.55, -.9, .0)) for X, a, b in ((Q, -14.35, -14.2), (Q, -10.4, -10.25), (Q, 10.6, 10.75), (Q, 14.15, 14.3), (D, -6.5, -6.35), (D, 6.2, 6.35))]
    # the door's bay: the portal, an oriel under a tall arch, and the highest gable
    u = -.2; u0, u1 = -3.6, 3.3; hs = (2.55, 2.25, 1.95, 1.65, 1.35)
    for a, b in ((u0, u - 2.55), (u + 2.55, u1)): D.box(st, a, b, 13.3, 18.6, -1.6, .35); D.box(grey, a, b, 9.5, 13.35, -1.6, .42)
    D.relief(st, rect(u - 2.56, 13.35, u + 2.56, 18.6).difference(pointed(u, 9, 13.4, 16.9, 2.55, 9)), .35, -.2)
    for i, h in enumerate(hs[:-1]):
        d = .3 - .36 * i; cr = 13.4 + (16.9 - 13.4) * h / 2.55; D.relief(carve if i == 1 else trim, pointed(u, 13.4, 13.4, cr, h, 9).difference(pointed(u, 13.0, 13.4, 13.4 + 3.5 * hs[i + 1] / 2.55, hs[i + 1], 9)), d - .18, d - .6)
        for e in (-1, 1): x = u + e * (h - .15); D.box(grey, x - .16, x + .16, 9.5, 11.3, d - .6, d - .05); D.box(dark, x - .11, x + .11, 11.3, 12.95, d - .5, d - .15); D.box(carve, x - .17, x + .17, 12.95, 13.42, d - .6, d - .08)
    ring(D, trim, u, 13, 13.4, 16.9, 2.55, .3, .5, .2); ring(D, carve, u, 13, 13.4, 17.25, 2.85, .24, .44, .2); D.relief(trim, Polygon([(u - 2.9, 16.4), (u - 2.9, 16.75), (u, 19.0), (u + 2.9, 16.75), (u + 2.9, 16.4), (u, 18.6)]), .55, .2); D.relief(trim, Polygon([(u - .12, 18.8), (u + .12, 18.8), (u + .3, 19.15), (u, 19.6), (u - .3, 19.15)]), .5, .3)
    D.box(glass, u - 1.35, u + 1.35, 9.5, 15.4, -2.0, -1.45); D.box(door, u - 1.35, u + 1.35, 13.1, 13.5, -1.5, -1.38); [D.box(frm, x - .06, x + .06, 9.5, 15.0, -1.5, -1.36) for x in (u - 1.28, u, u + 1.28)]; [D.box(gtrim, u - 1.5, u + 1.5, 9.6, 10.95 - .22 * i, -1.4, -.9 + .32 * i) for i in range(6)]
    D.box(st, u0, u1, 18.5, 22.0, -.6, .1); D.box(carve, u0, u1, 21.9, 22.3, -.5, .16); run(D, trim, u0, u1, band(22.3, 22.5, .2, .34)); h = 2.35
    for a, b in ((u0, u - h), (u + h, u1)): D.box(st, a, b, 22.4, 36.3, -1.0, .1)
    D.relief(st, rect(u - h - .01, 32.9, u + h + .01, 36.3).difference(pointed(u, 26, 32.9, 36.0, h, 9)), .1, -1.0); ring(D, trim, u, 26, 32.9, 36.0, h, .32, .24, -.4); D.box(st, u - h, u + h, 22.4, 31.5, -1.1, -.7); wall(D, st, u - h, u + h, 31.4, 34.0, [([u - .8, u + .8], 31.9, 33.6, .5)], -.7, .4); square(D, (u - .8, u + .8), .5, 31.9, 33.6, -.7); D.relief(diaper, pointed(u, 33.95, 34.0, 36.0, h), -.68, -1.05)
    oriel(D.moved(d=-.55), u, 2.0, .95, 20.9, ((22.2, 25.5), (26.8, 30.0)), 31.0)
    wall(D, st, u0, u1, 36.25, 40.1, [([u - 1.1, u + 1.1], 36.7, 38.6, .55)], .1, .7); square(D, (u - 1.1, u + 1.1), .55, 36.7, 38.6, .1); run(D, trim, u0, u1, band(36.2, 36.42, .14, .26)); D.box(corb, u0, u1, 39.3, 39.9, -.5, .3); run(D, trim, u0, u1, band(39.9, 40.25, .36, .5)); a = 2.1
    for q in ((u0, u - a), (u + a, u1)): D.box(st, *q, 40.1, 45.6, -.9, .12)
    A = pointed(u, 39, 43.6, 48.0, a, 9); D.relief(st, rect(u - a - .01, 43.6, u + a + .01, 45.62).difference(A), .12, -.9); D.relief(st, Polygon([(u0, 45.6), (u1, 45.6), (u + .12, 49.85), (u - .12, 49.85)]).difference(A).buffer(0), .12, -.9); ring(D, trim, u, 40, 43.6, 48.0, a, .32, .26, -.5)
    wall(D, st, u - a, u + a, 40.1, 43.8, [([u - 1.0, u, u + 1.0], 40.5, 42.9, .4)], -.55, .35); square(D, (u - 1.0, u, u + 1.0), .4, 40.5, 42.9, -.55); D.relief(st, pointed(u, 43.75, 43.8, 48.0, a), -.55, -.9); [D.relief(dark, pointed(u + x, 43.9, 45.0, 45.9 + (x == 0) * .5, .3), -.52, -.6) for x in (-.75, 0, .75)]
    for e, q in ((-1, u0), (1, u1)):
        D.relief(trim, Polygon([(q, 45.5), (q, 45.85), (u, 50.15), (u, 49.8)][::-e]), .28, -1.0); x = q - e * .3; D.box(trim, x - .28, x + .28, 36.4, 46.6, -.5, .3)                                                                     # its pinnacles
        R = lambda r, z, n=8: [D.P(x + r * math.cos(t), z, -.1 + r * math.sin(t)) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]; loft(trim, [R(.42, 46.5), R(.42, 46.8)]); loft(trim, [R(.3, 46.7), R(.3, 47.6), R(.4, 47.75), R(.3, 47.9), R(.03, 49.6)])
    loft(slate, [[D.P(x, z, y) for x, z in ((u0, 45.4), (u1, 45.4), (u, 49.8))] for y in (-5.0, -.85)]); D.box(trim, u - .08, u + .08, 50.0, 50.6, -.5, -.34); D.relief(trim, Polygon(gon(u, 50.7, .2, 8)), -.32, -.52)

    # ---- the corner: a round shaft below, an eight-sided turret hung with shafts above, its crown and its spire
    T = lambda m, prof, n=8, b=TB, a=TA: K.ring(b, a, prof, m, n)
    F.block(st, (10.8, 12.3, 18.0, 19.5), 8.3, 46.0); T(grey, [(1.2, 8.3), (1.2, 11.1)], 20); T(gtrim, [(1.3, 11.1), (1.34, 11.35), (1.14, 11.6)], 20); T(trim, [(1.08, 11.55), (1.08, 21.9)], 20)
    for z in (16.3, 21.9): T(carve, [(1.16, z), (1.2, z + .34)], 20); T(trim, [(1.26, z + .34), (1.42, z + .52), (1.1, z + .7)], 20)
    T(trim, [(1.05, 22.4), (1.05, 26.4)], 16); T(st, [(1.12, 26.3), (1.12, 46.8)]); T(trim, [(1.28, 26.35), (1.34, 26.6), (1.14, 26.8)]); T(corb, [(1.24, 38.7), (1.3, 39.3)]); T(trim, [(1.36, 39.28), (1.5, 39.55), (1.16, 39.8)]); T(carve, [(1.18, 44.9), (1.18, 45.65)]); T(trim, [(1.2, 44.75), (1.26, 44.9)]); T(trim, [(1.2, 45.65), (1.26, 45.8)]); T(trim, [(1.16, 46.6), (1.4, 46.8), (1.4, 46.98), (1.1, 47.15)])
    X = F.wall(TB, TA, 45)                                                                                                            # the cluster on its outer face, a canopied niche on grey shafts
    for u, lo, hi, m in ((0, 24.1, 25.6, dark), (-.75, 24.2, 25.5, dark), (.75, 24.2, 25.5, dark), (0, 26.9, 37.0, trim), (-.62, 27.2, 31.0, trim), (.62, 27.2, 31.0, trim)):
        r = .2 if u == 0 else .1; R = lambda q, z, n=8: [X.P(u + q * math.cos(t), z, 1.1 + q * math.sin(t)) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]; loft(m, [R(r, lo), R(r, hi)]); loft(carve, [R(r, hi - .02), R(r * 1.8, hi + .3), R(r * 1.8, hi + .5)]); loft(carve, [R(.03, lo - 1.0 if m is dark else lo - .5), R(r * 1.6, lo - .3), R(r * 1.6, lo + .02)])
    loft(trim, [[X.P(x, 31.4, y) for x, y in ((-.8, .8), (.8, .8), (.8, 1.35), (-.8, 1.35))], [X.P(x, 32.6, y) for x, y in ((-.03, .8), (.03, .8), (.03, 1.25), (-.03, 1.25))]]); T(carve, [(1.16, 37.3), (1.3, 38.0), (1.2, 38.2)])
    for s in (0, 45, 90):
        for z0, z1 in ((35.2, 36.9), (41.6, 43.6)): F.wall(TB, TA, s).moved(d=1.05).box(dark, -.11, .11, z0, z1, -.05, .012 + (1.12 * math.cos(math.pi / 8) - 1.05) + .02)
    T(st, [(1.0, 26.3), (1.0, 47.05)], 4); T(dark, [(.6, 47.0), (.6, 49.8)], 4); T(trim, [(.6, 49.7), (.08, 52.4)], 4)                                    # four-sided cores, which hold the spire's shape from far off
    for i in range(8):                                                                                                                 # the open crown: eight little columns under gablets
        t = math.radians(45 * i + 22.5); b, a = TB + .86 * math.cos(t), TA + .86 * math.sin(t); T(trim, [(.17, 47.1), (.17, 47.3), (.09, 47.4), (.09, 48.55), (.2, 48.8), (.2, 49.0)], 6, b, a); Y = F.wall(TB, TA, 45 * i).moved(d=.86); Y.relief(trim, Polygon([(-.4, 48.95), (.4, 48.95), (.4, 49.7), (0, 50.65), (-.4, 49.7)]).difference(pointed(0, 48.3, 49.0, 49.5, .26)), .08, -.14); T(carve, [(.05, 49.7), (.14, 49.9), (.03, 50.6)], 5, TB + .98 * math.cos(t), TA + .98 * math.sin(t))
    T(trim, [(.84, 49.6), (.84, 50.0), (.7, 50.4), (.09, 52.7)]); T(diaper, [(.62, 50.72), (.48, 51.3)]); T(trim, [(.12, 52.55), (.28, 52.8), (.1, 52.95), (.24, 53.2), (.05, 53.5)], 8)
    return p.models('Goode House')
