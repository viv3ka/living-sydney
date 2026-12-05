"""Compare a baked city with another (a pinned release's tar, or a folder) and say what changed, file by file and section by
section, to show that a rebake changed only what it was meant to.

  python tools/bake/compare_city.py release/living-melbourne-city-e7f2015ecb.tar web/public/melbourne/city [report.json]

Either side may be a tar made by tools/pack-city.sh (its members under city/) or a baked city's folder. Files are compared
byte for byte; a gzipped file whose bytes differ is compared again unzipped, since gzip records when it was written (shore.py
writes a new time on every bake), and of meta.json the keys whose values differ are named. Where a tile's bytes differ, both are decoded (LBT2, tools/bake/codec.py) and compared section by section:
a mesh (sections p, a and i, with any prefix) as a multiset of triangles, each triangle its three vertices' rows in winding
order, so that the far building tiles (l/), whose parts are assembled in the order they finish, compare equal when only
their order differs; any other section as an exact array. In tree tiles (t/) the street lights (`l`) must be unchanged;
the trees (`t`, with `k`, `q` and `c`) are summarised: how many, how many are the city's own (a source in `q`), and whether
every tree the bake placed itself in the new tile was already in the old one.
"""
import collections, gzip, hashlib, io, json, os, struct, sys, tarfile
import numpy as np


def decode(b):
    """An LBT2 tile's header and sections, the inverse of codec.enc."""
    b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    if b[:4] != b'LBT2': raise ValueError('not an LBT2 tile')
    n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); o = 8 + n; s = {}
    for k, (off, cnt, t, w) in h.pop('s').items():
        p = o + off; dt = np.dtype('<' + t); rows = cnt // w
        if dt.kind == 'i' and dt.itemsize == 2:
            cols = []
            for j in range(w):
                lo = np.frombuffer(b, 'u1', rows, p + j * 2 * rows).astype('i8'); hi = np.frombuffer(b, 'u1', rows, p + j * 2 * rows + rows).astype('i8')
                z = lo | (hi << 8); cols.append((np.cumsum((z >> 1) ^ -(z & 1)) & 0xffff).astype('u2').view('i2'))
            a = np.column_stack(cols) if w > 1 else cols[0]
        elif dt == np.uint8:
            a = (np.cumsum(np.frombuffer(b, 'u1', cnt, p).reshape(w, rows).astype('i8'), axis=1) & 255).astype('u1').T
            a = a.reshape(-1) if w == 1 else a
        else:
            sz = dt.itemsize; z = np.zeros(cnt, 'u8')
            for q in range(sz): z |= np.frombuffer(b, 'u1', cnt, p + q * cnt).astype('u8') << np.uint64(8 * q)
            d = (z >> np.uint64(1)).astype('i8') ^ -(z & np.uint64(1)).astype('i8')
            a = (np.cumsum(d) & ((1 << (8 * sz)) - 1)).astype('u' + str(sz)).view(dt) if sz < 8 else np.cumsum(d).view(dt)
            a = a.reshape(-1, w) if w > 1 else a
        s[k] = a
    return h, s


def triangles(s, pre):
    """The multiset of a mesh's triangles: each its three vertices (position and attribute rows, as bytes) in winding order,
    started from the least, so that a triangle compares equal wherever it sits in the buffers."""
    p, a, i = s[pre + 'p'], s.get(pre + 'a'), s[pre + 'i']
    p = p.reshape(len(p), -1); a = a.reshape(len(p), -1) if a is not None else np.zeros((len(p), 0), 'u1')
    v = [p[j].tobytes() + a[j].tobytes() for j in range(len(p))]
    out = collections.Counter()
    for t in np.asarray(i, 'i8').reshape(-1, 3):
        r = [v[t[0]], v[t[1]], v[t[2]]]; m = r.index(min(r)); out[tuple(r[m:] + r[:m])] += 1
    return out


def same_tile(a, b):
    """'' when two tiles hold the same content, else what differs."""
    (ha, sa), (hb, sb) = decode(a), decode(b)
    if ha != hb: return 'header'
    if set(sa) != set(sb): return f'sections {sorted(sa)} and {sorted(sb)}'
    meshes = {k[:-1] for k in sa if k.endswith('i') and k[:-1] + 'p' in sa}
    for pre in sorted(meshes):
        if triangles(sa, pre) != triangles(sb, pre): return f'mesh {pre or "(none)"}'
    for k in sa:
        if k[:-1] in meshes and k[-1] in 'pai': continue
        if sa[k].shape != sb[k].shape or not np.array_equal(sa[k], sb[k]): return f'section {k}'
    return ''


def tree_tile(a, b):
    """What changed in one tree tile (old a, new b; either may be None)."""
    sa = decode(a)[1] if a else {}; sb = decode(b)[1] if b else {}
    la, lb = sa.get('l'), sb.get('l')
    lights = (la is None and lb is None) or (la is not None and lb is not None and np.array_equal(la, lb))
    ta = sa.get('t', np.zeros((0, 4), 'i2')).reshape(-1, 4); tb = sb.get('t', np.zeros((0, 4), 'i2')).reshape(-1, 4)
    q = sb.get('q', np.zeros(len(tb), 'u2')).astype('i8'); own = (q & 1023) > 0   # bits 0-9 source, 10-11 hsrc (tree_hook.py)
    old = collections.Counter(map(bytes, ta)); placed = collections.Counter(map(bytes, tb[~own]))
    hs = (q[own] >> 10) & 3
    return dict(lights_same=lights, old=len(ta), new=len(tb), city=int(own.sum()), placed=int((~own).sum()),
                placed_were_there=not (placed - old), dropped=sum((old - placed).values()),
                city_hsrc0=int((hs == 0).sum()), city_hsrc1=int((hs == 1).sum()), city_hsrc2=int((hs == 2).sum()),
                over=int(len(tb) >= 5200))


def files(src):
    """name -> bytes getter, for a pack-city tar (names under city/) or a baked city's folder."""
    if os.path.isdir(src):
        out = {}
        for d, _, fs in os.walk(src):
            for f in fs:
                path = os.path.join(d, f); out[os.path.relpath(path, src)] = (lambda path=path: open(path, 'rb').read())
        return out
    tf = tarfile.open(src); out = {}
    for m in tf.getmembers():
        if m.isfile() and m.name.startswith('city/'): out[m.name[5:]] = (lambda m=m: tf.extractfile(m).read())
    return out


def main(old_src, new_src, report=None):
    A, B = files(old_src), files(new_src)
    names = sorted(set(A) | set(B)); out = collections.defaultdict(list); trees = collections.Counter(); notes = []
    for n in names:
        a = A[n]() if n in A else None; b = B[n]() if n in B else None
        top = n.split('/')[0] if '/' in n else n
        if n.startswith('t/'):
            r = tree_tile(a, b)
            if not r['lights_same']: out['t: street lights changed'].append(n)
            if not r['placed_were_there']: out['t: a placed tree that was not there before'].append(n)
            trees.update(tiles=1, **{k: v for k, v in r.items() if not isinstance(v, bool)})
            if r['over']: out['t: at the cap'].append(n)
            out['t: same bytes' if a == b else 't: changed' if a and b else 't: new' if b else 't: gone'].append(n)
            continue
        if a == b: out[f'{top}: same bytes'].append(n); continue
        if a is None or b is None: out[f'{top}: only in the {"new" if a is None else "old"}'].append(n); continue
        if n == 'meta.json':
            ma, mb = json.loads(a), json.loads(b)
            keys = sorted(k for k in set(ma) | set(mb) if k != 'tiles' and ma.get(k) != mb.get(k))
            ta, tb = ({k: {tuple(x) for x in v} for k, v in m.get('tiles', {}).items()} for m in (ma, mb))   # listed as they finish
            tiles = {k: dict(added=len(tb.get(k, set()) - ta.get(k, set())), gone=len(ta.get(k, set()) - tb.get(k, set())))
                     for k in sorted(set(ta) | set(tb)) if ta.get(k) != tb.get(k)}
            notes.append({'meta.json keys that differ': keys, 'meta.json tile lists that differ': tiles})
        if n.endswith('.gz') and top in 'gfbml' and len(top) == 1:
            why = same_tile(a, b)
            out[f'{top}: same content, other order' if not why else f'{top}: different ({why.split()[0]})'].append(n)
            continue
        if n.endswith('.gz') and gzip.decompress(a) == gzip.decompress(b):
            out[f'{top}: same content, other gzip header'].append(n); continue   # gzip keeps the time it was written
        out[f'{top}: different bytes'].append(n)
    summary = {k: len(v) for k, v in sorted(out.items())}
    res = dict(old=old_src, new=new_src, summary=summary, trees=dict(trees), notes=notes,
               differ={k: v[:40] for k, v in out.items() if 'same' not in k and not k.startswith('t: changed')})
    print(json.dumps(res, indent=1))
    if report: json.dump(dict(res, all={k: v for k, v in out.items()}), open(report, 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:4])
