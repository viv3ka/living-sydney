"""region.py: the map of a far tile's ground, and its water and buildings gathered into one square. Needs numpy. The city is tests/fixtures/slim's."""
import gzip, json, os, pathlib, shutil, struct, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import codec, region
    from compare_city import decode
except ImportError:
    np = None


@unittest.skipIf(np is None, 'needs numpy')
class Region(unittest.TestCase):
    F = os.path.join(HERE, '..', '..', '..', 'tests', 'fixtures', 'slim')
    def test_points_under_triangles(s):
        r = np.random.default_rng(1); p = np.zeros((90, 4), 'i2'); p[:, [0, 2]] = r.integers(-32000, 32000, (90, 2)); p[30:, [0, 2]] = p[30:, [0, 2]] // 20; t = np.arange(90).reshape(-1, 3)
        k, at = region.under(p, t); got = {(int(a), int(b)) for a, b in zip(k, at)}; g = (np.arange(region.N) + .5) * region.UNIT - region.FAR * 8; X, Z = np.meshgrid(g, g); want = set()
        for i, (a, b, c) in enumerate(t):
            e = [(p[v, 0] - 0. - p[u, 0]) * (Z - p[u, 2]) - (p[v, 2] - 0. - p[u, 2]) * (X - p[u, 0]) for u, v in ((a, b), (b, c), (c, a))]; m = np.logical_and.reduce([x >= 0 for x in e]) | np.logical_and.reduce([x <= 0 for x in e]); want |= {(i, int(q)) for q in np.flatnonzero(m)}
        s.assertEqual(got, want); s.assertTrue((np.diff(k) >= 0).all())
    def test_shares_of_a_cell(s):
        v = np.full((4, 8), 255, 'u1'); v[:, :4] = 30; v[0, :3] = 2; v[3, 3] = 255; v[0, 4:6] = 7
        q = region.shares(v)[:, 0]; s.assertEqual(q[:, 0].tolist(), [30, 2, 11 * 9 + 3, 15]); s.assertEqual(q[:, 1].tolist(), [7, 7, 1 * 9 + 0, 2])
        s.assertEqual(region.shares(np.full((4, 4), 255, 'u1')).reshape(-1).tolist(), [0, 0, 0, 0])
    def test_a_tower_keeps_its_height(s):
        p = np.zeros((4, 4), 'i2'); p[:, 3] = [0, 300 * 8, 0, 90 * 8]; a = np.array([[2, 5, 255, 1], [2, 5, 255, 1], [2, 6, 255, 1], [2, 7, 90, 1]], 'u1')
        s.assertEqual(region.tall(p, a).tolist(), [[66, 5, 100, 1], [66, 5, 100, 1], [2, 6, 255, 1], [2, 7, 90, 1]])
    def test_a_city_gets_its_level_and_its_tiles_stay(s):
        with tempfile.TemporaryDirectory() as d:
            C = d + '/city'; shutil.copytree(s.F + '/new', C); shutil.copy(f'{s.F}/height.bin.gz', C); m = json.loads(pathlib.Path(s.F + '/meta.json').read_text()); os.makedirs(C + '/l')
            p = np.array([[-32000, 0, 0, 0], [-31000, 160, 0, 80], [-31000, 0, 1000, 0], [31000, 33, -31000, 9]], '<i2'); a = np.full((4, 4), 9, 'u1'); codec.write(C + '/l/0_0.bin', {}, {'p': p, 'a': a, 'i': np.array([0, 1, 2, 1, 3, 2], '<u2')}); m['tiles'] = {'f': [[0, 0]], 'l': [[0, 0]]}
            pathlib.Path(C + '/meta.json').write_text(json.dumps(m)); was = {f: f.read_bytes() for k in 'fl' for f in pathlib.Path(C, k).iterdir()}; region.city.cache_clear(); region.slim.land.cache_clear(); region.make(C); region.city.cache_clear(); region.slim.land.cache_clear()
            s.assertEqual({f: f.read_bytes() for f in was}, was); s.assertEqual(json.loads(pathlib.Path(C + '/meta.json').read_text())['tiles']['r'], [[0, 0]])
            b = gzip.decompress(pathlib.Path(C + '/region.bin.gz').read_bytes()); s.assertEqual(struct.unpack_from('<4sII', b), (b'LBR1', m['gw'] - 1, m['gh'] - 1)); s.assertEqual(len(b), 12 + 4 * (m['gw'] - 1) * (m['gh'] - 1)); s.assertEqual(set(b[-(m['gw'] - 1) * (m['gh'] - 1):]), {16})   # the fixture's far tile is land all over
            _, t = decode(pathlib.Path(C + '/r/0_0.bin.gz').read_bytes()); q = t['p'][t['i']].astype('f8'); o = p[[0, 1, 2, 1, 3, 2]].astype('f8')   # the tile is the square's south-west one: its centre is 6 km west and 6 km south of the square's
            s.assertLessEqual(np.abs(q[:, 0] / 4 - (o[:, 0] / 16 - 6000)).max(), .125); s.assertLessEqual(np.abs(q[:, 2] / 4 - (o[:, 2] / 16 + 6000)).max(), .125); s.assertTrue((q[:, [1, 3]] == o[:, [1, 3]]).all())


if __name__ == '__main__': unittest.main()
