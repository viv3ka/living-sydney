"""The ground corrected to a survey (survey_ground.py): right at the survey, untouched far from it, and never down a pit only the laser model saw."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from unittest import mock
try:
    import numpy as np
    import survey_ground as SG
    from geo import GX0
except ImportError:
    SG = None


@unittest.skipIf(SG is None, "needs the bake's Python")
class Surface(unittest.TestCase):
    def setUp(self):
        self.old = np.full((400, 400), 20., 'f4'); self.x0, self.n0 = GX0 + 2000, SG.N_END - 2000
        g = np.arange(-297, 300, 6.); X, N = np.meshgrid(self.x0 + g, self.n0 + g); self.P = np.column_stack([X.ravel(), N.ravel(), np.full(X.size, 20.6)])

    def made(self, P, laser=lambda x, n: np.full(len(x), np.nan)):
        with mock.patch.object(SG, 'sample', lambda files, x, n: laser(x, n)): w, old, base = SG.model(self.P, self.old, tempfile.gettempdir())
        g = self.old.copy(); g[w[0]:w[1], w[2]:w[3]] = SG.surface(SG.ground(P, w, base), w, old, base); return g

    def at(self, g, dx, dn=0): return g[int((SG.N_END - self.n0 - dn) / 10), int((self.x0 + dx - GX0) / 10)]

    def test_takes_the_surveys_height_and_fades_out_past_it(self):
        g = self.made(self.P); self.assertAlmostEqual(self.at(g, 0), 20.6, 2); self.assertAlmostEqual(self.at(g, 400), 20.6, 1)
        self.assertTrue(20.05 < self.at(g, 660) < 20.55); self.assertAlmostEqual(self.at(g, 1000), 20, 3); self.assertEqual(g[0, 0], 20)

    def test_carries_the_correction_across_a_gap(self):
        r = np.hypot(self.P[:, 0] - self.x0, self.P[:, 1] - self.n0); self.assertAlmostEqual(self.at(self.made(self.P[r > 60]), 0), 20.6, 1)

    def test_a_pit_in_the_laser_model_alone_is_not_dug(self):
        r = np.hypot(self.P[:, 0] - self.x0, self.P[:, 1] - self.n0); pit = lambda x, n: np.where(np.hypot(x - self.x0, n - self.n0) < 30, -33., 20.)
        self.assertGreater(self.made(self.P[r > 45], pit).min(), 19.5)

    def test_a_false_hollow_in_the_laser_model_does_not_cost_the_survey_its_spots(self):
        hollow = lambda x, n: np.where(np.hypot(x - self.x0, n - self.n0) < 120, 16., 20.); self.assertAlmostEqual(self.at(self.made(self.P, hollow), 0), 20.6, 1)


if __name__ == '__main__': unittest.main()
