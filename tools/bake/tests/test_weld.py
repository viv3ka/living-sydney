"""weld.py: a building tile with each vertex once draws what it drew, and its dense models reordered hold the same triangles. Needs numpy."""
import collections, gzip, os, pathlib, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec, weld
    from compare_city import decode
    from test_codec_structure import tile
except ImportError:
    np = None


def grid(n, sty, at):
    """A sheet of n x n cells whose every triangle has three vertices of its own, its rows shuffled: the worst a model comes in."""
    y, x = np.mgrid[:n, :n].reshape(2, -1); c = np.array([[0, 0], [1, 0], [0, 1], [1, 0], [1, 1], [0, 1]]); q = (np.column_stack([x, y])[:, None] + c).reshape(-1, 3, 2)
    q = q[np.random.default_rng(n).permutation(len(q))].reshape(-1, 2); p = np.zeros((len(q), 4), '<i2'); p[:, 0] = q[:, 0] * 16 + at; p[:, 1] = q[:, 1] * 16; p[:, 3] = q[:, 1] * 8
    return p, np.tile(np.array([sty, 7, 30, 0], 'u1'), (len(q), 1)), np.arange(len(q))


def corners(p, a, t):
    """Each run's triangles, in the runs' order, as a multiset of their three corners in the order the triangle has them."""
    v = np.concatenate([np.ascontiguousarray(p).view('u1').reshape(-1, 8), a], 1); r = weld.runs(a, t)
    return [collections.Counter(v[x].tobytes() for x in t[s:e]) for s, e in zip(r[:-1], r[1:])]


@unittest.skipIf(np is None, 'needs numpy')
class Weld(unittest.TestCase):
    def setUp(s):
        P, A, I, n = [], [], [], 0
        for p, a, i in (grid(30, 5, 0), grid(4, 1, 600), grid(20, 5, 900)): P.append(p); A.append(a); I.append(i + n); n += len(p)
        I.append(np.array([0, 0, 1])); s.p, s.a, s.i = np.concatenate(P), np.concatenate(A), np.concatenate(I).astype('<u2')
    def test_joined_every_triangle_keeps_its_place_and_corners(s):
        o = weld.secs({'p': s.p, 'a': s.a, 'i': s.i}, False); t = o['i']; was = s.i[:-3]
        s.assertEqual(len(t), len(was)); s.assertTrue((o['p'][t] == s.p[was]).all()); s.assertTrue((o['a'][t] == s.a[was]).all())
    def test_ordered_the_same_corners_in_the_same_runs(s):
        o = weld.secs({'p': s.p, 'a': s.a, 'i': s.i, 'info': np.arange(7)}, True); t = o['i'].astype('i8').reshape(-1, 3)
        s.assertEqual(corners(o['p'], o['a'], t), corners(s.p, s.a, s.i[:-3].astype('i8').reshape(-1, 3))); s.assertEqual(len(o['info']), 7)
    def test_each_vertex_once_and_only_those_used(s):
        o = weld.secs({'p': s.p, 'a': s.a, 'i': s.i}); s.assertEqual(len(o['p']), 31 * 31 + 5 * 5 + 21 * 21); s.assertEqual(set(o['i'].tolist()), set(range(len(o['p']))))
    def test_vertices_differing_in_one_byte_stay_apart(s):
        p = np.zeros((6, 4), '<i2'); p[:, 0] = [0, 1, 2, 0, 1, 2]; p[:, 2] = [0, 1, 0, 0, 1, 0]; a = np.zeros((6, 4), 'u1'); a[3:, 3] = 1
        s.assertEqual(len(weld.join(p, a, np.arange(6))[0]), 6); a[:] = 0; s.assertEqual(len(weld.join(p, a, np.arange(6))[0]), 3)
    def test_a_dense_run_costs_the_cache_less_and_a_small_one_keeps_its_order(s):
        p, a, t = weld.join(s.p, s.a, s.i); o = weld.ordered(a, t); s.assertLess(weld.misses(o[:1800]), .5 * weld.misses(t[:1800])); s.assertTrue((o[1800:1832] == t[1800:1832]).all())
    def test_the_codec_asked_to_joins_buildings_and_leaves_the_ground(s):
        was, codec.SLIM = codec.SLIM, True; s.addCleanup(setattr, codec, 'SLIM', was)
        with tempfile.TemporaryDirectory() as d:
            for k in 'bg':
                os.mkdir(f'{d}/{k}'); f = f'{d}/{k}/0_0.bin.gz'; pathlib.Path(f).write_bytes(gzip.compress(tile({'p': s.p, 'a': s.a, 'i': s.i}))); s.assertEqual(codec.convert(f), 1)
            b, g = (decode(pathlib.Path(f'{d}/{k}/0_0.bin.gz').read_bytes())[1] for k in 'bg')
        s.assertEqual(len(b['p']), 1427); s.assertTrue((g['p'] == s.p).all()); s.assertTrue((g['i'] == s.i).all())


if __name__ == '__main__': unittest.main()
