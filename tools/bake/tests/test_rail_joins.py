"""`paths.rail_judge` and `paths.refused_back` (LOOSE_RAIL, KEEP_CUT) on made-up tracks: a loose join across a railway's track on the
ground is refused unless a way is mapped across the track near it, the track is a tram's or light rail in a street, an end
is on a structure, in a station's building or on a level above the ground, its middle is in a building, both its ends are
the bake's own street lines, or it passes under a road bridge with neither end covered. A refused join whose refusal leaves
a station's, stop's or wharf's marked node off the main piece is laid; with KEEP_CUT, so is one refused across a track or
water whose refusal leaves any piece off it. Needs numpy, shapely and scipy (the bake's Python:
.geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, Polygon
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None

TRACK = LineString([(-200.0, 0.0), (200.0, 0.0)])     # east to west through the origin
SEG = LineString([(0.0, -4.0), (0.0, 4.0)])           # the join, north across it


def road(g, c=9, hw='footway', br=False, tn=False, ly='0', oid=0, **tags):
    """An item of S['road'] (osm_extract's layout)."""
    return (g, c, False, br, tn, ly, '', '', '', '', '', '', hw, '', '', {}, (oid, dict(tags)))


def state(kind='rail', roads=(), stations=(), bld=()):
    """A road bridge (in roads) is 8 m wide, as bake.py's ROADS would give it."""
    return dict(RAIL=[(TRACK, kind, '0')], road=list(roads), ROADS=[(r[0], None, None, 8.0) for r in roads if r[3]], STATIONS=list(stations),
                BLD=list(bld), NOWALK=[(TRACK, kind)])


def line(src=('w', 1, 0, 0), z=('g',), **a):
    L = paths.Line([(0.0, -4.0), (0.0, -20.0)], paths.attrs('path', True, False, 2, **a), z, src); return L


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy')
class RailJudge(unittest.TestCase):
    def setUp(self): self.S = paths.S

    def tearDown(self): paths.S = self.S

    def judge(self, L=None, T=None, **kw):
        paths.S = state(**kw); j = paths.rail_judge(paths.Net())
        return j(SEG, L or line(src=('w', 1, 0, 0)), T or line(src=('w', 2, 0, 0))), j.n

    def test_the_rest_refused(self):
        no, n = self.judge(roads=[road(LineString([(0, -4), (0, -20)]), oid=1), road(LineString([(0, 4), (0, 20)]), oid=2)])
        self.assertEqual(no, 'the rest'); self.assertEqual(n['the rest: refused'], 1)

    def test_a_mapped_crossing_near(self):
        ok, n = self.judge(roads=[road(LineString([(3.0, -10), (3.0, 10)]), oid=9)])   # a footway across the track 3 m off
        self.assertIsNone(ok); self.assertEqual(n['a mapped crossing'], 1)
        no, _ = self.judge(roads=[road(LineString([(8.0, -10), (8.0, 10)]), oid=9)])   # 8 m off: not this join's crossing
        self.assertEqual(no, 'the rest')

    def test_a_tram_and_light_rail_in_a_street(self):
        self.assertIsNone(self.judge(kind='tram')[0])
        street = road(LineString([(-100, 6.0), (100, 6.0)]), c=4, hw='tertiary', oid=7)   # along the track, 6 m off
        self.assertIsNone(self.judge(kind='light_rail', roads=[street])[0])
        self.assertEqual(self.judge(kind='light_rail')[0], 'the rest')   # light rail in its own corridor

    def test_an_end_on_a_structure(self):
        self.assertIsNone(self.judge(L=line(bridge=True))[0])
        self.assertIsNone(self.judge(L=line(z=('d', 0, 0.05)))[0])
        on1 = road(LineString([(0, -4), (0, -20)]), oid=1, ly='1')   # a footbridge's way on layer 1 over a track on layer 0
        self.assertIsNone(self.judge(roads=[on1])[0])

    def test_an_end_in_a_station_building(self):
        hall = Polygon([(-10, -10), (10, -10), (10, -2), (-10, -2)])   # the loose end at (0, -4) stands in it
        ok, n = self.judge(stations=[hall]); self.assertIsNone(ok); self.assertEqual(n["an end in a station's building"], 1)

    def test_levels(self):
        below = road(LineString([(0, -4), (0, -20)]), oid=1, level='-1')
        self.assertEqual(self.judge(roads=[below])[0], 'level below ground')
        above = road(LineString([(0, -4), (0, -20)]), oid=1, level='1')
        self.assertIsNone(self.judge(roads=[above])[0])

    def test_middle_in_a_building(self):
        concourse = Polygon([(-5, -1), (5, -1), (5, 1), (-5, 1)])
        ok, n = self.judge(bld=[concourse]); self.assertIsNone(ok); self.assertEqual(n['the rest: kept, its middle in a building'], 1)

    def test_own_street_lines(self):
        ok, n = self.judge(L=line(src=('f', 5, 1, 0)), T=line(src=('x', 5, 6, 0)))
        self.assertIsNone(ok); self.assertEqual(n["the rest: kept, the bake's own street lines"], 1)
        self.assertEqual(self.judge(L=line(src=('f', 5, 1, 0)))[0], 'the rest')   # one end a mapped path

    def test_under_a_road_bridge(self):
        h = 4.0
        def deck(x): return road(LineString([(x, -50), (x, 50)]), c=4, hw='tertiary', br=True, oid=3)
        ok, n = self.judge(roads=[deck(-h - 2.0)])   # its edge 2 m from where the join crosses the track
        self.assertIsNone(ok); self.assertEqual(n['the rest: kept, under a road bridge'], 1)
        self.assertEqual(self.judge(roads=[deck(-h - 4.0)])[0], 'the rest')   # 4 m
        roofed = road(LineString([(0, -4), (0, -20)]), oid=1, covered='yes')   # an end covered: a platform's roof
        self.assertEqual(self.judge(roads=[deck(-h - 2.0), roofed])[0], 'the rest')


def station_net(marked):
    """The main piece (1 km along y = -10), a footpath from it to the track's south side, and beyond the track a 100 m path
    with a stop at its far end (marked or not); the refused join between them across the track."""
    net = paths.Net()
    net.add([(-500.0, -10.0), (500.0, -10.0)], paths.attrs('footpath', True, False, 2), ('g',), ('w', 1, 0, 0))
    net.add([(0.0, -10.0), (0.0, -4.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 2, 0, 0)); net.split(0, (0.0, -10.0))
    net.add([(-50.0, 4.0), (50.0, 4.0)], paths.attrs('path', True, False, 2), ('g',), ('w', 3, 0, 0))
    if marked: net.kind_at[paths.vk(50.0, 4.0)] = 'stop'
    net.rail_refused = [((0.0, -4.0), (0.0, 4.0), 'g', net.lines[1], 'the rest')]
    return net


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy')
class RailStations(unittest.TestCase):
    def setUp(self): self.keep = paths.KEEP_CUT; paths.KEEP_CUT = False
    def tearDown(self): paths.KEEP_CUT = self.keep

    def test_kept_for_a_stop(self):
        net = station_net(True); out, cut = paths.refused_back(net, paths.WalkGraph(net))
        self.assertEqual(len(out), 1); self.assertEqual(cut, []); self.assertEqual(net.stats['loose joins across a track kept for a station'], 1)
        new = [L for L in net.lines if L.src[0] == 'l']
        self.assertEqual(len(new), 1); self.assertEqual([tuple(p) for p in new[0].c], [(0.0, -4.0), (0.0, 4.0)])
        self.assertEqual(len(net.lines[2].splits), 1)   # the path beyond is cut where the join meets it

    def test_refused_where_no_stop_is_cut_off(self):
        net = station_net(False); self.assertEqual(paths.refused_back(net, paths.WalkGraph(net)), ([], []))
        self.assertFalse(any(L.src[0] == 'l' for L in net.lines))

    def test_with_keep_cut_any_piece_cut_off_keeps_its_join(self):
        paths.KEEP_CUT = True
        net = station_net(False); out, cut = paths.refused_back(net, paths.WalkGraph(net))
        self.assertEqual(out, []); self.assertEqual([w for _, w in cut], ['the rest'])
        self.assertEqual(sum(L.src[0] == 'l' for L in net.lines), 1)
        net = station_net(True); out, cut = paths.refused_back(net, paths.WalkGraph(net))   # a stop's: laid once, for the stop
        self.assertEqual((len(out), cut), (1, [])); self.assertEqual(sum(L.src[0] == 'l' for L in net.lines), 1)

    def test_with_keep_cut_a_join_refused_across_water(self):
        paths.KEEP_CUT = True
        net = station_net(False); net.wet_refused, net.rail_refused = [r[:4] + ('water',) for r in net.rail_refused], []
        out, cut = paths.refused_back(net, paths.WalkGraph(net)); self.assertEqual([w for _, w in cut], ['water'])


if __name__ == '__main__':
    unittest.main()
