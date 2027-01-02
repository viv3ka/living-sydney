"""The cutting under Federation Square (tools/years/melbourne_square.py): nothing shows through the hole the map leaves in the ground. Run with the
bake's Python, from the root of a checkout that holds a baked Melbourne:

  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_years_square.py'"""
import os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'years'), os.path.join(ROOT, 'tools', 'bake')]
HERE = os.environ.get('CITY') == 'melbourne' and os.path.exists(f'{ROOT}/web/public/melbourne/city/height.bin.gz')
if HERE:
    import numpy as np
    import melbourne_square as M


@unittest.skipUnless(HERE, 'set CITY=melbourne, with a baked Melbourne')
class Square(unittest.TestCase):
    def test_the_hole_is_closed(s):
        for level in M.LEVELS:
            T = np.concatenate([v[f] for v, f, _, a, z, _ in M.pieces(level) if a == M.OPENED and z == M.DECKED]) - M.F.O; T = np.stack([T @ M.F.B, T @ M.F.A, T[..., 2]], -1)
            def top(b, a):
                p = T[..., :2] - [b, a]; c = [p[:, i, 0] * p[:, (i + 1) % 3, 1] - p[:, i, 1] * p[:, (i + 1) % 3, 0] for i in range(3)]; d = sum(c); on = (abs(d) > 1e-6) & np.all([q * np.sign(d) >= -1e-7 for q in c], axis=0); return (sum(T[on, (i + 2) % 3, 2] * c[i][on] for i in range(3)) / d[on]).max(initial=-99)
            for b0, b1, a0, a1 in M.PIT['boxes']:
                for b in np.linspace(b0 + .013, b1 - .013, 41):
                    for a in np.linspace(a0 + .013, a1 - .013, 15): s.assertGreaterEqual(top(b, a), M.FLOOR - .01, (level, b, a))
            for _, p, q in M.EDGES:                      # along the hole's edge the coping stands on the ground, by no more than a step
                for t in np.linspace(.01, .99, 60): b, a = np.array(p) * (1 - t) + np.array(q) * t; h = top(b, a) - M.ground(b, a); s.assertTrue(0 < h < .5, (level, b, a, h))
    def test_open_until_the_deck(s): s.assertEqual((M.PIT['from'], M.PIT['to']), (1859, 1999)); s.assertLessEqual(len(M.PIT['boxes']), 2)
    def test_every_solid_is_closed_and_wound_outward(s):
        for v, f, paint, y0, *_ in M.pieces():
            if y0 == M.SQUARE: continue              # the square has its own test
            key = np.unique(np.round(v * 64).astype('i8'), axis=0, return_inverse=True)[1].ravel()[f]; e = np.concatenate([key[:, [0, 1]], key[:, [1, 2]], key[:, [2, 0]]]); there, n = np.unique(e, axis=0, return_counts=True); back = {tuple(q): k for q, k in zip(there.tolist(), n.tolist())}
            s.assertTrue(all(back.get((b, a)) == k for (a, b), k in zip(there.tolist(), n.tolist())), (y0, paint)); t = v[f] - v.mean(0); s.assertGreater(float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()), 0, (y0, paint))
    def test_each_stage_is_a_year_of_change(s):
        import json
        site = next(q for q in json.load(open(f'{ROOT}/shared/history/melbourne.json', encoding='utf-8'))['sites'] if q['name'] == 'Federation Square'); years = {y for *_, a, z, _ in M.pieces('mid') for y in (a, z)}
        s.assertEqual([y for y, *_ in site['stages'] if y not in years], [1865, 1980])      # what happened then left nothing to see
