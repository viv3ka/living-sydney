"""River banks (banks.py) on made-up water. Needs numpy and shapely (.geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np, shapely
    from shapely import STRtree
    from shapely.geometry import LineString, Polygon, box
    import banks
except ImportError: banks = None


@unittest.skipIf(banks is None, 'needs the bake\'s Python')
class Follow(unittest.TestCase):
    river = Polygon([(0, 0), (400, 0), (400, 40), (0, 40)])
    def test_takes_a_near_bank_and_keeps_a_far_one(self):
        # the survey's south bank bows 5 m into the land, its north one 30 m
        survey = Polygon([(0, 0), (100, 0), (150, -5), (200, 0), (400, 0), (400, 40), (300, 40), (250, 70), (200, 40), (0, 40)])
        g = banks.follow(self.river, survey)
        self.assertAlmostEqual(g.bounds[1], -5, 2); self.assertAlmostEqual(g.bounds[3], 40, 2)
    def test_gives_up_water_the_survey_calls_land(self):
        survey = Polygon([(0, 0), (100, 0), (150, 5), (200, 0), (400, 0), (400, 40), (0, 40)])
        self.assertAlmostEqual(self.river.area - banks.follow(self.river, survey).area, 250, 0)
    def test_puts_no_water_under_a_path(self):
        survey = Polygon([(0, 0), (100, 0), (150, -5), (200, 0), (400, 0), (400, 40), (0, 40)])
        g = banks.follow(self.river, survey, STRtree([LineString([(0, -3), (400, -3)])]))
        self.assertAlmostEqual(g.area, self.river.area, 1)
    def test_does_not_cut_a_river_in_two(self):
        # the survey stops either side of a bridge 10 m wide
        survey = shapely.union_all([box(0, 0, 195, 40), box(205, 0, 400, 40)])
        self.assertAlmostEqual(banks.follow(self.river, survey).area, self.river.area, 1)
    def test_keeps_an_island_the_survey_lacks(self):
        isle = self.river.difference(box(100, 15, 130, 22))
        self.assertAlmostEqual(banks.follow(isle, self.river).area, isle.area, 1)


@unittest.skipIf(banks is None, 'needs the bake\'s Python')
class Round(unittest.TestCase):
    bend = Polygon([(0, 0), (100, 0), (180, 50), (180, 90), (90, 40), (0, 40)])
    def test_rounds_gentle_corners_and_keeps_square_ones(self):
        g = banks.round_banks(self.bend); c = shapely.get_coordinates(g)
        has = lambda p: np.hypot(*(c - p).T).min() < .02
        self.assertTrue(has((0, 0)) and has((0, 40))); self.assertFalse(has((100, 0)))
        d = np.diff(shapely.get_coordinates(g.exterior), axis=0); a = np.arctan2(d[:, 1], d[:, 0]); t = np.degrees(np.abs((np.roll(a, -1) - a + np.pi) % (2 * np.pi) - np.pi))
        self.assertFalse(((t > 10) & (t < 64)).any())
        self.assertLess(shapely.hausdorff_distance(g.boundary, self.bend.boundary, densify=.05), 3)
    def test_leaves_the_edge_shared_with_the_sea(self):
        sea = Polygon([(100, 0), (180, 50), (300, -50)])
        self.assertLess(shapely.intersection(banks.round_banks(self.bend, sea), sea).area, .1)
        self.assertLess(np.hypot(*(shapely.get_coordinates(banks.round_banks(self.bend, sea)) - (100, 0)).T).min(), .02)


@unittest.skipIf(banks is None, 'needs the bake\'s Python')
class Hold(unittest.TestCase):
    def test_keeps_the_bank_a_model_was_fitted_to_and_no_other(self):
        old = box(0, 0, 400, 40); wharf = box(110, 40, 190, 50)
        # beside the wharf the new bank draws back, then bows into it; further on it draws back too
        new = Polygon([(0, 0), (400, 0), (400, 40), (350, 38), (300, 40), (190, 40), (170, 42), (150, 40), (130, 38), (110, 40), (0, 40)])
        g = banks.hold(old, new, [wharf]); far = box(200, 0, 400, 60)
        self.assertLess(shapely.symmetric_difference(g, old).difference(far).area, .1)
        self.assertLess(shapely.symmetric_difference(g, new).intersection(far).area, .1)


@unittest.skipIf(banks is None, 'needs the bake\'s Python')
class Share(unittest.TestCase):
    def test_sections_tile_the_new_water_and_the_park_reaches_it(self):
        a, b = box(0, 0, 100, 40), box(100, 0, 200, 40); old = banks.join([a, b])
        new = Polygon([(0, 0), (60, 3), (200, 0), (200, 40), (150, 44), (0, 40)])
        (p, q), lost = banks.share([a, b], old, new)
        self.assertLess(shapely.symmetric_difference(shapely.union_all([p, q]), new).area, .1)
        self.assertLess(shapely.intersection(p, q).area, .05)
        park = box(0, -50, 200, 0); grown = banks.cover([park, box(0, 40, 200, 90)], lost)
        self.assertEqual(list(grown), [0]); self.assertLess(shapely.union_all(lost).difference(grown[0]).area, .1)


if __name__ == '__main__': unittest.main()
