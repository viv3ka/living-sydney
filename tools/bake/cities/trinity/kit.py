"""What Trinity College's buildings share (cities/trinity/*.py): the college's frame, its colours, and `Kit`, the parts they are drawn with.

Every building draws with this, so a change here changes them all: keep a part that only one building needs in that building's own file.
"""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as rect
from cities.painted import Paint, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_cathedral import pointed
from cities.melbourne_forum import snap, loft
from cities.sydney_landmarks import UP

LON, LAT, AXIS = 144.9590, -37.7950, 5.5                # the middle of the lawn; +a runs north (5.5 degrees east of it), +b east, heights in m AHD

# as photographs show them in sun
RED, HAWTHORN, POLY, CREAMBRICK, TAN = '#a8493a', '#85594e', '#7a5145', '#d3b06c', '#ab8f70'
SAND, DRESS, BARRABOOL, WARM, BLUESTONE = '#a69273', '#d2bd92', '#b59c6c', '#d6b98a', '#5d5d5f'
SLATE, BROWNSLATE, LEAD, COPPER = '#73727a', '#7d6a58', '#8d9092', '#86b8a6'


class Kit:
    """The college's frame with what its buildings share, painting into one building's own meshes."""
    def __init__(s):
        s.F = Frame(LON, LAT, AXIS); s.p = Paint(seen=1.5); s.gl = s.p('#2a3138', GLASS); s.dark = s.p('#2a2724', DARK); s.iron = s.p('#33363a', DARK)
    def c(s, h, soft=.32):
        """Unlit paint for a colour given as photographs show it, drawn part of the way to grey: the app's light deepens brick and stone (the
        chapel came out pillar-box red, Jeopardy mustard), and this brings them back to the photographs."""
        q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return s.p(tuple(round(v + (g - v) * soft) for v in q), DARK)
    def P(s, b, a, z): return s.F.O + s.F.B * b + s.F.A * a + UP * z
    def wall(s, b, a, side): return s.F.wall(b, a, side)
    @staticmethod
    def at(W, u):
        """W moved u along itself by whole steps of the bake's grid, so that a part drawn there is rounded as it is everywhere else."""
        o = W.moved(); o.O = W.O + np.array([*snap(W.U[:2] * u), 0.]); return o
    def row(s, W, us, draw):
        for u in us: draw(s.at(W, u))
    def turned(s, m, b, a, prof, n=8):
        """An n-sided turned piece through (distance to a face, height) from its foot up, as one solid, with a face square to the frame."""
        k = 1 / math.cos(math.pi / n); loft(m, [[s.P(x, y, z) for x, y in gon(b, a, r * k, n)] for r, z in prof])
    # ---- roofs
    def gabled(s, m, q, z0, z1, along, over=.35):
        """A ridged roof over (b0, b1, a0, a1), its ridge `along` 'a' or 'b', its eaves standing `over` out from the walls."""
        b0, b1, a0, a1 = q; h = (b1 - b0 if along == 'a' else a1 - a0) / 2; lo = z0 - (z1 - z0) / h * over; e = .05
        if along == 'a': c = (b0 + b1) / 2; s.F.frustum(m, (b0 - over, b1 + over, a0, a1), (c - e, c + e, a0, a1), lo, z1)
        else: c = (a0 + a1) / 2; s.F.frustum(m, (b0, b1, a0 - over, a1 + over), (b0, b1, c - e, c + e), lo, z1)
    def gable(s, W, c, h, z0, z1, wall, cope, t=.45, foot=1.0, proud=.06, rise=.3):
        """A gable wall on W about u = c, h to each side, from `foot` under its eaves z0 to its apex z1, with a stone coping standing over the roof."""
        k = (z1 - z0) / h
        if wall: W.relief(wall, Polygon([(c - h, z0 - foot), (c + h, z0 - foot), (c + h, z0), (c, z1), (c - h, z0)]), proud, -t)
        W.relief(cope, Polygon([(c - h - .12, z0 - .12 * k), (c, z1), (c + h + .12, z0 - .12 * k), (c + h + .12, z0 - .12 * k + rise * 1.25), (c, z1 + rise * 1.25), (c - h - .12, z0 - .12 * k + rise * 1.25)]), proud + .1, -t - .1)
    def finial(s, m, b, a, z, h=1.3): s.turned(m, b, a, [(.06, z - .3), (.06, z + .35 * h), (.16, z + .42 * h), (.06, z + .52 * h), (.05, z + .8 * h), (.01, z + h)], 6)
    def chimney(s, wall, cap, b, a, hb, ha, z0, z1, shoulder=None):
        """A stack with a corbelled head; shoulder: (level, how much wider it is below)."""
        q = (b - hb, b + hb, a - ha, a + ha); s.F.block(wall, q, z0, z1 - .5)
        if shoulder: s.F.block(wall, q, z0, shoulder[0], shoulder[1]); s.F.frustum(cap, tuple(x + e * shoulder[1] for x, e in zip(q, (-1, 1, -1, 1))), q, shoulder[0], shoulder[0] + .35)
        s.F.block(cap, q, z1 - .5, z1 - .3, .1); s.F.block(cap, q, z1 - .3, z1, .18)
    # ---- openings, each on a wall's own u = 0 (or u)
    def window(s, W, w0, w1, hw, frame, u=0.0, head='point', lights=1, sill=True, f=.16, transom=None, d=0.0):
        """A window in a stone surround: glass, its mullions, and a sill. head: 'point', 'flat', or 'seg' for a shallow arch."""
        def shape(x, top, lo): return pointed(u, lo, top, x, 5) if head == 'point' else rect(u - x, lo, u + x, top) if head == 'flat' else Polygon([(u - x, lo), (u + x, lo), (u + x, top - .3 * x), (u + .5 * x, top - .07 * x), (u, top), (u - .5 * x, top - .07 * x), (u - x, top - .3 * x)])
        o = shape(hw, w1, w0); W.relief(frame, shape(hw + f, w1 + f * (1.6 if head == 'point' else 1.1), w0 - .01).difference(o), d + .2, d - .1); W.relief(s.gl, o, d + .09, d - .1)
        for i in range(1, lights): x = u - hw + 2 * hw * i / lights; W.box(frame, x - .05, x + .05, w0, w1 - (.62 * hw if head == 'point' else .02), d, d + .17)
        if transom: W.box(frame, u - hw, u + hw, transom - .05, transom + .05, d, d + .165)
        if sill: W.box(frame, u - hw - f - .06, u + hw + f + .06, w0 - .2, w0 - .01, d - .1, d + .27)
    def arcade(s, W, u0, u1, n, z0, z1, hw, crown, wall, dress, t=.55, spring=None, legs=True):
        """A cloister's front: one wall with n four-centred arches through it, each in a stone ring. legs: the wall comes down between them; if
        not it stops at their springing, for columns to carry. Returns the arches' middles."""
        k = (u1 - u0) / n; mid = [u0 + (i + .5) * k for i in range(n)]; lo = z0 if legs else spring
        def four(u, x, top, lo):                                                               # round at its haunches, nearly straight to its point
            h = top - spring; q = [(1, 0), (.985, .2), (.93, .4), (.83, .57), (.68, .72), (.46, .85), (.23, .94), (0, 1)]; return Polygon([(u - x, lo), (u + x, lo)] + [(u + k * x, spring + v * h) for k, v in q[lo == spring:]] + [(u - k * x, spring + v * h) for k, v in q[-2:0 if lo == spring else None:-1]])
        body = rect(u0, lo, u1, z1)
        for u in mid: body = body.difference(four(u, hw + .2, crown + .22, lo - 1))
        W.relief(wall, body, 0, -t); s.row(W, mid, lambda X: X.relief(dress, four(0, hw + .2, crown + .22, lo).difference(four(0, hw, crown, lo - 1)), .08, -t - .05)); return mid
    def crenels(s, W, u0, u1, z, m, h=.45, pitch=1.3, d=.1, t=.45):
        """A low battlemented parapet."""
        W.box(m, u0, u1, z, z + .3, -t, d); n = max(1, round((u1 - u0) / pitch)); k = (u1 - u0) / n
        s.row(W, [u0 + (i + .5) * k for i in range(n)], lambda X: X.box(m, -.3 * k, .3 * k, z + .3, z + .3 + h, -t, d))
    def dentils(s, W, u0, u1, z, m, pitch=.45, h=.25, d=.22):
        n = max(1, round((u1 - u0) / pitch)); k = (u1 - u0) / n; s.row(W, [u0 + (i + .5) * k for i in range(n)], lambda X: X.box(m, -.25 * k, .25 * k, z, z + h, -.05, d))
    def buttress(s, W, u, z0, tops, w, m, cap):
        """A stepped buttress at u: (how far out, its top) from the foot up, each with a sloped stone head."""
        X = s.at(W, u); lo = z0
        for i, (d, z) in enumerate(tops):
            X.box(m, -w, w, lo, z, -.2, d); nd = tops[i + 1][0] if i + 1 < len(tops) else .02
            Y = X.moved(turn=90); Y.relief(cap, Polygon([(nd - .05, z - .02), (d + .05, z - .02), (d + .05, z + .1), (nd - .05, z + .1 + .9 * (d - nd))]), w + .04, -w - .04); lo = z
    def out(s, name): return s.p.models(name + ', Trinity College')
