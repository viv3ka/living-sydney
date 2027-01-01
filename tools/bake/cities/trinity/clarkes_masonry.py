"""How Clarke's stone and brick go together (cities/trinity/clarkes.py): mouldings that turn a corner on a true mitre, the battlements stone by stone, and
stones parted at their joints.

Traced from the college's Clarke.jpg at full size (the cloister's parapet, the gable's kneeler, a buttress, the arches), from the photograph of 1962-63
(MM 003045, the bow's battlements) and that of 1970 (MM 000145, the court's).

The battlements. On three courses of brick above the string stand blocks of stone, the merlons, .65 long and .35 apart. Each carries a coping of
its own length, cut flush with its cheeks: a drip along the foot, a steep slope, and a round roll along the top, the same behind. Each crenel has a
shorter coping of the same section, seated on the brick and butted between the blocks, so that its roll meets their cheeks just above the foot of their
own copings. Where the wall turns, one merlon turns with it. Where a wall is met, a merlon stands against it.
"""
import math
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import LineString
from shapely.ops import unary_union


def sweep(k, m, path, sec):
    """One solid: the section `sec`, [(how far out, level)], carried along `path`, [(b, a)], and mitred at every turn. The path runs from left to right
    as someone facing the wall sees it, so that out is to its right."""
    p = np.array(path, 'f8'); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([d[:, 1], -d[:, 0]]); q = len(p); s = len(sec); v = []
    for i in range(q):
        a, b = n[max(i - 1, 0)], n[min(i, q - 2)]; t = (a + b) / (1 + a @ b); v += [k.P(*(p[i] + t * o), z) for o, z in sec]
    f = [t for i in range(q - 1) for j in range(s) for A, B, C, D in [(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j)] for t in ((A, B, C), (A, C, D))]
    r = np.array(sec, 'f8'); cap = earcut.triangulate_float64(r, np.array([s], 'u4')).reshape(-1, 3); e, g = r[cap[:, 1]] - r[cap[:, 0]], r[cap[:, 2]] - r[cap[:, 0]]; area = e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]; cap = np.where((area < 0)[:, None], cap[:, ::-1], cap)
    if sum(r[i, 0] * r[(i + 1) % s, 1] - r[(i + 1) % s, 0] * r[i, 1] for i in range(s)) < 0: f = [t[::-1] for t in f]
    v, f = np.array(v), np.array(f + [tuple(t[::-1]) for t in cap] + [tuple(t + (q - 1) * s) for t in cap]); e = v[f] - v[0]
    if np.einsum('ij,ij->i', e[:, 0], np.cross(e[:, 1], e[:, 2])).sum() < 0: f = f[:, ::-1]
    m.add(v, f)


def coping(z, t=.34):
    """The battlements' coping over a wall t thick, seated at z: drip, slope, roll."""
    half = [(0, 0), (.05, .045), (.05, .08), (-t / 2 + .05, .25), (-t / 2 + .07, .275), (-t / 2 + .06, .32), (-t / 2 + .025, .345)]
    return [(d, z + w) for d, w in half] + [(-t - d, z + w) for d, w in half[::-1]]


STRING = [(-.05, 0), (.045, 0), (.075, .02), (.075, .045), (.045, .065), (.05, .09), (.08, .115), (.13, .13), (.13, .16), (0, .2), (-.05, .2)]      # the cloister's: a bead, a hollow for the bosses, a weathered top
BAND = [(-.05, 0), (.06, 0), (.11, .04), (.11, .07), (0, .13), (-.05, .13)]                                                     # the north front's
PLINTH = lambda foot, z: [(-.05, foot), (.1, foot), (.1, z - .1), (0, z), (-.05, z)]                                            # splayed bricks at the top
GUTTER = [(-.02, 0), (.13, 0), (.2, .04), (.215, .09), (.26, .11), (.26, .145), (-.02, .145)]
at = lambda sec, z: [(d, w + z) for d, w in sec]


def battlement(k, path, z, m=.65, g=.35, body=None, t=.34, leg=None):
    """Battlements along a path (as sweep's), seated on brick at z: see above. leg: how far a corner's merlon runs along each side."""
    body, leg = body or k.stone, leg or .6 * m; p = [np.array(q, 'f8') for q in path]; n = len(p); block = [(0, z), (0, z + .26), (-t, z + .26), (-t, z)]
    for i in range(1, n - 1):                                                                               # the merlons that turn corners
        u, w = (p[i - 1] - p[i]), (p[i + 1] - p[i]); q = [p[i] + u / np.linalg.norm(u) * leg, p[i], p[i] + w / np.linalg.norm(w) * leg]; sweep(k, body, q, block); sweep(k, k.cope, q, coping(z + .26, t))
    for i in range(n - 1):
        d = p[i + 1] - p[i]; L = float(np.linalg.norm(d)); d = d / L; W = k.F.wall(*p[i], math.degrees(math.atan2(d[1], -d[0]))); s0, s1 = (leg if i else 0), L - (leg if i < n - 2 else 0)
        ends = (0 if i else 1) + (0 if i < n - 2 else 1); free = max(ends, round((s1 - s0 - g * (1 - ends)) / (m + g)))
        gaps = free + 1 - ends; gap = (s1 - s0 - free * m) / gaps if gaps else 0; x = s0 + (0 if i == 0 else gap); ms = [x + j * (m + gap) for j in range(free)]; X0 = [s0] * (i > 0) + [q + m for q in ms]; X0 = X0[:gaps]
        def merlon(X): X.box(body, 0, m, z, z + .26, -t, 0); k.side(k.cope, X, coping(z + .26, t), m / 2, m / 2)
        k.row(W, ms, merlon); k.row(W, X0, lambda X: k.side(k.cope, X, coping(z, t), gap / 2, gap / 2))


def parted(poly, lines, g=.02):
    """An outline of stones, parted along their joints: each line is two points."""
    return poly.difference(unary_union([LineString(l).buffer(g / 2, cap_style='flat') for l in lines])) if lines else poly
