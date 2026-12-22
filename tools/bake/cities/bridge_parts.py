"""What Melbourne's hand-built bridges share: the frame a bridge is drawn in, its deck's profile, and the parts they repeat.

A bridge stands in its own frame: t metres along its axis from its first end, w across it (to the left of someone walking along
t), z above mean sea level. A bridge askew to its river has its piers along the river, not square to the deck: `skew` metres
of t for each metre of w. The frame is sheared by it, so everything drawn at one t lies along the river, and the bridge's faces
still run along its axis. `Bridge.face(side)` is the painted pieces' wall (cities/painted.py) for one of its two faces.

The deck itself, its road, tracks and footways, is the bake's: it follows `deck(t)` through deck_level, below. A model carries
what holds the deck up and what stands along it. Past each end the profile runs on down at `fall` until it meets the ground:
Vicmap's ground model is 31 m between points as drawn, so it dips to the river well behind an abutment, and a road laid on it
would drop off the end of the bridge. `lift` is where that approach stands, and `follows` tells a line on it from one beneath.
"""
import math
import numpy as np
from cities.painted import Wall, Paint, PAINT, LIT, DARK, GLASS, ellipse
from cities.sydney_landmarks import UP
from shapely.geometry import Polygon, box as rect
from geo import fwd

FALL = 0.04        # an approach falls 4 in 100, unless its bridge says otherwise
BAY = 24.0         # metres: no face is longer. A face belongs to one tile, and a far tile's corners reach only 47 m past its edge
ALONG = math.cos(math.radians(40))      # a line this near the axis's direction is on the bridge's road; one across it passes under


class Bridge:
    """a, b: the ends of the axis, local metres (x east, n north); half: half its width; profile: [(t, deck height)], joined
    smoothly; reach: how far an approach may run past each end (0 for a bridge that ends at the ground); fall: its slope."""
    def __init__(s, name, a, b, half, profile, skew=0.0, reach=(0.0, 0.0), ways=(), fall=FALL):
        s.name, s.half, s.skew, s.reach, s.ways, s.fall = name, half, skew, reach, frozenset(ways), fall
        s.a = np.asarray(a, 'f8'); d = np.asarray(b, 'f8') - s.a; s.len = float(np.hypot(*d)); s.u = d / s.len; s.w = np.array([-s.u[1], s.u[0]])
        s.pt, s.pz = (np.array(c, 'f8') for c in zip(*profile))
    def local(s, x, n):
        """(t along the axis, w across it) of points on the map, square to the axis: the skew is not in it."""
        x, n = np.asarray(x, 'f8') - s.a[0], np.asarray(n, 'f8') - s.a[1]; return x * s.u[0] + n * s.u[1], x * s.w[0] + n * s.w[1]
    def xy(s, t, w):
        """The point on the map at t along the river's line through the axis there, w across."""
        t, w = np.broadcast_arrays(np.asarray(t, 'f8'), np.asarray(w, 'f8')); q = t + s.skew * w
        return s.a + q[..., None] * s.u + w[..., None] * s.w
    def P(s, t, w, z): t, w, z = np.broadcast_arrays(*(np.asarray(v, 'f8') for v in (t, w, z))); return np.concatenate([s.xy(t, w), z[..., None]], -1)
    def deck(s, t):
        """The deck's height at t: a curve through the profile's points, lines past its ends falling at the approaches' slope."""
        t = np.asarray(t, 'f8'); c = np.clip(t, s.pt[0], s.pt[-1]); k = np.clip(np.searchsorted(s.pt, c, 'right') - 1, 0, len(s.pt) - 2)
        h = np.diff(s.pt); g = np.diff(s.pz) / h; m = np.concatenate([[g[0]], (g[:-1] + g[1:]) / 2, [g[-1]]])     # a cubic with the mean slope at each point
        f = (c - s.pt[k]) / h[k]; z = (2 * f**3 - 3 * f**2 + 1) * s.pz[k] + (f**3 - 2 * f**2 + f) * h[k] * m[k] + (3 * f**2 - 2 * f**3) * s.pz[k + 1] + (f**3 - f**2) * h[k] * m[k + 1]
        return z - s.fall * np.abs(t - c)
    def on(s, x, n, margin=0.0):
        """Whether points on the map are on the deck."""
        t, w = s.local(x, n); q = t - s.skew * w; return (np.abs(w) <= s.half + margin) & (q >= 0) & (q <= s.len)
    def lift(s, x, n, z):
        """Heights for the ground's own surfaces (z) on the approaches: up to the falling profile where that is higher."""
        t, w = s.local(x, n); q = t - s.skew * w; z = np.asarray(z, 'f8')
        e = 1 + abs(s.skew) * s.half     # a road is cut square, not on the skew, and its round end runs on over the bridge
        k = (np.abs(w) <= s.half + .6) & (((q < 8) & (q >= -s.reach[0] - e) & (s.reach[0] > 0)) | ((q > s.len - 8) & (q <= s.len + s.reach[1] + e) & (s.reach[1] > 0)))
        return np.where(k, np.maximum(z, s.deck(q)), z)
    def zone(s, end):
        """The ground an approach may cover, past the first end (0) or the second (1): a polygon on the map, None with no reach."""
        a, b = (-s.reach[0], 0.0) if end == 0 else (s.len, s.len + s.reach[1]); h = s.half + .5
        return Polygon(s.xy([a, b, b, a], [-h, -h, h, h])) if b > a else None
    def follows(s, p, over=False):
        """Whether a line on the map runs with the bridge rather than across or under it: most of its length, and with `over`
        most of its points on the deck too."""
        p = np.asarray(p, 'f8')[:, :2]; d = np.diff(p, axis=0); ln = np.hypot(*d.T)
        return bool(ln.sum() > 0 and (np.abs(d @ s.u)).sum() >= ALONG * ln.sum() and (not over or s.on(p[:, 0], p[:, 1], .8).mean() > .5))
    def face(s, side):
        """The wall of one face for someone looking at it: side +1 is the face on the left of someone walking along t, -1 the
        other. Its u runs along the axis (see at), w is a height above the sea, and its d is distance out from the axis."""
        f = Wall.__new__(Wall); f.O = np.array([*s.a, 0.]); out = np.array([*(s.w + s.skew * s.u), 0.]); f.N = out * side; f.U = np.array([*s.u, 0.]) * -side; f.side = side; return f
    @staticmethod
    def at(side, t): return -side * np.asarray(t, 'f8')
    def block(s, m, t0, t1, w0, w1, z0, z1):
        """A box between two corners; z0 and z1 are heights or functions of t, taken at its two ends."""
        lo, hi = (z if callable(z) else (lambda t, k=z: k) for z in (z0, z1)); (t0, t1), (w0, w1) = sorted((t0, t1)), sorted((w0, w1))
        if t1 - t0 > BAY: return s.run(m, [t0, t1], w0, w1, z0, z1)
        c = np.vstack([s.P([t0, t1, t1, t0], [w0, w0, w1, w1], [lo(t0), lo(t1), lo(t1), lo(t0)]), s.P([t0, t1, t1, t0], [w0, w0, w1, w1], [hi(t0), hi(t1), hi(t1), hi(t0)])])
        m.add(c, [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7])
    def post(s, m, t, w, a, b, z0, z1):
        """An upright with no ends, a along the bridge and b across it: a baluster between two rails that hide them."""
        c = [(t - a / 2, w - b / 2), (t + a / 2, w - b / 2), (t + a / 2, w + b / 2), (t - a / 2, w + b / 2)]; m.add(np.vstack([s.P([q[0] for q in c], [q[1] for q in c], z) for z in (z0, z1)]), [0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7])
    def run(s, m, ts, w0, w1, z0, z1):
        """One closed solid along t: its bottom and top follow z0 and z1 (functions of t, or heights) through the points ts."""
        ts = np.sort(np.asarray(ts, 'f8')); ts = np.concatenate([np.linspace(a, b, max(1, math.ceil((b - a) / BAY)), endpoint=False) for a, b in zip(ts, ts[1:])] + [ts[-1:]]); w0, w1 = sorted((w0, w1)); n = len(ts); val = lambda z: np.asarray(z(ts) if callable(z) else np.full(n, float(z)), 'f8')
        lo, hi = val(z0), val(z1); v = np.vstack([s.P(ts, w0, lo), s.P(ts, w1, lo), s.P(ts, w1, hi), s.P(ts, w0, hi)]); i = np.arange(n - 1); f = []
        for a in range(4): b = (a + 1) % 4; f.append(np.column_stack([a * n + i, b * n + i, b * n + i + 1, a * n + i, b * n + i + 1, a * n + i + 1]).reshape(-1, 3))
        e = n - 1; f.append(np.array([[0, n, 2 * n], [0, 2 * n, 3 * n], [e, 2 * n + e, n + e], [e, 3 * n + e, 2 * n + e]])[:, [0, 2, 1]]); m.add(v, np.concatenate(f))
    def frustum(s, m, lo, hi, z0, z1):
        """A closed solid from one ring in (t, w) at z0 to another of as many points at z1. Rings are convex."""
        lo, hi = (np.asarray(r, 'f8') for r in (lo, hi))
        if not Polygon(lo).exterior.is_ccw: lo, hi = lo[::-1], hi[::-1]
        k = len(lo); a = np.arange(k); j = (a + 1) % k; v = np.vstack([s.P(lo[:, 0], lo[:, 1], z0), s.P(hi[:, 0], hi[:, 1], z1)]); fan = np.column_stack([np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)])
        m.add(v, np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3), fan[:, ::-1], fan + k]))
    def turned(s, m, t, w, rz, n=10):
        """A solid of revolution on (t, w): rz is [(radius, height)] from the bottom up. Round on the map, whatever the skew."""
        c = s.xy(t, w); turn(m, c[0], c[1], rz, n)


def turn(m, x, y, rz, n=10, turn0=0.0):
    a = np.arange(n) * 2 * math.pi / n + turn0; R = [np.column_stack([x + r * np.cos(a), y + r * np.sin(a), np.full(n, z)]) for r, z in rz]; k = len(R); i = np.arange(n); j = (i + 1) % n
    f = [np.column_stack([q * n + i, q * n + j, (q + 1) * n + j, q * n + i, (q + 1) * n + j, (q + 1) * n + i]).reshape(-1, 3) for q in range(k - 1)]
    fan = np.column_stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)]); m.add(np.vstack(R), np.concatenate(f + [fan[:, ::-1], fan + (k - 1) * n]))


def bar(m, a, b, w, d=None):
    """A straight member from a to b, w wide and d deep (square if not given)."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = b - a; m.beam(a, b, UP if abs(e[2]) < .95 * np.linalg.norm(e) else np.array([1., 0, 0]), d or w, w)


def tube(m, pts, w, d=None, closed=False):
    """A bent member through pts, of a four-sided section w by d, mitred at each point; w may change along it."""
    p = np.asarray(pts, 'f8'); k = len(p); w = np.broadcast_to(np.asarray(w, 'f8'), k); d = w if d is None else np.broadcast_to(np.asarray(d, 'f8'), k)
    e = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); e = e / np.linalg.norm(e, axis=1, keepdims=True)
    q = p - p.mean(0); nr = np.linalg.svd(q, full_matrices=False)[2][-1] if k > 2 else np.array([0, 0, 1.])        # square to the plane the member bends in
    side = np.cross(e, nr); side = side / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9); nr = np.cross(side, e)
    v = np.concatenate([p + side * (w * i / 2)[:, None] + nr * (d * j / 2)[:, None] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    i = np.arange(k if closed else k - 1); j = (i + 1) % k; f = []
    for a in range(4): b = (a + 1) % 4; f.append(np.column_stack([a * k + i, b * k + i, b * k + j, a * k + i, b * k + j, a * k + j]).reshape(-1, 3))
    if not closed: l = k - 1; f.append(np.array([[0, 2 * k, k], [0, 3 * k, 2 * k], [l, k + l, 2 * k + l], [l, 2 * k + l, 3 * k + l]]))
    f = np.concatenate(f); t = v[f]; c = t.mean(1)
    if np.einsum('ij,ij->', t[:, 0] - v.mean(0), np.cross(t[:, 1] - v.mean(0), t[:, 2] - v.mean(0))) < 0: f = f[:, ::-1]
    m.add(v, f)


def arc(half, rise, n=16):
    """A segmental arch: points (offset from mid-span, height above the springing) from one springing to the other."""
    R = (half * half + rise * rise) / (2 * rise); th = np.linspace(-1, 1, n + 1) * math.asin(half / R); return np.column_stack([R * np.sin(th), R * np.cos(th) - (R - rise)])


def ring(cu, cw, r0, r1, n=12): return ellipse(cu, cw, r1, r1, n).difference(ellipse(cu, cw, r0, r0, n))
