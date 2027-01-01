"""The Gateway Building (McIldowie Partners, 2016), Trinity College:
a brick box lifted over a glazed ground floor, a tall slanted opening to the north, and the auditorium turned at its east end.

Surveyed as structure 815053 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
import math
from shapely.geometry import Polygon
from cities.painted import GLASS
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 59.0, (39.6, 115.2, -120.0, -84.9), 25000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def gateway():
    k = Kit(); F = k.F; brick, rough, glaz, iron, timber, soffit, base = k.c('#7d695a'), k.c('#8f6f52'), k.p('#31424c', GLASS), k.iron, k.c('#a98258'), k.c('#8a4f33'), k.c('#a79a84'); G, U, TOP = 40.3, 45.7, 55.95
    west = Polygon([(41.1, -95.7), (72.3, -96.9), (83.9, -97.4), (84.2, -90.5), (95.9, -90.9), (106.1, -114.2), (83.6, -103.7), (81.1, -108.8), (81.0, -109.1), (80.5, -119.4), (40.2, -117.8)]); hallp = Polygon([(83.6, -103.7), (106.1, -114.2), (114.6, -95.6), (114.6, -93.8), (98.0, -86.1)])
    cut = Polygon([(55.0, -96.0), (72.0, -96.8), (71.8, -102.6), (62.0, -100.5)]); body = west.buffer(0).difference(hallp.buffer(.02)); low = body.buffer(-1.3, join_style='mitre'); up = body.difference(cut.buffer(.3, join_style='mitre')); hall_ = hallp.buffer(0)
    F.extrude(glaz, low.difference(cut), G, U + .2); F.extrude(brick, up, U, 53.4); F.extrude(brick, body, 53.3, TOP); F.extrude(soffit, cut.intersection(body.buffer(-.4)), 53.16, 53.32); F.extrude(k.c('#d8d4cb'), up.buffer(-.2), U - .12, U + .02); F.extrude(glaz, cut.buffer(.35, join_style='mitre').difference(cut).intersection(body.buffer(-.6)), G, 53.3); F.extrude(k.c('#9b9a95'), body.buffer(-.4), TOP - .05, TOP + .06)
    F.extrude(rough, hall_, U, TOP + .02); F.extrude(base, hall_.buffer(-.15), G, U + .1); box_ = Polygon([(84.2, -90.5), (84.4, -86.1), (72.8, -85.6), (72.3, -96.9), (83.9, -97.4)]); F.extrude(rough, box_, U, 51.9); F.extrude(glaz, box_.buffer(-.7), G, U + .1); F.extrude(k.c('#8f8f8c'), box_.buffer(-.3), 51.85, 51.98); F.extrude(iron, body.union(hall_).buffer(.05).difference(body.union(hall_).buffer(-.25)), TOP, TOP + .14)
    for q, z in (((59.5, 77.5, -116.5, -106.5), 57.4), ((64, 75.5, -114.5, -107.5), 59.0)): F.block(k.c('#8f9394'), q, TOP, z)
    F.extrude(k.c('#8f9394'), Polygon([(91, -94), (102, -99), (99, -106), (88.5, -100.8)]), TOP, 58.1)
    def face(p0, p1, zs, us, hw):
        """Tall windows in a wall between two points of the plan, seen from outside with p0 on the left, at shares `us` of its length."""
        (b0, a0), (b1, a1) = p0, p1; L = math.hypot(b1 - b0, a1 - a0); nb, na = (a1 - a0) / L, -(b1 - b0) / L; X = F.wall(b0, a0, math.degrees(math.atan2(nb, na)))
        for t in us:
            Y = k.at(X, t * L); Y.box(iron, -hw - .12, hw + .12, zs[0] - .12, zs[1] + .12, -.1, .1); Y.box(glaz, -hw, hw, zs[0], zs[1], 0, .19); [Y.box(iron, -hw, hw, z, z + .08, .1, .25) for z in (zs[0] + 2.0, zs[0] + 4.1)]
        return X, L
    face((54, -96.2), (41.1, -95.7), (47.2, 53.3), (.16, .62), .9); X, L = face((40.2, -117.8), (80.5, -119.4), (47.2, 53.3), [.08, .2, .27, .42, .5, .64, .73, .88], .95); face((41.1, -95.7), (40.2, -117.8), (46.4, 53.6), (.06, .3, .55, .8), 1.0); face((114.6, -93.8), (98.0, -86.1), (47.2, 53.3), (.24, .74), 1.1); face((106.1, -114.2), (114.6, -95.6), (47.2, 53.3), (.2, .5, .8), 1.0); face((84.4, -86.1), (72.8, -85.6), (46.2, 51.5), (.94,), .55)
    def ribs(p0, p1, z0, z1, n, m=iron, d=.1):
        (b0, a0), (b1, a1) = p0, p1
        for i in range(n + 1): t = i / n; b, a = b0 + (b1 - b0) * t, a0 + (a1 - a0) * t; F.block(m, (b - .05, b + .05, a - d, a + d), z0, z1)
    ribs((41.6, -116.57), (79.4, -118.07), G, U, 22); ribs((42.5, -96.98), (54, -97.43), G, U, 7); ribs((62.0, -100.5), (55.3, -96.3), G, 53.2, 7); ribs((62.0, -100.5), (71.7, -102.5), G, 53.2, 8); ribs((73.6, -86.3), (83.6, -86.75), G, U, 8)
    for b, a in ((56.6, -96.55), (62.3, -96.75), (69.6, -97.1)): F.block(timber, (b - .2, b + .2, a - .3, a + .3), G, 53.3)
    for b in (42.5, 47.3, 52.1): F.block(timber, (b - .18, b + .18, -96.9, -96.4), G, U)
    return k.out('Gateway Building')
