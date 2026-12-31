"""plan.py's rule for repeated pieces: stairs, louvres and bars stay alike and evenly spaced once the bake has rounded them. Needs
numpy, shapely and mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    from cities.plan import GRID, Plan, courses
    from cities.painted import Mesh
except ImportError:
    Plan = None


@unittest.skipIf(Plan is None, 'needs the bake\'s Python')
class T(unittest.TestCase):
    def test_the_grid_is_the_bakes(s):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake.py')) as f: q = re.search(r'^Q = ([\d.]+)', f.read(), re.M)
        s.assertEqual(GRID, 1 / float(q[1]))

    def test_a_flight_is_even_however_its_building_is_turned(s):
        for turn in (0, 6.2, 31, 45, 77.7, 123.4, 260):
            S = Plan(151.21258, -33.86896, turn, 3.21); m = Mesh(); step = S.evenly(m, (1.03, 2.47, .11, .43, 0, .07), (0, .29, .17), 12); v = m.arrays()[0].reshape(12, 8, 3)
            r = np.round(v * 16) / 16; s.assertTrue(np.allclose(r, v, atol=1e-6), turn)              # the bake's rounding changes nothing
            s.assertTrue(np.allclose(v - v[:, :1], (v - v[:, :1])[:1], atol=1e-6), turn)              # every tread is the same tread
            d = np.diff(v[:, 0], axis=0); a = np.abs(d.sum(0)[:2]).argmax(); s.assertLess(np.ptp(d[:, 2]), 1e-6); s.assertLess(np.ptp(d[:, a]), 1e-6)      # the same rise and going
            line = v[0, 0] + np.outer(np.arange(12), [*(S.U * step[0] + S.V * step[1]), step[2]]); s.assertLess(np.abs(v[:, 0] - line).max(), 1 / 32 + 1e-6)

    def test_a_thin_piece_does_not_vanish(s):
        S = Plan(151.2, -33.87, 6.2, 0); m = Mesh(); S.evenly(m, (0, .02, 0, .02, 0, .01), (0, .3, 0), 3); v = m.arrays()[0]; s.assertGreater(min(np.ptp(v[:8], axis=0)), .06)

    def test_courses_are_even(s):
        z = courses(33.41, 35.5, .26); s.assertEqual(set(np.diff(z)), {.25}); s.assertTrue(np.allclose(z * 16 % 1, 0)); s.assertLess(z[-1], 35.5); s.assertGreaterEqual(z[-1] + .25, 35.5)


if __name__ == '__main__': unittest.main()
