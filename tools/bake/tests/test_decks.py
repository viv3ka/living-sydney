"""decks.py: overlapping bridge decks are cut so no place is drawn twice. Needs numpy, shapely and mapbox_earcut."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np, shapely
    import decks
except ImportError:
    np = None


def way(x, z=20.0, n=100.0): return np.array([[x, 0.0], [x + 0.3, n / 2], [x, n]]), np.full(3, float(z))
def mesh(c, z, w, lift):
    l, r = decks.sides(c, w); V = np.empty((2 * len(c), 4)); V[0::2, :2] = l; V[1::2, :2] = r; V[:, 2] = np.repeat(z, 2) + lift; V[:, 3] = V[:, 1] * 4
    A = np.tile([32, 0, int(w * 4), 17], (len(V), 1)); A[1::2, 1] = 255; i = np.arange(len(c) - 1) * 2
    return V, A, np.column_stack([i + 1, i + 3, i, i, i + 3, i + 2]).reshape(-1)
def tris(V, I): return shapely.polygons(V[I.reshape(-1, 3)][:, :, :2])
def area(V, I): return float(shapely.area(tris(V, I)).sum())


@unittest.skipIf(np is None, 'needs numpy, shapely and mapbox_earcut')
class Decks(unittest.TestCase):
    def setup(s, x, z=20.0):
        a, b = way(0), way(x, z); s.a, s.b = a, b; s.d = decks.Decks([('a', *a, 10, 13, -10), ('b', *b, 6, 9, -6)])
        return {(k, sl): s.d.cut(k, *mesh(*w, (13 if k == 'a' else 9) if sl else (10 if k == 'a' else 6), decks.SLAB if sl else decks.TOP), sl) for k, w in (('a', a), ('b', b)) for sl in (False, True)}
    def test_no_place_is_drawn_twice(s):
        m = s.setup(6); T = {k: shapely.union_all(tris(v[0], v[2])) for k, v in m.items()}
        s.assertAlmostEqual(area(*m['a', False][::2]), 1000, delta=1)             # the wider road is whole
        s.assertAlmostEqual(area(*m['b', False][::2]), 400, delta=2)              # the narrower loses its 2 m under it
        for x, y in ((('a', False), ('b', False)), (('a', True), ('b', False)), (('a', True), ('b', True)), (('b', True), ('a', False))):
            s.assertLess(T[x].intersection(T[y]).area, 0.5, (x, y))
        whole = shapely.union_all([shapely.Polygon(np.vstack([l, r[::-1]])) for l, r in (decks.sides(s.a[0], 13), decks.sides(s.b[0], 9))])
        s.assertLess(whole.difference(shapely.union_all(list(T.values()))).area, 0.5)      # and nothing is left bare
    def test_a_cut_deck_keeps_its_plane_its_lanes_and_faces_up(s):
        V, A, I = s.setup(6)['b', False]; T = V[I.reshape(-1, 3)]
        s.assertTrue((np.abs(V[:, 2] - 20.05) < 1e-6).all()); s.assertTrue((np.abs(V[:, 3] - V[:, 1] * 4) < 1.5).all())
        cr = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); s.assertTrue((cr > 0).all())
        x = 6 + 0.3 * (1 - np.abs(V[:, 1] - 50) / 50); s.assertTrue((np.abs((V[:, 0] - x) / 3 - (A[:, 1] / 127.5 - 1) * np.sign(np.dot(V[:, 0] - x, A[:, 1] / 127.5 - 1))) < 0.03).all())
    def test_one_bridge_over_another_is_left_alone(s):
        m = s.setup(6, 26); s.assertAlmostEqual(area(*m['b', False][::2]), 600, delta=2); s.assertAlmostEqual(area(*m['a', True][::2]), 1300, delta=2)
        s.assertTrue(all(w for *_, w in s.d.edge('a', decks.sides(s.a[0], 13)[1], s.a[1], lambda o: True)))
    def test_parapets_stand_only_on_the_outside(s):
        s.setup(6); l, r = decks.sides(s.a[0], 13); left_is_out = l[0, 0] < 0
        for side, out in ((l, left_is_out), (r, not left_is_out)): s.assertEqual({w for *_, w in s.d.edge('a', side, s.a[1], lambda o: True)}, {out})
        s.assertTrue(all(w for *_, w in s.d.edge('a', r if left_is_out else l, s.a[1], lambda o: False)))     # a path beyond is no reason to take one away


if __name__ == '__main__': unittest.main()
