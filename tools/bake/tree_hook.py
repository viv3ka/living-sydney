"""The trees a city's rules hand the bake, and what each tree in a `t` tile carries besides its place and height.

A city's rules (tools/bake/cities/<id>.py) may give TREE_SOURCES and TREES, as tools/bake/cities/__init__.py describes. This
module reads them, names each tree's taxon, resolves the taxon to a row of the trait table (shared/nature/trees.json), and
merges the city's trees with the ones the bake places itself. Every tree a city gives is kept, however many a tile holds.
A tree of the bake's own is dropped within NEAR metres of one of the city's; where it stands in a park or the bush, also
within REACH of one of the city's that stands in a park or the bush too. A council lists every tree in the parks it
surveys, so a park it has surveyed holds only its trees, while one it has not keeps the bake's, even behind a fence lined
with the council's street trees; a council lists its streets but not the gardens behind them, so there the bake's stay
beside its own. The bake's own then fill what is left of the tile's CAP. BAKE_TREES=<module in tools/bake> takes the hook
from that module instead of the city's, to prove the bake with a fixture (trees_fixture.py) before a city has its own.

Beside the four int16 of section `t` (east, ground, south, height x 10), a tree tile may carry, index for index:
  k  u2  the tree's taxon: an index into trees.json's `taxa`; 0 for none
  q  u2  bits 0-9 its source (an index into trees.json's `sources`; 0 for none; up to 1,023), bits 10-11 how its height is
         known (0 its source measured it, or gave a class whose middle it takes; 1 another survey measured it, an aerial
         LiDAR point; 2 estimated, by an equation, a fit or a median), bits 12-13 its basis (0 representative, 1 estimated,
         2 observed), bits 14-15 where it stands, for the city's default mix (0 not recorded, 1 bush, 2 park, 3 street or
         garden). Bits 10-11 were the top of the source's until 5 December 2026, when no city had more than two sources, so
         every q written before reads as heights of the source's own.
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
BASIS = {'representative': 0, 'estimated': 1, 'observed': 2}
SOURCES = 1023   # room in q's bits 0-9, after the 0 that means none
# where a tree stands, by the land use under it (bake.py's area classes); anything else, or none, is a street or garden
BUSH, PARK, STREET = 1, 2, 3
SETTING = {**{c: BUSH for c in ('wood', 'reserve', 'scrub', 'wetland')}, **{c: PARK for c in ('park', 'grass', 'cemetery', 'golf', 'campus', 'pitch', 'playground')}}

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

class Hook:
    """A city's trees, bucketed by tile, with their taxa and sources numbered as trees.json numbers them."""
    def __init__(self, mod, geo, bounds, fwd, tile=1000, keys=None):
        self.sources = [dict(s) for s in getattr(mod, 'TREE_SOURCES', None) or []]
        fn = getattr(mod, 'TREES', None)
        self.on = callable(fn)
        self.taxa, self.by = [], {}
        if not self.on: return
        if len(self.sources) > SOURCES: raise ValueError(f'TREE_SOURCES: {len(self.sources)} sources; a tile has room for {SOURCES:,}')
        d = fn(geo, tuple(bounds))
        cols = ('lon', 'lat', 'h', 'crown', 'name', 'common', 'basis', 'src')
        miss = [c for c in cols if c not in d]
        if miss: raise ValueError(f'TREES returned no {", ".join(miss)}')
        n = len(d['lon'])
        if any(len(d[c]) != n for c in cols): raise ValueError('TREES: ' + ', '.join(f'{c} {len(d[c])}' for c in cols) + ': the arrays must be of one length')
        lon, lat = np.asarray(d['lon'], 'f8'), np.asarray(d['lat'], 'f8')
        h, crown = np.asarray(d['h'], 'f8'), np.asarray(d['crown'], 'f8')
        if n and not np.isfinite(h).all(): raise ValueError(f'TREES: {int((~np.isfinite(h)).sum())} trees have no height (h must always be a number)')
        basis = np.array([BASIS[b] if isinstance(b, str) else int(b) for b in d['basis']], 'i4').reshape(-1)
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
        keys = trait_keys() if keys is None else keys
        # taxa, numbered from 1 in order of first appearance; a tree with no name has none
        idx, common, taxon = {}, {}, np.zeros(n, 'i4')
        for i, (nm, cm) in enumerate(zip(d['name'], d['common'])):
            nm = (nm or '').strip() if isinstance(nm, str) else ''
            if not nm: continue
            j = idx.get(nm)
            if j is None: j = idx[nm] = len(idx) + 1; common[nm] = ''
            if not common[nm] and isinstance(cm, str) and cm.strip(): common[nm] = cm.strip()
            taxon[i] = j
        if len(idx) > 65535: raise ValueError(f'TREES: {len(idx)} taxa; a tile has room for 65,535')
        self.taxa = [dict(n=nm, c=common[nm] or None, k=resolve(nm, keys)) for nm in idx]
        x, y = fwd(lon, lat); x, y = np.asarray(x, 'f8'), np.asarray(y, 'f8')
        S, W, N, E = bounds; X0, Y0 = fwd(W, S); X1, Y1 = fwd(E, N)
        ok = np.isfinite(x) & np.isfinite(y) & (x >= float(X0)) & (x < float(X1)) & (y >= float(Y0)) & (y < float(Y1))
        q = (src + 1) | (hsrc << 10) | (basis << 12)   # sources are numbered from 1 in trees.json, after the null that means none
        cw = np.where(np.isfinite(crown) & (crown > 0), np.clip(np.round(crown * 2), 1, 255), 0)
        self.all = np.column_stack([x, y, np.clip(h, 0.5, 120), cw, taxon, q])[ok]
        key = np.floor(self.all[:, 0] / tile).astype('i8') * 100003 + np.floor(self.all[:, 1] / tile).astype('i8')
        order = np.argsort(key, kind='stable'); key = key[order]
        cut = np.flatnonzero(np.diff(key)) + 1
        for part in np.split(order, cut) if len(order) else []:
            i = part[0]; self.by[(int(math.floor(self.all[i, 0] / tile)), int(math.floor(self.all[i, 1] / tile)))] = part
        self.tile_size = tile

    def tile(self, tx, ty):
        """This tile's trees from the city, every one: columns x, y (metres from the tile's south-west corner), h, crown (half
        metres), taxon, q (source, height and basis; setting not yet set)."""
        p = self.by.get((tx, ty))
        if p is None: return np.zeros((0, 6))
        a = self.all[p].copy(); a[:, 0] -= tx * self.tile_size; a[:, 1] -= ty * self.tile_size
        return a

    def around(self, tx, ty, reach=REACH):
        """Where the city's trees stand in this tile and within reach of it, in the tile's metres: the bake's own near a
        tile's edge are measured against the city's trees across it too."""
        if not self.by: return np.zeros((0, 2))
        parts = [self.by[k] for k in ((tx + i, ty + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if k in self.by]
        if not parts: return np.zeros((0, 2))
        s = self.tile_size; xy = self.all[np.concatenate(parts), :2] - [tx * s, ty * s]
        return xy[(xy[:, 0] > -reach) & (xy[:, 0] < s + reach) & (xy[:, 1] > -reach) & (xy[:, 1] < s + reach)]

    def json(self):
        return dict(sources=[None] + [{k: s.get(k) for k in ('id', 'name', 'asof', 'licence')} for s in self.sources], taxa=[None] + self.taxa)

def merge(inv, pts, setting_at=None, around=None):
    """The trees of one tile: the city's (inv, from Hook.tile) and the bake's own (pts: x, y, h, setting), as columns x, y,
    h, k, q, c. Every one of the city's is kept. One of the bake's own is dropped within NEAR metres of one of the city's
    (around, from Hook.around; else inv's), and, where it stands in a park or the bush, within REACH of one of the city's
    that stands in a park or the bush by setting_at (which must answer for around's trees too); the rest fill what is left
    under the cap, in their order. Without setting_at no tree of the city's is known to stand in a park, and NEAR alone holds."""
    pts = np.asarray(pts, 'f8').reshape(-1, 4)
    near = inv[:, :2] if around is None else np.asarray(around, 'f8').reshape(-1, 2)
    if len(near) and len(pts):
        from scipy.spatial import cKDTree
        drop = np.isfinite(cKDTree(near).query(pts[:, :2], k=1, distance_upper_bound=NEAR)[0])
        wide = np.isin(pts[:, 3], (BUSH, PARK)) & ~drop
        if setting_at and wide.any():
            park = near[np.isin(np.asarray(setting_at(near[:, 0], near[:, 1])), (BUSH, PARK))]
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
