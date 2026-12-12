"""Rule 1 (ONE_SIDED, city17) and its dead ends joined across the road (ONE_ACROSS, city18) on a made-up street: a residential
road east along y = 0, 9 m wide, tagged sidewalk:left=no (its north side) and sidewalk:right=separate, with a mapped footway
6.5 m south of it, and a path from a house to the north that ends 1 m short of the north kerb. The north edge is walked
before the rule. Without ONE_ACROSS the rule keeps it, as the path's end would be a dead end and the joiner lays no join
across a street's carriageway; with it, the edge goes and the path's end is joined across the road to the footway, as an
unmarked crossing (src 'y'). Needs numpy, shapely and scipy (the bake's Python)."""
import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    from shapely.geometry import LineString, box
    import scipy  # noqa: F401
    import paths
except ImportError:
    paths = None


def made_up():
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    way(1, [(-200, 0), (0, 0), (200, 0)], 5, 'residential', {'sidewalk:left': 'no', 'sidewalk:right': 'separate'})
    way(2, [(-190, -6.5), (190, -6.5)], 8, 'footway', {'footway': 'sidewalk'})
    way(3, [(10, 40), (10, 20), (10, 5.5)], 8, 'footway')     # a house's path, ending 1 m north of the north kerb
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=['residential'],
                LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def build(one, across):
    paths.S = made_up(); was = paths.ONE_SIDED, paths.ONE_ACROSS
    paths.ONE_SIDED, paths.ONE_ACROSS = one, across
    try: return paths.build()
    finally: paths.ONE_SIDED, paths.ONE_ACROSS = was


def north_edge_walked(net):   # metres of walking riding lines of the road on its north side
    return sum(float(np.hypot(*np.diff(np.asarray(L.c)[:, :2], axis=0).T).sum()) for L in net.lines
               if L.src[0] == 'r' and L.a['walk'] and np.asarray(L.c)[:, 1].mean() > 1.0)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class OneSided(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.off, c.kept, c.on = build(False, False), build(True, False), build(True, True)

    def test_before_the_rule_the_north_edge_is_walked(s): s.assertGreater(north_edge_walked(s.off), 300.0)

    def test_without_across_the_side_is_kept_for_its_dead_end(s):
        s.assertGreater(north_edge_walked(s.kept), 300.0)
        s.assertIn('a dead end without it', [k[2] for k in s.kept.report['one sided']['kept']])

    def test_with_across_the_side_goes(s):
        s.assertLess(north_edge_walked(s.on), 1.0)
        s.assertEqual(len(s.on.report['one sided']['dropped']), 1)

    def test_the_paths_end_is_joined_across_to_the_footway(s):
        ys = [np.round(np.asarray(L.c)[:, :2], 1).tolist() for L in s.on.lines if L.src[0] == 'y' and L.a['walk']]
        s.assertEqual(len(ys), 1)
        (x0, y0), (x1, y1) = ys[0][0], ys[0][-1]
        s.assertAlmostEqual(y1, -6.5, places=1); s.assertGreater(y0, 4.4)                 # from the north kerb to the footway
        s.assertGreaterEqual(abs(np.degrees(np.arctan2(y1 - y0, x1 - x0))), 60.0)         # across, 60 degrees or more
        s.assertTrue(all(L.a['kind'] == 'crossing' for L in s.on.lines if L.src[0] == 'y'))

    def test_on_in_the_bake(s): s.assertTrue(paths.ONE_ACROSS)


if __name__ == '__main__': unittest.main()
