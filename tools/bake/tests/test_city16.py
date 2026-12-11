"""City16's switches (tools/bake/paths.py, plan 690a29c, 11 December 2026): CORRIDORS (the map's corridors and lifts walked,
read at the network's step, not a railway's way, not access=permit or residents), PLATFORM_WALKS (a walkway along each train
platform, joining the nodes on it at its storey, paid where any of them is), CORRIDOR_PLACES (each walked corridor's place,
with the map's opening_hours as given), DOOR_WALKS (each door's walk from its platforms beside its straight line, from the
nodes on them and the ends of the mapped links lying on them; PW_NEAR_ANY, a station with no start at its platforms' storey
from the nodes near them at any) and PLACE_NOT_ENTRANCE (a station's own point is no entrance's
node). Needs numpy, shapely and scipy (the bake's Python); the extract's test needs osmium."""
import json, os, sys, tempfile, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    import scipy  # noqa: F401
    import paths, geo
except ImportError:
    paths = None


def quiet(): return mock.patch.object(paths, 'log', lambda *a: None)


def road(oid, hw, tags, coords=((0, 0), (1, 0)), br=False, tn=False, layer='0'):
    """An item of S['road'] in osm_extract's layout."""
    return (shapely.LineString(coords), 8, False, br, tn, layer, '', '', '', '', '', '', hw, '', '', {}, (oid, dict(tags)))


def link(a, b, ka, kb, src, ha=10.0, hb=None, **kw):
    """A walking link from plan point a to b (east, north), its ends keyed ka and kb, at heights ha and hb."""
    hb = ha if hb is None else hb
    L = dict(walk=True, ride=False, kind='path', mapped=2, ends=[ka, kb], line=np.array([[a[0], ha, -a[1]], [b[0], hb, -b[1]]], float),
             nodes=[None, None], src=src, bridge=False, tunnel=False, paid=False, id=ka * 1000 + kb)
    L.update(kw); return L


OUTLINE = [[0, 0], [100, 0], [100, 6], [0, 6], [0, 0]]   # a platform 100 m long and 6 wide, its middle line at north 3


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Storey(unittest.TestCase):
    def test_a_way_at_a_platforms_storey(s):
        raised = paths.platform_level({'level': '0', 'layer': '1'})   # Parramatta's platform 4
        s.assertFalse(paths.on_storey((None, 0, False, False, False), raised))   # the bus stands under it
        s.assertTrue(paths.on_storey(({0.0}, 0, False, False, False), raised))   # a way the map gives its level
        s.assertFalse(paths.on_storey(({-1.0}, -1, False, True, False), raised))   # the concourse
        sunk = paths.platform_level({'level': '-3', 'layer': '-3'})   # Parliament's platform 4
        s.assertTrue(paths.on_storey(({-3.0}, -3, False, True, False), sunk))
        s.assertFalse(paths.on_storey((None, 0, False, False, False), sunk))   # Spring Street's footway over it
        ground = paths.platform_level({})
        s.assertTrue(paths.on_storey((None, 0, False, False, False), ground))
        s.assertFalse(paths.on_storey((None, 1, True, False, False), ground))   # a footbridge
        s.assertFalse(paths.on_storey((None, 0, False, True, False), ground))   # an underpass
        s.assertFalse(paths.on_storey(({1.0}, 0, False, False, False), ground))
        s.assertTrue(paths.on_storey(({0.0, 1.0}, 0, True, False, True), ground))   # a stair the map gives both levels


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Walkway(unittest.TestCase):
    """A ground platform at level 0. Footways on it (ways 1, 8, 9), an escalator up from the concourse (way 2; its foot meets the
    concourse's way at -1), a footbridge's stair (way 4, level 0;1) landing on it, the street's footway 1.4 m off its outline
    (way 6), a station's own point's laid path (src 's'), and a footway on it 5 m above the rest (way 7)."""
    def setUp(s):
        R = [road(1, 'footway', {'level': '0'}), road(2, 'steps', {'level': '-1;0', 'conveying': 'yes'}), road(3, 'footway', {'level': '-1'}),
             road(4, 'steps', {'level': '0;1'}, br=True), road(5, 'footway', {'level': '1'}, br=True), road(6, 'footway', {}),
             road(7, 'footway', {'level': '0'}), road(8, 'footway', {'level': '0'}), road(9, 'footway', {'level': '0'})]
        s.links = [link((5, 3), (15, 3), 101, 102, ('w', 1, 0, 0)), link((20, 3), (25, 3), 115, 116, ('w', 8, 0, 0)),
                   link((30, 3), (40, 3), 103, 104, ('w', 2, 0, 0), 5.0, 10.0), link((30, 3), (30, -20), 103, 105, ('w', 3, 0, 0), 5.0, tunnel=True),
                   link((60, 3), (60, 20), 106, 107, ('w', 4, 0, 0), 10.0, 16.0, bridge=True), link((60, 20), (80, 20), 107, 108, ('w', 5, 0, 0), 16.0, bridge=True),
                   link((40, -1.4), (50, -1.4), 109, 110, ('w', 6, 0, 0)), link((80, 3), (80, 30), 111, 112, ('s', 'n1', 10, 0), mapped=0),
                   link((90, 3), (95, 3), 113, 114, ('w', 7, 0, 0), 15.0), link((70, 5.5), (75, 5.5), 117, 118, ('w', 9, 0, 0))]
        s.links[-3]['nodes'] = ['station', None]
        s.S = {'road': R}

    def nodes(s):
        with mock.patch.object(paths, 'S', s.S):
            return paths.platform_nodes({(0, 0): s.links}, {'st': [OUTLINE]}, {'st': [('w', 900)]}, {('w', 900): {'railway': 'platform', 'level': '0'}})

    def test_the_nodes_on_the_platform_at_its_storey(s):
        [row] = s.nodes()['st']
        s.assertEqual(sorted(n[0] for n, _, _ in row['nodes']), [101, 102, 104, 106, 115, 116, 117, 118])
        s.assertEqual({n[0]: k for n, _, k in row['nodes']}[104], 'between')   # the escalator's top; its foot meets the concourse
        s.assertEqual(row['heights_left_out'], 2)   # way 7, 5 m above the platform's own
        s.assertEqual(row['near'], [])

    def test_the_walkway_laid(s):
        [row] = s.nodes()['st']
        with mock.patch.object(paths, 'S', s.S):
            ls = paths.lay_walkway('st', 0, row, 0)
        ends = [tuple(L['ends']) for L in ls]
        new = paths.h31(70 * 16, 160, 3 * -16), paths.h31(75 * 16, 160, 3 * -16)   # the spurs' points on the middle line
        s.assertEqual(ends, [(101, 102), (102, 115), (115, 116), (116, 104), (104, 106), (106, new[0]), (new[0], new[1]), (117, new[0]), (118, new[1])])
        for L in ls:
            s.assertEqual((L['kind'], L['walk'], L['ride'], L['mapped']), ('path', True, False, 0))
            s.assertTrue(float(paths.ptile.along(L['line'])[-1]) <= paths.PW_SPLIT + 1)
        s.assertEqual(ls[0]['line'][0].tolist(), [5, 10, -3]); s.assertEqual(ls[4]['line'][-1].tolist(), [60, 10, -3])
        s.assertEqual(ls[7]['line'].tolist(), [[70, 10, -5.5], [70, 10, -3]])
        s.assertEqual(len({L['id'] for L in ls}), len(ls))

    def test_a_walkway_meeting_the_paid_side_is_paid_and_opens_no_gate(s):
        s.links[0]['paid'] = True   # 101-102: the paid side's, met by nothing else
        tiles = {(0, 0): s.links}
        keys, xy, kind = paths.walk_nodes(tiles)
        X0 = paths.paid_cut(tiles, len(keys))[0]
        cut0 = {(int(k), round(p[0] * 16)) for k, p, x in zip(keys, xy, X0) if x}
        s.assertIn((102, 240), cut0)   # 101-102 apart from the rest: the lesser end of the piece the paid link alone makes
        [row] = s.nodes()['st']
        paid_at = {n: True for n, _, _ in row['nodes'] if n[0] in (101, 102)}
        s.assertTrue(paths.walkway_paid(row, paid_at)); s.assertFalse(paths.walkway_paid(row, {}))
        s.assertTrue(paths.walkway_paid(row, {}, {row['nodes'][0][0]: True}))   # a node the paid side cuts off, met by no paid link
        with mock.patch.object(paths, 'S', s.S): ls = paths.lay_walkway('st', 0, row, 0)
        for free in (False, True):
            t2 = {(0, 0): list(s.links) + [dict(L, paid=not free) for L in ls]}
            k2, xy2, _ = paths.walk_nodes(t2)
            X2 = paths.paid_cut(t2, len(k2))[0]
            cut2 = {(int(k), round(p[0] * 16)) for k, p, x in zip(k2, xy2, X2) if x and int(k) in {int(v) for v in keys}}
            if free: s.assertNotIn((102, 240), cut2)   # a free walkway joins it to the stairs and the street: the gate opens
            else: s.assertTrue(cut0 <= cut2)   # paid: what was cut off stays so (pieces met only through it are cut off too)

    def test_a_long_platform_is_laid_in_pieces(s):
        long_ = [[0, 0], [1200, 0], [1200, 6], [0, 6], [0, 0]]
        ls = [link((5, 3), (6, 3), 1, 2, ('w', 1, 0, 0)), link((1190, 3), (1195, 3), 3, 4, ('w', 1, 0, 0))]
        with mock.patch.object(paths, 'S', s.S):
            [row] = paths.platform_nodes({(0, 0): ls}, {'st': [long_]}, {'st': [None]}, {})['st']
            out = paths.lay_walkway('st', 0, row, 0)
        lens = [float(paths.ptile.along(L['line'])[-1]) for L in out]
        s.assertEqual(len(out), 5); s.assertTrue(max(lens) <= paths.PW_SPLIT); s.assertAlmostEqual(sum(lens), 1 + 1184 + 5, delta=0.2)

    def test_no_node_on_it_starts_from_those_near_at_its_storey(s):
        ls = [link((50, 12), (60, 12), 1, 2, ('w', 1, 0, 0)), link((50, 15), (60, 15), 3, 4, ('w', 3, 0, 0))]
        with mock.patch.object(paths, 'S', s.S):
            [row] = paths.platform_nodes({(0, 0): ls}, {'st': [OUTLINE]}, {'st': [None]}, {})['st']
        s.assertEqual(row['nodes'], []); s.assertEqual(sorted((n[0], d) for n, _, d in row['near']), [(1, 6.0), (2, 6.0)])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class NearAny(unittest.TestCase):
    """PW_NEAR_ANY: a platform at layer 1 (Deer Park's), the street's footway beside it at none (way 1), a ramp at none (way 2), its foot 25 m off
    and a footway at layer 1 25 m off (way 3, beyond PW_NEAR)."""
    def setUp(s):
        s.S = {'road': [road(1, 'footway', {}), road(2, 'footway', {'incline': 'up'}), road(3, 'footway', {'layer': '1'}, layer='1')]}
        s.links = [link((10, -5), (40, -5), 1, 2, ('w', 1, 0, 0)), link((40, -5), (45, -25), 2, 3, ('w', 2, 0, 0)),
                   link((10, 31), (40, 31), 4, 5, ('w', 3, 0, 0))]
        s.tags = {('w', 900): {'railway': 'platform', 'layer': '1'}, ('w', 901): {'railway': 'platform', 'layer': '1'}}

    def rows(s, lines, keys):
        with mock.patch.object(paths, 'S', s.S), quiet():
            return paths.platform_nodes({(0, 0): s.links}, lines, keys, s.tags)

    def test_no_start_at_any_platforms_storey_starts_from_those_near_at_any(s):
        [row] = s.rows({'st': [OUTLINE]}, {'st': [('w', 900)]})['st']
        s.assertEqual((row['nodes'], row['lying'], row.get('near_any')), ([], [], True))
        s.assertEqual(sorted((n[0], d) for n, _, d in row['near']), [(1, 5.0), (2, 5.0)])

    def test_off_no_start(s):
        with mock.patch.object(paths, 'PW_NEAR_ANY', False):
            [row] = s.rows({'st': [OUTLINE]}, {'st': [('w', 900)]})['st']
        s.assertEqual((row['nodes'], row['lying'], row['near'], row.get('near_any')), ([], [], [], None))

    def test_not_where_another_platform_of_the_station_has_a_start(s):
        far = [[0, 30], [100, 30], [100, 36], [0, 36], [0, 30]]   # a second platform at layer 1, way 3 lying on its edge
        a, b = s.rows({'st': [OUTLINE, far]}, {'st': [('w', 900), ('w', 901)]})['st']
        s.assertEqual(a['near'], []); s.assertTrue(b['nodes'] or b['lying'] or b['near'])
        s.assertFalse(a.get('near_any') or b.get('near_any'))

    def test_each_platform_its_own(s):
        """Two platforms with no start: each starts from the nodes near it, at their distance from it."""
        south = [[0, -60], [100, -60], [100, -54], [0, -54], [0, -60]]   # 49 m south of footway 1, 29 m of the ramp's foot
        a, b = s.rows({'st': [OUTLINE, south]}, {'st': [('w', 900), ('w', 901)]})['st']
        s.assertEqual(sorted((n[0], d) for n, _, d in a['near']), [(1, 5.0), (2, 5.0)])
        s.assertEqual(b['near'], [])

    def test_the_door_walks(s):
        rows = s.rows({'st': [OUTLINE]}, {'st': [('w', 900)]})
        keys, xy, kind = paths.walk_nodes({(0, 0): s.links})
        G = paths.paid_cut({(0, 0): s.links}, len(keys))[1]
        at = [('station', [int(np.flatnonzero(keys == 3)[0])])]
        st = [dict(id='st', nodes=[3])]
        with quiet(): rep = paths.door_walks(st, at, keys, xy, {'st': [OUTLINE]}, rows, G)
        s.assertEqual(st[0]['straight'], [25.0]); s.assertAlmostEqual(st[0]['walked'][0], 5.0 + float(np.hypot(5, 20)), delta=0.1)
        s.assertEqual(rep["doors' walks: stations started from the nodes near their platforms at any storey (PW_NEAR_ANY)"], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class HeightTest(unittest.TestCase):
    """A platform 300 m long in a tunnel at level -2, whose links take the ground's height above them, rising 70 to 76 m along
    it (Victoria Cross's 373 m platform 1/2 rises 4.5 m), and an escalator's top 5 m above the ground beside it (way 2)."""
    def setUp(s):
        s.S = {'road': [road(1, 'footway', {'level': '-2'}, tn=True, layer='-2'), road(2, 'steps', {'level': '-2;-1'}, tn=True, layer='-2')]}
        s.links = [link((x, 3), (x + 10, 3), 10 + i, 20 + i, ('w', 1, 0, 0), h, h, tunnel=True)
                   for i, (x, h) in enumerate([(10, 70.3), (100, 72.0), (200, 74.0), (280, 75.7)])]
        s.links.append(link((150, 3), (150, 20), 30, 31, ('w', 2, 0, 0), 78.0, 80.0, tunnel=True))

    def nodes(s):
        with mock.patch.object(paths, 'S', s.S):
            [row] = paths.platform_nodes({(0, 0): s.links}, {'st': [[[0, 0], [300, 0], [300, 6], [0, 6], [0, 0]]]}, {'st': [('w', 900)]},
                                         {('w', 900): {'railway': 'platform', 'level': '-2', 'layer': '-2'}})['st']
        return row

    def test_each_node_against_those_near_it(s):
        row = s.nodes()
        s.assertEqual(sorted(n[0] for n, _, _ in row['nodes']), [10, 11, 12, 13, 20, 21, 22, 23])
        s.assertEqual(row['heights_left_out'], 1)   # the escalator's top, 6 m above the nearest flat node's

    def test_off_the_median_of_them_all(s):
        with mock.patch.object(paths, 'PW_LOCAL', False): row = s.nodes()
        s.assertEqual(sorted(n[0] for n, _, _ in row['nodes']), [11, 12, 21, 22])   # the two ends 2.7 m off the median, 73 m
        s.assertEqual(row['heights_left_out'], 5)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class DoorWalks(unittest.TestCase):
    def test_straight_and_walked(s):
        tiles = {(0, 0): [link((0, 0), (10, 0), 1, 2, ('w', 1, 0, 0)), link((10, 0), (30, 0), 2, 3, ('w', 1, 0, 0)),
                          link((100, 100), (110, 100), 4, 5, ('w', 1, 0, 0))]}
        keys, xy, kind = paths.walk_nodes(tiles)
        G = paths.paid_cut(tiles, len(keys))[1]
        rows = [{'id': 'st', 'nodes': [3, 4]}, {'id': 'bus', 'nodes': [1]}]
        at = [('station', [int(np.flatnonzero(keys == 3)[0]), int(np.flatnonzero(keys == 4)[0])]), ('stop', [0])]
        sq = [[-5, -2], [5, -2], [5, 2], [-5, 2], [-5, -2]]
        n1 = (1, 0, 0)
        with quiet(): rep = paths.door_walks(rows, at, keys, xy, {'st': [sq]}, {'st': [dict(nodes=[(n1, (0, 10, 0), 'flat')], near=[])]}, G)
        s.assertEqual(rows[0]['straight'], [25.0, round(float(np.hypot(95, 98)), 1)])
        s.assertEqual(rows[0]['walked'], [30.0, None])
        s.assertNotIn('straight', rows[1])
        s.assertEqual(rep["doors' walks: doors with a walk"], 1)

    def test_a_link_lying_on_the_platform_starts_at_its_ends_distance(s):
        """A footway at the platform's level from 2 m inside its outline to a door 2.5 m outside it (more than half its length
        within 0.5 m of the outline): the door walks 2.5 m, its straight line; one along the street's footway beside the
        platform (no level, under half on it) starts nothing."""
        S = {'road': [road(1, 'footway', {'level': '0'}), road(2, 'footway', {'level': '0'}), road(3, 'footway', {})]}
        tiles = {(0, 0): [link((50, 2), (50, -2.5), 1, 2, ('w', 1, 0, 0)), link((10, 3), (20, 3), 5, 6, ('w', 2, 0, 0)),
                          link((50, -2.5), (60, -2.5), 2, 3, ('w', 3, 0, 0)), link((10, 3), (50, 2), 5, 1, ('w', 2, 0, 0))]}
        with mock.patch.object(paths, 'S', S):
            starts = paths.platform_nodes(tiles, {'st': [OUTLINE]}, {'st': [None]}, {})
        [row] = starts['st']
        s.assertEqual(sorted(n[0] for n, _, _ in row['nodes']), [1, 5, 6])
        s.assertEqual([(n[0], d) for n, _, d in row['lying']], [(2, 2.5)])
        keys, xy, kind = paths.walk_nodes(tiles)
        G = paths.paid_cut(tiles, len(keys))[1]
        rows = [{'id': 'st', 'nodes': [2, 3]}]
        at = [('station', [int(np.flatnonzero(keys == 2)[0]), int(np.flatnonzero(keys == 3)[0])])]
        with quiet(): paths.door_walks(rows, at, keys, xy, {'st': [OUTLINE]}, starts, G)
        s.assertEqual(rows[0]['straight'], [2.5, round(float(np.hypot(0, 2.5)), 1)])
        s.assertEqual(rows[0]['walked'], [2.5, 12.5])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Places(unittest.TestCase):
    def test_each_area_one_place(s):
        b = lambda x0, y0, x1, y1: shapely.box(x0, y0, x1, y1)
        areas = [(('w', 1), ['building'], {'name': 'Bunnings'}, b(1000, 0, 1050, 50)), (('w', 2), ['building'], {'name': 'Bunnings'}, b(1100, 0, 1150, 50)),
                 (('w', 3), ['building'], {'name': 'Bunnings', 'opening_hours': 'Mo-Su 06:00-21:00'}, b(1200, 0, 1250, 50)),
                 (('w', 4), ['centre', 'building'], {'name': 'Mall', 'opening_hours': 'Mo-Fr 09:00-17:30'}, b(2000, 0, 2200, 200)),
                 (('w', 5), ['building'], {}, b(2050, 50, 2100, 100)), (('r', 6), ['hospital'], {'name': 'Hospital'}, b(3000, 0, 3300, 300))]
        c = lambda x, y, oid, **kw: link((x, y), (x + 2, y), oid, oid + 1, ('w', oid, 0, 0), id=oid, **kw)
        tiles = {(0, 0): [c(50, 20, 10), c(400, 20, 20, paid=True), c(1020, 20, 30), c(1120, 20, 40), c(1220, 20, 50), c(2070, 70, 60),
                          c(3100, 100, 70), c(5000, 5000, 80), c(60, 3, 90)]}
        tiles[(0, 0)][-1]['src'] = ('w', 999, 0, 0)   # not a corridor
        d = tempfile.mkdtemp(); st = os.path.join(d, '{city}.json')
        json.dump({'stations': [{'id': 'st', 'name': 'Made-up Station'}]}, open(st.format(city=geo.CITY_ID), 'w'))
        with mock.patch.object(paths, 'STATIONS_IN', st), mock.patch.object(paths, 'CORRIDOR_IDS', {10, 20, 30, 40, 50, 60, 70, 80}), \
                mock.patch.dict(paths.META, {}), quiet():
            rep = paths.corridor_places(tiles, d, '/nonexistent', lines={'st': [OUTLINE]}, areas=areas)
        doc = json.load(open(os.path.join(d, 'corridors.json')))
        s.assertEqual([(p['key'], p['kind'], p['name'], p['opening_hours'], p['hours']) for p in doc['places']],
                      [('station:st', 'station', 'Made-up Station', None, False), ('w1', 'building', 'Bunnings', None, False),
                       ('w2', 'building', 'Bunnings', None, False), ('w3', 'building', 'Bunnings', 'Mo-Su 06:00-21:00', True),
                       ('w4', 'centre', 'Mall', 'Mo-Fr 09:00-17:30', True), ('r6', 'hospital', 'Hospital', None, False)])
        s.assertEqual(doc['links'], {'0_0': [[10, 0], [20, 0], [30, 1], [40, 2], [50, 3], [60, 4], [70, 5], [80, None]]})
        s.assertEqual(rep['places: building'], 3); s.assertEqual(rep['links: none'], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PlaceNotEntrance(unittest.TestCase):
    """A station's own point, marked 'station' where the map draws no entrance near, 20 m from the registry's entrance; another
    walking node 7 m from it."""
    def entry(s, x, n, entrances):
        ll = lambda x, n: dict(zip(('lon', 'lat'), (float(v) for v in geo.inv(x, n))))
        return dict(id='st', kind='station', feeds=[], entrances=[ll(*e) for e in entrances], **ll(x, n))

    def test_an_entrance_does_not_take_a_stations_own_point(s):
        links = [dict(walk=True, ends=[7, 6], line=[[0, 0, 0, 0], [0, 0, 25, 25]], nodes=['station', None]),
                 dict(walk=True, ends=[8, 9], line=[[15, 0, -5, 0], [25, 0, -5, 10]], nodes=[None, None])]
        keys, xy, kind = paths.walk_nodes({(0, 0): links})
        S = {'stop': [('station', 0.0, 0.0, None, 'n1', {'railway': 'station', 'name': 'X'}), ('entrance', 1000.0, 0.0, None, 'n2', {})]}
        with mock.patch.object(paths, 'S', S): places = paths.station_places(xy, kind)
        s.assertEqual(places.tolist(), [True, False, False, False])
        es = [s.entry(0, 100, [(20, 0)])]
        s.assertEqual(paths.place_stations(es, keys, xy, kind, {})[0][0]['nodes'], [7])
        rows, rep, _ = paths.place_stations(es, keys, xy, kind, {}, places=places)
        s.assertEqual(rows[0]['nodes'], [8]); s.assertEqual(rep["entrances whose node was a station's own point: another taken"], 1)
        S['stop'][1] = ('entrance', 100.0, 0.0, None, 'n2', {})   # an entrance the map draws near: attach_stops marks no point
        with mock.patch.object(paths, 'S', S): s.assertFalse(paths.station_places(xy, kind).any())


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Corridors(unittest.TestCase):
    def test_the_extracts_tags(s):
        RT, PT = paths.extract_tags()
        s.assertIn('junction', RT); s.assertIn('level', PT); s.assertIn('conveying', PT)

    def test_read_from_the_extract(s):
        try: import osmium
        except ImportError: s.skipTest('needs osmium')
        GEO = tempfile.mkdtemp(); os.makedirs(GEO + '/osm'); f = GEO + '/osm/city.osm.pbf'
        ways = {1: {'highway': 'corridor', 'level': '-1', 'indoor': 'yes'}, 2: {'highway': 'elevator', 'level': '-1;0'},
                3: {'highway': 'corridor', 'access': 'permit'}, 4: {'highway': 'corridor', 'access': 'residents'},
                5: {'highway': 'corridor', 'access': 'customers'}, 6: {'highway': 'corridor', 'access': 'permissive'},
                7: {'highway': 'corridor', 'railway': 'subway'}, 8: {'highway': 'footway'}, 9: {'highway': 'corridor', 'area': 'yes'},
                10: {'highway': 'corridor', 'bridge': 'yes', 'layer': '1', 'name': 'Over'}}
        w = osmium.SimpleWriter(f)
        for k in range(1, 23):
            lo, la = geo.inv(10.0 * k, 0.0 if k % 2 else 5.0); w.add_node(osmium.osm.mutable.Node(id=k, location=osmium.osm.Location(float(lo), float(la))))
        for i, t in sorted(ways.items()):
            ns = [2 * i - 1, 2 * i] if i != 9 else [17, 18, 19, 17]
            w.add_way(osmium.osm.mutable.Way(id=i, nodes=ns, tags=t))
        w.close()
        items, rep = paths.corridor_ways(GEO)
        s.assertEqual([r[16][0] for r in items], [1, 2, 5, 6, 10])
        r = items[0]
        s.assertEqual((len(r), r[1], r[12], r[16][1]), (17, 8, 'corridor', {'level': '-1', 'indoor': 'yes'}))
        s.assertEqual((items[-1][3], items[-1][5], items[-1][6]), (True, '1', 'Over'))
        s.assertEqual(rep['corridor: access=permit, not walked'], 1); s.assertEqual(rep['corridor: access=residents, not walked'], 1)
        s.assertEqual(rep['corridor: a railway too, not walked'], 1); s.assertEqual(rep['corridor: an area, not walked'], 1)
        with mock.patch.object(paths, 'S', {'road': [road(99, 'footway', {})], 'COVER_IN': {99}}), quiet():
            paths.add_corridors(GEO)
            s.assertEqual([x[16][0] for x in paths.S['road']], [99, 1, 2, 5, 6, 10]); s.assertEqual(paths.S['COVER_IN'], {99})
        s.assertEqual(paths.CORRIDOR_IDS, {1, 2, 5, 6, 10})


if __name__ == '__main__':
    unittest.main()
