"""The Shrine of Remembrance, Melbourne (Philip Hudson and James Wardrop, 1927-34): the memorial on its terrace in Kings
Domain, hand-built as painted pieces (cities/painted.py) from the classical parts in cities/classical.py.

What it is, from the outside. A square mass of pale Tynong granite, after the Mausoleum at Halicarnassus: four corner pylons
with plain walls between them, a second stage set back above, a garlanded base, and a stepped pyramid sheathed in copper with
a finial on its flat top. North and south, a portico of eight fluted Greek Doric columns under a pediment full of sculpture
stands between the pylons; on the east and west walls a group of statuary stands against each pylon, a winged figure behind
a chariot drawn by lions. The building stands on a podium inside two terraces, the outer one square with rounded corners,
with a broad flight of steps between cheek walls on every side.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 805120: the plan of the terrace, its cheek walls, the
    body with its pylons and porticos, the upper stage and the pyramid's base, all to about 0.1 m; and the heights 49.0 m AHD
    under the pyramid and 60.5 m at the top of the finial. The plan is symmetrical about both axes, and is built so.
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the building's axis (340 degrees): the inner
    terrace, the walks round the upper stages, the pyramid's flat top and the statues' plinths.
  Photographs on Wikimedia Commons: "Shrine of Remembrance, Melbourne 2017-10-28 02" (the north front square on) gave every
    other height; "... 01" (from the north-east) and "East face of Shrine of Remembrance (Close-up)" the sides.
  Wikipedia and the Victorian Heritage Database: eight Doric columns to a portico, the granite, the copper sheeting of 1969.

What is measured and what is read off photographs
  The north photograph's scale at each depth follows from two widths of the survey (the portico and the pylons), and puts the
  portico's floor 29.1 m below the finial and 17.6 m below the pyramid: 31.2 to 31.4 m AHD by the survey's two heights, taken
  as 31.2. The levels in Z are from the same picture, good to about 0.3 m. The terraces' levels are good to about half a metre.
  The ground model (10 m cells) carries the mound smoothly up under the terraces, a metre or so above the real forecourts, so
  the lowest steps stand in the grass.
Simplified: the sculpture is massing (a seated figure with wings and a file of falling ones in the pediment; lions, chariot,
figure and wings on the plinths); the garland, the inscriptions and the metopes' wreaths are left out or drawn as plain bands.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely import union_all
from cities.painted import Paint, DARK
from cities.classical import Frame, ring, gon

LON, LAT, AXIS = 144.97345, -37.83055, 340.0
MID = 1.2                      # the building's middle lies this far along +a from (LON, LAT)
FLOOR = 31.2                   # the portico's floor, m AHD
# heights above FLOOR
Z = dict(abacus=6.0, architrave=6.65, frieze=7.65, cornice=8.1, apex=11.0, string=10.3, pylon=11.25, upper=15.2, garland=17.7,
         roof=25.6, finial=29.2, court=-1.2, terrace=-1.8, wall=-.75, cheek=-.4, ground=-4.6, foot=-9.0)
PORTICO, PYLON, WALL, UPPER, BASE, TOP = 10.7, 13.7, 12.5, 9.65, 7.65, 2.4      # half widths across the front (survey; TOP from the imagery)
FRONT, PYLON_A, PYLON_IN = 18.8, 13.7, 9.3                                      # and half depths: the porticos' fronts, the pylons' outer and inner faces
COLUMNS = [1.36, 4.03, 6.7, 9.15]                                               # the columns' centres either side of the middle (photograph)
TERRACE, STAIR, CHEEK, CHEEK_END = 27.0, 9.0, 10.2, 33.8

GRANITE, PALE, STAIN, SHADE = '#d3ccbc', '#ded8ca', '#cab894', '#b9b1a0'
COPPER, VERDIGRIS, BRONZE, PAVING, DOOR = '#6f6a66', '#87999a', '#33383a', '#8d8882', '#2b2622'


def shrine():
    F = Frame(LON, LAT, AXIS); F.O = F.O + F.A * MID; F._plan = F.wall(0, 0, 'N')
    p = Paint(seen=1.3); g, pale, stain, shade = p(GRANITE), p(PALE), p(STAIN), p(SHADE); z = {k: FLOOR + v for k, v in Z.items()}
    sq = lambda h: (-h, h, -h, h)
    # ---- the terraces: the outer one walled round, open at the four flights; the inner court a few steps higher
    s0 = rect(-18.8, -18.8, 18.8, 18.8); outer = s0.buffer(TERRACE - 18.8, quad_segs=5)
    outer = union_all([outer, rect(-18.9, -27.7, 18.9, 27.7), rect(-27.7, -18.9, 27.7, 18.9)])
    gaps = union_all([rect(-STAIR, -40, STAIR, 40), rect(-40, -STAIR, 40, STAIR)])
    F.extrude(p(PAVING), outer.buffer(-.3), z['foot'], z['terrace'])
    F.extrude(g, outer.difference(outer.buffer(-.55, join_style='mitre')).difference(gaps), z['foot'], z['wall'])
    F.extrude(pale, outer.buffer(.12, join_style='mitre').difference(outer.buffer(-.67, join_style='mitre')).difference(gaps), z['wall'], z['wall'] + .22)
    F.extrude(shade, outer.buffer(.1, join_style='mitre').difference(outer.buffer(-.2)).difference(gaps), z['wall'] - .75, z['wall'] - .62)
    inner = union_all([rect(-15.5, -15.5, 15.5, 15.5).buffer(6.3, quad_segs=4), rect(-17.5, -22.3, 17.5, 22.3), rect(-22.3, -11.5, 22.3, 11.5)])
    F.extrude(p(PAVING), inner.buffer(-.2).difference(rect(-STAIR, 18, STAIR, 40)).difference(rect(-STAIR, -40, STAIR, -18)), z['foot'], z['court'])
    F.extrude(pale, inner.difference(inner.buffer(-.55, join_style='mitre')).difference(gaps), z['foot'], z['court'] + .75)
    for side in 'NESW':
        W = F.wall(0, 0, side); X = {'N': lambda a0, a1, w: (-w, w, a0, a1), 'S': lambda a0, a1, w: (-w, w, -a1, -a0), 'E': lambda a0, a1, w: (a0, a1, -w, w), 'W': lambda a0, a1, w: (-a1, -a0, -w, w)}[side]
        F.steps(pale, *X(27.42, 33.4, STAIR), z['ground'], z['terrace'], 16, side, z['foot'])
        if side in 'NS': F.steps(pale, *X(20.2, 23.2, STAIR), z['terrace'], FLOOR, 11, side, z['foot'])
        else: F.steps(pale, *X(22.12, 23.3, STAIR), z['terrace'], z['court'], 4, side, z['foot'])
        for e in (-1, 1):
            u0, u1 = sorted((e * STAIR, e * CHEEK))
            W.box(g, u0, u1, z['foot'], z['cheek'], 26.6, CHEEK_END); W.box(pale, u0 - .12, u1 + .12, z['cheek'], z['cheek'] + .25, 26.5, CHEEK_END + .12)
            W.box(shade, u0 - .06, u1 + .06, z['cheek'] - .85, z['cheek'] - .7, 26.6, CHEEK_END + .06)
            if side in 'NS':                                               # the tripod urns on their pedestals at the head of the steps
                c = e * 9.7; W.box(g, c - .8, c + .8, z['foot'], FLOOR + .35, 21.2, 23.6); W.box(pale, c - .9, c + .9, FLOOR + .35, FLOOR + .55, 21.1, 23.7)
                b, a = (-c if side == 'N' else c), (22.4 if side == 'N' else -22.4)
                F.plan(pale, gon(b, a, .5, 8), FLOOR + .55, FLOOR + 1.6, taper=.85, about=(b, a)); F.plan(pale, gon(b, a, .45, 10), FLOOR + 1.6, FLOOR + 1.95, taper=1.5, about=(b, a))
                F.plan(pale, gon(b, a, .7, 10), FLOOR + 1.95, FLOOR + 2.1)
    # ---- the body: walls, pylons, their cornice; the attic over it; the upper stage and the pyramid's base
    cell = lambda e, k: (min(e * PYLON_IN, e * PYLON), max(e * PYLON_IN, e * PYLON), min(k * PYLON_IN, k * PYLON_A), max(k * PYLON_IN, k * PYLON_A))
    body = (-WALL, WALL, -13.0, 13.0)
    F.block(g, body, z['foot'], z['string']); F.block(pale, body, z['string'], z['string'] + .3, .1); F.block(shade, body, z['court'], z['court'] + .5, .12)
    F.block(pale, body, z['frieze'], z['cornice'] - .15, .3); F.block(pale, body, z['cornice'] - .15, z['cornice'], .5)
    for e in (-1, 1):
        for k in (-1, 1):
            q = cell(e, k); F.block(g, q, z['foot'], z['string']); F.block(g, tuple(v - .12 * np.sign(v) for v in q), z['string'], z['pylon'] - .25)
            F.block(shade, q, z['string'] - .05, z['string'] + .06, .04); F.block(pale, q, z['pylon'] - .25, z['pylon'], .02)
            F.block(pale, q, z['frieze'], z['cornice'] - .15, .35); F.block(pale, q, z['cornice'] - .15, z['cornice'] + .05, .6); F.block(shade, q, z['court'], z['court'] + .5, .12)
    F.block(g, sq(UPPER), z['string'] - 1, z['upper'] - .3); F.block(pale, sq(UPPER), z['upper'] - .3, z['upper'], .06); F.block(shade, sq(UPPER), z['upper'] - 1.35, z['upper'] - 1.15, .05)
    F.block(g, sq(BASE), z['upper'] - .5, z['garland'] - .3); F.block(pale, sq(BASE), z['garland'] - .3, z['garland'], .16)
    for side, W, half in F.faces(sq(BASE)):                                # the garland: a disc and a swag, ten to a side
        for i in range(10):
            u = -half + (i + .5) * 2 * half / 10; W.relief(pale, Polygon([(u + .27 * math.cos(t), z['garland'] - .85 + .27 * math.sin(t)) for t in np.arange(8) * math.pi / 4]), .12, -.05)
            if i < 9: x = 2 * half / 10; W.relief(pale, Polygon([(u + .25, z['garland'] - .7), (u + x / 2, z['garland'] - 1.05), (u + x - .25, z['garland'] - .7), (u + x - .25, z['garland'] - .55), (u + x / 2, z['garland'] - .85), (u + .25, z['garland'] - .55)]), .09, -.05)
    # triglyphs under the cornice along the east and west walls
    for side in 'EW':
        W = F.wall(WALL if side == 'E' else -WALL, 0, side)
        for i in range(13):
            u = -8.4 + i * 1.4
            for j in (-1, 0, 1): W.box(pale, u + j * .2 - .07, u + j * .2 + .07, z['frieze'] - .95, z['frieze'], -.1, .1)
        W.box(pale, -PYLON_IN, PYLON_IN, z['frieze'] - 1.1, z['frieze'] - .97, -.1, .08)
        W.box(shade, -PYLON_IN, PYLON_IN, z['frieze'] - 4.0, z['frieze'] - 3.94, -.05, .03); W.box(shade, -PYLON_IN, PYLON_IN, z['frieze'] - 2.0, z['frieze'] - 1.94, -.05, .03)
    # ---- the pyramid: twenty-two steps of copper, greened on the sides away from the weather, a cresting and the finial
    n = 22; top = z['roof'] - .25; cu, vg, br = p(COPPER, DARK), p(VERDIGRIS, DARK), p(BRONZE, DARK)
    for i in range(n):
        h = BASE + .12 + (TOP - BASE) * i / (n - 1); z0, z1 = z['garland'] + (top - z['garland']) * i / n, z['garland'] + (top - z['garland']) * (i + 1) / n
        F.block(cu, sq(h), z0 - .02, z1)
        for side, W, half in F.faces(sq(h)):
            if side in 'ES': W.box(vg, -half + .02, half - .02, z0, z1 + .01, -.27, .02)
    F.block(br, sq(TOP + .1), top, z['roof'] - .05)
    for side, W, half in F.faces(sq(TOP)):
        for i in range(9): u = -half + i * half / 4; W.relief(br, Polygon([(u - .17, z['roof'] - .1), (u + .17, z['roof'] - .1), (u + .2, z['roof'] + .2), (u, z['roof'] + .5), (u - .2, z['roof'] + .2)]), .05, -.08)
    for r0, r1, a0, a1 in ((1.0, .35, 0, .7), (.35, .4, .7, 1.4), (.4, 1.0, 1.4, 2.0), (1.0, .8, 2.0, 2.3), (.8, .15, 2.3, 2.7), (.15, .03, 2.7, 3.6)):
        F.plan(br, gon(0, 0, r0, 10), z['roof'] - .05 + a0, z['roof'] - .05 + a1, taper=r1 / r0, about=(0, 0))
    # ---- the porticos
    for side in 'NS':
        W = F.wall(0, 0, side); k = 1 if side == 'N' else -1; fr = FRONT; lo, hi = z['abacus'], z['cornice']
        X = lambda a0, a1, h: (-h, h, *sorted((k * a0, k * a1)))
        F.block(pale, X(12.9, 20.3, 9.95), z['foot'], FLOOR)                                                  # the podium under it
        for c in COLUMNS:
            for e in (-1, 1): F.doric(g, e * c, k * (fr - .62), .52, FLOOR, lo)
        for e in (-1, 1):                                                                                     # the side walls end in piers behind the corner columns
            F.block(g, (min(e * 8.75, e * 9.6), max(e * 8.75, e * 9.6), *sorted((k * 12.9, k * 15.6))), FLOOR, lo)
        F.block(p(DOOR, DARK), X(12.9, 13.15, 8.7), FLOOR, lo - .4)                                           # the wall within, in shadow, with its piers
        for c in (-6.7, -4.0, -1.45, 1.45, 4.0, 6.7): W.box(shade, c - .5, c + .5, FLOOR, lo, 13.0, 13.5)
        E = X(12.9, fr, 9.75); F.block(g, E, lo, z['architrave']); F.block(shade, E, z['architrave'], z['architrave'] + .1, .07); F.block(g, E, z['architrave'] + .1, z['frieze'])
        F.block(pale, E, z['frieze'], z['cornice'] - .25, .3); F.block(pale, E, z['cornice'] - .25, z['cornice'], .65)
        for i in range(15):                                                                                   # triglyphs, two to a bay, and their guttae
            u = -9.45 + i * 1.35
            for j in (-1, 0, 1): W.box(pale, u + j * .2 - .07, u + j * .2 + .07, z['architrave'] + .1, z['frieze'], fr - .1, fr + .1)
            W.box(pale, u - .27, u + .27, z['architrave'] - .12, z['architrave'], fr - .1, fr + .09)
        for sd in 'EW':
            Ws = F.wall(9.75 if sd == 'E' else -9.75, k * 16.3, sd)
            for i in range(4):
                for j in (-1, 0, 1): u = -1.95 + i * 1.3 + j * .2; Ws.box(pale, u - .07, u + .07, z['architrave'] + .1, z['frieze'], -.1, .1)
        # the pediment: a roof behind, the tympanum set back, raking cornices, palmettes, and the sculpture
        ap, ey = z['apex'], z['cornice']; H = 10.4
        W.relief(p('#8f9a96', DARK), Polygon([(-H, ey), (H, ey), (0, ap - .05)]), fr + .1, 12.5); W.relief(shade, Polygon([(-H + 1, ey), (H - 1, ey), (0, ap - .4)]), fr + .14, fr)
        for e in (-1, 1): W.relief(pale, Polygon([(e * H, ey), (e * (H - 1.7), ey), (0, ap - .5), (0, ap), (e * H, ey + .22)]), fr + .68, fr - .3)
        W.relief(pale, Polygon([(-.55, ap - .1), (.55, ap - .1), (.62, ap + .55), (0, ap + 1.25), (-.62, ap + .55)]), fr + .5, fr + .2)
        for e in (-1, 1): W.relief(pale, Polygon([(e * (H - .7), ey + .15), (e * H, ey + .15), (e * (H + .15), ey + 1.0), (e * (H - .35), ey + .6)]), fr + .5, fr + .2)
        figures(W, pale, ey, fr + .1, 1 if side == 'N' else -1)
    # ---- the four groups of statuary, against the pylons on the east and west
    for side in 'EW':
        for a in (-1, 1): W = F.wall(PYLON if side == 'E' else -PYLON, a * 11.5, side); group(W, g, pale, z['court'])
    # ---- iron stains: single blocks of the granite that have rusted to ochre, scattered by a fixed draw over the courses
    rng = np.random.default_rng(1934); course = .42
    for q, z0, z1, cnt in ((sq(UPPER), z['string'] + .4, z['upper'] - 1.4, 26), (sq(BASE), z['upper'], z['garland'] - 1.2, 4), (body, z['string'] - 1.8, z['string'] - .1, 9), (body, z['court'] + .6, z['frieze'] - 2.2, 14)):
        for side, W, half in F.faces(q):
            if q is body and side in 'NS': continue
            for _ in range(cnt // 2):
                w = z0 + course * int(rng.integers(0, max(1, int((z1 - z0) / course)))); ln = rng.uniform(.7, 1.7); lim = min(half, 9.1) - 1.8; u = rng.uniform(-lim, lim); W.box(stain, u, u + ln, w, w + course - .03, -.05, .015)
    return p.models('Shrine of Remembrance')


def figures(W, m, w0, d, turn):
    """The pediment's sculpture as massing: a winged figure enthroned in the middle, the others lower toward each end."""
    lump = lambda u, h, a, out: (W.prism(m, [(u - a, d), (u + a, d), (u + a * .8, d + out), (u - a * .8, d + out)], w0, w0 + h * .68, taper=.72, about=(u, d)), W.prism(m, [(u - .17, d), (u + .17, d), (u + .17, d + out * .7), (u - .17, d + out * .7)], w0 + h * .62, w0 + h, taper=.8, about=(u, d)))
    lump(0, 2.2, .5, .5)
    for e in (-1, 1):
        W.relief(m, Polygon([(e * .25, w0 + 1.35), (e * 1.15, w0 + 1.7), (e * 1.2, w0 + 1.9), (e * .25, w0 + 1.75)]), d + .3, d)
        for c, h, a in ((1.75, 1.5, .5), (3.0, 1.25, .5), (3.75, 1.2, .4), (4.8, .85, .55), (6.0, .6, .6), (7.1, .4, .5)): lump(e * (c + .08 * turn * e), h, a, .42)


def group(W, g, m, w0):
    """One corner group: a plinth, two lions abreast before a chariot, a standing figure on it, a tall winged disc behind."""
    W.box(g, -1.4, 1.4, w0 - 4, w0 + 1.5, -.1, 3.3); W.box(m, -1.5, 1.5, w0 + 1.5, w0 + 1.7, -.1, 3.4); b = w0 + 1.7
    sq = lambda u, d, a, c: [(u - a, d - c), (u + a, d - c), (u + a, d + c), (u - a, d + c)]
    for e in (-1, 1):                                                      # the lions: body, mane and head, forelegs
        W.prism(m, sq(e * .72, 2.0, .36, .95), b + .45, b + 1.15, taper=.85); W.prism(m, sq(e * .72, 2.75, .45, .42), b + .7, b + 1.65, taper=.7); W.prism(m, sq(e * .72, 3.15, .2, .2), b + .95, b + 1.35)
        for k in (-.2, .2): W.box(m, e * .72 + k - .1, e * .72 + k + .1, b, b + .75, 2.6, 2.95); W.box(m, e * .72 + k - .1, e * .72 + k + .1, b, b + .6, 1.1, 1.4)
    W.box(m, -1.0, 1.0, b, b + 1.6, 0, 1.15); W.box(m, -1.1, 1.1, b + 1.6, b + 1.75, 0, 1.25)
    W.prism(m, sq(0, .75, .42, .34), b + 1.75, b + 3.5, taper=.72); W.prism(m, sq(0, .75, .4, .28), b + 3.5, b + 4.1, taper=.7); W.prism(m, sq(0, .75, .17, .17), b + 4.1, b + 4.5)
    for e in (-1, 1): W.prism(m, sq(e * .45, .8, .12, .14), b + 2.9, b + 4.0)
    t = np.linspace(0, math.pi, 11); W.relief(m, Polygon([(1.05 * math.cos(q), b + 3.6 + 1.05 * math.sin(q)) for q in t] + [(-.8, b + 2.4), (.8, b + 2.4)]), .28, -.05)
    W.relief(m, Polygon([(-.45, b + 4.4), (.45, b + 4.4), (.3, b + 5.6), (0, b + 6.1), (-.3, b + 5.6)]), .22, -.05)
