"""Jeopardy, the Memorial Building, Trinity College (McGlashan and Everist, 1957-58), on the east side of the Bulpadock.

Three floors of load-bearing cream brick under a thin dark edge, for 48 students: sheer walls crossed by three strips of windows, which are
sunk 10 cm and run from one end wall to the other. Each strip repeats a window of four lights, a panel of green mosaic, a window of two and
another panel, 9.21 m in all, four and a half times over. To the north is an open stair behind glass, with a brick wall to its north and a flat roof on a white
edge. To the south a block of three tutors' flats, a little lower, was added in the first half of 1987; its end wall has four narrow windows to a floor. The precast, prestressed floors were the first
used throughout a building in Melbourne. New windows, and the plant on the roof, came with the heating of 2012-13. `year` gives it as it stood before (jeopardy_past.py).

Sources
  Judith Trimble, "Historical Jeopardy" (the college's site, 13 June 2013): the architects, the builder (John Holland), the structure, the glazed stair. She puts
    the tender in 1958; the students' magazine has them living there from the start of that year, so building began in 1957.
  The dossier of the research session history-south (.geo/trinity/history/jeopardy): the dates of the south block and the windows, from the college's newsletters
    of January and June 1987 and its annual reports of 2012 and 2013.
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), good to about 0.25 m: every wall's plane; the roofs, among them the long block's, which falls
    0.9 m from both eaves and both ends to a gutter down the middle; the plant's screens and the solar collector; and, as
    bands of colour, that the east wall has strips at the west's three levels, that the south block's north face
    is windows between pale panels from 43 m up, and where the stair's brick north wall stops and its landings begin.
    The order of the east wall's strips is the west's by the same colours: glass is browner than tile, and of the 92 places the order could
    start from along the wall the best fit is the one drawn (t = 4.8; on the west, where the order is known, the same sum gives 6.4). The last window
    is left out of that, for it mirrors the sky. The middle of the wall is poorly covered: likely, not certain.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 815049: the plan, which the cloud agrees with (its east wall is 0.35 m out).
  The college's photograph of the west front, 1440 pixels wide and nearly square on: 28.5 pixels to a metre, scaled between the surveyed north end
    and the end wall of 1958. Every window, mullion, panel, sill and ventilator of the front and the stair's six mullions and four rails are read from it,
    to about 4 cm. The floors are 2.83 m apart by it. The fourth window of two lights has kept the wide middle post that all of them had in 1958.
  The college's photograph of the completed building, 1958: the whole front to its south end, which the modern one cuts off.
  The college's view of the campus from the air, from the north-west, 2021: the roofs and what stands on them, the stair's north wall and landings, the
    projection's two windows.
  The college's film "January 2015 Gateway building" (YouTube uAi8T0ge1uo), from a drone to the west: the south block's west side, its corner pier and dark joint,
    its ribbed roof and what stands on it, and the projection's windows, door and parapet. A camera fitted to eleven surveyed
    points, most within 0.2 m, puts the corner's edge lower down, which was not fitted, within 0.05 m, and the three floors' windows within 0.1 m of one another.
  Its film "The Gateway building, Trinity College" (Skrs5osh2gU), at 71 to 73 s, August 2016 or just before: the south end wall, seen along its length from the
    south-east: two pairs of narrow windows to a floor, the downpipe, the air conditioner and the hoods; and round the corner the east side's pier, panel and
    window. Its camera was fitted to this building's corners and the Gateway's; the three floors agree to 0.1 m, and the cloud's few dark points on that wall fall in the openings.
  The college's photograph of the Gateway Building, whose ground-floor glass reflects Jeopardy's south end: the projection's ventilator and the low cupboards beside it.
  A photograph of 5 December 2014 on the college's Flickr page (16000040271), taken from a window above as a piece of the old squash court was set down against the wall: the south
    block's east side, scaled by its brick courses: a window, a panel of sand render, a pier with a downpipe, and a window behind a perforated metal apron.
  The college's photograph of the Bulpadock: the stair, seen through.
Nothing is copied from the photographs. The architects' own drawings ("Trinity College, House Block", 1957) are in the McGlashan Everist
archive at Deakin University, Geelong, and were not seen.

The brick chimney with a dish on it that stands over the roof in the photograph of the west front is not Jeopardy's: the survey and the view from
the air have nothing there. It is the top of some larger building behind.

Estimated: the east wall's ventilators; that the south wall's top floor has all four windows (the film's edge cuts off two) and the south block's two upper floors the
east windows its ground floor has; the aprons and lights of its north face (to about 0.3 m); the mullions of the stair's east side, its door and the steps to
it; the flights' exact run behind the glass, the doors to the corridors and the lamps; the units inside the plant's screens, and the ladder and box at the north of the south block's roof;
which blinds are down. No night photograph was found: the stair's lamps and the lit windows are a guess, and nothing is floodlit.
The brick's courses are paint (painted.BRICK, level from 0 m AHD, so they do not start at the sills); its colour was matched to the photograph's by the ratio of red to blue.
Left out: the white and red chips in the green mosaic, the slots in the aprons, weep holes, the aerials, loose cables and a notice on the south wall, the bicycle hoops and the hedge.
"""
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities import painted
from cities.painted import CLEAR, DARK, GLASS, LIT
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 54.7, (72.4, 86.5, -79.8, -25.8), 18500          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have: 3,500 over
# the first figure, because window frames drawn as four bars each keep their shape in the middle distance, where a frame cut from one sheet went to shards, and the south end has its twelve windows

FOOT, WEST, EAST = 41.3, 74.05, 83.33                              # below the lowest ground beside it; the long walls' planes
NORTH, END, SOUTH = -31.0, -72.8, -79.22                           # the long block's north wall, its south wall of 1958, and the later south block's
STRIPS, HIGH, PARAPET = (44.01, 46.84, 49.67), 1.05, 52.5          # the sills of the three strips, their height, and the brick's top: a floor is 2.83 m
FLOORS = (43.05, 45.9, 48.7)
PIER = .39                                                         # the end walls' thickness, which shows at each end of the front
FOUR, TWO, TILE = 4.21, 2.38, 1.31                                 # the widths that repeat: a window of four lights, one of two, and the tile between
BAY = FOUR + TWO + 2 * TILE                                        # 9.21 m, four and a half times over
VENTS = (-32.51, -34.64, -37.00, -39.15, -41.43, -43.60, -46.16, -48.32, -50.63, -53.06, -55.38, -57.52, -59.92, -62.08, -64.71, -66.83, -69.24, -71.35)
SLITS = ((76.68, 77.22), (77.95, 78.49), (80.81, 81.35), (82.33, 82.87))         # the south wall's narrow windows
LANES = (52.38, 51.2, 48.42, 45.6, 42.7)                           # the rows of brick ventilators


def basin(k, m, outer, inner, foot, low, high):
    """A roof that falls inward, from the rectangle `outer` at `high` to the gutter `inner` at `low`, solid down to `foot`: a wedge to each side, which the
    middle distance (lod.py) keeps whole where it would gather one solid of twenty triangles into something else."""
    c = lambda q: ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])); o, n = c(outer), c(inner)          # anticlockwise seen from above
    for i in range(4):
        j = (i + 1) % 4; q = [(*o[i], high), (*o[j], high), (*n[j], low), (*n[i], low)]
        m.add(np.array([k.P(b, a, foot) for b, a, _ in q] + [k.P(*x) for x in q]), np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [t for e in range(4) for f in [(e + 1) % 4] for t in ((e, f, 4 + f), (e, 4 + f, 4 + e))]))


def jeopardy(year=2027, name='Jeopardy', more=None):
    """The building as it stood in `year`: before 1987 without the south block, before 2013 in its first windows and with nothing on the roof.
    more(k, paints) adds what only an earlier year had (jeopardy_past.py)."""
    k = Kit(); F = k.F; south, now = year >= 1987, year >= 2013
    brick, sill, joint, cap = k.p('#dbb98b', getattr(painted, 'BRICK', DARK)), k.c('#ccb386', .15), k.c('#6d5a42'), k.c('#4c4a4a')
    tile, edge, frame, pale = k.c('#658f85', .38), k.c('#cdc8ba'), k.c('#35343b'), k.c('#d9d6c9')
    steel, metal, white, slab = k.c('#c6c0c4'), k.c('#a9acb2'), k.c('#efeee9'), k.c('#bdb8ac')
    sash = frame if now else k.c('#ddd8c8'); dull, blind, clear = k.gl, k.p('#8b9aa3', GLASS), k.p('#b9c6ca', CLEAR)

    def lights(X, w, z, cuts, pulled, d=-.1, back=-.3, h=HIGH):
        """A dark aluminium window w wide from X's u = 0. cuts: its mullions as (middle, half width); pulled: the lights with their blinds down."""
        for q in ((0, .09, z, z + h), (w - .09, w, z, z + h), (.08, w - .08, z, z + .1), (.08, w - .08, z + h - .13, z + h)): X.box(sash, *q, back, d)          # four bars, not one sheet with a hole
        for c, e in cuts: X.box(sash, c - e, c + e, z + .08, z + h - .1, back, d - .02)
        ends = [.09] + [v for c, e in cuts for v in (c - e, c + e)] + [w - .09]
        for i in range(len(ends) // 2): X.box(blind if i in pulled else dull, ends[2 * i] - .02, ends[2 * i + 1] + .02, z + .08, z + h - .11, back, d - .07)

    def front(b, side, run, skip=()):
        """One long wall: brick bands between the strips, which are sunk 10 cm, and its ventilators. run(j) gives the strips' parts from the
        north end as (kind, blinds down); skip: what the ventilators' rows leave out."""
        W = F.wall(b, 0, side); s = 1 if side == 'W' else -1; u = lambda a: -s * a           # u runs to the right of someone facing it: south on the west front
        lo, hi = sorted((u(NORTH - PIER), u(END + PIER))); tops = [FOOT] + [z + HIGH for z in STRIPS]
        for z0, z1 in zip(tops, [*STRIPS, PARAPET]): W.box(brick, lo - .02, hi + .02, z0, z1 - (.06 if z1 < PARAPET else 0), -.13 if z1 == PARAPET else -.4, 0)
        for z in STRIPS: W.box(sill, lo, hi, z - .1, z, -.2, .035)
        for z in STRIPS: W.box(dull, lo, hi, z + .02, z + HIGH - .02, -.33, -.27)                    # one dark strip behind the windows, which is what shows from far off
        for z in STRIPS: W.box(cap, lo, hi, z + HIGH - .05, z + HIGH + .01, -.2, .02)
        for a0, a1 in ((NORTH - PIER, NORTH), (END, END + PIER)): W.box(brick, *sorted((u(a0), u(a1))), FOOT, PARAPET, -.13, .05)
        for a in (NORTH - PIER - .02, END + PIER + .02): W.box(joint, u(a) - .025, u(a) + .025, FOOT, PARAPET - .05, -.1, .03)
        for j, z in enumerate(STRIPS):
            at = NORTH - PIER
            for kind, pulled in run(j):
                if kind == 'two' and not now: kind, pulled = 'old', (1, 2) if pulled else ()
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
    F.block(metal, (WEST + .2, EAST - .2, END + .2, NORTH - .2), 51.2, 51.45); F.block(white, (77.84, 78.36, -71.3, -32.6), 51.6, 51.75)
    for q in ((WEST - .05, WEST + .05, END - .05, NORTH + .05), (EAST - .05, EAST + .05, END - .05, NORTH + .05), (WEST + .05, EAST - .05, NORTH - .05, NORTH + .05), (WEST + .05, EAST - .05, END - .05, END + .05)): F.block(cap, q, PARAPET - .02, 52.58)

    # ---- the stair: a brick wall to the north, glass to the west, east and round the north-east corner, two flights and their landings behind it
    b0, b1, a1, head = 74.42, 82.85, -26.35, 51.15; W = F.wall(b0 + .12, 0, 'W'); in0, in1 = NORTH - .05, a1 - .38
    F.block(brick, (b0, 79.75, in1, a1), FOOT, head); F.block(white, (b0 - .1, b1 + .15, NORTH - .05, a1 + .1), head, 51.3); F.block(k.c('#8d8478'), (b0 - .12, b1 + .17, NORTH - .02, a1 + .12), 51.28, 51.36)
    F.block(k.c('#c7b391'), (b0 + .02, b1 + .03, NORTH + .02, a1 - .02), 51.3, 51.39)
    u0, u1 = -in1, -NORTH; bars = [26.87 + .57 + .603 * i for i in range(6)]
    W.box(clear, u0, u1, 42.6, head, -.03, .0)
    k.row(W, bars, lambda X: X.box(steel, -.035, .035, 42.6, head, -.06, .1))
    for z in (44.29, 45.75, 47.11, 48.48): W.box(steel, u0, u1, z - .06, z + .06, -.05, .08)
    W.box(frame, u0, u1, head - .1, head, -.05, .05); W.box(brick, u0, u1, FOOT, 42.65, -.15, .05)
    E = F.wall(b1, 0, 'E'); Y = F.wall(0, a1 - .12, 'N')                       # the east side and its return, in darker frames
    for X, c0, c1 in ((E, NORTH, a1 - .12), (Y, -b1, -79.75)):
        X.box(clear, c0, c1, 42.95, head, -.03, 0); n = round((c1 - c0) / .8); k.row(X, [c0 + (c1 - c0) * i / n for i in range(n + 1)], lambda Z: Z.box(frame, -.03, .03, 42.9, head, -.06, .05))
        X.box(pale, c0, c1, 50.95, head, -.06, .02); X.box(k.c('#c3b596'), c0, c1, FOOT, 43.0, -.3, .06)
        for z in FLOORS[1:]: X.box(white, c0, c1, z - .24, z + .02, -.12, .09)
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

    # ---- the south block of 1987: brick, a window with a metal apron to the east and pale panels round the corner to the north, a projection with a parapet to the west
    if south:
        s0, e1, top, t = SOUTH, 85.88, 51.55, .4; sand, lilac = k.c('#d2bb92', .15), k.c('#a49ca3'); coping, tray = k.c('#cfa98c'), k.c('#b8917d')
        F.block(brick, (WEST + .3, EAST, s0 + t + .05, END + .02), FOOT, top); F.block(brick, (EAST - .1, e1 - .3, s0 + t + .05, -73.0), FOOT, top)
        V = F.wall(WEST, 0, 'W'); G = F.wall(e1, 0, 'E'); H = F.wall(0, -72.7, 'N'); S = F.wall(0, s0, 'S'); tops = [FOOT] + [z + HIGH for z in STRIPS]; lo, hi = -s0 - t - .05, s0 + t + .05
        ends = [WEST] + [v for q in SLITS for v in q] + [e1]                                                            # the end wall, whose thickness is the pier at each corner, with a dark joint behind it
        for c0, c1 in zip(ends[::2], ends[1::2]): S.box(brick, c0, c1, FOOT, 51.85, -t, 0)                             # brick from foot to coping between its four columns of narrow windows, and short pieces
        for c0, c1 in SLITS:                                                                                           # over and under them on the same corners, so that the bake rounds them into one plane: bands
            for z0, z1 in zip(tops, [*STRIPS, 51.85]): S.box(brick, c0, c1, z0, z1 - (.07 if z1 < 51 else 0), -t, 0)     # the wall's whole length were each rounded apart, and their edges caught the sun
            for z in STRIPS: S.box(sill, c0, c1, z - .1, z, -t, .035); lights(S.moved(u=c0), c1 - c0, z, [], (), d=-.16, back=-t + .04)
        for z in STRIPS: S.box(dull, SLITS[0][0], SLITS[-1][1], z + .02, z + HIGH - .02, -t + .04, -t + .1)
        for X, u in ((V, -s0 - t - .025), (G, s0 + t + .025)): X.box(joint, u - .025, u + .025, FOOT, 51.8, -.2, -.04)
        for X, c0, c1 in ((V, 72.8, lo), (G, hi, -72.7)):
            for z0, z1 in zip(tops, [*STRIPS, 51.8]): X.box(brick, c0, c1, z0, z1 - (.06 if z1 < 51 else 0), -.35, 0)
        S.box(k.c('#b9b3a8'), 83.2, 83.3, 46.0, 51.7, -.02, .09); S.box(joint, 83.22, 83.28, 42.15, 46.02, -.02, .05)      # a downpipe, and the cable under it
        if now:                                                                                                       # an air conditioner and two hoods
            S.box(k.c('#d6d5d0'), 82.42, 83.16, 45.3, 45.9, .05, .4); S.box(joint, 82.42, 83.16, 45.24, 45.3, 0, .42)
            for z in (44.65, 47.6): S.box(k.c('#6f6058'), 79.86, 80.16, z, z + .34, -.02, .22)
        for j, z in enumerate(STRIPS):
            V.box(brick, 72.8, 75.6, z - .07, z + HIGH + .01, -.35, -.02)
            V.box(sill, 75.6, lo, z - .1, z, -.2, .035); V.box(cap, 75.6, lo, z + HIGH - .05, z + HIGH + .01, -.2, .02)
            V.box(sand, 75.6, 76.49, z, z + HIGH, -.3, -.07); V.box(sand, 77.59, lo, z, z + HIGH, -.3, -.07); lights(V.moved(u=76.47), 1.14, z, [], (0,) if j == 2 else ())
            for c0, c1 in ((-75.08, -74.6), (-73.05, -72.7)): G.box(brick, c0, c1, z - .07, z + HIGH + .01, -.35, 0)
            G.box(sill, hi, -75.08, z - .1, z, -.2, .035); G.box(cap, hi, -75.08, z + HIGH - .05, z + HIGH + .01, -.2, .02); G.box(sand, hi, -77.88, z, z + HIGH, -.3, -.07); G.box(sand, -76.09, -75.08, z, z + HIGH, -.3, -.07)
            lights(G.moved(u=-77.9), 1.83, z, [(.83, .04)], (1,) if j else ())
            lights(G.moved(u=-74.6), 1.55, z, [(.36, .04)], (1,) if j != 1 else ()); G.box(lilac, -74.6, -73.05, z - .46, z, -.05, .12); G.box(sill, -74.66, -72.99, z - .54, z - .46, -.05, .14)
            for c in (-74.58, -73.07): G.box(lilac, c - .03, c + .03, z - .46, z + HIGH, -.05, .12)
        G.box(k.c('#a8957c'), -74.88, -74.81, FOOT, 51.75, -.02, .06)                                                    # a downpipe on the pier between the two windows
        H.box(brick, -e1, -85.68, FOOT, 51.8, -.3, 0); H.box(brick, -85.7, -EAST, FOOT, 42.9, -.3, 0); w = 85.7 - EAST          # round the corner to the north
        for z0, z1 in zip([42.9] + tops[1:], [*STRIPS, 51.75]): H.box(pale, -85.7, -EAST, z0, z1, -.3, -.03)
        for j, z in enumerate(STRIPS): lights(H.moved(u=-85.7), w, z, [(w / 2, .04)], (j % 2,), d=-.02); H.box(lilac, -85.7, -EAST - .06, z - .46, z, -.05, .1)
        F.block(tray, (WEST + .2, e1 - .2, s0 + .2, END - .02), top - .1, 51.66)                                              # ribbed sheet, its ribs running east
        k.row(G, [s0 + .55 + .25 * i for i in range(24)], lambda X: X.box(coping, -.045, .045, 51.6, 51.71, WEST + .45 - e1, -.45))
        for q in ((WEST - .05, WEST + .4, s0 - .05, END - .05), (e1 - .4, e1 + .05, s0 - .05, -72.65), (WEST - .05, e1 + .05, s0 - .05, s0 + .46), (EAST + .07, e1 + .05, -73.05, -72.65)): F.block(coping, q, 51.6, 51.9 if q[3] < -78 else 51.84)
        pb, p0, p1, ledge = 72.87, -75.55, -72.5, 50.74                                        # the projection: brick up to a parapet on three sides, round a little roof
        F.block(brick, (pb, WEST + .1, p0, p1), FOOT, 50.4); F.block(tray, (pb + .2, WEST + .05, p0 + .2, p1 - .2), 50.35, 50.45)
        for q in ((pb, pb + .24, p0, p1), (pb, WEST + .05, p0, p0 + .24), (pb, WEST + .05, p1 - .24, p1)): F.block(brick, q, 50.3, ledge); F.block(coping, (q[0] - .04, q[1] + (.04 if q[1] < 73.5 else 0), q[2] - .04, q[3] + .04), ledge - .02, ledge + .09 + (.015 if q[1] < 73.5 else 0))
        F.block(white, (73.9, 73.99, -72.95, -72.86), 50.4, 51.45)                                                            # a pipe from the long block's gutter down to it
        X = F.wall(pb, -73.91, 'W')
        for z in (45.53, 48.43):
            X.box(sill, -.55, .55, z - .1, z + .01, -.1, .05); X.box(frame, -.51, .51, z, z + 1.03, -.1, .03); X.box(blind, -.44, .44, z + .07, z + .96, -.05, .05)
        X.box(joint, -.2, .2, 44.45, 44.53, -.1, .02); X.box(frame, -.5, .6, 41.9, 44.18, -.1, .02); X.box(joint, .035, .065, 42.0, 44.18, 0, .04)
        W = F.wall(WEST, 0, 'W')
        if now: W.box(k.c('#766558'), 70.23, 70.94, 41.8, 43.58, -.1, .05); W.box(frame, 70.94, 72.36, 41.8, 43.58, -.1, .05); W.box(sill, 70.15, 72.36, 43.58, 43.7, -.1, .03); W.box(joint, 71.665, 71.695, 41.8, 43.56, 0, .07)     # the low cupboards by the door
        if now:                                                                                              # seen from the air in 2021, and not dated
            for b in (79.75, 80.25):
                T = F.wall(b, 0, 'E'); T.relief(white, LineString([(-73.25, 51.6), (-73.25, 53.35), (-73.15, 53.55), (-72.95, 53.62), (-72.4, 53.62), (-72.2, 53.5), (-72.15, 53.3), (-72.15, 52.3)]).buffer(.03, join_style='mitre', cap_style='flat'), .03, -.03)
            for i in range(6): F.block(white, (79.78, 80.22, -73.28, -73.22), 51.8 + .2 * i, 51.84 + .2 * i)
            F.block(k.c('#dedbd0'), (81.3, 82.3, -74.0, -73.45), 51.65, 52.45)
            k.turned(white, 79.8, -78.6, [(.07, 51.6), (.07, 52.3), (.11, 52.3), (.11, 52.4)], 8); F.block(k.c('#dedbd0'), (83.3, 84.1, -78.3, -77.55), 51.7, 52.25)

    # ---- on the roof: the plant behind its screens, a solar collector, a floodlight: all since the heating of 2012-13
    if now:
        zinc, seam = k.c('#c3d0d8'), k.c('#9fabb3'); L, lo, hi = ((76.62, 80.55, -49.72, -44.52), 52.5, 54.66)
        for q in ((L[0], L[0] + .07, L[2], L[3]), (L[1] - .07, L[1], L[2], L[3]), (L[0], 78.15, L[3] - .07, L[3]), (79.25, L[1], L[3] - .07, L[3]), (L[0], 78.4, L[2], L[2] + .07), (79.1, L[1], L[2], L[2] + .07)):
            F.block(zinc, q, lo if q[0] > 79 else 52.3, hi); F.block(seam, q, hi - .02, hi + .03, .015)
        for side, b in (('W', L[0]), ('E', L[1])): Z = F.wall(b, 0, side); s = 1 if side == 'W' else -1; k.row(Z, [-s * (L[2] + (L[3] - L[2]) * i / 6) for i in range(1, 6)], lambda X: X.box(seam, -.015, .015, lo, hi, -.05, .012))
        for b in (76.75, 77.95, 79.35, 80.4):
            for a in (-49.5, -47.1, -44.75): F.block(cap, (b - .04, b + .04, a - .04, a + .04), 51.6, 52.7)
        unit = k.c('#dedbd0')
        for b in (77.35, 79.9):
            for a in (-48.7, -47.1, -45.6): F.block(unit, (b - .45, b + .45, a - .6, a + .6), 52.45, 53.75); k.turned(seam, b, a, [(.36, 53.7), (.36, 53.8)], 10)
        F.block(white, (78.23, 78.37, -51.6, -44.0), 52.1, 52.24)
        for b in (78.3, 79.05): F.block(white, (b - .03, b + .03, -44.35, -44.27), 51.6, 53.3)
        for z in (52.1, 52.5, 52.9, 53.25): F.block(white, (78.3, 79.05, -44.33, -44.29), z, z + .04)
        Q = F.wall(0, -38.7, 'N'); Q.relief(k.p('#2c3c52', GLASS), Polygon([(-79.95, 52.28), (-81.45, 52.9), (-81.42, 52.97), (-79.92, 52.35)][::-1]), 0, -5.3)
        for a in (-39.0, -41.3, -43.7): F.block(metal, (81.3, 81.38, a - .04, a + .04), 52.0, 52.87)
        J = F.wall(WEST + .15, -63.95, 'W'); J.box(cap, -.03, .03, 52.55, 52.72, -.03, .03); J.relief(cap, rect(-.24, 52.7, .24, 53.15), .1, -.1); J.box(k.c('#aeb6b2'), -.19, .19, 52.75, 53.1, 0, .13)
    if more: more(k, brick, slab, pale, sash, dull, cap)
    return k.out(name)
