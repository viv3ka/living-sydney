"""The Athenaeum Theatre, 188 Collins Street, Melbourne (Smith and Johnson, 1886, on the Mechanics' Institution's hall of 1842), hand-built as painted pieces (cities/painted.py).

A narrow Renaissance front of two tall storeys over an awning: four pilasters with Composite capitals, five windows to each floor, the upper under hoods with a woman's mask at the crown and the
lower in channelled stone under segmental pediments; over the cornice, where the name stands in gilt letters with its A and E joined, a tabernacle whose niche holds a statue of Athena
with her helmet, spear and shield, under a gable of curves with a lyre on top. The awning's edge carries an arched sign and a row of bulbs.

Sources
  City of Melbourne, 3D Point Cloud 2018, and 2023 building footprints, structure 806385 (both CC BY 4.0): the plan, the front's line, the parapet, the awning's reach, the roofs.
  Photograph on Wikimedia Commons: "Melbourne Athenaeum 2020", taken square on, and squared up on the front's surveyed width and height.

Measured: the front to about 0.1 m, its foot drawn in by 0.5 m to meet the map's street. Estimated: how far parts stand out; the street floor, in shade in the photograph; the back, plain at the survey's levels. Left out: shop signs, posters and the
coloured glass of the awning's sign, whose letters are drawn plain.
"""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box as rect
from cities.painted import Paint, DARK, GLASS, LIT, BRICK
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import sweep, stem, leaf, berry, curl, letters
from cities.melbourne_little_bourke import skin, sash, ring, moulding, settle, rooted
from cities.melbourne_cohen_place import limb, blob
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.967288, -37.814864, 340.2            # the middle of the surveyed plan; +a runs away from Collins Street, +b east along it
FRONT, MID, H = -27.3, -.85, 10.17                       # the front's line; its middle, and half its width
STREET = 15.1


def athena(m, X):
    """Athena, 2.85 m to her crest: a helmet with a crest pushed back on her head, a spear upright in her right hand, her left on the rim of a round shield that stands by her, in a long gown with a cloak over the left shoulder."""
    L = lambda *a, **k: limb(m, X, *a, **k); B = lambda *a, **k: blob(m, X, *a, **k); n = 16; f = lambda j, d: 1 + d * (1 if j % 2 else -1)
    loft(m, [[X.P(cx + a * f(j, q) * math.cos(t), w, cd + b * f(j, q) * math.sin(t)) for j, t in enumerate(np.arange(n) * 2 * math.pi / n)] for w, a, b, cx, cd, q in ((0, .36, .28, 0, 0, .09), (.1, .34, .27, 0, 0, .09), (.7, .29, .24, .02, .02, .09), (1.2, .29, .24, .03, .03, .07), (1.5, .31, .23, .03, .02, .06), (1.72, .25, .19, .02, .01, .03), (1.95, .28, .21, .0, .03, .02), (2.15, .28, .17, 0, 0, .0), (2.28, .14, .11, 0, -.01, 0), (2.34, .08, .08, 0, 0, 0))])
    L([(0, 2.3, 0), (0, 2.44, .01)], [.075, .065], 8); B((0, 2.56, .03), (.115, .15, .13), 12, 6); B((0, 2.53, .165), (.02, .035, .02), 5, 3); B((0, 2.64, -.01), (.145, .13, .155), 12, 5); L([(0, 2.68, .17), (0, 2.8, .08), (0, 2.82, -.06), (0, 2.68, -.2), (0, 2.45, -.24)], [.03, .05, .05, .045, .03], 6); [B((e * .08, 2.0, .19), (.085, .085, .06), 8, 4) for e in (-1, 1)]
    L([(-.26, 2.14, 0), (-.42, 1.95, .06), (-.5, 1.85, .14), (-.53, 2.0, .2)], [.08, .068, .058, .045], 8); B((-.54, 2.05, .21), (.05, .055, .05), 6, 3); L([(-.55, 0, .2), (-.55, 2.75, .2)], [.022, .02], 6); loft(m, [[X.P(-.55 + r * math.cos(t), z, .2 + r * .5 * math.sin(t)) for t in np.arange(6) * math.pi / 3] for r, z in ((.03, 2.72), (.065, 2.82), (.008, 3.02))])
    L([(.26, 2.14, 0), (.38, 1.85, .02), (.36, 1.58, .1), (.3, 1.42, .2)], [.085, .075, .062, .048], 8); B((.3, 1.37, .22), (.05, .06, .045), 6, 3)
    Y = X.moved(u=-.28, w=.72, d=.24); Y.relief(m, Polygon([(.33 * math.cos(t), .55 * math.sin(t)) for t in np.arange(14) * math.pi / 7]), .06, -.04); blob(m, Y, (0, 0, .05), (.2, .34, .08), 10, 4)
    L([(.22, 2.2, .06), (.3, 1.7, .14), (.34, 1.0, .12), (.3, .25, .1)], [(.1, .05), (.12, .07), (.12, .08), (.08, .05)], 8); L([(-.26, 1.5, .18), (.0, 1.34, .26), (.28, 1.42, .2)], [.05, .065, .05], 7); L([(.1, 1.3, .2), (.13, .7, .26), (.12, .12, .26)], [.1, .09, .06], 8)


def athenaeum():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.2); X = F.wall(MID, FRONT, 'S'); wall, trim, shade, carve = (p(c) for c in ('#cbc1ac', '#d7ceba', '#a5967d', '#b0a189')); glass, timber, gilt, dark, brick, tin = p('#333b41', GLASS), p('#8d7c68'), p('#dcae4c'), p('#2a2724', DARK), p('#8a6a5a', BRICK), p('#8d9192', DARK); pair = (-1, 1); so = lambda a, b: sorted((a, b)); W0, W1 = MID - H, MID + H
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    def hull(m, pts): v = np.array([F.O + F.B * b + F.A * a + UP * z for b, a, z in pts]); m.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])))
    B(brick, W0, W1, FRONT + 1.7, -1.7, STREET - 1, 33.4); B(brick, W0, W1, FRONT + .9, FRONT + 1.8, 19.4, 32.4); B(tin, W0 + .2, W1 - .2, FRONT + 1, -1.9, 33.35, 33.5); hull(tin, [(W0 + 1.4, -23.8, 33.4), (W1 - 1.1, -23.8, 33.4), (W1 - 1.1, -2, 33.4), (W0 + 1.4, -2, 33.4), (W0 + 4, -21.5, 36.7), (W1 - 4, -21.5, 36.7), (W1 - 4, -4, 36.7), (W0 + 4, -4, 36.7)]); B(brick, W0, W1 - .5, -1.7, 29.4, STREET - 1, 29.1); hull(tin, [(W0 - .1, -1.7, 29.0), (W1 - .3, -1.7, 29.0), (W1 - .3, 29.5, 29.0), (W0 - .1, 29.5, 29.0), (MID - 1, .5, 34.5), (MID + 1, .5, 34.5), (MID + 1, 29.4, 34.5), (MID - 1, 29.4, 34.5)])
    seg = lambda c, h, a, b, r, n=9: [(c + h, a), (c + h, b)] + [(c + h * (1 - 2 * i / (n - 1)), b + r * (1 - (1 - 2 * i / (n - 1)) ** 2)) for i in range(1, n - 1)] + [(c - h, b), (c - h, a)]
    cs = (-7.05, -4.12, 0., 4.18, 7.1); up, lo = [seg(c, .65, 26.42, 29.12, .2) for c in cs], [seg(c, .68, 20.2, 23.2, .24) for c in cs]; skin(wall, X, -H, H, 19.0, 32.0, up + lo, 0, -.5); X.box(dark, -H + .1, H - .1, 19.2, 32, -.85, -.52)
    # ---------------------------------------------------------------- the two floors of windows
    for c, h in zip(cs, up):
        sash(timber, glass, X, h, -.28, [(c - .65, 27.86, c + .65, 27.92)], .06); ring(trim, X, h, seg(c, .83, 26.42, 29.16, .3), .07, -.2); ring(trim, X, seg(c, .83, 26.42, 29.16, .3), seg(c, .93, 26.42, 29.2, .36), .03, -.1)
        q = [(c - 1.14, 29.52), (c - .98, 29.7)] + [(c + 1.0 * x, 29.72 + .2 * (1 - x * x)) for x in np.linspace(-.9, .9, 7)] + [(c + .98, 29.7), (c + 1.14, 29.52), (c + 1.14, 29.62), (c + .98, 29.84)] + [(c + 1.0 * x, 29.86 + .2 * (1 - x * x)) for x in np.linspace(.9, -.9, 7)] + [(c - .98, 29.84), (c - 1.14, 29.62)]; X.relief(trim, Polygon(q), .2, -.1); [X.box(trim, *so(c + e * 1.06, c + e * 1.16), 29.05, 29.56, -.1, .07) for e in pair]
        blob(carve, X, (c, 29.88, .2), (.15, .22, .14), 10, 6); blob(carve, X, (c, 29.86, .34), (.03, .05, .03), 5, 3); [blob(carve, X, (c + e * .055, 29.93, .325), (.03, .015, .015), 5, 3) for e in pair]; blob(carve, X, (c, 29.77, .32), (.05, .02, .02), 5, 3)          # the mask, her hair and the leaves about her
        for e in pair:
            stem(carve, X, [(c + e * .05, 30.1), (c + e * .2, 30.02), (c + e * .22, 29.8), (c + e * .3, 29.64)], [.1, .09, .05], .16, .12); stem(carve, X, [(c + e * (.42 + x), 29.78 + y) for x, y in curl(0, 0, .13, 200 if e > 0 else -20, e, 6)], [.08, .04], .18, .08); [leaf(carve, X, (c + e * .2, 29.9), (c + e * a, z), .14, .18, .08) for a, z in ((.5, 30.08), (.36, 30.2), (.14, 30.3))]
    for a, b in ((-8.75, -2.55), (-1.55, 1.55), (2.6, 8.75)): X.box(trim, a, b, 26.14, 26.3, -.1, .2); X.box(trim, a, b, 26.3, 26.42, -.1, .1); X.box(shade, a + .1, b - .1, 24.98, 25.1, -.05, .05); X.box(trim, a, b, 25.1, 25.18, -.1, .09)
    for c in cs: [X.moved(u=c + e * .84, turn=90).relief(trim, Polygon([(-.17, 26.15), (-.17, 26.02), (-.08, 25.84), (.05, 25.78), (.05, 26.15)]), .09, -.09) for e in pair]
    for c, h in zip(cs, lo):
        sash(timber, glass, X, h, -.28, [(c - .68, 21.62, c + .68, 21.68)], .06); ring(trim, X, h, seg(c, .88, 20.2, 23.26, .36), .1, -.2); ring(trim, X, seg(c, .88, 20.2, 23.26, .36), [(c + 1.03, 20.2), (c + 1.03, 23.75), (c - 1.03, 23.75), (c - 1.03, 20.2)], .05, -.1); X.relief(trim, Polygon([(c - .15, 23.4), (c + .15, 23.4), (c + .2, 23.84), (c - .2, 23.84)]), .2, -.1); X.box(trim, c - 1.36, c + 1.36, 24.0, 24.12, -.1, .24)
        arc = lambda r0, k: [(c + 1.36 * x, 24.12 + r0 + k * (1 - x * x)) for x in np.linspace(-1, 1, 11)]; X.relief(trim, Polygon(arc(0, .48) + arc(.13, .5)[::-1]), .26, -.1); X.relief(wall, Polygon([(c - 1.3, 24.1), (c + 1.3, 24.1)] + arc(.02, .46)[::-1][1:-1]), .08, -.1)
        for e in pair:
            for i in range(6): z = 20.35 + .55 * i; X.box(trim, *so(c + e * 1.08, c + e * 1.42), z, z + .47, -.1, .07)
    # ---------------------------------------------------------------- four pilasters: pedestals, a reeded foot, and Composite capitals
    for u in (-9.52, -1.98, 1.98, 9.52):
        h = .42; X.box(wall, u - h - .12, u + h + .12, 19.2, 21.3, -.2, .2); X.box(shade, u - h + .05, u + h - .05, 20.15, 21.05, .15, .225); sweep(trim, X, [(u - h - .1, -.1), (u - h - .1, .18), (u + h + .1, .18), (u + h + .1, -.1)], [(-.05, 21.3), (.06, 21.3), (.1, 21.42), (.1, 21.52), (.03, 21.58), (.03, 21.75), (.08, 21.82), (.05, 21.95), (-.05, 22.0)]); X.box(wall, u - h, u + h, 21.9, 29.5, -.2, .15); [X.box(shade, u - h + .09 + .125 * i, u - h + .15 + .125 * i, 22.15, 23.95, .1, .185) for i in range(6)]; X.box(trim, u - h - .03, u + h + .03, 29.36, 29.43, -.1, .2)
        X.box(carve, u - h * .9, u + h * .9, 29.4, 30.3, -.2, .18); X.box(trim, u - .6, u + .6, 30.26, 30.38, -.2, .34); [leaf(carve, X, (u + x, 29.42), (u + x, 29.8), .26, .18, .12) for x in (-.28, 0, .28)]; [leaf(carve, X, (u + x, 29.6), (u + x, 30.0), .22, .18, .13) for x in (-.15, .15)]; X.box(carve, u - .36, u + .36, 30.0, 30.12, .1, .26)
        for e in pair: stem(carve, X, [(u + e * (.4 + x), 30.04 + y) for x, y in curl(0, 0, .2, 90, -e * 1.5, 9)], [.09, .05], .2, .1); berry(carve, X, u + e * .4, 30.04, .05, .22, .1, 6)
        berry(carve, X, u, 30.3, .09, .3, .08, 6)
    # ---------------------------------------------------------------- the entablature, its name, and the parapet
    X.box(trim, -H, H, 30.38, 30.56, -.2, .12); X.box(trim, -H, H, 30.56, 30.74, -.2, .17); X.box(trim, -H - .02, H + .02, 30.74, 30.82, -.2, .25); X.box(wall, -H, H, 30.8, 31.7, -.3, .1); [X.box(wall, u0, u1, 30.38, 31.75, -.2, .3) for u0, u1 in ((-H, -9.0), (-2.45, 2.45), (9.0, H))]
    Q = X.moved(d=.3); h_ = .33; wide = dict(A=.86, T=.8, H=.9, E=.72, N=.94, U=.88, M=1.06, Æ=1.2); word = 'ATHENÆUM'; gap = .13; x = -(sum(wide[c] for c in word) + gap * 7) * h_ / 2
    for ch in word:
        u = x + wide[ch] * h_ / 2; x += (wide[ch] + gap) * h_; z = 30.96
        if ch == 'Æ': Q.relief(gilt, LineString([(u - .18, z), (u + .0, z + h_ - .02), (u + .035, z + h_ - .02), (u + .035, z)]).buffer(.025, cap_style='flat', join_style='mitre').simplify(.001), .045, -.02); Q.box(gilt, u - .1, u + .02, z + .1, z + .145, -.02, .04); [Q.box(gilt, u + .05, u + w, z + a, z + a + .05, -.02, .042) for a, w in ((0, .19), (h_ * .45, .15), (h_ - .05, .19))]
        else: letters(gilt, lambda v, u=u: Q.moved(u=u + v, w=z), ch, h_, -.02, .045, .1, .15, False)
    for e in pair:
        c = e * 5.65; berry(carve, X, c, 31.15, .15, .1, .1, 8)
        for s in pair: stem(carve, X, [(c + s * (.36 + x), 31.15 + y) for x, y in curl(0, 0, .15, 200 if s > 0 else -20, s * 1.1, 7)], [.09, .04], .1, .06); leaf(carve, X, (c + s * .2, 31.15), (c + s * .62, 31.3), .14, .1, .05); leaf(carve, X, (c + s * .2, 31.13), (c + s * .62, 31.0), .14, .1, .05)
    X.box(trim, -H - .03, H + .03, 31.68, 31.78, -.2, .2); repeat(trim, X, -H + .05, H - .05, .37, lambda m, Y, s: Y.moved(turn=90).relief(m, Polygon([(-.46, 31.98), (-.46, 31.88), (-.36, 31.78), (-.1, 31.76), (.05, 31.7), (.05, 31.98)]), .09, -.09)); moulding(trim, X, -H - .04, H + .04, 31.96, 32.3, .62); [moulding(trim, X.moved(d=.18), u0, u1, 31.96, 32.3, .62) for u0, u1 in ((-H - .04, -8.95), (-2.6, 2.6), (8.95, H + .04))]
    for e in pair: X.box(wall, *so(e * 2.3, e * H), 32.25, 33.78, -.55, .0); X.box(trim, *so(e * 2.34, e * (H + .03)), 33.74, 33.88, -.6, .07); X.box(trim, *so(e * 2.34, e * H), 32.3, 32.72, -.2, .06)
    [X.box(shade, *so(e * a, e * b), 32.95, 33.55, -.05, .03) for e in pair for a, b in ((2.75, 5.3), (5.5, 8.4))]
    for e in pair: X.box(wall, *so(e * 8.95, e * 9.95), 32.25, 34.0, -.6, .14); X.box(trim, *so(e * 8.88, e * 10.0), 33.9, 34.05, -.65, .2); loft(trim, [[X.P(e * 9.45 + x * r, z, -.22 + y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((.4, 34.05), (.42, 34.2), (.3, 34.32))])
    # ---------------------------------------------------------------- the tabernacle and Athena
    niche = [(.8, 32.72)] + [(.8 * math.cos(t), 35.4 + .8 * math.sin(t)) for t in np.radians(np.linspace(0, 180, 13))] + [(-.8, 32.72)]; gable = [(2.35, 32.3), (2.35, 36.3), (1.55, 36.3)] + [(.78 + .77 * (1 - math.sin(t)), 36.3 + .7 * (1 - math.cos(t))) for t in np.radians((20, 45, 70, 90))] + [(.66, 37.0), (.66, 37.12), (.52, 37.12), (.44, 37.38), (.3, 37.6), (.2, 37.72)]; out = gable + [(-x, z) for x, z in gable[::-1]]; skin(wall, X, -2.35, 2.35, 32.3, 37.72, [niche], .12, -1.1, out)
    Nn = X.moved(d=-.62); X.relief(shade, Polygon(niche), -.6, -1.05); ring(trim, X, niche, [(.95, 32.72)] + [(.95 * math.cos(t), 35.4 + .95 * math.sin(t)) for t in np.radians(np.linspace(0, 180, 13))] + [(-.95, 32.72)], .2, -.1); X.relief(trim, Polygon([(-.13, 36.12), (.13, 36.12), (.2, 36.55), (-.2, 36.55)]), .3, .0); stone = p('#b9ab94'); X.box(stone, -.6, .6, 32.72, 32.86, -.6, .04); athena(stone, X.moved(w=32.86, d=-.3))
    rim = [(x, z) for x, z in gable[2:]]; up_ = LineString(rim).buffer(.07, cap_style='flat', join_style='mitre'); [X.relief(trim, Polygon([(e * x, z) for x, z in up_.exterior.coords[:-1]]).simplify(.004), .24, -1.15) for e in pair]
    for e in pair:
        u = e * 1.97; X.box(wall, u - .36, u + .36, 32.3, 35.45, .1, .26); X.box(trim, u - .42, u + .42, 32.3, 32.75, .1, .32); X.box(trim, u - .4, u + .4, 35.05, 35.14, .1, .32); moulding(trim, X.moved(d=.2), *so(e * 1.05, e * 2.5), 35.42, 35.72, .2); X.box(wall, u - .4, u + .4, 35.72, 36.3, -.9, .24); [X.box(shade, u - .28 + .12 * i, u - .22 + .12 * i, 35.8, 36.2, .2, .27) for i in range(5)]; X.box(trim, u - .46, u + .46, 36.28, 36.4, -1.0, .32)
        fan = [(u + .36 * math.cos(t), 36.4 + .5 * math.sin(t)) for t in np.radians(np.linspace(0, 180, 11))]; X.relief(trim, Polygon(fan), .2, -.9); [leaf(carve, X, (u, 36.43), (u + .3 * math.cos(t), 36.43 + .42 * math.sin(t)), .1, .2, .05) for t in np.radians((15, 42, 70, 90, 110, 138, 165))]
        stem(trim, X, [(e * (2.62 + x), 34.2 + y) for x, y in curl(0, 0, .2, 90, -e * 1.2, 7)], [.14, .07], -.05, .12); stem(trim, X, [(e * (2.5 + x), 34.55 + y) for x, y in curl(0, 0, .14, -90, e * 1.1, 7)], [.12, .06], -.05, .1); X.relief(wall, Polygon([(e * 2.34, 33.85), (e * 2.95, 33.85), (e * 2.9, 34.0), (e * 2.6, 34.1), (e * 2.48, 34.4), (e * 2.34, 34.7)]), .0, -.5)
    loft(trim, [[X.P(r * math.cos(t), z, -.45 + r * math.sin(t)) for t in (np.arange(8) + .5) * math.pi / 4] for r, z in ((.34, 37.66), (.36, 37.8), (.2, 37.95), (.16, 38.12), (.28, 38.2), (.28, 38.28), (.12, 38.32))]); Ly = X.moved(d=-.45)
    for e in pair: stem(trim, Ly, [(e * .03, 38.32), (e * .2, 38.42), (e * .24, 38.62), (e * .12, 38.82), (e * .16, 38.98), (e * .24, 39.02)], [.07, .06], -.02, .06); stem(trim, Ly.moved(turn=180), [(-e * .03, 38.32), (-e * .2, 38.42), (-e * .24, 38.62), (-e * .12, 38.82), (-e * .16, 38.98), (-e * .24, 39.02)], [.07, .06], -.02, .06)
    Ly.box(trim, -.18, .18, 38.84, 38.9, -.03, .03); [Ly.box(trim, x - .01, x + .01, 38.36, 38.86, -.01, .01) for x in (-.07, 0, .07)]; limb(p('#6f6a63', DARK), X, [(0, 38.3, -.55), (0, 44.9, -.55)], [.05, .03], 6); blob(p('#6f6a63', DARK), X, (0, 44.95, -.55), (.08, .08, .08), 6, 4)
    # ---------------------------------------------------------------- the awning with its arched sign and bulbs, on rods from the wall; the street floor
    E = 5.3; cream, under, bulb, rod = p('#cbb795'), p('#4b4a45', DARK), p('#ffe3ab', LIT), p('#d8d4c8'); X.box(under, -H, H, 19.5, 19.62, 0, E - .1); X.box(cream, -H - .05, H + .05, 19.36, 20.0, E - .14, E); X.box(cream, -H - .1, H + .1, 19.96, 20.06, E - .3, E + .08); X.box(cream, -H - .08, H + .08, 19.3, 19.4, E - .2, E + .05); [X.box(cream, *so(e * H, e * (H - .12)), 19.36, 20.0, 0, E) for e in pair]; X.box(p('#85898a', DARK), -H, H, 19.9, 19.98, -.1, E - .2)
    for u in (-7.25, -2.55, 2.55, 7.15): X.box(cream, u - .2, u + .2, 19.38, 20.02, E - .1, E + .06)
    sign = [(-2.85, 20.05), (2.85, 20.05)] + [(2.85 * x, 20.2 + .85 * (1 - x * x)) for x in np.linspace(1, -1, 13)]; X.relief(cream, Polygon(sign), E, E - .25); inner = [(-2.3, 20.12), (2.3, 20.12)] + [(2.3 * x, 20.2 + .68 * (1 - x * x)) for x in np.linspace(.99, -.99, 11)]; X.relief(p('#8f9470', LIT), Polygon(inner), E + .03, E - .1); ring(cream, X, inner, sign, E + .09, E - .1); letters(p('#3b3a2c', DARK), lambda x: X.moved(u=x, w=20.24, d=E + .03), 'ATHENAEUM THEATRE', .2, -.02, .015, .12, .17, False)
    repeat(bulb, X, -H + .1, H - .1, .3, lambda m, Y, s: blob(m, Y, (0, 19.22, E - .1), (.045, .07, .045), 5, 3))
    for u, v in ((-9.52, -10.1), (-5.6, -6.4), (-1.98, -2.3), (1.98, 2.3), (5.65, 6.4), (9.52, 10.1)): limb(rod, X, [(u, 24.1, .2), (v, 20.05, E - .5)], [.022, .022], 5); berry(rod, X, u, 24.1, .1, .15, .08, 6)
    black = p('#26302c'); piers = (-9.9, -5.75, -2.0, 2.0, 5.95, 9.55); X.box(dark, -H + .05, H - .05, STREET - .5, 19.4, -1.6, -1.3); X.box(wall, -H, H, 18.3, 19.5, -.6, 0); [X.box(wall, u - .32, u + .32, STREET - .8, 18.5, -1.3, .02) for u in piers]; [X.box(black, u - .34, u + .34, STREET - .8, 16.2, -1.3, .05) for u in piers]
    for a, b in zip(piers, piers[1:]):
        a, b = a + .32, b - .32; c = (a + b) / 2; n = 4 if abs(c) < 4.5 else 3; X.box(glass, a, b, STREET + .2, 18.25, -.95, -.85); X.box(black, a, b, 17.5, 17.62, -.95, -.75); X.box(black, a, b, STREET - .5, STREET + (.15 if abs(c) < 4.5 else .55), -1.0, -.7); [X.box(black, x - .035, x + .035, STREET, 18.3, -.95, -.76) for x in np.linspace(a + .035, b - .035, n + 1)]
    return rooted(settle(p.models('Athenaeum Theatre'), (STREET, 19.3, 50), (15.6, 19.3, 50)), 14.7, 12.5)          # Collins Street climbs 1.6 m along the front, and the ground falls away behind
