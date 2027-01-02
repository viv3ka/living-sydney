"""What the buildings across Flinders Street from the station share (cities/flinders/*.py): the street's frame, and `Kit`, the parts they are
drawn with.

The frame is the station's own: +a runs east-north-east along the street, +b south across it, heights in m AHD. So every front here is a wall
facing 'E', on which u is the frame's a and w is the level: a place read off a flattened photograph goes straight into the model.
Every building draws with this, so a change here changes them all.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from shapely import union_all, set_precision
from cities.painted import Paint, DARK, GLASS, LIT, PAINT
from cities.classical import Frame, gon
from cities.melbourne_forum import loft, repeat, snap
from cities.sydney_landmarks import UP, Mesh

LON, LAT, AXIS = 144.96590, -37.81822, 70.03            # cities/melbourne_station.py's frame
FOOT = 2.6                                              # below the lowest kerb: the street climbs from 3.5 m AHD at Mill Place to 7.6 at Swanston Street
AWNING = 3.6                                            # how far the awnings stand out over the footpath, by the point cloud


def street(a): return 3.5 + np.interp(a, [-130, -70, -10, 35, 65, 95, 125, 140], [0, .33, .96, 1.5, 2.1, 2.85, 3.7, 4.1])          # the roadway's level, by the point cloud


class Kit:
    def __init__(s, seen=1.4):
        s.F = Frame(LON, LAT, AXIS); s.p = Paint(seen=seen); s.glass = s.p('#27313a', GLASS); s.shop = s.p('#39332a', GLASS); s.dark = s.p('#25272b', DARK)
        s.zinc = s.p('#9b9fa1', DARK); s.lead = s.p('#7f8588', DARK)
    def c(s, h, soft=.3, light=DARK):
        """Paint for a colour as photographs show it, drawn a little toward grey, since the app's light deepens it."""
        q = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * q[0] + .59 * q[1] + .11 * q[2]; return s.p(tuple(round(v + (g - v) * soft) for v in q), light)
    def P(s, b, a, z): return s.F.O + s.F.B * b + s.F.A * a + UP * z
    def front(s, b): return s.F.wall(b, 0, 'E')
    def back(s, b): return s.F.wall(b, 0, 'W')              # u = -a
    def east(s, a): return s.F.wall(0, a, 'N')              # u = -b
    def west(s, a): return s.F.wall(0, a, 'S')              # u = b
    def block(s, m, b0, b1, a0, a1, z0, z1): s.F.block(m, (b0, b1, a0, a1), z0, z1)

    # ---- walls
    @staticmethod
    def pierced(W, m, u0, u1, z0, z1, holes, d=0.0, back=-.5):
        """A wall of plain boxes round square holes (u0, u1, z0, z1): no piece is cut, so it stays whole from far off, where one pierced sheet
        would fall to shards (tools/bake/lod.py)."""
        zs = sorted({z0, z1, *(z for h in holes for z in h[2:] if z0 < z < z1)}); runs = {}
        for lo, hi in zip(zs, zs[1:]):
            x, spans = u0, []
            for h in sorted(h for h in holes if h[2] < hi - 1e-6 and h[3] > lo + 1e-6):
                if h[0] > x + 1e-6: spans.append((x, h[0]))
                x = max(x, h[1])
            if x < u1 - 1e-6: spans.append((x, u1))
            new = {}
            for q in spans: new[q] = runs.pop(q, lo)
            for q, a in runs.items(): W.box(m, *q, a, lo, back, d)
            runs = new
        for q, a in runs.items(): W.box(m, *q, a, z1, back, d)
    @staticmethod
    def head(W, m, u0, u1, spring, crown, d=0.0, back=-.5, n=7, flat=False):
        """What fills a square hole's top corners to leave a round head (or, flat, a level one with rounded corners) from `spring` to `crown`."""
        c, r = (u0 + u1) / 2, (u1 - u0) / 2; h = crown - spring
        for e in (-1, 1):
            if flat: q = [(c + e * r, spring), (c + e * r, crown), (c + e * (r - h), crown)] + [(c + e * (r - h + h * math.sin(t)), spring + h * math.cos(t)) for t in np.linspace(0, math.pi / 2, 4)[1:-1]]
            else: q = [(c + e * r, spring), (c + e * r, crown), (c, crown)] + [(c + e * r * math.sin(t), spring + h * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)[1:-1]]
            W.relief(m, Polygon(q), d, back)
    @staticmethod
    def ring(W, m, c, spring, r, out, front, back=-.1, n=13, legs=0.0, rise=None):
        """An arch's moulding, one solid: from r to r + out about (c, spring), running down `legs` below the springing."""
        k = 1 if rise is None else rise / r; t = np.linspace(0, math.pi, n); R = r + out
        o = [(c + R * math.cos(x), spring + (r * k + out) * math.sin(x)) for x in t]; i = [(c + r * math.cos(x), spring + r * k * math.sin(x)) for x in t[::-1]]
        if legs: o = [(c + R, spring - legs)] + o + [(c - R, spring - legs)]; i = [(c - r, spring - legs)] + i + [(c + r, spring - legs)]
        W.relief(m, Polygon(o + i), front, back)
    def sash(s, W, frame, u0, u1, z0, z1, mull=(), trans=(), d=-.32, glass=None, t=.07):
        """A window in a hole: one box of glass and its frame. mull and trans: where its bars stand."""
        W.box(glass or s.glass, u0 - .1, u1 + .1, z0 - .1, z1 + .1, d - .16, d)
        for a, b in ((u0, u0 + t), (u1 - t, u1)): W.box(frame, a, b, z0, z1, d - .02, d + .1)
        for a, b in ((z0, z0 + t), (z1 - t, z1)): W.box(frame, u0, u1, a, b, d - .02, d + .09)
        for x in mull: W.box(frame, x - t / 2, x + t / 2, z0, z1, d - .02, d + .1)
        for z in trans: W.box(frame, u0, u1, z - t / 2, z + t / 2, d - .02, d + .09)
    def grid(s, W, wall, frame, u0, u1, z0, z1, cols, rows, body=None, d=0.0, mull=0, sill=None, glass=None):
        """A plain wall with a window at every crossing of cols (u0, u1) and rows (z0, z1)."""
        s.pierced(W, wall, u0, u1, z0, z1, [(*c, *r) for c in cols for r in rows], d, d - .4)
        for c in cols:
            for r in rows:
                s.sash(W, frame, *c, *r, [c[0] + (c[1] - c[0]) * (i + 1) / (mull + 1) for i in range(mull)], d=d - .22, glass=glass)
                if sill: W.box(sill, c[0] - .1, c[1] + .1, r[0] - .14, r[0] + .035, d - .1, d + .12)
    # ---- mouldings
    @staticmethod
    def course(W, m, u0, u1, steps, ends=(1, 1), back=-.2):
        """A moulding of plain courses (z0, z1, how far out), each turned round the wall's ends by its own depth where ends says so."""
        for z0, z1, d in steps: W.box(m, u0 - d * ends[0], u1 + d * ends[1], z0, z1, back, d)
    @staticmethod
    def row(W, m, u0, u1, pitch, z0, z1, d, width=.5, back=-.05):
        """Dentils or modillions evenly along a wall."""
        repeat(m, W, u0, u1, pitch, lambda t, w, st: w.box(t, -st * width / 2, st * width / 2, z0, z1, back, d))
    @staticmethod
    def scrolled(t, W, hw, z0, z1, d):
        """A scrolled bracket in profile, full at its head and drawn in to its foot."""
        h = z1 - z0; W.moved(u=-hw, turn=90).relief(t, Polygon([(-.05, z0), (.3 * d, z0), (.46 * d, z0 + .12 * h), (.4 * d, z0 + .4 * h), (.62 * d, z0 + .62 * h), (d, z0 + .74 * h), (d, z1), (-.05, z1)]), 0, -2 * hw)
    def brackets(s, W, m, us, hw, z0, z1, d):
        for u in us: o = W.moved(); o.O = W.O + np.array([*snap(W.U[:2] * u), 0.]); s.scrolled(m, o, hw, z0, z1, d)
    @staticmethod
    def raking(W, m, c, hw, z0, rise, t, d, back=-.1, gap=0.0, curved=False, flat=True, n=6):
        """A pediment's two raking mouldings about c, over a level one drawn by the caller: straight, or the arc of a circle; gap: how far from the
        middle each stops, for a broken pediment."""
        if curved: R = (hw * hw + rise * rise) / (2 * rise); top = lambda x: z0 + rise - R + math.sqrt(max(0, R * R - x * x))
        else: top = lambda x: z0 + rise * (1 - x / hw)
        xs = np.linspace(hw, gap, n if curved else 2)
        if gap <= 0: xs = [*xs, *(-x for x in xs[-2::-1])]; W.relief(m, Polygon([(c + x, top(abs(x))) for x in xs] + [(c + x, top(abs(x)) + t) for x in xs[::-1]]), d, back); return top       # one solid over the middle
        for e in (-1, 1): W.relief(m, Polygon([(c + e * x, top(x)) for x in xs] + [(c + e * x, top(x) + t) for x in xs[::-1]]), d, back)
        return top
    # ---- the ground floor and its awning
    def shops(s, W, a0, a1, top, pier, n, skip=(), d=0.0, sill=.35, hw=.35, fascia=None):
        """Shopfronts between piers under an awning: lit glass, a stall riser and a sign board's plain band."""
        st = (a1 - a0) / n; lo = float(street(a0)) - .6
        for i in range(n + 1): u = a0 + i * st; W.box(pier, max(a0, u - hw), min(a1, u + hw), lo, top, d - .5, d)
        for i in range(n):
            if i in skip: continue
            u0, u1 = a0 + i * st + hw, a0 + (i + 1) * st - hw; g = float(street((u0 + u1) / 2)) + .15
            W.box(s.shop, u0 - .05, u1 + .05, g + sill, top - .75, d - .5, d - .3); W.box(s.dark, u0, u1, lo, g + sill, d - .5, d - .22); W.box(fascia or s.dark, u0, u1, top - .75, top, d - .5, d - .16)
            for x in np.linspace(u0, u1, 4)[1:-1]: W.box(s.dark, x - .04, x + .04, g + sill, top - .75, d - .35, d - .24)
    def awning(s, W, a0, a1, z, colour, out=AWNING, t=.45, lamps=True, soffit=None):
        W.box(colour, a0, a1, z - t, z, out - .12, out); W.box(soffit or s.zinc, a0 + .02, a1 - .02, z - .22, z - .06, .0, out - .12)
        if lamps:
            n = max(2, round((a1 - a0) / 3)); k = (a1 - a0) / n
            for i in range(n): W.box(s.p('#fff1d8', LIT), a0 + (i + .5) * k - .6, a0 + (i + .5) * k + .6, z - .27, z - .225, out * .55, out * .55 + .12)
    # ---- the roof
    def roof(s, m, b0, b1, a0, a1, z, t=.12): s.block(m, b0, b1, a0, a1, z - .3, z + t)
    def plant(s, boxes, m=None):
        for q in boxes: s.block(m or s.zinc, *q)
    @staticmethod
    def blob(W, m, u, w, d, r, n=6):
        """A rounded mass: a fruit, a boss."""
        loft(m, [[np.array(W.P(u + k * r * math.cos(t), w + h * r, d + k * r * math.sin(t))) for t in np.arange(n) * 2 * math.pi / n] for k, h in ((.45, -.9), (.95, -.35), (.95, .35), (.45, .9))])
    @staticmethod
    def volute(W, m, u, w, r, front, back, n=8):
        """A scroll's end: a disc on the wall with a lesser one on it."""
        for k, d in ((1, front), (.45, front + .05)): W.relief(m, Polygon([(u + r * k * math.cos(t), w + r * k * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]), d, back)
    def turned(s, m, b, a, prof, n=8):
        k = 1 / math.cos(math.pi / n); loft(m, [[s.P(x, y, z) for x, y in gon(b, a, r * k, n)] for r, z in prof])


# ---- letters, as strokes on a square: enough for the gold signs of Young & Jackson's
_O = [(.25, 0), (.75, 0), (1, .25), (1, .75), (.75, 1), (.25, 1), (0, .75), (0, .25), (.25, 0)]
LETTERS = {'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], 'B': [[(0, 0), (0, 1), (.7, 1), (.9, .8), (.7, .54), (1, .3), (.75, 0), (0, 0)], [(0, .54), (.7, .54)]],
  'C': [[(1, .8), (.75, 1), (.25, 1), (0, .75), (0, .25), (.25, 0), (.75, 0), (1, .2)]], 'D': [[(0, 0), (0, 1), (.65, 1), (1, .7), (1, .3), (.65, 0), (0, 0)]],
  'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .52), (.75, .52)]], 'G': [[(1, .8), (.75, 1), (.25, 1), (0, .75), (0, .25), (.25, 0), (1, 0), (1, .45), (.6, .45)]],
  'F': [[(0, 0), (0, 1), (1, 1)], [(0, .52), (.75, .52)]], 'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], 'I': [[(.5, 0), (.5, 1)]], 'J': [[(.9, 1), (.9, .25), (.65, 0), (.3, 0), (.05, .25)]], 'K': [[(0, 0), (0, 1)], [(1, 1), (.05, .42)], [(.35, .6), (1, 0)]],
  'L': [[(0, 1), (0, 0), (1, 0)]], 'M': [[(0, 0), (0, 1), (.5, .35), (1, 1), (1, 0)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'O': [_O], 'P': [[(0, 0), (0, 1), (.75, 1), (1, .75), (.75, .48), (0, .48)]],
  'R': [[(0, 0), (0, 1), (.75, 1), (1, .75), (.75, .48), (0, .48)], [(.5, .48), (1, 0)]], 'S': [[(1, .85), (.75, 1), (.25, 1), (0, .77), (.25, .54), (.75, .48), (1, .24), (.75, 0), (.25, 0), (0, .15)]],
  'T': [[(.5, 0), (.5, 1)], [(0, 1), (1, 1)]], 'U': [[(0, 1), (0, .25), (.25, 0), (.75, 0), (1, .25), (1, 1)]], 'V': [[(0, 1), (.5, 0), (1, 1)]], 'W': [[(0, 1), (.25, 0), (.5, .8), (.75, 0), (1, 1)]],
  'Y': [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]], 'Z': [[(0, 1), (1, 1), (0, 0), (1, 0)]], '&': [[(1, .0), (.2, .75), (.4, 1), (.65, .8), (.05, .3), (.3, 0), (.95, .45)]], "'": [[(.5, 1), (.4, .75)]], '.': [[(.45, 0), (.55, 0)]],
  '0': [_O], '1': [[(.25, .8), (.5, 1), (.5, 0)]], '2': [[(0, .8), (.3, 1), (.75, 1), (1, .7), (0, 0), (1, 0)]], '5': [[(1, 1), (.1, 1), (0, .55), (.7, .6), (1, .3), (.7, 0), (0, .1)]], '7': [[(0, 1), (1, 1), (.35, 0)]],
  '8': [[(.5, .53), (.1, .75), (.3, 1), (.7, 1), (.9, .75), (.5, .53), (0, .25), (.25, 0), (.75, 0), (1, .25), (.5, .53)]], '9': [[(.1, .1), (.6, 0), (1, .5), (.75, 1), (.25, 1), (0, .72), (.25, .48), (.9, .5)]]}
NARROW = {'I': .4, '1': .5, "'": .3, '.': .3, ' ': .55}


def closed(W, m, q, front, back):
    """W.relief of an outline that may have points nearly in a line, which relief leaves open: simplified a little more until the solid closes."""
    for k in (0, .004, .008, .014, .022, .035):
        t = Mesh(); g = q.simplify(k) if k else q
        if g.geom_type != 'Polygon' or g.is_empty: break
        W.relief(t, g, front, back)
        if not t.n: continue
        v, f = t.arrays(); e = [tuple(x) for x in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])]; own = set(e)
        if len(own) == len(e) and all((b, a) in own for a, b in own): m.add(v, f); return True
    return False


def letters(W, m, text, c, w0, h, front, back=0.0, wide=.72, gap=.34, stroke=.13, length=None):
    """Stroke letters h high, centred on u = c, each one solid; length: how long the line is to be, if not as its letters make it."""
    adv = [(NARROW.get(k, 1) * wide + gap) * h for k in text]; k = 1 if length is None else length / (sum(adv) - gap * h); x = c - (sum(adv) - gap * h) * k / 2
    for ch, a in zip(text, adv):
        if ch != ' ':
            w = NARROW.get(ch, 1) * wide * h * min(k, 1.15)
            lines = [LineString([(x + (p if ch not in 'I1' else .5) * w if ch in 'I' else x + p * w, w0 + q * h) for p, q in st]) for st in LETTERS[ch]]
            g = union_all([l.buffer(stroke * h / 2, cap_style='square', join_style='mitre', mitre_limit=1.5) for l in lines])
            g = set_precision(g.simplify(.012), .008)
            todo = list(getattr(g, 'geoms', [g])); t = Mesh(); good = ch != '&'
            while good and todo:                                                            # a letter with an eye is cut through it, since a pierced outline does not always close
                q = todo.pop()
                if q.geom_type != 'Polygon' or q.area < 1e-4: continue
                eye = max((Polygon(r) for r in q.interiors), key=lambda r: r.area, default=None)
                if eye is None or eye.area < 4e-4: good = closed(W, t, Polygon(q.exterior), front, back); continue
                _, lo, b, hi = q.bounds; x0 = eye.centroid.x
                for side in (rect(q.bounds[0] - 1, lo - 1, x0, hi + 1), rect(x0, lo - 1, b + 1, hi + 1)): c_ = q.intersection(side); todo += list(getattr(c_, 'geoms', [c_]))
            if good: m.add(*t.arrays())
            else:                                                                  # an ampersand crosses itself: stroke by stroke
                for l in lines:
                    for a_, b_ in zip(l.coords, l.coords[1:]): W.relief(m, LineString([a_, b_]).buffer(stroke * h / 2, cap_style='square').simplify(.002), front, back)
        x += a * k
