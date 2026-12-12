"""`paths.feat_links`'s road beside (section f, city17) on made-up streets: a primary road along y = 0, 12 m wide (kerbs at
y = +-6), and a residential street along y = 24, 8 m wide (its south kerb at y = 20). A footpath along y = 16 lies 10 m from
the primary road's kerb and 4 m from the residential street's: the busiest road within FEAT_MAIN_NEAR with no building
between is its road (M's walk48: College Street's footpaths), not the nearest. A building between gives it the residential
street; so does a primary road on a viaduct over it (only roads at the link's level count), or one beyond FEAT_MAIN_NEAR.
Needs numpy, shapely and scipy (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely
    from shapely import STRtree
    from shapely.geometry import LineString, box
    import paths
except ImportError:
    paths = None


def set_feat(roads, buildings=()):
    """FEAT as `feat_sources` leaves it, for roads [(points, class, width, tunnel, bridge)] and buildings [polygons]; no
    shops, water, rails, car parks, areas or trees."""
    P = np.array([shapely.buffer(LineString(p), w / 2, cap_style='flat') for p, c, w, tn, br in roads], dtype=object)
    cls = np.array([r[1] for r in roads]); tn = np.array([r[3] for r in roads]); br = np.array([r[4] for r in roads])
    F = paths.FEAT; F.clear()
    F['cw'] = dict(cls=cls, speed=np.zeros(len(roads), int), lanes=np.zeros(len(roads), int))
    F['cwtree'] = {}
    for t_ in (False, True):
        for b_ in (False, True):
            for sv in (False, True):
                k = np.flatnonzero((tn == t_) & (br == b_) & ((cls <= 5) | sv)); F['cwtree'][(t_, b_, sv)] = (STRtree(P[k]), k)
    F['cwall'] = STRtree(P); F['bld'] = STRtree(np.array(list(buildings), dtype=object)) if buildings else None
    for k in ('shops', 'water', 'rail', 'carparks', 'areas', 'trees', 'trees_all'): F[k] = None


def footpath(y, x0=-40.0, x1=40.0):
    return dict(line=[[x0, 0.0, -y, 0.0], [x1, 0.0, -y, x1 - x0]], width=2.0, kind='footpath', tunnel=False, bridge=False)


PRIMARY = ([(-100, 0), (100, 0)], 2, 12.0, False, False)
RESIDENTIAL = ([(-100, 24), (100, 24)], 5, 8.0, False, False)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class RoadBeside(unittest.TestCase):
    def road(s, roads, y=16.0, buildings=()):
        set_feat(roads, buildings); f, = paths.feat_links([footpath(y)]); return f['road'], f['setback']

    def test_the_busiest_road_within_reach_not_the_nearest(s):
        s.assertEqual(s.road([PRIMARY, RESIDENTIAL]), (2, 10.0))

    def test_a_building_between_gives_the_nearest(s):
        s.assertEqual(s.road([PRIMARY, RESIDENTIAL], buildings=[box(-60, 8, 60, 13)]), (5, 4.0))

    def test_a_viaduct_overhead_does_not_count(s):
        over = ([(-100, 16), (100, 16)], 2, 12.0, False, True)
        s.assertEqual(s.road([over, RESIDENTIAL]), (5, 4.0))

    def test_beyond_reach_the_nearest(s):
        far = ([(-100, -20), (100, -20)], 2, 12.0, False, False)   # its kerb 30 m from the footpath
        s.assertEqual(s.road([far, RESIDENTIAL]), (5, 4.0))

    def test_alone_the_nearest_within_127_m(s):
        far = ([(-100, -60), (100, -60)], 2, 12.0, False, False)
        s.assertEqual(s.road([far]), (2, 70.0))


if __name__ == '__main__': unittest.main()
