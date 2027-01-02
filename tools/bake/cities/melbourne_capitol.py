"""The Capitol Theatre, Swanston Street, Melbourne (Walter Burley Griffin and Marion Mahony Griffin with Peck and Kemter, 1924), hand-built as painted pieces (cities/painted.py).

Ten storeys of offices, Capitol House, over the picture theatre whose crystal ceiling is the Griffins' great room; only the outside is here. Six broad plain piers run from the awning to an open top
floor, where they end in blocky capitals under a deep, outward-sloping eave, cut in two over the middle bay. Between them the windows stand back in five columns, each pane leaded at its head in a
pattern of squares, each sill a slab with a stepped panel. Over the pavement hangs a thin slab of concrete, stepped blocks on it, boxes of glass full of lamps at either side, bands of square teeth lit
from behind, and the name in red neon ringed with bulbs.

Sources
  City of Melbourne, 3D Point Cloud 2018, and 2023 building footprints, structure 815638 (both CC BY 4.0): the plan, the front's line, the eave, the roofs, the street.
  Photographs on Wikimedia Commons: "Front Elevation", squared up on the front's surveyed width and height; "Exterior Detailing", "Exterior Facade" and "The Capitol on Swanston Street" for the
    awning; "Capitol Theatre (48112061772)" for it by night.

Measured: the front to about 0.15 m. Estimated: the awning's levels and reach, read off photographs taken from under it and across the street; the two lowest office floors, behind trees in every
photograph here, drawn as those above; the sides and the back, plain at the survey's levels. Left out: shops' signs, the university's, and the cafes on the pavement.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities.painted import Paint, DARK, GLASS, LIT
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import letters, berry
from cities.melbourne_cohen_place import limb, blob
from cities.melbourne_little_bourke import settle, rooted
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.965973, -37.814934, 340.2            # a point on the site; +a runs up Swanston Street to the north, +b east, toward it
FRONT, MID, H = 10.2, -10.6, 13.45                       # the piers' faces; the front's middle; half its width
STREET, TOP = 14.9, 51.35                                # the front is drawn as if its street stood here, and set on the street and its storeys to their height at the end (STANDS)
DRAWN, STANDS = (STREET, 18.0, 50.3, 60), (10.2, 14.25, 50.3, 60)


def capitol():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.2); X = F.wall(FRONT, MID, 'E'); wall, pale, shade = p('#bdb193'), p('#cabfa4'), p('#9f9477'); glass, lead, dark, back, tin = p('#35424d', GLASS), p('#8f9a98'), p('#2a2825', DARK), p('#b3a88c', DARK), p('#8b8f90', DARK); pair = (-1, 1); so = lambda a, b: sorted((a, b)); N0, N1 = MID - H, MID + H
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    un = lambda z: float(np.interp(z, STANDS, DRAWN)); B0 = B; B = lambda m, b0, b1, a0, a1, z0, z1: B0(m, b0, b1, a0, a1, un(z0), un(z1))          # what stands behind is given at the survey's own levels
    B(back, -10.1, FRONT - 2.7, N0, N1, 10, 50.9); B(back, -57.5, -10.1, -17.5, 1.5, 10, 34.0); B(tin, -57.3, -10.1, -17.3, 1.3, 33.95, 34.1); B(back, -16.3, -10.1, -24.3, -18.4, 10, 50); B(back, -12.5, 2.6, -24.1, -18.4, 50, 54.0); B(tin, -9.9, FRONT - 1.4, N0 + .2, N1 - .2, 50.85, 51.0); B(back, -4.5, 1.5, -12, -6, 51, 54.5)
    piers = ((-13.45, -11.35), (-8.5, -6.35), (-3.55, -1.5), (1.45, 3.35), (6.3, 8.25), (11.15, 13.45)); bays = ((-11.35, -8.5), (-6.35, -3.55), (-1.5, 1.45), (3.35, 6.3), (8.25, 11.15)); D = -.62          # how far back the windows stand
    for a, b in piers: X.box(wall, a, b, 19.2, 47.05, -1.35, 0)
    X.box(dark, -H + .2, H - .2, 19, 49.5, -2.4, -2.2)
    # ---------------------------------------------------------------- the columns of windows
    for i, (a, b) in enumerate(bays):
        mid = i == 2; off = -.38 if mid else 0; c = (a + b) / 2; h = 1.17; X.box(shade, a, b, 19.2, 46.9 if not mid else 48.9, -2.2, D - .5)
        for e in pair: X.box(wall, *so(c + e * h, c + e * (b - a) / 2), 19.2, 46.9 if not mid else 48.9, -1.3, D); X.box(pale, *so(c + e * (h + .1), c + e * (h + .2)), 19.2, 46.6, D - .05, D + .1)
        for k in range(8):
            s = 44.12 - 3.05 * k + off; t = s + 1.9; X.box(glass, c - h, c + h, s, t, D - .3, D - .2); X.box(lead, c - h, c + h, s, s + .07, D - .28, D - .08); X.box(lead, c - h, c + h, t - .07, t, D - .28, D - .08); X.box(lead, c - h, c + h, s + .98, s + 1.06, D - .26, D - .1); [X.box(lead, x - .035, x + .035, s, t, D - .27, D - .1) for x in (c - h + .035, c, c + h - .035)]
            for q in (c - h / 2, c + h / 2):          # the leaded pattern at the head of each casement: squares hung on crossing bars
                G = lambda x0, x1, z0, z1: X.box(lead, q + x0, q + x1, s + z0, s + z1, D - .22, D - .17); [G(-.5, .5, z - .014, z + .014) for z in (1.28, 1.6)]; [G(x - .014, x + .014, 1.06, 1.84) for x in (-.3, .3)]; [G(x - .014, x + .014, 1.28, 1.6) for x in (-.12, .12)]; G(-.014, .014, 1.6, 1.84); G(-.12, .12, 1.43, 1.455)
            if k < 7 or True:
                z0 = s - 1.12; X.box(wall, c - h, c + h, z0, s, D - .5, D - .02); X.box(pale, c - h - .1, c + h + .1, s - .16, s, D - .2, D + .14)
                if not mid: X.box(pale, c - .95, c + .95, z0 + .22, s - .24, D - .1, D + .06); X.box(pale, c - .78, c + .78, z0 + .3, s - .32, D - .1, D + .12); X.box(shade, c - .62, c + .62, z0 + .5, s - .5, D - .1, D + .13); [X.box(pale, *so(c + e * .98, c + e * 1.1), z0 + .15, s - .2, D - .1, D + .09) for e in pair]
                else: X.box(pale, c - h, c + h, z0 + .05, z0 + .14, D - .1, D + .06)
    # ---------------------------------------------------------------- the open top floor: balconies with teeth, capitals of stepped blocks, and the eave in two halves
    teeth = lambda Y, u0, u1, z0, z1, d, s=.36: repeat(pale, Y, u0, u1, s, lambda m, Q, k: (Q.box(m, -k * .3, k * .3, z0, z1, d - .1, d + .07), Q.box(m, k * .36, k * .64, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .7, d - .1, d + .05)))
    for a, b in piers:
        c = (a + b) / 2; w = (b - a) / 2; X.box(wall, c - w - .04, c + w + .04, 46.95, 47.25, -1.35, .1); X.box(wall, c - w + .1, c + w - .1, 47.2, 48.55, -1.3, .0); X.box(pale, c - w * .7, c + w * .7, 47.35, 48.4, -.2, .16); X.box(pale, c - w * .45, c + w * .45, 47.5, 48.25, -.1, .26)
        for z0, z1, g, d in ((48.45, 48.6, .0, .12), (48.6, 48.8, .1, .22), (48.8, 49.05, .2, .34)): X.box(pale, c - w - g, c + w + g, z0, z1, -1.3, d)
        teeth(X, c - w, c + w, 49.05, 49.2, .25, .34)
    for a, b in ((-11.5, -3.35), (3.2, 11.45)):
        X.box(wall, a, b, 46.9, 47.95, -.6, .82); X.box(pale, a - .05, b + .05, 47.8, 47.98, -.5, .92); X.box(pale, a - .05, b + .05, 46.9, 47.06, -.5, .9); teeth(X, a + .1, b - .1, 47.28, 47.56, .82, .5); X.box(shade, a, b, 47.95, 49.2, -2.2, -1.25); n = 6
        for i in range(n): x = a + (b - a) * (i + .5) / n; X.box(glass, x - .5, x + .5, 47.95, 48.95, -1.3, -1.18); X.box(lead, x - .02, x + .02, 47.95, 48.95, -1.25, -1.14)
        teeth(X, a + .4, b - .4, 46.55, 46.72, D + .05, .36)
    X.box(glass, -.95, .95, 46.7, 47.85, -1.0, -.9); X.box(wall, -1.5, 1.45, 46.0, 46.7, -1.2, -.2); X.box(pale, -1.5, 1.45, 46.55, 46.7, -1.2, -.05); X.box(wall, -1.5, 1.45, 47.85, 49.3, -1.2, -.3); teeth(X, -1.0, 1.0, 48.95, 49.12, -.3)
    for s0, s1, lift in ((-H, -.85, 0), (.55, H, 0), (-.85, .55, -.9)):          # the soffit slopes out to the slab's edge
        o = .35 if lift == 0 else .0; e0, e1 = (o if s0 < -5 else 0), (o if s1 > 5 else 0); loft(wall, [[X.P(u, z, d) for u, d in ((s0 - g * (s0 < -5), -1.5), (s1 + g * (s1 > 5), -1.5), (s1 + g * (s1 > 5), d1), (s0 - g * (s0 < -5), d1))] for z, d1, g in ((49.2, .25, .0), (49.35, .32, .03), (50.45 + lift * .6, 1.25 + lift * .5, .38), (50.55 + lift * .6, 1.3 + lift * .5, .4), (50.6 + lift * .6, 1.42 + lift * .5, .46), (TOP + lift, 1.45 + lift * .5, .48))]); X.box(pale, s0 - (.5 if s0 < -5 else 0), s1 + (.5 if s1 > 5 else 0), TOP - .1 + lift, TOP + .04 + lift, -1.5, 1.5 + lift * .5)
    for a, b in ((-12.9, -1.2), (.95, 12.9)):          # a row of teeth set along the slope
        n = round((b - a) / .42)
        for i in range(n): u = a + (b - a) * (i + .5) / n; v = np.array([X.P(u + x, z + y, d + o) for x in (-.13, .13) for z, d in ((49.75, .66), (49.98, .86)) for y, o in ((-.06, .05), (.04, -.06))]); pale.add(v, wind_outward(v, np.array([(0, 1, 3), (0, 3, 2), (4, 7, 5), (4, 6, 7), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])))
    for e in (-3.55, 3.5): limb(p('#d9d6cc'), X, [(e, TOP, -.6), (e, 59.2, -.6)], [.06, .035], 6); blob(p('#6b5748', DARK), X, (e, 59.25, -.6), (.1, .09, .1), 7, 4)
    # ---------------------------------------------------------------- the band over the awning, and the awning
    X.box(wall, -H, H, 21.9, 22.95, -1.0, .22); X.box(pale, -H - .03, H + .03, 22.8, 23.0, -1.0, .34); X.box(pale, -H, H, 22.2, 22.3, -.2, .28); X.box(wall, -H, H, 18.0, 19.7, -1.2, .1)
    for a, b in bays: c = (a + b) / 2; X.box(glass, a, b, 19.9, 21.8, -.75, -.65); X.box(lead, a, b, 20.8, 20.88, -.72, -.55); [X.box(lead, x - .03, x + .03, 19.9, 21.8, -.72, -.55) for x in np.linspace(a, b, 5)]
    E = 3.7; bulb, warm, red_ = p('#ffe2a6', LIT), p('#e3bd62', LIT), p('#ff2a14', LIT)
    X.box(wall, -H, H, 18.75, 19.12, 0, E); X.box(wall, -5.6, 5.6, 19.1, 19.75, .1, E - .55); X.box(pale, -5.7, 5.7, 19.7, 19.86, .1, E - .45); X.box(wall, -5.2, 5.2, 18.1, 18.76, 0, E - 1.1); X.box(pale, -5.2, 5.2, 18.02, 18.14, 0, E - 1.0)
    for e in pair:
        u = e * 5.95; X.box(wall, u - .5, u + .5, 17.9, 20.55, .1, E - .3); X.box(pale, u - .55, u + .55, 20.5, 20.66, .1, E - .22); X.box(wall, *so(e * 6.5, e * 13.3), 18.05, 18.76, 0, E - .75); X.box(wall, *so(e * 6.5, e * 13.3), 19.1, 19.45, 0, E - .9); X.box(pale, *so(e * 6.5, e * 13.35), 17.96, 18.08, 0, E - .65)
        for z0, z1, d in ((19.25, 20.35, E - .28), (17.45, 18.7, E - .1)): X.box(warm, u - .2, u + .2, z0, z1, d - .15, d + .13); [X.box(dark, u - .215, u + .215, z - .012, z + .012, d - .15, d + .145) for z in np.linspace(z0, z1, 6)]; [X.box(dark, u + x - .012, u + x + .012, z0, z1, d - .15, d + .145) for x in (-.2, 0, .2)]          # the boxes of lamps
        teeth(X.moved(d=0), *so(e * 6.6, e * 13.2), 18.25, 18.55, E - .75, .46); X.box(bulb, *so(e * 6.6, e * 13.2), 18.66, 18.72, E - .78, E - .68)
    teeth(X, -5.1, 5.1, 18.3, 18.58, E - 1.1, .46); teeth(X, -5.2, 5.2, 19.32, 19.6, E - .55, .46); X.box(bulb, -5.1, 5.1, 18.68, 18.73, E - 1.12, E - 1.0)
    for d in (.9, 1.9, 3.3): repeat(bulb, X, -13.0, 13.0, .52, lambda m, Y, s, d=d: blob(m, Y, (0, 17.98 if d < 2.5 else 18.7, d), (.05, .05, .05), 5, 3))
    S = X.moved(d=E - .5); S.box(p('#8f7f58', LIT), -2.6, 2.6, 19.95, 21.05, -.22, .0); S.box(dark, -2.7, 2.7, 19.87, 21.13, -.3, -.1)
    for x0, z0, x1, z1, n in ((-2.55, 20.0, 2.55, 20.0, 24), (-2.55, 21.0, 2.55, 21.0, 24), (-2.55, 20.0, -2.55, 21.0, 6), (2.55, 20.0, 2.55, 21.0, 6)): [blob(bulb, S, (x0 + (x1 - x0) * i / (n - 1), z0 + (z1 - z0) * i / (n - 1), .03), (.05, .05, .05), 5, 3) for i in range(n)]
    letters(red_, lambda x: S.moved(u=x, w=20.22), 'CAPITOL', .6, -.02, .06, .28, .17, False)
    # ---------------------------------------------------------------- the street floor: piers and shopfronts, the way in at the middle
    X.box(dark, -H + .1, H - .1, STREET - .5, 18, -2.6, -2.3); black = p('#33322f')
    for a, b in piers: c = (a + b) / 2; X.box(wall, c - .55, c + .55, STREET - .8, 18.1, -1.6, .0); X.box(black, c - .57, c + .57, STREET - .8, STREET + .45, -1.6, .03)
    edges = [(a + b) / 2 for a, b in piers]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a, b = a + .55, b - .55; way = i == 2; d = -2.1 if way else -.5; X.box(glass, a, b, STREET + .1, 17.9, d - .1, d); n = 6 if way else 3; [X.box(p('#8c7350') if way else black, x - .03, x + .03, STREET, 17.95, d - .05, d + .1) for x in np.linspace(a, b, n + 1)]; X.box(p('#8c7350') if way else black, a, b, 17.1, 17.2, d - .05, d + .1); X.box(black, a, b, STREET - .5, STREET + (.06 if way else .4), d - .2, d + .1)
    return rooted(settle(p.models('Capitol Theatre'), DRAWN, STANDS), 10.25, 8.0)
