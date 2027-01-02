"""Trinity College's buildings (tools/bake/cities/trinity/): closed, wound outward, each as high as it says and on its own plot, and light enough to
draw. Each file states its own TOP, PLOT and MOST, so a building can be redrawn without touching this. Needs the bake's Python:
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_trinity.py'"""
import importlib, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import mapbox_earcut, numpy as np, scipy, shapely
    if os.environ.get('CITY') != 'melbourne': raise ImportError
    import lod
    from test_melbourne_landmarks import solids
    from cities.melbourne_trinity import BUILDINGS, COLLEGE
    from cities.melbourne_com import HAND_BUILT
    from cities.trinity.kit import Kit
except ImportError:
    lod = None


@unittest.skipIf(lod is None, "needs the bake's Python, and Melbourne")
class Trinity(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = [(importlib.import_module(f.__module__), f()) for f in BUILDINGS]

    def test_every_solid_is_closed_and_wound_outward(s):
        for _, ps in s.all:
            for p in ps:
                for f in solids(p[2], p[3]):
                    e = [tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])]; own = set(e); s.assertEqual(len(own), len(e), p[0]); s.assertTrue(all((b, a) in own for a, b in own), p[0])
                    t = p[2][f] - p[2][f[0, 0]]; s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), -1e-6, p[0])

    def test_each_keeps_to_its_plot_and_height(s):
        F = Kit().F
        for M, ps in s.all:
            v = np.concatenate([p[2] for p in ps]) - F.O; b, a = v @ F.B, v @ F.A; b0, b1, a0, a1 = M.PLOT; s.assertAlmostEqual(v[:, 2].max(), M.TOP, delta=.3, msg=ps[0][0])
            s.assertTrue(b.min() > b0 and b.max() < b1 and a.min() > a0 and a.max() < a1, (ps[0][0], b.min(), b.max(), a.min(), a.max()))

    def test_each_is_light_enough_and_lighter_with_distance(s):
        for M, ps in s.all:
            near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
            s.assertLess(near, M.MOST, ps[0][0]); s.assertLess(mid, max(near / 3, 14000), ps[0][0]); s.assertLess(far, max(mid / 2, 200), ps[0][0])

    def test_replace_the_councils_blocks(s): s.assertLessEqual(COLLEGE, HAND_BUILT)


if __name__ == '__main__': unittest.main()
