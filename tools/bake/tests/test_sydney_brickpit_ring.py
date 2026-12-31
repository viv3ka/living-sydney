"""The Brickpit Ring (tools/bake/cities/sydney_brickpit_ring.py): it stands on its mapped circle over a pit left deep enough for it, and is
drawn without holes. Needs numpy, shapely and mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import os, sys, unittest
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    if os.environ.get('CITY', 'sydney') != 'sydney': raise ImportError   # the map's frame is the city's
    from cities import sydney_brickpit_ring as M
    from geo import fwd
    import cities.sydney as C
except ImportError:
    M = None


@unittest.skipIf(M is None, 'needs the bake\'s Python, and Sydney')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.all = M.brickpit_ring()

    def test_the_city_has_it(s):
        s.assertIn(('brickpit_ring', 'brickpit_ring'), C.MODERN); s.assertEqual({m[0] for m in s.all}, {'Brickpit Ring'})
        s.assertLessEqual({M.RING_WAY, M.WEST_WAY, M.NORTH_WAY}, C.HAND_DRAWN)     # so the bake lays no deck of its own there

    def test_it_stands_on_its_circle(s):
        v = np.concatenate([m[2] for m in s.all]); d = v[:, :2] - M.O; r = np.hypot(*d.T)
        s.assertGreater(r.min(), 80); s.assertTrue(np.diff(np.sort(np.arctan2(*d.T))).max() < .02)     # nothing in the middle, no gap round it
        s.assertTrue(abs(d[:, 1].min() + 92) < 3 and abs(d[:, 0].max() - 92) < 3)                                      # no bridge on these two sides
        s.assertLess(v[:, 2].min(), -19); s.assertTrue(M.DECK + M.HEAD < v[:, 2].max() < M.DECK + M.NORTH_RISE + 3)

    def test_people_walk_on_its_deck(s):
        p = np.array([M.O + 87.7 * np.array([np.sin(a), np.cos(a)]) for a in (0., 1.5, 4.)]); z = np.zeros(3)
        s.assertTrue(np.allclose(C.deck_level(M.RING_WAY, 9, p, z, z), M.DECK, atol=.1))

    def test_the_pit_lies_open_under_it(s):
        pit = shapely.Polygon(np.column_stack(fwd(*np.array(C.PITS[0][0], 'f8').T))); a = np.arange(0, 2 * np.pi, .1); level = C.PITS[0][1]
        s.assertTrue(pit.is_valid); s.assertLess(abs(M.DECK - level - 22), .5)
        s.assertGreater(np.mean(shapely.contains_xy(pit, M.O[0] + 88 * np.sin(a), M.O[1] + 88 * np.cos(a))), .8)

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

    def test_it_is_not_too_heavy(s): s.assertLess(sum(len(m[3]) for m in s.all), 56000)


if __name__ == '__main__': unittest.main()
