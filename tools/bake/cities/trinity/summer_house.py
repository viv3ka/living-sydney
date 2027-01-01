"""The Summer House, Trinity College (built by the two Wynnes, father and son, in the 1920s; no architect is named): one stone room under a tiled gable in the garden east of Leeper,
built as a pavilion beside the Warden's tennis court.

Its walls are large rough-hewn stones, no two alike, brought to courses in pale mortar, with the biggest at the corners and in the piers. The north side, to the old court, has black glazed doors four panes high; the south side, to the
lawn, a leaded window at each end of a deep stone breast with a sloping head; the east end a wide opening with glazed leaves under a smooth lintel.
The roof is of terracotta tiles, orange, brown and lichened, eight courses a side, greenest at the east of its south slope. It stands in a
low garden wall: a tall pier against each end of the room, three more to the east, and to the west two and then a turn north to a last one.

Measured from:
- City of Melbourne's 2023 building footprints, structure 901430 (CC BY 4.0): the roof's outline, 5.7 by 4.9 m.
- Its 3D Point Cloud 2018 (CC BY 4.0), of which trees leave about sixty points on the roof: the ridge at 47.4 m AHD, both slopes near 29 degrees, the
  south and east walls' faces, the ground (43.4 south to 43.8 north).
- OpenStreetMap (way 45544632) agrees on the east and south sides but, traced from above, stops 1.4 m short at the west, where a tree covers the
  roof, and was not followed. Its path comes to the north side, at the doors.
- The college's aerial, about-campus.png, which shows the doors on the north side.
- The college's Summerhouse.jpg (trinity.unimelb.edu.au/getmedia/0529249e-438d-4b94-9a33-e70c16915596): the north side. Leeper's east front and
  the valley of its roof are at the right of it, so it looks south, and the doors are on the north.
- Hayball's Farran Hall page, photographs by Thurston Empson, 2020s: Screen_01, the south side (its windows, breast, rail and the piers to the east),
  and Screen_16, the north-west corner (the west end is stone to the roof, the soffits are pale, and daylight comes through from the east end).
- Trinity College Collections on Flickr: "The Summerhouse", MM 008388, 1928-1929 (52716908630), the east end and the breast's depth; "View north
  towards the Summerhouse and the Warden's tenniscourts" (52716964818), the three piers to the east.
The cameras of the first of the college's pictures, of Hayball's and of both old ones were solved from the surveyed roof, and everything else read through them. They
agree within about 0.05 m on the walls, the piers by the room and the doors and windows, and 0.15 m on the breast, the east opening and the
farther piers. Levels are good to about 0.1 m.
The college's page on its buildings gives the date, "mid-1920s", and the first use. James Grant's history of the college (1972, page 181, found by the history session) gives the
builders, the Wynnes, and the stone: "acquired somehow or other from Newman College and St Paul's Cathedral", which is why no two blocks match. Sydney Wynne was employed
from March 1920, so it is no older than that.

Estimated: that the east end keeps its opening of 1928 (daylight through the room suggests it; no later photograph shows it) and that its leaves
are now black; the west end below its gable, blank because nothing shows an opening; the turn of the wall at the west, from one photograph, to about 0.3 m, with
its last pier, which no later photograph shows; how far the walls go into the ground. The map's ground lies 0.5 m
under the cloud's here (43.14 against 43.62 on the north lawn, 42.95 against 43.45 on the south), so the walls are faced down to it, and the brick path that meets the doors is drawn as a landing and two steps. The tiles' colours are laid by chance.

The stones (summer_house_stones.py) are the real ones wherever a photograph shows them: 463, traced by eye, each in its own colour. That is the north side above the
plants, the piers' and garden wall's north faces, most of the south side above its hedge, and the corner by the east end. Elsewhere (the west end, the gable, below
the plants, the backs of the piers and wall) they are patches of those same stones borrowed and mirrored, large corner blocks, and rubble invented to fill
what is left. How far each stands out of the wall is estimated everywhere. At night the glass is lit as other windows are. Left out: the plants, lights and air conditioner.

The roof's tiles are drawn flat and in line, which is Viveka's choice (2 January 2027) over the two rolls and broken bond that two photographs of 1970 show (Flickr
49421625843, 49421626003); both roofs are in this file, the other on the version of 1928. Tiles and stones take
nearly all the triangles, more than a room this size would otherwise be given: Viveka asked for the stones' own shapes, "larger, smaller, irregular and natural".
"""
import random
import numpy as np
from shapely.geometry import MultiPoint, Point, Polygon, box as rect
from shapely.affinity import scale, translate
from shapely.ops import nearest_points, unary_union
from shapely import voronoi_polygons
from cities.painted import CLEAR, ROUGH
from cities.melbourne_forum import snap, loft
from cities.sydney_landmarks import wind_outward
from cities.trinity.kit import Kit
from cities.trinity.summer_house_stones import COLOURS, ORIGIN, STONES

TOP, PLOT, MOST = 47.45, (94.6, 113.3, 13.0, 22.0), 44000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

B0, B1, A0, A1 = 99.95, 104.6, 13.95, 17.85                       # the walls' faces
V0, V1, RA, EAVE, RIDGE, REACH = 99.42, 105.08, 15.93, 46.05, 47.36, 2.45          # the roof: its verges, ridge, eaves' level and how far they stand from the ridge
OPEN = 155, 60                                                   # how far the east leaves stood open in 1928, in degrees, south and north
FOOT, HEAD, LOW = 42.6, 45.47, 44.27                              # below the ground; the piers' tops; the garden wall's top
_P = lambda face, mid: [(face, -mid, False), ('', 0, False), (face, mid, True), ('', 0, False)]          # a traced face in front and, mirrored, behind; the ends are not seen
USED = [int(t.split()[0]) for f in STONES.values() for t in f.split(';')]                # the traced stones' colours, each as often as it was met
PIERS = [(112.5, 17.34, 0, .2, .31, _P('P2', -97.19)), (109.83, 17.34, 0, .2, .31, _P('WS', -99.64)), (107.43, 17.34, 0, .2, .31, _P('P0', -107.38)), (97.2, 17.34, 0, .2, .31, _P('P2', -97.19)),
         (95.555, 19.115, 30, .2, .285, _P('P3', .19)), (95.334, 21.27, 80, .205, .255, [('P4e', -.055, False), ('P4n', .105, True), ('P4e', .055, True), ('P4n', .105, False)])]          # the free-standing piers: their middles, which way each is turned, half its thickness and width, and the stones on its four sides


def summer_house(): return room()


def room(year=2025, flat=False):
    """The room and its garden wall in one of the years photographs show them: 1928, 1970, 2009 or 2025 (trinity/summer_house_past.py has what each rests on).
    The walls, their stones, the openings and the roof's shape are the same in all. flat: 1928 with its roof in flat courses."""
    old, s70 = year == 1928, year == 1970
    k = Kit(); F = k.F; rnd = random.Random(1925)
    wall, mortar = k.c('#aaa08b'), k.c('#b3ab9d'); stones = [rough(k, h, .05) for h in COLOURS]          # wall is the mortar that shows between the stones
    brown, russet, orange, moss = k.c('#66504b'), k.c('#84574a'), k.c('#a66046'), k.c('#787760'); black, soffit, white = k.iron, k.c('#a9aca3'), k.c('#c9c8c2')

    joinery = k.c('#6f6353') if old else k.c('#d5d2c8') if s70 else black; cream = k.c('#d8cfb6') if old or s70 else k.c('#9a8970'); gut = k.c('#5f5a50') if old else k.c('#b9b6ac') if s70 else black

    def hewn(W, c, m=None, out=1.0):
        """One rough stone in the convex outline c, swelling from its edge in the mortar to a broken face 1 to 6 cm out of the wall, a large one furthest: any more, and on a shaded side
        every edge catches the sun."""
        if c.buffer(-.026, join_style='mitre').is_empty: return                                 # a sliver, which the bake's grid would close up
        c = c.simplify(.022); q = np.array(c.exterior.coords[:-1]); q = q[np.hypot(*(q - np.roll(q, 1, 0)).T) > .035]          # nor a corner cut so small that it would
        if len(q) < 3 or Polygon(q).buffer(-.022, join_style='mitre').is_empty: return
        mid = q.mean(0); big = min(1, c.area / .09); j = rnd.uniform; d = (.02 + .024 * big) * out; face = []
        for p in q: v = mid - p; l = float(np.hypot(*v)) + 1e-6; face.append(p + v / l * min(j(.01, .026), j(.1, .2) * l))
        loft(stones[rnd.choice(USED)] if m is None else stones[m] if isinstance(m, int) else m, [[W.P(x, y, -.004) for x, y in q], [W.P(x, y, d + j(-.011, .014) * out * (1 - .3 * big)) for x, y in face]])

    def natural(r, fine=1.0):
        """Outlines filling r, for stones no photograph gave, in the way of those it did: a few large ones thrown in first, smaller and smaller ones in what room is left,
        each with the ground nearer to it than to its neighbours, wider than it is high, its corners knocked off."""
        if r.area < .008: return []
        x0, y0, x1, y1 = r.bounds; at = []; got = []; S = 1.9                                           # widths are drawn S times less, to come out long
        for size, tries in ((.155, .5), (.105, 2), (.068, 6)):
            size *= fine
            for _ in range(int(tries * r.area / size ** 2) + 3):
                x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
                if all(((x - u) / S) ** 2 + (y - v) ** 2 > (size + z) ** 2 * .72 for u, v, z in at): at.append((x, y, size))
        cells = [r] if len(at) < 2 else [scale(c, S, 1, origin=(0, 0)) for c in voronoi_polygons(MultiPoint([(x / S, y) for x, y, _ in at]), extend_to=scale(rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1), 1 / S, 1, origin=(0, 0))).geoms]
        for c in cells:
            for p in getattr(c.intersection(r), 'geoms', [c.intersection(r)]):
                if p.geom_type != 'Polygon' or p.area < .011: continue
                h = p.convex_hull
                if h.area > 1.25 * p.area: p = p.buffer(-.025, join_style='mitre'); p = max(getattr(p, 'geoms', [p]), key=lambda g: g.area); h = p.convex_hull if not p.is_empty else p
                if h.is_empty or h.area < .007: continue
                bx = h.bounds; tall = bx[3] - bx[1]; h = h.intersection(rect(bx[0], bx[1] + tall * rnd.uniform(.02, .1), bx[2], bx[3] - tall * rnd.uniform(.02, .1)))          # lying flat on its bed
                q = list(h.simplify(.018).exterior.coords)[:-1]; n = len(q); ring = []
                for i, v in enumerate(q):                                                      # knock off a corner here and there
                    v = np.array(v); a, b = np.array(q[i - 1]) - v, np.array(q[(i + 1) % n]) - v
                    if n < 7 and rnd.random() < .45: k_ = rnd.uniform(.14, .3); ring += [v + a * k_, v + b * k_]
                    else: ring.append(v)
                c_ = Polygon(ring).convex_hull.buffer(-.006, join_style='mitre')
                if c_.geom_type == 'Polygon' and c_.area > .005: got.append(c_)
        return got

    def outlines(name, grow=1.0):
        """A traced face's stones, as (colour, outline)."""
        ou, oz = ORIGIN[name]
        for t in STONES[name].replace('\n', '').split(';'): m, *q = t.split(); yield int(m), Polygon([(ou + float(x) / 100 * grow, oz + float(y) / 100 * grow) for x, y in (p.split(',') for p in q)])
    def seen(traced):
        """The stones of traced faces, given as (name, how far to move it along, whether to mirror it first), where they belong on a wall."""
        return [(m, translate(scale(q, -1, 1, origin=(0, 0)) if flip else q, du)) for name, du, flip in traced for m, q in outlines(name)]

    def bond(W, u, w0, w1, left=(), right=(), most=(.5, .5)):
        """The corner at W's right-hand end u: single blocks through both faces, long on one and short on the other by turns. Those traced on either face
        (`left` is W's own, `right` the other's, whose left-hand end, at v, the corner is) keep their height, length and colour. most: how long a block may be on each face.
        Returns what it takes of each face, as rectangles measured back from the corner."""
        got = []
        for side, (ps, end) in enumerate(((left, u), right or ((), 0))):
            for m, q in ps:
                x0, y0, x1, y1 = q.bounds; gap, l = (end - x1, end - x0) if side == 0 else (x0 - end, x1 - end)
                if abs(gap) < .05 and y1 - y0 > .08 and y0 > w0 - .05 and y1 < w1 + .05: got.append([max(w0, y0), min(w1, y1), side, l, m])
        keep = []
        for g in sorted(got, key=lambda g: g[0] - g[1]):
            if all(g[1] < h[0] + .03 or g[0] > h[1] - .03 for h in keep): keep.append(g)
        keep.sort(); rows, z, turn = [], w0, 0
        for g in keep + [[w1, w1, None, 0, None]]:
            n = max(1, round((g[0] - z) / rnd.uniform(.23, .31))) if g[0] - z > .1 else 0
            if not n and rows: rows[-1][1] = g[0]
            elif not n: g[0] = z
            cuts = [z] + sorted(z + (g[0] - z) * (i + rnd.uniform(-.14, .14)) / n for i in range(1, n)) + [g[0]]
            for lo, hi in zip(cuts, cuts[1:]) if n else (): rows.append([lo, hi, turn, rnd.uniform(.32, .46), None]); turn = 1 - turn
            if g[2] is not None: rows.append(g); turn = 1 - g[2] if g[3] > .27 else g[2]
            z = g[1]
        takes = ([], [])
        for lo, hi, side, l, m in rows:
            ls = [0, 0]; ls[side] = l; ls[1 - side] = rnd.uniform(.17, .24) if l > .27 else rnd.uniform(.3, .42); ls = [min(x, y) for x, y in zip(ls, most)]; j = lambda v: rnd.uniform(-v, v); p = (.034 + j(.008), .034 + j(.008)); g = .005
            def ring(w, inset): return [W.P(u + x, w + j(.01) * (inset > 0) * .5, y) for x, y in ((-ls[0] + g, -.1), (-ls[0] + g, p[1] - inset + j(.01)), (p[0] - inset + j(.012), p[1] - inset + j(.012)), (p[0] - inset + j(.01), -ls[1] + g), (-.1, -ls[1] + g), (-.1, -.1))][1:4]          # its two faces; the rest is cut off straight inside the wall, where nobody sees it
            loft(stones[m] if m is not None else stones[rnd.choice(USED)], [ring(lo + g, .02), ring(lo + g + .016, 0), ring(hi - g - .016, 0), ring(hi - g, .02)])
            for i in (0, 1): takes[i].append((ls[i], lo, hi))
        return takes
    def back(take, u, right): return [rect(u - l, lo, u, hi) if right else rect(u, lo, u + l, hi) for l, lo, hi in take]

    def masonry(W, r, traced=(), corners=(), fine=1.0, out=1.0, quilt=0):
        """The stonework of r on W: round the corner blocks already laid (`corners`, their outlines on this face), the stones traced from photographs, then `quilt`, patches of
        traced stones borrowed from other faces, and rubble in what is left; then every stone is let grow until a centimetre of mortar parts it from the next."""
        r = r if isinstance(r, Polygon) else rect(*r); fixed = [q for q in corners if q.intersection(r).area > .001]; laid = []; x0, y0, x1, y1 = r.bounds
        def put(q, m, least=0.0):
            whole = q.area; q = q.intersection(r)
            if q.geom_type != 'Polygon' or q.area < max(.0055 if least else .002, least * whole) or any(q.intersection(l).area > .12 * q.area for l in fixed + [l for l, _ in laid]): return
            laid.append((q, m))
        for m, q in seen(traced):
            for l in fixed:                                                                    # a stone beside a corner block gives way to it
                if q.geom_type == 'Polygon' and q.intersects(l): q = q.difference(l.buffer(.006, join_style='mitre')); q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area) if not q.is_empty else q
            if q.geom_type == 'Polygon' and q.area > .004: put(q.convex_hull, m)
        if quilt:
            z, i = y1, rnd.randrange(4)
            while z > y0 + .1:
                x, low = x0 - rnd.uniform(0, .5), 9
                while x < x1:
                    name = ('N1', 'N2', 'BR', 'N2')[i % 4]; i += 1; ps = list(outlines(name, quilt)); u0, w0, u1, w1 = unary_union([q for _, q in ps]).bounds; flip = rnd.random() < .5
                    for m, q in ps: put(translate(scale(q, -1, 1, origin=((u0 + u1) / 2, 0)) if flip else q, x - u0, z - w1), m, .93)
                    x += u1 - u0 + .01; low = min(low, w1 - w0)
                z -= low
        full = [q.buffer(.012, join_style='mitre') for q in fixed + [q for q, _ in laid]]; left = (r.difference(unary_union(full)) if full else r).buffer(-.022, join_style='mitre').buffer(.022, join_style='mitre')
        for p in getattr(left, 'geoms', [left]):
            if p.geom_type == 'Polygon': laid += [(q, None) for q in natural(p, fine)]
        every = fixed + [q for q, _ in laid]
        for i, (q, m) in enumerate(laid):
            big = q.buffer(.06, join_style='mitre', mitre_limit=2).intersection(r); i += len(fixed)
            for k, o in enumerate(every):
                if k == i or q.distance(o) > .12: continue
                a, b = (np.array(p.coords[0]) for p in nearest_points(q, o))                    # the line half way between two stones parts them
                if np.hypot(*(b - a)) < 1e-3: a, b = np.array(q.centroid.coords[0]), np.array(o.centroid.coords[0]); c = np.array(nearest_points(q, o)[0].coords[0]); n = b - a
                else: c, n = (b if k < len(fixed) else (a + b) / 2), b - a
                n = n / (np.hypot(*n) + 1e-9); n = n * np.where(np.abs(n) < np.abs(n).max(), .3, 1); n = n / (np.hypot(*n) + 1e-9)          # joints lie near level or upright, as stones are laid
                t = np.array([-n[1], n[0]]); c = c - n * .005; big = big.intersection(Polygon([c + t * 2, c - t * 2, c - t * 2 - n * 3, c + t * 2 - n * 3]))
            if big.geom_type == 'Polygon' and big.area > .002: hewn(W, big, m, out)

    # ---- the room: four walls carried up into two gables, with the door's opening cut out of the north one
    t = .35; under = lambda a: RIDGE - .16 - (RIDGE - EAVE) / REACH * abs(a - RA); D0, D1, SILL, LINTEL = 101.49, 103.09, 43.8, 45.95
    O0, O1, OS, OH = 14.67 - RA, 17.12 - RA, 44.3, 45.76                                       # the east end's opening
    E_, W_, N_, S_ = F.wall(B1, RA, 'E'), F.wall(B0, RA, 'W'), F.wall(0, A1, 'N'), F.wall(0, A0, 'S'); aN, aS = A1 - RA, A0 - RA; n1, n2, sc, ej = (seen(x) for x in ([('N1', 0, False)], [('N2', 0, False)], [('SC', 0, False), ('SL', 0, False)], [('EJ', 0, False)]))
    ne = bond(E_, aN, 42.86, OH, (), (n1, -B1), (.29, .5)); nw = bond(N_, -B0, 42.86, under(A1) - .03, n2, ((), 0)); se = bond(S_, B1, 42.86, OH, sc, (ej, aS)); sw = bond(W_, -aS, 42.86, under(A0) - .03, (), (sc, B0))
    for s, b in (('E', B1), ('W', B0)):
        e = 1 if s == 'E' else -1; W = F.wall(b, RA, s); lo, hi = sorted((e * (A0 - RA), e * (A1 - RA))); g = Polygon([(e * (A0 - RA), FOOT), (e * (A1 - RA), FOOT), (e * (A1 - RA), under(A1)), (0, under(RA)), (e * (A0 - RA), under(A0))])
        if s == 'W': W.relief(wall, g, 0, -t); masonry(W, g.intersection(rect(lo, 42.86, hi, 48)), corners=back(nw[1], -aN, False) + back(sw[0], -aS, True), quilt=1.3); continue
        W.relief(wall, g.difference(rect(O0, OS, O1, OH)), 0, -t); W.box(k.c('#b9ae98'), lo, hi, OH + .02, 46.1, -.05, .05)          # a smooth lintel from corner to corner
        masonry(W, rect(lo, 42.86, hi, OH).difference(rect(O0, OS - .07, O1, 48)), [('EJ', 0, False)], back(se[1], aS, False) + back(ne[0], aN, True), quilt=1.25); masonry(W, g.intersection(rect(lo, 46.1, hi, 48)), fine=.9, out=.6, quilt=1.0)
        X = F.wall(b - .1, RA + (O0 + O1) / 2, s); w = (O1 - O0) / 2; X.box(k.c('#b9ae98'), -w - .05, w + .05, OS - .05, OS + .02, -.1, .17)

        def leaf(Y, e):
            """Half the opening's glazing, two panes by two in a deep-footed frame, from the middle of the opening (u = 0) to its jamb on side e."""
            p, q = sorted((0, e * w)); Y.box(k.p('#8fa0a0', CLEAR) if old else k.gl, p + .03, q - .03, OS + .03, OH - .03, -.02, .02); Y.box(joinery, p, q, OS, OS + .2, -.035, .05); Y.box(joinery, p, q, OH - .09, OH, -.035, .05)
            for u, h in ((p + .045, .045), (q - .045, .045), ((p + q) / 2, .022)): Y.box(joinery, u - h, u + h, OS, OH, -.03, .04 - (h < .03) * .01)
            Y.box(joinery, p, q, 45.07, 45.13, -.025, .035)
        if not old: [leaf(X.moved(u=e * .004), e) for e in (-1, 1)]
        else: open_east(k, F, X, w, leaf, cream, OS, OH)
    N, S = F.wall(0, A1, 'N'), F.wall(0, A0, 'S'); top = under(A1)
    for u0, u1 in ((-B1 + t, -D1), (-D0, -B0 - t)): N.box(wall, u0, u1, FOOT, top, -t, 0)
    N.box(wall, -D1, -D0, FOOT, SILL - .02, -t, 0); S.box(wall, B0 + t, B1 - t, FOOT, under(A0), -t, 0)
    masonry(N, (-B1, 42.86, -D1, top), [('N1', 0, False)], back(ne[1], -B1, False), quilt=1.1); masonry(N, (-D0, 42.86, -B0, top), [('N2', 0, False)], back(nw[0], -B0, True), quilt=1.1)

    # ---- the doors: two glazed leaves, each two panes by four, black, between white-edged jambs
    X = F.wall((D0 + D1) / 2, A1 - .1, 'N'); hw = (D1 - D0) / 2
    if old or s70:                                                                             # a doorway to the court in a timber frame, open and dark in 1928
        X.box(k.dark, -hw, hw, SILL, top, -.26, -.2); X.box(joinery, -hw, hw, 45.86, top, -.15, .05); [X.box(joinery, *sorted((e * hw, e * (hw - .09))), SILL - .02, top, -.15, .05) for e in (-1, 1)]
        for e in (-1, 1):                                                                      # its two boarded leaves, folded back against the wall, or shut
            u0, u1 = sorted((e * (hw + .03), e * (hw + .8))) if old else sorted((e * .006, e * (hw - .09))); d = .2 if old else -.06
            X.box(joinery, u0, u1, SILL + .02, 45.84, d, d + .035); [X.box(joinery, u0, u1, w, w + .11, d + .02, d + .06) for w in (SILL + .14, 44.75, 45.62)]
    else:
        X.box(k.gl, -hw + .06, hw - .06, SILL, LINTEL - .05, -.12, .0)
        for e in (-1, 1): X.box(black, *sorted((e * hw, e * (hw - .145))), SILL - .02, LINTEL, -.15, .07); X.box(mortar, *sorted((e * (hw - .02), e * (hw + .03))), SILL, 45.85, .0, .115)
        X.box(black, -.1, .1, SILL - .02, LINTEL, -.1, .07); X.box(black, -hw, hw, 45.82, top, -.15, .065); X.box(black, -hw, hw, SILL - .02, 44.02, -.15, .065); X.box(white, .02, .05, 44.95, 45.1, .05, .1)
        for e in (-1, 1):
            u = e * (.1 + hw - .145) / 2; X.box(black, u - .012, u + .012, 44.0, 45.84, -.05, .045)
            for z in (44.47, 44.92, 45.37): X.box(black, u - .29, u + .29, z - .014, z + .014, -.05, .04)
        if not (old or s70): N.box(k.c('#3f7f86'), -D1 - .29, -D1 - .03, 45.0, 45.1, -.02, .14)                         # the sign beside them
    brick = k.c('#a08672')                                                                     # the brick path's end at the doors: a landing, and two steps down to the map's lower ground
    for i in range(3): F.block(brick, (101.4 - .1 * i, 103.2 + .1 * i, A1 + .04, 18.5 + .35 * i), FOOT, SILL - .03 - .24 * i)

    # ---- the south side: two leaded windows, and between them a breast of stone with a sloping head
    P0, P1, out = 101.42, 103.15, .48; breast(k, F, wall, k.c('#a0937a'), P0, P1, out); front, left_, right_ = S.moved(d=out), F.wall(P0, A0, 'W'), F.wall(P1, A0, 'E'); br, be = seen([('BR', 0, False)]), seen([('BE', 0, False)]); r_ = bond(front, P1, 42.86, 45.46, br, (be, -out), (.5, .46)); l_ = bond(left_, out, 42.86, 45.46, (), (br, P0), (.46, .5))
    masonry(front, (P0, 42.86, P1, 45.46), [('BR', 0, False)], back(r_[0], P1, True) + back(l_[1], P0, False), quilt=1.25)
    masonry(right_, (-out, 42.86, 0, 45.46), [('BE', 0, False)], back(r_[1], -out, False)); masonry(left_, (0, 42.86, out, 45.46), [('BE', 0, True)], back(l_[0], out, True))
    top = under(A0)
    holes = unary_union([rect(c - .295, 44.67, c + .295, 48) for c in (100.94, 103.62)] + [rect(P0, 40, P1, 48)]); sides = rect(B0, 42.86, B1, top).difference(holes)
    for p in sides.geoms: masonry(S, p, [('SC', 0, False), ('SL', 0, False)], back(se[0], B1, True) + back(sw[1], B0, False), quilt=1.25)
    for c in (100.94, 103.62): leaded(k, k.at(F.wall(0, A0, 'S'), c), joinery, k.c('#8f9492'))

    # ---- the roof: eight courses of tiles a side, as one stepped solid, with the red and the lichened tiles laid over it
    E = F.wall(V1, RA, 'E'); L = V1 - V0; n, c, lift = 8, REACH / 8, .045; z = lambda x: RIDGE - (RIDGE - EAVE) / REACH * x
    E.relief(brown, Polygon([(0, RIDGE), (-REACH + .01, EAVE + .006), (-REACH + .01, EAVE - .03), (0, RIDGE - .05), (REACH - .01, EAVE - .03), (REACH - .01, EAVE + .006)]), -.01, -L + .01)
    E.relief(soffit, Polygon([(0, RIDGE - .05), (-REACH + .06, EAVE - .03 + .02), (-REACH + .06, EAVE - .07), (0, RIDGE - .11), (REACH - .06, EAVE - .07), (REACH - .06, EAVE - .03 + .02)]), -.03, -L + .03)
    if flat: shingles(k, E, L, z)
    elif old:                                                                                  # in 1928: tiles of two rolls, each course half a tile along from the one below
        m, pitch = 26, L / 26
        def tile(paint, e, i, d, parts):
            """One tile, its foot standing on the course below: a roll along each side of a pan, `parts` of them (two to a tile, one to the half tile at a verge)."""
            x0, x1 = REACH - i * c, REACH - (i + 1) * c - (.05 if i < n - 1 else 0); V = E.moved(); V.O = E.O - np.array([*snap(E.N[:2] * d), 0.]); g = .003; W_ = parts * pitch / 2; us = [j * pitch / 4 for j in range(2 * parts + 1)]
            ring = lambda x, w: [V.P(e * x, w - .028, -W_ + g), V.P(e * x, w - .028, -g)] + [V.P(e * x, w + (0 if j % 2 else .03), -min(max(u, g), W_ - g)) for j, u in enumerate(us)]
            loft(paint, [ring(x0, z(x0) + lift)[::e], ring(x1, z(x1) + .004)[::e]])
        for e in (1, -1):
            for i in range(n):
                for d, parts in ([(0, 1)] if i % 2 else []) + [((j + (i % 2) / 2) * pitch, 2) for j in range(m - i % 2)] + ([(L - pitch / 2, 1)] if i % 2 else []):
                    r = rnd.random(); tile(orange if r < .6 else russet if r < .9 else brown, e, i, d, parts)
    else:                                                                                      # today: flat tiles in line, the courses one stepped solid with the red and the lichened tiles raised on it
        side = [p for i in range(n) for p in ((REACH - i * c, z(REACH - i * c) + lift), (REACH - (i + 1) * c + .004, z(REACH - (i + 1) * c)))]; m, pitch = 28, L / 28
        E.relief(brown, Polygon([(0, RIDGE - .05), (REACH, EAVE - .03)] + side + [(-x, w) for x, w in side[::-1]] + [(-REACH, EAVE - .03)]), 0, -L)
        for e in (1, -1):
            for i in range(n):
                x0, x1 = REACH - i * c, REACH - (i + 1) * c; q = Polygon([(e * x, w) for x, w in ((x0, z(x0) + lift + .022), (x1 + .03, z(x1) + .025), (x1 + .03, z(x1) - .03), (x0, z(x0) + lift - .03))])
                for j in range(m):
                    mossy = 0 if s70 else .42 if e < 0 and j < 13 else .09; r = rnd.random(); paint = moss if r < mossy else orange if r < mossy + (.45 if s70 else .24) else russet if r < mossy + (.85 if s70 else .46) else None          # the east of the south side is the greenest
                    if paint: V = E.moved(); V.O = E.O - np.array([*snap(E.N[:2] * (j * pitch)), 0.]); V.relief(paint, q, -.008, -pitch + .008)
    if not flat:
        cap = Polygon([(-.15, RIDGE - .05), (.15, RIDGE - .05), (.13, RIDGE + .02), (.06, RIDGE + .07), (-.06, RIDGE + .07), (-.13, RIDGE + .02)]); ridge = russet if old else brown; E.relief(ridge, cap, .01, -L - .01)
        for j in range(14): V = E.moved(); V.O = E.O - np.array([*snap(E.N[:2] * (j * (L - .05) / 13)), 0.]); V.relief(ridge, Polygon([(x * 1.08, w + .012) for x, w in cap.exterior.coords[:-1]]), .0, -.05)
    rnd.seed(1926)                                                                             # so that the garden wall's stones are the same under either roof
    for s, b in (('E', V1), ('W', V0)):                                                        # the bargeboards
        W = F.wall(b, RA, s)
        for e in (-1, 1): W.relief(cream, Polygon([(0, RIDGE - .035), (e * REACH, EAVE - .035), (e * REACH, EAVE - .17), (0, RIDGE - .17)]), .02, -.02)
    for s, a in (('N', RA + REACH), ('S', RA - REACH)):                                        # the fascias, and the gutters standing out past the verges
        W = F.wall((V0 + V1) / 2, a, s); W.box(gut, -L / 2, L / 2, EAVE - .18, EAVE - .03, -.07, -.03); W.moved(u=-L / 2 - .07, turn=90).relief(gut, Polygon([(-.04, EAVE - .1), (.02, EAVE - .1), (.06, EAVE - .06), (.07, EAVE + .01), (-.04, EAVE + .01)]), 0, -L - .14)
    if old or s70:                                                                             # the rafters' ends, showing under the gutters about every half metre
        for a in (RA - REACH + .1, RA + REACH - .1): [F.block(cream, (b - .03, b + .03, a - .06, a + .06), EAVE - .235, EAVE - .17) for b in np.linspace(V0 + .3, V1 - .3, 11)]
    for b0, b1 in ((B1, V1 - .03), (V0 + .03, B0)):                                            # the wall plates run on out to carry the verges
        for a in (A0 + .08, A1 - .08): F.block(soffit, (b0, b1, a - .07, a + .07), under(a) - .2, under(a) - .03)
    if not (old or s70): pipe(k, F, black, white)

    # ---- the garden wall the room stands in: a pier against each end of it, others along a low wall, and a steel rail over them
    def pier(b, a, turn, t, h, faces):
        W = F.wall(b, a, turn); W.box(wall, -h, h, FOOT, HEAD - .04, -t, t); W.box(mortar, -h - .05, h + .05, HEAD - .04, HEAD, -t - .05, t + .05)
        Ws = [F.wall(b, a, turn + 90 * i).moved(d=(t, h)[i % 2]) for i in range(4)]; xs = [(h, t)[i % 2] for i in range(4)]; ps = [seen([q]) if q[0] else [] for q in faces]; top = HEAD - .04
        cs = [bond(Ws[i], xs[i], 42.86, top, ps[i], (ps[i - 1], -xs[i - 1]), (xs[i] * 1.25, xs[i - 1] * 1.25)) for i in range(4)]          # face i's right-hand end is face i - 1's left
        for i in range(4): masonry(Ws[i], (-xs[i], 42.86, xs[i], top), [faces[i]] if faces[i][0] else (), back(cs[i][0], xs[i], True) + back(cs[(i + 1) % 4][1], -xs[i], False), 1.2)
    for b0, b1 in ((B1, 105.2), (99.33, B0)):
        F.block(wall, (b0, b1, 17.14, 17.54), FOOT, HEAD - .04); F.block(mortar, (b0 - (b0 < 100) * .05, b1 + (b0 > 100) * .05, 17.09, 17.59), HEAD - .04, HEAD)
        name = 'ES' if b0 > 100 else 'WS'; top = HEAD - .04; n_, s_ = F.wall(0, 17.54, 'N'), F.wall(0, 17.14, 'S'); pn, pt = seen([(name, 0, False)]), seen([(name, 0, True)])
        if b0 > 100: e_ = F.wall(b1, 17.34, 'E'); c1 = bond(e_, .2, 42.86, top, (), (pn, -b1), (.22, .5)); c2 = bond(s_, b1, 42.86, top, pt, ((), 0), (.5, .22)); on, os_, oe = back(c1[1], -b1, False), back(c2[0], b1, True), back(c1[0], .2, True) + back(c2[1], -.2, False)
        else: e_ = F.wall(b0, 17.34, 'W'); c1 = bond(n_, -b0, 42.86, top, pn, ((), 0), (.5, .22)); c2 = bond(e_, .2, 42.86, top, (), (pt, b0), (.22, .5)); on, os_, oe = back(c1[0], -b0, True), back(c2[1], b0, False), back(c1[1], -.2, False) + back(c2[0], .2, True)
        masonry(n_, (-b1, 42.86, -b0, top), [(name, 0, False)], on); masonry(s_, (b0, 42.86, b1, top), [(name, 0, True)], os_); masonry(e_, (-.2, 42.86, .2, top), (), oe)
    for q in PIERS: pier(*q)
    F.block(wall, (B0 + .03, B1 - .36, A0 + .2, A1 - .4), 41.95, 46.05)                          # a core inside the walls, just large enough for the farthest level to keep: without it the roof floats there
    runs = [[(105.2, 17.34), (107.14, 17.34)], [(107.76, 17.34), (109.52, 17.34)], [(110.14, 17.34), (112.19, 17.34)], [(99.33, 17.34), (97.51, 17.34)], [(97.2, 17.34), (95.65, 18.95)], [(95.65, 18.95), (95.25, 21.2)]]
    for i, ((b, a), (d, c)) in enumerate(runs):
        l = float(np.hypot(d - b, c - a)); W = F.wall((b + d) / 2, (a + c) / 2, float(np.degrees(np.arctan2(-(c - a), d - b)))); h = l / 2 - (.27 if i > 3 else 0)
        W.box(wall, -h, h, FOOT, LOW - .05, -.2, .2); W.box(mortar, -h, h, LOW - .05, LOW, -.25, .25)
        for V, flip in ((W.moved(d=.2), False), (W.moved(d=.2 - .4, turn=180), True)): masonry(V, (-h, 42.86, h, LOW - .05), [('LW', (-1 if flip else 1) * (99.33 - l / 2), flip)], quilt=1.0)
    if year != 2009:                                                                           # the rail on the piers: timber once, steel now, and none in 2009
        for (b, a), (d, c) in (((105.2, 17.34), (107.43, 17.34)), ((107.43, 17.34), (109.83, 17.34)), ((109.83, 17.34), (112.8, 17.34)), ((99.33, 17.34), (97.2, 17.34)), ((97.2, 17.34), (95.65, 18.95))):
            l = float(np.hypot(d - b, c - a)); F.wall((b + d) / 2, (a + c) / 2, float(np.degrees(np.arctan2(-(c - a), d - b)))).box(k.c('#8a7a60') if old or s70 else black, -l / 2, l / 2, HEAD + .005, HEAD + (.11 if old or s70 else .07), -.05, .05)
    if old: boxes(k, F)
    if s70:                                                                                    # creeper over the whole south side, its windows kept clear
        for W, ps in ((S, [p.buffer(-.01, join_style='mitre') for p in sides.geoms]), (front, [rect(P0 - .05, 42.86, P1 + .05, 45.86)]), (left_, [rect(0, 42.86, out + .05, 45.86)]), (right_, [rect(-out - .05, 42.86, 0, 45.86)])):
            for p in ps: creeper(k, W, p)
    return k.out('Summer House')


def shingles(k, E, L, z):
    """The first roof: eleven flat, thick-edged courses a side, one stepped solid, with a plain roll along the ridge and up each verge."""
    grey, edge = k.c('#8f8672'), k.c('#7d745f'); n = 11; c = REACH / n; side = [p for i in range(n) for p in ((REACH - i * c, z(REACH - i * c) + .045), (REACH - (i + 1) * c + .002, z(REACH - (i + 1) * c) + .008))]
    E.relief(grey, Polygon([(0, RIDGE - .04), (REACH, EAVE - .02)] + side + [(-x, w) for x, w in side[::-1]] + [(-REACH, EAVE - .02)]), -.01, -L + .01)
    roll = lambda r, x, w: Polygon([(x + r * np.cos(t), w + r * np.sin(t)) for t in np.arange(8) * np.pi / 4]); E.relief(edge, roll(.065, 0, RIDGE + .015), .01, -L - .01)
    for e in (1, -1):
        for d in (-.005, -L + .065): p = [(e * REACH, EAVE), (0, RIDGE), (0, RIDGE + .075), (e * REACH, EAVE + .075)]; E.relief(edge, Polygon(p), d, d - .06)


def open_east(k, F, X, w, leaf, cream, z0, z1):
    """The east opening in 1928: its two leaves folded back, a cream post between them, the room dark behind and a canvas blind rolled up over it."""
    X.box(k.dark, -w, w, z0, z1, -.24, -.2); X.box(cream, -.05, .05, z0, z1, -.05, .1)
    for e, turn in ((-1, OPEN[0]), (1, OPEN[1])): Y = X.moved(u=e * w, d=.17, turn=-e * turn); leaf(Y.moved(u=-e * w), e)
    C = X.moved(d=.19); C.moved(u=1.35, turn=-90).relief(k.c('#b3aa95'), Polygon([(.055 * np.cos(t), 45.84 + .055 * np.sin(t)) for t in np.arange(8) * np.pi / 4]), 0, -3.3)


def rough(k, h, soft):
    """Kit.c's softened colour, as rough-hewn stone."""
    q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return k.p(tuple(round(v + (g - v) * soft) for v in q), ROUGH)


def creeper(k, W, p):
    """Creeper over p on W: a dark mat, and on it pointed leaves hanging one over another, each a low four-sided point."""
    rnd = random.Random(round(p.area * 1e4)); greens = [k.c(h) for h in ('#4f6338', '#61753f', '#425433', '#6d7d48')]; W.relief(k.c('#36432a'), p, .09, -.02); x0, y0, x1, y1 = p.bounds; y, odd = y0 + .05, 0
    while y < y1:
        x = x0 + (.03 if odd else .09)
        while x < x1:
            u, w, r, t = x + rnd.uniform(-.03, .03), y + rnd.uniform(-.025, .025), rnd.uniform(.075, .115), rnd.uniform(-.5, .5); c, n = np.cos(t), np.sin(t)
            if p.contains(Point(u, w)):
                q = [(0, -1.15), (.8, .1), (0, .75), (-.8, .1)]; d = rnd.uniform(.085, .1); v = np.array([W.P(u + r * (a * c - b * n), w + r * (a * n + b * c), d - (.02 if b > .5 else 0)) for a, b in q] + [W.P(u, w + .15 * r, d + rnd.uniform(.035, .07))])
                rnd.choice(greens).add(v, wind_outward(v, np.array([(0, 1, 2), (0, 2, 3), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])))
            x += .125
        y += .095; odd = 1 - odd


def boxes(k, F):
    """The flower boxes of 1928: a long one on stone stools under the east opening, two at the south windows, and one along each length of the garden wall."""
    wood, leaves, stone = k.c('#a8987a'), k.c('#5f7044'), k.c('#b8a784')
    def box(b0, b1, a0, a1, z0, z1): F.block(wood, (b0, b1, a0, a1), z0, z1); F.block(leaves, (b0 + .03, b1 - .03, a0 + .03, a1 - .03), z1, z1 + .12)
    box(104.82, 105.1, 14.6, 17.0, 43.9, 44.12)
    for a in (15.2, 16.4): F.block(stone, (104.8, 105.1, a - .2, a + .2), FOOT, 43.9)
    for c in (100.94, 103.62): box(c - .28, c + .28, 13.68, 13.92, 44.44, 44.62)
    for b0, b1 in ((105.3, 107.05), (107.85, 109.45), (110.25, 112.1)): box(b0, b1, 17.2, 17.48, LOW, LOW + .18)


def breast(k, F, wall, slab, b0, b1, out):
    """The stone breast between the south windows: its front upright to a slab course, then leaning back to the wall."""
    W = F.wall(b1, A0, 'E')                                                                    # its profile, seen from the east: u is +a, so out of the wall is -u
    W.relief(wall, Polygon([(.1, FOOT), (.1, 45.46), (-out, 45.46), (-out, FOOT)]), 0, -(b1 - b0)); W.relief(slab, Polygon([(.1, 45.46), (.1, 45.95), (-.02, 45.93), (-out - .03, 45.56), (-out - .03, 45.46)]), .02, -(b1 - b0) - .02)


def leaded(k, X, black, lead):
    """A window of diamond panes in a black frame, .59 by 1.18 m."""
    w, z0, z1, f = .295, 44.67, 45.85, .065; X.relief(black, rect(-w, z0, w, z1).difference(rect(-w + f, z0 + f + .03, w - f, z1 - f)), .08, -.1); g = rect(-w + f, z0 + f + .03, w - f, z1 - f); X.relief(k.gl, g, .035, -.1)
    from shapely.geometry import LineString
    dx, dz = .115, .2
    for e, d in ((1, .066), (-1, .05)):
        for i in range(-12, 13):
            q = LineString([(i * dx - e * 2 * dx * 5, 45.26 - 5 * dz * 2), (i * dx + e * 2 * dx * 5, 45.26 + 5 * dz * 2)]).buffer(.008, cap_style='flat').intersection(g)
            if q.area > .0015: X.relief(lead, q.simplify(.001), d, -.01)


def pipe(k, F, black, white):
    """The downpipe at the north-east corner: out of the gutter, back to the wall, black above and white below."""
    W = F.wall(B1 + .07, A1, 'N'); W.box(black, -.04, .04, 45.78, 45.97, .47, .55); W.moved(u=-.04, turn=90).relief(black, Polygon([(.47, 45.8), (.55, 45.8), (.55, 45.72), (.12, 45.58), (.04, 45.58), (.04, 45.66)]), 0, -.08); W.box(black, -.04, .04, 45.3, 45.6, .04, .12); W.box(white, -.045, .045, FOOT, 45.3, .035, .125)
