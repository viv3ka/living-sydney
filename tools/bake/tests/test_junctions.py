"""Junctions (tools/bake/junctions.py) on made-up roads: a T, a crossroads with signals, a zebra away from any junction, and a
dual carriageway's two junctions. Needs numpy and shapely, so it runs with the bake's Python (.geo/venv/bin/python -m unittest
discover -s tools/bake/tests) and is skipped by a Python without them."""
import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np
    from shapely.geometry import LineString, Point
    import junctions as jn
except ImportError:   # the standard library's Python, which tests/bake-python.test.ts may run
    jn = None


def road(pts, w, cl, **kw): return jn.Road(LineString(pts), w, cl, **kw)


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class T(unittest.TestCase):
    def setUp(s):
        # a main road east-west through the origin, 14 m wide; a side street 9 m wide coming in from the north
        s.roads = [road([(-100, 0), (0, 0), (100, 0)], 14, 2, name='Main Rd'), road([(0, 0), (0, 20), (0, 80)], 9, 5, name='Side St')]
        s.J = jn.build(s.roads)

    def test_one_priority_junction(s):
        s.assertEqual(len(s.J.list), 1); s.assertEqual(s.J.list[0].kind, 'priority')

    def test_main_road_runs_on_and_the_side_street_is_cut_back(s):
        s.assertNotIn(0, s.J.cut)
        (a, b), = s.J.cut[1]
        s.assertAlmostEqual(a, 0.0)
        s.assertAlmostEqual(b, 7 + jn.LINE_BACK, places=1)    # its lines begin just back from the main road's kerb line

    def test_main_road_edge_line_breaks_across_the_mouth(s):
        # on the north side: the way's left, out to the kerb returns' ends either side (half the side street, then the radius)
        out = 4.5 + jn.RADIUS[5]
        s.assertEqual(sorted(s.J.edge[0]), [(100 - out, 100, jn.EDGE_LEFT), (100, 100 + out, jn.EDGE_LEFT)])

    def test_side_street_surface_turns_the_corners(s):
        (g, cl), = s.J.polys
        s.assertEqual(cl, 2); s.assertTrue(g.is_valid)
        s.assertTrue(g.contains(Point(0, 7 - jn.EDGE_IN / 2)))       # a little under the main road, so no gap shows
        s.assertFalse(g.contains(Point(0, 0)))                        # not over its lanes
        s.assertFalse(g.contains(Point(0, -6)))                       # nor its far side
        # the kerb return: the corner of the block (side street's kerb meets main road's) is road now, but the block's
        # inside is not
        s.assertTrue(g.contains(Point(4.5 + 0.6, 7 + 0.6)))
        s.assertFalse(g.contains(Point(4.5 + 4, 7 + 4)))

    def test_no_lines_without_a_sign(s):
        s.assertEqual(s.J.paint, [])

    def test_an_unmarked_crossing_does_not_hold_the_line_back(s):
        # people cross the side street at the kerb ramps, 8 m in; the give-way line stays at the main road's kerb line
        roads = [s.roads[0], road([(0, 0), (0, 8), (0, 20), (0, 80)], 9, 5)]     # the crossing is a vertex of the way, as in OSM
        J = jn.build(roads, [(0, 20, 'give_way', {}), (0, 8, 'crossing', {'crossing': 'unmarked'})])
        (pts, w, pat, cl), = J.paint
        s.assertTrue(np.allclose(pts[:, 1], 7.6, atol=0.01))
        J = jn.build(roads, [(0, 20, 'give_way', {}), (0, 8, 'crossing', {'crossing': 'zebra'})])
        line = [p for p in J.paint if p[2] == jn.GIVE_WAY][0]
        s.assertGreater(line[0][0, 1], 8 + jn.CROSSING_W / 2)

    def test_give_way_sign_paints_the_incoming_half(s):
        J = jn.build(s.roads, [(0, 20, 'give_way', {})])
        (pts, w, pat, cl), = J.paint
        s.assertEqual(pat, jn.GIVE_WAY)
        # at the main road's edge, across the side street's left half looking in (its right half looking out): x 0..4.5
        s.assertTrue(np.allclose(sorted(pts[:, 0]), [0, 4.5], atol=0.01)); s.assertTrue(np.allclose(pts[:, 1], 7.6, atol=0.01))


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class Signals(unittest.TestCase):
    def setUp(s):
        s.roads = [road([(-100, 0), (0, 0), (100, 0)], 14, 2), road([(0, -100), (0, 0), (0, 12), (0, 25), (0, 100)], 12, 3)]
        s.crossings = [(0, 12, 'crossing', {'crossing': 'traffic_signals'})]
        s.J = jn.build(s.roads, [(0, 0, 'traffic_signals', {})] + s.crossings)

    def test_every_arm_stops_at_the_junction(s):
        j, = s.J.list
        s.assertEqual(j.kind, 'signals')
        for k in (0, 1):
            (a, b), = s.J.cut[k]                      # one cut, either side of the junction's node 100 m along
            s.assertLess(a, 100 - 6); s.assertGreater(b, 100 + 6)
        (g, cl), = s.J.polys
        s.assertTrue(g.contains(Point(0, 0))); s.assertTrue(g.is_valid)

    def test_four_stop_lines_one_behind_the_crossing(s):
        stops = [p for p in s.J.paint if p[2] == jn.SOLID]
        s.assertEqual(len(stops), 4)
        north = [p for p in stops if p[0][:, 1].min() > 5]
        (pts, w, pat, cl), = north
        s.assertGreater(pts[0, 1], 12 + jn.CROSSING_W / 2)          # behind the crossing
        s.assertTrue(np.allclose(sorted(pts[:, 0]), [0, 6], atol=0.01))    # coming south, on the east half (driving on the left)
        s.assertIn(1, s.J.plain)                                      # no lane lines between the junction and the stop line

    def test_signals_crossing_paints_two_broken_lines(s):
        cr = [p for p in s.J.paint if p[1] == jn.CROSSING_W]
        (pts, w, pat, cl), = cr
        s.assertEqual(pat, jn.DASHES); s.assertTrue(np.allclose(sorted(pts[:, 0]), [-6, 6], atol=0.01))

    def test_a_signal_on_the_approach_marks_the_junction(s):
        J = jn.build(s.roads, [(0, 25, 'traffic_signals', {})])
        s.assertEqual(J.list[0].kind, 'signals')
        north = [p for p in J.paint if p[0][:, 1].min() > 5]
        s.assertTrue(np.allclose(north[0][0][:, 1], 25, atol=0.01))   # the stop line where the signal is mapped


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class Crossings(unittest.TestCase):
    def test_zebra_away_from_junctions(s):
        J = jn.build([road([(0, 0), (50, 0), (100, 0)], 10, 4)], [(50, 0, 'crossing', {'crossing': 'zebra'})])
        (pts, w, pat, cl), = J.paint
        s.assertEqual(pat, jn.ZEBRA); s.assertEqual(J.list, [])

    def test_unmarked_crossing_paints_nothing(s):
        J = jn.build([road([(0, 0), (50, 0), (100, 0)], 10, 4)], [(50, 0, 'crossing', {'crossing': 'unmarked'})])
        s.assertEqual(J.paint, [])

    def test_mid_block_signals_stop_both_ways(s):
        J = jn.build([road([(0, 0), (50, 0), (100, 0)], 10, 4)], [(50, 0, 'traffic_signals', {'crossing': 'traffic_signals'})])
        stops = sorted([p for p in J.paint if p[2] == jn.SOLID], key=lambda p: p[0][0, 0])
        s.assertEqual(len(stops), 2)
        west, east = stops
        s.assertLess(west[0][0, 0], 50); s.assertTrue(np.allclose(sorted(west[0][:, 1]), [0, 5]))   # eastbound keeps left: north...
        s.assertGreater(east[0][0, 0], 50); s.assertTrue(np.allclose(sorted(east[0][:, 1]), [-5, 0]))

    def test_patterns(s):
        P = jn._pattern
        s.assertEqual(P({'crossing:markings': 'zebra'}), jn.ZEBRA); s.assertEqual(P({'crossing': 'marked'}), jn.ZEBRA)
        s.assertEqual(P({'crossing:markings': 'lines'}), jn.LINES); s.assertEqual(P({'crossing': 'traffic_signals'}), jn.DASHES)
        s.assertEqual(P({'crossing': 'uncontrolled'}), jn.ZEBRA); s.assertIsNone(P({'crossing': 'unmarked'}))
        s.assertIsNone(P({'crossing:markings': 'no', 'crossing': 'traffic_signals'}))


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class SplitWays(unittest.TestCase):
    """OpenStreetMap splits a street into several ways wherever its tags change; a junction's arm carries on across the split."""
    def setUp(s):
        # the side street of the T is two ways, split 4 m from the main road's middle
        s.roads = [road([(-100, 0), (0, 0), (100, 0)], 14, 2), road([(0, 0), (0, 4)], 9, 5), road([(0, 4), (0, 20), (0, 80)], 9, 5)]

    def test_the_arm_runs_on_into_the_next_way(s):
        J = jn.build(s.roads, [(0, 20, 'give_way', {})])
        j, = J.list; side = [a for a in j.arms if a.k == 1][0]
        s.assertGreater(side.len, 70); s.assertFalse(side.jend)
        (pts, w, pat, cl), = J.paint                                   # the sign on the second way still makes the line
        s.assertEqual(pat, jn.GIVE_WAY); s.assertTrue(np.allclose(pts[:, 1], 7.6, atol=0.01))
        s.assertEqual(J.cut[1], [(0.0, 4.0)])                          # the first way is cut whole, the second up to the line
        (a, b), = J.cut[2]; s.assertAlmostEqual(a, 0.0); s.assertAlmostEqual(b, 3.6, places=1)

    def test_signals_crossing_past_the_split_is_the_junctions(s):
        roads = s.roads[:2] + [road([(0, 4), (0, 12), (0, 80)], 9, 5)]
        J = jn.build(roads, [(0, 0, 'traffic_signals', {}), (0, 12, 'crossing', {'crossing': 'traffic_signals'})])
        stops = [p for p in J.paint if p[2] == jn.SOLID and p[0][:, 1].min() > 5]
        s.assertEqual(len(stops), 1)                                   # one stop line on that arm, behind the crossing
        s.assertGreater(stops[0][0][0, 1], 12 + jn.CROSSING_W / 2)

    def test_one_crossing_mapped_twice_is_painted_once(s):
        roads = [road([(0, 0), (50, 0), (53, 0), (100, 0)], 10, 4)]
        J = jn.build(roads, [(50, 0, 'crossing', {'crossing': 'zebra'}), (53, 0, 'crossing', {'crossing': 'uncontrolled'})])
        s.assertEqual(len(J.paint), 1); s.assertEqual(J.stats['crossings merged'], 1)


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class DualCarriageway(unittest.TestCase):
    def test_median_crossing_left_between_the_cuts_has_no_lines(s):
        # two one-way carriageways 16 m apart, a side street crossing both (its vertices at -8 and 8 are 72 and 88 m along it)
        roads = [road([(-100, 8), (0, 8), (100, 8)], 8, 2, one=1), road([(100, -8), (0, -8), (-100, -8)], 8, 2, one=1),
                 road([(0, -80), (0, -8), (0, 8), (0, 80)], 9, 5)]
        J = jn.build(roads)
        s.assertEqual(len(J.list), 2)
        drawn = jn.merged(J.cut[2] + J.plain[2])
        s.assertTrue(any(a <= 72 + 0.01 and b >= 88 - 0.01 for a, b in drawn))
        for g, cl in J.polys: s.assertTrue(g.is_valid)

    def test_two_divided_roads_crossing_pave_the_median_between_their_four_junctions(s):
        roads = [road([(-100, 8), (-8, 8), (8, 8), (100, 8)], 8, 2, one=1), road([(100, -8), (8, -8), (-8, -8), (-100, -8)], 8, 2, one=1),
                 road([(-8, -100), (-8, -8), (-8, 8), (-8, 100)], 8, 2, one=1), road([(8, 100), (8, 8), (8, -8), (8, -100)], 8, 2, one=1)]
        J = jn.build(roads, [(x, y, 'traffic_signals', {}) for x in (-8, 8) for y in (-8, 8)])
        s.assertEqual(len(J.list), 4); s.assertEqual(J.stats['medians'], 1)
        s.assertTrue(any(g.contains(Point(0, 0)) for g, cl in J.polys))

    def test_no_stop_line_on_the_link_between_the_carriageways_at_signals(s):
        roads = [road([(-100, 8), (0, 8), (100, 8)], 8, 2, one=1), road([(100, -8), (0, -8), (-100, -8)], 8, 2, one=1),
                 road([(0, -80), (0, -8), (0, 8), (0, 80)], 9, 5)]
        J = jn.build(roads, [(0, 8, 'traffic_signals', {}), (0, -8, 'traffic_signals', {})])
        stops = [p for p in J.paint if p[2] == jn.SOLID]
        s.assertFalse([p for p in stops if abs(p[0][:, 1]).max() < 8])   # none between the carriageways
        s.assertEqual(len(stops), 4)        # the side street's two approaches, and one on each carriageway


if __name__ == '__main__':
    unittest.main()
