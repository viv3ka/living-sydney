"""Riverview House, 274-282 Flinders Street, on the corner of Elizabeth Street (1972, reclad 2019): a podium of white panels and two storeys of windows between charcoal fins, and, drawn
back over a dark terrace, thirteen floors whose fins stand before the glass, cream and charcoal by turns, shifted one along on each floor, with an orange one in place of every
fourth on every other floor. Behind it on Elizabeth Street a white frame of eight storeys.

Plan and heights: the council's tiers (814888) and the point cloud (podium 17.7, the tower from 19.9 to 69.4 m AHD; its front at b -52.3). Fins, floors and the rule their colours follow: "AUS Melbourne, Central Business
District, Flinders Street 025", its camera solved (within 0.3 m) and both fronts flattened, and the 2019 photograph from Eureka Tower, which shows the whole tower. "Elizabeth
Street 002" for the other street. The corner screen and the hanging signs change with their hirers: the screen is dark by day and lit at night, the blades plain in the colours they had.
The tower's north and east faces are taken to match, and the lettering is left out.
"""
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.flinders.kit import Kit, DARK, GLASS, LIT, FOOT

B, A0, A1 = -47.25, -60.55, -32.6
T = (-78.55, -52.3, -61.0, -34.85); SOFFIT, TOP, N = 19.9, 69.4, 13
WHITE, CHAR, CREAM = '#cfd0d4', '#4b5058', '#d3cab6'


def riverview():
    K = Kit(); white, char, cream, orange = K.c(WHITE), K.c(CHAR), K.c(CREAM), K.c('#bf7448', .33); bronze = K.c('#35322f'); W, E = K.front(B), K.west(A0)
    body = K.c('#6e6e70'); K.F.extrude(body, Polygon([(-118.5, A0 + .5), (B - .5, A0 + .5), (B - .5, A1), (-85.8, A1), (-85.8, -34.2), (-94.7, -34.2), (-94.7, -23.7), (-118.5, -23.7)]), FOOT, 17.0); K.block(K.c('#7c7f7a'), -94.5, B - .6, A0 + .6, A1 - .1, 17.0, 17.12); K.block(K.c('#5e7d4f'), -52.2, B - 1.3, -48, -35.5, 17.1, 17.18)
    def podium(X, u0, u1, n, first):
        """Panels, two rows of lights, and a pair of fins at each bay's edge."""
        X.box(white, u0, u1, 15.95, 17.6, -.5, .1); X.box(white, u0, u1, 12.65, 13.45, -.5, .0); X.box(white, u0, u1, 9.3, 10.25, -.5, .0); X.box(K.glass, u0, u1, 10.2, 16.0, -.5, -.35); s = (u1 - u0) / n
        X.box(bronze, u0, u1, 17.58, 17.72, -.56, .14); X.box(K.p('#8fa6a8', GLASS), u0, u1, 17.72, 18.25, -.2, -.14)
        for i in range(n + 1):
            x = min(max(u0 + i * s, u0 + .3), u1 - .3)
            for z0, z1 in ((9.9, 12.9), (13.25, 16.45)): X.box(char, x - .3, x - .05, z0, z1, -.4, .4); X.box(char, x + .05, x + .3, z0, z1, -.4, .4)
            if i < n:
                for k in (1, 2): y = x + s * k / 3 if 0 < i else u0 + s * k / 3; X.box(bronze, y - .05, y + .05, 10.2, 16.0, -.4, -.22)
        for z in (11.1, 14.3): X.box(bronze, u0, u1, z - .06, z + .06, -.4, -.24)
    podium(W, A0, A1, 11, 0); podium(E, -118.5, B, 28, 0)
    # the tower
    b0, b1, a0, a1 = T; K.block(K.c('#85868a'), b0 + .6, b1 - .6, a0 + .6, a1 - .6, SOFFIT, TOP - .2); K.block(bronze, b0 + 1.6, b1 - 1.9, a0 + 1.9, a1 - 1.5, 17.0, SOFFIT); K.block(white, b0 + .05, b1 - .05, a0 + .05, a1 - .05, SOFFIT, SOFFIT + .2); K.roof(K.lead, b0 + .7, b1 - .7, a0 + .7, a1 - .7, TOP - .2)
    h = (TOP - 1.35 - SOFFIT - 1.5) / N
    for X, u0, u1, n, seen in ((K.front(b1), a0, a1, 10, True), (K.west(a0), b0, b1, 10, True), (K.east(a1), -b1, -b0, 10, False), (K.back(b0), -a1, -a0, 10, False)):
        s = (u1 - u0) / n; X.box(white, u0, u1, SOFFIT, SOFFIT + 1.5, -.6, .0)
        for f in range(N):
            z = SOFFIT + 1.5 + f * h; X.box(K.glass, u0, u1, z, z + h - 1.05, -.6, -.28); X.box(white, u0, u1, z + h - 1.05, z + h, -.6, .0); X.box(bronze, u0, u1, z + .78, z + .9, -.4, -.2)
            for i in range(n):
                x = u0 + (i + .5) * s; m = cream if (i + f) % 2 == 0 else orange if f % 2 and i % 2 == 0 and (i // 2 + f // 2) % 2 else char
                if seen: X.box(m, x - .31, x - .04, z - .22, z + h - .55, -.4, .55); X.box(m, x + .04, x + .31, z - .22, z + h - .55, -.4, .55); X.box(bronze, x + s / 2 - .06, x + s / 2 + .06, z, z + h - 1.05, -.4, -.18)
                else: X.box(m, x - .31, x + .31, z - .22, z + h - .55, -.4, .55)                    # the two sides away from the streets, a pair drawn as one
        X.box(white, u0, u1, TOP - 1.35, TOP + .25, -.6, .0)
    K.block(white, -73, -57.9, -44.2, -35.9, TOP - .2, 72.1)
    # the link, and the white frame behind it on Elizabeth Street
    K.block(body, -95, -78.4, -44.2, -38.1, 17.0, 44.3); r0, r1, q0, q1 = -118.5, -94.9, -60.4, -23.8; K.block(K.c('#55585a'), r0 + .8, r1 - .8, q0 + .8, q1 - .4, 17, 43.6); K.roof(K.lead, r0 + .9, r1 - .9, q0 + .9, q1 - .5, 43.6); m = K.c('#d9dad8'); lv = [21.4 + 2.94 * i for i in range(9)]
    for X, u0, u1, n in ((K.west(q0), r0, r1, 8), (K.front(r1), q0, q1, 11), (K.back(r0), -q1, -q0, 11)):
        X.box(K.glass, u0 + .9, u1 - .9, 21.4, 43.5, -.9, -.72)
        for z in lv: X.box(m, u0, u1, z - .2, z + .2, -.8, .0)
        for i in range(n + 1): x = u0 + .2 + (u1 - u0 - .4) * i / n; X.box(m, x - .2, x + .2, 21.2 if i % 2 else 17.0, 45.0, -.8, .05)
    # signs: the screen wrapped round the corner, four blades on one front and three on the other
    dark = K.c('#232427'); lit = K.p('#26415f', LIT); K.F.extrude(dark, Polygon([(B + .2, -53.2), (B + 1.15, -53.2), (B + 1.15, A0 + .2), (B + .3, A0 - 1.0), (-55.2, A0 - 1.0), (-55.2, A0 - .2), (B - .2, A0 - .2), (B + .2, A0 + .2)]), 11.3, 15.4)
    K.F.extrude(lit, Polygon([(B + 1.1, -53.4), (B + 1.22, -53.4), (B + 1.22, A0 + .17), (B + .33, A0 - 1.07), (-55.0, A0 - 1.07), (-55.0, A0 - .95), (B + .28, A0 - .95), (B + 1.1, A0 + .22)]), 11.55, 15.15)
    for a, c in ((-42.3, '#d8d5d2'), (-39.2, '#3a3a3d'), (-36.6, '#d8d8da'), (-33.6, '#d0562a')): W.box(K.c(c), a - .18, a + .18, 9.7, 17.0, .0, 1.75)
    for b, c in ((-66, '#a03a78'), (-83, '#b5322e'), (-104, '#8b93a8')): E.box(K.c(c), b - .17, b + .17, 9.9, 15.6, .0, 1.7); E.box(white, b - .2, b + .2, 15.6, 16.2, 0, 1.75)
    # shops under a glass canopy on dark ribs
    K.shops(W, A0, A1, 9.0, K.c('#5d564f'), 7, hw=.3, fascia=K.c('#4b453d')); pane = K.p('#7d9ba0', GLASS); rib = K.c('#33383b'); W.box(K.c('#9a948a'), A0, A1, 8.9, 9.35, -.5, .05)
    lo = 3.2; E.box(K.shop, -118.0, B - .4, 4.6, 8.2, -.5, -.3); E.box(K.c('#4b453d'), -118.5, B, 8.2, 9.35, -.5, .0); E.box(K.dark, -118.5, B, FOOT, 4.7, -.5, -.2)
    for x in np.linspace(-118.2, B - .3, 17): E.box(K.c('#5d564f'), x - .3, x + .3, FOOT, 8.24, -.55, .04)
    for X, u0, u1 in ((W, A0 - 3.2, A1), (E, -118.5, B + 3.2)):
        Y = X.moved(w=8.75); X.relief(pane, Polygon([(u0, 9.1), (u1, 9.1), (u1, 9.16), (u0, 9.16)]), 3.4, .0); n = round((u1 - u0) / 1.9)
        for i in range(n + 1): x = u0 + .05 + (u1 - u0 - .1) * i / n; X.relief(rib, Polygon([(x - .05, 8.85), (x + .05, 8.85), (x + .05, 9.1), (x - .05, 9.1)]), 3.3, .0)
        X.box(rib, u0, u1, 8.95, 9.16, 3.4, 3.5)
    return K.p.models('Riverview House')
