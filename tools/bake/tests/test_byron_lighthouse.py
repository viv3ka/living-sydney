"""Cape Byron Lighthouse (tools/bake/cities/byron_lighthouse.py): it holds to the published height and the drawing's widths,
bears its name, and stands on its terrace. Needs numpy, shapely and mapbox_earcut, and Byron's frame."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY') != 'byron': raise ImportError   # the map's frame is the city's
    from cities import byron_lighthouse as L
    import cities.byron as C
except ImportError:
    L = None


@unittest.skipIf(L is None, 'needs the bake\'s Python, and CITY=byron')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.m = C.MODELS(); k.named = np.concatenate([e[2] for e in k.m if e[0]])

    def test_stands_22_m_to_the_dome_and_a_vane_over_it(s):
        s.assertAlmostEqual(L.DOME_TOP, 22.0, delta=.1); top = s.named[:, 2].max() - L.FLOOR; s.assertGreater(top, 22.0); s.assertLess(top, 23.5)

    def test_named_pieces_start_at_the_floor_and_the_terrace_has_no_name(s):
        s.assertAlmostEqual(s.named[:, 2].min(), L.FLOOR); s.assertEqual({e[0] for e in s.m}, {L.NAME, ''})
        s.assertAlmostEqual(min(e[2][:, 2].min() for e in s.m if not e[0]), L.BASE)

    def test_widths_are_the_drawings(s):
        s.assertAlmostEqual(2 * L.R_FOOT, 5.45, delta=.01); s.assertAlmostEqual(2 * L.R_TOP, 5.14, delta=.01); s.assertAlmostEqual(2 * L.R_BAL_IN, 6.32, delta=.01)
        x, n = s.named[:, 0], s.named[:, 1]; s.assertLess(max(np.ptp(x), np.ptp(n)), 15.5)      # the annexe's 13.1 m, its turrets, and its 7.7 degrees off north

    def test_every_piece_is_painted_and_well_formed(s):
        for e in s.m:
            s.assertEqual(len(e), 7); s.assertIn(e[5], (15, 16, 17, 18)); s.assertTrue(np.isfinite(e[2]).all()); s.assertLess(e[3].max(), len(e[2]))


if __name__ == '__main__': unittest.main()
