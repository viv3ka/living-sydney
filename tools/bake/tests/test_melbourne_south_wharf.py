"""The barque Polly Woodside and the buildings round her dock (tools/bake/cities/melbourne_polly_woodside.py, melbourne_south_wharf.py,
melbourne_convention_centre.py, melbourne_exhibition_centre.py): closed, wound outward, where the survey puts them, and light enough to draw.
Needs the bake's Python, with CITY=melbourne, and is skipped by one without its libraries:
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_south_wharf.py'"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, scipy, shapely
    if os.environ.get('CITY') != 'melbourne': raise ImportError   # the map's frame is the city's
    import lod
    from geo import inv
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    import cities.melbourne_polly_woodside as PW
    from cities.melbourne_south_wharf import shed_four, shed_two, sheds_five_to_nine, quay
    from cities.melbourne_convention_centre import convention_centre, pan_pacific
    from cities.melbourne_exhibition_centre import exhibition_centre
except ImportError:
    lod = None


def solids(v, f):
    """The faces of each separate solid in a mesh."""
    n = len(v); lab = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)[1][f[:, 0]]
    o = np.argsort(lab, kind='stable'); return np.split(f[o], np.nonzero(np.diff(lab[o]))[0] + 1)


@unittest.skipIf(lod is None, 'needs the bake\'s Python, and Melbourne')
class T(unittest.TestCase):
    @classmethod
    def setUpClass(k):
        # each with its highest point (m AHD), its middle, how far from there it reaches (m), and the most triangles it may have
        k.all = [(PW.polly_woodside(), 39.3, 144.95337, -37.82469, 56, 36000), (shed_four(), 9.2, 144.95327, -37.82422, 46, 2500), (shed_two(), 8.6, 144.95356, -37.82441, 36, 2500),
                 (sheds_five_to_nine(), 12.6, 144.95072, -37.82414, 118, 5500), (quay(), 3.6, 144.95348, -37.82469, 54, 1200), (convention_centre(), 32.2, 144.9521, -37.82521, 168, 9000),
                 (pan_pacific(), 87.2, 144.95078, -37.82483, 45, 14000), (exhibition_centre(), 35.9, 144.954, -37.82537, 278, 14000)]

    def test_every_solid_is_closed_and_wound_outward(s):
        for ps, *_ in s.all:
            for p in ps:
                for f in solids(p[2], p[3]):
                    e = [tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])]; s.assertEqual(len(set(e)), len(e), p[0]); e = set(e); s.assertTrue(all((b, a) in e for a, b in e), p[0])
                    t = p[2][f] - p[2][f[0, 0]]; s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), -1e-6, p[0])

    def test_stand_where_and_as_high_as_the_survey_has_them(s):
        for ps, top, lon, lat, reach, _ in s.all:
            v = np.concatenate([p[2] for p in ps]); s.assertAlmostEqual(v[:, 2].max(), top, delta=.3, msg=ps[0][0])
            lo, la = inv(v[:, 0], v[:, 1]); s.assertLess(np.hypot((lo - lon) * 87900, (la - lat) * 111000).max(), reach, ps[0][0])

    def test_stay_light_enough_and_lighter_with_distance(s):
        for ps, *_, most in s.all:
            near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
            s.assertLess(near, most, ps[0][0]); s.assertLess(mid, 9000); s.assertLess(far, 3500); s.assertLess(far, mid)

    def test_the_hull_has_her_registered_breadth_and_length(s):
        a = np.linspace(-34, 33, 400); s.assertAlmostEqual(2 * max(PW.half(x, float(PW.RAIL(x))) for x in a), 9.19, delta=.15)
        s.assertAlmostEqual(float(PW.FORE(PW.WATER) - PW.AFT(PW.WATER)), 58.6, delta=.6)          # 192.2 ft between perpendiculars


    def test_the_boardwalks_lie_on_the_quay_and_the_gangways_climb_to_her_rail(s):
        import cities.melbourne as M
        p = np.zeros((3, 2)); g = np.array([1.2, 1.9, 2.4]); S = PW.Ship(*PW.PLACE); at = lambda b: (S.O + S.A * 1.3 + S.B * b)[:2]
        for w in M.QUAY_WALKS: s.assertEqual(M.deck_level(w, 7, p, g + 5, g).round(2).tolist(), [1.5, 2.02, 2.52])
        z = M.deck_level(next(iter(M.HAND_DRAWN)), 7, np.array([at(-13.3), at(4.5), at(13.3)]), None, None); s.assertEqual(z.round(2).tolist(), [2.75, 5.45, 2.75])


if __name__ == '__main__': unittest.main()
