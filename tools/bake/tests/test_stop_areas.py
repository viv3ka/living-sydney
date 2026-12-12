"""STOP_AREAS, PLATFORM_LINES and STATION_AISLE (tools/bake/paths.py, 11 December 2026, round 27), and round 28's AREA_DOORS
and DEAD_DOORS (and, after it, STRAY_PLATFORMS), on made-up stations.

A station's doors are the entrances of its own stop area: Gadigal's list in S names an entrance the map's stop areas give
Town Hall alone, so Gadigal leaves it out, and takes no node standing on it. A node on two stations' lists stays only on the
lists of those the map gives it to; where it gives it to none, on the list of the station whose platforms lie nearest. Each
train station's platforms go into stations.json as lines, as the map draws them, open or closed (round 28), the walked ways
on one only where it has no drawing; light rail's as no station's; a platform a stop area holds is its station's, and a
station's own stop area adds the platforms the mark does not read; a platform that serves no station's riders (tagged
private, train=no, disused, a tourist railway's, or a piece under 20 m long) is no station's. A piece of the walking network holding a station's
door, cut off but for a parking aisle and a driveway, is joined along them. A station's own stop area's entrance that S's
list lacks is a door, at the node where its way meets the walking network; an entrance the map tags as under construction,
disused or proposed is none. Needs numpy, shapely and scipy (the bake's Python)."""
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
    def test_the_bake_has_them_on(s): s.assertTrue(paths.STOP_AREAS and paths.PLATFORM_LINES and paths.STATION_AISLE and paths.AREA_DOORS and paths.DEAD_DOORS)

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
        s.assertGreaterEqual(rep['nodes passed over: on an entrance of another stop area, or one not open'], 1)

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
                              (box(*P(120, 100), *P(180, 108)), None, 'Delta', False, True, False, [P(120, 100), P(180, 100), P(180, 108), P(120, 108), P(120, 100)])])
        s.ways = {0: ('gates', None), 1: ('street', [[(*P(10, 104),), (*P(50, 104),)]]), 3: ('no seed', None)}

    def lines(s, extra=(), own=None, held=None, stray=None):
        with mock.patch.dict(paths.PLATFORM_WAYS, s.ways, clear=True): return paths.platform_lines(s.entries, s.P, extra, own, held, stray)

    def test_as_drawn_open_or_closed_walked_only_where_not_drawn(s):
        out, rep = s.lines()
        s.assertEqual(out['a'][0], [[500.0, 500.0], [600.0, 500.0], [600.0, 508.0], [500.0, 508.0], [500.0, 500.0]])   # open, as drawn
        s.assertEqual(out['b'][0], [[510.0, 604.0], [550.0, 604.0]])   # Beta's, with no drawing: its walked way
        s.assertEqual(rep['platform lines: the walked ways on them, the map drawing neither'], 1)
        s.assertEqual(rep['platform lines: as the map draws them'], 2)

    def test_light_rail_none_a_train_platform_named_for_a_stop_goes_to_the_station(s):
        out, rep = s.lines()
        s.assertEqual(len(out['b']), 2)   # Delta's, the light rail stop nearest it: Beta's, 100 m off
        s.assertEqual(rep['platforms: named for a light rail stop, given to the train station nearest'], 1)
        s.assertNotIn('w', out); s.assertEqual(sum(len(v) for v in out.values()), 3)   # Gamma's light rail platform no one's

    def test_drawn_as_a_relation(s):
        rel = (box(*P(0, 10), *P(100, 18)), None, 'Alpha', False, False, False, [P(0, 10), P(100, 10), P(100, 18), P(0, 10)], ('r', 9))
        out, rep = s.lines([rel, rel])   # two parts of one relation: both lines
        s.assertEqual(len(out['a']), 3); s.assertEqual(rep['stations with platforms drawn as relations, which the mark does not read'], ['Alpha Station'])

    def test_a_stop_area_decides(s):   # Delta's platform, held by Alpha's area: Alpha's; Alpha's, held by an area of no station: none's
        s.P['platforms'] = [pl + (('w', i),) for i, pl in enumerate(s.P['platforms'])]
        out, rep = s.lines(held={('w', 3): 'a', ('w', 0): None})
        s.assertEqual(len(out['a']), 1); s.assertEqual(out['a'][0][0], [620.0, 600.0])
        s.assertEqual(rep["platforms: a stop area of no listed station holds them"], 1)

    def test_the_tags_that_say_a_platform_serves_no_one(s):
        f = paths.stray_platform
        s.assertEqual(f({'access': 'private', 'train': 'yes'}), 'access=private'); s.assertEqual(f({'access': 'no'}), 'access=no')
        s.assertEqual(f({'train': 'no'}), 'train=no'); s.assertIsNone(f({'train': 'no', 'subway': 'yes'}))   # a metro's
        s.assertEqual(f({'railway': 'platform', 'disused:railway': 'platform'}), 'disused or abandoned')
        s.assertEqual(f({'tourism': 'yes', 'train': 'yes'}), 'heritage or tourist'); s.assertEqual(f({'railway:preserved': 'yes'}), 'heritage or tourist')
        s.assertIsNone(f({'heritage': '2', 'train': 'yes'}))   # a listed station's platform serves its riders
        s.assertIsNone(f({'access': 'yes', 'train': 'yes', 'tourism': 'no'}))
        s.assertAlmostEqual(paths.drawn_long([[P(0, 0), P(9, 0), P(9, 3), P(0, 3), P(0, 0)]]), 9.0)
        s.assertAlmostEqual(paths.drawn_long([[P(0, 0), P(30, 40)], [P(30, 40), P(60, 80)]]), 100.0)   # a line drawn straight

    def test_left_out_by_its_tags_or_its_length(s):   # Alpha's, tagged private; Delta's (Beta's), drawn 9 m long
        s.P['platforms'] = [pl + (('w', i),) for i, pl in enumerate(s.P['platforms'])]
        s.P['platforms'][3] = s.P['platforms'][3][:6] + ([P(120, 100), P(129, 100), P(129, 104), P(120, 104), P(120, 100)], ('w', 3))
        out, rep = s.lines(stray={('w', 0): 'access=private', ('w', 2): 'train=no'})
        s.assertNotIn('a', out); s.assertEqual(out['b'], [[[510.0, 604.0], [550.0, 604.0]]])   # Beta's own, its walked way
        s.assertEqual(rep["platforms left out, serving no station's riders: access=private"], 1)
        s.assertEqual(rep["platforms left out, serving no station's riders: drawn under 20 m long"], 1)
        s.assertNotIn("platforms left out, serving no station's riders: train=no", rep)   # Gamma's, light rail's: no station's anyway
        s.assertEqual(rep["platforms left out, serving no station's riders, one by one (station, way or relation, why)"],
                      [('Alpha Station', ('w', 0), 'access=private'), ('Beta Station', ('w', 3), 'drawn under 20 m long')])
        with mock.patch.object(paths, 'STRAY_PLATFORMS', False): out, rep = s.lines(stray={('w', 0): 'access=private'})
        s.assertEqual(len(out['a']), 1); s.assertEqual(len(out['b']), 2)

    def test_a_stations_own_area_adds_no_stray_platform(s):
        s.P['platforms'] = [pl + (('w', i),) for i, pl in enumerate(s.P['platforms'])]
        own = {'a': [(('w', 7), [[P(0, 20), P(100, 20)]]), (('w', 8), [[P(0, 30), P(5, 30)]]), (('w', 9), [[P(0, 40), P(100, 40)]])]}
        out, rep = s.lines(own=own, stray={('w', 7): 'train=no'})
        s.assertEqual(len(out['a']), 2); s.assertEqual(out['a'][1], [[500.0, 540.0], [600.0, 540.0]])   # the mark's, and w9
        s.assertEqual([g[1:] for g in rep["platforms left out, serving no station's riders, one by one (station, way or relation, why)"]],
                      [(('w', 7), 'train=no'), (('w', 8), 'drawn under 20 m long')])

    def test_a_stations_own_area_adds_what_the_mark_does_not_read_once(s):
        s.P['platforms'] = [pl + (('w', i),) for i, pl in enumerate(s.P['platforms'])]
        own = {'a': [(('w', 0), [[P(0, 0), P(100, 0)]]), (('w', 7), [[P(0, 20), P(100, 20)]])]}
        out, rep = s.lines(own=own)
        s.assertEqual(len(out['a']), 2); s.assertEqual(out['a'][1], [[500.0, 520.0], [600.0, 520.0]])
        s.assertEqual(rep["platform lines: from the station's own stop area alone"], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class NotOpen(unittest.TestCase):
    def test_entrance_dead(s):
        d = paths.entrance_dead
        s.assertEqual(d({'railway': 'train_station_entrance', 'construction:railway': 'subway_entrance'}), 'construction:railway=subway_entrance')
        s.assertIsNone(d({'railway': 'subway_entrance', 'construction:railway': 'subway_entrance'}))   # built, the prefix left over
        s.assertEqual(d({'railway': 'proposed', 'proposed': 'subway_entrance'}), 'railway=proposed')
        s.assertIsNone(d({'railway': 'proposed', 'proposed': 'station', 'name': 'Mulgrave'}))   # a station, not an entrance
        s.assertEqual(d({'was:railway': 'subway_entrance'}), 'was:railway=subway_entrance')
        s.assertEqual(d({'disused:entrance': 'main'}), 'disused:entrance=main')
        s.assertIsNone(d({'railway': 'subway_entrance', 'entrance': 'main'}))

    def test_left_out_whoever_lists_it_and_no_node_on_it(s):
        entries = [station('M', 'Martin Place Station', 0, 10, [(0, 0), (100, 0)])]
        keys = np.array([1, 2, 3], np.int64); xy = np.array([P(0, 0), P(100, 0), P(102, 0)], float); kind = np.array(['station', 'station', None], dtype=object)
        dead = [(*P(100, 0), 14244763943, 'construction:railway=subway_entrance', 'Tunnel')]
        with quiet(): rows, rep, _ = paths.place_stations(entries, keys, xy, kind, {}, dead=dead)
        s.assertEqual(rows[0]['nodes'], [1]); s.assertEqual(rep['entrances left out: the map tags them not open'], 1)
        entries[0]['entrances'][1] = ll(103, 4)   # S's entrance 5 m off it: kept, but neither node within 3.5 m of it taken
        with quiet(): rows, rep, _ = paths.place_stations(entries, keys, xy, kind, {}, dead=dead)
        s.assertEqual(rows[0]['nodes'], [1])

    def test_rail_platform(s):
        r = paths.is_rail_platform
        s.assertTrue(r({'railway': 'platform', 'train': 'yes'})); s.assertTrue(r({'public_transport': 'platform', 'subway': 'yes'}))
        s.assertFalse(r({'railway': 'platform', 'light_rail': 'yes'})); s.assertFalse(r({'public_transport': 'platform', 'highway': 'bus_stop', 'bus': 'yes'}))
        s.assertFalse(r({'railway': 'platform', 'tram': 'yes'})); s.assertFalse(r({'public_transport': 'platform'}))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class AreaDoors(unittest.TestCase):
    """Wynyard at (0, 10), S listing its entrance at (0, 0), node 1 on it. Its stop area also holds entrances 101 at (200, 0),
    reached along the map's way 101 - 102 (200, 20) - 103 (230, 20), node 2 at (230, 20); and 104 at (400, 0), on no way."""
    def setUp(s):
        from scipy.spatial import cKDTree  # noqa: F401
        s.entries = [station('W', 'Wynyard Station', 0, 10, [(0, 0)])]
        s.areas = [(9, ['Wynyard'], {'train'}, [P(0, 0), P(200, 0), P(400, 0)], [100, 101, 104], [])]
        s.keys = np.array([1, 2], np.int64); s.xy = np.array([P(0, 0), P(230, 20)], float)
        pos = {101: P(200, 0), 102: P(200, 20), 103: P(230, 20)}
        s.ways = ({101: [(102, 20.0)], 102: [(101, 20.0), (103, 30.0)], 103: [(102, 30.0)]}, pos)
        s.rows = [{'id': 'W', 'nodes': [1]}]; s.at = [('station', [0])]

    def test_door_along(s):
        from scipy.spatial import cKDTree
        adj, pos = s.ways
        s.assertEqual(paths.door_along(101, adj, pos, cKDTree(s.xy)), (1, 50.0, [101, 102, 103]))
        s.assertIsNone(paths.door_along(101, adj, pos, cKDTree(s.xy), reach=40.0))
        s.assertIsNone(paths.door_along(101, adj, pos, cKDTree(s.xy), ok=lambda j: j != 1))

    def test_added_where_its_way_meets_the_network(s):
        own = paths.area_owners(s.areas, s.entries); s.assertEqual(own, ['W'])
        with quiet(): rep = paths.area_doors(s.entries, s.rows, s.at, s.keys, s.xy, s.areas, own, ways=s.ways)
        s.assertEqual(s.rows[0]['nodes'], [1, 2]); s.assertEqual(s.at[0], ('station', [0, 1]))
        r = rep["stations' own stop areas' entrances S lacks"]
        s.assertEqual(r["stop areas' entrances S lacks: added as doors"], 1)
        s.assertEqual(r["stop areas' entrances S lacks: no walking node along the map's ways (a corridor's, or none)"], 1)
        one = rep["stations' own stop areas' entrances S lacks, one by one"]
        s.assertEqual([(d['entrance'], d['node'], d.get('m')) for d in one], [('n101', 2, 50.0), ('n104', None, None)])

    def test_not_an_entrance_on_a_corridor_alone(s):
        own = paths.area_owners(s.areas, s.entries)
        with quiet(): rep = paths.area_doors(s.entries, s.rows, s.at, s.keys, s.xy, s.areas, own, ways=s.ways + ({101},))
        s.assertEqual(s.rows[0]['nodes'], [1])
        s.assertEqual(rep["stations' own stop areas' entrances S lacks"]["stop areas' entrances S lacks: on a corridor alone, not added"], 1)

    def test_not_a_door_with_entrance_alone_and_no_role(s):   # Macarthur's lifts: entrance=yes, no railway tag, no role
        s.areas[0] = s.areas[0][:6] + ({100, 104},)
        own = paths.area_owners(s.areas, s.entries)
        with quiet(): rep = paths.area_doors(s.entries, s.rows, s.at, s.keys, s.xy, s.areas, own, ways=s.ways)
        s.assertEqual(s.rows[0]['nodes'], [1])
        s.assertEqual(rep["stations' own stop areas' entrances S lacks"]["stop areas' entrances S lacks: a door with entrance=* alone and no entrance's role, not added"], 1)

    def test_never_a_node_a_paid_side_cuts_off(s):
        own = paths.area_owners(s.areas, s.entries)
        with quiet(): paths.area_doors(s.entries, s.rows, s.at, s.keys, s.xy, s.areas, own, ways=s.ways, avoid=np.array([False, True]))
        s.assertEqual(s.rows[0]['nodes'], [1])

    def test_an_area_of_platforms_alone_placed_by_them(s):
        areas = [(9, ['Wynyard'], {'train'}, [], [], [('w', 5)])]
        s.assertEqual(paths.area_owners(areas, s.entries), [None])
        s.assertEqual(paths.area_owners(areas, s.entries, {9: P(0, 30)}), ['W'])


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
