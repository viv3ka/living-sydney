"""Behan (1933-35), Trinity College: a long residential wing of rock-faced Barrabool sandstone, three storeys under one steep slate roof, built as the
first part of a plan of 1920 by Blackett and Forster for the whole college. It first ended at its southern pair of chimneys (a 24.56), the same both ways from
its middle, in a blank gable. The 5.5 m beyond, with two-light windows and no cloister before it, was added in 1964. cities/trinity/behan_past.py draws it as it was before.

To the lawn, bays of leaded casements between stepped buttresses, and before all but the added part a cloister of ten four-centred
arches with a terrace on top. Two bays are entrances: steps, a door with a narrow light beside it, a lantern, and above them a parapet raised round a carved
shield; on the terrace behind each a smaller window and a door. To Royal Parade, buttresses in three stages tied by a string, and two gabled stair
bays, each with a canted oriel through all its storeys, a louvred slit and kneelered coping; behind its parapeted front part a bay draws in to a narrower
return under the main cornice, with windows of its own. Six chimneys with eight-sided heads and three flues each. The added part has darker, patchy slates
and a dark gutter.

    face    openings and buttresses, south to north (the numbers are the tables below, metres north in the college's frame)
    east    top: 2 two-light windows, 10 three-light. Middle: the same, but a two-light window and a door in bays 4 and 9. Ground: windows under those above,
            entrances in the same two bays. 12 buttresses, 4 downpipes (each against a buttress, north, south, north, south of it), 10 arches, 11 buttresses
    west    each storey: 2 two-light, 2 three-light; bay; 4 three-light; bay; 2 three-light. 8 buttresses, 1 downpipe. Each bay: on each storey three lights
            between two single ones in the oriel, and two lights in each return
    south   a two-light window on each storey in the middle, and a small one in the gable
    north   big smooth blocks, not rock-faced, blank but for the small window in the gable

Sources, and what each gave:
  the City of Melbourne's 2023 building footprints (CC BY 4.0), structure 815064: the plan;
  its 3D Point Cloud 2018 (CC BY 4.0), to about 0.1 m for a wall's plane: every wall, the ridge, eaves, terrace, parapet, gables and bays, each chimney's place,
    size and top but the darkest one's (a few points only), the returns behind the bays, the south end's windows (dark points at their levels);
  the college's photograph Behan.jpg, square on to the east front: every opening, buttress, arch, pipe and level there, to about 0.1 m along the front and 0.05 m
    in height (fitted to the two ends, the eaves and the terrace), the arches' outline, the shields, steps and plinths, and the chimneys' stages;
  Wikimedia Commons, "Trinity College Behan Building ... (4598955422)": the same front from the south-east, the soot on the north-eastern chimney and the flue
    behind it, the splayed terrace doors, and the south end's windows;
  the college's "Newly completed Behan building from Royal Parade 1935" (trinity-college.shorthandstories.com/evolving-campus): the west front, its oriels, copings
    and buttresses, to about 0.15 m (the south end it shows is the first one, at a 24.56);
  the college's "MM 003058" (the same site, the-chapel), looking north before Cowan was built: that first south end, blank, with the gable's small window and
    two flues' breasts;
  the college's view of cars before the wing, c. 1957, and its timeline (timeline-150-years-of-trinity): the stone's courses, the copings, window mouldings,
    shields and rainwater heads from close by; "extended slightly in 1964";
  the college's archive (flickr.com/photos/trinitycollegecollections), found by the history session: MM 002626, 1947, an entrance arch and its shield square on, for
    the arms, pier, string and stepped pilasters, to 1 cm; MM 002860, c. 1936, the north gable bare before Gourlay hid it, and the returns' windows on every storey;
  The Fleur-de-Lys, October 1935 (found by the history session): the east front whole, ten arches and ten bays; and the first south end from the gate, smooth, with
    its breasts and slit, and the arched opening in the cloister's end wall;
  Wikimedia Commons, "Trinity college behan.jpg": the south-west corner in colour, with the added part and its two-light windows;
  the same page's "Campus aerial 2021", from the north-west: the chimneys' flues, the returns and their windows, the north gable's window, the copper valleys,
    and the two steel flues at the north end, which are not there about 1936;
  the same page's "Behan building under construction 1934": the northern bays behind today's trees. Trinity Today 84 (2018) for Blackett and Forster's plan; that they
    also drew this wing is likely, and not confirmed. The Victorian Heritage Database refused to open.

Estimated: the ground-floor windows of the east front's southern bays, behind a tree, and the tenth arch's details; the added part's windows to the west,
seen only at a slant (0.3 m); how the windows in the bays' returns divide, in shade in every photograph; the form of the small window in today's south gable; the arches drawn across the cloister either side of each
entrance, glimpsed in shadow; the northern door, taken to be like the southern; the cloister's grille. No photograph after dark was found: the stone is unlit and the two lanterns burn.
Arms: the two shields over the entrances are the college's, as the council adopted them in 1878, "three trefoils with a chevron", and as it bore them until the
grant of 1964 put three stars on the chevron. The college's page on its arms names "the badges in the stonework of the Behan Building", and gives the early form: a
"Swiss" shield "with a double-scooped upper border". Outline, chevron and trefoils are traced from a shield square on in 1947 (MM 002626), and agree with
the northern one in the view of c. 1957 and the southern in Commons 4598955422: stalked trefoils, two over one, no stars. They are carved, not
coloured; their slightly darker tone here stands for the shadows. The panels on the oriels hold a shield too, plain as far as the photograph of 1935 shows.
The map's ground lies some 0.7 m below the surveyed lawn here, so the bluestone base shows deeper than it is, and the four steps stand on a plain footing.
Left out: the wire guards on the terrace, soil pipes on the bays, the slates' pattern, and bicycles. Blocks standing proud of the stone
are scattered to suggest its rock face, not surveyed."""
import math, random
import numpy as np
from shapely.geometry import Point, Polygon, box as rect
from shapely.ops import unary_union
from cities.melbourne_forum import loft
from cities.painted import LIT
from cities.trinity.kit import Kit, LEAD

TOP, PLOT, MOST = 62.1, (-22.7, -0.7, 18.2, 65.7), 72000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

A0, FIRST, A1, BE, BW = 19.08, 24.56, 65.05, -6.47, -16.95         # the south end, the first south end (to 1964) and the north end; the east and west walls
BR, EAVE, RIDGE, OUT = -11.72, 53.84, 60.02, .33                  # the ridge's line, the slates' foot and the ridge, and how far the eaves stand out
GROUND, FLOOR, TERRACE = 40.6, 42.95, 46.8                        # below the ground, the cloister's floor and its roof
ROLL = [(-.1, 52.85), (.05, 52.85), (.06, 52.89), (.03, 52.91), (.1, 52.93), (.1, 52.99), (-.1, 52.99)]      # the double moulding under the cornice's fascia
ROWS = ((43.7, 45.3), (47.45, 49.05), (51.0, 52.62))              # the glass of the three storeys
# east front, south to north: buttresses; (middle, lights) of each window
EB = (19.41, 24.89, 28.91, 32.92, 37.24, 41.2, 45.13, 49.04, 52.95, 57.14, 61.0, 64.72)
ETOP = ((21.03, 2), (23.45, 2), (26.99, 3), (30.99, 3), (35.12, 3), (39.22, 3), (43.11, 3), (47.01, 3), (50.89, 3), (54.88, 3), (58.93, 3), (62.67, 3))
EMID = tuple(w for w in ETOP if w[0] not in (35.12, 54.88)) + ((34.15, 2), (53.91, 2))          # over each entrance a smaller window and, beside it,
EDOOR, EARCH = (36.26, 55.9), (26.79, 30.87, 35.07, 39.23, 43.19, 47.13, 51.07, 55.11, 59.13, 62.87)   # the door to the terrace; the cloister's ten arches
EPIPE = (29.36, 40.75, 49.49, 60.55)
# west front, south to north
WB = (19.36, 24.84, 28.4, 41.1, 44.65, 48.2, 61.2, 64.77)
WWIN = ((20.8, 2), (23.24, 2), (26.6, 3), (30.1, 3), (39.45, 3), (42.85, 3), (46.4, 3), (49.95, 3), (59.45, 3), (63.0, 3))
BAYS = ((31.45, 38.25), (51.42, 58.25))                            # the stair bays


def behan(): return wing()


def wing(south=A0, name='Behan'):
    """The building from its `south` end: A0 is today's, FIRST the one it had until 1964 (behan_past.py). What both have is the same to the last triangle."""
    k = Kit(); F = k.F; new = south < FIRST; parts = ((A0, FIRST), (FIRST, A1)) if new else ((FIRST, A1),); ours = lambda q: tuple(x for x in q if (x[0] if isinstance(x, tuple) else x) > south)
    eb, etop, emid, wb, wwin = (ours(q) for q in (EB, ETOP, EMID, WB, WWIN)); seed = lambda X, u, z, d: random.Random(','.join('%.1f' % v for v in X.P(u, z, d)))
    wall, pale, deep = k.c('#a98f60'), k.c('#b39a6a'), k.c('#9d8456'); dress, pink, ends = k.c('#d3b88a'), k.c('#c4a07c'), k.c('#9c8768')
    slate, old, green, lead = k.c('#84705a'), k.c('#766b5e'), k.c('#8fb39c'), k.c(LEAD); pipe, blue, step = k.c('#4b524e'), k.c('#7c786d'), k.c('#806355')
    shade = k.c('#77644a'); cream, inner, soot, edge, oak = k.c('#cdc0a4'), k.c('#b9a582'), k.c('#4a4339'), k.c('#4a4c50'), k.c('#4a3a2c')
    E, W = F.wall(BE, 0, 'E'), F.wall(BW, 0, 'W'); w = lambda a: -a          # u on E is a; on W it is -a

    def along(m, X, u0, u1, prof):
        """A moulding of one (out, up) outline run along a wall from u0 to u1."""
        Y = X.moved(u=(u0 + u1) / 2).moved(turn=90); h = (u1 - u0) / 2; Y.relief(m, Polygon(prof), h, -h)
    def skin(m, X, u0, u1, z0, z1, holes, t=.3):
        """The outer stones of a wall, left open at each (u0, u1, z0, z1)."""
        cut = sorted({z0, z1, *(min(max(z, z0), z1) for h in holes for z in h[2:])}); runs = []
        for a, b in zip(cut, cut[1:]):
            hs = tuple(sorted((h[0], h[1]) for h in holes if h[2] < b - 1e-6 and h[3] > a + 1e-6))
            if runs and runs[-1][2] == hs: runs[-1][1] = b
            else: runs.append([a, b, hs])
        for a, b, hs in runs:
            x = u0
            for p, q in hs:
                if p > x + .01: X.box(m, x, p, a, b, -t, 0)
                x = max(x, q)
            if u1 > x + .01: X.box(m, x, u1, a, b, -t, 0)
    def ashlar(X, u0, u1, z0, z1, avoid=(), share=.4, d=0.0, tones=None):
        """Rock-faced blocks standing a little proud of their neighbours, here and there, in two shades of the stone."""
        z = z0 + .04; rnd = seed(X, u0, z0, d)
        while z + .2 < z1:
            h = rnd.choice((.2, .27, .34)); x = u0 + rnd.random() * .4
            if z + h > z1: break
            while True:
                l = rnd.uniform(.32, .78)
                if x + l > u1: break
                if rnd.random() < share and not any(x < q[1] + .03 and x + l > q[0] - .03 and z < q[3] + .03 and z + h > q[2] - .03 for q in avoid):
                    X.box(rnd.choice(tones or (pale, deep)), x, x + l, z, z + h, d - .05, d + rnd.choice((.02, .035)))
                x += l + .03
            z += h + .03
    def rustic(X, u0, u1, z0, z1, d, share=.9):
        """A pier's own courses, each one or two big rock-faced blocks."""
        rnd = seed(X, u0, z0, d); n = max(1, round((z1 - z0) / .34)); h = (z1 - z0) / n
        for i in range(n):
            x = u0 + (u1 - u0) * rnd.choice((.36, .5, .64, 1, 1)); z = z0 + i * h
            for a, b in ((u0, x), (x, u1)):
                if b - a > .05 and rnd.random() < share: X.box(rnd.choice((wall, pale, deep)), a + .015, b - .015, z + .015, z + h - .015, d - .05, d + rnd.choice((.03, .045, .06)))
    carved, sunk = k.c('#b3966a'), k.c('#bb9f74')
    def arms(X, z, h, d, charged=True):
        """The college's arms as it bore them from 1878 to 1964, a chevron between three slipped trefoils on a double-scooped shield h high with its
        point at z, standing d off its panel; or that shield left plain."""
        hw = .42 * h; half = [(1, .965), (1.01, .63), (.92, .36), (.63, .16), (.3, .05), (0, 0)]; scoop = [(0, 1), (.2, .96), (.55, .925), (.85, .935)]
        at = lambda q, e=1: [(e * x * hw, z + y * h) for x, y in q]; shield = Polygon(at(scoop + half) + at(half[-2::-1] + scoop[:0:-1], -1)); X.relief(dress, shield, d, -.02)
        if not charged: return
        chev = Polygon(at([(0, .77), (1.1, .165), (1.1, -.09), (0, .515)]) + at([(1.1, -.09), (1.1, .165)], -1)).intersection(shield.buffer(-.02 * h, join_style='mitre')); X.relief(carved, chev, d + .03, d - .02)
        for u, v in ((-.53, .745), (.53, .745), (0, .26)):
            x, y = u * hw, z + v * h; t = .056 * h; leaf = unary_union([Point(x, y + 1.15 * t).buffer(t, 2), Point(x - 1.12 * t, y - .2 * t).buffer(t, 2), Point(x + 1.12 * t, y - .2 * t).buffer(t, 2), Polygon([(x - .3 * t, y), (x + .3 * t, y), (x + .55 * t, y - 2.5 * t), (x + .05 * t, y - 2.5 * t)])])
            X.relief(carved, leaf.simplify(.0015), d + .03, d - .02)
    def window(X, u, z0, z1, hw, lights, f=.19, hood=False, cill=.2):
        """Casements with leaded panes, set back in a flat stone surround. Its hole in the wall is `hole`'s."""
        Y = k.at(X, u); Y.relief(dress, rect(-hw - f, z0 - cill, hw + f, z1 + f).difference(rect(-hw - .06, z0 - .05, hw + .06, z1 + .06)), .05, -.29); Y.relief(dress, rect(-hw - .06, z0 - .05, hw + .06, z1 + .06).difference(rect(-hw, z0, hw, z1)), -.045, -.29); Y.box(k.gl, -hw, hw, z0, z1, -.28, -.16)
        n = 2 * hw / lights
        for i in range(1, lights): x = -hw + n * i; Y.box(dress, x - .06, x + .06, z0, z1, -.2, -.045)
        for i in range(lights):
            for q in ((1, 2) if n > .4 else (1.5,)): x = -hw + n * (i + q / 3); Y.box(k.iron, x - .011, x + .011, z0, z1, -.18, -.14)
        m = max(2, round((z1 - z0) / .32))
        for j in range(1, m): z = z0 + (z1 - z0) * j / m; Y.box(k.iron, -hw, hw, z - .012, z + .012, -.18, -.135)
        if hood:
            t = z1 + f; Y.box(dress, -hw - f - .05, hw + f + .05, t, t + .08, -.1, .13)
            for e in (-1, 1): a, b = sorted((e * (hw + f - .02), e * (hw + f + .05))); Y.box(dress, a, b, t - .2, t, -.1, .13); a, b = sorted((e * (hw + f + .05), e * (hw + f + .14))); Y.box(dress, a, b, t - .2, t - .13, -.1, .13)
    def hole(u, z0, z1, hw, f=.19, cill=.2): return (u - hw - f, u + hw + f, z0 - cill, z1 + f)
    HW = {2: .6, 3: .91}
    def setoff(X, u, h, z, d0, d1, tall):
        """A buttress's sloped head, pink stone, where it steps in from d0 to d1."""
        Y = k.at(X, u).moved(turn=90); Y.relief(pink, Polygon([(-.1, z), (d0 + .06, z), (d0 + .06, z + .08), (d1 + .01, z + tall), (-.1, z + tall)]), h + .04, -h - .04)
    def cornice(X, u0, u1):
        """Fascia, dentils and crown under a half-round gutter."""
        along(dress, X, u0, u1, [(-.1, 52.98), (.07, 52.98), (.07, 53.36), (.19, 53.37), (.23, 53.42), (.23, 53.46), (.255, 53.53), (.31, 53.57), (.31, 53.63), (.25, 53.65), (.25, 53.72), (-.1, 53.72)])
        n = max(1, round((u1 - u0) / .2447)); p = (u1 - u0) / n; X.box(shade, u0, u1, 53.2, 53.37, 0, .085); k.row(X, [u0 + (i + .5) * p for i in range(n)], lambda Y: Y.moved(turn=90).relief(dress, Polygon([(0, 53.1), (.09, 53.1), (.19, 53.17), (.19, 53.39), (0, 53.39)]), .068, -.068))
    def gutter(m, X, u0, u1): along(m, X, u0, u1, [(.24, 53.74), (.38, 53.74), (.43, 53.8), (.43, 53.88), (.24, 53.88)])
    def downpipe(m, X, u, z0, head=pipe):
        Y = k.at(X, u); Y.box(m, -.05, .05, z0, 52.3, .05, .15); Y.box(head, -.05, .05, 52.95, 53.78, .2, .3)
        loft(head, [[Y.P(r * math.sin(t), z, .18 + r * math.cos(t)) for t in (np.arange(8) + .5) * math.pi / 4] for r, z in ((.06, 52.24), (.09, 52.36), (.08, 52.42), (.13, 52.58), (.14, 52.66), (.17, 52.7), (.17, 52.88), (.2, 52.96))])
        for z in np.arange(z0 + 1.6, 52, 1.8): Y.box(m, -.07, .07, z, z + .09, .03, .17)
    def vent(X, u, z): k.at(X, u).box(k.dark, -.13, .13, z, z + .13, -.05, .02)

    # ---- the long block: a core, and its four skins of stone
    F.block(wall, (BW + .3, BE - .3, FIRST + .3, A1 - .3), GROUND, 53.84)
    if new: F.block(wall, (BW + .3, BE - .3, A0 + .3, FIRST + .32), GROUND, 53.84)
    eh = [hole(a, *ROWS[2], HW[n]) for a, n in etop] + [hole(a, *ROWS[1], HW[n]) for a, n in emid] + [(a - .5, a + .42, 46.7, 49.24) for a in EDOOR]
    low = [(a, n) for a, n in etop if a not in (35.12, 54.88)]; eh += [hole(a, *ROWS[0], HW[n]) for a, n in low]
    ndoor = [(33.98, 35.15), (53.97, 55.14)]; eh += [hole(x, 44.0, 45.15, .18) for x, _ in ndoor] + [(y - .55, y + .55, FLOOR, 45.35) for _, y in ndoor]
    lo, hi_ = (A0 if new else FIRST + .3), A1 - .3                                                    # a smooth end's own stones turn the corner
    for a, b in parts:                                                                              # the cloister's own back wall is smooth
        a, b = max(a, lo), min(b, hi_)
        hs = [h for h in eh if a < h[0] < b]
        if a < FIRST: skin(wall, E, a, b, GROUND, 53.84, hs)
        else: skin(inner, E, a, b, GROUND, 46.4, hs); skin(wall, E, a, b, 46.4, 53.84, hs)
    for a, b in zip(eb, eb[1:]): ashlar(E, a + .36, b - .36, TERRACE + .2, 52.85, eh + [(x - .15, x + .15, 49.5, 49.7) for x, _ in etop])
    if new: ashlar(E, A0 + .7, 24.4, 43.1, TERRACE, eh)
    for a, n in etop: window(E, a, *ROWS[2], HW[n], n)
    for a, n in emid: window(E, a, *ROWS[1], HW[n], n)
    for a, n in low: window(E, a, *ROWS[0], HW[n], n)
    for a, n in etop:
        if a not in (35.12, 54.88): vent(E, a, 49.55)
    for a in EDOOR:                                                                                 # the terrace's doors, deep in a splayed reveal
        X = k.at(E, a); X.relief(dress, rect(-.5, 46.7, .42, 49.24).difference(rect(-.3, 46, .24, 49.05)), .05, -.29); X.box(k.dark, -.3, .24, 46.7, 49.05, -.29, -.24)
    for a in (35.1, 54.85): X = k.at(E, a); X.box(pipe, -.04, .04, 48.7, 48.78, -.05, .32); X.prism(pipe, [(-.1, .2), (.1, .2), (.1, .4), (-.1, .4)], 48.45, 48.72, .6)
    for a in eb:
        out = a < FIRST; h, z0 = .33, GROUND if out else 46.2; X = k.at(E, a); s0, s1 = (-h - (.05 if out else 0), h + (.02 if a == EB[-1] else 0))
        X.box(wall, s0, s1, z0, 49.94, -.1, .36); X.box(wall, s0, s1, 49.94, 53.0, -.1, .2); setoff(X, 0, h, 49.9, .36, .2, .42)
        rustic(X, -h, h, 50.35, 52.9, .2); rustic(X, -h, h, 43.05 if out else 46.85, 49.88, .36)
    if new: X = k.at(E, EB[0]); X.box(dress, -.4, .4, 42.77, 43.0, -.1, .44); E.box(dress, A0 + .7, 24.5, 42.77, 43.0, -.1, .07)
    for a, b in zip(eb, eb[1:]): along(dress, E, a + .33, b - .33, ROLL)
    short = lambda a, b: (a + .03 * (a == FIRST and not new), b - .03 * (b == A1))                       # a smooth end's wall covers the cornice's end
    for a, b in parts: cornice(E, *short(a, b)); gutter(pipe if a < FIRST else green, E, a, b)
    for u in EPIPE: downpipe(green if u < 50 else pipe, E, u, TERRACE)

    # ---- the cloister: ten four-centred arches between buttresses, its parapet raised over each entrance round a shield
    C = F.wall(-2.95, 0, 'E'); N0, SP, CR = 24.5, 45.43, 45.93
    def four(u, hw, sp, cr, lo):
        q = [(1, 0), (.9, .21), (.74, .44), (.55, .66), (.35, .84), (.17, .95), (0, 1)]; h = cr - sp
        return Polygon([(u - hw, lo), (u + hw, lo)] + [(u + x * hw, sp + y * h) for x, y in q] + [(u - x * hw, sp + y * h) for x, y in q[-2::-1]])
    F.block(blue, (BE - .2, -2.98, N0 + .12, A1 - .03), GROUND, FLOOR); cb = [24.88] + list(EB[2:]); hi = ((32.5, 37.45, 34.98), (53.0, 57.7, 55.37))
    for i, m in enumerate(EARCH):
        u0, u1 = cb[i], cb[i + 1]; X = k.at(C, m); o = four(0, 1.55, 45.62, 46.27, 0)
        C.relief(wall, rect(u0 + .5, FLOOR, u1 - .5, 46.4).difference(four(m, 1.5, 45.62, 46.22, 0)), -.1, -.45)
        X.relief(dress, four(0, 1.55, 45.62, 46.27, FLOOR - .05).difference(four(0, 1.215, SP, CR, 0)), -.02, -.5)
        for c, e in ((u0, 1), (u1, -1)):                                                            # the pier's steps back from its buttress: one, or two by the wider arches
            room = abs(m - c) - 1.57
            for x0, x1, d in ((.3, min(.52, room), 0), (.52, min(.65, room), -.05)):
                if x1 > x0 + .05: a, b = sorted((c + e * x0, c + e * x1)); C.box(wall, a, b, 43.1, 46.4, -.45, d); C.box(dress, a, b, 42.85, 43.1, -.4, d + .05); rustic(C, a + .07 * (e > 0 and x0 < .4), b - .07 * (e < 0 and x0 < .4), 43.1, 46.3, d, .85)
        for e in (-1, 1): X.box(dress, e * 1.23 - .055, e * 1.23 + .055, 46.03, 46.14, -.2, -.075)
        along(dress, C, u0 + .5, u1 - .5, [(-.12, 46.3), (-.04, 46.3), (.06, 46.38), (.06, 46.47), (-.12, 46.47)])
    C.box(wall, N0, A1, 46.4, 47.52, -.4, 0); along(dress, C, N0 - .06, A1, [(-.1, 46.67), (.04, 46.67), (.04, 46.79), (.06, 46.8), (.12, 46.85), (.12, 46.9), (.06, 46.95), (-.1, 46.95)]); ashlar(C, N0 + .1, A1 - .1, 46.48, 46.68, share=.6); ashlar(C, N0 + .1, A1 - .1, 46.97, 47.5, [(a - .1, b + .1, 0, 99) for a, b, _ in hi], share=.65)
    lo = N0 - .06; cope = lambda a, b, z: along(dress, C, a, b, [(-.46, z), (.03, z), (.1, z + .06), (.1, z + .11), (.04, z + .16), (-.46, z + .16)])
    for a, b, m in hi:
        cope(lo, a, 47.52); lo = b; C.box(wall, a, b, 47.5, 47.75, -.4, .0); cope(a - .08, m - .43, 47.75); cope(m + .43, b + .08, 47.75)
        for s in (a + .32, b - .32): C.box(wall, s - .32, s + .32, 46.95, 47.75, -.1, .07)
        C.box(dress, a + .64, b - .64, 46.95, 47.04, -.1, .06); ashlar(C, a + .7, m - .5, 47.06, 47.74, share=.75); ashlar(C, m + .5, b - .7, 47.06, 47.74, share=.75)
        X = k.at(C, m); X.box(dress, -.45, .45, 46.95, 47.09, -.42, .19); X.relief(dress, rect(-.43, 47.09, .43, 47.9).difference(rect(-.31, 47.2, .31, 47.72)), .15, -.42); X.box(sunk, -.31, .31, 47.2, 47.72, -.1, .02); arms(X, 47.225, .47, .09)
        for e in (-1, 1): a1, b1 = sorted((e * .43, e * .585)); X.box(dress, a1, b1, 46.95, 47.75, -.2, .07); X.box(dress, a1, b1 + .01 * e if e > 0 else b1, 46.95, 47.09, -.2, .1)
        along(dress, C, m - .5, m + .5, [(-.48, 47.84), (.18, 47.84), (.2, 47.9), (.26, 47.94), (.26, 47.99), (.3, 48.0), (.3, 48.06), (.2, 48.09), (-.48, 48.09)])
    cope(lo, A1, 47.52)
    for i, a in enumerate(cb):
        X = k.at(C, a); h, e = .37, (.04 if i == len(cb) - 1 else 0); X.box(wall, -h, h - e, 43.1, 46.24, -.45, .58); X.box(blue, -h - .06, h + .06 - 2 * e, GROUND, 42.84, -.4, .68); X.box(dress, -h - .06, h + .06 - 2 * e, 42.84, 43.02, -.4, .67)
        Y = X.moved(turn=90); Y.relief(pink, Polygon([(-.05, 46.2), (.63, 46.2), (.63, 46.28), (.1, 46.72), (-.05, 46.72)]), h + .03 - e, -h - .03); rustic(X, -h, h - e, 43.05, 46.18, .58)
    F.block(lead, (BE - .1, -3.3, N0 + .3, A1 - .02), 46.55, TERRACE); F.block(cream, (BE - .1, -3.3, N0 + .3, A1 - .02), 46.35, 46.56)
    S = F.wall(-4.7, N0, 'S'); q = four(0, 1.05, 45.2, 45.75, 0); S.relief(wall, rect(-1.77, FLOOR - .1, 1.35, 47.52).difference(q), 0, -.4); S.relief(dress, four(0, 1.05, 45.2, 45.75, FLOOR).difference(four(0, .85, 45.1, 45.55, 0)), .05, -.45); S.box(wall, -1.77, 1.35, GROUND, FLOOR - .1, -.4, 0)   # the south end, behind its iron grille
    S.box(dress, -1.77, 1.4, 47.52, 47.68, -.46, .08); S.box(dress, -1.77, 1.4, 46.78, 46.94, -.1, .1)
    for i in range(8): x = -.74 + i * .211; k.at(S, x).box(k.iron, -.015, .015, FLOOR, 45.12 + .4 * (1 - abs(x) / .85), -.24, -.2)
    for z in (43.1, 43.8, 44.5, 45.1): S.box(k.iron, -.85, .85, z, z + .035, -.25, -.19)
    for a in (cb[2], cb[3], cb[7], cb[8]):                                                              # arches across the walk, either side of each entrance
        X = F.wall(-4.9, a, 'S'); X.relief(inner, rect(-1.6, FLOOR, 1.58, 46.4).difference(four(0, 1.12, 45.2, 45.75, 0)), .2, -.2)
    for (x, y), m in zip(ndoor, (35.07, 55.11)):
        window(E, x, 44.0, 45.15, .18, 1); X = k.at(E, y); X.relief(inner, rect(-.55, FLOOR - .05, .55, 45.35).difference(rect(-.43, 42, .43, 45.2)), .05, -.29); X.box(oak, -.43, .43, FLOOR, 45.2, -.29, -.2)
        X.box(k.gl, -.33, .33, 44.3, 45.05, -.22, -.17); X = k.at(C, m); X.box(pipe, -.015, .015, 45.75, 46.36, -1.5, -1.47); X.prism(k.p('#ffc870', LIT), [(-.08, -1.57), (.08, -1.57), (.08, -1.4), (-.08, -1.4)], 45.5, 45.75, 1.3)
        X.box(blue, -1.96, 1.96, GROUND, 42.13, -.3, 1.71)                                             # the map's ground lies lower than the surveyed path
        for j in range(4): X.box(step, -2.0 + .24 * j, 2.0 - .24 * j, 42.12, 42.3 + .165 * j, -.3, 1.75 - .33 * j)

    # ---- the west front, with its strings and its buttresses in three stages
    bay = [(w(b), w(a), 0, 99) for a, b in BAYS]; wh = [hole(w(a), *z, HW[n]) for a, n in wwin for z in ROWS]
    for a, b in parts: a, b = max(a, lo), min(b, hi_); skin(wall, W, -b, -a, GROUND, 53.84, [h for h in wh if -b < h[0] < -a])
    for a, b in zip(wb, wb[1:]): ashlar(W, -b + .31, -a - .31, 43.0, 52.85, wh + bay + [(w(x) - .15, w(x) + .15, z, z + .15) for x, _ in wwin for z in (45.95, 49.6)])
    for a, n in wwin:
        for j, z in enumerate(ROWS): window(W, w(a), *z, HW[n], n)
        for z in (45.95, 49.6): vent(W, w(a), z)
    for a in wb:
        h = .28; X = k.at(W, w(a)); X.box(wall, -h, h, GROUND, 46.86, -.1, .4); X.box(wall, -h, h, 46.86, 50.2, -.1, .25); X.box(wall, -h, h, 50.2, 53.0, -.1, .13); setoff(X, 0, h, 46.84, .4, .25, .5); setoff(X, 0, h, 50.18, .25, .13, .4); X.box(dress, -h - .05, h + .05 - (.06 if a < FIRST else 0), 42.5, 42.95, -.1, .47)
        for z0, z1, d in ((43, 46.8, .4), (47.4, 50.15, .25), (50.6, 52.9, .13)): rustic(X, -h, h, z0, z1, d, .75)
    runs = ((A0, FIRST),) * new + ((FIRST, BAYS[0][0]), (BAYS[0][1], BAYS[1][0]), (BAYS[1][1], A1))
    for a, b in runs:
        W.box(dress, -b, -a, 42.5, 42.95, -.1, .07); a2, b2 = short(a, b); cornice(W, -b2, -a2); stops = [a] + [x for x in wb if a < x < b] + [b]
        for p, q in zip(stops, stops[1:]):
            if q - p > .5: W.box(dress, -q + .2, -p - .2, 50.38, 50.53, -.1, .09); along(dress, W, -q + .2, -p - .2, ROLL)
        gutter(pipe if a < FIRST else green, W, -b, -a)
    if new: downpipe(k.c('#8b8d85'), W, -24.46, GROUND)
    for a0, a1 in BAYS:                                                                                  # each stair bay
        c, h, B, R = (a0 + a1) / 2, (a1 - a0) / 2, -21.1, -18.55; X = F.wall(B, c, 'W')
        F.block(wall, (B + .02, R, a0, a1), GROUND, 54.3); F.block(wall, (R - .1, BW - .1, a0 + .58, a1 - .58), GROUND, 53.84)
        k.gabled(slate, (B + .3, -13.6, a0 + .3, a1 - .3), 54.25, 57.3, 'b', 0); F.block(green, (B + .4, -14.1, c - .09, c + .09), 57.22, 57.34)
        G = Polygon([(-h, 54.0), (h, 54.0), (2.6, 54.3), (0, 57.4), (-2.6, 54.3)]); slit = rect(-.11, 54.75, .11, 55.82); X.relief(wall, G.difference(slit), 0, -.42); X.box(k.dark, -.11, .11, 54.75, 55.82, -.4, -.2)
        for j in range(6): X.box(dress, -.11, .11, 54.83 + .17 * j, 54.89 + .17 * j, -.22, -.03)
        X.box(dress, -.13, .13, 54.5, 54.75, -.1, .05)
        rake = [(-3.46, 54.08), (-3.46, 54.3), (-3.2, 54.36), (-3.2, 54.5), (-2.92, 54.52), (0, 57.85)]; X.relief(dress, Polygon(rake + [(-x, z) for x, z in rake[-2::-1]] + [(2.68, 54.08), (0, 57.28), (-2.68, 54.08)]), .1, -.5)
        for side, a in (('S', a0), ('N', a1)):
            e = -1 if side == 'S' else 1; Y = F.wall((B + R) / 2, a, side); l = (R - B) / 2; Y.box(wall, -l + .02, l, 54.2, 54.42, -.4, 0); Y.box(dress, -l + .1, l + .05, 54.38, 54.52, -.46, .08); ashlar(Y, -l + .1, l - .05, 43, 54.2, share=.65); Y.box(dress, -l - .05, l + .05, 42.5, 42.95, -.1, .06)
            # behind it a set-back return, under the eaves, with the stair's windows
            V = F.wall((R + BW) / 2, a - e * .28, side); l = (BW - R) / 2; hs = [hole(0, *z, .6, .13) for z in ROWS]; skin(wall, V, -l, l, GROUND, 53.84, hs)
            for z in ROWS: window(V, 0, *z, .6, 2, .13); V.box(dress, -l, l, z[0] - .2, z[0] - .02, -.1, .075); V.box(dress, -l, l, z[1] + .02, z[1] + .15, -.1, .065)
            cornice(V, -l, l); gutter(green, V, -l, l); V.box(dress, -l, l, 42.5, 42.95, -.1, .07)
            s = F.wall((R - 13.2) / 2, a - e * .28, side); z0 = 53.9; along(slate, V, -l - .1, l + .2, [(.36, z0), (.36, z0 + .07), (-.5, z0 + .77), (-.5, z0)])
            # the copper valley up to the main ridge's slope
            p, q = np.array([-17.28, a + e * .05 - e * .0, 53.95]), np.array([-14.16, c, 57.34]); t = np.array([0, .13 * e, 0]); s0 = np.array([.13, 0, 0]); up = np.array([0, 0, .07])
            r = [x - s0 * 1 for x in (p, q)] + [x + s0 * 1 for x in (q, p)]; loft(green, [[k.P(*(v - up)) for v in r], [k.P(*(v + up)) for v in r]])
        ashlar(X, -h + .1, h - .1, 43, 53.28, [(-2.5, 2.5, 0, 54)]); X.box(dress, -h - .05, h + .05, 42.5, 42.95, -.1, .06)
        for z in (53.3, 54.2, 55.0, 55.8): j = (57.1 - z - .85) * .93; ashlar(X, -min(j, 2.9), min(j, 2.9), z, z + .85, [(-.2, .2, 54.4, 56)])
        # its canted oriel, through all three storeys
        def ring(g, c=c): n = .75 / .96; s = math.hypot(.75, .96); y = g * (s - .75) / .96; return [(B + .1, c + 2.2 + g * s / .75 + .1 / n), (-21.85 - g, c + 1.24 + y), (-21.85 - g, c - 1.24 - y), (B + .1, c - 2.2 - g * s / .75 - .1 / n)]
        F.plan(wall, ring(-.28), GROUND, 52.5); O = F.wall(-21.85, c, 'W')
        fac = [(O, 1.24, .71, 3, .2)] + [(F.wall(-21.475, c + e * 1.72, 270 + e * 38), .61, .23, 1, .2) for e in (-1, 1)]; oz = ((44.3, 45.3), (48.2, 49.1), (51.2, 52.1))
        for V, l, hw, n, f in fac:
            hs = [hole(0, *z, hw, f) for z in oz]; skin(wall, V, -l, l, GROUND, 52.52, hs, .27); ashlar(V, -l + .05, l - .05, 43, 52.4, [(q[0] - .14, q[1] + .14, q[2], q[3] + .12) for q in hs] + [(-l, l, 50.2, 50.5), (-.5, .5, 46.4, 47.5)] + [(-.15, .15, z, z + .15) for z in (45.95, 49.6)], share=.25)
            for z in oz: window(V, 0, *z, hw, n, f, hood=True)
            for z in (45.95, 49.6): vent(V, 0, z)
        O.relief(dress, rect(-.43, 46.5, .43, 47.38).difference(rect(-.305, 46.6, .305, 47.28)), .07, -.1); O.box(sunk, -.305, .305, 46.6, 47.28, -.1, -.04); arms(O, 46.66, .55, .03, False)
        for z0, z1, g in ((42.5, 42.95, .06), (50.27, 50.42, .1)): F.plan(dress, ring(g), z0, z1)
        rim = lambda g, z: [k.P(b, a, z) for b, a in ring(g)][::-1]
        loft(dress, [rim(.03, 52.5), rim(.17, 52.62), rim(.17, 52.84), rim(.09, 52.86), rim(.09, 53.06)]); F.extrude(dress, Polygon(ring(.12)).difference(Polygon(ring(-.22)).buffer(0)), 53.06, 53.18)

    # ---- the ends: coursed stone without buttresses, the north one blank but for its gable's window
    for side, a in (('S', south), ('N', A1)):
        X = F.wall(BR, a, side); e = 1 if side == 'S' else -1; l, r = (BW - BR, BE - BR) if side == 'S' else (BR - BE, BR - BW); rows = ROWS if side == 'S' and new else (); hs = [hole(0, *z, .52, .17) for z in rows]; rough = bool(rows); skin(ends, X, l + .3 * rough, r - .3 * rough, GROUND, 53.84, hs)
        for z in rows: window(X, 0, *z, .52, 2, .17)
        if rough: ashlar(X, l + .35, r - .35, 43, 53.7, hs, .2, tones=(k.c('#a08c6d'), k.c('#978365')))
        else:                                                                                       # big smooth blocks in courses, a few of them paler
            rnd = random.Random(side)
            for j in range(33):
                for i in range(13):
                    x = l + .1 + .8 * i + .4 * (j % 2); z = 42.6 + .34 * j
                    if x + .78 < r - .1 and rnd.random() < .16: X.box(rnd.choice((k.c('#a59273'), k.c('#968264'))), x, x + .78, z, z + .32, -.05, .018)
        sl = (RIDGE - EAVE) / 5.56; top = lambda x: RIDGE - .06 - abs(x) * sl; att = rect(-.24, 57.4, .24, 58.75)
        X.relief(ends, Polygon([(l, 53.84), (r, 53.84), (r, top(r)), (0, top(0)), (l, top(l))]).difference(rect(-.35, 57.28, .35, 58.86)), 0, -.3); X.relief(dress if rough else ends, rect(-.35, 57.28, .35, 58.86).difference(att), .05 if rough else .02, -.29); X.box(k.gl, -.24, .24, 57.4, 58.75, -.29, -.15)
        for x in (l, r) if rough else (): s = 1 if x > 0 else -1; X.box(pink, min(x, x - s * .55), max(x, x - s * .55), 53.0, 53.72, -.1, .05)
        if rough: X.box(dress, l, r, 42.5, 42.95, -.1, .06)
        v = [(x, top(x) + .1) for x in (BW - BR - OUT - .02, 0, BE - BR + OUT + .02)]; v = v if side == 'S' else [(-x, z) for x, z in v[::-1]]; X.relief(edge, Polygon(v + [(x, z - .2) for x, z in v[::-1]]), .09, -.1)

    # ---- the roof, its added end in darker slates, and six chimneys no two pairs alike
    R0 = F.wall(BR, 0, 'E'); he, hw = BE + OUT - BR, BR - BW + OUT; slates = [(-hw, EAVE), (0, RIDGE), (he, EAVE), (he - .2, EAVE), (0, RIDGE - .24), (-hw + .2, EAVE)]
    if new: along(old, R0, A0 - .03, FIRST, slates)
    along(slate, R0, FIRST, A1 + .03, slates)
    for a, b in parts: along(green, R0, a, b, [(-.14, RIDGE - .12), (.14, RIDGE - .12), (.05, RIDGE + .08), (-.05, RIDGE + .08)])
    def chimney(b0, b1, a0, a1, face, lowa, out, sooty=False, top=62.05, sides=('S', 'N')):
        """A stack b0..b1 by a0..a1; `sides` are those that meet the slates. Below its shoulder it is wider, lowa = (south, north) and `out` down the slope it faces (face 1 east, -1 west)."""
        st, cap = (soot if sooty else wall), (k.c('#57534c') if sooty else cream); q = (b0, b1, a0, a1); lb = (b0, b1 + out) if face > 0 else (b0 - out, b1); lq = (*lb, a0 - lowa[0], a1 + lowa[1])
        if sooty: F.block(wall, q, 55, 60.3); F.block(st, q, 60.3, 61.3)
        else: F.block(wall, q, 55, 61.3)
        F.block(wall, lq, 54.6, 58.76); F.block(pink, lq, 58.76, 58.86, .05); F.frustum(pink, tuple(x + .05 * s for x, s in zip(lq, (-1, 1, -1, 1))), tuple(x + .02 * s for x, s in zip(q, (-1, 1, -1, 1))), 58.86, 59.2)
        for x in (b0, b1):
            for y in (a0, a1): F.block(pink, (x - .27 if x == b1 else x - .03, x + .03 if x == b1 else x + .27, y - .25 if y == a1 else y - .03, y + .03 if y == a1 else y + .25), 59.1, 59.44)
        def o(g, z, ch=.2): x0, x1, y0, y1 = b0 - g, b1 + g, a0 - g, a1 + g; return [k.P(x, y, z) for x, y in ((x0 + ch, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, y1 - ch), (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch))]
        loft(cap, [o(.02, 61.24, .1), o(.08, 61.3, .12), o(.08, 61.38, .12), o(.05, 61.42, .14), o(.13, 61.56), o(.14, top - .06), o(.07, top, .17)])
        for i in range(3): x = b0 + (b1 - b0) * (i + .5) / 3; F.block(k.dark, (x - .12, x + .12, (a0 + a1) / 2 - .16, (a0 + a1) / 2 + .16), top - .1, top + .035)
        slope = (RIDGE - EAVE) / 5.56; f = lb[1] if face > 0 else lb[0]; zf = RIDGE - abs(f - BR) * slope; F.block(green, (min(f, f + .07 * face) - .02, max(f, f + .07 * face) + .02, lq[2] - .07, lq[3] + .07), zf - .25, zf + .1)
        for y, side in ((lq[2], 'S'), (lq[3], 'N')):
            if side not in sides: continue
            X = F.wall(0, y, side); g = 1 if side == 'S' else -1; i = b0 if face > 0 else b1; zi = RIDGE - abs(i - BR) * slope; X.relief(green, Polygon([(g * f, zf - .2), (g * i, zi - .2), (g * i, zi + .12), (g * f, zf + .12)]), .05, -.05)
        fw = F.wall(f, (lq[2] + lq[3]) / 2, 'E' if face > 0 else 'W'); hw = (lq[3] - lq[2]) / 2; ashlar(fw, -hw + .04, hw - .04, zf + .1, 58.75, share=.6); s = F.wall(b1 if face > 0 else b0, (a0 + a1) / 2, 'E' if face > 0 else 'W'); hw = (a1 - a0) / 2
        if not sooty: ashlar(s, -hw + .03, hw - .03, 59.5, 61.2, share=.6)
        for y, side in ((a0, 'S'), (a1, 'N')): ashlar(F.wall((b0 + b1) / 2, y, side), -(b1 - b0) / 2 + .03, (b1 - b0) / 2 - .03, 59.5, 61.2, share=.6, tones=(soot, k.c('#5a5145')) if sooty else None)
    first = ('S', 'N') if new else ('N',); chimney(-9.72, -8.6, 24.43, 25.31, 1, (.2, .2), .28, sides=first); chimney(-9.72, -8.6, 44.42, 45.4, 1, (.17, .17), .28); chimney(-9.6, -8.55, 64.02, 64.82, 1, (.2, .2), .3, sooty=True, sides=('S',))
    chimney(-14.68, -13.5, 24.37, 25.34, -1, (.2, .2), .25, sides=first); chimney(-14.68, -13.45, 44.2, 45.42, -1, (.13, .13), .25); chimney(-14.68, -13.5, 63.9, 64.82, -1, (.05, .2), .25, sides=('S',))
    if new: X = F.wall(BR, A1, 'N'); vz = lambda x: RIDGE - .1 - abs(x) * (RIDGE - EAVE) / 5.56; X.relief(wall, Polygon([(-3.32, vz(-3.32)), (-2.22, vz(-2.22)), (-2.22, 58.45), (-3.32, 58.45)]), .26, -.1)        # a flue added later behind the dark stack
    for b, z in ((-8.02, 59.1), (-7.64, 59.7)) if new else ():                                          # and two steel ones up the north wall
        steel = k.c('#b4b8ba'); k.turned(steel, b, 65.33, [(.13, GROUND), (.13, z - .12), (.16, z - .1), (.16, z)], 8); F.block(k.iron, (b - .04, b + .04, 65.0, 65.3), 55.9, 55.96)
    if not new:
        X = F.wall(BR, 24.12, 'S'); rise = lambda x: RIDGE - .1 - abs(x) * (RIDGE - EAVE) / 5.56                          # the two flues' breasts up the first south end, to the slates' edge
        for x0, x1 in ((-9.72 - BR, -8.32 - BR), (-14.93 - BR, -13.5 - BR)): X.relief(ends, Polygon([(x0, GROUND), (x1, GROUND), (x1, rise(x1)), (x0, rise(x0))]), 0, -.5)
    return k.out(name)
