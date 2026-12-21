"""Coarser forms of a hand-built model for the middle and far building tiles (bake.py: m and l).

A painted landmark (cities/painted.py) is thousands of small closed solids: a mullion, a pane, a string course, a pinnacle, a
dome. Seen from two kilometres a metre is half a pixel, and from six a sixth of one, so most of them cannot be seen, yet each
costs its dozen or its hundred triangles in every frame the building is on screen. A level is made solid by solid:

  dropped   a solid too slight to show: its second-longest side under `thin`, unless it runs long (a string course, a stay,
            a spoke: a thin line still reads, and a box that long costs twelve triangles)
  a box     a small solid that mostly fills its own box (a pane, a pier, a statue, a chimney): the box standing on its plan
  merged    anything else with more than a box's triangles has its points gathered on a grid of `grid` metres, which keeps
            silhouettes and setbacks; where that gains nothing the solid stays as built

The full model is untouched: the near tiles (b) draw it. LEVELS gives the two coarser ones, by the distance the app shows them
from (web/src/engine/tiles.ts: FULL 2.1 km, MID 6.4 km at full quality).
"""
import numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

#          thin  box   grid    (metres)
LEVELS = {'mid': (0.8, 4.0, 1.6), 'far': (4.0, 16.0, 6.0)}
LONG = 8          # a slight solid this many times longer than `thin` stays
FILL = 0.55       # a solid filling at least this much of its box may become the box
BOX = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])


def gather(v, f, g):
    """Points gathered on a grid of g metres; faces that close up or repeat go. A grid that closes the whole solid up is halved."""
    for g in (g, g / 2, g / 4):
        key = np.round(v / g).astype('i8'); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1)
        f2 = inv[f]; ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2]); f2 = f2[ok]
        if len(f2) >= 4: break
    else: return v, f
    if len(f2) > .9 * len(f): return v, f
    cnt = np.bincount(inv, minlength=len(u)).astype('f8'); nv = np.column_stack([np.bincount(inv, weights=v[:, k], minlength=len(u)) / cnt for k in range(3)])
    # the lowest and highest points keep their level, so a merged solid neither floats nor loses its top
    for lim in (v[:, 2].min(), v[:, 2].max()):
        hit = np.bincount(inv, weights=np.abs(v[:, 2] - lim) < .01, minlength=len(u)) > 0; nv[hit, 2] = lim
    _, ui = np.unique(np.sort(f2, axis=1), axis=0, return_index=True); f2 = f2[np.sort(ui)]
    used, f3 = np.unique(f2, return_inverse=True); return nv[used], f3.reshape(-1, 3)


def closed_volume(v, f):
    """A closed solid's volume, or None for one with an open edge."""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1); _, c = np.unique(e, axis=0, return_counts=True)
    if (c != 2).any(): return None
    t = v[f] - v.mean(0); return abs(float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()) / 6)


def level(v, f, thin, box, grid):
    """(vertices, faces) of the model at one level."""
    v = np.asarray(v, 'f8'); f = np.asarray(f).reshape(-1, 3).astype('i8'); n = len(v)
    if not len(f): return v, f.astype('i4')
    nc, lab = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)
    order = np.argsort(lab[f[:, 0]], kind='stable'); fs = f[order]; cut = np.searchsorted(lab[fs[:, 0]], np.arange(nc + 1))
    V, F, at = [], [], 0
    for k in range(nc):
        fc = fs[cut[k]:cut[k + 1]]
        if not len(fc): continue
        used, fl = np.unique(fc, return_inverse=True); vc = v[used]; fl = fl.reshape(-1, 3); z0, z1 = vc[:, 2].min(), vc[:, 2].max()
        r = shapely.minimum_rotated_rectangle(shapely.multipoints(vc[:, :2])); c = shapely.get_coordinates(r)
        if len(c) >= 4: a, b = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))
        else: a, b = (np.hypot(*(c[-1] - c[0])) if len(c) > 1 else 0.0), 0.0          # a solid with no width in plan
        s = sorted((a, b, z1 - z0), reverse=True)
        if s[1] < thin and s[0] < LONG * thin: continue
        if len(fl) > 12:
            vol = closed_volume(vc, fl) if s[0] < box and len(c) >= 4 else None
            if vol is not None and vol > FILL * a * b * (z1 - z0):
                q = c[:4] if shapely.Polygon(c[:4]).exterior.is_ccw else c[:4][::-1]
                vc = np.array([[*p, z0] for p in q] + [[*p, z1] for p in q]); fl = BOX
            else: vc, fl = gather(vc, fl, grid)
        V.append(vc); F.append(fl + at); at += len(vc)
    if not V: return np.zeros((0, 3)), np.zeros((0, 3), 'i4')
    return np.concatenate(V), np.concatenate(F).astype('i4')


def levels(v, f): return {k: level(v, f, *p) for k, p in LEVELS.items()}
