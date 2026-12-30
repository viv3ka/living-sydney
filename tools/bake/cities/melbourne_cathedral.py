"""St Patrick's Cathedral, East Melbourne (William Wardell, 1858-1939): hand-built as painted pieces (cities/painted.py),
because its spires stand behind Parliament House in the view up Bourke Street.

What it is, from the outside. A Gothic Revival cruciform church in near-black bluestone with sandstone dressings, under steep
slate roofs, lying south-west to north-east. A tower stands over the crossing: bluestone to the belfry, then a sandstone
octagon among pinnacles, then a spire. Two lesser towers with spires flank the south-west front. The aisles are buttressed
bay by bay with flying buttresses to the clerestory, and a ring of chapels stands round the apse. The sacristy and the low
Cardinal Knox Centre join it at the east.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 801997: the plan to about 0.1 m, and the levels 43.5 and
    45.5 m AHD (the Knox Centre and sacristy), 53.5 (the aisles' roofs), 72.0 (the front towers) and 80.5 (the crossing tower).
  The cathedral's published heights: the central spire 105 m and the front spires 62 m (Wikipedia, "St Patrick's Cathedral,
    Melbourne").
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the church's axis (46.93 degrees): the bays, the
    chapels' roofs and the pale ridges.
  Photographs on Wikimedia Commons: "St Patrick's Cathedral, Melbourne, northwest view 20230219 1" (square on to the north-west
    transept), "Melbourne StPatrickCathedral" (from the south-east) and "St Patricks Cathedral East Side".

The survey gives 60 m AHD for the main roofs, the photograph's scale between the two spires' known heights gives a ridge near
65, and the steep pitch in every photograph agrees with that, so 65 is used. Levels between the survey's are read off that
photograph, to about a metre. The south-west front, not seen square on, follows the transepts' pattern. Simplified: tracery is
three lights under a round, and the crockets, gargoyles and statues are left out.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as rect
from shapely import union_all
from cities.painted import Paint, DARK, GLASS
from cities.classical import Frame, gon

LON, LAT, AXIS = 144.976416496, -37.810091550, 46.93       # the crossing tower's middle; +a to the apse, +b to the right of that
FOOT, AISLE, AROOF, EAVE, RIDGE = 38.5, 50.6, 53.5, 58.6, 65.0         # m AHD
BLUE, BLUE2, SAND, SAND2, SLATE, LEAD, IRONROOF = '#55534f', '#45443f', '#b99b76', '#a48562', '#5f5355', '#b9bcc0', '#8d9290'
WINDOW = '#2a3038'


def pointed(u, w0, w1, hw, n=6):
    """A pointed opening's outline, from w0 to its point at w1; the arcs spring where an equilateral arch would."""
    s = max(w0 + .1, w1 - 1.732 * hw); t = np.linspace(0, 1, n); x = hw * (2 * np.cos(t * math.pi / 3) - 1); y = s + (w1 - s) * np.sin(t * math.pi / 3) / math.sin(math.pi / 3)
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + a, b) for a, b in zip(x, y)] + [(u - a, b) for a, b in list(zip(x, y))[-2::-1]])


def cathedral():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.4); blue, dark, sand, sand2, slate, lead = (p(c) for c in (BLUE, BLUE2, SAND, SAND2, SLATE, LEAD)); gl = p(WINDOW, GLASS); lou = p('#3b3732', DARK)
    at = lambda W, u, d=0.0: [float((W.P(u, 0, d) - F.O) @ k) for k in (F.B, F.A)]
    octo = lambda b, a, r: gon(b, a, r / math.cos(math.pi / 8), 8)
    def cone(m, b, a, r0, r1, z0, z1, n=8): F.plan(m, gon(b, a, r0 / math.cos(math.pi / n), n), z0, z1, taper=r1 / r0, about=(b, a))
    def pinnacle(m, b, a, z, h, r=.42, cap=None):
        """A square shaft and its spirelet."""
        F.block(m, (b - r, b + r, a - r, a + r), z - .3, z + .42 * h); F.block(cap or m, (b - r - .12, b + r + .12, a - r - .12, a + r + .12), z + .38 * h, z + .46 * h); F.plan(cap or m, gon(b, a, r * 1.25, 4), z + .46 * h, z + h, taper=.06, about=(b, a))
    def opening(W, u, w0, w1, hw, lights=3, fill=None, f=.3):
        """A traceried window in a sandstone frame: its lights, a transom of tracery and a round over them."""
        o = pointed(u, w0, w1, hw); W.relief(sand, pointed(u, w0 - .15, w1 + f * 1.5, hw + f).difference(o), .22, -.1); W.relief(fill or gl, o, .04, -.1)
        for i in range(1, lights): x = u - hw + 2 * hw * i / lights; W.box(sand2, x - .08, x + .08, w0, w1 - 1.25 * hw, 0, .13)
        if hw > 1.6:
            c = w1 - 1.02 * hw; W.relief(sand2, Point(u, c).buffer(.52 * hw, 4).difference(Point(u, c).buffer(.36 * hw, 4)), .13, 0); W.box(sand2, u - hw + .1, u + hw - .1, w1 - 1.72 * hw, w1 - 1.62 * hw, 0, .13)
    def rose(W, u, w, r):
        W.relief(sand, Point(u, w).buffer(r + .4, 5).difference(Point(u, w).buffer(r, 5)), .24, -.1); W.relief(gl, Point(u, w).buffer(r, 5), .04, -.1)
        for i in range(6): t = i * math.pi / 3; W.relief(sand2, Point(u + .62 * r * math.cos(t), w + .62 * r * math.sin(t)).buffer(.36 * r, 3).difference(Point(u + .62 * r * math.cos(t), w + .62 * r * math.sin(t)).buffer(.25 * r, 3)), .13, 0)
    def roof(box4, z0, z1, m=slate, ridge=True):
        b0, b1, a0, a1 = box4
        if b1 - b0 < a1 - a0: c = (b0 + b1) / 2; F.frustum(m, box4, (c - .05, c + .05, a0, a1), z0, z1); q = (c - .16, c + .16, a0, a1)
        else: c = (a0 + a1) / 2; F.frustum(m, box4, (b0, b1, c - .05, c + .05), z0, z1); q = (b0, b1, c - .16, c + .16)
        if ridge: F.block(lead, q, z1 - .15, z1 + .12)
    # ---------------------------------------------------------------- nave, transepts and choir: walls, roofs
    NAVE, TRANS = (-6.25, 6.25, -55.4, 21.2), (-25.4, 25.4, -6.2, 6.2)
    F.block(blue, NAVE, FOOT, EAVE); F.block(blue, TRANS, FOOT, EAVE)
    for q in (NAVE, TRANS): F.block(sand, q, EAVE - .75, EAVE - .2, .22); F.block(sand2, q, EAVE - .2, EAVE + .1, .35)
    roof((-6.6, 6.6, -54.6, 21.2), EAVE, RIDGE); roof((-24.6, 24.6, -6.55, 6.55), EAVE, RIDGE)
    apse = [(6.25, 21.0), (4.9, 24.7), (1.9, 27.0), (-1.9, 27.0), (-4.9, 24.7), (-6.25, 21.0)]
    F.extrude(blue, Polygon(apse), FOOT, EAVE); F.extrude(sand2, Polygon(apse).buffer(.3, join_style='mitre'), EAVE - .3, EAVE + .1)
    F.plan(slate, [(6.6, 20.9), (5.15, 24.9), (2.0, 27.35), (-2.0, 27.35), (-5.15, 24.9), (-6.6, 20.9)], EAVE, RIDGE, taper=.02, about=(0, 21.0))
    # the aisles: lean-to roofs over the outer walls
    def lean(b0, b1, a0, a1, z0, z1, inner):
        """A roof rising from z0 to z1 toward its inner edge: 'b0', 'b1', 'a0' or 'a1'."""
        e = .06; hi = {'b0': (b0, b0 + e, a0, a1), 'b1': (b1 - e, b1, a0, a1), 'a0': (b0, b1, a0, a0 + e), 'a1': (b0, b1, a1 - e, a1)}[inner]; F.frustum(p('#8b9094'), (b0, b1, a0, a1), hi, z0, z1)
    for s in (-1, 1):
        q = tuple(sorted((s * 6, s * 12.55))) + (-48.7, -6); F.block(blue, q, FOOT, AISLE); F.block(sand, q, AISLE - .6, AISLE, .2)
        lean(*q, AISLE - .1, AROOF, 'b0' if s > 0 else 'b1')
        q = tuple(sorted((s * 6, s * 18.6))) + (6, 21.7); F.block(blue, q, FOOT, AISLE); F.block(sand, q, AISLE - .6, AISLE, .2); lean(*q, AISLE - .1, AROOF, 'b0' if s > 0 else 'b1')
        for a0, a1, inn in ((-12.6, -6, 'a1'), (6, 12.6, 'a0')):                          # the transepts' own aisles
            q = tuple(sorted((s * 12.4, s * 25.6))) + (a0, a1); F.block(blue, q, FOOT, AISLE); F.block(sand, q, AISLE - .6, AISLE, .2); lean(*q, AISLE - .1, AROOF, inn)
            W = F.wall(s * 25.6, (a0 + a1) / 2, 'E' if s > 0 else 'W'); opening(W, 0, 43.8, 48.6, 1.0, 2)
            pinnacle(blue, s * 25.2, -12.2 if a0 < 0 else 12.2, AISLE - .5, 7.5, .5)
    # ---------------------------------------------------------------- the nave's bays: aisle and clerestory windows, buttresses and flyers
    bays = np.linspace(-48.2, -12.7, 8); X = lambda b, a, z: F.O + F.B * b + F.A * a + np.array([0, 0, z])
    def butt(s, a, b1, pin=True):
        F.block(blue, tuple(sorted((s * (b1 - .1), s * (b1 + 1.3)))) + (a - .45, a + .45), FOOT, 47.0); F.block(blue, tuple(sorted((s * (b1 - .6), s * (b1 + .75)))) + (a - .42, a + .42), 46.9, AISLE + 1.8)
        F.frustum(blue, tuple(sorted((s * (b1 - .6), s * (b1 + .75)))) + (a - .42, a + .42), tuple(sorted((s * (b1 - .6), s * (b1 - .55)))) + (a - .42, a + .42), AISLE + 1.8, AISLE + 3.0)
        F.block(sand, tuple(sorted((s * 6.2, s * 6.75))) + (a - .3, a + .3), AROOF - .5, EAVE); pinnacle(sand, s * 6.5, a, EAVE, 3.6, .3); blue.beam(X(s * (b1 - .2), a, AISLE + 1.6), X(s * 6.3, a, 56.4), F.A, .45, .6)
    for s in (-1, 1):
        for a in bays[1:-1]: butt(s, a, 12.55)
        for a in (17.0,): butt(s, a, 18.6)
        W, C = F.wall(s * 12.55, 0, 'E' if s > 0 else 'W'), F.wall(s * 6.25, 0, 'E' if s > 0 else 'W')
        for a0, a1 in zip(bays, bays[1:]): u = s * (a0 + a1) / 2; opening(W, u, 43.4, 48.9, 1.15, 3); opening(C, u, 54.3, 57.4, .95, 2)
        W = F.wall(s * 18.6, 0, 'E' if s > 0 else 'W')
        for a in (14.7, 19.4): opening(W, s * a, 43.6, 48.8, 1.0, 2)
        for a in (9.6, 14.6, 19.2): opening(C, s * a, 54.3, 57.4, .95, 2)
        for a in np.linspace(-46, -10, 7):                                                 # the small pale vents along the roofs
            F.block(lead, tuple(sorted((s * 2.7, s * 3.7))) + (a - .3, a + .3), 61.0, 62.7)
        for b in (-20, -14, 14, 20): F.block(lead, (b - .3, b + .3) + tuple(sorted((s * 2.7, s * 3.7))), 61.0, 62.7)
    # ---------------------------------------------------------------- the transepts' fronts and the south-west front
    def front(W, half, top):
        """A gabled front: a door under its own gable, a great window, a string course, a rose in the gable, and turrets."""
        g = Polygon([(-half, EAVE), (half, EAVE), (0, top)]); W.relief(blue, g, .5, -1.0); W.relief(sand, g.difference(Polygon([(-half + .75, EAVE + .4), (half - .75, EAVE + .4), (0, top - 1.0)])), .68, -.9)
        W.box(blue, -half, half, FOOT, EAVE + .1, -.2, .5); W = W.moved(d=.5); W.box(sand, -half, half, EAVE - .3, EAVE + .4, -.1, .3); W.box(sand, -half + .6, half - .6, 46.6, 47.0, -.1, .3)
        opening(W, 0, 47.4, 57.4, 2.7, 5, f=.55); rose(W, 0, EAVE + 2.9, 1.5)
        W.relief(sand, Polygon([(-2.6, FOOT), (2.6, FOOT), (2.6, 45.0), (0, 48.6), (-2.6, 45.0)]).difference(pointed(0, FOOT - 1, 45.4, 1.35)), 1.1, -.1); W.relief(p('#2f4a3a'), pointed(0, FOOT, 44.4, 1.3), .1, -.1)
        F.plan(sand, gon(*at(W, 0, .4), .2, 4), top - .2, top + 1.4)
    for sd, b in (('E', 25.4), ('W', -25.4)):
        front(F.wall(b, 0, sd), 6.2, 66.6)
        for e in (-1, 1):                                                                   # the turrets, square below and eight-sided above
            x, y = b + .1 * (1 if b > 0 else -1), e * 6.6; F.block(blue, (x - 1.15, x + 1.15, y - 1.15, y + 1.15), FOOT, EAVE); F.block(sand, (x - 1.3, x + 1.3, y - 1.3, y + 1.3), EAVE, EAVE + 1.1)
            cone(dark, x, y, .95, .95, EAVE + 1, 66.4); cone(sand2, x, y, 1.12, 1.12, 63.1, 63.4); cone(dark, x, y, 1.1, .05, 66.3, 72.6)
    front(F.wall(0, -55.4, 'S'), 5.4, 66.0)
    # ---------------------------------------------------------------- the two front towers and their spires
    for s in (-1, 1):
        c = (s * 9.3, -52.3); q = (c[0] - 3.45, c[0] + 3.45, c[1] - 3.55, c[1] + 3.55); F.block(blue, q, FOOT, 72.0)
        for z in (47.0, 55.0, 62.2): F.block(sand2, q, z, z + .35, .18)
        for sd, W, half in F.faces(q):
            opening(W, 0, 43.8, 49.6, 1.0, 2); opening(W, 0, 57.0, 60.6, .6, 1)
            W.relief(sand, rect(-2.0, 62.9, 2.0, 70.6), .1, -.1); W = W.moved(d=.1)
            for e in (-1, 1): opening(W, e * 1.0, 63.4, 69.9, .68, 2, lou, .16)
        for x in (-1, 1):
            for y in (-1, 1): bx, ay = c[0] + x * 3.2, c[1] + y * 3.3; F.block(blue, (bx - .75, bx + .75, ay - .75, ay + .75), FOOT, 62.0); F.block(blue, (bx - .55, bx + .55, ay - .55, ay + .55), 61.9, 71.5); pinnacle(sand, bx, ay, 73.4, 5.6, .5)
        F.block(sand, q, 71.6, 72.2, .4); F.block(sand, q, 72.0, 73.6, .1); F.block(sand2, q, 73.4, 73.8, .22)
        cone(sand, *c, 2.9, .12, 73.4, 102.6); cone(sand2, *c, 1.98, 1.92, 83.0, 83.6); F.plan(p('#6f8f7f'), gon(*c, .22, 6), 101.6, 103.6)
        for i in range(4):                                                                  # its lucarnes, low and high
            for z0, h, r in ((73.6, 5.4, 2.55), (88.5, 2.4, 1.35)): W = F.wall(*c, i * 90).moved(d=r); W.relief(sand, pointed(0, z0, z0 + h, .22 * h), .35, -1.2); W.relief(lou, pointed(0, z0 + .2 * h, z0 + .72 * h, .11 * h), .4, .2)
    # ---------------------------------------------------------------- the crossing tower
    q = (-5.6, 5.6, -5.6, 5.6); F.block(blue, q, 50, 81.0)
    for z in (66.6, 70.2): F.block(sand2, q, z, z + .4, .15)
    for sd, W, half in F.faces(q):
        W.relief(sand, rect(-3.9, 71.0, 3.9, 79.8), .1, -.1); X4 = W.moved(d=.1)
        for u in (-2.85, -.95, .95, 2.85): opening(X4, u, 71.6, 78.6, .62, 1, lou, .16)
        W.box(blue, -half, -half + 1.3, 60, 80.6, -.1, .3); W.box(blue, half - 1.3, half, 60, 80.6, -.1, .3)
        for i in range(9): u = -half + (i + .5) * 2 * half / 9; W.box(sand, u - .35, u + .35, 83.4, 84.2, -.5, .1)
    F.block(sand2, q, 80.6, 81.2, .5); F.block(sand, q, 81.0, 83.5, .1); F.block(sand2, q, 83.2, 83.5, .25)
    for x in (-1, 1):
        for y in (-1, 1):
            c = (x * 4.75, y * 4.75); cone(sand, *c, .95, .95, 83, 87.4); cone(sand2, *c, 1.12, 1.12, 87.2, 87.6); cone(sand, *c, .98, .05, 87.5, 93.6)
    cone(sand, 0, 0, 4.35, 4.35, 83.2, 95.4); cone(sand2, 0, 0, 4.6, 4.6, 95.0, 95.5); cone(sand, 0, 0, 3.95, 3.95, 95.4, 98.2); cone(sand2, 0, 0, 4.2, 4.2, 97.9, 98.4)
    for i in range(8):
        W = F.wall(0, 0, i * 45); A = W.moved(d=4.35)
        for u in (-.78, .78): opening(A, u, 85.8, 93.4, .5, 1, p('#4a3a40', GLASS), .12)
        A.relief(sand2, Polygon([(-1.7, 93.4), (1.7, 93.4), (0, 96.6)]), .16, -.5)
        for u in (-.8, .8): W.moved(d=3.95).box(lou, u - .3, u + .3, 96.2, 97.6, -.1, .05)
        t = math.radians(i * 45 + 22.5); r = 4.75; b, a = r * math.sin(t), r * math.cos(t); F.plan(sand, gon(b, a, .36, 4), 83.3, 96.5); F.plan(sand, gon(b, a, .42, 4), 96.4, 101.6, taper=.08, about=(b, a))
        if i % 2 == 0: L = W.moved(d=3.4); L.relief(sand, pointed(0, 98.0, 103.4, 1.0), .45, -1.4); L.relief(lou, pointed(0, 98.6, 101.6, .5), .5, .3); L = W.moved(d=1.6); L.relief(sand, pointed(0, 123.5, 126.4, .5), .3, -.9)
    z0, z1, r0 = 98.2, 145.4, 3.75; R = lambda z: r0 + (.1 - r0) * (z - z0) / (z1 - z0); cone(sand, 0, 0, r0, .1, z0, z1)
    for z in (113.0, 115.6): cone(sand2, 0, 0, R(z) + .09, R(z + .4) + .09, z, z + .4)
    F.plan(p('#6f8f7f'), gon(0, 0, .3, 6), 142.5, 145.6, taper=.5, about=(0, 0)); F.plan(dark, gon(0, 0, .09, 4), 145.4, 147.0)
    # ---------------------------------------------------------------- the ambulatory and its five round chapels
    ring = Polygon([(-15.6, 21.0), (15.6, 21.0), (13.4, 25.5), (9.6, 29.6), (4.6, 32.6), (0, 33.6), (-4.6, 32.6), (-9.6, 29.6), (-13.4, 25.5)]); F.extrude(blue, ring, FOOT, AISLE - .6); F.extrude(sand, ring.buffer(.15, join_style='mitre'), AISLE - 1.1, AISLE - .5)
    F.plan(p('#8b9094'), list(ring.exterior.coords)[:-1], AISLE - .6, AROOF, taper=.42, about=(0, 21.0))
    for b, a, r in ((-13.6, 25.8, 3.0), (-8.5, 32.8, 3.1), (0, 37.4, 3.5), (8.5, 32.8, 3.1), (13.6, 25.8, 3.0)):
        d = math.atan2(b, a - 21.0); cone(blue, b, a, r, r, FOOT, 49.2); cone(sand, b, a, r + .15, r + .15, 48.6, 49.3); cone(slate, b, a, r + .25, .05, 49.2, 54.4); F.plan(lead, gon(b, a, .12, 4), 54.2, 55.6)
        for i in range(8):
            t = math.radians(i * 45); n = (math.sin(t), math.cos(t))
            if n[0] * math.sin(d) + n[1] * math.cos(d) < -.2: continue
            W = F.wall(b + r * n[0], a + r * n[1], i * 45); opening(W, 0, 43.6, 47.9, .55, 1, f=.2); t += math.pi / 8; pinnacle(sand, b + (r + .45) * math.sin(t), a + (r + .45) * math.cos(t), 48.8, 3.8, .3)
            F.plan(blue, gon(b + (r + .45) * math.sin(t), a + (r + .45) * math.cos(t), .62, 4), FOOT, 48.8)
        for i in range(8):                                                                  # the pale hips of its roof
            t = math.radians(i * 45 + 22.5); k = r + .25; lead.beam(X(b + k * 1.082 * math.sin(t), a + k * 1.082 * math.cos(t), 49.25), X(b, a, 54.45), F.A * .9 + F.B * .3, .24, .16)
    # ---------------------------------------------------------------- the sacristy and the Cardinal Knox Centre
    F.block(blue, (22.4, 42.3, 20.5, 35.1), FOOT, 43.6); F.block(sand, (22.4, 42.3, 20.5, 35.1), 43.2, 43.7, .15); F.hip(slate, (22.0, 42.7, 20.1, 35.5), 43.7, 48.4); F.plan(blue, octo(42.4, 31.0, 3.6), FOOT, 43.5); F.plan(slate, octo(42.4, 31.0, 3.8), 43.4, 46.6, taper=.05, about=(42.4, 31.0))
    knox = Polygon([(44.3, 36.0), (86.1, 70.1), (75.0, 83.7), (22.9, 41.2), (23.3, 35.0), (43.5, 35.0)]); F.extrude(p('#8f8b83', DARK), knox, FOOT, 42.7); F.extrude(p('#b3aea3', DARK), knox.buffer(.3, join_style='mitre'), 42.6, 43.4); F.extrude(p(IRONROOF, DARK), knox.buffer(-.4), 43.3, 43.6)
    return p.models("St Patrick's Cathedral")
