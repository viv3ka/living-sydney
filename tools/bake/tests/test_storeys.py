"""STOREY_JOINS (tools/bake/paths.py, 11 December 2026, round 28, after): the bake lays no join between two mapped paths drawn
flat whose level tags lie two storeys or more apart, as city14 joined a stub at level -3 to the car park's way at 0 under
Domestic Airport. A stair, escalator, lift or ramp at either end, or a level the two share, lets the join be laid; joins one
storey apart are laid and noted. Each refusal is screened at the end for the piece it leaves off the main one. Needs numpy,
shapely and scipy (the bake's Python)."""
import collections, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np  # noqa: F401
    import shapely  # noqa: F401
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None


def net_of(lines):
    """lines: [(points, way id, highway, tags)], each a mapped path in a tunnel; the first is the stub with the loose end."""
    net = paths.Net(); net.mp_storey = []
    for mi, (c, wid, hw, t) in enumerate(lines):
        net.add(c, paths.attrs('path', True, False, 2), ('t',), ('w', wid, 0, 0), way=mi); net.mp_storey.append(paths.storey_of(hw, t))
    return net


def no_water():
    L = dict(road=[], waterway=[], fence=[], water=[], pier=[])
    paths.S = {'NOWALK': paths.no_walk(L), 'WATERX': paths.water_crossings(L)}


STUB = ([(0.0, -100.0), (0.0, 0.0)], 1, 'footway', {'level': '-3'})          # its loose end at (0, 0)
CARPARK = ([(-50.0, 6.0), (50.0, 6.0)], 2, 'footway', {'level': '0'})        # 6 m from it, three storeys up
PASSAGE = ([(8.0, 100.0), (8.0, -8.0), (100.0, -8.0)], 3, 'footway', {'level': '-2'})   # 8 m off, one storey up, its ends far


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Storeys(unittest.TestCase):
    def setUp(s):
        s.st, s.min = paths.STATIONS_IN, paths.APART_MIN; paths.STATIONS_IN = os.path.join(HERE, 'no-such-{city}-stations.json')
        paths.APART_MIN = 1000.0; no_water()

    def tearDown(s): paths.STATIONS_IN, paths.APART_MIN = s.st, s.min

    def joins(s, lines):
        net = net_of(lines); net.stats = collections.Counter()
        return net, [(net.lines[i].src[1], net.lines[t].src[1]) for i, e, t, tp in paths.loose_joins(net, [], [])]

    def test_what_a_way_says_of_its_storeys(s):
        s.assertEqual(paths.storey_of('footway', {'level': '-3'}), ({-3.0}, False))
        s.assertEqual(paths.storey_of('steps', {'level': '-1;0'}), ({-1.0, 0.0}, True))
        s.assertEqual(paths.storey_of('footway', {'level': '-1', 'conveying': 'forward'}), ({-1.0}, True))
        s.assertEqual(paths.storey_of('footway', {'incline': 'up'})[1], True)
        s.assertEqual(paths.storey_of('elevator', {}), (None, True))
        s.assertEqual(paths.storey_of('footway', {'level': 'mezzanine'}), (None, False))

    def test_the_gap_between_two_lines(s):
        net = net_of([STUB, CARPARK, PASSAGE, ([(0, 0), (1, 1)], 4, 'steps', {'level': '-3;0'}), ([(0, 0), (1, 1)], 5, 'footway', {'level': '0;-3'}),
                      ([(0, 0), (1, 1)], 6, 'footway', {})])
        L = net.lines
        s.assertEqual(paths.storey_gap(net, L[0], L[1]), 3.0); s.assertEqual(paths.storey_gap(net, L[0], L[2]), 1.0)
        s.assertIsNone(paths.storey_gap(net, L[0], L[3]))   # a stair
        s.assertIsNone(paths.storey_gap(net, L[0], L[4]))   # a level shared
        s.assertIsNone(paths.storey_gap(net, L[0], L[5]))   # no level tag
        L[1].src = ('f', 9, 1, 0); s.assertIsNone(paths.storey_gap(net, L[0], L[1]))   # not a mapped path: the bake's own line
        L[1].src = ('w', 2, 0, 0); was = paths.STOREY_JOINS; paths.STOREY_JOINS = False
        try: s.assertIsNone(paths.storey_gap(net, L[0], L[1]))
        finally: paths.STOREY_JOINS = was

    def test_a_loose_end_is_not_joined_storeys_up_but_to_the_line_one_storey_up(s):
        net, got = s.joins([STUB, CARPARK, PASSAGE])
        s.assertEqual(got, [(1, 3)])
        s.assertEqual([(r['where'], r['b'].src[1], r['gap'], r['instead']) for r in net.storey_refused], [('loose', 2, 3.0, True)])
        net, got = s.joins([STUB, CARPARK])
        s.assertEqual(got, []); s.assertEqual([r['instead'] for r in net.storey_refused], [False])
        was = paths.STOREY_JOINS; paths.STOREY_JOINS = False
        try: net, got = s.joins([STUB, CARPARK, PASSAGE])
        finally: paths.STOREY_JOINS = was
        s.assertEqual(got, [(1, 2)]); s.assertEqual(net.storey_refused, [])

    def test_a_stair_or_a_shared_level_is_joined(s):
        stair = ([(0.0, -100.0), (0.0, 0.0)], 1, 'steps', {'level': '-3'})
        s.assertEqual(s.joins([stair, CARPARK])[1], [(1, 2)])
        s.assertEqual(s.joins([([(0.0, -100.0), (0.0, 0.0)], 1, 'footway', {'level': '-3;0'}), CARPARK])[1], [(1, 2)])

    def test_the_screen_finds_the_piece_a_refusal_leaves_off_and_lists_the_joins_one_storey_apart(s):
        long_ = ([(-500.0, 6.0), (500.0, 6.0)], 2, 'footway', {'level': '0'})   # the main piece, 1 km
        net = net_of([STUB, long_]); net.stats = collections.Counter(); paths.join_loose(net, [], [])
        rep = paths.storey_screen(net)
        s.assertEqual(len(rep['refused']), 1); r = rep['refused'][0]
        s.assertEqual((r['ways'], r['levels'], r['storeys'], r['instead']), (('w1', 'w2'), ([-3.0], [0.0]), 3.0, False))
        s.assertEqual(r['stranded'], dict(m=100.0, station=False))
        s.assertEqual(net.stats['joins refused two storeys apart, leaving a piece off the main one'], 1)
        # a passage one storey up, the main piece (1 km; the car park 100 m), its end 8 m from the stub: joined to the stub, which
        # its own refused join then leaves on the main piece
        net = net_of([STUB, CARPARK, ([(-1000.0, -8.0), (-8.0, -8.0)], 3, 'footway', {'level': '-2'})]); net.stats = collections.Counter()
        paths.join_loose(net, [], []); rep = paths.storey_screen(net)
        s.assertEqual([(e['ways'], e['instead'], e['stranded']) for e in rep['refused']], [(('w1', 'w2'), False, None)])
        s.assertEqual([(e['where'], e['ways'], e['storeys']) for e in rep['laid, fewer storeys apart']], [('loose', ('w3', 'w1'), 1.0)])

    def test_join_apart_leaves_a_piece_storeys_away_apart(s):
        net = paths.Net(); net.mp_storey = [({0.0}, False), ({-3.0}, False)]
        net.add([(0.0, 0.0), (1500.0, 0.0)], paths.attrs('footpath', True, False, 2), ('t',), ('w', 1, 0, 0), way=0)
        net.add([(300.0, 5.0), (1400.0, 7.0)], paths.attrs('path', True, False, 2), ('t',), ('w', 2, 0, 0), way=1)
        rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        s.assertEqual(rep[0]['laid'], 'refused'); s.assertIn('storeys apart', rep[0]['refused'])
        s.assertEqual([(r['where'], r['gap'], r['instead']) for r in net.storey_refused], [('apart', 3.0, False)])
        net.mp_storey[1] = ({-1.0}, False); net.storey_refused.clear(); net.lines = net.lines[:2]
        rep = paths.join_apart(net, paths.WalkGraph(net), [], [], [])
        s.assertEqual(rep[0]['laid'], 'laid'); s.assertEqual([(r['where'], r['gap']) for r in net.storey_laid], [('apart', 1.0)])


if __name__ == '__main__':
    unittest.main()
