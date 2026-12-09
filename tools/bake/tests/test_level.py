"""`paths.LEVEL_BURIED` (off in the bake, measured): a residential street east-west, its footpaths the bake's own, and an indoor
footway tagged level=-3 (no tunnel tag) running north-south under it, as an underground station's passage is mapped. Off, the
passage is laid on the ground and the street's footpaths are noded with it where they cross; on, it is laid as in a tunnel,
drawn with the tunnel flag, and meets nothing at the street. `below` reads the level tag. Needs numpy, shapely and scipy (the
bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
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


def made_up():
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    way(1, [(-200, 0), (0, 0), (200, 0)], 5, 'residential')
    way(2, [(0, -40), (0, 40)], 8, 'footway', {'indoor': 'yes', 'level': '-3'})
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=['residential'],
                LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def lines(on):
    paths.S = made_up(); was = paths.LEVEL_BURIED; paths.LEVEL_BURIED = on
    try: return paths.build().lines
    finally: paths.LEVEL_BURIED = was


def met(Ls):
    """The points where the passage (way 2) and a footpath of the bake's are cut to meet (their split points)."""
    cuts = lambda L: {(round(p[0], 2), round(p[1], 2)) for _, p in L.splits}
    P = set().union(*[cuts(L) for L in Ls if L.src[0] == 'w' and L.src[1] == 2])
    return sorted(P & set().union(*[cuts(L) for L in Ls if L.src[0] == 'f']))


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Level(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.off, c.on = lines(False), lines(True)

    def test_below(s):
        s.assertTrue(paths.below({'level': '-3'})); s.assertTrue(paths.below({'level': '-2;-1'}))
        s.assertFalse(paths.below({'level': '-1;0'})); s.assertFalse(paths.below({'level': '0'})); s.assertFalse(paths.below({}))
        s.assertFalse(paths.below({'level': 'B1'}))

    def test_off_noded_with_the_footpaths(s):
        s.assertEqual(len(met(s.off)), 2)
        s.assertTrue(all(L.z[0] == 'g' for L in s.off if L.src[0] == 'w' and L.src[1] == 2))

    def test_on_laid_as_in_a_tunnel(s):
        P = [L for L in s.on if L.src[0] == 'w' and L.src[1] == 2]
        s.assertTrue(P); s.assertTrue(all(L.z[0] == 't' and L.a['tunnel'] for L in P))
        s.assertEqual(met(s.on), [])

    def test_the_bake_leaves_it_off(s): s.assertFalse(paths.LEVEL_BURIED)


if __name__ == '__main__': unittest.main()
