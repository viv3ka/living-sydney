"""Building meshes with each vertex once, the picture unchanged to the pixel (docs/performance/B-bake.md).

The bake writes a building's walls and its roof with a vertex each where they meet, and a hand-built model's solids with every
corner their own. The building shader reads a vertex's twelve bytes (position, height above the ground, style, chance, height
and tint) and takes its normals from the screen, so two vertices of the same twelve bytes are one vertex. Every triangle keeps
its place and the order of its corners; only one with two corners at one vertex, which covers nothing, goes.

With BAKE_SLIM=1 codec.py does this to every building tile (b, m and l) as it packs a city. Run directly, it does the same to a city packed
before, in place, and gives it its new version:  weld.py web/public/<id>/city [order]

`order` (BAKE_ORDER=1 beside BAKE_SLIM=1 for a bake) also puts the triangles of dense models in an order the GPU's vertex cache likes. That is an
option because it changes the picture, by about a hundred pixels in a million and a half: where two faces come to one depth, the
later one drawn is seen (the depth test is less-or-equal), and no other order keeps every such tie. Triangles change places
only within a run of one style, chance, height and tint, in runs of DENSE or more: an extruded footprint is near the best order
as it is, and a new order costs the tile bytes, since its regular indices are what packs well.
"""
import os
import numpy as np

KINDS = 'bml'
DENSE = 256       # triangles in a run worth ordering
CACHE = 16        # vertices the order is made for; larger caches gain too
ORDER = os.environ.get('BAKE_ORDER') == '1'


def join(p, a, i):
    """Points, attributes and triangles with one vertex for each distinct twelve bytes, in the order they first came, and
    without the triangles that close up or the vertices nothing uses."""
    k = np.empty((len(p), 12), 'u1'); k[:, :8] = np.ascontiguousarray(p).view('u1').reshape(-1, 8); k[:, 8:] = a
    _, first, inv = np.unique(np.ascontiguousarray(k).view('V12').reshape(-1), return_index=True, return_inverse=True)
    t = first[inv.reshape(-1)][np.asarray(i, 'i8').reshape(-1)].reshape(-1, 3)
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    used = np.zeros(len(p), bool); used[t] = True; return p[used], a[used], (np.cumsum(used) - 1)[t]


def runs(a, t):
    """Where runs of triangles of one style, chance, height and tint begin, and the end of the last."""
    k = np.ascontiguousarray(a).view('u4').reshape(-1)[t[:, 0]]; return np.r_[0, np.flatnonzero(k[1:] != k[:-1]) + 1, len(t)]


def misses(t, k=CACHE):
    """Vertices a first-in first-out cache of k has the GPU work out again to draw triangles t."""
    at = {}; n = 0
    for v in t.reshape(-1).tolist():
        if n - at.get(v, -k - 1) >= k: at[v] = n; n += 1
    return n


def order(t, k=CACHE):
    """The triangles in Tipsify's order (Sander, Nehab and Barczak, 2007): fan round a vertex, then go on from one still in the cache."""
    u, inv = np.unique(t, return_inverse=True); inv = inv.reshape(-1); n = len(u); live = np.bincount(inv, minlength=n)
    start = np.r_[0, np.cumsum(live)].tolist(); of = (np.argsort(inv, kind='stable') // 3).tolist(); live = live.tolist(); T = inv.reshape(-1, 3).tolist()
    seen = [0] * n; done = [False] * len(T); out = []; dead = []; time = k + 1; at = 0; v = 0
    while v >= 0:
        near = []
        for f in of[start[v]:start[v + 1]]:
            if done[f]: continue
            done[f] = True; out.append(f)
            for c in T[f]:
                dead.append(c); near.append(c); live[c] -= 1
                if time - seen[c] > k: seen[c] = time; time += 1
        v = -1; best = -1
        for c in near:
            if live[c] > 0:
                age = time - seen[c]; q = age if age + 2 * live[c] <= k else 0
                if q > best: best = q; v = c
        while v < 0 and dead:
            c = dead.pop()
            if live[c] > 0: v = c
        while v < 0 and at < n:
            if live[at] > 0: v = at
            at += 1
    return t[out]


def ordered(a, t, dense=DENSE):
    """The triangles with every run of `dense` or more in the cache's order, where that spares it work."""
    t = t.copy(); r = runs(a, t)
    for s, e in zip(r[:-1], r[1:]):
        if e - s < dense: continue
        q = order(t[s:e])
        if misses(q) < misses(t[s:e]): t[s:e] = q
    return t


def secs(s, order=None):
    """A building tile's sections, joined, and ordered where asked; whatever else it holds stays as it is."""
    if 'i' not in s or not len(s['i']): return s
    p, a, t = join(s['p'], s['a'], s['i']); t = ordered(a, t) if (ORDER if order is None else order) else t
    return {**s, 'p': p, 'a': a, 'i': t.reshape(-1).astype('<u2' if len(p) < 65536 else '<u4')}


def tile(f, order=None):
    """Joins one packed tile; the bytes it saves (fewer than none where its indices pack worse)."""
    import codec
    from compare_city import decode
    h, s = decode(open(f, 'rb').read()); was = os.path.getsize(f); codec.write(f[:-3], h, secs(s, order)); return was - os.path.getsize(f)


if __name__ == '__main__':
    import glob, sys, codec
    from multiprocessing import Pool
    C = sys.argv[1].rstrip('/'); fs = [f for k in KINDS for f in glob.glob(f'{C}/{k}/*.gz')]
    with Pool() as p: d = p.starmap(tile, [(f, 'order' in sys.argv[2:] or None) for f in fs], 8)
    print('joined', len(fs), 'building tiles;', -sum(d), 'more bytes packed'); codec.seal(C)
