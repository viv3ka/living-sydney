"""The trees a city's rules hand the bake, and what each tree in a `t` tile carries besides its place and height.

A city's rules (tools/bake/cities/<id>.py) may give TREE_SOURCES and TREES, and with them TREE_COVER and TREE_POOLS, as
tools/bake/cities/__init__.py describes. This module reads them, names each tree's taxon, resolves the taxon to a row of the
trait table (shared/nature/trees.json), and merges the city's trees with the ones the bake places itself. Every tree a city
gives is kept, however many a tile holds. A tree of the bake's own is dropped within NEAR metres of one of the city's; where
it stands in a park or the bush, also within REACH of one of an inventory's that stands in a park or the bush too. A council
lists every tree in the parks it surveys, so a park it has surveyed holds only its trees, while one it has not keeps the
bake's, even behind a fence lined with the council's street trees; a council lists its streets but not the gardens behind
them, so there the bake's stay beside its own. The bake's own then fill what is left of the tile's CAP. BAKE_TREES=<module in
tools/bake> takes the hook from that module instead of the city's, to prove the bake with a fixture (trees_fixture.py)
before a city has its own.

Each source has a kind. An inventory's trees (the default) are kept where they stand. A survey from the air ('aerial')
finds crowns, not trunks, and centres each wherever it overhangs, so its trees pass through the bake's own mask, as the
bake's own do (roofs, roads, rail, water); an inventory's tree within REPLACE metres replaces one, and so does one whose
trunk stands inside the crown's radius where the two heights agree (replace()), so that a named tree is drawn once; the rest
are kept as an inventory's are, past the cap. Where the survey reaches (TREE_COVER) the bake places none
of its own. A vegetation map ('map') names no tree: it gives pools of the species likely in each place (TREE_POOLS), and each
tree of the bake's own in a pool's cell takes a taxon from it, drawn by weight with a hash of where it stands, so that every
bake draws the same; its basis is estimated, its source the pool's, its place still the bake's own. Its height is the bake's
own too, unless the pool's entry names a stratum (STRATA) that bands it: then it takes a height in that band, by a second
hash of where it stands, and never taller than the bake drew it.

Beside the four int16 of section `t` (east, ground, south, height x 10), a tree tile may carry, index for index:
  k  u2  the tree's taxon: an index into trees.json's `taxa`; 0 for none
  q  u2  bits 0-9 its source (an index into trees.json's `sources`; 0 for none; up to 1,023), bits 10-11 how its height is
         known (0 its source measured it, or gave a class whose middle it takes; 1 another survey measured it, an aerial
         LiDAR point; 2 estimated, by an equation, a fit or a median, or the bake's own), bits 12-13 its basis (0
         representative, 1 estimated, 2 observed), bits 14-15 where it stands, for the city's default mix (0 not recorded,
         1 bush, 2 park, 3 street or garden). Bits 10-11 were the top of the source's until 5 December 2026, when no city had
         more than two sources, so every q written before reads as heights of the source's own.
  c  u1  its crown's width in half metres; 0 when not known
A section that would be all zeros is left out, so a city baked without the hook has no `k` or `c`. Every tree tile the bake
writes has `q`, since each tree's setting is recorded (no land use under it counts as street or garden) and each of a city's
own trees has a source. A city baked before this has none of the three, and the page draws its trees as it always has.
"""
import json, math, os, unicodedata, importlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRAITS = os.path.join(HERE, '..', '..', 'shared', 'nature', 'trees.json')
CAP, NEAR, REACH = 5200, 4.0, 20.0   # REACH: in a park or the bush (above), tuned on central Melbourne (handoff-trees-mechanism.md)
REPLACE = 3.0   # an inventory's tree within this of one found from the air replaces it (the contract, 5 December 2026)
# and beyond it, one whose trunk stands inside the crown's own radius, to UNDER m at most, where the crown's height is between
# HEIGHTS times the tree's: the crown could be its own, found off its trunk (the contract, settled 5 December 2026)
UNDER, HEIGHTS = 8.0, (0.5, 1.5)
BASIS = {'representative': 0, 'estimated': 1, 'observed': 2}
KINDS = ('inventory', 'aerial', 'map')
SOURCES = 1023   # room in q's bits 0-9, after the 0 that means none
# where a tree stands, by the land use under it (bake.py's area classes); anything else, or none, is a street or garden
BUSH, PARK, STREET = 1, 2, 3
SETTING = {**{c: BUSH for c in ('wood', 'reserve', 'scrub', 'wetland')}, **{c: PARK for c in ('park', 'grass', 'cemetery', 'golf', 'campus', 'pitch', 'playground')}}
# A pool's entry may name the stratum its taxon grows in, a fourth word (the contract, 6 December 2026). A pooled tree had
# kept the height the bake drew for its land use, so a small tree stood in the canopy; a `small` tree or a `mangrove` is
# drawn at a height in its band instead, in metres, and never taller than the bake drew it; a `canopy` tree, or an entry
# with no word, keeps the bake's height. A pool names a band, never metres: the bands live here alone.
STRATA = {'canopy': None, 'small': (3.0, 10.0), 'mangrove': (2.0, 10.0)}
HEIGHT_SALT = 0x5EED_4E16   # the height's own draw, apart from the one that picks the taxon (unit's salt 0)

def trait_key(name):
    """An accepted name as a trait table key: lower case, ASCII, hyphens ("Platanus × hispanica" -> platanus-x-hispanica)."""
    s = unicodedata.normalize('NFKD', str(name).replace('×', 'x')).encode('ascii', 'ignore').decode().lower()
    return '-'.join(w for w in ''.join(c if c.isalnum() else ' ' for c in s).split())

def trait_keys(path=TRAITS):
    try: return {r['key'] for r in json.load(open(path, encoding='utf-8')).get('rows', []) if r and r.get('key')}
    except (OSError, ValueError): return set()

def resolve(name, keys):
    """The row a tree is drawn from: its species' row, else its genus's, else None."""
    k = trait_key(name)
    if not k: return None
    if k in keys: return k
    g = k.split('-')[0]
    return g if g in keys else None

def hook_module(city):
    """The module whose TREES and TREE_SOURCES the bake takes: BAKE_TREES's when set, else the city's rules."""
    m = os.environ.get('BAKE_TREES')
    return importlib.import_module(m) if m else city

_MIX = [np.uint64(v) for v in (0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x632BE59BD9B4E019, 0xFF51AFD7ED558CCD, 0xC4CEB9FE1A85EC53)]
def unit(X, Y, salt=0):
    """A number in [0, 1) for each pair of whole numbers, the same on every machine and at every bake: the pools' draw, keyed
    on where a tree stands in sixteenths of a metre (a multiply-xorshift finaliser, as in SplitMix64). Another salt gives
    another draw from the same places, unrelated to the first; salt 0 is the taxon's."""
    h = (np.ascontiguousarray(X, 'i8').view('u8') * _MIX[0]) ^ (np.ascontiguousarray(Y, 'i8').view('u8') * _MIX[1]) ^ _MIX[2] ^ np.uint64(salt)
    for m in _MIX[3:]: h ^= h >> np.uint64(33); h *= m
    h ^= h >> np.uint64(33)
    return (h >> np.uint64(11)).astype('f8') / float(1 << 53)

class Grid:
    """A city's grid of whole numbers over (south, west, north, east), rows from north to south and columns from west to east,
    read at points in the bake's metres. geo.fwd is linear in longitude and in latitude apart, so a cell of degrees is a cell
    of metres too, and the grid is read without projecting any point back."""
    def __init__(self, d, fwd, what, binary=False):
        try: S, W, N, E = (float(d[k]) for k in ('south', 'west', 'north', 'east'))
        except (KeyError, TypeError, ValueError): raise ValueError(f'{what}: south, west, north and east must be numbers') from None
        if not (S < N and W < E): raise ValueError(f'{what}: south must lie below north, and west of east')
        g = np.asarray(d.get('grid'))
        if g.ndim != 2 or not g.size: raise ValueError(f'{what}: grid must be a 2-D array, rows from north to south and columns from west to east')
        if g.dtype.kind == 'b': g = g.view('u1')
        elif g.dtype.kind == 'f':
            if not np.isfinite(g).all() or (g != np.round(g)).any(): raise ValueError(f'{what}: grid must hold whole numbers')
            g = g.astype('i8')
        elif g.dtype.kind not in 'iu': raise ValueError(f'{what}: grid must hold whole numbers, not {g.dtype}')
        lo, hi = int(g.min()), int(g.max())
        if lo < 0: raise ValueError(f'{what}: grid holds {lo}; its numbers start at 0, for none')
        if binary and hi > 1: raise ValueError(f'{what}: grid must hold 0 and 1 only, not {hi}')
        self.g = g if g.dtype.itemsize <= 2 and g.dtype.kind == 'u' else g.astype('u1' if hi < 256 else 'u2' if hi < 65536 else 'u4')
        self.max, self.shape = hi, g.shape
        X0, Y0 = fwd(W, S); X1, Y1 = fwd(E, N)
        self.x0, self.y1 = float(X0), float(Y1); self.dx, self.dy = (float(X1) - self.x0) / g.shape[1], (self.y1 - float(Y0)) / g.shape[0]

    def at(self, x, y):
        """The grid's number at each x, y (the bake's metres); 0 outside it."""
        c = np.floor((np.asarray(x, 'f8') - self.x0) / self.dx); r = np.floor((self.y1 - np.asarray(y, 'f8')) / self.dy)
        ok = (c >= 0) & (c < self.shape[1]) & (r >= 0) & (r < self.shape[0])
        out = np.zeros(len(c), self.g.dtype); out[ok] = self.g[r[ok].astype('i8'), c[ok].astype('i8')]
        return out

def mask_at(bm, tile=1000):
    """Whether the bake's mask for a tile (a square grid, rows from north: roofs, roads, rail, water) covers each x, y in the
    tile's metres; the same reading of it as for OpenStreetMap's mapped trees (bake.py, osm_trees)."""
    n = bm.shape[0]; cell = tile / n
    return lambda x, y: bm[np.clip(np.floor((tile - np.asarray(y, 'f8')) / cell).astype('i8'), 0, n - 1), np.clip(np.floor(np.asarray(x, 'f8') / cell).astype('i8'), 0, n - 1)]

class Hook:
    """A city's trees, bucketed by tile, with their taxa and sources numbered as trees.json numbers them; where its survey from
    the air reaches; and its pools of estimated species."""
    def __init__(self, mod, geo, bounds, fwd, tile=1000, keys=None):
        self.sources = [dict(s) for s in getattr(mod, 'TREE_SOURCES', None) or []]
        fn, cover, pools = (getattr(mod, k, None) for k in ('TREES', 'TREE_COVER', 'TREE_POOLS'))
        fn, cover, pools = (f if callable(f) else None for f in (fn, cover, pools))
        self.on = bool(fn or pools)
        self.taxa, self.by, self.tile_size, self.all = [], {}, tile, np.zeros((0, 6))
        self.cover = self.pools = None; self.replaced = self.replaced_under = self.n_aerial = self.n_pools = 0
        if len(self.sources) > SOURCES: raise ValueError(f'TREE_SOURCES: {len(self.sources)} sources; a tile has room for {SOURCES:,}')
        for i, s in enumerate(self.sources):
            s['kind'] = s.get('kind') or 'inventory'
            if s['kind'] not in KINDS: raise ValueError(f'TREE_SOURCES[{i}]: kind {s["kind"]!r} is not one of {", ".join(KINDS)}')
        # by q's bits 0-9: which sources surveyed from the air
        self.aerial = np.array([False] + [s['kind'] == 'aerial' for s in self.sources])
        self.has_air = bool(self.aerial.any())
        keys = trait_keys() if keys is None and (fn or pools) else keys
        idx, common = {}, {}   # taxa, numbered from 1 in order of first appearance: the city's trees', then its pools'
        if fn: self._trees(fn(geo, tuple(bounds)), bounds, fwd, tile, idx, common)
        if cover: self.cover = Grid(cover(geo, tuple(bounds)), fwd, 'TREE_COVER', binary=True)
        if pools: self._pools(pools(geo, tuple(bounds)), fwd, idx, common)
        if len(idx) > 65535: raise ValueError(f'TREES and TREE_POOLS: {len(idx)} taxa; a tile has room for 65,535')
        self.taxa = [dict(n=nm, c=common[nm] or None, k=resolve(nm, keys)) for nm in idx]

    @staticmethod
    def _name(nm, cm, idx, common):
        """The taxon numbered for a name (0 for none), numbering it if it is new and taking a common name if it had none."""
        nm = nm.strip() if isinstance(nm, str) else ''
        if not nm: return 0
        j = idx.get(nm)
        if j is None: j = idx[nm] = len(idx) + 1; common[nm] = ''
        if not common[nm] and isinstance(cm, str) and cm.strip(): common[nm] = cm.strip()
        return j

    def _trees(self, d, bounds, fwd, tile, idx, common):
        cols = ('lon', 'lat', 'h', 'crown', 'name', 'common', 'basis', 'src')
        miss = [c for c in cols if c not in d]
        if miss: raise ValueError(f'TREES returned no {", ".join(miss)}')
        n = len(d['lon'])
        if any(len(d[c]) != n for c in cols): raise ValueError('TREES: ' + ', '.join(f'{c} {len(d[c])}' for c in cols) + ': the arrays must be of one length')
        lon, lat = np.asarray(d['lon'], 'f8'), np.asarray(d['lat'], 'f8')
        h, crown = np.asarray(d['h'], 'f8'), np.asarray(d['crown'], 'f8')
        if n and not np.isfinite(h).all(): raise ValueError(f'TREES: {int((~np.isfinite(h)).sum())} trees have no height (h must always be a number)')
        b = d['basis']
        basis = (np.asarray(b).astype('i4') if isinstance(b, np.ndarray) and b.dtype.kind in 'iuf' else np.array([BASIS[v] if isinstance(v, str) else int(v) for v in b], 'i4')).reshape(-1)
        src = np.asarray(d['src'], 'i8').reshape(-1)
        if n and (basis.min() < 0 or basis.max() > 2): raise ValueError('TREES: basis is 0 representative, 1 estimated or 2 observed')
        if n and (src.min() < 0 or src.max() >= len(self.sources)): raise ValueError(f'TREES: src must index TREE_SOURCES (0 to {len(self.sources) - 1})')
        # how each height is known; optional, and absent means the source measured every one
        if 'hsrc' in d and d['hsrc'] is not None:
            if len(d['hsrc']) != n: raise ValueError(f'TREES: hsrc {len(d["hsrc"])}, lon {n}: the arrays must be of one length')
            hf = np.asarray(d['hsrc'], 'f8').reshape(-1)
            if n and (not np.isfinite(hf).all() or (hf != np.round(hf)).any() or hf.min() < 0 or hf.max() > 2):
                raise ValueError('TREES: hsrc is 0 the source measured it, 1 another survey did, or 2 estimated')
            hsrc = hf.astype('i8')
        else: hsrc = np.zeros(n, 'i8')
        taxon = np.fromiter((self._name(nm, cm, idx, common) for nm, cm in zip(d['name'], d['common'])), 'i4', n)
        x, y = fwd(lon, lat); x, y = np.asarray(x, 'f8'), np.asarray(y, 'f8')
        S, W, N, E = bounds; X0, Y0 = fwd(W, S); X1, Y1 = fwd(E, N)
        ok = np.isfinite(x) & np.isfinite(y) & (x >= float(X0)) & (x < float(X1)) & (y >= float(Y0)) & (y < float(Y1))
        # an inventory's tree replaces the trees found from the air that could be its own, so a named tree is drawn once
        air = self.aerial[src + 1]
        if self.has_air and (ok & air).any() and (ok & ~air).any():
            gone, under = replace(x, y, h, crown, np.flatnonzero(ok & air), np.flatnonzero(ok & ~air))
            ok[gone] = False; ok[under] = False; self.replaced, self.replaced_under = len(gone), len(under)
        q = (src + 1) | (hsrc << 10) | (basis << 12)   # sources are numbered from 1 in trees.json, after the null that means none
        cw = np.where(np.isfinite(crown) & (crown > 0), np.clip(np.round(crown * 2), 1, 255), 0)
        self.all = np.column_stack([x[ok], y[ok], np.clip(h[ok], 0.5, 120), cw[ok], taxon[ok], q[ok]])
        self.n_aerial = int(self.aerial[self.all[:, 5].astype('i8') & 1023].sum())
        key = np.floor(self.all[:, 0] / tile).astype('i8') * 100003 + np.floor(self.all[:, 1] / tile).astype('i8')
        order = np.argsort(key, kind='stable'); key = key[order]
        cut = np.flatnonzero(np.diff(key)) + 1
        for part in np.split(order, cut) if len(order) else []:
            i = part[0]; self.by[(int(math.floor(self.all[i, 0] / tile)), int(math.floor(self.all[i, 1] / tile)))] = part

    def _pools(self, d, fwd, idx, common):
        if not isinstance(d, dict): raise ValueError('TREE_POOLS must return a dict: south, west, north, east, grid, pools')
        self.pools = g = Grid(d, fwd, 'TREE_POOLS')
        lst = d.get('pools')
        if not isinstance(lst, (list, tuple)): raise ValueError('TREE_POOLS: pools must be a list, pools[n] the pool numbered n in the grid')
        if lst and lst[0]: raise ValueError('TREE_POOLS: pools[0] must be None: the grid numbers its pools from 1, and 0 means none, so pool n is pools[n]')
        if g.max >= len(lst): raise ValueError(f'TREE_POOLS: the grid names pool {g.max}, but pools has only {len(lst) - 1} after pools[0]; pool n is pools[n]')
        used = np.zeros(len(lst), bool)   # which pools the grid names, a band of rows at a time: a whole map's grid is large
        for i in range(0, g.shape[0], 256): used |= np.bincount(g.g[i:i + 256].ravel(), minlength=len(lst)) > 0
        self.pool_cum, self.pool_tax, self.pool_q, self.pool_band = [None] * len(lst), [None] * len(lst), np.zeros(len(lst), 'i8'), [None] * len(lst)
        self.n_strata = {k: 0 for k in STRATA}   # pool entries naming each stratum
        for n, p in enumerate(lst):
            if n == 0 or (p is None and not used[n]): continue
            if not isinstance(p, dict) or 'src' not in p or 'taxa' not in p: raise ValueError(f'TREE_POOLS: pools[{n}] must be a dict of src and taxa')
            s = p['src']
            if not isinstance(s, (int, np.integer)) or not 0 <= s < len(self.sources): raise ValueError(f'TREE_POOLS: pools[{n}] src must index TREE_SOURCES (0 to {len(self.sources) - 1})')
            if self.sources[s]['kind'] != 'map': raise ValueError(f'TREE_POOLS: pools[{n}] src {s} is a source of kind {self.sources[s]["kind"]!r}; a pool\'s must say kind "map"')
            tx, w, band = [], [], []
            for t in p['taxa']:
                if not isinstance(t, (list, tuple)) or len(t) not in (3, 4): raise ValueError(f'TREE_POOLS: pools[{n}] taxa must be (name, common, weight) or (name, common, weight, stratum)')
                st = t[3] if len(t) == 4 else None
                if st is not None and st not in STRATA: raise ValueError(f'TREE_POOLS: pools[{n}] gives {t[0]} the stratum {st!r}; a stratum is one of {", ".join(STRATA)}')
                if st is not None: self.n_strata[st] += 1
                band.append(STRATA.get(st) or (math.nan, math.nan))
                j = self._name(t[0], t[1], idx, common)
                if not j: raise ValueError(f'TREE_POOLS: pools[{n}] gives a taxon with no name')
                try: wt = float(t[2])
                except (TypeError, ValueError): wt = float('nan')
                if not math.isfinite(wt) or wt <= 0: raise ValueError(f'TREE_POOLS: pools[{n}] weighs {t[0]} at {t[2]!r}; a weight must be a number above 0')
                tx.append(j); w.append(wt)
            if not tx: raise ValueError(f'TREE_POOLS: pools[{n}] has no taxa')
            c = np.cumsum(w); self.pool_cum[n], self.pool_tax[n] = c / c[-1], np.array(tx, 'i4')
            if any(math.isfinite(b[0]) for b in band): self.pool_band[n] = np.array(band, 'f8')   # lowest and highest, NaN for none
            self.pool_q[n] = (s + 1) | (2 << 10) | (BASIS['estimated'] << 12)   # its height the bake's own, so estimated
        self.n_pools = int(sum(c is not None for c in self.pool_cum))

    def tile(self, tx, ty):
        """This tile's trees from the city, every one: columns x, y (metres from the tile's south-west corner), h, crown (half
        metres), taxon, q (source, height and basis; setting not yet set)."""
        p = self.by.get((tx, ty))
        if p is None: return np.zeros((0, 6))
        a = self.all[p].copy(); a[:, 0] -= tx * self.tile_size; a[:, 1] -= ty * self.tile_size
        return a

    def around(self, tx, ty, reach=REACH, aerial=None, home=True):
        """Where the city's trees stand in this tile and within reach of it, in the tile's metres: the bake's own near a
        tile's edge are measured against the city's trees across it too. aerial True or False takes only the trees found
        from the air, or only the others; home False leaves out this tile's own."""
        if not self.by: return np.zeros((0, 2))
        parts = [self.by[k] for k in ((tx + i, ty + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if home or i or j) if k in self.by]
        if not parts: return np.zeros((0, 2))
        p = np.concatenate(parts)
        if aerial is not None: p = p[self.aerial[self.all[p, 5].astype('i8') & 1023] == aerial]
        s = self.tile_size; xy = self.all[p, :2] - [tx * s, ty * s]
        return xy[(xy[:, 0] > -reach) & (xy[:, 0] < s + reach) & (xy[:, 1] > -reach) & (xy[:, 1] < s + reach)]

    def merge(self, tx, ty, pts, setting_at=None, masked=None):
        """The trees of tile (tx, ty), as merge() gives them, from the city's (Hook.tile) and the bake's own (pts: x, y, h,
        setting). Trees found from the air go where masked(x, y) (mask_at, the mask the bake's own were placed under) says
        the bake places none, and count among the city's for NEAR, not for REACH; where the survey reaches (TREE_COVER) the
        bake's own go; those left that stand in a pool's cell (TREE_POOLS) take a taxon from it."""
        inv, s = self.tile(tx, ty), self.tile_size
        pts = np.asarray(pts, 'f8').reshape(-1, 4)
        if self.cover is not None and len(pts): pts = pts[self.cover.at(pts[:, 0] + tx * s, pts[:, 1] + ty * s) == 0]
        if self.has_air:
            air = self.aerial[inv[:, 5].astype('i8') & 1023]
            if masked is not None and air.any():
                gone = np.zeros(len(inv), bool); gone[air] = np.asarray(masked(inv[air, 0], inv[air, 1]), bool)
                inv, air = inv[~gone], air[~gone]
            rest = self.around(tx, ty, aerial=False)
            out = merge(inv, pts, setting_at, np.concatenate([rest, inv[air, :2], self.around(tx, ty, NEAR, aerial=True, home=False)]), rest)
        else: out = merge(inv, pts, setting_at, self.around(tx, ty))
        if self.pools is not None: self.pool(out, len(inv), tx, ty)
        return out

    def pool(self, out, start, tx, ty):
        """Give each of the bake's own trees (out's rows from start) that stands in a pool's cell a taxon from it, by weight, with
        a hash of where it stands in the bake's frame in sixteenths of a metre; its basis estimated and its source the pool's.
        One whose entry names a banded stratum takes a height in the band by a second hash of the same place (HEIGHT_SALT),
        evenly between its lowest and highest, and keeps the bake's height where that is lower."""
        if len(out) <= start: return
        s = self.tile_size; X = out[start:, 0] + tx * s; Y = out[start:, 1] + ty * s
        p = self.pools.at(X, Y); has = np.flatnonzero(p > 0)
        if not len(has): return
        Xs, Ys = np.round(X[has] * 16), np.round(Y[has] * 16); u, p = unit(Xs, Ys), p[has]; v = None
        for n in np.unique(p):
            m = p == n; cum = self.pool_cum[n]
            if cum is None: continue
            rows = has[m] + start; j = np.minimum(np.searchsorted(cum, u[m], side='right'), len(cum) - 1)
            out[rows, 3] = self.pool_tax[n][j]; out[rows, 4] += self.pool_q[n]
            if self.pool_band[n] is None: continue
            lo, hi = self.pool_band[n][j, 0], self.pool_band[n][j, 1]; b = np.isfinite(lo)
            if not b.any(): continue
            if v is None: v = unit(Xs, Ys, HEIGHT_SALT)
            out[rows[b], 2] = np.minimum(out[rows[b], 2], lo[b] + v[m][b] * (hi[b] - lo[b]))

    def json(self):
        def src(s):
            o = {k: s.get(k) for k in ('id', 'name', 'asof', 'licence')}
            if s['kind'] != 'inventory': o['kind'] = s['kind']
            if s.get('community'): o['community'] = s['community']
            return o
        return dict(sources=[None] + [src(s) for s in self.sources], taxa=[None] + self.taxa)

def replace(x, y, h, crown, air, inv, who=False):
    """Which trees found from the air (indices `air` into x, y, h, crown) an inventory's trees (indices `inv`) replace, as two
    index arrays. First every one within REPLACE m of an inventory's tree, however many. Then, among the rest, one whose
    crown could be a tree's own, found off its trunk: the trunk stands inside the crown's radius (half its width, UNDER m at
    most) and the crown's height is between HEIGHTS times the tree's. There a crown goes for at most one tree and a tree takes
    at most one crown, the nearest pairs first, and a tree that took one within REPLACE takes no other. So a plane's crown
    found 4 m off its trunk goes, and a tall garden tree's crown over a council's sapling stays. With `who`, a third array
    gives the tree (an index into x) that took each crown of the second rule."""
    from scipy.spatial import cKDTree
    kd = cKDTree(np.column_stack([x[inv], y[inv]])); pa = np.column_stack([x[air], y[air]])
    d, j = kd.query(pa, k=1, distance_upper_bound=REPLACE)
    near = np.isfinite(d); gone = air[near]
    used = np.zeros(len(inv), bool); used[j[near]] = True
    rest = np.flatnonzero(~near); r = np.minimum(np.nan_to_num(crown[air[rest]] / 2, nan=0.0), UNDER)
    keep = r > REPLACE; rest, r = rest[keep], r[keep]   # within REPLACE every crown has gone already
    if len(rest):   # only crowns with some inventory's tree inside their radius need the trees listed
        keep = kd.query(pa[rest], k=1, distance_upper_bound=UNDER)[0] <= r; rest, r = rest[keep], r[keep]
    none = (gone, np.zeros(0, 'i8')) + ((np.zeros(0, 'i8'),) if who else ())
    if not len(rest): return none
    hits = kd.query_ball_point(pa[rest], r)
    m = np.fromiter((len(v) for v in hits), 'i8', len(rest))
    if not m.sum(): return none
    ci = np.repeat(rest, m); ti = np.fromiter((t for v in hits for t in v), 'i8', int(m.sum()))
    ha, ht = h[air[ci]], h[inv[ti]]
    fit = ~used[ti] & (ha >= HEIGHTS[0] * ht) & (ha <= HEIGHTS[1] * ht)
    ci, ti = ci[fit], ti[fit]
    dist = np.hypot(pa[ci, 0] - x[inv[ti]], pa[ci, 1] - y[inv[ti]])
    order = np.lexsort((ti, ci, dist))   # the nearest pairs first; ties by the crown's and the tree's order, so bakes agree
    took, out = set(), []
    for c, t in zip(ci[order].tolist(), ti[order].tolist()):
        if c in took or used[t]: continue
        took.add(c); used[t] = True; out.append((c, t))
    out = np.array(sorted(out), 'i8').reshape(-1, 2)
    return (gone, air[out[:, 0]]) + ((inv[out[:, 1]],) if who else ())

def merge(inv, pts, setting_at=None, around=None, reach=None):
    """The trees of one tile: the city's (inv, from Hook.tile) and the bake's own (pts: x, y, h, setting), as columns x, y,
    h, k, q, c. Every one of the city's is kept. One of the bake's own is dropped within NEAR metres of one of the city's
    (around, from Hook.around; else inv's), and, where it stands in a park or the bush, within REACH of one of the city's
    (reach, else around) that stands in a park or the bush by setting_at (which must answer for those trees too); the rest
    fill what is left under the cap, in their order. Without setting_at no tree of the city's is known to stand in a park,
    and NEAR alone holds."""
    pts = np.asarray(pts, 'f8').reshape(-1, 4)
    near = inv[:, :2] if around is None else np.asarray(around, 'f8').reshape(-1, 2)
    far = near if reach is None else np.asarray(reach, 'f8').reshape(-1, 2)
    if (len(near) or len(far)) and len(pts):
        from scipy.spatial import cKDTree
        drop = np.isfinite(cKDTree(near).query(pts[:, :2], k=1, distance_upper_bound=NEAR)[0]) if len(near) else np.zeros(len(pts), bool)
        wide = np.isin(pts[:, 3], (BUSH, PARK)) & ~drop
        if setting_at and wide.any() and len(far):
            park = far[np.isin(np.asarray(setting_at(far[:, 0], far[:, 1])), (BUSH, PARK))]
            if len(park): drop[wide] = np.isfinite(cKDTree(park).query(pts[wide, :2], k=1, distance_upper_bound=REACH)[0])
        pts = pts[~drop]
    pts = pts[:max(0, CAP - len(inv))]
    out = np.zeros((len(inv) + len(pts), 6))
    if len(inv):
        st = np.asarray(setting_at(inv[:, 0], inv[:, 1]), 'f8') if setting_at else np.zeros(len(inv))
        out[:len(inv)] = np.column_stack([inv[:, 0], inv[:, 1], inv[:, 2], inv[:, 4], inv[:, 5] + st * 16384, inv[:, 3]])
    if len(pts): out[len(inv):, :3] = pts[:, :3]; out[len(inv):, 4] = pts[:, 3] * 16384
    return out

def setting_raster(ci, area_order):
    """Where a tree stands, cell by cell, from the bake's raster of land-use classes (0 none, else area_order's index + 1)."""
    lut = np.array([STREET] + [SETTING.get(c, STREET) for c in area_order], 'u1')
    return lut[ci]

def sections(tr, rows):
    """The new sections for a tile whose `t` section is tr, from merge's columns, in the order tr was permuted into."""
    k = np.clip(rows[:, 3], 0, 65535).astype('<u2'); q = np.clip(rows[:, 4], 0, 65535).astype('<u2'); c = np.clip(rows[:, 5], 0, 255).astype('u1')
    return {'k': k if k.any() else None, 'q': q if q.any() else None, 'c': c if c.any() else None}
