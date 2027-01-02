"""The Palais Theatre on the Lower Esplanade, St Kilda (Henry E. White, 1927), next to Luna Park: hand-built as painted pieces (cities/painted.py), the lattice round
its windows drawn by the app as a picture (pictures.py).

A hall 70 m long of rendered concrete behind a front made to be seen from the beach: two square towers with eight-sided zinc domes and spires, each with four little
temples of pilasters, broken scrolls and rosettes about its belfry and a pointed block on each corner; between them, 3 m back, a wall that is one great signboard, its
curved head stepping up to a shield, PALAIS THEATRE in neon along the curve, and under an arched moulding five tall windows framed in lattice, the middle three
standing on roundels of a twelve-pointed star. Before them a glazed room with three round heads sits on the balcony, over a deep awning and five pairs of doors. Three
shallow barrel roofs step down toward the sea, and where they step a buttress with a curled head stands on the long side.

Sources
  Three photographs on Wikimedia Commons solved together for their cameras: "Palais Theatre St Kilda 2025", square to the front; "Palais Theatre - St. Kilda" and "Palais Theatre at
    St Kilda", along Cavell Street. With "Palais Theatre, St Kilda" (2012) for the tower's head and the neon alight, "Palais Theatre at night" (2008), and "Palais Theatre St Kilda 2018".
  Vicmap's aerial photograph (State of Victoria, CC BY 4.0) for the roofs, the towers' spacing and the length: OpenStreetMap's outline (ODbL), which gives the place and the bearing, takes in
    a low wing at the back and is 1.5 m wide of the walls. The aerial leans tall things 0.3 m to the east for each metre of their height.
  Wikipedia and the St Kilda Historical Society for the history, and for the walls repainted in 2017 in their first sand colour.

Measured: the front to about 0.1 m and the side facing Luna Park to about 0.3 m, both scaled by the towers' spacing from the air, so that every length may be out together by 2 in 100.
Two checks the sum did not use: the solved lens of the 2025 photograph is its phone's own within 2 in 100, and the back wall falls where the aerial has it. Estimated: how far parts stand out;
how high the two front roofs rise in the middle; the side away from Luna Park, drawn as its other side with the low building the aerial shows against it; the back; the blind arches
behind the glazed room, hidden now. Left out: posters, whose frames stand empty, and the fire stair of 2018 on the far side.
"""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box as rect
from cities import painted
from cities.painted import Paint, DARK, GLASS, LIT
from cities.classical import Frame, gon
from cities.melbourne_forum import loft, repeat
from cities.melbourne_regent import GLYPH, STEMS, berry, letters, sweep
from cities.melbourne_little_bourke import arc, baluster, head, moulding, ring, sash, skin
from cities.melbourne_cohen_place import blob
from cities.sydney_landmarks import UP, wind_outward
from pictures import Canvas, Place, hang

LON, LAT, AXIS = 144.975987, -37.867591, 23.92            # the middle of the mapped outline; +a runs out of the front, north-north-east; +b is to the left of someone facing it
GROUND = 5.05                                            # the pavement at the doors (m AHD); every level below is above it
FRONT, WALL, H, INNER, BACK = 38.8, 35.75, 16.25, 9.75, -31.6          # the towers' face; the wall between them; half the width; the towers' inner sides; the back wall
TB, TA, HT = 13.0, 35.53, 3.26                           # a tower's middle, across and along, and half its side
CHANNELLED = getattr(painted, 'CHANNELLED', DARK)
ROW = 36
_F = Frame(LON, LAT, AXIS)
PLACES = [Place('lattice', tuple((_F.O + _F.A * WALL)[:2]), GROUND + 8.9, .03)]
SIGN = [('P', -9.45, -8.4), ('A', -8.6, -6.9), ('L', -6.9, -5.68), ('A', -5.55, -3.98), ('I', -3.8, -3.3), ('S', -3.2, -1.95), ('T', -.5, .87), ('H', .95, 2.25), ('E', 2.5, 3.52), ('A', 3.68, 5.48), ('T', 5.36, 6.76), ('R', 6.78, 8.02), ('E', 8.26, 9.38)]          # the neon's letters, each from u to u


def pictures():
    c = Canvas(17.36, .31, 88, '#bfa276', 0, repeat=True)
    for i in range(-30, 31):          # a lattice of bars one way over the other, and in each opening a small stud
        u = i * .31; [c.line('#d4b98e', [(u - .31, -.31 if e > 0 else .62), (u + .62, .62 if e > 0 else -.31)], .062, 1) for e in (-1, 1)]; [c.patch('#cbaf82', Point(u + x, y).buffer(.04, quad_segs=2), .7) for x, y in ((.155, 0), (0, .155), (.155, .31))]
    return {'lattice': c}


def arch_z(u, top, r): return top - r + math.sqrt(r * r - u * u)


def palais():
    F = _F; p = Paint(seen=1.2); N = lambda b, a, side: F.wall(b, a, side, GROUND); pair = (-1, 1); G = GROUND
    wall, trim, shade = p('#cbb18a'), p('#d3bd99'), p('#a68f6c'); side, sideshade = p('#c8ae88', DARK), p('#aa9270', DARK); base = p('#c8ae88', CHANNELLED); zinc, roof, lead = p('#87939a', DARK), p('#aab4b9', DARK), p('#6f7a80', DARK)
    glass, sky, iron, dark, black = p('#3a444a', GLASS), p('#46545c', GLASS), p('#3d4146'), p('#26241f', DARK), p('#1d1c1b'); white, neon, rim = p('#f3efe4', LIT), p('#fff1ea', LIT), p('#d9694a', LIT); bulb, chrome, timber = p('#ffe2ae', LIT), p('#9a9c9c'), p('#4c3628')
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), G + z0, G + z1)
    def vault(m, pts, a0, a1, foot):
        """A barrel roof as wedges, each a slab of four corners from the slope down to `foot`, so that it holds its shape from far off."""
        q = [(-b, z) for b, z in pts] + [(b, z) for b, z in pts[::-1][1:]]
        for (b0, z0), (b1, z1) in zip(q, q[1:]): v = np.array([F.O + F.B * b + F.A * a + UP * (G + z) for a in (a0, a1) for b, z in ((b0, foot), (b1, foot), (b1, z1), (b0, z0))]); m.add(v, wind_outward(v, np.array([(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)])))

    # ================================================================ what stands behind: three halls stepping down, the low wing at the back
    R1 = [(16.45, 19.9), (15, 20.7), (12, 22.0), (8, 23.2), (4, 24.0), (0, 24.3)]; R2 = [(16.45, 17.65), (15, 18.9), (12, 20.6), (8, 22.0), (4, 22.9), (0, 23.2)]; R3 = [(16.3, 13.8), (15.5, 15.6), (14.5, 17.0), (12.5, 18.8), (9, 20.4), (5, 21.4), (0, 21.8)]
    B(side, -INNER, INNER, 31.9, WALL - .6, -2, 20.0); B(side, -H + .9, H - .9, 14.0, 32.4, -2, 19.6); B(side, -H + .9, H - .9, -18.6, 14.0, -2, 17.4); B(side, -H + .9, H - .9, BACK + .3, -18.6, -2, 13.5)
    vault(roof, R1, 13.9, 32.2, 19.5); vault(roof, [(9.7, 21.6), (8, 23.2), (4, 24.0), (0, 24.3)], 32.2, WALL - .5, 19.9); vault(roof, R2, -15.1, 13.4, 17.3); vault(roof, R3, BACK - .1, -15.5, 13.4)
    for a, top, mid in ((13.65, 21.0, 24.9), (-15.3, 20.1, 24.2)): vault(roof, [(b, mid - (mid - top) * (b / 15.9) ** 2) for b in (15.9, 13, 10, 6.5, 3, 0)], a - .25, a + .25, 13.4 if a < 0 else 17.3)          # the arched parapets where the roofs step
    B(side, -H + .3, H - .3, BACK, BACK + .5, -2, 13.6); vault(side, [(b - .2, z - .15) for b, z in R3[:-1]] + [(0, 21.6)], BACK, BACK + .35, 13.3); B(roof, -5.5, 6.0, -28, -19.5, 21.3, 22.0)
    for b, w in ((-5.4, .5), (-1.2, .35), (.8, .35), (4.5, .35)): B(lead, b, b + w, -28.1, -19.4, 21.35, 22.08)
    B(lead, -6, 1.5, 11.0, 13.0, 22.6, 23.9); B(roof, -5, -1, 10.8, 12.6, 23.3, 24.4); [B(lead, 1.1, 1.5, a, a + .9, 22.95 if a < 13 else 24.15, 23.35 if a < 13 else 24.42) for a in (29, 24, 19, 7.5, 2.5, -2.5, -7.5, -12)]
    B(side, 11.2, 16.3, -45, BACK, -2, 7.6); B(roof, 11.4, 16.1, -44.8, BACK, 7.55, 7.68); B(side, -12, 11.2, -38.5, BACK, -2, 4.3); B(roof, -11.8, 11.2, -38.3, BACK, 4.25, 4.38); B(side, -18.7, -H + .1, 5.8, 28.5, -2, 8.0); B(roof, -18.5, -H, 6, 28.3, 7.95, 8.1); B(side, -18.3, -H + .1, 29.5, 32.1, -2, 6.5)
    Y = N(16.3, 0, 'E')
    for a, w, z0, z1 in ((-32.7, .6, 5.6, 6.9), (-34.5, .9, 5.6, 6.9), (-37, .9, 5.6, 6.9), (-40, .9, 5.6, 6.9), (-33, .9, 0, 2.6), (-36, 1.4, 2.6, 3.1)): Y.box(glass, a - w / 2, a + w / 2, z0, z1, -.1, .03)

    # ================================================================ the long sides
    HEAD = [(2.28, 19.95), (1.45, 20.4), (1.15, 20.95), (.95, 21.0), (.75, 21.32), (.3, 21.56), (0, 21.6)]; HEAD = HEAD + [(-u, z) for u, z in HEAD[::-1][1:]]
    def hood(X, u, z, w, d=-.45, sill=None):
        """A window's head on two little brackets: a shelf, a wave over it broken by a leaf-shaped finial."""
        X.box(trim, u - w, u + w, z, z + .13, d - .1, d + .34)
        for e in pair: X.relief(trim, Polygon([(u + e * w, z + .13), (u + e * w, z + .25), (u + e * w * .6, z + .42), (u + e * w * .25, z + .62), (u, z + .62), (u, z + .13)]), d + .24, d - .1); X.box(trim, u + e * w * .78 - .07, u + e * w * .78 + .07, z - .35, z, d - .1, d + .16)
        loft(trim, [[X.P(u + r * math.cos(t), z + h, d + .1 + r * math.sin(t)) for t in np.arange(6) * math.pi / 3] for r, h in ((.1, .55), (.06, .68), (.14, .8), (.1, .98), (.02, 1.18))])
        if sill is not None: X.box(trim, u - w * .8, u + w * .8, sill - .14, sill, d - .1, d + .24); X.relief(trim, Polygon([(u - w * .55, sill - .14), (u - w * .2, sill - .42), (u + w * .2, sill - .42), (u + w * .55, sill - .14)]), d + .15, d - .1)
    for s in pair:
        X = N(s * H, 0, 'E' if s > 0 else 'W'); k = s; box = lambda m, a0, a1, z0, z1, d0, d1: X.box(m, min(k * a0, k * a1), max(k * a0, k * a1), z0, z1, d0, d1)
        # each stretch: where it runs, its eave, its piers, and its windows in rows (middles, half width, sill, head)
        for a0, a1, eave, piers, rows in ((32.2, 14.6, 19.9, [(28.1, 27.4), (23.45, 22.8), (18.9, 18.25)], [((30.7, 26.1, 21.55, 17.1), .45, 15.1, 16.4, 'eared'), ((30.65, 26.05, 21.6, 17.0), .62, 5.85, 7.75, 'hood')]),
                                          (10.05, -14.7, 17.65, [(10 - 4.05 * i - 3.37, 10 - 4.05 * (i + 1)) for i in range(5)], [(tuple(9.35 - 4.05 * i for i in range(6)), .43, 10.85, 12.05, 'small')]),
                                          (-19.0, -31.6, 13.8, [(-21.7, -22.5), (-26.2, -26.9), (-31.0, -31.6)], [((-19.9, -24.2), .42, 7.5, 8.7, None), ((-28.6,), .7, 7.4, 9.3, 'hood')])):
            holes = [[(k * c + w, z0), (k * c + w, z1), (k * c - w, z1), (k * c - w, z0)] for cs, w, z0, z1, _ in rows for c in cs]; u0, u1 = sorted((k * a0, k * a1)); skin(side, X, u0, u1, 5.6, eave - 1.0, holes, -.45, -.75)
            box(side, a0, a1, eave - 1.1, eave - .08, -.75, 0); box(trim, a0, a1, eave - .28, eave - .12, -.3, .1); box(trim, a0, a1, eave - .13, eave + .02, -.3, .22); [box(side, q0, q1, 5.6, eave - 1.0, -.5, 0) for q0, q1 in piers]
            for cs, w, z0, z1, kind in rows:
                for i, c in enumerate(cs):
                    u = k * c; X.box(glass if kind != 'hood' or i == 0 else side, u - w, u + w, z0, z1, -.75, -.62 if kind != 'hood' or i == 0 else -.53); f = .17
                    if kind != 'hood' or i == 0: X.box(iron, u - .025, u + .025, z0, z1, -.65, -.58); X.box(iron, u - w, u + w, (z0 + z1) / 2 - .025, (z0 + z1) / 2 + .025, -.65, -.58)
                    for e in pair: X.box(trim, u + e * (w + f / 2) - f / 2, u + e * (w + f / 2) + f / 2, z0, z1, -.5, -.38)
                    X.box(trim, u - w - f - .06, u + w + f + .06, z0 - .15, z0, -.5, -.33)
                    if kind == 'eared': X.relief(trim, Polygon([(u - w - .24, z1), (u + w + .24, z1), (u + w + .24, z1 + .2), (u + w * .5, z1 + .2), (u, z1 + .36), (u - w * .5, z1 + .2), (u - w - .24, z1 + .2)]), -.35, -.5)
                    elif kind == 'hood': hood(X, u, z1 + .75, w + .42)
                    elif kind == 'small': X.box(trim, u - w - f, u + w + f, z1, z1 + .15, -.5, -.38); hood(X, u, z1 + .5, w + .3)
                    else: X.box(trim, u - w - f, u + w + f, z1, z1 + .15, -.5, -.38)
        for c in (12.32, -16.85):          # the buttresses where the roofs step
            Z = N(s * H, c, 'E' if s > 0 else 'W'); skin(side, Z, -2.28, 2.28, 5.6, 19.95, [[(.45, 11.0), (.45, 12.45), (-.45, 12.45), (-.45, 11.0)]], .22, -.4); Z.relief(side, Polygon([(2.28, 19.95)] + HEAD[1:-1] + [(-2.28, 19.95)]), .22, -.55)
            Z.box(glass, -.45, .45, 11.0, 12.45, -.4, -.1); Z.box(iron, -.025, .025, 11, 12.45, -.12, -.05); [Z.box(trim, e * .54 - .09, e * .54 + .09, 11, 12.45, .15, .3) for e in pair]; hood(Z, 0, 13.0, .85, .2, 10.95)
            for a, b in zip(HEAD, HEAD[1:]): Z.relief(trim, Polygon([a, b, (b[0] * .955, b[1] - .16), (a[0] * .955, a[1] - .16)]), .29, .2) if math.hypot(a[0] - b[0], a[1] - b[1]) > .25 else None
            Z.relief(trim, Polygon([(0, 18.6), (.5, 19.25), (0, 19.9), (-.5, 19.25)]).difference(Polygon([(0, 18.78), (.36, 19.25), (0, 19.72), (-.36, 19.25)])).intersection(rect(-9, 0, 0, 99)), .28, .2); Z.relief(trim, Polygon([(0, 18.6), (.5, 19.25), (0, 19.9), (-.5, 19.25)]).difference(Polygon([(0, 18.78), (.36, 19.25), (0, 19.72), (-.36, 19.25)])).intersection(rect(0, 0, 9, 99)), .28, .2)
        u0, u1 = sorted((k * 32.25, k * BACK)); X.box(side, u0, u1, -2, 5.72, -.6, .22); X.box(trim, u0, u1, 5.72, 5.9, -.6, .32); X.box(sideshade, u0, u1, 4.98, 5.1, 0, .27)          # the ground floor, and its coping
        if s > 0:
            for a0, a1, z0, z1, m in ((17.75, 15.6, 0, 2.35, dark), (22.45, 20.0, 1.35, 2.65, glass), (-7.3, -9.5, 0, 2.3, dark), (-12.3, -14.3, 0, 2.3, dark), (-17.6, -18.7, 0, 2.2, dark), (-27.2, -30.0, 0, 3.0, dark)): box(m, a0, a1, z0 - .3 * (z0 == 0), z1, .1, .26); box(trim, a0 + .1, a1 - .1, z1, z1 + .09, .1, .3)
            for a0, a1 in ((31.9, 29.1), (27.0, 24.2)): [box(trim, a0, a1, z, z + .06, .1, .26) for z in (1.1, 2.56)]; [box(trim, a, a - .06, 1.1, 2.6, .1, .26) for a in (a0, a1 + .06)]
        for a, top, foot in ((32.0, 19.3, .2), (14.85, 18.9, 5.9), (14.0, 5.7, .2), (-4.0, 16.6, 5.9), (-14.35, 16.6, 5.9), (-25.9, 13.0, .2)): box(sideshade, a, a - .16, foot, top, .22 if foot < 1 else -.05, .4 if foot < 1 else .14)          # the rainwater pipes

    # ================================================================ the towers
    SCOOP = [(3.26, 22.15), (2.38, 22.15), (2.22, 21.98), (1.95, 21.94), (1.7, 22.12), (1.54, 22.45), (1.44, 22.9)]
    for s in pair:
        b = s * TB; f8 = lambda m, r0, r1, z0, z1: loft(m, [[F.O + F.B * x + F.A * y + UP * (G + z) for x, y in gon(b, TA, r / math.cos(math.pi / 8))] for r, z in ((r0, z0), (r1, z1))])
        B(side, b - 2.66, b + 2.66, TA - 2.66, TA + 2.66, 5.5, 21.6); B(roof, b - 2.9, b + 2.9, TA - 2.9, TA + 2.9, 21.3, 21.7)
        f8(wall, 2.42, 2.42, 21.6, 24.6); f8(trim, 2.5, 2.5, 24.5, 24.68); f8(trim, 2.62, 2.78, 24.68, 24.82); f8(trim, 2.84, 2.84, 24.82, 24.95); f8(wall, 2.5, 2.5, 24.95, 25.15)
        loft(zinc, [[F.O + F.B * x + F.A * y + UP * (G + z) for x, y in gon(b, TA, r / math.cos(math.pi / 8))] for r, z in ((2.62, 25.12), (2.66, 25.3), (2.58, 26.0), (2.34, 26.8), (1.92, 27.5), (1.34, 28.06), (.78, 28.42), (.3, 28.6))])
        loft(lead, [[F.O + F.B * x + F.A * y + UP * (G + z) for x, y in gon(b, TA, r, 8)] for r, z in ((.34, 28.5), (.32, 29.3), (.2, 29.4), (.11, 30.45), (.05, 30.5), (.012, 31.1))])
        for z, r in ((26.0, 2.58), (26.8, 2.34), (27.5, 1.92)): f8(lead, r + .035, r + .015, z - .03, z + .03)          # the zinc's seams
        for i in range(4):          # a pointed block on each corner of the tower
            x, y = b + (TB and (HT - .6)) * (1 if i in (0, 3) else -1), TA + (HT - .6) * (1 if i < 2 else -1); q = lambda r: [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
            loft(trim, [[F.O + F.B * u + F.A * v + UP * (G + z) for u, v in q(r)] for r, z in ((.42, 22.1), (.42, 22.24), (.3, 22.3), (.29, 22.5), (.39, 22.98), (.37, 23.03), (.09, 23.7))])
        for side_, Y in (('N', N(b, TA + HT, 'N')), ('S', N(b, TA - HT, 'S')), ('E', N(b + HT, TA, 'E')), ('W', N(b - HT, TA, 'W'))):
            inner = (side_ == 'W') == (s > 0) and side_ in 'EW'; z0 = 19.5 if side_ == 'S' else 5.7; slit = [] if side_ == 'S' else [[(.455, 8.9 if inner else 5.78), (.455, 19.55), (-.455, 19.55), (-.455, 8.9 if inner else 5.78)]]
            gap = [] if inner else [[(.565, 21.25), (.565, 22.9), (-.565, 22.9), (-.565, 21.25)]]; skin(wall, Y, -HT, HT, z0, 22.15 if inner else 22.9, slit + gap, 0, -.55, None if inner else [(-HT, z0), (HT, z0)] + SCOOP + [(-u, z) for u, z in SCOOP[::-1]])
            for e in pair: Y.box(trim, e * (HT - .2) - .2, e * (HT - .2) + .2, z0, 22.0, -.1, .06)
            if slit:          # a slot of glass from the belt to the belfry
                lo = slit[0][0][1]; Y.box(glass, -.46, .46, lo, 19.56, -.5, -.3); [Y.box(iron, -.455, .455, z - .03, z + .03, -.34, -.24) for z in np.arange(lo + .55, 19.4, .62)]; [Y.box(iron, u - .018, u + .018, lo, 19.55, -.33, -.25) for u in (-.23, 0, .23)]; [Y.box(trim, e * .56 - .085, e * .56 + .085, lo, 19.5, -.1, .045) for e in pair]
            if inner:          # toward the signboard, two shelves over the slot, and the drum left plain
                for z, w in ((21.75, 1.25), (20.3, 1.05)): sweep(trim, Y, [(-w, -.1), (-w, 0), (w, 0), (w, -.1)], [(-.2, z), (.02, z), (.06, z + .14), (.22, z + .26), (.24, z + .42), (-.2, z + .42)])
                [Y.box(trim, e * .95 - .1, e * .95 + .1, 19.5, 20.3, -.1, .12) for e in pair]; continue
            # the belfry's window in its temple front
            h = head(0, .565, 21.25, 23.56, .565, 11); skin(wall, Y, -1.43, 1.43, 20.3, 24.62, [h], .1, -.9); sash(iron, glass, Y, h, -.2, [(-.565, z - .02, .565, z + .02) for z in (21.7, 22.15, 22.6, 23.05)] + [(u - .018, 21.25, u + .018, 23.5) for u in (-.28, 0, .28)], .05)
            ring(trim, Y, [(u, z) for u, z in head(0, .58, 21.25, 23.56, .58, 11)], head(0, .72, 21.25, 23.56, .72, 11), .17, .05); Y.box(trim, -.8, .8, 21.1, 21.25, .05, .2)
            Y.box(trim, -1.5, 1.5, 20.05, 20.2, -.1, .24); Y.box(trim, -1.43, 1.43, 20.2, 20.34, -.1, .18); Y.box(shade, -1.0, 1.0, 19.92, 20.05, -.1, .1)
            for e in pair:
                c = e * 1.19; Y.box(trim, c - .22, c + .22, 20.34, 20.5, .05, .24); Y.box(trim, c - .2, c + .2, 20.5, 23.6, .05, .16); [Y.box(trim, c + q * .15 - .05, c + q * .15 + .05, 20.5, 23.55, .1, .22) for q in pair]; Y.box(trim, c - .2, c + .2, 23.42, 23.6, .1, .22)          # a pilaster with a sunk face
                Y.box(trim, c - .24, c + .24, 23.86, 24.0, .05, .3); [loft(trim, [[Y.P(c + q * .19 + .12 * math.cos(t), 23.76 + .12 * math.sin(t), d) for t in np.arange(10) * math.pi / 5] for d in (.05, .3)]) for q in pair]; [berry(trim, Y, c + q * .07, 23.74, .035, .2, .06, 5) for q in pair]          # and an Ionic cap
                Y.box(trim, c - .22, c + .22, 24.0, 24.55, .05, .2); berry(shade, Y, c, 24.28, .05, .19, .03, 6); sweep(trim, Y, [(c - .24, -.1), (c - .24, .16), (c + .24, .16), (c + .24, -.1)], [(-.2, 24.52), (.02, 24.52), (.05, 24.64), (.18, 24.74), (.2, 24.92), (-.2, 24.92)])
                Y.box(trim, c - .27, c + .27, 19.5, 20.05, -.1, .1); ring(trim, Y, [(c - .1, 19.68), (c + .1, 19.68), (c + .1, 19.88), (c - .1, 19.88)], [(c - .2, 19.58), (c + .2, 19.58), (c + .2, 19.98), (c - .2, 19.98)], .15, .05)          # the corbel under it
                S = [(1.62, 24.93), (1.36, 24.97), (1.14, 25.1), (.96, 25.32), (.8, 25.6), (.62, 25.78)]; T = [(1.62, 25.03), (1.4, 25.1), (1.22, 25.24), (1.06, 25.48), (.92, 25.78), (.7, 25.99)]
                for (a0, a1), (c0, c1) in zip(zip(S, S[1:]), zip(T, T[1:])): Y.relief(trim, Polygon([(e * u, z) for u, z in (a0, a1, c1, c0)]), .3, -.35)          # half of the broken scroll over it
                loft(trim, [[Y.P(e * .52 + .25 * math.cos(t), 25.78 + .25 * math.sin(t), d) for t in np.arange(14) * math.pi / 7] for d in (-.45, .36)])
                for j in range(6): t = j * math.pi / 3 + math.pi / 2; Y.relief(shade, Polygon([(e * .52 + r * math.cos(t + q), 25.78 + r * math.sin(t + q)) for r, q in ((.03, -.6), (.09, -.3), (.19, 0), (.09, .3), (.03, .6))]), .4, .33)
                r4 = lambda r: [(e * 1.43 - r, -.42 - r), (e * 1.43 + r, -.42 - r), (e * 1.43 + r, -.42 + r), (e * 1.43 - r, -.42 + r)]; loft(trim, [[Y.P(u, z, d) for u, d in r4(r)] for r, z in ((.3, 24.9), (.3, 25.16), (.22, 25.2), (.14, 26.08), (.1, 26.12))])          # a small obelisk
            Y.relief(wall, Polygon([(-1.3, 24.6), (1.3, 24.6), (1.1, 25.05), (.7, 25.6), (.45, 25.95), (0, 26.0), (-.45, 25.95), (-.7, 25.6), (-1.1, 25.05)]), .08, -.45); Y.relief(trim, Polygon([(-.13, 24.1), (.13, 24.1), (.3, 25.62), (-.3, 25.62)]), .2, .0); [Y.relief(trim, Polygon([(e * .58, 24.1), (e * .78, 24.42), (e * .88, 24.36), (e * .7, 24.0)]), .2, .0) for e in pair]
        for i in range(4): t = math.radians(45 + 90 * i); Y = N(b + 2.42 * math.sin(t), TA + 2.42 * math.cos(t), math.degrees(t)); loft(trim, [[Y.P(r * math.cos(q), 23.4 + r * math.sin(q), d) for q in np.arange(12) * math.pi / 6] for r, d in ((.2, -.05), (.2, .06), (.14, .09))])

    # ================================================================ the wall between them: the signboard, and the tall windows under their arch
    X = N(0, WALL, 'N'); half = [(0, 29.05), (.45, 29.0), (.88, 28.8), (.9, 28.27), (1.9, 28.24), (1.93, 27.95), (2.05, 27.6), (2.22, 27.3), (2.45, 27.1), (4.12, 27.08), (4.3, 27.0), (4.42, 26.73), (5.32, 26.73), (5.4, 26.55), (5.56, 26.44), (6.5, 26.24), (8, 25.83), (9.76, 25.28)]
    wins = [(0, .75, 10.55, 20.54, 20.54), *((e * 3.95, .75, 10.55, 20.27 if e > 0 else 19.98, 19.98 if e > 0 else 20.27) for e in pair), *((e * 7.3, .215, 8.4, 19.28 if e > 0 else 19.13, 19.13 if e > 0 else 19.28) for e in pair)]          # middle, half width, foot, head at the left and at the right
    hs = [[(c + w, z0), (c + w, zr), (c - w, zl), (c - w, z0)] for c, w, z0, zl, zr in wins]; fld = -.22; skin(wall, X, -INNER, INNER, 5.7, 20.54, hs, fld, -.7)
    X.relief(wall, Polygon([(-INNER, 20.54), (INNER, 20.54), (INNER, 22.0), (10.75, 22.0), (10.75, 24.98)] + [(u, z) for u, z in half[::-1]] + [(-u, z) for u, z in half[1:]] + [(-10.75, 24.98), (-10.75, 22.0), (-INNER, 22.0)]), fld, -.7); [X.relief(wall, Polygon([(e * 9.74, 22.2), (e * 10.75, 22.2), (e * 10.75, 24.97), (e * 9.74, 25.28)]), 0, fld - .05) for e in pair]
    top = lambda u: arch_z(u, 21.72, 22.5); us = np.linspace(-8.85, 8.85, 23)          # the face outside the arch stands before the field inside it
    for a, b in zip(us, us[1:]): X.relief(wall, Polygon([(a, top(a) + .1), (b, top(b) + .1), (b, 24.0 + top(b) - 21.72 + .35), (a, 24.0 + top(a) - 21.72 + .35)]), 0, fld - .05)
    face = [(u, z) for u, z in half[::-1]]; low = lambda u: top(u) + 2.6
    pts = sorted({-u for u, _ in half} | {u for u, _ in half} | set(us)); hz = lambda u: float(np.interp(abs(u), [q for q, _ in half], [z for _, z in half]))
    for a, b in zip(pts, pts[1:]):
        if b - a < .03: continue
        za, zb = (hz(a + 1e-6 if a >= 0 else a), hz(b - 1e-6 if b > 0 else b)); X.relief(wall, Polygon([(a, top(max(-8.85, min(8.85, a))) + 2.55), (b, top(max(-8.85, min(8.85, b))) + 2.55), (b, zb), (a, za)]), 0, -.45)
    for e in pair: X.box(wall, *sorted((e * 8.85, e * INNER)), 5.7, 22.4, fld - .05, 0); X.box(trim, *sorted((e * 9.06, e * 9.2)), 5.7, 20.1, 0, .06); X.box(trim, *sorted((e * 8.5, e * 8.6)), 5.7, 19.7, fld, fld + .1)
    for z, t, d in ((.38, .14, .2), (.16, .22, .1), (0, .1, .02)):          # the arched moulding, in three steps
        for a, b in zip(us, us[1:]): X.relief(trim, Polygon([(a, top(a) + z), (b, top(b) + z), (b, top(b) + z + t), (a, top(a) + z + t)]), d, fld - .03)
    lat = hang(p, ROW)
    for (c, w, z0, zl, zr), h in zip(wins, hs):          # glass, its bars, and the lattice round it: two upright bands and one along the arch, mitred
        X.relief(glass, Polygon(h), -.5, -.65); zt = lambda u: zl + (zr - zl) * (u - c + w) / (2 * w); [X.box(iron, c - w, c + w, z - .03, z + .03, -.54, -.44) for z in np.arange(z0 + .6, min(zl, zr) - .2, .62)]; [X.box(iron, u - .016, u + .016, z0, min(zl, zr), -.53, -.46) for u in np.linspace(c - w, c + w, 5 if w > .5 else 3)[1:-1]]
        i, o, foot = w + .18, w + .8, 8.4 if w < .5 else 10.62; hi, ho = (lambda u: top(u) - .98), (lambda u: top(u) - .36)
        for e in pair: u0, u1 = c + e * i, c + e * o; X.relief(lat, Polygon([(u0, foot), (u1, foot), (u1, ho(u1)), (u0, hi(u0))]), fld + .05, fld - .05); X.relief(trim, Polygon([(c + e * w, z0), (u0, z0), (u0, hi(u0)), (c + e * w, zt(c + e * w))]), fld + .07, fld - .05); X.box(trim, *sorted((u1, u1 + e * .07)), foot, ho(u1) - .02, fld - .05, fld + .1)
        n = 4 if w > .5 else 2; q = np.linspace(c - o, c + o, n + 1); r = np.linspace(c - i, c + i, n + 1)
        for j in range(n): X.relief(lat, Polygon([(r[j], hi(r[j])), (r[j + 1], hi(r[j + 1])), (q[j + 1], ho(q[j + 1])), (q[j], ho(q[j]))]), fld + .05, fld - .05)
        X.relief(trim, Polygon([(c - w, zl), (c + w, zr), (c + i, hi(c + i)), (c - i, hi(c - i))]), fld + .07, fld - .05)
        for e in pair: d = np.array([c + e * o - (c + e * i), ho(c + e * o) - hi(c + e * i)]); nrm = np.array([-d[1], d[0]]) / np.hypot(*d) * .035; a, b = np.array([c + e * i, hi(c + e * i)]), np.array([c + e * o, ho(c + e * o)]); X.relief(trim, Polygon([a - nrm, b - nrm, b + nrm, a + nrm]), fld + .1, fld - .02)
        if w > .5:          # the shelf under it, and the star in its roundel
            X.box(trim, c - 1.62, c + 1.62, 10.14, 10.24, fld - .05, .2); X.box(trim, c - 1.55, c + 1.55, 10.05, 10.14, fld - .05, .1); X.box(wall, c - 1.58, c + 1.58, 10.24, 10.62, fld - .3, .02)
            for e in pair: X.relief(wall, Polygon([(c + e * .5, 10.6), (c + e * .9, 10.6), (c + e * .75, 10.66), (c + e * .62, 10.85), (c + e * .5, 10.95)]), .0, -.4)
            at = lambda r, n=20: [(c + r * math.cos(t), 10.83 + r * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]; X.relief(wall, Polygon(at(.5)), .06, -.45); ring(trim, X, at(.43), at(.53), .16, 0)
            for j in range(12): t = j * math.pi / 6 + math.pi / 2; X.relief(trim, Polygon([(c + r_ * math.cos(t + q_), 10.83 + r_ * math.sin(t + q_)) for r_, q_ in ((.17, -.24), (.41, 0), (.17, .24))]), .12, .04)
            berry(trim, X, c, 10.83, .17, .05, .1, 12); berry(shade, X, c, 10.83, .07, .12, .07, 8)
    for e in pair:          # sunk strips on the piers between the windows
        for u in (e * 2.0, e * 5.9): X.box(trim, u - .27, u - .22, 8.5, top(u) - .42, fld - .05, fld + .07); X.box(trim, u + .22, u + .27, 8.5, top(u) - .42, fld - .05, fld + .07); X.box(trim, u - .27, u + .27, top(u) - .47, top(u) - .42, fld - .05, fld + .07)
    # ---- the shield at the crown, in its strapwork
    egg = lambda a, b, z=27.8, n=20: [(a * math.sin(t) * (1 - .1 * math.cos(t)), z + b * math.cos(t)) for t in np.arange(n) * 2 * math.pi / n]
    X.relief(trim, Polygon([(-.82, 26.85), (-.55, 26.8), (-.3, 26.88), (0, 26.66), (.3, 26.88), (.55, 26.8), (.82, 26.85), (.82, 28.74), (.42, 28.95), (0, 29.0), (-.42, 28.95), (-.82, 28.74)]), .14, -.1); ring(trim, X, egg(.58, .78), egg(.74, .95), .3, .1); blob(trim, X, (0, 27.8, .12), (.5, .72, .2), 16, 8)
    for e in pair:
        for q0, q1, w0 in (((.12, 28.84), (.35, 28.8), .1), ((.35, 28.8), (.58, 28.62), .13), ((.58, 28.62), (.68, 28.4), .1)): X.relief(trim, LineString([(e * q0[0], q0[1]), (e * q1[0], q1[1])]).buffer(w0 / 1.3, quad_segs=2).simplify(.002), .32, .1)
        for a, b, z in ((.9, 1.72, 27.98), (.9, 1.72, 27.64), (1.15, 1.72, 27.14), (.9, 1.98, 26.82)): X.box(trim, *sorted((e * a, e * b)), z - .035, z + .035, -.05, .07)
        X.box(trim, *sorted((e * 1.68, e * 1.75)), 27.6, 28.0, -.05, .07); X.box(trim, *sorted((e * 1.13, e * 1.2)), 27.14, 27.66, -.05, .07)
    berry(trim, X, 0, 28.84, .17, .12, .2, 8); loft(p('#e9e7e0'), [[X.P(r * math.cos(t), z, -.25 + r * math.sin(t)) for t in np.arange(8) * math.pi / 4] for r, z in ((.06, 28.9), (.055, 33.4), (.03, 34.6))]); X.box(trim, -.14, .14, 28.5, 29.06, -.4, -.05)
    # ---- the neon: trays of letters whose uprights stand straight and whose bars follow the curve
    line = lambda u: arch_z(u, 24.15, 23.4); slope = lambda u: -u / math.sqrt(23.4 ** 2 - u * u)
    for ch, u0, u1 in SIGN:
        gw, strokes = GLYPH[ch]; c = (u0 + u1) / 2; k = (u1 - u0 - .2) / gw if ch != 'I' else 1.75 * .9; hgt = 1.78; pt = lambda x, y: (c + (x - gw / 2) * k, line(c) + y * hgt + slope(c) * (x - gw / 2) * k); segs = [[pt(*q) for q in s] for s in strokes]
        feet = [(a, y) for a, y in {(q[0], round(q[1])) for s in strokes for q in (s[0], s[-1]) if q[1] in (0, 1)}]; segs += [[(pt(x, y)[0] + d * .17, pt(x, y)[1] + (.055 if y == 0 else -.055) + slope(c) * d * .17) for d in pair] for x, y in feet]
        for i, s in enumerate(segs):
            w = .13 if i >= len(strokes) else .2; j = .004 * (i % 3)
            for m, grow, d0, d1 in ((chrome, .05, .1, .27), (rim, .022, .2, .3), (neon, -.03, .25, .33)): X.relief(m, LineString(s).buffer(max(.02, w / 2 + grow), cap_style='flat', join_style='mitre', mitre_limit=2).simplify(.001), d1 - j, d0)

    # ================================================================ the balcony's belt, the glazed room, the awning and the doors
    X = N(0, FRONT, 'N'); rails = [(-13.68, -12.32), (-9.0, -6.6), (-5.2, -2.8), (-1.2, 1.2), (2.8, 5.2), (6.6, 9.0), (12.32, 13.68)]
    X.box(dark, -H + .1, H - .1, 5.0, 5.65, -.5, -.3); q = [-H - .1] + [v for r in rails for v in r] + [H + .1]; [X.box(wall, a, b, 5.05, 5.62, -.5, .1) for a, b in zip(q[::2], q[1::2])]; X.box(trim, -H - .18, H + .18, 5.62, 5.78, -3.1, .2); X.box(trim, -H - .12, H + .12, 4.98, 5.1, -.5, .12); X.box(wall, -H - .2, H + .2, 4.62, 5.0, -.5, .24)
    for a, b in rails: n = 6 if b - a < 1.5 else 11; repeat(trim, X.moved(d=-.08), a, b, (b - a) / n, lambda m, W, s: baluster(m, W, 0, 0, 5.08, 5.63, .075, 7))
    for s in pair:          # the towers' channelled foot, round the corner too, with a barred window
        B(base, *sorted((s * INNER, s * (H + .1))), 32.2, FRONT + .1, -2, 4.64); B(wall, *sorted((s * INNER, s * H)), 32.2, FRONT, 4.6, 5.7); Y = N(s * (H + .1), 0, 'E' if s > 0 else 'W'); u = s * 35.3; Y.box(wall, *sorted((s * 32.2, s * 39)), 5.05, 5.62, -.4, 0); Y.box(trim, *sorted((s * 32.2, s * 39)), 5.62, 5.78, -.4, .1); Y.box(wall, *sorted((s * 32.2, s * 39.04)), 4.62, 5.0, -.4, .14); Y.box(trim, *sorted((s * 32.2, s * 39)), 4.98, 5.1, -.4, .04)
        Y.box(dark, u - .62, u + .62, 5.14, 5.58, -.1, .012); repeat(trim, Y.moved(d=.05), u - .6, u + .6, .24, lambda m, W, s_: baluster(m, W, 0, 0, 5.1, 5.62, .07, 6)); Y.box(dark, u - .45, u + .45, .95, 3.15, -.1, .03); [Y.box(timber, v - .025, v + .025, .95, 3.15, .02, .07) for v in np.linspace(u - .4, u + .4, 7)]; Y.box(trim, u - .55, u + .55, .85, .95, -.1, .1)
    V = X.moved(d=-.12); outline = lambda u: math.log(sum(math.exp(5 * z) for z in [8.33] + [7.77 + 1.81 * math.sqrt(1 - ((u - c) / 2.05) ** 2) for c in (-3.95, 0, 3.95) if abs(u - c) < 2.05])) / 5          # the heads run into each other, and into the sides, in one curve
    us = sorted({*np.linspace(-9.68, 9.68, 57)}); openings = [[(a, 5.95), (b, 5.95), (b, 7.95), (a, 7.95)] for a, b in ((-9.45, -6.12), (6.12, 9.45))]; arches = [head(c, 1.77, 5.95, 7.77, 1.6, 15) for c in (-3.95, 0, 3.95)]
    skin(iron, V, -9.72, 9.72, 5.78, 9.6, [[(b, 5.95), (b, 7.95), (a, 7.95), (a, 5.95)] for (a, _), (b, _), *_ in openings] + arches, 0, -.16, [(-9.72, 5.78), (9.72, 5.78)] + [(u, outline(u)) for u in us[::-1]])
    for h in openings + arches: X.relief(sky, Polygon(h), -.2, -.3)
    for c, w, lo in [(-7.785, 1.66, 5.95), (7.785, 1.66, 5.95), *((c, 1.77, 5.95) for c in (-3.95, 0, 3.95))]:
        arched = w > 1.7; n = 9 if arched else 8
        for i in range(1, n): u = c - w + 2 * w * i / n; t = 7.77 + 1.6 * math.sqrt(1 - ((u - c) / w) ** 2) if arched else 7.95; V.box(iron, u - .022, u + .022, lo, t, -.14, -.06)
        for z in (6.5, 7.2, 7.95, 8.65): r = w if z < 7.77 else w * math.sqrt(max(0, 1 - ((z - 7.77) / 1.6) ** 2)) if arched else 0; V.box(iron, c - r, c + r, z - .022, z + .022, -.14, -.05) if r > .3 and not (not arched and z > 7.9) else None
    for a, b in zip(us, us[1:]): X.relief(lead, Polygon([(a, outline(a) - .22), (b, outline(b) - .22), (b, outline(b) - .03), (a, outline(a) - .03)]), -.25, WALL - FRONT - .3)          # its roof, running back to the wall
    C = X.moved(d=0); pr = 3.5          # the awning
    C.box(iron, -11.2, 11.2, 3.3, 4.12, 0, pr - .1); sweep(iron, C, [(-11.2, 0), (-11.2, pr - .1), (11.2, pr - .1), (11.2, 0)], [(-.1, 4.0), (.02, 4.0), (.05, 4.1), (.18, 4.2), (.2, 4.28), (-.1, 4.28)]); C.box(lead, -11.1, 11.1, 4.1, 4.2, 0, pr - .2); C.box(iron, -11.24, 11.24, 3.24, 3.36, 0, pr - .05)
    cuts = np.linspace(-10.95, 10.95, 9); [C.box(white, a + .03, b - .03, 3.46, 3.92, pr - .15, pr - .04) for a, b in zip(cuts, cuts[1:])]; [C.box(white, *sorted((e * 11.14, e * 11.25)), 3.46, 3.92, .5, pr - .5) for e in pair]
    D = C.moved(d=pr - .35); D.box(iron, -2.5, 2.5, 4.28, 4.92, 0, .2); D.box(white, -2.43, 2.43, 4.34, 4.86, .1, .24); D.relief(black, Polygon(arc(1.1, 4.6, .17, -90, 90, 7) + arc(-1.1, 4.6, .17, 90, 270, 7)), .27, .2); letters(white, lambda x: D.moved(u=x, w=4.515), 'PALAIS THEATRE', .17, .26, .29, .18, .16, False)
    B(dark, -INNER, INNER, WALL - .5, WALL + .1, -1, 5.0); X.box(trim, -INNER, INNER, 3.3, 4.65, -3.2, .05); X.box(dark, -INNER, INNER, -.9, .02, -3.2, .0)
    for u, w in ((-9.55, .2), (-5.7, .42), (-1.97, .42), (1.97, .42), (5.7, .42), (9.55, .2)):
        X.box(trim, u - w, u + w, .0, .5, -.75, .09); X.box(wall, u - w + .05, u + w - .05, .5, 2.72, -.7, .04); X.box(trim, u - w, u + w, 2.72, 2.8, -.75, .09); X.box(wall, u - w + .03, u + w - .03, 2.8, 3.16, -.72, .06); X.box(trim, u - w - .04, u + w + .04, 3.16, 3.3, -.78, .13); [X.box(shade, v - .02, v + .02, 2.84, 3.12, .05, .085) for v in np.linspace(u - w + .1, u + w - .1, 6 if w > .3 else 3)]
        if w > .3: X.box(black, u - .25, u + .25, .6, 2.6, .0, .1); X.box(sky, u - .2, u + .2, .68, 2.52, .05, .115)
    for c in (-7.65, -3.84, 0, 3.84, 7.65):          # five sets of glazed timber doors at the back of the porch
        Z = N(-c, WALL + .1, 'N'); Z.box(timber, -1.35, 1.35, 0, 2.75, -.1, .08); [Z.box(glass, v - .26, v + .26, .35, 2.1, 0, .12) for v in (-.98, -.33, .33, .98)]; [Z.box(glass, v - .26, v + .26, 2.25, 2.6, 0, .12) for v in (-.98, -.33, .33, .98)]; [Z.box(chrome, v - .015, v + .015, .9, 1.5, .1, .17) for v in (-.05, .05)]
    for v in np.linspace(-10.4, 10.4, 14): C.box(bulb, v - .09, v + .09, 3.2, 3.26, 1.2, 1.38); C.box(bulb, v - .09, v + .09, 3.2, 3.26, 2.5, 2.68)
    for e in pair:          # the poster boards, their frames empty, a broken scroll on each
        u = e * 13.65; X.box(black, u - 3.2, u + 3.2, .0, 3.15, .1, .32); X.box(p('#6a655a'), u - 2.95, u + 2.95, .32, 2.95, .2, .345); X.box(black, u - 1.9, u + 1.9, 3.15, 3.28, .1, .38)
        for q in pair: X.relief(black, Polygon([(u + q * .75, 3.28), (u + q * .42, 3.34), (u + q * .2, 3.58), (u + q * .06, 3.6), (u + q * .1, 3.5), (u + q * .2, 3.44), (u + q * .25, 3.28)]), .34, .16)
    return p.models('Palais Theatre')
