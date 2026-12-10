"""The walking and riding network (tools/bake/paths.py) on a made-up neighbourhood: two residential streets crossing, a third
meeting one of them, a footpath mapped beside one stretch, a street with no footpath on one side, a zebra crossing, a shared
path that meets a street between its junctions, and a bus stop, all on ground rising 2% to the east. Needs numpy, shapely and
scipy, so it runs with the bake's Python (.geo/venv/bin/python -m unittest discover -s tools/bake/tests) and is skipped by a
Python without them."""
import collections, math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, Point, box
    import scipy  # noqa: F401
    import paths, ptile
    from conform import split_line
except ImportError:   # the standard library's Python, which tests/bake-python.test.ts may run
    paths = None

GRADE = 0.02
AREA_ORDER = ['residential', 'commercial', 'industrial', 'campus', 'aerodrome', 'railyard', 'cemetery', 'reserve', 'park', 'golf', 'wetland',
              'wood', 'scrub', 'grass', 'beach', 'rock', 'construction', 'parking', 'apron', 'plaza', 'track', 'pitch', 'playground', 'pool']   # bake.py's


def made_up():
    """A bake state (paths.state's shape) for the made-up neighbourhood."""
    road, ROADS = [], []
    def way(oid, pts, c, hw, name='', ow='', t=None, sw=''):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', name, '', ow, '', '', sw, hw, '', '', {}, (oid, t)))
        w = 9.0 if c == 5 else 1.8 if hw == 'footway' else 2.4
        ROADS.append((g, c, 0, w, False, 0, ow in ('yes', '1', '-1'), 2, name, False))
    way(1, [(-200, 0), (-150, 0), (0, 0), (100, 0), (200, 0)], 5, 'residential', 'A Street')
    way(2, [(0, -200), (0, 0), (0, 200)], 5, 'residential', 'B Street', t={'sidewalk:left': 'no', 'sidewalk:right': 'yes'})
    way(3, [(100, 0), (100, 60), (100, 150)], 5, 'residential', 'C Street')
    way(4, [(-190, -6.0), (-60, -6.0)], 8, 'footway', t={'footway': 'sidewalk'})                     # A Street's south footpath, mapped
    way(5, [(92, 60), (100, 60), (108, 60)], 8, 'footway', t={'footway': 'crossing', 'crossing': 'zebra'})
    way(6, [(-150, 120), (-150, 0)], 8, 'cycleway', t={'foot': 'yes', 'bicycle': 'designated'})       # a shared path to A Street
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    HG = np.tile((GRADE * (GX0 + np.arange(n) * CELL)).astype('f4'), (n, 1))
    return dict(road=road, sign=[], stop=[('platform', 50.0, -8.0, None, 'n9', {'highway': 'bus_stop', 'public_transport': 'platform'})],
                ROADS=ROADS, PROF={}, HG=HG, CELL=CELL, GX0=GX0, GN0=GN0, crossings=None, CROSS_DIR={},
                AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=AREA_ORDER, LIMIT=box(-300, -300, 300, 300),
                GEO=tempfile.mkdtemp(), WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def bake_links():
    paths.S = made_up(); tiles = paths.finish(paths.build())
    out = tempfile.mkdtemp(); os.makedirs(out + '/p')
    for (tx, ty), ls in tiles.items(): ptile.pack(f'{out}/p/{tx}_{ty}.bin', tx, ty, ls)
    return tiles, [L for f in sorted(os.listdir(out + '/p')) for L in ptile.unpack(f'{out}/p/{f}')]


def flat(L): return np.array(L['line'])[:, [0, 2]] * [1, -1]


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Network(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.tiles, c.L = bake_links()

    def test_ground_split_is_conform_split_line(s):
        paths.S = {'CELL': 2.0, 'GX0': -1000.0, 'GN0': -1000.0}; rng = np.random.default_rng(1)
        for _ in range(200):
            c = np.cumsum(rng.normal(0, 7, (rng.integers(2, 9), 2)), axis=0)
            a, own = paths.ground_split(c); b = split_line(c, 2.0, -1000.0, -1000.0)
            s.assertEqual(len(a), len(b)); s.assertTrue(np.allclose(a, b)); s.assertTrue(np.allclose(a[own], c))

    def test_tiles_read_back_as_written(s):
        s.assertEqual(sum(len(v) for v in s.tiles.values()), len(s.L))
        for (tx, ty), ls in s.tiles.items():
            for L in ls: s.assertEqual(ptile.tile_of(L['line']), (tx, ty))

    def test_footpaths_inferred_in_the_casing_where_none_is_mapped(s):
        # A Street is 9 m wide: its footpaths' middles 0.85 m beyond the kerb, 5.35 m from its middle, 1.7 m wide
        north = [L for L in s.L if L['kind'] == 'footpath' and L['mapped'] == 0 and abs(flat(L)[:, 1] - 5.35).max() < 0.05
                 and flat(L)[:, 0].min() > 5 and flat(L)[:, 0].max() < 95]
        s.assertTrue(north)
        for L in north: s.assertEqual(L['beside'], {'class': 5, 'side': 'left'}); s.assertEqual(L['width'], 1.75); s.assertTrue(L['walk'] and not L['ride'])   # 1.7 m in quarter metres
        # none beside the stretch where one is mapped (A Street's south side, -190 to -60), and the mapped one is there
        south = [L for L in s.L if L['kind'] == 'footpath' and L['mapped'] == 0 and np.all(np.abs(flat(L)[:, 1] + 5.35) < 0.05)]
        s.assertFalse([L for L in south if -170 < flat(L)[:, 0].mean() < -80])
        s.assertTrue([L for L in s.L if L['kind'] == 'footpath' and L['mapped'] == 2 and np.all(np.abs(flat(L)[:, 1] + 6) < 0.05)])

    def test_a_tag_says_where_a_street_has_no_footpath(s):
        # B Street runs north: sidewalk:left=no (west), sidewalk:right=yes (east, tagged)
        west = [L for L in s.L if L['kind'] == 'footpath' and np.all(np.abs(flat(L)[:, 0] + 5.35) < 0.05)]
        east = [L for L in s.L if L['kind'] == 'footpath' and np.all(np.abs(flat(L)[:, 0] - 5.35) < 0.05) and flat(L)[:, 1].max() > 20]
        s.assertFalse(west); s.assertTrue(east); s.assertTrue(all(L['mapped'] == 1 for L in east))
        # on the west side people walk on the street's edge, with the riders going north
        edge = [L for L in s.L if L['kind'] == 'street' and L['walk'] and len(L['line']) > 2 and np.all(np.abs(flat(L)[1:-1, 0] + 3.5) < 0.05)]
        s.assertTrue(edge); s.assertTrue(all(L['walk'] and L['ride'] and L['oneway'] for L in edge))
        for L in edge: s.assertGreater(flat(L)[-1, 1], flat(L)[0, 1])

    def test_riders_keep_left_one_way_and_meet_at_the_junction(s):
        east = [L for L in s.L if L['kind'] == 'street' and L['ride'] and np.all(np.abs(flat(L)[1:-1, 1] - 3.5) < 0.05) and len(L['line']) > 2]
        west = [L for L in s.L if L['kind'] == 'street' and L['ride'] and np.all(np.abs(flat(L)[1:-1, 1] + 3.5) < 0.05) and len(L['line']) > 2]
        s.assertTrue(east and west)
        for L in east: s.assertTrue(L['oneway']); s.assertGreater(flat(L)[-1, 0], flat(L)[0, 0])
        for L in west: s.assertTrue(L['oneway']); s.assertLess(flat(L)[-1, 0], flat(L)[0, 0])
        at0 = [(L['ends'][e], tuple(L['line'][-e][:3])) for L in s.L if L['ride'] for e in (0, 1) if np.hypot(*flat(L)[-e]) < 1e-6]
        s.assertGreaterEqual(len(at0), 8)   # four arms, two directions, each in and out of the junction's one node
        s.assertEqual(len(set(at0)), 1)

    def test_crossings(s):
        z = [L for L in s.L if L['kind'] == 'crossing' and L['mapped'] == 2]
        s.assertTrue(z); s.assertEqual({L['crossing'] for L in z}, {'marked'})
        implied = [L for L in s.L if L['kind'] == 'crossing' and L['mapped'] == 0]
        s.assertGreaterEqual(len(implied), 4); s.assertEqual({L['crossing'] for L in implied}, {'unmarked'})

    def test_walking_hangs_together(s):
        import paths_check
        from scipy.sparse.csgraph import connected_components
        G, ids = paths_check.network(s.L, 'walk'); n, lab = connected_components(G.M, directed=False)
        length = collections.Counter()
        for L in s.L:
            if L['walk']: length[lab[ids[(L['ends'][0], *L['line'][0][:3])]]] += L['line'][-1][3]
        s.assertGreater(max(length.values()) / sum(length.values()), 0.97)
        # the shared path joins A Street's riding links where it meets the street
        G, ids = paths_check.network(s.L, 'ride'); n, lab = connected_components(G.M, directed=False)
        shared = [L for L in s.L if L['kind'] == 'shared']; street = [L for L in s.L if L['kind'] == 'street']
        s.assertTrue(shared)
        s.assertEqual(lab[ids[(shared[0]['ends'][0], *shared[0]['line'][0][:3])]], lab[ids[(street[0]['ends'][0], *street[0]['line'][0][:3])]])

    def test_a_node_is_one_point(s):
        at = collections.defaultdict(set)
        for L in s.L:
            for e in (0, 1): at[L['ends'][e]].add(tuple(L['line'][-e][:3]))
        s.assertEqual([k for k, v in at.items() if len(v) > 1], [])
        for t, ls in s.tiles.items(): s.assertEqual(len({L['id'] for L in ls}), len(ls))

    def test_heights_lie_on_the_ground(s):
        for L in s.L:
            p = np.array(L['line']); want = np.ceil(GRADE * p[:, 0] * 16 - 1e-6) / 16
            s.assertLess(np.abs(p[:, 1] - want).max(), paths.TOL + 1 / 16, L['kind'])
        a = [L for L in s.L if L['kind'] == 'street' and np.all(np.abs(flat(L)[1:-1, 1] - 3.5) < 0.05) and L['line'][-1][3] > 50]
        s.assertTrue(a); s.assertAlmostEqual(a[0]['grade'], 2, delta=1)

    def test_a_stop_is_a_node(s):
        s.assertTrue([L for L in s.L if 'stop' in L['nodes']])

    def test_every_link_has_a_placeholder_week(s):
        for L in s.L:
            for m, k in (('walk', 'walkWeek'), ('ride', 'rideWeek')):
                w = L[k]; s.assertEqual((w['basis'], w['class'], w['tide'], w['source']), ('representative', 0, 128, 0))
                want = paths.DEFAULT_WEEK.get((m, L['kind']), (0,) * 6)[paths.LAND.index('residential')] if L[m] else 0
                s.assertEqual(w['volume'], ptile.volume_code(want), (m, L['kind']))

    def test_a_second_bake_gives_the_same_ids_and_keys(s):
        _, again = bake_links()
        s.assertEqual(sorted((L['id'], *L['ends']) for L in s.L), sorted((L['id'], *L['ends']) for L in again))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Malls(unittest.TestCase):
    """widen_malls on a made-up mall: 20 m wide and 200 m long between two streets, its way mapped 5 m west of its middle."""
    def run_malls(s, peds, extra=()):
        paths.S = {'AREAS': [(box(-10, 0, 10, 200), 'plaza'), (box(-300, -300, 300, 300), 'residential')]}
        ways = [np.array([[-50.0, 0], [-5, 0], [0, 0], [50, 0]]), np.array([[-50.0, 200], [-5, 200], [0, 200], [50, 200]])]
        MP = [dict(hw='pedestrian', co=np.array(c, float), width=5.0) for c in peds] + [dict(hw='footway', co=np.array(c, float), width=1.8) for c in extra]
        paths.widen_malls(ways, MP); return MP

    def test_a_mall_way_runs_down_the_middle_with_the_mall_s_width(s):
        m, arcade = s.run_malls([[[-5, 0], [-5, 100], [-5, 200]]], [[[-5, 100], [-40, 100]]])
        s.assertAlmostEqual(m['width'], 20, delta=0.5)
        mid = m['co'][np.abs(m['co'][:, 1] - 100) < 1e-6]
        s.assertEqual(len(mid), 1); s.assertAlmostEqual(mid[0][0], 0, delta=0.5)
        s.assertEqual(m['co'][0].tolist(), [-5, 0]); s.assertEqual(m['co'][-1].tolist(), [-5, 200])   # where it meets the streets
        s.assertTrue(np.all(np.abs(m['co'][(m['co'][:, 1] > 15) & (m['co'][:, 1] < 185), 0]) < 0.5))
        s.assertEqual(arcade['co'][0].tolist(), mid[0].tolist())   # the arcade that meets it moves with it
        s.assertEqual(arcade['co'][-1].tolist(), [-40, 100])

    def test_two_ways_down_one_mall_keep_their_places_and_share_it(s):
        a, b = s.run_malls([[[-5, 0], [-5, 200]], [[5, 0], [5, 200]]])
        s.assertEqual(a['co'].tolist(), [[-5, 0], [-5, 200]]); s.assertEqual(b['co'].tolist(), [[5, 0], [5, 200]])
        s.assertAlmostEqual(a['width'], 10, delta=0.5); s.assertAlmostEqual(b['width'], 10, delta=0.5)

    def test_a_way_across_a_mall_and_one_with_no_area_keep_their_places_and_widths(s):
        a, b = s.run_malls([[[-10, 50], [10, 50]], [[100, 0], [100, 200]]])
        s.assertEqual(a['co'].tolist(), [[-10, 50], [10, 50]]); s.assertEqual(a['width'], 5.0)
        s.assertEqual(b['co'].tolist(), [[100, 0], [100, 200]]); s.assertEqual(b['width'], 5.0)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Stations(unittest.TestCase):
    """place_stations on two links whose start nodes share a key 500 m apart, and two stops as near as each other to a place."""
    def entry(s, kind, x, n, entrances=()):
        import geo
        ll = lambda x, n: dict(zip(('lon', 'lat'), (float(v) for v in geo.inv(x, n))))
        return dict(id=f'{kind}{x}', kind=kind, feeds=[], entrances=[ll(*e) for e in entrances], **ll(x, n))

    def place(s, links, entries):
        return paths.place_stations(entries, *paths.walk_nodes({(0, 0): links}), {})[0]

    def test_a_node_is_its_key_and_its_point(s):
        links = [dict(walk=True, ends=[7, 8], line=[[0, 0, 0, 0], [10, 0, 0, 10]], nodes=['station', None]),
                 dict(walk=True, ends=[7, 9], line=[[500, 0, -500, 0], [510, 0, -500, 10]], nodes=[None, None])]
        rows = s.place(links, [s.entry('station', 500, 600, [(502, 500)]), s.entry('station', 0, 100, [(3, 0)])])
        s.assertEqual(rows, [{'id': 'station500', 'nodes': [7]}, {'id': 'station0', 'nodes': [7]}])

    def test_the_nodes_found_do_not_hang_on_the_order_they_came_in(s):
        links = [dict(walk=True, ends=[30, 31], line=[[10, 0, 0, 0], [20, 0, 0, 10]], nodes=['stop', None]),
                 dict(walk=True, ends=[20, 21], line=[[-10, 0, 0, 0], [-20, 0, 0, 10]], nodes=['stop', None])]
        es = [s.entry('stop', 0, 0), s.entry('station', 0, 5, [(0, 0)])]
        a, b = s.place(links, es), s.place(links[::-1], es)
        s.assertEqual(a, b); s.assertEqual(a[0]['nodes'], [20, 30])   # both stops within reach of the place, nearer first
        s.assertEqual(a[1]['nodes'], [20])   # no station marked: the nearest walking node, the smaller key of two as near

    def test_the_nodes_listed_are_marked(s):
        links = [dict(walk=True, ends=[7, 8], line=[[0, 0, 0, 0], [10, 0, 0, 10]], nodes=[None, None]),
                 dict(walk=True, ends=[8, 9], line=[[10, 0, 0, 0], [20, 0, 0, 10]], nodes=[None, 'stop'])]
        es = [s.entry('station', 0, 100, [(1, 0)]), s.entry('stop', -20, 0), s.entry('stop', 30, 0)]
        keys, xy, kind = paths.walk_nodes({(0, 0): links})
        rows, _, at = paths.place_stations(es, keys, xy, kind, {})
        s.assertEqual([r['nodes'] for r in rows], [[7], [7], [9]])
        want, rep = paths.marks(rows, at, keys, xy, kind)
        s.assertEqual(want, {(7, 0, 0): 'station'})   # a station's and a stop group's: the station's; the marked stop stays a stop
        s.assertEqual(rep['listed nodes: listed by entries of two kinds station and stop'], 1)
        paths.MARKS.clear(); paths.MARKS.update(want)
        s.assertEqual(paths.mark({(0, 0): links}), 1)
        s.assertEqual([L['nodes'] for L in links], [['station', None], [None, 'stop']])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class AttachEnds(unittest.TestCase):
    """attach_ends on a footpath with two long mapped paths beside it, within 0.3 m of both its ends."""
    def ends(s, others):
        from unittest import mock
        net = paths.Net()
        net.add([(0, -10), (0, 0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 1))
        for x, n in others: net.add([(x, -50), (x, 50)], paths.attrs('path', True, False, 2), ('g',), ('w', n, 0, 0))
        with mock.patch.object(paths, 'log', lambda *a: None): paths.attach_ends(net, 0.3)
        return [tuple(np.round(net.lines[0].c[e], 3)) for e in (0, -1)], {L.src[1]: len(L.splits) for L in net.lines[1:]}

    def test_the_nearer_line_whatever_the_order(s):
        a, b = s.ends([(0.25, 1), (0.1, 2)]), s.ends([(0.1, 2), (0.25, 1)])
        s.assertEqual(a, b); s.assertEqual(a[0], [(0.1, -10.0), (0.1, 0.0)]); s.assertEqual(a[1], {1: 0, 2: 2})

    def test_of_two_as_near_the_smaller_key(s):
        a, b = s.ends([(0.2, 1), (-0.2, 2)]), s.ends([(-0.2, 2), (0.2, 1)])
        s.assertEqual(a, b); s.assertEqual(a[0], [(-0.2, -10.0), (-0.2, 0.0)])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class EndsOnLine(unittest.TestCase):
    """An implied crossing whose end the bake puts on a slanted footpath's line, 1 m past the footpath's end on the other side
    (as `kerb_point` does): exact arithmetic finds the end off the line, so `node_crossings` does not cut the footpath there.
    ENDS_ON_LINE: `attach_ends` cuts it, as it would an end 0.1 mm or more off; off, as before, it does not."""
    def run_(s, on, also_cut=False):
        from unittest import mock
        F = np.array([(0.0, 0.0), (30.3, 7.1), (61.7, 9.9)]); p = paths.at(F, paths.cum(F), 11.0)[0]
        s.assertFalse(shapely.Point(p).intersects(shapely.LineString(F)))   # the case: on the line to 1e-15 m, yet not on it
        q = next(p + v for v in ((2.4, -10.4), (-2.4, 10.4)) if not shapely.LineString([p + v, p]).intersects(shapely.LineString(F)))
        net = paths.Net()   # the crossing comes from the side its end lies on, so it meets the footpath nowhere by exact arithmetic
        net.add(F, paths.attrs('footpath', True, False, 0), ('g',), ('f', 1, 1, 0))
        net.add([q, p], paths.attrs('crossing', True, False, 0), ('g',), ('x', 2, 6, 0))
        if also_cut: net.split(0, tuple(p))
        with mock.patch.object(paths, 'ENDS_ON_LINE', on), mock.patch.object(paths, 'log', lambda *a: None):
            paths.node_crossings(net); paths.attach_ends(net, 0.3)
        return net

    def test_on_the_footpath_is_cut_where_the_crossing_ends(s):
        net = s.run_(True)
        s.assertEqual(len(net.lines[0].splits), 1)
        s.assertLess(math.dist(net.lines[0].splits[0][1], net.lines[1].c[-1]), 1e-6)

    def test_off_as_before(s):
        s.assertEqual(len(s.run_(False).lines[0].splits), 0)

    def test_not_cut_twice(s):
        s.assertEqual(len(s.run_(True, also_cut=True).lines[0].splits), 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class CoverInsideTheKerb(unittest.TestCase):
    """A footway mapped 2 m inside A Street's north kerb, east of C Street (120 to 190 m east): the bake takes it for the
    street's footpath there and infers none beside it. A Street's south side there, and C Street, with no footway mapped,
    keep the footpaths the bake infers."""
    @classmethod
    def setUpClass(c):
        S = made_up(); g = LineString([(120, 2.5), (190, 2.5)])
        S['road'].append((g, 8, False, False, False, '0', '', '', '', '', '', '', 'footway', '', '', {}, (7, {'footway': 'sidewalk'})))
        S['ROADS'].append((g, 8, 0, 1.8, False, 0, False, 2, '', False))
        paths.S = S; c.L = [L for ls in paths.finish(paths.build()).values() for L in ls]

    def inferred(s, along, at, lo, hi):   # the bake's footpaths along x (0) or y (1), at that distance across, between lo and hi
        return [L for L in s.L if L['kind'] == 'footpath' and L['mapped'] == 0 and np.all(np.abs(flat(L)[:, 1 - along] - at) < 0.05)
                and lo < flat(L)[:, along].mean() < hi]

    def test_a_footway_mapped_inside_the_kerb_is_the_footpath(s):
        s.assertFalse(s.inferred(0, 5.35, 130, 180))
        s.assertTrue([L for L in s.L if L['kind'] == 'footpath' and L['mapped'] == 2 and np.all(np.abs(flat(L)[:, 1] - 2.5) < 0.05)])

    def test_a_street_with_none_mapped_keeps_its_own(s):
        s.assertTrue(s.inferred(0, -5.35, 130, 180))                                       # the other side of A Street
        s.assertTrue(s.inferred(1, 105.35, 20, 140)); s.assertTrue(s.inferred(1, 94.65, 20, 140))   # both sides of C Street


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PushGaps(unittest.TestCase):
    """push_gaps on made-up links: a cycleway and a street joined by 18 m of footway, crossing and footpath; two riding links
    40 m apart; a flight of steps 10 m long off the street's far end; and a node whose key repeats at another point."""
    def run_on(s, steps=True):
        from unittest import mock
        def L(i, kind, ride, pts, ends):
            return dict(id=i, kind=kind, walk=kind != 'cycleway', ride=ride, mapped=2, ends=list(ends), nodes=[None, None],
                        line=np.array([(x, 0.0, -y) for x, y in pts]), rideWeek=paths.week('ride', kind, 0, ride))
        links = [L(1, 'cycleway', True, [(-100, 0), (0, 0)], (1, 2)), L(2, 'path', False, [(0, 0), (6, 0)], (2, 3)),
                 L(3, 'crossing', False, [(6, 0), (12, 0)], (3, 4)), L(4, 'footpath', False, [(12, 0), (18, 0)], (4, 5)),
                 L(5, 'street', True, [(18, 0), (100, 0)], (5, 6)), L(6, 'steps', False, [(100, 0), (100, 10)], (6, 20)),
                 L(7, 'street', True, [(-100, 50), (0, 50)], (10, 11)), L(8, 'path', False, [(0, 50), (20, 50)], (11, 12)),
                 L(9, 'path', False, [(20, 50), (40, 50)], (12, 13)), L(10, 'street', True, [(40, 50), (140, 50)], (13, 14)),
                 # key 2 again, far from the cycleway's end: not the same node, so not a riding node
                 L(11, 'path', False, [(0, -200), (10, -200)], (2, 30))]
        tiles = {(0, 0): links[:6], (0, 1): links[6:]}
        with mock.patch.object(paths, 'log', lambda *a: None), mock.patch.object(paths, 'PUSH_STEPS', steps):
            rep = paths.push_gaps(tiles)
        return {k['id'] for k in links if k.get('push')}, links, rep

    def test_opens_a_walk_of_thirty_metres_between_riding_links_and_no_longer_one(s):
        opened, links, rep = s.run_on()
        s.assertEqual(opened, {2, 3, 4, 6})   # the 18 m between the cycleway and the street, and the steps off the street's end
        for k in links:
            if k['id'] in opened: s.assertTrue(k['walk'] and k['ride'] and k['push'], k['id']); s.assertEqual(k['rideWeek']['volume'], 0)
        s.assertEqual(rep['links opened'], 4); s.assertEqual(rep['by kind (links, km)']['crossing'], (1, 0.01))
        s.assertEqual(rep['riding dead ends where walking goes on, before and after'], (5, 2))   # the 40 m gap's two ends remain

    def test_leaves_steps_shut_when_told_to(s):
        s.assertEqual(s.run_on(steps=False)[0], {2, 3, 4})

    def test_packs_into_a_tile_that_reads_back_the_bit(s):
        _, links, _ = s.run_on()
        k = dict(links[2], crossing='marked', walkWeek=paths.week('walk', 'crossing', 0, True))
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, [k]); got = ptile.unpack(os.path.join(d, '0_0.bin.gz'))[0]
        s.assertEqual((got['walk'], got['ride'], got['push']), (True, True, True))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class MotorOnly(unittest.TestCase):
    """Motorways OpenStreetMap opens to riders (bicycle=yes), as at the Cahill Expressway: an on-ramp from C Street's north
    end onto a motorway the State's bicycle network calls Vehicle (motor) Only; another motorway the State gives riders an
    emergency stopping lane along, but for 60 m in its middle where a ramp would merge; and a trunk road the State also calls
    Vehicle (motor) Only, a name it gives streets riders may use (King Street, Newtown). The first motorway and the ramp that
    leads only onto it carry no riders; the others keep them."""
    @classmethod
    def setUpClass(c):
        import pickle
        S = made_up()
        def way(oid, pts, cls, hw, link, t, w):
            g = LineString(pts)
            S['road'].append((g, cls, link, False, False, '0', '', '', 'yes' if cls == 0 else '', '', '', '', hw, '', '', {}, (oid, t)))
            S['ROADS'].append((g, cls, 0, w, link, 0, cls == 0, 2, '', False))
        mwy = {'bicycle': 'yes', 'cycleway': 'shoulder', 'oneway': 'yes'}
        way(30, [(100, 150), (100, 190), (100, 230)], 0, 'motorway_link', True, {'bicycle': 'yes', 'cycleway': 'shared_lane', 'oneway': 'yes'}, 4.0)
        way(31, [(100, 230), (180, 230), (260, 230)], 0, 'motorway', False, mwy, 7.4)
        way(32, [(-260, 230), (-210, 230), (-160, 230)], 0, 'motorway', False, mwy, 7.4)
        way(33, [(-160, 230), (-100, 230)], 0, 'motorway', False, mwy, 7.4)
        way(34, [(-100, 230), (-70, 230), (-40, 230)], 0, 'motorway', False, mwy, 7.4)
        way(35, [(60, -250), (160, -250), (260, -250)], 1, 'trunk', False, {}, 14.0)
        line = lambda what, pts: dict(c=np.array(pts, float), what=what, infra='Road', oneway='No', oid=None, dir=None)
        os.makedirs(S['GEO'] + '/paths', exist_ok=True)
        with open(S['GEO'] + '/paths/bike.pkl', 'wb') as f:
            pickle.dump(dict(source='made up', feats=[line('Vehicle (motor) Only', [(98, 233), (262, 233)]),
                                                       line('Emergency Stopping Lane', [(-262, 233), (-160, 233)]),
                                                       line('Vehicle (motor) Only', [(-160, 233), (-100, 233)]),
                                                       line('Emergency Stopping Lane', [(-100, 233), (-38, 233)]),
                                                       line('Vehicle (motor) Only', [(58, -250), (262, -250)])]), f)
        paths.S = S; c.L = [L for ls in paths.finish(paths.build()).values() for L in ls]

    def riding(s, cls, x, y):   # riding links on a carriageway of this class that pass within 8 m of the point (its middle)
        p = shapely.points(x, y)
        return [L for L in s.L if L['ride'] and (L['beside'] or {}).get('class') == cls and shapely.distance(LineString(flat(L)), p) < 8]

    def test_a_motorway_the_state_calls_motor_only_carries_no_riders(s):
        s.assertFalse(s.riding(0, 180, 230)); s.assertFalse(s.riding(0, 240, 230))

    def test_a_ramp_that_leads_only_onto_it_carries_none(s):
        s.assertFalse(s.riding(0, 100, 170)); s.assertFalse(s.riding(0, 100, 210))

    def test_a_motorway_with_the_states_shoulder_keeps_its_riders(s):
        s.assertTrue(s.riding(0, -210, 230)); s.assertTrue(s.riding(0, -70, 230))

    def test_a_short_break_in_the_states_shoulder_keeps_its_riders(s):
        s.assertTrue(s.riding(0, -130, 230))

    def test_a_trunk_road_the_state_calls_motor_only_keeps_its_riders(s):
        s.assertTrue(s.riding(1, 160, -250))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class TunnelWalk(unittest.TestCase):
    """Service roads with no footpath tags, which people walk on the edge of in the open: a car park's ramp in a tunnel
    (Eastland's, Westfield Doncaster's), and one tagged tunnel=covered; a laneway through a building (tunnel=building_passage);
    a ramp in a tunnel tagged foot=yes, and one tagged sidewalk=no; a lane in the open; and a tunnel tag of a value the rule
    does not know (building=passage, a misspelling Sydney has three of). The two ramps carry riders and no walkers; the others
    keep their walkers."""
    @classmethod
    def setUpClass(c):
        S = made_up()
        def way(oid, y, t, tunnel=True):
            g = LineString([(-250, y), (-200, y), (-150, y)])
            S['road'].append((g, 6, False, False, tunnel, '-1' if tunnel else '0', '', '', '', '', '', '', 'service', '', '', {}, (oid, t)))
            S['ROADS'].append((g, 6, 0, 5.0, False, 0, False, 2, '', False))
        way(40, -250, {'tunnel': 'yes'}); way(41, -230, {'tunnel': 'covered'}); way(42, -210, {'tunnel': 'building_passage'})
        way(43, -190, {'tunnel': 'yes', 'foot': 'yes'}); way(44, -170, {'tunnel': 'yes', 'sidewalk': 'no'}); way(45, -150, {}, tunnel=False)
        way(46, -270, {'tunnel': 'building=passage'})
        paths.S = S; c.L = [L for ls in paths.finish(paths.build()).values() for L in ls]

    def along(s, y):   # the links on the service road at y (its riding links, 1.5 m in from each edge)
        return [L for L in s.L if (L['beside'] or {}).get('class') == 6 and np.all(np.abs(flat(L)[:, 1] - y) < 3) and flat(L)[:, 0].max() < -140]

    def test_a_ramp_in_a_tunnel_carries_riders_and_no_walkers(s):
        for y in (-250, -230):
            ls = s.along(y); s.assertTrue(ls, y)
            s.assertTrue(all(L['ride'] and not L['walk'] for L in ls), y)

    def test_a_laneway_through_a_building_keeps_its_walkers(s):
        s.assertTrue(s.along(-210)); s.assertTrue(all(L['walk'] for L in s.along(-210)))

    def test_a_tunnel_tagged_for_walkers_keeps_them(s):
        for y in (-190, -170): s.assertTrue(s.along(y)); s.assertTrue(all(L['walk'] for L in s.along(y)), y)

    def test_a_lane_in_the_open_keeps_its_walkers(s):
        s.assertTrue(s.along(-150)); s.assertTrue(all(L['walk'] for L in s.along(-150)))

    def test_a_tunnel_tag_the_rule_does_not_know_keeps_its_walkers(s):
        s.assertTrue(s.along(-270)); s.assertTrue(all(L['walk'] for L in s.along(-270)))


def drives(share=None):
    """The made-up neighbourhood with five service drives in the open, 120 m long, each with a footway mapped 6 m north of it
    and footways going on west and east from its ends: at y -160 the footway beside runs its whole length and meets the
    drive at both ends; at -200 it meets the west end and stops 10 m short of the east one; at -240 the drive is tagged
    foot=yes and at -220 sidewalk=no; at -280 the footway runs beside the western 40% of it. East of B Street, at y -250, a
    passage under a building (way 301, x 100 to 160) joins two drives tagged sidewalk=no (300 and 302, 40 m each), as Harkeith
    Street's does: a footway runs 6 m north of the three and meets the chain only at its far ends, where footways go on. At
    y -120 a drive goes on past a piece of it with a footway beside (311, x 100 to 130, between 310 and 312, 40 m each): the
    footway runs 6 m north from x 80 to 150, its ends joined to the drive's edges as loose ends are, and the drive ends at
    x 170. At y -60 a drive has its footway 10 m north beyond a building, and at y -30 one tagged level=1 has a footway
    tagged level=0 6 m north of it. -> (links, unwalk_beside's report with the two tests' in 'tests'), with BESIDE_SHARE
    set to share for the run if given."""
    S = made_up()
    def road(oid, pts, c, hw, t):
        g = LineString(pts)
        S['road'].append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        S['ROADS'].append((g, c, 0, 5.0 if c == 6 else 1.8, False, 0, False, 2, '', False))
    def drive(oid, y, t=None, beside=(-260, -140), east=True):
        road(oid, [(-260, y), (-200, y), (-140, y)], 6, 'service', t or {})
        road(oid + 1, [(beside[0], y + 6), (beside[1], y + 6)], 8, 'footway', {'footway': 'sidewalk'})
        road(oid + 2, [(-260, y), (-260, y + 6)], 8, 'footway', {})
        if east: road(oid + 3, [(-140, y), (-140, y + 6)], 8, 'footway', {})
        road(oid + 4, [(-280, y), (-260, y)], 8, 'footway', {}); road(oid + 5, [(-140, y), (-120, y)], 8, 'footway', {})
    drive(50, -160); drive(60, -200, beside=(-260, -150), east=False); drive(70, -240, {'foot': 'yes'})
    drive(90, -220, {'sidewalk': 'no'}); drive(80, -280, beside=(-260, -212))
    road(300, [(60, -250), (100, -250)], 6, 'service', {'sidewalk': 'no'})
    road(301, [(100, -250), (160, -250)], 6, 'service', {'tunnel': 'building_passage'})
    road(302, [(160, -250), (200, -250)], 6, 'service', {'sidewalk': 'no'})
    road(303, [(60, -250), (60, -244), (100, -244), (160, -244), (200, -244), (200, -250)], 8, 'footway', {})
    road(304, [(40, -250), (60, -250)], 8, 'footway', {}); road(305, [(200, -250), (220, -250)], 8, 'footway', {})
    road(310, [(60, -120), (100, -120)], 6, 'service', {}); road(311, [(100, -120), (130, -120)], 6, 'service', {})
    road(312, [(130, -120), (170, -120)], 6, 'service', {}); road(318, [(40, -120), (60, -120)], 8, 'footway', {})
    road(316, [(80, -114), (100, -114), (130, -114), (150, -114)], 8, 'footway', {})
    road(320, [(60, -60), (120, -60)], 6, 'service', {}); road(321, [(60, -50), (120, -50)], 8, 'footway', {})
    road(330, [(150, -30), (200, -30)], 6, 'service', {'level': '1'}); road(331, [(150, -24), (200, -24)], 8, 'footway', {'level': '0'})
    S['BLD'] = [box(60, -56, 120, -53)]
    old = paths.BESIDE_SHARE
    if share is not None: paths.BESIDE_SHARE = share
    try:
        paths.S = S; net = paths.build(); tiles = paths.finish(net); rep = dict(net.report['beside'], tests=net.report['beside tests'])
    finally: paths.BESIDE_SHARE = old
    return [L for ls in tiles.values() for L in ls], rep


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class FootwayBeside(unittest.TestCase):
    """A service drive with a mapped footway beside it, which people walk instead of the drive's edge (`footway_beside`,
    `unwalk_beside`): its edges lose their walkers where the walks between the places they join stay as they were, near
    enough, and keep them where the footway is no substitute, or the drive is tagged for walkers, or the footway runs beside
    too little of it."""
    @classmethod
    def setUpClass(c):
        c.L, c.rep = drives(); c.off, _ = drives(share=2.0)

    def along(s, y, L=None):   # the riding links on the drive at y
        return [l for l in (L or s.L) if (l['beside'] or {}).get('class') == 6 and np.all(np.abs(flat(l)[:, 1] - y) < 3)
                and flat(l)[:, 0].min() > -261 and flat(l)[:, 0].max() < -139]

    def test_a_drive_with_a_footway_beside_it_is_ridden_not_walked(s):
        ls = s.along(-160); s.assertTrue(ls)
        s.assertTrue(all(L['ride'] and not L['walk'] for L in ls))
        s.assertTrue([L for L in s.L if L['kind'] == 'footpath' and L['walk'] and np.all(np.abs(flat(L)[:, 1] + 154) < 0.05)])
        s.assertEqual(sorted(d[1] for d in s.rep['dropped'] if d[0] == 50), [3, 4])

    def test_a_footway_that_never_meets_the_far_end_is_no_substitute(s):
        # one edge goes, the other is all that reaches the footway going on east: without it that would be a dead end
        s.assertTrue(any(L['walk'] for L in s.along(-200)))
        s.assertEqual([k[2] for k in s.rep['kept'] if k[0] == 60], ['a dead end without it'])

    def test_a_drive_tagged_for_walkers_keeps_them(s):
        for y in (-240, -220): s.assertTrue(s.along(y)); s.assertTrue(all(L['walk'] for L in s.along(y)), y)

    def test_a_passage_between_two_drives_is_walked_on_the_footway_joined_at_its_mouths(s):
        # its ends would leave the drives' edges dead ends: each is joined to the footway, 4.5 and 7.5 m off
        s.assertEqual(sorted((d[1], d[2]) for d in s.rep['dropped'] if d[0] == 301), [(3, True), (4, True)])
        ls = [L for L in s.L if L['src'][0] == 'r' and L['src'][1] == 301]
        s.assertTrue(ls); s.assertTrue(all(L['ride'] and not L['walk'] for L in ls))
        s.assertTrue(all(L['walk'] for L in s.L if L['src'][0] == 'r' and L['src'][1] in (300, 302)))
        js = sorted(round(j[4], 1) for j in s.rep['joins'] if j[0] == 301)
        s.assertEqual(js, [4.5, 4.5, 7.5, 7.5])
        s.assertTrue(all(L['walk'] and not L['ride'] and L['kind'] == 'path' for L in s.L if L['src'][0] == 'b' and L['src'][1] == 301))

    def test_no_dead_end_is_left_and_no_walk_is_much_longer(s):
        # end to end, against the network with the rule off: no node with two or more walking links keeps one, and from
        # every end of a link no longer walked, the walk to every node that was within BESIDE_REACH is at most BESIDE_DETOUR longer
        import heapq
        def graph(ls):
            adj = collections.defaultdict(list)
            for L in ls:
                if L['walk']: m = float(ptile.along(L['line'])[-1]); adj[L['ends'][0]].append((L['ends'][1], m)); adj[L['ends'][1]].append((L['ends'][0], m))
            return adj
        def reach(adj, u0, cut):
            dist = {u0: 0.0}; h = [(0.0, u0)]
            while h:
                d, u = heapq.heappop(h)
                if d > dist[u]: continue
                for v, m in adj[u]:
                    if d + m <= cut and d + m < dist.get(v, 1e18): dist[v] = d + m; heapq.heappush(h, (d + m, v))
            return dist
        B, A = graph(s.off), graph(s.L)
        pairs = {(min(L['ends']), max(L['ends'])) for L in s.L if L['walk']}
        closed = [L for L in s.off if L['walk'] and (min(L['ends']), max(L['ends'])) not in pairs]
        s.assertTrue(closed)
        s.assertEqual([u for u in B if len(B[u]) >= 2 and len(A.get(u, ())) == 1], [])
        worst = 0.0
        for u in {e for L in closed for e in L['ends'] if A.get(e)}:
            d0, d1 = reach(B, u, paths.BESIDE_REACH), reach(A, u, paths.BESIDE_REACH + 100)
            worst = max([worst] + [d1.get(x, 1e9) - a for x, a in d0.items() if A.get(x)])
        s.assertLessEqual(worst, paths.BESIDE_DETOUR + 0.5)

    def test_a_drive_that_goes_on_past_the_piece_dropped_is_joined_to_the_footway_there(s):
        s.assertEqual(sorted(d[1] for d in s.rep['dropped'] if d[0] == 311), [3, 4])
        s.assertFalse([d for d in s.rep['dropped'] if d[0] in (310, 312)])
        s.assertEqual(len([j for j in s.rep['joins'] if j[0] == 311]), 4)
        s.assertTrue(all(L['walk'] for L in s.L if L['src'][0] == 'r' and L['src'][1] in (310, 312)))

    def test_a_dead_end_is_a_node_its_links_lead_from_to_one_node(s):
        # a piece drawn twice (twins, 3 cm apart) from (0, 0) to (10, 0), and a line on to (20, 0): with the line on gone, (10, 0)
        # is a dead end though two links stay at it
        net = paths.Net()
        net.add([(0.0, 0.0), (10.0, 0.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 1, 0, 0))
        net.add([(0.0, 0.0), (5.0, 0.03), (10.0, 0.0)], paths.attrs('street', True, True, 0), ('g',), ('r', 2, 3, 0))
        net.add([(10.0, 0.0), (20.0, 0.0)], paths.attrs('street', True, True, 0), ('g',), ('r', 3, 3, 0))
        g = paths.WalkGraph(net); u = int(np.argmin(np.hypot(*(g.XY - [10.0, 0.0]).T)))
        ks = g.at(u); s.assertEqual(len(ks), 3); s.assertEqual(len(paths.far_ends(g, u, ks)), 2)
        twins = [k for k in ks if g.LINE[k] in (0, 1)]; s.assertEqual(len(twins), 2); s.assertEqual(len(paths.far_ends(g, u, twins)), 1)

    def test_a_footway_beyond_a_building_is_not_beside(s):
        s.assertEqual(s.rep['tests']['a building between'], [320])
        ls = [L for L in s.L if L['src'][0] == 'r' and L['src'][1] == 320]; s.assertTrue(ls); s.assertTrue(all(L['walk'] for L in ls))

    def test_a_footway_at_another_level_is_not_beside(s):
        s.assertEqual(s.rep['tests']['a level or layer apart'], [330])
        ls = [L for L in s.L if L['src'][0] == 'r' and L['src'][1] == 330]; s.assertTrue(ls); s.assertTrue(all(L['walk'] for L in ls))

    def test_a_footway_beside_too_little_of_it_leaves_its_walkers(s):
        s.assertTrue(s.along(-280)); s.assertTrue(all(L['walk'] for L in s.along(-280)))

    def test_only_the_walking_changes_but_for_the_joins(s):
        on = {(L['id'], tuple(L['ends'])): L for L in s.L}; off = {(L['id'], tuple(L['ends'])): L for L in s.off}
        met = {L['src'] for L in s.off if (L['id'], tuple(L['ends'])) not in on}   # the lines a join cuts
        s.assertTrue(met); s.assertTrue(all(src[0] in paths.JOIN_TO for src in met))
        s.assertTrue(all(on[k]['src'][0] == 'b' or on[k]['src'] in met for k in set(on) - set(off)))
        both = set(on) & set(off)
        changed = {k for k in both if (on[k]['walk'], on[k]['ride']) != (off[k]['walk'], off[k]['ride'])}
        s.assertTrue(changed)
        s.assertTrue(all(off[k]['walk'] and not on[k]['walk'] and on[k]['ride'] == off[k]['ride'] for k in changed))
        s.assertTrue(all(L['walk'] or L['ride'] for L in s.L))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class RuleGraph(unittest.TestCase):
    """The walking network as `unwalk_beside` judges it (WalkGraph) has the links `finish` will draw, so that a node it leaves
    with one walking link is a dead end it sees: found in Sydney's bake, where six were not."""
    @staticmethod
    def net(*lines):   # lines: (src, points, split points)
        net = paths.Net()
        for src, c, splits in lines:
            i = net.add(c, paths.attrs('footpath', True, src[0] == 'r', 0), ('g',), src)
            for p in splits: net.split(i, p)
        return net

    @staticmethod
    def node(g, p): return int(np.argmin(np.hypot(*(g.XY[:g.nn] - p).T)))

    def test_a_piece_shorter_than_snap_is_no_link(s):
        # a line cut 7 cm from its end: finish draws nothing of the 7 cm, its two ends being one node
        net = s.net((('w', 1, 0, 0), [(0, 0), (10, 0)], [(9.93, 0)]), (('w', 2, 0, 0), [(10, 0), (10, 10)], []))
        g = paths.WalkGraph(net); u = s.node(g, (10, 0))
        s.assertEqual(g.deg0[u], 2); s.assertEqual(len(g.at(u)), 2)
        s.assertEqual(sorted(round(g.LEN[k], 2) for k in g.at(u)), [9.93, 10.0])

    def test_a_join_never_meets_a_line_the_node_is_on(s):
        # two footways meet 3 cm apart, one node: a join from it goes to the third, 5 m off, not 3 cm to the other
        net = s.net((('w', 1, 0, 0), [(0, 0), (10, 0)], []), (('w', 2, 0, 0), [(10.03, 0), (20, 0)], []),
                    (('w', 3, 0, 0), [(10, 5), (20, 5)], []))
        g = paths.WalkGraph(net); u = s.node(g, (10, 0)); s.assertEqual(len(g.at(u)), 2)
        join, _ = paths.joiner(net, g, [], [], None)
        j = join(u, g.at(u)[0], paths.LOOSE)
        s.assertEqual(net.lines[j[0]].src[1], 3); s.assertAlmostEqual(j[3], 5.0, 2)

    def test_a_join_never_goes_where_the_link_left_goes(s):
        # the node is left with a footway 1 m long to a path that crosses it there: a join to that crossing point would be
        # the same dead end, so it goes to the path 4 m off
        net = s.net((('w', 1, 0, 0), [(0, 0), (1, 0)], []), (('w', 2, 0, 0), [(1, -5), (1, 5)], [(1, 0)]),
                    (('w', 3, 0, 0), [(0, 4), (-10, 4)], []))
        g = paths.WalkGraph(net); u = s.node(g, (0, 0))
        join, _ = paths.joiner(net, g, [], [], None)
        j = join(u, g.at(u)[0], paths.LOOSE)
        s.assertEqual(net.lines[j[0]].src[1], 3); s.assertAlmostEqual(j[3], 4.0, 2)

    def test_a_join_may_leave_the_building_over_a_passages_mouth_but_never_cross_one(s):
        # the node stands 1.3 m inside the outline of the building its way runs under, as Harkeith Street's passage's mouth
        # does: the join out east to the path 8 m off is laid; with a building 3 m deep between, it goes north instead
        def joined(bld):
            net = s.net((('w', 1, 0, 0), [(-10, 0), (0, 0)], []), (('w', 2, 0, 0), [(8, -10), (8, 10)], []),
                        (('w', 3, 0, 0), [(-5, 9), (5, 9)], []))
            g = paths.WalkGraph(net); u = s.node(g, (0, 0))
            j = paths.joiner(net, g, [], [], bld)[0](u, g.at(u)[0], paths.LOOSE)
            return net.lines[j[0]].src[1], round(j[3], 2)
        s.assertEqual(joined([box(-12, -3, 1.3, 1)]), (2, 8.0))
        s.assertEqual(joined([box(-12, -3, 1.3, 1), box(3, -3, 6, 3)]), (3, 9.0))

    def test_a_join_never_crosses_a_track_water_or_a_barrier(s):
        # the node is left with one link; a path runs 5 m north of it and another 8 m east. What lies between, from the bake's
        # layers (`no_walk`), sends the join east or leaves it none; a railway on a bridge or a stream in a culvert is no bar
        def joined(**layers):
            net = s.net((('w', 1, 0, 0), [(-10, 0), (0, 0)], []), (('w', 2, 0, 0), [(-5, 5), (5, 5)], []),
                        (('w', 3, 0, 0), [(8, -10), (8, 10)], []))
            g = paths.WalkGraph(net); u = s.node(g, (0, 0))
            join = paths.joiner(net, g, [], [], None, paths.no_walk(layers))[0]
            j = join(u, g.at(u)[0], paths.LOOSE)
            return (None if j is None else net.lines[j[0]].src[1]), [r[2:] for r in join.refused]
        north = LineString([(-10, 2.5), (6, 2.5)]); both = LineString([(-10, 2.5), (4, 2.5), (4, -10)])
        s.assertEqual(joined(), (2, []))
        s.assertEqual(joined(fence=[(north, 'fence', False, False, '0')]), (3, [(('fence',), True)]))
        s.assertEqual(joined(fence=[(both, 'hedge', False, False, '0')]), (None, [(('hedge',), False)]))
        s.assertEqual(joined(rail=[(north, 'tram', False, False, '0', '', '', '')]), (3, [(('tram',), True)]))
        s.assertEqual(joined(rail=[(north, 'rail', True, False, '1', '', '', '')]), (2, []))
        s.assertEqual(joined(waterway=[(north, 'stream', '', True)]), (2, []))
        s.assertEqual(joined(water=[(box(-10, 2, 6, 3), '', '', '', '')]), (3, [(('water',), True)]))

    def test_a_side_whose_only_join_crosses_a_fence_keeps_its_walkers(s):
        # a drive's edge from x 0 to 100 with a footway 6 m north, and a fence between them at its east end, where the drive
        # goes on: the node there would be a dead end, and its join is refused, so the side keeps its walkers
        def run(nowalk):
            net = s.net((('r', 1, 3, 0), [(0, 0), (100, 0)], []), (('x', 2, 0, 0), [(0, 0), (0, -20)], []),
                        (('r', 4, 3, 0), [(100, 0), (150, 0)], []), (('w', 5, 0, 0), [(-10, 6), (110, 6)], []),
                        (('x', 6, 0, 0), [(150, 0), (150, -20)], []))
            g = paths.WalkGraph(net); CW = [dict(oid=1, w=5.0, c=6, deck=False, tn=False)]
            return paths.unwalk_beside(net, g, {1: False}, CW, [np.array([(0.0, 0.0), (100.0, 0.0)])], None, nowalk)
        s.assertEqual([d[:2] for d in run(None)['dropped']], [(1, 3)])
        rep = run(paths.no_walk({'fence': [(LineString([(90, 3), (115, 3)]), 'fence', False, False, '0')]}))
        s.assertEqual([k[:3] for k in rep['kept']], [(1, 3, 'a dead end without it')])
        s.assertEqual([r[:2] + r[4:] for r in rep['refused']], [(1, 3, ('fence',), False)])

    def test_a_side_kept_after_two_joins_cut_one_footway_leaves_the_footway_whole(s):
        # a drive's edge from x 0 to 100, crossings at 30 and 60 and another drive at 100: the crossings are joined to the
        # footway 6 m off, the second join cutting a piece the first made, and the end at 100 finds no path, so the side
        # keeps its walkers and the footway must be as it was, one piece
        net = s.net((('r', 1, 3, 0), [(0, 0), (100, 0)], [(30, 0), (60, 0)]), (('x', 2, 0, 0), [(30, 0), (30, -20)], []),
                    (('x', 3, 0, 0), [(60, 0), (60, -20)], []), (('r', 4, 3, 0), [(100, 0), (150, 0)], []),
                    (('w', 5, 0, 0), [(0, 6), (80, 6)], []))
        g = paths.WalkGraph(net)
        CW = [dict(oid=1, w=5.0, c=6, deck=False, tn=False)]
        rep = paths.unwalk_beside(net, g, {1: False}, CW, [np.array([(0.0, 0.0), (100.0, 0.0)])])
        s.assertEqual([k[:3] for k in rep['kept']], [(1, 3, 'a dead end without it')])
        live = [k for k in range(len(g.A)) if g.LINE[k] == 4 and k not in g.gone]
        s.assertEqual(live, g.of_line[4]); s.assertEqual(len(live), 1); s.assertAlmostEqual(sum(g.LEN[k] for k in live), 80.0)
        s.assertTrue(all(L.a['walk'] for L in net.lines)); s.assertFalse([L for L in net.lines if L.src[0] == 'b'])

    def test_a_turning_circle_drawn_as_one_way_is_a_link_and_is_not_cut_off(s):
        # a drive's edge from x 0 to 100 ends at a turning circle, one way of 40 m from its end back to its end, so one link
        # whose two ends are one node: in Sydney's and Melbourne's runs three such were cut off, the graph having no loops.
        # The circle is a link of the node (two ends), and the side keeps its walkers, the circle having no other way out
        net = s.net((('r', 1, 3, 0), [(0, 0), (100, 0)], []), (('x', 2, 0, 0), [(0, 0), (0, -20)], []),
                    (('w', 3, 0, 0), [(-10, 6), (100, 6)], []),
                    (('r', 2, 3, 0), [(100, 0), (106.4, 6.4), (112.8, 0), (106.4, -6.4), (100, 0)], []))
        g = paths.WalkGraph(net); u = s.node(g, (100, 0))
        s.assertEqual(g.deg0[u], 3); s.assertEqual(len(g.at(u)), 3)
        CW = [dict(oid=1, w=5.0, c=6, deck=False, tn=False)]
        rep = paths.unwalk_beside(net, g, {1: False}, CW, [np.array([(0.0, 0.0), (100.0, 0.0)])])
        s.assertEqual([k[:3] for k in rep['kept']], [(1, 3, 'a longer walk without it')])
        s.assertTrue(all(L.a['walk'] for L in net.lines))


    def test_a_side_that_takes_a_join_made_for_the_other_is_judged_with_the_join(s):
        # Box Hill (-37.8129, 145.1404), made up: a drive's two edges run north from a tip 4 m above a footway (y 0) to a path
        # across its head (y 40), and meet nothing else at the tip. Dropping the west edge (3) leaves the tip a dead end, joined
        # to the footway 4 m off; the east edge (4) carries that join with it. Against the network as built (no join) its drop
        # lengthens no walk; against the network the west edge's drop left, the walk from the footway below the tip to the
        # drive's head is 40 m by the join and 100 m without. BESIDE_PREV keeps the east edge and the join; off, both go
        def run(prev):
            net = s.net((('r', 1, 3, 0), [(0, 4), (-2.5, 9), (-2.5, 35), (0, 40)], []),
                        (('r', 1, 4, 0), [(0, 4), (2.5, 9), (2.5, 35), (0, 40)], []),
                        (('w', 2, 0, 0), [(-30, 0), (30, 0)], []), (('w', 3, 0, 0), [(-30, 40), (0, 40), (30, 40)], [(0, 40)]),
                        (('f', 4, 0, 0), [(-30, 0), (-30, 40)], []), (('f', 5, 0, 0), [(30, 0), (30, 40)], []))
            g = paths.WalkGraph(net); CW = [dict(oid=1, w=5.0, c=6, deck=False, tn=False)]
            old = paths.BESIDE_PREV; paths.BESIDE_PREV = prev
            try: rep = paths.unwalk_beside(net, g, {1: False}, CW, [np.array([(0.0, 4.0), (0.0, 40.0)])])
            finally: paths.BESIDE_PREV = old
            return rep, net
        rep, net = run(True)
        s.assertEqual([d[:2] for d in rep['dropped']], [(1, 3)]); s.assertEqual([k[:3] for k in rep['kept']], [(1, 4, 'a longer walk without it')])
        s.assertEqual([(j[0], j[1], tuple(np.round(j[2], 1)), tuple(np.round(j[3], 1))) for j in rep['joins']], [(1, 3, (0.0, 4.0), (0.0, 0.0))])
        s.assertEqual(len([L for L in net.lines if L.src[0] == 'b']), 1)
        rep, net = run(False)
        s.assertEqual([d[:2] for d in rep['dropped']], [(1, 3), (1, 4)]); s.assertEqual(rep['kept'], [])
        s.assertFalse([L for L in net.lines if L.src[0] == 'b'])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class LooseAcrossWater(unittest.TestCase):
    """`loose_joins` beside a creek: a path ends 3 m short of a stream, and another runs 3 m beyond it. The loose end is
    joined across only where a bridge or culvert carries a road or path over the water, or a pier stands, within WATER_NEAR
    of where the join crosses it."""
    def joins(s, road=(), culvert=(), pier=(), ford=()):
        net = paths.Net()
        net.add([(-10.0, 0.0), (0.0, 0.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 1, 0, 0))
        net.add([(6.0, -20.0), (6.0, 20.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 2, 0, 0))
        L = dict(road=list(road), waterway=[(LineString([(3, -50), (3, 50)]), 'stream', '', False)] + list(culvert), fence=[], water=[], pier=list(pier),
                 ford=list(ford))
        paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}
        return [(net.lines[i].src[1], net.lines[t].src[1]) for i, e, t, tp in paths.loose_joins(net, [], [])]

    def test_a_join_across_a_creek_needs_a_bridge_or_culvert_near(s):
        def bridge(y): return (LineString([(-5, y), (12, y)]), 5, False, True, False)
        s.assertEqual(s.joins(), [])
        s.assertEqual(s.joins(road=[bridge(6)]), [(1, 2)])
        s.assertEqual(s.joins(road=[bridge(30)]), [])
        footway = (LineString([(-5, -4), (12, -4)]), 8, False, False, False)
        s.assertEqual(s.joins(road=[footway], culvert=[(LineString([(3, -6), (3, -2)]), 'stream', '', True)]), [(1, 2)])
        s.assertEqual(s.joins(culvert=[(LineString([(3, -6), (3, -2)]), 'stream', '', True)]), [])   # a culvert under nothing
        s.assertEqual(s.joins(pier=[(box(-2, 2, 8, 6), 'pier', '')]), [(1, 2)])

    def test_a_mapped_ford_lets_a_join_across(s):
        # a node tagged ford 6 m from where the join crosses the stream (or 14 m), or a way tagged ford across it 8 m off
        s.assertEqual(s.joins(ford=[(Point(3, 6), 'yes')]), [(1, 2)])
        s.assertEqual(s.joins(ford=[(Point(3, 14), 'yes')]), [])
        s.assertEqual(s.joins(ford=[(LineString([(-5, 8), (12, 8)]), 'stepping_stones')]), [(1, 2)])

    def test_a_second_pass_joins_an_end_to_a_join_the_first_laid(s):
        # LOOSE_TWICE: a footpath's end (0, 0) has nothing within LOOSE; two footpaths' ends 10.2 m from it, 9.8 m apart, are
        # joined to each other by the first pass, and that join passes 8.9 m from the first end. The first pass's lines are
        # fixed before it lays a join, so only a second pass joins the end, to the join
        def run(twice):
            net = paths.Net()
            net.add([(0.0, 0.0), (0.0, -30.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 1, 1, 0))
            net.add([(-4.9, 8.946), (-4.9, 30.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 2, 1, 0))
            net.add([(4.9, 8.946), (4.9, 30.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 3, 1, 0))
            L = dict(road=[], waterway=[], fence=[], water=[], pier=[])
            paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}
            net.stats = collections.Counter(); was = paths.LOOSE_TWICE; paths.LOOSE_TWICE = twice
            try: paths.join_loose(net, [], [])
            finally: paths.LOOSE_TWICE = was
            return net, [L for L in net.lines if L.src[0] not in 'f']
        net, J = run(False)
        s.assertFalse([L for L in J if min(abs(c[0]) + abs(c[1]) for c in L.c) < 0.01])
        net, J = run(True)
        a = [L for L in J if min(abs(c[0]) + abs(c[1]) for c in L.c) < 0.01]
        s.assertEqual(len(a), 1); s.assertAlmostEqual(math.hypot(*np.subtract(a[0].c[-1], a[0].c[0])[:2]), 8.946, 2)
        s.assertEqual(net.stats['loose ends joined, second pass'], 1)

    def test_the_second_pass_joins_an_end_beside_a_crossing_that_ends_on_its_line(s):
        # LOOSE_TWICE: a crossing ends on a footpath 0.9 m short of the footpath's end, not cut into it (as at -37.89895,
        # 145.34786). Each counts the other as met already, so the first pass joins the crossing's end to a footway 9.5 m off
        # and leaves the footpath's end loose, 0.9 m from the crossing. The second pass, counting lines met only where they
        # share a node, joins it
        def run(twice):
            net = paths.Net()
            net.add([(0.0, -2.0), (0.0, 0.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 1, 1, 0))
            net.add([(-10.0, -0.9), (0.0, -0.9)], paths.attrs('crossing', True, False, 0), ('g',), ('x', 2, 6, 0))
            net.add([(-30.0, -10.4), (30.0, -10.4)], paths.attrs('footpath', True, False, 0), ('g',), ('w', 3, 0, 0))
            L = dict(road=[], waterway=[], fence=[], water=[], pier=[])
            paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}
            net.stats = collections.Counter(); was = paths.LOOSE_TWICE; paths.LOOSE_TWICE = twice
            try: paths.join_loose(net, [], [])
            finally: paths.LOOSE_TWICE = was
            return net, [L for L in net.lines if L.src[0] == 'l']
        def at0(J): return [L for L in J if abs(L.c[0][0]) + abs(L.c[0][1]) < 0.01]
        net, J = run(False)
        s.assertEqual(at0(J), [])
        net, J = run(True)
        s.assertEqual(len(at0(J)), 1); s.assertAlmostEqual(math.hypot(*np.subtract(at0(J)[0].c[-1], at0(J)[0].c[0])[:2]), 0.9, 2)
        s.assertEqual(net.stats['loose ends joined, second pass'], 1)

    def test_the_bakes_own_street_lines_cross_a_creek_where_a_street_crosses_it(s):
        # a footpath ends 3 m short of a drain and another runs 3 m beyond it, as above; a street crosses the drain 8 m (or
        # 15 m) from where the join would. Only a join between two of the bake's own lines along a street is let across by it
        def joins(src, street_y, kind='drain'):
            net = paths.Net()
            net.add([(-10.0, 0.0), (0.0, 0.0)], paths.attrs('footpath', True, False, 0), ('g',), (src[0], 1, 1, 0))
            net.add([(6.0, -20.0), (6.0, 20.0)], paths.attrs('footpath', True, False, 0), ('g',), (src[1], 2, 1, 0))
            L = dict(road=[], waterway=[(LineString([(3, -50), (3, 50)]), kind, '', False)], fence=[], water=[], pier=[])
            paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}
            ways = [np.array([(-20.0, street_y), (20.0, street_y)])] if street_y is not None else []
            CW = [dict(c=5, w=9.0, tn=False, deck=False)] if street_y is not None else []
            net.stats = collections.Counter()
            return len(paths.loose_joins(net, ways, CW)), net.stats['loose joins across a creek where a street crosses it']
        s.assertEqual(joins('ff', None), (0, 0))
        s.assertEqual(joins('ff', 8), (1, 1))
        s.assertEqual(joins('fx', 8), (1, 1))
        s.assertEqual(joins('cj', 8), (1, 1))
        s.assertEqual(joins('ff', 15), (0, 0))
        s.assertEqual(joins('wf', 8), (0, 0))   # a mapped path
        s.assertEqual(joins('ff', 8, 'river'), (0, 0))

    def test_a_creek_whose_line_ends_by_a_street_counts_as_crossed_by_it(s):
        # the drain's mapped line ends at y 5, 5 m beyond where the join would cross it, and no carriageway crosses it: a street
        # runs along y 12 (7 m from its end) or y 17 (12 m). With CREEK_END the street crossing within WATER_NEAR of the
        # line's end lets the bake's own lines join across it, as where it crosses the line
        def joins(street_y, on=True):
            net = paths.Net()
            net.add([(-10.0, 0.0), (0.0, 0.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 1, 1, 0))
            net.add([(6.0, -20.0), (6.0, 20.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 2, 1, 0))
            L = dict(road=[], waterway=[], fence=[(LineString([(3, -50), (3, 5)]), 'drain', False, False, '0')], water=[], pier=[])
            paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}
            ways = [np.array([(-20.0, street_y), (20.0, street_y)])]; CW = [dict(c=5, w=9.0, tn=False, deck=False)]
            net.stats = collections.Counter(); was = paths.CREEK_END; paths.CREEK_END = on
            try: n = len(paths.loose_joins(net, ways, CW))
            finally: paths.CREEK_END = was
            return n, net.stats['loose joins across a creek whose line ends by a street']
        s.assertEqual(joins(12), (1, 1))
        s.assertEqual(joins(17), (0, 0))
        s.assertEqual(joins(12, on=False), (0, 0))

    def test_a_state_with_nowalk_and_no_waterx_stops_the_build(s):
        paths.S = {'NOWALK': []}
        with s.assertRaises(SystemExit) as e: paths.build()
        s.assertIn('make it again with paths.py state', str(e.exception))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class IslandMends(unittest.TestCase):
    """The two mends for pieces of the bake's own footpaths with no way out (Craigend Street, Bourke Street's end), each
    behind its flag: footpaths beside a link a street meets between its ends (LINK_FOOT), and an untagged piece of a street
    taking the `no` and `separate` of the next tagged piece (CARRY_SIDEWALK)."""
    @staticmethod
    def state(*extra):
        S = made_up()
        for oid, pts, c, hw, link, name, t in extra:
            g = LineString(pts)
            S['road'].append((g, c, link, False, False, '0', name, '', '', '', '', '', hw, '', '', {}, (oid, dict(t))))
            S['ROADS'].append((g, c, 0, 7.0, False, 0, False, 2, name, False))
        return S

    def setUp(s): s.was = paths.LINK_FOOT, paths.CARRY_SIDEWALK, paths.CARRY_NARROW; paths.LINK_FOOT = paths.CARRY_SIDEWALK = paths.CARRY_NARROW = False

    def tearDown(s): paths.LINK_FOOT, paths.CARRY_SIDEWALK, paths.CARRY_NARROW = s.was

    def feet(s, S, oid):
        paths.S = S; net = paths.build(); s.net = net
        return [L for L in net.lines if L.src[0] == 'f' and L.src[1] == oid], [L for L in net.lines if L.src[0] == 'r' and L.src[1] == oid and L.a['walk']]

    def test_a_link_a_street_meets_between_its_ends_gets_footpaths(s):
        S = s.state((11, [(-250, -250), (-250, -180), (-250, -100)], 2, 'primary_link', True, '', {}),
                    (12, [(-250, -180), (-150, -180)], 5, 'residential', False, 'D Street', {}),
                    (13, [(250, -250), (250, -100)], 2, 'primary_link', True, '', {}),            # met at its end only
                    (14, [(250, -100), (150, -100)], 5, 'residential', False, 'E Street', {}),
                    (15, [(-250, 250), (-250, 180), (-250, 100)], 2, 'primary_link', True, '', {'sidewalk': 'no'}),
                    (16, [(-250, 180), (-150, 180)], 5, 'residential', False, 'F Street', {}),
                    (18, [(-150, -180), (-150, 0)], 5, 'residential', False, 'K Street', {}))   # D Street to A Street: the main piece
        s.assertEqual(paths.opened_links(S['road']), {11})
        s.assertEqual(s.feet(S, 11)[0], [])
        paths.LINK_FOOT = True
        fp = s.feet(S, 11)[0]
        s.assertEqual(sorted({L.src[2] for L in fp}), [1, 2])
        s.assertGreater(sum(paths.cum(L.c)[-1] for L in fp), 250)
        s.assertEqual(s.feet(S, 13)[0], []); s.assertEqual(s.feet(S, 15)[0], [])

    def test_a_link_whose_footpaths_would_stand_off_the_main_piece_is_left_as_before(s):
        # link 11 and D Street, with nothing joining them to the made-up streets: the footpaths LINK_FOOT lays beside the link
        # stand off the main piece, so `link_guard` keeps the link as it was, in a second build: no footpaths, its edge unwalked
        S = s.state((11, [(-250, -250), (-250, -180), (-250, -100)], 2, 'primary_link', True, '', {}),
                    (12, [(-250, -180), (-150, -180)], 5, 'residential', False, 'D Street', {}))
        paths.LINK_FOOT = True
        fp, walked = s.feet(S, 11)
        s.assertEqual(fp, []); s.assertEqual(walked, [])
        s.assertEqual(s.net.stats['links kept walked as before'], 1)
        s.assertEqual([r[:2] for r in s.net.report['links kept walked']], [(11, 'its footpaths off the main piece')])

    def test_the_guard_finds_nodes_a_walked_edge_joined_now_apart(s):
        # the main piece runs along y 0; link 11's edge, walked before, runs north from it to a footway that goes nowhere else
        def net(footpath_on_main):
            n = paths.Net(); n.opened = {11}
            n.add([(0.0, 0.0), (1000.0, 0.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 1, 0, 0)); n.split(0, (500.0, 0.0))
            n.add([(500.0, 0.0), (500.0, 100.0)], paths.attrs('street', False, True, 2), ('g',), ('r', 11, 3, 0))
            n.add([(500.0, 100.0), (550.0, 100.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 17, 0, 0))
            n.add([(505.0, 0.0) if footpath_on_main else (505.0, 1.0), (505.0, 100.0)], paths.attrs('footpath', True, False, 0), ('g',), ('f', 11, 2, 0))
            if footpath_on_main: n.split(0, (505.0, 0.0))
            return n
        n = net(True); kept, rep = paths.link_guard(n)
        s.assertEqual(kept, set())   # no edge walked before: nothing it joined
        n.was_walked[11].append((LineString([(500.0, 0.0), (500.0, 100.0)]), 'g'))
        kept, rep = paths.link_guard(n)
        s.assertEqual(kept, {11}); s.assertEqual(rep[0][1], 'nodes its edge joined no longer reach one another')
        kept, rep = paths.link_guard(net(False))
        s.assertEqual(kept, {11}); s.assertEqual(rep[0][1], 'its footpaths off the main piece')

    def test_an_untagged_piece_takes_the_no_and_separate_of_the_next_tagged_piece(s):
        # G Street from west to east: 21 tagged (left separate, right no), 22 drawn the other way, 23 and 24 untagged; 24 lies
        # beyond CARRY_REACH of 21 through untagged pieces
        t = {'sidewalk:left': 'separate', 'sidewalk:right': 'no'}
        S = s.state((21, [(-250, 250), (-200, 250)], 5, 'residential', False, 'G Street', t),
                    (22, [(-150, 250), (-200, 250)], 5, 'residential', False, 'G Street', {}),
                    (23, [(-150, 250), (-100, 250)], 5, 'residential', False, 'G Street', {}),
                    (24, [(-100, 250), (-40, 250)], 5, 'residential', False, 'G Street', {}),
                    (25, [(-150, 250), (-150, 200)], 5, 'residential', False, 'H Street', {}))
        s.assertEqual(paths.carried_sidewalks(S['road']), {22: {'left': 'no', 'right': 'separate'}, 23: {'left': 'separate', 'right': 'no'}})
        fp, walked = s.feet(S, 22)
        s.assertEqual(len({L.src[2] for L in fp}), 2); s.assertEqual(walked, [])
        paths.CARRY_SIDEWALK = True
        fp, walked = s.feet(S, 22)
        s.assertEqual(fp, []); s.assertEqual(len({L.src[2] for L in walked}), 1)
        s.assertEqual(len({L.src[2] for L in s.feet(S, 24)[0]}), 2)

    def test_the_narrow_mend_carries_separate_only_beside_a_mapped_path(s):
        # as above, with a footway 2.5 m beyond 22's north kerb (its right, as it runs west) and nothing beside 23: of what
        # the mend carries, only 22's `separate` is kept
        t = {'sidewalk:left': 'separate', 'sidewalk:right': 'no'}
        S = s.state((21, [(-250, 250), (-200, 250)], 5, 'residential', False, 'G Street', t),
                    (22, [(-150, 250), (-200, 250)], 5, 'residential', False, 'G Street', {}),
                    (23, [(-150, 250), (-100, 250)], 5, 'residential', False, 'G Street', {}),
                    (25, [(-150, 250), (-150, 200)], 5, 'residential', False, 'H Street', {}))
        S['road'].append((LineString([(-200, 256), (-150, 256)]), 8, False, False, False, '0', '', '', '', '', '', '', 'footway', '', '', {}, (26, {'footway': 'sidewalk'})))
        paths.S = S; paths.CARRY_NARROW = True
        s.assertEqual(paths.carried_sidewalks(S['road']), {22: {'left': None, 'right': 'separate'}})


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class OldLayers(unittest.TestCase):
    def test_layers_with_no_fence_layer_stop_the_state_and_say_to_extract_them_again(s):
        class B: L = {'road': [], 'rail': [], 'waterway': [], 'water': [], 'sign': []}
        with s.assertRaises(SystemExit) as e: paths.state(B)
        s.assertIn('delete osm/layers.pkl to extract them again', str(e.exception))

    def test_layers_with_no_fords_stop_the_state(s):
        class B: L = {'road': [], 'rail': [], 'waterway': [], 'water': [], 'sign': [], 'fence': [], 'station': []}
        with s.assertRaises(SystemExit) as e: paths.state(B)
        s.assertIn('no fords', str(e.exception))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class BuildingBetween(unittest.TestCase):
    """`footway_beside`'s building test, beside a drive in the open air 60 m long with a footway 6 m north of it: the footway
    counts unless the line from the drive's edge to it runs JOIN_GRAZE or more through a building. A footway under the
    overhang of a building beside it is beside the drive; one deeper in, in an arcade, is not."""
    @staticmethod
    def took(bld):
        CW = [dict(c=6, walkedge={3: True, 4: True}, t={}, w=5.0, oid=7)]
        segs = np.array([shapely.linestrings([(x, 6), (x + 8, 6)]) for x in range(-4, 64, 8)], dtype=object)
        got, took = paths.footway_beside(CW, [np.array([(0.0, 0.0), (60.0, 0.0)])], (segs, np.tile([1.0, 0.0], (len(segs), 1))), None, bld)
        return sorted(got), took['a building between']

    def test_a_footway_under_an_overhang_is_beside_and_one_in_an_arcade_is_not(s):
        s.assertEqual(s.took(None), ([7], []))
        s.assertEqual(s.took([box(-5, 4, 65, 12)]), ([7], []))     # the footway 2 m inside the building's outline
        s.assertEqual(s.took([box(-5, 3, 65, 12)]), ([], [7]))     # 3 m inside
        s.assertEqual(s.took([box(-5, 3.5, 65, 5.5)]), ([7], []))  # a building 2 m deep between
        s.assertEqual(s.took([box(-5, 3, 65, 5.8)]), ([], [7]))    # and 2.8 m deep


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class LinkIds(unittest.TestCase):
    def test_a_piece_drawn_the_same_keeps_its_id_and_a_changed_piece_gets_a_new_one(self):
        def links(cut):
            paths.S = made_up(); net = paths.build()
            if cut:   # a join landing on A Street's mapped south footpath cuts it, as join_loose cuts the line it joins
                i = next(i for i, L in enumerate(net.lines) if L.src[:2] == ('w', 4)); net.split(i, (-120.0, -6.0))
            out = {}
            for (tx, ty), ls in paths.finish(net).items():
                for L in ls:
                    pl = np.round(np.array(L['line'])[:, [0, 2]] * 16).astype(int)
                    out[(tx, ty, L['id'])] = (L['src'], tuple(pl[0]), tuple(pl[-1]), len(pl))
            return out
        before, after = links(False), links(True)
        same = [k for k in after if k in before]
        self.assertTrue(same)
        for k in same: self.assertEqual(before[k], after[k], 'an id that names another piece')
        drawn = {v: k for k, v in before.items()}
        self.assertTrue(all(after[k] == before[k] for k in after if after[k] in drawn and drawn[after[k]] == k))
        moved = [k for k, v in after.items() if v not in drawn]
        self.assertEqual(sorted(v[0][:2] for k, v in after.items() if k in moved), [('w', 4), ('w', 4)])
        self.assertTrue(all(k not in before for k in moved))
        self.assertEqual(len(after), len(before) + 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class CarParkDrive(unittest.TestCase):
    """Service ways into and through multi-storey car parks (`car_park_ways`), off a made-up street at x 150: a passage under a
    building that leads up an open ramp onto a level of covered ways and parking aisles (Strathfield Plaza's, at y -160);
    a passage from street to street that leads to no car park (-190); a passage tagged foot=yes into a car park (-220); a
    covered way inside a multi-storey car park's outline with no levels drawn (-250); and a passage into a car park on the
    ground in the open (-280). The drives and covered ways of the car parks are ridden and not walked; the rest keep their
    walkers."""
    @classmethod
    def setUpClass(c):
        S = made_up()
        def road(oid, pts, t, svc='', ly='0'):
            g = LineString(pts); t = dict(t)
            if ly != '0': t['layer'] = ly
            S['road'].append((g, 6, False, False, 'tunnel' in t, ly, '', '', '', svc, '', '', 'service', '', '', {}, (oid, t)))
            S['ROADS'].append((g, 6, 0, 5.0, False, 0, False, 2, '', False))
        road(99, [(150, y) for y in (-140, -160, -190, -220, -250, -280, -300)], {})                 # the street, a service road in the open
        road(100, [(150, -160), (190, -160)], {'tunnel': 'building_passage'})
        road(101, [(190, -160), (220, -160)], {}, ly='2')                                           # the ramp up, in the open
        road(102, [(220, -160), (270, -160)], {'covered': 'yes'}, ly='2')
        road(103, [(220, -160), (220, -140)], {'covered': 'yes'}, svc='parking_aisle', ly='2')
        road(110, [(150, -190), (270, -190)], {'tunnel': 'building_passage'})
        road(120, [(150, -220), (190, -220)], {'tunnel': 'building_passage', 'foot': 'yes'})
        road(121, [(190, -220), (240, -220)], {'covered': 'yes'}, ly='1')
        road(122, [(190, -220), (190, -205)], {'covered': 'yes'}, svc='parking_aisle', ly='1')
        road(130, [(150, -250), (230, -250)], {'covered': 'yes'})
        road(140, [(150, -280), (190, -280)], {'tunnel': 'building_passage'})
        road(141, [(190, -280), (250, -280)], {}, svc='parking_aisle')
        S['CARPARKS'] = [box(160, -260, 240, -240)]
        paths.S = S; c.L = [L for ls in paths.finish(paths.build()).values() for L in ls]

    def along(s, y, x0, x1):   # the riding links on the service way at y between x0 and x1
        return [L for L in s.L if (L['beside'] or {}).get('class') == 6 and np.all(np.abs(flat(L)[:, 1] - y) < 3)
                and flat(L)[:, 0].min() > x0 - 1 and flat(L)[:, 0].max() < x1 + 1 and flat(L)[:, 0].max() - flat(L)[:, 0].min() > 5]

    def test_the_drive_into_a_car_parks_levels_is_ridden_not_walked(s):
        for x0, x1 in ((150, 190), (220, 270)):
            ls = s.along(-160, x0, x1); s.assertTrue(ls, x0)
            s.assertTrue(all(L['ride'] and not L['walk'] for L in ls), x0)

    def test_the_open_ramp_up_keeps_its_walkers(s):
        s.assertTrue(s.along(-160, 190, 220)); s.assertTrue(all(L['walk'] for L in s.along(-160, 190, 220)))

    def test_a_laneway_to_no_car_park_keeps_its_walkers(s):
        s.assertTrue(s.along(-190, 150, 270)); s.assertTrue(all(L['walk'] for L in s.along(-190, 150, 270)))

    def test_a_drive_tagged_for_walkers_keeps_them(s):
        s.assertTrue(all(L['walk'] for L in s.along(-220, 150, 190)))
        s.assertTrue(s.along(-220, 190, 240)); s.assertFalse(any(L['walk'] for L in s.along(-220, 190, 240)))

    def test_a_covered_way_in_a_car_parks_outline_is_not_walked(s):
        s.assertTrue(s.along(-250, 150, 230)); s.assertFalse(any(L['walk'] for L in s.along(-250, 150, 230)))

    def test_a_passage_into_a_car_park_in_the_open_keeps_its_walkers(s):
        s.assertTrue(s.along(-280, 150, 190)); s.assertTrue(all(L['walk'] for L in s.along(-280, 150, 190)))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class CutOff(unittest.TestCase):
    """A footway (402) that meets only a covered way in a multi-storey car park (401), which the car park rule closes, and
    whose other end lies 12 m from a footway on the main piece (403, which a footway joins to A Street's footpath), beyond
    the reach `join_loose` joins a loose end (`join_cut_off`): with a reach of LOOSE it stays apart, and its ends are
    reported; with CUT_OFF_REACH (18 m, for Haig Street's footpaths) its far end is joined."""
    @staticmethod
    def bake(reach, drive=False):
        S = made_up()
        def road(oid, pts, c, hw, t, svc=''):
            g = LineString(pts)
            S['road'].append((g, c, False, False, 'tunnel' in t, '0', '', '', '', svc, '', '', hw, '', '', {}, (oid, t)))
            S['ROADS'].append((g, c, 0, 5.0 if c == 6 else 1.8, False, 0, False, 2, '', False))
        road(401, [(200, 100), (250, 100)], 6, 'service', {'covered': 'yes'})
        road(402, [(250, 100), (250, 130)], 8, 'footway', {})
        road(403, [(190, 142), (262, 142)], 8, 'footway', {}); road(404, [(190, 10), (190, 142)], 8, 'footway', {})   # to A Street's footpath
        if drive:   # the car park's open drive south from the covered way, ending 12 m from a footway off 404
            road(405, [(225, 100), (225, 60)], 6, 'service', {}); road(406, [(190, 48), (240, 48)], 8, 'footway', {})
        S['CARPARKS'] = [box(205, 90, 260, 110)]
        old = paths.CUT_OFF_REACH; paths.CUT_OFF_REACH = reach
        try: paths.S = S; net = paths.build(); tiles = paths.finish(net)
        finally: paths.CUT_OFF_REACH = old
        return [L for ls in tiles.values() for L in ls], net.report['cut off']

    def test_within_the_reach_of_a_loose_join_nothing_is_joined_and_the_piece_is_reported(s):
        L, rep = s.bake(paths.LOOSE)
        s.assertEqual(len(rep), 1); s.assertEqual(rep[0]['m'], 30.0)
        s.assertEqual(sorted(((e[1], e[2]) for e in rep[0]['loose']), key=lambda e: (e[0] is None, e[0] or 0)), [(12.0, False), (None, False)])
        s.assertFalse([l for l in L if l['src'][0] == 'm'])

    def test_within_the_cut_off_reach_its_far_end_is_joined_to_the_main_piece(s):
        L, rep = s.bake(paths.CUT_OFF_REACH)
        s.assertEqual(sorted(((e[1], e[2]) for e in rep[0]['loose']), key=lambda e: (e[0] is None, e[0] or 0)), [(12.0, True), (None, False)])
        js = [l for l in L if l['src'][0] == 'm']; s.assertEqual(len(js), 1)
        s.assertTrue(js[0]['walk'] and not js[0]['ride'])

    def test_a_car_parks_open_drive_cut_off_with_it_is_its_own_and_is_not_joined(s):
        # the drive's edges are cut off too, and end 12 m from a footway of the main piece: a car park's own way, left apart
        # (as Macquarie University's drive between covered aisles), while the footway is joined as before
        L, rep = s.bake(paths.CUT_OFF_REACH, drive=True)
        s.assertEqual([r['m'] for r in rep], [30.0])
        s.assertEqual(len([l for l in L if l['src'][0] == 'm']), 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PlazaRoom(unittest.TestCase):
    """Footways across squares (plaza areas, 100 m from south to north, north of A Street): one down a square 16 m wide,
    going on 80 m to the north beyond it, where a path leaves it at the square's edge; two side by side, 10 m apart, down a
    square 20 m wide; one down a square 60 m wide; one tagged 3 m wide along a square's west edge, half a metre in; one on a
    bridge over a square; one 4 m from the east wall of a building that takes the west 6 m of a square 16 m wide; and one
    down a square 14 m wide that lies on a building's roof. The plaza gives a footway its clear room across it (less the
    buildings standing in it), shared with the lines beside it and never more than PLAZA_MAX; a footway keeps its own width
    where that is more, off the square, and on a bridge."""
    @classmethod
    def setUpClass(c):
        S = made_up()
        def way(oid, pts, t=None, br=False):
            g = LineString(pts)
            S['road'].append((g, 8, False, br, False, '1' if br else '0', '', '', '', '', '', '', 'footway', '', '', {}, (oid, dict(t or {}))))
            S['ROADS'].append((g, 8, 0, 1.8, br, 0, False, 2, '', False))
        way(50, [(-282, 20), (-282, 120), (-282, 200)]); way(51, [(-282, 120), (-296, 135)])
        way(52, [(-255, 20), (-255, 120)]); way(53, [(-245, 20), (-245, 120)])
        way(54, [(-200, 20), (-200, 120)])
        way(55, [(-139.5, 20), (-139.5, 120)], {'width': '3'})
        way(56, [(-60, 20), (-60, 120)], br=True)
        way(57, [(-226, 140), (-226, 240)]); way(58, [(-180, 140), (-180, 240)])
        S['AREAS'] = [(box(-290, 20, -274, 120), 'plaza'), (box(-260, 20, -240, 120), 'plaza'), (box(-230, 20, -170, 120), 'plaza'),
                      (box(-140, 20, -100, 120), 'plaza'), (box(-80, 20, -40, 120), 'plaza'),
                      (box(-236, 140, -220, 240), 'plaza'), (box(-187, 140, -173, 240), 'plaza')] + S['AREAS']
        S['PLAZA_BLD'] = [box(-236, 140, -230, 240), box(-195, 135, -165, 245)]
        paths.S = S; c.L = [L for ls in paths.finish(paths.build()).values() for L in ls]

    def on(s, x, y0, y1):   # the mapped links along x between y0 and y1
        return [L for L in s.L if L['mapped'] == 2 and np.all(np.abs(flat(L)[:, 0] - x) < 0.01)
                and y0 <= flat(L)[:, 1].min() and flat(L)[:, 1].max() <= y1]

    def test_a_footway_down_a_square_has_the_square_s_width(s):
        ls = s.on(-282, 20, 120); s.assertTrue(ls)
        for L in ls: s.assertAlmostEqual(L['width'], 16, delta=0.3)

    def test_beyond_the_square_it_keeps_its_own_width(s):
        ls = s.on(-282, 120, 200); s.assertTrue(ls)
        for L in ls: s.assertEqual(L['width'], 1.8)

    def test_two_footways_side_by_side_share_the_square(s):
        for x in (-255, -245):
            ls = s.on(x, 20, 120); s.assertTrue(ls, x)
            for L in ls: s.assertAlmostEqual(L['width'], 10, delta=0.3)

    def test_a_wide_square_gives_no_more_than_plaza_max(s):
        ls = s.on(-200, 20, 120); s.assertTrue(ls)
        for L in ls: s.assertAlmostEqual(L['width'], 20, delta=0.01)
        s.assertEqual(paths.PLAZA_MAX, 20.0)

    def test_a_footway_at_a_square_s_edge_keeps_its_own_width_where_that_is_more(s):
        ls = s.on(-139.5, 20, 120); s.assertTrue(ls)
        for L in ls: s.assertEqual(L['width'], 3.0)

    def test_a_footway_on_a_bridge_over_a_square_keeps_its_own_width(s):
        ls = s.on(-60, 20, 120); s.assertTrue(ls)
        for L in ls: s.assertEqual(L['width'], 1.8)

    def test_a_building_in_a_square_takes_its_ground_from_the_room(s):
        ls = s.on(-226, 140, 240); s.assertTrue(ls)
        for L in ls: s.assertAlmostEqual(L['width'], 8, delta=0.3)

    def test_a_square_on_a_building_s_roof_keeps_its_room(s):
        ls = s.on(-180, 140, 240); s.assertTrue(ls)
        for L in ls: s.assertAlmostEqual(L['width'], 14, delta=0.3)

    def test_the_width_byte_keeps_its_meaning(s):
        out = tempfile.mkdtemp(); L = s.on(-200, 20, 120)[0]
        tx, ty = ptile.tile_of(L['line']); f = f'{out}/{tx}_{ty}.bin'
        ptile.pack(f, tx, ty, [L]); s.assertEqual(ptile.unpack(f + '.gz')[0]['width'], 20.0)
        s.assertNotIn('_room', L)


if __name__ == '__main__':
    unittest.main()
