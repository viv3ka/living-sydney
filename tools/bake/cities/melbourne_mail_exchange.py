"""The former Melbourne Mail Exchange, 672 to 696 Bourke Street, on the corner of Spencer Street (J. S. Murdoch for the Commonwealth, 1917): hand-built as painted pieces
(cities/painted.py).

A great box of red brick and yellow stone, built to sort the country's mail beside Spencer Street Station. A plain storey on a bluestone base carries giant Ionic columns,
standing in pairs before tall windows of dark green iron; at each end a pavilion of banded brick has one slot of a window three storeys high over a balcony with the King's cypher. Over the
cornice come an attic and a second one set back. The name runs in letters along the ledge the columns stand on.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls, each column's place on both streets, the cornice, the attics, the rooms on the roof.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 811370: the plan.
  Wikimedia Commons, for measurement only. Both cameras were solved from the survey.
    "Melbourne Mail Exchange view from Spencer Street.jpg" (CC BY-SA 4.0), square on: every level and the ironwork of the windows.
    "AUS Melbourne, Central Business District, Spencer Street 009.jpg" (CC BY-SA 4.0): the corner, both doors, Bourke Street.

How sure. Measured to about 0.25 m: Spencer Street, and the columns of Bourke Street. The photograph put the ledge and cornice 1 m too high, and all levels are set to the survey (`levelled`). Likely: Bourke Street's eastern end, which a tree hides, drawn as its western. A guess: the north and east walls, drawn plain. Left out: the later annexe to the
north (a structure of its own), signs, the mast, wires. The balconies' cypher is drawn as a plain C in a ring, since no photograph here resolves it.
"""
import math
from shapely.geometry import LineString, Polygon, box as rect
from cities.corner_parts import LETTERS, Kit, band, frame, levelled, run, scroll, tier, wall, words
from cities.painted import Paint, ENGLISHBRICK, ASHLAR, FLUTED, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, stroke

AT = (144.953594, -37.816653); AXIS = 340.2                            # +a up Spencer Street, whose front faces -b; Bourke Street's faces -a
W, S, N, E = -29.75, -20.75, 21.4, 27.5
GROUND = 9.8


def mail_exchange():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F)
    br, band_, st, trim, fl, cap = p('#9c6253', ENGLISHBRICK), p('#8f5748', DARK), p('#c2ae88', ASHLAR), p('#c6b28d', DARK), p('#c4b08a', FLUTED), p('#af9c78', DARK)
    blue, bdark, iron, glass, roof, door, ochre, green = p('#66656a', ASHLAR), p('#5a595e', DARK), p('#56666a', DARK), p('#39464f', GLASS), p('#87857f', DARK), p('#4c3526', DARK), p('#bfa570', DARK), p('#4a5a58', DARK)

    def column(X, u, d, r=.56):
        """A giant fluted Ionic column."""
        R = lambda q, z, n=16: [X.P(u + q * math.cos(t), z, d + q * math.sin(t)) for t in ((i + .5) * 2 * math.pi / n for i in range(n))]
        X.box(trim, u - r * 1.35, u + r * 1.35, 21.2, 21.5, d - r * 1.35, d + r * 1.35); loft(trim, [R(r * 1.3, 21.5), R(r * 1.33, 21.62), R(r * 1.12, 21.75), R(r * 1.18, 21.9), R(r * 1.02, 22.0)]); loft(fl, [R(r, 21.98), R(r * .98, 25.0), R(r * .86, 31.5)]); loft(cap, [R(r * .9, 31.45), R(r * .95, 31.6), R(r * 1.1, 31.85)])
        for e in (-1, 1): scroll(X, trim, u + e * r * 1.05, 31.68, .32, d + r * 1.0, d - r * 1.0)
        X.box(trim, u - r * 1.25, u + r * 1.25, 31.88, 32.0, d - r, d + r); X.box(trim, u - r * 1.4, u + r * 1.4, 32.0, 32.22, d - r * 1.15, d + r * 1.15)
    def great(X, u):
        """The iron window between two columns, three storeys of it."""
        d = -1.75; h = 1.95; X.box(glass, u - h, u + h, 21.3, 31.85, d - .5, d)
        for a, b in ((-h, -h + .14), (-h + .55, -h + .68), (h - .68, h - .55), (h - .14, h)): X.box(iron, u + a, u + b, 21.3, 31.85, d - .1, d + .16)
        for z0, z1 in ((24.75, 26.2), (28.85, 29.95)): X.box(iron, u - h, u + h, z0, z1, d - .1, d + .12); X.box(green, u - h, u + h, z1 - .12, z1 + .04, d, d + .34); X.box(green, u - h + .6, u + h - .6, z0 + .1, z0 + .2, d, d + .2)
        for i in range(3):
            x = u - .85 + .85 * i; X.relief(green, rect(x - .38, 25.15, x + .38, 25.85).difference(rect(x - .31, 25.22, x + .31, 25.78)), d + .2, d + .05); [X.relief(green, stroke((x - .3, 25.24 if q else 25.76), (x + .3, 25.76 if q else 25.24), .05), d + .17, d + .05) for q in (0, 1)]; X.relief(green, Polygon(gon(x, 29.4, .2, 10)), d + .2, d + .05)
        for i in range(1, 4): x = u - h + .62 + (2 * h - 1.24) * i / 4; X.box(iron, x - .05, x + .05, 21.3, 31.85, d - .1, d + .1)
        for z in (22.2, 23.05, 23.9, 27.2, 28.05, 30.6, 31.2): X.box(iron, u - h, u + h, z - .03, z + .03, d - .1, d + .07)
        for i in range(8): x = u - h + .7 + (2 * h - 1.4) * i / 7; X.box(green, x - .015, x + .015, 26.25, 26.8, d + .24, d + .28)
        X.box(green, u - h + .6, u + h - .6, 26.78, 26.84, d + .22, d + .3)
    def front(X, u0, p0, p1, u1, cols, bays, sign, doors):
        """A street front: pavilions from u0 to p0 and p1 to u1, columns and bays between."""
        D = -1.8                                                                                                                       # the wall behind the columns
        X.box(blue, u0, u1, GROUND - 1, 14.05, -.7, .14); X.box(bdark, u0, u1, 13.9, 14.12, -.3, .2); cuts = [p0] + [(a + b) / 2 for a, b in zip(bays, bays[1:])] + [p1]
        for u, a, b in zip(bays, cuts, cuts[1:]):                                                                                     # the plain storey's wide windows, in yellow frames
            wall(X, br, a, b, 14.05, 20.0, [([u], 14.1, 19.55, 2.2)], 0, .7); X.box(ochre, u - 2.2, u + 2.2, 14.1, 15.75, -.9, -.35); X.box(trim, u - 2.2, u + 2.2, 15.62, 15.82, -.8, -.2); [X.relief(trim, Polygon(gon(u + e * .9, 14.85, .24, 12)), -.28, -.5) for e in (-1, 1)]
            for e in (-1, 1): X.box(ochre, *sorted((u + e * 1.98, u + e * 2.2)), 15.7, 19.55, -.9, -.2)
            X.box(ochre, u - 2.2, u + 2.2, 19.3, 19.55, -.9, -.2); X.box(glass, u - 1.98, u + 1.98, 15.8, 19.3, -1.0, -.75); frame(X, green, u - 1.98, u + 1.98, 15.8, 19.3, -.72, 4, 18.3, .12); [X.box(green, u - 1.9, u + 1.9, z - .02, z + .02, -.8, -.68) for z in (16.45, 17.1, 17.75, 18.8)]
            X.box(bdark, u - 1.9, u + 1.9, 11.2, 13.6, 0, .17); [X.box(green, u - 1.8 + .36 * i, u - 1.74 + .36 * i, 11.25, 13.55, .1, .22) for i in range(11)]
            wall(X, br, a, b, 21.0, 32.3, [([u], 21.3, 31.9, 1.97)], D + .05, .8); great(X, u); X.relief(band_, rect(u - 2.25, 21.3, u + 2.25, 32.1).difference(rect(u - 1.97, 21.2, u + 1.97, 31.88)), D + .14, D)
        for c in [(a + b) / 2 for a, b in zip(bays, bays[1:])]: X.relief(br, rect(c - 1.35, 15.2, c + 1.35, 19.6).difference(rect(c - 1.05, 15.5, c + 1.05, 19.3)), .1, -.1)
        X.box(st, u0, u1, 19.95, 21.15, -2.2, .2); run(X, trim, u0, u1, band(19.9, 20.1, .26, .34), 1, 1); run(X, trim, u0, u1, band(20.98, 21.25, .3, .42, -2.2), 1, 1)
        for u in cols: column(X, u, -.35); X.box(trim, u - .42, u + .42, 19.75, 20.45, .2, .5)
        n = len(sign); [words(X, cap, c, p0 + 1.0 + (p1 - p0 - 2) * (i + .5) / n, 20.5, .36, .2, .27, .03) for i, c in enumerate(sign) if c != ' ']
        # the entablature over the columns, and the pavilions' own
        X.box(st, p0 - .1, p1 + .1, 32.2, 34.0, -2.2, .1); run(X, trim, p0, p1, band(32.55, 32.7, .14, .2)); run(X, trim, p0, p1, band(32.85, 33.0, .18, .28)); [X.relief(trim, Polygon(gon(u, 33.45, .26, 12)), .17, 0) for u in cols]
        for a, b, e in ((u0, p0, -1), (p1, u1, 1)):
            m = (a + b) / 2 + e * .1; wall(X, br, a, b, 14.05, 20.0, [], 0, .7); wall(X, br, a, b, 21.15, 32.3, [([m], 22.0, 31.0, .74)], -.05, .8)
            X.box(glass, m - .8, m + .8, 22.0, 31.05, -.9, -.5); frame(X, green, m - .74, m + .74, 22.0, 31.0, -.45, 1, None, .07)
            for i in range(6): z = 22.1 + i * 1.5; X.box(green, m - .7, m + .7, z + 1.4, z + 1.5, -.55, -.42); X.relief(green, stroke((m - .68, z), (m + .68, z + 1.4), .05), -.44, -.55); X.relief(green, stroke((m - .68, z + 1.4), (m + .68, z), .05), -.455, -.56)
            for o, d in ((.28, .1), (.56, .02)): X.relief(band_ if o < .5 else br, Polygon([(m - .74 - o, 22.0), (m - .74, 22.0), (m - .74, 31.0), (m + .74, 31.0), (m + .74, 22.0), (m + .74 + o, 22.0), (m + .74 + o, 31.0 + o), (m - .74 - o, 31.0 + o)]), d + .05, -.2)
            for i in range(12):                                                                                                       # the bands of brick, each standing a little out
                z = 21.35 + i * .9
                for q in ((a, m - 1.75), (m + 1.75, b)): X.box(br, q[0] - (.07 if q[0] == u0 else 0), q[1] + (.07 if q[1] == u1 else 0), z, z + .74, -.2, .07)
            X.box(trim, m - 2.35, m + 2.35, 21.0, 21.3, 0, .95); [X.box(trim, m + x - .3, m + x + .3, 20.45, 21.05, 0, .75) for x in (-1.5, 1.5)]; [(X.box(trim, m + x - .42, m + x + .42, 21.25, 22.35, .05, .9), X.box(trim, m + x - .34, m + x + .34, 22.35, 22.55, .1, .82)) for x in (-1.65, 1.65)]
            for z in (21.45, 22.25): X.box(green, m - 1.25, m + 1.25, z, z + .05, .68, .74)
            for i in range(13): x = m - 1.2 + i * .2; X.box(green, x - .015, x + .015, 21.3, 22.28, .69, .73)
            X.relief(green, Polygon(gon(m, 21.88, .32, 14)).difference(Polygon(gon(m, 21.88, .25, 14))), .8, .7); words(X, green, 'C', m, 21.73, .3, .7, .78, .03)
            X.box(st, a - (.0 if e > 0 else .18), b + (.18 if e > 0 else 0), 32.25, 34.05, -.6, .18); run(X, trim, a, b, band(32.55, 32.72, .22, .3), e < 0, e > 0); run(X, trim, a, b, band(33.0, 33.2, .24, .36), e < 0, e > 0)
            # the attic over the pavilion
            wall(X, br, a, b, 35.0, 38.3, [([m], 36.1, 37.5, .78)], -.15, .7); X.box(glass, m - .78, m + .78, 36.1, 37.5, -.95, -.55); frame(X, green, m - .78, m + .78, 36.1, 37.5, -.52, 1, None, .07); [X.relief(green, stroke((m - .7, 36.2 if q else 37.4), (m + .7, 37.4 if q else 36.2), .05), -.48 - .01 * q, -.6) for q in (0, 1)]; X.relief(band_, rect(m - 1.05, 35.8, m + 1.05, 37.8).difference(rect(m - .78, 35.8, m + .78, 37.5)), -.02, -.3)
            for i in range(4):
                for q in ((a, m - 1.35), (m + 1.35, b)): X.box(br, *q, 35.15 + i * .8, 35.8 + i * .8, -.3, -.07)
            X.box(trim, a - (.1 if e < 0 else 0), b + (.1 if e > 0 else 0), 38.2, 38.95, -.8, .0); X.box(trim, a - (.16 if e < 0 else 0), b + (.16 if e > 0 else 0), 38.78, 39.0, -.85, .08)
        for a, b, d, e0, e1 in ((u0, p0, .18, 1, 0), (p1, u1, .18, 0, 1), (p0, p1, .1, 0, 0)):                                                     # the cornice on its brackets
            run(X, trim, a, b, band(33.95, 34.15, d + .1, d + .2), e0, e1); run(X, trim, a, b, band(34.5, 34.75, d + .72), e0, e1); run(X, cap, a, b, band(34.75, 35.1, d + .74, d + .92), e0, e1); n = round((b - a) / .78)
            for i in range(n): u = a + (i + .5) * (b - a) / n; X.box(trim, u - .17, u + .17, 34.15, 34.52, d - .1, d + .6)
        mids = [p0] + [(a + b) / 2 for a, b in zip(bays, bays[1:])] + [p1]                                                              # the middle's attic, with windows by threes
        for u, a, b in zip(bays, mids, mids[1:]): wall(X, br, a, b, 35.0, 37.6, [([u - 1.55, u, u + 1.55], 35.95, 37.05, .52)], -.75, .6); [(X.box(glass, u + x - .52, u + x + .52, 35.95, 37.05, -1.45, -1.05), frame(X, green, u + x - .52, u + x + .52, 35.95, 37.05, -1.03, 2, None, .05)) for x in (-1.55, 0, 1.55)]; X.relief(band_, rect(u - 2.35, 35.7, u + 2.35, 37.35).difference(rect(u - 2.12, 35.7, u + 2.12, 37.12)), -.66, -.8)
        X.box(trim, p0, p1, 37.55, 38.4, -1.3, -.65); X.box(trim, p0, p1, 38.25, 38.45, -1.3, -.58); [X.box(trim, c - 1.3, c + 1.3, 37.5, 38.5, -1.2, -.5) for c in mids[1:-1]]
        Y = X.moved(d=-2.05); a, b = u0 + 2.0, u1 - 1.9                                                                                 # the second attic, set back
        wall(Y, br, a, b, 38.3, 41.6, [(bays, 39.05, 39.6, .72)], 0, .5); [(Y.box(glass, u - .72, u + .72, 39.05, 39.6, -.7, -.3), Y.relief(trim, rect(u - 1.0, 38.8, u + 1.0, 39.9).difference(rect(u - .72, 39.05, u + .72, 39.6)), .1, -.1)) for u in bays]
        for i in range(3): z = 39.3 + i * .78; lo = [a] + [u + 1.15 for u in bays] if z < 39.9 else [a]; hi = [u - 1.15 for u in bays] + [b] if z < 39.9 else [b]; [Y.box(br, x, y, z, z + .62, -.1, .07) for x, y in zip(lo, hi)]
        Y.box(trim, a - .1, b + .1, 41.5, 42.2, -.6, .12); Y.box(trim, a - .2, b + .2, 42.05, 42.35, -.7, .22)
        for e, u in doors:                                                                                                             # the door, in a frame of rusticated bluestone
            [X.box(blue, *sorted((u + s * 1.35, u + s * 2.25)), GROUND - 1, 17.55, -.6, .36) for s in (-1, 1)]
            for i in range(8): [X.box(bdark, *sorted((u + s * 1.32, u + s * 2.32)), 11.9 + .7 * i, 12.45 + .7 * i, .2, .44) for s in (-1, 1)]
            X.box(blue, u - 2.3, u + 2.3, 16.5, 17.6, -.6, .38); X.box(bdark, u - 2.75, u + 2.75, 17.6, 17.85, -.1, .78); X.box(bdark, u - 2.9, u + 2.9, 17.85, 18.05, -.1, .95); X.box(blue, u - 2.1, u + 2.1, 18.0, 18.4, -.1, .45); X.box(blue, u - 1.6, u + 1.6, 18.4, 18.75, -.1, .36)
            X.box(trim, u - 1.35, u + 1.35, 14.95, 16.5, -.7, .24); X.box(trim, u - 1.4, u + 1.4, 14.8, 15.05, -.7, .32); X.box(door, u - 1.3, u + 1.3, GROUND - 1, 14.85, -.9, .2); [X.box(glass, u + x - .46, u + x + .46, 12.0, 14.5, -.6, .25) for x in (-.62, .62)]; X.box(bdark, u - .04, u + .04, GROUND - 1, 14.8, -.5, .29)
            for i in range(3): X.box(bdark, u - 1.34, u + 1.34, GROUND - 1, 10.95 - i * .16, -.4, .45 + .3 * i)
    SW, BS = F.wall(W, 0, 'W'), F.wall(0, S, 'S')                                                                                        # u is -a on Spencer Street, +b on Bourke Street
    front(SW, -N, -12.35, 12.2, -S, [-11.35, -4.95, -3.2, 2.95, 4.7, 10.95], [-8.15, -.13, 7.85], 'MAIL EXCHANGE', [(1, 16.5)])
    front(BS, W, -20.3, 18.9, E, [-19.35, -13.7, -11.95, -5.6, -3.85, 2.5, 4.25, 10.6, 12.35, 18.0], [-16.55, -8.8, -.7, 7.45, 15.2], 'MAIL EXCHANGE', [(1, -25.2), (1, 23.3)])
    u = -17.0; SW.relief(blue, rect(u - 1.35, 16.4, u + 1.35, 18.95).difference(rect(u - .75, 16.95, u + .75, 18.35)), .12, -.3); SW.box(glass, u - .74, u + .74, 16.96, 18.34, -.7, .04); [SW.box(green, u + x - .025, u + x + .025, 16.96, 18.34, -.1, .07) for x in (-.37, 0, .37)]                 # the small window and door at the north end
    SW.box(blue, u - 1.5, u + 1.5, GROUND - 1, 15.6, -.3, .28); SW.box(bdark, u - 1.8, u + 1.8, 15.6, 15.95, -.1, .55); SW.box(door, u - .8, u + .8, GROUND - 1, 14.3, -.2, .32)

    # ---- the body and the roof
    F.block(br, (-27.3, 26.9, -18.3, 21.2), GROUND - 1, 35.6); F.block(br, (-27.3, 25.4, -18.3, 20.9), 35.5, 41.4); F.block(roof, (-29.2, 27.0, -20.2, 21.0), 38.1, 38.3); F.block(roof, (-27.0, 25.2, -18.0, 20.8), 41.3, 41.7)
    for q, z in (((-24.2, -15.3, 12.4, 20.2), 44.5), ((19.0, 27.3, -12.8, -6.6), 46.5), ((-25.2, -16.9, -13.0, -8.7), 43.9), ((14.6, 19.0, 6.9, 9.8), 43.4)): F.block(br, q, 41.5, z); F.block(roof, (q[0] - .1, q[1] + .1, q[2] - .1, q[3] + .1), z, z + .15)
    X = F.wall(0, N, 'N'); X.box(br, -E, 29.5, GROUND - 1, 38.2, -.5, -.02); X.box(trim, -E, 29.5, 38.2, 38.9, -.6, .04); Y = F.wall(E, 0, 'E'); Y.box(br, S + .1, N, GROUND - 1, 38.2, -.5, -.02); Y.box(trim, S + .1, N, 38.2, 38.9, -.6, .04)
    return levelled(p.models('Former Melbourne Mail Exchange'), (0, 12, 14.1, 21.25, 34.1, 35.1, 38.45, 39.0, 42.35, 60), (0, 12, 13.7, 20.15, 33.4, 34.45, 38.2, 38.8, 42.3, 60))           # the photograph's levels set to the survey's ledge and cornices
