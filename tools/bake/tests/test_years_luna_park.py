"""Luna Park's gate through its faces (tools/years/sydney_luna_park.py): in every spell the lots that stand are exactly that state's model, Martin Sharp's face stands
from 1973 and his painting on its back until 1982, and each stage the slider names is a year of change. The picture the back wears is the one the app reads.
  CITY=sydney .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_years_luna_park.py'"""
import json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'years'), os.path.join(ROOT, 'tools', 'bake')]
HERE = os.environ.get('CITY', 'sydney') == 'sydney'
if HERE:
    try:
        import numpy as np, trinity_college as T, pictures
        import importlib.util; q = importlib.util.spec_from_file_location('luna_years', os.path.join(ROOT, 'tools/years/sydney_luna_park.py')); Y = importlib.util.module_from_spec(q); q.loader.exec_module(Y)
        from cities.sydney_luna_park_past import PAST, SINCE
    except ImportError: HERE = False


def same(t, p):
    o = np.lexsort((t[..., 2], t[..., 1], t[..., 0]), axis=1); return np.unique(np.column_stack([np.take_along_axis(t, o[..., None], 1).reshape(len(t), 9), p]), axis=0)


@unittest.skipUnless(HERE, "needs the bake's Python and CITY=sydney")
class Years(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.S = Y.states(); k.paints = {}; k.lots = T.building('luna_park', None, k.paints, k.S); k.names = list(k.paints)
    def up(s, y): return [q for q in s.lots if q[3] <= y and (not q[4] or q[4] > y)]
    def test_every_state_stands_whole(s):
        for y0, _, models in s.S:
            got = same(*(np.concatenate(q) for q in zip(*[(np.round(v[f] * 1000).astype('i8'), np.full(len(f), p)) for v, f, p, *_ in s.up(y0)]))); s.assertTrue(np.array_equal(got, same(*T.triangles(models, None, s.paints))), y0)
    def test_sharps_years(s):
        wears = lambda y: any(s.names[q[2]][1] == 1 and s.names[q[2]][3] == 255 for q in s.up(y)); s.assertEqual([y for y in range(1935, 2028) if wears(y)], list(range(1973, 1982)))
        top = lambda y: max(q[0][:, 2].max() for q in s.up(y)) - 3.8; s.assertGreater(top(1975), 26); s.assertLess(top(1980), 20); s.assertGreater(top(1996), 26); s.assertEqual(s.up(1990), [])
    def test_each_stage_is_a_year_of_change(s):
        site = next(q for q in json.load(open(f'{ROOT}/shared/history/sydney.json', encoding='utf-8'))['sites'] if q['name'] == 'Luna Park'); years = {y for p in PAST for y in p[:2]} | {SINCE}
        s.assertEqual([y for y, *_ in site['stages'] if y not in years], [])
    def test_the_picture_is_the_one_the_app_reads(s):
        rows = json.load(open(f'{ROOT}/web/src/engine/pictures.json'))['sydney']; sheet, fresh = pictures.build('sydney'); s.assertEqual(rows, json.loads(json.dumps(fresh))); x, n, y, w, h = rows[0][:5]
        for v, f, p, *_ in s.lots:
            if s.names[p][1] == 1 and s.names[p][3] == 255: s.assertLess(np.hypot(v[:, 0] - x, v[:, 1] - n).max(), w / 2 + .2); s.assertGreater(v[:, 2].min(), y - .05); s.assertLess(v[:, 2].max(), y + h + .05)


if __name__ == '__main__': unittest.main()
