"""seats.py: opening hours as read, and seats laid clear of buildings, roads and one another. Needs numpy and shapely (the bake's
Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    from shapely.geometry import LineString, Point, box
    import seats
    from geo import inv
    seats_inv = lambda x, n: tuple(map(float, inv(x, n)))
except ImportError:
    seats = None


@unittest.skipIf(seats is None, 'needs numpy and shapely')
class Hours(unittest.TestCase):
    def test_reads_the_usual_forms(s):
        h = seats.hours
        s.assertEqual(h('24/7'), [0, 24] * 3)
        s.assertEqual(h('Mo-Fr 07:00-15:30; Sa 08:00-14:00'), [7, 15.5, 8, 14, -1, -1])
        s.assertEqual(h('Mo-Su 12:00-01:00'), [12, 25] * 3)                       # past midnight
        s.assertEqual(h('Mo-Th 11:00-22:00; Fr-Su 11:00-24:00; PH off'), [11, 22, 11, 24, 11, 24])
        s.assertEqual(h('Tu-Su 11:30-14:30, 17:30-22:00'), [11.5, 22] * 3)         # a break counts as open
        s.assertEqual(h('07:00-16:00; Su off'), [7, 16, 7, 16, -1, -1])
    def test_says_nothing_of_what_it_cannot_read(s):
        for t in (None, '', 'sunrise-sunset', 'Mo-Fr by appointment', 'Jan-Mar 08:00-12:00', 'off'): s.assertIsNone(seats.hours(t), t)


@unittest.skipIf(seats is None, 'needs numpy and shapely')
class Lay(unittest.TestCase):
    """A street east-west 8 m wide, its footpath 7 m north of it, and a building from 10 m north."""
    def setUp(s):
        s.home = box(0, 10, 40, 30); s.street = LineString([(-50, 0), (90, 0)]); s.path = LineString([(-50, 7), (90, 7)])
        s.G = seats.Ground([s.home], [(s.street, 8.0)], [s.path])
    def lay(s, *things, own=()): return seats.lay(things, s.G, own)[0]
    def test_a_cafe_puts_its_tables_along_its_front(s):
        got = s.lay(('venue', {'amenity': 'cafe', 'outdoor_seating': 'yes', 'opening_hours': '24/7'}, Point(20, 14)))
        s.assertEqual(len(got), seats.ROW['cafe'])
        for x, n, h, kind, turn, trade, hrs in got:
            s.assertAlmostEqual(n, 10 - seats.OFF, places=5); s.assertTrue(0 < x < 40); s.assertEqual((kind, trade, turn % 180, hrs), ('table', 'cafe', 90, [0, 24] * 3))
        xs = sorted(g[0] for g in got); s.assertTrue(all(b - a > 2 for a, b in zip(xs, xs[1:])))
    def test_a_venue_without_seats_outside_gets_none(s):
        for v in ({}, {'outdoor_seating': 'no'}): s.assertEqual(s.lay(('venue', {'amenity': 'cafe', **v}, Point(20, 14))), [])
        s.assertEqual(s.lay(('venue', {'amenity': 'bar', 'outdoor_seating': 'yes', 'level': '3'}, Point(20, 14))), [])
    def test_benches_face_as_mapped_or_toward_the_path(s):
        b = lambda x, n, **t: ('bench', t, Point(x, n))
        s.assertEqual(s.lay(b(5, 5, direction='W'))[0][4], 270); s.assertEqual(s.lay(b(25, 5))[0][4], 0); s.assertEqual(s.lay(b(-20, 9))[0][4], 180)
    def test_a_bench_leaves_the_road_and_buildings(s):
        s.assertEqual(s.lay(('bench', {}, Point(20, 20))), [])
        got = s.lay(('bench', {}, Point(-10, 3)))[0]; s.assertGreater(got[1], 4); s.assertEqual(s.lay(('bench', {}, Point(-30, .1))), [])
        s.assertEqual(s.lay(('bench', {'indoor': 'yes'}, Point(60, 6)), ('bench', {'level': '-1'}, Point(70, 6))), [])
    def test_a_mapped_area_is_filled_and_serves_its_venue_once(s):
        area = box(50, 10, 62, 18); got = s.lay(('area', {}, area), ('venue', {'amenity': 'pub', 'outdoor_seating': 'yes'}, Point(49, 14)))
        s.assertGreater(len(got), 9); s.assertTrue(all(area.contains(Point(g[:2])) and g[5] == 'bar' for g in got))
    def test_a_models_own_tables_keep_others_off(s):
        got = s.lay(('area', {}, box(50, 10, 62, 18)), own=[(56, 14, 3.5, 90, 'bar')])
        s.assertEqual([g[3] for g in got].count('drawn'), 1); s.assertTrue(all(g[3] == 'drawn' or Point(g[:2]).distance(Point(56, 14)) >= 1.4 for g in got))
    def row(s, name, n, x, y, what='Cafes and Restaurants', address='1 Some Street'):
        lon, lat = seats_inv(x, y); return dict(trading_name=name, number_of_seats=n, longitude=lon, latitude=lat, industry_anzsic4_description=what, business_address=address)
    def test_a_counted_venue_gets_its_number(s):
        got, tally = seats.lay([('venue', {'amenity': 'bar', 'name': 'The Fox & Hound', 'outdoor_seating': 'yes', 'opening_hours': '24/7'}, Point(20, 14))], s.G, census=[s.row('Fox and Hound Bar', 22, 35, 20)])
        s.assertEqual(len(got), 6); s.assertTrue(all(g[5] == 'bar' and g[6] == [0, 24] * 3 for g in got)); s.assertAlmostEqual(min(abs(g[0] - 20) for g in got), 0, places=3)   # at the mapped venue's door
        s.assertFalse(tally['counted seats with no room found'])
    def test_a_big_one_goes_round_the_corner_and_out_and_says_what_is_left(s):
        got, tally = seats.lay([], s.G, census=[s.row('Hall', 120, 20, 14)]); left = tally['counted seats with no room found']
        s.assertEqual(len(got) * 4 + left, 120); s.assertGreater(len(got), 12); s.assertTrue(any(not 0 <= g[0] <= 40 for g in got))
        for g in got: s.assertGreater(s.home.distance(Point(g[:2])), .5); s.assertGreater(s.street.distance(Point(g[:2])), 4)
    def test_the_census_stands_for_the_mapped_venues_round_it(s):
        old = ('venue', {'amenity': 'cafe', 'name': 'Old Name', 'outdoor_seating': 'yes'}, Point(30, 14)); s.assertEqual(len(seats.lay([old], s.G, census=[s.row('New Name', 4, 20, 14)])[0]), 1)
        s.assertEqual(len(seats.lay([old], s.G, census=[s.row('New Name', 4, 500, 14)])[0]), seats.ROW['cafe'])
    def test_names_and_addresses(s):
        for a, b, same in (('Riverland Bar', 'Riverland', 1), ("Tiamo", 'Tiamo 2', 1), ('The Bar', 'The Cafe', 0), ('Hopscotch', 'Hopetoun', 0), ('Coffee Co', 'Coffee Co', 1)): s.assertEqual(seats.same_name(a, b), bool(same), (a, b))
        s.assertTrue(seats.upstairs('Shop 311, Level 3 300 Lonsdale Street')); s.assertFalse(seats.upstairs('Shop 4, Ground & Level 1 2 High Street'))
    def test_a_councils_bench_replaces_the_mapped_one_and_keeps_its_direction(s):
        lon, lat = seats_inv(-20, 9); f = [dict(type='Seat', description='Seat - Metal Bench', longitude=lon, latitude=lat)]
        got = seats.lay([('bench', {'direction': 'E'}, Point(-17, 9)), ('bench', {}, Point(60, 6))], s.G, furniture=f)[0]
        s.assertEqual([(g[3], g[4]) for g in got], [('metalflat', 90), ('bench', 0)]); s.assertAlmostEqual(got[0][0], -20, places=3)
        for d, k in (('Seat - Straight Seat - Wooden Battens', 'bench'), ('Seat - Metal Seat', 'metal'), ('Seat - Timber Bench with Aluminium Legs', 'flat')): s.assertEqual(seats.bench_kind(d), k)
    def test_a_councils_bare_points_look_as_the_mapped_ones(s):
        lon, lat = seats_inv(-20, 9); pt = lambda lo, la: dict(type='Feature', properties={'Central_Asset_ID': '1'}, geometry=dict(type='Point', coordinates=[lo, la]))
        f = seats.rows(dict(type='FeatureCollection', features=[pt(lon, lat), pt(*seats_inv(60, 6))])); s.assertEqual(len(f), 2)
        got = seats.lay([('bench', {'material': 'metal', 'backrest': 'no'}, Point(-18, 9)), ('bench', {'backrest': 'no'}, Point(-40, 9))], s.G, furniture=f)[0]
        s.assertEqual(sorted((round(g[0]), g[3]) for g in got), [(-40, 'flat'), (-20, 'metalflat'), (60, 'bench')])
        with s.assertRaises(SystemExit): seats.rows(dict(features=[], exceededTransferLimit=True))
    def test_nothing_stands_on_water(s):
        s.G = seats.Ground([s.home], [(s.street, 8.0)], [s.path], water=[box(41, 5, 80, 40)], piers=[box(60, 10, 70, 20)], bridges=[(LineString([(41, 30), (80, 30)]), 4.0)])
        got = s.lay(('bench', {}, Point(50, 15)), ('bench', {}, Point(65, 15)), ('bench', {}, Point(50, 30)), ('area', {}, box(44, 28, 58, 32)), ('area', {}, box(61, 11, 64, 19)))
        s.assertEqual({(g[2], g[3]) for g in got}, {('deck', 'bench'), ('deck', 'table')}); s.assertEqual([g[:2] for g in got if g[3] == 'bench'], [(65, 15), (50, 30)]); s.assertTrue(all(g[0] > 60 for g in got if g[3] == 'table'))
        s.assertEqual(seats.pack(got[:1])['tiles']['0_0'][2], -2)
    def test_packs_by_tile(s):
        f = seats.pack([(-1.5, 2.25, None, 'bench', 370, 'public', None), (3, 4, 1.5, 'table', 90, 'cafe', [7, 15] * 3)])
        s.assertEqual(f, {'hours': [[7, 15] * 3], 'tiles': {'-1_0': [99850, 225, -1, 0, 10, 0, -1], '0_0': [300, 400, 150, 2, 90, 1, 0]}})


if __name__ == '__main__': unittest.main()
