"""Tile codec LBT2: per-component delta + zigzag + byte planes, then gzip. Same section sizes as raw, decoded in place by the client.
Run directly to convert a city baked with the old raw format:  codec.py web/public/<id>/city
BAKE_SLIM=1 also joins its buildings' vertices (weld.py) and packs its ground and trees as LBT3 (slim.py), as those two run on
a packed city do; only a page that reads LBT3 can show such a city. Without it a city packs as it always has."""
import struct, json, gzip, zlib, glob, hashlib, os, numpy as np
import weld, slim
SLIM = os.environ.get('BAKE_SLIM') == '1'
REGION = os.environ.get('BAKE_REGION') == '1'   # also the level for views of a whole region (region.py)
def enc(a):
    if a.dtype.kind == 'i' and a.dtype.itemsize == 2:
        a = a.reshape(len(a), -1) if a.ndim > 1 else a.reshape(-1, 1); out = []
        for j in range(a.shape[1]):
            d = np.diff(a[:, j].astype('i4'), prepend=0).astype('i2').astype('i4'); z = (((d << 1) ^ (d >> 31)) & 0xffff).astype('<u2'); out += [(z & 255).astype('u1').tobytes(), (z >> 8).astype('u1').tobytes()]
        return b''.join(out)
    if a.dtype == np.uint8:
        a = a.reshape(len(a), -1); return np.diff(a.astype('i2'), axis=0, prepend=np.zeros((1, a.shape[1]), 'i2')).astype('u1').T.tobytes()
    w = a.dtype.itemsize; d = np.diff(a.reshape(-1).astype('i8'), prepend=0)
    if w == 2: d = ((d + 32768) % 65536) - 32768
    z = ((d << 1) ^ (d >> 63)).astype('u8') & ((1 << (8 * w)) - 1); return b''.join(((z >> (8 * k)) & 255).astype('u1').tobytes() for k in range(w))
def write(path, head, secs):
    body = b''; tab = {}
    for k, a in secs.items():
        if a is None: continue
        b = enc(np.ascontiguousarray(a)); tab[k] = [len(body), int(a.size), a.dtype.str[1:], int(a.shape[-1]) if a.ndim > 1 else 1]; body += b + b'\0' * (-len(b) % 4)
    h = json.dumps({**head, 's': tab}, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    with open(path + '.gz', 'wb') as f: f.write(gzip.compress(struct.pack('<4sI', b'LBT2', len(h)) + h + body, 9, mtime=0))
def height(path, a): open(path, 'wb').write(gzip.compress(b'LBH2' + b''.join(enc(np.diff(a.astype('i4'), axis=1, prepend=0).astype('i2').reshape(-1, 1)) for _ in (0,)), 9, mtime=0))
def tile_lists(tiles):
    """meta.json's tile lists, each layer's tiles west to east and, within a column, south to north: the bake's pool lists
    them as they finish, so two bakes of the same inputs would otherwise list them in different orders."""
    return {k: sorted([int(x), int(y)] for x, y in v) for k, v in tiles.items()}
def raw(b):
    """The head and sections of a tile as bake.py writes it (LBT1), before main() below packs the city."""
    if b[:4] != b'LBT1': raise ValueError(f'not a raw tile: {b[:4]}')
    n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); s = {}
    for k, (o, c, t, w) in h.pop('s').items(): a = np.frombuffer(b, '<' + t, c, 8 + n + o); s[k] = a.reshape(-1, w) if w > 1 else a
    return h, s
def structure(b):
    """A ground tile's bridges and viaducts as (points, triangles), from a tile raw or packed; None where it has none. The bake
    lays its routes on them before it packs the tiles, and shapes.py run on a finished city finds them packed."""
    if b[:4] == b'LBT1':
        s = raw(b)[1]; return (s['sp'].astype('i4'), s['si'].astype('i8').reshape(-1, 3)) if 'sp' in s and 'si' in s else None
    if b[:4] not in (b'LBT2', b'LBT3'): raise ValueError(f'not a tile: {b[:4]}')   # LBT3 (slim.py) keeps its bridges as LBT2 does
    k = int.from_bytes(b[4:8], 'little'); s = json.loads(b[8:8 + k])['s']; o = 8 + k
    if 'sp' not in s or 'si' not in s: return None
    def z(off, cnt, w): v = sum(np.frombuffer(b, 'u1', cnt, o + off + q * cnt).astype('i8') << (8 * q) for q in range(w)); return np.cumsum((v >> 1) ^ -(v & 1))
    off, cnt, _, c = s['sp']; r = cnt // c; p = np.column_stack([z(off + j * 2 * r, r, 2).astype('i2') for j in range(c)]).astype('i4')
    off, cnt, t, _ = s['si']; w = int(t[1]); return p, (z(off, cnt, w) & ((1 << (8 * w)) - 1)).reshape(-1, 3)
def convert(f):
    b = gzip.open(f).read()
    if b[:4] in (b'LBT2', b'LBT3'): return 0
    h, s = raw(b)
    if not SLIM: write(f[:-3], h, s); return 1
    d = os.path.dirname(f); k = os.path.basename(d); L = slim.land(os.path.dirname(d)) if k in slim.KINDS else None
    if L: slim.pack(f[:-3], h, s, L); return 1   # ground and trees: what the page can work out left out
    if k in weld.KINDS: s = weld.secs(s)   # buildings: each vertex once
    write(f[:-3], h, s); return 1
def seal(C):
    """Gives a packed city its version, from what its files hold, and the zipped forms of its JSON."""
    fs = [f for k in 'gfbmltpr' for f in glob.glob(f'{C}/{k}/*.gz')] + glob.glob(f'{C}/region.bin.gz'); m = json.load(open(C + '/meta.json')); raw = gzip.open(C + '/height.bin.gz').read()
    if raw[:4] != b'LBH2': height(C + '/height.bin.gz', np.frombuffer(raw, '<i2').reshape(m['gh'], m['gw']))
    H = hashlib.sha256()
    extra = [f for f in ('trees.json', 'stations.json', 'corridors.json', 'cuts.bin.gz') if os.path.exists(f'{C}/{f}')]   # a city that hands the bake its trees (tree_hook.py); the stations' nodes, the corridors' places (paths.py)
    for f in sorted(fs) + [C + '/height.bin.gz', C + '/shore.bin.gz', C + '/shapes.json', C + '/places.json'] + [f'{C}/{f}' for f in extra]: H.update(open(f, 'rb').read())
    m['v'] = H.hexdigest()[:10]; parts = [f for f in [C + '/height4.bin.gz'] + sorted(glob.glob(C + '/h/*.gz')) if os.path.exists(f)]   # the heights in parts (heights.py), where a city has them
    if parts:
        H = hashlib.sha256(m['v'].encode())
        for f in parts: H.update(open(f, 'rb').read())
        m['v'] = H.hexdigest()[:10]
    m['tiles'] = tile_lists(m['tiles']); json.dump(m, open(C + '/meta.json', 'w'), separators=(',', ':'))
    for f in ['meta.json', 'places.json', 'shapes.json'] + [f for f in extra if f.endswith('.json')]: open(f'{C}/{f}.gz', 'wb').write(gzip.compress(open(f'{C}/{f}', 'rb').read(), 9, mtime=0))
    print('city version', m['v'])
if __name__ == '__main__':
    import sys; from multiprocessing import Pool
    C = sys.argv[1]; fs = [f for k in 'gfbmltp' for f in glob.glob(f'{C}/{k}/*.gz')]
    with Pool() as p: print('converted', sum(p.imap_unordered(convert, fs, 32)), 'of', len(fs))
    if REGION: import region; region.make(C)
    seal(C)
