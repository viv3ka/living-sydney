import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try: import numpy as np, shapely, osmium, duckdb, berths
except ImportError: berths = None


@unittest.skipIf(berths is None, 'needs the bake\'s Python')
class Berths(unittest.TestCase):
    def test_steps_are_decimetres_with_z_south(self):
        self.assertEqual(berths.steps(np.array([[1.0, 2.0], [1.0, 2.01], [3.5, -4.0]])), [10, -20, 25, 60])
        self.assertIsNone(berths.steps(np.array([[1.0, 2.0], [1.01, 2.0]])))

    def test_the_sea_takes_in_the_water_joined_to_it_and_no_lake(self):
        sea, bay, arm, lake = (shapely.box(*b) for b in ((0, 0, 100, 100), (110, 0, 200, 100), (205, 0, 300, 100), (900, 0, 999, 99)))
        g = berths.joined([sea], [lake, arm, bay])
        self.assertTrue(g.intersects(arm)); self.assertFalse(g.intersects(lake))


if __name__ == '__main__': unittest.main()
