"""The row across Flinders Street from the station (tools/bake/cities/flinders/): closed, wound outward, each as high as the survey has it and on
its own plot, and light enough to draw. Needs the bake's Python:
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_flinders.py'"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import mapbox_earcut, numpy as np, scipy, shapely
    if os.environ.get('CITY') != 'melbourne': raise ImportError
    import lod
    from test_melbourne_landmarks import solids
    from cities.melbourne_flinders import BUILDINGS, ROW
    from cities.melbourne_com import HAND_BUILT
    from cities.flinders.kit import Kit
except ImportError:
    lod = None

# the highest point, m AHD; the plot along the street (the awnings run over the footpath); the most triangles
WANT = {"Young and Jackson's": (22.9, 110.4, 141.8, 27000), '222 Flinders Street': (20.3, 100.3, 110.5, 3500), '238 Flinders Street': (55.0, 60.2, 80.4, 16000), '244 Flinders Street': (30.7, 40.2, 60.4, 5000),
        '250 Flinders Street': (27.6, 26.6, 40.4, 10000), 'The Mutual Store': (36.8, -1.2, 21.6, 25000), 'The Empire Building': (26.3, -21.5, 1.1, 20000), 'The Empire Apartments': (45.6, -20.4, 18.9, 5000), 'Town Hall Station building site': (18.2, 80.7, 143.7, 12000), 'DoubleTree Flinders Street': (66.2, -32.9, -19.9, 7000),
        'Riverview House': (72.1, -64.6, -23.6, 27000), 'Hosies': (51.5, -110.6, -87.2, 14000), 'The Rocke Tompsitt Building': (32.5, -132.4, -112.4, 38000)}


@unittest.skipIf(lod is None, "needs the bake's Python, and Melbourne")
class Flinders(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = [f() for f in BUILDINGS]

    def test_every_solid_is_closed_and_wound_outward(s):
        for ps in s.all:
            for p in ps:
                for f in solids(p[2], p[3]):
                    e = [tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])]; own = set(e); s.assertEqual(len(own), len(e), p[0]); s.assertTrue(all((b, a) in own for a, b in own), p[0])
                    t = p[2][f] - p[2][f[0, 0]]; s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), -1e-6, p[0])

    def test_each_keeps_to_its_plot_and_height(s):
        F = Kit().F; s.assertEqual({ps[0][0] for ps in s.all}, set(WANT))
        for ps in s.all:
            top, a0, a1, _ = WANT[ps[0][0]]; v = np.concatenate([p[2] for p in ps]) - F.O; b, a = v @ F.B, v @ F.A; s.assertAlmostEqual(v[:, 2].max(), top, delta=.3, msg=ps[0][0])
            s.assertTrue(a.min() > a0 and a.max() < a1 and b.max() < -43.4 and b.min() > -119, (ps[0][0], a.min(), a.max(), b.min(), b.max()))

    def test_each_is_light_enough_and_lighter_with_distance(s):
        for ps in s.all:
            near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
            s.assertLess(near, WANT[ps[0][0]][3], ps[0][0]); s.assertLess(mid, max(near / 3, 14000), ps[0][0]); s.assertLess(far, max(mid / 2, 200), ps[0][0])

    def test_replace_the_councils_blocks(s): s.assertLessEqual(ROW, HAND_BUILT)


if __name__ == '__main__': unittest.main()
