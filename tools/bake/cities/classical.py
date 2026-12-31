"""What Melbourne's hand-built classical landmarks share (cities/melbourne_shrine.py and its neighbours): a frame to draw a
building in, along its own axes, and the parts of the orders: columns, entablatures, pediments, balustrades, urns, steps,
arcades and framed windows. Everything is painted pieces (cities/painted.py), closed and wound outward.

`Frame` stands at (lon, lat) with +a along `axis` (degrees east of north) and +b to its right, both in metres, and heights in
metres AHD, the datum of the ground and of the City of Melbourne's surveyed footprints; so a level here can be read straight
against either.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely import transform as _transform, get_parts
from geo import fwd
from cities.painted import Wall
from cities.sydney_landmarks import UP, wind_outward

SIDES = {'N': 0, 'E': 90, 'S': 180, 'W': 270}          # of the frame, not of the compass: 'N' faces +a, 'E' faces +b


class Frame:
    def __init__(s, lon, lat, axis):
        x, n = fwd(lon, lat); t = math.radians(axis); s.O = np.array([float(x), float(n), 0.])
        s.A = np.array([math.sin(t), math.cos(t), 0.]); s.B = np.array([s.A[1], -s.A[0], 0.]); s._plan = s.wall(0, 0, 'N')
    def wall(s, b, a, side, z=0.0):
        """The Wall through (b, a) facing a side of the frame (or degrees clockwise from +a); its u runs to the right of
        someone looking at it: -b on N, +a on E, +b on S, -a on W."""
        t = math.radians(SIDES.get(side, side)); w = Wall.__new__(Wall); w.O = s.O + s.B * b + s.A * a + UP * z
        w.N = s.A * math.cos(t) + s.B * math.sin(t); w.U = np.array([-w.N[1], w.N[0], 0.]); return w
    def faces(s, box4, z=0.0):
        """(side, the Wall at the middle of it, half its length) for each side of (b0, b1, a0, a1)."""
        b0, b1, a0, a1 = box4; bm, am = (b0 + b1) / 2, (a0 + a1) / 2
        return [('N', s.wall(bm, a1, 'N', z), (b1 - b0) / 2), ('E', s.wall(b1, am, 'E', z), (a1 - a0) / 2),
                ('S', s.wall(bm, a0, 'S', z), (b1 - b0) / 2), ('W', s.wall(b0, am, 'W', z), (a1 - a0) / 2)]
    def plan(s, m, ring, z0, z1, taper=1.0, about=None):
        """A solid on a ring of (b, a) from z0 to z1, its top scaled by taper."""
        s._plan.prism(m, [(-b, a) for b, a in ring], z0, z1, taper, None if about is None else (-about[0], about[1]))
    def block(s, m, box4, z0, z1, grow=0.0): s.plan(m, ring(box4, grow), z0, z1)
    def extrude(s, m, poly, z0, z1):
        """A polygon in (b, a), holes and all, raised from z0 to z1."""
        from cities.melbourne_com import prism
        for q in get_parts(poly):
            if q.geom_type != 'Polygon' or q.area < 1e-3: continue
            v, f = prism(_transform(q, lambda c: s.O[:2] + c[:, :1] * s.B[:2] + c[:, 1:2] * s.A[:2]), z0, z1, True)
            _, at, to = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True); m.add(v[at], to.reshape(-1)[f])   # walls and caps share their corners
    def frustum(s, m, lo, hi, z0, z1):
        """A roof's slopes from the rectangle lo at z0 in to the rectangle hi at z1 (a line, for a ridge)."""
        P = lambda q, z: [s.O + s.B * b + s.A * a + UP * z for b, a in ring(q)]
        v = np.array(P(lo, z0) + P(hi, z1)); f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]]
        for i in range(4): j = (i + 1) % 4; f += [[i, j, 4 + j], [i, 4 + j, 4 + i]]
        keep = [t for t in f if np.linalg.norm(np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])) > 1e-6]
        m.add(v, wind_outward(v, np.array(keep)))
    def hip(s, m, box4, z0, z1):
        """A hipped roof, its ridge along the longer side."""
        b0, b1, a0, a1 = box4; h = min(b1 - b0, a1 - a0) / 2 - .02; s.frustum(m, box4, (b0 + h, b1 - h, a0 + h, a1 - h), z0, z1)
    def steps(s, m, b0, b1, a0, a1, z0, z1, n, side, foot):
        """A flight of n steps in the rectangle, climbing from z0 to z1 away from the side it faces, solid down to foot."""
        for i in range(n):
            t = i / n; z = z0 + (z1 - z0) * (i + 1) / n
            q = {'N': (b0, b1, a0, a1 - (a1 - a0) * t), 'S': (b0, b1, a0 + (a1 - a0) * t, a1),
                 'E': (b0, b1 - (b1 - b0) * t, a0, a1), 'W': (b0 + (b1 - b0) * t, b1, a0, a1)}[side]
            s.block(m, q, foot if i == 0 else z - (z1 - z0) / n - .02, z)
    # ---- the orders
    def doric(s, m, b, a, r, z0, z1, flutes=16):
        """A fluted Greek Doric column, no base: shaft, echinus, abacus."""
        h = z1 - z0; t = np.arange(flutes * 2) * math.pi / flutes; k = np.where(np.arange(flutes * 2) % 2, .90, 1.0) * r
        s.plan(m, list(zip(b + k * np.cos(t), a + k * np.sin(t))), z0, z1 - .085 * h, taper=.80, about=(b, a))
        s.plan(m, gon(b, a, r * .82, 12), z1 - .085 * h, z1 - .045 * h, taper=1.42, about=(b, a))
        s.block(m, (b - r * 1.2, b + r * 1.2, a - r * 1.2, a + r * 1.2), z1 - .045 * h, z1)
    def corinthian(s, m, b, a, r, z0, z1, n=10):
        """A plain column on a base, with a leafy capital read as a flaring bell under its abacus."""
        q = lambda k: (b - r * k, b + r * k, a - r * k, a + r * k); h = z1 - z0; cap = min(2.3 * r, .14 * h)
        s.block(m, q(1.35), z0, z0 + .35 * r); s.plan(m, gon(b, a, 1.2 * r, n), z0 + .35 * r, z0 + .8 * r)
        s.plan(m, gon(b, a, r, n), z0 + .8 * r, z1 - cap, taper=.86, about=(b, a))
        s.plan(m, gon(b, a, .9 * r, 8), z1 - cap, z1 - .15 * cap, taper=1.42, about=(b, a)); s.block(m, q(1.35), z1 - .15 * cap, z1)
    def cornice(s, m, box4, z0, z1, out, dentil=0.0, skip=()):
        """A cornice round a part, stepping out as it climbs, with blocks under it every `dentil` metres."""
        h = z1 - z0; s.block(m, box4, z0, z0 + .3 * h, out * .3); s.block(m, box4, z0 + .55 * h, z1 - .2 * h, out * .85); s.block(m, box4, z1 - .2 * h, z1, out)
        s.block(m, box4, z0 + .3 * h, z0 + .55 * h, out * .3)
        if not dentil: return
        for side, W, half in s.faces(box4):
            if side in skip: continue
            n = max(1, round(2 * half / dentil))
            for i in range(n):
                u = -half + (i + .5) * 2 * half / n; W.box(m, u - dentil * .22, u + dentil * .22, z0 + .3 * h, z0 + .56 * h, 0, out * .72)
    def urn(s, m, b, a, z, h=.95):
        """The turned finial on a parapet's pier: a foot, a bowl and a knob."""
        r = .27 * h; s.plan(m, gon(b, a, r * .6, 4), z, z + .3 * h, taper=.6, about=(b, a)); s.plan(m, gon(b, a, r * .5, 6), z + .3 * h, z + .65 * h, taper=2.0, about=(b, a))
        s.plan(m, gon(b, a, r, 6), z + .65 * h, z + h, taper=.15, about=(b, a))
    def ball(s, m, b, a, z, r=.26):
        for (z0, k0), (z1, k1) in (((0, .5), (.8, 1.)), ((.8, 1.), (1.9, .4))): s.plan(m, gon(b, a, r * k0, 6), z + z0 * r, z + z1 * r, taper=k1 / k0, about=(b, a))
    def balustrade(s, m, box4, z, h=1.0, inset=.25, bay=3.2, skip=(), top=None, solid=False, balusters=.62):
        """A balustrade round a part's roof: a kerb, a rail, piers about every `bay` metres and turned balusters between.
        top: what stands on the piers, 'urn', 'ball' or nothing. balusters: their spacing; solid: a plain parapet instead."""
        for side, W, half in s.faces(box4):
            if side in skip: continue
            W = W.moved(d=-inset); half -= inset; n = max(1, round(2 * half / bay)); st = 2 * half / n
            if solid: W.box(m, -half, half, z, z + h - .14, -.15, .15)
            else: W.box(m, -half, half, z, z + .18, -.17, .17)
            W.box(m, -half - .2, half + .2, z + h - .16, z + h, -.2, .2)
            for i in range(n + 1):
                u = -half + i * st; W.box(m, u - .24, u + .24, z, z + h + .05, -.24, .24)
                if top and i < n: P = W.P(u, 0, 0) - s.O; (s.urn if top == 'urn' else s.ball)(m, float(P @ s.B), float(P @ s.A), z + h + .05)
                if i == n or solid: continue
                k = max(1, int((st - .5) / balusters))
                for j in range(k): c = u + .24 + (st - .48) * (j + .5) / k; W.box(m, c - .075, c + .075, z + .18, z + h - .16, -.075, .075)


def ring(box4, grow=0.0): b0, b1, a0, a1 = box4; g = grow; return [(b0 - g, a0 - g), (b1 + g, a0 - g), (b1 + g, a1 + g), (b0 - g, a1 + g)]
def gon(b, a, r, n=8): t = (np.arange(n) + .5) * 2 * math.pi / n; return list(zip(b + r * np.cos(t), a + r * np.sin(t)))
def arch(u, w0, w1, hw, n=9):
    """A round-headed opening's outline, from w0 to its crown at w1."""
    t = np.linspace(0, math.pi, n); return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + hw * math.cos(q), w1 - hw + hw * math.sin(q)) for q in t])


def window(W, u, w0, w1, hw, trim, glass, head='hood', d=0.0, bars=True):
    """A framed window on wall W: glass set in an architrave, over it nothing, a hood on brackets, or a pediment; round-headed
    if head is 'arch'."""
    hole = arch(u, w0, w1, hw) if head == 'arch' else rect(u - hw, w0, u + hw, w1); f = .2
    out = arch(u, w0, w1 + f, hw + f) if head == 'arch' else rect(u - hw - f, w0 - .02, u + hw + f, w1 + f)
    W.relief(trim, out.difference(hole), d + .16, d - .1); W.relief(glass, hole, d + .05, d - .1)
    if bars: W.box(trim, u - hw, u + hw, (w0 + w1) / 2 - .04, (w0 + w1) / 2 + .04, d - .05, d + .1)
    if head == 'arch': W.box(trim, u - .14, u + .14, w1 - .05, w1 + f + .14, d - .1, d + .26); return
    W.box(trim, u - hw - .38, u + hw + .38, w0 - .22, w0, d - .1, d + .3)                      # the sill
    if head in ('hood', 'pediment'):
        for e in (-1, 1): W.box(trim, u + e * (hw + .32) - .12, u + e * (hw + .32) + .12, w1 - .5, w1 + .3, d - .1, d + .26)
        W.box(trim, u - hw - .55, u + hw + .55, w1 + .3, w1 + .5, d - .1, d + .45)
    if head == 'pediment':
        x = hw + .55; W.relief(trim, Polygon([(u - x, w1 + .5), (u + x, w1 + .5), (u, w1 + .5 + .42 * x)]), d + .3, d - .1)
        for e in (-1, 1): W.relief(trim, Polygon([(u + e * x, w1 + .5), (u, w1 + .5 + .42 * x), (u, w1 + .68 + .42 * x), (u + e * (x + .1), w1 + .64)]), d + .48, d - .1)
