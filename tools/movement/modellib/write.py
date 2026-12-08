"""The model's step after the bake: the weeks written into a baked city (docs/ACTIVE_TRAVEL_PLAN.md, "The contract").

For every p tile of the city: read it, replace its `w` (walking) and `r` (riding) sections with the model's four bytes a
link, and write it again through the bake's codec, every other section as it was. Then movement.json (and its .gz, as
places.json has) beside the tiles, meta.json naming it (`movement`), and the city's version recomputed as codec.py computes
it, over the same files and movement.json after them, so that the page fetches the new tiles and not a cached old one.

The proof (`prove`), run after every write: in every p tile the decompressed bytes outside the `w` and `r` sections are the
same as before; every other file of the city is byte for byte the same; meta.json differs only in `v` and `movement`.
A failed proof stops the command (`require`).

A write killed part way leaves the city as it was or with some tiles new and the old `v`: every tile is first written beside
itself as `.new.gz` and proved, and only when all are does each take its tile's place; movement.json and then meta.json
follow. A write begins by removing any `.new.gz` a killed one left, which codec.py would otherwise hash and ship.

The bake should call this step after codec.py, as:  python tools/movement/model.py CITY --stage write
"""
import gzip, hashlib, json, os, struct, glob
import numpy as np

from . import network as N

import codec, ptile   # tools/bake (network.py puts it on the path)

KEEP = ('v', 'n', 'd', 'e', 'u')


def _container(b):
    n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); return h, 8 + n


def _section_ranges(b):
    """Byte ranges of each section in a decompressed LBT2 container, padding included up to the next section."""
    h, o = _container(b); tab = h['s']; keys = list(tab)
    starts = [o + tab[k][0] for k in keys] + [len(b)]
    return {k: (starts[i], starts[i + 1]) for i, k in enumerate(keys)}, o


def _write_tile(job):
    """One tile: job = (path, {'w': (rows, bytes), 'r': (rows, bytes), 'keep': {'w': rows}}); the rows given take the bytes,
    every other row of w and r keeps what the bake wrote (a link a mode may not use keeps its zero week). Returns, beside the
    hashes, the weekday people the bake's week carries on the rows `keep` names, which the model leaves as baked."""
    path, upd = job
    head, s = ptile.read(path)
    raw_old = gzip.open(path).read()
    secs = {k: s[k] for k in KEEP}
    kept = {k: float((2 ** (np.asarray(s[k], np.uint8)[rows, 0] / 14.0) - 1).sum()) for k, rows in upd.get('keep', {}).items()}
    for k in ('w', 'r'):
        a = s.get(k)
        if k in upd and a is not None:
            a = np.array(a, np.uint8, copy=True); rows, b = upd[k]; a[rows] = b
        secs[k] = a
    order = [k for k in ptile.SECTIONS if k in secs and secs[k] is not None]
    tmp = path[:-3] + '.new'
    codec.write(tmp, head, {k: secs[k] for k in order})
    raw_new = gzip.open(tmp + '.gz').read()
    ok, why = same_but_weeks(raw_old, raw_new)
    if not ok:
        os.remove(tmp + '.gz'); raise ValueError(f'{path}: {why}')
    return path, hashlib.sha256(raw_old).hexdigest()[:16], hashlib.sha256(raw_new).hexdigest()[:16], kept


def strays(C):
    """Remove the `.new.gz` (and `.new`) files a killed write left beside the tiles and the city's files: their paths."""
    out = []
    for f in sorted(glob.glob(f'{C}/p/*.new.gz') + glob.glob(f'{C}/p/*.new') + glob.glob(f'{C}/*.json.new')):
        os.remove(f); out.append(os.path.relpath(f, C))
    return out


def _replace_text(path, data):
    with open(path + '.new', 'wb') as f: f.write(data)
    os.replace(path + '.new', path)


def require(proof):
    """Stop the command (exit status non-zero) when a write's proof failed."""
    if not proof.get('ok'): raise SystemExit(f'the write is not proved: {json.dumps(proof)[:400]}')


def same_but_weeks(a, b):
    """Whether two decompressed p tiles differ only inside `w` and `r`."""
    ra, oa = _section_ranges(a); rb, ob = _section_ranges(b)
    if a[:oa] != b[:ob]: return False, 'the header changed'
    for k in KEEP:
        if k not in ra or ra.get(k) != rb.get(k): return False, f'section {k} moved'
        if a[ra[k][0]:ra[k][1]] != b[rb[k][0]:rb[k][1]]: return False, f'section {k} changed'
    for k in ('w', 'r'):
        if (k in ra) != (k in rb) or (k in ra and ra[k] != rb[k]): return False, f'section {k} changed size or place'
    return True, ''


def city_files(C):
    """Every file of a baked city with its sha256, meta.json and movement.json aside."""
    out = {}
    for root, _, files in os.walk(C):
        for f in files:
            p = os.path.join(root, f); rel = os.path.relpath(p, C)
            if rel in ('meta.json', 'meta.json.gz', 'movement.json', 'movement.json.gz'): continue
            with open(p, 'rb') as fh: out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def version(C, movement=True):
    """The city's version as codec.py computes it (tiles g f b m l t p, height, shore, shapes, places, trees, stations),
    with movement.json after them."""
    fs = [f for k in 'gfbmltp' for f in glob.glob(f'{C}/{k}/*.gz')]
    extra = [f for f in ('trees.json', 'stations.json') if os.path.exists(f'{C}/{f}')]     # as tools/bake/codec.py and paths.py
    H = hashlib.sha256()
    for f in sorted(fs) + [C + '/height.bin.gz', C + '/shore.bin.gz', C + '/shapes.json', C + '/places.json'] + [f'{C}/{f}' for f in extra]:
        with open(f, 'rb') as fh: H.update(fh.read())
    if movement and os.path.exists(f'{C}/movement.json'):
        with open(f'{C}/movement.json', 'rb') as fh: H.update(fh.read())
    return H.hexdigest()[:10]


def write(C, tiles, movement, procs=8):
    """tiles: {(tx, ty): {'w': (rows, bytes (n, 4) uint8), 'r': ..., 'keep': {'w': rows left as baked}}}; movement: the
    movement.json object. Returns a record of what was written and the proof, and the weekday people on the rows left as
    baked (`kept`)."""
    removed = strays(C)
    before = city_files(C)
    with open(f'{C}/meta.json', encoding='utf-8') as f: meta0 = json.load(f)
    jobs = [(os.path.join(C, 'p', f'{tx}_{ty}.bin.gz'), upd) for (tx, ty), upd in sorted(tiles.items())]
    from multiprocessing import get_context
    try:
        if procs > 1:
            with get_context('fork').Pool(procs) as p: done = p.map(_write_tile, jobs, chunksize=32)
        else: done = [_write_tile(j) for j in jobs]
    except BaseException:
        strays(C); raise
    for path, *_ in done: os.replace(path[:-3] + '.new.gz', path)       # every tile written and proved: swap them in
    data = json.dumps(movement, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    _replace_text(f'{C}/movement.json', data); _replace_text(f'{C}/movement.json.gz', gzip.compress(data, 9, mtime=0))
    meta = dict(meta0); meta['movement'] = 'movement.json'; meta['v'] = version(C)
    data = json.dumps(meta, separators=(',', ':')).encode('utf-8')
    _replace_text(f'{C}/meta.json.gz', gzip.compress(data, 9, mtime=0)); _replace_text(f'{C}/meta.json', data)
    after = city_files(C)
    kept = {}
    for *_, k in done:
        for sec, v in k.items(): kept[sec] = kept.get(sec, 0.0) + v
    return prove(before, after, meta0, meta, done) | {'strays': removed, 'kept': kept}


def prove(before, after, meta0, meta, done):
    """What changed: p tiles only inside w and r (checked per tile as it was written); no other file; meta.json only in v and
    movement."""
    ptiles = {os.path.relpath(d[0], os.path.dirname(os.path.dirname(d[0]))) for d in done}
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    other = [k for k in changed if k not in ptiles]
    meta_keys = sorted(k for k in set(meta0) | set(meta) if meta0.get(k) != meta.get(k))
    return {'tiles': len(done), 'tilesChanged': sum(1 for d in done if d[1] != d[2]), 'otherFilesChanged': other,
            'metaKeysChanged': meta_keys, 'version': [meta0.get('v'), meta.get('v')],
            'ok': not other and set(meta_keys) <= {'v', 'movement'}}
