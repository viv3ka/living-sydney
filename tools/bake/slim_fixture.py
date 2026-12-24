"""Makes tests/fixtures/slim: a hand-made height grid with one ground, far ground and tree tile on it, each packed as LBT2 (old/) and as
LBT3 (new/, and shuffled/ for the trees), for the page's decoder to be held against slim.py.  .geo/venv/bin/python tools/bake/slim_fixture.py"""
import json, os, sys
import numpy as np
import codec, slim
from conform import conform, tri

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tests', 'fixtures', 'slim'); N = 129


def make(out):
    r = np.random.default_rng(5); H = np.round(np.cumsum(np.cumsum(r.normal(0, .25, (N, N)), 0), 1) * 16 / 4) / 16 - 3   # hills, and some of it under the sea
    meta = dict(gx0=0, gn0=0, gw=N, gh=N, cell=31.25); os.makedirs(out, exist_ok=True)
    with open(out + '/meta.json', 'w') as f: json.dump(meta, f)
    codec.height(out + '/height.bin.gz', np.round(H * 16).astype('<i2')); slim.land.cache_clear(); L = slim.land(out)
    for k, step, S in (('g', 1, 1000), ('f', 4, 4000)):
        cell = 31.25 * step; G = H[::step, ::step]; z = lambda x, n: tri(G, cell, 0, 0, x, n); m = S // 2; s = {}
        q = lambda V: np.column_stack([np.round((V[:, 0] - m) * 16), np.round(V[:, 2] * 16), np.round(-(V[:, 1] - m) * 16), V[:, 3]]).astype('<i2')
        e, w = np.meshgrid(np.arange(32), np.arange(32)); e, w = e.reshape(-1), w.reshape(-1); o = r.permutation(1024); e, w = e[o], w[o]   # the land's cells, scattered, each with corners of its own
        x = (np.stack([e, e + 1, e, e + 1], 1) * cell).reshape(-1); n = (np.stack([w, w, w + 1, w + 1], 1) * cell).reshape(-1)
        s['bp'] = q(np.column_stack([x, n, z(x, n), 0 * x])); s['ba'] = np.tile(np.array([0, 128, 0, 0], 'u1'), (4096, 1)); s['bi'] = (np.arange(1024)[:, None] * 4 + [0, 1, 2, 1, 3, 2]).reshape(-1).astype('<u2')
        V = np.column_stack([r.uniform(0, S, (60, 2)), np.zeros(60), r.uniform(0, 900, 60)]); A = r.integers(0, 40, (20, 4)).astype('u1').repeat(3, 0); A[:, 1] = r.integers(0, 256, 60)
        V, A, I = conform(V, A, np.arange(60), cell, 0, 0, z); s['op'], s['oa'], s['oi'] = q(V), A, I.astype('<u2')
        if k == 'g': s['sp'] = s['op'][:9].copy(); s['sp'][:, 1] += 77; s['sa'] = s['oa'][:9]; s['si'] = np.arange(9).astype('<u2')
        tile(out, k, s, L)
    n = 700; x, y = r.uniform(0, 1000, n), r.uniform(0, 1000, n); t = np.column_stack([np.round((x - 500) * 16), np.round(tri(H, 31.25, 0, 0, x, y) * 16), np.round(-(y - 500) * 16), r.integers(30, 340, n)]).astype('<i2')
    tile(out, 't', {'t': t, 'k': r.integers(0, 900, n).astype('<u2'), 'q': r.integers(0, 65536, n).astype('<u2'), 'c': r.integers(0, 40, n).astype('u1'), 'l': t[:5].copy()}, L)


def tile(out, k, s, L):
    for d in ('old', 'new') + (('shuffled',) if k == 't' else ()):
        os.makedirs(f'{out}/{d}/{k}', exist_ok=True); f = f'{out}/{d}/{k}/0_0.bin'; slim.SHUFFLE = d == 'shuffled'
        codec.write(f, {}, s) if d == 'old' else slim.pack(f, {}, s, L)
    slim.SHUFFLE = False


if __name__ == '__main__': make(sys.argv[1] if len(sys.argv) > 1 else OUT)
