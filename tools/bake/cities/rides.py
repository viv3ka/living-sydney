"""What the two Luna Parks are drawn with (cities/sydney_luna_park.py, cities/melbourne_luna_park.py): coaster track on its
supports, timber trestles, big wheels, striped tents, turned domes and finials, and the walls of a mapped outline to hang a
front on. Everything is painted pieces (cities/painted.py), closed and wound outward.

`Park` reads a park's outlines and track lines, taken from OpenStreetMap (© its contributors, ODbL) into a JSON file beside the
model, and gives them in the map's metres. `at(x, y)` is a point x metres east and y north of the park's gate.
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from geo import fwd
from cities.painted import Wall, ellipse
from cities.sydney_landmarks import UP


class Floor(Wall):
    """A Wall laid on its back: u to the right of `bearing`, w along it, d up (metres above sea level). `relief` then raises a
    plan to a flat top or to any surface d = top(u, w): a roof."""
    def __init__(s, x, n, bearing=0.0):
        t = math.radians(bearing); s.O = np.array([float(x), float(n), 0.]); s.N = UP
        s.V = np.array([math.sin(t), math.cos(t), 0.]); s.U = np.array([s.V[1], -s.V[0], 0.])
    def P(s, u, w, d): u, w, d = (np.asarray(x, 'f8')[..., None] for x in np.broadcast_arrays(u, w, d)); return s.O + s.U * u + s.V * w + UP * d
    def plan(s, pts):
        """Map points as (u, w)."""
        q = np.asarray(pts, 'f8')[:, :2] - s.O[:2]; return np.column_stack([q @ s.U[:2], q @ s.V[:2]])


FLAT = Floor(0, 0)


class Park:
    def __init__(s, file, lon, lat, ground):
        s.O = np.array([float(v) for v in fwd(lon, lat)]); s.z = ground
        s.way = {k: np.column_stack(fwd([a for a, b in v], [b for a, b in v])).astype('f8') for k, v in json.load(open(os.path.join(os.path.dirname(__file__), file))).items()}
    def at(s, x, y): return s.O + (x, y)
    def poly(s, name): return Polygon(s.way[name]).buffer(0).simplify(.15)          # a door's node does not part a wall in two
    def line(s, *names):
        """Mapped pieces of one track, end to end in the order given; '-' before a name runs it backwards."""
        out = []
        for n in names:
            q = s.way[n.lstrip('-')]; q = q[::-1] if n[0] == '-' else q; out += list(q[1:] if out and np.hypot(*(q[0] - out[-1])) < .6 else q)
        return np.array(out)


# ------------------------------------------------------------------ solids
def solid(m, v, f):
    """A closed solid, turned outward as a whole."""
    v, f = np.asarray(v, 'f8'), np.asarray(f, 'i8').reshape(-1, 3); t = v[f] - v.mean(0)
    m.add(v, f if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() > 0 else f[:, ::-1])


def rings(m, R, closed=False):
    """A solid through rings of points, its ends capped (each ring convex) or, closed, run round to its start."""
    R = np.asarray(R, 'f8'); n, k = R.shape[:2]; a = np.arange(k); j = (a + 1) % k; f = []
    for i in range(n if closed else n - 1): b = (i + 1) % n; f.append(np.column_stack([i * k + a, i * k + j, b * k + j, i * k + a, b * k + j, b * k + a]).reshape(-1, 3))
    if not closed:
        c = np.column_stack([np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)]); f += [c[:, ::-1], c + (n - 1) * k]
    solid(m, R.reshape(-1, 3), np.concatenate(f))


def turned(m, c, prof, n=12, phase=0.0, z=0.0):
    """A turned solid about the point c: prof is (radius, height above z), from the bottom up."""
    t = phase + np.arange(n) * 2 * np.pi / n; rings(m, [np.column_stack([c[0] + max(r, .015) * np.cos(t), c[1] + max(r, .015) * np.sin(t), np.full(n, z + h)]) for r, h in prof])


def gores(ms, c, prof, n=16, phase=0.0, z=0.0):
    """A turned roof in stripes: n wedges, each a solid, in the meshes ms turn about. prof from the rim up to the peak."""
    for i in range(n):
        t = phase + np.array([i, i + 1]) * 2 * np.pi / n; q = [(r, h) for r, h in prof if r > .06]; v = [[c[0], c[1], z + q[0][1]], [c[0], c[1], z + prof[-1][1]]]; f = [[0, 3, 2]]
        for r, h in q: v += [[c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + h] for a in t]
        for a in range(2, 2 * len(q), 2): f += [[a, a + 1, a + 3], [a, a + 3, a + 2], [0, a, a + 2], [0, a + 3, a + 1]]
        e = 2 * len(q); f += [[e, e + 1, 1], [0, e, 1], [0, 1, e + 1]]; solid(ms[i % len(ms)], v, f)


def rod(m, a, b, w=.15, d=None):
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = b - a; side = np.array([0, 1., 0]) if np.hypot(*e[:2]) < 1e-6 else np.array([-e[1], e[0], 0.])
    m.beam(a, b, side, w, d or w)


def pt(c, z): return np.array([c[0], c[1], z], 'f8')
def slab(m, poly, z0, z1):
    """A plan in the map's metres raised from z0 to z1, which may be a surface z(x, n)."""
    FLAT.relief(m, poly, z1, z0)
def spire(m, ring, z0, z1, taper=0.0):
    """A ring in the map's metres from z0 up to z1, drawn in by taper: a pyramid, a hipped cap."""
    r = np.asarray(ring, 'f8'); c = r.mean(0); rings(m, [np.column_stack([c + (r - c) * k, np.full(len(r), z)]) for k, z in ((1, z0), (max(taper, .01), z1))])
def square(c, a, bearing=0.0, b=None):
    """A rectangle a by b about c (half sides), a across the bearing."""
    F = Floor(*c, bearing); b = a if b is None else b; return F.P(np.array([-a, a, a, -a]), np.array([-b, -b, b, b]), 0)[:, :2]
def ngon(c, r, n=8, phase=0.0): t = phase + np.arange(n) * 2 * np.pi / n; return np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)])


def walls(poly, z=0.0):
    """A Wall at the middle of each side of an outline, facing out, with half its length."""
    r = np.asarray(Polygon(poly).exterior.coords if not isinstance(poly, Polygon) else poly.exterior.coords)[:-1]
    if not Polygon(r).exterior.is_ccw: r = r[::-1]
    for a, b in zip(r, np.roll(r, -1, axis=0)):
        h = np.hypot(*(b - a)) / 2
        if h < .05: continue
        W = Wall.__new__(Wall); W.O = np.array([*(a + b) / 2, z]); W.U = np.array([*(b - a) / (2 * h), 0.]); W.N = np.array([W.U[1], -W.U[0], 0.]); yield W, h


def wall_of(a, b, z=0.0): return next(walls_line(a, b, z))
def walls_line(a, b, z):
    a, b = np.asarray(a, 'f8')[:2], np.asarray(b, 'f8')[:2]; W = Wall.__new__(Wall); h = np.hypot(*(b - a)) / 2
    W.O = np.array([*(a + b) / 2, z]); W.U = np.array([*(b - a) / (2 * h), 0.]); W.N = np.array([W.U[1], -W.U[0], 0.]); W.half = h; yield W


def gothic(u, w0, w1, hw, n=5):
    """A pointed arch's outline: its two sides struck from beyond the middle."""
    spring = w1 - 1.3 * hw; R = (hw * hw + (w1 - spring) ** 2) / (2 * hw); t1 = math.asin((w1 - spring) / R); q = [(hw - R + R * math.cos(t), spring + R * math.sin(t)) for t in np.linspace(0, t1, n)]
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + a, b) for a, b in q] + [(u - a, b) for a, b in q[-2::-1]])
def round_head(u, w0, w1, hw, n=9): t = np.linspace(0, np.pi, n); return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + hw * math.cos(q), w1 - hw + hw * math.sin(q)) for q in t])


def strokes(W, m, letters, text, x, w, h, wide, gap, thick, d1, d0, rise=None, lean=None):
    """Lettering as strokes, a bar for each: letters gives each one's lines in a box 0.8 wide and 1 high; thick is half a stroke."""
    for ch in text:
        if ch != ' ':
            base = w + (float(rise(x + wide * .4)) if rise else 0); t = lean(x + wide * .4) if lean else 0; c, k = math.cos(t), math.sin(t)
            for st in letters[ch]:
                q = [np.array([x + (a - .4) * wide * c + b * h * k + .4 * wide, base - (a - .4) * wide * k + b * h * c]) for a, b in st]
                round_ = np.hypot(*(q[0] - q[-1])) < 1e-6
                for i, (a, b) in enumerate(zip(q, q[1:])):                              # a stroke's own ends are square, and its joints only just meet
                    e = (b - a) / np.hypot(*(b - a)) * thick; n = np.array([-e[1], e[0]]); j, k_ = (1 if i == 0 and not round_ else .45), (1 if i == len(q) - 2 and not round_ else .45); W.relief(m, Polygon([a - e * j - n, b + e * k_ - n, b + e * k_ + n, a - e * j + n]), d1, d0)
        x += wide + gap if ch != ' ' else wide * .75
    return x


CAPS = {'A': [[(0, 0), (.4, 1), (.8, 0)], [(.17, .36), (.63, .36)]], 'C': [[(.8, .85), (.6, 1), (.2, 1), (0, .8), (0, .2), (.2, 0), (.6, 0), (.8, .15)]], 'D': [[(0, 0), (0, 1), (.5, 1), (.8, .75), (.8, .25), (.5, 0), (0, 0)]],
        'E': [[(.75, 1), (0, 1), (0, 0), (.75, 0)], [(0, .5), (.6, .5)]], 'F': [[(.75, 1), (0, 1), (0, 0)], [(0, .5), (.6, .5)]], 'H': [[(0, 0), (0, 1)], [(.8, 0), (.8, 1)], [(0, .5), (.8, .5)]], 'I': [[(.4, 0), (.4, 1)]],
        'K': [[(0, 0), (0, 1)], [(.8, 1), (0, .4)], [(.3, .62), (.8, 0)]], 'L': [[(0, 1), (0, 0), (.72, 0)]], 'N': [[(0, 0), (0, 1), (.8, 0), (.8, 1)]], 'O': [[(.2, 0), (0, .2), (0, .8), (.2, 1), (.6, 1), (.8, .8), (.8, .2), (.6, 0), (.2, 0)]],
        'P': [[(0, 0), (0, 1), (.58, 1), (.8, .84), (.8, .6), (.58, .44), (0, .44)]], 'R': [[(0, 0), (0, 1), (.58, 1), (.8, .84), (.8, .6), (.58, .44), (0, .44)], [(.36, .44), (.8, 0)]],
        'S': [[(.8, .85), (.6, 1), (.2, 1), (0, .82), (0, .62), (.2, .52), (.6, .48), (.8, .38), (.8, .18), (.6, 0), (.2, 0), (0, .15)]], 'T': [[(0, 1), (.8, 1)], [(.4, 1), (.4, 0)]], 'U': [[(0, 1), (0, .22), (.2, 0), (.6, 0), (.8, .22), (.8, 1)]],
        'Y': [[(0, 1), (.4, .5), (.8, 1)], [(.4, .5), (.4, 0)]], 'G': [[(.8, .85), (.6, 1), (.2, 1), (0, .8), (0, .2), (.2, 0), (.6, 0), (.8, .2), (.8, .48), (.5, .48)]], 'B': [[(0, 0), (0, 1), (.55, 1), (.75, .87), (.75, .63), (.55, .52), (0, .52)], [(.55, .52), (.8, .38), (.8, .14), (.58, 0), (0, 0)]]}


# ------------------------------------------------------------------ track
def spaced(pts, step, closed=False):
    """A mapped line rounded (Catmull-Rom) and cut every `step` metres or so."""
    p = np.asarray(pts, 'f8')
    if closed and np.hypot(*(p[0] - p[-1])) < .5: p = p[:-1]
    n = len(p); q = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, n + (1 if closed else 0)):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        for t in np.linspace(0, 1, 8, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [out[0] if closed else p[-1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]; k = max(2, int(round(s[-1] / step)))
    d = np.linspace(0, s[-1], k + 1)[:k if closed else None]; return np.column_stack([np.interp(d, s, out[:, 0]), np.interp(d, s, out[:, 1])]), d, s[-1]


def heights(d, knots):
    """Heights along a track from (distance, height) pairs, level at each: hills and hollows."""
    x, z = np.array(knots, 'f8').T; i = np.clip(np.searchsorted(x, d, side='right') - 1, 0, len(x) - 2); t = np.clip((d - x[i]) / (x[i + 1] - x[i]), 0, 1); return z[i] + (z[i + 1] - z[i]) * (1 - np.cos(np.pi * t)) / 2


def sides(P, closed=False):
    """At each point of a line in space: the way along, the way across (level) and the way up."""
    e = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); e = e / np.linalg.norm(e, axis=1, keepdims=True); s = np.column_stack([e[:, 1], -e[:, 0], np.zeros(len(e))])
    l = np.linalg.norm(s, axis=1, keepdims=True)
    for i in range(len(s)):
        if l[i] < .05: s[i] = s[i - 1] if i else (1, 0, 0)          # straight up: keep the last way across
        else: s[i] /= l[i]
    return e, s, np.cross(s, e)


def sweep(m, P, w, h, out=0.0, up=0.0, closed=False):
    """A bar w wide and h deep along a line, `out` to its right and `up` above it."""
    e, s, u = sides(P, closed); c = P + s * out + u * up; rings(m, np.stack([c - s * w / 2 - u * h / 2, c + s * w / 2 - u * h / 2, c + s * w / 2 + u * h / 2, c - s * w / 2 + u * h / 2], 1), closed)


def track(rail, tie, P, gauge=1.0, r=.14, every=2, spine=None, closed=False, deep=.5):
    """Two rails on ties, over a spine if there is one."""
    for k in (-1, 1): sweep(rail, P, r, r, k * gauge / 2, 0, closed)
    e, s, u = sides(P, closed)
    if spine: sweep(spine, P, .32, .32, 0, -deep, closed)
    for i in range(0, len(P), every): tie.beam(P[i] - s[i] * gauge * .6 - u[i] * .1, P[i] + s[i] * gauge * .6 - u[i] * .1, u[i], .1, .16)


def posts(m, P, z0, every, w=.35, out=0.0, lean=0.0, skip=lambda q: False, closed=False, foot=.25):
    """Steel columns under a track, every so many points: one, with a raking stay if it leans."""
    e, s, u = sides(P, closed)
    for i in range(0, len(P), every):
        a = P[i] + s[i] * out - UP * foot
        if a[2] - z0 < 1.0 or skip(a): continue
        rod(m, pt(a + s[i] * (.0 if not lean else out * .2), z0 - .5), a, w)
        if lean and a[2] - z0 > 4: rod(m, pt(a + s[i] * lean * (a[2] - z0), z0 - .5), a - UP * .3, w * .75)


def trestle(m, P, z0, width=3.0, storey=3.6, w=.24, closed=True, both=True, brace=True):
    """A timber trestle: a pair of posts at each point, level ties up the height, and crossed braces along its sides."""
    e, s, u = sides(P, closed); n = len(P); L = [P + s * k * width / 2 for k in (-1, 1)]
    for i in range(n):
        j = (i + 1) % n; top = P[i, 2] - .2; lev = np.arange(z0 + storey, top - 1.2, storey)
        for q in L: rod(m, pt(q[i], z0 - .6), pt(q[i], top + 1.1), w)
        for z in lev: rod(m, pt(L[0][i], z), pt(L[1][i], z), .14)
        if (not closed and i == n - 1) or not brace: continue
        for q in (L if both else L[1:]):
            for z in lev: rod(m, pt(q[i], z), pt(q[j], z), .14)
            zs = [z0, *lev, top]
            for k, (a, b) in enumerate(zip(zs, zs[1:])):
                if b - a < 1: continue
                b1 = min(b, P[j, 2] - .2); a1 = min(a, b1 - .3)
                rod(m, pt(q[i], a), pt(q[j], b1), .15) if (i + k) % 2 else rod(m, pt(q[i], b), pt(q[j], a1), .15)


# ------------------------------------------------------------------ wheels and masts
def lattice(m, c, z0, z1, a, bay=1.6, post=.2, tie=.1, bearing=0.0, top=None):
    """A square lattice mast a metres half across, drawn in to `top` at its head."""
    n = max(1, int(round((z1 - z0) / bay))); A = lambda z: a + ((top or a) - a) * (z - z0) / (z1 - z0); q = [np.column_stack([square(c, A(z), bearing), np.full(4, z)]) for z in np.linspace(z0, z1, n + 1)]
    for k in range(4): rod(m, q[0][k], q[-1][k], post)
    for i in range(n):
        for k in range(4): j = (k + 1) % 4; rod(m, q[i][k], q[i + 1][j] if (i + k) % 2 else q[i + 1][k], tie) if False else rod(m, *((q[i][k], q[i + 1][j]) if i % 2 else (q[i][j], q[i + 1][k])), tie); rod(m, q[i + 1][k], q[i + 1][j], tie)


def big_wheel(W, R, axle, n, steel, rim, car, half=1.0, spoke=.1, ring=.16, rings_at=(1.0, .8), cross=True):
    """A big wheel in the plane of the Wall W: two rims on spokes, and at each joint car(place) hung from a pin between them."""
    t = np.pi / 2 + np.arange(n) * 2 * np.pi / n; at = lambda r, k, d: W.P(r * math.cos(t[k % n]), axle + r * math.sin(t[k % n]), d)
    for d in (-half, half):
        for r in rings_at:
            T = np.linspace(0, 2 * np.pi, 48, endpoint=False); w = .17 if r == 1.0 else .12; q = np.stack([W.P((R * r + a) * np.cos(T), axle + (R * r + a) * np.sin(T), d + b) for a, b in ((-w, -w), (w, -w), (w, w), (-w, w))], 1); rings(rim if r != 1.0 else steel, q, True)
        for k in range(n):
            steel.beam(at(.6, k, d * .7), at(R, k, d), W.N, spoke, spoke)
            if cross: steel.beam(at(R * rings_at[-1], k, d), at(R, k + 1, d), W.N, .09, .09)
    for k in range(n): steel.beam(at(R, k, -half), at(R, k, half), UP if abs(math.sin(t[k])) < .7 else W.U, .14, .14); car(at(R, k, 0), k)
    T = np.linspace(0, 2 * np.pi, 10, endpoint=False); rings(steel, [W.P(.8 * np.cos(T), axle + .8 * np.sin(T), d) for d in (-half * 1.3, half * 1.3)])
