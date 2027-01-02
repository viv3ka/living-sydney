"""Her Majesty's Theatre, Melbourne, on the corner of Exhibition and Little Bourke Streets (Nahum Barnet, 1886, as the Alexandra Theatre; the interior
rebuilt by C. N. Hollinshed and Albion Walkley, 1934): hand-built as painted pieces (cities/painted.py).

A long two-storeyed range of painted brick and render over a street awning, five bays each side of a centrepiece on Exhibition Street, which hides the
theatre proper: the gable of the auditorium behind it, and the fly tower, its upper walls in ribbed metal. Each bay stands a little forward: below, a
round arch on leafy imposts with carving in its corners; above, a window under a segmental hood between two carved uprights, each a round flower between
fans of leaves; over the cornice a garland in a sunk panel and a pediment filled with acanthus. A half-round stands on the parapet between each two. In
three bays south of the middle the two windows were thrown into one, a slot that cuts the cornice. The centrepiece has two great piers with Composite
capitals, four slim pilasters on brackets between them, and under them an arch whose window is glazed like a peacock's tail, nine round lights over nine
petals, with a bronze bust before it and a muse in each corner. Down the middle hangs the neon of the late 1930s, under a crown.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls' lines, the roofs, the fly tower, the awning and the street's levels.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 800083: the plan, 57 m by 65 m.
  Photographs on Wikimedia Commons: "Her Majesty's Theatre, Melbourne" (2012, from the corner) and "AUS Melbourne, Central Business District, Exhibition
    Street 003" (2023, from the north at dusk), whose cameras were solved from the bays' panels, the awning and the parapet, and the front read off them
    flattened; "Her Majesty's Theatre (4500746540)" (2010) and "MissSaigon" (2007), which shows Little Bourke Street and the neon lit.
  The theatre's own page, "Our History" (hmt.com.au): its dates and architects, the awning of 1926, the brown tiles and the neon.

On Exhibition Street widths and levels are good to about 10 cm; how far each part stands out is judged by eye from two sides. Estimated: the bays west
of the third on Little Bourke Street, which no photograph here shows; the doors and windows under the awning; where the flagpoles stand. Whose bust it is
the photographs do not tell, nor what the north muse holds. The lower single-storeyed wing to the north, painted the same, is left to the city's own
block. Left out: billboards, banners and the lettering on the awning, which change with the show; and the blue light of 2023, which was that show's too.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from cities.painted import Paint, DARK, GLASS, LIT, BRICK
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import sweep, stem, leaf, berry, curl, both, letters
from cities.melbourne_little_bourke import rooted
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.9695499, -37.8109387, 340.2         # the middle of the surveyed plan; +a runs up Exhibition Street, +b east across it
FRONT, MIDDLE, SOUTH = 25.6, -4.85, -28.95               # the wall on Exhibition Street; the middle of that front; the wall on Little Bourke Street
HALF = 24.2                                              # half the front's length
BAYS = [6.05 + 4.1 * i for i in range(5)]                # the bays' middles, either side of the centrepiece
WEST = -12.9                                             # where the front on Little Bourke Street ends
PAINT_, PALE, SHADE, CARVED = '#d3b688', '#dabf95', '#a88c61', '#b5945c'
GROUND = 22.0
# m AHD: the awning, the first floor's imposts and cornice, the upper cornice, the parapet and the pediments
AWN, SILL, IMPOST, MID, SILL2, CORNICE, COPE, APEX = 27.6, 28.2, 30.15, 31.97, 32.0, 35.43, 36.17, 36.98


def her_majestys():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.25); wall, trim, shade, carve = (p(c) for c in (PAINT_, PALE, SHADE, CARVED)); gl, timber = p('#2b333a', GLASS), p('#8a7350')
    E, S = F.wall(FRONT, MIDDLE, 'E'), F.wall(0, SOUTH, 'S')                                          # Exhibition Street: u runs north from the middle; Little Bourke Street: u is the frame's b
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    def hull(m, pts): v = np.array([F.O + F.B * b + F.A * a + UP * z for b, a, z in pts]); m.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])))
    def frame(m, X, u0, u1, w0, w1, t, d0, d1):
        o, i = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)], [(u0 + t, w0 + t), (u1 - t, w0 + t), (u1 - t, w1 - t), (u0 + t, w1 - t)]
        for k in range(4): j = (k + 1) % 4; X.relief(m, Polygon([o[k], o[j], i[j], i[k]]), d1, d0)
    arc = lambda r, c, n=13, a0=0., a1=180.: [(r * math.cos(t), c + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]

    # ================================================================ what stands behind, at the survey's levels
    roof, pale, dark, brick, side = p('#9a9d9c', DARK), p('#b9bdbc', DARK), p('#4b4f55', DARK), p('#8d6a58', BRICK), p('#8f8172', DARK)
    a0, a1 = SOUTH, MIDDLE + HALF
    hull(roof, [(15.3, a0 + 6.6, 34.2), (25.1, a0 + .4, 34.2), (25.1, a1 - .3, 34.2), (15.3, a1 - .3, 34.2), (15.3, a0 + 6.6, 36.6), (25.1, a0 + .4, 34.7), (25.1, a1 - .3, 34.7), (15.3, a1 - .3, 36.5)])          # the range on Exhibition Street under its lean-to roof
    hull(roof, [(WEST + .3, a0 + .4, 34.2), (25.1, a0 + .4, 34.2), (15.3, a0 + 6.6, 34.2), (WEST + .3, a0 + 6.6, 34.2), (WEST + .3, a0 + .4, 35.2), (25.1, a0 + .4, 34.7), (15.3, a0 + 6.6, 36.4), (WEST + .3, a0 + 6.6, 37.2)])
    core = p('#c6aa7c'); B(side, WEST, 15.4, -22.4, a1, GROUND, 35.0); B(core, WEST + .1, 24.6, a0 + 1.0, -22.3, GROUND, 34.0); B(core, 15.3, 24.6, -22.4, a1, GROUND, 34.0)
    for b, c in ((WEST - .06, WEST + .4), (15.1, 15.5)): hull(dark if b > 0 else brick, [(b, -21.9, 34.5), (c, -21.9, 34.5), (c, -9.6, 34.5), (b, -9.6, 34.5), (b, -21.9, 38.1), (c, -21.9, 38.1), (c, -9.6, 43.1), (b, -9.6, 43.1)]); hull(dark if b > 0 else brick, [(b, -9.6, 34.5), (c, -9.6, 34.5), (c, 2.9, 34.5), (b, 2.9, 34.5), (b, -9.6, 43.1), (c, -9.6, 43.1), (c, 2.9, 38.0), (b, 2.9, 38.0)])          # the auditorium's gables
    for u, v, x, y in ((-21.9, -9.6, 37.9, 42.9), (-9.6, 2.9, 42.9, 37.8)): hull(roof, [(WEST + .4, u, 34.6), (15.1, u, 34.6), (15.1, v, 34.6), (WEST + .4, v, 34.6), (WEST + .4, u, x), (15.1, u, x), (15.1, v, y), (WEST + .4, v, y)])
    B(brick, -.9, 7.5, -26.1, -21.5, 34.0, 39.2); B(roof, -1.1, 7.7, -26.3, -21.3, 39.2, 39.45)
    B(dark, -13.4, 15.3, 2.9, 19.4, 34.5, 41.2); B(pale, -13.6, 15.5, 2.7, 19.6, 41.2, 46.9); B(roof, -13.3, 15.2, 3.0, 19.3, 46.85, 47.05)          # the fly tower: its old walls painted dark, ribbed metal over them
    X = F.wall(15.5, 11.15, 'E')
    for z in np.arange(41.6, 46.8, .4): [Y.box(p('#a9aeae', DARK), -h, h, z, z + .06, -.05, .05) for Y, h in ((X, 8.4), (F.wall(1, 2.7, 'S'), 14.5), (F.wall(1, 19.6, 'N'), 14.5))]
    for b0, b1, c0, c1, z in ((-8.2, .2, 19.3, 36.7, 36.3), (-13.4, -8.2, 19.3, 22.5, 35.3), (-31.6, -14.7, 12.5, 21.7, 29.8), (-31.6, -13.3, 7.8, 12.5, 31.3), (-31.6, -14.4, 3.5, 7.8, 28.4), (-31.6, -14.4, -2.1, 3.5, 34.8), (-31.6, -23.2, -5.9, -2.1, 31.0), (-23.2, -13.0, -4.1, -2.1, 31.4)):
        B(brick, b0, b1, c0, c1, 20.5, z); B(roof, b0 + .25, b1 - .25, c0 + .25, c1 - .25, z, z + .12)

    # ================================================================ the walls, built of plain boxes round their openings
    def skin(X, u0, u1, z0, z1, holes, d=0.0, back=-1.0):
        zs = sorted({z0, z1} | {min(max(z, z0), z1) for h in holes for z in h[2:4]})
        for a, b in zip(zs, zs[1:]):
            x = u0
            for h in sorted(h for h in holes if h[2] < b - .01 and h[3] > a + .01):
                if h[0] > x + .01: X.box(wall, x, h[0], a, b, back, d)
                x = h[1]
            if u1 > x + .01: X.box(wall, x, u1, a, b, back, d)
    def head(m, X, c, hw, z, spring, rise, d, back):
        """What closes a square hole over an arch: the wall between its curve and the hole's top, in two pieces."""
        R = (hw * hw + rise * rise) / (2 * rise); t = np.linspace(0, math.asin(min(1, hw / R)) if rise < hw - .001 else math.pi / 2, 7)
        for s in (-1, 1): X.relief(m, Polygon([(c, z)] + [(c + s * R * math.sin(x), spring + rise - R + R * math.cos(x)) for x in t] + ([(c + s * hw, spring)] if spring + rise - R + R * math.cos(t[-1]) > spring + .001 else []) + [(c + s * hw, z)]).simplify(.0005), d, back)
    def sash(X, c, hw, z0, z1, d=-.42, panes=1, rail=True):
        X.box(gl, c - hw - .1, c + hw + .1, z0, z1, -1.05, d); f = .06
        for s in (-1, 1): X.box(timber, *sorted((c + s * hw, c + s * (hw - f))), z0, z1, d - .1, d + .07)
        X.box(timber, c - hw, c + hw, z0, z0 + .07, d - .1, d + .07); X.box(timber, c - hw, c + hw, z1 - f, z1, d - .1, d + .07)
        if rail: X.box(timber, c - hw, c + hw, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, d - .1, d + .09)
        for i in range(1, panes): u = c - hw + 2 * hw * i / panes; X.box(timber, u - .02, u + .02, z0, z1, d - .1, d + .05)
    HW = .49; OUT = .1; W2 = 1.2                                                                        # the opening's half width; how far a bay stands out, and half its width
    LOWER = [(-.3, 31.2), (.0, 31.2), (.02, 31.55), (.07, 31.58), (.07, 31.72), (.14, 31.74), (.2, 31.78), (.3, 31.8), (.3, 31.88), (.36, 31.95), (.36, 31.97), (-.3, 32.02)]
    def moulding(X, path, cut=()):
        """Everything that runs along a front, stepping out round each bay: the two cornices, the architrave and the coping. cut: where a tall window
        breaks the lower cornice, which turns in on both sides of it."""
        run = [path[0]]
        for a, b in zip(path, path[1:]):
            for c in sorted(c for c in cut if a[0] < c < b[0]): sweep(trim, X, run + [(c - HW, a[1]), (c - HW, -.4)], LOWER); run = [(c + HW, -.4), (c + HW, a[1])]
            run.append(b)
        sweep(trim, X, run, LOWER)
        sweep(trim, X, path, [(-.3, 34.58), (.03, 34.58), (.04, 34.66), (.1, 34.7), (.1, 34.74), (-.3, 34.76)])
        sweep(trim, X, path, [(-.3, 35.0), (.05, 35.0), (.08, 35.18), (.32, 35.2), (.32, 35.29), (.37, 35.33), (.42, 35.4), (.42, 35.43), (-.3, 35.48)])
        sweep(trim, X, path, [(-.4, 36.05), (.03, 36.05), (.1, 36.11), (.1, 36.17), (-.4, 36.2)])
    def path(u0, u1, cs, ends=()):
        q = [(u0, 0)]
        for c in sorted(cs): q += [(c - W2, 0), (c - W2, OUT), (c + W2, OUT), (c + W2, 0)]
        return q + [(u1, 0)]
    def garland(X, c):
        """A swag of fruit and flowers between two knots, in the sunk panel under each pediment."""
        X.box(shade, c - .74, c + .74, 35.6, 36.0, -.1, .04)
        for i in range(-4, 5): berry(carve, X, c + i * .125, 35.69 + .011 * i * i, .07 - .004 * abs(i), .04, .075, 5)
        for s in (-1, 1): berry(carve, X, c + s * .62, 35.86, .085, .04, .08, 5); leaf(carve, X, (c + s * .62, 35.82), (c + s * .67, 35.62), .1, .04, .05); leaf(carve, X, (c + s * .55, 35.9), (c + s * .42, 35.97), .07, .04, .04)
    def pediment(X, c):
        D = OUT; X.relief(wall, Polygon([(c - 1.05, 36.1), (c + 1.05, 36.1), (c, 36.86)]), D - .04, -.35)
        for s in (-1, 1): X.relief(trim, Polygon([(c + s * 1.3, 36.15), (c + s * 1.02, 36.15), (c, 36.81), (c, APEX)]), D + .1, -.35); X.relief(trim, Polygon([(c + s * 1.33, 36.19), (c + s * 1.24, 36.15), (c, 36.93), (c, 37.01)]), D + .16, -.35)
        X.box(trim, c - .22, c + .22, 36.75, 37.08, -.6, -.3)
        for a in (-62, -30, 0, 30, 62): t = math.radians(a); leaf(carve, X, (c, 36.2), (c + .24 * math.sin(t), 36.2 + .42 * math.cos(t)), .12, D - .04, .06)
        for s in (-1, 1): stem(carve, X, [(c + s * x, z) for x, z in ((.1, 36.22), (.25, 36.2), (.42, 36.28), (.4, 36.4), (.29, 36.39), (.29, 36.3), (.35, 36.3))], [.03, .05, .03], D - .04, .05); stem(carve, X, [(c + s * x, z) for x, z in ((.44, 36.22), (.56, 36.19), (.66, 36.24), (.6, 36.31), (.53, 36.27))], [.03, .03], D - .04, .04)
    def hump(X, c, w=.4):
        """The half-round that stands on the parapet over each pilaster."""
        q = [(c + w * math.cos(t), 36.17 + w * .95 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]; X.relief(trim, Polygon(q), .1, -.5); i = [(c + (w - .09) * math.cos(t), 36.19 + (w - .1) * .95 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
        for h in (0, 4): X.relief(trim, Polygon(q[h:h + 5] + i[h:h + 5][::-1]), .15, .05)
        X.box(trim, c - .27, c + .27, 35.44, 36.08, -.1, .05)
    def rosette(X, c, z, r, d, n=10): berry(carve, X, c, z, r * .32, d, .07, 6); [leaf(carve, X, (c + r * .25 * math.cos(t), z + r * .25 * math.sin(t)), (c + r * math.cos(t), z + r * math.sin(t)), r * .5, d, .035) for t in np.arange(n) * 2 * math.pi / n]
    def strip(X, c):
        """The carved upright each side of an upper window: a round flower between two fans of leaves."""
        d = OUT + .0; X.box(shade, c - .175, c + .175, 32.3, 33.34, -.05, d + .012); rosette(X, c, 32.83, .17, d + .012, 8)
        for s in (-1, 1):
            z = 32.83 + s * .2
            for a in (-50, -22, 22, 50): t = math.radians(a); leaf(carve, X, (c, z), (c + .27 * math.sin(t), z + s * .27 * math.cos(t)), .09, d + .012, .045)
            leaf(carve, X, (c, z + s * .08), (c, z + s * .3), .08, d + .012, .05)
    def pilaster(X, c, h=.24):
        """Between the bays, one pilaster over another, each with a long sunk panel."""
        for z0, z1, cap in ((32.02, 34.6, False), (SILL, 31.2, True)):
            X.box(trim, c - h, c + h, z0, z1, -.1, .07); X.box(trim, c - h - .07, c + h + .07, z0, z0 + .2, -.1, .14); frame(trim, X, c - h + .07, c + h - .07, z0 + .35, z1 - (.5 if cap else .2), .03, .04, .1)
            if cap: sweep(trim, X, [(c - h, -.05), (c - h, .07), (c + h, .07), (c + h, -.05)], [(-.05, 30.9), (.02, 30.9), (.03, 30.97), (.07, 31.02), (.1, 31.1), (.1, 31.17), (-.05, 31.2)])
    def upper(X, c, glass=True, panes=1):
        """A bay's upper window under a segmental hood, between carved uprights; and over it the bracketed cornice, the garland and the pediment."""
        for s in (-1, 1):
            X.box(wall, *sorted((c + s * HW, c + s * W2)), 31.97, 35.05, -.5, OUT); X.box(trim, *sorted((c + s * (HW - .0), c + s * (W2 + .06))), 32.0, 32.2, -.1, OUT + .07); strip(X, c + s * .84)
            sweep(trim, X, [(c + s * (HW + .0) if s > 0 else c - W2, -.3), (c + s * (HW + .0) if s > 0 else c - W2, OUT), (c + W2 if s > 0 else c - HW, OUT), (c + W2 if s > 0 else c - HW, -.3)], [(-.05, 33.48), (.02, 33.48), (.03, 33.56), (.09, 33.66), (.13, 33.72), (.13, 33.76), (-.05, 33.8)])
        X.box(wall, c - HW, c + HW, 34.1, 35.05, -.5, OUT); head(wall, X, c, HW, 34.1, 33.93, .14, OUT, -.5)
        ro, r1, zc = 1.05, .86, 33.3
        for s in (-1, 1): q = np.radians(np.linspace(90, 47, 7)); X.relief(trim, Polygon([(c + s * ro * math.cos(t), zc + ro * math.sin(t)) for t in q] + [(c + s * r1 * math.cos(t), zc + r1 * math.sin(t)) for t in q[::-1]]), OUT + .07, OUT - .05); X.relief(trim, Polygon([(c + s * (ro + .05) * math.cos(t), zc + (ro + .05) * math.sin(t)) for t in q] + [(c + s * (ro - .03) * math.cos(t), zc + (ro - .03) * math.sin(t)) for t in q[::-1]]), OUT + .12, OUT - .05)
        X.relief(trim, Polygon([(c - .1, 34.1), (c + .1, 34.1), (c + .14, 34.62), (c - .14, 34.62)]), OUT + .17, 0); X.box(trim, c - .18, c + .18, 34.62, 34.78, 0, OUT + .2)
        repeat(trim, X, c - W2 - .1, c + W2 + .1, .255, lambda t, Y, s: Y.moved(turn=90).relief(t, Polygon([(0, 35.2), (OUT + .3, 35.2), (OUT + .3, 35.14), (OUT + .24, 35.08), (OUT + .1, 35.03), (0, 35.0)]), .07, -.07))
        for s in (-1, 1): X.box(trim, *sorted((c + s * .76, c + s * 1.15)), 35.44, 36.08, -.1, OUT + .05)
        garland(X, c); pediment(X, c)
        if glass: sash(X, c, HW, 32.0, 34.05, panes=panes)
        elif glass is False: X.box(wall, c - HW - .05, c + HW + .05, 31.97, 34.12, -.8, -.38)
    def lower(X, c, kind):
        """Its lower window: a round arch on leafy imposts between strips, carving in the corners over it, and a keystone."""
        for s in (-1, 1):
            X.box(wall, *sorted((c + s * .86, c + s * W2)), SILL, 31.25, -.5, OUT); X.box(trim, *sorted((c + s * HW, c + s * .86)), SILL, 30.0, -.5, .05); X.box(trim, *sorted((c + s * HW, c + s * (W2 + .05))), SILL, 28.42, -.3, OUT + .06)
            X.box(trim, *sorted((c + s * (HW - .02), c + s * .88)), 30.17, 30.23, -.45, .14); X.box(carve, *sorted((c + s * HW, c + s * .84)), 30.0, 30.17, -.45, .06); [leaf(carve, X, (c + s * x, 30.0), (c + s * x, 30.17), .1, .06, .05) for x in (.56, .67, .78)]
        X.box(shade, c - .86, c + .86, 30.9, 31.25, -.5, .0); hole = [(x, z) for x, z in arc(HW, IMPOST + .02)]
        t = np.radians(np.linspace(0, 180, 15))
        for a, b in zip(t, t[1:]):                                                                     # the arch in stones, and the wall that fills the corners behind it
            P = lambda r, x: (c + r * math.cos(x), IMPOST + .07 + r * math.sin(x)); X.relief(trim, Polygon([P(.84, a), P(.84, b), P(HW, b), P(HW, a)]), .08, -.5); X.relief(trim, Polygon([P(.86, a), P(.86, b), P(.77, b), P(.77, a)]), .13, 0); X.relief(trim, Polygon([P(.57, a), P(.57, b), P(HW, b), P(HW, a)]), .12, 0)
        for i in range(12): x = math.radians(15 * (i + .5)); berry(carve, X, c + .67 * math.cos(x), IMPOST + .07 + .67 * math.sin(x), .045, .08, .035, 5)
        for s in (-1, 1):
            X.relief(shade, Polygon([(c + s * .87, 30.3)] + [(c + s * .84 * math.cos(x), IMPOST + .07 + .84 * math.sin(x)) for x in np.linspace(.08, math.pi / 2, 7)] + [(c, 31.25), (c + s * .87, 31.25)]).simplify(.001), .0, -.5)
            stem(carve, X, [(c + s * x, z) for x, z in ((.3, 31.13), (.45, 31.1), (.58, 31.02), (.62, 30.92), (.72, 30.95), (.74, 31.06), (.66, 31.1))], [.03, .05, .04], 0, .05); stem(carve, X, [(c + s * x, z) for x, z in ((.66, 30.95), (.76, 30.84), (.8, 30.7), (.78, 30.55))], [.05, .03], 0, .05); leaf(carve, X, (c + s * .74, 31.0), (c + s * .84, 31.14), .08, 0, .05); berry(carve, X, c + s * .68, 31.03, .045, .0, .06, 5)
        X.relief(trim, Polygon([(c - .11, 30.66), (c + .11, 30.66), (c + .16, 31.22), (c - .16, 31.22)]), .2, -.4)
        if kind == 'niche': X.box(wall, c - HW - .05, c + HW + .05, SILL, 30.7, -.8, -.4)
        elif kind == 'door': sash(X, c, HW, SILL, 30.7, panes=2, rail=False); X.box(timber, c - HW, c + HW, 30.0, 30.16, -.5, -.3)
        else: sash(X, c, HW, 28.42, 30.7); X.box(trim, c - HW, c + HW, SILL, 28.45, -.6, .02)
    def tall(X, c):
        """Where the two windows were thrown into one: a slot between plain piers, blocked at its foot, which cuts the cornice."""
        for s in (-1, 1): X.box(wall, *sorted((c + s * HW, c + s * W2)), SILL, 31.97, -.5, OUT); X.box(trim, *sorted((c + s * HW, c + s * (W2 + .05))), SILL, 28.42, -.3, OUT + .06)
        X.box(wall, c - HW, c + HW, SILL, 30.1, -.8, -.3); X.box(gl, c - HW - .05, c + HW + .05, 30.1, 33.55, -1.05, -.55); X.box(wall, c - HW, c + HW, 33.55, 34.1, -.8, -.45)
        for u in (-.47, -.2, .1, .42): X.box(timber, c + u - .02, c + u + .02, 30.1, 33.55, -.6, -.5)
        for z in np.arange(30.6, 33.5, .55): X.box(timber, c - HW, c + HW, z - .012, z + .012, -.6, -.515)

    # ---------------------------------------------------------------- Exhibition Street
    L, R = [-c for c in BAYS], BAYS; C0 = 4.07; kinds = {-BAYS[4]: 'sash', -BAYS[3]: 'sash', BAYS[0]: 'niche', BAYS[1]: 'niche', BAYS[2]: 'niche', BAYS[3]: 'niche', BAYS[4]: 'door'}
    slots = [-c for c in BAYS[:3]]; holes = [(c - HW, c + HW, 32.0, 34.1) for c in L + R] + [(c - .86, c + .86, SILL, 31.25) for c in kinds] + [(c - HW, c + HW, SILL, 32.0) for c in slots]
    for u0, u1 in ((-HALF, -C0), (C0, HALF)):
        skin(E, u0, u1, 27.32, 36.1, [h for h in holes if u0 < h[0] < u1]); E.box(wall, u0, u1, 35.4, 36.1, -.45, .0)
    for c in L + R: upper(E, c, glass=c in (-BAYS[4], -BAYS[3]) or c > 7, panes=2 if c == -BAYS[4] else 1) if c not in slots else upper(E, c, glass=None)
    for c, k in kinds.items(): lower(E, c, k)
    for c in slots: tall(E, c)
    for s in (-1, 1):
        mids = [s * (BAYS[i] + BAYS[i + 1]) / 2 for i in range(4)]
        for c in mids + [s * (HALF - .36)]: pilaster(E, c); hump(E, c)
        pilaster(E, s * (C0 + .28), .16)
    for u0, u1, cs in ((-HALF, -C0, L), (C0, HALF, R)):
        moulding(E, path(u0, u1, cs), slots)
    dent = lambda X, u0, u1, d=0.0: repeat(trim, X.moved(d=d), u0, u1, .11, lambda t, Y, s: Y.box(t, -.03, .03, 31.6, 31.71, .05, .13))
    for c in L + R: [dent(E, a, b, OUT) for a, b in (((c - W2, c - HW - .05), (c + HW + .05, c + W2)) if c in slots else ((c - W2, c + W2),))]
    for s in (-1, 1):
        q = sorted([C0] + [x for c in BAYS for x in (c - W2, c + W2)] + [HALF])
        for a, b in zip(q[::2], q[1::2]): dent(E, *sorted((s * a, s * b)))

    # ---------------------------------------------------------------- the centrepiece
    c_out, pc, ph = .42, 3.2, .87                                                                         # how far it stands out; the piers' middles and half widths
    M = E.moved(d=0); E.box(wall, -C0, C0, 31.9, 36.9, -1.2, -.35); E.box(wall, -C0, C0, 27.32, 28.6, -1.2, .1)
    for s in (-1, 1):
        u0, u1 = sorted((s * (pc - ph), s * (pc + ph))); c = s * pc
        E.box(wall, *sorted((s * 1.95, s * C0)), 28.2, 31.9, -1.2, .0); E.box(wall, u0, u1, 28.2, 31.6, -.5, c_out - .03); E.box(trim, u0 - .1, u1 + .1, 28.5, 28.82, -.3, c_out + .1)
        for z0, z1 in ((28.85, 29.38), (29.41, 29.87), (29.9, 30.36), (30.39, 30.85)): E.box(wall, u0, u1, z0, z1, -.3, c_out)                 # channelled blocks
        E.box(trim, u0, u1, 30.88, 31.6, -.3, c_out); E.box(shade, c - .69, c + .69, 31.0, 31.4, 0, c_out + .01); rosette(E, c, 31.2, .18, c_out + .01, 10); frame(trim, E, c - .73, c + .73, 30.96, 31.44, .04, c_out - .05, c_out + .05)
        for k in (-1, 1): [leaf(carve, E, (c + k * .2, 31.2), (c + k * (.2 + .42 * math.cos(t)), 31.2 + .3 * math.sin(t)), .1, c_out + .01, .05) for t in (-.5, 0, .5)]; leaf(carve, E, (c + k * .64, 31.2), (c + k * .46, 31.33), .07, c_out + .01, .04); leaf(carve, E, (c + k * .64, 31.2), (c + k * .46, 31.07), .07, c_out + .01, .04)
        # the upper pier: a plinth, a shaft with a framed arabesque, and a great Composite capital
        E.box(trim, u0 - .07, u1 + .07, 32.0, 32.22, -.5, c_out + .07); E.box(wall, u0, u1, 32.22, 35.4, -.5, c_out); E.box(trim, u0 - .03, u1 + .03, 32.22, 32.46, -.3, c_out + .03); frame(trim, E, c - .6, c + .6, 32.75, 34.8, .07, c_out - .05, c_out + .06); E.box(shade, c - .46, c + .46, 32.9, 34.66, 0, c_out + .01)
        sweep(trim, E, [(u0, -.3), (u0, c_out), (u1, c_out), (u1, -.3)], [(-.05, 35.33), (.03, 35.33), (.04, 35.42), (.1, 35.5), (.1, 35.55), (-.05, 35.58)])
        Y = E.moved(u=c, d=c_out + .01)
        for k in (-1, 1):
            q = lambda *a: [(k * x, z) for x, z in a]
            for z, h in ((34.3, 1), (33.3, -1)):
                stem(carve, Y, q((.02, z), (.12, z + .1 * h), (.3, z + .12 * h), (.38, z + .0), (.32, z - .12 * h), (.2, z - .1 * h), (.2, z + .0), (.27, z + .02 * h)), [.04, .06, .03], 0, .05); leaf(carve, Y, *q((.1, z + .12 * h), (.3, z + .3 * h)), .1, 0, .05); leaf(carve, Y, *q((.3, z - .1 * h), (.4, z - .27 * h)), .08, 0, .04)
            stem(carve, Y, q((.0, 33.45), (.16, 33.56), (.28, 33.78), (.16, 34.0), (.0, 34.1)), [.05, .05], 0, .05); leaf(carve, Y, *q((.24, 33.78), (.42, 33.78)), .1, 0, .05)
        rosette(Y, 0, 33.78, .15, 0, 8); leaf(carve, Y, (0, 34.15), (0, 34.6), .12, 0, .06); leaf(carve, Y, (0, 33.4), (0, 32.95), .12, 0, .06)
        g = lambda z, k, e: [E.P(u, z, d) for u, d in ((u0 - k + e, -.3), (u1 + k - e, -.3), (u1 + k, c_out + k), (u0 - k, c_out + k))]
        loft(carve, [g(35.58, -.02, 0), g(35.9, .0, 0), g(36.15, .06, 0), g(36.32, .16, 0)]); loft(trim, [g(36.32, .2, 0), g(36.36, .25, 0), g(36.44, .25, 0)])
        for i in range(7): x = c + (i - 3) * .255; stem(trim, E, [(x, 35.58), (x, 35.72), (x + .01, 35.84), (x, 35.95)], [.16, .25, .24, .1], c_out - .02, .14); stem(shade, E, [(x, 35.6), (x, 35.8)], [.03, .02], c_out + .1, .04)
        for i in range(6): x = c + (i - 2.5) * .255; stem(trim, E, [(x, 35.75), (x, 35.95), (x + .01, 36.1), (x, 36.2)], [.12, .24, .22, .08], c_out + .0, .2)
        for k in (-1, 1): stem(trim, E.moved(u=c, d=c_out + .1), [(k * x, z) for x, z in ((.16, 36.0), (.4, 36.1), (.62, 36.24), (.8, 36.29))] + [(k * x, z) for x, z in curl(.9, 36.17, .13, 110, -1.4, 9, .25)], [.06, .09, .09, .05], 0, .13); berry(trim, E.moved(d=c_out + .1), c + k * .9, 36.17, .05, 0, .17, 6)
        b = E.moved(u=c); loft(trim, [[b.P(r * math.cos(t), z, c_out + .12 + r * .8 * math.sin(t)) for t in np.arange(8) * math.pi / 4] for r, z in ((.12, 36.1), (.2, 36.22), (.23, 36.4), (.17, 36.56), (.06, 36.64))])
        for z in (35.66, 35.74, 35.82): stem(trim, E, [(c - .2, z + .03), (c, z), (c + .2, z + .03)], [.04, .05, .04], c_out + .12, .04)
    # the two storeys' mouldings break round it
    run = [(-C0, -.3), (-C0, c_out), (-pc + ph, c_out), (-pc + ph, .12), (pc - ph, .12), (pc - ph, c_out), (C0, c_out), (C0, -.3)]
    sweep(trim, E, run, [(-.3, 31.6), (.03, 31.6), (.07, 31.63), (.07, 31.75), (.14, 31.77), (.22, 31.83), (.34, 31.86), (.34, 31.94), (.42, 32.0), (.42, 32.03), (-.3, 32.08)])
    sweep(trim, E, [(-C0 - .35, -.1), (-C0 - .35, c_out), (C0 + .35, c_out), (C0 + .35, -.1)], [(-.4, 28.2), (.05, 28.2), (.1, 28.3), (.22, 28.36), (.22, 28.43), (.3, 28.5), (-.4, 28.56)])
    top = [(-C0, -.8), (-C0, c_out - .05), (-pc + ph, c_out - .05), (-pc + ph, c_out - .17), (pc - ph, c_out - .17), (pc - ph, c_out - .05), (C0, c_out - .05), (C0, -.8)]
    sweep(trim, E, top, [(-.6, 36.44), (.02, 36.44), (.03, 36.6), (.07, 36.62), (.07, 36.72), (.16, 36.76), (.2, 36.84), (.28, 36.88), (.28, 36.92), (-.6, 36.95)]); sweep(wall, E, top, [(-.45, 36.9), (.0, 36.9), (.0, 37.42), (.05, 37.45), (.05, 37.52), (-.45, 37.54)]); E.box(wall, -C0 + .1, C0 - .1, 36.4, 36.95, -1.2, .2)
    repeat(trim, E, -C0, C0, .11, lambda t, Y, s: Y.box(t, -.03, .03, 31.65, 31.74, .15, .26) if 0 else Y.box(t, -.03, .03, 31.65, 31.74, .0, .25))
    for s in (-1, 1): repeat(trim, E, *sorted((s * (pc - ph), s * C0)), .11, lambda t, Y, s: Y.box(t, -.03, .03, 31.65, 31.74, c_out, c_out + .13))
    # four slim pilasters on brackets, a dark opening between the middle two, and garlands over
    E.box(p('#2e2620', DARK), -.5, .5, 32.1, 35.95, -.4, -.3); E.box(wall, -2.33, 2.33, 35.95, 36.5, -.6, .2); E.box(trim, -.56, -.5, 32.05, 35.95, -.4, -.1); E.box(trim, .5, .56, 32.05, 35.95, -.4, -.1); E.box(timber, -.5, .5, 34.1, 34.16, -.35, -.2)
    for u in (-1.52, -.7, .7, 1.52):
        E.box(wall, u - .2, u + .2, 33.34, 36.0, -.4, c_out); E.box(shade, u - .07, u + .07, 33.6, 35.75, 0, c_out + .012); [berry(carve, E, u, z, .045, c_out + .012, .035, 4) for z in np.arange(33.68, 35.72, .125)]
        loft(trim, [[E.P(u + x * k, z, y) for x, y in ((-1, -.3), (1, -.3), (1, f), (-1, f))] for k, z, f in ((.05, 32.2, -.1), (.16, 32.42, .2), (.22, 32.62, c_out), (.24, 32.66, c_out + .06), (.24, 32.8, c_out + .06), (.2, 32.84, c_out + .02), (.2, 33.16, c_out + .02), (.27, 33.24, c_out + .1), (.27, 33.34, c_out + .1))])
        for i in range(-1, 2): leaf(carve, E, (u + i * .12, 36.0), (u + i * .14, 36.3), .14, c_out - .02, .1); leaf(carve, E, (u + i * .1, 36.1), (u + i * .15, 36.42), .1, c_out, .1)
        E.box(trim, u - .27, u + .27, 36.4, 36.47, -.2, c_out + .1)
    for i in range(-4, 5): berry(carve, E, i * .11, 36.16 + .008 * i * i, .06, .2, .07, 5)
    [leaf(carve, E, (k * .1, 36.3), (k * .45, 36.45), .1, .2, .05) for k in (-1, 1)]
    loft(carve, [[E.P(r * math.cos(t), z, .05 + r * .8 * math.sin(t)) for t in np.arange(8) * math.pi / 4] for r, z in ((.2, 32.05), (.34, 32.2), (.4, 32.42), (.36, 32.52), (.42, 32.6))])       # a basket at the foot of it
    for i in range(7): berry(carve, E, -.3 + i * .1, 32.64, .06, .15, .08, 5)
    # the arch below: a fan window like a peacock's tail, a balustrade across its foot with a bust on the pedestal, and two muses in the corners
    zc, ri, ro = 29.35, 1.66, 2.06; t = np.radians(np.linspace(0, 180, 25)); P = lambda r, x: (r * math.cos(x), zc + r * math.sin(x))
    for a, b in zip(t, t[1:]): E.relief(trim, Polygon([P(ro, a), P(ro, b), P(ri, b), P(ri, a)]), .14, -.6); E.relief(trim, Polygon([P(ro, a), P(ro, b), P(ro - .1, b), P(ro - .1, a)]), .2, 0); E.relief(trim, Polygon([P(ri + .09, a), P(ri + .09, b), P(ri, b), P(ri, a)]), .19, 0)
    for s in (-1, 1):
        E.box(trim, *sorted((s * ri, s * ro)), 28.5, zc, -.6, .14); E.box(trim, *sorted((s * (ri - .03), s * (ro + .05))), zc - .12, zc, -.5, .22)
        E.relief(wall, Polygon([(s * 2.33, zc)] + [(s * 2.04 * math.cos(x), zc + 2.04 * math.sin(x)) for x in np.linspace(.0, math.pi / 2, 9)] + [(0, 31.65), (s * 2.33, 31.65)]).simplify(.001), .0, -.6)
    E.relief(trim, Polygon([(-.12, 30.95), (.12, 30.95), (.2, 31.62), (-.2, 31.62)]), .34, -.2); stem(trim, E, [(0, 31.05), (0, 31.55)], [.1, .16], .34, .05); E.box(trim, -.24, .24, 31.52, 31.66, 0, .4)
    fan = E.moved(d=-.5); lead, amber, teal = p('#5b4a3c'), p('#c8a62c', GLASS), p('#5d9c86', GLASS)
    E.box(lead, -ri, ri, 28.6, zc, -.9, -.52); fan.relief(lead, Polygon([P(ri + .03, x) for x in t]), 0, -.4)
    for i in range(9):
        x = math.radians(10 + 20 * i); cx, cz = P(1.32, x); fan.relief(amber, Polygon([(cx + .2 * math.cos(q), cz + .2 * math.sin(q)) for q in np.arange(12) * math.pi / 6]), .04, -.1); [fan.relief(lead, Polygon([(cx + r1_ * math.cos(q + g_), cz + r1_ * math.sin(q + g_)) for q, r1_ in zip(np.arange(8) * math.pi / 4, (.055, .035) * 4)]), .07, 0) for g_ in (0,)]
        n = np.array([math.cos(x), math.sin(x)]); m = np.array([-n[1], n[0]]); q = lambda r, h: (r * n[0] + h * m[0], zc + r * n[1] + h * m[1])
        fan.relief(teal, Polygon([q(.58, -.07), q(.9, -.135), q(1.0, -.11), q(1.06, 0), q(1.0, .11), q(.9, .135), q(.58, .07)]), .04, -.1); cx, cz = q(.95, 0); fan.relief(lead, Polygon([(cx + .035 * math.cos(y), cz + .035 * math.sin(y)) for y in np.arange(6) * math.pi / 3]), .07, 0)
    fan.relief(p('#2a2420', DARK), Polygon([P(.46, x) for x in t[::2]]), .05, -.1)
    E.box(trim, -ri, ri, 29.18, 29.3, -.3, .1); E.box(trim, -ri, ri, 28.55, 28.72, -.5, .1)
    bal = lambda t, Y, s: loft(t, [[Y.P(r * math.cos(a), z, -.08 + r * math.sin(a)) for a in (np.arange(6) + .5) * math.pi / 3] for r, z in ((.06, 28.72), (.06, 28.77), (.035, 28.8), (.07, 28.92), (.03, 29.08), (.055, 29.14), (.055, 29.19))])
    for u0, u1 in ((-ri, -.28), (.28, ri)): repeat(trim, E, u0 + .03, u1 - .03, .165, bal)
    E.box(trim, -.27, .27, 28.55, 29.36, -.3, .16); E.box(trim, -.33, .33, 29.36, 29.46, -.3, .22); frame(trim, E, -.2, .2, 28.75, 29.25, .03, .1, .2); bronze = p('#4f5f58')
    o = E.moved(d=-.04); ringo = lambda a, b, z, dy=0: [o.P(a * math.cos(x), z, dy + b * math.sin(x)) for x in np.arange(10) * math.pi / 5]
    loft(bronze, [ringo(.1, .1, 29.46), ringo(.09, .09, 29.52), ringo(.22, .13, 29.58), ringo(.26, .14, 29.7), ringo(.2, .12, 29.78), ringo(.075, .08, 29.84), ringo(.075, .085, 29.92, .01), ringo(.11, .13, 29.98, .02), ringo(.125, .15, 30.08, .01), ringo(.115, .14, 30.17, 0), ringo(.06, .07, 30.23, -.01)]); leaf(bronze, o, (0, 30.1), (0, 30.0), .05, .14, .04)
    flesh = p('#c6ab7d')
    def muse(s):
        """A muse leaning along the arch, bare to the hip, her drapery falling away behind her down the curve. The south one holds a long-necked fiddle
        across her; the north one lifts an arm behind her head, and has something in her other hand that the photographs do not make out."""
        G = E.moved(u=s * 1.86, w=30.9, d=.03); limb = lambda pts, w, d, h: stem(flesh, G, [(s * x, z) for x, z in pts], w, d, h)
        limb([(.06, .2), (.17, -.02), (.2, -.28), (.12, -.52), (.1, -.72)], [.1, .22, .2, .14, .05], 0, .1); limb([(.13, .24), (.27, .1), (.3, -.14), (.26, -.36)], [.05, .1, .09, .04], 0, .08)          # the cloth behind
        limb([(-.02, .6), (-.0, .46), (.02, .3), (.03, .16), (.04, .02)], [.13, .25, .21, .17, .25], .04, .15)                                                 # shoulders, waist and hips
        limb([(.05, .06), (-.07, -.05), (-.14, -.2)], [.19, .17, .12], .07, .14); limb([(-.14, -.17), (-.04, -.35), (.06, -.55), (.05, -.64)], [.12, .11, .07, .05], .07, .1)                # the near leg
        limb([(.1, .0), (.08, -.22), (.14, -.44), (.15, -.58)], [.18, .15, .1, .05], .03, .11); [limb(q, [.03, .03], .1, .05) for q in ([(.13, .02), (.02, -.02), (-.1, -.12)], [(.14, -.08), (.05, -.16), (-.02, -.3)])]          # the other, and folds
        limb([(-.02, .56), (-.03, .66)], [.08, .07], .07, .07); berry(flesh, G, s * -.03, .74, .075, .04, .16, 8, .095); berry(flesh, G, s * .03, .77, .06, .03, .12, 6)                   # head and knotted hair
        if s < 0:
            limb([(.09, .54), (.17, .36), (.1, .22)], [.08, .07, .05], .06, .1); limb([(-.1, .54), (-.24, .42), (-.32, .5)], [.08, .07, .04], .08, .09)
            G.relief(flesh, Polygon([(s * x, z) for x, z in ((.2, .12), (.11, .1), (.02, .18), (.0, .25), (-.06, .29), (-.03, .36), (.05, .34), (.13, .3), (.2, .22))]).simplify(.001), .25, .1); limb([(-.02, .31), (-.42, .56)], [.05, .035], .2, .05); limb([(-.4, .53), (-.47, .61)], [.07, .05], .18, .06)
        else:
            limb([(.08, .55), (.2, .44), (.24, .6), (.14, .74)], [.08, .08, .07, .04], .07, .1); limb([(.14, .74), (.26, .72), (.34, .56), (.33, .36), (.26, .2)], [.04, .05, .06, .05, .03], .02, .08)
            limb([(-.1, .54), (-.2, .4), (-.3, .5)], [.08, .07, .04], .08, .09); limb([(-.24, .48), (-.38, .54), (-.5, .55)], [.09, .06, .02], .08, .08)
    muse(-1); muse(1)

    # the neon, lit at night: a crown, HER across, MAJESTY'S down, on a blade that stands out from the front
    board, edge, redneon, whiteneon, green, lamp = p('#d9c9a2'), p('#b9bda6'), p('#ff6a3c', LIT), p('#dcd0ff', LIT), p('#6dffa0', LIT), p('#fff0c8', LIT); H0, H1 = .8, 1.62
    G = E.moved(turn=90); G.box(board, H0, H1, 31.0, 36.85, -.13, .13); G.box(board, H0 - .06, H1 + .1, 36.8, 37.46, -.2, .2); G.relief(board, Polygon([(H0, 31.0), (H1, 31.0), (H1 - .1, 30.86), (H0 + .1, 30.86)]), .13, -.13)
    for z in np.arange(31.2, 36.7, .3): E.box(edge, -.1, .1, z, z + .26, H1 - .02, H1 + .05)
    for z in (32.0, 34.0, 36.2): E.box(p('#8f8b82', DARK), -.03, .03, z, z + .06, -.3, H0)
    for side_ in (1, -1):
        Y = E.moved(turn=90 * side_); m = (H0 + H1) / 2 * side_
        for i, ch in enumerate("MAJESTY'S".replace("'", '')): z = 36.15 - i * .655; letters(redneon, lambda x, z=z: Y.moved(u=m + x, w=z), ch, .5, .1, .19, w=.13, serif=False)
        Y.relief(redneon, Polygon([(m + .28, 31.95), (m + .34, 31.95), (m + .3, 31.8)]), .19, .1)
        letters(whiteneon, lambda x: Y.moved(u=m + x, w=36.95), 'HER', .36, .17, .26, gap=.12, w=.13, serif=False)
        crown = p('#b3232a'); q = [(-.3, 37.5), (.3, 37.5), (.33, 37.62), (.4, 37.92), (.28, 38.08), (.1, 38.02), (0, 38.12), (-.1, 38.02), (-.28, 38.08), (-.4, 37.92), (-.33, 37.62)]
        Y.relief(crown, Polygon([(m + x, z) for x, z in q]), .14, 0); [stem(green, Y, [(m + x, z) for x, z in l], [.035, .035], .14, .05) for l in (q[3:] + [q[0]], [(-.33, 37.6), (.33, 37.6)], [(-.3, 37.5), (.3, 37.5)])]; berry(green, Y, m, 38.2, .07, 0, .12, 6); [berry(redneon, Y, m + x, 37.78, .05, .14, .05, 5) for x in (-.2, 0, .2)]
    pole = p('#e6e6e2', DARK)
    for u in (-3.3, 0, 3.3): v = E.P(u, 0, -1.6) - F.O; F.plan(pole, [(float(v @ F.B) + .07 * math.cos(x), float(v @ F.A) + .07 * math.sin(x)) for x in np.arange(6) * math.pi / 3], 35.0, 44.0, taper=.6); berry(pole, E, u, 44.05, .09, -1.65, .12, 6)

    # ---------------------------------------------------------------- Little Bourke Street: one bay like those, then plainer ones
    first = FRONT - 4.1; plain = [first - 4.2 * i for i in range(1, 8)]; AU = (32.0, 34.1); hole2 = [(first - HW, first + HW, *AU), (first - .86, first + .86, SILL, 31.25)] + [h for c in plain for h in ((c - .45, c + .45, 32.1, 34.0), (c - .45, c + .45, 28.5, 30.6))]
    skin(S, WEST, FRONT - .02, 27.1, 36.1, hole2); [S.box(wall, u0, u1, z, 27.1, -1.0, 0) for u0, u1, z in ((WEST, -3.0, 25.0), (-3.0, 6.0, 25.7), (6.0, 17.0, 26.4))]; upper(S, first, glass=False); lower(S, first, 'sash'); moulding(S, path(WEST, FRONT, [first])); dent(S, first - W2, first + W2, OUT); dent(S, first + W2, FRONT); dent(S, WEST, first - W2)
    for c in [FRONT - .45] + [(a + b) / 2 for a, b in zip([first] + plain, plain)] + [WEST + .5]: pilaster(S, c, .26 if c < FRONT - 1 else .36); hump(S, c, .4)
    for c in plain:
        head(wall, S, c, .45, 34.0, 33.8, .18, 0, -.5); head(wall, S, c, .45, 30.6, 30.14, .449, 0, -.5); sash(S, c, .45, 32.1, 33.98); sash(S, c, .45, 28.5, 30.58)
        for s in (-1, 1):
            for z in (33.45, 29.95): S.box(trim, *sorted((c + s * .47, c + s * 1.82)), z, z + .08, -.1, .05); S.box(trim, *sorted((c + s * .45, c + s * 1.84)), z + .08, z + .2, -.1, .11)
        for zc_, r0, r1, a0_, a1_ in ((30.14, .5, .72, 0, 180), (33.3, .74, .92, 47, 133)):
            x = np.radians(np.linspace(a0_, a1_, 11)); [S.relief(trim, Polygon([(c + r1 * math.cos(a), zc_ + r1 * math.sin(a)), (c + r1 * math.cos(b), zc_ + r1 * math.sin(b)), (c + r0 * math.cos(b), zc_ + r0 * math.sin(b)), (c + r0 * math.cos(a), zc_ + r0 * math.sin(a))]), .09, -.05) for a, b in zip(x, x[1:])]
        for z in (30.6, 34.02): S.relief(trim, Polygon([(c - .09, z), (c + .09, z), (c + .13, z + .42), (c - .13, z + .42)]), .16, -.1)
    B(wall, WEST - .08, WEST + .5, SOUTH + .02, SOUTH + 6, 24, 36.1)

    # ================================================================ the awning, its edge hung with a fringe and a row of bulbs, and the street floor of brown tiles
    fascia, soffit, fringe, tile, tile2, door, sign = p('#dcc08c'), p('#8d8878', DARK), p('#8f9492'), p('#635850'), p('#544b45'), p('#674536'), p('#3a2a24'); glass = p('#222a30', GLASS); gilt = p('#bfa468'); D4 = 4.0
    def awning(X, u0, u1, z, d):
        X.box(soffit, u0, u1, z - .32, z - .1, 0, d - .12); X.box(fascia, u0, u1, z - .5, z, d - .15, d); X.box(fascia, u0, u1, z - .05, z + .04, d - .2, d + .08); X.box(fascia, u0, u1, z - .53, z - .46, d - .2, d + .06)
        repeat(fringe, X.moved(d=d - .05), u0, u1, .2, lambda t, Y, s: Y.relief(t, Polygon([(-.085, z - .5), (.085, z - .5), (.085, z - .6), (0, z - .68), (-.085, z - .6)]), .02, -.02))
        n = round((u1 - u0) / .5); [berry(lamp, X, u0 + (u1 - u0) * (i + .5) / n, z - .57, .045, d - .2, .07, 4) for i in range(n)]
    awning(E, -HALF - 3.6, HALF, AWN, D4)
    for u0, u1, z in ((17.0, FRONT + 3.8, AWN), (6.0, 17.0, 26.9), (-3.0, 6.0, 26.2), (WEST, -3.0, 25.5)): awning(S, u0, u1 if u1 < 20 else FRONT, z, 3.6)
    stay = p('#cdb484', DARK)
    for u in (-22.45 - 1.5, -16.3, -3.4, 3.4, 12.2, 23.6): stay.beam(E.P(u, 29.6, .1), E.P(u + .9, AWN, 2.6), E.U, .06, .06)
    lines = [-HALF + .35] + [-(BAYS[i] + BAYS[i + 1]) / 2 for i in (3, 2, 1, 0)] + [-C0, C0] + [(BAYS[i] + BAYS[i + 1]) / 2 for i in range(4)] + [HALF - .35]
    E.box(tile2, -HALF, HALF, GROUND, 27.3, -1.0, -.25)
    for u in lines: E.box(tile, u - .36, u + .36, GROUND, 27.25, -.5, .1); E.box(tile, u - .4, u + .4, GROUND, 24.05, -.4, .14); E.box(tile, u - .42, u + .42, 26.65, 26.8, -.4, .17)
    for a, b in zip(lines, lines[1:]):
        c, h = (a + b) / 2, (b - a) / 2 - .36
        E.box(tile, c - h, c + h, 26.95, 27.3, -.4, .0); E.box(glass, c - h + .1, c + h - .1, 26.1, 26.9, -.6, -.15)
        for i in range(1, 7): u = c - h + .1 + (2 * h - .2) * i / 7; E.box(tile2, u - .015, u + .015, 26.1, 26.9, -.3, -.12)
        floor = 23.75 if c < -4 else 23.3 if c < 10 else 23.1
        if c < -5 or c > 20:                                                                            # the theatre's doors, in pairs, and the stage door at the far end
            k = 3 if c < -5 and c > -17 else 1 if c > 20 else 2; w = (2 * h - .2) / k if c < 20 else 1.5
            for i in range(k):
                x = c - h + .1 + w * (i + .5)
                E.box(door, x - w / 2 + .03, x + w / 2 - .03, floor, 26.0, -.5, -.12); [E.box(glass, *sorted((x + s * .09, x + s * (w / 2 - .12))), floor + .75, 25.85, -.4, -.08) for s in (-1, 1)]; E.box(gilt, x - w / 2 + .1, x + w / 2 - .1, floor + 1.05, floor + 1.1, -.1, -.03); E.box(gilt, x - w / 2 + .06, x + w / 2 - .06, floor, floor + .3, -.3, -.09)
            if c > 20: E.box(tile, c - h + 1.7, c + h, GROUND, 26.0, -.4, -.05)
            if -17 < c < -5: E.box(sign, c - h + .05, c + h - .05, 26.02, 26.62, -.2, .02); frame(gilt, E, c - h + .05, c + h - .05, 26.02, 26.62, .035, .0, .05)
        else:
            E.box(tile, c - h, c + h, GROUND, 24.6 if c > 4 else 23.9, -.4, -.05); E.box(tile, c - h, c + h, 26.0, 26.15, -.4, -.05)
            w = h if abs(c) < 1 else .95; E.box(glass, c - w + .1, c + w - .1, 23.9, 26.0, -.5, -.1); [E.box(tile, *sorted((c + s * w, c + s * h)), 23.9, 26.0, -.4, -.05) for s in (-1, 1)] if w < h else None
    S.box(tile2, WEST, -2.9, 20.3, 25.2, -1.1, -.2); S.box(tile2, -2.9, 6.1, 20.3, 25.9, -1.1, -.2); S.box(tile2, 6.1, 17.1, 20.3, 26.6, -1.1, -.2); S.box(tile2, 17.1, FRONT - .3, 20.3, 27.3, -1.1, -.2)
    for i, c in enumerate([FRONT - .36] + [(a + b) / 2 for a, b in zip([first] + plain, plain)] + [WEST + .4]):
        z = 27.2 if c > 17 else 26.5 if c > 6 else 25.8 if c > -3 else 25.1; S.box(tile, c - .36, c + .36, 20.3, z, -.5, .1); S.box(tile, c - .42, c + .42, z - .5, z - .36, -.4, .17)
    for c in [first] + plain: z = 26.9 if c > 17 else 26.2 if c > 7 else 25.5 if c > -2 else 24.8; S.box(glass, c - 1.3, c + 1.3, z - 2.6, z - .2, -.6, -.1); S.box(tile, c - 1.3, c + 1.3, z - .9, z - .8, -.4, -.05); S.box(tile, c - .04, c + .04, z - 2.6, z - .9, -.4, -.05)
    return rooted(p.models("Her Majesty's Theatre"), 22.02, 20.5)
