"""Unit tests for the model (tools/movement/model.py and modellib), on small networks made here: the tree sums, the
assignment's conservation of trips and person-kilometres, journeys between units, the fit's test arithmetic, the week's
bytes, and the write step's promise that only `w` and `r` change.

    /Users/viveka/living-sydney/.geo/venv/bin/python -m unittest discover -s tools/movement/tests -p 'test_model.py'
"""
import gzip, json, os, re, shutil, sys, tempfile, unittest, unittest.mock
import numpy as np
try:
    import scipy  # noqa: F401
except ImportError:      # npm test runs every test_*.py with the first python3 that has numpy; the model needs scipy too
    raise unittest.SkipTest('the model needs scipy: run these with .geo/venv/bin/python')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'movement'))
from modellib import network as N, assign as A, fit as F, week as W  # noqa: E402
from scipy.sparse import coo_matrix  # noqa: E402
import codec, ptile  # noqa: E402  (tools/bake, put on the path by network.py)


def grid_net(n=21, step=50.0):
    """A square grid of footpaths, n x n nodes step metres apart, as a Net."""
    xs, ys = np.meshgrid(np.arange(n) * step, np.arange(n) * step); nx, ny = xs.ravel(), ys.ravel()
    a, b = [], []
    for r in range(n):
        for c in range(n):
            i = r * n + c
            if c + 1 < n: a.append(i); b.append(i + 1)
            if r + 1 < n: a.append(i); b.append(i + n)
    a, b = np.array(a), np.array(b); L = len(a)
    d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED
    vx = np.column_stack([nx[a], nx[b]]).ravel(); vy = np.column_stack([ny[a], ny[b]]).ravel()
    return N.Net(dict(a=a, b=b, length=np.full(L, step, np.float32), d=d, nkey=np.arange(n * n), nx=nx.astype(float), ny=ny.astype(float),
                      id=np.arange(L), tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                      vs=np.arange(0, 2 * L + 1, 2), vx=vx, vy=vy, ntype=np.zeros(n * n, np.uint8), version='test', box=None))


class TwinsTiedByKey(unittest.TestCase):
    """The orchestrator's mend 4 on the review of round eight (9 December 2026): of two links that join one pair of nodes at
    exactly one cost, the graph kept the first by the links' order, before any draw, so which twin carried the walking
    turned on the network's numbering. The tie is ordered by the link's key (edge_keys in its own direction), so that one
    twin carries both ways: by each direction's own key, a pair of twins would split its two ways between them half the
    time, each written all one way."""

    def net(self, links):
        """A network of four nodes in a row 50 m apart and the links given as (a, b, id), every one 50 m of footpath."""
        nx = np.array([0.0, 50.0, 100.0, 150.0]); ny = np.zeros(4)
        a = np.array([l[0] for l in links]); b = np.array([l[1] for l in links]); L = len(links)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED
        return N.Net(dict(a=a, b=b, length=np.full(L, 50.0, np.float32), d=d, nkey=np.arange(4), nx=nx, ny=ny,
                          id=np.array([l[2] for l in links]), tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L),
                          mid=np.column_stack([(nx[a] + nx[b]) / 2, ny[a]]), vs=np.arange(0, 2 * L + 1, 2),
                          vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.zeros(2 * L), ntype=np.zeros(4, np.uint8), version='test', box=None))

    def test_of_two_twins_the_graph_keeps_the_one_of_least_key_whatever_the_order(self):
        twins = [(1, 2, 7), (1, 2, 40)]; rest = [(0, 1, 3), (2, 3, 5)]
        k = A.edge_keys(np.zeros(2, int), np.zeros(2, int), np.array([7, 40]), np.zeros(2, np.int8))
        back = A.edge_keys(np.zeros(2, int), np.zeros(2, int), np.array([7, 40]), np.ones(2, np.int8))
        self.assertNotEqual(int(np.argmin(k)), int(np.argmin(back)))           # the case where each direction's key splits them
        want = want_back = [7, 40][int(np.argmin(k))]
        got = []
        for order in (rest[:1] + twins + rest[1:], rest[:1] + twins[::-1] + rest[1:], twins[::-1] + rest, rest + twins):
            net = self.net(order); G = A.Graph(net, 'walk', 'metric')
            e = {(int(s), int(t)): int(net.id[l]) for s, t, l in zip(G.src, G.dst, G.link)}
            got.append((e[(1, 2)], e[(2, 1)]))
            self.assertEqual(len(G.src), 6)
            ek = {(int(s), int(t)): int(x) for s, t, x in zip(G.src, G.dst, G.ekey)}       # each kept edge keyed in its direction
            self.assertEqual(ek[(2, 1)], int(back[[7, 40].index(want_back)]))
        self.assertEqual(got, [(want, want_back)] * 4)
        # a twin dearer by any amount is never kept
        net = self.net(rest[:1] + twins + rest[1:]); net.length[[1, 2]] = [50.0, 50.0]
        cheap = 7 if want == 40 else 40; net.length[[1, 2][[7, 40].index(want)]] = np.float32(50.0) + np.float32(1e-3)
        G = A.Graph(net, 'walk', 'metric')
        self.assertEqual({(int(s), int(t)): int(net.id[l]) for s, t, l in zip(G.src, G.dst, G.link)}[(1, 2)], cheap)

    def test_twins_of_two_kinds_carry_on_the_kinds_order_whichever_is_first_in_the_tile(self):
        """The orchestrator's choice for the joins round (9 December 2026): where one piece is drawn twice, the walkers
        belong on the more particular of the two, a crossing before the footpath that repeats it and a footpath before the
        street's edge under it. The tie is ordered by the kind (A.KIND_ORDER), then by the link's key, one order both ways;
        by the key alone the kind that carried was a coin's toss."""
        rest = [(0, 1, 3), (2, 3, 5)]
        for more, less in (('crossing', 'footpath'), ('footpath', 'path'), ('path', 'shared'), ('shared', 'street'),
                           ('crossing', 'street'), ('footpath', 'street'), ('crossing', 'path')):
            for ids in ((7, 40), (40, 7)):                  # the more particular twin of the lesser key, then of the greater
                for flip in (False, True):                  # and first in the tile's order, then second
                    tw = [(1, 2, ids[0]), (1, 2, ids[1])]; kinds = {ids[0]: more, ids[1]: less}
                    links = rest[:1] + (tw[::-1] if flip else tw) + rest[1:]
                    net = self.net(links); net.d[:, 0] = [N.K[kinds.get(l[2], 'footpath')] for l in links]
                    G = A.Graph(net, 'walk', 'metric')
                    e = {(int(s), int(t)): int(net.id[l]) for s, t, l in zip(G.src, G.dst, G.link)}
                    self.assertEqual((e[(1, 2)], e[(2, 1)]), (ids[0], ids[0]), (more, less, ids, flip))
        # every kind a walk or a ride may take has its place in the order
        self.assertEqual(sorted(A.KIND_ORDER), sorted(k for k in N.KINDS if k))
        self.assertEqual(A.KIND_ORDER[:2], ('crossing', 'footpath'))
        r = {k: A.KIND_ORDER.index(k) for k in A.KIND_ORDER}
        self.assertTrue(r['crossing'] < r['footpath'] < r['path'] < r['shared'] < r['street'])

    def test_the_twin_routed_nothing_is_known_by_the_twin_that_carries(self):
        """`carried_by`: for each link the graph merged into its twin at exactly one cost, the twin that carries its walkers;
        -1 for a link kept and for one merged into a cheaper link (no twin: dearer by any amount)."""
        links = [(0, 1, 3), (1, 2, 7), (1, 2, 40), (1, 2, 55), (2, 3, 5)]
        net = self.net(links); net.d[:, 0] = [N.K[k] for k in ('footpath', 'street', 'footpath', 'path', 'footpath')]
        net.length[3] = np.float32(60.0)
        G = A.Graph(net, 'walk', 'metric')
        self.assertEqual(G.carried_by.tolist(), [-1, 2, -1, -1, -1])


class TreeSums(unittest.TestCase):
    def test_c_and_numpy_agree(self):
        rng = np.random.default_rng(1); n = 2000
        parent = np.array([-1] + [int(rng.integers(0, i)) for i in range(1, n)])
        depth = np.zeros(n)
        for i in range(1, n): depth[i] = depth[parent[i]] + 1
        S0 = rng.random((n, 3)).astype(np.float32); order = np.argsort(-depth, kind='stable')
        S1 = A.accumulate(order, parent, S0.copy())
        lib, A._LIB = A._LIB, False
        try: S2 = A.accumulate(order, parent, S0.copy())
        finally: A._LIB = lib
        np.testing.assert_allclose(S1, S2, rtol=1e-5)
        self.assertAlmostEqual(float(S1[0].sum()), float(S0.sum()), delta=1e-2)


class Assignment(unittest.TestCase):
    def setUp(self):
        self.net = grid_net(); self.G = A.Graph(self.net, 'walk', 'metric')

    def test_every_trip_is_laid_along_its_route(self):
        """Trips are kept, and the person-metres on the links are the trips' lengths (less the walk to the network), also
        where a block's network has more than 46,341 nodes would overflow 32-bit sums (the fault of 8 December)."""
        O_xy = np.array([[0.0, 0.0]]); O = np.array([[100.0]]); D_xy = np.array([[1000.0, 1000.0]]); D = np.ones((1, 1))
        L, st = A.run(self.G, O_xy, self.G.attach(O_xy, k=1), O, D_xy, self.G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=3000)], procs=1)
        self.assertAlmostEqual(float(st['trips'][0]), 100.0, places=3)
        pm = float((L.sum(1)[:, 0] * self.net.length).sum())
        self.assertAlmostEqual(pm, 100 * 2000.0, delta=1.0)           # a Manhattan route of 2 km on the grid
        # every link loaded lies on a monotone route: no link carries more than all the trips
        self.assertLessEqual(float(L.sum(1).max()), 100.0 + 1e-3)

    def test_shops_under_one_roof_are_one_place(self):
        """The review of 8 December 2026: the walks between two places of one shopping centre count in what the origin sends
        as any other, are made inside it and laid on no link; the walks out of it are laid as before."""
        O_xy = np.array([[0.0, 0.0]]); O = np.array([[100.0]]); D_xy = np.array([[200.0, 0.0], [1000.0, 1000.0]]); D = np.ones((2, 1))
        run = lambda indoor: A.run(self.G, O_xy, self.G.attach(O_xy, k=1), O, D_xy, self.G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=3000)],
                                   procs=1, indoor=indoor)
        L0, s0 = run(None); L1, s1 = run((np.array([4]), np.array([4, -1])))
        self.assertAlmostEqual(float(s1['trips'][0] + s1['indoor'][0]), 100.0, places=3)
        self.assertGreater(float(s1['indoor'][0]), 50.0); self.assertEqual(float(s0['indoor'][0]), 0.0)
        far = float(s0['trips'][0]) - float(s1['indoor'][0])             # the walks to the far place, as laid without the centre
        self.assertAlmostEqual(float(s1['trips'][0]), far, places=3)
        pm0 = float((L0.sum(1)[:, 0] * self.net.length).sum()); pm1 = float((L1.sum(1)[:, 0] * self.net.length).sum())
        self.assertAlmostEqual(pm1, far * 2000.0, delta=1.0)             # only the walks to the far place are on the links
        self.assertGreater(pm0, pm1)

    def test_routes_spread_over_near_shortest_paths(self):
        """On a grid many routes are equally short: the noise spreads an origin's trips over them, as the mean of its draws,
        rather than one. Thirty-two origins at one place draw alike (a draw is keyed to the origin's place), so the spread
        is an origin's own draws."""
        O_xy = np.array([[0.0, 0.0]]); O = np.array([[1000.0]]); D_xy = np.array([[500.0, 500.0]]); D = np.ones((1, 1))
        run = lambda xy, o, k: A.run(self.G, xy, self.G.attach(xy, k=1), o, D_xy, self.G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=3000)],
                                     procs=1, batch=4, draws=k)[0]
        L = run(O_xy, O, 32)
        self.assertGreater(int((L.sum(1)[:, 0] > 0).sum()), 20)
        self.assertLessEqual(int((run(np.repeat(O_xy, 32, 0), np.repeat(O, 32, 0), 1).sum(1)[:, 0] > 0).sum()), 20)

    def test_decay_shortens_trips(self):
        O_xy = np.array([[500.0, 500.0]]); O = np.array([[1.0]])
        xs, ys = np.meshgrid(np.arange(0, 1001, 100.0), np.arange(0, 1001, 100.0)); D_xy = np.column_stack([xs.ravel(), ys.ravel()]); D = np.ones((len(D_xy), 1))
        cols = [dict(o=0, d=0, beta=0.5, reach=3000), dict(o=0, d=0, beta=5.0, reach=3000)]
        _, st = A.run(self.G, O_xy, self.G.attach(O_xy, k=1), O, D_xy, self.G.attach(D_xy, k=1), D, cols, procs=1)
        mean = st['dsum'] / st['trips']
        self.assertGreater(mean[0], mean[1] * 1.5)

    def test_a_rider_walks_a_short_gap_and_no_long_one(self):
        """The fault of 8 December: a few metres of walk-only crossing between two cycleways closed the way to riders (the
        Harbour Bridge's south end). A rider now walks a bicycle across a gap of up to 30 m, at walking pace, and no further."""
        nx = np.array([0.0, 300.0, 318.0, 618.0, 718.0, 1018.0]); ny = np.zeros(6)
        a = np.array([0, 1, 2, 3, 4]); b = np.array([1, 2, 3, 4, 5]); L = np.array([300, 18, 300, 100, 300], np.float32)
        d = np.zeros((5, 8), np.uint8); d[:, 0] = [N.K['cycleway'], N.K['crossing'], N.K['cycleway'], N.K['footpath'], N.K['cycleway']]
        d[:, 1] = [N.RIDE, N.WALK, N.RIDE, N.WALK, N.RIDE]
        net = N.Net(dict(a=a, b=b, length=L, d=d, nkey=np.arange(6), nx=nx, ny=ny, id=np.arange(5), tx=np.zeros(5, int), ty=np.zeros(5, int),
                         idx=np.arange(5), mid=np.column_stack([(nx[a] + nx[b]) / 2, np.zeros(5)]), vs=np.arange(0, 11, 2),
                         vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.zeros(10), ntype=np.zeros(6, np.uint8), version='t', box=None))
        self.assertEqual(A.push_gaps(net).tolist(), [False, True, False, False, False])
        G = A.Graph(net, 'ride')
        from scipy.sparse.csgraph import dijkstra as dj
        dist = dj(coo_matrix((G.cost, (G.src, G.dst)), shape=(6, 6)).tocsr(), indices=0)
        self.assertTrue(np.isfinite(dist[3])); self.assertFalse(np.isfinite(dist[4]))
        self.assertAlmostEqual(dist[2] - dist[1], 18 * A.PUSH, delta=0.1)

    def test_the_bake_marks_where_riders_walk(self):
        """Decision (b) of 8 December: the bake opens to riding the walk-only links of the push-gap rule and marks them with
        bit 7 of byte 1, "riders walk their bicycles here". A marked link is ridden at walking pace both ways (four times a
        level ride's cost a metre), whatever its kind or one-way tag, and carries riders' weeks as any riding link does.
        On a bake that marks them the pushed links are exactly the marked ones: the model's own rule does not run, since the
        marked links' ends are riding nodes and the rule would open walks beyond them (N's finding, 8 December). On an older
        bake, with no link marked, the rule finds the gaps itself."""
        nx = np.array([0.0, 300.0, 318.0, 618.0, 628.0, 928.0]); ny = np.zeros(6)
        a = np.array([0, 1, 2, 3, 4]); b = np.array([1, 2, 3, 4, 5]); L = np.array([300, 18, 300, 10, 300], np.float32)
        d = np.zeros((5, 8), np.uint8); d[:, 0] = [N.K['cycleway'], N.K['crossing'], N.K['cycleway'], N.K['footpath'], N.K['cycleway']]
        d[:, 1] = [N.RIDE, N.WALK | N.RIDE | N.ONEWAY | N.PUSHED, N.RIDE, N.WALK, N.RIDE]     # the bake marked the crossing; the footpath it left
        net_of = lambda d: N.Net(dict(a=a, b=b, length=L, d=d, nkey=np.arange(6), nx=nx, ny=ny, id=np.arange(5), tx=np.zeros(5, int), ty=np.zeros(5, int),
                                      idx=np.arange(5), mid=np.column_stack([(nx[a] + nx[b]) / 2, np.zeros(5)]), vs=np.arange(0, 11, 2),
                                      vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.zeros(10), ntype=np.zeros(6, np.uint8), version='t', box=None))
        net = net_of(d)
        self.assertEqual(net.pushed.tolist(), [False, True, False, False, False])
        self.assertEqual(A.gaps(net).tolist(), net.pushed.tolist())                     # exactly the marked ones
        G = A.Graph(net, 'ride')
        for e in np.nonzero(G.link == 1)[0]: self.assertAlmostEqual(G.cost[e], 18 * A.PUSH + A.EPS, places=3)
        self.assertEqual(sorted(G.dir[G.link == 1].tolist()), [0, 1])                    # both ways, one-way or not
        self.assertFalse((G.link == 3).any())                                            # the footpath the bake left stays closed
        self.assertTrue(net.ride[1])                                                      # riders' weeks are written on it
        old = d.copy(); old[1, 1] = N.WALK | N.ONEWAY                                     # an older bake, before bit 7
        net = net_of(old)
        self.assertEqual(A.gaps(net).tolist(), [False, True, False, True, False])
        self.assertTrue((A.Graph(net, 'ride').link == 3).any())

    def test_counts_meet_only_through_routes(self):
        """The fault of 8 December: counters matched to a dead-end spur or an island, where no route passes."""
        from modellib import counts as Cn
        net = grid_net(n=5)                       # a 5 x 5 grid: every link on a through-route
        self.assertTrue(Cn.through(net, net.walk).all())
        n0 = len(net.nkey)                        # a spur of two links off a corner, and an island of one loop (a triangle)
        a = np.r_[net.a, 0, n0, n0 + 2, n0 + 3, n0 + 4]; b = np.r_[net.b, n0, n0 + 1, n0 + 3, n0 + 4, n0 + 2]
        net2 = grid_net(n=5); net2.a, net2.b = a, b
        net2.nkey = np.arange(n0 + 5); net2.d = np.vstack([net.d] + [net.d[:1]] * 5)
        ok = Cn.through(net2, np.ones(len(a), bool))
        self.assertTrue(ok[:len(net.a)].all()); self.assertFalse(ok[len(net.a):].any())

    def test_a_count_meets_only_the_graphs_through_routes(self):
        """The review of c82caf4 (finding 8): with a mode's graph given, `on_routes` took every link of the graph, spurs and
        islands too, and no test saw it."""
        from modellib import counts as Cn
        net = grid_net(n=5); n0 = len(net.nkey); L0 = len(net.a)
        net.a = np.r_[net.a, 0, n0, n0 + 2, n0 + 3, n0 + 4]; net.b = np.r_[net.b, n0, n0 + 1, n0 + 3, n0 + 4, n0 + 2]
        net.nkey = np.arange(n0 + 5); net.d = np.vstack([net.d] + [net.d[:1]] * 5); net.id = np.arange(len(net.a))
        G = type('G', (), {'link': np.arange(len(net.a))})()
        ok = Cn.on_routes(net, {'walk': G})['walk']
        self.assertTrue(ok[:L0].all()); self.assertFalse(ok[L0:].any())

    def test_a_cycleway_closed_by_a_gap_is_no_spur(self):
        """The fault of 8 December, after riders could push across a gap: the Harbour Bridge's cycleway, closed to riding at
        its south end by 18 m of crossing, was pruned from riding's through-routes as a spur, and its counters were set
        against the streets beside it. A ring of cycleway closed by an 18 m crossing is now a through-route, the crossing
        excepted."""
        from modellib import counts as Cn
        nx = np.array([0.0, 300.0, 300.0, 0.0]); ny = np.array([0.0, 0.0, 18.0, 18.0])
        a = np.array([0, 1, 2, 3]); b = np.array([1, 2, 3, 0]); L = np.array([300, 18, 300, 18], np.float32)
        d = np.zeros((4, 8), np.uint8); d[:, 0] = [N.K['cycleway']] * 3 + [N.K['crossing']]; d[:, 1] = [N.RIDE] * 3 + [N.WALK]
        net = N.Net(dict(a=a, b=b, length=L, d=d, nkey=np.arange(4), nx=nx, ny=ny, id=np.arange(4), tx=np.zeros(4, int), ty=np.zeros(4, int),
                         idx=np.arange(4), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]), vs=np.arange(0, 9, 2),
                         vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(), ntype=np.zeros(4, np.uint8), version='t', box=None))
        self.assertFalse(Cn.through(net, net.ride).any())
        self.assertEqual(Cn.on_routes(net, {'ride': A.Graph(net, 'ride')})['ride'].tolist(), [True, True, True, False])

    def test_pairs_carry_what_the_table_gives(self):
        """An origin in unit 0 sends its trips to units 1 and 2 in the table's proportion, whatever the distance."""
        O_xy = np.array([[0.0, 0.0]]); O = np.array([[300.0]])
        D_xy = np.array([[200.0, 0.0], [1000.0, 1000.0]]); D = np.ones((2, 1))
        P = coo_matrix(([1.0, 2.0], ([0, 0], [1, 2])), shape=(3, 3))
        L, st = A.run(self.G, O_xy, self.G.attach(O_xy, k=1), O, D_xy, self.G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=0.0, reach=5000, pair=0)],
                      procs=1, pairs=[(P, np.array([0]), np.array([1, 2]))])
        self.assertAlmostEqual(float(st['dsum'][0] / st['trips'][0]), (100 * 200 + 200 * 2000) / 300 / 1.075 * 1.0, delta=60)


class TestArithmetic(unittest.TestCase):
    def test_scores_and_bands(self):
        y = np.array([100.0, 1000.0, 5000.0, 50.0]); p = np.array([150.0, 400.0, 16000.0, 200.0])
        s = F.scores(y, p)
        self.assertEqual((s['sites'], s['withinTwo'], s['withinThree']), (4, 1, 2))
        b = F.by_volume(y, p, p)
        self.assertEqual(b[0]['under'], 300); self.assertEqual(b[0]['sites'], 2); self.assertEqual(b[0]['withinTwo'], 1); self.assertEqual(b[0]['overstated'], 2)


class Bands(unittest.TestCase):
    def test_bands_by_what_the_page_knows(self):
        """The review of 4dd0d10 (finding 1): the page looks a link's record up by the model's people on an average weekday,
        and the bands were by the count, over whatever hours it counted (five peak hours for Sydney's riding). A site goes in
        the band of the model's whole weekday there; within two still compares the count with the model over its hours."""
        y = np.array([20000.0, 500.0, 40.0])       # counted over the hours each site counted
        p = np.array([2000.0, 450.0, 60.0])        # the model over the same hours
        v = np.array([2000.0, 1200.0, 150.0])      # the model's people on an average weekday at the site
        b = F.by_volume(y, p, v)
        self.assertEqual([(x['under'], x['sites'], x['withinTwo']) for x in b], [(300, 1, 1), (3000, 2, 1)])


class Record(unittest.TestCase):
    """The review of c82caf4 (finding 7): the test's record left out the sites where the model lays nobody (20 of Melbourne
    riding's 159, every one a miss) and the 23 sites matched to no link, and banded each site by the model's whole weekday
    summed over its links where the page looks a link's record up by what it shows on that link."""

    class T:
        def __init__(self, y, p, v, xy): self.y, self.p, self.v, self.xy = y, p, v, xy
        def weekday(self, P, Pf): return self.y, P
        def predict(self, S, form='sum', LG=None, full=False): return self.v if full else self.p
        def day(self, Pf): return Pf

    def setUp(self):
        self.y = np.array([100.0, 400.0, 2000.0]); self.p = np.array([0.0, 380.0, 1900.0]); self.v = np.array([0.0, 900.0, 2500.0])
        self.t = self.T(self.y, self.p, self.v, np.array([[0.0, 0.0], [1000.0, 0.0], [2000.0, 0.0]]))
        self.lo = {'sum': (self.p, self.v)}; self.fit = np.ones(3, bool); self.why = np.array([None] * 3, object)

    def test_where_the_model_lays_nobody_is_a_miss(self):
        b = F.by_volume(self.y, self.p, self.v)
        self.assertEqual([(x['under'], x['sites'], x['withinTwo']) for x in b], [(300, 1, 0), (1000, 1, 1), (3000, 1, 1)])

    def test_a_site_matched_to_no_link_is_a_miss(self):
        import model as M
        rows, _, _, every = M.test_table(self.t, self.lo, 'sum', self.fit, self.why, np.zeros(3, bool), None, None,
                                         unmatched=[(M.LEFT_OUT, 700.0)])
        r = rows[0]
        self.assertEqual((r['sites'], r['withinTwo'], r['unmatched']), (4, 2, 1))
        self.assertEqual(r['bands'][0], {'under': 300, 'sites': 2, 'withinTwo': 0, 'withinThree': 0, 'overstated': 0})
        self.assertEqual(r['baseline']['sites'], 4); self.assertEqual((every['sites'], every['unmatched']), (4, 1))

    def test_a_site_is_banded_by_what_the_page_shows(self):
        import model as M
        rows, _, _, _ = M.test_table(self.t, self.lo, 'sum', self.fit, self.why, np.zeros(3, bool), None, None,
                                     v_page=np.array([0.0, 4000.0, 12000.0]))
        self.assertEqual([(x['under'], x['sites']) for x in rows[0]['bands']], [(300, 1), (10000, 1), (30000, 1)])


class WalkingForItsOwnSake(unittest.TestCase):
    """The orchestrator's decision of 8 December 2026: the paths walked for their own sake chosen by the path, the walk
    carried along them, and the counts named for a park, a foreshore or a promenade tested apart."""

    def net(self):
        net = grid_net(n=5, step=100.0)          # links 0.. along x and y; footpaths by default
        own = np.isin(np.arange(len(net.id)), [0, 1, 2]); net.d[own, 0] = N.K['path']
        return net

    def test_the_paths_are_chosen_by_the_path(self):
        """A way of its own in a park is a park's path, a footpath beside a street there is not; a footpath near the shore
        is the foreshore's unless it is on a bridge; a link along a way named a promenade is the promenade's, one across it
        is not; a crossing is never any of them."""
        import shapely
        from modellib import leisure as Le
        net = self.net(); m = net.mid
        i_foot = int(np.nonzero((m[:, 0] == 100) & (m[:, 1] == 50))[0][0])
        park = shapely.box(-10, -10, 210, 60)                       # the three paths, and a footpath, in a park
        coast = shapely.linestrings([[0, 410], [400, 410]])           # 10 m above the top row
        net.d[int(np.nonzero((m[:, 1] == 400) & (m[:, 0] == 150))[0][0]), 1] |= N.BRIDGE
        prom = shapely.linestrings([[300, 205], [300, 295]])         # along the link x 300, y 200 to 300
        P, S, R = Le.choose(net, [park], [coast], [prom])
        self.assertEqual(P[[0, 1, 2]].tolist(), [True] * 3); self.assertFalse(P[i_foot]); self.assertEqual(int(P.sum()), 3)
        top = np.nonzero(m[:, 1] == 400)[0]
        self.assertEqual(S[top].tolist(), [not (net.flags[i] & N.BRIDGE) for i in top])
        along = int(np.nonzero((m[:, 0] == 300) & (m[:, 1] == 250))[0][0]); across = int(np.nonzero((m[:, 0] == 350) & (m[:, 1] == 300))[0][0])
        self.assertTrue(R[along]); self.assertFalse(R[across])
        net.d[along, 0] = N.K['crossing']; self.assertFalse(Le.choose(net, [park], [coast], [prom])[2][along])

    def test_the_trips_reaching_each_destination_are_told(self):
        """The walk for its own sake carries on from where its walks to the paths end: the run tells how many end at each."""
        net = grid_net(n=6, step=100.0); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[0.0, 0.0]]); D_xy = np.array([[500.0, 0.0], [200.0, 0.0]]); D = np.ones((2, 1))
        _, st = A.run(G, O_xy, G.attach(O_xy, k=1), np.array([[10.0]]), D_xy, G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=0.0, reach=3000)], procs=1, arrivals=True)
        np.testing.assert_allclose(st['arrive'][0], [5.0, 5.0], rtol=1e-6)
        _, st = A.run(G, O_xy, G.attach(O_xy, k=1), np.array([[10.0]]), D_xy, G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=5.0, reach=3000)], procs=1, arrivals=True)
        self.assertGreater(st['arrive'][0, 1], st['arrive'][0, 0]); self.assertAlmostEqual(float(st['arrive'].sum()), float(st['trips'][0]), places=4)

    def test_the_paths_record_is_by_the_link(self):
        """The review of 8 December 2026: a walking count is the paths' (tested apart, never in the fit) when more than half
        of its links are paths walked for their own sake (half is a tie, and the tie is the street's: the orchestrator's
        decision on the round at aee8348), whatever its name; a count named for a park on the street beside it stays in the
        streets' fit; riding keeps no paths' record."""
        from types import SimpleNamespace as NS
        paths = np.array([False, True, True, False])
        site = lambda name, links, mode='walk': NS(name=name, mode=mode, links=links, src='cos-walking-count-surveys', id='x:1', days=[5, 1, 1],
                                                    part=False, kept=None, on='path', weekday=lambda: 1000.0)
        S = [site('Hyde Park, near the fountain', [(1, 1.0)]), site('Park Street, beside Hyde Park', [(0, 1.0)]),
             site('George Street, Between Market Street and Park Street', [(1, 1.0), (2, 1.0)]), site('Half on a path', [(0, 1.0), (1, 1.0)]),
             site('Southbank Promenade', [(1, 1.0)], 'ride')]
        xy = np.zeros((len(S), 2))
        why, few, apart, fitset = F.sets(S, xy, 'sydney', paths, 'walk')
        self.assertEqual(apart.tolist(), [True, False, True, False, True]); self.assertEqual(fitset.tolist(), [False, True, False, True, False])
        np.testing.assert_allclose(F.on_paths(S, paths), [1.0, 0.0, 1.0, 0.5, 1.0])
        why, few, apart, fitset = F.sets(S[-1:], xy[-1:], 'sydney', paths, 'ride')
        self.assertEqual((apart.tolist(), fitset.tolist()), ([False], [True]))

    def test_a_count_tested_apart_learns_from_no_neighbour(self):
        """A count tested apart is predicted, by the fit and by the yardsticks, from the streets' counts more than CLUSTER_M
        from it: moving it or its neighbour leaves its predictions be, and it is never in the fit."""
        from types import SimpleNamespace as NS
        n = 6; xy = np.array([[0.0, 0], [100, 0], [1000, 0], [2000, 0], [3000, 0], [4000, 0]])
        y = np.array([500.0, 800, 300, 400, 200, 600]); rows = np.array([False, True, True, True, True, True]); apart = ~rows
        T = NS(xy=xy, sites=[NS(src='a')] * n)
        g = F.guesses(T, y, rows, apart); y2 = y.copy(); y2[[0, 1]] = [9000.0, 7000.0]
        g2 = F.guesses(T, y2, rows, apart)
        for k in g: self.assertAlmostEqual(g[k][0], g2[k][0])
        self.assertAlmostEqual(g['flat'][0], float(np.exp(np.median(np.log(y[2:])))))


class TheTest(unittest.TestCase):
    def test_every_site_within_250_m_is_left_out(self):
        """The review of 4dd0d10 (finding 6): complete linkage put sites 200 m apart in different groups, so a left-out site
        could have a neighbour within 250 m in its training set (94 of Melbourne's 187). Each site is now left out with
        every site within 250 m of it, as the words say."""
        xy = np.array([[0.0, 0.0], [200.0, 0.0], [400.0, 0.0], [600.0, 0.0]]); rows = np.ones(4, bool)
        self.assertEqual(F.training(xy, rows, 1).tolist(), [False, False, False, True])
        self.assertEqual(F.training(xy, rows, 3).tolist(), [True, True, False, False])

    def test_a_baseline_and_the_rank_beside_the_score(self):
        """No baseline was given: the other sites' median count comes within two of more of Melbourne's walking sites than
        the model does. Each score now carries the baseline, left out the same way, and the rank correlation."""
        xy = np.array([[0.0, 0.0], [1000.0, 0.0], [2000.0, 0.0], [3000.0, 0.0]]); rows = np.array([True, True, True, False])
        y = np.array([100.0, 400.0, 1600.0, 800.0])
        b = F.baseline(y, xy, rows)
        np.testing.assert_allclose(b, [800.0, 400.0, 200.0, 400.0])   # the others' median in logs; held out: the fitted sites'
        s = F.scores(y, np.array([90.0, 500.0, 3000.0, 700.0]))
        self.assertEqual(s['rank'], 1.0)


class BoundedFit(unittest.TestCase):
    """The review of c82caf4 (decision 1): the fit, a least squares in people with the survey's kilometres held, was worse
    at the sites it was not shown than the model as laid. The survey holds what it measures and no more; the walks to stops
    stand at their laid level; the other fitted components take one scale each, bounded within RATIO_LIMIT of their laid
    level, fitted to the counts with each miss measured in logs; and the fit is written only if it beats, at the sites left
    out with their neighbours, every simpler form."""

    def table(self, true, n=60, seed=3, big=None, stops=1.0):
        from types import SimpleNamespace as NS
        rng = np.random.default_rng(seed); B = len(F.BAND_KEYS)
        comps = [NS(key='walk.rail', kind='stops'), NS(key='walk.lunch', kind='lunch'), NS(key='walk.visitors', kind='visitors')]
        X = rng.lognormal(4, 1.5, (n, B, 3)); H = rng.lognormal(4, 1, (n, B))
        y = H + stops * X[:, :, 0] + X[:, :, 1:] @ np.asarray(true, float)
        if big is not None: y[0] *= big                                  # one station's crossing, counted at many times the model
        xy = np.column_stack([np.arange(n) * 1000.0, np.zeros(n)])
        return NS(y=y, H=H, X=X, Hf=H, Xf=X, age=np.zeros(n), fitted=comps, xy=xy, sites=[NS(src='s')] * n)

    def test_stops_and_held_stand_as_laid_and_each_scale_is_one_over_the_day(self):
        T = self.table([2.0, 0.5])
        S = F.fit_form(T, np.arange(60), 'fit')
        np.testing.assert_allclose(S[:, 0], 1.0)                         # the walks to stops, at their laid level
        np.testing.assert_allclose(S[:, 1:], np.tile([2.0, 0.5], (len(F.BAND_KEYS), 1)), rtol=1e-3)

    def test_the_walks_to_stops_stay_as_laid_whatever_the_counts_say(self):
        """The second review: with counts three times the walks to stops, a fit free to scale them would take them there.
        They come from counted boardings and the survey's walk to a stop, and stand at their laid level."""
        T = self.table([2.0, 0.5], stops=3.0)
        self.assertEqual(F.free(T).tolist(), [False, True, True])
        for form in ('level', 'fit'): np.testing.assert_allclose(F.fit_form(T, np.arange(60), form)[:, 0], 1.0)

    def test_misses_are_measured_in_logs(self):
        T = self.table([2.0, 0.5], big=40.0)                             # in people, one site of forty times would rule the fit
        S = F.fit_form(T, np.arange(60), 'fit')
        np.testing.assert_allclose(S[0, 1:], [2.0, 0.5], rtol=0.25)

    def test_no_scale_passes_its_bounds(self):
        for true, j, lim in (([40.0, 1.0], 1, F.RATIO_LIMIT), ([1.0, 0.001], 2, 1 / F.RATIO_LIMIT)):
            S = F.fit_form(self.table(true), np.arange(60), 'fit')
            self.assertAlmostEqual(S[0, j], lim); self.assertTrue(np.all((S >= 1 / F.RATIO_LIMIT - 1e-9) & (S <= F.RATIO_LIMIT + 1e-9)))
        T = self.table([40.0, 0.001])
        L = F.fit_form(T, np.arange(60), 'level')
        self.assertTrue(np.allclose(L[:, 1:], L[0, 1]) and 1 / F.RATIO_LIMIT <= L[0, 1] <= F.RATIO_LIMIT)
        np.testing.assert_allclose(F.fit_form(T, np.arange(60), 'laid'), 1.0)

    def test_the_fit_earns_its_place(self):
        s = lambda w, e: {'sites': 100, 'withinTwo': w, 'rmsLog': e}
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(60, 0.9), 'fit': s(70, 0.8)}), 'fit')
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(60, 0.9), 'fit': s(70, 0.95)}), 'level')    # the fit does not beat the level
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(49, 0.9), 'fit': s(55, 1.1)}), 'laid')      # nothing beats the model as laid
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(49, 1.1), 'fit': s(55, 0.9)}), 'fit')

    def test_the_yardsticks_are_left_out_as_the_fit_is(self):
        """The flat guess, a line on distance from the centre, and each source's level with distance, each predicting a
        site from the sites more than 250 m from it."""
        from types import SimpleNamespace as NS
        n = 40; d = np.arange(n) * 300.0; xy = np.column_stack([d, np.zeros(n)])
        src = ['a' if k % 2 else 'b' for k in range(n)]
        y = np.exp(8 - d / 1000) * np.where(np.array(src) == 'a', 3.0, 1.0)
        T = NS(xy=xy, sites=[NS(src=s) for s in src])
        g = F.guesses(T, y, np.ones(n, bool))
        np.testing.assert_allclose(g['sourceDistance'], y, rtol=1e-6)
        self.assertGreater(np.abs(np.log(g['distance'] / y)).max(), 0.5)  # one line for both sources misses each by its level
        self.assertEqual(set(g), {'flat', 'distance', 'sourceDistance'})

    def test_no_yardstick_sees_a_site_or_its_neighbours(self):
        """The second review: a yardstick shown the site it predicts, or a neighbour within 250 m, would pass the test above.
        Each guess at a site must not move when that site's count and its neighbour's move."""
        from types import SimpleNamespace as NS
        n = 30; xy = np.column_stack([np.arange(n) * 1000.0, np.zeros(n)]); xy[1] = xy[0] + [100.0, 0.0]
        src = ['a' if k % 2 else 'b' for k in range(n)]
        y = np.exp(8 - np.arange(n) / 10)
        T = NS(xy=xy, sites=[NS(src=s) for s in src])
        g0 = F.guesses(T, y, np.ones(n, bool))
        y2 = y.copy(); y2[[0, 1]] *= [50.0, 0.02]
        g1 = F.guesses(T, y2, np.ones(n, bool))
        for k in g0: np.testing.assert_allclose(g1[k][[0, 1]], g0[k][[0, 1]], rtol=1e-9, err_msg=k)
        self.assertFalse(all(np.allclose(g1[k][2:], g0[k][2:]) for k in g0))    # the others see them


class WeekBytes(unittest.TestCase):
    def test_volume_and_tide(self):
        self.assertEqual(int(W.volume_byte(np.array([0.0]))[0]), 0)
        self.assertEqual(int(W.volume_byte(np.array([1.0]))[0]), 14)
        self.assertEqual(int(W.volume_byte(np.array([1e9]))[0]), 255)
        H = np.zeros((2, 3, 24, 2), np.float32); H[0, 0, 7, 0] = 30; H[0, 0, 7, 1] = 10; H[1, 0, 8, :] = 5
        tb, share = W.tide_byte(H)
        self.assertEqual(int(tb[0]), round(0.75 * 255)); self.assertEqual(int(tb[1]), 128)


class WriteStep(unittest.TestCase):
    """The step after the bake replaces w and r and nothing else."""

    def make_city(self, d):
        links = []
        for i in range(5):
            line = [(10.0 * i + 400, 0.0, -500.0), (10.0 * i + 405, 0.0, -505.0)]
            links.append({'id': 100 + i, 'ends': (1000 + i, 2000 + i), 'line': line, 'kind': 'footpath', 'mapped': 2, 'walk': True, 'ride': i % 2 == 0,
                          'walkWeek': {'volume': 10, 'class': 0, 'tide': 128, 'basis': 'representative', 'source': 0},
                          'rideWeek': {'volume': 0, 'class': 0, 'tide': 128, 'basis': 'representative', 'source': 0}})
        os.makedirs(os.path.join(d, 'p')); os.makedirs(os.path.join(d, 'g'))
        codec.write(os.path.join(d, 'p', '0_0.bin'), {}, ptile.sections(0, 0, links))
        codec.write(os.path.join(d, 'g', '0_0.bin'), {}, {'x': np.arange(10, dtype='<i2')})
        for f in ('height.bin.gz', 'shore.bin.gz'):
            with open(os.path.join(d, f), 'wb') as fh: fh.write(gzip.compress(b'x', mtime=0))
        for f in ('shapes.json', 'places.json'):
            with open(os.path.join(d, f), 'w') as fh: fh.write('{}')
        with open(os.path.join(d, 'meta.json'), 'w') as fh: json.dump({'v': 'old', 'tiles': {'p': [[0, 0]]}}, fh)

    def test_only_weeks_change(self):
        from modellib import write as Wr
        d = tempfile.mkdtemp()
        try:
            self.make_city(d)
            before = gzip.open(os.path.join(d, 'p', '0_0.bin.gz')).read()
            net0 = N.load('test', root=d, city_path=d, procs=1)
            w = np.array([[200, 3, 140, 1 | (1 << 2)]] * 2, np.uint8)
            proof = Wr.write(d, {(0, 0): {'w': (np.array([1, 3]), w)}}, {'asof': 'x'}, procs=1)
            self.assertTrue(proof['ok'], proof)
            # the city's version changes with the weeks; the network's, which names the model's caches, does not
            net1 = N.load('test', root=d, city_path=d, procs=1)
            self.assertNotEqual(net0.bake, net1.bake); self.assertEqual(net0.version, net1.version)
            after = gzip.open(os.path.join(d, 'p', '0_0.bin.gz')).read()
            self.assertTrue(Wr.same_but_weeks(before, after)[0])
            _, s = ptile.read(os.path.join(d, 'p', '0_0.bin.gz'))
            self.assertEqual(s['w'][1].tolist(), [200, 3, 140, 5]); self.assertEqual(s['w'][0].tolist(), [10, 0, 128, 0])
            self.assertEqual(s['r'].tolist(), [[0, 0, 128, 0]] * 5)
            m = json.load(open(os.path.join(d, 'meta.json')))
            self.assertEqual(m['movement'], 'movement.json'); self.assertNotEqual(m['v'], 'old')
            self.assertEqual(m['v'], Wr.version(d))
            self.assertEqual(proof['otherFilesChanged'], [])
        finally:
            shutil.rmtree(d)

    def test_the_version_rests_on_the_stations(self):
        """The review of c82caf4 (finding 8): codec.py hashes stations.json into the city's version (paths.py's stations'
        nodes) and `write.version` did not, so a write after a change of stations alone would have named the city as before."""
        from modellib import write as Wr
        d = tempfile.mkdtemp()
        try:
            self.make_city(d)
            with open(os.path.join(d, 'stations.json'), 'w') as fh: fh.write('{"a": 1}')
            v1 = Wr.version(d, movement=False)
            with open(os.path.join(d, 'stations.json'), 'w') as fh: fh.write('{"a": 2}')
            self.assertNotEqual(Wr.version(d, movement=False), v1)
        finally:
            shutil.rmtree(d)

    def test_a_path_left_as_baked_is_counted_as_written(self):
        """A path the model leaves as baked keeps the bake's week, and the report's people are the section as written: the
        write gives the bake's people on the rows it kept (the third bakes again, where the report gave the model's)."""
        from modellib import write as Wr
        d = tempfile.mkdtemp()
        try:
            self.make_city(d)
            _, s0 = ptile.read(os.path.join(d, 'p', '0_0.bin.gz'))
            w = np.array([[200, 3, 140, 1 | (1 << 2)]], np.uint8)
            proof = Wr.write(d, {(0, 0): {'w': (np.array([1]), w), 'keep': {'w': np.array([0, 2])}}}, {'asof': 'x'}, procs=1)
            self.assertTrue(proof['ok'], proof)
            _, s = ptile.read(os.path.join(d, 'p', '0_0.bin.gz'))
            self.assertEqual(s['w'][[0, 2]].tolist(), s0['w'][[0, 2]].tolist())
            self.assertAlmostEqual(proof['kept']['w'], float((2 ** (s0['w'][[0, 2], 0] / 14.0) - 1).sum()))
        finally:
            shutil.rmtree(d)

    def test_a_killed_write_heals(self):
        """The review of 4dd0d10 (finding 7): a write killed part way left p/*.bin.new.gz strays that codec.py would hash and
        ship, and the rerun reported its proof failed and exited 0. A write now clears strays first, swaps the tiles in only
        when every one is written and proved, and a failed proof stops the command."""
        from modellib import write as Wr
        d = tempfile.mkdtemp()
        try:
            self.make_city(d)
            shutil.copy(os.path.join(d, 'p', '0_0.bin.gz'), os.path.join(d, 'p', '0_0.bin.new.gz'))
            w = np.array([[200, 3, 140, 1 | (1 << 2)]], np.uint8)
            proof = Wr.write(d, {(0, 0): {'w': (np.array([1]), w)}}, {'asof': 'x'}, procs=1)
            self.assertTrue(proof['ok'], proof)
            self.assertEqual(proof['strays'], ['p/0_0.bin.new.gz'])
            self.assertEqual(sorted(os.listdir(os.path.join(d, 'p'))), ['0_0.bin.gz'])
            with self.assertRaises(SystemExit): Wr.require(proof | {'ok': False})
        finally:
            shutil.rmtree(d)

    def test_one_mode_never_writes(self):
        """--mode walk alone would renumber the classes under riding's bytes: a write takes both modes or none."""
        import model as M
        with self.assertRaises(SystemExit): M.run('melbourne', stage='write', modes=('walk',))

    def test_asof_from_the_inputs(self):
        """movement.json's asof was the day's date, so the city's version changed every day: it is the inputs' month."""
        import model as M, time as _t
        real = _t.strftime
        try:
            _t.strftime = lambda *a, **k: '1999-01-01'
            self.assertEqual(M.Sources('melbourne').list[1]['asof'], M.inputs_asof('melbourne'))
            self.assertRegex(M.inputs_asof('melbourne'), r'^20\d\d-\d\d$')
        finally:
            _t.strftime = real

    def test_a_changed_section_is_caught(self):
        from modellib import write as Wr
        d = tempfile.mkdtemp()
        try:
            self.make_city(d)
            a = gzip.open(os.path.join(d, 'p', '0_0.bin.gz')).read()
            b = bytearray(a); r, _ = Wr._section_ranges(a); b[r['d'][0]] ^= 1
            self.assertFalse(Wr.same_but_weeks(a, bytes(b))[0])
        finally:
            shutil.rmtree(d)


def line_net(n, step=50.0):
    """A straight footpath of n nodes, step metres apart, as a Net: link i joins nodes i and i + 1."""
    nx = np.arange(n) * step; ny = np.zeros(n); a = np.arange(n - 1); b = a + 1; L = n - 1
    d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED
    return N.Net(dict(a=a, b=b, length=np.full(L, step, np.float32), d=d, nkey=np.arange(n), nx=nx, ny=ny, id=np.arange(L), tx=np.zeros(L, int),
                      ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, np.zeros(L)]), vs=np.arange(0, 2 * L + 1, 2),
                      vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.zeros(2 * L), ntype=np.zeros(n, np.uint8), version='t', box=None))


class Correction(unittest.TestCase):
    def setUp(self):
        from types import SimpleNamespace as NS
        self.NS = NS; self.net = line_net(41); self.G = A.Graph(self.net, 'walk', 'metric')

    def run_(self, links, ratios, strength=None, weight=None, pre=None):
        n = len(links); one = np.ones(n)
        return W.correction(self.net, self.G, [self.NS(links=[(i, 1.0)]) for i in links], np.array(ratios, float),
                            one if strength is None else np.array(strength, float), one if weight is None else np.array(weight, float),
                            np.full(40, 100.0) if pre is None else np.asarray(pre, float))

    def test_toward_the_count_never_past_it(self):
        """The fault of 8 December: a counter of 144 a day where the model laid 6 (ratio 24, held to four round it) raised the
        shared path beside it, which carried the route, from 620 to 2,496. Round a site a link moves toward its count and no
        further; its own links take the count in full."""
        pre = np.full(40, 100.0); pre[:3] = [6.0, 620.0, 10.0]
        f, share, who, counted = self.run_([0], [24.0], pre=pre)
        self.assertAlmostEqual(f[0], 24.0); self.assertTrue(counted[0]); self.assertFalse(counted[1:].any())
        self.assertAlmostEqual(f[1], 1.0)                       # 620 beside a count of 144: not raised
        self.assertTrue(1.0 < f[2] <= 4.0 and f[2] * 10 <= 144)  # 10 beside it: raised, held to four
        self.assertTrue((f[3:] <= 144 / 100 + 1e-9).all())       # 100 a link: never past the count

    def test_counts_blend_by_age_and_distance(self):
        """The review of 8 December: where two counts reached a link the nearer decided outright (a jump half way between
        two counters), and two counts on one link went by the file's order. The counts now blend, each weighing its
        strength times the fade as odds against the model's one, so that the newer and nearer weigh more, the correction
        runs on without a jump between counters, and the order of the sites changes nothing."""
        f, share, who, counted = self.run_([4, 33], [2.0, 0.5])
        lr = np.log(f); step = np.abs(np.diff(lr))[10:28]           # the middle half of the way between the two counters
        self.assertLess(step.max(), 0.06)                           # the nearer deciding jumped 0.4 half way
        self.assertTrue((np.diff(lr[5:33]) <= 1e-12).all())         # from the one count to the other, falling all the way
        g, *_ = self.run_([33, 4], [0.5, 2.0])
        np.testing.assert_allclose(f, g)                            # the order of the sites changes nothing
        # two counts on one link, both in full: the newer weighs more, whichever comes first
        for order in ([0, 1], [1, 0]):
            r = np.array([2.0, 0.5])[order]; w = np.array([1.0, (2 / 3) ** 2])[order]
            f, *_ = self.run_([20, 20], r, weight=w)
            self.assertGreater(f[20], 1.0); self.assertLess(f[20], 2.0)
        # a count corrected only in part (old) gives way on its link to one in full
        f, share, who, counted = self.run_([20, 20], [2.0, 0.5], strength=[1.0, 0.3], weight=[1.0, 0.3 * 2 / 3])
        self.assertAlmostEqual(f[20], 2.0); self.assertEqual(who[20], 0); self.assertTrue(counted[20])

    def test_a_count_corrects_the_days_it_counted(self):
        """The fault of 8 December: one factor, the count over the model over every hour counted, scaled a link's whole week.
        The Harbour Bridge walkway's survey counts 6,236 people on a weekday and 6,165 on a weekend day where the model lays
        755 and 99 (13%): one factor of 19.5 put its weekday at 14,700, 2.4 times its count. A count now corrects the days
        it counted, each by its own ratio, and a day no count speaks of takes the correction of the day whose counts weigh
        most at the link."""
        from types import SimpleNamespace as NS
        sites = [self.NS(links=[(36, 1.0)]), self.NS(links=[(3, 1.0)])]       # 1,650 m apart: neither reaches the other
        y3 = np.array([[6236.0, 6165.0, 6165.0], [1000.0, np.nan, np.nan]])
        pm3 = np.array([[755.0, 99.0, 99.0], [500.0, np.nan, np.nan]])
        pre3 = np.full((40, 3), 100.0); pre3[36] = pm3[0]; pre3[3] = [500.0, 80.0, 60.0]
        one = np.ones(2); pairs = W.reach(self.net, self.G, sites, [0, 1])
        f, share, who, counted = W.correct_days(pairs, 40, sites, y3, pm3, one, one, pre3)
        np.testing.assert_allclose(f[36] * pm3[0], y3[0])          # the walkway at its counts on every day
        np.testing.assert_allclose(f[3], 2.0)                       # a weekday count: the weekend takes the weekday's factor
        self.assertTrue(counted[36] and counted[3]); self.assertEqual((who[36], who[3]), (0, 1))
        np.testing.assert_allclose(f[4:15, 1:], f[4:15, :1].repeat(2, 1))   # round it, beyond the walkway's reach (1 km), the same
        # a link's weekend reaches a visitor through its class: the class is chosen on the corrected week
        H = np.random.default_rng(1).random((5, 3, 24, 2)).astype(np.float32); g = np.array([[1, 2, 3], [4, 1, 1], [1, 1, 1], [2, .5, 8], [62, 62, 62]], float)
        np.testing.assert_allclose(W.relevel(W.features(H), H.sum((2, 3)), g), W.features(H * g[:, :, None, None].astype(np.float32)), atol=1e-5)
        # each site's count and model by day, over the hours it counted that day
        hours = np.full((2, 3, 24), np.nan); hours[0, 0, 7:9] = 10.0; hours[0, 1, 7:19] = 5.0
        state = NS(daily={'weekday': 400.0, 'saturday': 150.0, 'sunday': None})         # the State's counters: daily means by day
        T = NS(sites=[NS(daily=None), state], hours=hours, known=np.isfinite(hours), daily_count=np.array([np.nan, 400.0]))
        import model as M
        np.testing.assert_allclose(M.site_counts(T), [[20.0, 60.0, np.nan], [400.0, 150.0, np.nan]])


class OwnCount(unittest.TestCase):
    """The review of c82caf4 (findings 2 and 3): what a count does to its own links and to those round it."""

    def setUp(self):
        from types import SimpleNamespace as NS
        self.NS = NS; self.net = line_net(41); self.G = A.Graph(self.net, 'walk', 'metric')

    def test_a_link_with_a_count_on_it_carries_that_count(self):
        """A link touching another counted link was taken as carried in full by that count too, and the two counts' logs
        were averaged: RMIT Building 14 counts 12,993 a weekday and was written 2,895, Arden Station's steps count 1,080 and
        were written 5. A link with a count on it is decided by that count alone, whatever is near."""
        NS = self.NS
        f, share, who, counted = W.correction(self.net, self.G, [NS(links=[(10, 1.0)]), NS(links=[(11, 1.0)])], np.array([4.0, 0.25]),
                                              np.ones(2), np.ones(2), np.full(40, 100.0))
        self.assertAlmostEqual(f[10], 4.0); self.assertAlmostEqual(f[11], 0.25)
        self.assertEqual((int(who[10]), int(who[11])), (0, 1)); self.assertTrue(counted[10] and counted[11])

    def test_the_fade_is_in_metres(self):
        """The hand-over says a count's pull fades with the metres along the network from it; it faded with the route's
        cost, which is metres only for a walker on the flat (here a route three times dearer than its metres)."""
        G = A.Graph(self.net, 'walk', 'metric'); G.cost = G.cost * 3.0
        f, *_ = W.correction(self.net, G, [self.NS(links=[(0, 1.0)])], np.array([2.0]), np.ones(1), np.ones(1), np.full(40, 100.0))
        self.assertAlmostEqual(np.log2(f[4]), np.exp(-150 / W.FADE_M), places=4)        # link 4 begins 150 m from link 0

    def test_a_count_of_every_day_pulls_as_hard_as_one_of_one(self):
        """A count speaking of more than one kind of day pulled the links round it harder than the hand-over says (0.70 of
        its ratio in logs at 200 m, not 0.45): each day's correction was blended against another day's, which the same count
        had made. A day borrows only from counts that do not speak of it."""
        sites = [self.NS(links=[(0, 1.0)])]; pairs = W.reach(self.net, self.G, sites, [0])
        for y3 in ([200.0, np.nan, np.nan], [200.0, 200.0, 200.0]):
            f, *_ = W.correct_days(pairs, 40, sites, np.array([y3]), np.full((1, 3), 100.0), np.ones(1), np.ones(1), np.full((40, 3), 100.0))
            self.assertAlmostEqual(np.log2(f[5, 0]), np.exp(-200 / W.FADE_M), places=4, msg=str(y3))
            if np.isfinite(y3[1]): np.testing.assert_allclose(f[5], f[5, 0])

    def test_a_junctions_arm_is_tied_at_most(self):
        """722 of Sydney's riding links were written observed, every one an arm of a junction's count, each taking the
        junction's ratio uncapped: the Cahill Expressway's on-ramp at Macquarie Street read 760 riders "counted here" (the
        model's 36 times a ratio of 21). An arm is tied at most, its ratio held within four."""
        pre = np.full(40, 100.0); pre[20] = 36.0
        f, share, who, counted = W.correction(self.net, self.G, [self.NS(links=[(20, 0.5), (21, 0.5)], junction=True)], np.array([21.0]),
                                              np.ones(1), np.ones(1), pre)
        self.assertFalse(counted.any()); self.assertLessEqual(f[20], W.RATIO_LIMIT + 1e-9); self.assertGreater(share[20], W.TIED_AT)

    def test_no_rider_walks_a_bicycle_as_counted(self):
        """Sixteen links the bake marks for riders walking their bicycles said they walked there "as counted" (486 at
        Swanston and Franklin Streets), from counts of riders on crossings. Such a link is tied at most."""
        counted = np.array([True, True, False]); share = np.array([1.0, 1.0, 0.5]); pushed = np.array([False, True, True])
        self.assertEqual(W.basis(counted, share, pushed).tolist(), [3, 2, 2])
        self.assertEqual(W.basis(counted, share).tolist(), [3, 3, 2])


class Observed(unittest.TestCase):
    """The review of c82caf4 (finding 2): the page's hour, a link's volume times its class's share, came within 25% of the
    counted hour in a third of hours at the counted sites, and the page says of them "as ... counted here". A link is
    observed only if the page's weekday hours hold its count within 25% in nine of ten hours of twenty people or more: in
    the classes the clustering gave, in another of the mode's, or in a class of its own; else it is tied."""

    @staticmethod
    def C(s, sat=0.5):
        s = np.asarray(s, float)
        return {'mode': 'walk', 'weekday': s.tolist(), 'saturday': s.tolist(), 'sunday': s.tolist(), 'level': {'saturday': sat, 'sunday': sat},
                'tidal': [0.0] * 24, 'daylight': 0.0, 'weather': 'utility'}

    def test_the_page_holds_the_count_or_the_link_is_tied(self):
        from types import SimpleNamespace as NS
        from modellib import observed as O
        import model as M
        peak = np.zeros(24); peak[[8, 17]] = 0.5; flat = np.zeros(24); flat[8:20] = 1 / 12
        y = np.full((3, 24), np.nan); y[0, 8:20] = 100.0                      # counted from 8 am to 8 pm, a hundred an hour
        how, gi, Vs, wd, we = O.try_classes(y, [self.C(peak), self.C(peak)], np.array([1.0, 3.0]), [(0, self.C(peak)), (1, self.C(flat))])
        self.assertEqual((how, gi, wd), ('reclassed', 1, (12, 12))); np.testing.assert_allclose(Vs, [300.0, 900.0])
        # a count like none of the classes waits for a class of its own, made from it, which holds it on the days it counted
        y2 = np.full((3, 24), np.nan); y2[0, 6:22] = np.linspace(50, 200, 16); y2[1, 10:16] = 400.0
        self.assertIsNone(O.try_classes(y2, [self.C(peak)], np.ones(1), [(0, self.C(peak)), (1, self.C(flat))]))
        one = {'y': y2, 'H': np.ones((3, 24)), 'vol': np.ones(1), 'base': self.C(peak), 'mode': 'walk'}
        new, res = O.own_classes([one], room=5)
        g, Vs, (n, w) = res[0]
        self.assertEqual((g, n, w), (0, 16, 16))
        np.testing.assert_allclose(O.page_day(Vs[0], new[0], 0)[6:22], y2[0, 6:22], rtol=1e-3)
        np.testing.assert_allclose(O.page_day(Vs[0], new[0], 1)[10:16], 400.0, rtol=1e-3)
        self.assertIsNone(O.own_classes([one], room=0)[1][0][0])               # no room: it will be written tied
        # in the week's bytes: kept, put in another class, or tied where a site gives only daily means (no hours to hold)
        T = NS(hours=np.stack([y, np.full((3, 24), np.nan)]), sites=[NS(src='s', name='a'), NS(src='s', name='b')])
        out = np.zeros((3, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 100.0, 50.0])); out[:, 3] = 3
        Hc = {0: np.ones((3, 24)), 1: 3 * np.ones((3, 24)), 2: np.ones((3, 24))}
        waiting, ck, every = M.observe(T, 'walk', {0: np.array([0, 1]), 1: np.array([2])}, Hc, np.zeros(3, int), out, [self.C(peak), self.C(flat)], 0)
        self.assertEqual(out[:, 3].tolist(), [3, 3, 2]); self.assertEqual(out[:2, 1].tolist(), [2, 2])
        self.assertEqual((ck['reclassed'], ck['dailyOnly'], waiting), (1, 1, []))
        self.assertEqual([e['key'] for e in every], [('walk', 0)])       # every site with hours, waiting or not; none daily only
        np.testing.assert_allclose(every[0]['H'], Hc[0] + Hc[1])

    def sites(self, n=6, seed=2):
        """n counted sites of one mode, every hour of every day: three pairs, each pair's weekdays alike within a few per
        cent and its weekends alike, the pairs unlike each other."""
        rng = np.random.default_rng(seed); out = []
        shapes = [np.exp(-0.5 * ((np.arange(24) - c) / 2.0) ** 2) + 0.05 for c in (8, 13, 18)]
        for q in range(n):
            y = np.stack([shapes[q // 2] * 1000 * (1 + 0.03 * rng.standard_normal(24))] * 3); y[1:] *= 0.6
            out.append({'key': ('walk', q), 'y': y, 'H': np.ones((3, 24)), 'vol': np.ones(1), 'base': self.C(np.full(24, 1 / 24)), 'mode': 'walk'})
        return out

    def test_the_sites_that_share_a_class_are_found_from_the_counts_alone(self):
        """The review of 21d9ced (counted by seed): with more sites waiting than room under 256 classes, k-means grouped the
        waiting sites, which the draw chose (steps 1 and 2 judge against the clustering's classes, the model's), and a group
        whose class failed its counts was written tied: ten of Melbourne's links observed on one seed were tied on the
        other. The groups are now made from every counted site's counts, waiting or not, and two join only if the class
        they share holds each member's count with room for the byte's rounding."""
        from modellib import observed as O
        every = self.sites()
        for waiting in ([every[0], every[1], every[2], every[4]], [every[1], every[2], every[3], every[5]]):
            new, res = O.own_classes(waiting, room=3, every=every)
            self.assertLessEqual(len(new), 3)
            self.assertTrue(all(g is not None for g, _, _ in res))                    # each holds its count: none tied
            got = {w['key'][1]: g for w, (g, _, _) in zip(waiting, res)}
            self.assertEqual(got[1], got[0] if 0 in got else got[1])
            if 2 in got and 3 in got: self.assertEqual(got[2], got[3])
            for w, (g, Vs, _) in zip(waiting, res): self.assertTrue(O.judge_days(w['y'], Vs, new[g])[0])
        # two sites whose shared class would not hold one of them are never joined while a pair that holds both is to hand
        odd = self.sites(); odd[1]['y'] = odd[1]['y'] * np.r_[np.full(12, 1.6), np.full(12, 0.6)][None]
        new, res = O.own_classes(odd, room=5, every=odd)
        g = [r[0] for r in res]
        self.assertNotEqual(g[0], g[1]); self.assertTrue(all(x is not None for x in g))
        self.assertEqual(len(new), 5)
        # with too little room for any pair that holds, the closest join all the same, and a member its class fails is tied
        self.assertTrue(any(r[0] is None for r in O.own_classes(odd, room=1, every=odd)[1]))
        self.assertAlmostEqual(O.ROUNDING, 2 ** (0.5 / 14) - 1)


    def test_two_sites_join_only_with_room_for_the_bytes_rounding(self):
        """Two sites share a class only if it holds each within JOIN_WITHIN (25% less twice a byte's half step) before
        rounding, so that rounding to the byte cannot take one of them past 25% as written: the closer pair, whose class
        holds one of them within 25% but not within that, stays apart while a farther pair that holds within it joins."""
        from modellib import observed as O
        site = lambda q, wd, we=None: {'key': ('walk', q), 'mode': 'walk', 'H': np.ones((3, 24)),
                                       'y': np.stack([wd, (wd if we is None else we) * 0.6, (wd if we is None else we) * 0.6])}
        g = np.ones(24); g[[10, 11, 12]] = 1.54
        shape = np.exp(-0.5 * ((np.arange(24) - 17) / 3.0) ** 2) * 1000 + 100
        every = [site(0, np.full(24, 100.0)), site(1, 100.0 * g, np.full(24, 100.0)), site(2, shape), site(3, shape * (1 + 0.2 * np.sin(2 * np.pi * np.arange(24) / 24)))]
        P = np.stack([O.profile(e['y'], e['H']) for e in every]); F = O.features(P)
        ab, cd = O.class_from(P[:2], {}), O.class_from(P[2:], {})
        self.assertLess(np.linalg.norm(F[0] - F[1]), np.linalg.norm(F[2] - F[3]))                       # the first pair is the closer
        self.assertTrue(O.holds(every[0]['y'], P[0], ab, O.WITHIN)); self.assertFalse(O.holds(every[0]['y'], P[0], ab))
        self.assertTrue(all(O.holds(every[q]['y'], P[q], cd) for q in (2, 3)))
        self.assertEqual(O.groups_of(every, 3)[0].tolist(), [0, 1, 2, 2])
        self.assertAlmostEqual(O.JOIN_WITHIN, O.WITHIN - 2 * O.ROUNDING)

    def test_place_own_finds_the_sharers_from_every_counted_site(self):
        """place_own hands own_classes every site with hours as well as those waiting: where the room asks for joins, a
        waiting site whose neighbour in its counts is not waiting still shares that neighbour's class, made from both
        (here 2 and 3 are the closest pair, and 0 and 1, both waiting, the next, which makes the room)."""
        import importlib
        from modellib import observed as O
        M = importlib.import_module('model')
        every = self.sites(); waiting = [dict(w, rows=np.array([q]), k=q) for q, w in enumerate(every) if q in (0, 1, 2)]
        out = np.zeros((6, 4), np.uint8); out[:, 1] = 1; out[:, 3] = 3          # written observed; a site its class fails goes tied
        classes = [None] + [self.C(np.full(24, 1 / 24))] * 253                                  # room for two
        n = M.place_own({'walk': (np.arange(6), out)}, classes, {'walk': (waiting, every)}, {'walk': {'observedCheck': {'hoursAfter': [0, 0, 0], 'weekendAfter': [0, 0, 0]}}})
        self.assertEqual(n, 2); self.assertEqual(out[[0, 1, 2], 3].tolist(), [3, 3, 3]); self.assertEqual(out[0, 1], out[1, 1])
        pair = O.class_from(np.stack([O.profile(e['y'], e['H']) for e in every[2:4]]), {})
        np.testing.assert_allclose(classes[int(out[2, 1])]['weekday'], pair['weekday'])

    def test_the_page_is_judged_as_written_and_on_every_day_counted(self):
        """The second review: three sites passed only before their volume was rounded to its byte, and at 6% of
        Melbourne's walking sites a Saturday was more than 25% off. The page's hours are judged as it reads them back, on
        each kind of day the count speaks of."""
        from modellib import observed as O
        flat = np.zeros(24); flat[8:18] = 0.1
        y = np.full((3, 24), np.nan); y[0, 8:18] = 100.0; y[0, [9, 13]] = 81.0
        self.assertTrue(O.judge(y[0], O.page_day(1000.0, self.C(flat), 0))[0])            # 100 an hour: within 25% of 81
        self.assertAlmostEqual(float(O.written(1000.0)), 1023.0, places=6)                  # its byte reads back 1,023
        self.assertFalse(O.judge_days(y, [1000.0], self.C(flat))[0])                       # 102.3: not within 25% of 81
        # a weekday the class holds, a Saturday counted at the weekday's level where the class has half
        y2 = np.full((3, 24), np.nan); y2[0, 8:18] = 100.0; y2[1, 8:18] = 100.0
        self.assertTrue(O.judge(y2[0], O.page_day(1000.0, self.C(flat), 0))[0])
        self.assertIsNone(O.try_classes(y2, [self.C(flat)], np.ones(1), [(0, self.C(flat))]))
        one = {'y': y2, 'H': np.ones((3, 24)), 'vol': np.ones(1), 'base': self.C(flat), 'mode': 'walk'}
        new, res = O.own_classes([one], room=5)
        self.assertEqual(res[0][0], 0)
        self.assertTrue(O.judge_days(y2, res[0][1], new[0])[0])


class TheGroupingMended(unittest.TestCase):
    """The orchestrator's mend 3 on the review of round eight (9 December 2026): the room under 256 is counted on the groups
    that need a class (a group with a site that waits), not on every counted site's; a quiet day is judged on its total,
    as observed.py says; and the five mutants of the grouping that passed every test (the reviewer's mutate9.py) fail."""

    @staticmethod
    def site(q, u, mode='walk'):
        u = np.asarray(u, float); u = u / u.sum()
        return {'key': (mode, q), 'mode': mode, 'y': np.stack([u * 24000, u * 14400, u * 14400]), 'H': np.ones((3, 24)),
                'vol': np.ones(1), 'base': Observed.C(np.full(24, 1 / 24))}

    @staticmethod
    def fam(block):
        """A day of hours 6 to 11 at `block` of it each and the rest sharing what is left."""
        u = np.full(24, (1 - 6 * block) / 18); u[6:12] = block; return u

    def family(self):
        """Sites 0, 1, 2 along one line (1 nearer 0 than 2); 3 and 4 alike; 5 and 6 farther apart than 1 and 2, nearer than
        0 and 2. The class of 0 and 1 holds both, of 5 and 6 both, of 0, 1 and 2 holds 1 and 2 but not 0."""
        from modellib import observed as O
        mor = np.exp(-0.5 * ((np.arange(24) - 8) / 2.0) ** 2) + 0.1; eve = np.exp(-0.5 * ((np.arange(24) - 18) / 3.0) ** 2) + 0.2
        ev2 = eve.copy(); ev2[18:24] *= 1.3
        every = [self.site(0, self.fam(0.030)), self.site(1, self.fam(0.036)), self.site(2, self.fam(0.045)),
                 self.site(3, mor), self.site(4, mor * 1.01), self.site(5, eve), self.site(6, ev2)]
        P = np.stack([O.profile(e['y'], e['H']) for e in every]); Fe = O.features(P)
        d = lambda a, b: float(np.linalg.norm(Fe[a] - Fe[b]))
        self.assertTrue(d(3, 4) < d(0, 1) < d(1, 2) < d(5, 6) < d(0, 2))
        self.assertLess(d(0, 2), min(d(a, b) for a in range(7) for b in range(7) if (a < 3) != (b < 3) or (a in (3, 4)) != (b in (3, 4)) and a > 2 and b > 2))
        holds = lambda m: [O.holds(every[q]['y'], P[q], O.class_from(P[m], {})) for q in m]
        self.assertEqual((holds([0, 1]), holds([5, 6]), holds([0, 1, 2])), ([True, True], [True, True], [False, True, True]))
        return every, P

    def test_the_closest_join_first_and_the_class_holds_every_member(self):
        """Mutants O3 (the class asked to hold only the two sites that meet) and O9 (the farthest pairs join first)."""
        from modellib import observed as O
        every, _ = self.family()
        self.assertEqual(O.groups_of(every, 4)[0].tolist(), [0, 0, 2, 3, 3, 5, 5])

    def test_with_too_little_room_the_closest_join_all_the_same(self):
        """Mutant O2 (never joining regardless): with room for one group, every site of the mode is in it."""
        from modellib import observed as O
        every, _ = self.family()
        self.assertEqual(O.groups_of(every, 1)[0].tolist(), [0] * 7)
        self.assertEqual(O.groups_of(every, 2)[0].tolist(), [0, 0, 0, 3, 3, 0, 0])

    def test_sites_of_two_modes_never_share_a_class(self):
        """Mutant O5: a walking count and a riding count with one week stay apart, whatever the room."""
        from modellib import observed as O
        mor = np.exp(-0.5 * ((np.arange(24) - 8) / 2.0) ** 2) + 0.1
        every = [self.site(0, mor), self.site(1, mor, 'ride'), self.site(2, self.fam(0.03))]
        lab = O.groups_of(every, 2)[0].tolist()
        self.assertNotEqual(lab[0], lab[1]); self.assertEqual(lab, [0, 1, 0])

    def test_the_room_is_counted_on_the_groups_that_need_a_class(self):
        """A class is made only for a group with a site that waits, so the joins stop when those groups fit the room: here
        three wait and there is room for two, one join of two that wait is enough, and a waiting site whose neighbour does
        not wait keeps a class made from its count alone. Counted on every site, the joins went on to join that neighbour."""
        from modellib import observed as O
        every, P = self.family()
        ev = [every[0], every[1], every[5], every[6]]; P4 = P[[0, 1, 5, 6]]          # the first pair the closer
        self.assertEqual(O.groups_of(ev, 2, need=[True, True, True, False])[0].tolist(), [0, 0, 2, 3])
        self.assertEqual(O.groups_of(ev, 2)[0].tolist(), [0, 0, 2, 2])           # every site needs a class where none is named
        # a join of a site that waits with one that does not saves no room, and the joins go on to one that does
        self.assertEqual(O.groups_of(ev, 2, need=[True, False, True, True])[0].tolist(), [0, 0, 2, 2])
        self.assertEqual(O.groups_of(ev, 3, need=[True, True, True, False])[0].tolist(), [0, 1, 2, 3])    # room for each
        # a group with a member that waits needs a class whatever else joins it: 0 and 1 join first and save nothing, so
        # their group with 2, which waits, saves one, and the joins stop there
        fam = [every[0], every[1], every[2], every[5], every[6]]
        self.assertEqual(O.groups_of(fam, 2, need=[True, False, True, True, True])[0].tolist(), [0, 0, 0, 3, 3])
        waiting = ev[:3]
        new, res = O.own_classes(waiting, room=2, every=ev)
        self.assertEqual(len(new), 2); self.assertTrue(all(r[0] is not None for r in res))
        self.assertEqual(res[0][0], res[1][0])
        self.assertEqual(new[res[2][0]]['weekday'], O.class_from(P4[[2]], ev[2]['base'])['weekday'])
        new, res = O.own_classes([ev[2]], room=1, every=ev)
        self.assertEqual(new[0]['weekday'], O.class_from(P4[[2]], ev[2]['base'])['weekday'])

    def test_a_quiet_day_is_judged_on_its_total(self):
        """A day with no hour of MIN_HOUR or more passed untested, and five of Melbourne's sites were written observed with a
        weekend day more than 25% from their own count (Enterprize Park's Saturday). It passes only if the page's total
        over the hours counted lies within 25% of the count's."""
        from modellib import observed as O
        y = np.full(24, np.nan); y[8:18] = 10.0                                   # a hundred people, none of the hours twenty
        self.assertEqual(O.judge(y, np.full(24, 12.4)), (True, 0, 0))
        self.assertEqual(O.judge(y, np.full(24, 12.6)), (False, 0, 0))
        self.assertEqual(O.judge(y, np.full(24, 7.6)), (True, 0, 0))
        self.assertEqual(O.judge(y, np.full(24, 7.4)), (False, 0, 0))
        self.assertEqual(O.judge(np.full(24, np.nan), np.full(24, 99.0)), (True, 0, 0))     # a day not counted is not judged
        self.assertEqual((O.judge(y, np.full(24, 10.9), 0.1)[0], O.judge(y, np.full(24, 11.2), 0.1)[0]), (True, False))   # the tolerance asked
        flat = np.zeros(24); flat[8:18] = 0.1
        yy = np.full((3, 24), np.nan); yy[0, 8:18] = 100.0; yy[1, 8:18] = 10.0
        self.assertTrue(O.judge_days(yy, [1000.0], Observed.C(flat, sat=0.1))[0])
        self.assertFalse(O.judge_days(yy, [1000.0], Observed.C(flat, sat=0.5))[0])         # 50 a Saturday hour against 10
        self.assertFalse(O.holds(yy, O.profile(yy, np.ones((3, 24))), Observed.C(flat, sat=0.5)))

    def test_observed_only_where_nine_in_ten_hours_hold_and_none_lies_beyond_forty_percent(self):
        """The orchestrator's round eleven: a counted link is written observed only where nine in ten of its tested hours
        lie within 25% of its count on each kind of day counted, and none beyond 40%; otherwise it is written tied (RMIT
        Building 14 was written observed with an hour beyond it). Every step judges so: its kept class, another class, a
        class of its own, and two sites share a class only if it holds each within the 40% less twice a byte's half step."""
        from modellib import observed as O
        self.assertEqual((O.WITHIN, O.SHARE, O.BEYOND, O.MIN_HOUR), (0.25, 0.9, 0.4, 20.0))
        self.assertAlmostEqual(O.JOIN_BEYOND, O.BEYOND - 2 * O.ROUNDING)
        y = np.full(24, np.nan); y[7:17] = 100.0                                            # ten hours tested
        p = np.full(24, 100.0)
        self.assertEqual(O.judge(y, p), (True, 10, 10))
        p1 = p.copy(); p1[7] = 135.0; self.assertEqual(O.judge(y, p1), (True, 10, 9))          # one hour 35% off: nine in ten
        p2 = p.copy(); p2[7] = 145.0; self.assertEqual(O.judge(y, p2), (False, 10, 9))         # one hour 45% off: beyond 40%
        p3 = p.copy(); p3[7] = 59.0; self.assertFalse(O.judge(y, p3)[0])                        # 41% under
        p4 = p.copy(); p4[7:9] = 130.0; self.assertFalse(O.judge(y, p4)[0])                     # eight in ten
        self.assertFalse(O.judge(y, p2, O.JOIN_WITHIN, O.JOIN_BEYOND)[0])
        p5 = p.copy(); p5[7] = 139.0; self.assertTrue(O.judge(y, p5)[0]); self.assertFalse(O.judge(y, p5, O.JOIN_WITHIN, O.JOIN_BEYOND)[0])
        # a site whose every class leaves one hour beyond 40% is written tied: no class passes, and its class of its own fails
        flat = np.zeros(24); flat[7:17] = 0.1
        yy = np.full((3, 24), np.nan); yy[0, 7:17] = 100.0; yy[0, 7] = 220.0                   # a peak hour the classes miss
        cls = [(0, Observed.C(flat))]
        self.assertIsNone(O.try_classes(yy, [Observed.C(flat)], np.array([1.0]), cls))
        self.assertFalse(O.judge_days(yy, [1000.0], Observed.C(flat))[0])
        # a shared class is asked that none lie beyond 40% too (round twelve: a mutant passed): nine hours 10% off and one
        # 45% off, and the class does not hold the site; with that hour 15% off, it does
        y9 = np.full((3, 24), np.nan); y9[0, 7:17] = 100.0; y9[0, 7] = 200.0
        self.assertFalse(O.holds(y9, np.zeros((3, 24)), Observed.C(flat)))
        y9[0, 7] = 120.0; self.assertTrue(O.holds(y9, np.zeros((3, 24)), Observed.C(flat)))

    def test_each_observed_site_is_measured_as_written(self):
        """Mend 3's measure, no rule changed: each site written observed, its tested hours as the page reads them back on
        each kind of day counted (tested, within 25%, beyond 40%, the worst hour's departure), and the sites that would be
        written tied under each of two rules: every tested hour within 25%; nine in ten within 25% and none beyond 40%."""
        from modellib import observed as O
        flat = np.zeros(24); flat[8:18] = 0.1; c = Observed.C(flat, sat=0.5)
        y = np.full((3, 24), np.nan); y[0, 8:18] = 100.0; y[1, 8:18] = 50.0
        V = float(O.written(1000.0))                                                     # 102.3 an hour as written
        r = O.as_written('a', 'src', y, [V], [c])
        self.assertEqual(r['days']['weekday'][:3], [10, 10, 0]); self.assertAlmostEqual(r['days']['weekday'][3], V / 1000 - 1, places=4)
        self.assertEqual(sorted(r['days']), ['saturday', 'weekday']); self.assertAlmostEqual(r['worst'], V / 1000 - 1, places=4)
        y2 = y.copy(); y2[0, 9] = 60.0; y2[0, 10] = 80.0                                 # one hour 70% over, one 28%
        r2 = O.as_written('b', 'src', y2, [V], [c])
        self.assertEqual(r2['days']['weekday'][:3], [10, 8, 1]); self.assertAlmostEqual(r2['worst'], V / 600 - 1, places=4)
        y3 = y.copy(); y3[0, 10] = 80.0                                                  # one hour 28% over
        r3 = O.as_written('c', 'src', y3, [V], [c])
        quiet = np.full((3, 24), np.nan); quiet[0, 8:18] = 10.0                          # no hour tested
        r4 = O.as_written('d', 'src', quiet, [V / 10], [c])
        self.assertIsNone(r4['worst'])
        m = O.observed_measure([r, r2, r3, r4])
        self.assertEqual(m['sites'], 4); self.assertEqual(m['withAnHourTested'], 3)
        self.assertEqual(m['wouldBeTied'], {'everyHourWithin25': 2, 'nineInTenNoneBeyond40': 1})
        np.testing.assert_allclose([m['worstHour'][k] for k in ('median', 'nineInTen', 'most')],
                                   np.round([np.median([r['worst'], r2['worst'], r3['worst']]), np.percentile([r['worst'], r2['worst'], r3['worst']], 90), r2['worst']], 4))
        self.assertEqual([x['name'] for x in m['list']], ['b', 'c', 'a', 'd'])          # the worst first
        # in the bake: the sites whose links are all written observed, each read back from the week's bytes and classes
        from types import SimpleNamespace as NS
        import model as M
        hours = np.stack([y, y2, y3]); sites = [NS(name=n_, src='src') for n_ in 'abc']
        out = np.zeros((4, 4), np.uint8); out[:, 0] = W.volume_byte(np.full(4, 1000.0)); out[:, 1] = 1; out[:, 3] = 3; out[2, 3] = 2
        rows = M.observed_rows(NS(hours=hours, sites=sites), {0: np.array([0]), 1: np.array([1, 2]), 2: np.array([3])}, out, [None, c])
        self.assertEqual([r['name'] for r in rows], ['a', 'c'])                         # b has a link written tied
        self.assertEqual(rows[1], r3)
        self.assertIn('observed_measure', TheBakesPieces.calls(self, M.run))

    def test_observe_hands_on_the_waiting_sites_among_every(self):
        """Mutant O10: a site that waits is among those whose counts find the groups."""
        from types import SimpleNamespace as NS
        import model as M
        peak = np.zeros(24); peak[[8, 17]] = 0.5; flat = np.zeros(24); flat[8:20] = 1 / 12
        y2 = np.full((3, 24), np.nan); y2[0, 6:22] = np.linspace(50, 200, 16); y2[1, 10:16] = 400.0
        y = np.full((3, 24), np.nan); y[0, 8:20] = 100.0
        T = NS(hours=np.stack([y, y2]), sites=[NS(src='s', name='a'), NS(src='s', name='b')])        # a Table's sites (round twenty-one, item 3)
        out = np.zeros((2, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([1200.0, 2000.0])); out[:, 3] = 3
        Hc = {0: np.ones((3, 24)), 1: np.ones((3, 24))}
        waiting, ck, every = M.observe(T, 'walk', {0: np.array([0]), 1: np.array([1])}, Hc, np.zeros(2, int), out, [Observed.C(peak), Observed.C(flat)], 0)
        self.assertEqual([w['key'] for w in waiting], [('walk', 1)])
        self.assertEqual([e['key'] for e in every], [('walk', 0), ('walk', 1)])


class Correctors(unittest.TestCase):
    def site(self, **k):
        from types import SimpleNamespace as NS
        s = dict(src='com-pedestrian-hourly', id='x', mode='walk', part=False, days=[250, 50, 50], period=['2025-12', '2026-11'], asof='2026-11', people=1000.0)
        s.update(k); p = s.pop('people')
        return NS(weekday=lambda: p, **s)

    def test_a_count_corrects_only_as_the_fit_takes_it(self):
        """The review of 8 December: the correction took counts the fit refuses (counted in part, or on too few days), gave
        age no weight, and asked no count whether it was plausible: Casey's Cranbourne High Street counter, 0.46 people a
        weekday, emptied its link and cut those round it by up to four. A count now corrects only where the fit would take
        it, as strongly as the fit weighs it by its age (in full within a year of the newest count); a pedestrian counter
        recording fewer than ten people a weekday was not counting, and is out of the fit, the test and the correction."""
        xy, asof = (0.0, 0.0), '2026-11'
        st = lambda s: F.strength(s, 'melbourne', xy, asof)
        self.assertEqual(st(self.site()), 1.0)
        cranbourne = self.site(src='casey-pedestrian-hourly', people=0.46, days=[62, 13, 11])
        self.assertTrue(F.thin(cranbourne)); self.assertEqual(st(cranbourne), 0.0)
        self.assertEqual(st(self.site(src='casey-pedestrian-hourly', people=627.0)), 1.0)   # held out of the fit for the test, a count all the same
        self.assertFalse(F.thin(self.site(mode='ride', src='com-transport-activity-counts', people=0.99, days=[107, 22, 22])))  # few riders on a garden path
        self.assertEqual(st(self.site(part=True)), 0.0)
        self.assertEqual(st(self.site(src='com-transport-activity-counts', days=[5, 1, 1])), 0.0)
        self.assertEqual(st(self.site(mode='ride', src='tfnsw-bike-shed-usage')), 0.0)
        self.assertEqual(st(self.site(mode='ride', src='com-super-tuesday-bike-counts', days=[1, 0, 0])), 0.0)
        self.assertAlmostEqual(st(self.site(period=['2024-01', '2024-11'])), 2 / 3)       # two years before the newest: a third less
        # the strength carries into the correction: a lone count moves its link by its strength in logs, and the links
        # round it by its strength times the fade
        from types import SimpleNamespace as NS
        net = line_net(21); G = A.Graph(net, 'walk', 'metric')
        f, share, who, counted = W.correction(net, G, [NS(links=[(0, 1.0)])], np.array([2.0]), np.array([0.5]), np.array([0.5]), np.full(20, 100.0))
        self.assertAlmostEqual(np.log(f[0]), 0.5 * np.log(2.0)); self.assertAlmostEqual(share[0], 0.5); self.assertFalse(counted.any())
        self.assertAlmostEqual(np.log(f[3]), 0.5 * np.exp(-100 / W.FADE_M) * np.log(2.0), places=4)


class Junctions(unittest.TestCase):
    def plus(self, cuts):
        """A '+' junction at (0, 0): four arms of 100 m, each cut into links at the distances `cuts` from the centre (a cut of
        None runs east to west through the centre as one link, without a node there)."""
        pts, a, b = [np.zeros(2)], [], []
        def node(x):
            pts.append(np.asarray(x, float)); return len(pts) - 1
        if cuts is None:
            w, e = node((-100, 0)), node((100, 0)); a.append(w); b.append(e)
            for v in ((0, 100), (0, -100)): a.append(0); b.append(node(v))
        else:
            for v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                prev = 0
                for c in list(cuts) + [100.0]:
                    q = node(np.array(v) * c); a.append(prev); b.append(q); prev = q
        P = np.array(pts); a = np.array(a); b = np.array(b); L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['cycleway']; d[:, 1] = N.RIDE
        return N.Net(dict(a=a, b=b, length=np.hypot(*(P[a] - P[b]).T).astype(np.float32), d=d, nkey=np.arange(len(P)), nx=P[:, 0], ny=P[:, 1],
                          id=np.arange(L), tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=(P[a] + P[b]) / 2, vs=np.arange(0, 2 * L + 1, 2),
                          vx=np.column_stack([P[a, 0], P[b, 0]]).ravel(), vy=np.column_stack([P[a, 1], P[b, 1]]).ravel(),
                          ntype=np.zeros(len(P), np.uint8), version='t', box=None))

    def footways(self, order=None):
        """Two footways 4 m apart from x = 0 to 30, joined at both ends: the first in three pieces (cut at 10 and 20 m), the
        second in one. Links in the given order (a permutation of the five), as a file might hold them."""
        nx = np.array([0.0, 10, 20, 30, 0, 30]); ny = np.array([0.0, 0, 0, 0, 4, 4])
        a = np.array([0, 1, 2, 4, 0]); b = np.array([1, 2, 3, 5, 4]); ids = np.array([11, 12, 13, 14, 15])
        a = np.r_[a, 3]; b = np.r_[b, 5]; ids = np.r_[ids, 16]                      # the second rung
        o = np.arange(len(a)) if order is None else np.asarray(order)
        a, b, ids = a[o], b[o], ids[o]; L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED
        return N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(6), nx=nx, ny=ny, id=ids,
                          tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                          vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                          ntype=np.zeros(6, np.uint8), version='t', box=None))

    def matched(self, net, x, y=1.0):
        from modellib import counts as Cn
        s = Cn.Site.__new__(Cn.Site)
        s.__dict__.update(id='t:1', src='com-pedestrian-hourly', mode='walk', name='t', lon=x, lat=y, on=None, period=None, links=[], dist=np.inf)
        Cn.match(net, [s], type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        return sorted(int(net.id[i]) for i, w in s.links)

    def test_a_count_takes_one_piece_of_each_footway(self):
        """The fault found in the look at three count lines (8 December): the bake cuts a footway into pieces at every
        node, and a site took every parallel link within 8 m of its point, so the pieces before and after the point were
        summed as if they ran side by side and the people passing were counted once on each (the Swanston Street crossing
        three times, Little Bourke Street's footpath six). A site takes one piece of each footway: the one that spans its
        point along the way. Footways side by side are still summed."""
        self.assertEqual(self.matched(self.footways(), 15.0), [12, 14])              # the middle piece, and the other footway

    def test_a_point_on_a_node_takes_one_side(self):
        """A point on the node between two pieces takes one of them, not both: the piece further east (further north on a
        way running due north), whatever the order of the links in the file."""
        for order in (None, [5, 3, 2, 1, 0, 4], [2, 0, 4, 1, 5, 3]):
            self.assertEqual(self.matched(self.footways(order), 10.0), [12, 14])

    def test_a_footway_broken_at_the_point_still_counts(self):
        """The mend's own fault, found on the second bakes (George Street between Park and Bathurst Streets, Bourke Street
        between Portman Street and Botany Road): where a footway is broken at the point, by a crossing of a side street
        (which a footway's count is never set against) or a gap in the mapping, no piece of it reached the point and the
        footway was dropped. A line's pieces either side of the break are one line, and its piece nearest the point along
        the way is taken (the further east of two as near); a footway that ends short of the point (the third, south of
        the first) is not."""
        nx = np.array([0.0, 10, 14, 30, 0, 30, 0, 8]); ny = np.array([0.0, 0, 0, 0, 4, 4, -3, -3])
        a = np.array([0, 1, 2, 4, 0, 3, 6, 0, 7]); b = np.array([1, 2, 3, 5, 4, 5, 7, 6, 1])
        ids = np.array([21, 22, 23, 24, 25, 26, 27, 28, 29]); L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[1, 0] = N.K['crossing']; d[:, 1] = N.WALK | N.SEALED
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(8), nx=nx, ny=ny, id=ids,
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(8, np.uint8), version='t', box=None))
        self.assertEqual(self.matched(net, 12.0), [23, 24])

    def test_a_riding_line_past_the_end_of_its_path_keeps_the_path(self):
        """A riding count line 2 m past the end of its path, where the path meets two others at a T: no line parallel to
        the path passes the point, and a site matched alone then takes its nearest piece; a line of a street's cross-section
        took nothing. On N's second bakes no section's links change by it: another line of the same section held the piece."""
        nx = np.array([0.0, 10, 10, 10]); ny = np.array([0.0, 0, 10, -10])
        a = np.array([0, 1, 1, 2, 3]); b = np.array([1, 2, 3, 0, 0]); ids = np.array([31, 32, 33, 34, 35]); L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['path']; d[:, 1] = N.WALK | N.RIDE | N.SEALED
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(4), nx=nx, ny=ny, id=ids,
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(4, np.uint8), version='t', box=None))
        from modellib import counts as Cn
        s = Cn.Site.__new__(Cn.Site)
        s.__dict__.update(id='t:2', src='com-transport-activity-counts', mode='ride', name='Edge, path', lon=12.0, lat=0.0, on='path',
                          period=None, days=[1, 0, 0], links=[], dist=np.inf, wd=np.ones(24), sa=np.ones(24), su=np.ones(24))
        out = Cn.match(net, [s], type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        self.assertEqual([int(net.id[i]) for i, w in out[0].links], [31])

    def test_a_survey_runs_along_the_street_it_names(self):
        """The fault the mend laid bare (William Street between College and Yurong Streets): a site ran along its nearest
        link, and a survey point on a main street beside a side street's corner ran along the side street. It runs along
        the street its source names: here both footpaths of Main Street (the north one broken at the point by the side
        street's crossing, so its nearest piece), and the north one alone where the survey names that side."""
        P = {0: (-30, 8), 1: (-5, 8), 2: (0, 8), 3: (5, 8), 4: (30, 8), 5: (-30, -8), 6: (30, -8), 7: (-5, 60), 8: (0, 60), 9: (5, 60)}
        E = [(41, 0, 1, 'footpath'), (42, 1, 2, 'crossing'), (43, 2, 3, 'crossing'), (44, 3, 4, 'footpath'), (45, 5, 6, 'footpath'),
             (46, 0, 5, 'footpath'), (47, 4, 6, 'footpath'), (48, 1, 7, 'footpath'), (49, 2, 8, 'street'), (50, 3, 9, 'footpath'),
             (51, 7, 8, 'footpath'), (52, 8, 9, 'footpath')]
        nx = np.array([P[k][0] for k in range(10)], float); ny = np.array([P[k][1] for k in range(10)], float)
        ids = np.array([e[0] for e in E]); a = np.array([e[1] for e in E]); b = np.array([e[2] for e in E]); L = len(E)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = [N.K[e[3]] for e in E]; d[:, 1] = N.WALK | N.SEALED
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(10), nx=nx, ny=ny, id=ids,
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(10, np.uint8), version='t', box=None))
        from modellib import counts as Cn, ways as Wy
        streets = Wy.Streets(['Main Street', 'Side Street', 'West Street', 'East Street'],
                             [[(-200, 0), (200, 0)], [(0, 8), (0, 60)], [(-150, -50), (-150, 50)], [(150, -50), (150, 50)]])
        grid = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})()
        def matched(name):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id='t:3', src='cos-walking-count-surveys', mode='walk', name=name, lon=1.0, lat=9.5, on=None, period=None,
                              days=[1, 0, 0], links=[], dist=np.inf, way=None, dirs=None)
            Cn.match(net, [s], grid, graphs=None, streets=streets)
            return sorted(int(net.id[i]) for i, w in s.links), s.way
        links, way = matched('Main Street, Between West Street and East Street')
        self.assertEqual(links, [44, 45]); self.assertEqual(way, 'the street it names (Main Street)')
        self.assertEqual(matched('Main Street, North side, between West Street and East Street')[0], [44])
        # a counter's compass directions are nominal (Sandridge Bridge, 43 degrees off north, counts "north and south"): they
        # choose between the ways at its point, a street's footpath and its cross street's, and reach no further
        def counter(x, y):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id='t:4', src='com-pedestrian-hourly', mode='walk', name='a counter', lon=x, lat=y, on=None, period=None,
                              days=[1, 0, 0], links=[], dist=np.inf, way=None, dirs=['North', 'South'])
            Cn.match(net, [s], grid, graphs=None, streets=streets)
            return sorted(int(net.id[i]) for i, w in s.links), s.way
        self.assertEqual(counter(8.0, 11.0), ([50], 'the directions it counts (North and South)'))    # at the corner: the cross street
        links, way = counter(17.0, 9.0)                                                                # mid-block: 12 m to the cross street
        self.assertEqual(links, [44]); self.assertIn('so its nearest link', way)

    def test_what_a_count_cannot_be_set_against(self):
        """The review of c82caf4 (findings 4 and 5) and the second review, rule by rule:
        - a City of Sydney survey named "George Street, Intersection of George Street and Liverpool Street" counts George
          Street's walkers there, as its "George Street, Between ..." surveys do: one piece of each walking line along
          George Street within the street's width (set against the junction's arms, two of three were over-stated);
        - a count whose named way runs across its link (a street, or across it for a crossing) is kept out;
        - a compass label is nominal (a trail's counter "north and south" however it runs) and keeps nothing out;
        - a count of a doorway, a lift, a barrier or a forecourt is not a street's, and is kept out;
        - riders counted on a crossing are the street's or the lane's, and are kept out."""
        from modellib import counts as Cn, ways as Wy
        grid = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})()
        net = grid_net(n=5, step=50.0)                 # footpaths 50 m apart: the intersection at (100, 100)
        streets = Wy.Streets(['George Street', 'Liverpool Street'], [[(100.0, -100.0), (100.0, 300.0)], [(-100.0, 100.0), (300.0, 100.0)]])
        s = Cn.Site.__new__(Cn.Site)
        s.__dict__.update(id='t:5', src='cos-walking-count-surveys', mode='walk', name='George Street, Intersection of George Street and Liverpool Street',
                          lon=100.5, lat=100.5, on=None, period=None, days=[1, 0, 0], links=[], dist=np.inf, way=None, dirs=None)
        Cn.match(net, [s], grid, graphs=None, streets=streets)
        self.assertFalse(getattr(s, 'junction', False)); self.assertIsNone(getattr(s, 'kept', None)); self.assertEqual(len(s.links), 1)
        i = s.links[0][0]; self.assertEqual(net.nx[net.a[i]], net.nx[net.b[i]])       # along George Street, north and south
        c = Cn.Site.__new__(Cn.Site)        # a compass label, east and west, on a footpath running north and south
        c.__dict__.update(id='t:6', src='com-pedestrian-hourly', mode='walk', name='Melbourne Convention Exhibition Centre', lon=101.0, lat=25.0,
                          on=None, period=None, days=[300, 60, 60], links=[], dist=np.inf, way=None, dirs=['east', 'west'], wd=np.full(24, 100.0), daily=None)
        Cn.match(net, [c], grid, graphs=None)
        self.assertIsNone(F.kept_out(c)); self.assertNotIn('runs across', c.way)
        sq = grid_net(n=2, step=100.0)                 # a survey of Main Street, running east and west, where only a north-south way passes
        m = Cn.Site.__new__(Cn.Site)
        m.__dict__.update(id='t:8', src='cos-walking-count-surveys', mode='walk', name='Main Street, Between West Street and East Street',
                          lon=1.0, lat=50.0, on=None, period=None, days=[1, 0, 0], links=[], dist=np.inf, way=None, dirs=None)
        Cn.match(sq, [m], grid, graphs=None, streets=Wy.Streets(['Main Street'], [[(-50.0, 50.0), (150.0, 50.0)]]))
        self.assertEqual(m.kept, F.ACROSS); self.assertIn('runs across', m.way)
        from types import SimpleNamespace as NS
        site = lambda name, **k: NS(**({'name': name, 'src': 'com-transport-activity-counts', 'mode': 'walk', 'on': 'path', 'days': [300, 60, 60], 'part': False,
                                         'weekday': lambda: 1000.0} | k))
        for name, why in (('Swanston St, elevator Entrance', F.DOOR), ('Arden Station, entrance, north', F.DOOR), ('Grattan St, path, entrance', None),
                          ('Swanston St, path, LHS', None)):
            self.assertEqual(F.kept_out(site(name)), why, name)
        self.assertEqual(F.kept_out(site('Flinders Underpass - Myki Barriers', src='com-pedestrian-hourly', on=None)), F.DOOR)
        self.assertEqual(F.kept_out(site('Customs House Forecourt, Customs House Forecourt', src='cos-walking-count-surveys', on=None)), F.DOOR)
        # a car park's crossing is its doorway, when its name says so (the orchestrator's round of 8 December 2026); its footpath is the street's
        self.assertEqual(F.kept_out(site('114 Flinders Street Car Park Crossing', src='com-pedestrian-hourly', on=None)), F.DOOR)
        self.assertIsNone(F.kept_out(site('114 Flinders Street Car Park Footpath', src='com-pedestrian-hourly', on=None)))
        self.assertEqual(F.kept_out(site('Swanston St, crossing, south', mode='ride', on='crossing')), F.CROSSING_RIDERS)
        self.assertIsNone(F.kept_out(site('Swanston St, crossing, south', on='crossing')))           # its walkers are the crossing's

    def test_two_counts_on_one_link(self):
        """Count lines of one camera a few metres apart, which the nearest link cannot tell apart, shared a link and each
        corrected it as if it were the whole (Swanston Street's path LHS, 28,167 a day, and RHS, 17,437, on one footpath).
        The two halves of a path are summed into one count of it; any other count sharing a link is kept out."""
        from modellib import counts as Cn
        def mk(id, name, links, v, src='com-transport-activity-counts', period=('2025-11', '2026-11')):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=id, src=src, mode='walk', name=name, lon=0, lat=0, on='path', period=list(period), days=[300, 60, 60], links=[(i, 1.0) for i in links],
                              dist=1.0, wd=np.full(24, v), sa=np.full(24, v), su=np.full(24, v), we=None, daily=None)
            return s
        sites = [mk('a', 'Swanston St, path, LHS', [7], 10.0), mk('b', 'Swanston St, path, RHS', [7], 5.0), mk('c', 'Swanston St, path, steps', [9], 1.0),
                 mk('d', 'Shrine Of Remembrance, path, LHS', [3], 2.0), mk('e', 'Shrine Of Remembrance, path, south', [3], 3.0),
                 mk('f', 'Shrine Of Remembrance, path, north', [3, 4], 3.0), mk('g', 'Royal Park, path', [4], 1.0, src='dtp-bicycle-volume-speed')]
        out = Cn.shared(sites)
        self.assertEqual([s.id for s in out], ['a+b', 'c', 'd', 'e', 'f', 'g'])
        self.assertEqual(out[0].name, 'Swanston St, path, 2 count lines (LHS, RHS)'); np.testing.assert_allclose(out[0].wd, 15.0)
        self.assertEqual([getattr(s, 'kept', None) for s in out], [None, None] + [Cn.SHARED_WHY] * 4)

    def test_one_piece_of_each_line_for_a_section(self):
        """A section's count lines a few metres apart along the street each took the piece of a line at its own point, so
        the section held two pieces of one line in series (8 of Melbourne's 52 sections): one piece of each line now."""
        nx = np.array([0.0, 20, 40, 60, 60, 0]); ny = np.array([0.0, 0, 0, 0, 100, 100])       # a road in three pieces, closed by a loop 100 m off
        a = np.array([0, 1, 2, 3, 4, 5]); b = np.array([1, 2, 3, 4, 5, 0]); ids = np.array([61, 62, 63, 64, 65, 66]); L = 6
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['street']; d[:, 1] = N.WALK | N.RIDE | N.SEALED
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(6), nx=nx, ny=ny, id=ids,
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(6, np.uint8), version='t', box=None))
        from modellib import counts as Cn
        def line(id, x):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=id, src='com-transport-activity-counts', mode='ride', name='Main St, road', lon=x, lat=1.0, on='road', period=['2025-11', '2026-11'],
                              days=[300, 60, 60], links=[], dist=np.inf, wd=np.ones(24), sa=np.ones(24), su=np.ones(24), we=None, daily=None, dirs=None)
            return s
        out = Cn.match(net, [line('p', 15.0), line('q', 25.0)], type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        self.assertEqual(len(out), 1); self.assertEqual([int(net.id[i]) for i, _ in out[0].links], [62])

    def test_a_count_on_one_twin_is_set_against_the_twin_that_carries(self):
        """The orchestrator's rule for the joins round (9 December 2026): a count on one twin is set against both. Of a piece
        drawn twice the graph routes the walkers along one twin (here the crossing, before the footpath that repeats it),
        and a count could meet only that one: a pedestrian counter 1 m from the footpath twin, which no route takes, was set
        against the footpath 9 m off on the far side. It stands on the twin it lies on, and is set against the twin that
        carries the pair's walkers."""
        nx = np.array([0.0, 50, 100, 150, 0, 150]); ny = np.array([0.0, 0, 0, 0, -10, -10])
        a = np.array([0, 1, 1, 2, 4, 0, 3]); b = np.array([1, 2, 2, 3, 5, 4, 5]); ids = np.array([3, 7, 40, 5, 60, 61, 62]); L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[1, 0] = N.K['crossing']; d[:, 1] = N.WALK | N.SEALED
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[b] - nx[a], ny[b] - ny[a]).astype(np.float32), d=d, nkey=np.arange(6), nx=nx, ny=ny, id=ids,
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(6, np.uint8), version='t', box=None))
        from modellib import counts as Cn
        def counter():
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id='com-pedestrian-hourly:9', src='com-pedestrian-hourly', mode='walk', name='A footway', lon=75.0, lat=-1.0, on=None,
                              period=['2025-12', '2026-12'], days=[300, 60, 60], links=[], dist=np.inf, wd=np.ones(24), sa=np.ones(24), su=np.ones(24),
                              we=None, daily=None, dirs=None)
            return s
        grid = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})()
        G = A.Graph(net, 'walk', 'metric')
        self.assertEqual(G.carried_by.tolist(), [-1, -1, 1, -1, -1, -1, -1])           # the crossing carries the pair
        [s] = Cn.match(net, [counter()], grid, graphs={'walk': G})
        self.assertEqual([int(net.id[i]) for i, _ in s.links], [7]); self.assertAlmostEqual(s.dist, 1.0, places=3)
        # as it was: the footpath twin no route takes was no place for a count, and the count stood on the far side's footpath
        G.carried_by[:] = -1
        [s] = Cn.match(net, [counter()], grid, graphs={'walk': G})
        self.assertEqual([int(net.id[i]) for i, _ in s.links], [60])

    def test_a_junctions_count_is_set_against_its_arms(self):
        """The review of c82caf4 (finding 8): `match` could set a junction's count against every link within 30 m of it, the
        short links inside the ring with the arms, and every test passed: `arms` was tested alone. Here the way east of a
        junction in a riding grid is cut 10 m from it; matched, its count stands on the four arms, a half each."""
        from modellib import counts as Cn
        g = grid_net(n=5, step=50.0)
        n0 = len(g.nkey); c = 2 * 5 + 2                         # the junction at (100, 100); the link east of it cut at (110, 100)
        e = int(np.nonzero((g.a == c) & (g.b == c + 1))[0][0])
        nx = np.r_[g.nx, 110.0]; ny = np.r_[g.ny, 100.0]; a = np.r_[g.a, n0]; b = g.b.copy(); b[e] = n0; b = np.r_[b, c + 1]; L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['cycleway']; d[:, 1] = N.RIDE
        net = N.Net(dict(a=a, b=b, length=np.hypot(nx[a] - nx[b], ny[a] - ny[b]).astype(np.float32), d=d, nkey=np.arange(n0 + 1), nx=nx, ny=ny, id=np.arange(L),
                         tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]),
                         vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(), vy=np.column_stack([ny[a], ny[b]]).ravel(),
                         ntype=np.zeros(n0 + 1, np.uint8), version='t', box=None))
        s = Cn.Site.__new__(Cn.Site)
        s.__dict__.update(id='t:7', src='city-of-sydney-bicycle-counts', mode='ride', name='Intersection of a and b', lon=100.5, lat=100.5, on=None,
                          period=None, days=[1, 0, 0], links=[], dist=np.inf, way=None, dirs=None)
        Cn.match(net, [s], type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        self.assertTrue(s.junction)
        self.assertEqual(sorted((int(i), w) for i, w in s.links), sorted([(len(net.a) - 1, 0.5)] + [(int(i), 0.5) for i in np.nonzero(((net.a == c) | (net.b == c)) & (np.arange(len(net.a)) != e))[0]]))

    def test_a_junction_counts_each_rider_once(self):
        """The review of 8 December: a junction's count was set against every riding link within 30 m of it, halved where
        one ended there, so a junction whose ways the network cut short of it counted each rider four times, the short links
        inside it with the arms. A junction's count is now set against its arms, the links that cross a ring round it, once
        each: a rider through it crosses the ring twice. However the junction is cut, a hundred riders on each way through
        it, east to west and north to south, are two hundred through it."""
        from modellib import counts as Cn
        for cuts in ([], [10.0], [40.0], [10.0, 20.0, 50.0], None):
            net = self.plus(cuts)
            links = Cn.arms(net, np.arange(len(net.a)), np.zeros(2))
            flow = np.full(len(net.a), 100.0)
            self.assertAlmostEqual(sum(w * flow[i] for i, w in links), 200.0, msg=str(cuts))
            self.assertFalse(any(max(np.hypot(net.nx[net.a[i]], net.ny[net.a[i]]), np.hypot(net.nx[net.b[i]], net.ny[net.b[i]])) < Cn.RING_M for i, _ in links))   # nothing wholly inside


class CountOnly(unittest.TestCase):
    def test_a_count_the_model_missed_is_carried(self):
        """The review of 8 December: a counted site whose links the model laid nothing on kept nothing (a ratio over zero
        corrects nothing), and a site matched to no link went unremarked. A counted site's links now carry its count whatever
        the model laid, in the shape of the mode's week, scaled to the count over the hours it counted; and every site that
        matches nothing is listed with how far its nearest candidate lay."""
        from types import SimpleNamespace as NS
        from modellib import counts as Cn
        shape = np.ones((3, 24, 2)); shape[0, 8] = 3.0                        # the mode's week: a weekday peak at 8 am
        known = np.zeros((3, 3, 24), bool); known[0, 0, 7:10] = True             # site 0 counted 7 to 10 am on a weekday
        sites = [NS(links=[(5, 1.0), (6, 1.0)]), NS(links=[(9, 0.5), (10, 0.5), (11, 0.5), (12, 0.5)]), NS(links=[(20, 1.0)])]
        y = np.array([300.0, 1000.0, 50.0]); st = np.array([1.0, 1.0, 0.5])
        laid = W.lay(sites, known, y, st, shape, [0, 1, 2])
        self.assertAlmostEqual(sum(laid[i][0, 7:10].sum() for i in (5, 6)), 300.0)          # the count, over its hours
        self.assertAlmostEqual(laid[5][0, 8, 0] / laid[5][0, 7, 0], 3.0)                    # in the mode's shape
        self.assertAlmostEqual(sum(0.5 * laid[i][0].sum() for i in (9, 10, 11, 12)), 1000.0)  # a junction's arms, its daily mean
        self.assertAlmostEqual(laid[20][0].sum(), 25.0)                                      # an old count, by its strength
        far = [NS(id='a', name='Nowhere Lane', src='x', mode='walk', links=[], dist=55.0), NS(id='b', name='On it', src='x', mode='walk', links=[(1, 1.0)], dist=2.0),
               NS(id='c', name='Off the map', src='x', mode='ride', links=[], dist=np.inf)]
        self.assertEqual([(u['name'], u['metres']) for u in Cn.unmatched(far)], [('Nowhere Lane', 55.0), ('Off the map', None)])


class Reproducible(unittest.TestCase):
    def test_the_loads_do_not_depend_on_the_pool(self):
        """The review of 8 December: the blocks' loads were summed in float32 in the order the pool's workers finished, so
        two runs of the same inputs could differ in their last bits, and with them a volume byte at a band's edge (here 790
        cells of a small grid's loads, over four runs). The blocks are now summed in the order they were set, whatever
        finishes first."""
        net = grid_net(n=31, step=50.0); G = A.Graph(net, 'walk', 'metric'); rng = np.random.default_rng(0)
        O_xy = rng.uniform(0, 1500, (600, 2)); O = rng.lognormal(3, 2, (600, 1)); D_xy = rng.uniform(0, 1500, (300, 2)); D = rng.lognormal(0, 1, (300, 1))
        oa, da = G.attach(O_xy, k=1), G.attach(D_xy, k=1); cols = [dict(o=0, d=0, beta=1.0, reach=2000)]
        L1, _ = A.run(G, O_xy, oa, O, D_xy, da, D, cols, block=100.0, procs=1)
        for _ in range(4):
            L4, _ = A.run(G, O_xy, oa, O, D_xy, da, D, cols, block=100.0, procs=6)
            self.assertEqual(int((L4 != L1).sum()), 0)
        # the mean of each origin's draws, one to three of them, the same bytes whatever the number of processes (the review of b24c1c4)
        k = rng.integers(1, 4, 600)
        K1, _ = A.run(G, O_xy, oa, O, D_xy, da, D, cols, block=100.0, procs=1, draws=k, seed=7, group='walk.test')
        K6, _ = A.run(G, O_xy, oa, O, D_xy, da, D, cols, block=100.0, procs=6, draws=k, seed=7, group='walk.test')
        self.assertEqual(int((K6 != K1).sum()), 0); self.assertGreater(int((K1 != L1).sum()), 0)

    def test_a_large_block_lays_every_trip_along_its_route(self):
        """The review of c82caf4 (finding 8): scipy gives the predecessors as int32, and a block's edge key, parent times the
        nodes in the block, passes 2**31 once a block holds more than 46,341 nodes; the predecessors are widened before it is
        made, and no test held them to it. A grid of 48,400 nodes 10 m apart, one origin at a corner and one destination at
        the other: every trip is laid along the 438 links between them."""
        net = grid_net(n=220, step=10.0); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[0.0, 0.0]]); D_xy = np.array([[2190.0, 2190.0]]); O = np.array([[10.0]]); D = np.array([[1.0]])
        oa, da = G.attach(O_xy, k=1), G.attach(D_xy, k=1)
        L, _ = A.run(G, O_xy, oa, O, D_xy, da, D, [dict(o=0, d=0, beta=0.0, reach=6000)], block=5000.0, procs=1)
        self.assertGreater(len(G.x), 46341)
        self.assertAlmostEqual(float(L.sum()) / 10.0, 438.0, delta=0.5)

    def test_the_caches_know_what_they_rest_on(self):
        """The review of 8 December: a cached load or decay was named by the network, the trip ends and the component, but
        not by what the routes cost (the constants of walking's and riding's costs) nor by the survey totals the origins and
        the decays are drawn from, so a change to either left the old loads in use. Both are now in every cache's key."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        net = grid_net(n=5); net.d[:, 1] |= N.RIDE
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, 'shared', 'movement', 'melbourne'))
            tot = os.path.join(d, 'shared', 'movement', 'melbourne', 'totals.json')
            with open(tot, 'w') as f: f.write('{"areas": []}')
            inp = NS(city='melbourne', root=d, graph=lambda m: A.Graph(net, m))
            k0 = Ld.inputs_key(inp, 'ride')
            self.assertEqual(Ld.inputs_key(inp, 'ride'), k0)
            was = A.RIDE_PREF['footpath']; A.RIDE_PREF['footpath'] = was * 2
            try: self.assertNotEqual(Ld.inputs_key(inp, 'ride'), k0)
            finally: A.RIDE_PREF['footpath'] = was
            with open(tot, 'w') as f: f.write('{"areas": [1]}')
            self.assertNotEqual(Ld.inputs_key(inp, 'ride'), k0)
        finally:
            shutil.rmtree(d)


class StopWalks(unittest.TestCase):
    """Decision 2 of 8 December: the walks to and from stops are held to each city's survey. Melbourne's take VISTA's
    walking legs by the mode they lead to, from its unit records; Sydney's the Household Travel Survey's mean walking leg,
    the walk to a train kept at 749/480 of the walk to a bus or tram. Every target is a mean."""

    def held(self, city, root, vol):
        import types
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'movement'))
        import model as M
        from modellib import loads as Ld, components as Cm
        got, keep = {}, Ld.calibrate_stops
        Ld.calibrate_stops = lambda inp, c, target, what: (got.__setitem__(c.cls, (target, what)), (1.0, []))[1]
        cls = np.array(list(vol)); v = np.array(list(vol.values()), float)
        inp = types.SimpleNamespace(city=city, stops=types.SimpleNamespace(cls=cls, day=lambda what, day='weekday': v / 2))
        try:
            for c in vol: M.calibrate(inp, types.SimpleNamespace(kind='stops', cls=c, key='walk.' + c), Cm.parameters(ROOT), root)
        finally: Ld.calibrate_stops = keep
        return got

    def test_sydney_holds_the_survey_leg_and_the_published_proportion(self):
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        os.makedirs(os.path.join(root, 'shared', 'movement', 'sydney'))
        with open(os.path.join(root, 'shared', 'movement', 'sydney', 'totals.json'), 'w') as f:
            json.dump({'areas': [{'kind': 'gccsa', 'years': {'2023/24': {'trips': {'walkLeg': {'km': 0.5}}}, '2024/25': {'trips': {'walkLeg': {'km': 0.6}}}}}]}, f)
        got = self.held('sydney', root, {'rail': 100.0, 'tram': 0.0, 'bus': 300.0})
        self.assertEqual({c: w for c, (t, w) in got.items()}, {'rail': 'mean', 'tram': 'mean', 'bus': 'mean'})
        self.assertAlmostEqual(got['rail'][0] / got['bus'][0], 749 / 480, places=2)
        self.assertAlmostEqual((100 * got['rail'][0] + 300 * got['bus'][0]) / 400, 600, delta=1)

    def test_melbourne_takes_vistas_legs_by_mode(self):
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        d = os.path.join(root, '.geo', 'dl', 'ends', 'vista'); os.makedirs(d)
        head = ['tripid', 'dayType', 'trippoststratweight'] + [f'mode{i}' for i in range(1, 10)] + [f'dist{i}' for i in range(1, 10)]
        def trip(i, day, w, *legs):
            m = [l[0] for l in legs] + ['Not applicable'] * (9 - len(legs)); k = [str(l[1]) for l in legs] + [''] * (9 - len(legs))
            return [str(i), day, w] + m + k
        rows = [trip(1, 'Weekday', '1', ('Walking', 0.8), ('Train', 10), ('Walking', 0.6)),
                trip(2, 'Weekday', '2', ('Walking', 0.3), ('Tram', 2)),
                trip(3, 'Weekday', '1', ('Walking', 0.5), ('Public Bus', 3), ('Walking', 0.1), ('Train', 5), ('Walking', 1.0)),   # 0.1: a change
                trip(4, 'Weekend', '1', ('Walking', 5.0), ('Train', 10)),
                trip(5, 'Weekday', '1,500.0', ('Vehicle Driver', 4), ('Walking', 0.2))]
        import csv
        with open(os.path.join(d, 'trips_vista_2023_2024.csv'), 'w', newline='') as f: csv.writer(f).writerows([head] + rows)
        got = self.held('melbourne', root, {'rail': 1.0, 'tram': 1.0, 'bus': 1.0})
        self.assertEqual(got, {'rail': (800, 'mean'), 'tram': (300, 'mean'), 'bus': (500, 'mean')})


class HeldAndLaid(unittest.TestCase):
    """The orchestrator's round of 8 December 2026: lunch held to the survey's walks from work, the visitors laid from their
    counts at their laid level, the paths walked for their own sake naming a source of their own."""

    def test_lunch_is_the_surveys_walks_from_work(self):
        from modellib import components as Cm
        V = Cm.vista(ROOT); fw = V['fromWork']['weekday']
        comps = {c.key: c for c in Cm.components('melbourne', ROOT)}
        c = comps['walk.lunch']
        self.assertTrue(c.fixed); self.assertEqual(c.origin, 'from_work')
        np.testing.assert_allclose(c.rhythm['weekday'], np.asarray(fw['shares']) / sum(fw['shares']))
        self.assertEqual(Cm.from_work_rate('melbourne', ROOT)[0], fw['perWorker'])
        T = Cm.totals('sydney', ROOT); g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]
        self.assertAlmostEqual(Cm.from_work_rate('sydney', ROOT)[0], fw['perWorker'] * g['years'][y]['trips']['walk']['perPerson'] / V['all']['weekday']['walk']['perPerson'])
        self.assertAlmostEqual(Cm.trip_length('melbourne', c, ROOT)[0], fw['meanKm'] * 1000)
        # the visitors stand at their laid level: the walks between shops are the one walk the counts scale
        self.assertTrue(comps['walk.visitors'].fixed); self.assertEqual(comps['walk.visitors'].origin, 'visitors')
        self.assertEqual([k for k, c in comps.items() if c.mode == 'walk' and not c.fixed and c.kind != 'stops' and c.part != 'one'], ['walk.amenity', 'walk.centre'])
        self.assertEqual((comps['walk.centre'].part, comps['walk.centre.one'].part), ('fit', 'one'))      # the second at one, where the counts do not reach

    def test_no_walk_from_work_is_laid_twice(self):
        from modellib import components as Cm
        V = Cm.vista(ROOT); fw = V.pop('fromWork')
        for key in ('walk.school', 'walk.errands', 'walk.recreation'):
            ps = Cm.WALK_PURPOSES[key]; n = sum((fw['weekday']['byPurpose'].get(p) or {}).get('n', 0) for p in ps)
            without = Cm.purpose_share(V, 'walk', ps, less_work=True); V['fromWork'] = fw; held = Cm.purpose_share(V, 'walk', ps, less_work=True); V.pop('fromWork')
            self.assertAlmostEqual(without - held, n / V['rhythms']['walk']['weekday.all']['n'], msg=key)
        # walking for work is the Census's, laid by no share: its weekend level, and lunch's, are VISTA's as they stand (or
        # the stated tenth where VISTA's weekend has too few such walks)
        V['fromWork'] = fw; comps = {c.key: c for c in Cm.components('melbourne', ROOT)}
        lv = Cm.weekend_level(V, 'walk', ('work',)) or 0.1; self.assertGreater(lv, 0)
        self.assertEqual(comps['walk.work'].level, {'saturday': lv, 'sunday': lv}); self.assertEqual(comps['walk.lunch'].level, comps['walk.work'].level)
        self.assertGreater(sum(v['n'] for p, v in fw['weekday']['byPurpose'].items() if p in Cm.WALK_PURPOSES['walk.errands']), 0)

    def test_the_walks_laid_from_homes_leave_out_the_walks_from_work(self):
        """The review of 8 December 2026 (a mutation that passed every test): the walks laid from homes take their purposes'
        share less the walks from work and back, which walk.lunch lays from jobs."""
        from modellib import components as Cm, loads as Ld
        from types import SimpleNamespace as NS
        V = Cm.vista(ROOT); res = np.array([[100.0, 50.0]]); per = np.array([[2.0, 3.0]])
        fake = NS(root=ROOT, ends=NS(a=lambda k: res), rate_grid=lambda mode: (per, None, None), inner=np.ones((1, 2), bool))
        m = Ld.Inputs.origin_mass(fake, NS(origin='survey', mode='walk', key='walk.errands'))
        share = lambda lw: Cm.purpose_share(V, 'walk', Cm.WALK_PURPOSES['walk.errands'], less_work=lw)
        np.testing.assert_allclose(m, res * per * share(True))
        self.assertLess(share(True), share(False))

    def test_visitors_walk_from_each_place_by_its_count(self):
        from modellib import components as Cm, loads as Ld
        from types import SimpleNamespace as NS
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, 'shared', 'movement', 'x'))
            places = [{'ref': 'n1', 'name': 'A museum', 'kind': 'museum', 'lat': 0.00045, 'lon': 0.00045, 'visitors': 365000, 'year': '2024', 'src': 'wikidata'},
                      {'ref': 'n2', 'name': 'A lookout', 'kind': 'viewpoint', 'lat': 0.00045, 'lon': 0.00145},
                      {'ref': 'n3', 'name': 'A fountain', 'kind': 'fountain', 'lat': 0.00045, 'lon': 0.00245}]
            with open(os.path.join(d, 'shared', 'movement', 'x', 'visitors.json'), 'w') as f: json.dump({'places': places}, f)
            grid = NS(fwd=lambda lon, lat: (np.asarray(lon) * 1e5, np.asarray(lat) * 1e5))
            m = Ld.Inputs.visitor_mass(NS(city='x', root=d, ends=NS(grid=grid, x0=0.0, n0=0.0, cell=100, w=3, h=2)))
            self.assertAlmostEqual(m[0, 0], 1000 * Cm.VISITOR_WALKS)                                 # a count: its year's 365th, two walks a visit
            self.assertAlmostEqual(m[0, 1], Cm.VISITORS_BY_KIND['viewpoint'] / 365 * Cm.VISITOR_WALKS)   # else its kind's default
            self.assertEqual(m[0, 2], 0)                                                             # a kind the defaults do not name
        finally:
            shutil.rmtree(d)

    def test_wikidatas_latest_count(self):
        import visitors as Vi
        b = lambda q, v, t=None, r='Normal': {'item': {'value': 'http://www.wikidata.org/entity/' + q}, 'v': {'value': str(v)},
                                             'rank': {'value': f'http://wikiba.se/ontology#{r}Rank'}, **({'t': {'value': t}} if t else {})}
        got = Vi.latest([b('Q1', 100, '2019-01-01T00:00:00Z'), b('Q1', 200, '2023-01-01T00:00:00Z'), b('Q1', 300), b('Q2', 5), b('Q2', 7, r='Preferred')])
        self.assertEqual(got['Q1'], (200.0, '2023', 'normal')); self.assertEqual(got['Q2'], (7.0, None, 'preferred'))
        # a year of closure gives way to the latest year the place was open, even preferred (the National Gallery of Victoria)
        got = Vi.latest([b('Q3', 3200134, '2018-01-01T00:00:00Z'), b('Q3', 3033134, '2019-01-01T00:00:00Z'), b('Q3', 801699, '2021-01-01T00:00:00Z', 'Preferred'),
                         b('Q4', 9, '2020-01-01T00:00:00Z'), b('Q5', 4, '2021-01-01T00:00:00Z'), b('Q5', 6)])
        self.assertEqual(got['Q3'], (3033134.0, '2019', 'normal')); self.assertEqual(got['Q4'], (9.0, '2020', 'normal'))
        self.assertEqual(got['Q5'], (6.0, None, 'normal'))

    def test_the_paths_name_a_source_of_their_own(self):
        import model as M
        basis = np.array([1, 1, 2, 3, 0]); who = np.array([-1, -1, 0, 1, -1]); site_src = np.array([3, 4, 1])
        on = np.array([True, False, True, True, True])
        np.testing.assert_array_equal(M.link_sources(basis, who, site_src, on, 9), [9, 1, 3, 4, 9])   # a counted path keeps its count's
        np.testing.assert_array_equal(M.link_sources(basis, who, site_src), [1, 1, 3, 4, 1])
        S = M.Sources.__new__(M.Sources); S.list = [None, {'id': 'model', 'kind': 'model', 'name': 'the model'}]
        rec = {'written': {'sites': 6, 'withinTwo': 1, 'withinThree': 2, 'medianRatio': 0.13}, 'flat': {'withinTwo': 3}, 'distance': {'withinTwo': 4}, 'sound': False}
        i = S.paths('sydney', rec); e = S.list[i]
        self.assertEqual((i, e['kind'], e['fit']['sites'], e['fit']['withinTwo'], e['fit']['withinThree'], e['fit']['median']), (2, 'model', 6, 1, 2, 0.13))
        h = e['fit']['how']          # a visitor's sentence: only what is so, the page saying the record from the numbers
        self.assertIsNone(re.search(r'\d', h)); self.assertNotIn('fewer people', h); self.assertLess(len(h), 260)
        self.assertEqual(h, 'The counts on these paths are kept apart from the model\'s fit, as a test.')     # it shows on the walked set alone
        for w in ('survey', 'recreation', 'lays', 'from the walks'): self.assertNotIn(w, h)     # nothing of what the walkers are laid from
        self.assertEqual(S.list[S.paths('melbourne', rec)]['fit']['how'], h)
        self.assertIsNone(re.search(r"\b(no|nobody|nothing|none|own|sound|rms|yardstick)\b", h, re.I))
        self.assertNotIn('fit', S.list[S.paths('sydney', None)])


class Parameters(unittest.TestCase):
    """--parameters writes the model's section and leaves every other line of parameters.json as it was."""

    def test_only_the_model_section(self):
        from modellib import params as Pm
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, 'shared', 'movement'))
            src = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); dst = os.path.join(d, 'shared', 'movement', 'parameters.json')
            shutil.copy(src, dst)
            before = open(src, encoding='utf-8').read()
            calib = {'walk.rail': 1.8, 'walk.rail.how': {'target': 695, 'what': 'mean', 'tries': [[1.8, 690]], 'basis': 'VISTA'},
                     'walk.errands': 2.4, 'walk.errands.how': {'target': 815, 'what': 'mean', 'tries': [[2.4, 812]], 'basis': 'VISTA'}}
            Pm.record('melbourne', calib, root=d); Pm.record('sydney', calib, root=d); Pm.record('melbourne', calib, root=d)
            after = open(dst, encoding='utf-8').read()
            cut = before.index(',\n "model": {') if '\n "model": {' in before else len(before.rstrip()) - 2
            self.assertEqual(after[:cut], before[:cut])
            P = json.loads(after)
            self.assertEqual(sorted(P['model']['stopDecay']), ['melbourne', 'sydney'])
            self.assertEqual(P['model']['stopDecay']['melbourne']['rail']['value'], 1.8)
            self.assertEqual(P['model']['tripDecay']['sydney']['walk.errands']['standing'], 'computed')
            for city, v in P['model'].get('shopVisits', {}).items():      # computed by city, as the decays are
                self.assertEqual(v['standing'], 'computed'); self.assertGreater(v['value'], 0)
            for k, v in P['model'].items():
                if k not in Pm.ORDER: self.assertEqual(v['standing'], 'assumed'); self.assertIsNone(v['value']); self.assertIn('fallback', v)
            self.assertEqual({c: v['value'] for c, v in P['model']['sentenceFigure'].items()}, {'melbourne': 1.6, 'sydney': 0.8})     # kept through a record
            self.assertEqual(P['model']['stationsMissing'], json.loads(before)['model']['stationsMissing'])
        finally:
            shutil.rmtree(d)



class Words(unittest.TestCase):
    def test_the_choices_say_what_they_are(self):
        """parameters.json is bundled into the page, so its lines keep Viveka's rules for the site's words (8 December): each
        says what the value is and that it is assumed, once; no "no X has Y", no "nobody", no needless "own"."""
        import re
        from modellib import params as Pm
        bad = re.compile(r"\b(no|nobody|nothing|none|own)\b", re.I)
        for k, v in Pm.choices().items():
            self.assertIsNone(bad.search(v['why']), f'{k}: {v["why"]}')
            self.assertLessEqual(len(re.findall(r'\bassum', v['why'], re.I)), 1, k)

    def test_the_fiftieth_is_recorded_beside_the_fits_other_rules(self):
        """Decision 1 of round eight is a rule of the fit, so parameters.json records it as it does the scale's limits."""
        from modellib import params as Pm, fit as F
        c = Pm.choices()['fitNextToNothing']
        self.assertEqual(c['fallback'], F.NEXT_TO_NOTHING); self.assertIn('NEXT_TO_NOTHING', c['src']); self.assertEqual(c['standing'], 'assumed')



class WalksAboutACentre(unittest.TestCase):
    """The orchestrator's decision 9 of 8 December 2026: the walks about a centre, held at both ends, one scale fitted, and
    the left-out rule choosing between the model without them, with them, and with them beside the walks between shops."""

    def setUp(self):
        from modellib import loads as Ld
        self.Ld = Ld; self.net = grid_net(); self.G = A.Graph(self.net, 'walk', 'metric')

    def run_balanced(self, O_xy, O, D_xy, D, reach):
        G = self.G; oa, da = G.attach(O_xy, k=1), G.attach(D_xy, k=1); cols = [dict(o=0, d=0, beta=2.0, reach=reach)]
        O2, D2, how = self.Ld.balance(G, O_xy, oa, O, D_xy, da, D, cols, 1500, 1)
        _, st = A.run(G, O_xy, oa, O2, D_xy, da, D2, cols, block=1500, batch=16, procs=1, arrivals=True)
        return O2[:, 0], st, how

    def test_each_end_holds_where_it_can(self):
        """Two origins that both reach two destinations: each origin sends its mass, each destination draws its share of
        all that is sent (its weight over the weights'), and the run lays exactly what was balanced."""
        O_xy = np.array([[200.0, 200.0], [600.0, 600.0]]); O = np.array([[300.0], [100.0]])
        D_xy = np.array([[250.0, 200.0], [550.0, 600.0]]); D = np.array([[1.0], [3.0]])
        sent, st, how = self.run_balanced(O_xy, O, D_xy, D, 3000)
        np.testing.assert_allclose(sent, [300.0, 100.0], rtol=1e-4)
        np.testing.assert_allclose(st['arrive'][0], [100.0, 300.0], rtol=0.01)       # held at the far end, against the decay
        self.assertAlmostEqual(float(st['trips'][0]), 400.0, delta=0.5)
        self.assertLess(how['unmade'], 1.0)

    def test_one_cafe_cannot_draw_a_hospitals_staff(self):
        """A hospital whose only place in reach is one cafe: the cafe draws its share of all the walks and no more, and the
        hospital's walks beyond it are not made; a centre's destinations draw from its own origins."""
        O_xy = np.array([[0.0, 0.0], [800.0, 800.0]]); O = np.array([[1000.0], [100.0]])
        xs, ys = np.meshgrid([750.0, 800.0, 850.0], [750.0, 800.0, 850.0])
        D_xy = np.vstack([[[50.0, 0.0]], np.column_stack([xs.ravel(), ys.ravel()])]); D = np.ones((10, 1))
        sent, st, how = self.run_balanced(O_xy, O, D_xy, D, 300)
        share = 1100.0 / 10
        self.assertLessEqual(float(st['arrive'][0][0]), share * 1.01)                # the cafe: its share, not the hospital's thousand
        self.assertLessEqual(sent[0], share * 1.01); self.assertAlmostEqual(sent[1], 100.0, delta=0.1)
        self.assertGreater(how['unmade'], 800.0)
        self.assertTrue(np.all(st['arrive'][0][1:] <= share * 1.01))

    def test_a_place_with_few_walkers_near_it_keeps_what_they_send(self):
        """The draws are held to at most their share, a factor only ever lowered: a place whose neighbours send less than its
        share draws what they send (where equality at both ends would raise its factor without end), and two places beside
        a crowd draw their share each, the rest of the crowd's walks unmade."""
        G = self.G
        O_xy = np.array([[0.0, 0.0], [800.0, 800.0]]); O = np.array([[300.0], [10.0]])
        D_xy = np.array([[50.0, 0.0], [0.0, 50.0], [800.0, 850.0]]); D = np.array([[1.0], [1.0], [2.0]])
        oa, da = G.attach(O_xy, k=1), G.attach(D_xy, k=1); cols = [dict(o=0, d=0, beta=2.0, reach=300)]
        O2, D2, how = self.Ld.balance(G, O_xy, oa, O, D_xy, da, D, cols, 1500, 1)
        self.assertTrue(np.all(D2[:, 0] <= D[:, 0] * (1 + 1e-9)))                    # never raised
        _, st = A.run(G, O_xy, oa, O2, D_xy, da, D2, cols, block=1500, batch=16, procs=1, arrivals=True)
        share = 310.0 / 4
        np.testing.assert_allclose(st['arrive'][0], [share, share, 10.0], rtol=0.02)
        np.testing.assert_allclose(O2[:, 0], [2 * share, 10.0], rtol=0.02)
        self.assertAlmostEqual(how['unmade'], 300.0 - 2 * share, delta=3.0)
        self.assertLess(how['rounds'], self.Ld.BALANCE['tries'])

    def test_the_weights_of_a_centre(self):
        """People present (jobs, the people set down who go there, a shop's visits) send; places to go draw, a place to eat by
        its seats where the registry counts them, a place visitors go by its visitors a day."""
        from types import SimpleNamespace as NS
        h, w = 2, 3
        arr = {'jobs': np.array([[100.0, 0, 0], [0, 0, 0]]), 'shops': np.array([[0, 2.0, 0], [0, 0, 0]]), 'food': np.array([[0, 1.0, 0], [0, 0, 4.0]]),
               'food_seats': np.array([[0, 30.0, 0], [0, 0, 0]]), 'bar_patrons': np.zeros((h, w)), 'residents': np.full((h, w), 10.0)}
        ends = NS(a=lambda n: arr.get(n, np.zeros((h, w))), has=lambda n: n in arr, n0=0.0, x0=0.0, cell=100.0, h=h, w=w)
        fake = NS(ends=ends, set_down=lambda: np.array([[0, 0, 0], [0, 0, 40.0]]), shop_visits=lambda: (5.0, 'five'), visitor_mass=lambda: np.zeros((h, w)))
        fake.eat_places = lambda: self.Ld.Inputs.eat_places(fake)
        m = self.Ld.Inputs.centre_mass(fake)
        np.testing.assert_allclose(m, [[100.0, 15.0, 0], [0, 0, 40.0 + 20.0]])
        d = self.Ld.Inputs.centre_draw(fake)
        # 30 seats in the one cell that counts them, over its one place to eat: 30 a place; the place to eat without seats counts one
        np.testing.assert_allclose(d, [[0, 5.0 * (2 + 1), 0], [0, 0, 5.0 * 4]])

    def table(self, truth):
        """Sites against stops (laid), the walks between shops and the walks about a centre, counted at truth's scales."""
        from types import SimpleNamespace as NS
        rng = np.random.default_rng(4); n, B = 60, len(F.BAND_KEYS)
        X = rng.uniform(10, 1000, (n, B, 3)); H = rng.uniform(10, 200, (n, B))
        y = H + X[:, :, 0] + X[:, :, 1] * truth[0] + X[:, :, 2] * truth[1]
        comps = [NS(kind='stops', key='walk.rail'), NS(kind='cells', key='walk.amenity'), NS(kind='cells', key='walk.centre')]
        return NS(y=y, H=H, X=X, Hf=H, Xf=X, age=np.zeros(n), fitted=comps, xy=np.column_stack([np.arange(n) * 1000.0, np.zeros(n)]), sites=[NS(src='s')] * n)

    def test_the_forms_with_and_without_it(self):
        T = self.table((0.0, 2.0))
        self.assertEqual(F.forms(T), ('laid', 'level', 'centre', 'beside'))
        self.assertEqual(F.scales(T, 'laid')[0].tolist(), [1.0, 1.0, 0.0])             # the model as laid, without it
        self.assertEqual(F.scales(T, 'level', [3.0])[0].tolist(), [1.0, 3.0, 0.0])
        self.assertEqual(F.scales(T, 'centre', [2.0])[0].tolist(), [1.0, 0.0, 2.0])    # the walks between shops folded into it
        self.assertEqual(F.scales(T, 'beside', [0.5, 2.0])[0].tolist(), [1.0, 0.5, 2.0])
        np.testing.assert_allclose(F.fit_form(T, np.arange(60), 'centre')[:, 2], 2.0, rtol=1e-3)
        S = F.fit_form(self.table((0.5, 2.0)), np.arange(60), 'beside'); np.testing.assert_allclose(S[0, 1:], [0.5, 2.0], rtol=1e-3)
        self.assertTrue(F.form_words(T, 'laid').endswith(F.WITHOUT))
        s = lambda w, e: {'sites': 100, 'withinTwo': w, 'rmsLog': e}
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(55, 0.95), 'centre': s(70, 0.8), 'beside': s(71, 0.85)}), 'centre')
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(55, 0.95), 'centre': s(54, 0.8), 'beside': s(71, 0.7)}), 'beside')
        self.assertEqual(F.choose({'laid': s(50, 1.0), 'level': s(55, 0.95), 'centre': s(54, 0.8), 'beside': s(54, 0.7)}), 'level')

    def test_a_visitor_reads_where_the_counts_are_and_what_is_assumed(self):
        """The review of e749ea1 (4): every figure in walking's `how` is one a script reproduces from the bake as the thing
        the words name: the walks laid a person present where the counts' scale holds in full (centreRate, from the loads),
        the councils the fit's sites lie in, and the kilometres of the week as written over the survey's (km.ratio). The
        assumption is the rate, not a walk a person; the streets are those the model was fitted to. `how` is the sentence
        alone, `terms` the terms; numbers under ten in words unless they carry a decimal."""
        import re, importlib
        model = importlib.import_module('model')
        fc = [{'name': 'Melbourne', 'sites': 90}, {'name': 'Yarra', 'sites': 5}, {'name': 'Bayside (Vic.)', 'sites': 1}]
        form = lambda s, k, x, f=fc: {'forms': {'chosen': 'centre', 'forms': {'laid': {'leftOut': {'medianRatio': 0.43}}, 'centre': {'scales': {'walk.centre': s}, 'kmRatio': 9.9}}},
                                      'fitCouncils': f, 'test': [], 'testAll': {}, 'km': {'ratio': k}, 'centreRate': {'walksAPerson': x}}
        s = model.centre_words(form(2.61, 1.93, 1.67), 'melbourne')
        self.assertIn('in the City of Melbourne and two other councils', s)
        self.assertIn('lays 1.7 short walks a day about a centre for every job there, every visit to a shop or place to eat and every arrival by public transport', s)
        self.assertNotIn('2.6', s); self.assertNotIn('one, an assumption', s); self.assertNotIn('counted street', s)
        self.assertIn('it lays fewer where fewer are about, and where fewer are about than on any street it was fitted to, the rate is an assumption', s)
        self.assertIn('1.9 times the kilometres', s); self.assertIn("Victoria's household travel survey", s)
        s1 = model.centre_words(form(1.05, 1.6, 0.78), 'sydney')
        self.assertIn('lays eight short walks a day about a centre for every ten jobs, visits to shops and places to eat, and arrivals by public transport there', s1)
        self.assertNotIn('it lays fewer', s1); self.assertIn('the rate is an assumption', s1)
        self.assertIn('Household Travel Survey', s1); self.assertIn('1.6 times the kilometres', s1)
        self.assertIn('lays one short walk a day about a centre for every job there', model.centre_words(form(1.4, 1.6, 1.02), 'sydney'))
        for x in (s, s1): self.assertNotIn('person', x); self.assertNotIn('people who come', x)       # one commuter is not counted three times
        self.assertIn('twice the kilometres the survey records', model.centre_words(form(2.6, 2.03, 1.7), 'melbourne'))
        self.assertIn('as many kilometres as the survey records', model.centre_words(form(2.6, 0.98, 1.7), 'melbourne'))
        self.assertIn('three times the kilometres', model.centre_words(form(2.6, 3.04, 1.7), 'melbourne'))
        self.assertIn('three short walks a day', model.centre_words(form(3.4, 1.6, 3.01), 'melbourne'))
        self.assertEqual(model.council_words(fc[:2], 'melbourne'), 'the City of Melbourne and one other council')
        self.assertEqual(model.council_words(fc * 5, 'melbourne'), 'the City of Melbourne and 14 other councils')
        for x in (s, s1, model.centre_words(form(2.6, 2.03, 1.7), 'melbourne'), model.centre_words(form(0.99, 1.0, 0.95), 'sydney')):
            self.assertIsNone(re.search(r'(?<![\d.,])\d(?![\d.,])', x), x)       # a numeral under ten carries a decimal
            self.assertIsNone(re.search(r"\b(no|nobody|nothing|none|own)\b", x, re.I))
            self.assertNotIn('Within two', x)
        f = model.fit_json(form(2.61, 1.93, 1.67), 'melbourne')
        self.assertEqual(f['how'], s); self.assertEqual(f['terms'], model.TERMS)                                   # the terms apart
        f0 = model.fit_json(form(0.0, 1.1, 1.0), 'melbourne')                                                      # the centre left out,
        self.assertNotIn('how', f0); self.assertEqual(f0['terms'], model.TERMS)                                    # as riding's
        self.assertIsNone(model.centre_words({'forms': {'chosen': 'laid', 'forms': {}}, 'fitCouncils': fc}, 'sydney'))
        self.assertIsNone(model.centre_words({k: v for k, v in form(2.6, 2.0, 1.7).items() if k != 'centreRate'}, 'sydney'))   # nothing it cannot bear

    def test_the_rate_is_read_from_the_forms_as_the_fit_returns_them(self):
        """The walks laid a person where the scale holds in full, from the forms as fit_mode returns them ({chosen, forms:
        {name: {scales}}}) and the load's rate; none where the written form leaves the centre out. B12's first run read the
        form from the wrong level and wrote walking without its sentence."""
        import importlib
        model = importlib.import_module('model')
        forms = {'chosen': 'centre', 'forms': {'laid': {'scales': {'walk.centre': 0.0}}, 'centre': {'scales': {'walk.centre': 2.0}}}}
        info = {'rate': {'cells': 3, 'present': 100.0, 'sent': 80.0, 'laid': 70.0}}
        r = model.centre_rate(forms, info)
        self.assertAlmostEqual(r['walksAPerson'], 1.4); self.assertAlmostEqual(r['sentAPerson'], 0.8)
        self.assertIsNone(model.centre_rate(dict(forms, chosen='laid'), info))

    def test_a_written_centre_without_its_sentence_is_a_fault(self):
        """The bake stops where the walks about a centre are written and walking's sentence is missing, as well as on a figure
        the report does not bear."""
        import importlib
        model = importlib.import_module('model')
        fc = [{'name': 'Melbourne', 'sites': 90}]
        m = {'forms': {'chosen': 'centre', 'forms': {'laid': {'leftOut': {'medianRatio': 0.4}}, 'centre': {'scales': {'walk.centre': 2.6}}}},
             'fitCouncils': fc, 'km': {'ratio': 2.0}, 'centreRate': {'walksAPerson': 1.7}}
        mv = {'fit': {'walk': {'terms': 't'}, 'ride': {}}, 'sources': []}
        figs, bad = model.how_faults({'walk': m, 'ride': {}}, mv)
        self.assertTrue(any('sentence' in b for b in bad))
        mv['fit']['walk']['how'] = model.centre_words(m, 'melbourne')
        figs, bad = model.how_faults({'walk': m, 'ride': {}}, mv)
        self.assertEqual(bad, []); self.assertEqual(figs['walk'], {'walksAPerson': 1.7, 'kmRatio': 2.0})

    def test_each_figure_in_how_is_read_back_from_the_report(self):
        """The review of e749ea1 (4): a check reads every figure out of `how` and finds it, rounded as the words round it, in
        what the bake reports; a figure the report does not bear, or one the check cannot name, is a fault (the run stops)."""
        import importlib
        model = importlib.import_module('model')
        fc = [{'name': 'Sydney', 'sites': 90}, {'name': 'Waverley', 'sites': 5}, {'name': 'Randwick', 'sites': 2}]
        m = {'forms': {'chosen': 'centre', 'forms': {'laid': {'leftOut': {'medianRatio': 0.6}}, 'centre': {'scales': {'walk.centre': 1.05}, 'kmRatio': 1.58}}},
             'fitCouncils': fc, 'km': {'ratio': 1.6}, 'centreRate': {'walksAPerson': 0.78}}
        h = model.centre_words(m, 'sydney')
        self.assertEqual(model.read_figures(h), {'councils': 2, 'walksAPerson': 0.8, 'kmRatio': 1.6})
        self.assertEqual(model.check_how(m, h), [])
        self.assertEqual(model.check_how(m, model.paths_words('sydney')), [])
        self.assertTrue(model.check_how(dict(m, centreRate={'walksAPerson': 1.3}), h))                  # the report moved: a fault
        self.assertTrue(model.check_how(m, h.replace('1.6 times', '2.6 times')))
        self.assertTrue(model.check_how(m, h + ' Seven of them are busy.'))                               # a figure the check cannot name
        m2 = dict(m, km={'ratio': 2.03}, centreRate={'walksAPerson': 1.67}, forms={'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': 2.61}}}})
        h2 = model.centre_words(m2, 'sydney')
        self.assertEqual(model.read_figures(h2), {'councils': 2, 'walksAPerson': 1.7, 'kmRatio': 2.0}); self.assertEqual(model.check_how(m2, h2), [])

    def test_the_scale_reaches_as_far_as_the_sites(self):
        """The orchestrator's decision 10 of 8 December 2026: the fitted scale where the people present within 800 m are at
        or above the lower quartile of the fit's places', one at or below the least of them, in a straight line against the
        logarithm between; the knots read from the fit's sites alone; the part at one goes with the centre's forms."""
        from types import SimpleNamespace as NS
        ends = NS(n0=0.0, x0=0.0, cell=100.0, h=1, w=6)
        rho = np.array([[50.0, 100.0, 1000.0, 10000.0, 20000.0, 0.0]])
        fake = NS(ends=ends, present_within=lambda: rho, centre_knots={'least': 100.0, 'quartile': 10000.0})
        xy = np.column_stack([np.arange(6) * 100.0 + 50, np.full(6, 50.0)])
        f = self.Ld.Inputs.centre_share(fake, xy, 'fit'); g = self.Ld.Inputs.centre_share(fake, xy, 'one')
        np.testing.assert_allclose(f, [0, 0, 0.5, 1, 1, 0]); np.testing.assert_allclose(f + g, 1.0)
        s = 2.7; np.testing.assert_allclose(f * s + g, [1, 1, 1.85, s, s, 1])          # the scale at each cell
        with self.assertRaises(SystemExit): self.Ld.Inputs.centre_share(NS(ends=ends, present_within=lambda: rho), xy, 'fit')
        # the knots: the walking sites in the fit (not one held out, kept out or on the paths), read where each lies
        grid = NS(fwd=lambda lon, lat: (float(lon), float(lat)))
        site = lambda x, src='cos-walking-count-surveys', mode='walk', i=0: NS(lon=x, lat=50.0, mode=mode, src=src, id='x', links=[(i, 1.0)], days=[5, 1, 1],
                                                                              hours=None, daily=None, weekday=lambda: 1.0)
        sites = [site(50.0), site(150.0), site(250.0), site(350.0), site(450.0), site(550.0, src='casey-pedestrian-hourly'), site(250.0, mode='ride'),
                 site(50.0, i=1), site(420.0), site(480.0)]
        paths = np.array([False, True])
        old = F.thin; F.thin = lambda s: False
        try: K = F.centre_knots(sites, grid, 'melbourne', paths, rho, ends)
        finally: F.thin = old
        # Casey's never shown, the path's apart; three sites in the cell at 400 to 500 m one place (round twelve: counted
        # three times, the places' quartile would be 550). The quartile is a log-normal's, fitted to the places' logarithms
        # (the orchestrator's round twelve: the places' plain quartile spans 87% of its value over Melbourne's resamplings,
        # this one 46%): exp(mean - 0.6745 sd), the sd of a sample; the plain quartile is kept beside it for the record
        self.assertEqual((K['sites'], K['places'], K['least'], K['quartile'], K['placesQuartile'], K['most']), (7, 5, 50.0, 165.0, 100.0, 20000.0))
        L = np.log([50.0, 100.0, 1000.0, 10000.0, 20000.0]); self.assertAlmostEqual(F.KNOT_Z, 0.6744897501960817)
        self.assertAlmostEqual(K['quartile'], float(np.exp(L.mean() - F.KNOT_Z * L.std(ddof=1))), places=1)
        self.assertEqual(K['estimator'], 'log-normal')
        # the forms: the part at one is off without the centre and at one with it, and the counts never scale it
        T = NS(fitted=[NS(kind='stops', key='walk.rail'), NS(kind='cells', key='walk.amenity'), NS(kind='cells', key='walk.centre', part='fit'),
                       NS(kind='cells', key='walk.centre.one', part='one')])
        self.assertEqual(F.free(T).tolist(), [False, True, True, False])
        self.assertEqual(F.scales(T, 'laid')[0].tolist(), [1.0, 1.0, 0.0, 0.0]); self.assertEqual(F.scales(T, 'level', [3.0])[0].tolist(), [1.0, 3.0, 0.0, 0.0])
        self.assertEqual(F.scales(T, 'centre', [2.0])[0].tolist(), [1.0, 0.0, 2.0, 1.0]); self.assertEqual(F.scales(T, 'beside', [0.5, 2.0])[0].tolist(), [1.0, 0.5, 2.0, 1.0])

    def test_a_site_left_out_learns_from_neither_itself_nor_its_neighbours(self):
        """The review of 8 December 2026 (a mutation that passed every test): a site left out is predicted from the fit on
        the others more than CLUSTER_M from it. Its count and its neighbour's move nothing of its prediction; a site whose
        training holds them moves."""
        T = self.table((0.5, 2.0)); T.xy[1] = [100.0, 0.0]; rows = np.ones(len(T.y), bool)
        P, _ = F.left_out(T, rows, 'centre')
        T.y[[0, 1]] *= 10.0           # under the fifty at which a count takes no part in the scale's fit (F.NEXT_TO_NOTHING)
        P2, _ = F.left_out(T, rows, 'centre')
        np.testing.assert_allclose(P2[0], P[0]); np.testing.assert_allclose(P2[1], P[1])
        self.assertGreater(float(np.abs(np.log(P2[5] / P[5])).max()), 1e-3)

    def test_the_fit_names_the_paths_counts_apart(self):
        """The review of 8 December 2026 (a mutation that passed every test): fit_mode itself keeps a count on the paths out
        of the fit and tests it apart, by its links, and names it in the record."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        n = 12; flat = lambda: np.full((3, 24), 1 / 24)
        comps = [NS(key='walk.amenity', kind='cells', fixed=False, mode='walk', hour_weights=flat),
                 NS(key='walk.errands', kind='cells', fixed=True, mode='walk', hour_weights=flat)]
        rng = np.random.default_rng(7)
        loads = {'walk.amenity': rng.uniform(50, 500, (n, 2, 1)), 'walk.errands': rng.uniform(50, 500, (n, 2, 1))}
        infos = {c.key: {'columns': ['day']} for c in comps}
        nan = np.full(24, np.nan)
        site = lambda k: NS(mode='walk', links=[(k, 1.0)], lon=k * 1000.0, lat=0.0, wd=np.full(24, 40.0 * (k + 1)), sa=nan, su=nan, we=None,
                            daily=None, src='cos-walking-count-surveys', id=f's{k}', name=f'site {k}', period=None, asof='2025-11', days=[5, 1, 1],
                            weekday=lambda: 1000.0)
        paths = np.zeros(n, bool); paths[[3, 8]] = True
        inp = NS(profiles=lambda: {}, leisure=lambda: (paths,), box=(0, 0, 1, 1))
        T, S, lo, fitset, why, thin, chosen, table = M.fit_mode('melbourne', 'walk', comps, loads, infos, inp, [site(k) for k in range(n)],
                                                                NS(grid=NS(fwd=lambda lon, lat: (lon, lat))), verbose=False)
        self.assertEqual(np.nonzero(T.apart)[0].tolist(), [3, 8]); self.assertEqual(np.nonzero(~fitset)[0].tolist(), [3, 8])
        self.assertEqual(table['apart']['names'], ['site 3', 'site 8']); self.assertEqual(table['apart']['sites'], 2)
        self.assertTrue(np.isfinite(T.lo_apart[0][3]).any())

    def test_riding_keeps_its_three_forms(self):
        from types import SimpleNamespace as NS
        T = NS(fitted=[NS(kind='cells', key='ride.work'), NS(kind='cells', key='ride.errands')])
        self.assertEqual(F.forms(T), F.FORMS)
        self.assertEqual(F.scales(T, 'fit', [0.5, 2.0])[0].tolist(), [0.5, 2.0])

class TheReviewOfE749ea1(unittest.TestCase):
    """The orchestrator's decisions on the review of e749ea1 (8 December 2026): a visit laid once, a link tied only where
    the counts carry half its correction, the paths' shore and drives, the pieces the mutations found untested, and the
    shops under one roof."""

    def test_a_visit_is_laid_once(self):
        """(1) What walk.visitors lays as a visit to a place is not also in the centre's draw there: the draw is the shops'
        and places to eat's visits alone, at counted places and at places on the default alike."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = Ld.Inputs.__new__(Ld.Inputs)
        inp.ends = NS(a=lambda k: {'shops': np.array([[1.0, 0.0, 2.0]]), 'food': np.zeros((1, 3))}[k], has=lambda k: False)
        inp._shop_visits = (10.0, ''); inp._eat = (np.array([[0.0, 0.0, 1.0]]), 'one each')
        inp.visitor_mass = lambda: np.array([[0.0, 500.0, 300.0]])
        np.testing.assert_allclose(inp.centre_draw(), [[10.0, 0.0, 30.0]])

    def test_a_link_is_tied_where_the_counts_carry_half_its_correction(self):
        """(2) Tied where the counts' share of a link's correction is at least a half (the Opera House's forecourt was tied on
        a tenth, from a count 650 m away); estimated under it, its figure keeping whatever light correction it has."""
        self.assertEqual(W.TIED_AT, 0.5)
        self.assertEqual(W.basis(np.zeros(4, bool), np.array([0.1, 0.49, 0.5, 0.9])).tolist(), [1, 1, 2, 2])

    def test_a_trail_beside_the_shore_is_on_the_shore(self):
        """(3) The Bay Trail beside Beach Road runs 50 to 100 m from the water: a way of its own (a path, shared path,
        cycleway, track or steps) within SHORE_PATH_M of the shore is the foreshore's; a street's footpath or a mall keeps
        SHORE_M."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        net.d[at(150, 400), 0] = N.K['shared']; net.d[at(350, 400), 0] = N.K['mall']; net.d[at(150, 300), 0] = N.K['path']
        coast = shapely.linestrings([[0, 480], [400, 480]])            # 80 m above the top row
        S = Le.choose(net, [], [coast], [])[1]
        self.assertGreaterEqual(Le.SHORE_PATH_M, 80.0); self.assertLess(Le.SHORE_PATH_M, 180.0)
        self.assertTrue(S[at(150, 400)]); self.assertFalse(S[at(250, 400)]); self.assertFalse(S[at(350, 400)]); self.assertFalse(S[at(150, 300)])

    def test_a_bunker_is_no_beach(self):
        """(3) Sand in a golf course is a bunker, not the shore: most of both cities' natural=sand is (the review of e749ea1)."""
        import shapely
        from modellib import leisure as Le
        A = [(shapely.box(0, 0, 500, 500), 'golf', 'Links'), (shapely.box(100, 100, 120, 110), 'beach', ''),
             (shapely.box(600, 0, 900, 40), 'beach', 'Brighton Beach'), (shapely.box(0, 600, 50, 650), 'park', '')]
        self.assertEqual([b.bounds for b in Le.sands(A)], [(600.0, 0.0, 900.0, 40.0)])

    def test_a_drive_through_a_park_is_the_parks_and_a_street_along_one_is_not(self):
        """(3) A street's footpath is a park's only where the street's carriageway lies in the park as well, and the park is
        DRIVE_PARK_M2 or more: Centennial Park's drives, not Elizabeth Street's footpath inside Redfern Park's outline."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        road = [shapely.linestrings([[0, 206], [400, 206]])]              # a carriageway 6 m from the footpaths at y 200
        big = shapely.box(-50, 100, 450, 450)                            # 17.5 ha, holding the road
        self.assertGreaterEqual(big.area, Le.DRIVE_PARK_M2)
        P = Le.choose(net, [big], [], [], road)[0]
        self.assertTrue(P[at(50, 200)]); self.assertTrue(P[at(350, 200)])
        edge = shapely.box(-50, 198, 450, 450)                            # the footpaths inside its outline, the road outside
        P = Le.choose(net, [edge], [], [], [shapely.linestrings([[0, 194], [400, 194]])])[0]
        self.assertFalse(P[at(50, 200)])
        small = shapely.box(-10, 150, 210, 260)                           # a pocket park holding a bit of the road
        self.assertLess(small.area, Le.DRIVE_PARK_M2)
        self.assertFalse(Le.choose(net, [small], [], [], road)[0][at(50, 200)])
        self.assertFalse(Le.choose(net, [big], [], [])[0][at(50, 200)])     # with no carriageway beside it, a footpath is no drive
        R = [(road[0], 5, False, False, False, '0', 'Grand Drive', '', '', '', '', '', 'residential'),
             (road[0], 8, False, False, False, '0', '', '', '', '', '', '', 'footway'),
             (road[0], 4, False, False, True, '0', 'Eastern Distributor', '', '', '', '', '', 'motorway')]
        self.assertEqual(len(Le.carriageways(R)), 1)                     # a street, not a path or a tunnel

    def test_a_promenade_is_one_by_its_kind_as_well_as_its_name(self):
        """(5) A street named a promenade (Beach Road, Saltwater Promenade) is a street: the named way must be a path by its
        kind, and out of a tunnel."""
        import shapely
        from modellib import leisure as Le
        ln = shapely.linestrings([[0, 0], [100, 0]])
        road = lambda name, kind, tunnel=False: (ln, 5, False, False, tunnel, '0', name, '', '', '', '', '', kind)
        R = [road('Beach Road', 'primary'), road('Saltwater Promenade', 'tertiary'), road('Bay Trail Promenade', 'footway'),
             road('Esplanade Walk', 'path', True), road('Elwood Foreshore', 'cycleway'), road('Smith Street', 'footway')]
        self.assertEqual(len(Le.promenade_ways(R)), 2)

    def test_the_opera_houses_visitors_are_its_visitors_not_its_ticket_holders(self):
        """(5) Where the State's row counts a place's ticket holders and Wikidata its visitors, the walk takes the visitors
        and keeps the State's count beside them; elsewhere the State's count is taken first."""
        import visitors as Vi
        state = {'visitors': 1963925, 'year': '2024-25', 'src': 'nsw_visits'}
        p = Vi.take_state({'name': 'Sydney Opera House', 'visitors': 10900000, 'year': '2026', 'src': 'wikidata'}, state, 'Sydney Opera House')
        self.assertEqual((p['visitors'], p['src']), (10900000, 'wikidata')); self.assertEqual(p['ticketed']['visitors'], 1963925)
        q = Vi.take_state({'name': 'Australian Museum', 'visitors': 900000, 'year': '2019', 'src': 'wikidata'}, state, 'Australian Museum')
        self.assertEqual((q['visitors'], q['src']), (1963925, 'nsw_visits')); self.assertEqual(q['wikidataVisitors']['visitors'], 900000)
        r = Vi.take_state({'name': 'Sydney Opera House', 'kind': 'attraction'}, state, 'Sydney Opera House')   # Wikidata silent
        self.assertEqual(r['visitors'], 1963925)

    def test_a_shop_is_not_a_place_visitors_go(self):
        """(5) A place tagged as a shop draws as a shop; an aquarium naming no Wikidata item sells fish."""
        import visitors as Vi
        self.assertIsNone(Vi.kind({'tourism': 'attraction', 'shop': 'mall'}))
        self.assertIsNone(Vi.kind({'tourism': 'gallery', 'shop': 'art'}))
        self.assertIsNone(Vi.kind({'tourism': 'aquarium'})); self.assertEqual(Vi.kind({'tourism': 'aquarium', 'wikidata': 'Q1'}), 'aquarium')
        self.assertEqual(Vi.kind({'tourism': 'museum'}), 'museum'); self.assertIsNone(Vi.kind({'tourism': 'hotel'}))

    def test_a_walk_between_two_centres_is_laid_and_a_cells_walk_to_itself_is_told_apart(self):
        """(5, 6) Only the walks between two places of one centre are made indoors: a walk to another centre is laid. A
        centre's walk from a cell to itself, never on a link, is told apart from the walks taken off the links."""
        net = grid_net(); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[0.0, 0.0]]); O = np.array([[100.0]]); D_xy = np.array([[200.0, 0.0], [10.0, 0.0], [1000.0, 1000.0]]); D = np.ones((3, 1))
        run = lambda indoor: A.run(G, O_xy, G.attach(O_xy, k=1), O, D_xy, G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=3000)], procs=1, indoor=indoor)
        _, s0 = run(None)
        _, s1 = run((np.array([4]), np.array([5, 5, -1]), np.array([70]), np.array([72, 70, 900])))      # another centre: laid
        self.assertEqual(float(s1['indoor'][0]), 0.0); self.assertEqual(float(s1['indoorCell'][0]), 0.0)
        self.assertAlmostEqual(float(s1['trips'][0]), float(s0['trips'][0]), places=3)
        _, s2 = run((np.array([4]), np.array([4, 4, -1]), np.array([70]), np.array([72, 70, 900])))      # one centre
        self.assertGreater(float(s2['indoor'][0]), 0.0); self.assertGreater(float(s2['indoorCell'][0]), 0.0)
        self.assertAlmostEqual(float(s2['trips'][0] + s2['indoor'][0] + s2['indoorCell'][0]), 100.0, places=3)

    def test_each_origins_walks_laid_are_told(self):
        """(4) The walks laid from each origin, for the walks laid a person present where the scale holds in full."""
        net = grid_net(); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[0.0, 0.0], [500.0, 500.0]]); O = np.array([[100.0], [40.0]]); D_xy = np.array([[200.0, 0.0], [10.0, 0.0]]); D = np.ones((2, 1))
        _, st = A.run(G, O_xy, G.attach(O_xy, k=1), O, D_xy, G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=3000)], procs=1,
                      indoor=(np.array([4, -1]), np.array([4, 4]), np.array([70, 9]), np.array([72, 70])), per_origin=True)
        np.testing.assert_allclose(st['laidO'][:, 0].sum(), st['trips'][0], rtol=1e-6)
        self.assertLess(float(st['laidO'][0, 0]), 99.0); self.assertAlmostEqual(float(st['laidO'][1, 0]), 40.0, places=3)


class TheFiveDecisions(unittest.TestCase):
    """The orchestrator's five decisions on the round at aee8348 (8 December 2026): the shore's wider reach only where
    nothing built stands between a trail and the water, a count apart only where more than half its links are paths, no
    form written with a scale at its bound, and a roof a building."""

    def test_a_trail_is_on_the_foreshore_only_where_nothing_built_stands_between_it_and_the_water(self):
        """(2) The wider reach holds where the straight line from the link's middle to the nearest shore crosses no
        building, no carriageway and no railway (the Quay's forecourt has the station and its viaduct between it and
        Sydney Cove; the Bay Trail has the beach); within SHORE_M the rule is as it was; a crossing is never a trail."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        for x in (50, 150, 250, 350): net.d[at(x, 400), 0] = N.K['path']
        coast = shapely.linestrings([[0, 480], [400, 480]])                  # 80 m above the top row
        house = shapely.box(140, 420, 160, 440)                              # between the trail at x 150 and the water
        road = shapely.linestrings([[200, 450], [300, 450]])                 # a carriageway across the line at x 250
        rail = shapely.linestrings([[300, 460], [400, 460]])                 # a railway across the line at x 350
        S = Le.choose(net, [], [coast], [], [road], built=[house, rail])[1]
        self.assertEqual([bool(S[at(x, 400)]) for x in (50, 150, 250, 350)], [True, False, False, False])
        near = shapely.linestrings([[0, 420], [400, 420]])                   # 20 m above: within SHORE_M, as it was
        S = Le.choose(net, [], [near], [], [shapely.linestrings([[200, 410], [300, 410]])], built=[shapely.box(140, 405, 160, 415)])[1]
        self.assertTrue(S[at(150, 400)]); self.assertTrue(S[at(250, 400)])
        net.d[at(50, 400), 0] = N.K['crossing']
        self.assertFalse(Le.choose(net, [], [coast], [], [], built=[])[1][at(50, 400)])

    def test_a_count_is_apart_only_where_more_than_half_its_links_are_paths(self):
        """(3) Half is a tie, and the tie is the street's: Elizabeth Street beside Redfern Park (one link of two on a
        park's path) is in the fit; Alfred Street at the Quay (two of three) would be apart."""
        from types import SimpleNamespace as NS
        nan = np.full(24, np.nan)
        site = lambda links, name: NS(mode='walk', links=[(i, 1.0) for i in links], lon=0.0, lat=0.0, wd=np.full(24, 400.0), sa=nan, su=nan,
                                      we=None, daily=None, src='cos-walking-count-surveys', id=name, name=name, period=None, asof='2025-11',
                                      days=[5, 1, 1], weekday=lambda: 1000.0)
        paths = np.array([True, False, True, True, False, False])
        S = [site([0, 1], 'Elizabeth Street, West side'), site([2, 3, 4], 'Alfred Street'), site([5], 'George Street'), site([0], 'a park')]
        xy = np.array([[k * 1000.0, 0.0] for k in range(len(S))])
        _, _, apart, infit = F.sets(S, xy, 'sydney', paths, 'walk')
        self.assertEqual(apart.tolist(), [False, True, False, True]); self.assertEqual(infit.tolist(), [True, False, True, False])

    def test_a_form_whose_scale_stands_at_its_bound_is_not_written(self):
        """(4) A scale at its limit says the counts wanted more than the form allows: the form is passed over, in both
        modes and both cities, and the simplest forms are compared without it."""
        from types import SimpleNamespace as NS
        T = NS(fitted=[NS(kind='cells', key='walk.amenity'), NS(kind='cells', key='walk.centre')])
        self.assertEqual(F.at_bound(T, 'beside', F.scales(T, 'beside', [4.0, 0.98])), ['walk.amenity'])
        self.assertEqual(F.at_bound(T, 'beside', F.scales(T, 'beside', [0.25, 1.0])), ['walk.amenity'])
        self.assertEqual(F.at_bound(T, 'centre', F.scales(T, 'centre', [1.01])), [])          # the walks between shops folded in, not fitted
        self.assertEqual(F.at_bound(T, 'laid', F.scales(T, 'laid')), [])
        sc = {'laid': {'withinTwo': 68, 'rmsLog': 1.2754}, 'level': {'withinTwo': 71, 'rmsLog': 1.2696},
              'centre': {'withinTwo': 75, 'rmsLog': 1.2197}, 'beside': {'withinTwo': 77, 'rmsLog': 1.2189}}
        self.assertEqual(F.choose(sc), 'beside')
        self.assertEqual(F.choose(sc, bound={'level': ['walk.amenity'], 'beside': ['walk.amenity']}), 'centre')
        ride = {'laid': {'withinTwo': 22, 'rmsLog': 1.52}, 'level': {'withinTwo': 21, 'rmsLog': 1.558}, 'fit': {'withinTwo': 24, 'rmsLog': 1.419}}
        self.assertEqual(F.choose(ride, bound={'fit': ['ride.work', 'ride.recreation']}), 'laid')

    def test_fit_mode_passes_over_a_form_at_its_bound(self):
        """(4) fit_mode itself: counts far above the model put every fitted form at its bound, and the model as laid is
        written; each form's record names its scales at the bound. The counts are twenty times the model at one, under the
        fifty at which a count takes no part in the scale's fit (fit.NEXT_TO_NOTHING)."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        n = 12; flat = lambda: np.full((3, 24), 1 / 24)
        comps = [NS(key='walk.amenity', kind='cells', fixed=False, mode='walk', hour_weights=flat),
                 NS(key='walk.errands', kind='cells', fixed=True, mode='walk', hour_weights=flat)]
        rng = np.random.default_rng(7)
        loads = {'walk.amenity': rng.uniform(50, 500, (n, 2, 1)), 'walk.errands': rng.uniform(5, 50, (n, 2, 1))}
        infos = {c.key: {'columns': ['day']} for c in comps}
        nan = np.full(24, np.nan)
        at_one = lambda k: (loads['walk.amenity'][k].sum() + loads['walk.errands'][k].sum()) / 24
        site = lambda k: NS(mode='walk', links=[(k, 1.0)], lon=k * 1000.0, lat=0.0, wd=np.full(24, 20.0 * at_one(k)), sa=nan, su=nan, we=None,
                            daily=None, src='cos-walking-count-surveys', id=f's{k}', name=f'site {k}', period=None, asof='2025-11', days=[5, 1, 1],
                            weekday=lambda: 100000.0)
        inp = NS(profiles=lambda: {}, leisure=lambda: (np.zeros(n, bool),), box=(0, 0, 1, 1))
        T, S, lo, fitset, why, thin, chosen, table = M.fit_mode('melbourne', 'walk', comps, loads, infos, inp, [site(k) for k in range(n)],
                                                                NS(grid=NS(fwd=lambda lon, lat: (lon, lat))), verbose=False)
        self.assertEqual(table['forms']['fit']['atBound'], ['walk.amenity']); self.assertEqual(table['forms']['laid']['atBound'], [])
        self.assertEqual(chosen, 'laid')

    def test_a_roof_is_a_building(self):
        """(5) Within a shop=mall outline each building, touching buildings as one, is a roof, and a walk between two cells
        under one roof is made indoors: an enclosed centre stays indoors, an open-air one's street is walked outdoors."""
        import shapely
        from types import SimpleNamespace as NS
        from modellib import malls as Ml
        site = shapely.box(0, 0, 300, 100)                                    # a town centre, a street across it at x 140 to 180
        B = [shapely.box(10, 10, 120, 90), shapely.box(120, 10, 140, 90),     # two touching buildings: one roof
             shapely.box(180, 10, 290, 90),                                   # across the street: another
             shapely.box(280, 40, 400, 60)]                                   # mostly outside the outline: no roof of it
        R = Ml.roofs_of([(site, 'Town Centre', 'w1', False)], B)
        self.assertEqual(sorted(round(r.area) for r, _ in R), [8800, 10400])
        self.assertEqual({tuple(nm) for _, nm in R}, {('Town Centre',)})
        unit = Ml.unit_of(R, NS(h=1, w=3, x0=0.0, n0=0.0, cell=100.0))
        a = int(np.argmax([r.contains(shapely.Point(50, 50)) for r, _ in R]))
        self.assertEqual(unit.tolist(), [[a, -1, 1 - a]])                    # the street's cell under no roof, the two sides apart
        R = Ml.roofs_of([(shapely.box(0, 0, 300, 100), 'Highpoint', 'w2', True)], [])
        self.assertEqual(len(R), 1); self.assertAlmostEqual(R[0][0].area, 30000.0)   # an outline that is a building is a roof


class TheReviewOfAee8348(unittest.TestCase):
    """The orchestrator's six additions on the review of aee8348 (8 December 2026): sand the shore only where it touches
    water, the shore decided by the way, a path on the way somewhere not walked for its own sake, the paths' and the rate's
    sentences true, and the five pieces the mutations found untested."""

    def test_sand_is_shore_only_where_it_touches_water(self):
        """(1) A sandpit is no beach: sand is the shore only where it touches water (the coastline, or water of a hectare or
        more), within SAND_TOUCH_M; Young Street's count was apart by 83 m2 of sand 262 m from the water."""
        import shapely
        from modellib import leisure as Le
        coast = [shapely.linestrings([[0, 0], [1000, 0]])]
        lake = [shapely.box(2000, 0, 2200, 100)]
        beach = shapely.box(100, 0, 300, 40)                 # on the coastline
        islet = shapely.box(2050, 40, 2060, 50)              # a sandbar in the lake
        pit = shapely.box(500, 262, 510, 270)                # a sandpit 262 m from the water
        near = shapely.box(600, 0.5, 620, 20)                # half a metre off the coastline as mapped
        self.assertLessEqual(Le.SAND_TOUCH_M, 2.0)
        got = Le.shore_sands([beach, islet, pit, near], lake, coast)
        self.assertEqual([g.bounds for g in got], [beach.bounds, islet.bounds, near.bounds])
        self.assertEqual(Le.shore_sands([shapely.box(700, 30, 720, 50)], lake, coast), [])        # thirty metres off: no shore
        self.assertEqual(Le.shore_sands([shapely.box(700, 10, 720, 30)], lake, coast), [])        # ten metres off: none (the review of b24c1c4)
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        net.d[at(250, 300), 0] = N.K['path']                 # 50 m from a pit far from any water
        S = Le.choose(net, [], Le.shore_sands([shapely.box(200, 340, 300, 350)], [], coast), [])[1]
        self.assertFalse(S[at(250, 300)])

    def test_a_way_of_no_length_brings_nothing_in(self):
        """(The review of b24c1c4) A blocked trail is the foreshore's where at least half its way's length passes; a way of
        no length has no half, and brings nothing in (a path at -33.84178, 151.21502 came in because 0 is at least half of 0)."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        i = at(250, 400); net.d[i, 0] = N.K['path']
        way = np.full(len(m), -1); way[i] = 3
        coast = [shapely.linestrings([[0, 410], [220, 410]])]; house = [shapely.box(228, 402, 242, 408)]
        self.assertFalse(Le.choose(net, [], coast, [], [], built=house, way_of=way)[1][i])
        net.length[i] = 0.0
        self.assertFalse(Le.choose(net, [], coast, [], [], built=house, way_of=way)[1][i])

    def test_the_shore_is_decided_by_the_way(self):
        """(2, on 5bce7be) A link that passes the shore's test by itself is the foreshore's whatever its way; a trail within
        SHORE_PATH_M that fails only the clear line is the foreshore's where at least half its way's length passes; a link
        beyond SHORE_PATH_M never is (Hobsons Bay lost 981 m by its way, Skeleton Creek gained 1,311 m 1 km inland)."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        row = [at(x, 400) for x in (50, 150, 250, 350)]
        for i in row: net.d[i, 0] = N.K['path']
        way = np.full(len(m), -1); way[row] = 7
        S = lambda coast, built, w=way: [bool(v) for v in Le.choose(net, [], [shapely.linestrings(coast)], [], [], built=built, way_of=w)[1][row]]
        short, long_ = [[0, 410], [120, 410]], [[0, 410], [220, 410]]  # x 50 at 10 m, x 150 32 m from the short; x 250 32 m from the long
        self.assertEqual(S(short, []), [True, True, False, False])                     # by itself; the far two beyond 100 m
        house = shapely.box(125, 402, 145, 409)                                        # between x 150 and the water
        self.assertEqual(S(short, [house]), [True, False, False, False])               # x 50 passes by itself on a way a quarter passing
        self.assertEqual(S(long_, []), [True, True, True, False])                      # x 350 beyond 100 m, its way three quarters passing
        shed = shapely.box(228, 402, 242, 408)                                         # between x 250 and the water
        self.assertEqual(S(long_, [shed]), [True, True, True, False])                  # half its way passes: brought in
        w2 = way.copy(); w2[[row[0], row[2]]] = -1                                     # two links on no way: each by itself, not one way
        self.assertEqual(S(long_, [shed], w2), [True, True, False, False])
        self.assertEqual(S(long_, [shed], None), [True, True, False, False])           # no ways: the clear line alone

    def test_the_links_are_matched_to_their_ways(self):
        """(2) Each way of its own on the network takes the OpenStreetMap way its middle lies on (the bake's road layer, a
        path by its class), within WAY_M; a footpath beside a street, and a link on no such way, take none."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=3, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        for x in (50, 150): net.d[at(x, 0), 0] = N.K['path']
        net.d[at(50, 100), 0] = N.K['path']
        R = [(shapely.linestrings([[0, 0], [200, 0]]), 8, False, False, False, '0', 'Bay Trail', '', '', '', '', '', 'cycleway', '', '', {}, (111, {})),
             (shapely.linestrings([[0, 100], [200, 100]]), 5, False, False, False, '0', 'Beach Road', '', '', '', '', '', 'secondary', '', '', {}, (222, {}))]
        w = Le.ways_of(net, R)
        self.assertEqual(w[at(50, 0)], w[at(150, 0)]); self.assertGreaterEqual(w[at(50, 0)], 0)
        self.assertEqual(w[at(50, 100)], -1)                                # a street is no way of its own
        self.assertEqual(w[at(150, 100)], -1)                               # a footpath is decided by itself
        net.d[at(150, 200), 0] = N.K['path']                                # a path 20 m from a trail's line is on no way of its own
        R.append((shapely.linestrings([[0, 220], [200, 220]]), 8, False, False, False, '0', 'Creek Trail', '', '', '', '', '', 'footway', '', '', {}, (333, {})))
        self.assertEqual(Le.ways_of(net, R)[at(150, 200)], -1)

    def test_a_path_on_the_way_somewhere_is_not_walked_for_its_own_sake(self):
        """(3) A link the rules choose leaves the paths walked for their own sake where half or more of the walking laid on
        it, every component at scale one, is on its way to or from a stop or a place visitors go (the walks to rail, which
        holds the wharves, tram and bus, and the visitors'). The test reads laid loads and no count."""
        from modellib import leisure as Le
        self.assertEqual(set(Le.ON_THE_WAY), {'walk.rail', 'walk.tram', 'walk.bus', 'walk.visitors'})
        P = np.array([True, True, True, True, True, False])
        day = {'walk.rail': np.array([600.0, 300.0, 490.0, 0.0, 0.0, 900.0]), 'walk.visitors': np.array([0.0, 200.0, 0.0, 0.0, 0.0, 0.0]),
               'walk.recreation': np.array([400.0, 500.0, 510.0, 0.0, 100.0, 100.0])}
        got = Le.walked(P, day)
        self.assertEqual(got.tolist(), [False, False, True, True, True, False])   # 60%; half; 49%; nothing laid; recreation alone

    def test_the_paths_walked_are_the_rules_less_those_on_the_way(self):
        """(3) The links named the paths' source and the counts apart read one set: the rules' paths less those on the way
        somewhere, from each walking component's weekday at scale one."""
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        P = np.array([True, True, False])
        day = {'walk.rail': np.array([800.0, 100.0, 50.0]), 'walk.recreation': np.array([200.0, 900.0, 50.0])}
        inp = NS(leisure=lambda: (P,), net=NS(length=np.array([100.0, 50.0, 10.0])))
        W1, rec = model.paths_walked(inp, lambda idx: {k: v[idx] for k, v in day.items()})
        self.assertEqual(W1.tolist(), [False, True, False])
        self.assertEqual((rec['onTheWay']['links'], rec['onTheWay']['km']), (1, 0.1))
        # the rule as stated, with its hundred a weekday (the review of b24c1c4)
        from modellib import leisure as Le
        self.assertEqual(rec['onTheWay']['floor'], Le.ON_THE_WAY_FLOOR)
        for text in (rec['what'], ' '.join(model.paths_walked.__doc__.split())):
            self.assertIn('a hundred people a weekday or more', text)

    def test_the_walking_is_read_at_scale_one(self):
        """(3) The paths walked read each walking component's weekday as laid at scale one, whatever the fit's scales."""
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        hw = np.zeros((3, 24)); hw[:, 8] = 0.5; hw[:, 17] = 0.5
        comp = lambda k, fixed: NS(key=k, mode=k.split('.')[0], kind='cells', fixed=fixed, tidal='both', hour_weights=lambda: hw)
        comps = [comp('walk.rail', True), comp('walk.recreation', False), comp('ride.commute', False)]
        L = {'walk.rail': np.array([[[10.0], [30.0]], [[0.0], [0.0]]]), 'walk.recreation': np.array([[[4.0], [4.0]], [[50.0], [70.0]]])}
        day = model.day_at_one(NS(profiles=lambda: {}), comps, L, {k: {} for k in L})(np.array([0, 1]))
        self.assertEqual(set(day), {'walk.rail', 'walk.recreation'})
        np.testing.assert_allclose(day['walk.rail'], [40.0, 0.0]); np.testing.assert_allclose(day['walk.recreation'], [8.0, 120.0])   # both ways

    def test_a_trail_on_a_bridge_is_never_the_shore(self):
        """(6) A way of its own on a bridge, however near the water, is not a foreshore path."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        for x in (50, 150): net.d[at(x, 400), 0] = N.K['path']
        net.d[at(150, 400), 1] |= N.BRIDGE
        S = Le.choose(net, [], [shapely.linestrings([[0, 460], [400, 460]])], [], [], built=[])[1]
        self.assertTrue(S[at(50, 400)]); self.assertFalse(S[at(150, 400)])
        S = Le.choose(net, [], [shapely.linestrings([[0, 410], [400, 410]])], [], [], built=[])[1]
        self.assertFalse(S[at(150, 400)])
        # one way over the bank and the bridge: the bank's half passes, and the bridge stays off all the same
        wo = np.full(len(net.kind), -1); wo[[at(50, 400), at(150, 400)]] = 7
        S = Le.choose(net, [], [shapely.linestrings([[0, 460], [400, 460]])], [], [], built=[], way_of=wo)[1]
        self.assertTrue(S[at(50, 400)]); self.assertFalse(S[at(150, 400)])
        # a bridge on the way counts in neither half of its share: the bank's passing half brings the blocked half in
        net = grid_net(n=5, step=100.0)
        for x in (50, 150, 250): net.d[at(x, 400), 0] = N.K['path']
        net.d[at(250, 400), 1] |= N.BRIDGE
        wo = np.full(len(net.kind), -1); wo[[at(50, 400), at(150, 400), at(250, 400)]] = 7
        S = Le.choose(net, [], [shapely.linestrings([[0, 410], [120, 410]])], [], [], built=[shapely.box(125, 402, 145, 409)], way_of=wo)[1]
        self.assertEqual([bool(S[at(x, 400)]) for x in (50, 150, 250)], [True, True, False])

    def test_parks_a_road_apart_are_one_parkland(self):
        """(6) Parks closed up across a gap narrower than twice CLOSE_M are one parkland: Art Gallery Road runs between the
        Domain's two precincts, mapped apart and each too small alone, and is a drive through the Domain."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        north, south = shapely.box(-50, 212, 450, 362), shapely.box(-50, 44, 450, 194)     # 7.5 and 7.8 ha, 18 m apart
        self.assertLess(max(north.area, south.area), Le.DRIVE_PARK_M2); self.assertLess(18.0, 2 * Le.CLOSE_M)
        road = [shapely.linestrings([[0, 206], [400, 206]])]
        P = Le.choose(net, [north, south], [], [], road)[0]
        self.assertTrue(P[at(50, 200)]); self.assertTrue(P[at(350, 200)])

    def test_the_rate_is_the_walks_laid_where_the_scale_holds_in_full(self):
        """(6) The rate's record is over the cells where the fitted scale holds in full, and its walks are those laid on the
        network, not those the balance sends (the indoor ones among them)."""
        from modellib import loads as Ld
        r = Ld.rate_record(np.array([1.0, 1.0, 0.5, 0.0]), np.array([10.0, 20.0, 30.0, 40.0]), np.array([5.0, 6.0, 7.0, 8.0]), np.array([4.0, 5.0, 6.0, 7.0]))
        self.assertEqual((r['cells'], r['present'], r['sent'], r['laid']), (2, 30.0, 11.0, 9.0))

    def test_the_rate_is_read_a_second_way(self):
        """(6) The check reads the cells where the scale holds in full, and the people present there, a second way, from the
        grids and the knots, not from the load's record: a rate taken over every cell would read "five for every ten" and
        pass a check that read the same report."""
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        inp = NS(inner=np.ones((2, 2), bool), centre_mass=lambda: np.array([[10.0, 20.0], [30.0, 0.0]]),
                 present_within=lambda: np.array([[100.0, 50.0], [200.0, 300.0]]), centre_knots={'least': 5.0, 'quartile': 60.0})
        self.assertEqual(model.rate_faults({'cells': 2, 'present': 40.0}, inp), [])
        self.assertTrue(model.rate_faults({'cells': 3, 'present': 60.0}, inp))
        self.assertTrue(model.rate_faults({'cells': 2, 'present': 41.0}, inp))
        self.assertTrue(model.rate_faults({'cells': 3, 'present': 40.0}, inp))

    def test_a_fault_in_a_sentence_stops_the_bake(self):
        """(6) A fault in a sentence stops the bake, the report saved for the reading."""
        import importlib
        model = importlib.import_module('model')
        saved = []
        with self.assertRaises(SystemExit): model.refuse('sydney', ['walk: a figure'], lambda: saved.append(1))
        self.assertEqual(saved, [1])
        self.assertIsNone(model.refuse('sydney', [], lambda: saved.append(2))); self.assertEqual(saved, [1])


class TheFollowUpsOn5bce7be(unittest.TestCase):
    """The orchestrator's four follow-ups on the review of 5bce7be (8 December 2026): a floor under "on the way", the way
    bringing a stretch in and never putting one out, the paths' sentence, and the pieces' use in the bake."""

    def setUp(self):
        import importlib
        self.M = importlib.import_module('model')

    def test_a_link_is_on_the_way_only_where_a_hundred_are_on_their_way(self):
        """(1) On the way only where the walking on its way to a stop or a place visitors go is half or more of all laid
        on the link and at least ON_THE_WAY_FLOOR (100) people a weekday at scale one: a quiet track keeps its place."""
        from modellib import leisure as Le
        self.assertEqual(Le.ON_THE_WAY_FLOOR, 100)
        P = np.ones(6, bool)
        day = {'walk.visitors': np.array([60.0, 99.0, 100.0, 150.0, 2000.0, 80.0]), 'walk.recreation': np.array([20.0, 0.0, 100.0, 151.0, 1999.0, 70.0])}
        self.assertEqual(Le.walked(P, day).tolist(), [True, True, False, True, False, True])   # 75% of 80; 99 alone; 100 of 200; under half; half; 80 of 150

    def test_walked_paths_is_the_walked_set(self):
        """(4) walked_paths hands on the set run read (inp.walked), the rules' paths only before it is read."""
        from types import SimpleNamespace as NS
        rules = np.array([True, True, False]); walked = np.array([True, False, False])
        np.testing.assert_array_equal(self.M.walked_paths(NS(walked=walked, leisure=lambda: (rules,))), walked)
        np.testing.assert_array_equal(self.M.walked_paths(NS(leisure=lambda: (rules,))), rules)

    def test_the_unseen_sites_read_the_walked_set(self):
        """(4) Each unseen site's share of links on the paths is read on the walked set; riding has none."""
        from types import SimpleNamespace as NS
        T = NS(sites=[NS(links=[(0, 1.0), (1, 1.0)]), NS(links=[(1, 1.0)]), NS(links=[])])
        inp = NS(walked=np.array([True, False, False]), leisure=lambda: (np.ones(3, bool),), net=NS(id=np.arange(3)))
        self.assertEqual(self.M.sites_on_paths(T, inp, 'walk').tolist(), [0.5, 0.0, 0.0])
        self.assertEqual(self.M.sites_on_paths(T, inp, 'ride').tolist(), [0.0, 0.0, 0.0])

    def test_the_week_names_and_records_the_walked_set(self):
        """(4) make_week's source for each link and its paths' record read the walked set, the rules' beside it."""
        from types import SimpleNamespace as NS
        rules = np.array([True, True, True, False]); walked = np.array([True, False, True, False])
        inp = NS(walked=walked, leisure=lambda: (rules, {'park': np.array([True, True, False, False]), 'shore': np.array([False, True, True, False])}),
                 paths_rec={'onTheWay': {'links': 1, 'km': 0.1}})
        idx = np.arange(4); basis = np.array([1, 1, 2, 1]); who = np.array([-1, -1, 0, -1]); site_src = np.array([5, 1])
        np.testing.assert_array_equal(self.M.week_sources(basis, who, site_src, inp, idx, 9), [9, 1, 5, 1])
        out = np.zeros((4, 4), np.uint8); out[:, 3] = basis | (np.array([9, 1, 5, 1]) << 2)
        rec = self.M.paths_record(inp, NS(length=np.array([100.0, 200.0, 300.0, 400.0])), idx, out, np.array([10.0, 20.0, 30.0, 40.0]), 9)
        self.assertEqual((rec['links'], rec['km'], rec['peopleWeekday']), (2, 0.4, 40.0))
        self.assertEqual(rec['byRule'], {'park': {'links': 1, 'km': 0.1}, 'shore': {'links': 1, 'km': 0.3}})
        self.assertEqual(rec['byTheRules'], {'links': 3, 'km': 0.6}); self.assertEqual(rec['onTheWay'], {'links': 1, 'km': 0.1})
        self.assertEqual((rec['naming'], rec['basis']['estimated'], rec['basis']['tied']), (1, 1, 1))

    def test_the_knots_are_read_again_from_the_walked_set(self):
        """(4) run reads the paths walked from the loads, then the knots again from the fit they leave, and lays the walks
        about a centre again only where the knots move."""
        from types import SimpleNamespace as NS
        flat = np.zeros((3, 24)); flat[:, 12] = 1.0
        comp = lambda k, fixed, part=None: NS(key=k, mode='walk', kind='cells', fixed=fixed, tidal='both', part=part, hour_weights=lambda: flat)
        comps = [comp('walk.rail', True), comp('walk.recreation', False), comp('walk.centre', False, 'fit')]
        L = {'walk.rail': np.array([[[150.0], [150.0]], [[15.0], [15.0]], [[30.0], [30.0]], [[0.0], [0.0]]]),
             'walk.recreation': np.array([[[25.0], [25.0]], [[100.0], [100.0]], [[5.0], [5.0]], [[0.0], [0.0]]]),
             'walk.centre': np.zeros((4, 2, 1))}
        infos = {k: {} for k in L}
        rules = np.array([True, True, True, False])
        for moved in (True, False):
            inp = NS(leisure=lambda: (rules,), net=NS(length=np.full(4, 100.0)), profiles=lambda: {}, centre_knots={'quartile': 5.0})
            seen, laid = [], []
            knots_of = lambda P: seen.append(np.array(P)) or ({'quartile': 9.0} if moved else {'quartile': 5.0})
            lay = lambda i, c, k: laid.append(k) or (L, infos)
            self.M.walked_and_knots(inp, comps, {'cal': 1}, L, infos, knots_of, lay)
            self.assertEqual(inp.walked.tolist(), [False, True, True, False])          # 300 of 350 on the way; 60 under the floor
            self.assertEqual(len(seen), 1); np.testing.assert_array_equal(seen[0], inp.walked)
            self.assertEqual(inp.centre_knots, {'quartile': 9.0 if moved else 5.0}); self.assertEqual(laid, [{'cal': 1}] if moved else [])

    def test_fit_mode_sets_apart_by_the_walked_set(self):
        """(4) fit_mode takes apart the counts on the walked set, not on the rules' paths."""
        from types import SimpleNamespace as NS
        n = 12; flat = lambda: np.full((3, 24), 1 / 24)
        comps = [NS(key='walk.amenity', kind='cells', fixed=False, mode='walk', hour_weights=flat),
                 NS(key='walk.errands', kind='cells', fixed=True, mode='walk', hour_weights=flat)]
        rng = np.random.default_rng(7)
        loads = {'walk.amenity': rng.uniform(50, 500, (n, 2, 1)), 'walk.errands': rng.uniform(5, 50, (n, 2, 1))}
        infos = {c.key: {'columns': ['day']} for c in comps}
        nan = np.full(24, np.nan)
        site = lambda k: NS(mode='walk', links=[(k, 1.0)], lon=k * 1000.0, lat=0.0, wd=np.full(24, 30.0 * (k + 1)), sa=nan, su=nan, we=None,
                            daily=None, src='cos-walking-count-surveys', id=f's{k}', name=f'site {k}', period=None, asof='2025-11', days=[5, 1, 1],
                            weekday=lambda: 1000.0)
        walked = np.zeros(n, bool); walked[[1, 4]] = True
        inp = NS(profiles=lambda: {}, leisure=lambda: (np.ones(n, bool),), walked=walked, box=(0, 0, 1, 1))
        T = self.M.fit_mode('melbourne', 'walk', comps, loads, infos, inp, [site(k) for k in range(n)], NS(grid=NS(fwd=lambda lon, lat: (lon, lat))), verbose=False)[0]
        self.assertEqual(np.nonzero(T.apart)[0].tolist(), [1, 4])

    def test_fit_mode_hands_the_bounds_to_choose(self):
        """(4) Counts six times the laid walks put the fitted form at its bound, where without the bound it would win on
        both counts: fit_mode writes the model as laid."""
        from types import SimpleNamespace as NS
        n = 12; flat = lambda: np.full((3, 24), 1 / 24)
        comps = [NS(key='walk.amenity', kind='cells', fixed=False, mode='walk', hour_weights=flat),
                 NS(key='walk.errands', kind='cells', fixed=True, mode='walk', hour_weights=flat)]
        rng = np.random.default_rng(3)
        am = rng.uniform(50, 500, (n, 2, 1)); loads = {'walk.amenity': am, 'walk.errands': np.full((n, 2, 1), 0.01)}
        infos = {c.key: {'columns': ['day']} for c in comps}
        nan = np.full(24, np.nan)
        site = lambda k: NS(mode='walk', links=[(k, 1.0)], lon=k * 1000.0, lat=0.0, wd=np.full(24, 6.0 * float(am[k, :, 0].sum()) / 24), sa=nan, su=nan, we=None,
                            daily=None, src='cos-walking-count-surveys', id=f's{k}', name=f'site {k}', period=None, asof='2025-11', days=[5, 1, 1],
                            weekday=lambda: 1000.0)
        inp = NS(profiles=lambda: {}, leisure=lambda: (np.zeros(n, bool),), box=(0, 0, 1, 1))
        _, _, _, _, _, _, chosen, table = self.M.fit_mode('melbourne', 'walk', comps, loads, infos, inp, [site(k) for k in range(n)],
                                                          NS(grid=NS(fwd=lambda lon, lat: (lon, lat))), verbose=False)
        lo = {f: table['forms'][f]['leftOut'] for f in table['forms'] if 'leftOut' in table['forms'][f]}
        self.assertNotEqual(self.M.F.choose(lo), 'laid')               # without the bound a fitted form wins
        self.assertEqual(chosen, 'laid')

    def test_the_rules_are_handed_the_sands_the_ways_and_the_buildings(self):
        """(4) paths' rules from the layers: only sand that touches the water is a shore, a way decides a blocked trail, and
        the buildings stand between."""
        import shapely
        from modellib import leisure as Le
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        row = [at(x, 400) for x in (50, 150, 250, 350)]
        for i in row + [at(150, 200)]: net.d[i, 0] = N.K['path']
        road = lambda g, cls, name, kind, wid: (g, cls, False, False, False, '0', name, '', '', '', '', '', kind, '', '', {}, (wid, {}))
        L = {'area': [(shapely.box(130, 205, 170, 215), 'beach')],              # a sandpit 5 m from a path, 195 m from the water
             'water': [], 'rail': [], 'road': [road(shapely.linestrings([[0, 400], [400, 400]]), 8, 'Bay Trail', 'cycleway', 111)]}
        for coast, house, want in (([[0, 410], [220, 410]], shapely.box(228, 402, 242, 408), [True, True, True, False]),     # brought in by its way
                                   ([[0, 410], [120, 410]], shapely.box(125, 402, 145, 409), [True, False, False, False])):   # kept off by the house
            park, shore, prom, info = Le.rules(net, L, [shapely.linestrings(coast)], lambda edges, h=house: [h])
            self.assertEqual([bool(v) for v in shore[row]], want)
            self.assertFalse(shore[at(150, 200)])
            self.assertEqual((info['sands'], info['sandsKept']), (1, 0))
        # a railway stands between as a building does (the review of b24c1c4): the trail at x 250 behind it stays off, its
        # way gone; the same trail with the railway in a tunnel is the shore's
        coast = [shapely.linestrings([[0, 410], [220, 410]])]
        for tunnel, want in ((False, [True, True, False, False]), (True, [True, True, True, False])):
            L2 = dict(L, road=[], rail=[(shapely.linestrings([[222, 398], [242, 418]]), 'rail', False, tunnel)])
            shore = Le.rules(net, L2, coast, lambda edges: [])[1]
            self.assertEqual([bool(v) for v in shore[row]], want, tunnel)

    def test_a_railway_in_a_tunnel_stands_nowhere(self):
        """(4) A railway, tramway or light rail stands between a trail and the water only where it is not in a tunnel."""
        import shapely
        from modellib import leisure as Le
        a, b = shapely.linestrings([[0, 0], [10, 0]]), shapely.linestrings([[0, 5], [10, 5]])
        self.assertEqual(Le.railways([(a, 'rail', False, False), (b, 'rail', False, True)]), [a])

    def test_the_bake_stops_on_a_fault_in_the_rate(self):
        """(4, beside) run hands the rate's second reading to the stop: a rate whose cells the grids do not bear stops the
        bake, the report saved first."""
        from types import SimpleNamespace as NS
        inp = NS(inner=np.ones((2, 2), bool), centre_mass=lambda: np.array([[10.0, 0.0], [20.0, 30.0]]),
                 present_within=lambda: np.array([[70.0, 70.0], [80.0, 50.0]]), centre_knots={'least': 5, 'quartile': 60})
        rep = {'modes': {'walk': {}}}; movement = {'fit': {}, 'sources': []}; saved = []
        with self.assertRaises(SystemExit):
            self.M.figures_or_stop('sydney', rep, movement, {'walk.centre': {'rate': {'cells': 3, 'present': 30.0}}}, inp, None, lambda: saved.append(1))
        self.assertEqual(saved, [1])
        self.M.figures_or_stop('sydney', rep, movement, {'walk.centre': {'rate': {'cells': 2, 'present': 30.0}}}, inp, None, lambda: saved.append(2))
        self.assertEqual(saved, [1]); self.assertEqual(rep['howFigures'], {})


def small_city(root, seed=1, k=None, procs=1):
    """A small city for loads.load (Inputs without its files): a 1 km square grid of footpaths, ten by ten cells of 100 m
    with jobs, shops and places to eat, one stop and its walks at a decay of 4, one shopping centre under a roof, and the
    knots of the walks about a centre set so that some cells hold the fitted scale in full."""
    from types import SimpleNamespace as NS
    from modellib import loads as Ld
    for c in ('sydney', 'melbourne'):
        os.makedirs(os.path.join(root, 'shared', 'movement', c), exist_ok=True)
        with open(os.path.join(root, 'shared', 'movement', c, 'totals.json'), 'w') as f: f.write('{"areas": []}')
    shutil.copy(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), os.path.join(root, 'shared', 'movement', 'parameters.json'))
    h = w = 10; rng = np.random.default_rng(2)
    arr = {'jobs': rng.integers(0, 300, (h, w)).astype(float), 'shops': rng.integers(0, 4, (h, w)).astype(float),
           'food': rng.integers(0, 3, (h, w)).astype(float), 'residents': np.full((h, w), 50.0)}
    ends = NS(a=lambda n: arr.get(n, np.zeros((h, w))), has=lambda n: n in arr, n0=0.0, x0=0.0, cell=100.0, h=h, w=w, stamp=lambda: ['small'])
    inp = Ld.Inputs.__new__(Ld.Inputs)
    xs = (np.arange(w) + 0.5) * 100.0; X, Y = np.meshgrid(xs, xs)
    unit = np.full((h, w), -1); unit[2:4, 2:4] = 0
    net = grid_net(n=21, step=50.0); net.ntype = np.zeros(len(net.nx), np.uint8)          # no node marked: the stop joins as a cell nearby
    inp.__dict__.update(city='sydney', root=root, box=None, inner_xy=None, procs=procs, net=net, graphs={}, ends=ends,
                        stops=NS(xy=np.array([[450.0, 450.0]]), cls=np.array(['bus']), day=lambda what: np.array([400.0])), X=X, Y=Y, inner=np.ones((h, w), bool),
                        outer=np.ones((h, w), bool), codes=np.array(['1']), cidx=np.zeros((h, w), int), cnames=np.array(['Small']),
                        _shop_visits=(5.0, 'five'), _eat=(arr['food'], 'one each'), _malls=(unit, ['Small Centre']), seed=seed,
                        _doors=__import__('modellib.doors', fromlist=['Doors']).Doors([], np.zeros((0, 2)), []))
    if k is not None: inp.k = k
    from modellib import components as Cm
    inp.stop_walks = {'bus': ({c.key: c for c in Cm.components('sydney')}['walk.bus'], 4.0)}        # model.run's, from the decays (round sixteen)
    P = inp.present_within(); inp.centre_knots = {'least': float(np.percentile(P, 10)), 'quartile': float(np.percentile(P, 60)), 'sites': 1}
    return inp


class KeyedDraws(unittest.TestCase):
    """The orchestrator's decision on the review of b24c1c4 (9 December 2026): a link's figure is the mean of several draws,
    and each draw is keyed to the seed, the draw's number, a draw group, the origin's place and the edge's tile, id and
    direction, never to a block's stream, its rank among the blocks or its count of origins. A block's stream re-drew every
    route of a block for any change in its box: two in three walking links within 1 km of a change moved by more than 10%,
    as many as a new seed moves."""

    def lay(self, net, mode, O_xy, O, D_xy, D, reach=600.0, **kw):
        G = A.Graph(net, mode, 'metric') if mode == 'walk' else A.Graph(net, mode)
        kw.setdefault('procs', 1)
        return A.run(G, O_xy, G.attach(O_xy, k=1), np.asarray(O, float), D_xy, G.attach(D_xy, k=1), D, [dict(o=0, d=0, beta=1.0, reach=reach)], **kw)

    def places(self):
        xs = np.arange(25.0, 2000.0, 100.0); gx, gy = np.meshgrid(xs, xs); D_xy = np.column_stack([gx.ravel(), gy.ravel()])
        return D_xy, np.ones((len(D_xy), 1))

    def test_a_change_away_from_an_origins_routes_leaves_its_loads_the_same(self):
        """A link taken away near one origin leaves another origin's loads, in the same block, the same to the bit, walking
        and riding; near the first, the loads move."""
        D_xy, D = self.places()
        O_xy = np.array([[100.0, 100.0], [1900.0, 1900.0]]); O = [[100.0], [100.0]]
        for mode in ('walk', 'ride'):
            net = grid_net(n=41, step=50.0); net.d[:, 1] |= N.RIDE; m = net.mid
            L0, _ = self.lay(net, mode, O_xy, O, D_xy, D, block=5000.0)
            near = int(np.nonzero((m[:, 0] == 125.0) & (m[:, 1] == 100.0))[0][0])
            net.d[near, 1] &= ~np.uint8(N.WALK | N.RIDE)
            L1, _ = self.lay(net, mode, O_xy, O, D_xy, D, block=5000.0)
            far = (m[:, 0] > 1000) & (m[:, 1] > 1000)
            self.assertGreater(float(L0[far].sum()), 0.0)
            self.assertTrue(np.array_equal(L0[far], L1[far]), mode)
            self.assertFalse(np.array_equal(L0[~far], L1[~far]), mode)

    def test_an_origin_draws_the_same_whatever_else_is_in_its_block(self):
        """An origin's loads, the same to the bit alone or with others in its block, whatever the size of the blocks."""
        D_xy, D = self.places(); net = grid_net(n=41, step=50.0); m = net.mid; far = (m[:, 0] > 1000) & (m[:, 1] > 1000)
        B = np.array([[1900.0, 1900.0]])
        alone, _ = self.lay(net, 'walk', B, [[100.0]], D_xy, D, block=5000.0)
        for block in (5000.0, 1500.0, 100.0):
            both, _ = self.lay(net, 'walk', np.vstack([[[100.0, 100.0], [300.0, 200.0]], B]), [[50.0], [70.0], [100.0]], D_xy, D, block=block)
            self.assertTrue(np.array_equal(alone[far], both[far]), block)

    def test_two_seeds_differ_and_one_seed_repeats(self):
        D_xy, D = self.places(); net = grid_net(n=41, step=50.0); O_xy = np.array([[1000.0, 1000.0]])
        a, _ = self.lay(net, 'walk', O_xy, [[100.0]], D_xy, D, seed=1)
        b, _ = self.lay(net, 'walk', O_xy, [[100.0]], D_xy, D, seed=2)
        c, _ = self.lay(net, 'walk', O_xy, [[100.0]], D_xy, D, seed=1)
        self.assertFalse(np.array_equal(a, b)); self.assertTrue(np.array_equal(a, c))
        g, _ = self.lay(net, 'walk', O_xy, [[100.0]], D_xy, D, seed=1, group='walk.other')
        self.assertFalse(np.array_equal(a, g))

    def test_a_figure_is_the_mean_of_its_draws(self):
        """k draws lay the mean of the k draws laid one at a time (draws 0 to k - 1), the trips and the person-kilometres
        kept; the draws may differ by origin."""
        net = grid_net(n=21, step=50.0)
        O_xy = np.array([[0.0, 0.0], [500.0, 200.0]]); O = np.array([[1000.0], [300.0]])
        D_xy = np.array([[500.0, 500.0], [900.0, 100.0], [300.0, 800.0]]); D = np.ones((3, 1))
        lay = lambda o, **kw: self.lay(net, 'walk', O_xy, o, D_xy, D, reach=3000.0, **kw)
        L4, s4 = lay(O, draws=4)
        one = [lay(O, draws=1, draw0=j) for j in range(4)]
        np.testing.assert_allclose(L4, np.mean([L for L, _ in one], 0), rtol=1e-5, atol=1e-3)
        self.assertAlmostEqual(float(s4['trips'][0]), 1300.0, delta=0.01)
        pk = lambda L: float((L.sum(1)[:, 0] * net.length).sum())
        self.assertAlmostEqual(pk(L4), float(np.mean([pk(L) for L, _ in one])), delta=1e-5 * pk(L4))
        self.assertAlmostEqual(float(s4['dsum'][0]), float(np.mean([s['dsum'][0] for _, s in one])), delta=1e-6 * float(s4['dsum'][0]))
        self.assertGreater(int((L4.sum(1)[:, 0] > 0).sum()), int((one[0][0].sum(1)[:, 0] > 0).sum()))
        Lm, _ = lay(O, draws=np.array([4, 1]))
        first = np.mean([lay(O * [[1.0], [0.0]], draws=1, draw0=j)[0] for j in range(4)], 0); second = lay(O * [[0.0], [1.0]], draws=1)[0]
        np.testing.assert_allclose(Lm, first + second, rtol=1e-5, atol=1e-3)

    def test_the_centres_two_parts_share_their_draws_and_nothing_else_does(self):
        """The walks about a centre's two parts are one group, so that they sum to the whole whatever the knots; every other
        component has a group of its own, or errands, school and work from one home would take the same detours."""
        from modellib import loads as Ld, components as Cm
        for city in ('melbourne', 'sydney'):
            g = {c.key: Ld.draw_group(c) for c in Cm.components(city)}
            self.assertEqual(g['walk.centre'], g['walk.centre.one'])
            rest = [v for k, v in g.items() if k not in ('walk.centre', 'walk.centre.one')]
            self.assertEqual(len(set(rest)), len(rest)); self.assertNotIn(g['walk.centre'], rest)
        D_xy, D = self.places(); net = grid_net(n=41, step=50.0)
        O_xy = np.array([[500.0, 500.0], [1500.0, 700.0], [900.0, 1600.0]]); O = np.array([[300.0], [200.0], [100.0]]); w = np.array([[0.3], [0.8], [0.5]])
        lay = lambda o, grp: self.lay(net, 'walk', O_xy, o, D_xy, D, group=grp, draws=3)[0]
        whole = lay(O, 'walk.centre')
        np.testing.assert_allclose(lay(O * w, 'walk.centre') + lay(O * (1 - w), 'walk.centre'), whole, rtol=1e-5, atol=1e-3)
        self.assertGreater(float(np.abs(lay(O * w, 'walk.centre') + lay(O * (1 - w), 'walk.other') - whole).max()), 1.0)

    def test_the_c_and_numpy_draws_agree(self):
        """Each factor in [1, 1 + NOISE), its mean half the detour over one; the compiled helper and numpy draw alike."""
        rng = np.random.default_rng(3); base = rng.uniform(1, 100, 20000)
        ek = rng.integers(0, 2 ** 62, 20000, dtype=np.int64).astype(np.uint64)
        K = A.draw_key(1, A.group_key('walk.errands'), 0, np.array([123]), np.array([-456]))[0]
        a = A.perturb(base, ek, K, np.empty_like(base))
        lib, A._LIB = A._LIB, False
        try: b = A.perturb(base, ek, K, np.empty_like(base))
        finally: A._LIB = lib
        self.assertTrue(np.array_equal(a, b))
        f = a / base; self.assertGreaterEqual(float(f.min()), 1.0); self.assertLess(float(f.max()), 1.0 + A.NOISE)
        self.assertAlmostEqual(float(f.mean()), 1.0 + A.NOISE / 2, delta=0.002)
        K2 = A.draw_key(1, A.group_key('walk.errands'), 1, np.array([123]), np.array([-456]))[0]
        self.assertLess(abs(float(np.corrcoef(f, A.perturb(base, ek, K2, np.empty_like(base)) / base)[0, 1])), 0.05)

    def test_the_key_carries_each_of_its_parts(self):
        """A draw's key turns on each of the seed, the group, the draw's number and the origin's east and north; an edge's
        on each of its tile's two numbers, its link's id and its direction. Two origins a metre apart draw apart, and so
        do a link's two directions."""
        rng = np.random.default_rng(5); n = 2000
        p = [rng.integers(-10 ** 6, 10 ** 6, n) for _ in range(5)]
        for f, parts in ((A.draw_key, p), (A.edge_keys, p[:4])):
            k0 = f(*parts)
            for i in range(len(parts)):
                q = list(parts); q[i] = q[i] + 1
                self.assertTrue(bool(np.all(f(*q) != k0)), (f.__name__, i))
        self.assertEqual(len(set(A.draw_key(1, 7, 0, p[3], p[4]).tolist())), n)


class KeyedDrawsInTheLoads(unittest.TestCase):
    """The draws through loads.load on a small city: the walks about a centre as the mean of k draws, each balanced on its
    own draw; the two parts summing to the whole; the rate's walks those laid; every seed and scheme a cache of its own;
    the same bytes whatever the number of processes."""

    def setUp(self):
        from modellib import loads as Ld, components as Cm
        self.Ld = Ld; self.root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.root)
        self.comps = {c.key: c for c in Cm.components('sydney')}

    def test_the_walks_about_a_centre_are_the_mean_of_balanced_draws(self):
        import copy
        inp = small_city(self.root, k={'walk.centre': 2})
        fit, one = self.comps['walk.centre'], self.comps['walk.centre.one']
        Lf, If = self.Ld.load(inp, fit); Lo, Io = self.Ld.load(inp, one)
        whole = copy.copy(fit); whole.part = None
        Lw, Iw = self.Ld.load(inp, whole)
        np.testing.assert_allclose(np.asarray(Lf) + np.asarray(Lo), np.asarray(Lw), rtol=1e-4, atol=1e-2)
        self.assertEqual(If['draws'], {'seed': 1, 'scheme': self.Ld.A.SCHEME, 'joins': self.Ld.A.JOINS, 'k': 2})       # the joins rule waits behind its switch
        self.assertEqual(len(If['balance']['byDraw']), 2); self.assertEqual(Io['balance']['byDraw'], If['balance']['byDraw'])     # one balance a draw, both parts
        # the rate's walks are those laid, not those sent: some are made inside the centre
        r = If['rate']; self.assertGreater(r['cells'], 0); self.assertLess(r['laid'], r['sent'] - 1.0)
        # one draw differs from the mean of two
        inp1 = small_city(self.root, k={'walk.centre': 1}); inp1.centre_knots = inp.centre_knots
        L1, I1 = self.Ld.load(inp1, fit)
        self.assertEqual(I1['draws']['k'], 1); self.assertFalse(np.array_equal(np.asarray(L1), np.asarray(Lf)))

    def test_a_second_seed_or_scheme_never_reads_the_firsts_cache(self):
        import importlib
        model = importlib.import_module('model')
        inp = small_city(self.root, k={'walk.centre': 2}); fit = self.comps['walk.centre']
        L1, _ = self.Ld.load(inp, fit)
        inp2 = small_city(self.root, seed=2, k={'walk.centre': 2}); inp2.centre_knots = inp.centre_knots
        L2, I2 = self.Ld.load(inp2, fit)
        self.assertEqual(I2['draws']['seed'], 2); self.assertFalse(np.array_equal(np.asarray(L1), np.asarray(L2)))
        inp3 = small_city(self.root, k={'walk.centre': 3}); inp3.centre_knots = inp.centre_knots
        self.assertEqual(self.Ld.load(inp3, fit)[1]['draws']['k'], 3)
        was = self.Ld.A.SCHEME; self.Ld.A.SCHEME = was + ' (another)'
        try: self.assertEqual(self.Ld.load(inp, fit)[1]['draws']['scheme'], was + ' (another)')
        finally: self.Ld.A.SCHEME = was
        was = self.Ld.A.JOINS; self.Ld.A.JOINS = was + ' (another)'        # how a point joins the network (the review of 21d9ced)
        try: self.assertEqual(self.Ld.load(inp, fit)[1]['draws']['joins'], was + ' (another)')
        finally: self.Ld.A.JOINS = was
        self.assertTrue(np.array_equal(np.asarray(self.Ld.load(inp, fit)[0]), np.asarray(L1)))      # the first seed's, read again
        d = N.work_dir('sydney', self.root)
        self.assertEqual(len([f for f in os.listdir(os.path.join(d, 'loads')) if f.startswith('walk.centre-') and f.endswith('.npy')]), 5)
        # the decays' cache too (of a component whose decay is found: the walks about a centre's is not, round sixteen)
        bus = self.comps['walk.bus']
        with unittest.mock.patch.object(model, 'calibrate', lambda i, c, P, root, T=None: {c.key: 4.0}), unittest.mock.patch.object(model.Lg, 'targets', lambda i, P, root: {'bus': (400.0, 'b')}):
            for i in (small_city(self.root, k={'walk.bus': 2}), small_city(self.root, seed=2, k={'walk.bus': 2}), small_city(self.root, k={'walk.bus': 3})):
                model.calibrations(i, [bus], self.root)
        self.assertEqual(len([f for f in os.listdir(d) if f.startswith('calibration-walk.bus-')]), 3)

    def test_a_decay_is_found_on_its_own_seeds_draws(self):
        """The walks at lunch, their decay searched for the survey's length: every laying of the search on the seed's draws,
        in the component's group."""
        import importlib
        from modellib import components as Cm
        model = importlib.import_module('model'); lunch = self.comps['walk.lunch']
        tl = Cm.trip_length; Cm.trip_length = lambda city, comp, root=None: (600.0, 'test')
        try:
            for seed in (1, 2):
                inp = small_city(self.root, seed=seed); inp.origin_mass = lambda comp: np.full((10, 10), 20.0)
                one, calls = self.spy_runs(lambda: model.calibrate(inp, lunch, Cm.parameters(self.root), self.root))
                self.assertIn(lunch.key, one); self.assertTrue(calls)
                self.assertEqual({(kw['seed'], kw['group']) for _, kw in calls}, {(seed, 'walk.lunch')})
        finally: Cm.trip_length = tl

    def test_a_balanced_component_is_the_mean_of_draws_each_balanced_on_its_own(self):
        """Each draw balanced on its own decays and laid as balanced on the same draw; the mean of those layings is the load.
        A hospital beside one cafe: the cafe holds to its share in every draw, so in their mean."""
        from types import SimpleNamespace as NS
        G = A.Graph(grid_net(), 'walk', 'metric')
        O_xy = np.array([[0.0, 0.0], [800.0, 800.0], [400.0, 300.0]]); O = np.array([[1000.0], [100.0], [300.0]])
        xs, ys = np.meshgrid([750.0, 800.0, 850.0], [750.0, 800.0, 850.0])
        D_xy = np.vstack([[[50.0, 0.0]], np.column_stack([xs.ravel(), ys.ravel()]), [[420.0, 330.0], [380.0, 250.0]]]); D = np.ones((12, 1))
        oa, da = G.attach(O_xy, k=1), G.attach(D_xy, k=1); cols = [dict(o=0, d=0, beta=2.0, reach=600)]
        kw = dict(block=1500, batch=16, procs=1, pairs=None, arrivals=True, indoor=None, per_origin=False, seed=3, group='walk.centre')
        L, st, sent, whole, rec = self.Ld.lay_balanced(NS(), G, O_xy, oa, O, D_xy, da, D, cols, 3, None, 'test', kw)
        each = []
        for j in range(3):
            Oj, Dj, how = self.Ld.balance(G, O_xy, oa, O, D_xy, da, D, cols, 1500, 1, seed=3, group='walk.centre', draw=j)
            each.append((A.run(G, O_xy, oa, Oj, D_xy, da, Dj, cols, block=1500, batch=16, procs=1, arrivals=True, seed=3, group='walk.centre', draw0=j), Oj, Dj))
        np.testing.assert_allclose(L, np.mean([r[0][0] for r in each], 0), rtol=1e-5, atol=1e-3)
        np.testing.assert_allclose(st['arrive'], np.mean([r[0][1]['arrive'] for r in each], 0), rtol=1e-6)
        np.testing.assert_allclose(sent[:, 0], np.mean([r[1][:, 0] for r in each], 0))
        self.assertGreater(float(np.abs(each[0][2] / each[1][2] - 1).max()), 1e-6)      # the draws' balances differ
        share = float(O.sum()) / 12                                                      # each destination's share of all the walks
        self.assertLessEqual(float(st['arrive'][0][0]), share * 1.02)                  # the cafe at its share, in the mean
        self.assertTrue(all(float(r[0][1]['arrive'][0][0]) <= share * 1.02 for r in each))
        self.assertEqual((rec['draws'], len(rec['byDraw'])), (3, 3))
        # each draw's decays and its laying on the same costs: draw j balanced on draw j, then laid on draw j
        calls = []; real = A.run

        def spy(*a, **kw):
            calls.append((bool(kw.get('matrix')), kw.get('draw0'), kw.get('draws'), kw.get('seed'), kw.get('group'))); return real(*a, **kw)
        A.run = spy
        try: self.Ld.lay_balanced(NS(), G, O_xy, oa, O, D_xy, da, D, cols, 3, None, 'test', kw)
        finally: A.run = real
        self.assertEqual(calls, [(m, j, 1, 3, 'walk.centre') for j in range(3) for m in (True, False)])

    def spy_runs(self, f):
        """f()'s calls of assign.run: the arguments of each, kept."""
        calls = []; real = self.Ld.A.run

        def spy(*a, **kw):
            calls.append((a, kw)); return real(*a, **kw)
        self.Ld.A.run = spy
        try: out = f()
        finally: self.Ld.A.run = real
        return out, calls

    def test_a_component_is_laid_as_the_mean_of_its_k_draws(self):
        """The walks to shops and places to eat, k = 3: the load is the mean of draws 0, 1 and 2 laid one at a time, on the
        same inputs; one draw differs."""
        amen = self.comps['walk.amenity']
        (L3, I3), calls = self.spy_runs(lambda: self.Ld.load(small_city(self.root, k={'walk.amenity': 3}), amen))
        main = [(a, kw) for a, kw in calls if kw.get('label') == amen.key]
        self.assertEqual(len(main), 1); a, kw = main[0]
        self.assertEqual((kw['draws'], kw['seed'], kw['group'], I3['draws']['k']), (3, 1, 'walk.amenity', 3))
        one = [np.asarray(self.Ld.A.run(*a, **dict(kw, draws=1, draw0=j))[0], np.float64) for j in range(3)]
        np.testing.assert_allclose(np.asarray(L3, np.float64), np.mean(one, 0), rtol=1e-5, atol=1e-3)
        L1, _ = self.Ld.load(small_city(self.root, k={'walk.amenity': 1}), amen)
        self.assertFalse(np.array_equal(np.asarray(L1), np.asarray(L3)))

    def test_the_walk_on_from_the_paths_is_drawn_k_times_in_a_group_of_its_own(self):
        """A walk for its own sake: the walk on from the paths is keyed to a group of its own (not the walk to them, nor any
        component's), every search of its decay on that group and the seed, and its laying the mean of the k draws."""
        from modellib import leisure as Le, components as Cm
        inp = small_city(self.root, seed=4, k={'walk.recreation': 2}); rec = self.comps['walk.recreation']
        P = inp.net.mid[:, 1] == 500.0; xy, m, nodes = Le.points(inp.net, P); inp._leisure = (P, {}, xy, m, nodes)
        arrive = np.zeros(len(xy)); arrive[:5] = 10.0
        tl = Cm.trip_length; Cm.trip_length = lambda city, comp, root=None: (900.0, 'test')
        try: (L, s, how), calls = self.spy_runs(lambda: self.Ld.stroll(inp, rec, arrive, {'trips': np.array([50.0]), 'dsum': np.array([15000.0])}))
        finally: Cm.trip_length = tl
        self.assertIsNotNone(L); self.assertGreater(len(calls), 1)
        groups = {self.Ld.draw_group(c) for city in ('sydney', 'melbourne') for c in Cm.components(city)}
        self.assertEqual(len({kw['group'] for _, kw in calls}), 1); self.assertNotIn(calls[0][1]['group'], groups)
        self.assertEqual({kw['seed'] for _, kw in calls}, {4})
        self.assertEqual([kw.get('draws', 1) for _, kw in calls if kw.get('label')], [2])

    def test_the_same_seed_gives_the_same_bytes_whatever_the_processes(self):
        fit = self.comps['walk.centre']; out = []
        for procs in (1, 3):
            inp = small_city(self.root, k={'walk.centre': 2}, procs=procs)
            out.append(np.array(self.Ld.load(inp, fit, force=True)[0]))
        self.assertTrue(np.array_equal(out[0], out[1]))


class TheDrawsKeysAndSums(unittest.TestCase):
    """The review of 21d9ced (K15, K17): a draw is keyed to its origin's place in whole metres, not to a coarser block; and
    the trips laid from each origin sum its draws, several of which may share a batch."""

    def setUp(self):
        self.net = grid_net(); self.G = A.Graph(self.net, 'walk', 'metric')

    def lay(self, xy, **kw):
        D_xy = np.array([[600.0, 600.0]]); xy = np.array([xy], float)
        return A.run(self.G, xy, self.G.attach(xy, k=1), np.array([[100.0]]), D_xy, self.G.attach(D_xy, k=1), np.ones((1, 1)),
                     [dict(o=0, d=0, beta=0.1, reach=3000)], procs=1, **kw)

    def test_a_draw_is_keyed_to_the_origins_place_in_whole_metres(self):
        L0 = self.lay([0.0, 0.0])[0]
        np.testing.assert_array_equal(self.lay([0.0, 0.4])[0], L0)            # the same whole metre: the same draw
        self.assertFalse(np.array_equal(self.lay([0.0, 0.6])[0], L0))          # the next metre: another

    def test_the_trips_laid_from_an_origin_sum_all_its_draws(self):
        O_xy = np.array([[0.0, 0.0], [300.0, 0.0]]); D_xy = np.array([[600.0, 600.0]])
        _, st = A.run(self.G, O_xy, self.G.attach(O_xy, k=1), np.array([[100.0], [40.0]]), D_xy, self.G.attach(D_xy, k=1), np.ones((1, 1)),
                      [dict(o=0, d=0, beta=0.1, reach=3000)], procs=1, batch=16, draws=8, per_origin=True)
        np.testing.assert_allclose(np.asarray(st['laidO'])[:, 0], [100.0, 40.0], rtol=1e-5)


class TiesOfNoLength(unittest.TestCase):
    """The review of 21d9ced: two nodes in one place, joined by a link of no length, are at one distance from any point; the
    node tree chose which of them a point joined beyond its reach (or as its k-th nearest), by the network's numbering, so
    the link of no length carried a trip or not as the network was numbered, far from any change (up to 128 people on
    the walks about a centre). A point's nearest nodes at one distance are now taken in the order of their nodes' keys,
    which stay with the place: the least key of the edges leaving each (its link's tile, id and direction)."""

    @staticmethod
    def net(swap):
        """West (0, 0) to a place at (300, 0) held by two nodes joined by a link of no length, to east (600, 0); the two
        nodes numbered 1 and 2, or 2 and 1. Each link keeps its id whatever the numbering."""
        p = [0, 2, 1, 3] if swap else [0, 1, 2, 3]                        # physical node -> its number
        xy = np.array([[0.0, 0.0], [300.0, 0.0], [300.0, 0.0], [600.0, 0.0]])
        nx, ny = np.zeros(4), np.zeros(4)
        for q in range(4): nx[p[q]], ny[p[q]] = xy[q]
        ends = [(0, 1), (1, 2), (2, 3)]; a = np.array([p[u] for u, v in ends]); b = np.array([p[v] for u, v in ends]); L = 3
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED
        length = np.array([300.0, 0.0, 300.0], np.float32)
        vx = np.column_stack([nx[a], nx[b]]).ravel(); vy = np.column_stack([ny[a], ny[b]]).ravel()
        return N.Net(dict(a=a, b=b, length=length, d=d, nkey=np.arange(4), nx=nx, ny=ny, id=np.array([11, 12, 13]), tx=np.zeros(L, int), ty=np.zeros(L, int),
                          idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]), vs=np.arange(0, 2 * L + 1, 2), vx=vx, vy=vy,
                          ntype=np.zeros(4, np.uint8), version='test', box=None))

    def test_a_point_joins_the_same_place_whatever_the_numbering(self):
        O_xy = np.array([[0.0, -10.0]]); O = np.array([[100.0]]); D_xy = np.array([[300.0, 200.0]]); D = np.ones((1, 1))
        got = []
        for swap in (False, True):
            net = self.net(swap); G = A.Graph(net, 'walk', 'metric')
            att = G.attach(D_xy, k=6, reach=150.0, far=600.0)           # beyond reach: its one nearest, of two in one place
            self.assertEqual(int((att[0] >= 0).sum()), 1)
            node = int(att[0][0, 0]); links = sorted(int(net.id[i]) for i in np.nonzero((net.a == node) | (net.b == node))[0])
            L, _ = A.run(G, O_xy, G.attach(O_xy, k=1), O, D_xy, att, D, [dict(o=0, d=0, beta=0.1, reach=3000)], procs=1)
            got.append((links, float(L[1].sum())))
        self.assertEqual(got[0], got[1])
        # within reach, the k-th nearest cut between the two nodes of one place: the same one kept whatever the numbering
        kept = []
        for swap in (False, True):
            net = self.net(swap); G = A.Graph(net, 'walk', 'metric'); n = G.attach(np.array([[300.0, 10.0]]), k=1, reach=150.0)[0][0, 0]
            kept.append(sorted(int(net.id[i]) for i in np.nonzero((net.a == n) | (net.b == n))[0]))
        self.assertEqual(kept[0], kept[1])
        self.assertIn('joins', __import__('modellib.loads', fromlist=['draws']).draws(types_ns(), types_ns(key='walk.rail')))

    def test_the_k_nearest_hold_every_tie_they_cut(self):
        """Many nodes in one place: the k kept are those of the least keys, however many the tree holds there."""
        from types import SimpleNamespace as NS
        net = grid_net(5); G = A.Graph(net, 'walk', 'metric')
        G.x = G.x.copy(); G.y = G.y.copy(); G.x[G.nodes[:20]] = 100.0; G.y[G.nodes[:20]] = 100.0; G.__dict__.pop('_tree', None)
        nodes, cost = G.attach(np.array([[100.0, 110.0]]), k=6, reach=150.0)
        nk = G.node_keys()
        self.assertTrue(np.all(cost[0] == 10.0))
        self.assertEqual(sorted(nk[nodes[0]].tolist()), sorted(nk[G.nodes[:20]].tolist())[:6])
        # a stop's marked nodes in one place, more than it keeps: those of the least keys
        mk = G.nodes[:20]; got, c = G.attach_marked(np.array([[100.0, 110.0]]), mk, reach=50.0, k=12)
        self.assertTrue(np.all(c[0] == 0.0)); self.assertEqual(sorted(nk[got[0]].tolist()), sorted(nk[mk].tolist())[:12])


def types_ns(**kw):
    from types import SimpleNamespace as NS
    return NS(**kw)


class TheBakesPieces(unittest.TestCase):
    """The review of b24c1c4: run and make_week could stop calling the pieces they are made of and every test passed."""

    def calls(self, f):
        import ast, inspect, textwrap
        tree = ast.parse(textwrap.dedent(inspect.getsource(f)))
        return {n.func.id if isinstance(n.func, ast.Name) else n.func.attr for n in ast.walk(tree)
                if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))}

    def fake_run(self, stage, seed=1, parameters=False, stop=None, modes=('walk',), centre=None, root=None, more=(), ids=None, **kw):
        """model.run on a 36-node grid with every piece that reads a city's files made here: the loads as first laid, those
        the paths walked lay again (walked_and_knots), a table of three counts, each count's share of its links on the paths
        walked; `more`, [(object, name, fake)], set after them. Returns (what run returned or raised, what the fakes saw)."""
        import importlib, tempfile
        from types import SimpleNamespace as NS
        from modellib import trips as Tr, report as R, params as Pm
        M = importlib.import_module('model')
        net = grid_net(n=6); net.bake = 'test'; L = len(net.id); seen = {}
        comps = [NS(key='walk.amenity', mode='walk', kind='cells', fixed=False, part=None, indoor=False, balanced=False, stroll=False, describe=lambda: {'key': 'walk.amenity'})]
        first = ({'walk.amenity': np.ones((L, 2, 1))}, {'walk.amenity': {'trips': 1.0}})
        again = ({'walk.amenity': np.full((L, 2, 1), 2.0)}, {'walk.amenity': {'trips': 2.0, 'lost': [0.5], 'unjoined': [3.0]}})
        walked = np.zeros(L, bool); walked[:6] = True

        class Inputs:
            def __init__(self, city, box=None, inner=None, city_path=None, procs=8, seed=1, k=None, ends_at_doors=False):
                seen['seed'] = seed; seen['ends_at_doors'] = self.ends_at_doors = ends_at_doors
                self.city, self.box, self.seed, self.k, self.net = city, box, seed, {'walk.centre': 8}, net
                self.leisure, self.graph, self.root, self.stops = (lambda: (walked, {})), (lambda mode: None), root, None
                self.joins_rule, self.profiles = (lambda: 'doors-fake'), (lambda: {})
                self.net_path = None

        def walked_and_knots(inp, comps_, calib, loads, infos, knots_of, lay=None):
            seen['wk'] = loads; inp.walked, inp.paths_rec = walked, {'walked': {}}
            inp.on_the_way = (np.nonzero(walked)[0], np.array([550.0, 100.0, 900.0, 0.0, 0.0, 0.0]), np.full(6, 1000.0))
            if centre: return again[0], again[1] | {'walk.centre': {'rate': {'laid': centre[0], 'present': centre[1], 'sent': centre[1], 'cells': 3}}}
            return again

        T = TheDecisionsOfRoundEight.table(self, n=3)
        T.fitted = comps; T.comps = comps; T.X = T.X[:, :, :1]; T.Xf = T.Xf[:, :, :1]; T.apart = np.zeros(3, bool)
        for k, st in enumerate(T.sites): st.on, st.dist, st.links, st.id = 'footpath', 1.0, [(k, 1.0)], (ids or ['s:0', 's:1', 's:2'])[k]

        def fit_mode(city, mode, comps_, loads, infos, inp, sites, E, verbose=True):
            seen['fit'] = loads
            return T, np.ones((len(F.BAND_KEYS), 1)), {'sum': (T.y, T.y)}, np.ones(3, bool), [None] * 3, np.zeros(3, bool), 'laid', {'forms': {'laid': {'scales': {'walk.centre': 1.0} if centre else {}}}, 'chosen': 'laid', 'underAFiftieth': []}

        y = np.array([100.0, 200.0, 300.0])
        week = lambda *a, **k: seen.setdefault('under', []).append(k.get('under')) or (np.zeros((L, 4), np.uint8), np.arange(L), [({'key': 'walk.x.01', 'mode': 'walk'}, np.zeros(len(N.KINDS)))],
                                {'_baked': np.zeros(L, bool), '_vPage': None, 'countOnly': [], 'classes': 1}
                                | ({'_kept': {'centroids': np.ones((1, 74)), 'meanSquare': 0.5}} if k.get('refit') else {}), np.zeros(L), np.zeros(L, int),
                                {'sum': np.zeros(L), 'log': np.zeros(L)}, ([], []))
        def stopped(*a, **k):
            seen['figures'] = True
            raise SystemExit('a figure the report does not bear')
        tmp = tempfile.mkdtemp()
        fakes = [(Tr, 'Ends', lambda city: NS(grid=NS(fwd=lambda lon, lat: (lon, lat)))), (M.Ld, 'Inputs', Inputs), (M.Cm, 'components', lambda city: comps),
                 (M, 'calibrations', lambda inp, c: {}), (M.Cn, 'load', lambda city: ([], None)), (M.Cn, 'match', lambda *a, **k: []),
                 (M.Wy, 'load', lambda *a, **k: None), (M.Cn, 'shared', lambda sites, skip=None: []), (M, 'run_loads', lambda inp, c, cal: first),
                 (M, 'walked_and_knots', walked_and_knots), (M.N, 'work_dir', lambda city, root=None: tmp), (M, 'fit_mode', fit_mode),
                 (M, 'fit_councils', lambda inp, xy: seen.setdefault('councils', len(xy)) and []), (M, 'unmatched_counts', lambda *a: []), (M, 'test_table', lambda *a, **k: ([], y, y * 2, {'set': 'every site'})),
                 (M.Cn, 'unmatched', lambda sites: []), (M, 'kept_out_list', lambda sites: {}), (M, 'sites_on_paths', lambda T_, inp, mode: np.array([0.25, 0.5, 0.75])),
                 (R, 'svg_map', lambda *a, **k: None), (M, 'Sources', lambda city: NS(paths=lambda city, apart: 5, list=[])), (M, 'scooter_shares', lambda: {}),
                 (M, 'make_week', week), (M, 'place_own', lambda *a: 0), (R, 'person_km', lambda *a: {'ratio': 1.0}), (R, 'busiest', lambda *a: []),
                 (R, 'councils', lambda *a: []), (M, 'fit_json', lambda m, city=None: {}), (M, 'figures_or_stop', stop or stopped),
                 (M, 'class_scooter', lambda kinds, city, shares: (None, None)), (M.W, 'save_kept', lambda city, rec, root=None: seen.setdefault('kept', rec)),
                 (Pm, 'record', lambda *a, **k: seen.setdefault('record', k.get('root')) or {}),
                 (M, 'site_day_one', lambda T_, cm, loads, infos, S, profiles: np.array([0.4, 1.66, 9.0]))] + [(o, n, f(seen, net) if n.startswith('@') else f) for o, n, f in more]
        fakes = [(o, n.lstrip('@'), f) for o, n, f in fakes]
        saved = [(o, n, getattr(o, n)) for o, n, _ in fakes]
        try:
            for o, n, f in fakes: setattr(o, n, f)
            try: got = M.run('melbourne', None, False, stage, 1, modes, parameters, seed, **kw)
            except SystemExit as e: got = e
        finally:
            for o, n, f in saved: setattr(o, n, f)
            shutil.rmtree(tmp, ignore_errors=True)
        return got, seen

    def test_run_hands_on_what_its_pieces_make(self):
        """The review of 21d9ced: five mutants that kept each call and dropped its effect passed. run hands the seed to the
        inputs, the fit the loads the paths walked laid again, the record each count's share on the paths, and stops where a
        figure is not the report's; --parameters is for the first seed alone."""
        rep, seen = self.fake_run('fit', seed=3)
        self.assertEqual(seen['seed'], 3)
        self.assertEqual(float(seen['fit']['walk.amenity'][0, 0, 0]), 2.0)                      # walked_and_knots' loads
        self.assertEqual([u['onPaths'] for u in sorted(rep['modes']['walk']['unseen'], key=lambda u: u['name'])], [0.25, 0.5, 0.75])
        for u in rep['modes']['walk']['unseen']:                                  # the road beside each site's links (walkBeside)
            self.assertEqual(len(u['beside']), len(u['links'])); self.assertTrue(all(c == -1 for c in u['beside']))
        self.assertEqual(rep['draws']['seed'], 3)
        self.assertEqual({k: rep['components'][0]['load'][k] for k in ('trips', 'lost', 'unjoined')}, {'trips': 2.0, 'lost': [0.5], 'unjoined': [3.0]})   # the trips that join nothing too
        self.assertEqual([r['name'] for r in rep['modes']['walk']['nearTheHalf']], ['site 0'])         # decision 2, in the record
        self.assertLess(seen['councils'], 3)                                     # site 0 names no council (decision 1)
        got, seen = self.fake_run('week')
        self.assertTrue(seen.get('figures')); self.assertIsInstance(got, SystemExit)
        got, seen = self.fake_run('fit', seed=3, parameters=True)
        self.assertIsInstance(got, SystemExit); self.assertNotIn('seed', seen)                   # stopped before anything is read
        self.assertIn('first two seeds (1 and 2)', str(got))

    def test_run_hands_on_the_joins_rule_and_names_it(self):
        """The review of round ten (J11, J15): with the joins rule on (from round sixteen unless --no-ends-at-doors) run builds
        its inputs with it, and the report's draws name the rule that ran; with it off, neither."""
        rep, seen = self.fake_run('fit')
        self.assertIs(seen['ends_at_doors'], True); self.assertEqual(rep['draws']['ends'], 'doors-fake')
        rep, seen = self.fake_run('fit', ends_at_doors=False)
        self.assertIs(seen['ends_at_doors'], False); self.assertNotIn('ends', rep['draws'])

    def test_a_refit_says_why_and_keeps_what_it_fitted(self):
        """The review of round ten (KC4, KC5): a refit of the kept classes with no reason stops before anything is read; a
        refit with one writes the classes it fitted, both modes', with the reason and the bake they were fitted on."""
        for why in ('', '   '):
            got, seen = self.fake_run('all', modes=('walk', 'ride'), refit=why)
            self.assertIsInstance(got, SystemExit); self.assertIn('says why', str(got)); self.assertNotIn('seed', seen)
        from modellib import params as Pm
        pair = [(Pm, 'under_pair', lambda *a, **k: [1.0, 1.0, 1.0])]          # the two seeds' model under the counts (mend 2)
        got, seen = self.fake_run('all', modes=('walk', 'ride'), refit='a test of the refit', more=pair)
        self.assertIsInstance(got, SystemExit); self.assertTrue(seen.get('figures'))                  # on to the figures' check
        k = seen['kept']
        self.assertEqual((k['reason'], k['fittedOn']['seed'], k['fittedOn']['city']), ('a test of the refit', 1, 'test'))
        for m in ('walk', 'ride'):
            self.assertEqual(k[m]['meanSquare'], 0.5); self.assertEqual(np.asarray(k[m]['centroids']).shape, (1, 74))
            self.assertEqual([c['key'] for c in k[m]['classes']], ['walk.x.01'])
        got, seen = self.fake_run('all', modes=('walk', 'ride'), more=pair)
        self.assertTrue(seen.get('figures')); self.assertNotIn('kept', seen)                           # a bake without a refit keeps nothing

    def test_a_bake_writes_the_kept_classes_and_clusters_nothing(self):
        """The review of round ten (KC2, KC7): a bake not asked to refit clusters nothing afresh, gives each link the
        nearest kept class and writes the kept classes as the named bake wrote them, not its own members' hours."""
        import importlib, tempfile
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        net = grid_net(n=6); L = len(net.id); rng = np.random.default_rng(1)
        comps = [NS(key='walk.recreation', mode='walk', kind='cells', fixed=True, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24), daylight=0.5, weather='recreation')]
        loads = {'walk.recreation': rng.uniform(10, 100, (L, 2, 1)).astype(np.float32)}; infos = {'walk.recreation': {'columns': ['day']}}
        walked = np.zeros(L, bool); walked[:10] = True
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        inp = NS(net=net, profiles=lambda: {}, graph=lambda mode: A.Graph(net, mode, 'metric'), walked=walked, leisure=lambda: (walked, {'park': walked}), root=tmp)
        T = F.Table.__new__(F.Table); B = len(F.BAND_KEYS)
        T.sites, T.fitted, T.comps, T.fixed, T.Hk = [], [], comps, comps, {}
        T.hours = np.zeros((0, 3, 24)); T.known = np.zeros((0, 3, 24), bool); T.y = np.zeros((0, B)); T.H = np.zeros((0, B)); T.X = np.zeros((0, B, 0))
        T.Hf, T.Xf, T.xy, T.daily_count, T.age = T.H, T.X, np.zeros((0, 2)), np.zeros(0), np.zeros(0)
        week = lambda refit: M.make_week('melbourne', 'walk', comps, loads, infos, inp, T, np.zeros((B, 0)), [None] * B, 'sum', [],
                                         NS(index_of=lambda s: 2), 0, paths_src=5, refit=refit)
        out, idx_all, cls, summary = week('the test: 60 links, classes fitted here')[:4]
        C = summary['_kept']['centroids']
        kept = [dict(c, key=f'walk.kept.{i + 1:02d}', weekday=[1 / 24] * 24) for i, (c, _) in enumerate(cls)]
        W.save_kept('melbourne', {'fittedOn': {'network': 'test', 'seed': 1}, 'reason': 'a test', 'walk': {'centroids': C, 'meanSquare': 0.25, 'classes': kept}}, root=tmp)
        was = W.classes
        def no_clustering(*a, **k): raise AssertionError('a bake not asked to refit clustered afresh')
        try:
            W.classes = no_clustering
            out2, idx2, cls2, summary2 = week(None)[:4]
        finally: W.classes = was
        self.assertEqual([c for c, _ in cls2], kept)
        self.assertTrue(all(k_ is None for _, k_ in cls2))
        self.assertLessEqual(set(out2[:, 1].tolist()), set(range(1, len(kept) + 1)))                     # each link a kept class
        self.assertEqual(summary2['classesKept']['reason'], 'a test'); self.assertEqual(summary2['classesKept']['meanSquare']['fitted'], 0.25)

    def test_the_sentence_keeps_its_figure(self):
        """The orchestrator's round eleven: parameters.json keeps each sentence's figure (Melbourne 1.6 walks a person since
        bake22, Sydney seven for every ten); a bake writes it unless the figure it finds lies beyond the kept figure's
        rounding cell (a tenth) by more than a third of the cell; the report and parameters.json give both. Round thirteen:
        the figure a bake finds is the mean of its first two seeds' own figures, each run with --parameters, and only the
        run that completes the two moves the kept figure (bake22's seeds found 1.603 and 1.534 in Melbourne, as far apart
        as the slack); the decays are the first seed's alone. Round fourteen (mend 3): only that run judges; every other
        run's words take the kept figure, and the pair is matched by the model's code as well."""
        import importlib, tempfile
        from modellib import params as Pm
        M = importlib.import_module('model')
        self.assertEqual((M.FIGURE_CELL, M.FIGURE_SLACK, M.PARAMETER_SEEDS), (0.1, 1 / 3, (1, 2)))
        cases = [(1.448, 1.5, (1.5, False)), (1.469, 1.5, (1.5, False)), (1.42, 1.5, (1.5, False)), (1.41, 1.5, (1.4, True)), (1.59, 1.5, (1.6, True)),
                 (1.58, 1.5, (1.5, False)), (0.692, 0.7, (0.7, False)), (0.62, 0.7, (0.7, False)), (0.61, 0.7, (0.6, True)), (1.448, None, (1.4, True))]
        for own, kept, want in cases: self.assertEqual(M.kept_figure(own, kept), want, (own, kept))
        # the branch's figures are bake26's (round twenty-one, item 1: the orchestrator's decision on its sentence, plan 45b5b76):
        # Sydney 0.8, the mean of its seeds 0.794 and 0.782 lying beyond the kept 0.7's band; Melbourne 1.6 kept
        self.assertEqual((Pm.kept_figure('melbourne'), Pm.kept_figure('sydney'), Pm.kept_figure('brisbane')), (1.6, 0.8, None))
        P = json.load(open(os.path.join(ROOT, 'shared', 'movement', 'parameters.json')))['model']['sentenceFigure']
        self.assertEqual({c: (v['src'], v['lastBake']['figure']) for c, v in P.items()}, {'melbourne': (Pm.FIGURE_SRC, 1.536), 'sydney': (Pm.FIGURE_SRC, 0.788)})
        self.assertEqual({c: {k: (q['figure'], q.get('centreScale')) for k, q in v['seeds'].items()} for c, v in P.items()},
                         {'melbourne': {'1': (1.534, 2.6782), '2': (1.539, 2.6866)}, 'sydney': {'1': (0.794, 1.2108), '2': (0.782, 1.1919)}})
        self.assertIn('from bake23 the figure a bake finds is the mean of its first two seeds', Pm.FIGURE_SRC)
        # the words a visitor reads, and their check, take the written figure
        fc = [{'code': '24600', 'name': 'Melbourne', 'sites': 30}, {'code': '20660', 'name': 'Darebin', 'sites': 2}]
        m = {'forms': {'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': 1.4}}, 'laid': {'leftOut': {'medianRatio': 0.6}}}},
             'fitCouncils': fc, 'km': {'ratio': 2.0}, 'centreRate': {'walksAPerson': 1.448, 'kept': 1.5, 'written': 1.5, 'beyondKept': False}}
        h = M.centre_words(m, 'melbourne')
        self.assertIn('lays 1.5 short walks', h); self.assertEqual(M.check_how(m, h), [])
        self.assertTrue(M.check_how(m, h.replace('lays 1.5 short', 'lays 1.4 short')))
        # run: the kept figure written; without --parameters nothing is recorded
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); shutil.copy(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), pj)
        before = open(pj, encoding='utf-8').read()
        fig = lambda: json.load(open(pj))['model']['sentenceFigure']['melbourne']
        cr = lambda rep: rep['modes']['walk']['centreRate']
        for seed, laid, written, beyond in ((2, 1548.0, 1.6, False), (1, 1400.0, 1.6, True), (1, 1669.0, 1.6, False)):   # the kept 1.6 each time
            rep, seen = self.fake_run('fit', seed=seed, parameters=False, centre=(laid, 1000.0), root=tmp)
            self.assertEqual((cr(rep)['walksAPerson'], cr(rep)['found'], cr(rep)['kept'], cr(rep)['written'], cr(rep)['beyondKept']), (laid / 1000.0, laid / 1000.0, 1.6, written, beyond))
        self.assertEqual(open(pj, encoding='utf-8').read(), before)                               # none of those moves it
        # the first seed with --parameters records its own figure and the decays, and moves nothing
        rep, seen = self.fake_run('fit', seed=1, parameters=True, centre=(1730.0, 1000.0), root=tmp)
        self.assertEqual(seen['record'], tmp)                                                     # --parameters writes under the inputs' root
        code = M.code_version()
        self.assertEqual((fig()['value'], fig()['lastBake']['figure'], fig()['seeds']), (1.6, 1.536, {'1': {'figure': 1.73, 'centreScale': 1.0, 'network': 'test', 'city': 'test'} | M.pair_key('melbourne', True) | {'code': code}}))
        self.assertEqual((cr(rep)['found'], cr(rep)['foundFrom'], cr(rep)['written'], cr(rep)['beyondKept']), (1.73, "this seed's own figure", 1.6, True))
        # the second completes the two: the mean, 1.67, lies within the kept 1.6's slack, and 1.6 is kept, not the mean to a
        # tenth (the review of round twelve: F6 again, at its new place); it writes no decays
        rep, seen = self.fake_run('fit', seed=2, parameters=True, centre=(1610.0, 1000.0), root=tmp)
        self.assertNotIn('record', seen)
        self.assertEqual((cr(rep)['found'], cr(rep)['foundFrom'], cr(rep)['written'], cr(rep)['beyondKept']), (1.67, "the mean of the first two seeds' own figures", 1.6, False))
        f = fig(); self.assertEqual((f['value'], f['lastBake'], set(f['seeds'])), (1.6, {'figure': 1.67, 'network': 'test', 'city': 'test'} | M.pair_key('melbourne', True) | {'code': code, 'seeds': [1, 2]}, {'1', '2'}))
        # the first seed again, read after the second without --parameters, finds the mean
        rep, seen = self.fake_run('fit', seed=1, parameters=False, centre=(1730.0, 1000.0), root=tmp)
        self.assertEqual((cr(rep)['found'], cr(rep)['written']), (1.67, 1.6))
        # a pair recorded on another network is not read: the seed's own figure is found
        P = json.load(open(pj)); keep = json.dumps(P)
        for q in P['model']['sentenceFigure']['melbourne']['seeds'].values(): q['network'] = 'another'
        json.dump(P, open(pj, 'w')); rep, seen = self.fake_run('fit', seed=1, parameters=False, centre=(1730.0, 1000.0), root=tmp)
        self.assertEqual((cr(rep)['found'], cr(rep)['foundFrom'], cr(rep)['written']), (1.73, "this seed's own figure", 1.6))
        open(pj, 'w').write(keep)
        # a pair beyond the slack moves it, to the figure written, not either seed's own rounded (round twelve: a mutant passed)
        self.fake_run('fit', seed=1, parameters=True, centre=(1830.0, 1000.0), root=tmp)
        rep, seen = self.fake_run('fit', seed=2, parameters=True, centre=(1750.0, 1000.0), root=tmp)
        f = fig(); self.assertEqual((f['value'], f['lastBake']['figure'], cr(rep)['written'], cr(rep)['kept']), (1.8, 1.79, 1.8, 1.6))
        self.assertEqual(json.load(open(pj))['model']['sentenceFigure']['sydney']['value'], 0.8)
        P1 = json.load(open(pj)); P0 = json.loads(before); P1.pop('model'); P0.pop('model'); self.assertEqual(P1, P0)
        # the first seed begins its bake's seeds afresh; a second seed with no first recorded on its network stops at once
        seeds = Pm.record_seed('melbourne', 2, 1.5, {'network': 'other', 'city': 'other'}, tmp)
        self.assertEqual(seeds, {'2': {'figure': 1.5, 'network': 'other', 'city': 'other'}}); self.assertEqual(fig()['value'], 1.8)
        self.assertEqual(Pm.record_seed('melbourne', 1, 1.4, {'network': 'other', 'city': 'other'}, tmp), {'1': {'figure': 1.4, 'network': 'other', 'city': 'other'}})
        shutil.copy(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), pj)
        got, seen = self.fake_run('fit', seed=2, parameters=True, centre=(1570.0, 1000.0), root=tmp)
        self.assertIsInstance(got, SystemExit); self.assertIn('run seed 1 with --parameters first', str(got)); self.assertNotIn('fit', seen)

    def test_make_week_names_the_paths_source_and_records_them(self):
        """make_week on 60 links with no count: the links of the paths walked for their own sake name the paths' source (the
        rest the model's) and the summary records them (paths_record)."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        net = grid_net(n=6); L = len(net.id); rng = np.random.default_rng(1)
        comps = [NS(key='walk.recreation', mode='walk', kind='cells', fixed=True, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24), daylight=0.5, weather='recreation')]
        loads = {'walk.recreation': rng.uniform(10, 100, (L, 2, 1)).astype(np.float32)}; infos = {'walk.recreation': {'columns': ['day']}}
        walked = np.zeros(L, bool); walked[:10] = True
        inp = NS(net=net, profiles=lambda: {}, graph=lambda mode: A.Graph(net, mode, 'metric'), walked=walked, leisure=lambda: (walked, {'park': walked}))
        T = F.Table.__new__(F.Table); B = len(F.BAND_KEYS)
        T.sites, T.fitted, T.comps, T.fixed, T.Hk = [], [], comps, comps, {}
        T.hours = np.zeros((0, 3, 24)); T.known = np.zeros((0, 3, 24), bool); T.y = np.zeros((0, B)); T.H = np.zeros((0, B)); T.X = np.zeros((0, B, 0))
        T.Hf, T.Xf, T.xy, T.daily_count, T.age = T.H, T.X, np.zeros((0, 2)), np.zeros(0), np.zeros(0)
        out, idx_all, cls, summary = M.make_week('melbourne', 'walk', comps, loads, infos, inp, T, np.zeros((B, 0)), [None] * B, 'sum', [],
                                                 NS(index_of=lambda s: 2), 0, paths_src=5, refit='the test: 60 links, classes of their own')[:4]
        src = out[:, 3] >> 2
        self.assertEqual(set(src[walked[idx_all]].tolist()), {5}); self.assertEqual(set(src[~walked[idx_all]].tolist()), {1})
        self.assertEqual((summary['paths']['links'], summary['paths']['naming'], summary['paths']['source']), (10, 10, 5))

    def test_the_seed_names_and_carries(self):
        """The review of 21d9ced (C4 to C8): Inputs keeps the seed it is given; a second seed's files are named for it; Sydney
        is scored with Melbourne's fit of its own seed."""
        import importlib, tempfile, json as js
        from types import SimpleNamespace as NS
        M = importlib.import_module('model'); Ld = M.Ld
        self.assertEqual((M.seed_tag(1), M.seed_tag(2), M.seed_tag(8)), ('', '-seed2', '-seed8'))
        saved = [(Ld.N, 'load'), (Ld, 'Ends'), (Ld, 'Stops'), (Ld, 'councils')]
        saved = [(o, n, getattr(o, n)) for o, n in saved]
        try:
            Ld.N.load = lambda *a, **k: NS(); Ld.Ends = lambda *a, **k: NS(centres=lambda: (np.zeros((2, 2)), np.zeros((2, 2))))
            Ld.Stops = lambda ends: NS(); Ld.councils = lambda *a, **k: ([], np.zeros((2, 2), int), [])
            inp = Ld.Inputs('sydney', seed=3, k={'walk.rail': 2})
        finally:
            for o, n, f in saved: setattr(o, n, f)
        self.assertEqual((inp.seed, inp.k), (3, {'walk.rail': 2}))
        asked = []
        was = M.melbourne_fit
        try:
            M.melbourne_fit = lambda mode, seed=1: (asked.append(seed), (None, None))[1]
            self.assertEqual(M.carried_over('sydney', 'walk', None, [], 4), {'why': "no fit of Melbourne's yet"})
        finally: M.melbourne_fit = was
        self.assertEqual(asked, [4])
        tmp = tempfile.mkdtemp(); was = M.N.work_dir
        try:
            for name, v in (('fit-aa.json', 1.0), ('fit-aa-seed2.json', 2.0)):
                with open(os.path.join(tmp, name), 'w') as f: js.dump({'walk': {'v': v}}, f)
            M.N.work_dir = lambda city, root=None: tmp
            self.assertEqual(M.melbourne_fit('walk')[0], {'v': 1.0}); self.assertEqual(M.melbourne_fit('walk', 2)[0], {'v': 2.0})
            self.assertEqual(M.melbourne_fit('walk', 3), (None, None))
        finally:
            M.N.work_dir = was; shutil.rmtree(tmp, ignore_errors=True)

    def test_run_and_make_week_go_through_their_pieces(self):
        import importlib
        model = importlib.import_module('model')
        self.assertLessEqual({'walked_and_knots', 'sites_on_paths', 'figures_or_stop'}, self.calls(model.run))
        self.assertLessEqual({'week_sources', 'paths_record'}, self.calls(model.make_week))


class TheClassesKept(unittest.TestCase):
    """The orchestrator's mend 1 on the review of round eight (9 December 2026): the week's classes were made afresh on
    every bake (k-means on a sample weighted by volume), so a link's class, and the page's word at its peak, moved with
    changes far from it (5% of busy links between two bakes whose volumes agree but for 51 links). The classes are fitted
    once, on a named bake, and kept in the repo, a file a city; every bake gives each link the nearest kept class, whose
    hours and levels are the named bake's; the report sets the bake's mean square from its classes beside the named
    bake's; a refit is a command run on purpose."""

    def feats(self, n=6000, seed=4):
        rng = np.random.default_rng(seed); C = rng.uniform(0, 1, (10, 74))
        F_ = (C[rng.integers(0, 10, n)] + 0.08 * rng.standard_normal((n, 74))).astype(np.float32)
        return F_, rng.lognormal(3, 1.5, n)

    def test_a_bake_gives_each_link_the_nearest_kept_class(self):
        F_, vol = self.feats()
        C, lab = W.classes(F_, vol, 8)
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        rec = {'fittedOn': {'network': 'n', 'seed': 1}, 'reason': 'a test', 'walk': {'centroids': C, 'meanSquare': W.mean_square(F_, vol, C, lab), 'classes': [{'key': 'walk.x.01'}] * len(C)}}
        W.save_kept('sydney', rec, root=tmp)
        kept = W.load_kept('sydney', root=tmp)
        np.testing.assert_array_equal(np.asarray(kept['walk']['centroids'], float), C)            # every bit of every centroid
        np.testing.assert_array_equal(W.nearest(F_, np.asarray(kept['walk']['centroids'], float))[0], lab)
        self.assertEqual(kept['reason'], 'a test'); self.assertIsNone(W.load_kept('melbourne', root=tmp))
        with self.assertRaises(SystemExit): W.kept_or_stop('melbourne', root=tmp)
        # a twin whose volumes are the same but a few links a step of the byte up: the clustering as built moves classes,
        # the kept classes move none
        twin = vol.copy(); twin[:5] *= 2 ** (1 / 14)
        self.assertFalse(np.array_equal(W.classes(F_, twin, 8)[1], lab))
        np.testing.assert_array_equal(W.nearest(F_, C)[0], lab)
        # the mean square: each link's squared distance from its class, weighted as the clustering's sample weighs it
        d2 = ((F_.astype(np.float64) - C[lab]) ** 2).sum(1); w = np.sqrt(np.maximum(vol, 0))
        self.assertAlmostEqual(W.mean_square(F_, vol, C, lab), float((w * d2).sum() / w.sum()), places=9)
        np.testing.assert_allclose(W.nearest(F_, C)[1], d2, rtol=1e-6, atol=1e-6)

    def test_the_week_reads_the_kept_classes_and_a_refit_writes_them(self):
        import importlib, inspect
        M = importlib.import_module('model')
        calls = TheBakesPieces.calls(self, M.make_week)
        self.assertLessEqual({'kept_or_stop', 'nearest', 'mean_square'}, calls)
        self.assertIn('save_kept', TheBakesPieces.calls(self, M.run))
        self.assertIsNone(inspect.signature(M.run).parameters['refit'].default)
        self.assertIn('--refit-classes', inspect.getsource(M.main))


class TheDecisionsOfRoundEight(unittest.TestCase):
    """The orchestrator's decisions on round eight (9 December 2026): a count the whole model lays next to nothing at takes
    no part in the scale's fit (1); the report lists the counts the draw may move between the fit and the paths' test (2);
    the sentence says the centre's scale lays fewer where fewer are about only where the scale is clear of one (3)."""

    def table(self, n=40, seed=5):
        """A walking table as F.Table makes it: the walks to stops, between shops and about a centre, counted at the centre's
        scale of two with some scatter; site 0 counted at sixty times the whole model at one, eighty in its first band."""
        from types import SimpleNamespace as NS
        rng = np.random.default_rng(seed); B = len(F.BAND_KEYS)
        comps = [NS(key='walk.rail', kind='stops', mode='walk'), NS(key='walk.amenity', kind='cells', mode='walk'),
                 NS(key='walk.centre', kind='cells', mode='walk')]
        X = rng.uniform(10, 1000, (n, B, 3)); H = rng.uniform(10, 200, (n, B))
        y = (H + X[:, :, 0] + 2.0 * X[:, :, 2]) * rng.lognormal(0, 0.3, (n, B))
        T = F.Table.__new__(F.Table)
        T.y, T.H, T.X, T.Hf, T.Xf, T.age, T.fitted, T.comps, T.fixed, T.Hk = y, H, X, H.copy(), X.copy(), np.zeros(n), comps, comps, [], {}
        T.xy = np.column_stack([np.arange(n) * 1000.0, np.zeros(n)]); T.daily_count = np.full(n, np.nan)
        T.sites = [NS(src='s', name=f'site {k}', links=[(k, 1.0)], mode='walk') for k in range(n)]
        T.y[0] = 60.0 * (T.H[0] + T.X[0].sum(1)); T.y[0, 0] *= 80.0 / 60.0
        return T

    def test_a_count_the_model_lays_next_to_nothing_at_takes_no_part_in_the_scale(self):
        T = self.table()
        self.assertEqual(np.nonzero(F.far_under(T))[0].tolist(), [0])
        n = len(T.sites)
        np.testing.assert_array_equal(F.fit_form(T, np.arange(n), 'centre'), F.fit_form(T, np.arange(1, n), 'centre'))
        old = F.NEXT_TO_NOTHING
        try:
            F.NEXT_TO_NOTHING = 1e9          # were it in the fit, it would pull the scale toward it
            self.assertFalse(F.far_under(T).any())
            self.assertGreater(F.fit_form(T, np.arange(n), 'centre')[0, 2], F.fit_form(T, np.arange(1, n), 'centre')[0, 2] * 1.02)
        finally:
            F.NEXT_TO_NOTHING = old
        self.assertEqual(F.NEXT_TO_NOTHING, 50.0)
        # at a fiftieth exactly it stays; a band it did not count, or counted as nought, never takes it out
        T.y[1, 0] = 50.0 * (T.H[1, 0] + T.X[1, 0].sum()); T.y[2, 1] = np.nan; T.H[2, 1] = 0.0; T.X[2, 1] = 0.0
        T.y[3, 1] = 0.0; T.H[3, 1] = 0.0; T.X[3, 1] = 0.0
        self.assertEqual(np.nonzero(F.far_under(T))[0].tolist(), [0])
        # it stays in the left-out score, as the miss it is
        P, _ = F.left_out(T, np.ones(n, bool), 'centre')
        self.assertTrue(np.isfinite(P[0]).all())

    def test_the_report_names_each_with_the_count_and_the_models_figure(self):
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        T = self.table(); n = len(T.sites)
        saved = (F.Table, F.sets)
        try:
            F.Table = lambda *a, **k: T
            F.sets = lambda sites, xy, city, paths, mode: (np.array([None] * n, object), np.zeros(n, bool), np.zeros(n, bool), np.ones(n, bool))
            inp = NS(box='box', walked=np.zeros(n, bool), profiles=lambda: None)
            out = model.fit_mode('sydney', 'walk', T.comps, {}, {}, inp, T.sites, NS(grid=None), verbose=False)
        finally:
            F.Table, F.sets = saved
        S, fitset, table = out[1], out[3], out[7]
        self.assertTrue(fitset[0])                                   # still a count of the fit's set, scored left out
        self.assertEqual(table['forms']['centre']['leftOut']['sites'], n)
        np.testing.assert_allclose(S, F.fit_form(T, np.arange(1, n), table['chosen']))
        u = table['underAFiftieth']
        self.assertEqual([r['name'] for r in u], ['site 0'])
        self.assertEqual(u[0]['band'], F.BAND_KEYS[0])
        self.assertAlmostEqual(u[0]['count'], round(float(T.y[0, 0]), 1))
        self.assertAlmostEqual(u[0]['modelAtOne'], round(float(T.H[0, 0] + T.X[0, 0].sum()), 1))
        y, p = T.weekday(T.H + T.X.sum(2), T.Hf + T.Xf.sum(2))
        self.assertEqual(u[0]['weekday'], {'count': round(float(y[0])), 'modelAtOne': round(float(p[0]))})
        self.assertEqual(u[0]['judgedOn'], 'weekday')
        self.assertEqual(F.in_scale(T, fitset).tolist(), [False] + [True] * (n - 1))   # nor names a council the fit is in

    def test_the_fiftieth_is_judged_on_the_weekdays_total(self):
        """The orchestrator's mend 2 on the review of round eight (9 December 2026): judged by a band, a count whose quietest
        hours the model lays little on left the scale's fit though its day was near (the Harbour Bridge's south end, x8.2
        under over the weekday), and the list moved with the seed. The fiftieth is judged on the weekday's total, the counted
        weekday bands against the model over them (or its daily mean against the model's whole day); where a site counted
        no weekday, on the band it counted most."""
        T = self.table(); tot = T.H + T.X.sum(2); wb = [F.BAND_KEYS.index(b) for b in F.BANDS]
        # site 1: eighty times under in its night band, its weekday ten times
        T.H[1, 0] = 1.0; T.X[1, 0] = 0.0; tot = T.H + T.X.sum(2)
        T.y[1] = 10.0 * tot[1]; T.y[1, 0] = 80.0 * tot[1, 0]
        T.y[1, wb[1:]] = (10.0 * tot[1, wb].sum() - T.y[1, 0]) * tot[1, wb[1:]] / tot[1, wb[1:]].sum()
        # site 2: sixty times under over its weekday, eleven times in one band
        T.y[2, wb] = 60.0 * tot[2, wb]; T.y[2, wb[2]] = 11.0 * tot[2, wb[2]]
        T.y[2, wb] *= 60.0 * tot[2, wb].sum() / T.y[2, wb].sum()
        # site 3: a Saturday alone, sixty times under; site 4: a Sunday alone, under but its Saturday, which it counted most, near
        sat, sun = F.BAND_KEYS.index('saturday'), F.BAND_KEYS.index('sunday')
        T.y[3] = np.nan; T.y[3, sat] = 60.0 * tot[3, sat]
        T.y[4] = np.nan; T.y[4, sat] = 1e6; T.H[4, sat] = 1e6 / 3; T.X[4, sat] = 0.0; T.y[4, sun] = 900.0 * tot[4, sun]
        # site 5: a daily mean alone, judged on the model's whole weekday; site 6 the same, near
        T.y[5] = np.nan; T.daily_count[5] = 60.0 * (T.Hf[5, wb] + T.Xf[5, wb].sum(1)).sum()
        T.y[6] = np.nan; T.daily_count[6] = 20.0 * (T.Hf[6, wb] + T.Xf[6, wb].sum(1)).sum()
        # site 7: a weekday band counted as nought is no band counted, and the model's hours there are not set against it
        T.y[7, wb[0]] = 0.0; T.H[7, wb[0]] = 1e9
        T.y[7, wb[1:]] = 55.0 * tot[7, wb[1:]]
        # site 8: at a fiftieth exactly it stays
        T.y[8, wb] = 50.0 * tot[8, wb]
        self.assertEqual(np.nonzero(F.far_under(T))[0].tolist(), [0, 2, 3, 5, 7])
        rec = {r['name']: r for r in F.far_under_record(T, np.ones(len(T.sites), bool))}
        self.assertEqual(sorted(rec), ['site 0', 'site 2', 'site 3', 'site 5', 'site 7'])
        self.assertEqual([rec[f'site {k}']['judgedOn'] for k in (0, 2, 3, 5, 7)], ['weekday', 'weekday', 'saturday', 'weekday', 'weekday'])
        y, p = T.weekday(T.H + T.X.sum(2), T.Hf + T.Xf.sum(2))
        self.assertEqual(rec['site 5']['weekday'], {'count': round(float(y[5])), 'modelAtOne': round(float(p[5]))})
        self.assertEqual(rec['site 7']['weekday']['count'], round(float(T.y[7, wb[1:]].sum())))
        self.assertEqual(rec['site 7']['weekday']['modelAtOne'], round(float(tot[7, wb[1:]].sum())))
        self.assertEqual(rec['site 3']['weekday'], None)

    def test_the_counts_the_draw_may_move_are_listed(self):
        """Decision 2: every count shown to the model with more than half its links on the rules' paths, whose share of the
        walking on its way lies within ten points of the half, with its share, its people on their way and its place."""
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        from modellib import leisure as Le
        P = np.array([True, True, True, True, False, True, True])
        idx = np.nonzero(P)[0]
        way = np.array([415.0, 500.0, 900.0, 59.0, 59.0, 61.0]); tot = np.array([755.0, 1000.0, 1000.0, 100.0, 100.0, 100.0])
        inp = NS(leisure=lambda: (P,), on_the_way=(idx, way, tot))
        sites = [NS(name='Hyde Park', src='a', links=[(0, 1.0)]), NS(name='a street', src='a', links=[(1, 1.0), (4, 1.0), (4, 1.0)]),
                 NS(name='a wharf', src='a', links=[(2, 1.0)]), NS(name='held', src='a', links=[(3, 1.0)]),
                 NS(name='edge', src='a', links=[(5, 1.0), (6, 1.0)])]
        T = NS(sites=sites)
        fit = np.array([True, True, True, False, False]); apart = np.array([False, False, False, False, True])
        got = model.near_the_half(T, inp, fit, apart)
        self.assertEqual([(r['name'], r['share'], r['set']) for r in got], [('Hyde Park', 0.55, 'fit'), ('edge', 0.6, 'apart')])
        self.assertEqual(got[0]['onTheWay'], 415)
        self.assertEqual(model.NEAR_THE_HALF, 0.1); self.assertEqual(Le.ON_THE_WAY_AT, 0.5)
        self.assertEqual(model.near_the_half(T, NS(leisure=lambda: (P,)), fit, apart), [])

    def test_the_paths_walked_hand_on_each_links_share_on_the_way(self):
        import importlib
        from types import SimpleNamespace as NS
        model = importlib.import_module('model')
        P = np.array([True, True, False])
        day = {'walk.rail': np.array([800.0, 100.0, 50.0]), 'walk.recreation': np.array([200.0, 900.0, 50.0])}
        inp = NS(leisure=lambda: (P,), net=NS(length=np.array([100.0, 50.0, 10.0])))
        W1, rec = model.paths_walked(inp, lambda idx: {k: v[idx] for k, v in day.items()})
        i, way, tot = rec['_way']
        self.assertEqual(i.tolist(), [0, 1]); np.testing.assert_allclose(way, [800.0, 100.0]); np.testing.assert_allclose(tot, [1000.0, 1000.0])
        calls = []
        def pw(inp_, day_of):
            calls.append(1); return np.array([len(calls) == 1] * 3), {'walked': {'links': 1, 'km': 0.1}, 'onTheWay': {'links': 0, 'km': 0.0}, '_way': (np.array([len(calls)]), None, None)}
        saved = (model.paths_walked, model.day_at_one)
        try:
            model.paths_walked, model.day_at_one = pw, lambda *a: None
            inp = NS(centre_knots={'k': 1}, walked=None)
            comps = [NS(key='walk.centre', part='scale')]
            model.walked_and_knots(inp, comps, None, {}, {}, lambda paths: {'k': 2}, lay=lambda *a: ({'relaid': 1}, {}))
        finally:
            model.paths_walked, model.day_at_one = saved
        self.assertEqual(len(calls), 2)
        self.assertEqual(inp.on_the_way[0].tolist(), [1])           # the first reading's, as the set kept
        self.assertNotIn('_way', inp.paths_rec)                     # the record stays JSON

    def test_the_sentence_says_fewer_only_where_the_scale_is_clear_of_one(self):
        """Decision 3: at or beyond x1.25, or at or under x0.8; the scale's standard error by leaving a site out is 13% to
        14% in both cities."""
        import importlib
        model = importlib.import_module('model')
        fc = [{'name': 'Sydney', 'sites': 90}]
        form = lambda s: {'forms': {'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': s}}}}, 'fitCouncils': fc,
                          'km': {'ratio': 1.6}, 'centreRate': {'walksAPerson': 0.7}}
        says = lambda s: 'where fewer are about, and' in model.centre_words(form(s), 'sydney')
        self.assertEqual(model.CLEAR_OF_ONE, 1.25)
        for s, want in ((1.0664, False), (1.2499, False), (1.25, True), (2.83, True), (0.8001, False), (0.8, True), (0.5, True), (1.0, False)):
            self.assertEqual(says(s), want, s)
        self.assertIn('it lays more where fewer are about', model.centre_words(form(0.7), 'sydney'))


if __name__ == '__main__':
    unittest.main()


def net_of(xy, ends, kinds='footpath', beside=None):
    """A Net of links between the given nodes: ends [(u, v)], each link's kind (one name, or one a link) and the class of the
    carriageway it is beside (None, a class, or one a link: 6 a service way)."""
    xy = np.asarray(xy, float); a = np.array([u for u, v in ends]); b = np.array([v for u, v in ends]); L = len(a)
    kinds = [kinds] * L if isinstance(kinds, str) else list(kinds); bes = list(beside) if isinstance(beside, (list, tuple)) else [beside] * L
    d = np.zeros((L, 8), np.uint8); d[:, 0] = [N.K[k] for k in kinds]; d[:, 1] = N.WALK | N.SEALED; d[:, 3] = [0 if c is None else c + 1 for c in bes]
    nx, ny = xy[:, 0].copy(), xy[:, 1].copy(); length = np.hypot(nx[a] - nx[b], ny[a] - ny[b]).astype(np.float32)
    vx = np.column_stack([nx[a], nx[b]]).ravel(); vy = np.column_stack([ny[a], ny[b]]).ravel()
    return N.Net(dict(a=a, b=b, length=length, d=d, nkey=np.arange(len(xy)), nx=nx, ny=ny, id=np.arange(L) + 100, tx=np.zeros(L, int), ty=np.zeros(L, int),
                      idx=np.arange(L), mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]), vs=np.arange(0, 2 * L + 1, 2), vx=vx, vy=vy,
                      ntype=np.zeros(len(xy), np.uint8), version='test', box=None))


class EndsWherePeopleComeOut(unittest.TestCase):
    """The orchestrator's round on joins (9 December 2026): a cell's trip ends joined where people come out, not at the
    nodes nearest its middle. Westfield Parramatta's cell (10,106 jobs) joined a piece of five nodes no walk can leave and
    the end of Aird Street, a lane behind the centre that 36,178 walked a weekday; Melbourne Airport's terminal cell joined
    only its forecourt's cut-off footpaths. A trip end now joins the walking network's main piece where it lies within reach; a cell whose middle
    lies in a large building joins at the building's mapped doors, and where it has none at the nearest nodes that are not
    on a service way's edges alone (a lane, a drive or an alley behind it)."""

    @staticmethod
    def street():
        """A footpath along north 0 from east 0 to 400, a node every 25 m (nodes 0 to 16); a lane (walked on a service way's
        edges) along north 60 from east 100 to 250 (nodes 17 to 23), joined to the footpath by a path down east 100 (17 to 4);
        and a piece of two nodes at north 30, east 170 and 180 (24, 25), joined to each other alone."""
        xy = [(25.0 * i, 0.0) for i in range(17)] + [(100.0 + 25.0 * i, 60.0) for i in range(7)] + [(170.0, 30.0), (180.0, 30.0)]
        ends = [(i, i + 1) for i in range(16)] + [(17 + i, 18 + i) for i in range(6)] + [(17, 4), (24, 25)]
        kinds = ['footpath'] * 16 + ['street'] * 6 + ['path', 'path']; beside = [None] * 16 + [6] * 6 + [None, None]
        return net_of(xy, ends, kinds, beside)

    @staticmethod
    def doors(door_vals, door_xy, poly=((100.0, 10.0), (250.0, 10.0), (250.0, 55.0), (100.0, 55.0))):
        from modellib import doors as Dr
        import shapely
        return Dr.Doors.of([shapely.Polygon(poly)], np.asarray(door_xy, float).reshape(-1, 2), list(door_vals))

    def test_a_trip_end_joins_the_main_piece_alone(self):
        G = A.Graph(self.street(), 'walk', 'metric')
        self.assertTrue(bool(G.main()[:24].all())); self.assertFalse(bool(G.main()[24:].any()))
        p = np.array([[175.0, 32.0]])
        self.assertIn(int(G.attach(p, k=2, reach=150.0)[0][0, 0]), (24, 25))          # the piece no walk can leave is nearest
        nodes, cost = G.attach(p, k=2, reach=150.0, among='main')
        self.assertTrue(bool(G.main()[nodes[0]].all())); self.assertEqual(int(nodes[0, 0]), 20); self.assertAlmostEqual(float(cost[0, 0]), 28.0)   # the lane's, 28 m
        far = G.attach(np.array([[175.0, 32.0]]), k=6, reach=1.0, far=600.0, among='main')    # the main piece beyond reach, within far:
        self.assertEqual((int(far[0][0, 0]), int((far[0][0] >= 0).sum())), (20, 1))           # its nearest node, before any piece of its own
        self.assertAlmostEqual(float(far[1][0, 0]), 28.0)
        own = G.attach(np.array([[175.0, 32.0]]), k=6, reach=1.0, far=20.0, among='main')     # the main piece beyond far too: as before
        self.assertIn(int(own[0][0, 0]), (24, 25))
        # a town the main piece does not reach keeps its own: a piece of four nodes 2 km off
        xy = [(25.0 * i, 0.0) for i in range(17)] + [(2000.0 + 25.0 * i, 0.0) for i in range(4)]
        town = net_of(xy, [(i, i + 1) for i in range(16)] + [(17 + i, 18 + i) for i in range(3)])
        Gt = A.Graph(town, 'walk', 'metric'); self.assertFalse(bool(Gt.main()[17:].any()))
        got = Gt.attach(np.array([[2030.0, 20.0]]), k=6, reach=150.0, among='main')[0][0]
        self.assertEqual(sorted(int(n) for n in got if n >= 0), [17, 18, 19, 20])

    def test_the_main_piece_within_the_far_reach_comes_before_a_piece_of_its_own(self):
        """The orchestrator's word on the joins (9 December 2026): where the main piece lies beyond reach (150 m) and within
        the far reach (600 m), a cell joins its nearest node there before any piece of its own within reach."""
        xy = [(25.0 * i, 0.0) for i in range(17)] + [(100.0, 400.0), (125.0, 400.0)]
        net = net_of(xy, [(i, i + 1) for i in range(16)] + [(17, 18)]); G = A.Graph(net, 'walk', 'metric')
        p = np.array([[110.0, 380.0]])
        self.assertEqual(sorted(int(n) for n in G.attach(p, k=6, reach=150.0, far=600.0)[0][0] if n >= 0), [17, 18])     # without the pool
        nodes, cost = G.attach(p, k=6, reach=150.0, far=600.0, among='main')
        self.assertEqual(int(nodes[0, 0]), 4); self.assertTrue(bool((nodes[0, 1:] < 0).all())); self.assertAlmostEqual(float(cost[0, 0]), float(np.hypot(10.0, 380.0)))
        self.assertEqual(sorted(int(n) for n in G.attach(p, k=6, reach=150.0, far=300.0, among='main')[0][0] if n >= 0), [17, 18])

    def test_a_stop_joins_its_marked_nodes_on_the_main_piece_where_any_lie_within_reach(self):
        """A stop's marked nodes on the main piece where any lie within reach; a stop whose marked nodes all lie off it joins
        the main piece as a cell does, within 60 m, else its nearest node within 600 m (the orchestrator's word, 9 December
        2026: with the main piece alone Showgrounds Station and 95 stops lost their walks, and keeping their marked nodes
        kept them on the platform's stubs)."""
        from modellib import loads as Ld
        from types import SimpleNamespace as NS
        G = A.Graph(self.street(), 'walk', 'metric'); marked = np.array([6, 24, 25])
        p = np.array([[172.0, 28.0], [175.0, 30.0]])
        both = G.attach_marked(p[:1], marked, 40.0, k=4)[0][0]
        self.assertEqual([int(n) for n in both if n >= 0], [24, 25, 6])                             # the island's nearest
        on = G.attach_marked(p[:1], marked, 40.0, k=4, among='main')[0][0]
        self.assertEqual([int(n) for n in on if n >= 0], [6])
        off_n, off_c = G.attach_marked(p, np.array([24, 25]), 40.0, k=4, fallback=dict(k=4, reach=60.0, among='main'), among='main')
        self.assertTrue(bool(G.main()[off_n[off_n >= 0]].all()))                                   # all off: the main piece instead
        self.assertEqual(int(off_n[0, 0]), 7); self.assertAlmostEqual(float(off_c[0, 0]), float(np.hypot(3.0, 28.0)))
        seen = []
        Gf = NS(attach_marked=lambda xy, marked, reach, k, fallback, **kw: seen.append(kw.get('among')) or 'ok')
        for flag in (False, True):
            inp = NS(graph=lambda mode: Gf, net=NS(ntype=np.zeros(3, int)), ends_at_doors=flag, stops=NS(xy=p))
            Ld._stop_attach(inp, NS(cls='bus'), np.arange(len(p))); Ld._stop_attach(inp, NS(cls='rail'), np.arange(len(p)))
        self.assertEqual(seen, [None, None, 'reached', 'reached'])
        from modellib import doors as Dr
        self.assertEqual(Dr.RULE, 'doors-7'); self.assertIn('stops', Dr.describe()); self.assertIn('600', Dr.describe()); self.assertIn('place', Dr.describe())
        self.assertIn('water', Dr.describe())

    @staticmethod
    def shore():
        """The main piece: a footpath along north 0 from east 0 to 400, a node every 25 m (nodes 0 to 16). Off it: an island
        at north 400 holding a wharf (17 to 19); a jetty 34 m off holding a wharf (20, 21); a piece without a wharf at north
        200 (22, 23); a long piece of 25 km at north 5000 (24 to 26); a piece of 24.9 km at north -5000 (27, 28); a piece
        2 km off holding a stop (29, 30); a fragment holding a station's entrance at north 340 (31, 32), 165 m from the island
        and 330 m from the main piece (Garden Island, by Fort Denison)."""
        xy = ([(25.0 * i, 0.0) for i in range(17)] + [(100.0, 400.0), (125.0, 400.0), (150.0, 400.0)] + [(300.0, 34.0), (300.0, 60.0)]
              + [(350.0, 200.0), (375.0, 200.0)] + [(0.0, 5000.0), (12500.0, 5000.0), (25000.0, 5000.0)] + [(0.0, -5000.0), (24900.0, -5000.0)]
              + [(200.0, 2000.0), (225.0, 2000.0)] + [(300.0, 340.0), (325.0, 340.0)])
        ends = [(i, i + 1) for i in range(16)] + [(17, 18), (18, 19), (20, 21), (22, 23), (24, 25), (25, 26), (27, 28), (29, 30), (31, 32)]
        net = net_of(xy, ends); net.ntype[[18, 20]] = 3; net.ntype[29] = 2; net.ntype[31] = 1
        return net

    def test_a_place_apart_is_a_long_piece_or_one_with_a_wharf_beyond_the_near_reach(self):
        """The orchestrator's word on the pieces, 9 December 2026 (R2): a piece off the main one is a place of its own where
        it holds 25 km of walking links or more (the break in both cities' pieces: 18.7 to 32.1 km in Sydney, 20.6 to 392.5
        km in Melbourne), or holds a wharf and lies beyond the near reach (150 m) of the main piece (Cockatoo Island, 305 m
        off); every other is a fragment (Bayview's jetty, 34 m off with a wharf)."""
        self.assertEqual((A.PLACE_M, A.PLACE_NEAR_M), (25000.0, 150.0))
        G = A.Graph(self.shore(), 'walk', 'metric'); pl = G.places()
        self.assertEqual([int(n) for n in np.nonzero(pl)[0]], [17, 18, 19, 24, 25, 26])
        self.assertTrue(bool(G.main()[:17].all())); self.assertFalse(bool(G.main()[17:].any()))
        self.assertEqual(sorted(int(n) for n in G.pool('reached')[0]), list(range(17)))                  # a point on no place: the main piece
        self.assertEqual(sorted(int(n) for n in G.pool('reached', place=int(G.pieces()[18]))[0]), list(range(20)))   # on the island

    def test_a_cell_joins_the_main_piece_or_a_place_apart_and_a_fragments_cell_the_main_piece(self):
        from modellib import doors as Dr
        G = A.Graph(self.shore(), 'walk', 'metric'); D = Dr.Doors.of([], np.zeros((0, 2)), [])
        p = np.array([[120.0, 410.0], [362.0, 210.0], [305.0, 45.0], [12000.0, 5010.0], [210.0, 2010.0]])
        nodes, cost = Dr.join(G, p, D)
        got = [sorted(int(n) for n in r if n >= 0) for r in nodes]
        self.assertEqual(got[0], [17, 18, 19])                                   # the island's cell keeps the island
        self.assertEqual(got[1], [14])                                           # the fragment's: the main piece's nearest within 600 m
        self.assertAlmostEqual(float(cost[1, 0]), float(np.hypot(12.0, 210.0)))
        self.assertTrue(bool(G.main()[got[2]].all()) and len(got[2]) > 0)         # by the jetty: the main piece's nodes alone
        self.assertEqual(got[3], [25])                                           # the long piece's
        self.assertEqual(got[4], [29, 30])                                       # 2 km off: its piece, as before

    def test_a_fragment_nearer_an_island_than_the_mainland_joins_the_mainland(self):
        """The orchestrator's word, 9 December 2026: a cell or a stop joins a place only where its own nearest node lies on
        that place; every other point joins the main piece alone. Garden Island's cells, on a fragment, had been sent by the
        far step to Fort Denison, 469 m across the water, the main piece lying 531 m off."""
        from modellib import loads as Ld, doors as Dr
        from types import SimpleNamespace as NS
        net = self.shore(); G = A.Graph(net, 'walk', 'metric'); D = Dr.Doors.of([], np.zeros((0, 2)), [])
        nodes, cost = Dr.join(G, np.array([[300.0, 330.0]]), D)
        self.assertEqual(sorted(int(n) for n in nodes[0] if n >= 0), [12]); self.assertAlmostEqual(float(cost[0, 0]), 330.0)
        inp = NS(graph=lambda mode: G, net=net, ends_at_doors=True, stops=NS(xy=np.array([[310.0, 335.0]])))
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [0])       # the island's wharf lies within its reach (the bake listing no doors for it)
        self.assertEqual([int(x) for x in n[0] if x >= 0][:1], [12]); self.assertAlmostEqual(float(c[0, 0]), float(np.hypot(10.0, 335.0)))
        self.assertFalse(bool(G.places()[n[0][n[0] >= 0]].any()))

    def test_the_far_step_never_crosses_water(self):
        """The orchestrator's round eleven: a far step whose line lies half or more over the map's water keeps the piece the
        point stood on. Goat Island's cells had been joined 253 to 439 m across the harbour to Balmain East and Blues Point,
        98% of the line over water. Here the fragment at north 340 (31, 32), nearer the mainland than any place, lies across
        water from it: its cell joins as before the rule, its own nearest nodes within reach (the fragment's first, then the
        piece at north 200, 139 m off), and its station keeps its entrance; with the water a third of the line, the far step
        stands."""
        from modellib import loads as Ld, doors as Dr, water as Wt
        from types import SimpleNamespace as NS
        import shapely
        self.assertEqual(Wt.WATER_SHARE, 0.5)
        sea = Wt.Water([shapely.box(200.0, 10.0, 400.0, 320.0)])
        self.assertEqual(np.round(sea.share(np.array([[300.0, 330.0], [0.0, 0.0]]), np.array([[300.0, 0.0], [100.0, 0.0]])), 3).tolist(), [0.939, 0.0])
        pier = Wt.Water([shapely.box(200.0, 10.0, 400.0, 320.0)], piers=[shapely.box(290.0, 0.0, 310.0, 200.0)])     # a pier over it (Station Pier)
        self.assertEqual(np.round(pier.share(np.array([[300.0, 330.0], [250.0, 330.0]]), np.array([[300.0, 0.0], [250.0, 0.0]])), 3).tolist(), [0.364, 0.939])
        D = Dr.Doors.of([], np.zeros((0, 2)), [])
        for water, cell, stop in ((None, [12], 12), (sea, [31, 32, 22], 31), (Wt.Water([shapely.box(200.0, 100.0, 400.0, 210.0)]), [12], 12)):
            net = self.shore(); G = A.Graph(net, 'walk', 'metric'); G.water = water
            nodes, cost = Dr.join(G, np.array([[300.0, 330.0]]), D)
            self.assertEqual([int(n) for n in nodes[0] if n >= 0], cell)
            inp = NS(graph=lambda mode: G, net=net, ends_at_doors=True)
            n, c = Ld.stop_joins(inp, 'rail', np.array([[310.0, 335.0]]))
            self.assertEqual(int(n[0, 0]), stop); self.assertEqual(float(c[0, 0]) == 0.0, stop == 31)
        self.assertIsNone(A.Graph(self.shore(), 'walk', 'metric').water)

    def test_the_last_step_never_crosses_water_and_a_point_it_refuses_joins_nothing(self):
        """Round twelve: a point the far step refuses, with no piece within 150 m, fell to the last step, the nearest node of
        any piece within 600 m, and crossed the same water (915 of Sydney's cells, the heaviest 181 m, 73% of it over water).
        The last step is held to the same share; a point it refuses joins nothing, and its trips are counted lost apart
        (`unjoined`). Here a point at north 500 lies 160 m above the fragment at north 340 and 500 m above the main piece: dry,
        it joins the main piece; with the sea below the fragment, the fragment; with water between it and the fragment too,
        nothing. The nearest node alone is tried at each step."""
        from modellib import doors as Dr, water as Wt
        import shapely
        D = Dr.Doors.of([], np.zeros((0, 2)), [])
        sea = shapely.box(200.0, 10.0, 400.0, 320.0); bay = shapely.box(280.0, 350.0, 400.0, 480.0)
        p = np.array([[300.0, 500.0]])
        for water, want in ((None, 12), (Wt.Water([sea]), 31), (Wt.Water([sea, bay]), -1)):
            G = A.Graph(self.shore(), 'walk', 'metric'); G.water = water
            nodes, cost = Dr.join(G, p, D)
            self.assertEqual(int(nodes[0, 0]), want); self.assertEqual(bool(np.isinf(cost[0, 0])), want < 0)
            n2, _ = G.attach(p, among='reached'); self.assertEqual(int(n2[0, 0]), want)
        self.assertIn('else of any piece', Dr.describe()); self.assertEqual(Dr.RULE, 'doors-7')
        # its trips: counted lost apart, and laid nowhere
        G = A.Graph(self.shore(), 'walk', 'metric'); G.water = Wt.Water([sea, bay])
        O_xy = np.array([[300.0, 500.0], [100.0, 10.0]]); O = np.array([[40.0], [60.0]]); D_xy = np.array([[200.0, 0.0]]); Dw = np.ones((1, 1))
        L, st = A.run(G, O_xy, G.attach(O_xy, k=1, among='reached'), O, D_xy, G.attach(D_xy, k=1, among='reached'), Dw, [dict(o=0, d=0, beta=1.0, reach=3000)], procs=1)
        self.assertAlmostEqual(float(st['unjoined'][0]), 40.0); self.assertAlmostEqual(float(st['trips'][0]), 60.0, places=3); self.assertAlmostEqual(float(st['lost'][0]), 0.0)

    def test_the_walks_about_a_centre_count_an_origin_that_joins_nothing_as_unjoined(self):
        """The orchestrator's item 5 on round twelve (10 December 2026): the balance sends an origin that joins nothing no
        walks, and it was counted among those "with nothing in reach" (Melbourne 1,089 a draw, Sydney 642), so the report's
        `unjoined` read none for the walks about a centre. Its walks are counted under `unjoined`, each part its share, as
        every other component's are; an origin that joins the network and reaches no destination stays in reach's count.
        Here, on the shore, a point above the bay joins nothing (40), a point on the main piece reaches both destinations
        (60), and a point on the long piece apart reaches neither (25)."""
        from types import SimpleNamespace as NS
        from modellib import water as Wt, loads as Ld
        import shapely
        G = A.Graph(self.shore(), 'walk', 'metric'); G.water = Wt.Water([shapely.box(200.0, 10.0, 400.0, 320.0), shapely.box(280.0, 350.0, 400.0, 480.0)])
        O_xy = np.array([[300.0, 500.0], [100.0, 10.0], [12500.0, 5010.0]]); O = np.array([[40.0], [60.0], [25.0]])
        D_xy = np.array([[200.0, 0.0], [50.0, 0.0]]); D = np.ones((2, 1))
        oa, da = G.attach(O_xy, k=1, among='reached'), G.attach(D_xy, k=1, among='reached')
        self.assertEqual((oa[0][:, 0] < 0).tolist(), [True, False, False])
        cols = [dict(o=0, d=0, beta=1.0, reach=3000)]
        kw = dict(block=1500, batch=16, procs=1, pairs=None, arrivals=False, indoor=None, per_origin=False, seed=3, group='walk.centre')
        _, _, how = Ld.balance(G, O_xy, oa, O, D_xy, da, D, cols, 1500, 1, seed=3, group='walk.centre', draw=0)
        self.assertEqual((how['unjoined'], how['unreached']), (40.0, 25.0))
        _, st, sent, whole, rec = Ld.lay_balanced(NS(), G, O_xy, oa, O, D_xy, da, D, cols, 2, None, 'walk.centre', kw)
        self.assertAlmostEqual(float(st['unjoined'][0]), 40.0)
        self.assertEqual((rec['unjoined'], rec['unreached']), (40.0, 25.0))
        self.assertEqual((float(sent[0, 0]), float(sent[2, 0])), (0.0, 0.0))        # sent nothing, as before
        w = np.array([0.25, 0.5, 0.5])                                                # two parts: each its share
        parts = [Ld.lay_balanced(NS(), G, O_xy, oa, O, D_xy, da, D, cols, 2, s, 'walk.centre', kw)[1]['unjoined'][0] for s in (w, 1 - w)]
        self.assertEqual([round(float(p), 6) for p in parts], [10.0, 30.0])

    def test_the_maps_water_is_the_bakes(self):
        """The water a far step may not cross is the map's, as the bake draws it: the sea (Overture's water of subtype ocean)
        and OpenStreetMap's water of more than 250 m2 that is not a wastewater basin, less the piers drawn over it (more than
        30 m2, not floating: Station Pier's cells lie 385 m along it from the shore, all of it over the sea); and the Graph
        of a walk is given it only with the joins rule on."""
        from modellib import water as Wt, loads as Ld
        import shapely
        self.assertEqual((Wt.INLAND_M2, Wt.NOT_WATER, Wt.OCEAN, Wt.PIER_M2), (250.0, ('wastewater',), 'ocean', 30.0))
        piers = [(shapely.box(0, 0, 10, 10), 'pier', ''), (shapely.box(0, 0, 10, 10), 'pier', 'yes'), (shapely.box(0, 0, 5, 5), 'pier', ''),
                 (shapely.box(0, 0, 9, 9), 'breakwater', 'no')]
        self.assertEqual([round(float(g.area)) for g in Wt.drawn_piers(piers)], [100, 81])
        rows = [(shapely.box(0, 0, 20, 20), 'river', 'a', '', ''), (shapely.box(0, 0, 10, 10), 'pond', 'b', '', ''),
                (shapely.box(0, 0, 30, 30), 'wastewater', 'c', '', ''), (shapely.box(50, 0, 70, 20), '', 'd', '', '')]
        self.assertEqual([round(float(g.area)) for g in Wt.inland(rows)], [400, 400])
        self.assertIn('water', Ld.Inputs.joins_rule.__doc__)
        # round twelve's four mutants: water where two polygons overlap counts once; a line exactly half over water is
        # refused; the walking graph is given the water with the joins rule on, and not without; the water is in the joins' key
        two = Wt.Water([shapely.box(0.0, -5.0, 60.0, 5.0), shapely.box(40.0, -5.0, 100.0, 5.0)])
        self.assertAlmostEqual(float(two.share(np.array([[-100.0, 0.0]]), np.array([[100.0, 0.0]]))[0]), 0.5)
        half = Wt.Water([shapely.box(50.0, -5.0, 150.0, 5.0)])
        self.assertEqual(half.wet(np.array([[0.0, 0.0], [0.0, 0.0]]), np.array([[100.0, 0.0], [99.0, 0.0]])).tolist(), [True, False])
        from types import SimpleNamespace as NS
        from modellib import doors as Dr
        net = grid_net()
        for doors_on, mode, has in ((True, 'walk', True), (False, 'walk', False)):
            fake = NS(graphs={}, net=net, ends_at_doors=doors_on, water=lambda: half)
            self.assertIs(Ld.Inputs.graph(fake, mode).water, half if has else None)
        rule = lambda wk: Ld.Inputs.joins_rule(NS(doors=lambda: NS(key=lambda: 'D'), water=lambda: NS(key=lambda: wk)))
        self.assertNotEqual(rule('W1'), rule('W2')); self.assertEqual(rule('W1'), f'{Dr.RULE} D W1')

    def test_a_stop_off_the_main_piece_and_the_places_joins_as_a_cell_does(self):
        """A stop on a place keeps its marked nodes there (Cockatoo Island Wharf); a stop whose marked nodes lie on a
        fragment joins the pool as a cell does, within 60 m, else its nearest node within 600 m (Showgrounds Station); where
        the pool lies further, its marked nodes as before."""
        from modellib import loads as Ld
        from types import SimpleNamespace as NS
        net = self.shore(); G = A.Graph(net, 'walk', 'metric'); inp = NS(graph=lambda mode: G, net=net, ends_at_doors=True)
        n, c = Ld.stop_joins(inp, 'rail', np.array([[125.0, 405.0], [300.0, 40.0]]))
        self.assertEqual([int(x) for x in n[0] if x >= 0], [18]); self.assertEqual(float(c[0, 0]), 0.0)      # the island's wharf
        self.assertTrue(bool(G.main()[n[1][n[1] >= 0]].all())); self.assertEqual(int(n[1, 0]), 12)          # the jetty's: ashore
        self.assertAlmostEqual(float(c[1, 0]), 40.0)
        n, c = Ld.stop_joins(inp, 'bus', np.array([[200.0, 2005.0]]))
        self.assertEqual(int(n[0, 0]), 29); self.assertEqual(float(c[0, 0]), 0.0)                           # 2 km off: as before
        n, c = Ld.stop_joins(NS(**{**vars(inp), 'ends_at_doors': False}), 'rail', np.array([[300.0, 40.0]]))
        self.assertEqual(int(n[0, 0]), 20)                                                                  # without the rule

    def test_a_large_buildings_ends_come_out_at_its_doors(self):
        from modellib import doors as Dr
        G = A.Graph(self.street(), 'walk', 'metric'); p = np.array([[175.0, 50.0]])
        D = self.doors(['main', 'emergency'], [(175.0, 10.0), (175.0, 55.0)])
        nodes, cost = Dr.join(G, p, D, k=6, reach=150.0, far=600.0)
        self.assertEqual(int(nodes[0, 0]), 7); self.assertAlmostEqual(float(cost[0, 0]), 40.0 + 10.0)        # through the door to the footpath
        self.assertTrue(bool((nodes[0, 1:] < 0).all()))                                                     # the emergency door is not one
        near = G.attach(p, k=6, reach=150.0, among='main')[0][0]
        self.assertTrue(any(17 <= n <= 23 for n in near))                                                    # the lane behind was nearest

    def test_a_door_joins_only_within_thirty_metres(self):
        """The review of round ten (J3): a door joins the main piece at its nearest node within DOOR_REACH_M (30 m); a door
        210 m from any node is no usable door, and the cell joins the building's front."""
        from modellib import doors as Dr
        self.assertEqual(Dr.DOOR_REACH_M, 30.0)
        G = A.Graph(self.street(), 'walk', 'metric')
        D = self.doors(['main'], [(175.0, -210.0)], poly=((100.0, -210.0), (250.0, -210.0), (250.0, -10.0), (100.0, -10.0)))
        nodes, cost = Dr.join(G, np.array([[175.0, -110.0]]), D, k=6, reach=150.0, far=600.0)
        self.assertEqual(int(nodes[0, 0]), 7); self.assertAlmostEqual(float(cost[0, 0]), 110.0)          # the front's nearest, not 100 + 210 by the door
        self.assertEqual(int((nodes[0] >= 0).sum()), 6)

    def test_the_doors_key_names_the_rule(self):
        """The review of round ten (J18): the doors' key, in every cache key and the report, changes with the rule's name."""
        from modellib import doors as Dr
        D = self.doors(['main'], [(175.0, 10.0)]); k1 = D.key(); was = Dr.RULE
        try:
            Dr.RULE = was + '-other'; k2 = D.key()
        finally: Dr.RULE = was
        self.assertNotEqual(k1, k2); self.assertEqual(D.key(), k1)

    def test_a_car_parks_entrance_and_entrance_no_are_not_doors(self):
        """The orchestrator's round eleven: amenity=parking_entrance and entrance=no are not where people come out (a car
        park's ramp in Melbourne had taken a cell of weight 2,043)."""
        from modellib import doors as Dr
        import shapely
        self.assertEqual(Dr.NOT_DOORS, ('emergency', 'service', 'garage', 'parking', 'no')); self.assertEqual(Dr.NOT_AMENITIES, ('parking_entrance',))
        poly = [shapely.Polygon(((100.0, 10.0), (250.0, 10.0), (250.0, 55.0), (100.0, 55.0)))]
        D = Dr.Doors.of(poly, [(150.0, 10.0), (175.0, 10.0), (200.0, 10.0)], ['yes', 'no', 'main'], ['parking_entrance', None, None])
        self.assertEqual(D.xy.tolist(), [[200.0, 10.0]])
        self.assertEqual(len(Dr.Doors.of(poly, [(150.0, 10.0)], ['yes']).xy), 1)                  # without amenities: as before

    def test_a_door_beyond_the_near_reach_is_no_door_for_the_cell(self):
        """The orchestrator's round eleven: where a cell's nearest usable door lies beyond the near reach (150 m), the
        building's doors are plainly incomplete for it, and the cell joins as a building with no usable door does (The Glen:
        a weight of 6,517 to one door 380 m off)."""
        from modellib import doors as Dr
        G = A.Graph(self.street(), 'walk', 'metric')
        D = self.doors(['main'], [(10.0, 10.0)], poly=((0.0, 10.0), (400.0, 10.0), (400.0, 55.0), (0.0, 55.0)))
        p = np.array([[40.0, 30.0], [155.0, 30.0], [390.0, 30.0]])
        nodes, cost = Dr.join(G, p, D, k=6, reach=150.0, far=600.0)
        self.assertEqual([int(nodes[0, 0]), int(nodes[1, 0])], [0, 0])                                     # the door, 36 m and 146 m off
        self.assertAlmostEqual(float(cost[1, 0]), float(np.hypot(145.0, 20.0) + np.hypot(10.0, 10.0)))
        self.assertEqual(int(nodes[2, 0]), 16); self.assertAlmostEqual(float(cost[2, 0]), float(np.hypot(10.0, 30.0)))   # 380 m off: the front
        self.assertTrue(bool(((nodes[2] >= 0) & (nodes[2] <= 16) | (nodes[2] < 0)).all()))
        self.assertIn('150', Dr.describe()); self.assertEqual(Dr.RULE, 'doors-7')
        # the nearest usable door decides, not the farthest: a second door 261 m off leaves the cell at the first, 36 m off
        # (round twelve: a mutant passed)
        D2 = self.doors(['main', 'main'], [(10.0, 10.0), (300.0, 10.0)], poly=((0.0, 10.0), (400.0, 10.0), (400.0, 55.0), (0.0, 55.0)))
        n2, c2 = Dr.join(G, p[:1], D2, k=6, reach=150.0, far=600.0)
        self.assertEqual(int(n2[0, 0]), 0); self.assertAlmostEqual(float(c2[0, 0]), float(np.hypot(30.0, 20.0) + np.hypot(10.0, 10.0)))

    def test_without_doors_the_nodes_off_its_lanes_stand_in(self):
        from modellib import doors as Dr
        G = A.Graph(self.street(), 'walk', 'metric'); p = np.array([[175.0, 50.0]])
        for D in (self.doors(['emergency'], [(175.0, 55.0)]), self.doors([], np.zeros((0, 2)))):
            nodes, cost = Dr.join(G, p, D, k=3, reach=150.0, far=600.0)
            self.assertTrue(bool(((nodes[0] >= 0) & (nodes[0] <= 16)).all()), nodes)                      # the footpath's, none of the lane's
            self.assertAlmostEqual(float(cost[0, 0]), 50.0)
        # a building with no node but its lane's within reach: the lane's
        lane_only = net_of([(0.0, 0.0), (100.0, 0.0)], [(0, 1)], 'street', 6); G2 = A.Graph(lane_only, 'walk', 'metric')
        D2 = self.doors([], np.zeros((0, 2)), poly=((-50.0, 10.0), (150.0, 10.0), (150.0, 60.0), (-50.0, 60.0)))
        self.assertEqual(int(Dr.join(G2, np.array([[40.0, 30.0]]), D2, k=2, reach=150.0, far=600.0)[0][0, 0]), 0)

    def test_outside_a_large_building_a_point_joins_as_before(self):
        from modellib import doors as Dr
        G = A.Graph(self.street(), 'walk', 'metric'); D = self.doors(['main'], [(175.0, 10.0)])
        p = np.array([[330.0, 40.0], [175.0, 50.0]])
        small = self.doors(['main'], [(175.0, 10.0)], poly=((160.0, 40.0), (190.0, 40.0), (190.0, 55.0), (160.0, 55.0)))   # 450 m2: not large
        for got, want in ((Dr.join(G, p[:1], D, k=6, reach=150.0, far=600.0), G.attach(p[:1], k=6, reach=150.0, far=600.0, among='main')),
                          (Dr.join(G, p[1:], small, k=6, reach=150.0, far=600.0), G.attach(p[1:], k=6, reach=150.0, far=600.0, among='main'))):
            self.assertTrue(np.array_equal(got[0], want[0])); self.assertTrue(np.array_equal(got[1], want[1]))

    def test_the_doors_are_read_from_the_extract(self):
        """Buildings of BUILDING_M2 or more and the entrances on their outlines; an emergency exit, a car park's entrance,
        an entrance=no, a door on a small building and an entrance metres off the outline are not a large building's doors."""
        from modellib import doors as Dr
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        k = 1e-4                                                     # degrees: about 11 m here, in a frame of 100,000 m a degree
        big = [(1, 0, 0), (2, 6 * k, 0), (3, 6 * k, 6 * k), (4, 0, 6 * k)]
        small = [(11, 10 * k, 0), (12, 11 * k, 0), (13, 11 * k, 1 * k), (14, 10 * k, 1 * k)]
        lines = [f'n{i} v1 x{x:.7f} y{y:.7f}' for i, x, y in big + small]
        lines += [f'n21 v1 Tentrance=main x{3 * k:.7f} y0.0000000', f'n22 v1 Tentrance=emergency x{6 * k:.7f} y{3 * k:.7f}',
                  f'n23 v1 Tentrance=yes x{3 * k:.7f} y{-1 * k:.7f}', f'n24 v1 Tentrance=main x{10.5 * k:.7f} y0.0000000',
                  f'n25 v1 Tentrance=yes,amenity=parking_entrance x{5 * k:.7f} y0.0000000', f'n26 v1 Tentrance=no x0.0000000 y{3 * k:.7f}']
        lines += ['w1 v1 Tbuilding=retail,name=Big Nn1,n21,n2,n22,n3,n4,n1', 'w2 v1 Tbuilding=yes Nn11,n24,n12,n13,n14,n11']
        src = os.path.join(d, 'x.opl')
        with open(src, 'w') as f: f.write('\n'.join(sorted(lines, key=lambda s: ({'n': 0, 'w': 1}[s[0]], int(s[1:].split()[0])))) + '\n')
        fwd = lambda lon, lat: (np.asarray(lon) * 1e5, np.asarray(lat) * 1e5)
        D = Dr.read_extract(src, fwd)
        self.assertEqual(len(D.buildings), 1); self.assertAlmostEqual(float(D.buildings[0].area), 3600.0, delta=1.0)
        self.assertEqual(D.xy.round(1).tolist(), [[30.0, 0.0]])

    def test_only_walking_joins_at_doors_and_its_record_says_so(self):
        from modellib import loads as Ld
        from types import SimpleNamespace as NS
        net = self.street(); net.d[:, 1] |= N.RIDE
        inp = NS(doors=lambda: self.doors(['main'], [(175.0, 10.0)]), seed=1, k=None, joins_rule=lambda: 'doors-test', ends_at_doors=True)
        p = np.array([[175.0, 50.0]])
        Gw, Gr = A.Graph(net, 'walk', 'metric'), A.Graph(net, 'ride')
        self.assertEqual(int(Ld.join_ends(inp, Gw, p, 100)[0][0, 0]), 7)
        r = Ld.join_ends(inp, Gr, p, 100); want = Gr.attach(p, **Ld.ATTACH[100])
        self.assertTrue(np.array_equal(r[0], want[0]) and np.array_equal(r[1], want[1]))
        self.assertEqual(Ld.draws(inp, NS(key='walk.errands', mode='walk'))['ends'], 'doors-test')
        self.assertNotIn('ends', Ld.draws(inp, NS(key='ride.errands', mode='ride')))

    def test_the_rule_waits_behind_its_switch(self):
        """The orchestrator's round on the review of round eight (9 December 2026): four mends come before the joins, and
        one bake carries them; the joins round comes after it. So the rule is off unless `--ends-at-doors` asks for it:
        off, a walk's ends join as before, the stops' fall-back too, and the caches' keys and the report are as before."""
        import importlib, inspect
        from modellib import loads as Ld, params as Pm
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        net = self.street(); Gw = A.Graph(net, 'walk', 'metric'); p = np.array([[175.0, 50.0]])
        off = NS(doors=lambda: self.doors(['main'], [(175.0, 10.0)]), seed=1, k=None, joins_rule=lambda: 'doors-test', ends_at_doors=False)
        r = Ld.join_ends(off, Gw, p, 100); want = Gw.attach(p, **Ld.ATTACH[100])
        self.assertTrue(np.array_equal(r[0], want[0]) and np.array_equal(r[1], want[1]))
        self.assertNotIn('ends', Ld.draws(off, NS(key='walk.errands', mode='walk')))
        self.assertNotIn('ends', Ld.draws(NS(seed=1, k=None), NS(key='walk.errands', mode='walk')))      # inputs that know nothing of it
        on = NS(**{**vars(off), 'ends_at_doors': True})
        self.assertEqual(int(Ld.join_ends(on, Gw, p, 100)[0][0, 0]), 7)
        self.assertFalse(Ld.Inputs.ends_at_doors)
        self.assertIs(inspect.signature(Ld.Inputs.__init__).parameters['ends_at_doors'].default, False)
        self.assertIs(inspect.signature(M.run).parameters['ends_at_doors'].default, True)       # round sixteen, item 3: every bake runs with it
        self.assertIn('--ends-at-doors', inspect.getsource(M.main))
        self.assertNotIn('walkEndsAtDoors', Pm.choices()); self.assertIn('walkEndsAtDoors', Pm.choices(ends_at_doors=True))
        self.assertIn('ends_at_doors', inspect.signature(Pm.record).parameters)
        # the stops' fall-back joins the main piece only with the rule on
        seen = []
        G = NS(attach_marked=lambda xy, marked, reach, k, fallback, **kw: seen.append(fallback) or 'ok')
        for flag in (False, True):
            inp = NS(graph=lambda mode: G, net=NS(ntype=np.zeros(3, int)), ends_at_doors=flag, stops=NS(xy=p))
            Ld._stop_attach(inp, NS(cls='bus'), np.arange(len(p))); Ld._stop_attach(inp, NS(cls='rail'), np.arange(len(p)))
        self.assertEqual([f.get('among') for f in seen], [None, None, 'reached', 'reached'])

    def test_the_rule_is_recorded_beside_the_models_other_choices(self):
        from modellib import params as Pm, doors as Dr
        c = Pm.choices(ends_at_doors=True)['walkEndsAtDoors']
        self.assertEqual(c['fallback'], [Dr.BUILDING_M2, Dr.DOOR_ON_M, Dr.DOOR_REACH_M]); self.assertIn('BUILDING_M2', c['src']); self.assertEqual(c['standing'], 'assumed')
        for w in ('no', 'nobody', 'nothing', 'none', 'own'): self.assertNotRegex(c['why'], rf'\b{w}\b')
        self.assertLessEqual(c['why'].count('assum'), 1)
        # the places apart beside it (the orchestrator's word on the pieces, 9 December 2026: R2)
        self.assertNotIn('walkPlacesApart', Pm.choices())
        c = Pm.choices(ends_at_doors=True)['walkPlacesApart']
        self.assertEqual(c['fallback'], [A.PLACE_M, A.PLACE_NEAR_M]); self.assertIn('PLACE_M', c['src']); self.assertEqual(c['standing'], 'assumed')
        for w in ('no', 'nobody', 'nothing', 'none', 'own'): self.assertNotRegex(c['why'], rf'\b{w}\b')
        self.assertLessEqual(c['why'].count('assum'), 1); self.assertIn('wharf', c['why']); self.assertIn('Cockatoo', c['why'])
        # round eleven: the doors left out and the near reach, and the far step that never crosses water
        from modellib import water as Wt
        why = Pm.choices(ends_at_doors=True)['walkEndsAtDoors']['why']
        self.assertIn('150 m', why); self.assertIn('car park', why); self.assertIn('not an entrance', why); self.assertIn('water', why)
        self.assertNotIn('walkFarStepWater', Pm.choices())
        c = Pm.choices(ends_at_doors=True)['walkFarStepWater']
        self.assertEqual(c['fallback'], Wt.WATER_SHARE); self.assertIn('WATER_SHARE', c['src']); self.assertEqual(c['standing'], 'assumed')
        for w in ('no', 'nobody', 'nothing', 'none', 'own'): self.assertNotRegex(c['why'], rf'\b{w}\b')
        self.assertLessEqual(c['why'].count('assum'), 1); self.assertIn('Goat Island', c['why']); self.assertIn('pier', c['why'])


class CountSections(unittest.TestCase):
    """The orchestrator's round eleven (9 December 2026), on the reader's look at 41 counts blind: a City of Melbourne count
    line is set against the links that cross the source's own line; a City of Sydney survey of one named side takes the
    footway on that side within 8 m, anchored on the link there running most nearly along the street; and a count the rules
    still get wrong is set against its kept sections (count-sections.json)."""
    G = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat)), 'inv': staticmethod(lambda x, n: (x, n))})()

    @staticmethod
    def net(xy, ends, kinds, mapped=2, flags=None):
        n = net_of(xy, ends, kinds)
        n.d[:, 2] = (n.d[:, 2] & ~np.uint8(3)) | np.array([mapped] * len(ends) if isinstance(mapped, int) else mapped, np.uint8)
        for i, f in (flags or {}).items(): n.d[i, 1] |= f
        return n

    def ladder(self, flags=None):
        """Rungs from east -20 to 20 at north -2.4 (a mapped path), -2 (a connector the bake laid: a path, mapped 0), 0,
        1.5 (in two pieces meeting at east 0), 2.4 and 2.6 (footpaths), joined at their ends into one ring."""
        Y = [-2.4, -2.0, 0.0, 1.5, 2.4, 2.6]; xy = [(-20.0, y) for y in Y] + [(20.0, y) for y in Y] + [(0.0, 1.5)]
        W, E, M = (lambda k: k), (lambda k: 6 + k), 12
        ends = [(W(0), E(0)), (W(1), E(1)), (W(2), E(2)), (W(3), M), (M, E(3)), (W(4), E(4)), (W(5), E(5))]
        ends += [(W(k), W(k + 1)) for k in range(5)] + [(E(k), E(k + 1)) for k in range(5)]
        kinds = ['path', 'path', 'footpath', 'footpath', 'footpath', 'footpath', 'footpath'] + ['footpath'] * 10
        mapped = [2, 0] + [2] * 15
        return self.net(xy, ends, kinds, mapped, flags)

    def site(self, sid, line=None, on='path', x=0.0, y=0.2, name='X, path', src='com-transport-activity-counts', sections=None):
        from modellib import counts as Cn
        s = Cn.Site.__new__(Cn.Site)
        s.__dict__.update(id=sid, src=src, mode='walk', name=name, lon=x, lat=y, on=on, period=None, days=[300, 60, 60], links=[], dist=np.inf,
                          way=None, dirs=None, line=line, sections=sections, wd=np.full(24, 100.0), daily=None)
        return s

    def test_a_count_line_takes_the_links_crossing_its_own_line(self):
        """A 2 m line across the rungs, stretched 1.5 m at each end: the mapped path at -2.4 and the footpaths at 0 and 2.4
        (the last only for the stretch), one piece of the line broken on it, and not the connector the bake laid nor the
        footpath beyond the stretch. The nearest link of the kind, as before, took the footpath at 0 alone."""
        from modellib import counts as Cn
        net = self.ladder()
        self.assertEqual((Cn.LINE_STRETCH_M, round(Cn.CROSS_SIN, 6)), (1.5, round(np.sin(np.radians(45)), 6)))
        s = self.site('com-transport-activity-counts:1:walk', line=[[0.0, -1.0], [0.0, 1.0]])
        Cn.match(net, [s], self.G, graphs=None)
        self.assertEqual(sorted(int(net.id[i]) for i, _ in s.links), [100, 102, 103, 105])
        self.assertEqual(s.way, 'the links that cross its own line, as the source draws it'); self.assertIsNone(F.kept_out(s))
        np.testing.assert_allclose(Cn.stretched([[0, -1], [0, 1]]), [[0, -2.5], [0, 2.5]])
        # a line that crosses nothing it may count is kept out, why named: under 45 degrees; of another kind (where the
        # record's kind is asked for); far off
        shallow = self.site('com-transport-activity-counts:2:walk', line=[[-5.0, -0.3], [5.0, 0.3]], x=0.0, y=0.0)
        kind = self.site('com-transport-activity-counts:3:walk', line=[[0.0, -1.0], [0.0, 1.0]], on='crossing', name='X, crossing')
        far = self.site('com-transport-activity-counts:4:walk', line=[[0.0, 50.0], [0.0, 52.0]], y=51.0)
        Cn.match(net, [shallow, far], self.G, graphs=None); Cn.match(net, [kind], self.G, graphs=None, lines={'kinds': 'record'})
        for s in (shallow, kind, far): self.assertEqual((s.links, F.kept_out(s)), ([], Cn.LINE_WHY))
        self.assertEqual(shallow.none, 'only links meeting it under 45 degrees cross its line')
        self.assertTrue(kind.none.startswith("only links of another kind than its record's (crossing)"), kind.none)
        self.assertEqual(far.none, 'no walking link crosses its line; the nearest lies 45.9 m from it')
        self.assertEqual([u['why'] for u in Cn.unmatched([shallow, kind, far])], [shallow.none, kind.none, far.none])

    def test_the_count_lines_take_any_walking_kind_and_the_variants_are_held_behind_switches(self):
        """Round twelve: a count line takes the walking links of any kind that cross its line (the orchestrator's choice of 10
        December 2026, on the blind reader's verdicts on 35 count lines: four of the 17 carried that are named a path are
        crossings, and of any kind 9 of the 17 are right where the record's kind had 3, none of the 18 uncarried given a
        link). The record's kind and a 3 m stretch are held behind switches: a line on a crossing that crosses only footpaths
        takes them by the rule and none by its record's kind; a line stretched 3 m reaches the footpath at 2.6 that 1.5 m
        does not. A tunnel and the bake's connectors stay out under either. A variant writes nothing."""
        from modellib import counts as Cn
        import model as Mdl
        net = self.ladder(flags={0: N.TUNNEL})                                  # the mapped path at -2.4 a tunnel
        self.assertEqual(Cn.line_rule(), {'kinds': 'any', 'stretch': 1.5}); self.assertEqual(Cn.LINE_KINDS, ('record', 'any'))
        def took(on, lines=None, line=((0.0, -1.0), (0.0, 1.0))):
            s = self.site('com-transport-activity-counts:1:walk', line=[list(q) for q in line], on=on, name='X, ' + on)
            Cn.match(net, [s], self.G, graphs=None, lines=lines); return sorted(int(net.id[i]) for i, _ in s.links), s
        links, s = took('crossing')
        self.assertEqual(links, [102, 103, 105]); self.assertEqual(s.way, 'the links that cross its own line, as the source draws it')
        links, s = took('crossing', {'kinds': 'record'})
        self.assertEqual(links, []); self.assertIn("; links of its record's kind", s.way)
        self.assertEqual(took('path', {'kinds': 'record'})[0], [102, 103, 105])
        links, s = took('path', {'stretch': 3.0})
        self.assertEqual(links, [102, 103, 105, 106]); self.assertIn('stretched 3 m', s.way)
        self.assertEqual(took('crossing', {'kinds': 'record', 'stretch': 3.0})[0], [])
        for bad in ({'kinds': 'all'}, {'stretch': -1.0}, {'reach': 3.0}):
            with self.assertRaises(ValueError): Cn.line_rule(bad)
        for kw in ({'parameters': True}, {'stage': 'write'}, {'stage': 'all'}):
            with self.assertRaises(SystemExit): Mdl.run('melbourne', count_lines={'stretch': 3.0}, **kw)
            with self.assertRaises(SystemExit): Mdl.run('melbourne', count_lines={'kinds': 'record'}, **kw)

    def test_count_lines_are_read_for_walking_count_lines(self):
        from modellib import counts as Cn
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement', 'x'))
        site = lambda sid, mode: {'id': sid, 'mode': mode, 'name': 'X, path', 'src': 0, 'lat': 0.0, 'lon': 0.0}
        json.dump({'sources': [{'id': 'com-transport-activity-counts'}], 'sites': [site('com-transport-activity-counts:7:walk', 'walk'), site('com-transport-activity-counts:7:ride', 'ride'),
                   site('com-transport-activity-counts:8:walk', 'walk')]}, open(os.path.join(tmp, 'shared', 'movement', 'x', 'counts.json'), 'w'))
        json.dump({'source': {'id': 'com-transport-activity-counts'}, 'lines': {'7': [[1.0, 2.0], [3.0, 4.0]]}}, open(os.path.join(tmp, 'shared', 'movement', 'x', 'count-lines.json'), 'w'))
        sites, _ = Cn.load('x', tmp)
        self.assertEqual([s.line for s in sites], [[[1.0, 2.0], [3.0, 4.0]], None, None])
        # the city's file holds every walking count line counts.json has, from an open source
        L = json.load(open(os.path.join(ROOT, 'shared', 'movement', 'melbourne', 'count-lines.json')))
        C = json.load(open(os.path.join(ROOT, 'shared', 'movement', 'melbourne', 'counts.json')))
        want = {s['id'].split(':')[1] for s in C['sites'] if s['id'].startswith('com-transport-activity-counts:') and s['mode'] == 'walk'}
        self.assertEqual(set(L['lines']), want); self.assertEqual(L['source']['licence'], 'CC BY 4.0')
        self.assertTrue(all(len(v) >= 2 and all(len(q) == 2 for q in v) for v in L['lines'].values()))

    def test_a_named_side_anchors_on_the_link_most_nearly_along_its_street(self):
        """St James Road, North side: the kerbside path lies 33 degrees off the street as mapped, so no link on the north
        side ran along it, and the survey took the nearest link along the street, a scrap on an island across it. On a
        named side the link within 8 m on that side running most nearly along the street anchors it, steps nearer the point
        and paths leaving the street aside; where that side has no walking link within 8 m the survey has none. A crossing
        never anchors it, though it runs along the street 2 m off (C1 to C2): a survey takes no crossing as its link at all,
        so the rule's exclusion of crossings guards a case that cannot arise. A footway on that side parallel to the
        anchor 9.2 m off (A2 to B2) lies beyond its 8 m, where a whole street's reach is 25 m (round twelve: two mutants
        passed)."""
        from modellib import counts as Cn, ways as Wy
        P = {'A': (-6.0, -0.9), 'B': (6.0, 6.9), 'S1': (-10.0, -9.0), 'S2': (10.0, -9.0), 'T1': (0.3, 4.2), 'T2': (0.3, 14.0), 'C': (-3.0, 12.0),
             'F1': (-30.0, -20.0), 'F2': (30.0, -20.0), 'F3': (30.0, 30.0), 'F4': (-30.0, 30.0),
             'A2': (-6.0, 11.1), 'B2': (6.0, 18.9), 'C1': (-3.0, 6.0), 'C2': (3.0, 6.0), 'V': (3.0, 20.0)}
        names = list(P); xy = [P[k] for k in names]; ix = names.index
        self.assertNotIn('crossing', Cn.WALK_ON[None])
        E = [('A', 'B', 'shared'), ('S1', 'S2', 'footpath'), ('T1', 'T2', 'steps'), ('T1', 'C', 'footpath'), ('C', 'F4', 'footpath'), ('T2', 'F4', 'footpath'),
             ('A', 'F1', 'footpath'), ('B', 'F3', 'footpath'), ('S1', 'F1', 'footpath'), ('S2', 'F2', 'footpath'),
             ('F1', 'F2', 'footpath'), ('F2', 'F3', 'footpath'), ('F3', 'F4', 'footpath'), ('F4', 'F1', 'footpath'),
             ('A2', 'B2', 'footpath'), ('A2', 'F4', 'footpath'), ('B2', 'F3', 'footpath'),
             ('C1', 'C2', 'crossing'), ('C1', 'C', 'footpath'), ('C2', 'V', 'footpath'), ('V', 'F3', 'footpath')]
        net = self.net(xy, [(ix(a), ix(b)) for a, b, _ in E], [k for *_, k in E])
        streets = Wy.Streets(['Main Street', 'West Street', 'East Street'], [[(-200.0, 0.0), (200.0, 0.0)], [(-150.0, -50.0), (-150.0, 50.0)], [(150.0, -50.0), (150.0, 50.0)]])
        def matched(name, y):
            s = self.site('t:9', name=name, src='cos-walking-count-surveys', on=None, y=y)
            Cn.match(net, [s], self.G, graphs=None, streets=streets); return sorted(int(net.id[i]) for i, _ in s.links), s.way
        self.assertEqual(matched('Main Street, North side, between West Street and East Street', 4.0)[0], [100])      # the kerbside path
        links, way = matched('Main Street, South side, between West Street and East Street', 25.0)
        self.assertEqual(links, []); self.assertTrue(way.endswith('no walking link on its side within 8 m'), way)

    def test_a_kept_section_sets_a_count_against_its_judged_link(self):
        """A count the rules get wrong is set against its kept sections: for each, of the walking links lying along its
        OpenStreetMap way on the way's level, the one whose drawn line passes nearest its point within 2 m, a tunnel's too
        (the Flinders Street underpass's counts); a point with no such link that near, or a way the bake's extract lacks,
        leaves the count no link, the way named; a count whose sections are none is kept out, no walking link carrying it.
        Round twelve: the point alone had found the link, and the way was never read. The report lists each section whose
        point lies within 1.5 m of another walking link, and each whose way the extract lacks."""
        from modellib import counts as Cn
        net = self.ladder(flags={5: N.TUNNEL})                                   # the footpath at 2.4 a tunnel
        self.assertEqual((Cn.KEPT_M, Cn.WAY_M, Cn.NEAR_ANOTHER_M), (2.0, 0.5, 1.5))
        row = lambda y: np.array([[-20.0, y], [20.0, y]])
        ways = {7: (row(0.0), False, False), 8: (row(2.4), False, True), 10: (row(2.4), False, False), 11: (row(0.0), True, False)}
        K = lambda *wp: {'sections': [{'way': w, 'point': list(q)} for w, q in wp], 'reason': 'r', 'judged': 'judged from the source and the aerial, 9 December 2026'}
        # the point at north 0.9 lies nearer the footpath at 1.5 (0.6 m) than its way's at 0 (0.9 m): the way decides
        s = self.site('com-transport-activity-counts:1:walk', line=[[0.0, -1.0], [0.0, 1.0]], sections=K((7, (5.0, 0.9)), (8, (-12.0, 2.3))))
        ground = self.site('t:4', on=None, src='com-pedestrian-hourly', sections=K((10, (-12.0, 2.45))))     # the tunnel's link lies along it, off its level
        lost = self.site('t:2', on=None, src='com-pedestrian-hourly', sections=K((7, (5.0, 9.0))))
        missing = self.site('t:5', on=None, src='com-pedestrian-hourly', sections=K((99, (5.0, 0.0))))
        bridge = self.site('t:6', on=None, src='com-pedestrian-hourly', sections=K((11, (5.0, 0.0))))         # a bridge's way over a link on the ground
        none = self.site('t:3', on=None, src='com-pedestrian-hourly', sections={'sections': [], 'reason': 'a cycleway closed to walking', 'judged': 'j'})
        # a link walking may not use is never a section's (the connector at -2 made a cycleway's alone, its way at -1.8),
        # and a count line its own line keeps out stands on its section (round twelve: two mutants passed)
        net.d[1, 1] &= ~np.uint8(N.WALK); ways[13] = (row(-1.8), False, False)
        ridden = self.site('t:7', on=None, src='com-pedestrian-hourly', sections=K((13, (5.0, -1.9))))
        out = self.site('com-transport-activity-counts:8:walk', line=[[0.0, 50.0], [0.0, 52.0]], y=51.0, sections=K((7, (5.0, 0.0))))
        Cn.match(net, [s, ground, lost, missing, bridge, none, ridden, out], self.G, graphs=None, ways=ways)
        self.assertEqual(ridden.links, []); self.assertIn('way 13', ridden.way)
        self.assertEqual([int(net.id[i]) for i, _ in out.links], [102]); self.assertIsNone(out.kept); self.assertIsNone(F.kept_out(out))
        self.assertEqual(sorted(int(net.id[i]) for i, _ in s.links), [102, 105]); self.assertIsNone(F.kept_out(s))
        self.assertEqual(s.way, 'its kept sections (count-sections.json)')
        self.assertEqual([int(net.id[i]) for i, _ in ground.links], [106])
        self.assertEqual(lost.links, []); self.assertIn('OpenStreetMap way 7', lost.way)
        self.assertEqual(missing.links, []); self.assertIn('99 (not in the extract)', missing.way)
        self.assertEqual(bridge.links, [])
        self.assertEqual((none.links, F.kept_out(none), none.way), ([], Cn.KEPT_WHY, 'kept: a cycleway closed to walking'))
        self.assertEqual(Cn.unmatched([none])[0]['why'], Cn.KEPT_WHY)
        look = Cn.kept_look([s, ground, lost, missing, bridge, none])
        self.assertEqual(look['sections'], 6); self.assertEqual([(r['id'], r['way']) for r in look['wayNotFound']], [('t:5', 99)])
        self.assertEqual([(r['id'], r['way'], [(o['link'], o['metres'], o['alongTheWay']) for o in r['others']]) for r in look['nearAnother']],
                         [('com-transport-activity-counts:1:walk', 7, [('0_0:104', 0.6, False), ('0_0:105', 1.5, False)]),
                          ('com-transport-activity-counts:1:walk', 8, [('0_0:106', 0.3, False), ('0_0:103', 0.8, False)]),
                          ('t:4', 10, [('0_0:105', 0.05, False), ('0_0:103', 0.95, False)]), ('t:6', 11, [('0_0:102', 0.0, False), ('0_0:104', 1.5, False)])])
        # read from the city's file; every kept count is one counts.json holds, its sections a way and a point in the city
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement', 'x'))
        json.dump({'sources': [{'id': 'com-pedestrian-hourly'}], 'sites': [{'id': 'p:1', 'mode': 'walk', 'src': 0, 'lat': 0.0, 'lon': 0.0}, {'id': 'p:2', 'mode': 'walk', 'src': 0, 'lat': 0.0, 'lon': 0.0}]},
                  open(os.path.join(tmp, 'shared', 'movement', 'x', 'counts.json'), 'w'))
        json.dump({'counts': {'p:2': K((7, (1.0, 2.0)))}}, open(os.path.join(tmp, 'shared', 'movement', 'x', 'count-sections.json'), 'w'))
        self.assertEqual([s.sections for s in Cn.load('x', tmp)[0]], [None, K((7, (1.0, 2.0)))])
        # the ways from the bake's extract, every way it holds named or not, by its id
        import pickle, shapely
        from modellib import ways as Wy
        self.assertEqual(Wy.section_ways('x', [7], tmp), {})                    # no extract on disk
        os.makedirs(os.path.join(tmp, '.geo', 'x', 'osm'))
        road = lambda w, br, tn, name='': (shapely.LineString([(0, 0), (10, 0)]), 7, False, br, tn, '0', name, '', '', '', '', '', 'footway', '', '', {}, (w, {}))
        pickle.dump({'road': [road(7, False, False), road(8, True, False, 'Bridge Walk'), road(9, False, True)]}, open(os.path.join(tmp, '.geo', 'x', 'osm', 'layers.pkl'), 'wb'))
        got = Wy.section_ways('x', [7, 9, 99], tmp)
        self.assertEqual({w: (v[0].tolist(), v[1], v[2]) for w, v in got.items()}, {7: ([[0.0, 0.0], [10.0, 0.0]], False, False), 9: ([[0.0, 0.0], [10.0, 0.0]], False, True)})
        for city in ('melbourne', 'sydney'):
            KS = json.load(open(os.path.join(ROOT, 'shared', 'movement', city, 'count-sections.json')))['counts']
            ids = {s['id'] for s in json.load(open(os.path.join(ROOT, 'shared', 'movement', city, 'counts.json')))['sites']}
            b = json.load(open(os.path.join(ROOT, 'shared', 'cities', f'{city}.json')))['bounds']
            self.assertTrue(KS)
            for cid, k in KS.items():
                self.assertIn(cid, ids); self.assertTrue(k['reason'])
                self.assertIn(k['judged'], ('judged from the source and the aerial, 9 December 2026', 'judged blind from the source and the aerial, 10 December 2026'))
                for x in k['sections']:
                    self.assertIsInstance(x['way'], int)
                    self.assertTrue(b['west'] <= x['point'][0] <= b['east'] and b['south'] <= x['point'][1] <= b['north'], (cid, x))


class TheReviewOfRoundTwelve(unittest.TestCase):
    """The orchestrator's mends on the review of round twelve (10 December 2026)."""

    def test_a_count_pulls_as_the_model_under_it_allows(self):
        """Mend 1: a count with almost nothing of the model under it pulled the links round it as hard as any, its ratio held
        at four (Craigend Road's 582 a weekday over 0.378 of a walk moved 3,348 links on one seed; the other seed laid none
        there, and 86 links' basis turned on the seed). Its pull now fades in with the model under it: none below one walk a
        weekday at scale one, all from two, in a straight line between; below one the count carries only itself."""
        np.testing.assert_allclose(W.pull_weight([0.0, 0.378, 0.999, 1.0, 1.5, 1.76, 2.0, 40.0]), [0, 0, 0, 0, 0.5, 0.76, 1, 1])
        self.assertEqual((W.PULL_FROM, W.PULL_FULL), (1.0, 2.0))
        np.testing.assert_array_equal(W.alone([0.0, 0.999, 1.0, 1.5]), [True, True, False, False])          # one whole walk is not below one
        # week.correct: the pull scales a count's weight on the links round it, not on its own
        net = line_net(41); G = A.Graph(net, 'walk', 'metric'); sites = [type('S', (), {'links': [(20, 1.0)]})()]
        pre = np.full(40, 100.0); one = np.ones(1)
        k, i, d, own = W.reach(net, G, sites, [0])
        for p in (1.0, 0.5, 0.0):
            f, share, who, counted = W.correction(net, G, sites, np.array([2.0]), one, one, pre, pull=np.array([p]))
            self.assertAlmostEqual(f[20], 2.0); self.assertTrue(counted[20])                    # its own link carries it in full
            a = np.minimum(p * np.exp(-d[~own] / W.FADE_M), W.FULL); w = a / (1 - a)
            np.testing.assert_allclose(f[i[~own]], np.exp(w * np.log(2.0) / (1 + w)), rtol=1e-9)
        f, *_ = W.correction(net, G, sites, np.array([2.0]), one, one, pre, pull=np.array([0.0]))
        self.assertTrue((np.delete(f, 20) == 1.0).all())

    def test_the_model_under_a_count_is_at_scale_one_and_weighed_as_its_links(self):
        """The model under a count, by which its pull fades in: its links' whole weekday at scale one whatever the fitted
        scales, each link weighed as the count weighs it (a count line's two halves, a junction's arms)."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        comps = [NS(key='walk.errands', mode='walk', kind='cells', fixed=False, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24))]
        ld = np.zeros((8, 2, 1), np.float32); ld[3] = 10.0; ld[5] = 30.0
        T = NS(sites=[NS(links=[(3, 0.5), (5, 0.5)]), NS(links=[(3, 1.0)]), NS(links=[])])
        for sc in (1.0, 3.0):
            got = M.site_day_one(T, comps, {'walk.errands': ld}, {'walk.errands': {'columns': ['day']}}, np.full((len(F.BAND_KEYS), 1), sc), {})
            np.testing.assert_allclose(got, [40.0, 20.0, 0.0], rtol=1e-6)                         # both ways: 2 x (0.5 x 10 + 0.5 x 30); 2 x 10

    def test_the_week_carries_a_count_under_one_walk_alone_and_fades_the_pull_above(self):
        """make_week on a straight path of 80 links, each 100 a weekday at scale one, with three counts 1.75 km apart: A on a
        link the model lays 0.4 a weekday, B on one it lays 1.5 among links of 2, C on one of 100. A carries only itself:
        its link its count, the links round it the model's alone, and the report says why. B pulls the links next to it
        half as hard as a count with two or more walks under it would; C in full."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import counts as Cn
        M = importlib.import_module('model')
        net = line_net(81); L = len(net.id)
        comps = [NS(key='walk.recreation', mode='walk', kind='cells', fixed=True, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24), daylight=0.5, weather='recreation')]
        ld = np.full((L, 2, 1), 50.0, np.float32); ld[30:51] = 1.0; ld[5] = 0.2; ld[40] = 0.75
        loads = {'walk.recreation': ld}; infos = {'walk.recreation': {'columns': ['day']}}
        walked = np.zeros(L, bool)
        inp = NS(net=net, profiles=lambda: {}, graph=lambda mode: A.Graph(net, mode, 'metric'), walked=walked, leisure=lambda: (walked, {'park': walked}))
        def site(sid, link, weekday):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=sid, src='test-counts', mode='walk', name=f'{sid}, path', lon=float(net.mid[link, 0]), lat=0.0, on='path', period=['2026-11', '2026-11'],
                              asof='2026-11', days=[300, 60, 60], links=[(link, 1.0)], dist=0.0, way=None, dirs=None, line=None, sections=None, daily=None,
                              wd=np.full(24, weekday / 24), sa=np.full(24, np.nan), su=np.full(24, np.nan), we=None, junction=False)
            return s
        def week(sites):
            T = F.Table.__new__(F.Table); B = len(F.BAND_KEYS); n = len(sites)
            T.sites, T.fitted, T.comps, T.fixed, T.Hk = sites, [], comps, comps, {}
            T.hours = np.array([F.site_hours(s) for s in sites]).reshape(n, 3, 24); T.known = np.isfinite(T.hours)
            T.y = np.zeros((n, B)); T.H = np.zeros((n, B)); T.X = np.zeros((n, B, 0)); T.Hf, T.Xf = T.H, T.X
            T.xy = np.array([[s.lon, 0.0] for s in sites]).reshape(n, 2); T.daily_count = np.full(n, np.nan); T.age = np.zeros(n)
            return M.make_week('melbourne', 'walk', comps, loads, infos, inp, T, np.zeros((B, 0)), [None] * B, 'sum', [None] * n,
                               NS(index_of=lambda s: 2), 0, paths_src=None, refit='the test: classes of their own')
        A_, B_, C_ = site('a', 5, 300.0), site('b', 40, 12.0), site('c', 75, 300.0)
        pulls, cd = [], W.correct_days
        def spy(*a, **k): pulls.append(k.get('pull')); return cd(*a, **k)
        from unittest import mock
        with mock.patch.object(W, 'correct_days', spy): out, idx_all, cls, summary = week([A_, B_, C_])[:4]
        self.assertGreater(len(pulls), 1)                                                         # the week's, and each site's with its count withheld
        for p in pulls: np.testing.assert_allclose(p, [0.0, 0.5, 1.0])
        people = 2 ** (out[:, 0] / 14) - 1; vb = W.volume_byte
        self.assertEqual([(c['name'], c['why'], c['modelAtScaleOne']) for c in summary['countOnly']], [('a, path', M.ONLY_UNDER, 0.4)])
        # to four figures, not four places: Arden Station's steps lay 0.00003 at scale one on bake22's first seed, and read 0
        self.assertEqual([M.sig_figures(x) for x in (3.1188206776278093e-05, 1.0220374, 0.37831, 1997.54)], [3.119e-05, 1.022, 0.3783, 1998.0])
        self.assertEqual(out[5, 0], vb(np.array([300.4]))[0])                                    # A's link: its count (and the model's 0.4)
        self.assertTrue((out[np.r_[0:5, 6:30], 0] == vb(np.array([100.0]))[0]).all())             # round A: the model's alone
        self.assertEqual(summary['pullFading']['counts'], [{'id': 'b', 'name': 'b, path', 'src': 'test-counts', 'modelAtScaleOne': 1.5, 'pull': 0.5}])
        self.assertEqual(out[40, 0], vb(np.array([12.0]))[0])                                    # B's own link: its count
        self.assertTrue((out[[39, 41], 0] == vb(np.array([4.0]))[0]).all())                       # next to B: 2 x 4^(1/2), half the pull
        self.assertTrue((out[[74, 76], 0] == vb(np.array([300.0]))[0]).all())                     # next to C: raised in full (x3, to its count)
        self.assertEqual(out[5, 3] & 3, 3); self.assertEqual(out[40, 3] & 3, 3)                    # both counts' links observed

    def test_a_second_count_stays_out_and_the_count_it_names_takes_the_link(self):
        """Mend 2: round twelve gave Grattan Street's 61216 and Arden's split2 sections on links 61215 and split1 took by their
        own lines, and the sharing rule kept all four out (bake22 wrote Grattan Street's footpath 4,095 tied where bake21
        wrote 11,025 observed). A count named a second count (count-sections.json's `secondCounts`) stays out with no link,
        its reason in the report, and the count it names keeps its links."""
        from modellib import counts as Cn
        cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line'); row = lambda y: np.array([[-20.0, y], [20.0, y]])
        sec = {'sections': [{'way': 7, 'point': [5.0, 0.0]}], 'reason': 'r', 'judged': 'j'}
        def pair(second):
            net = cs.ladder()
            first = cs.site('com-transport-activity-counts:1:walk', line=[[0.0, -1.0], [0.0, 1.0]])
            other = cs.site('com-transport-activity-counts:2:walk', on=None, name='Y, path', sections=sec)
            other.second = {'of': first.id, 'reason': 'one stream, two cameras', 'judged': 'j'} if second else None
            sites = Cn.match(net, [first, other], cs.G, graphs=None, ways={7: (row(0.0), False, False)})
            return net, Cn.shared(sites, skip=lambda s: F.kept_out(s) is not None)
        net, (first, other) = pair(False)
        self.assertEqual((F.kept_out(first), F.kept_out(other)), (Cn.SHARED_WHY, Cn.SHARED_WHY))            # as in bake22: both out
        net, (first, other) = pair(True)
        self.assertEqual(sorted(int(net.id[i]) for i, _ in first.links), [100, 102, 103, 105]); self.assertIsNone(F.kept_out(first))
        self.assertEqual((other.links, F.kept_out(other), other.way), ([], Cn.SECOND_WHY, 'kept out: a second count of com-transport-activity-counts:1:walk'))
        self.assertEqual(Cn.SECOND_WHY, 'a second count of the stream another count takes on this link')
        self.assertEqual([(u['id'], u['why'], u['metres']) for u in Cn.unmatched([first, other])], [('com-transport-activity-counts:2:walk', Cn.SECOND_WHY, None)])
        # Melbourne's file: the two withdrawn, each naming the count that takes its link; the other seven of the nine stand
        K = json.load(open(os.path.join(ROOT, 'shared', 'movement', 'melbourne', 'count-sections.json')))
        ids = {s['id'] for s in json.load(open(os.path.join(ROOT, 'shared', 'movement', 'melbourne', 'counts.json')))['sites']}
        c = 'com-transport-activity-counts:{}:walk'.format
        self.assertEqual({k: v['of'] for k, v in K['secondCounts'].items()}, {c(61216): c(61215), c(57971): c(57969)})
        self.assertFalse(set(K['secondCounts']) & set(K['counts'])); self.assertEqual(len(K['counts']), 13)
        self.assertEqual(sum(v['judged'].endswith('10 December 2026') and v['judged'].startswith('judged blind') for v in K['counts'].values()), 7)
        for k, v in K['secondCounts'].items():
            self.assertIn(k, ids); self.assertIn(v['of'], ids); self.assertTrue(v['reason'])
            self.assertEqual(v['judged'], 'withdrawn by the orchestrator on the review of round twelve, 10 December 2026')
        sites = Cn.load('melbourne')[0]
        self.assertEqual({s.id for s in sites if s.second}, set(K['secondCounts']))

    def test_a_kept_sections_way_missing_stops_the_run(self):
        """Mend 3, and the review's S9 first (run handing match no ways passed every test): run reads the kept sections' ways
        from the bake's layers and hands them, and the count lines' rule, to match; where the layers are not on disk, or a
        section's way is not among them, it stops before anything is laid, naming the section. A run went on writing with
        those counts dropped. The report names the count lines' rule (L8)."""
        import importlib
        from modellib import counts as Cn, ways as Wy
        M = importlib.import_module('model')
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make'); cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line')
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        os.makedirs(os.path.join(tmp, 'shared', 'movement')); shutil.copy(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), os.path.join(tmp, 'shared', 'movement'))
        line = np.array([[0.0, 0.0], [250.0, 0.0]])
        def go(ways, **kw):
            site = cs.site('com-pedestrian-hourly:9', on=None, src='com-pedestrian-hourly', name='Z, path', x=125.0, y=0.0,
                           sections={'sections': [{'way': 7, 'point': [125.0, 0.0]}], 'reason': 'r', 'judged': 'j'})
            def match(seen, net):
                def f(net_, sites, grid, graphs=None, streets=None, lines=None, ways=None):
                    seen['handed'] = {'lines': lines, 'ways': ways}; Cn.kept_sections(net_, sites, grid, ways=ways); seen['links'] = [s.links for s in sites]
                    return sites
                return f
            more = [(M.Cn, 'load', lambda city: ([site], None)), (M.Cn, '@match', match), (M.Wy, 'section_ways', lambda city, ids, root=None: {w: ways[w] for w in ids if w in ways})]
            return bp.fake_run('fit', root=tmp, more=more, **kw)
        got, seen = go({7: (line, False, False)})
        self.assertIsInstance(got, SystemExit); self.assertIn('not on disk', str(got)); self.assertIn('Z, path (com-pedestrian-hourly:9, way 7)', str(got))
        self.assertNotIn('fit', seen)                                                               # stopped before any load or fit
        os.makedirs(os.path.join(tmp, '.geo', 'melbourne', 'osm')); open(os.path.join(tmp, '.geo', 'melbourne', 'osm', 'layers.pkl'), 'wb').close()
        got, seen = go({7: (line, False, False)})
        self.assertIsInstance(got, dict, got); self.assertEqual(list(seen['handed']['ways']), [7]); self.assertEqual(len(seen['links'][0]), 1)
        self.assertEqual((seen['handed']['lines'], got['countLines']), (Cn.line_rule(), Cn.line_rule()))
        got, seen = go({7: (line, False, False)}, count_lines={'kinds': 'record', 'stretch': 3.0})
        self.assertEqual((seen['handed']['lines'], got['countLines']), ({'kinds': 'record', 'stretch': 3.0},) * 2)
        got, seen = go({})
        self.assertIsInstance(got, SystemExit); self.assertIn("lacks the ways of kept sections: Z, path (com-pedestrian-hourly:9, way 7)", str(got))
        # main hands --count-lines to run (L9)
        handed = {}; was, argv = M.run, sys.argv
        try:
            M.run = lambda *a, **k: handed.update(k); sys.argv = ['model.py', 'melbourne', '--count-lines', 'record,3']; M.main()
        finally: M.run, sys.argv = was, argv
        self.assertEqual(handed['count_lines'], {'kinds': 'record', 'stretch': 3.0})

    def test_a_section_or_second_count_matching_no_count_stops_the_read(self):
        """Mend 3: a kept section, or a second count or the count it names, whose id matches no count was passed over
        without a word; reading the counts now stops, naming them."""
        from modellib import counts as Cn
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); d = os.path.join(tmp, 'shared', 'movement', 'x'); os.makedirs(d)
        json.dump({'sources': [{'id': 'com-pedestrian-hourly'}], 'sites': [{'id': f'p:{i}', 'mode': 'walk', 'src': 0, 'lat': 0.0, 'lon': 0.0} for i in (1, 2)]},
                  open(os.path.join(d, 'counts.json'), 'w'))
        sec = {'sections': [{'way': 7, 'point': [1.0, 2.0]}], 'reason': 'r', 'judged': 'j'}
        for K, stray in (({'counts': {'p:1': sec, 'p:9': sec}}, 'p:9'), ({'counts': {}, 'secondCounts': {'p:8': {'of': 'p:1'}}}, 'p:8'),
                         ({'counts': {}, 'secondCounts': {'p:2': {'of': 'p:7'}}}, 'p:7')):
            json.dump(K, open(os.path.join(d, 'count-sections.json'), 'w'))
            with self.assertRaises(SystemExit) as e: Cn.load('x', tmp)
            self.assertIn(f'match no count in counts.json: {stray}', str(e.exception))
        json.dump({'counts': {'p:1': sec}, 'secondCounts': {'p:2': {'of': 'p:1'}}}, open(os.path.join(d, 'count-sections.json'), 'w'))
        self.assertEqual([(s.sections is not None, s.second) for s in Cn.load('x', tmp)[0]], [(True, None), (False, {'of': 'p:1'})])

    def test_the_knots_stop_where_the_quartile_lies_below_the_least(self):
        """Mend 3: the walks about a centre's share fell to a step at the quartile where the log-normal's quartile lay below
        the least (it does not today: Melbourne's 95,899 against 14,069); it now stops."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        ends = NS(n0=0.0, x0=0.0, cell=100.0, h=1, w=2); xy = np.array([[50.0, 50.0], [150.0, 50.0]])
        for lo, hi in ((100.0, 50.0), (100.0, 100.0), (0.0, 100.0)):
            with self.assertRaises(SystemExit) as e: Ld.Inputs.centre_share(NS(ends=ends, present_within=lambda: np.array([[10.0, 1000.0]]), centre_knots={'least': lo, 'quartile': hi}), xy, 'fit')
            self.assertIn('must lie above the least', str(e.exception))

    def test_the_kept_sections_and_lines_take_what_the_rules_say(self):
        """The review's survivors in the count lines and the kept sections: a count line of any kind takes no link off every
        through-route (L7); a section takes only a link every vertex of which lies along its way (S4), and of those along it
        within 2 m the nearest its point (S14); the ways' cache is keyed by the ways asked for and by the extract's size and
        time (S12, S15)."""
        import pickle, shapely
        from modellib import counts as Cn, ways as Wy
        cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line'); row = lambda y: np.array([[-20.0, y], [20.0, y]])
        # L7: a ring of footpaths with a footpath spur hanging off it (a path would be a connector the bake laid, which a
        # line passes over for another reason); the line crosses only the spur
        net = net_of([(0, 0), (40, 0), (40, 40), (0, 40), (20, -30), (20, 0)], [(0, 5), (5, 1), (1, 2), (2, 3), (3, 0), (5, 4)], 'footpath')
        s = cs.site('com-transport-activity-counts:1:walk', line=[[18.0, -15.0], [22.0, -15.0]], x=20.0, y=-15.0)
        Cn.match(net, [s], cs.G, graphs=None)
        self.assertEqual((s.links, F.kept_out(s)), ([], Cn.LINE_WHY))
        # S4 and S14 on the ladder
        net = cs.ladder(); K = lambda w, q: {'sections': [{'way': w, 'point': list(q)}], 'reason': 'r', 'judged': 'j'}
        a = cs.site('t:1', on=None, src='com-pedestrian-hourly', sections=K(7, (-19.5, 0.6)))        # 0.5 m from the west side, 0.6 m from the rung at 0
        b = cs.site('t:2', on=None, src='com-pedestrian-hourly', sections=K(12, (1.0, 1.5)))         # the rung at 1.5 in two pieces
        Cn.match(net, [a, b], cs.G, graphs=None, ways={7: (row(0.0), False, False), 12: (row(1.5), False, False)})
        self.assertEqual([int(net.id[i]) for i, _ in a.links], [102]); self.assertEqual([int(net.id[i]) for i, _ in b.links], [104])
        # S12, S15: the ways' cache
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, '.geo', 'x', 'osm')); p = os.path.join(tmp, '.geo', 'x', 'osm', 'layers.pkl')
        road = lambda w, x1: (shapely.LineString([(0, 0), (x1, 0)]), 7, False, False, False, '0', '', '', '', '', '', '', 'footway', '', '', {}, (w, {}))
        pickle.dump({'road': [road(7, 10.0), road(9, 20.0)]}, open(p, 'wb'))
        self.assertEqual(list(Wy.section_ways('x', [7], tmp)), [7]); self.assertEqual(list(Wy.section_ways('x', [9], tmp)), [9])
        pickle.dump({'road': [road(7, 30.0), road(9, 20.0)]}, open(p, 'wb')); os.utime(p, (os.path.getatime(p), os.path.getmtime(p) + 60))
        self.assertEqual(Wy.section_ways('x', [7], tmp)[7][0].tolist(), [[0.0, 0.0], [30.0, 0.0]])

    def test_a_riding_count_on_a_walked_crossing_says_why_it_has_no_link(self):
        """The orchestrator's round thirteen: La Trobe Street East's riding count stands on a crossing walked, not ridden,
        and has no link on city7 (city5 had matched it to a ridden crossing 39.5 m off). A riding count on a crossing left
        with no link whose nearest crossing within reach is not ridden says so in the report; one with a link keeps it, a
        walked crossing nearer or not. Two streets 16 m apart joined at their ends, a walked crossing between them at east
        0 (link 200) and a ridden one at east 45 (201)."""
        from modellib import counts as Cn
        xy = [(-60.0, -8.0), (0.0, -8.0), (45.0, -8.0), (60.0, -8.0), (-60.0, 8.0), (0.0, 8.0), (45.0, 8.0), (60.0, 8.0)]
        ends = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (0, 4), (3, 7), (1, 5), (2, 6)]
        net = net_of(xy, ends, ['street'] * 8 + ['crossing'] * 2)
        net.d[:8, 1] |= N.RIDE; net.d[9, 1] |= N.RIDE
        net.id[:] = np.r_[np.arange(100, 108), 200, 201]
        def site(x, mode='ride', on='crossing'):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=f't:{x:g}:{mode}', src='com-transport-activity-counts', mode=mode, name='La Trobe St, East, Crossing', lon=x, lat=0.0, on=on,
                              period=None, days=[1, 0, 0], links=[], dist=np.inf, way=None, wd=np.ones(24), sa=np.ones(24), su=np.ones(24))
            return s
        S = [site(1.0), site(44.0), site(1.0, 'walk'), site(12.0), site(1.0, on='road')]
        Cn.match(net, S, type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        self.assertEqual([[int(net.id[i]) for i, w in s.links] for s in S[:4]], [[], [201], [200], [201]])
        self.assertEqual(Cn.WALKED_WHY, 'the crossing it counts is walked, not ridden')
        self.assertEqual(Cn.unmatched(S[:1]), [{'id': 't:1:ride', 'name': 'La Trobe St, East, Crossing', 'src': 'com-transport-activity-counts', 'mode': 'ride',
                                                 'metres': 44.0, 'why': Cn.WALKED_WHY}])
        self.assertIn('link 0_0:200, 1.0 m', S[0].way)
        for s in S[1:]: self.assertIsNone(getattr(s, 'none', None))
        self.assertTrue(S[4].links)                                                                 # a count on the road is not one on a crossing
        # a ring of riding streets 200 m a side, with two crossings no route takes, each a spur of 12 m: one ridden (300, at
        # the south side's middle), one walked (301, at the west side's middle). Riders by the ridden one: no reason; walkers
        # by the walked one: no reason, the reason is riding's; riders 48 m from the walked one, beyond reach: no reason
        xy = [(0.0, 0.0), (200.0, 0.0), (200.0, 200.0), (0.0, 200.0), (100.0, 0.0), (100.0, 12.0), (0.0, 100.0), (12.0, 100.0)]
        net = net_of(xy, [(0, 4), (4, 1), (1, 2), (2, 3), (3, 6), (6, 0), (4, 5), (6, 7)], ['street'] * 6 + ['crossing'] * 2)
        net.d[:7, 1] |= N.RIDE; net.id[:] = np.r_[np.arange(100, 106), 300, 301]
        S = [site(100.0), site(10.0, 'walk'), site(60.0)]
        for q, y in zip(S, (10.0, 100.0, 100.0)): q.lat = y
        Cn.match(net, S, type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})(), graphs=None)
        self.assertEqual([(q.links, getattr(q, 'none', None)) for q in S], [([], None)] * 3)

    def test_the_trips_that_join_nothing_are_counted_by_column_and_recorded(self):
        """The review's survivors in the unjoined trips: summed by each column's own origins (X5), recorded by loads.load
        (X6), and the log counting only the origins that send trips (X8)."""
        from modellib import loads as Ld, components as Cm
        net = grid_net(n=6); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[60.0, 60.0], [5000.0, 5000.0], [5000.0, 5100.0]]); O = np.array([[10.0, 1.0], [40.0, 7.0], [0.0, 0.0]])
        D_xy = np.array([[200.0, 200.0]]); D = np.ones((1, 1)); cols = [dict(o=0, d=0, beta=1.0, reach=3000), dict(o=1, d=0, beta=1.0, reach=3000)]
        said = []; was = A.N.log
        try:
            A.N.log = lambda m, *a, **k: said.append(str(m))
            L, st = A.run(G, O_xy, G.attach(O_xy, k=1, among='reached'), O, D_xy, G.attach(D_xy, k=1, among='reached'), D, cols, procs=1)
        finally: A.N.log = was
        np.testing.assert_allclose(st['unjoined'], [40.0, 7.0])
        self.assertTrue(any('; 1 origins join nothing, their 47 trips lost' in m for m in said), said)
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = small_city(root, k={'walk.amenity': 1}); amen = {c.key: c for c in Cm.components('sydney')}['walk.amenity']; real = Ld.A.run
        def spy(*a, **kw):
            L_, st_ = real(*a, **kw)
            if kw.get('label') == amen.key: st_['unjoined'] = np.full(len(st_['trips']), 7.0)
            return L_, st_
        try:
            Ld.A.run = spy; info = Ld.load(inp, amen, force=True)[1]
        finally: Ld.A.run = real
        self.assertEqual(info['unjoined'], [7.0] * len(info['trips']))


class RoundFourteen(unittest.TestCase):
    """The orchestrator's five mends on the review of round thirteen (10 December 2026)."""

    def setUp(self):            # a test of a --parameters run writes only in a root of its own
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
        with open(self.pj, 'rb') as f: self.pj_bytes = f.read()

    def tearDown(self):
        with open(self.pj, 'rb') as f: self.assertEqual(f.read(), self.pj_bytes, "a test wrote the worktree's parameters.json")

    @staticmethod
    def passage():
        """A footpath along north 0, a node every 25 m from east 0 to 200 (nodes 0 to 8), and a passage in a tunnel 30 m north
        of it from east 75 to 150 (nodes 9 to 12, its three links in a tunnel), whose west end steps up to the footpath at east
        75 (steps from 9 to 3, not in a tunnel)."""
        xy = [(25.0 * i, 0.0) for i in range(9)] + [(75.0 + 25.0 * i, 30.0) for i in range(4)]
        ends = [(i, i + 1) for i in range(8)] + [(9, 10), (10, 11), (11, 12), (9, 3)]
        net = net_of(xy, ends, ['footpath'] * 8 + ['path'] * 3 + ['steps'])
        net.d[8:11, 1] |= N.TUNNEL
        return net

    def test_a_trip_end_joins_no_node_every_link_of_which_is_in_a_tunnel(self):
        """Mend 1: on city8 the cell at Flinders Street's Swanston Street corner joined nodes on the platform stairs and the
        level -1 passage, and City Square's the foot of Town Hall's escalators, and their walks left by the joins the bake laid
        below the street (the review of round thirteen, finding 1). A cell, a stop, a door or any trip end now takes the
        nearest nodes that have a link out of a tunnel; the passage still carries the walks that pass through it."""
        from modellib import doors as Dr
        net = self.passage(); G = A.Graph(net, 'walk', 'metric'); below = {10, 11, 12}
        self.assertLessEqual({8, 9, 10}, set(G.link.tolist()))                                     # the passage is walked
        p = np.array([[130.0, 32.0]])                                                              # a cell over the passage
        for among in (None, 'main', 'reached', 'front'):
            nodes, cost = G.attach(p, k=6, reach=150.0, among=among)
            got = [int(n) for n in nodes[0] if n >= 0]
            self.assertEqual(got, [5, 6, 4, 9, 7, 3], among); self.assertFalse(below & set(got), among)        # the street's and the steps' foot
            self.assertAlmostEqual(float(cost[0, 0]), float(np.hypot(5.0, 32.0)), 4)
        self.assertEqual(sorted(np.nonzero(~G.street)[0].tolist()), [10, 11, 12])                  # nodes with no link out of one
        far = G.attach(p, k=6, reach=1.0, far=600.0)                                               # the far step too
        self.assertEqual(int(far[0][0, 0]), 5)
        st = G.attach_marked(p, np.array([11, 6]), 40.0, k=4, fallback=dict(k=4, reach=60.0))      # a stop's marked node below
        self.assertEqual([int(n) for n in st[0][0] if n >= 0], [6])
        st = G.attach_marked(p, np.array([11]), 40.0, k=4, fallback=dict(k=4, reach=60.0))         # its only one: as a cell joins
        self.assertEqual([int(n) for n in st[0][0] if n >= 0], [5, 6, 4, 9])
        D = EndsWherePeopleComeOut.doors([1.0], [(130.0, 28.0)], poly=((110.0, 20.0), (150.0, 20.0), (150.0, 45.0), (110.0, 45.0)))
        nodes, cost = Dr.join(G, p, D)                                                            # a door over the passage
        self.assertFalse(below & {int(n) for n in nodes[0] if n >= 0}); self.assertEqual(int(nodes[0, 0]), 5)
        self.assertIn('out of a tunnel', A.JOINS)                                                  # in every load's cache key
        # a street is no tunnel: with nothing in a tunnel, the cell takes the passage's nodes as before
        net.d[:, 1] &= ~np.uint8(N.TUNNEL); G2 = A.Graph(net, 'walk', 'metric')
        self.assertEqual(int(G2.attach(p, k=6, reach=150.0)[0][0, 0]), 11)

    def test_the_words_always_take_the_kept_figure(self):
        """Mend 3 (the review of round thirteen, finding 3): a first seed run as a write with --parameters wrote words on its
        own figure (1.62 against a kept 1.5 gave 1.6) while parameters.json kept 1.5; a first seed run again began the pair
        afresh, after which any write judged its own figure alone; and a first seed recorded by older code on the same network
        was paired with a new second seed. Now the first seed with --parameters only fits; only the second seed's
        --parameters run judges and moves the kept figure; every other run's words take the kept figure; and the pair is
        matched by network, city and the model's code."""
        import importlib, tempfile
        from modellib import params as Pm
        M = importlib.import_module('model'); run = lambda *a, **k: TheBakesPieces.fake_run(self, *a, **k)
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); shutil.copy(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), pj)
        before = open(pj, encoding='utf-8').read()
        for stage in ('week', 'write', 'all'):                                   # the first seed with --parameters only fits
            got, seen = run(stage, seed=1, parameters=True, centre=(1730.0, 1000.0), root=tmp)
            self.assertIsInstance(got, SystemExit, stage); self.assertIn('only fits', str(got)); self.assertNotIn('seed', seen)
        self.assertEqual(open(pj, encoding='utf-8').read(), before)
        fig = lambda: json.load(open(pj))['model']['sentenceFigure']['melbourne']
        cr = lambda rep: rep['modes']['walk']['centreRate']
        code = [M.code_version()]; more = [(M, 'code_version', lambda: code[0])]
        self.assertRegex(code[0], r'^sha256:[0-9a-f]{12}$')
        rep, _ = run('fit', seed=1, parameters=False, centre=(1730.0, 1000.0), root=tmp, more=more)     # a write's fit: the kept figure
        self.assertEqual((cr(rep)['found'], cr(rep)['written'], cr(rep)['beyondKept'], cr(rep)['judged']), (1.73, 1.6, True, False))
        rep, _ = run('fit', seed=1, parameters=True, centre=(1730.0, 1000.0), root=tmp, more=more)      # the first seed records, judges nothing
        self.assertEqual((cr(rep)['found'], cr(rep)['written'], cr(rep)['judged']), (1.73, 1.6, False))
        self.assertEqual((fig()['value'], fig()['seeds']), (1.6, {'1': {'figure': 1.73, 'centreScale': 1.0, 'network': 'test', 'city': 'test'} | M.pair_key('melbourne', True) | {'code': code[0]}}))
        code[0] = 'sha256:000000000000'                                           # the second seed on other code: no pair
        got, seen = run('fit', seed=2, parameters=True, centre=(1830.0, 1000.0), root=tmp, more=more)
        self.assertIsInstance(got, SystemExit); self.assertIn('run seed 1 with --parameters first', str(got)); self.assertNotIn('fit', seen)
        code[0] = M.code_version()
        rep, _ = run('fit', seed=2, parameters=True, centre=(1830.0, 1000.0), root=tmp, more=more)      # the second judges the mean, 1.78
        self.assertEqual((cr(rep)['found'], cr(rep)['written'], cr(rep)['judged'], fig()['value']), (1.78, 1.8, True, 1.8))
        for own in (1.5, 1.83):                                                  # every later run writes the kept 1.8
            rep, _ = run('fit', seed=1, parameters=False, centre=(own * 1000.0, 1000.0), root=tmp, more=more)
            self.assertEqual((cr(rep)['written'], cr(rep)['judged']), (1.8, False), own)
        run('fit', seed=1, parameters=True, centre=(1500.0, 1000.0), root=tmp, more=more)              # the pair begun afresh
        self.assertEqual((fig()['value'], set(fig()['seeds'])), (1.8, {'1'}))
        rep, _ = run('fit', seed=2, parameters=False, centre=(1500.0, 1000.0), root=tmp, more=more)     # a write after it: still 1.8
        self.assertEqual((cr(rep)['found'], cr(rep)['written']), (1.5, 1.8))
        # the second seed asks the first's network, city and code alike
        P = json.load(open(pj)); P['model']['sentenceFigure']['melbourne']['seeds']['1']['city'] = 'another'; json.dump(P, open(pj, 'w'))
        got, seen = run('fit', seed=2, parameters=True, centre=(1500.0, 1000.0), root=tmp, more=more)
        self.assertIsInstance(got, SystemExit); self.assertNotIn('fit', seen)
        # a city with no kept figure: a write's words have none to take and it stops before the week; the second seed sets one
        P = json.load(open(pj)); P['model']['sentenceFigure'].pop('melbourne'); json.dump(P, open(pj, 'w'))
        got, seen = run('week', seed=1, parameters=False, centre=(1500.0, 1000.0), root=tmp, more=more)
        self.assertIsInstance(got, SystemExit); self.assertIn('kept figure', str(got)); self.assertNotIn('figures', seen)
        run('fit', seed=1, parameters=True, centre=(1460.0, 1000.0), root=tmp, more=more)
        rep, _ = run('fit', seed=2, parameters=True, centre=(1500.0, 1000.0), root=tmp, more=more)
        self.assertEqual((cr(rep)['written'], fig()['value']), (1.5, 1.5))

    def test_both_seeds_written_take_one_set_of_pulls(self):
        """Mend 2 (the review of round thirteen, finding 2): each seed read the model under a count from its own loads, so a
        count whose model crossed one walk between the seeds turned every link it ties at once (Arden Station's steps, 1.66
        and 1.31 a weekday at scale one). Each seed's --parameters run records the model under every count with its network,
        city and code; every week takes each count's pull from the mean of the first two seeds' (a count at or above twice
        the full pull's size reaches full pull whatever the other's, and is not listed); a write stops without the pair."""
        import importlib, tempfile
        from modellib import params as Pm
        M = importlib.import_module('model'); run = lambda *a, **k: TheBakesPieces.fake_run(self, *a, **k)
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); shutil.copy(self.pj, pj)
        under = {1: [0.4, 1.66, 9.0], 2: [0.0, 1.31, 3.0]}; code = [M.code_version()]
        more = lambda s: [(M, 'site_day_one', lambda T_, cm, loads, infos, S, profiles: np.array(under[s])), (M, 'code_version', lambda: code[0])]
        ok = lambda *a, **k: None; c = (1600.0, 1000.0)          # the walks about a centre, 1.6 a person: the kept figure
        rec = lambda: json.load(open(pj))['model']['pullUnder']['melbourne']
        self.assertEqual(Pm.UNDER_CAP, 2 * W.PULL_FULL)
        run('fit', seed=1, parameters=True, root=tmp, centre=c, more=more(1))
        r = rec(); s1 = r['seeds']['1']; ids = Pm.site_key(['s:0', 's:1', 's:2'])
        self.assertEqual((r['standing'], r['atLeast'], set(r['seeds'])), ('computed', 4.0, {'1'}))
        key = lambda: {'network': 'test', 'city': 'test'} | M.pair_key('melbourne', True) | {'code': code[0]}       # run reads the key first (round sixteen)
        self.assertEqual(s1, key() | {'walk': {'counts': 3, 'sites': ids, 'below': {'s:0': 0.4, 's:1': 1.66}}})
        for stage in ('write', 'all'):                                           # a write with one seed recorded stops before the week
            got, seen = run(stage, seed=1, modes=('walk', 'ride'), root=tmp, stop=ok, centre=c, more=more(1))
            self.assertIsInstance(got, SystemExit, stage); self.assertIn("first two seeds' model under it", str(got)); self.assertNotIn('under', seen)
        got, seen = run('week', seed=1, root=tmp, stop=ok, centre=c, more=more(1))         # a week that writes nothing takes its own, and says so
        self.assertEqual(seen['under'], [None])
        got, seen = run('week', seed=2, parameters=True, root=tmp, stop=ok, centre=c, more=more(2))
        self.assertEqual(set(rec()['seeds']), {'1', '2'})
        pair = [0.2, 1.485, 3.5]                                                 # s:2: (9 read as 4, and 3) / 2
        np.testing.assert_allclose(seen['under'][0], pair)
        got, seen = run('week', seed=1, root=tmp, stop=ok, centre=c, more=more(1))          # the first seed's week: the same pulls
        np.testing.assert_allclose(seen['under'][0], pair)
        code[0] = 'sha256:000000000000'                                           # other code: no pair
        got, seen = run('week', seed=1, root=tmp, stop=ok, centre=c, more=more(1)); self.assertEqual(seen['under'], [None])
        code[0] = M.code_version()
        run('fit', seed=1, parameters=True, root=tmp, centre=c, more=more(1))               # the first seed begins the pair afresh
        self.assertEqual(set(rec()['seeds']), {'1'})
        got, seen = run('week', seed=1, root=tmp, stop=ok, centre=c, more=more(1)); self.assertEqual(seen['under'], [None])
        # the pair's counts must be this run's: another count list, or a count not listed by either, finds no pair
        run('week', seed=2, parameters=True, root=tmp, stop=ok, centre=c, more=more(2))
        self.assertIsNone(Pm.under_pair('melbourne', key(), 'walk', ['s:0', 's:1'], tmp))
        self.assertIsNone(Pm.under_pair('melbourne', key(), 'walk', ['s:0', 's:1', 's:9'], tmp))
        self.assertIsNone(Pm.under_pair('melbourne', key(), 'walk', ['s:1', 's:0', 's:2'], tmp))
        self.assertIsNone(Pm.under_pair('melbourne', key(), 'ride', ['s:0', 's:1', 's:2'], tmp))
        np.testing.assert_allclose(Pm.under_pair('melbourne', key(), 'walk', ['s:0', 's:1', 's:2'], tmp), pair)

    def line_week(self, specs, under=None):
        """make_week on a straight path of 80 links, each 100 a weekday at scale one but for links 30 to 50 (2) and two
        others: link 5 lays 0.4 and link 40 1.5. `specs`: [(id, link, its count over the hours counted, the hours counted
        from midnight)]. Returns (bytes, summary, the pulls correct_days was handed)."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import counts as Cn
        from unittest import mock
        M = importlib.import_module('model')
        net = line_net(81); L = len(net.id)
        comps = [NS(key='walk.recreation', mode='walk', kind='cells', fixed=True, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24), daylight=0.5, weather='recreation')]
        ld = np.full((L, 2, 1), 50.0, np.float32); ld[30:51] = 1.0; ld[5] = 0.2; ld[40] = 0.75
        loads = {'walk.recreation': ld}; infos = {'walk.recreation': {'columns': ['day']}}
        walked = np.zeros(L, bool)
        inp = NS(net=net, profiles=lambda: {}, graph=lambda mode: A.Graph(net, mode, 'metric'), walked=walked, leisure=lambda: (walked, {'park': walked}))
        def site(sid, link, count, hours):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=sid, src='test-counts', mode='walk', name=f'{sid}, path', lon=float(net.mid[link, 0]), lat=0.0, on='path', period=['2026-11', '2026-11'],
                              asof='2026-11', days=[300, 60, 60], links=[(link, 1.0)], dist=0.0, way=None, dirs=None, line=None, sections=None, daily=None,
                              wd=np.where(np.arange(24) < hours, count / hours, np.nan), sa=np.full(24, np.nan), su=np.full(24, np.nan), we=None, junction=False)
            return s
        sites = [site(*x) for x in specs]; B = len(F.BAND_KEYS); n = len(sites)
        T = F.Table.__new__(F.Table)
        T.sites, T.fitted, T.comps, T.fixed, T.Hk = sites, [], comps, comps, {}
        T.hours = np.array([F.site_hours(s) for s in sites]).reshape(n, 3, 24); T.known = np.isfinite(T.hours)
        T.y = np.zeros((n, B)); T.H = np.zeros((n, B)); T.X = np.zeros((n, B, 0)); T.Hf, T.Xf = T.H, T.X
        T.xy = np.array([[s.lon, 0.0] for s in sites]).reshape(n, 2); T.daily_count = np.full(n, np.nan); T.age = np.zeros(n)
        pulls, cd = [], W.correct_days
        def spy(*a, **k): pulls.append(k.get('pull')); return cd(*a, **k)
        with mock.patch.object(W, 'correct_days', spy):
            out, idx_all, cls, summary = M.make_week('melbourne', 'walk', comps, loads, infos, inp, T, np.zeros((B, 0)), [None] * B, 'sum', [None] * n,
                                                     NS(index_of=lambda s: 2), 0, paths_src=None, refit='the test: classes of their own', under=under)[:4]
        return out, summary, pulls

    def test_the_week_takes_its_pulls_from_the_pair(self):
        """make_week given the pair's model under each count (`under`) takes each count's pull and whether it carries only
        itself from it, not from the seed's own loads; the report gives both."""
        import importlib
        M = importlib.import_module('model')
        out, summary, pulls = self.line_week([('a', 5, 300.0, 24), ('b', 40, 12.0, 24), ('c', 75, 300.0, 24)], under=np.array([1.5, 0.4, 100.0]))
        self.assertGreater(len(pulls), 1)                    # the seeds' mean: a 1.5, b 0.4 (its own loads 0.4 and 1.5)
        for p in pulls: np.testing.assert_allclose(p, [0.5, 0.0, 1.0])
        self.assertEqual([(c['name'], c['why'], c['modelAtScaleOne'], c['thisSeed']) for c in summary['countOnly']], [('b, path', M.ONLY_UNDER, 0.4, 1.5)])
        self.assertEqual(summary['pullFading']['counts'], [{'id': 'a', 'name': 'a, path', 'src': 'test-counts', 'modelAtScaleOne': 1.5, 'thisSeed': 0.4, 'pull': 0.5}])
        self.assertEqual(summary['pullFading']['modelUnder'], M.UNDER_PAIR)
        vb = W.volume_byte
        self.assertEqual(out[40, 0], vb(np.array([12.0]))[0]); self.assertEqual(out[40, 3] & 3, 3)  # b's link: its count, observed
        self.assertTrue((out[[39, 41], 0] == vb(np.array([2.0]))[0]).all())                       # round b: the model's alone
        self.assertEqual(out[5, 0], vb(np.array([300.0]))[0])                                    # a's own link: its count

    def test_the_pull_reads_the_whole_weekday_at_scale_one_not_the_hours_counted(self):
        """Mend 4, the review's P20 and P21: a count's pull, and whether it carries only itself, read from its links' whole
        weekday at scale one, not from the model over the hours it counted. b counted twelve hours of a link the model lays
        1.5 a weekday (0.75 in those hours): half its pull, and it does not carry only itself."""
        import importlib
        M = importlib.import_module('model')
        out, summary, pulls = self.line_week([('a', 5, 300.0, 24), ('b', 40, 6.0, 12), ('c', 75, 300.0, 24)])
        for p in pulls: np.testing.assert_allclose(p, [0.0, 0.5, 1.0])
        self.assertEqual([c['name'] for c in summary['countOnly']], ['a, path'])
        self.assertEqual(summary['pullFading']['modelUnder'], M.UNDER_OWN)
        self.assertEqual([(c['id'], c['modelAtScaleOne'], c['pull']) for c in summary['pullFading']['counts']], [('b', 1.5, 0.5)])

    def test_a_day_lent_by_another_days_counts_takes_the_pull(self):
        """Mend 4, the review's P7: a weekday count lends its correction to the weekend days it did not count, and what it
        lends takes its pull as its weekday does: the weekend's factor is the weekday's, and a count that pulls nothing
        lends nothing to the links round it."""
        net = line_net(41); G = A.Graph(net, 'walk', 'metric'); sites = [type('S', (), {'links': [(20, 1.0)]})()]
        pairs = W.reach(net, G, sites, [0]); one = np.ones(1)
        y3, pm3, pre3 = np.array([[200.0, np.nan, np.nan]]), np.full((1, 3), 100.0), np.full((40, 3), 100.0)
        for p in (1.0, 0.5, 0.0):
            f = W.correct_days(pairs, 40, sites, y3, pm3, one, one, pre3, pull=np.array([p]))[0]
            for d in (1, 2): np.testing.assert_allclose(f[:, d], f[:, 0], rtol=1e-12)
            self.assertAlmostEqual(f[20, 1], 2.0)
            if p == 0.0: self.assertTrue((np.delete(f, 20, axis=0) == 1.0).all())
            else: self.assertGreater(f[19, 1], 1.0)

    def test_the_model_under_a_count_is_its_weekday(self):
        """Mend 4, the review's P13: the model under a count is its links' weekday, not a weekend day's: a component whose
        Saturday is twice its weekday and Sunday half gives the weekday's figures."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        hw = np.stack([np.full(24, 1 / 24), np.full(24, 2 / 24), np.full(24, 0.5 / 24)])
        comps = [NS(key='walk.errands', mode='walk', kind='cells', fixed=False, tidal='both', hour_weights=lambda: hw)]
        ld = np.zeros((8, 2, 1), np.float32); ld[3] = 10.0; ld[5] = 30.0
        T = NS(sites=[NS(links=[(3, 0.5), (5, 0.5)]), NS(links=[(3, 1.0)])])
        got = M.site_day_one(T, comps, {'walk.errands': ld}, {'walk.errands': {'columns': ['day']}}, np.full((len(F.BAND_KEYS), 1), 3.0), {})
        np.testing.assert_allclose(got, [40.0, 20.0], rtol=1e-6)

    def test_the_nearest_crossing_is_a_walked_crossing_out_of_a_tunnel(self):
        """Mend 4, the review's R5 and R7: a riding count on a crossing left with no link says its crossing is walked by the
        nearest crossing out of a tunnel, not a crossing in a tunnel nearer it (R5) nor a link of another kind (R7)."""
        from modellib import counts as Cn
        grid = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})()
        def site():
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id='t:0:ride', src='com-transport-activity-counts', mode='ride', name='A St, crossing', lon=0.0, lat=0.0, on='crossing',
                              period=None, days=[1, 0, 0], links=[], dist=np.inf, way=None, wd=np.ones(24), sa=np.ones(24), su=np.ones(24))
            return s
        # a walked crossing in a tunnel 1 m off (link 100), a walked crossing out of it 20 m off (101)
        net = net_of([(-6.0, 1.0), (6.0, 1.0), (-6.0, 20.0), (6.0, 20.0)], [(0, 1), (2, 3)], ['crossing', 'crossing'])
        net.d[0, 1] |= N.TUNNEL
        S = [site()]; Cn.match(net, S, grid, graphs=None)
        self.assertEqual((S[0].links, S[0].none), ([], Cn.WALKED_WHY)); self.assertIn('link 0_0:101, 20.0 m', S[0].way)
        # a footpath 1 m off (100) and a ridden crossing 60 m off (101), beyond reach: no reason
        net = net_of([(-50.0, 1.0), (50.0, 1.0), (-6.0, 60.0), (6.0, 60.0)], [(0, 1), (2, 3)], ['footpath', 'crossing'])
        net.d[1, 1] |= N.RIDE
        S = [site()]; Cn.match(net, S, grid, graphs=None)
        self.assertEqual((S[0].links, getattr(S[0], 'none', None)), ([], None))

    def test_a_balanced_components_loads_are_keyed_by_the_count_of_unjoined_walks(self):
        """Mend 4, the review's X4: a balanced component's loads laid before round twelve counted the origins joining nothing
        are not read: its cache key carries the mark of that count, and an unbalanced component's does not."""
        from types import SimpleNamespace as NS
        from unittest import mock
        from modellib import loads as Ld
        class Keyed(Exception): pass
        def key_of(balanced):
            seen = []
            def digest(*a): seen.append(a); raise Keyed
            comp = NS(key='walk.centre', mode='walk', kind='cells', balanced=balanced, indoor=False, part=None, beta=1.0, describe=lambda: {'key': 'walk.centre'})
            with mock.patch.object(Ld, 'inputs_key', lambda inp, mode: 'inputs'), mock.patch.object(Ld, 'draws', lambda inp, c: 'draws'), \
                 mock.patch.object(Ld, 'mass_key', lambda inp, c: 'mass'), mock.patch.object(Ld, 'uses_paths', lambda c: False), mock.patch.object(Ld.N, 'digest', digest):
                with self.assertRaises(Keyed): Ld.load(NS(stamp=lambda: 'stamp'), comp)
            return seen[0]
        self.assertEqual(key_of(True)[-1], 'unjoined1'); self.assertNotIn('unjoined1', key_of(False))
        self.assertEqual(key_of(True)[:-1], key_of(False))

    def test_a_kept_section_with_no_link_within_two_metres_stops_the_run(self):
        """Mend 4, the review's first gap: a kept section whose way the extract holds but with no walking link along it
        within 2 m of its point left its count with no link, and the run went on. It stops before anything is laid, naming
        the section."""
        import importlib
        from modellib import counts as Cn
        M = importlib.import_module('model')
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make'); cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line')
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        os.makedirs(os.path.join(tmp, '.geo', 'melbourne', 'osm')); open(os.path.join(tmp, '.geo', 'melbourne', 'osm', 'layers.pkl'), 'wb').close()
        os.makedirs(os.path.join(tmp, 'shared', 'movement')); shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement'))
        line = np.array([[0.0, 0.0], [250.0, 0.0]])
        def go(tunnel):
            site = cs.site('com-pedestrian-hourly:9', on=None, src='com-pedestrian-hourly', name='Z, path', x=125.0, y=0.0,
                           sections={'sections': [{'way': 7, 'point': [125.0, 0.0]}], 'reason': 'r', 'judged': 'j'})
            def match(seen, net):
                def f(net_, sites, grid, graphs=None, streets=None, lines=None, ways=None):
                    Cn.kept_sections(net_, sites, grid, ways=ways); seen['links'] = [s.links for s in sites]
                    return sites
                return f
            more = [(M.Cn, 'load', lambda city: ([site], None)), (M.Cn, '@match', match), (M.Wy, 'section_ways', lambda city, ids, root=None: {7: (line, False, tunnel)})]
            return bp.fake_run('fit', root=tmp, more=more)
        got, seen = go(False)
        self.assertIsInstance(got, dict, got); self.assertEqual(len(seen['links'][0]), 1)
        got, seen = go(True)                                  # the way in a tunnel, the links along it not: none within 2 m
        self.assertEqual(seen['links'], [[]]); self.assertNotIn('fit', seen)
        self.assertIsInstance(got, SystemExit)
        self.assertIn('no walking link along its way within 2 m of its point: Z, path (com-pedestrian-hourly:9, way 7)', str(got))

    def test_the_fades_two_sizes_are_in_parameters_json(self):
        """Mend 4, the review's second gap: the fade's two sizes stand in parameters.json beside the correction's others."""
        from modellib import params as Pm
        c = Pm.choices()['correctionPull']
        self.assertEqual((c['fallback'], c['unit'], c['standing'], c['src']),
                         ({'from': W.PULL_FROM, 'full': W.PULL_FULL}, 'walks (or rides) a weekday at scale one', 'assumed', "the orchestrator's choice, 10 December 2026"))
        self.assertIn('PULL_FROM', c['note'])
        keys = list(Pm.choices())
        self.assertEqual(keys.index('correctionPull'), keys.index('correctionLimit') + 1)
        with open(self.pj, encoding='utf-8') as f: self.assertEqual(json.load(f)['model']['correctionPull'], c)

    def test_a_site_near_a_station_the_model_lacks_is_held_out_of_the_fit_and_the_knots(self):
        """The orchestrator's word after round fourteen: a site within reach (400 m) of an entrance of a station named in
        parameters.json's stationsMissing, by its point or any point of its count line, is held out of the fit and the knots
        ('near a station the model lacks'): its count includes riders of a station the model lacks (Parkville, Arden, Anzac,
        where the model laid a median of 0.37 of the count). It is tested as its own set and corrects the week as any count;
        a reason chosen before it stands."""
        from modellib import counts as Cn
        grid = type('G', (), {'fwd': staticmethod(lambda lon, lat: (lon, lat))})()
        def site(sid, x, y, mode='walk', line=None, src='test-counts'):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=sid, src=src, mode=mode, name=f'{sid}, path', lon=x, lat=y, on='path', period=['2026-11', '2026-11'], asof='2026-11',
                              days=[300, 60, 60], links=[(0, 1.0)], dist=0.0, way=None, wd=np.full(24, 50.0), sa=np.full(24, np.nan), su=np.full(24, np.nan), we=None)
            if line is not None: s.line = line
            return s
        stations = [{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 1000.0], [0.0, 900.0]]}, {'station': 'Q', 'reason': 'r', 'entrances': [[-1800.0, 5000.0]]}]
        S = [site('a', 1300.0, 0.0), site('b', 1500.0, 0.0, line=[[1390.0, 0.0], [1420.0, 0.0]]), site('c', 1401.0, 0.0), site('d', 1100.0, 0.0, 'ride'),
             site('e', 5000.0, -1801.0, src='com-transport-activity-counts'), site('f', 9000.0, 0.0), site('g', 1400.0, 0.0)]      # g: 400 m, within
        got = F.near_missing(S, stations, grid, 400.0)
        self.assertEqual([(r['id'], r['mode'], r['station'], r['metres']) for r in got],
                         [('a', 'walk', 'P', 300.0), ('b', 'walk', 'P', 390.0), ('d', 'ride', 'P', 100.0), ('e', 'walk', 'Q', 1.0), ('g', 'walk', 'P', 400.0)])
        xy = np.array([[s.lon, s.lat] for s in S])
        self.assertEqual(F.MISSING_WHY, 'near a station the model lacks')
        self.assertEqual([F.held_out(s, 'melbourne', p) for s, p in zip(S, xy)],
                         [F.MISSING_WHY, F.MISSING_WHY, None, F.MISSING_WHY, "a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting", None, F.MISSING_WHY])
        why, few, apart, fit = F.sets(S, xy, 'melbourne', np.zeros(1, bool), 'walk')
        self.assertEqual(fit.tolist(), [False, False, True, False, False, True, False])                # out of the fit, and so of the knots
        self.assertTrue(all(F.strength(s, 'melbourne', p, '2026-12') > 0 for s, p in zip(S, xy)))      # every count still corrects the week
        self.assertEqual(F.near_missing(S, [], grid, None), [])

    def test_the_stations_missing_stand_in_parameters_json(self):
        """parameters.json names Parkville, Arden and Anzac, with the orchestrator's reason, their entrances (the timetable's
        and their OpenStreetMap stop areas') and the reach; Town Hall and State Library, whose riders were at Flinders Street
        and Melbourne Central before the tunnel, are not there. A bake's record keeps the list."""
        from modellib import params as Pm
        stations, reach = Pm.stations_missing('melbourne', ROOT)
        why = 'opened 30 November 2025; no open patronage per station yet (S, 10 December 2026)'
        self.assertEqual([(s['station'], s['reason'], len(s['entrances'])) for s in stations], [('Parkville', why, 18), ('Arden', why, 3), ('Anzac', why, 17)])
        self.assertEqual(reach, 400)
        self.assertEqual(Pm.stations_missing('sydney', ROOT), ([], None))
        for s in stations:
            for lat, lon in s['entrances']: self.assertTrue(-37.84 < lat < -37.79 and 144.94 < lon < 144.98, (s['station'], lat, lon))
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement', 'parameters.json'))
        Pm.record('melbourne', {}, root=tmp, ends_at_doors=True)
        Pm.record_under('melbourne', 1, {'walk': [('s:0', 0.5)]}, {'network': 'n', 'city': 'c', 'code': 'x'}, tmp)
        self.assertEqual(Pm.stations_missing('melbourne', tmp), (stations, reach))

    def test_run_holds_out_the_sites_near_a_station_the_model_lacks(self):
        """run marks the sites near a station parameters.json says the model lacks before the knots are read, and its report
        names them."""
        import importlib
        from modellib import counts as Cn, params as Pm
        M = importlib.import_module('model')
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make'); cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line')
        near = cs.site('com-pedestrian-hourly:9', on=None, src='com-pedestrian-hourly', name='Z, path', x=125.0, y=0.0)
        far = cs.site('com-pedestrian-hourly:10', on=None, src='com-pedestrian-hourly', name='Y, path', x=900.0, y=0.0)
        def match(seen, net):
            def f(net_, sites, grid, graphs=None, streets=None, lines=None, ways=None): return sites
            return f
        more = [(M.Cn, 'load', lambda city: ([near, far], None)), (M.Cn, '@match', match),
                (Pm, 'stations_missing', lambda city, root=None: ([{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 100.0]]}], 400.0))]
        rep, seen = bp.fake_run('fit', more=more)
        self.assertEqual(rep['stationsMissing'], {'reach': 400.0, 'sensorWithin': 100.0, 'stations': ['P'], 'sites': [{'id': 'com-pedestrian-hourly:9', 'name': 'Z, path', 'mode': 'walk', 'station': 'P', 'metres': 25.0,
                                                                                               'sensor': 'com-pedestrian-hourly:9', 'heldWith': None}]})
        self.assertEqual(F.held_out(near, 'melbourne', np.zeros(2)), F.MISSING_WHY); self.assertIsNone(F.held_out(far, 'melbourne', np.zeros(2)))


class RoundFifteen(unittest.TestCase):
    """The orchestrator's six mends on the review of round fourteen (10 December 2026)."""

    def setUp(self):            # a test of a --parameters run writes only in a root of its own
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
        with open(self.pj, 'rb') as f: self.pj_bytes = f.read()

    def tearDown(self):
        with open(self.pj, 'rb') as f: self.assertEqual(f.read(), self.pj_bytes, "a test wrote the worktree's parameters.json")

    @staticmethod
    def station_inputs(marks, cls='rail', alight=500.0):
        """Three cells of 100 m along a footpath at north 0 (nodes 0 to 8, every 25 m from east 0 to 200, then 225 to 300 as
        nodes 13 to 16), a passage in a tunnel 30 m north of it (nodes 9 to 12, east 75 to 150, stepping up at node 3), jobs
        in the middle cell, and one stop of `cls` in it at (160, 10) setting down `alight` a weekday, its marked nodes `marks`."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        xy = [(25.0 * i, 0.0) for i in range(9)] + [(75.0 + 25.0 * i, 30.0) for i in range(4)] + [(225.0 + 25.0 * i, 0.0) for i in range(4)]
        ends_ = [(i, i + 1) for i in range(8)] + [(9, 10), (10, 11), (11, 12), (9, 3), (8, 13), (13, 14), (14, 15), (15, 16)]
        net = net_of(xy, ends_, ['footpath'] * 8 + ['path'] * 3 + ['steps'] + ['footpath'] * 4)
        net.d[8:11, 1] |= N.TUNNEL
        for m in marks: net.ntype[m] = 1 if cls == 'rail' else 2
        h, w = 1, 3
        arr = {'jobs': np.array([[0.0, 100.0, 0.0]]), 'shops': np.zeros((h, w)), 'food': np.zeros((h, w))}
        ends = NS(a=lambda n: arr.get(n, np.zeros((h, w))), has=lambda n: n in arr, n0=-50.0, x0=0.0, cell=100.0, h=h, w=w)
        inp = Ld.Inputs.__new__(Ld.Inputs)
        X, Y = np.meshgrid((np.arange(w) + 0.5) * 100.0, [0.0])
        inp.__dict__.update(city='melbourne', net=net, graphs={'walk': A.Graph(net, 'walk', 'metric')}, ends=ends, X=X, Y=Y, inner=np.ones((h, w), bool),
                            stops=NS(xy=np.array([[160.0, 10.0]]), cls=np.array([cls]), day=lambda what: np.array([alight if what == 'alight' else 300.0])),
                            _shop_visits=(5.0, 'five'), ends_at_doors=False)
        return inp

    def test_the_rate_counts_a_cell_and_its_stops_once(self):
        """Mend 1: a cell's jobs and its stop's people set down are two origins of one cell, which the rate's record counts once,
        as rate_faults reads it from the grids."""
        from modellib import loads as Ld
        ends = type('E', (), {'n0': 0.0, 'x0': 0.0, 'cell': 100.0, 'w': 3})()
        cells = Ld.cell_of(ends, np.array([[150.0, 50.0], [160.0, 10.0], [250.0, 50.0], [20.0, 20.0]]))
        self.assertEqual(cells.tolist(), [1, 1, 2, 0])
        r = Ld.rate_record(np.array([1.0, 1.0, 1.0, 0.5]), np.array([100.0, 500.0, 40.0, 7.0]), np.array([90.0, 400.0, 30.0, 5.0]), np.array([80.0, 300.0, 20.0, 4.0]), cells=cells)
        self.assertEqual((r['cells'], r['present'], r['sent'], r['laid']), (2, 640.0, 520.0, 400.0))

    def test_a_stations_marks_keep_their_joins_at_any_level(self):
        """Mend 2 (the review of round fourteen, finding 1): a station's marks are S's entrances placed from the map, and one
        in a public underpass is the station's way out; round fourteen's rule dropped every mark of Edmondson Park and Mount
        Kuring-gai, which fell back to nodes as a cell joins. A station's (or a wharf's) marks join at any level; a tram or bus
        stop's, a cell's and every other trip end's keep round fourteen's rule."""
        from modellib import loads as Ld, components as Cm
        p = np.array([[130.0, 32.0]])
        for among in (None, 'main', 'reached'):
            G = self.station_inputs([]).graph('walk')
            st = G.attach_marked(p, np.array([11, 6]), 400.0, k=12, fallback=dict(k=4, reach=60.0), among=among, any_level=True)
            self.assertEqual([int(n) for n in st[0][0] if n >= 0], [11, 6], among); self.assertEqual(float(st[1][0, 1]), 0.0)
            st = G.attach_marked(p, np.array([11, 6]), 40.0, k=4, fallback=dict(k=4, reach=60.0), among=among)
            self.assertEqual([int(n) for n in st[0][0] if n >= 0], [6], among)
        rail = self.station_inputs([11]); self.assertEqual(Ld.stop_joins(rail, 'rail', np.array([[160.0, 10.0]]))[0][0].tolist()[:2], [11, -1])
        tram = self.station_inputs([11], cls='tram'); got = Ld.stop_joins(tram, 'tram', np.array([[160.0, 10.0]]))[0][0]
        self.assertNotIn(11, got.tolist()); self.assertEqual(got.tolist(), tram.graph('walk').attach(np.array([[160.0, 10.0]]), k=4, reach=60.0)[0][0].tolist())
        self.assertIn('at any level', A.JOINS); self.assertIn('out of a tunnel', A.JOINS)          # in every load's cache key

    def test_a_sensor_is_held_out_whole(self):
        """Mend 5 (the review of round fourteen, the second message's finding 1): the reach cut Grattan Street's camera at
        Swanston Street in two, its lines at 399.94 m (in), 400.05 m and 400.22 m (out). A sensor is held out whole where any
        of its lines lies within the reach, each of its sites marked with the station of its nearest line; a site of no
        sensor is its own. A section of count lines matched as one site is held where any of its lines is."""
        from types import SimpleNamespace as NS
        grid = NS(fwd=lambda lon, lat: (lon, lat))
        def site(sid, x, sensor=None, mode='walk'):
            s = NS(id=sid, name=f'{sid}, path', mode=mode, lon=x, lat=0.0)
            if sensor: s.sensor = sensor
            return s
        stations = [{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 0.0]]}, {'station': 'Q', 'reason': 'r', 'entrances': [[0.0, 5000.0]]}]
        S = [site('x1', 399.94, 'X', 'ride'), site('x2', 400.05, 'X'), site('x3', 400.22, 'X', 'ride'), site('y', 400.05, 'Y'), site('z', 400.05),
             site('q1', 4900.0, 'W'), site('q2', 4300.0, 'W')]
        got = F.near_missing(S, stations, grid, 400.0)
        self.assertEqual([(r['id'], r['station'], r['metres'], r['sensor'], r['heldWith']) for r in got],
                         [('x1', 'P', 399.9, 'X', None), ('x2', 'P', 400.1, 'X', 'x1'), ('x3', 'P', 400.2, 'X', 'x1'), ('q1', 'Q', 100.0, 'W', None)])
        self.assertEqual([getattr(s, 'missing', None) for s in S], ['P', 'P', 'P', None, None, 'Q', None])          # q2 lies 600 m from q1
        sec = [NS(id='x2+y', members=['y', 'x2']), NS(id='y'), NS(id='z', missing=None)]
        F.hold_sections(sec, got)
        self.assertEqual([getattr(s, 'missing', None) for s in sec], ['P', None, None])

    def test_grattan_streets_camera_is_held_out_whole(self):
        """Mend 5 on Melbourne's counts: count-lines.json gives each count line its sensor (the archive's SensorId), and
        sensor 11219, the camera at Grattan and Swanston Streets (twelve lines), is held out whole, its lines at 399.9, 400.0 and 400.2 m
        among them."""
        from modellib import counts as Cn, params as Pm
        from endslib.grid import Grid
        sites, _ = Cn.load('melbourne', ROOT)
        cam = [s for s in sites if getattr(s, 'sensor', None) == 'com-transport-activity-counts:sensor:11219']
        self.assertEqual(sorted({s.id.split(':')[1] for s in cam}), [str(i) for i in range(59658, 59670)])
        self.assertFalse(any(hasattr(s, 'sensor') for s in sites if s.src != 'com-transport-activity-counts'))
        stations, reach = Pm.stations_missing('melbourne', ROOT)
        got = {r['id']: r for r in F.near_missing(sites, stations, Grid('melbourne'), reach)}
        self.assertTrue(all(s.id in got and s.missing == 'Parkville' for s in cam))
        self.assertEqual([got[f'com-transport-activity-counts:{i}'].get('metres') for i in ('59667:ride', '59669:walk', '59668:ride')], [399.9, 400.0, 400.2])
        # the orchestrator's word on round fifteen: sensor 10720 counted Grattan Street's paths and, 1.5 km off, Countline 1
        # (55532), another place, judged on its own; Abbotsford Street's east crossing (405 and 407 m) is held with its camera
        self.assertTrue(all(f'com-transport-activity-counts:{i}' in got for i in ('61216:walk', '61217:walk', '59441:walk', '59441:ride')))
        self.assertFalse([i for i in got if ':55532:' in i])
        self.assertEqual({got['com-transport-activity-counts:59441:walk']['station'], got['com-transport-activity-counts:59441:walk']['heldWith'] is not None}, {'Arden', True})

    def test_run_holds_out_a_section_where_any_of_its_lines_is_near(self):
        """Mend 5 in run: the lines are measured as loaded, each by its own point, before matching joins them into sections;
        a section whose first line lies beyond the reach and another within it is held out."""
        import importlib
        from modellib import params as Pm
        M = importlib.import_module('model')
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make'); cs = CountSections('test_a_count_line_takes_the_links_crossing_its_own_line')
        far = cs.site('com-pedestrian-hourly:10', on=None, src='com-pedestrian-hourly', name='Y, path', x=900.0, y=0.0)
        near = cs.site('com-pedestrian-hourly:9', on=None, src='com-pedestrian-hourly', name='Y, path', x=125.0, y=0.0)
        def match(seen, net):
            def f(net_, sites, grid, graphs=None, streets=None, lines=None, ways=None):
                far.members = [far.id, near.id]; return [far]
            return f
        more = [(M.Cn, 'load', lambda city: ([far, near], None)), (M.Cn, '@match', match),
                (Pm, 'stations_missing', lambda city, root=None: ([{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 100.0]]}], 400.0))]
        rep, seen = bp.fake_run('fit', more=more)
        self.assertEqual([r['id'] for r in rep['stationsMissing']['sites']], ['com-pedestrian-hourly:9'])
        self.assertEqual(F.held_out(far, 'melbourne', np.zeros(2)), F.MISSING_WHY)

    @staticmethod
    def scratch_tree():
        """A copy of tools/ and shared/ in a folder of its own, for changing the code and the inputs the pair's key reads."""
        tmp = tempfile.mkdtemp()
        shutil.copytree(os.path.join(ROOT, 'tools'), os.path.join(tmp, 'tools'), ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'traces'))
        shutil.copytree(os.path.join(ROOT, 'shared'), os.path.join(tmp, 'shared'))
        return tmp

    def test_the_pairs_key_reads_the_code_not_its_text(self):
        """Mend 3 (the review of round fourteen, finding 3): round fourteen's digest of model.py's and modellib's bytes changed
        with a comment, a blank line, a docstring's word, a stray file or a parameters.json line's words, and missed the C the
        model compiles, the grid, the tiles' reader. The code is now read as each module's syntax tree without docstrings
        and without a parameters.json line's words, over the modules the run imports and the C it compiles. Each of the
        reviewer's six changes that cannot change a result leaves the key alone; a change of code in each file a run reads
        changes it."""
        import importlib
        M = importlib.import_module('model')
        tmp = self.scratch_tree(); self.addCleanup(shutil.rmtree, tmp); here = os.path.join(tmp, 'tools', 'movement'); base = M.code_version(here)
        self.assertEqual(base, M.code_version())                                     # the copy reads as the worktree
        def change(rel, how):
            p = os.path.join(tmp, 'tools', rel); old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
            with open(p, 'w', encoding='utf-8') as f: f.write(how(old))
            try: return M.code_version(here)
            finally:
                if old is None: os.remove(p)
                else:
                    with open(p, 'w', encoding='utf-8') as f: f.write(old)
        same = [('movement/modellib/week.py', lambda s: s + '\n# a remark\n'), ('movement/model.py', lambda s: s + '\n'),
                ('movement/modellib/report.py', lambda s: s.replace('"""', '""" ', 1)), ('movement/modellib/notes_scratch.py', lambda s: '# a note left in the folder\n'),
                ('movement/modellib/params.py', lambda s: s.replace("the orchestrator's choice, 10 December 2026", "the orchestrator's choice of 10 December 2026", 1)),
                ('movement/tests/test_model.py', lambda s: s + '\n# a remark\n'), ('movement/modellib/_accum.c', lambda s: s + '\n/* a remark */\n// another\n')]
        for rel, how in same: self.assertEqual(change(rel, how), base, rel)
        moved = [('movement/model.py', lambda s: s.replace('CLEAR_OF_ONE = 1.25', 'CLEAR_OF_ONE = 1.3', 1)),
                 ('movement/modellib/week.py', lambda s: s + '\nX = 1\n'),
                 ('movement/modellib/_accum.c', lambda s: s.replace('z ^= z >> 31; return z;', 'z ^= z >> 32; return z;', 1)),
                 ('movement/endslib/grid.py', lambda s: s.replace('TILE = 1000', 'TILE = 1001', 1)),
                 ('bake/ptile.py', lambda s: s + '\nX = 1\n'), ('bake/codec.py', lambda s: s + '\nX = 1\n')]
        for rel, how in moved: self.assertNotEqual(change(rel, how), base, rel)
        files = [os.path.relpath(f, os.path.join(tmp, 'tools')) for f in M.code_files(here)]
        self.assertEqual(files, sorted(files))                                       # in one order whatever the folder's
        self.assertLessEqual({'movement/model.py', 'movement/modellib/loads.py', 'movement/modellib/params.py', 'movement/modellib/_accum.c',
                              'movement/endslib/grid.py', 'bake/ptile.py'}, set(files))
        self.assertFalse([f for f in files if '/tests/' in f or f.endswith('notes_scratch.py')])

    def test_the_pairs_key_reads_the_inputs(self):
        """Mend 3: the key adds the city's frame, the city's files in shared/movement the run reads and parameters.json's
        settings, each by its content: a change to any changes the key, a change of layout does not, and nor does a record
        the pair writes (the decays, the figure, the pulls, the choices)."""
        import importlib
        M = importlib.import_module('model')
        tmp = self.scratch_tree(); self.addCleanup(shutil.rmtree, tmp); base = M.inputs_version('melbourne', tmp)
        self.assertEqual(base, M.inputs_version('melbourne', ROOT)); self.assertNotEqual(base, M.inputs_version('sydney', tmp))
        def change(rel, how):
            p = os.path.join(tmp, 'shared', rel); old = open(p, encoding='utf-8').read()
            d = json.loads(old); how(d)
            with open(p, 'w', encoding='utf-8') as f: json.dump(d, f, indent=3)
            try: return M.inputs_version('melbourne', tmp)
            finally:
                with open(p, 'w', encoding='utf-8') as f: f.write(old)
        self.assertEqual(change('movement/melbourne/counts.json', lambda d: None), base)                      # laid out anew, the same
        def site(d): d['sites'][0]['weekday'][12] = (d['sites'][0]['weekday'][12] or 0) + 1
        def first(key): return lambda d: d[key].__setitem__(next(iter(d[key])), None)
        moved = [('movement/melbourne/counts.json', site), ('movement/melbourne/count-sections.json', lambda d: d.__setitem__('by', 'x')),
                 ('movement/melbourne/count-lines.json', first('lines')), ('movement/melbourne/count-lines.json', first('sensors')),
                 ('movement/melbourne/classes.json', lambda d: d.__setitem__('reason', 'x')), ('movement/melbourne/totals.json', lambda d: d.__setitem__('x', 1)),
                 ('movement/melbourne/visitors.json', lambda d: d.__setitem__('x', 1)), ('movement/melbourne/ends.manifest.json', lambda d: d.__setitem__('x', 1)),
                 ('movement/parameters.json', lambda d: d['reach'].__setitem__('x', 1)),
                 ('movement/parameters.json', lambda d: d['model']['stationsMissing']['melbourne']['fallback'].__setitem__('reach', 300)),
                 ('cities/melbourne.json', lambda d: d['center'].__setitem__('lat', d['center']['lat'] + 1e-4))]
        for rel, how in moved: self.assertNotEqual(change(rel, how), base, rel)
        for k in ('stopDecay', 'sentenceFigure', 'routeNoise'):                       # the pair's and the code's records
            self.assertEqual(change('movement/parameters.json', lambda d: d['model'].__setitem__(k, {'melbourne': {'value': 9}})), base, k)
        self.assertEqual(change('movement/parameters.json', lambda d: d['model'].__setitem__('pullUnder', {'melbourne': {}})), base)

    def test_the_pair_is_matched_by_code_and_inputs(self):
        """Mend 3: a seed's figure and its pulls are recorded with the network, the city, the code and the inputs, and a
        second seed's join only a first recorded with all four (the review's U6 and G10)."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import params as Pm
        M = importlib.import_module('model')
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement', 'parameters.json'))
        inp = NS(net=NS(version='n', bake='c'), root=tmp)
        k = M.figure_bake(inp, 'melbourne')
        self.assertEqual(sorted(k), ['city', 'code', 'endsAtDoors', 'environment', 'geo', 'inputs', 'network']); self.assertEqual(k['inputs'], M.inputs_version('melbourne', tmp))
        other = dict(k, inputs='sha256:000000000000')
        Pm.record_seed('melbourne', 1, 1.5, k, tmp); self.assertEqual(sorted(Pm.record_seed('melbourne', 2, 1.6, other, tmp)), ['2'])
        Pm.record_under('melbourne', 1, {'walk': [('a', 0.5)]}, k, tmp)
        self.assertEqual(sorted(Pm.record_under('melbourne', 2, {'walk': [('a', 0.7)]}, other, tmp)), ['2'])
        self.assertIsNone(Pm.under_pair('melbourne', k, 'walk', ['a'], tmp))

    def pair_runs(self, kept=1.5):
        """order14's harness on model.run itself (TheBakesPieces.fake_run): a scratch parameters.json whose Melbourne keeps
        `kept` with no seeds or pulls recorded, and a run that writes through stand-ins for the tiles' writer. Returns
        (run(seed, stage, parameters, own, under, ids=None) -> (what run returned or raised, what it saw), the file's path)."""
        import importlib
        from modellib import write as Wr
        M = importlib.import_module('model')
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); P = json.load(open(self.pj))
        P['model']['sentenceFigure']['melbourne'] = {'value': kept}; P['model'].pop('pullUnder', None); json.dump(P, open(pj, 'w'), indent=1)

        def run(seed, stage, parameters, own, under, ids=None):
            more = [(M, 'site_day_one', lambda T_, cm, loads, infos, S, profiles: np.array(under, float)),
                    (Wr, '@write', lambda seen, net: lambda path, tiles, movement, procs=8: seen.setdefault('wrote', len(tiles)) and {'tiles': len(tiles)}),
                    (Wr, 'require', lambda proof: None)]
            return TheBakesPieces.fake_run(self, stage, seed=seed, parameters=parameters, centre=(own * 1000.0, 1000.0), root=tmp,
                                           stop=lambda *a, **k: None, more=more, ids=ids, modes=('walk', 'ride'))
        return run, pj

    def test_a_pair_is_closed_once_it_is_written(self):
        """Mend 4 (the review of round fourteen, finding 2; order14.py's case 6): with the pair complete and written, seed 2 run
        again with --parameters judged again (1.5 to 1.6) and recorded new pulls, while both writes kept the old words and
        pulls. A write now marks the pair written (pullUnder's `written`), and seed 2 with --parameters on a written pair is
        refused before it fits, parameters.json as it was; to judge again both seeds run afresh, the first beginning a pair."""
        from modellib import params as Pm
        run, pj = self.pair_runs(kept=1.5)
        fig = lambda: json.load(open(pj))['model']['sentenceFigure']['melbourne']; pulls = lambda: json.load(open(pj))['model']['pullUnder']['melbourne']
        u1, u2 = [0.4, 1.2, 3.0], [0.9, 1.6, 3.2]
        rep, seen = run(1, 'fit', True, 1.60, u1); self.assertNotIn('written', pulls())
        writes = []
        for seed, par, own, u in ((2, True, 1.50, u2), (1, False, 1.60, u1)):           # seed 2 judges and writes; seed 1 is written
            rep, seen = run(seed, 'all', par, own, u)
            self.assertIn('wrote', seen, seed); writes.append((rep['modes']['walk']['centreRate']['written'], seen['under'][0]))
        self.assertEqual((fig()['value'], pulls()['written']), (1.5, [1, 2]))
        before = open(pj).read()
        got, seen = run(2, 'all', True, 1.62, [1.8, 0.2, 3.2])                          # seed 2 again: refused, before the fit
        self.assertIsInstance(got, SystemExit); self.assertIn('the pair is written (seeds 1 and 2)', str(got)); self.assertIn('run both seeds afresh', str(got))
        self.assertNotIn('fit', seen); self.assertEqual(open(pj).read(), before)
        got, seen = run(2, 'fit', True, 1.62, [1.8, 0.2, 3.2]); self.assertIsInstance(got, SystemExit); self.assertEqual(open(pj).read(), before)
        rep, seen = run(2, 'all', False, 1.62, u2); self.assertIn('wrote', seen)                    # a write without --parameters still goes
        pair = Pm.under_pair('melbourne', {k: pulls()['seeds']['1'][k] for k in ('network', 'city', 'code', 'inputs')}, 'walk', ['s:0', 's:1', 's:2'], os.path.dirname(os.path.dirname(os.path.dirname(pj))))
        for words, under in writes + [(rep['modes']['walk']['centreRate']['written'], seen['under'][0])]:     # every write holds what the file holds
            self.assertEqual(words, fig()['value']); np.testing.assert_allclose(under, pair)
        rep, seen = run(1, 'fit', True, 1.62, u1); self.assertNotIn('written', pulls())       # seed 1 begins a pair afresh: open again
        rep, seen = run(2, 'fit', True, 1.70, u2)
        self.assertTrue(rep['modes']['walk']['centreRate']['judged']); self.assertEqual(fig()['value'], 1.7)

    def test_the_second_seed_records_its_figure_and_pulls_together(self):
        """Mend 4 (order14.py's case 10): with the counts changed between the seeds, seed 2 judged and moved the kept figure
        on two lists of counts, then stopped for want of the pulls' pair, parameters.json moved and nothing written. Seed 2
        now records its figure and its pulls after its fit and only where seed 1's model under the counts is recorded for
        these very counts; else it stops, parameters.json as it was, at any stage."""
        run, pj = self.pair_runs(kept=1.5)
        fig = lambda: json.load(open(pj))['model']['sentenceFigure']['melbourne']
        rep, seen = run(1, 'fit', True, 1.479, [0.4, 1.2, 3.0])
        before = open(pj).read()
        for stage in ('fit', 'all'):
            got, seen = run(2, stage, True, 1.70, [0.9, 1.6, 3.2], ids=['s:0', 's:1', 's:3'])
            self.assertIsInstance(got, SystemExit, stage); self.assertIn('records its figure and its pulls together or neither', str(got))
            self.assertIn('fit', seen); self.assertNotIn('under', seen); self.assertEqual(open(pj).read(), before, stage)
        self.assertEqual((fig()['value'], set(fig()['seeds'])), (1.5, {'1'}))
        rep, seen = run(2, 'all', True, 1.70, [0.9, 1.6, 3.2])                          # the same counts: it judges and writes
        self.assertEqual((rep['modes']['walk']['centreRate']['judged'], fig()['value'], set(fig()['seeds'])), (True, 1.6, {'1', '2'})); self.assertIn('wrote', seen)

    def test_a_node_is_the_streets_by_a_link_of_its_own_mode(self):
        """The review's survivors J2 and J6 (round fourteen's mend 1): a node is the street's for a mode only by a link of that
        mode out of a tunnel, and the pool asked for no piece (every ride's join, a walk's with the joins rule off) hands back
        the nodes its tree was built on. A 3 x 3 grid of footpaths 50 m apart: the middle node's walking links all run in a
        tunnel, and its fourth, to node 5, is a riding link alone, out of the tunnel."""
        net = grid_net(n=3); a, b = net.a, net.b
        mid = (a == 4) | (b == 4); ride = (a == 4) & (b == 5)
        net.d[mid & ~ride, 1] |= np.uint8(N.TUNNEL); net.d[ride, 1] = np.uint8(N.RIDE | N.SEALED)
        G = A.Graph(net, 'walk', 'metric')
        self.assertIn(4, G.nodes.tolist()); self.assertEqual(G.ends.tolist(), [0, 1, 2, 3, 5, 6, 7, 8])      # J2: not by the riding link
        self.assertEqual(int(G.attach(np.array([[100.0, 52.0]]), k=1, reach=10.0)[0][0, 0]), 5)              # J6: node 5, not the pool's 5th node
        self.assertEqual(int(G.nearest(np.array([[100.0, 98.0]]), 1, 10.0)[0][0, 0]), 8)
        self.assertEqual(int(G.attach(np.array([[52.0, 50.0]]), k=1, reach=10.0, far=60.0)[0][0, 0]), 5)     # the tunnel's node is passed by
        Gr = A.Graph(net, 'ride', 'metric'); self.assertEqual(Gr.ends.tolist(), [4, 5])                        # the riding link's own nodes

    def test_two_counts_of_one_id_are_not_recorded(self):
        """The review's survivor U13: a count's pull is recorded by its id, so a mode with two counts of one id stops."""
        from modellib import params as Pm
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement', 'parameters.json')); before = open(os.path.join(tmp, 'shared', 'movement', 'parameters.json')).read()
        k = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'}
        with self.assertRaises(SystemExit) as e: Pm.record_under('melbourne', 1, {'walk': [('a', 1.0), ('b', 2.0), ('a', 3.0)]}, k, tmp)
        self.assertIn('two walk counts share an id', str(e.exception)); self.assertEqual(open(os.path.join(tmp, 'shared', 'movement', 'parameters.json')).read(), before)
    def test_the_reach_is_read_from_parameters_json(self):
        """The review's survivor N8: the reach is parameters.json's, not 400 whatever it says."""
        from modellib import params as Pm
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        P = json.load(open(self.pj)); P['model']['stationsMissing']['melbourne']['fallback']['reach'] = 250
        with open(os.path.join(tmp, 'shared', 'movement', 'parameters.json'), 'w') as f: json.dump(P, f)
        self.assertEqual(Pm.stations_missing('melbourne', tmp)[1], 250)

    def test_the_walks_about_a_centre_from_the_stops_are_laid_afresh(self):
        """Mend 1's cache key (this round's survivor S4): the walks about a centre laid under another rule for the people the
        stops set down are not read: the key of a component whose origins are the centre's carries the rule (round sixteen's:
        where their walks from the stop end), another's does not."""
        from types import SimpleNamespace as NS
        from unittest import mock
        from modellib import loads as Ld
        class Keyed(Exception): pass
        def key_of(origin):
            seen = []
            def digest(*a): seen.append(a); raise Keyed
            comp = NS(key='walk.centre', mode='walk', kind='cells', balanced=False, indoor=False, part=None, beta=1.0, origin=origin, describe=lambda: {'key': 'walk.centre'})
            with mock.patch.object(Ld, 'inputs_key', lambda inp, mode: 'inputs'), mock.patch.object(Ld, 'draws', lambda inp, c: 'draws'), \
                 mock.patch.object(Ld, 'mass_key', lambda inp, c: 'mass'), mock.patch.object(Ld, 'uses_paths', lambda c: False), mock.patch.object(Ld.N, 'digest', digest):
                with self.assertRaises(Keyed): Ld.load(NS(stamp=lambda: 'stamp'), comp)
            return seen[0]
        self.assertEqual(key_of('centre')[-1], Ld.SET_DOWN); self.assertNotIn(Ld.SET_DOWN, key_of('cells'))
        self.assertEqual(key_of('centre')[:-1], key_of('cells'))

    def test_a_sensor_counted_at_two_places_is_two_sites(self):
        """The orchestrator's word on round fifteen (10 December 2026): sensor 10720 counted Grattan Street's paths and, in the
        same month, Countline 1 1.5 km off, and holding a sensor whole held both. A sensor's line is held with it only within
        SENSOR_M (100 m) of one of its lines within the reach, measured between their points and count lines, and marked with
        that line's station (heldWith); a line farther off is another site, judged on its own place."""
        from types import SimpleNamespace as NS
        from modellib import params as Pm
        self.assertEqual(F.SENSOR_M, 100.0); self.assertEqual(Pm.choices()['heldSensorWithin']['fallback'], 100)
        grid = NS(fwd=lambda lon, lat: (lon, lat))
        def site(sid, x, sensor, line=None):
            s = NS(id=sid, name=f'{sid}, path', mode='walk', lon=x, lat=0.0, sensor=sensor)
            if line: s.line = line
            return s
        stations = [{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 0.0]]}, {'station': 'Q', 'reason': 'r', 'entrances': [[0.0, 5000.0]]}]
        S = [site('v1', 390.0, 'V'), site('v2', 480.0, 'V'), site('v3', 491.0, 'V'), site('v4', 1900.0, 'V'),
             site('v5', 600.0, 'V', line=[[600.0, 0.0], [490.0, 0.0]]), site('v6', 560.0, 'V', line=[[560.0, 0.0], [575.0, 0.0]]),
             site('u1', 300.0, 'U'), site('u2', 4800.0, 'U'), site('u3', 2500.0, 'U')]
        got = F.near_missing(S, stations, grid, 400.0)
        self.assertEqual([(r['id'], r['station'], r['heldWith']) for r in got],
                         [('v1', 'P', None), ('v2', 'P', 'v1'), ('v5', 'P', 'v1'), ('u1', 'P', None), ('u2', 'Q', None)])
        self.assertEqual([getattr(s, 'missing', None) for s in S], ['P', 'P', None, None, 'P', None, 'P', 'Q', None])
        # a line within 100 m of a line held only with it is not held: the chain stops at the lines within reach
        S = [site('w1', 395.0, 'W'), site('w2', 480.0, 'W'), site('w3', 570.0, 'W')]
        self.assertEqual([r['id'] for r in F.near_missing(S, stations, grid, 400.0)], ['w1', 'w2'])
        # a line held with another takes that line's station, though another's entrance lies nearer it
        S = [site('t1', 395.0, 'T'), site('t2', 440.0, 'T')]
        two = [{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 0.0]]}, {'station': 'R', 'reason': 'r', 'entrances': [[0.0, 860.0]]}]
        self.assertEqual([(r['id'], r['station'], r['heldWith']) for r in F.near_missing(S, two, grid, 400.0)], [('t1', 'P', None), ('t2', 'P', 't1')])


class RoundSixteen(unittest.TestCase):
    """The orchestrator's round sixteen (10 December 2026)."""

    def setUp(self):            # a test of a --parameters run writes only in a root of its own
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
        with open(self.pj, 'rb') as f: self.pj_bytes = f.read()

    def tearDown(self):
        with open(self.pj, 'rb') as f: self.assertEqual(f.read(), self.pj_bytes, "a test wrote the worktree's parameters.json")

    @staticmethod
    def stop_city(root, k=None, inner=None, w=10):
        """A grid of footpaths 400 m square (nodes every 50 m) in a frame of ten by ten cells of 100 m, jobs and residents in
        its cells, and four stops: two bus stops and a tram stop on the grid, and a bus stop at (950, 950), 778 m from the
        nearest node, beyond the 600 m a point steps to its nearest, which joins nothing."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        for c in ('sydney', 'melbourne'):
            os.makedirs(os.path.join(root, 'shared', 'movement', c), exist_ok=True)
            with open(os.path.join(root, 'shared', 'movement', c, 'totals.json'), 'w') as f: f.write('{"areas": []}')
        h = 10; rng = np.random.default_rng(16)
        jobs = np.zeros((h, w)); jobs[:4, :4] = rng.integers(10, 300, (4, 4)); res = np.zeros((h, w)); res[:4, :4] = rng.integers(0, 200, (4, 4)); res[9, 9] = 30.0
        arr = {'jobs': jobs, 'residents': res, 'shops': np.zeros((h, w)), 'food': np.zeros((h, w))}
        ends = NS(a=lambda n: arr.get(n, np.zeros((h, w))), has=lambda n: n in arr, n0=0.0, x0=0.0, cell=100.0, h=h, w=w, stamp=lambda: ['stops'])
        inp = Ld.Inputs.__new__(Ld.Inputs)
        X, Y = np.meshgrid((np.arange(w) + 0.5) * 100.0, (np.arange(h) + 0.5) * 100.0)
        net = grid_net(n=9, step=50.0)
        stops = NS(xy=np.array([[160.0, 140.0], [260.0, 330.0], [40.0, 260.0], [950.0, 950.0]]), cls=np.array(['bus', 'bus', 'tram', 'bus']),
                   day=lambda what: np.array([500.0, 300.0, 200.0, 70.0]) if what == 'alight' else np.ones(4))
        inp.__dict__.update(city='sydney', root=root, box=None, inner_xy=None, procs=1, net=net, graphs={}, ends=ends, stops=stops, X=X, Y=Y,
                            inner=np.ones((h, w), bool) if inner is None else inner, outer=np.ones((h, w), bool), seed=1, k=k or {'walk.bus': 2, 'walk.tram': 1},
                            ends_at_doors=False, _shop_visits=(5.0, 'five'))
        return inp

    def walks(self, inp):
        from modellib import components as Cm
        comps = {c.key: c for c in Cm.components('sydney')}
        return {'bus': (comps['walk.bus'], 4.0), 'tram': (comps['walk.tram'], 3.0)}

    def test_a_stops_people_are_present_where_their_walks_from_the_stop_end(self):
        """Item 1: under round fifteen's mend 1 the people a stop sets down left by its doors twice, on their walk from the train
        and again on their walks about a centre (Flinders Street: 70% more at its doors). A person set down is present where
        they go: a stop's people are placed in the cells where its walks from the stop end, in the shares those walks are laid
        in (each draw's, a k-th of them on each), and begin their walks about a centre there. A stop whose walks join nothing
        keeps its people in its own cell."""
        from modellib import loads as Ld
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = self.stop_city(root)
        with self.assertRaises(SystemExit) as e: inp.set_down()
        self.assertIn('stop_walks', str(e.exception))
        inp.stop_walks = self.walks(inp)
        got = inp.set_down()
        self.assertAlmostEqual(float(got.sum()), 1070.0, 6)                       # every person set down is present somewhere
        self.assertAlmostEqual(float(got[9, 9]), 70.0, 9)                         # the stop joining nothing keeps its own
        G = inp.graph('walk')
        wants = []
        for i, (cls, a) in enumerate((('bus', 500.0), ('bus', 300.0), ('tram', 200.0))):
            comp, beta = inp.stop_walks[cls]
            D_xy, D, D_att = Ld.destinations(inp, comp, G); xy = inp.stops.xy[i:i + 1]
            _, st = A.run(G, xy, Ld.stop_joins(inp, comp.cls, xy), np.array([[a]]), D_xy, D_att, D, [dict(o=0, d=0, beta=beta, reach=comp.reach)], procs=1,
                          seed=1, group=Ld.draw_group(comp), draws=inp.k[comp.key], arrivals=True)
            r = (D_xy[:, 1] // 100).astype(int); c = (D_xy[:, 0] // 100).astype(int)
            wants.append(np.zeros((10, 10))); np.add.at(wants[-1], (r, c), st['arrive'][0])     # where run lays each stop's walks from the stop
        far = np.zeros((10, 10)); far[9, 9] = 70.0
        np.testing.assert_allclose(got, sum(wants) + far, rtol=2e-6, atol=1e-6)
        self.assertGreater(int((got[:4, :4] > 0).sum()), 8)                       # spread over the cells, not at the stops
        self.assertEqual(inp.set_down_rec, {'bus': {'stops': 3, 'setDown': 870.0, 'atTheStop': 70.0}, 'tram': {'stops': 1, 'setDown': 200.0, 'atTheStop': 0.0}})
        # the people present: a cell's jobs, the people set down who go there, and its visits
        np.testing.assert_allclose(inp.centre_mass(), inp.ends.a('jobs') + got)
        # a stop outside the cells of the run keeps its people in its own cell
        inner = np.ones((10, 10), bool); inner[1, 1] = False
        out = self.stop_city(root, inner=inner); out.stop_walks = self.walks(out)
        mine = np.zeros((10, 10)); mine[1, 1] = 500.0
        np.testing.assert_allclose(out.set_down(), wants[1] + wants[2] + far + mine, rtol=2e-6, atol=1e-6)
        self.assertEqual(out.set_down_rec['bus'], {'stops': 2, 'setDown': 370.0, 'atTheStop': 70.0})

    def test_the_stops_shares_are_cached_by_what_they_rest_on(self):
        """Item 1: a stop's shares are read from the cache when nothing they rest on moved, and found afresh for another decay."""
        from unittest import mock
        from modellib import loads as Ld
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = self.stop_city(root); inp.stop_walks = self.walks(inp); first = inp.set_down()
        again = self.stop_city(root); again.stop_walks = self.walks(again)
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')): np.testing.assert_array_equal(again.set_down(), first)
        other = self.stop_city(root); w = self.walks(other); other.stop_walks = w | {'bus': (w['bus'][0], 2.0)}
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')), self.assertRaises(AssertionError): other.set_down()

    def test_the_walks_about_a_centre_begin_at_the_cells(self):
        """Item 1, in load: the walks about a centre's origins are the cells, the people set down among their people present;
        the rate's cells and people present agree with the grids' (rate_faults); the cache key carries the rule."""
        import importlib
        from modellib import loads as Ld, components as Cm
        M = importlib.import_module('model')
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = self.stop_city(root, k={'walk.bus': 2, 'walk.tram': 1, 'walk.centre': 1}); inp.stop_walks = self.walks(inp)
        inp.ends.a('food')[:4, :4] = 1.0
        inp._eat = (inp.ends.a('food'), 'one each'); inp._malls = (np.full((10, 10), -1), []); inp.codes, inp.cidx = np.array(['1']), np.zeros((10, 10), int)
        P = inp.present_within(); inp.centre_knots = {'least': float(P.min()) / 2, 'quartile': float(P.min()), 'sites': 1}     # every cell at the fitted scale
        comp = {c.key: c for c in Cm.components('sydney')}['walk.centre']
        L, info = Ld.load(inp, comp)
        m = np.where(inp.inner, inp.centre_mass(), 0)
        self.assertEqual(info['origins'], int((m > 0).sum())); self.assertAlmostEqual(info['mass'][0], float(m.sum()), 3)
        self.assertEqual(M.rate_faults(info['rate'], inp), [])
        self.assertFalse(hasattr(Ld, 'centre_origins'))
        self.assertTrue(Ld.SET_DOWN)

    def test_the_decays_are_found_before_the_people_set_down_are_placed(self):
        """Item 1: the people set down are placed by the stops' decays, so calibrations reads no component's mass that it does
        not calibrate (the walks about a centre's people present would need the decays it is finding), and run hands the
        stops' components and decays to the inputs before the knots and the loads."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        comps = {c.key: c for c in __import__('modellib.components', fromlist=['x']).components('melbourne')}
        self.assertTrue(M.calibrated(comps['walk.bus'])); self.assertTrue(M.calibrated(comps['walk.lunch']))
        self.assertFalse(M.calibrated(comps['walk.centre'])); self.assertFalse(M.calibrated(comps['walk.amenity']))
        def boom(*a, **k): raise AssertionError('read the mass of a component it does not calibrate')
        inp = NS(origin_mass=boom, centre_mass=boom)
        with unittest.mock.patch.object(M.Ld, 'mass_key', boom), unittest.mock.patch.object(M.Cm, 'parameters', lambda root=None: {}):
            self.assertEqual(M.calibrations(inp, [comps['walk.centre'], comps['walk.centre.one'], comps['walk.amenity']]), {})
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make')
        bus = NS(key='walk.bus', mode='walk', kind='stops', cls='bus', fixed=False, part=None, indoor=False, balanced=False, stroll=False, describe=lambda: {'key': 'walk.bus'})
        amen = NS(key='walk.amenity', mode='walk', kind='cells', fixed=False, part=None, indoor=False, balanced=False, stroll=False, describe=lambda: {'key': 'walk.amenity'})
        seen16 = {}
        def run_loads(inp, c, cal):
            seen16['walks'] = getattr(inp, 'stop_walks', None); raise SystemExit('stop')
        bp.fake_run('loads', more=[(M.Cm, 'components', lambda city: [bus, amen]), (M, 'calibrations', lambda inp, c: {'walk.bus': 3.5}), (M, 'run_loads', run_loads)])
        self.assertEqual(seen16['walks'], {'bus': (bus, 3.5)})

    def test_the_joins_rule_is_on_unless_turned_off_and_in_the_key(self):
        """Item 3 (the review of round fifteen, finding 2a): the joins rule's flag was off by default and outside the key, so a
        seed fitted with it paired with a seed run without it, and the pair was judged and written (order15's case 14). Every
        bake runs with it: it is on unless --no-ends-at-doors turns it off, and the key records it."""
        import argparse, importlib, inspect
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        self.assertIs(inspect.signature(M.run).parameters['ends_at_doors'].default, True)
        got = {}
        with unittest.mock.patch.object(M, 'run', lambda *a, **k: got.update(k)):
            for argv, want in ((['melbourne'], True), (['melbourne', '--ends-at-doors'], True), (['melbourne', '--no-ends-at-doors'], False)):
                with unittest.mock.patch.object(sys, 'argv', ['model.py'] + argv): M.main()
                self.assertIs(got['ends_at_doors'], want, argv)
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root); os.makedirs(os.path.join(root, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(root, 'shared', 'movement', 'parameters.json'))
        on, off = (M.figure_bake(NS(net=NS(version='n', bake='c'), root=root, ends_at_doors=e), 'melbourne') for e in (True, False))
        self.assertEqual((on['endsAtDoors'], off['endsAtDoors']), (True, False)); self.assertNotEqual(on, off)
        self.assertIn('the joins rule on', M.pair_words(on)); self.assertIn('the joins rule off', M.pair_words(off))
        # order15's case 14: seed 1 fitted with the rule, seed 2 with --parameters without it: refused before it fits
        run, pj = RoundFifteen.pair_runs(self, kept=1.5)
        rep, seen = run(1, 'fit', True, 1.479, [0.4, 1.2, 3.0])
        before = open(pj).read()
        got, seen = TheBakesPieces.fake_run(self, 'all', seed=2, parameters=True, centre=(1500.0, 1000.0), root=os.path.dirname(os.path.dirname(os.path.dirname(pj))),
                                            stop=lambda *a, **k: None, modes=('walk', 'ride'), ends_at_doors=False)
        self.assertIsInstance(got, SystemExit); self.assertIn('the joins rule off', str(got)); self.assertNotIn('fit', seen); self.assertEqual(open(pj).read(), before)

    def test_the_key_is_read_before_anything_the_run_reads(self):
        """Item 3 (finding 2b): seed 1 with --parameters, and every run without it, read the key in sentence_figure, after the
        loads and the fit, so a file changed during the run gave the record the changed file's key (late15.py). run reads the
        key before it reads the network, the trip ends or the counts, and records that key."""
        import importlib
        M = importlib.import_module('model')
        order = []
        real = M.pair_key
        def key(city, ends_at_doors, root=None): order.append('key'); return real(city, ends_at_doors, root)
        from types import SimpleNamespace as NS
        from modellib import trips as Tr
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make')
        rep, seen = bp.fake_run('fit', more=[(M, 'pair_key', key), (M.Cn, 'load', lambda city: order.append('counts') or ([], None)),
                                             (Tr, 'Ends', lambda city: order.append('ends') or NS(grid=NS(fwd=lambda lon, lat: (lon, lat))))])
        self.assertEqual(order, ['key', 'ends', 'counts']); self.assertIsInstance(rep, dict)

    @staticmethod
    def geo_tree(root, city='melbourne'):
        """The files of .geo a run reads, small, in a root of its own: the trip ends (grid.json, an array, an od matrix, a
        survey's table, the stops), the bake's layers, the extract, Overture's water, the councils' outlines and VISTA's
        records; and two it does not read (a cache in model/, a file of another tool)."""
        g = os.path.join(root, '.geo'); mv = os.path.join(g, city, 'movement')
        files = {f'{city}/movement/grid.json': '{"cell": 100}', f'{city}/movement/jobs.npy': 'a', f'{city}/movement/od_walk_500m.npz': 'b',
                 f'{city}/movement/journeys_walk_sa2.csv': 'c', f'{city}/movement/stops.npz': 'd', f'{city}/osm/layers.pkl': 'e',
                 f'{city}/osm/city.osm.pbf': 'f', f'{city}/overture/water.parquet': 'g', 'dl/ends/LGA_2021_AUST_GDA2020_SHP.zip': 'h',
                 'dl/ends/vista/trips_vista_2024_2025.csv': 'i', f'{city}/movement/model/loads/walk.x-1.npy': 'j', f'{city}/movement/fullness-kept.json': 'k'}
        for rel, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(g, rel)), exist_ok=True)
            with open(os.path.join(g, rel), 'w') as f: f.write(body)
        return g, files

    def test_the_key_reads_the_files_of_geo_by_their_content(self):
        """Item 3 (finding 2c): the trip ends' arrays and stops.npz (their manifests hold no hashes), layers.pkl, the extract
        and the water could change and the key stand. The key reads each file of .geo a run reads by its content, and the
        councils' outlines and VISTA's records with them: a change to any moves it; a file touched, a cache the run writes
        and a file it does not read leave it."""
        import importlib
        M = importlib.import_module('model')
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root); g, files = self.geo_tree(root)
        os.makedirs(os.path.join(root, 'shared', 'movement')); shutil.copy(self.pj, os.path.join(root, 'shared', 'movement', 'parameters.json'))
        base = M.geo_version('melbourne', root); self.assertTrue(base.startswith('sha256:'))
        self.assertNotEqual(base, M.geo_version('sydney', root))
        def change(rel, body):
            p = os.path.join(g, rel); old = open(p).read()
            with open(p, 'w') as f: f.write(body)
            try: return M.geo_version('melbourne', root)
            finally:
                with open(p, 'w') as f: f.write(old)
        for rel in files:
            moved = change(rel, files[rel] + 'x')
            if rel.endswith(('walk.x-1.npy', 'fullness-kept.json')): self.assertEqual(moved, base, rel)
            else: self.assertNotEqual(moved, base, rel)
        p = os.path.join(g, 'melbourne/osm/city.osm.pbf'); st = os.stat(p); os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 10))
        self.assertEqual(M.geo_version('melbourne', root), base)                          # touched, the same
        os.remove(os.path.join(g, 'melbourne/overture/water.parquet')); self.assertNotEqual(M.geo_version('melbourne', root), base)
        k = M.figure_bake(type('I', (), {'net': type('n', (), {'version': 'n', 'bake': 'c'})(), 'root': root, 'ends_at_doors': True})(), 'melbourne')
        self.assertEqual(k['geo'], M.geo_version('melbourne', root))

    def test_the_key_reads_the_environment(self):
        """Item 3 (finding 2d; survivor K5): NumPy's and SciPy's versions and the C compiler (assign.py takes CC) stood outside
        the key. The key records Python's, NumPy's and SciPy's versions and the compiler's own version string; and the code's
        digest reads the Python whose syntax trees it compares."""
        import importlib, platform, scipy, subprocess
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        base = M.environment()
        for part in (f'Python {platform.python_version()}', f'NumPy {np.__version__}', f'SciPy {scipy.__version__}'): self.assertIn(part, base)
        real = subprocess.run
        def cc(args, **kw):
            if args[1:] == ['--version']: return NS(stdout=f'{args[0]} version 99.1\nTarget: x\n', returncode=0)
            return real(args, **kw)
        with unittest.mock.patch.object(subprocess, 'run', cc), unittest.mock.patch.dict(os.environ, {'CC': 'gcc-99'}):
            self.assertIn('gcc-99: gcc-99 version 99.1', M.environment()); self.assertNotEqual(M.environment(), base)
        with unittest.mock.patch.object(platform, 'python_version', lambda: '3.99.0'): self.assertNotEqual(M.environment(), base)
        with unittest.mock.patch.object(np, '__version__', '9.9.9'): self.assertNotEqual(M.environment(), base)
        with unittest.mock.patch.object(scipy, '__version__', '9.9.9'): self.assertNotEqual(M.environment(), base)
        def none(args, **kw): raise FileNotFoundError(args[0])
        with unittest.mock.patch.object(subprocess, 'run', none): self.assertIn('no compiler', M.environment())
        code = M.code_version()
        with unittest.mock.patch.object(M, 'sys', NS(version_info=(3, 99, 0))): self.assertNotEqual(M.code_version(), code)      # K5
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root); os.makedirs(os.path.join(root, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(root, 'shared', 'movement', 'parameters.json'))
        self.assertEqual(M.figure_bake(NS(net=NS(version='n', bake='c'), root=root, ends_at_doors=True), 'melbourne')['environment'], base)

    def test_a_tram_or_bus_stops_mark_joins_only_out_of_a_tunnel(self):
        """Item 5, survivor L2: a tram or bus stop's mark joining at any level passed, the test reading attach_marked and not the
        class. stop_joins asks any level of a station's marks alone; a tram or bus stop's mark in a tunnel is passed by for the
        street, whichever rule joins the ends."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        for cls, mark, want in (('rail', 1, True), ('tram', 2, False), ('bus', 2, False)):
            for on in (False, True):
                seen = []
                G = NS(attach_marked=lambda xy, marked, reach, k=12, fallback=None, **kw: seen.append(kw) or 'joins')
                net = NS(ntype=np.array([0, mark, 0], np.uint8))
                inp = NS(graph=lambda mode: G, net=net, ends_at_doors=on)
                self.assertEqual(Ld.stop_joins(inp, cls, np.zeros((1, 2))), 'joins')
                self.assertIs(seen[0].get('any_level', False), want, (cls, on))
        for cls in ('tram', 'bus'):                          # and on a network: the stop's mark in the tunnel 22 m off is not its join
            inp = RoundFifteen.station_inputs([11], cls=cls)
            self.assertNotIn(11, Ld.stop_joins(inp, cls, np.array([[160.0, 10.0]]))[0][0].tolist(), cls)
        inp = RoundFifteen.station_inputs([11]); self.assertIn(11, Ld.stop_joins(inp, 'rail', np.array([[160.0, 10.0]]))[0][0].tolist())

    def test_sydneys_key_reads_melbournes_totals_and_a_module_text_is_words(self):
        """Item 5, survivors K14 and K16: Sydney borrows VISTA from Melbourne's totals.json, which its key must read; and a
        module's text named *_SRC or *_UNIT (the words of a parameters.json line) leaves the code's key alone, while a number
        beside it moves it."""
        import importlib
        M = importlib.import_module('model')
        tmp = RoundFifteen.scratch_tree(); self.addCleanup(shutil.rmtree, tmp)
        base = M.inputs_version('sydney', tmp); p = os.path.join(tmp, 'shared', 'movement', 'melbourne', 'totals.json'); d = json.load(open(p))
        d['x'] = 1; json.dump(d, open(p, 'w')); self.assertNotEqual(M.inputs_version('sydney', tmp), base)
        here = os.path.join(tmp, 'tools', 'movement'); code = M.code_version(here); q = os.path.join(here, 'modellib', 'params.py'); old = open(q).read()
        for a, b in (("FIGURE_SRC = (\"computed by workstream M", "FIGURE_SRC = (\"computed again by workstream M"),
                     ("FIGURE_UNIT = 'walks a day", "FIGURE_UNIT = 'short walks a day"), ("UNDER_SRC = (\"computed by", "UNDER_SRC = (\"made by")):
            self.assertEqual(old.count(a), 1, a)
            with open(q, 'w') as f: f.write(old.replace(a, b))
            self.assertEqual(M.code_version(here), code, a)
        with open(q, 'w') as f: f.write(old.replace('UNDER_CAP = ', 'UNDER_CAP = 1 + '))
        self.assertNotEqual(M.code_version(here), code)
        with open(q, 'w') as f: f.write(old)

    def test_a_write_marks_only_the_pair_of_its_own_key(self):
        """Item 5, survivor W6: mark_written's check of the bake's key against the seeds recorded could go and every test pass.
        A write on another key than the pair's recorded seeds is refused, the file as it was; on the pair's own it marks it."""
        from modellib import params as Pm
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement', 'parameters.json')); pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json')
        k = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y', 'geo': 'g', 'environment': 'e', 'endsAtDoors': True}
        for s in (1, 2): Pm.record_under('melbourne', s, {'walk': [('a', 0.5)]}, k, tmp)
        before = open(pj).read()
        for other in (dict(k, code='z'), dict(k, endsAtDoors=False), dict(k, geo='h')):
            with self.assertRaises(SystemExit): Pm.mark_written('melbourne', 1, other, tmp)
            self.assertEqual(open(pj).read(), before)
        self.assertFalse(Pm.pair_written('melbourne', tmp))
        Pm.mark_written('melbourne', 1, k, tmp); self.assertEqual(Pm.pair_written('melbourne', tmp), [1])

    def test_a_line_held_with_another_takes_the_nearest_lines_station(self):
        """Item 5, survivor H8: a line held with another took the farthest of its sensor's lines within 100 m and passed. Two
        of a sensor's lines lie within the reach of two stations, P's and R's, and a third beyond both lies 25 m from P's line
        and 45 m from R's: it is held with P's line, for P."""
        from types import SimpleNamespace as NS
        grid = NS(fwd=lambda lon, lat: (lon, lat))
        two = [{'station': 'P', 'reason': 'r', 'entrances': [[0.0, 0.0]]}, {'station': 'R', 'reason': 'r', 'entrances': [[0.0, 860.0]]}]
        S = [NS(id=i, name=f'{i}, path', mode='walk', lon=x, lat=0.0, sensor='V') for i, x in (('a', 395.0), ('b', 465.0), ('c', 420.0))]
        got = {r['id']: (r['station'], r['heldWith']) for r in F.near_missing(S, two, grid, 400.0)}
        self.assertEqual(got, {'a': ('P', None), 'b': ('R', None), 'c': ('P', 'a')})
        S[2].lon = 440.0                                      # now 45 m from P's line and 25 m from R's
        self.assertEqual({r['id']: (r['station'], r['heldWith']) for r in F.near_missing(S, two, grid, 400.0)}['c'], ('R', 'b'))


class RoundSeventeen(unittest.TestCase):
    """The orchestrator's round seventeen (10 December 2026): three small mends on the review of round sixteen."""

    def setUp(self):            # a test of a --parameters run writes only in a root of its own
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
        with open(self.pj, 'rb') as f: self.pj_bytes = f.read()

    def tearDown(self):
        with open(self.pj, 'rb') as f: self.assertEqual(f.read(), self.pj_bytes, "a test wrote the worktree's parameters.json")

    def geo_root(self, cities=('melbourne',)):
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        for c in cities: g, files = RoundSixteen.geo_tree(root, c)
        os.makedirs(os.path.join(root, 'shared', 'movement')); shutil.copy(self.pj, os.path.join(root, 'shared', 'movement', 'parameters.json'))
        return root, g

    def test_vistas_trips_alone_are_keyed_and_for_melbourne_alone(self):
        """Mend 1 (finding 2c): VISTA's folder was keyed whole, so a .DS_Store the Finder writes, a note or urls.txt refused a
        rerun. The key reads the files legs.py reads, each wave's trips_vista_YYYY_YYYY.csv, and only for Melbourne, whose run
        reads them; a folder is never keyed whole (survivor Q10 cannot arise)."""
        import importlib
        from modellib import legs as Lg
        M = importlib.import_module('model')
        root, g = self.geo_root(('melbourne', 'sydney')); v = os.path.join(g, 'dl', 'ends', 'vista')
        def put(name, body):
            with open(os.path.join(v, name), 'w') as f: f.write(body)
        for name, body in (('trips_vista_2023_2024.csv', 'w23'), ('trips_vista_2012_2020_lga_v1.csv', 'old'), ('urls.txt', 'u')): put(name, body)
        mel, syd = M.geo_version('melbourne', root), M.geo_version('sydney', root)
        for name, body in (('.DS_Store', 'x'), ('notes.md', 'a note'), ('urls.txt', 'u2'), ('trips_vista_2012_2020_lga_v1.csv', 'old2'),
                           ('person_vista_2024_2025.csv', 'p'), ('household_vista_2024_2025.csv', 'h')):
            put(name, body); self.assertEqual(M.geo_version('melbourne', root), mel, name); self.assertEqual(M.geo_version('sydney', root), syd, name)
        for name, body in (('trips_vista_2023_2024.csv', 'w23 again'), ('trips_vista_2025_2026.csv', 'w25')):
            put(name, body); now = M.geo_version('melbourne', root)
            self.assertNotEqual(now, mel, name); self.assertEqual(M.geo_version('sydney', root), syd, name); mel = now
        self.assertEqual([os.path.basename(p) for p in Lg.vista_files(v)], ['trips_vista_2023_2024.csv', 'trips_vista_2024_2025.csv', 'trips_vista_2025_2026.csv'])
        self.assertEqual(Lg.VISTA_CITIES, ('melbourne',))
        self.assertIsNone(M.file_digest(v))

    def test_each_city_keys_what_it_reads_whichever_city_it_belongs_to(self):
        """Mend 2 (finding 2b): Sydney's riding classes take their share on scooters from Melbourne's counts.json
        (scooter_shares), which Sydney's key did not read: tripling Melbourne's scooters moved Sydney's share from 0.039 to
        0.117 and left its key standing. Each city's key reads the files its run reads, whichever city they belong to, and
        no other city's."""
        import importlib
        M = importlib.import_module('model')
        tmp = RoundFifteen.scratch_tree(); self.addCleanup(shutil.rmtree, tmp)
        syd, mel = M.inputs_version('sydney', tmp), M.inputs_version('melbourne', tmp)
        p = os.path.join(tmp, 'shared', 'movement', 'melbourne', 'counts.json'); d = json.load(open(p)); share = M.scooter_shares(tmp)['all']
        for s in d['sites']:
            if s.get('scooters'): s['scooters']['weekday'] = [None if x is None else 3 * x for x in s['scooters'].get('weekday') or []]
        json.dump(d, open(p, 'w')); self.assertGreater(M.scooter_shares(tmp)['all'], 2 * share)
        self.assertNotEqual(M.inputs_version('sydney', tmp), syd); self.assertNotEqual(M.inputs_version('melbourne', tmp), mel)
        syd, mel = M.inputs_version('sydney', tmp), M.inputs_version('melbourne', tmp)
        for city, f, moves in (('melbourne', 'count-lines.json', 'melbourne'), ('melbourne', 'visitors.json', 'melbourne'), ('sydney', 'counts.json', 'sydney')):
            q = os.path.join(tmp, 'shared', 'movement', city, f); d = json.load(open(q)); d['x'] = 1; json.dump(d, open(q, 'w'))
            self.assertEqual(M.inputs_version('melbourne', tmp) != mel, moves == 'melbourne', (city, f))
            self.assertEqual(M.inputs_version('sydney', tmp) != syd, moves == 'sydney', (city, f))
            syd, mel = M.inputs_version('sydney', tmp), M.inputs_version('melbourne', tmp)

    def test_a_stops_shares_are_found_afresh_for_other_alightings(self):
        """Survivor S13: the shares' cache key could leave out the people set down and every test pass. A stop setting down
        twice the people is placed afresh, its people twice as many in each cell."""
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = RoundSixteen.stop_city(root); inp.stop_walks = RoundSixteen.walks(self, inp); first = inp.set_down()
        more = RoundSixteen.stop_city(root); more.stop_walks = RoundSixteen.walks(self, more)
        more.stops.day = lambda what: np.array([1000.0, 300.0, 200.0, 70.0]) if what == 'alight' else np.ones(4)
        one = RoundSixteen.stop_city(root); one.stop_walks = RoundSixteen.walks(self, one)
        one.stops.day = lambda what: np.array([500.0, 0.0, 0.0, 0.0]) if what == 'alight' else np.ones(4)
        got = more.set_down()
        self.assertAlmostEqual(float(got.sum()), 1570.0, 6)
        np.testing.assert_allclose(got - first, one.set_down(), rtol=1e-9, atol=1e-9)

    def test_the_placing_follows_the_decays_on_the_same_inputs(self):
        """Survivor S14: the placing kept on the inputs could stay whatever the decays became and every test pass. On the same
        inputs another decay places the people afresh, as inputs read anew would."""
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = RoundSixteen.stop_city(root); w = RoundSixteen.walks(self, inp); inp.stop_walks = w; first = inp.set_down().copy()
        inp.stop_walks = w | {'bus': (w['bus'][0], 1.0)}; again = inp.set_down()
        fresh = RoundSixteen.stop_city(root); fresh.stop_walks = w | {'bus': (w['bus'][0], 1.0)}
        np.testing.assert_array_equal(again, fresh.set_down()); self.assertFalse(np.allclose(again, first))

    def test_the_placing_on_a_frame_wider_than_it_is_high(self):
        """Survivor S17: a destination's cell numbered with the grid's height for its width passed on a square grid. On a frame
        twelve cells wide and ten high each stop's people lie where assign.run lays its walks."""
        from modellib import loads as Ld
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = RoundSixteen.stop_city(root, w=12); inp.stop_walks = RoundSixteen.walks(self, inp); got = inp.set_down()
        self.assertEqual(got.shape, (10, 12))
        G = inp.graph('walk'); want = np.zeros((10, 12)); want[9, 9] = 70.0
        for i, (cls, a) in enumerate((('bus', 500.0), ('bus', 300.0), ('tram', 200.0))):
            comp, beta = inp.stop_walks[cls]
            D_xy, D, D_att = Ld.destinations(inp, comp, G); xy = inp.stops.xy[i:i + 1]
            _, st = A.run(G, xy, Ld.stop_joins(inp, comp.cls, xy), np.array([[a]]), D_xy, D_att, D, [dict(o=0, d=0, beta=beta, reach=comp.reach)], procs=1,
                          seed=1, group=Ld.draw_group(comp), draws=inp.k[comp.key], arrivals=True)
            np.add.at(want, ((D_xy[:, 1] // 100).astype(int), (D_xy[:, 0] // 100).astype(int)), st['arrive'][0])
        np.testing.assert_allclose(got, want, rtol=2e-6, atol=1e-6)

    def test_the_placing_cuts_the_network_as_the_loads_do(self):
        """Survivor S20: the placing's walks could run without the margin load cuts a block's network by and every test pass,
        the test network being whole within any margin. Each draw of the placing runs at MARGIN_SPEED's least cost a metre,
        as load lays the walks, and the graph is given back as it was."""
        from modellib import loads as Ld
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        inp = RoundSixteen.stop_city(root); inp.stop_walks = RoundSixteen.walks(self, inp)
        G = inp.graph('walk'); G.fastest = 0.3; seen = []; real = Ld.A.run
        def spy(graph, *a, **k): seen.append(graph.fastest); return real(graph, *a, **k)
        with unittest.mock.patch.object(Ld.A, 'run', spy): inp.set_down()
        self.assertEqual(len(seen), 3); self.assertEqual(set(seen), {Ld.MARGIN_SPEED['walk']}); self.assertEqual(G.fastest, 0.3)

    def test_a_file_of_geo_changed_at_its_size_moves_the_key(self):
        """Survivor Q9: a file read by its size passed, the test's changes all changing the size. One byte changed in place,
        the size the same, moves the key."""
        import importlib
        M = importlib.import_module('model')
        root, g = self.geo_root(); base = M.geo_version('melbourne', root)
        for rel in ('melbourne/movement/jobs.npy', 'melbourne/movement/stops.npz', 'melbourne/osm/layers.pkl', 'dl/ends/vista/trips_vista_2024_2025.csv'):
            p = os.path.join(g, rel); old = open(p).read(); st = os.stat(p)
            with open(p, 'w') as f: f.write(chr(ord(old[0]) + 1) + old[1:])
            os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9)); self.assertEqual(os.path.getsize(p), st.st_size)
            self.assertNotEqual(M.geo_version('melbourne', root), base, rel)
            with open(p, 'w') as f: f.write(old)

    def test_each_citys_trip_ends_key_its_own(self):
        """Survivor Q16: .geo's key could list Melbourne's trip ends for every city and pass, the test reading Melbourne's. Each
        city's key moves with its own trip ends, a file changed or one more, and stands when the other city's change."""
        import importlib
        M = importlib.import_module('model')
        root, g = self.geo_root(('melbourne', 'sydney'))
        mel, syd = M.geo_version('melbourne', root), M.geo_version('sydney', root)
        for city in ('sydney', 'melbourne'):
            p = os.path.join(g, city, 'movement', 'jobs.npy')
            with open(p, 'w') as f: f.write('a changed')
            moved = {c: M.geo_version(c, root) != k for c, k in (('melbourne', mel), ('sydney', syd))}
            self.assertEqual(moved, {'melbourne': city == 'melbourne', 'sydney': city == 'sydney'}, city)
            with open(p, 'w') as f: f.write('a')
            q = os.path.join(g, city, 'movement', 'more.npy')
            with open(q, 'w') as f: f.write('one more')
            moved = {c: M.geo_version(c, root) != k for c, k in (('melbourne', mel), ('sydney', syd))}
            self.assertEqual(moved, {'melbourne': city == 'melbourne', 'sydney': city == 'sydney'}, (city, 'one more'))
            os.remove(q)


class RoundEighteen(unittest.TestCase):
    """The orchestrator's round eighteen (10 December 2026), on bake24: parameters.json keeps the contract, a run fails
    rather than write a file that breaks it, and a scale within 10% of its bound stands at it."""

    def setUp(self):            # a test of a run writes only in a root of its own
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
        with open(self.pj, 'rb') as f: self.pj_bytes = f.read()

    def tearDown(self):
        with open(self.pj, 'rb') as f: self.assertEqual(f.read(), self.pj_bytes, "a test wrote the worktree's parameters.json")

    def test_the_branchs_parameters_keep_the_contract(self):
        """Item 1: since 352158e model.stationsMissing.melbourne stood as a value whose standing is assumed, which the contract
        (shared/movement/parameters.ts, checkParameters) refuses, and with it validate.ts and the page's parameters(). The
        branch's file keeps every rule; the stations the model lacks are a choice, null, with why and the fallback the run
        uses, worded by the site's rules as the other choices are."""
        import re
        from modellib import params as Pm
        P = json.load(open(self.pj))
        self.assertEqual(Pm.contract_breaches(self.pj), [])
        e = P['model']['stationsMissing']['melbourne']
        self.assertIsNone(e['value']); self.assertEqual(e['standing'], 'assumed')
        self.assertEqual(sorted(e['fallback']), ['reach', 'stations']); self.assertEqual(e['fallback']['reach'], 400)
        self.assertEqual([s['station'] for s in e['fallback']['stations']], ['Parkville', 'Arden', 'Anzac'])
        for w in ('CC BY 4.0', 'ODbL 1.0', '19852950', '19855968', '19855916', 'location type 2', 'held out of the fit and the knots'): self.assertIn(w, e['why'])
        self.assertIsNone(re.search(r"\b(no|nobody|nothing|none|own)\b", e['why'], re.I), e['why'])
        self.assertLessEqual(len(re.findall(r'\bassum', e['why'], re.I)), 1)

    def test_the_stations_missing_are_read_as_the_contract_uses_a_value(self):
        """params.stations_missing reads the value where there is one and the fallback where the value is null, as the
        contract's `use` does: {stations, reach}; a city with neither, or with no station, holds none out."""
        from modellib import params as Pm
        P = json.load(open(self.pj)); tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        x, y = {'station': 'X', 'reason': 'r', 'entrances': [[-37.8, 144.9]]}, {'station': 'Y', 'reason': 's', 'entrances': [[-37.81, 144.95]]}
        def put(entry):
            P['model']['stationsMissing'] = {'melbourne': entry}
            with open(os.path.join(tmp, 'shared', 'movement', 'parameters.json'), 'w') as f: json.dump(P, f)
            return Pm.stations_missing('melbourne', tmp), Pm.stations_missing('sydney', tmp)
        base = {'unit': 'u', 'src': 's', 'why': 'w'}
        self.assertEqual(put(base | {'value': None, 'standing': 'assumed', 'fallback': {'stations': [x], 'reach': 250}}), (([x], 250), ([], None)))
        self.assertEqual(put(base | {'value': {'stations': [y], 'reach': 300}, 'standing': 'S'}), (([y], 300), ([], None)))
        self.assertEqual(put(base | {'value': None, 'standing': 'assumed', 'fallback': {'stations': [], 'reach': 250}}), (([], None), ([], None)))
        self.assertEqual((Pm.use({'value': 2, 'fallback': 3}), Pm.use({'value': None, 'fallback': 3}), Pm.use({'value': 0, 'fallback': 3}), Pm.use({'value': None})), (2, 3, 0, None))     # value ?? fallback ?? null
        self.assertEqual(put(base | {'value': {'stations': [y], 'reach': 300}, 'standing': 'S', 'fallback': {'stations': [x], 'reach': 250}}), (([y], 300), ([], None)))     # a file the contract refuses, read as use reads it

    def test_a_write_that_would_break_the_contract_is_refused(self):
        """Item 1: a run that writes parameters.json checks what it would write by the contract's rules and stops on a
        breach, the file left as it was; a write that keeps them goes ahead."""
        from modellib import params as Pm
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); shutil.copy(self.pj, pj); before = open(pj).read()
        with self.assertRaises(SystemExit) as e: Pm._entry(tmp, 'sentenceFigure', 'melbourne', {'value': 1.6, 'src': 's', 'standing': 'assumed'})
        self.assertIn('model.sentenceFigure.melbourne: a value whose standing is assumed must be null', str(e.exception))
        self.assertIn('breaks the contract', str(e.exception)); self.assertEqual(open(pj).read(), before)
        with self.assertRaises(SystemExit): Pm._entry(tmp, 'stationsMissing', 'melbourne', {'value': [{'station': 'P'}], 'reach': 400, 'src': 's', 'standing': 'assumed'})
        self.assertEqual(open(pj).read(), before)
        Pm._entry(tmp, 'sentenceFigure', 'melbourne', {'value': 1.6, 'src': 's', 'standing': 'computed'})
        self.assertEqual(json.load(open(pj))['model']['sentenceFigure']['melbourne'], {'value': 1.6, 'src': 's', 'standing': 'computed'})
        self.assertEqual(Pm.contract_breaches(pj), [])

    def test_a_run_that_writes_stops_on_a_parameters_file_that_breaks_the_contract(self):
        """Item 1: a run that writes (--parameters, or the write stage) stops before it reads anything where parameters.json
        breaks the contract, so a write cannot pass while its parameters file does not; a run that writes nothing goes on."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import trips as Tr
        M = importlib.import_module('model')
        from modellib import params as Pm
        P = json.load(open(self.pj)); P['model']['sentenceFigure']['melbourne']['standing'] = 'assumed'     # the kept figure as a value marked assumed
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); bad = os.path.join(tmp, 'parameters.json'); json.dump(P, open(bad, 'w'))
        key = M.pair_key
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make')
        for stage, parameters, seed, stops in (('all', False, 1, True), ('write', False, 1, True), ('fit', True, 1, True), ('all', True, 2, True), ('fit', False, 1, False), ('week', False, 3, False)):
            order = []
            rep, seen = bp.fake_run(stage, seed=seed, parameters=parameters, modes=('walk', 'ride') if stops else ('walk',), more=[(Pm, 'path_of', lambda root=None: bad), (M, 'pair_key', lambda city, e, root=None: order.append('key') or key(city, e, root)),
                                                                             (Tr, 'Ends', lambda city: order.append('ends') or NS(grid=NS(fwd=lambda lon, lat: (lon, lat))))])
            if stops:
                self.assertIsInstance(rep, SystemExit, (stage, parameters)); self.assertEqual(order, [], (stage, parameters))
                self.assertIn('model.sentenceFigure.melbourne: a value whose standing is assumed must be null', str(rep)); self.assertIn('breaks the contract', str(rep))
            else:
                self.assertEqual(order[:2], ['key', 'ends'], (stage, parameters)); self.assertNotIn('breaks the contract', str(rep))

    def test_a_scale_within_a_tenth_of_its_bound_stands_at_it(self):
        """Item 2: a form written by a scale a hair inside its bound let the seed decide it. On bake24 Melbourne's riding
        fitted work at x0.2517 and x0.2618 and recreation at x3.9962 and x3.9295, 0.1% to 4.7% inside a quarter and four,
        and the fitted form was written; at the bound, as on bake23, the model stood as laid. A scale within 10% of its bound
        (BOUND_EPS = log 1.1) stands at it: bake24's Melbourne riding is written as laid on both seeds, and every other form
        bake24 wrote stays (d31/bounds31.py)."""
        import re
        from types import SimpleNamespace as NS
        from modellib import params as Pm
        self.assertAlmostEqual(F.BOUND_EPS, np.log(1.1), 12)
        R = NS(fitted=[NS(kind='cells', key='ride.work'), NS(kind='cells', key='ride.errands'), NS(kind='cells', key='ride.recreation')])
        at = lambda s: F.at_bound(R, 'fit', F.scales(R, 'fit', s))
        self.assertEqual(at([0.2517, 1.1998, 3.9962]), ['ride.work', 'ride.recreation'])        # bake24, Melbourne, seed 1
        self.assertEqual(at([0.2618, 1.2012, 3.9295]), ['ride.work', 'ride.recreation'])        # seed 2
        self.assertEqual(at([0.5734, 2.6305, 4.0]), ['ride.recreation'])                       # Sydney, as before
        self.assertEqual(at([3.637, 0.2749, 1.0]), ['ride.work', 'ride.errands'])             # just inside the margin: 4/1.1 is 3.6364, 1.1 quarters 0.275
        self.assertEqual(at([3.63, 0.276, 0.274]), ['ride.recreation'])                        # the first two just outside it
        self.assertEqual(at([3.62, 0.277, 1.0]), [])
        W_ = NS(fitted=[NS(kind='cells', key='walk.amenity'), NS(kind='cells', key='walk.centre')])
        self.assertEqual(F.at_bound(W_, 'centre', F.scales(W_, 'centre', [2.764])), [])        # Melbourne's walks about a centre, x1.45 from four
        self.assertEqual(F.at_bound(W_, 'beside', F.scales(W_, 'beside', [4.0, 2.7015])), ['walk.amenity'])
        mel = {'laid': {'withinTwo': 19, 'rmsLog': 1.5074}, 'level': {'withinTwo': 17, 'rmsLog': 1.5599}, 'fit': {'withinTwo': 20, 'rmsLog': 1.4343}}
        self.assertEqual(F.choose(mel, {'laid': [], 'level': [], 'fit': at([0.2517, 1.1998, 3.9962])}), 'laid')
        self.assertEqual(F.choose(mel, {'laid': [], 'level': at([0.8498] * 3), 'fit': []}), 'fit')       # level, x0.85, is far inside
        c = Pm.choices()['fitEarnsItsPlace']
        self.assertIn('within a tenth of it', c['why']); self.assertIn('round eighteen', c['why']); self.assertIn('BOUND_EPS', c['src'])
        self.assertIsNone(re.search(r"\b(no|nobody|nothing|none|own)\b", c['why'], re.I)); self.assertLessEqual(len(re.findall(r'\bassum', c['why'], re.I)), 1)
        self.assertEqual(json.load(open(self.pj))['model']['fitEarnsItsPlace'], c)          # the branch's file says what the code does

    def test_a_citys_first_figure_waits_as_pending(self):
        """Item 1, found by the run's check: in a city without a kept figure the first seed's --parameters run recorded
        sentenceFigure as computed with a null value and neither why nor fallback, which the contract refuses. The figure
        waits for the second seed as the contract's pending value does: null, with why and fitBy; the second seed's run
        keeps it, computed, as before."""
        import re
        from modellib import params as Pm
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json')
        P = json.load(open(self.pj)); P['model']['sentenceFigure'].pop('melbourne'); json.dump(P, open(pj, 'w'))
        bake = {'network': 'test', 'city': 'test', 'code': 'sha256:000000000000'}
        Pm.record_seed('melbourne', 1, 1.46, bake, tmp)
        e = json.load(open(pj))['model']['sentenceFigure']['melbourne']
        self.assertEqual((e['value'], e['standing'], set(e['seeds'])), (None, 'pending', {'1'})); self.assertNotIn('fallback', e)
        self.assertIn('second seed', e['why']); self.assertIn('workstream M', e['fitBy']); self.assertEqual(Pm.contract_breaches(pj), [])
        self.assertIsNone(re.search(r"\b(no|nobody|nothing|none|own)\b", e['why'] + ' ' + e['fitBy'], re.I))
        self.assertIsNone(Pm.kept_figure('melbourne', tmp))
        Pm.record_seed('melbourne', 2, 1.54, bake, tmp, first=1)
        self.assertEqual(json.load(open(pj))['model']['sentenceFigure']['melbourne']['standing'], 'pending')
        Pm.record_figure('melbourne', 1.5, 1.5, bake | {'seeds': [1, 2]}, tmp)
        e = json.load(open(pj))['model']['sentenceFigure']['melbourne']
        self.assertEqual((e['value'], e['standing'], set(e['seeds'])), (1.5, 'computed', {'1', '2'})); self.assertNotIn('why', e); self.assertNotIn('fitBy', e)
        Pm.record_seed('melbourne', 1, 1.7, bake | {'code': 'sha256:111111111111'}, tmp)    # a kept figure stays computed under a new pair
        e = json.load(open(pj))['model']['sentenceFigure']['melbourne']
        self.assertEqual((e['value'], e['standing']), (1.5, 'computed')); self.assertNotIn('why', e)


def fwd_test(lon, lat):
    """A grid's (lon, lat) -> (x, y) for the tests: a hundred-thousandth of a degree a metre."""
    return np.asarray(lon, float) * 1e5, np.asarray(lat, float) * 1e5


def ptv_zip(path, parts):
    """Transport Victoria's GTFS schedule, small: a zip of folders, each with its google_transit.zip of stops.txt rows
    (stop_id, stop_name, stop_lat, stop_lon, location_type, parent_station, platform_code); the trains' two always."""
    import io, zipfile
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cols = ('stop_id', 'stop_name', 'stop_lat', 'stop_lon', 'location_type', 'parent_station', 'platform_code')
    with zipfile.ZipFile(path, 'w') as Z:
        for part, rows in ({'1': [], '2': []} | parts).items():
            b = io.BytesIO()
            with zipfile.ZipFile(b, 'w') as z: z.writestr('stops.txt', '\ufeff' + ','.join(cols) + '\n' + ''.join(','.join(str(r.get(c, '')) for c in cols) + '\n' for r in rows))
            Z.writestr(f'{part}/google_transit.zip', b.getvalue())


def osm_pbf(path, nodes, relations):
    """An extract, small: nodes {id: ((lon, lat), tags)}, relations {id: (members [(type, ref, role)], tags)}."""
    import osmium
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path): os.remove(path)
    w = osmium.SimpleWriter(path)
    for i, (ll, tags) in sorted(nodes.items()): w.add_node(osmium.osm.mutable.Node(id=i, location=ll, tags=tags, version=1))
    for i, (mem, tags) in sorted(relations.items()): w.add_relation(osmium.osm.mutable.Relation(id=i, members=mem, tags=tags, version=1))
    w.close()


class RoundNineteen(unittest.TestCase):
    """The orchestrator's round nineteen (11 December 2026), on the review of bake24 and round eighteen."""

    def setUp(self):
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); self.before = open(self.pj, 'rb').read()

    def tearDown(self):
        self.assertEqual(open(self.pj, 'rb').read(), self.before)          # the worktree's file is never written

    def root_with(self, how=None):
        """A root whose parameters.json is the branch's, changed by `how`, written as JSON text (ensure_ascii, as json.dump)."""
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        P = json.load(open(self.pj))
        if how: how(P)
        pj = os.path.join(tmp, 'shared', 'movement', 'parameters.json'); json.dump(P, open(pj, 'w'), indent=1); os.chmod(pj, 0o640)
        return tmp, pj

    def test_a_write_is_checked_by_validate_ts_before_it_is_put_in_place(self):
        """Item 3: the reviewer's inputs on which round eighteen's Python copy passed what the contract refuses (weather an
        object or a string, a rhythm's days null, rhythms a string, a src that is a byte-order mark), and one it refused that
        the contract keeps (a src that is U+0085). A write goes to a temporary file beside parameters.json, validate.ts reads
        it, and it is put in place only if it passes, with the file's mode; a refused write leaves the file and no other."""
        from modellib import params as Pm
        self.assertFalse(hasattr(Pm, 'breaches'))                         # one checker: the Python copy is gone
        good = {'value': 1.6, 'src': 's', 'standing': 'computed'}
        def rhythm_null(P): P['rhythms'][sorted(P['rhythms'])[0]] = None
        def bom(P): P['speed']['walk']['mean']['src'] = '﻿'
        for name, how in (('weather an object', lambda P: P.__setitem__('weather', {'0': P['weather'][0]})), ('weather a string', lambda P: P.__setitem__('weather', 'rain')),
                          ("a rhythm's days null", rhythm_null), ('rhythms a string', lambda P: P.__setitem__('rhythms', 'flat')), ('a src a byte-order mark', bom)):
            tmp, pj = self.root_with(how); before = open(pj, 'rb').read()
            with self.assertRaises(SystemExit, msg=name) as e: Pm._entry(tmp, 'sentenceFigure', 'melbourne', good)
            self.assertIn('breaks the contract: validate.ts', str(e.exception), name); self.assertEqual(open(pj, 'rb').read(), before, name)
            self.assertEqual(os.listdir(os.path.dirname(pj)), ['parameters.json'], name)
        self.assertIn('speed.walk.mean: no src', str(e.exception))
        tmp, pj = self.root_with(lambda P: P['speed']['walk']['mean'].__setitem__('src', '\x85'))
        Pm._entry(tmp, 'sentenceFigure', 'melbourne', good)
        self.assertEqual(json.load(open(pj))['model']['sentenceFigure']['melbourne'], good); self.assertEqual(os.stat(pj).st_mode & 0o777, 0o640)
        self.assertEqual(os.listdir(os.path.dirname(pj)), ['parameters.json']); self.assertEqual(Pm.contract_breaches(pj), [])

    def test_a_number_json_cannot_carry_is_never_written(self):
        """Item 3: record_seed with an infinite figure wrote "figure": Infinity, which JSON.parse refuses, and a NaN was
        stopped only because NaN is not equal to itself. The file is written with allow_nan off: the run stops and says so."""
        from modellib import params as Pm
        bake = {'network': 'test', 'city': 'test', 'code': 'sha256:000000000000'}
        for v in (float('inf'), float('-inf'), float('nan')):
            tmp, pj = self.root_with(); before = open(pj, 'rb').read()
            with self.assertRaises(SystemExit) as e: Pm.record_seed('melbourne', 1, v, bake, tmp)
            self.assertIn('a number JSON cannot carry', str(e.exception)); self.assertEqual(open(pj, 'rb').read(), before)
            self.assertEqual(os.listdir(os.path.dirname(pj)), ['parameters.json'])

    def test_without_node_the_run_stops_and_says_so(self):
        """Item 3: the check needs node and tsx. Where node is not on the path, or tsx is missing, a write stops and says so,
        the file as it was, and a run that writes stops before it reads anything."""
        import importlib
        from unittest import mock
        from types import SimpleNamespace as NS
        from modellib import params as Pm, trips as Tr
        tmp, pj = self.root_with(); before = open(pj, 'rb').read()
        with mock.patch.object(Pm.shutil, 'which', lambda *a, **k: None):
            with self.assertRaises(SystemExit) as e: Pm._entry(tmp, 'sentenceFigure', 'melbourne', {'value': 1.6, 'src': 's', 'standing': 'computed'})
            self.assertIn('node is not on the path', str(e.exception)); self.assertEqual(open(pj, 'rb').read(), before)
            M = importlib.import_module('model'); order = []
            rep, _ = TheBakesPieces('test_run_hands_on_what_its_pieces_make').fake_run('all', modes=('walk', 'ride'), more=[
                (M, 'pair_key', lambda *a, **k: order.append('key')), (Tr, 'Ends', lambda city: order.append('ends') or NS(grid=NS(fwd=lambda lon, lat: (lon, lat))))])
            self.assertIsInstance(rep, SystemExit); self.assertIn('node is not on the path', str(rep)); self.assertEqual(order, [])
        with mock.patch.object(Pm, 'TSX', os.path.join(tmp, 'tsx')):
            with self.assertRaises(SystemExit) as e: Pm._entry(tmp, 'sentenceFigure', 'melbourne', {'value': 1.6, 'src': 's', 'standing': 'computed'})
            self.assertIn('is missing (npm install)', str(e.exception)); self.assertEqual(open(pj, 'rb').read(), before)
        self.assertEqual(os.listdir(os.path.dirname(pj)), ['parameters.json'])

    def test_a_run_reads_its_parameters_file_with_validate_ts(self):
        """Item 3: a run that writes checks parameters.json with validate.ts before it reads anything: weather as an object,
        which Python's json reads and round eighteen's copy passed, stops it; a run that writes nothing goes on."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import params as Pm, trips as Tr
        M = importlib.import_module('model'); tmp, pj = self.root_with(lambda P: P.__setitem__('weather', {'0': P['weather'][0]}))
        bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make'); key = M.pair_key
        for stage, parameters, seed, stops in (('all', False, 1, True), ('fit', True, 1, True), ('fit', False, 1, False)):
            order = []
            rep, _ = bp.fake_run(stage, seed=seed, parameters=parameters, modes=('walk', 'ride') if stops else ('walk',), more=[
                (Pm, 'path_of', lambda root=None: pj), (M, 'pair_key', lambda city, e, root=None: order.append('key') or key(city, e, root)),
                (Tr, 'Ends', lambda city: order.append('ends') or NS(grid=NS(fwd=lambda lon, lat: (lon, lat))))])
            if stops: self.assertIsInstance(rep, SystemExit, stage); self.assertIn('breaks the contract: validate.ts', str(rep)); self.assertEqual(order, [])
            else: self.assertEqual(order[:2], ['key', 'ends']); self.assertNotIn('breaks the contract', str(rep))

    def test_sydneys_stop_targets_never_read_vista(self):
        """Item 4, V7: the key reads VISTA's waves for Melbourne alone (round seventeen, mend 1), and so must the stops' targets:
        a mutant reading VISTA for every city survived. Sydney's walks to stops take their targets from its survey's mean leg
        whatever VISTA's folder holds; Melbourne's take VISTA's."""
        from unittest import mock
        from types import SimpleNamespace as NS
        from modellib import legs as Lg
        calls = []; fake = {c: {'meanM': 999.0, 'legs': 10, 'waves': ['2023-24']} for c in ('rail', 'tram', 'bus')}
        S = NS(day=lambda what: np.array([100.0, 50.0, 20.0]), cls=np.array(['rail', 'tram', 'bus'])); P = json.load(open(self.pj))
        with mock.patch.object(Lg, 'vista_access', lambda d: calls.append(d) or fake):
            syd = Lg.targets(NS(city='sydney', stops=S), P, ROOT); mel = Lg.targets(NS(city='melbourne', stops=S), P, ROOT)
        self.assertEqual(len(calls), 1); self.assertEqual(Lg.VISTA_CITIES, ('melbourne',))
        self.assertTrue(all(w.startswith("the Household Travel Survey's mean walking leg in Greater Sydney") for _, w in syd.values()), syd)
        self.assertTrue(all(m != 999.0 for m, _ in syd.values()))
        self.assertEqual({c: m for c, (m, _) in mel.items()}, {'rail': 999.0, 'tram': 999.0, 'bus': 999.0}); self.assertIn('VISTA 2023-24', mel['rail'][1])

    def test_the_inputs_key_names_each_file_with_its_city(self):
        """Item 4, E5: the inputs' key digests each file of shared/movement under its city and name ('melbourne/counts.json'
        beside 'sydney/counts.json'); a mutant naming a file without its city survived, the order of pair_files telling the two
        apart today. The key is the frame, each file the city's run reads by its city and name with its content, then the
        settings of parameters.json."""
        import hashlib, importlib
        from modellib import params as Pm
        M = importlib.import_module('model')
        for city in ('melbourne', 'sydney'):
            h = hashlib.sha256()
            def put(name, obj): h.update(name.encode()); h.update(b'\0'); h.update(json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()); h.update(b'\0')
            def read(*p):
                f = os.path.join(ROOT, 'shared', *p)
                return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
            c = read('cities', city + '.json') or {}; put('frame', {'center': c.get('center'), 'bounds': c.get('bounds')})
            names = [f'{cc}/{f}' for cc, f in M.pair_files(city)]
            for cc, f in M.pair_files(city): put(f'{cc}/{f}', read('movement', cc, f))
            put('parameters.json', Pm.settings(ROOT))
            self.assertEqual(M.inputs_version(city, ROOT), 'sha256:' + h.hexdigest()[:12], city)
            self.assertIn('melbourne/counts.json', names); self.assertEqual(len(set(names)), len(names))
        self.assertIn('sydney/counts.json', names)

    def doors_city(self, entries=None, feeds=None, net_path=True, sfile=None, timetable=True):
        """A 1 km grid (21 x 21 nodes, 50 m apart, a node's key its number) with five rail stops and a bus stop. A (500, 500)
        has three doors, one 707 m off at (0, 0); Town Hall's door, of an entry no stop has, lies 212 m from A at (650, 350).
        W is a wharf's timetable stop, its entry (a wharf group's) found by S's feeds; C has no entry; Big has 13 doors; Gone's
        entry lists a key the network lacks and a node off the walking network (20, its links a road's). Marks: every door, a
        node beside C and one at Gone, the bus stop's. The network's keys are 32 bits and collide: node 5, 559 m from A, carries the
        key of A's door 262 (Melbourne's city10 has 1,688 such keys, Ginifer Station's among them, a door 62.5 km off). The
        timetable lists A's two platforms, their middle at (550, 500), and none of the others' (round nineteen, item 2)."""
        from types import SimpleNamespace as NS
        net = grid_net(n=21, step=50.0); net.ntype = np.zeros(len(net.nx), np.uint8)
        net.ntype[[216, 262, 0, 160, 359, 270] + list(range(428, 441))] = 1; net.ntype[81] = 3; net.ntype[110] = 2
        net.d[(net.a == 20) | (net.b == 20), 1] &= np.uint8(0xFF ^ N.WALK); net.nkey = np.array(net.nkey); net.nkey[5] = 262
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); bake = os.path.join(tmp, 'city'); os.makedirs(bake)
        os.makedirs(os.path.join(tmp, 'shared', 'movement', 'melbourne'))
        if timetable: ptv_zip(os.path.join(tmp, '.geo', 'melbourne', 'misc', 'ptv-gtfs.zip'), {'2': [          # A's two platforms, their middle (550, 500)
            {'stop_id': '901', 'stop_lat': 0.0045, 'stop_lon': 0.0055, 'location_type': 0, 'parent_station': 'vic:rail:AAA', 'platform_code': '1'},
            {'stop_id': '902', 'stop_lat': 0.0055, 'stop_lon': 0.0055, 'location_type': 0, 'parent_station': 'vic:rail:AAA', 'platform_code': '2'}]})
        entries = entries if entries is not None else [{'id': 'vic:rail:AAA', 'nodes': [216, 262, 0]}, {'id': 'vic:rail:TTT', 'nodes': [160]}, {'id': 'grp', 'nodes': [81]},
                                                         {'id': 'vic:rail:BIG', 'nodes': list(range(428, 441))}, {'id': 'vic:rail:GON', 'nodes': [99999, 20]}]
        json.dump(entries, open(os.path.join(bake, 'stations.json'), 'w'))
        json.dump({'stations': sfile or [{'id': 'grp', 'feeds': feeds if feeds is not None else [{'ids': ['2000212', '2000215']}]}]}, open(os.path.join(tmp, 'shared', 'movement', 'melbourne', 'stations.json'), 'w'))
        S = NS(id=np.array(['vic:rail:AAA', '2000212', 'vic:rail:CCC', 'vic:rail:BIG', 'vic:rail:GON', 'b1']), name=np.array(['A', 'W', 'C', 'Big', 'Gone', 'b']),
               cls=np.array(['rail'] * 5 + ['bus']), kind=np.array(['station', 'wharf', 'station', 'station', 'station', 'stop']), xy=np.array([[500.0, 500.0], [900.0, 100.0], [100.0, 900.0], [700.0, 1000.0], [900.0, 600.0], [250.0, 250.0]]))
        G = A.Graph(net, 'walk', 'metric')
        return NS(graph=lambda mode: G, net=net, ends_at_doors=True, stops=S, net_path=bake if net_path else None, root=tmp, city='melbourne',
                  ends=NS(grid=NS(fwd=fwd_test)))

    def test_a_station_joins_at_its_own_doors(self):
        """Item 1: loads.stop_joins joined a rail stop at up to twelve nodes marked as any station's within 400 m; on city10 a
        third of Flinders Street's riders started at Town Hall Station's entrance, which the model has no station for. A
        station joins at the nodes the bake's stations.json lists for its entry, whatever their distance, and at no other: A
        leaves by its three doors and never by Town Hall's, 212 m off; a wharf's timetable stop by its wharf's entry, found by
        S's feeds; Big by all 13 of its doors. A station without an entry, or whose entry's nodes the network lacks, joins by
        the 400 m rule and is named (without_doors). A bus stop joins as before."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = self.doors_city()
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [0, 1, 2, 3, 4]); got = [sorted(int(x) for x in r if x >= 0) for r in n]
        self.assertEqual(got, [[0, 216, 262], [81], [359], list(range(428, 441)), [270]])
        self.assertEqual(n.shape[1], 13); self.assertTrue(np.all(np.isfinite(c[n >= 0]))); self.assertTrue(np.all(np.isinf(c[n < 0])))
        self.assertNotIn(5, Ld.station_doors(inp)[0].tolist())          # a key two nodes share: the one nearest the stop
        self.assertEqual(Ld.without_doors(inp, range(6)), ['C', 'Gone'])
        self.assertEqual([int(x) for x in Ld._stop_attach(inp, NS(cls='bus'), [5])[0][0] if x >= 0], [110])
        old = self.doors_city(net_path=False)                    # the bake listing no doors: every station by the 400 m rule
        self.assertEqual(sorted(int(x) for x in Ld._stop_attach(old, NS(cls='rail'), [0])[0][0] if x >= 0), [160, 216, 262])
        self.assertEqual(Ld.without_doors(old, range(6)), ['A', 'Big', 'C', 'Gone', 'W'])
        one = self.doors_city(); self.assertEqual(sorted(int(x) for x in Ld._stop_attach(one, NS(cls='rail'), [0])[0][0] if x >= 0), [0, 216, 262])     # alone, as among others
        two = [{'id': 'grp', 'nodes': [420]}, {'id': 'grp2', 'nodes': [421]}]          # two wharf groups, far from W
        one = self.doors_city(entries=two, sfile=[{'id': 'grp', 'feeds': [{'ids': ['2000212']}]}, {'id': 'grp2', 'feeds': [{'ids': ['2000215']}]}])
        self.assertEqual(sorted(int(x) for x in Ld._stop_attach(one, NS(cls='rail'), [1])[0][0] if x >= 0), [420])
        amb = self.doors_city(entries=two, sfile=[{'id': 'grp', 'feeds': [{'ids': ['2000212']}]}, {'id': 'grp2', 'feeds': [{'ids': ['2000212']}]}])
        self.assertEqual(sorted(int(x) for x in Ld._stop_attach(amb, NS(cls='rail'), [1])[0][0] if x >= 0), [81, 160])      # two entries claim it: the rule
        self.assertIn('W', Ld.without_doors(amb, range(6)))

    def test_the_doors_are_keyed(self):
        """Item 1: a stops component's loads, the people its stops set down and its decay rest on the doors: joins_key moves
        when a stop's entry lists other nodes, and stands when an entry no stop has changes; a bus or tram component's
        is empty. S's stations.json, which the run now reads for a wharf's entry, is among the files the pair's key reads."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        M = importlib.import_module('model')
        rail, bus = NS(cls='rail', kind='stops'), NS(cls='bus', kind='stops')
        k0 = Ld.joins_key(self.doors_city(), rail); self.assertEqual(Ld.joins_key(self.doors_city(), bus), [])
        base = [{'id': 'vic:rail:AAA', 'nodes': [216, 262, 0]}, {'id': 'vic:rail:TTT', 'nodes': [160]}, {'id': 'grp', 'nodes': [81]},
                {'id': 'vic:rail:BIG', 'nodes': list(range(428, 441))}, {'id': 'vic:rail:GON', 'nodes': [99999, 20]}]
        self.assertEqual(Ld.joins_key(self.doors_city(entries=base), rail), k0)
        self.assertEqual(Ld.joins_key(self.doors_city(entries=[e | ({'nodes': [161]} if e['id'] == 'vic:rail:TTT' else {}) for e in base]), rail), k0)
        self.assertNotEqual(Ld.joins_key(self.doors_city(entries=[e | ({'nodes': [216, 262]} if e['id'] == 'vic:rail:AAA' else {}) for e in base]), rail), k0)
        self.assertNotEqual(Ld.joins_key(self.doors_city(feeds=[{'ids': ['2000215']}]), rail), k0)       # the wharf's stop no longer in its feeds
        self.assertIn(('melbourne', 'stations.json'), M.pair_files('melbourne')); self.assertIn(('sydney', 'stations.json'), M.pair_files('sydney'))
        # the decays: model.calibrations finds a rail decay afresh when the doors move, and reads it again when they stand
        calls = []; tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        comp = NS(key='walk.rail', kind='stops', cls='rail', mode='walk', describe=lambda: {'key': 'walk.rail'})
        fakes = [(M.Ld, 'inputs_key', lambda inp, mode: 'i'), (M.Ld, 'mass_key', lambda inp, c: 'm'), (M.Ld, 'draws', lambda inp, c: 'd'),
                 (M.Lg, 'targets', lambda inp, P, root: {}), (M.N, 'work_dir', lambda city, root=None: tmp),
                 (M, 'calibrate', lambda inp, c, P, root, T=None: calls.append(1) or {'walk.rail': 4.0})]
        saved = [(o, n, getattr(o, n)) for o, n, _ in fakes]
        try:
            for o, n, f in fakes: setattr(o, n, f)
            for entries in (base, base, [e | ({'nodes': [216]} if e['id'] == 'vic:rail:AAA' else {}) for e in base]):
                inp = self.doors_city(entries=entries); inp.stamp = lambda: ['s']; M.calibrations(inp, [comp])
        finally:
            for o, n, f in saved: setattr(o, n, f)
        self.assertEqual(len(calls), 2)

    def rail_city(self, root, doors):
        """RoundSixteen's city of stops with a rail station at (200, 200) and Town Hall's door, of an entry no stop has, 71 m
        from it at (150, 150); the station's own door at (400, 400), 283 m off, or none (doors None: the 400 m rule). The map
        lists the station's two train stop positions in its stop area, their middle at (250, 225) (round nineteen, item 2)."""
        from types import SimpleNamespace as NS
        from modellib import components as Cm
        inp = RoundSixteen.stop_city(root); S = inp.stops; inp.ends.grid = NS(fwd=fwd_test)
        osm_pbf(os.path.join(root, '.geo', 'sydney', 'osm', 'city.osm.pbf'), {1: ((0.0025, 0.002), {'railway': 'stop', 'train': 'yes', 'name': 'R'}),
                                                                             2: ((0.0025, 0.0025), {'railway': 'stop', 'train': 'yes', 'ref': '2000402'})},
                {7: ([('n', 1, 'stop'), ('n', 2, 'stop')], {'public_transport': 'stop_area'})})
        inp.net.ntype = np.zeros(len(inp.net.nx), np.uint8); inp.net.ntype[[30, 80]] = 1
        xy = np.vstack([S.xy, [[200.0, 200.0]]]); day = S.day
        inp.stops = NS(xy=xy, cls=np.append(S.cls, 'rail'), id=np.array(['b1', 'b2', 't1', 'b3', 'vic:rail:RRR']), name=np.array(['b1', 'b2', 't1', 'b3', 'R']),
                       kind=np.array(['stop', 'stop', 'stop', 'stop', 'station']),
                       day=lambda what: np.append(day(what), 900.0 if what == 'alight' else 600.0),
                       band=lambda what, b: np.append(day(what), 900.0 if what == 'alight' else 600.0) / 10.0)
        bake = os.path.join(root, 'city'); os.makedirs(bake, exist_ok=True); inp.net_path = bake
        json.dump([{'id': 'vic:rail:TTT', 'nodes': [30]}] + ([{'id': 'vic:rail:RRR', 'nodes': doors}] if doors else []), open(os.path.join(bake, 'stations.json'), 'w'))
        comps = {c.key: c for c in Cm.components('sydney')}
        inp.stop_walks = {'bus': (comps['walk.bus'], 4.0), 'tram': (comps['walk.tram'], 3.0), 'rail': (comps['walk.rail'], 2.0)}
        inp.k = {'walk.bus': 2, 'walk.tram': 1, 'walk.rail': 1}
        return inp, comps['walk.rail']

    def test_the_people_set_down_and_the_walks_leave_by_the_stations_doors(self):
        """Item 1, in the pieces that join stops: the people a station sets down are placed from its own door (set_down,
        stop_shares), its walks to and from trains begin there (load), and both are laid afresh when the bake lists other
        doors for it and read from the cache when it lists the same; the report names a station joined by the 400 m rule."""
        from unittest import mock
        from modellib import loads as Ld
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        own, rc = self.rail_city(root, [80]); placed = own.set_down()
        rule, _ = self.rail_city(tempfile.mkdtemp(dir=root), None); by_rule = rule.set_down()
        self.assertGreater(float(placed[3, 3]), float(by_rule[3, 3])); self.assertLess(float(placed[1, 1]), float(by_rule[1, 1]))
        again, _ = self.rail_city(root, [80])
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')): np.testing.assert_array_equal(again.set_down(), placed)
        other, _ = self.rail_city(root, [30, 80])
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')), self.assertRaises(AssertionError): other.set_down()
        L, info = Ld.load(own, rc, beta=2.0); self.assertEqual(info['withoutDoors'], [])
        a = np.asarray(L, np.float64).sum(2); out80 = a[(own.net.a == 80), 0].sum() + a[(own.net.b == 80), 1].sum()
        out30 = a[(own.net.a == 30), 0].sum() + a[(own.net.b == 30), 1].sum()
        self.assertEqual(out30, 0.0)
        again, _ = self.rail_city(root, [80])
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')): Ld.load(again, rc, beta=2.0)
        with mock.patch.object(Ld.A, 'run', side_effect=AssertionError('laid afresh')), self.assertRaises(AssertionError): Ld.load(self.rail_city(root, [30, 80])[0], rc, beta=2.0)
        self.assertEqual(Ld.load(rule, rc, beta=2.0)[1]['withoutDoors'], ['R'])
        # the decay is found on the walks from the station's own door (calibrate_stops)
        class Stop(Exception): pass
        seen = []
        def run(G, O_xy, O_att, *a, **k): seen.append([sorted(int(x) for x in r if x >= 0) for r in O_att[0]]); raise Stop
        for inp in (self.rail_city(root, [80])[0], rule):
            with mock.patch.object(Ld.A, 'run', run), self.assertRaises(Stop): Ld.calibrate_stops(inp, rc, 700.0, 'mean')
        self.assertEqual(seen, [[[80]], [[30, 80]]])
        self.assertGreater(out80, 1000.0)      # every walk to and from its trains, 150 a band on seven bands


class RoundNineteenPrice(unittest.TestCase):
    """The orchestrator's decision on round nineteen's measure (11 December 2026): build C2. Each door a station's riders
    leave by costs the straight line from the platforms' middle to it times the detour ratio; the platforms are the
    timetable's in Melbourne and the map's stop positions in Sydney, both named in parameters.json; the decay is found
    afresh, and the report gives each station's split among its doors."""

    def setUp(self):
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); self.before = open(self.pj, 'rb').read()

    def tearDown(self):
        self.assertEqual(open(self.pj, 'rb').read(), self.before)          # the worktree's file is never written

    def stops(self, ids, xy, kind=None, names=None):
        from types import SimpleNamespace as NS
        return NS(id=np.array(ids), name=np.array(names or ids), cls=np.array(['rail'] * len(ids)), kind=np.array(kind or ['station'] * len(ids)),
                  xy=np.array(xy, float))

    def test_melbournes_platforms_are_the_timetables(self):
        """A station's platforms are the regional and metropolitan trains' stops of location type 0 with a platform code
        whose id or parent station is among its feeds' ids, one row an id: a replacement bus's, an uncoded row, an entrance,
        a tram's folder and another station's platform are left out. They are cached, and read again when the file
        changes."""
        from unittest import mock
        from modellib import platforms as Pf
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root); z = os.path.join(root, '.geo', 'melbourne', 'misc', 'ptv-gtfs.zip')
        p = lambda i, lat, lon, parent='vic:rail:AAA', code='1', lt=0: {'stop_id': i, 'stop_lat': lat, 'stop_lon': lon, 'location_type': lt, 'parent_station': parent, 'platform_code': code}
        parts = {'1': [p('vic:rail:AAA', 0.005, 0.005, parent='', code='', lt=1), p('901', 0.0045, 0.0055), p('902', 0.009, 0.009, code=''),
                       p('903', 0.009, 0.001, code='Replacement bus'), p('904', 0.001, 0.009, lt=2), p('906', 0.002, 0.002, parent='vic:rail:ZZZ')],
                 '2': [p('901', 0.0045, 0.0055), p('905', 0.0055, 0.0055, code='2')],
                 '3': [p('907', 0.0001, 0.0001)]}
        ptv_zip(z, parts)
        S = self.stops(['vic:rail:AAA', 'vic:rail:QQQ', 'vic:rail:NNN'], [[500.0, 500.0], [200.0, 200.0], [900.0, 900.0]])
        feeds = {'vic:rail:AAA': ['vic:rail:AAA'], 'vic:rail:QQQ': ['906']}
        got = Pf.platforms('melbourne', root, S, feeds, fwd_test)
        self.assertEqual(sorted(got), [0, 1])
        np.testing.assert_allclose(sorted(got[0].tolist()), [[550.0, 450.0], [550.0, 550.0]])
        np.testing.assert_allclose(Pf.middle(got[0]), [550.0, 500.0]); np.testing.assert_allclose(got[1], [[200.0, 200.0]])
        with mock.patch.object(Pf, 'read_ptv', side_effect=AssertionError('read again')):
            again = Pf.platforms('melbourne', root, S, feeds, fwd_test)
        np.testing.assert_allclose(sorted(again[0].tolist()), sorted(got[0].tolist()))
        parts['2'][1] = p('905', 0.0065, 0.0055, code='2'); ptv_zip(z, parts)
        st = os.stat(z); os.utime(z, ns=(st.st_atime_ns, st.st_mtime_ns + 1000))
        np.testing.assert_allclose(Pf.middle(Pf.platforms('melbourne', root, S, feeds, fwd_test)[0]), [550.0, 550.0])
        os.remove(z)
        with self.assertRaises(SystemExit) as e: Pf.platforms('melbourne', root, S, feeds, fwd_test)
        self.assertIn('ptv-gtfs.zip', str(e.exception))
        self.assertEqual(Pf.platforms('boston', root, S, feeds, fwd_test), {})

    def test_sydneys_platforms_are_the_maps_stop_positions(self):
        """A station's platforms are the train and metro stop positions (railway=stop) its stop areas list in the role
        `stop`, named or with a ref, a stop area's belonging to the station nearest their mean within 400 m: a light rail's
        stop position, one in another role, a platform, a stop position bare of name and ref (Metro West's, being built)
        and one in no stop area are left out; a stop area 400 m or more from every station belongs to none, and a wharf
        takes none."""
        from modellib import platforms as Pf
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        stop = lambda lon, lat, **k: ((lon, lat), {'railway': 'stop', 'name': 'Town Hall'} | k)
        nodes = {1: stop(0.0025, 0.002, train='yes'), 2: stop(0.0025, 0.0025, subway='yes'), 3: stop(0.003, 0.003, light_rail='yes', train='yes'),
                 4: stop(0.001, 0.001, train='yes'), 5: ((0.0015, 0.0015), {'public_transport': 'platform', 'train': 'yes', 'name': 'Town Hall'}),
                 6: stop(0.0062, 0.002, train='yes'), 7: stop(0.0022, 0.0022, train='yes'), 8: stop(0.009, 0.0095, train='yes'), 9: stop(0.0015, 0.002, train='yes', ref='2000403'),
                 10: ((0.002, 0.0015), {'railway': 'stop', 'subway': 'yes'})}           # bare, as the map draws Metro West's stations, being built
        rels = {11: ([('n', 1, 'stop'), ('n', 2, 'stop'), ('n', 3, 'stop'), ('n', 4, 'platform'), ('n', 5, 'stop'), ('n', 10, 'stop')], {'public_transport': 'stop_area'}),
                12: ([('n', 6, 'stop')], {'public_transport': 'stop_area'}), 13: ([('n', 8, 'stop')], {'public_transport': 'stop_area'}),
                14: ([('n', 1, 'stop'), ('n', 9, 'stop')], {'public_transport': 'stop_area'}), 15: ([('n', 7, 'stop')], {'public_transport': 'stop_area_group'})}
        osm_pbf(os.path.join(root, '.geo', 'sydney', 'osm', 'city.osm.pbf'), nodes, rels)
        S = self.stops(['200070', '2000441'], [[200.0, 200.0], [900.0, 900.0]], kind=['station', 'wharf'])
        got = Pf.platforms('sydney', root, S, {}, fwd_test)
        self.assertEqual(sorted(got), [0])
        np.testing.assert_allclose(sorted(got[0].tolist()), [[150.0, 200.0], [250.0, 200.0], [250.0, 250.0]])
        S2 = self.stops(['200070'], [[600.0, 200.0]])           # 12's stop (620, 200) and 11's mean (250, 225), 352 m off, within 400 m; 14's (200, 200) at 400 m, beyond
        got = Pf.platforms('sydney', root, S2, {}, fwd_test)
        np.testing.assert_allclose(sorted(got[0].tolist()), [[250.0, 200.0], [250.0, 250.0], [620.0, 200.0]])
        self.assertEqual(Pf.platforms('sydney', root, self.stops(['x'], [[2000.0, 2000.0]]), {}, fwd_test), {})

    def test_a_door_costs_the_walk_from_its_platforms(self):
        """Each door the bake lists for a station costs the straight line from its platforms' middle to the door times a
        street's average metre (1.075, half way along parameters.json's reach.betweenness.detour, since round twenty; 1.15,
        the whole detour ratio, before), where the bake lists no platforms for it; a station whose platforms the source lacks is
        priced from its point and named; a join of the 400 m rule, and a bus stop's, stays free, and a join the pool gives
        beside the doors (a station whose doors all lie off it joins it as a cell does) keeps its own cost. The platforms
        are read once a run. The source missing stops the run where a station has doors."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        P = json.load(open(self.pj)); self.assertAlmostEqual(Ld.DOOR_FACTOR, (1.0 + P['reach']['betweenness']['detour']['value']) / 2.0, 12)
        inp = RoundNineteen.doors_city(self); net = inp.net
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [0, 1, 2, 3, 4])
        at = {0: (550.0, 500.0), 1: (900.0, 100.0), 3: (700.0, 1000.0), 4: (900.0, 600.0)}          # A from its platforms; W and Big from their points
        for r, m in at.items():
            k = n[r] >= 0
            np.testing.assert_allclose(c[r, k], 1.075 * np.hypot(net.nx[n[r, k]] - m[0], net.ny[n[r, k]] - m[1]), rtol=1e-12, err_msg=str(r))
        self.assertAlmostEqual(float(c[0][n[0] == 262][0]), 1.075 * np.hypot(50.0, 100.0), 9)
        self.assertTrue(np.all(c[2][n[2] >= 0] == 0.0))           # C by the 400 m rule
        self.assertEqual(Ld.from_point(inp, range(6)), ['Big', 'W']); self.assertEqual(Ld.from_point(inp, [0, 2]), [])
        self.assertTrue(np.all(Ld._stop_attach(inp, NS(cls='bus'), [5])[1][0][:1] == 0.0))
        pool = RoundNineteen.doors_city(self); G = pool.graph('walk'); real = G.attach_marked
        def beside(xy, marked, reach, **k):
            nodes, cost = real(xy, marked, reach, **k)
            if np.isinf(reach): nodes[0, -1], cost[0, -1] = 5, 37.0          # a join of the pool's, beside A's doors
            return nodes, cost
        with unittest.mock.patch.object(G, 'attach_marked', beside): n2, c2 = Ld._stop_attach(pool, NS(cls='rail'), [0])
        self.assertEqual(float(c2[0][n2[0] == 5][0]), 37.0); self.assertAlmostEqual(float(c2[0][n2[0] == 262][0]), 1.075 * np.hypot(50.0, 100.0), 9)
        with unittest.mock.patch.object(Ld.Pf, 'platforms', wraps=Ld.Pf.platforms) as P:
            once = RoundNineteen.doors_city(self); Ld._stop_attach(once, NS(cls='rail'), [0, 1, 2, 3, 4]); Ld.joins_key(once, NS(cls='rail', kind='stops'))
            Ld.from_point(once, range(6)); Ld._stop_attach(once, NS(cls='rail'), [0])
        self.assertEqual(P.call_count, 1)
        bare = RoundNineteen.doors_city(self, timetable=False)
        with self.assertRaises(SystemExit) as e: Ld._stop_attach(bare, NS(cls='rail'), [0])
        self.assertIn('ptv-gtfs.zip', str(e.exception))
        Ld._stop_attach(RoundNineteen.doors_city(self, timetable=False, net_path=False), NS(cls='rail'), [0])      # without doors the source is never read

    def test_the_price_is_keyed(self):
        """A stops component's joins_key, on which its loads, the people its stops set down and its decay rest, moves with
        the platforms' middle and with a station's platforms going missing, and stands when they stand."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        rail = NS(cls='rail', kind='stops')
        a = RoundNineteen.doors_city(self); k0 = Ld.joins_key(a, rail)
        self.assertEqual(Ld.joins_key(RoundNineteen.doors_city(self), rail), k0)
        self.assertIn(Ld.DOOR_FACTOR, k0)
        moved = RoundNineteen.doors_city(self); z = os.path.join(moved.root, '.geo', 'melbourne', 'misc', 'ptv-gtfs.zip')
        ptv_zip(z, {'2': [{'stop_id': '901', 'stop_lat': 0.0045, 'stop_lon': 0.0056, 'location_type': 0, 'parent_station': 'vic:rail:AAA', 'platform_code': '1'},
                          {'stop_id': '902', 'stop_lat': 0.0055, 'stop_lon': 0.0055, 'location_type': 0, 'parent_station': 'vic:rail:AAA', 'platform_code': '2'}]})
        self.assertNotEqual(Ld.joins_key(moved, rail), k0)
        gone = RoundNineteen.doors_city(self); ptv_zip(os.path.join(gone.root, '.geo', 'melbourne', 'misc', 'ptv-gtfs.zip'), {'2': []})
        self.assertNotEqual(Ld.joins_key(gone, rail), k0); self.assertEqual(Ld.from_point(gone, range(6)), ['A', 'Big', 'W'])

    def test_the_lay_keeps_where_each_walk_begins(self):
        """assign.run with firsts: each origin's trips by the node its join leads to. They sum to what the origin lays, in
        every column, in one process and in a pool; each node is one of the origin's joins; a join never the cheapest way
        to anything carries none."""
        net = grid_net(n=11, step=50.0); G = A.Graph(net, 'walk', 'metric')
        O_xy = np.array([[120.0, 130.0], [380.0, 260.0]]); O = np.array([[300.0, 100.0], [50.0, 200.0]])
        nodes = np.array([[13, 37, 61, -1], [29, 63, 0, -1]]); cost = np.array([[0.0, 40.0, 90.0, np.inf], [10.0, 0.0, 900.0, np.inf]])
        D_xy = np.column_stack([net.nx, net.ny]); D = np.ones((len(D_xy), 1)); D_att = (np.arange(len(D_xy))[:, None], np.zeros((len(D_xy), 1)))
        cols = [dict(o=0, d=0, beta=2.0, reach=800.0), dict(o=1, d=0, beta=1.0, reach=800.0)]
        for procs in (1, 2):
            L, st = A.run(G, O_xy, (nodes, cost), O, D_xy, D_att, D, cols, block=200.0, procs=procs, firsts=True, per_origin=True, draws=3)
            o, nd, v = st['firsts']
            self.assertEqual(len(set(zip(o.tolist(), nd.tolist()))), len(o))
            for q in (0, 1):
                np.testing.assert_allclose(v[o == q].sum(0), st['laidO'][q], rtol=1e-6)
                self.assertTrue(set(nd[o == q].tolist()) <= set(nodes[q][nodes[q] >= 0].tolist()))
            self.assertEqual(float(v[(o == 1) & (nd == 0)].sum()), 0.0)          # 900 m dearer than the node beside it
            self.assertGreater(float(v[(o == 0) & (nd == 37)].sum()), 0.0)
        L2, st2 = A.run(G, O_xy, (nodes, cost), O, D_xy, D_att, D, cols, block=200.0, procs=1, per_origin=True, draws=3)
        np.testing.assert_array_equal(L2, L); self.assertNotIn('firsts', st2)

    def test_the_report_gives_each_stations_split(self):
        """The load of the walks to and from trains records each station's walks a weekday and their split among the nodes
        they begin at, most first, from its platforms, its point or the 400 m rule; the report's components carry it with
        the stations priced from their point."""
        import importlib
        from modellib import loads as Ld
        M = importlib.import_module('model')
        self.assertIn('doors', M.LOAD_KEYS); self.assertIn('fromPoint', M.LOAD_KEYS); self.assertIn('withoutDoors', M.LOAD_KEYS)
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        two, rc = RoundNineteen.rail_city(self, root, [30, 80])
        L, info = Ld.load(two, rc, beta=2.0)
        r = info['doors']['vic:rail:RRR']; self.assertEqual((r['name'], r['from']), ('R', 'middle')); self.assertEqual(info['fromPoint'], [])
        wk = [k for k, c in enumerate(info['columns']) if c.split('.')[0] in ('night', 'am', 'mid', 'pm', 'eve')]
        self.assertAlmostEqual(r['walks'], sum(info['trips'][k] for k in wk), delta=0.2)
        keys = [d[0] for d in r['doors']]; self.assertEqual(sorted(keys), sorted(int(two.net.nkey[x]) for x in (30, 80)))
        self.assertAlmostEqual(sum(d[2] for d in r['doors']), 1.0, 3); self.assertEqual([d[2] for d in r['doors']], sorted((d[2] for d in r['doors']), reverse=True))
        dist = {int(two.net.nkey[x]): round(float(np.hypot(two.net.nx[x] - 250.0, two.net.ny[x] - 225.0)), 1) for x in (30, 80)}
        self.assertEqual({d[0]: d[1] for d in r['doors']}, dist)
        self.assertEqual(Ld.load(RoundNineteen.rail_city(self, root, [30, 80])[0], rc, beta=2.0)[1]['doors'], info['doors'])         # from the cache
        rule, _ = RoundNineteen.rail_city(self, tempfile.mkdtemp(dir=root), None)
        self.assertEqual(Ld.load(rule, rc, beta=2.0)[1]['doors']['vic:rail:RRR']['from'], 'rule')
        bus = Ld.load(two, two.stop_walks['bus'][0], beta=2.0)[1]; self.assertNotIn('doors', bus)

    def test_the_choice_names_both_sources(self):
        """parameters.json records the price among the model's choices, the orchestrator's decision with both sources of
        the platforms and their licences, the detour ratio in its fallback; a file carrying it keeps the contract."""
        from modellib import params as Pm, loads as Ld
        c = Pm.choices()['doorPrice']
        self.assertEqual((c['value'], c['standing']), (None, 'assumed')); self.assertEqual(c['fallback']['factor'], Ld.DOOR_FACTOR)
        for w in ('ptv-gtfs', 'CC BY 4.0', 'OpenStreetMap', 'ODbL 1.0', "orchestrator's decision"): self.assertIn(w, c['src'])
        for w in ('Flinders St (South)', '11,514', 'split'): self.assertIn(w, c['why'])
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); P = json.load(open(self.pj)); P['model']['doorPrice'] = c
        p = os.path.join(tmp, 'parameters.json'); json.dump(P, open(p, 'w'), indent=1)
        self.assertEqual(Pm.contract_breaches(p), [])

    def test_the_timetable_is_among_the_files_the_key_reads(self):
        """The pair's key reads Melbourne's timetable, from which its platforms come, by its content; Sydney's platforms
        come from the extract it reads already."""
        import importlib
        M = importlib.import_module('model')
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root); g, files = RoundSixteen.geo_tree(root)
        RoundSixteen.geo_tree(root, 'sydney')
        mel, syd = M.geo_version('melbourne', root), M.geo_version('sydney', root)
        z = os.path.join(g, 'melbourne', 'misc', 'ptv-gtfs.zip'); os.makedirs(os.path.dirname(z)); open(z, 'w').write('a')
        a = M.geo_version('melbourne', root); self.assertNotEqual(a, mel)
        open(z, 'w').write('b'); self.assertNotEqual(M.geo_version('melbourne', root), a)
        os.makedirs(os.path.join(g, 'sydney', 'misc')); open(os.path.join(g, 'sydney', 'misc', 'ptv-gtfs.zip'), 'w').write('a')
        self.assertEqual(M.geo_version('sydney', root), syd)


def paid_tile(d, marked=True):
    """A p tile (0_0) with byte 2's bit 7 set on a station's paid side, written as the bake writes one, its meta.json beside.
    Two streets 200 m apart (north 500 and 700, east 300 to 700, keys 10 to 14 and 20 to 24) joined at both ends; a
    platform between them at north 600 (keys 31, 32, 33), its two links marked, its ends joined to the streets by gate links
    (11-31, 33-23) left unmarked; a footbridge's landing (keys 41 and 42, at the street) joined to the rest only by marked
    steps from the platform's middle (32-41). Two pairs of cycleways with 10 m of footpath between them, one marked (51 to
    54) and one not (61 to 64). Station marks at 11, 13, 32 and 42. Without `marked` the same tile with the bit clear."""
    pt = {10: (300, 500), 11: (400, 500), 12: (500, 500), 13: (600, 500), 14: (700, 500), 20: (300, 700), 21: (400, 700), 22: (500, 700),
          23: (600, 700), 24: (700, 700), 31: (400, 600), 32: (500, 600), 33: (600, 600), 41: (500, 620), 42: (500, 660),
          51: (800, 800), 52: (850, 800), 53: (860, 800), 54: (910, 800), 61: (800, 900), 62: (850, 900), 63: (860, 900), 64: (910, 900)}
    st = {11, 13, 32, 42}
    def link(i, a, b, kind='footpath', ride=False, mark=False):
        (xa, ya), (xb, yb) = pt[a], pt[b]
        return {'id': i, 'ends': (a, b), 'line': [(xa, 0.0, -ya), (xb, 0.0, -yb)], 'kind': kind, 'mapped': 2, 'walk': True, 'ride': ride, 'sealed': True,
                'nodes': ('station' if a in st else None, 'station' if b in st else None), 'mark': mark}
    L = [link(1, 10, 11), link(2, 11, 12), link(3, 12, 13), link(4, 13, 14), link(5, 20, 21), link(6, 21, 22), link(7, 22, 23), link(8, 23, 24),
         link(9, 10, 20), link(10, 14, 24), link(11, 11, 31), link(12, 31, 32, mark=True), link(13, 32, 33, mark=True), link(14, 33, 23),
         link(15, 32, 41, kind='steps', mark=True), link(16, 41, 42, kind='path'),
         link(17, 51, 52, 'cycleway', True), link(18, 52, 53, mark=True), link(19, 53, 54, 'cycleway', True),
         link(20, 61, 62, 'cycleway', True), link(21, 62, 63), link(22, 63, 64, 'cycleway', True)]
    os.makedirs(os.path.join(d, 'p'), exist_ok=True)
    sec = ptile.sections(0, 0, [{k: v for k, v in l.items() if k != 'mark'} for l in L])
    if marked: sec['d'][[l['mark'] for l in L], 2] |= np.uint8(128)
    codec.write(os.path.join(d, 'p', '0_0.bin'), {}, sec)
    with open(os.path.join(d, 'meta.json'), 'w') as fh: json.dump({'v': 'paid' if marked else 'open', 'tiles': {'p': [[0, 0]]}}, fh)
    return N.load('test', root=d, city_path=d, procs=1)


class PaidSides(unittest.TestCase):
    """Item 5, the paid sides (the orchestrator's decision of 11 December 2026, plan 36f3504; N's round 25, bed9fc6): byte
    2's bit 7 says a link lies inside a station's fare gates, and no routed walk crosses it. Riders begin and end at doors
    outside the gates."""

    def nets(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d); e = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, e)
        net = paid_tile(d); open_ = paid_tile(e, marked=False)
        node = {int(k): i for i, k in enumerate(net.nkey)}; node0 = {int(k): i for i, k in enumerate(open_.nkey)}
        return net, open_, node, node0

    def test_the_tile_says_which_links_lie_inside_the_gates(self):
        """The network reads byte 2's bit 7 (N.PAID) as a link's `paid`; a reader that ignores it sees a walking link as
        before: the walking bit, the kind and the rest of byte 2 stay as the bake wrote them."""
        net, open_, node, _ = self.nets()
        self.assertEqual(N.PAID, 128)
        ends = lambda i: tuple(sorted((int(net.nkey[net.a[i]]), int(net.nkey[net.b[i]]))))
        self.assertEqual(sorted(ends(i) for i in np.nonzero(net.paid)[0]), [(31, 32), (32, 33), (32, 41), (52, 53)])
        self.assertFalse(open_.paid.any()); self.assertTrue(net.walk.all())
        np.testing.assert_array_equal(net.mapped, open_.mapped); np.testing.assert_array_equal(net.kind, open_.kind); np.testing.assert_array_equal(net.crossing, open_.crossing)
        np.testing.assert_array_equal(net.d[:, [0, 1, 3, 4, 5, 6, 7]], open_.d[:, [0, 1, 3, 4, 5, 6, 7]])
        self.assertNotEqual(net.version, open_.version)           # the caches of a marked network are its own

    def test_no_walk_crosses_a_paid_side(self):
        """The walking graph leaves every marked link out, for every walk: the walk from the street at 11 to the street at
        23, 400 m across the platform, goes 600 m round by the streets; the platform's middle (32), which only marked links
        meet, is on the graph nowhere. Its main piece and places are found without them."""
        from scipy.sparse.csgraph import dijkstra
        from scipy.sparse import csr_matrix
        net, open_, node, node0 = self.nets()
        for g, nd, across in ((A.Graph(net, 'walk', 'metric'), node, 600.0), (A.Graph(open_, 'walk', 'metric'), node0, 400.0)):
            M = csr_matrix((g.cost, (g.src, g.dst)), shape=(g.n, g.n))
            self.assertAlmostEqual(float(dijkstra(M, indices=nd[11])[nd[23]]), across, delta=1.0)
        G = A.Graph(net, 'walk', 'metric')
        self.assertFalse(net.paid[G.link].any()); self.assertNotIn(node[32], G.nodes.tolist())
        self.assertEqual(sorted(int(net.nkey[i]) for i in np.nonzero(G.inside)[0]), [32])
        self.assertFalse(G.main()[[node[41], node[42]]].any()); self.assertTrue(G.main()[[node[31], node[33]]].all())
        from modellib import counts as Cn
        self.assertFalse((Cn.on_routes(net, {'walk': G})['walk'] & net.paid).any())       # a count is never set against a marked link
        self.assertTrue((Cn.on_routes(open_, {'walk': A.Graph(open_, 'walk', 'metric')})['walk'] & net.paid).any())

    def test_a_piece_cut_off_a_place_apart_is_cut_off(self):
        """A place apart is reached as the main piece is: on an island holding a wharf 900 m from the main piece, a marked
        link cuts its far end (6, 7) off the place, and those nodes join nothing; the joins' rule, in every load's key and
        the report's draws, says so."""
        nx = np.array([0.0, 100.0, 100.0, 0.0, 1000.0, 1100.0, 1200.0, 1300.0]); ny = np.array([0.0, 0.0, 100.0, 100.0, 0.0, 0.0, 0.0, 0.0])
        a = np.array([0, 1, 2, 3, 4, 5, 6]); b = np.array([1, 2, 3, 0, 5, 6, 7]); L = len(a)
        d = np.zeros((L, 8), np.uint8); d[:, 0] = N.K['footpath']; d[:, 1] = N.WALK | N.SEALED; d[5, 2] = N.PAID
        ln = np.hypot(nx[a] - nx[b], ny[a] - ny[b]).astype(np.float32); nt = np.zeros(8, np.uint8); nt[4] = 3
        net = N.Net(dict(a=a, b=b, length=ln, d=d, nkey=np.arange(8), nx=nx, ny=ny, id=np.arange(L), tx=np.zeros(L, int), ty=np.zeros(L, int), idx=np.arange(L),
                         mid=np.column_stack([(nx[a] + nx[b]) / 2, (ny[a] + ny[b]) / 2]), vs=np.arange(0, 2 * L + 1, 2), vx=np.column_stack([nx[a], nx[b]]).ravel(),
                         vy=np.column_stack([ny[a], ny[b]]).ravel(), ntype=nt, version='test', box=None))
        G = A.Graph(net, 'walk', 'metric')
        self.assertEqual(np.nonzero(G.places())[0].tolist(), [4, 5]); self.assertEqual(np.nonzero(G.cut)[0].tolist(), [6, 7])
        self.assertEqual(int(G.attach(np.array([[1250.0, 5.0]]), k=1, reach=150.0, far=600.0)[0][0, 0]), 5)
        self.assertIn("outside a station's fare gates and off the pieces they cut off", A.JOINS)

    def test_riders_push_across_no_marked_link(self):
        """assign.push_gaps opens no marked link to riding: of the two 10 m footpaths between cycleways, the marked one stays
        closed and the riding graph goes without it; riding links never carry the bit, so the rest of that graph is as
        before."""
        net, open_, node, node0 = self.nets()
        gap = lambda n: sorted(tuple(sorted((int(n.nkey[n.a[i]]), int(n.nkey[n.b[i]])))) for i in np.nonzero(A.push_gaps(n))[0])
        self.assertEqual(gap(open_), [(52, 53), (62, 63)]); self.assertEqual(gap(net), [(62, 63)])
        R, R0 = A.Graph(net, 'ride', 'metric'), A.Graph(open_, 'ride', 'metric')
        e = lambda g, n: sorted((int(n.nkey[s]), int(n.nkey[t])) for s, t in zip(g.src, g.dst))
        self.assertEqual(sorted(set(e(R0, open_)) - set(e(R, net))), [(52, 53), (53, 52)]); self.assertEqual(set(e(R, net)) - set(e(R0, open_)), set())

    def test_a_trip_end_joins_nothing_the_mark_cuts_off(self):
        """A trip end joins no node that only marked links meet (32) and no piece the mark cuts off from the main piece (the
        footbridge's landing, 41 and 42), at any pool, a station's marks at any level among them; a piece apart before the
        mark (the cycleways') is not one it cuts off. With the bit clear the landing is joined as before."""
        net, open_, node, node0 = self.nets()
        G, G0 = A.Graph(net, 'walk', 'metric'), A.Graph(open_, 'walk', 'metric')
        self.assertEqual(sorted(int(net.nkey[i]) for i in np.nonzero(G.cut)[0]), [41, 42]); self.assertFalse(G0.cut.any())
        p = np.array([[500.0, 665.0]])
        for among in (None, 'main', 'reached'):
            self.assertEqual(int(net.nkey[G.attach(p, k=1, among=among)[0][0, 0]]), 22, among)
        self.assertEqual(int(open_.nkey[G0.attach(p, k=1)[0][0, 0]]), 42)
        n, c = G.attach_marked(np.array([[500.0, 600.0]]), np.array([node[32], node[42], node[11]]), 400.0, k=3, any_level=True)
        self.assertEqual([int(net.nkey[x]) for x in n[0] if x >= 0], [11])
        n0, _ = G0.attach_marked(np.array([[500.0, 600.0]]), np.array([node0[32], node0[42], node0[11]]), 400.0, k=3, any_level=True)
        self.assertEqual(sorted(int(open_.nkey[x]) for x in n0[0] if x >= 0), [11, 32, 42])
        self.assertFalse(G.cut[[node[k] for k in (51, 52, 53, 54, 61, 62, 63, 64)]].any())

    def city(self, marked=True):
        from types import SimpleNamespace as NS
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d); net = paid_tile(d, marked)
        json.dump([{'id': 'nsw:rail:AAA', 'nodes': [11, 32, 42]}, {'id': 'nsw:rail:BBB', 'nodes': [32]}], open(os.path.join(d, 'stations.json'), 'w'))
        S = NS(id=np.array(['nsw:rail:AAA', 'nsw:rail:BBB']), name=np.array(['A', 'B']), cls=np.array(['rail', 'rail']), kind=np.array(['station', 'station']),
               xy=np.array([[500.0, 600.0], [500.0, 520.0]]))          # B nearer than A to the marks at 11 and 13
        G = A.Graph(net, 'walk', 'metric')
        return NS(graph=lambda mode: G, net=net, ends_at_doors=True, stops=S, net_path=d, root=d, city='test', ends=NS(grid=NS(fwd=fwd_test)))     # a city whose platforms have no source

    def test_a_stations_door_inside_or_cut_off_is_named_and_left_out(self):
        """A station's door that only marked links meet (32) or that lies in a piece the mark cuts off (42) is left out of its
        doors and named (doors_left); a station left with none joins by the 400 m rule, at its marks outside the gates (11
        and 13), and is named with the others so joined. With the bit clear both stations keep every door."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = self.city(); key = lambda i: int(inp.net.nkey[i])
        self.assertEqual({k: sorted(key(x) for x in v) for k, v in Ld.station_doors(inp).items()}, {0: [11]})
        self.assertEqual(Ld.doors_left(inp, [0, 1]), {'nsw:rail:AAA': {'name': 'A', 'doors': [[32, 'inside'], [42, 'cut off']]},
                                                      'nsw:rail:BBB': {'name': 'B', 'doors': [[32, 'inside']]}})
        self.assertEqual(Ld.without_doors(inp, [0, 1]), ['B'])
        n, _ = Ld._stop_attach(inp, NS(cls='rail'), [0, 1])
        self.assertEqual([sorted(key(x) for x in r if x >= 0) for r in n], [[11], [11, 13]])
        old = self.city(marked=False)
        self.assertEqual({k: sorted(int(old.net.nkey[x]) for x in v) for k, v in Ld.station_doors(old).items()}, {0: [11, 32, 42], 1: [32]})
        self.assertEqual(Ld.doors_left(old, [0, 1]), {})

    def test_the_report_names_the_doors_left_out_and_measures_the_mark(self):
        """The load of the walks to and from trains records the doors left out (doorsLeftOut, among the report's
        components' keys), and the report measures the mark on the walking graph: the links left out and their length, the
        nodes only marked links meet, and the nodes and length the mark cuts off."""
        import importlib, inspect
        from modellib import loads as Ld
        M = importlib.import_module('model')
        self.assertIn('doorsLeftOut', M.LOAD_KEYS); self.assertIn("'paidSides'", inspect.getsource(M.run))
        net, open_, node, _ = self.nets()
        self.assertEqual(A.paid_record(net, A.Graph(net, 'walk', 'metric')), {'links': 4, 'km': 0.23, 'inside': 1, 'cutOff': 2, 'cutOffKm': 0.04})
        self.assertEqual(A.paid_record(open_, A.Graph(open_, 'walk', 'metric')), {'links': 0, 'km': 0.0, 'inside': 0, 'cutOff': 0, 'cutOffKm': 0.0})
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        two, rc = RoundNineteen.rail_city(self, root, [30, 80])
        two.net.d[(two.net.a == 30) | (two.net.b == 30), 2] |= np.uint8(N.PAID)
        L, info = Ld.load(two, rc, beta=2.0)
        self.assertEqual(info['doorsLeftOut'], {'vic:rail:RRR': {'name': 'R', 'doors': [[int(two.net.nkey[30]), 'inside']]}})
        self.assertEqual([d[0] for d in info['doors']['vic:rail:RRR']['doors']], [int(two.net.nkey[80])])

    def test_the_choice_is_recorded(self):
        """parameters.json records the rule among the model's choices, the orchestrator's decision as its source; a file
        carrying it keeps the contract."""
        from modellib import params as Pm
        c = Pm.choices()['paidSides']
        self.assertEqual((c['value'], c['standing']), (None, 'assumed')); self.assertIn("byte 2's bit 7", c['fallback']['mark'])
        for w in ("orchestrator's decision", 'inside a station\'s fare gates'): self.assertIn(w, c['src'])
        for w in ('doorsLeftOut', 'every walk', 'cut off'): self.assertIn(w, c['why'])
        pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp)
        P = json.load(open(pj)); P['model']['paidSides'] = c; p = os.path.join(tmp, 'parameters.json'); json.dump(P, open(p, 'w'), indent=1)
        self.assertEqual(Pm.contract_breaches(p), [])


def seg_metres(p, platforms):
    """The straight line from p to the nearest point of the platforms, each a list of (x, y): a closed list an outline (a
    point inside it at nought), two or more points a line, one a point."""
    best = np.inf; p = np.asarray(p, float)
    for pl in platforms:
        q = np.asarray(pl, float)
        if len(q) == 1: best = min(best, float(np.hypot(*(p - q[0])))); continue
        for a, b in zip(q[:-1], q[1:]):
            t = np.clip(np.dot(p - a, b - a) / max(np.dot(b - a, b - a), 1e-12), 0.0, 1.0); best = min(best, float(np.hypot(*(p - a - t * (b - a)))))
    return best


class RoundTwentyPrice(unittest.TestCase):
    """The orchestrator's decision on the review of bake25 (11 December 2026, plan 2157286), item 1: a door costs the straight
    line from the nearest point of its station's platforms times a street's average metre (1 + NOISE / 2 = 1.075), riders
    taking the carriage nearest their way out; the platforms are those the bake writes into its stations.json for each train
    station (N's city13); a station without them is priced from its platforms' middle as before, at the same 1.075, and one
    without that from its point. C2's 1.15 from a single middle had left Parliament's far door with none of 49,414 walks and
    made Melbourne Central's La Trobe Street doors, above the middle, nearly free."""

    def setUp(self):
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); self.before = open(self.pj, 'rb').read()

    def tearDown(self):
        self.assertEqual(open(self.pj, 'rb').read(), self.before)

    LINE = [[450.0, 500.0], [650.0, 500.0]]
    RING = [[500.0, 380.0], [600.0, 380.0], [600.0, 420.0], [500.0, 420.0], [500.0, 380.0]]
    BOX = [[690.0, 990.0], [810.0, 990.0], [810.0, 1010.0], [690.0, 1010.0], [690.0, 990.0]]

    def city(self, a=None, big=None, grp=None, **kw):
        """RoundNineteen's doors_city, A's, Big's and the wharf group's entries carrying the platforms given (lists of [east,
        north] in the bake's metres, as N's city13 writes them; the grid, a hundred-thousandth of a degree a metre, would move
        any point it read as a degree)."""
        from modellib import loads as Ld
        ent = [{'id': 'vic:rail:AAA', 'nodes': [216, 262, 0]}, {'id': 'vic:rail:TTT', 'nodes': [160]}, {'id': 'grp', 'nodes': [81]},
               {'id': 'vic:rail:BIG', 'nodes': list(range(428, 441))}, {'id': 'vic:rail:GON', 'nodes': [99999, 20]}]
        if a is not None: ent[0][Ld.PLATFORMS_FIELD] = a
        if big is not None: ent[3][Ld.PLATFORMS_FIELD] = big
        if grp is not None: ent[2][Ld.PLATFORMS_FIELD] = grp
        return RoundNineteen.doors_city(self, entries=ent, **kw)

    def test_a_door_within_a_platforms_outline_costs_nothing(self):
        """A closed list is the platform's outline, its area: Big's doors within it cost nothing, and one beside it the line
        to its edge; the same points left open are a line round it, from which a door within costs the way to the nearest
        edge."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        def costs(inp):
            n, c = Ld._stop_attach(inp, NS(cls='rail'), [3]); return {int(x): float(y) for x, y in zip(n[0], c[0]) if x >= 0}
        got = costs(self.city(big=[self.BOX]))
        for x in (434, 435, 436): self.assertEqual(got[x], 0.0, x)
        self.assertAlmostEqual(got[433], 1.075 * 40.0, 9); self.assertAlmostEqual(got[437], 1.075 * 40.0, 9)
        self.assertAlmostEqual(costs(self.city(big=[self.BOX[:-1]]))[435], 1.075 * 10.0, 9)

    def test_a_stop_found_by_its_feeds_takes_its_entrys_platforms(self):
        """W, a wharf's timetable stop, finds its entry (a wharf group's) by S's feeds, and the platforms the bake lists for
        that entry price its door: 50 m from W's point, 71 m from the platform at (950, 100)."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = self.city(grp=[[[950.0, 100.0]]]); net = inp.net
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [1]); k = n[0] >= 0
        np.testing.assert_allclose(c[0, k], 1.075 * np.hypot(net.nx[n[0, k]] - 950.0, net.ny[n[0, k]] - 100.0), rtol=1e-12)
        self.assertEqual(Ld.from_point(inp, range(6)), ['Big']); self.assertEqual(Ld.from_middle(inp, range(6)), ['A'])

    def test_a_door_costs_the_walk_from_the_nearest_platform(self):
        """A's doors cost 1.075 times the straight line to the nearest point of its platforms, a line and an outline (door
        0's nearest is the outline's corner, 216's and 262's the line); Big's, from its one platform, a point. A station
        without platforms in the bake's list is priced from its platforms' middle at 1.075, and W from its point; a join of
        the 400 m rule stays free. The factor is a street's average metre, half way along the detour ratio."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        P = json.load(open(self.pj)); det = P['reach']['betweenness']['detour']['value']
        self.assertAlmostEqual(Ld.DOOR_FACTOR, (1.0 + det) / 2.0, 12); self.assertAlmostEqual(Ld.DOOR_FACTOR, 1.0 + A.NOISE / 2.0, 12)
        self.assertEqual(Ld.PLATFORMS_FIELD, 'platforms')
        inp = self.city(a=[self.LINE, self.RING], big=[[[700.0, 950.0]]]); net = inp.net
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [0, 1, 2, 3, 4])
        for x in (0, 216, 262):
            self.assertAlmostEqual(float(c[0][n[0] == x][0]), 1.075 * seg_metres((net.nx[x], net.ny[x]), [self.LINE, self.RING]), 9, x)
        self.assertAlmostEqual(float(c[0][n[0] == 0][0]), 1.075 * np.hypot(500.0, 380.0), 9)
        self.assertAlmostEqual(float(c[0][n[0] == 262][0]), 1.075 * 100.0, 9)
        k = n[3] >= 0; np.testing.assert_allclose(c[3, k], 1.075 * np.hypot(net.nx[n[3, k]] - 700.0, net.ny[n[3, k]] - 950.0), rtol=1e-12)
        k = n[1] >= 0; np.testing.assert_allclose(c[1, k], 1.075 * np.hypot(net.nx[n[1, k]] - 900.0, net.ny[n[1, k]] - 100.0), rtol=1e-12)
        self.assertTrue(np.all(c[2][n[2] >= 0] == 0.0))
        mid = self.city(); n2, c2 = Ld._stop_attach(mid, NS(cls='rail'), [0])
        self.assertAlmostEqual(float(c2[0][n2[0] == 262][0]), 1.075 * np.hypot(50.0, 100.0), 9)          # from the timetable's middle (550, 500)
        self.assertEqual(Ld.from_point(inp, range(6)), ['W']); self.assertEqual(Ld.from_middle(inp, range(6)), [])
        self.assertEqual(Ld.from_point(mid, range(6)), ['Big', 'W']); self.assertEqual(Ld.from_middle(mid, range(6)), ['A'])

    def test_the_timetable_is_read_only_for_a_station_without_platforms(self):
        """Where every station with doors has its platforms in the bake's list, the middles' source is never read, and its
        missing stops nothing; where one lacks them, it is read once a run and its missing stops the run. An empty list is
        no platforms."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        ent = [{'id': 'vic:rail:AAA', 'nodes': [216, 262, 0], 'platforms': [self.LINE]}, {'id': 'vic:rail:BIG', 'nodes': list(range(428, 441)), 'platforms': [[[700.0, 950.0]]]}]
        with unittest.mock.patch.object(Ld.Pf, 'platforms', side_effect=AssertionError('read')):
            inp = RoundNineteen.doors_city(self, entries=ent, timetable=False)
            Ld._stop_attach(inp, NS(cls='rail'), [0, 1, 2, 3, 4]); Ld.joins_key(inp, NS(cls='rail', kind='stops')); Ld.from_point(inp, range(6)); Ld.from_middle(inp, range(6))
        empty = RoundNineteen.doors_city(self, entries=[dict(ent[0], platforms=[])] + ent[1:], timetable=False)
        with self.assertRaises(SystemExit) as e: Ld._stop_attach(empty, NS(cls='rail'), [0])
        self.assertIn('ptv-gtfs.zip', str(e.exception))
        with unittest.mock.patch.object(Ld.Pf, 'platforms', wraps=Ld.Pf.platforms) as P:
            once = RoundNineteen.doors_city(self, entries=[dict(ent[0], platforms=[])] + ent[1:])
            Ld._stop_attach(once, NS(cls='rail'), [0, 3]); Ld.joins_key(once, NS(cls='rail', kind='stops')); Ld.from_middle(once, range(6))
        self.assertEqual(P.call_count, 1); self.assertEqual(Ld.from_middle(once, range(6)), ['A'])

    def test_the_price_is_keyed(self):
        """The joins' key, on which the loads, the people set down and the decay rest, names the rule and the factor and moves
        with a platform moved a tenth of a metre, the bake's rounding, or added, and stands when they stand."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        rail = NS(cls='rail', kind='stops')
        k0 = Ld.joins_key(self.city(a=[self.LINE]), rail)
        self.assertEqual(Ld.joins_key(self.city(a=[self.LINE]), rail), k0)
        self.assertIn(Ld.DOOR_FACTOR, k0); self.assertEqual(Ld.DOORS, 'priced2'); self.assertIn('priced2', k0)
        moved = [[450.0, 500.1], [650.0, 500.1]]
        self.assertNotEqual(Ld.joins_key(self.city(a=[moved]), rail), k0)
        self.assertNotEqual(Ld.joins_key(self.city(a=[self.LINE], big=[[[700.0, 950.0]]]), rail), k0)
        self.assertNotEqual(Ld.joins_key(self.city(), rail), k0)

    def test_the_split_says_what_its_doors_are_priced_from(self):
        """The report's split of a station's walks among its doors gives each door's metres from what it is priced from and
        names it: the nearest point of the platforms (`platforms`), their middle (`middle`), the stop's point or the 400 m
        rule; the load names the stations priced from the middle (fromMiddle, among the report's keys)."""
        import importlib
        from modellib import loads as Ld
        M = importlib.import_module('model')
        self.assertIn('fromMiddle', M.LOAD_KEYS)
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        two, rc = RoundNineteen.rail_city(self, root, [30, 80]); p = os.path.join(two.net_path, 'stations.json')
        ent = json.load(open(p)); ent[1]['platforms'] = [[[200.0, 200.0], [300.0, 200.0]]]; json.dump(ent, open(p, 'w'))
        L, info = Ld.load(two, rc, beta=2.0)
        r = info['doors']['vic:rail:RRR']; self.assertEqual(r['from'], 'platforms'); self.assertEqual((info['fromMiddle'], info['fromPoint']), ([], []))
        want = {int(two.net.nkey[x]): round(seg_metres((two.net.nx[x], two.net.ny[x]), [[(200.0, 200.0), (300.0, 200.0)]]), 1) for x in (30, 80)}
        self.assertEqual({d[0]: d[1] for d in r['doors']}, want)
        mid, _ = RoundNineteen.rail_city(self, tempfile.mkdtemp(dir=root), [30, 80])
        L, info = Ld.load(mid, rc, beta=2.0); self.assertEqual((info['doors']['vic:rail:RRR']['from'], info['fromMiddle']), ('middle', ['R']))

    def test_the_choice_names_the_rule_and_its_sources(self):
        """parameters.json records the price: the factor, from the nearest platform, else the middle, else the point; the
        orchestrator's decision and the bake's stations.json among its sources, the two sources of the middles kept; a file
        carrying it keeps the contract."""
        from modellib import params as Pm, loads as Ld
        c = Pm.choices()['doorPrice']
        self.assertEqual((c['value'], c['standing']), (None, 'assumed')); self.assertEqual(c['fallback']['factor'], Ld.DOOR_FACTOR)
        self.assertIn('nearest', c['fallback']['from']); self.assertIn('middle', c['fallback']['else'])
        for w in ('stations.json', 'ptv-gtfs', 'CC BY 4.0', 'ODbL 1.0', "orchestrator's decision on the review of bake25"): self.assertIn(w, c['src'])
        for w in ('nearest point', '1.075', 'Parliament', 'La Trobe'): self.assertIn(w, c['why'])
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); P = json.load(open(self.pj)); P['model']['doorPrice'] = c
        p = os.path.join(tmp, 'parameters.json'); json.dump(P, open(p, 'w'), indent=1)
        self.assertEqual(Pm.contract_breaches(p), [])


class RoundTwentyClause(unittest.TestCase):
    """The orchestrator's decision on the review of bake25 (11 December 2026), item 3: "it lays fewer where fewer are about"
    is judged on the mean of the two seeds' centre scales, as the figure is; with one seed only, its own scale decides. On
    bake25 Sydney's seeds had 1.2471 and 1.2610, either side of the line at 1.25, and the written page (seed 1) lacked the
    clause its pair's had; their mean, 1.254, gives it to both."""

    def setUp(self):
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); self.before = open(self.pj, 'rb').read()

    def tearDown(self):
        self.assertEqual(open(self.pj, 'rb').read(), self.before)

    def scratch(self, kept=0.7):
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        P = json.load(open(self.pj)); P['model']['sentenceFigure']['sydney'] = {'value': kept}
        json.dump(P, open(os.path.join(tmp, 'shared', 'movement', 'parameters.json'), 'w'), indent=1)
        return tmp

    def figures(self, root, bake):
        """sentence_figure on the scratch root for a pair keyed `bake`: fig(seed, own figure, centre scale, move) -> the rate."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        def fig(seed, own, scale, move):
            with unittest.mock.patch.object(M, 'figure_bake', lambda inp, city: dict(bake)):
                out, put = M.sentence_figure('sydney', {'walksAPerson': own, 'scale': scale}, NS(seed=seed, root=root), move, record=False)
                if put: put()
            return out
        return fig

    @staticmethod
    def page(s, rate):
        import importlib
        M = importlib.import_module('model')
        return M.centre_words({'forms': {'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': s}}}}, 'fitCouncils': [{'name': 'Sydney', 'sites': 90}],
                               'km': {'ratio': 1.6}, 'centreRate': rate}, 'sydney')

    def test_the_clause_is_judged_on_the_seeds_mean_scale(self):
        """Each seed records its centre scale beside its figure; the first seed's run, with one seed recorded, judges on its own
        scale; the second's, and the first's written from its loads, on the pair's mean; the page says the clause on the
        scale the report gives for it."""
        from modellib import params as Pm
        root = self.scratch(); bake = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'}; fig = self.figures(root, bake)
        one = fig(1, 0.819, 1.24714, True)
        self.assertEqual((one['clauseScale'], one['clauseFrom']), (1.2471, "this seed's own scale"))       # to four places (round twenty-one, item 6)
        two = fig(2, 0.8273, 1.26098, True)
        self.assertEqual(two['clauseScale'], round((1.2471 + 1.2610) / 2, 4)); self.assertEqual(two['clauseFrom'], "the mean of the first two seeds' centre scales")
        self.assertEqual({k: v['centreScale'] for k, v in Pm.figure_seeds('sydney', root).items()}, {'1': 1.2471, '2': 1.261})     # to four places, as the report gives it
        written = fig(1, 0.819, 1.24714, False)
        self.assertEqual(written['clauseScale'], 1.254)
        says = 'it lays fewer where fewer are about, and'
        self.assertIn(says, self.page(1.2471, {'walksAPerson': 0.819, 'written': 0.8, 'clauseScale': written['clauseScale']}))
        self.assertNotIn(says, self.page(1.2610, {'walksAPerson': 0.8273, 'written': 0.8, 'clauseScale': 1.2471}))
        self.assertIn(says, self.page(1.2610, {'walksAPerson': 0.8273, 'written': 0.8}))           # a report without it: the form's own scale
        self.assertIn('it lays more where fewer are about', self.page(1.3, {'walksAPerson': 0.8, 'written': 0.8, 'clauseScale': 0.79}))     # the pair's scale says which way

    def test_with_one_seed_its_own_scale_decides(self):
        """A seed of another bake, or one recorded before its scale was, makes no pair for the clause: the run's own scale
        decides."""
        root = self.scratch(); fig = self.figures(root, {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'})
        fig(1, 0.819, 1.2471, True); fig(2, 0.8273, 1.2610, True)
        other = self.figures(root, {'network': 'n2', 'city': 'c', 'code': 'x', 'inputs': 'y'})(1, 0.819, 1.2471, False)
        self.assertEqual((other['clauseScale'], other['clauseFrom']), (1.2471, "this seed's own scale"))
        p = os.path.join(root, 'shared', 'movement', 'parameters.json'); P = json.load(open(p)); P['model']['sentenceFigure']['sydney']['seeds']['1'].pop('centreScale')
        json.dump(P, open(p, 'w'), indent=1)
        old = fig(1, 0.819, 1.2471, False); self.assertEqual((old['clauseScale'], old['clauseFrom']), (1.2471, "this seed's own scale"))


class RoundTwentyFragments(unittest.TestCase):
    """The orchestrator's decision on the review of bake25 (11 December 2026), item 4: with the joins rule on, a listed door
    off the main piece and the places apart is passed over, and a station left with none joins the nearest ordinary nodes, as
    a cell does. Box Hill's one door lay on a fragment, its walks began at three ordinary nodes beside it, its split was
    labelled "from platforms" and the report named Caroline Springs alone. Each such station is now named, with the doors it
    lost and whether it fell back to the nearest nodes, and its split is labelled for what it is; the fall-back is kept."""

    BLOCK = {0, 1, 21, 22}

    def city(self, joins=True):
        """RoundNineteen's doors_city with the 2 x 2 block at its corner (nodes 0, 1, 21 and 22) cut off as a fragment: A's door
        0 lies on it, and node 1, Gone's one door."""
        ent = [{'id': 'vic:rail:AAA', 'nodes': [216, 262, 0]}, {'id': 'grp', 'nodes': [81]}, {'id': 'vic:rail:BIG', 'nodes': list(range(428, 441))},
               {'id': 'vic:rail:GON', 'nodes': [1]}]
        inp = RoundNineteen.doors_city(self, entries=ent); net = inp.net
        cut = np.isin(net.a, list(self.BLOCK)) != np.isin(net.b, list(self.BLOCK)); net.d[cut, 1] &= np.uint8(0xFF ^ N.WALK)
        G = A.Graph(net, 'walk', 'metric'); inp.graph = lambda mode: G; inp.ends_at_doors = joins
        return inp

    def test_a_station_whose_doors_lie_on_a_fragment_is_named(self):
        """A loses door 0 and joins its other two at their prices; Gone loses its one door and joins the nearest nodes within
        60 m of its point at their distance. Both are named, with the doors lost and whether they fell back; a station whose
        doors all join is not. With the joins rule off, nothing is passed over and nothing named."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = self.city(); net = inp.net
        n, c = Ld._stop_attach(inp, NS(cls='rail'), [0, 1, 2, 3, 4])
        self.assertEqual(sorted(int(x) for x in n[0] if x >= 0), [216, 262])
        g = n[4][n[4] >= 0]; self.assertTrue(len(g) > 0); self.assertNotIn(1, g.tolist())
        np.testing.assert_allclose(c[4][n[4] >= 0], np.hypot(net.nx[g] - 900.0, net.ny[g] - 600.0) + 0.0, atol=1e-6)
        self.assertTrue(np.all(np.hypot(net.nx[g] - 900.0, net.ny[g] - 600.0) <= 60.0))
        want = {'vic:rail:AAA': {'name': 'A', 'listed': 3, 'lost': 1, 'doors': [0], 'fellBack': False},
                'vic:rail:GON': {'name': 'Gone', 'listed': 1, 'lost': 1, 'doors': [1], 'fellBack': True}}
        self.assertEqual(Ld.doors_on_fragments(inp, [0, 1, 2, 3, 4]), want)
        self.assertEqual(Ld.doors_on_fragments(self.city(), [4, 3]), {'vic:rail:GON': want['vic:rail:GON']})        # read without a join made first
        self.assertEqual(Ld.without_doors(inp, [0, 1, 2, 3, 4]), ['C'])
        off = self.city(joins=False); n2, _ = Ld._stop_attach(off, NS(cls='rail'), [0, 4])
        self.assertEqual(sorted(int(x) for x in n2[0] if x >= 0), [0, 216, 262]); self.assertEqual(Ld.doors_on_fragments(off, [0, 1, 2, 3, 4]), {})

    def test_the_split_says_a_station_fell_back(self):
        """The split of a station that fell back says so (`nodes`), each node's metres from the stop's point; the load names
        the stations (doorsOnFragments, among the report's keys), and a station that lost some doors keeps its price's
        label."""
        import importlib
        from modellib import loads as Ld
        M = importlib.import_module('model'); self.assertIn('doorsOnFragments', M.LOAD_KEYS)
        root = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, root)
        for doors, lost, fell, how in (([80], 1, True, 'nodes'), ([30, 80], 1, False, 'middle'), ([30], 0, False, 'middle')):
            inp, rc = RoundNineteen.rail_city(self, tempfile.mkdtemp(dir=root), doors); net = inp.net
            blk = [70, 71, 79, 80]; cut = np.isin(net.a, blk) != np.isin(net.b, blk); net.d[cut, 1] &= np.uint8(0xFF ^ N.WALK)
            inp.graph('walk'); inp.ends_at_doors = True; inp.joins_rule = lambda: 'doors-test'          # the joins rule on, a building far off
            inp.doors = lambda: EndsWherePeopleComeOut.doors(['main'], [(5000.0, 5000.0)], poly=((4990.0, 4990.0), (5010.0, 4990.0), (5010.0, 5010.0), (4990.0, 5010.0)))
            L, info = Ld.load(inp, rc, beta=2.0); r = info['doors']['vic:rail:RRR']
            self.assertEqual(r['from'], how, doors)
            got = info['doorsOnFragments']
            if lost: self.assertEqual(got, {'vic:rail:RRR': {'name': 'R', 'listed': len(doors), 'lost': 1, 'doors': [80], 'fellBack': fell}}, doors)
            else: self.assertEqual(got, {}, doors)
            if fell:
                self.assertNotIn(80, [d[0] for d in r['doors']])
                self.assertEqual({d[0]: d[1] for d in r['doors']}, {d[0]: round(float(np.hypot(net.nx[d[0]] - 200.0, net.ny[d[0]] - 200.0)), 1) for d in r['doors']})


class RoundTwentyOne(unittest.TestCase):
    """Round twenty-one: the orchestrator's decisions on the review of round twenty and bake26 (11 December 2026, plan
    2fc37f2): the review's findings 6 and 7."""

    def setUp(self):
        self.pj = os.path.join(ROOT, 'shared', 'movement', 'parameters.json'); self.before = open(self.pj, 'rb').read()

    def tearDown(self):
        self.assertEqual(open(self.pj, 'rb').read(), self.before)

    BOWTIE = [[500.0, 380.0], [600.0, 420.0], [600.0, 380.0], [500.0, 420.0], [500.0, 380.0]]

    def test_a_platform_the_shape_cannot_read_stops_the_run_naming_the_station(self):
        """Item 5 (the review's 7c): platform_shape stops the run, naming the station, on a platform it cannot read as [east,
        north] pairs (an odd count of numbers, a point of one number or of three), on a number that is not finite, and on an
        outline that crosses itself; before, the first stopped with numpy's message and the others were measured without a
        word. The forms it reads are read as before."""
        import shapely
        from modellib import loads as Ld
        L, R = RoundTwentyPrice.LINE, RoundTwentyPrice.RING
        bad = {'pairs': ([[450.0, 500.0, 650.0]], [[[450.0, 500.0, 1.0], [650.0, 500.0, 1.0]]], [[[450.0, 500.0], [650.0]]], [['east', 'north']]),
               'finite': ([[[450.0, float('nan')], [650.0, 500.0]]], [[[450.0, 500.0], [float('inf'), 500.0]]], [[[450.0, None], [650.0, 500.0]]]),
               'crosses': ([self.BOWTIE], [L, self.BOWTIE])}
        words = {'pairs': 'not a list of [east, north] pairs', 'finite': 'a number that is not finite', 'crosses': 'an outline that crosses itself'}
        for why, cases in bad.items():
            for pl in cases:
                with self.assertRaises(SystemExit, msg=(why, pl)) as e: Ld.platform_shape(pl, 'Here (vic:rail:HHH)')
                self.assertIn('Here (vic:rail:HHH)', str(e.exception)); self.assertIn(words[why], str(e.exception))
        self.assertTrue(Ld.platform_shape([R]).equals(shapely.Polygon(R)))
        self.assertTrue(Ld.platform_shape([L]).equals(shapely.LineString(L)))
        self.assertTrue(Ld.platform_shape([[450.0, 500.0, 650.0, 500.0]]).equals(shapely.LineString(L)))      # a flat list of pairs, as reshape reads it
        self.assertTrue(Ld.platform_shape([[[700.0, 950.0]]]).equals(shapely.Point(700.0, 950.0)))
        self.assertTrue(Ld.platform_shape([L, [], R]).equals(shapely.union_all([shapely.LineString(L), shapely.Polygon(R)])))
        self.assertIsNone(Ld.platform_shape([[]]))

    def test_the_station_named_is_the_one_whose_platform_is_refused(self):
        """A run that reads the bake's lists stops on A's crossed outline, naming A and its entry's id."""
        from types import SimpleNamespace as NS
        from modellib import loads as Ld
        inp = RoundTwentyPrice.city(self, a=[RoundTwentyPrice.LINE, self.BOWTIE])
        with self.assertRaises(SystemExit) as e: Ld._stop_attach(inp, NS(cls='rail'), [0])
        self.assertIn('A (vic:rail:AAA)', str(e.exception)); self.assertIn('crosses itself', str(e.exception))

    def test_the_reports_clause_scale_is_to_four_places(self):
        """Item 6 (the review's 7d): the report's clauseScale is the pair's mean to four places, as each seed's scale is
        recorded (bake26's Sydney: 1.2108 and 1.1919, 1.2014 and not 1.2013500000000001), and a seed's own to four places."""
        root = RoundTwentyClause.scratch(self); bake = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'}
        fig = RoundTwentyClause.figures(self, root, bake)
        self.assertEqual(fig(1, 0.794, 1.210812, True)['clauseScale'], 1.2108)
        two = fig(2, 0.782, 1.191949, True); self.assertEqual(two['clauseScale'], 1.2014); self.assertEqual(repr(two['clauseScale']), '1.2014')
        self.assertEqual(fig(1, 0.794, 1.210812, False)['clauseScale'], 1.2014)

    def test_the_middles_words_say_what_it_reads(self):
        """Item 4 (the review's 7b): the timetable's regional feed (folder 1) gives no platform_code column, so every middle
        is the metropolitan trains' and a station only V/Line serves has none. The reader takes what a feed like the real one
        gives, and its words, and the choice's source in parameters.json, say so."""
        import zipfile, io
        from modellib import platforms as Pf, params as Pm
        z = os.path.join(tempfile.mkdtemp(), 'ptv-gtfs.zip'); self.addCleanup(shutil.rmtree, os.path.dirname(z))
        def feed(head, rows):
            b = io.BytesIO()
            with zipfile.ZipFile(b, 'w') as f: f.writestr('stops.txt', ','.join(head) + '\n' + ''.join(','.join(r) + '\n' for r in rows))
            return b.getvalue()
        with zipfile.ZipFile(z, 'w') as Z:
            Z.writestr('1/google_transit.zip', feed(['stop_id', 'stop_name', 'stop_lat', 'stop_lon', 'location_type', 'parent_station'],
                                                    [['vic:rail:VVV', 'V', '-37.8', '144.9', '0', '']]))
            Z.writestr('2/google_transit.zip', feed(['stop_id', 'stop_name', 'stop_lat', 'stop_lon', 'location_type', 'parent_station', 'platform_code'],
                                                    [['11', 'A', '-37.81', '144.95', '0', 'vic:rail:AAA', '1']]))
        self.assertEqual(Pf.read_ptv(z), {'11': [-37.81, 144.95, 'vic:rail:AAA']})
        src = Pm.choices()['doorPrice']['src']
        self.assertNotIn("the regional and metropolitan trains' platforms by their codes", src)
        for w in ("the platforms by their codes, which only its metropolitan trains' feed gives", 'a station only V/Line serves has none', 'CC BY 4.0'): self.assertIn(w, src)
        for doc in (Pf.__doc__, Pf.read_ptv.__doc__): self.assertIn('only the metropolitan', ' '.join(doc.lower().split()))

    def test_more_or_fewer_is_judged_on_the_seeds_mean_median(self):
        """Item 2 (the review's finding 6): "more" or "fewer" people on foot than the survey records is judged on the laid
        form's median ratio at the sites left out, the mean of the first two seeds' where both are recorded, as the figure
        and the clause are. Each seed records its median beside its figure and scale, to three places as the fit gives it;
        with one seed, or a seed recorded without its median (bake26's), the run's own decides. On bake26 Sydney's seeds
        found 0.702 and 0.696, Melbourne's 0.45 and 0.452, the words turning at 1."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import params as Pm
        M = importlib.import_module('model')
        forms = lambda med: {'chosen': 'centre', 'forms': {'laid': {'scales': {'walk.centre': 0.0}, 'leftOut': {'medianRatio': med}}, 'centre': {'scales': {'walk.centre': 2.0}}}}
        info = {'rate': {'cells': 3, 'present': 100.0, 'sent': 80.0, 'laid': 70.0}}
        self.assertEqual(M.centre_rate(forms(0.702), info)['laidMedian'], 0.702)
        self.assertIsNone(M.centre_rate({'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': 2.0}}}}, info)['laidMedian'])
        self.assertEqual(Pm.seeds_with('sydney', 1, 0.794, {'network': 'n'}, RoundTwentyClause.scratch(self), scale=1.21, median=0.70249)['1']['laidMedian'], 0.702)
        root = RoundTwentyClause.scratch(self); bake = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'}
        def fig(seed, own, scale, med, move):
            with unittest.mock.patch.object(M, 'figure_bake', lambda inp, city: dict(bake)):
                out, put = M.sentence_figure('sydney', {'walksAPerson': own, 'scale': scale, 'laidMedian': med}, NS(seed=seed, root=root), move, record=False)
                if put: put()
            return out
        one = fig(1, 0.794, 1.2108, 1.004, True)
        self.assertEqual((one['surveyMedian'], one['surveyMedianFrom']), (1.004, "this seed's own median"))
        two = fig(2, 0.782, 1.1919, 0.99, True)
        self.assertEqual((two['surveyMedian'], two['surveyMedianFrom']), (0.997, "the mean of the first two seeds' medians"))
        self.assertEqual({k: v.get('laidMedian') for k, v in Pm.figure_seeds('sydney', root).items()}, {'1': 1.004, '2': 0.99})
        self.assertEqual(fig(1, 0.794, 1.2108, 1.004, False)['surveyMedian'], 0.997)         # the first seed written from its loads
        page = lambda own, cr: M.centre_words({'forms': {'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': 1.2}}, 'laid': {'leftOut': {'medianRatio': own}}}},
                                               'fitCouncils': [{'name': 'Sydney', 'sites': 90}], 'km': {'ratio': 1.6}, 'centreRate': cr}, 'sydney')
        base = {'walksAPerson': 0.79, 'written': 0.8, 'clauseScale': 1.2}
        self.assertIn('the counts find more people on foot', page(1.004, base | {'surveyMedian': 0.997}))
        self.assertIn('the counts find fewer people on foot', page(0.99, base | {'surveyMedian': 1.002}))
        self.assertIn('the counts find fewer people on foot', page(1.004, base))                # a report without it: the form's own
        p = os.path.join(root, 'shared', 'movement', 'parameters.json'); P = json.load(open(p)); P['model']['sentenceFigure']['sydney']['seeds']['1'].pop('laidMedian')
        json.dump(P, open(p, 'w'), indent=1)
        old = fig(1, 0.794, 1.2108, 1.004, False); self.assertEqual((old['surveyMedian'], old['surveyMedianFrom']), (1.004, "this seed's own median"))
        self.assertEqual(old['clauseScale'], 1.2014)                                             # the scales' pair stands
        self.assertIn("its laid form's median", Pm.FIGURE_SRC)

    @staticmethod
    def kept():
        """Four kept walking classes: a morning peak, a midday hump, an evening peak, and the midday hump again busier at the
        weekend (level 1.4 against 0.5)."""
        h = np.arange(24); g = lambda c, w: np.exp(-0.5 * ((h - c) / w) ** 2) + 0.02
        C = lambda s, key, w, sat=0.5: Observed.C(s / s.sum(), sat) | {'key': key, 'weather': w}
        return [C(g(8, 1.5), 'walk.commute.01', 'commute'), C(g(13, 3.0), 'walk.utility.02', 'utility'),
                C(g(17, 1.5), 'walk.recreation.03', 'recreation'), C(g(13, 3.0), 'walk.utility.04', 'utility', sat=1.4)]

    def test_a_counted_class_takes_the_kept_class_nearest_its_counted_hours(self):
        """Item 3 (the review's 7e): a class of its own takes its tidal, daylight, weather and children from the kept class
        nearest the site's counted hours, compared on those hours alone: the shares of the hours counted on each kind of
        day, and a weekend day counted over the weekday. A single hour on one kind of day tells no class apart."""
        from modellib import observed as O
        K = self.kept(); mine = list(enumerate(K)); h = np.arange(24)
        y = np.full((3, 24), np.nan); y[0, 6:11] = 900.0 * np.exp(-0.5 * ((h[6:11] - 8) / 1.5) ** 2)       # a morning counted from 6 to 10
        self.assertEqual(O.nearest_class(y, mine), 0)
        hump = np.exp(-0.5 * ((h[10:17] - 13) / 3.0) ** 2)
        busy = np.full((3, 24), np.nan); busy[0, 10:17] = 500.0 * hump; busy[1, 10:17] = 1.4 * busy[0, 10:17]
        quiet = busy.copy(); quiet[1, 10:17] = 0.5 * busy[0, 10:17]
        self.assertEqual((O.nearest_class(busy, mine), O.nearest_class(quiet, mine)), (3, 1))     # one shape, told apart by the weekend
        late = np.full((3, 24), np.nan); late[0, 8] = 50.0; late[1, 17] = 400.0                 # an hour each, at different hours: the weekend's ratio
        self.assertEqual(O.nearest_class(late, mine), 2 if O.counted_distance(late, K[2]) < O.counted_distance(late, K[3]) else 3)
        one = np.full((3, 24), np.nan); one[0, 8] = 120.0
        self.assertIsNone(O.counted_distance(one, K[0])); self.assertIsNone(O.nearest_class(one, mine))
        zero = np.full((3, 24), np.nan); zero[0, 6:11] = 0.0; self.assertIsNone(O.nearest_class(zero, mine))

    def test_two_seeds_give_a_counted_site_the_same_base(self):
        """The base moved with the seed: it was the kept class the site's first link fell nearest on that seed's week. Two
        seeds whose weeks put the first link in different kept classes now give the site the same base, the one nearest
        its counted hours, which the report names (observedCheck.ownBases)."""
        import importlib
        from types import SimpleNamespace as NS
        M = importlib.import_module('model')
        K = self.kept()
        y = np.full((3, 24), np.nan); y[0, 6:22] = np.linspace(50, 200, 16); y[1, 10:16] = 400.0        # like no kept class: it waits
        T = NS(hours=y[None], sites=[NS(src='com-pedestrian-hourly', name='Swanston St')])
        got = []
        for lab, model_week in ((np.array([1, 2]), 1.0), (np.array([2, 1]), 3.0)):          # two seeds: their links' classes and weeks
            out = np.zeros((2, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 80.0])); out[:, 1] = lab + 1; out[:, 3] = 3
            waiting, ck, every = M.observe(T, 'walk', {0: np.array([0, 1])}, {0: model_week * np.ones((3, 24)), 1: np.ones((3, 24))}, lab, out, K, 0)
            self.assertEqual(ck['waiting'], 1)
            got.append((waiting[0]['base']['key'], waiting[0]['baseHow']))
            self.assertEqual(K[int(lab[0])]['key'], ['walk.utility.02', 'walk.recreation.03'][len(got) - 1])     # the first link's: the old rule's base
        self.assertEqual(got[0], got[1])
        from modellib import observed as O
        self.assertEqual(got[0], (K[O.nearest_class(y, list(enumerate(K)))]['key'], 'counted hours'))
        # place_own makes the class from it and names it in the report
        classes = [None] + K; summ = {'walk': {'observedCheck': {'hoursAfter': [0, 0, 0], 'weekendAfter': [0, 0, 0]}}}
        out = np.zeros((2, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 80.0])); out[:, 1] = 1; out[:, 3] = 3
        waiting, ck, every = M.observe(T, 'walk', {0: np.array([0, 1])}, {0: np.ones((3, 24)), 1: np.ones((3, 24))}, np.array([0, 0]), out, K, 0)
        self.assertEqual(M.place_own({'walk': (np.arange(2), out)}, classes, {'walk': (waiting, every)}, summ), 1)
        base = K[O.nearest_class(y, list(enumerate(K)))]
        self.assertEqual({k: classes[-1][k] for k in ('tidal', 'daylight', 'weather')}, {k: base[k] for k in ('tidal', 'daylight', 'weather')})
        self.assertEqual(summ['walk']['observedCheck']['ownBases'], [{'class': 'walk.counted.01', 'base': base['key'], 'how': 'counted hours', 'site': 'Swanston St',
                                                                       'park': False, 'weather': base['weather']}])

    def test_a_site_whose_hours_tell_none_apart_takes_its_sources_commonest(self):
        """A waiting site whose hours tell no kept class apart takes the kept class nearest most often among the counted
        sites of its mode and source, the lower index on a tie; with none, the mode's first."""
        from modellib import observed as O
        K = self.kept(); mine = list(enumerate(K)); h = np.arange(24)
        def site(c, src, n=1.0):
            y = np.full((3, 24), np.nan); y[0, 6:20] = n * 1000.0 * np.asarray(K[c]['weekday'])[6:20]; return {'y': y, 'mode': 'walk', 'src': src}
        one = np.full((3, 24), np.nan); one[0, 8] = 120.0
        w = {'y': one, 'mode': 'walk', 'src': 'a'}
        pool = [site(2, 'a'), site(2, 'a', 2.0), site(0, 'a'), site(1, 'b'), site(1, 'b'), site(1, 'b'), w]
        self.assertEqual(O.bases([w], mine, pool), [(2, "its source's")])
        self.assertEqual(O.bases([w], mine, [site(0, 'a'), site(2, 'a'), w]), [(0, "its source's")])          # a tie: the lower
        self.assertEqual(O.bases([dict(w, src='c')], mine, pool), [(0, "its source's")])                     # none of its source
        self.assertEqual(O.bases([site(1, 'a')], mine, pool), [(1, 'counted hours')])

    def test_the_kilometres_words_take_the_mean_of_the_two_writes(self):
        """Item 2 (the review's finding 6): the kilometres' words take the mean of the first two seeds' walking kilometres
        over the survey's. The ratio is made at the write, so each write records its own on its seed's record of this bake
        (params.record_km) and takes the other's where it is recorded (model.km_pair), else its own; the report gives the
        ratio the words take (km.sentenceRatio) and the check reads it back. Seeds that find 2.045 and 2.058 would say
        "twice" on one page and "2.1 times" on the other; their mean, 2.0515, says "2.1 times" on both."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import params as Pm
        M = importlib.import_module('model')
        root = RoundTwentyClause.scratch(self); bake = {'network': 'n', 'city': 'c', 'code': 'x', 'inputs': 'y'}
        fig = RoundTwentyClause.figures(self, root, bake)
        fig(1, 0.794, 1.2108, True); fig(2, 0.782, 1.1919, True)
        def words(seed, own):
            with unittest.mock.patch.object(M, 'figure_bake', lambda inp, city: dict(bake)): return M.km_pair('sydney', NS(seed=seed, root=root), own)
        self.assertEqual(words(2, 2.058), {'sentenceRatio': 2.058, 'sentenceRatioFrom': "this seed's own write"})       # seed 1 not yet written
        self.assertTrue(Pm.record_km('sydney', 2, 2.058, bake, root))
        self.assertEqual(words(1, 2.045), {'sentenceRatio': 2.0515, 'sentenceRatioFrom': "the mean of the first two seeds' writes"})
        self.assertTrue(Pm.record_km('sydney', 1, 2.0449, bake, root))
        self.assertEqual(words(2, 2.058)['sentenceRatio'], 2.0515)                                    # seed 2 written again: the same
        self.assertEqual({k: v['kmRatio'] for k, v in Pm.figure_seeds('sydney', root).items()}, {'1': 2.045, '2': 2.058})
        self.assertEqual(words(3, 2.07)['sentenceRatio'], 2.07)                                       # a third seed: its own
        self.assertFalse(Pm.record_km('sydney', 1, 2.1, bake | {'network': 'other'}, root))           # another bake's: nothing recorded
        self.assertFalse(Pm.record_km('sydney', 3, 2.1, bake, root))
        with unittest.mock.patch.object(M, 'figure_bake', lambda inp, city: dict(bake, network='other')):
            self.assertEqual(M.km_pair('sydney', NS(seed=1, root=root), 2.045)['sentenceRatio'], 2.045)
        P = json.load(open(os.path.join(root, 'shared', 'movement', 'parameters.json')))['model']['sentenceFigure']['sydney']
        self.assertEqual((P['value'], P['src'], P['seeds']['1']['figure'], P['seeds']['2']['centreScale']), (0.8, Pm.FIGURE_SRC, 0.794, 1.1919))     # the rest kept
        # the page and its check take the pair's ratio
        m = lambda km: {'forms': {'chosen': 'centre', 'forms': {'centre': {'scales': {'walk.centre': 1.2}}}}, 'fitCouncils': [{'name': 'Sydney', 'sites': 90}],
                        'km': km, 'centreRate': {'walksAPerson': 0.79, 'written': 0.8, 'clauseScale': 1.2}}
        own, both = m({'ratio': 2.045}), m({'ratio': 2.045, 'sentenceRatio': 2.0515})
        self.assertIn('walks twice the kilometres', M.centre_words(own, 'sydney'))
        h = M.centre_words(both, 'sydney'); self.assertIn('walks 2.1 times the kilometres', h)
        self.assertEqual(M.check_how(both, h), []); self.assertTrue(M.check_how(both, M.centre_words(own, 'sydney')))
        self.assertIn('kilometres over the survey', Pm.FIGURE_SRC)

    def test_the_chain_ends_with_seed_2_written_again_and_both_pages_agree(self):
        """The chain (round twenty-one, item 2): seed 1 fits with --parameters, seed 2 runs with --parameters and writes,
        seed 1 writes, and seed 2 writes again without --parameters; seed 2's first page takes its own kilometres, and the
        last two take the mean, each write recording its own."""
        import importlib
        from modellib import params as Pm, report as R
        M = importlib.import_module('model'); bp = TheBakesPieces('test_run_hands_on_what_its_pieces_make')
        tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, tmp); os.makedirs(os.path.join(tmp, 'shared', 'movement'))
        shutil.copy(self.pj, os.path.join(tmp, 'shared', 'movement', 'parameters.json'))
        kms, got = {1: 2.045, 2: 2.058}, []
        def stop(city, rep, movement, *a): got.append(dict(rep['modes']['walk']['km']))
        def written(*a, **k): raise SystemExit('written')                    # the tiles are not this test's
        for stage, seed, par in (('fit', 1, True), ('all', 2, True), ('all', 1, False), ('all', 2, False)):
            more = [(Pm, 'under_pair', lambda *a, **k: [1.0, 1.0, 1.0]), (R, 'person_km', lambda *a, s=seed: {'ratio': kms[s]}), (Pm, 'mark_written', written)]
            rep, seen = bp.fake_run(stage, seed=seed, parameters=par, modes=('walk', 'ride'), centre=(800.0, 1000.0), root=tmp, stop=stop, more=more)
            if stage == 'all': self.assertEqual(str(rep), 'written', (seed, par))
        self.assertEqual([(k['ratio'], k['sentenceRatio'], k['sentenceRatioFrom']) for k in got],
                         [(2.058, 2.058, "this seed's own write"), (2.045, 2.0515, "the mean of the first two seeds' writes"), (2.058, 2.0515, "the mean of the first two seeds' writes")])
        self.assertEqual({k: v.get('kmRatio') for k, v in Pm.figure_seeds('melbourne', tmp).items()}, {'1': 2.045, '2': 2.058})
        got, seen = bp.fake_run('all', seed=1, parameters=True)                     # the run gives the order when asked wrongly
        self.assertIn('then seed 2 again without --parameters', str(got)); self.assertNotIn('seed', seen)

    def test_a_counted_site_in_a_park_takes_recreations_weather_row(self):
        """The orchestrator's amendment (plan 8ff0846): runners come early and after work, as commuters do, so the nearest
        class gave Royal Park, the Garden of Appreciation and Jubilee Park's path commute or utility and their runners fell
        from 0.12 to 0.02. A waiting site with half or more of its links on the park rule's (leisure.py, rule 1: the bake's
        areas park, reserve and beach) takes recreation's weather row; every other takes the nearest class's; every site
        keeps the nearest class's tidal, daylight and children, on every seed alike. A site in a park that a kept class
        holds keeps that class's word, and the report lists it (observedCheck.parksKept)."""
        import importlib
        from types import SimpleNamespace as NS
        from modellib import observed as O
        M = importlib.import_module('model')
        K = [dict(c, tidal=[0.1 * i] * 24, daylight=0.1 * i) for i, c in enumerate(self.kept())]
        mine = list(enumerate(K))
        park = np.array([True, True, False, True, False, False])
        T = NS(sites=[NS(links=[(0, 1.0), (1, 1.0)], src='s', name='Royal Park'), NS(links=[(1, 1.0), (2, 1.0)], src='s', name='half in'),
                      NS(links=[(2, 1.0), (4, 1.0), (5, 0.5)], src='s', name='a street'), NS(links=[], src='s', name='no links')])
        shares = M.sites_in_parks(T, NS(leisure=lambda: (None, {'park': park})))
        np.testing.assert_allclose(shares, [1.0, 0.5, 0.0, 0.0])
        self.assertEqual(M.PARK_SHARE, 0.5)
        y = np.full((3, 24), np.nan); y[0, 6:22] = np.linspace(50, 200, 16); y[1, 10:16] = 400.0          # like no kept class
        y1 = y.copy(); y1[1, 10:16] = 300.0
        T.hours = np.stack([y, y1, y, y])
        near = [O.nearest_class(h, mine) for h in (y, y1)]
        self.assertTrue(all(K[g]['weather'] != 'recreation' for g in near))          # the week's shape says otherwise
        got = []
        for lab in (np.array([0, 1, 2, 3]), np.array([2, 3, 1, 0])):                     # two seeds
            out = np.zeros((4, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 80.0, 90.0, 70.0])); out[:, 1] = lab + 1; out[:, 3] = 3
            waiting, ck, every = M.observe(T, 'walk', {0: np.array([0]), 1: np.array([1]), 2: np.array([2, 3])}, {r: np.ones((3, 24)) for r in range(4)},
                                           lab, out, K, 0, parks=shares)
            self.assertEqual(ck['waiting'], 3)
            got.append([(w['name'], w['park'], w['weather'], w['base']['key']) for w in waiting])
        self.assertEqual(got[0], got[1])
        self.assertEqual([g[:3] for g in got[0]], [('Royal Park', True, 'recreation'), ('half in', True, 'recreation'),
                                                   ('a street', False, K[near[0]]['weather'])])
        self.assertEqual([g[3] for g in got[0]], [K[near[0]]['key'], K[near[1]]['key'], K[near[0]]['key']])
        # the classes as written: the park's weather row, the nearest class's tide and daylight; the report names both
        classes = [None] + K; summ = {'walk': {'observedCheck': {'hoursAfter': [0, 0, 0], 'weekendAfter': [0, 0, 0]}}}
        out = np.zeros((4, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 80.0, 90.0, 70.0])); out[:, 1] = 1; out[:, 3] = 3
        waiting, ck, every = M.observe(T, 'walk', {0: np.array([0]), 1: np.array([1]), 2: np.array([2, 3])}, {r: np.ones((3, 24)) for r in range(4)},
                                       np.zeros(4, int), out, K, 0, parks=shares)
        self.assertEqual(M.place_own({'walk': (np.arange(4), out)}, classes, {'walk': (waiting, every)}, summ), 3)
        own = {c['key']: c for c in classes[len(K) + 1:]}
        ob = summ['walk']['observedCheck']['ownBases']
        self.assertEqual([(o['site'], o['park'], o['weather']) for o in ob], [(g[0], g[1], g[2]) for g in got[0]])
        for o in ob:
            c, b = own[o['class']], K[[k['key'] for k in K].index(o['base'])]
            self.assertEqual((c['weather'], c['tidal'], c['daylight']), (o['weather'], b['tidal'], b['daylight']))
        self.assertEqual(own[ob[0]['class']]['weather'], 'recreation'); self.assertNotEqual(K[near[0]]['weather'], 'recreation')
        # without the parks (a run that gives none), every site takes the nearest class's word
        waiting, _, _ = M.observe(T, 'walk', {0: np.array([0])}, {0: np.ones((3, 24))}, np.zeros(4, int), out.copy(), K, 0)
        self.assertEqual((waiting[0]['park'], waiting[0]['weather']), (False, K[near[0]]['weather']))
        # a site in a park that a kept class holds keeps its word, listed
        flat = np.zeros(24); flat[8:20] = 1 / 12; Kf = K + [Observed.C(flat) | {'key': 'walk.utility.05'}]
        yf = np.full((3, 24), np.nan); yf[0, 8:20] = 100.0
        Tf = NS(sites=T.sites, hours=np.stack([yf, y, y, y]))
        out = np.zeros((4, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([1200.0, 80.0, 90.0, 70.0])); out[:, 3] = 3
        waiting, ck, every = M.observe(Tf, 'walk', {0: np.array([0])}, {r: np.ones((3, 24)) for r in range(4)}, np.zeros(4, int), out, Kf, 0, parks=shares)
        self.assertEqual((ck['reclassed'], waiting), (1, []))
        self.assertEqual(ck['parksKept'], [{'site': 'Royal Park', 'class': 'walk.utility.05', 'weather': 'utility'}])

    def test_the_week_hands_observe_each_sites_share_in_a_park(self):
        """make_week reads the parks from the inputs' park rule (inp.leisure()'s `park`) and hands observe each site's share."""
        import importlib
        from types import SimpleNamespace as NS
        from unittest import mock
        from modellib import counts as Cn
        M = importlib.import_module('model')
        net = line_net(81); L = len(net.id)
        comps = [NS(key='walk.recreation', mode='walk', kind='cells', fixed=True, tidal='both', hour_weights=lambda: np.full((3, 24), 1 / 24), daylight=0.5, weather='recreation')]
        loads = {'walk.recreation': np.full((L, 2, 1), 50.0, np.float32)}; infos = {'walk.recreation': {'columns': ['day']}}
        walked = np.zeros(L, bool); park = np.zeros(L, bool); park[75] = True
        inp = NS(net=net, profiles=lambda: {}, graph=lambda mode: A.Graph(net, mode, 'metric'), walked=walked, leisure=lambda: (walked, {'park': park}))
        def site(sid, link):
            s = Cn.Site.__new__(Cn.Site)
            s.__dict__.update(id=sid, src='test-counts', mode='walk', name=f'{sid}, path', lon=float(net.mid[link, 0]), lat=0.0, on='path', period=['2026-11', '2026-11'],
                              asof='2026-11', days=[300, 60, 60], links=[(link, 1.0)], dist=0.0, way=None, dirs=None, line=None, sections=None, daily=None,
                              wd=np.full(24, 300.0 / 24), sa=np.full(24, np.nan), su=np.full(24, np.nan), we=None, junction=False)
            return s
        sites = [site('a', 5), site('c', 75)]
        T = F.Table.__new__(F.Table); B = len(F.BAND_KEYS); n = len(sites)
        T.sites, T.fitted, T.comps, T.fixed, T.Hk = sites, [], comps, comps, {}
        T.hours = np.array([F.site_hours(s) for s in sites]).reshape(n, 3, 24); T.known = np.isfinite(T.hours)
        T.y = np.zeros((n, B)); T.H = np.zeros((n, B)); T.X = np.zeros((n, B, 0)); T.Hf, T.Xf = T.H, T.X
        T.xy = np.array([[s.lon, 0.0] for s in sites]).reshape(n, 2); T.daily_count = np.full(n, np.nan); T.age = np.zeros(n)
        seen, real = [], M.observe
        def spy(*a, **k): seen.append(k.get('parks')); return real(*a, **k)
        with mock.patch.object(M, 'observe', spy):
            M.make_week('melbourne', 'walk', comps, loads, infos, inp, T, np.zeros((B, 0)), [None] * B, 'sum', [None] * n,
                        NS(index_of=lambda s: 2), 0, paths_src=None, refit='the test: classes of their own')
        self.assertEqual(len(seen), 1); np.testing.assert_allclose(seen[0], [0.0, 1.0])

    def test_a_site_in_a_park_never_shares_a_class_with_one_that_is_not(self):
        """The orchestrator's decision on the park rule (plan f1841c9), 1: Melbourne's classes are used up, and Royal Park's
        riders shared a class with Exhibition Street's, Princes Walk's with Yarra Promenade West's, each taking the park
        site's word. The closest pairs join within each kind, in a park or not; two seeds, whose model hours differ, find
        the same groups."""
        from modellib import observed as O
        every = Observed.sites(Observed('test_the_page_holds_the_count_or_the_link_is_tied'))           # three pairs alike: (0, 1), (2, 3), (4, 5)
        for q, e in enumerate(every): e['park'] = q == 2
        lab0, _ = O.groups_of([dict(e, park=False) for e in every], room=4)
        self.assertEqual(lab0[2], lab0[3])                                                   # without the kinds, 2 and 3 are a pair
        got = []
        for seed in (1, 2):
            H = np.random.default_rng(seed).uniform(0.5, 2.0, (6, 3, 24))
            ev = [dict(e, H=H[q]) for q, e in enumerate(every)]
            for room in (4, 3):
                lab, _ = O.groups_of(ev, room=room)
                self.assertEqual(len(set(lab.tolist())), room)
                self.assertTrue(all(every[a]['park'] == every[b]['park'] for a in range(6) for b in range(6) if lab[a] == lab[b]))
                self.assertEqual([q for q in range(6) if lab[q] == lab[2]], [2])          # the park's site keeps a class of its own
                got.append(lab.tolist())
        self.assertEqual(got[:2], got[2:])
        self.assertEqual(got[0][0], got[0][1]); self.assertEqual(got[0][4], got[0][5])        # the next closest join instead

    def test_a_riding_site_on_a_drive_through_a_park_is_in_the_park(self):
        """The orchestrator's decision on the park rule (plan f1841c9), 2: Boathouse Drive's riders lie on the drive's
        carriageway in Alexandra Gardens, links only riding uses, which the park rule never took. The drive test walking
        uses, applied to the riding link on the carriageway: its middle and both ends in one parkland of DRIVE_PARK_M2 or
        more, the nearest carriageway in it too; not in a tunnel, nor in a pocket park. Riding's parks take them; walking's
        do not; two seeds give the site recreation's row."""
        import importlib, shapely
        from types import SimpleNamespace as NS
        from modellib import leisure as Le
        M = importlib.import_module('model')
        net = grid_net(n=5, step=100.0); m = net.mid
        at = lambda x, y: int(np.nonzero((m[:, 0] == x) & (m[:, 1] == y))[0][0])
        drive = [at(50, 200), at(150, 200), at(250, 200), at(350, 200)]
        net.d[drive, 0] = N.K['street']; net.d[drive, 1] = N.RIDE | N.SEALED                   # riding on the carriageway
        net.d[at(50, 300), 0] = N.K['lane']; net.d[at(50, 300), 1] = N.RIDE | N.SEALED | N.TUNNEL
        net.d[at(50, 100), 0] = N.K['street']; net.d[at(50, 100), 1] = N.RIDE | N.SEALED
        road = [shapely.linestrings([[0, 200], [400, 200]]), shapely.linestrings([[0, 100], [400, 100]])]
        big = shapely.box(-50, 150, 450, 450)                                                    # 15 ha, holding the drive
        self.assertGreaterEqual(big.area, Le.DRIVE_PARK_M2)
        R = Le.ride_drives(net, [big], road)
        self.assertEqual(np.nonzero(R)[0].tolist(), sorted(drive))                              # not the tunnel, nor the street outside
        self.assertFalse(Le.ride_drives(net, [shapely.box(-10, 150, 210, 260)], road).any())      # a pocket park: a street
        self.assertFalse(Le.ride_drives(net, [big], []).any())                                   # no carriageway: no drive
        self.assertFalse(Le.choose(net, [big], [], [], road)[0][drive].any())                    # walking's rule never takes them
        np.testing.assert_array_equal(Le.ride_drives(net, [big], road), R)
        # a riding site on the drive is in a park; a walking site on the same links is not
        T = NS(sites=[NS(links=[(drive[0], 1.0), (drive[1], 1.0)], src='s', name='Boathouse Dr, 2 count lines (road, path)', mode='ride')])
        inp = NS(leisure=lambda: (None, {'park': np.zeros(len(net.id), bool)}), drives=lambda: R)
        self.assertEqual((M.sites_in_parks(T, inp, 'ride').tolist(), M.sites_in_parks(T, inp, 'walk').tolist()), ([1.0], [0.0]))
        K = [dict(c, key=c['key'].replace('walk', 'ride'), mode='ride') for c in self.kept()]
        y = np.full((3, 24), np.nan); y[0, 6:22] = np.linspace(50, 200, 16); y[1, 10:16] = 400.0
        T.hours = y[None]; words = []
        for lab in (np.array([0, 1]), np.array([2, 0])):                                         # two seeds
            out = np.zeros((2, 4), np.uint8); out[:, 0] = W.volume_byte(np.array([100.0, 80.0])); out[:, 1] = lab + 1; out[:, 3] = 3
            waiting, _, _ = M.observe(T, 'ride', {0: np.array([0, 1])}, {0: np.ones((3, 24)), 1: np.ones((3, 24))}, lab, out, K, 0,
                                      parks=M.sites_in_parks(T, inp, 'ride'))
            words.append((waiting[0]['park'], waiting[0]['weather']))
        self.assertEqual(words, [(True, 'recreation')] * 2)


class WalkingBesideARoad(unittest.TestCase):
    """Walkers' dislike of walking beside a busy road (the orchestrator's new work, 12 December 2026): a factor on each metre
    walked beside, or along, a carriageway of a busy class, 1 + k times the class's weight, crossings apart; k fitted to the
    counts, 0 leaving the costs as they were."""

    def costs(self, k, kinds, beside, grade=0):
        net = net_of([(0, 0), (100, 0), (200, 0), (300, 0), (400, 0), (500, 0), (600, 0), (700, 0)],
                     [(i, i + 1) for i in range(len(kinds))], kinds=kinds, beside=beside)
        net.d[:, 5] = np.int8(grade).view(np.uint8)
        with unittest.mock.patch.object(A, 'WALK_BESIDE', k), unittest.mock.patch.object(A, 'WALK_EDGE_SCALE', 0.0):
            return net, A.walk_costs(net, 'tobler')

    def test_none_leaves_the_costs(self):
        kinds = ['footpath', 'footpath', 'street', 'path', 'crossing']; bes = [2, 5, 2, None, 2]
        net, (fw, bw) = self.costs(0.0, kinds, bes)
        np.testing.assert_allclose(fw, net.length); np.testing.assert_allclose(bw, net.length)

    def test_a_metre_beside_each_class(self):
        k = 0.5
        kinds = ['footpath'] * 7; bes = [0, 1, 2, 3, 4, 5, 6]
        net, (fw, bw) = self.costs(k, kinds, bes)
        want = np.array([1 + k * A.WALK_BESIDE_WEIGHT.get(c, 0.0) for c in bes]) * 100
        np.testing.assert_allclose(fw, want, rtol=1e-6); np.testing.assert_allclose(bw, want, rtol=1e-6)
        self.assertEqual((A.WALK_BESIDE_WEIGHT[2], A.WALK_BESIDE_WEIGHT.get(5, 0.0), A.WALK_BESIDE_WEIGHT.get(6, 0.0)), (1.0, 0.0, 0.0))
        self.assertTrue(fw[0] >= fw[3] >= fw[4] >= fw[5])            # busier classes cost no less

    def test_along_the_carriageway_and_not_across_it(self):
        k = 0.5
        net, (fw, _) = self.costs(k, ['street', 'crossing', 'path', 'steps'], [2, 2, None, None])
        self.assertAlmostEqual(fw[0], 100, places=3)                  # an edge takes the edge's price (off here), not k
        self.assertAlmostEqual(fw[1], 100, places=3)                  # crossing it is not walking beside it
        self.assertAlmostEqual(fw[2], 100, places=3)                  # a path set back
        self.assertAlmostEqual(fw[3], 100 * A.STAIRS, places=3)       # steps as before

    def test_with_the_slope(self):
        k = 0.5
        net, (fw, bw) = self.costs(k, ['footpath', 'footpath'], [2, None], grade=6)
        _, (f0, b0) = self.costs(0.0, ['footpath', 'footpath'], [2, None], grade=6)
        np.testing.assert_allclose(fw / f0, [1 + k, 1.0], rtol=1e-6); np.testing.assert_allclose(bw / b0, [1 + k, 1.0], rtol=1e-6)

    def test_the_route_moves_to_the_path_set_back(self):
        # two ways from 0 to 3: beside a main road (300 m) and along a park edge set back from it (310 m)
        xy = [(0, 0), (150, 0), (300, 0), (300, 0.1), (0, 0.1), (0, 40), (155, 40), (300, 40)]
        ends = [(0, 1), (1, 2), (2, 3), (0, 5), (5, 6), (6, 7), (7, 3)]
        kinds = ['footpath', 'footpath', 'crossing', 'path', 'path', 'path', 'path']; bes = [2, 2, None, None, None, None, None]
        net = net_of(xy, ends, kinds=kinds, beside=bes)
        from scipy.sparse.csgraph import dijkstra
        def way(k):
            with unittest.mock.patch.object(A, 'WALK_BESIDE', k), unittest.mock.patch.object(A, 'WALK_EDGE_SCALE', 0.0): G = A.Graph(net, 'walk')
            M = coo_matrix((G.cost, (G.src, G.dst)), shape=(G.n, G.n)).tocsr()
            _, pred = dijkstra(M, indices=0, return_predecessors=True)
            out, v = [], 3
            while v != 0: out.append(int(v)); v = int(pred[v])
            return out
        self.assertIn(1, way(0.0))                                        # by metres, beside the road
        self.assertNotIn(1, way(0.5)); self.assertIn(6, way(0.5))        # with the factor, the path set back

    def test_the_choice_is_recorded(self):
        from modellib import params as Pm
        c = Pm.choices()['walkBeside']
        self.assertEqual(c['standing'], 'assumed'); self.assertIsNone(c['value'])
        self.assertEqual(c['fallback']['k'], A.WALK_BESIDE)
        self.assertEqual(c['fallback']['weightByClassBeside'], {str(k): v for k, v in sorted(A.WALK_BESIDE_WEIGHT.items())})
        self.assertIn('Basu and Sevtsuk', c['src'] + c['why'])


class WalkingCost(unittest.TestCase):
    """The walking cost on N's city17 (the orchestrator, 12 December 2026): a carriageway's edge priced by its road (N's
    prices, scaled by m), the factor for the road beside faded by the link's set-back from the kerb (section f), and the
    section read from the tile."""

    def net(self, kinds, beside, f=None):
        n = len(kinds); xy = [(100.0 * i, 0.0) for i in range(n + 1)]
        net = net_of(xy, [(i, i + 1) for i in range(n)], kinds=kinds, beside=beside)
        if f is not None: net.f = np.asarray(f, np.uint8)
        return net

    def costs(self, net, k=0.0, m=0.0):
        with unittest.mock.patch.object(A, 'WALK_BESIDE', k), unittest.mock.patch.object(A, 'WALK_EDGE_SCALE', m):
            return A.walk_costs(net, 'tobler')

    def test_an_edge_is_priced_by_its_road(self):
        net = self.net(['street', 'street', 'street', 'lane', 'street', 'footpath', 'crossing'], [2, 5, 6, 4, None, 2, 2])
        fw, bw = self.costs(net, k=0.0, m=1.0)
        want = [A.WALK_EDGE[2], A.WALK_EDGE[5], A.WALK_EDGE[6], A.WALK_EDGE[4], A.WALK_EDGE_UNKNOWN, 1.0, 1.0]
        np.testing.assert_allclose(fw / 100, want, rtol=1e-6); np.testing.assert_allclose(bw / 100, want, rtol=1e-6)
        self.assertEqual((A.WALK_EDGE[2], A.WALK_EDGE[5], A.WALK_EDGE[6]), (2.5, 1.5, 1.3))     # N's prices, 12 December
        half, _ = self.costs(net, k=0.0, m=0.5)
        np.testing.assert_allclose(half / 100, 1 + 0.5 * (np.array(want) - 1), rtol=1e-6)
        off, _ = self.costs(net, k=1.0, m=0.0)
        np.testing.assert_allclose(off[:5] / 100, 1.0, rtol=1e-6)                                  # k never prices an edge

    def test_a_shared_zone_is_priced_as_one(self):
        f = [[0, 6 | (1 << 4), 0, 0], [0, 6 | (5 << 4), 0, 0], [0, 7 | (1 << 4), 0, 0]]          # residential at 10 and 50; service at 10
        net = self.net(['street', 'street', 'street'], [5, 5, 6], f=f)
        fw, _ = self.costs(net, m=1.0)
        np.testing.assert_allclose(fw / 100, [A.WALK_EDGE_SLOW[1], A.WALK_EDGE[5], A.WALK_EDGE_SLOW[1]], rtol=1e-6)

    def test_the_section_is_read(self):
        f = [[255, 0, 0, 0],                                         # no road within 127 m
             [23, 3 | (6 << 4), 2 | (6 << 3) | (1 << 6), 9 | (3 << 4) | (1 << 7)],   # 11.5 m from a primary at 60, green and building, paved
             [1, 6 | (11 << 4), 5 | (1 << 3), 15]]                    # 0.5 m from a residential street at 110 (the last speed)
        net = self.net(['footpath'] * 3, [None, 2, 5], f=f)
        np.testing.assert_allclose(net.setback, [np.nan, 11.5, 0.5])
        self.assertEqual(net.road.tolist(), [-1, 2, 5])
        np.testing.assert_allclose(net.speed, [np.nan, 60, 110])
        self.assertEqual([N.FRONTS[i] for i in net.front_left], [None, 'green', 'shops'])
        self.assertEqual([N.FRONTS[i] for i in net.front_right], [None, 'building', 'road'])
        self.assertEqual([N.SURFACES[i] for i in net.surface], [None, 'paved', None])
        np.testing.assert_allclose(net.canopy, [0, 0.6, 1.0]); self.assertEqual(net.lanes.tolist(), [0, 3, 0])
        self.assertEqual(net.canopy_own.tolist(), [False, True, False])
        self.assertIsNone(self.net(['footpath'], [None]).setback)       # city16: no section

    def test_the_set_back_fades_the_factor(self):
        k = 0.5; M = A.WALK_SETBACK_M
        f = [[0, 3, 0, 0], [20, 3, 0, 0], [80, 3, 0, 0], [255, 0, 0, 0], [8, 4, 0, 0], [0, 7, 0, 0]]
        net = self.net(['footpath', 'path', 'shared', 'footpath', 'footpath', 'footpath'], [2, None, None, 2, None, None], f=f)
        fw, _ = self.costs(net, k=k)
        w = A.WALK_BESIDE_WEIGHT
        want = [1 + k * w[2], 1 + k * w[2] * np.exp(-10 / M), 1 + k * w[2] * np.exp(-40 / M), 1.0, 1 + k * w[3] * np.exp(-4 / M), 1.0]
        np.testing.assert_allclose(fw / 100, want, rtol=1e-6)    # the section's road stands, set back or none; a service road weighs 0

    def test_the_section_from_a_tile(self):
        d = tempfile.mkdtemp()
        try:
            links = [{'id': 100 + i, 'ends': (1000 + i, 2000 + i), 'line': [(10.0 * i + 400, 0.0, -500.0), (10.0 * i + 405, 0.0, -505.0)],
                      'kind': 'footpath', 'mapped': 2, 'walk': True, 'ride': False} for i in range(3)]
            os.makedirs(os.path.join(d, 'p'))
            sec = ptile.sections(0, 0, links)
            with open(os.path.join(d, 'meta.json'), 'w') as fh: json.dump({'v': 'plain', 'tiles': {'p': [[0, 0]]}}, fh)
            codec.write(os.path.join(d, 'p', '0_0.bin'), {}, sec)
            plain = N.load('test', root=d, city_path=d, procs=1)
            self.assertIsNone(plain.setback)
            sec['f'] = np.array([[4, 3, 0, 0], [255, 0, 0, 0], [30, 4 | (5 << 4), 0, 0]], np.uint8)
            codec.write(os.path.join(d, 'p', '0_0.bin'), {}, sec)
            with open(os.path.join(d, 'meta.json'), 'w') as fh: json.dump({'v': 'featured', 'tiles': {'p': [[0, 0]]}}, fh)
            net = N.load('test', root=d, city_path=d, procs=1)
            o = np.argsort(net.id)
            np.testing.assert_allclose(net.setback[o], [2.0, np.nan, 15.0]); self.assertEqual(net.road[o].tolist(), [2, -1, 3])
            self.assertNotEqual(net.version, plain.version)              # the features are part of the network
            again = N.load('test', root=d, city_path=d, procs=1)          # and of its cache
            np.testing.assert_array_equal(again.f, net.f); self.assertEqual(again.version, net.version)
        finally: shutil.rmtree(d, ignore_errors=True)

    def test_the_values_the_counts_chose(self):
        # walk49 on city18: N's prices as they stand (m 1) cost neither city's fit and take two-thirds of the walking off the
        # carriageways; k from 0.1 up costs Melbourne's fit, and ties Sydney's at 0.1, so it stays 0
        self.assertEqual((A.WALK_EDGE_SCALE, A.WALK_BESIDE), (1.0, 0.0))
        net = self.net(['street', 'footpath'], [5, 2])
        fw, _ = A.walk_costs(net, 'tobler')
        np.testing.assert_allclose(fw, [100 * A.WALK_EDGE[5], 100], rtol=1e-6)
        from modellib import params as Pm
        c = Pm.choices()
        self.assertIn('city18', c['walkEdge']['why']); self.assertIn('city18', c['walkBeside']['why'])

    def test_the_choices_are_recorded(self):
        from modellib import params as Pm
        c = Pm.choices()
        self.assertEqual(c['walkEdge']['fallback']['scale'], A.WALK_EDGE_SCALE)
        self.assertEqual(c['walkEdge']['fallback']['byClass'], {str(k): v for k, v in sorted(A.WALK_EDGE.items())})
        self.assertEqual(c['walkBeside']['fallback']['setBackM'], A.WALK_SETBACK_M)
