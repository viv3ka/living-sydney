"""The Chinese Nationalist Party's building through the years (tools/years/melbourne_kmt.py). Run with the bake's Python, from the root of the checkout:

  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_years_kmt.py'"""
import json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'years'), os.path.join(ROOT, 'tools', 'bake')]
HERE = os.environ.get('CITY') == 'melbourne'
if HERE:
    import numpy as np
    import trinity_college as T, melbourne_kmt as M
    from test_years_trinity import same


@unittest.skipUnless(HERE, 'set CITY=melbourne')
class Years(unittest.TestCase):
    def test_every_state_stands_whole(s):
        paints = {}; S = M.states(); lots = T.building('kmt', None, paints, S)
        for y0, y1, models in S:
            up = [(np.round(v[f] * 1000).astype('i8'), np.full(len(f), p)) for v, f, p, a, z, _ in lots if a <= y0 and (not z or z > y0)]
            got, want = same(*(np.concatenate(q) for q in zip(*up))), same(*T.triangles(models, None, paints)); s.assertTrue(np.array_equal(got, want), f'{y0}: {len(got)} triangles for {len(want)}')
        s.assertTrue(all(a[1] == b[0] for a, b in zip(S, S[1:])))
    def test_each_stage_is_a_year_of_change(s):
        years = {y for q in M.PAST for y in q[:2]}; text = open(f'{ROOT}/shared/history/melbourne.json', encoding='utf-8'); site = next(q for q in json.load(text)['sites'] if q['name'] == 'Chinese Nationalist Party'); text.close()
        s.assertEqual([y for y, *_ in site['stages']], sorted(years))
    def test_what_griffin_built_and_still_stands_is_shared(s):
        o, n = ({t.tobytes() for t in np.sort(T.triangles(m, None, {})[0].reshape(-1, 9), 1)} for m in (M.states()[1][2], M.states()[2][2])); s.assertGreater(len(o & n), .35 * len(n))


if __name__ == '__main__': unittest.main()
