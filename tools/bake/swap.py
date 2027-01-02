"""A changed hand-built landmark put into a finished city, without baking the rest again.   tools/swap-landmark.sh says how to run it

A landmark is in the building tiles it stands on (b, and m for the middle distance), in the far tiles over those (l), in the region's squares over
those (r), and it keeps trees off its plan (t). This bakes those tiles with bake.py's own functions, from the inputs the city was baked from,
and compares each with the city's. Whatever differs must be the landmark, as it was or as it is now, or a footprint it covers or
uncovers; anything else means that the inputs or the code are not what the city was baked with, and then nothing is changed unless asked (--anyway).

The ground, the roads, the walking network with its weeks, the routes and the seats stay as they are, to the byte. So what a
model asks of those (a bridge's deck and approaches, a floor people stand on, tables it draws) still wants a whole bake; where the
ground about the landmark would come out otherwise, this says so.

The work is done on a copy, which takes the city's place at the end, as tools/bake.sh does it.
"""
import argparse, collections, glob, gzip, json, math, os, shutil, subprocess, sys, tempfile, time
import numpy as np, shapely
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_city import decode

NEAR, FAR = 4.0, 12.0      # metres past a model's own cells that its near and middle forms, and its far one, may reach
TREES = 12.0               # and that its trees are taken afresh
plain = lambda n: n.replace('-', ' ').strip().lower()   # a structure's name has no hyphens in a tile (bake.py building_tile)


def middle(k, tx, ty): S = 4000 if k in 'fl' else 1000; return tx * S + S // 2, ty * S + S // 2


def pick(asked, names):
    """The names that `asked` means: itself, or the only one it is part of."""
    same = {n for n in names if plain(n) == plain(asked)}
    return same or {n for n in names if plain(asked) in plain(n)}


def odd(a, b, k, tx, ty, pre=''):
    """The triangles that only one of two meshes has: their corners in the map's metres, (n, 3, 2). Where a triangle sits in the
    buffers, and which corner it starts from, do not count, nor does one with two corners alike (weld.py)."""
    V, T, w, n = [], [], [], 0
    for s, sign in ((a, 1), (b, -1)):
        if not s or pre + 'i' not in s or not len(s[pre + 'i']): continue
        p = np.ascontiguousarray(s[pre + 'p']).astype('<i2'); V.append(np.column_stack([p.view('u1').reshape(len(p), 8), s[pre + 'a']]))
        t = np.asarray(s[pre + 'i'], 'i8').reshape(-1, 3); T.append(t + n); w.append(np.full(len(t), sign)); n += len(p)
    if not V: return np.zeros((0, 3, 2))
    V = np.ascontiguousarray(np.concatenate(V)); _, at, r = np.unique(V.view('V12').reshape(-1), return_index=True, return_inverse=True)
    t, w = r.reshape(-1)[np.concatenate(T)], np.concatenate(w); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); t, w = t[ok], w[ok]
    if not len(t): return np.zeros((0, 3, 2))
    t = t[np.arange(len(t))[:, None], (t.argmin(1)[:, None] + np.arange(3)) % 3]; u, inv = np.unique(t, axis=0, return_inverse=True)
    u = u[np.bincount(inv.reshape(-1), w) != 0]; p = V[at][:, :8].copy().view('<i2').astype('f8') / 16; x, y = middle(k, tx, ty)
    return np.column_stack([p[:, 0] + x, y - p[:, 2]])[u]


def records(h, s, tx, ty):
    """A building tile's records, (west, south, east, north, bottom, top, name), and the boxes each is clicked by, if it has its own."""
    if not s or 'info' not in s: return [], {}
    x, y = middle('b', tx, ty); at = np.array([x, y, x, y]); I = s['info'].reshape(-1, 7).astype('i8'); hits = collections.defaultdict(list)
    for r in (s['hit'].reshape(-1, 7).astype('i8') if 'hit' in s else ()): hits[int(r[0])].append(tuple(r[1:5] / 4 + at))
    return [(*(r[:4] / 4 + at).tolist(), r[4] / 4, r[5] / 4, h['names'][r[6]] if 0 <= r[6] < len(h['names']) else '') for r in I], hits


def plan(tile, names):
    """The ground a landmark covers in one tile: the cells its surface passes through, or its box in a tile from before those."""
    rec, hits = tile; own = [i for i, r in enumerate(rec) if plain(r[6]) in names]
    return [shapely.box(*c) for i in own for c in hits.get(i, ())] or [shapely.box(*rec[i][:4]) for i in own if not hits]


def reach(r, far): return shapely.box(*r[:4]).buffer(min(r[2] - r[0], r[3] - r[1]) / 2 + 2 if far else 1, join_style='mitre')   # seen from afar a footprint is its turned box


def beyond(t, area):
    """Those of triangles t with a corner outside `area`."""
    return t[~shapely.contains_xy(area, t.reshape(-1, 2)).reshape(-1, 3).all(1)] if len(t) else t


def tree_rows(s):
    """Each tree with all that is known of it, as bytes that can be compared."""
    n = len(s['t']); return np.ascontiguousarray(np.column_stack([np.ascontiguousarray(s['t']).astype('<i2').view('u1').reshape(n, 8)] + [
        np.ascontiguousarray(s.get(k, np.zeros(n, t))).astype(t).view('u1').reshape(n, w) for k, t, w in (('k', '<u2', 2), ('q', '<u2', 2), ('c', 'u1', 1))])).view('V13').reshape(-1)


def trees(old, new, area, tx, ty):
    """The tile's trees with those in `area` from the new bake and the rest as they were, or None where that changes nothing; and
    how many trees further out the new bake would have otherwise."""
    none = {'t': np.zeros((0, 4), 'i2')}; o, w = ({**none, **(s or {})} for s in (old, new)); x, y = middle('t', tx, ty)
    inside = lambda s: shapely.contains_xy(area, s['t'][:, 0] / 16. + x, y - s['t'][:, 2] / 16.) if len(s['t']) else np.zeros(0, bool)
    a, b = inside(o), inside(w); ra, rb = tree_rows(o), tree_rows(w); out = len(np.setxor1d(ra[~a], rb[~b]))
    if np.array_equal(np.sort(ra[a]), np.sort(rb[b])): return None, out
    # any first part of a tile's trees is an even sample of them: those that stay keep their order, and the new fall among them
    at = np.argsort(np.r_[(np.arange((~a).sum()) + .5) / max(1, (~a).sum()), np.random.default_rng((tx + 100) * 1000 + ty + 100).random(b.sum())], kind='stable'); s = {}
    for k, t, n in (('t', 'i2', 4), ('k', '<u2', 0), ('q', '<u2', 0), ('c', 'u1', 0)):
        v = np.concatenate([q.get(k, np.zeros((len(q['t']), n) if n else len(q['t']), t))[m] for q, m in ((o, ~a), (w, b))])[at].astype(t)
        if len(v) and (k == 't' or v.any()): s[k] = v
    return {**s, **{k: v for k, v in (old or new).items() if k not in 'tkqc'}}, out


def header(f):
    """(tile, the names of the models in it that are clicked by their own shape, or of all its records if none is)."""
    h, s = decode(open(f, 'rb').read()); tx, ty = (int(v) for v in os.path.basename(f).split('.')[0].split('_')); rec, hits = records(h, s, tx, ty)
    return (tx, ty), {r[6] for i, r in enumerate(rec) if r[6] and (i in hits or not hits)}


def copy(a, b):
    """A copy that takes no room until it is changed, where the disk can do that."""
    for how in (['cp', '-cRp'], ['cp', '-a', '--reflink=auto'], ['cp', '-Rp']):
        if subprocess.run([*how, a, b], stderr=subprocess.DEVNULL).returncode == 0: return
        shutil.rmtree(b, ignore_errors=True)
    raise SystemExit(f'could not copy {a}')


def put_back(C, N):
    """Files packed again to the same bytes get their old times, so that the Brotli beside them still counts as theirs."""
    for f in glob.glob(N + '/*.gz'):
        o = C + f[len(N):]
        if os.path.exists(o) and open(o, 'rb').read() == open(f, 'rb').read(): shutil.copystat(o, f)


def setup(C):
    """The settings the city was baked with, read from its files, for the modules that take them from the environment."""
    def first(k): f = next(iter(sorted(glob.glob(f'{C}/{k}/*.gz'), key=os.path.getsize, reverse=True)), None); return gzip.open(f).read() if f else b''
    g, t = first('g'), first('t'); m = json.load(open(C + '/meta.json'))
    os.environ['BAKE_SLIM'] = str(int(g[:4] == b'LBT3')); S = decode(t)[1] if t[:4] == b'LBT3' else {}
    os.environ['BAKE_SHUFFLE'] = str(int('tn' in S and 'tr' not in S)); os.environ['CUTTINGS'] = str(int('cuts' in m)); return m


def main():
    a = argparse.ArgumentParser(prog='tools/swap-landmark.sh'); a.add_argument('names', nargs='+'); a.add_argument('--city', required=True); a.add_argument('--geo', required=True)
    a.add_argument('--check', action='store_true'); a.add_argument('--anyway', action='store_true'); o = a.parse_args(); C, GEO = (os.path.abspath(p) for p in (o.city, o.geo)); t0 = time.time()
    if not os.path.exists(C + '/meta.json'): raise SystemExit(f'{C} is no finished city')
    if not os.path.exists(GEO + '/osm/layers.pkl'): raise SystemExit(f"{GEO} has no osm/layers.pkl: name the bake's inputs with --geo")
    m = setup(C); say = lambda *x: print(f'[{time.time() - t0:5.1f}]', *x, flush=True)
    OUT = tempfile.mkdtemp(prefix='swap-')
    try: run(o, C, GEO, OUT, m, say)
    finally: shutil.rmtree(OUT, ignore_errors=True)


def run(o, C, GEO, OUT, m, say):
    # ---- which landmark, asked first since the rest takes minutes; its models are built once, for this and for the bake
    import contextlib, functools, io
    from multiprocessing import get_context
    sys.argv = ['bake.py', GEO, OUT]
    from rules import C as rules
    if not hasattr(rules, 'MODELS'): raise SystemExit('the city has no hand-built models')
    rules.MODELS = functools.lru_cache(1)(rules.MODELS); built = [e for e in rules.MODELS() if e[0] and len(e) > 4]; painted = {e[0] for e in built if len(e) > 6}; called = {e[0] for e in built}
    ctx = get_context('fork')
    with ctx.Pool() as p: lived = dict(p.imap_unordered(header, glob.glob(C + '/b/*.gz'), 16))
    were = set().union(*lived.values()); names = set()
    for n in o.names:
        got = pick(n, painted) or pick(n, called) or pick(n, were)
        if len({plain(g) for g in got}) != 1: raise SystemExit(f'"{n}" is ' + (f'any of: {", ".join(sorted(got)[:20])}' if got else f'no landmark. There are: {", ".join(sorted(painted))}'))
        names |= {plain(g) for g in got}; say(f'landmark: {sorted(got)[0]}' + ('' if got & called else ', which the code no longer has: it goes'))
    say(f"loading the bake's inputs for {os.path.relpath(C)}, version {m['v']}")
    with contextlib.redirect_stdout(said := io.StringIO()): import bake as B
    for l in said.getvalue().splitlines():
        if 'to extract them again' in l: say('note:', l.split('] ', 1)[1])
    import codec, region, slim
    L = slim.land(C)
    if [m.get(k) for k in ('gx0', 'gn0', 'gw', 'gh', 'cell', 'tile')] != [B.GX0, B.GN0, B.GW, B.GH, B.CELL, B.TILE] or m.get('styles') != list(B.STY) or not m.get('fine'):
        raise SystemExit("the city was baked with other bounds or by older code: it wants a whole bake")
    if not np.array_equal(np.round(B.HG * B.Q).astype('i8'), L.H): raise SystemExit("the land's heights are not the city's: these are not the inputs it was baked from")

    # ---- its tiles: where it is to stand, and where it stood
    models = collections.defaultdict(set)
    for e in built:
        if plain(e[0]) in names: models[e[0]] |= set(B.by_tile(np.asarray(e[2], 'f8'), e[3]))
    T = sorted({t for ts in models.values() for t in ts} | {t for t, ns in lived.items() if any(plain(n) in names for n in ns)})
    T = [t for t in T if B.TX0 <= t[0] <= B.TX1 and B.TY0 <= t[1] <= B.TY1]
    if not T: raise SystemExit('it stands outside the map')
    F = sorted({(x // 4, y // 4) for x, y in T}); around = [(x * 4 + i, y * 4 + j) for x, y in F for i in range(4) for j in range(4)]; around = [t for t in around if B.TX0 <= t[0] <= B.TX1 and B.TY0 <= t[1] <= B.TY1]

    # ---- bake them
    jobs = [('b', *t) for t in around] + [('g', *t) for t in T]
    with ctx.Pool(min(18, os.cpu_count() or 4)) as p: made = dict(zip(jobs, p.map(B.run, jobs, 1)))
    bad = [j for j, (k, r) in made.items() if r is None and (j[0] == 'b' or os.path.exists(f'{C}/g/{j[1]}_{j[2]}.bin.gz'))]
    if bad: raise SystemExit(f'the bake failed on {bad}')
    for x, y in F:
        M = B.BMesh(); ox, on = middle('l', x, y)
        for t in around:
            if (t[0] // 4, t[1] // 4) == (x, y):
                for v, z0, sty, r, i, top, _, tint in made[('b', *t)][1][6]: M.add(v, z0, sty, r, i, top, ox, on, tint)
        if M.n: B.write(f'{OUT}/l/{x}_{y}.bin', {}, M.secs())
    say(f'baked {len(around)} building tiles, and {len(F)} far')

    # ---- compare them with the city's
    def old(k, x, y): f = f'{C}/{k}/{x}_{y}.bin.gz'; return slim.whole(*decode(open(f, 'rb').read()), L, k, x, y) if os.path.exists(f) else ({}, None)
    def new(k, x, y): f = f'{OUT}/{k}/{x}_{y}.bin.gz'; return codec.raw(gzip.open(f).read()) if os.path.exists(f) else ({}, None)
    def where(x, n): la, lo = m['lat0'] + n / m['mLat'], m['lon0'] + x / m['mLon']; return f'{la:.5f}, {lo:.5f}'
    R = {t: (records(*old('b', *t), *t), records(*new('b', *t), *t)) for t in T}
    own = shapely.union_all([c for t in T for r in R[t] for c in plan(r, names)]); area, far, faults, swaps = [own.buffer(NEAR)], [own.buffer(FAR)], [], []
    for t in T:
        was, now = (collections.Counter(r) for r, _ in R[t])
        for d, word in ((was - now, 'no longer drawn'), (now - was, 'drawn now')):
            for r in d:
                if plain(r[6]) in names and R[t][0][1] and shapely.box(*r[:4]).intersects(area[0]): continue
                near = shapely.box(*r[:4]).intersects(area[0]); text = f"{word}: {r[6] or 'a building without a name'}, {r[2] - r[0]:.0f} by {r[3] - r[1]:.0f} m and {r[5] - r[4]:.0f} m high, at {where((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)}"
                if near: say('beneath or beside it,', text); area.append(reach(r, False)); far.append(reach(r, True))
                else: faults.append(f'b/{t[0]}_{t[1]}: {text}')
    area, far = shapely.union_all(area), shapely.union_all([*far, *area]); shapely.prepare(area); shapely.prepare(far)
    for k, x, y in [(k, *t) for k in 'bm' for t in T] + [('l', *t) for t in F]:
        (ha, sa), (hb, sb) = old(k, x, y), new(k, x, y); d = odd(sa, sb, k, x, y); out = beyond(d, area if k == 'b' else far)
        if len(out): c = out.mean(1).mean(0); faults.append(f'{k}/{x}_{y}: {len(out)} triangles elsewhere differ, about {where(*c)}')
        if len(d) or k == 'b' and (collections.Counter(R[x, y][0][0]) != collections.Counter(R[x, y][1][0])): swaps.append((k, x, y))
    # trees only where the species are numbered as the city numbers them
    wood = own.buffer(TREES); shapely.prepare(wood); js = C + '/trees.json'; fit = json.load(open(js)) == json.loads(json.dumps(B.HOOK.json())) if os.path.exists(js) else not B.HOOK.on; others = 0
    for t in T if fit else []:
        s, out = trees(old('t', *t)[1], new('t', *t)[1], wood, *t); others += out
        if s is not None:
            swaps.append(('t', *t)); f = f'{OUT}/t/{t[0]}_{t[1]}.bin'
            if s: B.write(f, {}, s)
            elif os.path.exists(f + '.gz'): os.remove(f + '.gz')
    if not fit: say("note: the trees' species are not numbered as the city's are, so its trees stay as they are, in the landmark's plan too")
    if others: say(f'the scattered trees further off stay as they are ({others} would fall elsewhere in a whole bake)')
    ground = sum(len(d) - len(beyond(d, far)) for t in T for pre in 'bosw' for d in [odd(old('g', *t)[1], new('g', *t)[1], 'g', *t, pre)])
    if ground: say(f"note: {ground} triangles of the ground, roads or decks at the landmark would come out otherwise; they stay as they are until a whole bake")
    if faults:
        say('something other than the landmark differs from the city:'); print(*(f'  {f}' for f in faults[:20]), *([f'  and {len(faults) - 20} more'] if len(faults) > 20 else []), sep='\n')
        if not o.anyway: raise SystemExit('The inputs or the code are not those the city was baked with. Nothing was changed; --anyway swaps these tiles as they are.')
    else: say('nothing but the landmark differs from the city')
    if not swaps: say('and the landmark is as the city has it: nothing to do'); return
    if o.check: say('to change:', *(f'{k}/{x}_{y}' for k, x, y in swaps)); return

    # ---- put them into a copy, and the copy in the city's place
    N = C + '.new'; shutil.rmtree(N, ignore_errors=True); copy(C, N)
    for k, x, y in swaps:
        f = f'{k}/{x}_{y}.bin'; has = os.path.exists(f'{OUT}/{f}.gz'); m['tiles'][k] = [v for v in m['tiles'][k] if tuple(v) != (x, y)] + ([[x, y]] if has else [])
        for e in ('.gz', '.br'):
            if os.path.exists(f'{N}/{f}{e}'): os.remove(f'{N}/{f}{e}')
        if has: shutil.copyfile(f'{OUT}/{f}.gz', f'{N}/{f}.gz'); codec.convert(f'{N}/{f}.gz')
    if m['tiles'].get('r'):
        for x, y in sorted({(x // region.SIDE, y // region.SIDE) for k, x, y in swaps if k == 'l'}): region.square((N, x, y))
    with open(N + '/meta.json', 'w') as f: json.dump(m, f, separators=(',', ':'))
    codec.seal(N); put_back(C, N)
    if glob.glob(C + '/*.br'): subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brotli-city.mjs'), N], check=True)
    for k, x, y in swaps:   # what was written reads back as what was baked
        if k in 'bml' and len(odd(slim.whole(*decode(open(f'{N}/{k}/{x}_{y}.bin.gz', 'rb').read()), L, k, x, y)[1] if os.path.exists(f'{N}/{k}/{x}_{y}.bin.gz') else None, new(k, x, y)[1], k, x, y)): raise SystemExit(f'{k}/{x}_{y} does not read back as it was baked; the city is as it was, the copy in {N}')
    shutil.rmtree(C + '.old', ignore_errors=True); os.rename(C, C + '.old'); os.rename(N, C); shutil.rmtree(C + '.old')
    say(f"{len(swaps)} tiles changed: {' '.join(f'{k}/{x}_{y}' for k, x, y in swaps)}. {os.path.relpath(C)} is now version {json.load(open(C + '/meta.json'))['v']}")


if __name__ == '__main__': main()
