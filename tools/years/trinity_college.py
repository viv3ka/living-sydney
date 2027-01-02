"""Trinity College, Parkville, through the years: every building it has put up, altered and taken down since 1872, from the map's own models.

`pieces(level)` gives (vertices, faces, (tint, r, g, b), from, to, rises), as melbourne_station.py does. The states are those of
tools/bake/cities/trinity/<building>_past.py, whose files say what each rests on, and last of all today's building. The states of
one building are drawn by one function, so what stood through a change is the same triangles in both: each triangle is kept once, with the years it stood.

What is new rises from the ground over the year before; what changes on a building already there (a window, creeper, a door) changes at once.
level: None for the whole model, 'mid' for the form the map draws from two kilometres (tools/bake/lod.py).
"""
import importlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import lod

BASE = 42.0                                 # the lawn, m AHD: what goes up goes up from here
BUILDINGS = 'leeper bishops hall clarkes ryall chapel behan lodges summer_house gateway jeopardy cowan evan_burge gourlay'.split()
SINCE = {'gateway': 2016, 'ryall': 2020, 'gourlay': 2007}      # when today's building was finished, where its plot stood empty before or nothing is drawn there
CELL = 1.5                                  # metres: how finely one state's ground plan is compared with the next's


def states(name):
    """[(from, to, models)], oldest first, today's last with to = 0."""
    past = importlib.import_module(f'cities.trinity.{name}_past').PAST; now = getattr(importlib.import_module(f'cities.trinity.{name}'), name)
    return [(y0, y1, f()) for y0, y1, f, _ in past] + [(SINCE.get(name) or past[-1][1], 0, now())]


def triangles(models, level, paints):
    """The triangles of one state to a millimetre, (n, 3, 3), and the number of each one's paint."""
    T, P = [], []
    for _, _, v, f, _, tint, *c in models:
        if level: v, f = lod.level(v, f, *lod.LEVELS[level])
        if len(f): T.append(np.round(np.asarray(v, 'f8')[np.asarray(f).reshape(-1, 3)] * 1000).astype('i8')); P.append(np.full(len(f), paints.setdefault((int(tint), *(int(q) for q in c[0])), len(paints))))
    return np.concatenate(T), np.concatenate(P)


def plan(t): return np.unique(np.floor(t.mean(1)[:, :2] / 1000 / CELL).astype('i8') @ np.array([1 << 24, 1]))


def building(name, level, paints, S=None):
    """A building's lots, from its states as `states` gives them, or from the S given (melbourne_ngv.py)."""
    S = S or states(name); got = [triangles(m, level, paints) for *_, m in S]; n = [len(t) for t, _ in got]; T = np.concatenate([t for t, _ in got]); P = np.concatenate([p for _, p in got]); of = np.repeat(np.arange(len(S)), n)
    o = np.lexsort((T[..., 2], T[..., 1], T[..., 0]), axis=1); key = np.column_stack([np.take_along_axis(T, o[..., None], 1).reshape(len(T), 9), P])
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); up = np.zeros((len(first), len(S)), bool); up[inv.reshape(-1), of] = True
    bits = up @ (1 << np.arange(len(S))); out = []
    for b in np.unique(bits):
        on = [i for i in range(len(S)) if b >> i & 1]; runs, a = [], on[0]                      # unbroken spells: states that follow one another without a gap
        for i, j in zip(on, on[1:] + [None]):
            if j != i + 1 or S[i][1] != S[j][0]: runs.append((a, i)); a = j
        for a, z in runs:
            who = first[bits == b]; before = plan(got[a - 1][0]) if a and S[a - 1][1] == S[a][0] else None
            for p in np.unique(P[who]):
                t = T[who[P[who] == p]]; v, f = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True); f = f.reshape(-1, 3)
                _, lab = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v), len(v))), directed=False); lab = lab[f[:, 0]]
                if before is None: new = np.ones(len(f), bool)
                else:
                    c = np.floor(t.mean(1)[:, :2] / 1000 / CELL).astype('i8') @ np.array([1 << 24, 1]); bare = ~np.isin(c, before); k = lab.max() + 1
                    new = (np.bincount(lab, bare, k) > .6 * np.bincount(lab, minlength=k))[lab]           # a solid stands on ground that was bare
                for rises in (True, False):
                    q = f[new == rises]
                    if len(q): used, q = np.unique(q, return_inverse=True); out.append((v[used] / 1000, q.reshape(-1, 3), p, S[a][0], S[z][1], rises))
    print(f"  {name}: {len(S)} states, {sum(n)} triangles kept as {sum(len(q[1]) for q in out)}"); return out


def pieces(level=None):
    paints = {}; out = [q for b in BUILDINGS for q in building(b, level, paints)]; names = list(paints)
    return [(v, f, names[p], y0, y1, rises) for v, f, p, y0, y1, rises in out]


LEVELS = (None, 'mid')
