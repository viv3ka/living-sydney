"""Three buildings that face Parliament House, Melbourne, across Spring Street: hand-built as painted pieces (cities/painted.py)
from the parts in cities/classical.py, because they fill the view from its steps and the foreground of every view of it.

The Princess Theatre (William Pitt, 1886): cream render, three mansard towers under iron crowns, the middle one behind a
pediment with a gilded figure; glazed winter gardens between them; an iron and glass canopy; and the plain fly tower behind.
The Hotel Windsor (Charles Webb, 1884 and 1888): five storeys round two courts, its lower three on Spring Street open in arcades,
two towers with belvederes and mansard caps at the middle, a taller pavilion at each end, and the plain north wing of about 1960.
The Old Treasury (J. J. Clark, 1858-62): a sandstone palazzo of three storeys, five arched bays recessed behind columns at
the middle, over a broad flight of steps at the head of Collins Street.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 809046, 811750 and 818568: the plans to about 0.1 m, and
    the levels 48.0, 49.5, 51.5 and 57.5 m AHD (the theatre's front, auditorium, side range and fly tower), 47.6, 58.9 and 70.6 (the
    Windsor's arcades, roofs and towers) and 51.0 (the Treasury's ridge).
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to Spring Street (339.5 degrees): roofs, courts, chimneys
    and the Treasury's steps.
  Photographs on Wikimedia Commons: "Melbourne Princess Theatre Feb 2013" (square on), "Hotel Windsor", "The Hotel Windsor,
    Melbourne, Australia", and for the Treasury "Old Treasury Building, Melbourne - www.joyofmuseums.com - exterior 2" and
    "Old Treasury Building facade", the architect's elevation.

Levels between the survey's are read off the square-on photograph and the elevation, scaled to the surveyed widths, to about
0.3 m on those two; the Windsor's are divided by its storeys, to about half a metre. The backs of all three are plain, with
windows where storeys want them: they are guesses. Simplified: ornament is blocks and mouldings, and the statuary simple shapes.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, DARK, GLASS, LIT, ellipse
from cities.classical import Frame, gon, arch, window

AXIS = 339.5                                              # +a north-north-west along Spring Street, +b toward Parliament House
WINDOW = '#2b333a'


def _opening(W, u, w0, w1, hw, trim, glass, f=.18, d=0.0, n=7):
    """A round-headed window in a plain architrave with a keystone and a sill."""
    W.relief(trim, arch(u, w0, w1 + f, hw + f, n).difference(arch(u, w0 - 1, w1, hw, n)), d + .14, d - .1); W.relief(glass, arch(u, w0, w1, hw, n), d + .04, d - .1); W.box(trim, u - hw - .3, u + hw + .3, w0 - .2, w0, d - .1, d + .24); W.box(trim, u - .12, u + .12, w1 - .05, w1 + f + .14, d - .1, d + .22)


def _arcade(W, m, u0, u1, n, w0, w1, hw, spring=None):
    """A wall 0.4 m thick from w0 to w1 pierced by n round arches."""
    st = (u1 - u0) / n; q = rect(u0, w0, u1, w1)
    for i in range(n): q = q.difference(arch(u0 + (i + .5) * st, w0 - 1, spring or w1 - .55, hw, 9))
    W.relief(m, q, 0, -.42)


def _mansard(F, m, trim, crown, b, a, r0, r1, z0, z1, steps=4):
    """A curved square roof, its ribs, a platform, and over that an open iron crown."""
    X = np.linspace(0, 1, steps + 1); prof = [(r1 + (r0 - r1) * (1 - x) ** 1.45, z0 + (z1 - z0) * x) for x in X]
    for (ra, za), (rb, zb) in zip(prof, prof[1:]): F.frustum(m, (b - ra, b + ra, a - ra, a + ra), (b - rb, b + rb, a - rb, a + rb), za, zb)
    P = lambda x, y, z: F.O + F.B * x + F.A * y + np.array([0, 0, z])
    for x in (-1, 1):
        for y in (-1, 1):
            for (ra, za), (rb, zb) in zip(prof, prof[1:]): trim.beam(P(b + x * ra, a + y * ra, za), P(b + x * rb, a + y * rb, zb), F.A, .22, .22)
    F.block(trim, (b - r1 - .3, b + r1 + .3, a - r1 - .3, a + r1 + .3), z1 - .1, z1 + .25)
    if crown:
        h, r = crown; t = np.linspace(0, math.pi / 2, 5)
        for z in (.35, .95): [W.box(trim, -half, half, z1 + z, z1 + z + .09, -.05, .05) for _, W, half in F.faces((b - r, b + r, a - r, a + r))]
        for x in np.linspace(-r, r, 7): [F.block(trim, (bb - .04, bb + .04, aa - .04, aa + .04), z1 + .2, z1 + 1.0) for bb, aa in ((b + x, a - r), (b + x, a + r), (b - r, a + x), (b + r, a + x))]
        for i in range(8):
            c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4); q = [P(b + r * math.cos(k) * c, a + r * math.cos(k) * s, z1 + .95 + (h - .95) * math.sin(k)) for k in t]
            for u, v in zip(q, q[1:]): trim.beam(u, v, F.A * c - F.B * s, .1, .1)
        F.plan(trim, gon(b, a, .28, 6), z1 + h - .15, z1 + h + .45, taper=.3, about=(b, a))


def princess_theatre():
    F = Frame(144.97232158, -37.81072594, AXIS); p = Paint(seen=1.17); wall, trim, shade, slate, lead, iron, gold = (p(c) for c in ('#d9c08c', '#e8d6ab', '#c4a974', '#70737a', '#8f959b', '#cfd5d8', '#d9a62e')); gl = p(WINDOW, GLASS); grey, dark = p('#8f9592', DARK), p('#5a5c5e', DARK)
    G, FLOOR1, SILL, HEAD, CORN, TOP = 31.0, 38.0, 39.9, 43.4, 46.3, 48.2; f = 21.0; ctr = 0.0
    side = lambda q, k: next((W, h) for sd, W, h in F.faces(q) if sd == k)
    # ---------------------------------------------------------------- behind the front: the auditorium, the side range, the fly tower
    F.block(p('#a89678', DARK), (-20.0, 11.8, -23.8, 23.4), G, 44.0); F.block(p('#a89678', DARK), (-13.2, 9.6, -4.8, 23.6), 43, 47.0); F.frustum(dark, (-13.5, 9.9, -4.9, 23.8), (-1.85, -1.75, -4.9, 23.8), 47.0, 49.7); F.block(p('#c9c4b6', DARK), (-20.0, -13.0, -20.5, 22.4), 43, 51.3)
    F.block(p('#7a7f80', DARK), (-20.0, -13.0, -20.5, 22.4), 51.2, 51.5, -.4); F.block(p('#8d9294', DARK), (-6, 1, 3, 10), 48, 50.4)
    q = (-13.3, 9.4, -20.6, -4.8); F.block(p('#7c8180', DARK), q, 43, 57.3); F.block(p('#a9adac', DARK), q, 57.2, 57.6, .15)
    for sd, W, half in F.faces(q):                                                         # its frame of trusses, over the panels
        n = 6 if half > 9 else 4; st = 2 * half / n
        for z in (47.4, 53.4, 57.0): W.box(grey, -half, half, z - .16, z + .16, -.1, .28)
        for i in range(n + 1): W.box(grey, max(-half, -half + i * st - .14), min(half, -half + i * st + .14), 45, 57.2, -.1, .24)
        for i in range(n):
            u = -half + i * st
            for x, y in ((53.6, 56.8), (56.8, 53.6)): W.relief(grey, Polygon([(u + .1, x - .13), (u + st - .1, y - .13), (u + st - .1, y + .13), (u + .1, x + .13)]), .2, -.05)
    # ---------------------------------------------------------------- the front: a ground floor, three pavilions and the ranges between
    F.block(wall, (9.6, f - .3, -23.9, 23.5), G, FLOOR1); F.block(p('#4a4540', DARK), (15, f - .1, -23.6, 23.2), G, 36.4); F.block(wall, (9.6, 17.2, -23.9, 23.5), FLOOR1 - .1, CORN + .1); F.block(lead, (9.8, 17.0, -23.5, 23.1), 46.2, 46.5)
    W0 = F.wall(f, 0, 'E')
    for i in range(17): u = -23.6 + i * 2.92; W0.box(shade, u - .22, u + .22, G, 37.0, -.5, .05)
    for a in np.arange(-22.1, 23, 2.92): W0.box(p('#2c2622', GLASS), a - 1.1, a + 1.1, 33.8, 36.0, -.3, -.02)
    for u in (-3.7, 3.7): W0.box(p('#a8552a'), u - 1.3, u + 1.3, 33.3, 36.4, -.3, .06)
    F.block(trim, (17, f, -23.9, 23.5), FLOOR1 - .9, FLOOR1, .25); F.block(shade, (17, f, -23.9, 23.5), G, FLOOR1 - .8, -.3)
    pav = [(17.0 - 5, f, -23.9, -15.8), (17.0 - 5, f, 15.6, 23.5)]; mid = (11.0, f + .25, -5.7, 5.7)
    for q in pav + [mid]:
        W, half = side(q, 'E'); top = TOP if q is not mid else 46.9; F.block(wall, q, FLOOR1 - .1, CORN); F.cornice(trim, q, CORN - .5, CORN + .5, .6, .7); F.block(shade, q, CORN - .95, CORN - .5, .06)
        for sd, V, h in F.faces(q):
            if sd == 'W': continue
            for e in (-1, 1): V.box(trim, e * (h - .45) - .4, e * (h - .45) + .4, FLOOR1, CORN - .5, -.1, .2)
        if q is mid: continue
        for sd, V, h in F.faces(q):
            if sd == 'W' or (sd == 'N' and q[3] < 0) or (sd == 'S' and q[2] > 0): xs = ()
            else: xs = (-1.75, 1.75)
            for u in xs: window(V, u, SILL, 42.4, .62, trim, gl, 'pediment'); V.box(gl, u - .7, u + .7, 44.4, 45.1, -.1, .05); V.box(trim, u - .9, u + .9, 45.1, 45.25, -.1, .16)
        F.balustrade(trim, q, CORN + .5, 1.35, .3, 2.6, top='urn'); b, a = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
        _mansard(F, slate, iron, (4.3, 1.45), b + .3, a, 3.3, 1.7, CORN + .5, 52.8)
        for sd in 'ENS': V = F.wall(b + .3, a, sd).moved(d=2.6); V.relief(iron, Polygon(gon(0, 49.3, .85, 10)), .45, -1.3); V.relief(p(WINDOW, DARK), Polygon(gon(0, 49.3, .5, 8)), .5, .3)
    # the winter gardens, and the balustrade and small mansard behind them
    for a0, a1 in ((-15.8, -5.7), (5.7, 15.6)):
        q = (16.5, f - .35, a0, a1); W, half = side(q, 'E'); F.block(p('#4b5a60', GLASS), (16.5, f - .5, a0 + .02, a1 - .02), 39.6, 43.0); F.block(trim, q, FLOOR1 - .1, 39.6); n = 3; st = 2 * half / n
        W.box(iron, -half, half, 42.6, 43.0, -.4, .12)
        for i in range(n):
            u = -half + (i + .5) * st; o = arch(u, 39.6, 44.3, st / 2 - .12, 9); W.relief(iron, o.difference(arch(u, 39.8, 43.6, st / 2 - .95, 9)).difference(rect(u - st / 2 + .2, 39.9, u - st / 2 + .75, 42.5)).difference(rect(u + st / 2 - .75, 39.9, u + st / 2 - .2, 42.5)), .1, -.35); F.block(iron, (16.6, f - .4, *sorted((W.P(u - st / 2 + .3, 0, 0) - F.O) @ F.A + np.array([0, st - .6]))), 42.9, 43.35)
            for x in (-.5, 0, .5): W.box(iron, u + x - .035, u + x + .035, 39.6, 43.4, -.12, .02)
            W.relief(iron, Polygon(gon(u, 42.0, .72, 10)).difference(Polygon(gon(u, 42.0, .62, 10))), .02, -.12)
        for i in range(n + 1): u = -half + i * st; W.box(iron, max(-half, u - .14), min(half, u + .14), 39.6, 43.2, -.35, .16)
        V, _ = side((9, 17.2, a0, a1), 'E'); V.box(trim, -half, half, 44.9, 46.3, -.1, .3); V.box(trim, -half, half, 46.1, 46.4, -.1, .55)
        F.balustrade(trim, (12, 17.2, a0, a1), 46.4, 1.2, .1, 2.5, skip=('N', 'S', 'W'), top='urn'); F.frustum(slate, (10.5, 16.2, a0, a1), (11.4, 14.6, a0, a1), 46.4, 48.9); F.block(iron, (14.5, 14.62, a0, a1), 48.8, 49.4)
        for i in range(3): V = F.wall(15.6, a0 + (i + .5) * (a1 - a0) / 3, 'E'); V.relief(iron, Polygon(gon(0, 47.9, .62, 10)), .35, -1); V.relief(p(WINDOW, DARK), Polygon(gon(0, 47.9, .36, 8)), .4, .2)
    # the middle: an order, round lights, a pediment and the gilded figure
    W, half = side(mid, 'E')
    for u in (-5.2, -1.85, 1.85, 5.2): W.box(trim, u - .38, u + .38, FLOOR1 + 1.0, CORN - .5, -.1, .3); W.box(trim, u - .48, u + .48, FLOOR1, FLOOR1 + 1.0, -.1, .4); W.box(trim, u - .5, u + .5, CORN - 1.2, CORN - .6, -.1, .42)
    for u in (-3.5, 3.5): window(W, u, SILL, 42.2, .6, trim, gl, 'pediment')
    _opening(W, 0, SILL, 43.0, .95, trim, gl)
    for u in (-3.5, 0, 3.5): W.relief(trim, Polygon(gon(u, 44.5, .52, 10)), .12, -.1); W.relief(gl, Polygon(gon(u, 44.5, .34, 8)), .16, 0)
    W.relief(wall, Polygon([(-6.1, 46.8), (6.1, 46.8), (0, 49.6)]), .1, -1.6)
    for e in (-1, 1): W.relief(trim, Polygon([(e * 6.5, 46.8), (0, 49.55), (0, 50.1), (e * 6.6, 47.15)]), .7, -1.7)
    W.relief(p('#efe6cc'), Polygon([(-2.4, 47.1), (2.4, 47.1), (1.2, 48.4), (0, 48.9), (-1.2, 48.4)]), .4, 0)
    for e in (-1, 1): b, a = f - .6, e * 5.5; F.block(gold, (b - .4, b + .4, a - .9, a + .9), 47.3, 48.2); F.plan(gold, gon(b, a - e * .8, .42, 6), 48.0, 48.8, taper=.6, about=(b, a - e * .8))
    b = f - .5; F.block(trim, (b - .6, b + .6, -.7, .7), 49.2, 50.6); F.plan(gold, gon(b, 0, .5, 6), 50.6, 52.4, taper=.6, about=(b, 0)); F.plan(gold, gon(b, 0, .26, 6), 52.3, 52.9); V = F.wall(b, 0, 'E')
    for e in (-1, 1): V.relief(gold, Polygon([(e * .15, 51.6), (e * 1.5, 53.1), (e * 1.2, 51.9), (e * .2, 51.1)]), .1, -.12)
    F.block(wall, (12.0, 20.4, -5.2, 5.2), 46.5, 47.8); _mansard(F, slate, iron, (5.2, 2.0), 15.6, 0, 4.7, 2.5, 47.6, 54.2, 5)
    for sd in 'ENSW':
        V = F.wall(15.6, 0, sd).moved(d=3.9)
        for u in ((-1.9, 1.9) if sd != 'E' else (-2.3, 2.3)): V.relief(iron, Polygon(gon(u, 50.2, .85, 10)), .3, -1.5); V.relief(p(WINDOW, DARK), Polygon(gon(u, 50.2, .5, 8)), .36, .2)
    F.plan(iron, gon(15.6, 0, .09, 5), 59.5, 66.0); F.wall(15.6, 0, 'E').box(p('#24346e'), .08, 2.0, 64.6, 65.8, -.03, .03)
    # the canopy over the footpath, with its arch at the doors
    cop = p('#a5633f', DARK); F.block(cop, (f, f + 3.6, -23.9, 23.5), 36.9, 37.15); W = F.wall(f + 3.6, 0, 'E'); W.box(iron, -23.5, 23.5, 36.55, 36.95, -.1, .05); o = Polygon([(x, 36.6 + 1.5 * (1 - (x / 6.2) ** 2)) for x in np.linspace(-6.2, 6.2, 13)] + [(x, 37.0 + 1.6 * (1 - (x / 6.4) ** 2)) for x in np.linspace(6.4, -6.4, 13)]); W.relief(cop, o, .35, -3.6)
    for a in np.arange(-22, 23, 4.4): F.plan(p('#3c4640', DARK), gon(f + 3.3, a, .09, 5), G, 36.9)
    return p.models('Princess Theatre')


def hotel_windsor():
    F = Frame(144.97293484, -37.81200530, AXIS); p = Paint(seen=1.4); wall, trim, shade, low, slate, roof, iron, plain = (p(c) for c in ('#b7ab95', '#cfc5b0', '#a2967f', '#8b8171', '#59606f', '#b3a582', '#3a3a3e', '#cbbfa6')); gl = p(WINDOW, GLASS); deep = p('#6d6558')
    G = 32.0; Z = [34.0, 38.6, 43.1, 47.6, 51.5, 55.4]; side = lambda q, k: next((W, h) for sd, W, h in F.faces(q) if sd == k)
    old = Polygon([(-19.0, -46.2), (17.9, -46.2), (17.9, -42), (16.35, -42), (16.35, -25.1), (17.5, -25.1), (17.5, -5), (16.35, -5), (16.35, 12.1), (17.9, 12.1), (17.9, 20), (-19, 20)], [[(-7.8, -35), (2.2, -35), (2.2, 6.5), (-7.8, 6.5)], [(-7.8, 17.7), (1.0, 17.7), (1.0, 19.9), (-7.8, 19.9)]])
    new = Polygon([(-18.8, 20), (17.9, 20), (18.0, 46.9), (16.4, 48.7), (-18.7, 49.0)], [[(-7.8, 20.1), (1.0, 20.1), (1.0, 37.2), (-7.8, 37.2)]])
    F.extrude(wall, old, G, Z[5]); F.extrude(plain, new, G, 57.2); F.extrude(p('#dcd2bb'), new.buffer(.3, join_style='mitre'), 56.6, 57.4)
    # its roofs: hipped ranges round the courts, and the wing's flat one
    for q in ((-18.6, -8.3, -45.6, 19.6), (2.7, 15.9, -45.6, 19.6)): F.hip(roof, q, Z[5], 58.9)
    for q in ((-18.6, 15.9, -45.6, -35.5), (-18.6, 15.9, 7.0, 17.3)): F.hip(roof, q, Z[5] - .02, 58.7)
    F.extrude(roof, new.buffer(-.7, join_style='mitre'), 57.3, 57.6)
    for q in ((-17.5, -9.5, 21, 30), (3, 11.5, 21, 29.5)): F.block(p('#8f918f', DARK), q, 57.5, 59.4); F.block(p('#a7aaa8', DARK), (q[0] + 1, q[1] - 4, q[2] + 1, q[3] - 3), 59.3, 60.6)
    for b, a in [(-9.2, k) for k in (-38, -24, -10, 4, 14)] + [(3.6, k) for k in (-30, -16, -2, 9)] + [(14.0, -33), (14.0, 4)]: F.block(shade, (b - .5, b + .5, a - .9, a + .9), 56, 60.6); F.block(trim, (b - .6, b + .6, a - 1.0, a + 1.0), 60.1, 60.4)
    def pair(W, u, z, h, hw=.48, gap=.68, balcony=True):
        for e in (-1, 1): _opening(W, u + e * gap, z, z + h, hw, trim, gl, .14, n=6)
        if balcony: W.box(iron, u - gap - hw - .3, u + gap + hw + .3, z - .5, z + .35, 0, .5); W.box(trim, u - gap - hw - .35, u + gap + hw + .35, z - .65, z - .48, -.1, .6)
    def string(W, u0, u1, zs, out=.22):
        for z in zs: W.box(trim, u0, u1, z - .3, z, -.1, out)
    def quoins(W, u0, u1, z0, z1):
        for i, z in enumerate(np.arange(z0, z1 - .3, .62)):
            for u, e in ((u0, 1), (u1, -1)): W.box(trim, *sorted((u, u + e * (.75 if i % 2 else .5))), z, z + .5, -.1, .1)
    # ---------------------------------------------------------------- the Spring Street front
    E = F.wall(0, 0, 'E')
    for a0, a1 in ((-42, -25.1), (-5, 12.1)):                                               # the arcades and the wall over them
        W = E.moved(d=16.35); V = E.moved(d=17.85)
        for k in range(3):
            z0, z1 = Z[k], Z[k + 1]; _arcade(V, low if k == 0 else wall, a0, a1, 6, G if k == 0 else z0, z1, 1.05, z1 - .75); F.block(trim, (16.3, 17.95, a0, a1), z1 - .32, z1, 0); W.box(deep, a0, a1, z0 if k else G, z1 - .3, -.1, .05)
            for i in range(6):
                u = a0 + (i + .5) * (a1 - a0) / 6; W.relief(gl, arch(u, z0 + .5, z1 - 1.1, .72, 7), .12, 0)
                V.relief(trim, arch(u, z1 - 2.0, z1 - .57, 1.23, 9).difference(arch(u, z1 - 4, z1 - .75, 1.05, 9)).intersection(rect(u - 2, z1 - 1.75, u + 2, z1)), .1, -.05)
                if k: V.box(iron, u - 1.05, u + 1.05, z0 + .1, z0 + .95, -.3, -.22)
            for i in range(7): u = a0 + i * (a1 - a0) / 6; V.box(trim, max(a0, u - .3), min(a1, u + .3), z1 - 2.05, z1 - 1.8, -.4, .1)
        q = (16.4, 17.95, a0, a1); F.balustrade(trim, q, Z[3], 1.0, .2, 2.9, skip=('N', 'S', 'W'))
        for i in range(6):
            u = a0 + (i + .5) * (a1 - a0) / 6; _opening(W, u, Z[3] + .8, Z[3] + 2.9, .55, trim, gl); _opening(W, u, Z[4] + .7, Z[4] + 2.9, .55, trim, gl); W.box(iron, u - .85, u + .85, Z[4] + .15, Z[4] + .95, 0, .5)
        string(W, a0, a1, (Z[4] + .1,)); q = (8, 16.35, a0, a1); F.cornice(trim, q, Z[5] - .7, Z[5] + .2, .75, .8, skip=('N', 'S', 'W')); F.balustrade(trim, q, Z[5] + .2, 1.3, .2, 2.85, skip=('N', 'S', 'W'), top='urn')
        u = (a0 + a1) / 2; W.box(trim, u - 2.6, u + 2.6, Z[5] + .2, Z[5] + 1.9, -.6, .1); W.relief(trim, Polygon([(u - 2.9, Z[5] + 1.9), (u + 2.9, Z[5] + 1.9), (u, Z[5] + 3.3)]), .3, -.7); F.plan(trim, gon(16.1, u, .4, 6), Z[5] + 3.0, Z[5] + 4.0, taper=.3, about=(16.1, u))
    for a0, a1 in ((-46.2, -42), (12.1, 20)):                                               # the end pavilions, a storey taller
        q = (17.9 - 7, 17.9, a0, a1); F.block(wall, q, 50, 60.0); F.block(roof, q, 60.0, 60.55, -.5); u = (a0 + a1) / 2; W = E.moved(d=17.9); V = F.wall(q[0] + 3.5, a0, 'S')
        W.box(low, a0, a1, G, Z[1] - .3, -.1, .06); quoins(W, a0, a1, Z[1], Z[5] - .8); string(W, a0, a1, Z[1:5])
        for k in range(5): (_opening(W, u, Z[0] + .7, Z[1] - .9, .85, trim, gl, d=.05) if k == 0 else pair(W, u, Z[k] + .8, 2.2))
        F.cornice(trim, q, Z[5] - .7, Z[5] + .2, .7, .8, skip=('W',)); F.cornice(trim, q, 59.6, 60.4, .75, .8); F.balustrade(trim, q, 60.4, 1.3, .2, 2.4, top='ball')
        for sd, X, h in F.faces(q):
            for i in range(4): _opening(X, (i - 1.5) * 1.05, 56.6, 58.9, .34, trim, gl, .1, n=6)
            X.relief(trim, ellipse(0, 61.5, 1.2, 1.3, 9, 0, 180), .05, -.5)
    W = E.moved(d=17.5)                                                                      # the middle: two towers and the bay between
    W.box(low, -25.1, -5, G, Z[1] - .3, -.1, .06); string(W, -25.1, -5, Z[1:5]); quoins(W, -25.1, -19, Z[1], Z[5] - .8); quoins(W, -11.1, -5, Z[1], Z[5] - .8)
    for u in (-22.05, -8.05):
        for k in range(1, 5): pair(W, u, Z[k] + .8, 2.2)
        _opening(W, u, Z[0] + .7, Z[1] - .9, .85, trim, gl, d=.05)
    for k in range(1, 5): pair(W, -15.05, Z[k] + .8, 2.2, .52, .72); [_opening(W, -15.05 + e * 2.75, Z[k] + .9, Z[k] + 2.9, .36, trim, gl, .12, n=6) for e in (-1, 1)]
    F.cornice(trim, (9, 17.5, -25.1, -5), Z[5] - .7, Z[5] + .2, .75, .8); W.relief(trim, Polygon([(-18.6, Z[5] + .2), (-11.5, Z[5] + .2), (-15.05, Z[5] + 1.8)]), .5, -.6)
    F.block(wall, (12, 17.0, -19.2, -10.9), Z[5], 60.2); F.cornice(trim, (12, 17.0, -19.2, -10.9), 59.5, 60.3, .4, .7); X = E.moved(d=17.0)
    for i in range(4): _opening(X, -15.05 + (i - 1.5) * 1.15, 56.9, 59.0, .36, trim, gl, .1, n=6)
    X.box(trim, -17.6, -12.5, 60.3, 61.9, -.6, 0); X.relief(trim, ellipse(-15.05, 61.8, 2.4, 1.2, 9, 0, 180), .1, -.6)
    for a in (-22.05, -8.05):
        q = (12.0, 17.5, a - 2.95, a + 2.95); c = (14.75, a); F.block(wall, q, 50, 60.0); F.cornice(trim, q, 59.5, 60.3, .45, .7)
        for sd, X, h in F.faces(q): [_opening(X, (i - 1) * 1.0, 56.8, 58.9, .33, trim, gl, .1, n=6) for i in range(3)]
        r = (12.3, 17.2, a - 2.6, a + 2.6); F.block(wall, r, 60, 66.2); F.block(trim, r, 60.2, 61.3, .1); F.cornice(trim, r, 65.3, 66.2, .5, .7)
        for sd, X, h in F.faces(r):
            _opening(X, 0, 61.5, 64.8, .72, trim, p('#3b5148', GLASS), .2)
            for e in (-1, 1): X.box(trim, e * (h - .38) - .32, e * (h - .38) + .32, 61.2, 65.3, -.1, .18)
            X.relief(trim, Polygon([(-h - .3, 66.1), (h + .3, 66.1), (0, 67.5)]), .5, -.4)
        for x in (12.3, 17.2):
            for y in (a - 2.6, a + 2.6): F.urn(trim, x, y, 66.2, 1.6)
        _mansard(F, slate, shade, None, *c, 2.35, 1.0, 66.4, 70.6); 
        for sd, X, h in F.faces((c[0] - 1.9, c[0] + 1.9, a - 1.9, a + 1.9)): X.relief(trim, Polygon(gon(0, 68.6, .62, 9)), .25, -.7); X.relief(p(WINDOW, DARK), Polygon(gon(0, 68.6, .4, 8)), .3, .1); X.moved(d=-.85).box(iron, -1.05, 1.05, 71.5, 71.6, -.05, .05); [X.moved(d=-.85).box(iron, u - .04, u + .04, 70.7, 71.8, -.04, .04) for u in np.linspace(-1, 1, 6)]
        F.plan(iron, gon(*c, .07, 5), 70.6, 74.5)
    # the entrance: a green canopy under a broken pediment with its white figures
    F.block(p('#2f4a3d', DARK), (17.4, 21.2, -17.9, -12.2), 38.1, 38.7); F.block(trim, (17.4, 21.3, -18.0, -12.1), 38.6, 38.8); V = E.moved(d=20.6); V.relief(trim, ellipse(-15.05, 38.8, 2.6, 1.7, 11, 0, 180).difference(ellipse(-15.05, 38.8, 1.9, 1.05, 11, 0, 180)), .3, -.4)
    for u, h in ((-16.2, 1.5), (-15.05, 2.4), (-13.9, 1.5)): F.plan(p('#eeeae0'), gon(20.5, u, .55, 6), 40.0, 40.2 + h, taper=.4, about=(20.5, u))
    W.box(p('#241f1c', GLASS), -16.9, -13.2, G, 37.8, -.1, .1)
    for a in (-17.6, -12.5): F.plan(p('#2f4a3d', DARK), gon(20.9, a, .16, 6), G, 38.2)
    # ---------------------------------------------------------------- the side street, the lane and the north wing: windows by the storey
    S = F.wall(-.65, -46.2, 'S'); string(S, -18.5, 18.5, Z[1:5]); F.cornice(trim, (-19.2, 17.9, -46.2, -40), Z[5] - .7, Z[5] + .2, .6, .8, skip=('N', 'E')); F.balustrade(trim, (-19.1, 10.5, -46.2, -40), Z[5] + .2, 1.2, .2, 3.2, skip=('N', 'E', 'W'))
    for k in range(5):
        for i in range(12): _opening(S, -16.9 + i * 3.05, Z[k] + .8, Z[k] + 3.0, .55, trim, gl, .12, n=6)
    W = F.wall(-19.05, 0, 'W')
    for k in range(5):
        for a in np.arange(-44, 19, 3.6): W.box(gl, -a - .5, -a + .5, Z[k] + 1.0, Z[k] + 2.8, -.1, .06); W.box(trim, -a - .65, -a + .65, Z[k] + .82, Z[k] + 1.0, -.1, .15)
        for a in np.arange(22.5, 48, 3.6): W.box(gl, -a - .8, -a + .8, Z[k] + 1.2, Z[k] + 2.9, -.1, .3)
    W, N, brown = E.moved(d=17.93), F.wall(0, 48.75, 'N'), p('#7b6a5b'); F.block(p('#9d937f'), (17.0, 17.9, 20.2, 46.5), G, Z[1], .1)
    for X, us in ((W, np.arange(27.2, 46, 4.5)), (N, np.arange(-13.5, 17, 4.5))):
        for u in us:
            for e in (-.75, .75):
                X.box(brown, u + e - .58, u + e + .58, Z[1] + .4, 56.0, -.4, .08)
                for z in (39.4, 43.0, 46.6, 50.2, 53.8): X.box(gl, u + e - .52, u + e + .52, z, z + 2.0, -.3, .14)
    for z in Z[1:5]: _opening(W, 22.4, z + .6, z + 2.4, .5, trim, gl, .14, n=6)
    return p.models('Hotel Windsor')


def old_treasury():
    F = Frame(144.97438849, -37.81319457, AXIS); p = Paint(seen=1.4); wall, trim, shade, stone, blue, roof, iron = (p(c) for c in ('#bca07c', '#d0b693', '#a68b69', '#8b755b', '#5e5f61', '#8a8d92', '#a9a59c')); gl = p(WINDOW, GLASS); deep = p('#7e6545')
    FOOT, FLOOR, BELT1, BELT2, CORN, EAVE = 28.0, 32.0, 36.9, 43.0, 46.8, 48.2; M = .2; b0, b1, a0, a1 = -8.4, 9.0, -30.5, 30.9
    rec = (M - 12.7, M + 12.7); body = Polygon([(b0, a0), (b1, a0), (b1, -24.1), (7.2, -24.1), (7.2, 24.5), (b1, 24.5), (b1, a1), (b0, a1), (b0, rec[1]), (b0 + 3.0, rec[1]), (b0 + 3.0, rec[0]), (b0, rec[0])])
    full = Polygon([(b0, a0), (b1, a0), (b1, -24.1), (7.2, -24.1), (7.2, 24.5), (b1, 24.5), (b1, a1), (b0, a1)]); g = lambda q, k: q.buffer(k, join_style='mitre')
    F.extrude(wall, body, FOOT, CORN); F.extrude(wall, full, CORN - .4, EAVE); F.extrude(blue, g(full, .12), FOOT, 30.6); F.extrude(stone, g(body, .06), 30.5, FLOOR)
    for z, h, k in ((BELT1, .5, .28), (BELT2, .4, .22)): F.extrude(trim, g(body, k), z - h, z)
    for z0_, z1_, k in ((CORN - .1, CORN + .3, .2), (CORN + .75, EAVE - .15, .95), (EAVE - .15, EAVE + .1, 1.15)): F.extrude(trim, g(full, k), z0_, z1_)
    F.extrude(shade, g(full, .1), CORN + .3, CORN + .8)
    for W, h in ((F.wall(b0, M, 'W'), 30.7), (F.wall((b0 + b1) / 2, a0, 'S'), 8.7), (F.wall((b0 + b1) / 2, a1, 'N'), 8.7), (F.wall(7.2, M, 'E'), 24.3)):
        n = round(2 * h / .8)
        for i in range(n): u = -h + (i + .5) * 2 * h / n; W.box(trim, u - .16, u + .16, CORN + .3, CORN + .85, -.1, .8)
    F.frustum(roof, (b0 - .6, 7.9, a0 - .6, a1 + .6), (b0 + 3.0, 4.6, a0 + 4.5, a1 - 4.5), EAVE, 50.0); F.frustum(iron, (b0 + 3.0, 4.6, a0 + 4.5, a1 - 4.5), (-.45, -.35, a0 + 8.5, a1 - 8.5), 49.98, 51.0)
    for b, a in ((-1, 27.6), (4, 27), (4, 23), (-2, 17), (-3.6, 9.7), (4, 9.7), (-3.6, -5.8), (4, -5.8), (-2, -13.2), (4, -19.2), (-2, -25)): F.block(stone, (b - .55, b + .55, a - .9, a + .9), 49, 52.3); F.block(trim, (b - .7, b + .7, a - 1.05, a + 1.05), 52.0, 52.45)
    # ---------------------------------------------------------------- the front to Collins Street
    W = F.wall(b0, M, 'W'); R = W.moved(d=-2.78)
    def bay(W, u, back=False):
        """Three windows, one over the other, as the elevation has them."""
        W.box(gl, u - .55, u + .55, 30.8, 31.4, -.1, .1); window(W, u, 33.3, 35.7, .68, trim, gl, 'hood' if not back else 'plain'); window(W, u, 38.2, 41.0, .68, trim, gl, 'pediment' if not back else 'hood'); window(W, u, 44.1, 45.8, .58, trim, gl, 'plain')
        W.box(trim, u - 1.1, u + 1.1, 37.0, 37.9, -.1, .14)
    for e in (-1, 1):
        for u in (19.5, 23.5, 27.6): bay(W, e * u)
        u = e * 14.85; W.box(trim, u - 2.0, u + 2.0, BELT1 - .4, BELT1, -.1, .7)                 # the projecting end bays of the loggia, with their doors
        W.box(wall, u - 1.95, u + 1.95, FOOT, CORN, -.2, .35); X = W.moved(d=.35); X.box(p('#4d3423'), u - .75, u + .75, FLOOR, 35.3, -.1, .06); window(X, u, FLOOR + .1, 35.5, .85, trim, p('#4d3423'), 'hood', bars=False); _opening(X, u, 38.0, 41.4, .72, trim, gl)
        X.relief(trim, Polygon([(u - 1.6, 42.1), (u + 1.6, 42.1), (u, 42.9)]), .4, -.1); window(X, u, 44.1, 45.8, .55, trim, gl, 'plain')
        for x in (-1.65, 1.65): X.box(trim, u + x - .28, u + x + .28, 37.0, 42.0, -.1, .2)
        for i, z in enumerate(np.arange(32.2, 46.3, .75)):                                    # quoins at the corners
            for v, s in ((e * 30.7, -e), (e * 16.8, -e), (e * 12.9, e)): (W if abs(v) > 20 else X).box(trim, *sorted((v, v + s * (.95 if i % 2 else .6))), z, z + .6, -.1, .1)
    U = [-10.3, -5.15, 0, 5.15, 10.3]
    F.block(trim, (b0 - .1, b0 + 3.1, *rec), BELT1 - .5, BELT1); F.block(deep, (b0 + 2.8, b0 + 3.05, *rec), FLOOR, CORN)
    up = rect(-12.7, 41.6, 12.7, CORN)
    for u in U: up = up.difference(arch(u, 41, 46.1, 2.05, 13))
    W.relief(wall, up, 0, -.6)
    for u in U:
        W.relief(trim, arch(u, 44.05, 46.35, 2.3, 13).difference(arch(u, 40, 46.1, 2.05, 13)), .16, -.1); W.box(trim, u - .2, u + .2, 45.9, 46.7, -.1, .3)
        if u: window(R, u, FLOOR + .9, 35.7, .85, trim, gl, 'plain')
        else: R.box(p('#4d3423'), -1.0, 1.0, FLOOR, 35.6, -.1, .1)
        window(R, u, 38.0, 40.9, .8, trim, gl, 'pediment'); R.box(gl, u - .85, u + .85, 43.7, 45.2, -.1, .08)
    for u in [-12.35] + [(x + y) / 2 for x, y in zip(U, U[1:])] + [12.35]:
        c = lambda x, d=-.3: [float((W.P(x, 0, d) - F.O) @ k) for k in (F.B, F.A)]; xs = (u - .42, u + .42) if abs(u) < 12 else (u,)
        for x in xs: F.corinthian(trim, *c(x), .27, BELT1 + 1.0, 41.4, 8); F.corinthian(trim, *c(x), .3, FLOOR + .9, BELT1 - .5, 8)
        W.box(trim, u - .8 if len(xs) > 1 else u - .35, u + .8 if len(xs) > 1 else u + .35, 41.3, 41.75, -.65, .08); W.box(trim, u - .8 if len(xs) > 1 else u - .35, u + .8 if len(xs) > 1 else u + .35, BELT1, BELT1 + 1.0, -.6, 0); W.box(wall, u - .8 if len(xs) > 1 else u - .35, u + .8 if len(xs) > 1 else u + .35, FOOT, FLOOR + .9, -.6, 0)
    for u in U:
        for z in (BELT1, FLOOR) if u else (BELT1,): W.box(trim, u - 1.8, u + 1.8, z + .82, z + 1.0, -.45, -.1); W.box(trim, u - 1.8, u + 1.8, z, z + .15, -.45, -.1); [W.box(trim, u - 1.6 + i * .4 - .08, u - 1.6 + i * .4 + .08, z + .1, z + .85, -.36, -.2) for i in range(9)]
    # ---------------------------------------------------------------- the ends and the back
    for X, us in ((F.wall(b0 + 8.7, a0, 'S'), (-6.2, -2.1, 2.1, 6.2)), (F.wall(b0 + 8.7, a1, 'N'), (-6.2, -2.1, 2.1, 6.2)), (F.wall(7.2, M, 'E'), np.arange(-22, 23, 4.0))):
        for u in us: bay(X, u, X.O is not None and len(us) > 4)
    # ---------------------------------------------------------------- the terrace and its steps, between curved walls with lamps
    F.block(stone, (-17.0, b0 + .2, M - 16.6, M + 17.4), FOOT, 31.9); F.block(p('#77726a'), (-16.9, b0 + .1, M - 16.5, M + 17.3), 31.8, 32.0); F.steps(p('#6c6863'), -21.6, -16.9, M - 15.6, M + 16.4, 30.4, 32.0, 10, 'W', FOOT)
    for a, e in ((M - 16.4, -1), (M + 17.2, 1)):
        t = np.linspace(0, math.pi / 2, 7); o = [(-17 - 5.0 * math.sin(k), a + e * 4.0 * (math.cos(k) - 0) - e * 0) for k in t]; i = [(-17 - 4.4 * math.sin(k), a + e * 3.5 * math.cos(k)) for k in t]; F.extrude(trim, Polygon(o + i[::-1]).buffer(0), FOOT, 32.9)
        for b, y in ((-17.0, a + e * 3.75), (-21.7, a + e * .1), (-17.0, a)):
            F.block(trim, (b - .5, b + .5, y - .5, y + .5), FOOT, 33.3); F.plan(p('#2f3331', DARK), gon(b, y, .13, 6), 33.3, 36.0)
            for x, y2, z in ((0, 0, 36.0), (.5, 0, 35.5), (-.5, 0, 35.5), (0, .5, 35.5), (0, -.5, 35.5)): F.ball(p('#f3ead2', LIT), b + x, y + y2, z, .24)
    return p.models('Old Treasury Building')


def spring_street(): return princess_theatre() + hotel_windsor() + old_treasury()
