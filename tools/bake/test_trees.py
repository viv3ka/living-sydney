"""Tests of the tree hook and the tree tile's new sections (tree_hook.py), on the fixtures: a council's trees (trees_fixture.py),
a survey from the air (trees_fixture_aerial.py) and pools of estimated species (trees_fixture_pools.py).

  .geo/venv/bin/python tools/bake/test_trees.py           check
  .geo/venv/bin/python tools/bake/test_trees.py --write   also rewrite tests/fixtures/trees/ and tests/fixtures/trees-hooks/,
                                                          which tests/trees.test.ts reads

The fixture tiles are written by the bake's own codec (codec.py), so the page's decoder (web/src/engine/codec.ts) is tested on
what the bake makes; expected.json holds the values it must decode to.
"""
import sys, os, json, gzip, struct, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('CITY', 'melbourne')
import tree_hook, trees_fixture, trees_fixture_aerial as AER, trees_fixture_pools as POOL, codec
from geo import fwd, inv as back

OUT = os.path.join(HERE, '..', '..', 'tests', 'fixtures', 'trees')
OUT_HOOKS = os.path.join(HERE, '..', '..', 'tests', 'fixtures', 'trees-hooks')
BOX = (-37.86, 144.88, -37.79, 144.99)

def decode(path):
    """Python's reading of an LBT2 tile, the inverse of codec.enc, written apart from codec.ts so each side checks the other."""
    b = gzip.open(path).read(); assert b[:4] == b'LBT2'; n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); o = 8 + n; s = {}
    for k, (off, cnt, t, w) in h.pop('s').items():
        rows = cnt // w; p = o + off
        if t == 'i2':
            cols = []
            for j in range(w):
                lo = np.frombuffer(b, 'u1', rows, p + j * 2 * rows).astype('u4'); hi = np.frombuffer(b, 'u1', rows, p + j * 2 * rows + rows).astype('u4'); z = lo | (hi << 8)
                cols.append(np.cumsum(((z >> 1).astype('i8') ^ -(z & 1).astype('i8'))).astype('i2'))
            s[k] = np.column_stack(cols) if w > 1 else cols[0]
        elif t == 'u1': s[k] = np.cumsum(np.frombuffer(b, 'u1', cnt, p).reshape(w, rows).astype('i8'), axis=1).astype('u1').T.reshape(-1) if w == 1 else np.cumsum(np.frombuffer(b, 'u1', cnt, p).reshape(w, rows).astype('i8'), axis=1).astype('u1').T
        elif t == 'u2':
            lo = np.frombuffer(b, 'u1', cnt, p).astype('u4'); hi = np.frombuffer(b, 'u1', cnt, p + cnt).astype('u4'); z = lo | (hi << 8)
            s[k] = (np.cumsum(((z >> 1).astype('i8') ^ -(z & 1).astype('i8'))) & 65535).astype('u2')
    return s

def main(write):
    assert {'eucalyptus', 'platanus-x-hispanica', 'jacaranda-mimosifolia'} <= tree_hook.trait_keys()   # the table reads
    # the placeholder table's keys, so that what follows, and the fixture's trees.json, stand whatever the table comes to hold:
    # the fixture is a city baked against a smaller table than the page's
    keys = {'eucalyptus', 'ficus', 'melaleuca', 'platanus-x-hispanica', 'jacaranda-mimosifolia'}
    # names to keys, and keys to rows
    assert tree_hook.trait_key('Platanus × hispanica') == 'platanus-x-hispanica' and tree_hook.trait_key('  Eucalyptus  sp. ') == 'eucalyptus-sp'
    assert tree_hook.resolve('Platanus × hispanica', keys) == 'platanus-x-hispanica'
    assert tree_hook.resolve('Eucalyptus camaldulensis', keys) == 'eucalyptus' and tree_hook.resolve('Eucalyptus sp.', keys) == 'eucalyptus'
    assert tree_hook.resolve('Ulmus procera', keys) is None and tree_hook.resolve('', keys) is None

    hook = tree_hook.Hook(trees_fixture, '/nowhere', BOX, fwd, 1000, keys)
    J = hook.json(); taxa = {t['n']: (i + 1, t) for i, t in enumerate(J['taxa'][1:])}
    assert J['sources'][0] is None and J['sources'][1]['id'] == 'fixture-inventory' and J['taxa'][0] is None
    assert taxa['Platanus × hispanica'][1] == {'n': 'Platanus × hispanica', 'c': 'London plane', 'k': 'platanus-x-hispanica'}
    assert taxa['Eucalyptus camaldulensis'][1]['k'] == 'eucalyptus' and taxa['Ulmus procera'][1]['k'] is None
    assert '' not in taxa and len(hook.all) == 152, len(hook.all)
    q = hook.all[:, 5].astype(int); assert set(q & 1023) == {1, 2} and set(q >> 12) == {1, 2}   # sources from 1; observed and estimated
    assert set((q >> 10) & 3) == {0, 1, 2}   # heights the council's, from the air, estimated
    gum = hook.all[:, 4] == taxa['Eucalyptus camaldulensis'][0]; assert np.all((q[gum] >> 10) & 3 == 1)
    # hsrc left out: every height the source's own; a wrong one refused
    class Mod: TREE_SOURCES = trees_fixture.TREE_SOURCES
    d = trees_fixture.TREES(None, BOX); d.pop('hsrc'); Mod.TREES = staticmethod(lambda g, b: d)
    assert np.all((tree_hook.Hook(Mod, '/nowhere', BOX, fwd, 1000, keys).all[:, 5].astype(int) >> 10) & 3 == 0)
    for bad in ([3] * len(d['lon']), [0.5] * len(d['lon']), [0] * (len(d['lon']) - 1)):
        Mod.TREES = staticmethod(lambda g, b, bad=bad: {**d, 'hsrc': bad})
        try: tree_hook.Hook(Mod, '/nowhere', BOX, fwd, 1000, keys); raise AssertionError(f'hsrc {bad[:1]} taken')
        except ValueError: pass
    assert set(np.unique(hook.all[:, 3])) == {0, 22, 28, 30, 32, 44}   # crowns in half metres; NaN is 0

    # one tile: the city's trees first; the bake's own (here in streets) within 4 m of one dropped; the cap filled after the city's
    key = max(hook.by, key=lambda k: len(hook.by[k])); inv = hook.tile(*key)
    near = np.column_stack([inv[:5, 0] + 1.5, inv[:5, 1], np.full(5, 9.0), np.full(5, 2.0)])
    far = np.column_stack([np.linspace(10, 990, 30), np.full(30, 7.0), np.full(30, 11.0), np.full(30, 3.0)])
    far = far[np.min(np.hypot(far[:, :1] - inv[:, 0], far[:, 1:2] - inv[:, 1]), axis=1) > tree_hook.NEAR]
    m = tree_hook.merge(inv, np.concatenate([near, far]), lambda x, y: np.full(len(x), 2))
    assert len(m) == len(inv) + len(far), (len(m), len(inv), len(far))
    assert np.array_equal(m[:len(inv), 3], inv[:, 4]) and np.all(m[len(inv):, 3] == 0)
    assert np.all((m[:len(inv), 4].astype(int) >> 14) == 2) and np.all((m[len(inv):, 4].astype(int) >> 14) == 3)
    big = np.column_stack([np.random.default_rng(1).uniform(0, 1000, (9000, 2)), np.full(9000, 8.0), np.ones(9000)])
    capped = tree_hook.merge(inv, big); assert len(capped) == tree_hook.CAP and np.array_equal(capped[:len(inv), :2], inv[:, :2])
    # without the hook a tile's trees are the bake's own, first CAP of them, unchanged
    alone = tree_hook.merge(np.zeros((0, 6)), big); assert np.array_equal(alone[:, :3], big[:tree_hook.CAP, :3]) and np.all(alone[:, 3] == 0)
    none = tree_hook.Hook(object(), '/nowhere', BOX, fwd); assert not none.on and len(none.tile(0, 0)) == 0 and len(none.around(0, 0)) == 0

    # the bake's own go within NEAR of a city's tree; in a park or the bush, within REACH of a city's tree in a park or the bush.
    # A council's street tree (by a park's fence) clears only NEAR, and so does any tree whose setting is not known
    one = np.array([[500., 500., 10., 0., 0., 1 | 2 << 12]])
    kept = lambda dist, st, cs: len(tree_hook.merge(one, [[500 + dist, 500, 8, st]], (lambda x, y: np.full(len(x), cs)) if cs is not None else None)) == 2
    for cs in (tree_hook.BUSH, tree_hook.PARK):
        for st in (tree_hook.BUSH, tree_hook.PARK): assert not kept(tree_hook.NEAR + 1, st, cs) and not kept(tree_hook.REACH - .5, st, cs) and kept(tree_hook.REACH + .5, st, cs)
        for st in (tree_hook.STREET, 0): assert not kept(tree_hook.NEAR - .5, st, cs) and kept(tree_hook.NEAR + .5, st, cs) and kept(tree_hook.REACH - .5, st, cs)
    for cs in (tree_hook.STREET, 0, None):
        for st in (tree_hook.BUSH, tree_hook.PARK, tree_hook.STREET): assert not kept(tree_hook.NEAR - .5, st, cs) and kept(tree_hook.NEAR + .5, st, cs)
    # every one of the city's trees is kept, however many: 9,400 in one tile, as around Royal Park; the bake's own fill only
    # what is left under the cap, and none are left beside so many
    class Dense: TREE_SOURCES = trees_fixture.TREE_SOURCES
    rng = np.random.default_rng(3); xy = rng.uniform(1, 999, (9400, 2)) + [1000, -4000]; lon, lat = back(xy[:, 0], xy[:, 1]); n = len(xy)
    Dense.TREES = staticmethod(lambda g, b: dict(lon=lon, lat=lat, h=np.full(n, 9.0), crown=np.full(n, np.nan), name=[''] * n, common=[''] * n, basis=[2] * n, src=[0] * n))
    dense = tree_hook.Hook(Dense, '/nowhere', BOX, fwd, 1000, keys); assert set(dense.by) == {(1, -4)} and len(dense.tile(1, -4)) == 9400
    street = np.column_stack([rng.uniform(0, 1000, (500, 2)), np.full(500, 8.0), np.full(500, 3.0)])
    m = tree_hook.merge(dense.tile(1, -4), street, None, dense.around(1, -4)); assert len(m) == 9400 and np.all(m[:, 4].astype(int) & 1023 == 1)
    few = dense.tile(1, -4)[:5000]; m = tree_hook.merge(few, street[:400], None, few[:, :2])
    assert len(m) == tree_hook.CAP and np.array_equal(m[:5000, :2], few[:, :2]) and np.all(m[5000:, 4] == 3 * 16384)
    # across a tile's edge: the city's park tree 6 m beyond the tile's east edge drops a park tree 9 m away inside it, and
    # Hook.around gives it in this tile's metres; one 40 m beyond does not reach
    class Edge: TREE_SOURCES = trees_fixture.TREE_SOURCES
    ex = np.array([2006., 2040.]); ey = np.array([-3500., -3500.]); elon, elat = back(ex, ey)
    Edge.TREES = staticmethod(lambda g, b: dict(lon=elon, lat=elat, h=[9.0, 9.0], crown=[np.nan] * 2, name=['', ''], common=['', ''], basis=[2, 2], src=[0, 0]))
    edge = tree_hook.Hook(Edge, '/nowhere', BOX, fwd, 1000, keys); ar = edge.around(1, -4)
    assert len(edge.tile(1, -4)) == 0 and len(ar) == 1 and np.allclose(ar[0], [1006, 500], atol=1e-6), ar
    parks = lambda x, y: np.full(len(x), tree_hook.PARK)
    assert len(tree_hook.merge(edge.tile(1, -4), [[997, 500, 8, tree_hook.PARK]], parks, ar)) == 0
    assert len(tree_hook.merge(edge.tile(1, -4), [[997, 500, 8, tree_hook.PARK]], parks)) == 1   # without around, the tile alone

    # the fixture tile: through the bake's sections and codec, then read back
    # every fixture tree (each tile's own corner taken as this one's) and a few of the bake's own: every taxon, source and basis
    rows = tree_hook.merge(np.concatenate([hook.tile(*k) for k in sorted(hook.by)]), far[:12], lambda x, y: np.full(len(x), 2))
    rows = rows[np.random.default_rng(7).permutation(len(rows))]; tr = np.zeros((len(rows), 4), 'i2'); tr[:, 0] = np.round((rows[:, 0] - 500) * 16); tr[:, 1] = 37; tr[:, 2] = np.round(-(rows[:, 1] - 500) * 16); tr[:, 3] = np.round(rows[:, 2] * 10)
    sec = tree_hook.sections(tr, rows); la = np.array([[16, 40, -16, 0]], 'i2')
    with tempfile.TemporaryDirectory() as d:
        codec.write(d + '/t', {}, {'t': tr, 'l': la, **sec}); s = decode(d + '/t.gz'); blob = open(d + '/t.gz', 'rb').read()
    assert np.array_equal(s['t'], tr) and np.array_equal(s['l'], la) and all(np.array_equal(s[k], sec[k]) for k in ('k', 'q', 'c'))
    exp = dict(t=tr.reshape(-1).tolist(), l=la.reshape(-1).tolist(), k=sec['k'].tolist(), q=sec['q'].tolist(), c=sec['c'].tolist())
    if write:
        os.makedirs(OUT, exist_ok=True); open(OUT + '/t.bin.gz', 'wb').write(blob)
        json.dump(exp, open(OUT + '/expected.json', 'w'), separators=(',', ':')); json.dump(J, open(OUT + '/trees.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    s = decode(OUT + '/t.bin.gz')   # the committed tile, which the page's test decodes too
    assert json.load(open(OUT + '/expected.json')) == {k: s[k].reshape(-1).tolist() for k in exp}
    assert json.load(open(OUT + '/trees.json', encoding='utf-8')) == J
    print('trees: ok,', len(hook.all), 'fixture trees,', len(J['taxa']) - 1, 'taxa,', len(rows), 'in the fixture tile')
    hooks(write, keys)

def refused(fn, *a):
    try: fn(*a)
    except ValueError as e: return str(e)
    raise AssertionError('taken')

def module(**k):
    m = type('Mod', (), {}); [setattr(m, n, staticmethod(v) if callable(v) else v) for n, v in k.items()]; return m

def trees(xy, src, h=9.0, name=''):
    """A TREES dict of trees at xy, the bake's metres, all from source src."""
    xy = np.asarray(xy, 'f8').reshape(-1, 2); lon, lat = back(xy[:, 0], xy[:, 1]); n = len(xy)
    return dict(lon=lon, lat=lat, h=np.full(n, h), crown=np.full(n, np.nan), name=[name] * n, common=[''] * n, basis=[2] * n, src=[src] * n)

def tile_of(hook, lon, lat):
    x, y = fwd(lon, lat); return int(np.floor(x / 1000)), int(np.floor(y / 1000))

def hooks(write, keys):
    """The two hooks of 5 December 2026: a survey from the air (TREE_SOURCES kind "aerial", TREE_COVER) and pools of
    estimated species (kind "map", TREE_POOLS); and that a city with neither bakes as it did."""
    parks = lambda x, y: np.full(len(x), tree_hook.PARK)
    # ---- a city with neither: the hook's merge is the merge as it was, tile by tile
    inv = tree_hook.Hook(trees_fixture, '/nowhere', BOX, fwd, 1000, keys); rng = np.random.default_rng(5)
    for k in sorted(inv.by):
        own = np.column_stack([rng.uniform(0, 1000, (800, 2)), rng.uniform(4, 15, 800), rng.integers(0, 4, 800)])
        assert np.array_equal(inv.merge(*k, own, parks), tree_hook.merge(inv.tile(*k), own, parks, inv.around(*k)))
        assert np.array_equal(inv.merge(*k, own, parks, lambda x, y: np.ones(len(x), bool)), tree_hook.merge(inv.tile(*k), own, parks, inv.around(*k)))   # the mask touches no inventory's tree
    assert inv.json() == tree_hook.Hook(trees_fixture, '/nowhere', BOX, fwd, 1000, keys).json() and all('kind' not in s for s in inv.json()['sources'][1:])

    # ---- a survey from the air
    air = tree_hook.Hook(AER, '/nowhere', BOX, fwd, 1000, keys); d = AER.TREES(None, BOX); J = air.json()
    assert J['sources'][2] == {'id': 'fixture-aerial', 'name': 'fixture aerial survey', 'asof': '2018', 'licence': 'test fixture, not data', 'kind': 'aerial'} and 'kind' not in J['sources'][1]
    assert J['taxa'][1:] == [{'n': 'Platanus × hispanica', 'c': 'London plane', 'k': 'platanus-x-hispanica'}, {'n': 'Ulmus procera', 'c': 'English elm', 'k': None}, {'n': 'Lophostemon confertus', 'c': 'brush box', 'k': None}]
    # each plane replaces the crown found 1.5 m from it; the ten found 5 m away stay; each elm replaces its crown found 4.5 m
    # off, under which it stands; each young brush box leaves the tall garden crown over it; every council tree stays
    q = air.all[:, 5].astype(int); a = (q & 1023) == 2
    assert air.replaced == 46 and air.replaced_under == 20 and air.n_aerial == int(a.sum()) == sum(s == 1 for s in d['src']) - 66 and int((~a).sum()) == 81
    lat = lambda la: (np.abs(air.all[:, 1] - fwd(144.95, la)[1]) < 0.5) & a
    assert not lat(-37.8250 + 4.5 / 111000).any() and lat(-37.8300 - 5 / 111000).sum() == 15
    assert np.all(air.all[a, 4] == 0) and np.all(q[a] >> 12 == 2) and np.all((q[a] >> 10) & 3 == 0)   # no taxon; observed; its own height
    ax, ay = fwd(np.asarray(d['lon'], 'f8'), np.asarray(d['lat'], 'f8')); inv_xy = np.column_stack([ax, ay])[np.asarray(d['src']) == 0]
    near = np.min(np.hypot(air.all[a, :1] - inv_xy[:, 0], air.all[a, 1:2] - inv_xy[:, 1]), axis=1); assert near.min() >= tree_hook.REPLACE, near.min()
    # replacement across a tile's edge: an inventory's tree 1 m west of a tile's edge replaces a crown 1 m east of it
    edge = module(TREE_SOURCES=AER.TREE_SOURCES, TREES=lambda g, b: {k: np.concatenate([np.asarray(u[k], object if k in ('name', 'common') else 'f8') for u in (trees([[1999, -3500]], 0), trees([[2001, -3500]], 1))]) for k in trees([[0, 0]], 0)})
    e = tree_hook.Hook(edge, '/nowhere', BOX, fwd, 1000, keys); assert e.replaced == 1 and len(e.tile(2, -4)) == 0 and len(e.tile(1, -4)) == 1
    # the rule for a crown found off its trunk, case by case (x, y in metres; h; crown across): a tree (index 0..) and crowns
    def gone(trees, crowns):
        t, c = np.array(trees, 'f8'), np.array(crowns, 'f8'); A = np.vstack([t, c]); n = len(t)
        g, u = tree_hook.replace(A[:, 0], A[:, 1], A[:, 2], A[:, 3], np.arange(n, len(A)), np.arange(n))
        return sorted((g - n).tolist()), sorted((u - n).tolist())
    assert gone([[0, 0, 20, 15]], [[2, 0, 19, 14], [4, 0, 19, 14]]) == ([0], [])             # a tree that took one within 3 m takes no other
    assert gone([[0, 0, 20, 15]], [[4, 0, 19, 14], [5, 0, 19, 14]]) == ([], [0])             # one crown a tree, the nearest
    assert gone([[0, 0, 20, 15], [1, 0, 20, 15]], [[5, 0, 19, 14]]) == ([], [0])             # one tree a crown
    assert gone([[0, 0, 20, 15], [10, 0, 20, 15]], [[4, 0, 19, 14], [6, 0, 19, 14]]) == ([], [0, 1])   # each its nearest that fits
    A = np.array([[0, 0, 20, 15], [10, 0, 20, 15], [4, 0, 19, 14], [6, 0, 19, 14]], 'f8'); _, u_, w_ = tree_hook.replace(*A.T, np.array([2, 3]), np.array([0, 1]), who=True)
    assert u_.tolist() == [2, 3] and w_.tolist() == [0, 1]   # and says which tree took which
    assert gone([[0, 0, 10, 8]], [[4, 0, 4.9, 10], [0, 4, 5.1, 10], [-4, 0, 15.1, 10], [0, -4, 15, 10]]) == ([], [1])   # half to one and a half
    assert gone([[0, 0, 10, 8]], [[0, 4, 5.1, 10], [0, -4, 15, 10]]) == ([], [0])            # (one of the two that fit)
    assert gone([[0, 0, 20, 15]], [[5, 0, 19, 9]]) == ([], []) and gone([[0, 0, 20, 15]], [[5, 0, 19, 10]]) == ([], [0])   # inside the radius
    assert gone([[0, 0, 20, 15]], [[8.5, 0, 19, 30]]) == ([], []) and gone([[0, 0, 20, 15]], [[7.5, 0, 19, 30]]) == ([], [0])   # to 8 m at most
    assert gone([[0, 0, 3, 2]], [[5, 0, 12, 14]]) == ([], []) and gone([[0, 0, 20, 15]], [[5, 0, 19, np.nan]]) == ([], [])   # a sapling; no crown
    # in a tile: the mask the bake's own were placed under drops crowns, never an inventory's tree; the bake's own go within NEAR
    # of a crown kept, but not within REACH of one in a park, which holds only for an inventory's trees
    k = tile_of(air, 144.9575, -37.8367); t = air.tile(*k); ta = (t[:, 5].astype(int) & 1023) == 2
    stripes = lambda x, y: (np.asarray(x) % 40) < 8   # a road every 40 m, 8 m wide
    m = air.merge(*k, np.zeros((0, 4)), parks, stripes); hit = stripes(t[:, 0], t[:, 1])
    assert ta.all() and hit.any() and (~hit).any() and len(m) == int((~hit).sum()) and not stripes(m[:, 0], m[:, 1]).any()
    k = tile_of(air, 144.9710, -37.8260); t = air.tile(*k); ta = (t[:, 5].astype(int) & 1023) == 2; hit = stripes(t[:, 0], t[:, 1])
    m = air.merge(*k, np.zeros((0, 4)), parks, stripes); assert (hit & ~ta).any() and len(m) == len(t) - int((hit & ta).sum())   # planes under it stay
    one = module(TREE_SOURCES=AER.TREE_SOURCES, TREES=lambda g, b: {k: np.concatenate([np.asarray(u[k], object if k in ('name', 'common') else 'f8') for u in (trees([[1500, -3500]], 1), trees([[1200, -3800]], 0))]) for k in trees([[0, 0]], 0)})
    o = tree_hook.Hook(one, '/nowhere', BOX, fwd, 1000, keys)
    own = np.array([[503.5, 500, 8, 2], [510, 500, 8, 2], [210, 200, 8, 2], [240, 200, 8, 2], [503.5, 500, 8, 3]])
    m = o.merge(1, -4, own, parks); left = {tuple(r) for r in np.round(m[2:, :2], 3)}
    assert len(m) == 4 and left == {(510.0, 500.0), (240.0, 200.0)}, m   # 3.5 m from the crown, and 10 m from the inventory's, go
    # every crown is kept past the cap, as an inventory's are, and the bake's own fill only what is left
    dense = module(TREE_SOURCES=AER.TREE_SOURCES, TREES=lambda g, b: trees(np.random.default_rng(8).uniform(1, 999, (6000, 2)) + [1000, -4000], 1))
    dn = tree_hook.Hook(dense, '/nowhere', BOX, fwd, 1000, keys); m = dn.merge(1, -4, np.column_stack([rng.uniform(0, 1000, (900, 2)), np.full(900, 8.0), np.full(900, 3.0)]), None)
    assert len(m) == 6000 and np.all(m[:, 4].astype(int) & 1023 == 2)
    # where the survey reaches the bake places none of its own: read against the grid in degrees, apart from Grid.at
    cv = AER.TREE_COVER(None, BOX); g = cv['grid']; rows, cols = g.shape
    for k in sorted({tile_of(air, lo, la) for lo in (144.94, 144.95, 144.98) for la in (-37.846, -37.83, -37.814)}):
        own = np.column_stack([rng.uniform(0, 1000, (3000, 2)), np.full(3000, 8.0), np.full(3000, 3.0)])
        m = air.merge(*k, own, None); lo, la = back(own[:, 0] + k[0] * 1000, own[:, 1] + k[1] * 1000)
        r = np.floor((cv['north'] - la) / (cv['north'] - cv['south']) * rows).astype(int); c = np.floor((lo - cv['west']) / (cv['east'] - cv['west']) * cols).astype(int)
        covered = g[np.clip(r, 0, rows - 1), np.clip(c, 0, cols - 1)] == 1
        kept = {tuple(p) for p in np.round(m[:, :2], 6)}; want = {tuple(p) for p in np.round(own[~covered, :2], 6)}
        assert want <= kept and not ({tuple(p) for p in np.round(own[covered, :2], 6)} & kept), k
    # a grid is read rows from the north, columns from the west: one cell of four covered, the north-west
    lo, la = back(np.array([1000., 2000.]), np.array([-4000., -3000.]))   # tile (1, -4)'s corners
    sq = module(TREE_SOURCES=AER.TREE_SOURCES, TREE_COVER=lambda g, b: dict(south=la[0], west=lo[0], north=la[1], east=lo[1], grid=[[1, 0], [0, 0]]))
    s4 = tree_hook.Hook(sq, '/nowhere', BOX, fwd, 1000, keys); assert not s4.on
    pts = np.array([[250, 750, 8, 3], [750, 750, 8, 3], [250, 250, 8, 3], [750, 250, 8, 3]]); assert np.array_equal(s4.merge(1, -4, pts, None)[:, :2], pts[1:, :2])
    # what is refused, by name
    bad = lambda **k: tree_hook.Hook(module(**{'TREE_SOURCES': AER.TREE_SOURCES, **k}), '/nowhere', BOX, fwd, 1000, keys)
    assert 'kind' in refused(lambda: tree_hook.Hook(module(TREE_SOURCES=[{'id': 'x', 'name': 'x', 'kind': 'satellite'}], TREES=lambda g, b: trees([[0, 0]], 0)), '/nowhere', BOX, fwd, 1000, keys))
    for grid, word in (([1, 0, 1], '2-D'), ([[0, 2]], '0 and 1'), ([[0.5, 1]], 'whole'), ([[-1, 0]], 'start at 0')):
        assert word in refused(lambda: bad(TREE_COVER=lambda g, b: dict(south=-37.9, west=144.8, north=-37.7, east=145.0, grid=grid))), word
    assert 'below north' in refused(lambda: bad(TREE_COVER=lambda g, b: dict(south=-37.7, west=144.8, north=-37.9, east=145.0, grid=[[1]])))

    # ---- pools of estimated species
    pl = tree_hook.Hook(POOL, '/nowhere', BOX, fwd, 1000, keys); J = pl.json()
    assert pl.on and len(pl.all) == 0 and pl.n_pools == 2 and pl.cover is None
    assert J['sources'][1] == {'id': 'fixture-vegetation-map', 'name': 'fixture vegetation map', 'asof': '2026', 'licence': 'test fixture, not data', 'kind': 'map', 'community': 'Fixture Sandstone Gully Forest'}
    assert [(t['n'], t['c'], t['k']) for t in J['taxa'][1:]] == [('Eucalyptus piperita', 'Sydney peppermint', 'eucalyptus'), ('Angophora costata', 'smooth-barked apple', None), ('Corymbia gummifera', 'red bloodwood', None), ('Eucalyptus punctata', 'grey gum', 'eucalyptus'), ('Eucalyptus haemastoma', 'scribbly gum', 'eucalyptus'), ('Banksia serrata', 'old man banksia', None)]
    P = POOL.TREE_POOLS(None, BOX); g = P['grid']; rows, cols = g.shape; want = {1: [1, 2, 3, 4], 2: [5, 6, 2]}; wts = {1: [5, 4, 2, 1], 2: [3, 2, 1]}
    count = {1: np.zeros(7), 2: np.zeros(7)}; got = {}; small = []
    for k in sorted({tile_of(pl, lo, la) for lo in np.arange(144.89, 144.99, 0.02) for la in np.arange(-37.85, -37.79, 0.02)}):
        own = np.column_stack([rng.uniform(0, 1000, (2500, 2)), rng.uniform(4, 15, 2500), rng.integers(0, 4, 2500)])
        m = pl.merge(*k, own, None); assert np.array_equal(m[:, :2], own[:, :2])   # place the bake's own, none dropped
        # height the bake's own, but a small tree's (the banksia, 6): drawn in its band, never taller than the bake drew it
        sm = m[:, 3] == 6; assert np.array_equal(m[~sm, 2], own[~sm, 2])
        v = tree_hook.unit(np.round((own[sm, 0] + k[0] * 1000) * 16), np.round((own[sm, 1] + k[1] * 1000) * 16), tree_hook.HEIGHT_SALT)
        assert np.allclose(m[sm, 2], np.minimum(own[sm, 2], 3 + 7 * v)), k
        small.append(np.column_stack([own[sm, 2], m[sm, 2], tree_hook.unit(np.round((own[sm, 0] + k[0] * 1000) * 16), np.round((own[sm, 1] + k[1] * 1000) * 16))]))
        lo, la = back(own[:, 0] + k[0] * 1000, own[:, 1] + k[1] * 1000)
        r = np.floor((P['north'] - la) / (P['north'] - P['south']) * rows).astype(int); c = np.floor((lo - P['west']) / (P['east'] - P['west']) * cols).astype(int)
        pool = np.where((r >= 0) & (r < rows) & (c >= 0) & (c < cols), g[np.clip(r, 0, rows - 1), np.clip(c, 0, cols - 1)], 0)
        q = m[:, 4].astype(int); assert np.array_equal(q >> 14, own[:, 3].astype(int))   # where each stands, kept
        assert np.all(m[pool == 0, 3] == 0) and np.all(q[pool == 0] & 16383 == 0)
        for n in (1, 2):
            w = pool == n; assert np.all(np.isin(m[w, 3], want[n])) and np.all(q[w] & 1023 == n) and np.all((q[w] >> 10) & 3 == 2) and np.all((q[w] >> 12) & 3 == 1)
            count[n] += np.bincount(m[w, 3].astype(int), minlength=7)
        for i in range(0, len(own), 97): got[(k, round(own[i, 0], 6), round(own[i, 1], 6))] = m[i, 3]
    for n in (1, 2):   # drawn by weight
        f = count[n][want[n]] / count[n].sum(); w = np.array(wts[n]) / sum(wts[n]); assert count[n].sum() > 5000 and np.abs(f - w).max() < 0.02, (n, f, w)
    # the small trees' heights: where the bake drew one 10 m or taller, evenly between 3 and 10 m; never taller than the bake
    # drew it; and drawn apart from the taxon (the number that picked the banksia lies in a narrow band of the pool's, the
    # height's spans its own band evenly all the same)
    sm = np.concatenate(small); tall = sm[sm[:, 0] >= 10, 1]
    assert len(sm) > 1500 and np.all(sm[:, 1] <= sm[:, 0]) and np.all(sm[:, 1] >= np.minimum(sm[:, 0], 3)) and len(tall) > 500
    assert tall.min() >= 3 and tall.max() <= 10 and np.abs(np.histogram(tall, bins=7, range=(3, 10))[0] / len(tall) - 1 / 7).max() < 0.04
    assert np.ptp(sm[:, 2]) < 0.34 and abs(np.corrcoef(sm[:, 2], sm[:, 1])[0, 1]) < 0.1
    # the same at every bake: another hook, the trees in another order and fewer at a time, each tree the same taxon
    again = tree_hook.Hook(POOL, '/nowhere', BOX, fwd, 1000, keys)
    for (k, x, y), tx in list(got.items())[::-1]: assert again.merge(*k, [[x, y, 9.0, 1]], None)[0, 3] == tx
    # the draw is pinned: its numbers must never change, or two bakes would disagree
    u = tree_hook.unit(np.array([0, 1, -1, 123456789, -987654321]), np.array([0, 2, 5, -987654321, 123456789]))
    assert np.allclose(u, UNIT, rtol=0, atol=1e-15), u.tolist()
    v = tree_hook.unit(np.array([0, 1, -1, 123456789, -987654321]), np.array([0, 2, 5, -987654321, 123456789]), tree_hook.HEIGHT_SALT)
    assert np.allclose(v, UNIT_H, rtol=0, atol=1e-15), v.tolist()
    assert tree_hook.STRATA == {'canopy': None, 'small': (3.0, 10.0), 'mangrove': (2.0, 10.0)}
    # a city's own trees in a pool's cell keep their own taxon; only the bake's own take one
    both = module(TREE_SOURCES=AER.TREE_SOURCES + POOL.TREE_SOURCES, TREES=AER.TREES, TREE_COVER=AER.TREE_COVER,
                  TREE_POOLS=lambda g, b: {**POOL.TREE_POOLS(g, b), 'pools': [None] + [{**p, 'src': p['src'] + 2} for p in POOL.TREE_POOLS(g, b)['pools'][1:]]})
    bh = tree_hook.Hook(both, '/nowhere', BOX, fwd, 1000, keys); k = tile_of(bh, 144.9575, -37.8367); m = bh.merge(*k, np.zeros((0, 4)), parks)
    assert len(m) == len(bh.tile(*k)) and np.array_equal(m[:, 3], bh.tile(*k)[:, 4]) and [t['n'] for t in bh.json()['taxa'][1:5]] == ['Platanus × hispanica', 'Ulmus procera', 'Lophostemon confertus', 'Eucalyptus piperita']
    # what is refused, by name
    def poolmod(pools=None, grid=None, src=None, kind='map'):
        srcs = [{'id': 'a', 'name': 'a', 'kind': 'inventory'}, {'id': 'm', 'name': 'm', 'kind': kind, 'community': 'c'}]
        p = [None, {'src': 1 if src is None else src, 'taxa': [('Eucalyptus piperita', '', 1)]}] if pools is None else pools
        return tree_hook.Hook(module(TREE_SOURCES=srcs, TREE_POOLS=lambda g, b: dict(south=-37.9, west=144.8, north=-37.7, east=145.0, grid=[[0, 1]] if grid is None else grid, pools=p)), '/nowhere', BOX, fwd, 1000, keys)
    assert poolmod().n_pools == 1 and pl.n_strata == {'canopy': 1, 'small': 1, 'mangrove': 0}
    # a mangrove between 2 and 10 m, never taller than the bake drew it; a canopy tree, or one with no word, as the bake drew it
    for st, lo, hi in (('mangrove', 2, 10), ('small', 3, 10), ('canopy', None, None), (None, None, None)):
        e = ('Avicennia marina', 'grey mangrove', 1) + ((st,) if st else ())
        mg = poolmod(pools=[None, {'src': 1, 'taxa': [e]}]); k = tile_of(mg, 144.95, -37.8)
        own = np.column_stack([rng.uniform(0, 1000, (800, 2)), np.r_[np.full(700, 14.0), np.full(100, 1.5)], np.ones(800)]); h = mg.merge(*k, own, None)[:, 2]
        if lo is None: assert np.array_equal(h, own[:, 2]), st
        else: assert h[:700].min() >= lo and h[:700].max() <= hi and np.ptp(h[:700]) > (hi - lo) * 0.9 and np.array_equal(h[700:], own[700:, 2]), st
    assert 'pools[0] must be None' in refused(lambda: poolmod(pools=[{'src': 1, 'taxa': [('E', '', 1)]}, {'src': 1, 'taxa': [('F', '', 1)]}]))
    assert 'names pool 2' in refused(lambda: poolmod(grid=[[0, 2]]))
    assert 'kind' in refused(lambda: poolmod(src=0)) and 'kind' in refused(lambda: poolmod(kind='aerial'))
    assert 'src must index' in refused(lambda: poolmod(src=5))
    assert 'weight' in refused(lambda: poolmod(pools=[None, {'src': 1, 'taxa': [('E', '', 0)]}]))
    assert 'no taxa' in refused(lambda: poolmod(pools=[None, {'src': 1, 'taxa': []}]))
    assert 'no name' in refused(lambda: poolmod(pools=[None, {'src': 1, 'taxa': [('', 'x', 1)]}]))
    assert 'must be a dict' in refused(lambda: poolmod(pools=[None, None]))
    assert 'stratum' in refused(lambda: poolmod(pools=[None, {'src': 1, 'taxa': [('E', '', 1, 'shrub')]}]))
    assert 'stratum' in refused(lambda: poolmod(pools=[None, {'src': 1, 'taxa': [('E', '', 1, 'small', 'extra')]}]))

    # ---- the hooks' fixture tile, through the bake's sections and codec, read back: the council's planes, crowns from the air
    # (some under a mask), and the bake's own, some with a pool's taxon (each tile's own corner taken as this one's)
    rows = []
    for k in sorted(bh.by): rows.append(bh.merge(*k, np.zeros((0, 4)), parks, stripes))
    k = tile_of(bh, 144.93, -37.82); own = np.column_stack([np.random.default_rng(9).uniform(0, 1000, (240, 2)), np.full(240, 9.0), np.tile([1., 2., 3.], 80)])
    m = bh.merge(*k, own, parks); assert (m[:, 3] > 0).any() and (m[:, 3] == 0).any(); rows.append(m)
    rows = np.concatenate(rows); rows = rows[np.random.default_rng(7).permutation(len(rows))]
    tr = np.zeros((len(rows), 4), 'i2'); tr[:, 0] = np.round((rows[:, 0] - 500) * 16); tr[:, 1] = 37; tr[:, 2] = np.round(-(rows[:, 1] - 500) * 16); tr[:, 3] = np.round(rows[:, 2] * 10)
    sec = tree_hook.sections(tr, rows); J = bh.json()
    assert set(sec['q'].astype(int) & 1023) == {0, 1, 2, 3, 4}   # the bake's own, the council's, the survey's, both pools'
    with tempfile.TemporaryDirectory() as d:
        codec.write(d + '/t', {}, {'t': tr, **sec}); s = decode(d + '/t.gz'); blob = open(d + '/t.gz', 'rb').read()
    assert np.array_equal(s['t'], tr) and all(np.array_equal(s[k], sec[k]) for k in ('k', 'q', 'c'))
    exp = dict(t=tr.reshape(-1).tolist(), k=sec['k'].tolist(), q=sec['q'].tolist(), c=sec['c'].tolist())
    if write:
        os.makedirs(OUT_HOOKS, exist_ok=True); open(OUT_HOOKS + '/t.bin.gz', 'wb').write(blob)
        json.dump(exp, open(OUT_HOOKS + '/expected.json', 'w'), separators=(',', ':')); json.dump(J, open(OUT_HOOKS + '/trees.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    s = decode(OUT_HOOKS + '/t.bin.gz')
    assert json.load(open(OUT_HOOKS + '/expected.json')) == {k: s[k].reshape(-1).tolist() for k in exp}
    assert json.load(open(OUT_HOOKS + '/trees.json', encoding='utf-8')) == J
    q = np.array(exp['q']); print('hooks: ok,', air.n_aerial, 'crowns from the air,', air.replaced, 'replaced within 3 m and', air.replaced_under, 'under the crown;', len(rows), 'in the hooks\' tile:',
                                  int(((q & 1023) == 2).sum()), 'from the air,', int(((q & 1023) >= 3).sum()), 'from pools')

UNIT = [0.08326754726861196, 0.46744386082093703, 0.4606659980455591, 0.13916607313346796, 0.11679748090037578]   # unit()'s numbers for five pairs, pinned 5 December 2026
UNIT_H = [0.7257160991224623, 0.7078100284458197, 0.8489020491720111, 0.5437631400647369, 0.298631293010882]   # the same pairs under HEIGHT_SALT, pinned 6 December 2026

if __name__ == '__main__': main('--write' in sys.argv)
