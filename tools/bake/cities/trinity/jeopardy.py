"""Jeopardy, the Memorial Building, Trinity College (McGlashan and Everist, 1957-58), on the east side of the Bulpadock.

Three floors of load-bearing cream brick under a thin dark edge, for 48 students: sheer walls crossed by three strips of windows, which are
sunk 10 cm and run from one end wall to the other. Each strip repeats a window of four lights, a panel of green mosaic, a window of two and
another panel, 9.21 m in all, four and a half times over. To the north is an open stair behind glass, with a brick wall to its north and a flat roof on a white
edge. To the south a later block, a little lower, widens the plan: in the photograph of 1958 the building stops where that block begins, with
an iron stair on its end wall. The precast, prestressed floors were the first used throughout a building in Melbourne; John Holland built it in eight months.

Sources
  Judith Trimble, "Historical Jeopardy" (the college's site, 13 June 2013): the architects, the builder, the structure, the glazed stair.
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), good to about 0.25 m: every wall's plane; the roofs, among them the long block's, which falls
    0.9 m from both eaves and both ends to a gutter down the middle; the projection's sloping top; the plant's screens and the solar collector; and, as
    bands of colour, that the east wall has strips at the west's three levels, that the south wall is plain, that the later block's north-east
    corner is glass and pale panels from 43 m up, and where the stair's brick north wall stops and its landings begin.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 815049: the plan, which the cloud agrees with (its east wall is 0.35 m out).
  The college's photograph of the west front, 1440 pixels wide and nearly square on: 28.5 pixels to a metre, scaled between the surveyed north end
    and the end wall of 1958. Every window, mullion, panel, sill and ventilator of the front and the stair's six mullions and four rails are read from it,
    to about 4 cm. The floors are 2.83 m apart by it. The fourth window of two lights has kept the wide middle post that all of them had in 1958.
  The college's photograph of the completed building, 1958: the whole front to its south end, which the modern one cuts off.
  The college's view of the campus from the air, from the north-west, 2021: the roofs and what stands on them, the stair's north wall and landings, the
    projection's two windows.
  The college's photograph of the Gateway Building, whose ground-floor glass reflects Jeopardy's south end: the projection's windows, sills, door and
    ventilator, the strips of the later block behind it, and the low cupboards beside it. Levels from it agree with the view from the air to 0.1 m.
  The college's photograph of the Bulpadock: the stair, seen through.
Nothing is copied from the photographs. The architects' own drawings ("Trinity College, House Block", 1957) are in the McGlashan Everist
archive at Deakin University, Geelong, and were not seen.

The brick chimney with a dish on it that stands over the roof in the photograph of the west front is not Jeopardy's, and the first drawing's is
gone: the survey and the view from the air have nothing there. It is the top of some larger building behind.

Estimated: the order of windows and panels along the east wall, drawn as the west's, and its ventilators; the widths of the later block's east
window and of the strips on its west wall (to about 0.3 m); the mullions of the stair's east side, its door and the steps to it; the flights' exact run behind the glass, the
doors to the corridors and the lamps; the plant inside its screens, the boxes, ladder and pipe on the later block's roof; which blinds are down. No
night photograph was found: the stair's lamps and the lit windows are a guess, and nothing is floodlit.
Left out: the brick's courses, the white and red chips in the green mosaic, weep holes, the aerials, the bicycle hoops and the hedge.
"""
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities.painted import CLEAR, GLASS, LIT
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 54.7, (72.4, 86.5, -79.8, -25.8), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

FOOT, WEST, EAST = 41.3, 74.05, 83.33                              # below the lowest ground beside it; the long walls' planes
NORTH, END, SOUTH = -31.0, -72.8, -79.22                           # the long block's north wall, its south wall of 1958, and the later south block's
STRIPS, HIGH, PARAPET = (44.01, 46.84, 49.67), 1.05, 52.5          # the sills of the three strips, their height, and the brick's top: a floor is 2.83 m
FLOORS = (43.05, 45.9, 48.7)
PIER = .39                                                         # the end walls' thickness, which shows at each end of the front
FOUR, TWO, TILE = 4.21, 2.38, 1.31                                 # the widths that repeat: a window of four lights, one of two, and the tile between
BAY = FOUR + TWO + 2 * TILE                                        # 9.21 m, four and a half times over
VENTS = (-32.51, -34.64, -37.00, -39.15, -41.43, -43.60, -46.16, -48.32, -50.63, -53.06, -55.38, -57.52, -59.92, -62.08, -64.71, -66.83, -69.24, -71.35)
LANES = (52.38, 51.2, 48.42, 45.6, 42.7)                           # the rows of brick ventilators


def basin(k, m, outer, inner, foot, low, high):
    """A roof that falls inward: from the rectangle `outer` at `high` down to the flat rectangle `inner` at `low`, solid down to `foot`."""
    c = lambda q, z: [k.P(b, a, z) for b, a in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))]          # anticlockwise seen from above
    f = [(0, 2, 1), (0, 3, 2), (8, 9, 10), (8, 10, 11)]
    for i in range(4):
        j = (i + 1) % 4; f += [(i, j, 4 + j), (i, 4 + j, 4 + i), (4 + i, 4 + j, 8 + j), (4 + i, 8 + j, 8 + i)]
    m.add(np.array(c(outer, foot) + c(outer, high) + c(inner, low)), np.array(f))


def jeopardy():
    k = Kit(); F = k.F
    brick, sill, joint, cap = k.c('#dcbd88'), k.c('#cba873'), k.c('#6d5a42'), k.c('#4c4a4a')
    tile, edge, frame, pale = k.c('#6d9280', .4), k.c('#cdc8ba'), k.c('#35343b'), k.c('#d9d6c9')
    steel, metal, white, slab = k.c('#c6c0c4'), k.c('#a9acb2'), k.c('#efeee9'), k.c('#bdb8ac')
    dull, blind, clear = k.gl, k.p('#8b9aa3', GLASS), k.p('#b9c6ca', CLEAR)

    def lights(X, w, z, cuts, pulled, d=-.1, back=-.3, h=HIGH):
        """A dark aluminium window w wide from X's u = 0. cuts: its mullions as (middle, half width); pulled: the lights with their blinds down."""
        X.relief(frame, rect(0, z, w, z + h).difference(rect(.09, z + .1, w - .09, z + h - .13)), d, back)
        for c, e in cuts: X.box(frame, c - e, c + e, z + .08, z + h - .1, back, d - .02)
        ends = [.09] + [v for c, e in cuts for v in (c - e, c + e)] + [w - .09]
        for i in range(len(ends) // 2): X.box(blind if i in pulled else dull, ends[2 * i] - .02, ends[2 * i + 1] + .02, z + .08, z + h - .11, back, d - .07)

    def front(b, side, run, skip=()):
        """One long wall: brick bands between the strips, which are sunk 10 cm, and its ventilators. run(j) gives the strips' parts from the
        north end as (kind, blinds down); skip: what the ventilators' rows leave out."""
        W = F.wall(b, 0, side); s = 1 if side == 'W' else -1; u = lambda a: -s * a           # u runs to the right of someone facing it: south on the west front
        lo, hi = sorted((u(NORTH - PIER), u(END + PIER))); tops = [FOOT] + [z + HIGH for z in STRIPS]
        for z0, z1 in zip(tops, [*STRIPS, PARAPET]): W.box(brick, lo - .02, hi + .02, z0, z1, -.13 if z1 == PARAPET else -.4, 0)
        for z in STRIPS: W.box(sill, lo, hi, z - .1, z, -.2, .035)
        for z in STRIPS: W.box(cap, lo, hi, z + HIGH - .05, z + HIGH + .01, -.2, .02)
        for a0, a1 in ((NORTH - PIER, NORTH), (END, END + PIER)): W.box(brick, *sorted((u(a0), u(a1))), FOOT, PARAPET, -.13, .05)
        for a in (NORTH - PIER - .02, END + PIER + .02): W.box(joint, u(a) - .025, u(a) + .025, FOOT, PARAPET - .05, -.1, .03)
        for j, z in enumerate(STRIPS):
            at = NORTH - PIER
            for n, (kind, pulled) in enumerate(run(j)):
                w = {'four': FOUR, 'two': TWO, 'old': TWO, 'tile': TILE}[kind]; X = k.at(W, u(at) if s > 0 else u(at - w)); at -= w
                if kind == 'tile':
                    X.box(edge, 0, .09, z, z + HIGH, -.3, -.05); X.box(edge, w - .09, w, z, z + HIGH, -.3, -.05); X.box(tile, .08, w - .08, z, z + HIGH, -.3, -.075); continue
                cuts = {'four': [(1.07, .035), (2.1, .06), (3.12, .035)], 'two': [(1.2, .04)], 'old': [(.57, .04), (1.19, .2), (1.84, .04)]}[kind]
                lights(X, w, z, cuts, pulled)
        for i, z in enumerate(LANES): k.row(W, [u(a) for a in VENTS if (i, a) not in skip], lambda X: X.box(joint, -.11, .11, z - .025, z + .025, -.1, .012))

    # ---- the long block: a core, the two fronts, the end walls, and a roof that falls from both eaves to a gutter down the middle
    F.block(brick, (WEST + .3, EAST - .3, END + .05, NORTH - .05), FOOT, 51.4)
    blinds = ((0, 3), (2,), (0,), (1,)), ((0, 1, 3), (), (0, 1, 2), (0,)), ((0, 1, 2, 3), (0, 1), (0, 1, 2), ()), ((0, 3), (0,), (), (0, 1))
    def west(j):
        for m in range(4):
            q = blinds[(m + j) % 4]; yield 'four', q[0]; yield 'tile', (); yield ('old', (1, 2)) if m == 3 else ('two', q[1]); yield 'tile', ()
        yield 'four', ((3,), (2,), ())[j]
    def east(j):
        for m in range(4): q = blinds[(3 * m + j + 1) % 4]; yield 'four', q[2]; yield 'tile', (); yield 'two', q[3]; yield 'tile', ()
        yield 'four', (1,)
    front(WEST, 'W', west, {(4, a) for a in VENTS[-2:-1]}); front(EAST, 'E', east)
    for a0, a1 in ((NORTH - .13, NORTH), (END, END + .13)): F.block(brick, (WEST + .05, EAST - .05, a0, a1), FOOT, PARAPET)
    basin(k, metal, (WEST + .03, EAST - .03, END + .03, NORTH - .03), (77.84, 78.36, -71.3, -32.6), 51.3, 51.67, 52.54)
    F.block(white, (77.84, 78.36, -71.3, -32.6), 51.6, 51.75)
    for q in ((WEST - .05, WEST + .05, END - .05, NORTH + .05), (EAST - .05, EAST + .05, END - .05, NORTH + .05), (WEST + .05, EAST - .05, NORTH - .05, NORTH + .05), (WEST + .05, EAST - .05, END - .05, END + .05)): F.block(cap, q, PARAPET - .02, 52.58)

    # ---- the stair: a brick wall to the north, glass to the west, east and round the north-east corner, two flights and their landings behind it
    b0, b1, a1, head = 74.42, 82.85, -26.35, 51.15; W = F.wall(b0 + .12, 0, 'W'); in0, in1 = NORTH - .05, a1 - .38
    F.block(brick, (b0, 79.75, in1, a1), FOOT, head); F.block(white, (b0 - .1, b1 + .15, NORTH - .05, a1 + .1), head, 51.3); F.block(k.c('#8d8478'), (b0 - .1, b1 + .15, NORTH - .02, a1 + .1), 51.28, 51.36)
    F.block(k.c('#c7b391'), (b0 - .02, b1 + .07, NORTH + .02, a1 + .02), 51.3, 51.43)
    u0, u1 = -in1, -NORTH; bars = [26.87 + .57 + .603 * i for i in range(6)]
    W.box(clear, u0, u1, 42.6, head, -.03, .0)
    k.row(W, bars, lambda X: X.box(steel, -.035, .035, 42.6, head, -.06, .1))
    for z in (44.29, 45.75, 47.11, 48.48): W.box(steel, u0, u1, z - .06, z + .06, -.05, .08)
    W.box(frame, u0, u1, head - .1, head, -.05, .05); W.box(brick, u0, u1, FOOT, 42.65, -.15, .05)
    E = F.wall(b1, 0, 'E'); Y = F.wall(0, a1 - .12, 'N')                       # the east side and its return, in darker frames
    for X, c0, c1 in ((E, NORTH, a1 - .12), (Y, -b1, -79.75)):
        X.box(clear, c0, c1, 42.95, head, -.03, 0); n = round((c1 - c0) / .8); k.row(X, [c0 + (c1 - c0) * i / n for i in range(n + 1)], lambda Z: Z.box(frame, -.03, .03, 42.9, head, -.06, .05))
        X.box(pale, c0, c1, 50.95, head, -.06, .02); X.box(k.c('#c3b596'), c0, c1, FOOT, 43.0, -.3, .06)
        for z in FLOORS[1:]: X.box(white, c0, c1, z - .22, z, -.1, .09)
        X.box(frame, c0, c1, 45.1, 45.2, -.05, .05)
    Y.box(frame, -81.9, -80.5, 43.0, 45.15, -.06, .06); [Y.box(dull, c - .29, c + .29, 43.1, 45.05, 0, .09) for c in (-81.53, -80.87)]
    half, back, mid = 75.85, 78.2, (in0 + in1) / 2
    F.block(slab, (b0 + .2, b1 - .1, NORTH, in1), 42.85, FLOORS[0])
    for i, z in enumerate(FLOORS[1:]):
        F.block(slab, (back, b1 - .05, NORTH, in1 if i else in1), z - .22, z); F.block(slab, (b0 + .2, half, NORTH, in1), z - 1.42 - .2, z - 1.42)          # a floor's landing, and the half landing under the west glass
        for lo, a, run in ((z - 2.84, in1 - .1, -1), (z - 1.42, mid - .1, 1)):                                # up westward by the north wall, then back east
            n = 8; rise, go = 1.42 / n, (back - half) / n
            for t in range(n): x = back - (t + .5) * go if run < 0 else half + (t + .5) * go; F.block(slab, (x - .15, x + .15, a - 1.35, a), lo + (t + 1) * rise - .05, lo + (t + 1) * rise)
            S = F.wall(0, a, 'S'); p = [(back, lo), (half, lo + 1.42)] if run < 0 else [(half, lo), (back, lo + 1.42)]
            for off in (.12, 1.25): S.moved(d=off).relief(cap, Polygon([(p[0][0], p[0][1] - .18), (p[1][0], p[1][1] - .18), (p[1][0], p[1][1] + .02), (p[0][0], p[0][1] + .02)]) if p[0][0] < p[1][0] else Polygon([(p[1][0], p[1][1] - .18), (p[0][0], p[0][1] - .18), (p[0][0], p[0][1] + .02), (p[1][0], p[1][1] + .02)]), .03, -.03)
            q = sorted(p); S.moved(d=.68 if run < 0 else .05).relief(cap, Polygon([(q[0][0], q[0][1] + .88), (q[1][0], q[1][1] + .88), (q[1][0], q[1][1] + .94), (q[0][0], q[0][1] + .94)]), .03, -.03)
        R = F.wall(back, 0, 'W'); R.box(cap, -mid if i == 0 else u0, u1, z + .95, z + 1.0, -.03, .03); n = 11
        k.row(R, [u0 + .25 + (u1 - u0 - .4) * t / n for t in range(n + 1)] if i else [-mid + .1 + .3 * t for t in range(7)], lambda X: X.box(pale, -.02, .02, z, z + .95, -.02, .02))
        for X, c0, c1 in ((E, NORTH + .1, a1 - .3), (Y, -b1 + .2, -79.85)): n = round((c1 - c0) / .22); k.row(X, [c0 + (c1 - c0) * t / n for t in range(n + 1)], lambda Z: Z.box(pale, -.015, .015, z, z + .95, -.16, -.13)); X.box(cap, c0, c1, z + .95, z + 1.0, -.18, -.12)
    D = F.wall(0, NORTH, 'N')
    for z in FLOORS: D.box(cap, -79.3, -77.9, z, z + 2.15, -.1, .06); D.box(dull, -79.15, -78.05, z + .1, z + 2.05, 0, .09)                          # the doors to the corridors
    F.steps(slab, 80.3, 82.1, a1 - .1, -25.85, 42.45, 43.0, 3, 'N', FOOT)
    for z in (45.68, 48.48, 51.15):
        for a in (-28.0, -29.7): F.block(k.p('#fff0d2', LIT), (79.0, 81.6, a - .08, a + .08), z - .07, z + .01)                                  # tubes under each landing's ceiling
    for z in (47.28 - .2, 51.15): F.block(k.p('#fff0d2', LIT), (74.9, 75.06, -30.2, -27.4), z - .07, z + .01)

    # ---- the later south block: brick, a bay of glass and pale panels in its north-east corner, a sloping-topped projection to the west
    s0, e1, top = SOUTH, 85.88, 51.55; sand = k.c('#e6cb9c')
    F.block(brick, (WEST + .3, EAST, s0 + .3, END + .02), FOOT, top); F.block(brick, (EAST - .1, e1 - .3, s0 + .3, -73.0), FOOT, top)
    F.block(brick, (WEST, e1, s0, s0 + .35), FOOT, 51.85)
    V = F.wall(WEST, 0, 'W'); G = F.wall(e1, 0, 'E'); H = F.wall(0, -72.7, 'N'); tops = [FOOT] + [z + HIGH for z in STRIPS]
    for X, c0, c1 in ((V, 72.8, 78.9), (G, -78.9, -74.42)):
        for z0, z1 in zip(tops, [*STRIPS, 51.75]): X.box(brick, c0, c1, z0, z1, -.35, 0)
    for j, z in enumerate(STRIPS):
        V.box(brick, 78.3, 78.9, z - .01, z + HIGH + .01, -.35, 0); V.box(brick, 72.8, 75.6, z - .01, z + HIGH + .01, -.35, -.02)
        V.box(sill, 75.6, 78.3, z - .1, z, -.2, .035); V.box(cap, 75.6, 78.3, z + HIGH - .05, z + HIGH + .01, -.2, .02)
        V.box(sand, 75.6, 76.36, z, z + HIGH, -.3, -.07); V.box(sand, 77.48, 78.3, z, z + HIGH, -.3, -.07); lights(V.moved(u=76.35), 1.14, z, [], (0,) if j == 2 else ())
        G.box(brick, -78.9, -78.0, z - .01, z + HIGH + .01, -.35, 0); G.box(brick, -76.1, -74.42, z - .01, z + HIGH + .01, -.35, 0)
        G.box(sill, -78.0, -76.1, z - .1, z, -.2, .035); lights(G.moved(u=-78.0), 1.9, z, [(.95, .04)], (1,) if j else ())
    for X, c0, c1 in ((G, -74.42, -72.7), (H, -e1, -EAST)):
        X.box(brick, c0, c1, FOOT, 42.9, -.3, 0)
        for z0, z1 in zip([42.9] + tops[1:], [*STRIPS, 51.75]): X.box(pale, c0, c1, z0, z1, -.3, -.03)
        for j, z in enumerate(STRIPS): lights(X.moved(u=c0), c1 - c0, z, [((c1 - c0) / 2, .04)], (j % 2,), d=-.02)
        for c in (c0 + .04, (c0 + c1) / 2, c1 - .04): X.box(edge, c - .04, c + .04, 42.9, 51.75, -.1, .03)
    coping = k.c('#cfa98c'); F.block(coping, (WEST + .2, e1 - .2, s0 + .2, END - .02), top - .1, 51.68)
    for q in ((WEST - .05, WEST + .4, s0 - .05, END - .05), (e1 - .4, e1 + .05, s0 - .05, -72.65), (WEST - .05, e1 + .05, s0 - .05, s0 + .4), (EAST + .07, e1 + .05, -73.05, -72.65)): F.block(coping, q, 51.74, 51.9 if q[3] < -78 else 51.84)
    pb, p0, p1 = 72.87, -75.55, -72.5; C = F.wall(0, p1, 'N')
    C.relief(brick, Polygon([(-WEST - .1, FOOT), (-pb, FOOT), (-pb, 50.62), (-WEST, 51.3), (-WEST - .1, 51.3)]), 0, p0 - p1)
    C.relief(k.c('#a8967a'), Polygon([(-WEST, 51.28), (-pb + .07, 50.58), (-pb + .07, 50.68), (-WEST, 51.4)]), .05, p0 - p1 - .05)
    X = F.wall(pb, -74.4, 'W')
    for z in (45.3, 48.13):
        X.box(sill, -.52, .52, z - .1, z + .01, -.1, .05); X.relief(frame, rect(-.48, z, .48, z + 1.07).difference(rect(-.41, z + .07, .41, z + 1.0)), .04, -.1); X.box(blind, -.41, .41, z + .07, z + 1.0, -.1, .015)
    X.box(joint, -.2, .2, 44.42, 44.5, -.1, .02); X.box(frame, -.55, .55, 41.9, 44.1, -.1, .02); X.box(joint, -.015, .015, 42.0, 44.1, 0, .04)
    for u in (-.28, .28): X.box(white, u - .12, u + .12, 43.0, 43.5, 0, .05)
    W = F.wall(WEST, 0, 'W'); W.box(k.c('#766558'), 70.23, 70.94, 41.8, 43.58, -.1, .05); W.box(frame, 70.94, 72.36, 41.8, 43.58, -.1, .05); W.box(sill, 70.15, 72.36, 43.58, 43.7, -.1, .03)     # the low cupboards by the door
    for u in (71.68,): W.box(joint, u - .015, u + .015, 41.8, 43.56, 0, .07)

    # ---- on the roof: the plant behind its screens, a solar collector, a ladder over the south wall, a floodlight
    zinc, seam = k.c('#c3d0d8'), k.c('#9fabb3'); L, lo, hi = ((76.62, 80.55, -49.72, -44.52), 52.5, 54.66)
    for q in ((L[0], L[0] + .07, L[2], L[3]), (L[1] - .07, L[1], L[2], L[3]), (L[0], 78.15, L[3] - .07, L[3]), (79.25, L[1], L[3] - .07, L[3]), (L[0], 78.4, L[2], L[2] + .07), (79.1, L[1], L[2], L[2] + .07)):
        F.block(zinc, q, lo if q[0] > 79 else 52.3, hi); F.block(seam, q, hi - .02, hi + .03, .015)
    for side, b in (('W', L[0]), ('E', L[1])): Z = F.wall(b, 0, side); s = 1 if side == 'W' else -1; k.row(Z, [-s * (L[2] + (L[3] - L[2]) * i / 6) for i in range(1, 6)], lambda X: X.box(seam, -.015, .015, lo, hi, -.05, .012))
    for b in (76.75, 77.95, 79.35, 80.4):
        for a in (-49.5, -47.1, -44.75): F.block(cap, (b - .04, b + .04, a - .04, a + .04), 51.6, 52.7)
    unit = k.c('#dedbd0')
    for b in (77.35, 79.9):
        for a in (-48.7, -47.1, -45.6): F.block(unit, (b - .45, b + .45, a - .6, a + .6), 52.45, 53.75); k.turned(joint, b, a, [(.36, 53.7), (.36, 53.8)], 10)
    for b, a0, a1, z in ((78.3, -51.6, -44.0, 52.1), (78.62, -51.0, -42.6, 52.15), (76.3, -51.0, -46.0, 52.45)): F.block(white, (b - .07, b + .07, a0, a1), z, z + .14)
    for b in (78.3, 79.05): F.block(white, (b - .03, b + .03, -44.35, -44.27), 51.6, 53.3)
    for z in (52.1, 52.5, 52.9, 53.25): F.block(white, (78.3, 79.05, -44.33, -44.29), z, z + .04)
    Q = F.wall(0, -38.7, 'N'); Q.relief(k.p('#2c3c52', GLASS), Polygon([(-79.95, 52.28), (-81.45, 52.9), (-81.42, 52.97), (-79.92, 52.35)][::-1]), 0, -5.3)
    for a in (-39.0, -41.3, -43.7): F.block(metal, (81.3, 81.38, a - .04, a + .04), 52.0, 52.87)
    for b in (79.75, 80.25):
        T = F.wall(b, 0, 'E'); T.relief(white, LineString([(-73.25, 51.6), (-73.25, 53.35), (-73.15, 53.55), (-72.95, 53.62), (-72.4, 53.62), (-72.2, 53.5), (-72.15, 53.3), (-72.15, 52.3)]).buffer(.03, join_style='mitre', cap_style='flat'), .03, -.03)
    for i in range(6): F.block(white, (79.78, 80.22, -73.28, -73.22), 51.8 + .2 * i, 51.84 + .2 * i)
    F.block(unit, (81.3, 82.3, -74.0, -73.45), 51.65, 52.45); F.block(unit, (82.0, 82.9, -75.3, -74.7), 51.65, 52.35)
    k.turned(white, 76.4, -77.9, [(.07, 51.6), (.07, 52.3), (.11, 52.3), (.11, 52.4)], 8)
    J = F.wall(WEST + .15, -63.95, 'W'); J.box(cap, -.03, .03, 52.55, 52.72, -.03, .03); J.relief(cap, rect(-.24, 52.7, .24, 53.15), .1, -.1); J.box(k.c('#aeb6b2'), -.19, .19, 52.75, 53.1, 0, .13)
    return k.out('Jeopardy')
