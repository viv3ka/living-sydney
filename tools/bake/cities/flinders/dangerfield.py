"""222-224 Flinders Street (1856, much altered): a narrow three-storey shop of painted stone, two rows of three round-headed windows with quoined sides under a stepped parapet,
and a dark bluestone flank laid bare when Port Phillip Arcade beside it came down for the Metro Tunnel.

Read off "IMG 6338 Young and Jackson, Melbourne, Australia" flattened to scale with its neighbour; the flank and the white roof off "Melbourne (AU), View from
Eureka Tower, Flinders Street Railway Station -- 2019 -- 1462" and "Flinders Street 030". Plan: the council's (809217). Parapet 18.9 and ridge 20.3 m AHD: the point cloud.
Young & Jackson's sells through it now; the sign on its parapet, which changes with the tenant, is a plain board.
"""
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, FOOT
from cities.painted import ROUGH

B, A0, A1 = -47.35, 100.4, 110.4


def dangerfield():
    K = Kit(); W = K.front(B); w, trim = K.c('#cfccc3'), K.c('#dcd9d0'); stone = K.c('#45464a', light=ROUGH); frame = K.c('#4a4d4e')
    K.block(K.c('#8b8a86'), -65.5, B - .5, A0 + .3, A1 - .02, FOOT, 18.3); K.F.frustum(K.c('#d4d7d8'), (-65.5, B - .6, A0 + .15, A1 - .1), (-65.5, B - .6, 105.35, 105.45), 18.3, 20.3)
    cs = (102.1, 105.0, 107.9); H = [(c - .5, c + .5, z0, z1) for c in cs for z0, z1 in ((12.65, 14.85), (16.1, 18.1))]
    K.pierced(W, w, A0, A1, 10.3, 18.5, H)
    for a, b, z0, z1 in H:
        K.head(W, w, a, b, z1 - .5, z1, 0, -.5); K.sash(W, frame, a, b, z0, z1, [], [(z0 + z1) / 2], -.3); K.ring(W, trim, (a + b) / 2, z1 - .5, .5, .2, .06, 0, 9); W.box(trim, a - .15, b + .15, z0 - .16, z0 + .035, -.3, .14)
        n = 5; s = (z1 - .5 - z0) / n
        for i in range(n): k = .3 if i % 2 else .18; W.box(trim, a - k, a, z0 + i * s + .01, z0 + (i + 1) * s - .01, 0, .06); W.box(trim, b, b + k, z0 + i * s + .01, z0 + (i + 1) * s - .01, 0, .06)
    for a, b in ((A0, A0 + .55), (A1 - .55, A1)):
        for i in range(17): k = .0 if i % 2 else .18; z = 10.9 + i * .44; W.box(trim, a - 0, b - (k if a < 103 else 0), z + .01, z + .43, 0, .07) if a < 103 else W.box(trim, a + k, b, z + .01, z + .43, 0, .07)
    W.box(trim, A0, A1, 15.55, 15.72, 0, .1); W.box(w, A0, A1, 18.5, 18.95, -.4, .03); W.box(w, 102.5, 107.9, 18.9, 19.35, -.4, .03); W.box(trim, A0 - .02, A1 + .02, 18.9, 19.05, -.45, .12); W.box(trim, 102.4, 108.0, 19.35, 19.5, -.45, .12); W.box(K.c('#c4b9bd'), 102.2, 107.95, 18.2, 19.2, 0, .1)
    K.shops(W, A0, A1, 10.3, K.c('#55585a'), 2); K.awning(W, A0, A1, 10.6, K.c('#c3c8ca'), t=.4)
    X = K.west(A0 + .3); X.relief(stone, Polygon([(-65.5, FOOT), (B - .45, FOOT), (B - .45, 18.6), (-65.5, 18.6)]), .1, -.2); X.box(w, B - .5, B - .02, FOOT, 18.9, -.25, .3)
    for z in (11.0, 14.6): X.box(K.c('#8f9092'), -65.4, B - .6, z, z + .1, .05, .12)
    N = K.back(-65.5); N.box(stone, -A1, -A0 - .3, FOOT, 18.3, -.2, .1); N.relief(stone, Polygon([(-A1, 18.3), (-A0 - .3, 18.3), (-105.4, 20.25)]), .1, -.2)
    return K.p.models('222 Flinders Street')
