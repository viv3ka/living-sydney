"""rest (tools/bake/rest.py) lays places for people at rest in parks and writes s tiles. Needs numpy, shapely and scipy, so it
runs with the bake's Python (.geo/venv/bin/python -m unittest discover -s tools/bake/tests) and is skipped by a Python without
them."""
import os, sys, math, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np, shapely
    from shapely import STRtree
    import scipy  # noqa: F401
    import rest as R
    from compare_city import decode
    import codec
except ImportError:
    R = None


@unittest.skipIf(R is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class T(unittest.TestCase):
    def test_volume_byte_round_trips_within_five_per_cent(s):
        for n in (0.0, 1.0, 7.0, 130.0, 52000.0):
            got = R.vpeople(R.vcode(n)); s.assertLessEqual(abs(got - n), max(0.5, 0.026 * n))
        s.assertEqual(R.vcode(1e12), 255)

    def test_hash_is_31_bits_and_stable(s):
        h = R.h31('w123456'); s.assertLess(h, 2 ** 31); s.assertEqual(h, R.h31('w123456')); s.assertNotEqual(h, R.h31('r123456'))

    def test_sun_hour_keeps_daylight_terms(s):
        sun = (5.7, 20.1)
        s.assertAlmostEqual(R.sun_hour(5.7, sun), 6.5); s.assertAlmostEqual(R.sun_hour(20.1, sun), 18.5)
        s.assertAlmostEqual(R.sun_hour((5.7 + 20.1) / 2, sun), 12.5)

    def test_sun_times_melbourne_midsummer(s):
        a, b = R.sun_times(-37.814, 144.963, 355, 11)   # 21 December: about 5:55 am and 8:44 pm
        s.assertAlmostEqual(a, 5.9, delta=0.15); s.assertAlmostEqual(b, 20.73, delta=0.15)

    def test_smooth_keeps_the_sum(s):
        v = np.zeros(96); v[40] = 4.0; w = R.smooth(v); s.assertAlmostEqual(float(w.sum()), 4.0, places=6); s.assertGreater(w[41], 0)

    def test_one_each_folds_a_park_inside_a_larger(s):
        big = ('w1', 'Big', shapely.box(0, 0, 100, 100)); inner = ('w2', 'Inner', shapely.box(10, 10, 30, 30))
        half = ('w3', 'Half', shapely.box(90, 0, 130, 40)); tiny = ('w4', None, shapely.box(500, 500, 510, 510))
        got = {p[0]: p[2] for p in R.one_each([inner, big, half, tiny])}
        s.assertEqual(set(got), {'w1', 'w3'})
        s.assertAlmostEqual(got['w3'].area, 30 * 40)    # the larger's part cut out

    def test_kernel_falls_with_distance_and_stops_at_its_reach(s):
        K = R.kernel(100, 200, 2.0, 1000); c = K.shape[0] // 2
        s.assertEqual(K[c, c], 1.0); s.assertGreater(K[c, c + 1], K[c, c + 5]); s.assertGreater(K[c, 0], 0.0); s.assertEqual(K[0, 0], 0.0)

    def test_catchments_share_every_resident(s):
        grid = {'cell': 100, 'x0': 0, 'n0': 0, 'w': 30, 'h': 20}
        parks = [('w1', 'A', shapely.box(200, 200, 600, 600)), ('w2', 'B', shapely.box(2000, 1200, 2400, 1600))]
        trip, M = R.raster(parks, grid); Rr = np.zeros((20, 30)); Rr[3, 3] = 1000; Rr[15, 25] = 500
        K = R.kernel(100, 150, 2.0, 5000); C = R.catchments(trip, Rr, M, K, 2)
        s.assertAlmostEqual(float(C.sum()), 1500, delta=1.5)
        s.assertGreater(C[0], 700)                       # the park beside the thousand takes most of them

    def place_env(s, park, off=(), water=None, trees=None):
        from scipy.spatial import cKDTree
        P = np.array(trees) if trees else np.zeros((0, 2))
        return {'off': STRtree(list(off)) if off else None, 'links': None, 'paths': None, 'lit': None,
                'trees': cKDTree(P) if len(P) else None, 'crowns': np.full(len(P), 4.0), 'seats': None, 'play': None,
                'water': water, 'slope': lambda x, n: np.zeros(len(x))}

    def test_places_stay_apart_inside_the_park_and_off_what_no_one_sits_on(s):
        park = shapely.box(0, 0, 200, 100); pond = shapely.box(80, 30, 120, 70); bed = shapely.box(0, 0, 40, 40)
        env = s.place_env(park, off=[bed.buffer(1.0)], water=pond); env['off'] = STRtree([bed.buffer(1.0), pond.buffer(1.0)])
        got = R.place(park.difference(pond), 60, np.random.default_rng(3), env)
        s.assertEqual(len(got), 60)
        P = np.array([(x, n) for x, n, *_ in got])
        d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]) + np.eye(len(P)) * 1e9
        s.assertGreaterEqual(float(d.min()), R.GAP - 1e-9)
        s.assertFalse(any(bed.buffer(1.0).contains(shapely.Point(x, n)) or pond.contains(shapely.Point(x, n)) for x, n in P))
        for x, n, hd, size, fl in got:
            s.assertIn(size, (1, 2, 3, 4)); s.assertEqual(fl & 1 and size < 2, False)
            if fl & 8:   # facing the water: the heading points at the pond
                e = pond.exterior.interpolate(pond.exterior.project(shapely.Point(x, n)))
                s.assertLess(abs(math.remainder(hd - math.atan2(e.y - n, e.x - x), 2 * math.pi)), 1e-6)

    def test_a_child_plays_in_the_park_and_crosses_no_road_or_water(s):
        park = shapely.box(0, 0, 60, 60); road = shapely.box(-5, 30, 65, 36); pond = shapely.box(40, 0, 60, 12)
        P = np.array([[20.0, 26.0], [30.0, 50.0], [8.0, 8.0], [50.0, 40.0]])
        got = R.play_ways(park.difference(road), P, STRtree([road, pond]), np.random.default_rng(1))
        s.assertEqual(got.dtype, np.uint8); s.assertTrue((got <= R.WAYS).all())
        for (x, n), w in zip(P, got):
            if not w: continue
            th = 2 * math.pi * (int(w) - 1) / R.WAYS; e = (x + R.PLAY[1] * math.cos(th), n + R.PLAY[1] * math.sin(th))
            line = shapely.LineString([(x, n), e])
            s.assertFalse(line.intersects(road) or line.intersects(pond))
            s.assertTrue(park.contains(shapely.Point(x + R.PLAY[0] * math.cos(th), n + R.PLAY[0] * math.sin(th))) and park.contains(shapely.Point(e)))
        s.assertTrue(got[0] > 0)                          # 4 m south of the road there is room to the south
        tight = R.play_ways(shapely.box(0, 0, 6, 6), np.array([[3.0, 3.0]]), None, np.random.default_rng(1))
        s.assertEqual(int(tight[0]), 0)                   # a park too small to play 10 m off: nowhere

    def test_an_s_tile_round_trips_through_the_codec(s):
        q = np.array([[16, 320, -16, 8192], [-7990, 0, 7990, -32768]], '<i2'); k = np.array([[2 | (5 << 3), 12, 0, 1], [4, 255, 1, 6]], 'u1')
        z = np.array([[R.vcode(9000), R.vcode(20), 1, 1, 0x34, 0x12, 7, 0], [0, 0, 1, 1 | (1 << 2), 1, 0, 0, 1]], 'u1'); u = np.array([R.h31('w1'), R.h31('r2')], '<u4')
        with tempfile.TemporaryDirectory() as d:
            codec.write(f'{d}/0_0.bin', {'names': ['A', None]}, {'q': q, 'k': k, 'z': z, 'u': u})
            with open(f'{d}/0_0.bin.gz', 'rb') as f: head, sec = decode(f.read())
        s.assertEqual(head['names'], ['A', None])
        for a, b in (('q', q), ('k', k), ('z', z), ('u', u)): np.testing.assert_array_equal(sec[a].reshape(b.shape), b)


if __name__ == '__main__': unittest.main()
