"""The land's heights in parts, so that the page need not wait for all of them (docs/performance/L-loading.md, `coarseLand`).
Run on a packed city, after any other step (slim.py, region.py):  heights.py web/public/<id>/city

Writes, beside height.bin, which stays as it is:
  height4.bin     every fourth height each way, in height.bin's own form. A far tile's ground is drawn on just these, so with them it
                  comes out to the bit.
  h/<x>_<y>.bin   all the heights of one 4 km square (a far tile's, by its numbers), its edges among them, cut at the edge of the
                  grid: what the near tiles of that square stand on.
meta.json says "heights": 4, and the city gets a new version. A page or a server from before reads such a city as it did.
"""
import glob, gzip, hashlib, json, os, shutil, sys
import numpy as np
import codec, slim

EVERY = 4
SQUARE = 4000


def squares(m):
    """Each 4 km square that lies on the grid: its numbers, and its first and last column and row there, south row first."""
    def spans(o, n):
        a = round(SQUARE / m['cell'])
        for t in range(int(o // SQUARE), int((o + (n - 1) * m['cell']) // SQUARE) + 1):
            i = round((t * SQUARE - o) / m['cell']); lo, hi = max(i, 0), min(i + a, n - 1)
            if hi > lo: yield t, lo, hi
    return [(x, y, c0, c1, r0, r1) for y, r0, r1 in spans(m['gn0'], m['gh']) for x, c0, c1 in spans(m['gx0'], m['gw'])]


def make(C):
    with open(C + '/meta.json') as f: m = json.load(f)
    w, h = m['gw'], m['gh']
    if (w - 1) % EVERY or (h - 1) % EVERY or m['gx0'] % (m['cell'] * EVERY) or m['gn0'] % (m['cell'] * EVERY): raise SystemExit(f'the height grid, {w} by {h}, is not a whole number of {EVERY}s')
    with gzip.open(C + '/height.bin.gz') as f: H = slim.Land(m, f.read()).H.astype('i2')
    shutil.rmtree(C + '/h', ignore_errors=True); os.makedirs(C + '/h')
    codec.height(C + '/height4.bin.gz', H[::EVERY, ::EVERY])
    for x, y, c0, c1, r0, r1 in squares(m): codec.height(f'{C}/h/{x}_{y}.bin.gz', H[r0:r1 + 1, c0:c1 + 1])
    m['heights'] = EVERY
    with open(C + '/meta.json', 'w') as f: json.dump(m, f, separators=(',', ':'))
    codec.seal(C)
    # seal knows nothing of these files: they go into the version here, for meta.json has changed and browsers keep it by its version
    with open(C + '/meta.json') as f: m = json.load(f)
    V = hashlib.sha256(m['v'].encode()); fs = sorted(glob.glob(C + '/h/*.gz'))
    for p in [C + '/height4.bin.gz'] + fs:
        with open(p, 'rb') as f: V.update(f.read())
    m['v'] = V.hexdigest()[:10]
    with open(C + '/meta.json', 'w') as f: json.dump(m, f, separators=(',', ':'))
    with open(C + '/meta.json', 'rb') as f, open(C + '/meta.json.gz', 'wb') as g: g.write(gzip.compress(f.read(), 9, mtime=0))
    kb = lambda fs: sum(os.path.getsize(f) for f in fs) / 1e3
    print(f"heights: every {EVERY}th {kb([C + '/height4.bin.gz']):.0f} kB, {len(fs)} squares {kb(fs):.0f} kB, all of them {kb([C + '/height.bin.gz']):.0f} kB; city version {m['v']}")


if __name__ == '__main__': make(sys.argv[1].rstrip('/'))
