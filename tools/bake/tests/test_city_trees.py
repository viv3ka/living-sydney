"""The councils' trees read back from a baked city (tools/bake/cities/city_trees.py): what the bake is given of them is what it
was given before, tile for tile, and a city that lacks a council is refused. Needs numpy: skipped by a Python without it."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np
    import codec
    from cities import city_trees
except ImportError:
    np = None

IDS = ['one', 'two']
# east, south (sixteenths from the tile's centre), height (dm), crown (half metres), taxon, source (1 one, 2 the air, 3 two), hsrc
ROWS = [(-8000, 8000, 5, 0, 0, 1, 2), (8000, -8000, 123, 9, 1, 3, 0), (17, -33, 80, 255, 2, 1, 1), (40, 40, 90, 6, 0, 2, 0), (5, 5, 70, 0, 0, 0, 0)]


def city(d, tx, ty, rows):
    os.makedirs(os.path.join(d, 't'), exist_ok=True)
    a = np.array(rows, 'i4'); a = a[np.random.default_rng((tx + 100) * 1000 + ty + 100).permutation(len(a))]
    t = np.column_stack([a[:, 0], a[:, 0] * 0 + 7, a[:, 1], a[:, 2]]).astype('<i2'); inv = np.isin(a[:, 5], (1, 3))
    codec.write(os.path.join(d, 't', f'{tx}_{ty}.bin'), {}, dict(t=t, k=a[:, 4].astype('<u2'), c=a[:, 3].astype('u1'),
                q=(a[:, 5] | (a[:, 6] << 10) | (inv * 2 << 12) | (3 << 14)).astype('<u2')))
    with open(os.path.join(d, 'trees.json'), 'w') as f:
        json.dump(dict(sources=[None, dict(id='one'), dict(id='air'), dict(id='two')], taxa=[None, dict(n='Ficus rubiginosa', c=None, k=None), dict(n='Acer', c='Maple', k=None)]), f)
    with open(os.path.join(d, 'meta.json'), 'w') as f: json.dump(dict(v='abc', built='2026-12-07'), f)


@unittest.skipIf(np is None, 'needs numpy (the bake\'s Python)')
class CityTrees(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); self.dir = d.name
        was = os.environ.get('LIVING_ARCHIVE'); os.environ['LIVING_ARCHIVE'] = os.path.join(d.name, 'archive')
        self.addCleanup(lambda: os.environ.pop('LIVING_ARCHIVE') if was is None else os.environ.__setitem__('LIVING_ARCHIVE', was))

    def test_gives_back_each_tree_as_it_was_baked(self):
        from geo import fwd
        city(self.dir, -3, 2, ROWS); city_trees.keep('x', self.dir, IDS)
        t, said = city_trees.load('x', IDS[::-1])   # the sources in another order than when kept
        self.assertIn('abc', said)
        x, y = fwd(t['lon'], t['lat'])
        self.assertTrue((np.floor(x / 1000) == -3).all() and (np.floor(y / 1000) == 2).all(), 'a tree on an edge left its tile')
        got = list(zip(np.round((x + 3000 - 500) * 16).astype(int).tolist(), np.round(-(y - 2000 - 500) * 16).astype(int).tolist(),
                       np.round(t['h'] * 10).astype(int).tolist(), np.nan_to_num(t['crown'] * 2).astype(int).tolist(), t['name'].tolist(),
                       t['common'].tolist(), t['src'].tolist(), t['hsrc'].tolist(), t['basis'].tolist()))
        self.assertEqual(got, [(-8000, 8000, 5, 0, '', '', 1, 2, 2), (17, -33, 80, 255, 'Acer', 'Maple', 1, 1, 2), (8000, -8000, 123, 9, 'Ficus rubiginosa', '', 0, 0, 2)])
        self.assertTrue(np.isnan(t['crown'][0]), 'a crown not known is not a crown of none')

    def test_refuses_a_city_that_lacks_a_council(self):
        city(self.dir, 0, 0, [r for r in ROWS if r[5] != 3])
        with self.assertRaises(SystemExit): city_trees.keep('x', self.dir, IDS)
        self.assertIsNone(city_trees.kept('x'))


if __name__ == '__main__': unittest.main()
