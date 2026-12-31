"""Finer ground along railways (tools/bake/cuttings.py). Needs numpy and shapely, so it runs with the bake's Python."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np, shapely
    import cuttings, conform as cf
    OK = True
except ImportError: OK = False
CELL, Q = 31.25, 16.0


@unittest.skipUnless(OK, 'needs the bake\'s Python')
class Cuttings(unittest.TestCase):
    def setUp(s):
        """A street at 12 m with a cutting 24 m wide and 6 m deep along x = 250."""
        s.G = np.full((17, 17), 12.0); s.at = lambda x, n: np.where(np.abs(np.asarray(x) - 250) < 12, 6.0, 12.0)
        s.rail = shapely.LineString([(250, 40), (250, 460)]); s.F = cuttings.find(s.G, CELL, 0, 0, [s.rail], s.at)
        s.h = lambda x, n: cuttings.height(s.G, s.F, CELL, 0, 0, x, n)

    def test_floor_and_street(s):
        n = np.linspace(100, 400, 40)
        np.testing.assert_allclose(s.h(np.full(40, 250.0), n), 6); np.testing.assert_allclose(s.h(np.full(40, 290.0), n), 12)

    def test_no_step_at_the_fine_cells_edge(s):
        j, i = np.nonzero(s.F.idx >= 0); e = 1e-6
        for a, b in zip(i, j):
            t = np.linspace(.01, .99, 60) * CELL
            for x, n, dx, dn in ((a * CELL, b * CELL + t, e, 0), ((a + 1) * CELL, b * CELL + t, e, 0), (a * CELL + t, b * CELL, 0, e), (a * CELL + t, (b + 1) * CELL, 0, e)):
                x, n = np.broadcast_arrays(x, n); np.testing.assert_allclose(s.h(x - dx, n - dn), s.h(x + dx, n + dn), atol=1e-4)

    def test_flat_ground_is_left(s): s.assertIsNone(cuttings.find(s.G, CELL, 0, 0, [s.rail], lambda x, n: np.full(np.shape(x), 12.4)))

    def test_water_and_missing_ground_are_left(s):
        s.assertIsNone(cuttings.find(s.G, CELL, 0, 0, [s.rail], s.at, lambda *b: True)); s.assertIsNone(cuttings.find(s.G, CELL, 0, 0, [s.rail], lambda x, n: np.full(np.shape(x), np.nan)))

    def test_meshes_lie_on_it(s):
        V = np.array([[200, 100, 0, 0], [300, 100, 0, 0], [300, 108, 0, 0], [200, 108, 0, 0]], float); A = np.tile([1, 128, 8, 0], (4, 1)).astype('u1')
        V2, A2, I2 = cf.conform(V, A, np.array([0, 1, 2, 0, 2, 3]), CELL, 0, 0, s.h, Q, up=False, fine=s.F); T = V2[np.asarray(I2).reshape(-1, 3)]
        ar = ((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])) / 2
        s.assertAlmostEqual(ar.sum(), 800, delta=2); s.assertTrue((ar > 0).all()); c = T.mean(1); s.assertLess(np.abs(c[:, 2] - s.h(c[:, 0], c[:, 1])).max(), .15)

    def test_a_street_is_carried_over_a_short_tunnel(s):
        rails = [(shapely.LineString([(250, 40), (250, 230)]), 'rail', False, False), (shapely.LineString([(250, 230), (250, 260)]), 'rail', False, True), (shapely.LineString([(250, 260), (250, 460)]), 'rail', False, False)]
        lids = cuttings.lids(rails); s.assertEqual(len(lids), 1); street = shapely.LineString([(100, 245), (400, 245)]); A = cuttings.Lids(lids)
        at = lambda x, n: s.at(x, n) + 1.5 * (np.abs(np.asarray(n) - 245) < 8) * (np.abs(np.asarray(x) - 250) >= 12)   # the street is a metre and a half over its banks
        f = cuttings.graded(at, A, [(street, 10.0, 2)], [rails[0][0], rails[2][0]])
        np.testing.assert_allclose(f(np.array([250.0, 250, 250]), np.array([245.0, 200, 300])), [13.5, 6, 6], atol=.05)
        q = cuttings.portals(A, lambda x, n: s.at(x, n)); m = [v for v, k in q if k == 'mouth']; s.assertEqual(len(m), 2)
        s.assertTrue({'wall', 'top'} <= {k for _, k in q}); s.assertEqual(cuttings.portals(A, lambda x, n: s.at(x, n), shapely.box(0, 0, 500, 500)), [])   # none stands or lies on a road
        s.assertEqual({round(v[:, 1].mean() / 5) for v in m}, {round((230 - cuttings.WALL) / 5), round((260 + cuttings.WALL) / 5)})

    def test_no_slot_between_the_street_and_the_wall(s):
        t = shapely.LineString([(250, 223), (250, 257)]); L = cuttings.Lids([t]); road = (shapely.LineString([(150, 240), (350, 240)]), 8, 4)
        F = cuttings.find(s.G, CELL, 0, 0, [s.rail], cuttings.graded(s.at, L, [road], [shapely.LineString([(250, 40), (250, 223)]), shapely.LineString([(250, 257), (250, 460)])]))
        h = lambda x, n: cuttings.height(s.G, F, CELL, 0, 0, x, n); slab = shapely.union_all([shapely.Polygon(p[:, :2]).buffer(.05) for p, k in cuttings.portals(L, h) if k == 'top'])
        n = np.arange(218.0, 262, .5); low = h(np.full(len(n), 250.0), n) < 11.5; s.assertTrue(low.any()); s.assertTrue(shapely.intersects(slab, shapely.points(250.0, n[low])).all())

    def test_earth_is_banked_against_a_tunnel_on_a_hillside(s):
        at = lambda x, n: np.where(np.asarray(x) < 262, 12.0, 4.0) * np.ones(np.shape(n)); t = shapely.LineString([(250, 220), (250, 260)]); L = cuttings.Lids([t])
        f = cuttings.graded(at, L, [(shapely.LineString([(200, 240), (256, 240)]), 8, 4)], []); x = np.array([264., 269, 274]); z = f(x, np.full(3, 240.))
        s.assertTrue((np.diff(z) < 0).all()); s.assertGreater(z[0], 8); s.assertAlmostEqual(float(f(264.0, 300.0)), 4, places=3)   # none past its ends
        s.assertEqual([p for p, k in cuttings.portals(L, f) if k == 'wall' and (p[:, 0] > 258.5).all() and (p[:, 1] > 226).all() and (p[:, 1] < 254).all()], [])

    def test_a_street_runs_level_under_a_railway_bridge(s):
        at = lambda x, n: np.where(np.abs(np.asarray(n) - 250) < 20, 10.0, 5.0) + 0 * np.asarray(x); street = shapely.LineString([(250, 60), (250, 440)]); bridge = shapely.box(200, 232, 300, 268)
        n = np.linspace(100, 400, 60); f = cuttings.graded(at, cuttings.Lids([]), [(street, 10.0, 2)], [], [bridge]); np.testing.assert_allclose(f(np.full(60, 250.0), n), 5, atol=.05)

    def test_a_side_street_does_not_take_the_main_one_down(s):
        at = lambda x, n: 12 - np.clip((np.asarray(n) - 255) * .15, 0, 5) + 0 * np.asarray(x); main = [shapely.LineString(c) for c in ([(60, 250), (250, 250)], [(250, 250), (440, 250)])]; side = shapely.LineString([(250, 250), (250, 440)])
        f = cuttings.graded(at, cuttings.Lids([]), [(g, 8.0, 2) for g in main] + [(side, 12.0, 5)], []); x = np.linspace(100, 400, 80)
        np.testing.assert_allclose(f(x, np.full(80, 250.0)), 12, atol=.1); s.assertLess(float(f(250.0, 320.0)), 8.5)

    def test_a_street_beside_a_cutting_keeps_its_level(s):
        at = lambda x, n: np.interp(np.abs(np.asarray(x) - 250), [7, 15], [6.0, 12.0]) + 0 * np.asarray(n)   # the model blurs the wall between them into the street
        street = shapely.LineString([(262, 60), (262, 440)]); f = cuttings.graded(at, cuttings.Lids([]), [(street, 7.0, 5)], [s.rail]); np.testing.assert_allclose(f(np.full(50, 262.0), np.linspace(100, 400, 50)), 12, atol=.1)

    def test_the_outer_track_on_a_bank_is_level_with_the_next(s):
        at = lambda x, n: np.interp(np.asarray(x), [248, 256], [4.0, 10.0]) + 0 * np.asarray(n)   # the bank's edge, blurred, at x = 252
        a, b = (shapely.LineString([(x, 60), (x, 440)]) for x in (253, 257)); own = shapely.LineString([(253, 440), (253, 480)]).buffer(4, cap_style='flat')   # and the bridge it runs onto is not the track beside it
        f = cuttings.graded(at, cuttings.Lids([]), [], [a, b], [own]); s.assertAlmostEqual(float(f(253.0, 436.0)), 10, delta=.3); np.testing.assert_allclose(f(np.full(50, 253.0), np.linspace(100, 400, 50)), 10, atol=.3)

    def test_a_bank_runs_evenly_beside_the_track(s):
        at = lambda x, n: np.where(np.abs(np.asarray(x) - 250) < 12, 6.0, 12.0) + np.sin(np.asarray(n) / 1.6); f = cuttings.graded(at, cuttings.Lids([]), [], [s.rail]); n = np.linspace(100, 400, 200)
        for x, z in ((240, 6), (265, 12)): np.testing.assert_allclose(f(np.full(200, float(x)), n), z, atol=.35)   # even along it, and its edge no blunter

    def test_a_track_is_laid_to_a_smooth_grade(s):
        at = lambda x, n: 6 + np.where(np.round(np.asarray(n) / 8) % 2 == 0, .6, -.6)
        f = cuttings.graded(at, cuttings.Lids([]), [], [s.rail]); z = f(np.full(80, 250.0), np.linspace(80, 420, 80)); s.assertLess(np.abs(np.diff(z)).max(), .15)

    def test_a_long_tunnel_is_no_lid(s):
        a, b = shapely.LineString([(0, 0), (0, 90)]), shapely.LineString([(0, 90), (0, 180)]); s.assertEqual(cuttings.lids([(a, 'rail', False, True), (b, 'rail', False, True), (shapely.LineString([(9, 0), (9, 300)]), 'rail', False, True)]), [])

    def test_ground_not_surveyed_is_not_the_sea(s):
        """Geoscience Australia's model gives 0 where it has no survey, and names no such value: Belgrave's line fell 230 m to it."""
        try: import rasterio
        except ImportError: s.skipTest('needs rasterio')
        with tempfile.TemporaryDirectory() as d:
            a = np.full((20, 20), 230.0, 'f4'); a[:, 10:] = 0
            with rasterio.open(d + '/fine_0_0.tif', 'w', driver='GTiff', width=20, height=20, count=1, dtype='float32', crs='EPSG:4283', transform=rasterio.transform.from_origin(0, 20, 1, 1)) as g: g.write(a, 1)
            at = cuttings.sampler(cuttings.files(d), lambda x, n: (x, n)); z = at(np.array([4.0, 9.8, 15.0]), np.full(3, 10.0))
        s.assertEqual(z[0], 230); s.assertTrue(np.isnan(z[1:]).all(), 'the edge and the blank are both unknown')

    def test_written_and_read_back(s):
        with tempfile.TemporaryDirectory() as d:
            cuttings.write(d + '/cuts.bin.gz', s.F); F = cuttings.load(d + '/cuts.bin.gz', 17, 17); np.testing.assert_array_equal(F.idx, s.F.idx); np.testing.assert_allclose(F.z, s.F.z)
        s.assertIsNone(cuttings.load('/nowhere/cuts.bin.gz', 17, 17))


if __name__ == '__main__': unittest.main()
