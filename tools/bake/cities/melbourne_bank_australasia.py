"""The Bank of Australasia, 394 Collins Street, on the corner of Queen Street, now a hotel (Reed and Barnes, 1876; three storeys added in 1929 by A. & K. Henderson): hand-built as painted
pieces (cities/painted.py).

A palace of pale stone on a bluestone plinth. The old banking floor has round-headed windows between channelled piers, under a Doric frieze of discs and bars;
over it come a plain order with tall windows, a Corinthian one with pedimented windows, a low attic behind a balustrade, and a second attic set back behind another.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls, each cornice's reach and level, the setbacks, the glazed rooms on the roof.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 811756: the plan.
  Wikimedia Commons, for measurement only.
    "Bank of Australasia Collins Street.jpg" (CC BY-SA 4.0): the whole from the crossing; its camera was solved from the survey, with the cornices on both streets, and gives every level and bay.
    "The Verticality of the Bank.JPG" (CC BY-SA 3.0): the door and the piers' section. "Bank of Australasia, 1890s" (public domain): the two storeys of 1876.
  Architects and dates as commonly given, not checked against the heritage register.

How sure. Measured to about 0.25 m: both fronts as far as trees allow. Likely: the far bays of Queen Street, set out at the spacing of the near ones, which fits. A guess: the walls that face the lane,
drawn plain. Left out: the iron rails before the windows, signs, lights.

Not yet drawn: the bank as it stood from 1876 to 1929, two storeys high under its own balustrade.
"""
import math
from shapely.geometry import Polygon, box as rect
from cities.corner_parts import SQ, Kit, balusters, band, frame, run, tier, wall, words
from cities.painted import Paint, CHANNELLED, ASHLAR, DENTILS, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_gpo import arch, rim
from cities.melbourne_manchester_unity import loft

AT = (144.961154, -37.816737); AXIS = 340.2                            # +a up Queen Street, whose front faces +b; Collins Street's faces -a
E, S, W, N = 12.72, -17.6, -11.7, 17.2
WIN_S = [9.5 - 4.28 * i for i in range(5)]; WIN_E = [-15.05 + 4.3 * i for i in range(8)]                # the windows' middles
PIER_S = [11.9] + [7.36 - 4.28 * i for i in range(4)] + [-10.5]; PIER_E = [-16.9] + [-12.9 + 4.3 * i for i in range(7)] + [16.5]


def bank_of_australasia():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); K = Kit(F)
    st, ash, rust, teeth, trim, cap = p('#c9bda3', DARK), p('#c5b99f', ASHLAR), p('#c9bda3', CHANNELLED), p('#c9bda3', DENTILS), p('#cfc4ac', DARK), p('#a1947c', DARK)
    blue, glass, frm, door, render, roof, steel, pane = p('#6b6864', DARK), p('#3d4447', GLASS), p('#463631', DARK), p('#3b2c27', DARK), p('#b5ad9d', DARK), p('#8a8883', DARK), p('#565b60', DARK), p('#5f7077', GLASS)

    def sash(X, u, hw, z0, z1, d=-.35, transom=None):
        X.box(glass, u - hw, u + hw, z0, z1, d - .4, d); frame(X, frm, u - hw, u + hw, z0, z1, d, 1, transom, .09); m = (z0 + (transom or z1)) / 2; X.box(frm, u - hw + .09, u + hw - .09, m - .03, m + .03, d - .1, d + .05)
    def corinthian(X, u, hw, z0, z1, d):
        """A pilaster's leafy cap."""
        h = z1 - z0; X.box(cap, u - hw, u + hw, z0, z1, -.3, d + .03)
        for lo, hi, o in ((0, .42, .07), (.34, .76, .13)): n = 4; X.relief(cap, Polygon([(u - hw - o * .5, z0 + h * lo), (u + hw + o * .5, z0 + h * lo)] + [(u + hw + o * .5 - (2 * hw + o) * (i + g) / n, z0 + h * (hi - (0 if g == .5 else .14))) for i in range(n) for g in (.06, .5, .94)]), d + o, -.1)
        for e in (-1, 1): X.relief(cap, Polygon(gon(u + e * (hw + .03), z0 + h * .8, h * .14, 8)), d + .17, d - .2)
        X.box(cap, u - hw - .14, u + hw + .14, z1 - .1, z1, -.3, d + .18)
    def front(X, u0, u1, wins, piers, ends, mid=()):
        """A street front. ends: which ends turn a corner; mid: the piers that stand a little forward."""
        e0, e1 = ends; n = len(piers); off = lambda u: .2 if any(abs(u - m) < .1 for m in mid) else 0
        # the banking floor
        X.box(blue, u0, u1, 9.5, 13.05, -.6, .42); X.box(st, u0, u1, 13.05, 14.45, -.6, .2); run(X, trim, u0, u1, band(13.05, 13.3, .36, .28), e0, e1); run(X, trim, u0, u1, band(14.42, 14.62, .26, .34), e0, e1)
        for u in piers: X.box(st, u - .88, u + .88, 13.1, 14.45, -.3, .42 + off(u)); X.relief(trim, rect(u - .62, 13.5, u + .62, 14.22).difference(rect(u - .54, 13.58, u + .54, 14.14)), .47 + off(u), .3); X.box(trim, u - .94, u + .94, 14.42, 14.64, -.3, .5 + off(u))
        wall(X, rust, u0, u1, 14.6, 20.3, [(wins, 14.72, 18.95, .68)])
        for u in wins:
            X.relief(st, rect(u - .7, 18.05, u + .7, 18.97).difference(arch(u, 14, 18.1, .66, 13)), 0, -.5); X.box(glass, u - .68, u + .68, 14.72, 18.9, -.8, -.4); frame(X, frm, u - .68, u + .68, 14.72, 18.1, -.4, 1, None, .09); X.box(frm, u - .035, u + .035, 14.8, 18.72, -.5, -.36); X.relief(st, rim(u, 18.1, .68, 1.0, 13), .09, -.1); X.relief(trim, Polygon([(u - .13, 18.72), (u + .13, 18.72), (u + .24, 20.0), (u - .24, 20.0)]), .24, -.1)
        for u in piers:
            d = .34 + off(u); X.box(rust, u - .58, u + .58, 14.95, 19.85, -.3, d); X.box(st, u - .8, u + .8, 14.95, 20.0, -.3, d - .2); X.box(trim, u - .66, u + .66, 14.62, 14.97, -.3, d + .08); X.box(trim, u - .66, u + .66, 19.85, 20.05, -.3, d + .1); X.box(trim, u - .72, u + .72, 20.05, 20.3, -.3, d + .16)
        X.box(st, u0 - .1 * e0, u1 + .1 * e1, 20.28, 21.0, -.5, .36)                                                                      # the Doric frieze, discs and bars by turns
        m = round((u1 - u0) / 1.43); s = (u1 - u0) / m
        for i in range(m):
            u = u0 + (i + .5) * s
            X.relief(trim, Polygon(gon(u - s / 4, 20.63, .2, 10)).difference(Polygon(gon(u - s / 4, 20.63, .1, 8))), .45, .3)
            for k in (-.14, 0, .14): X.box(trim, u + s / 4 + k - .05, u + s / 4 + k + .05, 20.4, 20.88, .3, .45)
            X.box(trim, u + s / 4 - .3, u + s / 4 + .3, 21.03, 21.2, .3, .95)
        for pr in (band(20.28, 20.4, .42), band(20.94, 21.05, .44), band(21.2, 21.45, 1.05), band(21.45, 21.75, 1.08, 1.25)): run(X, trim, u0, u1, pr, e0, e1)
        # the plain order
        X.box(st, u0, u1, 21.7, 22.5, -.5, .1); wall(X, ash, u0, u1, 22.4, 27.7, [(wins, 22.72, 26.42, .74)])
        for u in wins:
            sash(X, u, .74, 22.72, 26.42, transom=25.45); X.box(steel, u - .72, u + .72, 22.0, 22.3, .02, .14)
            for e in (-1, 1): X.box(trim, *sorted((u + e * .78, u + e * 1.05)), 22.5, 26.5, -.1, .1)
            X.box(trim, u - 1.05, u + 1.05, 26.42, 26.72, -.1, .12); X.box(trim, u - 1.15, u + 1.15, 22.48, 22.7, -.3, .22)
        for u in piers:
            d = .22 + off(u); X.box(st, u - .72, u + .72, 21.72, 22.62, -.3, d + .12); X.relief(trim, rect(u - .5, 21.95, u + .5, 22.45).difference(rect(u - .43, 22.02, u + .43, 22.38)), d + .16, d); X.box(st, u - .5, u + .5, 22.6, 27.1, -.3, d); X.box(st, u - .68, u + .68, 22.6, 27.4, -.3, d - .12)
            tier(X, trim, u, ((.56, d + .08, 22.62), (.56, d + .08, 22.85)), -.3); tier(X, trim, u, ((.52, d + .03, 27.05), (.56, d + .08, 27.2), (.66, d + .18, 27.45), (.66, d + .18, 27.62)), -.3)
        for pr in (band(27.6, 27.82, .2), band(27.82, 28.05, .24, .32), band(28.6, 28.74, .26, .32)): run(X, trim, u0, u1, pr, e0, e1)
        X.box(st, u0 - .18 * e0, u1 + .18 * e1, 27.6, 29.0, -.5, .18); run(X, teeth, u0, u1, band(28.74, 28.95, .36), e0, e1); run(X, trim, u0, u1, band(29.16, 29.38, .98), e0, e1); run(X, trim, u0, u1, band(29.38, 29.62, 1.0, 1.15), e0, e1); m = round((u1 - u0) / .7)
        for i in range(m): u = u0 + (i + .5) * (u1 - u0) / m; X.box(trim, u - .13, u + .13, 28.96, 29.17, 0, .85)
        # the Corinthian order
        X.box(st, u0, u1, 29.5, 30.2, -.5, .1); wall(X, ash, u0, u1, 30.1, 35.3, [(wins, 30.4, 33.1, .64)])
        for u in wins:
            sash(X, u, .64, 30.4, 33.1); X.box(st, u - .68, u + .68, 29.98, 30.16, -.1, .3); balusters(X, st, u - .62, u + .62, 29.64, 29.98, .2, .22, .07)
            for e in (-1, 1): X.box(trim, *sorted((u + e * .68, u + e * .98)), 30.2, 33.5, -.1, .14)
            X.box(trim, u - .98, u + .98, 33.1, 33.5, -.1, .14); X.box(st, u - 1.05, u + 1.05, 33.5, 34.0, -.1, .1); X.box(trim, u - 1.25, u + 1.25, 34.12, 34.32, -.1, .42); T = Polygon([(u - 1.25, 34.32), (u + 1.25, 34.32), (u, 35.02)]); X.relief(st, T, .16, -.1); X.relief(trim, T.difference(Polygon([(u - .8, 34.38), (u + .8, 34.38), (u, 34.82)])), .42, .05)
            for e in (-1, 1): X.moved(u=u + e * 1.12, turn=90).relief(trim, Polygon([(0, 33.45), (.12, 33.5), (.18, 33.8), (.34, 34.0), (.34, 34.12), (0, 34.12)]), .09, -.09)
        for u in piers:
            d = .24 + off(u); X.box(st, u - .62, u + .62, 29.55, 30.2, -.3, d + .12); tier(X, trim, u, ((.58, d + .1, 30.16), (.58, d + .1, 30.35), (.48, d + .03, 30.6)), -.3); X.box(st, u - .45, u + .45, 30.4, 34.5, -.3, d); X.box(st, u - .64, u + .64, 30.2, 35.2, -.3, d - .13); corinthian(X, u, .46, 34.45, 35.25, d)
        X.box(st, u0 - .2 * e0, u1 + .2 * e1, 35.25, 36.7, -.5, .2); run(X, teeth, u0, u1, band(36.42, 36.64, .38), e0, e1)
        for pr in (band(35.25, 35.45, .24), band(35.45, 35.68, .28, .36), band(36.28, 36.42, .26, .32), band(36.72, 36.95, .72), band(36.95, 37.2, .74, .9)): run(X, trim, u0, u1, pr, e0, e1)
        # the low attic and its balustrade
        wall(X, ash, u0, u1, 37.0, 39.7, [(wins, 37.5, 38.75, .62)], .05)
        for u in wins: sash(X, u, .62, 37.5, 38.75, -.35); X.relief(trim, rect(u - .9, 37.3, u + .9, 39.05).difference(rect(u - .63, 37.3, u + .63, 38.76)), .13, 0); X.box(trim, u - .95, u + .95, 39.05, 39.2, -.1, .2)
        for u in piers: X.box(st, u - .5, u + .5, 37.0, 39.6, -.3, .2 + off(u)); X.box(st, u - .68, u + .68, 37.0, 39.6, -.3, .12 + off(u))
        run(X, trim, u0, u1, band(39.5, 39.72, .28), e0, e1); run(X, trim, u0, u1, band(39.72, 39.98, .34, .46), e0, e1); X.box(st, u0, u1, 39.9, 40.15, -.45, .1)
        ps = sorted(piers)
        for a, b in zip(ps, ps[1:]): balusters(X, st, a + .6, b - .6, 40.15, 41.1, -.12, .3, .1); X.box(trim, a + .5, b - .5, 41.08, 41.28, -.32, .08)
        for u in ps: X.box(st, u - .55, u + .55, 39.95, 41.22, -.45, .12 + off(u)); X.box(trim, u - .64, u + .64, 41.18, 41.42, -.52, .2 + off(u))
        # the second attic, set back
        Y = X.moved(d=-1.45); a, b = u0 + (1.45 if e0 else 0), u1 - (1.45 if e1 else 0); wall(Y, ash, a, b, 39.9, 43.3, [(wins, 41.3, 42.5, .55)]); [(sash(Y, u, .55, 41.3, 42.5), Y.box(trim, u - .75, u + .75, 42.5, 42.72, -.1, .12)) for u in wins]
        run(Y, trim, a, b, band(43.1, 43.3, .2), e0, e1); run(Y, trim, a, b, band(43.3, 43.62, .5, .66), e0, e1); Y.box(st, a, b, 43.55, 43.95, -.45, .05); qs = [max(min(u, b - .5), a + .5) for u in ps]
        for c, d in zip(qs, qs[1:]): balusters(Y, st, c + .55, d - .55, 43.95, 44.75, -.15, .3, .1); Y.box(trim, c + .45, d - .45, 44.72, 44.9, -.33, .03)
        for u in qs: Y.box(st, u - .5, u + .5, 43.6, 44.95, -.45, .08); Y.box(trim, u - .58, u + .58, 44.9, 45.15, -.52, .16)
        for u in wins[::2]: Y.relief(cap, Polygon(gon(u, 43.0 - .05, .14, 8)), .12, 0)

    # ---- the body, the setbacks and the glazed rooms on the roof
    F.block(render, (W, 11.9, -16.75, 16.4), 9.5, 39.9); F.block(render, (-15.4, 6.9, 11.8, N), 9.5, 47.5); F.block(render, (W, 10.4, -15.3, 15.4), 39.8, 43.6)
    F.block(roof, (W + .2, 12.3, -17.1, N - .3), 39.8, 40.05); F.block(roof, (W + .2, 10.8, -15.7, 15.5), 43.5, 43.75)
    F.block(pane, (-7.2, 8.3, -13.7, 12.9), 43.7, 48.0); F.block(steel, (-7.5, 8.6, -14.0, 13.1), 47.95, 48.35); F.block(pane, (W, 5.4, -10.8, 12.6), 48.3, 51.5); F.block(steel, (W - .1, 5.7, -11.1, 12.7), 51.45, 51.85); F.block(render, (-3.7, 3.9, 12.6, 16.5), 47.0, 57.6); F.block(render, (W, 6.9, 12.0, N), 47.0, 54.5)
    for X, u0, u1 in ((F.wall(0, -13.7, 'S'), -7.2, 8.3), (F.wall(8.3, 0, 'E'), -13.7, 12.9)): n = round((u1 - u0) / 1.6); [X.box(steel, u0 + (u1 - u0) * i / n - .04, u0 + (u1 - u0) * i / n + .04, 43.7, 48.0, -.05, .08) for i in range(n + 1)]
    X = F.wall(0, N, 'N'); X.box(render, -12.6, 11.6, 9.5, 39.7, -.5, -.05); X.box(render, -12.6, -6.0, 39.6, 41.3, -.4, -.05)

    # ---- the two fronts
    Q, C = F.wall(E, 0, 'E'), F.wall(0, S, 'S')
    front(Q, S, N, WIN_E, PIER_E, (1, 0), [PIER_E[i] for i in (3, 4, 5)]); front(C, W, E, WIN_S, PIER_S, (0, 1))
    # the door on Collins Street, under its fanlight with the bank's roundel, and its steps
    u = WIN_S[2]; C.box(st, u - 1.25, u + 1.25, 12.0, 17.75, -.35, .12); C.box(door, u - .8, u + .8, 11.9, 17.15, -.3, .2); C.box(frm, u - .72, u + .72, 11.9, 17.05, .1, .24); C.box(trim, u - .05, u + .05, 11.9, 17.0, .2, .28); C.box(trim, u - 1.15, u + 1.15, 17.2, 17.55, -.3, .3); C.box(trim, u - 1.25, u + 1.25, 17.55, 17.75, -.3, .46)
    C.relief(cap, Polygon(gon(u, 18.2, .42, 16)), -.3, -.45); C.relief(trim, Polygon(gon(u, 18.2, .42, 16)).difference(Polygon(gon(u, 18.2, .34, 16))), -.25, -.45)
    for i in range(6): C.box(blue, u - 1.3, u + 1.3, 10.0, 12.0 - .24 * i, .4, .75 + .3 * i)
    for t, z in (('BANK OF', 13.92), ('AUSTRALASIA', 13.62)): words(C, cap, t, 11.9, z, .17, .4, .46, .015)
    return p.models('Bank of Australasia')
