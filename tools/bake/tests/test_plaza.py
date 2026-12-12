"""`paths.plaza_spines` (PLAZA_SPINE, on in the bake since round 17): a pedestrian area 40 m by 20 m, a footway reaching each of its
short ends, and the only other way between them 560 m round. Its middle (`spine_graph`: the long axis, the corners' spurs
pruned) is laid and joined to the two footways' ends, so the walk across is 40 m. Where a footway is mapped down its middle the
middle is laid only beyond it, its ends taken onto it. Left out where the area's level differs from the ways that meet it,
or it is on a bridge; `plaza_tags` reads those tags from the extract. Needs numpy, shapely and scipy (the bake's Python:
.geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely.geometry import LineString, box
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None


def made_up(tags=None, mid=False):
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or 1.8, False, 0, False, 2, '', False))
    way(1, [(-100, 0), (-20, 0)], 8, 'footway'); way(2, [(20, 0), (100, 0)], 8, 'footway')
    way(3, [(-100, 0), (-100, 100), (100, 100), (100, 0)], 8, 'footway')
    if mid: way(4, [(-8, 0), (8, 0)], 8, 'footway')   # a footway mapped down the middle, reaching neither end
    P = box(-20, -10, 20, 10); CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(P, 'plaza'), (box(-300, -300, 300, 300), 'residential')],
                area_order=['residential', 'plaza'], LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                PLAZA_TAGS=[(P, dict(tags or {}), 1, True)],
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def run(tags=None, on=True, mid=False):
    paths.S = made_up(tags, mid); was = paths.PLAZA_SPINE; paths.PLAZA_SPINE = on
    try: net = paths.build(); return net, [L for L in net.lines if L.src[0] == 'p']
    finally: paths.PLAZA_SPINE = was


def ends(L): return sorted([tuple(float(v) for v in np.round(L.c[0][:2], 1)), tuple(float(v) for v in np.round(L.c[-1][:2], 1))])


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Spine(unittest.TestCase):
    def test_the_middle_of_a_rectangle_is_its_long_axis(s):
        V, ed = paths.spine_graph(box(-20, -10, 20, 10))
        used = {v for a, b, _ in ed for v in (a, b)}
        s.assertTrue(np.all(np.abs(V[sorted(used)][:, 1]) < 0.01))   # no corner spurs left
        s.assertAlmostEqual(sum(ln for *_, ln in ed), 20.0, 0)

    def test_laid_and_joined_to_both_footways(s):
        net, P = run()
        mid = [L for L in P if L.src[2] == 13]; join = [L for L in P if L.src[2] == 14]
        s.assertEqual([ends(L) for L in mid], [[(-10.0, 0.0), (10.0, 0.0)]])
        s.assertEqual(sorted(ends(L) for L in join), [[(-20.0, 0.0), (-10.0, 0.0)], [(10.0, 0.0), (20.0, 0.0)]])
        s.assertTrue(all(L.a['walk'] and L.a['kind'] == 'mall' for L in P))
        s.assertEqual(len(net.report['spines']['laid']), 1)

    def test_left_out_at_another_level_or_on_a_bridge(s):
        net, P = run({'level': '1'}); s.assertEqual(P, []); s.assertEqual(dict(net.report['spines']['out']), {'at another level than a way that meets it': 1})
        net, P = run({'bridge': 'yes'}); s.assertEqual(P, []); s.assertEqual(dict(net.report['spines']['out']), {'on a bridge or deck': 1})
        net, P = run({'level': '0'}); s.assertTrue(P)

    def test_not_laid_along_a_footway_mapped_down_the_middle(s):
        net, P = run(mid=True)
        mid = [L for L in P if L.src[2] == 13]
        s.assertEqual(sorted(ends(L) for L in mid), [[(-10.0, 0.0), (-8.0, 0.0)], [(8.0, 0.0), (10.0, 0.0)]])
        g = paths.WalkGraph(net); XY = np.asarray(g.XY); a, b = (int(np.argmin(np.hypot(*(XY - q).T))) for q in ((-20.0, 0.0), (20.0, 0.0)))
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        live = [k for k in range(len(g.A)) if k not in g.gone]
        M = coo_matrix(([g.LEN[k] for k in live], ([g.A[k] for k in live], [g.B[k] for k in live])), shape=(g.nn, g.nn))
        s.assertAlmostEqual(float(dijkstra(M, directed=False, indices=[a])[0, b]), 40.0, 0)

    def test_off_nothing(s):
        net, P = run(on=False); s.assertEqual(P, [])

    def test_the_bake_has_it_on(s): s.assertTrue(paths.PLAZA_SPINE)

    def test_the_areas_tags_are_read_from_the_extract(s):
        """Three closed ways 10 m square: a pedestrian area on a bridge, a square, and a footway with no area=yes (a ring
        of footway, not an area); the first two are read, with the tags that say where they stand."""
        try: import osmium
        except ImportError: s.skipTest('needs osmium')
        import geo
        GEO = tempfile.mkdtemp(); os.makedirs(os.path.join(GEO, 'osm'))
        lon0, lat0 = geo.inv(0.0, 0.0); d = 0.0001
        with osmium.SimpleWriter(os.path.join(GEO, 'osm', 'city.osm.pbf')) as w:
            for k, (x, y) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)] * 3):
                b = 3 * (k // 4); w.add_node(osmium.osm.mutable.Node(id=k + 1, location=(lon0 + (x + b) * d, lat0 + y * d)))
            for i, tags in enumerate([{'highway': 'pedestrian', 'area': 'yes', 'bridge': 'yes', 'layer': '1', 'surface': 'paved'},
                                      {'place': 'square', 'name': 'A'}, {'highway': 'footway'}]):
                n = [4 * i + 1, 4 * i + 2, 4 * i + 3, 4 * i + 4]
                w.add_way(osmium.osm.mutable.Way(id=10 + i, nodes=n + n[:1], tags=tags))
        T = sorted(paths.plaza_tags(GEO), key=lambda t: t[2])
        s.assertEqual([(t[2], t[3]) for t in T], [(10, True), (11, True)])
        s.assertEqual(T[0][1], {'highway': 'pedestrian', 'area': 'yes', 'bridge': 'yes', 'layer': '1'})
        s.assertEqual(T[1][1], {'place': 'square', 'name': 'A'})
        s.assertTrue(all(50 < t[0].area < 200 for t in T))   # in the bake's metres
        s.assertEqual(paths.plaza_tags(tempfile.mkdtemp()), [])   # no extract


if __name__ == '__main__': unittest.main()
