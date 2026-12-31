"""slim.py: ground and tree tiles in LBT3 hold what LBT2 held. Needs numpy. The page's side is tests/slim.test.ts, on the same fixture."""
import gzip, json, os, pathlib, shutil, struct, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec, slim, slim_fixture
    from compare_city import decode, same_tile
    from conform import tri
except ImportError:
    np = None


@unittest.skipIf(np is None, 'needs numpy')
class Slim(unittest.TestCase):
    F = os.path.join(HERE, '..', '..', '..', 'tests', 'fixtures', 'slim')
    def read(s, d, k): return pathlib.Path(f'{s.F}/{d}/{k}/0_0.bin.gz').read_bytes()
    def test_the_fixture_is_what_the_code_writes(s):
        with tempfile.TemporaryDirectory() as d:
            slim_fixture.make(d)
            for a, _, fs in os.walk(d):
                for f in fs:   # what the files hold: one zlib packs the same bytes otherwise than another
                    p = os.path.join(a, f); x, y = (pathlib.Path(q).read_bytes() for q in (p, os.path.join(s.F, os.path.relpath(p, d)))); s.assertTrue(gzip.decompress(x) == gzip.decompress(y) if f.endswith('.gz') else x == y, p)
    def test_ground_in_whole_numbers_is_the_bakes_ground(s):
        L = slim.land(s.F); r = np.random.default_rng(3); x, n = r.integers(-900, 65000, (2, 4000))   # some of it past the grid's edges
        for step in (1, 4):
            z = tri(L.H[::step, ::step] / 16, 31.25 * step, 0, 0, x / 16, n / 16) * 16; m = (x >= 0) & (n >= 0) & (x < 64000) & (n < 64000)
            s.assertTrue((L.ground(x, -n, step, True) == np.ceil(z - 1e-6))[m].all()); s.assertLessEqual(np.abs(L.ground(x, -n, step, False) - z).max(), .51)
    def test_what_lies_on_the_ground_has_no_height_of_its_own(s):
        for k in 'gf': _, t = decode(s.read('new', k)); s.assertFalse(t['bp'][:, 1].any()); s.assertFalse(t['op'][:, 1].any()); s.assertLess(len(t['bp']), 1200)   # 33 x 33 corners, not 4096
    def test_same_tiles_and_a_change_is_seen(s):
        L = slim.land(s.F)
        for k in 'gf': s.assertEqual(same_tile(s.read('old', k), s.read('new', k), k + '/0_0', (L, L)), '')
        h, t = decode(s.read('old', 'g')); _, u = slim.whole(*decode(s.read('new', 'g')), L, 'g', 0, 0); slim.same(t, u)
        for m, at in (('op', (40, 1)), ('bp', (3, 1)), ('sp', (0, 0))):
            v = {j: w.copy() for j, w in u.items()}; v[m][at] += 1
            with s.assertRaises(AssertionError): slim.same(t, v)
        u['oi'][:6] = u['oi'][[3, 4, 5, 0, 1, 2]]
        with s.assertRaises(AssertionError): slim.same(t, u)
    def test_trees_keep_their_order_or_are_shuffled(s):
        L = slim.land(s.F); _, t = decode(s.read('old', 't')); g = lambda d: slim.whole(*decode(s.read(d, 't')), L, 't', 0, 0)[1]; a, b = g('new'), g('shuffled')
        for k in 'tkqcl': s.assertTrue((a[k] == t[k]).all(), k)
        rows = lambda x: sorted(map(tuple, np.column_stack([x['t'], x['k'], x['q'], x['c']]).tolist())); s.assertEqual(rows(b), rows(t)); s.assertFalse((b['t'] == t['t']).all())
    def test_the_page_draws_an_even_sample_of_shuffled_trees(s):
        for n in (1, 2, 5200, 40000):
            q = slim.shuffle(n); s.assertEqual(sorted(q.tolist()), list(range(n)))
        for k in (.22, .5): c = np.bincount(slim.shuffle(5200)[:int(5200 * k)] // 520, minlength=10); s.assertLess(((c - 520 * k) ** 2 / (520 * k * (1 - k))).sum(), 21.7)   # chi squared, 1 in 100
    def test_a_city_is_packed_so_by_the_codec_and_in_place(s):
        with tempfile.TemporaryDirectory() as d:
            C = d + '/city'; shutil.copytree(s.F + '/old', C); [shutil.copy(f'{s.F}/{f}', C) for f in ('meta.json', 'height.bin.gz')]
            for k in 'gft': slim.tile(f'{C}/{k}/0_0.bin.gz'); s.assertEqual(gzip.decompress(pathlib.Path(f'{C}/{k}/0_0.bin.gz').read_bytes()), gzip.decompress(s.read('new', k))); a, b = slim.tile(f'{C}/{k}/0_0.bin.gz'); s.assertEqual(a, b)
            slim.land.cache_clear()
    def test_a_bake_packs_so_only_when_asked(s):
        for on, magic in ((False, b'LBT2'), (True, b'LBT3')):
            with tempfile.TemporaryDirectory() as d:
                C = d + '/city'; f = C + '/t/0_0.bin'; os.makedirs(C + '/t'); [shutil.copy(f'{s.F}/{n}', C) for n in ('meta.json', 'height.bin.gz')]; h, t = decode(s.read('old', 't'))
                secs, body = {}, b''
                for k, a in t.items(): secs[k] = [len(body), int(a.size), a.dtype.str[1:], a.shape[1] if a.ndim > 1 else 1]; body += a.tobytes() + b'\0' * (-a.nbytes % 4)
                j = json.dumps({**h, 's': secs}).encode(); j += b' ' * (-len(j) % 4); pathlib.Path(f + '.gz').write_bytes(gzip.compress(struct.pack('<4sI', b'LBT1', len(j)) + j + body))
                was, codec.SLIM = codec.SLIM, on
                try: codec.convert(f + '.gz')
                finally: codec.SLIM = was; slim.land.cache_clear()
                s.assertEqual(gzip.decompress(pathlib.Path(f + '.gz').read_bytes())[:4], magic); s.assertEqual(same_tile(s.read('old', 't'), pathlib.Path(f + '.gz').read_bytes(), 't/0_0', (slim.land(s.F),) * 2), '')


if __name__ == '__main__': unittest.main()
