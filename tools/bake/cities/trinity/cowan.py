"""Cowan (1962-65), Trinity College, named after Ronald Cowan, its third warden: four floors of rough brown brick between the lawn and Royal Parade, under a
flat metal roof, crossed by two stairs under steep slate gables. The brick is folded rather than flat. Each stair's front comes forward to a sharp edge
under its gable's apex: south of the edge a blank wall, north of it an opening the height of the building, with the landings and flights behind it and
slits through the brick above. Each end wall is splayed out past the last window to a thin edge that stands over the roof. Towards Royal Parade the
stairs are two blank slabs of brick under gabled parapets. It was built in two stages, the north one (to just south of the lawn front's eighth window)
first. New windows in 2015-16. No architect is named in any source found: the university's archives hold a registrar's file, "Trinity College: Extensions",
1960-64 (UMA-IT-000104999), and the college's its drawings (TA 001/S12), which should.

Sources, and what each gave
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): the walls' planes, the ridges, slopes, eaves and parapets, the folds in the stairs' fronts, the ground; and,
    in the points' own colours, where there is glass. Windows were looked for by trying every spacing against the points: on the lawn front that finds the spacing
    the photographs show, and on the west front the same spacing in the same places, no windows in the west slabs, and one column in each end.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 815060: the plan. Its lawn front is the eaves'; the wall is 0.5 m behind.
  "cowan-building" on the college's page "The Third Warden" (trinity-college.shorthandstories.com): the lawn front, square on, 2560 pixels. The west parapets
    show behind the gables, which fixes the camera (b 55, a -16.24, 43.4 m AHD, 5280 pixels to a metre at a metre); everything on that front is read through it.
  The college's Flickr album "2016 Cowan Refurbishment": close views of the brick, eaves, downpipes, balustrades and the stairs' treads on their steel strings; the lawn
    front before 2016, from the north-east and south-east; two views of the first stage, and one of it building.
  "1965_cowan_mm-003072" on the college's timeline: the north end's splay. "about-campus.png" on the college's site: the north end and the roof from the air.
  A street photograph by eneerhut on Mapillary, 9 December 2018 (CC BY-SA 4.0), from Royal Parade: through the elms, a blank brick slab with slates above it. Too hidden
    to measure, but it bears out the survey.
  Looked at and measured from, nothing copied. Also looked at: cowan.jpg (the lawn front at dusk, the lower landings lit).

Each face, from the survey and photographs (a = metres along the frame; every window 1.13 by 1.61 m, sills at 42.08, 44.74, 47.40, 50.05)
  Lawn (b -18.46): south of the stairs 4 columns, a -38.4 to -31.4, 2.33 apart; between them 8, -23.8 to -9.95, 1.973 apart; north 4, -2.4 to 4.6, 2.32 apart. Downpipes
    between the 2nd and 3rd of each four, and the 2nd and 3rd from each end of the eight. Stairs: ridges at a -27.59 and -6.20, the fold beneath them 0.9 m forward, the
    opening 2.24 m wide; landings at 43.88, 46.55, 49.20; 21 slits, 6 to 1 in a column; two steps before the south stair only.
  Blinds are drawn in many rooms in the photographs; which ones here is made up, and it is what keeps some windows dark at night.
  Royal Parade (b -27.74): the same columns. Slabs 6.2 m wide and 3.3 m forward, blank. North end: one column at b -21.15. South end: one dark strip from floor to floor at -23.15, where the
  corridor ends: 28 dark points of the survey in 1.3 m and none in the rest of the wall, between the floors as well as at them. A view of 1976 (MM 004995) has the wall in
  shade and shows nothing on it, so nothing pale.

Accuracy. The lawn front is within 0.1 m of its photograph, one pixel (0.05 m) of a colour view of 1976 from the south-east (MM 004995), and 2 pixels (0.05 m) of a view of 1965 from the south that nothing was measured from, but for the north gable's
apex, 0.15 m. West front: planes to 0.1 m, windows to about 0.2 m. No clear photograph of it was found: the elms hide it.
Estimated: that the west windows match the lawn front's in size and level; the west downpipes; the glazing down the slabs' sides, where the survey has dark points from
floor to floor but no pattern; the west corners' splays (the survey has the end walls standing 0.6 m out, not their shape); whether the north end has a window in
the 2 m behind its cypress; the grey units' distance from the edge; how the flights turn behind the blank wall; and which lamps are lit at night.
Left out: the brick's roughness, the flag, cameras and signs on the walls, bicycles, bins and hedges. The map's ground is smoothed, and about 0.5 m
lower here than the survey's: the two steps before the south stair are drawn as five, and the level door of the north one has a ramp, to reach it. Over the 15,000 triangles first allowed, by the stairs.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import GLASS, LIT, PAINT
from cities.sydney_landmarks import Mesh, UP
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 56.6, (-31.8, -15.6, -40.6, 6.8), 23000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

E0, W0, N0, S0 = -18.46, -27.74, 6.34, -40.12                       # the four walls' planes
EAVE, TAN_ = 51.87, 1.207                                           # the gutters' tops, and the gables' slope
RIDGES = (-6.20, -27.59)                                            # the two stairs' ridges, along b; each stair is the same drawing moved
RIDGE, FOLD, TIP, BACK = 55.745, -17.55, -17.8, -31.0                # the ridges' level; the stair front's fold; the end walls' edges; the west blocks' fronts
L0, R0 = -3.2, 2.8                                                  # the folded front, from its ridge
SLOT, JAMB = .06, 2.30                                              # the open half of it
SILL, HEAD, HALF = (42.08, 44.74, 47.40, 50.05), 1.61, .565         # the windows
FLOORS = (41.25, 43.88, 46.55, 49.20)
STAGE = -25.25                                                      # the end wall of the first stage of 1962
GROUND = 39.6                                                       # the walls' feet: the map's ground is as low as 40.0 at the south-west corner


def cowan(): return building().out('Cowan')


def building(year=2027):
    """The building as it stood in a year, in a Kit: its first stage alone before 1965 (which ends at STAGE, the north jamb of the south stair to come), and its first windows before
    2015. cowan_past.py draws from this, so that whatever has survived is the same geometry."""
    k = Kit(); F = k.F; whole, now = year >= 1965, year >= 2015; ridges, s0 = RIDGES if whole else RIDGES[:1], S0 + .35 if whole else STAGE - .4      # s0: where the roof stops
    brick, pale, frame, sill, slate = k.c('#886c55'), k.c('#c3b9a8'), k.c('#22272f'), k.c('#a39a8c'), k.c('#665d57')
    black, cream, metal, steel, pipe = k.c('#2b2f33'), k.c('#c4b591'), k.c('#94979a'), k.c('#dcdedd'), k.c('#50534f')
    cope, blind, white, curtain = k.c('#8b7962'), k.c('#75889c'), k.c('#cfcfca'), k.c('#a5a295')
    door, hall, soffit, tread = k.p('#a9abad', PAINT), k.p('#7d6547', PAINT), k.p('#b9a67c', PAINT), k.c('#a9a69c')
    concrete, lamp = k.c('#8d8a84'), k.p('#ffe2a8', LIT)

    def slab(m, ring, top, t):
        """A sheet t thick on a ring of (b, a) whose upper side is at top(b, a)."""
        o = Mesh(); F.extrude(o, Polygon(ring), 0, 1); v, f = o.arrays(); d = v - F.O; b, a = d @ F.B, d @ F.A; v = v.copy()
        v[:, 2] = [top(x, y) - t * (1 - z) for x, y, z in zip(b, a, v[:, 2])]; m.add(v, f)

    front = lambda u: E0 + (FOLD - E0) * ((u - L0) / (.03 - L0) if u < .03 else (R0 - u) / (R0 - .03))     # the folded front's plane, u from its ridge
    def splay(s):
        """An end wall with its two splayed edges, for s = 1 north, -1 south."""
        a1 = N0 if s > 0 else -S0; q = [(E0, a1 - 1.1), (TIP, a1 - .36), (TIP, a1), (W0 - .66, a1), (W0 - .66, a1 - .36), (W0, a1 - 1.1)]; return Polygon([(b, s * a) for b, a in q])

    # ---- the body: a core, with a skin of brick before it that the windows are cut through
    core = rect(W0 + .14, (S0 if whole else STAGE) + .14, E0 - .14, N0 - .14)
    for s in (1, -1)[:1 + whole]: core = core.union(splay(s).intersection(rect(-40, S0 + .14, 0, N0 - .14)))
    for r in ridges:
        core = core.union(Polygon([(E0 - .3, r + L0), (E0, r + L0), (FOLD, r + .03), (E0, r + R0), (E0 - .3, r + R0)])).union(rect(BACK, r - 3.1, W0 + .3, r + 3.1))
        t = .36; void = Polygon([(-22, r - 2.75), (front(-2.75) - t, r - 2.75), (front(0) - t, r + SLOT), (-17, r + SLOT), (-17, r + JAMB), (-22, r + JAMB)]); core = core.difference(void)
    F.extrude(brick, core.simplify(.001), GROUND, 51.72)
    def skin(W, u0, u1, cols, rooms=True):
        # whole bands between the floors and a pier between each two windows: one outline with holes in it is cut into long slivers, which the bake's rounding tilts and the sun finds
        levels = [GROUND, *(x for z in SILL for x in (z, z + HEAD)), 51.74]; piers = [u0, *(x for u in sorted(cols) for x in (u - HALF, u + HALF)), u1]
        for z0, z1 in zip(levels[::2], levels[1::2]): W.box(brick, u0, u1, z0, z1, -.2, 0)
        for z in SILL:
            for a0, a1 in zip(piers[::2], piers[1::2]):
                if a1 - a0 > .02: W.box(brick, a0, a1, z, z + HEAD, -.2, 0)
        k.row(W, cols, (column if now else old) if rooms else lambda X: column(X, frame))
        for i, u in enumerate(cols if rooms else ()):                                                           # blinds: down in some rooms, half down in others, at no one's choosing
            for j, z in enumerate(SILL):
                h = (i * 41 + j * 67 + round(abs(W.O[0])) * 13 + len(cols) * 29) % 100; lo = z + .15 if h < 40 else z + .8 if h < 58 else None
                if lo and not now: k.at(W, u).box(curtain, -HALF + .08 if h < 40 else .04, HALF - .08, z + .1, z + HEAD - .1, -.17, -.07)     # before then, white curtains
                elif lo: k.at(W, u).box(blind, -HALF + .09, HALF - .09, lo, z + HEAD - .09, -.15, -.06)
    def column(X, sill=sill):
        for z in SILL:
            o = rect(-HALF, z, HALF, z + HEAD); X.relief(frame, o.difference(rect(-HALF + .1, z + .17, HALF - .1, z + HEAD - .1)), -.03, -.2); X.box(k.gl, -HALF + .08, HALF - .08, z + .15, z + HEAD - .08, -.2, -.09); X.box(sill, -HALF, HALF, z - .05, z + .02, -.1, .05)
    def old(X):
        """The first windows: white frames, two sashes with an upright between them, set deeper in the brick."""
        for z in SILL:
            o = rect(-HALF, z, HALF, z + HEAD); X.relief(white, o.difference(rect(-HALF + .07, z + .08, HALF - .07, z + HEAD - .07)), -.03, -.2); X.box(white, -.04, .04, z + .07, z + HEAD - .06, -.2, -.04)
            X.box(k.gl, -HALF + .06, HALF - .06, z + .07, z + HEAD - .06, -.2, -.105); X.box(cope, -HALF, HALF, z - .06, z + .02, -.1, .04)
    n, s_ = RIDGES
    north, south, middle = [n + 3.82 + 2.32 * i for i in range(4)], [s_ - 3.84 - 2.33 * i for i in range(4)], [-9.95 - 1.973 * i for i in range(8)]
    runs = ((n + R0, N0 - 1.1, north), (s_ + R0, n + L0, middle), (S0 + 1.1, s_ + L0, south)); pipes = [(north[1] + north[2]) / 2, middle[1] - .9865, middle[5] - .9865, (south[1] + south[2]) / 2]
    east, west = F.wall(E0, 0, 'E'), F.wall(W0, 0, 'W')
    if not whole: runs, pipes = (runs[0], (STAGE, n + L0, middle)), pipes[:3]
    for a0, a1, cols in runs: skin(east, a0, a1, cols)
    for a0, a1, cols in ((n + 3.1, N0 - 1.1, north), (s_ + 3.1 if whole else STAGE, n - 3.1, middle), (S0 + 1.1, s_ - 3.1, south))[:2 + whole]: skin(west, -a1, -a0, [-a for a in cols])
    skin(F.wall(0, N0, 'N'), -TIP, -W0 + .66, [21.15], False)
    if not whole: F.wall(0, STAGE, 'S').box(brick, W0, E0, GROUND, 51.74, -.2, 0)
    else: skin(F.wall(0, S0, 'S'), W0 - .66, TIP, [-23.15], False)
    for z0, z1 in () if not whole else zip([*(z + HEAD for z in SILL[:-1])], SILL[1:]): F.wall(-23.15, S0, 'S').box(frame, -HALF, HALF, z0 - .02, z1 + .02, -.1, .03)   # at the south end the corridor's windows and the panels between them make one dark strip

    # ---- the flat roof, its eaves and its gutters
    for s, z in ((1, 52.15), (-1, 52.05))[:1 + whole]:                                                     # the ends stand over it as parapets
        q = splay(s).intersection(rect(-40, N0 - .36, 0, 9) if s > 0 else rect(-40, -60, 0, S0 + .36)); F.extrude(brick, q, 51.7, z - .07); F.extrude(cope, q.buffer(.035, join_style='mitre'), z - .07, z)
    fall = lambda b, a: 52.02 - .037 * abs(b + 23.1)
    inner = lambda b, d: [q for r in ridges[::-1] for q in ((b, r - 3.2), (b + d, r - 3.2), (b + d, r + 3.2), (b, r + 3.2))]   # the sheets stop short where a gable crosses them
    slab(metal, [(-23.1, N0 - .35), (-23.1, s0), (-18.0, s0)] + inner(-18.0, -1.0) + [(-18.0, N0 - .35)], fall, .1); slab(metal, [(-23.1, N0 - .35), (-23.1, s0), (-28.2, s0)] + inner(-28.2, 1.0) + [(-28.2, N0 - .35)], fall, .1)
    for b, a0 in ((-25.2, s0), (-24.1, n + 2.8)): slab(pipe, [(b - .04, a0), (b + .04, a0), (b + .04, N0 - .35), (b - .04, N0 - .35)], lambda b, a: fall(b, a) + .05, .1)   # its joints
    for a0, a1 in ((n + 3.2, N0 - .35), (s_ + 3.2 if whole else s0, n - 3.2), (S0 + .35, s_ - 3.2))[:2 + whole]:
        F.block(black, (-18.08, -17.94, a0, a1), EAVE - .15, EAVE); F.block(cream, (E0 - .1, -18.02, a0, a1), 51.68, 51.78)
    for a0, a1 in ((n + 3.6, N0 - .35), (s_ + 3.6 if whole else s0, n - 3.6), (S0 + .35, s_ - 3.6))[:2 + whole]:
        F.block(black, (-28.28, -28.14, a0, a1), EAVE - .15, EAVE); F.block(cream, (-28.2, W0 + .1, a0, a1), 51.68, 51.78)
    if not whole: F.block(black, (-28.28, -17.94, s0 - .1, s0 + .02), EAVE - .15, EAVE); F.block(cream, (-28.2, -18.02, s0, STAGE + .1), 51.6, 51.78)   # the first stage's roof turned down over its end wall
    for W, e in ((east, 1), (west, -1)):                                                       # downpipes, each swinging back under the eaves to the wall
        def drop(X):
            X.box(pipe, -.065, .065, GROUND, 51.2, .03, .16)
            X.moved(turn=90).relief(pipe, Polygon([(.1, 51.05), (.1, 51.28), (.38, 51.58), (.38, 51.75), (.5, 51.75), (.5, 51.48), (.2, 51.16)]), .065, -.065)
        k.row(W, [e * a for a in pipes], drop)

    # ---- the two stairs
    for r in ridges: stair(k, r, slab, front, dict(brick=brick, pale=pale, slate=slate, black=black, cream=cream, door=door, hall=hall, soffit=soffit, tread=tread, concrete=concrete, lamp=lamp, frame=frame))

    # ---- what stands on the roof
    for a in (N0 - 1.12, S0 + 1.12)[:1 + whole]: F.block(pale, (E0 - .05, E0 + .035, a - .02, a + .02), GROUND, 51.7)        # a conduit beside each splay
    for q in ridges: k.turned(black, -26.0, q - .45, [(.05, 55.0), (.05, 55.95), (.08, 55.96), (.08, 56.05)], 6)   # a vent through each roof
    if not now: k.turned(steel, -18.62, -16.94, [(.04, 51.8), (.04, 55), (.02, 57.8)], 6); return k             # a thin mast, before the flagpole's platform
    a0, a1, b0, b1, z0, z1 = -19.1, -13.26, -20.3, -18.4, 51.85, 53.0                          # the flagpole's platform, at the lawn front's edge
    for z in (z1, 52.45): F.block(steel, (b1 - .03, b1 + .03, a0, a1), z - .05, z); [F.block(steel, (b0, b1, a - .03, a + .03), z - .06, z - .01) for a in (a0, a1)]
    for i in range(8): a = a0 + .03 + (a1 - a0 - .06) * i / 7; F.block(steel, (b1 - .03, b1 + .03, a - .03, a + .03), z0, z1 - .02)
    for a in (a0, a1): F.block(steel, (b0 - .03, b0 + .03, a - .03, a + .03), z0, z1)
    for z in (52.8, 52.3): F.block(steel, (b0 - .03, b0 + .03, -16.3, -14.0), z - .05, z)
    for a in (-16.3, -14.03): F.block(steel, (b0 - .03, b0 + .03, a, a + .06), z0, 52.78)
    b, a = -18.62, -16.94; k.turned(steel, b, a, [(.07, 51.8), (.06, 54.5), (.035, 56.5), (.07, 56.51), (.07, 56.6)], 6)
    for x, y in ((-.9, 0), (.1, .75), (.1, -.75)): steel.beam(k.P(b + x, a + y, 51.9), k.P(b, a, 52.85), UP, .05, .05)
    grey = k.c('#8f9596')
    for i in range(4): F.block(grey, (-20.25, -19.9, -12.31 + .345 * i, -12.01 + .345 * i), 51.95, 52.8)     # by the north stair
    for i in range(4): F.block(steel, (-24.1, -23.4, 1.3 + 1.0 * i, 1.95 + 1.0 * i), 51.95, 52.5)            # and at the north end
    F.block(grey, (-23.85, -23.0, -3.75, -2.9), 51.9, 52.75); F.block(steel, (-24.15, -23.8, -4.25, -3.9), 53.0, 53.55); F.block(steel, (-26.0, -25.6, -4.5, -4.1), 53.1, 53.7)   # a hatch and two cowls on the slates
    steel.beam(k.P(-24.1, -3.8, 52.98), k.P(-25.6, -4.1, 53.34), UP, .07, .07)
    for a in (-23.6, -10.3): F.block(black, (-18.75, -18.45, a - .2, a + .2), 51.9, 52.3)                     # floodlights, for the lawn

    # ---- at the foot of the lawn front
    W = F.wall(front(-1.6), n - 1.6, 90 + math.degrees(math.atan((FOLD - E0) / (.03 - L0)))); W.box(k.c('#8b837b'), -1.45, -.2, 40.2, 42.5, -.1, .42); W.box(black, -.84, -.81, 41.0, 42.42, .3, .44)
    F.block(black, (-17.2, -17.12, -15.2, -14.1), 41.85, 42.03)
    for a in (-15.1, -14.2): F.block(black, (-17.19, -17.13, a - .03, a + .03), 40.2, 41.9)
    return k


def stair(k, r, slab, front, c):
    """One stair, its ridge along a = r: the roof, the folded front to the lawn, the flights inside it, and the blank block to the west."""
    F = k.F; brick, black, cream = c['brick'], c['black'], c['cream']; top = lambda b, a: RIDGE - TAN_ * abs(a - r); K = (FOLD - E0) / (.03 - L0), (E0 - FOLD) / (R0 - .03)
    verge = lambda u: front(max(L0, min(R0, u))) + .5                                          # the roof's edge keeps half a metre before the folded front
    for s in (-1, 1):
        e = 3.24; q = [(-30.9, r), (verge(0), r), (verge(s * e), r + s * e), (-28.24, r + s * e), (-28.24, r + s * 3.62), (-30.9, r + s * 3.62)]; slab(c['slate'], q, top, .12)
        slab(c['pale'], [(-30.8, r), (verge(0) - .05, r), (verge(s * .16) - .05, r + s * .16), (-30.8, r + s * .16)], lambda b, a: top(b, a) + .045, .1)
        edge = lambda d: [(verge(0) + d, r), (verge(s * e) + d, r + s * e)]; slab(black, edge(.05) + edge(-.07)[::-1], lambda b, a: top(b, a) + .04, .17)
        slab(cream, edge(-.03) + [(front(s * e if s < 0 else R0) - .1, r + s * e), (FOLD - .1, r)], lambda b, a: top(b, a) - .12, .2)
        F.block(black, (-30.85, -28.2, r + s * 3.68 - .07, r + s * 3.68 + .07), 51.17, 51.32); F.block(cream, (-30.75, -28.2, min(r + s * 3.05, r + s * 3.62), max(r + s * 3.05, r + s * 3.62)), 51.05, 51.15)
    # the gable over the folded front; its north half hangs over the opening, pierced by upright slits
    for s, u0, u1 in ((-1, L0, .03), (1, .03, R0)):
        g = K[0] if s < 0 else K[1]; h = math.hypot(1, g); W = F.wall(front(u0), r + u0, 90 + math.degrees(math.atan(g))); z = lambda u: RIDGE - .12 - TAN_ * abs(u)
        W.relief(brick, Polygon([(0, 51.68), ((u1 - u0) * h, 51.68), ((u1 - u0) * h, z(u1)), (0, z(u0))]), 0, -.3)
        if s > 0:
            for i in range(6):
                for j in range(i, 6): X = k.at(W, (.235 + .46 * i) * h); X.box(c['frame'], -.016, .016, 54.48 - .515 * j, 54.75 - .515 * j, -.1, .016)
    # the west block: a blank front to Royal Parade, its gable a parapet over the slates, and windows down both its sides
    W = F.wall(BACK, r, 'W'); up = lambda u, d: RIDGE + d - TAN_ * abs(u)
    W.relief(brick, Polygon([(-3.1, 50.7), (3.1, 50.7), (3.62, 51.1), (3.62, up(3.62, .1)), (0, up(0, .1)), (-3.62, up(3.62, .1)), (-3.62, 51.1)]), 0, -.3)
    W.relief(c['pale'], Polygon([(-3.66, up(3.66, -.02)), (0, up(0, -.02)), (3.66, up(3.66, -.02)), (3.66, up(3.66, .3)), (0, up(0, .3)), (-3.66, up(3.66, .3))]), .06, -.36)
    for s, side in ((-1, 'S'), (1, 'N')):
        X = F.wall(-29.3, r + s * 3.1, side); X.box(c['frame'], -.95, .95, 41.9, 50.95, -.1, .07)
        for z in SILL:
            for u in (-.47, .47): X.box(k.gl, u - .41, u + .41, z + .1, min(z + HEAD, 50.85), 0, .1)
    # inside: landings edged in dark brick, two flights between each and the next, and the doors
    jw = r + JAMB; a0 = r - 2.75; lid = Polygon([(-22, a0), (front(-2.75) - .3, a0), (front(0) - .3, r + SLOT), (front(SLOT) - .05, r + SLOT), (front(JAMB) - .05, jw), (-22, jw)]); F.extrude(c['concrete'], lid, GROUND, FLOORS[0]); F.block(c['hall'], (-22.05, -21.94, a0, jw), FLOORS[0], 51.7)
    F.extrude(c['soffit'], lid, 51.62, 51.74)
    g = K[1]; h = math.hypot(1, g); W = F.wall(front(SLOT), r + SLOT, 90 + math.degrees(math.atan(g))); w = (JAMB - SLOT) * h
    for z in FLOORS[1:]:
        floor = Polygon([(-19.0, r - .3), (front(-.3) - .3, r - .3), (front(0) - .3, r + SLOT), (front(SLOT) - .02, r + SLOT), (front(JAMB) - .02, jw), (-22, jw), (-22, r + .95), (-19.0, r + .95)]); F.extrude(c['soffit'], floor, z - .2, z - .07); F.extrude(c['concrete'], floor, z - .08, z - .01)
        F.block(c['soffit'], (-19.25, -19.0, r + .95, jw), z - .42, z - .1); W.box(black, 0, w + .08, z - .18, z, -.2, .09)
        W.box(black, 0, w, z + 1.03, z + 1.08, 0, .05); n = 20; k.row(W, [.03 + (w - .06) * i / (n - 1) for i in range(n)], lambda X: X.box(black, -.0125, .0125, z - .12, z + 1.04, .01, .04))
    D = F.wall(-21.94, r, 'E')
    for i, z in enumerate(FLOORS): D.box(c['door'], 1.08, 2.12, z, z + 2.1, -.05, .1); D.box(c['frame'], 1.03, 2.17, z + 2.1, z + 2.16, -.05, .14); D.box(black, 1.16, 1.2, z + .95, z + 1.25, .05, .16)
    for z in (*(z - .2 for z in FLOORS[1:]), 51.62): F.block(c['lamp'], (-20.3, -20.05, r + 1.3, r + 1.75), z - .09, z + .02)
    for lo, hi in zip(FLOORS, FLOORS[1:]):
        mid = (lo + hi) / 2; run, n = 2.2, 8; F.block(c['concrete'], (-21.94, -18.95, a0 + .02, r - 1.06), mid - .16, mid)
        for b, za, zb, s in ((-20.95, lo, mid, -1), (-19.62, mid, hi, 1)):                     # the lower flight climbs south at the back, the upper one north before it
            S = F.wall(b, r + .04, 'E'); rise = (zb - za) / n; x0 = -s * run / 2
            S.relief(black, Polygon([(x0, za - .3), (-x0, zb - .3), (-x0, zb - .06), (x0, za - .06)]), .08, -.08)
            for i in range(1, n): u = x0 + s * run * i / n; S.box(c['tread'], u - .15, u + .15, za + rise * i - .07, za + rise * i, -.55, .55)
            e = .5 if b < -20 else -.5; S.relief(black, Polygon([(x0, za + .95), (-x0, zb + .95), (-x0, zb + 1.0), (x0, za + 1.0)]), e + .025, e - .025)
            for i in range(1, n): u = x0 + s * run * i / n; S.box(black, u - .0125, u + .0125, za + rise * i - .02, za + rise * i + .97, e - .0125, e + .0125)
    X = W.moved(u=w / 2 - .02).moved(turn=90); out = w / 2 + .12                                # from the door out to the map's ground, half a metre below the survey's here
    if r < -20: n = 5; X.relief(c['concrete'], Polygon([(-.3, GROUND), (-.3, FLOORS[0] - .01)] + [q for i in range(n) for q in ((.5 + .33 * i, FLOORS[0] - .01 - .16 * i), (.5 + .33 * i, FLOORS[0] - .17 - .16 * i))][:-1] + [(.5 + .33 * (n - 1), GROUND)]), out, -out)
    else: X.relief(c['concrete'], Polygon([(-.3, GROUND), (-.3, FLOORS[0] - .01), (.12, FLOORS[0] - .01), (1.7, 40.58), (1.7, GROUND)]), out, -out)
