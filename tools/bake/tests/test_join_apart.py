"""`paths.join_apart` (JOIN_APART) on a made-up network: a long footpath (the main piece) and a shorter
one 5 m from it with nothing between them. The shorter is joined by one 5 m path at their nearest; a street's carriageway
between them, or a way closed to walkers along the shorter, leaves it apart. A piece under APART_MIN is joined only where a
station's, stop's or wharf's node is on it (APART_STATIONS). Needs numpy, shapely and scipy (the bake's
Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None


def network(gap_street=False):
    net = paths.Net()
    net.add([(0.0, 0.0), (1500.0, 0.0)], paths.attrs('footpath', True, False, 2), ('g',), ('w', 1, 0, 0))     # the main piece
    net.add([(300.0, 5.0), (1400.0, 7.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 2, 0, 0))       # 1.1 km apart from it
    CW, ways = [], []
    if gap_street:
        ways.append(np.array([(200.0, 2.5), (1450.0, 2.5)])); CW.append(dict(c=5, deck=False, tn=False))
    return net, CW, ways


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy')
class JoinApart(unittest.TestCase):
    def setUp(self):
        self.min, self.st = paths.APART_MIN, paths.STATIONS_IN; paths.APART_MIN = 1000.0
        paths.STATIONS_IN = os.path.join(HERE, 'no-such-{city}-stations.json')

    def tearDown(self): paths.APART_MIN, paths.STATIONS_IN = self.min, self.st

    def small(self):   # the main piece, and a path of 200 m 5 m from it
        net = paths.Net()
        net.add([(0.0, 0.0), (1500.0, 0.0)], paths.attrs('footpath', True, False, 2), ('g',), ('w', 1, 0, 0))
        net.add([(300.0, 5.0), (500.0, 5.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 2, 0, 0))
        return net

    def test_a_short_piece_is_left_apart_unless_a_station_or_stop_is_on_it(self):
        net = self.small(); rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        self.assertEqual((rep[0]['laid'], rep[0]['station']), ('short', None))
        net = self.small(); net.kind_at[paths.vk(500.0, 5.0)] = 'stop'
        rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        self.assertEqual((rep[0]['laid'], rep[0]['station']), ('laid', 'marked'))
        self.assertEqual(net.stats['pieces joined to the main one, under APART_MIN, for a station, stop or wharf'], 1)

    def test_a_short_piece_with_a_node_stations_json_would_list(self):
        import json, tempfile, geo
        lon, lat = (float(v) for v in geo.inv(503.0, 9.0))   # an entrance 5 m from the piece's east end, 9 m from the main piece
        with tempfile.TemporaryDirectory() as d:
            json.dump({'stations': [{'id': 'x:1', 'kind': 'station', 'entrances': [{'lon': lon, 'lat': lat}]}]}, open(f'{d}/s.json', 'w'))
            paths.STATIONS_IN = f'{d}/s.json'; net = self.small(); rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        self.assertEqual((rep[0]['laid'], rep[0]['station']), ('laid', 'listed'))
        with tempfile.TemporaryDirectory() as d:   # the main piece's node nearer the entrance: it is the one listed
            lon, lat = (float(v) for v in geo.inv(1500.0, 1.0))
            json.dump({'stations': [{'id': 'x:1', 'kind': 'station', 'entrances': [{'lon': lon, 'lat': lat}]}]}, open(f'{d}/s.json', 'w'))
            paths.STATIONS_IN = f'{d}/s.json'; net = self.small(); rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        self.assertEqual(rep[0]['laid'], 'short')

    def test_joined_at_the_nearest(self):
        net, CW, ways = network(); g = paths.WalkGraph(net)
        rep = paths.join_apart(net, g, CW, ways, [])
        self.assertEqual(len(rep), 1); e = rep[0]
        self.assertEqual(e['laid'], 'laid'); self.assertAlmostEqual(e['join']['m'], 5.0, places=2)
        new = [L for L in net.lines if L.src[0] == 'a']
        self.assertEqual(len(new), 1)
        self.assertAlmostEqual(float(np.hypot(*(new[0].c[1] - new[0].c[0]))), 5.0, places=2)
        self.assertEqual(len(net.lines[0].splits), 1)   # the main line is cut where the join meets it
        self.assertEqual(net.stats['pieces joined to the main one'], 1)

    def test_not_across_a_carriageway(self):
        net, CW, ways = network(gap_street=True); g = paths.WalkGraph(net)
        rep = paths.join_apart(net, g, CW, ways, [])
        self.assertEqual(rep[0]['laid'], 'refused'); self.assertIn('a carriageway, class 5', rep[0]['refused'])
        self.assertFalse(any(L.src[0] == 'a' for L in net.lines))

    def test_not_from_the_middle_of_a_street(self):
        """A line ending on a highway's middle touches it, not crosses it: the join from there is refused all the same."""
        net, CW, ways = network(); g = paths.WalkGraph(net)
        ways.append(np.array([(200.0, 5.0), (1450.0, 5.0)])); CW.append(dict(c=1, deck=False, tn=False))   # through the piece's west end
        rep = paths.join_apart(net, g, CW, ways, [])
        self.assertIn('a carriageway, class 1', rep[0]['refused'])
        self.assertTrue(all(abs(p[1] - 5.0) > 0.1 for L in net.lines if L.src[0] == 'a' for p in L.c[:1]))

    def test_from_a_paths_end_on_a_class_5_streets_middle(self):
        """The piece's path ends on the middle of a street bent at that point (its vertex at the path's end, 300, 5): a class 5
        street the join may leave from there; a class 4 not; nor a class 5 street the join runs along."""
        def run(c, pts):
            net, CW, ways = network(); g = paths.WalkGraph(net)
            ways.append(np.array(pts)); CW.append(dict(c=c, deck=False, tn=False))
            return paths.join_apart(net, g, CW, ways, [])[0]
        vee = [(250.0, 30.0), (300.0, 5.0), (350.0, 30.0)]
        self.assertEqual(run(5, vee)['laid'], 'laid')
        e = run(4, vee); self.assertEqual(e['laid'], 'refused'); self.assertIn('a carriageway, class 4', e['refused'])
        e = run(5, [(300.0, 30.0), (300.0, -30.0)]); self.assertEqual(e['laid'], 'refused')   # along the street to the main line

    def test_closed_ground_left_apart(self):
        net, CW, ways = network(); g = paths.WalkGraph(net)
        road = [(LineString([(300.0, 8.0), (1400.0, 10.0)]), 6, False, False, False, '0', '', '', '', '', '', '', 'service', '', '', {},
                 (9, {'access': 'private'}))]
        rep = paths.join_apart(net, g, CW, ways, road)
        self.assertEqual(rep[0]['laid'], 'closed'); self.assertGreaterEqual(rep[0]['closed'], paths.APART_CLOSED)
        self.assertFalse(any(L.src[0] == 'a' for L in net.lines))
        net, CW, ways = network(); net.kind_at[paths.vk(1400.0, 7.0)] = 'station'   # a station's node on it: joined all the same
        rep = paths.join_apart(net, paths.WalkGraph(net), CW, ways, road)
        self.assertEqual((rep[0]['laid'], rep[0]['station']), ('laid', 'marked'))

    def test_short_piece_reported_not_joined(self):
        paths.APART_MIN = 2000.0
        net, CW, ways = network(); g = paths.WalkGraph(net)
        rep = paths.join_apart(net, g, CW, ways, [])
        self.assertEqual(rep[0]['laid'], 'short'); self.assertIsNotNone(rep[0]['join'])


if __name__ == '__main__':
    unittest.main()
