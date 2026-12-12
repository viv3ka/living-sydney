"""`paths.lay_streets`'s corners on a made-up T: a secondary road east-west whose footpaths are mapped (sidewalk=separate, a
mapped footway each side, joined across the side street's mouth by a mapped crossing) and a residential side street from the
north with footpaths of the bake's. No other arm has a footpath of the bake's at the junction, so the bake joins the side
street's two sides across its own mouth (CORNER_OWN, on: the bake's way), and that corner lies along the middle of the main
road. With CORNER_OWN off it is not laid: each side stops short of the main road's carriageway and still reaches the mapped
footway, and the side street's implied crossing stands beyond the carriageway, where it stood inside it. Off is not the bake's
way yet: in Sydney it cut 36 pieces from the main walking piece where the other street is walked on its edges (n15). Needs
numpy, shapely and scipy (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, box
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None

AREA_ORDER = ['residential', 'park']
MAIN_W = 12.0


def made_up(main_tags=None, out=(), extra=(), twin=False):
    """The T; out: the mapped ways left out (by id); extra: more ways, (id, points, class, highway, tags); twin: the main road
    as a divided road, two one-way carriageways 14 m apart (the north one, 1, east, its south side the median; 7 west), the
    side street meeting the north one, and the mapped footways beyond each carriageway's outer side."""
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None, ow=''):
        if oid in out: return
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', ow, '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    y = 7.0 if twin else 0.0
    if twin:
        way(1, [(-200, y), (0, y), (200, y)], 3, 'secondary', main_tags or {'sidewalk:left': 'separate', 'sidewalk:right': 'no'}, MAIN_W, 'yes')
        way(7, [(200, -y), (0, -y), (-200, -y)], 3, 'secondary', {'sidewalk:left': 'separate', 'sidewalk:right': 'no'}, MAIN_W, 'yes')
    else: way(1, [(-200, 0), (0, 0), (200, 0)], 3, 'secondary', main_tags or {'sidewalk': 'separate'}, MAIN_W)
    way(2, [(0, y), (0, 24), (0, 100), (0, 200)], 5, 'residential')
    way(3, [(-190, y + 9.0), (-9, y + 9.0)], 8, 'footway', {'footway': 'sidewalk'})
    way(4, [(-9, y + 9.0), (9, y + 9.0)], 8, 'footway', {'footway': 'crossing', 'crossing': 'unmarked'})
    way(5, [(9, y + 9.0), (190, y + 9.0)], 8, 'footway', {'footway': 'sidewalk'})
    way(6, [(-190, -y - 9.0), (190, -y - 9.0)], 8, 'footway', {'footway': 'sidewalk'})
    for oid, pts, c, hw, t in extra: way(oid, pts, c, hw, t)
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=AREA_ORDER,
                LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def links(own, main_tags=None, along=False):
    """The links of made_up(main_tags) with CORNER_OWN own. ALONG_DROP (rule 3, city17) judges the corners laid along the main
    road's middle afterwards and re-lays them across it: off here unless asked (along), as these tests judge what the corner
    rule lays."""
    paths.S = made_up(main_tags); was = paths.CORNER_OWN, paths.ALONG_DROP; paths.CORNER_OWN, paths.ALONG_DROP = own, along
    try: return [L for ls in paths.finish(paths.build()).values() for L in ls]
    finally: paths.CORNER_OWN, paths.ALONG_DROP = was


def flat(L): return np.array(L['line'])[:, [0, 2]] * [1, -1]


def in_road(L):   # how much of a walking link of the bake's (not a crossing) lies on the main road's carriageway
    if not L['walk'] or L['mapped'] or L['kind'] == 'crossing': return 0.0
    return float(shapely.length(shapely.intersection(LineString(flat(L)), box(-50, -MAIN_W / 2, 50, MAIN_W / 2))))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class OwnMouth(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.L, c.was = links(False), links(True)

    def test_on_the_corner_lies_along_the_main_road(s):
        s.assertGreater(sum(in_road(L) for L in s.was), 8.0)

    def test_no_footpath_of_the_bakes_on_the_main_roads_carriageway(s):
        s.assertEqual([(L['kind'], round(in_road(L), 1)) for L in s.L if in_road(L) > 0.05], [])

    def test_the_side_streets_footpaths_still_reach_the_mapped_footway(s):
        walk = [L for L in s.L if L['walk']]
        parent = {}
        def find(k):
            while parent.get(k, k) != k: k = parent[k]
            return k
        for L in walk:
            a, b = find(L['ends'][0]), find(L['ends'][1])
            if a != b: parent[a] = b
        side = [L for L in walk if L['src'][0] == 'f']
        mapped = [L for L in walk if L['mapped'] and L['kind'] == 'footpath' and flat(L)[:, 1].max() > 0]
        s.assertEqual({float(flat(L)[:, 0].mean()) > 0 for L in side}, {True, False})   # both sides
        s.assertEqual(len({find(L['ends'][0]) for L in side + mapped}), 1)

    def test_the_side_streets_implied_crossing_stands_off_the_main_road(s):
        x = lambda Ls: [round(float(flat(L)[:, 1].mean()), 1) for L in Ls if L['src'][0] == 'x']
        s.assertLess(max(x(s.was)), MAIN_W / 2)   # on: in the main road's carriageway
        s.assertTrue(x(s.L)); s.assertGreater(min(x(s.L)), MAIN_W / 2)


if __name__ == '__main__': unittest.main()


def corners(Ls): return [L for L in Ls if L['src'][0] == 'c']


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Mapped(unittest.TestCase):
    """CORNER_OWN 'mapped' (measured, not the bake's): the corner is left out where each other arm is walked on mapped
    footways (sidewalk=separate here), and kept where the main road is walked on its edges (sidewalk=no)."""
    @classmethod
    def setUpClass(c):
        c.sep = links('mapped'); c.edge = links('mapped', {'sidewalk': 'no'}); c.edge_on = links(True, {'sidewalk': 'no'})

    def test_left_out_beside_mapped_footways(s):
        s.assertEqual(corners(s.sep), []); s.assertEqual([L for L in s.sep if in_road(L) > 0.05], [])

    def test_kept_where_the_main_road_is_walked_on_its_edges(s):
        s.assertTrue(corners(s.edge_on))
        s.assertEqual(sorted(L['ends'] for L in corners(s.edge)), sorted(L['ends'] for L in corners(s.edge_on)))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Along(unittest.TestCase):
    """ALONG_DROP (rule 3, on since city17) on the T with the main road walked on its edges (sidewalk=no), where the corner the
    bake lays across the side street's mouth lies along the main road's middle: the corner goes, and each side's end, left a
    dead end, is joined across the main road (src 'y', a crossing) at 60 degrees or more to it; the side street's two sides
    still meet."""
    @classmethod
    def setUpClass(c): c.L = links(True, {'sidewalk': 'no'}, along=True)

    def test_no_corner_along_the_main_road(s):
        s.assertEqual([L for L in corners(s.L) if L['walk'] and in_road(L) > 0.05], [])

    def test_each_end_joined_across_it(s):
        ys = [flat(L) for L in s.L if L['src'][0] == 'y' and L['walk']]
        s.assertEqual(len(ys), 2)
        for f in ys:
            d = f[-1] - f[0]; s.assertGreaterEqual(abs(np.degrees(np.arctan2(d[1], d[0]))) % 180, 60.0)
            s.assertLessEqual(abs(np.degrees(np.arctan2(d[1], d[0]))) % 180, 120.0)

    def test_the_side_streets_sides_still_meet(s):
        walk = [L for L in s.L if L['walk']]; parent = {}
        def find(k):
            while parent.get(k, k) != k: k = parent[k]
            return k
        for L in walk:
            a, b = find(L['ends'][0]), find(L['ends'][1])
            if a != b: parent[a] = b
        side = [L for L in walk if L['src'][0] == 'f']
        s.assertEqual({float(flat(L)[:, 0].mean()) > 0 for L in side}, {True, False})
        s.assertEqual(len({find(L['ends'][0]) for L in side}), 1)

    def test_on_in_the_bake(s): s.assertTrue(paths.ALONG_DROP)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Default(unittest.TestCase):
    def test_the_bake_lays_it_still(s):
        s.assertEqual(paths.CORNER_OWN, 'mapped')



SWITCHES = ('CORNER_OWN', 'CORNER_SEP_FOOT', 'CORNER_MEDIAN', 'CORNER_GUARD', 'ALONG_DROP')


CITY8 = dict(CORNER_OWN=True, CORNER_SEP_FOOT=False, CORNER_MEDIAN=False, CORNER_GUARD=False,   # the corner rule before round 18
             ALONG_DROP=False)                                                                    # and no rule 3 (city17)


def run(sw, **kw):
    """The network on made_up(**kw) with the corner switches given, the rest as city8's bake had them (CITY8; `run({})` is
    city8's rule) -> (net, its links)."""
    paths.S = made_up(**kw); was = {k: getattr(paths, k) for k in SWITCHES}
    for k, v in dict(CITY8, **sw).items(): setattr(paths, k, v)
    try:
        net = paths.build(); return net, [L for ls in paths.finish(net).values() for L in ls]
    finally:
        for k, v in was.items(): setattr(paths, k, v)


MAPPED = dict(CORNER_OWN='mapped')
NORTH_OUT = (3, 4, 5)   # the main road still tagged sidewalk=separate on its north side, with no footway mapped there
CROSSING = [(8, [(-8, 24), (0, 24), (8, 24)], 8, 'footway', {'footway': 'crossing', 'crossing': 'unmarked'})]   # 24 m up


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class SepFoot(unittest.TestCase):
    """CORNER_SEP_FOOT (on since round 18): a side tagged sidewalk=separate counts as walked on a mapped footway only where one
    lies along it near the junction. With none mapped on the main road's north side, 'mapped' alone leaves the corner out;
    with the reading it is laid as city8 laid it."""
    @classmethod
    def setUpClass(c):
        c.alone = run(MAPPED, out=NORTH_OUT)[1]; c.sep = run(dict(MAPPED, CORNER_SEP_FOOT=True), out=NORTH_OUT)[1]
        c.bake = run({}, out=NORTH_OUT)[1]; c.mapped_sep = run(dict(MAPPED, CORNER_SEP_FOOT=True))[1]

    def test_mapped_alone_leaves_it_out(s): s.assertEqual(corners(s.alone), [])

    def test_with_the_reading_it_is_laid_as_city8_laid_it(s):
        s.assertTrue(corners(s.bake))
        s.assertEqual(sorted(L['ends'] for L in corners(s.sep)), sorted(L['ends'] for L in corners(s.bake)))

    def test_left_out_still_where_the_footway_is_mapped(s): s.assertEqual(corners(s.mapped_sep), [])

    def test_on_in_the_bake(s): s.assertTrue(paths.CORNER_SEP_FOOT)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Median(unittest.TestCase):
    """CORNER_MEDIAN (on since round 18): the side street meets the north carriageway of a divided road, whose median side is
    tagged sidewalk:right=no (as Oxford Street's sidewalk=left at Rosebud Lane). 'mapped' alone keeps the corner, the median
    side counting as walked on its edge; with the reading the median side is walked by no one and the corner is left out.
    A road with no carriageway beyond that side keeps it."""
    @classmethod
    def setUpClass(c):
        c.alone = run(MAPPED, twin=True)[1]; c.med = run(dict(MAPPED, CORNER_MEDIAN=True), twin=True)[1]
        c.one = run(dict(MAPPED, CORNER_MEDIAN=True), main_tags={'sidewalk:left': 'separate', 'sidewalk:right': 'no'}, out=(6,))[1]

    def test_mapped_alone_keeps_it(s): s.assertTrue(corners(s.alone))

    def test_with_the_reading_it_is_left_out(s): s.assertEqual(corners(s.med), [])

    def test_kept_where_no_carriageway_lies_beyond(s): s.assertTrue(corners(s.one))

    def test_on_in_the_bake(s): s.assertTrue(paths.CORNER_MEDIAN)


def walk_graph(lines):
    """A walking graph of footpaths drawn as given (each a list of points), for `corner_guard`."""
    net = paths.Net()
    for c in lines: net.add(c, paths.attrs('footpath', True, False, 0), ('g',), ('w', 0, 0, 0))
    return paths.WalkGraph(net)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Guard(unittest.TestCase):
    """CORNER_GUARD (on since round 18): the network is built with every corner 'mapped' would leave out left out, and again with
    them all laid; from each place the two differ near such a corner, a walk more than CORNER_DETOUR metres longer without them,
    or cut off, keeps the corner nearest the place, laid in a third build. `corner_guard` on small graphs: a corner of 10 m
    (two pieces, a stub of 20 m meeting it in the middle) across the mouth of a street whose sides are joined 50 m up, or 5 m
    up. On the made-up T, its sides joined by the implied crossing at the mouth, the corner is left out."""
    SIDES = [[(0, 0), (0, 50), (10, 50), (10, 0)]]
    CORNER = [[(0, 0), (5, 0)], [(5, 0), (10, 0)]]
    OUT = [((5.0, 0.0), 'k')]

    def guard(s, sides, stub=False):
        extra = [[(5, 0), (5, -20)]] if stub else []
        return paths.corner_guard(walk_graph(sides + s.CORNER + extra), walk_graph(sides + extra), s.OUT)

    def test_kept_where_the_walk_round_is_long(s):
        keep, rep = s.guard(s.SIDES)
        s.assertEqual(keep, {'k'}); s.assertEqual([(r[1], r[2]) for r in rep], [(100.0, 'a longer walk')])

    def test_left_out_where_the_walk_round_is_short(s):
        keep, rep = s.guard([[(0, 0), (0, 5), (10, 5), (10, 0)]])
        s.assertEqual(keep, set()); s.assertEqual(rep, [])

    def test_kept_where_something_ending_on_it_would_be_cut_off(s):
        # as Beatrice Street's stub at -33.81565, 151.15191, which the first guard (judging the corner's two ends) cut off
        keep, rep = s.guard([[(0, 0), (0, 5), (10, 5), (10, 0)]], stub=True)
        s.assertEqual(keep, {'k'}); s.assertEqual([r[2] for r in rep], ['cut off'])

    def test_kept_where_a_long_piece_it_changes_is_cut_off(s):
        # as on Melbourne's rural roads: without the corner the side's footpath is cut back 3 m from it, so the piece that
        # changes runs 300 m, and its only end found in both builds is 300 m from the corner, beyond CORNER_NEAR and CORNER_WALK;
        # that place, on the main piece with the corner, is off it without
        side, main = [[(0, -300), (0, -900)]], [[(10, 0), (10, 2000)]]
        keep, rep = paths.corner_guard(walk_graph([[(0, 0), (0, -300)], [(0, 0), (10, 0)]] + side + main),
                                       walk_graph([[(0, -3), (0, -300)]] + side + main), [((5.0, 0.0), 'k')])
        s.assertEqual(keep, {'k'}); s.assertEqual([r[2] for r in rep], ['cut off'])

    def test_kept_where_the_longer_walk_ends_beyond_120_m(s):
        # as at -37.92219, 145.02334: without the corner both sides are cut back 3 m from it, so the places are where the
        # sides' changed pieces end, 60 m and 80 m from it, and the walk between them, 150 m with the corner, is 670 m without
        both = [[(10, -80), (1000, -80)], [(10, -80), (10, -400)], [(0, -400), (10, -400)], [(0, -60), (0, -400)]]
        gi = walk_graph([[(0, 0), (0, -60)], [(0, 0), (10, 0)], [(10, 0), (10, -80)]] + both)
        go = walk_graph([[(0, -3), (0, -60)], [(10, -3), (10, -80)]] + both)
        keep, rep = paths.corner_guard(gi, go, [((5.0, 0.0), 'k')])
        s.assertEqual(keep, {'k'}); s.assertEqual({(r[1], r[2]) for r in rep}, {(None, 'not reached within CORNER_DETOUR more')})
        was = paths.CORNER_WALK; paths.CORNER_WALK = 120.0
        try: s.assertEqual(paths.corner_guard(gi, go, [((5.0, 0.0), 'k')])[0], set())
        finally: paths.CORNER_WALK = was

    def test_not_measured_beyond_its_reach(s):
        keep, rep = paths.corner_guard(walk_graph(s.SIDES + s.CORNER), walk_graph(s.SIDES), [((5.0, 0.0 + paths.CORNER_NEAR + 60), 'k')])
        s.assertEqual(keep, set())

    def test_left_out_on_the_made_up_t(s):
        net, Ls = run(dict(MAPPED, CORNER_GUARD=True), out=NORTH_OUT + (6,))
        s.assertEqual(corners(Ls), []); s.assertEqual(net.report['corner guard'], [])
        s.assertEqual(net.stats["corners across a street's own mouth 'mapped' would leave out"], 1)
        s.assertEqual(net.stats["of them left out in the last build"], 1)

    def test_on_in_the_bake(s): s.assertTrue(paths.CORNER_GUARD)
