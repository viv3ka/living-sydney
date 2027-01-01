"""swap.py: what counts as a landmark's own change, and how its trees join the tile's. Needs numpy and shapely, but no city."""
import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np, shapely
    import swap
except ImportError:
    np = None


def mesh(*tris, attr=1):
    """A tile's mesh from triangles of (x, height, z) in sixteenths of a metre about its middle."""
    p = np.array([(*c, 0) for t in tris for c in t], '<i2'); return {'p': p, 'a': np.full((len(p), 4), attr, 'u1'), 'i': np.arange(len(p), dtype='<u2')}


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Swap(unittest.TestCase):
    A, B = ((0, 0, 0), (160, 0, 0), (0, 0, 160)), ((1600, 0, 0), (1760, 0, 0), (1600, 0, 160))
    def test_a_landmark_is_asked_for_by_its_name_or_part_of_it(s):
        names = ['Sydney Tower', 'Sydney Town Hall', 'Tower', 'Anzac-Bridge']
        s.assertEqual(swap.pick('tower', names), {'Tower'}); s.assertEqual(swap.pick('town', names), {'Sydney Town Hall'})
        s.assertEqual(swap.pick('anzac bridge', names), {'Anzac-Bridge'}); s.assertEqual(len(swap.pick('sydney', names)), 2); s.assertEqual(swap.pick('opera', names), set())
    def test_order_and_first_corner_do_not_count(s):
        a, b = mesh(s.A, s.B), mesh(s.B, (s.A[1], s.A[2], s.A[0])); s.assertEqual(len(swap.odd(a, b, 'b', 0, 0)), 0)
        s.assertEqual(len(swap.odd(a, mesh(s.A, (s.B[0], s.B[2], s.B[1])), 'b', 0, 0)), 2)   # wound the other way it is another triangle
        s.assertEqual(len(swap.odd(a, mesh(s.A, s.B, (s.A[0], s.A[0], s.A[1])), 'b', 0, 0)), 0)   # one that covers nothing is none
        s.assertEqual(len(swap.odd(a, mesh(s.A, s.B, s.B), 'b', 0, 0)), 1); s.assertEqual(len(swap.odd(a, mesh(s.A, s.B, attr=2), 'b', 0, 0)), 4)
        s.assertEqual(len(swap.odd(None, a, 'b', 0, 0)), 2); s.assertEqual(len(swap.odd(None, None, 'b', 0, 0)), 0)
    def test_corners_come_out_in_the_maps_metres(s):
        t = swap.odd(mesh(s.A), None, 'b', 2, -1); s.assertEqual(sorted(map(tuple, t[0].tolist())), [(2500., -510.), (2500., -500.), (2510., -500.)])
        s.assertEqual(swap.odd(mesh(s.A), None, 'l', 0, 0)[0].max(), 2010.)
    def test_a_change_elsewhere_is_told_from_the_landmarks_own(s):
        t = swap.odd(mesh(s.A, s.B), None, 'b', 0, 0); s.assertEqual(len(swap.beyond(t, shapely.box(495, 485, 515, 505))), 1); s.assertEqual(len(swap.beyond(t, shapely.box(400, 400, 700, 600))), 0)
    def test_a_model_covers_the_cells_it_passes_through(s):
        h = {'names': ['', 'The Arch', 'Shop']}; i = {'info': np.array([[-400, -400, 400, 400, 0, 80, 1], [0, 0, 40, 40, 0, 20, 2]], 'i2'), 'hit': np.array([[0, -400, -400, -360, -360, 0, 80]], 'i2')}
        t = swap.records(h, i, 0, 0); s.assertEqual(t[0][1], (500, 500, 510, 510, 0, 5, 'Shop')); s.assertEqual([c.bounds for c in swap.plan(t, {'the arch'})], [(400, 400, 410, 410)])
        s.assertEqual(swap.plan(t, {'shop'}), []); del i['hit']; s.assertEqual([c.bounds for c in swap.plan(swap.records(h, i, 0, 0), {'the arch'})], [(400, 400, 600, 600)])
    def test_trees_change_at_the_landmark_only(s):
        n = 50; x = np.arange(n) * 160 - 4000; t = np.column_stack([x, x * 0, x * 0, x * 0 + 90]).astype('i2'); k = np.arange(n).astype('<u2'); old = {'t': t, 'k': k, 'l': t[:2]}
        area = shapely.box(0, 499, 300, 501); inside = x / 16 + 500 < 300   # the western trees
        new = {'t': t[~inside] + np.array([0, 0, 16, 0], 'i2'), 'k': k[~inside]}
        got, out = swap.trees(old, new, area, 0, 0); s.assertTrue(np.array_equal(got['t'], t[~inside])); s.assertTrue(np.array_equal(got['k'], k[~inside])); s.assertIs(got['l'], old['l']); s.assertEqual(out, 2 * (~inside).sum())
        back, _ = swap.trees(got, old, area, 0, 0); s.assertEqual(sorted(back['k'].tolist()), k.tolist()); s.assertTrue(all(v == q for v, q in zip(back['t'][:, 0], x[back['k']])))
        s.assertTrue((np.diff([list(back['k']).index(v) for v in k[~inside]]) > 0).all())   # those that stayed keep their order
        s.assertEqual(swap.trees(old, {**old, 't': t[::-1], 'k': k[::-1]}, area, 0, 0), (None, 0)); s.assertEqual(swap.trees(None, None, area, 0, 0), (None, 0))
    def test_a_file_packed_to_the_same_bytes_keeps_its_time(s):
        with tempfile.TemporaryDirectory() as d:
            for c, v in (('a', b'12'), ('b', b'13')):
                os.makedirs(f'{d}/{c}')
                for f, b in (('same.gz', b'1'), ('other.gz', v)): open(f'{d}/{c}/{f}', 'wb').write(b); os.utime(f'{d}/{c}/{f}', (1e9, 1e9 if c == 'a' else 2e9))
            swap.put_back(d + '/a', d + '/b'); s.assertEqual([os.path.getmtime(f'{d}/b/{f}') for f in ('same.gz', 'other.gz')], [1e9, 2e9])


if __name__ == '__main__': unittest.main()
