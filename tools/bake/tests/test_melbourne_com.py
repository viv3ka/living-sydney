"""The council's tiers with none left in the air (tools/bake/cities/melbourne_com.py). Needs the bake's Python, with CITY=melbourne:
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_com.py'"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, shapely
    if os.environ.get('CITY') != 'melbourne': raise ImportError   # the map's frame is the city's
    from shapely.geometry import box
    from cities.melbourne_com import grounded, towers
except ImportError: box = None


@unittest.skipIf(box is None, "needs the bake's Python and CITY=melbourne")
class Tiers(unittest.TestCase):
    def down(self, ts, low=0.0, **others):
        by = {'a': [(*t, '') for t in ts], **{k: [(*t, '') for t in v] for k, v in others.items()}}
        return [t[1] for t in grounded(by, {k: low for k in by})[0]['a']]

    def test_a_sound_stack_is_left_alone(self):
        self.assertEqual(self.down([(box(0, 0, 20, 20), 0., 10.), (box(5, 5, 15, 15), 10., 30.)]), [0., 10.])

    def test_an_overhang_is_left_alone(self):
        self.assertEqual(self.down([(box(0, 0, 20, 20), 0., 10.), (box(-5, 0, 20, 20), 10., 30.)]), [0., 10.])

    def test_a_missing_base_is_filled_to_the_lowest_level(self):
        self.assertEqual(self.down([(box(0, 0, 20, 20), 12., 20.), (box(5, 5, 15, 15), 20., 30.)]), [0., 20.])

    def test_a_missing_middle_is_filled_to_the_roof_below(self):
        self.assertEqual(self.down([(box(0, 0, 20, 20), 0., 10.), (box(5, 5, 15, 15), 24., 40.)]), [0., 10.])

    def test_a_neighbour_holds_a_tier_up(self):
        self.assertEqual(self.down([(box(40, 0, 60, 20), 0., 5.), (box(0, 0, 20, 20), 10., 20.)], b=[(box(-5, -5, 25, 25), 0., 10.)]), [0., 10.])

    def test_a_canopy_stays(self):
        self.assertEqual(self.down([(box(0, 0, 40, 10), 0., 8.), (box(0, 0, 40, 20), 12., 12.5), ]), [0., 12.])

    def test_plant_rooms_bring_back_their_tower(self):
        by = {'a': [(box(5, 5, 9, 9), 40., 43., ''), (box(20, 10, 26, 15), 42., 44., '')]}
        (s, q, lo, hi), = towers(by, {'a': 2.}, [box(3, 0, 33, 30)])
        self.assertEqual((s, lo, hi), ('a', 2., 40.)); self.assertAlmostEqual(q.area, 900, delta=1); self.assertTrue(q.buffer(.01).contains(by['a'][0][0]))

    def test_a_tower_moves_to_hold_its_plant_rooms(self):
        by = {'a': [(box(0, 5, 4, 9), 40., 43., ''), (box(20, 10, 26, 15), 42., 44., '')]}
        (_, q, _, _), = towers(by, {'a': 2.}, [box(2, 0, 32, 30)])
        self.assertTrue(q.buffer(.01).contains(by['a'][0][0]))

    def test_what_stands_on_a_plant_room_cuts_no_hole(self):
        by = {'a': [(box(5, 5, 9, 9), 40., 43., ''), (box(6, 6, 8, 8), 43., 45., ''), (box(20, 10, 26, 15), 42., 44., '')]}
        (_, q, _, _), = towers(by, {'a': 2.}, [box(3, 0, 33, 30)])
        self.assertAlmostEqual(q.area, 900, delta=1)

    def test_plant_rooms_come_before_a_neighbour(self):
        by = {'a': [(box(0, 5, 4, 9), 40., 43., ''), (box(20, 10, 26, 15), 42., 44., '')], 'b': [(box(-20, 0, 0, 30), 2., 30., '')]}
        (_, q, _, _), = towers(by, {'a': 2., 'b': 2.}, [box(4, 0, 34, 30)])
        self.assertTrue(q.buffer(.01).contains(by['a'][0][0])); self.assertEqual(q.intersection(by['b'][0][0]).area, 0)

    def test_a_building_with_its_base_brings_back_nothing(self):
        by = {'a': [(box(50, 0, 70, 20), 2., 9., ''), (box(5, 5, 9, 9), 40., 43., ''), (box(20, 10, 26, 15), 42., 44., '')]}
        self.assertEqual(towers(by, {'a': 2.}, [box(3, 0, 33, 30)]), [])


if __name__ == '__main__': unittest.main()
