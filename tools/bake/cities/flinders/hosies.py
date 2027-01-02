"""Hosies, 1-5 Elizabeth Street, on the corner of Flinders Street (Mussen, Mackay and Potter, 1954-55): a hotel of the year before the Olympics. A podium like a shop window, three floors of
glass and salmon panels in a pale blue frame, with Richard Beck's abstract mural on its Elizabeth Street end; a terrace under a thin canopy; and a slab of six floors of cream panels and square windows closed at the east
by a wall of glazed tile.

The mural is traced from "AUS Melbourne, Central Business District, Flinders Street 028", squared up on its panel: beer glasses clinking, in pale blue, white,
yellow, slate and brick red on mauve-brown, its shapes placed within about 0.1 m (what it shows, its date and the architects: Rohan Storey, "So very 50s", storeyofmelbourne.org, and The Melburnian, 25 August 2021). The fronts are read off "Flinders Street station Elizabeth Street tram stop 2015-04-12"
and the photographs "Elizabeth Street 002" and from Eureka Tower; the point cloud gives the frame (22.8 m AHD), the slab (b -52.5 to -64.4, 22.9 to 41.6) and the plant (44 to 48). Estimated: the back and the west wall.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT

B, A0, A1 = -47.1, -110.5, -90.9
PANEL = (47.1, 53.9, 8.6, 22.45)                            # the mural's wall on Elizabeth Street: metres back from the front's line, and levels
# (across, up) as shares of the panel
MURAL = [('#9dbccb', [(.242, .843), (.778, .883), (.726, .531), (.546, .513), (.468, .567), (.317, .584)]), ('#8a4a3c', [(.546, .513), (.726, .534), (.72, .376), (.539, .349)]),
         ('#d3ac58', [(.727, .493), (.877, .508), (.744, .121), (.546, .104), (.539, .349), (.72, .376)]), ('#d9b766', [(.317, .584), (.468, .567), (.471, .332), (.367, .314)]),
         ('#c5d0c6', [(.137, .603), (.253, .592), (.286, .254), (.454, .269), (.464, .118), (.171, .113)]), ('#4b4d55', [(.253, .592), (.317, .584), (.367, .314), (.471, .332), (.463, .27), (.286, .254)])]


def hosies():
    K = Kit(); W, E = K.front(B), K.east(A1); pink, pinker, frame, cream = K.c('#bd8578', .38), K.c('#a97267', .38), K.c('#a7b3bf'), K.c('#cdbda0'); dark = K.c('#3a3f46')
    K.block(K.c('#77706c'), -64.3, B - 1.0, A0 + .1, A1 - .6, FOOT, 22.3); K.block(K.c('#9b9a96'), -64.2, B - .9, A0 + .3, A1 - .7, 22.3, 22.45)
    # the frame, and six bays of glass drawn back in it
    u0, u1 = A0 + .32, A1 - .32; W.box(frame, A0, u0, 8.4, 22.8, -1.0, .1); W.box(frame, u1, A1, 8.4, 22.8, -1.0, .1); W.box(frame, A0, A1, 22.45, 22.8, -1.0, .1); d = -.5
    rows = [(9.05, 11.95), (13.35, 16.3), (17.7, 20.6)]; n = 6; s = (u1 - u0) / n; lo = 8.0
    for z0, z1 in rows + [(22.45, 22.45)]:
        W.box(pink, u0, u1, lo, z0, -1.0, d)
        for i in range(n):
            x = u0 + i * s
            for k in range(1, 4): W.box(pinker, x + .2 + (s - .4) * k / 4 - .025, x + .2 + (s - .4) * k / 4 + .025, lo + .08, z0 - .08, d - .05, d + .05)
        if z1 > z0:
            W.box(K.glass, u0, u1, z0, z1, -1.0, d - .15)
            for i in range(n):
                x = u0 + i * s; W.box(pink, x + .72, x + .8, z0, z1, d - .3, d + .02); W.box(pink, x + .16, x + s - .16, z1 - .68, z1 - .6, d - .3, d + .02); W.box(pinker, x + .1, x + s - .1, z0 - .05, z0 + .03, d - .1, d + .07); W.box(pinker, x + .1, x + s - .1, z1 - .03, z1 + .05, d - .1, d + .07)
        lo = z1
    for i in range(n + 1): x = min(max(u0 + i * s, u0 + .08), u1 - .08); W.box(pink, x - .17 if i else u0, x + .17 if i < n else u1, 8.0, 22.45, -.9, d + .1)
    mural(K, E, frame)
    # Elizabeth Street beyond the mural: three bays of the same glass, then the tiled wall coming down to the street
    a, b = 53.9, 60.1; E.box(frame, b - .25, b, 8.4, 25.9, -.5, .1); lo = 8.0
    for z0, z1 in rows + [(22.9, 25.3), (25.9, 25.9)]:
        E.box(pink, a, b - .25, lo, z0, -.6, -.1)
        if z1 > z0:
            E.box(K.glass, a, b - .25, z0, z1, -.6, -.22)
            for i in range(4): x = a + .1 + (b - .45 - a) * i / 3; E.box(pink, x - .09, x + .09, z0, z1, -.4, .0)
            E.box(pink, a, b - .25, z1 - .68, z1 - .6, -.4, -.08)
        lo = z1
    tile = K.c('#bd8a55', .36); E.box(tile, b, 64.35, 8.5, 41.7, -.5, -.05); E.box(tile, 52.7, b, 25.9, 41.7, -.5, -.05)
    for i in range(6):
        z = 24.0 + i * 3.02
        for x in (60.9, 62.1, 63.3): E.box(K.glass, x - .32, x + .32, z + .2, z + 1.05, 0, .06); E.box(frame, x - .36, x + .36, z + .14, z + .2, 0, .09)
    for z in (10, 13.4, 17.4, 21):
        for x in (61.4, 63.2): E.box(K.glass, x - .32, x + .32, z + .2, z + 1.05, 0, .06)
    # the terrace: glass, fins, and the canopy standing out over them
    T = K.front(-52.5); T.box(K.glass, A0 + .3, A1 - .3, 22.9, 25.2, -.3, .0)
    for x in np.linspace(A0 + .3, A1 - .4, 10): T.box(cream, x - .05, x + .05, 22.5, 25.2, -.1, .1)
    for x in np.linspace(A0 + 2.2, A1 - 2.2, 5): T.relief(cream, Polygon([(x - .09, 22.45), (x + .09, 22.45), (x + .09, 25.3), (x - .09, 25.3)]), 2.6, .0)
    K.block(dark, -52.6, -48.1, A0 + .2, A1 + .3, 25.3, 25.75); K.block(cream, -52.6, -48.3, A0 + .3, A1 + .2, 25.18, 25.3)
    # the slab
    K.block(K.c('#a89d8a'), -64.3, -52.95, A0 + .1, A1 - .4, 22.4, 41.5); K.roof(K.c('#8d9195'), -64.2, -52.9, A0 + .3, A1 - .5, 41.5); T.box(frame, A0, A0 + .28, 25.75, 41.9, -.5, .12); T.box(frame, A1 - .28, A1, 25.75, 41.9, -.5, .12); T.box(frame, A0, A1, 41.55, 41.9, -.5, .12)
    u0, u1 = A0 + .28, A1 - .28; n = 6; s = (u1 - u0) / n; fl = [26.35 + i * 2.56 for i in range(6)]
    K.grid(T, cream, K.c('#6a5a50'), u0, u1, 25.75, 41.55, [(u0 + i * s + .42, u0 + (i + 1) * s - .42) for i in range(n)], [(z + .25, z + 1.95) for z in fl], d=.0, mull=1)
    for i in range(1, n * 2): x = u0 + i * s / 2; T.box(K.c('#bcab8e'), x - .03, x + .03, 25.75, 41.5, -.05, .05) if i % 2 == 0 else None
    N = K.back(-64.3); K.grid(N, K.c('#b8ac98'), dark, -A1 + .0, -A0, FOOT, 41.7, [(x, x + 1.6) for x in np.arange(92.4, 109, 3.1)], [(z + .25, z + 1.85) for z in [10 + i * 3.1 for i in range(5)] + fl], d=.08)
    X = K.west(A0 + .15); X.box(K.c('#c6ccd1'), -64.3, -52.6, 22.4, 41.7, -.1, .1); X.box(K.c('#a7a39c'), -64.3, B - .1, FOOT, 22.4, -.1, .1)
    K.plant([(-64.2, -59.9, -103.7, -95.8, 41.5, 47.9), (-63, -57, -95.5, -91.8, 41.5, 44.1), (-62, -56, -109.5, -105.8, 41.5, 44.2), (-59.5, -56.5, -103, -99, 41.5, 42.9)], K.c('#a9b6bf')); mast = K.c('#9aa0a4')
    for b, a, z in ((-61, -96.5, 51.5), (-62.5, -99, 50.2), (-61, -102.5, 51.0), (-60.3, -100.6, 49.9)): K.block(mast, b - .05, b + .05, a - .05, a + .05, 47.8, z); K.block(mast, b - .16, b + .16, a - .12, a + .12, z - 1.6, z - .3)
    # shops: lit glass, and an awning that turns the corner
    K.shops(W, A0, A1, 7.6, K.c('#77716b'), 6, hw=.2); E.box(K.shop, 47.5, 64.0, 4.4, 7.0, -.5, -.3); E.box(K.dark, 47.1, 64.35, FOOT, 4.5, -.5, -.2); E.box(pink, 47.1, 64.35, 7.0, 8.45, -.5, .0); W.box(pink, A0, A1, 7.5, 8.4, -.6, .0)
    for x in np.linspace(47.4, 64.1, 7): E.box(K.c('#77716b'), x - .25, x + .25, FOOT, 7.2, -.5, .0)
    aw = K.c('#d9d6cc'); K.awning(W, A0, A1 + 2.8, 8.0, aw, t=.5); E.box(K.zinc, 47.0, 64.3, 7.8, 7.95, 0, 2.7); E.box(aw, 47.0 - 3.6, 64.3, 7.5, 8.0, 2.7, 2.82)
    return K.p.models('Hosies')


def mural(K, E, frame):
    u0, u1, z0, z1 = PANEL; E.box(frame, u0 - .1, u0 + .22, 8.4, 22.8, -1.0, .32); E.box(frame, u0 - .1, u1, z1, 22.8, -1.0, .32); E.box(frame, u1 - .1, u1, 8.4, 22.8, -1.0, .32)
    E.box(K.c('#85716a'), u0 + .1, u1, 8.0, z1, -1.0, .2)
    w = u1 - u0 - .32
    for c, q in MURAL: E.relief(K.c(c, .3), Polygon([(u0 + .22 + x * w, z0 + y * (z1 - z0)) for x, y in q]), .25, .1)
