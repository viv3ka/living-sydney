"""Tests of the tree hook and the tree tile's new sections (tree_hook.py), on the fixture (trees_fixture.py).

  .geo/venv/bin/python tools/bake/test_trees.py           check
  .geo/venv/bin/python tools/bake/test_trees.py --write   also rewrite tests/fixtures/trees/, which tests/trees.test.ts reads

The fixture tile is written by the bake's own codec (codec.py), so the page's decoder (web/src/engine/codec.ts) is tested on
what the bake makes; expected.json holds the values it must decode to.
"""
import sys, os, json, gzip, struct, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('CITY', 'melbourne')
import tree_hook, trees_fixture, codec
from geo import fwd

OUT = os.path.join(HERE, '..', '..', 'tests', 'fixtures', 'trees')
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

    # one tile: the city's trees first; the bake's own within 4 m of one dropped; the cap filled from the city's first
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
    none = tree_hook.Hook(object(), '/nowhere', BOX, fwd); assert not none.on and len(none.tile(0, 0)) == 0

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

if __name__ == '__main__': main('--write' in sys.argv)
