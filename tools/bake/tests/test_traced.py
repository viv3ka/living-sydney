"""Traced junctions (tools/bake/traced.py) on a made-up T: a main road east-west, a side street from the north with a give-way
sign, and a trace of the junction wider than the bake's own guess. Runs with the bake's Python, as test_junctions.py does."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np
    from shapely.geometry import LineString, Point, Polygon
    import junctions as jn, traced
except ImportError:
    jn = None

# degrees stand in for metres here: the test's "projection" leaves them as they are
SURFACE = [(-30, -7), (30, -7), (30, 7), (12, 7), (5, 25), (-5, 25), (-12, 7), (-30, 7)]
DOC = {'type': 'FeatureCollection', 'name': 'A made-up T', 'features': [
    {'type': 'Feature', 'properties': {'area:highway': 'primary', 'junction': 'yes'}, 'geometry': {'type': 'Polygon', 'coordinates': [SURFACE + SURFACE[:1]]}},
    {'type': 'Feature', 'properties': {'area:highway': 'traffic_island'}, 'geometry': {'type': 'Polygon', 'coordinates': [[(18, -1), (24, -1), (24, 1), (18, 1), (18, -1)]]}},
    {'type': 'Feature', 'properties': {'road_marking': 'dashed'}, 'geometry': {'type': 'LineString', 'coordinates': [(-12, 7), (12, 7)]}},
    {'type': 'Feature', 'properties': {'barrier': 'bollard'}, 'geometry': {'type': 'Point', 'coordinates': [8, 12]}}]}


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class Traced(unittest.TestCase):
    def setUp(s):
        s.roads = [jn.Road(LineString([(-100, 0), (0, 0), (100, 0)]), 14, 2, name='Main Rd'), jn.Road(LineString([(0, 0), (0, 20), (0, 80)]), 9, 5, name='Side St'),
                   jn.Road(LineString([(-20, -40), (-20, 40)]), 8, 2, name='Flyover', ok=False)]
        s.J = jn.build(s.roads, [(0.0, 20.0, 'give_way', {'direction': 'backward'})])
        s.before = len(s.J.paint)
        s.t = traced.read(DOC, lambda lon, lat: (lon, lat))
        traced.apply(s.J, s.roads, [s.t], skip={2})

    def test_reads_the_carriageway_its_island_and_its_line(s):
        s.assertEqual(s.t.cl, 2); s.assertAlmostEqual(s.t.surface.area, Polygon(SURFACE).area)
        s.assertEqual(len(s.t.islands), 1); s.assertEqual([pat for _, pat in s.t.paint], [jn.GIVE_WAY])

    def test_the_trace_is_the_only_surface_there(s):
        s.assertTrue(any(g.equals(s.t.surface) for g, _ in s.J.polys))
        s.assertFalse(any(g.intersects(s.t.surface) for g, _ in s.J.polys if not g.equals(s.t.surface)))

    def test_the_through_road_runs_on_without_its_edge_lines(s):
        s.assertNotIn(0, s.J.cut)
        s.assertIn((70.0, 130.0, jn.EDGE_LEFT | jn.EDGE_RIGHT), [(round(a, 3), round(b, 3), f) for a, b, f in s.J.edge[0]])

    def test_the_side_street_is_cut_back_to_the_traced_kerb(s):
        s.assertEqual([(round(a, 3), round(b, 3)) for a, b in s.J.cut[1]], [(0.0, 25.0)])

    def test_a_bridge_over_it_is_left_alone(s):
        s.assertNotIn(2, s.J.cut); s.assertNotIn(2, s.J.edge)

    def test_the_bakes_give_way_line_goes_and_the_traced_line_comes(s):
        s.assertEqual(s.before, 1)
        s.assertEqual(len(s.J.paint), 1); p, w, pat, cl = s.J.paint[0]
        s.assertEqual((w, pat, cl), (traced.LINE_W, jn.GIVE_WAY, 2)); s.assertEqual(len(s.J.islands), 1); s.assertEqual(len(s.J.traced), 1)


if __name__ == '__main__':
    unittest.main()
