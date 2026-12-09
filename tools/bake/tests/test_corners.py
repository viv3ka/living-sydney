"""`paths.lay_streets`'s corners on a made-up T: a secondary road east-west whose footpaths are mapped (sidewalk=separate, a
mapped footway each side, joined across the side street's mouth by a mapped crossing) and a residential side street from the
north with footpaths of the bake's. No other arm has a footpath of the bake's at the junction, so the bake joins the side
street's two sides across its own mouth (CORNER_OWN, on: the bake's way), and that corner lies along the middle of the main
road. With CORNER_OWN off it is not laid: each side stops short of the main road's carriageway and still reaches the mapped
footway, and the side street's implied crossing stands beyond the carriageway, where it stood inside it. Off is not the bake's
way yet: in Sydney it cut 36 pieces from the main walking piece where the other street is walked on its edges (n15). Needs
numpy, shapely and scipy (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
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

AREA_ORDER = ['residential', 'park']
MAIN_W = 12.0


def made_up(main_tags=None):
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    way(1, [(-200, 0), (0, 0), (200, 0)], 3, 'secondary', main_tags or {'sidewalk': 'separate'}, MAIN_W)
    way(2, [(0, 0), (0, 100), (0, 200)], 5, 'residential')
    way(3, [(-190, 9.0), (-9, 9.0)], 8, 'footway', {'footway': 'sidewalk'})
    way(4, [(-9, 9.0), (9, 9.0)], 8, 'footway', {'footway': 'crossing', 'crossing': 'unmarked'})
    way(5, [(9, 9.0), (190, 9.0)], 8, 'footway', {'footway': 'sidewalk'})
    way(6, [(-190, -9.0), (190, -9.0)], 8, 'footway', {'footway': 'sidewalk'})
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=AREA_ORDER,
                LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def links(own, main_tags=None):
    paths.S = made_up(main_tags); was = paths.CORNER_OWN; paths.CORNER_OWN = own
    try: return [L for ls in paths.finish(paths.build()).values() for L in ls]
    finally: paths.CORNER_OWN = was


def flat(L): return np.array(L['line'])[:, [0, 2]] * [1, -1]


def in_road(L):   # how much of a walking link of the bake's (not a crossing) lies on the main road's carriageway
    if not L['walk'] or L['mapped'] or L['kind'] == 'crossing': return 0.0
    return float(shapely.length(shapely.intersection(LineString(flat(L)), box(-50, -MAIN_W / 2, 50, MAIN_W / 2))))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class OwnMouth(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.L, c.was = links(False), links(True)

    def test_on_the_corner_lies_along_the_main_road(s):
        s.assertGreater(sum(in_road(L) for L in s.was), 8.0)

    def test_no_footpath_of_the_bakes_on_the_main_roads_carriageway(s):
        s.assertEqual([(L['kind'], round(in_road(L), 1)) for L in s.L if in_road(L) > 0.05], [])

    def test_the_side_streets_footpaths_still_reach_the_mapped_footway(s):
        walk = [L for L in s.L if L['walk']]
        parent = {}
        def find(k):
            while parent.get(k, k) != k: k = parent[k]
            return k
        for L in walk:
            a, b = find(L['ends'][0]), find(L['ends'][1])
            if a != b: parent[a] = b
        side = [L for L in walk if L['src'][0] == 'f']
        mapped = [L for L in walk if L['mapped'] and L['kind'] == 'footpath' and flat(L)[:, 1].max() > 0]
        s.assertEqual({float(flat(L)[:, 0].mean()) > 0 for L in side}, {True, False})   # both sides
        s.assertEqual(len({find(L['ends'][0]) for L in side + mapped}), 1)

    def test_the_side_streets_implied_crossing_stands_off_the_main_road(s):
        x = lambda Ls: [round(float(flat(L)[:, 1].mean()), 1) for L in Ls if L['src'][0] == 'x']
        s.assertLess(max(x(s.was)), MAIN_W / 2)   # on: in the main road's carriageway
        s.assertTrue(x(s.L)); s.assertGreater(min(x(s.L)), MAIN_W / 2)


if __name__ == '__main__': unittest.main()


def corners(Ls): return [L for L in Ls if L['src'][0] == 'c']


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Mapped(unittest.TestCase):
    """CORNER_OWN 'mapped' (measured, not the bake's): the corner is left out where each other arm is walked on mapped
    footways (sidewalk=separate here), and kept where the main road is walked on its edges (sidewalk=no)."""
    @classmethod
    def setUpClass(c):
        c.sep = links('mapped'); c.edge = links('mapped', {'sidewalk': 'no'}); c.edge_on = links(True, {'sidewalk': 'no'})

    def test_left_out_beside_mapped_footways(s):
        s.assertEqual(corners(s.sep), []); s.assertEqual([L for L in s.sep if in_road(L) > 0.05], [])

    def test_kept_where_the_main_road_is_walked_on_its_edges(s):
        s.assertTrue(corners(s.edge_on))
        s.assertEqual(sorted(L['ends'] for L in corners(s.edge)), sorted(L['ends'] for L in corners(s.edge_on)))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Default(unittest.TestCase):
    def test_the_bake_lays_it_still(s):
        s.assertTrue(paths.CORNER_OWN)
