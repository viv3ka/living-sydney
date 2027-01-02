"""Check a hand-built landmark before baking it. Run from the root of a checkout with the bake's Python and CITY set:

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/check.py cities.melbourne_forum:forum

Prints the pieces by colour and light, the triangles near, mid and far (tools/bake/lod.py), the model's extent, and every solid that
is open, wound inward, or has an edge that two faces cross the same way. That last fault passes the repository's own test, which
only asks that every edge has its reverse: it comes from Wall.relief given an outline with three or more points in a line, where
earcut makes triangles of no area that relief drops, leaving walls inside the solid. Draw such a shape as several simpler ones.
Exits 1 if any solid is at fault.
"""
import importlib, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'bake'))
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import lod
from geo import inv

LIGHT = {15: 'floodlit', 16: 'lit itself', 17: 'dark', 18: 'glass', 19: 'clear', 20: 'beam', 21: 'wash', 22: 'rough', 23: 'lamplit', 24: 'brick', 25: 'rock brick', 26: 'long brick', 27: 'dressed', 28: 'English brick', 29: 'garden brick', 30: 'split block', 31: 'mixed brick', 32: 'faience', 33: 'ashlar', 34: 'faceted', 35: 'dentils', 36: 'seamed', 37: 'fluted', 38: 'bluestone', 39: 'channelled', 40: 'dentils', 41: 'sawn bluestone', 42: 'smooth'}


def solids(v, f):
    n = len(v); lab = connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)[1][f[:, 0]]
    o = np.argsort(lab, kind='stable'); return np.split(f[o], np.nonzero(np.diff(lab[o]))[0] + 1)


mod, fn = sys.argv[1].split(':'); ps = getattr(importlib.import_module(mod), fn)(); V = np.concatenate([p[2] for p in ps]); bad = n = 0
print(f'{ps[0][0]}: {len(ps)} pieces')
for p in sorted(ps, key=lambda p: -len(p[3])): print('   %6d triangles  %-10s %s' % (len(p[3]), LIGHT.get(p[5], f'tint {p[5]}'), '#%02x%02x%02x as paint' % tuple(p[6]) if len(p) > 6 else p[4]))
near = sum(len(p[3]) for p in ps); mid, far = (sum(len(lod.level(p[2], p[3], *lod.LEVELS[k])[1]) for p in ps) for k in ('mid', 'far'))
print(f'triangles: near {near}, mid {mid} (the test wants under {max(near // 3, 14000)}), far {far} (under {mid // 2})')
lo, hi = V.min(0), V.max(0); mid_ = inv((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2); print('from %.1f to %.1f m AHD; %.0f x %.0f m on the map, about %.6f, %.6f (lon, lat)' % (lo[2], hi[2], hi[0] - lo[0], hi[1] - lo[1], float(mid_[0]), float(mid_[1])))
for p in ps:
    for f in solids(p[2], p[3]):
        n += 1; c = Counter(tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])); twice = sum(1 for k in c.values() if k > 1); open_ = sum(1 for e in c if (e[1], e[0]) not in c)
        t = p[2][f] - p[2][f[0, 0]]; vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
        if twice or open_ or vol < -1e-6:
            bad += 1; v = p[2][np.unique(f)]
            if bad <= 20: print('  AT FAULT: %s%s%s  %d faces, colour %s, x %.1f..%.1f n %.1f..%.1f z %.1f..%.1f' % ('open ' if open_ else '', 'wound inward ' if vol < -1e-6 else '', f'{twice} edges crossed twice the same way ' if twice else '', len(f), p[6] if len(p) > 6 else p[4], v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
print(f'{n} solids, {bad} at fault'); sys.exit(1 if bad else 0)
