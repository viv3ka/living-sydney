"""A C C Farran Hall: the broad slate roof and stone walls of 1926 and, east of b 86, the pale stone end of 2025 with its slots of glass; the long clerestory; the entrance beside the lower kitchens."""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.kit import LEAD
from cities.trinity.hall_parts import face, ashlar, solid, core, rounded, cambered, hewn, worn

OLD, DRESSED = '#a08c6c', '#c4af87'                                                                # the stone of 1926 and its dressings
B0, B1, A0, A1, RIDGE, TOPZ, PITCH, NEW, G = 60.35, 94.2, 26.85, 40.4, 33.67, 51.45, .64, 86.1, 42.2      # the walls; the ridge, its level and the roof's slope; where 2025 begins
roof = lambda a: TOPZ - PITCH * abs(a - RIDGE)
under = lambda a: roof(a) - .16


NEWER = dict(z0=43.45, h=.1576, lengths=(.4, .6, .8))                                                # the courses of 2025, measured on the north-east corner and on the gable
OLDER = dict(z0=42.42, h=.24, lengths=(.3, .45, .6))                                                 # and of 1926, off the photograph of the north side before 1954
def pale(k): return [(hewn(k, '#c8bda3'), .56), (hewn(k, '#cec4aa'), .22), (hewn(k, '#c1b69b'), .15), (hewn(k, '#c9b68c'), .07)]
def brown(k): return [(hewn(k, OLD), .5), (hewn(k, '#ab9877'), .22), (hewn(k, '#948061'), .2), (hewn(k, '#a98f62'), .08)]


SOUTH = (62.4, 66.15, 69.9, 73.65)                                                                   # its windows, evenly 3.75 m apart


def buttress(k, W, u, z=(44.4, 44.95, 45.8, 46.4), out=(.78, .46), half=.29):
    """One of 1926, in two stages, its weatherings sloped: whole stones right through, in the wall's own courses."""
    X = k.at(W, u); paints = [p for p, _ in brown(k)]; n = 0
    for d, lo, hi in ((out[0], G, z[0]), (out[1], z[0], z[2])):
        cuts = [lo] + [OLDER['z0'] + OLDER['h'] * i for i in range(20) if lo + .09 < OLDER['z0'] + OLDER['h'] * i < hi - .09] + [hi]
        for a, b in zip(cuts, cuts[1:]): n += 1; X.box(paints[(n * 5 + int(u)) % 3], -half, half, a, b, -.1, d)
    Y = X.moved(turn=90)
    for d0, d1, lo, hi in ((out[1] - .02, out[0] + .05, z[0], z[1]), (-.02, out[1] + .05, z[2], z[3])): Y.relief(worn(k, OLD), Polygon([(d0, lo - .004), (d1, lo - .004), (d1, lo + .06), (d0, hi)]), half + .03, -half - .03)


def south(k, b1):
    """The south wall of 1926 as far east as b1: four windows of three round-headed lights, the tracery sunk in a square frame whose jamb stones run long and short, and a buttress between each two."""
    F = k.F; old, dress = k.c(OLD), worn(k, DRESSED); S = F.wall(0, A0, 'S'); top = under(A0) - .02; inner = [rect(b - .95, 44.46, b + .95, 46.37) for b in SOUTH]
    jambs = ((44.46, 44.62, 1.14), (44.62, 44.98, 1.38), (44.98, 45.28, 1.14), (45.28, 45.64, 1.38), (45.64, 45.98, 1.14), (45.98, 46.37, 1.38))
    frames = [[rect(b - 1.2, 46.37, b + 1.2, 46.63), rect(b - 1.14, 44.3, b + 1.14, 44.46)] + [rect(min(b + s * .95, b + s * x), lo, max(b + s * .95, b + s * x), hi) for s in (-1, 1) for lo, hi, x in jambs] for b in SOUTH]; piers = [(a + b) / 2 for a, b in zip(SOUTH, SOUTH[1:])]
    face(S, rect(B0, G, b1, top), old, inner, [(dress, q) for f in frames for q in f])
    for b, q in zip(SOUTH, inner):
        for x in (-.66, 0, .66): face(S.moved(d=-.1), rect(b + x - (.29 if x < 0 else .33), 44.46, b + x + (.29 if x > 0 else .33), 46.37), dress, [rounded(b + x, 44.5, 46.25, .25)])
        S.box(k.gl, b - .94, b + .94, 44.47, 46.32, -.28, -.2); S.box(dress, b - 1.05, b + 1.05, 44.3, 44.44, -.1, .1)
    for b in piers: buttress(k, S, b)
    ashlar(S, brown(k), rect(B0 + .13, G, 76.1, top).difference(unary_union([q for f in frames for q in f] + inner + [rect(b - .25, G, b + .25, 46.25) for b in piers])), **OLDER, seed=21)                # the link covers the rest
    S.box(k.iron, 63.8, 63.91, G, 46.6, .05, .16)


def link(k, b1=87.2, glazed=False):
    """The low flat-roofed way through to Leeper. Its west end is a wall of the hall's stone, flush with Leeper's front or nearly, with a glazed doorway under a low pointed arch of dressed stone. Its east
    end was glass to b 87.8 before 2023 (glazed); since then pale stone stands there, and how the link ends behind Leeper is not seen."""
    F = k.F; old, dress, steel, zinc = k.c(OLD), worn(k, DRESSED), k.c('#3f4348'), k.c('#5b5f64'); W = F.wall(76.12, 0, 'W'); u = -25.8; door, arch = cambered(u, G, 45.72, .54, .3), cambered(u, G, 46.0, .82, .42); wall = rect(-26.8, G, -24.1, 46.72)
    face(W, wall, old, [door], [(dress, arch)]); ashlar(W, brown(k), wall.difference(arch), **OLDER, seed=24); W.box(k.gl, u - .56, u + .56, G, 45.74, -.3, -.24)
    W.box(steel, u - .54, u + .54, 45.2, 45.28, -.28, -.18); [W.box(steel, v - .03, v + .03, G, 45.2, -.28, -.18) for v in (u - .5, u - .24, u + .5)]; W.box(k.c('#55595d'), -24.66, -24.5, 45.42, 45.58, 0, .12)
    F.block(zinc, (76.47, b1, 24.3, 26.7), G, 46.51); F.block(zinc, (76.05, b1 + .25, 24.12, 26.84), 46.5, 46.74); F.block(k.c('#6d7175'), (76.6, b1 - .3, 24.4, 26.25), 46.73, 46.9)
    if glazed: E = F.wall(b1, 0, 'E'); E.box(k.gl, 25.5, 26.8, G, 46.3, -.05, .08); [E.box(steel, v - .05, v + .05, G, 46.4, .05, .17) for v in (25.5, 26.8, 26.15)]; E.box(steel, 25.5, 26.8, 45.4, 45.5, .05, .17)


def west(k):
    """The west wall of 1926, a strip of it beside Bishops', with a pointed door, in the south wall's courses."""
    F = k.F; old, dress = k.c(OLD), worn(k, DRESSED); w = F.wall(B0, 0, 'W'); wall = Polygon([(-A1, G), (-A0, G), (-A0, under(A0)), (-RIDGE, under(RIDGE)), (-A1, under(A1))]); arch = cambered(-28.6, G + .9, 45.86, .68, .46)
    face(w, wall, old, [cambered(-28.6, G + .9, 45.6, .45, .4)], [(dress, arch)]); w.box(k.c('#8d8a7c'), -29.07, -28.13, G, 45.62, -.3, -.24)
    ashlar(w, brown(k), unary_union([wall, rect(-A0 - .1, G, -A0 + .04, under(A0) - .03)]).intersection(rect(-30.15, G, -A0 + .04, 60)).difference(unary_union([arch, rect(-29.28, G, -27.92, G + .95)])).buffer(0), **OLDER, seed=23, back=-.12)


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
        ashlar(W, pale(k), rect(*((87.1, G, 94.07, up) if e > 0 else (-94.07, G, -NEW, up))).difference(unary_union(hole)), **NEWER, seed=5 + (e > 0))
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
