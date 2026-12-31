"""heights.py: a city's heights in parts say what height.bin says. Needs numpy. The city is tests/fixtures/slim's."""
import gzip, json, os, pathlib, shutil, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec, heights, slim
except ImportError:
    np = None


@unittest.skipIf(np is None, 'needs numpy')
class Heights(unittest.TestCase):
    F = os.path.join(HERE, '..', '..', '..', 'tests', 'fixtures', 'slim')
    def test_parts_are_the_whole(s):
        with tempfile.TemporaryDirectory() as d:
            C = d + '/city'; shutil.copytree(s.F + '/new', C); [shutil.copy(f'{s.F}/{f}', C) for f in ('meta.json', 'height.bin.gz')]
            for f, b in (('shore.bin.gz', gzip.compress(b'')), ('places.json', b'{}'), ('shapes.json', b'{}')): pathlib.Path(C, f).write_bytes(b)
            m = json.loads(pathlib.Path(C, 'meta.json').read_text()); m['tiles'] = {}; pathlib.Path(C, 'meta.json').write_text(json.dumps(m)); was = pathlib.Path(C, 'height.bin.gz').read_bytes()
            heights.make(C); n = json.loads(pathlib.Path(C, 'meta.json').read_text()); s.assertEqual(n['heights'], 4); s.assertEqual(json.loads(gzip.decompress(pathlib.Path(C, 'meta.json.gz').read_bytes())), n)
            s.assertEqual(pathlib.Path(C, 'height.bin.gz').read_bytes(), was); v = n['v']; codec.seal(C); s.assertEqual(json.loads(pathlib.Path(C, 'meta.json').read_text())['v'], v)   # sealed again, by region.py say, the parts still count
            p = pathlib.Path(C, 'h/0_0.bin.gz'); b = p.read_bytes(); p.write_bytes(gzip.compress(b'x')); codec.seal(C); s.assertNotEqual(json.loads(pathlib.Path(C, 'meta.json').read_text())['v'], v); p.write_bytes(b); heights.make(C); s.assertEqual(json.loads(pathlib.Path(C, 'meta.json').read_text())['v'], v)
            H = slim.Land(m, gzip.decompress(was)).H; at = lambda f, w, h: slim.Land({**m, 'gw': w, 'gh': h}, gzip.decompress(pathlib.Path(C, f).read_bytes())).H
            s.assertTrue((at('height4.bin.gz', (m['gw'] - 1) // 4 + 1, (m['gh'] - 1) // 4 + 1) == H[::4, ::4]).all()); G = np.full(H.shape, -99999)
            for x, y, c0, c1, r0, r1 in heights.squares(m): G[r0:r1 + 1, c0:c1 + 1] = at(f'h/{x}_{y}.bin.gz', c1 - c0 + 1, r1 - r0 + 1)
            s.assertTrue((G == H).all())
    def test_squares_at_the_edge(s):   # as tests/coarse-land.test.ts has the page do it
        q = {(x, y): v for x, y, *v in heights.squares({'gx0': -87000, 'gn0': -26000, 'gw': 3361, 'gh': 1793, 'cell': 31.25})}
        s.assertEqual(q[-22, -7], [0, 96, 0, 64]); s.assertEqual(q[0, 0], [2784, 2912, 832, 960]); s.assertEqual(q[4, 0], [3296, 3360, 832, 960]); s.assertNotIn((5, 0), q); s.assertNotIn((-23, 0), q)


if __name__ == '__main__': unittest.main()
