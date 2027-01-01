"""What the Old Warden's Lodge, the Theological School and the Deanery are drawn with (lodges.py)."""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.classical import Frame
from cities.melbourne_forum import snap
from cities.sydney_landmarks import UP, wind_outward


def turned_frame(F, b, a, turn):
    """The frame F moved to (b, a) and turned clockwise: its own x runs to the right of its own y."""
    T = F.wall(b, a, turn); L = Frame.__new__(Frame); L.O = T.O.copy(); L.A, L.B = T.N, -T.U; L._plan = L.wall(0, 0, 'N'); return L


def front(W, m, u0, u1, w0, w1, t, holes):
    """A wall t thick from u0 to u1, cut round its openings (u0, u1, w0, w1) in order along it: piers full height, and the pieces over and under."""
    at = u0
    for a, b, lo, hi in sorted(holes):
        if a > at: W.box(m, at, a, w0, w1, -t, 0)
        if lo > w0: W.box(m, a, b, w0, lo, -t, 0)
        if hi < w1: W.box(m, a, b, hi, w1, -t, 0)
        at = b
    if u1 > at: W.box(m, at, u1, w0, w1, -t, 0)


def pane(W, gl, frame, u0, u1, w0, w1, d=-.14, bars=(), posts=(), f=.06, out=.05):
    """Glass in a thin frame, with rails at the levels `bars` and uprights at `posts`; d is the glass's face, `out` how far the frame stands off it."""
    W.box(gl, u0 + .03, u1 - .03, w0 + .03, w1 - .03, d - .07, d); e = d + out
    W.box(frame, u0, u1, w0, w0 + f, d - .1, e); W.box(frame, u0, u1, w1 - f, w1, d - .1, e)
    for u in (u0 + f / 2, *posts, u1 - f / 2): W.box(frame, u - f / 2, u + f / 2, w0 + f, w1 - f, d - .1, e)
    for w in bars:
        x = [u0 + f, *[v for p in posts for v in (p - f / 2, p + f / 2)], u1 - f]
        for i in range(0, len(x), 2): W.box(frame, x[i], x[i + 1], w - f / 2, w + f / 2, d - .1, e - .01)


def skin(line, t): return Polygon(list(line) + [(x, z - t) for x, z in reversed(line)])


def beam(m, P, Q, w, h):
    """A capping along a ridge or a hip: a low three-sided strip from P to Q."""
    P, Q = np.asarray(P, 'f8'), np.asarray(Q, 'f8'); t = Q - P; s = np.array([t[1], -t[0], 0.]); s *= w / np.linalg.norm(s)
    v = np.array([p + q for p in (P, Q) for q in (-s - UP * .06, s - UP * .06, UP * h)])
    m.add(v, wind_outward(v, np.array([(0, 1, 2), (3, 5, 4), (0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (2, 5, 3), (2, 3, 0)])))


def ringroof(m, L, rects, zs):
    """A roof round a court as one closed solid: its outer eaves, its ridge and its inner eaves, each (x0, x1, y0, y1), and flat beneath."""
    R = [[L.O + L.B * x + L.A * y + UP * z for x, y in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))] for q, z in zip(rects, zs)]
    v = np.array(R).reshape(-1, 3); m.add(v, [t for r in range(3) for j in range(4) for t in ((r * 4 + j, r * 4 + (j + 1) % 4, (r + 1) % 3 * 4 + (j + 1) % 4), (r * 4 + j, (r + 1) % 3 * 4 + (j + 1) % 4, (r + 1) % 3 * 4 + j))])


def along(W, u): o = W.moved(); o.O = W.O + np.array([*snap(W.U[:2] * u), 0.]); return o
def evenly(W, u0, u1, pitch, draw):
    """Copies about `pitch` apart between u0 and u1, moved by whole steps of the bake's grid so they come out even."""
    n = max(1, round((u1 - u0) / pitch)); k = (u1 - u0) / n
    for i in range(n + 1): draw(along(W, u0 + i * k))
