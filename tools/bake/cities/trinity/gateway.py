"""The Gateway Building, Trinity College, on Tin Alley (McIldowie Partners, Craig Brown and Steven McIldowie; built by Kane Constructions, 2016).

A long range of dark brick lifted over a glass ground floor; a court cut into its north side, where a wall of glass leans back under a soffit of
red boards between two tall columns, and the college's arms are drawn across the glass over the doors; a gallery, a box of projecting brick, set
on a glass room; a glass foyer with a stair, and a steel bridge from it to the Evan Burge Building; the auditorium, brick on bluestone, turned
22.5 degrees at the east end, with two floors of rooms over it; and before the auditorium, along Tin Alley, an atrium whose glass leans out over the
garden in front of a wall of folded timber, with its porch and boarded canopy round the corner.

Each face, in metres in the west range's own frame (x from its west wall, y from its south wall; the auditorium's p runs along its north wall)
  South   six windows 2.4 wide at x 0.9, 4.5, 8.1, 15.3, 18.9 and 26.0, glass canted, deep at the right; a flush one at 34.5 over another in the
          stone. Below, 23 mullions 1.19 apart from 1.65, set 1.17 back, over a bluestone plinth and four long benches that climb with the lane.
  West    two panels of projecting brick either side of a slot, y 8.4 to 13.05, open to the sky and hung with eleven fins; sixteen fins stand
          before the glass below, at the plan's uneven spacings. The corner to the north is dark glass, 1.22 by 1.25.
  North   windows at x 4.5 to 6.9 (canted) and 11.3 to 12.6 (flush); the brick ends on a slant, x 13.3 at the top and 15.1 at the foot, which is where the
          leaning glass comes through the wall: the plan and the elevation agree on it to 0.1 m. Columns at x 7.7 and 14.9 (one storey), 22.0 and
          29.3 (two and a half). The gallery stands at x 31.25 to 43.4, y 21.5 to 33.5; the foyer's glass at y 28.7, posts at x 46.8, 50.4 and 54.0.
  Auditorium, north: windows at p 0.6 to 3.7 and 7.8 to 10.9 (canted), and at the corner glass below and a loggia above. East: the porch, a small
          window, a great canted one, a carved stone in a frame, its carving not legible in any
          photograph and so left blank. South: four small windows and a corner of glass over the atrium's roof.
  Atrium  a post every 3.65 with two mullions between, glass leaning out 0.10 a metre; the porch's wall is upright. The north glass leans back 0.084.
  Roof    ribbed sheeting, a white gutter at y 15.4, three solar panels, and two enclosures of dark louvres: in the western one a bank of twelve fans, a
          black air handler, ducts and a white cabinet.

Set out on two grids only, the range's and the auditorium's 22.5 degrees from it. The leaning glass, the auditorium and the atrium are parallel; the short court wall is square to them; and one line of
the second grid, p = -5.88, carries the diagonal wall, the metal slip and the atrium's west end. A dark line, set back from its face, runs under all the brick at 45.66, and the floors' and openings'
levels are the same on every side. One charcoal metal, one bronze for linings, slip and cladding, one bluestone.

Sources
  The architects' site plan, two floor plans, cross section and north and south elevations (ArchDaily 869491, 2000 px): every position above. The plans,
    at 24 px to the metre, fit eight corners of the council's outline (structure 815053, City of Melbourne 2023 building footprints, CC BY 4.0) to
    0.1 m, but for the gallery's east and south walls, 0.5 m off in the outline, where the plan is kept. The elevations are drawn 0.75% smaller,
    and levels come from them, hung from the surveyed parapet: that puts the floor at 41.71 m, and the ground at the doors was surveyed at 41.75.
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): the parapet (56.0), the roofs of the gallery (52.0), atrium (50.3) and bridge (50.2), the
    bridge's line, the ground, and the plant and its screens, to about 0.25 m.
  Peter Clarke's photographs (ArchDaily, and Education Snapshots for the north-west corner at dusk and the insides): glass, soffits, brick, colours,
    night. Kane Constructions' project page: the bridge, the gallery's corner and the south-west at night. The college's photograph of the court
    ("Gateway"): the arms on the glass, half lost in the sun's glare and finished from the college's blazon (a chevron with three eight-pointed stars
    between three trefoils, as granted in 1964); its film "Trinity College Flyover", 26 to 34 s: the roof's sheeting, gutter, panels and plant,
    and the bronze window linings; and its aerial of the campus: the roof. Looked at and measured, never copied.

Checked by laying the model flat over both elevations, and from five of the photographers' own places: openings and posts agree to 0.1 to 0.2 m.

Seen in the finished city by day, at dusk and at night. At night the atrium, the court's soffits and the ground floor are lit, as Peter Clarke's and Kane's photographs have them;
the brick stands dark, and the glass over floors and parapets is never lit.

The bridge's posts and its landing were measured separately for the Evan Burge Building (evan_burge.py) and agree to 0.1 m; the fall of its roof and the opening it lands at are from there.

Far off the map keeps a plain solid of twelve triangles as drawn and melts a larger one, so the roofs, floors, soffits and copings are laid in four-sided pieces (`pieces`),
the plant's screens run down out of sight into the storey below, and plain blocks stand just inside the brick.

Estimated: the levels of the west slot's transoms, and that its fins run its whole height (the plans show them on both floors; no photograph looks
into it); the height of the upper window over the lane beside the atrium;  the plant in the eastern screens, as plain blocks; the heights of the benches and low walls, to 0.2 m; which projecting bricks project, at random,
three in five on the gallery and two in five on the west; the rooms behind the glass, which are plain walls, floors, a stair and the timber
lining, its boards' folds after the photographs and not one by one; and which windows are lit.
The brick is stretcher bond, 240 by 85 mm with its joint: counted on the south wall (Peter Clarke's photograph, scaled by 15.5 m of windows on the plan) and, in the college's photograph, over the 2.4 m of
brick above the court. Blue-grey to brown, with joints far paler. It is drawn as paint (painted.MIXEDBRICK), and runs behind the projecting bricks too.

Left out: the stone's courses, tables and chairs, downpipes but the atrium's, signs, planting, bicycles.
"""
import copy, math, random, shapely
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.ops import unary_union
from cities import painted
from cities.painted import GLASS, CLEAR, LIT, PAINT, DARK, linear, rgb
from cities.sydney_landmarks import wind_outward
from cities.trinity.kit import Kit, LON, LAT, AXIS
from cities.classical import Frame
import numpy as np

TOP, PLOT, MOST = 59.7, (39.6, 115.6, -121.2, -69.0), 60000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

# levels, m AHD: floor, underside of the brick, its transoms, the heads of the great openings, the parapet
FL, BR, T1, T2, T3, LV, HD, UP_ = 41.71, 45.66, 46.63, 49.59, 50.60, 52.90, 53.54, 56.0
DOOR, MID = 44.32, 45.45                                              # a door's head, and the transom over it
LEAN_N, LEAN_S = -.084, .10                                           # how far the two leaning glass walls go out for each metre up


def turned(fr, b, a, t):
    """A frame standing at (b, a) of another and turned t degrees clockwise from it."""
    g = Frame(LON, LAT, AXIS); g.O = fr.O + fr.B * b + fr.A * a; c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    g.B, g.A = fr.B * c - fr.A * s, fr.A * c + fr.B * s; g._plan = g.wall(0, 0, 'N')
    whole = g.extrude; g.extrude = lambda m, poly, z0, z1: [whole(m, q, z0, z1) for q in pieces(poly)]; return g


def pieces(poly):
    """A plan with more than four corners cut into four-sided and three-sided ones, corner to corner. The map keeps a solid of twelve triangles as it is
    at any distance and gathers a larger one on to a coarse grid (tools/bake/lod.py), which crumpled the roofs; so every plate here is laid in pieces."""
    out = []
    for g in shapely.get_parts(poly):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        g = g.simplify(.004); r = shapely.get_coordinates(shapely.minimum_rotated_rectangle(g))
        if len(g.exterior.coords) < 6 and not g.interiors or min(math.dist(r[0], r[1]), math.dist(r[1], r[2])) < .8: out.append(g); continue          # a small thing is dropped far off, not gathered
        tri = [[tuple(c) for c in shapely.get_coordinates(t)[:3]] for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g))]; edge = defaultdict(list)
        for i, t in enumerate(tri): [edge[frozenset((t[j], t[j - 1]))].append(i) for j in range(3)]
        wide = lambda c: shapely.minimum_rotated_rectangle(Polygon(c)); kept = lambda c: (lambda r: Polygon(c).area * (min(math.dist(r[0], r[1]), math.dist(r[1], r[2])) >= 4))(shapely.get_coordinates(wide(c)))          # the far level drops a piece under 4 m wide
        pairs = []
        for e, ts in edge.items():
            if len(ts) < 2: continue
            a, b = e; c, d = (next(v for v in tri[i] if v not in e) for i in ts); q = [a, c, b, d]; x = [(q[j][0] - q[j - 1][0]) * (q[(j + 1) % 4][1] - q[j][1]) - (q[j][1] - q[j - 1][1]) * (q[(j + 1) % 4][0] - q[j][0]) for j in range(4)]
            if min(x) > .01 or max(x) < -.01: pairs.append((kept(q) - sum(kept(tri[i]) for i in ts), Polygon(q).area / math.dist(a, b), ts, q))
        used = set()
        for _, _, ts, q in sorted(pairs, key=lambda v: (-v[0], -v[1])):                                                # first the pairs that save a narrow piece, then the fattest
            if not used & set(ts): used |= set(ts); out.append(Polygon(q))
        out += [Polygon(t) for i, t in enumerate(tri) if i not in used]
    return out


def face(fr, p0, p1, lean=0.0, z0=FL):
    """The wall between two points of a plan, p0 on the left of someone outside, u from p0; and its length. Given lean it goes out (or in) as it climbs."""
    (b0, a0), (b1, a1) = p0, p1; n = math.hypot(b1 - b0, a1 - a0); W = fr.wall(b0, a0, math.degrees(math.atan2((a1 - a0) / n, -(b1 - b0) / n)))
    if lean: P = type(W).P; W.P = lambda u, w, d: P(W, u, w, np.asarray(d, 'f8') + lean * (np.asarray(w, 'f8') - z0))
    return W, n


def gateway():
    k = Kit(); p = k.p; L = turned(k.F, 40.14, -117.74, 2.27); K = turned(L, 56.66, 33.84, 22.5)          # the west range's own frame, and the auditorium's
    def night(h, light, g=1.5, soft=.32):
        """k.c's colour, but lit after dark."""
        q = rgb(h); m = .3 * q[0] + .59 * q[1] + .11 * q[2]; q = tuple(v + (m - v) * soft for v in q); return p(linear(q, g), LIT) if light == LIT else p(tuple(round(v) for v in q), light)
    brick, rough, rough2, stone = night('#7e7470', getattr(painted, 'MIXEDBRICK', DARK)), k.c('#8a7464'), k.c('#6f6058'), k.c('#70757b')
    lining = k.c('#6e5f55'); metal, frame, bronze, screen, plant, roof = k.c('#4b4c50'), k.c('#35383d'), k.c('#857b73'), k.c('#332f2e'), k.c('#b4b8ba'), k.c('#6f7274')
    white, redwood, fin = night('#d8d4ca', PAINT), night('#7d5340', PAINT), k.c('#5a3d33'); board, board2, board3, ceil = night('#8a5f45', LIT, .8), night('#9a6c4d', LIT, .8), night('#7a523c', LIT, .8), night('#d8d4ca', LIT, .8)
    wood, wood2, wood3, cream, coral, floor = night('#b97a45', LIT, .8), night('#c98a50', LIT, .8), night('#a5683a', LIT, .8), night('#d9cdb4', LIT, .75), night('#c05a3c', LIT, .7), night('#8f8d8a', LIT, .6)
    pane, pale, clear, dark = p('#2a353f', GLASS), k.c('#8b97a1'), p('#5c6a72', CLEAR), p('#1f2731', DARK); blank = k.c('#3a4550')          # blank: the dark glass over a floor or a parapet, never lit

    at = lambda W, u: (lambda X: X)(shifted(W, u))
    def shifted(W, u):
        X = copy.copy(W); X.O = W.O + W.U * u
        if 'P' in W.__dict__: f, O = W.P, W.O; X.P = lambda a, w, d: f(np.asarray(a, 'f8') + u, w, d)
        return X
    def bars(W, us, z0, z1, hw=.035, d0=-.12, d1=.06, m=frame):
        for u in us: X = at(W, u); X.box(m, -hw, hw, z0, z1, d0, d1)
    def rails(W, u0, u1, zs, h=.04, d0=-.11, d1=.05, m=frame):
        for z in zs: W.box(m, u0, u1, z - h, z + h, d0, d1)
    def doors(W, u0, u1, n, z1=DOOR - .06, z0=FL, m=None):
        """Glazed doors in pale frames, n leaves across."""
        m = m or k.c('#b9bdc0'); w = (u1 - u0) / n
        for i in range(n): X = at(W, u0 + i * w); X.relief(m, rect(.02, z0 + .02, w - .02, z1).difference(rect(.13, z0 + .22, w - .13, z1 - .12)), .03, -.08); X.box(m, .13, w - .13, z0 + .98, z0 + 1.1, -.04, .015)
    def louvres(W, u0, u1, z0, z1, n=3):
        for i in range(n): z = z0 + (z1 - z0) * (i + .5) / n; W.box(metal, u0, u1, z - .05, z + .05, -.095, .03)
    def wedge(m, W, u0, u1, z0, z1, d0, d1):
        """A sill sloping up from the wall's face to canted glass that stands d0 back at u0 and d1 back at u1."""
        v = np.array([W.P(u, z, d) for u, d in ((u0, d0), (u1, d1)) for z, d in ((z0, 0.), (z0, d), (z1, d))], 'f8'); m.add(v, wind_outward(v, np.array([[0, 1, 2], [3, 5, 4], [0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2], [2, 5, 3], [2, 3, 0]])))
    def framed(X, w, z0, z1, back):
        """An opening's metal lining, four boards."""
        for u0, u1, lo, hi in ((0, .05, z0, z1), (w - .05, w, z0, z1), (.05, w - .05, z0, z0 + .05), (.05, w - .05, z1 - .05, z1)): X.box(lining, u0, u1, lo, hi, back, .025)
    def canted(W, u0, u1, z0, z1, d0, d1, mull=None, trans=(T3, T2), sill=.36):
        """Glass set askew in a deep opening: d0 back at its left, d1 back at its right, with a metal lining and a sloping sill."""
        X = at(W, u0); w = u1 - u0; D = max(d0, d1) + .12; g = lambda u: -(d0 + (d1 - d0) * u / w); slab = lambda m, a, b, lo, hi, o, i: X.prism(m, [(a, g(a) + o), (b, g(b) + o), (b, g(b) - i), (a, g(a) - i)], lo, hi)
        framed(X, w, z0, z1, -D)
        slab(pane, .05, w - .05, z0 + sill, z1 - .05, 0, .06)
        for t in (trans if trans else ()): slab(frame, .05, w - .05, t - .035, t + .035, .05, 0)
        for c in ([] if mull is None else [mull * w]): slab(frame, c - .035, c + .035, z0 + sill, z1 - .05, .05, 0)
        if sill: wedge(lining, X, .05, w - .05, z0 + .05, z0 + sill, -d0 - .01 if d0 > .02 else -.02, -d1 - .01 if d1 > .02 else -.02)
    def plain(W, u0, u1, z0, z1, d=.16, trans=(), m=pane):
        X = at(W, u0); w = u1 - u0; framed(X, w, z0, z1, -d - .1); X.box(m, .05, w - .05, z0 + .05, z1 - .05, -d - .06, -d); rails(X, .05, w - .05, trans, .035, -d, -d + .05)
    def wall(W, n, z0, z1, holes, m, back=-.8, u0=0.0):
        """A wall built as plain boxes round its openings: piers the full height, and a piece over and under each opening. One sheet with holes in it is gathered
        into shards at middle distance (tools/bake/lod.py); a box of twelve triangles is kept whole."""
        z1 += .07 * (z1 == HD)          # it laps the top storey, or their edges part by a hair
        cols = defaultdict(list)
        for h in holes: a, lo, b, hi = h.bounds; cols[max(a, u0), min(b, n)].append((max(lo, z0), hi))
        u = u0
        for (a, b), hs in sorted(cols.items()):
            if a > u + .01: W.box(m, u, a, z0, z1, back, 0)
            z = z0
            for lo, hi in sorted(hs):
                if lo > z + .01: W.box(m, a, b, z, lo, back, 0)
                z = hi
            if z1 > z + .01 and z < HD: W.box(m, a, b, z, z1, back, 0)
            u = b
        if n > u + .01: W.box(m, u, n, z0, z1, back, 0)
    def projecting(W, u0, u1, z0, z1, share, seed):
        """Brick laid with headers and stretchers standing out of it at random, as one cell of 0.25 by 0.17 m for each that does."""
        r = random.Random(seed); cu, cw = .25, 11 / 64; nu, nw = int((u1 - u0) / cu), int((z1 - z0) / cw)
        for j in range(nw):
            i = r.randrange(2)
            while i < nu:
                if r.random() < share: n = min(nu - i, r.choice((1, 1, 1, 1, 2))); u, z = u0 + i * cu, z0 + j * cw; W.box(r.choice((rough, rough, rough2)), u + .01, u + n * cu - .01, z, z + cw - .03, -.02, r.choice((.045, .065, .095))); i += n
                i += 1

    # ---- plans, metres in the west range's frame: x from its west wall, y from its south wall
    slot = rect(-1, 8.4, 1.5, 13.05); nw = rect(-1, 20.95, 1.22, 23); q = lambda b, a: tuple(float((K.O + K.B * b + K.A * a - L.O) @ v) for v in (L.B, L.A)); AP, AQ = 18.88, 21.85          # q: a point of the auditorium's frame in the range's
    PW = -5.88; corner, foot = q(PW, -28.32), q(PW, -26.68)          # one line of that grid, p = -5.88, carries the diagonal wall, the metal slip and the atrium's west end; it meets the range's east wall at `corner`
    hall_ = Polygon([q(0, 0), q(AP, 0), q(AP, -AQ), q(0, -AQ)]); lean = lambda z: -LEAN_N * (z - FL)
    N0 = (30.99, 15.71); g0, g1 = ((N0[0] + .3827 * d, N0[1] + .9239 * d) for d in (4.72, 6.3)); nl = lambda u, z: (N0[0] - .9239 * u - .3827 * lean(z), N0[1] + .3827 * u - .9239 * lean(z))          # the north glass wall's line at a level
    uf = lambda z, y: (y - N0[1] + .9239 * lean(z)) / .3827                                                                     # and where it meets a wall that runs along y
    top = Polygon([(0, 0), (40.39, 0), corner, q(PW, -AQ), q(0, -AQ), q(0, -5.35), (42.7, 28.9), (42.7, 22.2), (0, 22.2)]); atr = Polygon([N0, nl(0, HD), (28.9, 10.6), corner, foot, q(PW, -AQ), q(0, -AQ), q(0, -5.4), (43.2, 28.6), (43.2, 21.6), g1, g0])
    se = Polygon([q(AP - 2.45, -AQ - 1), q(AP + 1, -AQ - 1), q(AP + 1, -AQ + 1.15), q(AP - 2.45, -AQ + 1.15)]); crown = unary_union([top, hall_]).buffer(.01, join_style='mitre').buffer(-.01, join_style='mitre'); cut = unary_union([slot, nw, se]); body = crown.difference(cut)

    # ---- the top storey's brick, parapet, coping and roof
    L.extrude(brick, body, HD, 55.72); inner = crown.difference(unary_union([slot])).buffer(-.32, join_style='mitre'); L.extrude(brick, body.difference(inner), 55.71, 55.98); ring_ = crown.difference(slot); L.extrude(metal, ring_.buffer(.05, join_style='mitre').difference(ring_.buffer(-.38, join_style='mitre')), 55.97, 56.09); L.extrude(roof, inner.buffer(-.03, join_style='mitre'), 55.7, 55.78)
    room2 = Polygon([(0, 0), (40.39, 0), corner, (28.9, 10.6), nl(0, HD), nl(uf(HD, 22.0), HD), (12, 22.2), (0, 22.2)]); L.extrude(brick, room2.buffer(-.8, join_style='mitre').difference(slot.buffer(.05, join_style='mitre')), BR, HD + .01); L.extrude(brick, hall_.buffer(-.8, join_style='mitre'), BR, HD + .01)

    # plain blocks just inside the brick, never seen near to: far off, where the narrow pieces over and under the windows are dropped, they stand in for them
    for fr, q4, z0, z1 in ((L, (1.56, 40.3, .06, 22.14), HD, 55.7), (K, (.06, AP - .06, .06 - AQ, -.06), HD, 55.7), (L, (1.6, 40.3, .06, 10), BR + .05, 46.55), (L, (1.6, 12.6, 13.1, 22.14), BR + .05, 46.55), (K, (.06, AP - .06, .06 - AQ, -.06), BR + .05, 46.55)): fr.block(brick, q4, z0, z1)

    # ---- the west range: north wall, cut on a slant where the glass comes through it
    edge = [(13.34, HD), (15.08, BR)]; W, n = face(L, (15.08, 22.2), (0, 22.2)); e = 15.08
    holes = [rect(e - 12.64, 46.92, e - 11.31, HD), rect(e - 6.9, 46.92, e - 4.5, HD)]; W.relief(brick, Polygon([(0, BR), (e - 12.64, BR), (e - 12.64, HD + .07), (e - 13.34 - .016, HD + .07)]), 0, -.8); wall(W, e - 1.22, BR, HD, holes, brick, u0=e - 12.64)
    W.relief(metal, Polygon([(0, BR), (.14, BR), (e - 13.34 + .14, HD), (e - 13.34, HD)]), .05, -.9); plain(W, e - 12.64, e - 11.31, 46.92, HD, .14, (T3, T2)); canted(W, e - 6.9, e - 4.5, 46.92, HD, .66, .14, .34)
    # south wall: six deep windows unevenly spaced, a flush one on the stair's landing
    W, n = face(L, (0, 0), (40.39, 0)); six = [(.89, 3.28), (4.5, 6.91), (8.07, 10.5), (15.28, 17.7), (18.9, 21.3), (26.03, 28.48)]; st = (34.54, 36.43); wall(W, n, BR, HD, [rect(a, 46.92, b, HD) for a, b in six] + [rect(st[0], 46.63, st[1], HD)], brick)
    for a, b in six: canted(W, a, b, 46.92, HD, .12, .62, .64, (T3, 49.82, 49.56))
    plain(W, *st, 46.63, HD, .14, (T3, 49.82, 49.56))
    W, n = face(L, (40.39, 0), corner); wall(W, n, BR, HD, [rect(3.71, 46.92, 5.26, HD)], brick); plain(W, 3.71, 5.26, 46.92, HD, .14, (T3, T2))                                    # east, over the lane of trees
    for y0, y1, s in ((20.95, 13.05, 1), (8.4, 0, 2)):                                                                                                                              # west: blank, and rough
        W, n = face(L, (0, y0), (0, y1)); W.box(brick, 0, n, BR, 55.72, -.8, 0); projecting(W, .02, n - .02, BR + .02, 55.9, .42, s)
    for y in (13.05, 8.4): L.block(metal, (.03, 1.5, y - .03, y + .03), FL, 55.97)
    W, n = face(L, (1.45, 13.02), (1.45, 8.43)); W.box(pane, 0, n, FL - .1, 55.5, -.1, 0); W.box(metal, 0, n, 55.5, 55.98, -.2, .02); bars(W, (.1, 1.16, 2.3, 3.43, n - .1), FL, 55.5); rails(W, 0, n, (BR, T1, T2, T3, HD)); [W.box(blank, 0, n, a, b, -.02, .03) for a, b in ((BR, T1), (T2, T3))]
    for y in (12.65, 12.49, 12.28, 11.9, 11.49, 11.28, 10.9, 10.72, 10.32, 9.7, 8.92): L.block(fin, (.33, .6, y - .035, y + .035), 41.5, 55.4)
    for y in (19.2, 18.6, 18.4, 17.24, 16.82, 16.03, 15.45, 14.86, 14.65, 6.57, 5.36, 4.97, 4.57, 4.15, 3.2, 2.57): L.block(fin, (.02, .28, y - .04, y + .04), 41.45, BR - .02)
    def glasscorner(fr, x0, x1, y0, y1, z0, z1, zs, vs=(), rooms=()):
        """A corner of dark glass standing where the brick stops, with its joints."""
        cut = sorted({z0, z1, *[z for r_ in rooms for z in r_]}); [fr.block(pane if (lo, hi) in rooms else blank, (x0, x1, y0, y1), lo, hi) for lo, hi in zip(cut, cut[1:])]
        for z in zs: fr.block(frame, (x0, x1, y0, y1), z - .025, z + .025, .02)
        for x, y in vs: fr.block(frame, (x - .025, x + .025, y - .025, y + .025), z0, z1)
    glasscorner(L, 0, 1.22, 20.95, 22.2, BR, 55.98, (BR + .03, T1, T2, T3, HD, 54.62), ((0, 22.2), (1.22, 22.2), (0, 20.95)), ((T1, T2), (T3, HD)))

    joint = k.c('#968d86')                                                     # the brick's movement joints: upright lines on the columns and on the jambs of the windows
    for X, n_, runs in ((face(L, (42.7, 22.2), (0, 22.2))[0], 42.7, ((36.5, HD, 0), (29.25, HD, 0), (22.02, HD, 0), (16.4, HD, 0), (11.31, HD, 46.92), (6.9, HD, 46.92))), (face(K, (AP, -AQ), (AP, 0))[0], AQ, ((17.6, 50.25, 0), (14.1, 53.27, 0), (9.55, 53.27, 0), (5.44, 53.27, 46.92)))):
        for x, hi, lo in runs: [at(X, n_ - x).box(joint, -.02, .02, z0, z1, -.05, .012) for z0, z1 in [(hi + .03, 55.96)] + ([(BR + .02, lo - .03)] if lo else [])]
    L.extrude(stone, LineString([(-.15, 20.2), (-.15, 24.3), (8.6, 24.3)]).buffer(.15, cap_style='flat', join_style='mitre'), 40.2, 41.72); L.block(k.c('#6a5a48'), (0, 8.6, 22.3, 24.16), 41.0, 41.62)          # the planter at the corner

    # ---- the ground floor under it: glass set back beneath a pale soffit, on a bluestone plinth
    def shadow(fr, poly): fr.extrude(metal, poly.buffer(-.03, join_style='mitre').difference(poly.buffer(-.13, join_style='mitre')), BR - .17, BR + .01)          # a dark edge under the brick, set back from its face, the same all round
    under = Polygon([(0, 0), (40.39, 0), corner, (28.9, 10.6), N0, nl(uf(BR, 22.1), BR), (0, 22.2)]).difference(slot); L.extrude(ceil, under.buffer(-.12, join_style='mitre'), BR - .14, BR - .015); shadow(L, under)
    L.extrude(floor, Polygon([(1.5, 1.25), (29, 1.25), (29, 11), N0, nl(uf(FL, 19.47), FL), (.3, 19.47), (.3, 13.1), (1.5, 13.1)]), FL - .2, FL)
    for box4, m in (((7.35, 11.3, 13.05, 19.3), cream), ((1.6, 7.35, 13.05, 13.2), cream), ((1.6, 14.95, 8.25, 8.4), cream), ((7.5, 7.65, 1.5, 8.25), cream), ((14.8, 14.95, 1.5, 8.25), coral), ((22, 22.15, 1.5, 10.7), cream), ((22.15, 28.9, 10.6, 10.75), cream)): L.block(m, box4, FL, BR - .14)
    for x, y in ((14.65, 13.3), (22, 13.3), (22, 18.1), (7.4, 8.5), (14.65, 8.5)): L.block(white, (x - .14, x + .14, y - .14, y + .14), FL, BR - .14)
    L.block(stone, (.25, 29.05, .95, 1.5), 39.9, 41.57); L.block(stone, (.25, 1.6, 1.4, 20), 39.9, 41.57)
    for x0, x1, z in ((.25, 7.2, 40.62), (7.2, 14.4, 40.82), (14.4, 21.55, 41.02), (21.55, 29.0, 41.2)): L.block(stone, (x0 + .01, x1 - .01, .2, .97), 39.9, z)
    W, n = face(L, (.3, 1.17), (28.0, 1.17)); W.box(clear, 0, n, 41.38, BR - .14, -.06, -.02); bars(W, [.05] + [1.35 + 1.19 * i for i in range(23)], 41.57, BR - .14); rails(W, 0, n, (41.63, 45.28)); W.box(frame, 0, n, 45.3, BR - .14, -.05, .03); W.box(white, 0, n, 42.72, 42.78, -.1, -.065)
    L.extrude(metal, Polygon([(28.0, 1.2), (28.95, .25), (29.1, .25), (29.1, 1.4), (28.0, 1.4)]), 41.0, BR - .1)
    base = Polygon([(29.0, .23), (40.13, .23), (40.13, 9.3), (29.0, 10.8)]); gaps = [rect(st[0], -1, st[1], .6), rect(39.8, 3.8, 41, 5.3), rect(39.8, 7.7, 41, 8.95)]; L.extrude(stone, base.difference(unary_union(gaps)), 39.9, BR - .13); L.extrude(stone, base.intersection(unary_union(gaps)), 39.9, FL)
    for (p0, p1) in (((st[0], .23), (st[1], .23)), ((40.13, 3.8), (40.13, 5.3)), ((40.13, 7.7), (40.13, 8.95))): W, n = face(L, p0, p1); plain(W, 0, n, FL, BR - .14, .12, () if p0[1] < 1 else (44.42,))
    W, n = face(L, (21.1, 19.47), (.35, 19.47)); W.box(clear, 0, n, 41.42, BR - .14, -.06, -.02); x = lambda r: 21.1 - (r - 3.9) / 24; us = [x(r) for r in (17, 38.5, 66.5, 94.5, 123.5, 152.5, 180.5, 190, 216.5, 241.5, 268.5, 277.5, 304.5, 331.5, 357, 414.5, 443, 471, 497)]; bars(W, us, FL, BR - .14)
    rails(W, 0, n, (FL + .05, BR - .17)); W.box(white, 0, n, 42.72, 42.78, -.1, -.065); doors(W, x(414.5), x(357), 2); doors(W, x(443), x(414.5), 1); rails(W, x(443), x(357), (DOOR,), .05); W.box(metal, x(277.5), x(268.5), FL, BR - .14, -.1, .07); W.box(metal, x(190), x(180.5), FL, BR - .14, -.1, .07); rails(W, x(268.5), x(190), (DOOR, 44.55), .05)
    W, n = face(L, (.3, 19.47), (.3, 13.1)); W.box(clear, 0, n, 41.38, BR - .14, -.06, -.02); bars(W, [.05 + 1.25 * i for i in range(6)], 41.57, BR - .14); L.block(metal, (.28, .55, 15.6, 15.95), 41.57, BR - .14); W, n = face(L, (.3, 8.35), (.3, 1.2)); W.box(clear, 0, n, 41.38, BR - .14, -.06, -.02); bars(W, [.05 + 1.17 * i for i in range(7)], 41.57, BR - .14)
    L.extrude(k.c('#a8a59f'), Polygon([(.3, 19.5), (21.0, 19.5), (14.36, 22.25), (.3, 22.25)]), 41.4, 41.76)          # the paved terrace
    def column(x, z1, m=redwood):
        """A steel column between two plates, its sides cased in timber."""
        for y in (22.07, 21.53): L.block(bronze, (x - .17, x + .17, y - .07, y + .07), FL - .3, z1)
        L.block(m, (x - .145, x + .145, 21.58, 22.02), FL - .3, z1)
    for x, z in ((7.68, BR - .13), (14.9, BR - .13), (22.02, HD - .1), (29.25, HD - .1)): column(x, z)
    L.block(metal, (.1, .42, 21.5, 22.1), FL - .3, BR - .13)

    # ---- the court's two glass walls: the long one leans back, the short one stands between it and the gallery
    W, n = face(L, N0, (N0[0] - .9239 * 20, N0[1] + .3827 * 20), LEAN_N); a0, a1, b0, b1 = uf(FL, 19.47), uf(BR, 19.47), uf(BR, 22.1), uf(HD, 22.1); mul = [1.85 + 1.3 * i for i in range(-1, 13)]
    W.relief(clear, Polygon([(0, 41.5), (a0 - .03, 41.5), (a1, BR), (0, BR)]), -.02, -.06); W.relief(pane, Polygon([(0, BR), (b0, BR), (b1, HD), (0, HD)]), -.02, -.08)
    for lo, hi in ((BR, T1), (T2, T3)): W.relief(blank, Polygon([(0, lo), (uf(lo, 22.1), lo), (uf(hi, 22.1), hi), (0, hi)]), .01, -.04)
    for z in (FL + .05, BR, T1, T2, T3, HD - .17): W.box(frame, 0, (a0 if z < BR else uf(z, 22.1)), z - .045, z + .045, -.12, .05)
    for i, u in enumerate(mul):
        h = (i - 1) % 3 == 0; z0 = FL if u < a0 else BR if u < b0 else BR + (u - b0) / (b1 - b0) * (HD - BR)
        if u < .1: continue
        X = at(W, u); X.box(metal if h else frame, *((-.1, .1) if h else (-.035, .035)), z0, HD, -.14, .13 if h else .06)
    W.relief(metal, Polygon([(a0 - .12, FL), (a0 + .04, FL), (a1 + .04, BR), (a1 - .12, BR)]), .08, -.12)
    W, n = face(L, g0, N0); W.relief(clear, Polygon([(0, FL), (n, FL), (n + lean(HD), HD), (0, HD)]), -.02, -.06); W.relief(metal, Polygon([(n - .12, FL), (n + .1, FL), (n + .1 + lean(HD), HD), (n - .12 + lean(HD), HD)]), .1, -.12)
    for z in (MID, T1, T2, T3, LV, HD - .17, DOOR): W.box(frame, 0, n + lean(z), z - .045, z + .045, -.12, .05)
    bars(W, (.04, 1.15, 2.3, 3.45), FL, HD); louvres(W, 0, n + .95, LV, HD); doors(W, 1.15, 3.45, 2)
    for (x0, y0, x1, y1) in ((*g1, *g0),): L.extrude(lining, LineString([(x0, y0), (x1, y1)]).buffer(.13, cap_style='flat'), FL - .2, HD)
    soffit = Polygon([(13.36, 22.15), (33.7, 22.15), g1, g0, nl(0, HD), nl(uf(HD, 22.1), HD)]); r = random.Random(7); L.extrude(board, soffit, HD - .06, HD + .005)          # its boards run out to the court, in three shades
    for i in range(46): x0 = 13.4 + .45 * i; L.extrude(r.choice((board, board2, board3)), soffit.buffer(-.03).intersection(rect(x0 + .01, 10, x0 + .44, 23)), HD - .11, HD - .05)
    # the college's arms across the glass over the doors: a shield in two rules, a chevron set with three stars between three trefoils
    X = at(W, 2.3); half = [(1.85, 49.4), (1.85, 46.9), (1.74, 46.25), (1.45, 45.6), (.95, 45.0), (.45, 44.65), (0, 44.47)]; sh = Polygon(half + [(-u, z) for u, z in half[-2::-1]]); inn = sh.buffer(-.3, join_style='mitre')
    for o in (0, .13): r_ = sh.buffer(-o, join_style='mitre'); X.relief(white, r_.difference(r_.buffer(-.055, join_style='mitre')), .016, -.018)
    def star(u, z, r): return Polygon([(u + (r if i % 2 == 0 else .5 * r) * math.sin(i * math.pi / 8), z + (r if i % 2 == 0 else .5 * r) * math.cos(i * math.pi / 8)) for i in range(16)])
    chev = LineString([(-1.9, 45.96), (0, 47.8), (1.9, 45.96)]).buffer(.34, cap_style='flat', join_style='mitre').intersection(inn)
    X.relief(white, chev.difference(unary_union([star(0, 47.8, .25), star(.9, 46.93, .25), star(-.9, 46.93, .25)])), .016, -.018)
    for u, z in ((-1.0, 48.55), (1.0, 48.55), (0, 46.05)): X.relief(white, unary_union([Polygon([(u + a + .18 * math.cos(t * math.pi / 4 + .39), z + c + .18 * math.sin(t * math.pi / 4 + .39)) for t in range(8)]) for a, c in ((0, .2), (-.18, -.04), (.18, -.04))] + [Polygon([(u - .03, z), (u - .11, z - .4), (u + .11, z - .4), (u + .03, z)])]).buffer(0).simplify(.002), .016, -.018)

    # ---- the gallery: a box of projecting brick over a glass room set in from it
    gx0, gx1, gy0, gy1, GT = 31.25, 43.4, 21.53, 33.5, 52.06; G = Polygon([(gx0, gy0), (43.0, gy0), (43.0, 28.7), (gx1, 28.7), (gx1, gy1), (gx0, gy1)]); gc = rect(gx0 - 1, 32.3, 32.46, 34); L.extrude(brick, G.difference(gc), BR, GT - .05); L.extrude(ceil, G.buffer(-.13, join_style='mitre').difference(rect(43.1, 28, 45, 34)), BR - .14, BR - .015); shadow(L, G)
    L.extrude(metal, G.buffer(.06, join_style='mitre').intersection(rect(0, 0, 42.66, 40).union(rect(43.1, 28.95, 50, 40))).difference(G.buffer(-.3, join_style='mitre')), GT - .06, GT + .07); L.extrude(roof, G.buffer(-.28, join_style='mitre'), GT - .1, GT)
    W, n = face(L, (gx1, gy1), (32.46, gy1)); projecting(W, .02, n - .02, BR + .08, GT - .1, .6, 3); W, n = face(L, (gx0, 32.3), (gx0, gy0)); projecting(W, .02, n - .02, BR + .08, GT - .1, .6, 4)
    glasscorner(L, gx0, 32.46, 32.3, gy1, BR, GT - .05, (BR + .04, T1, T3 + .04), ((gx0, gy1), (32.46, gy1), (gx0, 32.3)), ((T1, T3 + .04),))
    lx0, lx1, ly = 32.29, 43.23, 32.26; L.block(floor, (lx0, 43, 21.6, ly), FL - .25, FL); L.block(stone, (lx0 - .02, lx1 + .02, 21.55, ly + .02), 40.9, FL - .02)
    for p0, p1, xs in (((lx1, ly), (lx0, ly), [lx1 - v for v in (43.18, 42.55, 41.4, 40.2, 38.95, 37.7, 36.6, 35.4, 34.2, 33.0, 32.34)]), ((lx0, ly), (lx0, 21.55), [ly - v for v in (32.2, 31.55, 30.34, 29.12, 27.9, 26.7, 25.5, 24.3, 23.08, 21.7)]), ((lx1, 28.9), (lx1, ly), [v - 28.9 for v in (29.3, 30.5, 31.7)])):
        W, n = face(L, p0, p1); W.box(clear, 0, n, 41.42, BR - .12, -.06, -.02); bars(W, xs, FL, BR - .12); rails(W, 0, n, (FL + .05, BR - .16)); W.box(white, 0, n, 42.72, 42.78, -.1, -.065)
    L.block(cream, (37.63, 37.79, 21.7, 32.15), FL, BR - .12); L.block(cream, (32.3, 42.9, 21.55, 21.75), FL, BR - .12); L.block(cream, (42.6, 42.95, 21.75, 28.6), FL, BR - .12); L.block(coral, (35.0, 36.9, 21.75, 21.8), FL, 44.4)
    for x, y in ((32.95, 31.85), (42.85, 31.85), (32.95, 26.3)): L.block(bronze, (x - .12, x + .12, y - .12, y + .12), FL, BR - .12)
    W, n = face(L, (42.66, 22.05), (33.4, 22.05)); W.box(pane, 1.0, 6.2, GT + .05, HD, -.1, 0); W.box(bronze, 6.2, n, GT, HD, -.1, .02); bars(W, (1.0, 2.55, 3.95, 5.1, 6.2), GT, HD, .05); W.box(metal, 0, 1.0, GT, HD, -.1, .04); rails(W, 1, 6.2, (HD - .08,), .07)                  # the strip between the gallery's roof and the range over it

    L.block(brick, (42.7, 43.05, 21.8, 28.85), GT - .05, HD + .01)

    # ---- the north foyer, glass from ground to soffit
    fx0, fx1, fy = 43.4, 54.55, 28.7; W, n = face(L, (fx1, fy), (fx0, fy)); u = lambda x: fx1 - x; W.box(clear, 0, n, FL + .04, HD, -.06, -.02); bars(W, [u(x) for x in (44.6, 45.65, 48.06, 49.2, 51.55, 52.75)], FL, HD); rails(W, 0, n, (DOOR, MID, T1, T2, T3, LV, HD - .05, FL + .06), .045); louvres(W, 0, n, LV, HD); louvres(W, 0, u(50.42), DOOR, MID)
    for lo, hi in ((MID + .05, T1 - .05), (T2 + .05, T3 - .05)): W.box(blank, 0, n, lo, hi, -.095, .02)
    for x in (43.5, 46.83, 50.42, 54.0): X = at(W, u(x)); X.box(metal, -.15, .15, FL - .3, HD, -.25, .15)
    doors(W, u(49.35), u(47.65), 2); doors(W, u(53.05), u(51.25), 2); doors(W, u(53.05), u(51.25), 2, 48.95, T1 + .08); louvres(W, u(46.7), u(43.5), FL + .1, FL + .65)
    # what stands behind the glass: floors with their wells, white walls, and the stair against the gallery
    wells = unary_union([Polygon([(30.6, 14.9), (32.9, 20.2), (38.2, 17.9), (36.2, 13.1)]), Polygon([(38.2, 12.3), (40.1, 17), (48.6, 13.5), (50, 5), (39, 5)]), Polygon([(43.0, 27), (50.3, 27), (50.3, 25), (47, 17), (43.0, 18.5)])]); 
    for z in (T1, T3):
        L.extrude(cream, atr.buffer(-.22, join_style='mitre').difference(wells), z - .42, z); L.extrude(frame, atr.buffer(-.22, join_style='mitre').intersection(wells.buffer(.07, join_style='mitre').difference(wells.buffer(.02, join_style='mitre'))), z + 1.0, z + 1.06)
        for g_ in wells.geoms:
            e = g_.exterior; [L.block(frame, (b_ - .012, b_ + .012, a_ - .012, a_ + .012), z, z + 1.0) for b_, a_ in ((e.interpolate(i * .4).x, e.interpolate(i * .4).y) for i in range(int(e.length / .4))) if atr.buffer(-.3).contains(Point(b_, a_))]
    for line in ([(28.95, 10.75), (39.7, 10.3)], [(28.95, 10.75), (30.45, 14.5)], [(43.15, 18.6), (43.15, 28.5)], [(34.1, 21.5), (43, 21.5)], [q(-.12, -AQ + .1), q(-.12, -5.6)]): L.extrude(cream, LineString(line).buffer(.1, cap_style='flat'), FL, HD - .02)
    for z0 in (FL, T1):
        W, n = face(L, (44.6, 19.6), (44.6, 26.4)); h = (T1 - FL if z0 == FL else T3 - T1); W.relief(wood2, Polygon([(0, z0 + h), (0, z0 + h - .3), (2.9, z0 + h * .55 - .3), (3.8, z0 + h * .55 - .3), (6.7, z0 - .05), (6.8, z0 + .1), (3.8, z0 + h * .55), (2.9, z0 + h * .55)]), 0, -1.4); W.relief(frame, Polygon([(0, z0 + h + 1), (2.9, z0 + h * .55 + 1), (3.8, z0 + h * .55 + 1), (6.7, z0 + 1), (6.7, z0 + .94), (3.8, z0 + h * .55 + .94), (2.9, z0 + h * .55 + .94), (0, z0 + h + .94)]), .03, -.03)

    # ---- the auditorium: brick on a bluestone base, turned 22.5 degrees
    stonebase = rect(.23, -AQ + .23, AP - .23, -.23).difference(rect(-1, -3.3, .7, -1.9)); K.extrude(stone, stonebase, 40.9, BR + .01); K.block(pane, (.5, .9, -3.3, -1.9), FL, 44.75); K.block(metal, (.35, .9, -3.3, -1.9), 44.75, BR); shadow(K, rect(0, -AQ, AP, 0))
    AH = 53.27; W, n = face(K, (AP, 0), (0, 0)); nh = [(AP - 10.87, AP - 7.82), (AP - 3.71, AP - .61)]; ce = AP - 16.54; lo, hi = (46.92, 49.27), (T3, AH)
    wall(W, n, BR, HD, [rect(a, 46.92, b, AH) for a, b in nh] + [rect(-1, s_[0], ce, s_[1]) for s_ in (lo, hi)], brick)
    for a, b in nh: canted(W, a, b, 46.92, AH, .14, .7, .42, (T3, 49.27))
    W, n = face(K, (AP, -AQ), (AP, 0)); wall(W, n, BR, HD, [rect(AQ - 9.55, 46.92, AQ - 5.44, AH), rect(AQ - 14.1, T3 - .3, AQ - 12.75, AH)] + [rect(AQ - 1.42, s_[0], AQ + 1, s_[1]) for s_ in (lo, hi)], brick, u0=1.15)
    canted(W, AQ - 9.55, AQ - 5.44, 46.92, AH, .14, .72, .45, (T3, T2)); plain(W, AQ - 14.1, AQ - 12.75, T3 - .3, AH, .3)
    X = at(W, AQ - 2.1); X.relief(k.c('#cfc8b8'), rect(-.4, 51.95, .4, 53.12).difference(rect(-.28, 52.07, .28, 53.0)), .05, -.02); X.box(k.c('#a89f8d'), -.28, .28, 52.07, 53.0, -.02, .02)
    # the north-east corner: glass set in below, an open loggia above
    i = .3; K.extrude(pane, rect(16.5, -1.45, AP - i, -i), lo[0] + .3, lo[1]); K.extrude(metal, rect(16.5, -1.45, AP - .02, -.02), lo[0] - .02, lo[0] + .04); K.extrude(metal, rect(16.5, -1.45, AP - i + .02, -i + .02), lo[0], lo[0] + .32); K.extrude(pane, rect(16.5, -1.45, AP - .75, -.75), hi[0], hi[1])
    K.extrude(pane, rect(16.5, -1.45, AP - .08, -.08).difference(rect(16.4, -1.5, AP - .14, -.14)), hi[0], 51.78); K.block(frame, (AP - i - .03, AP - i + .03, -i - .03, -i + .03), lo[0], lo[1]); K.block(frame, (17.5, 17.56, -i - .04, -i + .03), lo[0], lo[1]); [K.block(metal, (16.5, AP - .02, -1.44, -.02), z, z + .05) for z in (lo[1] - .05, hi[1] - .05, hi[0] - .02)]
    W, n = face(K, (0, -AQ), (AP, -AQ)); small = [(2.6, 3.36), (4.44, 5.2), (8.55, 9.31), (13.05, 13.85)]; wall(W, AP - 2.45, BR, HD, [rect(a, 50.35, b, 53.03) for a, b in small], brick)
    for a, b in small: plain(W, a, b, 50.35, 53.03, .28)
    W, n = face(K, (0, 0), (0, -5.5)); W.box(brick, 0, n, BR, 55.97, -.8, .03); W, n = face(K, (0, -5.4), (0, -AQ)); wall(W, n, BR, HD, [], brick)          # where it is out of doors it is one piece to the coping
    K.extrude(pale, rect(AP - 2.45, -AQ, AP, -AQ + 1.15), 49.5, 55.98)
    for z in (T3, 53.27, 54.62): K.block(frame, (AP - 2.45, AP, -AQ, -AQ + 1.15), z - .025, z + .025, .02)
    for b, a in ((AP, -AQ), (AP - 2.45, -AQ), (AP - 1.2, -AQ), (AP, -AQ + 1.15)): K.block(frame, (b - .03, b + .03, a - .03, a + .03), 50.2, 55.98)
    # over the atrium's roof, between the two: glass under the brick, and the slip of metal where the range ends
    W, n = face(L, q(PW, -AQ), q(0, -AQ)); W.box(pane, 0, n, 50.18, HD - .02, -.06, -.02); bars(W, [.05 + 1.15 * i for i in range(6)], 50.2, HD, .04); rails(W, 0, n, (T3, LV), .04); louvres(W, 0, n, LV, HD); doors(W, n - .95, n - .05, 1, LV - .1, T3)
    K.block(lining, (PW - .35, PW, -29.0, -26.68), 41.0, HD); W, n = face(L, foot, q(PW, -AQ)); W.box(pane, 0, n, 50.18, HD - .02, -.06, -.02); bars(W, (.05, 1.3, 2.6, n - .05), 50.2, HD)

    # ---- the atrium along Tin Alley: a glass wall that leans out over the garden, before a wall of folded timber
    p0, p1, af, ae = -5.88, 21.2, -26.68, -14.82; AT = 49.82; out = LEAN_S * (AT - FL); W, n = face(K, (p0, af), (p1, af), LEAN_S); heavy = [2.27 + 3.65 * i for i in range(7)]; zs = (42.33, 44.42, 47.08)
    W.box(clear, 0, n, FL + .04, 49.55, -.06, -.02); W.box(metal, 0, n, 49.5, AT, -.14, .05); rails(W, 0, n, (FL + .06,) + zs, .05, -.16, .05); W.box(frame, 0, n, 42.0, 42.05, -.1, .0)
    for u in [.08] + heavy: X = at(W, u); X.box(metal, -.09, .09, FL, AT, -.3, .1)
    bars(W, [u + d for u in [-1.38] + heavy for d in (1.25, 2.45) if .2 < u + d < n - .5 and not (u > 24 and d > 2)], FL, 49.6); W.box(metal, heavy[5], n, 45.3, 45.75, -.16, .07)                                                                     # the floor of the porch
    for u in heavy[1:]: X = at(W, u + .22); X.box(metal, -.03, .03, FL + .4, AT, .09, .15)
    for w0, w1 in ((-.05, .16),): X = at(W, n); X.box(metal, -.22, .05, FL, AT, -.24, .1)
    K.block(stone, (p0 + .1, p1 + .1, af - .12, af + .35), 40.7, FL)
    W, n = face(K, (p1, af), (p1, ae)); W.relief(clear, Polygon([(0, FL), (n, FL), (n, 49.55), (-out, 49.55)]), -.02, -.06); es = (3.65 + 1.22, 8.45, n - .08)
    W.relief(metal, Polygon([(0, FL), (.2, FL), (.2 - out, AT), (-out, AT)]), .1, -.15); W.relief(metal, Polygon([(.1 - out, 49.4), (n, 49.4), (n, AT), (-out, AT)]), .05, -.14); [X.box(metal, -.1, .1, FL, AT, -.2, .1) for X in (at(W, u) for u in es)]
    bars(W, (1.26, 2.45, 3.65, 6.06, 7.25, 9.6, 10.75), FL, 49.6); rails(W, es[0], n, (42.33, 42.05, 44.35), .05); [W.box(frame, -LEAN_S * (z - FL) + .1, n, z - .05, z + .05, -.14, .05) for z in (44.3, 45.45, 47.08)]; W.box(metal, 0, es[0], 44.06, 44.32, -.12, .07); doors(W, 1.26, 3.65, 2, 44.0); W.box(metal, -.3, n, 45.47, 45.78, -.12, .07)
    W, n = face(K, (p1, ae), (AP, ae)); W.box(clear, 0, n, FL + .04, 49.55, -.06, -.02); bars(W, (.08, 1.15, n - .05), FL, AT, .06); rails(W, 0, n, (FL + .05, 42.33, 44.35, 45.5, 47.08, 49.6), .05)
    rf = Polygon([*[q(b, a) for b, a in ((p0, af - out - .3), (p1 + .4, af - out - .3), (p1 + .4, ae + .35), (AP, ae + .35), (AP, -AQ), (PW, -AQ))]]); rim = rf.buffer(-.2, join_style='mitre'); L.extrude(metal, rf.difference(rim), AT, 50.2); L.extrude(metal, rf.buffer(-.18, join_style='mitre'), AT + .03, 50.06); L.extrude(roof, rim, 50.05, 50.12)          # one plain fascia all round
    ins = Polygon([*[q(b, a) for b, a in ((p0 + .1, af + .1), (p1 - .1, af + .1), (p1 - .1, ae - .1), (AP, ae - .1), (AP, -AQ), (PW, -AQ))]]); L.extrude(floor, unary_union([atr.buffer(-.1, join_style='mitre'), Polygon([q(*c) for c in ((p0 + .1, af + .38), (p1 - .1, af + .38), (p1 - .1, ae - .05), (AP, ae - .05), (AP, -AQ + .5), (p0 + .1, -AQ + .5))])]).buffer(-.01, join_style='mitre'), FL - .2, FL); L.extrude(wood, Polygon([q(b, a) for b, a in ((-.4, af - out + .2), (p1 - .15, af - out + .2), (p1 - .15, ae - .15), (AP + .1, ae - .15), (AP + .1, -AQ), (-.4, -AQ))]), 49.6, 49.75); L.extrude(cream, Polygon([q(p0 + .05, af + .1), q(p0 + .05, af - out + .3), q(-.4, af - out + .3), q(-.4, -AQ), q(PW + .05, -AQ)]), 49.6, 49.75)
    shade = night('#59381f', LIT, .8)
    def folded(W, n, seed, rows=(FL - .05, 44.45, 47.05, 49.6)):
        """The timber lining: three courses of tall triangles, folded in and out along their diagonals."""
        m = round(n / .86); cu = n / m; v, f = [], []; g = lambda i, j: .34 + (i not in (0, m)) * .16 * (1 if (i + 2 * j) % 4 == 0 else -1 if (i + 2 * j) % 4 == 2 else 0)
        for j, z in enumerate(rows): v += [W.P(i * cu, z, g(i, j)) for i in range(m + 1)]
        v = np.array(v, 'f8').reshape(-1, 3); ix = lambda i, j: j * (m + 1) + i; W.box(shade, 0, n, rows[0], rows[-1], 0, .15)          # the dark behind the boards' joints
        for j in range(len(rows) - 1):
            for i in range(m): a, b, c, d = ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1); f += [[a, b, c], [a, c, d]] if (i // 2 + i + j) % 2 else [[a, b, d], [b, c, d]]
        r = random.Random(seed)
        for tri in f:                                    # a board on each fold, a dark joint between it and the next
            q_ = v[tri]; c = q_.mean(0); e = np.cross(q_[1] - q_[0], q_[2] - q_[0]); e /= np.linalg.norm(e); q_ = c + (q_ - c) * .955; r.choice((wood, wood, wood2, wood3)).add(np.vstack([q_ + e * .035, q_ - e * .015]), np.array([[0, 1, 2], [3, 5, 4], [0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2], [2, 5, 3], [2, 3, 0]]))
    W, n = face(K, (-.44, -AQ), (AP + .34, -AQ)); folded(W, n, 1); [W.box(dark, c - .36, c + .36, FL + .02, 44.1, .3, .56) for c in (2.6, 5.15, 9.45, 12.0)]; [W.relief(cream, Polygon([(c, 47.3), (c + .75, 47.3), (c + .1, 49.3), (c, 49.3)]), .55, .3) for c in (2.2, 8.2, 13.6)]
    W, n = face(K, (AP, -AQ - .34), (AP, ae - .2)); folded(W, n, 2); W, n = face(K, (-.1, -16.5), (-.1, -AQ - .34)); folded(W, n, 3)
    K.extrude(metal, rect(p1 - .05, af - .3, 23.75, -15.1), 45.62, 45.74); K.extrude(metal, rect(p1, af - .3, 23.75, -15.1).difference(rect(p1 - .1, af - .1, 23.55, -15.3)), 45.44, 45.63); K.extrude(board, rect(p1 + .06, af - .11, 23.56, -15.29), 45.52, 45.62); [K.block(frame, (p1 + .08, 23.54, y - .015, y + .015), 45.49, 45.53) for y in (-26.5 + .45 * j for j in range(25))]                                                     # the porch's canopy, boarded beneath
    L.extrude(stone, LineString([(66.2, .8), (68.0, .1), (71.67, .1)]).buffer(.17, cap_style='flat', join_style='mitre'), 40.6, 42.08); L.extrude(stone, rect(72.9, 20.5, 74.2, 20.85).union(rect(73.9, 17.5, 74.2, 20.85)), 41.5, 42.5)

    # the atrium's ceiling in folded boards, its benches, and the reception desk past its west end
    r = random.Random(5); y0, y1 = af - out + .25, -AQ - .35; ym = (y0 + y1) / 2
    for i in range(12):
        x0, x1 = -.35 + i * 1.79, -.35 + (i + 1) * 1.79
        for t3 in (((x0, y0), (x1, y0), (x1 if i % 2 else x0, ym)), ((x0, y0) if i % 2 else (x1, y0), (x0, ym), (x1, ym)), ((x0, ym), (x1, ym), (x0 if i % 2 else x1, y1)), ((x0, ym) if not i % 2 else (x1, ym), (x0, y1), (x1, y1))): K.extrude(r.choice((wood, wood2, wood3)), Polygon(t3).buffer(-.012, join_style='mitre'), 49.56, 49.61)
    for u in (4.6, 8.3, 11.9, 15.6): K.block(coral, (p0 + u - 1.0, p0 + u + 1.0, af + .75, af + 1.4), FL + .36, FL + .46); K.block(frame, (p0 + u - .9, p0 + u + .9, af + .85, af + 1.3), FL, FL + .36)
    L.extrude(wood, Polygon([(37.75, 18.0), (38.4, 17.0), (41.95, 15.9), (42.6, 16.8), (43.0, 18.6), (42.4, 18.7), (41.7, 16.7), (38.5, 17.8)]), FL, FL + 1.1)

    # ---- lamps: downlights under every overhang, and one on each column
    lamp = p('#ffe9c4', LIT)
    for x, y, z in [(x, 20.85, BR - .16) for x in (2.2, 5.0, 9.3, 12.2, 17.0)] + [(x, .62, BR - .16) for x in (1.6, 4.9, 8.2, 11.5, 14.8, 18.1, 21.4, 24.7, 27.4)] + [(x, 32.9, BR - .16) for x in (33.5, 36.4, 39.3, 42.2)] + [(31.75, y, BR - .16) for y in (31.0, 28.3, 25.6, 22.9)] + [(x, y, HD - .125) for x, y in ((31.5, 21), (31.0, 18.6), (28.2, 21), (27.6, 18.6), (24.6, 21), (24, 19.4), (20.8, 21.2), (17.6, 21.5))] + [(52.25, 31 + 3.2 * i, 46.07) for i in range(6)]: L.extrude(lamp, Polygon([(x + .07 * math.cos(t * math.pi / 3), y + .07 * math.sin(t * math.pi / 3)) for t in range(6)]), z, z + .04)
    for x in (7.68, 14.9, 22.02, 29.25): L.block(frame, (x - .07, x + .07, 22.13, 22.25), 43.75, 44.05)

    # ---- the plant behind its screens on the roof
    ROOT = 54.1          # the screens and the larger plant run down into the storey under them, out of sight: over four metres tall, they are kept far off
    for fr, ring, z1 in ((L, [(20.3, 1.1), (37.3, 1.1), (37.3, 14.4), (20.3, 14.4)], 58.2), (K, [(-.9, -18.7), (12.8, -18.7), (12.8, -6.2), (3.0, -6.2), (3.0, -9.8), (-.9, -9.8)], 58.15)):
        r = Polygon(ring); fr.extrude(screen, r.difference(r.buffer(-.14, join_style='mitre')), ROOT, z1); fr.extrude(metal, r.buffer(.04, join_style='mitre').difference(r.buffer(-.18, join_style='mitre')), z1, z1 + .07); [fr.extrude(metal, r.buffer(.045, join_style='mitre').difference(r.buffer(-.02, join_style='mitre')), z, z + .1) for z in (56.2 + .25 * i for i in range(8))]; fr.extrude(roof, r.buffer(-.1, join_style='mitre'), 55.75, 56.35)
    # the west one: a bank of twelve fans over its coils, the black air handler, ducts, a white cabinet, pipes
    white2, black, duct = k.c('#dfe2e2'), k.c('#26282b'), k.c('#9da2a5')
    L.block(k.c('#77706a'), (25.0, 27.0, 2.6, 11.8), 57.55, 58.75); L.block(frame, (25.1, 26.9, 2.7, 11.7), 56.35, 56.6)
    for i in range(6):
        y = 3.37 + 1.53 * i
        for x in (25.5, 26.5): L.plan(black, [(x + .4 * math.cos(t * math.pi / 4), y + .4 * math.sin(t * math.pi / 4)) for t in range(8)], 58.7, 58.9)
        for x, sg in ((25.0, -1), (27.0, 1)): W = L.wall(x, y, 90 * sg); W.relief(k.c('#8d867f'), Polygon([(-.7, 57.56), (.7, 57.56), (.1, 56.45), (-.1, 56.45)]), .02, -.9)
    L.block(black, (30.7, 34.3, 7.57, 11.63), ROOT, 59.6); L.block(metal, (30.6, 34.4, 7.5, 11.7), 59.58, 59.7); [L.block(frame, (30.82 + .55 * i, 30.87 + .55 * i, 7.55, 11.65), 56.5, 59.5) for i in range(7)]
    L.block(duct, (30.6, 36.7, 2.87, 6.93), ROOT, 58.4); L.block(duct, (28.2, 31.0, 8.6, 10.2), 56.9, 58.0); L.block(duct, (32.6, 36.4, 12.2, 13.7), 56.4, 57.6); L.block(duct, (27.9, 32.4, 12.4, 13.6), 56.4, 57.3)
    L.block(white2, (21.3, 24.0, 1.6, 2.5), 56.35, 57.95); L.block(k.c('#c8643a'), (24.1, 24.7, 1.6, 2.3), 56.6, 57.8)
    for x in (22.4, 29.4, 31.2): L.block(white2, (x, x + .22, 12.9, 13.1), 56.3, 57.35); L.block(white2, (x + 1.1, x + 1.32, 12.9, 13.1), 56.3, 57.35); L.block(white2, (x, x + 1.32, 12.9, 13.1), 57.2, 57.42)
    L.plan(black, [(34.0, 15.8), (36.7, 15.8), (36.7, 18.7), (34.0, 18.7)], 55.75, 57.35, .84)
    for q4, z0, z1, m in (((4.9, 8.0, -18.0, -13.7), ROOT, 58.45, duct), ((7.0, 11.4, -12.6, -9.4), ROOT, 58.5, white2), ((-.4, 2.0, -17.6, -13.4), 54.0, 58.05, white2), ((3.6, 9.4, -8.3, -6.7), 56.35, 57.8, duct), ((8.3, 9.5, -12.0, -10.4), 58.45, 58.62, k.c('#c8643a')), ((7.4, 10.6, -20.6, -19.3), 55.75, 56.5, plant)): K.block(m, q4, z0, z1)
    # the sheeting's ribs, the white gutter down the middle with the mounts beside it, and the solar panels
    screens = unary_union([Polygon([(20.3, 1.1), (37.3, 1.1), (37.3, 14.4), (20.3, 14.4)]), Polygon([q(*c) for c in ((-.9, -18.7), (12.8, -18.7), (12.8, -6.2), (3.0, -6.2), (3.0, -9.8), (-.9, -9.8))])]).buffer(.2)
    deck = inner.buffer(-.15).difference(unary_union([screens, rect(13.6, 15.1, 41, 15.75), rect(0, 15.1, 15.2, 23), rect(33.8, 15.6, 36.9, 18.9)])); rib = k.c('#5c5f61')
    for x in [.6 + .7 * i for i in range(61)]: L.extrude(rib, LineString([(x, -1), (x, 23)]).buffer(.035, cap_style='flat').intersection(deck), 55.77, 55.82)
    for b_ in [.5 + .7 * i for i in range(27)]: L.extrude(rib, Polygon([q(b_ - .035, -AQ), q(b_ + .035, -AQ), q(b_ + .035, 0), q(b_ - .035, 0)]).intersection(deck).difference(top.buffer(.3)), 55.77, 55.82)
    L.extrude(rib, G.buffer(-.5).intersection(unary_union([rect(x, 20, x + .07, 34) for x in (31.6 + .7 * i for i in range(17))])), GT - .02, GT + .03)
    L.block(white2, (44.6, 45.4, 22.9, 24.6), 55.76, 56.6); L.block(duct, (45.6, 46.4, 22.9, 24.6), 55.76, 56.5)
    L.block(white2, (15.2, 37.0, 15.2, 15.65), 55.76, 55.84)
    for x in (17.0, 20.1, 23.2, 26.3, 29.4, 32.5): L.block(white2, (x, x + 1.0, 15.75, 15.95), 56.1, 56.18); [L.block(white2, (x + e, x + e + .06, 15.8, 15.9), 55.76, 56.12) for e in (.05, .89)]
    for i in range(3): W = L.wall(18.3 + 1.1 * i, 17.1, 90); W.relief(k.c('#3d4a60'), Polygon([(-.95, 56.55), (.95, 55.95), (.95, 56.02), (-.95, 56.62)]), 1.04, 0); W.relief(white2, Polygon([(-.9, 55.77), (-.85, 55.77), (-.85, 56.5), (-.9, 56.52)]), .9, .1)

    # ---- the steel bridge to the Evan Burge Building
    x0, x1, y0, y1 = 50.66, 53.85, 28.75, 50.1; L.block(metal, (x0, x1, y0, y1), 46.2, T1 - .02); L.block(white, (x0 + .15, x1 - .15, y0 + .1, y1 - .15), 46.08, 46.22); L.block(floor, (x0 + .1, x1 - .1, y0, y1 - .1), T1 - .03, T1)
    W = L.wall(0, y1 + .15, 'N'); W.relief(metal, Polygon([(-x1 - .15, 50.06), (-x0 + .15, 49.79), (-x0 + .15, 50.0), (-x1 - .15, 50.27)]), 0, y0 - y1); W.relief(white, Polygon([(-x1 + .1, 49.95), (-x0 - .1, 49.72), (-x0 - .1, 49.84), (-x1 + .1, 50.1)]), -.2, y0 - y1 + .1)          # its roof falls to the west
    k.F.block(metal, (95.7, 96.38, -79.0, -69.75), 50.03, 50.24); k.F.block(metal, (95.7, 96.38, -79.0, -69.75), 46.2, 46.58)          # out to the Evan Burge Building's wall, whose last opening it lands at
    for y in [29.65 + 5.1 * i for i in range(5)]: [L.block(metal, (x - .09, x + .09, y - .09, y + .09), 41.0, 49.86) for x in (x0 - .05, x1 + .05)]
    for x, e in ((x0 + .03, y1), (x1 - .03, 39.9)): L.block(clear, (x - .02, x + .02, y0 + .2, e), T1 + .08, 47.62); L.block(frame, (x - .03, x + .03, y0 + .2, e), 47.62, 47.68); [L.block(frame, (x - .03, x + .03, y - .03, y + .03), T1, 47.65) for y in [29.65 + 1.275 * i for i in range(17)] if y < e]
    L.block(clear, (x0 + .05, x1, y1 - .06, y1 - .02), T1 + .08, 47.62); L.block(frame, (x0, x1, y1 - .07, y1 - .01), 47.62, 47.68)
    return k.out('Gateway Building')
