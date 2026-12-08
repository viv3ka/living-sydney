"""Junctions: where carriageways meet, drawn as they are on the ground.

OpenStreetMap draws a road as a centreline, and bake.py lays a ribbon of the road's width along it. Left to themselves, two
ribbons that meet just cross: the bigger road is painted over the smaller, its lane lines run on through the junction, and
the kerbs meet in square corners. Here every node where three or more carriageway arms meet becomes a junction, worked out
once for the whole city before the tiles are cut:

- its surface, whose kerbs turn each corner on an arc (a kerb return) of a radius that suits the smaller road, laid under the
  roads with no lines on it;
- where each arm's ribbon, and so its lines, begins: at its stop or give-way line, which stands just back from the cross
  street's kerb line, or behind the crossing there;
- the lines painted at its edge: a stop line on each approach to traffic signals, a stop or give-way line where OpenStreetMap
  maps the sign, and each crossing it maps, drawn as its markings say.

Where no signals stand, the two arms that carry on through each other (the bigger road, and of it the straightest pair) run on
unbroken, and only the edge line along them breaks across each side street's mouth. Where signals stand, or no two arms carry
on through, every arm stops at the junction.

Driving is on the left (Australia): standing in a junction and looking out along an arm, the traffic coming in is on the
right-hand half of it.

Everything here is in the bake's metres (x east, y north) and pure: bake.py hands in the roads and the mapped signs, signals
and crossings, and draws what comes back (polygons, intervals along each road, and painted lines).
"""
import collections, math
import numpy as np
import shapely
from shapely.geometry import Polygon

# kerb return radius (m) by the class of the smaller road at the corner (bake.py's classes: 0 motorway .. 6 service)
RADIUS = {0: 9.0, 1: 9.0, 2: 6.0, 3: 6.0, 4: 5.0, 5: 5.0, 6: 3.0}
REACH = 80.0             # how far out along an arm a junction looks
SIGN_REACH = 30.0        # a signal, stop or give-way sign mapped this far up an arm belongs to the junction
ACUTE = 0.55             # radians: arms closer than this meet in a sharp gore, not round a kerb return
STRAIGHT = math.pi - 0.2  # radians: arms this far apart or more meet on a straight kerb
THROUGH = 0.7            # radians: two arms carry on through each other when this close to opposite
EDGE_IN = 0.9            # a side street's surface reaches this far under the through road
MOUTH_MIN = 0.5
LINE_BACK = 0.6          # a stop or give-way line stands this far back from the cross street's kerb line
CROSSING_W = 3.0         # a crossing's width along the road
CROSSING_NEAR = 12.0     # a crossing this far beyond an arm's kerb line is the junction's
STOP_W = 0.4             # a stop or give-way line's width along the road
STOP_GAP = 1.2           # a stop line stands this far back from a crossing
SCRAP = 8.0              # a piece of road left between two junctions' cuts shorter than this is drawn with no lines on it
LINK = 20.0              # an arm this short that reaches another junction is a link inside one junction (between a divided
                         # road's carriageways): at signals it has no stop line of its own
SAME_CROSSING = 4.0      # two crossings mapped this close along one carriageway are one crossing

# painted patterns (ground.ts draws them; keep the numbers in step)
SOLID, GIVE_WAY, DASHES, ZEBRA, LINES = 1, 2, 3, 4, 5
# a road's edge line breaks on its left or right (of the way's direction) where a side street meets it (ground.ts: info bits)
EDGE_LEFT, EDGE_RIGHT = 64, 128


def vkey(x, y):
    """A node's key: OpenStreetMap's shared nodes land on the same quarter metre."""
    return (int(round(x * 4)), int(round(y * 4)))


def rot(u): return np.array([-u[1], u[0]])
def unit(v):
    n = math.hypot(v[0], v[1])
    return v / n if n > 1e-9 else np.array([1.0, 0.0])


class Arm:
    """One way leaving a junction: road k, leaving its vertex at s metres along it, forward (sgn 1) or backward (sgn -1), and
    carrying on into the next way where OpenStreetMap splits the street without a junction (segs: (road, sgn, metres along
    it where the arm enters it, metres out along the arm there, length)). len: how far out the next junction or the street's
    end is; jend: whether a junction ends it. e: how far out its kerbs meet the cross streets' kerbs; m: how far out its kerb
    returns reach; tl, tr: the same on its left and right alone; cut: where its ribbon begins."""
    __slots__ = ('k', 'sgn', 's', 'segs', 'pts', 'd', 'len', 'jend', 'h', 'cl', 'inb', 'outb', 'u', 'th', 'm', 'e', 'tl', 'tr',
                 'name', 'cut')

    def at(a, dist):
        """The point at a distance along the arm, and the arm's direction there."""
        d, p = a.d, a.pts
        if dist <= 0 or len(d) < 2: return p[0] + a.u * dist, a.u
        j = int(np.searchsorted(d, dist)) - 1
        if j >= len(d) - 1: return p[-1] + unit(p[-1] - p[-2]) * (dist - d[-1]), unit(p[-1] - p[-2])
        t = unit(p[j + 1] - p[j]); return p[j] + t * (dist - d[j]), t

    def spans(a, x0, x1):
        """The arm's stretch from x0 to x1 metres out, as intervals along the ways it runs on: [(road, s0, s1, sgn)]."""
        out = []
        for k, sg, s0, off, ln in a.segs:
            lo, hi = max(x0, off), min(x1, off + ln)
            if hi <= lo: continue
            out.append((k, s0 + (lo - off), s0 + (hi - off), sg) if sg > 0 else (k, s0 - (hi - off), s0 - (lo - off), sg))
        return out

    def locate(a, k, at):
        """How far out along the arm road k's point `at` metres along it lies, or None if the arm does not run there."""
        for kk, sg, s0, off, ln in a.segs:
            if kk != k: continue
            x = off + (at - s0) * sg
            if off - 1e-6 <= x <= off + ln + 1e-6: return x
        return None


class Road:
    """What a junction needs of a road: its centreline, half width, class, which way its traffic runs (0 both ways, 1 along the
    way, -1 against it), its lane count and name, and whether it joins junctions at all (bridges and driveways do not)."""
    __slots__ = ('g', 'h', 'cl', 'one', 'n', 'name', 'ok')

    def __init__(s, g, w, cl, one=0, n=2, name='', ok=True): s.g, s.h, s.cl, s.one, s.n, s.name, s.ok = g, w / 2, cl, one, n, name, ok


class Junction:
    __slots__ = ('p', 'arms', 'kind', 'through', 'stops')


class Junctions:
    """The city's junctions. polys: (polygon, the class of road whose surface it takes); cut[k] and plain[k]: intervals
    (s0, s1) of road k, in metres along it, not drawn, or drawn with no lines; edge[k]: (s0, s1, EDGE_LEFT or EDGE_RIGHT) where
    its edge line breaks; paint: (points, width, pattern, road class) for every painted line. islands: raised islands, drawn
    over the roads; traced: the ground where a traced junction stands (traced.py), on which the bake lays no footpath casing."""

    def __init__(s):
        s.list = []; s.polys = []; s.paint = []; s.islands = []; s.traced = []; s.stats = collections.Counter()
        s.cut = collections.defaultdict(list); s.plain = collections.defaultdict(list); s.edge = collections.defaultdict(list)


def _walk(C, S, JV, occ, k, i, sgn, limit):
    """Along road k from vertex i in direction sgn, and on into the next way wherever the street's way ends at a node that only
    one other way carries on from, until a junction, the street's end, or `limit` metres. -> (segs, points, distances, whether a
    junction ends it); segs as Arm's."""
    segs, pts, ds, off, seen = [], [], [], 0.0, {k}
    while True:
        c, s = C[k], S[k]
        idx = np.arange(i, len(c)) if sgn > 0 else np.arange(i, -1, -1)
        d = np.abs(s[idx] - s[i])
        nxt = next((j for j in range(1, len(idx)) if JV[k][idx[j]]), None)
        n = nxt + 1 if nxt is not None else len(idx)
        segs.append((k, sgn, s[i], off, d[n - 1]))
        q = 1 if pts else 0
        pts.extend(c[idx[q:n]]); ds.extend(off + d[q:n])
        off += d[n - 1]
        if nxt is not None: return segs, np.array(pts), np.array(ds), True
        if off >= limit: return segs, np.array(pts), np.array(ds), False
        e = idx[-1]; others = [(kk, ii) for kk, ii in occ[vkey(*c[e])] if (kk, ii) != (k, e)]
        if len(others) != 1: return segs, np.array(pts), np.array(ds), False
        kk, ii = others[0]
        if kk in seen or ii not in (0, len(C[kk]) - 1): return segs, np.array(pts), np.array(ds), False
        seen.add(kk); k, i, sgn = kk, ii, (1 if ii == 0 else -1)


def _arm(r, C, S, JV, occ, k, i, sgn):
    """Road r's arm from vertex i in direction sgn, out to REACH or to the next junction, whichever comes first."""
    segs, pts, d, jend = _walk(C, S, JV, occ, k, i, sgn, REACH)
    keep = d <= min(REACH, d[-1]) + 1e-9
    keep[:2] = True
    a = Arm(); a.segs = segs; a.pts = pts[keep]; a.d = d[keep]; a.len = float(d[-1]); a.jend = jend; a.s = S[k][i]; a.sgn = sgn
    a.h, a.cl, a.name = r.h, r.cl, r.name
    # traffic in: two-way roads both ways; a one-way road only if it runs toward the junction
    a.inb = r.one == 0 or r.one == -sgn; a.outb = r.one == 0 or r.one == sgn
    look = min(6.0, max(0.5, a.len * 0.5))
    a.u = np.array([1.0, 0.0]); p, _ = a.at(look); a.u = unit(p - a.pts[0]); a.th = math.atan2(a.u[1], a.u[0])
    return a


def _corner(a, b):
    """How arm a's left kerb meets arm b's right kerb (b the next arm anticlockwise): the path between them, relative to the
    junction's node, how far out along each arm the kerb leaves its straight line (ta, tb), and how far out along each the two
    straight kerbs meet (ea, eb). Returns (kind, path, ta, tb, ea, eb), kind 'arc', 'sharp' or 'open'."""
    phi = (b.th - a.th) % (2 * math.pi)
    na, nb = rot(a.u), rot(b.u)
    A0, B0 = na * a.h, -nb * b.h
    if phi >= STRAIGHT:
        path = [A0]
        if phi > math.pi + 0.2:   # the outside of a bend: round it about the node
            t0, t1 = math.atan2(A0[1], A0[0]), math.atan2(B0[1], B0[0]); span = (t1 - t0) % (2 * math.pi)
            rr = (a.h + b.h) / 2; nseg = max(2, int(math.ceil(span / 0.3)))
            path += [np.array([math.cos(t0 + span * j / nseg), math.sin(t0 + span * j / nseg)]) * rr for j in range(1, nseg)]
        return 'open', path + [B0], 0.0, 0.0, 0.0, 0.0
    det = -a.u[0] * b.u[1] + b.u[0] * a.u[1]
    if abs(det) < 1e-6: return 'open', [A0, B0], 0.0, 0.0, 0.0, 0.0
    rhs = B0 - A0
    s_ = (rhs[0] * -b.u[1] + b.u[0] * rhs[1]) / det
    t_ = (a.u[0] * rhs[1] - a.u[1] * rhs[0]) / det
    C = A0 + a.u * s_
    if phi > ACUTE:
        R = RADIUS.get(max(a.cl, b.cl), 5.0); tan = math.tan(phi / 2)
        d = R / tan
        room = min(0.45 * a.len - s_, 0.45 * b.len - t_)   # short arms (a dual carriageway's median crossing) take a smaller kerb
        if d > room: d = max(0.0, room); R = d * tan
        if R >= 0.3:
            Ta, Tb = A0 + a.u * (s_ + d), B0 + b.u * (t_ + d)
            O = C + unit(a.u + b.u) * (R / math.sin(phi / 2))
            t0, t1 = math.atan2(Ta[1] - O[1], Ta[0] - O[0]), math.atan2(Tb[1] - O[1], Tb[0] - O[0])
            span = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi   # the short way round, which is the kerb's
            nseg = max(2, int(math.ceil(abs(span) / 0.2)))
            arc = [O + R * np.array([math.cos(t0 + span * j / nseg), math.sin(t0 + span * j / nseg)]) for j in range(nseg + 1)]
            return 'arc', arc, s_ + d, t_ + d, max(0.0, s_), max(0.0, t_)
    if 0 <= s_ <= 30 and 0 <= t_ <= 30: return 'sharp', [C], s_, t_, s_, t_
    return 'open', [A0, B0], 0.0, 0.0, 0.0, 0.0


def _through(arms):
    """The two arms that carry on through each other: the bigger road first, then the straighter pair, then one way or one
    name carrying on. None when no pair is near enough opposite."""
    best = None
    for i in range(len(arms)):
        for j in range(i + 1, len(arms)):
            a, b = arms[i], arms[j]
            dev = abs(math.pi - (b.th - a.th) % (2 * math.pi))
            if dev > THROUGH: continue
            sc = (a.cl + b.cl) * 10 + dev * 3 - (2 if a.k == b.k else 0) - (1 if a.name and a.name == b.name else 0)
            if best is None or sc < best[0]: best = (sc, i, j)
    return best[1:] if best else None


def _valid(ring):
    if len(ring) < 3: return None
    try: g = Polygon(ring)
    except Exception: return None
    if not g.is_valid: g = shapely.make_valid(g)
    parts = [q for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > 0.5]
    g = shapely.union_all(parts) if parts else None
    return g if g is not None and not g.is_empty and g.area > 1.0 else None


def build(roads, signs=(), crossings_dir=None):
    """roads: [Road]; signs: [(x, y, kind, tags)] for OpenStreetMap's highway=traffic_signals, stop, give_way and crossing
    nodes; crossings_dir: {node key: unit vector} giving the direction a mapped footway crosses at a node. -> Junctions."""
    J = Junctions()
    # every carriageway vertex, and how many arms leave it
    C, S, JV = {}, {}, {}
    occ = collections.defaultdict(list)
    for k, r in enumerate(roads):
        if not r.ok: continue
        c = shapely.get_coordinates(r.g)[:, :2]
        if len(c) < 2: continue
        s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
        C[k], S[k] = c, s
        for i, (x, y) in enumerate(c): occ[vkey(x, y)].append((k, i))
    def arms_at(v): return sum((i > 0) + (i < len(C[k]) - 1) for k, i in v)
    jkeys = {key for key, v in occ.items() if len(v) > 1 and arms_at(v) >= 3}
    for k, c in C.items(): JV[k] = np.array([vkey(x, y) in jkeys for x, y in c])
    # the signs, by the road vertex they stand on
    at_node = collections.defaultdict(list)
    for x, y, kind, tags in signs:
        kk = vkey(x, y)
        if kk in occ: at_node[kk].append((kind, tags))
    J.stats['signs on roads'] = sum(len(v) for v in at_node.values())
    # junctions
    jid = {}
    for key in jkeys:
        v = occ[key]; k0, i0 = v[0]; p = C[k0][i0].copy()
        arms = []
        for k, i in v:
            for sgn in (1, -1):
                if (sgn > 0 and i < len(C[k]) - 1) or (sgn < 0 and i > 0):
                    a = _arm(roads[k], C, S, JV, occ, k, i, sgn); a.k = k; arms.append(a)
        arms.sort(key=lambda a: a.th)
        j = Junction(); j.p, j.arms, j.stops = p, arms, {}
        jid[key] = len(J.list); J.list.append(j)
    # which junction each sign belongs to: the one at its node, or else the nearest up the road it stands on (a sign that
    # says which way it faces belongs to the nearest junction that way)
    sig = collections.defaultdict(list)   # junction index -> [(arm index or None, distance, kind, tags)]
    for kk, items in at_node.items():
        if kk in jid:
            for kind, tags in items: sig[jid[kk]].append((None, 0.0, kind, tags))
            continue
        for kind, tags in items:
            d_ = tags.get('direction', '') or tags.get('traffic_signals:direction', '')
            best = None
            for k, i in occ[kk]:
                for sgn in (1, -1):
                    if d_ in ('forward', 'backward') and (d_ == 'forward') != (sgn > 0): continue
                    if (sgn > 0 and i == len(C[k]) - 1) or (sgn < 0 and i == 0): continue
                    segs, pts, ds, jend = _walk(C, S, JV, occ, k, i, sgn, SIGN_REACH)
                    if not jend or ds[-1] > SIGN_REACH: continue
                    k2, sg2, s2, off2, ln2 = segs[-1]
                    if best is None or ds[-1] < best[0]: best = (float(ds[-1]), k2, s2 + sg2 * ln2, sg2, pts[-1])
            if best is None: continue
            dist, k, sj, sgn, pj = best; ji = jid[vkey(*pj)]
            ai = next((n for n, a in enumerate(J.list[ji].arms) if a.k == k and a.sgn == -sgn and abs(a.s - sj) < 0.01), None)
            sig[ji].append((ai, dist, kind, tags))
    for n, j in enumerate(J.list): _shape(J, j, sig.get(n, []))
    _medians(J, jid)
    crossings = _crossings(J, roads, C, S, occ, at_node, crossings_dir or {})
    J.crossings = crossings   # kept for the walking network (paths.py), which joins the footpaths across them
    claimed = set()
    for j in J.list: _lines(J, j, crossings, claimed)
    _midblock(J, roads, C, S, crossings, claimed)
    _tidy(J)
    J.stats['junctions'] = len(J.list)
    return J


def _shape(J, j, signs):
    """A junction's kind, its surface, the edge-line breaks along its through road, and which arms get a stop or give-way
    line (where it stands is settled once the crossings are known, in _lines)."""
    arms, p, d = j.arms, j.p, len(j.arms)
    corners = [_corner(arms[n], arms[(n + 1) % d]) for n in range(d)]
    for a in arms: a.tl = a.tr = a.e = 0.0
    for n, (kind, path, ta, tb, ea, eb) in enumerate(corners):
        a, b = arms[n], arms[(n + 1) % d]
        a.tl, b.tr = ta, tb; a.e, b.e = max(a.e, ea), max(b.e, eb)
    for a in arms: a.m = max(MOUTH_MIN, a.tl, a.tr)
    signals = any(kind == 'traffic_signals' for _, _, kind, _ in signs)
    through = None if signals else _through(arms)
    j.kind = 'signals' if signals else 'priority' if through else 'full'
    J.stats[j.kind] += 1
    j.through = through
    big = min(a.cl for a in arms)

    def mouth(a):
        q, t = a.at(a.m); n = rot(t)
        return q - p + n * -a.h, q - p + n * a.h      # right, left (relative to p)

    if through is None:
        ring = []
        for n, a in enumerate(arms):
            r_, l_ = mouth(a); ring += [r_, l_] + list(corners[n][1])
        g = _valid([tuple(q + p) for q in ring])
        if g is not None: J.polys.append((g, big))
    else:
        ia, ib = through
        for lo, hi in ((ia, ib), (ib, ia)):      # the side anticlockwise from lo to hi, and then the other
            side = [(lo + n) % d for n in range(1, (hi - lo) % d)]
            if not side: continue
            A, B = arms[lo], arms[hi]
            # the side streets' surface, from the through road's middle out round the kerb returns
            path = [q.copy() for q in corners[lo][1]]
            path[0] = path[0] - rot(A.u) * EDGE_IN
            for n in side:
                r_, l_ = mouth(arms[n]); path += [r_, l_] + [q.copy() for q in corners[n][1]]
            path[-1] = path[-1] + rot(B.u) * EDGE_IN
            g = _valid([tuple(q + p) for q in path])
            if g is not None: J.polys.append((g, big))
            # the through road's edge line breaks across them: on A's left and B's right, which are the way's left or right
            # as each arm runs with its way or against it
            for k, lo, hi, sg in A.spans(0, A.tl): J.edge[k].append((lo, hi, EDGE_LEFT if sg > 0 else EDGE_RIGHT))
            for k, lo, hi, sg in B.spans(0, B.tr): J.edge[k].append((lo, hi, EDGE_RIGHT if sg > 0 else EDGE_LEFT))
    # stop and give-way lines: every approach to signals; a stop or give-way line where the sign is mapped
    for n, a in enumerate(arms):
        if not a.inb or (through and n in through): continue
        if signals and a.jend and a.len < LINK: continue
        mine = [(dist, kind) for ai, dist, kind, tags in signs if ai == n or (ai is None and kind in ('stop', 'give_way') and through and d == 3)]
        kind = 'traffic_signals' if signals else next((k_ for _, k_ in mine if k_ in ('stop', 'give_way')), None)
        if kind is None: continue
        at = max((dist for dist, k_ in mine if k_ == 'traffic_signals'), default=0.0)
        j.stops[n] = (at, SOLID if kind in ('traffic_signals', 'stop') else GIVE_WAY)


def _medians(J, jid):
    """Where divided roads cross, OpenStreetMap maps a junction on each carriageway, three or four of them joined by short links;
    the median ground they enclose (a tram reserve, a painted island) is the junction's surface too."""
    nb = collections.defaultdict(set)
    for u, j in enumerate(J.list):
        for a in j.arms:
            if a.jend and a.len < LINK:
                v = jid.get(vkey(*a.pts[-1]))
                if v is not None and v != u: nb[u].add(v); nb[v].add(u)
    done = set()
    for u in list(nb):
        for v in nb[u]:
            for w in nb[u]:
                if w <= v: continue
                for ring in ([u, v, w] if w in nb[v] else None, *([u, v, x, w] for x in nb[v] & nb[w] if x != u)):
                    if ring is None or frozenset(ring) in done: continue
                    done.add(frozenset(ring))
                    g = _valid([tuple(J.list[q].p) for q in ring])
                    if g is None or g.area > LINK * LINK * 1.5: continue
                    J.polys.append((g.buffer(0.3, join_style='mitre'), min(a.cl for q in ring for a in J.list[q].arms))); J.stats['medians'] += 1


def _lines(J, j, crossings, claimed):
    """Where each arm's ribbon begins, and the stop and give-way lines: just back from the cross street's kerb line, behind a
    crossing that stands there, or where a signal is mapped further out. The crossings this near a junction are its own, and
    claimed so (no stop lines of their own in _midblock)."""
    for n, a in enumerate(j.arms):
        mine = []
        for k, _, _, _ in a.spans(0, a.e + CROSSING_NEAR):
            for cs, lit, painted, reach in crossings.get(k, ()):
                x = a.locate(k, cs)
                if x is not None and 0 <= x <= a.e + CROSSING_NEAR: mine.append((x + reach, painted)); claimed.add((k, cs))
        if j.kind == 'priority' and n in j.through: continue
        # only a painted crossing holds the line back: at an unmarked one people cross behind the line, at the kerb ramps
        near = [x for x, painted in mine if painted]
        line = a.e + LINE_BACK
        if near: line = max(line, max(near) + CROSSING_W / 2 + (STOP_GAP if n in j.stops else 0.2))
        if n in j.stops:
            at, pat = j.stops[n]
            if at > line: line = at
            q, t = a.at(line); nrm = rot(t)
            lo, hi = (-a.h, a.h) if not a.outb else (-a.h, 0.0)    # the incoming half, on the right looking out
            J.paint.append((np.array([q + nrm * lo, q + nrm * hi]), STOP_W, pat, a.cl)); J.stats['stop lines'] += 1
        a.cut = line
        for k, lo, hi, _ in a.spans(0, min(line, a.m)): J.cut[k].append((lo, hi))
        if line > a.m:
            for k, lo, hi, _ in a.spans(a.m, line): J.plain[k].append((lo, hi))


def _crossings(J, roads, C, S, occ, at_node, cdir):
    """Each crossing OpenStreetMap maps on a carriageway, painted as its markings say; two mapped within a few metres along the
    same carriageway (a node on the footway and another on the road, or either side of a split in the way) are one crossing,
    the painted, signalled and footway-mapped one first. -> {road: [(metres along, signals, painted, reach)]}, reach being how
    far along the road a skewed crossing's ends stand from its middle"""
    found = []
    for kk, items in at_node.items():
        for kind, tags in items:
            if kind != 'crossing' and not (kind == 'traffic_signals' and tags.get('crossing')): continue
            pat = _pattern(tags)
            for k, i in occ[kk]:
                r = roads[k]; c = C[k]
                t = unit(c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)])
                lit = kind == 'traffic_signals' or tags.get('crossing') == 'traffic_signals'
                found.append((pat is not None, lit, kk in cdir, -len(found), k, i, t, kk, pat))
                break
            J.stats['crossings'] += 1
    # the crossings kept so far, by grid cell: one that merges stands within SAME_CROSSING along and 1.5 m across, so in
    # the cell next door at most (a city has tens of thousands, too many to compare each with all)
    by_road, kept, G = collections.defaultdict(list), collections.defaultdict(list), math.hypot(SAME_CROSSING, 1.5)
    for f in sorted(found, reverse=True):
        _, lit, _, _, k, i, t, kk, pat = f; p = C[k][i]; gx, gy = int(p[0] // G), int(p[1] // G)
        if any(abs(float(np.dot(t, t2))) > 0.9 and abs(float(np.dot(p - p2, t2))) < SAME_CROSSING and abs(float(np.dot(p - p2, rot(t2)))) < 1.5
               for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p2, t2 in kept.get((gx + dx, gy + dy), ())): J.stats['crossings merged'] += 1; continue
        kept[gx, gy].append((p, t)); r = roads[k]; nrm = rot(t)
        across = cdir.get(kk)
        if across is not None and abs(float(np.dot(across, t))) < math.cos(math.radians(55)):
            nrm = across if np.dot(across, nrm) > 0 else -across   # the footway crosses on the skew: paint along it
        wlen = r.h / max(0.35, abs(float(nrm[0] * -t[1] + nrm[1] * t[0])))
        if pat: J.paint.append((np.array([p - nrm * wlen, p + nrm * wlen]), CROSSING_W, pat, r.cl))
        by_road[k].append((S[k][i], lit, pat is not None, abs(float(np.dot(nrm, t))) * wlen if pat else 0.0))
    return by_road


def _midblock(J, roads, C, S, crossings, claimed):
    """Stop lines at crossings with signals away from any junction, on each side, for the traffic coming to them."""
    for k, items in crossings.items():
        r = roads[k]; c, s = C[k], S[k]
        for cs, lit, _, reach in items:
            if not lit or (k, cs) in claimed: continue
            for side in (1, -1):        # side 1: traffic coming along the way, stopping before the crossing
                if r.one and r.one != side: continue
                at = cs - side * (reach + CROSSING_W / 2 + STOP_GAP)
                if not 0 < at < s[-1]: continue
                q = _point(c, s, at); t = unit(_point(c, s, min(s[-1], at + 0.5)) - _point(c, s, max(0.0, at - 0.5))); nrm = rot(t)
                # keeping left: coming along the way its half is on the way's left, coming against it on the way's right
                lo, hi = (-r.h, r.h) if r.one else ((0.0, r.h) if side > 0 else (-r.h, 0.0))
                J.paint.append((np.array([q + nrm * lo, q + nrm * hi]), STOP_W, SOLID, r.cl))
                J.stats['stop lines'] += 1


def _point(c, s, at):
    j = int(np.clip(np.searchsorted(s, at) - 1, 0, len(s) - 2)); f = (at - s[j]) / max(1e-9, s[j + 1] - s[j])
    return c[j] + (c[j + 1] - c[j]) * f


def merged(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1] + 1e-6: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return [tuple(x) for x in out]


def _tidy(J):
    """Merge each road's intervals; what is left between two junctions' cuts, if short, has no lines on it."""
    for k in list(J.cut):
        cut = merged(J.cut[k]); J.cut[k] = cut
        J.plain[k] = J.plain.get(k, []) + [(a1, b0) for (a0, a1), (b0, b1) in zip(cut, cut[1:]) if b0 - a1 < SCRAP]
    for k in list(J.plain): J.plain[k] = merged(J.plain[k])


def _pattern(tags):
    """How a crossing is painted, from its tags: crossing:markings when mapped; else a zebra for a zebra or marked crossing, two
    broken lines for one at signals (Australia's marked foot crossing), and nothing for an unmarked one. OpenStreetMap's
    crossing=uncontrolled is a marked crossing without signals, which in Australia is a zebra."""
    m, cr = tags.get('crossing:markings', ''), tags.get('crossing', '')
    if m in ('zebra', 'ladder', 'ladder:skewed', 'ladder:paired', 'rainbow', 'piano', 'zebra:double', 'zebra:bicolour'): return ZEBRA
    if m in ('dashes', 'dots', 'lines;dashes', 'dashes;lines'): return DASHES
    if m in ('lines', 'lines:paired'): return LINES
    if m in ('no', 'surface') or cr in ('unmarked', 'informal', 'no') and m in ('', 'no'): return None
    if cr in ('zebra', 'marked', 'uncontrolled') or tags.get('crossing_ref') == 'zebra' or m == 'yes' and cr != 'traffic_signals': return ZEBRA
    if cr == 'traffic_signals' or tags.get('crossing_ref') in ('pelican', 'toucan', 'puffin', 'pegasus'): return DASHES
    return None
