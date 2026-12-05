"""Sydney's bush (tools/bake/cities/sydney_bush.py): the pure parts, on rows and polygons in the services' own shapes (cut
from BioNet's and the vegetation map's answers of 5 December 2026), and the table in the repository against names.csv and
the contract. Standard library only: python3 -m unittest discover -s tools/bake/tests (tests/bake-python.test.ts runs it
with the rest)."""
import gzip, json, math, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from cities import sydney_bush as sb
from cities.tree_inventory import key, load_names


def gf(name, freq, cover, group='Tree (TG)', pct=3595):
    """A row of VegetationClassification_PCTGrowthForm as the service gives it (with the fields the bake selects)."""
    return {'PCTID': pct, 'PCTName': 'Sydney Coastal Sandstone Gully Forest', 'status': 'Approved', 'primaryGrowthFormGroup': group,
            'scientificName': name, 'speciesFrequency': freq, 'medianCoverScore': cover}


GULLY = [gf('Banksia serrata', 0.89, '2'), gf('Angophora costata', 0.86, '3'), gf('Eucalyptus piperita', 0.85, '3'),
         gf('Corymbia gummifera', 0.75, '2'), gf('Ficus macrophylla subsp. macrophylla', 0.01, '1'),
         gf('Acacia terminalis', 0.8, '2', 'Shrub (SG)'), gf('Pittosporum undulatum', 0.13, '1', 'Shrub (SG)'),
         gf('Livistona australis', 0.02, '1', 'Other (OG)'), gf('Cyathea australis', 0.02, '1', 'Other (OG)'),
         gf('Lepidosperma laterale', 0.81, '2', 'Grass & grasslike (GG)')]

# a polygon of the map's layer 3 as the bake keeps it (object id, PCT, rings of [lon, lat]), simplified to about 3 m: the
# raster's stair steps traced, 5 m a step
STEPS = [2745430, 3482, [[[150.282515, -34.121325], [150.282188, -34.121289], [150.282187, -34.121244], [150.282349, -34.121239],
                          [150.282348, -34.121194], [150.28251, -34.12119], [150.282509, -34.121145], [150.282563, -34.121143],
                          [150.282564, -34.121189], [150.282619, -34.121187], [150.282622, -34.121277], [150.282515, -34.121325]]]]


class Names(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(sb.parts('Angophora costata'), [('Angophora costata', 1.0)])
        self.assertEqual(sb.parts('Ficus macrophylla subsp. macrophylla'), [('Ficus macrophylla', 1.0)])
        self.assertEqual(sb.parts('Bosistoa pentacocca var. pentacocca'), [('Bosistoa pentacocca', 1.0)])
        self.assertEqual(sb.parts('Planchonella myrsinifolia.'), [('Planchonella myrsinifolia', 1.0)])
        self.assertEqual(sb.parts('Eucalyptus botryoides <--> saligna'), [('Eucalyptus botryoides', 0.5), ('Eucalyptus saligna', 0.5)])
        self.assertEqual(sb.parts('Eucalyptus haemastoma x racemosa'), [('Eucalyptus haemastoma', 0.5), ('Eucalyptus racemosa', 0.5)])
        self.assertEqual(sb.parts('Eucalyptus x kirtoniana'), [('Eucalyptus x kirtoniana', 1.0)])
        self.assertEqual(sb.parts('Eucalyptus sp.'), [])
        self.assertEqual(sb.parts(''), [])

    def test_bionet_names(self):
        recs = [dict(scientificName='Ficus macrophylla subsp. macrophylla', taxonRank='Subspecies', vernacularName=None, currentVernacularName=None,
                     currentScientificName='Ficus macrophylla subsp. macrophylla'),
                dict(scientificName='Ficus macrophylla', taxonRank='Species', vernacularName='Moreton Bay Fig', currentVernacularName='Moreton Bay Fig',
                     currentScientificName='Ficus macrophylla'),
                dict(scientificName='Caldcluvia paniculosa', taxonRank='Species', vernacularName='Soft Corkwood', currentVernacularName='Soft Corkwood',
                     currentScientificName='Ackama paniculosa')]
        vern, cur = sb.bionet_names(recs)
        self.assertEqual(vern['Ficus macrophylla'], 'Moreton Bay Fig')
        self.assertEqual(cur['Caldcluvia paniculosa'], 'Ackama paniculosa')


class Pools(unittest.TestCase):
    def test_the_line(self):
        self.assertTrue(sb.is_tree(gf('Banksia serrata', 0.89, '2')))
        self.assertTrue(sb.is_tree(gf('Livistona australis', 0.02, '1', 'Other (OG)')))          # a palm that stands as a tree
        self.assertFalse(sb.is_tree(gf('Cyathea australis', 0.02, '1', 'Other (OG)')))          # a tree fern, under the canopy
        self.assertFalse(sb.is_tree(gf('Pittosporum undulatum', 0.13, '1', 'Shrub (SG)')))       # a shrub first, a tree second

    def test_weigh(self):
        w, f = sb.weigh(GULLY)
        self.assertEqual(set(w), {'Banksia serrata', 'Angophora costata', 'Eucalyptus piperita', 'Corymbia gummifera', 'Ficus macrophylla', 'Livistona australis'})
        self.assertAlmostEqual(w['Angophora costata'], 0.86 * 10.8)
        self.assertAlmostEqual(w['Banksia serrata'], 0.89 * 1.8)          # found as often, but a fraction of the cover
        self.assertAlmostEqual(f, 0.89 + 0.86 + 0.85 + 0.75 + 0.01 + 0.02)

    def test_weigh_folds_and_splits(self):
        w, f = sb.weigh([gf('Eucalyptus botryoides <--> saligna', 0.4, '4'), gf('Eucalyptus saligna', 0.5, '3'),
                         gf('Ficus macrophylla', 0.1, '1'), gf('Ficus macrophylla subsp. macrophylla', 0.1, '1')])
        self.assertAlmostEqual(w['Eucalyptus botryoides'], 0.5 * 0.4 * 36)
        self.assertAlmostEqual(w['Eucalyptus saligna'], 0.5 * 0.4 * 36 + 0.5 * 10.8)
        self.assertAlmostEqual(w['Ficus macrophylla'], 0.2)

    def test_cut(self):
        taxa, dropped = sb.cut([('A', 'a', 50), ('B', 'b', 30), ('C', '', 19.5), ('D', 'd', 0.5)])
        self.assertEqual([t[0] for t in taxa], ['A', 'B', 'C'])
        self.assertAlmostEqual(sum(t[2] for t in taxa), 1, places=3)
        self.assertAlmostEqual(dropped, 0.005)
        # two spellings of one accepted name are one taxon, its first common name kept where the first has none
        taxa, dropped = sb.cut([('A', '', 1), ('A', 'a', 1), ('B', 'b', 2)])
        self.assertEqual(taxa, [('A', 'a', 0.5), ('B', 'b', 0.5)])
        self.assertEqual(sb.cut([]), ([], 1.0))

    def test_has_trees(self):
        self.assertTrue(sb.has_trees(4.3, [('A', 'a', 1)]))
        self.assertFalse(sb.has_trees(0.12, [('A', 'a', 1)]))       # a sedgeland whose plots hold a tree one time in eight
        self.assertFalse(sb.has_trees(3, []))


class Grid(unittest.TestCase):
    def test_square(self):
        # a 3 x 2 cell square on a 10 x 10 grid of 0.001 degrees: exactly its cells
        s, w = -34.0, 150.0; c = 0.001
        sq = [[[w + .002, s + .005], [w + .005, s + .005], [w + .005, s + .007], [w + .002, s + .007], [w + .002, s + .005]]]
        self.assertEqual(sb.spans(sq, s, w, 10, 10, c), [(3, 2, 5), (4, 2, 5)])

    def test_hole_and_two_outer_rings(self):
        s, w = 0.0, 0.0; c = 1.0
        outer = [[0, 0], [6, 0], [6, 6], [0, 6], [0, 0]]; hole = [[2, 2], [2, 4], [4, 4], [4, 2], [2, 2]]
        got = sb.spans([outer, hole], s, w, 6, 6, c)
        cells = {(r, col) for r, a, b in got for col in range(a, b)}
        self.assertEqual(len(cells), 36 - 4)
        self.assertNotIn((2, 2), cells); self.assertNotIn((3, 3), cells); self.assertIn((0, 0), cells)
        two = [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]], [[4, 4], [5, 4], [5, 5], [4, 5], [4, 4]]]
        # rows run north to south: the square at y 4-5 is the second row, the one at y 0-1 the last
        self.assertEqual(sb.spans(two, s, w, 6, 6, c), [(1, 4, 5), (5, 0, 1)])

    def test_edge_of_the_grid(self):
        # a polygon that runs off the grid's west and north edges keeps only the cells inside
        got = sb.spans([[[-3, 1], [2, 1], [2, 9], [-3, 9], [-3, 1]]], 0.0, 0.0, 4, 4, 1.0)
        self.assertEqual(got, [(0, 0, 2), (1, 0, 2), (2, 0, 2)])

    def test_vertex_on_a_centre_line(self):
        # a diamond whose side vertices sit exactly on a row's centre line: counted once, so the row is filled, not lost
        d = [[[2.5, 0.0], [5.0, 2.5], [2.5, 5.0], [0.0, 2.5], [2.5, 0.0]]]
        got = dict((r, (a, b)) for r, a, b in sb.spans(d, 0.0, 0.0, 5, 5, 1.0))
        self.assertEqual(got[2], (0, 5))
        self.assertEqual(got[0], (2, 3))

    def test_a_polygon_from_the_map(self):
        # a real polygon of 450 square metres, traced on half-metre cells, covers its own area to within a few per cent
        # (at the bake's 10 m cells one this small is a handful of cells, and which handful depends on where the grid falls)
        oid, pct, rings = STEPS
        lat = rings[0][0][1]; mlat, mlon = 110950.0, 111320.0 * math.cos(math.radians(lat))
        ring = rings[0]; area = abs(sum(x0 * mlon * y1 * mlat - x1 * mlon * y0 * mlat for (x0, y0), (x1, y1) in zip(ring, ring[1:]))) / 2
        cell = 0.5 / mlat
        got = sb.spans(rings, -34.1215, 150.2818, 100, 200, cell)
        n = sum(b - a for r, a, b in got)
        self.assertAlmostEqual(n * cell * mlat * cell * mlon / area, 1, delta=0.03)

    def test_window(self):
        box = (-34.1, 150.27, -33.6, 151.4); shape = sb.grid_shape(box)
        self.assertEqual(shape, (5000, 11300))
        (r0, r1, c0, c1), b = sb.window(box, sb.CELL, (-33.895, 151.185, -33.845, 151.235), shape)
        self.assertEqual((r0, r1, c0, c1), (2450, 2950, 9150, 9650))
        self.assertEqual(b, (-33.895, 151.185, -33.845, 151.235))
        # a box between cells is widened to whole cells; one past the map is held to it
        (r0, r1, c0, c1), b = sb.window(box, sb.CELL, (-33.89505, 151.18505, -33.84495, 151.23495), shape)
        self.assertEqual(b, (-33.8951, 151.185, -33.8449, 151.235))
        (r0, r1, c0, c1), b = sb.window(box, sb.CELL, (-35, 150, -33, 152), shape)
        self.assertEqual(((r0, r1, c0, c1), b), ((0, 5000, 0, 11300), box))

    def test_cell_areas(self):
        a = sb.cell_areas((-34.1, 150.27, -33.6, 151.4), 5000)
        self.assertAlmostEqual(a[2500], 0.0103, places=4)   # about 11.1 by 9.2 m
        self.assertGreater(a[0], a[-1])                      # cells narrow toward the south

    def test_pages(self):
        # the cache's shape: what fetch_svtm writes and svtm_pages reads back
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'svtm'))
            json.dump(dict(ids=[STEPS[0]]), open(os.path.join(d, 'svtm', 'ids.json'), 'w'))
            with gzip.open(os.path.join(d, 'svtm', 'page-0000.json.gz'), 'wt') as f: json.dump(dict(features=[STEPS]), f)
            self.assertEqual(list(sb.svtm_pages(d)), [(3482, STEPS[2])])


class Service(unittest.TestCase):
    def test_odata_follows_next_links(self):
        pages = [({'value': [{'a': 1}, {'a': 2}], '@odata.nextLink': 'https://next'}, 10), ({'value': [{'a': 3}]}, 5)]
        asked = []
        def get(method, url, params=None): asked.append((url, params)); return pages[len(asked) - 1]
        rows, nb = sb.odata(get, 'VegetationClassification_PCTGrowthForm', 'PCTID eq 3595', 'PCTID')
        self.assertEqual(([r['a'] for r in rows], nb), ([1, 2, 3], 15))
        self.assertEqual(asked[1], ('https://next', None))
        self.assertEqual(asked[0][1]['$filter'], 'PCTID eq 3595')

    def test_quote(self):
        self.assertEqual(sb._q("Eucalyptus sp. 'Bago'"), "'Eucalyptus sp. ''Bago'''")


TABLE = sb.load_table()


class Contract(unittest.TestCase):
    """The table in the repository, as the bake receives it."""
    SMALL = dict(map=dict(name='State Vegetation Type Map', asof='2025', licence='CC BY 4.0'), communities=[
        dict(pct=3595, name='Sydney Coastal Sandstone Gully Forest', taxa=[dict(name='Angophora costata', common='Sydney Red Gum', weight=0.6),
                                                                           dict(name='Eucalyptus piperita', common='Sydney Peppermint', weight=0.4)]),
        dict(pct=3925, name='Sydney Sandstone Button Grass Sedgeland', none='fewer than 0.5 tree species a plot'),
        dict(pct=3320, name='Cumberland Shale Plains Woodland', taxa=[dict(name='Eucalyptus tereticornis', common='Forest Red Gum', weight=1.0)])])

    def test_sources_and_pools(self):
        council = [dict(id='cos-trees', name='City of Sydney', asof='2026', licence='CC BY 4.0')]
        src = sb.sources(self.SMALL, council)
        self.assertEqual(src[0]['id'], 'cos-trees')
        self.assertEqual(src[1], dict(id='nsw-svtm-extant-pct', name='State Vegetation Type Map', asof='2025', licence='CC BY 4.0', kind='map',
                                      community='Sydney Coastal Sandstone Gully Forest'))
        self.assertEqual(src[2]['community'], 'Cumberland Shale Plains Woodland')
        p = sb.pools(self.SMALL, len(council))
        self.assertIsNone(p[0])
        self.assertEqual(p[1], dict(src=1, taxa=[('Angophora costata', 'Sydney Red Gum', 0.6), ('Eucalyptus piperita', 'Sydney Peppermint', 0.4)]))
        self.assertEqual(p[2]['src'], 2)

    @unittest.skipUnless(TABLE['communities'], 'no table built')
    def test_the_table(self):
        pooled = sb.pooled(TABLE)
        self.assertGreater(len(pooled), 100)
        self.assertLessEqual(len(sb.TREE_SOURCES), 1023)
        self.assertEqual(sb.TREE_SOURCES[0]['id'], 'cos-trees')
        self.assertEqual(len(sb.TREE_SOURCES), 1 + len(pooled))
        self.assertTrue(all(s['kind'] == 'map' and s['community'] and s['licence'] == 'CC BY 4.0' for s in sb.TREE_SOURCES[1:]))
        self.assertEqual([c['pct'] for c in TABLE['communities']], sorted(c['pct'] for c in TABLE['communities']))
        names = load_names()
        for c in pooled:
            self.assertAlmostEqual(sum(t['weight'] for t in c['taxa']), 1, delta=0.002, msg=c['name'])
            self.assertTrue(all(t['weight'] >= sb.FLOOR * 0.99 for t in c['taxa']), c['name'])
            for t in c['taxa']:
                # each taxon is the name names.csv gives every BioNet name it was drawn from
                for row in t['bionet']:
                    for s, share in sb.parts(row[0]):
                        if names.get(key(s), ('',))[0] == t['name']: break
                    else: self.fail(f'{t["name"]} in {c["name"]}: no BioNet name of it maps there in names.csv ({row[0]})')
        gully = next(c for c in pooled if c['pct'] == 3595)
        self.assertEqual({t['name'] for t in gully['taxa'][:2]}, {'Angophora costata', 'Eucalyptus piperita'})
        self.assertIn('Banksia serrata', [t['name'] for t in gully['taxa']])


if __name__ == '__main__':
    unittest.main()
