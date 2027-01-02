"""Checks a landmark's past versions against today's. From a checkout's root:

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/past.py cities.<file>:<function> cities.<file>_past

The second module holds PAST = [(from, to, function, 'what it was'), ...], oldest first, each function returning models as today's does.
For each state: triangles, its top, its extent in the map's metres, how much of it is the same triangles as today (to a millimetre), and
solids at fault (open, or wound inward). A share that falls after a mend to today's model means the mend broke what the states shared; an
extent that grows means a part strayed. Years that do not meet end to end are listed: right only where nothing stood.
"""
import importlib, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'bake'))
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

m, f = sys.argv[1].split(':'); now = getattr(importlib.import_module(m), f); past = importlib.import_module(sys.argv[2]).PAST; bad = 0


def tris(ps): return {t.tobytes() for p in ps for t in np.sort(np.round(np.asarray(p[2], 'f8')[np.asarray(p[3]).reshape(-1, 3)], 3).view([('x', 'f8'), ('y', 'f8'), ('z', 'f8')]).reshape(-1, 3), axis=1)}


def line(name, ps, ref=None):
    global bad
    v = np.concatenate([p[2] for p in ps]); fault = 0
    for p in ps:
        n = len(p[2]); f = np.asarray(p[3]).reshape(-1, 3); P = np.asarray(p[2], 'f8')
        lab = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)[1][f[:, 0]]; o = np.argsort(lab, kind='stable')
        for q in np.split(f[o], np.nonzero(np.diff(lab[o]))[0] + 1):
            c = Counter(map(tuple, np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]))); t = P[q] - P[q[0, 0]]
            fault += any(k > 1 for k in c.values()) or any((e[1], e[0]) not in c for e in c) or np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() < -1e-6
    bad += fault; T = tris(ps); same = '' if ref is None else f', {100 * len(T & ref) / len(T):.0f}% of it the same triangles as today'
    print(f'{name}: {sum(len(p[3]) for p in ps)} triangles, top {v[:, 2].max():.1f}, east {v[:, 0].min():.1f} to {v[:, 0].max():.1f}, north {v[:, 1].min():.1f} to {v[:, 1].max():.1f}{same}; {fault} solids at fault'); return T


ref = line('today', now())
for y0, y1, fn, what in past: line(f'{y0} to {y1 or "now"} ({what})', fn(), ref)
gaps = [(a[1], c[0]) for a, c in zip(past, past[1:]) if a[1] != c[0]]
if gaps: print('years not met end to end:', gaps, '(right only where nothing stood)')
sys.exit(1 if bad else 0)
