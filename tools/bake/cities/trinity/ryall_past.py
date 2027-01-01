"""What stood where the Dorothy Jane Ryall Building stands: Trinity College's Laundry Yard, from a shed in a paddock to the five buildings cleared in 2018. None of them is left, so nothing here
is shared with today's building (ryall.py) but the frame, the levels and the sandstone: the stones of "Vatican" are in Dorothy's garden walls, and both are laid by ryall_stone.py.

Each building is one function, called by every state it stood in, so what lasted is the same geometry from state to state.
  1897-1920   the yard: a narrow rendered shed, and the fernery
  1920-1925   the brick laundry, the fowl house and a hut on the east boundary, two brick garages
  1925-1937   and "Vatican", the chaplain's sandstone cottage, where the shed had been. The fowl house keeps its longer northern part only: the one photograph
              of these years shows the southern end's place empty as far as a 87, where its frame ends, and the plan of the mid 1920s has the fowl house and
              Vatican together. So the north part is likely, and when it went, before Dorothy took its place, is not known
  1937-1964   and the first "Dorothy", staff quarters of two floors, in the fowl house's place
  1964-1981   the laundry longer by a flat-roofed part; Dorothy painted cream; the garage north of the laboratory gone
  1981-2018   and "Moorhouse", four flats against Dorothy's south end
From the middle of 2018 to February 2020 the plot was a building site.

Rests on the dossiers of the history-south session, 2 January 2027 (.geo/trinity/history/ryall and lost), which name every photograph and plan.
Measured, in the City of Melbourne's point cloud of 2018 (CC BY 4.0), to about 0.25 m: the plans, eaves and ridges of the laundry, Vatican, Dorothy, Moorhouse and the north-west garage.
Read through solved cameras, to 0.1 to 0.3 m: Dorothy's east side and the south half of her west; the laundry's east windows. Read off photographs, to 0.5 m: the laundry's west side (from a film
  still of the 2010s, set out between its two ends); Dorothy's west side; the small-paned window and the chimney of Vatican in 1981; the garage north of the laboratory, 1962-63; the shed's north side, about 1903.
Guessed: Vatican's openings (pale paired windows and a door are glimpsed on the north side; here in likely places) and its west gable; Moorhouse's west openings, six upstairs in an even row and four
  below; the fowl house's heights (2 m in front, 2.7 behind) and its hut; the doors of the north-west garage; the shed's south side and its roof's fall; the fernery, a box with a gable, 3 m high by the
  only view of it, drawn in lath for its name. Dates are good to a year or two: the laundry "about 1920", the garage north of the laboratory gone by 2009 and last seen in 1962-63.
Plain because nobody has seen them: Dorothy's north side and the north half of her west; Moorhouse's south and east; Vatican's south; the east side of the garage north of the laboratory, where its doors
  probably were; the laundry's east side north of a 91. Moorhouse's porch is left out, its place being unknown, and so are fences, hedges, paving, lamps and low sheds of unknown date.
"""
import copy, math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities import painted
from cities.painted import DARK
from cities.sydney_landmarks import wind_outward
from cities.trinity.kit import Kit
from cities.trinity.ryall_stone import stones, laid

FOOT = 42.9


class Yard(Kit):
    """The college's kit, with what these plain buildings share."""
    def __init__(s):
        super().__init__(); c = s.c
        s.brick, s.redbrick, s.red, s.stone, s.slate, s.tile, s.white, s.pale, s.wood, s.iron_, s.render = s.laid('#74493f'), s.laid('#85513f'), c('#85513f'), c('#c2b295'), c('#55555a'), c('#4f5054'), c('#dcd9d0'), c('#b9b5aa'), c('#6d5a48'), c('#c3b9ab'), c('#cfc9bb')
    def laid(s, h, soft=.32):
        """A wall of common brick: `Kit.c`'s softened colour in the paint that draws courses and joints, or flat where a branch has no such paint."""
        q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return s.p(tuple(round(v + (g - v) * soft) for v in q), getattr(painted, 'BRICK', DARK))
    def turned_frame(s, b, a, deg):
        """A frame of its own for a building that stands `deg` degrees clockwise of the college, its origin at (b, a)."""
        D = copy.copy(s.F); t = math.radians(deg); D.O = s.F.O + s.F.B * b + s.F.A * a; D.A, D.B = s.F.A * math.cos(t) + s.F.B * math.sin(t), s.F.B * math.cos(t) - s.F.A * math.sin(t); D._plan = D.wall(0, 0, 'N'); return D
    def light(s, W, u0, u1, z0, z1, n=1, rows=1, frame=None, d=-.1, f=.07, glass=None):
        """A window in an opening of its own: a frame of n lights by `rows`, the glass behind it."""
        m = frame or s.white; h = rect(u0, z0, u1, z1); w, v = (u1 - u0 - f * (n + 1)) / n, (z1 - z0 - f * (rows + 1)) / rows
        for i in range(n):
            for j in range(rows): x, y = u0 + f + i * (w + f), z0 + f + j * (v + f); h = h.difference(rect(x, y, x + w, y + v))
        W.relief(m, h, d + .04, d - .08); W.box(glass or s.gl, u0 + .02, u1 - .02, z0 + .02, z1 - .02, d - .06, d)
    def door(s, W, u0, u1, z0, z1, m=None, d=-.12): W.box(s.white, u0, u0 + .08, z0, z1, d - .08, d + .04); W.box(s.white, u1 - .08, u1, z0, z1, d - .08, d + .04); W.box(s.white, u0 + .08, u1 - .08, z1 - .08, z1, d - .08, d + .04); W.box(m or s.wood, u0 + .08, u1 - .08, z0, z1 - .08, d - .06, d)
    def walls(s, m, q, z0, z1, holes={}, t=.35, F=None, inner=None):
        """Four solid walls round (b0, b1, a0, a1), with holes {side: [(u0, u1, w0, w1)]}, u from the middle of the side; returns the sides' walls."""
        b0, b1, a0, a1 = q; out = {}
        for side, W, h in (F or s.F).faces(q):
            e = h if side in 'NS' else h - t; p = rect(-e, z0, e, z1)
            for x0, x1, w0, w1 in holes.get(side, []): p = p.difference(rect(x0, w0, x1, w1))
            W.relief(m, p, 0, -t); out[side] = W
        if t > .2: s.core(m, q, z0, inner or z1, t, F)
        return out
    def core(s, m, q, z0, z1, t, F=None): (F or s.F).block(m, q, z0, z1 - .06, -t - .04)                          # a plain solid inside the walls: from far off, where lod.py drops or bends them, it is the building
    def caps(s, m, pts, r=.09):
        """Cappings along a roof's hips and ridge: pairs of points (b, a, z) in the frame F given with them."""
        for F, p, q in pts: P = lambda x: F.O + F.B * x[0] + F.A * x[1] + np.array([0, 0, x[2] + .02]); m.beam(P(p), P(q), np.array([0, 0, 1.]), r * 2, r)
    def stack(s, m, cap, b, a, w, z0, z1, F=None):
        """A square brick chimney with a course standing out under its top."""
        F = F or s.F; q = (b - w, b + w, a - w, a + w); F.block(m, q, z0, z1 - .35); F.block(cap, q, z1 - .35, z1 - .2, .06); F.block(m, q, z1 - .2, z1)


# ---- the buildings
def laundry(k, longer=False):
    """The laundry, about 1920, from the 1990s Wynne Cottage: one long room of brown-red brick under a hipped slate roof, with a louvred lantern on the ridge. longer: with the flat part of 1964."""
    F = k.F; b0, b1, a0, a1 = q = (89.7, 97.5, 78.0, 99.3); m = (a0 + a1) / 2; e = lambda a: a - m; w = lambda a: m - a                                # a distance along the east wall, and along the west
    east = [(79.0, 79.9, 45.35, 46.8), (81.5, 82.4, 45.35, 46.8), (84.1, 85.0, 45.35, 46.8), (87.3, 89.1, 45.35, 46.8), (90.3, 91.1, 45.7, 46.8)]
    west = [(94.6, 96.7, 44.0 if longer else 45.0, 46.7), (92.7, 93.5, 45.3, 46.7), (90.65, 91.55, 44.0, 46.7), (88.35, 90.25, 45.1, 46.7), (84.05, 85.95, 45.1, 46.7), (81.6, 82.8, 45.3, 46.7), (79.1, 80.1, 45.3, 46.7)]
    holes = {'E': [(e(p), e(r), z0, z1) for p, r, z0, z1 in east] + [(e(p) - .27, e(r) + .27, 46.8, 47.1) for p, r, *_ in east], 'W': [(w(r), w(p), z0, z1) for p, r, z0, z1 in west] + [(w(r) - .27, w(p) + .27, 46.7, 47.0) for p, r, *_ in west]}
    W = k.walls(k.brick, q, FOOT, 47.5, holes)
    for p, r, z0, z1 in east: k.light(W['E'], e(p), e(r), z0, z1, 2 if r - p > 1.5 else 1, 2); W['E'].box(k.stone, e(p) - .27, e(r) + .27, 46.8, 47.1, -.3, .016); W['E'].box(k.stone, e(p) - .1, e(r) + .1, z0 - .12, z0, -.3, .05)
    for i, (p, r, z0, z1) in enumerate(west):
        W['W'].box(k.stone, w(r) - .27, w(p) + .27, 46.7, 47.0, -.3, .016)
        if z0 < 44.5: k.door(W['W'], w(r) + (.75 if r - p > 1.5 else 0), w(p), z0, z1); (k.light(W['W'], w(r), w(r) + .75, z0, z1) if r - p > 1.5 else None); W['W'].box(k.brick, w(r), w(p), FOOT, z0, -.35, 0)
        else: k.light(W['W'], w(r), w(p), z0, z1, 2 if r - p > 1.5 else 1, 2); W['W'].box(k.stone, w(r) - .1, w(p) + .1, z0 - .12, z0, -.3, .05)
    E = (89.3, 98.0, 77.8, 99.5); F.block(k.white, E, 47.42, 47.52); F.frustum(k.slate, E, (93.62, 93.68, 82.0, 95.5), 47.52, 49.85); k.caps(k.pale, [(F, (x, y, 47.52), (93.65, 82.0 if y < 90 else 95.5, 49.85)) for x in E[:2] for y in E[2:]] + [(F, (93.65, 82.0, 49.85), (93.65, 86.0, 49.85)), (F, (93.65, 91.3, 49.85), (93.65, 95.5, 49.85))])
    # the lantern: eight louvred panels a side under a little roof of its own
    L = (92.8, 94.5, 85.75, 91.1); F.block(k.red, L, 48.9, 49.42); F.block(k.dark, tuple(x + y for x, y in zip(L, (.08, -.08, .08, -.08))), 49.42, 50.3)
    for side, X, h in F.faces(L):
        n = 8 if side in 'EW' else 2; X.box(k.red, -h, h, 50.2, 50.36, -.1, 0); g = 2 * h / n; k.row(X, [-h + g * i for i in range(n + 1)], lambda Y: Y.box(k.red, -.05, .05, 49.42, 50.2, -.1, 0))
        k.row(X, [-h + g * (i + .5) for i in range(n)], lambda Y: [Y.box(k.wood, -g / 2 + .05, g / 2 - .05, z, z + .04, -.09, -.02) for z in (49.52, 49.66, 49.8, 49.94, 50.08)])
    X = F.wall(93.65, 91.33, 'N'); X.relief(k.slate, Polygon([(-1.1, 50.3), (0, 50.85), (1.1, 50.3), (1.1, 50.42), (0, 50.97), (-1.1, 50.42)]), 0, -5.7); X.moved(d=-.15).relief(k.red, Polygon([(-.85, 50.3), (.85, 50.3), (0, 50.75)]), 0, -5.4)
    k.stack(k.brick, k.stone, 93.65, 85.28, .32, 48.8, 50.95); k.stack(k.redbrick if longer else k.pale, k.stone, 95.5, 93.5, .33, 47.9, 51.2)
    F.block(k.white, (97.5, 97.58, 89.56, 89.64), 43.9, 47.45)
    if longer:
        q = (89.6, 98.0, 99.55, 104.0); W = k.walls(k.brick, q, FOOT, 47.05, {'N': [(2.6, 3.5, 44.0, 46.3), (.9, 1.9, 45.0, 46.3)], 'S': [(-4, 4, FOOT - 1, 46.8)], 'E': [(-1.5, -.7, 44.9, 46.5), (.5, 1.4, 44.1, 46.5)]}, inner=46.7); F.block(k.pale, (89.95, 97.65, 99.9, 103.65), 46.7, 46.85); F.block(k.stone, (89.6, 98.0, 103.7, 104.0), 47.05, 47.12)
        k.door(W['N'], 2.6, 3.5, 44.0, 46.3); W['N'].box(k.brick, 2.6, 3.5, FOOT, 44.0, -.35, 0); k.light(W['N'], .9, 1.9, 45.0, 46.3, 2, 1); k.light(W['E'], -1.5, -.7, 44.9, 46.5, 1, 2); k.door(W['E'], .5, 1.4, 44.1, 46.5); W['E'].box(k.brick, .5, 1.4, FOOT, 44.1, -.35, 0)


def vatican(k, late=False):
    """"Vatican", 1925: the chaplain's cottage of squared sandstone under one plain gabled roof, hard on the east boundary. late: with the chimney of 1981."""
    F = k.F; t = .45; b0, b1, a0, a1 = 89.1, 114.3, 67.7, 73.5; h = t / 2; n = lambda b: b1 - h - b                                                     # along the north wall, from its east end
    line = [(b0 + h, a0 + h), (b1 - h, a0 + h), (b1 - h, a1 - h), (b0 + h, a1 - h), (b0 + h, a0 + h)]; mid = (a1 - a0) / 2 - h
    north = [(110.4, 2), (106.9, 2), (98.6, 2), (95.0, 2)]; cut = [(n(b) - .85, n(b) + .85, 44.95, 46.35) for b, _ in north] + [(n(104.6) - .5, n(104.6) + .5, 44.3, 46.45), (n(102.65) - .57, n(102.65) + .57, 45.15, 46.6)]
    laid(k, stones(k), line, t, 43.6, 47.4, seed=25, holes={2: cut, 1: [(2.43, 2.78, 47.8, 48.5)]}, gables={1: (mid, 1.74), 3: (mid, 1.74)})
    k.core(stones(k)[0][0], (b0, b1, a0, a1), 43.6, 47.4, t); W = F.wall(b1 - h, a1, 'N')
    for b, m in north: k.light(W, n(b) - .85, n(b) + .85, 44.95, 46.35, 2, 2, k.pale, d=-.16); W.box(k.stones_lintel, n(b) - 1.05, n(b) + 1.05, 46.35, 46.6, -t + .04, .045); W.box(k.stones_lintel, n(b) - .95, n(b) + .95, 44.82, 44.95, -t + .04, .07)
    k.light(W, n(102.65) - .57, n(102.65) + .57, 45.15, 46.6, 4, 3, k.white, d=-.14, f=.045); W.box(k.stones_lintel, n(102.65) - .75, n(102.65) + .75, 46.6, 46.82, -t + .04, .045); W.box(k.stones_lintel, n(102.65) - .67, n(102.65) + .67, 45.02, 45.15, -t + .04, .07)
    k.door(W, n(104.6) - .5, n(104.6) + .5, 44.3, 46.45, d=-.2); W.box(k.stones_lintel, n(104.6) - .7, n(104.6) + .7, 46.45, 46.7, -t + .04, .045); W.box(k.stones_lintel, n(104.6) - .6, n(104.6) + .6, 44.1, 44.3, -t, .3)
    F.wall(b1, a0 + h, 'E').box(k.dark, 2.43, 2.78, 47.8, 48.5, -.3, -.15)
    X = F.wall(b1 + .6, 70.6, 'E'); k_ = (49.3 - 47.0) / 3.7; up = lambda o, c: [(-o, 49.3 - o * k_ + c), (0, 49.3 + c), (o, 49.3 - o * k_ + c)]
    X.moved(d=-.04).relief(k.slate, Polygon(up(3.7, 0) + up(3.7, -.13)[::-1]), 0, -26.02); X.relief(k.white, Polygon(up(3.72, .03) + up(3.72, -.24)[::-1]), 0, -.04); k.caps(k.pale, [(F, (88.9, 70.6, 49.3), (114.9, 70.6, 49.3))], .07)
    for a, s_ in ((66.9, -1), (74.3, 1)): F.block(k.white, (88.85, 114.85, min(a, a + .11 * s_), max(a, a + .11 * s_)), 46.86, 46.98)
    for b in (92.0, 94.6): k.turned(k.white, b, 72.6, [(.05, 47.6), (.05, 50.1)], 6)
    if late: k.stack(k.redbrick, k.stone, 101.5, 70.6, .38, 48.4, 50.6)


def dorothy(k, painted=False):
    """The first "Dorothy", 1937: staff quarters of two floors in pale smooth blocks under a steep hipped roof with gablets, turned nine degrees with the boundary. painted: cream with white surrounds,
    as it was by 1962-63, without the iron cages."""
    D = k.turned_frame(107.05, 91.76, 9.0); o = .54; B, A = 10.52, 17.76; t = .35; q = (o, B - o, o, A - o); Ww, Aa = B - 2 * o, A - 2 * o; z0 = 43.9; top = 51.2
    tint = [k.c(h, .1) for h in (('#d8cda9', '#d7cca7', '#d9cfac') if painted else ('#b3ada0', '#afa99b', '#b7b1a5'))], k.c('#d2c7a2' if painted else '#a39d90', .1); fr = k.white if painted else k.pale; h = t / 2
    upE = [(.87, 2.10), (4.00, 5.26), (6.66, 7.80), (9.09, 10.35), (11.83, 13.04), (14.66, 15.91)]; loE = [(.85, 2.07, 45.65, 47.27, 2), (4.01, 5.27, 45.65, 47.27, 2), (6.60, 7.86, 45.9, 47.35, 2), (9.12, 10.35, 45.95, 47.25, 2), (12.95, 14.87, 45.6, 47.3, 3)]
    upW = [(.4, 1.6, 2), (3.0, 4.2, 2), (5.8, 7.4, 3)]; loW = [(.5, 1.8, 2), (3.1, 4.3, 2)]
    hE = [(a - h, b - h, 49.3, 50.9) for a, b in upE] + [(a - h, b - h, c, d) for a, b, c, d, _ in loE]; L = Aa - 2 * h; w = lambda u: L + h - u                # the west wall reads from its north end
    hW = [(w(b), w(a), 49.3, 50.9) for a, b, _ in upW] + [(w(b), w(a), 45.65, 47.3) for a, b, _ in loW] + [(w(8.1), w(5.0), 44.0, 46.9)]; hS = [(3.97 - h, 4.43 - h, 49.3, 50.9), (3.97 - h, 4.43 - h, 45.65, 47.25)]
    c = [(o + h, o + h), (B - o - h, o + h), (B - o - h, A - o - h), (o + h, A - o - h), (o + h, o + h)]; laid(k, tint, c, t, z0 - .9, top, seed=37, courses=(.28, .42), lengths=(.45, .95), rough=0, rake=1 / 64, holes={0: hS, 1: hE, 3: hW}, F=D)
    for q_ in ((o + 1.6, B - o - t, o + t, A - o - t), (o + t, o + 1.6, o + t, o + 4.7), (o + t, o + 1.6, o + 8.5, A - o - t)): k.core(tint[0][0], q_, z0 - .9, top, 0, D)
    E, S, W = D.wall(B - o, o + h, 'E'), D.wall(o + h, o, 'S'), D.wall(o, A - o - h, 'W')
    def pane(X, a, b, c, d, n): k.light(X, a, b, c, d, n, 1, fr, d=-.1); X.relief(fr, rect(a - .12, c - .12, b + .12, d + .12).difference(rect(a, c, b, d)), .025, -.05)
    for (a, b, c_, d), n in zip(hE, [2] * 6 + [x[4] for x in loE]): pane(E, a, b, c_, d, n)
    for x in hW[:5]: pane(W, *x, 3 if x[1] - x[0] > 1.5 else 2)
    for x in hS: pane(S, *x, 1)
    if not painted:
        for a, b, c_, d in (hE[6], hE[7], hE[9], hE[10]):                                                                                         # iron cages over four of the lower windows
            E.relief(k.iron, rect(a - .2, c_ - .4, b + .2, d + .05).difference(rect(a - .17, c_ - .37, b + .17, d + .02)), .2, .17); E.box(k.iron, a - .17, b + .17, (c_ + d) / 2 - .012, (c_ + d) / 2 + .012, .175, .195); [E.box(k.iron, x - .012, x + .012, z - .012, z + .012, 0, .17) for x in (a - .185, b + .185) for z in (c_ - .1, (c_ + d) / 2, d - .15)]
    for u in (-h + .2, L + h - .2): E.box(k.white, u - .05, u + .05, z0, 51.1, .01, .12)
    for u, z in ((6.4, z0), (8.3, z0), (10.8, 45.8)): E.box(k.white, u - h - .05, u - h + .05, z, 51.2, .01, .11)
    for u, z in [(x, 47.87) for x in (1.33, 4.59, 7.25, 12.21, 15.81)] + [(7.2, 48.69)] + [(x, 44.92) for x in (1.38, 4.6, 10.56, 11.67, 14.07, 16.11)]: E.box(k.dark, u - h - .11, u - h + .11, z - .1, z + .1, -.02, .012)
    for u in (1.57, 4.15, 6.8): S.box(k.dark, u - h - .11, u - h + .11, 47.8, 48.0, -.02, .012)
    # the porch on the west: open in front under a flat hood, low walls at its ends, a door and a narrow light at the back
    u0, u1 = w(8.1), w(5.0); W.box(k.pale, u0, u1, 43.2, 44.05, -1.25, -.01); W.box(tint[0][0], u0, u1, 44.05, 46.9, -1.5, -1.25); W.box(tint[0][0], u0 - .15, u0, 43.2, 46.9, -1.5, -.34); W.box(tint[0][0], u1, u1 + .15, 43.2, 46.9, -1.5, -.34); W.box(k.white, u0 - .35, u1 + .35, 46.9, 47.15, -1.25, .55)
    k.door(W.moved(d=-1.05), w(7.9), w(7.1), 44.05, 46.15); k.light(W.moved(d=-1.05), w(6.9), w(6.4), 44.75, 46.15); [W.box(k.redbrick, u0 + .2, u1 - .5, 43.2, 43.85 - .16 * i, 0, .35 * (i + 1)) for i in range(2)]; W.box(tint[0][0], u1 - .45, u1, 44.05, 44.75, -.15, 0); W.box(tint[0][0], u0, u0 + .45, 44.05, 44.75, -.15, 0)
    # the roof
    m, r, e = B / 2, 55.35, 51.28; kk = (r - e) / m; g0, g1 = 4.3, 13.5; gz = e + 4.3 * kk; gw = (r - gz) / kk; P = lambda b, a, z: D.O + D.B * b + D.A * a + np.array([0, 0, z])
    v = np.array([P(0, 0, e), P(B, 0, e), P(B, A, e), P(0, A, e), P(m - gw, g0, gz), P(m + gw, g0, gz), P(m, g0, r), P(m + gw, A - g0, gz), P(m - gw, A - g0, gz), P(m, A - g0, r)])
    k.tile.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (4, 5, 6), (1, 2, 7), (1, 7, 5), (5, 7, 9), (5, 9, 6), (2, 3, 8), (2, 8, 7), (7, 8, 9), (3, 0, 4), (3, 4, 8), (8, 4, 6), (8, 6, 9)])))
    D.block(k.tile, (.1, B - .1, .1, A - .1), e - .12, e - .005); D.frustum(k.tile, (.3, B - .3, .3, A - .3), (m - .1, m + .1, g0 + .9, A - g0 - .9), e, r - .4)
    for q_ in ((0, B, 0, .1), (0, B, A - .1, A), (0, .1, .1, A - .1), (B - .1, B, .1, A - .1)): D.block(k.white if painted else k.pale, q_, e - .12, e - .005); k.caps(k.pale, [(D, (0, 0, e), (m - gw, g0, gz)), (D, (B, 0, e), (m + gw, g0, gz)), (D, (B, A, e), (m + gw, A - g0, gz)), (D, (0, A, e), (m - gw, A - g0, gz)), (D, (m, g0 - .2, r), (m, A - g0 + .2, r)), (D, (m - gw - .1, g0 - .04, gz - .05), (m, g0 - .04, r)), (D, (m + gw + .1, g0 - .04, gz - .05), (m, g0 - .04, r)), (D, (m - gw - .1, A - g0 + .04, gz - .05), (m, A - g0 + .04, r)), (D, (m + gw + .1, A - g0 + .04, gz - .05), (m, A - g0 + .04, r))], .07)
    for b, a, z, l, w_ in ((10.2, 6.65, 51.5, 1.35, .05), (10.2, 8.7, 51.5, 1.2, .07), (10.15, 11.2, 51.5, .7, .04), (8.03, 6.7, 53.2, .35, .03), (6.82, 8.84, 54.1, .35, .03)): D.plan(k.pale, [(b + w_ * x, a + w_ * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - .1, z + l)


def moorhouse(k):
    """"Moorhouse", 1981: four flats on two floors in cream blocks to match Dorothy, square to the college, under a ribbed metal roof cut off flat."""
    F = k.F; q = (104.1, 113.3, 76.7, 90.4); t = .35; h = t / 2; cream = [k.c(x, .1) for x in ('#d8cda9', '#d7cca7', '#d9cfac')], k.c('#d2c7a2', .1); b0, b1, a0, a1 = q; L = a1 - a0 - t; up = [L * (i + .5) / 6 for i in range(6)]
    hW = [(u - .35, u + .35, 48.0, 49.5) for u in up] + [(u - .35, u + .35, 44.9, 46.5) for u in up[::2] + up[5:]]; n = lambda b: b1 - h - b; hN = [(n(105.9) - .33, n(105.9) + .33, 48.0, 49.5), (n(105.9) - .33, n(105.9) + .33, 44.9, 46.5)]
    laid(k, cream, [(b0 + h, a0 + h), (b1 - h, a0 + h), (b1 - h, a1 - h), (b0 + h, a1 - h), (b0 + h, a0 + h)], t, 43.0, 49.9, seed=81, courses=(.3, .4), lengths=(.5, .95), rough=0, rake=1 / 64, holes={2: hN, 3: hW})
    k.core(cream[0][0], q, 43.0, 49.9, t)
    for W, hs in ((F.wall(b0, a1 - h, 'W'), hW), (F.wall(b1 - h, a1, 'N'), hN)):
        for x in hs: k.light(W, *x, 1, 1, k.white); W.relief(k.white, rect(x[0] - .12, x[2] - .12, x[1] + .12, x[3] + .12).difference(rect(*[x[i] for i in (0, 2, 1, 3)])), .025, -.05)
    E, T = (103.6, 113.8, 76.2, 90.9), (107.0, 110.3, 79.6, 87.5); m = k.c('#9ba09f'); F.block(k.white, E, 49.9, 50.0); F.frustum(m, E, T, 50.0, 52.05)
    P = lambda b, a, z: F.O + F.B * b + F.A * a + np.array([0, 0, z + .02])
    for s0, s1, e0, e1, far in ((79.9, 87.3, 103.6, 107.0, 0), (79.9, 87.3, 113.8, 110.3, 0), (107.3, 110.1, 76.2, 79.6, 1), (107.3, 110.1, 90.9, 87.5, 1)):                       # the metal's standing ribs
        for x in np.arange(s0, s1, .62): m.beam(P(*((x, e0) if far else (e0, x)), 50.0), P(*((x, e1) if far else (e1, x)), 52.05), np.array([0, 0, 1.]), .05, .07)
    k.caps(m, [(F, (x, y, 50.0), (u, v, 52.05)) for x, u in zip(E[:2], T[:2]) for y, v in zip(E[2:], T[2:])], .08)


def garage_north_west(k):
    """A brick garage by the north boundary, 1920s to 2018, hipped, turned with the boundary."""
    D = k.turned_frame(86.2, 117.7, 17.0); q = (-2.7, 2.7, -3.75, 3.75); W = k.walls(k.brick, q, FOOT, 46.9, {'S': [(-2.3, -.15, 43.6, 46.1), (.15, 2.3, 43.6, 46.1)], 'W': [(1.9, 2.5, 45.2, 46.0)]}, F=D)
    for x in (-2.3, .15): W['S'].box(k.wood, x, x + 1.06, 43.3, 46.1, -.2, -.1); W['S'].box(k.wood, x + 1.09, x + 2.15, 43.3, 46.1, -.2, -.1)
    W['W'].box(k.dark, 1.9, 2.5, 45.2, 46.0, -.25, -.15); D.block(k.pale, (-2.95, 2.95, -4, 4), 46.86, 46.95); D.frustum(k.slate, (-2.95, 2.95, -4, 4), (-.03, .03, -1.9, 1.1), 46.95, 48.55)
    k.caps(k.pale, [(D, (x, y, 46.95), (0, -1.9 if y < 0 else 1.1, 48.55)) for x in (-2.95, 2.95) for y in (-4, 4)] + [(D, (0, -1.9, 48.55), (0, 1.1, 48.55))], .07)


def garage_by_laboratory(k, late=False):
    """A brick garage in two parts, by 1923 to 1962-63 or later: one iron slope falling west between brick parapets. late: with the low enclosure and the flue at its north end."""
    F = k.F; b0, b1, a0, a1 = 70.1, 75.5, 96.3, 112.0; t = .3; lo, hi = 45.8, 47.6; cope = k.c('#9a8579'); rust = k.c('#b5a796')
    F.block(k.redbrick, (b0, b0 + t, a0 + t, a1 - t), FOOT, lo); F.block(k.redbrick, (b1 - t, b1, a0 + t, a1 - t), FOOT, hi - .06); F.block(cope, (b1 - t - .03, b1 + .03, a0, a1), hi - .06, hi)
    rake = lambda d: [(-(b1 - t), hi - .06 + d), (-(b0 + .35), lo + .32 + d)]
    for a, z in ((a0 + t, FOOT), (a1, FOOT), (105.5 + t / 2, lo - .4)):
        X = F.wall(0, a, 'N'); X.relief(k.redbrick, Polygon([(-b1, z), (-b0, z), (-b0, lo + .32), (-(b0 + .35), lo + .32), (-(b1 - t), hi - .06), (-b1, hi - .06)]), 0, -t); X.relief(cope, Polygon(rake(0) + rake(.07)[::-1]), .03, -t - .03); X.box(cope, -(b0 + .35), -b0 + .02, lo + .32, lo + .4, -t - .03, .03)
    for p, q in ((a0 + t, 105.5 - t / 2), (105.5 + t / 2, a1 - t)):
        v = np.array([k.P(b, a, z) for b, z0, z1 in ((b0, lo - .02, lo + .06), (b1 - t, 47.2, 47.28)) for a in (p, q) for z in (z0, z1)]); rust.add(v, wind_outward(v, np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (1, 5, 7), (1, 7, 3), (0, 2, 6), (0, 6, 4)])))
    if late:
        F.block(k.redbrick, (b0 + .2, b0 + .45, a1, a1 + 2.6), FOOT, 44.7); F.block(k.redbrick, (b0 + 3.0, b0 + 3.25, a1, a1 + 3.0), FOOT, 45.4); F.block(k.redbrick, (b0 + .45, b0 + 1.6, a1 + 2.35, a1 + 2.6), FOOT, 44.7); k.turned(k.dark, b0 + 2.4, a1 + .25, [(.13, FOOT), (.13, 49.4)], 8); F.block(k.redbrick, (b1 - .05, b1 + .35, a1 + .1, a1 + .5), FOOT, 45.2)


def fowl_house(k, south=True):
    """A long open-fronted shed of timber under one iron slope, falling west, in two parts on the east boundary; and a small white hut north of it. Before Dorothy. south: with the
    shorter southern part, which was gone by the photograph of 1925-37."""
    F = k.F; roof = k.c('#b3aa9b')
    for a0, a1 in ((83.0, 89.9), (90.3, 101.6))[0 if south else 1:]:
        F.block(k.wood, (116.15, 116.3, a0, a1), FOOT, 47.2); F.block(k.pale, (113.3, 113.4, a0, a1), FOOT, 45.4); F.block(k.dark, (115.9, 116.15, a0 + .1, a1 - .1), 44.3, 47.0)
        for a in (a0, a1 - .1): F.wall(0, a + .1, 'N').relief(k.wood, Polygon([(-116.15, FOOT), (-113.4, FOOT), (-113.4, 46.55), (-116.15, 47.2)]), 0, -.1)
        n = round((a1 - a0) / 2.2); k.row(F.wall(113.4, a0, 'E'), [.1 + (a1 - a0 - .2) * i / n for i in range(n + 1)], lambda X: X.box(k.wood, -.05, .05, FOOT, 46.55, -.1, 0))
        F.wall(0, a1 + .12, 'N').relief(roof, Polygon([(-116.5, 47.28), (-113.0, 46.45), (-113.0, 46.55), (-116.5, 47.38)]), 0, -(a1 - a0) - .24)
    q = (113.5, 116.3, 104.3, 108.2); W = k.walls(k.white, q, FOOT, 46.5, {'W': [(-.45, .45, 44.3, 46.2)]}, t=.12); F.block(k.dark, (113.75, 116.1, 104.5, 108.0), FOOT, 46.3); F.frustum(roof, (113.3, 116.5, 104.1, 108.4), (114.87, 114.93, 104.1, 108.4), 46.5, 47.5)


def yard_shed(k):
    """The Laundry Yard shed, by 1897 to about 1920: a narrow rendered building, its north wall flat-topped under a dark coping, a white lean-to before its western half."""
    F = k.F; b0, b1, a0, a1 = 91.1, 104.2, 70.1, 74.2; m = (b0 + b1) / 2; n = lambda u: m - (b0 + u)                                                     # u: metres from the west end, as the photograph is read
    H = [(n(2.8), n(1.8), 45.3, 46.9), (n(5.85), n(4.95), 44.2, 46.7), (n(7.2), n(6.8), 46.6, 47.1), (n(8.7), n(8.3), 46.6, 47.1)]; t = .3; W = F.wall(m, a1, 'N'); h = (b1 - b0) / 2; p = rect(-h, FOOT, h, 47.6)
    for x in H: p = p.difference(rect(x[0], x[2], x[1], x[3]))
    W.relief(k.render, p, 0, -t); k.light(W, *H[0], 2, 3, k.white, f=.05); k.door(W, *H[1]); W.box(k.render, H[1][0], H[1][1], FOOT, 44.2, -t, 0); [W.box(k.dark, x[0], x[1], x[2], x[3], -.25, -.15) for x in H[2:]]
    F.block(k.render, (b0, b1, a0, a0 + t), FOOT, 46.5); F.block(k.tile, (b0 - .05, b1 + .05, a1 - t - .05, a1 + .05), 47.6, 47.68); F.block(k.render, (b0 + .2, b0 + .65, a1 - .6, a1 - .15), 47.0, 48.3)
    for b in (b0 + t, b1): F.wall(b, 0, 'E').relief(k.render, Polygon([(a0 + t, FOOT), (a1 - t, FOOT), (a1 - t, 47.3), (a0 + t, 46.5)]), 0, -t)
    F.wall(b1 - t, 0, 'E').relief(k.iron_, Polygon([(a0 + t, 46.3), (a1 - t, 47.1), (a1 - t, 47.2), (a0 + t, 46.4)]), 0, -(b1 - b0) + 2 * t)
    F.block(k.render, (90.0, b0, 72.9, a1), FOOT, 46.3); F.block(k.iron_, (89.95, b0, 72.85, a1 + .05), 46.3, 46.38)
    X = F.wall(97.4, 0, 'E'); X.relief(k.white, Polygon([(a1, FOOT), (76.3, FOOT), (76.3, 45.5), (a1, 46.1)]), 0, -5.8); X.moved(d=.1).relief(k.iron_, Polygon([(a1, 46.1), (76.45, 45.46), (76.45, 45.54), (a1, 46.18)]), 0, -6.0)


def fernery(k):
    """The fernery by the Warden's garden, 1897: a box of lath under a low gable. Only its plan, and a gable glimpsed about 1903, are known."""
    F = k.F; q = (111.0, 114.1, 58.1, 62.9); F.block(k.wood, q, FOOT, 46.3); F.frustum(k.pale, tuple(x + y for x, y in zip(q, (-.15, .15, -.15, .15))), (112.52, 112.58, 57.95, 63.05), 46.3, 47.3)


# ---- the yard, state by state
def _state(name, *parts):
    k = Yard(); k.stones_lintel = k.c('#b9a88c')
    for f, *o in parts: f(k, *o)
    return k.out(name)
def yard_1897(): return _state('The Laundry Yard', (yard_shed,), (fernery,))
def yard_1920(): return _state('The Laundry Yard', (laundry,), (fowl_house,), (garage_north_west,), (garage_by_laboratory,))
def yard_1925(): return _state('The Laundry Yard', (laundry,), (fowl_house, False), (garage_north_west,), (garage_by_laboratory,), (vatican,))
def yard_1937(): return _state('The Laundry Yard', (laundry,), (garage_north_west,), (garage_by_laboratory, True), (vatican,), (dorothy,))
def yard_1964(): return _state('The Laundry Yard', (laundry, True), (garage_north_west,), (vatican,), (dorothy, True))
def yard_1981(): return _state('Wynne Cottage, Vatican, Dorothy and Moorhouse', (laundry, True), (garage_north_west,), (vatican, True), (dorothy, True), (moorhouse,))


PAST = [(1897, 1920, yard_1897, 'the yard with one shed, and the fernery'), (1920, 1925, yard_1920, 'the laundry, the fowl house and two garages'), (1925, 1937, yard_1925, 'and Vatican, the fowl house without its southern part'),
        (1937, 1964, yard_1937, 'and the first Dorothy, where the fowl house had been'), (1964, 1981, yard_1964, 'the laundry made longer, Dorothy cream, one garage gone'), (1981, 2018, yard_1981, 'and Moorhouse')]
