"""What Bishops' is drawn with (cities/trinity/bishops.py): a wall laid up in its own brick and stone, with its openings cut through it; the building's
two kinds of window head; its chimneys, copings, ridges and roofs.

A `Face` is one front of the building, drawn flat: a skin of brick BACK thick in front of the building's core, in which the glass is set, so every
reveal is a real one. Its openings are holes, each in a plain socket that holds its head too; the head's bricks and stones, and the bands, are laid in
their own colours right through the skin and a little proud of it, each kept clear of the next, so no two colours lie in one plane. The brick itself is
cut by nothing but the sockets: the bake rounds every corner to a 64th of a metre, and a wall cut round each small stone comes out creased.

A wall is plain blocks where it runs clear of its openings and low lifts round them, because lod.py melts a large pierced solid over its own windows: it
keeps the blocks, drops the lifts, and leaves the glass standing between plain blocks hidden in the brick (`Face.stand`).
"""
import math
import numpy as np
import mapbox_earcut as earcut
from scipy.spatial import ConvexHull
from shapely import constrained_delaunay_triangles, GEOSException
from shapely.affinity import translate
from shapely.geometry import Polygon, Point, box as rect
from shapely.ops import unary_union
from cities.melbourne_forum import loft
from cities import painted
from cities.painted import DARK
from cities.sydney_landmarks import wind_outward

BACK, GLASS = .34, .26                                   # how thick a wall's skin is, and how far back its glass
PROUD = {1: .031, 2: .031, 3: .031, 4: .047, 5: .078}    # how far a dressing stands out of the brick, by rank: a course, red brick, cream brick, stone, a sill


def parts(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 4e-4]


def plump(rings, v):
    """An outline cut into triangles as little like needles as its corners allow, since rounding tilts a needle most. Ears are cut instead should two
    corners coincide."""
    at = {tuple(p): i for i, p in enumerate(v.tolist())}
    if len(at) == len(v):
        try: t = np.array([[at.get(tuple(p), -1) for p in q.exterior.coords[:3]] for q in constrained_delaunay_triangles(Polygon(rings[0], rings[1:])).geoms])
        except GEOSException: t = np.array([[-1]])
        if t.min() >= 0 and len(t) == len(v) + 2 * len(rings) - 4: return t
    return earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3).astype(int)


def slab(W, m, poly, front, back):
    """`Wall.relief` for outlines with holes, notches and corners in line: every corner is kept (nudged a millimetre, the same way wherever it is used, so
    that no three lie in a line), and a corner that two parts of an outline share stays two."""
    nudge = lambda p: (p[0] + .0012 * math.sin(p[0] * 7919 + p[1] * 104729), p[1] + .0012 * math.sin(p[0] * 15485 + p[1] * 3571 + 1))
    for q in parts(poly):
        rings = []
        for r in [q.exterior, *q.interiors]:
            c = [tuple(round(v, 3) for v in p) for p in r.coords[:-1]]; c = [p for i, p in enumerate(c) if math.dist(p, c[i - 1]) > .004]
            keep = [p for i, p in enumerate(c) if abs((p[0] - c[i - 1][0]) * (c[(i + 1) % len(c)][1] - p[1]) - (p[1] - c[i - 1][1]) * (c[(i + 1) % len(c)][0] - p[0])) > 2e-5]
            if len(keep) > 2: rings.append(np.array([nudge(p) for p in keep]))
            elif r is q.exterior: break
        if not rings: continue
        v = np.concatenate(rings); n = len(v); t = plump(rings, v); e = v[t]
        ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0]); t = np.where((ar < 0)[:, None], t[:, ::-1], t)
        own = {(int(a), int(b)) for x in t for a, b in zip(x, np.roll(x, -1))}; rim = np.array([x for x in own if x[::-1] not in own])
        f = np.column_stack([rim[:, 0], rim[:, 0] + n, rim[:, 1] + n, rim[:, 0], rim[:, 1] + n, rim[:, 1]]).reshape(-1, 3)
        m.add(np.vstack([W.P(v[:, 0], v[:, 1], np.full(n, front)), W.P(v[:, 0], v[:, 1], np.full(n, back))]), np.concatenate([t, t[:, ::-1] + n, f]))


class Face:
    def __init__(s, W, outline, back=BACK): s.W, s.o, s.back, s.holes, s.sockets, s.laid, s.peak = W, outline, back, [], [], [], None
    def cut(s, poly, *socket):
        """An opening; and the plainer, larger outline of brick left out round it for its dressings to fill."""
        s.holes.append(poly); s.sockets += [poly, *socket]
    def lay(s, m, poly, rank):
        """poly in m's colour, over whatever is laid at a lower rank."""
        s.laid.append((rank, m, poly))
    def band(s, m, z0, z1, rank=3, u0=-999, u1=999): s.lay(m, rect(u0, z0, u1, z1), rank)
    def done(s, brick):
        holes = unary_union(s.holes) if s.holes else Polygon(); over = holes; u0, _, u1, _ = s.o.bounds
        for rank in sorted({r for r, _, _ in s.laid}, reverse=True):
            by, d = {}, PROUD[rank]
            for r, m, p in s.laid:
                if r == rank: by.setdefault(id(m), (m, []))[1].append(p)
            for m, ps in by.values():
                g = unary_union(ps).intersection(s.o); g = unary_union([g] + [translate(g, e * d).intersection(rect(x0, 0, x1, 99)) for e, x0, x1 in ((-1, u0 - d, u0), (1, u1, u1 + d))])   # round the corner, as proud there
                q = g.difference(over)
                slab(s.W, m, q.buffer(-.001, join_style='mitre').simplify(.002), d, .02 - s.back); over = over.union(g)
                for x0, z0, x1, z1 in (c.bounds for c in parts(q) if rank == 3 and c.area > .98 * (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1])):   # a plain bar behind each length of
                    x0, x1 = max(x0, u0) + .03, min(x1, u1) - .03                                                                                          # band, run back into the core: thick
                    if x1 - x0 > .8: s.W.box(m, x0, x1, z0 + .02, z1 - .02, -1.0, .02)                                                                     # enough for lod.py to keep far off
        wall = s.o
        if s.sockets: wall = wall.difference(unary_union(s.sockets + [over.difference(holes).intersection(holes.buffer(.04, join_style='mitre'))]))      # where a stone or a band ends at an opening the brick stops
        whole = []
        if s.peak: c, z = s.peak; cuts = (rect(-99, 0, 99, z), rect(-99, z, c, 99), rect(c, z, 99, 99))                                                # short of it, or both would lie in one plane there
        for g in [wall.intersection(q) for q in cuts] if s.peak else [wall]:                                                                          # a gable is cut at its foot and its point: lod.py would box it whole
            for c in (x for y in blocks(g, s.W) for p in parts(y) for x in lifts(p)): slab(s.W, brick, c, 0, -s.back); whole.append(c)
        if s.back > .2: s.stand(brick, [c for c in whole if len(c.exterior.coords) < 6 and min(c.bounds[2] - c.bounds[0], c.bounds[3] - c.bounds[1]) > .82])
    def stand(s, brick, had):
        """What is left of the wall from two kilometres, where lod.py would melt a pierced skin over its own windows: the skin's lifts are too slight for it to
        keep, and plain blocks hidden inside them, between the openings, stand for the brick, with the glass behind them."""
        u0, z0, u1, z1 = s.o.bounds; o = s.o.buffer(-.05, join_style='mitre'); shut = [(a - .09, b - .05, c + .09, d + .05) for a, b, c, d in (h.bounds for h in s.holes)]
        us = sorted({u0, u1, *(x for a, _, c, _ in shut for x in (a, c) if u0 < x < u1)}); col = []
        for a, c in zip(us, us[1:]):
            z, free = z0, []
            for b, d in sorted((b, d) for e, b, g, d in shut if e < c - 1e-6 and g > a + 1e-6):
                if b > z: free.append((z, b))
                z = max(z, d)
            if z < z1: free.append((z, z1))
            col.append((a, c, free))
        todo = []                                                                # the widest blocks first: each free stretch of a column runs on over its neighbours as far as it is free there
        for i, (a, _, free) in enumerate(col):
            for b, d in free:
                lo = i; hi = i; has = lambda j: any(p <= b + 1e-6 and r >= d - 1e-6 for p, r in col[j][2])
                while lo and has(lo - 1): lo -= 1
                while hi + 1 < len(col) and has(hi + 1): hi += 1
                todo.append((round(col[lo][0], 4), b, round(col[hi][1], 4), d))
        levels = [s.peak[1]] if s.peak else []
        for a, b, c, d in sorted(set(todo)):
            for p, r in zip([b, *(z for z in levels if b < z < d)], [*(z for z in levels if b < z < d), d]):
                for g in parts(o.intersection(rect(a, p, c, r))):
                    w, h = sorted((g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]))
                    if (w > .82 or h > 6.6) and len(g.exterior.coords) < 6 and not any(x.buffer(.06).contains(g) for x in had): slab(s.W, brick, g, -.045, .03 - s.back)


# ---- outlines
def blocks(g, W, m=.08):
    """A wall as plain blocks wherever it runs clear of its openings, up and down between them first and then across; and what is left round these. Every
    seam along a course has the same corners above it and below, m clear of any opening: the bake rounds corners, and a seam whose two sides were
    rounded at different places showed in the app as a dotted line. Upright cuts are moved up to 0.05 m, to where the wall falls nearest the bake's grid."""
    def even(u): v = u + np.arange(-.05, .0501, .002); p = np.array([W.P(float(x), 0, 0)[:2] for x in v]) * 64; return float(v[np.abs(p - np.round(p)).max(1).argmin()])
    u0, z0, u1, z1 = g.bounds; shut = [c.bounds for c in parts(rect(u0, z0, u1, z1).difference(g))]
    if not shut: return [g]
    def gaps(a, b, spans):
        out = []; e = a
        for p, r in sorted((max(a, p - m), min(b, r + m)) for p, r in spans):
            if p - e > .85: out += [(a, e, False)] * (e > a) + [(e, p, True)]; a = p
            e = max(e, r)
        return out + [(a, b, False)] if b - e <= .85 else out + [(a, e, False)] * (e > a) + [(e, b, True)]
    rows = gaps(z0, z1, [(q[1], q[3]) for q in shut]); out = []
    cols = gaps(u0, u1, [(q[0], q[2]) for q in shut]); cut = [u0, *(even(c[0]) for c in cols[1:]), u1]
    for a, b, free in zip(cut, cut[1:], [c[2] for c in cols]):
        out += [rect(a, z0, b, z1)] if free else [rect(a, c, b, d) if f else g.intersection(rect(a, c, b, d)) for c, d, f in rows]
    return out
def lifts(g, h=50 / 64, w=6.2):
    """A wall cut into lifts under 0.8 m high and 6.4 m long."""
    u0, z0, u1, z1 = g.bounds
    if z1 - z0 < .8 or u1 - u0 < .8 or (g.geom_type == 'Polygon' and len(g.exterior.coords) < 6 and not g.interiors): return [g]      # one it keeps as it is, or drops already
    whole = lambda c: [x.buffer(.003, join_style='mitre') for x in parts(c.buffer(-.003, join_style='mitre'))]         # two parts joined at a point are two
    n = math.ceil((u1 - u0) / w); i0 = math.floor(z0 / h); return [c for i in range(i0, math.ceil(z1 / h)) for j in range(n) for c in whole(g.intersection(rect(u0 + (u1 - u0) * j / n, i * h, u0 + (u1 - u0) * (j + 1) / n, (i + 1) * h))) if not c.buffer(-.008).is_empty]
def bow(x0, y0, x1, y1, b, n):
    """Points from (x0, y0) to (x1, y1) along an arc that stands b of its chord out to the left of the way it goes (to the right if b is negative)."""
    if n < 2 or abs(b) < 1e-4: return [(x0, y0), (x1, y1)]
    t = np.linspace(0, 1, n + 1); k = 4 * b * t * (1 - t); dx, dy = x1 - x0, y1 - y0; return list(zip(x0 + dx * t - dy * k, y0 + dy * t + dx * k))
def arch(u, z0, s, hw, rise, b=.14, n=4):
    """An opening from z0 up to its springing s, and a pointed head `rise` high of two arcs (straight sides if b is 0)."""
    r = bow(hw, s, 0, s + rise, -b, n); return Polygon([(u - hw, z0), (u + hw, z0)] + [(u + x, y) for x, y in r] + [(u - x, y) for x, y in r[-2::-1]]).buffer(0)
def foil(u, z, r, n, turn=90.0):
    """n round lobes about a point."""
    k = .52 * r; return unary_union([Point(u + k * math.cos(t), z + k * math.sin(t)).buffer(r - k, 2) for t in np.radians(turn + np.arange(n) * 360 / n)] + [Point(u, z).buffer(.45 * r, 2)]).simplify(.004)
def rays(ring, u, z, step):
    """Every other brick of an arch: the ring cut by joints that point to (u, z), a brick being step radians wide and the joints even either side."""
    out = []
    for e in (-1, 1):
        for i in range(1, int(1.7 / step), 2): a, b = ((i + k - .5) * step for k in (0, 1)); out.append(Polygon([(u, z), (u + 9 * e * math.sin(a), z + 9 * math.cos(a)), (u + 9 * e * math.sin(b), z + 9 * math.cos(b))]))
    return ring.intersection(unary_union(out))
def span(u0, u1, z0, z1): return rect(min(u0, u1), z0, max(u0, u1), z1)
def shield(u, z, w, h):
    """A plain shield hung from z: a flat top, and sides that bow in to its point."""
    k = ((1, 0), (1, .42), (.9, .62), (.66, .8), (.34, .93), (0, 1)); return Polygon([(u + w / 2 * x, z - h * y) for x, y in k] + [(u - w / 2 * x, z - h * y) for x, y in k[-2::-1]])
def diamond(u, z, h): return Polygon([(u, z - h), (u + h, z), (u, z + h), (u - h, z)])


def muted(h, soft=.32):
    """A colour as `Kit.c` softens it, for paints other than the one that gives."""
    v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = .3 * v[0] + .59 * v[1] + .11 * v[2]; return tuple(round(x + (g - x) * soft) for x in v)
def s_box(o): u0, z0, u1, z1 = o.bounds; return rect(u0 - .15, z0, u1 + .15, z1)


class Dress:
    """The building's dressings: brick, stone and the windows, drawn into a Face."""
    def __init__(s, k, white=False, dark=True):
        """white: its sashes pale, as they were until the 1950s at least. dark: its louvres dark already."""
        c = k.c; s.k = k; s.stone = stone = lambda h: k.p(muted(h), getattr(painted, 'DRESSED', DARK))           # dressed stone left to the weather, where the bake has a paint for it
        s.laid = laid = lambda h, bond: k.p(muted(h), getattr(painted, bond, DARK))                       # brick, its courses drawn by the app where the bake has the paint
        s.corbel, s.pale = c('#755646'), c('#ccb388')                                                     # the same two bricks in narrow mouldings, which show no bond
        s.lap, s.cement, s.blank = c('#9a8e76'), c('#5b5c60'), c('#d8c7a1')                              # of those colours but not stone: a metal roof's laps, a rebuilt chimney's slab, a boarded opening
        s.rose, s.flashing = c('#9d5b48'), c('#c3c9cc'); s.brick, s.red, s.black, s.cream, s.buff, s.header = laid('#755646', 'ENGLISHBRICK'), c('#ae6a54'), c('#433733'), stone('#d8c7a1'), laid('#ccb388', 'BRICK'), c('#624b40'); s.worn, s.lead, s.blue, s.slate, s.old = stone('#9a8e76'), c('#a9aeb0'), stone('#5b5c60'), c('#61626e'), c('#77706a')
        s.tin, s.door, s.pipe, s.leaf = c('#a59d8f'), k.p('#232a33', DARK), c('#3a3f46'), c('#56663a'); s.timber = c('#d2cdbd') if white else s.door; s.slat = s.door if dark else s.timber
    def glaze(s, f, hole, u, hw, z0, top, rail=True, two=False):
        """Sashes in an opening, as far up as `top`: the frame, the glass, the meeting rail, and a slim timber column between a pair."""
        k, W = s.k, f.W; top = min(top, hole.bounds[3]); g = hole.intersection(rect(u - 9, z0, u + 9, top)); W.box(k.gl, u - hw - .02, u + hw + .02, z0 - .02, top + .02, -1.15, -GLASS); slab(W, s.timber, g.difference(g.buffer(-.075 if hw > .28 else -.05, join_style='mitre')).simplify(.004), -GLASS + .06, -BACK - .02)
        if rail: z = z0 + .5 * (top - z0); W.box(s.timber, u - hw, u + hw, z - .04, z + .05, -GLASS - .02, -GLASS + .05)
        if two: W.box(s.timber, u - .07, u + .07, z0, top + .1, -GLASS - .02, -GLASS + .12); W.box(s.timber, u - .11, u + .11, top - .38, top - .2, -GLASS - .02, -GLASS + .16)
    def splay(s, f, u, hw, z0, z1, c=.06):
        """The brick jambs either side of a light cut back at 45 degrees between two stops: what to add to its opening, and the cut faces themselves."""
        for e in (-1, 1): x = u + e * hw; f.W.prism(s.brick, [(x + e * c, 0), (x, -c), (x, -BACK), (x + e * c, -BACK)], z0, z1)
        return rect(u - hw - c, z0, u + hw + c, z1)
    def sill(s, f, u, hw, z, h=.13, ears=True):
        f.lay(s.cream, rect(u - hw - .12, z - h, u + hw + .12, z), 5)
        if ears: [f.lay(s.cream, rect(u + e * (hw + .06) - .06, z - .01, u + e * (hw + .06) + .06, z + .09), 5) for e in (-1, 1)]
    def peak(s, f, u, hw, z0, spring, t=.22, ring=.1, stone=False, sill=True, glass=True, small=True, feet=(-1, 1), splay=True):
        """A light under a straight-sided head: two legs of red brick at 45 degrees meeting in a stone set on its corner, a course of dark headers over them
        with a smaller stone at its point, and a stone at each foot. stone: its head is filled with stone, over a square sash."""
        A = spring + hw; r = math.sqrt(2); hole = Polygon([(u - hw, z0), (u + hw, z0), (u + hw, spring), (u, A), (u - hw, spring)]); foot = spring - .06
        def chevron(a0, a1): h0, h1 = a0 - foot, a1 - foot; return Polygon([(u - h1, foot), (u - h0, foot), (u, a0), (u + h0, foot), (u + h1, foot), (u, a1)])
        if splay and foot - z0 > 1: f.cut(s.splay(f, u, hw, z0 + .28, foot - .2))
        f.cut(hole, Polygon([(u - hw - t * r - .06, foot), (u + hw + t * r + .06, foot), (u, A + t * r)])); ring and f.lay(s.header, chevron(A + t * r, A + (t + ring) * r), 1); leg = lambda a, b: [Polygon([(u + e * a / r, A - a / r), (u + e * b / r, A - b / r), (u + e * (b + t) / r, A - (b - t) / r), (u + e * (a + t) / r, A - (a - t) / r)]) for e in (-1, 1)]
        for a in np.arange(t + .11, 2 * hw + .2, .22 if hw > .24 else .17): [f.lay(s.rose, q.intersection(chevron(A, A + t * r)), 2) for q in leg(a, a + (.11 if hw > .24 else .085))]
        f.lay(s.red, chevron(A, A + t * r), 2); f.lay(s.cream, diamond(u, A + t / r, t / r), 4)
        if small: f.lay(s.cream, diamond(u, A + t * r + ring / r, ring / r + .01), 4)
        o = (t + ring) / r; w = min(.31, 2 * o)
        for e in feet: f.lay(s.cream, Polygon([(u + e * hw, foot), (u + e * (hw + w), foot), (u + e * (hw + w), spring + 2 * o - w), (u + e * (hw + o), spring + o), (u + e * hw, spring)]), 4)
        if sill: s.sill(f, u, hw, z0)
        if stone: slab(f.W, s.cream, hole.intersection(rect(u - 9, spring - .08, u + 9, 99)), -.14, -BACK - .02); slab(f.W, s.worn, foil(u, spring + .16 * hw / .36, .1, 3), -.11, -.16)
        if glass: s.glaze(f, hole, u, hw, z0, spring - .08 if stone else 99)
        return hole
    def point(s, f, u, hw, z0, spring, rise, b=.14, t=.27, ring=.09, stone=True, foot=.37, wide=.42, two=False, sill=True, glass=True, key=.1, n=4, splay=True):
        """A light under a pointed arch: red brick about a stone key, a dark course over it, a block of stone at each springing (as deep as the cream band it
        stands in), and its head filled with stone carved with a trefoil."""
        hole = arch(u, z0, spring, hw, rise, b, n); up = rect(u - 9, spring, u + 9, 99); a = lambda q: arch(u, spring - .5, spring, hw + q, rise + 1.12 * q, b, n).intersection(up)
        if splay and spring - z0 > 1: f.cut(s.splay(f, u, hw, z0 + .28, spring - foot - .12))
        f.cut(hole, a(t)); f.lay(s.header, a(t + ring).difference(a(t)), 1); R = a(t).difference(a(0)); f.lay(s.rose, rays(R, u, spring - .9 * hw if rise > hw else spring - 2.2 * hw, .13 if rise > hw else .075), 2); f.lay(s.red, R, 2); f.lay(s.cream, R.intersection(Polygon([(u - .7 * key, spring + rise - .2), (u + .7 * key, spring + rise - .2), (u + 1.5 * key, spring + rise + 1.3 * t), (u - 1.5 * key, spring + rise + 1.3 * t)])), 4)
        if foot: [f.lay(s.cream, span(u + e * hw, u + e * (hw + wide), spring - foot, spring), 4) for e in (-1, 1)]
        if sill: s.sill(f, u, hw, z0)
        if stone: slab(f.W, s.cream, hole.intersection(rect(u - 9, spring - .1, u + 9, 99)), -.14, -BACK - .02); slab(f.W, s.worn, foil(u, spring + .36 * rise, .34 * hw + .02, 3), -.11, -.16)
        if glass: s.glaze(f, hole, u, hw, z0, spring - .1 if stone else 99, two=two)
        return hole
    def louvres(s, W, u, hw, z0, z1, d0, d1, pitch=.13):
        """Slats, each one sloping down and out, a whole number of grid steps apart."""
        pitch = round(pitch * 64) / 64; X = W.moved(u=u, turn=90)
        for i in range(int((z1 - z0) / pitch)): X.relief(s.slat, Polygon([(d0, z0 + i * pitch + .09), (d1, z0 + i * pitch), (d1, z0 + i * pitch + .035), (d0, z0 + i * pitch + .125)]), hw, -hw)
    def tail(s, W, u, z, m, w=.1, d=.22, h=.19):
        """An eaves bracket, its foot cut back in two curves."""
        s.k.at(W, u).moved(turn=90).relief(m, Polygon([(-.05, z), (d, z), (d, z - .09), (.62 * d, z - .12), (.55 * d, z - .19), (.2 * d, z - h), (-.05, z - h)]), w / 2, -w / 2)
    def cope(s, W, c, h, foot, top, m, t=.11, d=.07, back=BACK + .1):
        """A gable's coping: one stone slab up each side to its point, standing proud of the wall and over the slates behind."""
        k = (top - foot) / h; q = t * math.hypot(1, k); W.relief(m, Polygon([(c - h, foot - q), (c - .001, top - q), (c + h, foot - q), (c + h, foot), (c + .07, top), (c - .07, top), (c - h, foot)]), d, -back)
    def toes(s, f, u, e, z, k=1.0):
        """The stones in the wall under a gable's foot (e: which way is outward): a wide one, a narrow one and a wide one."""
        for w, z0, z1 in ((.5, -.34, .04), (.3, -.56, -.34), (.56, -.9, -.56)): f.lay(s.cream, span(u, u - e * w * k, z + z0 * k, z + z1 * k), 4)
    def cant(s, b, a, x, y, z0, z1, c, stone=(), stops=(0, 0)):
        """A wall's outer corner at (b, a) cut off c back between z0 and z1 (x, y: which way the building lies). stone: the levels of stones built across it;
        stops: how high the stones are that bring it out to a square corner again, below and above."""
        F, k = s.k.F, s.k; T = BACK; ring = lambda g, m: [(b - x * g, a + y * (c - .41 * g)), (b + x * (c - .41 * g), a - y * g), (b + x * (T + .002), a - y * g), (b + x * (T + .002), a + y * (c + .1)), (b + x * .1, a + y * (c + .1)), (b - x * g, a + y * (c + .1))]
        F.plan(s.brick, ring(0, 0), z0, z1); [F.plan(s.cream, ring(.047, 0), p, q) for p, q in stone]
        for h, lo in zip(stops, (True, False)):
            if h: p, q = (z0 - h, z0) if lo else (z1, z1 + h); g = .047; w, u = (q, p) if lo else (p, q); s.hull(s.cream, [(*v, z) for v in ring(g, 0) for z in (p, q)] + [(b - x * g, a - y * g, u)])
    def creeper(s, f, pts, seed=0, d=.27):
        """Creeper over a front, kept clear of its openings: one leafy face that swells and sinks, with a ragged edge."""
        rng = np.random.default_rng(seed); q = []
        for p, n in zip(pts, pts[1:] + pts[:1]):
            m = max(1, int(math.dist(p, n) / .45)); q += [(p[0] + (n[0] - p[0]) * i / m + (rng.uniform(-.1, .1) if i else 0), p[1] + (n[1] - p[1]) * i / m + (rng.uniform(-.13, .13) if i else 0)) for i in range(m)]
        g = Polygon(q).buffer(0).intersection(s_box(f.o)); g = g.difference(unary_union(f.holes).buffer(.09, join_style='mitre')) if f.holes else g
        face = lambda u, w: d + .07 * np.sin(3.1 * np.asarray(u) + 1.9 * np.asarray(w)) + .06 * np.sin(6.3 * np.asarray(w) - 4.7 * np.asarray(u)) + .04 * np.cos(11 * np.asarray(u) + 3 * np.asarray(w))
        u0, _, u1, _ = g.bounds; n = math.ceil((u1 - u0) / 3.6); w = (u1 - u0) / n                                                           # in pieces that lod.py drops whole far off
        for i in range(n): [f.W.relief(s.leaf, t, face, -.02, .47) for t in parts(g.intersection(rect(u0 + i * w, 0, u0 + (i + 1) * w, 99)).buffer(-.01).simplify(.02))]
    def flash(s, W, u0, z0, u1, z1, n):
        """Lead let into the courses of a wall where a roof climbs it from (u0, z0) to (u1, z1), in n steps."""
        du, dz = (u1 - u0) / n, (z1 - z0) / n; q = [(u0, z0 - .05)]
        for i in range(n): q += [(u0 + i * du, z0 + (i + 1) * dz + .07), (u0 + (i + .92) * du, z0 + (i + 1) * dz + .07)]
        slab(W, s.flashing, Polygon(q + [(u1, z1 - .05)]).buffer(0), .02, -.04)
    def kneel(s, W, u, e, z, m, k=1.0, back=BACK + .1):
        """The stone a coping stands on, corbelled out past the wall's corner in three rolls, under a small pointed cap."""
        P = lambda x, y: (u + e * x * k, z + y * k); slab(W, m, Polygon([P(-.06, .1), P(-.06, -.78), P(.0, -.78), P(.03, -.66), P(.1, -.62), P(.11, -.5), P(.08, -.46), P(.17, -.42), P(.18, -.28), P(.14, -.24), P(.25, -.2), P(.26, .06), P(.1, .2)]), .05, -back)
        W.relief(m, Polygon([P(-.04, -.12), P(.28, -.12), P(.12, .34)]), .09, -.1)
    # ---- roofs
    def hull(s, m, pts):
        """A roof of flat slopes through (b, a, z) points."""
        v = np.array([s.k.P(*p) for p in pts]); h = ConvexHull(v, qhull_options='Qt'); i = np.unique(h.simplices); at = {j: n for n, j in enumerate(i)}; m.add(v[i], wind_outward(v[i], np.array([[at[j] for j in t] for t in h.simplices])))
    def roll(s, m, p, q, r=.09):
        """A lead roll along a ridge or a hip."""
        p, q = np.array(s.k.P(*p)), np.array(s.k.P(*q)); d = (q - p) / np.linalg.norm(q - p); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, d); loft(m, [[c + x * r * u + y * r * w for u, w in ((-1.1, -.9), (1.1, -.9), (.6, .7), (-.6, .7))] for c in (p, q)])
    # ---- chimneys
    def stack(s, b, a, hb, ha, z0, string, head, top, slots='SWNE', pair=()):
        """A chimney of the first building: a stone string, a shaft whose corners are cut off above stone stops, a sunk slot in each face under a stone head,
        and a moulded stone cap. pair: two slots on these faces."""
        F, k = s.k.F, s.k; q = lambda g: (b - hb - g, b + hb + g, a - ha - g, a + ha + g); c = .1
        cut = lambda g, c=c: [(b - hb - g + c, a - ha - g), (b + hb + g - c, a - ha - g), (b + hb + g, a - ha - g + c), (b + hb + g, a + ha + g - c), (b + hb + g - c, a + ha + g), (b - hb - g + c, a + ha + g), (b - hb - g, a + ha + g - c), (b - hb - g, a - ha - g + c)]
        ring = lambda g, z, c=c: [k.P(x, y, z) for x, y in cut(g, c)]
        loft(s.worn, [ring(.05, string - .1), ring(.14, string - .04), ring(.14, string + .02), ring(0, string + .14)]); F.plan(s.brick, cut(-.1), head - 6.5, head + .05)   # its core runs down inside the building, or lod.py drops it and leaves the cap in the air
        stop = s.worn if b < 52 else s.cream
        for sd, W, half in F.faces(q(0)):
            us = [0] if sd not in pair else [-.45 * half, .45 * half]; f = Face(W, rect(-half + c, string, half - c, head + .02), .12); w = .09
            for u in us:
                if sd in slots: f.cut(Polygon([(u - w, string + .32), (u + w, string + .32), (u + w, head - .22), (u + .04, head - .16), (u - .04, head - .16), (u - w, head - .22)])); f.lay(s.cream, rect(u - .18, head - .36, u + .18, head), 2); f.lay(stop, rect(u - .2, string, u + .2, string + .34), 2)
            [f.lay(stop, span(e * (half - c), e * (half - c - .13), string, string + .34), 2) for e in (-1, 1)]; f.done(s.brick)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                                       # the cut corners, and their stops
            cb, ca = b + x * hb, a + y * ha; F.plan(s.brick, [(cb - x * c, ca), (cb, ca - y * c), (cb - x * (c + .1), ca - y * (c + .1))], string + .2, head + .02)
            loft(stop, [[k.P(cb - x * c * e, ca, z), k.P(cb, ca - y * c * e, z), k.P(cb - x * .18, ca - y * .18, z)] for e, z in ((.1, string + .05), (.1, string + .2), (.96, string + .42))])
        loft(s.worn, [ring(0, head), ring(.1, head + .09), ring(.1, head + .15), ring(.14, head + .19), ring(.14, top - .1), ring(.02, top)]); F.plan(k.dark, cut(-.16), top - .05, top + .02)
    def stump(s, lo, hi, z0, z1, z2, z3):
        """A breast of plan lo from z0, drawn in between z1 and z2 to plan hi, and up to z3: brick, with a weathered slab on the slope of its two sides."""
        F = s.k.F; F.block(s.brick, lo, z0, z1); F.frustum(s.brick, lo, hi, z1 - .001, z2); F.block(s.brick, hi, z2 - .05, z3); W = F.wall(0, lo[2] + .08, 'S')
        for a, b, e in ((lo[0], hi[0], -1), (lo[1], hi[1], 1)):
            if abs(a - b) > .08: W.relief(s.worn, Polygon([(a + e * .03, z1 - .03), (b + e * .03, z2 + .02), (b - e * .05, z2 + .02), (a - e * .05, z1 - .03)]), 0, -(lo[3] - lo[2] - .25))
    def flue(s, b, a, hb, ha, z0, string, top, n=(2, 0)):
        """A chimney whose head was rebuilt: brick corbels like teeth under a thin slab. n: how many sunk panels on its long and its short faces."""
        F, k = s.k.F, s.k; q = (b - hb, b + hb, a - ha, a + ha); F.block(s.brick, q, z0, top - .1); F.block(s.worn, q, string, string + .09, .09); F.frustum(s.worn, tuple(x + e * .07 for x, e in zip(q, (-1, 1, -1, 1))), q, string + .08, string + .34)
        F.block(s.corbel, q, top - .52, top - .42, .08); F.block(s.corbel, q, top - .17, top - .07, .14); F.block(s.cement, q, top - .07, top, .2)
        for sd, W, half in F.faces(q):
            m = max(2, round(2 * half / .27)); p = 2 * half / m; k.row(W, [-half + (i + .5) * p for i in range(m)], lambda X: X.box(s.corbel, -.07, .07, top - .43, top - .16, -.02, .13))
            j = n[0] if (half > min(hb, ha) + .01) else n[1]
            for i in range(j): u = (i - (j - 1) / 2) * 2 * half / (j + .25); X = k.at(W, u); X.relief(s.cream, rect(-.16, top - .95, .16, top - .6).difference(rect(-.08, top - 2, .08, top - .78)), .05, -.02); X.box(k.dark, -.08, .08, string + .5, top - .78, -.02, .03)
