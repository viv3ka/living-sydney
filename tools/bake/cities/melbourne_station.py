"""Flinders Street Station, Melbourne (J. W. Fawcett and H. P. C. Ashworth, 1905-10): hand-built as painted pieces
(cities/painted.py) from the parts in cities/classical.py.

A quarter of a kilometre of red brick and cream render along Flinders Street: a corner pavilion set diagonally at Swanston Street
with the great arch, its row of clocks and the copper dome; a pavilion opposite Degraves Street; one twice as wide opposite
Elizabeth Street with the clock tower; an octagonal turret at the west end; the street's awning; and behind them the concourse
over the tracks, five platform roofs, the ramps down to the subway and the hipped canopy along Swanston Street.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 804817: every plan here, and the levels 10.4 (platform roofs),
    15.2 (concourse), 27.0 (main roof), 33.2 to 34.4 (small domes) and 43.9 m AHD (the great dome). It gives the clock tower only 34.4 m.
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to Flinders Street: domes, roofs, ramps and gantries.
  Photographs on Wikimedia Commons: "Flinders Street Station from Elizabeth Street, Melbourne (52095678113)", square to the front,
    from which the storeys, the bays and the clock tower are measured (scaled to the surveyed distance between its two domes);
    "Flinders Street Station and Eureka Tower, Melbourne (51381676618)" and "Flinders Street Station on 19 July 2025 - 01" for the
    corner; "Melbourne (AU), View from Eureka Tower, Flinders Street Railway Station -- 2019 -- 1462" for the back and the platforms;
    "Flinders Street Clock Tower (4514201239)"; and "Flinders Street Station competition winning elevations" for the wings' rhythm.

The clock tower's height (53 m AHD to the top of its dome) is good to about a metre. Guesses: the ground floor behind the awnings, the
Swanston Street canopy's height, and what stands under the concourse. Ornament is reduced to blocks and mouldings.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect, MultiPolygon
from cities.painted import Paint, DARK, GLASS, LIT, ellipse
from cities.classical import Frame, gon, arch
from cities.sydney_landmarks import UP

# +a runs east-north-east along Flinders Street, +b south toward the river. The survey was read in a frame turned to 69.5 degrees; the
# building lies at 70.03, so T turns those figures to its own.
AXIS, _T = 70.03, math.radians(.53)
def T(q): return [(b * math.cos(_T) - a * math.sin(_T), a * math.cos(_T) + b * math.sin(_T)) for b, a in q]

# The render is the sandy yellow of 1910, put back in the repainting finished about 2018 (before it, the station was a deep mustard).
# The app takes paint as linear light, so a colour given as it looks on a screen comes out washed out: these are read off photographs
# taken since (the wall in overcast light is #c9ab86), made linear and brightened by 1.4, and checked against them in the app.
BRICK, CREAM, PALE, SHADE, COPPER, RIB, ROOF = '#7a2c1f', '#d29552', '#dfaa68', '#b07838', '#66705c', '#7f9a80', '#b4b5b1'
# Storeys, m AHD: awning, first-floor windows, belt, second floor, third floor's arched windows, cornice, parapet
W1, H1, BELT, W2, H2, W3, H3, CORN, PAR = 11.5, 14.1, 15.0, 16.6, 19.3, 20.9, 23.3, 24.9, 27.3
FRONT, BACK = -16.9, -5.5


def _band(u, w, a, b, a1, b1, n, t0=0, t1=180):
    """A flat arch between two ellipses about (u, w), or a fan where the inner is nothing, in n even wedges. The bake rounds points
    to 1/16 m and the app lights each triangle by its own three, so the long slivers an outline is otherwise cut into look crumpled."""
    t = np.radians(np.linspace(t0, t1, n + 1)); O, I = ([(u + x * math.cos(q), w + y * math.sin(q)) for q in t] for x, y in ((a, b), (a1, b1)))
    return MultiPolygon([Polygon([O[i], O[i + 1], I[i + 1], I[i]] if a1 else [O[i], O[i + 1], (u, w)]) for i in range(n)])


def flinders_street_station():
    F = Frame(144.96590, -37.81822, AXIS); p = Paint(); brick, cream, pale, shade, copper, rib = (p(c) for c in (BRICK, CREAM, PALE, SHADE, COPPER, RIB))
    roof, grey, dark, glass = p(ROOF, DARK), p('#8f9190', DARK), p('#34332f', DARK), p('#2c3a38', GLASS); frame = p('#3f5147'); stone = p('#6f7072'); darkbrick = p('#692a20', DARK)
    P = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    ext = lambda m, q, z0, z1: F.extrude(m, q if isinstance(q, Polygon) else Polygon(q).buffer(0), z0, z1)

    # ---- the parts every front is made of
    def rusticated(W, u0, u1, z0, z1, d=.28, step=.85):
        W.box(cream, u0 + .05, u1 - .05, z0, z1, -.2, d - .08); n = round((z1 - z0) / step); s = (z1 - z0) / n
        for i in range(n): W.box(pale, u0, u1, z0 + i * s + .06, z0 + (i + 1) * s - .06, -.1, d)
    def bay(W, u, rows=(1, 2, 3)):
        """One window on each floor: plain, plain under a lintel, and round-headed."""
        if 1 in rows: W.box(glass, u - .65, u + .65, W1, H1, -.1, .04); W.box(cream, u - .85, u + .85, H1, H1 + .3, -.1, .14)
        if 2 in rows: W.box(glass, u - .72, u + .72, W2, H2, -.1, .04); W.box(cream, u - .95, u + .95, H2, H2 + .42, -.1, .16); W.box(frame, u - .04, u + .04, W2, H2, 0, .09); W.box(frame, u - .72, u + .72, 18.35, 18.45, 0, .09)
        if 3 in rows:
            W.relief(pale, arch(u, 22.2, H3 + .32, 1.0, 7).difference(arch(u, 20, H3, .68, 7)), .18, -.1); W.relief(glass, arch(u, W3, H3, .68, 7), .04, -.1); W.box(frame, u - .68, u + .68, 22.2, 22.32, 0, .1)
    def triple(W, u, h=2.45, low=True):
        """The arched bay between rusticated piers: three lights on each floor, the top ones under one round arch; low: on the first floor too."""
        W.box(brick, u - h, u + h, W1 - .6 if low else BELT, CORN - .6, -.1, .05); W.relief(pale, arch(u, 21.1, 24.05, 2.3, 11).difference(arch(u, 18, 23.55, 1.78, 11)), .3, -.1); W.relief(glass, arch(u, W3 + .1, 23.55, 1.78, 11), .1, -.1)
        for x in (-.7, .7): W.box(pale, u + x - .16, u + x + .16, W3, 23.2, -.1, .24); W.box(pale, u + x - .18, u + x + .18, W2, H2, -.1, .24); W.box(pale, u + x - .15, u + x + .15, W1, H1 + .1, -.1, .24) if low else None
        W.box(pale, u - 1.8, u + 1.8, 22.2, 22.45, -.1, .24); W.box(cream, u - 2.2, u + 2.2, H2 + .1, W3 + .1, -.1, .2); W.box(glass, u - 1.7, u + 1.7, W2, H2, -.1, .1); 
        if low: W.box(glass, u - 1.6, u + 1.6, W1, H1, -.1, .1); W.box(cream, u - 2, u + 2, H1 + .05, H1 + .45, -.1, .2)
        W.relief(pale, _band(u, H2 - .25, .95, .62, .6, .3, 6), .27, 0); W.box(pale, u - .2, u + .2, 23.5, 24.4, -.1, .42)
    def bands(W, u0, u1, z=CORN, brackets=True):
        """The mouldings that run through: a plinth over the awning, the belt under the second floor, the frieze and the cornice."""
        for a, b, d in ((9.6, W1 - .35, .1), (BELT - .35, W2 - .35, .16), (W2 - .36, W2 - .12, .34), (W3 - .34, W3 - .06, .16), (z - 1.05, z, .14), (z, z + .22, .4), (z + .5, z + .85, .8), (z + .84, z + 1.02, .95)): W.box(cream if d < .3 else pale, u0, u1, a, b, -.2, d)
        W.box(shade, u0, u1, z + .2, z + .52, -.2, .3)
        if brackets:
            n = max(1, round((u1 - u0) / 1.05)); s = (u1 - u0) / n
            for i in range(n): W.box(pale, u0 + (i + .5) * s - .17, u0 + (i + .5) * s + .17, z + .2, z + .55, 0, .68)
    def parapet(W, u0, u1, z0, z1): W.box(cream, u0, u1, z0, z1 - .2, -.55, .1); W.box(pale, u0, u1, z1 - .2, z1, -.65, .2)
    def knob(b, a, z, r=.72):
        """The domed pier that ends a parapet."""
        F.block(pale, (b - r, b + r, a - r, a + r), z, z + 1.1); F.block(cream, (b - r, b + r, a - r, a + r), z + 1.1, z + 1.3, .12)
        for (k0, y0), (k1, y1) in (((.95, 0), (.75, .4)), ((.75, .4), (.2, .72))): F.plan(pale, gon(b, a, r * k0 * 1.15, 8), z + 1.3 + y0 * r, z + 1.3 + y1 * r, taper=k1 / k0, about=(b, a))
    def small_dome(b, a, z, r=2.95, top=33.9):
        """A square copper dome with swelling sides on a balustraded base, a cap, a finial and round lights."""
        F.block(cream, (b - r - .35, b + r + .35, a - r - .35, a + r + .35), z - 1.8, z); F.balustrade(pale, (b - r - .75, b + r + .75, a - r - .75, a + r + .75), z - .9, 1.0, .1, 2.6); h = top - 1.5 - z
        prof = [(1.0, 0), (1.05, .2), (1.02, .42), (.9, .65), (.68, .86), (.42, 1.0)]
        for (r0, t0), (r1, t1) in zip(prof, prof[1:]):
            F.frustum(copper, (b - r * r0, b + r * r0, a - r * r0, a + r * r0), (b - r * r1, b + r * r1, a - r * r1, a + r * r1), z + h * t0, z + h * t1)
            for x in (-1, 1):
                for y in (-1, 1): rib.beam(P(b + x * r * r0, a + y * r * r0, z + h * t0), P(b + x * r * r1, a + y * r * r1, z + h * t1), F.A, .24, .24)
                for k in (-.34, .34): rib.beam(P(b + x * r * r0, a + k * r * r0, z + h * t0), P(b + x * r * r1, a + k * r * r1, z + h * t1), F.A, .12, .1); rib.beam(P(b + k * r * r0, a + x * r * r0, z + h * t0), P(b + k * r * r1, a + x * r * r1, z + h * t1), F.B, .12, .1)
        F.block(rib, (b - r - .1, b + r + .1, a - r - .1, a + r + .1), z, z + .25); F.block(rib, (b - 1.35, b + 1.35, a - 1.35, a + 1.35), top - 1.55, top - 1.25); F.frustum(copper, (b - 1.2, b + 1.2, a - 1.2, a + 1.2), (b - .16, b + .16, a - .16, a + .16), top - 1.26, top); F.plan(rib, gon(b, a, .2, 5), top - .05, top + 1.5, taper=.2, about=(b, a))
        for side in 'NESW': V = F.wall(b, a, side).moved(d=r); V.relief(rib, Polygon(gon(0, z + 1.35, .72, 10)), .3, -.8); V.relief(dark, Polygon(gon(0, z + 1.35, .45, 8)), .36, .2)

    # ---------------------------------------------------------------- the long building
    F.block(brick, (FRONT, BACK, -101, 100.9), 2.5, 26.2); F.block(brick, (FRONT, -3.95, -129.6, -79), 2.5, 26.2); F.block(roof, (FRONT + .5, BACK - .4, -100, 100.9), 26.1, 26.75); F.block(stone, (FRONT - .25, FRONT + 1, -129.7, 100.9), 2.5, 9.6)
    W = F.wall(FRONT, 0, 'W'); V = F.wall(BACK, 0, 'E'); U = lambda a: -a                      # on the street front u runs west
    wings = [(40.3, 100.9), (-50.3, 10.8)]
    for a0, a1 in wings:
        L = a1 - a0; bands(W, U(a1), U(a0)); parapet(W, U(a1), U(a0), CORN + 1.0, PAR)
        for x in (1.6, 4.75, 7.9, 11.05): bay(W, U(a0 + x)); bay(W, U(a1 - x))
        for i in range(6): bay(W, U(a0 + L / 2 + (i - 2.5) * 3.12))
        for m in (a0 + 16.4, a1 - 16.4):                                                       # the two arched bays that break each wing
            X = W.moved(d=.25); triple(X, U(m), 2.3); X.box(cream, U(m) - 3.9, U(m) + 3.9, CORN + .2, PAR, -.7, .25); X.relief(pale, _band(U(m), PAR - .1, 2.6, 1.35, 2.1, .95, 10), .4, -.6); X.relief(cream, ellipse(U(m), PAR - .12, 2.2, 1.0, 11, 0, 180), .2, -.5)
            for e in (-1, 1): rusticated(X, U(m) + e * 3.05 - .75, U(m) + e * 3.05 + .75, 9.7, CORN - .1); knob(FRONT + .1, m + e * 3.1, PAR - .3, .6)
    # the west wing, its turret and barrel roof
    bands(W, 101, 126); parapet(W, 101, 122.5, CORN + 1.0, PAR)
    for i in range(5): bay(W, 102.8 + i * 3.12)
    X = W.moved(d=.2); triple(X, 119.6, 2.2); [rusticated(X, 119.6 + e * 2.95 - .7, 119.6 + e * 2.95 + .7, 9.7, CORN - .1) for e in (-1, 1)]
    t = np.linspace(0, math.pi, 9); S = F.wall(-9.9, -123.2, 'S'); S.relief(roof, Polygon([(4.0 * math.cos(k), 26.2 + 2.3 * math.sin(k)) for k in t]), 0, -22); S.relief(cream, Polygon([(4.4 * math.cos(k), 26.0 + 2.9 * math.sin(k)) for k in t]), .4, 0)
    F.block(roof, (FRONT + .5, -4.4, -129.1, -100), 26.1, 26.75)
    for u in (103.6, 107.6, 111.6, 119.6): Q = W.moved(d=.25); Q.box(glass, u - 1.1, u + 1.1, 4.2, 7.9, -.1, .06); Q.box(cream, u - 1.35, u + 1.35, 7.9, 8.3, -.1, .18); Q.box(pale, u - .07, u + .07, 4.2, 7.9, -.1, .12)
    c = (-13.9, -126.5); F.plan(cream, gon(*c, 3.55, 8), 2.5, 27.2); F.plan(pale, gon(*c, 3.95, 8), 25.2, 25.9); F.plan(cream, gon(*c, 3.0, 8), 27.2, 30.2); F.plan(pale, gon(*c, 3.4, 8), 30.0, 30.5)
    for k in range(8):
        X = F.wall(*c, k * 45).moved(d=2.78)
        X.box(dark, -.5, .5, 27.9, 29.6, -.1, .05); X = X.moved(d=.5)
        for z0, z1 in ((W1, H1), (W2, H2), (W3, H3)): X.box(brick, -1.0, 1.0, z0 - .5, z1 + .3, -.1, .05); X.box(glass, -.5, .5, z0, z1, -.1, .09)
    _round(F, copper, rib, *c, 2.95, 30.5, 33.0, 8); F.plan(rib, gon(*c, .7, 8), 32.9, 33.9); F.plan(copper, gon(*c, .8, 8), 33.9, 34.7, taper=.2, about=c); F.plan(rib, gon(*c, .06, 5), 34.6, 37.5)
    S = F.wall(-10.4, -129.6, 'S'); bands(S, -6.4, 6.4); parapet(S, -6.4, 2.5, CORN + 1.0, PAR); triple(S.moved(d=.1), -2.6); [bay(S, u) for u in (1.9,)]; [rusticated(S, u - .8, u + .8, 9.7, CORN - .1) for u in (-5.7,)]
    # the back: brick, with the cream courses, three rows of windows and a plain parapet
    for X, u0, u1 in ((V, -79, 100.9), (F.wall(-3.95, 0, 'E'), -129.6, -79)):
        for a, b, d, m in ((BELT - .1, BELT + .55, .15, cream), (W3 - .4, W3 - .05, .13, cream), (H3 + .55, H3 + .95, .13, cream), (CORN, CORN + .9, .35, pale), (CORN + .9, PAR - .4, .05, brick), (PAR - .45, PAR - .15, .2, pale)): X.box(m, u0, u1, a, b, -.5 if a > CORN else -.1, d)
        n = round((u1 - u0) / 3.15); s = (u1 - u0) / n
        for i in range(n):
            u = u0 + (i + .5) * s; X.box(glass, u - .6, u + .6, W1, H1 - .4, -.1, .04); X.box(glass, u - .6, u + .6, W2, H2, -.1, .04); X.box(cream, u - .8, u + .8, H2, H2 + .3, -.1, .14); X.box(cream, u - .8, u + .8, H1 - .4, H1 - .15, -.1, .14)
            X.relief(pale, arch(u, W3, H3 + .25, .95, 7).difference(arch(u, 20, H3, .62, 7)), .14, -.1); X.relief(glass, arch(u, W3, H3, .62, 7), .04, -.1)
    for a0, a1 in ((77.9, 85.9), (-36.2, -28.6)): F.block(p(BRICK, DARK), (-12.8, -8.0, a0, a1), 26.5, 29.4); F.block(roof, (-12.8, -8.0, a0, a1), 29.4, 29.8, .4)

    # ---------------------------------------------------------------- the pavilions opposite Degraves and Elizabeth Streets
    def pavilion(narrow, arches):
        X = W.moved(d=.45); lo, hi = narrow[0] - 4.4, narrow[-1] + 4.4; F.block(cream, (FRONT - .45, FRONT + 1, lo, hi), 2.5, CORN + 1.5); bands(X, U(hi), U(lo), CORN + .8); parapet(X, U(hi), U(lo), CORN + 1.8, PAR + .9)
        for m in narrow:
            triple(X, U(m))
            for e in (-1, 1): rusticated(X, U(m) + e * 3.45 - 1.0, U(m) + e * 3.45 + 1.0, 9.7, CORN + .7, .3); X.box(pale, U(m) + e * 3.45 - .85, U(m) + e * 3.45 + .85, 22.9, 24.3, 0, .45)
        for m in arches:
            u = U(m); X.box(brick, u - 6.2, u + 6.2, W2 - .1, 22.7, -.1, .05); X.relief(pale, _band(u, 11.3, 6.05, 4.1, 5.1, 3.0, 14), .32, -.1); X.relief(glass, _band(u, 11.3, 5.1, 3.0, 0, 0, 14), .05, -.1); X.box(pale, u - 6.2, u + 6.2, 10.9, 11.35, -.1, .4)
            for x in (-3.4, -1.7, 0, 1.7, 3.4): X.box(pale, u + x - .09, u + x + .09, 11.3, 11.3 + 3.0 * math.sqrt(1 - (x / 5.1) ** 2), 0, .16)
            for x in (-4.7, -1.57, 1.57, 4.7): bay(X.moved(d=.06), u + x, (2, 3))
        A = (FRONT + .9, -7.4, lo + .4, hi - .4); F.block(darkbrick, A, 26.5, 29.0); F.block(cream, A, 28.7, 29.1, .2); F.block(roof, A, 29.0, 29.18, -.3); Y = F.wall(-7.4, 0, 'E')
        for m in arches:
            Y.relief(pale, Polygon([(m - 4.2, 29.0), (m + 4.2, 29.0), (m, 30.4)]), .25, -.6)
        for k in np.arange(lo + 2, hi - 1.5, 2.2): Y.relief(pale, arch(k, 27.2, 28.6, .62, 7).difference(arch(k, 27, 28.35, .4, 7)), .12, -.1); Y.relief(dark, arch(k, 27.2, 28.35, .4, 7), .05, -.1)
        for m in (narrow[0], narrow[-1]): small_dome(-12.6, m, 29.3); [knob(FRONT + .3, m + e * 3.5, PAR + .6) for e in (-1, 1)]; F.block(pale, (-8.4, -7.2, m - .5 + 3.4 * (1 if m == narrow[-1] else -1), m + .5 + 3.4 * (1 if m == narrow[-1] else -1)), 29, 31.6)
    pavilion((15.0, 36.2), (25.6,)); pavilion((-97.0, -75.4, -53.8), (-86.2, -64.6))

    # ---------------------------------------------------------------- the clock tower
    a, b = -75.4, -12.9; h = 4.15; q = lambda k: (b - k, b + k, a - k, a + k); F.block(brick, q(h), 26, 41.2); F.block(cream, q(h), 26, 28.4, .2); F.block(pale, q(h), 28.2, 28.5, .35)
    for i in range(9): F.block(cream, q(h), 29.1 + i * .98, 29.55 + i * .98, .1)
    F.block(cream, q(h), 37.9, 41.5, .12); F.block(pale, q(h), 41.4, 41.75, .45); F.block(pale, q(h), 41.75, 42.15, .85); F.block(cream, q(h), 42.1, 45.2, -.1); F.block(shade, q(1.9), 42.2, 45.0, 2.2)
    for x in (-1, 1):
        for y in (-1, 1): c = (b + x * 3.05, a + y * 3.05); F.block(cream, (c[0] - 1.1, c[0] + 1.1, c[1] - 1.1, c[1] + 1.1), 42.1, 45.6); F.block(pale, (c[0] - 1.1, c[0] + 1.1, c[1] - 1.1, c[1] + 1.1), 45.4, 45.9, .3); F.block(cream, (c[0] - 1, c[0] + 1, c[1] - 1, c[1] + 1), 45.9, 46.7); F.plan(pale, gon(*c, 1.15, 8), 46.7, 47.3, taper=.55, about=c)
    white, hand = p('#f1efe2', LIT), p('#20211f', DARK)
    for side in 'NESW':
        X = F.wall(b, a, side).moved(d=h + .1); _clock(X, 0, 39.0, 1.62, pale, white, hand); X.relief(pale, _band(0, 39.0, 2.45, 2.35, 2.05, 1.95, 12, 20, 160), .4, -.1)
        X.box(cream, -2.7, 2.7, 28.4, 31.4, -.1, .12); X.relief(pale, arch(0, 29, 32.5, 1.0, 9), .24, -.1); X.relief(glass, arch(0, 28.8, 32.1, .62, 9), .3, .1); [X.box(glass, e * 1.75 - .5, e * 1.75 + .5, 28.8, 31.0, 0, .2) for e in (-1, 1)]
        X.box(cream, -2.5, 2.5, 35.0, 37.0, -.1, .1); [X.box(dark, x - .22, x + .22, 35.4, 36.6, 0, .16) for x in (-1.65, -.55, .55, 1.65)]
        for e in (-1, 1): X.box(pale, e * 2.55 - .35, e * 2.55 + .35, 37.6, 41.4, -.1, .28); X.box(pale, e * 3.75 - .35, e * 3.75 + .35, 38.4, 41.4, -.1, .2)
        X.box(pale, -1.9, 1.9, 42.1, 43.0, -.1, .75); X.relief(pale, Polygon([(-2.2, 45.0), (2.2, 45.0), (0, 46.3)]), .1, -1.2); X.box(dark, -1.6, 1.6, 43.1, 44.5, -.3, .02)
        Y = F.wall(b, a, side).moved(d=2.1); Y.relief(cream, arch(0, 45.2, 50.0, 1.1, 9).difference(arch(0, 46.4, 49.3, .55, 9)), .55, -.1); Y.relief(dark, arch(0, 46.4, 49.3, .55, 9), .1, -.1); [Y.box(pale, e * 1.15 - .28, e * 1.15 + .28, 45.6, 49.6, 0, .8) for e in (-1, 1)]; Y.box(pale, -1.6, 1.6, 49.6, 49.95, 0, .95); Y.relief(pale, Polygon([(-1.7, 49.95), (1.7, 49.95), (0, 50.8)]), .95, -.2)
    F.plan(cream, gon(b, a, 2.45, 8), 45.2, 50.7); F.plan(pale, gon(b, a, 2.7, 8), 50.4, 50.9); slate = p('#5d6461'); _round(F, slate, None, b, a, 2.2, 50.9, 53.0, 12); F.plan(slate, gon(b, a, .62, 8), 52.9, 54.0); F.plan(slate, gon(b, a, .85, 8), 54.0, 54.9, taper=.15, about=(b, a)); F.plan(hand, gon(b, a, .09, 5), 54.8, 60.0)

    # ---------------------------------------------------------------- the corner of Swanston Street
    plan = T([(-5.1, 100.9), (14.1, 100.9), (14.3, 130.4), (6.1, 130.2), (5.6, 129.7), (1.3, 125.3), (-1.7, 128.0), (-13.6, 116.4), (-11.0, 113.5), (-15.1, 109.8), (-15.9, 109.8), (-16.0, 101.1)]); K = Polygon(plan); C2, P2 = 25.8, 28.2; grow = lambda k: K.buffer(k, join_style='mitre')
    ext(cream, K, 2.5, C2); ext(stone, grow(.12), 2.5, 9.6)
    for z0, z1, k, m in ((BELT - .35, W2 - .35, .14, cream), (W2 - .36, W2 - .12, .3, pale), (C2, C2 + .25, .4, pale), (C2 + .5, C2 + .9, .9, pale), (C2 + .9, C2 + 1.1, 1.05, pale), (C2 + .2, C2 + .55, .3, shade)): ext(m, grow(k), z0, z1)
    ext(roof, grow(-.4), C2 + 1, C2 + 1.35); rim = K.difference(grow(-.55)); ext(cream, rim, C2 + 1.05, C2 + 1.45); ext(pale, rim.buffer(.12, join_style='mitre'), P2 - .25, P2); ext(shade, K.buffer(-.18).difference(grow(-.38)), C2 + 1.3, P2 - .2)
    def face(q0, q1):
        """The wall from one survey corner to the next, seen from outside, and its half length."""
        (b0, a0), (b1, a1) = T([q0, q1]); return F.wall((b0 + b1) / 2, (a0 + a1) / 2, math.degrees(math.atan2(a0 - a1, b1 - b0))), math.hypot(b1 - b0, a1 - a0) / 2
    for q0, q1, big in (((-15.95, 101.1), (-15.95, 109.8), True), ((-15.1, 109.8), (-11.0, 113.5), False), ((1.3, 125.3), (5.6, 129.7), False), ((6.1, 130.3), (14.3, 130.4), True), ((14.2, 130.4), (14.2, 120.5), True)):
        X, half = face(q0, q1)
        if big: triple(X, 0, 2.3); [rusticated(X, e * (half - .85) - .85, e * (half - .85) + .85, 9.7, C2 - .2, .26) for e in (-1, 1)]
        else:                                                                              # beside the great arch, a lesser one each side with its own clocks
            triple(X, 0, min(2.3, half - .1), False); X.relief(pale, arch(0, 6.5, 13.0, 2.35, 13).difference(arch(0, 5.5, 12.4, 1.8, 13)), .32, -.1); X.relief(p('#1b1c1a', DARK), arch(0, 6.5, 12.4, 1.8, 13), .2, -.1)
            X.box(p('#e0b32a', LIT), -1.6, 1.6, 10.2, 10.6, .1, .3); [(X.relief(white, Polygon(gon(x, 11.0, .34, 10)), .34, .1), X.box(hand, x - .03, x + .03, 11.0, 11.26, .3, .4)) for x in (-1.2, -.4, .4, 1.2)]
    X, half = face((14.15, 120.5), (14.1, 100.9)); Y, h2 = face((14.1, 100.9), (-5.1, 100.9))      # toward the concourse and the tracks: brick
    for Z, hh in ((X, half), (Y, h2)):
        Z.box(brick, -hh + 1.2, hh - 1.2, 14, C2 - .6, -.1, .06); Z.box(cream, -hh, hh, W3 - .5, W3 - .1, -.1, .16); n = round((2 * hh - 2.4) / 3.0)
        for i in range(n):
            u = -hh + 1.2 + (i + .5) * (2 * hh - 2.4) / n; Z.box(glass, u - .6, u + .6, W2, H2, -.1, .1); Z.box(cream, u - .8, u + .8, H2, H2 + .3, -.1, .18); Z.relief(pale, arch(u, W3, H3 + .3, .95, 7).difference(arch(u, 20, H3, .62, 7)), .18, 0); Z.relief(glass, arch(u, W3, H3, .62, 7), .1, 0)
    for c in ((-12.2, 105.2), (8.6, 126.2)): small_dome(*c, P2 + .1, 2.95, 33.8)
    for c in T([(-15.2, 101.9), (-15.0, 109.2), (6.8, 129.5), (13.5, 129.6), (13.4, 122.0), (-7.2, 101.8)]): knob(*c, P2 - .3, .6)
    # the great arch: a dark mouth, the row of clocks over yellow boards, the station's name, and the glass behind
    X, half = face((-13.6, 116.4), (-1.7, 128.0)); G = 6.5; hw = 4.65
    for e in (-1, 1): rusticated(X, e * 7.1 - 1.15, e * 7.1 + 1.15, 9.7, C2 - .1, .5); X.box(stone, e * 7.1 - 1.2, e * 7.1 + 1.2, G, 9.7, -.1, .55); X.box(pale, e * 7.1 - 1.0, e * 7.1 + 1.0, 22.6, 24.4, 0, .7)
    X.relief(pale, arch(0, G, 17.7, 5.75, 19).difference(arch(0, G - 1, 16.6, hw, 19)), .42, -.1); X.relief(p('#1b1c1a', DARK), arch(0, G, 16.6, hw, 19), .17, -.1)
    for k in range(13): t = math.pi * (k + .5) / 13; r0, r1 = 4.75, 5.85; c = 16.6 - hw; w = .09; X.relief(shade, Polygon([(r0 * math.cos(t - w / r0), c + r0 * math.sin(t - w / r0)), (r1 * math.cos(t - w / r1), c + r1 * math.sin(t - w / r1)), (r1 * math.cos(t + w / r1), c + r1 * math.sin(t + w / r1)), (r0 * math.cos(t + w / r0), c + r0 * math.sin(t + w / r0))]), .47, .3)
    X.relief(p('#4c5a48', GLASS), ellipse(0, 11.95, hw - .15, hw - .15, 25, 0, 180).intersection(rect(-9, 13.5, 9, 17)), .24, 0); [X.box(frame, x - .06, x + .06, 13.4, 11.95 + math.sqrt(4.5 ** 2 - x * x), .1, .32) for x in (-3.2, -1.6, 0, 1.6, 3.2)]
    X.box(p('#24372f'), -4.55, 4.55, 12.75, 13.55, 0, .4); X.box(p('#e9c65a', LIT), -2.9, 2.9, 13.0, 13.3, .3, .44); X.box(p('#f0c93d', LIT), -4.55, 4.55, 11.35, 11.85, 0, .4); X.box(frame, -4.6, 4.6, 11.8, 12.8, 0, .32)
    for i in range(9): X.relief(white, Polygon(gon((i - 4) * 1.0, 12.28, .38, 10)), .42, .2); X.box(hand, (i - 4) * 1.0 - .03, (i - 4) * 1.0 + .03, 12.28, 12.56, .4, .46)
    X.box(cream, -5.9, 5.9, 19.3, 19.7, -.1, .4); X.box(p('#2c3a38', GLASS), -5.3, 5.3, 19.8, 22.0, -.1, .1); X.box(pale, -5.9, 5.9, 22.0, 22.5, -.1, .55)
    for i in range(5): x = (i - 2) * 2.62; X.relief(p('#6a6055'), rect(x - .3, 19.75, x + .3, 22.0), .5, 0); X.box(cream, x + .3, x + .75, 19.75, 22, -.1, .16) if i < 4 else None; X.box(cream, x - .75, x - .3, 19.75, 22, -.1, .16) if i else None
    X.relief(cream, Polygon([(-8.3, C2 + .1), (8.3, C2 + .1), (0, 29.4)]), .1, -2.2); [X.relief(pale, Polygon([(e * 8.9, C2 + .5), (0, 29.3), (0, 30.1), (e * 9.1, C2 + 1.15)]), .95, -2.3) for e in (-1, 1)]
    Y = X.moved(d=1.05); _clock(Y, 0, 26.5, .95, pale, white, hand); Y.relief(cream, Polygon(gon(0, 26.5, 1.75, 12)), .02, -1.2)
    for e in (-1, 1): q = X.P(e * 7.1, 0, -.9) - F.O; knob(float(q @ F.B), float(q @ F.A), P2 - .3, 1.05)
    # the great dome on its eight-sided drum
    cb, ca = T([(-1.8, 116.5)])[0]; o = lambda r: gon(cb, ca, r / math.cos(math.pi / 8), 8); F.plan(cream, o(7.9), 26.5, 31.2); F.plan(pale, o(8.0), 28.4, 28.7); F.plan(pale, o(8.35), 30.6, 31.1); F.plan(cream, o(7.8), 31.0, 31.5)
    for k in range(8):
        Y = F.wall(cb, ca, k * 45).moved(d=7.9); [Y.box(dark, x - .5, x + .5, 29.0, 30.3, -.1, .06) for x in (-1.6, 0, 1.6)]
        if k % 2: Z = F.wall(cb, ca, k * 45).moved(d=7.3); Z.relief(rib, Polygon(gon(0, 33.9, 1.05, 12)), .35, -1.6); Z.relief(dark, Polygon(gon(0, 33.9, .68, 10)), .42, .2)
    _round(F, copper, rib, cb, ca, 7.7, 31.5, 39.3, 8, 8, 1.25, 3); F.plan(rib, o(7.8), 31.45, 31.9)
    F.plan(rib, o(1.6), 39.0, 39.5); F.plan(dark, o(1.0), 39.5, 41.2); [F.plan(rib, gon(cb + 1.25 * math.cos(k * math.pi / 4), ca + 1.25 * math.sin(k * math.pi / 4), .16, 5), 39.5, 41.3) for k in range(8)]; F.plan(rib, o(1.65), 41.2, 41.6)
    F.plan(copper, o(1.5), 41.6, 42.7, taper=.4, about=(cb, ca)); F.plan(rib, o(.45), 42.6, 44.2, taper=.3, about=(cb, ca)); F.plan(p('#d9d9d2'), gon(cb, ca, .08, 5), 44, 50.5); F.wall(cb, ca, 'W').box(p('#24346e'), .06, 2.3, 48.9, 50.3, -.03, .03)

    # ---------------------------------------------------------------- the awning and shops along Flinders Street
    shop = p('#26302f', GLASS)
    for a0, a1, b, z in ((-101, -50.1, -22.7, 9.0), (-50.1, 10.7, -21.9, 9.1), (10.7, 39.8, -22.6, 9.5), (39.8, 114.8, -21.2, 10.3)):
        F.block(roof, (b, FRONT, a0, a1), z, z + .28); F.block(p('#5b4a3c', DARK), (b - .1, b + .1, a0, a1), z - .35, z + .32); n = round((a1 - a0) / 4.1); s = (a1 - a0) / n
        for i in range(n): u = U(a0 + (i + .5) * s); W.box(shop, u - 1.6, u + 1.6, z - 4.2, z - .6, 0, .62 if (10 < -u < 41 or -101 < -u < -50) else .34)
        for i in range(n // 2 + 1): F.plan(frame, gon(b + .35, a0 + .3 + i * (a1 - a0 - .6) / (n // 2), .1, 5), 3.2, z)
    # the low range beyond the turret: an arcade under a flat roof
    q = (FRONT - .1, 2.2, -179, -129.7); F.block(p('#8a6a50', DARK), q, 2.5, 9.6); F.block(roof, q, 9.6, 10.1, .3)
    for i in range(9): X = W.moved(d=.1); u = 132.6 + i * 5.45; X.relief(cream, arch(u, 3, 8.6, 2.3, 9).difference(arch(u, 2, 8.2, 1.9, 9)), .15, -.1); X.relief(dark, arch(u, 3, 8.2, 1.9, 9), .05, -.1)

    # ---------------------------------------------------------------- the platforms: roofs on posts, stairs up and ramps down
    steel = p('#6b332c', DARK); deck = p('#77756f', DARK); edge = p('#d9c04a', DARK); plate = p('#c3c5c2', DARK)
    roofs = [[(-5.0, -179), (.7, -179), (.7, -129), (.3, 81.2), (-5.0, 81.2)], [(9.7, -29.7), (18.6, -29.8), (19.6, 85.9), (10.7, 85.9)], [(25.5, -29.6), (32.8, -29.7), (34.5, 14.7), (35.3, 56.5), (35.0, 85.7), (27.1, 85.8)],
             [(43.0, -30), (49.8, -30.2), (54.4, 28.5), (56.9, 58.2), (57.8, 85.6), (46.4, 85.6), (46.3, 70), (44.5, 15.3)], [(56.7, -29.9), (63.2, -30.6), (71.2, 30.5), (73.9, 60.9), (74, 85.5), (66.1, 85.5)],
             [(67.4, -78.9), (76.0, -78.9), (76.3, -68.1), (83.3, -26.7), (89, 16.8), (92.6, 53.1), (94.3, 85.3), (86.0, 85.3), (83.3, 50.6), (80.7, 23.4), (71.5, -44.8)]]
    for k, q in enumerate(roofs):
        q = Polygon(T(q)); ext(plate, q, 9.75, 10.05); ext(steel, q.buffer(-.02).difference(q.buffer(-.3)), 9.35, 9.78); lo, hi = q.bounds[1], q.bounds[3]
        if k: d = q.buffer(-.7); ext(deck, d, 3, 5.35); ext(edge, d.buffer(-.1).difference(d.buffer(-.4)), 5.3, 5.39)
        for a in np.arange(lo + 3, hi - 2, 8.2):
            c = q.intersection(rect(-99, a - .1, 199, a + .1)); b = c.centroid.x
            for x in ((-1.9, 1.9) if k else (1.6,)): F.plan(steel, gon(b + x, a, .13, 5), 3, 9.8)
            if k: F.wall(b, a, 'N').box(steel, -(c.bounds[2] - c.bounds[0]) / 2 + .4, (c.bounds[2] - c.bounds[0]) / 2 - .4, 9.2, 9.45, -.1, .1)
    for b0, b1 in ((12.2, 18.0), (28.0, 33.8), (49.0, 55.3), (66.8, 72.3), (86.3, 92.2)):          # stairs and escalators up to the concourse
        a0, a1 = (72.9, 85.7) if b0 < 80 else (63.6, 85.4); b0, b1 = b0 - .75, b1 - .75; F.block(p('#54656a', GLASS), (b0 + .1, b1 - .1, a0 + .1, a1), 10.0, 13.6); F.block(steel, (b0, b1, a0, a1), 10.0, 10.9); F.frustum(plate, (b0 - .3, b1 + .3, a0 - .5, a1), ((b0 + b1) / 2 - .05, (b0 + b1) / 2 + .05, a0 - .5, a1), 13.6, 14.8)
        for a in np.arange(a0 + .15, a1, 3.1): F.block(steel, (b0, b1, a - .12, a + .12), 10.8, 13.6)
    for b0, b1 in ((8.8, 16.8), (25.9, 30.3), (41.8, 45.8), (53.8, 57.8)):                          # the stepped roofs over the ramps to the subway
        for i in range(5): a1 = -30.2 - i * 7.0; z = 9.0 - i * .62; F.block(darkbrick, (b0 + .2, b1 - .2, a1 - 7.0, a1), 3, z); F.block(plate, (b0, b1, a1 - 7.1, a1), z, z + .25)
    F.block(dark, (68.2, 76.2, -104, -79.2), 3, 8.6); F.block(p('#4b4d4c', DARK), (67.6, 76.8, -104.6, -79.0), 8.6, 9.0)
    for a in (57.6, 40.2, 15.6, -8.0):                                                             # the wires' portals
        for z in (11.9, 12.7): F.block(steel, (.8, 90 + a * .07, a - .12, a + .12), z, z + .16)
        for b in (1.4, 22.5, 40.0, 60.2 + a * .07, 88 + a * .07): F.block(steel, (b - .15, b + .15, a - .15, a + .15), 3, 12.8)
        for b in np.arange(2.5, 86, 5.2): F.block(steel, (b - .06, b + .06, a - .06, a + .06), 12.0, 12.75)

    # ---------------------------------------------------------------- the concourse over the tracks and the canopy on Swanston Street
    con = Polygon(T([(-5.3, 85.9), (74.0, 85.5), (74.0, 75.9), (92.1, 75.6), (92.5, 85.3), (102.0, 85.5), (104.2, 93.5), (109.7, 113.1), (105.4, 114.4), (105.4, 120.5), (14.2, 120.5), (14.1, 100.9), (-5.1, 100.9)])); tan = p('#9d9384', DARK)
    ext(p('#a39a8b', DARK), con, 9.3, 14.6); ext(p('#c9c4b8', DARK), con.buffer(.15, join_style='mitre'), 14.5, 15.0); ext(tan, con.buffer(-.4, join_style='mitre'), 14.9, 15.2); ext(dark, Polygon(T([(-3, 100), (92, 100), (92, 101), (-3, 101)])), 2, 9.4)
    ext(p('#7d6a58', DARK), Polygon(T([(93, 86.2), (101.4, 86.2), (103.6, 93.7), (108.9, 112.8), (104.8, 114), (104.8, 138), (93, 138)])), -.5, 9.4)
    X = F.wall(-.8, 85.8, 'S'); X.box(p('#4d5c60', GLASS), 1, 72, 10.4, 13.4, -.1, .12); [X.box(steel, u - .1, u + .1, 10.2, 13.5, 0, .2) for u in np.arange(1, 73, 3.55)]
    Y, h2 = F.wall(*T([(106.7, 103.3)])[0], 106), 9.5; Y.box(p('#4d5c60', GLASS), -h2, h2, 10.4, 13.6, -.2, .15)
    for b in (15.3, 30.5, 52.0, 70.0, 90.5):                                                      # barrel rooflights
        S = F.wall(b, 101, 'S'); S.relief(p('#6b7475', DARK), ellipse(0, 15.1, 1.5, 1.1, 9, 0, 180), 0, -18.5); [S.relief(plate, ellipse(0, 15.1, 1.6, 1.2, 9, 0, 180).difference(ellipse(0, 15.1, 1.3, .9, 9, 0, 180)), -d, -d - .15) for d in np.arange(0, 18.4, 1.85)]
    for b0, b1, a0, a1 in ((14, 28, 95.6, 97), (32, 48, 96.6, 98), (32, 48, 92.5, 94), (54, 68, 95.5, 96.8), (54, 68, 90, 91.3), (54, 68, 87.4, 88.7)): F.block(p('#cfdade', GLASS), (b0, b1, a0, a1), 15.1, 15.4)
    for b0, b1, a0, a1, z in ((92, 97, 104, 108, 16.6), (98, 102, 109, 111, 16.2), (83, 85, 92, 94, 16), (4, 11, 86.5, 90, 16.3), (95, 99, 90, 93, 16.1)): F.block(grey, (b0, b1, a0, a1), 15.1, z)
    q = (4.5, 111.5, 120.7, 140.8); band = p('#d8b877'); F.block(band, q, 12.5, 13.4); F.block(plate, q, 13.4, 13.55, .3); F.frustum(plate, (q[0] - .2, q[1] + .2, q[2], q[3] + .2), (q[0] + 7, q[1] - 7, 130.4, 131.1), 13.5, 16.3); F.block(p('#eadcb8', LIT), (q[0] + .4, q[1] - .4, q[2] + .4, q[3] - .4), 12.42, 12.52)
    F.block(p('#3a4442', GLASS), (15, 98, 121, 131.5), 6, 12.5); [F.block(band, (b - .35, b + .35, 131.0, 131.8), 6, 12.5) for b in np.arange(15, 99, 6.9)]
    for b in np.arange(6, 111, 7.4): F.plan(p('#3c5044', DARK), gon(b, 139.9, .2, 8), 3, 12.5); F.block(p('#3c5044', DARK), (b - .12, b + .12, 131.6, 140), 12.0, 12.5)
    return p.models('Flinders Street Station')


def _round(F, m, trim, b, a, r, z0, z1, n, ribs=0, r1=.0, mid=0):
    """A round or many-sided dome from z0 to z1, open at r1, ribbed along its corners and `mid` - 1 times between them."""
    t = np.linspace(0, math.pi / 2, 8); k = 1 / math.cos(math.pi / n); prof = [(max(r * math.cos(x) ** .85, r1 or .15), z0 + (z1 - z0) * math.sin(x)) for x in t]; prof = [q for i, q in enumerate(prof) if i == 0 or q[0] < prof[i - 1][0] - 1e-6]
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        F.plan(m, gon(b, a, ra * k, n), za, zb, taper=rb / ra, about=(b, a))
        if not ribs: continue
        A, B = np.array(gon(b, a, ra * k, n)), np.array(gon(b, a, rb * k, n))
        for i in range(n):
            for j in range(mid):
                f = j / mid; q0 = A[i] * (1 - f) + A[(i + 1) % n] * f; q1 = B[i] * (1 - f) + B[(i + 1) % n] * f; w = .3 if j == 0 else .14
                out = F.B * (q0[1] - a) - F.A * (q0[0] - b); trim.beam(F.O + F.B * q0[0] + F.A * q0[1] + UP * za, F.O + F.B * q1[0] + F.A * q1[1] + UP * zb, out / np.linalg.norm(out), w, w)


def _clock(W, u, w, r, rim, face, hand):
    """A clock at ten past ten: a moulded ring, a lit dial, its hours and hands."""
    W.relief(rim, Polygon(gon(u, w, r * 1.24, 20)).difference(Polygon(gon(u, w, r, 20))), .34, -.1); W.relief(face, Polygon(gon(u, w, r, 20)), .12, -.1)
    for i in range(12):
        c, s = math.sin(i * math.pi / 6), math.cos(i * math.pi / 6); k = .05 * r; W.relief(hand, Polygon([(u + r * .74 * c - k * s, w + r * .74 * s + k * c), (u + r * .94 * c - k * s, w + r * .94 * s + k * c), (u + r * .94 * c + k * s, w + r * .94 * s - k * c), (u + r * .74 * c + k * s, w + r * .74 * s - k * c)]), .16, .1)
    for deg, ln, k in ((305, .5, .07), (60, .8, .045)): c, s = math.sin(math.radians(deg)), math.cos(math.radians(deg)); k *= r; W.relief(hand, Polygon([(u - k * s, w + k * c), (u + ln * r * c, w + ln * r * s), (u + k * s, w - k * c)]), .2, .11)
