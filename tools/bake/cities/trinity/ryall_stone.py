"""Squared sandstone in uneven courses, as Newman College's and then "Vatican"'s (1925-2018) was laid and as its stones lie again in Dorothy's garden walls:
whole blocks, each through the thickness of its wall, bonded at the corners course by course. Used by ryall.py and ryall_past.py."""
import math
import numpy as np


def stones(k):
    """Three tints of the same warm grey-buff, and the mortar behind them."""
    return [k.c(h, 0) for h in ('#a4907a', '#97826a', '#b09c82')], k.c('#7d6e5e', 0)


def laid(k, mats, line, t, z0, z1, seed=1, courses=(.2, .36), lengths=(.35, .95), rough=.03, rake=.03, holes={}, gables={}, F=None):
    """A wall t thick along `line`, its faces t/2 to each side, from z0 to z1. At a corner the courses of one length and of the next run through to the outer face in turn.
    holes: {length: [(u0, u1, w0, w1)]}, openings the stones stop at. gables: {length: (the middle, the height over z1)}, lengths that go on up to a point."""
    from shapely.geometry import Polygon, box as rect
    F = F or k.F; tints, mortar = mats; rng = np.random.default_rng(seed); g = 1 / 64
    def rows(z0, z1): n = max(1, round((z1 - z0) / (sum(courses) / 2))); hs = rng.uniform(*courses, n); hs = hs / hs.sum() * (z1 - z0); return list(z0 + np.concatenate([[0], np.cumsum(hs)]))
    base = rows(z0, z1)
    for s, (p, q) in enumerate(zip(line, line[1:])):
        closed = line[0] == line[-1]; L = math.dist(p, q); W = F.wall(*p, math.degrees(math.atan2((q[1] - p[1]) / L, -(q[0] - p[0]) / L))); first, last = s == 0 and not closed, s == len(line) - 2 and not closed
        cut = holes.get(s, []); mid, up = gables.get(s, (0, 0)); z = base + (rows(z1, z1 + up)[1:] if up else []); A, B = .05 if first else -t / 2 + .05, L - .05 if last else L + t / 2 - .05
        body = Polygon([(A, z0), (B, z0), (B, z1 - .03)] + ([(mid, z1 + up - .03)] if up else []) + [(A, z1 - .03)])
        for a, b, c, d in cut: body = body.difference(rect(a, c, b, d))
        W.relief(mortar, body, t / 2 - rake, -t / 2 + rake)
        for c, (lo, hi) in enumerate(zip(z, z[1:])):
            a = 0 if first else (-t / 2 if c % 2 else t / 2); b = L if last else L + (t / 2 if not c % 2 else -t / 2)
            if lo >= z1 - .01: x = (hi - z1) / up; a, b = -t / 2 + (mid + t / 2) * x, L + t / 2 - (L + t / 2 - mid) * x                     # a gable's courses step in under its roof
            free = [(a, b)]
            for h in cut: free = [e for x, y in free for e in ([(x, min(y, h[0])), (max(x, h[1]), y)] if h[2] - .02 < (lo + hi) / 2 < h[3] + .02 else [(x, y)]) if e[1] - e[0] > .05]
            for a, b in free:
                x = a
                while x < b - .01:
                    e = x + rng.uniform(*lengths) * (1.15 if hi - lo > .3 else 1); e = b if b - e < lengths[0] * .8 else e; d0, d1 = rng.uniform(0, rough, 2)
                    W.box(tints[rng.choice(3, p=(.5, .28, .22))], x + (g if x > a else 0), e - (g if e < b else 0), lo + (g if c else 0), hi - (g if hi < z[-1] else 0), -t / 2 - d0, t / 2 + d1); x = e
