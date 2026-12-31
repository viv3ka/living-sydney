"""The Mint (tools/bake/cities/sydney_mint.py): it stands on its mapped outline at the height worked out for it, and is drawn without
holes. Needs numpy, shapely and mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import os, sys, unittest
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY', 'sydney') != 'sydney': raise ImportError   # the map's frame is the city's
    from cities import sydney_mint as M
    from cities.painted import Paint
    import cities.sydney as C
except ImportError:
    M = None


def spread(models):
    v = np.concatenate([m[2] for m in models]); d = v[:, :2] - M.SITE.o; return d @ M.SITE.U, d @ M.SITE.V, v[:, 2]


@unittest.skipIf(M is None, 'needs the bake\'s Python, and Sydney')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = M.mint()

    def test_the_city_has_it(s): s.assertIn(('mint', 'mint'), C.HERITAGE); s.assertEqual({m[0] for m in s.all}, {'The Mint'})

    def test_it_fills_its_site(s):
        u, v, z = spread(s.all)
        for got, want in zip((u.min(), v.min(), u.max(), v.max()), (-34.5, -28.5, 38.8, 30.0)): s.assertLess(abs(got - want), .6)
        s.assertLess(z.min(), 30.5); s.assertTrue(46.5 < z.max() < 47.5)

    def test_the_hospital_stands_on_its_outline(s):
        p = Paint(); M.hospital(p); m = p.models('x'); u, v, z = spread(m); up = z > M.CAP
        for got, want in zip((u[up].min(), v[up].min(), u[up].max(), v[up].max()), (-21.2, -20.8, -6.7, 21.6)): s.assertLess(abs(got - want), 1.1)     # OpenStreetMap's

    def test_columns_and_bays(s): s.assertEqual((len(M.COLS), len(M.BAYS)), (13, 10)); s.assertTrue(all(a > b for a, b in zip(M.COLS, M.COLS[1:])))

    def test_a_balustrade_stays_between_its_posts(s): g = shapely.unary_union(M.fret(3., 1., 2.)); s.assertTrue(g.is_valid); s.assertTrue(np.allclose(g.bounds, (0, 1, 3, 2)))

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

    def test_it_is_not_too_heavy(s): s.assertLess(sum(len(m[3]) for m in s.all), 45000)


if __name__ == '__main__': unittest.main()
