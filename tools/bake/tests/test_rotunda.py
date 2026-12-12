"""Park rotundas (tools/bake/rotunda.py): which outlines become one, of which kind, and that every piece is closed and
faces out, as the water's reflection needs. Needs numpy, shapely and mapbox_earcut (the bake's Python)."""
import math, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import rotunda
except ImportError:
    rotunda = None


def regular(n, r, c=(100.0, 200.0), turn=0.0):
    t = np.radians(np.arange(n) * 360 / n + turn); return np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)])


def closed(v, f):
    """True if every edge, its corners welded by position, is shared by faces running opposite ways."""
    from collections import Counter
    f = np.unique(np.round(v, 3), axis=0, return_inverse=True)[1].ravel()[f]
    e = Counter((int(a), int(b)) for t in f for a, b in zip(t, np.roll(t, -1)))
    return all(e.get((b, a), 0) == k for (a, b), k in e.items())


@unittest.skipIf(rotunda is None, 'needs the bake Python')
class Plan(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(rotunda.plan(regular(8, 4.5))[0], 'poly')
        self.assertEqual(rotunda.plan(regular(19, 4.5))[0], 'round')
        self.assertEqual(rotunda.plan(np.array([[0, 0], [6, 0], [6, 5], [0, 5.]]))[0], 'square')

    def test_not_rotundas(self):
        self.assertIsNone(rotunda.plan(np.array([[0, 0], [20, 0], [20, 4], [0, 4.]])))   # a long stage
        self.assertIsNone(rotunda.plan(regular(8, 30)))                                    # a park, not a pavilion
        self.assertIsNone(rotunda.plan(regular(8, 1)))                                     # too small to stand in


@unittest.skipIf(rotunda is None, 'needs the bake Python')
class Models(unittest.TestCase):
    def check(self, ring, oid):
        es = rotunda.models(oid, '', ring, 10.0, 10.6)
        self.assertTrue(es)
        for nm, kind, v, f, sty, tint, col in es:
            self.assertEqual((nm, kind, sty, tint), ('Rotunda', 'Rotunda', 'structure', 15))
            self.assertEqual(len(col), 3)
            self.assertTrue(closed(v, f), col)
            T = v[f]; vol = np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6
            self.assertGreater(vol, 0, col)                       # wound outward
        v = np.concatenate([e[2] for e in es])
        self.assertLess(v[:, 2].min(), 10.0)                      # the plinth goes into the ground
        self.assertGreater(v[:, 2].max(), 15.0)                   # and the roof stands well above it
        self.assertLess(np.hypot(*(v[:, :2] - ring.mean(0)).T).max(), 9.0)   # nothing strays from its plan but the steps

    def test_every_kind(self):
        for oid in range(12): self.check(regular(8, 4.5), oid)    # iron and lantern
        self.check(regular(19, 4.5), 1)                           # classical
        self.check(np.array([[0, 0], [6, 0], [6, 5], [0, 5.]]) + 50, 3)

    def test_same_each_bake(self):
        a, b = rotunda.models(7, 'x', regular(8, 4), 0, 0), rotunda.models(7, 'x', regular(8, 4), 0, 0)
        self.assertEqual([e[6] for e in a], [e[6] for e in b])


if __name__ == '__main__': unittest.main()
