"""`paths.drop_twins` (TWINS): of two walking links on the same two nodes drawn within TWIN_NEAR of each other, the one of
the more particular kind (then the least id) is kept and carries what the other had: riding (its week, its direction),
both directions, the higher of mapped, lit and sealed, the higher kind of crossing, a mapped way's width. Needs numpy and
shapely (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
try:
    import numpy as np
    import shapely  # noqa: F401
    import paths
except ImportError:
    paths = None

LINE = [(0.0, 10.0, 0.0), (4.0, 10.0, 0.0)]   # (east, height, south): 4 m east


def link(id, kind, src='x', ends=(1, 2), line=LINE, **kw):
    a = dict(id=id, kind=kind, walk=True, ride=False, oneway=False, mapped=0, width=None, lit=False, sealed=True, bridge=False,
             tunnel=False, beside=None, crossing='unmarked' if kind == 'crossing' else None, src=(src, 7, 6, 0), ends=list(ends),
             line=np.array(line), nodes=[None, None], walkWeek='w', rideWeek=None)
    a.update(kw); return a


@unittest.skipIf(paths is None, 'needs numpy and shapely')
class Twins(unittest.TestCase):
    def drop(self, *links):
        tiles = {(0, 0): list(links)}; rep = paths.drop_twins(tiles)
        return tiles[(0, 0)], rep

    def test_the_more_particular_kept_then_the_least_id(self):
        out, rep = self.drop(link(9, 'path', 'w'), link(5, 'crossing'), link(3, 'crossing'))
        self.assertEqual([a['id'] for a in out], [3]); self.assertEqual(rep['links dropped'], 2)

    def test_lines_apart_are_two_pieces(self):
        apart = [(0.0, 10.0, 0.0), (2.0, 10.0, 0.5), (4.0, 10.0, 0.0)]   # 50 cm off in the middle
        out, _ = self.drop(link(1, 'crossing'), link(2, 'path', 'w', line=apart))
        self.assertEqual(len(out), 2)

    def test_riding_carried_with_its_week(self):
        out, rep = self.drop(link(1, 'crossing'), link(2, 'shared', 'w', ride=True, rideWeek='r'))
        k = out[0]; self.assertTrue(k['ride']); self.assertFalse(k['oneway']); self.assertEqual(k['rideWeek'], 'r')
        self.assertEqual(rep['riding carried'], 1)

    def test_a_one_way_ride_the_other_way_turns_the_kept_link(self):
        far = [(0.0, 10.0, 0.0), (40.0, 10.0, 0.0)]   # longer than PUSH_M: riders would not walk it, so it stays one-way
        out, rep = self.drop(link(1, 'crossing', nodes=['stop', None], line=far),
                             link(2, 'cycleway', 'w', ends=(2, 1), line=far[::-1], ride=True, oneway=True))
        k = out[0]; self.assertTrue(k['ride'] and k['oneway']); self.assertEqual(k['ends'], [2, 1])
        self.assertEqual(k['nodes'], [None, 'stop']); self.assertEqual(k['line'][0].tolist(), list(far[1]))
        self.assertEqual(rep['turned to run the way it is ridden'], 1)

    def test_a_kept_twin_riders_walk_across_both_ways_is_ridden_both_ways(self):
        # push_gaps would open the walk-only crossing both ways between the one-way street's two riding ends
        out, rep = self.drop(link(1, 'crossing'), link(2, 'street', 'k', ends=(2, 1), line=LINE[::-1], ride=True, oneway=True))
        k = out[0]; self.assertTrue(k['ride']); self.assertFalse(k['oneway']); self.assertEqual(k['ends'], [1, 2])
        self.assertEqual(rep['both directions carried, the kept twin walked across'], 1)
        out, _ = self.drop(link(1, 'steps'), link(2, 'street', 'k', ride=True, oneway=True))
        self.assertEqual(out[0]['oneway'], not paths.PUSH_STEPS)

    def test_a_dropped_twin_riders_walk_across_carries_both_directions(self):
        out, rep = self.drop(link(1, 'crossing', ride=True, oneway=True), link(2, 'path', 'w'))
        self.assertFalse(out[0]['oneway']); self.assertEqual(rep['both directions carried'], 1)

    def test_both_directions(self):
        out, _ = self.drop(link(1, 'shared', 'w', ride=True, oneway=True), link(2, 'street', 'k', ride=True))
        self.assertFalse(out[0]['oneway'])   # the dropped twin two-way
        out, _ = self.drop(link(1, 'shared', 'w', ride=True, oneway=True), link(2, 'street', 'k', ends=(2, 1), line=LINE[::-1], ride=True, oneway=True))
        self.assertFalse(out[0]['oneway'])   # both one-way, opposite ways
        out, _ = self.drop(link(1, 'shared', 'w', ride=True, oneway=True), link(2, 'street', 'k', ride=True, oneway=True))
        self.assertTrue(out[0]['oneway'])    # both one-way, the same way

    def test_mapped_lit_and_sealed(self):
        out, rep = self.drop(link(1, 'crossing', mapped=0, sealed=False), link(2, 'path', 'w', mapped=2, lit=True, sealed=True))
        k = out[0]; self.assertEqual(k['mapped'], 2); self.assertTrue(k['lit']); self.assertTrue(k['sealed'])
        self.assertEqual((rep['mapped carried'], rep['lit carried'], rep['sealed carried']), (1, 1, 1))
        out, _ = self.drop(link(1, 'crossing', mapped=2, lit=True), link(2, 'path', 'l', mapped=0, lit=False))
        self.assertEqual(out[0]['mapped'], 2); self.assertTrue(out[0]['lit'])   # the higher stays

    def test_the_higher_kind_of_crossing(self):
        out, rep = self.drop(link(1, 'crossing', crossing='unmarked'), link(2, 'crossing', 'w', crossing='signalised'))
        self.assertEqual((out[0]['id'], out[0]['crossing']), (1, 'signalised')); self.assertEqual(rep['kind of crossing carried'], 1)
        out, _ = self.drop(link(1, 'crossing', crossing='marked'), link(2, 'crossing', 'w', crossing='unmarked'))
        self.assertEqual(out[0]['crossing'], 'marked')

    def test_the_mapped_ways_width(self):
        out, rep = self.drop(link(1, 'crossing', width=3.0), link(2, 'path', 'w', width=2.5))
        self.assertEqual(out[0]['width'], 2.5); self.assertEqual(rep["mapped way's width carried"], 1)
        out, _ = self.drop(link(1, 'footpath', 'w', width=1.8), link(2, 'path', 'l', width=None))
        self.assertEqual(out[0]['width'], 1.8)   # the kept twin is the mapped way

    def test_a_link_riders_only_use_is_no_twin(self):
        out, _ = self.drop(link(1, 'crossing'), link(2, 'lane', 'r', walk=False, ride=True))
        self.assertEqual(len(out), 2)


if __name__ == '__main__':
    unittest.main()
