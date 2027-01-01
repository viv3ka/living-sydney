"""The Old Warden's Lodge (late 1950s), the Theological School beside it, and the Deanery, Trinity College:
cream brick under a low hipped roof round a courtyard; grey metal under a flat roof; a hipped house.

Surveyed as structure 815058, 815059 and 815047 (City of Melbourne, 2023 building footprints, CC BY 4.0), with levels from its 3D Point Cloud 2018 (CC BY 4.0).
The first drawing of 2 January 2027: cities/melbourne_trinity.py lists the photographs it was read from and what was estimated.
"""
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.classical import Frame
from cities.sydney_landmarks import UP
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 49.0, (-41.3, 26.6, -117.8, -84.7), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def lodges():
    """The Old Warden's Lodge round its courtyard, the Theological School beside it, and the Deanery."""
    k = Kit(); F = k.F; cream, slate, fascia, panel = k.c('#c9a26a'), k.c('#8f7a75'), k.c('#3c3b3d'), k.c('#b3b8ba'); G = 39.2; T = F.wall(-13.0, -102.0, 0).moved(turn=-2.3); L = Frame.__new__(Frame); L.O = T.O.copy(); L.A, L.B = T.N, -T.U; L._plan = L.wall(0, 0, 'N')
    o, i = (-12.4, 12.4, -9.8, 9.8), (-4.2, 4.2, -3.9, 3.0); L.extrude(cream, rect(o[0], o[2], o[1], o[3]).difference(rect(i[0], i[2], i[1], i[3])), G, 42.45); m = (-8.3, 8.3, -6.85, 6.4)
    def ringroof(z0, z1, a, b):
        """One closed solid: the eaves outside, the ridge, the eaves inside, and flat beneath."""
        R = [[L.O + L.B * x + L.A * y + UP * z for x, y in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))] for q, z in ((a, z0), (m, z1), (b, z0))]; v = np.array(R).reshape(-1, 3); f = [t for r in range(3) for j in range(4) for t in ((r * 4 + j, r * 4 + (j + 1) % 4, (r + 1) % 3 * 4 + (j + 1) % 4), (r * 4 + j, (r + 1) % 3 * 4 + (j + 1) % 4, (r + 1) % 3 * 4 + j))]; slate.add(v, f)
    g = lambda q, d: (q[0] - d, q[1] + d, q[2] - d, q[3] + d); ringroof(42.7, 44.35, g(o, .6), g(i, -.5)); L.extrude(fascia, rect(*[g(o, .62)[j] for j in (0, 2, 1, 3)]).difference(rect(*[g(i, -.52)[j] for j in (0, 2, 1, 3)])), 42.45, 42.72)
    for s, W, h in L.faces(o): [W.box(k.gl, u - .6, u + .6, 40.0, 42.4, -.1, .08) for u in np.arange(-h + 2.4, h - 1, 3.9)]
    for s, W, h in L.faces((-4.2, 4.2, -3.9, 3.0)): V = W.moved(turn=180); [V.box(k.gl, u - 1.2, u + 1.2, 39.9, 42.3, -.1, .08) for u in (-1.6, 1.6)]
    q = Polygon([(-27.4, -85.7), (-36.7, -85.3), (-37.2, -96.4), (-37.4, -102.4), (-37.6, -106.2), (-34.1, -106.4), (-28.3, -106.6)]); F.extrude(panel, q, G, 43.85); F.extrude(fascia, q.buffer(.08, join_style='mitre'), 43.8, 44.0); F.extrude(panel, Polygon([(-37.9, -114.4), (-34.4, -114.5), (-34.1, -106.4), (-37.6, -106.2)]), G, 43.0); F.extrude(panel, Polygon([(-40.6, -96.3), (-40.8, -102.2), (-37.3, -102.3), (-37.1, -96.4)]), G, 41.5)
    for y in (-91.7, -101.0): F.block(panel, (-34.9, -30.6, y - 2.1, y + 2.1), 43.9, 45.5); [W.box(k.gl, -1.9, 1.9, 44.3, 45.2, -.1, .08) for s, W, _ in F.faces((-34.9, -30.6, y - 2.1, y + 2.1))]
    W = F.wall(-36.9, -91, 'W'); [W.box(k.gl, u - .8, u + .8, 40.2, 42.6, -.1, .3) for u in (-3.5, 0, 3.5)]
    red, tile, trim = k.c('#9a5a45'), k.c('#a06048'), k.c('#d8cdb8'); q = (13.5, 24.9, -116.7, -101.9); F.block(red, q, G, 44.3); F.hip(tile, (12.9, 25.5, -117.3, -101.3), 44.2, 48.15); F.block(trim, q, 43.9, 44.2, .1); F.block(red, (24.9, 26.1, -106, -102.9), G, 44.1)
    for s, W, h in F.faces(q): [k.window(k.at(W, u), 41.0, 43.0, .7, trim, head='flat', lights=2) for u in ((-4.6, 0, 4.6) if h > 6 else (-3.4, 3.4))]
    [k.chimney(red, trim, b, a, .45, .6, 45, 49.0) for b, a in ((16.2, -106), (22, -112))]; return k.out("Old Warden's Lodge and the Deanery")
