"""Buildings kept clear of the decks over them (tools/bake/headroom.py). Needs numpy and shapely."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np, shapely
    from shapely.geometry import box
    import headroom
except ImportError: np = None


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Headroom(unittest.TestCase):
    def deck(s, a, b, x=5., w=8., rail=False, **k): return headroom.Headroom([(np.array([[x, -50.], [x, 150.]]), np.array([a, b], float), w, rail)], 1.4, **k)

    def test_a_guess_is_lowered_under_a_ramp(s):
        g = box(0, 0, 40, 25); h, p = s.deck(9.5, 9.5).fit(g, 3.25, 7.5)          # Totaline's figures
        s.assertAlmostEqual(h, 9.5 - 1.4 - .3 - 3.25); s.assertEqual(sum(q.area for q in p), g.area)

    def test_the_lowest_part_of_a_sloping_deck_over_it_counts(s):
        h, _ = s.deck(6, 16).fit(box(0, 0, 40, 25), 0, 9); s.assertAlmostEqual(h, 8.5 - 1.7)       # 8.5 m where the ramp meets the footprint
        z = np.array([12., 7., 12.]); D = headroom.Headroom([(np.array([[5., -50.], [5., 12.], [5., 150.]]), z, 8., False)], 1.4)
        s.assertAlmostEqual(D.fit(box(0, 0, 40, 25), 0, 9)[0], 7 - 1.7)                            # a dip between its ends

    def test_what_fits_is_left(s):
        g = box(0, 0, 40, 25); s.assertEqual(s.deck(12, 12).fit(g, 0, 7.5), (7.5, [g])); s.assertEqual(s.deck(9, 9, x=-20).fit(g, 0, 7.5), (7.5, [g]))

    def test_an_edge_is_trimmed_and_the_height_kept(s):
        h, p = s.deck(8, 8, x=-3).fit(box(0, 0, 40, 25), 0, 7.5); s.assertEqual(h, 7.5); s.assertAlmostEqual(shapely.union_all(p).bounds[0], 1.3)

    def test_nothing_is_squeezed_under_a_deck_too_low(s):
        h, p = s.deck(3, 3, x=8).fit(box(0, 0, 40, 25), 0, 7.5); s.assertEqual(h, 7.5); s.assertAlmostEqual(sum(q.area for q in p), 40 * 25 - 8.6 * 25)

    def test_a_footprint_nearly_all_under_a_low_deck_stays(s):
        g = box(1, 0, 9, 25); s.assertEqual(s.deck(3, 3).fit(g, 0, 6), (6, [g]))

    def test_a_stations_building_stands_on_its_deck(s):
        g = box(0, 0, 40, 25); s.assertEqual(s.deck(9, 9, rail=True, by_platform=lambda g: True).fit(g, 0, 7.5), (7.5, [g])); s.assertLess(s.deck(9, 9, rail=True).fit(g, 0, 7.5)[0], 7.5)


if __name__ == '__main__': unittest.main()
