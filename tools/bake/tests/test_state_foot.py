"""`paths.state_kinds` on mapped cycleways the State's bicycle network calls a shared path: one tagged foot=no (the Chalmers
Street Cycleway, Surry Hills) stays a cycleway closed to walkers and is counted as kept; one with no foot tag becomes a shared
path open to walkers, as before; one with access=private, bicycle=designated and no foot tag stays closed; one with foot=yes was open already.
Needs numpy and shapely (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, pickle, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely  # noqa: F401
    import paths
except ImportError:
    paths = None

TAGS = [{'highway': 'cycleway', 'foot': 'no'}, {'highway': 'cycleway'}, {'highway': 'cycleway', 'access': 'private', 'bicycle': 'designated'},
        {'highway': 'cycleway', 'foot': 'yes', 'bicycle': 'designated'}]


@unittest.skipIf(paths is None, 'needs numpy and shapely')
class StateShared(unittest.TestCase):
    def setUp(s):
        geo = tempfile.mkdtemp(); os.makedirs(geo + '/paths')
        with open(geo + '/paths/bike.pkl', 'wb') as f:   # one shared path the State has, east-west, near each mapped one
            pickle.dump(dict(source='made up', feats=[dict(c=np.array([(0.0, 30.0 * j), (100.0, 30.0 * j)]), what='Shared Use Path',
                                                           oid=None, dir=None) for j in range(len(TAGS))]), f)
        s.was = paths.S; paths.S = dict(GEO=geo)
        s.MP = [dict(t=t) for t in TAGS]; s.net = paths.Net()
        for j, t in enumerate(TAGS):
            walk, ride = paths.access('cycleway', t)
            s.net.add([(0.0, 30.0 * j + 2), (100.0, 30.0 * j + 2)], paths.attrs(paths.mapped_kind('cycleway', t, walk, ride), walk, ride, 2),
                      ('g',), ('w', 100 + j, 0, 0), way=j)
        paths.state_kinds(s.net, s.MP)

    def tearDown(s): paths.S = s.was

    def kinds(s): return [(L.a['kind'], L.a['walk']) for L in s.net.lines]

    def test_a_path_its_tags_close_to_walkers_stays_closed(s):
        s.assertEqual(s.kinds()[0], ('cycleway', False)); s.assertEqual(s.kinds()[2], ('cycleway', False))

    def test_an_untagged_cycleway_the_state_calls_shared_is_walked(s):
        s.assertEqual(s.kinds()[1], ('shared', True))

    def test_one_open_already_agrees(s):
        s.assertEqual(s.kinds()[3], ('shared', True))

    def test_the_closed_ones_counted_as_kept(s):
        kept = s.net.report['state']['kept km']
        s.assertEqual(kept, {'cycleway (the State: shared; its tags close it to walkers)': 0.2})

    def test_without_the_tags_as_before_the_state_opens_them(s):
        net = paths.Net()
        net.add([(0.0, 2.0), (100.0, 2.0)], paths.attrs('cycleway', False, True, 2), ('g',), ('w', 100, 0, 0), way=0)
        paths.state_kinds(net)
        s.assertEqual((net.lines[0].a['kind'], net.lines[0].a['walk']), ('shared', True))


if __name__ == '__main__': unittest.main()
