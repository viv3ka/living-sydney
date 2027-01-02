"""238-242 Flinders Street (1932; student flats since 1999): a cream stepped tower of fourteen storeys from the years when the city's height limit was 132 feet, its middle five lights drawn up between blue-grey piers,
set back twice at the top, with blank party walls and two deep light wells on the east.

Plan, set-backs and wells: the council's tiers (814052: 41.5, 48.5 and 53 m AHD); the point cloud puts the last at 53.7. Lights and floors off "Melbourne (AU), View from Eureka Tower,
Flinders Street Railway Station -- 2019 -- 1462", flattened to the front's plane between its surveyed corners (floors good to 0.3 m); the wells off "Melbourne Flinders Street Swanston Street intersection
2017-10-10". The billboard that hung on its east side in 2017 is left out, as the new building beside it will hide the wall. The back is estimated.
"""
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT

B, A0, A1, MID = -47.6, 60.35, 80.3, 70.3
CREAM, BLUE = '#cdbfa9', '#80878d'


def unilodge():
    K = Kit(); W = K.front(B); cr, blue, pale = K.c(CREAM), K.c(BLUE), K.c('#ddd5c4'); frame = K.c('#3b3d40'); dull = K.c('#b7aa95')
    wells = [(-83.5, -76.6, 73.75, 81), (-67.2, -60.5, 73.75, 81), (-76.2, -72.9, 60, 63.8)]; body = Polygon([(-95.4, A0 + .2), (B - .6, A0 + .2), (B - .6, A1 - .2), (-95.4, A1 - .2)])
    from shapely.geometry import box as rect
    for q in wells: body = body.difference(rect(q[0], q[2], q[1], q[3]))
    K.F.extrude(cr, body.intersection(rect(-96, 50, -52.2, 90)), FOOT, 53.5); K.F.extrude(K.lead, body.intersection(rect(-96, 50, -52.3, 90)).buffer(-.3, join_style=2), 53.5, 53.65); K.F.extrude(cr, body.intersection(rect(-52.3, 50, -40, 90)), FOOT, 41.2)
    rows = [(10.9, 13.3)] + [(14.6 + 3.38 * i, 16.5 + 3.38 * i) for i in range(8)]; u0, u1 = 65.15, 75.45
    # the shoulders, one light to a floor
    for a, b, c in ((A0, u0, 62.75), (u1, A1, 77.9)):
        K.pierced(W, cr, a, b, 10.3, 41.8, [(c - .5, c + .5, *r) for r in rows], 0, -.6)
        for z0, z1 in rows: K.sash(W, frame, c - .5, c + .5, z0, z1, [], [z0 + (z1 - z0) * .6], -.3); W.box(dull, c - .5, c + .5, z1 + .05, z1 + 1.1, -.3, .03)
        for x in (a + .12, b - .12): W.box(pale, x - .12, x + .12, 10.3, 41.9, 0, .1)
        W.box(pale, a, b, 41.7, 42.0, -2.0, .08); W.relief(pale, Polygon([(c - .55, 42.0), (c + .55, 42.0), (c, 42.7)]), .05, -.3)
    # the middle: six blue piers, five lights, ribbed panels under each
    W.box(blue, u0, u1, 10.3, 42.6, -.75, -.52); n = 5; st = (u1 - u0) / n
    for i in range(n + 1): x = u0 + i * st; W.box(blue, max(u0, x - .42), min(u1, x + .42), 10.3, 42.3, -.6, .0); W.box(blue, max(u0, x - .16), min(u1, x + .16), 10.3, 42.9, -.6, .14)
    for i in range(n):
        c = u0 + (i + .5) * st
        for z0, z1 in rows: K.sash(W, frame, c - .62, c + .62, z0, z1, [], [z0 + (z1 - z0) * .6], -.32); W.box(pale, c - .62, c + .62, z0 - .95, z0 - .12, -.5, -.26); [W.box(pale, c + x - .07, c + x + .07, z0 - .95, z0 - .12, -.3, -.2) for x in (-.35, 0, .35)]
        W.relief(pale, Polygon([(c - .62, 41.2), (c + .62, 41.2), (c + .62, 42.9), (c, 43.5), (c - .62, 42.9)]), -.1, -.5); [W.box(pale, c + x - .07, c + x + .07, 41.3, 42.9, -.15, -.03) for x in (-.35, 0, .35)]
    # the first set-back, its corners cut; then the second, with a shallow bay in the middle
    t1 = Polygon([(-53, 60.5), (-49.9, 60.5), (-49.9, 63.4), (-49.3, 63.5), (-48.55, 64.1), (-48.55, 76.8), (-49.1, 77.4), (-49.9, 77.4), (-49.9, 80.2), (-53, 80.2)]); K.F.extrude(cr, t1, 41.0, 48.4); K.F.extrude(pale, t1.buffer(.07, join_style=2), 48.2, 48.5)
    T = K.front(-48.55); S = K.front(-49.9)
    for z0, z1 in ((43.3, 44.9), (46.0, 47.6)):
        for i in range(5): c = MID + (i - 2) * 2.15; T.box(K.glass, c - .5, c + .5, z0, z1, -.1, .03); T.box(frame, c - .5, c + .5, z0 + .9, z0 + .97, 0, .07); T.box(pale, c - .6, c + .6, z0 - .14, z0, -.1, .1)
        for c in (61.9, 78.8): S.box(K.glass, c - .5, c + .5, z0, z1, -.1, .03); S.box(pale, c - .6, c + .6, z0 - .14, z0, -.1, .1)
    for i in range(6): c = MID + (i - 2.5) * 2.15; T.box(pale, c - .1, c + .1, 42.4, 48.9, 0, .12)
    t2 = Polygon([(-54, 60.5), (-51.85, 60.5), (-51.85, 66.6), (-50.85, 67.7), (-50.85, 73.1), (-51.85, 74.1), (-51.85, 80.2), (-54, 80.2)]); K.F.extrude(cr, t2, 48.3, 53.75); K.F.extrude(pale, t2.buffer(.07, join_style=2), 53.6, 54.0)
    for X, cs in ((K.front(-50.85), (68.5, 70.4, 72.3)), (K.front(-51.85), (61.7, 63.4, 65.2, 75.5, 77.2, 79.0))):
        for c in cs:
            for z0, z1 in ((49.0, 50.5), (51.6, 53.1)): X.box(K.glass, c - .45, c + .45, z0, z1, -.1, .03); X.box(pale, c - .55, c + .55, z0 - .14, z0, -.1, .1)
    # the east side: blank walls and the wells' windows; the west: a slit near the front; the back
    for b0, b1 in ((-83.5, -76.6), (-67.2, -60.5)):
        X = K.east(73.75); floors = [13.5 + 3.3 * i for i in range(12)]
        for z in floors:
            for c in (-b1 + 1.3, -b1 + 3.45, -b0 - 1.3): X.box(K.glass, c - .8, c + .8, z, z + 1.5, -.05, .05); X.box(frame, c - .04, c + .04, z, z + 1.5, 0, .09); X.box(pale, c - .85, c + .85, z - .12, z, -.05, .1)
        for X2, s in ((K.F.wall(b0, 0, 'E'), 1),):
            for z in floors: X2.box(K.glass, 75.4, 77.4, z, z + 1.5, -.05, .05)
        X3 = K.F.wall(b1, 0, 'W')
        for z in floors: X3.box(K.glass, -77.4, -75.4, z, z + 1.5, -.05, .05)
    V = K.west(A0 + .2)
    for z in [27.5 + 3.3 * i for i in range(8)]: V.box(K.glass, -51.5, -50.7, z, z + 1.4, -.05, .05); V.box(K.glass, -54.3, -53.5, z + .6, z + 2.0, -.05, .05)
    N = K.back(-95.4)
    for z in [13.5 + 3.3 * i for i in range(12)]:
        for c in (-78, -75.2, -72.4, -69.6, -66.8, -64): N.box(K.glass, c - .8, c + .8, z, z + 1.5, -.05, .05)
    K.plant([(-94, -86, 62, 70, 53.6, 55.0), (-72, -63, 63.5, 70, 53.6, 54.8), (-60, -56, 64, 66, 53.6, 54.9)]); K.shops(W, A0, A1, 10.2, K.c('#6d6a65'), 4); K.awning(W, A0, A1, 10.4, K.c('#3d4650'), t=.5)
    W.box(cr, A0, A1, 10.1, 10.4, -.5, .05); return K.p.models('238 Flinders Street')
