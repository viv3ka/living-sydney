"""Squared sandstone in uneven courses, as Newman College's and then "Vatican"'s (1925-2018) was laid and as its stones lie again in Dorothy's garden walls:
whole blocks, each through the thickness of its wall, bonded at the corners course by course. Used by ryall.py and ryall_past.py."""
import math
import numpy as np


def stones(k):
    """Three tints of the same warm grey-buff, and the mortar behind them."""
    return [k.c(h, 0) for h in ('#a4907a', '#97826a', '#b09c82')], k.c('#7d6e5e', 0)


def laid(k, mats, line, t, z0, z1, seed=1, courses=(.2, .36), lengths=(.35, .95), rough=.03):
    """A wall t thick along `line`, its faces t/2 to each side, from z0 to z1. At a corner the courses of one length and of the next run through to the outer face in turn."""
    tints, mortar = mats; rng = np.random.default_rng(seed); n = max(1, round((z1 - z0) / (sum(courses) / 2))); hs = rng.uniform(*courses, n); hs = hs / hs.sum() * (z1 - z0); z = z0 + np.concatenate([[0], np.cumsum(hs)]); g = 1 / 64
    for s, (p, q) in enumerate(zip(line, line[1:])):
        L = math.dist(p, q); W = k.F.wall(*p, math.degrees(math.atan2((q[1] - p[1]) / L, -(q[0] - p[0]) / L))); first, last = s == 0, s == len(line) - 2
        W.box(mortar, .05 if first else -t / 2 + .05, L - .05 if last else L + t / 2 - .05, z0, z1 - .03, -t / 2 + .03, t / 2 - .03)
        for c in range(n):
            a = 0 if first else (-t / 2 if c % 2 else t / 2); b = L if last else L + (t / 2 if not c % 2 else -t / 2); x = a
            while x < b - .01:
                e = x + rng.uniform(*lengths) * (1.15 if hs[c] > .3 else 1); e = b if b - e < lengths[0] * .8 else e; d0, d1 = rng.uniform(0, rough, 2)
                W.box(tints[rng.choice(3, p=(.5, .28, .22))], x + (g if x > a else 0), e - (g if e < b else 0), z[c] + (g if c else 0), z[c + 1] - (g if c < n - 1 else 0), -t / 2 - d0, t / 2 + d1); x = e
