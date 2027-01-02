"""plan.py's rule for repeated pieces: stairs, louvres and bars stay alike and evenly spaced once the bake has rounded them. Needs
numpy, shapely and mapbox_earcut, so it runs with the bake's Python and is skipped without them."""
import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, shapely
    from cities.plan import GRID, Plan, band, courses, flight, rail
    from cities.painted import Mesh
except ImportError:
    Plan = None


@unittest.skipIf(Plan is None, 'needs the bake\'s Python')
class T(unittest.TestCase):
    def test_points_come_back_from_the_tile_to_the_grid(s):
        import fine
        v = np.random.default_rng(1).uniform(-700, 700, (5000, 3)); h = np.linspace(-5, 330, 5000); p = fine.pack(v, h); q, k = fine.unpack(p); s.assertEqual(p.dtype, np.int16)
        s.assertLess(np.abs(q - v).max(), GRID / 2 + 1e-9); s.assertLess(np.abs(k - h).max(), .5 + 1e-9); s.assertLess(np.abs(p[:, :3] / 16 - v).max(), .04)          # and what reads only sixteenths is close

    def test_a_rounded_things_facing_comes_back(s):
        import fine
        n = np.random.default_rng(2).normal(size=(4000, 3)); n /= np.linalg.norm(n, axis=1, keepdims=True); v = np.random.default_rng(3).uniform(-400, 400, (4000, 3)); h = np.linspace(0, 31, 4000)
        q, k, c, m = fine.unpack_round(*fine.pack_round(v, h, (243, 198, 7), n)); s.assertGreater((m * n).sum(1).min(), np.cos(np.radians(1.9))); s.assertLess(np.abs(q - v).max(), GRID / 2 + 1e-9); s.assertLess(np.abs(k - h).max(), .5 + 1e-9); s.assertLess(np.abs(c - (243, 198, 7)).max(), 9)
    def test_a_ball_is_smooth_and_a_box_keeps_its_edges(s):
        import fine
        t, p = np.meshgrid(np.linspace(0, 2 * np.pi, 17)[:-1], np.linspace(0, np.pi, 9)); v = np.column_stack([(np.sin(p) * np.cos(t)).ravel(), (np.sin(p) * np.sin(t)).ravel(), np.cos(p).ravel()]); i = np.arange(8 * 16); j = i // 16 * 16 + (i + 1) % 16
        f = np.concatenate([np.column_stack([i, i + 16, j + 16]), np.column_stack([i, j + 16, j])]); q = v[f]; f = f[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-9]; u, _, n = fine.facing(v, f); s.assertGreater((u * n).sum(1).min(), .985)
        b = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], 'f8'); g = np.array([[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]]); u, _, n = fine.facing(b, g); s.assertEqual(len(u), 24); s.assertTrue(np.allclose(np.abs(n).max(1), 1))

    def test_an_arc_is_one_strip(s):
        g = band([(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 13)], .07); s.assertEqual(g.geom_type, 'Polygon'); s.assertFalse(g.interiors); s.assertEqual(len(g.exterior.coords) - 1, 26)

    def test_a_flight_is_even_however_its_building_is_turned(s):
        for turn in (0, 6.2, 31, 45, 77.7, 123.4, 260):
            S = Plan(151.21258, -33.86896, turn, 3.21); m = Mesh(); step = S.evenly(m, (1.03, 2.47, .11, .43, 0, .07), (0, .29, .17), 12); v = m.arrays()[0].reshape(12, 8, 3)
            r = np.round(v * 64) / 64; s.assertTrue(np.allclose(r, v, atol=1e-6), turn)              # the bake's rounding changes nothing
            s.assertTrue(np.allclose(v - v[:, :1], (v - v[:, :1])[:1], atol=1e-6), turn)              # every tread is the same tread
            d = np.diff(v[:, 0], axis=0); a = np.abs(d.sum(0)[:2]).argmax(); s.assertLess(np.ptp(d[:, 2]), 1e-6); s.assertLess(np.ptp(d[:, a]), 1e-6)      # the same rise and going
            line = v[0, 0] + np.outer(np.arange(12), [*(S.U * step[0] + S.V * step[1]), step[2]]); s.assertLess(np.abs(v[:, 0] - line).max(), 1 / 128 + 1e-6)

    def test_a_solid_flight_has_flat_sides(s):
        for turn in range(0, 360, 7):
            for going, most in ((.3, 2), (.45, 1.5), (.7, 1)):
                S = Plan(151.21258, -33.86896, turn + .2, 3.21); m = Mesh(); step = S.flight(m, (2.03, 1.1), (1.4, 0), (0, going), -3, .9, .1875, 5); v, f = m.arrays()[:2]; v = np.asarray(v); f = np.asarray(f).reshape(-1, 3)
                s.assertTrue(np.allclose(np.round(v * 64) / 64, v, atol=1e-6))
                for half in (v[:len(v) // 2], v[len(v) // 2:]): d = half[:, :2] - half[0, :2]; far = d[np.abs(d).sum(1).argmax()]; s.assertLess(np.abs(d[:, 0] * far[1] - d[:, 1] * far[0]).max(), 1e-6)      # one vertical plane
                e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s.assertEqual({tuple(x) for x in e}, {(b, a) for a, b in e})                    # closed
                c = v[f]; s.assertGreater(np.einsum('ij,ij->i', c[:, 0] - v[0], np.cross(c[:, 1] - v[0], c[:, 2] - v[0])).sum(), 0)              # and facing out
                s.assertLess(abs(np.degrees(np.arctan2(step[0], step[1]))), most, (turn, going)); s.assertAlmostEqual(v[:, 2].max(), round((3.21 + .9) * 64) / 64)

    def test_a_flight_in_a_turned_frame_lands_flat(s):
        t = math.radians(23.7); R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); to = lambda q: np.asarray(q) @ R.T + (331.22, -87.41)
        m = Mesh(); step, rise = flight(m, (4.1, 7.), (0, 14), (-.2533, 0), 18, 25.06, .1907, 15, landing=1, to=to); v = np.asarray(m.arrays()[0], 'f8'); d = to(v[:, :2])
        s.assertTrue(np.allclose(np.round(d * 64) / 64, d, atol=1e-6)); s.assertLess(np.linalg.norm(step - (-.2533, 0)), .02); s.assertAlmostEqual(rise * 64 % 1, 0)
        for half in (d[:len(d) // 2], d[len(d) // 2:]): h = half - half[0]; far = h[np.abs(h).sum(1).argmax()]; s.assertLess(np.abs(h[:, 0] * far[1] - h[:, 1] * far[0]).max(), 1e-6)

    def test_a_rail_has_no_gaps(s):
        P = [(5 * math.cos(t), 5 * math.sin(t), 2.) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
        for closed in (True, False):
            m = Mesh(); rail(m, P if closed else P[:-1], (0, 0, 1), .9, .3, closed); v = np.asarray(m.arrays()[0], 'f8').reshape(-1, 2, 4, 3); s.assertEqual(len(v), 12 if closed else 10)
            s.assertEqual(sum(np.allclose(v[k, 1], v[(k + 1) % len(v), 0]) for k in range(len(v))), 12 if closed else 9); s.assertTrue(np.allclose(np.ptp(v[..., 2]), .9))
            f = np.asarray(m.arrays()[1]).reshape(-1, 3); q = v.reshape(-1, 3)[f] - np.repeat(v.reshape(-1, 8, 3).mean(1), 12, 0)[:, None]; s.assertGreater(np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).min(), 0)

    def test_a_thin_piece_does_not_vanish(s):
        S = Plan(151.2, -33.87, 6.2, 0); m = Mesh(); S.evenly(m, (0, .02, 0, .02, 0, .01), (0, .3, 0), 3); v = m.arrays()[0]; s.assertGreater(min(np.ptp(v[:8], axis=0)), .015)

    def test_courses_are_even(s):
        z = courses(33.41, 35.5, .26); s.assertEqual(set(np.diff(z)), {.265625}); s.assertTrue(np.allclose(z * 64 % 1, 0)); s.assertLess(z[-1], 35.5); s.assertGreaterEqual(z[-1] + .27, 35.5)


if __name__ == '__main__': unittest.main()
