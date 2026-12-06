"""compare_city.py on tree tiles written by the bake's own codec: a pool may give the bake's own trees a taxon, a map's
source, hsrc 2 and basis 1, and nothing else; a survey from the air's crowns are counted apart from the councils' trees. Standard library, and numpy where a test says so (the codec needs it)."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try: import numpy as np
except ImportError: np = None

BUSH, STREET = 1 << 14, 3 << 14   # q's bits 14-15: where the tree stands (tree_hook.py)
COS, MAP = 1, 2                   # trees.json's sources: [null, the council's, a map's]
POOLED = MAP | (2 << 10) | (1 << 12)


def tile(t, k, q, c):
    import codec
    with tempfile.TemporaryDirectory() as d:
        codec.write(os.path.join(d, 't'), {}, {'t': np.array(t, 'i2'), 'k': np.array(k, '<u2'), 'q': np.array(q, '<u2'), 'c': np.array(c, 'u1')})
        with open(os.path.join(d, 't.gz'), 'rb') as f: return f.read()


@unittest.skipIf(np is None, 'numpy is not installed')
class Pools(unittest.TestCase):
    T = [[10, 0, 20, 80], [30, 2, 40, 120], [50, 1, 60, 95], [70, 3, 80, 60], [90, 0, 10, 290]]

    def old(self):
        # four of the bake's own, no taxon; the council's fig, taxon 5
        return tile(self.T, [0, 0, 0, 0, 5], [BUSH, BUSH, BUSH, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200])

    def run_(self, new):
        import compare_city as cc
        return cc.tree_tile(self.old(), new, maps=((), {MAP}))

    def test_a_pool_changes_only_its_marks(self):
        r = self.run_(tile(self.T, [7, 0, 8, 0, 5], [BUSH | POOLED, BUSH, BUSH | POOLED, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200]))
        self.assertEqual((r['city'], r['placed'], r['pooled'], r['pooled_marked_wrong']), (1, 4, 2, 0))
        self.assertTrue(r['placed_same']); self.assertTrue(r['placed_same_but_pools']); self.assertEqual(r[f'pooled_src_{MAP}'], 2)

    def test_what_else_it_catches(self):
        # a pooled tree a decimetre taller: the bake's own trees moved
        t = [row[:] for row in self.T]; t[0][3] += 1
        r = self.run_(tile(t, [7, 0, 0, 0, 5], [BUSH | POOLED, BUSH, BUSH, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200]))
        self.assertFalse(r['placed_same'])
        # a pooled tree said to be observed, and one with no taxon
        r = self.run_(tile(self.T, [7, 0, 0, 0, 5], [BUSH | MAP | (2 << 10) | (2 << 12), BUSH | POOLED, BUSH, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200]))
        self.assertEqual(r['pooled_marked_wrong'], 2)
        # a tree no pool named that gained a taxon, or whose setting changed
        r = self.run_(tile(self.T, [0, 9, 0, 0, 5], [BUSH, BUSH, BUSH, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200]))
        self.assertTrue(r['placed_same']); self.assertFalse(r['placed_same_but_pools'])
        r = self.run_(tile(self.T, [0, 0, 0, 0, 5], [BUSH, STREET, BUSH, BUSH, COS | BUSH | (2 << 12)], [0, 0, 0, 0, 200]))
        self.assertFalse(r['placed_same_but_pools'])

    def test_from_the_air_beside_a_pool(self):
        # a crown from the air (source 3, kind "aerial") replaces one of the bake's own; a pool names another
        import compare_city as cc
        AIR = 3
        new = tile(self.T, [7, 0, 9, 0, 5], [BUSH | POOLED, BUSH, AIR | BUSH | (2 << 10), BUSH, COS | BUSH | (2 << 12)], [0, 0, 30, 0, 200])
        r = cc.tree_tile(self.old(), new, air=((), {AIR}), maps=((), {MAP}))
        self.assertEqual((r['city'], r['aerial'], r['placed'], r['placed_old'], r['pooled'], r['pooled_marked_wrong']), (1, 1, 3, 4, 1, 0))
        self.assertFalse(r['placed_same']); self.assertTrue(r['placed_were_there']); self.assertFalse(r['placed_same_but_pools'])
        # the same tile read without knowing the survey: the crown counts as the city's
        r = cc.tree_tile(self.old(), new, maps=((), {MAP}))
        self.assertEqual((r['city'], r['aerial'], r['placed']), (2, 0, 3))



@unittest.skipIf(np is None, 'numpy is not installed')
class Strata(unittest.TestCase):
    """A pool's small tree or mangrove may stand lower than it stood, into its band, and nothing else may change."""
    T = Pools.T
    K = [7, 0, 8, 0, 5]; Q = [BUSH | POOLED, BUSH, BUSH | POOLED, BUSH, COS | BUSH | (2 << 12)]; C = [0, 0, 0, 0, 200]
    BANDS = {(MAP, 7): ('small', 30, 100), (MAP, 8): ('canopy', None, None)}

    def run_(self, heights=None, rows=None, bands=BANDS):
        import compare_city as cc
        t = [row[:] for row in self.T]
        for j, h in (heights or {}).items(): t[j][3] = h
        old = tile(self.T, self.K, self.Q, self.C)
        return cc.tree_tile(old, tile(rows or t, self.K, self.Q, self.C), maps=({MAP}, {MAP}), bands=bands)

    def test_a_small_tree_lowered_into_its_band(self):
        r = self.run_({0: 55})
        self.assertFalse(r['placed_same']); self.assertTrue(r['placed_were_there']); self.assertTrue(r['own_places_same'])
        self.assertEqual((r['own_fell'], r['own_fell_wrong'], r['own_rose'], r['own_rest_changed'], r['own_banded_too_tall']), (1, 0, 0, 0, 0))
        self.assertEqual((r['stratum_small'], r['stratum_small_fell'], r['stratum_small_dm_old'], r['stratum_small_dm_new']), (1, 1, 80, 55))
        self.assertEqual((r['stratum_canopy'], r['stratum_canopy_fell']), (1, 0))

    def test_what_it_catches(self):
        self.assertEqual(self.run_({0: 25})['own_fell_wrong'], 1)              # under the small band
        self.assertEqual(self.run_({2: 60})['own_fell_wrong'], 1)              # a canopy tree lowered
        self.assertEqual(self.run_({1: 60})['own_fell_wrong'], 1)              # a tree no pool named
        self.assertEqual(self.run_({0: 90})['own_rose'], 1)                    # risen
        r = self.run_({0: 55}, bands={(MAP, 7): ('small', 30, 60), (MAP, 8): ('canopy', None, None)})
        self.assertEqual(r['own_fell_wrong'], 0)
        r = self.run_(bands={(MAP, 7): ('small', 30, 60), (MAP, 8): ('canopy', None, None)})
        self.assertEqual(r['own_banded_too_tall'], 1)                          # 80 dm left standing in a band to 60
        t = [row[:] for row in self.T]; t[1][0] += 1
        r = self.run_(rows=t)
        self.assertFalse(r['own_places_same']); self.assertFalse(r['placed_were_there'])

    def test_without_the_pools(self):
        # every band at once: 2 to 10 m
        self.assertEqual(self.run_({0: 55}, bands=None)['own_fell_wrong'], 0)
        self.assertEqual(self.run_({2: 25}, bands=None)['own_fell_wrong'], 0)
        self.assertEqual(self.run_({2: 15}, bands=None)['own_fell_wrong'], 1)
        self.assertNotIn('stratum_small', self.run_({0: 55}, bands=None))
        # a pooled tree over 10 m that stands as it stood: without the pools, nothing says it should have been lowered
        import compare_city as cc
        t = [row[:] for row in self.T]; t[2][3] = 150; a = tile(t, self.K, self.Q, self.C)
        self.assertEqual(cc.tree_tile(a, a, maps=({MAP}, {MAP}), bands=None)['own_banded_too_tall'], 0)
        self.assertEqual(cc.tree_tile(a, a, maps=({MAP}, {MAP}), bands={(MAP, 8): ('small', 30, 100)})['own_banded_too_tall'], 1)


if __name__ == '__main__':
    unittest.main()
