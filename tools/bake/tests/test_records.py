"""Geowiki records (tools/bake/records.py, layered.py): their ids and checks, the store, and laying them on a made-up T as
test_traced.py draws it: a main road east-west, a side street to the north. The cases in tests/fixtures/records/ are the
server's too (tests/records.test.ts), so both name a record alike."""
import copy, json, math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import records as R
try:
    import numpy as np
    from shapely.geometry import LineString, Point
    import junctions as jn, traced, layered as L
except ImportError:
    jn = None

FIX = os.path.join(HERE, '..', '..', '..', 'tests', 'fixtures', 'records')
def fixture(n):
    with open(os.path.join(FIX, n), encoding='utf-8') as f: return json.load(f)
CASES = fixture('cases.json')


class Records(unittest.TestCase):
    def test_canonical_bytes_are_javascripts(s):
        for c in CASES['canonical']: s.assertEqual(R.canonical(c['value']), c['is'])

    def test_ids(s):
        for n, rid in CASES['valid'].items():
            r = fixture(n); s.assertEqual(R.problems(r, 'sydney'), []); s.assertEqual(R.record_id(r), rid)
            # when it was posted, and the id itself, are not part of what it says
            s.assertEqual(R.record_id({**r, 'posted': '2026-12-12T00:00:00Z', 'id': rid}), rid)

    def test_what_is_refused(s):
        for c in CASES['invalid']:
            p = R.problems(c['record'], 'sydney'); s.assertTrue(any(c['because'] in q for q in p), (c['because'], p))

    def test_a_bake_is_its_base_and_its_records_in_order(s):
        c, p = ({**fixture(n), 'id': i} for n, i in CASES['valid'].items())
        s.assertEqual(R.order([p, c]), [c, p])
        s.assertEqual(R.bake_id('66bff25d64', [c, p]), R.bake_id('66bff25d64', R.order([p, c])))
        s.assertNotEqual(R.bake_id('66bff25d64', [c, p]), R.bake_id('66bff25d64', [p]))
        s.assertNotEqual(R.bake_id('66bff25d64', [p]), R.bake_id('0000000000', [p]))

    def test_the_store_keeps_each_record_once(s):
        with tempfile.TemporaryDirectory() as d:
            st = R.Store(d); r = fixture('springwood-proposal.json')
            kept, bad = st.post(r, 'sydney', '2026-12-12T01:00:00Z'); s.assertEqual(bad, [])
            again, _ = st.post(r, 'sydney', '2026-12-12T02:00:00Z'); s.assertEqual(again['posted'], '2026-12-12T01:00:00Z')
            s.assertEqual([x['id'] for x in st.list('sydney')], [kept['id']]); s.assertEqual(st.get('sydney', kept['id'])['title'], r['title'])
            s.assertIsNone(st.get('sydney', '../../etc/pa')); s.assertEqual(st.list('melbourne'), [])
            none, bad = st.post({**r, 'kind': 'wish'}, 'sydney', 'x'); s.assertIsNone(none); s.assertTrue(bad)


FIT = {'name': 'A made-up T', 'node': [0, 0], 'highway': 'primary', 'through': {'toward': 90, 'left': 5.0, 'right': 6.0},
       'sides': [{'name': 'Side St', 'at': 0.0, 'bearing': 0.0, 'width': 8.0, 'radius': {'left': 3.0, 'right': 6.0}}],
       'islands': [{'from': -30.0, 'to': -24.0, 'width': 2.0}]}
ARMS = {'e': {'street': 'Main Rd', 'bearing': 90}, 'w': {'street': 'Main Rd', 'bearing': 270}, 'n': {'street': 'Side St', 'bearing': 0}}


def rec(kind, sets, arms=ARMS, at=(0, 0), rid='r1', **more):
    r = {'id': rid, 'city': 'sydney', 'base': '0123456789', 'kind': kind, 'junction': {'name': 'A made-up T', 'at': list(at), 'arms': arms}, 'set': sets}
    return {**r, **more}


@unittest.skipIf(jn is None, 'needs numpy and shapely (the bake\'s Python)')
class Layered(unittest.TestCase):
    def setUp(s):
        s.roads = [jn.Road(LineString([(-100, 0), (0, 0), (100, 0)]), 14, 2, name='Main Rd'), jn.Road(LineString([(0, 0), (0, 20), (0, 80)]), 9, 5, name='Side St')]
        s.J = jn.build(s.roads); s.j = s.J.list[0]; s.fwd = lambda lon, lat: (lon, lat)
        s.fit = traced.read_fit(copy.deepcopy(FIT), s.fwd)

    def test_names_arms_and_corners_by_the_compass(s):
        f = L.Frame.of_fit(FIT, s.j)
        s.assertEqual((f.A, f.B, f.sides), ('e', 'w', ['n'])); s.assertEqual(f.nbr['n'], ('w', 'e'))
        P = f.params(FIT)
        # stations rise east: the through road's left is the north side, which is the east arm's left and the west arm's right
        s.assertEqual(P, {'e.left': 5.0, 'e.right': 6.0, 'w.right': 5.0, 'w.left': 6.0, 'n.bearing': 0.0, 'n.left': 4.0, 'n.right': 4.0, 'n.at': 0.0,
                          'w-n.radius': 3.0, 'n-e.radius': 6.0, 'w.island1.from': 30.0, 'w.island1.to': 24.0, 'w.island1.width': 2.0, 'w.island1.offset': -0.0})
        s.assertEqual(L.names([336, 156, 189.18]), ['nw', 'se', 's']); s.assertEqual(L.names([0, 10, 180]), ['n', 'n2', 's']); s.assertEqual(L.names([0, 20, 180]), ['n', 'nne', 's'])

    def test_a_fit_comes_back_as_it_went(s):
        f = L.Frame.of_fit(FIT, s.j); doc = f.fit(f.params(FIT), FIT)
        s.assertEqual(doc['through'], FIT['through']); s.assertEqual(doc['islands'], [{**FIT['islands'][0], 'offset': 0.0}])
        s.assertEqual(doc['sides'], FIT['sides'])

    def test_a_proposal_changes_one_corner(s):
        fits, rep = L.layer(s.J, [s.fit], [rec('proposal', {'n-e.radius': 12.0}, arms={'n': ARMS['n'], 'e': ARMS['e']})], s.fwd)
        (e,) = rep; s.assertEqual(e['status'], 'here'); s.assertEqual(e['fit']['sides'][0]['radius'], {'left': 3.0, 'right': 12.0})
        before, after = traced.fitted(s.fit, s.j).surface, traced.fitted(fits[0], s.j).surface
        s.assertGreater(after.area, before.area); s.assertTrue(e['region'].contains(after.symmetric_difference(before)))

    def test_layers_rules_then_corrections_then_proposals(s):
        c1 = rec('correction', {'n-e.radius': 7.0}, rid='c1', posted='1'); c2 = rec('correction', {'n-e.radius': 8.0, 'n.left': 5.0}, rid='c2', posted='2')
        p = rec('proposal', {'n-e.radius': 2.0}, rid='p1')
        fits, rep = L.layer(s.J, [s.fit], R.order([p, c2, c1]), s.fwd)
        doc = rep[-1]['fit']; s.assertEqual(doc['sides'][0]['radius']['right'], 2.0); s.assertEqual(doc['sides'][0]['width'], 9.0)
        # a correction already in the fit file is not laid again
        fit2 = traced.read_fit({**copy.deepcopy(FIT), 'records': ['c1']}, s.fwd)
        _, rep = L.layer(s.J, [fit2], [c1], s.fwd); s.assertEqual(rep[0]['status'], 'in base')

    def test_a_correction_with_every_number_makes_the_fit(s):
        f = L.Frame.of_fit(FIT, s.j); full = rec('correction', f.params(FIT))
        fits, rep = L.layer(s.J, [], [full], s.fwd)
        s.assertEqual(rep[0]['status'], 'here'); doc = rep[0]['fit']
        s.assertEqual(doc['through'], FIT['through']); s.assertEqual(doc['sides'], FIT['sides'])
        s.assertTrue(traced.fitted(fits[0], s.j).surface.equals(traced.fitted(s.fit, s.j).surface))
        _, rep = L.layer(s.J, [], [rec('correction', {'n-e.radius': 4.0})], s.fwd)
        s.assertEqual(rep[0]['status'], 'lost'); s.assertIn('missing', rep[0]['why'])

    def test_kerbs_uneven_about_the_axis(s):
        fits, rep = L.layer(s.J, [s.fit], [rec('correction', {'n.left': 2.0, 'n.right': 6.0})], s.fwd)
        sd = rep[0]['fit']['sides'][0]; s.assertEqual(sd['width'], 8.0); s.assertAlmostEqual(sd['at'], 2.0)
        S = traced.fitted(fits[0], s.j, whole=True).surface
        # looking north, the left kerb is 2 m west of the axis and the right 6 m east
        for x, inside in ((-1.8, True), (-2.3, False), (5.8, True), (6.3, False)): s.assertEqual(S.contains(Point(x, 30.0)), inside, x)

    def test_one_kerb_cannot_take_two_values(s):
        _, rep = L.layer(s.J, [s.fit], [rec('correction', {'e.right': 7.0})], s.fwd)
        s.assertEqual(rep[0]['status'], 'lost'); s.assertIn('one kerb', rep[0]['why'])

    def test_a_record_follows_its_junction_and_says_when_it_cannot(s):
        _, rep = L.layer(s.J, [s.fit], [rec('proposal', {'n-e.radius': 9.0}, at=(12, 3))], s.fwd)
        s.assertEqual(rep[0]['status'], 'moved'); s.assertEqual(rep[0]['moved'], 12.4)
        _, rep = L.layer(s.J, [s.fit], [rec('proposal', {'n-e.radius': 9.0}, at=(300, 0))], s.fwd); s.assertEqual(rep[0]['status'], 'lost')
        gone = {**ARMS, 'n': {'street': 'Other St', 'bearing': 0}}
        _, rep = L.layer(s.J, [s.fit], [rec('proposal', {'n-e.radius': 9.0}, arms=gone)], s.fwd)
        s.assertEqual(rep[0]['status'], 'lost'); s.assertIn('no longer has', rep[0]['why'])
        # an arm named n in the record is matched by street and bearing, whatever the junction calls it now
        turned = {'x': {'street': 'Side St', 'bearing': 15}, 'e': ARMS['e']}
        _, rep = L.layer(s.J, [s.fit], [rec('proposal', {'x-e.radius': 9.0}, arms=turned)], s.fwd)
        s.assertEqual(rep[0]['fit']['sides'][0]['radius']['right'], 9.0)

    def test_arms_are_named_as_the_map_draws_them(s):
        # the map's centreline turns in to the junction from the north-west; the street as built runs north (FIT's 0 degrees)
        roads = [s.roads[0], jn.Road(LineString([(0, 0), (-20, 20), (-20, 90)]), 9, 5, name='Side St')]
        J = jn.build(roads); j = J.list[0]; osm = L.bearing(j.arms[next(n for n in range(3) if n not in j.through)])
        s.assertGreater(L.off(osm, 0.0), MATCH := L.MATCH)
        f = L.Frame.of_fit(FIT, j); s.assertEqual(f.sides, ['nw']); s.assertEqual(f.params(FIT)['nw.bearing'], 0.0)
        arms = {'nw': {'street': 'Side St', 'bearing': round(osm, 1)}, 'e': ARMS['e']}
        _, rep = L.layer(J, [traced.read_fit(copy.deepcopy(FIT), s.fwd)], [rec('proposal', {'nw-e.radius': 9.0}, arms=arms)], s.fwd)
        s.assertEqual(rep[0]['status'], 'here'); s.assertEqual(rep[0]['fit']['sides'][0]['radius']['right'], 9.0)

    def test_tiles_a_region_touches(s):
        from shapely import box
        s.assertEqual(sorted(L.tiles(box(990, -10, 1010, 10), 1000)), [(0, -1), (0, 0), (1, -1), (1, 0)])


if __name__ == '__main__': unittest.main()
