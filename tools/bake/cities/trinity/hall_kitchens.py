"""The lower kitchens (now the cafe) and the Kitchens, once the maids' quarters: brick and pale stone, about 1891."""
from shapely.geometry import Polygon, box as rect
from cities.trinity.kit import LEAD, BLUESTONE
from cities.trinity.hall_parts import face, blocks, solid, sash, core, coping, cambered, over, pointed, worn, laid, REVEAL

G = 42.2


def pots(k, m, b, a, z, h=1.05): k.turned(m, b, a, [(.15, z), (.15, z + .12), (.12, z + .18), (.11, z + .72 * h), (.16, z + .76 * h), (.16, z + .82 * h), (.12, z + .86 * h), (.14, z + .97 * h), (.10, z + h)], 8)


def lower_kitchens(k, year=2025):
    """Two roofs side by side along a, a higher one across them with a steep gable to the lawn, hipped to the west since about 1962 and gabled there too before; a louvred ventilator where they meet.
    Re-slated for 2025, when a window by the hall became a door."""
    F = k.F; brick, course, red, pale, cut = laid(k, '#6f4d42'), k.c('#6f4d42'), k.c('#8a4c3d'), worn(k, '#c9b894'), worn(k, '#958a75'); slate, ridge, lead, panel = k.c('#4b4f58' if year >= 2025 else '#665c55'), k.c('#a4a6a5'), k.c(LEAD), k.c('#54585c')
    
    core(k, brick, (76.5, 86.0, 41.6, 56.6), G, 46.9); core(k, brick, (76.1, 86.45, 45.45, 53.2), G, 47.0); core(k, brick, (79.2, 86.45, 45.45, 53.2), 46.0, 47.0, (49.33, 51.9), 'b')
    # ---- roofs: each is a whole solid, so the valleys come where they cut each other
    for e0, r, e1, z0, z1 in ((76.3, 78.7, 81.0, 47.2, 47.9), (81.0, 83.3, 86.32, 47.95, 46.95)):
        for x, z in ((e0, z0), (e1, z1)): s = 1 if x > r else -1; solid(k, slate, [(r, 41.8, 50.52), (r, 56.2, 50.52), (x, 56.2, z), (x, 41.8, z)][::s], .25)
        F.frustum(slate, (e0 + .4 if r < 80 else 81.1, 80.9 if r < 80 else 85.8, 42.0, 56.0), (r - .03, r + .03, 42.0, 56.0), 47.1 if r < 80 else 46.92, 50.2)                       # for the far map, which drops the slopes
        F.block(ridge, (r - .12, r + .12, 41.9, 56.15), 50.42, 50.6)
    hipped = year >= 1962; w0, w1 = (75.85, 78.85) if hipped else (76.35, 76.35); F.frustum(slate, (w0, 86.2, 45.4, 53.25), (w1, 86.2, 49.3, 49.4), 47.1, 52.0); F.block(ridge, (w1 + .05, 86.2, 49.24, 49.46), 51.92, 52.1)
    F.block(k.iron, (76.18, 76.32, 41.9, 56.1), 47.08, 47.22); F.block(k.iron, (86.3, 86.44, 41.9, 45.4), 46.83, 46.97); F.block(k.iron, (86.3, 86.44, 53.25, 56.1), 46.83, 46.97)
    # ---- the gables of the higher roof
    lancets(k, F.wall(86.45, 49.33, 'E'), brick, panel=year >= 2025); flower(k, 86.3, 49.33, 52.72) if not 1962 <= year < 2025 else None
    if not hipped: lancets(k, F.wall(76.1, 49.33, 'W'), brick); flower(k, 76.25, 49.33, 52.72)
    # ---- the wing between it and the hall: a door made from a window, two windows, a corbelled brick cornice
    W = F.wall(86.0, 0, 'E'); door = year >= 2025; ops = [cambered(42.78, G if door else 44.5, 46.34, .33, .18), cambered(43.88, 44.5, 46.3, .28, .17), cambered(44.95, 44.5, 46.3, .28, .17)]
    arcs = [(red, over(cambered(c, 44, t, x, r), t - r, .2)) for c, x, t, r in ((42.78, .33, 46.34, .18), (43.88, .28, 46.3, .17), (44.95, .28, 46.3, .17))]; sills = [(pale, rect(c - .46, 44.24, c + .46, 44.5)) for c in (43.88, 44.95) + (() if door else (42.78,))]
    face(W, rect(41.6, G, 45.5, 46.95), brick, ops, arcs + sills)
    sash(k, W, 42.78, 44.4 if door else 44.5, 46.36, .33, None if door else 45.45); W.box(panel, 42.43, 43.13, G, 44.4, -.3, -.2) if door else None; [sash(k, W, c, 44.5, 46.32, .28, 45.45) for c in (43.88, 44.95)]
    face(W, rect(53.1, G, 56.3, 46.95), brick, [cambered(54.6, 44.5, 46.3, .28, .17)], [(red, over(cambered(54.6, 44, 46.3, .28, .17), 46.13, .2)), (pale, rect(54.14, 44.24, 55.06, 44.5))]); sash(k, W, 54.6, 44.5, 46.32, .28, 45.45)
    for u0, u1 in ((41.95, 45.3), (53.35, 56.1)): W.box(course, u0, u1, 46.72, 46.85, -.05, .17); W.box(course, u0, u1, 46.5, 46.58, -.05, .09); k.dentils(W, u0, u1, 46.59, course, .25, .12, .15)
    W.box(k.iron, 45.24, 45.36, G, 46.85, .06, .18)
    # ---- the south end: two coped gables, with sandstone corbels at their feet
    S = F.wall(0, 41.6, 'S'); blocks(S, brick, Polygon([(76.5, G), (86.0, G), (86.0, 46.9), (83.3, 50.45), (81.0, 47.9), (78.7, 50.45), (76.5, 47.2)]), 0, -REVEAL)
    for c, x0, z0, x1, z1 in ((78.7, 76.35, 47.2, 80.95, 47.95), (83.3, 81.05, 47.95, 86.15, 46.95)):
        for x, z in ((x0, z0), (x1, z1)): S.relief(pale, Polygon([(x, z - .05), (c, 50.5), (c, 51.12), (x, z + .5)]), .06, -.32)
    for b in (76.42, 86.1): S.box(worn(k, '#c9a266'), b - .16, b + .16, 46.5, 46.9, -.34, .12); S.box(worn(k, '#c9a266'), b - .2, b + .2, 46.72, 47.14, -.34, .16)
    w = F.wall(76.5, 0, 'W')
    if year >= 1962: w.box(brick, -56.3 if year >= 2025 else -53.1, -41.6, G, 47.05, -REVEAL, 0); F.block(brick, (76.08, 76.5, 45.45, 53.2), G, 47.08)      # opened up inside since, or behind later rooms
    if year < 2025:                                                                                                                      # beside the house, two windows
        nw = (-53.95, -55.45); face(w, rect(-56.3, G, -53.1, 47.05), brick, [cambered(u, 44.5, 46.35, .36, .2) for u in nw], [(red, over(cambered(u, 44, 46.35, .36, .2), 46.15, .2)) for u in nw] + [(pale, rect(u - .5, 44.24, u + .5, 44.5)) for u in nw])
        for u in nw: sash(k, w, u, 44.5, 46.37, .36, 45.45)
        w.box(course, -56.1, -53.35, 46.82, 46.95, -.05, .17); k.dentils(w, -56.1, -53.35, 46.69, course, .25, .12, .15)
    if year < 1962:                                                                                                                      # by the hall, two small ones, and the court open before them
        sm = (-42.87, -44.98); face(w, rect(-45.5, G, -41.6, 47.05), brick, [cambered(u, 44.5, 46.3, .3, .17) for u in sm], [(red, over(cambered(u, 44, 46.3, .3, .17), 46.13, .2)) for u in sm] + [(pale, rect(u - .46, 44.24, u + .46, 44.5)) for u in sm])
        for u in sm: sash(k, w, u, 44.5, 46.32, .3, 45.45)
        w.box(k.iron, -44.1, -43.98, G, 47.0, .02, .14); w.box(course, -45.3, -41.95, 46.82, 46.95, -.05, .17); k.dentils(w, -45.3, -41.95, 46.69, course, .25, .12, .15)
        q, c = (77.2, 78.0, 53.05, 53.85), 52.05                                                                                          # a big stack, gone by 2012
        F.block(brick, q, 47.5, c); F.block(brick, q, 47.5, 50.4, .12); F.block(brick, q, 50.4, 51.1, .06); [F.block(cut, q, z, z + .08, g) for z, g in ((50.36, .14), (51.06, .08))]; F.block(cut, q, c - .1, c + .12, .14); F.frustum(cut, tuple(v + e * .05 for v, e in zip(q, (-1, 1, -1, 1))), tuple(v - e * .2 for v, e in zip(q, (-1, 1, -1, 1))), c + .12, c + .35)
    r = (82.78, 83.66, 52.1, 52.72); F.block(brick, r, 48, 52.15); F.block(cut, r, 51.35, 51.47, .05); F.block(course, r, 51.95, 52.2, .06); F.block(cut, r, 52.2, 52.4, .1)
    # ---- the ventilator: a louvred box, a lead cone that flares over it, a vane
    b, a = 81.0, 49.35; q = (b - .42, b + .42, a - .42, a + .42); F.block(k.iron, q, 51.3, 53.0, -.07); F.block(lead, q, 51.2, 52.0, .03)
    for s_, X, x in F.faces(q): [X.box(k.iron, e * .37 - .05, e * .37 + .05, 51.9, 52.99, -.1, 0) for e in (-1, 1)]; [X.box(panel, -.33, .33, 52.06 + .13 * i, 52.12 + .13 * i, -.1, -.01) for i in range(7)]
    k.turned(lead, b, a, [(.56, 52.94), (.53, 53.14), (.06, 54.7), (.02, 54.85)], 4); k.turned(k.iron, b, a, [(.03, 54.75), (.09, 54.9), (.09, 54.95), (.025, 55.03), (.02, 55.85), (.005, 55.95)], 6)
    V = F.wall(b, a, 'E'); V.box(k.iron, -.34, .34, 55.32, 55.38, -.02, .02); F.block(k.iron, (b - .34, b + .34, a - .02, a + .02), 55.32, 55.38); V.relief(k.iron, Polygon([(-.36, 55.53), (.12, 55.58), (.12, 55.5), (.36, 55.62), (.12, 55.74), (.12, 55.66), (-.36, 55.71)]), .015, -.015)


def lancets(k, E, brick, panel=False):
    """The steep gable: three lancets with carved stone heads, a louvre over a bracketed sill, stones let in along its slopes, kneelers and a saddle stone. panel: the steel plate now over the middle light."""
    red, pale, cut, head = k.c('#8a4c3d'), worn(k, '#c9b894'), worn(k, '#958a75'), worn(k, '#8f8672')
    foot, apex, h = 47.05, 52.45, 3.87; s = (apex - foot) / h
    L = ((-1.55, 47.68, 46.92), (0, 49.74, 48.98), (1.55, 47.68, 46.92)); x = .31
    holes = [rect(u - x, 44.45, u + x, t - .22) for u, c, t in L] + [pointed(0, 50.72, 51.24, .27, 5)]
    ring = [(red, over(pointed(u, 44, c, x, 7), t, .24)) for u, c, t in L] + [(red, over(pointed(0, 50, 51.24, .27, 6), 50.72, .25))]
    stones = [(head, pointed(u, t - .24, c, x, 7)) for u, c, t in L] + [(pale, rect(u - .47, 44.18, u + .47, 44.45)) for u, c, t in L]
    for e in (-1, 1):
        stones += [(cut, Polygon([(e * 3.87, 46.62), (e * 3.87, foot), (e * (3.87 - .32), foot + .32 * s), (e * 2.95, foot + .32 * s), (e * 2.95, 46.62)])), (cut, Polygon([(e * 2.17, 49.43), (e * 1.5, 49.43), (e * 1.5, 49.9), (e * 1.83, 49.9)]))]
    face(E, Polygon([(-h, G), (h, G), (h, foot), (0, apex), (-h, foot)]), brick, holes, stones[:3] + ([(k.c('#5a4844'), rect(-.3, 49.88, .3, 50.45))] if panel else []) + ring + stones[3:])
    for u, c, t in L: sash(k, E, u, 44.45, t - .22, x, 45.75); E.box(k.iron, u - x, u + x, 46.5, 46.56, -.29, -.19) if u == 0 else None
    E.box(k.dark, -.29, .29, 50.7, 51.26, -.33, -.24); [E.box(k.iron, -.25, .25, 50.78 + .1 * i, 50.82 + .1 * i, -.25, -.12) for i in range(4)]
    E.box(cut, -.78, .78, 50.58, 50.7, -.05, .16); [E.box(cut, e * .7 - .09, e * .7 + .09, 50.46, 50.74, -.05, .2) for e in (-1, 1)]
    coping(E, 0, h, h, foot, apex, foot, cut, .25, .08, -.44)
    for e in (-1, 1): E.moved(u=e * 3.95, turn=0).relief(cut, Polygon([(-.16, 46.62), (.1, 46.72), (.17, 46.95), (.17, 47.1), (-.16, 47.1)][::1] if e > 0 else [(.16, 46.62), (-.1, 46.72), (-.17, 46.95), (-.17, 47.1), (.16, 47.1)]), .1, -.42)
    E.relief(cut, Polygon([(-.3, 52.25), (.3, 52.25), (.17, 52.75), (-.17, 52.75)]), .1, -.4)


def flower(k, b, a, z):
    """The gable's wrought-iron finial: a stem, a pair of scrolls and leaves."""
    k.turned(k.iron, b, a, [(.05, z), (.08, z + .07), (.022, z + .14), (.022, z + .92), (.04, z + .97), (.005, z + 1.25)], 6)
    for side in ('E', 'N'):
        W = k.F.wall(b, a, side)
        for e in (-1, 1):
            q = lambda *p: W.relief(k.iron, Polygon([(e * x, z + y) for x, y in p]), .016, -.016)
            q((0, .46), (.09, .5), (.19, .62), (.27, .64), (.31, .56), (.28, .47), (.21, .48), (.22, .53), (.26, .54), (.25, .59), (.2, .57), (.11, .43), (0, .39))         # a scroll
            q((0, .78), (.06, .8), (.14, .92), (.11, .79), (0, .71)); q((0, .68), (.08, .7), (.18, .84), (.14, .69), (0, .61)); q((0, .28), (.07, .3), (.13, .4), (.1, .28), (0, .22))      # leaves


def kitchens(k, ivy=True):
    """Two storeys under a steep slate roof cut off flat; five unequal bays to the court, three to the north, a gabled bay to the lawn."""
    F = k.F; q = b0, b1, a0, a1 = 75.15, 86.95, 56.15, 73.88; brick, course, red, pale, shade = laid(k, '#85594a'), k.c('#85594a'), k.c('#9c5646'), worn(k, '#cab58a'), k.c('#553d33'); slate, black, metal, blue, green = k.c('#6a4f46'), k.c('#2b2d31'), k.c('#565c63'), k.c(BLUESTONE), k.c('#617738')
    core(k, brick, q, G, 51.4); TOP, UP, LO = 51.44, (48.26, 50.53), (44.2, 46.73); x = .385
    def dressings(u, w0, w1, sill=True):
        """A stone head with shoulders, a flat brick arch over it, and a stone sill."""
        z = w1 - .24; o = [(pale, Polygon([(u - .715, z), (u + .715, z), (u + .715, w1 + .13), (u + .5, w1 + .15), (u + .25, w1 + .25), (u, w1 + .29), (u - .25, w1 + .25), (u - .5, w1 + .15), (u - .715, w1 + .13)])),
            (red, Polygon([(u - .58, w1 + .1), (u + .58, w1 + .1), (u + .54, w1 + .28), (u + .27, w1 + .39), (u, w1 + .43), (u - .27, w1 + .39), (u - .54, w1 + .28)]))]
        return o + ([(pale, rect(u - .715, w0 - .26, u + .715, w0))] if sill else [])
    def front(W, u0, u1, wins, outline=None, wall=None):
        """wins: (u, sill, crown, kind)."""
        ops = [cambered(u, w0 if kind != 'door' else G, w1, x + (.06 if kind == 'door' else 0)) for u, w0, w1, kind in wins]; face(W, outline or rect(u0, G, u1, TOP), wall or brick, ops, [i for u, w0, w1, kind in wins for i in dressings(u, w0, w1, kind != 'door')])
        for u, w0, w1, kind in wins:
            if kind == 'door': W.box(k.p('#23262b', 17), u - .46, u + .46, G, w1 - .62, -.32, -.22); W.box(k.gl, u - .46, u + .46, w1 - .62, w1 + .02, -.32, -.26); W.box(k.iron, u - .46, u + .46, w1 - .66, w1 - .58, -.3, -.18); W.box(k.iron, u - .03, u + .03, G + 1.2, w1 - .62, -.3, -.18); W.box(blue, u - .62, u + .62, G, 43.42, -.1, .32)
            else: sash(k, W, u, w0, w1, x, (w0 + w1) / 2 - .05)
    def strings(W, u0, u1, gaps=()):
        """The two string courses, the upper one broken where a long window comes down through it."""
        at = [u0] + [v for g in gaps for v in (g - .72, g + .72)] + [u1]
        for i in range(0, len(at), 2): W.box(pale, at[i], at[i + 1], 47.72, 47.82, -.05, .09)
        W.box(pale, u0, u1, 47.3, 47.47, -.05, .1)
    W = F.wall(b0, 0, 'W'); up = [(-a, 48.26 if a != 60.81 else 47.78, 50.53, '') for a in (70.86, 66.57, 63.49, 60.81, 58.10)]
    front(W, -a1, -a0, up + [(-70.86, 0, 46.71, 'door'), (-66.57, *LO, ''), (-63.49, *LO, ''), (-60.81, 0, 45.66, 'door'), (-58.10, 44.75, 46.73, '')]); strings(W, -a1 - .09, -a0 + .09, (-60.81,))
    N = F.wall(0, a1, 'N'); nb = (84.45, 81.05, 77.65); front(N, -b1, -b0, [(-b, *z, '') for b in nb for z in (UP, LO)]); strings(N, -b1 - .09, -b0 + .09)
    leaf = rect(-b1 + .02, 43.3, -b0 - .1, 47.26)
    for b in nb: leaf = leaf.difference(rect(-b - .47, 43.95, -b + .45, 46.98))
    if ivy: blocks(N, green, leaf, .16, -.05)                                                                                                          # the creeper, clipped at the string course
    S = F.wall(0, a0, 'S'); face(S, rect(b0, G, b1, TOP), brick)
    E = F.wall(b1, 0, 'E'); ends = [(a, *z, '') for a in (70.6, 59.3) for z in (UP, LO)]; face(E, rect(62.9, G, 66.9, TOP), brick); front(E, a0, 62.9, ends[2:]); front(E, 66.9, a1, ends[:2]); strings(E, a0 - .09, 62.5); strings(E, 67.3, a1 + .09)
    # the gabled bay to the lawn
    c, h, d = 64.9, 2.4, .79; Y = F.wall(b1 + d, c, 'E'); foot, apex = 51.5, 55.0; gable = Polygon([(-h, G), (h, G), (h, foot), (0, apex), (-h, foot)])
    bay = [(u, *z, '') for u in (-1.05, 1.05) for z in (UP, LO)]; ops = [cambered(u, w0, w1, x) for u, w0, w1, _ in bay] + [pointed(0, 51.62, 52.95, .33, 5)]
    face(Y, gable, laid(k, '#775045'), ops, [i for u, w0, w1, _ in bay for i in dressings(u, w0, w1)] + [(red, over(pointed(0, 51, 52.95, .33, 5), 51.9, .22))]); [sash(k, Y, u, w0, w1, x, (w0 + w1) / 2 - .05) for u, w0, w1, _ in bay]; sash(k, Y, 0, 51.62, 52.97, .33)
    core(k, laid(k, '#775045'), (b1 - .6, b1 + d, c - h, c + h), G, 51.5, (c, 54.6), 'b')
    for side, a in (('N', c + h), ('S', c - h)): F.wall(b1 + d / 2, a, side).box(laid(k, '#775045'), -d / 2, d / 2, G, foot, -.34, 0); R = F.wall(b1 + d / 2, a, side); [R.box(pale, -d / 2 - .06, d / 2 + .06, z0, z1, -.05, .09) for z0, z1 in ((47.72, 47.82), (47.3, 47.47))]
    Y.box(pale, -h - .09, h + .09, 47.72, 47.82, -.05, .09); Y.box(pale, -h - .09, h + .09, 47.3, 47.47, -.05, .1); Y.box(pale, -1.62, 1.62, 51.4, 51.52, -.05, .1)
    coping(Y, 0, h, h, foot, apex, foot, worn(k, '#b7aa90'), .37, .08, -.46); [Y.box(worn(k, '#c9b48c'), e * 2.45 - .16, e * 2.45 + .16, 50.98, 51.5, -.4, .1) for e in (-1, 1)]; k.turned(worn(k, '#b7aa90'), b1 + d - .2, c, [(.2, 55.15), (.2, 55.5), (.13, 55.55), (.17, 55.61), (.17, 55.67)], 4)
    for s in (-1, 1): solid(k, slate, [(84.9, c, 54.5), (87.55, c, 54.5), (87.55, c + s * 2.62, 51.3), (84.9, c + s * 2.62, 51.3)][::s], .25)
    F.block(k.c('#8d4a3e'), (85.0, 87.5, c - .09, c + .09), 54.42, 54.6)
    # ---- eaves: brick dentils, a black moulded gutter; the roof, its flat metal top with standing seams
    for s, X, h_ in F.faces(q):
        k.dentils(X, -h_, h_, 51.15, course, .257, .12, .14); X.box(shade, -h_, h_, 51.13, 51.29, -.05, .03); X.box(course, -h_ - .1, h_ + .1, 51.28, 51.43, -.05, .17); X.box(course, -h_ - .05, h_ + .05, 51.05, 51.14, -.05, .06)
    F.block(black, q, 51.42, 51.56, .2); F.frustum(black, (b0 - .22, b1 + .22, a0 - .22, a1 + .22), (b0 - .35, b1 + .35, a0 - .35, a1 + .35), 51.56, 51.74); F.block(black, q, 51.74, 51.8, .37)
    flat = (76.95, 84.75, 58.0, 71.95); F.frustum(slate, (b0 - .32, b1 + .32, a0 - .32, a1 + .32), flat, 51.79, 54.66); F.block(metal, flat, 54.6, 54.74, .05); F.frustum(metal, flat, (80.84, 80.86, 62.0, 68.0), 54.73, 54.93)
    R = F.wall(80.85, 65.0, 'E'); seam = k.c('#6a7077')
    for i in range(21):
        u = -6.0 + .6 * i; t = min(1, (u + 7) / 4, (6.95 - u) / 3.95); [k.at(R, u).moved(turn=90).relief(seam, Polygon([(s * 3.86, 54.7), (s * 3.9 * (1 - t) + s * .04, 54.71 + .2 * t), (s * 3.9 * (1 - t) + s * .04, 54.78 + .2 * t), (s * 3.86, 54.79)]), .02, -.02) for s in (-1, 1)]
    for (p0, p1) in (((b0 - .31, a0 - .31), (76.95, 58.0)), ((b0 - .31, a1 + .31), (76.95, 71.95)), ((b1 + .31, a1 + .31), (84.75, 71.95)), ((b1 + .31, a0 - .31), (84.75, 58.0))): hip(k, k.c('#7a665c'), p0, p1, 51.84, 54.72)
    # ---- two chimneys, one of them with pots
    for b, hb, top in ((78.05, .6, 57.66), (83.67, .95, 57.78)):
        r = (b - hb, b + hb, 67.82, 68.4); n = worn(k, '#77695a'); F.block(brick, r, 53.5, 56.81); F.block(worn(k, '#a08f74'), r, 54.9, 55.3, .05); F.block(pale, r, 56.78, 57.04, .03); F.block(n, r, 56.74, 56.81, .07); wide = lambda g: (r[0] - g, r[1] + g, r[2] - g, r[3] + g)
        F.frustum(n, wide(.06), wide(.17), 57.03, 57.24); F.block(n, r, 57.24, 57.35, .21); F.frustum(worn(k, '#8f8877'), wide(.06), wide(-.03), 57.34, top)
    for b in (83.06, 84.28): pots(k, k.c('#c98f6c'), b, 68.11, 57.72)
    w = F.wall(b0, 0, 'W'); w.box(k.iron, -67.86, -67.74, G, 51.5, .02, .14); w.box(k.iron, -67.94, -67.66, 50.85, 51.1, .02, .22); F.block(blue, q, G, 43.45, .05)


def hip(k, m, p0, p1, z0, z1, w=.09):
    """A narrow capping down a hip, from (b, a) p0 at z0 up to p1 at z1."""
    d = (p1[0] - p0[0], p1[1] - p0[1]); n = (d[0] ** 2 + d[1] ** 2) ** .5; x, y = -d[1] / n * w, d[0] / n * w
    solid(k, m, [(p0[0] + x, p0[1] + y, z0), (p0[0] - x, p0[1] - y, z0), (p1[0] - x, p1[1] - y, z1), (p1[0] + x, p1[1] + y, z1)], .12)
