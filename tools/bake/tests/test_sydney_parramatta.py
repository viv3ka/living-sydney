"""Old Government House and St Patrick's Cathedral, Parramatta (tools/bake/cities/sydney_old_government_house.py, sydney_st_patricks.py):
each stands on its mapped outline at the height worked out for it, and is drawn without holes. Needs numpy, shapely and
mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import os, sys, unittest
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY', 'sydney') != 'sydney': raise ImportError   # the map's frame is the city's
    from cities import sydney_old_government_house as H, sydney_st_patricks as P
    from cities.plan import Plan, lancet
    import cities.sydney as C
except ImportError:
    H = None

# for each: its plan's frame, the box its mapped outlines fill there (u0, v0, u1, v1), and the lowest and highest its top may be above its ground
WHERE = {'Old Government House': (lambda: H.HOUSE, (-16.2, -27.8, 10.3, 27.3), 9.8, 10.6), "St Patrick's Cathedral, the old church": (lambda: P.SITE, (-4.7, -15.5, 19.8, 32.5), 37.2, 38.7),
         "St Patrick's Cathedral": (lambda: P.SITE, (-42.2, -3.9, 0, 22.6), 12.4, 13.4)}


@unittest.skipIf(H is None, 'needs the bake\'s Python, and Sydney')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = H.old_government_house() + P.st_patricks()

    def test_each_stands_where_it_is_mapped(s):
        s.assertEqual({m[0] for m in s.all}, set(WHERE))
        for name, (plan, box, lo, hi) in WHERE.items():
            f = plan(); v = np.concatenate([m[2] for m in s.all if m[0] == name]); d = v[:, :2] - f.o; u, n = d @ f.U, d @ f.V
            for got, want in zip((u.min(), n.min(), u.max(), n.max()), box): s.assertLess(abs(got - want), 1.6, name)
            s.assertGreater(v[:, 2].max() - f.z0, lo, name); s.assertLess(v[:, 2].max() - f.z0, hi, name); s.assertLess(v[:, 2].min(), f.z0 - 1.4, name)

    def test_the_city_has_them(s):
        s.assertIn(('old_government_house', 'old_government_house'), C.HERITAGE); s.assertIn(('st_patricks', 'st_patricks'), C.HERITAGE)

    def test_solids_are_closed_and_wound_outward(s):
        for m in s.all:
            v, f = np.asarray(m[2]), np.asarray(m[3]); s.assertTrue(np.isfinite(v).all()); _, k = np.unique(np.round(v, 4), axis=0, return_inverse=True); g = k.ravel()[f]
            g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; e = Counter(map(tuple, np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]])))
            s.assertFalse([x for x in e if e.get((x[1], x[0]), 0) != e[x]], (m[0], m[6]))
            up = list(range(len(v)))                                                # each connected solid encloses a positive volume
            def root(i):
                while up[i] != i: up[i] = up[up[i]]; i = up[i]
                return i
            for a, b, c in f: up[root(a)] = root(b); up[root(b)] = root(c)
            r = np.array([root(i) for i in f[:, 0]]); t = v[f] - v.mean(0); vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6
            s.assertGreater(min(vol[r == i].sum() for i in np.unique(r)), -1e-6, (m[0], m[6]))

    def test_a_plan_turns_with_its_bearing(s):
        f = Plan(151.0, -33.8, 90., 0.); a = f.at(0, 10) - f.at(0, 0); s.assertAlmostEqual(a[0], 10); s.assertAlmostEqual(a[1], 0)      # v runs east
        w = f.wall((0, 0), (4, 0)); s.assertAlmostEqual(w.L, 4); s.assertAlmostEqual(float(w.N[:2] @ f.V), -1)                            # and the wall at its foot faces back

    def test_a_lancet_fills_its_box(s):
        g = lancet(3., 1., 2., 5.); s.assertTrue(g.is_valid); s.assertTrue(np.allclose(g.bounds, (2.5, 2., 3.5, 5.)))

    def test_they_are_not_too_heavy(s): s.assertLess(sum(len(m[3]) for m in s.all), 40000)


if __name__ == '__main__': unittest.main()
