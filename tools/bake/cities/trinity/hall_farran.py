"""A C C Farran Hall: the broad slate roof and stone walls of 1926 and, east of b 86, the pale stone end of 2025 with its slots of glass; the long clerestory; the entrance beside the lower kitchens."""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.kit import LEAD
from cities.trinity.hall_parts import face, ashlar, solid, core, rounded, cambered

OLD, DRESSED = '#a08c6c', '#c4af87'                                                                # the stone of 1926 and its dressings
B0, B1, A0, A1, RIDGE, TOPZ, PITCH, NEW, G = 60.35, 94.2, 26.85, 40.4, 33.67, 51.45, .64, 86.1, 42.2      # the walls; the ridge, its level and the roof's slope; where 2025 begins
roof = lambda a: TOPZ - PITCH * abs(a - RIDGE)
under = lambda a: roof(a) - .16


NEWER = dict(z0=43.45, h=.1576, lengths=(.4, .6, .8))                                                # the courses of 2025, measured on the north-east corner and on the gable
OLDER = dict(z0=42.42, h=.24, lengths=(.3, .45, .6))                                                 # and of 1926, off the photograph of the north side before 1954
def pale(k): return [(k.c('#c8bda3'), .56), (k.c('#cec4aa'), .22), (k.c('#c1b69b'), .15), (k.c('#c9b68c'), .07)]
def brown(k): return [(k.c(OLD), .5), (k.c('#ab9877'), .22), (k.c('#948061'), .2), (k.c('#a98f62'), .08)]


def south(k, b1):
    """The south wall of 1926 as far east as b1: four windows of three round-headed lights, each in one square stone frame."""
    F = k.F; old, dress = k.c(OLD), k.c(DRESSED)
    S = F.wall(0, A0, 'S'); W3 = (61.75, 65.5, 69.25, 73.0); lights = [rounded(b + x, 44.45, 46.38, .25) for b in W3 for x in (-.66, 0, .66)]
    face(S, rect(B0, G, b1, under(A0) - .02), old, lights, [(dress, rect(b - 1.1, 44.2, b + 1.1, 46.9)) for b in W3])
    for b in W3:
        S.box(k.gl, b - .93, b + .93, 44.43, 46.4, -.26, -.2); S.box(dress, b - 1.0, b + 1.0, 44.32, 44.44, -.1, .1)
    ashlar(S, brown(k), rect(B0, G, 76.0, under(A0) - .02).difference(unary_union([rect(b - 1.1, 44.2, b + 1.1, 46.9) for b in W3])), **OLDER, seed=21)                # the link covers the rest
    k.row(S, [63.6, 74.9], lambda X: X.box(k.iron, -.06, .06, G + .9, 46.6, .06, .18))


def link(k):
    """The low way through to Leeper, flat-roofed, along Leeper's north wall: glass and a piece of stone wall at its west end. Surveyed in 2018."""
    F = k.F; steel, zinc = k.c('#3f4348'), k.c('#5b5f64'); F.block(k.c(OLD), (75.9, 87.8, 24.3, 26.7), G, 46.5); F.block(zinc, (75.6, 88.05, 24.12, 26.84), 46.5, 46.72)
    for side, b, e in (('W', 75.9, -1), ('E', 87.8, 1)):
        W = F.wall(b, 0, side); g = sorted((e * 25.5, e * 26.8)); W.box(k.gl, *g, G, 46.3, -.05, .08); [W.box(steel, u - .05, u + .05, G, 46.4, .05, .17) for u in (*g, sum(g) / 2)]; W.box(steel, *g, 45.4, 45.5, .05, .17)


def west(k):
    """The west wall of 1926, a strip of it beside Bishops', with a pointed door."""
    F = k.F; old, dress = k.c(OLD), k.c(DRESSED)
    w = F.wall(B0, 0, 'W'); face(w, Polygon([(-A1, G), (-A0, G), (-A0, under(A0)), (-RIDGE, under(RIDGE)), (-A1, under(A1))]), old, [cambered(-28.6, G + .9, 45.6, .45, .4)], [(dress, cambered(-28.6, G + .9, 45.86, .68, .46))])
    w.box(k.c('#8d8a7c'), -29.07, -28.13, G, 45.62, -.3, -.24)


def clerestory(k, b1=87.5, pane=((84.2, 86.7), (80.5, 83.85), (77.2, 80.2), (73.4, 76.85), (69.9, 73.1)), hood=True):
    """The long box on the ridge, from b 66.8 to b1: fixed glass and louvres by turns (pane, from the east) behind one deep fascia. Built in 2012 to b 79.9, lengthened in 2025."""
    F = k.F; steel, trim, smooth = k.c('#3f4348'), k.c('#777a7e'), k.c('#c6b696')
    q = (66.8, b1, 32.35, 34.7); F.block(k.dark, (67.0, b1 - .2, 32.55, 34.5), 50.2, 52.6); F.block(trim, q, 52.68, 52.76, .03)
    for side, a, e in (('N', 34.7, -1), ('S', 32.35, 1)):
        X = F.wall(0, a, side); X.box(trim, *sorted((e * q[0], e * q[1])), 52.05, 52.7, -.2, 0); X.box(trim, *sorted((e * q[0], e * q[1])), 50.3, 50.95, -.2, 0); X.box(trim, *sorted((e * q[0], e * pane[-1][0])), 50.95, 52.05, -.2, -.01); X.box(trim, *sorted((e * (b1 - .2), e * b1)), 50.95, 52.05, -.2, 0)
        if hood: X.box(steel, *sorted((e * 86.7, e * 87.3)), 50.95, 52.05, -.2, -.1); [X.box(trim, *sorted((e * 86.78, e * 87.26)), 51.0 + .13 * j, 51.05 + .13 * j, -.12, -.03) for j in range(8)]
        for i, (x0, x1) in enumerate(pane):
            u0, u1 = sorted((e * x0, e * x1)); X.box(k.gl, u0, u1, 50.93, 52.07, -.19, -.13)
            for u in (u0, u1): X.box(steel, u - .07, u + .07, 50.95, 52.05, -.2, -.03)
            if i % 2: n = 4; k.row(X, [u0 + (u1 - u0) * j / n for j in range(1, n)], lambda Y: Y.box(trim, -.04, .04, 50.95, 52.05, -.2, -.03)); [X.box(trim, u0 + .07, u1 - .07, 51.1 + .17 * j, 51.14 + .17 * j, -.14, -.05) for j in range(6)]
    w = F.wall(66.8, 33.525, 'W'); w.box(trim, -1.17, 1.17, 50.3, 51.2, -.2, 0); w.box(trim, -1.17, 1.17, 52.25, 52.7, -.2, 0); w.box(k.gl, -1.05, 1.05, 51.18, 52.27, -.19, -.1); [w.box(trim, s * 1.11 - .06, s * 1.11 + .06, 51.2, 52.25, -.2, 0) for s in (-1, 1)]
    e = F.wall(b1, 33.525, 'E'); e.box(trim, -1.17, 1.17, 50.3, 52.7, -.2, 0)
    if hood: e.box(smooth, -.5, .42, 52.25, 52.62, -.05, .32); e.box(k.c(LEAD), -.36, -.24, 51.3, 52.25, .02, .14)


def farran(k):
    F = k.F; old, new, smooth = k.c(OLD), k.c('#c8bda3'), k.c('#c6b696'); slate, verge, steel, trim = k.c('#625f69'), k.c('#7c838c'), k.c('#3f4348'), k.c('#777a7e')
    wood = k.c('#8a5f42')
    gable = Polygon([(A0 + .35, G), (A1 - .35, G), (A1 - .35, under(A1) - .3), (A1, under(A1) - .3), (A1, under(A1)), (RIDGE, under(RIDGE)), (A0, under(A0)), (A0, under(A0) - .3), (A0 + .35, under(A0) - .3)])      # the long walls' own ends make the corners
    E = F.wall(B1, 0, 'E')
    for m, q in ((old, (B0 - .34, NEW + .34, A0, A1)), (new, (NEW - .34, B1, A0, A1))): core(k, m, q, G, under(A0) - .02, (RIDGE, under(RIDGE) - .25), 'b')
    # ---- the east end: one slot, set at the back of a splayed recess in a strip of smooth stone
    strip = rect(33.38, 46.9, 34.04, 51.3).intersection(gable); face(E, gable, new, [rect(33.40, 48.2, 34.02, 50.05)], [(smooth, strip)])
    ashlar(E, pale(k), unary_union([gable, rect(A0 - .04, G, A1 + .04, under(A1) - .03)]).difference(strip).buffer(0), **NEWER, seed=4, back=-.12)                # its end stones turn the corners: they are the long walls' too
    E.box(k.gl, 33.79, 34.03, 48.19, 50.06, -.33, -.28); E.moved(33.40, 0, -.31).prism(smooth, [(0, 0), (0, .2), (.4, .05), (.4, 0)], 48.2, 50.05)
    # ---- the long walls
    for side, a, e, SL in (('S', A0, 1, ((92.7, .34), (88.05, .35))), ('N', A1, -1, ((92.75, .33), (88.42, .31)))):
        W = F.wall(0, a, side); up = under(a) - .02
        hole = [rect(e * b - h, G + .9, e * b + h, up) for b, h in SL] + [rect(e * 93.96 - .12, G - 1, e * 93.96 + .12, up + 1)]
        face(W, rect(min(e * NEW, e * B1), G, max(e * NEW, e * B1), up), new, hole)
        ashlar(W, pale(k), rect(*((87.7, G, 94.07, up) if e > 0 else (-94.07, G, -NEW, up))).difference(unary_union(hole)), **NEWER, seed=5 + (e > 0))
        W.box(steel, e * 93.96 - .11, e * 93.96 + .11, G, up, -.3, .09)
        for b, h in SL: W.box(k.gl, e * b - h - .02, e * b + h + .02, G + .88, 46.05, -.28, -.2); W.box(steel, e * b - h - .02, e * b + h + .02, 46.05, up, -.3, -.12); [W.box(steel, e * b + s * (h - .02) - .035, e * b + s * (h - .02) + .035, G + .9, up, -.33, .07) for s in (-1, 1)]
    south(k, NEW); link(k)
    N = F.wall(0, A1, 'N'); N.box(old, -NEW, -B0 - .2, G, under(A1) - .02, -.34, 0)                                                        # indoors now, behind the servery
    west(k)
    # ---- the roof: slate slopes, a broad metal verge to the east, black gutters, a lead ridge
    for s, e in ((-1, 26.42), (1, 40.92)):
        solid(k, slate, [(60.25, RIDGE, TOPZ), (94.0, RIDGE, TOPZ), (94.0, e, roof(e)), (60.25, e, roof(e))][::s], .16)
        t = e + s * .22; solid(k, verge, [(93.97, RIDGE, TOPZ + .05), (94.52, RIDGE, TOPZ + .05), (94.52, t, roof(t) + .05), (93.97, t, roof(t) + .05)][::s], .2)
        F.block(k.iron, (60.3, 93.95, *sorted((e, e + s * .13))), roof(e) - .16, roof(e) - .03)
    F.block(trim, (60.25, 66.7, RIDGE - .12, RIDGE + .12), TOPZ - .06, TOPZ + .05); F.block(trim, (87.6, 94.45, RIDGE - .12, RIDGE + .12), TOPZ - .06, TOPZ + .09)
    clerestory(k)
    # ---- the entrance: canopy, bench and the glass door set back between the new stone and the old brick
    N.box(steel, -93.1, -88.1, 46.38, 46.44, -.02, 1.2); N.box(wood, -92.0, -89.0, 43.6, 43.68, .02, .55); N.box(steel, -91.6, -89.4, 43.45, 43.58, .05, .45); N.box(smooth, -91.9, -86.2, G, 43.42, -.05, .1)
    D = F.wall(86.0, 41.0, 'E'); D.box(steel, -.62, .62, 46.05, 46.75, -12.6, 0); D.box(k.gl, -.6, .6, G, 46.07, -.3, -.2); D.box(steel, -.6, .6, 45.9, 46.05, -.25, -.1); D.box(k.c('#b9bcbb'), -.56, .56, 44.1, 44.2, -.25, -.12); D.box(wood, -.34, -.24, G + 1, 45.9, -.25, -.06); D.box(steel, .1, .17, G + 1, 45.9, -.25, -.1)
