"""Ground and tree tiles in fewer bytes: tile version LBT3 (docs/performance/B-bake.md). The page tells it from LBT2 by the
tile's first four bytes and reads both (web/src/engine/codec.ts).

Three things are left out of a tile because the page can work them out:
  the ground's height  what lies on the ground (its own land, the overlays, a tree's foot) stands at the height of the drawn
                       ground there, which the page has from height.bin. A cell is 500 sixteenths of a metre across and its heights are
                       whole sixteenths, so the ground is a whole number over 500 everywhere, and Python and the page agree
                       to the last bit (`ground`, codec.ts settle). A tile holds the difference, which is nearly always none.
  the trees' order     any first part of a tile's trees must be an even sample of them, since the page draws a prefix where it
                       draws fewer. A random order does not pack, so the tile holds them in strips 16 m deep, each from west to
                       east, and with each its place in the order it had, which the page puts back.
  repeated corners     each vertex once, as weld.py does for buildings; the land's cells go in a regular order, in which their corners and
                       indices say next to nothing.

With BAKE_SLIM=1 codec.py writes ground (g), far ground (f) and tree (t) tiles so as it packs a city. Run directly, it does the same to a city
packed before, in place, and gives it its new version:  slim.py web/public/<id>/city [shuffle]

`shuffle` (BAKE_SHUFFLE=1 beside BAKE_SLIM=1 for a bake) leaves the trees' places out too, and the page shuffles them as it decodes, always the same
way (`shuffle`). That saves about as much again, and is an option because it changes the picture: the trees are the same and any
first part of them is as even a sample, but it is another sample, so where the page draws only some of a tile's trees it draws others.

Every tile is read back and compared with what it was before it is kept: the same triangles with the same corners, in the same
order but for the land's own, and the same trees with all that is known of each.
"""
import functools, gzip, json, os, struct, zlib
import numpy as np
import weld

KINDS = 'gft'
CELL = 500          # a cell of the height grid in sixteenths of a metre
LAND = 0            # bake.MAT['land'], whose cells may be put in order: its colour comes from where it is, not from its triangle
BLOCK = 6           # the land's cells go in columns this many wide, so that a row's corners are still in the vertex cache for the next
STRIP = 256         # a strip of trees, in sixteenths of a metre
OFF = 32768
SHUFFLE = os.environ.get('BAKE_SHUFFLE') == '1'


class Land:
    """The height grid of a baked city, as height.bin holds it (south row first), in sixteenths of a metre."""
    def __init__(s, meta, raw):
        h, w = meta['gh'], meta['gw']; s.x, s.n = round(meta['gx0'] * 16), round(meta['gn0'] * 16)
        if meta['cell'] * 16 != CELL or s.x != meta['gx0'] * 16 or s.n != meta['gn0'] * 16: raise ValueError('the height grid does not lie on whole sixteenths')
        if raw[:4] == b'LBH2':
            z = np.frombuffer(raw, 'u1', h * w, 4).astype('i4') | np.frombuffer(raw, 'u1', h * w, 4 + h * w).astype('i4') << 8
            s.H = np.cumsum((np.cumsum((z >> 1) ^ -(z & 1)) & 0xffff).astype('u2').view('i2').reshape(h, w), axis=1).astype('i2').astype('i8')
        else: s.H = np.frombuffer(raw, '<i2').reshape(h, w).astype('i8')

    def ground(s, x, z, step, up):
        """The drawn ground at x east and z south, sixteenths of a metre in the map's frame: rounded to the nearest, or up."""
        G = s.H[::step, ::step]; c = CELL * step; h, w = G.shape; fx = np.clip(x - s.x, 0, (w - 1) * c); fn = np.clip(-z - s.n, 0, (h - 1) * c)
        i, j = np.minimum(fx // c, w - 2), np.minimum(fn // c, h - 2); a, b = fx - i * c, fn - j * c; p, q, r, t = G[j, i], G[j, i + 1], G[j + 1, i], G[j + 1, i + 1]
        v = np.where(a + b > c, t * c + (a - c) * (t - r) + (b - c) * (t - q), p * c + a * (q - p) + b * (r - p)); return -(-v // c) if up else (2 * v + c) // (2 * c)


@functools.lru_cache(2)
def land(C):
    """The city's Land, or None for a folder that is no whole city."""
    if not os.path.exists(C + '/meta.json') or not os.path.exists(C + '/height.bin.gz'): return None
    with open(C + '/meta.json') as m, gzip.open(C + '/height.bin.gz') as h: return Land(json.load(m), h.read())


def place(k, tx, ty): S = 4000 if k in 'fl' else 1000; return (tx * S + S // 2) * 16, -(ty * S + S // 2) * 16


@functools.lru_cache(4096)
def shuffle(n):
    """Which of n trees in the tile's order comes 1st, 2nd, ... on the page: Fisher and Yates' shuffle on xorshift32 (codec.ts)."""
    q = list(range(n)); s = 0x9e3779b9
    for i in range(n - 1, 0, -1):
        s ^= s << 13 & 0xffffffff; s ^= s >> 17; s ^= s << 5 & 0xffffffff; j = s % (i + 1); q[i], q[j] = q[j], q[i]
    return np.array(q, 'i8')


# ------------------------------------------------------------------ the sections' forms beside codec.enc's: r1, r2 a number's planes as they are; h2, h4 indices in the order of first use, each as how far it is behind the next new one
def planes(v, w): v = np.asarray(v).reshape(-1).astype('i8'); return b''.join((v >> (8 * k) & 255).astype('u1').tobytes() for k in range(w))
def behind(i): i = np.asarray(i, 'i8'); return np.maximum.accumulate(np.r_[-1, i[:-1]]) + 1 - i
def write(path, head, secs):
    """secs: name -> array for codec.enc, or (form, array) for one of the forms above."""
    import codec
    body = b''; tab = {}
    for k, a in secs.items():
        if a is None: continue
        form, a = a if isinstance(a, tuple) else (a.dtype.str[1:], np.ascontiguousarray(a))
        b = planes(behind(a), int(form[1])) if form[0] == 'h' else planes(a, int(form[1])) if form[0] == 'r' else codec.enc(a)
        tab[k] = [len(body), int(a.size), form, int(a.shape[-1]) if a.ndim > 1 else 1]; body += b + b'\0' * (-len(b) % 4)
    h = json.dumps({**head, 's': tab}, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); c = zlib.compressobj(9, zlib.DEFLATED, 31, 6)
    with open(path + '.gz', 'wb') as f: f.write(c.compress(struct.pack('<4sI', b'LBT3', len(h)) + h + body) + c.flush())


def unform(b, at, n, form):
    """The numbers of a section in one of the forms above."""
    v = sum(np.frombuffer(b, 'u1', n, at + k * n).astype('i8') << (8 * k) for k in range(int(form[1])))
    if form[0] == 'h': v = np.r_[0, np.cumsum(v == 0)[:-1]].astype('i8') - v
    return v.astype('<u' + form[1])


# ------------------------------------------------------------------ tiles
def first_use(p, a, t):
    u, at = np.unique(t.reshape(-1), return_index=True); o = u[np.argsort(at)]; m = np.empty(len(p), 'i8'); m[o] = np.arange(len(o)); return p[o], a[o], m[t]


def cells(p, a, t, step):
    """The land's triangles by the cell they lie in, in columns of BLOCK cells from north to south; everything else keeps its place."""
    r = weld.runs(a, t); t = t.copy()
    for s, e in zip(r[:-1], r[1:]):
        if a[t[s, 0], 0] == LAND: c = (p[t[s:e]][:, :, [0, 2]].astype('i8').sum(1) + 3 * 64 * CELL) // (3 * CELL * step); t[s:e] = t[s:e][np.lexsort((c[:, 0], c[:, 1], c[:, 0] // BLOCK))]
    return t


def ground_secs(s, L, k, tx, ty):
    ox, oz = place(k, tx, ty); step = 4 if k == 'f' else 1; out = {}; y = {}
    for m in 'bosw':
        if m + 'i' not in s: continue
        p, a, t = weld.join(s[m + 'p'], s[m + 'a'], s[m + 'i']); w = 2 if len(p) < 65536 else 4
        if not len(t): continue
        if m in 'bo':
            if m == 'b': t = cells(p, a, t, step)
            p, a, t = first_use(p, a, t); p = p.copy(); d = p[:, 1] - L.ground(p[:, 0].astype('i8') + ox, p[:, 2].astype('i8') + oz, step, m == 'o')
            p[:, 1] = (d + OFF) % 65536 - OFF; y[m + 'p'] = [step, int(m == 'o')]; i = (f'h{w}', t.reshape(-1))
        else: i = t.reshape(-1).astype(f'<u{w}')
        out.update({m + 'p': p, m + 'a': a, m + 'i': i})
    return {'y': y}, out


def tree_secs(s, L, tx, ty):
    if 't' not in s: return {}, s
    ox, oz = place('t', tx, ty); t = s['t'].astype('i8'); st = (t[:, 2] + OFF) // STRIP; o = np.lexsort((t[:, 3], t[:, 0], st)); t, st = t[o], st[o]
    x = np.diff(t[:, 0] + OFF, prepend=0); new = np.r_[True, st[1:] != st[:-1]]; x[new] = t[new, 0] + OFF; d = t[:, 1] - L.ground(t[:, 0] + ox, t[:, 2] + oz, 1, False); d = (d + OFF) % 65536 - OFF
    out = {'tn': ('r2', np.bincount(st, minlength=65536 // STRIP)), 'tx': ('r2', x), 'tz': ('r1', (t[:, 2] + OFF) % STRIP), 'ty': ('r2', d << 1 ^ d >> 63), 'th': ('r2', t[:, 3])}
    if not SHUFFLE: out['tr'] = (f"r{2 if len(t) < 65536 else 4}", o)   # each one's place in the page's order
    for k, w in (('k', 2), ('q', 2), ('c', 1)):
        if k in s: out[k] = (f'r{w}', s[k][o])
    return {'y': {'t': [1, 0]}}, {**out, **{k: v for k, v in s.items() if k not in 'tkqc'}}


def whole(h, s, L, k, tx, ty):
    """An LBT3 tile's header and sections as compare_city.decode reads them, made what an LBT2 tile would hold: the trees in
    the page's order and every height put back."""
    if 'y' not in h: return h, s
    h = dict(h); y = h.pop('y'); s = dict(s); ox, oz = place(k, tx, ty)
    if 'tn' in s:
        n, x, z, d, th = (s.pop(j).astype('i8') for j in ('tn', 'tx', 'tz', 'ty', 'th')); st = np.repeat(np.arange(len(n)), n); at = np.r_[0, np.cumsum(n)[:-1]][st]; c = np.cumsum(x); x = c - (c[at] - x[at]) if len(x) else x
        q = np.argsort(s.pop('tr')) if 'tr' in s else shuffle(len(x)); s = {'t': np.column_stack([x - OFF, d >> 1 ^ -(d & 1), z + st * STRIP - OFF, th])[q].astype('i2'), **{j: v[q] if j in ('k', 'q', 'c') else v for j, v in s.items()}}
    for j, (step, up) in y.items(): p = s[j].copy(); p[:, 1] = (p[:, 1] + L.ground(p[:, 0].astype('i8') + ox, p[:, 2].astype('i8') + oz, step, up) + OFF) % 65536 - OFF; s[j] = p
    return h, s


def same(a, b):
    """Raises unless sections b draw what sections a draw."""
    def corners(s, m): p, a_, i = s[m + 'p'], s[m + 'a'], np.asarray(s[m + 'i'], 'i8').reshape(-1, 3); v = np.column_stack([np.ascontiguousarray(p).view('u1').reshape(len(p), 8), a_])[i].reshape(len(i), 36); return v[(v[:, :12] != v[:, 12:24]).any(1) & (v[:, 12:24] != v[:, 24:]).any(1) & (v[:, :12] != v[:, 24:]).any(1)]
    rows = lambda v: np.sort(np.ascontiguousarray(v).view(f'V{v.shape[1]}').reshape(-1))
    for m in 'bosw':
        if m + 'i' not in a: continue
        u = corners(a, m)
        if m + 'i' not in b and not len(u): continue
        v = corners(b, m); land_ = m == 'b' and len(u) == len(v)
        if land_: e = u[:, 8] != LAND; assert (rows(u) == rows(v)).all() and (u[e] == v[v[:, 8] != LAND]).all(), 'the land differs'
        else: assert np.array_equal(u, v), f'mesh {m} differs'
    if 't' in a and not SHUFFLE: assert all(np.array_equal(a[k], b[k]) for k in 'tkqc' if k in a) and {*a} == {*b}, 'the trees differ'
    elif 't' in a:
        f = lambda s: rows(np.column_stack([np.ascontiguousarray(s['t']).view('u1').reshape(-1, 8)] + [np.ascontiguousarray(s[k]).view('u1').reshape(len(s['t']), -1) for k in 'kqc' if k in s])); assert (f(a) == f(b)).all() and {*a} == {*b}, 'the trees differ'
    if 'l' in a: assert np.array_equal(a['l'], b['l']), 'the lamps differ'


def pack(path, h, s, L):
    """Writes a g, f or t tile's sections to path + '.gz' as LBT3 and reads them back to see that they are the same."""
    from compare_city import decode
    d, n = os.path.split(path); k = os.path.basename(d); tx, ty = (int(v) for v in n.split('.')[0].split('_'))
    y, out = tree_secs(s, L, tx, ty) if k == 't' else ground_secs(s, L, k, tx, ty); write(path, {**h, **y}, out)
    with open(path + '.gz', 'rb') as f: same(s, whole(*decode(f.read()), L, k, tx, ty)[1])


def tile(f):
    """Rewrites one packed tile, by way of a file beside it; the bytes it had and has."""
    from compare_city import decode
    with open(f, 'rb') as g: b = gzip.decompress(g.read())
    was = os.path.getsize(f)
    d, n = os.path.split(f); L = land(os.path.dirname(d)); h, s = decode(b)
    if b[:4] == b'LBT3':
        if not SHUFFLE or 'tr' not in s: return was, was
        h, s = whole(h, s, L, os.path.basename(d), *(int(v) for v in n.split('.')[0].split('_')))
    # written under its own name in a folder of the same kind, then moved over the old one, so a tile is never half written
    tmp = os.path.join(os.path.dirname(d), '.slim', os.path.basename(d)); os.makedirs(tmp, exist_ok=True); pack(os.path.join(tmp, n[:-3]), h, s, L); os.replace(os.path.join(tmp, n), f); return was, os.path.getsize(f)


if __name__ == '__main__':
    import glob, sys, codec
    from multiprocessing import get_context
    C = sys.argv[1].rstrip('/'); SHUFFLE = SHUFFLE or 'shuffle' in sys.argv[2:]; fs = [f for k in KINDS for f in sorted(glob.glob(f'{C}/{k}/*.gz'))]
    if land(C) is None: sys.exit(f'{C} has no meta.json or height.bin.gz')
    with get_context('fork').Pool() as p: r = np.array(p.map(tile, fs, 8))   # fork: the workers share the height grid read above
    for k in KINDS: v = r[[f.split('/')[-2] == k for f in fs]]; print(k, len(v), 'tiles', *(f'{x / 1e6:.2f}' for x in v.sum(0)), 'MB')
    for k in KINDS: d = f'{C}/.slim/{k}'; os.path.isdir(d) and os.rmdir(d)
    if os.path.isdir(C + '/.slim'): os.rmdir(C + '/.slim')
    codec.seal(C)
