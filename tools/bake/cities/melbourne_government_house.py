"""Government House, Melbourne (William Wardell with J. J. Clark and Peter Kerr, 1871-76): the house, its tower, ballroom and
service ranges in Kings Domain, hand-built as painted pieces (cities/painted.py) from the parts in cities/classical.py.

What it is, from the outside. An Italianate palace in cream stucco under slate, after Osborne House, its wings gathered round a
square belvedere tower. North of the tower is the main block, three storeys to a bracketed cornice and a balustrade with urns,
its first-floor windows pedimented; a porte-cochere stands before its entrance and a loggia of round arches wraps its garden
side. Beyond it is the lower private wing with a colonnaded porch. South-west of the tower runs the ballroom, two storeys high
in one, behind an arcade, ending in a taller-looking pavilion with a porch of its own; behind them a one-storey passage
leads to the kitchens and a long service range round a yard. The tower's shaft is plain to a deep cornice on brackets that carries a
pierced balcony; above it is an open arcaded stage with paired Corinthian columns at the corners.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 818546: the plan of every part to about 0.1 m, and the
    heights 76.5 m AHD at the tower's top, 64.5 at its balcony, 54 at the main roof's ridge and 49.5 at the ballroom's.
  Victorian Heritage Database: the tower is 145 feet (44.2 m), which puts its foot at 32.3 m AHD; Vicmap's 10 m ground model
    has the forecourt at 31.5, and a bluestone plinth makes up the rest.
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the house's axis (306.4 degrees): roofs, chimneys,
    the light well, the garden's balustrade and fountain. It leans tall things to the north-east (the main parapet by 3 m).
  Photographs on Wikimedia Commons: "Government House, Melbourne (8416384610) (2)" (from the forecourt), "GovernmentHouse
    Melbourne1 gobeirne" (the garden front, tower and ballroom from the west), "Government House Melbourne" (the tower, nearly
    level) and "Open day at Government House in Melbourne".

What is measured and what is read off photographs
  The tower's levels are measured on the level photograph between the survey's two heights, to about 0.2 m. The storeys of the
  main block, the loggia and the ballroom are read off the other two by ratio and are good to about half a metre. The
  fronts away from the forecourt (north-east, south-east, the service ranges) appear in no photograph found: their
  windows repeat the known fronts' designs at the same spacing.
Simplified: the ornament of friezes and spandrels, the pierced pattern of the balcony (drawn as panels), lamps and planting.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, DARK, GLASS
from cities.classical import Frame, ring, gon, arch, window

LON, LAT, AXIS = 144.97715, -37.8277, 306.4       # +a north-west, toward the forecourt; +b north-east
FOOT = 26.0                                       # every wall runs down to here, below the lowest ground (28.5 at the service yard)
FLOOR = 32.4
# (b0, b1, a0, a1) of each part (survey), and its levels in m AHD
MAIN = (1.3, 34.1, 2.0, 31.6); PRIVATE = (34.1, 51.4, 2.0, 31.2)
TOWER = (-4.9, 2.8, -3.85, 3.85); BALCONY = (-5.65, 3.55, -4.6, 4.6); BELVEDERE = (-4.2, 2.1, -3.15, 3.15)
BALLROOM = (-39.7, .9, -21.3, -2.5); PAVILION = (-50.2, -39.7, -26.0, 2.0); STAIRS = (-7.3, .9, -28.6, -21.3)
PORCH = (2.7, 9.3, 31.6, 39.7); PRIVATE_PORCH = (33.3, 42.8, 31.4, 34.1); GARDEN_PORCH = (32.3, 43.2, -1.8, 2.0); BALL_PORCH = (-57.5, -50.2, -18.4, -5.4)
LOGGIA = [(-5.3, 1.3, 24.9, 30.9), (-6.6, 1.3, 18.9, 24.9), (-8.3, 1.3, 8.9, 18.9), (-6.7, 1.3, 1.3, 8.9)]
ARCADE, BACK_ARCADE = (-39.7, -4.9, -2.5, 1.3), (-41.4, -7.3, -28.0, -21.3)
PASSAGE, LINK = (.9, 11.4, -25.3, -3.0), (2.8, 9.5, -3.0, 2.0)
KITCHEN, KITCHEN_COURT = (-2.6, 10.1, -53.0, -28.6), (11.4, 19.9, -8.2, 2.0)
SERVICE, SERVICE_ANNEX = (-49.4, 10.6, -61.3, -53.0), (-33.9, -21.9, -65.8, -61.3)
ONE, TWO, THREE = 38.3, 45.2, 48.5                # the foot of the cornice of a one-, two- and three-storey part
CHIMNEYS = [(13.2, 28.0, 54.4), (22.8, 28.0, 54.4), (3.4, 24.2, 54.0), (3.4, 13.8, 54.0), (22.6, 5.6, 54.4), (42.2, 16.8, 51.0), (45.8, 24.4, 50.2), (45.8, 9.4, 50.2),
            (-46.3, -5.8, 50.2), (-46.3, -18.0, 50.2), (5.6, -42.8, 40.0), (-27.0, -57.2, 39.0), (-.6, -57.2, 39.0)]

STUCCO, TRIM, SHADE = '#e8dec4', '#f3ecd9', '#cfc4a8'
SLATE, LEAD, ZINC, BLUESTONE, WINDOW, DOOR = '#5f5860', '#9a9fa3', '#a9b2b8', '#55565a', '#27313b', '#33291f'


def government_house():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.05); s, t, sh, blue, slate, lead, dark = p(STUCCO), p(TRIM), p(SHADE), p(BLUESTONE), p(SLATE), p(LEAD), p(DOOR, DARK); gl = p(WINDOW, GLASS)
    win = lambda W, u, w0, w1, hw, head='hood', d=0.0: window(W, u, w0, w1, hw, t, gl, head, d)
    side = lambda q, k: next((W, h) for sd, W, h in F.faces(q) if sd == k)
    def body(q, top, h=1.0, out=.6, dentil=1.15, skip=(), finial=None, bal=True, bay=3.2):
        """Walls, a bluestone plinth, a cornice whose foot is at `top`, and the balustrade above it."""
        F.block(s, q, FOOT, top); F.block(blue, q, FOOT, FLOOR - .1, .12); F.block(t, q, FLOOR - .1, FLOOR + .35, .1); F.block(sh, q, top - .5, top - .1, .05)
        F.cornice(t, q, top - .05, top + .75, out, dentil, skip)
        if bal: F.balustrade(t, q, top + .75, h, bay=bay, skip=skip, top=finial)
    def arches(W, us, hw, w1, half, w0=FLOOR, top=ONE):
        """Glazed round arches in a one-storey front, between pilasters."""
        for u in us: win(W, u, w0 + .5, w1, hw, 'arch')
        W.box(t, -half, half, w1 - hw - .12, w1 - hw + .1, -.1, .12)
    # ---------------------------------------------------------------- the main block
    G, S1, H1, C2, S2, H2 = FLOOR + 1.0, 39.5, 42.1, 43.9, 44.1, 46.8
    body(MAIN, THREE, finial='urn', out=.75, dentil=1.0); F.block(t, MAIN, C2 - .22, C2, .2); F.block(t, MAIN, ONE + .75, ONE + .95, .12)
    for sd, W, half in F.faces(MAIN):
        n = 7 if sd in 'NS' else 6; us = [-half + 2 * half * (i + .5) / n for i in range(n)]
        if sd == 'W': us = [-(a - 16.8) for a in (28.2, 23.6, 18.8, 14.0, 9.0)]
        for u in us:
            P = W.P(u, 0, 0) - F.O; b = float(P @ F.B)
            win(W, u, S2, H2, .58)
            if sd != 'E': win(W, u, S1, H1, .62, 'pediment')
            if sd == 'N' and b > 10.5 or sd == 'S' and b > 10.5: win(W, u, G, G + 3.0, .65)
    b0, b1, a0, a1 = MAIN; z = THREE + .75
    F.block(lead, MAIN, z - .3, z + .02, -.1)                                          # gutters behind the parapet, then slate in two pitches round the light well
    F.frustum(slate, (b0 + 1.2, b1 - 1.2, a0 + 1.2, a1 - 1.2), (b0 + 6, b1 - 6, a0 + 6, a1 - 6), z, 52.3)
    F.frustum(slate, (b0 + 5.9, b1 - 5.9, a0 + 5.9, a1 - 5.9), (b0 + 10, b1 - 9.5, a0 + 10.5, a1 - 10.5), 52.28, 53.7)
    F.block(p('#2e2c30', DARK), (13.5, 22.5, 13.4, 20.2), 53.5, 53.76); F.block(lead, (12.8, 18.6, 13.9, 19.0), 53.5, 54.0)
    for b, a in ((13, 25.5), (19, 25.5), (25, 25.5), (10, 22.8), (10, 10.5), (13, 8), (19, 8), (25, 8), (27.5, 22.8), (27.5, 10.5)): F.block(p(ZINC), (b - .6, b + .6, a - .6, a + .6), 51.5, 52.95)
    # ---------------------------------------------------------------- the private wing, two storeys
    body(PRIVATE, TWO, finial='ball', skip=('W',)); F.block(t, PRIVATE, ONE + .75, ONE + .95, .12)
    for sd, W, half in F.faces(PRIVATE):
        if sd == 'W': continue
        n = 4 if sd in 'NS' else 7
        for i in range(n):
            u = -half + 2 * half * (i + .5) / n; win(W, u, 40.1, 42.9, .6); b = float((W.P(u, 0, 0) - F.O) @ F.B)
            if sd == 'E' or b > 44: win(W, u, G, G + 3.0, .65)
    b0, b1, a0, a1 = PRIVATE; F.block(lead, PRIVATE, TWO + .45, TWO + .77, -.1)
    F.frustum(slate, (b0 + .4, b1 - 1.2, a0 + 1.2, a1 - 1.2), (b0 + 5.5, b1 - 6, a0 + 9, a1 - 9), TWO + .75, 49.4)
    # ---------------------------------------------------------------- the tower
    F.block(s, TOWER, FOOT, 60.2); F.block(blue, TOWER, FOOT, FLOOR - .1, .12)
    F.block(t, TOWER, ONE + .4, ONE + .75, .18); F.block(t, TOWER, C2 - .22, C2, .2); F.cornice(t, TOWER, THREE - .05, THREE + .75, .75, .8)
    F.block(t, TOWER, THREE + .75, THREE + 1.3, .12); F.block(t, TOWER, 59.4, 60.0, .1)
    for sd, W, half in F.faces(TOWER):
        win(W, 0, 50.9, 53.4, .62)
        for e in (-1, 1): W.box(t, e * 1.05 - .14, e * 1.05 + .14, 50.6, 53.7, -.1, .3)          # its little pilasters and balcony
        W.box(t, -1.45, 1.45, 49.9, 50.65, -.1, .34); W.box(t, -1.6, 1.6, 53.95, 54.2, -.1, .6)
        win(W, 0, S2, H2, .58)
        if sd in 'NW': win(W, 0, S1, H1, .58)
        for i in range(8):                                                                       # the great brackets under the balcony
            u = -half + .25 + i * (2 * half - .5) / 7; W.relief(t, rect(u - .2, 60.2, u + .2, 61.75), lambda q, w: .25 + .72 * np.clip((np.asarray(w) - 60.2) / 1.2, 0, 1) ** 1.5, -.1, .4)
    F.block(s, TOWER, 60.2, 61.75, .06); F.cornice(t, BALCONY, 61.7, 62.9, .5, .55)
    for sd, W, half in F.faces(BALCONY):                                                         # the pierced balcony: panels between piers
        W.box(t, -half, half, 62.9, 63.1, -.32, 0); W.box(t, -half - .06, half + .06, 64.3, 64.5, -.38, .06); n = 9; st = (2 * half - .3) / n
        for i in range(n + 1): u = -half + .15 + i * st; W.box(t, u - .15, u + .15, 63.0, 64.4, -.32, 0)
        for i in range(n):
            u = -half + .15 + (i + .5) * st; W.box(sh, u - st / 2, u + st / 2, 63.1, 64.3, -.2, -.14)
            W.relief(t, Polygon([(u, 64.2), (u - .3, 63.7), (u, 63.2), (u + .3, 63.7)]), -.05, -.25)
    # the open stage: a pedestal, four corner piers with paired columns, an arch on each side, the entablature and parapet
    F.block(s, BELVEDERE, 62.8, 66.2); F.block(t, BELVEDERE, 66.0, 66.3, .15); b0, b1, a0, a1 = BELVEDERE; bm = (b0 + b1) / 2; H = 3.15
    for sd, W, half in F.faces(BELVEDERE):
        W.relief(s, rect(-half + .02, 66.2, half - .02, 72.8).difference(arch(0, 66.0, 71.3, .98, 13)), -.35, -1.15)
        W.relief(t, arch(0, 66.3, 71.62, 1.3, 13).difference(arch(0, 66.0, 71.3, .98, 13)).intersection(rect(-2, 70.2, 2, 72)), -.22, -.5)
        for e in (-1, 1): W.box(t, e * 1.18 - .3, e * 1.18 + .3, 70.05, 70.35, -1.2, -.2); W.box(s, *sorted((e * (half - 1.25), e * (half - .1))), 66.2, 72.8, -.9, -.1)
        W.box(t, -.24, .24, 71.2, 72.8, -.5, -.05)
        for u in (-half + .22, -half + 1.12, half - 1.12, half - .22): c = W.P(u, 0, .12) - F.O; F.corinthian(t, float(c @ F.B), float(c @ F.A), .33, 66.3, 72.75)
        for e in (-1, 1):                                                                        # the entablature breaks forward over each pair
            x = sorted((e * (half - 1.62), e * (half + .5))); W.box(t, *x, 62.9, 66.25, -.2, .42); W.box(t, *x, 72.75, 74.0, -.2, .5); W.box(t, x[0] - .2, x[1] + .2, 74.45, 74.8, -.2, 1.0); W.box(t, *x, 74.8, 76.5, -.4, .42)
    F.block(s, BELVEDERE, 72.75, 74.0, .1); F.block(sh, BELVEDERE, 73.2, 73.3, .14); F.cornice(t, BELVEDERE, 74.0, 74.8, .7, .5)
    F.block(s, BELVEDERE, 74.8, 75.2, .1); F.balustrade(t, tuple(BELVEDERE[i] + (.15 if i % 2 else -.15) for i in range(4)), 75.2, 1.2, bay=9, balusters=.36); F.block(lead, BELVEDERE, 75.1, 75.25, -.3)
    F.plan(t, gon(bm, 0, .09, 6), 75.0, 87.0); W = F.wall(bm, 0, 45); W.box(p('#24346e'), .1, 2.6, 85.2, 86.6, -.03, .03)     # the flagstaff and its flag
    # ---------------------------------------------------------------- the ballroom and its end pavilion
    body(BALLROOM, TWO, finial='urn', skip=('E', 'W')); body(PAVILION, TWO, finial='urn', out=.7); F.block(t, PAVILION, ONE + .75, ONE + 1.0, .15)
    for k in 'NS':
        W, half = side(BALLROOM, k); us = [-half + 2 * half * (i + .5) / 8 for i in range(8)]
        for u in us:
            if not (k == 'N' and u < -half + 6): win(W, u, 40.4, 43.4, .68)
    for sd, W, half in F.faces(PAVILION):
        if sd in 'NS': win(W, 0, 40.4, 43.2, .75, 'pediment'); W.box(t, -1.5, 1.5, 39.6, 40.3, 0, .5); win(W, 0, FLOOR + .8, FLOOR + 3.4, .7)
        if sd == 'W':
            for u in (-11.2, 11.2): win(W, u, 40.4, 43.2, .75, 'pediment'); W.box(t, u - 1.5, u + 1.5, 39.6, 40.3, 0, .5); win(W, u, FLOOR + .8, FLOOR + 3.4, .7)
            for u in (-5.6, -2.8, 0, 2.8, 5.6): win(W, u, 40.6, 43.2, .6)
    b0, b1, a0, a1 = BALLROOM; F.block(lead, BALLROOM, TWO + .45, TWO + .77, -.1); F.block(lead, PAVILION, TWO + .45, TWO + .77, -.1); am = (a0 + a1) / 2
    F.frustum(slate, (b0 - 8, b1 - .6, a0 + 1.0, a1 - 1.0), (b0 - 3, b1 - 2.5, am - 2.4, am + 2.4), TWO + .75, 49.1)
    F.frustum(p(ZINC), (b0 - 3, b1 - 2.5, am - 2.4, am + 2.4), (b0 - 2.8, b1 - 2.7, am - .1, am + .1), 49.05, 49.5)
    F.hip(slate, tuple(PAVILION[i] + (-1.2 if i % 2 else 1.2) for i in range(4)), TWO + .75, 49.3)
    for k in (-1, 1):
        for b in (-33, -24.5, -16, -7.5): F.plan(p(ZINC), gon(b, am + k * 5.2, .45, 8), 46.5, 48.9); F.plan(dark, gon(b, am + k * 5.2, .3, 8), 48.9, 48.95)
    body(STAIRS, TWO - .6); F.block(lead, STAIRS, TWO, TWO + .2, -.4); W, half = side(STAIRS, 'S'); win(W, 0, 40.0, 42.8, .7); win(W, 0, G, G + 2.8, .7)
    # ---------------------------------------------------------------- the one-storey fronts: loggia, arcades, porches, passage
    b0, b1, a0, a1 = ARCADE; W, half = side(ARCADE, 'N')                                          # the ballroom's open arcade
    F.block(blue, ARCADE, FOOT, FLOOR); n = 9; us = [-half + 2 * half * (i + .5) / n for i in range(n)]; f = rect(-half, FLOOR, half, ONE)
    for u in us: f = f.difference(arch(u, FLOOR - 1, FLOOR + 4.7, 1.25, 11))
    W.relief(s, f, 0, -.7); F.block(s, (b0, b1, a0, a1), ONE - .3, ONE); F.block(dark, (b0, b1, a0, a0 + .3), FLOOR, ONE - .3)
    for u in us:
        W.relief(t, arch(u, FLOOR, FLOOR + 4.95, 1.5, 11).difference(arch(u, FLOOR - 1, FLOOR + 4.7, 1.25, 11)).intersection(rect(u - 2, FLOOR + 3.4, u + 2, FLOOR + 6)), .12, -.1)
        W.box(t, u - .18, u + .18, FLOOR + 4.6, FLOOR + 5.2, -.1, .25)
    for u in [-half + 2 * half * i / n for i in range(n + 1)]: W.box(t, u - .32, u + .32, FLOOR, ONE, -.1, .15); W.box(t, u - .5, u + .5, FLOOR + 3.3, FLOOR + 3.5, -.1, .2)
    F.cornice(t, ARCADE, ONE, ONE + .5, .4); F.balustrade(t, ARCADE, ONE + .5, .85, skip=('E', 'S', 'W'), top='ball')
    for q, k in zip(LOGGIA, (3, 1, 3, 2)):                                                         # the loggia, glazed, wrapping the garden front
        F.block(s, q, FOOT, ONE); F.block(blue, q, FOOT, FLOOR - .1, .12); F.block(t, q, FLOOR - .1, FLOOR + .6, .1); F.cornice(t, q, ONE, ONE + .6, .45, 0, skip=('E',))
        F.balustrade(t, q, ONE + .6, .85, skip=('E',), top='ball', bay=4); F.block(lead, q, ONE + .5, ONE + .65, -.3); W, half = side(q, 'W')
        arches(W, [(i - (k - 1) / 2) * 1.95 for i in range(k)] if k > 1 else [0], .72, FLOOR + 4.3, half)
        for e in (-1, 1): W.box(t, e * (half - .45) - .3, e * (half - .45) + .3, FLOOR, ONE, -.1, .15)
    W, half = side(LOGGIA[0], 'N'); arches(W, [i * 1.95 for i in (-1, 0, 1)], .72, FLOOR + 4.3, half)
    def porch(q, us, vs, hw, back, kind='arch', column=None):
        """An open porch: a front and two ends in arches (or columns), its cornice, balustrade and roof. back: the side it stands against."""
        F.block(blue, q, FOOT, FLOOR); F.block(s, q, ONE - .5, ONE); F.block(lead, q, ONE + .5, ONE + .62, -.3)
        F.cornice(t, q, ONE, ONE + .6, .5, 0, skip=(back,)); F.balustrade(t, q, ONE + .6, .85, skip=(back,), top='ball', bay=3)
        front = {'S': 'N', 'N': 'S', 'E': 'W', 'W': 'E'}[back]
        for sd, W, half in F.faces(q):
            if sd == back: W.box(dark, -half, half, FLOOR, ONE - .5, -.25, -.02); continue
            if kind == 'columns':
                for u in (us if sd == front else vs): c = W.P(u, 0, -.45) - F.O; F.corinthian(t, float(c @ F.B), float(c @ F.A), .34, FLOOR, ONE - .45, 12)
                continue
            f = rect(-half, FLOOR, half, ONE)
            for u in (us if sd == front else vs): h = hw if sd == front else hw * 1.1 if len(vs) == 1 else hw; f = f.difference(arch(u, FLOOR - 1, FLOOR + 4.8, h, 13)); W.relief(t, arch(u, FLOOR, FLOOR + 5.05, h + .25, 13).difference(arch(u, FLOOR - 1, FLOOR + 4.8, h, 13)), .1, -.1)
            W.relief(s, f, 0, -.6)
            for e in (-1, 1): W.box(t, e * (half - .35) - .35, e * (half - .35) + .35, FLOOR, ONE, -.1, .3); W.box(t, e * (half - .35) - .45, e * (half - .35) + .45, FLOOR, FLOOR + .8, -.1, .42)
    porch(PORCH, [0], [0], 1.75, 'S'); porch(BALL_PORCH, [-4.2, 0, 4.2], [0], 1.6, 'E')
    porch(PRIVATE_PORCH, [-4.3, -3.4, -1.3, 1.3, 3.4, 4.3], [-.9], 0, 'S', 'columns'); porch(GARDEN_PORCH, [-4.9, -4.0, -1.4, 1.4, 4.0, 4.9], [-1.4, 0], 0, 'N', 'columns')
    for q, n in ((BACK_ARCADE, 9), (PASSAGE, 6), (LINK, 0), (KITCHEN_COURT, 0)):
        top = ONE if q is not KITCHEN_COURT else 35.2; body(q, top, h=.8, out=.4, dentil=0, bal=q is not KITCHEN_COURT, bay=5); F.block(lead, q, top + .6, top + .78, -.35)
        W, half = side(q, 'S' if q is BACK_ARCADE else 'E')
        for i in range(n): win(W, -half + 2 * half * (i + .5) / n, FLOOR + .8, FLOOR + 3.9, .7, 'arch')
    # ---------------------------------------------------------------- the kitchens and the service range
    for q, ridge, sides in ((KITCHEN, 37.2, 'EW'), (SERVICE, 36.6, 'NS'), (SERVICE_ANNEX, 34.6, 'S')):
        eave = ridge - 2.7; F.block(s, q, FOOT, eave); F.block(blue, q, FOOT, 29.2, .1); F.block(t, q, eave - .25, eave, .25); F.hip(slate, tuple(q[i] + (.4 if i % 2 else -.4) for i in range(4)), eave, ridge)
        for k in sides:
            W, half = side(q, k); n = int(2 * half // 3.6)
            for i in range(n): win(W, -half + 2 * half * (i + .5) / n, 30.4, 32.6, .5, 'plain')
    # ---------------------------------------------------------------- chimneys; the garden's balustrade and fountain
    for b, a, top in CHIMNEYS:
        q = (b - .9, b + .9, a - .5, a + .5); F.block(s, q, top - 5, top - .5); F.block(t, q, top - .75, top - .5, .15); F.block(t, q, top - .5, top - .2, .28); F.block(t, q, top - .2, top, .1)
    g = (-47.3, -5.0, 1.0, 31.0); W, half = side(g, 'N')
    for u0, u1, Wl in ((-half, 1.6, W), (7.4, half, W), (-side(g, 'W')[1], side(g, 'W')[1] - 1, side(g, 'W')[0])):
        Wl.box(blue, u0, u1, FOOT, 32.2, -.3, .3); Wl.box(t, u0, u1, 32.2, 32.4, -.25, .25); Wl.box(t, u0, u1, 33.05, 33.25, -.25, .25); n = max(1, round((u1 - u0) / 4)); st = (u1 - u0) / n
        for i in range(n + 1):
            u = u0 + i * st; Wl.box(t, u - .3, u + .3, 32.2, 33.35, -.32, .32); c = Wl.P(u, 0, 0) - F.O
            if i % 2 == 0: F.urn(t, float(c @ F.B), float(c @ F.A), 33.35, 1.1)
            if i < n:
                for j in range(8): v = u + .3 + (st - .6) * (j + .5) / 8; Wl.box(t, v - .08, v + .08, 32.4, 33.05, -.08, .08)
    F.steps(blue, -31.9, -26.1, 31.0, 32.8, 31.4, 32.2, 5, 'N', FOOT)
    c = (-26.2, 14.6); disc = lambda r0, r1, z0, z1, m=t, n=16: F.plan(m, gon(*c, r0, n), z0, z1, taper=r1 / r0, about=c)
    disc(3.6, 3.6, 30.5, 32.1); disc(3.3, 3.3, 32.0, 32.15, p('#3b5560', DARK)); disc(.7, .4, 32.1, 33.2); disc(.5, 1.5, 33.2, 33.6); disc(.35, .3, 33.6, 34.5); disc(.3, .9, 34.5, 34.8); disc(.25, .1, 34.8, 35.7)
    return p.models('Government House')
