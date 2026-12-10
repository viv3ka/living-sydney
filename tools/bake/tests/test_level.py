"""`paths.LEVEL_BURIED` and BURIED_UP (on in the bake since round 17): a residential street east-west, its footpaths the bake's own, and an indoor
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


def made_up(stop=(), street=None):
    road, ROADS = [], []
    def way(oid, pts, c, hw, t=None, w=None):
        g = LineString(pts); t = dict(t or {})
        road.append((g, c, False, False, False, '0', '', '', '', '', '', '', hw, '', '', {}, (oid, t)))
        ROADS.append((g, c, 0, w or (9.0 if c == 5 else 1.8), False, 0, False, 2, '', False))
    way(1, [(-200, 0), (0, 0), (200, 0)], 5, 'residential', street)
    way(2, [(0, -40), (0, 40)], 8, 'footway', {'indoor': 'yes', 'level': '-3'})
    CELL, GX0, GN0, n = 2.0, -300.0, -300.0, 301
    return dict(road=road, sign=[], stop=list(stop), ROADS=ROADS, PROF={}, HG=np.zeros((n, n), 'f4'), CELL=CELL, GX0=GX0, GN0=GN0,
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

    def test_the_bake_has_it_on(s): s.assertTrue(paths.LEVEL_BURIED)


def pieces(Ls):
    """The walking network's pieces, as sets of the lines' sources, from the lines' ends (rounded to the centimetre)."""
    up = {}
    def find(x):
        while up.get(x, x) != x: x = up[x]
        return x
    key = lambda p: (round(p[0], 2), round(p[1], 2))
    for L in Ls:
        if not L.a['walk']: continue
        pts = [key(L.c[0]), key(L.c[-1])] + [key(p) for _, p in L.splits]
        for q in pts[1:]: up[find(q)] = find(pts[0])
    out = {}
    for L in Ls:
        if L.a['walk']: out.setdefault(find(key(L.c[0])), set()).add(L.src[:2])
    return list(out.values())


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class Up(unittest.TestCase):
    """BURIED_UP, with LEVEL_BURIED: the passage, cut off from the street once laid as in a tunnel, is joined to the main
    piece at the station's entrance on the street's north footpath, 20 m east, by a link laid in a tunnel."""
    @staticmethod
    def run_(up, paid=None):
        paths.S = made_up([('entrance', 20.0, 8.0, None, 501, {'railway': 'subway_entrance'})])
        if paid is not None: paths.S['PAID'] = paid
        was = paths.LEVEL_BURIED, paths.BURIED_UP; paths.LEVEL_BURIED, paths.BURIED_UP = True, up
        try: net = paths.build(); return net, net.lines
        finally: paths.LEVEL_BURIED, paths.BURIED_UP = was

    def test_joined_up_at_the_entrance(s):
        net, Ls = s.run_(True)
        J = [L for L in Ls if L.src[0] == 's' and L.src[2] == 12]
        s.assertEqual(len(J), 1); s.assertEqual(J[0].src[1], 501); s.assertEqual(J[0].z, ('t',))
        s.assertEqual([round(v, 1) for v in J[0].c[0]], [0.0, 40.0])   # the passage's end nearest the entrance
        s.assertLess(abs(J[0].c[-1][0] - 20.0), 0.01)                 # the entrance's node, on the north footpath or at the entrance
        P = [p for p in pieces(Ls) if ('w', 2) in p]; s.assertEqual(len(P), 1)
        s.assertTrue(any(x[0] == 'f' for x in P[0]))                  # one piece with the street's footpaths
        s.assertEqual(net.stats['pieces below the street joined up to an entrance'], 1)

    def test_the_join_carries_the_tunnel_flag_in_the_written_tile(s):
        net, Ls = s.run_(True)
        J = [L for L in Ls if L.src[0] == 's' and L.src[2] == 12][0]; s.assertTrue(J.a['tunnel'])
        import ptile
        tiles = paths.finish(net); out = tempfile.mkdtemp(); os.makedirs(out + '/p')
        for (tx, ty), ls in tiles.items(): ptile.pack(f'{out}/p/{tx}_{ty}.bin', tx, ty, ls)
        got = [L for f in sorted(os.listdir(out + '/p')) for L in ptile.unpack(f'{out}/p/{f}')]
        near = lambda p, q: abs(float(p[0]) - q[0]) < 0.1 and abs(float(-p[2]) - q[1]) < 0.1   # on the tiles' 1/16 m grid
        W = [L for L in got if near(L['line'][0], J.c[0]) and near(L['line'][-1], J.c[-1]) or near(L['line'][0], J.c[-1]) and near(L['line'][-1], J.c[0])]
        s.assertEqual(len(W), 1); s.assertTrue(W[0]['walk']); s.assertTrue(W[0]['tunnel']); s.assertEqual(W[0]['mapped'], 0)

    def test_off_the_passage_is_a_piece_apart(s):
        net, Ls = s.run_(False)
        s.assertFalse([L for L in Ls if L.src[0] == 's' and L.src[2] == 12])
        P = [p for p in pieces(Ls) if ('w', 2) in p]; s.assertEqual(len(P), 1); s.assertFalse(any(x[0] == 'f' for x in P[0]))

    def test_the_bake_has_it_on(s): s.assertTrue(paths.BURIED_UP)

    def test_a_piece_on_a_paid_side_closed_by_its_gates_is_left_apart(s):
        net, Ls = s.run_(True, dict(gates=[], stations=[('Made-up Central', (0.0, 0.0), True, frozenset({2}))]))
        s.assertFalse([L for L in Ls if L.src[0] == 's' and L.src[2] == 12])
        s.assertEqual(net.stats["pieces below the street left apart on a station's paid side"], 1)
        P = [p for p in pieces(Ls) if ('w', 2) in p]; s.assertEqual(len(P), 1); s.assertFalse(any(x[0] == 'f' for x in P[0]))

    def test_a_paid_side_its_walk_gets_out_of_is_joined(s):
        net, Ls = s.run_(True, dict(gates=[], stations=[('Made-up Central', (0.0, 0.0), False, frozenset({2}))]))
        s.assertEqual(len([L for L in Ls if L.src[0] == 's' and L.src[2] == 12]), 1)

    def test_the_bake_has_buried_paid_on(s): s.assertTrue(paths.BURIED_PAID)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class PaidSide(unittest.TestCase):
    """`paid_walk` and `paid_sides`: a platform (0..100 by 0..10 m, level -1), its footway along it (way 10), a corridor from its
    east end north through the gate line at (90, 20) (way 11) to a street's footway (way 12, footway=sidewalk), and a footway at
    level 0 that crosses the platform in plan and runs to the same footway (way 13), so is no way off it."""
    PTS = {1: (10, 5), 2: (50, 5), 3: (90, 5), 4: (90, 20), 5: (90, 40), 6: (150, 40), 7: (20, 6), 8: (20, 60)}
    WAYS = {10: ([1, 2, 3], {'highway': 'footway', 'level': '-1'}), 11: ([3, 4, 5], {'highway': 'corridor', 'level': '-1'}),
            12: ([5, 6], {'highway': 'footway', 'footway': 'sidewalk'}), 13: ([7, 8, 6], {'highway': 'footway', 'level': '0'})}

    def walk(s, gate, ways=None, lines=()):
        walked = {w: (ns, {k: s.PTS[k] for k in ns}, t) for w, (ns, t) in (ways or s.WAYS).items()}
        return paths.paid_walk(gate, [(box(0, 0, 100, 10), '-1')], [('Made-up Central', (50.0, 20.0))], walked, lines)

    def test_closed_by_a_gate_line_crossed_with_no_node(s):
        ways = dict(s.WAYS); ways[11] = ([3, 5], {'highway': 'corridor'})   # straight from the platform to the street's footway
        line = LineString([(80, 20), (110, 20)])
        [(name, xy, closed, ws)] = s.walk(set(), ways, [(line, '0')]); s.assertTrue(closed); s.assertEqual(ws, {10, 11})
        [(name, xy, closed, ws)] = s.walk(set(), ways); s.assertFalse(closed)
        ways[11] = ([3, 5], {'highway': 'corridor', 'level': '-1'})        # a corridor below the gate line's level passes under it
        [(name, xy, closed, ws)] = s.walk(set(), ways, [(line, '0')]); s.assertFalse(closed)

    def test_closed_by_its_gate(s):
        [(name, xy, closed, ws)] = s.walk({4})
        s.assertEqual(name, 'Made-up Central'); s.assertTrue(closed); s.assertEqual(ws, {10, 11})

    def test_no_gate_gets_out(s):
        [(name, xy, closed, ws)] = s.walk(set()); s.assertFalse(closed)

    def test_read_from_the_extract_with_the_gate_line(s):
        """The same, written as an OpenStreetMap extract: the corridor passes the gate line (a wall, level -1) at node 4, a plain
        node of it, and the line carries a turnstile (node 22) 20 m east."""
        try: import osmium
        except ImportError: s.skipTest('needs osmium')
        import geo
        GEO = tempfile.mkdtemp(); os.makedirs(GEO + '/osm'); f = GEO + '/osm/city.osm.pbf'
        pts = dict(s.PTS); pts.update({20: (80, 20), 21: (100, 20), 22: (110, 20), 30: (0, 0), 31: (100, 0), 32: (100, 10), 33: (0, 10),
                                       40: (50, 20)})
        tags = {22: {'barrier': 'turnstile'}, 40: {'railway': 'station', 'name': 'Made-up Central'}}
        ways = dict(s.WAYS); ways.update({20: ([20, 4, 21, 22], {'barrier': 'wall', 'level': '-1'}),
                                          30: ([30, 31, 32, 33, 30], {'railway': 'platform', 'level': '-1'})})
        w = osmium.SimpleWriter(f)
        for k in sorted(pts):
            lo, la = geo.inv(*pts[k]); w.add_node(osmium.osm.mutable.Node(id=k, location=osmium.osm.Location(float(lo), float(la)), tags=tags.get(k, {})))
        for i in sorted(ways): w.add_way(osmium.osm.mutable.Way(id=i, nodes=ways[i][0], tags=ways[i][1]))
        w.close()
        R = paths.paid_sides(GEO)
        [(name, xy, closed, ws)] = R['stations']
        s.assertEqual(name, 'Made-up Central'); s.assertTrue(closed); s.assertEqual(ws, {10, 11})
        s.assertEqual(sorted((round(x), round(y), lv) for x, y, lv in R['gates']), [(80, 20, '-1'), (90, 20, '-1'), (100, 20, '-1'), (110, 20, '-1')])



@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class BelowPaths(unittest.TestCase):
    """BELOW_PATHS (measured, off): with the street tagged level=-1, LEVEL_BURIED lays it, and its footpaths, as in a tunnel;
    with BELOW_PATHS only ways of class 8 and over are buried by their level, so the street is walked at the street as before
    the level was read, and the passage (class 8, level=-3) is still laid below."""
    @staticmethod
    def run_(on):
        paths.S = made_up(street={'level': '-1'}); was = paths.BELOW_PATHS; paths.BELOW_PATHS = on
        try: return paths.build().lines
        finally: paths.BELOW_PATHS = was

    def test_off_the_street_is_buried(s):
        F = [L for L in s.run_(False) if L.src[0] == 'f']
        s.assertTrue(F); s.assertTrue(all(L.a['tunnel'] for L in F))

    def test_on_the_street_is_walked_at_the_street_and_the_passage_below(s):
        Ls = s.run_(True); F = [L for L in Ls if L.src[0] == 'f']; P = [L for L in Ls if L.src[0] == 'w' and L.src[1] == 2]
        s.assertTrue(F); s.assertFalse(any(L.a['tunnel'] for L in F))
        s.assertTrue(P); s.assertTrue(all(L.z[0] == 't' and L.a['tunnel'] for L in P))

    def test_off_in_the_bake(s): s.assertFalse(paths.BELOW_PATHS)


@unittest.skipIf(paths is None, 'needs numpy, shapely and scipy (the bake\'s Python)')
class BelowLane(unittest.TestCase):
    """BELOW_PATHS keeps a street wholly below the street laid below where it shares a node with a way of class 8 and over laid
    below, as Wynyard Lane (level=-0.5, covered) meets the George Street passage (level=-2): a covered service lane tagged
    level=-1 from the passage's north end east, and another 100 m south of the street meeting nothing below."""
    @classmethod
    def setUpClass(c):
        c.L = {}
        for on in (False, True):
            S = made_up()
            for oid, pts in ((3, [(0, 40), (150, 40)]), (4, [(50, -60), (150, -60)])):
                g = LineString(pts); t = {'level': '-1', 'covered': 'yes'}
                S['road'].append((g, 6, False, False, False, '0', '', '', '', '', '', '', 'service', '', '', {}, (oid, t)))
                S['ROADS'].append((g, 6, 0, 5.0, False, 0, False, 2, '', False))
            paths.S = S; was = paths.BELOW_PATHS; paths.BELOW_PATHS = on
            try: c.L[on] = paths.build()
            finally: paths.BELOW_PATHS = was

    def edges(s, on, oid): return [L for L in s.L[on].lines if L.src[0] == 'r' and L.src[1] == oid]

    def test_off_both_lanes_below(s):
        s.assertTrue(all(L.z[0] == 't' and L.a['tunnel'] for oid in (3, 4) for L in s.edges(False, oid)))

    def test_on_the_lane_meeting_the_passage_stays_below_and_meets_it(s):
        E = s.edges(True, 3); s.assertTrue(E); s.assertTrue(all(L.z[0] == 't' and L.a['tunnel'] for L in E))
        g = paths.WalkGraph(s.L[True]); P = [i for i, L in enumerate(s.L[True].lines) if L.src[:2] == ('w', 2)]
        ends = lambda i: {g.A[k] for k in g.of_line.get(i, ())} | {g.B[k] for k in g.of_line.get(i, ())}
        s.assertTrue(set().union(*[ends(i) for i in P]) & set().union(*[ends(s.L[True].lines.index(L)) for L in E]))

    def test_on_the_other_lane_is_walked_at_the_street(s):
        E = s.edges(True, 4); s.assertTrue(E); s.assertFalse(any(L.z[0] == 't' or L.a['tunnel'] for L in E))

    def test_buried_up_counts_the_lane_below(s):
        paths.S = {'road': [(LineString([(0, 0), (0, 9)]), 8, False, False, False, '0', '', '', '', '', '', '', 'footway', '', '',
                             {}, (2, {'level': '-2'})),
                            (LineString([(0, 9), (9, 9)]), 6, False, False, False, '0', '', '', '', '', '', '', 'service', '', '',
                             {}, (3, {'level': '-1'}))]}
        was = paths.BELOW_PATHS; paths.BELOW_PATHS = True
        try: s.assertEqual(paths.laid_below(paths.S['road']), {2, 3})
        finally: paths.BELOW_PATHS = was


if __name__ == '__main__': unittest.main()
