"""The level beyond the far tiles, for views of a whole region (docs/performance/D-detail.md). Additive: no tile is changed, and a page
or a city without it draws as before.   region.py web/public/<id>/city     (BAKE_REGION=1 for a bake)

From the far tiles of a packed city, whatever their version, it makes
  region.bin   what the ground is, a cell of the height grid (31.25 m) at a time: the two materials that most of it is, their shares,
               and how much of it is land rather than water. The page lays it over a coarse mesh of the land (web/src/engine/region.ts).
  r/x_y.bin    for each 16 km square, the far tiles' inland water and buildings, each kind in one piece. Every triangle is kept, its corners
               to a quarter of a metre across and, as before, a sixteenth in height.
Each cell is judged by 16 points, by what a far tile draws there: its overlays over its land in their order, and water where that is higher.
"""
import functools, glob, gzip, os, struct, sys
import numpy as np
import codec, slim, weld
from compare_city import decode

FAR = 4000; SIDE = 4                  # a far tile, metres; far tiles along a square's side
UNIT = 125; N = 512; PER = 4          # points are 125 sixteenths of a metre apart: 512 across a far tile, 4 across a cell
NONE = 255
TALL_STYLE, TALL_FROM = 64, 200       # web/src/engine/tall.ts


def under(p, t):
    """(triangle, point) for every one of the tile's N x N points that lies in a triangle, in the triangles' order; row 0 is the north."""
    q = 2 * (p[:, [0, 2]].astype('i8') + FAR * 8)[t]; lo, hi = q.min(1), q.max(1)   # half sixteenths from the tile's north-west corner; point k is at (2k+1)*125
    a = np.maximum(-((UNIT - lo) // (2 * UNIT)), 0); b = np.minimum((hi - UNIT) // (2 * UNIT), N - 1); n = np.maximum(b - a + 1, 0); m = n[:, 0] * n[:, 1]; k = np.repeat(np.arange(len(t)), m)
    if not len(k): return k, k
    i = np.arange(len(k)) - np.repeat(np.cumsum(m) - m, m); c, r = a[k, 0] + i % n[k, 0], a[k, 1] + i // n[k, 0]; x, z = (2 * c + 1) * UNIT, (2 * r + 1) * UNIT; q = q[k]
    e = [(q[:, v, 0] - q[:, u, 0]) * (z - q[:, u, 1]) - (q[:, v, 1] - q[:, u, 1]) * (x - q[:, u, 0]) for u, v in ((0, 1), (1, 2), (2, 0))]
    ok = ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0)); return k[ok], (r * N + c)[ok]


def ground(s, L, tx, ty):
    """What a far tile draws at each of its points: a material, or NONE for water and for no land."""
    out = np.full(N * N, NONE, 'u1')
    for p, a, i in (('bp', 'ba', 'bi'), ('op', 'oa', 'oi')):
        if p not in s: continue
        t = s[i].astype('i8').reshape(-1, 3); k, at = under(s[p], t); out[at] = s[a][t[k, 0], 0]   # the last to be laid is the one seen
    if 'wp' in s:
        t = s['wi'].astype('i8').reshape(-1, 3); k, at = under(s['wp'], t); cx, cz = slim.place('f', tx, ty); x, z = (at % N) * UNIT + UNIT // 2 - FAR * 8 + cx, (at // N) * UNIT + UNIT // 2 - FAR * 8 + cz
        h = s['wp'][:, 1].astype('f8')[t].mean(1)[k]; out[at[h >= L.ground(x, z, 4, False)]] = NONE
    return out.reshape(N, N)


def shares(v):
    """(first, second, how, land) for cells of PER x PER points: the two commonest materials, (n1 - 1) * 9 + n2 of their points, and the points on land."""
    h, w = v.shape[0] // PER, v.shape[1] // PER; v = v.reshape(h, PER, w, PER).transpose(0, 2, 1, 3).reshape(h * w, -1); land = (v != NONE).sum(1).astype('u1')
    n = np.zeros((h * w, int(v[v != NONE].max(initial=0)) + 1), 'u1')
    for m in range(n.shape[1]): n[:, m] = (v == m).sum(1)
    r = np.arange(h * w); a = n.argmax(1); n1 = n[r, a].copy(); n[r, a] = 0; b = n.argmax(1); n2 = n[r, b]; b = np.where(n2 > 0, b, a)
    return np.stack([np.where(land > 0, a, 0), np.where(land > 0, b, 0), np.where(land > 0, (n1.astype('i4') - 1) * 9 + n2, 0), land]).astype('u1').reshape(4, h, w)


def tall(p, a):
    """tall.ts markTall for one far tile: a tower over 255 m keeps its height in the byte that says so."""
    a = a.copy(); m = (a[:, 2] == 255) & (a[:, 0] < TALL_STYLE) & ((a[:, 3] < 15) | ((a[:, 3] > 21) & (a[:, 3] != 23)))
    if not m.any(): return a
    _, k = np.unique(a[m][:, [0, 1, 3]], axis=0, return_inverse=True); k = k.reshape(-1); top = np.zeros(k.max() + 1); np.maximum.at(top, k, p[m, 3]); h = np.floor(top / 8 + .5)[k]; at = np.flatnonzero(m)[h > 255]
    a[at, 0] += TALL_STYLE; a[at, 2] = np.minimum(255, h[h > 255] - TALL_FROM); return a


def coarse(p, dx, dz):
    """Corners a quarter of a metre apart across, about the square's centre, from a far tile's whose centre lies dx, dz metres from it."""
    q = p.astype('i8').copy(); q[:, 0] = np.floor(q[:, 0] / 4 + .5) + dx * 4; q[:, 2] = np.floor(q[:, 2] / 4 + .5) + dz * 4
    if np.abs(q).max() > 32767: raise ValueError('a far tile reaches too far past its square')
    return q.astype('<i2')


@functools.lru_cache(1)
def city(C): L = slim.land(C); return L


def read(C, k, tx, ty):
    f = f'{C}/{k}/{tx}_{ty}.bin.gz'
    if not os.path.exists(f): return None
    with open(f, 'rb') as g: h, s = decode(g.read())
    return slim.whole(h, s, city(C), k, tx, ty)[1] if k == 'f' else s


def square(job):
    """One square's file, and the points of its far tiles."""
    C, rx, ry = job; W, B, points = [], [], []
    for ty in range(ry * SIDE, ry * SIDE + SIDE):
        for tx in range(rx * SIDE, rx * SIDE + SIDE):
            dx, dz = (tx - rx * SIDE) * FAR + FAR // 2 - SIDE * FAR // 2, -((ty - ry * SIDE) * FAR + FAR // 2 - SIDE * FAR // 2)
            f = read(C, 'f', tx, ty)
            if f:
                points.append((tx, ty, ground(f, city(C), tx, ty)))
                if 'wp' in f and len(f['wi']): W.append((coarse(f['wp'], dx, dz), np.zeros((len(f['wp']), 4), 'u1'), f['wi'].astype('i8')))
            l = read(C, 'l', tx, ty)
            if l and len(l['i']): B.append((coarse(l['p'], dx, dz), tall(l['p'], l['a']), l['i'].astype('i8')))
    out = {}
    for X, names in ((W, ('wp', None, 'wi')), (B, ('p', 'a', 'i'))):
        if not X: continue
        at = np.cumsum([0] + [len(p) for p, _, _ in X]); p, a, t = weld.join(np.concatenate([p for p, _, _ in X]), np.concatenate([a for _, a, _ in X]), np.concatenate([i + o for (_, _, i), o in zip(X, at)]))
        out[names[0]] = p; out[names[2]] = t.reshape(-1).astype('<u2' if len(p) < 65536 else '<u4')
        if names[1]: out[names[1]] = a
    if points: codec.write(f'{C}/r/{rx}_{ry}.bin', {}, out)
    return (rx, ry) if points else None, points


def make(C):
    """Writes a packed city's region level; its squares, for meta.json's tiles.r. codec.seal wants doing after."""
    import json; from multiprocessing import get_context
    with open(C + '/meta.json') as f: m = json.load(f)
    if city(C) is None: raise SystemExit(f'{C} has no meta.json or height.bin.gz')
    os.makedirs(C + '/r', exist_ok=True); w, h = m['gw'] - 1, m['gh'] - 1; V = np.full((h * PER, w * PER), NONE, 'u1'); cell = m['cell']; done = []
    jobs = sorted({(x // SIDE, y // SIDE) for k in 'fl' for x, y in m['tiles'][k]})
    with get_context('fork').Pool() as p:
        for r, points in p.imap_unordered(square, [(C, *j) for j in jobs]):
            if r: done.append(r)
            for tx, ty, v in points:
                c, n = round((tx * FAR - m['gx0']) / cell) * PER, V.shape[0] - round(((ty + 1) * FAR - m['gn0']) / cell) * PER   # the tile's west and north edges
                c0, r0, c1, r1 = max(c, 0), max(n, 0), min(c + N, V.shape[1]), min(n + N, V.shape[0]); V[r0:r1, c0:c1] = v[r0 - n:r1 - n, c0 - c:c1 - c]
        rows = 128; S = np.concatenate(p.map(shares, [V[i:i + rows * PER] for i in range(0, V.shape[0], rows * PER)]), axis=1)
    with open(C + '/region.bin.gz', 'wb') as f: f.write(gzip.compress(struct.pack('<4sII', b'LBR1', w, h) + S.tobytes(), 9, mtime=0))
    for f in glob.glob(C + '/r/*.gz'):
        if tuple(int(v) for v in os.path.basename(f).split('.')[0].split('_')) not in done: os.remove(f)   # a square the city no longer has
    m['tiles']['r'] = sorted(done)
    with open(C + '/meta.json', 'w') as f: json.dump(m, f, separators=(',', ':'))
    kb = lambda fs: sum(os.path.getsize(f) for f in fs) / 1e3; print(f"region: {len(done)} squares {kb(glob.glob(C + '/r/*.gz')):.0f} kB, the ground's map {w}x{h} {kb([C + '/region.bin.gz']):.0f} kB")


if __name__ == '__main__': make(sys.argv[1].rstrip('/')); codec.seal(sys.argv[1].rstrip('/'))
