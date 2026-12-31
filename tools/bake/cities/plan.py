"""A building's own plan for hand-built landmarks: u across it and v along it in metres, turned to its walls, and z above its
own ground. `Plan` places walls (cities/painted.py's Wall) and roofs drawn in those measures.

The rule for anything repeated (a stair's treads, louvres, fence bars, slats): draw it with `Plan.evenly`, or for courses one above
another on a wall take their heights from `courses`. The baked city keeps a painted model's points to 1/64 m (fine.py). Pieces placed
one by one are each rounded on their own, so no two gaps or treads are quite alike; copies of one piece on that grid, a whole number
of its steps apart, stay alike and evenly spaced.

The rule for solid steps, whose treads touch: draw the flight with `flight` (or `Plan.flight`), as one solid, never as a block for each step. Each
side is then one flat surface from the foot to the head.

The rule for arcs (an arch's ring, a curved rail, a hoop): draw the curve's `band` and raise it with one `Wall.relief`, a simple extrusion. One that does not lie flat on a wall
(a dome's rib, a rail round a drum) is a `rail`. A beam for each piece of the curve leaves a shard and a gap at every joint.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from geo import fwd
from cities.painted import Wall
from fine import FINE, Q

GRID = 1 / (Q * FINE)          # what the baked city keeps a painted model's point to, in metres


def snap(q): return np.round(np.asarray(q, 'f8') / GRID) * GRID


def courses(z0, z1, step):
    """Heights from z0 while under z1, about `step` apart: evenly, on the grid."""
    a, d = float(snap(z0)), max(float(snap(step)), GRID); return a + d * np.arange(max(0, math.ceil((z1 - a) / d - 1e-9)))


def seen(h, gain=1.4):
    """A colour as photographs show it, as the linear light the app takes paint in."""
    c = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); return tuple(min(255, round(255 * gain * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4))) for v in c)


class Plan:
    """The frame at (lon, lat) on ground z0, whose v runs along `bearing` (degrees east of north) and u to the right of it."""
    def __init__(s, lon, lat, bearing, z0):
        t = math.radians(bearing); s.o = np.array([float(x) for x in fwd(lon, lat)]); s.U = np.array([math.cos(t), -math.sin(t)]); s.V = np.array([math.sin(t), math.cos(t)]); s.z0 = z0
    def at(s, u, v, z=0.): return np.array([*(s.o + s.U * u + s.V * v), s.z0 + z])
    def wall(s, a, b):
        """The Wall from (u, v) a to b, a on the left of someone facing it: its u runs from 0 at a, its w from the ground."""
        w = Wall.__new__(Wall); p, q = s.at(*a), s.at(*b); w.L = math.dist(p, q); w.U = (q - p) / w.L; w.N = np.array([w.U[1], -w.U[0], 0.]); w.O = p; return w
    def sides(s, u0, u1, v0, v1):
        """The four walls of a rectangle, each facing out: (to -v, to +u, to +v, to -u)."""
        return s.wall((u0, v0), (u1, v0)), s.wall((u1, v0), (u1, v1)), s.wall((u1, v1), (u0, v1)), s.wall((u0, v1), (u0, v0))
    def block(s, m, u0, u1, v0, v1, z0, z1): s.stack(m, [(u0, u1, v0, v1, z0), (u0, u1, v0, v1, z1)])
    def stack(s, m, layers):
        """A closed solid through rectangles (u0, u1, v0, v1, z) from the lowest up; the last may shrink to a ridge or a point."""
        v = np.array([s.at(u, n, z) for u0, u1, v0, v1, z in layers for u, n in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]); f = [(0, 2, 1), (0, 3, 2)]; k = 4 * (len(layers) - 1)
        for i in range(len(layers) - 1):
            for a in range(4): b = (a + 1) % 4; f += [(4 * i + a, 4 * i + b, 4 * i + 4 + b), (4 * i + a, 4 * i + 4 + b, 4 * i + 4 + a)]
        f = np.array(f + [(k, k + 1, k + 2), (k, k + 2, k + 3)]); e = v[f]; m.add(v, f[np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) > 1e-6])
    def evenly(s, m, box, step, n):
        """n copies of a box (u0, u1, v0, v1, z0, z1), each `step` (du, dv, dz) on from the last, that stay alike and evenly spaced in the
        baked city. The step is rounded to the grid along the compass axis it mostly follows and in height; across that axis, where a
        turned building's step is no whole number, each copy is within half the grid of its line. Returns the step as drawn: count on that
        one, since over a long run the rounding adds up."""
        u0, u1, v0, v1, z0, z1 = box; o = snap(s.at(u0, v0, z0)); w = s.U * step[0] + s.V * step[1]; dz = float(snap(step[2]))
        def edge(q):
            e = snap(q); a = np.abs(q).argmax()
            if not e[a]: e[a] = math.copysign(GRID, q[a])
            return np.array([*e, 0.])
        if np.abs(w).max() > 1e-9: a = np.abs(w).argmax(); w = w * (edge(w)[a] / w[a])
        A, B, H = edge(s.U * (u1 - u0)), edge(s.V * (v1 - v0)), np.array([0., 0., max(float(snap(z1 - z0)), GRID)])
        one = np.array([o + h + q for h in (0 * H, H) for q in (0 * A, A, A + B, B)]); f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
        for i in range(4): j = (i + 1) % 4; f += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
        for k in range(n): m.add(one + [*snap(w * k), dz * k], np.array(f))
        return float(w @ s.U), float(w @ s.V), dz
    def flight(s, m, head, across, run, base, top, rise, n, landing=0):
        """`flight` in this plan's measures: head (u, v), across and run (du, dv), base and top above the plan's ground. Returns the step's (du, dv)."""
        step = flight(m, s.at(*head), s.U * across[0] + s.V * across[1], s.U * run[0] + s.V * run[1], s.z0 + base, s.z0 + top, rise, n, landing)[0]; return float(step @ s.U), float(step @ s.V)
    def round(s, m, u, v, z0, z1, r0, r1=None, n=12, turn=0.):
        """A column or cone about (u, v): n sides, radius r0 at z0 and r1 at z1."""
        r1 = r0 if r1 is None else r1; t = np.radians(turn) + np.arange(n) * 2 * math.pi / n
        s.wall((0, 0), (1, 0)).prism(m, [(u + r0 * math.cos(a), -v + r0 * math.sin(a)) for a in t], z0, z1, r1 / r0, about=(u, -v))


def flight(m, head, across, run, base, top, rise, n, landing=0, to=None):
    """n solid steps up to height `top`, as one closed solid down to `base`. head: the point where one side meets what the steps climb to;
    across: the way from there to the other side; run: one step's going, on the way up. Every step is the same, and each side is one flat face,
    which on the grid takes a step of whole grid units both ways: the nearest to `run` in length and direction is used, so a flight may turn
    from its building by up to a degree or so. landing: carry the top tread on past the head by at least this many goings. to: for a model
    drawn in its own frame and turned afterwards, what takes its (n, 2) points to the map. Returns the step as drawn, its going and its rise."""
    import mapbox_earcut as earcut
    head, across, run = (np.asarray(q, 'f8')[:2] for q in (head, across, run)); J = np.eye(2)
    if to is not None: q = to(head + np.array([[0, 0], [1, 0], [0, 1.]])); J = np.column_stack([q[1] - q[0], q[2] - q[0]])
    w = J @ run / GRID; L = math.hypot(*w); c = [(i, j) for i in range(math.floor(w[0]) - 2, math.ceil(w[0]) + 3) for j in range(math.floor(w[1]) - 2, math.ceil(w[1]) + 3) if i or j]
    def off(q): l = math.hypot(*q); return abs(math.degrees(math.asin(max(-1., min(1., (q[0] * w[1] - q[1] * w[0]) / l / L))))) / 2 + abs(l / L - 1) * 12
    best = min(c, key=off); g = math.gcd(*best); past = math.ceil(landing * g - 1e-9) / g; step = np.array([*best, 0.]) * GRID; A = np.array([*snap(J @ across), 0.])
    o = np.array([*(snap(head) if to is None else snap(to(head[None])[0])), 0.]); rise = float(snap(rise)); assert rise > 0 and n > 0, 'a flight climbs toward its head'; t0 = float(snap(top)) - (n - 1) * rise; lo = float(snap(base))
    side = [(n + past, lo)] + [(k + e * (1 if k < n - 1 else 1 + past), t0 + k * rise) for k in range(n) for e in (0, 1)][::-1] + [(0, lo)]          # its outline: (steps from the foot, height)
    N = len(side); one = np.array([o + step * (k - n) + [0, 0, z] for k, z in side]); t = earcut.triangulate_float64(np.array(side, 'f8'), np.array([N], 'u4')).reshape(-1, 3)
    q = np.array(side, 'f8')[t]; ar = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); t = np.where((ar < 0)[:, None], t[:, ::-1], t)
    i = np.arange(N); j = (i + 1) % N; f = np.concatenate([t, t[:, ::-1] + N, np.column_stack([j, i, i + N]), np.column_stack([j, i + N, j + N])]); v = np.concatenate([one, one + A])
    e = v[f] - v.mean(0); f = f if np.einsum('ij,ij->i', e[:, 0], np.cross(e[:, 1], e[:, 2])).sum() > 0 else f[:, ::-1]
    if to is not None: v[:, :2] = head + (v[:, :2] - to(head[None])[0]) @ np.linalg.inv(J).T
    m.add(v, f); return np.linalg.inv(J) @ step[:2], rise


def rail(m, points, side, w, d, closed=False):
    """A bar w wide along `side` and d deep, carried along a line of 3D points that bends in one plane: a dome's rib, a curved kerb, a hoop
    round a drum. A piece for each length, as `Mesh.beam` draws it, but cut to the mitre at every bend, so that each meets the next face to
    face and the whole looks like one extrusion. (They stay separate solids so that lod.py can drop them one by one from the far forms;
    one long bent bar would be kept there, and crumple.)"""
    P = np.asarray(points, 'f8'); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]; P = P[keep]
    if closed and np.linalg.norm(P[0] - P[-1]) < 1e-6: P = P[:-1]
    A, B = P if closed else P[:-1], np.roll(P, -1, 0) if closed else P[1:]; unit = lambda q: q / np.linalg.norm(q, axis=1)[:, None]
    e = unit(B - A); q = unit(np.cross(e, np.asarray(side, 'f8'))); p = np.cross(q, e); k = len(A)
    c = np.stack([p * x * w / 2 + q * y * d / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)          # each length's section
    def cut(i, h): return c[i] - np.outer(c[i] @ h, e[i]) / (e[i] @ h)          # slid along the length to the plane square to h
    ends = [[A[i] + c[i], B[i] + c[i]] for i in range(k)]
    for i in range(k if closed else k - 1): j = (i + 1) % k; h = e[i] + e[j]; ends[i][1] = ends[j][0] = B[i] + (cut(i, h) + cut(j, h)) / 2
    for a, b in ends: m.add(np.concatenate([a, b]), [0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7, 0, 3, 2, 0, 2, 1, 4, 5, 6, 4, 6, 7])


def band(points, w):
    """The outline of a strip w wide along a line of (x, z) points, mitred at each: one closed shape for `Wall.relief` to raise."""
    return LineString(points).buffer(w / 2, cap_style=2, join_style=2)


def lancet(x, w, z0, z1, n=6):
    """A pointed window's outline: w wide about x, from z0 up to its point at z1."""
    h = w / 2; rise = min(w * .95, (z1 - z0) * .8); r = (rise * rise + h * h) / (2 * h); t = np.linspace(0, math.asin(min(1, rise / r)) if r >= rise else math.pi / 2, n)
    right = [(x + h - r + r * math.cos(a), z1 - rise + r * math.sin(a)) for a in t]; right[-1] = (x, z1)
    return Polygon([(x - h, z0), (x + h, z0), *right, *[(2 * x - a, b) for a, b in right[-2::-1]]])
