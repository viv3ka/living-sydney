"""Measured junctions (tools/bake/traced.py) on a made-up T: a main road east-west, a side street from the north with a
give-way sign, and the junction given first as an outline wider than the bake's own guess, then as a fit: a few numbers laid
on the roads' centrelines. Runs with the bake's Python, as test_junctions.py does."""
import math, os, sys, unittest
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


FIT = {'name': 'A made-up T', 'node': [0, 0], 'highway': 'primary', 'through': {'toward': 90, 'left': 5.0, 'right': 6.0},
       'sides': [{'name': 'Side St', 'at': 0.0, 'bearing': 0.0, 'width': 8.0, 'radius': {'left': 3.0, 'right': 6.0}}],
       'islands': [{'from': -30.0, 'to': -24.0, 'width': 2.0}]}


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class Fitted(unittest.TestCase):
    def setUp(s):
        s.roads = [jn.Road(LineString([(-100, 0), (0, 0), (100, 0)]), 14, 2, name='Main Rd'), jn.Road(LineString([(0, 0), (0, 20), (0, 80)]), 9, 5, name='Side St')]
        s.J = jn.build(s.roads); s.f = traced.read_fit(FIT, lambda lon, lat: (lon, lat))

    def test_straight_kerbs_and_a_true_arc_at_each_corner(s):
        t = traced.fitted(s.f, s.J.list[0], whole=True)
        # the road as far as the junction knows it (100 m each way), the side street's 40 m beyond the 5 m it shares with the
        # road, and at each corner what an arc of its radius leaves outside it: r squared times (1 - pi / 4)
        s.assertAlmostEqual(t.surface.area, 200 * 11 + 8 * 35 + (3 ** 2 + 6 ** 2) * (1 - math.pi / 4), delta=0.3)
        # looking out along the side street its left is west: the 3 m arc there is centred 3 m off both kerbs, the 6 m one to the east 6 m off
        for x, inside in ((-5.5, True), (-6.5, False), (8.0, True), (9.0, False)): s.assertEqual(t.surface.contains(Point(x, 5.2)), inside, x)

    def test_the_edge_line_carries_on_across_the_mouth(s):
        t = traced.fitted(s.f, s.J.list[0])
        (p, pat), = t.paint; s.assertEqual(pat, jn.GIVE_WAY)
        # from near where one arc leaves the road's kerb to near where the other does
        s.assertAlmostEqual(float(np.hypot(*(p[-1] - p[0]))), 8 + 3 + 6, delta=3.0); s.assertGreater(p[:, 0].min(), -7.0); s.assertLess(p[:, 0].max(), 10.0); s.assertTrue(np.allclose(p[:, 1], 5.0))

    def test_the_surface_reaches_only_as_far_as_the_junction_does(s):
        t = traced.fitted(s.f, s.J.list[0]); x0, y0, x1, y1 = t.surface.bounds
        s.assertAlmostEqual(x0, -30 - traced.BEYOND, delta=0.1); s.assertAlmostEqual(x1, 4 + 6 + traced.BEYOND, delta=1.0); s.assertAlmostEqual(y1, 40.0, delta=0.1)
        s.assertEqual(len(t.islands), 1); s.assertAlmostEqual(t.islands[0].area, 2 * 4 + math.pi, delta=0.2)

    def test_it_takes_the_junctions_place(s):
        traced.apply(s.J, s.roads, [s.f])
        s.assertEqual(s.J.stats['traced'], 1); s.assertEqual(len(s.J.polys), 1); s.assertNotIn(0, s.J.cut)
        (a, b), = s.J.cut[1]; s.assertAlmostEqual(a, 0.0); s.assertAlmostEqual(b, 40.0, delta=0.1)
        # the side street's centre line is painted from the through road's kerb out, with the broken edge line across the mouth
        s.assertEqual(sorted(pat for _, _, pat, _ in s.J.paint), [jn.SOLID, jn.GIVE_WAY])

    def test_surfaces_elsewhere_are_left_as_they_were(s):
        # half a square metre of some other junction, and one in two parts: neither is near, so neither is touched
        small = Polygon([(80, 20), (80.5, 20), (80.5, 21), (80, 21)])
        two = small.union(Polygon([(90, 20), (95, 20), (95, 25), (90, 25)]))
        s.J.polys += [(small, 5), (two, 5)]; traced.apply(s.J, s.roads, [s.f])
        s.assertTrue(any(g is small for g, _ in s.J.polys)); s.assertTrue(any(g is two for g, _ in s.J.polys)); s.assertEqual(len(s.J.polys), 3)

    def test_a_fit_far_from_any_junction_is_left_out(s):
        f = traced.read_fit({**FIT, 'node': [50, 0]}, lambda lon, lat: (lon, lat)); traced.apply(s.J, s.roads, [f])
        s.assertEqual(s.J.stats['traced'], 0); s.assertEqual(s.J.stats['fits with no junction'], 1)


if __name__ == '__main__':
    unittest.main()
