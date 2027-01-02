"""Masonry that Melbourne's corner buildings share (melbourne_corners.py): mouldings mitred round a plan, walls in blocks round their openings, balusters, columns, scrolls and plain
capitals in strokes. Every piece is a closed solid of few triangles, so that it holds in the distance (lod.py)."""
import math
import numpy as np
from shapely.geometry import LineString, Polygon
from cities.classical import gon
from cities.melbourne_manchester_unity import loft
from cities.sydney_landmarks import UP

LETTERS = {'I': [[(.5, 0), (.5, 1)]], 'M': [[(.06, 0), (.16, 1), (.5, .25), (.84, 1), (.94, 0)]], 'G': [[(.95, .85), (.7, 1), (.35, 1), (.05, .7), (.05, .3), (.35, 0), (.7, 0), (.95, .15), (.95, .48), (.62, .48)]], 'R': [[(.1, 0), (.1, 1), (.65, 1), (.85, .85), (.85, .65), (.65, .5), (.1, .5)], [(.5, .5), (.92, 0)]],
    'A': [[(.02, 0), (.5, 1), (.98, 0)], [(.2, .32), (.8, .32)]], 'T': [[(.5, 0), (.5, 1)], [(.02, 1), (.98, 1)]], 'O': [[(.35, 0), (.05, .3), (.05, .7), (.35, 1), (.65, 1), (.95, .7), (.95, .3), (.65, 0), (.35, 0)]], 'N': [[(.08, 0), (.08, 1), (.92, 0), (.92, 1)]], 'B': [[(.1, 0), (.1, 1), (.62, 1), (.82, .85), (.82, .67), (.62, .53), (.1, .53)], [(.62, .53), (.9, .38), (.9, .15), (.68, 0), (.1, 0)]],
    'C': [[(.95, .85), (.7, 1), (.35, 1), (.05, .7), (.05, .3), (.35, 0), (.7, 0), (.95, .15)]], 'U': [[(.08, 1), (.08, .3), (.3, 0), (.7, 0), (.92, .3), (.92, 1)]], 'S': [[(.9, .88), (.65, 1), (.3, 1), (.1, .8), (.2, .58), (.8, .42), (.9, .2), (.7, 0), (.35, 0), (.08, .12)]], 'E': [[(.85, 1), (.1, 1), (.1, 0), (.85, 0)], [(.1, .52), (.7, .52)]], 'D': [[(.1, 0), (.1, 1), (.55, 1), (.9, .7), (.9, .3), (.55, 0), (.1, 0)]],
    'H': [[(.08, 0), (.08, 1)], [(.92, 0), (.92, 1)], [(.08, .5), (.92, .5)]], 'L': [[(.1, 1), (.1, 0), (.85, 0)]], 'Y': [[(.05, 1), (.5, .5), (.95, 1)], [(.5, .5), (.5, 0)]], 'P': [[(.1, 0), (.1, 1), (.65, 1), (.88, .8), (.88, .65), (.65, .47), (.1, .47)]], '&': [[(.95, 0), (.2, .78), (.25, .95), (.45, 1), (.62, .85), (.5, .64)], [(.33, .48), (.1, .3), (.12, .1), (.35, 0), (.62, .06), (.9, .42)]],
    'F': [[(.85, 1), (.1, 1), (.1, 0)], [(.1, .52), (.7, .52)]], 'K': [[(.1, 0), (.1, 1)], [(.9, 1), (.1, .42)], [(.38, .62), (.95, 0)]], 'V': [[(.04, 1), (.5, 0), (.96, 1)]], 'W': [[(.02, 1), (.25, 0), (.5, .75), (.75, 0), (.98, 1)]], 'X': [[(.05, 0), (.95, 1)], [(.05, 1), (.95, 0)]], '.': [[(.45, 0), (.55, 0)]], '1': [[(.25, .8), (.55, 1), (.55, 0)]], '8': [[(.5, .52), (.15, .7), (.15, .88), (.35, 1), (.65, 1), (.85, .88), (.85, .7), (.5, .52), (.1, .35), (.1, .12), (.35, 0), (.65, 0), (.9, .12), (.9, .35), (.5, .52)]],
    '9': [[(.88, .6), (.6, .45), (.3, .45), (.1, .62), (.1, .85), (.3, 1), (.65, 1), (.88, .8), (.88, .3), (.65, 0), (.25, 0)]], '2': [[(.1, .78), (.3, 1), (.7, 1), (.9, .78), (.85, .55), (.1, 0), (.92, 0)]], '6': [[(.8, 1), (.35, .8), (.1, .4), (.1, .15), (.35, 0), (.65, 0), (.9, .18), (.9, .4), (.65, .55), (.3, .52), (.1, .35)]], '0': [[(.35, 0), (.08, .3), (.08, .7), (.35, 1), (.65, 1), (.92, .7), (.92, .3), (.65, 0), (.35, 0)]]}
WIDE = {'I': .3, 'M': 1.05, 'W': 1.15, 'O': .92, 'G': .85, 'C': .82, 'N': .85, 'E': .62, 'S': .62, 'T': .72, 'R': .72, 'L': .6, 'P': .66, 'B': .7, '.': .2, 'A': .82}
SQ = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def band(z0, z1, o0, o1=None, i=-.3):
    """A moulding's section: level to level, standing o0 out at its foot and o1 at its head."""
    return [(i, z0), (o0, z0), (o0 if o1 is None else o1, z1), (i, z1)]


class Kit:
    def __init__(s, F): s.F = F
    def at(s, b, a, z): return s.F.O + s.F.B * b + s.F.A * a + UP * z
    def ring(s, b, a, prof, m, n=12):
        """A turned piece about an upright: prof, (radius, level) from the foot up."""
        loft(m, [[s.at(x, y, z) for x, y in gon(b, a, r, n)] for r, z in prof])
    def belt(s, m, plan, prof, skip=()):
        """A moulding round a plan (counter-clockwise), an edge at a time, its ends mitred."""
        n = len(plan); nor = []
        for i in range(n): (x0, y0), (x1, y1) = plan[i], plan[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); nor.append(((y1 - y0) / L, (x0 - x1) / L))
        def corner(i, o): (ax, ay), (bx, by) = nor[i - 1], nor[i]; k = o / (1 + ax * bx + ay * by); return plan[i][0] + (ax + bx) * k, plan[i][1] + (ay + by) * k
        R = [[s.at(*corner(i, o), z) for o, z in prof] for i in range(n)]
        for i in range(n):
            if i not in skip: loft(m, [R[i], R[(i + 1) % n]])
    def brackets(s, m, plan, pitch, hw, prof, skip=(), back=-.1):
        """Brackets evenly along each edge of a plan: prof, (out, level) from the foot up."""
        for i, (x0, y0) in enumerate(plan):
            x1, y1 = plan[(i + 1) % len(plan)]; ln = math.hypot(x1 - x0, y1 - y0); n = round(ln / pitch)
            if i in skip or n < 1: continue
            dx, dy = (x1 - x0) / ln, (y1 - y0) / ln
            for j in range(n): t = (j + .5) * ln / n; loft(m, [[s.at(x0 + dx * (t + q * hw) + dy * o, y0 + dy * (t + q * hw) - dx * o, z) for q, o in ((-1, back), (1, back), (1, e), (-1, e))] for e, z in prof])


def run(W, m, u0, u1, prof, e0=0, e1=0):
    """A moulding along a wall; e0, e1: 1 where it turns an outer corner, running on by its own projection."""
    loft(m, [[W.P(u0 - e0 * max(o, 0), z, o) for o, z in prof], [W.P(u1 + e1 * max(o, 0), z, o) for o, z in prof]])
def tier(W, m, u, prof, back=-.05):
    """A block about u whose half width and reach change with its height: prof, (half width, out, level)."""
    loft(m, [[W.P(u - h, z, back), W.P(u + h, z, back), W.P(u + h, z, d), W.P(u - h, z, d)] for h, d, z in prof])
def wall(W, m, u0, u1, z0, z1, rows=(), d=0.0, deep=.5):
    """A wall in blocks round its openings. rows, from the foot up: (the openings' middles, sill, head, half width)."""
    z = z0
    for us, lo, hi, hw in rows:
        if lo > z + .01: W.box(m, u0, u1, z, lo, d - deep, d)
        x = u0
        for u in sorted(us): W.box(m, x, u - hw, lo, hi, d - deep, d); x = u + hw
        W.box(m, x, u1, lo, hi, d - deep, d); z = hi
    if z1 > z + .01: W.box(m, u0, u1, z, z1, d - deep, d)
def balusters(W, m, u0, u1, z0, z1, d, pitch=.27, r=.085):
    n = max(1, round((u1 - u0) / pitch)); h = z1 - z0
    for i in range(n): u = u0 + (i + .5) * (u1 - u0) / n; loft(m, [[W.P(u + x * q, z0 + h * t, d + y * q) for x, y in SQ] for t, q in ((0, r * .85), (.35, r), (.72, r * .5), (1, r * .85))])
def frame(W, m, u0, u1, z0, z1, d, lights=1, transom=None, t=.07, back=.1):
    """A window's frame, its upright bars and a transom."""
    for a, b, c, e in ((u0, u0 + t, z0, z1), (u1 - t, u1, z0, z1), (u0 + t, u1 - t, z1 - t, z1), (u0 + t, u1 - t, z0, z0 + t)): W.box(m, a, b, c, e, d - back, d + .06)
    for i in range(1, lights): u = u0 + (u1 - u0) * i / lights; W.box(m, u - t * .35, u + t * .35, z0 + t, z1 - t, d - back, d + .04)
    if transom: W.box(m, u0 + t, u1 - t, transom - t * .4, transom + t * .4, d - back, d + .05)
def words(W, m, text, u, z, h, d0, d1, t=None, width=None, gap=.17):
    """Capitals h high about u, in strokes; width: what the whole should fill."""
    t = t or h * .09; w = [0 if c == ' ' else WIDE.get(c, .78) * h for c in text]; adv = [.55 * h if c == ' ' else x + gap * h for c, x in zip(text, w)]; total = sum(adv) - gap * h; k = (width / total) if width else 1; x = u - total * k / 2
    for c, a, q in zip(text, w, adv):
        for l in LETTERS.get(c, ()): W.relief(m, LineString([(x + p * a * k, z + y * h) for p, y in l]).buffer(t, cap_style='square', join_style='mitre', mitre_limit=2).simplify(.002), d1, d0)
        x += q * k
def scroll(W, m, u, z, r, front, back):
    """An Ionic scroll seen face on: a roll with its spiral as rings."""
    G = lambda q, n=12: Polygon(gon(u, z, q, n)); W.relief(m, G(r), front, back); W.relief(m, G(r).difference(G(r * .74)), front + .05, front - .05); W.relief(m, G(r * .5, 10).difference(G(r * .28, 10)), front + .04, front - .05); W.relief(m, G(r * .15, 6), front + .06, front - .05)


def levelled(models, read, true):
    """The models with their heights put right: what stands at each level of read is moved to the same place in true, and what lies between goes in
    proportion. For levels read off a photograph which the survey then shows to lie a little high or low, all together."""
    import numpy as np
    out = []
    for m in models: v = np.array(m[2], float); v[:, 2] = np.interp(v[:, 2], read, true); out.append((*m[:2], v, *m[3:]))
    return out
