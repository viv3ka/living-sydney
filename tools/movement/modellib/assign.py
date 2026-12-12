"""Loads: each component's trips laid on the network (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2).

For every origin (a 100 m cell, or a stop) a bounded search through the network finds the cost to every node within reach;
the origin's trips are spread over the destinations in reach in proportion to each destination's weight times exp(-beta d)
(production-constrained, as Sevtsuk, Basu and Chancey 2021 spread theirs), and every trip is laid along its route to its
destination. What crosses each link, each way, is summed over every origin.

Routes within 15% of the shortest. Sevtsuk spreads a trip over every route up to 15% longer than the shortest. Here each
origin is searched on costs that are each link's cost times a factor between 1 and 1.15, drawn link by link. So no route
taken is more than 15% longer than the shortest (its perturbed cost is at most the shortest's perturbed cost, which is at
most 1.15 times the shortest), and where several routes are near the shortest (the two footpaths of a street, parallel
streets of a grid) different draws take different ones. It approximates his equal share among all such routes; it is not
the same, and the hand-over says so. The distance a trip decays with is its perturbed cost over 1.075, the factor's mean.

The draws (the orchestrator's decision on the review of b24c1c4, 9 December 2026). Each factor is a hash of the seed, the
draw's number, a draw group (the component's, the walks about a centre's two parts sharing one), the origin's place and the
edge's tile, id and direction (draw_key, edge_keys, perturb), and each origin has draws of its own: k of them, the origin's
trips laid a k-th along each, so that a link's figure is the mean of k draws. Before, a batch of 16 origins shared one draw
taken from one stream for each block of origins, seeded by the block's rank and its count of origins; a change to any edge
in a block's box re-drew every route of the block (two in three walking links within 1 km of a change moved by more than
10%, as many as a new seed moves), and a station's walkers all followed one draw. Now an origin's routes change only where
an edge within its reach changes.

The search is scipy's Dijkstra on the part of the network within reach of a block of origins. Summing each search tree from
its leaves to its root is done by a small C routine (_accum.c), compiled once into the model's cache with the system's
compiler; without one the same sums are made level by level in numpy, which is slower.

A column is one origin mass, one destination weight, one decay and one reach; a component may have several columns (stops by
band of the day, one way and the other). The result for each column is the load on every link in its own direction and
against it, people a day.
"""
import ctypes, hashlib, os, subprocess, sys, time
import numpy as np
from scipy.sparse import csr_matrix, diags as sparse_diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from . import network as N

NOISE = 0.15          # the detour: routes up to 15% longer than the shortest (Sevtsuk, Basu and Chancey 2021)
SERVICE = 6           # the bake's class of a service way (osm_extract.ROAD: motorway 0 to service 6): a lane, a drive, an alley
EPS = 0.01            # metres added to every edge, so that no edge costs nothing and children sort after parents
# Of twins (two links joining one pair of nodes at exactly one cost: one piece drawn twice), the one the graph routes
# along: the more particular kind first, a crossing before the footpath that repeats it and a footpath before the street's
# edge under it (the orchestrator, 9 December 2026: crossing, footpath, path, shared, street). The kinds it did not name
# stand where the same reading puts them: a mall and steps among the ways for walking alone, a track beside a path, a
# cycleway beside a shared path, a cycle lane before the street it runs in.
KIND_ORDER = ('crossing', 'footpath', 'mall', 'steps', 'path', 'track', 'shared', 'cycleway', 'lane', 'street')
RANK = np.full(len(N.KINDS), len(KIND_ORDER), np.int8)
for _r, _k in enumerate(KIND_ORDER): RANK[N.K[_k]] = _r
# A piece of the network off its main one is a place of its own (an island, a shore reached by boat, the Bellarine) where it
# holds PLACE_M of links or more, or holds a wharf and lies beyond PLACE_NEAR_M of the main piece; every other is a fragment
# the map leaves unjoined (the orchestrator's word on the pieces, 9 December 2026: R2). The length stands on the break in
# both cities' pieces, 18.7 to 32.1 km in Sydney and 20.6 to 392.5 km in Melbourne; the reach is a cell's near reach.
PLACE_M = 25000.0
PLACE_NEAR_M = 150.0
BINS = np.arange(0, 6001, 50.0)   # metres: the histogram of trip lengths kept for each column


# ------------------------------------------------------------------ the compiled helper
_LIB = None


def _lib():
    global _LIB
    if _LIB is not None: return _LIB or None
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_accum.c')
    with open(src, 'rb') as f: tag = hashlib.sha256(f.read()).hexdigest()[:10]     # each version of the source its own library
    out = os.path.join(N.ROOT, '.geo', f'model-accum-{sys.platform}-{tag}.so')
    try:
        if not os.path.exists(out):
            cc = os.environ.get('CC', 'cc')
            subprocess.run([cc, '-O3', '-ffp-contract=off', '-shared', '-fPIC', '-o', out + f'.{os.getpid()}.tmp', src], check=True, capture_output=True)
            os.replace(out + f'.{os.getpid()}.tmp', out)
        lib = ctypes.CDLL(out)
        P = ctypes.c_void_p
        lib.accumulate.argtypes = [ctypes.c_int64, ctypes.c_int32, P, P, P]
        lib.scatter.argtypes = [ctypes.c_int64, ctypes.c_int32, P, P, P]
        lib.perturb.argtypes = [ctypes.c_int64, P, P, ctypes.c_uint64, ctypes.c_double, P]
        _LIB = lib
    except Exception as e:  # noqa: BLE001
        N.log('no C compiler for the tree sums; using numpy (slower):', repr(e)[:120]); _LIB = False
    return _LIB or None


def accumulate(order, parent, S):
    """Subtree sums in place: S (n, C) float32; order lists children before parents; parent -1 at a root."""
    lib = _lib()
    if lib is not None:
        order = np.ascontiguousarray(order, np.int64); parent = np.ascontiguousarray(parent, np.int64)
        lib.accumulate(len(order), S.shape[1], order.ctypes.data, parent.ctypes.data, S.ctypes.data); return S
    # numpy: by depth, deepest first (nodes of one depth are never each other's ancestors). Depth by pointer jumping.
    n = len(parent); idx = np.arange(n); P = np.where(parent < 0, idx, parent); d = (parent >= 0).astype(np.int64)
    while True:
        nP = P[P]
        if np.array_equal(nP, P): break
        d = d + d[P]; P = nP
    for lv in range(int(d.max()) if n else 0, 0, -1):
        k = np.nonzero(d == lv)[0]; np.add.at(S, parent[k], S[k])
    return S


def scatter(edge, S, L):
    lib = _lib()
    if lib is not None:
        edge = np.ascontiguousarray(edge, np.int64)
        lib.scatter(len(edge), S.shape[1], edge.ctypes.data, S.ctypes.data, L.ctypes.data); return L
    k = edge >= 0; np.add.at(L, edge[k], S[k].astype(np.float64)); return L


# ------------------------------------------------------------------ the draws
SCHEME = 'keyed: an origin\'s draws by the seed, the draw, the group, its place and the edge'   # in every load's and decay's cache key
# how a point joins the network (Graph.attach), in every load's and decay's cache key with the scheme (loads.draws): two
# nodes in one place are at one distance from any point, and the node tree chose between them by the network's numbering,
# so a link of no length between them carried a trip or not as the network was numbered (the review of 21d9ced); and from
# round fourteen only nodes with a link out of a tunnel (Graph.street); from round fifteen a station's own marks at any level;
# from item 5 (11 December 2026) only nodes outside a station's fare gates and off the pieces they cut off (Graph.cut)
JOINS = ("a point's nearest nodes with a link out of a tunnel, a station's marks at any level, those at one distance in the "
         "order of their nodes' keys, outside a station's fare gates and off the pieces they cut off")
GOLDEN = np.uint64(0x9E3779B97F4A7C15)
_M1, _M2 = np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)


def mix(z):
    """splitmix64's finaliser, on uint64 (arrays or scalars): each bit of the result depends on every bit of z."""
    with np.errstate(over='ignore'):
        z = np.asarray(z, np.uint64)
        z = (z ^ (z >> np.uint64(30))) * _M1; z = (z ^ (z >> np.uint64(27))) * _M2
        return z ^ (z >> np.uint64(31))


def _u64(p):
    if isinstance(p, (int, np.integer)) and not isinstance(p, np.uint64): return np.uint64(int(p) & 0xFFFFFFFFFFFFFFFF)
    a = np.asarray(p)
    return a if a.dtype == np.uint64 else a.astype(np.int64).astype(np.uint64)      # a negative number by its two's complement


def chain(*parts):
    """A 64-bit key from integers (scalars or arrays, broadcast): each part folded in and mixed."""
    z = GOLDEN
    with np.errstate(over='ignore'):
        for p in parts: z = mix((z ^ _u64(p)) + GOLDEN)
    return z


def group_key(group):
    """A draw group's name as 64 bits (the same in every process and on every machine, as Python's hash is not)."""
    return int.from_bytes(hashlib.blake2b(str(group).encode(), digest_size=8).digest(), 'little')


def draw_key(seed, gkey, draw, x, y):
    """Each draw's key: the seed, the group's key, the draw's number and the origin's place (east and north, whole metres)."""
    return chain(seed, gkey, draw, x, y)


def edge_keys(tx, ty, lid, d):
    """Each directed edge's key: its link's tile and id, and its direction."""
    return chain(tx, ty, lid, d)


def perturb(base, ek, key, out):
    """One draw's costs: out = base times a factor in [1, 1 + NOISE), each edge's from its key and the draw's (C, or numpy
    to the same bits)."""
    lib = _lib(); n = len(base)
    if lib is not None and n:
        base = np.ascontiguousarray(base, np.float64); ek = np.ascontiguousarray(ek, np.uint64)
        assert out.dtype == np.float64 and out.flags.c_contiguous
        lib.perturb(n, base.ctypes.data, ek.ctypes.data, int(key), NOISE, out.ctypes.data); return out
    u = (mix(np.asarray(ek, np.uint64) ^ np.uint64(key)) >> np.uint64(11)).astype(np.float64) * (1.0 / 9007199254740992.0)
    f = 1.0 + NOISE * u
    out[:] = base * f
    return out


# ------------------------------------------------------------------ the routable graph of one mode
TOBLER_K, TOBLER_OFF = 3.5, 0.05           # parameters.json speed.walkSlope (Tobler, as in Campbell et al. 2019)
STAIRS = 1.34 / 0.5                        # parameters.json speed.walk.mean over speed.walk.stairs
RIDE_GRADE = np.array([-6, -4, -2, 0, 2, 4, 6, 8, 10], float)         # parameters.json speed.ride.slope
RIDE_KMH = np.array([35, 35, 26, 20, 17, 13, 10, 8, 6], float)
# Riders' preference for kinds of way, as a factor on time. ASSUMED: Broach, Dill and Gliebe 2012 (abstract, and a snippet at
# second hand) value an off-street path at about a quarter less distance and a bicycle boulevard at a sixth less; the factors
# for busy streets are this model's own guess, named in the hand-over. kind -> factor; streets by the class beside.
RIDE_PREF = {'cycleway': 0.75, 'shared': 0.8, 'lane': 0.9, 'path': 1.1, 'footpath': 1.1, 'mall': 1.2, 'crossing': 1.0,
             'track': 1.3, 'steps': 3.0}
RIDE_STREET = {0: 2.0, 1: 2.0, 2: 1.5, 3: 1.5, 4: 1.2, 5: 1.0, 6: 1.0}   # by the carriageway's class (osm_extract.ROAD)


# Walkers' dislike of walking beside a busy road, as a factor on a metre walked beside one: 1 + WALK_BESIDE times its class's
# weight, faded by the link's set-back from the kerb where the bake gives it (the orchestrator's new work, 12 December 2026:
# a footpath beside a main road carries fewer people than a path set back along a park on a like course). No source gives
# it by link for either city. Basu and Sevtsuk 2022 (Transportation Research A 163, read through Itoh 2023's translation of
# their Tables 2 to 5) find in Boston no significant cost to a route's share within 75 m of an arterial, nor to its
# traffic, and in San Francisco 61.5 m of walking for each thousand vehicles a day of a route's mean traffic and 56.3 m for
# each 10 mph: between them, from nothing to about doubling a metre beside a main road on a walk of a kilometre or so. So k
# is fitted to the counts; the weights by class, the share of a main road's traffic each class carries, and the fade with
# the set-back are ASSUMED. class (osm_extract.ROAD) -> weight; the classes not named weigh 0.
WALK_BESIDE_WEIGHT = {0: 1.0, 1: 1.0, 2: 1.0, 3: 0.6, 4: 0.3}
WALK_BESIDE = 0.0                          # k: 0 leaves a walk's cost its metres and slope; on city18 (walk49) k from 0.1 up
                                           # cost Melbourne's fit at the counts and at best tied Sydney's, so it stays 0
WALK_SETBACK_M = 10.0                      # the factor fades as exp(-set-back / this) where section f gives the set-back

# Walking along a carriageway's edge (kinds street and lane), priced by its road: N's measure of 12 December 2026 (a47a3aa,
# handoff-network.md) finds 5% of walking on edges in each city, most where nothing else is mapped, at no cost above their
# metres. N's prices, a starting point to tune: a shared zone x1.2, a service road x1.3, a residential street x1.5, a
# tertiary road or busier x2.5. A road at 10 km/h or less (section f's speed) is a shared zone; an edge whose road is not
# known takes a service road's price. ASSUMED, as N's judgement; WALK_EDGE_SCALE m takes 1 + m (price - 1), 0 leaving an
# edge its metres. A laneway is a service road here: the tile does not say which are lanes. On city18 (walk49, 13 December
# 2026) m 1, N's prices as they stand, kept each city's fit at the counts (Sydney 82 of 114 sites within a factor of two
# on both seeds, Melbourne 90 and 91 of 121 against 88 and 90) and took two-thirds of the walking off the carriageways,
# so m is 1.
WALK_EDGE = {0: 2.5, 1: 2.5, 2: 2.5, 3: 2.5, 4: 2.5, 5: 1.5, 6: 1.3}
WALK_EDGE_SLOW = (10, 1.2)                 # (km/h or less, price)
WALK_EDGE_UNKNOWN = 1.3
WALK_EDGE_SCALE = 1.0


def edges(net):
    """The walking links on a carriageway's edge."""
    return net.kinds('street', 'lane')


def road_beside(net):
    """Each link's road beside: section f's class and set-back where the bake gives them (city17), else the class the bake
    says a footpath, lane or street is beside, at no known set-back (None)."""
    r = getattr(net, 'road', None)
    return (net.beside, None) if r is None else (r, net.setback)


def beside_factor(net):
    """Each walking link's factor for the road beside it, edges and crossings apart: 1 + WALK_BESIDE times the class's
    weight, times exp(-set-back / WALK_SETBACK_M) where the set-back is known."""
    f = np.ones(len(net.length))
    if not WALK_BESIDE: return f
    cls, back = road_beside(net)
    w = np.zeros(len(f))
    for c, x in WALK_BESIDE_WEIGHT.items(): w[cls == c] = x
    if back is not None: w *= np.exp(-np.nan_to_num(back, nan=np.inf) / WALK_SETBACK_M)
    out = edges(net) | net.kinds('crossing')
    f[~out] = 1.0 + WALK_BESIDE * w[~out]
    return f


def edge_price(net):
    """Each walking link's price for walking along a carriageway's edge: 1 + WALK_EDGE_SCALE (WALK_EDGE[class] - 1), a shared
    zone's or an unknown road's price where so; 1 off the edges."""
    f = np.ones(len(net.length))
    if not WALK_EDGE_SCALE: return f
    e = edges(net); cls, _ = road_beside(net)
    p = np.full(len(f), WALK_EDGE_UNKNOWN)
    for c, x in WALK_EDGE.items(): p[cls == c] = x
    sp = getattr(net, 'speed', None)
    if sp is not None: p[np.nan_to_num(sp, nan=np.inf) <= WALK_EDGE_SLOW[0]] = WALK_EDGE_SLOW[1]
    f[e] = 1.0 + WALK_EDGE_SCALE * (p[e] - 1.0)
    return f


def walk_costs(net, how):
    """Cost of each walking link each way, in metres of level walking: its length stretched by the slope (Tobler), by the
    road beside it (beside_factor) and, along a carriageway's edge, by its road (edge_price); or by the stairs."""
    L = net.length.astype(np.float64)
    if how == 'metric': return L, L.copy()
    s = net.grade.astype(np.float64) / 100
    f = lambda g: np.exp(TOBLER_K * (np.abs(g + TOBLER_OFF) - TOBLER_OFF))   # 1 on the level; 0.84 at 5% down
    b = beside_factor(net) * edge_price(net)
    fw, bw = L * f(s) * b, L * f(-s) * b
    st = net.kinds('steps'); fw[st] = L[st] * STAIRS; bw[st] = L[st] * STAIRS
    return fw, bw


PUSH = 4.0            # a rider walking a bicycle across a gap: 5 km/h against 20 on the level (push_gaps)
PUSH_M = 30.0         # metres: the longest walk-only link a rider walks a bicycle along, between two riding links


def push_gaps(net):
    """Walk-only links a rider may walk a bicycle along: those on a walk of at most PUSH_M between two riding links (a link
    u-v of length l whose ends lie d(u) and d(v) from the nearest riding node, along walk-only links, with d(u) + l + d(v) no
    more than PUSH_M).

    The fault of 8 December 2026: the bake opens a link to riding only where OpenStreetMap's bicycle tag says so, and an
    untagged crossing or connecting footway closes the way. The model's riders could not get off and walk, so a gap of a few
    metres between two riding links was a wall: the Harbour Bridge's cycleway meets Upper Fort Street by 18 m of crossing,
    footway and path, none open to riding, and a ride from North Sydney to Wynyard went 37 km round by the Gladesville
    Bridge rather than 3.5 km over the harbour. Sydney's network has 6,910 riding dead ends where walking goes on,
    Melbourne's 8,462. A rider crosses such a gap at walking pace; a longer footway stays closed. The riders on these links
    are not written into `r` (the bake does not open them to riding), only counted on the riding links either side.

Decision (b) of 8 December: the bake now opens these links to riding itself and marks them with bit 7 of byte 1 (N.PUSHED,
"riders walk their bicycles here"; the rule as given to N is in the hand-over). A marked link has the RIDE bit, so this
rule no longer finds it, and riders' weeks are written on it; `Graph` costs it as a gap. On such a bake this rule does not
run (`gaps`): the marked links' ends are riding nodes, and the rule would open walks beyond the marked ones (N's finding of 8
December). It serves bakes made before bit 7.

A link inside a station's fare gates (byte 2's bit 7, N.PAID; item 5, 11 December 2026) is never opened to riding, nor
walked between two riding links."""
    n = len(net.nkey); r = np.nonzero(net.ride)[0]
    riding = np.zeros(n, bool); riding[net.a[r]] = True; riding[net.b[r]] = True
    w = np.nonzero(net.walk & ~net.ride & ~net.paid & (net.length <= PUSH_M))[0]
    if not len(w) or not riding.any(): return np.zeros(len(net.id), bool)
    L = net.length[w].astype(np.float64) + EPS
    M = csr_matrix((np.r_[L, L], (np.r_[net.a[w], net.b[w]], np.r_[net.b[w], net.a[w]])), shape=(n, n))
    src = np.nonzero(riding)[0]
    d = dijkstra(M, indices=src, min_only=True, limit=PUSH_M + 1)
    out = np.zeros(len(net.id), bool)
    out[w] = d[net.a[w]] + net.length[w] + d[net.b[w]] <= PUSH_M + 3 * EPS
    return out


def gaps(net):
    """The walk-only links riders walk their bicycles along: on a bake that marks them (bit 7 of byte 1), exactly the marked
    ones; on an older bake, those the model's own rule finds (push_gaps)."""
    return net.pushed.copy() if net.pushed.any() else push_gaps(net)


def ride_costs(net):
    """Cost of each riding link each way: its length, stretched by the slope (the time at the slope's speed against 20 km/h
    on the level), times the preference for its kind of way.

    The fault of 8 December 2026: the cost was the time at each kind's own speed (16 km/h on a shared path,
    parameters.json speed.ride.sharedPath) times the preference. Broach, Dill and Gliebe state their preferences on
    distance, so the slower speed counted against a path a second time: a shared path's 0.8 times 20/16 came to 1.0, no
    better than a residential street, and riders from Coburg took Sydney Road's painted lanes rather than the Upfield
    path. The speeds by kind are for the drawing's riders, not for the choice of route."""
    L = net.length.astype(np.float64); s = net.grade.astype(np.float64)
    v = lambda g: np.interp(g, RIDE_GRADE, RIDE_KMH)
    pref = np.ones(len(L))
    for k, f in RIDE_PREF.items(): pref[net.kinds(k)] = f
    st = net.kinds('street'); cls = net.beside
    for c, f in RIDE_STREET.items(): pref[st & (cls == c)] = f
    fw = L * (20.0 / v(s)) * pref
    bw = L * (20.0 / v(-s)) * pref
    return fw, bw


class Graph:
    """Directed edges of one mode over the network's nodes, parallel edges merged to the cheapest, and of those at exactly one
    cost (twins: one piece drawn twice) to the one of the more particular kind (KIND_ORDER), then of the least link key
    (edge_keys in the link's own direction), one order both ways, so that one twin carries both directions. The
    orchestrator's mend 4 and its choice for the joins round, 9 December 2026: the first by the links' order was kept, so
    which twin carried the walking turned on the network's numbering; by the key alone, which kind carried was a coin's
    toss, and streets' edges carried where a footpath repeats them. Edge e runs src[e] to dst[e] along link[e], in its own
    direction (dir 0) or against it (1). `carried_by[i]` is the twin that carries the walkers (or riders) of link i where
    the graph merged i into it, and -1 for every other link: a count on either twin is set against the one that carries.
    `water` (water.Water), where set, is the water a far step may not cross (attach). `street` marks the nodes with a link
    of the mode out of a tunnel, the only ones a trip end joins (`ends`; round fourteen, mend 1).

    Item 5, the paid sides (the orchestrator's decision of 11 December 2026): the walking graph leaves out every link inside
    a station's fare gates (byte 2's bit 7, N.PAID), for every walk, riders' among them, who begin and end at doors outside
    the gates; its main piece and places are found without them. `inside` marks the nodes only such links meet, which are on
    the graph nowhere, and `cut` the nodes the mark cuts off: on the main piece or a place apart with the marked links, on
    neither without them. A trip end joins neither (`ends`, attach_marked)."""

    water = None

    def __init__(self, net, mode, how='tobler'):
        if mode == 'walk':
            use = net.walk & ~net.paid; fw, bw = walk_costs(net, how); back = use          # no routed walk crosses a paid side (item 5)
        else:
            fw, bw = ride_costs(net); gap = gaps(net)                        # the bake's marked gaps (the model's rule on older bakes)
            fw[gap] = bw[gap] = net.length[gap].astype(np.float64) * PUSH
            use = net.ride | gap; back = (net.ride & ~net.oneway) | gap
        i = np.nonzero(use)[0]; j = np.nonzero(back)[0]
        self._links = (net.a[i], net.b[i], net.length[i].astype(np.float64)); self._wharf = np.asarray(getattr(net, 'ntype', np.zeros(len(net.nkey), np.uint8))) == 3   # for places()
        src = np.concatenate([net.a[i], net.b[j]]); dst = np.concatenate([net.b[i], net.a[j]])
        cost = np.concatenate([fw[i], bw[j]]) + EPS; link = np.concatenate([i, j]); d = np.concatenate([np.zeros(len(i), np.int8), np.ones(len(j), np.int8)])
        keep = src != dst
        src, dst, cost, link, d = src[keep], dst[keep], cost[keep], link[keep], d[keep]
        lk = edge_keys(net.tx[link], net.ty[link], net.id[link], np.zeros(len(link), np.int8))          # the link's key, both ways alike
        o = np.lexsort((lk, RANK[net.kind[link]], cost, dst, src)); src, dst, cost, link, d = src[o], dst[o], cost[o], link[o], d[o]
        first = np.ones(len(src), bool); first[1:] = (src[1:] != src[:-1]) | (dst[1:] != dst[:-1])
        # the twins merged: an edge at its pair's least cost but not kept, whose link the graph keeps in neither direction
        pair = np.cumsum(first) - 1; carrier = link[first][pair]
        tie = ~first & (cost == cost[first][pair]); kept = np.zeros(len(net.id), bool); kept[link[first]] = True
        self.carried_by = np.full(len(net.id), -1, np.int64)
        for way in (1, 0):            # its own direction written last, should its two directions be merged into two twins
            r = tie & ~kept[link] & (d == way); self.carried_by[link[r]] = carrier[r]
        self.src, self.dst, self.cost, self.link, self.dir = src[first], dst[first], cost[first], link[first].astype(np.int64), d[first]
        self.ekey = edge_keys(net.tx[self.link], net.ty[self.link], net.id[self.link], self.dir)      # what each edge's draws are keyed to
        self.mode, self.how, self.n = mode, how, len(net.nkey)
        used = np.zeros(self.n, bool); used[self.src] = True; used[self.dst] = True
        self.nodes = np.nonzero(used)[0]
        self.inside = np.zeros(self.n, bool); self.cut = np.zeros(self.n, bool)
        pd = np.nonzero(net.walk & net.paid)[0] if mode == 'walk' else np.zeros(0, np.int64)
        if len(pd):              # item 5: the nodes only marked links meet, and those the mark cuts off
            self.inside[net.a[pd]] = True; self.inside[net.b[pd]] = True; self.inside &= ~used
            w = np.nonzero(net.walk)[0]; L = net.length.astype(np.float64)
            self.cut = used & reached(self.n, net.a[w], net.b[w], L[w], self._wharf, net.nx, net.ny) & ~reached(self.n, net.a[i], net.b[i], L[i], self._wharf, net.nx, net.ny)
        # the orchestrator's round fourteen, mend 1: a cell, a stop, a door or any trip end joins no node every link of which
        # is in a tunnel. On city8 the cell at Flinders Street's Swanston Street corner joined the platform stairs and the level
        # -1 passage, and City Square's the foot of Town Hall's escalators, and their walks left by joins laid below the street.
        # The passages still carry the walks that pass through them.
        self.street = np.zeros(self.n, bool); out = use & ~net.tunnel
        for e in (net.a, net.b): self.street[e[out]] = True
        self.ends = self.nodes[self.street[self.nodes] & ~self.cut[self.nodes]]
        self.x, self.y = net.nx, net.ny
        lane = use & np.isin(net.kind, [N.K['street'], N.K['lane']]) & (net.beside == SERVICE)
        at, on = np.zeros(self.n, np.int64), np.zeros(self.n, np.int64)
        for e in (net.a, net.b): np.add.at(at, e[use], 1); np.add.at(on, e[lane], 1)
        self.lane_only = (at > 0) & (on == at)          # a node every link of which is a service way's edge: a lane, a drive, an alley
        L = net.length[self.link].astype(np.float64) + EPS
        self.fastest = float(np.min(self.cost / L))     # the least cost a metre: how far a search can reach in the plane
        self.nlinks = len(net.id)

    def tree(self):
        """The tree of the nodes a trip end may join (ends)."""
        if not hasattr(self, '_tree'): self._tree = cKDTree(np.column_stack([self.x[self.ends], self.y[self.ends]]))
        return self._tree

    def node_keys(self):
        """Each node's key, which stays with its place whatever the network's numbering: the least key of the edges leaving
        it (edge_keys: its link's tile and id, and the direction), else of those entering it, turned; the most a key can be
        where it has neither. Two nodes in one place joined by a link of no length leave by its two directions, so differ."""
        if '_nk' not in self.__dict__:
            mx = np.iinfo(np.uint64).max; out = np.full(self.n, mx, np.uint64); inn = np.full(self.n, mx, np.uint64)
            np.minimum.at(out, self.src, self.ekey); np.minimum.at(inn, self.dst, self.ekey)
            self._nk = np.where(out < mx, out, np.where(inn < mx, inn ^ np.uint64(0x9E3779B97F4A7C15), mx))
        return self._nk

    def pieces(self):
        """Each node's piece: the sets of nodes each of which a trip can reach from every other (strongly joined)."""
        if '_lab' not in self.__dict__:
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components
            self._lab = connected_components(coo_matrix((np.ones(len(self.src)), (self.src, self.dst)), shape=(self.n, self.n)), directed=True, connection='strong')[1]
        return self._lab

    def main(self):
        """Whether each node lies in the graph's main piece: the largest piece (pieces). A trip end joined to a node off it can
        neither leave nor be reached from most of the city."""
        if '_main' not in self.__dict__:
            lab = self.pieces(); m = np.zeros(self.n, bool)
            if len(self.nodes): m = lab == np.bincount(lab[self.nodes]).argmax()
            self._main = m
        return self._main

    def places(self):
        """Whether each node lies on a place of its own: a piece off the main one holding PLACE_M or more of the graph's links
        (each once, both ends on the piece), or holding a wharf (a node the bake marks as one) with every node of it beyond
        PLACE_NEAR_M of the main piece. Every other piece off the main one is a fragment."""
        if '_places' not in self.__dict__:
            used = np.zeros(self.n, bool); used[self.nodes] = True
            self._places = places_apart(self.pieces(), self.main(), used, self._links, self._wharf, self.x, self.y)
        return self._places

    def own_place(self, xy):
        """The place of its own (places) each point's nearest node lies on, as its piece's label, -1 where it lies on the
        main piece or a fragment."""
        n = self._nearest(np.asarray(xy, float).reshape(-1, 2), 1, np.inf, None)[0][:, 0]
        ok = n >= 0; out = np.full(len(n), -1, np.int64); on = ok.copy(); on[ok] = self.places()[n[ok]]
        out[on] = self.pieces()[n[on]]; return out

    def pool(self, among=None, place=-1):
        """The nodes a point may join and their tree, each with a link out of a tunnel (ends): every such node of the graph
        (None); those of its main piece ('main'); those of its main piece and, where place is a piece's label, of that place of
        its own ('reached'); those of the latter not on a service way's edges alone ('front', where people come out of a
        building's front)."""
        if among is None: return self.ends, self.tree()
        if among not in ('main', 'reached', 'front'): raise ValueError(f'no pool {among!r}')
        if among == 'main': place = -1
        key = f'_pool_{among}_{place}'
        if key not in self.__dict__:
            on = self.main() if place < 0 else self.main() | (self.places() & (self.pieces() == place))
            ok = on[self.ends] & (~self.lane_only[self.ends] if among == 'front' else True)
            nd = self.ends[ok]; self.__dict__[key] = (nd, cKDTree(np.column_stack([self.x[nd], self.y[nd]])) if len(nd) else None)
        return self.__dict__[key]

    def nearest(self, xy, k, ub, among=None):
        """Each point's k nearest nodes within ub, nearest first, those at one distance in the order of their keys
        (node_keys; JOINS): the tree is asked for more than k, and for more again where the k-th's distance runs to the last
        it gave; among a pool of the nodes (pool). With 'reached' or 'front', each point's pool is the main piece and the
        place its own nearest node lies on, if any (own_place: the orchestrator's word, 9 December 2026, a point joins a place
        only where its nearest node lies on it). Returns (nodes (n, k), -1 where none; distances, inf where none)."""
        xy = np.asarray(xy, float).reshape(-1, 2)
        if among not in ('reached', 'front'): return self._nearest(xy, k, ub, among)
        own = self.own_place(xy); nodes = np.full((len(xy), k), -1, np.int64); dist = np.full((len(xy), k), np.inf)
        for p in np.unique(own):
            r = np.nonzero(own == p)[0]; nodes[r], dist[r] = self._nearest(xy[r], k, ub, among, int(p))
        return nodes, dist

    def _nearest(self, xy, k, ub, among=None, place=-1):
        nk = self.node_keys(); pn, tree = self.pool(among, place); m = len(pn); mx = np.iinfo(np.uint64).max
        nodes = np.full((len(xy), k), -1, np.int64); dist = np.full((len(xy), k), np.inf)
        rows = np.arange(len(xy)); K = min(k + 8, m)
        while len(rows) and K > 0:
            d, i = tree.query(xy[rows], k=K, distance_upper_bound=ub)
            d, i = np.asarray(d).reshape(len(rows), K), np.asarray(i).reshape(len(rows), K)
            kk = min(k, K)
            more = (K < m) & np.isfinite(d[:, -1]) & (d[:, -1] == d[:, kk - 1])
            ok = ~more; d, i = d[ok], i[ok]
            nd = np.where(np.isfinite(d), pn[np.minimum(i, m - 1)], -1)
            key = np.where(nd >= 0, nk[np.maximum(nd, 0)], mx)
            o = np.lexsort((key, d))[:, :kk]
            nodes[rows[ok], :kk] = np.take_along_axis(nd, o, 1); dist[rows[ok], :kk] = np.take_along_axis(d, o, 1)
            rows = rows[more]; K = min(2 * K, m)
        return nodes, dist

    def attach(self, xy, k=6, reach=150.0, far=600.0, among=None, pool_only=False):
        """The nodes each point joins the network at: its k nearest within reach, else its nearest within far, those at one
        distance in the order of their keys (nearest). With a pool (nearest: 'reached', the main piece and the place the
        point's own nearest node lies on), the k nearest of the pool where any of it lies within reach, else the pool's
        nearest within far, else (but with pool_only) as without. A far step whose straight line lies half or more over
        `water` (where the graph has it) is not taken, and the point joins as without the pool (round eleven: Goat Island's
        cells had been sent across the harbour); nor is the last step, to the nearest node of any piece within far, and a
        point it refuses joins nothing (round twelve: 915 of Sydney's cells crossed the water so, the heaviest 181 m, 73% of
        it over water). The nearest node alone is tried at each step: a second try would send most of Goat Island's cells back
        across. Returns (nodes (n, k) with -1 where none, costs (n, k) in metres, which is the straight line, inf where
        none)."""
        xy = np.asarray(xy, float).reshape(-1, 2)
        nodes, d = self.nearest(xy, k, reach, among)
        if among is not None:         # the pool within far before a piece of its own within reach (the joins' word, 9 December 2026)
            none = np.nonzero(nodes[:, 0] < 0)[0]
            if len(none):
                n1, d1 = self.nearest(xy[none], 1, far, among); got = n1[:, 0] >= 0
                if self.water is not None and got.any():           # never across water
                    g = np.nonzero(got)[0]; n = n1[g, 0]
                    got[g[self.water.wet(xy[none[g]], np.column_stack([self.x[n], self.y[n]]))]] = False
                nodes[none[got], 0] = n1[got, 0]; d[none[got], 0] = d1[got, 0]
            if pool_only: return nodes, d
            none = nodes[:, 0] < 0
            if none.any(): nodes[none], d[none] = self.nearest(xy[none], k, reach)
        none = nodes[:, 0] < 0
        if none.any():
            n1, d1 = self.nearest(xy[none], 1, far)
            got = n1[:, 0] >= 0
            if self.water is not None and got.any():           # the last step never across water either (round twelve)
                g = np.nonzero(got)[0]; n = n1[g, 0]
                wet = g[self.water.wet(xy[none][g], np.column_stack([self.x[n], self.y[n]]))]
                n1[wet, 0] = -1; d1[wet, 0] = np.inf
            nodes[none, 0] = n1[:, 0]; d[none, 0] = d1[:, 0]
        return nodes, d

    def attach_marked(self, xy, marked, reach, k=12, fallback=None, among=None, any_level=False):
        """The nodes each stop joins the network at: the network's own nodes for it (marked: node indices the bake marks as a
        station entrance, a stop or a wharf), each given to the nearest of the points within reach, at no cost, so a trip
        leaves by whichever is nearest its destination; with a pool (among: 'reached', the main piece and the place the stop's
        own nearest node lies on), a stop with any of its marked nodes in its pool joins those alone, and one whose marked
        nodes all lie off it joins its pool as attach() would have it (fallback: within its reach, else within far), else its
        marked nodes; a point that gets none joins as attach() would have it (fallback). A marked node joins only where it has
        a link out of a tunnel (`ends`), but with `any_level`: a station's marks are S's entrances placed from the map, and one
        in a public underpass is the station's way out (the orchestrator's round fifteen, mend 2, 10 December 2026: round
        fourteen's rule dropped every mark of Edmondson Park and Mount Kuring-gai)."""
        nodes = np.full((len(xy), k), -1, np.int64); cost = np.full((len(xy), k), np.inf)
        if len(marked) and len(xy):
            mk = marked[np.isin(marked, self.nodes[~self.cut[self.nodes]] if any_level else self.ends)]     # a stop's node every link of which is in a tunnel joins nothing, nor one the paid side cuts off
            d, j = cKDTree(xy).query(np.column_stack([self.x[mk], self.y[mk]]), k=1, distance_upper_bound=reach)
            ok = np.isfinite(d); mk, j, d = mk[ok], j[ok], d[ok]
            ashore = np.zeros(0, np.int64)
            if among is not None and len(mk):
                inp_ = self.main()[mk]
                if among != 'main':           # or on the place the stop's own nearest node lies on
                    own = self.own_place(xy)[j]; inp_ = inp_ | ((own >= 0) & self.places()[mk] & (self.pieces()[mk] == own))
                has = np.zeros(len(xy), bool); has[j[inp_]] = True
                off = np.unique(j[~has[j]])                # a stop whose marked nodes all lie off the pool: the pool as a cell joins it
                if len(off):
                    pn, pc = self.attach(xy[off], **({**(fallback or {}), 'among': among, 'pool_only': True})); got = pn[:, 0] >= 0
                    ashore = off[got]; kk = min(k, pn.shape[1]); nodes[ashore, :kk] = pn[got, :kk]; cost[ashore, :kk] = pc[got, :kk]
                keep = (inp_ | ~has[j]) & ~np.isin(j, ashore); mk, j, d = mk[keep], j[keep], d[keep]
            o = np.lexsort((self.node_keys()[mk], d, j)); mk, j = mk[o], j[o]         # at one distance, by their keys (JOINS)
            rank = np.arange(len(j)) - np.searchsorted(j, j)
            keep = rank < k; nodes[j[keep], rank[keep]] = mk[keep]; cost[j[keep], rank[keep]] = 0.0
        none = nodes[:, 0] < 0
        if none.any():
            fb = self.attach(xy[none], **(fallback or {})); kk = min(k, fb[0].shape[1])
            nodes[none, :kk] = fb[0][:, :kk]; cost[none, :kk] = fb[1][:, :kk]
        return nodes, cost


def places_apart(lab, main, used, links, wharf_nodes, x, y):
    """Whether each node lies on a place apart (Graph.places), given each node's piece (lab), the main piece, the nodes on
    the graph (used), its links (a, b, lengths) and the wharves."""
    n = len(lab); a, b, L = links; same = lab[a] == lab[b]
    place = np.bincount(lab[a[same]], L[same], minlength=n) >= PLACE_M
    wharf = np.zeros(n, bool); wharf[lab[np.nonzero(wharf_nodes & used)[0]]] = True
    on = np.nonzero(used & ~main & wharf[lab])[0]
    if len(on) and main.any():
        mn = np.nonzero(main)[0]
        d = cKDTree(np.column_stack([x[mn], y[mn]])).query(np.column_stack([x[on], y[on]]))[0]
        near = np.zeros(n, bool); near[lab[on[d <= PLACE_NEAR_M]]] = True
        place |= wharf & ~near
    return used & ~main & place[lab]


def reached(n, a, b, L, wharf, x, y):
    """Whether each of n nodes lies on the main piece or a place apart of the walking network of links a-b (lengths L), each
    walked both ways, as Graph.main and Graph.places find them."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k = a != b; used = np.zeros(n, bool); used[a[k]] = True; used[b[k]] = True
    lab = connected_components(coo_matrix((np.ones(int(k.sum())), (a[k], b[k])), shape=(n, n)), directed=False)[1]
    main = np.zeros(n, bool)
    if used.any(): main = lab == np.bincount(lab[used]).argmax()
    return main | places_apart(lab, main, used, (a, b, L), wharf, x, y)


def paid_record(net, G):
    """The paid sides on the walking graph G, for the report (item 5): the walking links inside a station's fare gates,
    which it leaves out, and their length in km; the nodes only they meet (inside); the nodes they cut off and the length
    of the graph's links between two of them. A network marking none needs no graph (G may be None)."""
    pd = net.walk & net.paid
    if not pd.any(): return {'links': 0, 'km': 0.0, 'inside': 0, 'cutOff': 0, 'cutOffKm': 0.0}
    L = net.length.astype(np.float64); a, b, Lg = G._links; c = G.cut[a] & G.cut[b]
    return {'links': int(pd.sum()), 'km': round(float(L[pd].sum()) / 1000, 2), 'inside': int(G.inside.sum()),
            'cutOff': int(G.cut.sum()), 'cutOffKm': round(float(np.asarray(Lg, np.float64)[c].sum()) / 1000, 2)}


# ------------------------------------------------------------------ the work
_W = {}   # what the workers read, set before the pool forks


def run(graph, O_xy, O_att, O, D_xy, D_att, D, cols, block=1500.0, batch=16, procs=8, seed=1, label='', pairs=None, arrivals=False, matrix=False,
        indoor=None, per_origin=False, group='', draws=1, draw0=0, firsts=False):
    """Loads for every column. O (n_origins, ko) origin masses; D (n_dest, kd) destination weights; *_att the (nodes,
    costs) of attach(). cols: list of dicts {o: column of O, d: column of D, beta: per km, reach: metres, pair: optional
    index into pairs}. A column with a pair spreads each origin's trips not by decay but by the journeys between units:
    pairs[i] = (P, ou, du), P a sparse matrix of flows from unit to unit, ou and du each origin's and destination's unit;
    an origin in unit u sends to a destination d in proportion to P[u, unit of d] times d's weight over the weight of its
    unit's destinations (so each pair of units carries what P gives it, as the pair's share of its origin unit's trips).
    Returns (loads (nlinks, 2, ncols) float32: along each link's direction and against it; stats per column, with, if
    `arrivals`, the trips ending at each destination, (ncols, n_dest)). With `matrix`, nothing is laid: the stats carry
    instead the first column's decay between each origin and each destination in reach, exp(-beta d) (stats['matrix'] =
    (origin, destination, value) arrays), on the same perturbed costs as a run with the same origins, destinations,
    block, batch and seed lays them, so that trips balanced on it (loads.balance) are laid exactly as balanced. With
    `indoor` = (each origin's unit, each destination's unit, -1 for none[, each origin's cell, each destination's cell]),
    the trips between an origin and a destination of one unit (one shopping centre: malls.py) count in the origin's share
    as any other, and are made indoors, not laid (stats['indoor'], per column); with the cells, a unit's trips from a cell
    to itself, never on a link, are told apart (stats['indoorCell']: the review of e749ea1). With `per_origin`, the trips
    laid from each origin (stats['laidO'], (n_origins, ncols)). With `firsts`, the trips of each origin by the node they
    begin at, the one its join leads to (stats['firsts'] = (origin, node, trips (n, ncols)), each pair once: a station's
    split among its doors, round nineteen, item 2).
    The draws: each origin's `draws` (one number, or one an origin), numbered from `draw0`, keyed to `seed`, `group`, the
    origin's place and each edge (draw_key, perturb); its trips are laid a k-th along each of its k draws, and every figure
    returned is the mean over them. A batch is `batch` draws, each searched on its own costs."""
    t0 = time.time()
    oc = np.array([c['o'] for c in cols]); dc = np.array([c['d'] for c in cols])
    beta = np.array([c['beta'] for c in cols], float) / 1000.0; reach = np.array([c['reach'] for c in cols], float)
    used = (O[:, np.unique(oc)] > 0).any(1)
    oi = np.nonzero(used & (O_att[0][:, 0] >= 0))[0]
    unjoined = used & (O_att[0][:, 0] < 0)          # an origin that joins nothing: its trips are lost, counted apart
    kdraw = np.array(np.broadcast_to(np.asarray(draws, np.int64), (len(O_xy),)))
    if (kdraw[oi] < 1).any(): raise ValueError('every origin draws at least once')
    if matrix and (kdraw[oi] != 1).any(): raise ValueError('the decays between origins and destinations are read from one draw at a time')
    lim = reach.max() * (1 + NOISE / 2) + float(np.nanmax(np.where(np.isfinite(O_att[1]), O_att[1], 0)))
    margin = lim / max(graph.fastest, 0.3) + 200.0
    bx = np.floor(O_xy[oi, 0] / block).astype(np.int64); by = np.floor(O_xy[oi, 1] / block).astype(np.int64)
    key = bx * 1_000_003 + by; order = np.argsort(key, kind='stable'); key = key[order]
    cuts = np.nonzero(np.diff(key))[0] + 1
    jobs = [(int(k), oi[order[a:b]]) for k, a, b in zip(range(len(cuts) + 1), np.r_[0, cuts], np.r_[cuts, len(order)])]
    # most work first, so the pool ends together (a block's draws, whatever its rank, never depend on the order)
    jobs.sort(key=lambda j: -int(kdraw[j[1]].sum()))
    pc = np.array([c.get('pair', -1) for c in cols])
    pz = []
    for k, (P, ou, du) in enumerate(pairs or []):
        P = P.tocsr().astype(np.float64)
        rs = np.asarray(P.sum(1)).ravel(); P = sparse_diags(1 / np.where(rs > 0, rs, 1)) @ P     # each origin unit's shares
        # each destination's part of its unit's weight, for the column(s) that use this pair
        dcol = [c['d'] for c in cols if c.get('pair', -1) == k][0]
        wu = np.bincount(du[du >= 0], weights=D[du >= 0, dcol], minlength=P.shape[1])
        part = np.where(du >= 0, D[:, dcol] / np.where(wu[np.maximum(du, 0)] > 0, wu[np.maximum(du, 0)], 1), 0)
        pz.append((P.tocsr(), ou, du, part.astype(np.float32)))
    _W.update(G=graph, O_xy=O_xy, O_att=O_att, O=O.astype(np.float32), D_xy=D_xy, D_att=D_att, D=D.astype(np.float32), oc=oc, dc=dc,
              beta=beta, reach=reach, lim=lim, margin=margin, batch=batch, seed=seed, pc=pc, pairs=pz, arrive=arrivals, matrix=matrix,
              indoor=indoor, per_origin=per_origin, gkey=group_key(group), draws=kdraw, draw0=int(draw0), firsts=bool(firsts) and not matrix)
    # edges by their source, for cutting a block's part out
    if 'esort' not in graph.__dict__:
        graph.esort = np.argsort(graph.src, kind='stable')
    loads = np.zeros((graph.nlinks, 2, len(cols)), np.float32)
    stats = dict(trips=np.zeros(len(cols)), lost=np.zeros(len(cols)), dsum=np.zeros(len(cols)), hist=np.zeros((len(cols), len(BINS) - 1)),
                 indoor=np.zeros(len(cols)), indoorCell=np.zeros(len(cols)))
    if arrivals: stats['arrive'] = np.zeros((len(cols), len(D_xy)))
    if per_origin: stats['laidO'] = np.zeros((len(O_xy), len(cols)))
    if matrix: stats['matrix'] = []
    if firsts and not matrix: stats['firsts'] = []
    _lib()
    if procs > 1 and len(jobs) > 1:
        from multiprocessing import get_context
        with get_context('fork').Pool(procs) as p:
            # summed in the order the blocks were set, whatever finishes first: float32 sums in the pool's finishing order
            # differed from run to run in their last bits (the review of 8 December)
            it = p.imap(_block, jobs, chunksize=1)
            for k, res in enumerate(it):
                _merge(loads, stats, res)
                if label and (k + 1) % max(1, len(jobs) // 10) == 0: N.log(f'{label}: {k + 1}/{len(jobs)} blocks, {time.time() - t0:.0f} s')
    else:
        for job in jobs: _merge(loads, stats, _block(job))
    stats['unjoined'] = np.asarray(O, np.float64)[unjoined][:, oc].sum(0) if unjoined.any() else np.zeros(len(cols))
    N.log(f'{label or "loads"}: {len(oi):,} origins in {len(jobs)} blocks, {len(cols)} columns, {time.time() - t0:.0f} s'
          + (f'; {int(unjoined.sum()):,} origins join nothing, their {stats["unjoined"].sum():,.0f} trips lost' if unjoined.any() else ''))
    if matrix:
        parts = stats['matrix']
        stats['matrix'] = tuple(np.concatenate([p[k] for p in parts]) if parts else np.zeros(0) for k in range(3))
    if 'firsts' in stats: stats['firsts'] = _firsts(stats['firsts'], len(cols))
    return loads, stats


def _firsts(parts, C):
    """(origin, node, trips by column) from pieces, each (origin, node) pair once, in their order."""
    if not parts: return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros((0, C))
    o, n, v = (np.concatenate([p[k] for p in parts]) for k in range(3))
    u, inv = np.unique(np.column_stack([o, n]), axis=0, return_inverse=True); s = np.zeros((len(u), C))
    np.add.at(s, inv.reshape(-1), v)
    return u[:, 0], u[:, 1], s


def _merge(loads, stats, res):
    link, d, val, st = res
    if len(link): loads[link, d] += val        # each (link, direction) once in a block's result
    for k in stats:
        if k == 'arrive': dj, a = st[k]; stats[k][:, dj] += a       # each destination once in a block's result
        elif k == 'laidO': oi, v = st[k]; stats[k][oi] += v          # each origin once in a block's result
        elif k in ('matrix', 'firsts'): stats[k].append(st[k])
        else: stats[k] += st[k]


def _block(job):
    W = _W; G = W['G']; bid, oidx = job
    ox, oy = W['O_xy'][oidx, 0], W['O_xy'][oidx, 1]; m = W['margin']
    x0, x1, y0, y1 = ox.min() - m, ox.max() + m, oy.min() - m, oy.max() + m
    inb = (G.x >= x0) & (G.x <= x1) & (G.y >= y0) & (G.y <= y1)
    es = G.esort; keep = inb[G.src[es]] & inb[G.dst[es]]; e = es[keep]
    loc = np.full(G.n, -1, np.int64); nodes = np.nonzero(inb)[0]; loc[nodes] = np.arange(len(nodes)); n = len(nodes)
    s_, d_ = loc[G.src[e]], loc[G.dst[e]]
    # origins: virtual nodes n.., with edges to where each joins the network
    oa, oac = W['O_att'][0][oidx], W['O_att'][1][oidx]
    ok = (oa >= 0) & np.isfinite(oac); ok &= np.where(oa >= 0, loc[np.maximum(oa, 0)] >= 0, False)
    vo = np.repeat(np.arange(len(oidx)), oa.shape[1]).reshape(oa.shape)
    vs, vd, vc = n + vo[ok], loc[oa[ok]], oac[ok] + EPS
    src = np.concatenate([s_, vs]); dst = np.concatenate([d_, vd]); base = np.concatenate([G.cost[e], vc])
    nv = n + len(oidx)
    # the CSR's own order, so that each draw's costs are written into its data directly
    o = np.lexsort((dst, src)); src, dst, base = src[o], dst[o], base[o]
    eid = np.concatenate([e, np.full(len(vs), -1)])[o]          # the graph's edge behind each CSR entry, -1 for virtual
    indptr = np.zeros(nv + 1, np.int64); np.add.at(indptr, src + 1, 1); indptr = np.cumsum(indptr)
    real = eid >= 0
    nr = int(real.sum()); assert real[:nr].all()                 # the network's edges first (the origins' own, n and above, after)
    ek = np.ascontiguousarray(G.ekey[eid[:nr]])
    g = csr_matrix((base.copy(), dst.astype(np.int32), indptr.astype(np.int32)), shape=(nv, nv))
    gd = g.data; assert gd.dtype == np.float64 and gd.flags.c_contiguous      # the origins' joins keep their cost; the rest is drawn
    # each origin's draws: rows of (origin in the block, the draw's number), keyed to the origin's place
    kd = W['draws'][oidx]; R = int(kd.sum())
    ob = np.repeat(np.arange(len(oidx)), kd)
    rj = W['draw0'] + np.arange(R) - np.repeat(np.cumsum(kd) - kd, kd)
    rkey = draw_key(W['seed'], W['gkey'], rj, np.rint(ox[ob]).astype(np.int64), np.rint(oy[ob]).astype(np.int64))
    rshare = 1.0 / kd[ob]
    # edge lookup by (parent, child)
    ekey = src[real] * nv + dst[real]; eord = np.argsort(ekey); ekey = ekey[eord]; eidx = np.nonzero(real)[0][eord]
    # destinations in the box, joined to local nodes
    dxy = W['D_xy']; din = (dxy[:, 0] >= x0) & (dxy[:, 0] <= x1) & (dxy[:, 1] >= y0) & (dxy[:, 1] <= y1)
    dj = np.nonzero(din)[0]
    da, dac = W['D_att'][0][dj], W['D_att'][1][dj]
    dl = np.where(da >= 0, loc[np.maximum(da, 0)], -1); dac = np.where(dl >= 0, dac, np.inf); dl = np.maximum(dl, 0)
    Dw = W['D'][dj]
    C = len(W['oc']); beta, reach = W['beta'], W['reach']
    Lb = np.zeros((len(src), C), np.float64)          # per CSR entry
    st = dict(trips=np.zeros(C), lost=np.zeros(C), dsum=np.zeros(C), hist=np.zeros((C, len(BINS) - 1)), indoor=np.zeros(C), indoorCell=np.zeros(C))
    lo = np.zeros((len(oidx), C)) if W.get('per_origin') else None
    same = cell = None
    if W.get('indoor') is not None:          # origin and destination in one shopping centre: made indoors
        iu_o, iu_d = W['indoor'][:2]
        same = lambda bo: (iu_o[oidx[bo]][:, None] >= 0) & (iu_o[oidx[bo]][:, None] == iu_d[dj][None, :])
        if len(W['indoor']) > 2:             # a cell's walk to itself, never on a link, told apart
            ic_o, ic_d = W['indoor'][2:4]
            cell = lambda bo: ic_o[oidx[bo]][:, None] == ic_d[dj][None, :]
    arr = np.zeros((C, len(dj))) if W.get('arrive') else None
    fm = [] if W.get('matrix') else None
    fr = [] if W.get('firsts') else None          # each draw's trips by the node its join leads to (the node whose parent is the origin)
    B = W['batch']
    for s0 in range(0, R, B):
        rr = np.arange(s0, min(R, s0 + B)); bo = ob[rr]; b = len(rr)
        dist = np.empty((b, nv)); pred = np.empty((b, nv), np.int32)
        for i, r in enumerate(rr):             # each draw on its own costs
            perturb(base[:nr], ek, rkey[r], gd[:nr])
            dist[i], pred[i] = dijkstra(g, directed=True, indices=n + int(bo[i]), return_predecessors=True, limit=W['lim'])
        # destination costs: through the cheapest of each destination's nodes
        dd_all = dist[:, dl] + dac[None]                  # (b, nd, k)
        kbest = np.argmin(dd_all, axis=2); dd = np.take_along_axis(dd_all, kbest[..., None], 2)[..., 0]
        dnode = np.take_along_axis(np.broadcast_to(dl, dd_all.shape), kbest[..., None], 2)[..., 0]
        dk = dd / (1 + NOISE / 2)                         # the trip's length, near enough
        reached = np.isfinite(dist)
        bi_, vi_ = np.nonzero(reached); M = len(bi_)
        pos = np.full((b, nv), -1, np.int64); pos[bi_, vi_] = np.arange(M)
        pl = pred[bi_, vi_].astype(np.int64)        # scipy gives int32: (parent * nv) must not overflow
        parent = np.where(pl >= 0, pos[bi_, np.maximum(pl, 0)], -1)
        S = np.zeros((M, C), np.float32)
        Om = W['O'][oidx[bo]][:, W['oc']] * rshare[rr][:, None]          # (b, C): each draw's share of its origin's trips
        fin = np.isfinite(dk)
        if fm is not None:          # the decay between each origin and each destination in reach; nothing laid
            f = np.exp(-beta[0] * np.where(fin, dk, 0)) * (fin & (dk <= reach[0])) * (Dw[:, W['dc'][0]][None, :] > 0)
            r_, c_ = np.nonzero(f > 0)
            fm.append((oidx[bo][r_].astype(np.int64), dj[c_].astype(np.int64), f[r_, c_]))
            continue
        rows = np.where(fin, pos[np.arange(b)[:, None], dnode], -1)
        h = np.clip(np.digitize(np.where(fin, dk, 0), BINS) - 1, 0, len(BINS) - 2)
        for c in range(C):
            if W['pc'][c] >= 0:
                P, ou, du, part = W['pairs'][W['pc'][c]]
                uo = ou[oidx[bo]]; ud = du[dj]; okd = ud >= 0
                sub = np.zeros((b, len(dj)))
                if (uo >= 0).any() and okd.any():
                    ru, ri = np.unique(np.maximum(uo, 0), return_inverse=True); cu, ci = np.unique(ud[okd], return_inverse=True)
                    blk = P[ru][:, cu].toarray()
                    sub[:, okd] = blk[ri][:, ci] * part[dj][okd][None, :]
                    sub[uo < 0] = 0
                w = sub * (fin & (dk <= reach[c]))
            else:
                w = Dw[:, W['dc'][c]][None, :] * np.exp(-beta[c] * np.where(fin, dk, 0)) * (fin & (dk <= reach[c]))
            tot = w.sum(1); has = tot > 0
            T = np.where(has[:, None], w / np.where(has, tot, 1)[:, None], 0) * Om[:, c][:, None]
            if same is not None:
                sm = same(bo)
                if sm.any():
                    sc = sm & cell(bo) if cell is not None else np.zeros_like(sm)
                    st['indoorCell'][c] += float(T[sc].sum()); st['indoor'][c] += float(T[sm & ~sc].sum()); T = np.where(sm, 0.0, T)
            st['lost'][c] += float(Om[~has, c].sum()); st['trips'][c] += float(T.sum()); st['dsum'][c] += float((T * np.where(fin, dk, 0)).sum())
            if lo is not None: np.add.at(lo[:, c], bo, T.sum(1))          # add.at: an origin's draws may share a batch
            st['hist'][c] += np.bincount(h.ravel(), weights=T.ravel(), minlength=len(BINS) - 1)
            if arr is not None: arr[c] += T.sum(0)
            k = T > 0
            np.add.at(S[:, c], rows[k], T[k].astype(np.float32))
        order = np.argsort(-dist[bi_, vi_], kind='stable')
        accumulate(order, parent, S)
        if fr is not None:
            f = np.nonzero(pl >= n)[0]
            fr.append((oidx[bo[bi_[f]]].astype(np.int64), nodes[vi_[f]].astype(np.int64), S[f].astype(np.float64)))
        # the edge into each node from its parent
        par_v = np.where(pl >= 0, pl, -1)
        q = par_v * nv + vi_; j = np.searchsorted(ekey, q); j = np.minimum(j, len(ekey) - 1)
        hit = (par_v >= 0) & (par_v < n) & (ekey[j] == q)
        edge = np.where(hit, eidx[j], -1)
        scatter(edge, S, Lb)
    if lo is not None: st['laidO'] = (oidx, lo)
    if fr is not None: st['firsts'] = _firsts(fr, C)
    if fm is not None:
        st['matrix'] = tuple(np.concatenate([p[k] for p in fm]) if fm else np.zeros(0) for k in range(3))
        return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros((0, C), np.float32), st
    nz = np.nonzero(real & (Lb.any(1)))[0]
    ge = eid[nz]
    if arr is not None: st['arrive'] = (dj, arr)
    return G.link[ge], G.dir[ge].astype(np.int64), Lb[nz].astype(np.float32), st
