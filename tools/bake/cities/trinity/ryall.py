"""The Dorothy Jane Ryall Building (Hayball, 2019-20), Trinity College:
five floors in a bent line of brick folds, each with a tall window and louvres, over a glazed ground floor.

Surveyed as structure 815055 and 819215; newer than the point cloud (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.painted import GLASS
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 59.9, (70.8, 115.9, 63.6, 120.3), 25000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def ryall():
    """Five floors in a bent line of brick folds, each fold with a tall window and a strip of louvres, over a glazed ground floor."""
    k = Kit(); F = k.F; brick, glaz, iron, louv, metal = k.c('#7c6354'), k.p('#3c4d58', GLASS), k.iron, k.c('#575452'), k.c('#8d9193'); G, U, MID, TOP = 42.8, 46.7, 49.6, 59.0
    ring = [(73.4, 119.5), (71.3, 113.1), (72.7, 112.7), (72.8, 113.2), (74.2, 112.7), (72.8, 108.6), (102.4, 99.2), (102.0, 97.9), (100.0, 97.5), (101.0, 93.8), (100.6, 92.3), (101.0, 90.6), (100.6, 89.2), (101.0, 87.4), (100.5, 85.9), (101.0, 84.2), (100.5, 82.7), (101.0, 81.0), (100.5, 79.5), (100.9, 77.8), (100.5, 76.4), (101.0, 74.5), (100.9, 74.0), (105.1, 74.0), (105.8, 73.3), (107.3, 73.8), (112.1, 73.0), (111.0, 74.6), (111.4, 75.9), (110.7, 77.7), (111.2, 79.4), (110.7, 80.9), (111.2, 82.7), (110.7, 84.2), (111.2, 85.6), (110.8, 87.3), (111.5, 88.8), (111.2, 90.4), (112.2, 92.1), (112.0, 93.6), (112.8, 95.2), (112.7, 97.0), (113.4, 98.5), (113.3, 100.0), (114.0, 101.7), (113.8, 103.2), (114.7, 104.8), (114.6, 105.9), (115.4, 108.4), (108.7, 108.4), (107.0, 108.8)]
    def folds(p, q, n, d=.55):
        """The corners of n folds from p to q, left to right as seen from outside: each leans out over two thirds of its width and turns back."""
        p, q = np.array(p), np.array(q); s = (q - p) / n; o = np.array([s[1], -s[0]]) / np.hypot(*s) * d; return [tuple(x) for i in range(n) for x in (p + s * i, p + s * (i + .64) + o)] + [tuple(q)]
    court, north = folds((72.8, 108.6), (102.4, 99.2), 9), folds((107.0, 108.8), (73.4, 119.5), 10)
    P = Polygon(ring[:5] + court + ring[7:-1] + north[:-1]).buffer(0); F.extrude(brick, P, U, TOP); F.extrude(glaz, P.buffer(-1.0, join_style='mitre'), G, U + .1); F.extrude(iron, P.buffer(.03, join_style='mitre').difference(P.buffer(-.25, join_style='mitre')), TOP, TOP + .1); F.extrude(iron, P.buffer(-.1, join_style='mitre'), U - .15, U + .02); F.extrude(k.c('#a5a7a5'), P.buffer(-.3, join_style='mitre'), TOP - .02, TOP + .05)
    F.block(metal, (102.8, 109, 78, 92), TOP, 59.9); low = Polygon([(91.5, 73.0), (91.5, 66.9), (96.7, 68.3), (103.8, 68.2), (109.1, 64.1), (112.1, 67.6), (111.3, 73.1), (105.8, 73.3), (105.1, 74.0), (100.9, 74.0)]); F.extrude(glaz, low.buffer(-.25, join_style='mitre'), G, 51.2); F.extrude(k.c('#4e5052'), low, 51.1, 51.6); F.extrude(iron, low.buffer(-.1, join_style='mitre'), 47.0, 47.3)
    def pane(p0, p1, z0, z1, side, w=None):
        """A window and its louvres in the face between two corners of the plan, p0 on the left from outside; side: where the louvres stand."""
        (b0, a0), (b1, a1) = p0, p1; L = math.hypot(b1 - b0, a1 - a0); X = k.at(F.wall(b0, a0, math.degrees(math.atan2((a1 - a0) / L, -(b1 - b0) / L))), L / 2); w = w or L * .28; c = -side * .19
        X.box(iron, c - w - .05, c + w + .05, z0 - .05, z1 + .05, -.3, .05); X.box(glaz, c - w, c + w, z0, z1, -.3, .14); [X.box(iron, c - w, c + w, z, z + .1, 0, .22) for z in (52.6, 55.7) if z0 < z < z1]; [X.box(louv, c + side * (w + .15 + j * .15) - .04, c + side * (w + .15 + j * .15) + .04, z0, z1, -.3, .2) for j in range(3)]
    for q in (court, north):
        for i in range(0, len(q) - 2, 2): pane(q[i + 1], q[i + 2], MID + .2, TOP - .25, 1); pane(q[i], q[i + 1], U + .25, MID - .1, -1, .6)
    for q in (ring[9:22], ring[26:48]):
        for i in range(0, len(q) - 2, 2): pane(q[i], q[i + 1], MID + .2, TOP - .25, 1, .5); pane(q[i + 1], q[i + 2], U + .25, MID - .1, -1, .5)
    return k.out('Dorothy Jane Ryall Building')
