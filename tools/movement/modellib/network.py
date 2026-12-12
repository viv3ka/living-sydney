"""The walking and riding network, read from a baked city's p tiles into one graph (docs/ACTIVE_TRAVEL_PLAN.md, "The contract").

A link is known by its tile and its id together: ids are unique only within a tile. A node is a key and a point: two link ends
are one node only when their keys are equal and their end vertices are the same point in all three coordinates (the contract's
amendments of 7 December 2026), so a node here is a row (key, east, height, south) in the tiles' sixteenths of a metre, which
compares exactly across tiles because every tile's origin is a whole metre.

Frame: metres east and north of the city's centre (tools/bake/geo.py), north = -south. Tile (tx, ty) covers east tx*1000 to
(tx+1)*1000 and north ty*1000 to (ty+1)*1000; its origin is its centre.

The graph is cached in .geo/<city>/movement/model/ under the city's version (meta.json `v`) and the box, so a second run on the
same bake reads it in a second or two. The network's own version (`Net.version`, which names every cached load) is a hash of
what the model reads of the tiles, everything but `w` and `r`: writing the weeks changes the city's version but not the
network's, so a rerun on a city the model has written reads its caches, and a rebake makes them again. `Net.bake` is the
city's version as read.
"""
import glob, hashlib, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bake'))
import ptile  # noqa: E402

KINDS = ptile.KINDS
K = {k: i for i, k in enumerate(KINDS) if k}
WALK, RIDE, ONEWAY, LIT, SEALED, BRIDGE, TUNNEL, PUSHED = (1 << i for i in range(8))
# PUSHED: "riders walk their bicycles here", set by the bake (with RIDE) on the walk-only links of the push-gap rule
# (assign.push_gaps; decision (b) of 8 December); on a bake that marks them the model's own rule does not run (assign.gaps)
PAID = 1 << 7       # byte 2's bit 7, "inside a station's fare gates" (the contract's amendment of 11 December 2026): a link on a
# train station's paid side, which no routed walk crosses (assign.Graph, push_gaps); never on a riding link. The tile's
# reader (ptile) has no name for it yet, so the model reads the bit from the attribute bytes, as it reads every other


def log(*a): print(f'[model {time.strftime("%H:%M:%S")}]', *a, file=sys.stderr, flush=True)


def city_dir(city, root=ROOT):
    return os.path.join(root, 'web', 'public', city, 'city')


def work_dir(city, root=ROOT):
    d = os.path.join(root, '.geo', city, 'movement', 'model'); os.makedirs(d, exist_ok=True); return d


def meta(city_path):
    with open(os.path.join(city_path, 'meta.json'), encoding='utf-8') as f: return json.load(f)


def _tile(args):
    """One p tile's links as flat arrays (a worker's job)."""
    path, tx, ty = args
    _, s = ptile.read(path)
    v, n, d, e, u = s['v'], s['n'].astype(np.int64), s['d'], s['e'], s['u']
    ends = np.cumsum(n); starts = ends - n
    ox16, os16 = (tx * 1000 + 500) * 16, -(ty * 1000 + 500) * 16
    first, last = v[starts].astype(np.int64), v[ends - 1].astype(np.int64)
    # node rows: key, east, height, south in sixteenths of a metre, global
    na = np.column_stack([e[:, 0].astype(np.int64), first[:, 0] + ox16, first[:, 1], first[:, 2] + os16])
    nb = np.column_stack([e[:, 1].astype(np.int64), last[:, 0] + ox16, last[:, 1], last[:, 2] + os16])
    along = v[:, 3].astype(np.float64) / 4.0
    length = along[ends - 1]
    # the midpoint along each link, east and north in metres
    E = (v[:, 0].astype(np.float64) + ox16) / 16.0; N = -(v[:, 2].astype(np.float64) + os16) / 16.0
    half = length / 2; mid = np.zeros((len(n), 2))
    li = np.repeat(np.arange(len(n)), n)
    # for each link the first vertex at or beyond half its length
    ge = along >= np.repeat(half, n)
    first_ge = np.full(len(n), -1); idx = np.nonzero(ge)[0]
    # the first index per link among those
    order = np.unique(li[idx], return_index=True)
    first_ge[order[0]] = idx[order[1]]
    j = np.maximum(first_ge, starts + 1); i0 = j - 1
    span = np.maximum(along[j] - along[i0], 1e-9); t = np.clip((half - along[i0]) / span, 0, 1)
    mid[:, 0] = E[i0] + t * (E[j] - E[i0]); mid[:, 1] = N[i0] + t * (N[j] - N[i0])
    out = dict(tx=np.full(len(n), tx, np.int16), ty=np.full(len(n), ty, np.int16), idx=np.arange(len(n), dtype=np.int32),
               id=u.astype(np.uint32), d=d.copy(), na=na, nb=nb, length=length.astype(np.float32), mid=mid.astype(np.float32),
               nv=n.astype(np.int32), vx=E.astype(np.float32), vy=N.astype(np.float32))
    if 'f' in s: out['f'] = np.asarray(s['f'], np.uint8).reshape(len(n), 4).copy()      # N's walkability features (city17)
    return out


def tiles_of(city_path, box=None):
    """The p tiles of a baked city as (path, tx, ty), within box (tx0, ty0, tx1, ty1) inclusive if given."""
    m = meta(city_path); out = []
    for tx, ty in m['tiles'].get('p', []):
        if box and not (box[0] <= tx <= box[2] and box[1] <= ty <= box[3]): continue
        out.append((os.path.join(city_path, 'p', f'{tx}_{ty}.bin.gz'), tx, ty))
    return out


# Section f of the p tile, N's walkability features (city17; docs/active-travel/walkability-features.md, 6031007): four
# bytes a link in d's order. Byte 0 the set-back from the kerb of the road beside, in half metres, 255 for none within
# 127 m; byte 1 that road's class plus one (bits 0-3) and its speed limit's index (4-7); byte 2 what lies on the left
# (0-2) and the right (3-5), and the surface (6-7); byte 3 the canopy in fifteenths (0-3), the road's lanes (4-6), and
# whether the crowns are the city's own (7).
SPEEDS = (None, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110)
FRONTS = (None, 'road', 'green', 'bush', 'water', 'shops', 'building', 'blank')
SURFACES = (None, 'paved', 'gravel', 'ground')
NO_FEATURES = np.array([255, 0, 0, 0], np.uint8)


class Net:
    """The network as arrays. Links: tx, ty, idx (its row in its tile), id, d (the tile's eight attribute bytes), a and b (its
    start and end node), length (metres along, in three dimensions), mid (east, north). Nodes: key, x, y (east, north), z
    (height). Vertices of link i: vx[vs[i]:vs[i+1]], vy[...]."""

    def __init__(self, arrays): self.__dict__.update(arrays)

    @property
    def kind(self): return self.d[:, 0]
    @property
    def flags(self): return self.d[:, 1]
    @property
    def mapped(self): return self.d[:, 2] & 3
    @property
    def crossing(self): return (self.d[:, 2] >> 2) & 3
    @property
    def beside(self): return self.d[:, 3].astype(np.int16) - 1          # the carriageway's class, -1 if none
    @property
    def width(self): return self.d[:, 4] / 4.0
    @property
    def grade(self): return self.d[:, 5].view(np.int8).astype(np.float32)
    @property
    def walk(self): return (self.d[:, 1] & WALK) > 0
    @property
    def ride(self): return (self.d[:, 1] & RIDE) > 0
    @property
    def oneway(self): return (self.d[:, 1] & ONEWAY) > 0
    @property
    def tunnel(self): return (self.d[:, 1] & TUNNEL) > 0
    @property
    def pushed(self): return (self.d[:, 1] & PUSHED) > 0
    @property
    def paid(self): return (self.d[:, 2] & PAID) > 0

    def kinds(self, *names): return np.isin(self.d[:, 0], [K[n] for n in names])

    # section f (None on a bake without it)
    def _f(self, col): f = getattr(self, 'f', None); return None if f is None else f[:, col]
    @property
    def setback(self): b = self._f(0); return None if b is None else np.where(b == 255, np.nan, b / 2.0)       # metres from the kerb
    @property
    def road(self): b = self._f(1); return None if b is None else (b & 15).astype(np.int16) - 1                # the road beside's class, -1 none
    @property
    def speed(self):
        b = self._f(1)
        return None if b is None else np.array([np.nan if v is None else float(v) for v in SPEEDS + (None,) * 4], np.float32)[b >> 4]
    @property
    def front_left(self): b = self._f(2); return None if b is None else b & 7                                  # FRONTS
    @property
    def front_right(self): b = self._f(2); return None if b is None else (b >> 3) & 7
    @property
    def surface(self): b = self._f(2); return None if b is None else b >> 6                                    # SURFACES
    @property
    def canopy(self): b = self._f(3); return None if b is None else (b & 15) / 15.0
    @property
    def lanes(self): b = self._f(3); return None if b is None else (b >> 4) & 7
    @property
    def canopy_own(self): b = self._f(3); return None if b is None else (b >> 7) > 0

    def ref(self, i):
        """The name of link i across tiles: tx_ty:id."""
        return f'{int(self.tx[i])}_{int(self.ty[i])}:{int(self.id[i])}'

    def line(self, i): return np.column_stack([self.vx[self.vs[i]:self.vs[i + 1]], self.vy[self.vs[i]:self.vs[i + 1]]])


def load(city, box=None, root=ROOT, city_path=None, procs=8):
    """The network of a baked city (or of the p tiles in a box of tiles), cached by the city's version."""
    cp = city_path or city_dir(city, root); m = meta(cp)
    tag = m['v'] + ('' if not box else '-' + '_'.join(str(int(b)) for b in box))
    cache = os.path.join(work_dir(city, root), f'net-{tag}.npz')
    if os.path.exists(cache):
        z = np.load(cache); A = {k: z[k] for k in z.files}
        if 'netv' not in A: A['netv'] = np.array(network_version(A))
        return Net(A | {'version': str(A.pop('netv')), 'bake': m['v'], 'box': box})
    t0 = time.time(); jobs = tiles_of(cp, box)
    if not jobs: raise SystemExit(f'no p tiles in {cp}' + (f' within {box}' if box else ''))
    if len(jobs) > 50 and procs > 1:
        from multiprocessing import get_context
        with get_context('fork').Pool(procs) as p: parts = p.map(_tile, jobs, chunksize=16)
    else: parts = [_tile(j) for j in jobs]
    cat = lambda k: np.concatenate([p[k] for p in parts])
    L = {k: cat(k) for k in ('tx', 'ty', 'idx', 'id', 'd', 'length', 'mid', 'nv', 'vx', 'vy')}
    if any('f' in p for p in parts):          # a tile without the section reads as no road within reach, and nothing known
        L['f'] = np.concatenate([p['f'] if 'f' in p else np.tile(NO_FEATURES, (len(p['id']), 1)) for p in parts])
    rows = np.concatenate([cat('na'), cat('nb')])
    uniq, inv = np.unique(rows, axis=0, return_inverse=True)
    inv = inv.reshape(-1); nL = len(L['id'])
    L['a'], L['b'] = inv[:nL].astype(np.int32), inv[nL:].astype(np.int32)
    L['nkey'] = uniq[:, 0].astype(np.uint32)
    L['nx'], L['nz'], L['ny'] = (uniq[:, 1] / 16.0).astype(np.float64), (uniq[:, 2] / 16.0).astype(np.float32), (-uniq[:, 3] / 16.0).astype(np.float64)
    L['vs'] = np.concatenate([[0], np.cumsum(L.pop('nv').astype(np.int64))])
    # what each node is (byte 6 of d: a station entrance, a stop, a wharf), from either end that says
    nt = np.zeros(len(uniq), np.uint8)
    for col, sh in ((L['a'], 0), (L['b'], 2)):
        t = (L['d'][:, 6] >> sh) & 3; k = t > 0; nt[col[k]] = np.maximum(nt[col[k]], t[k])
    L['ntype'] = nt
    L['netv'] = np.array(network_version(L))
    np.savez(cache, **L)
    log(f'network {city}{" box " + str(box) if box else ""}: {nL:,} links, {len(uniq):,} nodes from {len(jobs)} tiles in {time.time() - t0:.0f} s')
    return Net(L | {'version': str(L.pop('netv')), 'bake': m['v'], 'box': box})


NET_KEYS = ('tx', 'ty', 'idx', 'id', 'd', 'length', 'vx', 'vy', 'vs', 'a', 'b', 'nkey', 'nx', 'ny', 'nz')


def network_version(A):
    """The network's version: a hash of the links, their attributes and geometry, and the nodes, as read from the tiles'
    sections other than `w` and `r` (with the features of section `f` where the bake gives them, so that a network without
    them keeps the version it had)."""
    return digest(*[np.asarray(A[k]) for k in NET_KEYS + (('f',) if 'f' in A else ())])[:10]


def digest(*parts):
    """A short hash of what a result depends on, for its cache file's name."""
    h = hashlib.sha256()
    for p in parts:
        if isinstance(p, np.ndarray): h.update(np.ascontiguousarray(p).tobytes())
        else: h.update(json.dumps(p, sort_keys=True, default=str).encode())
    return h.hexdigest()[:12]
