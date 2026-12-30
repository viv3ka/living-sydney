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
import sys, os, json, math, pickle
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
GRADE = 0.06        # the steepest a road may climb to reach a deck
GROUND_EASE = 30.0  # m, length over which the ground under a road is averaged
STEEP = 0.12        # the steepest a street climbs; steeper ground is cut or filled
LEVELS = 3.0        # m, streets farther apart in height than this at one place are on different levels there
GRID = 2.5          # m, the spacing of the ground's grid
BANK_SLOPE = 2.0    # a bank runs this many metres out for each metre up or down
BANK_MIN = 3.0      # m, the narrowest a bank is
BANK_SPAN = 30.0    # m, two roads' edges closer than this have one straight bank between them
BANK_REACH = 20.0   # m, how far from a road its banks are looked for
UNDER = 0.06        # m, the ground sits this far under a road's surface at its edge,
DEEP = 0.4          # m, and this much further under it away from the edge
DECK_T = 1.0        # m, a deck's thickness
PARAPET = 1.0       # m, the wall along a deck's or an embankment's edge
MEDIAN = 40.0       # m, how far across a median the opposing carriageway is looked for
MERGE = 14.0        # m, junctions joined by an edge shorter than this are one junction (two carriageways' crossings of one street, a stagger)
ACUTE = math.radians(35)      # two arms closer in direction than this meet in a nose, not a corner
ISLAND_MAX = 600.0  # m2, a block enclosed by streets' centre lines that is smaller than this is an island
ISLAND_R = 1.0      # m, the radius of an island's corners (and half the width of the narrowest island)
NOSE_W = 1.0        # m, the width of a nose's blunt end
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
    def __init__(self): self.t = defaultdict(list); self.kerb = []; self.noses = []; self.s3 = []; self.cuts = []; self.gores = []; self.n = defaultdict(int); self.zf = lambda p: 0.0; self.deck = False
    def tri(self, layer, a, b, c):
        if abs(cross2(b - a, c - a)) > 1e-6: self.t[layer].append((a, b, c, (self.zf(a), self.zf(b), self.zf(c)), self.deck))
    def quad(self, layer, a, b, c, d): self.tri(layer, a, b, c); self.tri(layer, a, c, d)
    def quadz(self, layer, pts, zs):
        """A quad whose corners' heights are given, not looked up."""
        for i, j, k in ((0, 1, 2), (0, 2, 3)):
            if abs(cross2(pts[j] - pts[i], pts[k] - pts[i])) > 1e-6: self.t[layer].append((pts[i], pts[j], pts[k], (zs[i], zs[j], zs[k]), self.deck))
    def wall(self, a, b, nose=False):
        if np.linalg.norm(b - a) > 1e-4: (self.noses if nose else self.kerb).append((a, b, self.zf(a), self.zf(b)))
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
        if max(s, u) > NOSE_MAX or max(s - a['reach'], u - b['reach']) > 0 or min(s, u) < -MERGE:      # the kerb lines cross too far off, or past the end of a street: a blunt nose instead
            far = max(s, u) > NOSE_MAX                        # near-parallel arms (two carriageways side by side): the nose sits at the junction
            Ka, Kb = A + a['d'] * (0 if far else max(0, min(s, a['reach']))), B + b['d'] * (0 if far else max(0, min(u, b['reach'])))
            a['L'] = a['coreL'] = Ka; b['R'] = b['coreR'] = Kb; core += [Ka, Kb]; out.wall(Ka, Kb, True)
            out.quad('footpath', Ka, Ka + rot(a['d']) * fa, Kb - rot(b['d']) * fb, Kb); continue
        if phi < ACUTE:                                     # a nose (a merge, a fork): the two kerbs run on from their crossing until they are NOSE_W
            t = NOSE_W / (2 * math.sin(phi / 2))            # apart, and are joined there by a short end: no kerb ever tapers to nothing
            Ka, Kb = K + a['d'] * max(0.0, min(t, a['reach'] - s)), K + b['d'] * max(0.0, min(t, b['reach'] - u))
            a['L'] = a['coreL'] = Ka; b['R'] = b['coreR'] = Kb; core += [Ka, Kb]; out.wall(Ka, Kb, True)
            continue                                        # (beyond it the two streets' own footpaths fill the space between them: see once)
        Kf = meet(Af, a['d'], Bf, b['d'])[0]
        if np.linalg.norm(Kf - K) > 2 * FOOT: Kf = K + unit(Kf - K) * 2 * FOOT      # a very sharp corner's footpath stops short
        core.append(K); a['coreL'] = b['coreR'] = K; arc, r = [K], 0
        if phi < math.pi:                                   # a kerb return: centre C, radius r, tangent to both kerbs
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
    """Where each road passes under a deck (crossing it in plan without joining it): noted on the road, for its ceiling there."""
    for e in edges: e['caps'] = []
    for e in edges:
        i = 0
        while i < len(e['lv']):
            if e['lv'][i] <= 0: i += 1; continue
            j = i
            while j < len(e['lv']) and e['lv'][j] > 0: j += 1
            run = LineString(e['pts'][i:j + 1]); ends = (np.array(run.coords[0]), np.array(run.coords[-1]))
            for o in edges:
                if o is e: continue
                ol = LineString(o['pts']); x = run.intersection(ol)
                for g in getattr(x, 'geoms', [x]):
                    if g.geom_type != 'Point' or min(np.linalg.norm(np.array(g.coords[0]) - q) for q in ends) <= 1.0: continue
                    So = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o['pts'], axis=0), axis=1))])
                    seg = int(np.clip(np.searchsorted(So, ol.project(g)) - 1, 0, len(o['lv']) - 1))
                    if o['lv'][seg] < e['lv'][i]: o['caps'].append((np.array(g.coords[0]), e))
            i = j

def ease(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def heights(edges, gz, find):
    """Heights. On the ground, height is a function of place alone: one field, F(p), that every piece reads its corners from,
    whichever street it belongs to. So two pieces that overlap or touch (a junction and its arms, two streets merging, a
    footpath beside a slip road) are at one height there by construction, and nothing has to be held level or matched up.
      a street    has a profile: the ground under its line, averaged over GROUND_EASE metres, and nowhere steeper than STEEP:
                  where the ground is steeper the street is cut into it or banked up over it
      the field   at p is the streets' profiles there, each weighted by how deep p is inside that street's strip (its width
                  and footpaths): one street's own profile along it, a blend where two strips overlap. Streets more than
                  LEVELS apart in height there are on different levels (one passes under a bridge's end) and do not blend
      a deck      is not on the ground: it runs straight from the height of one end to the height of the other, level across.
                  An end on the ground is at the field's height there; an end at a junction that is itself on the deck is at
                  that junction's height (see below)
      under a deck a street's profile is no higher than DECK below it, falling to that no steeper than GRADE"""
    strips = []                                              # each stretch of street on the ground: (line, where it starts along its edge, edge, deck before?, deck after?, reach)
    for e in edges:
        p = np.array(e['pts']); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); L = S[-1]; line = LineString(p); lv = list(e['lv'])
        fine = np.linspace(0, L, max(2, int(L / 2) + 1)); zs = np.array([gz(np.array(line.interpolate(x).coords[0])) for x in fine])
        i = 0
        while i < len(lv):                                   # the ground under a deck (a cutting's floor, a river) is not the street's ground:
            j = i                                            # there the profile bridges from the ground at one end of the deck to the other
            while j < len(lv) and (lv[j] > 0) == (lv[i] > 0): j += 1
            if lv[i] > 0: m = (fine > S[i]) & (fine < S[j]); zs[m] = np.interp(fine[m], [S[i], S[j]], [np.interp(S[i], fine, zs), np.interp(S[j], fine, zs)])
            i = j
        n = max(1, int(GROUND_EASE / 2)) | 1; zs = np.convolve(np.pad(zs, n // 2, 'edge'), np.ones(n) / n, 'valid')[:len(fine)]
        d = STEEP * np.abs(fine[:, None] - fine[None, :]); zs = ((zs[None, :] + d).min(1) + (zs[None, :] - d).max(1)) / 2      # no steeper than STEEP: halfway between the gentlest lines under and over the ground
        e['prof'] = (line, fine, zs, S, lv, p); e['runs'] = []; i = 0
        while i < len(lv):
            j = i
            while j < len(lv) and (lv[j] > 0) == (lv[i] > 0): j += 1
            if lv[i] > 0: e['runs'].append((i, j))
            else: strips.append((LineString(p[i:j + 1]), S[i], e, i > 0, j < len(lv), max(e['w']) / 2 + FOOT + 1.0))
            i = j
    tree = shapely.STRtree([s[0] for s in strips])
    def F(q, z0=None):
        pt = shapely.Point(q); acc = tot = 0.0
        for k in tree.query(pt.buffer(60.0)):
            line, s0, e, d0, d1, R = strips[k]; s = line.project(pt); c = line.coords
            if d0 and s <= 0 and float(np.dot(q - np.array(c[0]), unit(np.array(c[0]) - np.array(c[1])))) > 0.05: continue      # a strip stops square where its deck begins
            if d1 and s >= line.length and float(np.dot(q - np.array(c[-1]), unit(np.array(c[-1]) - np.array(c[-2])))) > 0.05: continue
            d = line.distance(pt); w = max(0.0, 1 - d / R) ** 2 + 1e-4 / (1 + d) ** 4
            z = float(np.interp(s0 + s, e['prof'][1], e['prof'][2]))
            if z0 is not None: w *= min(max((LEVELS - abs(z - z0)) / (LEVELS / 2), 0.0), 1.0)      # streets on different levels are not blended
            acc += w * z; tot += w
        return acc / tot if tot > 0 else gz(q) if z0 is None else z0
    # Decks joined at junctions that are themselves on the deck make one structure. It meets the ground at its abutments: where
    # a deck ends part-way along a street, or at a junction with a street on the ground. Those heights are the field's. Every
    # other node of the structure (a junction on the deck, an end the view cuts off) takes the height that leaves the decks
    # through it as straight as can be: the mean of its neighbours', each weighted by one over its distance.
    Z, fixed, links = {}, set(), defaultdict(list)
    on_ground = {find(key(e['prof'][5][-1 if end else 0])) for e in edges for end in (0, 1) if e['prof'][4][-1 if end else 0] <= 0}
    for e in edges:
        line, fine, zs, S, lv, P = e['prof']; e['nodes'] = {}; e['zend'] = [None, None]
        for i, j in e['runs']:
            ks = []
            for at, first in ((i, True), (j, False)):
                k = find(key(P[at])) if at in (0, len(lv)) else ('abutment', id(e), at)
                if k not in Z: Z[k] = F(P[at], F(P[at]))      # (an abutment is at the height of the streets it meets, not of the ground under the deck nor of a street passing below)
                if at not in (0, len(lv)) or k in on_ground: fixed.add(k)
                ks.append(k)
            e['nodes'][(i, j)] = ks; L = max(S[j] - S[i], 1.0); links[ks[0]].append((ks[1], L)); links[ks[1]].append((ks[0], L))
    for _ in range(400):
        for k in links:
            if k not in fixed: Z[k] = sum(Z[m] / L for m, L in links[k]) / sum(1 / L for m, L in links[k])
    for e in edges:
        lv, P = e['prof'][4], e['prof'][5]
        for end, at in ((0, 0), (1, len(lv))):
            k = find(key(P[at if at == 0 else -1]))
            if k in Z and k not in fixed: e['zend'][end] = Z[k]
    for e in edges:
        def on_deck(q, e=e):
            line, _, _, S, lv, _ = e['prof']; return lv[int(np.clip(np.searchsorted(S, line.project(shapely.Point(q))) - 1, 0, len(lv) - 1))] > 0
        def zf(q, e=e):
            line, fine, zs, S, lv, P = e['prof']; s = line.project(shapely.Point(q)); k = int(np.clip(np.searchsorted(S, s) - 1, 0, len(lv) - 1))
            if lv[k] <= 0: return F(q, float(np.interp(s, fine, zs)))
            i, j = next(r for r in e['runs'] if r[0] <= k < r[1])      # on a deck: straight between its two ends' heights, and level across
            t = min(max((s - S[i]) / max(S[j] - S[i], 1e-6), 0.0), 1.0); za, zb = (Z[k] for k in e['nodes'][(i, j)])
            return (1 - t) * za + t * zb
        e['zf'], e['on_deck'] = zf, on_deck
    capped = []
    for e in edges:                                          # ceilings under decks
        line, fine, zs = e['prof'][:3]; z = zs.copy()
        for q, d in e['caps']: z = np.minimum(z, d['zf'](q) - DECK + GRADE * np.abs(fine - line.project(shapely.Point(q))))
        capped.append(z)
    for e, z in zip(edges, capped): e['prof'][2][:] = z
    return F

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
    zp = e['prof'][2]; sloping = zp.max() - zp.min() > 0.3      # a street that is not level follows the field at stations along it
    A, sa = pts[0], 0.0; nd = needs(pts, ws, e['used'])
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]; u, v = unit(b - a), unit(c - b)
        la, lc = np.linalg.norm(b - a), np.linalg.norm(c - b); th = turn(u, v)
        if abs(th) < STRAIGHT:                               # only a change of width or level: no piece of its own, but a deck begins and ends on a cross-section
            if (e['lv'][i - 1] > 0) != (e['lv'][i] > 0): straight(A, sa, b); xs.append((b + rot(u) * half(S[i]), b - rot(u) * half(S[i]), rot(u))); A, sa = b, S[i]
            continue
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
        deck = out.deck
        mid = None
        if e['opp'] is not None:                             # the median: each carriageway carries its half of it, out to the midline
            ms = e['mside']; k0, k1 = (r0, r1) if ms else (l0, l1); o0, o1 = (unit(-n0), unit(-n1)) if ms else (unit(n0), unit(n1))
            (g0, other), (g1, _) = half_median(k0, o0, e), half_median(k1, o1, e)
            if min(g0, g1) > 0.05 and (deck or 2 * max(g0, g1) <= SLIVER):      # (a wide one on the ground is just ground)
                mid = (k0 + o0 * g0, k1 + o1 * g1)           # the midline sits halfway between the two carriageways' heights, so the
                za, zb = (zf(mid[0]) + other['zf'](mid[0])) / 2, (zf(mid[1]) + other['zf'](mid[1])) / 2      # two halves meet: one median, level or banked
                out.quadz('footpath', (k0, k1, mid[1], mid[0]), (zf(k0), zf(k1), zb, za))
        out.n['decks'] += deck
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

def once(out):
    """Footpath covers each place once. Where two pieces of it overlap at one height (the footpaths of two streets parting at a
    fork, a wedge and the footpath beside it, the two halves of a median), the piece laid first stays whole and the later one
    is cut back to its edge. So no footpath lies on another in layers."""
    tris = out.t['footpath']; polys = [Polygon(t[:3]) for t in tris]; tree = shapely.STRtree(polys); keep = []
    for i, (t, tri) in enumerate(zip(tris, polys)):
        z = float(np.mean(t[3])); under = [polys[j] for j in tree.query(tri) if j < i and abs(float(np.mean(tris[j][3])) - z) < 0.5 and polys[j].intersection(tri).area > 0.02]
        if not under: keep.append(t); continue
        rest = tri.difference(unary_union(under).buffer(0.01, join_style='mitre')); out.n['once'] += 1
        for poly in getattr(rest, 'geoms', [rest]):
            if poly.geom_type != 'Polygon' or poly.area < 0.02 or poly.buffer(-0.1).is_empty: continue
            v = np.array(poly.exterior.coords)[:-1]
            keep += [(v[k[0]], v[k[1]], v[k[2]], tuple(on_plane(t, v[j]) for j in k), t[4]) for k in earcut.triangulate_float64(v, np.array([len(v)])).reshape(-1, 3)]
    out.t['footpath'] = keep

def structures(out):
    """What holds up everything that is off the ground, from its outline. All the raised road, footpath and median is taken
    together, and its outer edge walked a few metres at a time. Along that edge a deck gets a fascia DECK_T deep and a parapet;
    an embankment gets a wall down to the ground, and a parapet where it is over a metre up. An edge with more surface
    beyond it at the same height (a ramp reaching the ground, a deck meeting its approach) is no edge and gets nothing: so a
    barrier runs only along the outside of a structure, round junctions and merges too, and never across a road. Decks also get
    an underside."""
    surf = [(Polygon(t[:3]), t, L) for L in ('road', 'footpath') for t in out.t[L]]
    up = [x for x in surf if x[1][4]]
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
    out.kerb = keep + out.noses; out.n['stray'] = len(gone); out.n['crossed'] = cut + len(spur)
    spots = []
    for a, b, _, _ in gone:
        m = (a + b) / 2 + np.array(world)
        if all(np.linalg.norm(m - q) > 15 for q in spots): spots.append(m)
    if spots: print(f"   {len(gone)} stray kerb pieces removed, at {len(spots)} places: " + ', '.join(f'({q[0]:.0f}, {q[1]:.0f})' for q in spots[:8]))

def slivers(out):
    """Pave the leftover wedges: ground too narrow to be anything, between two footpaths or a footpath and a road."""
    flat_ = [t for L in ('road', 'footpath') for t in out.t[L] if not t[4]]
    if not flat_: return
    ftree = shapely.STRtree([Polygon(t[:3]) for t in flat_]); out.zf = lambda p: on_plane(flat_[int(ftree.nearest(shapely.Point(p)))], p)
    paved = unary_union([Polygon(t[:3]) for t in flat_]).buffer(0.02, join_style='mitre')
    gaps = paved.buffer(SLIVER / 2, join_style='mitre').buffer(-SLIVER / 2, join_style='bevel').difference(paved).buffer(0.03, join_style='mitre')
    for poly in getattr(gaps, 'geoms', [gaps]):
        if poly.geom_type != 'Polygon' or poly.area < 0.3: continue
        poly = poly.simplify(0.05); rings = [np.array(poly.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in poly.interiors]
        v = np.concatenate(rings); idx = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings])).reshape(-1, 3)
        zv = [out.zf(q) for q in v]
        if max(zv) - min(zv) > 1.0: continue                  # (a gap between two levels is a bank, not a sliver)
        for t in idx: out.tri('footpath', v[t[0]], v[t[1]], v[t[2]])
        out.n['slivers'] += 1

def islands(edges, extra, out, F):
    """A small block that streets enclose (a traffic island, the triangle inside a slip lane) is one closed shape, not what is
    left over between its streets' footpaths. The block is the loop of centre lines round it; the island is that loop less the
    streets' own widths, its corners rounded to ISLAND_R. Whatever the streets and junctions put inside the loop (footpath,
    kerbs, noses) is taken out, what the streets leave uncovered of the loop is filled with road, and the island stands on it
    with one kerb all the way round.
    Returns the islands, to be laid once everything else is done."""
    from shapely.ops import polygonize
    made = []; out.zf = F; out.deck = False
    for face in polygonize([e['prof'][0] for e in edges] + extra):
        if face.area > ISLAND_MAX or any(e['runs'] for e in edges if e['prof'][0].intersection(face.exterior).length > 1): continue
        near = [e for e in edges if e['prof'][0].distance(face) < 30]
        strips = unary_union([LineString(e['pts'][i:i + 2]).buffer(e['w'][i] / 2) for e in near for i in range(len(e['w']))])
        isle = face.difference(strips).buffer(-ISLAND_R).buffer(ISLAND_R).simplify(0.05); inside = face.buffer(0.3); shapely.prepare(inside)
        gone = [t for t in out.t['footpath'] if inside.contains(shapely.Point((t[0] + t[1] + t[2]) / 3))]; ids = {id(t) for t in gone}
        out.t['footpath'] = [t for t in out.t['footpath'] if id(t) not in ids]; loop = unary_union([face] + [Polygon(t[:3]) for t in gone])      # (the loop, with all of every piece taken out of it)
        out.kerb = [k for k in out.kerb if not inside.contains(shapely.Point((k[0] + k[1]) / 2))]; out.noses = [k for k in out.noses if not inside.contains(shapely.Point((k[0] + k[1]) / 2))]
        road = [t for t in out.t['road'] if not t[4]]; rtree = shapely.STRtree([Polygon(t[:3]) for t in road])      # what the streets leave uncovered
        def beside(p): t = road[int(rtree.nearest(shapely.Point(p)))]; return min(max(on_plane(t, p), min(t[3])), max(t[3]))
        out.zf = beside                                      # of the loop is road too, in the planes of the pieces beside it
        gap = loop.difference(unary_union([Polygon(road[i][:3]) for i in rtree.query(loop)]).buffer(0.02, join_style='mitre')).buffer(0.03, join_style='mitre')
        for g in getattr(gap, 'geoms', [gap]):
            if g.geom_type != 'Polygon' or g.area < 0.05: continue
            g = g.simplify(0.02); rings = [np.array(g.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in g.interiors]
            v = np.concatenate(rings)
            for t in earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings])).reshape(-1, 3): out.tri('road', v[t[0]], v[t[1]], v[t[2]])
        out.zf = F
        made += [p for p in getattr(isle, 'geoms', [isle]) if p.geom_type == 'Polygon' and p.area > 1]
    return made

def lay_islands(made, out, F):
    """Each island stands on the road as built: every corner of it takes the height of the road surface under it."""
    road = [t for t in out.t['road'] if not t[4]]; polys = [Polygon(t[:3]) for t in road]; rtree = shapely.STRtree(polys)
    def on_road(p):
        z = [on_plane(road[i], p) for i in rtree.query(shapely.Point(p).buffer(0.05)) if polys[i].distance(shapely.Point(p)) < 0.05]
        return max(z) if z else F(p)
    F = on_road; out.zf = F; out.deck = False
    for p in made:
        v = np.array(p.exterior.coords)[:-1]
        for t in earcut.triangulate_float64(v, np.array([len(v)])).reshape(-1, 3): out.tri('footpath', v[t[0]], v[t[1]], v[t[2]])
        for a, b in zip(v, np.roll(v, -1, axis=0)): out.kerb.append((a, b, F(a), F(b)))
        out.n['islands'] += 1
    if not made: return
    under = unary_union(made).buffer(-0.1); shapely.prepare(under); keep = []      # and there is no road under an island: none to show through it
    for t in out.t['road']:
        tri = Polygon(t[:3])
        if t[4] or not under.intersects(tri): keep.append(t); continue
        rest = tri.difference(under)
        for poly in getattr(rest, 'geoms', [rest]):
            if poly.geom_type != 'Polygon' or poly.area < 0.01: continue
            v = np.array(poly.exterior.coords)[:-1]
            keep += [(v[i[0]], v[i[1]], v[i[2]], tuple(on_plane(t, v[j]) for j in i), t[4]) for i in earcut.triangulate_float64(v, np.array([len(v)])).reshape(-1, 3)]
    out.t['road'] = keep

def drape(out):
    """Paint lies on the road as built: each corner of a line takes the height of the road piece under it (of several, the one
    nearest the height it was drawn at), so no line is lost under a piece that does not follow the field exactly."""
    road = out.t['road']; polys = [Polygon(t[:3]) for t in road]; rtree = shapely.STRtree(polys); laid = []
    for t in out.t['paint']:
        zs = []
        for p, z in zip(t[:3], t[3]):
            c = [on_plane(road[i], p) for i in rtree.query(shapely.Point(p).buffer(0.05)) if polys[i].distance(shapely.Point(p)) < 0.05]
            zs.append(min(c, key=lambda x: abs(x - z)) if c else z)
        laid.append((*t[:3], tuple(zs), t[4]))
    out.t['paint'] = laid

def terrain(half, out, gz):
    """The ground, as a grid, shaped to the roads. Under every road and footpath that is not a deck it sits just below the
    surface. Beside them it is a bank, worked out at each grid point from its exact distance to the nearest road edge:
      between two roads at different heights, less than BANK_SPAN apart   one straight slope from the one's edge to the other's
      elsewhere   from the road's edge back to the ground's own height, at BANK_SLOPE (and never narrower than BANK_MIN)
    So cuttings and embankments are the ground's own slopes, with no walls. Under a deck the ground is left as it is, but held
    below the deck."""
    from scipy import ndimage
    n = int(2 * half / GRID) + 1; xs = np.linspace(-half, half, n); X, Y = np.meshgrid(xs, xs); Z = np.array([[gz((x, y)) for x in xs] for y in xs])
    burn = np.full((n, n), np.nan); kerbside = np.full((n, n), np.inf); roof = np.full((n, n), np.inf)      # roof: the underside of any deck above
    polys, planes = [], []                                   # every surface triangle on the ground, and its plane z = A x + B y + C at its top
    for L in ('road', 'footpath'):
        for t in out.t[L]:
            (a, b, c), zz = t[:3], t[3]; den = cross2(b - a, c - a)
            if abs(den) < 1e-9: continue
            if not t[4]:
                A = ((zz[1] - zz[0]) * (c[1] - a[1]) - (zz[2] - zz[0]) * (b[1] - a[1])) / den; B = ((zz[2] - zz[0]) * (b[0] - a[0]) - (zz[1] - zz[0]) * (c[0] - a[0])) / den
                k = KERB_H if L == 'footpath' else 0.0; polys.append(Polygon(t[:3])); planes.append((A, B, zz[0] - A * a[0] - B * a[1] + k, min(zz) + k, max(zz) + k))
            i0, i1 = max(0, int((min(a[0], b[0], c[0]) + half) / GRID)), min(n - 1, int((max(a[0], b[0], c[0]) + half) / GRID) + 1)
            j0, j1 = max(0, int((min(a[1], b[1], c[1]) + half) / GRID)), min(n - 1, int((max(a[1], b[1], c[1]) + half) / GRID) + 1)
            if i1 < i0 or j1 < j0: continue
            px, py = X[j0:j1 + 1, i0:i1 + 1], Y[j0:j1 + 1, i0:i1 + 1]
            u = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / den; v = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / den
            m = (u >= -0.02) & (v >= -0.02) & (u + v <= 1.02); z = zz[0] + u * (zz[1] - zz[0]) + v * (zz[2] - zz[0]) - UNDER
            if t[4]: sub = roof[j0:j1 + 1, i0:i1 + 1]; sub[m] = np.minimum(sub[m], z[m] - DECK_T - 0.3)
            else:
                sub = burn[j0:j1 + 1, i0:i1 + 1]; sub[m] = np.fmin(sub[m], z[m])
                if L == 'road': sub = kerbside[j0:j1 + 1, i0:i1 + 1]; sub[m] = np.minimum(sub[m], z[m])
    if polys:
        polys = np.array(polys, dtype=object); planes = np.array(planes); tree = shapely.STRtree(polys)
        near = ndimage.distance_transform_edt(np.isnan(burn), sampling=GRID) <= BANK_REACH + GRID
        for j, i in zip(*np.nonzero(near & np.isnan(burn))):
            x, y = X[j, i], Y[j, i]; p = shapely.Point(x, y); idx = tree.query(p.buffer(BANK_REACH))
            if not len(idx): continue
            d = shapely.distance(p, polys[idx]); zz = np.clip(planes[idx, 0] * x + planes[idx, 1] * y + planes[idx, 2], planes[idx, 3], planes[idx, 4])      # (a triangle's height is never read beyond its own corners')
            k = int(np.argmin(d)); dA, zA = float(d[k]), float(zz[k]); other = np.abs(zz - zA) > 0.75; d = np.maximum(d - GRID, 0); dA = float(d[k])      # (a bank starts a grid step out from the edge, so it never laps onto it)
            if other.any() and dA + float(np.min(d[other])) < BANK_SPAN:      # between two roads: one straight slope
                dB = float(np.min(d[other])); zB = float(zz[other][int(np.argmin(d[other]))]); Z[j, i] = (zA * dB + zB * dA) / max(dA + dB, 1e-6) - 0.02 if dA + dB > 1e-6 else min(zA, zB) - 0.02
            else:                                                             # back to the ground at a set slope
                w = max(BANK_MIN, abs(Z[j, i] - zA) * BANK_SLOPE); Z[j, i] = zA - 0.02 + (Z[j, i] - zA) * ease(dA / w)
        burn[ndimage.binary_erosion(np.isfinite(burn))] -= DEEP      # well under the surface away from its edges, so no fold in a large piece shows the ground through
        Z = np.where(np.isfinite(burn), burn, Z)
        Z = np.minimum(Z, ndimage.minimum_filter(kerbside, 3))      # and a grid step either side of a road's edge the ground is no higher than the road, so it never shows through the edge
    Z = np.minimum(Z, ndimage.minimum_filter(roof, 3))      # and never up through a deck
    V = [(float(X[j, i]), float(Z[j, i]), float(-Y[j, i])) for j in range(n) for i in range(n)]
    I = [k for j in range(n - 1) for i in range(n - 1) for k in (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, j * n + i, (j + 1) * n + i + 1, (j + 1) * n + i)]
    return V, I

# ---- one case -------------------------------------------------------------------------------------------------------
def build(L, title, cx, cy, half, only=None):
    base = DEM(cx, cy); gz = lambda p: DEM(p[0] + cx, p[1] + cy) - base      # the ground, in the case's own frame, from its centre's height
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
    short = [LineString(e['pts']) for e in edges if e['gone']]; edges = [e for e in edges if not e['gone']]
    for e in edges: e['used'] = [0.0, 0.0]; e['flat'] = [0.0, 0.0]; e['gaps'] = []; e['dropped'] = []
    decks(edges); F = heights(edges, gz, find)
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
        node = np.mean([a['o'] for a in arms], axis=0)
        c = np.mean([a['node'] for a in arms], axis=0); level = F(c, F(c))      # the junction's own level: the field at its node, without any street passing below
        def zj(p, arms=arms, level=level):                                # a junction is on the field, but the part of it that lies on an arm's deck is on that deck
            for a in arms:
                if a['edge']['on_deck'](p) and a['edge']['prof'][0].distance(shapely.Point(p)) < a['h'] + FOOT + 1: return a['edge']['zf'](p)
            up = [a['edge']['zend'][a['end']] for a in arms]
            if all(z is not None for z in up): return float(np.mean(up))      # a junction on a deck is level, at its node's height
            return F(p, level)
        out.zf = zj
        out.deck = all(a['edge']['on_deck'](a['o'] + a['d'] * 0.5) for a in arms);      # a junction is deck only where every arm is
        out.gores = []; cores.append(junction(node, arms, out))
        for a in arms: a['edge']['used'][a['end']] = a['used']; a['edge']['start' if a['end'] == 0 else 'finish'] = (a['L'], a['R']) if a['end'] == 0 else (a['R'], a['L'])
        out.deck = False
        sg = any(np.linalg.norm(q - a['o']) < SIGNAL_NEAR for q in signals for a in arms); hold(node, arms, out, sg, signs, xings); juncs.append((node, sg))
    crossings(L, cx, cy, half + 15, edges, juncs, out)
    for e in edges: edge(e, out)
    isles = islands(edges, short, out, F)
    out.zf = F
    nodes = {key(p) for c, *_ in ways for p in c}            # footway links: a short path joining two streets, paved at footpath height
    for r in L['road']:
        if r[1] != 8 or r[12] == 'steps' or r[15].get('footway') in ('sidewalk', 'crossing') or r[0].length > LINK_MAX or not r[0].intersects(box(cx - half, cy - half, cx + half, cy + half)): continue
        c = shapely.get_coordinates(r[0]) - (cx, cy)
        if key(c[0]) not in nodes or key(c[-1]) not in nodes: continue
        for p, q in zip(c[:-1], c[1:]):
            n = rot(unit(q - p)) * LINK_W / 2; out.quad('footpath', p - n, q - n, q + n, p + n)
        out.n['links'] += 1; osm.append(np.round(c, 2).tolist())
    for e in edges:                                          # how far each street was moved off OpenStreetMap's line, and by which rule
        now = LineString(e['pts']); off = max((now.distance(shapely.Point(q)) for _, q in e['dropped']), default=0)
        if off > 1.5: print(f"   moved {off:.1f} m off OSM near {np.round(max((q for _, q in e['dropped']), key=lambda q: now.distance(shapely.Point(q))) + np.array([cx, cy]), 0)}: {len(e['dropped'])} nodes dropped ({', '.join(sorted({r for r, _ in e['dropped']}))}), width {max(e['w']):.1f} m")
    stray_kerbs(out, (cx, cy)); uncover(out); slivers(out); once(out); structures(out); lay_islands(isles, out, F); drape(out)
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
          mesh('ground', '#6f8f5a', *terrain(half + 15, out, gz))]
    n = out.n
    note = f"{len(ways)} OSM ways → {len(edges)} edges, {n['junctions']} junctions · {n['quads']} quads ({n['bends']} bends, {n['mitres']} mitred corners, {n['tapers']} tapers), {n['returns']} kerb returns, {n['links']} footway links, {n['slivers']} slivers paved, {n['islands']} islands, {n['uncovered']} footpath pieces trimmed off road, {n['signalled']} signalled, {n['zebras']} zebras, {n['decks']} deck quads · {len(out.t['road'])} road triangles"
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

def load_dem(path):
    """The bake's filled 10 m ground model for Sydney (tools/bake/rasters.py, fill_dtm.py), sampled bilinearly in the bake's metres.
    Its grid starts at x = -87000 on the west and n = 30000 on the north (geo.py's GX0 and the top of its last tile)."""
    d = np.load(path, mmap_mode='r')
    def at(x, n):
        fx, fy = (x + 87000) / 10 - 0.5, (30000 - n) / 10 - 0.5; i, j = int(math.floor(fx)), int(math.floor(fy)); u, v = fx - i, fy - j
        i, j = min(max(i, 0), d.shape[1] - 2), min(max(j, 0), d.shape[0] - 2)
        return float(d[j, i] * (1 - u) * (1 - v) + d[j, i + 1] * u * (1 - v) + d[j + 1, i] * (1 - u) * v + d[j + 1, i + 1] * u * v)
    return at

if __name__ == '__main__':
    L = pickle.load(open(sys.argv[1], 'rb')); DEM = load_dem(os.path.join(os.path.dirname(os.path.dirname(sys.argv[1])), 'ras', 'dtm10f.npy'))
    json.dump([build(L, *c) for c in CASES], open(sys.argv[2], 'w'))
