"""The National Gallery of Victoria on St Kilda Road (Roy Grounds, designed from 1959, built 1962 to 1967, opened 20 August 1968), now NGV International,
as Mario Bellini and Metier 3 left it in 2003. `ngv(year)` draws it in an earlier year: cities/melbourne_ngv_past.py lists the states.

A plain bluestone box in a moat, 495 by 206 feet, with a low tiled roof floating over it. The roof turns up at its eaves, fifteen feet out from the walls, over a soffit
of bronze aluminium; between wall and roof runs a band of glass folded in zigzags. One semicircular arch, 44 feet wide, opens in the front on to
the glass wall that water runs down, under Norma Redpath's bronze arms of Victoria. A smaller arch, off the Arts Centre's court, stands in the north wall. On
the garden side the Great Hall's upper wall stands out on a row of folded brackets, a glazed restaurant sits under a prow of a roof, and a
glazed link runs to the three-cornered building that was the gallery's art school (Grounds, 1969).

Three courts, each 92 feet square, were open to the sky until the rebuilding. The middle one is now under a glass roof, and a three-storey block of
galleries, turned 3.3 degrees one way or the other, fills each of the outer two and stands a little over the old roof.

Setting-out, found in the survey and tested on the 1968 plans: the roof's ridges lie on a grid of 72 feet, 21.95 m, about the building's middle, so
each court stands in a square of 144 feet; columns are 24 feet apart, the stone's courses 1 foot, the clerestory's folds 12 feet.

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): the walls' planes (62.8 by 150.9 m), the eaves, every slope, ridge and valley of the roofs,
    the glass roof's rise, the two blocks and their ducts, the plant room, the restaurant's, link's and school's roofs, the Great Hall's wall, to 0.1 to 0.25 m. It sees nothing under the eaves.
  City of Melbourne 2023 building footprints (CC BY 4.0), structure 802766: the eaves' outline, the same within 0.3 m.
  The gallery's floor plans of 1968 (NGV, BUIL005490 to 005496): the courts, the folded walls of the middle one, the porch, the arch's place and width,
    the restaurant, the columns.
  Wolfgang Sievers' photographs of 1968 (National Library of Australia, seen at Docomomo Australia): the arch and its stones, the arms, the
    clerestory, the garden side, the courts. The height of the walls is 43 courses counted on one of them, set to the nearest foot of the map's own courses. Dennis Mayor's aerial photograph of 1975: the courts'
    eaves, 23 m apart, and the pale sheets in the roof. David Moore's photographs of 1968 (NGV): the bamboo garden and the middle court.
  Photographs on Wikimedia Commons: "National Gallery of Victoria from Eurkea Tower" (every roof, the terrace, the garden side), "National Gallery of Victoria ext 01"
    (the north wall), "NGV Melbourne 2019", "National Gallery of Victoria 2024" and "- Main entrance" (the front, its lettering and the stone's colours).
  OpenStreetMap: the moat, which the map draws as water, and the fountains' places.
  Looked at and measured, never copied.

The arms, placed from Sievers' photograph and blocked out in the round: an oval shell 2.7 by 2.2 m; the shield with the five stars of the Southern Cross; Peace on the left with
a sprig of olive, Prosperity on the right with a horn of plenty; over the shield a kangaroo holding a crown; the motto, PEACE AND PROSPERITY, on its scroll, where its letters are only marks.

The floors inside both arches, the terrace and the moat's edge are set to the map's ground as corrected to the council's survey in January 2027: 8.4 to 8.5 m at
the great arch, 8.6 at the northern, 8.7 in the garden.

Estimated: the depth of the porch's ceiling, the clerestory's depth, the folds' direction on the south side, the middle of the square holes
beside each corner, to half a metre, and those on the front's south end, taken to answer the north's; the windows of the school and the link; the four
flagpoles; the concrete rings in the southern moat. The stone is sawn bluestone, its courses and joints drawn by the app (painted.SAWNSTONE), its bond and its range of tones by eye from
"National Gallery of Victoria - Main entrance". Left out: banners and the large letters hung for an exhibition, the sculpture, the water.
"""
import math, random
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as rect
from cities.painted import Paint, PAINT, DARK, GLASS, LAMPLIT, DRESSED, SAWNSTONE
from cities.classical import Frame, gon, arch
from cities.flinders.kit import letters
from cities.melbourne_arts_centre import tube
from cities.melbourne_forum import loft
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.968909, -37.822657, -20.03                    # the building's middle; +a runs along St Kilda Road toward the city, +b toward the road; heights in m AHD
FT = .3048
B, A = 31.42, 75.46                                   # half the walls' plan
EB, EA = 35.97, 80.0                                  # half the eaves'
RB, RA = 72 * FT, 216 * FT                            # the ridges
FOOT, FL, TOP = 6.4, 8.55, 71 * FT              # under the moat, the forecourt, the top of the stone
SLOPE = [(0, 25.45), (5.3, 26.4), (14.03, 28.2)]      # the roof from the eaves in: (metres, level)
INNER = [(0, 28.2), (5.35, 26.5), (RB - 11.5, 25.45)] # and from a ridge down to a court's eaves
COURTS = (-144 * FT, 0., 144 * FT)
COURT = 14.05                                         # half a court's side
ARCH = 22 * FT                                        # the great arch's radius


class Kit:
    def __init__(s):
        s.F = Frame(LON, LAT, AXIS); s.p = Paint(seen=1.4)
    def c(s, h, light=DARK, soft=.3):
        q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return s.p(tuple(round(v + (g - v) * soft) for v in q), light)
    def P(s, b, a, z): return s.F.O + s.F.B * b + s.F.A * a + UP * z
    def hexa(s, m, lo, hi):
        """A solid between two rings of (b, a, z), corner over corner."""
        n = len(lo); v = np.array([s.P(*q) for q in [*lo, *hi]]); f = [(0, i, i + 1) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        for i in range(n): j = (i + 1) % n; f += [(i, j, n + j), (i, n + j, n + i)]
        m.add(v, wind_outward(v, _agree(np.array(f), n)))
    def sides(s, ms, q0, q1, top, foot):
        """The four mitred sides between two rectangles (b0, b1, a0, a1), top and foot each the levels at the first and the second. ms: a mesh, or one for each of S, E, N, W."""
        c = lambda q: [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])]; x, y = c(q0), c(q1)
        for i, m in enumerate(ms if isinstance(ms, (list, tuple)) else [ms] * 4):
            j = (i + 1) % 4; e = [x[i], x[j], y[j], y[i]]
            if m is not None: s.hexa(m, [(*p, z) for p, z in zip(e, (foot[0], foot[0], foot[1], foot[1]))], [(*p, z) for p, z in zip(e, (top[0], top[0], top[1], top[1]))])


def _agree(f, n):
    """Caps turned so that every edge runs both ways: the second cap, and the sides, as the first asks."""
    k = n - 2; return np.array([(a, c, b) for a, b, c in f[:k]] + [tuple(t) for t in f[k:2 * k]] + [tuple(t) for t in f[2 * k:]])


def at(prof, d): return float(np.interp(d, [x for x, _ in prof], [z for _, z in prof]))


def ngv(year=None):
    now = year is None; school = now or year >= 1969
    k = Kit(); F, p, c = k.F, k.p, k.c
    stone = c('#6b6b6b', SAWNSTONE); ring2, ring3, ring4 = c('#757573', DRESSED), c('#7c7b78', DRESSED), c('#6f6f6e', DRESSED)
    cope, shade, soff, edge, tile, conc, conc2 = c('#96938c'), c('#2b2927'), c('#423c36'), c('#62594e'), c('#6b5b47'), c('#9b968c'), c('#7f7b75')
    creamsheet, greysheet, greysheet2 = c('#b3aa95'), c('#86827a'), c('#96948a')
    bronze, post = c('#4a4238'), c('#35322e'); pane, water, dark = p('#2c3438', GLASS), p('#6d7d78', GLASS), c('#22252a')

    def wall(W, u0, u1, z0=FOOT, z1=TOP, t=1.75, m=stone, cuts=()):
        """A stone wall, cut on upright lines only. cuts: (middle, width, height, [feet of the holes]), one over another in a strip of the wall."""
        x = u0
        for u, w, h, zs in sorted(cuts):
            if u - w / 2 > x + .01: W.box(m, x, u - w / 2, z0, z1, -t, 0)
            lo = z0
            for z in [*sorted(zs), None]: hi = z1 if z is None else z; W.box(m, u - w / 2, u + w / 2, lo, hi, -t, 0); lo = hi + h
            [W.box(dark, u - w / 2, u + w / 2, z - .02, z + h + .02, -.7, -.3) for z in zs]; x = u + w / 2
        if x < u1 - .01: W.box(m, x, u1, z0, z1, -t, 0)
    def voussoirs(W, r, w, spring, foot, n, t):
        """An arch's ring of wedge stones over its jambs, each a stone right through the wall, and a ring behind their joints."""
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; q = [(x * math.cos(y), spring + x * math.sin(y)) for x, y in ((r, a0), (r + w, a0), (r + w, a1), (r, a1))]
            W.relief((ring2, ring3, ring4, ring2, ring4, ring3, ring2, ring4)[(i * 3 + i // 5) % 8], Polygon(q), 0, -t)
        for e in (-1, 1): W.box(ring2, *sorted((e * r, e * (r + w))), foot, spring, -t, 0)
    def pierced(W, m, h, z0, z1, holes, t=.3, gl=pane):
        """A court's wall of half-length h: holes (u0, u1, z0, z1), side by side or one over another on the same width."""
        x = -h
        for u0, u1 in sorted({q[:2] for q in holes}):
            W.box(m, x, u0, z0, z1, -t, 0); lo = z0
            for _, _, a, b in sorted(q for q in holes if q[:2] == (u0, u1)): W.box(m, u0, u1, lo, a, -t, 0); W.box(gl, u0 - .1, u1 + .1, a - .1, b + .1, -1.2, -t + .04); W.box(post, (u0 + u1) / 2 - .04, (u0 + u1) / 2 + .04, a, b, -t, -.1); lo = b
            W.box(m, u0, u1, lo, z1, -t, 0); x = u1
        W.box(m, x, h, z0, z1, -t, 0)

    # ---------------------------------------------------------------- the four walls
    E, N, S, W = (F.wall(b, a, side) for b, a, side in ((B, 0, 'E'), (0, A, 'N'), (0, -A, 'S'), (-B, 0, 'W')))
    col = lambda u, n, z=TOP - 4 * FT, two=False: [(u + d, FT, FT, [z - 2 * FT * i for i in range(n)]) for d in ((-.46, .46) if two else (0,))]
    wall(E, -A, -8.2, cuts=[*col(-60.5, 10, two=True), *col(-41.5, 10)]); wall(E, 8.2, A, cuts=[*col(41.5, 10), *col(60.5, 10, two=True)])
    spring = 8.85; rim = .95; E.box(stone, -8.2, 8.2, 17.2, TOP, -1.75, 0)
    for s_ in (-1, 1):                                                                            # the wall about the arch, half at a time, so that no outline is pierced
        o = [(8.2, FOOT), (8.2, 17.2), (0, 17.2)] + [((ARCH + rim) * math.sin(t), spring + (ARCH + rim) * math.cos(t)) for t in np.linspace(0, math.pi / 2, 17)] + [(ARCH + rim, FOOT)]
        E.relief(stone, Polygon([(s_ * u, w) for u, w in o]), 0, -1.75)
    voussoirs(E, ARCH, rim, spring, FOOT, 47, 1.75)
    nr, ns = 2.7, 9.35; wall(N, -B + 1.75, -4.2, cuts=[(-B + 7.5 + .46, 3 * FT, FT, [TOP - 4 * FT - 2 * FT * i for i in range(4)]), (-B + 17.4, 3 * FT, FT, [TOP - 4 * FT - 2 * FT * i for i in range(4)])]); wall(N, 4.2, B - 1.75)
    N.box(stone, -4.2, 4.2, 14.2, TOP, -1.75, 0)
    for s_ in (-1, 1):
        o = [(4.2, FOOT), (4.2, 14.2), (0, 14.2)] + [((nr + .9) * math.sin(t), ns + (nr + .9) * math.cos(t)) for t in np.linspace(0, math.pi / 2, 11)] + [(nr + .9, FOOT)]
        N.relief(stone, Polygon([(s_ * u, w) for u, w in o]), 0, -1.75)
    voussoirs(N, nr, .9, ns, FOOT, 23, 1.75)
    wall(S, -B + 1.75, B - 1.75)
    slots = [x for u in (-54.1, -52.9, -51.7, -50.5) for x in col(u, 12)]
    low = not now; wall(W, -A, A, cuts=[*slots, *col(35, 10, two=True), *col(53, 7)])
    for V, h in ((E, A), (N, B - .0), (S, B - .0), (W, A)):                                          # the coping, over a line of shadow
        V.box(cope, -h, h, TOP + .1, TOP + .36, -1.75, .1); V.box(shade, -h + .05, h - .05, TOP - .02, TOP + .12, -1.7, -.05)
    # ---- the porch, and the glass the water runs down
    gb = 26.75 if now else 25.75; warm = c('#9a8a76', LAMPLIT); G = F.wall(gb, 0, 'E')
    F.block(conc2, (24.95, B - 1.77, -17.4, 17.4), FOOT + .1, FL); F.block(conc2, (B - 1.8, B - .05, -ARCH, ARCH), FOOT + .1, FL); F.block(warm, (gb - .9, B - 1.76, -17.4, 17.4), 16.0, 16.3)
    for s_ in (-1, 1): F.block(ring2, (gb - .9, B - 1.76, *sorted((s_ * 17.0, s_ * 17.45))), FOOT, 16.0)
    G.box(water, -17, 17, FL + .25, 15.95, -.85, 0); G.box(bronze, -17, 17, FL, FL + .25, -.85, .05)
    for u in (-10.97, -3.66, 3.66, 10.97): F.plan(conc, gon(gb + .05, u, .34, 10), FL, 16.0)
    for u in (-13.4, -8.5, -6.1, -1.22, 1.22, 6.1, 8.5, 13.4): G.box(bronze, u - .04, u + .04, FL + .25, 15.95, -.1, .07)
    F.block(shade, (-3.6, 3.6, A - 5.2, A - 5.0), FOOT, 13.6); I = F.wall(0, A - 5.0, 'N'); I.box(pane, -2.6, 2.6, 8.75, 11.85, -.1, .05); F.block(conc2, (-3.6, 3.6, A - 5.2, A), FOOT, 8.68)
    for s_ in (-1, 1): F.block(ring2, (*sorted((s_ * 2.72, s_ * 3.6)), A - 5.0, A - 1.76), 8.68, 13.6)
    F.block(c('#9a8a76', LAMPLIT), (-3.6, 3.6, A - 5.0, A - 1.76), 12.15, 13.6)
    # ---- the arms, and the lettering
    arms(k, E.moved(w=spring + 9.55), c)
    for V, u, z, L in ((E, 23.55, 10.95, 12.1), (N, -25.6, 11.35, 9.8), (N, 0.6, 13.85, 6.4)): letters(V, bronze, 'NATIONAL GALLERY OF VICTORIA', u, z, .53 if L > 7 else .36, .1, .0, stroke=.15, length=L)

    # ---------------------------------------------------------------- the clerestory: glass in folds of 12 feet
    cb, ct, D = TOP + .36, 23.7, 1.85
    for V, h, n, left in ((E, A, 41, 0), (N, B, 17, 1), (W, A, 41, 1), (S, B, 17, 0)):
        s_ = 2 * h / n
        for i in range(n):
            a = -h + i * s_; b_ = a + s_; u, o = (a, b_) if left else (b_, a)
            if abs(u) > h - .05 and abs(o) > h - s_ - .05: u = u - math.copysign(.12, u)
            V.prism(pane, [(u, -.12), (o, -D), (u, -D)], cb, ct); V.box(bronze, u - .05, u + .05, cb, ct + .05, -.2, -.06)
            q = np.array([u - o, D - .12]); q = q / np.hypot(*q); g = np.array([-q[1], q[0]]) * (.05 if (u > o) else -.05); V.prism(bronze, [(o, -D + .0), (u, -.12), (u + g[0], -.12 + g[1]), (o + g[0], -D + g[1])], cb, cb + .1)
    # ---- the body behind: ranges about the courts
    I0, I1 = A - 1.75, B - 1.75; Z = TOP + .3; C = COURT + .3; fill = stone
    for q in ((-I1, -C, -I0, I0), (C, 24.9, -I0, I0), (24.9, I1, 17.45, I0), (24.9, I1, -I0, -17.45)):
        for a0, a1 in ((q[2], -40.), (-40., 0.), (0., 40.), (40., q[3])):
            a0, a1 = max(a0, q[2]), min(a1, q[3])
            if a1 - a0 > .1 and not (q[1] == I1 and a0 * a1 < 0): F.block(fill, (q[0], q[1], a0, min(a1, A - 5.2) if abs(q[0]) < 1e9 and a1 > A - 5.2 and q[0] < 3.6 and q[1] > -3.6 else a1), FOOT, Z)
    F.block(fill, (24.9, I1, -17.45, 17.45), 16.3, Z)
    for a0, a1 in ((COURTS[2] + C, A - 5.2), (C, COURTS[2] - C)): F.block(fill, (-C, C, a0, a1), FOOT, Z); F.block(fill, (-C, C, -a1 if a1 < 60 else -I0, -a0), FOOT, Z)
    for s_ in (-1, 1): F.block(fill, (*sorted((s_ * 3.6, s_ * C)), A - 5.2, I0), FOOT, Z)
    F.block(fill, (-3.6, 3.6, A - 5.2, I0), 13.6, Z)
    for q in ((-I1 + .5, -C, -I0 + .5, I0 - .5), (C, I1 - .5, -I0 + .5, I0 - .5), (-C, C, -I0 + .5, -COURTS[2] - C), (-C, C, COURTS[2] + C, I0 - .5), (-C, C, C, COURTS[2] - C), (-C, C, -COURTS[2] + C, -C)): F.block(shade, q, Z - .05, 23.3)

    # ---------------------------------------------------------------- the roof
    R = lambda d: (-EB + d, EB - d, -EA + d * (EA - RA) / (EB - RB), EA - d * (EA - RA) / (EB - RB))
    k.sides(soff, R(.1), R(6.6), (25.2, at(SLOPE, 6.6) - .24), (24.95, 23.05)); k.sides(edge, R(0), R(.1), (25.47, 25.47), (24.93, 24.93))
    for d0, d1 in ((.1, 5.3), (5.3, 14.03)): k.sides(tile, R(d0), R(d1), (at(SLOPE, d0), at(SLOPE, d1)), (at(SLOPE, d0) - .25, at(SLOPE, d1) - .25))
    over = lambda ms, d0, d1: k.sides(ms, R(d0), R(d1), (at(SLOPE, d0) + .05, at(SLOPE, d1) + .05), (at(SLOPE, d0) - .1, at(SLOPE, d1) - .1))
    over([greysheet, greysheet, creamsheet, None], 8.6, 12.0)
    for q, m, d1 in (((-68.0, -30), creamsheet, 12.), ((-30, 30), greysheet2, 13.98), ((30, 68.0), creamsheet, 12.)):           # the west slope: a broad sheet over the Great Hall
        x0, x1 = -EB + 8.6, -EB + d1; z0, z1 = at(SLOPE, 8.6), at(SLOPE, d1); far = lambda a, x: a if abs(a) < 31 else math.copysign(EA - (x + EB) * (EA - RA) / (EB - RB), a); g = [(x0, far(q[0], x0), z0), (x1, far(q[0], x1), z1), (x1, far(q[1], x1), z1), (x0, far(q[1], x0), z0)]
        k.hexa(m, [(b, a, z - .1) for b, a, z in g], [(b, a, z + .05) for b, a, z in g])
    for ca in COURTS:
        Q = lambda d, ca=ca: (-RB + d, RB - d, ca - RB + d, ca + RB - d)
        for d0, d1 in ((0, 5.35), (5.35, INNER[-1][0] - .1)): k.sides(tile, Q(d0), Q(d1), (at(INNER, d0), at(INNER, d1)), (at(INNER, d0) - .25, at(INNER, d1) - .25))
        k.sides(soff, Q(RB - COURT - 2.2), Q(INNER[-1][0] - .1), (at(INNER, RB - COURT - 2.2) - .24, 25.2), (23.5, 24.95)); k.sides(edge, Q(INNER[-1][0] - .1), Q(INNER[-1][0]), (25.47, 25.47), (24.93, 24.93))
        i = lambda d: at(INNER, d); k.sides([greysheet if ca < 0 else creamsheet, None, creamsheet, None], Q(2.2), Q(5.2), (i(2.2) + .05, i(5.2) + .05), (i(2.2) - .1, i(5.2) - .1))
        if ca == 0: k.sides([None, None, None, greysheet2], Q(.1), Q(5.3), (i(.1) + .05, i(5.3) + .05), (i(.1) - .1, i(5.3) - .1))
    # the plant room on the north-west slope
    F.block(edge, (-26.0, -16.9, 43.8, 59.5), 25.5, 28.75); k.sides(tile, (-26.9, -16.0, 42.9, 60.4), (-22.4, -20.5, 47.5, 55.8), (28.85, 29.75), (28.6, 29.5)); F.block(shade, (-22.4, -20.5, 47.5, 55.8), 29.0, 29.72)
    F.block(creamsheet, (-22.1, -20.8, 48.3, 55.0), 29.6, 30.0); F.plan(post, gon(-21.4, 53.9, .22, 6), 29.9, 31.6)

    # ---------------------------------------------------------------- the courts
    if now:
        F.block(shade, (-C, C, -C, C), FOOT, 24.4)
        for ca in (COURTS[0], COURTS[2]): F.block(shade, (-C, C, ca - C, ca + C), FOOT, 24.4)
        glass_roof(k, c, p); [block(k, c, p, ca, -3.3 if ca > 0 else 3.3) for ca in (COURTS[0], COURTS[2])]
    else: open_courts(k, c, pierced, stone, conc, conc2, pane, post, bronze, dark)

    # ---------------------------------------------------------------- the garden side: the Great Hall's wall on its folds
    face = c('#8e8a82' if now else '#aca79d'); W.box(face, -30, 30, 16.1, TOP + .2, -.2, 2.0); n = 16; s_ = 60 / n
    for i in range(n):
        X = W.moved(u=-30 + i * s_, turn=90); X.relief(conc2, Polygon([(-.1, 14.5), (0, 14.5), (1.96, 16.12), (-.1, 16.12)]), 0, -.5); X = W.moved(u=-30 + i * s_ + .5, turn=90); X.relief(dark, Polygon([(-.1, 15.2), (.06, 15.2), (1.35, 16.12), (-.1, 16.12)]), .02, -s_ + .48)
    # the restaurant: a glass room under two planes that meet in a prow
    z0, z1 = 12.3, 14.1; am = 43.7; roofed = [(-B + .1, 53.4), (-47.65, 53.4), (-56.25, am), (-B + .1, am)]
    for s_ in (1, -1):
        q = [(b, am + s_ * (a - am), z) for (b, a), z in zip(roofed, (z0, z0, z1, z1))]; k.hexa(soff, [(b, a, z - .45) for b, a, z in q], [(b, a, z - .1) for b, a, z in q]); k.hexa(tile, [(b, a, z - .1) for b, a, z in q], q)
        e = q[:3]; k.hexa(edge, [(x[0] - d * .04, x[1] + s_ * d * .04, x[2] - .47) for x, d in ((e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1))], [(x[0] - d * .04, x[1] + s_ * d * .04, x[2] + .02) for x, d in ((e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1))])
        k.hexa(edge, [(x[0] - d * .05, x[1] + s_ * d * .04, x[2] - .47) for x, d in ((e[1], 0), (e[2], 0), (e[2], 1), (e[1], 1))], [(x[0] - d * .05, x[1] + s_ * d * .04, x[2] + .02) for x, d in ((e[1], 0), (e[2], 0), (e[2], 1), (e[1], 1))])
    F.block(stone, (-46.3, -B, 35.6, 51.8), FOOT, 9.15); F.block(pane, (-45.3, -B, 36.2, 51.2), 9.1, 12.05); F.hip(shade, (-45.0, -B - .01, 36.5, 50.9), 11.9, 13.3)
    for V, h, n in ((F.wall(-45.3, am, 'W'), 7.5, 8), (F.wall(-38.4, 51.2, 'N'), 6.9, 7), (F.wall(-38.4, 36.2, 'S'), 6.9, 7)):
        for i in range(n + 1): u = -h + 2 * h * i / n; V.box(post, u - .07, u + .07, 9.15, 12.0, -.05, .09)
    if school: art_school(k, c, p, tile, soff, edge, creamsheet, pane, post, shade)
    if low: low_block(k, c, stone, conc, dark)
    else:                                                                                           # the terrace the rebuilding set in the moat, its door and its bridge
        F.block(c('#a39d93'), (-42.0, -B, -13.5, 13.5), 7.4, 8.86); W.box(dark, -4.4, 4.4, 8.86, 12.3, -.5, .05); W.box(bronze, -4.6, 4.6, 12.3, 12.5, -.5, .12)
        for u in (-4.5, -1.5, 1.5, 4.5): W.box(bronze, u - .06, u + .06, 8.86, 12.4, -.1, .1)
        T = F.wall(-41.9, 0, 'W'); rail(T, post, -13.4, 4.8, 8.86); rail(T, post, 7.6, 13.4, 8.86); rail(F.wall(-36.7, 13.4, 'N'), post, -5.2, 5.2, 8.86); rail(F.wall(-36.7, -13.4, 'S'), post, -5.2, 5.2, 8.86)
        for (b0, z0), (b1, z1) in zip([(-41.8, 8.84), (-43.4, 9.35), (-45.0, 9.35)], [(-43.4, 9.35), (-45.0, 9.35), (-46.6, 8.9)]):
            k.hexa(conc2, [(b0, -7.5, z0 - .2), (b0, -5.0, z0 - .2), (b1, -5.0, z1 - .2), (b1, -7.5, z1 - .2)], [(b0, -7.5, z0), (b0, -5.0, z0), (b1, -5.0, z1), (b1, -7.5, z1)])
            for a in (-7.45, -5.05): k.hexa(post, [(b0, a - .03, z0 + .95), (b0, a + .03, z0 + .95), (b1, a + .03, z1 + .95), (b1, a - .03, z1 + .95)], [(b0, a - .03, z0 + 1.02), (b0, a + .03, z0 + 1.02), (b1, a + .03, z1 + 1.02), (b1, a - .03, z1 + 1.02)]); F.block(post, (b0 - .03, b0 + .03, a - .03, a + .03), z0 - .1, z0 + 1.0)
    # ---------------------------------------------------------------- the moat's edge, rings and poles
    kerb = c('#6b6b6b', DRESSED)
    for q in ((45.3, 46.3, 15, 80), (45.3, 46.3, -89.6, -15), (32.0, 45.3, 15, 15.6), (32.0, 45.3, -15.6, -15), (-45.0, 45.3, -89.6, -88.9)): F.block(kerb, q, 6.0, 8.95)
    for b, a in ((39.5, -82.5), (29.5, -82.5), (-24.5, -82.5), (-34.5, -82.5)):
        for s_ in (0, 1): F.extrude(conc2, Point(b, a).buffer(2.6, quad_segs=5).difference(Point(b, a).buffer(2.3, quad_segs=5)).intersection(rect(b - 3, a - 3 + 3 * s_, b + 3, a + 3 * s_)), 6.0, 9.0)
    for a in (-13.6, 13.6):
        for b in (38.0, 41.5): F.plan(bronze, gon(b, a, .17, 8), 8.4, 19.8)
    return p.models('National Gallery of Victoria')


def rail(W, m, u0, u1, z, h=1.0):
    n = max(1, round((u1 - u0) / 2.2)); W.box(m, u0, u1, z + h - .05, z + h, -.03, .03); W.box(m, u0, u1, z + .5, z + .53, -.02, .02)
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; W.box(m, u - .03, u + .03, z - .05, z + h, -.03, .03)


def arms(k, W, c):
    """Norma Redpath's arms of Victoria, in bronze black and polished, blocked out in the round: placed in pixels of Sievers' photograph, 351 to the metre, its middle at (662, 487)."""
    black, dim, mid, bright = c('#1d1b19'), c('#54493c'), c('#7d715f'), c('#c0b397'); t = np.linspace(0, 2 * math.pi, 41)[:-1]; n = 2.75; S = 351.
    U, V = lambda x: (x - 662) / S, lambda y: (487 - y) / S
    oval = lambda a, b: [(a * np.sign(np.cos(x)) * abs(np.cos(x)) ** (2 / n), b * np.sign(np.sin(x)) * abs(np.sin(x)) ** (2 / n)) for x in t]; o, i = oval(1.34, 1.09), oval(1.13, .87)
    for h in (slice(0, 21), slice(20, 41)): a = (o + o[:1])[h]; b = (i + i[:1])[h]; W.relief(black, Polygon(a + b[::-1]), .27, -.05)
    W.relief(mid, Polygon(oval(1.16, .90)), .06, -.05)
    flat = lambda m, pts, d, back=.0: W.relief(m, Polygon([(U(x), V(y)) for x, y in pts]), d, back)
    def turned(m, rings, k_=8, deep=.75):
        """A rounded body through rings (x, y, half its width), from the foot up, standing half out of the field."""
        loft(m, [[np.array(W.P(U(x) + h / S * math.cos(q), V(y), .07 + deep * h / S * math.sin(q))) for q in np.arange(k_) * 2 * math.pi / k_] for x, y, h in rings])
    def limb(m, pts, r0, r1, d=.12):
        """An arm, a stem, a horn: a tube along points (x, y), r0 thick at its start and r1 at its end."""
        q = [np.array(W.P(U(x), V(y), d)) for x, y in pts]; tube(m, q, r0 / S, 6, r1 / S)
    ball = lambda m, x, y, r, d=.12: turned_ball(W, m, U(x), V(y), d, r / S)
    # the shield and the Southern Cross
    flat(dim, [(538, 338), (600, 318), (725, 318), (797, 342), (794, 542), (748, 596), (665, 628), (584, 596), (540, 542)], .12); flat(mid, [(550, 347), (603, 331), (722, 331), (785, 351), (782, 535), (742, 583), (665, 612), (590, 583), (552, 535)], .17)
    for x, y, r in ((663, 388, 28), (607, 432, 28), (733, 445, 28), (693, 480, 16), (665, 556, 28)): flat(bright, [(x + (r if j % 2 else r * .5) * math.cos(j * math.pi / 7 + .3), y + (r if j % 2 else r * .5) * math.sin(j * math.pi / 7 + .3)) for j in range(14)], .21, .1)
    # Peace and Prosperity: robe, its folds, body, head, arms
    for sx, robe, waist, chest, neck, head, folds in ((1, (422, 614, 62), (440, 402, 52), (446, 330, 64), (462, 268, 17), (465, 232), (376, 398, 420, 442, 464)), (-1, (902, 616, 56), (898, 414, 52), (882, 340, 62), (862, 282, 17), (856, 250), (862, 882, 904, 926, 946))):
        turned(mid, [robe, (sum((robe[0], waist[0])) / 2, 510, 58), waist]); turned(black, [waist, chest, (neck[0], neck[1] + 20, 46), neck]); ball(black, *head, 33, .15); ball(mid, head[0] + 6 * sx, head[1] + 6, 24, .19)
        for j, x in enumerate(folds): y0 = robe[1] - 4; limb(bright if j % 2 == 0 else dim, [(x, y0), (x + (waist[0] - robe[0]) * .5, 505), (waist[0] + (x - robe[0]) * .75, 412)], 8, 5, .175 - .004 * (j - 2) ** 2)
        flat(dim, [(robe[0] - 74, 622), (robe[0] + 76, 622), (robe[0] + 88, 640), (robe[0] + 40, 690), (robe[0] - 40, 690), (robe[0] - 86, 648)], .16); limb(bright, [(robe[0] + 8 * sx, 628), (robe[0] + 82 * sx, 630)], 7, 7, .19)
    limb(bright, [(498, 296), (520, 322), (556, 332)], 15, 9, .17); limb(bright, [(834, 308), (812, 326), (782, 336)], 15, 9, .17)
    limb(bright, [(404, 300), (388, 372), (336, 424)], 15, 9, .18); limb(black, [(330, 440), (322, 360), (326, 272)], 6, 3, .16)                                                     # she holds up the olive
    for j, (x, y) in enumerate([(325, 290), (322, 315), (321, 340), (321, 365), (323, 390)]):
        for e in (-1, 1): flat(black, [(x, y + 6), (x + e * 15, y - 8), (x + e * 21, y - 22), (x + e * 6, y - 12)], .17, .1)
    limb(bright, [(934, 320), (956, 380), (958, 436)], 14, 9, .18); limb(mid, [(958, 430), (986, 486), (968, 548), (926, 588)], 8, 30, .2)                                         # and she the horn of plenty
    for x, y, r in ((904, 598, 15), (922, 612, 14), (900, 622, 12), (938, 604, 12)): ball(bright, x, y, r, .21)
    # the kangaroo with the crown in its paws, on a wreath
    for j in range(6): ball(bright if j % 2 else black, 608 + 16 * j, 313, 12, .17)
    turned(black, [(634, 300, 42), (632, 268, 46), (642, 236, 32), (654, 205, 18), (660, 186, 14)]); limb(black, [(654, 200), (662, 180)], 15, 15, .26); limb(mid, [(650, 176), (674, 173), (698, 183)], 16, 8, .33); limb(mid, [(656, 166), (646, 144)], 7, 3, .33); limb(mid, [(664, 164), (664, 141)], 7, 3, .33)
    limb(black, [(646, 226), (668, 238), (684, 228)], 9, 6, .2); flat(bright, [(668, 226), (670, 198), (678, 210), (685, 194), (692, 210), (701, 198), (702, 226)], .24, .15)
    # the ground they stand on, and the scroll: PEACE AND PROSPERITY
    for x, y, r in ((560, 640, 16), (590, 664, 18), (628, 676, 20), (662, 690, 26), (700, 676, 20), (738, 664, 18), (768, 642, 16), (645, 722, 18), (680, 724, 18)): ball(black if r > 17 else dim, x, y, r, .09)
    a = [(452, 700), (520, 745), (600, 770), (680, 774), (770, 758), (872, 712)]; b = [(444, 724), (508, 770), (594, 797), (682, 801), (780, 785), (882, 738)]
    for p0, p1, q1, q0 in zip(a, a[1:], b[1:], b): flat(bright, [p0, p1, q1, q0], .2)
    for j in range(20):
        if j in (5, 9): continue
        f = (j + .7) / 20.4 * 5; x, y = (float(np.interp(f, range(6), [(p[m] + q[m]) / 2 for p, q in zip(a, b)])) for m in (0, 1)); flat(black, [(x - 4, y - 7), (x + 4, y - 7), (x + 4, y + 7), (x - 4, y + 7)], .22, .1)


def turned_ball(W, m, u, w, d, r, n=7): loft(m, [[np.array(W.P(u + q * r * math.cos(t), w + h * r, d + q * r * math.sin(t))) for t in np.arange(n) * 2 * math.pi / n] for q, h in ((.35, -.95), (.9, -.45), (.9, .45), (.35, .95))])


def glass_roof(k, c, p):
    """The glass over the middle court, raised 0.8 m in its middle like a cushion, on a low curb."""
    F = k.F; glass, steel, curb = p('#5e8580', GLASS), c('#c6cecb'), c('#8e9490'); h, n = 15.85, 6; q = np.linspace(-h, h, n + 1); z = lambda x, y: 27.95 + .78 * (1 - (x / h) ** 2) * (1 - (y / h) ** 2)
    k.sides(curb, (-h - .1, h + .1, -h - .1, h + .1), (-h + .9, h - .9, -h + .9, h - .9), (27.8, 27.8), (25.4, 25.4)); k.sides(steel, (-h - .2, h + .2, -h - .2, h + .2), (-h + .2, h - .2, -h + .2, h - .2), (27.98, 27.98), (27.7, 27.7))
    for x0, x1 in zip(q, q[1:]):
        for y0, y1 in zip(q, q[1:]): r = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; k.hexa(glass, [(x, y, 27.1) for x, y in r], [(x, y, z(x, y)) for x, y in r])
    for i in range(1, 20):
        x = -h + 2 * h * i / 20; e = .09 if i % 5 == 0 else .05; zz = lambda s: float(np.interp(s, q, [z(x, y) if i % 1 == 0 else 0 for y in q]))
        g = lambda x_, y_: float(np.interp(x_, q, [np.interp(y_, q, [z(a, b) for b in q]) for a in q]))
        for y0, y1 in zip(q, q[1:]):
            for sw in (0, 1):
                P = lambda u, v, dz: (v, u, g(v, u) + dz) if sw else (u, v, g(u, v) + dz)
                lo = [P(x - e, y0, 0), P(x + e, y0, 0), P(x + e, y1, 0), P(x - e, y1, 0)]; ctr = [P(x, y0, 0)[2], P(x, y0, 0)[2], P(x, y1, 0)[2], P(x, y1, 0)[2]]; d = .09 if sw else .12
                k.hexa(steel, [(b, a, z_ - .1) for (b, a, _), z_ in zip(lo, ctr)], [(b, a, z_ + d) for (b, a, _), z_ in zip(lo, ctr)])


def block(k, c, p, ca, turn):
    """One of the two blocks of galleries the rebuilding stood in the outer courts, as it shows over the roof: a band of glass under a pale lid with sixteen small
    lanterns, and pairs of ducts that climb over its eaves on three sides."""
    t = math.radians(turn); co, si = math.cos(t), math.sin(t); T = lambda x, y: (x * co - y * si, ca + x * si + y * co); F = k.F; lid, lid2, glass, line, duct = c('#b9c6c1'), c('#a5b3ae'), c('#4d5a5c'), c('#3c4546'), c('#aebbb7'); out = 1 if ca > 0 else -1
    sq = lambda h, g=None: [T(-h, -(g or h)), T(h, -(g or h)), T(h, g or h), T(-h, g or h)]
    def box(m, x0, x1, y0, y1, z0, z1): F.plan(m, [T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)], z0, z1)
    def ringed(m, h0, h1, top, foot):
        a, b = sq(h0), sq(h1)
        for i in range(4): j = (i + 1) % 4; e = [a[i], a[j], b[j], b[i]]; k.hexa(m, [(*q, z) for q, z in zip(e, (foot[0], foot[0], foot[1], foot[1]))], [(*q, z) for q, z in zip(e, (top[0], top[0], top[1], top[1]))])
    F.plan(glass, sq(13.1), 24.4, 28.7)
    for i in range(9):
        u = -12.9 + 25.8 * i / 8
        for x, y in ((u, 13.1), (u, -13.1), (13.1, u), (-13.1, u)): box(lid2, x - .08, x + .08, y - .08, y + .08, 25.0, 28.7)
    F.plan(lid2, sq(14.15), 28.55, 28.8); ringed(lid, 14.3, 9.6, (29.02, 29.3), (28.7, 28.9)); F.plan(lid, sq(9.6), 28.9, 29.24)
    for x0, x1, y0, y1 in ((-9.7, 9.7, 9.45, 9.7), (-9.7, 9.7, -9.7, -9.45), (-9.7, -9.45, -9.45, 9.45), (9.45, 9.7, -9.45, 9.45), (-.13, .13, -9.45, 9.45)): box(line, x0, x1, y0, y1, 29.1, 29.34)
    for i in range(4):
        for j in range(4): x, y = (-7.2, -2.7, 2.7, 7.2)[i], -6.9 + 4.6 * j; F.plan(lid2, [T(x + a * .7, y + b * .7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 29.2, 29.75, taper=.1, about=T(x, y))
    for dx, dy in ((1, 0), (-1, 0), (0, out)):                                                      # the ducts: out from the lid, then down to the old roof
        for e in (-1.15, 1.15):
            g = lambda r, s: (dx * r - dy * s, dy * r + dx * s)
            for (r0, za), (r1, zb) in zip([(10.4, 29.15), (14.6, 29.35), (16.3, 26.2)], [(14.6, 29.35), (16.3, 26.2)]):
                q = [g(r0, e - .62), g(r0, e + .62), g(r1, e + .62), g(r1, e - .62)]; k.hexa(duct, [(*T(*x), z) for x, z in zip(q, (za, za, zb, zb))], [(*T(*x), z + .95) for x, z in zip(q, (za, za, zb, zb))])


def open_courts(k, c, pierced, stone, conc, conc2, pane, post, bronze, dark):
    """The three courts as they were until the rebuilding: bamboo to the south, sculpture in the middle, and the Playhouse court, ringed with galleries, to the north."""
    F = k.F; Z = 24.9; H = COURT
    around = lambda ca, h: [('N', F.wall(0, ca - h, 'N')), ('E', F.wall(-h, ca, 'E')), ('S', F.wall(0, ca + h, 'S')), ('W', F.wall(h, ca, 'W'))]
    # bamboo: plain bluestone, tall windows in pairs at the foot, black pebbles, drums of stone
    ca = COURTS[0]; F.block(c('#4f5152'), (-H - .3, H + .3, ca - H - .3, ca + H + .3), FOOT, 8.9); rnd = random.Random(5)
    for _, V in around(ca, H): pierced(V, stone, H, 8.5, Z, [(u - 1.25, u + 1.25, 9.1, 14.6) for u in (-9.9, -6.5, -1.7, 1.7, 6.5, 9.9)])
    for b, a, r, z in ((-5, -6, 1.3, 9.5), (-2.6, -7.6, 1.2, 9.4), (-4.6, -9.2, 1.0, 9.6), (-1.0, -5.2, .9, 9.6), (3.2, -8.4, 1.3, 9.3), (5.6, 3.6, .8, 9.3), (-7.5, 2.2, .8, 9.3)): F.plan(conc2, gon(b, ca + a, r, 12), 8.9, z)
    leaf, leaf2 = c('#5f6f45'), c('#6f7d4e')
    for i in range(26):
        b, a = [(rnd.uniform(-12, -8), rnd.uniform(-11, 11)), (rnd.uniform(8, 12), rnd.uniform(-11, 11)), (rnd.uniform(-8, 8), rnd.uniform(7.5, 12)), (rnd.uniform(-6, 2), rnd.uniform(-12, -3))][i % 4]; h = rnd.uniform(4.5, 8); F.plan((leaf, leaf2)[i % 2], gon(b, ca + a, .35, 5), 8.9, 8.9 + h * .45, taper=2.6, about=(b, ca + a)); F.plan((leaf, leaf2)[i % 2], gon(b, ca + a, .91, 5), 8.9 + h * .45, 8.9 + h, taper=.25, about=(b, ca + a))
    # sculpture: folded bluestone north and south, folded glass between concrete piers east and west
    F.block(c('#9b978f'), (-H - .3, H + .3, -H - .3, H + .3), FOOT, 8.85)
    for side, V in around(0, H):
        V.box(stone, -H, H, 8.5, Z, -.3, 0); w = 2 * H / 7
        for i in range(7):
            u = -H + (i + .5) * w; r = [(u - w / 2, -.2), (u - w / 2 + .02, 0), (u, 1.75), (u + w / 2 - .02, 0), (u + w / 2, -.2)]
            if side in 'NS' or i in (0, 6): V.prism(stone, r, 8.5, Z)
            else:
                V.prism(pane, r, 8.85, 23.4); V.prism(bronze, [(u - .13, 1.55), (u, 1.9), (u + .13, 1.55)], 8.85, 23.5)
                for z in (12.1, 15.5, 18.9, 22.3): V.prism(bronze, [(u - w / 2, 0), (u, 1.79), (u + w / 2, 0), (u, 1.6)], z, z + .16)
        if side in 'EW':
            for i in range(1, 7): u = -H + i * w; V.box(conc, u - .3, u + .3, 8.85, Z, -.2, .55)
        else:
            for i in range(7):
                if i % 2: u = -H + (i + .5) * w; X = V.moved(u=u - w / 4, d=.875, turn=math.degrees(math.atan2(1.75, w / 2))); X.box(dark, -.75, .75, 14.6, 16.4, -.3, .04)
    # Playhouse: rendered walls, three galleries with concrete rails on thin posts
    ca = COURTS[2]; F.block(c('#a39d92'), (-H - .3, H + .3, ca - H - .3, ca + H + .3), FOOT, 8.85); wall, rails = c('#8e8980'), c('#b5b0a6'); g = 10.5; fl = (12.3, 15.7, 19.1)
    for _, V in around(ca, H): pierced(V, wall, H, 8.5, Z, [(u - .85, u + .85, z, z + 2.5) for u in (-8.2, -5.8, 5.8, 8.2) for z in (8.9, *(f + .05 for f in fl))])
    for z in fl: k.sides(rails, (-g, g, ca - g, ca + g), (-H, H, ca - H, ca + H), (z, z), (z - .35, z - .35)); k.sides(conc2, (-g, g, ca - g, ca + g), (-g - .12, g + .12, ca - g - .12, ca + g + .12), (z + .8, z + .8), (z, z)); k.sides(rails, (-g + .04, g - .04, ca - g + .04, ca + g - .04), (-g - .2, g + .2, ca - g - .2, ca + g + .2), (z + 1.05, z + 1.05), (z + .8, z + .8))
    for x in np.linspace(-g, g, 6):
        for b, a in ((x, g), (x, -g), *(((g, x), (-g, x)) if abs(x) < g - .1 else ())): F.block(rails, (b - .14, b + .14, ca + a - .14, ca + a + .14), 8.8, 24.95)
    for i in range(3): F.block(c('#8a857c'), (-g + 1.5, g - 1.5, ca - g + 1.5 + 6.2 * i, ca - g + 1.9 + 6.2 * i), 8.8, 9.0)


def art_school(k, c, p, tile, soff, edge, cream, pane, post, shade):
    """The gallery's art school, three-cornered under a low three-sided roof, and the link to it; offices and the library now."""
    F = k.F; T = [(-46.05, -15.5), (-46.05, -72.5), (-96.75, -44.1)]; g = np.mean(T, 0); wall = c('#99938a'); z0, z1 = 14.95, 18.1
    near = lambda s: [tuple(g + (np.array(q) - g) * s) for q in T]; z = lambda s: z1 - (z1 - z0) * s
    for i in range(3):
        j = (i + 1) % 3; a, b = T[i], T[j]; k.hexa(tile, [(*a, z0 - .2), (*b, z0 - .2), (*g, z1 - .2)], [(*a, z0), (*b, z0), (*g, z1)])
        x, y, x2, y2 = near(.64)[i], near(.64)[j], near(.43)[i], near(.43)[j]; q = [(*x, z(.64)), (*y, z(.64)), (*y2, z(.43)), (*x2, z(.43))]; k.hexa(cream, [(u, v, w - .1) for u, v, w in q], [(u, v, w + .05) for u, v, w in q])
        a1, b1 = near(1.004)[i], near(1.004)[j]; k.hexa(edge, [(*a, z0 - .55), (*b, z0 - .55), (*b1, z0 - .55), (*a1, z0 - .55)], [(*a, z0 + .02), (*b, z0 + .02), (*b1, z0 + .02), (*a1, z0 + .02)])
    F.plan(soff, T, z0 - .53, z0 - .2); s = .885; q = near(s); F.plan(wall, near(s - .02), FOOT, 14.45)
    for i in range(3):
        j = (i + 1) % 3; (b0, a0), (b1, a1) = q[i], q[j]; n = math.hypot(b1 - b0, a1 - a0); d = np.array([b1 - b0, a1 - a0]) / n; out = np.array([(b0 + b1) / 2, (a0 + a1) / 2]) - g; nrm = np.array([d[1], -d[0]]); nrm = nrm if nrm @ out > 0 else -nrm
        V = F.wall((b0 + b1) / 2, (a0 + a1) / 2, math.degrees(math.atan2(nrm[0], nrm[1]))); h = n / 2; us = [u for m in (-16.5, -5.5, 5.5, 16.5) for u in (m - 1.9, m, m + 1.9)]; x = -h
        for u in us: V.box(wall, x, u - .55, FOOT, 14.45, -.5, 0); V.box(pane, u - .6, u + .6, 9.4, 14.45, -1.3, -.28); V.box(wall, u - .55, u + .55, FOOT, 9.4, -.5, 0); V.box(wall, u - .55, u + .55, 11.8, 12.3, -.5, -.12); x = u + .55
        V.box(wall, x, h, FOOT, 14.45, -.5, 0)
    F.block(wall, (-48.5, -B, -53.0, -36.4), FOOT, 9.2); F.block(pane, (-48.4, -B, -52.6, -36.8), 9.1, 12.25)
    for e in (-1, 1):
        lo = [(-B + .1, -44.7 + e * 9.3, 12.4), (-49.5, -44.7 + e * 9.3, 12.4), (-49.5, -44.7, 13.9), (-B + .1, -44.7, 13.9)]; k.hexa(soff, [(b, a, z - .4) for b, a, z in lo], [(b, a, z - .1) for b, a, z in lo]); k.hexa(tile, [(b, a, z - .1) for b, a, z in lo], lo)
        V = F.wall(-39.9, -44.7 + e * 7.9, 'N' if e > 0 else 'S')
        for i in range(8): u = -7.6 + 15.2 * i / 7; V.box(post, u - .07, u + .07, 9.2, 12.1, -.05, .09)
    F.hip(shade, (-48.2, -B - .01, -52.3, -37.1), 12.0, 13.1)


def low_block(k, c, stone, conc, dark):
    """A low stone block that stood in the moat under the Great Hall, its upper wall folded in triangles, as Sievers photographed it in 1968."""
    F = k.F; q = (-41.4, -B, -24.5, 10.1); top = 11.9; F.block(stone, q, FOOT, 9.5); F.block(dark, (-41.1, -B, -24.2, 9.8), 9.5, 11.8); F.block(conc, q, 11.75, top)
    for V, h, n in ((F.wall(-41.4, -7.2, 'W'), 17.3, 6), (F.wall(-36.41, 10.1, 'N'), 4.99, 2)):
        w = 2 * h / n
        for i in range(n): u = -h + i * w; V.relief(conc, Polygon([(u + .02, 11.76), (u + w - .02, 11.76), (u + w / 2 + .25, 9.5), (u + w / 2 - .25, 9.5)]), 0, -.35)
    for a in (7, 1, -5): F.plan(conc, gon(-36.5, a, 1.9, 12), 11.9, 12.1)
