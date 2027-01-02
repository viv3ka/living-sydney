"""Melbourne's hand-built classical landmarks (tools/bake/cities/melbourne_shrine.py, melbourne_government_house.py,
melbourne_parliament.py, melbourne_exhibition.py) and the neighbours round them (melbourne_museum.py,
melbourne_cathedral.py, melbourne_spring_street.py), Flinders Street Station, the State Library, St Paul's Cathedral and
Federation Square, the Arts Centre, Forum Melbourne, the Regent Theatre and Her Majesty's: closed,
wound outward, where the council's survey puts them, and light enough to draw. Needs the bake's Python, with CITY=melbourne,
and is skipped by one without its libraries:
  CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_landmarks.py'"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    import mapbox_earcut, numpy as np, scipy, shapely
    if os.environ.get('CITY') != 'melbourne': raise ImportError   # the map's frame is the city's
    import lod
    from geo import inv
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from cities.melbourne_com import HAND_BUILT
    from cities.melbourne_shrine import shrine
    from cities.melbourne_government_house import government_house
    from cities.melbourne_parliament import parliament_house
    from cities.melbourne_exhibition import exhibition_building
    from cities.melbourne_museum import melbourne_museum
    from cities.melbourne_cathedral import cathedral
    from cities.melbourne_spring_street import hotel_windsor, old_treasury
    from cities.melbourne_princess import princess_theatre
    from cities.melbourne_station import flinders_street_station
    from cities.melbourne_library import state_library
    from cities.melbourne_st_pauls import st_pauls
    from cities.melbourne_federation_square import federation_square
    import cities.melbourne_federation_wharf as W
    import cities.melbourne_arts_centre as AC
    import cities.melbourne_forum as FM
    import cities.melbourne_regent as RG
    import cities.melbourne_her_majestys as HM
    import cities.melbourne_chinatown_gates as CG
    import cities.melbourne_cohen_place as CP
    import cities.melbourne_little_bourke as LB
    import cities.melbourne_chinese_museum as CM
    import cities.melbourne_comedy as CO
    import cities.melbourne_athenaeum as AT
    import cities.melbourne_capitol as CA
    import cities.melbourne_palais as PL
    import cities.melbourne_acdc_lane as AL
    import cities.melbourne_epiphany as EP
    import cities.melbourne_kmt_past as KP
    import cities.melbourne_trinity as TC
    import cities.melbourne_flinders as FS
    from cities.melbourne_corners import CORNERS
    import cities.melbourne_ngv as NG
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
        k.shrine, k.house, k.parliament, k.exhibition = shrine(), government_house(), parliament_house(), exhibition_building()
        k.museum, k.cathedral, k.princess, k.windsor, k.treasury = melbourne_museum(), cathedral(), princess_theatre(), hotel_windsor(), old_treasury(); k.station, k.library = flinders_street_station(), state_library()
        k.pauls, k.square, k.wharf = st_pauls(), federation_square(), W.federation_wharf(); k.arts, k.hall, k.forum = AC.arts_centre(), AC.hamer_hall(), FM.forum(); k.ngv = NG.ngv(); k.regent = RG.regent(); k.majesty = HM.her_majestys(); k.gates = [CG.gate(*g) for g in CG.GATES]; k.arch, k.sun = CP.archway(), CP.statue(); k.street = [LB.num_pon_soon(), LB.sum_kum_lee(), LB.gospel_hall(), LB.kuo_min_tang()]; k.museum2, k.tianjin = CM.museum(), CM.tianjin_gardens(); k.stages = [CO.comedy(), AT.athenaeum(), CA.capitol()]; k.palais = PL.palais(); k.lane = AL.acdc_lane(); k.mission = EP.epiphany(); k.kmt = [f() for *_, f, _ in KP.PAST]

    def test_every_solid_is_closed_and_wound_outward(s):
        for p in s.shrine + s.house + s.parliament + s.exhibition + s.museum + s.cathedral + s.princess + s.windsor + s.treasury + s.station + s.library + s.pauls + s.square + s.wharf + s.arts + s.hall + s.forum + s.ngv + s.regent + s.majesty + s.arch + s.sun + s.museum2 + s.tianjin + s.palais + s.lane + s.mission + sum(s.kmt, []) + sum(s.gates + s.street + s.stages, []):
            for f in solids(p[2], p[3]):
                e = {tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])}; s.assertTrue(all((b, a) in e for a, b in e), p[0])
                t = p[2][f] - p[2][f[0, 0]]; s.assertGreater(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(), -1e-6, p[0])

    def test_stand_where_and_as_high_as_the_survey_has_them(s):
        # the finial's tip is the survey's highest point; the others' flagstaffs rise above it
        for ps, top, lon, lat, reach in ((s.shrine, 60.5, 144.97345, -37.83054, 52), (s.house, 87.0, 144.97715, -37.8277, 90),
                                          (s.parliament, 67.5, 144.97375, -37.81113, 75), (s.exhibition, 110.3, 144.9715, -37.80472, 92),
                                          (s.museum, 80.7, 144.97173, -37.80328, 157), (s.cathedral, 147.0, 144.97642, -37.81009, 115), (s.princess, 65.65, 144.97232, -37.81073, 40),
                                          (s.windsor, 74.5, 144.97293, -37.81201, 55), (s.treasury, 52.45, 144.97439, -37.81319, 36), (s.station, 60.0, 144.9659, -37.81822, 185), (s.library, 67.7, 144.96549, -37.80972, 109),
                                          (s.pauls, 104.0, 144.96762, -37.81679, 60), (s.square, 38.8, 144.96920, -37.81785, 275), (s.wharf, 18.5, 144.96905, -37.81855, 130),
                                          (s.arts, 171.5, *AC.SPIRE, 54), (s.hall, 27.95, *AC.HALL, 60), (s.forum, FM.TIP, FM.LON, FM.LAT, 40), (s.ngv, 31.6, NG.LON, NG.LAT, 115), (s.regent, 56.8, RG.LON, RG.LAT, 64), (s.majesty, 47.05, HM.LON, HM.LAT, 50), (s.arch, 31.4, *CP.ORIGIN, 8), *((g, top, *inv(*LB._at(at[0], at[1])), 27) for g, top, at in zip(s.street, (27.5, 38.9, 26.55, 32.75), (LB.NPS, LB.SKL, LB.HALL, LB.KMT))), (s.stages[0], 48.5, CO.LON, CO.LAT, 32), (s.stages[1], 45.0, AT.LON, AT.LAT, 36), (s.stages[2], 59.3, CA.LON, CA.LAT, 64), (s.palais, 39.65, PL.LON, PL.LAT, 62), (s.lane, 31.15, *AL.AT, 26), (s.mission, 33.05, EP.LON, EP.LAT, 20), (s.museum2, 37.5, *CM.M_AT, 17), (s.tianjin, 38.6, *CM.T_AT, 32), (s.sun, 24.11, *inv(*CP._at(*CP.STATUE[:2])), 1), *((g, z + 10.72, *inv(*CG._at(u, v)), 5) for g, (_, u, v, z, _) in zip(s.gates, CG.GATES))):
            v = np.concatenate([p[2] for p in ps]); s.assertAlmostEqual(v[:, 2].max(), top, delta=.3)
            lo, la = inv(v[:, 0], v[:, 1]); s.assertLess(np.hypot((lo - lon) * 87900, (la - lat) * 111000).max(), reach)

    def test_stay_light_enough_and_lighter_with_distance(s):
        for ps, most in ((s.shrine, 25000), (s.house, 75000), (s.parliament, 75000), (s.exhibition, 88000), (s.museum, 18000), (s.cathedral, 36000), (s.princess, 124000), (s.windsor, 54000), (s.treasury, 21000), (s.station, 84000), (s.library, 58000), (s.pauls, 60000), (s.square, 94000), (s.wharf, 26000), (s.arts, 98000), (s.hall, 9000), (s.forum, 70000), (s.ngv, 32000), (s.regent, 88000), (s.majesty, 84000), (s.arch, 66000), (s.sun, 2500), *((g, 20000) for g in s.street), (s.palais, 54000), (s.lane, 15000), (s.mission, 24000), *((g, 12000) for g in s.kmt), (s.museum2, 26000), (s.tianjin, 18000), *((g, 31000) for g in s.stages), *((g, 16000) for g in s.gates)):
            near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
            s.assertLess(near, most); s.assertLess(mid, 44000 if ps is s.square else max(near / 3, 14000))   # the museum is few and large pieces: light already, so little falls away; the square is ten big buildings, on a deck 370 m long, clad in triangles of 3 m2, which show at that distance
            s.assertLess(far, mid / 2)

    def test_the_wharf_lies_under_princes_walk(s):
        g = lambda t, d: float(W.low(t, d)); s.assertAlmostEqual(g(60, 15), W.QUAY); s.assertAlmostEqual(g(-8.1, 1.5), 10.0, delta=.1); s.assertAlmostEqual(g(1.2, 1.5), 4.1, delta=.2)
        s.assertEqual(len(W.ARCHES), 19); s.assertEqual(len(W.PIERS), 10); s.assertLess(W.lower().intersection(W.upper()).area, .5)      # nothing is cut out from under the walk
        for t, d in ((20, 3), (60, 3), (100, 3)):
            b, a = W.ba(t, d); u, v = W.ba(t, -3); s.assertGreater(float(W.S._read(W.S._floors()['bank'], u, v)) - g(t, d), 3)

    def test_the_spires_shaft_is_lit_to_its_top_and_the_skirt_is_not(s):
        lit = [m for m in s.arts if m[5] == AC.BEAM]; s.assertEqual(len(lit), 1); z = lit[0][2][:, 2]; s.assertGreater(z.min(), 38); s.assertGreater(z.max(), 161)

    def test_hamer_halls_drum_is_washed_brightest_at_its_foot(s):
        lit = sorted((m for m in s.hall if m[5] == AC.WASH), key=lambda m: m[2][:, 2].min()); s.assertEqual(len(lit), 4); s.assertEqual([m[2][:, 2].max() for m in lit[:-1]], [m[2][:, 2].min() for m in lit[1:]])
        s.assertEqual([sum(m[6]) for m in lit], sorted((sum(m[6]) for m in lit), reverse=True)); s.assertAlmostEqual(lit[-1][2][:, 2].max(), 25.4)

    def test_the_arts_centres_skirt_hangs_as_surveyed(s):
        # levels read from the council's point cloud, metres east and north of the shaft; and nothing of the building comes through the lattice
        q = np.concatenate([surf(i / 40, np.linspace(0, 1, 41)) for surf, _, _ in AC.panels() for i in range(41)]); q = np.vstack([q, q * [-1, -1, 1]])
        for b, a, z in ((2.7, 11.0, 44.6), (6.1, 24.7, 34.0), (2.0, 29.8, 30.9), (17.5, 32.0, 29.8), (-14.5, 13.0, 33.0), (24.6, 13.7, 29.7), (18.0, -4.1, 32.0)):
            d = np.hypot(q[:, 0] - b, q[:, 1] - a); s.assertAlmostEqual(float(np.median(q[np.argsort(d)[:4], 2])), z, delta=1.6, msg=(b, a))
        F = AC.Frame(*AC.SPIRE, 0); p = AC.Paint(); AC.theatres(p, F, q); v = np.concatenate([m.arrays()[0] for m in p.m.values()]) - F.O; v = v[(v[:, 2] > 20) & (np.hypot(v[:, 0], v[:, 1]) > 9)]
        d = np.hypot(v[:, None, 0] - q[None, ::3, 0], v[:, None, 1] - q[None, ::3, 1]); i = d.argmin(1); near = d.min(1) < 1; s.assertLess((v[near, 2] - q[::3][i[near], 2]).max(), .3)

    def test_replace_the_councils_own_blocks(s): s.assertEqual(HAND_BUILT, {'813445', '805120', '818546', '812895', '816860', '902054', '802412', '802411', '901486', '808165', '808166',
                                                                                '801997', '809046', '811750', '818568', '804817', '805833', '819362', '806667', '805928', '805929', '816359', '812338', '816815', '814434', '809180', '818825', '810427', '813491', '806370',
                                                                                '805462', '805463', '805464', '805465', '805466', '809643', '808421', '805197', '815363', '805367', '800083', '806524', '815227', '801905', '810762', '813140', '818733', '813591', '800611', '806385', '815638'} | TC.COLLEGE | FS.ROW | CORNERS | {'802766'})


if __name__ == '__main__': unittest.main()
