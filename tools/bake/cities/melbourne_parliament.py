"""Parliament House, Melbourne (John Knight, Peter Kerr, 1856-1929): hand-built as painted pieces (cities/painted.py) from the
parts in cities/classical.py.

What it is, from the outside. A Roman Doric front in Grampians sandstone on a bluestone basement, 98 m along Spring Street:
ten fluted columns on pedestals across an open colonnade, at the head of a broad flight of bluestone steps, between two
wings. Each wing's middle breaks forward as a pavilion, a pair of columns set between piers, and carries a tall attic with
a carved panel between two domed blocks. One entablature, with wreaths in its frieze and blocks under its cornice, runs right
round. Cast-iron lamps with globes stand on the steps and the carriageway's balustrades. Behind are the two chambers and the
library under slate, a long east range between two pavilions, and the members' dining rooms at the north-east. Kerr's great
dome was never built.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 812895: the plan to about 0.1 m, and the heights 41.0 m
    AHD (the colonnade's floor), 57.9 (the parapets), 61.0 (the attics), 61.5 (the east pavilions' roofs), 57.0 (the north
    chamber's) and 54.6 (the dining rooms'). It holds scaffolding of its year on the south-west, left out here.
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the building's axis (339.5 degrees): roofs, steps,
    the carriageway. Vicmap's 10 m ground model: Spring Street at 35.0 m AHD.
  Photographs on Wikimedia Commons: "Parliament House Spring Street Melbourne" (the front, nearly square on), "Parliament
    House East Melbourne" (the north wing and steps), "Victorian Parliament viewed from above", "Parliament House Members Dining Room
    Wing" and "Parliament Legislative Assembly Wing".

What is measured and what is read off photographs
  The front's levels are measured on the square-on photograph, scaled by the colonnade's 43.0 m between the wings; they
  put the attic at 60.9 against the survey's 61.0. The steps and lamps are placed from the aerial to about half a metre. The
  east range and the south side appear in no photograph found, so they repeat the front's windows and pilasters. The
  survey gives the south chamber's roof 2.4 m less than the north's; the aerial shows a matching pair, and so they are drawn.
Simplified: the carving (Mackennal's panels are plain slabs with a raised figure or two), the lamps' ironwork, roof plant.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, DARK, LIT, GLASS
from cities.classical import Frame, gon, arch, window

LON, LAT, AXIS = 144.97375, -37.81113, 339.5     # +a north along Spring Street, +b east, away from it
FOOT = 33.0
FLOOR, PED, CAP, FRIEZE, CORN, ROOF, ATTIC, TOP = 41.0, 42.7, 51.3, 52.0, 53.3, 54.2, 57.9, 61.0   # m AHD, foot of the order to the attics' tops
MID = -1.6                                        # the front's centre line, along a
NORTH, SOUTH = (-32.7, -11.0, 19.9, 43.1), (-32.2, -11.1, -45.4, -23.1)
PAVILIONS = [(-35.2, -32.6, 26.0, 35.8), (-34.6, -32.1, -38.9, -29.4)]
TOWERS = [((-16.6, -6.6, 42.0, 45.6), (-16.6, -10.7, 36.5, 45.1)), ((-18.0, -5.1, -48.4, -44.0), (-17.4, -11.6, -47.9, -37.9))]   # the wings' rear corners: the part below the cornice, the storey above
CENTRE, HALL = (-25.4, -10.9, -23.2, 20.0), (-11.0, -3.2, -21.6, 18.1)
CHAMBERS, LIBRARY = [(-3.3, 20.8, 5.8, 18.8), (-3.3, 20.8, -22.7, -9.8)], (-3.3, 20.8, -9.9, 5.9)
EAST, EAST_PAVILIONS = (24.3, 43.0, -11.9, 7.4), [(27.8, 45.0, 7.3, 16.2), (27.8, 44.8, -20.8, -11.8)]
DINING, DINING_BACK = (30.6, 45.4, 16.1, 41.8), (24.3, 30.7, 16.1, 40.7)
COLUMNS = [MID + 4.53 * (i - 4.5) for i in range(10)]

STONE, TRIM, SHADE, SHELTER = '#cabb9a', '#d8caab', '#ab9b7b', '#ad9d7e'     # SHELTER: the colonnade's back wall, always in shade
BLUESTONE, STEP, SLATE, LEAD, COPPER, TIN = '#47484c', '#5c5b5b', '#4b4d54', '#8f9496', '#8f9a86', '#a08d74'
WINDOW, DOOR, IRON, GLOBE = '#27313b', '#3a2a1c', '#22282a', '#fff3d6'


def parliament_house():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.4); s, t, sh, blue, step, slate, lead = (p(c) for c in (STONE, TRIM, SHADE, BLUESTONE, STEP, SLATE, LEAD)); gl = p(WINDOW, GLASS); door = p(DOOR, DARK); iron = p(IRON); globe = p(GLOBE, LIT)
    at = lambda W, u, d=0.0: [float((W.P(u, 0, d) - F.O) @ k) for k in (F.B, F.A)]
    side = lambda q, k: next((W, h) for sd, W, h in F.faces(q) if sd == k)
    def bay(W, u, balcony=True):
        """The front's one window bay: a round arch in heavy voussoirs, and over it a hooded window with a little balcony."""
        window(W, u, PED + .1, 45.9, .78, t, gl, 'arch')
        W.relief(t, arch(u, 44.6, 46.75, 1.55, 9).difference(arch(u, 44.0, 46.3, 1.12, 9)), .13, -.1)
        window(W, u, 48.7, 50.6, .55, t, gl, 'hood')
        if balcony:
            W.box(t, u - 1.1, u + 1.1, 47.65, 47.85, -.1, .62); W.box(t, u - 1.1, u + 1.1, 48.45, 48.6, -.1, .62)
            for i in range(5): x = u - .95 + i * .475; W.box(t, x - .1, x + .1, 47.85, 48.45, .38, .56)
            for e in (-1, 1): W.box(t, u + e * .8 - .13, u + e * .8 + .13, 47.1, 47.65, -.1, .45)
    def pilaster(W, u, r=.62, d=.3):
        W.box(t, u - r - .18, u + r + .18, FLOOR + .1, PED, -.1, d + .2); W.box(s, u - r, u + r, PED, CAP - .55, -.1, d)
        for e in (-.5, 0, .5): W.box(sh, u + e * r - .05, u + e * r + .05, PED + .3, CAP - .75, d - .05, d + .02)       # its flutes
        W.box(t, u - r - .1, u + r + .1, PED, PED + .28, -.1, d + .1); W.box(t, u - r - .16, u + r + .16, CAP - .42, CAP, -.1, d + .16)
    def column(b, a, r=.62, ped=True):
        if ped: F.block(t, (b - .95, b + .95, a - .95, a + .95), FLOOR, PED - .2); F.block(t, (b - 1.05, b + 1.05, a - 1.05, a + 1.05), PED - .2, PED)
        F.plan(t, gon(b, a, r * 1.3, 12), PED, PED + .3); F.doric(s, b, a, r, PED + .3, CAP, 12)
    def wreaths(W, u0, u1, d=.0):
        n = max(1, round((u1 - u0) / 1.55)); st = (u1 - u0) / n
        for i in range(n):
            u = u0 + (i + .5) * st; W.relief(t, Polygon(gon(u, (FRIEZE + CORN) / 2, .47, 8)), d + .1, d - .1); W.relief(sh, Polygon(gon(u, (FRIEZE + CORN) / 2, .22, 6)), d + .15, d - .1)
    def order(q, skip=(), base=True, joints=True):
        """The walls of a part, its bluestone basement and the entablature that runs round everything."""
        F.block(s, q, FOOT, ROOF - .1)
        if base: F.block(blue, q, FOOT, FLOOR - .1, .3); F.block(blue, q, FLOOR - .35, FLOOR + .05, .42); F.block(t, q, FLOOR + .05, FLOOR + .5, .22); F.block(t, q, PED - .25, PED, .14)
        if joints:
            for z in np.arange(PED + .75, CAP - .3, .82): F.block(sh, q, z, z + .06, .015)
        F.block(t, q, CAP, FRIEZE, .22); F.block(t, q, FRIEZE - .14, FRIEZE, .3); F.block(s, q, FRIEZE, CORN, .16); F.cornice(t, q, CORN, ROOF, 1.0, 1.5, skip)
        for sd, W, half in F.faces(q):
            if sd not in skip: wreaths(W, -half, half, .16)
    def attic(q, top=ATTIC, skip=(), panels=2, urns=True):
        """The storey-high parapet over the cornice, in panels, with pairs of urns at its corners."""
        F.block(s, q, ROOF - .1, top - .35, -.15); F.block(t, q, ROOF, ROOF + .6); F.block(t, q, top - .4, top, .12); F.block(lead, q, top - .3, top + .02, -.6)
        for sd, W, half in F.faces(q):
            if sd in skip: continue
            for e in (-1, 1): W.box(t, *sorted((e * (half - 2.5), e * (half + .02))), ROOF + .6, top - .4, -.3, .02)
            n = panels if half > 6 else 1; w = (2 * half - 5) / n
            for i in range(n):
                u = -half + 2.5 + (i + .5) * w; h = min(w / 2 - .5, 1.9)
                if h > .4: W.box(sh, u - h, u + h, ROOF + 1.05, top - .8, -.3, -.1); W.relief(t, Polygon(gon(u, (ROOF + top) / 2 + .1, .62, 8)), .02, -.2); W.box(t, u - h + .2, u + h - .2, (ROOF + top) / 2 + .45, (ROOF + top) / 2 + .65, -.2, -.02)
        if not urns: return
        b0, b1, a0, a1 = q
        for b, x in ((b0 + .8, 1), (b1 - .8, -1)):
            for a, y in ((a0 + .8, 1), (a1 - .8, -1)):
                for db, da in ((0, 0), (1.5 * x, 0), (0, 1.5 * y)): F.block(t, (b + db - .32, b + db + .32, a + da - .32, a + da + .32), top, top + .35); F.urn(t, b + db, a + da, top + .35, 1.15)
    def basement(W, us):
        for u in us:
            for e in (-1, 1): W.box(sh, u + e * .85 - .55, u + e * .85 + .55, 37.0, 39.4, .2, .34); W.box(gl, u + e * .85 - .42, u + e * .85 + .42, 37.15, 39.2, .25, .37)
    # ---------------------------------------------------------------- the wings, their pavilions and rear towers
    for q, v, (low, high), out in ((NORTH, PAVILIONS[0], TOWERS[0], 'N'), (SOUTH, PAVILIONS[1], TOWERS[1], 'S')):
        order(q, skip=('E',)); attic(q, skip=('E',)); W, half = side(q, 'W'); vm = (v[2] + v[3]) / 2; c = -(vm - (q[2] + q[3]) / 2); vh = (v[3] - v[2]) / 2
        for e in (-1, 1):
            bay(W, (c + e * vh + e * (half - 2.6)) / 2); pilaster(W, e * (half - .7)); pilaster(W, e * (half - 2.35)); basement(W, [(c + e * vh + e * half) / 2])
        # the pavilion: a pier and a column each side of a deep bay
        F.block(blue, v, FOOT, FLOOR - .1, .3); F.block(blue, v, FLOOR - .35, FLOOR + .05, .42); F.block(t, v, FLOOR + .05, PED - .2, .1); F.block(t, v, PED - .25, PED, .18)
        P, ph = side(v, 'W'); basement(P, [0])
        for e in (-1, 1):
            x = sorted((e * (ph - 1.45), e * ph)); P.box(s, *x, PED, CAP, -2.6, 0); P.box(t, x[0] - .12, x[1] + .12, CAP - .42, CAP, -2.6, .14); P.box(t, x[0] - .1, x[1] + .1, PED, PED + .28, -2.6, .1)
            for k in (.3, .72, 1.14): y = e * (ph - k); P.box(sh, y - .05, y + .05, PED + .4, CAP - .7, -.05, .02)
            b, a = at(P, e * (ph - 2.3), -.75); column(b, a, .6, ped=False)
        bay(W, c)
        F.block(t, v, CAP, FRIEZE, .22); F.block(t, v, FRIEZE - .14, FRIEZE, .3); F.block(s, v, FRIEZE, CORN, .16); F.cornice(t, v, CORN, ROOF, 1.0, 1.5, ('E',)); wreaths(P, -ph, ph, .16)
        A = (v[0] + .1, v[1] + 1.6, v[2] + .1, v[3] - .1); F.block(t, A, ROOF - .1, ROOF + .75, .1); F.block(s, A, ROOF + .7, 59.6); F.block(t, A, 59.3, 59.75, .15); P, ph = side(A, 'W')
        for e in (-1, 1):                                                          # the attic's two domed blocks
            u0, u1 = sorted((e * (ph - 2.7), e * (ph + .15))); um = (u0 + u1) / 2; P.box(s, u0, u1, ROOF + .75, 59.3, -4.1, .35); P.box(t, u0 - .12, u1 + .12, 58.4, 58.75, -4.2, .47); P.box(t, u0 - .3, u1 + .3, 59.3, 59.75, -4.4, .65)
            for x in (u0 + .4, u1 - .4): P.box(t, x - .28, x + .28, ROOF + 1.1, 58.4, .2, .45)
            b, a = at(P, um, -1.5)
            for z0, z1, r, k in ((59.75, 60.0, 1.75, 1.0), (60.0, 60.55, 1.6, .88), (60.55, 60.88, 1.41, .68), (60.88, TOP, .96, .3)): F.plan(t, gon(b, a, r, 12), z0, z1, taper=k, about=(b, a))
        P.box(sh, -1.75, 1.75, ROOF + 1.0, 58.9, -.1, .04)                         # the carved panel: two seated figures and a standing one
        for u, z, h in ((-.95, 55.4, 2.0), (.15, 55.4, 2.9), (1.0, 55.4, 1.9)): P.relief(t, Polygon([(u - .42, z), (u + .45, z), (u + .3, z + h * .55), (u + .24, z + h * .78), (u - .22, z + h * .78), (u - .34, z + h * .5)]), .22, 0); P.relief(t, Polygon(gon(u, z + h * .9, .2, 6)), .24, 0)
        # the flank: three bays between columns half out of the wall, and the tower at its rear corner
        W, half = side(q, out); w0 = q[0] if out == 'N' else None; b2u = lambda b, W=W: float((F.O + F.B * b - W.O) @ W.U)
        for b in (-29.0, -24.6, -20.2): bay(W, b2u(b)); basement(W, [b2u(b)])
        for b in (-32.0, -18.0): pilaster(W, b2u(b))
        for b in (-26.8, -22.4): x, a = at(W, b2u(b), .2); F.block(t, (x - .8, x + .8, a - .8, a + .8), FLOOR, PED); column(x, a, .56, ped=False)
        order(low, skip=('E', 'S' if out == 'N' else 'N'), joints=True); T, th = side(low, out); n = 2
        for u in (-th / 2 + .2, th / 2 - .2): bay(T, u); basement(T, [u])
        for u in (-th + .7, 0, th - .7): pilaster(T, u)
        F.block(s, high, ROOF - .1, 60.0); F.block(t, high, ROOF, ROOF + .6, .12); F.cornice(t, high, 59.2, 60.0, .5, .9); F.block(t, high, 60.0, 60.8, -.1); F.block(lead, high, 60.6, 60.82, -.5)
        for sd, W2, h2 in F.faces(high):
            for u in ((0,) if h2 < 4 else (-2.4, 2.4)): window(W2, u, 55.8, 58.0, .55, t, gl, 'hood')
            for e in (-1, 1): W2.box(t, *sorted((e * (h2 - .9), e * (h2 + .06))), ROOF + .6, 59.2, -.1, .12)
        for b in high[:2]:
            for a in high[2:]: b_, a_ = b + (.5 if b == high[0] else -.5), a + (.5 if a == high[2] else -.5); F.block(t, (b_ - .35, b_ + .35, a_ - .35, a_ + .35), 60.8, 61.1); F.urn(t, b_, a_, 61.1, 1.1)
        F.block(p(TIN), (q[0] + 2.5, q[1] - 1.5, q[2] + 2, q[3] - 2), ATTIC - .3, ATTIC + .1); bm = q[0] + 13; F.frustum(p(COPPER), (bm - 4.5, bm + 4, vm - 6, vm + 2.5), (bm - 2.5, bm + 2, vm - 4, vm + .5), ATTIC + .1, 60.6)
        for a in (q[2] + 4, q[3] - 8): F.block(s, (q[1] - 5, q[1] - 3.6, a - .8, a + .8), ATTIC, 60.6); F.block(t, (q[1] - 5, q[1] - 3.6, a - .8, a + .8), 60.3, 60.7, .15)
    # ---------------------------------------------------------------- the colonnade, and the hall behind it
    F.block(p(SHELTER), CENTRE, FOOT, CAP + .1); F.block(s, CENTRE, CAP + .05, ATTIC - .3); F.block(step, (-33.4, -25.3, NORTH[2] + .1 - 43.2, NORTH[2] + .1), FOOT, FLOOR); W, half = side((CENTRE[0], CENTRE[1], MID - 21.5, MID + 21.5), 'W')
    for z in np.arange(PED + .75, CAP - .3, .82): F.block(sh, CENTRE, z, z + .06, .015)
    W.box(t, -half, half, FLOOR, FLOOR + .5, -.1, .15); W.box(t, -half, half, 46.95, 47.2, -.1, .2)
    for i in range(9):
        u = (i - 4) * 4.53
        if abs(i - 4) > 1: bay(W, u)
        else:
            W.relief(door, arch(u, FLOOR, 45.6, 1.05, 11), .06, -.1); W.relief(t, arch(u, FLOOR, 46.1, 1.6, 11).difference(arch(u, FLOOR - 1, 45.6, 1.05, 11)), .2, -.1); window(W, u, 48.7, 50.6, .55, t, gl, 'hood'); W.box(t, u - 1.3, u + 1.3, 47.6, 48.5, -.1, .5)
            W.relief(gl, arch(u, 44.6, 45.45, .85, 9), .09, -.1); W.box(t, u - 1.05, u + 1.05, 44.45, 44.62, -.05, .14)
    for a in COLUMNS: column(-30.9, a); pilaster(W, -(a - MID), .55, .5)
    e = (-31.75, -25.3, NORTH[2] - 43.1, NORTH[2] + .1); F.block(s, e, CAP + .02, ROOF - .1); W, half = side(e, 'W'); F.block(t, e, CAP, FRIEZE, .15); W.box(t, -half, half, FRIEZE - .14, FRIEZE, 0, .24); F.block(s, e, FRIEZE, CORN, .1); wreaths(W, -half, half, .1); F.cornice(t, e, CORN, ROOF, 1.0, 1.5, ('N', 'S', 'E'))
    W.box(s, -half, half, ROOF - .1, 55.6, -.9, -.45); W.box(t, -half, half, ROOF, ROOF + .35, -1.0, -.35); W.box(t, -half, half, 55.55, 55.8, -1.05, -.3); F.block(p(TIN), e, ROOF - .05, ROOF + .08, -.3)
    for i, a in enumerate(COLUMNS): u = -(a - MID); W.box(t, u - .5, u + .5, ROOF + .3, 55.95, -1.1, -.22); b, x = at(W, u, -.66); F.urn(t, b, x, 55.95, 1.25)
    W, half = side((CENTRE[0], CENTRE[1], MID - 21.5, MID + 21.5), 'W'); W.box(t, -half, half, ROOF, ROOF + .5, -.1, .12); W.box(t, -half, half, 57.45, ATTIC, -.6, .15)
    for i in range(10):                                                            # the wall over the colonnade's roof
        u = (i - 4.5) * 4.53; W.box(t, u - .7, u + .7, ROOF + .5, ATTIC + .05, -.3, .1)
        if i < 9: W.box(sh, u + 1.1, u + 3.4, 55.2, 57.0, -.1, .03)
        if i not in (3, 4, 5, 6): b, a = at(W, u, -.3); F.block(t, (b - .35, b + .35, a - .35, a + .35), ATTIC, ATTIC + .3); F.urn(t, b, a, ATTIC + .3, 1.2)
    b0, b1, a0, a1 = CENTRE; F.block(lead, CENTRE, ATTIC - .4, ATTIC - .1, -.4); F.frustum(p(COPPER), (b0 + 4, b1 + 1, MID - 8, MID + 8), (b0 + 7, b1 - 1, MID - 6.5, MID + 6.5), ATTIC - .1, 59.4)
    # ---------------------------------------------------------------- the chambers, the library, the east range, the dining rooms
    F.block(s, HALL, FOOT, 52.8); F.block(lead, HALL, 52.7, 52.95, -.3); F.block(t, HALL, 52.4, 52.8, .15)
    for q in CHAMBERS + [LIBRARY]:
        lib = q is LIBRARY; eave, ridge = (56.6, TOP) if lib else (52.8, 57.0); F.block(s if lib else blue, q, FOOT, eave); F.block(t, q, eave - .4, eave, .3); F.hip(slate, tuple(q[i] + (.25 if i % 2 else -.25) for i in range(4)), eave, ridge); W, half = side(q, 'N'); X, xh = side(q, 'S')
        for w in (W, X):
            for i in range(7): u = -half + 2 * half * (i + .5) / 7; window(w, u, eave - 2.6, eave - .9, .8, t, gl, 'plain', bars=False)
        a = (q[2] + q[3]) / 2; F.block(lead, (q[0] + 6.5, q[1] - 6.5, a - .25, a + .25), ridge - .25, ridge + .08)
        if not lib: b = 11.5 if a > 0 else 4; F.block(p(COPPER), (b - 1, b + 1, a - 1, a + 1), ridge - .8, ridge + .7); F.frustum(p(COPPER), (b - 1.3, b + 1.3, a - 1.3, a + 1.3), (b - .1, b + .1, a - .1, a + .1), ridge + .7, ridge + 1.6)
    for q, top in (((20.7, 24.4, -18.6, 15.8), 52.8), ((-3.3, 21.4, 18.7, 24.0), 50.0), ((-3.3, 23.8, -27.7, -22.6), 50.0), ((23.7, 42.6, -27.7, -20.7), 46.0), ((-11.0, -6.7, 21.9, 41.3), 50.0), ((-11.2, -5.3, -44.0, -21.5), 50.0)):
        F.block(s, q, FOOT, top); F.block(blue, q, FOOT, FLOOR, .12); F.block(t, q, top - .35, top, .2); F.block(lead, q, top - .1, top + .05, -.3)
        for sd, W, half in F.faces(q):
            for i in range(int(2 * half // 4)): u = -half + 2 * half * (i + .5) / int(2 * half // 4); window(W, u, 42.6, 45.0, .6, t, gl, 'plain')
    order(EAST, skip=('W', 'N', 'S')); attic(EAST, 56.4, skip=('W', 'N', 'S'), panels=4, urns=False); F.block(p(TIN), EAST, 56.1, 56.45, -1.0); W, half = side(EAST, 'E')
    for i in range(4): u = -half + 2 * half * (i + .5) / 4; bay(W, u); basement(W, [u])
    for i in range(1, 4): pilaster(W, -half + 2 * half * i / 4)
    for q in EAST_PAVILIONS:
        k = 'N' if q[2] > 0 else 'S'; order(q, skip=('W',)); attic(q, 59.0, urns=False); F.hip(p(LEAD), tuple(q[i] + (-1.3 if i % 2 else 1.3) for i in range(4)), 58.9, 61.5)
        W, half = side(q, 'E'); bay(W, 0); basement(W, [0])
        for e in (-1, 1): pilaster(W, e * (half - .7)); pilaster(W, e * (half - 2.3))
        if k == 'S':
            W, half = side(q, k)
            for i in range(4): u = -half + 2 * half * (i + .5) / 4; bay(W, u)
            for i in range(5): pilaster(W, max(-half + .7, min(half - .7, -half + 2 * half * i / 4)))
    # the dining rooms: a lower building with the same order, columns on its garden end
    drop = 1.3; D = F.wall(0, 0, 'N'); G = Frame(LON, LAT, AXIS); G.O = F.O - np.array([0, 0, drop]); G._plan = G.wall(0, 0, 'N'); keep, F = F, G
    order(DINING, skip=('W', 'S')); F.block(t, DINING, ROOF, 55.9, -.5); F.block(lead, DINING, 55.5, 55.92, -1.2)
    for sd, W, half in F.faces(DINING):
        if sd == 'N':
            for u in (-4.3, 0, 4.3): bay(W, u)
            for u in (-6.6, 6.6): pilaster(W, u)
            for u in (-2.15, 2.15): b, a = at(W, u, .2); F.block(t, (b - .8, b + .8, a - .8, a + .8), FLOOR, PED); column(b, a, .56, ped=False)
        if sd == 'E':
            for i in range(5): u = -half + 2 * half * (i + .5) / 5; bay(W, u, i % 2 == 0)
            for i in range(6): pilaster(W, max(-half + .7, min(half - .7, -half + 2 * half * i / 5)))
    F = keep; q = DINING_BACK; F.block(s, q, FOOT, 52.6); F.block(blue, q, FOOT, FLOOR - 1, .12); F.block(t, q, 52.1, 52.6, .15); F.block(lead, q, 52.4, 52.65, -.3); W, half = side(q, 'W')
    for i in range(6): u = -half + 2 * half * (i + .5) / 6; window(W, u, 42.2, 44.6, .6, t, gl, 'hood'); window(W, u, 47.2, 49.4, .6, t, gl, 'hood')
    # the low range in the north court, and the one between them
    q = (-6.6, 24.2, 28.0, 45.2); F.block(s, q, FOOT, 44.2); F.block(blue, q, FOOT, 38.6, .1); F.block(t, q, 43.9, 44.2, .3); F.hip(p('#8d7466'), tuple(q[i] + (.4 if i % 2 else -.4) for i in range(4)), 44.2, 47.2); W, half = side(q, 'N')
    for i in range(9): window(W, -half + 2 * half * (i + .5) / 9, 40.0, 42.6, .6, t, gl, 'plain')
    # ---------------------------------------------------------------- the steps, the carriageway, balustrades and lamps
    n0, n1 = MID - 20.6, MID + 20.6; F.steps(step, -42.0, -33.3, n0, n1, 35.9, FLOOR, 31, 'W', FOOT); F.block(step, (-47.2, -41.9, n0 - 4, n1 + 4), FOOT, 35.9); F.steps(step, -49.8, -47.1, n0 - 2, n1 + 2, 35.0, 35.9, 6, 'W', FOOT)
    def rail(b, a0, a1, z):
        W = F.wall(b, (a0 + a1) / 2, 'W'); half = abs(a1 - a0) / 2; W.box(blue, -half, half, FOOT, z, -.35, .35); W.box(t, -half, half, z, z + .25, -.3, .3); W.box(t, -half, half, z + .95, z + 1.2, -.32, .32); n = max(1, round(2 * half / 4)); st = 2 * half / n
        for i in range(n + 1):
            u = -half + i * st; W.box(t, u - .4, u + .4, z, z + 1.3, -.4, .4)
            for j in range(7 if i < n else 0): x = u + .4 + (st - .8) * (j + .5) / 7; W.box(t, x - .11, x + .11, z + .25, z + .95, -.11, .11)
    def lamp(b, a, z, h=4.0, ped=1.5):
        """A cast-iron standard with one globe over four, on a stone pedestal."""
        F.block(t, (b - .75, b + .75, a - .75, a + .75), z - 2.5, z + ped - .2); F.block(t, (b - .9, b + .9, a - .9, a + .9), z + ped - .2, z + ped); z += ped
        F.plan(iron, gon(b, a, .5, 8), z, z + .45, taper=.5, about=(b, a)); F.plan(iron, gon(b, a, .15, 6), z + .4, z + h - .4, taper=.7, about=(b, a)); F.block(iron, (b - .85, b + .85, a - .05, a + .05), z + h - 1.35, z + h - 1.25); F.block(iron, (b - .05, b + .05, a - .85, a + .85), z + h - 1.35, z + h - 1.25)
        for db, da, y, r in ((0, 0, h - .4, .34), (.8, 0, h - 1.25, .26), (-.8, 0, h - 1.25, .26), (0, .8, h - 1.25, .26), (0, -.8, h - 1.25, .26)):
            F.ball(globe, b + db, a + da, z + y, r); F.plan(iron, gon(b + db, a + da, r * .5, 6), z + y + 1.88 * r, z + y + 2.6 * r, taper=.3, about=(b + db, a + da))
    for e in (-1, 1):
        a = lambda x: MID + e * x
        F.block(blue, (-41.5, -32.5, *sorted((a(20.6), a(25.4)))), FOOT, FLOOR - .2); F.block(blue, (-41.5, -32.5, *sorted((a(20.6), a(25.4)))), FLOOR - .25, FLOOR + .1, .12); W = F.wall(-41.5, a(23.0), 'W'); W.relief(door, arch(0, 35.4, 37.4, .6), .06, -.1)
        rail(-42.2, a(26.2), a(44), 35.7); rail(-49.2, a(25.0), a(42.5), 35.2)
        for b, x, z, k in ((-34.4, 19.7, FLOOR, .4), (-36.2, 10.0, 39.4, .9), (-48.6, 14.5, 35.5, 1.9), (-42.2, 26.2, 35.7, 1.6), (-42.2, 44.0, 35.7, 1.6), (-49.2, 25.0, 35.2, 1.6), (-49.2, 42.5, 35.2, 1.6)): lamp(b, a(x), z, 4.0, k)
    flag = p('#24346e')
    for b, a, z0, z1 in ((-33.4, 30.9, 59.5, 67.5), (-33.0, -34.1, 59.5, 67.5), (-25.0, MID, 57.5, 65.0)): F.plan(t, gon(b, a, .08, 6), z0, z1); W = F.wall(b, a, 225); W.box(flag, .08, 2.1, z1 - 1.3, z1 - .15, -.03, .03)
    return p.models('Parliament House')
