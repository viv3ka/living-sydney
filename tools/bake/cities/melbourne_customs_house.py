"""The Immigration Museum, the former Customs House, 400 Flinders Street: hand-built as painted pieces (cities/painted.py).

A long classical house of rendered brick and stone, cream all over: a channelled ground floor on a plinth of pinkish stone, two floors of sash windows
over it, and one entablature with dentils and a plain parapet round the whole. On Flinders Street the middle stands forward in two blocks with
giant corner pilasters, and between them four giant Ionic columns; over the door, on the ledge, stand the royal arms, carved and coloured. The
garden side has a colonnade of eight of the same columns before the Long Room's seven round-headed windows. On Market Street pilasters
part the end windows, which are set back. A glass cafe with a flat metal canopy was added along the garden front when the museum opened.

  Names and dates. A plaque of the National Trust on the building: "completed in 1876 by the Public Works Department incorporating the 1858 building (architects Knight,
  Kemp & Kerr) and a smaller one of 1839". Other accounts name Peter Kerr for the 1850s and J. J. Clark for the 1870s. By a second plaque it reopened, restored, as Parliament
  offices in September 1969, and it has been the Immigration Museum since 1998.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the wall planes, the cornice's reach by level, parapets, raised blocks, roofs, the cafe's canopy, and the side
    walls, whose windows show in its colours: seven on Market Street, two set back at each end and three flush between.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 814997: the plan.
  Wikimedia Commons, for measurement only.
    "IM Shot 1 1 (EDITv2).jpg" (CC BY-SA 4.0), 9,071 pixels wide and upright: every level and width on Flinders Street. Its camera was solved from the survey (rms 19 pixels, 0.1 m),
      and the bands on the wings and on the middle then agree to 0.05 m. The royal arms are traced from it.
    "AUS Melbourne, Central Business District, Market Street 002.jpg" (CC BY-SA 4.0) and "Melbourne Immigration Museum.jpg" (public domain): the garden front's wings, brackets and colonnade.
    "Melbourne Immigration Museum Square.jpg" (public domain), square on: the colonnade's spacing, arches and panels.
    "Immigration Museum, Melbourne.jpg" (CC BY-SA 4.0): the returns of the middle, the Market Street corner, the flagpoles.
    "Daryl Jackson addition to the Immigration museum 13042011712.jpg" (CC BY-SA 3.0): the cafe.

The arms are those of the United Kingdom as used in Queen Victoria's reign: England's three lions in two quarters, Scotland's lion and Ireland's harp, within the Garter;
the lion and the chained unicorn; the helm with its mantling; DIEU ET MON DROIT on the scroll. They are drawn in the colours of the recent photograph;
an earlier one shows them darker.

How sure. Measured to about 0.1 m: Flinders Street. To about 0.3 m: the garden front and the Market Street corner. Likely: the middle of Market Street, from the survey's colours; how far the
walls stand behind both sets of columns (1 m). A guess: the William Street side, drawn with Market Street's seven windows and no recess, since no photograph shows it; the two windows behind the front's
banners, drawn as the one between them; the night, which has no photograph: the walls stand dark and the windows are lit. Left out: banners, signs, hedges, and the link building beside the cafe.

Not yet drawn: the building of 1858 and how it grew into this one.
"""
import math
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import Paint, CHANNELLED, DENTILS250, DARK, GLASS, CLEAR, LIT
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, stroke
from cities.melbourne_gpo import arch, rim
from cities.sydney_landmarks import UP

AT = (144.960403, -37.819133); AXIS = 339.93                       # +a from Flinders Street to the garden, +b to Market Street
S, MID, BLK, N, COL = -13.35, -16.97, -17.12, 16.38, 14.5           # the planes of the south wings, the south middle's entablature, its blocks, the north wings, the colonnade's entablature
W0, E0, WP, EP = -26.1, 26.15, -26.5, 26.6                           # the sides' planes, at the corners and where they stand forward (a from P0 to P1)
P0, P1, BW0, BW1, BE0, BE1, NW, NE = -11.2, 13.7, -10.88, -6.05, 6.2, 11.05, -13.3, 13.5
PLAN = [(W0, S), (BW0, S), (BW0, BLK), (BW1, BLK), (BW1, MID), (BE0, MID), (BE0, BLK), (BE1, BLK), (BE1, S), (E0, S), (E0, P0), (EP, P0), (EP, P1), (E0, P1), (E0, N), (NE, N), (NE, COL), (NW, COL), (NW, N),
        (W0, N), (W0, P1), (WP, P1), (WP, P0), (W0, P0)]
SIDE = (-9.0, -5.6, -1.45, 1.23, 3.95, 8.07, 11.5)                    # the seven windows' middles on the long sides
COLS = [s * v - .1 for s in (-1, 1) for v in (2.17, 5.42, 8.67, 11.92)]  # the garden front's columns
LETTERS = {'I': [[(.5, 0), (.5, 1)]], 'M': [[(.06, 0), (.16, 1), (.5, .25), (.84, 1), (.94, 0)]], 'G': [[(.95, .85), (.7, 1), (.35, 1), (.05, .7), (.05, .3), (.35, 0), (.7, 0), (.95, .15), (.95, .48), (.62, .48)]], 'R': [[(.1, 0), (.1, 1), (.65, 1), (.85, .85), (.85, .65), (.65, .5), (.1, .5)], [(.5, .5), (.92, 0)]],
    'A': [[(.02, 0), (.5, 1), (.98, 0)], [(.2, .32), (.8, .32)]], 'T': [[(.5, 0), (.5, 1)], [(.02, 1), (.98, 1)]], 'O': [[(.35, 0), (.05, .3), (.05, .7), (.35, 1), (.65, 1), (.95, .7), (.95, .3), (.65, 0), (.35, 0)]], 'N': [[(.08, 0), (.08, 1), (.92, 0), (.92, 1)]],
    'U': [[(.08, 1), (.08, .3), (.3, 0), (.7, 0), (.92, .3), (.92, 1)]], 'S': [[(.9, .88), (.65, 1), (.3, 1), (.1, .8), (.2, .58), (.8, .42), (.9, .2), (.7, 0), (.35, 0), (.08, .12)]], 'E': [[(.85, 1), (.1, 1), (.1, 0), (.85, 0)], [(.1, .52), (.7, .52)]], 'D': [[(.1, 0), (.1, 1), (.55, 1), (.9, .7), (.9, .3), (.55, 0), (.1, 0)]],
    'H': [[(.08, 0), (.08, 1)], [(.92, 0), (.92, 1)], [(.08, .5), (.92, .5)]], 'Q': [[(.35, 0), (.05, .3), (.05, .7), (.35, 1), (.65, 1), (.95, .7), (.95, .3), (.65, 0), (.35, 0)], [(.6, .25), (1, -.05)]], 'L': [[(.1, 1), (.1, 0), (.85, 0)]], 'Y': [[(.05, 1), (.5, .5), (.95, 1)], [(.5, .5), (.5, 0)]], 'P': [[(.1, 0), (.1, 1), (.65, 1), (.88, .8), (.88, .65), (.65, .47), (.1, .47)]]}
WIDE = {'I': .3, 'M': 1.05, 'O': .92, 'G': .82, 'N': .82, 'E': .62, 'S': .62, 'T': .72, 'R': .72, 'L': .6, 'P': .66}


def immigration_museum():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    st, rust, teeth, pink, blue, iron = p('#d9cfb6', DARK), p('#d6ccb3', CHANNELLED), p('#d9cfb6', DENTILS250), p('#a88f7d', DARK), p('#55524f', DARK), p('#46605a', DARK)
    glass, hall, sash, door, green, roof, metal, pane, ink, globe = p('#38464b', GLASS), p('#3a474a', GLASS), p('#22383a', DARK), p('#5d2f26', DARK), p('#1f4a41', DARK), p('#99958d', DARK), p('#55585b', DARK), p('#9fc4bd', CLEAR), p('#3b4046', DARK), p('#fbf3dc', LIT)
    gold, silver, mane, red, navy, teal, white = p('#d8b052', DARK), p('#c9c8c6', DARK), p('#a87c2c', DARK), p('#b32a30', DARK), p('#2b3358', DARK), p('#1f8072', DARK), p('#e9e0cb', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z

    def belt(m, plan, prof):
        """A moulding round the whole plan, an edge at a time, its ends mitred: prof, four (out, level) points going round."""
        n = len(plan); nor = []
        for i in range(n): (x0, y0), (x1, y1) = plan[i], plan[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); nor.append(((y1 - y0) / L, (x0 - x1) / L))
        R = [[at(plan[i][0] + (nor[i - 1][0] + nor[i][0]) * o, plan[i][1] + (nor[i - 1][1] + nor[i][1]) * o, z) for o, z in prof] for i in range(n)]
        for i in range(n): loft(m, [R[i], R[(i + 1) % n]])
    def run(W, m, u0, u1, prof, e0=0, e1=0): loft(m, [[W.P(u, z, o) for u, (o, z) in ((u0 - e0 * max(o, 0), (o, z)) for o, z in prof)], [W.P(u, z, o) for u, (o, z) in ((u1 + e1 * max(o, 0), (o, z)) for o, z in prof)]])
    band = lambda z0, z1, o0, o1=None, i=-.3: [(i, z0), (o0, z0), (o0 if o1 is None else o1, z1), (i, z1)]
    def cap(W, m, u, prof, back=-.05):
        """A block about u whose half width and reach change with its height: prof, (half width, out, level)."""
        loft(m, [[W.P(u - h, z, back), W.P(u + h, z, back), W.P(u + h, z, d), W.P(u - h, z, d)] for h, d, z in prof])
    def wall(W, m, u0, u1, z0, z1, rows, d=0.0, deep=.5):
        """A wall in blocks round its openings. rows, from the foot up: (the openings' middles, sill, head, half width)."""
        z = z0
        for us, lo, hi, hw in rows:
            if lo > z + .01: W.box(m, u0, u1, z, lo, d - deep, d)
            x = u0
            for u in sorted(us): W.box(m, x, u - hw, lo, hi, d - deep, d); x = u + hw
            W.box(m, x, u1, lo, hi, d - deep, d); z = hi
        if z1 > z + .01: W.box(m, u0, u1, z, z1, d - deep, d)
    def light(W, u, hw, z0, z1, d, g=None, meet=None):
        """A sash window: the glass, its frame and its meeting rail."""
        W.box(g or glass, u - hw, u + hw, z0, z1, d - .4, d)
        for a, b, c, e in ((u - hw, u - hw + .07, z0, z1), (u + hw - .07, u + hw, z0, z1), (u - hw + .07, u + hw - .07, z1 - .07, z1), (u - hw + .07, u + hw - .07, z0, z0 + .1)): W.box(sash, a, b, c, e, d - .1, d + .07)
        z = meet or (z0 + z1) / 2; W.box(sash, u - hw + .07, u + hw - .07, z - .03, z + .03, d - .1, d + .05)
    def surround(W, u, hw, z0, z1, d=0.0):
        """The moulded frame round a window, with ears at its head."""
        for o, w in ((.3, .05), (.15, .09)): W.relief(st, Polygon([(u - hw - o, z0), (u - hw, z0), (u - hw, z1), (u + hw, z1), (u + hw, z0), (u + hw + o, z0), (u + hw + o, z1 - .18)] + ([(u + hw + o + .07, z1 - .18), (u + hw + o + .07, z1 + o), (u - hw - o - .07, z1 + o), (u - hw - o - .07, z1 - .18)] if o == .3 else [(u + hw + o, z1 + o), (u - hw - o, z1 + o)]) + [(u - hw - o, z1 - .18)]), d + w, d - .1)
    CONSOLE = [(0, 11.42), (.08, 11.38), (.13, 11.46), (.11, 11.62), (.07, 11.78), (.1, 12.02), (.19, 12.24), (.28, 12.36), (.3, 12.5), (.26, 12.58), (0, 12.58)]
    def first(W, us, d=0.0, brackets=False, hw=.53, top=12.0):
        for u in us:
            light(W, u, hw, 9.24, top, d - .3); surround(W, u, hw, 9.19, top, d)
            cap(W, st, u, ((hw + .36, d + .06, top + .3), (hw + .36, d + .06, top + .62), (hw + .5, d + .17, top + .64), (hw + .55, d + .2, top + .68)), d - .05); cap(W, st, u, ((hw + .7, d + .34, top + .68), (hw + .7, d + .34, top + .76), (hw + .78, d + .42, top + .86)), d - .05)
            if brackets:
                for e in (-1, 1): X = W.moved(u=u + e * (hw + .43), d=d, turn=90); X.relief(st, Polygon([(x - .04 if x == 0 else x, z + top - 12) for x, z in CONSOLE]), .085, -.085); cap(W, st, u + e * (hw + .43), ((.02, d + .05, top - .78), (.07, d + .1, top - .66), (.05, d + .07, top - .58)), d - .04)
    def second(W, us, d=0.0, hw=.53, z0=14.5, z1=16.72):
        for u in us: light(W, u, hw, z0, z1, d - .3); surround(W, u, hw, z0 - .1, z1, d); cap(W, st, u, ((hw + .33, d + .1, z1 + .15), (hw + .37, d + .15, z1 + .25)), d - .05)
    def upper(W, u0, u1, us, brackets=False, d=0.0, e0=0, e1=0, deep=.5):
        """The two floors over the ledge: wall, windows, the sill's string and the string between."""
        wall(W, st, u0, u1, 8.42, 17.5, [(us, 9.24, 12.0, .53), (us, 14.5, 16.72, .53)] if us else [], d, deep); first(W, us, d, brackets); second(W, us, d); strings(W, u0, u1, d, e0, e1)
    def strings(W, u0, u1, d=0.0, e0=0, e1=0, z=0.0):
        X = W.moved(d=d)
        for pr in (band(8.42, 8.5, .1), band(8.98, 9.19, .07, .16), band(13.88 + z, 14.14 + z, .05), band(14.14 + z, 14.39 + z, .12, .25)): run(X, st, u0, u1, pr, e0, e1)
    def ground(W, u0, u1, us, sill=4.6, door=None):
        """The channelled ground floor, its windows set in plain recesses between the piers."""
        wall(W, rust, u0, u1, 4.33, 7.08, [(us, 4.5, 7.07, .78)] if us else [])
        for u in us:
            for e in (-1, 1): W.box(st, *sorted((u + e * .52, u + e * .8)), sill - .15, 7.1, -.5, -.22)
            W.box(st, u - .52, u + .52, 6.79, 7.1, -.5, -.22); W.box(st, u - .8, u + .8, sill - .2, sill, -.5, -.12); light(W, u, .52, sill, 6.79, -.46)
        if door is not None: W.box(sash, door - .5, door + .5, 3.95, 5.9, -.5, -.2); W.box(ink, door - .78, door + .78, 3.9, 4.0, -.3, .25)
    def column(W, u, d, r, z0=8.42, z1=17.5):
        """A giant Ionic column, plain-shafted, its capital's scrolls rolled back over the shaft."""
        t = (np.arange(18) + .5) * 2 * math.pi / 18; R = lambda q, z: [W.P(u + q * math.cos(x), z, d + q * math.sin(x)) for x in t]; k = r / .46
        W.box(st, u - .66 * k, u + .66 * k, z0, z0 + .2, d - .66 * k, d + .66 * k)
        loft(st, [R(q * k, z) for q, z in ((.62, z0 + .2), (.66, z0 + .27), (.62, z0 + .35), (.55, z0 + .39), (.55, z0 + .43), (.59, z0 + .48), (.56, z0 + .54), (.48, z0 + .6), (.46, z0 + .72))])
        loft(st, [R(q * k, z) for q, z in ((.46, z0 + .72), (.455, z0 + 3.2), (.43, z0 + 5.8), (.395, 16.76))]); loft(st, [R(q * k, z) for q, z in ((.43, 16.74), (.43, 16.8), (.4, 16.83), (.46, 17.06), (.52, 17.26))])
        for e in (-1, 1):
            x = u + e * .5 * k; G = lambda q, n=12: Polygon(gon(x, 17.06, q * k, n))
            W.relief(st, G(.28), d + .5 * k, d + .16); W.relief(st, G(.28), d - .16, d - .5 * k); W.relief(st, G(.21, 10), d + .2, d - .2)          # the roll, drawn in at its waist
            W.relief(st, G(.28).difference(G(.21)), d + .54 * k, d + .45 * k); W.relief(st, G(.15, 10).difference(G(.085, 10)), d + .53 * k, d + .45 * k); W.relief(st, G(.04, 6), d + .55 * k, d + .45 * k)
        W.box(st, u - .5 * k, u + .5 * k, 17.14, 17.34, d - .5 * k, d + .5 * k); W.box(st, u - .6 * k, u + .6 * k, 17.24, 17.32, d - .47 * k, d + .47 * k); cap(W, st, u, ((.58 * k, d + .56 * k, 17.32), (.64 * k, d + .62 * k, 17.38), (.64 * k, d + .62 * k, 17.44)), d - .6 * k); W.box(st, u - .45, u + .45, 17.4, 17.58, d - .45, d + .44)
    def anta(W, u, hw=.46, d=0.0, back=-.5):
        """A giant square pilaster with its moulded foot and head."""
        W.box(st, u - hw, u + hw, 8.42, 17.5, back, d)
        cap(W, st, u, ((hw + .14, d + .14, 8.42), (hw + .14, d + .14, 8.62)), back); cap(W, st, u, ((hw + .13, d + .13, 8.62), (hw + .13, d + .13, 8.76), (hw + .05, d + .05, 8.84), (hw + .07, d + .07, 8.92), (hw + .01, d + .01, 9.02)), back)
        cap(W, st, u, ((hw + .02, d + .02, 16.98), (hw + .05, d + .05, 17.02), (hw + .05, d + .05, 17.1)), back); cap(W, st, u, ((hw + .05, d + .05, 17.14), (hw + .15, d + .15, 17.28), (hw + .15, d + .15, 17.42)), back)

    # ---- the plain body, and the slabs that carry the ledge, the frieze and the roofs
    for q, z in (((-25.25, 25.05, -12.5, 12.2), 19.2), ((-10.1, 10.25, -15.1, -12.4), 19.2), ((-25.25, -14.1, 12.0, 15.5), 19.2), ((14.3, 25.3, 12.0, 15.5), 19.2)): F.block(st, q, 1.5, z)
    BASE = [(W0 - .06, S - .1), (BW0 - .25, S - .1), (BW0 - .25, BLK - .28), (BW1 + .05, BLK - .28), (BW1 + .05, MID - .28), (BE0 - .05, MID - .28), (BE0 - .05, BLK - .28), (BE1 + .25, BLK - .28), (BE1 + .25, S - .1), (E0 + .1, S - .1), (E0 + .1, P0 - .1), (EP + .1, P0 - .1), (EP + .1, P1 + .1), (E0 + .1, P1 + .1), (E0 + .1, N + .08),
            (NE - .1, N + .08), (NE - .1, COL + .15), (NW + .1, COL + .15), (NW + .1, N + .08), (W0 - .06, N + .08), (W0 - .06, P1 + .1), (WP - .1, P1 + .1), (WP - .1, P0 - .1), (W0 - .06, P0 - .1)]
    def slabs(q, z0, z1):
        """The plan's rectangles from one level to another."""
        b = [x for x, _ in q]; a = [y for _, y in q]
        for r in ((b[0], b[9], a[0], a[16]), (b[21], b[0], a[22], a[21]), (b[9], b[11], a[11], a[12]), (b[1], b[8], a[4], a[0]), (b[1], b[3], a[2], a[4]), (b[6], b[8], a[6], a[4]), (b[0], b[17], a[16], a[14]), (b[15], b[9], a[16], a[14])): F.block(st, r, z0, z1)
    slabs(BASE, 7.08, 8.4); slabs(PLAN, 17.5, 19.25)
    for pr in (band(7.4, 7.47, .03), band(7.47, 7.56, .07), band(8.0, 8.12, .05, .16), band(8.12, 8.3, .3), band(8.3, 8.42, .36, .3)): belt(st, BASE, pr)
    for pr in (band(17.5, 17.68, .03), band(17.68, 17.87, .065), band(17.87, 18.02, .1), band(18.02, 18.16, .12, .24), band(18.7, 18.92, .05, .15)): belt(st, PLAN, pr)
    belt(teeth, PLAN, band(18.92, 19.14, .27)); belt(st, PLAN, band(19.14, 19.25, .33)); belt(st, PLAN, band(19.25, 19.45, .68)); belt(st, PLAN, band(19.45, 19.78, .7, .92)); belt(st, PLAN, [(-.5, 19.6), (-.1, 19.6), (-.1, 20.72), (-.5, 20.72)])

    # ---- the plinth: two courses of pinkish stone on Flinders Street, where the ground is lower; rendered elsewhere
    for o, z in ((.1, 3.91), (.04, 4.33)):
        for r in ((W0 - .06, E0 + .1, S - .1, P0 - .15), (BW0 - .25, BW1 + .05, BLK - .28, S), (BE0 - .05, BE1 + .25, BLK - .28, S)): F.block(pink, (r[0] - o, r[1] + o, r[2] - o, r[3]), 1.6, z)
    for r in ((WP - .14, EP + .14, P0 - .14, P1 + .14), (W0 - .1, E0 + .14, P1, COL + .19), (W0 - .1, NW + .14, COL, N + .12), (NE - .14, E0 + .14, COL, N + .12)): F.block(st, r, 1.6, 4.32)

    # ---- Flinders Street: the wings, then the middle
    SW = F.wall(0, S, 'S'); SB = F.wall(0, S - .1, 'S'); ww, we = [-23.05, -19.95, -16.85, -13.73], [14.05, 17.1, 20.15, 23.17]
    upper(SW, W0, BW0 + .5, ww, e0=1); upper(SW, BE1 - .5, E0, we, e1=1); ground(SB, W0 - .06, BW0, ww); ground(SB, BE1, E0 + .1, we)
    FB = F.wall(0, BLK, 'S'); GB = F.wall(0, BLK - .28, 'S'); GM = F.wall(0, MID - .28, 'S'); RM = F.wall(0, -15.95, 'S')
    for u0, u1, c in ((BW0, BW1, -8.6), (BE0, BE1, 8.65)):
        anta(FB, u0 + .46); anta(FB, u1 - .46); wall(FB, st, u0 + .9, u1 - .9, 8.42, 17.5, [([c], 9.23, 11.95, .53), ([c], 14.4, 16.5, .53)], -.14, .45); first(FB, [c], -.14, True, top=11.95); second(FB, [c], -.14, z0=14.4, z1=16.5); strings(FB, u0 + .9, u1 - .9, -.14, z=-.1)
        FB.relief(st, rect(c - .78, 13.0, c + .78, 13.62).difference(rect(c - .67, 13.11, c + .67, 13.51)), -.09, -.2); ground(GB, u0 - (.25 if c < 0 else -.05), u1 + (.25 if c > 0 else .05), [c])
        out = -1 if c < 0 else 1; X = F.wall(u0 if c < 0 else u1, 0, 'W' if c < 0 else 'E'); Y = F.wall(u0 - .25 if c < 0 else u1 + .25, 0, 'W' if c < 0 else 'E')                                # the returns, each with a window to a floor
        v = sorted((out * BLK, out * S)); w = out * -15.02; anta(X, out * (BLK + .46), d=.02); q = (v[0] if out < 0 else v[0] + .9, v[1] - .9 if out < 0 else v[1])
        wall(X, st, *q, 8.42, 17.5, [([w], 9.24, 12.0, .53), ([w], 14.5, 16.72, .53)], -.1, .45); first(X, [w], -.1, True); second(X, [w], -.1); strings(X, *q, -.1)
        ground(Y, *sorted((out * (BLK - .28), out * S)), [w])
        Z = F.wall(u1 if c < 0 else u0, 0, 'E' if c < 0 else 'W'); Z.box(st, *sorted((-out * BLK, -out * -15.9)), 8.42, 17.5, -.5, 0)                                                                           # the side toward the columns
    cs = [.08 - 5.07, .08 - 1.67, .08 + 1.67, .08 + 5.07]; ms = [-3.3, .08, 3.46]
    wall(RM, st, BW1 - .1, BE0 + .1, 8.42, 17.5, [(ms, 9.23, 11.92, .55), (ms, 14.26, 16.31, .53)]); first(RM, ms, hw=.55, top=11.92); second(RM, ms, z0=14.26, z1=16.31); strings(RM, BW1, BE0, z=-.24)
    for u in cs: column(RM, u, .5, .46)
    for e, u in ((1, BW1), (-1, BE0)): RM.box(st, *sorted((u, u + e * .18)), 8.42, 17.5, 0, .62)
    wall(GM, rust, BW1, BE0, 4.33, 7.08, [(ms, 4.34, 7.07, 1.03)]); wall(GM, pink, BW1, BE0, 1.6, 4.33, [(ms, 3.62, 4.32, 1.03)], .04, .5)
    for i, u in enumerate(ms):                                                                                                     # the three doors under their lights
        m = green if i == 2 else door
        for e in (-1, 1): GM.box(st, *sorted((u + e * .81, u + e * 1.05)), 4.3, 7.1, -.6, -.25); GM.box(blue, *sorted((u + e * .81, u + e * 1.05)), 3.5, 4.3, -.6, -.22); GM.box(green, *sorted((u + e * .68, u + e * .81)), 3.62, 6.85, -.7, -.4)
        GM.box(st, u - .81, u + .81, 6.85, 7.1, -.6, -.25); GM.box(green, u - .68, u + .68, 5.95, 6.2, -.7, -.38); GM.box(green, u - .68, u + .68, 6.75, 6.85, -.7, -.4); GM.box(hall, u - .68, u + .68, 6.2, 6.75, -.9, -.5); GM.box(m, u - .68, u + .68, 3.62, 5.95, -.9, -.55)
        for e in (-1, 1):
            a, b = sorted((u + e * .08, u + e * .6)); GM.box(m, a, b, 3.75, 4.3, -.56, -.5)
            if i < 2: GM.box(hall, a + .05, b - .05, 4.6, 5.75, -.58, -.53)
            else: GM.box(m, a, b, 4.45, 5.8, -.56, -.5)
        GM.box(ink, u - .01, u + .01, 3.62, 5.95, -.56, -.53)
    x = -4.4; total = sum(WIDE.get(c, .78) * .5 + .085 for c in 'IMMIGRATIONMUSEUM') + .28; k = 8.73 / total                     # the name, in dark letters on the frieze
    for c in 'IMMIGRATION MUSEUM':
        if c == ' ': x += .28 * k; continue
        w = WIDE.get(c, .78) * .5; F.wall(0, MID, 'S').relief(ink, unary_union([LineString([(x + a * w, 18.215 + b * .41) for a, b in s]).buffer(.04, cap_style='square', join_style='mitre') for s in LETTERS[c]]).simplify(.002), .06, -.05); x += (w + .085) * k
    # the raised blocks at its ends and the steps of the parapet between, with the flagpoles behind
    A = F.wall(0, MID + .02, 'S')
    for u0, u1 in ((BW0 - .1, BW1 - .1), (BE0 + .1, BE1 + .12)):
        F.block(st, (u0 + .08, u1 - .08, BLK + .08, -12.35), 19.5, 22.34); F.block(st, (u0 - .05, u1 + .05, BLK - .1, -12.3), 19.6, 20.5)
        for b in (u0 + .45, u1 - .45): F.block(st, (b - .46, b + .46, BLK - .04, BLK + .9), 20.6, 22.34); F.block(st, (b - .46, b + .46, -13.25, -12.27), 20.6, 22.34)
        D = F.wall(0, BLK + .08, 'S'); c = (u0 + u1) / 2; D.relief(st, rect(u0 + .9, 20.6, u1 - .9, 22.34).difference(rect(u0 + 1.2, 20.8, u1 - 1.2, 21.84)), .06, -.1)
        for o, z0, z1 in ((.07, 22.3, 22.4), (.16, 22.4, 22.5), (.27, 22.5, 22.77)): F.block(st, (u0 - o, u1 + o, BLK - o, -12.3 + o), z0, z1)
        for b in (u0 + .45, u1 - .45): F.block(st, (b - .7, b + .7, BLK - .34, BLK + 1.0), 22.5, 22.8)
        F.plan(white, gon((u0 + u1) / 2, -13.6, .07, 6), 22.0, 29.8, .5); F.ball(white, (u0 + u1) / 2, -13.6, 29.85, .12)
    A.box(st, BW1 - .2, BE0 + .2, 19.5, 21.41, -.55, 0); A.box(st, -2.04, 2.2, 21.3, 21.78, -.6, .04); A.box(st, -1.92, 2.08, 21.7, 22.1, -.55, 0); A.box(st, -2.04, 2.2, 19.6, 20.55, -.5, .05)

    # ---- the royal arms on the ledge, traced: px on the crop to metres
    V = F.wall(.08, -17.25, 'S'); V.box(st, -1.0, 1.01, 8.36, 8.67, -.25, .17); q = lambda x, y: ((x - 727) / 557.8, 8.65 + (1262 - y) / 557.8); pg = lambda pts: Polygon([q(*v) for v in pts]); flip = lambda pts: [(1454 - x, y) for x, y in pts]
    ell = lambda rx, ry, cy=840, n=24: Polygon([q(727 + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]); line = lambda pts, w: LineString([q(*v) for v in pts]).buffer(w / 1115.6, quad_segs=2).simplify(.003)
    put = lambda m, g, f, b: V.relief(m, g, f, b)
    put(gold, pg([(330, 765), (440, 745), (500, 790), (545, 850), (580, 870), (595, 900), (560, 925), (530, 905), (500, 850), (470, 830), (455, 870), (380, 925), (385, 960), (370, 1010), (375, 1045), (410, 1050), (450, 1030), (475, 1035), (440, 1065), (380, 1075), (360, 1050), (330, 990), (300, 960), (280, 1020), (240, 1080), (215, 1110), (205, 1160), (240, 1170), (245, 1195), (180, 1195), (170, 1120), (195, 1060), (220, 1000), (195, 940), (230, 890), (290, 830)]), .1, -.08)
    put(mane, pg([(320, 495), (355, 478), (420, 462), (425, 490), (450, 520), (462, 560), (440, 600), (480, 640), (520, 690), (505, 740), (440, 752), (400, 775), (330, 768), (305, 740), (300, 680), (285, 610), (290, 550)]), .17, -.08); put(gold, pg([(385, 500), (425, 492), (450, 520), (462, 560), (438, 598), (395, 590), (372, 545)]), .23, .1); put(gold, pg([(235, 890), (295, 835), (380, 800), (440, 850), (370, 915), (300, 950), (230, 945)]), .15, .05)
    put(gold, line([(205, 925), (150, 965), (95, 965), (70, 920), (85, 880), (150, 845), (200, 810), (212, 775), (185, 740)], 20), .05, -.05); put(gold, pg([(170, 728), (200, 745), (225, 790), (200, 800), (175, 770)]), .07, -.05)
    put(silver, pg([(960, 770), (1040, 790), (1110, 760), (1130, 820), (1200, 880), (1260, 900), (1270, 960), (1240, 1000), (1270, 1060), (1285, 1100), (1280, 1160), (1255, 1195), (1215, 1195), (1245, 1150), (1240, 1090), (1180, 1020), (1150, 985), (1120, 1000), (1110, 1040), (1095, 1075), (1070, 1045), (990, 1085), (1000, 1050), (1060, 1030), (1055, 960), (1035, 880), (990, 830), (930, 870), (890, 890), (880, 850), (940, 800)]), .1, -.08)
    put(silver, pg([(1005, 540), (1050, 500), (1095, 470), (1130, 500), (1150, 540), (1160, 590), (1155, 650), (1120, 720), (1110, 800), (1040, 792), (960, 772), (945, 720), (985, 650), (1040, 590), (1045, 560), (1020, 590), (990, 600), (975, 575)]), .17, -.08); put(silver, pg([(1030, 860), (1100, 800), (1180, 875), (1255, 905), (1240, 985), (1130, 950), (1060, 920)]), .15, .05)
    put(ink, pg([(398, 516), (412, 512), (416, 522), (402, 526)]).union(pg([(428, 566), (458, 562), (455, 574), (430, 576)])), .24, .15); put(ink, pg([(1022, 534), (1036, 528), (1038, 538), (1026, 542)]), .18, .1)
    put(gold, pg([(935, 458), (1052, 498), (1040, 518)]), .13, .05); put(gold, pg([(1095, 468), (1133, 498), (1153, 540), (1166, 600), (1152, 655), (1122, 625), (1108, 540)]), .2, .1); put(gold, pg([(975, 672), (1085, 705), (1118, 688), (1120, 718), (1090, 742), (965, 698)]), .2, .1)
    put(silver, line([(1250, 920), (1310, 970), (1360, 940), (1365, 880), (1310, 830), (1240, 790), (1225, 750), (1275, 725)], 18), .05, -.05); put(ink, line([(1145, 915), (1200, 900), (1265, 905), (1275, 1010)], 10), .17, .05)
    put(gold, ell(208, 242), .12, -.08); put(navy, ell(198, 232).difference(ell(154, 190, 836)), .15, .05); put(gold, ell(154, 190, 836).difference(ell(140, 177, 830)), .17, .05)
    sh = ell(141, 178, 830); q4 = lambda x0, y0, x1, y1: sh.intersection(Polygon([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)])); put(red, q4(560, 640, 719, 818), .155, .05); put(gold, q4(735, 640, 900, 818), .155, .05); put(navy, q4(560, 834, 719, 1020), .155, .05); put(red, q4(735, 834, 900, 1020), .155, .05); put(gold, q4(719, 640, 735, 1020), .17, .05); put(gold, q4(560, 818, 719, 834), .17, .05); put(gold, q4(735, 818, 900, 834), .17, .05)
    beast = [(-42, 6), (-38, -10), (-24, -14), (-16, -6), (20, -8), (34, -16), (40, -12), (28, 0), (30, 14), (20, 14), (16, 4), (-10, 5), (-14, 15), (-24, 15), (-24, 4)]                                # a lion walking, as on England's quarters
    for x, y0 in ((652, 715), (795, 875)):
        for i in range(3): put(gold, pg([(x + (i == 0 and x < 700) * 12 + a * .95, y0 + 38 * i + b) for a, b in beast]), .18, .1)
    put(red, pg([(772, 712), (790, 700), (806, 714), (800, 735), (822, 742), (816, 758), (838, 776), (826, 800), (812, 784), (800, 802), (784, 796), (792, 770), (770, 772), (784, 752), (766, 744), (784, 736)]), .18, .1)      # Scotland's lion, rearing
    put(gold, pg([(640, 850), (700, 845), (706, 870), (694, 965), (676, 965), (632, 900)]).difference(pg([(655, 872), (688, 866), (682, 935), (645, 890)])), .18, .1)                                                       # Ireland's harp
    word = 'HONISOITQUIMALYPENSE'
    for i, c in enumerate(word):                                                                                                   # the Garter's words, clockwise from the lower left
        t = math.radians(218 - i * 256 / (len(word) - 1)); cx, cy = q(727 + 176 * math.cos(t), 838 - 211 * math.sin(t)); [put(white, affinity.translate(affinity.rotate(LineString([((a - .5) * .045, (b - .5) * .058) for a, b in l]).buffer(.0065, cap_style='flat', join_style='bevel').simplify(.002), math.degrees(t) - 90, origin=(0, 0)), cx, cy), .17, .12) for l in LETTERS[c]]
    put(white, pg([(700, 540), (755, 540), (775, 580), (820, 606), (640, 606), (680, 580)]), .15, -.05); put(gold, pg([(680, 438), (772, 438), (786, 500), (760, 548), (692, 548), (670, 500)]), .22, -.05); leaf = [(495, 520), (515, 480), (550, 468), (560, 445), (600, 445), (612, 422), (650, 425), (682, 452), (676, 500), (650, 520), (640, 550), (610, 570), (600, 530), (560, 545), (545, 520)]; put(gold, pg(leaf), .12, -.03); put(gold, pg(flip(leaf)), .12, -.03)
    for x in (702, 718, 734, 750): put(ink, pg([(x - 4, 445), (x + 4, 445), (x + 4, 495), (x - 4, 495)]), .235, .15)
    put(gold, pg([(640, 345), (650, 325), (700, 335), (702, 290), (692, 265), (700, 240), (752, 240), (757, 280), (748, 335), (800, 325), (812, 350), (795, 380), (775, 440), (680, 440), (660, 380)]), .14, -.03); put(red, pg([(664, 352), (700, 345), (752, 345), (790, 352), (772, 395), (682, 395)]), .16, .1); put(ink, line([(708, 248), (745, 280)], 6).union(line([(745, 248), (708, 280)], 6)), .155, .1)
    arm = [(172, 1205), (245, 1205), (310, 1222), (370, 1180), (425, 1105), (500, 1058), (590, 1045), (660, 1085), (692, 1150), (670, 1225), (600, 1262), (530, 1250), (490, 1215), (430, 1225), (340, 1262), (230, 1262), (172, 1255)]; eye = [(588 + 42 * math.cos(t), 1152 + 42 * math.sin(t)) for t in np.arange(10) * math.pi / 5]
    for f in (lambda v: v, flip): put(teal, pg(f(arm)).difference(pg(f(eye))), .12, -.08); put(ink, pg(f(eye)), .04, -.05); put(teal, line(f([(588, 1110), (555, 1140), (572, 1180), (605, 1172), (600, 1145)]), 14), .11, .0); put(navy, pg(f([(250, 1182), (355, 1176), (352, 1222), (300, 1216), (262, 1200)])), .15, .05)
    put(navy, pg([(355, 1180), (490, 1158), (500, 1205), (560, 1195), (620, 1165), (727, 1196), (835, 1165), (895, 1195), (955, 1158), (1130, 1182), (1125, 1226), (960, 1206), (880, 1240), (727, 1250), (575, 1240), (495, 1206), (350, 1230)]), .17, .05)
    for s, x0, x1, y0, y1 in (('DIEU', 372, 480, 1215, 1185), ('ET', 605, 655, 1198, 1212), ('MON', 758, 862, 1226, 1206), ('DROIT', 980, 1118, 1190, 1212)):
        for i, c in enumerate(s): r = i / (len(s) - 1); cx, cy = q(x0 + (x1 - x0) * r, y0 + (y1 - y0) * r); put(white, unary_union([LineString([(cx + (a - .5) * .05, cy + (b - .5) * .062) for a, b in z]).buffer(.007, cap_style='square', join_style='mitre') for z in LETTERS[c]]).simplify(.002), .19, .14)
    put(red, Polygon([(a, b) for a, b in gon(*q(530, 1002), .05, 8)]), .16, .02); put(white, Polygon(gon(*q(530, 1002), .02, 6)), .18, .1); put(teal, pg([(490, 1040), (505, 960), (540, 930), (560, 980), (560, 1040)]), .1, -.03); put(teal, pg([(905, 1040), (925, 930), (945, 920), (975, 975), (965, 1040)]), .1, -.03)

    # ---- Market Street: pilasters, and windows set back between the end ones; William Street plain
    E, EQ, G = F.wall(EP, 0, 'E'), F.wall(E0, 0, 'E'), F.wall(EP + .1, 0, 'E'); piers = [-10.72, -7.28, -3.9, 6.36, 9.78, 13.2]
    for c in piers: anta(E, c, .47, back=-.9)
    for a, b, u in ((piers[0], piers[1], SIDE[0]), (piers[1], piers[2], SIDE[1]), (piers[3], piers[4], SIDE[5]), (piers[4], piers[5], SIDE[6])): upper(E, a + .4, b - .4, [u], d=-.7, deep=.45)
    upper(E, piers[2] + .4, piers[3] - .4, list(SIDE[2:5]), d=-.1); upper(EQ, S, P0 + .2, [], e0=1); upper(EQ, P1 - .2, N, [], e1=1)
    ground(G, P0 - .1, P1 + .1, list(SIDE)); ground(F.wall(E0 + .1, 0, 'E'), S - .1, P0, []); ground(F.wall(E0 + .1, 0, 'E'), P1, N + .08, [])
    WQ, WW = F.wall(W0, 0, 'W'), F.wall(WP, 0, 'W'); ws = [-v for v in SIDE]
    upper(WW, -P1, -P0, ws, e0=1, e1=1); upper(WQ, -P0 - .2, -S, [], e1=1); upper(WQ, -N, -P1 + .2, [], e0=1); ground(F.wall(WP - .1, 0, 'W'), -P1 - .1, -P0 + .1, ws); ground(F.wall(W0 - .06, 0, 'W'), -P0, -S + .1, []); ground(F.wall(W0 - .06, 0, 'W'), -N - .08, -P1, [])

    # ---- the garden front: the wings, and the colonnade before the Long Room
    NN, NB = F.wall(0, N, 'N'), F.wall(0, N + .08, 'N'); ne, nw = [-23.3, -19.85, -16.4], [16.4, 19.85, 23.3]
    upper(NN, -E0, -NE, ne, True, e0=1, e1=1); upper(NN, -NW, -W0, nw, True, e0=1, e1=1); ground(NB, -E0 - .1, -NE + .1, ne, door=-16.4); ground(NB, -NW - .1, -W0 + .06, nw)
    for X, a, b, e0, e1 in ((F.wall(NE, 0, 'W'), -N, -12.9, 1, 0), (F.wall(NW, 0, 'E'), 12.9, N, 0, 1)): wall(X, st, a, b, 8.42, 17.5, []); strings(X, a, b, 0, e0, e1); wall(X.moved(d=.1), rust, a - .05 * e0, b + .05 * e1, 4.33, 7.08, [])
    L = F.wall(0, 13.05, 'N'); u0, u1 = -NE, -NW; us = [.1 + s * v for v in (0, 3.8, 7.05, 10.3) for s in ((-1, 1) if v else (1,))]; us = [-u for u in us]                                # the Long Room's wall
    wall(L, st, u0, u1, 8.42, 17.5, [(us, 9.85, 14.2, .78)])
    for u in us:
        L.relief(st, rect(u - .79, 13.3, u + .79, 14.21).difference(arch(u, 12, 13.32, .78, 11)), 0, -.5); light(L, u, .78, 9.85, 14.15, -.35, hall, 11.7); L.box(sash, u - .71, u + .71, 13.22, 13.34, -.45, -.27)
        L.relief(st, rim(u, 13.32, .8, 1.06, 13), .08, -.1); L.relief(st, rim(u, 13.32, .98, 1.06, 13), .13, .02); L.box(st, u - .95, u + .95, 9.65, 9.85, -.3, .06)
        h = 1.15 if abs(u + .1) < .2 else .62; L.relief(st, rect(u - h, 14.9, u + h, 16.1).difference(rect(u - h + .12, 15.02, u + h - .12, 15.98)), .05, -.1)
    o = sorted(us); gaps = [(u0, o[0] - .78)] + [(a + .78, b - .78) for a, b in zip(o, o[1:])] + [(o[-1] + .78, u1)]
    for a, b in gaps: L.box(st, a, b, 12.68, 12.98, -.2, .07); L.box(st, a, b, 12.98, 13.3, -.2, .13); L.box(st, a, b, 12.62, 12.7, -.2, .11)
    for z, d in ((9.02, .16), (8.5, .1)): run(L, st, u0, u1, band(z, z + .17, d))
    for b in COLS: column(L, -b, .88, .46)
    for u in (u0 + .25, u1 - .25): L.box(st, u - .25, u + .25, 8.42, 17.5, -.2, 1.25); L.box(st, u - .3, u + .3, 16.98, 17.42, -.2, 1.33); L.box(st, u - .3, u + .3, 8.42, 9.0, -.2, 1.33)
    GN = F.wall(0, COL + .15, 'N'); ground(GN, u0 - .05, u1 + .05, us)
    # the cafe: glass walls, a flat metal canopy on tapering struts
    c0, c1, ca = -12.1, 12.3, 18.75; F.block(pane, (c0, c1, ca - .03, ca + .03), 4.0, 7.55)
    for b in (c0, c1): F.block(pane, (b - .03, b + .03, COL + .2, ca - .05), 4.0, 7.55)
    F.block(pane, (c0, c1, COL + .2, ca - .05), 7.6, 7.66); F.block(metal, (c0 - .05, c1 + .05, ca - .08, ca + .08), 7.55, 7.75); loft(metal, [[at(b, a, z) for a, z in ((15.3, 8.35), (20.65, 8.68), (20.65, 8.8), (15.3, 8.5))] for b in (c0 + .2, c1 - .1)])
    for i in range(9):
        b = c0 + (c1 - c0) * i / 8; F.block(metal, (b - .05, b + .05, ca - .1, ca + .1), 3.9, 7.6)
        if i < 8: b += (c1 - c0) / 16; loft(metal, [[at(b + x, ca + y, z) for x, y in ((-r, -r), (r, -r), (r, r), (-r, r))] for r, z in ((.04, 6.9), (.11, 8.4))]); F.wall(b, 0, 'E').relief(metal, Polygon([(16.0, 8.36), (ca, 8.25), (20.4, 8.62), (20.4, 8.68), (ca, 8.58), (16.0, 8.42)]), .05, -.05)

    # ---- the roofs, in grey metal behind the parapet
    F.block(roof, (W0 + .4, E0 - .4, S + .45, COL - .45), 19.0, 19.3); F.block(roof, (W0 + .4, NW - .4, COL - .5, N - .45), 19.0, 19.3); F.block(roof, (NE + .4, E0 - .4, COL - .5, N - .45), 19.0, 19.3); F.block(roof, (BW0 + .4, BE1 - .4, MID + .5, S + .6), 19.0, 19.3)
    F.frustum(roof, (-14.0, 13.6, -2.8, 14.0), (-9.4, 9.1, 3.6, 6.4), 20.2, 23.95); F.block(st, (-13.9, 13.5, -2.75, 13.9), 19.2, 20.2)
    for b0, b1 in ((-25.5, -14.3), (13.9, 25.6)): F.frustum(roof, (b0, b1, -4.0, 15.7), (b0 + 4.6, b1 - 4.6, 1.5, 10.5), 19.5, 21.2); F.frustum(roof, (b0, b1, S + .6, -4.4), (b0 + 3, b1 - 3, -9.0, -8.6), 19.3, 20.1)
    F.frustum(roof, (-12.0, -2.8, -16.2, -2.9), (-7.5, -7.3, -12.5, -6.0), 19.3, 21.9); F.frustum(roof, (-2.6, 11.0, -16.2, -2.9), (3.0, 6.0, -11.0, -7.0), 19.3, 20.2)

    # ---- the steps, the piers with their lamps, and the iron fence on its bluestone wall
    F.steps(blue, -6.05, 6.25, -21.0, -18.6, 2.35, 3.62, 8, 'S', 1.6); F.block(blue, (-6.05, 6.25, -18.6, -17.1), 1.6, 3.62)
    for b in (-5.95, 6.15): F.block(blue, (b - .3, b + .3, -19.0, -18.4), 1.6, 4.72); F.block(blue, (b - .4, b + .4, -19.1, -18.3), 4.72, 4.92)
    for b in (-10.75, -6.4, 6.56, 10.91):
        F.block(blue, (b - .36, b + .36, -21.36, -20.64), 1.6, 4.72); F.block(blue, (b - .42, b + .42, -21.42, -20.58), 1.6, 2.95)
        loft(blue, [[at(b + i * r, -21 + j * r, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((.36, 4.72), (.52, 4.86), (.52, 4.95), (.3, 5.07))]); loft(iron, [[at(x, y, z) for x, y in gon(b, -21, r, 8)] for r, z in ((.27, 5.05), (.22, 5.2), (.1, 5.3), (.13, 5.42), (.075, 5.52), (.06, 5.78), (.15, 5.86), (.15, 5.9))])
        loft(globe, [[at(x, y, z) for x, y in gon(b, -21, r, 10)] for r, z in ((.1, 5.9), (.2, 6.0), (.22, 6.1), (.18, 6.22), (.07, 6.3))])
        for s in range(4): t = s * math.pi / 2 + .785; q0 = at(b + .2 * math.cos(t), -21 + .2 * math.sin(t), 0); F.block(iron, (b + .24 * math.cos(t) - .04, b + .24 * math.cos(t) + .04, -21 + .24 * math.sin(t) - .04, -21 + .24 * math.sin(t) + .04), 5.07, 5.32)
    H = F.wall(0, -21, 'S')
    for u0, u1 in ((-27.0, -11.1), (-10.4, -6.75), (6.9, 10.55), (11.25, 27.6)):
        H.box(blue, u0, u1, 1.6, 2.72, -.28, .28); H.box(blue, u0, u1, 2.72, 3.04, -.2, .2); H.box(iron, u0, u1, 3.16, 3.2, -.02, .02); H.box(iron, u0, u1, 3.88, 3.93, -.02, .02); n = max(1, round((u1 - u0) / .91)); s = (u1 - u0) / n
        for i in range(n + 1):
            u = u0 + i * s; H.box(iron, u - .025, u + .025, 3.0, 4.0, -.025, .025); H.relief(iron, Polygon([(u - .05, 4.0), (u + .05, 4.0), (u + .07, 4.07), (u, 4.2), (u - .07, 4.07)]), .02, -.02)
            if i < n: H.relief(iron, stroke((u + .04, 3.2), (u + s - .04, 3.88), .03), .012, -.012); H.relief(iron, stroke((u + .04, 3.88), (u + s - .04, 3.2), .03), .006, -.018); c = u + s / 2; H.relief(iron, Polygon(gon(c, 3.54, .2, 8)).difference(Polygon(gon(c, 3.54, .165, 8))), .018, -.01)
    return p.models('Immigration Museum')
