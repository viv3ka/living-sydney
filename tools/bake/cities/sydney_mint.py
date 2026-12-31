"""The Mint, 10 Macquarie Street, Sydney: a hand-built painted model. The south wing of Governor Macquarie's "Rum Hospital" (1811-16,
designer unknown), taken over in 1853-55 by the Royal Mint's first branch outside Britain, whose coining factory (Capt. Ward and
Joseph Trickett) was built round a court behind it; made the Historic Houses Trust's offices by FJMT, 2004.

What it is, west to east.
  the street        sandstone gate piers, two gates each under an iron arch with a lantern, and an iron fence on a stone kerb
  the hospital      two storeys of painted stone in a two-tier verandah on three sides: thirteen Tuscan columns along the front on a
                    stone podium, Chinese Chippendale balustrades above. Its shingled roof is a steep skirt that breaks to a low roof of
                    metal nobody in the street sees. The back verandah is closed in, its upper ends in white weatherboard
  the court         on the south the bow-fronted library, an arched way through, and the workshops; on the east the coining hall, with its
                    raised louvred lantern and glazed gable, and the superintendent's office, two storeys of sandstone; on the
                    north 2004's theatre, a glass box in cedar louvres, its glass foyer, and a long flat roof beside the old lane wall
  behind            an old brick store and engine house, and the metal office box of 2004 over them, with three saw-teeth, a concrete
                    lift tower and a glass stair

Plan. u runs across the wing from the street to the court (96.2 degrees), v along it to the north (6.2). Heights are metres above
sea level (AHD), not above the ground: SITE's ground is 0.

Sources
  OpenStreetMap (fetched 2026-12): the outlines, ways 16750260 (the hospital), 354745471, -473, -475 and -476 (the rest), 1450266870
    (the fence), 1450266942 (the long roof).
  FJMT's ground plan, east elevation and axonometric, as published on ArchDaily (2010), measured and not reproduced: columns, openings,
    stairs, piers, the forms of the roofs. Their printed scale bars are wrong; they are scaled to the outlines above.
  NSW Spatial Services' orthophoto, about 13 cm a pixel, turned to the walls: ridges, hips, chimneys, the saw-teeth.
  NSW's 5 m elevation model: the street 32.0 to 32.5 m, the court 32.2 to 32.5, the lane behind 31.2 to 31.6.
  Photographs on Wikimedia Commons: "Sydney Mint, May 2021", "Sydney Mint" (2017), "Sydney Mint seen from the southeast", "SydneyMint"
    (2006), "AUS Sydney, Central Business District, Macquarie Street 002" and "Gate, Sydney Mint, 2021" (the front, its ends and gate);
    "Sydney (AU), View from Sydney Tower, Hyde Park Barracks -- 2019 -- 3145" (the hall, the store and the offices from above).
  FJMT's and Museums of History NSW's published photographs of the court, looked at for its walls, windows and colours.
  Wikipedia, "Sydney Mint": dates and names.

Heights are not published. The hospital's come from solving four of the street photographs together (they agree to about 0.1 m), the
hall's, store's and offices' from the tower photograph and the elevation (to about half a metre), the superintendent's office, theatre
and library from single photographs (about half a metre). By eye: what stands inside the theatre's glass, drawn after John Gollings' photograph of it at dusk; the windows of the hospital's back, the place and size of the small
latticed balcony there, and the engine house's, the stair's levels inside its glass (its flights and landings are where the tower photograph shows them) and the lamps in it. Left out: the canvas blinds' hooks, downpipes, skylights, vents and roof plant, the
raised lawn itself (only its kerb is here) and the guardhouse, which is not the Mint's.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities.painted import CLEAR, DARK, GLASS, LIT, Paint, ellipse
from cities.plan import Plan, band, courses, seen

SITE = Plan(151.21258, -33.86896, 6.2, 0.)
FOOT = 29.6                 # walls start this far down, inside the ground
FLOOR, UPPER, CAP, GUTTER, BREAK = 33.2, 37.7, 41.8, 42.14, 45.6      # the hospital: verandah floors, the top columns' caps, the eave, the break in its roof
EAVE = 36.2                 # the coining hall and workshops
COLS = (21.7, 18.1, 14.5, 10.9, 7.1, 4.0, .9, -2.3, -5.4, -9.1, -12.7, -16.3, -20.0)      # the front's columns, along v
BAYS = (16.0, 12.5, 9.0, 5.8, 2.4, -.8, -4.2, -7.3, -10.7, -14.4)                         # its windows and doors
CREAM, TRIM, OCHRE, WHITE, SHINGLE, METAL = seen('#ddd4bb'), seen('#e2dac6', 1.3), seen('#d6c6a0'), seen('#eceae2', 1.2), seen('#8a857c'), seen('#a3adb5')
STONE, BAND, PODIUM, DARKSTONE, BRICK, ARCHBRICK = seen('#c4a67c'), seen('#cfb691'), seen('#a39a88'), seen('#8f7c60'), seen('#83594a'), seen('#a8573c')
CEDAR, LOUVRE, STEEL, PANEL, CONCRETE, IRON, JOIST, BLIND = seen('#7d5a45'), seen('#4c302a'), seen('#565b62'), seen('#8d9095'), seen('#a5a49e'), seen('#1f2124'), seen('#3a332d'), seen('#7a2c28')
KERB, DOOR, FRAME, TREAD = seen('#77736b'), seen('#4a4640'), seen('#b9c4c6', 1.2), seen('#8f999a')
PANE, PALE = '#27313b', '#5f7f7a'          # window glass; the faint green of clear glass


def arched(x, w, z0, z1): return rect(x - w / 2, z0, x + w / 2, z1 - w / 2).union(ellipse(x, z1 - w / 2, w / 2, w / 2, 9, 0, 180))


def window(p, W, x, z0, z1, w=1.05, frame=JOIST, sill=TRIM, bars=2, shape=None):
    """A sash window: its pane, bars and stone sill, on the wall W about x."""
    g = shape or rect(x - w / 2, z0, x + w / 2, z1); W.relief(p(PANE, GLASS), g, .03, -.05); W.relief(p(frame), rect(x - w / 2, (z0 + z1) / 2 - .035, x + w / 2, (z0 + z1) / 2 + .035), .13, 0)
    for k in range(1, bars + 1): a = x - w / 2 + w * k / (bars + 1); W.relief(p(frame), rect(a - .018, z0, a + .018, z1 - (w * .3 if shape else 0)), .12, 0)
    if sill: W.relief(p(sill), rect(x - w / 2 - .14, z0 - .17, x + w / 2 + .14, z0 - .01), .13, -.05)


def glazed(p, u0, u1, v0, v1, z0, z1, sides='SEN'):
    """Walls of clear glass round a room, each a thin pane. sides: which of S, E, N and W have one."""
    q, t = p(PALE, CLEAR), .1
    for k, b in dict(S=(u0, u1, v0, v0 + t), N=(u0, u1, v1 - t, v1), W=(u0, u0 + t, v0 + t, v1 - t), E=(u1 - t, u1, v0 + t, v1 - t)).items():
        if k in sides: SITE.block(q, *b, z0, z1)


def louvred(p, W, x, z0, z1, w): W.relief(p(PANE, GLASS), rect(x - w / 2, z0, x + w / 2, z1), .02, -.05); [W.relief(p(LOUVRE), rect(x - w / 2, z, x + w / 2, z + .125), .14, 0) for z in courses(z0 + .1, z1 - .1, .25)]; W.relief(p(BAND), rect(x - w / 2 - .14, z0 - .2, x + w / 2 + .14, z0 - .01), .12, -.05)


def column(p, u, v, z0, z1, r, plinth, n=12):
    q = p(TRIM); b = r * 1.35; f = b if z0 > 35 else .42; SITE.block(q if z0 > 35 else p(PODIUM), u - f, u + f, v - f, v + f, z0 if z0 > 35 else z0 - .05, z0 + plinth); SITE.round(q, u, v, z0 + plinth, z0 + plinth + .12, r * 1.28, r * 1.1, n)
    SITE.round(q, u, v, z0 + plinth + .1, z1 - .26, r, r * .82, n); SITE.round(q, u, v, z1 - .28, z1 - .1, r * .85, r * 1.2, n); SITE.block(q, u - b, u + b, v - b, v + b, z1 - .1, z1 + .02)


def fret(L, z0, z1):
    """The balustrade between two columns L apart, bar by bar: two panels of Chinese Chippendale, each a cross with a chevron nested in
    each of its quarters, in a frame. The bars are left apart: joined, a cross's edges line up through its middle and leave slits."""
    out, t, h, w = [], .055, z1 - z0, L / 2
    for a in (0, w):
        box = rect(a, z0, a + w, z1); at = lambda pts: LineString([(a + w * x, z0 + h * y) for x, y in pts]).buffer(t / 2, cap_style=2, join_style=2).intersection(box)
        out += [at(q) for q in ([(-.1, -.1), (1.1, 1.1)], [(-.1, 1.1), (1.1, -.1)], [(-.1, .2), (.2, .5), (-.1, .8)], [(1.1, .2), (.8, .5), (1.1, .8)], [(.2, -.1), (.5, .2), (.8, -.1)], [(.2, 1.1), (.5, .8), (.8, 1.1)])]
        out += [rect(a, z0, a + w, z0 + .07), rect(a, z1 - .07, a + w, z1), rect(a, z0, a + .06, z1), rect(a + w - .06, z0, a + w, z1)]
    return out


def rail(p, a, b, z0, z1): W = SITE.wall(a, b); [W.relief(p(WHITE), b, .03, -.03) for b in fret(W.L, z0, z1)]; W.box(p(JOIST), 0, W.L, z1 + .05, z1 + .1, -.05, .05)


def steps(p, u0, u1, v0, v1, z0, z1, to, cheeks=False, colour=PODIUM):
    """A flight in the rectangle, rising toward `to`: '+u', '-u' or '+v'."""
    rise, L = .1875, (u1 - u0) if 'u' in to else (v1 - v0); n = max(2, round((z1 - z0) / rise)); d, k = L / n, .1 if cheeks else 0.        # k: how far it runs in under the cheeks
    head, across, run = {'+u': ((u1, v0 - k), (0, v1 - v0 + 2 * k), (d, 0)), '-u': ((u0, v0 - k), (0, v1 - v0 + 2 * k), (-d, 0)), '+v': ((u0, v1), (u1 - u0, 0), (0, d))}[to]
    SITE.flight(p(colour), head, across, run, FOOT, z1, rise, n)
    if cheeks:
        for v in (v0 - .2, v1 + .2): SITE.block(p(PODIUM), u0 + .5, u1, v - .2, v + .2, FOOT, z1 - .25)


def hospital(p):
    u0, u1, v0, v1 = -22.0, -7.2, -20.4, 22.1; a0, b0, b1, back = -19.0, -17.3, 18.9, -10.2      # the podium; the house in the verandah
    c, up = -21.6, .1                                                                             # the columns, and how far the upper ones lean in
    SITE.block(p(PODIUM), u0, u1, v0, v1, FOOT, FLOOR); SITE.block(p(CREAM), a0, u1, b0, b1, FOOT, CAP)
    SITE.block(p(CREAM), back, u1, v0 + .75, v1 - .75, FOOT, UPPER)                               # the closed-in back, below
    for z, e in ((UPPER, 0), (CAP + .02, .04)):                                                   # the upper floor and the eave's beam, round three sides
        top = z if e == 0 else GUTTER - .12; lo = z - .35 if e == 0 else z
        SITE.block(p(TRIM), u0 + e, u1, v0 + e, v1 - e, lo, top)
    SITE.block(p(TRIM), u0 - .06, u1, v0 - .06, v1 + .06, UPPER - .1, UPPER + .02); SITE.block(p(JOIST, DARK), u0 + .35, u1 - .1, v0 + .35, v1 - .35, UPPER - .43, UPPER - .3)
    # the roof: a steep skirt of shingles, then low metal; the white line where they meet
    k = 3.95; at = lambda d, z: (u0 - .1 + d, u1 + .25 - d, v0 - .1 + d, v1 + .1 - d, z)
    SITE.block(p(TRIM), u0 - .16, u1 + .3, v0 - .16, v1 + .16, GUTTER - .14, GUTTER + .04); SITE.stack(p(SHINGLE), [at(0, GUTTER), at(k * .3, GUTTER + (BREAK - GUTTER) * .26), at(k, BREAK)])
    half = (u1 - u0 + .35) / 2 - k; SITE.stack(p(METAL), [at(k - .1, BREAK - .1), at(k - .1, BREAK + .07), at(k + half, BREAK + .75)])
    for v, w, d, z in ((18.4, 1.6, .85, 47.0), (.7, 2.6, .7, 46.75), (-17.3, 1.7, .9, 46.95)): SITE.block(p(OCHRE), -14.3 - w / 2, -14.3 + w / 2, v - d / 2, v + d / 2, 44.4 if v else 45.5, z); SITE.block(p(OCHRE), -14.36 - w / 2, -14.24 + w / 2, v - d / 2 - .06, v + d / 2 + .06, z - .5, z - .12)
    for v, z in ((20.3, 43.7), (-18.0, 44.6)): SITE.block(p(OCHRE), -7.9, -7.35, v - .3, v + .3, 42.0, z)
    # the verandah: its columns, balustrades and rolled blinds
    N, S = 21.7, -20.0; ends = (c, -18.0, -14.5, -11.2)
    spots = [(c, v) for v in COLS] + [(u, v) for v in (N, S) for u in ends[1:]]
    for u, v in spots:
        i, j = up * (u == c), up * ((v == S) - (v == N)); column(p, u, v, FLOOR, UPPER - .37, .27, .34); column(p, u + i, v + j, UPPER, CAP, .225, .27)
    for a, b in zip(COLS, COLS[1:]):
        rail(p, (c + .05, a - .3), (c + .05, b + .3), UPPER + .16, UPPER + 1.02); SITE.block(p(BLIND, DARK), c + .02, c + .22, b + .25, a - .25, CAP - .2, CAP + .04)
    for v in (N, S):
        for a, b in zip(ends, ends[1:]): q = [(b - .3, v), (a + .3, v)]; rail(p, *(q if v == N else q[::-1]), UPPER + .16, UPPER + 1.02); SITE.block(p(BLIND, DARK), a + .25, b - .25, v - .1, v + .1, CAP - .2, CAP + .04)
    # the house's front and ends
    F = SITE.wall((a0, b1), (a0, b0)); E = SITE.wall((u1, b0), (u1, b1))
    for i, v in enumerate(BAYS):
        x = b1 - v
        for z in (0, 1):
            f, door = (FLOOR, UPPER)[z], i == 7 or i == 2 and not z
            if door:
                top = (35.95, 40.7)[z]; F.relief(p(TRIM), arched(x, 1.95, f, top + .35).difference(arched(x, 1.25, f - 1, top)), .05, -.05); F.relief(p(PANE, GLASS), arched(x, 1.2, top - .75, top), .03, -.05); F.relief(p(DOOR), rect(x - .6, f, x + .6, top - .72), .04, -.05)
            else: window(p, F, x, *((34.45, 36.45), (38.75, 40.95))[z])
    for z in np.arange(FLOOR + .1, CAP - .4, .62):                                                # the quoins of the front's corners
        if UPPER - .8 < z < UPPER: continue
        w = .75 if round((z - FLOOR) / .62) % 2 else .5; F.relief(p(TRIM), rect(0, z, w, z + .5).union(rect(F.L - w, z, F.L, z + .5)), .035, -.05)
    for W, f in ((SITE.wall((back, b1), (a0, b1)), lambda u: back - u), (SITE.wall((a0, b0), (back, b0)), lambda u: u - a0)):
        W.relief(p(DOOR), rect(f(-12.2) - .5, FLOOR, f(-12.2) + .5, 35.9), .04, -.05); window(p, W, f(-16.2), 38.75, 40.95)
    # the back: white boards at the upper ends, arched windows to the court, a latticed balcony on brackets
    for a, b in ((b1, v1 - .15), (v0 + .15, b0)):
        SITE.block(p(WHITE), -10.9, u1 + .05, a, b, UPPER, CAP + .05); X = SITE.wall((u1 + .05, b), (-10.9, b)) if a == b1 else SITE.wall((-10.9, a), (u1 + .05, a))
        for z in courses(UPPER + .25, CAP, .3125): X.relief(p(TRIM), rect(0, z, X.L, z + .0625), .03, -.05)
        if a != b1: window(p, X, 1.9, 39.0, 40.7, .95)
    for v in (19.2, 16.1, 13.2, 9.9, 5.8, 2.2, -4.7, -7.3, -11.3, -13.8):
        B = SITE.wall((u1, v0 + .75), (u1, v1 - .75)); x = v - v0 - .75
        if v in (9.9, -11.3): B.relief(p(DOOR), arched(x, 1.2, FLOOR, 36.0), .04, -.05); steps(p, u1, u1 + 2.1, v - 1, v + 1, 32.35, FLOOR, '-u')
        else: window(p, B, x, 34.3, 36.3, 1.0, shape=arched(x, 1.0, 34.3, 36.3))
        if not -3.5 < v < 4.5 and v < 18.5: window(p, E, v - b0, 38.8, 40.8, 1.0)
    SITE.block(p(WHITE), u1, u1 + 1.0, -3.2, 4.2, UPPER - .2, UPPER); SITE.block(p(WHITE), u1, u1 + 1.0, -3.2, 4.2, CAP - .2, CAP); SITE.stack(p(SHINGLE), [(u1 + .1, u1 + 1.25, -3.4, 4.4, CAP - .02), (u1 + .1, u1 + .2, -3.4, 4.4, GUTTER + .3)])
    G = SITE.wall((u1 + .95, -3.2), (u1 + .95, 4.2)); [g.relief(p(WHITE), b, .03, -.03) for g in (G, G.moved(u=G.L / 2)) for b in fret(G.L / 2, UPPER, UPPER + 1.0)]
    for v in (-3.15, .5, 4.15): SITE.block(p(WHITE), u1 + .86, u1 + 1.0, v - .07, v + .07, UPPER, CAP); SITE.wall((0, v), (1, v)).relief(p(WHITE), Polygon([(u1 - .05, UPPER - 1.4), (u1 + .15, UPPER - 1.4), (u1 + .95, UPPER - .35), (u1 + .95, UPPER - .15), (u1 - .05, UPPER - .15)]), .07, -.07)
    for v in (9.0, -7.25): steps(p, -24.9, u0 + .1, v - 1.6, v + 1.6, 32.45, FLOOR, '+u', True)
    for a, b in ((-21.3, -19.9), (-14.8, -13.2)): steps(p, a, b, -22.3, v0 + .1, 32.1, FLOOR, '+v')


def south_range(p):
    """The library with its bow, the arched way and the workshops, under one hipped roof."""
    v0, v1 = -27.9, -18.1; q = p(STONE)
    SITE.block(p(OCHRE), -10.9, -6.5, v0, -20.4, FOOT, EAVE); SITE.block(q, -3.2, 12.2, v0, v1, FOOT, EAVE)
    way = rect(0, FOOT, 3.3, EAVE).difference(arched(1.65, 2.5, FOOT - 1, 35.0)); SITE.wall((-6.5, v0), (-3.2, v0)).relief(q, way, 0, -.6); SITE.wall((-3.2, v1), (-6.5, v1)).relief(q, way, 0, -.6)
    SITE.block(p(STEEL), -10.7, 12.2, v0 - .15, v1 + .15, EAVE - .02, EAVE + .1); SITE.stack(p(METAL), [(-10.7, 12.4, v0 - .2, v1 + .2, EAVE + .08), (-6.0, 7.6, -23.0, -23.0, 38.4)])
    # the bow, its three windows, cornice and parapet
    m, r = -23.8, 1.95; W = SITE.wall((-10.9, -20.4), (-10.9, v0)); f = lambda v: -20.4 - v
    W.relief(p(OCHRE), rect(0, FOOT, W.L, 37.2), .02, -.4); W.relief(p(TRIM), rect(-.1, 36.65, W.L + .1, 36.85), .16, -.42); W.relief(p(TRIM), rect(-.05, 37.15, W.L + .05, 37.3), .1, -.45)
    arc = lambda s: [(f(m) + s * r * math.cos(t), s * 1.12 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
    W.prism(p(OCHRE), arc(1), FOOT, 36.7); W.prism(p(TRIM), arc(1.1), 36.65, 36.9); W.prism(p(OCHRE), arc(1.), 36.88, 37.25)
    for t in (45, 90, 135):
        t = math.radians(t); x, d = f(m) + r * math.cos(t), 1.12 * math.sin(t); nx, nd = math.cos(t) / r, math.sin(t) / 1.12; B = W.moved(u=x, d=d, turn=-math.degrees(math.atan2(nx, nd))); window(p, B, 0, 34.4, 36.2, .8)
    C, L = SITE.wall((12.2, v1), (-3.2, v1)), SITE.wall((-3.2, v0), (12.2, v0))
    for u in (-1.5, 1.1, 6.8, 8.6, 10.6): louvred(p, C, 12.2 - u, 33.3, 35.5, 1.15)
    C.relief(p(DOOR), rect(8.2 - .95, FOOT, 8.2 + .95, 35.4), .04, -.05)
    for u in (-1.6, -.1, 1.4): window(p, L, u + 3.2, 33.0, 35.2, .8, sill=BAND)
    window(p, L, 10.6, 33.3, 35.2, 1.2, sill=BAND)


def coining_hall(p):
    u0, u1, v0, v1 = 12.0, 25.7, -27.9, -6.2; r, k = 19.2, .43; ridge = EAVE + (r - u0) * k
    S = SITE.wall((0, v0), (1, v0)); L = v1 - v0; SITE.block(p(STONE), u0, u1, v0, v1, FOOT, EAVE)
    gable = Polygon([(u0, EAVE - .1), (u1, EAVE - .1), (u1, EAVE), (r, ridge - .15), (u0, EAVE)])
    S.relief(p(PANE, GLASS), gable, -.12, -L); S.relief(p(METAL), Polygon([(u0 - .3, EAVE - .1), (r, ridge), (u1 + .2, EAVE - .1), (u1 + .2, EAVE + .06), (r, ridge + .16), (u0 - .3, EAVE + .04)]), .15, -L)
    S.relief(p(BAND), rect(u0, EAVE - .22, u1, EAVE + .02), .06, -.3)
    for u in np.arange(u0 + 1.7, u1 - 1, 1.72): S.relief(p(STEEL), rect(u - .05, EAVE, u + .05, ridge - .15 - abs(u - r) * k), -.06, -.2)
    for u in (14.0, 17.3, 20.6, 23.9): louvred(p, S, u, 33.6, 35.1, 1.1)
    W = SITE.wall((u0, v1), (u0, v0))
    for v in (-7.7, -9.9, -12.1, -14.3, -16.5): louvred(p, W, v1 - v, 33.3, 35.5, 1.15)
    # the lantern along its ridge
    a0, a1, b0, b1 = 16.9, 21.6, -26.3, -8.3; SITE.block(p(PANE, GLASS), a0, a1, b0, b1, 37.6, 39.65)
    for V in (SITE.wall((a0, b1), (a0, b0)), SITE.wall((a1, b0), (a1, b1))):
        for x in np.linspace(0, V.L, 13): V.relief(p(STEEL), rect(max(x - .05, 0), 38.0, min(x + .05, V.L), 39.65), .2, -.05)
        for z in courses(38.2, 39.5, .25): V.relief(p(LOUVRE), rect(0, z, V.L, z + .125), .13, -.05)
    SITE.block(p(STEEL), a0 - .3, a1 + .3, b0 - .35, b1 + .35, 39.6, 39.74); SITE.stack(p(METAL), [(a0 - .32, a1 + .32, b0 - .37, b1 + .37, 39.72), (19.25, 19.25, b0 + 2.3, b1 - 2.3, 40.9)])


def superintendent(p):
    u0, u1, v0, v1, top = 10.2, 26.6, -6.2, 8.0, 39.8; S = SITE.wall((0, v0), (1, v0)); W = SITE.wall((u0, v1), (u0, v0)); L = v1 - v0
    SITE.block(p(STONE), u0, 14.0, v0, v1, FOOT, top - .2); SITE.block(p(METAL), 13.9, u1, v0 + .1, v1 - .1, FOOT, top - .35)      # stone in front, corrugated iron behind
    SITE.block(p(BAND), u0 - .08, 14.0, v0 - .08, v1 + .08, 36.15, 36.4); SITE.block(p(BAND), u0 - .3, 14.1, v0 - .3, v1 + .3, top - .28, top - .08); SITE.block(p(STEEL), u0 - .38, 14.1, v0 - .32, v1 + .32, top - .1, top + .04)
    S.relief(p(METAL), Polygon([(u0 - .35, top - .1), (u1, top - .4), (u1, top + .1), (23.9, top + .85), (21.7, top + .4), (19.7, top + .85), (17.5, top + .25), (14.0, top + 1.2), (u0 - .35, top + .06)]), .1, -L - .1)
    SITE.block(p(WHITE), 13.0, 14.7, -2.4, -1.7, 40.4, 42.1); SITE.block(p(WHITE), 12.9, 14.8, -2.5, -1.6, 41.65, 41.9)
    for v, door in ((5.0, 1), (2.3, 0), (-.4, 0), (-3.2, 1)):
        x = v1 - v; louvred(p, W, x, 36.75, 38.6, 1.05)
        if door: W.relief(p(DOOR), rect(x - .6, FOOT, x + .6, 34.9), .03, -.05); W.relief(p(PANE, GLASS), rect(x - .55, 34.95, x + .55, 35.7), .03, -.05); W.relief(p(DOOR), rect(x - .6, 34.88, x + .6, 34.97), .06, -.05)
        else: louvred(p, W, x, 33.4, 35.7, 1.05)
    SITE.block(p(PALE, CLEAR), 13.0, 24.0, v1 - .1, 10.6, 35.65, 35.8); SITE.block(p(DARKSTONE), 12.0, 12.6, v1, 10.4, FOOT, 35.7)                          # the glazed way beside the theatre


def theatre(p):
    """2004's theatre: to the court a wall of clear glass behind fine cedar louvres, and within it a lit foyer under the auditorium, a
    timber shell in three leaves that lean back as they come down, with light in the slots between."""
    u0, u1, v0, v1, top = 10.3, 23.9, 10.5, 25.0, 39.7; back, floor = u0 + 6.6, 32.45; shell, glow, deep = p('#9a5c2c', LIT), p('#ffd9a0', LIT), p('#5a4630', LIT)
    SITE.block(p(CEDAR), back, u1, v0, v1, FOOT, top - .1); SITE.block(p(STEEL), u0 - .05, u1 + .1, v0 - .1, v1 + .1, top - .14, top + .06); SITE.block(p(STEEL), u0 - .05, back, v0 - .05, v1 + .05, FOOT, floor - .05); SITE.block(deep, u0 + .5, back, v0 + .3, v1 - .3, floor - .1, floor)
    for a, b in ((v0, v0 + .25), (v1 - .25, v1)): SITE.block(p(CEDAR), u0 + 1.1, back + .1, a, b, FOOT, top - .1)
    glazed(p, u0 + .45, u0 + 1.2, v0 + .05, v1 - .05, floor, top - .14, 'W'); W = SITE.wall((u0 + .1, v1), (u0 + .1, v0)); c = W.L / 2
    # the foyer's back wall and its columns, and the shell above them
    W.relief(p('#80643c', LIT), rect(.3, floor, W.L - .3, 35.2), -6.3, -6.6); W.relief(p(JOIST), rect(c - 1.0, 33.6, c + 1.0, 34.3), -6.2, -6.4)
    for v in (13.1, 16.2, 19.3, 22.4): SITE.round(p('#6b6047', LIT), u0 + 3.4, v, floor, 35.0, .2, .2, 10)
    lean = lambda u, z: -1.5 - 2.6 * np.clip((top - .2 - z) / 4.8, 0, 1) ** 2
    side = lambda x0, x1: [(x0 + (x1 - x0) * (3 * q * q - 2 * q ** 3), top - .2 - 4.8 * q) for q in np.linspace(0, 1, 9)]      # an edge from the top to the foot
    for l0, l1, r0, r1 in ((-6.75, -5.3, -3.75, -2.6), (-3.45, -2.3, 3.45, 2.3), (3.75, 2.6, 6.75, 5.3)):
        leaf = Polygon([(c + x, z) for x, z in side(l0, l1) + side(r0, r1)[::-1]]); W.relief(shell, leaf, lean, lambda u, z: lean(u, z) - .3, g=.8)
    for x0, x1 in ((-3.6, -2.45), (3.6, 2.45)):
        q = [W.P(c + x, z, float(lean(x, z)) - .34) for x, z in side(x0, x1)]; [glow.beam(a, b, W.N, .24, .1) for a, b in zip(q, q[1:])]
    W.relief(p('#4a2e18', LIT), rect(.3, 34.95, W.L - .3, top - .2), -4.75, -4.95); W.relief(glow, rect(1.6, 34.72, W.L - 1.6, 34.84), -4.2, -4.4)
    # ten fins, and louvres between them: about as fine as the map can hold, and wider apart than the real ones
    for x in np.linspace(.1, W.L - .1, 11): W.relief(p(STEEL), rect(x - .05, 32.4, x + .05, top - .1), .02, -.14)
    for z in courses(32.625, top - .2, .3125):
        W.relief(p(CEDAR), rect(0, z, W.L, z + .0625), .07, .0)
        for v in (v0 - .04, v1 - .02): SITE.block(p(CEDAR), u0 + .1, u0 + 1.1, v, v + .06, z, z + .0625)
    # its glass foyer: a pale floor and ceiling, round columns and the lane's old wall behind; and the long roof on its posts beside that wall
    a0, a1, b0, b1, t = -3.0, 6.2, 20.3, 27.9, 36.9; glazed(p, a0, a1, b0, b1, 32.6, t - .4, 'SEW'); SITE.block(p(STEEL), a0 - .1, a1 + .1, b0 - .1, b1, FOOT, 32.55); SITE.block(p(STEEL), a0 - .12, a1 + .12, b0 - .12, b1, t - .4, t)
    SITE.block(p('#8f7a4e', LIT), a0 + .2, a1 - .2, b0 + .2, b1 - .1, 32.5, 32.65); SITE.block(p('#8a7a54', LIT), a0 + .2, a1 - .2, b0 + .2, b1 - .1, t - .5, t - .3)
    SITE.block(p('#75603c', LIT), a0, a1, b1 - .2, b1, 33.9, t - .3); SITE.block(p('#a39468', LIT), a0, a1, b1 - .25, b1, 32.55, 33.95)
    for v in (22.3, 25.4): SITE.block(glow, a0 + .8, a1 - .8, v, v + .1, t - .58, t - .48); [SITE.round(p(STEEL), u, v, 32.6, t - .4, .17, .17, 10) for u in (-.4, 3.6)]
    for V, n in ((SITE.wall((a0, b0), (a1, b0)), 3), (SITE.wall((a0, b1), (a0, b0)), 3), (SITE.wall((a1, b0), (a1, b1)), 3)):
        for x in np.linspace(.05, V.L - .05, n + 1): V.relief(p(STEEL), rect(x - .05, 32.5, x + .05, t - .2), .05, -.12)
        for z in (33.75, 35.3): V.relief(p(STEEL), rect(0, z, V.L, z + .08), .05, -.12)
    SITE.block(p(DARKSTONE), -27.6, 38.0, 28.55, 29.05, FOOT, 36.2); SITE.block(p(STEEL), -10.0, 38.8, 25.05, 28.75, 37.0, 37.25); SITE.block(p(PANEL), -9.9, 38.7, 25.15, 28.65, 37.24, 37.3)
    SITE.evenly(p(STEEL), (-14.5, -9.9, 25.2, 25.3, 37.0, 37.1875), (0, .3125, 0), 11)
    for u in np.arange(-14.5, 35, 4.04): SITE.block(p(STEEL), u - .08, u + .08, 28.2, 28.36, FOOT, 37.02)


def stair(p, u0, u1, v0, v1, z0, rises, top):
    """The open stair in the glass: flights to and fro along v between landings at the lift's end (v1) and the far one, their treads on
    two strings, with glass and a rail at each side."""
    w, rise, going, foot = 1.5, .1875, .3125, v1 - 1.35 - .3143 * rises[0]; z, floors = z0, []
    for i, n in enumerate(rises):
        way = 1 if i % 2 == 0 else -1; c = u1 - w if way > 0 else u0                               # up to the north on the lane's side, back on the store's
        a = foot if way > 0 else foot - going; dv = SITE.evenly(p(TREAD), (c, c + w, a, a + going + .03, z + rise - .0625, z + rise), (0, way * going, rise), n)[1]
        end, top_ = foot + dv * n, z + rise * n; SITE.block(p(BAND), u0 - .2, u1 + .2, *((end, v1) if way > 0 else (v0, end)), top_ - .1875, top_); floors.append(top_)
        for u in (c, c + w):
            Y = SITE.wall((u, 0), (u, 1)); slope = lambda lo, up: Polygon([(foot, z + lo), (end, top_ + lo), (end, top_ + up), (foot, z + up)])
            Y.relief(p(FRAME), slope(-.25, .1), .0625, -.0625); Y.relief(p(PALE, CLEAR), slope(.2, 1.05), .035, -.035); Y.relief(p(FRAME), slope(1.06, 1.15), .04, -.04)
        foot, z = end, top_
    for z in floors:
        SITE.block(p('#ffe6bf', LIT), u0 + .4, u1 - .4, *((v0 + .6, v0 + .72) if z == floors[1] else (v1 - .72, v1 - .6)), z - .3, z - .22)
    SITE.block(p('#ffe6bf', LIT), (u0 + u1) / 2 - .06, (u0 + u1) / 2 + .06, v0 + .5, v1 - .5, top - .1, top - .02)


def behind(p):
    """The brick store, the engine house, and 2004's offices: the metal box, its lift tower and glass stair."""
    # the store: brick, gabled to the lane, with a cart door, a small door and a half-round window
    u0, u1, v0, v1, r, e, t = 25.7, 33.1, -28.2, -16.4, 29.3, 37.7, 39.8; S = SITE.wall((u0, v0), (u1, v0)); L = v1 - v0
    S.relief(p(BRICK), Polygon([(0, FOOT), (u1 - u0, FOOT), (u1 - u0, e), (r - u0, t), (0, e)]), 0, -L); S.relief(p(METAL), Polygon([(-.25, e - .12), (r - u0, t), (u1 - u0 + .25, e - .12), (u1 - u0 + .25, e + .04), (r - u0, t + .16), (-.25, e + .04)]), .25, -L)
    x = 3.4; bow = lambda r, h: Polygon([(x + r * math.cos(t), 33.7 + h * math.sin(t)) for t in np.linspace(0, math.pi, 13)]); S.relief(p(ARCHBRICK), bow(2.0, 1.1), .06, -.05); S.relief(p(PANEL), rect(x - 1.7, FOOT, x + 1.7, 33.71).union(bow(1.7, .8)), .16, -.05)
    S.relief(p(ARCHBRICK), ellipse(x, 36.4, 1.25, 1.2, 14, 0, 180), .06, -.05); S.relief(p(PANE, GLASS), ellipse(x, 36.4, .95, .92, 14, 0, 180), .16, 0); S.relief(p(BAND), rect(x - 1.3, 36.22, x + 1.3, 36.42), .12, -.05); S.relief(p(DOOR), rect(6.15, FOOT, 6.95, 33.7), .03, -.05)
    E = SITE.wall((u1, v0), (u1, v1)); [window(p, E, a, 35.6, 36.9, .8, sill=BAND) for a in (2.4, 6.0)]
    # the metal box over a dark undercroft, its louvred band, windows and saw-teeth
    a0, a1, b0, b1, lo, hi = 26.7, 37.6, -16.6, 1.5, 34.4, 43.4; SITE.block(p(STONE), a0 + .1, a1 - 1.3, b0 + .2, b1, FOOT, lo + .1); SITE.block(p(PANEL), a0, a1, b0, b1, lo, hi)
    B = SITE.wall((a1, b0), (a1, b1)); [B.relief(p(STEEL), rect(.4, z, B.L, z + .125), .07, -.05) for z in courses(lo + .15, 38.5, .3125)]; window(p, B, 2.8, 40.3, 41.2, 3.0, STEEL, None, 3)
    A = SITE.wall((a0, b1), (a0, b0)); [window(p, A, x, 40.6, 41.4, 2.6, STEEL, None, 3) for x in (4., 9., 14.)]; [window(p, SITE.wall((a0, b0), (a1, b0)), x, 41.0, 41.6, 2.4, STEEL, None, 3) for x in (2.6, 5.4)]
    for W in (A, B):
        for x in np.arange(2.6, W.L, 2.6): W.relief(p(STEEL), rect(x - .02, 38.6, x + .02, hi), .015, -.05)
        for z in (39.6, 41.7): W.relief(p(STEEL), rect(0, z, W.L, z + .035), .015, -.05)
    for v in (-10.9, -5.2, .6):
        T = SITE.wall((a1 - .6, 0), (a1 - .6, 1)); T.relief(p(PANEL), Polygon([(v - 5.2, hi - .05), (v, hi - .05), (v, 45.65), (v - .15, 45.65)]), 0, -(a1 - a0 - 1.4)); SITE.block(p(PANE, GLASS), a0 + 1.1, a1 - .9, v - .05, v + .05, hi, 45.4)
    # the lift tower and the stair, hung in glass
    SITE.block(p(CONCRETE), 33.7, 37.2, -19.8, -16.7, FOOT, 44.95); SITE.block(p(CONCRETE), 34.3, 36.8, -24.6, -19.7, FOOT, 33.4); g0, g1, h0, h1 = 33.8, 38.0, -26.6, -19.8
    glazed(p, g0, g1, h0, h1, 33.3, hi - .1, 'SEW'); SITE.block(p(STEEL), g0 - .06, g1 + .06, h0 - .06, h1, 33.15, 33.4); SITE.block(p(PANEL), g0 - .06, g1 + .06, h0 - .06, h1, hi - .15, hi + .08)
    for V, xs, bars in ((SITE.wall((g0, h1), (g0, h0)), (.05, 1.5, 4.7, 6.75), ((0, 1.5, 39.2), (4.7, 6.8, 37.2))), (SITE.wall((g0, h0), (g1, h0)), (.05, 4.15), ()), (SITE.wall((g1, h0), (g1, h1)), (.05, 2.1, 5.3, 6.75), ())):
        for x in xs: V.relief(p(FRAME), rect(x - .05, 33.3, x + .05, hi - .1), .05, -.12)
        for a, b, z in bars: V.relief(p(FRAME), rect(a, z - .04, b, z + .04), .04, -.1)
    for v in (-24.9, -23.1, -21.3): SITE.block(p(METAL), 35.5, 36.3, v - .4, v + .4, hi + .05, hi + .4); SITE.round(p(METAL), 35.9, v, hi + .38, hi + .85, .3, .3, 10); SITE.round(p(METAL), 35.9, v, hi + .84, hi + 1.0, .42, .3, 10)
    stair(p, 34.25, 37.55, -26.1, -19.8, 33.375, (10, 11, 10), hi - .2)
    # the engine house, its north end hipped, and 2004's box beside the long roof
    SITE.block(p(STONE), 25.4, 37.0, 1.5, 14.9, FOOT, 37.0); SITE.block(p(BAND), 25.2, 37.2, 1.5, 15.1, 36.95, 37.2); SITE.stack(p(METAL), [(25.1, 37.3, 1.5, 15.2, 37.18), (27.6, 34.8, 1.5, 12.8, 38.9)]); SITE.block(p(PANE, GLASS), 30.0, 32.9, 4.4, 10.9, 38.8, 39.15)
    M = SITE.wall((37.0, 1.5), (37.0, 14.9))
    for x, z0, z1, w in ((1.4, 35.2, 36.7, 1.3), (1.4, 32.7, 34.0, 1.2), (11.1, 34.9, 36.7, 2.2), (8.2, 32.7, 34.5, .9), (11.0, 33.2, 34.2, .6), (12.3, 33.2, 34.2, .6)): window(p, M, x, z0, z1, w, sill=None)
    M.relief(p(DOOR), rect(4.5, FOOT, 5.5, 34.1), .03, -.05); SITE.block(p(JOIST), 25.6, 36.6, 17.2, 24.6, FOOT, 34.5); SITE.block(p(PANEL), 24.2, 38.0, 16.6, 25.0, 34.4, 39.8)
    N = SITE.wall((38.0, 16.6), (38.0, 25.0)); [N.relief(p(STEEL), rect(0, z, N.L, z + .0625), .03, -.05) for z in courses(34.9, 39.7, .5625)]


def street(p):
    """The fence on its kerb and the gate piers. The bars are three times the real ones' thickness and spacing, to read as the fence does."""
    f = -33.75; g = lambda v: 32.0 + (v + 28) * .0085; piers = (29.3, 22.5, 20.1, 16.3, -14.5, -18.3, -20.6, -27.2); q = p(IRON, DARK)
    for v in piers:
        z = g(v); b = .46; SITE.block(p(DARKSTONE), f - b - .06, f + b + .06, v - b - .06, v + b + .06, FOOT, z + .5); SITE.block(p(STONE), f - b, f + b, v - b, v + b, z + .4, z + 2.75)
        SITE.stack(p(DARKSTONE), [(f - b, f + b, v - b, v + b, z + 2.72), (f - b - .27, f + b + .27, v - b - .27, v + b + .27, z + 2.95)]); SITE.block(p(DARKSTONE), f - b - .27, f + b + .27, v - b - .27, v + b + .27, z + 2.94, z + 3.06); SITE.block(p(DARKSTONE), f - .4, f + .4, v - .4, v + .4, z + 3.05, z + 3.35)
        for h in np.arange(.75, 2.7, .4): SITE.block(p(DARKSTONE), f - b - .01, f + b + .01, v - b - .01, v + b + .01, z + h, z + h + .035)
    for hi, lo in zip(piers, piers[1:]):
        gate = (hi, lo) in ((22.5, 20.1), (20.1, 16.3), (-14.5, -18.3), (-18.3, -20.6)); a, b = lo + .5, hi - .5; z = g((a + b) / 2); foot = z + (.12 if gate else .62)
        if not gate: SITE.block(p(DARKSTONE), f - .22, f + .22, a, b, FOOT, z + .62)
        for h in (foot + .08, z + 1.05, z + 2.1): SITE.block(q, f - .035, f + .035, a, b, h, h + .07)
        k = max(3, int((b - a - .2) / .377)); SITE.evenly(q, (f - .03, f + .03, (a + b) / 2 - .377 * (k - 1) / 2, (a + b) / 2 - .377 * (k - 1) / 2 + .06, foot, z + 2.35), (0, .375, 0), k)
    for hi, lo in ((20.1, 16.3), (-14.5, -18.3)):                                                    # the arches and their lanterns
        c, r, z = (hi + lo) / 2, (hi - lo) / 2, g((hi + lo) / 2) + 3.3
        W = SITE.wall((f, hi), (f, lo)); x = W.L / 2
        for k, w in ((1., .075), (.88, .06)): W.relief(q, band([(x + r * k * math.cos(t), z + 1.75 * k * math.sin(t)) for t in np.linspace(0, math.pi, 25)], w), .04, -.04)
        z += 1.55; SITE.round(p('#ffd9a0', LIT), f, c, z - .32, z + .3, .15, .25, 6); SITE.round(q, f, c, z + .28, z + .55, .32, .07, 6); SITE.round(q, f, c, z - .42, z - .3, .08, .17, 6)
    for a0, a1, b0, b1 in ((-3.0, 7.7, 7.0, 7.5), (-3.0, 7.7, -14.2, -13.7), (-3.0, -2.5, -13.7, 7.0), (7.2, 7.7, -13.7, 7.0)): SITE.block(p(KERB), a0, a1, b0, b1, FOOT, 32.6)       # the court's raised lawn


def mint():
    p = Paint(); [f(p) for f in (hospital, south_range, coining_hall, superintendent, theatre, behind, street)]
    return p.models('The Mint')
