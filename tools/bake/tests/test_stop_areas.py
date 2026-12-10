"""STOP_AREAS, PLATFORM_LINES and STATION_AISLE (tools/bake/paths.py, 11 December 2026, round 27) on made-up stations.

A station's doors are the entrances of its own stop area: Gadigal's list in S names an entrance the map's stop areas give
Town Hall alone, so Gadigal leaves it out, and takes no node standing on it. A node on two stations' lists stays only on the
lists of those the map gives it to; where it gives it to none, on the list of the station whose platforms lie nearest. Each
train station's platforms go into stations.json as lines: an open platform as its own walked ways, any other as drawn; light
rail's as no station's. A piece of the walking network holding a station's door, cut off but for a parking aisle and a
driveway, is joined along them. Needs numpy, shapely and scipy (the bake's Python)."""
import os, sys, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, box
    import scipy  # noqa: F401
    import paths, geo
except ImportError:
    paths = None

O = 500.0


def P(x, y): return (x + O, y + O)


def ll(x, y): return dict(zip(('lon', 'lat'), (float(v) for v in geo.inv(*P(x, y)))))


def station(sid, name, x, y, entrances=(), kind='station'):
    return dict(id=sid, name=name, kind=kind, feeds=[], entrances=[ll(*e) for e in entrances], **ll(x, y))


def quiet(): return mock.patch.object(paths, 'log', lambda *a: None)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Names(unittest.TestCase):
    def test_the_bake_has_them_on(s): s.assertTrue(paths.STOP_AREAS and paths.PLATFORM_LINES and paths.STATION_AISLE)

    def test_station_name(s):
        s.assertEqual(paths.station_name('Caulfield railway station, Sir John Monash Drive, Caulfield East'), 'caulfield')
        s.assertEqual(paths.station_name('Parliment (Train)'), 'parliment')
        s.assertEqual(paths.station_name('Town Hall Train Station'), 'town hall')
        s.assertEqual(paths.station_name('Westmead Light Rail'), 'westmead')
        s.assertEqual(paths.station_name(None), '')

    def test_name_agree(s):
        s.assertEqual(paths.name_agree('town hall', 'town hall'), 1.0)
        s.assertEqual(paths.name_agree('jolimont', 'jolimont mcg'), paths.AREA_NAME)
        s.assertGreaterEqual(paths.name_agree('parliment', 'parliament'), paths.AREA_NAME)   # a misspelling still agrees
        s.assertEqual(paths.name_agree('westmead', 'caulfield'), 0.0)
        s.assertEqual(paths.name_agree('', 'caulfield'), 0.0)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Doors(unittest.TestCase):
    """Town Hall at (200, 10), its stop area's entrances at (100, 0) and (200, 0); Gadigal at (0, 10), its own at (0, 0).
    S lists for Gadigal the entrances at (0, 0) and (100, 0). Nodes 1, 2, 3 stand on the three; node 4, at (100, 6), on none."""
    def setUp(s):
        s.entries = [station('G', 'Gadigal Station', 0, 10, [(0, 0), (100, 0)]), station('TH', 'Town Hall Station', 200, 10, [(100, 0), (200, 0)])]
        s.areas = [(1, ['Town Hall Train Station'], {'train'}, [P(100, 0), P(200, 0)]), (2, ['Gadigal'], {'metro'}, [P(0, 0)]),
                   (3, ['Westmead Light Rail'], {'light'}, [P(0, 50)]), (4, ['Hunter Street'], {'metro'}, [P(300, 0)])]
        s.keys = np.array([1, 2, 3, 4], np.int64); s.xy = np.array([P(0, 0), P(100, 0), P(200, 0), P(100, 6)], float)
        s.kind = np.array(['station', 'station', 'station', None], dtype=object)

    def owners(s):
        own = paths.area_owners(s.areas, s.entries)
        return own, paths.entrance_owners(s.areas, own, s.xy)

    def test_each_area_its_own_station(s):
        own, _ = s.owners()
        s.assertEqual(own, ['TH', 'G', None, None])   # by name, not by distance; light rail's and an unlisted station's none

    def test_an_entrance_another_station_holds_is_left_out(s):
        _, (at, held, rep) = s.owners()
        s.assertEqual(at, {0: frozenset({'G'}), 1: frozenset({'TH'}), 2: frozenset({'TH'})})
        with quiet(): rows, rep, _ = paths.place_stations(s.entries, s.keys, s.xy, s.kind, {}, owners_at=at, held=held)
        s.assertEqual({r['id']: r['nodes'] for r in rows}, {'G': [1], 'TH': [2, 3]})
        s.assertEqual(rep["entrances left out: the map's stop areas give them to another"], 1)
        s.assertEqual(rep["entrances left out, one by one (id, station, the entrance's name, the stop areas that hold it)"],
                      [('G', 'Gadigal Station', '', ['Town Hall Train Station'])])

    def test_no_node_on_another_stations_entrance(s):   # S's entrance 3 m off the map's: kept, but node 2 is passed over
        s.entries[0]['entrances'][1] = ll(100, 3)
        _, (at, held, _) = s.owners()
        with quiet(): rows, rep, _ = paths.place_stations(s.entries, s.keys, s.xy, s.kind, {}, owners_at=at, held=held)
        s.assertEqual(rows[0]['nodes'], [1, 4])
        s.assertGreaterEqual(rep['nodes passed over: on an entrance the map gives another stop area'], 1)

    def test_without_the_map_as_before(s):
        with quiet(): rows, _, _ = paths.place_stations(s.entries, s.keys, s.xy, s.kind, {})
        s.assertEqual(rows[0]['nodes'], [1, 2])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Shared(unittest.TestCase):
    """Stations A and B both list node 11 at (50, 0); A's platform runs (0, 0) to (10, 0), B's (95, 0) to (100, 0)."""
    def run_(s, owners_at, a_nodes=(10, 11)):
        ix = {10: 0, 11: 1, 12: 2}
        rows = [{'id': 'A', 'nodes': list(a_nodes)}, {'id': 'B', 'nodes': [11, 12]}]
        at = [('station', [ix[k] for k in a_nodes]), ('station', [1, 2])]
        entries = [{'id': 'A', 'kind': 'station', 'name': 'A'}, {'id': 'B', 'kind': 'station', 'name': 'B'}]
        lines = {'A': [[[0, 0], [10, 0]]], 'B': [[[95, 0], [100, 0]]]}
        with quiet(): rep = paths.shared_doors(entries, rows, at, np.array([10, 11, 12]), np.array([(0, 0), (50, 0), (100, 0)], float), owners_at, lines)
        return {r['id']: r['nodes'] for r in rows}, rep["stations' shared nodes"]

    def test_the_map_gives_it_to_neither_the_nearest_platforms_keep_it(s):
        got, rep = s.run_({})
        s.assertEqual(got, {'A': [10, 11], 'B': [12]}); s.assertEqual(rep['shared nodes: kept for the station nearest'], 1)

    def test_the_map_gives_it_to_one(s):
        got, _ = s.run_({1: frozenset({'B'})})
        s.assertEqual(got, {'A': [10], 'B': [11, 12]})

    def test_the_map_gives_it_to_both(s):
        got, rep = s.run_({1: frozenset({'A', 'B'})})
        s.assertEqual(got, {'A': [10, 11], 'B': [11, 12]}); s.assertEqual(rep['shared nodes: the map gives them to each'], 1)

    def test_a_list_keeps_its_only_node(s):
        got, rep = s.run_({1: frozenset({'B'})}, a_nodes=(11,))
        s.assertEqual(got['A'], [11]); s.assertEqual(rep["shared nodes: kept, a list's only ones"], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Platforms(unittest.TestCase):
    def setUp(s):
        s.entries = [station('a', 'Alpha Station', 50, 4), station('b', 'Beta Station', 50, 104), station('w', 'Wharf', 0, 300, kind='wharf')]
        s.P = dict(named=[('Alpha', P(50, 4), False), ('Beta', P(50, 104), False), ('Gamma', P(250, 4), True), ('Delta', P(150, 104), True)],
                   platforms=[(box(*P(0, 0), *P(100, 8)), None, 'Alpha', False, True, False, [P(0, 0), P(100, 0), P(100, 8), P(0, 8), P(0, 0)]),
                              (box(*P(0, 100), *P(100, 108)), '0', 'Beta', False, True, False, None),
                              (box(*P(200, 0), *P(300, 8)), None, 'Gamma', True, True, False, None),
                              (box(*P(120, 100), *P(180, 108)), None, 'Delta', False, True, False, None)])
        s.ways = {0: ('gates', None), 1: ('street', [[(*P(10, 104),), (*P(50, 104),)]]), 3: ('no seed', None)}

    def lines(s, extra=()):
        with mock.patch.dict(paths.PLATFORM_WAYS, s.ways, clear=True): return paths.platform_lines(s.entries, s.P, extra)

    def test_closed_as_drawn_open_as_walked(s):
        out, rep = s.lines()
        s.assertEqual(out['a'][0], [[500.0, 500.0], [600.0, 500.0], [600.0, 508.0], [500.0, 508.0], [500.0, 500.0]])
        s.assertEqual(out['b'][0], [[510.0, 604.0], [550.0, 604.0]])   # Beta's open platform: its walked way
        s.assertEqual(rep['platforms: their own walked ways (open)'], 1)

    def test_light_rail_none_a_train_platform_named_for_a_stop_goes_to_the_station(s):
        out, rep = s.lines()
        s.assertEqual(len(out['b']), 2)   # Delta's, the light rail stop nearest it: Beta's, 100 m off
        s.assertEqual(rep['platforms: named for a light rail stop, given to the train station nearest'], 1)
        s.assertNotIn('w', out); s.assertEqual(sum(len(v) for v in out.values()), 3)   # Gamma's light rail platform no one's

    def test_drawn_as_a_relation(s):
        rel = (box(*P(0, 10), *P(100, 18)), None, 'Alpha', False, False, False, [P(0, 10), P(100, 10), P(100, 18), P(0, 10)])
        out, rep = s.lines([rel])
        s.assertEqual(len(out['a']), 2); s.assertEqual(rep['stations with platforms drawn as relations, which the mark does not read'], ['Alpha Station'])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Aisles(unittest.TestCase):
    """A footpath (0, 0) to (200, 0), the main piece; a footway (100, 30) to (100, 50) holding a station's door at (100, 50); a
    parking aisle from it, (100, 30) to (60, 30), and a driveway on to (60, 1.2), 1.2 m off the footpath, as a narrow service
    way is walked. A private driveway, a covered aisle and an aisle touching the main piece alone are not walked."""
    def road(s, oid, pts, svc, t=None, cov=False):
        return (LineString([P(*p) for p in pts]), 6, False, False, False, '0', '', '', '', svc, '', '', 'service', '', '', {},
                (oid, dict(t or {}, **({'covered': 'yes'} if cov else {}))))

    def setUp(s):
        n = paths.Net()
        n.add([P(0, 0), P(200, 0)], paths.attrs('footpath', True, False, 2), ('g',), ('w', 1))
        n.add([P(100, 30), P(100, 50)], paths.attrs('path', True, False, 2), ('g',), ('w', 2))
        n.kind_at[paths.vk(*P(100, 50))] = 'station'
        s.net = n
        s.S = dict(road=[s.road(10, [(100, 30), (60, 30)], 'parking_aisle'), s.road(11, [(60, 30), (60, 1.2)], 'driveway'),
                         s.road(12, [(100, 50), (150, 1.2)], 'driveway', {'access': 'private'}), s.road(13, [(100, 30), (130, 0.5)], 'parking_aisle', cov=True),
                         s.road(14, [(20, 0), (20, -30)], 'parking_aisle')])

    def pieces(s):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        g = paths.WalkGraph(s.net); live = [k for k in range(len(g.A)) if k not in g.gone]
        _, lab = connected_components(coo_matrix((np.ones(len(live)), ([g.A[k] for k in live], [g.B[k] for k in live])), shape=(g.nn, g.nn)), directed=False)
        at = lambda p: int(lab[int(np.argmin(np.hypot(*(g.XY[:g.nn] - P(*p)).T)))])
        return at((0, 0)), at((100, 50))

    def test_joined_along_the_aisle_and_the_driveway(s):
        a, b = s.pieces(); s.assertNotEqual(a, b)
        with mock.patch.object(paths, 'S', s.S), mock.patch.object(paths, 'STATIONS_IN', '/nonexistent/{city}.json'), quiet():
            out = paths.aisle_up(s.net, paths.WalkGraph(s.net))
        s.assertEqual(len(out), 1); s.assertEqual(out[0][0], [10, 11]); s.assertAlmostEqual(out[0][1], 70.0, delta=0.1)
        a, b = s.pieces(); s.assertEqual(a, b)
        L = s.net.lines[-1]; s.assertEqual((L.a['kind'], L.a['walk'], L.a['ride'], L.a['mapped'], L.src), ('street', True, False, 2, ('v', 10, 15, 0)))

    def test_none_without_a_door(s):
        s.net.kind_at.clear()
        with mock.patch.object(paths, 'S', s.S), mock.patch.object(paths, 'STATIONS_IN', '/nonexistent/{city}.json'), quiet():
            s.assertEqual(paths.aisle_up(s.net, paths.WalkGraph(s.net)), [])

    def test_none_where_only_a_private_or_covered_way_would_do(s):
        s.S['road'] = s.S['road'][2:]
        with mock.patch.object(paths, 'S', s.S), mock.patch.object(paths, 'STATIONS_IN', '/nonexistent/{city}.json'), quiet():
            s.assertEqual(paths.aisle_up(s.net, paths.WalkGraph(s.net)), [])


if __name__ == '__main__':
    unittest.main()
