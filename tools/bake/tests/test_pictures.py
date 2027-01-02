"""The pictures hand-built landmarks wear (tools/bake/pictures.py): what the app reads is what the models ask for. Needs the bake's Python, with CITY=melbourne.
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_pictures.py'"""
import json, os, sys, unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools/bake'))
try:
    import pictures, numpy as np
    from PIL import Image
    from cities import melbourne_chinatown_gates as CG, melbourne_cohen_place as CP, melbourne_little_bourke as LB, melbourne_chinese_museum as CM, melbourne_princess as PR, melbourne_comedy as CO
    from cities.painted import LAMPLIT
except ImportError: pictures = None


@unittest.skipIf(pictures is None or os.environ.get('CITY') != 'melbourne', 'needs the bake\'s Python and CITY=melbourne')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.rows = json.load(open(os.path.join(ROOT, 'web/src/engine/pictures.json')))['melbourne']; k.sheet, k.fresh = pictures.build('melbourne')

    def test_the_rows_are_the_models(s): s.assertEqual(s.rows, json.loads(json.dumps(s.fresh)))

    def test_the_sheet_is_the_drawing(s):
        a = np.asarray(Image.open(os.path.join(ROOT, 'web/static/pictures/melbourne.webp')).convert('RGB'), 'f4'); s.assertEqual(a.shape, s.sheet.shape)
        s.assertEqual(a.shape, (2 * pictures.SHEET[1], pictures.SHEET[0], 3)); s.assertLess(np.abs(a - s.sheet).mean(), 6)

    def test_every_piece_lies_on_its_picture(s):
        for ps in (*(CG.gate(*g) for g in CG.GATES), CP.cohen_place(), LB.little_bourke(), CM.chinese_museum(), PR.princess_theatre(), CO.comedy()):
            for p in ps:
                if p[5] != LAMPLIT or p[6][0] != 1 or p[6][2] != 255: continue
                x, n, y, w, h, *_, rep, rel, fold = s.rows[p[6][1]]; r = np.hypot(p[2][:, 0] - x, p[2][:, 1] - n); s.assertLess(r.max(), (fold + w if fold else w / 2 * 1.42) + .3)          # to the corner of a square thing that wears it on every side
                if not rep: s.assertGreater(p[2][:, 2].min(), y - .05); s.assertLess(p[2][:, 2].max(), y + h + .05)


if __name__ == '__main__': unittest.main()
