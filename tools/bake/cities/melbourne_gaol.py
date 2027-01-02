"""The Old Melbourne Gaol, Russell Street (Public Works Department, in stages from 1841 to 1864): hand-built as painted pieces (cities/painted.py).

What is left of a prison that once filled the block: the eastern half of the second cell block, three floors of cells under one long roof, with a
glazed lantern over the crossing where it was cut off; the chapel, an arm running north from the crossing, its far end a tall front with pilasters, a round-headed
door and a stone bellcote; the two-storey ranges round the entrance court that the chapel closes, joined to it by curved walls with arches through them;
and the walls of the exercise yard to the south, with the gate on Russell Street. All of it is bluestone, rock-faced below and squarer
above, pointed in pale mortar. Ned Kelly was hanged here in 1880.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): every wall's line, the eaves at 44.1 m AHD and the ridges at 47.1, the lantern, the
    bellcote's top at 47.9 (47.4 drawn, from the photograph), the entrance ranges' eaves and ridges, the yard walls' heights and the gate's place.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 815346 (the cells and chapel) and 800343 (the entrance ranges): the plans.
  Wikimedia Commons, for measurement only.
    "Old Melbourne Gaol.jpg" (CC BY-SA 2.5 au): the south wall. Its camera was solved from the roof's surveyed points, and its rows of windows then come out level to 0.05 m.
    "Old Melbourne Gaol, Melbourne Australia (4556916251).jpg" (CC BY-SA 2.0): the east end and its lodge, nearly square on.
    "RMITSpiritualCentreCityCampus.jpg" (public domain): the chapel's front and the curved walls, square on.
    "RMITAlumniCourtGates.jpg" (public domain) and "Old Melbourne Gaol - www.joyofmuseums.com - exterior 2.jpg" (CC BY-SA 4.0): the gate; the crossing's gable.
    "Old Melbourne Gaol aerial 1922.jpg" (public domain): the chapel's east side, and the entrance ranges with their windows and chimneys.
  Victorian Heritage Database, place 796, as quoted in search results: built in stages between 1841 and 1864 by the Public Works Department, all of it
    bluestone; the cell block, chapel, entrance buildings and courtyard survive. Sources differ on when it closed (1923 to 1929).

How sure. Measured to about 0.2 m: the walls, eaves and ridges; the south wall's windows, seventeen cells 2.19 m apart on each of three floors, and the lowest row's last, which
brickwork hides, by their spacing. To about 0.3 m, from photographs: the two end fronts. Likely: the windows of the entrance ranges and the chapel's
east side, from the aerial of 1922, and the glazing along the cell block's ridge. A guess: the cell block's north wall, drawn as the south one is, the
chapel's west side, drawn as its east, the west gable, and the windows of the entrance ranges' north and west fronts, which no photograph shows (the two
bays that stand forward on the north are left blank). The bluestone's courses are the app's paint (painted.BLUESTONE, 280 mm high, counted on the chapel's front, where the pointing is pale; the cells' wall is darker and its joints hardly show); the stones over
each window are not drawn apart. Left out: the shelter on the yard's lawn, pipes, signs, lamps, and the boards over some top windows.

Not yet drawn: the prison as it was before its western half and outer yards came down, for which the 1922 aerial is good evidence.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, BLUESTONE, SEAMED, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, segment
from cities.melbourne_gpo import arch, rim
from cities.sydney_landmarks import UP

AT = (144.96518, -37.807851); AXIS = 339.5                         # +b along the cell block to Russell Street, +a to the entrance court
W0, E0, S0, N0 = -24.35, 24.3, -5.95, 6.35                          # the cell block's walls
CW, CE, CN = -24.6, -11.2, 28.3; MID, AX = -17.95, .2                # the chapel's arm, and the two ridges' lines
CELLS = [-12.0 + 2.186 * i for i in range(17)]                      # the cells' windows along the south wall
ROWS = ((35.43, 36.0, 36.14, .34), (38.95, 39.5, 39.62, .32), (42.1, 42.75, 42.92, .33))   # each floor's: sill, springing, crown, half width
EAVES, RIDGE, GROUND = 44.1, 47.15, 28.6


def old_melbourne_gaol():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    st, dark, trim, bar = p('#787775', BLUESTONE), p('#5a5958', BLUESTONE), p('#5c5b5b', DARK), p('#a9a69c', DARK)                 # the chapel and entrance, pale-pointed; the cells, darker and close-jointed
    glass, wards, panes, light_ = p('#28303a', GLASS), p('#2c343a', GLASS), p('#2a3036', GLASS), p('#59636c', DARK)                # the cells', the ranges', the chapel's tall windows, and the roof light
    iron, slate, board, cream, conc, sash, green, gate = p('#a9a79c', DARK), p('#5d6269', DARK), p('#7f9083', DARK), p('#c9bfa6', DARK), p('#a5a299', DARK), p('#d2cfc6', DARK), p('#7d9576', DARK), p('#4b4f50', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z

    def opening(W, u, z0, spring, crown, hw, bars=4, d=0.0, kind='cell', m=None):
        """A barred window's inside: the glass, the head under its flat or round arch, and the bars."""
        m = m or dark; W.box(panes if kind == 'round' else glass, u - max(hw, .42), u + max(hw, .42), z0 - .05, crown + .05, d - .7, d - .3)
        hole = arch(u, z0 - 1, spring, hw, 9) if kind == 'round' else segment(u, z0 - 1, spring, crown, hw, 5); W.relief(m, rect(u - hw - .01, spring - .02, u + hw + .01, crown + .2).difference(hole), d, d - .5)
        for i in range(bars): x = u - hw + (i + 1) * 2 * hw / (bars + 1); W.box(bar, x - .015, x + .015, z0, crown - .01, d - .16, d - .12)
        for i in range(1, 2 if kind == 'cell' else 6): z = z0 + (spring - z0) * i / (2 if kind == 'cell' else 6); W.box(bar, u - hw, u + hw, z - .018, z + .018, d - .13, d - .1)
    def wall(W, u0, u1, z0, z1, rows, d=0.0, deep=.5, m=None):
        """A wall from u0 to u1 in blocks round its openings. rows, from the foot up: (the openings' middles, sill, head, half width); a head is where
        solid wall begins again over the whole row."""
        m = m or dark; z = z0
        for us, lo, hi, hw in rows:
            W.box(m, u0, u1, z, lo, d - deep, d); x = u0
            for u in sorted(us): W.box(m, x, u - hw, lo, hi, d - deep, d); x = u + hw
            W.box(m, x, u1, lo, hi, d - deep, d); z = hi
        W.box(m, u0, u1, z, z1, d - deep, d)
    def cells(W, us, u0, u1, z0, rows=ROWS):
        wall(W, u0, u1, z0, 43.35, [(us, s, c + .2, hw) for s, _, c, hw in rows])
        for s, sp, c, hw in rows:
            for u in us: opening(W, u, s, sp, c, hw); W.box(trim, u - hw - .16, u + hw + .16, s - .22, s + .03, -.2, .07)
    def cornice(W, u0, u1, e0=0, e1=0, z=EAVES, m0=None):
        """The eaves' stone cornice over a plain band; e0, e1: 1 where it turns a corner, each course running on by its own projection."""
        for m, a, b, o in ((m0 or dark, z - .78, z - .46, .03), (trim, z - .46, z - .36, .12), (trim, z - .36, z - .14, .3), (trim, z - .14, z, .5)): W.box(m, u0 - (o if e0 else 0), u1 + (o if e1 else 0), a, b, -.55, o)
    def pilaster(W, u, hw, z0, z1, d=.14): W.box(dark if W is E else st, u - hw, u + hw, z0, z1, -.2, d); W.box(trim, u - hw - .05, u + hw + .05, z0, z0 + .28, -.2, d + .06); W.box(trim, u - hw - .05, u + hw + .05, z1 - .22, z1, -.2, d + .06)
    def chimney(b, a, z0, z1, h=.42, m=None): F.block(m or dark, (b - h, b + h, a - h, a + h), z0, z1 - .28); F.block(trim, (b - h, b + h, a - h, a + h), z1 - .28, z1 - .16, .1); F.block(trim, (b - h, b + h, a - h, a + h), z1 - .16, z1, .22)

    # ---- the cell block: its long walls, the roof with its ridge light, and the east end with the lodge
    S, N, E = F.wall(0, S0, 'S'), F.wall(0, N0, 'N'), F.wall(E0, 0, 'E'); J = -13.1                                    # J: where the crossing's own wall begins
    cells(S, CELLS, J, E0 - .9, GROUND); cells(N, [-b for b in CELLS[1:]], -(E0 - .9), -CE + .1, GROUND)
    for W, u0, u1, e0, e1 in ((S, J, E0, 0, 1), (N, -E0, -CE, 1, 0)):
        cornice(W, u0, u1, e0, e1); x = (E0 - .9, E0) if W is S else (-E0, -E0 + .9); W.box(dark, *x, GROUND, EAVES - .78, -.5, .14); W.box(trim, x[0] - .05, x[1] + .05, EAVES - 1.0, EAVES - .78, -.3, .2)
    e = 24.85; hip = 19.0
    loft(iron, [[at(*q, EAVES - .02) for q in ((-11.75, S0 - .5), (e, S0 - .5), (e, N0 + .5), (-11.75, N0 + .5))], [at(*q, RIDGE) for q in ((-11.75, AX - .02), (hip, AX - .02), (hip, AX + .02), (-11.75, AX + .02))]])
    for s in (-1, 1):                                                                                                              # the light on each side of the ridge
        k = (RIDGE - EAVES) / (abs(S0) + .5 + AX if s < 0 else N0 + .5 - AX); q = lambda o, r: (AX + s * o, RIDGE - k * o + r); (a0, z0), (a1, z1) = q(.25, .12), q(1.35, .12); (a2, z2), (a3, z3) = q(1.35, -.2), q(.25, -.2)
        loft(light_, [[at(b, a, z) for a, z in ((a0, z0), (a1, z1), (a2, z2), (a3, z3))] for b in (-8.0, 14.0)])
        for i in range(12): b = -8.0 + 2 * i; loft(slate, [[at(x, a, z + .05) for a, z in ((a0, z0), (a1, z1), (a2, z2), (a3, z3))] for x in (b - .05, b + .05)])
    F.block(slate, (-13.5, hip, AX - .16, AX + .16), RIDGE - .1, RIDGE + .1)
    Z = 38.75; um = AX - .1                                                                                                          # u is a on this end; its middle is the ridge's
    wall(E, S0, N0, GROUND, 43.35, [([um - .68, um + .68], 38.95, 42.6, .44)])
    for s in (-1, 1): opening(E, um + s * .68, 38.95, 41.95, 42.39, .44, 5, 0, 'round'); E.relief(trim, rim(um + s * .68, 41.95, .46, .8, 9), .04, -.1); pilaster(E, um + s * 2.15, .36, Z, EAVES - .78); pilaster(E, um + s * 5.75, .4, Z, EAVES - .78)
    E.box(trim, um - 1.75, um + 1.75, 38.68, 38.98, -.2, .08); cornice(E, S0, N0, 1, 1)
    for s in (-1, 1): chimney(E0 - 1.0, um + s * 2.15, EAVES - .3, 45.75)
    for b0, b1, a0, a1 in ((E0 - .1, 28.15, S0, N0), (28.0, 28.6, -2.7, 2.6)):
        F.block(st, (b0, b1 + .1, a0 - .1, a1 + .1), GROUND, 34.2)
    L = F.wall(28.15, 0, 'E'); wins = [(-3.72, .36), (4.02, .36)]; mids = [(-.78, .38), (.66, .38)]
    wall(L, S0, -2.7, 34.2, 37.25, [([wins[0][0]], 34.55, 36.45, .36)], m=st); wall(L, 2.6, N0, 34.2, 37.25, [([wins[1][0]], 34.55, 36.45, .36)], m=st); wall(L, -2.7, 2.6, 34.2, 37.25, [([m for m, _ in mids], 34.55, 36.45, .38)], d=.45, m=st)
    for us, d in ((wins, 0), (mids, .45)):
        for u, hw in us:
            L.box(glass, u - .45, u + .45, 34.5, 36.5, d - .75, d - .3); L.box(trim, u - hw - .05, u + hw + .05, 34.4, 34.58, d - .2, d + .04)
            for i in range(5): x = u - hw + (i + .5) * 2 * hw / 5; L.box(bar, x - .016, x + .016, 34.55, 36.45, d - .15, d - .11)
            L.box(bar, u - hw, u + hw, 35.48, 35.56, d - .3, d - .16)
    for W, u0, u1 in ((F.wall(0, S0, 'S'), E0, 28.15), (F.wall(0, N0, 'N'), -28.15, -E0)): W.box(st, u0, u1, 34.2, 37.25, -.5, 0)
    F.block(st, (E0, 27.7, S0 + .3, N0 - .3), 34.0, 37.3)
    for o, z0, z1 in ((.05, 37.25, 37.4), (.22, 37.4, 37.58), (.4, 37.58, 37.8)): F.block(trim, (E0, 28.15 + o, S0 - o, N0 + o), z0, z1); F.block(trim, (28.0, 28.6 + o, -2.7 - o, 2.6 + o), z0, z1 + .004)
    F.block(st, (27.55, 28.0, S0 + .1, N0 - .1), 37.8, 38.2); F.block(st, (27.9, 28.45, -2.6, 2.5), 37.8, 38.45); loft(slate, [[at(b, a, 37.78) for b, a in ((E0, S0 + .4), (27.55, S0 + .4), (27.55, N0 - .4), (E0, N0 - .4))], [at(b, a, z) for b, a, z in ((E0, S0 + 2.4, 38.7), (E0 + .1, S0 + 2.4, 38.7), (E0 + .1, N0 - 2.4, 38.7), (E0, N0 - 2.4, 38.7))]])

    # ---- the crossing: a boarded gable over each cut-off side, and the lantern
    side = lambda W, us, u0, u1: (wall(W, u0, u1, GROUND, 43.3, [(us, 34.95, 36.3, .34), (us, 38.6, 39.6, .34), (us, 42.0, 42.95, .34)]), [(opening(W, u, s, c - .14, c - .02, .34), W.box(trim, u - .5, u + .5, s - .2, s + .03, -.2, .07)) for u in us for s, c in ((34.95, 36.2), (38.6, 39.45), (42.0, 42.85))])
    side(S, [-22.3, -19.85, -17.3, -14.75], W0, J); S.box(gate, -18.95, -18.15, 33.6, 35.9, -.3, .03)
    WW = F.wall(W0, 0, 'W'); wall(WW, -N0, -S0, GROUND, 43.3, [])
    for W, c in ((S, MID), (WW, -AX)):
        half = 6.15; W.box(p('#8d6450', DARK), c - half + .15, c + half - .15, 43.3, 43.42, -.4, .02); W.relief(board, Polygon([(c - half + .2, 43.42), (c + half - .2, 43.42), (c + half - .2, EAVES - .05), (c, RIDGE - .12), (c - half + .2, EAVES - .05)]), -.02, -.35)
        for i in range(1, 24): u = c - half + .2 + i * (2 * half - .4) / 24; W.box(trim, u - .012, u + .012, 43.45, RIDGE - .2 - abs(u - c) * (RIDGE - EAVES) / half, -.1, .0)
        for s in (-1, 1): W.relief(trim, Polygon([(c, RIDGE + .05), (c + s * (half + .6), EAVES - .25), (c + s * (half + .6), EAVES - .5), (c, RIDGE - .2)]), .5, -.1)
    loft(slate, [[at(b, a, z) for b, z in ((MID - 6.3, EAVES), (MID + 6.75, EAVES - .2), (MID + .03, RIDGE + .03), (MID - .03, RIDGE + .03))] for a in (S0 + .1, N0 + .1)])
    loft(slate, [[at(b, a, z) for a, z in ((AX - 5.95, EAVES + .1), (AX + 5.95, EAVES + .1), (AX + .03, RIDGE + .03), (AX - .03, RIDGE + .03))] for b in (W0 + .1, MID)])
    sq = lambda m, prof: loft(m, [[at(MID + x * r, .3 + y * r, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in prof])
    sq(slate, [(5.6, 44.9), (3.1, 48.2)]); sq(cream, [(3.15, 48.15), (3.15, 48.35)]); sq(cream, [(2.45, 48.3), (2.45, 49.95)]); sq(slate, [(3.3, 49.95), (3.3, 50.08), (.05, 51.2)]); sq(trim, [(3.2, 49.85), (3.2, 49.97)])
    for s in 'SWNE':
        W = F.wall(MID, .3, s); W.box(glass, -2.3, 2.3, 48.6, 49.6, 2.0, 2.5)
        for i in range(7): u = -2.3 + i * 4.6 / 6; W.box(cream, u - .09, u + .09, 48.35, 49.9, 2.4, 2.56)
        W.box(cream, -2.45, 2.45, 48.35, 48.62, 2.4, 2.55); W.box(cream, -2.45, 2.45, 49.58, 49.9, 2.4, 2.55)

    # ---- the chapel
    X, Y = F.wall(CE, 0, 'E'), F.wall(CW, 0, 'W'); high, low = [11.1, 14.0, 16.8, 19.7, 25.9], [10.6, 13.3, 16.0, 18.9, 21.4]
    for W, sg, u0 in ((X, 1, N0), (Y, -1, N0)):
        a = sorted((sg * u0, sg * CN)); wall(W, *a, GROUND, 43.35, m=st, rows=[([sg * v for v in low], 33.8, 35.1, .45), ([sg * v for v in high], 39.75, 42.65, .6)])
        for v in low: W.box(wards, sg * v - .5, sg * v + .5, 33.8, 35.1, -.8, -.3); W.box(sash, sg * v - .45, sg * v + .45, 34.42, 34.48, -.32, -.24); W.box(trim, sg * v - .6, sg * v + .6, 33.6, 33.83, -.2, .07)
        cornice(W, *a, 0 if sg > 0 else 1, 1 if sg > 0 else 0, m0=st); W.box(trim, *a, 37.5, 37.75, -.2, .07)
        for v in (9.7, 23.8, CN - .4): pilaster(W, sg * v, .4, 37.75, EAVES - .78, .12)
    C = F.wall(-17.9, CN, 'N'); h = (CE - CW) / 2                                                                                     # the front on the court, u from its own middle
    def light(W, u):
        """One of the chapel's tall round-headed windows, its lower panes painted green."""
        W.relief(st, rect(u - .61, 41.83, u + .61, 42.67).difference(arch(u, 40, 41.85, .58)), 0, -.5); W.relief(trim, rim(u, 41.85, .6, 1.06, 9), .035, -.1); W.box(panes, u - .6, u + .6, 39.75, 42.5, -.8, -.3)
        W.box(green, u - .58, u + .58, 39.75, 41.3, -.35, -.22); W.box(trim, u - .78, u + .78, 39.52, 39.78, -.2, .1)
        for x in (-.29, 0, .29): W.box(green, u + x - .018, u + x + .018, 39.75, 42.35, -.3, -.18)
        for z in (40.25, 40.8, 41.3, 41.85): W.box(green, u - .58, u + .58, z - .018, z + .018, -.3, -.17)
    for v in high: light(X, v); light(Y, -v)
    wall(C, -h, h, GROUND, 43.35, m=st, rows=[([-2.55, 0, 2.55], 33.3, 35.25, .5), ([0], 35.25, 36.45, .78), ([-4.74, 4.74], 39.75, 42.65, .6)])
    for u in (-4.74, 4.74): light(C, u); C.relief(trim, rect(u - .62, 38.4, u + .62, 39.2).difference(rect(u - .5, 38.5, u + .5, 39.06)), .05, -.1)
    for u in (-6.35, -3.35, 3.35, 6.35): pilaster(C, u, .36, 37.35, EAVES - .78)
    C.box(trim, -h, h, 37.6, 37.78, -.2, .06); C.box(trim, -h, -1.5, 35.25, 35.66, -.3, .07); C.box(trim, 1.5, h, 35.25, 35.66, -.3, .07); cornice(C, -h, h, 1, 1, m0=st)
    for u in (-2.55, 2.55): C.box(wards, u - .5, u + .5, 33.3, 35.25, -.8, -.3); C.box(green, u - .02, u + .02, 33.3, 35.25, -.32, -.24); [C.box(green, u - .5, u + .5, z - .02, z + .02, -.32, -.23) for z in (33.8, 34.3, 34.8)]
    C.box(gate, -.5, .5, 32.0, 35.25, -.5, -.3); C.relief(st, rect(-.79, 35.64, .79, 36.47).difference(arch(0, 34, 35.66, .76)), 0, -.5); C.box(wards, -.78, .78, 35.66, 36.45, -.8, -.35); C.relief(trim, rim(0, 35.66, .78, .98, 11), .1, -.2); C.relief(st, rim(0, 35.66, 1.0, 1.6, 11), .05, -.1); C.box(trim, -.95, .95, 35.25, 35.64, -.45, .1)
    # its roof, hipped over the front; the chimneys and the bellcote, as one outline
    loft(slate, [[at(b, a, EAVES - .02) for b, a in ((CW - .5, N0), (CE + .5, N0), (CE + .5, CN + .5), (CW - .5, CN + .5))], [at(b, a, 47.05) for b, a in ((MID - .02, N0), (MID + .02, N0), (MID + .02, 22.6), (MID - .02, 22.6))]])
    for u in (-3.35, 3.35): chimney(-17.9 - u, CN - .45, EAVES - .2, 45.15, .36)
    half = [(2.65, 44.0), (2.65, 44.3), (2.5, 44.62), (2.3, 44.68), (2.15, 44.5), (1.88, 44.57), (1.55, 44.84), (1.3, 45.2), (1.18, 45.38), (1.18, 45.76), (1.02, 45.9), (1.2, 46.2), (1.18, 46.44)]
    bell = Polygon(half + [(-u, z) for u, z in half[::-1]]).difference(arch(0, 44.38, 45.48, .4)); C.relief(st, bell, -.15, -.75)
    C.box(trim, -1.3, 1.3, 46.42, 46.56, -.9, .0); top = segment(0, 46.55, 46.78, 47.38, 1.3, 11); C.relief(trim, top, .02, -.92); C.relief(st, segment(0, 46.6, 46.78, 47.2, 1.0, 9), .06, -.5); C.box(trim, -.22, .22, 45.84, 46.4, -.8, -.05)
    for e in (-1, 1): C.box(trim, *sorted((e * .4, e * 1.24)), 45.4, 45.72, -.8, -.08)

    # ---- the curved walls from the chapel to the entrance ranges, with a glazed passage over them
    for s, (b0, b1) in ((-1, (CW, -27.1)), (1, (CE, -8.9))):
        pts = [(b0, CN - .3), (b0 + (b1 - b0) * .3, CN + .75), (b0 + (b1 - b0) * .78, CN + 3.1), (b1, CN + 5.2)]
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            ln = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, x1 - x0)); W = F.wall((x0 + x1) / 2, (y0 + y1) / 2, (90 - ang) + (90 if s > 0 else -90)); q = ln / 2 + .06
            W = W if float(W.N @ (F.A * 1.0 + F.B * (-s) * .6)) > 0 else F.wall((x0 + x1) / 2, (y0 + y1) / 2, (90 - ang) + (-90 if s > 0 else 90))
            if i == 1: W.relief(st, rect(-q, 34.6, q, 37.8).difference(segment(0, 30, 34.75, 35.35, 1.0, 7)), .25, -.25); [W.box(st, *sorted((e * 1.0, e * q)), GROUND, 34.6, -.25, .25) for e in (-1, 1)]; W.relief(trim, segment(0, 34, 34.75, 35.75, 1.3, 7).difference(segment(0, 33, 34.75, 35.37, 1.02, 7)).intersection(rect(-2, 34.76, 2, 37)), .29, .1)
            else: W.box(st, -q, q, GROUND, 37.8, -.25, .25)
            W.box(glass, -q, q, 37.8, 38.75, -.22, .18); W.box(conc, -q, q, 38.75, 38.98, -1.2, .4); n = max(1, round(2 * q))
            for j in range(n + 1): u = -q + j * 2 * q / n; W.box(gate, u - .03, u + .03, 37.8, 38.75, .1, .23)

    # ---- the entrance ranges, two storeys round the court
    EV, RD = 40.45, 42.6; lo, up = (33.3, 35.15), (37.1, 38.85)
    def range_(W, u0, u1, us, deep=.5):
        wall(W, u0, u1, GROUND, 39.75, [(us, lo[0], lo[1], .5), (us, up[0], up[1], .5)], m=st)
        for u in us:
            for a, b in (lo, up):
                W.box(wards, u - .5, u + .5, a, b, -.8, -.28); W.box(sash, u - .5, u + .5, (a + b) / 2 - .03, (a + b) / 2 + .03, -.3, -.2); W.box(sash, u - .02, u + .02, a, b, -.3, -.21); W.box(trim, u - .62, u + .62, a - .2, a + .03, -.2, .08)
                for e in (-1, 1): W.box(sash, u + e * .46 - .04, u + e * .46 + .04, a, b, -.3, -.2)
        W.box(trim, u0, u1, 36.1, 36.3, -.2, .06)
        for a, b, o in ((39.75, 40.05, .05), (40.05, 40.25, .2), (40.25, EV, .38)): W.box(trim, u0 - o, u1 + o, a, b, -.5, o)
    spread = lambda a, b, n: [a + (b - a) * (i + .5) / n for i in range(n)]
    range_(F.wall(-36.1, 0, 'W'), -64.0, -33.0, spread(-63.0, -34.0, 9)); range_(F.wall(-27.1, 0, 'E'), 33.4, 54.6, spread(34.5, 53.5, 6)); range_(F.wall(-8.9, 0, 'W'), -54.6, -33.4, spread(-53.5, -34.5, 6)); range_(F.wall(.2, 0, 'E'), 38.0, 64.0, spread(46.0, 62.5, 5))
    range_(F.wall(0, 54.6, 'S'), -27.1, -8.9, spread(-26.5, -9.5, 5)); range_(F.wall(0, 64.0, 'N'), -.2, 36.1, spread(1.0, 35.0, 10)); range_(F.wall(0, 33.0, 'S'), -36.1, -27.1, [-33.6, -29.6])
    range_(F.wall(0, 30.6, 'S'), -5.9, 2.9, [-3.2, .3]); wall(F.wall(-5.9, 0, 'W'), -33.6, -30.6, GROUND, 38.3, [], m=st); wall(F.wall(2.9, 0, 'E'), 30.6, 38.0, GROUND, 38.3, [], m=st); wall(F.wall(0, 38.0, 'N'), -2.9, -.2, GROUND, 38.3, [], m=st)
    for q in ((-35.7, -27.5, 33.4, 63.6), (-8.5, -.2, 33.4, 63.6), (-28.0, -8.0, 55.0, 63.6)): F.block(st, q, GROUND, 40.3)
    F.block(st, (-5.5, 2.5, 31.0, 38.0), GROUND, 38.3); g = .45
    for b0, b1, a0, a1 in ((-36.1, -27.1, 33.0, 64.0), (-8.9, .2, 33.0, 64.0)):
        m = (b0 + b1) / 2; loft(slate, [[at(b, a, EV - .03) for b, a in ((b0 - g, a0 - g), (b1 + g, a0 - g), (b1 + g, a1 + g), (b0 - g, a1 + g))], [at(b, a, RD) for b, a in ((m - .02, a0 + 4.4), (m + .02, a0 + 4.4), (m + .02, a1 - 4.4), (m - .02, a1 - 4.4))]])
    loft(slate, [[at(b, a, EV - .03) for b, a in ((-32.0, 54.6 - g), (-4.0, 54.6 - g), (-4.0, 64.0 + g), (-32.0, 64.0 + g))], [at(b, a, RD) for b, a in ((-31.8, 59.28), (-4.2, 59.28), (-4.2, 59.32), (-31.8, 59.32))]])
    F.frustum(slate, (-5.9 - .3, 2.9 + .3, 30.3, 38.2), (-2.5, -.5, 33.5, 37.0), 38.3, 39.6)
    for c in (-28.1, -7.7): F.block(st, (c - 3.6, c + 3.6, 63.5, 64.75), GROUND, 40.3); F.block(trim, (c - 3.6, c + 3.6, 63.5, 64.75), 40.05, EV, .3); F.frustum(slate, (c - 3.95, c + 3.95, 61.0, 65.1), (c - 1.0, c + 1.0, 60.0, 61.6), EV, 42.2)
    for b, a in ((-31.6, 38.5), (-31.6, 43.5), (-31.6, 53.0), (-4.4, 41.0), (-4.4, 53.5), (-18.0, 59.3)): chimney(b, a, 41.0, 44.0, .5)

    # ---- the exercise yard's walls, with the gate on Russell Street
    def yard(W, u0, u1, top, cap=.75, holes=()):
        """A yard wall, capped in cement where it was cut down; holes: (from, to, foot, head) cut through it in later years, framed in cement."""
        x = u0
        for a, b, z0, z1 in holes:
            W.box(dark, x, a, GROUND, top - cap, -.3, .3); W.box(dark, a, b, GROUND, z0, -.3, .3)
            if z1 < top - cap - .05: W.box(dark, a, b, z1, top - cap, -.3, .3)
            for e in ((a - .12, a + .02), (b - .02, b + .12)): W.box(conc, *e, z0, z1, -.34, .34)
            x = b
        W.box(dark, x, u1, GROUND, top - cap, -.3, .3); W.box(conc, u0, u1, top - cap, top - .2, -.27, .27); W.box(conc, u0 - .05, u1 + .05, top - .2, top, -.36, .36)
    yard(F.wall(24.0, 0, 'E'), -15.2, S0 - .02, 39.45, .85, ((-13.9, -12.2, 37.3, 38.35), (-10.2, -7.6, 33.0, 37.2))); yard(F.wall(0, -15.2, 'S'), 24.3, 35.1, 39.4, .85)
    yard(F.wall(W0 + .4, 0, 'W'), -S0 + .02, 18.0, 39.3, .5); yard(F.wall(W0 + .4, 0, 'W'), 18.05, 35.9, 38.45, .5); yard(F.wall(W0 + .4, 0, 'W'), 35.95, 44.2, 40.0, .5)
    R = F.wall(35.4, 0, 'E'); yard(R, -28.6, -15.0, 39.8, .8, ((-26.9, -24.9, 34.6, 36.1),)); yard(R, -44.0, -35.4, 40.0, .8, ((-39.4, -37.4, 34.6, 36.1),)); c = -32.0                              # the gate, its wall stepped up over the arch
    for e in (-1, 1): R.box(dark, *sorted((c + e * 1.55, c + e * 3.42)), GROUND, 35.5, -.38, .38)
    R.relief(dark, rect(c - 3.42, 35.5, c + 3.42, 39.0).difference(segment(c, 33, 35.55, 36.75, 1.55, 11)), .38, -.38); R.relief(trim, segment(c, 34, 35.55, 37.45, 2.2, 11).difference(segment(c, 33, 35.55, 36.77, 1.57, 11)).intersection(rect(c - 3, 35.56, c + 3, 38)), .43, -.43)
    for hw, z0, z1 in ((3.42, 39.0, 39.95), (2.7, 39.95, 40.4), (1.9, 40.4, 40.95)): R.box(conc, c - hw, c + hw, z0, z1, -.34, .34)
    for e in (-1, 1): R.box(conc, c + e * 3.1 - .3, c + e * 3.1 + .3, 39.9, 41.05, -.42, .42)
    for e in (-1, 1):                                                                                                                # the iron gates, standing open into the yard
        G = R.moved(u=c + e * 1.5, d=-.4, turn=e * 82)
        for i in range(9): u = -e * i * .19; G.box(gate, u - .02, u + .02, 33.27, 36.6, -.02, .02)
        for z in (33.45, 35.1, 36.5): G.box(gate, *sorted((0, -e * 1.55)), z - .03, z + .03, -.03, .03)

    # ---- the plain bodies behind, which are the gaol from far off
    for q, z in (((-12.5, E0 - .4, S0 + .45, N0 - .45), 43.9), ((W0 + .45, -12.5, S0 + .45, N0 - .45), 43.6), ((CW + .45, CE - .45, N0 - .6, CN - .45), 43.9)): F.block(st, q, GROUND, z)
    return p.models('Old Melbourne Gaol')
