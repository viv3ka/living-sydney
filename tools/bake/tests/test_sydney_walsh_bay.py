"""The Walsh Bay wharves (tools/bake/cities/sydney_walsh_bay.py): each stands on its mapped outline at a believable height, and
is drawn without holes. Needs numpy, shapely and mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import os, sys, unittest
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY', 'sydney') != 'sydney': raise ImportError   # the map's frame is the city's
    from cities import sydney_walsh_bay as B
    import cities.sydney as C
except ImportError:
    B = None

# the middle of each building's mapped outline, in local metres, and the heights its top may have above the sea
WHERE = {'Pier One': ((-110, 1622), 16, 21), 'Pier 2/3': ((-231, 1568), 19, 23), 'Wharf 4/5': ((-322, 1505), 19, 23), 'The Pier Apartments': ((-422, 1464), 19, 25),
         'Pier 8/9': ((-523, 1433), 19, 24), 'Walsh Bay shore shed, by 4/5': ((-304, 1391), 17, 23), 'Walsh Bay shore shed': ((-243, 1447), 17, 23), 'Walsh Bay shore shed, west': ((-482, 1335), 20, 24), 'Walsh Bay shore shed, middle': ((-372, 1346), 20, 24)}


@unittest.skipIf(B is None, 'needs the bake\'s Python, and Sydney')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = B.walsh_bay()

    def test_each_stands_where_it_is_mapped(s):
        s.assertEqual({m[0] for m in s.all}, {*WHERE, 'Walsh Bay wharves'})
        for name, ((x, n), lo, hi) in WHERE.items():
            v = np.concatenate([m[2] for m in s.all if m[0] == name]); mid = (v.min(0) + v.max(0)) / 2
            s.assertLess(np.hypot(mid[0] - x, mid[1] - n), 9, name); s.assertGreater(v[:, 2].max(), lo, name); s.assertLess(v[:, 2].max(), hi, name)
            s.assertLess(v[:, 2].min(), 2.4, name)                                  # the ground there is 2.4 m and more: no wall hangs over it

    def test_piles_reach_under_the_water_and_stop_at_the_deck(s):
        v = np.concatenate([m[2] for m in s.all if m[0] == 'Walsh Bay wharves']); s.assertLess(v[:, 2].min(), -2); s.assertLess(v[:, 2].max(), 4)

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

    def test_rules_name_the_stairs_the_model_draws(s): s.assertLessEqual(B.STAIR_WAYS, C.HAND_DRAWN)

    def test_is_not_too_heavy(s): s.assertLess(sum(len(m[3]) for m in s.all), 65000)


if __name__ == '__main__': unittest.main()
