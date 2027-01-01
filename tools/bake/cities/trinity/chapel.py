"""The Horsfall Chapel, Trinity College (Alexander North of North & Williams; won in competition in 1909-11, given by John Horsfall in 1913, begun
1914, consecrated 1917; north rooms 1958; west window, turrets and fleche repaired 1982-83): red brick and sandstone, sheer and eight-sided.

  West: two turrets with gableted buttresses, battlements and blunt stone spirelets; between them eight rings of moulded brick sink to a window of
    five lights under ogee heads and a cusped wheel, over four small lights and a stone porch; eight short columns under cusped heads in the gable.
  Sides: six bays of eleven feet, one tall light in each with a buttress between, then a second pair of turrets and a narrower, higher-eaved
    chancel of two bays. South, a gabled doorway fills the third bay. North, the vestry wing stands there, with the low rooms of 1958 about it.
  East: three stepped lancets between two piers with blunt spirelets; slimmer turrets, all stone above the eaves, with gabled fins.
  The fleche: a battered stone lantern on diagonal buttresses, three lights a side, an open parapet, twelve small pinnacles and four crocketed, and a copper spire.

Sources, and what each gave
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), good to 0.25 m: every wall plane, roof slope, ridge and parapet, the turrets' axes, the wing, the
    north rooms and the ground. City of Melbourne, 2023 building footprints (CC BY 4.0), structure 815054: the plan.
  North & Williams' drawings, stamped by the Public Health Department on 30 June 1914 (south and east elevations, three sections; Trinity College Archives
    AT 002113, on the college's page "The Chapel", trinity-college.shorthandstories.com/the-chapel): every bay, light, buttress, set-off and
    stage of the fleche. Their scale was fixed by the cloud, and where both reach they agree within about 0.1 m: it was built as drawn.
  Photographs on that page, looked at and not copied: MM 000199, 000200, 000201, 000204 (about 1957) and 002672 (1948): the north, north-west and south-west; 005689
    (1982-83, from the north-east); 005604 (down on the spirelets), 005630 (the front's foot), and the cover of Andronas's condition survey of 2019 (the
    north). They gave what was built otherwise than drawn: stones instead of brick hoods round the side lights, and the wing's gable and lancets.
  The west front was read off "Parkville - University of Melbourne (Trinity College Chapel)" (Wikimedia Commons) through a camera solved from the
    surveyed turrets, to about 0.05 m in its own plane; detail from "Trinity College Chapel Entrance ... (4598337617)", "Trinity College
    Theological School, Melbourne", and the college's Campus-chapel.jpg. "Trinity College's Church" (Commons) gave the east end as it stands.
  The heritage register's page (place 65776) refused to open; the National Trust's words of 1982 are quoted on the college's page.

  "Trinity College Chapel, University of Melbourne ... (4598336029)" (Commons, 1800 pixels, from the north-east), solved the same way: the fleche stage by stage, the
    belfry you see through, the parapets, the north rooms' openings, the copper's two colours, the painted shields.
  The dark blue sloping course over the west plinth, a thin red one under it, was read off 4598337617 and MM 005630 of about 1983. MM 005633 of about 1980 shows only a dark line
    there, so that it is as old as the chapel is likely, not sure; its colour is by eye.
  The history-west session's dossier (.geo/trinity/history/chapel/DOSSIER.md) listed what is carved, painted and lettered, and gave the dates of the past version (chapel_past.py).

Cameras solved for six photographs put most of the model's points within 5 pixels of their own, a hand's breadth or two. The fleche follows the drawing to its string;
above that it was built 0.1 to 0.4 m taller, and so it is drawn. The spire's collar, ball and rod (69.45, 70.6, 71.5) are from photographs, to about 0.4 m; the cloud's last point is at 66.1.

Estimated: the priest's door in the chancel's south side, which only the drawing of 1914 shows; that the south lights have the north's toothed stones (the one photograph of that
side is in deep shade and ivy, and shows stone jambs and sills) and that the gable of the south door is coped in brick, since no pale stone shows there; the louvres' slats; which quarries of the
great window are darker; and that the windows glow at night, with nothing floodlit, since no night photograph was found. The shields hang on the two faces where photographs
show them; whose arms they are is not known, so they have the colours seen and no charge invented, and the south and west faces are left bare. Two inscribed stones by the south-west turret carry lines, not words.
Simplified: leading is a grid without its emblems. The porch, its piers, the spirelets and the fleche's piers are laid in courses of solid stones of about the right height, not each
stone traced; other stone has no joints. Brick in flat walls takes
its courses from the app's paint: three of stretchers to one of headers in 1917, all stretchers in the rooms of 1958, both read off the photographs; arches and sloping brick are plain. Left out: the skylight and the downpipe on the fleche, notices, and the plants against the walls.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities import painted
from cities.painted import DARK, GLASS
from cities.melbourne_cathedral import pointed
from cities.melbourne_forum import loft
from cities.trinity.kit import Kit, LEAD, COPPER
from cities.trinity.chapel_parts import halves, arched, ashlar, boss, coursed, eased, gablet_buttress, light, orders, panels, parapet, pier, post, scroll, spurs, strokes, trefoil

TOP, PLOT, MOST = 71.5, (-22.4, 10.8, -60.9, -41.9), 64000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

C, G = -53.74, 40.0                                                 # the middle line, and a level under all the ground about it
BAY, FRONT, MIDDLE, EAST = 3.353, -17.98, 2.14, 8.84                # the nave's bays are eleven feet; the three pairs of turrets
NAVE, CHANCEL, PLINTH = 5.38, 4.46, 41.2                            # half widths over the walls; the top of the stone plinth
SILL, WING = 46.4, (-11.55, -7.65, -42.82)                          # the west window's; the vestry wing (b0, b1, its north face)

# the west front's outlines, from the springing to the crown, solved from the upright photograph: (out from the middle line, level)
HOOD = [(3.16, 51.7), (3.03, 52.3), (2.6, 53.04), (2.08, 53.64), (1.4, 54.18), (.7, 54.6), (0, 54.87)]
ARCH = [(3.04, 49.6), (3.02, 50.6), (2.94, 51.6), (2.78, 52.2), (2.48, 52.84), (2.06, 53.38), (1.4, 53.9), (.7, 54.28), (0, 54.52)]
LIGHT = [(2.17, 49.6), (2.13, 50.3), (2.02, 51.0), (1.75, 51.7), (1.55, 52.05), (1.31, 52.37), (.87, 52.83), (.45, 53.18), (0, 53.47)]
DOOR, DOORHOOD = [(.84, 42.95), (.82, 43.3), (.72, 43.62), (.5, 43.92), (.25, 44.08), (0, 44.17)], [(1.34, 42.95), (1.31, 43.5), (1.18, 43.95), (.88, 44.38), (.48, 44.66), (0, 44.82)]


class Chapel(Kit):
    def __init__(s, year=2027):
        super().__init__(); s.year, c, d = year, s.c, lambda h: s.faced(h, 'DRESSED'); s.brick, s.deep, s.stone, s.buff, s.tiles, s.clay, s.copper, s.lead, s.grey = c('#a84f39'), c('#8a3f2e'), d('#c1ac84'), d('#a5906a'), c('#4d4137'), c('#bf5638'), c(COPPER), c(LEAD), c('#9a9a98')
        s.wall, s.low, s.blue = s.faced('#a84f39', 'GARDENBRICK'), s.faced('#9f4d38', 'BRICK'), c('#3c4052')                # the walls of 1917, those of 1958, and the dark bricks over the west plinth
        s.slope, s.mix, s.cope = c('#6e3c33'), (d('#c1ac84'), d('#ad9a76'), d('#cbb78f')), c('#a59a84'); s.slab, s.cut, s.bluestone = c('#5d5850'), c('#47433d'), c('#7f8994'); s.verdigris, s.streak = c('#8fb596'), c('#5b6c5d')
        s.pane, s.quarry, s.leaf, s.joint, s.void = s.p('#3b4f4b', GLASS), s.p('#375549', GLASS), s.p('#23272c', DARK), c('#85765a'), s.p('#191a1c', DARK)
    def faced(s, h, paint):
        """A wall's paint in `Kit.c`'s softened colour, whose face the app draws: weathered stone, or brick in its bond. Plain where painted.py has no such paint."""
        q = painted.rgb(h); g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return s.p(tuple(round(v + (g - v) * .32) for v in q), getattr(painted, paint, DARK))
    def face(s, side, out, b=0.0): return s.F.wall(b, C + out, 'N') if side == 'N' else s.F.wall(b, C - out, 'S')
    def steps(s, W, m, u0, u1, n, lo, hi, d0, going):
        """A flight of n steps up to a door, as one solid."""
        h = (hi - lo) / n; q = [(d0, G)] + [(d0 + going * (n - i), lo + h * (i + j)) for i in range(n) for j in (0, 1)] + [(d0, hi)]; q[1] = (d0 + going * n, G)
        W.moved(turn=90).relief(m, Polygon(q), -u0, -u1) if -u0 > -u1 else None
    def roof(s, b0, b1, half, eave, kick, ridge):
        """A tiled roof along the ridge, its slopes easing outward over the eaves, in three solids so plain that the map keeps them whole far off."""
        W, h = s.F.wall(b0, C, 'W'), half - .85; W.box(s.tiles, -half, half, eave, eave + .06, b0 - b1, 0); W.relief(s.tiles, Polygon([(-half, eave + .06), (half, eave + .06), (h, kick), (-h, kick)]), 0, b0 - b1); W.relief(s.tiles, Polygon([(-h, kick), (h, kick), (0, ridge)]), 0, b0 - b1)
    def eaves(s, W, u0, u1, z):
        """The corbel table of moulded brick under the gutter, which stands `z` at its lip."""
        W.box(s.deep, u0, u1, z - .5, z - .4, -.1, .07); W.box(s.brick, u0, u1, z - .24, z - .02, -.1, .2); W.box(s.iron, u0, u1, z - .03, z + .09, .2, .46); n = int((u1 - u0) / .26)
        s.row(W, [u0 + .13 + .26 * i for i in range(n)], lambda X: X.box(s.brick, -.065, .065, z - .4, z - .23, -.05, .14))
    def pipe(s, W, u, z0, z1, d=.1):
        W.box(s.iron, u - .05, u + .05, z0, z1, d - .08, d + .03); W.box(s.iron, u - .15, u + .15, z1 - .1, z1 + .25, d - .1, d + .16)

    # ---- the turrets
    def core(s, b, a, h, z, top): loft(s.stone, [[s.P(b + x * q, a + y * q, t) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, t in ((h, z), (.02, top - .15))])        # a plain pyramid inside, which is what shows from far off
    def spirelet(s, b, a, r, z, top): coursed(s, s.stone, b, a, [(r, z), (.02, top)], .37); s.core(b, a, .7 * r, z, top)
    def turret(s, b, a, sides):
        """One of the front and middle pairs: eight-sided, a brick buttress on each of `sides`, a string, a stone parapet, a blunt spirelet."""
        r = 1.255; s.turned(s.wall, b, a, [(r, G), (r, 55.4)]); west = b == FRONT
        if west: [s.turned(m, b, a, q) for m, q in ((s.stone, [(r + .08, G), (r + .08, PLINTH - .11)]), (s.deep, [(r + .04, PLINTH - .12), (r + .04, PLINTH - .08)]), (s.blue, [(r + .08, PLINTH - .09), (r + .08, PLINTH - .065), (r + .01, PLINTH)]))]
        else: s.turned(s.stone, b, a, [(r + .08, G), (r + .08, PLINTH - .06), (r + .01, PLINTH)])
        s.turned(s.deep, b, a, [(r + .01, 52.98), (r + .09, 53.03), (r + .09, 53.1), (r + .01, 53.18)])
        s.turned(s.stone, b, a, [(r + .04, 55.3), (r + .04, 55.6)]); parapet(s, s.stone, b, a, r + .04, 55.6); s.spirelet(b, a, .965, 55.58, 58.55)
        for side in sides:
            W = s.F.wall(b, a, side).moved(d=r); gablet_buttress(W, s.wall, s.brick, s.deep, s.slope, G, .34, (.62, 47.8, 48.8), (.4, 51.6), 52.75, (.13, .28, 52.25, 53.55, 54.3)); s.foot(W, .34, .62, west)
    def tablet(s): W = s.F.wall(FRONT, C - 4.115, 225).moved(d=1.335); W.box(s.bluestone, -.42, .42, 40.5, 41.08, -.05, .03); W.box(s.slab, -.34, -.2, 40.86, 41.0, 0, .04); [W.box(s.slab, -.12, .3, z, z + .025, 0, .04) for z in (40.94, 40.86, 40.78, 40.7)]
    def foot(s, W, w, d, west=False):
        """The stone plinth about a buttress `w` to each side and `d` deep; west: capped on the front by a thin red course and a sloping one of dark blue brick."""
        R, k = W.moved(turn=90), w + .07
        if not west: R.relief(s.stone, Polygon([(-.1, G), (d + .08, G), (d + .08, PLINTH - .06), (d + .01, PLINTH), (-.1, PLINTH)]), k, -k); return
        W.box(s.stone, -k, k, G, PLINTH - .11, -.1, d + .08); W.box(s.deep, -k + .04, k - .04, PLINTH - .12, PLINTH - .08, -.1, d + .04); R.relief(s.blue, Polygon([(-.1, PLINTH - .09), (d + .08, PLINTH - .09), (d + .08, PLINTH - .065), (d + .01, PLINTH), (-.1, PLINTH)]), k, -k)
    def east_turret(s, e):
        """One of the slimmer pair at the east end: brick to 54.4, then all stone, a gabled fin on each face of it running back into the spirelet."""
        b, a, r = EAST, C + e * 3.73, .935; s.turned(s.wall, b, a, [(r, G), (r, 54.5)]); s.turned(s.stone, b, a, [(r + .07, G), (r + .07, PLINTH - .06), (r + .01, PLINTH)]); coursed(s, s.stone, b, a, [(r + .02, 54.43), (r + .02, 56.06), (.965, 56.07), (.02, 58.9)], .4); s.core(b, a, .66, 56.0, 58.9)
        for side in ('N', 'E', 'S', 'W'):
            W = s.F.wall(b, a, side).moved(d=r); W.relief(s.stone, Polygon([(-.31, 54.38), (.31, 54.38), (.31, 55.9), (0, 57.0), (-.31, 55.9)]), .24, -.62)
            if side == 'E' or side == ('N' if e > 0 else 'S'):
                W.box(s.wall, -.32, .32, G, 53.35, -.1, .6); W.moved(turn=90).relief(s.slope, Polygon([(-.1, 53.33), (.62, 53.33), (.62, 53.42), (.22, 54.4), (-.1, 54.4)]), .36, -.36); s.foot(W, .32, .6)
            else: W.moved(turn=90).relief(s.brick, Polygon([(-.1, 53.2), (.24, 53.7), (.24, 54.4), (-.1, 54.4)]), .31, -.31)           # towards the roof the fins stand on a brick corbel
        for i in (45, 135, 225, 315): s.F.wall(b, a, i).moved(d=r).relief(s.stone, Polygon([(-.24, 54.9), (.24, 54.9), (0, 55.75)]), .1, -.1)

    # ---- the west front
    def west(s):
        W = s.F.wall(-18.85, C, 'W'); D = 1.05; out = arched(eased(ARCH, 15), 47)
        slit = trefoil(0, 55.12, 57.15, .1, .34); heads = [trefoil(e * u, 55.8, 56.1, .135, .3) for e in (-1, 1) for u in (.45, .906, 1.362)]; bay = rect(-1.72, 55.12, 1.72, 55.82)
        wall = Polygon([(-3.4, 47.72), (3.4, 47.72), (3.4, 54.1), (0, 58.0), (-3.4, 54.1)]).difference(out); [panels(W, s.wall, wall.intersection(rect(-4, z0, 4, z1)), (-2.06, 0, 2.06), (), 0, back) for z0, z1, back in ((47, 53.5, -1.3), (53.5, 55.02, -.76))]
        rake = lambda z: (58.2 - z) * 3.1 / 3.7; course = lambda z0, z1, k=-.1: Polygon([(-rake(z0) - k, z0), (rake(z0) + k, z0), (rake(z1) + k, z1), (-rake(z1) - k, z1)])
        orders(W, s.brick, s.deep, eased(ARCH, 15), eased(LIGHT, 15), 47.72, 8, D, -1.3)
        [halves(W, m, r, d, -.1) for m, r, d in ((s.brick, arched(eased(HOOD, 15), 51.7).difference(arched(eased(ARCH, 15), 51)), .1), (s.deep, arched([(x * 1.025, z + .06) for x, z in eased(HOOD, 15)], 51.7).difference(arched(eased(HOOD, 15), 51)), .15))]; [scroll(s.at(W, e * 3.13).moved(w=51.62), s.buff, .95, -e) for e in (-1, 1)]; [W.box(s.deep, *sorted((e * 2.6, e * 3.35)), 53.0, 53.14, -.05, .08) for e in (-1, 1)]
        # the gable: bands of stone and brick, a slit, and eight short columns under cusped heads
        [W.box(s.void, -h, h, z, z + .58, -.6, -.42) for z, h in ((55.05, 1.75), (55.63, 1.5))]; W.box(s.deep, -.16, .16, 55.1, 56.95, -.5, -.3); W.relief(s.stone, course(55.0, 55.13), .07, -.7); W.relief(s.stone, course(55.13, 55.82).difference(bay), 0, -.5); head = course(55.82, 56.21).difference(slit)
        for h in heads: head = head.difference(h)
        W.relief(s.buff, rect(-1.72, 55.13, 1.72, 55.76).difference(slit), -.25, -.5)                                                       # the slabs the columns stand before
        W.relief(s.stone, head, .03, -.5); W.relief(s.wall, course(56.21, 56.9).difference(slit), 0, -.5); W.relief(s.stone, course(56.9, 57.31).difference(slit), .03, -.5); W.relief(s.wall, course(57.31, 57.69), 0, -.5); W.relief(s.stone, Polygon([(-rake(57.69) + .1, 57.69), (rake(57.69) - .1, 57.69), (0, 58.05)]), .03, -.5)
        s.row(W, [e * (.228 + .456 * i) for e in (-1, 1) for i in range(4)], lambda X: post(X, s.stone, 0, [(.13, 55.1), (.13, 55.19), (.085, 55.25), (.075, 55.3), (.07, 55.64), (.1, 55.67), (.09, 55.7), (.155, 55.79), (.155, 55.86)]))
        for z, d, h in ((0, .16, .13), (-.14, .07, .15)):                                                                                   # the coping, with a moulding under it
            W.relief(s.stone, Polygon([(-3.14, 54.45 + z), (0, 58.19 + z), (3.14, 54.45 + z), (3.14, 54.45 + z + h * 1.5), (0, 58.19 + z + h * 1.5), (-3.14, 54.45 + z + h * 1.5)]), d, -.8)
        W.relief(s.brick, Polygon([(-3.25, 54.12), (3.25, 54.12), (0, 58.15)]), -.55, -.76); W.relief(s.tiles, Polygon([(-3.4, 53.4), (0, 57.5), (3.4, 53.4), (3.4, 53.66), (0, 57.76), (-3.4, 53.66)]), -.74, -1.3); s.F.block(s.clay, (-18.1, -17.5, C - .1, C + .1), 57.66, 57.83)          # and the roof runs on to the back of it
        for e in (-1, 1): s.F.wall(FRONT, C - e * 4.115, 270 + e * 45).moved(d=1.255).box(s.stone, *sorted((e * .12, e * -.3)), 54.45, 54.95, -.1, .05)
        # under the orders the jambs run on, one plane with the turrets' faces, to the foot of the window
        for e in (-1, 1):
            q = lambda p: [(b, C - e * u) for b, u in p]; s.F.extrude(s.wall, Polygon(q([(-17.7, 2.17), (-17.8, 2.17), (-19.22, 3.6), (-17.7, 3.6)])), G, 47.52); s.F.extrude(s.stone, Polygon(q([(-17.7, 2.13), (-17.82, 2.13), (-18.92, 3.24), (-18.7, 3.4), (-17.7, 3.4)])), 47.5, 47.72)
        s.window(s.F.wall(-17.8, C, 'W')); s.screen(); s.porch()
    def window(s, X):
        """The great window: five lights under ogee heads, the middle one taller and carrying a cusped wheel, and bars that climb from every point to the arch."""
        o = arched(LIGHT, SILL); n = o.buffer(-.12, join_style='mitre').simplify(.004); bars = lambda L, w=.055, d=.1: strokes(X, s.stone, L, w, d, -.1, n)
        X.relief(s.pane, n.buffer(.04, join_style='mitre').simplify(.004), 0, -.2); X.relief(s.stone, o.difference(n), .2, -.1)
        bars([[(.42, SILL), (.42, 53.3)], [(1.27, SILL), (1.27, 52.5)]], .11, .17); bars([[(1.72, 50.66), (1.72, 51.9)], [(.845, 50.66), (.845, 52.95)]], .08, .14); bars([[(0, 51.62), (0, 51.98)]], .09, .14)
        for c, u, z in ((1.68, .07, 47.56), (1.68, -.21, 48.28), (1.68, .07, 49.0), (.845, -.07, 47.2), (.845, .21, 48.64), (.845, -.21, 49.36), (0, .07, 47.92), (0, -.21, 48.64), (0, .21, 47.2), (0, -.07, 50.08), (-.845, .07, 47.2), (-.845, -.21, 47.92), (-.845, .21, 48.64), (-1.68, -.07, 47.2), (-1.68, .21, 48.28), (-1.68, -.21, 49.0), (.64, 0, 51.9), (-1.07, .05, 51.6), (1.07, 0, 51.3), (-.64, .05, 52.2)):
            X.box(s.quarry, c + u - .066, c + u + .066, z + .02, z + .34, -.05, .018)                                                                                                      # a few darker, greener quarries
        ogee = lambda c, h, z, t: [[(c + e * x * h, z + y * (t - z)) for x, y in ((1, 0), (.93, .24), (.68, .5), (.32, .7), (.1, .86), (0, 1))] for e in (-1, 1)]
        for z in [SILL + .36 * i for i in range(1, 18)]: X.relief(s.lead, rect(-2.2, z - .012, 2.2, z + .012).intersection(n), .025, -.05)                  # leading
        for u in (0, .14, .28): bars([[(c + e * u, SILL + .1), (c + e * u, 53.3)] for c in (0, .845, 1.68) for e in (-1, 1)][::1 if u else 2], .016, .02)
        for c in (1.68, .845): bars(ogee(c, .425 if c < 1 else .41, 49.92, 50.72), .085, .15); [spurs(X, s.stone, k * c, .41, 50.0, .11, -.1, n) for k in (-1, 1)]
        strokes(X, s.stone, ogee(0, .42, 50.78, 51.66), .085, .15, -.1, n, False); spurs(X, s.stone, 0, .42, 50.95, .11, -.1, n)
        one = lambda L, w=.06, d=.12: strokes(X, s.stone, L, w, d, -.1, n); one([[(0, 51.95), (.07, 52.07), (.24, 52.2), (.38, 52.34), (.41, 52.46), (.36, 52.57), (.2, 52.67), (.06, 52.78), (0, 52.9)]], .08, .15)      # the wheel
        one([[(.3, 52.27), (.17, 52.37), (.13, 52.44)], [(.3, 52.62), (.16, 52.56), (.12, 52.49)], [(0, 52.9), (.06, 53.06), (.2, 53.2), (.34, 53.06), (.42, 52.92)], [(.42, 51.98), (.3, 51.97), (.2, 51.9)], [(0, 51.9), (.12, 51.96), (.2, 51.9)], [(.42, 52.24), (.3, 52.12), (.1, 52.0)]])
        for c, h, t in ((.645, .17, 52.92), (1.07, .17, 52.52), (1.5, .17, 52.0), (1.86, .14, 50.98)): one([[(c + e * x * h, t - y) for x, y in ((1, .5), (.95, .3), (.45, .17), (0, 0))] for e in (-1, 1)], .05); one([[(c + e * h, t - .46), (c + e * .5 * h, t - .4), (c + e * .36 * h, t - .47)] for e in (-1, 1)], .045, .1)
        X.box(s.stone, -2.2, 2.2, SILL - .16, SILL + .05, -.1, .28); X.box(s.lead, -2.1, 2.1, SILL + .04, SILL + .1, -.1, .18)
        low = rect(-2.18, 44.85, 2.18, SILL - .1); hole = [trefoil(u, 44.98, 46.1, .315, .56) for u in (-1.7, -.87, .87, 1.7)]                                      # a row of four small ones, half behind the porch
        for h in hole: low = low.difference(h)
        X.relief(s.stone, low, .16, -.15); X.box(s.pane, -2.1, 2.1, 44.9, 46.2, -.14, .02)
        for u in (-2.13, -1.285, 1.285, 2.13): s.at(X, u).box(s.stone, -.045, .045, 44.9, 46.24, .1, .22)
    def screen(s):
        """The low wall before the window's foot, between the turrets' buttresses: a stone head with small merlons, a lantern each side, and a sloping ledge behind."""
        W = s.F.wall(-19.73, C, 'W')
        for e in (-1, 1):
            u = sorted((e * 1.5, e * 3.44)); W.box(s.wall, *u, G, 44.34, -.6, 0); s.foot(W.moved(u=e * 2.47, d=-.58), .98, .58, True); W.box(s.stone, *u, 44.32, 44.58, -.6, .05); s.row(W, [e * (2.3 + .28 * i) for i in range(5)], lambda X: X.box(s.stone, -.115, .115, 44.56, 44.68, -.2, .05))
            W.moved(turn=90).relief(s.stone, Polygon([(-1.95, 44.3), (-.2, 44.3), (-.2, 44.56), (-1.95, 45.0)]), *sorted((-e * .1, -e * 3.44), reverse=True))
            X = s.at(W, e * 2.92)
            if s.year > 1975: X.box(s.iron, -.03, .03, 44.22, 44.28, 0, .3); X.box(s.iron, -.11, .11, 44.16, 44.24, .1, .34); X.box(s.p('#e6d3a0', GLASS), -.08, .08, 43.9, 44.17, .13, .31)
        W.box(s.slab, 2.1, 3.4, 41.24, 41.84, -.05, .03); [W.box(s.cut, 2.75 - h, 2.75 + h, z, z + .03, 0, .036) for z, h in ((41.72, .42), (41.61, .5), (41.5, .36), (41.39, .48))]                 # the stone of 1914, its words unread
    def porch(s):
        W = s.F.wall(-19.8, C, 'W'); d = .5; roof = Polygon([(-1.6, 44.2), (1.6, 44.2), (0, 45.72)]); body = Polygon([(-1.6, G), (1.6, G), (1.6, 44.2), (0, 45.72), (-1.6, 44.2)])
        ashlar(W, s.mix, s.joint, body.difference(arched(eased(DOORHOOD, 11), G - 1)), 41.26 - 4 * .35, .35, ((-.62, .62), (-1.0, 0, 1.0)), 0, -d - .1); W.relief(s.lead, roof, -d - .05, -2.0); W.box(s.stone, -1.6, 1.6, G, 44.22, -2.0, -d - .2); orders(W, s.stone, s.buff, eased(DOORHOOD, 11), eased(DOOR, 11), 42.95, 4, d, -d - .1, .3)
        W.relief(s.stone, arched([(x * 1.06, z + .07) for x, z in DOORHOOD], 42.95).difference(arched(DOORHOOD, 42)), .08, -.05); W.relief(s.stone, Polygon([(-1.66, 44.1), (0, 45.68), (1.66, 44.1), (1.66, 44.3), (0, 45.9), (-1.66, 44.3)]), .1, -2.0)
        for e in (-1, 1):
            q = Polygon([(-u if e < 0 else u, -v) for u, v in ((1.4, 0), (1.34, 0), (.84, d), (.84, .65), (1.4, .65))]); W.prism(s.stone, q, G, 42.97)                                     # the jamb, splayed, two shafts before it on a corbel
            W.prism(s.stone, Polygon([(e * u, -v) for u, v in ((1.42, -.07), (1.3, -.07), (.77, d - .04), (.84, .6), (1.42, .6))]), 42.86, 42.98)
            for u, v in ((1.2, -.08), (1.0, -.28)): post(W, s.stone, v, [(.12, 42.02), (.12, 42.07), (.085, 42.12), (.07, 42.17), (.07, 42.7), (.1, 42.74), (.08, 42.78), (.13, 42.9)], u=e * u)
            W.prism(s.stone, Polygon([(e * u, -v) for u, v in ((1.42, -.02), (1.3, -.13), (.84, d - .18), (.84, .6), (1.42, .6))]), 41.94, 42.03); W.prism(s.stone, Polygon([(e * u, -v) for u, v in ((1.38, 0), (1.32, -.02), (.84, d - .05), (.84, .6), (1.38, .6))]), 41.66, 41.95)          # the ledge they stand on, and its corbel
            scroll(s.at(W, e * 1.43).moved(w=43.1), s.buff, .62, e); P, c = s.F.wall(-20.1, C - e * 1.91, 'W'), .36                                                                                     # the piers, each under a stone pyramid that leans back to the wall
            pier(P, s.mix, s.joint, c, 41.24, 43.74, .95, 7, 1 - e); P.moved(turn=90).relief(s.stone, Polygon([(-.95, G), (.1, G), (.1, 41.14), (0, 41.26), (-.95, 41.26)]), c + .07, -c - .07); P.box(s.stone, -c - .05, c + .05, 43.7, 43.8, -.95, .05)
            loft(s.stone, [[P.P(x, z, y) for x, y in ((-h, f), (h, f), (h, -.95), (-h, -.95))] for h, f, z in ((c + .03, .03, 43.78), (.02, -.26, 44.8))])
            R = s.F.wall(0, C - e * 1.12, 'S'); rail = [(-19.72, 41.9), (-19.86, 41.98), (-20.05, 41.9), (-20.85, 41.3), (-20.98, 41.3), (-21.0, 41.42)]                                  # two handrails, scrolled at each end
            if s.year > 1975: strokes(R, s.iron, [rail, [(-19.95, 40.6), (-19.95, 41.9)], [(-20.72, 40.3), (-20.72, 41.38)]], .045, .022, -.022, both=False)
        X = W.moved(d=-d); X.box(s.leaf, -.84, .84, G, 43.02, -.1, -.03); X.box(s.iron, -.84, .84, 43.0, 43.1, -.1, .03); head = arched(DOOR, 42.9).intersection(rect(-1, 43.05, 1, 50)); X.relief(s.pane, head, -.08, -.14)
        for u, t in ((0, 44.02), (-.31, 43.9), (.31, 43.9), (-.61, 43.6), (.61, 43.6)): head = head.difference(pointed(u, 43.14, t, .115, 4))
        X.relief(s.leaf, head, -.01, -.1)
        [X.box(s.void, u - .012, u + .012, 40.84, 43.0, -.08, -.018) for u in (-.56, -.28, 0, .28, .56)]; s.steps(W, s.grey, -1.45, 1.45, 3, 40.36, 40.84, -.5, .36)

    # ---- the sides
    def side(s, k):
        """The nave's and the chancel's long face, 'N' or 'S': a light in the middle of every bay, a gableted buttress between."""
        N, E, e = s.face(k, NAVE), s.face(k, CHANCEL), -1 if k == 'N' else 1; U = lambda b: e * b; mid = [FRONT + (i + .5) * BAY for i in range(6)]; W0, W1 = sorted((U(-17.3), U(MIDDLE))); E0, E1 = sorted((U(MIDDLE), U(EAST)))
        foot = {i: (44.87 if i != 2 else 45.75) for i in range(6) if not (k == 'N' and i == 2)}; wall = rect(W0, G, W1, 51.1); span = {4.37: 0, 6.94: 0}; HW, CW = .47, .33
        for i, z in foot.items(): wall = wall.difference(pointed(U(mid[i]), z, 49.72, HW, 6))
        panels(N, s.wall, wall, [U(FRONT + i * BAY) for i in range(1, 6)] + [U(mid[i]) + q for i in foot for q in (-.55, 0, .55)], (44.87, 48.9, 49.78), 0, -.5); choir = rect(E0, G, E1, 52.25)
        for b in span: choir = choir.difference(pointed(U(b), 45.95, 50.35, CW, 6))
        panels(E, s.wall, choir, (U(5.655),) + tuple(U(b) + q for b in span for q in (-.41, 0, .41)), (45.95, 49.77, 50.4), 0, -.5)
        for W, u0, u1 in ((N, W0, W1), (E, E0, E1)): W.moved(turn=90).relief(s.stone, Polygon([(-.1, G), (.08, G), (.08, PLINTH - .06), (.01, PLINTH), (-.1, PLINTH)]), -u0, -u1)
        for i, z in foot.items(): light(s.at(N, U(mid[i])), s.stone, s.pane, z, 49.72, HW, 45.97 if i != 2 else None, BAY / 2 - .34, (.79, .62))
        if k == 'N': [s.at(N, U(mid[i]) + .5).box(s.void, -.09, .09, 42.3, 42.45, -.1, .012) for i in (0, 1)]                                                                         # air bricks
        for b in span: light(s.at(E, U(b)), s.stone, s.pane, 45.95, 50.35, CW, 47.12, .97, (.62, .47), net=False, ogee=False); s.at(E, U(b)).box(s.void, -.13, .13, 42.55, 42.68, -.1, .01)
        for i in range(1, 6): X = s.at(N, U(FRONT + i * BAY)); gablet_buttress(X, s.wall, s.brick, s.deep, s.slope, G, .35, (.66, 47.75, 48.75), (.4, 49.6), 50.3); s.foot(X, .35, .66)
        X = s.at(E, U(5.655)); X.box(s.wall, -.3, .3, G, 48.5, -.1, .6); X.box(s.wall, -.29, .29, 48, 50.1, -.1, .36); X.box(s.wall, -.1, .1, 50.0, 51.4, -.1, .2); s.foot(X, .3, .6)
        Y = X.moved(turn=90); Y.relief(s.slope, Polygon([(-.1, 48.45), (.62, 48.45), (.62, 48.52), (.3, 49.0), (-.1, 49.0)]), .3, -.3); Y.relief(s.slope, Polygon([(-.1, 50.05), (.38, 50.05), (.38, 50.12), (.02, 50.85), (-.1, 50.85)]), .3, -.3); Y.relief(s.slope, Polygon([(-.1, 51.38), (.21, 51.38), (.02, 51.6), (-.1, 51.6)]), .1, -.1)
        s.eaves(N, *sorted((U(-17.62), U(1.78))), 51.15); s.eaves(E, *sorted((U(2.5), U(8.5))), 52.25); s.pipe(E, U(3.52), G, 51.7)
    def south_door(s):
        """The doorway in the third bay, its gable carried between two buttresses, four orders of brick dying on blocks of stone."""
        W = s.face('S', 6.27, FRONT + 2.5 * BAY); arch = [(1.2, 42.9), (1.17, 43.35), (1.02, 43.8), (.72, 44.2), (.36, 44.44), (0, 44.58)]; door = [(.8, 42.9), (.78, 43.2), (.66, 43.56), (.45, 43.84), (.22, 44.0), (0, 44.08)]
        [W.relief(s.wall, Polygon([(-2.05, G), (2.05, G), (2.05, 44.12), (1.68, 44.12), (0, 45.6), (-1.68, 44.12), (-2.05, 44.12)]).difference(arched(arch, G - 1)).intersection(rect(x, 0, x + 9, 99)), 0, -.95) for x in (-9, 0)]; orders(W, s.brick, s.deep, arch, door, G, 4, .5, -.8); W.relief(s.deep, arched([(x * 1.18, z + .2) for x, z in arch], 42.4).difference(arched(arch, 42)), .07, -.05)
        W.relief(s.slope, Polygon([(-1.8, 44.02), (0, 45.58), (1.8, 44.02), (1.8, 44.2), (0, 45.78), (-1.8, 44.2)]), .1, -.95)
        for e in (-1, 1):
            W.box(s.stone, *sorted((e * 1.66, e * 2.1)), 44.0, 44.24, -.9, .07); W.box(s.stone, *sorted((e * .79, e * 1.5)), 41.98, 42.2, -.7, .05); boss(W, s.buff, e * 1.43, 42.4, .1, .12, .14); W.box(s.stone, *sorted((e * 1.2, e * 2.11)), G, PLINTH, -.8, .07)
        X = W.moved(d=-.55); X.box(s.leaf, -.8, .8, G, 42.95, -.15, -.03); X.box(s.leaf, -.8, .8, 42.9, 43.02, -.15, .04); X.relief(s.pane, arched(door, 42.85), -.06, -.15); [X.box(s.leaf, u - .03, u + .03, 42.95, 43.85 - .8 * u * u, -.1, 0) for u in (-.48, -.16, .16, .48)]; X.box(s.void, -.012, .012, 40.9, 42.9, -.08, -.018)
        s.steps(W, s.grey, -1.18, 1.18, 3, 40.45, 40.9, -.6, .3)
        D = s.at(s.face('S', CHANCEL), 6.95); q = [(.4, 43.35), (.37, 43.55), (.22, 43.78), (0, 43.9)]; D.relief(s.deep, arched([(x * 1.45, z + .2) for x, z in q], 43.2).difference(arched(q, 43)), .06, -.1)      # the priest's door, which only the drawing shows
        D.relief(s.stone, arched([(x * 1.2, z + .08) for x, z in q], 41.2).difference(arched(q, 41)), .04, -.1); D.relief(s.leaf, arched(q, 41.2), .025, -.1); s.steps(D, s.stone, -.55, .55, 4, 40.5, 41.55, 0, .28)

    # ---- the east end
    def east(s):
        W = s.F.wall(9.68, C, 'E'); lights = ((0, 53.3, .53), (-2.07, 52.1, .47), (2.07, 52.1, .47)); wall = Polygon([(-3.3, G), (3.3, G), (3.3, 54.1), (0, 58.05), (-3.3, 54.1)])
        rake = lambda z: (58.15 - z) * 2.9 / 3.5; course = lambda z0, z1: Polygon([(-rake(z0), z0), (rake(z0), z0), (rake(z1), z1), (-rake(z1), z1)])
        for u, t, h in lights: wall = wall.difference(pointed(u, 45.85, t, h, 6))
        panels(W, s.wall, wall.difference(pointed(0, 55.0, 56.4, .24, 5)), (-2.7, -1.44, -.66, 0, .66, 1.44, 2.7), (45.85, 51.28, 52.25, 53.5, 54.9, 56.6), 0, -.5); W.relief(s.stone, rect(-.3, 54.9, .3, 56.5).difference(trefoil(0, 55.08, 56.3, .18, .4)), -.12, -.5); W.box(s.pane, -.2, .2, 54.95, 56.4, -.45, -.3)
        for u, t, h in lights: X = s.at(W, u); light(X, s.stone, s.pane, 45.85, t, h, 48.17, net=False, rim=.17, ogee=False); X.relief(s.deep, pointed(0, t - 1.5, t + .3, h + .2, 6).difference(pointed(0, 40, t, h, 6)), .08, -.1)
        W.relief(s.brick, Polygon([(-3.25, 54.12), (3.25, 54.12), (0, 58.15)]), -.34, -.5)                                           # a plain back to the gable, which is what shows from far off
        W.relief(s.deep, pointed(0, 55.85, 56.75, .44, 5).difference(pointed(0, 50, 56.4, .24, 5)), .1, -.1); [boss(W, s.buff, e * .46, 55.78, .08, .09, .16) for e in (-1, 1)]
        for z0, z1, c in ((54.62, 55.0, 0), (55.55, 55.95, .24), (56.25, 56.58, .5)): W.relief(s.stone, (course(z0, z1).difference(rect(-c, 50, c, 60)) if c else course(z0, z1)), .035, -.1)
        W.relief(s.stone, Polygon([(-.38, 57.62), (.38, 57.62), (0, 58.05)]), .035, -.1)
        W.relief(s.stone, Polygon([(-2.98, 54.5), (0, 58.05), (2.98, 54.5), (2.98, 54.75), (0, 58.3), (-2.98, 54.75)]), .14, -.62)
        W.box(s.wall, -3.2, 3.2, G, 45.55, -.1, .17); W.moved(turn=90).relief(s.stone, Polygon([(-.1, 45.52), (.22, 45.52), (.22, 45.62), (.02, 45.86), (-.1, 45.86)]), 3.1, -3.1); W.moved(d=.17).moved(turn=90).relief(s.stone, Polygon([(-.1, G), (.08, G), (.08, PLINTH - .06), (.01, PLINTH), (-.1, PLINTH)]), 3.1, -3.1)
        for e in (-1, 1):                                                                                                                                                          # two piers between the lights, each ending in a blunt little spirelet
            X = s.at(W, e * 1.07); X.box(s.wall, -.3, .3, G, 53.38, -.1, .42); X.moved(turn=90).relief(s.slope, Polygon([(-.1, 53.34), (.44, 53.34), (.44, 53.42), (.02, 53.86), (-.1, 53.86)]), .34, -.34); s.foot(X, .3, .42)
            post(X, s.brick, .1, [(.03, 53.55), (.25, 53.85), (.25, 54.42)], 8); post(X, s.stone, .1, [(.28, 54.4), (.28, 54.47), (.02, 55.0)], 8)

    # ---- the vestry wing, and the low rooms built beside it in the 1950s
    def vestry(s):
        b0, b1, a1 = WING; c = (b0 + b1) / 2; W = s.F.wall(c, a1, 'N'); three = ((0, 46.95, .22), (-.71, 46.62, .21), (.71, 46.62, .21)); wall = Polygon([(-1.3, G), (1.3, G), (1.3, 48.05), (0, 49.5), (-1.3, 48.05)])
        frame = rect(-1.16, 44.1, 1.16, 44.4).union(rect(-1.02, 44.3, 1.02, 46.45)).union(rect(-1.16, 46.4, 1.16, 46.8)).union(rect(-.4, 46.7, .4, 47.2))
        for u, t, h in three: wall = wall.difference(pointed(u, 44.3, t, h, 5)); frame = frame.difference(pointed(u, 44.33, t - .04, h - .025, 5))
        W.relief(s.wall, wall, 0, -.4); W.relief(s.stone, frame, .05, -.3); W.box(s.pane, -1, 1, 44.2, 47, -.35, -.22); [W.box(s.stone, u - .22, u + .22, 45.55, 45.63, -.3, -.12) for u in (-.71, 0, .71)]
        for z0, z1 in ((47.95, 48.27), (48.62, 48.98)): h0, h1 = ((49.45 - z) / 1.12 for z in (z0, z1)); W.relief(s.stone, Polygon([(-h0, z0), (h0, z0), (h1, z1), (-h1, z1)]), .035, -.1)
        W.relief(s.stone, Polygon([(-1.25, 48.02), (0, 49.42), (1.25, 48.02), (1.25, 48.24), (0, 49.66), (-1.25, 48.24)]), .12, -.5)
        for e in (-1, 1):
            X = s.at(W, e * 1.57); X.box(s.wall, -.38, .38, G, 48.0, -.45, .2); X.box(s.stone, -.38, .38, 47.98, 48.45, -.47, .22); X.box(s.stone, -.44, .44, 48.42, 48.56, -.53, .28); [X.box(s.stone, u - .14, u + .14, 48.54, 48.75, -.5, .25) for u in (-.29, 0, .29)]; X.box(s.stone, -.43, .43, G, PLINTH, -.4, .27)
        E, V = s.F.wall(b1, -45.8, 'E'), s.F.wall(b0, -45.8, 'W'); s.F.block(s.wall, (b0 + .04, b1 - .04, C + NAVE - .3, a1 - .3), G, 47.15); q = b1 - b0
        R = s.F.wall(c, a1 - .35, 'N'); R.box(s.tiles, -q / 2 - .22, q / 2 + .22, 47.05, 47.12, -5.2, 0); R.relief(s.tiles, Polygon([(-q / 2 - .22, 47.12), (q / 2 + .22, 47.12), (0, 49.38)]), 0, -5.2); s.F.block(s.clay, (c - .08, c + .08, C + NAVE, a1 - .4), 49.28, 49.44); s.row(E, [-2.45 + .3 * i for i in range(17)], lambda X: X.moved(d=c - b1).relief(s.clay, Polygon([(-.145, 49.4), (.145, 49.4), (.09, 49.56), (-.09, 49.56)]), .04, -.04))
        for X in (E, V): X.box(s.deep, -2.5, 2.5, 46.6, 46.7, -.1, .05); X.box(s.brick, -2.5, 2.5, 46.86, 47.06, -.1, .15); s.row(X, [-2.37 + .26 * i for i in range(19)], lambda Y: Y.box(s.brick, -.065, .065, 46.7, 46.88, -.05, .11)); X.box(s.iron, -2.5, 2.5, 47.02, 47.14, .14, .32)
        V.box(s.stone, -1.26, .46, 46.3, 46.56, -.1, .03); V.box(s.pane, -1.1, .3, 45.5, 46.3, -.1, .012); [V.box(s.stone, u - .07, u + .07, 45.5, 46.32, -.1, .03) for u in (-.63, -.17)]; [V.box(s.stone, *u, 45.36, 45.52, -.1, .03) for u in ((-1.24, -1.06), (.26, .44))]; s.pipe(V, -2.47, G if s.year < 1958 else 44.4, 46.7); [s.pipe(s.face('N', NAVE), -b, 47.2, 50.6) for b in (WING[0] - .14, WING[1] + .14)]
        for X in (E, V): X.moved(turn=90).relief(s.stone, Polygon([(-.1, G), (.08, G), (.08, PLINTH - .06), (.01, PLINTH), (-.1, PLINTH)]), 2.5, -2.55)
        W.box(s.stone, -1.2, 1.2, G, PLINTH, -.1, .08); W.box(s.void, -1.16, -.98, 42.74, 42.92, -.1, .012)
        if s.year < 1958:                                                                                                                                                           # a boarded door under a stone lintel, hard by the corner pier
            V.box(s.stone, -2.4, -1.22, 43.18, 43.42, -.1, .035); V.box(s.leaf, -2.37, -1.4, 40.95, 43.18, -.1, .095); [V.box(s.void, u - .01, u + .01, 41.0, 43.13, 0, .107) for u in (-2.21, -2.05, -1.88, -1.72, -1.56)]; V.box(s.stone, -2.4, -1.3, G, 40.95, -.1, .32)
    def annexe(s):
        """The low rooms of 1958 round the vestry wing's foot: parapets, arches with quoined stone round them, and doors at each end."""
        b0, b1, a1 = -14.82, 5.8, -42.78; N = s.F.wall(0, a1, 'N'); arches = [FRONT + (i + .5) * BAY for i in (3, 4, 5)]; small = (3.85, -13.0); four = lambda h, z, t: [(h, z), (.97 * h, z + .45 * (t - z)), (.72 * h, z + .76 * (t - z)), (.36 * h, z + .92 * (t - z)), (0, t)]
        shift = lambda q, u: Polygon([(x + u, z) for x, z in q.exterior.coords]); big, tiny = arched(four(.56, 42.75, 43.33), G - 1), arched(four(.24, 43.08, 43.33), 42.1)
        wall = rect(-b1, G, -b0, 44.6).difference(rect(-WING[1], G - 1, -WING[0], 50))
        for b in arches: wall = wall.difference(shift(big, -b))
        for b in small: wall = wall.difference(shift(tiny, -b))
        panels(N, s.low, wall, (-4.8, -2.15, 1.24, 4.59) + tuple(q - b for b in arches for q in (-.76, .76)) + tuple(q - b for b in small for q in (-.38, .38)), (42.1, 42.75, 43.5), 0, -.4); s.F.block(s.low, (b0 + .42, b1 - 1.3, C + CHANCEL - .2, a1 - .42), G, 44.3); s.F.block(s.lead, (b0 + .3, b1 - .3, C + CHANCEL - .2, a1 - .3), 44.28, 44.4)
        def surround(X, q, h, z0, step=.36, w=.3):
            n = max(1, round((42.95 - z0) / step)); t = max(z for _, z in q.exterior.coords); r = [rect(-h - (w if i % 2 else .6 * w), z0 + i * step, h + (w if i % 2 else .6 * w), z0 + (i + 1) * step) for i in range(n)]; top = z0 + n * step; o = arched(four(h + w, min(top, t - .45), t + w * 1.05), z0)
            for p in r: o = o.union(p)
            lower = o.intersection(rect(-9, top - .001, 9, 60)); body = lower
            for p in r: body = body.union(p)
            halves(X, s.stone, body.buffer(0).simplify(.004).difference(q.buffer(-.025, join_style='mitre').simplify(.002)), .05, -.27)
        for b in arches: X = s.at(N, -b); surround(X, big, .56, 40.54); X.box(s.pane, -.56, .56, G, 43.35, -.38, -.28); X.relief(s.leaf, big.difference(big.buffer(-.1, join_style='mitre')).intersection(rect(-9, 40.9, 9, 99)), -.16, -.3); X.box(s.leaf, -.07, .07, 40.9, 43.24, -.3, -.15); X.box(s.leaf, -.5, .5, G, 41.2, -.3, -.15)
        for b in small: X = s.at(N, -b); surround(X, tiny, .24, 41.9); X.box(s.pane, -.3, .3, 42, 43.35, -.3, -.2)
        for b in (4.85, 2.2): s.at(N, -b).box(s.grey, -.09, .09, 43.42, 43.6, -.05, .02)
        for b in (-.6, -1.72): X = s.at(N, -b); X.moved(turn=90).relief(s.iron, Polygon([(0, 43.6), (.12, 43.55), (.34, 43.82), (.3, 43.98), (0, 43.95)]), .13, -.13)                                # two floodlights, and a lantern under one
        X.box(s.iron, -.09, .09, 43.38, 43.45, .05, .25); X.box(s.p('#e6d3a0', GLASS), -.07, .07, 43.14, 43.38, .08, .22)
        E = s.F.wall(b1, -46.0, 'E'); ring = rect(-3.2, G, 3.22, 44.6)
        for q in ((.3, 1.62), (2.24, 3.24), (-3.0, -2.11), (-1.3, -.94)): E.box(s.stone, *q, G, 41.05, -.3, .08)
        for u, h in ((-1.71, .36), (-.38, .54)): ring = ring.difference(rect(u - h, G - 1, u + h, 43.3))
        panels(E, s.low, ring.difference(shift(tiny, 1.93)), (.8, 1.55, 2.31), (42.1, 43.08, 43.5), 0, -.4); E.box(s.leaf, -2.1, -1.32, G, 43.35, -.32, -.2); E.box(s.pane, -2.0, -1.42, 42.85, 43.25, -.2, -.17); E.box(s.void, -.95, .2, G, 43.35, -1.25, -1.15); [E.box(s.low, u, u + .1, G, 43.4, -1.25, -.39) for u in (-1.02, .16)]; [E.box(s.grey, u - .09, u + .09, 43.42, 43.6, -.05, .02) for u in (1.1, 2.75)]; surround(s.at(E, 1.93), tiny, .24, 41.9); E.box(s.pane, 1.6, 2.26, 42, 43.35, -.3, -.2); E.box(s.leaf, 1.66, 2.2, G, 41.78, -.1, .03)
        V = s.F.wall(b0, -44.95, 'W'); door = arched(four(.52, 42.55, 43.1), G - 1); panels(V, s.low, rect(-2.17, G, 3.4, 44.6).difference(door), (-.72, .72), (42.55, 43.25), 0, -.4); surround(V, door, .52, 40.5, .44, .33); V.box(s.leaf, -.5, .5, G, 43.1, -.3, -.2); V.box(s.stone, -.9, .9, G, 40.72, -.1, .35)
        for z0, z1, o in ((44.2, 44.28, .05), (44.56, 44.74, .08)):                                                                                                                  # the string and the coping, right round
            for q in ((b0 - o, WING[0] - .02, a1 - .34, a1 + o), (WING[1] + .02, b1 + o, a1 - .34, a1 + o), (b0 - o, b0 + .34, C + NAVE + .5, a1 - .33), (b1 - .34, b1 + o, C + CHANCEL + .3, a1 - .33)): s.F.block(s.cope if z0 > 44.5 else s.stone, q, z0, z1)
        for q in ((b0 - .08, WING[0] - .4, a1 - .3, a1 + .08), (WING[1] + .4, b1 + .08, a1 - .3, a1 + .08)):
            X = N; lo, hi = -q[1], -q[0]; gaps = sorted([(-b - .62, -b + .62) for b in arches if lo < -b < hi]); u = lo
            for g0, g1 in gaps + [(hi, hi)]: (X.box(s.stone, u, g0, G, 41.05, -.3, .08) if g0 - u > .05 else None); u = g1
        s.pipe(N, -5.64, G, 44.0); s.pipe(N, 7.42, G, 44.0); s.pipe(V, -1.95, G, 44.0)
        

    # ---- the fleche
    def fleche(s):
        """A stone lantern astride the ridge: a battered base under a moulded sill, a belfry you see through, an open parapet of posts, and a spire of copper."""
        b, a = FRONT + 2.5 * BAY, C; F = s.F; q = lambda h: (b - h, b + h, a - h, a + h); F.frustum(s.stone, q(1.64), q(1.42), 54.9, 58.62); F.block(s.void, q(.16), 58.5, 61.3); F.block(s.stone, q(1.3), 60.72, 60.84); F.block(s.lead, q(1.05), 60.82, 61.25)
        rib = [(-.1, 55.3), (.37, 55.3), (.2, 58.6), (.14, 61.0), (.1, 62.1), (-.1, 62.1)]; lights = (-.74, 0, .74)
        for k in range(4):
            W = F.wall(b, a, k * 90).moved(d=1.33); front, plate = rect(-1.3, 58.6, 1.3, 60.85), rect(-1.25, 58.6, 1.25, 60.8)
            for u in lights: front = front.difference(pointed(u, 58.74, 60.42, .27, 5)); plate = plate.difference(trefoil(u, 58.74, 60.2, .15, .5))
            panels(W, s.stone, front, (-.37, .37), (), 0, -.14); panels(W, s.stone, plate, (-.37, .37), (), -.13, -.27)
            for z, h, d in ((58.56, .17, .13), (60.8, .13, .1)):                                                                                                                   # sill and string, stepping out round every rib
                W.box(s.stone, -1.3, 1.3, z, z + h, -.1, d); s.row(W, (-.37, .37), lambda X: X.box(s.stone, -.13, .13, z - .01, z + h + .01, 0, d + .12))
            s.row(W, [-1.12 + .16 * i for i in range(15)], lambda X: X.box(s.stone, -.04, .04, 60.72, 60.81, -.05, .06))
            def bay(X):
                X.relief(s.stone, pointed(0, 59.95, 60.62, .36, 4).difference(pointed(0, 50, 60.44, .265, 4)), .1, -.05); X.box(s.stone, -.05, .05, 60.9, 62.02, -.12, 0)                # its hood, and over it a post under a little spreading cap
                loft(s.stone, [[X.P(x, z, y - .06) for x, y in ((-r, r), (r, r), (r, -r), (-r, -r))] for r, z in ((.055, 61.98), (.13, 62.1), (.13, 62.15), (.03, 62.28))])
            s.row(W, lights, bay); W.box(s.stone, -1.2, 1.2, 60.9, 61.5, -.28, -.16); W.box(s.iron, -1.15, 1.15, 61.84, 61.9, -.09, -.04)
            for u in (-.37, .37):
                X = s.at(W, u); X.moved(turn=90).relief(s.stone, Polygon(rib), .075, -.075); loft(s.stone, [[X.P(x, z, y) for x, y in ((-r, r), (r, r), (r, -r), (-r, -r))] for r, z in ((.1, 62.05), (.1, 62.14), (.085, 62.17), (.01, 63.0))])
            # at the corner a buttress set on the diagonal, its head a gablet with the ridge running out level, and a pier that goes on to a crocketed pinnacle
            e, f = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]; x, y = b + e * 1.33, a + f * 1.33; D = F.wall(x, y, 45 + 90 * k); D.moved(turn=90).relief(s.stone, Polygon([(-.4, 54.6), (1.06, 54.6), (.56, 59.5), (.56, 59.8), (-.4, 59.8)]), .2, -.2)
            D.relief(s.stone, Polygon([(-.21, 59.76), (.21, 59.76), (.21, 59.85), (0, 60.52), (-.21, 59.85)]), .58, -.17)
            quad = lambda h, z: [D.P(u, z, d) for u, d in ((-h, h), (h, h), (h, -h), (-h, -h))]; top = s.mix[2]
            D.box(s.joint, -.16, .16, 59.7, 62.5, -.16, .16); [D.box(s.mix[(i + k) % 3], -.2, .2, 59.82 + .385 * i, 60.19 + .385 * i, -.2, .2) for i in range(7)]
            loft(top, [quad(.23, 62.48), quad(.23, 62.58), quad(.2, 62.62), quad(.05, 64.0), quad(.07, 64.06), quad(.012, 64.42)]); reach = lambda z: .2 - .15 * (z - 62.62) / 1.38
            for z in (62.74, 63.06, 63.38, 63.7):                                                                                                                                  # a bud up each arris
                for g in (-1, 1):
                    for h in (-1, 1): o = D.moved(u=g * reach(z), d=h * reach(z)); loft(top, [[o.P(u, w, d) for u, d in ((q, 0), (0, -q), (-q, 0), (0, q))] for q, w in ((.03, z - .04), (.06, z + .04), (.02, z + .12))])
        # the spire, dark below its lucarnes and toward its head, green between
        prof = ((1.0, 61.2), (.9, 61.7), (.68, 63.9), (.57, 65.65), (.43, 66.9), (.2, 69.45)); at = lambda z: float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof]))
        s.turned(s.verdigris, b, a, list(prof)); loft(s.verdigris, [[s.P(b + x * h, a + y * h, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, z in ((.6, 61.3), (.12, 69.5))]); k8 = 1 / math.cos(math.pi / 8); arris = lambda i, z, o: s.P(b + (at(z) + o) * k8 * math.cos(math.radians(22.5 + 45 * i)), a + (at(z) + o) * k8 * math.sin(math.radians(22.5 + 45 * i)), z)
        for z0, z1 in ((61.25, 61.7), (61.7, 64.0), (66.95, 69.42)):                                                                                                               # the dark panels lie on it face by face: the middle distance drops them and keeps the spire
            for i in range(8): loft(s.streak, [[arris(i, z, .04), arris(i + 1, z, .04), arris(i + 1, z, -.05), arris(i, z, -.05)] for z in (z0, z1)])
        for z in (65.65, 66.9): [loft(s.streak, [[arris(i, y, o), arris(i + 1, y, o), arris(i + 1, y, -.05), arris(i, y, -.05)] for o, y in ((0, z), (.07, z + .02), (.065, z + .06), (0, z + .08))]) for i in range(8)]
        for i in range(8):                                                                                                                                                         # a rolled seam up every arris
            t = math.radians(22.5 + 45 * i); ring = lambda z: [s.P(b + (at(z) * k8 + u) * math.cos(t) - v * math.sin(t), a + (at(z) * k8 + u) * math.sin(t) + v * math.cos(t), z) for u, v in ((-.04, -.025), (.05, -.025), (.05, .025), (-.04, .025))]
            loft(s.copper, [ring(z) for z in (64.1, 65.65, 66.9, 69.43)])
        s.turned(s.streak, b, a, [(.17, 69.37), (.25, 69.45), (.24, 69.51), (.14, 69.53), (.06, 70.3), (.1, 70.35), (.1, 70.4), (.05, 70.43), (.04, 70.5)]); s.turned(s.copper, b, a, [(.03, 70.48), (.07, 70.54), (.09, 70.6), (.07, 70.66), (.03, 70.71)], 8)
        s.turned(s.copper, b, a, [(.02, 70.65), (.013, 71.5 if s.year > 1975 else 71.0)], 4)
        for k in range(4):                                                                                                                                                         # four hooded louvres, each under a flared roof on brackets, with a spike
            W = F.wall(b, a, k * 90); loft(s.verdigris, [[W.P(x, z, y) for x, y in ((-h, f), (h, f), (h, g), (-h, g))] for h, f, g, z in ((.44, 1.16, .5, 64.02), (.45, 1.17, .5, 64.07), (.17, .84, .45, 64.32), (.11, .68, .4, 64.45), (.05, .56, .4, 65.7))]); post(W, s.copper, .55, [(.02, 65.6), (.02, 65.86), (.045, 65.9), (.01, 65.98)], 4)
            W.box(s.void, -.2, .2, 62.6, 64.02, .5, .8); [W.box(s.lead, -.2, .2, 62.8 + .26 * i, 62.86 + .26 * i, .66, .88) for i in range(5)]
            for u in (-.28, .22): W.moved(u=u + .03).moved(turn=90).relief(s.streak, Polygon([(.5, 62.5), (.8, 62.5), (.84, 63.3), (.93, 63.72), (1.1, 64.03), (.5, 64.03)]), .03, -.03)
        s.arms(b, a); F.extrude(s.lead, Polygon([(b - 1.75, a - 1.9), (b + 1.75, a - 1.9), (b + 1.75, a + 1.9), (b - 1.75, a + 1.9)]), 55.0, 55.36)
    def arms(s, b, a):
        """Under the belfry's sill, painted shields today, on the two faces photographs show; round stone bosses before the 1980s. Whose arms they are is not known: the colours are as seen."""
        wall = lambda side: s.F.wall(b, a, side).moved(d=1.45)
        if s.year < 1975: [boss(wall(k), s.stone, 0, 58.25, .15, .15, .16) for k in ('N', 'W', 'S', 'E')]; return
        heater = lambda h, z: Polygon([(-h, z), (h, z), (h, z - 1.0 * h), (.8 * h, z - 1.65 * h), (.45 * h, z - 2.15 * h), (0, z - 2.5 * h), (-.45 * h, z - 2.15 * h), (-.8 * h, z - 1.65 * h), (-h, z - 1.0 * h)])
        blue, white, red, pale, green = (s.c(h, .15) for h in ('#3f6685', '#d5dadb', '#b0523d', '#7fa0ae', '#56806f')); out, field = heater(.25, 58.56), heater(.185, 58.495)
        N, E = wall('N'), wall('E'); N.relief(pale, out, .1, -.05); N.relief(green, Polygon([(-.03, 58.1), (.03, 58.1), (.045, 58.3), (.03, 58.46), (-.03, 58.46), (-.045, 58.3)]), .115, .05)
        E.relief(white, out, .1, -.05); E.relief(white, field, .125, .05); E.relief(red, rect(.02, 58.3, .15, 58.47), .14, .1); E.relief(red, rect(-.1, 58.14, .01, 58.26), .14, .1)
        border = out.difference(field)
        for u0, z0 in ((-.25, 58.5), (-.07, 58.5), (.12, 58.5), (.16, 58.3), (-.28, 58.28), (.1, 58.08), (-.2, 58.06), (-.06, 57.9)):
            for g in getattr(border.intersection(rect(u0, z0, u0 + .1, z0 + .1)), 'geoms', [border.intersection(rect(u0, z0, u0 + .1, z0 + .1))]):
                if g.geom_type == 'Polygon' and g.area > .001: E.relief(blue, g.simplify(.002), .115, .05)

    def build(s):
        F = s.F; F.block(s.brick, (-17.3, MIDDLE, C - NAVE + .45, C + NAVE - .45), G, 51.0); F.block(s.brick, (MIDDLE - .5, 9.2, C - CHANCEL + .45, C + CHANCEL - .45), G, 52.2)
        F.block(s.wall, (1.9, 2.6, C - NAVE, C + NAVE), G, 51.1)                                                       # where the nave steps in to the chancel, mostly behind the turrets
        s.roof(-17.6, MIDDLE + .2, 5.76, 51.15, 51.83, 57.77); s.roof(MIDDLE + .2, 8.55, 4.88, 52.25, 52.88, 57.75); s.roof(8.55, 9.3, 3.6, 53.0, 54.3, 57.75)
        F.block(s.clay, (-17.6, 9.25, C - .1, C + .1), 57.66, 57.83); s.row(F.wall(0, C, 'S'), [-17.45 + .3 * i for i in range(89)], lambda X: X.relief(s.clay, Polygon([(-.145, 57.78), (.145, 57.78), (.09, 57.94), (-.09, 57.94)]), .04, -.04))
        for e, k in ((1, 'N'), (-1, 'S')): s.turret(FRONT, C + e * 4.115, ('W', k)); s.turret(MIDDLE, C + e * 4.115, (k,)); s.east_turret(e); s.side(k)
        s.west(); s.south_door(); s.east(); s.vestry(); s.fleche()
        if s.year > 1975: s.tablet()
        if s.year >= 1958: s.annexe()
        return s.out('Horsfall Chapel' + ('' if s.year >= 1975 else ' as first built'))


def chapel(year=2027): return Chapel(year).build()
