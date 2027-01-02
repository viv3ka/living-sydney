"""Trinity College through the years (tools/years/trinity_college.py): in every spell of every building's history, the lots that stand are exactly that state's
model, and each stage the slider names is a year in which something changes. Run with the bake's Python, from the root of the checkout:

  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_years_trinity.py'        ALL=1 for every building, a minute"""
import json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'years'), os.path.join(ROOT, 'tools', 'bake')]
HERE = os.environ.get('CITY') == 'melbourne'
if HERE:
    try:
        import numpy as np
        import trinity_college as T
    except ImportError: HERE = False


def same(t, p):
    o = np.lexsort((t[..., 2], t[..., 1], t[..., 0]), axis=1); return np.unique(np.column_stack([np.take_along_axis(t, o[..., None], 1).reshape(len(t), 9), p]), axis=0)


@unittest.skipUnless(HERE, 'set CITY=melbourne')
class Years(unittest.TestCase):
    def test_every_state_stands_whole(s):
        for name in T.BUILDINGS if os.environ.get('ALL') else ('lodges', 'jeopardy', 'evan_burge', 'gourlay'):
            paints = {}; lots = T.building(name, None, paints)
            for y0, y1, models in T.states(name):
                up = [(np.round(v[f] * 1000).astype('i8'), np.full(len(f), p)) for v, f, p, a, z, _ in lots if a <= y0 and (not z or z > y0)]
                got, want = same(*(np.concatenate(q) for q in zip(*up))), same(*T.triangles(models, None, paints)); s.assertTrue(np.array_equal(got, want), f'{name} in {y0}: {len(got)} triangles for {len(want)}')
    def test_states_follow_one_another(s):
        for name in T.BUILDINGS:
            past = __import__('importlib').import_module(f'cities.trinity.{name}_past').PAST; s.assertTrue(all(a[1] == b[0] for a, b in zip(past, past[1:])), name)
    def test_each_stage_is_a_year_of_change(s):
        from importlib import import_module
        years = {y for n in T.BUILDINGS for q in import_module(f'cities.trinity.{n}_past').PAST for y in q[:2]} | set(T.SINCE.values())
        site = next(q for q in json.load(open(f'{ROOT}/shared/history/melbourne.json', encoding='utf-8'))['sites'] if q['name'] == 'Trinity College'); s.assertEqual([y for y, *_ in site['stages'] if y not in years], [])
        s.assertEqual(len(site['names']), len(T.BUILDINGS))
