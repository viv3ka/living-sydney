"""St Patrick's Cathedral, Parramatta: a hand-built painted model of the old church, with its tower and spire, and of the
cathedral of 2003 beside it.

What they are. The tower and broach spire were consecrated in 1880, on an earlier church; the present nave was built against
them in 1936. It is Gothic, of golden sandstone under purple slate: a nave with a clerestory and lean-to aisles, a gabled wing
either side of the tower with a half-octagon turret before it, and a lower chancel at the south end, now the entrance. Fire
gutted it in 1996. Romaldo Giurgola with MGT Architects restored it as the Blessed Sacrament Chapel and set the new cathedral
to its west (consecrated 29 November 2003): two long concrete walls with a row of square windows, copper walls between them, and
over both a glass clerestory carrying two thin roofs that rise to a rounded lantern along the middle.

Plan. v runs along the church from the chancel to the tower (15.3 degrees), u to its right (east, to Marist Place). The tower
faces Victoria Road.

Sources
  OpenStreetMap (fetched 2026-12): outlines, ways 955227002 (the old church) and 914277256 (the new cathedral, which is named
    there for Murphy House, its neighbour).
  NSW Spatial Services' orthophoto, about 13 cm a pixel, turned to the walls: ridges, roof edges, wings, porches and the lantern.
  NSW's 5 m elevation model: the ground, 13.6 m at the tower and 12.6 m below the south steps.
  Photographs on Wikimedia Commons: "(1)St Patricks Cathedral Parramatta-1" (the tower's front) and "St. Patrick's Catholic
    Cathedral - Parramatta, NSW (7822311032, ..12276)" and "..NSW024 (7822305348)" (from the north-west, the west and the south).
  Wikipedia, "St Patrick's Cathedral, Parramatta": the dates and names.

Heights are not published. The four photographs' cameras were solved together from seventeen points whose place in plan is known,
and the levels read by casting each picture's rays onto the walls. The points fit to about 5 pixels in 1920, a tenth of a metre
or so; the tower's symmetrical parts come out symmetrical to 0.1 m. Take them as good to about a quarter of a metre on the fronts, half
a metre at the spire's tip and on the roofs, and a metre on what no photograph shows: the old church's east side, which copies its
west, and the low ranges between the two buildings. Simplified: tracery, crockets, gargoyles and the statue. Left out: the cloister,
which is mapped apart, fences and Murphy House's verandah.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import DARK, GLASS, Paint, ellipse
from cities.plan import Plan, lancet, seen

SITE = Plan(151.00335, -33.80880, 15.3, 13.55)
FOOT = -2.2
STONE, STONE_LIGHT, STONE_DARK, SLATE, SPIRE, IRON = seen('#b39d7b'), seen('#c6b38f'), seen('#8b785b'), seen('#5a595f'), seen('#6a6a6d'), seen('#3b3f44')
LOUVRE, DOOR, STATUE, GREEN, STEP = seen('#2b2724'), seen('#3e463c'), seen('#ece6d8', 1.2), seen('#7f9c8c'), seen('#a5a199')
CONCRETE, JOINT, COPPER, ROOF, GLAZING, STEEL = seen('#b7b3aa'), seen('#8f8c85'), seen('#614641'), seen('#bcc6cd', 1.3), seen('#9fbab9'), seen('#7a868c')
PANE = '#27313b'; CU, CV = 9.48, 30.2                         # the middle of the tower


def opening(p, W, x, w, z0, z1, frame=.14, fill=PANE, light=GLASS):
    """A pointed window: a dressed frame standing off the wall and glass (or louvres) in it."""
    W.relief(p(STONE_LIGHT), lancet(x, w + 2 * frame, z0 - .12, z1 + frame * 1.6).difference(lancet(x, w, z0, z1)), .09, -.05); W.relief(p(fill, light), lancet(x, w, z0, z1), .03, -.05)
def square(p, W, x, w, z0, z1): W.relief(p(STONE_LIGHT), rect(x - w / 2 - .12, z0 - .14, x + w / 2 + .12, z1 + .16), .05, -.05); W.relief(p(PANE, GLASS), rect(x - w / 2, z0, x + w / 2, z1), .08, 0)
def string(p, W, x0, x1, z, d=.1, h=.2): W.relief(p(STONE_LIGHT), rect(x0, z - h / 2, x1, z + h / 2), d, -.05)


def buttress(p, W, x, w, steps):
    """A stepped buttress about x: (top, how far it stands out) from the lowest stage up, each with a sloped head."""
    z = FOOT
    for i, (top, d) in enumerate(steps):
        n = steps[i + 1][1] if i + 1 < len(steps) else -.05; k = W.moved(u=x - w / 2, turn=0); e = SECTION(k)
        e.relief(p(STONE), Polygon([(-.3, z), (d, z), (d, top), (max(n, -.05), top + (d - n) * 1.25), (-.3, top + (d - n) * 1.25)]), 0, -w); z = top


def SECTION(W):
    """The Wall at right angles to W through its origin, whose u runs out of W: what is drawn on it is carried along W."""
    from cities.painted import Wall
    e = Wall.__new__(Wall); e.O, e.U, e.N = W.O, W.N, -W.U; return e


def gabled(p, W, L, x0, x1, foot, eave, ridge, back, slate=SLATE, stone=STONE, out=.35, coping=True, far=False):
    """A gabled range seen on its end wall W from x0 to x1, running `back` behind it: walls, slates past the eaves, and the end's coping."""
    c = (x0 + x1) / 2; g = (ridge - eave) / (c - x0); W.relief(p(stone), Polygon([(x0, foot), (x1, foot), (x1, eave), (c, ridge), (x0, eave)]), 0, -back)
    e = lambda x: ridge - g * abs(x - c)
    for a, b in ((x0 - out, c), (c, x1 + out)): W.relief(p(slate), Polygon([(a, e(a)), (b, e(b)), (b, e(b) + .2), (a, e(a) + .2)]), -.3, -back + (.3 if far else 0))
    if coping:
        for d0, d1 in ((.06, -.36), *(((-back + .36, -back - .06),) if far else ())):
            for a, b in ((x0 - .3, c), (c, x1 + .3)): W.relief(p(STONE_LIGHT), Polygon([(a, e(a) + .02), (b, e(b) + .02), (b, e(b) + .42), (a, e(a) + .42)]), d0, d1)


def cross(p, u, v, z, h, along='u', c=STONE_LIGHT, t=.09):
    SITE.block(p(c), u - t, u + t, v - t, v + t, z, z + h); a = h * .3; k = (a, t) if along == 'u' else (t, a); SITE.block(p(c), u - k[0], u + k[0], v - k[1], v + k[1], z + h * .58, z + h * .58 + 2 * t)


def tower(p):
    h = 2.45; SITE.block(p(STONE), CU - h, CU + h, CV - h, CV + h, FOOT, 16.3); S, E, N, W = SITE.sides(CU - h, CU + h, CV - h, CV + h)
    for F in (N, W, E, S):
        front = F is N
        if F is not S:
            for x in (.35, 2 * h - .35): buttress(p, F, x, .7, [(2.2, .95), (7.2, .62), (12.1, .36)]); F.relief(p(STONE_LIGHT), Polygon([(x - .4, 12.1), (x + .4, 12.1), (x, 13.2)]), .42, -.05); F.relief(p(STONE_LIGHT), Polygon([(x - .42, 2.2), (x + .42, 2.2), (x, 3.3)]), 1.0, .5)
            for z in (3.75, 9.2): string(p, F, 0, 2 * h, z, .12)
        for k in (-1, 1): opening(p, F, h + k * .56, .34, 9.6, 13.0, .16, LOUVRE, DARK)
        F.relief(p(STONE_LIGHT), ellipse(h, 14.65, .5, .5, 20).difference(ellipse(h, 14.65, .34, .34, 16)), .08, -.05); F.relief(p(LOUVRE, DARK), ellipse(h, 14.65, .34, .34, 16), .03, -.05)
        for i in range(8): x = .36 + i * (2 * h - .72) / 7; F.relief(p(STONE_LIGHT), lancet(x, .3, 15.55, 16.05), .16, -.05)
        F.relief(p(STONE_LIGHT), rect(-.16, 16.0, 2 * h + .16, 16.3), .16, -.1)
        if F in (E, W): opening(p, F, h, .5, 4.6, 7.9); opening(p, F, h, .45, .9, 2.6)
    SITE.block(p(STONE_LIGHT), CU - h - .3, CU + h + .3, CV - h - .3, CV + h + .3, 16.3, 16.62)
    for i in (-1, 1):
        for j in (-1, 1): p(STONE_DARK).beam(SITE.at(CU + i * (h + .2), CV + j * (h + .2), 16.5), SITE.at(CU + i * (h + .85), CV + j * (h + .85), 16.72), np.array([*(SITE.U * i - SITE.V * j), 0.]), .3, .3)
    # the door, its three orders, and St Patrick in his niche
    arch = lambda r: lancet(h, 2 * r, FOOT, 2.05 + r * .95)
    for r, n, d, c in ((1.55, 1.24, .46, STONE_LIGHT), (1.24, .94, .32, STONE), (.94, .6, .18, STONE_LIGHT)): N.relief(p(c), arch(r).difference(arch(n)), d, -.05)
    N.relief(p(DOOR), arch(.6), .06, -.05); N.relief(p(STONE_DARK), rect(h - .015, .1, h + .015, 2.5), .08, 0)
    N.relief(p(STONE_LIGHT), Polygon([(h - .75, 7.35), (h + .75, 7.35), (h, 8.85)]), .55, -.05); N.relief(p(STONE_DARK, DARK), rect(h - .42, 5.0, h + .42, 7.3), .04, -.05)
    q = N.moved(u=h, d=.32); a = lambda r: [(r * math.cos(t), r * math.sin(t)) for t in np.arange(8) * math.pi / 4]
    q.prism(p(STONE_LIGHT), a(.12), 4.0, 5.05, 2.6, (0, 0)); q.prism(p(STATUE), a(.3), 5.05, 5.9, .9, (0, 0)); q.prism(p(STATUE), a(.27), 5.9, 6.4, 1.1, (0, 0)); q.prism(p(STATUE), a(.3), 6.4, 6.55, .45, (0, 0)); q.prism(p(STATUE), a(.15), 6.5, 6.85, 1., (0, 0)); q.prism(p(STATUE), a(.17), 6.85, 7.25, .35, (0, 0))
    # the broach spire: an octagon, with a square skirt dying into it
    R = 2.42 / math.cos(math.pi / 8); T = 35.16; SITE.round(p(SPIRE), CU, CV, 16.6, T, R * 1.02, .03, 8, 22.5); SITE.stack(p(SPIRE), [(CU - 2.78, CU + 2.78, CV - 2.78, CV + 2.78, 16.62), (CU, CU, CV, CV, 25.4)])
    SITE.round(p(GREEN), CU, CV, 32.6, T + .05, R * (T - 32.6) / (T - 16.6) + .05, .04, 8, 22.5)
    half = lambda z: 2.42 * (T - z) / (T - 16.6)
    for F in (N, W, E, S):
        k = F.moved(u=h, d=-h)                                     # through the spire's middle
        k.relief(p(SPIRE), Polygon([(-.42, 23.5), (.42, 23.5), (.42, 25.4), (0, 26.9), (-.42, 25.4)]), 1.86, .3); k.relief(p(LOUVRE, DARK), rect(-.26, 23.75, .26, 25.35), 1.9, 1.5)
        k.relief(p(GREEN), Polygon([(-.16, 32.0), (.16, 32.0), (.16, 32.7), (0, 33.3), (-.16, 32.7)]), half(32) + .22, .05)
    SITE.block(p(IRON), CU - .05, CU + .05, CV - .05, CV + .05, T - .2, 37.95)
    for z, r in ((35.6, .14), (36.75, .42), (37.4, .2)): SITE.block(p(IRON), CU - r, CU + r, CV - .045, CV + .045, z, z + .1); SITE.block(p(IRON), CU - .045, CU + .045, CV - r, CV + r, z, z + .1)


def turret(p, u):
    """The half-octagon turret before a wing's front, in two stages under a stepped stone cap."""
    r = lambda k: [(u + k * a, -(28.3 + k * b)) for a, b in ((-1.75, 0), (1.75, 0), (1.75, .45), (.78, 1.4), (-.78, 1.4), (-1.75, .45))]
    G = SITE.wall((0, 0), (1, 0)); G.prism(p(STONE), r(1.06), FOOT, 3.75); G.prism(p(STONE_LIGHT), r(1.12), 3.75, 3.95); G.prism(p(STONE), r(1.), 3.95, 6.35); G.prism(p(STONE_LIGHT), r(1.05), 6.35, 6.5)
    for i, k in enumerate((.92, .74, .56, .36)): G.prism(p(STONE_DARK), r(k), 6.5 + i * .25, 6.75 + i * .25, .97)
    F = SITE.wall((u + .8, 29.7), (u - .8, 29.7)); opening(p, F, .8, .42, 4.55, 5.8); F = SITE.wall((u + .8, 28.3 + 1.4 * 1.06), (u - .8, 28.3 + 1.4 * 1.06)); square(p, F, .8, .42, 1.6, 2.7)


def church(p):
    # the nave, its front gable behind the tower and its south gable over the chancel
    N = SITE.wall((14.6, 28.4), (4.4, 28.4)); gabled(p, N, 10.2, .25, 9.95, FOOT, 9.0, 16.0, 29.75, far=True)
    for x in (1.35, 8.85): opening(p, N, x, .5, 5.3, 6.95); square(p, N, x, .4, 1.6, 2.6)
    cross(p, 9.5, -1.3, 16.4, 1.35)
    # the chancel, whose end is now the way in
    S = SITE.wall((4.9, -6.4), (14.1, -6.4)); gabled(p, S, 9.2, .2, 9.0, FOOT, 7.0, 13.6, 5.4); cross(p, 9.5, -6.25, 13.9, 1.5)
    W = lancet(4.6, 1.95, 4.4, 9.3, 9); S.relief(p(STONE_LIGHT), lancet(4.6, 2.45, 4.2, 9.7, 9).difference(W), .14, -.05); S.relief(p(PANE, GLASS), W, .03, -.05)
    lights = unary_union([lancet(4.6 + x, .56, 4.5, z) for x, z in ((-.65, 7.75), (0, 7.95), (.65, 7.75))] + [ellipse(4.6 + x, z, .2, .27, 12) for x, z in ((-.34, 8.2), (.34, 8.2), (0, 8.75))])
    S.relief(p(STONE_LIGHT), W.buffer(-.01).difference(lights), .08, 0)
    string(p, S, .2, 9.0, 3.75)
    for x, w in ((2.2, 1.15), (4.6, 1.8), (6.85, 1.25)): S.relief(p(STONE_LIGHT), rect(x - w / 2 - .22, .3, x + w / 2 + .22, 3.62), .1, -.05); S.relief(p(PANE, GLASS), rect(x - w / 2, .65, x + w / 2, 3.35), .13, 0); S.relief(p(IRON), rect(x - .03, .65, x + .03, 3.35), .16, 0)
    for x in (.45, 8.75): buttress(p, S, x, .7, [(3.4, .8), (5.6, .45)])
    for i in range(8): SITE.block(p(STEP), 5.4, 13.4, -7.6 - (i + 1) * .95, -6.4, FOOT, .62 - i * .165)
    # aisles, the clerestory over them, and the wings beside the tower
    for k, wall, u0, u1 in ((-1, SITE.wall((.8, 23.2), (.8, -1.3)), .8, 4.75), (1, SITE.wall((18.2, -1.3), (18.2, 23.2)), 14.25, 18.2)):
        L = 24.5; e = SECTION(wall); e.relief(p(STONE), Polygon([(-3.95, FOOT), (0, FOOT), (0, 4.95), (-3.95, 6.35)]), 0, -L); e.relief(p(SLATE), Polygon([(-3.95, 6.42), (.25, 4.93), (.25, 5.12), (-3.95, 6.62)]), .0, -L)
        c = SITE.wall((4.65, 23.2), (4.65, -1.3)) if k < 0 else SITE.wall((14.35, -1.3), (14.35, 23.2)); f = (lambda s: s) if k < 0 else (lambda s: L - s); bay = L / 5
        for i in range(5):
            x = f((i + .5) * bay)
            for d in (-1.05, 0, 1.05): opening(p, c, x + d, .42, 7.0, 8.35 + (.2 if d == 0 else 0), .1)
            if i not in (1, 3): opening(p, wall, x, .7, 1.7, 3.9)
            if i: c.relief(p(IRON), rect(f(i * bay) - .05, 6.5, f(i * bay) + .05, 9.0), .16, 0); buttress(p, wall, f(i * bay), .6, [(2.4, .75), (3.7, .4)])
        gable = SITE.wall((.8, 28.4), (.8, 23.2)) if k < 0 else SITE.wall((18.2, 23.2), (18.2, 28.4)); gabled(p, gable, 5.2, .15, 5.05, FOOT, 7.8, 11.5, 6.2)
        for x in (2.05, 3.15): opening(p, gable, x, .42, 5.25, 7.7); square(p, gable, x, .42, 1.2, 2.5)
        string(p, gable, 0, 5.2, 4.0); cross(p, u0 + .15 if k < 0 else u1 - .15, 25.8, 11.8, .9, 'v')
        for x in (.4, 4.8): buttress(p, gable, x, .65, [(2.6, .85), (6.6, .5)])
        turret(p, 2.9 if k < 0 else 16.1)
        for v0, v1, d in ((15.3, 19.4, 1.5), (7.6, 11.0, 1.4)):                          # the flat-topped porches of the aisles
            a, b = (u0 - d, u0 + .1) if k < 0 else (u1 - .1, u1 + d); SITE.block(p(STONE), a, b, v0, v1, FOOT, 3.1); SITE.block(p(STONE_LIGHT), a - .12, b + .12, v0 - .12, v1 + .12, 3.1, 3.4)
    # the little gabled range at the south-west corner
    S = SITE.wall((-4.5, -5.2), (-.2, -5.2)); gabled(p, S, 4.3, .15, 4.15, FOOT, 4.2, 7.7, 8.6)
    for x in (1.35, 2.15, 2.95): opening(p, S, x, .42, 2.4, 4.3 if x == 2.15 else 3.8, .1)
    SITE.block(p(STONE), -.5, 1.2, -1.0, 3.2, FOOT, 4.0)


def cathedral(p):
    A0, A1 = -42.0, -8.65                                          # the concrete walls, longer than the hall between them
    for W, xs in ((SITE.wall((A1, 22.55), (A0, 22.55)), (4.05, 8.95, 13.8, 18.65, 23.55, 28.4)), (SITE.wall((A0, -3.85), (A1, -3.85)), (4.95, 9.85, 14.7, 19.55, 24.4, 28.2))):
        L = A1 - A0; holes = Polygon([(0, FOOT), (L, FOOT), (L, 8.87), (0, 8.87)])
        for x in xs: holes = holes.difference(rect(x - .95, 6.1, x + .95, 8.05))
        W.relief(p(CONCRETE), holes, 0, -.45); W.relief(p(PANE, GLASS), rect(1, 6.0, L - 4, 8.1), -.3, -.42)
        W.relief(p(JOINT), rect(0, 3.56, L, 3.62), .05, -.05)
    ring = Polygon([(-39, 21.95), (-11.6, 21.95), (-11.6, -3.25), (-39, -3.25), (-39, 1.1), (-40.3, 4.7), (-40.8, 6.6), (-40.7, 8.0), (-40.5, 9.3), (-39.9, 10.7), (-39, 10.75)]); G = SITE.wall((0, 0), (1, 0)); flip = lambda q: [(a, -b) for a, b in q]
    G.prism(p(COPPER), flip(ring.exterior.coords[:-1]), FOOT, 8.8); G.prism(p(COPPER), flip([(-38.9, 10.75), (-39.9, 10.7), (-41, 10.75), (-41, 12.9), (-40.4, 13.8), (-38.9, 14.6)]), FOOT, 9.0)
    SITE.block(p(COPPER), -11.8, -7.1, -1.8, 20.0, FOOT, 9.1); SITE.block(p(ROOF), -11.7, -7.2, -1.7, 19.9, 9.1, 9.25)
    # the clerestory under each roof: glass with a post every 1.5 m, and the thin roof past it
    for v0, z0, v1, z1 in ((22.0, 10.7, 10.15, 11.65), (-3.3, 11.1, 8.25, 11.75)):
        a, b = sorted((v0, v1)); za, zb = (z0, z1) if v0 < v1 else (z1, z0); E = SITE.wall((-11.8, a), (-11.8, b)); D = 27.0; k = (zb - za) / (b - a)
        E.relief(p(GLAZING), Polygon([(0, 8.6), (b - a, 8.6), (b - a, zb), (0, za)]), 0, -D); E.relief(p(ROOF), Polygon([(-.5, za - k * .5), (b - a + .5, zb + k * .5), (b - a + .5, zb + k * .5 + .16), (-.5, za - k * .5 + .16)]), .2, -D - .5)
        side = SITE.wall((-11.8, 22.0), (-38.8, 22.0)) if v0 > 20 else SITE.wall((-38.8, -3.3), (-11.8, -3.3)); side.relief(p(PANE, GLASS), rect(.1, 8.95, D - .1, z0 - .15), .14, -.05)
        for x in np.arange(0, D + .1, 1.5): side.relief(p(STEEL), rect(x - .04, 8.9, x + .04, z0), .24, 0)
        for W, m in ((E, 1), (SITE.wall((-38.8, b), (-38.8, a)), -1)):
            lo, hi = (za, zb) if m > 0 else (zb, za); W.relief(p(PANE, GLASS), Polygon([(.15, 9.3), (b - a - .15, 9.3), (b - a - .15, hi - .15), (.15, lo - .15)]), .14, -.05)
            for x in np.arange(0, b - a + .1, 1.48): z = lo + (hi - lo) * min(x / (b - a), 1); W.relief(p(STEEL), rect(x - .04, 8.95, x + .04, z), .24, 0)
    E = SITE.wall((-13.2, 8.25), (-13.2, 10.15)); E.relief(p(GLAZING), Polygon([(0, 11), (1.9, 11), (1.9, 12.45), (0, 12.45)]), 0, -24.6); t = np.linspace(0, math.pi, 9)
    E.relief(p(ROOF), Polygon([*[(.95 + 1.15 * math.cos(a), 12.42 + .42 * math.sin(a)) for a in t]]), .3, -25.0)
    # between the two buildings: a copper box, and a low flat range
    SITE.block(p(COPPER), -7.2, -1.9, 14.5, 18.2, FOOT, 6.6); SITE.block(p(CONCRETE), -7.2, -.2, 3.3, 14.6, FOOT, 3.9)


def st_patricks():
    old, new = Paint(), Paint(); tower(old); church(old); cathedral(new)
    return old.models("St Patrick's Cathedral, the old church") + new.models("St Patrick's Cathedral")
