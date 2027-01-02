"""Central Melbourne's corner buildings (cities/melbourne_corners.py): closed, where and as high as the survey has them, and light enough.
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_corners.py'"""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    if os.environ.get('CITY') != 'melbourne': raise ImportError   # the map's frame is the city's
    import lod
    from geo import inv
    from test_melbourne_landmarks import solids
    from cities.melbourne_com import HAND_BUILT
    from cities.melbourne_corners import CORNERS, corners
    from cities.melbourne_manchester_unity import manchester_unity
    from cities.melbourne_gpo import former_gpo
    from cities.melbourne_gaol import old_melbourne_gaol, CELLS, E0
    from cities.melbourne_customs_house import immigration_museum
    from cities.melbourne_town_hall import town_hall
    from cities.melbourne_century import century_building
    from cities.melbourne_nicholas import nicholas_building
    from cities.melbourne_tandg import tandg_building
    from cities.melbourne_bank_australasia import bank_of_australasia
    from cities.melbourne_national_mutual import national_mutual
    from cities.melbourne_mail_exchange import mail_exchange
    from cities.melbourne_mitchell_house import mitchell_house
    from cities.melbourne_argus import argus_building
    from cities.painted import LIT
except ImportError:
    lod = None


@unittest.skipIf(lod is None, 'needs the bake\'s Python, and Melbourne')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k):
        # (the model, its top in m AHD, its middle, its reach from there in metres, the most triangles it may have)
        k.all = [(manchester_unity(), 83.7, 144.96613, -37.8153, 33, 120000), (former_gpo(), 72.3, 144.9633, -37.81361, 62, 150000),
                 (old_melbourne_gaol(), 51.2, 144.96513, -37.8078, 76, 40000),
                 (immigration_museum(), 30.0, 144.96041, -37.81915, 46, 70000),
                 (town_hall(), 58.9, 144.96687, -37.81499, 53, 110000),
                 (century_building(), 66.5, 144.96582, -37.81471, 27, 30000),
                 (nicholas_building(), 57.4, 144.96671, -37.81673, 33, 75000), (tandg_building(), 99.5, 144.96879, -37.81543, 75, 120000),
                 (bank_of_australasia(), 57.6, 144.96115, -37.81674, 31, 45000), (national_mutual(), 55.0, 144.96143, -37.8173, 32, 75000),
                 (mail_exchange(), 46.6, 144.95358, -37.81666, 47, 45000), (mitchell_house(), 45.5, 144.96178, -37.81213, 35, 20000), (argus_building(), 61.6, 144.96085, -37.8100, 48, 40000)]

    def test_every_solid_is_closed_and_wound_outward(s):
        for ps, *_ in s.all:
            for p in ps:
                for f in solids(p[2], p[3]):
                    e = {tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])}; s.assertTrue(all((b, a) in e for a, b in e), p[0])
                    t = p[2][f] - p[2][f[0, 0]]; s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), -1e-6, p[0])

    def test_stand_where_and_as_high_as_the_survey_has_them(s):
        for ps, top, lon, lat, reach, _ in s.all:
            v = np.concatenate([p[2] for p in ps]); s.assertAlmostEqual(v[:, 2].max(), top, delta=.3)
            lo, la = inv(v[:, 0], v[:, 1]); s.assertLess(np.hypot((lo - lon) * 87900, (la - lat) * 111000).max(), reach)

    def test_stay_light_enough_and_lighter_with_distance(s):
        for ps, *_, most in s.all:
            near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
            s.assertLess(near, most); s.assertLess(mid, max(near / 3, 14000)); s.assertLess(far, mid / 2)

    def test_the_post_offices_clocks_have_their_lit_dials_in_blue_rings(s):
        lit = [p for p in s.all[1][0] if p[5] == LIT]; s.assertEqual(len(lit), 1); v, f = lit[0][2], lit[0][3]; t = v[f]; s.assertGreater(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).max() / 2, .2)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum() / 2; s.assertGreater(area, 4 * 2 * 5.5)          # four dials 2.8 m across, front and back

    def test_the_gaols_cells_stand_evenly_within_its_wall(s):
        s.assertEqual(len(CELLS), 17); s.assertAlmostEqual(float(np.diff(CELLS).std()), 0); s.assertLess(CELLS[-1] + .5, E0 - .8)

    def test_replace_the_councils_own_blocks(s):
        s.assertLessEqual(CORNERS, HAND_BUILT); s.assertEqual({p[0] for p in corners()}, {p[0] for ps, *_ in s.all for p in ps})


if __name__ == '__main__': unittest.main()
