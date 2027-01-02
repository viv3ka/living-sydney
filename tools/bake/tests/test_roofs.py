"""roofs.py: what a roof without walls stands on, how high it is, and where its posts go. Needs numpy and shapely (the bake's
Python)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np, shapely
    from shapely.geometry import LineString, Polygon, box
    import roofs
except ImportError:
    np = None

if np is not None:
    FLAT = lambda x, n: np.full(np.shape(x), 4.0)
    LINE = lambda y, x0=-100, x1=100: LineString([(x0, y), (x1, y)])
    def track(y, z=None, layer=1): return (LINE(y), *((None, None) if z is None else (np.array([0., 200.]), np.array([z, z], float))), 3.6, layer)
    def deck(y, z, w, layer=1, path=False): return (LINE(y), np.array([0., 200.]), np.array([z, z], float), w, layer, path)
    PLATFORM = box(-60, -4, 60, 4); ROOF = box(-50, -3.5, 50, 3.5)   # an island platform between tracks at 6 m each side, and its roof


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Level(unittest.TestCase):
    def test_a_roof_on_open_ground_stands_on_it(s):
        l = roofs.Levels(FLAT).of(box(0, 0, 10, 8), 1); s.assertEqual((l.base, l.high, l.low), (4, 4, 4)); s.assertAlmostEqual(l.top(3.5, 80), 7.5)

    def test_a_platforms_roof_is_over_the_deck_its_tracks_are_on(s):
        L = roofs.Levels(FLAT, [track(6, 11), track(-6, 11)], platforms=[PLATFORM])
        for ly in (1, None): l = L.of(ROOF, ly); s.assertTrue(l.platform); s.assertAlmostEqual(l.base, 11); s.assertAlmostEqual(l.top(4.9, 700), 15.9)
        s.assertTrue(np.allclose(l.at([(0, 0), (40, 3)]), 11))   # its posts too

    def test_a_deck_that_climbs_is_cleared_at_its_highest(s):
        up = (LINE(6), np.array([0., 100., 200.]), np.array([4., 10.4, 4.]), 3.6, 1); l = roofs.Levels(FLAT, [up], platforms=[PLATFORM]).of(ROOF, 1)
        s.assertGreater(l.high, 9.5); s.assertGreaterEqual(l.top(4.9, 700) - roofs.thick(700), l.high + roofs.HEAD - 1e-6); s.assertLess(l.at([(-50, 0)])[0], 8)

    def test_a_platform_at_the_ground_beside_a_viaduct_stays_there(s):
        L = roofs.Levels(FLAT, [track(5.5), track(-9, 11)], platforms=[PLATFORM]); s.assertAlmostEqual(L.of(ROOF, 1).base, 4)

    def test_a_shelter_beside_a_railway_bridge_is_no_platforms_roof(s):
        s.assertAlmostEqual(roofs.Levels(FLAT, [track(6, 11)]).of(box(0, 0, 4, 2), 1).base, 4)

    def test_what_the_map_puts_under_a_viaduct_stays_under_it(s):   # a station's concourse, layer 1, under tracks on layer 2
        l = roofs.Levels(FLAT, [track(0, 11, layer=2)], platforms=[PLATFORM]).of(ROOF, 1); s.assertAlmostEqual(l.base, 4); s.assertLess(l.top(9, 700), 11)

    def test_a_ramps_low_end_is_not_over_a_roof(s):
        l = roofs.Levels(FLAT, decks=[deck(0, 5, 8, layer=2)]).of(ROOF, 1); s.assertIsNone(l.ceiling); s.assertAlmostEqual(l.top(4.9, 700), 8.9)

    def test_a_footbridges_own_roof_is_over_the_footbridge(s):
        L = roofs.Levels(FLAT, decks=[deck(0, 10, 3, path=True)])
        for ly in (1, None): s.assertAlmostEqual(L.of(box(-30, -2, 30, 2), ly).base, 10)

    def test_a_footbridge_on_its_layer_crossing_a_platforms_roof_does_not_raise_it(s):
        over = (LineString([(0, -50), (0, 50)]), np.array([0., 100.]), np.array([10., 10.]), 3, 1, True)
        s.assertAlmostEqual(roofs.Levels(FLAT, decks=[over], platforms=[PLATFORM]).of(ROOF, 1).high, 4)
        l = roofs.Levels(FLAT, decks=[over], platforms=[PLATFORM]).of(ROOF, 2); s.assertAlmostEqual(l.base, 4)   # a layer up, it stands on the ground
        s.assertGreaterEqual(l.top(4.9, 700) - roofs.thick(700), 10 + roofs.HEAD - 1e-6)                          # and clears the bridge

    def test_a_road_over_an_unlayered_roof_is_over_it(s):
        l = roofs.Levels(FLAT, decks=[deck(0, 12, 20)]).of(box(-10, -5, 10, 5), None); s.assertAlmostEqual(l.base, 4); s.assertAlmostEqual(l.ceiling, 10.8)

    def test_a_grandstands_roof_is_over_the_stand(s):
        L = roofs.Levels(FLAT, buildings=[box(0, 0, 80, 30)], tops=lambda i: 13.0)
        l = L.of(box(0, 0, 80, 32), 1); s.assertTrue(l.building); s.assertAlmostEqual(l.top(6, 2560), 16.5)
        s.assertFalse(L.of(box(70, 0, 170, 30), 1).building)   # one that only laps over a building is not on it


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Height(unittest.TestCase):
    def test_a_guess_grows_with_the_roof(s):
        h = [roofs.height(a) for a in (15, 60, 200, 900, 5000)]; s.assertEqual(h, sorted(h)); s.assertEqual((h[0], h[-1]), (2.8, 6.0))

    def test_a_stated_height_is_from_the_ground_unless_there_is_no_room_under_it(s):
        l = roofs.Level(None, 11, 11, 4); s.assertAlmostEqual(l.top(12, 900, True), 16)   # 12 m over the street, 5 over the deck
        s.assertAlmostEqual(l.top(5, 900, True), 16)                                      # 5 m can only be over the deck

    def test_a_roof_on_a_slope_clears_the_high_side(s):
        l = roofs.Levels(lambda x, n: np.asarray(x) / 10.).of(box(0, 0, 100, 20), None); s.assertGreaterEqual(l.top(6, 2000) - roofs.thick(2000), 10 + roofs.HEAD - 1e-6)


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Posts(unittest.TestCase):
    def test_a_shelter_has_four_and_a_large_roof_no_more_than_36(s):
        s.assertEqual(len(roofs.posts(box(0, 0, 6, 3))), 4); q = roofs.posts(box(0, 0, 200, 200)); s.assertLessEqual(len(q), 36); s.assertGreater(len(q), 20)

    def test_they_stand_inside_whatever_the_shape(s):
        for p in (ROOF, Polygon([(0, 0), (40, 0), (40, 8), (8, 8), (8, 40), (0, 40)]), Polygon([(0, 0), (12, 0), (0, 12)])):
            q = roofs.posts(p); s.assertGreaterEqual(len(q), 2); s.assertTrue(shapely.contains_xy(p, q).all())

    def test_rows_on_a_track_move_in_off_it(s):
        q = roofs.posts(ROOF, lambda q, lanes: np.abs(q[:, 1]) > 2.5); s.assertGreaterEqual(len(q), 10); s.assertTrue((np.abs(q[:, 1]) <= 2.5).all())

    def test_a_canopy_all_over_lanes_stands_on_them_rather_than_on_nothing(s):
        s.assertGreater(len(roofs.posts(ROOF, lambda q, lanes: np.full(len(q), lanes))), 10); s.assertEqual(len(roofs.posts(ROOF, lambda q, lanes: np.ones(len(q), bool))), 0)

    def test_a_shaft_runs_from_what_it_stands_on_to_the_roof(s):
        V, F = roofs.shafts(np.array([[0., 0.], [5., 5.]]), np.array([4., 11.]), 15., .4); s.assertEqual((V.shape, len(F), F.max()), ((16, 3), 48, 15))
        s.assertEqual((V[:8, 2].min(), V[8:, 2].min(), V[:, 2].max()), (4, 11, 15)); s.assertAlmostEqual(np.ptp(V[:8, 0]), .4)


@unittest.skipIf(np is None, 'needs numpy and shapely')
class Names(unittest.TestCase):
    def test_tags_come_from_the_same_outline(s):
        t = roofs.tags_of(np.array([box(0, 0, 10, 10), box(50, 0, 60, 10)], dtype=object), [(box(0, 0, 10, 10.5), {'layer': '2'}), (box(48, 0, 70, 30), {'layer': '3'})])
        s.assertEqual(t, [{'layer': '2'}, {}]); s.assertEqual([roofs.layer(x) for x in (*t, {'layer': 'x'})], [2, None, None])

    def test_a_click_names_it(s):
        s.assertEqual([roofs.called(*a) for a in (('BP', {'amenity': 'fuel'}, False), (None, {'amenity': 'fuel'}, False), ('', {}, True), (None, {}, False), (None, {'shelter_type': 'public_transport'}, False))],
                      ['BP', 'Petrol station canopy', 'Platform roof', 'Roof', 'Stop shelter'])

    def test_its_tint_is_no_paints(s):
        """Both were 19 once, on two branches, and every station roof came out as clear glass."""
        import re
        from cities import painted
        b = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake.py'), encoding='utf-8').read(); t = int(re.search(r'^OPEN_ROOF = (\d+)', b, re.M)[1])
        s.assertNotIn(t, (painted.PAINT, painted.LIT, painted.DARK, painted.GLASS, painted.CLEAR, painted.BEAM, painted.WASH, painted.ROUGH, painted.LAMPLIT, painted.DRESSED, painted.BRICK, painted.ROCKBRICK, painted.LONGBRICK, painted.ENGLISHBRICK, painted.GARDENBRICK, painted.SPLITBLOCK, painted.MIXEDBRICK, painted.FAIENCE, painted.ASHLAR, painted.FACETED, painted.DENTILS, painted.SEAMED, painted.FLUTED, painted.BLUESTONE, painted.CHANNELLED, painted.DENTILS250, painted.SAWNSTONE)); s.assertFalse(10 <= t <= 14)

    def test_the_app_knows_every_paint(s):
        """A paint past the last the app allows for loses its fine points, its outline and its place on the slider, each in a file of its own; and two paints of one number are one paint."""
        import re
        from cities import painted
        every = (painted.PAINT, painted.LIT, painted.DARK, painted.GLASS, painted.CLEAR, painted.BEAM, painted.WASH, *painted.SURFACE); s.assertEqual(sorted(every), list(range(15, max(every) + 1)))
        web = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'web', 'src')
        for f, how, n in (('engine/buildings.ts', r'vA\.w<(\d+)\.5[){&]', 4), ('engine/focus.ts', r'A\.w<(\d+)\.5;', 1), ('engine/lots.ts', r'(?:tint|t) <= (\d+)', 2), ('engine/tall.ts', r'a\[i \+ 3\] > (\d+)', 1), ('ui/app.ts', r'a\[2\] >= 15 && a\[2\] <= (\d+)', 1)):
            with open(os.path.join(web, f), encoding='utf-8') as t: got = [int(q) for q in re.findall(how, t.read()) if int(q) > 27]
            s.assertEqual(got, [max(every)] * n, f)


if __name__ == '__main__':
    unittest.main()
