"""PAID_MARK (tools/bake/paths.py, 11 December 2026): byte 2's bit 7, "inside a station's fare gates", on made-up links.

Alpha is closed by its gates: its platform's footway, the steps up from it and the bake's join between them are its paid side;
the concourse that passes the gate, and the sidewalk beyond, are not. A footway open to bicycles on its platform is never
marked. Beta is open: a footbridge across the line, drawn through its platform's outline at its level, reaches the street,
so its paid side is the platform's own walked ways, and the footbridge is not one of them though it starts inside the
outline. Gamma is light rail's, and has none. Then the doors: a station's node on Alpha's platform walks out to the
concourse, or is dropped where the station keeps another; a stop never takes a node there; push_gaps opens no paid link.
Needs numpy, shapely and scipy (the bake's Python)."""
import os, sys, tempfile, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, box
    import scipy  # noqa: F401
    import paths, ptile
except ImportError:
    paths = None

O = 500.0   # every point 500 m east and north of the tile's corner, so all of it lies in tile 0_0


def P(x, y): return (x + O, y + O)


def made_up():
    road, links = [], []
    def way(oid, hw, t=None, name=''):
        road.append((LineString([P(0, 0), P(1, 1)]), 8, False, False, False, '0', name, '', '', '', '', '', hw, '', '', {}, (oid, dict(t or {}))))
    def L(i, kind, src, pts, ends, ride=False):
        links.append(dict(id=i, kind=kind, walk=True, ride=ride, mapped=2 if src[0] == 'w' else 0, src=src, ends=list(ends), nodes=[None, None],
                          line=[(x + O, 0.0, -(y + O)) for x, y in pts]))
    # Alpha: a platform 100 m by 8 m, its footway along it, steps up to a concourse that passes a gate, a sidewalk beyond
    way(1, 'footway'); way(2, 'steps'); way(3, 'footway'); way(4, 'footway', {'footway': 'sidewalk'}); way(5, 'footway', {'bicycle': 'yes'})
    L(1, 'path', ('w', 1), [(10, 4), (50, 4)], (11, 12)); L(2, 'path', ('w', 1), [(50, 4), (90, 4)], (12, 13))
    L(3, 'steps', ('w', 2), [(90, 4), (110, 4)], (13, 14)); L(4, 'path', ('w', 3), [(110, 4), (150, 4)], (14, 15))
    L(5, 'footpath', ('w', 4), [(150, 4), (150, 60)], (15, 16)); L(6, 'path', ('l', 7), [(50, 4), (70, 6), (90, 4)], (12, 13))
    L(7, 'shared', ('w', 5), [(10, 4), (10, 7)], (11, 17), ride=True)
    # Beta, 100 m north: a platform at level 0, its footway, and a footbridge from it across the line to a sidewalk
    way(10, 'footway', {'level': '0'}); way(11, 'footway', {'level': '0'}); way(12, 'footway', {'footway': 'sidewalk'})
    road[-2] = (LineString([P(50, 104), P(50, 90)]),) + road[-2][1:]   # the footbridge's own line, which crosses the track
    L(10, 'path', ('w', 10), [(10, 104), (50, 104)], (21, 22)); L(11, 'path', ('w', 10), [(50, 104), (90, 104)], (22, 23))
    L(12, 'path', ('w', 11), [(50, 104), (50, 90)], (22, 24)); L(13, 'footpath', ('w', 12), [(50, 90), (150, 90)], (24, 25))
    L(14, 'footpath', ('w', 4), [(150, 60), (150, 90)], (16, 25))
    # Gamma: light rail's platform, with a footway on it
    way(20, 'footway'); L(20, 'path', ('w', 20), [(210, 4), (290, 4)], (31, 32)); L(21, 'footpath', ('w', 4), [(290, 4), (290, 60)], (32, 33))
    S = dict(road=road, RAIL=[(LineString([P(-50, 97), P(250, 97)]), 'rail', '0'), (LineString([P(-50, -3), P(250, -3)]), 'rail', '0')],
             PAID=dict(gates=[(*P(130, 4), None)], gate_lines=[], stations=[], platforms=[
                 (box(*P(0, 0), *P(100, 8)), None, 'Alpha', False, True, False),
                 (box(*P(0, 100), *P(100, 108)), '0', 'Beta', False, True, False),
                 (box(*P(200, 0), *P(300, 8)), None, 'Gamma', True, True, False)]))
    return S, {(0, 0): links}


def by_id(tiles): return {L['id']: L for ls in tiles.values() for L in ls}


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PaidMark(unittest.TestCase):
    def setUp(s):
        s.S, s.tiles = made_up(); paths.S = s.S
        with mock.patch.object(paths, 'log', lambda *a: None): s.rep = paths.paid_mark(s.tiles)
        s.L = by_id(s.tiles)

    def test_the_bake_has_it_on(s): s.assertTrue(paths.PAID_MARK)

    def test_a_station_closed_by_its_gates(s):
        s.assertEqual({i for i in (1, 2, 3, 4, 5, 6, 7) if s.L[i]['paid']}, {1, 2, 3, 6})   # not the gate's link, the sidewalk or the riding link
        s.assertEqual(s.rep['marked: the bake\'s, inside'], 1); s.assertEqual(s.rep['riding links on a paid side, not marked'], 1)

    def test_an_open_station_is_its_platform_and_not_the_footbridge(s):
        s.assertEqual({i for i in (10, 11, 12, 13) if s.L[i]['paid']}, {10, 11})
        s.assertEqual(s.rep['seeds left out: a way across the line'], 1); s.assertEqual(s.rep['platforms: street'], 1)

    def test_light_rail_has_none(s):
        s.assertFalse(s.L[20]['paid']); s.assertEqual(s.rep['platforms of light rail, left out'], 1)

    def test_packed_and_read_back(s):
        with tempfile.TemporaryDirectory() as d:
            ptile.pack(os.path.join(d, '0_0.bin'), 0, 0, s.tiles[(0, 0)])
            got = {L['id']: L.get('paid', False) for L in ptile.unpack(os.path.join(d, '0_0.bin.gz'))}
            ends = paths._walk_ends(os.path.join(d, '0_0.bin.gz'))
        s.assertEqual(got, {i: L['paid'] for i, L in s.L.items()})
        keys, xy, kind = paths.walk_nodes({0: ends}); X0, _ = paths.paid_cut({0: ends}, len(keys))
        keys1, _, _ = paths.walk_nodes(s.tiles); X1, _ = paths.paid_cut(s.tiles, len(keys1))
        s.assertEqual(list(keys), list(keys1)); s.assertEqual(X0.tolist(), X1.tolist())   # the stations command sees what the bake saw

    def test_push_gaps_opens_no_paid_link(s):   # 10 m of walk between two cycleways: opened, unless it is paid
        def L(i, ride, pts, ends, paid=False):
            k = 'cycleway' if ride else 'path'
            return dict(id=i, kind=k, walk=not ride, ride=ride, mapped=2, ends=list(ends), nodes=[None, None], paid=paid,
                        line=np.array([(x, 0.0, -y) for x, y in pts]), rideWeek=paths.week('ride', k, 0, ride))
        for paid in (False, True):
            links = [L(1, True, [(0, 0), (10, 0)], (1, 2)), L(2, False, [(10, 0), (20, 0)], (2, 3), paid), L(3, True, [(20, 0), (30, 0)], (3, 4))]
            with mock.patch.object(paths, 'log', lambda *a: None): paths.push_gaps({(0, 0): links})
            s.assertEqual(links[1]['ride'], not paid, paid)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PaidDoors(unittest.TestCase):
    def setUp(s):
        s.S, s.tiles = made_up(); paths.S = s.S
        with mock.patch.object(paths, 'log', lambda *a: None):
            paths.paid_mark(s.tiles)
            s.keys, s.xy, s.kind = paths.walk_nodes(s.tiles); s.X, s.G = paths.paid_cut(s.tiles, len(s.keys))

    def entry(s, kind, x, y, entrances=()):
        import geo
        ll = lambda x, y: dict(zip(('lon', 'lat'), (float(v) for v in geo.inv(*P(x, y)))))
        return dict(id=f'{kind}{x}_{y}', kind=kind, feeds=[], entrances=[ll(*e) for e in entrances], **ll(x, y))

    def place(s, es):
        with mock.patch.object(paths, 'log', lambda *a: None):
            rows, _, at = paths.place_stations(es, s.keys, s.xy, s.kind, {}, avoid=s.X)
            rep = paths.paid_doors(es, rows, at, s.keys, s.xy, s.X, s.G)
        return rows, at, rep[next(k for k in rep if k.endswith('one by one'))]

    def test_cut_off(s):
        k = {int(a): bool(x) for a, x in zip(s.keys, s.X)}
        s.assertTrue(k[11] and k[12] and k[13] and k[17])   # Alpha's platform and the riding link's far end
        s.assertFalse(k[14] or k[15] or k[22] or k[24])   # the concourse beyond the steps, the street; Beta's platform reaches it

    def test_a_door_on_the_platform_walks_out(s):
        rows, at, done = s.place([s.entry('station', 10, 4, [(10, 4)])])
        s.assertEqual(rows[0]['nodes'], [14]); s.assertEqual(done[0]['how'], 'moved'); s.assertAlmostEqual(done[0]['m'], 100.0, delta=0.1)

    def test_dropped_where_the_station_keeps_another(s):
        with mock.patch.object(paths, 'PAID_DOOR_MOVE', 50.0):
            rows, at, done = s.place([s.entry('station', 10, 4, [(10, 4), (150, 4)]), s.entry('station', 11, 4, [(10, 4)])])
        s.assertEqual(rows[0]['nodes'], [15]); s.assertTrue(done[0]['how'].startswith('dropped'))
        s.assertEqual(rows[1]['nodes'], [14]); s.assertTrue(done[1]['how'].startswith('moved beyond'))   # no other: it walks out

    def test_a_stop_never_takes_a_paid_node(s):
        rows, _, _ = s.place([s.entry('stop', 98, 4)])
        s.assertEqual(rows[0]['nodes'], [14])   # node 13 is nearer, on the platform
        with mock.patch.object(paths, 'log', lambda *a: None):
            free = paths.place_stations([s.entry('stop', 98, 4)], s.keys, s.xy, s.kind, {})[0]
        s.assertEqual(free[0]['nodes'], [13])


if __name__ == '__main__':
    unittest.main()
