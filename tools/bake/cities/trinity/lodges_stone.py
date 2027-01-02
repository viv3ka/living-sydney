"""The Deanery's rubble (lodges_deanery.py): thin, irregular stones laid in courses, as the photograph of 1937 shows them, over a darker mortar.

Every wall keeps the one list of beds, so a course runs round the house; at a corner its stone turns on to the next wall, from one wall and then the other by turns. A stone is its
face, a little out of square, tapering into the wall (6 triangles), and a corner stone is an angle (8): the Behan session's economy.
"""
import math, random
import numpy as np
from cities import painted
from cities.painted import DARK

GAP, TURN = .008, .24                          # half a joint; how far a corner stone runs along the other wall
_r = random.Random('Deanery'); BEDS = [39.9]
while BEDS[-1] < 49: BEDS.append(round(BEDS[-1] + _r.choice((.15, .18, .2, .22, .25, .28)), 3))


def paints(k, colours, soft=.32, paint='ROUGH'):
    """Rough stone's own paint, or the one named, where the checkout has it (painted.ROUGH, painted.BRICK), plain paint where not."""
    def one(h): q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return k.p(tuple(round(v + (g - v) * soft) for v in q), getattr(painted, paint, DARK))
    return [one(h) for h in colours]


def between(F, p, q):
    """The wall from p to q in (b, a), left to right as someone facing it sees them, and its length. Its u starts at p."""
    db, da = q[0] - p[0], q[1] - p[1]; return F.wall(p[0], p[1], math.degrees(math.atan2(da, -db))), math.hypot(db, da)


def rubble(W, tones, shape, holes=(), corners=(None, None), back=.3, size=.5):
    """Stones over `shape`, a polygon in (u, w) on the wall, clear of the holes (u0, u1, w0, w1). corners: for the left end and the right, 0 or 1 for a corner whose stones are this wall's in
    the even courses or the odd ones, None for an end that is no corner."""
    from shapely.geometry import LineString
    x0, z0, x1, z1 = shape.bounds; rnd = random.Random('%.2f %.2f %.2f %.1f' % (*(W.O[:2] % 100), x0, z0)); below = []
    def stone(v, w, a, b, angle=0):
        if w - v < .07 or b - a < .05: return
        m, d, g = rnd.choice(tones), rnd.choice((.02, .027, .035)), GAP
        if angle: W.prism(m, [(v, d), (w - g, d), (v, d - TURN - .03)] if angle < 0 else [(w, d), (v + g, d), (w, d - TURN - .03)], a + g, b - g); return
        j = min(.03, .12 * (b - a)); e = lambda: rnd.uniform(0, j); q = [(v + g + e(), a + g + e() * .7), (w - g - e(), a + g + e() * .7), (w - g - e(), b - g - e() * .7), (v + g + e(), b - g - e() * .7)]
        c = ((v + w) / 2, (a + b) / 2); m.add(W.P([p[0] for p in q] + [c[0]], [p[1] for p in q] + [c[1]], [d] * 4 + [d - back]), [0, 1, 2, 0, 2, 3, 1, 0, 4, 2, 1, 4, 3, 2, 4, 0, 3, 4])
    for n, (lo, hi) in enumerate(zip(BEDS, BEDS[1:])):
        a, b = max(lo, z0), min(hi, z1)
        if b - a < .05: continue
        cut = [LineString([(x0 - 1, z), (x1 + 1, z)]).intersection(shape) for z in (a + .01, b - .01)]
        if any(c.is_empty for c in cut): continue
        l, r = max(c.bounds[0] for c in cut), min(c.bounds[2] for c in cut)
        if r - l < .1: continue
        ends = []
        for side, c in enumerate(corners):                                                                              # the corner's stones first
            if c is None or abs((l, r)[side] - (x0, x1)[side]) > .02: continue
            if n % 2 == c:
                L = rnd.uniform(.42, .68); stone(*((l - .035, l + L) if side == 0 else (r - L, r + .035)), a, b, -1 if side == 0 else 1); l, r = (l + L, r) if side == 0 else (l, r - L)
            else: l, r = (l + TURN, r) if side == 0 else (l, r - TURN)
        near = [h for h in holes if h[2] < b - .02 and h[3] > a + .02 and h[0] < r and h[1] > l]; cuts = sorted({l, r, *[min(max(v, l), r) for h in near for v in h[:2]]}); runs = []
        for v, w in zip(cuts, cuts[1:]):
            m = (v + w) / 2; free = [(a, b)]
            for h in near:
                if h[0] < m < h[1]: free = [s for p, q in free for s in ((p, min(q, h[2])), (max(p, h[3]), q)) if s[1] - s[0] > .05]
            for f in free:
                if runs and runs[-1][1] == v and runs[-1][2:] == f: runs[-1] = (runs[-1][0], w, *f)
                else: runs.append((v, w, *f))
        here = []
        for v, w, p, q in runs:
            x = v
            while w - x > .01:
                L = max((rnd.uniform(.5, 1.6) * size * (.8 + (q - p)) for _ in range(4)), key=lambda t: min([abs(x + t - o) for o in below] + [.1])); L = w - x if w - x - L < .22 else L
                stone(x, x + L, p, q); x += L; here.append(x)
        below = here


def stack(F, tones, q, z0, z1):
    """A chimney's stones, each course two of them right through it, divided one way and then the other."""
    b0, b1, a0, a1 = q; rnd = random.Random('%.2f %.2f' % (b0, a0))
    for n, (a, b) in enumerate(zip(BEDS, BEDS[1:])):
        a, b = max(a, z0), min(b, z1); g = rnd.choice((.0, .015, .03))
        if b - a < .06: continue
        x, y = b0 + (b1 - b0) * rnd.uniform(.36, .64), a0 + (a1 - a0) * rnd.uniform(.36, .64)
        for c in (((b0 - g, x - GAP, a0 - g, a1 + g), (x + GAP, b1 + g, a0 - g, a1 + g)) if n % 2 else ((b0 - g, b1 + g, a0 - g, y - GAP), (b0 - g, b1 + g, y + GAP, a1 + g))): F.block(rnd.choice(tones), c, a + GAP, b - GAP)
