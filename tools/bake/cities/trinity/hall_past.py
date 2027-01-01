"""The dining hall and the kitchens as they have been since 1880: eight past states, each in today's frame, metres and levels, and each drawn with today's own parts wherever those still stand.

What each rests on. The research is history-east's dossier (2 January 2027); every photograph below was solved again here as a camera, from corners of Leeper, Bishops' and the kitchens that still stand.
  1880-84  Pritchard's timber hall. Plan from the Board of Works' detail plan 1168 of 1897, +-0.25 m. Heights and windows from two photographs, A. J. Campbell's of about 1900 (Museums Victoria MM 47402) and
           State Library Victoria H11701, which agree within 0.2 m. Sure. Estimated: its colour, the north wall west of the chimney, the wall behind the porch, and the west end, which Bishops' hides.
  1884-86  with the lower kitchens, Blacket Brothers, 1884. Their west gable, windows, big stack and finials are Campbell's. Estimated: their north end, before the house was built against it.
  1886-91  with the laboratory, Reed, Henderson and Smart, 1885-86: today's Sharwood Room, which no picture shows different.
  1891-26  with the servants' house, Arthur Blacket, 1891: today's Kitchens. Behind the hall, the Warden's kitchen and a verandah: plan 1897; west side and two chimneys where the two photographs cross.
           Estimated: the kitchen's east side, and the shape of its lower north part.
  1926-55  widened in stone for the 1926 year under one wide slate roof. The south and west walls are those standing. North wall from MM 003073 (early 1950s): windows opposite the south side's, two buttresses and
           a door seen, the rest supplied from the pattern. (The dossier first had these windows 1.5 m further east; its author's own camera, mended, now agrees to half a metre.)
           East end at b 79.2 from the album of 1954; what it looked like is not known, and it is drawn plain.
  1955-62  lengthened to b 86, with the triangular window and the Senior Common Room: MM 003031 and MM 000311, both of 1955, +-0.2 m. Sure.
  1962-12  the range across the court, from MM 000145 (1970): its height and bays are fair, its depth, about 2 m, to a metre or so. The year, and the hipping of the kitchens' west gable with it, are likely, not sure:
           the gable was there in 1923 and gone by March 2012. Estimated: what windows the lower kitchens' west wall kept.
  2012-25  roofs and lantern from the survey of 2018; the court's timber and glass from the aerial of 2021; the two slots in the east gable from a photograph inside. Estimated: the eastern rooms' walls.
Left out: interiors, the works of 1954-55, 2012 and 2023-25, fences, sheds and creeper. These models are not on the map.
"""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.kit import Kit
from cities.trinity.hall_parts import face, ashlar, blocks, solid, core, coping, cambered, pointed, rounded, hewn, worn, laid, REVEAL
from cities.trinity.hall_farran import south, west, link, clerestory, brown, OLDER, roof, under, OLD, DRESSED, B0, A0, A1, RIDGE, TOPZ, G
from cities.trinity.hall_kitchens import lower_kitchens, kitchens, pots
from cities.trinity.hall_sharwood import sharwood


# ---- 1880: Pritchard's timber hall, its porch, and what came to stand behind it
W1, E1, S1, N1, MID, TOP1, EAVE = 60.9, 79.15, 29.65, 37.7, 33.68, 51.05, 46.65                       # its walls, its ridge and its gutters
pitch = lambda a: TOP1 - (TOP1 - EAVE) * abs(a - MID) / 4.38


def boards(W, m, outline, holes, course=.21, d=.035):
    """Weatherboards: each course's lower edge as a thin lip along the wall, stopped at the openings."""
    _, z0, _, z1 = outline.bounds; cut = None
    for i in range(int((z1 - z0) / course)):
        z = z0 + i * course; s = outline.intersection(rect(-200, z, 200, z + .045))
        for h in holes: s = s.difference(rect(h.bounds[0], z - 1, h.bounds[2], z + 1)) if h.bounds[1] < z + .05 and h.bounds[3] > z else s
        for g in getattr(s, 'geoms', [s]):
            if g.geom_type == 'Polygon' and g.area > .01: a, _, b, _ = g.bounds; W.box(m, a + .01, b - .01, z, z + .045, -.05, d)


def spike(k, m, b, a, z, h): k.turned(m, b, a, [(.05, z - .3), (.05, z), (.1, z + .06), (.05, z + .14), (.07, z + .3 * h), (.03, z + .45 * h), (.008, z + h)], 6)


def timber(k):
    """The hall of 1880: boarded and painted, shingled, a brick chimney up its north side and a porch with two crossing gables beside Bishops'."""
    F = k.F; paint, edge, trim, shingle, brick, stone = k.c('#b3a383'), k.c('#9c8d70'), k.c('#857658'), k.c('#77726a'), laid(k, '#7f584b'), worn(k, '#c9b894'); up = EAVE - .15
    core(k, paint, (W1, E1, S1, N1), G, up, (MID, TOP1 - .3), 'b', .2); pair = lambda u, s: [cambered(u, 44.2, 46.2, .68, .34)]
    for side, a, e, at in (('N', N1, -1, (77.14, 73.47)), ('S', S1, 1, (69.45, 73.25))):
        W = F.wall(0, a, side); wall = rect(min(e * W1, e * E1), G, max(e * W1, e * E1), up); ops = [cambered(e * b, 44.2, 46.25, .68, .36) for b in at]
        face(W, wall, paint, ops, [(trim, cambered(e * b, 44.05, 46.45, .84, .42)) for b in at]); boards(W, edge, rect(wall.bounds[0], 42.9, wall.bounds[2], up), [cambered(e * b, 44.05, 46.45, .84, .42) for b in at] + ([rect(-70.75, 42, -68.55, 47)] if side == 'N' else []))
        for b in at:                                                                                     # two pointed lights under one head, a bar across each
            u = e * b; W.box(k.gl, u - .7, u + .7, 44.18, 46.2, -.3, -.22)
            for v in (-.35, .35): blocks(W, trim, cambered(u, 45.35, 46.25, .68, .36).intersection(rect(u + v - .36, 45.35, u + v + .36, 46.3)).difference(pointed(u + v, 45, 46.02, .28, 4)), -.06, -.2)
            W.box(trim, u - .06, u + .06, 44.2, 45.7, -.22, -.05); [W.box(trim, u + v - .33, u + v + .33, 45.1, 45.16, -.22, -.1) for v in (-.35, .35)]; W.box(trim, u - .92, u + .92, 43.97, 44.06, -.05, .12)
    for side, b, e in (('E', E1, 1), ('W', W1, -1)):
        W = F.wall(b, 0, side); g = Polygon([(e * S1, G), (e * N1, G), (e * N1, up), (e * MID, TOP1 - .2), (e * S1, up)]); blocks(W, paint, g if g.exterior.is_ccw else Polygon(g.exterior.coords[::-1]), 0, -.19)
        if e > 0: boards(W, edge, Polygon(g.exterior.coords).intersection(rect(-200, 42.9, 200, 50.6)), [])
    for s, a in ((-1, S1 - .35), (1, N1 + .35)):
        solid(k, shingle, [(W1 - .05, MID, TOP1), (E1 + .28, MID, TOP1), (E1 + .28, a, pitch(a)), (W1 - .05, a, pitch(a))][::s], .14); F.block(trim, (W1, E1 + .28, *sorted((a, a + s * .13))), pitch(a) - .16, pitch(a) - .02)
    V = F.wall(E1 + .28, 0, 'E'); coping(V, MID, 4.38, 4.38, EAVE - .2, TOP1 - .2, EAVE - .2, paint, .24, .05, -.02, 0); spike(k, trim, E1 + .2, MID, TOP1, 1.6); F.block(k.c('#8f8a80'), (W1, E1 + .28, MID - .08, MID + .08), TOP1 - .07, TOP1 + .05)
    for b in (68.2, 75.5):                                                                               # the small three-cornered ventilators on the south slope
        a = 31.6; z = pitch(a); F.plan(k.dark, [(b - .3, a - .1), (b + .3, a - .1), (b + .3, a + .5), (b - .3, a + .5)], z - .2, z + .25); solid(k, shingle, [(b, a - .18, z + .5), (b + .42, a - .18, z + .02), (b, a + .55, z + .55)], .06); solid(k, shingle, [(b, a - .18, z + .5), (b, a + .55, z + .55), (b - .42, a - .18, z + .02)], .06)
    # the chimney on the north side: broad at its foot, with sloping stone shoulders
    c = 69.67; F.block(brick, (c - 1.1, c + 1.1, N1 - .1, 38.72), G, 44.75); F.frustum(stone, (c - 1.12, c + 1.12, N1 - .1, 38.74), (c - .55, c + .55, N1 - .1, 38.55), 44.74, 45.55); F.block(brick, (c - .55, c + .55, N1 - .1, 38.55), 45.3, 47.5); F.frustum(stone, (c - .6, c + .6, N1 - .15, 38.6), (c - .48, c + .48, N1, 38.48), 47.45, 47.68)
    q = (c - .48, c + .48, 37.75, 38.48); F.block(brick, q, 47.6, 51.2); F.block(k.c('#7f584b'), q, 50.62, 50.72, .05); F.block(stone, q, 51.12, 51.28, .09); F.block(stone, q, 51.28, 51.44, .15); F.frustum(stone, (c - .56, c + .56, 37.67, 38.56), (c - .28, c + .28, 37.9, 38.33), 51.43, 51.68)
    k.turned(k.iron, c, 38.11, [(.13, 51.6), (.13, 52.8), (.17, 52.85), (.17, 53.0), (.12, 53.05), (.12, 53.2)], 8)
    porch(k, paint, edge, trim, shingle)


def porch(k, paint, edge, trim, shingle):
    """Two gables of one size crossing, each with a pierced bargeboard, a pendant and a turned finial; a wide door to the west, one pointed light to the south."""
    F = k.F; b0, b1, a0, a1 = 60.4, 62.8, 27.1, 29.65; foot, top = 45.5, 47.9; cb, ca = 61.6, 28.45; core(k, paint, (b0, b1, a0, a1 + .2), G, foot, None, 'a', .18)
    for side, c, h, x in (('W', ca, 1.35, b0), ('S', cb, 1.2, a0)):
        W = F.wall(b0, ca, 'W') if side == 'W' else F.wall(cb, a0, 'S'); g = Polygon([(-h, G), (h, G), (h, foot + .1), (0, top - .12), (-h, foot + .1)])
        o = cambered(0, 42.9, 45.1, .5, .34) if side == 'W' else pointed(-.1, 43.75, 45.25, .36, 5); t = cambered(0, 42.9, 45.24, .62, .36) if side == 'W' else pointed(-.1, 43.65, 45.45, .48, 5)
        face(W, g, paint, [o], [(trim, t)]); boards(W, edge, g.intersection(rect(-3, 42.9, 3, 47.2)), [t])
        if side == 'W': W.box(k.c('#4a4036'), -.52, .52, G, 45.12, -.3, -.2); [W.box(k.c('#5e5245'), u - .02, u + .02, 42.95, 44.95, -.22, -.15) for u in (-.25, 0, .25)]; W.box(k.c('#8d8a80'), -.8, .8, G, 42.9, 0, .45)
        else: W.box(k.gl, -.5, .3, 43.7, 45.3, -.3, -.22); W.box(trim, -.13, -.07, 43.75, 45.1, -.22, -.1)
        n = 7                                                                                            # the bargeboard, cut in scallops
        for s in (-1, 1):
            e = h + .28; p = lambda t: (s * e * t, top - (top - foot + .28) * t); q = [p(0), p(1)]; low = []
            for i in range(n, 0, -1): x0, z0 = p(i / n); x1, z1 = p((i - .5) / n); low += [(x0, z0 - .2), (x1, z1 - .34)]
            ring = [(0, top), (s * e, top - (top - foot + .28))] + low + [(0, top - .22)]; W.relief(trim, Polygon(ring).buffer(0), .34, .28)
        W.box(trim, -.035, .035, top - .75, top, .26, .36); bb, aa = (b0 - .31, ca) if side == 'W' else (cb, a0 - .31); spike(k, trim, bb, aa, top, .95)
    e, f = 1.48, 45.22; w, s, n, x = b0 - .33, a0 - .33, a1 + .3, cb + e; z = top + .04; valley = (cb - e, ca - e - .15, f)                         # the two roofs, each stopped where it meets the other
    for ring in ([(cb, s, z), (cb, ca, z), valley], [(w, ca, z), valley, (cb, ca, z)], [(cb, s, z), (x, s, f), (x, n, f), (cb, n, z)], [(w, ca, z), (cb + .9, ca, z), (cb + .9, n + .15, f), (w, n + .15, f)]): solid(k, shingle, ring, .1)


def back(k, boarded=True):
    """Behind the hall from about 1891 to 1954: the Warden's kitchen, gabled along a and tied into Leeper's north wall, and the verandah between it and the hall."""
    F = k.F; stone, pale, slate, brick, band, paint, edge = k.c('#9a8a70'), k.c('#c2b79e'), k.c('#665c55'), laid(k, '#7f584b'), worn(k, '#c9b894'), k.c('#b3a383'), k.c('#9c8d70'); tin = k.c('#77706a')
    core(k, pale, (82.6, 87.6, 24.15, 33.3), G, 47.1, None, 'a', 0); core(k, slate, (82.6, 87.6, 24.15, 31.2), 47.05, 47.1, (84.9, 49.5), 'a', .06); F.block(stone, (81.3, 85.5, 33.3, 41.55), G, 46.3)
    for s, b in ((-1, 82.35), (1, 87.85)): solid(k, slate, [(84.9, 24.15, 49.75), (84.9, 31.3, 49.75), (b, 33.5, 47.1), (b, 24.15, 47.1)][::s], .16)
    solid(k, slate, [(84.9, 31.3, 49.75), (87.85, 33.5, 47.1), (82.35, 33.5, 47.1)], .16); F.block(slate, (83.3, 86.5, 24.2, 31.5), 47.0, 48.2); k.gabled(slate, (81.3, 85.5, 33.3, 41.55), 46.3, 47.9, 'a', .2)
    E = F.wall(87.6, 0, 'E')
    for a in (26.5, 30.8): E.box(k.gl, a - .5, a + .5, 44.3, 46.1, -.1, .05); E.box(band, a - .62, a + .62, 44.16, 44.3, -.05, .12); E.box(k.iron, a - .5, a + .5, 45.17, 45.23, 0, .1)
    q = (84.45, 85.35, 29.55, 30.45); F.block(brick, q, 48.5, 51.9); F.block(band, q, 50.15, 50.35, .05); F.block(band, q, 51.85, 52.02, .1); F.block(worn(k, '#8f8877'), q, 52.02, 52.18, .17); F.frustum(band, (84.5, 85.3, 29.6, 30.4), (84.7, 85.1, 29.8, 30.2), 52.17, 52.45)
    for a in (29.72, 30.0, 30.28): pots(k, k.c('#a07a5e'), 84.9, a, 52.35, 1.4)
    q = (82.55, 83.45, 37.2, 38.1); F.block(brick, q, 47.0, 52.3); F.block(band, q, 50.9, 51.0, .05); F.block(band, q, 52.15, 52.35, .1); F.block(worn(k, '#8f8877'), q, 52.35, 52.45, .17); F.frustum(band, (82.5, 83.5, 37.15, 38.15), (82.75, 83.25, 37.4, 37.9), 52.44, 52.7); pots(k, k.c('#a07a5e'), 83.0, 37.65, 52.65, 1.05)
    # the verandah, under one slope; boarded where it shows between the hall and Leeper
    solid(k, tin, [(82.6, 24.15, 47.15), (82.6, 33.3, 47.15), (79.2, 33.3, 46.1), (79.2, 24.15, 46.1)], .1); solid(k, tin, [(81.35, 33.3, 46.75), (81.35, 41.5, 46.75), (79.2, 41.5, 46.1), (79.2, 33.3, 46.1)], .1)
    k.row(F.wall(81.25, 41.45, 'N'), [0.05, 1.95], lambda X: X.box(edge, -.06, .06, G, 46.2, -.06, .06))
    W = F.wall(79.35, 0, 'W'); u0, u1 = (-29.7, -24.15) if boarded else (-26.9, -24.15); W.box(paint, u0, u1, G, 46.05, -.12, 0); d = rect(-29.66, 42.9, -28.66, 45.35)
    boards(W, edge, rect(u0, 42.9, u1, 46.0), [d] if boarded else [])
    if boarded: W.box(k.c('#4a4036'), -29.6, -28.72, G, 45.3, -.05, .06); W.box(edge, -29.68, -28.64, 45.3, 45.4, -.05, .08)


# ---- 1926: widened in stone, under one wider roof of slate
def stone_hall(k, b1, over, slate='#67666b'):
    """The walls of 1926 that still stand, and the roof they were built for, as far east as b1."""
    F = k.F; m, old = k.c(slate), k.c(OLD); south(k, min(b1 - .3, 86.1)); west(k); core(k, old, (B0 - .34, b1, A0, A1), G, under(A0) - .02, (RIDGE, under(RIDGE) - .25), 'b')
    for s, e in ((-1, 26.42), (1, 40.92)): solid(k, m, [(60.25, RIDGE, TOPZ), (b1 + over, RIDGE, TOPZ), (b1 + over, e, roof(e)), (60.25, e, roof(e))][::s], .16); F.block(k.iron, (60.3, b1 + over, *sorted((e, e + s * .13))), roof(e) - .16, roof(e) - .03)
def ridge(k, b0, b1): k.F.block(k.c('#a4a6a5'), (b0, b1, RIDGE - .12, RIDGE + .12), TOPZ - .06, TOPZ + .05)


def north_1926(k, b1, shown=True):
    """The north wall: windows that answer the south side's, with buttresses between them, and a door by the kitchens. The photograph shows three windows and two buttresses; those nearest Bishops' stand in
    its shadow and are supplied from the pattern."""
    F = k.F; old, dress, rough = k.c(OLD), worn(k, DRESSED), hewn(k, '#93805f'); N = F.wall(0, A1, 'N'); at = (-73.0, -69.25, -65.5, -61.75) if shown else (); top = under(A1) - .02
    face(N, rect(-b1, G, -B0, top), old, [rounded(u + x, 44.45, 46.38, .25) for u in at for x in (-.66, 0, .66)] + ([rect(-76.42, G, -75.58, 45.6)] if shown else []), [(dress, rect(u - 1.1, 44.2, u + 1.1, 46.9)) for u in at] + ([(dress, rect(-76.62, G, -75.38, 45.85))] if shown else []))
    if shown: ashlar(N, brown(k), rect(-b1, G, -B0, top).difference(unary_union([rect(u - 1.1, 44.2, u + 1.1, 46.9) for u in at] + [rect(-76.62, G, -75.38, 45.85)])), **OLDER, seed=22)
    for u in at: N.box(k.gl, u - .93, u + .93, 44.43, 46.4, -.26, -.2); N.box(dress, u - 1.0, u + 1.0, 44.32, 44.44, -.1, .1)
    if shown: N.box(k.c('#4a4036'), -76.44, -75.56, G, 45.62, -.3, -.22)
    for u in (-71.1, -67.35, -63.6) if shown else ():
        X = k.at(N, u); X.box(rough, -.3, .3, G, 44.7, -.1, .72); X.box(rough, -.3, .3, 44.7, 45.85, -.1, .46); Y = X.moved(turn=90)
        for d0, d1, z, r in ((.4, .76, 44.68, .42), (-.1, .5, 45.83, .68)): Y.relief(dress, Polygon([(d0, z), (d1, z), (d1, z + .1), (d0, z + r)]), .33, -.33)


def east_1926(k, b1):
    """Nobody is known to have photographed it: a plain stone gable with boards along its slopes."""
    E = k.F.wall(b1, 0, 'E'); blocks(E, hewn(k, OLD), Polygon([(A0, G), (A1, G), (A1, under(A1)), (RIDGE, under(RIDGE)), (A0, under(A0))]), 0, -REVEAL); coping(E, RIDGE, 7.0, 7.0, roof(26.67) - .2, TOPZ - .2, roof(40.67) - .2, k.c('#c8bfa8'), .2, .39, .24, 0)


# ---- 1955: lengthened to b 86
def east_1955(k, triangle=True):
    """The east end, rendered and lined out as big ashlar, under white boards: a great triangular window until 2012, then two thin slots."""
    F = k.F; E = F.wall(86.05, 0, 'E'); render, line, white = k.c('#bcb4a2'), k.c('#a89f8d'), k.c('#dedbd2'); g = Polygon([(A0, 43.25), (A1, 43.25), (A1, under(A1)), (RIDGE, under(RIDGE)), (A0, under(A0))])
    tri = Polygon([(30.9, 47.2), (36.55, 47.2), (RIDGE, 50.28)]); holes = [tri] if triangle else [rect(u - .13, 47.9, u + .13, 50.0) for u in (33.15, 34.2)]
    face(E, g, render, holes); E.box(k.c('#4d4a46'), A0, A1, G, 43.25, -REVEAL, .05); [F.wall(83, a, s).box(render, -3.1, 3.05, G, under(a) - .02, -.3, .03) for s, a in (('N', A1),)]
    for i in range(18):                                                                                  # the joints, struck in the render
        z = 43.68 + .43 * i; s = g.intersection(rect(20, z, 50, z + .03)).difference(holes[0].buffer(.06) if triangle else rect(32.95, 47.8, 34.4, 50.1))
        for q in getattr(s, 'geoms', [s]):
            if q.geom_type == 'Polygon' and q.area > .004: a0, _, a1, _ = q.bounds; E.box(line, a0 + .05, a1 - .05, z, z + .03, -.05, .03)
    if triangle:
        E.relief(k.gl, tri.buffer(.03, join_style='mitre'), -.2, -.28); w = 5.65 / 8; h = lambda a: 47.2 + 3.08 * (1 - abs(a - RIDGE) / (RIDGE - 30.9 if a < RIDGE else 36.55 - RIDGE))
        for i in range(1, 8): a = 30.9 + i * w; E.box(white if i == 4 else k.iron, a - (.05 if i == 4 else .025), a + (.05 if i == 4 else .025), 47.2, h(a) - .04, -.22, -.1)
        for z in (47.98, 48.78): t = (z - 47.2) / 3.08; E.box(k.iron, 30.9 + t * (RIDGE - 30.9) + .05, 36.55 - t * (36.55 - RIDGE) - .05, z - .025, z + .025, -.22, -.12)
        E.box(white, 30.7, 36.75, 47.08, 47.19, -.1, .12)
    else: [E.box(k.gl, u - .41, u + .41, 47.85, 50.05, -.32, -.26) for u in (33.68,)]
    coping(E, RIDGE, 7.25, 7.25, roof(26.42) - .24, TOPZ - .24, roof(40.92) - .24, white, .26, .42, .28, 0)


def common_room(k):
    """The Senior Common Room of 1955, pulled down in 2012: one storey against the hall and Leeper, a tiled roof falling to the lawn."""
    F = k.F; render, line, white, tile, dark = k.c('#bcb4a2'), k.c('#a89f8d'), k.c('#dedbd2'), k.c('#6f5347'), k.c('#4d4a46'); b0, b1, a0, a1 = 86.05, 91.0, 24.15, 34.0; drop = lambda b: 47.05 - .165 * (b - b0)
    core(k, render, (b0 - .4, b1, a0, a1), G, drop(b1) - .15); solid(k, tile, [(b0, a0, 47.05), (b0, a1 + .25, 47.05), (b1 + .35, a1 + .25, drop(b1 + .35)), (b1 + .35, a0, drop(b1 + .35))][::-1], .1); F.block(white, (b1 + .3, b1 + .42, a0, a1 + .25), drop(b1) - .28, drop(b1) - .06)
    solid(k, white, [(b0, a1 + .2, 46.94), (b1 + .35, a1 + .2, drop(b1 + .35) - .11), (b1 + .35, a1 + .28, drop(b1 + .35) - .11), (b0, a1 + .28, 46.94)], .2)
    E = F.wall(b1, 0, 'E'); wins = ((24.2, 26.15), (30.95, 32.95)); up = drop(b1) - .12; face(E, rect(a0, 43.25, a1, up), render, [rect(x, 43.95, y, 45.3) for x, y in wins])
    for x, y in wins: E.box(k.gl, x, y, 43.93, 45.32, -.28, -.2); [E.box(k.iron, v - .025, v + .025, 43.95, 45.3, -.22, -.12) for v in (x + .03, x + (y - x) * .33, y - .03)]; E.box(k.iron, x, y, 44.92, 44.97, -.22, -.12); E.box(white, x - .05, y + .05, 43.85, 43.985, -.1, .09)
    N = F.wall(0, a1, 'N'); face(N, Polygon([(-b1, 43.25), (-b0, 43.25), (-b0, 46.85), (-b1, up)]), render, [rect(-89.1, 43.25, -88.0, 45.35)]); N.box(k.gl, -89.12, -87.98, 43.25, 45.37, -.28, -.2); N.box(line, -89.35, -87.75, 45.37, 45.72, -.05, .03); [N.box(k.iron, u - .03, u + .03, 43.25, 45.35, -.22, -.1) for u in (-89.07, -88.55, -88.03)]; [N.box(k.iron, -89.1, -88.0, 43.3 + .41 * i, 43.34 + .41 * i, -.22, -.14) for i in range(1, 5)]
    S = F.wall(0, a0 + .02, 'S'); S.box(render, 88.2, b1, G, up, -.3, 0)
    for W, u0, u1 in ((E, a0, a1), (N, -b1, -b0), (S, 88.2, b1)): W.box(dark, u0, u1, G, 43.25, -.3, .05)
    for i in range(6): z = 43.68 + .43 * i; [E.box(line, x, y, z, z + .03, -.05, .03) for x, y in (((a0, a1),) if z > 45.35 or z < 43.8 else ((26.3, 30.8), (33.1, a1)))]; [N.box(line, x, y, z, z + .03, -.05, .03) for x, y in ((-b1, -89.4), (-87.7, -b0))]
    F.block(render, (80.0, 86.0, A1 + .02, 41.6), G, 46.15); F.block(k.c('#8b8c88'), (80.0, 86.1, A1 + .02, 41.6), 46.15, 46.25); k.F.wall(86.0, 41.0, 'E').box(k.gl, -.35, .35, 43.9, 45.9, -.1, .05)


def court_range(k):
    """Across the hall's north side by 1970, and likely since 1962: a flat-roofed range about two metres deep, windows over pale panels between brick piers."""
    F = k.F; brick, panel, white = laid(k, '#7c5a4b', 'BRICK'), k.c('#cfc9bb'), k.c('#dedbd2'); b0, b1, a = 60.95, 76.48, 42.4; F.block(k.c('#b9b2a2'), (b0, b1, A1, a - .2), G, 46.2); F.block(k.c('#8b8c88'), (b0, b1, A1 + .55, a + .25), 46.2, 46.45); F.block(white, (b0, b1, a + .25, a + .33), 46.18, 46.5)
    N = F.wall(0, a, 'N'); N.box(panel, -b1, -b0, G, 44.0, -.25, 0); N.box(k.gl, -b1, -b0, 44.0, 46.2, -.25, -.1); N.box(white, -b1, -b0, 43.97, 44.06, -.2, .06); N.box(white, -b1, -b0, 45.4, 45.47, -.15, 0)
    n = 15; w = (b1 - b0) / n; k.row(N, [-b1 + w * i for i in range(n + 1)], lambda X: X.box(white, -.04, .04, 44.0, 46.2, -.2, 0)); k.row(N, [-b1 + 3 * w * i for i in range(6)], lambda X: X.box(brick, -.24, .24, G, 46.2, -.3, .16))


def rooms_2012(k):
    """The flat-roofed rooms of 2012, gone by 2025: east of the hall, and round the court in timber and glass. Their roofs are surveyed; the eastern ones' walls are not seen in any picture."""
    F = k.F; grey, edge, oak, warm = k.c('#8b8d8c'), k.c('#3b3e42'), k.c('#a4683c'), k.c('#8b5a38'); F.block(k.c('#b5ab97'), (86.1, 90.6, 26.1, 40.4), G, 46.25); F.block(edge, (86.05, 90.75, 26.0, 40.5), 46.25, 46.42); F.block(grey, (86.1, 90.6, 26.15, 40.35), 46.4, 46.5)
    E = F.wall(90.6, 33.25, 'E'); E.box(k.gl, -6.6, 6.6, 43.3, 45.8, -.05, .08); k.row(E, [-6.6 + 1.1 * i for i in range(13)], lambda X: X.box(edge, -.05, .05, G, 45.9, -.05, .17))
    for q in ((60.95, 76.48, A1 + .02, 45.7), (72.0, 76.05, 45.5, 53.0)): F.block(k.c('#55595d'), (q[0] + .3, q[1], q[2], q[3] - .3), G, 46.6); F.block(edge, q, 46.6, 46.82, .15); F.block(grey, q, 46.8, 46.9, -.05)
    F.block(k.c('#55595d'), (63.8, 72.0, 41.4, 44.0), 46.85, 47.95); F.block(grey, (63.7, 72.1, 41.3, 44.1), 47.95, 48.15); F.wall(67.9, 44.0, 'N').box(k.gl, -3.9, 3.9, 47.05, 47.8, -.05, .09)
    for W, u0, u1 in ((F.wall(0, 45.4, 'N'), -72.0, -61.0), (F.wall(72.3, 0, 'W'), -52.9, -45.4), (F.wall(0, 52.7, 'N'), -75.9, -72.3)):
        W.box(k.gl, u0, u1, 43.1, 46.1, -.06, .06); W.box(oak, u0, u1, 46.05, 46.6, -.1, .14); W.box(warm, u0, u1, G, 43.1, -.1, .1); n = max(2, round((u1 - u0) / 1.5)); w = (u1 - u0) / n; k.row(W, [u0 + .12 + (u1 - u0 - .24) * i / n for i in range(n + 1)], lambda X: X.box(oak, -.1, .1, G, 46.1, -.1, .16)); W.box(oak, u0, u1, 45.2, 45.3, -.05, .12)


# ---- the states
def _north_end(k):
    """The lower kitchens' north end before the two-storey house was built against it. Not recorded: drawn as the south end is."""
    N = k.F.wall(0, 56.28, 'N'); brick, pale = laid(k, '#6f4d42'), worn(k, '#c9b894'); blocks(N, brick, Polygon([(-86.0, G), (-75.95, G), (-75.95, 47.15), (-78.6, 50.45), (-81.0, 47.9), (-83.3, 50.45), (-86.0, 46.9)]), .05, -.3)
    for c, x0, z0, x1, z1 in ((-78.6, -75.8, 47.15, -80.95, 47.95), (-83.3, -81.05, 47.95, -86.15, 46.95)):
        for x, z in ((x0, z0), (x1, z1)): N.relief(pale, Polygon([(x, z - .05), (c, 50.5), (c, 51.12), (x, z + .5)]), .12, -.3)


def _draw(name, *parts):
    k = Kit()
    for p in parts: p(k)
    return k.out(name)


old_kitchens = lambda y: lambda k: lower_kitchens(k, y)
plain_house = lambda k: kitchens(k, ivy=False)
laboratory = lambda k: sharwood(k, cabinet=False)


def hall_1880(): return _draw('The Dining Hall', timber)
def hall_1884(): return _draw('The Dining Hall and the Kitchen', timber, old_kitchens(1884), _north_end)
def hall_1886(): return _draw('The Dining Hall, the Kitchen and the Laboratory', timber, old_kitchens(1884), _north_end, laboratory)
def hall_1891(): return _draw('The Dining Hall, the Kitchens and the Laboratory', timber, back, old_kitchens(1891), plain_house, laboratory)
def hall_1926(): return _draw('The Dining Hall, the Kitchens and the Laboratory', lambda k: (stone_hall(k, 79.2, .32), ridge(k, 60.25, 79.5), north_1926(k, 79.2), east_1926(k, 79.2)), lambda k: back(k, False), old_kitchens(1926), plain_house, laboratory)
def hall_1955(): return _draw('The Dining Hall, the Kitchens and the Laboratory', lambda k: (stone_hall(k, 86.05, .36), ridge(k, 60.25, 86.4), north_1926(k, 80.0), east_1955(k)), common_room, old_kitchens(1955), plain_house, laboratory)
def hall_1962(): return _draw('The Dining Hall, the Kitchens and the Laboratory', lambda k: (stone_hall(k, 86.05, .36), ridge(k, 60.25, 86.4), north_1926(k, 80.0, False), east_1955(k)), common_room, court_range, old_kitchens(1962), plain_house, laboratory)
def hall_2012():
    return _draw('The Dining Hall, the Kitchens and the Sharwood Room', lambda k: (stone_hall(k, 86.05, .36, '#625f69'), ridge(k, 60.25, 66.7), ridge(k, 80.0, 86.4), north_1926(k, 80.0, False), east_1955(k, False)), lambda k: link(k, 87.8, True),
                 lambda k: clerestory(k, 79.9, ((75.9, 79.6), (72.2, 75.5), (68.1, 71.8)), False), rooms_2012, old_kitchens(2012), kitchens, sharwood)


PAST = [
    (1880, 1884, hall_1880, "William Pritchard's timber hall, with its porch"),
    (1884, 1886, hall_1884, 'with the lower kitchens, by Blacket Brothers'),
    (1886, 1891, hall_1886, 'with the laboratory, by Reed, Henderson and Smart'),
    (1891, 1926, hall_1891, "with the servants' house by Arthur Blacket, and the Warden's kitchen behind the hall"),
    (1926, 1955, hall_1926, 'widened in stone under one wide slate roof'),
    (1955, 1962, hall_1955, 'lengthened east, with a triangular window and the Senior Common Room'),
    (1962, 2012, hall_1962, 'with a range across the court side; the kitchens hipped to the west'),
    (2012, 2025, hall_2012, 'with a lantern, and flat-roofed rooms to the east and round the court'),
]
