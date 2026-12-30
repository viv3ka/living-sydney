"""The Harbour Bridge's cycleway ramp (tools/bake/cities/sydney_cycle_ramp.py): it holds to the published measures, meets the
decks and the ground it joins, and is drawn without holes. Needs numpy, shapely and mapbox_earcut, so it runs with the bake's
Python and is skipped by one without them."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY', 'sydney') != 'sydney': raise ImportError   # the map's frame is the city's
    from cities import sydney_cycle_ramp as R
    import cities.sydney as C
except ImportError:
    R = None


@unittest.skipIf(R is None, 'needs the bake\'s Python, and Sydney')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.ramp, k.wall = R.ramp(), R.viaduct()

    def test_width_and_the_parapet_cut_are_the_published_ones(s):
        s.assertAlmostEqual(2 * R.PAVED, 3.1); s.assertAlmostEqual(R.CUT[1] - R.CUT[0], 8.7)

    def test_falls_evenly_from_the_bridge_to_the_ground(s):
        p = shapely.get_coordinates(shapely.line_interpolate_point(R.LINE, np.arange(0, R.LINE.length, 1.0))); z = R.ramp_level(p); g = np.diff(z)
        s.assertAlmostEqual(z[0], R.TOP); s.assertAlmostEqual(z[-1], R.FOOT, delta=.05)
        s.assertLessEqual(g.max(), 1e-9); s.assertGreater(g.min(), -1 / 20)      # never steeper than a ramp for all may be

    def test_eased_centreline_keeps_to_the_surveyed_one(s):
        s.assertLess(shapely.hausdorff_distance(R.LINE, shapely.LineString(R.local(R.RAMP)), .05), .75)

    def test_stands_clear_of_the_viaduct(s):
        west, east = R.edges(); wall = shapely.Polygon(R.local(R.STATION)); deck = shapely.Polygon(np.vstack([west, east[::-1]]))
        s.assertTrue(deck.is_valid); s.assertGreater(deck.distance(wall), 1.0)

    def test_every_pier_is_under_the_deck(s):
        west, east = R.edges(); deck = shapely.Polygon(np.vstack([west, east[::-1]]))
        for x, y in R.local(R.PIERS): s.assertTrue(deck.contains(shapely.Point(x, y)))

    def test_ramp_cycleway_and_stairs_meet_at_one_level(s):
        top = R.local(R.RAMP[:1]); zg = np.array([34.0])
        for way in (142518156, 1465246920): s.assertAlmostEqual(float(R.deck_level(way, 8, top, np.array([50.0]), zg)[0]), R.TOP, delta=.01)
        s.assertAlmostEqual(float(R.deck_level(R.RAMP_WAY, 8, top, np.array([50.0]), zg)[0]), R.TOP)

    def test_leaves_other_decks_alone(s):
        far = np.array([[0.0, 0.0], [10.0, 0.0]]); s.assertIsNone(R.deck_level(1, 2, far, np.zeros(2), np.zeros(2)))
        s.assertIsNone(R.deck_level(1, 8, R.local(R.RAMP[:2]), np.zeros(2), np.zeros(2)))   # a path that is not one of the bridge's
        out = np.array([[250.0, 2700.0], [250.0, 2300.0]]); z = R.deck_level(None, None, out, np.array([33.0, 33.0]), np.array([33.0, 25.0]))
        s.assertEqual(z[0], 33.0); s.assertGreater(z[1], 44)                               # past the station a deck keeps its own height

    def test_rules_name_the_ways_the_model_draws(s): s.assertLessEqual(R.HAND_DRAWN, C.HAND_DRAWN)

    def test_pieces_are_whole(s):
        for m in s.ramp + s.wall:
            v, f = m[2], m[3]; s.assertTrue(np.isfinite(v).all()); s.assertLess(f.max(), len(v)); s.assertEqual(len(m), 7)

    def test_paving_covers_the_deck_once(s):
        z = lambda v: R.ramp_level(v) + .0625; stone = 0
        for m in s.ramp:
            t = m[2][m[3]]; on = np.abs(t[..., 2] - z(t.reshape(-1, 3)).reshape(-1, 3)).max(1) < .003
            a, b = t[on][:, 1, :2] - t[on][:, 0, :2], t[on][:, 2, :2] - t[on][:, 0, :2]; stone += float(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2)
        west, east = R.edges(); paved = shapely.Polygon(np.vstack([west, east[::-1]])).buffer(-(R.EDGE - R.PAVED)).area
        s.assertAlmostEqual(stone / paved, 1, delta=.03)


if __name__ == '__main__': unittest.main()
