"""tunnels.py: a line's tunnels at its stations' published depths. Needs numpy."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import tunnels
except ImportError:
    np = None


@unittest.skipIf(np is None, 'needs numpy')
class Tunnels(unittest.TestCase):
    def setUp(s):
        s.x = np.arange(0, 6000, 20.); s.p = np.column_stack([s.x, s.x * 0]); s.u = (s.x >= 1000) & (s.x <= 5000); s.g = np.where(np.abs(s.x - 4000) < 300, 25, 50.)
        s.known = [(2000, 30, 'below', 25, 90), (4000, 0, 'level', -40, 0)]
    def test_known_places_have_their_depths_and_it_is_straight_between(s):
        y = tunnels.levels(s.p, s.u, s.g, s.known); at = lambda x: y[int(x / 20)]
        s.assertEqual([at(1920), at(2000), at(2080), at(4000)], [25, 25, 25, -40]); s.assertAlmostEqual(at(3040), 25 - 65 * 950 / 1910, 3)
    def test_it_leaves_the_open_line_alone_and_starts_shallow_at_its_mouths(s):
        y = tunnels.levels(s.p, s.u, s.g, s.known); s.assertTrue(np.isnan(y[~s.u]).all()); s.assertFalse(np.isnan(y[s.u]).any()); s.assertEqual(y[50], 44); s.assertEqual(y[250], 44)
    def test_it_keeps_its_cover_under_a_dip(s):
        g = np.where(np.abs(s.x - 2600) < 60, 10., 50.); y = tunnels.levels(s.p, s.u, g, s.known[:1]); s.assertTrue((g - y)[(s.x > 1200) & (s.x < 4800)].min() >= tunnels.COVER)
        s.assertEqual(y[130], 1); s.assertLess(np.abs(np.diff(y[60:240])).max() / 20, tunnels.SLOPE + 1e-6)
    def test_a_tunnel_with_no_known_place_runs_just_under_the_ground(s):
        u = s.u | (s.x > 5400) & (s.x < 5700); y = tunnels.levels(s.p, u, s.g, s.known); d = (s.g - y)[s.x > 5400][1:14]; s.assertTrue((d >= tunnels.MOUTH).all() and (d <= tunnels.COVER).all())
    def test_a_line_with_no_known_place_is_left(s):
        s.assertTrue(np.isnan(tunnels.levels(s.p, s.u, s.g, [(2000, 900, 'below', 25, 90)])).all())
    def test_relaying_a_baked_line_mends_the_open_line_at_its_mouths_but_not_its_decks(s):
        f = s.u.astype(int); f[:30] = 2; z = np.where(f == 2, 70., np.where(f, 3., 40.)); line = np.column_stack([s.p[:, 0], -s.p[:, 1], z, f]).reshape(-1).tolist()
        q = np.array(tunnels.relay(line, lambda x, n: np.interp(x, s.x, s.g), s.known)).reshape(-1, 4); s.assertTrue((q[:30, 2] == 70).all()); s.assertGreater(q[42, 2], 47); s.assertLess(q[42, 2], 50.4); s.assertEqual(q[35, 2], 40); s.assertAlmostEqual(q[100, 2], 25, 0); s.assertTrue((q[:, 3] == f).all())
