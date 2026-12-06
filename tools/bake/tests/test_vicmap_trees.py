"""Vicmap Tree Urban across Melbourne's map (tools/bake/cities/vicmap_trees.py): the fetch's pieces, the points read as an
aerial survey's trees, and where the survey reaches. Standard library, and numpy where a test says so:
python3 -m unittest discover -s tools/bake/tests (tests/bake-python.test.ts runs it with the rest)."""
import json, math, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from cities import vicmap_trees as vt

try: import numpy as np
except ImportError: np = None

# the WFS's CSV as it came on 5 December 2026 (outputFormat=csv, propertyName=height_m,canopy_radius_m,height_end_date,geom)
CSV = '''FID,canopy_radius_m,height_m,height_end_date,geom
tree_urban.1834102,3.2,7.41,2018-10-27Z,POINT (-37.8136052 144.9631651)
tree_urban.1834103,1.6,-0.4,2018-10-27Z,POINT (-37.8136521 144.9634402)
tree_urban.1834104,,12.0,,POINT (-37.8137 144.9635)
tree_urban.1834105,2.0,5.0,2018-10-27Z,
'''
MAP = (-38.16, 144.6, -37.58, 145.4)   # Melbourne's bounds (shared/cities/melbourne.json): south, west, north, east


class Fetch(unittest.TestCase):
    def test_parse(self):
        got = vt.parse(CSV)
        self.assertEqual(len(got), 3)                                       # the row with no geometry is skipped
        self.assertEqual(got[0], ('tree_urban.1834102', [144.9631651, -37.8136052, 7.41, 3.2, 2018]))   # lat first in the WFS
        self.assertEqual(got[1][1][2], -0.4)                                # a height below the ground is read; the window drops it
        self.assertEqual(got[2][1][2:], [12.0, None, None])

    def test_parse_lon_first(self):
        self.assertEqual(vt.parse('FID,geom\na,POINT (144.9 -37.8)\n')[0][1][:2], [144.9, -37.8])

    def test_cells(self):
        self.assertEqual(vt.cell_of(144.9631651, -37.8136052), (28992, -9454))
        self.assertEqual(vt.cell_range(MAP), (28920, 29080, -9540, -9395))   # the map's edges fall on cells' edges
        self.assertEqual(vt.cell_range((-37.8001, 144.9001, -37.7999, 144.9049)), (28980, 28981, -9451, -9449))

    def test_tiles(self):
        ts = vt.tiles(MAP)
        self.assertEqual(len(ts), 110)
        cells = [(x, y) for _, _, x0, x1, y0, y1 in ts for x in range(x0, x1) for y in range(y0, y1)]
        self.assertEqual(len(cells), 160 * 145); self.assertEqual(len(set(cells)), len(cells))   # every cell once
        for X, Y, x0, x1, y0, y1 in ts:
            self.assertTrue(X * 16 <= x0 < x1 <= (X + 1) * 16 and Y * 16 <= y0 < y1 <= (Y + 1) * 16)

    def test_by_cell(self):
        pts = [[144.9631651, -37.8136052, 7, 3, 2018], [144.9651, -37.8136, 7, 3, 2018], [145.5, -37.8, 7, 3, 2018]]
        got = vt.by_cell(pts, 28992, 28994, -9454, -9453)
        self.assertEqual(sorted(got), [(28992, -9454), (28993, -9454)])
        self.assertEqual(got[(28992, -9454)], [pts[0]]); self.assertEqual(got[(28993, -9454)], [pts[1]])   # the third is outside


class Trees(unittest.TestCase):
    def test_believed(self):
        for h in (vt.LOW, 6.0, vt.HIGH): self.assertTrue(vt.believed(h), h)
        for h in (None, float('nan'), -0.4, 0.0, vt.LOW - 0.01, vt.HIGH + 0.01, 181.0): self.assertFalse(vt.believed(h), h)
        self.assertEqual((vt.LOW, vt.HIGH), (1.0, 81.0))   # the window chosen on the map's 6.8 million points (5 December 2026)

    def test_twice(self):
        e = 145.0   # a line between two cells (145.0 / 0.005 = 29000)
        pts = [[e, -37.81, 7.0, 3.0, 2018], [e + 1e-7, -37.81 + 1e-7, 7.0, 3.0, 2018],   # the same tree from ArcGIS and the WFS
               [e, -37.81, 7.0, 3.0, 2018],                                               # and from ArcGIS twice
               [e, -37.81, 9.0, 3.0, 2018],                                               # another tree at the same spot
               [e + 0.001, -37.8113, 7.0, 3.0, 2018], [e + 0.001, -37.8113, 7.0, 3.0, 2018]]   # inside a cell: not looked at
        self.assertEqual(vt.twice(pts), {1, 2})


@unittest.skipIf(np is None, 'numpy is not installed')
class Read(unittest.TestCase):
    def cache(self, d, cells):
        os.makedirs(os.path.join(d, 'misc', 'vicmap-trees'))
        for (x, y), pts in cells.items():
            with open(os.path.join(d, 'misc', 'vicmap-trees', f'{x}_{y}.json'), 'w') as f: json.dump(pts, f)

    def test_trees(self):
        box = (-37.812, 144.995, -37.808, 145.005)   # two cells either side of 145.0
        a = [[144.999, -37.81, 7.0, 3.0, 2018], [145.0, -37.809, 6.0, 2.0, 2018], [144.998, -37.811, -0.4, 1.0, 2018],
             [144.997, -37.811, 181.0, 8.0, 2018], [144.996, -37.8115, 4.0, None, None], [144.990, -37.81, 7.0, 3.0, 2018]]
        b = [[145.0, -37.809, 6.0, 2.0, 2018], [145.002, -37.81, 30.0, 26.0, 2018]]
        with tempfile.TemporaryDirectory() as d:
            self.cache(d, {(28999, -9453): a, (29000, -9453): b})
            t = vt.trees(d, box, 10)
            self.assertEqual(sorted(zip(t['lon'].tolist(), t['h'].tolist())), [(144.996, 4.0), (144.999, 7.0), (145.0, 6.0), (145.002, 30.0)])
            i = t['lon'].tolist().index(144.999)
            self.assertEqual(t['crown'][i], 6.0)                                  # twice the radius
            self.assertTrue(math.isnan(t['crown'][t['lon'].tolist().index(144.996)]))     # no radius
            self.assertTrue(math.isnan(t['crown'][t['lon'].tolist().index(145.002)]))     # 52 m across: not believed
            self.assertEqual(set(t['name']), {''}); self.assertEqual(set(t['common']), {''})
            self.assertEqual(set(t['basis'].tolist()), {2}); self.assertEqual(set(t['src'].tolist()), {10}); self.assertEqual(set(t['hsrc'].tolist()), {0})
            self.assertEqual({len(v) for v in t.values()}, {4})
            os.remove(os.path.join(d, 'misc', 'vicmap-trees', '29000_-9453.json'))
            with self.assertRaises(SystemExit): vt.trees(d, box, 10)               # a cell never fetched is not read as treeless



@unittest.skipIf(np is None, 'numpy is not installed')
class Cover(unittest.TestCase):
    def grid(self, rows):
        return np.array([[c == '#' for c in r] for r in rows])

    def test_dilate(self):
        m = np.zeros((7, 7), bool); m[3, 3] = True
        self.assertEqual(int(vt.dilate(m, 2).sum()), len(vt.disc(2)))     # 13 cells: a disc of radius 2
        m = np.zeros((3, 3), bool); m[0, 0] = True
        self.assertEqual(vt.dilate(m, 1).tolist(), [[True, True, False], [True, False, False], [False, False, False]])

    def test_fill(self):
        ring = self.grid(['.....', '.###.', '.#.#.', '.###.', '.....'])
        self.assertTrue(vt.fill(ring)[2, 2])                                # a hole is filled
        cup = self.grid(['.....', '.#.#.', '.#.#.', '.###.', '.....'])
        self.assertEqual(vt.fill(cup).tolist(), cup.tolist())               # a cup open to the edge is not
        edge = self.grid(['#.#', '###', '...'])
        self.assertFalse(vt.fill(edge)[0, 1])                               # nor a gap on the edge itself

    def test_bridge(self):
        v = np.array([c == '#' for c in '..#...#.#....#..'])
        self.assertEqual(''.join('#' if x else '.' for x in vt.bridge(v, 3)), '..#######....#..')   # gaps of 3 and 1 bridged, 4 not, ends kept

    def test_fill_edge(self):
        # treeless land cut by the grid's west edge, between two stretches the survey reaches: closed with edge_gap; and a
        # corner the survey never reached stays open
        m = self.grid(['.........', '.........', '####.....', '...#.....', '...#.....', '####.....', '#.......#'])
        self.assertFalse(vt.fill(m)[3, 0])
        f = vt.fill(m, 2)
        self.assertTrue(f[3:5, 0:3].all())                                  # the paddock on the edge
        self.assertFalse(f[0:2].any())                                      # the corner beyond the survey
        self.assertFalse(vt.fill(m, 1)[3, 0])                               # a gap of two is not bridged by one

    def test_close(self):
        m = np.zeros((9, 20), bool); m[2:7, 0:6] = True; m[2:7, 9:15] = True   # two blocks three cells apart
        self.assertTrue(vt.close(m, 2)[4, 7])                               # the gap between them closed
        self.assertTrue(vt.close(m, 2)[4, 0])                               # and the grid's edge not worn away
        self.assertFalse(vt.close(m, 1)[4, 7])                              # a disc of 1 does not reach across three
        self.assertFalse(vt.close(m, 2)[0, 18])                             # nor does closing reach beyond the blocks

    def test_reach(self):
        # a suburb of trees with a treeless street through it and a treeless yard in it; bush beyond, where the survey stops
        occ = self.grid(['#.#.#.#.#.#...............',
                         '.#.#.#.#.#.#..............',
                         '#.#.#.#.#.#...............',
                         '...........#..............',     # the street
                         '#.#.#.#.#.#...............',
                         '.#.#.......#..............',     # the yard
                         '#.#.#.......#.............',
                         '.#.#.#.#.#.#..............'])
        r = vt.reach(occ, r=2)
        self.assertTrue(r[3, :10].all())                                     # the street stays inside the reach
        self.assertTrue(r[5, 5:10].all())                                    # and the yard
        self.assertFalse(r[:, 16:].any())                                    # the bush beyond does not
        # a treeless shore between the trees and the sea: inside the reach only when the sea is known
        occ = self.grid(['#.#.#.#.#', '.#.#.#.#.', '#.......#', '.#.....#.', '#.......#', '.........', '.........'])
        wet = self.grid(['.........', '.........', '.........', '.........', '.........', '.........', '#########'])
        self.assertFalse(vt.reach(occ, r=1)[3:6, 3:6].any())
        self.assertTrue(vt.reach(occ, wet, r=1)[2:6, 2:7].all())

    def test_cut(self):
        g = np.arange(20).reshape(4, 5) % 2 == 0                               # 4 rows of 0.1 degrees, 5 columns of 0.1
        got = vt.cut_grid(g, (-38.0, 145.0, -37.6, 145.5), (-37.85, 145.12, -37.7, 145.3))
        self.assertEqual(got['grid'].tolist(), g[1:3, 1:3].astype('u1').tolist())   # rows 1 and 2: -37.85 lies in row 2
        self.assertEqual(got['grid'].dtype, np.uint8)
        for k, v in dict(south=-37.9, west=145.1, north=-37.7, east=145.3).items(): self.assertAlmostEqual(got[k], v, 9, k)
        whole = vt.cut_grid(g, (-38.0, 145.0, -37.6, 145.5), (-38.0, 145.0, -37.6, 145.5))
        self.assertEqual(whole['grid'].shape, (4, 5))

    def test_counts(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'misc', 'vicmap-trees'))
            pts = {(28999, -9453): [[144.9951, -37.8081, 7, 3, 2018], [144.9951, -37.8081, -1, 1, 2018], [144.9999, -37.8119, 3, 1, 2018]],
                   (29000, -9453): []}
            for (x, y), p in pts.items():
                with open(os.path.join(d, 'misc', 'vicmap-trees', f'{x}_{y}.json'), 'w') as f: json.dump(p, f)
            n, edges = vt.counts(d, (-37.812, 144.995, -37.808, 145.005))
            self.assertEqual(n.shape, (10, 20))
            self.assertEqual(int(n.sum()), 3); self.assertEqual(n[0, 0], 2)     # a point below the ground still shows the survey was there
            self.assertEqual(n[9, 9], 1)
            for a, b in zip(edges, (-37.812, 144.995, -37.808, 145.005)): self.assertAlmostEqual(a, b, 9)
            box = os.path.join(d, 'box--37.81_144.99_-37.80_145.0'); os.makedirs(box)
            self.assertEqual(int(vt.counts(box, (-37.812, 144.995, -37.808, 145.005))[0].sum()), 3)   # a box bake reads the city's cache


@unittest.skipIf(np is None, 'numpy is not installed')
class Thin(unittest.TestCase):
    def test_density(self):
        n = np.ones((9, 9))   # a point to a cell of 100 by 100 m: 100 a square kilometre, at the edge too
        self.assertTrue(np.allclose(vt.density(n, 100.0, 100.0, r=250.0), 100.0))
        n = np.zeros((9, 9)); n[4, 4] = 13   # 13 points in the middle cell, 21 cells (0.21 km2) within 250 m of it
        d = vt.density(n, 100.0, 100.0, r=250.0)
        self.assertAlmostEqual(d[4, 4], 13 / 0.21); self.assertEqual(d[0, 0], 0.0); self.assertGreater(d[4, 6], 0.0)

    def test_thin(self):
        res, wood, reserve = (vt.AREA_ORDER.index(k) + 1 for k in ('residential', 'wood', 'reserve'))
        lu = np.array([[res] * 6 + [wood] * 6 + [reserve] * 6] * 6, 'u1')
        sparse = np.zeros(lu.shape); sparse[:, ::3] = 1   # a point to three cells of 30 by 30 m: 370 a km2
        th = vt.thin(sparse, lu, 30.0, 30.0)
        self.assertFalse(th['residential'][:, :4].any())     # more than a fifth of 1,667 a km2: the survey saw these houses' trees
        self.assertTrue(th['wood'][:, 8:10].all())           # under a fifth of the 5,200 the bake draws in a wood: thin
        empty = vt.thin(np.zeros(lu.shape), lu, 30.0, 30.0)
        self.assertTrue(empty['residential'][:, :6].all()); self.assertTrue(empty['wood'][:, 6:12].all())
        for m in empty.values(): self.assertFalse(m[:, 12:].any())   # a reserve (the grasslands) stays covered, however bare

    def test_area_order(self):
        import ast, re
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake.py')).read()
        self.assertEqual(vt.AREA_ORDER, ast.literal_eval(re.search(r'^area_order = (\[.*?\])$', src, re.M).group(1)))


try: import shapely
except ImportError: shapely = None


@unittest.skipIf(np is None or shapely is None, 'numpy or shapely is not installed')
class Towers(unittest.TestCase):
    def test_towers(self):
        from shapely.geometry import box
        tower, house = box(0, 0, 30, 30), box(100, 0, 110, 10)   # metres: a tower 60 m tall, a block of flats 26 m
        x = np.array([33.0, 33.0, 40.0, 33.0, 104.0, 15.0]); y = np.array([15.0, 15.0, 15.0, 15.0, 13.0, 15.0])
        h = np.array([58.0, 44.0, 60.0, 80.1, 27.0, 31.0])
        got = vt.towers(x, y, h, np.array([tower, house], object), np.array([60.0, 26.0]))
        # 3 m off the tower at its height: gone; at 44 m, beyond a quarter of 60's: kept; 10 m off: kept; 80 m: kept (the
        # tower is not within a quarter of it); 3 m off the flats, as tall: gone; on the tower's roof, half its height: kept
        self.assertEqual(got.tolist(), [True, False, False, False, True, False])
        self.assertFalse(vt.towers(x, y, h, np.zeros(0, object), np.zeros(0)).any())


if __name__ == '__main__':
    unittest.main()
