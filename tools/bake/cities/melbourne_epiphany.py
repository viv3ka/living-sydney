"""The Chinese Mission of the Epiphany, 119-125 Little Bourke Street, Melbourne (Nahum Barnet, 1902): a mission hall with two shops and rooms over them, built as one front for Cheong
Cheok Hong and still the Anglican Chinese congregation's church. Hand-built as painted pieces (cities/painted.py), its inscriptions and the tracery over its door drawn by the app as
pictures (pictures.py), traced from photographs.

Three storeys of red brick between flat piers, tied by bands of cream cement: pointed windows whose hoods run into a moulding from pier to pier, a table of little corbels under the
parapet, and white blocks on the piers' heads. The church has the three bays to the west. Its door stands in a cement porch between thin shafts that end in crocketed pinnacles, its arch
on two capitals of leaves, trefoils and circles in the corners over it; on the panel above, from the right, li bai tang, house of worship; on the band, CHINESE MISSION CHURCH. The blade
sign reads, downward, sheng gong hui xian xian tang: the Anglican Chapel of the Epiphany. The two bays to the east are shops, one now, faced below in green glazed tiles.

Sources
  City of Melbourne, 3D Point Cloud 2018, and 2023 building footprints (both CC BY 4.0), structures 818733 and 813591: the walls, the parapet, the roofs, the street.
  Two photographs of 2019 in Rohan Storey's "Chinese Mission Church" (storeyofmelbourne.org), which gives the architect and the year, used with Viveka's leave to measure from; solved
    together for their cameras on the surveyed front, whose joint and middle pier came out where the point cloud has them without being told.
  "Little Bourke St, Melbourne 20230219 2" by DXR on Wikimedia Commons (CC BY-SA 4.0), from which both inscriptions are traced, and the lane side's windows checked.

Measured: the front to about 0.1 m, higher up to about 0.2 m. Estimated: how far parts stand out; the second window of each pair in the far bay, behind a sign in every photograph, drawn as
its neighbour; the lane side's windows along the wall, to about half a metre; the back. Left out: the restaurants' signs, lanterns, notices, pipes and wires.
"""
import math, os
import numpy as np
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box as rect
from cities import painted
from cities.painted import Paint, DARK, GLASS, BRICK
from cities.classical import Frame
from cities.melbourne_forum import loft, repeat
from cities.melbourne_regent import GLYPH, berry, leaf, letters, sweep
from cities.melbourne_little_bourke import gothic, moulding, sash, skin
from cities.sydney_landmarks import UP, wind_outward
from pictures import Canvas, Place, hang

LON, LAT, AXIS = 144.96879, -37.81159, 340.2             # +a across the street to the north, +b along it to the east
WALL, WEST, EAST = 5.62, 4.85, -12.87                    # the front's line, and its two ends as the front's own u: along it to the right of someone facing it, which is west
PIERS = [(-12.87, -12.25), (-8.6, -7.95), (-4.32, -3.78), (4.3, 4.85)]
CREAM, PALE, SHADE = '#d8cbae', '#e2d8c0', '#ab9f86'
BLUESTONE = getattr(painted, 'BLUESTONE', DARK)
ROW = 37
_F = Frame(LON, LAT, AXIS); _at = lambda u, d=0.: tuple((_F.O - _F.B * u + _F.A * (WALL + d))[:2])
SIGN = 4.12                                              # where along the front the blade sign hangs
PLACES = [Place('li bai tang', _at(.27), 23.03, .02), Place('door tracery', _at(.27), 21.16, .035), Place('epiphany sign', _at(SIGN, .68), 25.02, .002)]


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_epiphany.png')))
    a = Canvas(2.26, .74, 200, CREAM, 0); a.labels(im[:295, :903], -1.13, .74, 903 / 2.26, {10: '#5f6663'}, {10: 1})
    t = Canvas(2.3, 1.72, 160, SHADE, 0); o = lambda x, y, r: Point(x, y).buffer(r, quad_segs=10); rib = lambda x, y, r: t.patch(PALE, o(x, y, r).difference(o(x, y, r - .036)), 1)          # the corners over the door's arch: a trefoil, a circle beyond it and one below, and a dagger at the foot
    t.patch(CREAM, rect(-1.15, 0, 1.15, 1.72).difference(rect(-1.1, .0, 1.1, 1.67)), 1)
    for e in (-1, 1):
        for x, y, r in ((.99, 1.5, .155), (.72, 1.5, .155), (.86, 1.25, .155), (1.0, .97, .13), (.42, 1.57, .125), (.16, 1.62, .09)): t.patch('#c3b79d', o(e * x, y, r), .3); rib(e * x, y, r)
        t.patch('#c3b79d', o(e * .86, 1.42, .09), .3); t.patch('#c3b79d', Polygon([(e * 1.07, .8), (e * 1.07, .2), (e * .98, .45), (e * .9, .78)]), .3); t.line(PALE, [(e * 1.07, .83), (e * .88, .8), (e * .97, .45), (e * 1.07, .1)], .034, 1)
    s = Canvas(.6, 2.66, 150, '#e6e8ee', .5); s.labels(im[:1694, 930:1264], -.3, 2.66, 1694 / 2.66, {2: '#23479a', 3: '#22252c', 4: '#b82a34'}, {2: .5, 3: .5, 4: .5}); return {'li bai tang': a, 'door tracery': t, 'epiphany sign': s}


def ring(m, X, inner, outer, d1, d0):
    """An arch as its stones, each a block between two points of either outline: near square, so the bake's grid cannot tilt a face enough to show."""
    for a, b, c, e in zip(inner, inner[1:], outer[1:], outer):
        q = Polygon([a, b, c, e])
        if q.area > 1e-3: X.relief(m, q if q.exterior.is_ccw else Polygon([e, c, b, a]), d1, d0)


def epiphany():
    F = _F; p = Paint(seen=1.2); X = F.wall(0, WALL, 'N'); pair = (-1, 1); brick, arris = p('#86594d', BRICK), p('#7c5347'); cream, pale, shade = p(CREAM), p(PALE), p(SHADE); stone = p('#5d5e60', BLUESTONE); green, glass, blind, dark = p('#3c4a42'), p('#39434a', GLASS), p('#aeb4b2'), p('#26241f', DARK); roof, lead, tile = p('#8f9496', DARK), p('#6d7273', DARK), p('#4a655c', BRICK); timber = p('#6d4630')
    B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    def gable(m, b0, b1, a0, a1, z0, zr, hip=0.):
        c = (b0 + b1) / 2; v = np.array([F.O + F.B * b + F.A * a + UP * z for b, a, z in ((b0, a0, z0), (b1, a0, z0), (b1, a1, z0), (b0, a1, z0), (c, a0 + hip, zr), (c, a1 - hip, zr))]); m.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (0, 1, 4), (1, 2, 5), (1, 5, 4), (2, 3, 5), (3, 0, 4), (3, 4, 5)])))
    # ================================================================ behind: two ranges under two roofs, and the church's lower end on the lane
    B(brick, -4.2, 12.7, -6.9, WALL - .8, 17, 31.3); B(brick, -4.2, 1.3, -10.4, -6.9, 17, 31.0); B(roof, -4.6, 1.15, -10.3, -6.9, 30.98, 31.12); gable(roof, -4.95, 3.7, -7.0, WALL - .4, 31.25, 33.05, 3.6); gable(roof, 3.7, 12.8, -7.0, WALL - .4, 31.25, 32.55, 2.0); B(lead, 3.5, 3.9, -7, WALL - .4, 31.2, 31.9)
    Y = F.wall(-4.85, 0, 'W'); k = lambda a: -a          # the lane side: pointed windows in rubbed brick, on white sills
    low, mid, top = (3.6, -.8, -5.4), (4.0, .0, -4.9), (1.5, -1.3, -4.6); rows = [(low, .4, 20.25, 21.95, .72), (mid, .4, 24.65, 26.1, .72), (top, .33, 28.35, 29.35, .55)]
    hs = [gothic(k(a), w, z0, z1, r) for cs, w, z0, z1, r in rows for a in cs]; skin(brick, Y, k(WALL), k(-7.0), 17.0, 31.25, hs, 0, -.66); Y.box(brick, k(-7.0), k(-10.4), 17, 31.0, -.7, 0); Y.box(lead, k(WALL - .3), k(-7.0), 31.2, 31.36, -.5, .2)
    for cs, w, z0, z1, r in rows:
        for a in cs:
            u = k(a); h = gothic(u, w, z0, z1, r); sash(green, glass, Y, h, -.24, [(u - w, z1 - .03, u + w, z1 + .03), (u - w, (z0 + z1) / 2 - .02, u + w, (z0 + z1) / 2 + .02)], .05); ring(arris, Y, gothic(u, w + .02, z1, z1 + .001, r), gothic(u, w + .25, z1, z1 + .001, r + .32), .012, -.1); Y.box(pale, u - w - .12, u + w + .12, z0 - .14, z0, -.3, .07)
    for z, cs in ((29.95, (1.6, -1.4, -4.7)), (27.15, (3.1, .9, -1.4, -3.9)), (23.35, (2.8, .2, -4.2))): [Y.box(cream, k(a) - .16, k(a) + .16, z, z + .18, -.1, .22) for a in cs]          # the ends of the floors' tie beams, capped
    Y.box(stone, k(WALL), k(-10.4), 17, 19.0, -.3, .07)
    Z = F.wall(0, -10.4, 'S'); [Z.box(glass, b - .4, b + .4, z, z + 1.5, -.1, .02) for b in (-3.2, -.5) for z in (20.5, 24.8, 28.5)]; Z = F.wall(0, -6.9, 'S'); [Z.box(glass, b - .4, b + .4, z, z + 1.5, -.1, .02) for b in (3, 6, 9, 11.4) for z in (20.5, 24.8, 28.5)]

    # ================================================================ the front's wall and its openings
    church, pairs = (-2.3, .25, 2.72), ((-10.62, -9.35), (-6.6, -5.32)); W3 = [(c, .31, 28.45, 29.38, .5) for c in church] + [(c, .31, 28.45, 29.28, .5) for q in pairs for c in q]; W2 = [(c, .44, 24.6, 26.05, .84) for c in church] + [(c, .38, 24.6, 26.05, .78) for q in pairs for c in q]; W1 = [(-2.32, .43, 20.18, 21.9, .86), (2.84, .43, 20.18, 21.9, .86)]
    wins = [gothic(*q) for q in W3 + W2 + W1]; door = gothic(.3, .69, 18.7, 21.15, .9, 8); shops = [(-12.25, -8.6), (-7.95, -4.32)]; zone = [[(b, 18.0), (b, 23.0), (a, 23.0), (a, 18.0)] for a, b in shops]
    skin(brick, X, EAST, WEST, 17.0, 31.9, [gothic(c, w + .03, z0 - .03, z1, r_ + .04) for c, w, z0, z1, r_ in W3 + W2 + W1] + [gothic(.3, .8, 18.7, 21.15, 1.06, 9)] + zone, 0, -.66); X.box(dark, EAST + .2, WEST - .7, 19, 31, -.95, -.72)
    for a, b in PIERS: X.box(brick, a, b, 23.0 if b < -7 else 18.0, 32.0, -.3, .12)
    for (c, w, z0, z1, r), h in zip(W3 + W2 + W1, wins):          # green sashes, a pale panel in each head; cream round the arch, and the band it springs from
        big = z0 < 25; sash(green, glass, X, h, -.3, [(c - w, z1 - .05, c + w, z1 + .05), (c - w, (z0 + z1) / 2 - .025, c + w, (z0 + z1) / 2 + .025)], .055); t = .34 if big else .26; outer = gothic(c, w + t, z1, z1 + .001, r + t * 1.06); inner = gothic(c, w, z1, z1 + .001, r); ring(cream, X, inner, outer, .05, -.28)
        if big: ring(pale, X, gothic(c, w + t - .01, z1, z1 + .001, r + t * 1.05), gothic(c, w + t + .07, z1, z1 + .001, r + t * 1.06 + .1), .13, -.05)
        if 24 < z0 < 25 or z0 < 21: X.relief(dark, Polygon(gothic(c, w - .06, z1 + .06, z1 + .061, r - .15, 4)), -.325, -.36)
        if big and c in church and z0 > 24: X.box(blind, c - w + .06, c + w - .06, z0 + .06, z1 - .06, -.36, -.325)
    bays = [(-12.25, -8.6), (-7.95, -4.32), (-3.78, 4.3)]
    def band(z0, z1, rows_, lip):          # the cream between the arches' feet, from pier to pier
        for a, b in bays:
            cs = sorted((c - w, c + w) for c, w, *_ in rows_ if a < c < b); q = [a] + [v for s in cs for v in s] + [b]; [X.box(cream, u0, u1, z0, z1, -.28, .05) for u0, u1 in zip(q[::2], q[1::2]) if u1 - u0 > .02]
            if lip: t = .41; cs = [(u0 - t, u1 + t) for u0, u1 in cs]; q = [a] + [v for s in cs for v in s] + [b]; [moulding(pale, X, u0, u1, z1, z1 + .09, .13, 0) for u0, u1 in zip(q[::2], q[1::2]) if u1 - u0 > .1]
    for g, lip in ((W3, False), (W2, True)):
        z1 = g[0][3]; band(z1 - (.14 if not lip else .22), z1 + .0, g, lip)
    for a, b in ((-3.78, -2.75), (-1.89, -1.24), (1.78, 2.41), (3.27, 4.3)): X.box(cream, a, b, 21.72, 21.92, -.28, .05)
    for a, b in ((-3.78, -3.1), (-1.54, -1.24), (1.78, 2.06), (3.62, 4.3)): moulding(pale, X, a, b, 21.92, 22.01, .13)
    for c in (-2.32, 2.84): X.box(pale, c - .62, c + .62, 20.03, 20.18, -.3, .08)
    def belt(m, z0, z1, out):          # a moulding along the whole front, broken round every pier
        path = [(EAST - .0, -.2)] + [q for a, b in PIERS for q in ((a, .0), (a, .12), (b, .12), (b, .0))][1:-1] + [(WEST, -.2)]; path[1:1] = []; sweep(m, X, path, [(-.15, z0), (.02, z0), (.05, z0 + (z1 - z0) * .35), (out, z0 + (z1 - z0) * .6), (out + .015, z1 - .02), (out * .7, z1), (-.15, z1)])
    for z0, z1, o, m in ((28.3, 28.44, .1, pale), (27.62, 27.77, .1, pale), (24.5, 24.6, .09, pale), (23.8, 23.9, .09, pale), (31.12, 31.4, .17, cream), (31.86, 32.02, .1, cream)): belt(m, z0, z1, o)
    [X.box(cream, a, b, 23.9, 24.5, -.1, .04) for a, b in bays]; [X.box(cream, a - .01, b + .01, 23.9, 24.5, -.1, .15) for a, b in PIERS]
    for a, b in bays:          # the corbel table: a cream block under every third brick
        X.box(cream, a, b, 30.86, 30.96, -.1, .1); repeat(cream, X, a + .1, b - .1, .225, lambda m, V, s: (V.box(m, -.055, .055, 30.62, 30.86, -.05, .14), V.box(m, -.055, .055, 30.52, 30.62, -.05, .07)))
    for a, b, h in ((-12.87, -12.25, .62), (-4.32, -3.78, .62), (4.3, 4.85, .74)):          # white blocks on the piers' heads
        c = (a + b) / 2; q = lambda r, z: [X.P(c + x * r, z, -.16 + y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; loft(pale, [q(.36, 32.0), q(.36, 32.1), q(.23, 32.16), q(.22, 32.0 + h * .74), q(.3, 32.0 + h * .8), q(.31, 32.0 + h * .9), q(.12, 32.0 + h)])
    X.box(brick, -8.55, -8.0, 31.9, 32.12, -.4, .1)
    for c, z in ((-1.02, 25.5), (1.51, 25.5), (-3.06, 23.37), (-1.72, 23.37), (2.24, 23.37), (3.6, 23.37)): X.box(dark, c - .16, c + .16, z - .11, z + .11, -.02, .012)
    X.box(stone, -3.9, -1.08, 17, 19.0, -.3, .09); X.box(stone, 1.0, 4.28, 17, 19.0, -.3, .09); X.box(stone, 4.25, WEST + .06, 17, 19.0, -.3, .2); X.box(stone, -1.1, -.39, 17, 19.3, -.5, .1); X.box(stone, .99, 1.62, 17, 19.3, -.5, .1); X.box(stone, -4.38, -3.85, 17, 19.5, -.3, .16); X.box(dark, 2.58, 3.18, 19.42, 19.74, -.05, .015)
    # ---- little niches on the church's two end piers, over leafy corbels
    for c in (-4.05, 4.58):
        X.box(cream, c - .29, c + .29, 22.02, 22.9, -.1, .2); sweep(pale, X, [(c - .29, -.1), (c - .29, .2), (c + .29, .2), (c + .29, -.1)], [(-.1, 22.86), (.02, 22.86), (.08, 22.94), (.07, 22.99), (-.1, 23.03)]); sweep(pale, X, [(c - .29, -.1), (c - .29, .2), (c + .29, .2), (c + .29, -.1)], [(-.1, 21.94), (.05, 21.94), (.07, 22.0), (.0, 22.06), (-.1, 22.06)])
        ring(pale, X, gothic(c, .13, 22.1, 22.5, .22), gothic(c, .18, 22.06, 22.5, .28), .235, .18); loft(pale, [[X.P(c + r * x, z, .02 + r * .8 * y) for x, y in [(math.cos(t), max(-.1, math.sin(t))) for t in np.arange(10) * math.pi / 5]] for r, z in ((.05, 21.62), (.1, 21.7), (.16, 21.82), (.27, 21.95))])
        for j in range(5): t = math.radians(18 + 36 * j); q = F.wall(0, 0, 0); leaf(pale, X, (c + .1 * math.cos(t), 21.72), (c + .25 * math.cos(t), 21.93), .11, .05 + .17 * math.sin(t), .05)
        berry(pale, X, c, 21.63, .05, .04, .05, 6)
    # ================================================================ the band's letters
    for word, u0, u1 in (('CHINESE', -3.52, -1.4), ('MISSION', -.82, 1.26), ('CHURCH', 1.89, 4.04)):
        w = [GLYPH[c][0] for c in word]; h = .36; gap = ((u1 - u0) / h - sum(w)) / (len(word) - 1); letters(p('#5f6663'), lambda x, c=(u0 + u1) / 2: X.moved(u=c + x, w=24.02), word, h, .02, .07, gap, .2, False)
    # ================================================================ the porch: shafts and pinnacles, the lettered panel, the arch on its capitals, the door
    c = .27; X.box(cream, -1.18, 1.72, 22.96, 23.82, -.1, .1); X.relief(hang(p, ROW), rect(-.86, 23.03, 1.40, 23.77), .125, .05); moulding(pale, X, -1.22, 1.76, 22.88, 23.0, .1, .1)
    field = rect(c - 1.12, 21.16, c + 1.12, 22.88); arch = lambda w, r: Polygon(gothic(.3, w, 21.15, 21.16, r, 9))
    for side in (rect(-9, 0, .3, 99), rect(.3, 0, 9, 99)): X.relief(hang(p, ROW + 1), field.difference(arch(1.05, 1.38)).intersection(side).simplify(.001), .11, -.05)
    for (w1, r1), (w0, r0), d, m in (((1.12, 1.46), (1.02, 1.35), .2, pale), ((1.02, 1.35), (.86, 1.13), .13, cream), ((.86, 1.13), (.78, 1.03), .07, pale), ((.78, 1.03), (.69, .9), .0, cream)): ring(m, X, gothic(.3, w0, 21.15, 21.16, r0, 9), gothic(.3, w1, 21.15, 21.16, r1, 9), d, -.45)
    for e in pair:          # two thin shafts a side, and on them a crocketed pinnacle
        u = c + e * 1.28; [loft(cream, [[X.P(u + q * .075 + r * math.cos(t), z, .1 + r * math.sin(t)) for t in np.arange(8) * math.pi / 4] for r, z in ((.055, 21.15), (.055, 24.62))]) for q in pair]; X.box(cream, u - .14, u + .14, 21.15, 24.55, -.1, .08)
        for z in (22.94, 23.85, 24.56): X.box(pale, u - .17, u + .17, z - .05, z + .05, -.05, .21)
        loft(pale, [[X.P(u + r * x, z, .08 + r * y) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for r, z in ((.13, 24.6), (.12, 24.7), (.075, 24.74), (.055, 25.02), (.09, 25.06), (.06, 25.12), (.005, 25.3))])
        for z, r in ((24.8, .1), (24.96, .085)): [berry(pale, X, u + q * r, z, .035, .05, .06, 5) for q in pair]; berry(pale, X, u, z, .035, .1, .06, 5)
        v = c + e * 1.05; X.box(pale, v - .38, v + .38, 21.1, 21.18, -.4, .24); X.box(cream, v - .36, v + .36, 20.84, 21.1, -.4, .1); X.box(pale, v - .35, v + .35, 20.78, 20.85, -.4, .14)
        for j in range(6): x = v - .3 + .12 * j; leaf(pale, X, (x, 20.84), (x + .03 * (-1) ** j, 21.1), .12, .1, .09); berry(pale, X, x + .06, 21.05, .035, .12, .05, 5)
        berry(pale, X, u, 20.74, .06, .05, .08, 6)
    X.box(p('#3a5347'), -.4, 1.0, 18.9, 21.08, -.62, -.42); X.box(green, -.4, 1.0, 21.05, 21.17, -.62, -.36); X.box(glass, -.42, 1.02, 21.16, 22.1, -.6, -.48); [X.box(brick, *q_, 18.0, 21.15, -.66, 0) for q_ in ((-.53, -.39), (.99, 1.13))]; [X.box(p('#30473d'), v - .008, v + .008, 18.95, 21.05, -.45, -.405) for v in np.linspace(-.3, .9, 11)]; X.box(dark, .29, .31, 18.92, 21.05, -.45, -.4)
    for z in (19.25, 20.8):          # strap hinges
        for e in pair: u = .3 + e * .68; X.relief(dark, Polygon([(u, z - .03), (u, z + .03), (u - e * .3, z + .02), (u - e * .36, z + .07), (u - e * .42, z), (u - e * .36, z - .07), (u - e * .3, z - .02)]), -.385, -.44)
    X.box(p('#77787a'), -.4, 1.0, 17, 18.94, -.6, -.02); X.box(p('#77787a'), -.4, 1.0, 17, 18.78, -.1, .28)
    # ================================================================ the shops: cream piers, a dark fascia, a comb of little tiles, green glazed brick, the windows
    for a, b in PIERS[:2]: X.box(cream, a - .04, b + .04, 19.35, 23.03, -.3, .14); X.box(stone, a - .06, b + .06, 17, 19.35, -.3, .18); X.box(pale, a - .1, b + .1, 22.9, 23.05, -.1, .24); X.box(pale, a - .1, b + .1, 21.95, 22.06, -.1, .24)
    for (a, b), dw, ws in zip(shops, ((-10.72, -9.82), None), (((-12.05, -10.85, 20.0), (-9.68, -8.72, 20.0)), ((-7.72, -6.32, 20.05), (-5.8, -4.42, 20.05)))):
        X.box(cream, a, b, 22.98, 23.36, -.3, .14); X.box(dark, a, b, 22.08, 22.98, -.4, -.1); X.box(cream, a, b, 21.98, 22.1, -.3, .06); repeat(pale, X, a + .05, b - .05, .2, lambda m, V, s: V.relief(m, Polygon([(.085 * math.cos(t), 21.99 + .1 * math.sin(t)) for t in np.radians(np.linspace(180, 360, 7))]), .1, -.05))
        holes = [[(v, z), (v, 21.4), (u, 21.4), (u, z)] for u, v, z in ws] + ([[(dw[1], 17.5), (dw[1], 21.4), (dw[0], 21.4), (dw[0], 17.5)]] if dw else []); skin(tile, X, a, b, 17.5, 21.98, holes, -.04, -.5)
        for u, v, z in ws: X.box(glass, u, v, z, 21.4, -.4, -.2); [X.box(p('#8a9192'), q0, q1, r0, r1, -.25, -.0) for q0, q1, r0, r1 in ((u, v, z, z + .07), (u, v, 21.33, 21.4), (u, u + .07, z, 21.4), (v - .07, v, z, 21.4))]
        if dw: X.box(timber, *dw, 17.5, 21.4, -.45, -.3); X.box(glass, dw[0] + .15, dw[1] - .15, 20.1, 21.2, -.4, -.27)
    # ================================================================ the church's blade sign
    V = X.moved(u=SIGN); m = hang(p, ROW + 2); V.box(pale, -.075, .075, 24.98, 27.72, .36, 1.0); V.box(m, -.082, .082, 25.02, 27.68, .385, .975); [V.box(pale, -.03, .03, z, z + .06, -.05, .4) for z in (25.4, 27.2)]
    return p.models('Chinese Mission of the Epiphany')
