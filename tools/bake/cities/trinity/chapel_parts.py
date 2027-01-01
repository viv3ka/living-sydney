"""The parts the Horsfall Chapel is drawn with (cities/trinity/chapel.py): pointed outlines traced from photographs, brick orders, tracery drawn as
strokes of stone, quoined lights, gableted buttresses. A `side` is a list of (out, up) from the springing to the crown, for one half of an arch."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
from cities.melbourne_cathedral import pointed
from cities.melbourne_forum import loft


def arched(side, foot):
    """The opening under an arch: its `side`, mirrored, over jambs down to `foot`."""
    s = [(x, z) for x, z in side]; return Polygon([(-s[0][0], foot), (s[0][0], foot)] + s + [(-x, z) for x, z in s[-2::-1]])


def eased(side, n):
    """The same half arch through n points evenly spaced along a smooth curve, so that rings between two arches are fair."""
    p = np.array(side, 'f8'); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, t[-1], n); return [(float(x), float(z)) for x, z in zip(PchipInterpolator(t, p[:, 0])(q), PchipInterpolator(t, p[:, 1])(q))]


def spurs(W, m, c, h, z, front, back, clip, low=-.34):
    """The cusps of one light, c its middle and h its half width: solid spurs from each jamb, a pair under the head and a pair below."""
    for e in (-1, 1):
        for dz, q in ((0, ((1, .2), (.82, .13), (.6, .13), (.42, .05), (.4, -.06), (.56, 0), (.8, -.02), (1, -.1))), (low, ((1, .14), (.8, .12), (.58, .06), (.4, -.08), (.42, -.15), (.6, -.08), (.82, -.07), (1, -.2)))):
            for g in polys(Polygon([(c + e * h * x, z + dz + y) for x, y in q]).intersection(clip)): W.relief(m, g.simplify(.002), front, back)


def between(A, B, t): return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(A, B)]


def polys(q): return [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > .0015]


def halves(W, m, q, front, back):
    """A ring or a pierced surround in two solids that meet on its middle line: in one, the middle distance melts it shut over its glass."""
    for x in (-9, 0):
        for g in polys(q.intersection(rect(x, -99, x + 9, 99))): W.relief(m, g.simplify(.001), front, back)


def panels(W, m, wall, us, zs, front, back):
    """A pierced wall in panels cut along us and zs. In one piece its front is long slivers, which the bake's rounding tips a little out of plane, each
    its own way, and the sun picks them out as a fan of lines; cut at every pier, sill and springing they are short, and the cuts do not show."""
    u0, z0, u1, z1 = wall.bounds; us, zs = ([a] + sorted(x for x in q if a < x < b) + [b] for q, a, b in ((us, u0, u1), (zs, z0, z1)))
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            for g in polys(wall.intersection(rect(a, c, b, d))): W.relief(m, g.simplify(.001), front, back)


def coursed(k, m, b, a, prof, h=.35, lap=.014):
    """A turned stone piece through (face, height) in courses about `h` high, each standing a hair proud of the one above it, as one solid."""
    n = max(1, round((prof[-1][1] - prof[0][1]) / h)); z = np.linspace(prof[0][1], prof[-1][1], n + 1); f = lambda y: float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof])); q = []
    for lo, hi in zip(z, z[1:]): q += [(f(lo) + lap, lo + .004), (f(hi) + (lap if hi < z[-1] else 0), hi - .004)]
    k.turned(m, b, a, q)


def pier(W, stones, mortar, hw, z0, z1, depth, n, first=0):
    """A pier of n courses of solid stones, each as deep as the pier: by turns one across its face and two, their joint off the middle and crossing over."""
    W.box(mortar, -hw + .04, hw - .04, z0, z1, -depth + .04, -.04); h = (z1 - z0) / n; g = .008
    for i in range(n):
        lo, hi = z0 + i * h + g, z0 + (i + 1) * h - g; j = (None, .1, None, -.1)[(i + first) % 4]
        for t, (a, b) in enumerate(((-hw, hw),) if j is None else ((-hw, j - g), (j + g, hw))): W.box(stones[(i * 5 + t * 2 + first) % 7 % len(stones)], a, b, lo, hi, -depth, 0)


def ashlar(W, stones, mortar, wall, z0, h, joints, front, back):
    """A wall's outline cut into courses h high from z0 and into stones along them, the joints of one course over the stones of the next."""
    W.relief(mortar, wall.simplify(.001), front - .04, back + .04); _, lo, _, hi = wall.bounds; i = 0
    while z0 + i * h < hi:
        row = wall.intersection(rect(-9, z0 + i * h + .008, 9, z0 + (i + 1) * h - .008)); us = [-9] + list(joints[i % len(joints)]) + [9]; i += 1
        for t, (a, b) in enumerate(zip(us, us[1:])):
            for g in polys(row.intersection(rect(a + .008, 0, b - .008, 99))): W.relief(stones[(i * 3 + t * 2) % 7 % len(stones)], g.simplify(.002), front, front - .2)


def parapet(k, m, b, a, r, z):
    """The turrets' battlement: on each face four upright stones with a narrow slot between, their fronts hollowed in a curve under a lip, and the
    corners mitred; z is the top of the plain band they stand on."""
    half = np.tan(np.pi / 8); prof = ((.0, z - .02), (.035, z + .14), (.09, z + .235), (.095, z + .285))
    for i in range(8):
        W = k.F.wall(b, a, i * 45)
        for j in range(4):
            edge = lambda d, t: (r + d) * half * (t / 2 - 1) + (0 if t in (0, 4) else (.018 if t == j else -.018))
            loft(m, [[W.P(u, y, w) for u, w in ((edge(d, j), r + d), (edge(d, j + 1), r + d), (edge(-.2, j + 1), r - .2), (edge(-.2, j), r - .2))] for d, y in prof])


def scroll(W, m, s=1.0, flip=1):
    """A carved stop: a block under a bold volute like a fern's frond, broken leaf below. s: its size, flip: which way it curls."""
    q = lambda pts: Polygon([(flip * s * x, s * z) for x, z in pts]); ring = Point(flip * .01 * s, .09 * s).buffer(.135 * s, quad_segs=3).difference(q([(.0, .05), (.2, -.02), (.2, -.2), (.0, -.2)]))
    W.relief(m, rect(-.14 * s, -.2 * s, .14 * s, .19 * s), .1 * s, -.1); W.relief(m, ring.difference(Point(flip * .025 * s, .085 * s).buffer(.07 * s, quad_segs=2)), .24 * s, .05 * s); W.relief(m, Point(flip * .03 * s, .085 * s).buffer(.035 * s, quad_segs=2), .25 * s, .05 * s)
    for p, d in ((((-.15, .02), (-.05, -.02), (-.04, -.12), (-.08, -.2), (-.14, -.16), (-.17, -.07)), .19), (((-.03, -.05), (.06, -.04), (.08, -.14), (.03, -.24), (-.02, -.17)), .23), (((.08, -.01), (.15, -.03), (.16, -.12), (.11, -.18), (.09, -.1)), .17)): W.relief(m, q(p), d * s, 0)


def strokes(W, m, lines, w, front, back, clip=None, both=True):
    """Bars of stone `w` wide along lines of (u, z), each its own solid; both: and their mirror images."""
    for L in lines:
        for e in ((1, -1) if both and any(abs(p[0]) > 1e-6 for p in L) else (1,)):
            q = LineString([(e * x, z) for x, z in L]).buffer(w / 2, cap_style='flat', join_style='mitre', mitre_limit=2).simplify(.002)
            for g in polys(q.intersection(clip) if clip is not None else q): W.relief(m, g.simplify(.002), front, back)


def trefoil(u, z0, top, hw, k=None):
    """A cusped opening's outline: straight jambs, a round lobe to each side, and a taller one that comes to a point. k: how high the lobes are."""
    k = k or 1.9 * hw; s = [(hw, top - k), (.985 * hw, top - .8 * k), (.88 * hw, top - .65 * k), (.68 * hw, top - .59 * k), (.5 * hw, top - .63 * k), (.55 * hw, top - .46 * k), (.5 * hw, top - .3 * k), (.3 * hw, top - .16 * k), (.1 * hw, top - .07 * k), (0, top)]
    return Polygon([(u - hw, z0), (u + hw, z0)] + [(u + x, z) for x, z in s] + [(u - x, z) for x, z in s[-2::-1]])


def post(W, m, d, prof, n=8, u=0.0):
    """A turned shaft standing off a wall, through (radius, height)."""
    t = (np.arange(n) + .5) * 2 * np.pi / n; loft(m, [W.P(u + r * np.cos(t), np.full(n, z), d + r * np.sin(t)) for r, z in prof])


def boss(W, m, u, z, ru, rz, out, n=7):
    """A carved stop, blocked out: a knob that swells from the wall and rounds off."""
    t = np.arange(n) * 2 * np.pi / n; loft(m, [W.P(u + ru * r * np.cos(t), z + rz * r * np.sin(t), np.full(n, d)) for r, d in ((.8, -.1), (.95, .3 * out), (1, .55 * out), (.7, .85 * out), (.3, out))])


def orders(W, lit, shade, A, B, foot, n, d, back, hollow=.34):
    """n rings of moulded brick from the outline A at the face to B at depth d: each a flat roll and, outside it, a hollow in shadow."""
    for i in range(n):
        ring = lambda p, q: arched(between(A, B, p / n), foot).difference(arched(between(A, B, q / n), foot - 1)); f = -d * (i + .6) / n
        halves(W, shade, ring(i, i + hollow), f - .07, back); halves(W, lit, ring(i + hollow, i + 1), f, back)


def quoins(z0, spring, top, wide, narrow, hw, step=.36):
    """The toothed outline of the stones round a light: long and short up the jambs, then stepping in over the head."""
    n = max(2, round((spring - z0) / step)); h = (spring - z0) / n; b = [rect(-(wide if i % 2 == 0 else narrow), z0 + i * h, wide if i % 2 == 0 else narrow, z0 + (i + 1) * h) for i in range(n)]
    r = top - spring; return unary_union(b + [rect(-x, spring + p * r, x, spring + q * r) for x, p, q in ((wide if n % 2 == 0 else .97 * narrow, 0, .46), (.9 * narrow, .46, .85), (.5 * narrow, .85, 1.17))])


def light(W, stone, glass, foot, top, hw, transom=None, bands=None, teeth=None, deep=.3, net=True, rim=.3, ogee=True):
    """One tall light in an opening already cut through the wall: a moulded frame, its tracery, the glass, a transom with a small cusped light
    under it, and (teeth) quoins. rim: how much of the opening the frame takes; ogee: False for a head with cusps alone. bands: how far stone courses run each way at the transom and the sill."""
    o = pointed(0, foot, top, hw, 6); spring = top - 1.732 * hw; f = rim * hw; inner = o.buffer(-f, join_style='mitre').simplify(.002); g = hw - f
    halves(W, stone, o.difference(inner), -.1, -deep - .1); W.box(glass, -max(hw, .42), max(hw, .42), foot, top - .02, -deep - .06, -deep)
    if teeth: halves(W, stone, quoins(foot - .25, spring, top, *teeth, hw).difference(o.buffer(-.025, join_style='mitre').simplify(.002)), .03, -.13)                 # a little inside the brick's edge, so the two never share a plane
    W.relief(stone, rect(-hw, foot - .02, hw, foot + .12), -.05, -deep - .1)
    a = top - 1.27 * hw - (.72 if net else .5); t = a + (.48 if net else .32)                                           # the head: an ogee over its cusps (net: on a stem that runs up to the arch's point, an eye to each side)
    if ogee: strokes(W, stone, [[(g, a), (.9 * g, a + .36 * (t - a)), (.55 * g, a + .6 * (t - a)), (.2 * g, a + .8 * (t - a)), (0, t)]], .06, -.14, -deep, inner)
    spurs(W, stone, 0, g, a + .02, -.17, -deep, inner, -.22)
    if net: strokes(W, stone, [[(0, t - .06), (0, top)]], .055, -.14, -deep, inner); strokes(W, stone, [[(g, t + .06), (.6 * g, t), (.35 * g, t + .07)]], .045, -.17, -deep, inner)
    if transom:
        W.box(stone, -hw, hw, transom - .07, transom + .08, -deep, -.06); W.relief(stone, rect(-g, foot + .1, g, transom - .05).difference(trefoil(0, foot + .05, transom - .14, .78 * g)), -.15, -deep)
    if bands:
        for e in (-1, 1):
            for z in ((transom,) if transom else ()) + (foot - .12,): W.box(stone, *sorted((e * (teeth[1] - .02), e * bands)), z - .12, z + .11, -.1, .025)


def gablet_buttress(W, m, raked, shade, slope, z0, w, low, up, top, fin=None):
    """A brick buttress about u = 0: `low` (out, eaves, point) ends in a gablet, `up` (out, foot of its slope) over it is weathered back to the wall
    at `top`, its brick (`slope`) weathered dark. m: its flat faces; raked: the gablet, whose bricks slope. fin: (half width, out, foot, shoulder, point) of the pointed fillet that stands on the slope."""
    d0, e, p = low; d1, s = up; W.box(m, -w, w, z0, e, -.15, d0); W.relief(raked, Polygon([(-w, e), (w, e), (0, p)]), d0, -.1); W.box(m, -w + .01, w - .01, e - .3, s, -.15, d1)
    for i in range(3): h = .26 * i; W.relief(shade, Polygon([(-w * (.86 - h), e + .05 + h * (p - e) * .9), (0, e + .32 + h * (p - e) * .9), (w * (.86 - h), e + .05 + h * (p - e) * .9), (0, e + .24 + h * (p - e) * .9)]), d0 + .025, d0 - .05)     # its bricks run to a point
    W.moved(turn=90).relief(slope, Polygon([(-.1, s - .02), (d1 + .03, s - .02), (d1 + .03, s + .05), (.02, top), (-.1, top)]), w, -w)
    if fin: h, d, a, b, c = fin; W.relief(m, Polygon([(-h, a), (h, a), (h, b), (0, c), (-h, b)]), d, -.1)
