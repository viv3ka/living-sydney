"""State Library Victoria, Melbourne (Joseph Reed, from 1854; the domed reading room Bates, Peebles and Smart, 1906-13): hand-built
as painted pieces (cities/painted.py) from the parts in cities/classical.py.

The sandstone front to Swanston Street: a portico of eight Corinthian columns, wings with attached columns before round-headed
windows, and a pavilion a storey taller at each end; steps down to the forecourt with Sir Redmond Barry's statue and the two
horsemen; behind, the concrete octagon of the reading room, 50 m across, under its glazed dome; and round that the La Trobe
Street, Little Lonsdale Street and Russell Street ranges and the ridged roofs of the old museum halls.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 805833: the plans, and the levels 36.5 and 37.0 (the low roofs
    round the octagon), 39.5 (the front range), 44.5 (halls), 45.5 to 49.0 (La Trobe Street), 44.5 to 51.5 (Russell Street), 53.5 (the
    octagon's walls) and 67.5 m AHD (the lantern).
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to Swanston Street: portico, roofs, the dome's ribs and lights.
  Photographs on Wikimedia Commons: "Vic State Library Facade Pano,19.07.06 edit2" (square on: the bays and storeys) and "Melbourne
    State Library from above Swanston St", taken from above soon after the dome opened, in which the portico, the wings and the
    pavilions are measured against the octagon's surveyed width and levels; "State Library of Victoria - left side"; and "SLV -
    Russell St Entrance".

The front's levels are good to about 0.4 m. The windows of the side and rear ranges are guesses, spaced by the storey.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import Paint, DARK, GLASS, LIT, ellipse
from cities.classical import Frame, gon, arch, window
from cities.sydney_landmarks import UP, wind_outward

# +a runs north-north-west up Swanston Street, +b east-north-east away from it. The survey was read at 339.5 degrees; the building
# lies at 340, so T turns those figures.
AXIS, _T = 340.0, math.radians(.5)
def T(q): return [(b * math.cos(_T) - a * math.sin(_T), a * math.cos(_T) + b * math.sin(_T)) for b, a in q]
M = 1.2                                                    # the portico's middle, after T


def state_library():
    F = Frame(144.96549, -37.80972, AXIS); p = Paint(seen=1.35); stone, trim, shade, cap = (p(c) for c in ('#aa9780', '#c1b099', '#8f7e6a', '#b5a48d')); gl = p('#2b333a', GLASS); conc = p('#cbbd9f'); ctrim = p('#d9ccb0')
    slate, pale, tan, dark, blue = (p(c, DARK) for c in ('#767c80', '#a9adac', '#9b9080', '#3b3936', '#8d99a3')); side, sdark = p('#b7a68a', DARK), p('#8f8069', DARK); bronze = p('#39403a')
    Pt = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    G, FLOOR, BASE, TOPC, ENT, PAR = 22.5, 25.7, 26.7, 36.4, 39.1, 41.0
    ext = lambda m, q, z0, z1: F.extrude(m, q, z0, z1)
    def entab(q, skip=(), g=0.0): b0, b1, a0, a1 = q; F.block(trim, q, TOPC, 37.3, .12); F.block(stone, q, 37.3, 38.1, .06); F.cornice(trim, q, 38.1, ENT, .8, .75, skip=skip)
    def pilaster(W, u, hw=.5, d=.3, z0=BASE, z1=TOPC): W.box(shade, u - hw - .15, u + hw + .15, FLOOR - 1.2, z0, -.1, d + .15); W.box(stone, u - hw, u + hw, z0, z1 - 1.2, -.1, d); W.relief(cap, Polygon([(u - hw, z1 - 1.2), (u + hw, z1 - 1.2), (u + hw + .22, z1 - .2), (u + hw + .22, z1), (u - hw - .22, z1), (u - hw - .22, z1 - .2)]), d + .14, -.1)
    def round_light(W, u, z0, z1, hw): W.relief(trim, arch(u, z0, z1 + .3, hw + .3, 9).difference(arch(u, z0 - 1, z1, hw, 9)), .16, -.1); W.relief(gl, arch(u, z0, z1, hw, 9), .05, -.1); W.box(trim, u - hw - .4, u + hw + .4, z0 - .25, z0, -.1, .28); W.box(trim, u - .16, u + .16, z1 - .1, z1 + .55, -.1, .28)

    # ---------------------------------------------------------------- the front range: wings, their colonnades, and the end pavilions
    F0 = -80.3; wing = {1: (12.6, 34.4), -1: (-31.6, -10.2)}
    F.block(stone, (F0, -61.8, -33, 35), G, TOPC + .1); F.block(shade, (F0 - .2, -70, -33, 35), G, FLOOR + .2); F.block(stone, (F0 + .4, -61.8, -33, 35), TOPC, 39.4); F.block(slate, (F0 + 1, -61.8, -33, 35), 39.3, 39.6)
    F.frustum(p('#9ea8b0', DARK), (-75.2, -61.4, -32.6, 34.8), (-68.6, -68.4, -32.6, 34.8), 39.5, 42.3)
    W = F.wall(F0, 0, 'W'); C = F.wall(F0 - .95, 0, 'W')
    for sg, (a0, a1) in wing.items():
        n0, n1 = (a0, a1) if sg > 0 else (a1, a0); st = (n1 - n0) / 5; q = (F0 - .1, -76, a0, a1); entab(q, ('N', 'S', 'E')); lo, hi = sorted((n0 + st, n1 - st)); entab((F0 - 1.0, -78, lo - .8, hi + .8), ('E',))
        F.block(stone, (F0 - .3, -79.2, a0, a1), ENT - .1, ENT + .5); F.balustrade(trim, (F0 - .1, -78.6, a0, a1), ENT + .3, 1.6, .1, st, skip=('N', 'S', 'E'), balusters=.55)
        for x in (n0, n1): F.block(stone, (F0 - .05, F0 + .5, *sorted((x, x + (st * .8 if x == n0 else -st * .8)))), ENT + .3, PAR - .15)
        for i in range(5):
            u = -(n0 + (i + .5) * st)
            if i in (0, 4): window(W, u, 27.4, 29.7, .8, trim, gl, 'hood'); window(W, u, 31.7, 34.0, .8, trim, gl, 'pediment')
            else: round_light(W, u, 26.8, 29.2, .72); round_light(W, u, 31.3, 34.4, .85)
        for i in range(1, 5):
            a = n0 + i * st; F.block(shade, (F0 - 1.75, F0, a - .75, a + .75), G, BASE); F.corinthian(cap, F0 - .95, a, .53, BASE, TOPC, 12); pilaster(W, -a, .5, .16)
        pilaster(W, -(n0 + .7 * sg), .6); pilaster(W, -(n1 - .8 * sg), .6); W.box(trim, *sorted((-a0, -a1)), 30.3, 30.6, -.1, .2)
        for x in np.linspace(-(lo + hi) / 2 - 4.4, -(lo + hi) / 2 + 4.4, 13): C.box(p('#d8b64a'), x - .2, x + .2, 37.45, 37.95, .8, .92)
    def pavilion(q, faces, hip):
        """An end pavilion: three bays a side, a storey above the wings' cornice, a balustrade."""
        F.block(stone, q, G, 43.0); F.block(shade, q, G, FLOOR + .2, .2); entab(q); F.block(stone, q, ENT, 39.7, .15); F.cornice(trim, q, 42.7, 43.4, .6, .7); F.balustrade(trim, q, 43.4, 1.25, .1, 3.2)
        F.hip(slate, (q[0] + 1, q[1] - 1, q[2] + 1, q[3] - 1), 43.3, 44.6) if hip else F.block(pale, q, 43.3, 43.6, -.8)
        for sd, X, h in F.faces(q):
            if sd not in faces: continue
            n = max(2, round(2 * h / 3.5)); s = 2 * h / n
            for i in range(n): u = -h + (i + .5) * s; round_light(X, u, 26.8, 29.2, .66); round_light(X, u, 31.2, 34.0, .72); X.box(gl, u - .6, u + .6, 35.0, 35.7, -.1, .06); round_light(X, u, 40.1, 42.0, .45)
            for i in range(n + 1): u = np.clip(-h + i * s, -h + .55, h - .55); pilaster(X, u, .45, .25); X.box(trim, u - .4, u + .4, 39.6, 42.7, -.1, .18)
            X.box(trim, -h, h, 30.0, 30.4, -.1, .22)
    pavilion((-84.2, -72.6, -43.6, -32.2), 'NESW', True); pavilion((-84.0, -56.0, 34.0, 45.4), 'NSW', False)

    # ---------------------------------------------------------------- the portico
    b0, b1, h = -87.2, F0, 11.0; px = -85.9; F.block(shade, (b0, b1, M - h, M + h), G, FLOOR); q = (b0 + .45, b1 + 1, M - h + .5, M + h - .5); entab(q, ('E',)); F.block(stone, q, 38.0, 39.0, -.2); X = F.wall(b0 + .45, M, 'W')
    for i in range(8): a = M + (i - 3.5) * 2.82; F.block(shade, (px - .85, px + .85, a - .85, a + .85), G, BASE); F.corinthian(cap, px, a, .64, BASE, TOPC, 14)
    for a in (M - 3.5 * 2.82, M + 3.5 * 2.82): F.block(shade, (F0 - 2.9, F0 - 1.3, a - .8, a + .8), G, BASE); F.corinthian(cap, F0 - 2.1, a, .62, BASE, TOPC, 12)
    hw = h + .3; X.relief(stone, Polygon([(-hw + .6, ENT - .1), (hw - .6, ENT - .1), (0, 43.2)]), 0, -13.5)
    for e in (-1, 1): X.relief(trim, Polygon([(e * hw, ENT), (0, 43.0), (0, 43.9), (e * (hw + .2), ENT + .75)]), .85, -13.6); X.relief(slate, Polygon([(e * (hw - .3), ENT + .7), (0, 43.6), (0, 44.0), (e * hw, ENT + .95)]), .5, -13.5)
    for i in range(8): X.box(p('#c79a3a'), (i - 3.5) * .95 - .26, (i - 3.5) * .95 + .26, 37.45, 37.98, .05, .12)
    V = F.wall(F0, M, 'W'); V.box(p('#4a4036', DARK), -h + 1, h - 1, FLOOR, TOPC, -.1, .03)
    for i in range(7):
        u = (i - 3) * 2.82; round_light(V, u, 31.4, 34.4, .75); round_light(V, u, 26.0 if i == 3 else 26.8, 29.4, .85 if i == 3 else .7)
        if i != 3: F.wall(px + .1, M, 'W').box(p(('#d8d4c8', '#7fa7b5', '#e3e1d8', '#000000', '#dedcd2', '#b8574a', '#d9b23c')[i], DARK), u - .75, u + .75, 28.0, 34.3, -.05, .05)
    F.steps(sdark, -89.9, b0, M - h, M + h, 24.4, FLOOR, 7, 'W', G)
    for a in (M - 3.1, M + 3.1): F.plan(p('#d9d9d4'), gon(-77.5, a, .09, 5), 42.5, 51.5)

    # ---------------------------------------------------------------- the forecourt's steps and statues
    paving = p('#6f6e6b', DARK); F.block(paving, (-97.5, -89.8, M - 11, M + 11), 21, 24.45); F.steps(paving, -104.5, -97.4, M - 13, M + 13, 22.7, 24.45, 10, 'W', 20.5)
    for e in (-1, 1): F.block(sdark, (-104.8, -97.4, *sorted((M + e * 13, M + e * 13.6))), 20.5, 24.3)
    def figure(b, a, z, s=1.0):
        for z0, z1, r0, r1 in ((0, 1.9, .62, .45), (1.9, 2.7, .52, .34), (2.75, 3.25, .22, .2)): F.plan(bronze, gon(b, a, r0 * s, 8), z + z0 * s, z + z1 * s, taper=r1 / r0, about=(b, a))
    F.block(paving, (-95.6, -92.6, M - 1.5, M + 1.5), 24, 25.6); F.block(p('#55585a'), (-95.1, -93.1, M - 1.0, M + 1.0), 25.6, 28.6); F.block(p('#55585a'), (-95.3, -92.9, M - 1.2, M + 1.2), 28.5, 28.8); figure(-94.1, M, 28.8, 1.15)
    for e in (-1, 1):
        a = M + e * 17.5; b = -90.5; F.block(trim, (b - 1.9, b + 1.9, a - 1.1, a + 1.1), 22.5, 27.0); F.block(trim, (b - 2.1, b + 2.1, a - 1.3, a + 1.3), 26.8, 27.1); R = F.wall(b, a, 'N')
        R.relief(bronze, Polygon([(-1.3, 28.2), (.9, 28.5), (1.7, 29.9), (2.1, 29.8), (1.6, 30.6), (1.1, 30.3), (.5, 29.4), (-1.4, 29.2)]), .38, -.38); figure(b, a, 28.9, .72)
        for x, y in ((-1.0, .25), (-1.0, -.25), (.8, .25), (1.1, -.25)): R.box(bronze, x - .12, x + .12, 27.0, 28.6, y - .12, y + .12)
        a = M + e * 12.3; F.plan(bronze, gon(-96.5, a, .5, 8), 24.0, 25.2, taper=.5, about=(-96.5, a)); F.plan(bronze, gon(-96.5, a, .13, 6), 25, 29.6); F.ball(p('#f3ead2', LIT), -96.5, a, 29.6, .42)

    # ---------------------------------------------------------------- the ranges round the octagon, from the survey's outlines
    oct_ = Polygon(T([(-17.2, -25.1), (-2.3, -10.3), (-2.2, 10.5), (-16.8, 25.5), (-37.7, 25.6), (-52.6, 11.0), (-52.7, -10.0), (-38.0, -24.8)])); cb, ca = oct_.centroid.x, oct_.centroid.y
    court = rect(-61.8, -33.4, 8.3, 34.6).difference(oct_.buffer(-.3)); lobes = [Polygon(T(q)) for q in ([(-33.2, 25.4), (-33.2, 34.5), (-61.0, 34.5), (-61.2, 6.5), (-52.6, 6.5), (-52.5, 11.1), (-37.6, 25.7)],
        [(-52.7, -9.8), (-52.7, -5.2), (-61.3, -5.2), (-61.4, -33.0), (-37.2, -33.0), (-38.1, -24.8)], [(-22.5, -24.9), (-18.6, -33.1), (6.1, -33.7), (7.8, -18.7), (7.9, -6.4), (6.6, -9.5), (-1.9, -7.8), (-2.5, -10.5), (-17.4, -25.0)],
        [(8.6, 30.8), (6.5, 33.9), (-21.1, 34.5), (-21.1, 25.5), (-16.7, 25.4), (-2.2, 10.4), (-1.8, 7.7), (8, 9), (8.2, 30.6)])]
    ext(p('#8f8069', DARK), court, 24, 33.0)
    for q in lobes: near = oct_.buffer(8.5, join_style='mitre'); ext(tan, q.difference(near), 32.9, 36.8); ext(p('#53636b', GLASS), q.intersection(near), 32.9, 35.6); ext(ctrim, q.difference(near).difference(q.difference(near).buffer(-.4)), 36.7, 37.2)
    for q in ((-61.8, -52, -5.4, 6.4), (-2.5, 7.3, -8.2, 8.0), (-34.5, -20.9, 25, 35), (-37.0, -18.8, -33.4, -25)): F.block(conc, q, 24, 45.2); F.block(ctrim, q, 45.0, 45.5, .12); F.block(tan, q, 45.4, 45.6, -.5)

    # ---------------------------------------------------------------- the octagon and its dome
    ext(conc, oct_, 24, 52.2); grow = lambda k: oct_.buffer(k, join_style='mitre')
    for z0, z1, k, m in ((50.9, 51.3, .15, ctrim), (52.1, 52.5, .35, ctrim), (52.5, 53.1, .85, ctrim), (53.1, 53.4, 1.0, ctrim)): ext(m, grow(k), z0, z1)
    ext(pale, grow(-.4), 53.3, 53.6); R0 = 25.32
    o = lambda r: gon(cb, ca, r / math.cos(math.pi / 8), 8)
    F.plan(conc, o(20.6), 53.3, 56.4); F.plan(ctrim, o(20.9), 56.2, 56.7)
    prof = [(20.4, 56.6), (16.8, 60.0), (12.6, 63.0), (8.6, 65.1), (5.2, 66.1)]
    def facet(m, k, f0, f1, t0, t1, up):
        """A panel laid on facet k of the dome, from f0 to f1 across it and t0 to t1 up it (in steps of the profile)."""
        th = k * math.pi / 4; n, s = F.A * math.cos(th) + F.B * math.sin(th), -F.A * math.sin(th) + F.B * math.cos(th); c = Pt(cb, ca, 0); X, R, Z = range(len(prof)), [q[0] for q in prof], [q[1] for q in prof]
        P = [c + n * (r := float(np.interp(t, X, R)) + d) + s * f * r * math.tan(math.pi / 8) + UP * (float(np.interp(t, X, Z)) + d * 1.2) for d in (-.15, up) for f, t in ((f0, t0), (f1, t0), (f1, t1), (f0, t1))]
        fc = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [t3 for i in range(4) for t3 in ([i, (i + 1) % 4, 4 + (i + 1) % 4], [i, 4 + (i + 1) % 4, 4 + i])]); v = np.array(P); m.add(v, wind_outward(v, fc))
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        F.plan(blue, o(ra), za, zb, taper=rb / ra, about=(cb, ca)); A, B = o(ra), o(rb)
        for q0, q1 in zip(A, B): out = F.B * (q0[1] - ca) - F.A * (q0[0] - cb); conc.beam(Pt(*q0, za + .1), Pt(*q1, zb + .1), out / np.linalg.norm(out), .75, .6)
    lights = p('#3d4a52', GLASS)
    for k in range(8):
        for t0, t1 in ((.95, 1.9), (2.1, 2.95)):
            for f0, f1 in ((-.7, -.42), (-.36, -.08), (.08, .36), (.42, .7)): facet(lights, k, f0, f1, t0, t1, .1)
        W = F.wall(cb, ca, k * 45); D = W.moved(d=20.6); E = W.moved(d=R0); hs = 25.0 * math.tan(math.pi / 8)
        for u in (-6.2, -2.1, 2.1, 6.2): D.relief(dark, Polygon(gon(u, 55.0, .62, 10)), .06, -.1); D.relief(ctrim, Polygon(gon(u, 55.0, .85, 10)).difference(Polygon(gon(u, 55.0, .62, 10))), .14, -.1)
        for i in range(9):                                                                        # tall strips of window between piers
            u = (i - 4) * 1.9; E.box(p('#39434a', GLASS), u - .5, u + .5, 37.0, 50.4, -.1, .06); [E.box(conc, u - .5, u + .5, z, z + .55, 0, .1) for z in (39.6, 42.8, 46.0)]
            E.box(ctrim, u + .55, u + 1.35, 34, 50.9, -.1, .28)
        E.box(ctrim, -hs, -hs + 1.0, 34, 50.9, -.1, .3); E.box(ctrim, hs - 1.0, hs, 34, 50.9, -.1, .3)
        Z = F.wall(cb, ca, k * 45 + 22.5 + 90); Z.relief(ctrim, Polygon([(22.0, 53.4), (26.2, 53.4), (26.2, 54.0), (24.6, 54.5), (23.4, 55.4), (22.0, 56.4)]), .3, -.3)   # the scrolled fins at the corners
    F.plan(ctrim, o(5.6), 65.9, 66.5); F.plan(p('#4f6069', GLASS), o(5.0), 66.4, 67.1); F.plan(pale, o(5.1), 67.0, 67.7, taper=.25, about=(cb, ca))

    # ---------------------------------------------------------------- La Trobe Street, Russell Street, Little Lonsdale Street and the halls
    def rows(W, u0, u1, step, zs, hw, h, m=gl):
        n = round((u1 - u0) / step); s = (u1 - u0) / n
        for z in zs:
            for i in range(n): u = u0 + (i + .5) * s; W.box(m, u - hw, u + hw, z, z + h, -.1, .05); W.box(side, u - hw - .2, u + hw + .2, z - .25, z, -.1, .2)
    def block(q, z, attic=None, roof_=tan):
        F.block(side, q, 23, z); F.block(p('#c9baa0', DARK), q, z - .55, z, .35); F.block(roof_, q, z - .02, z + .15, -.6); F.block(sdark, q, 23, 29.2 if q[0] > 60 else 27.0, .12)
    La = (-53.4, -2.2, 35.0, 48.4); block(La, 45.5); F.block(side, (-51.6, -3.8, 35.4, 46.8), 45.4, 47.4); F.block(tan, (-51.3, -4.1, 35.7, 46.5), 47.3, 47.6); rows(F.wall(-27.8, 48.4, 'N'), -24.5, 24.5, 3.27, (28.4, 32.6, 36.8, 41.0), .8, 2.7)
    Lb = (2.8, 29.0, 31.0, 48.4); block(Lb, 45.5); F.block(side, (6.9, 25.0, 31.4, 45.5), 45.4, 48.8); F.block(tan, (7.2, 24.7, 31.7, 45.2), 48.7, 49.1); F.block(side, (-2.4, 3.0, 34, 45), 23, 45); rows(F.wall(15.9, 48.4, 'N'), -12, 12, 3.4, (29.0, 33.0, 37.0, 41.0), .8, 2.7)
    Ls = (-72.8, -13, -43.4, -33.2); block(Ls, 39.5, roof_=slate); F.frustum(slate, (-72, -31, -41, -33.4), (-72, -31, -37.3, -37.2), 39.5, 41.6); F.block(side, (-30.5, -13.2, -41.0, -33.2), 39, 42.0); rows(F.wall(-43, -43.4, 'S'), -29, 29, 3.4, (27.6, 32.2), .8, 2.9); rows(F.wall(-43, -43.4, 'S'), -29, 29, 3.4, (36.0,), .7, 1.4)
    hall = Polygon(T([(-13.1, -44.8), (19.9, -44.9), (64.8, -42.9), (65.1, 44.8), (29.4, 44.9), (28.7, 30.8), (8.2, 30.6), (7.9, -33.2), (-13.1, -33.2)])); ext(side, hall, 23, 40.6); ext(p('#7d7a72', DARK), hall.buffer(-.5), 40.5, 40.8)
    for a0, a1, x0, col in ((-43.6, -33.4, -12, pale), (-31.8, -21.4, 20.5, pale), (-20.6, -12.2, 20.5, pale), (-11.0, 13.4, 20.5, slate), (14.2, 20.6, 20.5, pale), (21.4, 28.2, 20.5, pale), (30.2, 44.4, 30, pale)):
        F.frustum(col, (x0, 64.6, a0, a1), (x0 + (3 if x0 > 0 else 0), 62, (a0 + a1) / 2 - .05, (a0 + a1) / 2 + .05), 40.7, 44.6)
        for e in (-1, 1): m_ = (a0 + a1) / 2 + e * (a1 - a0) * .2; F.block(p('#c4d0d4', GLASS), (x0 + 5, 60, m_ - .7, m_ + .7), 42.4, 43.4)
    F.block(p('#83878a', DARK), (12, 18, -30, -19), 40.6, 43.4)
    rows(F.wall(27, -44.0, 'S'), -36, 36, 4.0, (28.0, 34.0), 1.0, 3.6)
    Ru = (65.2, 83.1, -46.6, 45.9); block(Ru, 48.0); F.block(side, (66, 78.6, 23.6, 41.4), 47.9, 51.0); F.block(side, (66, 78.6, -42.6, -24.6), 47.9, 51.5); F.block(pale, (66.2, 72.6, -5, 4), 47.9, 48.7)
    for z0, z1, d in ((35.4, 35.8, .25), (43.2, 43.6, .3)): F.block(p('#c9baa0', DARK), Ru, z0, z1, d)
    E = F.wall(83.1, -.35, 'E'); rows(E, -44, 44, 4.4, (30.2,), 1.05, 4.0); rows(E, -44, 44, 4.4, (36.6,), .45, .8); rows(E, -44, 44, 4.4, (40.4,), .85, 2.3); rows(E, -44, 44, 4.4, (44.4,), .85, 2.0)
    rows(F.wall(74, 45.9, 'N'), -7.5, 7.5, 3.7, (30.2, 36.4, 40.4), .85, 2.6); rows(F.wall(74, -46.6, 'S'), -7.5, 7.5, 3.7, (28.2, 32.4, 36.6, 40.4), .85, 2.6)
    for x in (-2.6, -1.7, 1.7, 2.6): F.plan(ctrim, gon(84.3, -.35 + x, .36, 10), 26.5, 33.2)              # the porch to Russell Street
    F.block(ctrim, (83, 84.9, -3.7, 3.0), 33.2, 34.2); E.relief(ctrim, Polygon([(-3.9, 34.2), (3.9, 34.2), (0, 36.0)]), 2.0, -.1); E.box(dark, -1.2, 1.2, 26, 32, -.1, .2); F.block(sdark, (83, 85.2, -3.9, 3.2), 24, 26.6)
    return p.models('State Library Victoria')
