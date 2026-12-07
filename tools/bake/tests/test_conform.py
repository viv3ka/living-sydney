"""conform (tools/bake/conform.py) lays meshes in the drawn ground's planes. Needs numpy, so it runs with the bake's Python
(.geo/venv/bin/python -m unittest discover -s tools/bake/tests) and is skipped by a Python without it."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import numpy as np
    import conform as cf
except ImportError:
    cf = None

CELL, OX, ON, Q = 31.25, 1000.0, -2000.0, 16.0


def cross(T): return (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])


@unittest.skipIf(cf is None, 'needs numpy (the bake\'s Python)')
class T(unittest.TestCase):
    def setUp(s):
        rng = np.random.default_rng(7)
        s.G = np.round(rng.uniform(0, 40, (12, 12)) * Q) / Q   # rough ground, so every crease shows
        s.zf = lambda x, n: cf.tri(s.G, CELL, OX, ON, x, n)
        # three ribbons' worth of long thin triangles and a few big ones, across many cells, in painter's order by material
        m = 60; s.V = np.zeros((3 * m, 4)); s.A = np.zeros((3 * m, 4), 'u1')
        p = rng.uniform([OX + 5, ON + 5], [OX + 300, ON + 300], (3 * m, 2)); s.V[:, :2] = p; s.V[:, 3] = rng.uniform(0, 4000, 3 * m)
        s.A[:, 0] = np.repeat(np.arange(m), 3); s.A[:, 1] = rng.integers(0, 256, 3 * m); s.A[:, 2] = 40; s.A[:, 3] = 5
        s.I = np.arange(3 * m)

    def run_(s, **kw): return cf.conform(s.V, s.A, s.I, CELL, OX, ON, s.zf, Q, **kw)

    def test_pieces_lie_in_one_ground_triangle(s):
        V, A, I = s.run_(); T = V[I.reshape(-1, 3)]
        u = (T[..., 0] - OX) / CELL; w = (T[..., 1] - ON) / CELL; tol = 0.5 / Q / CELL   # corners are rounded to 1/16 m
        for g in (u, w, u + w):
            k = np.floor(g.mean(1))
            s.assertTrue(((g >= k[:, None] - tol) & (g <= k[:, None] + 1 + tol)).all())

    def test_corners_on_the_ground_never_under_it(s):
        V, A, I = s.run_(); d = V[:, 2] - s.zf(V[:, 0], V[:, 1])
        s.assertTrue((d >= -1e-9).all()); s.assertTrue((d < 1 / Q + 1e-9).all())
        V, A, I = s.run_(up=False); d = V[:, 2] - s.zf(V[:, 0], V[:, 1])
        s.assertTrue((np.abs(d) <= 0.5 / Q + 1e-9).all())

    def test_inside_each_piece_the_ground_is_its_plane(s):
        # between its corners a piece is flat; the ground there is the same plane, give or take the rounding
        V, A, I = s.run_(); T = V[I.reshape(-1, 3)]; c = T[:, :, :3].mean(1)
        s.assertLess(np.abs(c[:, 2] - s.zf(c[:, 0], c[:, 1])).max(), 1 / Q + 0.05)

    def test_area_winding_and_order_kept(s):
        V, A, I = s.run_(); T = V[I.reshape(-1, 3)]; T0 = s.V[s.I.reshape(-1, 3)]
        a0 = cross(T0); a = cross(T)
        mat = A[I.reshape(-1, 3)[:, 0], 0]
        s.assertTrue((np.diff(mat.astype(int)) >= 0).all())                    # painter's order
        for k in range(len(T0)):
            sel = mat == k
            s.assertTrue((np.sign(a[sel]) == np.sign(a0[k])).all())             # winding
            s.assertAlmostEqual(a[sel].sum() / a0[k], 1, delta=0.02)            # nothing lost or doubled

    def test_along_and_across_interpolated(s):
        V, A, I = s.run_(); J = I.reshape(-1, 3); mat = A[J[:, 0], 0]
        for k in (0, 17, 59):
            t = s.V[3 * k:3 * k + 3]; M = np.column_stack([t[:, :2], np.ones(3)])
            ca = np.linalg.solve(M, t[:, 3]); cx = np.linalg.solve(M, s.A[3 * k:3 * k + 3, 1].astype(float))
            v = np.unique(J[mat == k]); P = np.column_stack([V[v, :2], np.ones(len(v))])
            s.assertLess(np.abs(P @ ca - V[v, 3]).max(), 1.0 + np.abs(ca[:2]).sum() / Q)
            s.assertLess(np.abs(P @ cx - A[v, 1]).max(), 1.0 + np.abs(cx[:2]).sum() / Q)

    def test_small_triangle_inside_one_cell_kept_whole(s):
        V = np.array([[OX + 3, ON + 3, 0, 0], [OX + 9, ON + 3, 0, 8], [OX + 3, ON + 9, 0, 16]], float); A = np.zeros((3, 4), 'u1')
        V2, A2, I2 = cf.conform(V, A, np.arange(3), CELL, OX, ON, s.zf, Q)
        s.assertEqual(len(I2), 3); s.assertEqual(len(V2), 3)

    def test_ground_full_cell_unchanged(s):
        # drape's own cell, corners on the nodes: its two triangles come back as they were
        x0, n0 = OX + 2 * CELL, ON + 3 * CELL
        V = np.array([[x0 + CELL, n0, 0, 0], [x0 + CELL, n0 + CELL, 0, 0], [x0, n0 + CELL, 0, 0], [x0, n0, 0, 0]], float)
        V[:, 2] = s.zf(V[:, 0], V[:, 1]); A = np.zeros((4, 4), 'u1')
        V2, A2, I2 = cf.conform(V, A, [0, 1, 2, 0, 2, 3], CELL, OX, ON, s.zf, Q, up=False)
        s.assertEqual(len(I2), 6); s.assertEqual(len(V2), 4)
        s.assertTrue(np.allclose(np.sort(V2[:, 2]), np.sort(V[:, 2])))

    def test_split_line_meets_every_line(s):
        c = np.array([[OX + 3, ON + 3], [OX + 200, ON + 90], [OX + 20, ON + 150]])
        d = cf.split_line(c, CELL, OX, ON); u, w = (d[:, 0] - OX) / CELL, (d[:, 1] - ON) / CELL
        for g in (u, w, u + w):   # no piece crosses a line between its corners
            s.assertTrue((np.abs(np.floor(g[1:] - 1e-9) - np.floor(g[:-1] + 1e-9)) <= 1).all())
            s.assertTrue(((np.floor(g[1:] + 1e-9) == np.floor(g[:-1] + 1e-9)) | (np.abs(g[1:] - np.round(g[1:])) < 1e-9) | (np.abs(g[:-1] - np.round(g[:-1])) < 1e-9)).all())
        s.assertTrue(np.allclose(d[0], c[0]) and np.allclose(d[-1], c[-1]))


    def test_ribbon_quads_cut_whole(s):
        # a straight ribbon 8 m wide, 150 m long, made as bake.ribbon makes it: left and right corners in turn
        N = 6; x = OX + 10 + np.linspace(0, 150, N); n = ON + 40 + 0.3 * (x - OX); off = np.array([-0.3, 1]) / np.hypot(0.3, 1) * 4
        V = np.zeros((2 * N, 4)); V[0::2, :2] = np.column_stack([x, n]) + off; V[1::2, :2] = np.column_stack([x, n]) - off
        V[0::2, 3] = V[1::2, 3] = np.linspace(0, 600, N); A = np.zeros((2 * N, 4), 'u1'); A[1::2, 1] = 255; A[:, 0] = 3
        i = np.arange(N - 1) * 2; I = np.column_stack([i + 1, i + 3, i, i, i + 3, i + 2]).reshape(-1)
        G, c, r = cf._quads(V, A, I.reshape(-1, 3))
        s.assertEqual(len(G), N - 1); s.assertTrue((c == 4).all())
        V2, A2, I2 = cf.conform(V, A, I, CELL, OX, ON, s.zf, Q); T = V2[I2.reshape(-1, 3)]
        s.assertAlmostEqual(np.abs(cross(T)).sum() / 2, 150 * 8 * np.hypot(1, 0.3) / 1, delta=5)
        s.assertTrue((np.sign(cross(T)) == np.sign(cross(V[I.reshape(-1, 3)])[0])).all())
        # along runs 4 per metre down the ribbon, across 0 on the left to 255 on the right, wherever the corners fell
        d = np.column_stack([V2[:, 0] - x[0], V2[:, 1] - n[0]]) @ (np.array([1, 0.3]) / np.hypot(1, 0.3))
        s.assertLess(np.abs(V2[:, 3] - d * 600 / (150 * np.hypot(1, 0.3))).max(), 1.5)
        t = np.column_stack([V2[:, 0] - x[0], V2[:, 1] - n[0]]) @ (off / 4)
        s.assertLess(np.abs(A2[:, 1] - (4 - t) / 8 * 255).max(), 2)


if __name__ == '__main__': unittest.main()
