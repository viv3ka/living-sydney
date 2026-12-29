"""underground.py: the footprints that are buildings mapped under the ground, which the bake does not raise. Needs numpy and
shapely (the bake's Python)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    from shapely.geometry import Polygon, box
    import underground
except ImportError:
    np = None

if np is not None:
    CONCOURSE = Polygon([(0, 0), (60, 0), (60, 40), (100, 40), (100, 100), (0, 100)])   # a station's, under a park: 7,600 m2
    RESERVOIR = box(500, 500, 540, 530)


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Underground(unittest.TestCase):
    def below(s, *feet): return underground.below(np.array(feet, dtype=object), [CONCOURSE, RESERVOIR]).tolist()

    def test_a_footprint_that_is_an_underground_outline_is_one(s):
        s.assertEqual(s.below(CONCOURSE, RESERVOIR), [True, True])

    def test_so_is_the_outline_drawn_a_little_differently(s):
        moved = Polygon([(x + 1.5, y - 1) for x, y in CONCOURSE.exterior.coords]); squared = box(500, 500, 540, 527)
        s.assertEqual(s.below(moved, squared), [True, True])

    def test_what_stands_over_one_is_kept(s):
        kiosk = box(20, 20, 26, 24); tower = box(-30, 60, 40, 130); plaza = box(-20, -20, 120, 120)   # in the park, on a corner, all round
        s.assertEqual(s.below(kiosk, tower, plaza), [False, False, False])

    def test_what_stands_elsewhere_is_kept(s):
        s.assertEqual(s.below(box(200, 0, 260, 100), box(100, 100, 160, 160)), [False, False])   # apart, and touching at a corner

    def test_a_footprint_that_crosses_itself_is_read_all_the_same(s):
        bow = Polygon([(0, 0), (100, 100), (100, 0), (0, 100)])
        s.assertEqual(s.below(bow, CONCOURSE), [False, True])

    def test_nothing_under_the_ground_or_nothing_built(s):
        s.assertEqual(underground.below(np.array([CONCOURSE, RESERVOIR], dtype=object), []).tolist(), [False, False])
        s.assertEqual(underground.below(np.array([], dtype=object), [CONCOURSE]).tolist(), [])


if __name__ == '__main__':
    unittest.main()
