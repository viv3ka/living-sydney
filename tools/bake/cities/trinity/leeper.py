"""Leeper (Leonard Terry, built by James Lawrence, 1870-72), first the Provost's or Warden's lodge and the college's first building, Trinity College:
two gabled ranges of brown Tasmanian sandstone side by side with a valley between them, a gabled wing running east, a battlemented bay at the foot
of the south and the east gable, and a chimney that climbs the whole west front.

The faces, in the college's frame (b east, a north, z m AHD; the tables WESTFRONT and EASTFRONT give every window's place, lights and levels)
  West (b 75.85, a -2.8 to 24.1), three floors, north to south. Top: a pair, a single light, a pair, a pair, then a pair set 0.8 m lower. Middle: a pair,
    two singles, a pair, two singles. Ground: two slits, two singles in long and short stones, the door, a pair, and the old front door, an arch in a
    square frame glazed with two lights. Square labels over all but the ground floor's slits and singles. 49 brackets under the gutter, 0.44 m apart.
    Downpipes at a 23.65 and 13.25 and to each side of the stack, where they bend with it.
  South gable (a -2.8, ridge b 78.95) and the wing's east gable (b 90.1, ridge a 3.62): the bay, three tall cusped lights under a label, an iron tie.
  Wing, south (a 0.25): a window like the bays' and two tall cusped lights over it. Its north side and the west range's short east side: blank.
  East (b 87.85, a 7 to 24.1): a pair, three lights and a pair on the top floor, under plain lintels; the same below under labels; two windows of three
    lights on the ground. Downpipes at a 23.6, 15.26, 18.72 and 19.35.
  North (a 24.1): two gables over the hall's roof, blank but for a small window beside the valley's downpipe; an iron tie in each.

Sources
  City of Melbourne, 2023 building footprints (structure 815064, its south-east range) and 3D Point Cloud 2018, both CC BY 4.0: the walls' planes, ridges,
    eaves, valley, stacks and bays, to about 0.25 m.
  The college's photograph of the west front, upright and square on ("leeper-building", on its page about Alexander Leeper, trinity-college.shorthandstories
    .com): every window, pipe, bracket and offset of that front, scaled by the surveyed length (51.9 pixels to a metre), to about 0.05 m along and 0.1 m up.
  The college's "Leeper.jpg": the door, lantern, creeper, and the lights' splays, labels and leading, close to. Its photograph of 1876 ("Leeper and students"):
    the front door's arch and carved spandrels, before it was glazed.
  Wikimedia Commons, "Trinity College Leeper Building Window Detail ... (4598952950)": a bay at full size, its canted side nearly square on: the cusped
    heads and circles, brackets, parapet and shield; and, past the corner, the wing's south windows. It is taken to be the south bay, from the light and
    from what stands beside it. "Trinity College Leeper Building ... (4598953860)": the stack's four flues, its cap and its offsets.
  Hayball's two photographs of Farran Hall that take in Leeper from the north-east and the south-east (Thurston Empson): the east front, the gables' copings,
    kneelers and ties, the ridge stacks. A camera was fitted to each from surveyed points and the windows read through it, to about 0.15 m.
  The college's aerial photograph of 2021: the north gables, and the small window there, to about 0.3 m.
  The college's pages and the National Trust's citation (B0629, as a search quoted it; the register refused to open): the dates, builder and stone.
  Photographs are measured from, never copied.

Where this leaves the survey: the southernmost ridge stack is as high as the other two, 59.85 m, as the photographs from the west and the south-east
show; the cloud caught it only to 58.8.

Estimated: on the east front, the top floor's window nearest the wing (only its edge is seen) and the one drawn under it, and the lower half of the ground
window beside the pipe; the east front between that and the wing, left blank; how far the wing's two south windows reach (a strip 0.3 m wide is seen);
the levels of the east bay and the sills of both gables' tall lights, taken from the south; the wing's north side; the ties on the south and
north-west gables; the ridge stacks' depth; the lantern being lit at night. The paler and darker stones are scattered by chance, not traced. Left out: the
relieving arches over the windows, the carving in the old door's spandrels beyond a boss, the east creeper, the handrails and signs.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.ops import unary_union
from cities.painted import DARK, LIT
from cities.classical import gon
from cities.trinity.kit import Kit, SAND, DRESS, BLUESTONE, LEAD

TOP, PLOT, MOST = 59.85, (74.4, 92.0, -4.7, 24.9), 60000         # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

G, EAVE, RIDGE = 42.3, 53.35, 57.1                               # below the lowest ground; the top of the gutter; the ridges
WEST, EAST, SOUTH, NORTH, RETURN, WING = 75.85, 87.85, -2.8, 24.1, 82.2, (90.1, .25, 7.0)      # the walls' planes: b, b, a, a; the west range's east side; the wing's gable and sides
R1, R2, R3 = 78.95, 84.75, 3.62                                  # the ridges: two along a, the wing's along b
TOPF, MID, LOW = (50.67, 52.26), (48.0, 49.44), (44.47, 45.75)   # the sills and crowns of the lights on each floor of the west front
# the west front, north to south: (a, lights, sill, crown, hood). Read off an upright, square-on photograph
WESTFRONT = [(21.61, 2, *TOPF, 1), (19.06, 1, *TOPF, 1), (14.50, 2, *TOPF, 1), (10.61, 2, *TOPF, 1), (6.54, 2, 49.57, 51.49, 1),
             (21.59, 2, *MID, 1), (19.05, 1, *MID, 1), (16.88, 1, *MID, 1), (14.50, 2, *MID, 1), (12.13, 1, *MID, 1), (9.92, 1, *MID, 1),
             (16.87, 1, *LOW, 0), (14.49, 1, *LOW, 0), (9.89, 2, 44.49, 46.10, 1)]
SLITS, DOOR, GARDEN = (21.66, 19.11), 12.09, 6.58
# the east front, north to south; the last two are half seen past the wing
EASTFRONT = [(21.82, 2, 50.65, 52.08, 2), (17.10, 3, 50.60, 52.03, 2), (11.90, 2, 50.60, 52.03, 2), (21.82, 2, 47.43, 49.13, 1), (17.10, 3, 47.43, 49.13, 1), (11.90, 2, 47.43, 49.13, 1), (17.10, 3, 44.2, 45.98, 1), (13.60, 3, 44.2, 45.98, 1)]


def arched(u, w0, w1, hw, n=7):
    """A light's outline: round-headed, a little flatter than a half circle."""
    t = np.linspace(0, math.pi, n); return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + hw * math.cos(q), w1 - .92 * hw + .92 * hw * math.sin(q)) for q in t])
def tudor(u, w0, w1, hw, rise=.77):
    """The four-centred arch of the two doors, traced from the front door in the college's photograph of 1876."""
    q = [(1, 0), (.975, .28), (.89, .52), (.74, .70), (.42, .86)]; s = w1 - rise * hw; return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + x * hw, s + y * rise * hw) for x, y in q] + [(u, w1)] + [(u - x * hw, s + y * rise * hw) for x, y in q[::-1]])
def foils(c, n, r0, r1, t0=0.0, t1=360.0):
    """Points round a cusped opening about c: n foils from t0 to t1 degrees, their cusps at r0 and their crowns at r1."""
    st = (t1 - t0) / n; out = []
    for i in range(n):
        for f, g in ((0, 0), (.1, .62), (.3, .95), (.7, .95), (.9, .62)): r = r0 + (r1 - r0) * g; t = math.radians(t0 + (i + f) * st); out.append((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    return out
def cusped(u, w0, w1, hw):
    """A light with a head of five foils, traced from the bay."""
    return Polygon([(u - hw, w0), (u + hw, w0)] + foils((u, w1 - hw), 5, .64 * hw, 1.02 * hw, 0, 180)[1:] + [(u - .64 * hw, w1 - hw)])
def lobed(hb, ha, cuts, c=.17, v=.16):
    """A chimney shaft's plan about its middle: corners cut off, and a groove between each two flues, on its two long sides (along b)."""
    s = [(-hb + c, -ha)] + [p for x in cuts for p in ((x - .09, -ha), (x, -ha + v), (x + .09, -ha))] + [(hb - c, -ha), (hb, -ha + c), (hb, ha - c)]; return s + [(hb - c, ha)] + [(x, -y) for x, y in s[1:-3][::-1]] + [(-hb + c, ha), (-hb, ha - c), (-hb, -ha + c)]


def leeper():
    k = Kit(); F = k.F; wall, dress, cope, slate, lead, blue = k.c(SAND), k.c(DRESS), k.c('#a8977a'), k.c('#786a5c'), k.c(LEAD), k.c(BLUESTONE); sill = k.c('#9a8768'); came, door = k.p('#5d646a', DARK), k.p('#2c323c', DARK)
    jog = iter(np.arange(1, 400) * .0011 % .0173)

    rng = np.random.default_rng(1872); tones = [k.c(c) for c in ('#b3a180', '#c2b292', '#998664', '#8e7b5e')]

    # ---- the parts
    def run(W, m, prof, u0, u1): W.moved(turn=90).relief(m, Polygon(prof), -u0, -u1)                      # a moulding of section (out, up) along a wall
    def ringed(W, m, rings):
        """A closed moulding round an opening: its section's corners, each an outline of as many points with how far out it stands."""
        n, c = len(rings), len(rings[0][0]); v = np.concatenate([W.P([x for x, _ in o], [y for _, y in o], d) for o, d in rings]); f = []
        for a in range(n):
            b = (a + 1) % n
            for i in range(c): j = (i + 1) % c; f += [(a * c + i, a * c + j, b * c + j), (a * c + i, b * c + j, b * c + i)]
        f = np.array(f); e = v[f] - v[0]; m.add(v, f if np.einsum('ij,ij->i', e[:, 0], np.cross(e[:, 1], e[:, 2])).sum() > 0 else f[:, ::-1])
    def splay(W, m, q, sec):
        """A mitred frame round the rectangle q: its section in (inwards, out) from q's own edge."""
        u0, w0, u1, w1 = q; ringed(W, m, [([(u0 + i, w0 + i), (u1 - i, w0 + i), (u1 - i, w1 - i), (u0 + i, w1 - i)], d) for i, d in sec])
    def arch_splay(W, m, foot, top, hw, sec):
        """The same round a four-centred arch, its section in (inwards, out) from the arch of half width hw with its point at top."""
        ringed(W, m, [(list(tudor(0, foot, top - i, hw - i).exterior.coords)[:-1], d) for i, d in sec])
    def leading(W, q, d, du=.17, dw=.29, r=.014):
        """Diamond leading over a light: each came a three-sided bar of its own, cut to the light's outline."""
        u0, w0, u1, w1 = q.bounds; c = (u0 + u1) / 2; n = int((w1 - w0) / dw + (u1 - u0) / du) + 2; s = dw / du; L = math.hypot(1, s)
        for e in (-1, 1):
            for i in range(-n, n + 1):
                g = q.intersection(LineString([(c - 9, w0 + i * dw - 9 * e * s), (c + 9, w0 + i * dw + 9 * e * s)]))
                for h in getattr(g, 'geoms', [g]):
                    if h.geom_type != 'LineString' or h.length < .12: continue
                    (x0, y0), (x1, y1) = h.coords[0], h.coords[-1]; (x0, y0), (x1, y1) = sorted(((x0, y0), (x1, y1))); px, py = -e * s / L * r, r / L
                    v = W.P([x0 - px, x0 + px, x0, x1 - px, x1 + px, x1], [y0 - py, y0 + py, y0, y1 - py, y1 + py, y1], [d, d, d + .016, d, d, d + .016]); f = np.array([(0, 1, 2), (3, 5, 4), (0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (2, 5, 3), (2, 3, 0)]); t = v[f] - v[0]
                    came.add(v, f if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0 else f[:, ::-1])
    def glazing(X, q, bars=(), d=-.27):
        u0, w0, u1, w1 = q.bounds; leading(X, q, d + .005)
        for w in bars: X.box(k.iron, u0, u1, w - .025, w + .025, d - .02, d + .05)
    def hood(X, t, top, drop, m=dress):
        """A square label: over the head, down each side, and a foot turned out."""
        o = [(-t, top), (t, top), (t, drop + .07), (t + .07, drop + .07), (t + .07, drop), (t - .1, drop), (t - .1, top - .1), (-t + .1, top - .1), (-t + .1, drop), (-t - .07, drop), (-t - .07, drop + .07), (-t, drop + .07)]; X.relief(m, Polygon(o[::-1]), .13, -.05)
    def window(X, n, w0, w1, label=1, hw=.255, st=.69, shape=arched, grow=.06, d=0.0):
        """n lights sunk in a square frame: a band flush with the wall, a splay, an arch round each light, the glass and its leading. Returns the hole to
        leave in the wall. label 1: a hood; 2: a plain lintel (the east front's top floor); 0: neither."""
        us = [(i - (n - 1) / 2) * st for i in range(n)]; t = us[-1] + hw + .09; q = (-t, w0, t, w1 + .09); o = (-t - .13, w0 - .15, t + .13, w1 + .21); X.relief(k.gl, rect(*q), -.27, -.43)
        plate = rect(*q); [X.relief(dress, p, a, b) for p, a, b in ((plate.difference(unary_union([arched(u, w0 - .5, w1 + grow, hw + grow) for u in us])), -.12, -.2), (plate.difference(unary_union([shape(u, w0 - .5, w1, hw) for u in us])), -.2, -.3))]
        splay(X, dress, o, [(-.1, .03), (0, .03), (.14, -.13), (.14, -.36), (-.1, -.36)])
        for u in us: g = shape(u, w0, w1, hw); glazing(X, g, (w1 - .92 * hw, (w0 + w1 - .92 * hw) / 2))
        run(X, sill, [(-.36, o[1] - .08), (.08, o[1] - .08), (.08, o[1] - .02), (.02, o[1] + .02), (-.14, w0 + .02), (-.36, w0 + .02)], o[0] - .06, o[2] + .06)
        if label == 1: hood(X, t + .36, w1 + .37, w1 - .17)
        if label == 2: X.box(dress, -t - .3, t + .3, w1 + .2, w1 + .47, -.1, .06)
        e = next(jog); return rect(o[0] - .05 - e, o[1] - .06 - e, o[2] + .05 + e, o[3] + .05 + e)
    def tracery(X, n, w0=43.97, st=.64, hw=.205, r=.28):
        """The bays' lights: cusped heads under a row of cusped circles, pierced between, as the photograph of 2010 shows them at full size."""
        us = [(i - (n - 1) / 2) * st for i in range(n)]; c, s = 46.6, 46.0; t = us[-1] + .32; q = rect(-t, w0, t, 46.91); X.relief(k.gl, q, -.27, -.43); front = q; back = q; tri = []
        for u in us:
            front = front.difference(Point(u, c).buffer(r, 4)).difference(arched(u, w0 - .5, s + r, r, 9)); back = back.difference(Polygon(foils((u, c), 8, .135, .21, 22.5, 382.5))).difference(cusped(u, w0 - .5, 46.19, hw))
            for e in (-1, 1): x = u + e * .29; tri += [Polygon([(x, 46.88), (x - e * .15, 46.88), (x, 46.73)]), Polygon([(x, 46.34), (x - e * .12, 46.34), (x, 46.46)]), Polygon([(x, 46.29), (x - e * .12, 46.29), (x, 46.17)])]
        for i, g in enumerate(tri): front = front.difference(Polygon([(x, y + (i % 6) * .0016 + (i // 6) * .0007) for x, y in g.exterior.coords[:-1]]))
        X.relief(dress, front, -.11, -.18); X.relief(dress, back, -.18, -.3)
        for u in us: glazing(X, cusped(u, w0, 46.19, hw), (45.96, 45.27, 44.6)); glazing(X, Polygon(foils((u, c), 8, .135, .21, 22.5, 382.5)))
        run(X, blue, [(-.36, w0 - .18), (.05, w0 - .18), (.05, w0 - .13), (-.11, w0 + .02), (-.36, w0 + .02)], -t - .1, t + .1); o = (-t - .1, w0 - .14, t + .1, 47.01); splay(X, dress, o, [(-.05, .01), (0, .01), (.1, -.12), (.1, -.36), (-.05, -.36)]); e = next(jog); return rect(o[0] - e, o[1] - e, o[2] + e, o[3] + e)
    def sheet(W, outline, holes, m=wall, t=.4, keep=(), mottle=16):
        for h in holes: outline = outline.difference(h)
        W.relief(m, outline, 0, -t); u0, w0, u1, w1 = outline.bounds; free = outline.buffer(-.5, join_style='mitre').difference(unary_union([h.buffer(.28, join_style='mitre') for h in holes] + list(keep)))
        for _ in range(int(free.area * mottle)):                            # the wall's own patchwork: stones paler and darker than the rest, in courses, standing a little rough
            x, y, l = rng.uniform(u0, u1), 43.5 + .2 * rng.integers(0, 70), rng.uniform(.28, .75); q = rect(x, y, x + l, y + (.19 if rng.random() < .7 else .39))
            if free.contains(q): W.box(tones[rng.choice(4, p=(.34, .2, .3, .16))], *[q.bounds[i] for i in (0, 2, 1, 3)], -.05, .035); free = free.difference(q.buffer(.03, join_style='mitre'))
    def shift(h, u): x0, y0, x1, y1 = h.bounds; return rect(x0 + u, y0, x1 + u, y1)
    def place(W, u, draw): X = k.at(W, u); return shift(draw(X), float((X.O - W.O) @ W.U))
    def gable_end(c, h0, h1, h): s = (RIDGE - 53.15) / h; y = RIDGE + .15; return Polygon([(c - h0, G), (c + h1, G), (c + h1, y - s * h1), (c, y), (c - h0, y - s * h0)])        # h: to the coping's foot
    def coping(W, c, h0, h1, feet=(1, 1)):
        """A gable's coping: a slab standing over the roof, a corbelled kneeler at each foot, and a square stone at the point."""
        slope = (RIDGE - 53.15) / max(h0, h1); y = lambda x: RIDGE + .12 - slope * x; L = Polygon([(c - h0, y(h0)), (c, y(0)), (c + h1, y(h1)), (c + h1, y(h1) + .24), (c, y(0) + .24), (c - h0, y(h0) + .24)]); W.relief(cope, L, .09, -.45); W.box(cope, c - .16, c + .16, y(0) + .02, y(0) + .44, -.32, .12)
        for e, h, f in ((-1, h0, feet[0]), (1, h1, feet[1])):
            if f: o = c + e * (h - .06); P = [(o - e * .42, 52.84), (o - e * .3, 52.84), (o - e * .2, 52.95), (o - e * .2, 53.02), (o - e * .08, 53.1), (o - e * .08, 53.2), (o, 53.27), (o, y(h) + .12), (o - e * .42, y(h) + .2)]; W.relief(dress, Polygon(P), .05, -.43)
    def eaves(W, u0, u1, first, step=.4375):
        """The stone cornice under the gutter, on square brackets from `first` southwards (or whichever way u falls)."""
        run(W, dress, [(-.1, 53.02), (.1, 53.02), (.19, 53.11), (.26, 53.13), (.26, 53.23), (-.1, 53.23)], u0, u1); run(W, lead, [(-.1, 53.21), (.28, 53.21), (.33, 53.35), (-.1, 53.35)], u0, u1)
        n = int((u1 - .1 - first) / step) + 1; k.row(W, [first + i * step for i in range(n)], lambda X: X.moved(turn=90).relief(dress, Polygon([(-.05, 52.83), (.09, 52.83), (.18, 52.9), (.21, 53.05), (-.05, 53.05)]), .08, -.08))
    def pipe(W, u, z0, z1, m=k.iron, d=.09, r=.05, head=True):
        X = k.at(W, u); X.prism(m, [(r * math.cos(t), d + r * math.sin(t)) for t in np.arange(6) * math.pi / 3], z0, z1)
        if head: X.prism(m, [(-.1, .02), (.1, .02), (.1, .2), (-.1, .2)], z1 - .25, z1, 1.25, (0, .1))
    def anchor(W, u):
        """The iron that holds each gable to its roof: an S over a cross, and a boss to either side."""
        X = k.at(W, u); t = np.radians(np.arange(-60, 181, 40)); top = [(.13 * math.cos(q), 55.95 + .15 * math.sin(q)) for q in t]; low = [(-x, 111.52 - y) for x, y in top[::-1]]; X.relief(k.iron, LineString(top[::-1][::-1] and low[::-1][::-1] + top).buffer(.04, quad_segs=1, join_style='mitre', mitre_limit=2).simplify(.004), .09, -.02)
        X.relief(k.iron, Polygon([(-.05, 54.05), (.05, 54.05), (.05, 55.0), (.3, 54.97), (.3, 55.09), (.05, 55.12), (.05, 55.5), (-.05, 55.5), (-.05, 55.12), (-.3, 55.09), (-.3, 54.97), (-.05, 55.0)]), .1, -.02); [X.relief(k.iron, Point(e * .82, 55.8).buffer(.09, 2), .08, -.02) for e in (-1, 1)]
    def quoins(W, e, u, z0, z1, h=.42):
        """Long and short corner stones up the edge u of a wall, which lies on its e side."""
        for i in range(int((z1 - z0) / h)): t = .62 if i % 2 else .34; W.box(k.c('#b19d7d'), min(u, u + e * t), max(u, u + e * t), z0 + i * h + .015, z0 + (i + 1) * h - .015, -.05, .04)
    def stack(c, hb, ha, z, cuts, turn=False, foot=55.0, pots=()):
        """A chimney: a square foot, a sloped offset, flues standing together as one grooved shaft, and a moulded cap that breaks round them. z: the offset's
        lower edge, then the shaft's foot, its head and the cap's top. turn: its flues stand in a row along a."""
        f = (lambda P: [(c[0] + y, c[1] + x) for x, y in P]) if turn else (lambda P: [(c[0] + x, c[1] + y) for x, y in P]); plan = lobed(hb, ha, cuts); big = lambda g: [(x * (1 + g / hb), y * (1 + g / ha)) for x, y in plan]; sq = lambda g: [(-hb - g, -ha - g), (hb + g, -ha - g), (hb + g, ha + g), (-hb - g, ha + g)]
        F.plan(wall, f(sq(.1)), foot, z[0]); F.plan(dress, f(sq(.17)), z[0] - .02, z[0] + .1); F.plan(dress, f(sq(.15)), z[0] + .1, z[1], min(hb / (hb + .15), ha / (ha + .15)) + .02, c); F.plan(k.c('#c0aa84'), f(plan), z[1] - .05, z[2])
        F.plan(dress, f(big(.03)), z[2] - .02, z[2] + .16, (hb + .13) / (hb + .03), c); F.plan(dress, f(big(.14)), z[2] + .16, z[3] - .16); F.plan(dress, f(big(.13)), z[3] - .16, z[3], .86, c)
        for x in pots: q = f([(x, 0)])[0]; k.turned(k.c('#d8c6a0'), *q, [(.19, z[3] - .05), (.17, z[3] + .1), (.15, z[3] + .7), (.2, z[3] + .76), (.2, z[3] + .84), (.15, z[3] + .9), (.13, z[3] + .9)], 8)

    # ---- the roofs: two ridges side by side with a valley between, and the wing's ridge running back into both
    def roof(c, a0, a1, h, along):
        z0 = EAVE - .06; s = (RIDGE - z0) / h; W = F.wall(c, a0, 'S') if along == 'a' else F.wall(a1, c, 'E'); W.relief(slate, Polygon([(-h, z0), (h, z0), (0, RIDGE)]), 0, -(a1 - a0)); W.relief(lead, Polygon([(-.15, RIDGE - .15 * s + .04), (.15, RIDGE - .15 * s + .04), (0, RIDGE + .09)]), 0, -(a1 - a0))
    roof(R1, SOUTH + .1, NORTH - .1, 3.42, 'a'); roof(R2, R3, NORTH - .1, 3.4, 'a'); roof(R3, R1, WING[0] - .1, 3.68, 'b')

    # ---- the walls: a core, and a sheet on each face with the windows' holes through it
    for q in ((WEST, RETURN, SOUTH, NORTH), (81.5, EAST, 3.0, NORTH), (81.5, WING[0], WING[1], WING[2])): F.block(wall, (q[0] + .38, q[1] - .38, q[2] + .38, q[3] - .38), G, 53.2); F.block(blue, q, G, 43.3, .1); F.frustum(blue, (q[0] - .1, q[1] + .1, q[2] - .1, q[3] + .1), (q[0] - .01, q[1] + .01, q[2] - .01, q[3] + .01), 43.3, 43.42)
    W, E, S, N, D, B = F.wall(WEST, 0, 'W'), F.wall(EAST, 0, 'E'), F.wall(0, SOUTH, 'S'), F.wall(0, NORTH, 'N'), F.wall(WING[0], 0, 'E'), F.wall(0, WING[1], 'S'); z = 53.25

    # the west front
    hs = [place(W, -a, lambda X: window(X, n, w0, w1, lab)) for a, n, w0, w1, lab in WESTFRONT]
    def slit(X):
        o = (-.17, 44.3, .17, 45.68); X.relief(k.dark, rect(*o), -.3, -.43); splay(X, dress, o, [(-.1, .05), (0, .05), (.105, -.12), (.105, -.36), (-.1, -.36)]); return rect(-.22, 44.26, .22, 45.73)
    def long_short(x0, w0, w1, x1, u=0.0, n=5):
        """A surround in long and short stones."""
        h = (w1 - w0) / n; return unary_union([rect(u - (x1 if i % 2 else x0), w0 + i * h, u + (x1 if i % 2 else x0), w0 + (i + 1) * h) for i in range(n)])
    ss = []
    for a in SLITS: hs.append(place(W, -a, slit)); ss.append((-a, .34, 44.18, 45.82, .56, .2, 44.27, 45.71))
    for a in (16.87, 14.49): ss.append((-a, .6, 44.15, 46.05, .84, .58, 44.28, 46.0))
    for u, x0, w0, w1, x1, i0, j0, j1 in ss: k.at(W, u).relief(dress, long_short(x0, w0, w1, x1).simplify(.001).difference(rect(-i0, j0, i0, j1)), .09, -.05)
    def front_door(X):
        o = rect(-.95, 43.0, .95, 46.5); X.relief(wall, o.difference(tudor(0, 42, 46.38, .84)), 0, -.38); arch_splay(X, dress, 43.0, 46.38, .84, [(-.02, .05), (.07, .05), (.13, -.02), (.16, -.12), (.26, -.24), (.26, -.4), (-.02, -.4)])
        X.relief(door, rect(-.58, 43.5, .58, 45.3), -.24, -.43); X.relief(k.gl, tudor(0, 45.3, 46.11, .58, .68), -.24, -.43); X.box(door, -.6, .6, 45.26, 45.36, -.3, -.18); X.box(k.iron, -.015, .015, 43.5, 45.26, -.3, -.22); [X.box(door, e * .3 - .2, e * .3 + .2, a, b, -.3, -.2) for e in (-1, 1) for a, b in ((43.7, 44.3), (44.42, 45.12))]
        X.box(blue, -.95, .95, G, 43.5, -.4, .32); X.box(blue, -1.1, 1.1, G, 43.3, -.3, .65); e = .004; return rect(-.95 + e, 43.0 + e, .95 - e, 46.5 - e)
    def garden_door(X):
        """The college's front door of 1872, glazed since with two lights: an arch in a square frame, its spandrels carved."""
        o = (-1.06, 43.3, 1.06, 46.67); q = rect(*o); X.relief(k.gl, rect(-.8, 43.58, .8, 46.3), -.3, -.43); X.relief(dress, q.difference(tudor(0, 42, 46.54, .96)), .03, -.4); arch_splay(X, dress, 43.3, 46.54, .96, [(-.02, .08), (.05, .08), (.1, -.03), (.14, -.05), (.24, -.2), (.24, -.4), (-.02, -.4)])
        g = [arched(e * .325, 43.58, 46.03, .235) for e in (-1, 1)]; X.relief(dress, tudor(0, 43.3, 46.32, .72).difference(unary_union(g)).difference(Polygon([(0, 46.22), (-.09, 46.08), (0, 45.94), (.09, 46.08)])), -.22, -.34); [glazing(X, h, (45.8, 44.5), -.3) for h in g]
        for e in (-1, 1): X.relief(dress, Point(e * .88, 46.48).buffer(.1, 2).difference(Point(e * .88, 46.48).buffer(.05, 2)), .09, 0)
        hood(X, 1.18, 46.82, 45.88); X.box(blue, -1.0, 1.0, G, 43.45, -.3, .3); e = .006; return rect(o[0] + e, o[1] + e, o[2] - e, o[3] - e)
    hs += [place(W, -DOOR, front_door), place(W, -GARDEN, garden_door)]; sheet(W, rect(-NORTH, G, -SOUTH, z), hs, keep=[rect(-2.7, G, .55, 54), rect(-23.6, G, -13.3, 46.6), rect(-8.8, G, -7.7, 46.5), rect(-13.4, G, -13.1, 54)])
    eaves(W, -NORTH + .4, -2.32, -23.48); eaves(W, .07, -SOUTH - .4, .4, .44); quoins(W, 1, -NORTH, 43.5, 52.8); quoins(W, -1, -SOUTH, 43.5, 52.8)
    pipe(W, -23.65, G, 53.05); pipe(W, -13.25, G, 53.05)
    for e, u0, u1 in ((-1, -2.55, -2.38), (1, .38, .13)): pipe(W, u0, G, 49.95, head=False); pipe(W, u1, 50.9, 53.05); X = W.moved(d=.09); X.relief(k.iron, Polygon([(u0 - .05, 49.9), (u0 + .05, 49.9), (u1 + .05, 50.95), (u1 - .05, 50.95)]), .05, -.05)
    # a bracket lantern over the door
    X = k.at(W, -DOOR + .05); X.box(k.iron, -.05, .05, 46.5, 47.2, -.05, .08); X.relief(k.iron, Polygon([(-.03, 47.12), (.03, 47.12), (.03, 47.18), (-.03, 47.18)]), .6, 0); p = X.P(0, 0, .55) - F.O; b, a = float(p @ F.B), float(p @ F.A); k.turned(k.iron, b, a, [(.03, 46.38), (.08, 46.46), (.12, 46.5)], 6); k.turned(k.p('#efe6cc', LIT), b, a, [(.11, 46.49), (.19, 46.88)], 6); k.turned(k.iron, b, a, [(.22, 46.87), (.2, 46.93), (.05, 47.08), (.03, 47.2)], 6)
    # the creeper on the ground floor, clipped round the windows
    green = k.c('#5d6e38'); cut = unary_union([long_short(x0 + .03, w0, w1, x1 + .03, u) for u, x0, w0, w1, x1, *_ in ss])
    W.relief(green, Polygon([(-23.45, 43.5), (-13.5, 43.5), (-13.45, 45.3), (-13.9, 46.25), (-14.5, 46.42), (-16.2, 46.48), (-18.1, 46.4), (-20.3, 46.47), (-22.6, 46.42), (-23.5, 46.3)]).difference(cut), .06, -.05); W.relief(green, Polygon([(-8.72, 43.5), (-7.8, 43.5), (-7.75, 44.6), (-7.86, 46.3), (-8.66, 46.42), (-8.6, 44.7)]), .06, -.05)

    # the great stack: it climbs the whole front, draws in over sloped offsets, and ends in four flues under one cap, two with pots
    c = 1.08; X = W.moved(u=-c); X.relief(wall, Polygon([(-1.39, G), (1.39, G), (1.39, 49.95), (1.18, 50.9), (1.18, 54.6), (-1.18, 54.6), (-1.18, 50.9), (-1.39, 49.95)]), .4, -.55); X.box(blue, -1.47, 1.47, G, 43.35, 0, .48)
    for e in (-1, 1): quoins(X.moved(d=.4), -e, e * 1.18, 51.0, 55.0); quoins(X.moved(d=.4), -e, e * 1.39, 43.5, 49.9)
    stack((75.94, c), 1.07, .41, (55.05, 55.52, 57.23, 57.72), (-.455, 0, .455), True, 54.0, (-.235, .235))
    for (b, a), hb, ha, cuts in (((84.65, 19.45), .6, .48, (-.2, .2)), ((84.6, 13.15), .42, .4, (0,)), ((84.6, 6.3), .42, .4, (0,))): stack((b, a), hb, ha, (57.15, 57.6, 59.3, TOP), cuts)
    k.turned(lead, 76.9, 18.42, [(.05, 54.5), (.05, 56.1)], 6); k.turned(lead, 76.9, 18.42, [(.17, 54.6), (.06, 55.1)], 6)

    # the bays at the foot of the south and east gables, and the three lights over each
    def bay(X, half=1.3, out=1.0, foot=2.3, top=47.55):
        L = math.hypot(foot - half, out) / 2; faces = [(X.moved(d=out), half, 3, (-.46, .46))] + [(X.moved(u=e * (half + foot) / 2, d=out / 2, turn=-e * 45), L, 1, (0,)) for e in (-1, 1)]; ring = lambda g: [(-foot - g * .4, -.1), (foot + g * .4, -.1), (foot + g * .4, 0), (half + g * .41, out + g), (-half - g * .41, out + g), (-foot - g * .4, 0)]
        X.prism(blue, ring(.1), G, 43.25); X.prism(blue, ring(.05), 43.25, 43.35); X.prism(lead, ring(-.3), 47.2, 47.62); X.prism(dress, ring(0), 43.35, 43.66)
        for Y, h, n, br in faces:
            hole = tracery(Y, n); Y.relief(dress, rect(-h, 43.64, h, 47.3).difference(hole), 0, -.33)
        X.prism(dress, ring(.05), 47.2, 47.27); X.prism(dress, ring(.17), 47.44, 47.5); X.prism(dress, ring(.24), 47.5, 47.56)                # the cornice: a roll, a hollow, and a weathered edge
        X.prism(dress, ring(0), 47.26, 47.45); grey = k.c('#8f8470')
        for Y, h, n, br in faces:
            for u in br: Z = k.at(Y, u); Z.moved(turn=90).relief(grey, Polygon([(-.05, 47.18), (.06, 47.18), (.27, 47.42), (.27, 47.54), (-.05, 47.54)]), .11, -.11)
            # the parapet: merlons under moulded copings, the gaps between them coped lower
            lo, mid, hi = 47.55, 47.93, 48.2; m = .42 if n == 3 else .17; gap = .28; spans = [(-h, -m - gap), (m + gap, h)]; Y.box(dress, -h, h, lo, mid - .06, -.28, 0)
            cope = lambda u0, u1, w: run(Y, k.c('#a59a80'), [(-.33, w), (.05, w), (.05, w + .05), (-.02, w + .12), (-.14, w + .17), (-.26, w + .12), (-.33, w + .05)], u0, u1)
            for u0, u1 in spans: Y.box(dress, u0 + (.03 if u0 == -h else 0), u1 - (.03 if u1 == h else 0), mid - .08, hi - .05, -.28, -.005); cope(u0, u1, hi - .06)
            for e in (-1, 1): cope(min(e * m, e * (m + gap)), max(e * m, e * (m + gap)), mid - .08)
            if n == 3:
                Y.box(dress, -m, m, mid - .08, hi + .07, -.28, .02); cope(-m - .03, m + .03, hi + .06); q = rect(-.36, 47.6, .36, 48.22); Y.relief(dress, q.difference(rect(-.27, 47.68, .27, 48.14)), .1, 0)
                Y.relief(k.c('#dcc79c'), Polygon([(-.19, 48.1), (-.19, 47.95), (-.15, 47.84), (-.08, 47.76), (0, 47.71), (.08, 47.76), (.15, 47.84), (.19, 47.95), (.19, 48.1)]), .12, 0)
        for e in (-1, 1): Z = X.moved(u=e * half, d=out, turn=-e * 22.5); Z.moved(turn=90).relief(grey, Polygon([(-.05, 47.18), (.06, 47.18), (.28, 47.42), (.28, 47.55), (-.05, 47.55)]), .12, -.12)
    lancets = lambda X: window(X, 3, 49.05, 51.9, 1, .215, .66, cusped)
    sheet(S, gable_end(R1, R1 - WEST, RETURN - R1, 3.45), [place(S, R1, lancets)], keep=[rect(R1 - 2.6, G, R1 + 2.6, 48.5), rect(R1 - 1, 54, R1 + 1, 56.3)]); bay(k.at(S, R1)); anchor(S, R1)
    y = 3.47; sheet(D, gable_end(R3, R3 - WING[1], WING[2] - R3, 3.7), [place(D, y, lancets)], keep=[rect(y - 2.6, G, y + 2.6, 48.5), rect(y - 1, 54, y + 1, 56.3)]); bay(k.at(D, R3)); anchor(D, R3)
    coping(S, R1, 3.45, 3.45); coping(D, R3, 3.7, 3.7); quoins(S, 1, WEST, 43.5, 52.8); quoins(S, -1, RETURN, 43.5, 52.8); quoins(D, 1, WING[1], 43.5, 52.8); quoins(D, -1, WING[2], 43.5, 52.8)

    # the wing's south side: a window like the bays', two tall lights over it; its north side, and the west range's return, are blank
    hs = [place(B, 86.0, lambda X: (tracery(X, 3), hood(X, 1.2, 47.2, 46.6))[0]), place(B, 86.0, lambda X: window(X, 2, 49.05, 51.9, 1, .215, .66, cusped))]; sheet(B, rect(RETURN - .3, G, WING[0], z), hs); eaves(B, RETURN + .1, WING[0] - .42, 82.45); quoins(B, -1, WING[0], 43.5, 52.8)
    V = F.wall(RETURN, 0, 'E'); sheet(V, rect(SOUTH, G, WING[1] + .1, z), []); eaves(V, SOUTH + .42, WING[1], SOUTH + .66); V = F.wall(0, WING[2], 'N'); sheet(V, rect(-WING[0], G, -EAST + .1, z), []); eaves(V, -WING[0] + .42, -EAST, -WING[0] + .66)

    # the east front
    sheet(E, rect(WING[2] - .1, G, NORTH, z), [place(E, a, lambda X: window(X, n, w0, w1, lab)) for a, n, w0, w1, lab in EASTFRONT], keep=[rect(x - .15, G, x + .15, 54) for x in (15.26, 18.72, 19.35, 23.0)]); eaves(E, WING[2] + .1, NORTH - .42, 7.35); quoins(E, -1, NORTH, 43.5, 52.8)
    pipe(E, 23.6, G, 53.05); pipe(E, 15.26, G, 53.05); pipe(E, 18.72, G, 49.56, r=.065, head=False); pipe(E, 19.35, G, 45.77, head=False); pipe(E, 23.0, 48.5, 53.6, lead, r=.03, head=False)

    # the two north gables over the hall: blank but for one small window by the valley's downpipe
    small = lambda X: (X.relief(k.gl, rect(-.2, 51.85, .2, 52.4), -.2, -.43), splay(X, dress, (-.3, 51.75, .3, 52.5), [(-.1, .04), (0, .04), (.11, -.12), (.11, -.36), (-.1, -.36)]), rect(-.35, 51.7, .35, 52.55))[-1]
    valley = (R1 + R2) / 2; s = (RIDGE - 53.15) / 3.45; y = RIDGE + .15; sheet(N, Polygon([(-EAST, G), (-WEST, G), (-WEST, y - s * (R1 - WEST)), (-R1, y), (-valley, y - s * (valley - R1)), (-R2, y), (-EAST, y - s * (EAST - R2))]), [place(N, -80.7, small)], keep=[rect(-90, G, -70, 47.3), rect(-81.75, G, -81.45, 54)] + [rect(x - 1, 53.9, x + 1, 56.3) for x in (-R1, -R2 + .2)])
    coping(N, -R1, valley - R1, 3.45, feet=(0, 1)); coping(N, -R2, 3.45, R2 - valley, feet=(1, 0)); anchor(N, -R1); anchor(N, -R2 + .2); quoins(N, 1, -EAST, 47.3, 52.8); quoins(N, -1, -WEST, 47.3, 52.8); pipe(N, -81.6, 46.9, 53.5)
    return k.out('Leeper')
