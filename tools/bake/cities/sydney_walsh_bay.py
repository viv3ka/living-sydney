"""The Walsh Bay wharves (Sydney Harbour Trust under H. D. Walsh, 1906-22): Pier One, the finger wharves 2/3, 4/5, 6/7 and 8/9, and
the shore sheds that join them along Hickson Road, hand-built as painted pieces (cities/painted.py), on their piles.

What they are, from the outside. Each finger wharf is a two-storey timber shed on a wide apron over the water. Posts every
6.1 m divide its long walls into bays of grey weatherboard; under the first floor and under the eaves run bands of small-paned
windows with cream panels between them. 2/3 and 4/5 have two broad roofs with a small gable between, so that their ends make
three peaks; 8/9 has three equal gables, the middle one raised at its shore end, over a ground floor cut open there. Hipped
monitors sit astride the ridges. Pier One, now a hotel, is lower and white with red trim, crossed by one tall gable. Wharf 6/7
burned and was rebuilt as five storeys of flats behind white screens and balconies. The shore sheds turn two faces: dark brick to
Hickson Road, banded in sandstone, with a great pedimented arch where each footbridge comes in; and to the water, white boards
(4/5's and 2/3's) or red-framed flats over a timber colonnade (the two curved sheds in the west).

Sources
  OpenStreetMap (fetched 2026-12): every plan outline (ways 52751255, 52751260, 52751261, 52751265 to 52751269, 152760665).
  Overture Maps: the edge of the aprons, which the bake draws as land; QUAY below is that line, simplified.
  NSW Spatial Services' orthophoto, about 17 cm a pixel, turned to each wharf's axis: the ridges, valleys, monitors, raised
    roofs, solar panels and balconies along and across each roof, to about half a metre.
  Wikipedia, "Walsh Bay Wharves Precinct": dates, and posts at 6.1 m centres, which give the photographs their scale.
  Photographs on Wikimedia Commons: "Walsh Bay wharf" (2/3 square on: every level of the sheds' walls is read off it),
    "Piers and Harbour Bridge (6599732257)" (its north end), "Sydney Millers Point Walsh Bay Wharves Precinct seen from the
    water side 1", "2" and "3" (8/9's shore end; 4/5 and its shore shed), "... The eastern pier" (2/3 since its repair), "Walsh Bay pier 1a"
    (Pier One), "Walsh Bay apartments 2" and "Sydney Millers Point The Pier Apartments seen from the southwest" (6/7), "Walsh Bay
    Sydney" (the red-framed flats and the piles) and "Walsh Bay Wharves Precinct 06", "12" and "13" (the brick fronts).

Good to about half a metre in plan and in the walls of 2/3; about a metre in the other sheds, which follow it, and in all the
roofs' heights; and up to two metres in 6/7, Pier One and the curved shore sheds, whose storeys are counted and not measured.
The orthophoto was taken while 2/3's roof was open for repair between 116 and 158 m along it; the roof is drawn closed
and plain there. The stairs outside 2/3 and 4/5 are where OpenStreetMap has them, 8/9's are
by eye. Left out: awnings, umbrellas, pontoons, and the windows' panes.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import DARK, GLASS, Paint, Wall
from cities.sydney_landmarks import wind_outward

DECK = 3.0          # m AHD: the aprons, 2.5 to 3.4 in the bake's ground
FOOT = -1.2         # walls start this far below the deck, inside the ground
BAY = 6.1


def seen(h, gain=1.4):
    """A colour as photographs show it, as the linear light the app takes paint in."""
    c = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); return tuple(min(255, round(255 * gain * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4))) for v in c)


BOARD, BOARD_BLUE, WHITE, CREAM = seen('#b4b7ba'), seen('#8aa2b2'), seen('#e2e1dc', 1.2), seen('#ddd8bd', 1.25)
FRAME, FRAME_BLUE, DOOR, ROOF, ROOF_WHITE = seen('#45494f'), seen('#4a5a68'), seen('#7d8184'), seen('#b3b9bc', 1.3), seen('#e6e8e8', 1.2)
RED, OXIDE, BRICK, STONE, TIMBER = seen('#8f423a'), seen('#744038'), seen('#62504a'), seen('#ab9a80'), seen('#5b4438')
PILE, PILE_WHITE, VOID, SOLAR, SCREEN, STEEL = seen('#8f8675'), seen('#e8e6de', 1.2), seen('#22262a'), seen('#1f2a3a'), seen('#d2d5d6', 1.25), seen('#7f868b')
PANE = '#27313b'


def wall(p, q, z=DECK):
    """The Wall from p to q (local metres), p on the left of someone facing it: u runs from 0 at p."""
    p, q = np.asarray(p, 'f8'), np.asarray(q, 'f8'); w = Wall.__new__(Wall); L = math.dist(p, q); w.U = np.array([*(q - p) / L, 0.])
    w.N = np.array([w.U[1], -w.U[0], 0.]); w.O = np.array([*p, z]); w.L = L; return w


class Shed:
    """A long building's frame: a runs from its shore end's east corner along it, out over the water, and u across it to the west."""
    def __init__(s, p, q, W):
        s.p, s.q = np.array(p, 'f8'), np.array(q, 'f8'); s.L, s.W = math.dist(p, q), W; s.A = (s.q - s.p) / s.L; s.X = np.array([-s.A[1], s.A[0]])
    def at(s, a, u): return s.p + s.A * a + s.X * u
    def east(s, a0=0., a1=None, u=0.): return wall(s.at(a0, u), s.at(s.L if a1 is None else a1, u))
    def west(s, a0=0., a1=None, u=None): u = s.W if u is None else u; return wall(s.at(s.L if a1 is None else a1, u), s.at(a0, u))
    def north(s, a=None): a = s.L if a is None else a; return wall(s.at(a, 0), s.at(a, s.W))
    def south(s, a=0.): return wall(s.at(a, s.W), s.at(a, 0))
    def along(s, m, sec, a0, a1):
        """A closed solid of the section sec, drawn in (u, height), from a0 to a1; a0 may be a function of u, for a skewed end."""
        n = s.north(a1); f = a0 if callable(a0) else (lambda u: np.full(np.shape(u), float(a0)))
        n.relief(m, sec if isinstance(sec, Polygon) else Polygon(sec), 0., lambda u, w: f(u) - a1)
    def slab(s, m, u0, z0, u1, z1, a0, a1, t=.22):
        """A roof sheet over the slope from (u0, z0) to (u1, z1)."""
        s.along(m, [(u0, z0), (u1, z1), (u1, z1 + t), (u0, z0 + t)], a0, a1)
    def roof(s, m, prof, a0, a1, out=.45):
        """Sheets over a profile of (u, height), carried past the eaves."""
        for i, ((u0, z0), (u1, z1)) in enumerate(zip(prof, prof[1:])):
            if u1 - u0 < .05: continue
            g = (z1 - z0) / (u1 - u0)
            if i == 0: u0, z0 = u0 - out, z0 - g * out
            if i == len(prof) - 2: u1, z1 = u1 + out, z1 + g * out
            s.slab(m, u0, z0, u1, z1, a0, a1)
    def block(s, m, u0, u1, a0, a1, z0, z1): s.along(m, rect(u0, z0, u1, z1), a0, a1)
    def hip(s, m, u0, u1, a0, a1, z0, z1):
        """A hipped roof, its ridge along the shed."""
        h = (u1 - u0) / 2; c = (u0 + u1) / 2; r = [(a0, u0), (a1, u0), (a1, u1), (a0, u1)]
        v = np.array([[*s.at(a, u), DECK + z0] for a, u in r] + [[*s.at(a, c), DECK + z1] for a in (a0 + h, a1 - h)])
        m.add(v, wind_outward(v, np.array([[0, 1, 5], [0, 5, 4], [2, 3, 4], [2, 4, 5], [1, 2, 5], [3, 0, 4], [0, 2, 1], [0, 3, 2]])))
    def monitor(s, p, u, a0, a1, ridge, w=3.8, body=CREAM, roof=ROOF, frame=FRAME):
        s.block(p(body), u - w / 2, u + w / 2, a0 + .4, a1 - .4, ridge - 1.6, ridge + .5); s.hip(p(roof), u - w / 2 - .5, u + w / 2 + .5, a0, a1, ridge + .5, ridge + 1.6)
        m = (a0 + a1) / 2; h = (a1 - a0) * .24
        for W in (s.east(0, None, u - w / 2), s.west(0, None, u + w / 2)):
            x0, x1 = (m - h, m + h) if W.U @ [*s.A, 0] > 0 else (s.L - m - h, s.L - m + h); W.relief(p(PANE, GLASS), rect(x0, ridge - .5, x1, ridge + .4), .06, -.05)


def boarded(p, W, u0, u1, board, frame, infill, doors=(), bay=BAY, seed=0, top=12.0):
    """A shed's long wall, from u0 to u1 of the Wall W: posts, rails, two bands of windows with panels between, and doors."""
    R = lambda c, a, b, x, y, d, light=None: W.relief(p(c, light) if light else p(c), rect(a, x, b, y), d, -.05)
    n = max(1, round((u1 - u0) / bay)); b = (u1 - u0) / n
    for lo, hi in ((3.6, 5.3), (top - 2.0, top - .3)): R(PANE, u0, u1, lo, hi, .05, GLASS)
    for z in (3.5, 5.4, 7.4, top - 2.1, top - .15): R(frame, u0, u1, z - .13, z + .13, .14)
    for i in range(n + 1): u = min(max(u0 + i * b, u0 + .2), u1 - .2); R(frame, u - .2, u + .2, FOOT, top, .24)
    for i in range(n):
        c = u0 + (i + .5) * b
        for lo, hi in ((3.63, 5.27), (top - 1.97, top - .28)):
            for x in (c - .24 * b, c + .24 * b): R(infill, x - .07 * b, x + .07 * b, lo, hi, .1)
        if (i * 7 + seed) % 5 in doors: R(DOOR, u0 + i * b + .25, u0 + (i + 1) * b - .25, 0, 3.35, .1)
        else: R(frame, c - .08, c + .08, 5.4, top - 2.1, .1)


def gable(p, W, prof, frame, fill, foot):
    """The timbered gables of an end wall: pale boards between dark battens, under the profile."""
    P = Polygon([(prof[0][0], foot), *prof, (prof[-1][0], foot)]).buffer(-.12).simplify(.03); W.relief(p(fill), P, .08, -.05); u0, u1 = prof[0][0], prof[-1][0]
    for u in np.arange(u0 + 1.1, u1 - .5, 1.1):
        q = P.intersection(rect(u - .07, foot, u + .07, 40))
        if not q.is_empty: W.relief(p(frame), q, .16, -.05)


def flight(p, W, u0, w0, u1, w1, d0, d1, c=FRAME):
    """A steel flight along a wall, from u0 at w0 up to u1 at w1, between d0 and d1 out from it."""
    W.relief(p(c), Polygon([(u0, w0 - .12), (u1, w1 - .12), (u1, w1 + .12), (u0, w0 + .12)]), d1, d0); W.relief(p(c), Polygon([(u0, w0 + .95), (u1, w1 + .95), (u1, w1 + 1.03), (u0, w0 + 1.03)]), d1, d1 - .06)


def landing(p, W, u0, u1, w, d, c=FRAME):
    """A steel landing from the wall out to d, its rail along the outer edge, on two posts."""
    a, b = sorted((u0, u1)); W.relief(p(c), rect(a, w - .15, b, w), d, 0); W.relief(p(c), rect(a, w + .95, b, w + 1.03), d, d - .06)
    for x in (a + .1, b - .1): W.relief(p(c), rect(x - .1, FOOT, x + .1, w + 1), d, d - .2)


TWIN = [(0, 12.0), (7, 16.1), (10.3, 14.2), (13, 15.8), (15.7, 14.2), (19, 16.1), (26, 12.0)]     # 2/3's and 4/5's three peaks


def twin_shed(p, s, skew, monitors, raised, seeds, trim):
    """2/3 or 4/5: skew(u) is where the roof ends at the shore."""
    s.along(p(BOARD), [(0, FOOT), *TWIN, (26, FOOT)], skew, s.L); s.roof(p(ROOF), TWIN, lambda u: skew(np.clip(u, 0, 26)) + .55, s.L + .5)
    e, w, n = s.east(), s.west(), s.north()
    boarded(p, e, 8 if skew(np.array(0.)) >= 0 else 0, s.L, BOARD, FRAME, CREAM, (1, 3), seed=seeds[0]); boarded(p, w, 0, s.L - 7, BOARD, FRAME, CREAM, (0, 2), seed=seeds[1])
    boarded(p, n, 0, 26, BOARD, FRAME, CREAM, bay=6.5); gable(p, n, TWIN, FRAME, CREAM, 12.1)
    for a0, a1 in monitors:
        for u in (7, 19): s.monitor(p, u, a0, a1, 16.1)
    for a0, a1, u0, u1, z in raised:                                     # new halls' roofs, filling the valley between the ridges
        s.along(p(STEEL), [(u0, 14.5), (u1, 14.5), (u1, z), (u0, z)], a0, a1); s.roof(p(ROOF), [(u0, z), ((u0 + u1) / 2, z + .9), (u1, z)], a0 - .3, a1 + .3)
    if trim: w.relief(p(trim), rect(6, 5.15, s.L - 22, 5.4), 1.8, 0); [w.relief(p(FRAME), rect(u - .1, FOOT, u + .1, 5.2), 1.8, 1.6) for u in np.arange(6.2, s.L - 22, BAY * 2)]


def pier_23(p):
    s = Shed((-187.9, 1487.6), (-249.5, 1660.1), 26); skew = lambda u: np.interp(u, [0, 19, 26], [0, -7.6, 6.6])
    twin_shed(p, s, skew, [(3, 10), (15, 22), (41, 54), (102, 115), (157, 170)], [(55, 97, 7.2, 18.8, 16.5)], (0, 3), None)
    e, w, L = s.east(), s.west(), s.L
    for a0, a1, a2 in ((48.2, 60.8, 64.5), (97.3, 109.3, 113.4), (145.8, 158.2, 162.4)): flight(p, w, L - a0, 0, L - a1, 5.4, 1.9, 3.1); landing(p, w, L - a1, L - a2, 5.4, 3.1); landing(p, w, L - a2 + 1.6, L - a2, 5.4, 7.6)
    flight(p, e, 156.0, 0, 170.4, 5.4, 3.6, 4.8); landing(p, e, 170.4, 174.2, 5.4, 4.8)
    for a in (63.5, 112.4): landing(p, e, a - .8, a + .8, 5.4, 5.0)
    for a, u0, z0, u1, z1 in ((21.9, 28.0, 0, 31.5, 1.8), (23.2, 31.5, 1.8, 28.0, 3.6), (21.9, 28.0, 3.6, 31.0, 5.4)): s.along(p(FRAME), Polygon([(u0, z0 - .12), (u1, z1 - .12), (u1, z1 + .12), (u0, z0 + .12)]), a, a + 1.1)
    landing(p, w, L - 21.9, L - 23.0, 5.4, 5.6)


def pier_45(p):
    s = Shed((-279.5, 1425.0), (-345.1, 1612.4), 26); skew = lambda u: np.interp(u, [0, 19, 26], [-17.0, -24.4, -10.6])
    twin_shed(p, s, skew, [(-13, -7), (-2, 4), (26, 40), (75, 88), (123, 136), (172, 185)], [(10, 26, 7.5, 18.5, 16.7), (118, 136, 8.5, 17, 16.6), (136.5, 161, 6.7, 19.3, 17.2)], (2, 1), OXIDE)
    g = (16.1 - 12) / 7; z = lambda u: 12 + g * u + .24                   # solar panels, on the outer slopes and the inner ones
    for a0, a1 in ((5, 24), (40, 72), (89, 121), (137, 168)):
        s.slab(p(SOLAR), 1.2, z(1.2), 4.8, z(4.8), a0, a1, .12); s.slab(p(SOLAR), 21.2, z(4.8), 24.8, z(1.2), a0, a1, .12)
    s.block(p(STEEL), 11, 15, 162, 182, 14.3, 17.0)
    e, w, L = s.east(), s.west(), s.L
    for a0, a1, a2 in ((79.4, 88.1, 92.4), (131.3, 140.9, 143.1), (26.2, 21.4, 20.2)): flight(p, w, L - a0, 0, L - a1, 5.4, 2.7, 3.9); landing(p, w, L - a1, L - a2, 5.4, 3.9)
    for a0, a1, a2 in ((185.7, 181, 189.9), (113.5, 118.4, 109.5)): flight(p, e, a0, 0, a1, 2.7, .7, 1.7); flight(p, e, a1, 2.7, a0, 5.4, 2.0, 3.0); landing(p, e, a0, a2, 5.4, 3.0)
    for a in (92, 108, 186): s.block(p(STEEL), -3.6, 0.1, a, a + 3.4, 0, 9.5); s.block(p(ROOF), -3.8, 0.1, a - .2, a + 3.6, 9.5, 9.8)   # lifts and landings on the east side


def pier_89(p):
    s = Shed((-485.5, 1368.3), (-534.6, 1505.4), 28.2); R = [(0, 12.0), (4.7, 15.9), (9.4, 12.8), (14.1, 15.9), (18.8, 12.8), (23.5, 15.9), (28.2, 12.0)]; N = [(9.4, 15.6), (14.1, 18.7), (18.8, 15.6)]; O = 6.1
    s.along(p(BOARD_BLUE), [(0, 5.2), *R, (28.2, 5.2)], 0, s.L); s.block(p(BOARD_BLUE), 0, 28.2, O, s.L, FOOT, 5.25)
    s.roof(p(ROOF), R, -.8, s.L + .5); s.along(p(BOARD_BLUE), [(9.5, 12.7), (18.7, 12.7), (18.7, 15.6), (14.1, 18.65), (9.5, 15.6)], 0, 23); s.roof(p(ROOF), N, -1.4, 23.3)
    boarded(p, s.east(O), 0, s.L - O, BOARD_BLUE, FRAME_BLUE, CREAM, (1, 4), seed=1); boarded(p, s.west(O), 0, s.L - O, BOARD_BLUE, FRAME_BLUE, CREAM, (0, 2), seed=2)
    n = s.north(); boarded(p, n, 0, 28.2, BOARD_BLUE, FRAME_BLUE, CREAM, bay=7.05); gable(p, n, R, FRAME_BLUE, CREAM, 12.1)
    q = s.south(); q.relief(p(TIMBER, DARK), Polygon([(0, 5.3), *R, (28.2, 5.3)]).buffer(-.1), .1, -.05); q.relief(p(VOID, DARK), Polygon([(9.5, 12.8), *N, (18.7, 12.8)]).buffer(-.2), .14, -.05)
    for u in (0.3, 9.4, 18.8, 27.9): q.relief(p(TIMBER), rect(u - .3, FOOT, u + .3, 12), .3, -.4)
    for u in (0, 18.8): q.relief(p(TIMBER), Polygon([(u + .3, 11.2), (u + 9.1, 11.2), (u + 9.1, 11.7), (u + .3, 11.7)]), 4.2, 0)            # the hoods over the loading doors
    for u0, u1 in ((.6, 9.1), (9.7, 18.5), (19.1, 27.6)): q.relief(p(OXIDE), rect(u0, 5.0, u1, 5.5), .35, -.05); q.relief(p(VOID, DARK), rect(u0 + 1.6, 5.7, u1 - 1.6, 10.4), .16, -.05)
    b = s.south(O); b.relief(p(PANE, GLASS), rect(.5, 0, 27.7, 4.9), .08, -.05)
    for a0, a1 in ((28, 35.5), (71, 78.5), (113.5, 121)):
        for u in (4.7, 14.1, 23.5): s.monitor(p, u, a0, a1, 15.9, w=2.6)
    e = s.east(); e.relief(p(FRAME_BLUE), rect(0, 5.0, s.L, 5.35), 1.5, 0); [e.relief(p(FRAME_BLUE), rect(u - .12, FOOT, u + .12, 5.1), 1.5, 1.25) for u in np.arange(.3, s.L, BAY)]
    [flight(p, e, a, 0, a + 7.2, 5.2, 1.6, 2.8, FRAME_BLUE) for a in (20, 104)]


def flats(p, W, u0, u1, levels, z0, h, frame, bay=3.6, seed=0, out=1.5):
    """Storeys of flats on a wall: dark glass, slabs, and in each bay either a balcony with a pale rail or sliding screens."""
    n = max(1, round((u1 - u0) / bay)); b = (u1 - u0) / n; W.relief(p(PANE, GLASS), rect(u0, z0, u1, z0 + levels * h), .05, -.05)
    for k in range(levels + 1): z = z0 + k * h; W.relief(p(STEEL), rect(u0, z - .14, u1, z + .14), out, 0)
    for i in range(n + 1): u = min(max(u0 + i * b, u0 + .12), u1 - .12); W.relief(p(frame), rect(u - .11, z0, u + .11, z0 + levels * h), out + .08, 0)
    for k in range(levels):
        for i in range(n):
            a, c, z = u0 + i * b + .15, u0 + (i + 1) * b - .15, z0 + k * h; r = (i * 5 + k * 3 + i * i + seed) % 7
            if r < 3: W.relief(p(SCREEN), rect(a, z + .16, c, z + h - .16), out - .02, out - .12)
            elif r < 4: W.relief(p(STEEL), rect(a, z + .16, (a + c) / 2, z + h - .16), out - .02, out - .12)
            if r >= 3: W.relief(p(SCREEN), rect(a, z + .2, c, z + 1.1), out + .02, out - .06)


def pier_67(p):
    s = Shed((-377.2, 1375.7), (-443.8, 1560.7), 26); L = s.L
    s.block(p(FRAME), 1.4, 24.6, .2, L - .2, FOOT, 14.0); s.block(p(PANE, GLASS), 3.6, 22.4, 1.5, L - 3, 14.0, 16.6)
    for W in (s.east(0, None, 1.4), s.west(0, None, 24.6)):
        W.relief(p(PANE, GLASS), rect(.4, 0, L - .4, 4.2), .06, -.05); [W.relief(p(TIMBER), rect(u - .2, 0, u + .2, 4.4), .3, 0) for u in np.linspace(.6, L - .6, 34)]
        flats(p, W, .2, L - .2, 3, 4.6, 3.13, FRAME, 4.0, seed=3 if W.U[1] > 0 else 0)
    for W in (s.north(L - .2), s.south(.2)): flats(p, W, 1.6, 24.4, 3, 4.6, 3.13, FRAME, 4.0, out=.7)
    s.along(p(ROOF), [(2.2, 16.6), (8, 17.5), (18, 17.5), (23.8, 16.6), (23.8, 16.85), (18, 17.8), (8, 17.8), (2.2, 16.85)], .2, L - 1.5)
    for a in (18, 58.5, 98.5, 131.5, 155):
        for da in (-2.6, 2.6):
            for u in (9.6, 14.4): s.block(p(SCREEN), u - .45, u + .45, a + da - .45, a + da + .45, 17.4, 20.2)


def pier_one(p):
    s = Shed((-115.3, 1554.0), (-85.5, 1686.7), 21); R = [(0, 10.3), (5.4, 13.8), (10.6, 11.7), (15.8, 13.8), (21, 10.3)]; L = s.L
    s.along(p(WHITE), [(0, FOOT), *R, (21, FOOT)], 0, L); s.roof(p(ROOF_WHITE), R, .2, L + .3)
    for W in (s.east(), s.west()):
        for lo, hi in ((.4, 3.2), (4.2, 5.2), (6.4, 9.2)): W.relief(p(PANE, GLASS), rect(1, lo, L - 1, hi), .05, -.05)
        for u in np.arange(1, L - 1, 1.55): W.relief(p(WHITE), rect(u - .36, .3, u + .36, 9.3), .1, -.05)
        for u in np.arange(.3, L, BAY): W.relief(p(STEEL), rect(u - .16, FOOT, u + .16, 10.2), .35, -.05)
        for z in (5.5, 10.15): W.relief(p(RED), rect(0, z - .14, L, z + .14), .5, 0)
        W.relief(p(SCREEN), rect(0, 6.0, L, 6.9), .42, .36)
    w = s.west()
    for a in (28, 47, 84, 108): u = L - a; w.relief(p(WHITE), Polygon([(u - 2.8, 10.2), (u + 2.8, 10.2), (u, 12.6)]), .5, -3.4); [w.relief(p(c), Polygon([(u + k * 3.1, 10.1), (u, 12.75), (u, 13.05), (u + k * 3.1, 10.4)]), d1, d0) for k in (-1, 1) for c, d1, d0 in ((ROOF_WHITE, .6, -3.6), (RED, .75, .6))]
    # the tall gable across the middle, standing out toward the road
    c = [(58, FOOT), (68, FOOT), (68, 11.8), (63, 15.2), (58, 11.8)]; E = s.east(); E.relief(p(WHITE), Polygon(c), 6.4, -21.9)
    for k0, k1 in ((57.5, 63), (68.5, 63)): E.relief(p(ROOF_WHITE), Polygon([(k0, 11.55), (k1, 15.25), (k1, 15.5), (k0, 11.8)]), 6.7, -22.3)
    for W, u in ((wall(s.at(0, -6.4), s.at(L, -6.4)), 63), (wall(s.at(L, 21.9), s.at(0, 21.9)), L - 63)):
        W.relief(p(PANE, GLASS), rect(u - 1.7, 5.8, u + 1.7, 9.6), .06, -.05); [W.relief(p(STEEL), rect(u + x - .08, 0, u + x + .08, 11.8), .1, -.05) for x in (-4.6, -3, -1.7, 0, 1.7, 3, 4.6)]
        [W.relief(p(RED), Polygon([(u + k * 5.5, 11.4), (u, 15.1), (u, 15.55), (u + k * 5.5, 11.85)]), .45, -.05) for k in (-1, 1)]
    for a0, a1 in ((23, 33), (90, 100.5)): [s.monitor(p, u, a0, a1, 13.8, w=2.6, body=STEEL, roof=ROOF_WHITE) for u in (5.4, 15.8)]
    n = s.north(); gable(p, n, R, RED, WHITE, 10.4); n.relief(p(PANE, GLASS), rect(1.5, .4, 19.5, 3.2), .06, -.05); n.relief(p(PANE, GLASS), rect(1.5, 6.2, 19.5, 9), .06, -.05); [n.relief(p(WHITE), rect(u - .5, 0, u + .5, 9.4), .12, -.05) for u in np.arange(3, 19, 3)]
    # the dark wing of 2000 at its shore end
    q = [s.at(a, u) for a, u in ((-.1, .3), (-10.8, 5.6), (-12.6, 19.0), (-10.8, 21), (-.1, 21))]; k = wall(q[0], q[1]); k.prism(p(FRAME), [((np.append(x, 0) - [*q[0], 0]) @ k.U, (np.append(x, 0) - [*q[0], 0]) @ k.N) for x in q], FOOT, 13.2)
    for a, b in ((q[1], q[0]), (q[2], q[1]), (q[3], q[2]), (q[4], q[3])):
        W = wall(a, b)
        if W.L < 3: continue
        if (W.O[:2] + W.N[:2] - s.at(-6, 11)) @ W.N[:2] < 0: W = wall(b, a)
        for z in (.4, 3.9, 7.0, 10.1): W.relief(p(PANE, GLASS), rect(.5, z, W.L - .5, z + 2.3), .06, -.05); W.relief(p(STEEL), rect(.2, z - .5, W.L - .2, z + .6 * (z > 1) - .1), .3, 0)


def brick(p, pts, arches=(), top=13.6):
    """The sheds' fronts to Hickson Road along pts, west to east: brick bays with sandstone bands and paired windows, and a pediment
    over a great arch at each distance in arches, measured along the front."""
    s0 = 0.
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        W = wall(a, b); L = W.L; W.relief(p(BRICK), rect(0, FOOT, L, top), .3, -.35); W.relief(p(STONE), rect(0, top, L, top + .22), .45, -.45)
        for z in (.9, 4.9, 9.1, 12.4): W.relief(p(STONE), rect(0, z - .16, L, z + .16), .4, 0)
        mine = [x - s0 for x in arches if s0 <= x < s0 + L]; n = max(1, round(L / 5.2)); d = L / n
        for j in range(n):
            c = (j + .5) * d
            if any(abs(c - x) < 7.6 for x in mine): continue
            for z0, z1 in ((1.4, 4.3), (5.4, 8.5), (9.6, 12.0)):
                for x in (-1, 1): W.relief(p(PANE, GLASS), rect(c + x * .95 - .55, z0, c + x * .95 + .55, z1), .36, 0)
            W.relief(p(BRICK), rect(j * d - .3, FOOT, j * d + .3, top + .5), .6, -.3)
        for x in mine:
            W.relief(p(BRICK), Polygon([(x - 6.8, FOOT), (x + 6.8, FOOT), (x + 6.8, 15.3), (x + 4.9, 15.3), (x, 18.2), (x - 4.9, 15.3), (x - 6.8, 15.3)]), .8, -.8)
            t = np.linspace(0, math.pi, 13); ring = lambda r, z=7.6: [(x + r * math.cos(k), z + r * math.sin(k)) for k in t]
            W.relief(p(STONE), Polygon([(x + 5.2, .2), *ring(5.2), (x - 5.2, .2)]).difference(Polygon([(x + 3.7, .1), *ring(3.7), (x - 3.7, .1)])), .95, 0)
            W.relief(p(VOID, DARK), rect(x - 3.6, 0, x + 3.6, 7.5), .86, 0); W.relief(p(PANE, GLASS), Polygon([(x + 3.6, 7.6), *ring(3.6), (x - 3.6, 7.6)]).buffer(-.02), .86, 0)
            W.relief(p(STONE), rect(x - 6.9, 13.3, x + 6.9, 13.75), 1.0, 0)
        s0 += L


def white_shed(p, h0, h1, r0, r1):
    """A shore shed of 2/3 or 4/5, from its harbour wall h0-h1 (east to west) back to the road r0-r1 (west to east)."""
    W = wall(h0, h1); d = lambda q: float(np.append(np.subtract(q, h0), 0) @ W.N); L = W.L
    f = lambda q: float(np.append(np.subtract(q, h0), 0) @ W.U)
    W.prism(p(BOARD), [(0, 0), (L, 0), (f(r0), d(r0) + .3), (f(r1), d(r1) + .3)], FOOT, 11.8)
    # the roof, a gable whose ends follow the walls
    v = [(0, .4, 11.7), (L, .4, 11.7), (f(r0), d(r0) + .4, 11.7), (f(r1), d(r1) + .4, 11.7), (f(r1) / 2, d(r1) / 2, 15.0), ((L + f(r0)) / 2, d(r0) / 2, 15.0)]
    v = np.array([W.P(u, w, e) for u, e, w in v]); p(ROOF).add(v, wind_outward(v, np.array([[0, 1, 5], [0, 5, 4], [2, 3, 4], [2, 4, 5], [1, 2, 5], [3, 0, 4], [0, 2, 1], [0, 3, 2]])))
    n = max(1, round(L / BAY)); b = L / n
    for z0, z1 in ((.6, 3.0), (4.6, 6.7), (8.4, 10.7)): [W.relief(p(PANE, GLASS), rect((i + .5) * b + x - .75, z0, (i + .5) * b + x + .75, z1), .08, -.05) for i in range(n) for x in (-1.35, 1.35)]
    for i in range(n + 1): u = min(max(i * b, .2), L - .2); W.relief(p(FRAME), rect(u - .18, FOOT, u + .18, 11.7), .22, -.05)
    for z in (3.6, 7.6, 11.5): W.relief(p(FRAME), rect(0, z - .12, L, z + .12), .15, -.05)


def curved_shed(p, h, r, arches, seed):
    """One of the two western shore sheds: harbour side h (east to west), road side r (west to east)."""
    O = wall(h[0], h[1]); f = lambda q: ((np.append(np.subtract(q, h[0]), 0)) @ O.U, (np.append(np.subtract(q, h[0]), 0)) @ O.N); ring = Polygon([f(q) for q in (*h, *r)])
    O.prism(p(FRAME), ring.buffer(-.3, join_style=2), FOOT, 16.4); top = ring.buffer(-2.6, join_style=2); O.prism(p(PANE, GLASS), top, 16.3, 18.8); O.prism(p(ROOF), ring.buffer(-1.5, join_style=2), 18.8, 19.1)
    for i, (a, b) in enumerate(zip(h, h[1:])):
        W = wall(a, b); L = W.L
        if L < 2: continue
        W.relief(p(PANE, GLASS), rect(0, 0, L, 3.8), .02, -.3); flats(p, W, 0, L, 4, 4.0, 3.1, RED, 3.3, seed + i, .9)
        n = max(1, round(L / 5)); W.relief(p(TIMBER), rect(0, 6.4, L, 6.9), 3.6, 3.1)
        for j in range(n): u = (j + .5) * L / n; W.relief(p(TIMBER), rect(u - .22, FOOT, u + .22, 6.5), 3.55, 3.12); W.relief(p(TIMBER), rect(u - .12, 6.45, u + .12, 6.8), 3.2, .5)
    brick(p, r, arches)
    for a, b in ((r[-1], h[0]), (h[-1], r[0])): W = wall(a, b); W.relief(p(BRICK), rect(.3, FOOT, W.L - .3, 15.5), .1, -.4)


# the aprons' edge, from the shore west of 8/9 round every wharf to Pier One: runs of (east, north), each with the level of the ground there
QUAY = [(3.2, [(-525.2, 1373.3), (-570.6, 1501.0), (-532.0, 1514.2), (-472.9, 1349.5)]), (2.6, [(-472.9, 1349.5), (-431.5, 1349.2), (-403.0, 1352.9)]),
        (2.55, [(-407.6, 1364.1), (-475.5, 1557.0), (-442.0, 1570.6), (-430.0, 1543.7), (-369.4, 1376.4)]), (2.6, [(-371.2, 1363.8), (-340.6, 1384.1), (-315.9, 1407.2)]),
        (3.2, [(-313.7, 1418.2), (-381.7, 1612.2), (-343.7, 1625.8), (-283.0, 1452.9), (-273.5, 1442.2)]), (2.8, [(-273.5, 1442.2), (-231.1, 1481.3), (-232.9, 1505.6)]),
        (2.8, [(-232.9, 1505.6), (-285.1, 1657.0), (-247.4, 1671.0), (-186.2, 1499.0)]), (2.9, [(-155.1, 1516.6), (-134.9, 1609.3), (-116.2, 1691.6), (-60.0, 1682.0)])]


def piles(p):
    """The timber under the aprons' edge: a dark hollow, a row of piles before it, and the kerb along the top."""
    for z, line in QUAY:
        for a, b in zip(line, line[1:]):
            W = wall(b, a, 0.); L = W.L; W.relief(p(VOID, DARK), rect(0, -2.5, L, z - .55), .12, -.3); W.relief(p(PILE), rect(0, z - .55, L, z + .1), .3, -.35)
            n = max(1, round(L / 3.4)); white = z == 2.6
            for i in range(n):
                u = (i + .5) * L / n; W.relief(p(PILE), rect(u - .2, -2.5, u + .2, z - .5), .62, .1)
                if white and i % 2: W.relief(p(PILE_WHITE), rect(u - .27, z - .3, u + .27, z + 1.1), .72, .2)


# the outside stairs and landings of 2/3 and 4/5, as OpenStreetMap numbers them: drawn above, so the bake lays no decks for them
STAIR_WAYS = {1383471688, 1383471689, 1383471690, 1383471691, 1383471693, 1383471695, 1383471696, 1383471701, 1383471702, *range(1594573007, 1594573022)}


def walsh_bay():
    out = []
    def part(name, *fns):
        p = Paint(); [f(p) for f in fns]; out.extend(p.models(name))
    part('Pier One', pier_one)
    part('Pier 2/3', pier_23, lambda p: brick(p, [(-203.8, 1473.7), (-187.9, 1487.6), (-190.6, 1495.2)]))
    part('Wharf 4/5', pier_45, lambda p: brick(p, [(-289.2, 1395.5), (-274.4, 1408.4)]))
    part('Walsh Bay shore shed, by 4/5', lambda p: white_shed(p, (-299.7, 1406.4), (-319.9, 1387.3), (-309.4, 1376.3), (-289.2, 1395.5)), lambda p: brick(p, [(-309.4, 1376.3), (-289.2, 1395.5)], [14.5]))
    part('Walsh Bay shore shed', lambda p: white_shed(p, (-215.0, 1485.0), (-274.4, 1428.3), (-269.0, 1413.9), (-203.8, 1473.7)), lambda p: brick(p, [(-274.4, 1408.4), (-222.1, 1455.3), (-203.8, 1473.7)], [72.0]))
    part('The Pier Apartments', pier_67)
    part('Pier 8/9', pier_89)
    part('Walsh Bay shore shed, west', lambda p: curved_shed(p, [(-432.7, 1341.8), (-486.3, 1340.7), (-505.7, 1346.7), (-522.9, 1357.5)], [(-531.9, 1342.0), (-513.6, 1330.2), (-492.5, 1321.7), (-484.2, 1321.7), (-432.6, 1322.5)], [55.0], 2))
    part('Walsh Bay shore shed, middle', lambda p: curved_shed(p, [(-326.9, 1380.5), (-341.5, 1367.6), (-373.2, 1349.8), (-400.0, 1340.2), (-424.5, 1337.7)], [(-424.2, 1322.2), (-398.4, 1324.2), (-371.9, 1332.7), (-362.4, 1336.6), (-331.8, 1355.0), (-316.2, 1369.1)], [45.0], 0))
    part('Walsh Bay wharves', piles)
    return out

