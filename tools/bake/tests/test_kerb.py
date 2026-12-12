"""`paths.loose_joins` with LOOSE_KERB ('move' in the bake since 10 December): a residential street east-west, 9 m wide, its footways
mapped (sidewalk=separate), and two mapped footways from the north that end inside its carriageway, 1 m in from the kerb
(Glebe Point Road's two). A's end is nearest B along the kerb, so its join runs along the street inside it and is refused; B's
end is nearest A's end at 40 degrees to the street, across it, and is kept. Off, both are laid. With 'end', a footway C
ending 1 m in from the kerb beside a mapped crossing is joined to the crossing's end, not along the kerb to its middle.
With 'carry', A's join is refused as A meets the north footway; two footways from either side whose ends in the road are
joined along it keep that join, their only way across. With KERB_GUARD, a footway D from the north that ends in the road, its
join along the kerb to a path T in the road refused as D meets the north footway, has that join laid as before: without it T
is reached by no walk (`kerb_guard`); A's join is still refused, B's join reaching the same point within 7 m.
Needs numpy, shapely and scipy (the bake's Python: .geo/venv/bin/python -m unittest discover -s tools/bake/tests)."""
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


def made_up(crossing=False, inroad=False, across=False, onward=False):
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    way(1, [(-200, 0), (0, 0), (200, 0)], 5, 'residential', {'sidewalk': 'separate'})
    way(2, [(-190, 6.5), (190, 6.5)], 8, 'footway', {'footway': 'sidewalk'})
    way(3, [(-190, -6.5), (190, -6.5)], 8, 'footway', {'footway': 'sidewalk'})
    if crossing:
        way(6, [(0, -6.5), (0, 6.5)], 8, 'footway', {'footway': 'crossing', 'crossing': 'marked'})
        way(7, [(-4, 40), (-4, 20), (-4, 3.5)], 8, 'footway')     # C: ends 1 m in from the kerb, 4 m from the crossing
    else:
        way(4, [(-4, 40), (-4, 20), (-4, 3.5)], 8, 'footway')     # A: crosses the north footway, ends 1 m in from the kerb
        way(5, [(-1, 40), (-1, 20), (-1, 1.0)], 8, 'footway')     # B: ends 3.5 m in
    if inroad:   # X and Y: drawn in the road 2 m in from the kerb, their near ends 3 m apart along it, 4 m from the footway
        way(8, [(70, 2.5), (50, 2.5)], 8, 'footway'); way(9, [(47, 2.5), (27, 2.5)], 8, 'footway')
    if across:   # Q from the north and R from the south, 4 m apart along the street, ending just south of its middle line
        way(10, [(100, 40), (100, 20), (100, -0.5)], 8, 'footway'); way(11, [(104, -40), (104, -20), (104, -0.3)], 8, 'footway')
    if onward:   # D from the north, ending just south of the middle line; T from the south, turning east 1.5 m south of it
        way(12, [(58, 40), (58, 20), (58, -0.5)], 8, 'footway'); way(13, [(63, -20), (63, -1.5), (80, -1.5)], 8, 'footway')
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=[], ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
                crossings=None, CROSS_DIR={}, AREAS=[(box(-300, -300, 300, 300), 'residential')], area_order=['residential'],
                LIMIT=box(-300, -300, 300, 300), GEO=tempfile.mkdtemp(),
                WIDTH={0: 3.7, 1: 3.6, 2: 3.5, 3: 3.4, 4: 3.4, 5: 3.2, 6: 3.0, 7: 3.0, 8: 2.0, 9: 2.4},
                DEFL={0: 3, 1: 2, 2: 3, 3: 2, 4: 2, 5: 2, 6: 1, 7: 2, 8: 1, 9: 1})


def joins(kerb, crossing=False, inroad=False, across=False, onward=False, guard=False, along=False):
    """The network on made_up(...) with LOOSE_KERB kerb -> (its loose joins near the street, net). ALONG_DROP (rule 3, city17)
    judges the joins the kerb rule lays and re-lays across the street those it finds along it: off here (along=False) unless a
    test asks for it, as these tests judge what the kerb rule lays."""
    paths.S = made_up(crossing, inroad, across, onward); was = paths.LOOSE_KERB, paths.KERB_GUARD, paths.ALONG_DROP
    paths.LOOSE_KERB, paths.KERB_GUARD, paths.ALONG_DROP = kerb, guard, along
    try:
        net = paths.build(); return [L for L in net.lines if L.src[0] == 'l' and abs(L.c[0][1]) < 10], net   # not the far ends'
    finally: paths.LOOSE_KERB, paths.KERB_GUARD, paths.ALONG_DROP = was


def ends(L): return [tuple(float(v) for v in np.round(L.c[0], 1)), tuple(float(v) for v in np.round(L.c[-1], 1))]


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Kerb(unittest.TestCase):
    @classmethod
    def setUpClass(c): (c.on, c.net), (c.off, _) = joins(True), joins(False)

    def test_off_both_are_laid(s):
        s.assertEqual(sorted(ends(L)[0] for L in s.off), [(-4.0, 3.5), (-1.0, 1.0)])

    def test_on_the_join_along_the_kerb_is_refused(s):
        s.assertEqual([ends(L)[0] for L in s.on], [(-1.0, 1.0)])
        (p, tp, kind, a, b), = s.net.kerb_refused
        s.assertEqual(([round(float(v), 1) for v in p], [round(float(v), 1) for v in tp], a, b), ([-4.0, 3.5], [-1.0, 3.5], 'w', 'w'))

    def test_on_the_join_across_is_kept(s):
        L, = s.on
        s.assertEqual(ends(L), [(-1.0, 1.0), (-4.0, 3.5)])

    def test_counted(s):
        s.assertEqual(s.net.stats['loose joins refused along a carriageway inside it'], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class End(unittest.TestCase):
    @classmethod
    def setUpClass(c): (c.on, c.net), (c.refused, c.rnet) = joins('end', True), joins(True, True)

    def test_refused_without_end(s):
        s.assertEqual([L for L in s.refused if ends(L)[0] == (-4.0, 3.5)], [])
        s.assertEqual([[round(float(v), 1) for v in r[1]] for r in s.rnet.kerb_refused], [[0.0, 3.5]])

    def test_taken_to_the_crossings_end(s):
        L, = [L for L in s.on if ends(L)[0] == (-4.0, 3.5)]
        s.assertEqual(ends(L), [(-4.0, 3.5), (0.0, 6.5)])
        s.assertEqual(s.net.kerb_refused, [])
        s.assertEqual(s.net.stats["loose joins along a carriageway taken to a crossing's end"], 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Move(unittest.TestCase):
    def test_moved_to_the_crossings_end(s):
        Ls, net = joins('move', True)
        L, = [L for L in Ls if ends(L)[0] == (-4.0, 3.5)]
        s.assertEqual(ends(L), [(-4.0, 3.5), (0.0, 6.5)])

    def test_none_refused(s):
        Ls, net = joins('move')
        s.assertEqual(sorted(ends(L)[0] for L in Ls), [(-4.0, 3.5), (-1.0, 1.0)])
        s.assertEqual(net.kerb_refused, []); s.assertEqual(len(net.kerb_kept), 1)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Carry(unittest.TestCase):
    def test_glebe_point_roads_join_refused_as_its_footway_meets_the_footway_beside(s):
        Ls, net = joins('carry')
        s.assertEqual(sorted(ends(L)[0] for L in Ls), [(-1.0, 1.0)])          # B's, across the road, laid; A's refused
        s.assertEqual([c[2] for c in net.kerb_carried], ['met'])
        s.assertEqual(tuple(round(v, 1) for v in net.kerb_carried[0][3]), (-4.0, 6.5))   # where A meets the north footway

    def test_a_line_drawn_in_the_road_is_joined_to_the_footway_beside_it(s):
        Ls, net = joins('carry', inroad=True)
        got = sorted(tuple(ends(L)) for L in Ls if ends(L)[0][0] > 20)
        s.assertIn(((47.0, 2.5), (47.0, 6.5)), got); s.assertIn(((50.0, 2.5), (50.0, 6.5)), got)
        s.assertFalse([e for e in got if abs(e[1][1] - 2.5) < 0.01])          # none along the kerb
        s.assertEqual(sorted(c[2] for c in net.kerb_carried if c[0][0] > 20), ['join', 'join'])

    def test_move_lays_them_along_the_kerb(s):
        Ls, net = joins('move', inroad=True)
        got = sorted(tuple(ends(L)) for L in Ls if ends(L)[0][0] > 20)
        s.assertTrue([e for e in got if abs(e[1][1] - 2.5) < 0.01])

    def test_the_only_way_across_between_two_paths_from_either_side_is_kept(s):
        Ls, net = joins('carry', across=True)
        got = [sorted(ends(L)) for L in Ls if ends(L)[0][0] > 90]
        s.assertTrue(got)
        s.assertTrue(all(99.9 < x < 104.1 and abs(y) < 1 for e in got for x, y in e))   # along the street between them
        s.assertFalse([c for c in net.kerb_carried if c[0][0] > 90])
        s.assertEqual(len([c for c in net.kerb_across if c[0][0] > 90]), len(got))

    def test_with_along_drop_each_end_is_joined_square_across_instead(s):
        """ALONG_DROP (rule 3): the joins along the street between Q and R go; each end left a dead end is joined across the
        carriageway (src 'y', a crossing) to the footway south of it, square to the street, and Q and R still meet."""
        Ls, net = joins('carry', across=True, along=True)
        s.assertFalse([L for L in Ls if ends(L)[0][0] > 90])
        ys = sorted(ends(L) for L in net.lines if L.src[0] == 'y' and L.a['walk'])
        s.assertEqual(ys, [[(100.0, -0.5), (100.0, -6.5)], [(104.0, -0.3), (104.0, -6.5)]])
        s.assertTrue(all(L.a['kind'] == 'crossing' for L in net.lines if L.src[0] == 'y'))
        walk = [L for ls in paths.finish(net).values() for L in ls if L['walk']]
        parent = {}
        def find(k):
            while parent.get(k, k) != k: k = parent[k]
            return k
        for L in walk:
            a, b = find(L['ends'][0]), find(L['ends'][1])
            if a != b: parent[a] = b
        def at(x, y): return [e for L in walk for e, i in zip(L['ends'], (0, -1)) if abs(L['line'][i][0] - x) < 0.05 and abs(-L['line'][i][2] - y) < 0.05]
        q, r = at(100.0, 40.0), at(104.0, -40.0)
        s.assertTrue(q and r); s.assertEqual(find(q[0]), find(r[0]))   # Q's far end and R's: one piece

    def test_the_guard_keeps_a_join_the_carry_refused_where_nothing_else_reaches_its_point(s):
        def d_join(Ls): return [ends(L) for L in Ls if ends(L)[0] == (58.0, -0.5)]
        Ls, net = joins('carry', onward=True)
        s.assertEqual(d_join(Ls), [])
        s.assertIn((58.0, -0.5), [tuple(float(v) for v in np.round(c[0], 1)) for c in net.kerb_carried])
        Ls, net = joins('carry', onward=True, guard=True)
        s.assertEqual(d_join(Ls), [[(58.0, -0.5), (63.0, -1.5)]])
        s.assertEqual(len(net.kerb_guarded), 1); s.assertEqual(net.report['kerb guard'][0][1:], (5.1, None))
        s.assertEqual(sorted(ends(L)[0] for L in Ls if ends(L)[0][0] < 20), [(-1.0, 1.0)])   # A's still refused

    def test_a_join_to_a_crossings_middle_still_goes_to_its_end(s):
        Ls, net = joins('carry', True)
        L, = [L for L in Ls if ends(L)[0] == (-4.0, 3.5)]
        s.assertEqual(ends(L), [(-4.0, 3.5), (0.0, 6.5)])


if __name__ == '__main__': unittest.main()
