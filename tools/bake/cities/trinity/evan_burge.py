"""The Evan Burge Building, Trinity College, Parkville (Bates Smart, 1995-96; opened 19 April 1996): the Leeper Library on the first floor, the
Buzzard Lecture Theatre and teaching rooms below. Split-face concrete block under a pale vault, with a two-storey verandah along the west after the
college's cloisters, and one sheet of glass under the vault's arch to the north. Kosloff Architecture refitted the library in 2026 and closed the upper
verandah. Its two earlier states are in evan_burge_past.py, cut from the same `building(year)`. The bridge of 2016 to the Gateway Building is in gateway.py.

The blocks are split-faced, so they ask for the rough-stone paint: Bickle's review says so, and the photograph of 2008 shows the broken faces and the uneven
edge of the verandah's corner. The sides of its piers are smooth.

The building is set out on its block, 400 x 200 mm with the joint, and the model on the same: every opening falls on half blocks and whole courses counted
down from 49.9. The verandah's piers, four blocks wide, stand 5.0 m apart, on the lines of the slots in the opposite wall.

Each face, with what it rests on (b east, a north of the lawn's middle, metres; z m AHD)
  Vault: an arc of radius 8.86 about b 106.88, z 44.31, from a -38.6 to -75.4. Fitted to the point cloud, whose points lie within 0.05 m of it.
  Lantern along the crown, b 105.85 to 107.9, its roof falling west, glass both sides in 14 bays of 2.5 m: cloud; bays from the overhead view.
  Four boxes through the vault, a pair at each end, 6 m long, flat at 52.2: cloud. The north-west one blank to the north and one deep-set pane to the west:
    the photograph of 2008. Louvres to the south-west one: overhead view. East sides, glass: the cloud's colours.
  North: under an arch of radius 8.1, two full mullions below the lantern's sides and a pair of lighter ones each side, rails at 48.05 and 49.9, a frosted band from
    45.09 to the floor at 46.5, clear glass below it with a dark panel in the middle: the photographs of 1997 and 2008, and the views of 2026 from inside.
  Verandah: seven openings, 3.4 m wide and nearly the whole height, 43.3 to 49.1, with the upper floor's edge, slate over a rendered beam, set back in them; then 6 m
    of wall. One opening in the north end, to the ground. 2008 (fitted to 5 pixels of 4288), 1997, and the cloud's colours. The doors behind: three places lit in
    1997, the red doors in Kane Constructions' dusk photograph of 2016.
  East: seven picture windows of 1.6 m at 5.0 m, a slot from floor to ceiling between each two and one near each end, and below each slot a pair of narrow windows.
    From the cloud's colours, to about 0.2 m, then moved to the nearest half block; the southernmost window and slot are in a view from inside. The review of
    1997 calls this side flat and plain, and so it is.
  South: a window at the verandah's end, and two deep glazed openings under one lintel: the cloud's colours, and a photograph of 2016 past the bridge.

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), good to about 0.1 m here on roofs and 0.3 m for openings read from its colours; the council's 2023
    building footprints (CC BY 4.0), structure 815048.
  The college's photograph of the north end, 2008, in its "150 years" timeline: the blocks, the verandah's end and piers, the glass, the roof box.
  Peter Bickle, "Tradition and Tomorrow", Architecture Australia, March 1997 (architectureau.com): the architects, the block, the verandah, and Tim
    Griffith's photographs: the north and west fronts at dusk, and two of the inside.
  "Trinity College's Evan Burge Library by Kosloff Architecture" (architectureau.com) with Pier Carthew's photographs; the college's "Evan Burge building
    turns 20", its pages on the library and on campus development, its photographs of the library before and after, and its overhead view of the campus.
  Peter Clarke's photograph along the Gateway's front (ArchDaily 869491) and Kane Constructions' of its bridge at dusk.
  The photographs of 1997, 2008 and 2016 and the overhead view were each fitted with a camera from surveyed corners, and the model drawn through it and laid
  beside them: it agrees with the first two to about 0.1 m, and with the others to 0.3 m. Nothing is copied from any of them.

Estimated: the glass now in the verandah's upper openings (no photograph found shows it from outside), and that the steel balustrades went with it; the sills of
the east's lower windows, which a hedge hides; the low opening at that side's south end; how the south's openings are divided; the plant on the south roof, of which
only the platform, rails and heights are seen; which blocks are greyer or browner.
Left out: the open-treaded stair at the verandah's north end, of which 2008 shows only the edges of some treads; the round lamps beside that opening; the timber deck and ramp
made south of the building in 2026, for want of any picture.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities import painted
from cities.painted import GLASS, DARK
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 53.95, (95.7, 114.7, -80.2, -38.0), 64000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

B, Z, R, INNER = 106.88, 44.31, 8.86, 8.1                            # the vault: a true arc, its centre and radius as surveyed; and the north window's own, under it
NORTH, SOUTH = -38.55, -79.55                                        # the ends of the blockwork, 102 and a half blocks apart
WEST, BACK, EAST = 96.42, 99.95, 114.12                              # the verandah's front, the wall behind it, and the oval's front
STEP = 1 / 64                                                        # the map's grid, metres
LONG, HIGH = .4, .2                                                  # a block with its joint. Every opening falls on half blocks and whole courses, counted down from TOPS
TOPS, EASTTOP, FLOOR, LOW = 49.9, 49.7, 46.5, 41.3
BAY, FIRST, WIDE, BAYS = 5.0, 1.6, 3.4, 7                            # the verandah, measured from the north corner: seven openings, then six metres of wall


def arc(r, b0, b1, n=24):
    """Points (b, z) of a circle about the vault's centre, from b0 over the top to b1."""
    t0, t1 = (math.acos((b - B) / r) for b in (b0, b1)); return [(B + r * math.cos(t0 + (t1 - t0) * i / n), Z + r * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def building(year):
    k = Kit(); F = k.F; c = k.c
    def stone(h): q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return k.p(tuple(round(v + (g - v) * .2) for v in q), getattr(painted, 'ROUGH', DARK))
    mortar = c('#aca087', .2); blocks = [stone(h) for h in ('#bcae8f', '#bcae8f', '#bcae8f', '#b5aa92', '#c2b494', '#b7a683')]; smooth = c('#b3a78e', .2)
    white, grey, metal, cheek, cap = c('#eeece6'), c('#a6a8a2'), c('#c3c6c3'), c('#9b9ea0'), c('#5d6165')
    steel, render, slate, paving, rail, red, gl, frost = c('#3f464d'), c('#d2cdc0'), c('#9d9a90'), c('#8d8a83'), c('#d5d7d6'), c('#8e2a1e'), k.gl, k.p('#4d5961', GLASS)
    flip = lambda q: Polygon([(-b, z) for b, z in q]); chance = np.random.default_rng(1996)

    def backing(W, u0, u1, w0, w1, holes, back, front=-.045):
        """The wall behind the blocks' faces: upright boxes from opening to opening, so that it holds together at middle distance."""
        us = sorted({u0, u1, *(u for h in holes for u in h[:2])})
        for a, b in zip(us, us[1:]):
            w = w0
            for h in sorted((h for h in holes if h[0] <= a and h[1] >= b), key=lambda h: h[2]):
                if h[2] > w: W.box(mortar, a, b, w, h[2], back, front)
                w = h[3]
            if w1 > w: W.box(mortar, a, b, w, w1, back, front)

    def faces(W, quads, m=None, d=0.0):
        """Blocks' faces (u0, u1, w0, w1), each tapering to a point inside the wall: six triangles. Each leans back to its top, so that the foot of the next
        course covers it: an open bed is a ledge, and a ledge catches the sun on a wall in shade. The lean and the joint at one end are whole steps of the
        map's grid along its own axes, so that the bake, which rounds every corner, leaves each face flat and each joint alike."""
        if not len(quads): return
        q = np.array(quads, 'f8'); n = len(q); pick = chance.integers(0, len(blocks), n) if m is None else np.zeros(n, int); u0, u1, w0, w1 = q.T; at = lambda u, w, e: W.P(u, w, np.full(n, e))
        o, x, y = (np.ravel(W.P(*(np.array([float(v)]) for v in t))) for t in ((0, 0, 0), (1, 0, 0), (0, 0, 1))); along, out = (np.round(v - o) * STEP for v in (x, y))
        P = np.stack([at(u0, w0, d) + along, at(u1, w0, d), at(u1, w1, d) - out, at(u0, w1, d) + along - out, at((u0 + u1) / 2, (w0 + w1) / 2, d - .22)], 1)
        for j, mesh in enumerate(blocks if m is None else [m]):
            V = P[pick == j]
            if len(V): mesh.add(V.reshape(-1, 3), (np.array([[0, 1, 2], [0, 2, 3], [1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4]])[None] + 5 * np.arange(len(V))[:, None, None]).reshape(-1, 3))

    def laid(W, u0, u1, w0, top, holes, turn=0, flipped=False):
        """A wall's face in running bond, u counted from its first corner; turn: 1 where the other wall at that corner begins its courses with a whole block."""
        out = []; length = u1 - u0; n = 0; w = top
        while w > w0 + .01:
            lo = w - HIGH; cuts = sorted((h[0], h[1]) for h in holes if h[2] < w - .05 and h[3] > lo + .05); at = 0.0; spans = []
            for a, b in cuts: spans.append((at, a)); at = b
            spans.append((at, length))
            for a, b in spans:
                e = a
                while e < b - .01:
                    s = min(b, (math.floor((e - .2 * ((n + turn) % 2)) / LONG + 1e-6) + 1) * LONG + .2 * ((n + turn) % 2))
                    if b - s < .09: s = b
                    out.append((u0 + e, u0 + s, lo, w)); e = s
            w = lo; n += 1
        faces(W, out if not flipped else [(-b, -a, z0, z1) for a, b, z0, z1 in out])

    def wall(W, u0, u1, w0, top, holes, back, turn=0, flipped=False, cut=0.0):
        """Backing and blocks. Holes are in u from the wall's own first corner; flipped: that corner is on the right of
        someone facing it. cut: how far the backing keeps clear of the openings, where their sides are laid in blocks too."""
        put = [(u0 + h[0] - cut, u0 + h[1] + cut, *h[2:]) for h in holes]
        if flipped: backing(W, -u1 + .06, -u0 - .06, w0, top - .07, [(-b, -a, z0, z1) for a, b, z0, z1 in put], back)
        else: backing(W, u0 + .06, u1 - .06, w0, top - .07, put, back)
        W.box(mortar, *((-u1 + .06, -u0 - .06) if flipped else (u0 + .06, u1 - .06)), top - .09, top - .01, -.2, -.045)          # behind the top course's joints, under the coping
        laid(W, u0, u1, 42.1, top, holes, turn, flipped)

    def sash(W, u0, u1, w0, w1, d, us=(), ws=(), f=.06, m=steel, g=gl):
        """Glass in an opening, its face at depth d, with a frame, uprights at us and rails at ws."""
        W.box(g, u0, u1, w0, w1, d - .1, d)
        for u in (u0 + f / 2, *us, u1 - f / 2): W.box(m, u - f / 2, u + f / 2, w0, w1, d - .02, d + .08)
        for w in (w0 + f / 2, *ws, w1 - f / 2): W.box(m, u0, u1, w - f / 2, w + f / 2, d - .02, d + .095)

    N, S, W, E = F.wall(0, NORTH, 'N'), F.wall(0, SOUTH, 'S'), F.wall(WEST, 0, 'W'), F.wall(EAST, 0, 'E')          # u is -b, b, -a and a along them
    open_ = year < 2026                                                                                            # the upper verandah, until Kosloff's refit

    # ---- the body: all that stands under the vault, and the flat-roofed end south of it
    X = F.wall(0, -39.4, 'N'); F.block(mortar, (BACK, 113.72, -75.1, -39.4), LOW, 49.72)
    def staves(m, r, b0, b1, n, foot, front, back):
        """A curved solid as n staves of four sides, side by side to the same points, which the map's far levels keep as they are; a single one they melt."""
        o = arc(r, b0, b1, n); i = foot(o)
        for j in range(n): X.relief(m, flip([o[j], o[j + 1], i[j + 1], i[j]]), front, back)
    staves(mortar, 8.64, 113.7, BACK + .02, 6, lambda o: [(b, 49.6) for b, z in o], 0, -35.7)
    staves(white, R, 113.76, BACK - .02, 24, lambda o: arc(R - .17, 113.76, BACK - .02), .77, -36.0)
    F.block(mortar, (BACK, 113.5, SOUTH + .95, -75.1), LOW, 49.75); F.block(grey, (BACK - .02, 113.7, SOUTH + .25, -75.3), 49.7, 49.86)

    # ---- the verandah: seven bays five metres apart, each one tall opening between piers four blocks wide, with the upper floor's edge set back in it
    bays = [FIRST + BAY * i for i in range(BAYS)]; n0 = -NORTH; length = NORTH - SOUTH; door = (98.02, 99.82); head, beam, sill = 49.1, 45.7, 43.3
    wall(W, n0, n0 + length, LOW, TOPS, [(u, u + WIDE, sill, head) for u in bays], -.4, cut=.03)
    wall(N, WEST, 100.42, LOW, TOPS, [(door[0] - WEST, door[1] - WEST, 42.9, head)], -.4, turn=1, flipped=True, cut=.03)
    for b, side, s in ((-door[1], -90, (0, .4)), (-door[0], 90, (-.4, 0))): faces(N.moved(u=b, turn=side), [(*s, head - HIGH * (i + 1), head - HIGH * i) for i in range(31)], smooth)
    for u in bays:                                                                                                 # the piers' smooth sides, one block deep
        for side, at in ((-90, u), (90, u + WIDE)):
            J = W.moved(u=n0 + at, turn=side); s = (-.4, 0) if side == 90 else (0, .4); faces(J, [(*s, head - HIGH * (i + 1), head - HIGH * i) for i in range(29)], smooth, d=.0)
    F.block(paving, (WEST + .4, BACK, SOUTH + .3, NORTH - .4), LOW, 42.88)
    F.block(render, (WEST + .4, BACK, SOUTH + .3, NORTH - .4), 45.9, 46.4); F.block(slate, (WEST + .4, BACK, SOUTH + .3, NORTH - .4), 46.38, FLOOR); F.block(render, (WEST + .4, BACK, SOUTH + .3, NORTH - .4), head + .02, 49.4)
    F.block(grey, (WEST + .25, BACK, SOUTH + .25, NORTH - .25), 49.3, 49.86)
    def edge(X, u0, u1, d, through=False):
        """The upper floor in an opening: slate over a rendered beam, and what closes the opening above it."""
        X.box(slate, u0, u1, 46.36, 46.6, d - .3, d); X.box(render, u0, u1, beam, 46.37, d - .3, d - .09)
        if not open_: sash(X, u0, u1, 46.6, head, d - .08, [u0 + (u1 - u0) * i / 3 for i in (1, 2)] if u1 - u0 > 2 else (), ()); return
        if through: return
        X.box(steel, u0, u1, 47.55, 47.61, d - .2, d - .14)
        for z in (46.69, 47.42): X.box(steel, u0, u1, z, z + .035, d - .11, d - .075)
        for i in range(1, round((u1 - u0) / .14)): v = u0 + .14 * i; X.box(steel, v - .01, v + .01, 46.7, 47.43, d - .1, d - .08)
    for i, u in enumerate(bays): edge(W, n0 + u, n0 + u + WIDE, -.16, through=i == BAYS - 1 and year >= 2016)
    edge(N, -door[1], -door[0], -.02)
    V = F.wall(BACK, 0, 'W'); g0 = -NORTH; rows = [42.9 + HIGH * i for i in range(14)] + ([46.7 + HIGH * i for i in range(12)] if open_ else [])
    glazed = [(39.9, 41.2), (55.3, 57.5), (61.8, 64.6), (70.4, 74.1)], [(43.2, 44.6), (48.5, 50.2), (53.5, 55.2)]                              # no blocks where the doors and windows stand
    faces(V, [(u, u + LONG, z, z + HIGH) for j, z in enumerate(rows) for u in (g0 + .9 + LONG * i + .2 * (j % 2) for i in range(87)) if not any(a < u and u + LONG < b for a, b in glazed[z > 46])], d=.05)
    for u0, u1, n in ((39.95, 41.1, 1), (55.35, 57.45, 2), (61.9, 64.5, 3)): sash(V, u0, u1, 42.88, 45.7, .1, [u0 + (u1 - u0) * i / n for i in range(1, n)], (45.1,))
    V.box(red, 70.5, 72.1, 42.88, 45.1, -.1, .1); V.box(steel, 71.28, 71.32, 42.88, 45.1, 0, .12); sash(V, 72.5, 74.0, 42.88, 45.1, .1)
    if open_:
        sash(V, 43.3, 44.5, FLOOR, 48.9, .1, (43.9,))
        for u in (49.35, 54.35): sash(V, u - .8, u + .8, 47.5, head, .1)
        for u in (46.85, 51.85, 56.85): V.box(steel, u - .03, u + .03, FLOOR, head + .05, .05, .13)
        F.block(steel, (WEST + .41, BACK, -59.5, -59.4), FLOOR, head + .1)

    # ---- the north window: one sheet of glass under the arch, a frosted band at the floor, and clear glass below it
    X = F.wall(0, -39.18, 'N'); q = lambda m, b0, b1, z0, z1, d: X.box(m, -b1, -b0, z0, z1, -.25, d); g0, g1 = 100.7, 113.2; lines = (103.15, 103.95, 109.81, 110.61)
    X.relief(metal, flip([*arc(8.69, 113.72, BACK), *arc(INNER, BACK, 113.72)]), .3, -.25)
    staves(gl, 8.55, 113.3, 100.5, 3, lambda o: [(b, 42.9) for b, z in o], 0, -.25); q(frost, g0, g1, 45.09, FLOOR, .04)                 # its edge is under the arch
    for z, h in ((FLOOR, .07), (45.09, .07), (49.9, .08), (48.05, .05), (43.5, .05)): half = math.sqrt(INNER ** 2 - (z - Z) ** 2) + .05 if z > 49 else 9; q(steel, max(g0, B - half), min(g1, B + half), z - h / 2, z + h / 2, .09)
    for b in (106.05, 107.71): q(steel, b - .1, b + .1, 42.9, Z + math.sqrt((INNER + .1) ** 2 - (b - B) ** 2), .16)
    for b in lines: q(steel, b - .05, b + .05, 42.9, 49.9, .12)
    for b in (109.1, 112.5): q(steel, b - .04, b + .04, 42.9, 45.09, .1)
    q(steel, 106.15, 107.61, 42.9, 46.0, .08)
    for b0, b1, z in ((100.42, g0, 49.2), (g1, 113.42, 49.2)): q(steel, b0, b1, 42.9, z, .2)
    F.block(mortar, (100.3, 113.5, -39.5, -39.0), LOW, 42.92)
    wall(N, 113.42, EAST, LOW, EASTTOP, [], -.86, flipped=True); F.block(mortar, (100.0, 100.42, -39.5, NORTH - .4), LOW, 49.0)

    # ---- the oval's front: on the verandah's own five metres, a picture window in the middle of each bay and a slot on each pier's line, over a pair of narrow windows
    M = F.wall(EAST, 0, 'E'); views = [2.4 + 5 * i for i in range(7)]; slots = [1.2, *(5.6 + 5 * i for i in range(6)), 35.2]; up, tall, dn = (47.5, 49.1), (FLOOR, 49.1), (43.7, 46.1)
    lower = [v for u in slots[1:-1] for v in (u - .6, u + .4)] + [1.1, 35.1]; L0 = -NORTH; span = -75.15 - NORTH
    wall(M, L0, L0 - span, LOW, EASTTOP, [(u, u + 1.6, *up) for u in views] + [(u, u + .4, *tall) for u in slots] + [(u, u + .6, *dn) for u in lower], -.4, flipped=True)
    at = lambda u, w, z, us=(): sash(M, -L0 - u - w, -L0 - u, *z, -.2, us, f=.05)
    for u in views: at(u, 1.6, up, (-L0 - u - .8,))
    for u in slots: at(u, .4, tall)
    for u in lower: at(u, .6, dn)
    F.block(cap, (113.62, EAST + .02, -75.15, NORTH + .02), EASTTOP - .005, EASTTOP + .06)
    L = F.wall(113.82, 0, 'E'); wall(L, SOUTH, -75.15, LOW, TOPS, [(.8, 2.2, 43.9, 45.3)], -.32, turn=1); sash(L, SOUTH + .8, SOUTH + 2.2, 43.9, 45.3, -.2)
    L.box(steel, SOUTH + .09, SOUTH + .21, LOW, 49.3, -.02, .13); L.box(steel, SOUTH + .02, SOUTH + .28, 49.3, 49.62, -.02, .22)

    # ---- the south front: a window at the verandah's end, and two deep glazed openings under one smooth lintel
    doors = (3.8, 9.4), (12.2, 16.0); wall(S, WEST, 113.82, LOW, TOPS, [(.8, 2.4, 47.1, 49.1), *((*d, 42.5, 45.3) for d in doors), (3.4, 16.4, 45.3, 45.7)], -.9)
    S.box(smooth, WEST + 3.4, WEST + 16.4, 45.31, 45.69, -.95, .0); sash(S, WEST + .8, WEST + 2.4, 47.1, 49.1, -.2)
    for (u0, u1), n in zip(doors, (4, 3)): u0 += WEST; u1 += WEST; sash(S, u0, u1, 42.5, 45.3, -.8, [u0 + (u1 - u0) * i / n for i in range(1, n)], (44.6,))
    W.box(steel, 79.2, 79.3, LOW, 46.65, -.02, .12); W.box(steel, 79.13, 79.37, 46.65, 46.95, -.02, .2)
    X = F.wall(0, -75.1, 'S'); X.relief(metal, Polygon([*arc(8.69, 112.9, 100.86), *arc(INNER, 100.86, 112.9)]), .12, -.1); X.relief(gl, Polygon([(112.6, 49.9), *arc(INNER + .08, 112.6, 101.16), (101.16, 49.9)]), .04, -.1)
    for b in (106.05, 107.71): X.box(steel, b - .07, b + .07, 49.9, 52.4, 0, .12)
    for q4 in ((WEST - .02, WEST + .3, SOUTH - .02, NORTH + .02), (WEST + .3, 100.3, NORTH - .28, NORTH + .02), (WEST + .3, 113.84, SOUTH - .02, SOUTH + .3), (113.54, 113.84, SOUTH + .3, -75.5)): F.block(cap, q4, TOPS - .005, TOPS + .045)

    # ---- the roof: a glazed lantern along the crown, and four boxes breaking through the vault
    F.block(metal, (BACK - .3, BACK - .04, -75.4, -45.4), 49.8, 49.97)
    X = F.wall(0, -39.2, 'N'); X.relief(metal, flip([(107.9, 53.02), (107.9, 53.9), (105.85, 53.75), (105.85, 53.02)]), 0, -35.9); X.relief(grey, flip([(107.97, 53.86), (107.97, 53.95), (105.78, 53.79), (105.78, 53.70)]), .05, -35.95)
    X.relief(grey, flip([(105.95, 53.01), (105.95, 53.32), (105.1, 52.98), (105.1, 52.87)]), .3, -36.0)
    for side, b, z in (('W', 105.85, 53.27), ('E', 107.9, 53.35)):
        X = F.wall(b, 0, side); e = 1 if side == 'E' else -1; k.row(X, [e * (-41.1 - 2.5 * i) for i in range(14)], lambda Y: Y.box(gl, -1.13, 1.13, z, z + .26, -.1, .03))
    for a, side in ((-39.2, 'N'), (-75.1, 'S')): X = F.wall(B, a, side); X.box(steel, -.98, .98, 53.16, 53.7, -.1, .03); X.box(gl, -.88, .88, 53.26, 53.62, -.1, .06)
    for a0, a1 in ((-45.45, -39.35), (-75.52, -69.35)):
        for side, b0, b1 in (('W', 99.97, 103.2), ('E', 110.56, 113.95 if a0 > -70 else 113.8)):
            deep = .22; F.block(cheek, (b0 + (deep if side == 'W' else 0), b1 - (deep if side == 'E' else 0), a0, a1), 49.75, 52.2); F.block(grey, (b0, b1, a0, a1), 52.15, 52.27, -.09)
            X = F.wall(b0 if side == 'W' else b1, (a0 + a1) / 2, side); h = (a1 - a0) / 2; z0 = 49.75; sl, hd = 50.3, 51.76
            for u0, u1, w0, w1 in ((-h, h, hd, 52.2), (-h, h, z0, sl), (-h, -h + .4, sl, hd), (h - .4, h, sl, hd)): X.box(metal, u0, u1, w0, w1, -deep, 0)
            if a0 < -70 and side == 'W': X.box(steel, -h + .4, h - .4, sl, hd, -deep, -.16); [X.box(metal, -h + .4, h - .4, 50.34375 + .171875 * i, 50.421875 + .171875 * i, -deep, -.05) for i in range(8)]
            else: sash(X, -h + .4, h - .4, sl, hd, -.16, (), f=.05)

    # ---- plant on the south roof, with a rail round it, and since about 2017 a platform over it
    def rails(ring, z, h=1.1, step=1.4):
        for (b0, a0), (b1, a1) in zip(ring, ring[1:]):
            n = max(1, round(math.hypot(b1 - b0, a1 - a0) / step)); t = .03
            for w in (z + h, z + h / 2): F.block(rail, (min(b0, b1) - t, max(b0, b1) + t, min(a0, a1) - t, max(a0, a1) + t), w - t, w + t)
            for i in range(n + 1): b, a = b0 + (b1 - b0) * i / n, a0 + (a1 - a0) * i / n; F.block(rail, (b - t, b + t, a - t, a + t), z, z + h - t)
    F.block(metal, (100.2, 102.4, -78.5, -76.6), 49.8, 51.3); F.block(metal, (104.2, 106.5, -78.7, -76.2), 49.8, 50.7); rails([(103.75, -76.3), (103.75, -79.1), (96.9, -79.1), (96.9, -75.6)], 49.84)
    if year > 2016:
        rails([(103.0, -76.2), (103.0, -78.9), (99.7, -78.9), (99.7, -76.2)], 51.9); F.block(metal, (99.6, 103.1, -79.0, -76.1), 51.8, 51.92)
        for b in (99.75, 101.35, 102.95):
            for a in (-78.9, -76.2): F.block(rail, (b - .06, b + .06, a - .06, a + .06), 49.84, 51.8)
    return k.out('Evan Burge Building')


def evan_burge(): return building(2027)
