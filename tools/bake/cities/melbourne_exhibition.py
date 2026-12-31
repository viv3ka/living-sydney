"""The Royal Exhibition Building, Melbourne (Joseph Reed, 1879-80): hand-built as painted pieces (cities/painted.py) from the
parts in cities/classical.py.

What it is, from the outside. A long hall in cream-painted render under grey iron roofs, a nave and two aisles 166 m from
end to end, crossed by a transept and crowned by an octagonal drum and a pointed slate dome on eight pale ribs, after
Florence. All round run the same bays: windows in threes at the ground, blind lunettes, panels, a strip of small lights and a
parapet with finials. Each of the four ends is a great round arch with a fan window deep inside it: under a gable at the
east and west, between towers at the south and north. A square pavilion with a curved zinc roof stands at each corner.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 816860: the plan to about 0.1 m, and the heights 59.0 m
    AHD (the aisles), 65.0 (the nave's ridge), 64.0 (the corner pavilions), 69.0 (the crossing's parapet and the north
    towers), 72.5 (the south towers) and 102.5 (the dome's gilded finial).
  Victorian Heritage Database: the dome is 60 m high, which from a floor at 42.3 m AHD is the survey's 102.3; other
    accounts' 68 m is then the top of the flagpole. The fan windows are 13 m wide, the dome 18.3 m across.
  Vicmap aerial imagery (State of Victoria), about 12 cm a pixel, turned to the building's axis (7.5 degrees): the roofs.
  Photographs on Wikimedia Commons: "Melb Royal Exhibition - East Side" (the east end, square on), "Melbourne Royal
    Exhibition Building (Back)" (the north porch and dome), "Royal Exhibition Building Aerial View", "Royal Exhibition
    Building Panorama" and "Royal exhibition building tulips straight" (the south front).

What is measured and what is read off photographs
  The levels of the ends, pavilions and drum are measured on the square-on photograph of the east end between the survey's
  heights, good to about 0.3 m. The north and south porches' are read by ratio off the others, to about half a metre. The west end
  is the east's twin. Bays are spaced to the photographs' count along the south front.
Simplified: the brackets, swags and capitals of the ornament; the fan windows' tracery keeps its three rings of lights.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely import union_all
from cities.painted import Paint, DARK, GLASS, ellipse
from cities.classical import Frame, gon, arch, window

LON, LAT, AXIS = 144.9715, -37.80472, 7.5        # +a north, +b east
FOOT, FLOOR = 40.0, 42.3
MID = -3.7                                        # the nave's centre line, along a
BELT, SILL, STRIP, EAVE, TOP = 47.9, 43.7, 53.3, 55.4, 56.2     # m AHD: the lower cornice, the windows' sills, the main cornice, the upper one, the parapet
HALL, TRANSEPT = (-76.8, 76.8, MID - 24.8, MID + 24.9), (-15.9, 16.0, 21.0, 48.8)
PORTAL = [(76.0, 83.1, MID - 15.2, MID + 15.2), (-83.1, -76.0, MID - 15.2, MID + 15.2)]
CORNERS = [(e * 74.7, MID + f * 29.2) for e in (-1, 1) for f in (-1, 1)]
SOUTH, NORTH = (-14.0, 14.0, -37.5, -28.0), (-12.5, 12.7, 48.7, 56.7)
DRUM = (0.1, -3.8)

WALL, TRIM, SHADE = '#e2dccc', '#f0ebde', '#c9c1ae'
IRON, ZINC, SLATE, BAND, GREEN, GOLD, STONE = '#a4adb3', '#ccd3d6', '#5d5f68', '#665b61', '#2c4a3c', '#d9a93a', '#77767a'
WINDOW = '#2b333a'


def exhibition_building():
    F = Frame(LON, LAT, AXIS); p = Paint(seen=1.08); s, t, sh, iron, zinc, slate, stone = (p(c) for c in (WALL, TRIM, SHADE, IRON, ZINC, SLATE, STONE)); gl = p(WINDOW, GLASS); green = p(GREEN)
    at = lambda W, u, d=0.0: [float((W.P(u, 0, d) - F.O) @ k) for k in (F.B, F.A)]
    side = lambda q, k: next((W, h) for sd, W, h in F.faces(q) if sd == k)
    grown = lambda q, g: (q[0] - g, q[1] + g, q[2] - g, q[3] + g)
    def finial(b, a, z, h=1.5):
        F.block(t, (b - .3, b + .3, a - .3, a + .3), z - .3, z + .25 * h)
        for z0, z1, r, k in ((.25, .55, .2 * h, .85), (.55, 1.0, .17 * h, .12)): F.plan(t, gon(b, a, r, 5), z + z0 * h, z + z1 * h, taper=k, about=(b, a))
    def lunette(W, u, hw, z=BELT + .35):
        W.relief(t, arch(u, z, z + hw + .25, hw + .25, 7).difference(arch(u, z - 1, z + hw, hw, 7)).intersection(rect(u - 9, z, u + 9, z + 9)), .16, -.1); W.relief(sh, arch(u, z, z + hw, hw, 7), .03, -.1); W.relief(t, Polygon(gon(u, z + .42 * hw, .3 * hw, 6)), .12, -.1)
    def panel(W, u, hw, z0=51.4, z1=52.5): W.box(t, u - hw, u + hw, z0, z1, -.1, .1); W.box(s, u - hw + .16, u + hw - .16, z0 + .16, z1 - .16, -.1, .13)
    def lights(W, u, w, z0, z1, n, hw, arched=False):
        """n narrow windows side by side, centred on u."""
        for i in range(n):
            x = u + (i - (n - 1) / 2) * w
            if arched: W.relief(gl, arch(x, z0, z1, hw, 7), .06, -.1); W.relief(t, arch(x, z0, z1 + .16, hw + .16, 7).difference(arch(x, z0 - 1, z1, hw, 7)), .14, -.1)
            else: W.box(gl, x - hw, x + hw, z0, z1, -.1, .06)
    def bay(W, u, w, kind='windows'):
        """One bay of the walls between its pilasters, w wide."""
        if kind == 'windows': W.box(t, u - w / 2 + .75, u + w / 2 - .75, SILL - .25, SILL, -.1, .2); lights(W, u, (w - 1.7) / 3, SILL, 47.1, 3, (w - 1.7) / 6 - .15)
        elif kind == 'door':
            W.box(green, u - w / 2 + .85, u + w / 2 - .85, FLOOR, 47.0, -.1, .08)
            for x in np.linspace(-w / 2 + .85, w / 2 - .85, 5): W.box(p('#1f362c'), u + x - .06, u + x + .06, FLOOR, 47.0, -.1, .13)
        lunette(W, u, min(1.75, w / 2 - .95)); panel(W, u, w / 2 - .95); lights(W, u, (w - 1.0) / 4, STRIP + .45, EAVE - .2, 4, (w - 1.0) / 8 - .13)
    def pier(W, u, r=.42, top=True):
        W.box(t, u - r, u + r, FLOOR, BELT - .3, -.1, .3); W.box(t, u - r - .1, u + r + .1, FLOOR, SILL - .3, -.1, .42); W.box(t, u - r, u + r, BELT, STRIP - .3, -.1, .24); W.box(t, u - r - .08, u + r + .08, STRIP, TOP + .1, -.1, .24)
        if top: b, a = at(W, u, -.05); finial(b, a, TOP + .1)
    def belts(q, skip=(), upper=True):
        """Plinth, lower cornice, main cornice, upper cornice and parapet of a part."""
        F.block(stone, q, FOOT, FLOOR + .15, .35); F.block(t, q, FLOOR + .1, FLOOR + .45, .2)
        F.cornice(t, q, BELT - .35, BELT + .1, .45, 0, skip); F.cornice(t, q, STRIP - .4, STRIP + .1, .6, 1.35, skip)
        if upper: F.cornice(t, q, EAVE, EAVE + .4, .42, 0, skip); F.block(t, q, EAVE + .35, TOP)
    def body(q, skip=()): F.block(s, q, FOOT, TOP - .1); belts(q, skip)
    def bays(W, u0, u1, n, kinds=None, ends=(True, True)):
        w = (u1 - u0) / n
        for i in range(n): bay(W, u0 + (i + .5) * w, w, kinds[i] if kinds else 'windows')
        for i in range(n + 1):
            if (i or ends[0]) and (i < n or ends[1]): pier(W, u0 + i * w)
    # ---------------------------------------------------------------- the long hall: aisles, roofs, nave
    body(HALL)
    for k in 'NS':
        W, half = side(HALL, k); inner = 14.6 if k == 'S' else 16.4; n = 12
        for e in (-1, 1): bays(W, *sorted((e * inner, e * 70.2)), n)
        for e in (-1, 1):                                                          # the small attic over the middle of each side
            u = e * (inner + 70.2) / 2; W.box(s, u - 2.6, u + 2.6, EAVE, 58.0, -1.5, .3); W.box(t, u - 2.9, u + 2.9, 57.7, 58.1, -1.7, .65); W.relief(t, ellipse(u, 58.1, 1.0, .75, 9, 0, 180), .35, -.4); lights(W.moved(d=.3), u, 1.3, 55.9, 57.4, 3, .4, True)
            for x in (-2.4, 2.4): b, a = at(W, u + x, -.3); finial(b, a, 58.1)
    for k in 'EW':
        W, half = side(HALL, k)
        for e in (-1, 1): bays(W, *sorted((e * (15.6), e * 24.4)), 2, ['door'] * 2, (e > 0, e < 0))
    b0, b1, a0, a1 = HALL; F.block(iron, HALL, EAVE, TOP + .03, -.3)
    for e in (-1, 1):
        for f in (-1, 1):
            x = sorted((e * 9.0, e * 76.2)); y = lambda d: MID + f * d; F.hip(iron, (*x, *sorted((y(24.3), y(15.4)))), TOP - .1, 58.6)                 # the outer aisle's roof, then the lean-to against the nave
            F.frustum(iron, (*sorted((e * 15.5, e * 78.2)), *sorted((y(15.5), y(9.5)))), (*sorted((e * 15.5, e * 78.2)), *sorted((y(9.9), y(9.5)))), TOP - .1, 58.2)
        q = (*sorted((e * 14, e * 78.2)), MID - 10, MID + 10); F.block(s, q, 55, 61.2); F.block(t, q, 58.2, 58.6, .1); F.block(t, q, 60.8, 61.2, .3)
        for k in 'NS':
            W, half = side(q, k); m = 44; w = (2 * half - 3) / m
            for i in range(m): W.box(gl, -half + 1.5 + (i + .5) * w - .5, -half + 1.5 + (i + .5) * w + .5, 58.8, 60.6, -.1, .06)
        F.frustum(iron, grown(q, .45), (q[0] - .4, q[1] + .4, MID - 3.2, MID + 3.2), 61.2, 63.9); F.frustum(iron, (q[0] - .4, q[1] + .4, MID - 3.5, MID + 3.5), (q[0] - .4, q[1] + .4, MID - .05, MID + .05), 64.05, 65.0); F.block(sh, (q[0] - .3, q[1] + .3, MID - 3.2, MID + 3.2), 63.6, 64.07)
    # ---------------------------------------------------------------- the transept's north arm
    body(TRANSEPT, ('S',)); F.block(iron, TRANSEPT, EAVE, TOP + .03, -.3); b0, b1, a0, a1 = TRANSEPT
    for k in 'EW': W, half = side(TRANSEPT, k); bays(W, -half + (.4 if k == 'E' else .8), half - (.8 if k == 'E' else .4), 6)
    q = (-9.9, 10.0, 12.0, 52.5); F.block(s, q, 55, 61.2); F.block(t, q, 60.8, 61.2, .3)
    for e in (-1, 1): F.frustum(iron, (*sorted((e * 15.6, e * 9.5)), 20, a1 - .3), (*sorted((e * 10.0, e * 9.5)), 20, a1 - .3), TOP - .1, 58.2)
    for k in 'EW':
        W, half = side(q, k)
        for i in range(24): u = -half + (1.5 if k == 'E' else 4.5) + (i + .5) * (2 * half - 6) / 24; W.relief(gl, arch(u, 58.8, 60.6, .45, 5), .06, -.1)
    F.frustum(iron, grown(q, .45), (-3.2, 3.3, q[2] - .4, q[3] + .4), 61.2, 63.9); F.block(sh, (-3.2, 3.3, q[2] - .3, q[3] + .3), 63.6, 64.07); F.frustum(iron, (-3.5, 3.6, q[2] - .4, q[3] + .4), (0, .1, q[2] - .4, q[3] + .4), 64.05, 65.0)
    # ---------------------------------------------------------------- the great arches
    def fan(W, hw, spring, d):
        """The fan window and doors at the back of an arch hw wide, d behind the wall's face."""
        W = W.moved(d=-d); R = hw - .25; disc = ellipse(0, spring, R, R, 25, 0, 180); holes = []
        for i in range(11): c = math.pi * (i + .5) / 11; holes.append(Polygon([(q[0], q[1] + spring) for q in petal(c, .14 * R, .36 * R, .026 * R, .042 * R)]))
        for i in range(11): c = math.pi * (i + .5) / 11; holes.append(Polygon([(q[0], q[1] + spring) for q in petal(c, .44 * R, .70 * R, .055 * R, .088 * R)]))
        for i in range(13): c = math.pi * (i + .5) / 13; holes.append(Polygon([(x, w + spring) for x, w in gon(.84 * R * math.cos(c), .84 * R * math.sin(c), .088 * R, 8)]))
        W.relief(gl, disc, -.12, -.3); W.relief(t, disc.difference(union_all([h.buffer(0) for h in holes])), 0, -.14)
        W.box(s, -hw, hw, FLOOR, spring, -.4, 0); W.box(t, -hw, hw, spring - .35, spring, 0, .4); W.box(t, -hw, hw, BELT - .35, BELT + .1, 0, .4); w = 2 * hw / 3
        for i in (-1, 0, 1):
            u = i * w; panel(W, u, w / 2 - .5); lunette(W, u, 1.3); W.box(green, u - w / 2 + .55, u + w / 2 - .55, FLOOR, 47.0, -.1, .1); W.box(p('#1f362c'), u - .07, u + .07, FLOOR, 47.0, -.1, .15)
            for x in (-.25, .25): W.box(p('#1f362c'), u + x * w - .05, u + x * w + .05, FLOOR + .5, 46.6, -.1, .14)
        for i in range(4): u = (i - 1.5) * w; u = max(-hw + .3, min(hw - .3, u)); W.box(t, u - .3, u + .3, FLOOR, spring - .3, -.1, .3)
    def petal(c, r0, r1, w0, w1):
        """A long light with a round outer end, pointing out at angle c."""
        k = np.linspace(-math.pi / 2, math.pi / 2, 5); q = [(r0, -w0), *((r1 - w1 + w1 * math.cos(x), w1 * math.sin(x)) for x in k), (r0, w0)]
        return [(r * math.cos(c) - x * math.sin(c), r * math.sin(c) + x * math.cos(c)) for r, x in q]
    def great_arch(W, hw, half, spring, top, depth, back):
        """The wall round an arch: a solid with the arch cut right through it, its mouldings and keystone."""
        W.relief(s, rect(-half, FOOT, half, top).difference(arch(0, FOOT - 1, spring + hw, hw, 25)), 0, -depth); fan(W, hw, spring, back)
        for r0, r1, d in ((hw, hw + .45, .28), (hw + .45, hw + .95, .16)): W.relief(t, arch(0, spring, spring + r1, r1, 25).difference(arch(0, spring - 1, spring + r0, r0, 25)).intersection(rect(-20, spring, 20, 99)), d, -.1)
        for e in (-1, 1): W.box(t, *sorted((e * (hw - .15), e * (hw + 1.15))), spring - .45, spring + .05, -depth, .42); W.box(t, *sorted((e * hw, e * (hw + .95))), FLOOR, spring - .4, -.2, .18)
        W.box(t, -.45, .45, spring + hw - .3, spring + hw + 1.35, -.2, .6)
    for q, k in zip(PORTAL, 'EW'):                                                  # east and west: under a gable
        W, half = side(q, k); inner = 10.6; back = 'W' if k == 'E' else 'E'; core = (q[0], q[1] - 4.5, q[2], q[3]) if k == 'E' else (q[0] + 4.5, q[1], q[2], q[3])
        F.block(s, core, FOOT, TOP - .1); great_arch(W, 5.9, inner, 53.9, 57.6, 4.6, 3.9)
        for e in (-1, 1):
            x = sorted((e * inner, e * half)); W.box(s, *x, FOOT, TOP - .1, -4.6, 0); um = (x[0] + x[1]) / 2; w = x[1] - x[0]; Q = (*sorted((at(W, 0, 0)[0], at(W, 0, -7)[0])), *sorted((at(W, x[0])[1], at(W, x[1])[1])))
            belts(Q, (back, 'N' if at(W, e, 0)[1] < MID else 'S')); F.block(iron, Q, TOP - .1, TOP + .02, -.3); W.box(p(WINDOW, GLASS), um - 1.2, um + 1.2, BELT + .25, BELT + .3, -.1, .05); W.relief(gl, arch(um, BELT + .35, BELT + 1.65, 1.3, 9), .08, -.1); W.relief(t, arch(um, BELT + .3, BELT + 1.95, 1.6, 9).difference(arch(um, 40, BELT + 1.65, 1.3, 9)), .16, -.1); panel(W, um, 1.35)
            for u in (e * (half - .5), e * (inner + .55)): pier(W, u, .45, u == e * (half - .5))
            for u in (e * 7.55, e * 9.65):                                          # giant pilasters carrying the gable
                W.box(t, u - .75, u + .75, FLOOR, BELT - .3, -.1, .5); W.box(s, u - .72, u + .72, BELT - .3, 54.6, -.1, .42); W.box(t, u - .8, u + .8, BELT + .1, BELT + .6, -.1, .52); W.box(t, u - .72, u + .72, 54.6, 55.5, -.1, .55); W.box(t, u - .9, u + .9, 55.45, 55.75, -.1, .68)
            W.box(t, *sorted((e * 6.75, e * 10.6)), BELT - .35, BELT + .1, -.1, .85); W.box(s, *sorted((e * 6.75, e * 10.6)), 55.75, 57.3, -.1, .5); W.box(t, *sorted((e * 6.5, e * 11.1)), 57.2, 57.9, -.3, 1.15)
            W.relief(sh, arch(e * 8.6, 44.6, 46.7, .42, 7), .03, -.1)
            y = sorted((e * 7.2, e * 9.9)); W.box(s, *y, 57, 61.4, -3, -.4); W.box(t, y[0] - .15, y[1] + .15, 61.1, 61.45, -3.15, -.25)
            for u in (e * 7.65, e * 9.45): b, a = at(W, u, -.9); finial(b, a, 61.5, 1.7)
        apex, x = 65.2, 11.1; slope = (apex - .9 - 57.6) / x; gable = Polygon([(-x + .4, 57.5), (x - .4, 57.5), (0, 57.5 + slope * (x - .4))]); W.relief(s, gable.difference(ellipse(0, 53.9, 5.9, 5.9, 48)), 0, -4.6)
        for e in (-1, 1):
            for z, h, d in ((57.6, .55, 1.0), (58.1, .45, 1.3)): W.relief(t, Polygon([(e * x, z), (0, z + slope * x), (0, z + slope * x + h), (e * x, z + h)]), d, -.8)
            W.relief(iron, Polygon([(e * x, 57.5), (0, 57.5 + slope * x), (0, 57.9 + slope * x), (e * x, 57.9)]), -.7, -4.9)      # its roof, behind the raking cornice
            for i in range(12): u = e * (i + .7) * x / 12.5; z = 57.6 + slope * (x - abs(u)); W.box(t, u - .17, u + .17, z - .45, z + .1, -.1, .8)
        W.box(t, -.75, .75, 64.0, 66.2, -1.6, .7); W.box(t, -.9, .9, 66.1, 66.35, -1.75, .85)
        b, a = at(W, 0, -.4); F.plan(t, gon(b, a, .09, 6), 66.3, 73.0)
    def dome4(q, z0, z1, m=zinc, pole=6.0, out=.0):
        """A square curved roof in stepped facets with scalloped bands, a finial and a flagstaff."""
        bm, am = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; h = z1 - z0; n = 6; r = lambda x: (1 - x ** 2.1) ** .62 * .97 + .03; hb, ha = (q[1] - q[0]) / 2, (q[3] - q[2]) / 2; R = lambda x: (bm - hb * r(x), bm + hb * r(x), am - ha * r(x), am + ha * r(x)); xs = [0, .22, .42, .6, .76, .9, .985]
        for x0, x1 in zip(xs, xs[1:]): F.frustum(m, R(x0), R(x1), z0 + h * x0, z0 + h * x1)
        for x in (.42, .9): F.block(sh, R(x), z0 + h * x - .1, z0 + h * x + .07, .08)
        for z, w, g, k in ((z1 - .15, .45, .4, .6), (z1 + .25, .3, .5, 1.0), (z1 + .75, .3, .6, .2)): F.plan(t, gon(bm, am, w, 8), z, z + g, taper=k, about=(bm, am))
        F.plan(t, gon(bm, am, .1, 6), z1 + .9, z1 + pole, taper=.6)
        for sd, W, half in F.faces(q): W.relief(t, ellipse(0, z0 + h * .36, .55, .75, 9, 0, 180).union(rect(-.55, z0 + h * .2, .55, z0 + h * .36)), -.25, -half * .5); W.relief(p(WINDOW, DARK), Polygon(gon(0, z0 + h * .38, .3, 8)), -.2, -.4)
    # south and north: a flat front between two towers
    for q, k, tw, hw, top, z2, dome, inset in ((SOUTH, 'S', 7.0, 6.35, 63.8, 68.4, (69.8, 72.7), 0.0), (NORTH, 'N', 4.6, 5.75, 62.4, 66.0, (67.0, 69.3), 2.4)):
        W, half = side(q, k); x = half - inset; spring = 53.4; back = 'N' if k == 'S' else 'S'; depth = q[3] - q[2]; great_arch(W, hw, x - .02, spring, top - .4, 4.8, 4.0)
        F.block(s, (q[0], q[1], *((q[2] + 4.7, q[3]) if k == 'S' else (q[2], q[3] - 4.7))), FOOT, STRIP); mid = (q[0] + inset, q[1] - inset, *((q[2] + 4.7, q[3]) if k == 'S' else (q[2], q[3] - 4.7))); F.block(s, mid, FOOT, top - .4)
        for j in 'EW':                                                              # the lower storeys, cut by the arch, and the shoulders
            e = 1 if (j == 'E') == (k == 'S') else -1; y = sorted((e * (hw + .95), e * half)); Q = (*sorted((at(W, y[0])[0], at(W, y[1])[0])), q[2], q[3]); F.block(s, (*sorted((at(W, e * (hw + .02))[0], at(W, e * half)[0])), q[2], q[3]), FOOT, STRIP); belts(Q, (back, 'W' if j == 'E' else 'E'), inset > 0)
            if inset: F.block(s, (*sorted((at(W, e * (x - .5))[0], at(W, e * half)[0])), q[2], q[3]), STRIP, TOP - .1); F.block(iron, Q, TOP - .1, TOP + .02, -.3)
            S, sh2 = side(q, j); um = (y[0] + y[1]) / 2
            for u in (-sh2 + .5, sh2 - .5): pier(S, u, .45, inset > 0)
            for u in (y[0] + .4, y[1] - .4): pier(W, u, .4, False)
            if k == 'S': lunette(W, um, 1.25); W.relief(gl, arch(um, BELT + .35, BELT + 1.35, 1.0, 9), .18, -.1); panel(W, um, 1.7); S.box(gl, -.7, .7, 43.9, 47.0, -.1, .06); lunette(S, 0, 1.6); panel(S, 0, 2.6)
            else: W.relief(sh, arch(um, 44.2, 46.6, .5, 7), .03, -.1); W.relief(t, Polygon(gon(um, 51.6, .75, 10)), .12, -.1); W.box(gl, um - 1.6, um - .9, 48.3, 50.8, -.1, .06); W.box(gl, um + .9, um + 1.6, 48.3, 50.8, -.1, .06); lunette(S, 0, 1.6); lights(S, 0, 1.6, 43.9, 47.0, 2, .5)
            # the tower
            u0, u1 = sorted((e * (x - tw), e * x)); T = (*sorted((at(W, u0)[0], at(W, u1)[0])), *((q[2], q[2] + tw + 1.6) if k == 'S' else (q[3] - tw, q[3]))); F.block(s, grown(T, .03), STRIP + .2, top - .1)
            for sd, X, h2 in F.faces(T):
                if sd in (k, j):
                    for f in (-1, 1): v = f * (h2 - .5); X.box(t, v - .45, v + .45, STRIP + .1, top - .35, -.1, .25); X.box(t, v - .55, v + .55, top - 1.9, top - 1.2, -.1, .38)
                    if k == 'S': window(X, 0, 56.8, 59.2, .6, t, gl, 'hood')
                    else: lights(X.moved(d=.06), 0, 1, 57.4, 60.3, 1, .6, True)
            F.cornice(t, T, top - .4, top + .35, .7, .8, (back,)); up = grown(T, -.25); F.block(s, up, top + .3, z2); F.cornice(t, up, z2 - .3, z2 + .3, .5, .7); F.block(t, up, z2 + .3, dome[0] + .1, .05)
            for sd, X, h2 in F.faces(up):
                lights(X, 0, 1.6, top + 1.2, z2 - 1.0, 2 if k == 'S' else 1, .5, True)
                for f in (-1, 1): v = f * (h2 - .45); X.box(t, v - .4, v + .4, top + .3, z2 - .3, -.1, .15)
            for b in (up[0] + .4, up[1] - .4):
                for a in (up[2] + .4, up[3] - .4): finial(b, a, dome[0] + .1, 1.6)
            dome4(grown(up, -.55), dome[0], dome[1], pole=7.0)
        W.box(t, -x + tw, x - tw, top - .4, top + .35, -4.8, .6); W.box(s, -x + tw, x - tw, top + .3, top + 2.0, -.8, -.1); W.box(t, -x + tw, x - tw, top + 1.85, top + 2.1, -.95, .05)
        for u in np.arange(-x + tw + .6, x - tw, .8): W.box(t, u - .17, u + .17, top - .75, top - .3, -.1, .42)
        for u in np.linspace(-(x - tw) + .9, x - tw - .9, 5): W.box(t, u - .4, u + .4, top + .3, top + 2.0, -.9, .0)
        for e in (-1, 1): W.relief(t, Polygon(gon(e * (hw - .35), spring + hw - .1, .75, 12)).difference(Polygon(gon(e * (hw - .35), spring + hw - .1, .5, 12))), .14, -.1)
        F.block(iron, mid, top - .5, top + .05, -.2)
    # the south arm's roof terrace behind the porch
    F.block(s, (-11.5, 11.5, -29, -18), 54, 61.0); F.block(p('#84705f'), (-11.2, 11.2, -29, -18), 60.9, 61.1)
    # ---------------------------------------------------------------- the corner pavilions
    for b, a in CORNERS:
        q = (b - 4.75, b + 4.75, a - 4.65, a + 4.65); F.block(s, q, FOOT, 58.4); belts(q, upper=False); F.cornice(t, q, 56.9, 57.5, .65, .95); F.block(t, q, 57.5, 58.55, .05); F.block(t, q, 58.35, 58.6, .2)
        for sd, W, half in F.faces(q):
            for e in (-1, 1): u = e * (half - .75); W.box(t, u - .7, u + .7, FLOOR, BELT - .3, -.1, .22); W.box(t, u - .7, u + .7, BELT, STRIP - .3, -.1, .2); W.box(t, u - .65, u + .65, STRIP, 56.9, -.1, .2)
            lights(W, 0, 1.25, SILL, 47.1, 3, .43); W.box(t, -2.1, 2.1, SILL - .25, SILL, -.1, .2); lunette(W, 0, 1.9); panel(W, 0, 2.6); lights(W, 0, 1.15, 53.9, 55.7, 3, .36, True); W.relief(t, ellipse(0, 58.55, .95, .85, 9, 0, 180), .1, -.35)
        for x in (-4.1, 4.1):
            for y in (-4.0, 4.0): finial(b + x, a + y, 58.6, 1.6)
        dome4((b - 4.1, b + 4.1, a - 4.0, a + 4.0), 58.5, 63.0, pole=7.4)
    # ---------------------------------------------------------------- the crossing, the drum and the dome
    cross = union_all([rect(-16.0, MID - 10.3, 16.0, MID + 10.2), rect(-11.1, MID - 16.0, 11.1, MID + 16.0)]); F.extrude(s, cross, 55, 67.4)
    for z0, z1, g in ((66.0, 66.3, .15), (67.2, 67.6, .35), (67.6, 67.9, .75), (67.9, 68.8, .0), (68.7, 69.0, .2)): F.extrude(t, cross.buffer(g, join_style='mitre') if g else cross, z0, z1)
    F.extrude(p('#84705f'), cross.buffer(-.4, join_style='mitre'), 68.9, 69.04)
    for x, y in [(a_, b_) for a_ in (-15.6, 15.6) for b_ in (-9.9, 9.8)] + [(a_, b_) for a_ in (-10.7, 10.7) for b_ in (-15.6, 15.6)]: finial(x, MID + y, 69.0, 1.7)
    for sd, W, half in F.faces((-16.0, 16.0, MID - 16.0, MID + 16.0)):
        for e in (-1, 1): window(W, e * 7.6, 62.4, 64.6, .5, t, gl, 'hood')
    c = DRUM; R = lambda x: x / math.cos(math.pi / 8); octo = lambda m, r0, r1, z0, z1: F.plan(m, gon(*c, R(r0), 8), z0, z1, taper=r1 / r0, about=c)
    A = 9.75                                                                        # half the drum's width across its flats
    octo(s, A + .35, A + .35, 68.9, 73.0); octo(t, A + .75, A + .55, 69.0, 70.6); octo(t, A + .7, A + .7, 72.7, 73.1); octo(s, A, A, 73.0, 82.6); octo(t, A + .4, A + .4, 75.2, 75.6)
    octo(t, A + .3, A + .3, 82.0, 82.4); octo(t, A + .55, A + .85, 82.4, 83.0); octo(t, A + 1.0, A + 1.0, 83.0, 83.3); octo(s, A + .3, A + .3, 83.3, 85.4); octo(t, A + .5, A + .5, 85.3, 85.7)
    for i in range(8):
        W = F.wall(*c, i * 45).moved(d=A); h = A * math.tan(math.pi / 8)
        for u in (-1.75, 1.75):
            lights(W, u, 1.35, 75.9, 80.5, 2, .47, True); W.box(sh, u - 1.35, u + 1.35, 73.6, 74.8, -.1, .06)
        for u in (-h + .45, 0, h - .45): W.box(t, u - .36, u + .36, 73.1, 82.0, -.1, .34); W.box(t, u - .45, u + .45, 80.8, 81.4, -.1, .46); W.box(t, u - .36, u + .36, 83.3, 85.7, -.1, .55)
        for j in range(9): u = -h + (j + .5) * 2 * h / 9; W.box(t, u - .17, u + .17, 81.95, 82.5, -.1, .8)
        t8 = math.radians(i * 45); finial(c[0] + (A + .2) * math.sin(t8), c[1] + (A + .2) * math.cos(t8), 85.7, 1.6)
        t8 += math.pi / 8; finial(c[0] + (R(A) + .1) * math.sin(t8), c[1] + (R(A) + .1) * math.cos(t8), 85.7, 2.0)
    z0, z1, r0, r1 = 85.6, 97.4, 9.2, 1.25; X = np.linspace(0, 1, 11); prof = [(r1 + (r0 - r1) * (1 - x ** 2.05) ** .72, z0 + (z1 - z0) * x) for x in X]
    for i, ((ra, za), (rb, zb)) in enumerate(zip(prof, prof[1:])): octo(p(BAND) if i in (2, 3) else slate, ra, rb, za, zb)
    for i in range(8):                                                              # the ribs, and a round dormer on each face
        t8 = math.radians(i * 45 + 22.5); o = F.O + F.B * c[0] + F.A * c[1]; N = F.B * math.sin(t8) + F.A * math.cos(t8); U = F.B * math.cos(t8) - F.A * math.sin(t8); v = []
        for r, z in prof: v += [o + N * (R(r) + k) + U * w + np.array([0, 0, z]) for k, w in ((-.3, -.17), (.16, -.17), (.16, .17), (-.3, .17))]
        f = []
        for j in range(len(prof) - 1):
            for k in range(4): a, b = 4 * j + k, 4 * j + (k + 1) % 4; f += [[a, b, b + 4], [a, b + 4, a + 4]]
        n = 4 * (len(prof) - 1); f += [[0, 2, 1], [0, 3, 2], [n, n + 1, n + 2], [n, n + 2, n + 3]]; v = np.array(v); f = np.array(f); q = v[f] - v[0]
        if np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() < 0: f = f[:, ::-1]
        zinc.add(v, f)
        r, z = np.interp(.46, X, [q[0] for q in prof]), z0 + .46 * (z1 - z0); W = F.wall(*c, i * 45).moved(d=float(r)); W.relief(green, arch(0, z - .9, z + 1.0, .95, 9), .4, -1.6); W.relief(p(WINDOW, DARK), Polygon(gon(0, z + .05, .55, 10)), .45, .2); W.box(green, -1.2, 1.2, z - 1.05, z - .8, -.8, .7); W.relief(green, Polygon([(-.35, z + .95), (.35, z + .95), (0, z + 1.6)]), .45, -.6)
    F.plan(green, gon(*c, 1.65, 8), 97.2, 97.7); F.plan(green, gon(*c, .8, 8), 97.7, 100.3); F.plan(green, gon(*c, 1.4, 8), 100.1, 100.5)
    for x, y in gon(*c, 1.1, 8): F.block(green, (x - .14, x + .14, y - .14, y + .14), 97.7, 100.2)
    gold = p(GOLD)
    for za, zb, r, k in ((100.5, 101.0, 1.35, .9), (101.0, 101.5, 1.21, .6), (101.5, 101.9, .73, .4), (101.9, 102.5, .35, .4)): F.plan(gold, gon(*c, r, 10), za, zb, taper=k, about=c)
    F.plan(t, gon(*c, .1, 6), 102.3, 110.3, taper=.7); W = F.wall(*c, 135); W.box(p('#24346e'), .08, 2.9, 108.4, 110.0, -.03, .03)
    return p.models('Royal Exhibition Building')
