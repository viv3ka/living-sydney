"""Spike: OSM streets -> roads built from a few parametric pieces.

OSM is first turned into a graph: junction nodes (three or more streets) and the edges between them.
Every piece of surface is then one of these, each with its own few numbers:

  straight   a quad between two cross-sections                                        (2 triangles)
  bend       at an OSM node: an arc about a centre C with radius R, cut into rings of quads
  taper      a bend with no angle: one quad whose two ends differ in width
  core       at a junction: the polygon whose corners are where neighbouring streets' kerb lines cross
  stub       a quad joining a street's first cross-section to its side of the core
  return     at each junction corner: a kerb arc (centre, KERB_R) and the fan between it and the core's corner

Neighbouring pieces use the same end points, so the surface is continuous by construction.
The footpath and kerb are the same pieces offset outward.

  python build.py LAYERS.pkl OUT.json
"""
import sys, json, math, pickle
from collections import defaultdict
import numpy as np, shapely, mapbox_earcut as earcut
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union, substring

# ---- the parameters -------------------------------------------------------------------------------------------------
LANE = 3.1          # m, one traffic lane
GUTTER = 0.5        # m, kerb to lane edge, each side
PARK = 2.1          # m, a parking lane each side of a street whose lanes are not mapped
LANES = {0: 3, 1: 3, 2: 2, 3: 2, 4: 2, 5: 2, 6: 1}   # lanes by class when unmapped
PARKED = {4, 5}     # classes that get parking lanes when their lanes are unmapped
CUT = 12.0          # m, a bend starts at most this far either side of its node
BEND_STEP = 8.0     # degrees of turn per ring of a bend
TAPER = 30.0        # m, length of a width change
SLOPE_STEP = 10.0   # m, between cross-sections along a straight that climbs or dips
RAIL_TOL = 1.0      # m, how far a carriageway's reference kerb may be moved to straighten it
TAPER_STEP = 2.5    # m, between cross-sections where the width is changing
KERB_R = 5.0        # m, kerb return radius
RETURN_STEP = 15.0  # degrees per facet of a kerb return
KERB_H = 0.15       # m, kerb height
FOOT = 3.0          # m, footpath and verge
LANE_FOOT = 1.0     # m, the narrow footpath beside a lane or alley, and the strip beside a motorway
DASH, GAP, LINE_W = 3.0, 9.0, 0.12   # centre line
LINK_W, LINK_MAX = 2.5, 40.0   # m, a footway link's width, and the longest footway that counts as a link between streets
SLIVER = 3.0        # m, ground narrower than this between paved surfaces is paved as footpath
CROSS = 3.0         # m, width of a signalled pedestrian crossing, between its two lines
CROSS_LINE = 0.15   # m, those lines
SETBACK = 1.0       # m, from a signalled junction's crossing back to the stop line
MID_SETBACK = 3.0   # m, the same at a signalled crossing between junctions: a full crossing's width
SIGN_NEAR = 25.0    # m, a stop or give-way sign mapped this close along an arm makes that arm give way
SIGNAL_NEAR = 20.0  # m, a junction with a mapped signal this close is signalled
ZEBRA_L, ZEBRA_BAR = 3.6, 0.6    # m, a zebra's length along the road, and its bars and the gaps between them
GIVE_DASH = 0.6     # m, the dashes and gaps of the broken line across the half of a mouth that traffic leaves by
HOLD_W = 0.3        # m, hold line at a junction
STRAIGHT = math.radians(2)    # a node turning less than this is no bend
BULB_R, BULB_MIN = 0.0, 40.0   # m, the radius of a dead-end residential street's turning bulb (0: none, just a round end), and the least length of street that gets one
NARROW = 2 * LANE + 2 * GUTTER   # m, the least a street is narrowed to so that a tight corner fits
TIGHT = 0.5         # a bend whose radius is under this share of the half-width is mitred, not curved
INNER = 1.0         # m, the least radius of a bend's inside kerb: nodes that would bend tighter are dropped
CLEAR = 12.0        # m, a street leaves a junction straight: its nodes this close to the junction are dropped,
CLEAR_OFF = 0.75    # m, unless dropping one would move the street's line more than this
DECK = 6.0          # m, a bridge's deck above what it crosses, per OSM layer (the ground here is flat: see heights)
RISE_MIN = 80.0     # m, a bridge shorter than this stays level and what it crosses dips under it; a longer one rises over
LEVEL_DECK = 0.01   # the level given to a deck that stays at ground height
GRADE = 0.06        # the steepest a road may climb to reach a deck
EASE = 20.0         # m, length over which a change of grade is rounded
DECK_T = 1.0        # m, a deck's thickness
PARAPET = 1.0       # m, the wall along a deck's or an embankment's edge
MEDIAN = 40.0       # m, how far across a median the opposing carriageway is looked for
MERGE = 14.0        # m, junctions joined by an edge shorter than this are one junction (two carriageways' crossings of one street, a stagger)
ACUTE = math.radians(35)      # two arms closer in direction than this meet in a nose, not a corner
NOSE_CUT = 6.0      # m, the longest end cut off a kerb where it runs on past another kerb it crosses
NOSE_MAX = 40.0     # m, kerb lines that cross farther than this from the junction do not make a corner there
OPPOSITE = math.radians(25)   # two arms this close to a straight line share a kerb line: no corner between them

def rot(v): return np.array([-v[1], v[0]])          # left normal
def unit(v): return v / np.linalg.norm(v)
def key(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def cross2(a, b): return a[0] * b[1] - a[1] * b[0]
def turn(u, v): return math.atan2(cross2(u, v), float(np.dot(u, v)))
def meet(p, d, q, e):
    """Where the line p + s d crosses q + u e: (point, s, u)."""
    den = cross2(d, e); s = cross2(q - p, e) / den; u = cross2(q - p, d) / den
    return p + s * d, s, u

# ---- the pieces go into this ----------------------------------------------------------------------------------------
class Out:
    """Triangles by layer, each corner with its height (zf gives the height of a point; whoever is drawing sets it)."""
    def __init__(self): self.t = defaultdict(list); self.kerb = []; self.s3 = []; self.cuts = []; self.gores = []; self.n = defaultdict(int); self.zf = lambda p: 0.0; self.deck = False
    def tri(self, layer, a, b, c):
        if abs(cross2(b - a, c - a)) > 1e-6: self.t[layer].append((a, b, c, (self.zf(a), self.zf(b), self.zf(c)), self.deck))
    def quad(self, layer, a, b, c, d): self.tri(layer, a, b, c); self.tri(layer, a, c, d)
    def quadz(self, layer, pts, zs):
        """A quad whose corners' heights are given, not looked up."""
        for i, j, k in ((0, 1, 2), (0, 2, 3)):
            if abs(cross2(pts[j] - pts[i], pts[k] - pts[i])) > 1e-6: self.t[layer].append((pts[i], pts[j], pts[k], (zs[i], zs[j], zs[k]), self.deck))
    def wall(self, a, b):
        if np.linalg.norm(b - a) > 1e-4: self.kerb.append((a, b, self.zf(a), self.zf(b)))
    def face(self, *corners):
        """A quad of structure (deck side, underside, parapet, retaining wall): corners as (point, height)."""
        self.s3.append([(p[0], z, -p[1]) for p, z in corners])

# ---- OSM -> graph ---------------------------------------------------------------------------------------------------
def width_of(r):
    w = r[15].get('width', '')
    try: return float(w.split()[0])
    except Exception: pass
    try: return int(r[7]) * LANE + 2 * GUTTER
    except Exception: pass
    if r[12] == 'living_street': return LANES[6] * LANE + 2 * GUTTER      # a shared street is as narrow as a lane
    if r[1] in PARKED: return (LANE + PARK if r[8] == 'yes' else 2 * LANE + (2 if r[1] == 4 else 1) * PARK) + 2 * GUTTER      # a residential street: parking on one side
    return LANES[r[1]] * LANE + 2 * GUTTER

def tidy(pts, ws, lv):
    """Drop the nodes that are neither a bend nor a change of width or level (crossings, survey points)."""
    keep, kw, kl = [pts[0]], [], []
    for i in range(1, len(pts) - 1):
        if abs(turn(unit(pts[i] - keep[-1]), unit(pts[i + 1] - pts[i]))) < STRAIGHT and ws[i - 1] == ws[i] and lv[i - 1] == lv[i]: continue
        keep.append(pts[i]); kw.append(ws[i - 1]); kl.append(lv[i - 1])
    keep.append(pts[-1]); kw.append(ws[-1]); kl.append(lv[-1])
    return np.array(keep), kw, kl

def graph(ways):
    """ways: [(coords, width, cls, oneway)] -> edges [{'pts', 'w' per segment, 'cls', 'oneway'}] running junction to junction."""
    use = defaultdict(int)
    for c, *_ in ways:
        for i, p in enumerate(c): use[key(p)] += 1 if i in (0, len(c) - 1) else 2
    pieces = []
    for c, w, cls, flow, lv in ways:    # lv: each segment's level, 0 on the ground; split each way at the junctions along it (w: one width per segment; flow: 1 one-way along it, -1 against, 0 two-way)
        a = 0
        for i in range(1, len(c)):
            if i == len(c) - 1 or use[key(c[i])] >= 3: pieces.append({'pts': c[a:i + 1], 'w': list(w[a:i]), 'lv': list(lv[a:i]), 'cls': cls, 'flow': flow}); a = i
    ends = defaultdict(list)
    for i, p in enumerate(pieces): ends[key(p['pts'][0])].append((i, 0)); ends[key(p['pts'][-1])].append((i, 1))
    def other(i, end):              # the piece continuing through a node only two pieces touch
        es = ends[key(pieces[i]['pts'][-1 if end else 0])]
        if len(es) != 2: return None
        o = es[0] if es[1] == (i, end) else es[1]
        return None if o[0] == i else o
    seen, edges = set(), []
    for i in range(len(pieces)):
        if i in seen: continue
        cur, guard = (i, 0), 0
        while other(*cur) and guard < len(pieces): o = other(*cur); cur = (o[0], 1 - o[1]); guard += 1
        pts, ws, lvs, cls, flows = [], [], [], 9, []
        while True:
            j, start = cur; seen.add(j); p = pieces[j]
            c, w, l = (p['pts'], p['w'], p['lv']) if start == 0 else (p['pts'][::-1], p['w'][::-1], p['lv'][::-1])
            pts += list(c if not pts else c[1:]); ws += list(w); lvs += list(l); cls = min(cls, p['cls']); flows.append(p['flow'] * (1 if start == 0 else -1))
            o = other(j, 1 - start)
            if not o or o[0] in seen: break
            cur = (o[0], o[1])
        pts, ws, lvs = tidy(np.array(pts), ws, lvs)
        edges.append({'pts': pts, 'w': ws, 'lv': lvs, 'cls': cls, 'oneway': all(flows), 'flow': flows[0] if all(flows) else 0})
    deg = defaultdict(int)
    for e in edges: deg[key(e['pts'][0])] += 1; deg[key(e['pts'][-1])] += 1
    return edges, deg

def rails(edges):
    """Rebuild each one-way carriageway whose lanes come and go from its two kerb lines. OpenStreetMap draws such a road down
    its middle, so its line steps sideways by half a lane wherever a lane is added, though one kerb, usually the median's, runs
    straight on. Here each kerb line is laid out from the mapped line and widths; the one that turns less is taken as the
    reference and straightened (RAIL_TOL); and the road's middle and width at every node are read back off the two. So lanes are
    added and dropped on one side only, and the reference kerb stays a clean line."""
    for e in edges:
        p, w = e['pts'], e['w']
        if not e['oneway'] or len(p) < 3 or max(w) - min(w) < 0.5: continue
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); n = len(p)
        nrm = [rot(unit(unit(p[min(i + 1, n - 1)] - p[i] if i < n - 1 else p[i] - p[i - 1]) + unit(p[i] - p[max(i - 1, 0)] if i else p[1] - p[0]))) for i in range(n)]
        h = [w[0] / 2] + [(w[i - 1] if seg[i - 1] >= seg[i] else w[i]) / 2 for i in range(1, n - 1)] + [w[-1] / 2]    # each node takes its longer segment's width
        kerbs = [np.array([p[i] + nrm[i] * h[i] * sd for i in range(n)]) for sd in (1, -1)]
        bends = [sum(abs(turn(unit(k[i] - k[i - 1]), unit(k[i + 1] - k[i]))) for i in range(1, n - 1) if np.linalg.norm(k[i] - k[i - 1]) > 0.1 and np.linalg.norm(k[i + 1] - k[i]) > 0.1) for k in kerbs]
        ref, other = (kerbs[0], kerbs[1]) if bends[0] <= bends[1] else (kerbs[1], kerbs[0])
        line = LineString(ref).simplify(RAIL_TOL); ref = np.array([line.interpolate(line.project(shapely.Point(q))).coords[0] for q in ref])
        mid = (ref + other) / 2; mid[0], mid[-1] = p[0], p[-1]                    # (its ends stay on its junctions)
        wn = np.linalg.norm(ref - other, axis=1); S0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
        e['pts'] = mid; e['w'] = [float((wn[i] + wn[i + 1]) / 2) for i in range(n - 1)]; e['rail'] = (LineString(mid), S0, wn)

def calm(edges):
    """A width that lasts less than a taper's length between two longer stretches is noise (a few metres of a street tagged as
    another kind): it takes the width of the longer stretch beside it."""
    for e in edges:
        w = e['w']; seg = np.linalg.norm(np.diff(e['pts'], axis=0), axis=1); runs = []
        for i in range(len(w)):
            if runs and abs(w[runs[-1][0]] - w[i]) < 0.05: runs[-1][1] = i + 1
            else: runs.append([i, i + 1])
        for k, (i, j) in enumerate(runs):
            if 0 < k < len(runs) - 1 and seg[i:j].sum() < TAPER:
                before, after = runs[k - 1], runs[k + 1]
                e['w'][i:j] = [w[before[0]] if seg[before[0]:before[1]].sum() >= seg[after[0]:after[1]].sum() else w[after[0]]] * (j - i)

def network(ways, inside):
    """The graph, without the stubs: a dead-end edge shorter than it is wide is a driveway mouth or a turning head, not a street."""
    while True:
        edges, deg = graph(ways)
        def stub(e):
            dead = [deg[key(p)] == 1 and inside.contains(shapely.Point(p)) for p in (e['pts'][0], e['pts'][-1])]
            return any(dead) and LineString(e['pts']).length < max(e['w']) + FOOT
        keep = [e for e in edges if not stub(e)]
        if len(keep) == len(edges): return edges, deg
        ways = [(e['pts'], e['w'], e['cls'], e['flow'], e['lv']) for e in keep]

# ---- junction: core, stubs, returns ---------------------------------------------------------------------------------
def junction(node, arms, out):
    """arms: [{'d' outward unit, 'h' half-width, 'room' metres it may use}]. Sets each arm's 'L' and 'R': where its edge begins."""
    arms.sort(key=lambda a: math.atan2(*(a['o'] + a['d'] * MERGE - node)[::-1]))
    core = []
    for k, a in enumerate(arms):
        b = arms[(k + 1) % len(arms)]                       # the corner between a's left kerb and b's right kerb
        phi = turn(a['d'], b['d']) % (2 * math.pi) or 2 * math.pi
        A, B = a['o'] + rot(a['d']) * a['h'], b['o'] - rot(b['d']) * b['h']
        fa, fb = a['footL'], b['footR']; Af, Bf = A + rot(a['d']) * fa, B - rot(b['d']) * fb
        if abs(phi - math.pi) < OPPOSITE:                   # one kerb line runs straight across: no corner
            if np.linalg.norm(A - B) < 1.0 and not (np.linalg.norm(a['o'] - b['o']) < 0.1 and abs(a['h'] - b['h']) < 0.05): A = B = (A + B) / 2      # (nearly one point: one point)
            elif np.linalg.norm(a['o'] - b['o']) < 0.1 and abs(a['h'] - b['h']) < 0.05:      # the two arms' kerbs meet in one point, mitred,
                m = unit(rot(a['d']) - rot(b['d'])); A = B = a['o'] + m * a['h'] / max(float(np.dot(m, rot(a['d']))), 0.5)   # not in two a step apart
                out.tri('footpath', A, Af, Bf)
            a['L'] = a['coreL'] = A; b['R'] = b['coreR'] = B; core += [A, B] if np.linalg.norm(A - B) > 0.05 else [A]
            out.quad('footpath', A, Af, Bf, B); out.wall(A, B); continue
        K, s, u = meet(A, a['d'], B, b['d'])                # the core's corner: where the two kerb lines cross
        if phi < ACUTE and min(s, u) > 0:                   # two streets running together to a nose stay at one height until they part
            a['level'] = max(a.get('level', 0.0), min(s, a['reach'])); b['level'] = max(b.get('level', 0.0), min(u, b['reach']))
        if max(s, u) > NOSE_MAX or max(s - a['reach'], u - b['reach']) > 0 or min(s, u) < -MERGE:      # the kerb lines cross too far off, or past the end of a street: a blunt nose instead
            far = max(s, u) > NOSE_MAX                        # near-parallel arms (two carriageways side by side): the nose sits at the junction
            Ka, Kb = A + a['d'] * (0 if far else max(0, min(s, a['reach']))), B + b['d'] * (0 if far else max(0, min(u, b['reach'])))
            a['L'] = a['coreL'] = Ka; b['R'] = b['coreR'] = Kb; core += [Ka, Kb]; out.wall(Ka, Kb)
            out.quad('footpath', Ka, Ka + rot(a['d']) * fa, Kb - rot(b['d']) * fb, Kb); continue
        Kf = meet(Af, a['d'], Bf, b['d'])[0]
        if np.linalg.norm(Kf - K) > 2 * FOOT: Kf = K + unit(Kf - K) * 2 * FOOT      # a very sharp corner's footpath stops short
        core.append(K); a['coreL'] = b['coreR'] = K; arc, r = [K], 0
        if ACUTE <= phi < math.pi:                          # a kerb return (a sharp nose has none: its kerbs meet in a point): centre C, radius r, tangent to both kerbs
            tl = max(0.0, min(KERB_R / math.tan(phi / 2), a['room'] - s, b['room'] - u, a['reach'] - s, b['reach'] - u)); r = tl * math.tan(phi / 2)
            if tl > 0.3:
                C = K + unit(a['d'] + b['d']) * (r / math.sin(phi / 2)); Ta, Tb = K + a['d'] * tl, K + b['d'] * tl
                n = max(2, math.ceil((math.pi - phi) / math.radians(RETURN_STEP)))
                a0 = math.atan2(*(Ta - C)[::-1]); sweep = -(math.pi - phi)
                arc = [Ta] + [C + r * np.array([math.cos(a0 + sweep * i / n), math.sin(a0 + sweep * i / n)]) for i in range(1, n)] + [Tb]
                for p, q in zip(arc[:-1], arc[1:]): out.tri('road', K, p, q); out.wall(p, q)
                out.n['returns'] += 1
        a['L'], b['R'] = arc[0], arc[-1]
        Pa, Pb = arc[0] + rot(a['d']) * fa, arc[-1] - rot(b['d']) * fb       # where the two streets' footpaths' back edges begin
        if len(arc) > 1 and float(np.dot(Pa - Kf, a['d'])) > 0 and float(np.dot(Pb - Kf, b['d'])) > 0:
            # footpath round the return: its back edge is one curve from the one street's back edge to the other's, tangent to
            # both (a quadratic through their crossing Kf), whatever the two widths are
            back = [(1 - t) ** 2 * Pa + 2 * t * (1 - t) * Kf + t * t * Pb for t in np.linspace(0, 1, len(arc))]
            for p, q, pi, qi in zip(arc[:-1], arc[1:], back[:-1], back[1:]): out.quad('footpath', p, q, qi, pi)
        elif phi < ACUTE:                                   # a sharp nose (a merge, a fork): one solid wedge between the two kerbs, from their
            g = min(NOSE_MAX, (fa + fb) / (2 * math.sin(phi / 2)))      # meeting point out to where the streets' own footpaths part
            if g > 0.5: out.gores.append((K, a, b, g))
        else:                                               # or a sharp back corner at Kf
            for p, q in zip(arc[:-1], arc[1:]): out.tri('footpath', Kf, p, q)
            out.tri('footpath', Kf, arc[0] + rot(a['d']) * fa, arc[0]); out.tri('footpath', Kf, arc[-1], arc[-1] - rot(b['d']) * fb)
    for a in arms:                                           # stubs
        out.quad('road', a['coreR'], a['coreL'], a['L'], a['R']); a['used'] = max(0.0, *(float(np.dot(p - a['o'], a['d'])) for p in (a['L'], a['R'])))
    if len(core) >= 3:
        c = np.array(core); idx = earcut.triangulate_float64(c, np.array([len(c)])).reshape(-1, 3)
        for t in idx: out.tri('road', c[t[0]], c[t[1]], c[t[2]])
    out.n['junctions'] += 1
    return core

def bar(out, a, s, y0, y1, w, dash=0):
    """A painted line across an arm, s metres out from its node, from y0 to y1 metres left of its centre line; broken into
    dashes of that length, with gaps as long, if dash is given."""
    c = a['o'] + a['d'] * s; n = rot(a['d']); t = a['d'] * w / 2; y = y0
    while y < y1 - 1e-6:
        e = y1 if not dash else min(y + dash, y1)
        out.quad('paint', c + n * y - t, c + n * e - t, c + n * e + t, c + n * y + t); y = e + dash if dash else y1

def approach(a):
    """How much of an arm's width drives toward the junction: (from, to) left of its centre line, or None if none does."""
    h = a['h']                                               # lines run all the way to the kerb
    if not a['oneway']: return (-h, 0.0)                     # drive on the left: the half on the arm's right, looking out from the junction
    return (-h, h) if (a['flow'] == 1) == (a['end'] == 1) else None

def hold(node, arms, out, signalled, signs=(), xings=()):
    """Unsignalled: the through road is the straightest pair of arms of the best class; every other arm gives way at a line
    drawn on the through road's kerb line, across the arm's mouth. Signalled: every arm has a pedestrian crossing (two lines,
    kerb to kerb) just outside the kerb returns, and its stop line is set back behind that."""
    if signalled:
        for a in arms:                                       # a pedestrian crossing only on the arms OSM maps one on
            s0 = a['used'] + 0.5; out.zf = a['edge']['zf']; reach = LineString([a['o'], a['o'] + a['d'] * (a['used'] + 12)])
            x = next((t for q, t in xings if reach.distance(shapely.Point(q)) < 3), None)
            if x is None:
                if approach(a): bar(out, a, a['used'] + HOLD_W / 2, *approach(a), HOLD_W)      # the stop line alone, at the mouth
                continue
            dash = GIVE_DASH if 'dash' in x.get('crossing:markings', '') else 0; a['edge']['skip'][a['end']] = CROSS + SETBACK + 2.0
            bar(out, a, s0, -a['h'], a['h'], CROSS_LINE, dash); bar(out, a, s0 + CROSS, -a['h'], a['h'], CROSS_LINE, dash)
            if approach(a): bar(out, a, s0 + CROSS + SETBACK, *approach(a), HOLD_W)
        out.n['signalled'] += 1; return
    signed = [a for a in arms if any(LineString([a['o'], a['o'] + a['d'] * SIGN_NEAR]).distance(shapely.Point(q)) < 3 for q in signs)]
    if signed: giving, td = signed, next((a['d'] for a in arms if not any(a is g for g in signed)), None)      # mapped stop and give-way signs say who gives way
    else:                                                    # else the through road: the best class, then the widest, then the straightest pair
        pair = min(((a['cls'] + b['cls'], -(a['h'] + b['h']), float(np.dot(a['d'], b['d'])), i, j) for i, a in enumerate(arms) for j, b in enumerate(arms)
                    if i < j and float(np.dot(a['d'], b['d'])) < -0.7), default=None)
        giving = [a for k, a in enumerate(arms) if not pair or k not in pair[3:]]; td = arms[pair[3]]['d'] if pair else None
    for a in giving:
        out.zf = a['edge']['zf']; n = rot(a['d']); u = n     # the line runs parallel to the through road, or square if that is too skew
        if td is not None and abs(float(np.dot(td, a['d']))) < 0.5: u = td if float(np.dot(td, n)) > 0 else -td
        P = max((a['coreL'], a['coreR']), key=lambda p: float(np.dot(p - a['o'], a['d'])))    # through the mouth's outer corner
        if float(np.dot(P - a['o'], a['d'])) < 0: P = a['o'] + a['d'] * a['used']
        yP = float(np.dot(P - a['o'], n)); at = lambda y: P + u * ((y - yP) / float(np.dot(u, n))); t = a['d'] * HOLD_W
        solid = approach(a); y = solid[1] if solid else -a['h']
        if solid: out.quad('paint', at(solid[0]), at(solid[1]), at(solid[1]) + t, at(solid[0]) + t)
        while y + GIVE_DASH <= a['h'] + 1e-6:                # the rest of the mouth: the same line, broken
            out.quad('paint', at(y), at(y + GIVE_DASH), at(y + GIVE_DASH) + t, at(y) + t); y += 2 * GIVE_DASH

def decks(edges):
    """Decide, for each bridge, whether it rises or stays level. A deck leaves the ground only to clear a road: one that passes
    over no road here (a bridge over water) stays level. Of those that do, with flat ground there is no telling a flyover from a
    street over a cutting, so length decides: a short bridge stays level and each road under it dips, DECK lower; a long one
    rises, and each road under it is held DECK below it."""
    for e in edges: e['dips'] = []; e['caps'] = []
    for e in edges:
        i = 0
        while i < len(e['lv']):
            if e['lv'][i] <= LEVEL_DECK: i += 1; continue
            j = i
            while j < len(e['lv']) and e['lv'][j] > LEVEL_DECK: j += 1
            run = LineString(e['pts'][i:j + 1]); ends = (np.array(run.coords[0]), np.array(run.coords[-1])); under = []
            for o in edges:                                  # the roads it passes over (not those it joins at its own ends)
                if o is e: continue
                ol = LineString(o['pts']); x = run.intersection(ol)
                for g in getattr(x, 'geoms', [x]):
                    if g.geom_type == 'Point' and min(np.linalg.norm(np.array(g.coords[0]) - q) for q in ends) > 1.0: under.append((o, ol, g))
            if not under:                                    # over water or a valley, nothing here needs clearing: the deck stays level
                e['lv'][i:j] = [LEVEL_DECK] * (j - i)
            elif run.length < RISE_MIN:                      # a short bridge over roads stays level, and they dip under it
                e['lv'][i:j] = [LEVEL_DECK] * (j - i)
                for o, ol, g in under: o['dips'].append(np.array(g.coords[0]))
            else:                                            # a long one rises: whatever passes under it stays DECK below it there
                for o, ol, g in under:
                    So = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o['pts'], axis=0), axis=1))])
                    seg = int(np.clip(np.searchsorted(So, ol.project(g)) - 1, 0, len(o['lv']) - 1))
                    if o['lv'][seg] < e['lv'][i]: o['caps'].append((np.array(g.coords[0]), e['lv'][i] - DECK))
            i = j
    for o in edges:                                          # give each road a node where it passes under a deck
        for q in o['dips'] + [c[0] for c in o['caps']]:
            line = LineString(o['pts']); sq = line.project(shapely.Point(q)); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o['pts'], axis=0), axis=1))])
            k = int(np.clip(np.searchsorted(S, sq), 1, len(S) - 1))
            if min(abs(S - sq)) < 0.5: continue
            o['pts'] = np.insert(o['pts'], k, q, axis=0); o['w'].insert(k, o['w'][k - 1]); o['lv'].insert(k, o['lv'][k - 1])

def merges(edges, deg, find):
    """Where two streets leave a junction side by side (a merge, a fork), they are one surface until their kerbs part. That
    distance, along each, is found here from the plan alone, and a node put there: the height solver holds each street at
    the junction's height that far, so the two never overlap at different heights."""
    at = defaultdict(list)
    for e in edges:
        p = e['pts']; L = LineString(p).length; both = deg[key(p[0])] >= 3 and deg[key(p[-1])] >= 3; e['hold'] = [0.0, 0.0]
        for end, (o, nxt, w) in enumerate(((p[0], p[1], e['w'][0]), (p[-1], p[-2], e['w'][-1]))):
            if deg[key(o)] >= 3: at[find(key(o))].append((e, end, o, unit(nxt - o), w / 2, L * (0.45 if both else 0.9)))
    for arms in at.values():
        node = np.mean([a[2] for a in arms], axis=0); arms.sort(key=lambda a: math.atan2(*(a[2] + a[3] * MERGE - node)[::-1]))
        for k, a in enumerate(arms):
            b = arms[(k + 1) % len(arms)]
            if b is a: continue
            phi = turn(a[3], b[3]) % (2 * math.pi)
            if not 1e-3 < phi < ACUTE: continue
            _, sa, sb = meet(a[2] + rot(a[3]) * a[4], a[3], b[2] - rot(b[3]) * b[4], b[3])
            if min(sa, sb) <= 0: continue
            a[0]['hold'][a[1]] = max(a[0]['hold'][a[1]], min(sa, a[5])); b[0]['hold'][b[1]] = max(b[0]['hold'][b[1]], min(sb, b[5]))
    for e in edges:
        for end in (0, 1):
            h = e['hold'][end]
            if h <= 0: continue
            S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e['pts'], axis=0), axis=1))]); sq = h if end == 0 else S[-1] - h
            if not 1 < sq < S[-1] - 1 or min(abs(S - sq)) < 0.5: continue
            k = int(np.clip(np.searchsorted(S, sq), 1, len(S) - 1)); q = np.array(LineString(e['pts']).interpolate(sq).coords[0])
            e['pts'] = np.insert(e['pts'], k, q, axis=0); e['w'].insert(k, e['w'][k - 1]); e['lv'].insert(k, e['lv'][k - 1])

def heights(edges, find):
    """Each edge's height profile. The ground is flat here, so a rising deck sits DECK above it per layer, level along its
    length; a road under a level deck sits DECK below; and every other road climbs or falls to meet them no steeper than GRADE.
    (In the bake the ground's own heights take the place of 0, and say which of the two a bridge is.)"""
    H, D, C = defaultdict(float), defaultdict(float), defaultdict(lambda: 1e9); k = lambda p: find(key(p))
    for e in edges:
        e['zn'] = [max(e['lv'][max(i - 1, 0)], e['lv'][min(i, len(e['lv']) - 1)]) for i in range(len(e['pts']))]
        e['dn'] = [-DECK if any(np.linalg.norm(p - q) < 0.5 for q in e['dips']) else 0.0 for p in e['pts']]
        e['cn'] = [min([c for q, c in e['caps'] if np.linalg.norm(p - q) < 0.5], default=1e9) for p in e['pts']]      # ceilings
        S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e['pts'], axis=0), axis=1))])                    # the nodes held level with each end
        e['rigid'] = [[i for i in range(len(S)) if S[i] <= e['hold'][0] + 0.01], [i for i in range(len(S)) if S[-1] - S[i] <= e['hold'][1] + 0.01]]
    for _ in range(200):
        changed = False
        for e in edges:
            z, d, c, p = e['zn'], e['dn'], e['cn'], e['pts']; z[0] = max(z[0], H[k(p[0])]); z[-1] = max(z[-1], H[k(p[-1])]); d[0] = min(d[0], D[k(p[0])]); d[-1] = min(d[-1], D[k(p[-1])])
            c[0] = min(c[0], C[k(p[0])]); c[-1] = min(c[-1], C[k(p[-1])])
            for i in list(range(1, len(p))) + list(range(len(p) - 2, -1, -1)):
                for j in (i - 1, i + 1):
                    if 0 <= j < len(p):
                        g = GRADE * np.linalg.norm(p[i] - p[j]); z[i] = max(z[i], z[j] - g); d[i] = min(d[i], d[j] + g); c[i] = min(c[i], c[j] + g)
            for rig in e['rigid']:
                if len(rig) > 1:
                    zm, dm, cm = max(z[i] for i in rig), min(d[i] for i in rig), min(c[i] for i in rig)
                    for i in rig: z[i], d[i], c[i] = zm, dm, cm
            for end in (0, -1):
                if z[end] > H[k(p[end])] + 1e-3: H[k(p[end])] = z[end]; changed = True
                if d[end] < D[k(p[end])] - 1e-3: D[k(p[end])] = d[end]; changed = True
                if c[end] < C[k(p[end])] - 1e-3: C[k(p[end])] = c[end]; changed = True
        if not changed: break
    for e in edges:
        p = e['pts']; S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); Z = np.minimum(np.array(e['zn'], float) + np.array(e['dn'], float), np.array(e['cn'], float))    # a ceiling wins over a climb
        fine = np.linspace(0, S[-1], max(2, int(S[-1] / 2) + 1)); zs = np.interp(fine, S, Z)
        if np.abs(Z).max() > 0.05:                            # round the changes of grade, holding the ends where they are
            n = max(1, int(EASE / 2)) | 1; zs = np.convolve(np.pad(zs, n // 2, 'edge'), np.ones(n) / n, 'valid'); t = fine / S[-1]
            zs = zs + (Z[0] - zs[0]) * (1 - t) + (Z[-1] - zs[-1]) * t
        e['prof'] = (LineString(p), fine, zs, S, list(e['lv']))
        def zf(q, e=e):
            line, fine, zs, _, _ = e['prof']; L = line.length; u0, u1 = max(e['used'][0], e['flat'][0]), max(e['used'][1], e['flat'][1])
            if u0 + u1 > 0.8 * L: k = 0.8 * L / (u0 + u1); u0, u1 = max(e['used'][0], u0 * k), max(e['used'][1], u1 * k)      # (two level stretches on a short street share it)
            u0, u1 = min(u0, 0.95 * L), min(u1, 0.95 * L - min(u0, 0.95 * L)); s = min(max(line.project(shapely.Point(q)), u0), L - u1)
            return float(np.interp((s - u0) / max(L - u0 - u1, 1e-6) * L, fine, zs))      # level across each junction, then the profile
        def on_deck(q, e=e):
            line, _, _, S, lv = e['prof']; return lv[int(np.clip(np.searchsorted(S, line.project(shapely.Point(q))) - 1, 0, len(lv) - 1))] > 0
        e['zf'], e['on_deck'] = zf, on_deck
    return lambda p: min(H[k(p)] + D[k(p)], C[k(p)])

def sides(e, edges):
    """An edge's footpath widths, (left, right). A lane or motorway has only a narrow one; a carriageway has none on its median
    side: the side where, within MEDIAN metres to the right of its traffic, the opposing carriageway runs. That carriageway is
    remembered (e['opp'], and e['mside']: 0 left, 1 right), for the median between the two."""
    F = LANE_FOOT if e['cls'] in (0, 6) else FOOT; e['opp'] = None
    if not e['oneway']: return (F, F)
    line = LineString(e['pts']); found = []
    for f in (0.25, 0.5, 0.75):
        p = np.array(line.interpolate(f, normalized=True).coords[0]); q = np.array(line.interpolate(min(f + 0.02, 1), normalized=True).coords[0])
        t = unit(q - p) * e['flow']; ray = LineString([p, p - rot(t) * MEDIAN]); near = (MEDIAN, None)       # to the right of travel
        for o in edges:                                      # the nearest carriageway that way, if it runs the other way
            if o is e: continue
            x = ray.intersection(LineString(o['pts']))
            for g in getattr(x, 'geoms', [x]):
                if g.geom_type == 'Point' and np.linalg.norm(np.array(g.coords[0]) - p) < near[0]: near = (np.linalg.norm(np.array(g.coords[0]) - p), o, np.array(g.coords[0]))
        if near[1] is None or not near[1]['oneway']: continue
        o, xp = near[1], near[2]; ol = LineString(o['pts']); so = ol.project(shapely.Point(xp))
        ot = unit(np.array(ol.interpolate(min(so + 1, ol.length)).coords[0]) - np.array(ol.interpolate(max(so - 1, 0)).coords[0])) * o['flow']
        if float(np.dot(t, ot)) < -0.7: found.append(o)
    if len(found) < 2: return (F, F)                         # (the opposing carriageway may be several edges end to end)
    e['opp'], e['mside'] = edges, (1 if e['flow'] == 1 else 0)
    return (F, 0.0) if e['flow'] == 1 else (0.0, F)

def half_median(k, o, e):
    """From a point k on a carriageway's median kerb, looking along o: half the way to the kerb of the nearest road that way,
    and that road; (0, None) if there is none within MEDIAN metres or it is not a one-way carriageway."""
    ray = LineString([k, k + o * MEDIAN]); near = (MEDIAN, None)
    for other in e['opp']:
        if other is e: continue
        x = ray.intersection(LineString(other['pts']))
        for g in getattr(x, 'geoms', [x]):
            if g.geom_type == 'Point' and np.linalg.norm(np.array(g.coords[0]) - k) < near[0]: near = (np.linalg.norm(np.array(g.coords[0]) - k), other)
    if near[1] is None or not near[1]['oneway']: return 0.0, None
    return max(0.0, (near[0] - max(near[1]['w']) / 2) / 2), near[1]

def crossings(L, cx, cy, half, edges, junctions, out):
    """Mapped crossings along the edges: a zebra's bars, or a signalled crossing's two lines with a stop line each side."""
    lines = [(e, LineString(e['pts'])) for e in edges]
    for x, y, kind, tags in L['sign']:
        if kind != 'crossing' or abs(x - cx) > half or abs(y - cy) > half: continue
        zebra = 'zebra' in tags.get('crossing:markings', '') or tags.get('crossing') == 'zebra' or (tags.get('crossing') in ('marked', 'uncontrolled') and tags.get('crossing:markings') == 'yes')
        signal = tags.get('crossing') == 'traffic_signals'
        p = shapely.Point(x - cx, y - cy)
        if not (zebra or signal) or (signal and any(sg and np.linalg.norm(np.array(p.coords[0]) - n) < SIGNAL_NEAR for n, sg in junctions)): continue
        e, line = min(lines, key=lambda el: el[1].distance(p))
        if line.distance(p) > 1.0: continue
        half_l = ZEBRA_L / 2 if zebra else CROSS / 2 + MID_SETBACK + HOLD_W
        s = min(max(line.project(p), e['used'][0] + half_l + 0.3), line.length - e['used'][1] - half_l - 0.3)
        if s < 0 or s > line.length: continue
        c = np.array(line.interpolate(s).coords[0]); q = np.array(line.interpolate(min(s + 0.5, line.length)).coords[0]) if s + 0.5 <= line.length else c + (c - np.array(line.interpolate(s - 0.5).coords[0]))
        d = unit(q - c); k = min(range(len(e['w'])), key=lambda i: LineString(e['pts'][i:i + 2]).distance(shapely.Point(c))); h = e['w'][k] / 2
        arm = {'o': c, 'd': d, 'h': h}; out.zf = e['zf']; e['gaps'].append((c, d, half_l + 0.5))     # lane lines stop for it
        if zebra:
            y = -h + ZEBRA_BAR
            while y + ZEBRA_BAR <= h - ZEBRA_BAR / 2:
                bar(out, arm, 0, y, y + ZEBRA_BAR, ZEBRA_L); y += 2 * ZEBRA_BAR
            out.n['zebras'] += 1
        else:
            bar(out, arm, -CROSS / 2, -h, h, CROSS_LINE); bar(out, arm, CROSS / 2, -h, h, CROSS_LINE)
            g = h; near, far = ((-g, g), None) if e['oneway'] else ((0.0, g), (-g, 0.0))    # traffic along the edge keeps left
            bar(out, arm, (-CROSS / 2 - MID_SETBACK) * (e['flow'] or 1), *near, HOLD_W)
            if far: bar(out, arm, CROSS / 2 + MID_SETBACK, *far, HOLD_W)
            out.n['signalled'] += 1

# ---- edge: straights, bends, tapers ---------------------------------------------------------------------------------
def needs(pts, ws, used):
    """How much of its two segments each node's corner takes up along the inside kerb, were it a sharp (mitred) corner:
    half the width times tan(half the turn). The ends take what their junctions used."""
    out = [used[0]] + [0.0] * (len(pts) - 2) + [used[1]]
    for i in range(1, len(pts) - 1):
        th = abs(turn(unit(pts[i] - pts[i - 1]), unit(pts[i + 1] - pts[i])))
        if th >= STRAIGHT: out[i] = max(ws[i - 1], ws[i]) / 2 * math.tan(min(th, 2.6) / 2)
    return out

def fit(e):
    """Drop a node only where the road cannot be built through it: where two neighbouring corners, or a corner and a junction,
    need more of the segment between them than it has, so the inside kerb would run backwards. The tighter of the two goes."""
    pts, ws, lv = [np.array(p) for p in e['pts']], list(e['w']), list(e['lv'])
    while len(pts) > 2:
        nd = needs(pts, ws, e['used']); worst, at = 0.05, None
        for j in range(len(pts) - 1):
            over = nd[j] + nd[j + 1] - np.linalg.norm(pts[j + 1] - pts[j])
            if over > worst: worst, at = over, (j + 1 if j == 0 else j if j + 1 == len(pts) - 1 else (j if nd[j] > nd[j + 1] else j + 1))
        if at is None: break
        if max(ws[at - 1], ws[at]) > NARROW + 0.01:          # first try the street narrower there: its width is usually a guess
            ws[at - 1], ws[at] = min(ws[at - 1], NARROW), min(ws[at], NARROW); e['narrowed'] = True; continue
        e['dropped'].append(('no room for the corner', pts[at])); del pts[at]; del ws[at]; del lv[at]
    e['pts'], e['w'], e['lv'] = tidy(np.array(pts), ws, lv)

def sections(e, n):
    """The cross-sections along an edge, as (left, right, left normal), from its start to its end. The half-width at each is
    read off one smooth profile along the edge: each segment's width, averaged over TAPER metres, so a change of width is
    spread over that length wherever it falls and never squeezed into the room beside one node."""
    pts, ws = e['pts'], np.array(e['w'], float)
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); L = S[-1]
    fine = np.linspace(0, L, max(2, int(L) + 1)); wf = ws[np.clip(np.searchsorted(S, fine, 'right') - 1, 0, len(ws) - 1)]
    w0, w1 = e['wend']                                       # the widths its junctions gave its two ends
    if len({w0, w1, *ws}) > 1:
        z = min(TAPER / 2, L / 4); wf = np.where(fine <= z, w0, np.where(fine >= L - z, w1, wf))
        k = max(1, int(z)) | 1                               # averaged twice: the width eases in and out of each change, with no corner in the kerb
        for _ in (0, 1): wf = np.convolve(np.pad(wf, k // 2, 'edge'), np.ones(k) / k, 'valid')[:len(fine)]
    half = lambda s: float(np.interp(s, fine, wf)) / 2
    if e.get('rail'):                                        # a carriageway rebuilt from its kerb lines reads its width off them
        line0, S0, W0 = e['rail']; cur = LineString(pts); held = min(TAPER / 2, L / 4)
        def half(s):
            w = float(np.interp(line0.project(cur.interpolate(s)), S0, W0))
            k0, k1 = min(1.0, s / held), min(1.0, (L - s) / held)       # easing to the widths its junctions gave its ends
            return (w0 + (w - w0) * k0 if k0 < 1 else w1 + (w - w1) * k1 if k1 < 1 else w) / 2
    xs = [(*e['start'], rot(unit(pts[1] - pts[0])))]
    def straight(A, sa, B):                                  # stations along a straight wherever the width is changing
        d = np.linalg.norm(B - A); tapering = d > 1e-6 and (abs(half(sa) - half(sa + d)) >= 0.01 or abs(half(sa) - half(sa + d / 2)) >= 0.01)
        if d < 1e-6 or not (tapering or sloping): return
        u = (B - A) / d; step = TAPER_STEP if tapering else SLOPE_STEP
        for x in np.arange(step, d - step / 2, step):
            p = A + u * x; h = half(sa + x); xs.append((p + rot(u) * h, p - rot(u) * h, rot(u)))
        n['tapers'] += tapering
    sloping = np.abs(e['prof'][2]).max() > 0.05             # an edge that leaves the ground follows its height profile, not a chord of it
    A, sa = pts[0], 0.0; nd = needs(pts, ws, e['used'])
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]; u, v = unit(b - a), unit(c - b)
        la, lc = np.linalg.norm(b - a), np.linalg.norm(c - b); th = turn(u, v)
        if abs(th) < STRAIGHT: continue                      # only a change of width or level: no piece of its own
        la = min(la - nd[i - 1], la if i == 1 else la / 2); lc = min(lc - nd[i + 1], lc if i == len(pts) - 2 else lc / 2)    # what its neighbours leave
        t = max(0.0, min(CUT, la, lc)); R = t / math.tan(abs(th) / 2); h = half(S[i])
        if R < h * TIGHT:                                    # far too tight for an arc: a sharp corner at the node, both kerbs mitred
                                                             # (between that and R = h the outside kerb is still an arc; the inside one closes to a point)
            m = unit(rot(u) + rot(v)); k = min(1 / math.cos(th / 2), 2.5); straight(A, sa, b)
            xs.append((b + m * h * k, b - m * h * k, m * k)); n['mitres'] += 1     # the normal carries the mitre's stretch, so the footpath and lane lines mitre too; A, sa = b, S[i]; continue
        p0, p2 = b - u * t, b + v * t; straight(A, sa, p0)
        sg = 1 if th > 0 else -1; C = p0 + sg * rot(u) * R   # bend: centre C, radius R
        k = max(1, math.ceil(abs(th) / math.radians(BEND_STEP))); a0 = math.atan2(*(p0 - C)[::-1])
        for j in range(k + 1):
            f = j / k; ang = a0 + th * f; r = np.array([math.cos(ang), math.sin(ang)]); h = half(S[i] - t + 2 * t * f)
            inner, outer = C + r * max(R - h, 0), C + r * (R + h)
            xs.append((inner, outer, -r) if sg > 0 else (outer, inner, r))
        n['bends'] += 1; A, sa = p2, S[i] + t
    straight(A, sa, pts[-1])
    xs.append((*e['finish'], rot(unit(pts[-1] - pts[-2]))))
    # cross-sections must follow one another along the street: one that falls inside a junction's reach, or behind the one before
    # it, would fold the surface back on itself, so it is left out
    line = LineString(pts); at = [line.project(shapely.Point((l + r) / 2)) for l, r, _ in xs]; keep, last = [xs[0]], e['used'][0]
    for x, sx in zip(xs[1:-1], at[1:-1]):
        if last + 0.3 < sx < L - e['used'][1] - 0.3: keep.append(x); last = sx
        else: n['folds'] += 1
    return keep + [xs[-1]]

def edge(e, out):
    fit(e); xs = sections(e, out.n); FL, FR = e['foot']; F = max(FL, FR); out.zf = zf = e['zf']
    for (l0, r0, n0), (l1, r1, n1) in zip(xs[:-1], xs[1:]):
        out.deck = e['on_deck']((l0 + r0 + l1 + r1) / 4)
        out.quad('road', r0, r1, l1, l0); out.n['quads'] += 1
        out.quad('footpath', l0, l1, l1 + n1 * FL, l0 + n0 * FL); out.quad('footpath', r0 - n0 * FR, r1 - n1 * FR, r1, r0)
        out.wall(l0, l1); out.wall(r0, r1)
        z0, z1 = zf((l0 + r0) / 2), zf((l1 + r1) / 2)
        deck = out.deck
        level = max(abs(z0), abs(z1)) < 0.3; mid = None
        if e['opp'] is not None:                             # the median: each carriageway carries its half of it, out to the midline
            ms = e['mside']; k0, k1 = (r0, r1) if ms else (l0, l1); o0, o1 = (unit(-n0), unit(-n1)) if ms else (unit(n0), unit(n1))
            (g0, other), (g1, _) = half_median(k0, o0, e), half_median(k1, o1, e)
            if min(g0, g1) > 0.05 and (deck or not level or 2 * max(g0, g1) <= SLIVER):      # (a wide one on the ground is just ground)
                mid = (k0 + o0 * g0, k1 + o1 * g1)           # the midline sits halfway between the two carriageways' heights, so the
                za, zb = (z0 + other['zf'](mid[0])) / 2, (z1 + other['zf'](mid[1])) / 2      # two halves meet: one median, level or banked
                out.quadz('footpath' if deck or 2 * max(g0, g1) <= SLIVER else 'verge', (k0, k1, mid[1], mid[0]), (z0, z1, zb, za))
        out.n['decks'] += deck
        for side, ((a, b), f) in enumerate(zip(((l0 + n0 * FL, l1 + n1 * FL), (r0 - n0 * FR, r1 - n1 * FR)), (FL, FR))):
            if max(z0, z1) < 0 and not deck and not (mid is not None and side == e['mside']):      # a cutting's outer side: walled once all the roads are laid
                out.cuts.append((a, b, z0 + (KERB_H if f else 0), z1 + (KERB_H if f else 0), f))
    out.deck = False
    for (l, r, n), sign, dead in ((xs[0], -1, e['dead'][0]), (xs[-1], 1, e['dead'][1])):
        if dead:                                             # a real dead end is rounded: an arc about its last node. By default the arc's radius
            c = (l + r) / 2; hw = np.linalg.norm(l - r) / 2    # is the street's half-width, a plain round end; BULB_R makes it a turning bulb
            R = BULB_R if BULB_R > hw and e['cls'] == 5 and LineString(e['pts']).length > BULB_MIN else hw
            back = -np.array([n[1], -n[0]]) * sign; a0 = math.atan2(back[1], back[0]); m = math.pi / 2 if R <= hw * 1.01 else math.asin(hw / R)
            k = max(8, round(24 * (math.pi - m) / math.pi))
            ring = [c + R * np.array([math.cos(a0 + m + (2 * math.pi - 2 * m) * i / k), math.sin(a0 + m + (2 * math.pi - 2 * m) * i / k)]) for i in range(k + 1)]
            for p, q in zip(ring[:-1], ring[1:]):
                out.tri('road', c, p, q); out.wall(p, q); out.quad('footpath', p, q, c + (q - c) * (R + F) / R, c + (p - c) * (R + F) / R)
            out.n['bulbs'] += 1
    w = min(e['w']); n = round((w - 2 * GUTTER) / LANE); offs = []          # lane lines: where each runs, left of the centre
    if e['cls'] <= 5 and w >= 5.5:
        if e['oneway']: offs = [-w / 2 + GUTTER + k * LANE for k in range(1, n)]
        else: offs = [0.0] + [sg * k * LANE for k in range(1, n // 2) for sg in (-1, 1)] if n >= 4 else [0.0]
    for y in offs:
        line = LineString([(l + r) / 2 + nn * y for l, r, nn in xs]); s = e['skip'][0]
        while s + DASH <= line.length - e['skip'][1]:
            c = np.array(substring(line, s, s + DASH).coords)
            if any(abs(float(np.dot(c[0] - g, gd))) < r or abs(float(np.dot(c[-1] - g, gd))) < r for g, gd, r in e['gaps']): s += DASH + GAP; continue
            for p, q in zip(c[:-1], c[1:]):
                nn = rot(unit(q - p)) * LINE_W / 2; out.quad('paint', p - nn, q - nn, q + nn, p + nn)
            s += DASH + GAP

# ---- mesh -----------------------------------------------------------------------------------------------------------
def mesh(name, color, V, I):
    V = np.round(np.array(V, float).reshape(-1, 3), 3)
    if len(V):
        V, inv = np.unique(V, axis=0, return_inverse=True); I = inv.reshape(-1)[np.array(I, int)].tolist()   # weld shared points
    return {'name': name, 'color': color, 'v': V.reshape(-1).tolist(), 'i': I}

def flat(tris, z):
    V, I = [], []
    for t in tris:
        I += [len(V), len(V) + 1, len(V) + 2]; V += [(p[0], z + zp, -p[1]) for p, zp in zip(t[:3], t[3])]
    return V, I

def on_plane(t, p):
    """The height at p of the plane through a triangle (three corners and their heights)."""
    a, b, c = t[:3]; za, zb, zc = t[3]; den = cross2(b - a, c - a)
    if abs(den) < 1e-9: return float(np.mean(t[3]))
    u, v = cross2(p - a, c - a) / den, cross2(b - a, p - a) / den
    return float(za + u * (zb - za) + v * (zc - za))

def uncover(out):
    """Footpath never lies on road: where a footpath piece (a dead end's cap, a footway link) reaches over road surface at its
    own height, that part of it is cut away."""
    road = unary_union([Polygon(t[:3]) for t in out.t['road']]).buffer(0.02, join_style='mitre'); shapely.prepare(road); keep = []
    lows = [(Polygon(t[:3]), np.mean(t[3])) for t in out.t['road']]; tree = shapely.STRtree([p for p, _ in lows])
    for t in out.t['footpath']:
        tri = Polygon(t[:3]); z = float(np.mean(t[3]))
        if not road.intersects(tri) or road.intersection(tri).area < 0.05: keep.append(t); continue
        over = unary_union([lows[i][0] for i in tree.query(tri) if abs(lows[i][1] - z) < 0.5] or [Polygon()]).buffer(0.02, join_style='mitre')
        rest = tri.difference(over); out.n['uncovered'] += 1
        for poly in getattr(rest, 'geoms', [rest]):
            if poly.geom_type != 'Polygon' or poly.area < 0.02 or poly.buffer(-0.15).is_empty: continue      # (a sliver left by the cut is dropped)
            v = np.array(poly.exterior.coords)[:-1]; idx = earcut.triangulate_float64(v, np.array([len(v)])).reshape(-1, 3)
            keep += [(v[i[0]], v[i[1]], v[i[2]], tuple(on_plane(t, v[j]) for j in i), t[4]) for i in idx]      # each new corner on the old piece's own slope
    out.t['footpath'] = keep

def cuttings(out):
    """Wall the outer sides of the sunk roads, a few metres at a time. Where nothing is above, the wall rises to the ground and,
    if the cutting is deep, carries a parapet. Where a road or footpath lies above (a deck, or a junction built over the
    cutting), it stops at that road's underside and carries nothing: a barrier never runs across the road above."""
    up = [Polygon(t[:3]) for L in ('road', 'footpath') for t in out.t[L] if np.mean(t[3]) > -0.5]; tree = shapely.STRtree(up)
    above = lambda p: any(up[i].contains(shapely.Point(p)) for i in tree.query(shapely.Point(p)))
    for a, b, ta, tb, f in out.cuts:
        n = max(1, math.ceil(np.linalg.norm(b - a) / 3.0))
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; tp, tq = ta + (tb - ta) * k / n, ta + (tb - ta) * (k + 1) / n
            top = -DECK_T if above((p + q) / 2) else KERB_H
            if top > max(tp, tq): out.face((p, tp), (q, tq), (q, top), (p, top))
            if top == KERB_H and max(tp, tq) < -1.0: out.face((p, KERB_H), (q, KERB_H), (q, KERB_H + PARAPET), (p, KERB_H + PARAPET))

def structures(out):
    """What holds up everything that is off the ground, from its outline. All the raised road, footpath and median is taken
    together, and its outer edge walked a few metres at a time. Along that edge a deck gets a fascia DECK_T deep and a parapet;
    an embankment gets a wall down to the ground, and a parapet where it is over a metre up. An edge with more surface
    beyond it at the same height (a ramp reaching the ground, a deck meeting its approach) is no edge and gets nothing: so a
    barrier runs only along the outside of a structure, round junctions and merges too, and never across a road. Decks also get
    an underside."""
    surf = [(Polygon(t[:3]), t, L) for L in ('road', 'footpath') for t in out.t[L]]
    up = [x for x in surf if x[1][4] or np.mean(x[1][3]) > 0.3]
    if not up: return
    tree = shapely.STRtree([p for p, _, _ in surf]); utree = shapely.STRtree([p for p, _, _ in up])
    def beyond(p, z):                                        # is there surface at about this height at p?
        return any(abs(on_plane(surf[i][1], p) - z) < 0.6 and surf[i][0].contains(shapely.Point(p)) for i in tree.query(shapely.Point(p)))
    whole = unary_union([p for p, _, _ in up]).buffer(0.3, join_style='mitre').buffer(-0.3, join_style='mitre')      # (hairline gaps closed)
    for poly in getattr(whole, 'geoms', [whole]):
        if poly.geom_type != 'Polygon': continue
        for ring, turn_out in [(poly.exterior, -1)] + [(r, -1) for r in poly.interiors]:
            c = np.array(ring.coords); ccw = ring.is_ccw
            for a, b in zip(c[:-1], c[1:]):
                n = max(1, math.ceil(np.linalg.norm(b - a) / 3.0)); o = rot(unit(b - a)) * (-1 if ccw else 1)      # pointing off the structure
                for k in range(n):
                    p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; m = (p + q) / 2
                    _, t, L = up[int(utree.nearest(shapely.Point(m - o * 0.2)))]
                    zp, zq = on_plane(t, p), on_plane(t, q); zm = (zp + zq) / 2
                    if beyond(m + o * 0.5, zm): continue
                    top = KERB_H if L == 'footpath' else 0.0; foot = lambda z: z - DECK_T if t[4] else min(0.0, z)
                    out.face((p, zp + top), (q, zq + top), (q, foot(zq)), (p, foot(zp)))
                    if t[4] or zm > 1.0: out.face((p, zp + top), (q, zq + top), (q, zq + top + PARAPET), (p, zp + top + PARAPET))
    for p, t, L in up:                                       # undersides
        if t[4]: out.s3.append([(q[0], z - DECK_T, -q[1]) for q, z in zip((t[0], t[1], t[2], t[2]), (*t[3], t[3][2]))])

def stray_kerbs(out, world):
    """A kerb with road surface on both sides of it, at its own height, is not a kerb: it is a leftover of two pieces
    overlapping. Such kerbs are taken out, and where they were is reported, since each marks a place the pieces do not fit."""
    tris = [(Polygon(t[:3]), float(np.mean(t[3]))) for t in out.t['road']]; tree = shapely.STRtree([p for p, _ in tris])
    def road(p, z): return any(abs(tris[i][1] - z) < 0.5 and tris[i][0].contains(shapely.Point(p)) for i in tree.query(shapely.Point(p)))
    keep, gone = [], []
    for a, b, za, zb in out.kerb:
        m = (a + b) / 2; n = rot(unit(b - a)) * 0.4; z = (za + zb) / 2
        (gone if road(m + n, z) and road(m - n, z) else keep).append((a, b, za, zb))
    # and two kerbs never cross: where they do, at one height, each ends at the crossing, the short end past it cut off
    lines = [LineString([a, b]) for a, b, _, _ in keep]; ktree = shapely.STRtree(lines); cut = 0
    for i in range(len(keep)):
        for j in ktree.query(lines[i]):
            if j <= i: continue
            (a, b, za, zb), (c, d, zc, zd) = keep[i], keep[j]
            if abs((za + zb) / 2 - (zc + zd) / 2) > 0.5: continue
            x = LineString([a, b]).intersection(LineString([c, d]))
            if x.is_empty or x.geom_type != 'Point': continue
            p = np.array(x.coords[0])
            if min(np.linalg.norm(p - q) for q in (a, b)) < 0.1 or min(np.linalg.norm(p - q) for q in (c, d)) < 0.1: continue
            if min(np.linalg.norm(p - q) for q in (a, b, c, d)) > NOSE_CUT: continue
            zi, zj = za + (zb - za) * np.linalg.norm(p - a) / np.linalg.norm(b - a), zc + (zd - zc) * np.linalg.norm(p - c) / np.linalg.norm(d - c)
            keep[i] = (a, p, za, zi) if np.linalg.norm(p - a) > np.linalg.norm(p - b) else (p, b, zi, zb)
            keep[j] = (c, p, zc, zj) if np.linalg.norm(p - c) > np.linalg.norm(p - d) else (p, d, zj, zd); cut += 1
    # and a kerb never doubles back: where two pieces meet end to end and turn back on each other, the short one is a spur and goes
    ends = defaultdict(list)
    for i, (a, b, za, zb) in enumerate(keep):
        for p, q, z in ((a, b, za), (b, a, zb)): ends[(round(float(p[0]), 1), round(float(p[1]), 1), round(z))].append((i, q - p))
    spur = set()
    for v in ends.values():
        if len(v) == 2 and min(np.linalg.norm(v[0][1]), np.linalg.norm(v[1][1])) < NOSE_CUT / 2 and float(np.dot(unit(v[0][1]), unit(v[1][1]))) > 0.5:
            spur.add(min(v, key=lambda x: np.linalg.norm(x[1]))[0])
    keep = [k for i, k in enumerate(keep) if i not in spur]
    out.kerb = keep; out.n['stray'] = len(gone); out.n['crossed'] = cut + len(spur)
    spots = []
    for a, b, _, _ in gone:
        m = (a + b) / 2 + np.array(world)
        if all(np.linalg.norm(m - q) > 15 for q in spots): spots.append(m)
    if spots: print(f"   {len(gone)} stray kerb pieces removed, at {len(spots)} places: " + ', '.join(f'({q[0]:.0f}, {q[1]:.0f})' for q in spots[:8]))

def slivers(out):
    """Pave the leftover wedges: ground too narrow to be anything, between two footpaths or a footpath and a road."""
    out.zf = lambda p: 0.0
    paved = unary_union([Polygon(t[:3]) for L in ('road', 'footpath') for t in out.t[L] if max(abs(z) for z in t[3]) < 0.3]).buffer(0.02, join_style='mitre')
    gaps = paved.buffer(SLIVER / 2, join_style='mitre').buffer(-SLIVER / 2, join_style='bevel').difference(paved).buffer(0.03, join_style='mitre')
    for poly in getattr(gaps, 'geoms', [gaps]):
        if poly.geom_type != 'Polygon' or poly.area < 0.3: continue
        poly = poly.simplify(0.05); rings = [np.array(poly.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in poly.interiors]
        v = np.concatenate(rings); idx = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings])).reshape(-1, 3)
        for t in idx: out.tri('footpath', v[t[0]], v[t[1]], v[t[2]])
        out.n['slivers'] += 1

def ground(view, out):
    """Display only: whatever of the view is neither road nor footpath."""
    rest = view.difference(unary_union([Polygon(t[:3]) for L in ('road', 'footpath', 'verge') for t in out.t[L] if max(t[3]) < 0.3]).buffer(0.02))
    V, I = [], []
    for poly in getattr(rest, 'geoms', [rest]):
        if poly.geom_type != 'Polygon' or poly.area < 0.5: continue
        rings = [np.array(poly.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in poly.interiors]
        v = np.concatenate(rings); idx = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]))
        I += (idx + len(V)).tolist(); V += [(float(x), KERB_H - 0.005, float(-y)) for x, y in v]
    return V, I

# ---- one case -------------------------------------------------------------------------------------------------------
def build(L, title, cx, cy, half, only=None):
    clip = box(cx - half - 15, cy - half - 15, cx + half + 15, cy + half + 15)
    ways, osm = [], []
    for r in L['road']:
        if r[1] > 6 or r[4] or not r[0].intersects(clip) or (only and r[6] not in only): continue
        if r[1] == 6 and (r[9] in ('parking_aisle', 'driveway') or not (r[9] == 'alley' or r[6]) or r[16][1].get('access') == 'private'): continue   # lanes and alleys, not driveways or car parks
        g = r[0].intersection(clip)
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type != 'LineString' or part.length < 1: continue
            c = np.array(part.coords) - (cx, cy)
            ways.append((c, [width_of(r)] * (len(c) - 1), r[1], {'yes': 1, '-1': -1}.get(r[8], 0), [DECK * max(1, int(r[5]) if r[5].lstrip('-').isdigit() else 1) if r[3] else 0.0] * (len(c) - 1))); osm.append(np.round(c, 2).tolist())
    world = (cx, cy); clip = box(-half - 15, -half - 15, half + 15, half + 15); inside = clip.buffer(-0.5)
    edges, deg = network(ways, inside); calm(edges); rails(edges)
    for e in edges:                                          # a dead-end residential street is narrow: two lanes, no parking lane
        if e['cls'] == 5 and any(deg[key(q)] == 1 and inside.contains(shapely.Point(q)) for q in (e['pts'][0], e['pts'][-1])): e['w'] = [min(w, NARROW) for w in e['w']]
    out = Out(); at = defaultdict(list)
    group = {}                                               # junctions a short edge joins become one
    def find(k):
        while group.get(k, k) != k: k = group[k]
        return k
    for e in edges:
        a, b = key(e['pts'][0]), key(e['pts'][-1])
        e['gone'] = a != b and deg[a] >= 3 and deg[b] >= 3 and LineString(e['pts']).length < MERGE
        if e['gone']: group[find(a)] = find(b)
    edges = [e for e in edges if not e['gone']]
    for e in edges: e['used'] = [0.0, 0.0]; e['flat'] = [0.0, 0.0]; e['gaps'] = []; e['dropped'] = []
    decks(edges); merges(edges, deg, find); H = heights(edges, find)
    spans = []                                               # where the decks are, in plan: what passes under one is treated as under it
    for e in edges:
        i = 0
        while i < len(e['lv']):
            j = i
            while j < len(e['lv']) and e['lv'][j] > 0: j += 1
            if j > i: spans.append(LineString(e['pts'][i:j + 1]).buffer(max(e['w'][i:j]) / 2 + FOOT + 0.5, cap_style='flat'))
            i = max(j, i + 1)
    out.decks = unary_union(spans) if spans else Polygon(); shapely.prepare(out.decks)
    for e in edges:
        for end in (0, -1):                                  # leave each junction straight
            if deg[key(e['pts'][end])] < 3: continue
            p, w, lv = list(e['pts']), list(e['w']), list(e['lv'])
            while len(p) > 2 and np.linalg.norm(p[1 if end == 0 else -2] - p[end]) < CLEAR:
                if LineString([p[end], p[2 if end == 0 else -3]]).distance(shapely.Point(p[1 if end == 0 else -2])) > CLEAR_OFF: break    # a real bend: keep it
                e['dropped'].append(('near a junction', p[1 if end == 0 else -2])); del p[1 if end == 0 else -2]; del w[end]; del lv[end]
            e['pts'], e['w'], e['lv'] = np.array(p), w, lv
        p = e['pts']; e['wend'] = [e['w'][0], e['w'][-1]]; e['foot'] = sides(e, edges); e['dead'] = [False, False]; e['used'] = [0.0, 0.0]; e['skip'] = [2.0, 2.0]; one = len(p) == 2
        for end, (node, nxt, w) in enumerate(((p[0], p[1], e['w'][0]), (p[-1], p[-2], e['w'][-1]))):
            d = unit(nxt - node); h = w / 2
            if deg[key(node)] >= 3:
                at[find(key(node))].append({'o': node, 'd': d, 'footL': e['foot'][end], 'footR': e['foot'][1 - end], 'flow': e['flow'], 'h': h, 'room': np.linalg.norm(nxt - node) * (0.5 if one else 0.8), 'reach': LineString(p).length * (0.45 if deg[key(p[0])] >= 3 and deg[key(p[-1])] >= 3 else 0.9), 'edge': e, 'end': end, 'cls': e['cls'], 'oneway': e['oneway'], 'node': node})
            else:                                            # a dead end, or where the view cuts the street: a square end
                x = (node + rot(d) * h, node - rot(d) * h); e['start' if end == 0 else 'finish'] = x if end == 0 else x[::-1]
                e['dead'][end] = inside.contains(shapely.Point(node))
    cores, juncs = [], []
    xings = [(np.array([x - cx, y - cy]), t) for x, y, kind, t in L['sign'] if kind == 'crossing' and t.get('crossing') == 'traffic_signals' and abs(x - cx) < half + 40 and abs(y - cy) < half + 40]
    signs = [np.array([x - cx, y - cy]) for x, y, kind, _ in L['sign'] if kind in ('stop', 'give_way') and abs(x - cx) < half + 40 and abs(y - cy) < half + 40]
    signals = [np.array([x - cx, y - cy]) for x, y, kind, _ in L['sign'] if kind == 'traffic_signals' and abs(x - cx) < half + 40 and abs(y - cy) < half + 40]
    for arms in at.values():
        node = np.mean([a['o'] for a in arms], axis=0); arms.sort(key=lambda a: math.atan2(*(a['o'] + a['d'] * MERGE - node)[::-1]))
        merge = None                                         # a merge or fork: two arms side by side running into one wider arm
        if len(arms) == 3 and len({key(a['o']) for a in arms}) == 1:
            for i in range(3):
                b1, b2, t = arms[i], arms[(i + 1) % 3], arms[(i + 2) % 3]
                if abs(turn(b1['d'], b2['d'])) < ACUTE and float(np.dot(t['d'], unit(b1['d'] + b2['d']))) < -0.8 and t['h'] >= max(b1['h'], b2['h']) - 0.05: merge = (b1, b2, t)
        if merge:                                            # the two start with their outer kerbs on the wide arm's kerbs, as lanes of it:
            b1, b2, t = merge; u = -t['d']; left = rot(u)     # the outline stays the wide arm's width through the node, with no step
            for b in (b1, b2):
                side = 1 if cross2(u, b['d']) > cross2(u, (b2 if b is b1 else b1)['d']) else -1
                b['o'] = b['o'] + left * side * (t['h'] - b['h'])
        for k, a in enumerate(arms):                         # two arms in a straight line with no street between them on one side share a
            b = arms[(k + 1) % len(arms)]                    # kerb there, so they take one width at the junction: the wider, which the
            if merge: break
            if b is not a and a['cls'] == b['cls'] and float(np.dot(a['d'], b['d'])) < -math.cos(OPPOSITE): a['h'] = b['h'] = max(a['h'], b['h'])   # narrower tapers to
        for a in arms: a['edge']['wend'][a['end']] = 2 * a['h']
        node = np.mean([a['o'] for a in arms], axis=0); zj = max((H(a['node']) for a in arms), key=abs); out.zf = lambda p, zj=zj: zj
        out.deck = any(a['edge']['on_deck'](a['o'] + a['d'] * 0.5) for a in arms); out.gores = []; cores.append(junction(node, arms, out))
        for a in arms: a['edge']['used'][a['end']] = a['used']; a['edge']['start' if a['end'] == 0 else 'finish'] = (a['L'], a['R']) if a['end'] == 0 else (a['R'], a['L'])
        for K, a, b, g in out.gores:                         # (each wedge takes its heights from the two streets it lies between)
            Ga, Gb = K + a['d'] * g, K + b['d'] * g; out.quadz('footpath', (K, Ga, Gb, Gb), (zj, a['edge']['zf'](Ga), b['edge']['zf'](Gb), b['edge']['zf'](Gb)))
        out.deck = False
        sg = any(np.linalg.norm(q - a['o']) < SIGNAL_NEAR for q in signals for a in arms); hold(node, arms, out, sg, signs, xings); juncs.append((node, sg))
    crossings(L, cx, cy, half + 15, edges, juncs, out)
    for e in edges: edge(e, out)
    out.zf = lambda p: 0.0
    nodes = {key(p) for c, *_ in ways for p in c}            # footway links: a short path joining two streets, paved at footpath height
    for r in L['road']:
        if r[1] != 8 or r[12] == 'steps' or r[15].get('footway') in ('sidewalk', 'crossing') or r[0].length > LINK_MAX or not r[0].intersects(box(cx - half, cy - half, cx + half, cy + half)): continue
        c = shapely.get_coordinates(r[0]) - (cx, cy)
        if key(c[0]) not in nodes or key(c[-1]) not in nodes: continue
        for p, q in zip(c[:-1], c[1:]):
            n = rot(unit(q - p)) * LINK_W / 2; out.quad('footpath', p - n, q - n, q + n, p + n)
        out.n['links'] += 1; osm.append(np.round(c, 2).tolist())
    for e in edges:                                          # how far each street was moved off OpenStreetMap's line, and by which rule
        was, now = e['prof'][0], LineString(e['pts']); off = max((now.distance(shapely.Point(q)) for _, q in e['dropped']), default=0)
        if off > 1.5: print(f"   moved {off:.1f} m off OSM near {np.round(max((q for _, q in e['dropped']), key=lambda q: now.distance(shapely.Point(q))) + np.array([cx, cy]), 0)}: {len(e['dropped'])} nodes dropped ({', '.join(sorted({r for r, _ in e['dropped']}))}), width {max(e['w']):.1f} m")
    cuttings(out); stray_kerbs(out, (cx, cy)); uncover(out); structures(out); slivers(out)
    V, I = [], []
    for a, b, za, zb in out.kerb:
        n = len(V); V += [(a[0], za, -a[1]), (b[0], zb, -b[1]), (b[0], zb + KERB_H, -b[1]), (a[0], za + KERB_H, -a[1])]; I += [n, n + 1, n + 2, n, n + 2, n + 3]
    SV, SI = [], []
    for f in out.s3:
        n = len(SV); SV += f; SI += [n, n + 1, n + 2, n, n + 2, n + 3]
    ms = [mesh('road', '#3b3d42', *flat(out.t['road'], 0)),
          mesh('paint', '#e9e9e4', *flat(out.t['paint'], 0.01)),
          mesh('kerb', '#b9b7b0', V, I),
          mesh('structure', '#8d8b85', SV, SI),
          mesh('footpath', '#a9a8a3', *flat(out.t['footpath'], KERB_H)),
          mesh('verge', '#67875a', *flat(out.t['verge'], KERB_H)),
          mesh('ground', '#6f8f5a', *ground(clip, out))]
    n = out.n
    note = f"{len(ways)} OSM ways → {len(edges)} edges, {n['junctions']} junctions · {n['quads']} quads ({n['bends']} bends, {n['mitres']} mitred corners, {n['tapers']} tapers), {n['returns']} kerb returns, {n['links']} footway links, {n['slivers']} slivers paved, {n['uncovered']} footpath pieces trimmed off road, {n['signalled']} signalled, {n['zebras']} zebras, {n['decks']} deck quads · {len(out.t['road'])} road triangles"
    print(title, '|', note)
    return {'title': title, 'half': half, 'meshes': ms, 'kerbs': [np.round(np.concatenate(k[:2]), 2).tolist() for k in out.kerb], 'osm': osm, 'zone': [np.round(np.array(c + c[:1]), 2).tolist() for c in cores], 'note': note}

CASES = [('Straight · Hopetoun Street, Camperdown', -2942, -2645, 140, {'Hopetoun Street'}),
         ('Curve · Longworth Avenue, Point Piper', 4114, 346, 110, {'Longworth Avenue'}),
         ('Junction · Yeo Street and Wycombe Road, Neutral Bay', 1199, 4048, 60, None),
         ('Several junctions · Neutral Bay', 1100, 4060, 170, None),
         ('Close · Bydown Street at Cheal Lane, Neutral Bay', 1020, 4164, 40, None),
         ('Close · Yeo Street at Barry Street, Neutral Bay', 1090, 4066, 30, None),
         ('Dual carriageway · Military Road, Neutral Bay', 1130, 4180, 70, None),
         ('Bridge · Church Street over Burns Bay Road, Lane Cove', -5877, 3837, 130, None),
         ('Ramp · flyover at Burns Bay Road, Lane Cove', -5920, 3435, 160, None),
         ('Close · Barry Street at Olive Lane and May Lane, Neutral Bay', 1100, 4118, 30, None)]

if __name__ == '__main__':
    L = pickle.load(open(sys.argv[1], 'rb'))
    json.dump([build(L, *c) for c in CASES], open(sys.argv[2], 'w'))
