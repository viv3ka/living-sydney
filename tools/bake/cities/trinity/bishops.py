"""Bishops' (Frederick Wyatt, 1878), Trinity College:
the first building put up for students to live in, named for Bishops Perry and Moorhouse. Dark brick banded in cream and red, in two floors. A bell tower
stands over an open porch, whose wide arch to the west is carried on one column and whose pointed doorway to the south is the college's front door; the
tower has a pair of lights over the college's tablet, a band of quatrefoils, small lights in pairs on columns, a belfry, and a steep slate cap with a lead
platform and iron cresting. North of it come a great gable with a two-storey bay under a small gable of its own, two gablets, and an eight-sided bay; south
and east, a hipped wing with two stone-capped chimneys, and a long plain back to Sharwood Court.

Most of its windows have straight-sided heads, like a tent: two legs of red brick at 45 degrees, a cream stone set on its corner where they meet, a smaller
one over it, a course of headers outside and a stone at each foot. The rest are pointed arches of red brick about a stone key. cities/trinity/
bishops_parts.py draws both, in walls with real reveals. The pale bands are cream brick, as their joints show in the college's photograph; the heads' stones,
sills, strings, copings, porch and chimney caps are stone, and the base is bluestone. The walls are in English bond with pale joints, the wing of 1957 in stretchers only; the app draws both.

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): every wall's plane, to about 0.1 m; the roofs, whose ridges, hips and valleys are drawn through its
    points; the tower at each stage, which is oblong (3.2 by 4.2 m), not square; most chimneys.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 815064: the plan's corners.
  The college's "Bishops.jpg" (6000 pixels, from the south-west). Its camera was worked out from 20 surveyed corners and the cream bands, which are
    level all round; every one falls within about 0.1 m, but for the recess between the gablets, which it shows narrower than the footprints do. Each
    front was then laid out flat and to scale, and the windows, bands, arches and stones below are read from that, to about 0.05 m on the tower, the bay
    and the south wing and 0.1 m further north.
  Two photographs of 1878 and soon after, before the ivy, in the college's "Timeline: 150 Years of Trinity" (Charles Nettleton; Trinity College Archives)
    and "Where Bishops' lifts its ivy'd tower" (State Library Victoria). The second was measured the same way, and gives the ground floor of the two
    gablets, the eight-sided bay and the south front, now under ivy.
  Hayball's page on the A C C Farran Hall, "Trinity-College-Dining-Hall_Thurston-Empson_Screen_09" (Sharwood Court): the east front about the northern
    chimney, measured the same way to about 0.15 m. Openwork's "Openwork_057_Trinity-College_05" (the court's landscape architects), from the other side
    of the court, shows two more windows to each floor north of it, and sets them at a 60.9 and 63.5, to about 0.2 m.
  The college's "about-campus.png", from the air to the north: the roofs, which slates are old and which new, the west chimneys, the north of the tower.
  The history session's dossier (Trinity College Archives MM 003012 to 003014, and J. W. Lindt's and Neil Murray's photographs in the State Library): the
    north-west corner, a wing of bathrooms of 1957 (the finished wing, MM 003014, shows the recess beside it: an old light to each floor at a 62.5, and
    the foot stone of another, at a 64.06, that the wing closed); the shields, all blank; the flowers carved on the tower's bosses; the finials.
  Lindt's plate (SLV H2008.59/29, about 1882) and Murray's (SLV H88.33/169, 1945-54), at full size, for how it is put together: corners cut off between
    stone stops on the tower and the gablets, jambs splayed between stops, the sunk panel round the tower's pair, the porch's piers set back under their
    arch, the bricks of each head and arch, the three weatherings under the belfry, the last in lengths between its openings.
  "Trinity college university of melbourne" on Wikimedia Commons: the west front, as a check. Nothing is copied from any of them.

Estimated: the east front south of the lean-to, laid out as the north part's mirror: no photograph shows it, and the point cloud's colours bear out its
three upper lights (its strongest marks there are at a 40.1, 44.5 and 47.5, for 40.1, 44.45 and 47.1 drawn) and say nothing clear of the lower; the
lean-to's own windows; the tower's
east side above the roofs, drawn as its west; the recess beside the great gable, whose windows only the aerial shows; the north end's bands; the porch
inside; the small south windows of the north-west wing. No night photograph was found: nothing is floodlit, and which
windows are lit is a guess.
The creeper is as the college's photograph has it, its leaves one rough face; on the octagon and along the south front its edge is partly behind bushes.
The north end is plain because nothing shows an opening in it: Clarke's cloister roof stands against it up to 47.6 and the bridge of 1969-70 meets it, and
what is left above is one even colour in the point cloud.
Left out: the curved corners of the sashes, the leaves on the porch column's capital, the tablet's words, which no
photograph shows clearly enough to read, the joints of the stone dressings, the bell, the floodlight, aerial and signs.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely.ops import unary_union
from cities.melbourne_forum import loft
from cities.trinity.kit import Kit
from cities.trinity.bishops_parts import Face, Dress, slab, arch, foil, diamond, span, shield, rays, BACK, GLASS

TOP, PLOT, MOST = 63.35, (43.0, 61.7, 29.1, 68.1), 82000         # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have
G, EAVE = 41.8, 51.4                                             # below the ground; the walls' tops

# the walls, from the survey: each corner (b, a), anticlockwise from the south wing's south-west corner
PLAN = [(49.02, 30.18), (60.95, 30.18), (60.95, 36.1), (58.67, 36.1), (58.67, 67.7), (53.2, 67.7), (53.2, 67.36), (47.06, 67.36), (47.06, 63.8), (49.9, 63.8), (49.9, 61.75), (49.0, 62.45), (46.9, 62.45), (45.34, 61.2), (45.34, 59.1), (46.9, 57.8), (48.1, 57.8),
        (48.1, 55.27), (47.52, 55.27), (47.52, 51.87), (48.1, 51.87), (48.1, 50.82), (47.52, 50.82), (47.52, 47.36), (48.1, 47.36), (48.1, 44.56), (45.2, 44.56), (45.2, 43.55), (43.98, 43.55), (43.98, 38.45), (45.2, 38.45), (45.2, 37.52),
        (46.22, 37.52), (46.22, 33.46), (49.02, 33.46)]


WING, JOINED = 1957, 1883                                         # the bathroom wing; Clarke's against the north end


def bishops(year=2027):
    """The building in a year: today's, or as it was (cities/trinity/bishops_past.py)."""
    k = Kit(); F = k.F; now = year >= WING; s = Dress(k, not now, year > JOINED); brick, red, black, cream, buff, worn, lead, blue, slate, old = s.brick, s.red, s.black, s.cream, s.buff, s.worn, s.lead, s.blue, s.slate, s.old
    west = lambda b: F.wall(b, 0, 'W'); south = lambda a: F.wall(0, a, 'S'); east = lambda b: F.wall(b, 0, 'E'); north = lambda a: F.wall(0, a, 'N')   # u is -a, b, a, -b
    # ---- the core the glass is set in, a wall's thickness inside every front: plain boxes, which lod.py leaves as they are far off; none over the porch
    for q in ((49.35, 60.62, 30.51, 35.77), (53.3, 58.34, 35.0, 67.37), (49.35, 53.6, 33.5, 45.0), (48.43, 53.6, 44.0, 61.5), (50.23, 53.6, 61.4, 64.6), (47.39 if now else 50.23, 53.5, 64.13, 67.03), (45.53, 53.0, 37.85, 44.23), (47.85, 48.9, 47.69, 50.49),
              (47.85, 48.9, 52.2, 54.94), (45.67, 48.8, 59.4, 60.9), (46.9, 48.8, 58.3, 62.11)): F.block(brick, q, G, EAVE - .22)

    def face(W, u0, u1, top=EAVE, ends=(0, 0), low=True):
        """A front from u0 to u1, its ends cut short by a wall's thickness where its neighbour's end closes the corner; on it the cream band at the upper
        floor with its black course, and under it the plinth of cream brick on bluestone."""
        f = Face(W, rect(u0 + ends[0] * BACK, G, u1 - ends[1] * BACK, top)); f.band(buff, 47.22, 47.62); f.band(black, 47.11, 47.22, 1)
        if low: W.box(buff, u0 - .07 * (not ends[0]), u1 + .07 * (not ends[1]), 42.55, 43.0, -.1, .07); W.box(worn, u0 - .07 * (not ends[0]), u1 + .07 * (not ends[1]), 43.0, 43.07, -.1, .06); W.box(blue, u0 - .1 * (not ends[0]), u1 + .1 * (not ends[1]), G, 42.55, -.1, .1)
        return f
    def belts(f, upper=True, lower=True, mid=False, sill=False, **kw):
        """The cream bands at the springing of each floor's arches, each on a course flecked with red; mid: one between; sill: one under the lower sills."""
        for z, on in ((50.14, upper), (45.98, lower)):
            if on: f.band(buff, z - .37, z, **kw); f.band(black, z - .45, z - .37, 1, **kw)
        if mid: f.band(buff, 48.97, 49.3, **kw)
        if sill: f.band(buff, 43.68, 44.0, **kw)
    def grow(f, today=(), then=(), seed=1):
        """Creeper: where it grew when the college's photograph was taken, or through the years 1888 to 1957 as Murray's shows it about 1950."""
        for i, q in enumerate(today if now else then if year > JOINED else ()): s.creeper(f, q, seed + i)
    def eaves(W, us, z=51.42): k.row(W, us, lambda X: s.tail(X, 0, z, cream))
    def gutter(m, pts, z, d=.07): [F.plan(m, [(p[0], p[1]) for p in pts], z, z + 2 * d)]

    # ---- the south wing: its west end, and its long south front
    f = face(west(49.02), -33.5, -30.18); belts(f); s.point(f, -31.79, .31, 48.42, 50.14, .38); s.point(f, -31.79, .31, 43.8, 45.98, .38); f.done(brick)
    grow(f, [[(-32.9, 47.2), (-32.4, 47.1), (-31.3, 46.85), (-31.15, 46.0), (-31.3, 45.1), (-30.7, 44.7), (-30.1, 44.3), (-30.1, 47.5), (-31.6, 47.52), (-32.9, 47.4)]], [[(-33.3, 43.3), (-30.1, 43.2), (-30.1, 50.9), (-31.0, 50.6), (-32.2, 51.0), (-33.3, 50.4)]], 1)
    f = face(south(30.18), 49.02, 60.95, ends=(1, 0)); belts(f)
    for z, sp in ((48.35, 50.14), (43.77, 45.98)):
        s.point(f, 53.62, .70, z, sp, .25, .07, stone=False, two=True, wide=.3); s.point(f, 55.42, .36, z, sp, .42, wide=.3); s.point(f, 59.45, .72, z, sp, .25, .07, stone=False, two=True, wide=.3)
    f.done(brick); grow(f, [[(49.0, 44.7), (49.6, 44.2), (49.9, 42.5), (52.2, 42.5), (52.7, 43.6), (53.4, 44.6), (54.4, 46.1), (56.1, 46.0), (56.3, 43.7), (56.7, 43.2), (58.2, 43.3), (58.8, 44.6), (59.2, 46.1), (60.95, 46.2), (60.95, 47.4), (57.0, 47.6), (53.0, 47.55), (49.0, 47.6)]],
         [[(49.0, 42.35), (60.95, 42.35), (60.95, 49.0), (58.0, 50.9), (54.0, 50.4), (52.2, 51.3), (50.0, 51.0), (49.0, 50.6)]], 3); f = face(east(60.95), 30.18, 36.1, ends=(1, 0)); f.done(brick); f = face(north(36.1), -60.95, -58.67, ends=(1, 0)); f.done(brick)
    eaves(west(49.02), [-33.15 + .78 * i for i in range(4)]); eaves(south(30.18), [49.35 + .82 * i for i in range(2)] + [52.75 + .82 * i for i in range(10)])

    # ---- the tower: an open porch below, a pair of lights and the college's tablet over it, a band of quatrefoils, four small lights, then the belfry
    def shaft(W, u, d, z0, z1, r, ring=None, cap=.22, m=cream, foot=.24):
        """A small column standing d out from W at u: a moulded base on a block, a ring about its middle, and a bell of a capital under a square stone."""
        P = W.P(u, 0, d) - F.O; b, a = float(P @ F.B), float(P @ F.A); z = z1 - cap; j = [(r, ring - .06), (1.6 * r, ring - .03), (1.6 * r, ring + .03), (r, ring + .06)] if ring else []
        k.turned(m, b, a, [(1.6 * r, z0), (1.6 * r, z0 + .3 * foot), (1.2 * r, z0 + .55 * foot), (1.35 * r, z0 + .75 * foot), (r, z0 + foot), *j, (r, z), (1.25 * r, z + .1 * cap), (1.05 * r, z + .2 * cap), (1.6 * r, z + .75 * cap), (1.6 * r, z1)], 8)
    T0, T1, S0, S1, Tc = 46.22, 49.43, 33.46, 37.9, 35.68
    f = face(west(T0), -37.52, -S0, 51.3); W = f.W
    # the porch's wide arch on a column, its stone head pierced by a quatrefoil between two trefoils
    c = -35.62; hw, sp, rise = 1.34, 45.66, .86; great = arch(c, sp, sp, hw, rise, .1, 6); low = rect(c - .88, 43.8, c + .88, 45.78); f.cut(great, arch(c, sp, sp, hw + .4, rise + .46, .1, 6)); f.cut(rect(c - hw, 43.8, c + hw, 45.7)); bandy = arch(c, sp - .2, sp, hw + .4, rise + .46, .1, 6).difference(great).intersection(rect(-99, sp, 99, 99))
    f.lay(s.rose, rays(bandy, c, 44.3, .075), 2); f.lay(red, bandy, 2); f.lay(cream, bandy.intersection(Polygon([(c - .13, 46.3), (c + .13, 46.3), (c + .22, 47.05), (c - .22, 47.05)])), 4); [f.lay(cream, Polygon([(c + e * .9, 45.62), (c + e * 1.8, 45.62), (c + e * 1.8, 45.94), (c + e * 1.6, 46.0), (c + e * hw, sp), (c + e * .9, sp)]), 4) for e in (-1, 1)]
    slab(W, brick, rect(c - hw - .01, 43.8, c + hw + .01, 45.7).difference(low.union(great)), -.1, -BACK)                                       # the piers, set back under the arch
    head = great.difference(unary_union([foil(c, 46.13, .2, 4), foil(c - .5, 46.05, .12, 3), foil(c + .5, 46.05, .12, 3), low])); slab(W, cream, head, -.1, -BACK)
    for e in (-1, 1): W.moved(u=c + e * .88, turn=0).relief(cream, Polygon([(0, 45.78), (0, 45.5), (-e * .07, 45.53), (-e * .2, 45.72), (-e * .2, 45.78)]), -.1, -BACK)
    W.box(cream, c - .17, c + .17, 45.68, 45.78, -.36, -.03); shaft(W, c, -.2, 43.82, 45.7, .085, 44.72, .17, s.stone('#a9a29a')); W.box(cream, c - 1.36, c + 1.36, 43.58, 43.82, .03 - BACK, .1)
    f.lay(red, rect(c - 1.3, 43.07, c + 1.3, 43.58), 2); porch = f; f.cut(rect(-36.68, 47.62, -34.72, 51.0)); f = Face(W.moved(d=-.07), rect(-36.69, 47.61, -34.71, 51.0), BACK - .07)   # from here the panel sunk in the front over it W.box(buff, c - .15, c + .15, 43.13, 43.43, 0, .05)
    # the tablet, and the pair over it
    now and W.box(s.cement, -36.5, -34.84, 47.62, 48.06, 0, .03); W.box(lead if now else cream, -36.69, -34.7, 48.05, 48.2, 0, .14); [W.box(cream, u - .08, u + .08, 47.62, 48.05, 0, .07) for u in (-36.59, -34.8)]; W.relief(worn, shield(-35.7, 47.62, .46, .44), .11, 0)
    [s.peak(f, u, .33, 48.2, 50.15, stone=True, sill=False) for u in (-36.14, -35.26)]; f.lay(red, rect(-36.68, 50.9, -34.72, 51.0), 2); f.done(brick); f = porch; [f.lay(cream, rect(u - .14, 50.68, u + .14, 50.95), 4) for u in (-36.82, -34.58)]
    def cinch(f, u0=-999, u1=999): f.band(buff, 49.0, 49.34, 3, u0, u1); f.band(black, 48.92, 49.0, 1, u0, u1); f.band(red, 48.76, 48.92, 2, u0, u1)
    cinch(f, -99, -36.7); cinch(f, -34.72, 99); f.band(red, 51.0, 51.17, 2); f.cut(rect(-S0 - .12, 48.42, -S0 + 1, 50.2)); f.done(brick); s.cant(T0, S0, 1, 1, 48.42, 50.2, .12, ((49.0, 49.34),))
    grow(f, (), [[(-37.5, 42.35), (-36.95, 42.35), (-36.9, 45.9), (-35.9, 46.9), (-35.3, 46.9), (-34.3, 46.1), (-34.2, 43.0), (-33.5, 43.0), (-33.5, 50.4), (-34.6, 51.0), (-36.0, 50.95), (-37.5, 51.0)]], 5)
    g = face(south(S0), T0, 49.02, 51.3, ends=(1, 0), low=False); X = g.W; [X.box(m, u0, u1, z0, z1, -.1, d) for u0, u1 in ((T0, 46.8), (48.76, 49.02)) for m, z0, z1, d in ((buff, 42.55, 43.0, .07), (worn, 43.0, 43.07, .06), (blue, G, 42.55, .1))]; c = 47.78; cinch(g); g.band(red, 51.0, 51.17, 2); [g.lay(buff, q, 3) for q in (rect(46, 44.83, 46.72, 45.16), rect(48.86, 44.83, 49.1, 45.16))]
    door = arch(c, 42.0, 45.15, .97, 1.5, .15, 8); ring = arch(c, 45.0, 45.15, 1.2, 1.77, .15, 8).difference(door).intersection(rect(0, 45.15, 99, 99)); g.cut(door, ring); g.lay(black, ring, 1)
    for i in range(4):                                                                         # its arch: dark bricks with a red one here and there
        for e in (-1, 1): t = math.radians(10 + 21 * i + 5 * e); g.lay(red, ring.intersection(Polygon([(c, 45.1), (c + e * 3 * math.cos(t), 45.1 + 3 * math.sin(t) * 1.3), (c + e * 3 * math.cos(t + .05), 45.1 + 3 * math.sin(t + .05) * 1.3)])), 2)
    X.relief(cream, Polygon([(c - .15, 47.2), (c - .22, 46.95), (c - .1, 46.6), (c + .1, 46.6), (c + .22, 46.95), (c + .15, 47.2)]), .1, -.1); g.done(brick)
    inner = lambda q: arch(c, 42.0, 45.15, .97 - q, 1.5 - 1.1 * q, .15, 8); slab(X, s.pale, inner(0).difference(inner(.1)), -.12, -BACK); slab(X, cream, inner(.1).difference(inner(.24)), -.2, -BACK - .06)
    gloom, dim = k.c('#3b2b27'), k.c('#6d6049')                                                 # what the porch's own shade leaves of brick and stone
    # inside the porch: its floor, its dark walls with their cream bands, and the inner door
    F.block(blue, (46.4, 49.1, 33.6, 37.5), G, 42.98); F.block(gloom, (48.75, 49.3, 33.6, 37.6), 42.9, 47.3); F.block(gloom, (46.3, 49.0, 37.18, 37.6), 42.9, 47.3); F.block(k.dark, (46.5, 48.8, 33.7, 37.3), 46.95, 47.3)
    for z in (45.0, 46.2): F.block(dim, (48.71, 48.8, 33.8, 37.2), z, z + .3); F.block(dim, (46.5, 48.8, 37.14, 37.2), z, z + .3)
    west(48.75).relief(dim, arch(-35.6, 42.98, 45.0, .78, .8).difference(arch(-35.6, 42.9, 45.0, .6, .6)), .1, -.05); west(48.75).relief(s.door, arch(-35.6, 42.98, 45.0, .6, .6), .06, -.05)
    # four steps of bluestone, the sloping block beside them, and the two rails
    slab(south(S0).moved(u=46.98, turn=90), blue, Polygon([(0, G)] + [(1.3, G), (1.3, 42.4), (.98, 42.4), (.98, 42.56), (.66, 42.56), (.66, 42.72), (.34, 42.72), (.34, 42.88), (-.3, 42.88)] + [(-.3, G)]), 0, -1.9)
    south(S0).moved(u=46.75, turn=90).relief(blue, Polygon([(.1, G), (1.5, G), (1.5, 42.62), (1.2, 42.66), (.1, 43.0)]), .22, 0)
    for u in (47.1, 48.72) if now else (): s.roll(k.p('#b9bcc0'), (u, S0 - .25, 43.82), (u, S0 - 1.25, 43.36), .025); [k.turned(k.p('#b9bcc0'), u, S0 - x, [(.022, 42.3), (.022, z)], 6) for x, z in ((.25, 43.82), (1.25, 43.36))]
    # the buttress at the corner, in two lifts, and the thin column over it that stands in the corner's place
    for d, lo, hi, w in ((.22, 42.5, 46.17, .5), (.44, 42.5, 44.7, .62)):
        W.box(brick, -S0 - w, -S0 - .002, lo, hi, -.05, d)
        for z0, z1, d0, d1 in ((hi - .02, hi + .23, d + .05, d - .07), (hi + .22, hi + .47, d - .03, max(d - .24, .004))): W.moved(u=-S0, turn=90).relief(cream, Polygon([(-.1, z0), (d0, z0), (d0, z0 + .05), (d1, z1), (-.1, z1)]), w + .03, -.03)
    W.box(buff, -S0 - .69, -S0 + .08, 42.55, 43.0, 0, .51); W.box(blue, -S0 - .72, -S0 + .1, G, 42.55, 0, .54)
    for z0, z1 in ((48.13, 48.42), (50.2, 50.5)): F.block(cream, (T0 - .05, T0 + .3, S0 - .05, S0 + .36), z0, z1)
    k.turned(worn, T0 + .015, S0 + .015, [(.11, 48.4), (.11, 48.5), (.06, 48.56), (.06, 49.3), (.1, 49.33), (.1, 49.4), (.06, 49.43), (.06, 50.12), (.11, 50.2), (.11, 50.24)], 8)
    def rimmed(m, q, prof): loft(m, [[k.P(x, y, z) for x, y in ((q[0] - g, q[2] - g), (q[1] + g, q[2] - g), (q[1] + g, q[3] + g), (q[0] - g, q[3] + g))] for g, z in prof])
    low = (T0, T1, S0, S1); up = (46.19, 49.43, 33.62, 37.92); bell = (46.43, 49.07, 33.8, 37.6); rimmed(worn, low, [(0, 51.2), (.06, 51.26), (.1, 51.36), (.15, 51.38), (.15, 51.46), (.1, 51.5), (-.13, 51.74), (-.3, 51.74)])
    loft(brick, [[k.P(b, a, z) for b, a in ((46.8, 34.15), (48.7, 34.15), (48.7, n), (46.8, n))] for n, z in ((38.3, 47.3), (38.3, 48.3), (37.25, 48.3), (37.25, 57.3))])   # a core with a foot hidden in the house behind: wide enough for lod.py to keep the tower standing under its cap from far off
    F.block(brick, (T0 + .44, T1, S0 + .3, S1), 47.2, 51.3); F.block(brick, (up[0] + .33, up[1] - .33, up[2] + .33, up[3] - .33), 51.2, 54.9)
    us = (-37.12, -36.38, -35.24, -34.5)
    for i, j, x, y in ((0, 2, 1, 1), (0, 3, 1, -1), (1, 2, -1, 1), (1, 3, -1, -1)): s.cant(up[i], up[j], x, y, 51.6, 54.05, .12, ((52.8, 53.02),), (0, .22))    # its corners are cut off, up to a stone that squares them
    for sd, W, at in (('W', west(up[0]), 1), ('S', south(up[2]), 0), ('E', east(up[1]), 1), ('N', north(up[3]), 0)):
        m = {'W': -1, 'E': 1, 'S': 1, 'N': -1}[sd]; u0, u1 = sorted(m * x for x in (up[2:] if at else up[:2])); f = Face(W, rect(u0 + .33 * (1 - at), 51.6, u1 - .33 * (1 - at), 54.8)); mid = (u0 + u1) / 2
        if at: [f.cut(rect(x - .12, 51.6, x + .12, 54.27)) for x in (u0, u1)]
        if at:                                                                                # two pairs, each on a column of its own
            vs = [u * (1 if sd == 'W' else -1) for u in us]; vs.sort()
            for i, u in enumerate(vs): s.peak(f, u, .22, 52.32, 53.27, .17, .075, sill=False, feet=(-1, 1))
            for p in ((vs[0] + vs[1]) / 2, (vs[2] + vs[3]) / 2): gap = rect(p - .18, 52.56, p + .18, 53.2); f.cut(gap); slab(W, k.dark, gap, -.3, -.36); W.box(cream, p - .14, p + .14, 52.32, 52.56, -.3, .03); shaft(W, p, -.1, 52.56, 53.24, .075, None, .17); f.lay(cream, rect(p - .5, 52.18, p - .36, 52.36), 4); f.lay(cream, rect(p + .36, 52.18, p + .5, 52.36), 4)
            fours = [u * (1 if sd == 'W' else -1) for u in (-37.26, -36.18, -35.42, -34.32)]
        else:
            [s.peak(f, mid + e * .69, .22, 52.32, 53.27, .17, .075) for e in (-1, 1)]; fours = [mid - .93, mid, mid + .93]
        f.band(red, 51.72, 52.19, 1, min(fours), max(fours))
        for u in fours: q = foil(u, 51.95, .17, 4); f.lay(cream, rect(u - .25, 51.66, u + .25, 52.22).difference(q), 3); f.cut(q, rect(u - .25, 51.66, u + .25, 52.22)); slab(W, black, q, -.1, -BACK)
        f.lay(cream, diamond(mid, 54.3, .27), 5); [f.lay(cream, rect(*((u0, z, u0 + .33, z + .22) if e < 0 else (u1 - .33, z, u1, z + .22))), 4) for e in (-1, 1) for z in (54.05, 52.8)]; f.done(brick)
        # the belfry's foot: a string on carved bosses under two weathered slopes, then its openings
        n = 5 if at else 4; k.row(W, [u0 + (u1 - u0) * i / (n - 1) * .985 + .03 for i in range(n)], lambda X: (X.box(worn, -.11, .11, 54.64, 54.9, -.02, .15), X.relief(black, rect(-.085, 54.685, .085, 54.855), .165, .14), X.relief(worn, foil(0, 54.77, .085, 4, 45), .185, .15)))
        W = {'W': west(bell[0]), 'S': south(bell[2]), 'E': east(bell[1]), 'N': north(bell[3])}[sd]; u0, u1 = sorted(m * x for x in (bell[2:] if at else bell[:2])); mid = (u0 + u1) / 2; f = Face(W, rect(u0 + BACK * (1 - at), 55.2, u1 - BACK * (1 - at), 57.5)); f.band(cream, 55.97, 56.19, 3)
        for u in ((mid - .69, mid + .69) if at else (mid,)):
            hole = s.point(f, u, .37, 55.36, 56.19, .6, .15, .22, .07, stone=False, foot=0, sill=False, glass=False, key=.1); slab(W, k.dark, hole, -.3, -BACK - .06)
            tr = unary_union([foil(u, 56.43, .25, 3)] + [Polygon([(u + x - .055, 55.985), (u + x + .055, 55.985), (u + x, 56.13)]) for x in (-.22, 0, .22)]); two = unary_union([arch(u + e * .165, 55.3, 55.93, .135, .17, .1, 3) for e in (-1, 1)]); slab(W, cream, hole.intersection(rect(u - 1, 55.97, u + 1, 99)).difference(tr), -.12, -.24); slab(W, s.slat, hole.intersection(rect(u - 1, 55.3, u + 1, 55.975)).difference(two).simplify(.002), -.14, -.24)
            s.louvres(W, u, .33, 55.38, 55.95, -.29, -.17); s.louvres(W, u, .25, 56.18, 56.66, -.29, -.17)
        cuts = [u0] + [x for u in ((mid - .69, mid + .69) if at else (mid,)) for x in (u - .37, u + .37)] + [u1]                     # the top weathering, in lengths between the openings
        for x0, x1 in zip(cuts[::2], cuts[1::2]):
            e0, e1 = -1 if x0 == u0 else .07, -1 if x1 == u1 else .07; loft(worn, [[W.P(x + m * (q * d if q > 0 else q * (d if d > 0 else 0)), z, d) for d, z in ((-.2, 55.24), (.2, 55.24), (.2, 55.3), (0, 55.5), (-.2, 55.5))] for x, m, q in ((x0, 1, e0 if e0 < 0 else .3), (x1, -1, e1 if e1 < 0 else .3))])
        [f.lay(cream, rect(*((u0, z, u0 + .26, z + .24) if e < 0 else (u1 - .26, z, u1, z + .24))), 4) for e in (-1, 1) for z in (57.03, 55.46)]; f.done(brick)
    rimmed(worn, up, [(0, 54.6), (.05, 54.62), (.05, 54.68), (.02, 54.72), (.02, 54.86), (.17, 54.9), (.17, 54.98), (.09, 55.1), (.12, 55.12), (.12, 55.16), (.0, 55.29), (-.3, 55.29)]); F.block(brick, (bell[0] + .33, bell[1] - .33, bell[2] + .33, bell[3] - .33), 55.2, 57.5)
    # the cap: lead eaves and a gutter, steep slates between lead hips, a louvred lucarne on each side, and the iron crest
    rimmed(s.pipe, bell, [(.02, 57.3), (.06, 57.38), (.3, 57.52), (.3, 57.64), (.24, 57.68), (-.2, 57.7)]); lo = (bell[0] - .24, bell[1] + .24, bell[2] - .24, bell[3] + .24); hi = (47.38, 48.08, 35.22, 36.18); F.frustum(old, lo, hi, 57.66, 62.46)
    for i, j in ((0, 2), (1, 2), (1, 3), (0, 3)): s.roll(lead, (lo[i], lo[j], 57.66), (hi[i], hi[j], 62.46), .085)
    rimmed(k.c('#77756e'), hi, [(.0, 62.38), (.03, 62.5), (.12, 62.56), (.12, 62.64), (.05, 62.7), (-.1, 62.71)])
    frame, patina = k.c('#6b7782'), k.c('#8d978c')
    for sd, W, half in F.faces(hi):
        n = 3 if half > .4 else 2; p = 2 * half / n; W.box(k.iron, -half, half, 62.74, 62.77, -.02, .012); W.box(k.iron, -half, half, 63.0, 63.03, -.02, .012)
        for i in range(n):
            X = k.at(W, -half + (i + .5) * p); X.relief(k.iron, Point(0, 62.885).buffer(.115, 3).difference(Point(0, 62.885).buffer(.085, 3)), .012, -.012); X.relief(k.iron, Polygon([(-p / 2, 63.17), (-p / 4, 63.07), (0, 63.04), (p / 4, 63.07), (p / 2, 63.17), (p / 2, 63.2), (p / 4, 63.1), (0, 63.07), (-p / 4, 63.1), (-p / 2, 63.2)]), .012, -.012)
            [X.relief(k.iron, Polygon([(e * p / 2, 62.77), (e * p / 2, 62.8), (e * .08, 62.97), (e * .08, 62.94)]), .01, -.01) for e in (-1, 1)]
        for i in range(n + 1): X = k.at(W, -half + i * p); X.box(k.iron, -.016, .016, 62.68, 63.22, -.016, .016); X.relief(k.iron, Polygon([(0, 63.2), (.05, 63.245), (.018, 63.26), (.0, 63.35), (-.018, 63.26), (-.05, 63.245)]), .014, -.014)
        # the lucarne stands on the slope: its front upright, its little roof running back into the slates
        b0, b1, a0, a1 = lo; run = {'W': hi[0] - b0, 'E': b1 - hi[1], 'S': hi[2] - a0, 'N': a1 - hi[3]}[sd] / 4.8; b, a = (b0 + b1) / 2, (a0 + a1) / 2; L = {'W': west(b0), 'E': east(b1), 'S': south(a0), 'N': north(a1)}[sd].moved(u={'W': -a, 'E': a, 'S': b, 'N': -b}[sd]); d = -run * 1.2 + .03; f = Polygon([(-.23, 58.8), (.23, 58.8), (.23, 59.5), (0, 60.0), (-.23, 59.5)]); o = arch(0, 58.98, 59.5, .14, .17, .1, 3)
        L.relief(frame, f.difference(o), d, d - .1); L.relief(s.pipe, f, d - .09, d - 1.0); s.louvres(L, 0, .13, 58.99, 59.55, d - .095, d - .01, .11)
        for e in (-1, 1): L.relief(s.pipe, Polygon([(0, 60.36), (e * .38, 59.43), (e * .38, 59.34), (e * .31, 59.34), (0, 60.12)]), d + .09, d - .02)
        L.relief(patina, Polygon([(-.35, 59.36), (0, 60.2), (.35, 59.36), (.35, 59.44), (0, 60.3), (-.35, 59.44)]), d + .07, d - 1.0)

    # ---- the great gable, and the bay of two storeys on it
    c, h, foot, apex = -41.04, 3.52, 51.5, 56.72; tri = Polygon([(-44.56, G), (-37.52, G), (-37.52, foot), (c, apex), (-44.56, foot)]); f = face(west(45.2), -44.56, -37.52); f.o = tri; f.peak = (c, foot); W = f.W
    W.relief(brick, Polygon([(c - h + .1, foot), (c + h - .1, foot), (c, apex - .15)]), -.34, -.4); hole = arch(c + .03, 53.9, 53.95, .44, .84, .16, 5); o = arch(c + .03, 53.64, 54.1, .79, 1.0, .16, 5); f.cut(hole, o); f.lay(cream, o, 4); eye = arch(c + .03, 54.12, 54.16, .37, .56, .16, 5).union(foil(c + .03, 54.34, .33, 3)).intersection(hole); slab(W, cream, hole.difference(eye), -.16, -.3); slab(W, k.dark, hole, -.28, -BACK - .02); s.louvres(W, c + .03, .34, 54.14, 54.66, -.27, -.14); W.relief(cream, Polygon([(c - .42, 53.86), (c + .48, 53.86), (c + .48, 53.9), (c - .42, 53.9)]), .02, -.2)
    for z, u0, u1 in ((55.3, .46, .93), (54.07, 1.3, 1.86), (52.77, 2.22, 2.75)): [f.lay(cream, span(c + e * u0, c + e * u1, z, z + .28), 4) for e in (-1, 1)]
    f.lay(cream, Polygon([(c - .24, apex - .48), (c + .24, apex - .48), (c, apex)]), 4); [s.toes(f, c + e * h, e, foot) for e in (-1, 1)]; f.done(brick); grow(f, (), [[(-44.7, 42.35), (-43.4, 42.35), (-43.4, 50.6), (-44.0, 51.0), (-44.7, 50.4)]], 9); s.cope(W, c, h + .1, foot + .02, apex + .18, worn); [s.kneel(W, c + e * h, e, foot, cream) for e in (-1, 1)]; W.relief(worn, Polygon([(c - .16, apex - .05), (c + .16, apex - .05), (c + .2, apex + .12), (c + .1, apex + .2), (c + .1, apex + .27), (c - .1, apex + .27), (c - .1, apex + .2), (c - .2, apex + .12)]), .2, -.5)
    for e in (-1, 1): u = c + e * 1.84; W.relief(worn, Polygon([(u - .09, 54.12), (u + .09, 54.12), (u + .09, 54.3), (u + e * .02, 54.4), (u - .09, 54.3)]), .08, -.43)
    def cross(b, a, z, h, r):
        """A wrought finial: a spike through a knop, and four scrolled arms with a leaf standing in each."""
        k.turned(k.iron, b, a, [(.045, z - .1), (.022, z + .1), (.022, z + .27 * h), (.042, z + .3 * h), (.042, z + .33 * h), (.018, z + .36 * h), (.016, z + .7 * h), (.03, z + .73 * h), (.012, z + .77 * h), (.004, z + h)], 6)
        for t in (0, 90):
            X = F.wall(b, a, t)
            for e in (-1, 1): X.relief(k.iron, Point(e * .56 * r, z + .49 * h).buffer(.4 * r, 3).difference(Point(e * .56 * r, z + .49 * h).buffer(.3 * r, 3)), .014, -.014); X.relief(k.iron, Polygon([(0, z + .58 * h), (e * .5 * r, z + .71 * h), (e * .36 * r, z + .58 * h), (0, z + .5 * h)]), .012, -.012)
    cross(45.2, -c, apex + .25, 1.35, .28)
    f = face(south(37.52), 45.2, 46.22, ends=(1, 0)); f.done(brick); f = face(north(44.56), -48.1, -45.2, ends=(0, 1)); f.done(brick); q = [[(-48.1, 42.35), (-45.2, 42.35), (-45.2, 47.1), (-48.1, 47.0)]]; grow(f, q, q, 31)
    B0, A0, A1, bc = 43.98, 38.45, 43.55, -41.0; f = face(west(B0), -A1, -A0, 51.3); W = f.W; f.o = f.o.union(Polygon([(bc - 1.2, 51.2), (bc + 1.2, 51.2), (bc + 1.2, 51.4), (bc, 52.85), (bc - 1.2, 51.4)])); f.peak = (bc, 51.3)
    for z0, sp in ((48.1, 50.05), (43.83, 46.07)): [s.peak(f, u, hw, z0, sp) for u, hw in ((-42.55, .33), (-41.55, .42), (-40.45, .42), (-39.45, .33))]
    [W.relief(cream, shield(u, 47.64, .48, .46), .12, 0) for u in (-A1 + .25, bc, -A0 - .25)]                          # three plain shields along the band, at its ends and its middle
    # the sunk panel under the small gable: a lozenge with its sides cut off, edged in red, a cream point above and below, and a stone quatrefoil within
    z = 51.56; eight = lambda r, x: diamond(bc, z, r).intersection(rect(bc - x, 0, bc + x, 99)); f.lay(red, eight(.78, .62), 2); [f.lay(cream, diamond(bc, z, .9).intersection(rect(-99, *q)), 4) for q in ((z + .46, 99, 99), (0, 99, z - .46))]; [f.lay(cream, rect(bc + e * .6 - .08, z + y - .06, bc + e * .6 + .08, z + y + .06), 4) for e in (-1, 1) for y in (-.3, .3)]; hole = eight(.66, .48); f.cut(hole, eight(.78, .62)); eye = foil(bc, z, .46, 4, 45); slab(W, s.blank if now else k.gl, hole, -.19, -BACK - .02); slab(W, worn, hole.difference(eye), -.1, -.2)
    for e in (-1, 1) if not now else ():                                                      # it was glazed in small diamonds
        for i in range(-4, 5): v = Polygon([(bc + .13 * i - .7 * e - .012, z - .7), (bc + .13 * i - .7 * e + .012, z - .7), (bc + .13 * i + .7 * e + .012, z + .7), (bc + .13 * i + .7 * e - .012, z + .7)]).intersection(eye.buffer(.01)); slab(W, s.door, v, -.175, -.2)
    [slab(W, k.dark, foil(bc, z + e * .63, .09, 3, 90 * e), .09, .03) for e in (-1, 1)]; f.done(brick)
    grow(f, [[(-43.6, 43.3), (-42.95, 43.4), (-42.95, 45.9), (-42.2, 46.95), (-41.2, 46.9), (-39.9, 47.05), (-39.2, 47.15), (-39.3, 47.55), (-41.0, 47.75), (-42.2, 47.7), (-43.6, 47.9)]], [[(-43.6, 42.35), (-38.4, 42.35), (-38.4, 48.0), (-43.6, 48.0)], [(-43.6, 47.9), (-43.0, 47.9), (-42.95, 50.6), (-43.6, 50.9)], [(-39.0, 47.9), (-38.4, 47.9), (-38.4, 50.0), (-39.0, 49.6)]], 7)
    s.cope(W, bc, 1.3, 51.42, 52.98, worn, .09, .07, .5); cross(B0 + .05, -bc, 53.0, .8, .13); W.relief(worn, rect(bc - .09, 52.9, bc + .09, 53.02), .1, -.5)
    for W2, u, lo2 in ((south(A0), 44.78, (B0, 45.2)), (north(A1), -44.78, (-45.2, -B0))):
        f = face(W2, *lo2, 51.3, ends=((1, 0) if u > 0 else (0, 1))); s.peak(f, u, .25, 48.2, 50.1); s.peak(f, u, .25, 43.75, 46.08); f.done(brick)
    for W2, u0, u1 in ((west(B0), -A1 - .14, bc - 1.22), (west(B0), bc + 1.22, -A0 + .14), (south(A0), B0 + .005, 45.2), (north(A1), -45.2, -B0 - .005)):
        for z0, z1, d in ((51.16, 51.24, .05), (51.24, 51.34, .1), (51.34, 51.42, .07), (51.42, 51.56, .15)): W2.box(s.pale if d != .07 else worn, u0, u1, z0, z1, -.1, d)
    for e in (-1, 1):                                                                         # where the cornice stops against the small gable: a stone cut into three teeth
        X = west(B0).moved(u=bc + e * 1.42); X.box(cream, -.21, .21, 51.36, 51.56, -.05, .2); [X.relief(cream, Polygon([(u - .068, 51.37), (u, 51.14), (u + .068, 51.37)]), .2, -.02) for u in (-.14, 0, .14)]; [X.relief(k.dark, foil(u, 51.43, .03, 3), .215, .19) for u in (-.14, 0, .14)]
    F.block(brick, (B0 + .3, 45.5, A0 + .3, A1 - .3), G, 51.5); [s.hull(s.tin, [(b, 41.0 + e * a, z) for b, a, z in ((B0 - .2, 2.75, 51.56), (45.24, 2.75, 51.56), (B0 - .2, 1.18, 51.56), (45.24, 0, 51.56), (45.24, 1.75, 52.86), (45.24, 0, 52.86))]) for e in (-1, 1)]
    s.hull(s.tin, [(B0 + .4, 41.0 + e * 1.28, 51.42) for e in (-1, 1)] + [(45.24, 41.0 + e * 1.28, 51.42) for e in (-1, 1)] + [(B0 + .4, 41.0, 52.86), (45.24, 41.0, 52.86)])
    for t in (.36, .68):                                                                      # its sheets lap in three courses
        b, z = B0 - .2 + 1.42 * t, 51.575 + 1.3 * t
        for e in (-1, 1): s.roll(s.lap, (b, 41.0 + e * (1.2 * (1 - t) + .02), z), (b, 41.0 + e * (2.75 - t), z), .03); s.roll(s.lap, (b, 41.0 + e * (2.75 - t), z), (45.2, 41.0 + e * (2.75 - t), z), .03)
    for e in (-1, 1): s.roll(lead, (B0 - .2, 41.0 + e * 2.75, 51.58), (45.2, 41.0 + e * 1.75, 52.86), .05)
    s.roll(lead, (45.17, 39.25, 52.88), (45.17, 42.75, 52.88), .05); s.roll(lead, (B0 + .2, 41.0, 52.87), (45.2, 41.0, 52.87), .045)
    for e in (-1, 1): s.roll(lead, (B0 + .45, 41.0 + e * .93, 51.98), (45.18, 41.0 + e * .02, 52.9), .04)

    # ---- the two gablets, and the walls set back between them
    for g0, g1 in ((47.36, 50.82), (51.87, 55.27)):
        c = -(g0 + g1) / 2; h = (g1 - g0) / 2; foot, apex = 51.5, 53.95; f = face(west(47.52), -g1, -g0); W = f.W; f.o = Polygon([(-g1, G), (-g0, G), (-g0, foot), (c, apex), (-g1, foot)]); f.peak = (c, foot); belts(f, upper=False, sill=True)
        W.box(buff, -g1 - .0, -g0 + .0, 47.15, 47.6, -.1, .09); W.box(worn, -g1, -g0, 47.09, 47.16, -.1, .06)
        [s.peak(f, c + e * .42, .27, 48.13, 50.0) for e in (-1, 1)]; s.point(f, c + .06, .69, 43.67, 45.98, .3, .07, stone=False, two=True, wide=.3, sill=True)
        hole = s.point(f, c, .42, 51.9, 52.05, .66, .16, .2, .06, stone=False, foot=0, sill=False, glass=False, key=.09); slab(W, k.dark, hole, -.28, -BACK - .02); eye = arch(c, 52.0, 52.06, .33, .5, .16, 5).union(foil(c, 52.25, .3, 3)).intersection(hole); slab(W, cream, hole.difference(eye), -.16, -.28); s.louvres(W, c, .31, 52.02, 52.52, -.27, -.14); f.lay(cream, rect(c - .77, 51.62, c + .77, 51.9), 5)
        creep = ([[(-g1, 42.35), (-g0, 42.35), (-g0, 47.0), (c, 47.2), (-g1, 47.0)]], [[(-g1, 42.35), (-g0, 42.35), (-g0, 47.9), (c, 47.6), (-g1, 47.8)]], int(g0))
        for z0, u0, u1 in ((52.55, .6, .97),): [f.lay(cream, span(c + e * u0, c + e * u1, z0, z0 + .2), 4) for e in (-1, 1)]
        for e in (-1, 1): [f.lay(cream, span(c + e * (h - w), c + e * h, z, z + .28), 4) for z, w in ((50.0, .26), (48.0, .26))]; f.cut(span(c + e * (h - .1), c + e * (h + 1), 48.28, 50.0)); s.cant(47.52, -c - e * h, 1, e, 48.28, 50.0, .1)
        # the iron S of a tie rod, lying on its side
        for e in (-1, 1): a = np.radians(np.linspace(130, 360, 8) if e < 0 else np.linspace(180, -50, 8)); q = [(c + e * .125 + .165 * math.cos(x), 53.06 + .14 * math.sin(x)) for x in a]; now and W.relief(k.iron, Polygon(q + [(c + e * .125 + .085 * math.cos(x), 53.06 + .065 * math.sin(x)) for x in a[::-1]]), .07, 0)
        [s.toes(f, c + e * h, e, foot, .85) for e in (-1, 1)]; f.done(brick); grow(f, *creep); s.cope(W, c, h + .12, foot, apex + .18, worn); [s.kneel(W, c + e * h, e, foot - .02, cream, .7) for e in (-1, 1)]; W.relief(worn, rect(c - .09, apex + .05, c + .09, apex + .22), .1, -.46)
        s.hull(slate, [(47.75, g0 - .12, 51.32), (47.75, g1 + .12, 51.32), (50.75, g0 - .12, 51.32), (50.75, g1 + .12, 51.32), (47.75, -c, 53.84), (50.75, -c, 53.84)]); s.roll(lead, (47.9, -c, 53.86), (50.6, -c, 53.86), .07)
        for sd, a in (('S', g0), ('N', g1)): W = south(a) if sd == 'S' else north(a); f = face(W, *((47.52, 48.1) if sd == 'S' else (-48.1, -47.52)), ends=((1, 0) if sd == 'S' else (0, 1))); f.done(brick)
    f = face(west(48.1), -47.36, -44.56); belts(f, mid=True, sill=True); s.point(f, -45.9, .36, 48.2, 50.14, .38, wide=.3); s.point(f, -45.9, .36, 43.7, 45.98, .38, wide=.3); f.done(brick); grow(f, (), [[(-47.36, 42.35), (-44.56, 42.35), (-44.56, 50.9), (-45.2, 50.7), (-46.4, 48.3), (-47.36, 47.9)]], 11)
    f = face(west(48.1), -51.87, -50.82); belts(f, mid=True, sill=True); f.done(brick); grow(f, [[(-51.87, 42.35), (-50.82, 42.35), (-50.82, 47.0), (-51.87, 47.0)]], [[(-51.87, 42.35), (-50.82, 42.35), (-50.82, 48.0), (-51.87, 48.0)]], 23)
    f = face(west(48.1), -57.8, -55.27); belts(f, mid=True, sill=True); s.point(f, -56.22, .62, 48.1, 50.14, .28, .07, stone=False, two=True, wide=.3); s.point(f, -56.22, .62, 43.67, 45.98, .28, .07, stone=False, two=True, wide=.3); f.done(brick); grow(f, [[(-57.8, 42.35), (-55.27, 42.35), (-55.27, 47.1), (-57.8, 47.4)]], [[(-57.8, 42.35), (-55.27, 42.35), (-55.27, 47.9), (-57.8, 47.9)]], 21)
    eaves(west(48.1), [-57.4, -56.6, -55.8], 51.25); eaves(west(48.1), [-46.9, -46.1, -45.3], 51.25)

    # ---- the eight-sided bay
    for (p, q), what in zip(((PLAN[i], PLAN[i + 1]) for i in (12, 13, 14, 15)), (1, 2, 1, 0)):
        d = np.subtract(q, p); L = float(np.hypot(*d)); f = face(F.wall(*p, math.degrees(math.atan2(d[1], -d[0]))), 0, L); belts(f, sill=True); hw = .38 if what == 2 else .31
        if what: s.peak(f, L / 2, hw, 48.1, 50.12, .2, .08, stone=True); s.point(f, L / 2, hw, 43.67, 45.98, .42, wide=.25)
        f.done(brick); q = [[(0, 42.35), (L, 42.35), (L, 47.6), (L / 2, 47.45), (0, 47.5)]]; grow(f, q if L < 2.15 and what != 1 or p[1] < 60 else (), q, 25 + what); eaves(f.W, [.3, .5, L - .5, L - .3] if what else [.3, .9], 51.28)
    # ---- the north-west corner: a brick wing of bathrooms put up in 1957, plain, with steel windows, and the narrow recess it left beside the old wall
    def old3(f, us):
        for u in us: [s.peak(f, u, .33, z0, sp, .2, .08) for z0, sp in ((48.2, 50.14), (43.9, 45.98))]; [f.lay(cream, span(u + e * .33, u + e * .64, 45.61, 45.94), 4) for e in (-1, 1)]
    if now:
        new = s.laid('#8c6250', 'BRICK'); f = face(west(47.06), -67.36, -63.8, 51.1, low=False); f.laid = []
        for z0, z1, bar in ((48.0, 50.1, 48.95), (43.8, 46.2, 45.0)):
            o = rect(-66.07, z0, -65.32, z1); f.cut(o); s.glaze(f, o, -65.695, .375, z0, z1, rail=False); f.W.box(s.timber, -66.07, -65.32, bar - .03, bar + .03, -GLASS, -GLASS + .07); f.W.box(new, -66.13, -65.26, z0 - .09, z0, -.1, .05)
        f.W.box(s.pale, -66.07, -65.32, 44.9, 45.1, -GLASS - .02, -GLASS + .09); [f.W.box(s.pale, u - .11, u + .11, 47.1, 47.25, -.05, .02) for u in (-66.45, -65.7)]; f.done(new)
        f = face(south(63.8), 47.06, 49.9, 51.1, ends=(1, 0), low=False); f.laid = []
        for z in (49.5, 45.6): o = rect(48.1, z, 48.6, z + .6); f.cut(o); s.glaze(f, o, 48.35, .25, z, z + .6, rail=False)
        f.done(new); k.turned(s.pipe, 47.35, 63.72, [(.05, G), (.05, 51.1)], 6)
        f = face(west(49.9), -63.8, -61.75, 51.1); belts(f, lower=False, mid=True, sill=True); f.band(buff, 47.97, 48.25); old3(f, (-62.5,)); f.lay(cream, Polygon([(-63.7, 45.61), (-63.39, 45.61), (-63.39, 46.02), (-63.5, 46.18), (-63.7, 45.98)]), 4)   # and a stone left of the next
        f.done(brick); eaves(f.W, [-63.1], 51.05)
        f = face(north(67.36), -49.9, -47.06, 51.1, ends=(0, 1), low=False); f.laid = []; f.done(new); f = face(north(67.36), -53.2, -49.9, 51.1); f.done(brick)      # the new wing's side plain, the old wall's as it was
    else:                                                                                     # before it, a banded wall with a light to each floor, and the north end's corner there
        f = face(west(49.9), -67.36, -61.75, 51.05); belts(f, mid=True, sill=True); f.band(buff, 47.97, 48.25); [s.peak(f, -65.92, .36, z0, sp, .2, .08) for z0, sp in ((48.2, 50.14), (43.9, 45.98))]; old3(f, (-64.06, -62.5)); f.done(brick); eaves(f.W, [-67.0, -66.1, -65.2, -64.3], 51.03)
        f = face(north(67.36), -53.2, -49.9, 51.05, ends=(0, 1)); belts(f, mid=True, sill=True); f.band(buff, 47.97, 48.25); f.done(brick)
    f = face(north(67.7), -58.67, -53.2, ends=(1, 0)); now or (belts(f, mid=True, sill=True), f.band(buff, 47.97, 48.25)); f.done(brick); f = face(north(62.45), -49.0, -46.9, 51.0); belts(f, sill=True); f.done(brick)
    f = face(F.wall(49.9, 61.75, math.degrees(math.atan2(.7, .9))), 0, math.hypot(.9, .7), 51.0); belts(f, sill=True); f.done(brick)

    # ---- the east front, over the court: plain brick, a corbelled eaves course, peaked lights in two floors, two chimney breasts and a lean-to
    f = face(east(58.67), 36.1, 67.7, low=False); f.laid = []; W = f.W; rows = [a for a in (53.86, 56.51, 60.9, 63.55, 47.1, 44.45, 40.1)]
    for a in rows:
        s.peak(f, a, .4, 48.2, 49.86, .19, 0, small=False, splay=False)
        if a > 41: s.peak(f, a, .4, 43.72, 45.76, .19, 0, small=False, splay=False)
    f.done(brick); W.box(s.corbel, 36.1, 67.7, 51.14, 51.28, -.1, .06); W.box(s.corbel, 36.1, 67.7, 51.28, 51.42, -.1, .12)
    for a in (58.55, 42.4):
        F.block(brick, (58.6, 58.92, a - .66, a + .66), 46.84, 49.66); F.block(brick, (58.6, 58.92, a - .56, a + .56), 49.6, 52.0); W.box(cream, a - .72, a + .72, 46.76, 46.86, -.1, .32); W.box(s.pale, a - .66, a + .66, 46.62, 46.77, -.1, .25); W.box(s.pale, a - .6, a + .6, 46.52, 46.63, -.1, .16)
        for e in (-1, 1): W.relief(cream, Polygon([(a + e * .54, 49.64), (a + e * .7, 49.64), (a + e * .54, 49.9)]), .27, -.05)
    f = face(east(60.61), 48.57, 53.08, 49.75, low=False); f.laid = []; [s.peak(f, a, .36, 47.1, 48.6, .19, 0, small=False, splay=False) for a in (49.9, 51.75)]; [s.peak(f, a, .36, 43.75, 45.5, .19, 0, small=False, splay=False) for a in (49.9, 51.75)]; f.done(brick); F.block(brick, (58.9, 60.3, 48.9, 52.75), G, 49.7)
    for W, e in ((south(48.57), 1), (north(53.08), -1)):                                       # its ends, under a raking coping
        us = sorted((e * 58.67, e * 60.61)); f = face(W, *us, 49.7, ends=((0, 1) if e > 0 else (1, 0)), low=False); f.laid = []; f.o = Polygon([(e * 58.67, G), (e * 60.27, G), (e * 60.27, 50.0), (e * 58.67, 51.1)]); f.done(brick); W.relief(worn, Polygon([(e * 58.6, 51.1), (e * 60.8, 49.62), (e * 60.8, 49.8), (e * 58.6, 51.28)]), .08, -BACK - .05)
    s.hull(slate, [(58.6, 48.7, 51.05), (58.6, 52.95, 51.05), (60.85, 48.7, 49.6), (60.85, 52.95, 49.6), (58.6, 48.7, 49.5), (58.6, 52.95, 49.5), (60.85, 48.7, 49.52), (60.85, 52.95, 49.52)])

    # ---- roofs
    R = 53.8; e = 51.44
    s.hull(slate, [(48.72, 29.88, e), (61.25, 29.88, e), (61.25, 36.4, e), (48.72, 36.4, e), (51.75, 33.14, R), (57.95, 33.14, R)])                                                 # the south wing, hipped at both ends
    s.hull(old, [(53.3, 33.2, 51.9), (56.02, 33.2, 51.9), (56.02, 33.2, R), (53.3, 68.0, 51.44), (56.02, 68.0, 51.44), (56.02, 64.9, R), (53.3, 66.8, 51.9)])                        # the long east range: old brown slates to the west,
    s.hull(slate, [(56.0, 33.2, e), (58.98, 33.2, e), (56.0, 33.2, R), (58.98, 68.0, e), (56.0, 68.0, e), (56.0, 64.9, R)])                                                            # new grey ones to the court
    s.hull(slate, [(47.84, 42.3, 51.3), (53.35, 42.3, 51.3), (53.35, 42.3, 51.85), (50.72, 42.3, 53.86), (47.84, 62.3, 51.3), (53.35, 62.3, 51.3), (53.35, 62.3, 51.85), (50.72, 60.7, 53.86)])   # the west range
    w = 49.6; s.hull(slate, [(w, 60.0, 51.1), (53.3, 60.0, 51.1), (53.3, 60.0, 51.85), (51.5, 60.0, 52.95), (w, 67.64, 51.1), (53.3, 67.64, 51.1), (51.5, 65.25, 52.8)]); now and s.hull(slate, [(46.78, 63.52, 51.12), (51.5, 63.52, 51.12), (46.78, 67.64, 51.12), (51.5, 67.64, 51.12), (48.8, 65.5, 52.72), (51.5, 65.5, 52.8)])
    oct8 = [(48.3, 57.48), (46.8, 57.48), (45.05, 58.96), (45.05, 61.34), (46.8, 62.76), (48.3, 62.76)]; A = (47.42, 60.15, 53.56); s.hull(slate, [(b, a, 51.3) for b, a in oct8] + [A, (50.7, 60.15, 53.8), (50.7, 57.48, 51.3), (50.7, 62.76, 51.3)])
    for b, a in oct8[1:5]: s.roll(lead, (b, a, 51.34), A, .085)
    s.roll(lead, A, (50.7, 60.15, 53.82), .07); cross(A[0], A[1], 53.6, 1.05, .16)
    c, apex = 41.04, 56.5; s.hull(slate, [(45.62, 37.3, 51.25), (53.0, 37.3, 51.25), (45.62, 44.78, 51.25), (53.0, 44.78, 51.25), (45.62, c, apex), (53.0, c, apex)]); s.roll(lead, (45.5, c, apex + .03), (53.0, c, apex + .03), .08)
    f = Face(east(53.23), Polygon([(37.52, 51.3), (44.56, 51.3), (44.56, 51.5), (c, 56.72), (37.52, 51.5)])); f.lay(cream, Polygon([(c - .24, 56.24), (c + .24, 56.24), (c, 56.72)]), 4); f.done(brick); s.cope(f.W, c, 3.62, 51.52, 56.9, worn)   # its east gable, standing over the valley
    for p, q in (((51.75, 33.14, R), (57.95, 33.14, R)), ((48.72, 29.88, e), (51.75, 33.14, R)), ((61.25, 29.88, e), (57.95, 33.14, R)), ((61.25, 36.4, e), (57.95, 33.14, R)), ((56.0, 33.2, R), (56.0, 64.9, R)), ((56.0, 64.9, R), (53.4, 66.85, 51.92)), ((56.0, 64.9, R), (58.98, 68.0, e)), ((50.72, 42.9, 53.87), (50.72, 60.7, 53.87)), ((51.5, 61.5, 52.95), (51.5, 65.25, 52.82)), ((51.5, 65.25, 52.82), (53.2, 67.5, 51.25)), *((((48.8, 65.5, 52.73), (51.5, 65.5, 52.82)), ((48.8, 65.5, 52.73), (46.78, 63.52, 51.14)), ((48.8, 65.5, 52.73), (46.78, 67.64, 51.14))) if now else (((51.5, 65.25, 52.82), (49.6, 67.64, 51.14)),))): s.roll(lead, p, q, .07)
    F.block(lead, (53.05, 53.6, 45.0, 66.5), 51.4, 52.0); F.block(lead, (53.05, 53.5, 66.4, 67.6), 51.2, 51.5); s.hull(old, [(53.3, 68.01, 51.46), (58.99, 68.01, 51.46), (56.0, 64.86, 53.86), (56.0, 66.0, 51.5)])
    for q, z in (((48.66, 48.82, 29.86, 33.3), 51.38), ((48.7, 50.42, 29.82, 29.98), 51.38), ((52.05, 61.3, 29.82, 29.98), 51.38), ((61.15, 61.31, 29.82, 36.4), 51.38), *(((58.88, 59.06, a0, a1), 51.38) for a0, a1 in ((36.4, 41.84), (42.96, 57.99), (59.11, 68.0))), ((47.76, 47.92, 55.4, 57.5), 51.24), ((47.76, 47.92, 44.7, 47.25), 51.24), ((47.76, 47.92, 50.95, 51.75), 51.24), *((((46.72, 46.86, 63.46, 67.7), 51.04), ((46.72, 49.6, 63.46, 63.6), 51.04), ((46.72, 53.2, 67.58, 67.74), 51.04)) if now else (((49.54, 49.68, 62.3, 67.7), 51.04), ((49.54, 53.2, 67.58, 67.74), 51.04))), ((53.4, 59.06, 67.92, 68.06), 51.38)): F.block(s.pipe, q, z, z + .12)
    for p, q in zip(oct8[1:4], oct8[2:5]): s.roll(s.pipe, (*p, 51.3), (*q, 51.3), .07)
    for b, a, z in ((50.15 if now else 50.3, 30.06, 51.4), (50.32, 30.06, 51.4), (45.98, 37.4, 51.3), (48.0, 50.95, 51.25), (48.0, 57.7, 51.25), (60.85, 30.08, 51.4), *(((58.76, 57.78, 51.3),) if now else ())): k.turned(s.pipe, b, a, [(.05, G), (.05, z)], 6)

    # ---- lead flashings, in steps up the brick
    for e in (-1, 1): s.flash(west(45.2), -41.0 + e * 2.72, 51.66, -41.0 + e * 1.8, 52.9, 8)                                     # the bay's roof up the great gable
    for b in (50.42, 52.02): s.flash(west(b) if b < 51 else east(b), *((-30.15, 51.68, -31.2, 52.72) if b < 51 else (30.15, 51.68, 31.2, 52.72)), 7)
    for b in (56.24, 57.82): s.flash(west(b) if b < 57 else east(b), *((-30.15, 51.68, -31.45, 52.9) if b < 57 else (30.15, 51.68, 31.45, 52.9)), 8)
    s.flash(south(S0 + .16), 49.38, 52.0, 49.02, 51.6, 3)                                                                       # the south wing's against the tower
    for a in (58.55, 42.4): [s.flash(W, *q, 7) for W, q in ((south(a - .56), (58.88, 51.55, 57.72, 52.5)), (north(a + .56), (-58.88, 51.55, -57.72, 52.5)))]
    # ---- chimneys
    s.stump((50.42, 52.02, 30.08, 31.3), (50.64, 51.68, 30.1, 30.98), G + .1, 52.55, 53.3, 53.5); s.stack(51.16, 30.53, .45, .42, 53.45, 53.57, 54.78, 55.16, slots='SN'); [F.block(m, (50.42 - g, 52.02 + g, 30.08 - g, 30.3), z0, z1) for m, z0, z1, g in ((buff, 49.77, 50.14, .047), (buff, 47.22, 47.62, .047), (black, 47.11, 47.22, .016), (buff, 45.61, 45.98, .047), (buff, 42.55, 43.0, .07), (worn, 43.0, 43.07, .06), (blue, G, 42.55, .1))]
    s.stump((56.24, 57.82, 30.1, 31.5), (56.34, 57.64, 30.12, 31.3), EAVE - .3, 52.5, 52.95, 53.1); s.stack(56.98, 30.52, .58, .38, 53.0, 53.14, 54.4, 54.78, slots='SN'); s.stack(56.98, 31.14, .5, .32, 53.0, 53.14, 54.3, 54.66, slots='')
    for a in (58.55, 42.4): s.stump((57.68, 58.92, a - .56, a + .56), (57.7, 58.92, a - .54, a + .54), 50.5, 52.6, 52.65, 52.9); s.stack(58.32, a, .52, .46, 52.85, 52.97, 54.24, 54.62)
    now and k.turned(s.pipe, 58.1, 58.6, [(.06, 54.5), (.06, 54.8), (.11, 54.84), (.11, 54.98), (.04, 55.0)], 8)
    west4 = ((50.86, 54.87, .64, .36, 52.6, 53.55, 55.72, (2, 0)), (50.86, 47.47, .64, .36, 52.6, 53.55, 55.45, (2, 0)), (50.2, 60.85, .3, .42, 52.5, 53.9, 55.45, (1, 0)), (48.3, 61.95, .44, .36, 50.8, 53.15, 55.02, (1, 0)))
    for b, a, hb, ha, z0, string, top, n in west4:
        if now: s.flue(b, a, hb, ha, z0, string, top, n)
        else: F.block(brick, (b - hb, b + hb, a - ha, a + ha), z0, string + .02); s.stack(b, a, hb, ha, z0, string, top - .4, top, slots='NS' if hb > ha else 'EW', pair='NS' if n[0] > 1 else '')    # the stone caps they were built with
    return k.out("Bishops'")
