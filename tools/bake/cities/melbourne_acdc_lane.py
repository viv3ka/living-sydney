"""AC/DC Lane, off Flinders Lane between Russell and Exhibition Streets: the old warehouse along its east side, hand-built as painted pieces (cities/painted.py).

The lane was Corporation Lane until 1 October 2004, when the council named it for the band. Cherry Bar had the basement of this warehouse from 1999 to 2019. Its long wall is brown brick in seven bays, each with an
arched window on two floors, three of them steel-framed and wide, four of timber; below them, as the lane falls 3 m from Flinders Lane, the basement comes out of the ground with doors and barred windows of its own.
The end on Flinders Lane is rendered, with a string course that sweeps down from the corner. There hangs the street sign, with a lightning bolt by the artist Knifey behind it.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 813445: the plan.
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0), tile +016_+011: the walls' planes, eaves (28.7 m AHD), parapet (29.3), the roof and its lanterns, and the ground at either end of the lane.
  Wikimedia Commons, for measurement only.
    "ACDC Lane Melbourne.jpg" (Dushan Hanuska, 2016, CC BY-SA 2.0), looking south: its camera was solved from the survey, and every opening laid on the wall.
    "ACDC Lane 1a.jpg" (Commander Keane, 2012, CC BY-SA 3.0), looking north: thirteen of those openings again, within about 0.5 m.
    "ACDC Lane Entry.JPG" (Mdart, 2008, public domain) and "ACDC Lane, Melbourne, Australia.jpg" (Krigore, 2024, CC BY-SA 4.0): the rendered end.
    "ACDC Lane-240823248.jpg" (2005, CC BY 2.0): the sign and the bolt's outline.

How sure. Measured to about 0.25 m: the plan, the eaves, the roof. Likely, to about 0.5 m: the openings of the seven bays. Likely, to about 1 m: those of the rendered end. GUESS: the windows and shopfront on Flinders Lane and
the south end, which no photograph here shows; how far the strings of lights reach along the lane.
The paint is drawn as plain grounds, dark purple along the brick as in 2016 and blue on the render as in 2024. The murals change, and are their painters' work: none is copied. Left out for the same reason, and for want of a
photograph that places it, is Mike Makatron's relief of Bon Scott (2018). The lane's west wall is the council's plain block.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities.corner_parts import LETTERS, WIDE, run
from cities.painted import Paint, DARK, GLASS, LIT, GARDENBRICK
from cities.classical import Frame

AT = (144.9709106, -37.8155716); AXIS = 340                            # +a up the lane to Flinders Lane, +b to the east
LANE, EAST, SOUTH, JOIN, NORTH = .85, 8.55, -23.1, 12.3, 20.5          # the walls, and where brick meets render
FOOT, EAVE, RIDGE = 16.5, 28.7, 30.0
STEEL = (7.4, 2.95, -1.5); TIMBER = (-5.95, -10.4, -14.85, -19.3)      # the middles of the bays
SMALL = {'a': [[(.85, .5), (.6, .66), (.3, .66), (.1, .45), (.1, .2), (.3, 0), (.6, 0), (.85, .17)], [(.85, .66), (.85, 0)]], 'n': [[(.12, 0), (.12, .66)], [(.12, .45), (.35, .66), (.65, .66), (.85, .45), (.85, 0)]],
         'e': [[(.1, .35), (.88, .35), (.85, .5), (.62, .66), (.35, .66), (.1, .45), (.1, .2), (.33, 0), (.62, 0), (.85, .14)]], '/': [[(.05, -.05), (.95, 1.05)]]}
BOLT = ([(628, 138), (840, 138), (735, 265), (548, 265)], [(470, 445), (622, 445), (540, 527), (797, 453), (330, 852), (517, 612), (310, 685)])   # traced, in the photograph's pixels; the sign is 845 long about (620, 353)


def ground(a):
    """The map's own ground along the lane: about half a metre under the survey's, so the doors are drawn down to it."""
    return float(np.interp(a, [-23, -13, -6, 6, 20], [18.03, 18.81, 19.36, 20.17, 20.98]))
def arc(u, zs, zc, hw, n=10):
    """A segmental arch from its right springing over to its left: half width hw, springing at zs, crown at zc."""
    h = zc - zs; r = (hw * hw + h * h) / (2 * h); t = math.asin(min(1, hw / r)); return [(u + r * math.sin(q), zc - r + r * math.cos(q)) for q in np.linspace(t, -t, n)]


def acdc_lane():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3); W = F.wall(LANE, 0, 'W'); N = F.wall(0, NORTH, 'N'); D = -.45        # on W, u is -a
    brick, ring, plum, render, blue, sill, roof = p('#96735a', GARDENBRICK), p('#8b6a57', DARK), p('#75627a', GARDENBRICK), p('#a5a39c', DARK), p('#5f86a8', DARK), p('#4a4140', DARK), p('#85888a', DARK)
    steel, timber, pane, dim, pipe, white, black, wood = p('#7e7d72', DARK), p('#4b4039', DARK), p('#59666a', GLASS), p('#2c3236', GLASS), p('#5a4a42', DARK), p('#dcdcd8', DARK), p('#232224', DARK), p('#4c3a34', DARK)

    def opening(m, u0, u1, z0, z1, u, lo, zs, zc, hw, ringed=True):
        """A panel of wall, u0 to u1 and z0 to z1, round one arched opening."""
        if lo > z0 + .01: W.box(m, u0, u1, z0, lo, D, 0)
        W.box(m, u0, u - hw, lo, zs, D, 0); W.box(m, u + hw, u1, lo, zs, D, 0)
        W.box(m, u0, u - hw, zs, z1, D, 0); W.box(m, u + hw, u1, zs, z1, D, 0); q = arc(u, zs, zc, hw, 7)[::-1]
        for (x, z), (y, w) in zip(q, q[1:]): W.relief(m, Polygon([(x, z), (y, w), (y, z1), (x, z1)]), 0, D)        # upright blocks, which hold their form in the distance
        if ringed: o, i = arc(u, zs + .06, zc + .3, hw + .2, 7), arc(u, zs + .06, zc - .04, hw - .04, 7); W.relief(ring, Polygon(o + i[::-1]), .05, -.05)
    def sash(m, g, u, lo, zs, zc, hw, lights, rails, d=-.24):
        """Glass and its bars behind an arched opening; the glass runs on behind the wall."""
        W.box(g, u - hw - .12, u + hw + .12, lo - .05, zc + .05, d - .2, d)
        for i in range(lights + 1): x = u - hw + .03 + (2 * hw - .06) * i / lights; W.box(m, x - .03, x + .03, lo, zc + .03, d - .05, d + .06)
        for z in rails: W.box(m, u - hw, u + hw, z - .03, z + .03, d - .05, d + .05)
    def ledge(u, z, hw, m=sill, t=.14): W.box(m, u - hw - .15, u + hw + .15, z - t, z + .05, -.3, .09)

    # ---- the plain body and the roof
    F.block(brick, (LANE + .44, EAST, SOUTH, JOIN), FOOT, EAVE - .1); F.block(render, (LANE + .44, EAST, JOIN, NORTH - .44), FOOT, EAVE - .1); W.box(brick, -SOUTH - .6, -SOUTH, FOOT, EAVE - .1, D, 0)
    mid = (LANE + EAST) / 2; F.frustum(roof, (LANE + .1, EAST, SOUTH, NORTH - .5), (mid - .02, mid + .02, SOUTH + .1, NORTH - .6), EAVE - .12, RIDGE)
    for a0, a1 in ((-12, -6), (8, 13.5)): F.block(white, (5.9, 7.6, a0, a1), 28.6, 30.6); F.frustum(roof, (5.8, 7.7, a0 - .1, a1 + .1), (6.74, 6.76, a0, a1), 30.6, 30.95)
    W.box(pipe, -JOIN, -SOUTH, EAVE - .16, EAVE, -.15, .2)                                                                     # the gutter

    # ---- the basement: each opening in the wall's foot as (middle, sill, head, half width, kind), from the south
    base = [(-20.7, 19.6, 21.35, 1.15, 'window'), (-10.4, 20.5, 22.45, 1.3, 'window'), (-6.8, 21.0, 22.35, .7, 'window'), (-4.9, 19.5, 22.1, .42, 'door'), (-2.7, 19.65, 22.35, .65, 'roller'), (-.8, 21.7, 22.6, .35, 'bars'), (2.85, 21.45, 22.9, .55, 'bars'), (6.9, 20.3, 22.7, .55, 'door')]
    ends = [-SOUTH - .6] + [-(base[i][0] + base[i + 1][0]) / 2 for i in range(len(base) - 1)] + [-JOIN]
    for (a, lo, hi, hw, kind), e0, e1 in zip(base, ends, ends[1:]):
        u, top = -a, 23.2; opening(plum, e1, e0, FOOT, top, u, lo, hi, hi + (.35 if kind == 'window' else .12), hw, False); c = hi + (.35 if kind == 'window' else .12)
        if kind == 'window': sash(timber, dim, u, lo, hi, c, hw, 5 if hw > 1 else 3, (lo + .03, lo + (hi - lo) / 3, lo + (hi - lo) * 2 / 3, hi)); ledge(u, lo, hw, wood, .12)
        elif kind == 'bars':
            W.box(black, u - hw - .1, u + hw + .1, lo - .05, c + .05, -.44, -.3); n = round(2 * hw / .11)
            for i in range(1, n): x = u - hw + 2 * hw * i / n; W.box(steel, x - .012, x + .012, lo, hi, -.16, -.13)
            [W.box(steel, u - hw, u + hw, z - .02, z + .02, -.17, -.11) for z in (lo + .1, (lo + hi) / 2, hi - .1)]; ledge(u, lo, hw, sill, .1)
        elif kind == 'roller':
            W.box(steel, u - hw - .1, u + hw + .1, lo - .6, c + .05, -.4, -.2); [W.box(white, u - hw, u + hw, lo + .12 * k, lo + .12 * k + .06, -.3, -.15) for k in range(int((hi - lo) / .12))]; W.box(black, u - hw, u + hw, hi - .3, hi, -.3, -.02)
        else: W.box(wood, u - hw - .1, u + hw + .1, lo - .6, c + .05, -.4, -.18); W.box(timber, u - hw, u + hw, hi - .06, hi, -.2, -.1); W.box(sill, u - hw, u + hw, lo - .7, lo, -.3, .03)
    beam = [(-5.9, 20.72), (-11.9, 20.02)]; W.relief(wood, Polygon([(-a, z + k) for a, z, k in ((*beam[0], .22), (*beam[1], .22), (*beam[1], 0), (*beam[0], 0))]), .16, -.05)   # a balk of timber on the slope
    for a0, a1 in ((-6.1, -8.6), (-9.0, -11.3), (-11.7, -14.4), (-15.0, -17.6)): W.relief(black, Polygon([(-a0, ground(a0) + .62), (-a1, ground(a1) + .62), (-a1, ground(a1) + .1), (-a0, ground(a0) + .1)]), .07, -.05)

    # ---- two floors of arched windows
    rows = [(a, 1.45, 23.9, 25.3, 25.8, True) for a in STEEL] + [(a, 1.25, 23.25, 25.2, 25.72, False) for a in TIMBER]; mids = [a for a, *_ in rows]
    edge = [-JOIN] + [-(x + y) / 2 for x, y in zip(mids, mids[1:])] + [-SOUTH - .6]
    for (a, hw, lo, zs, zc, st), e0, e1 in zip(rows, edge, edge[1:]):
        u = -a; W.box(plum, e0, e1, 23.2, lo, D, 0) if lo > 23.21 else None; opening(brick, e0, e1, lo, 26.0, u, lo, zs, zc, hw); opening(brick, e0, e1, 26.0, EAVE - .1, u, 26.12, 27.75, 28.2, hw)
        if st: sash(steel, pane, u, lo, zs, zc, hw, 5, [lo + .03 + .48 * k for k in range(4)]); sash(steel, pane, u, 26.12, 27.75, 28.2, hw, 6, (26.15, 26.7, 27.25, 27.75))
        else: sash(timber, pane, u, lo, zs, zc, hw, 5, (lo + .03, lo + .7, lo + 1.35, zs)); sash(timber, pane, u, 26.12, 27.75, 28.2, hw, 5, (26.15, 26.7, 27.25, 27.75))
        ledge(u, lo, hw); ledge(u, 26.12, hw)
    for a in (5.2, .7, -3.7, -8.15, -12.6): W.box(pipe, -a - .05, -a + .05, 23.0, EAVE - .1, .03, .13); W.box(pipe, -a - .07, -a + .07, 25.95, 26.05, .02, .15)
    for a, z in ((.95, 25.35), (-4.4, 25.45), (-9.1, 25.5), (-11.6, 23.3), (10.9, 24.9), (10.0, 24.9)):                         # the air conditioners
        W.box(white, -a - .42, -a + .42, z, z + .72, .2, .55); W.box(black, -a - .3, -a + .2, z + .08, z + .64, .5, .59); [W.box(steel, -a + s - .03, -a + s + .03, z - .08, z, 0, .58) for s in (-.3, .3)]
    W.box(steel, 17.2, 17.65, 24.8, 30.6, .15, .6); W.box(steel, 17.2, 17.65, 24.5, 24.85, -.3, .6); F.plan(steel, [(LANE - .375 + .42 * math.cos(t), -17.425 + .42 * math.sin(t)) for t in np.arange(10) * math.pi / 5], 30.6, 31.15)   # the kitchen flue

    # ---- the rendered end: blue to the string course, which sweeps down from the corner
    s0, s1 = -NORTH, -JOIN; side = [(s0, FOOT), (s0, 25.55), (s0 + .5, 25.5), (s0 + .95, 25.3), (s0 + 1.35, 25.08), (s0 + 1.9, 25.0), (s1, 25.0), (s1, FOOT)]
    wu, wz, wh, ww = -14.9, 23.1, 1.5, .28; sweep = side[1:-1]
    for (x0, z0), (x1, z1) in zip(sweep, sweep[1:-1]): W.relief(blue, Polygon([(x0, FOOT), (x1, FOOT), (x1, z1), (x0, z0)]), 0, D)
    W.box(blue, sweep[-2][0], wu - ww, FOOT, 25.0, D, 0); W.box(blue, wu - ww, wu + ww, FOOT, wz, D, 0); W.box(blue, wu - ww, wu + ww, wz + wh, 25.0, D, 0); W.box(blue, wu + ww, s1, FOOT, 25.0, D, 0)
    W.box(dim, wu - ww - .1, wu + ww + .1, wz - .05, wz + wh + .05, -.44, -.3); W.box(sill, wu - ww - .12, wu + ww + .12, wz - .16, wz + .05, -.3, .1)
    for (x0, z0), (x1, z1) in zip(sweep[:4], [*sweep[1:3], (-19.1, 25.07)]): W.relief(render, Polygon([(x0, z0), (x1, z1), (x1, 29.3), (x0, 29.3)]), 0, D)
    for (x0, z0), (x1, z1) in zip(sweep, sweep[1:]): W.relief(black, Polygon([(x0, z0 - .06), (x1, z1 - .06), (x1, z1 + .06), (x0, z0 + .06)]), .09, -.05)
    W.box(render, -19.1, -18.95, 25.0, 29.3, D, 0); W.box(render, -18.95, -18.25, 25.0, 25.55, D, 0); W.box(render, -18.95, -18.25, 27.45, 29.3, D, 0); W.box(render, -18.25, -17.4, 25.0, 29.3, D, 0)
    W.box(dim, -19.05, -18.15, 25.5, 27.5, -.44, -.2); W.box(timber, -18.95, -18.25, 26.47, 26.53, -.25, -.14); W.box(render, -19.1, -18.1, 25.43, 25.55, -.1, .12)                                                       # a sash window by the corner
    for x in (-19.08, -18.24): W.box(render, x, x + .12, 25.55, 27.45, -.1, .06)
    opening(render, -17.4, s1, 25.0, 28.7, -15.7, 25.95, 27.5, 28.1, 1.3, False); sash(timber, pane, -15.7, 25.95, 27.5, 28.1, 1.3, 5, (25.98, 26.5, 27.0, 27.5)); ledge(-15.7, 25.95, 1.3, timber, .1)
    W.relief(render, Polygon([(-17.4, 28.7), (-17.4, 29.3), (-14.2, 29.3), (-13.5, 29.22), (-13.0, 29.0), (s1, 28.72), (s1, 28.7)]), 0, D); W.box(pipe, s1 - .28, s1 - .16, 22.0, 28.6, .03, .15)

    # ---- the front on Flinders Lane, a guess: three sashes over a shopfront
    e = -EAST; w = -LANE - .45; zs = (22.35, 24.6); N.box(render, w - .05, -LANE, FOOT, 29.3, -.1, .05)             # its end laps the lane wall's
    N.box(render, e, w, FOOT, zs[0], D, 0); [N.box(render, x0, x1, zs[0], zs[1], D, 0) for x0, x1 in ((e, e + .6), (w - .45, w))]; N.box(render, e, w, zs[1], 25.9, D, 0); N.box(dim, e + .5, w - .4, zs[0] - .05, zs[1] + .05, D + .01, -.25)
    for k in range(5): x = e + .6 + (w - .45 - e - .6) * k / 4; N.box(timber, x - .05, x + .05, zs[0], zs[1], -.3, -.16)
    c = [(e + w) / 2 + 2.4 * k for k in (-1, 0, 1)]; x = e
    for u in c: N.box(render, x, u - .45, 25.9, 27.8, D, 0); N.box(dim, u - .55, u + .55, 25.85, 27.85, D + .01, -.2); N.box(timber, u - .45, u + .45, 26.82, 26.88, -.25, -.14); N.box(render, u - .6, u + .6, 25.78, 25.9, -.1, .12); x = u + .45
    N.box(render, x, w, 25.9, 27.8, D, 0); N.box(render, e, w, 27.8, 29.3, D, 0); run(N, render, e, -LANE, [(-.1, 28.75), (.05, 28.75), (.25, 28.95), (.25, 29.05), (-.1, 29.05)]); N.box(black, e, -LANE, 25.49, 25.61, -.05, .12)

    # ---- the street sign and its bolt
    S = W.moved(u=-19.55, w=24.62); k = 1.05 / 845; at = lambda q: [((x - 620) * k, (353 - y) * k) for x, y in q]; navy, bright, letter = p('#1b2a6b', DARK), p('#2348a8', DARK), p('#f2f2f0', DARK)
    for q in BOLT: o = Polygon(at(q)); S.relief(letter, o, .03, -.04); S.relief(bright, o.buffer(-.016, join_style='mitre', mitre_limit=8), .055, .01)
    S.box(letter, -.525, .525, -.107, .107, -.02, .08); S.box(navy, -.505, .505, -.087, .087, .05, .105); x, h = -.33, .098
    for ch in 'AC/DC Lane':
        if ch == ' ': x += .05; continue
        w_ = {'/': .035, 'L': .055, 'a': .06, 'n': .06, 'e': .06}.get(ch, .078)
        for l in SMALL.get(ch) or LETTERS[ch]: S.relief(letter, LineString([(x + a * w_, -h / 2 + y * h) for a, y in l]).buffer(.0085, cap_style='square', join_style='mitre', mitre_limit=2).simplify(.001), .13, .09)
        x += w_ + .016

    # ---- strings of lights over the lane
    beads = [p(c, LIT) for c in ('#39d6e8', '#e23fb0', '#4a62ff', '#f4f4ff')]
    for i in range(20):
        a = 9.5 - .75 * i; G = F.wall(0, a, 'N'); line = [(-LANE + 4.2 * t, 26.0 - .9 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
        for (x0, z0), (x1, z1) in zip(line, line[1:]): G.relief(black, Polygon([(x0, z0 - .012), (x1, z1 - .012), (x1, z1 + .012), (x0, z0 + .012)]), .012, -.012)
        for j in range(16): t = (j + .5) / 16; x0 = -LANE + 4.2 * t; z0 = 26.0 - .9 * t * (1 - t) - .05; G.box(beads[(i * 3 + j * 5 + (i * j) % 3) % 4], x0 - .025, x0 + .025, z0 - .03, z0 + .03, -.025, .025)
    return p.models('AC/DC Lane')
