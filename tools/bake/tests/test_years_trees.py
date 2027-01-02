"""The trees' planting years (tools/years/bake_trees.py). Run with the bake's Python, from the root of the checkout, beside a finished city:

  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_years_trees.py'"""
import json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'years'), os.path.join(ROOT, 'tools', 'bake')]
CITY = os.environ.get('CITY'); HERE = bool(CITY) and os.path.exists(f'{ROOT}/web/public/{CITY}/city/meta.json')
if HERE: import bake_trees as B


@unittest.skipUnless(HERE, 'set CITY to a city that is baked here')
class Trees(unittest.TestCase):
    def test_the_council_s_year_is_believed_only_of_a_trunk_that_could_be_so_young(s):
        y = B.NOW - 10; s.assertEqual(B.planted('Platanus', 8, 20, y), (y, 3)); got = B.planted('Platanus', 18, 70, y); s.assertEqual(got[1], 2); s.assertLess(got[0], y - 40)
    def test_a_trunk_tells_before_a_height(s): s.assertEqual([B.planted('Ulmus', 10, 40)[1], B.planted('Ulmus', 10)[1]], [2, 1])
    def test_a_bigger_tree_is_never_younger(s):
        for what, sizes in (('trunk', range(2, 300)), ('height', range(1, 60))):
            for g in B.G[what]: a = [B.guess(what, g, v) for v in sizes]; s.assertEqual(a, sorted(a), (what, g))
    def test_no_tree_is_planted_this_year_or_after(s): s.assertLess(B.planted('Acacia', .5)[0], B.NOW); s.assertLess(B.planted('Acacia', 2, 1, B.NOW)[0], B.NOW)
    def test_no_later_than_the_records_begin(s): s.assertEqual(B.planted('Ulmus', 3, 5, 0, 2004)[0], 2004)

    def test_a_park_s_trees_are_dealt_by_its_shares_the_tallest_the_oldest(s):
        h = B.np.linspace(5, 20, 1000); y = B.deal(h, [[1850, 1879, .8], [1899, 1912, .2]]); s.assertEqual(((y >= 1850) & (y <= 1879)).sum(), 800); s.assertEqual(((y >= 1899) & (y <= 1912)).sum(), 200)
        s.assertTrue((B.np.diff(y) <= 0).all()); s.assertEqual(len(B.deal([], [[1850, 1879, 1]])), 0)
    def test_a_tree_is_in_a_park_or_out_of_it(s):
        at = lambda la, lo: ((lo - B.LON0) * B.M_LON, (la - B.LAT0) * B.M_LAT); a, o = B.LAT0, B.LON0
        s.assertEqual(B.inside(B.np.array([at(a, o), at(a + .002, o), at(a, o - .002)]), [[a - .001, o - .001], [a - .001, o + .001], [a + .001, o + .001], [a + .001, o - .001]]).tolist(), [True, False, False])


if __name__ == '__main__': unittest.main()
