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
KERB_R = 5.0        # m, kerb return radius
RETURN_STEP = 15.0  # degrees per facet of a kerb return
KERB_H = 0.15       # m, kerb height
FOOT = 3.0          # m, footpath and verge
LANE_FOOT = 0.5     # m, the strip beside a lane or alley, which has no footpath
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
NARROW = 2 * LANE + 2 * GUTTER   # m, the least a street is narrowed to so that a tight corner fits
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
MERGE = 25.0        # m, junctions joined by an edge shorter than this are one junction
NOSE_MAX = 40.0     # m, kerb lines that cross farther than this from the junction do not make a corner there
OPPOSITE = math.radians(25)   # two arms this close to a straight line share a kerb line: no corner between them

# ---- per-feature numbers --------------------------------------------------------------------------------------------
class Numbers:
    """The numbers one junction, street or corner is built with, and where each came from. The rules give a value and say
    why ('rule:KERB_R', 'osm:width', ...); an override keyed '<feature>.<name>' replaces it. Every number asked for is
    recorded in .used (with, under an override, what the rules gave: 'was', 'was_from'), and .built records what the
    geometry actually used where a rule clamped it, and which limit did."""
    def __init__(self, over=None): self.over = dict(over or {}); self.used = {}; self.built = {}; self.features = {}
    def num(self, fid, name, value, src):
        k = f'{fid}.{name}'
        self.used[k] = {'v': self.over[k], 'from': 'override', 'was': value, 'was_from': src} if k in self.over else {'v': value, 'from': src}
        return self.used[k]['v']
    def got(self, fid, name, value, why):
        k = f'{fid}.{name}'
        if k in self.used and abs(float(self.used[k]['v']) - value) > 0.01: self.built[k] = {'v': round(value, 3), 'why': why}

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
    def __init__(self): self.t = defaultdict(list); self.kerb = []; self.s3 = []; self.n = defaultdict(int); self.zf = lambda p: 0.0
    def tri(self, layer, a, b, c):
        if abs(cross2(b - a, c - a)) > 1e-6: self.t[layer].append((a, b, c, (self.zf(a), self.zf(b), self.zf(c))))
    def quad(self, layer, a, b, c, d): self.tri(layer, a, b, c); self.tri(layer, a, c, d)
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
    if r[1] in PARKED: return (LANE + PARK if r[8] == 'yes' else 2 * LANE + 2 * PARK) + 2 * GUTTER
    return LANES[r[1]] * LANE + 2 * GUTTER

def width_src(r):
    """Which of width_of's rules gave a way its width, and its lanes: (width source, lanes, lanes source)."""
    try: float(r[15].get('width', '').split()[0]); w = 'osm:width'
    except Exception: w = None
    try: n = int(r[7]); return (w or 'osm:lanes', n, 'osm:lanes')
    except Exception: pass
    if r[1] in PARKED: return (w or 'rule:LANE+PARK', 1 if r[8] == 'yes' else 2, 'rule:class')
    return (w or 'rule:LANES', LANES[r[1]], 'rule:LANES')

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
def junction(node, arms, out, nums=None, jid='j'):
    """arms: [{'d' outward unit, 'hl' 'hr' its kerbs left and right of its line, 'room' metres it may use}]. Sets each arm's
    'L' and 'R': where its edge begins."""
    nums = nums or Numbers()
    arms.sort(key=lambda a: math.atan2(*(a['o'] + a['d'] * MERGE - node)[::-1]))
    core = []
    for k, a in enumerate(arms):
        b = arms[(k + 1) % len(arms)]                       # the corner between a's left kerb and b's right kerb
        phi = turn(a['d'], b['d']) % (2 * math.pi) or 2 * math.pi
        A, B = a['o'] + rot(a['d']) * a['hl'], b['o'] - rot(b['d']) * b['hr']
        cid = f"{a['id']}|{b['id'].split('/')[-1]}"
        fa, fb = a['footL'], b['footR']; Af, Bf = A + rot(a['d']) * fa, B - rot(b['d']) * fb
        if abs(phi - math.pi) < OPPOSITE:                   # one kerb line runs straight across: no corner
            a['L'] = a['coreL'] = A; b['R'] = b['coreR'] = B; core += [A, B] if np.linalg.norm(A - B) > 0.05 else [A]
            out.quad('footpath', A, Af, Bf, B); out.wall(A, B); continue
        K, s, u = meet(A, a['d'], B, b['d'])                # the core's corner: where the two kerb lines cross
        if max(s, u) > NOSE_MAX or max(s - a['reach'], u - b['reach']) > 0 or min(s, u) < -MERGE:      # the kerb lines cross too far off, or past the end of a street: a blunt nose instead
            far = max(s, u) > NOSE_MAX                        # near-parallel arms (two carriageways side by side): the nose sits at the junction
            Ka, Kb = A + a['d'] * (0 if far else max(0, min(s, a['reach']))), B + b['d'] * (0 if far else max(0, min(u, b['reach'])))
            a['L'] = a['coreL'] = Ka; b['R'] = b['coreR'] = Kb; core += [Ka, Kb]; out.wall(Ka, Kb)
            out.quad('footpath', Ka, Ka + rot(a['d']) * fa, Kb - rot(b['d']) * fb, Kb); continue
        Kf = meet(Af, a['d'], Bf, b['d'])[0]
        if np.linalg.norm(Kf - K) > 2 * FOOT: Kf = K + unit(Kf - K) * 2 * FOOT      # a very sharp corner's footpath stops short
        core.append(K); a['coreL'] = b['coreR'] = K; arc, r = [K], 0
        if phi < math.pi:                                   # a kerb return: centre C, radius r, tangent to both kerbs
            R0 = nums.num(cid, 'radius', KERB_R, 'rule:KERB_R')
            lim = {'radius': R0 / math.tan(phi / 2), f"room on {a['id']}": a['room'] - s, f"room on {b['id']}": b['room'] - u, f"reach of {a['id']}": a['reach'] - s, f"reach of {b['id']}": b['reach'] - u}
            tl = max(0.0, min(lim.values())); r = tl * math.tan(phi / 2); nums.got(cid, 'radius', r, min(lim, key=lim.get))
            nums.features[cid] = {'kind': 'corner', 'arms': [a['id'], b['id']], 'K': K.round(3).tolist(), 'bis': unit(a['d'] + b['d']).round(5).tolist(), 'phi': phi, 'r': r}
            if tl > 0.3:
                C = K + unit(a['d'] + b['d']) * (r / math.sin(phi / 2)); Ta, Tb = K + a['d'] * tl, K + b['d'] * tl
                n = max(2, math.ceil((math.pi - phi) / math.radians(RETURN_STEP)))
                a0 = math.atan2(*(Ta - C)[::-1]); sweep = -(math.pi - phi)
                arc = [Ta] + [C + r * np.array([math.cos(a0 + sweep * i / n), math.sin(a0 + sweep * i / n)]) for i in range(1, n)] + [Tb]
                for p, q in zip(arc[:-1], arc[1:]): out.tri('road', K, p, q); out.wall(p, q)
                out.n['returns'] += 1
        a['L'], b['R'] = arc[0], arc[-1]
        if len(arc) > 1 and r >= max(fa, fb):               # footpath round the return: the same arc, a footpath's width smaller
            inner = [C + (p - C) * ((r - (fa + (fb - fa) * i / (len(arc) - 1))) / r) for i, p in enumerate(arc)]
            for p, q, pi, qi in zip(arc[:-1], arc[1:], inner[:-1], inner[1:]): out.quad('footpath', p, q, qi, pi)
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

def bar(out, a, s, y0, y1, w):
    """A painted line across an arm, s metres out from its node, from y0 to y1 metres left of its centre line."""
    c = a['o'] + a['d'] * s; n = rot(a['d']); t = a['d'] * w / 2
    out.quad('paint', c + n * y0 - t, c + n * y1 - t, c + n * y1 + t, c + n * y0 + t)

def approach(a):
    """How much of an arm's width drives toward the junction: (from, to) left of its centre line, or None if none does."""
    hl, hr = a['hl'], a['hr']                                # lines run all the way to the kerb
    if not a['oneway']: return (-hr, (hl - hr) / 2)          # drive on the left: the half on the arm's right, looking out from the junction
    return (-hr, hl) if (a['flow'] == 1) == (a['end'] == 1) else None

def hold(node, arms, out, signalled, signs=(), nums=None):
    """Unsignalled: the through road is the straightest pair of arms of the best class; every other arm gives way at a line
    drawn on the through road's kerb line, across the arm's mouth. Signalled: every arm has a pedestrian crossing (two lines,
    kerb to kerb) just outside the kerb returns, and its stop line is set back behind that."""
    nums = nums or Numbers()                                 # each arm's crossing: the junction's mapped signals, or an override
    for a in arms: a['cross'] = nums.num(a['id'], 'crossing', 'signals' if signalled else 'none', 'osm:highway=traffic_signals' if signalled else 'rule:no signals mapped')
    for a in arms:
        if a['cross'] != 'zebra': continue
        s0 = a['used'] + 0.5; out.zf = a['edge']['zf']; a['edge']['skip'][a['end']] = ZEBRA_L + 2.0; y = -a['hr'] + ZEBRA_BAR
        while y + ZEBRA_BAR <= a['hl'] - ZEBRA_BAR / 2: bar(out, a, s0 + ZEBRA_L / 2, y, y + ZEBRA_BAR, ZEBRA_L); y += 2 * ZEBRA_BAR
        a['used'] += ZEBRA_L + 0.5; out.n['zebras'] += 1     # a give-way line, if any, falls outside it
    if any(a['cross'] == 'signals' for a in arms):
        for a in arms:
            s0 = a['used'] + 0.5; out.zf = a['edge']['zf']
            if a['cross'] == 'signals':
                a['edge']['skip'][a['end']] = CROSS + SETBACK + 2.0
                bar(out, a, s0, -a['hr'], a['hl'], CROSS_LINE); bar(out, a, s0 + CROSS, -a['hr'], a['hl'], CROSS_LINE); s0 += CROSS + SETBACK
            if approach(a): bar(out, a, s0, *approach(a), HOLD_W)
        out.n['signalled'] += 1; return
    signed = [a for a in arms if any(LineString([a['o'], a['o'] + a['d'] * SIGN_NEAR]).distance(shapely.Point(q)) < 3 for q in signs)]
    if signed: giving, td = signed, next((a['d'] for a in arms if not any(a is g for g in signed)), None)      # mapped stop and give-way signs say who gives way
    else:                                                    # else the through road: the best class, then the widest, then the straightest pair
        pair = min(((a['cls'] + b['cls'], -(a['hl'] + a['hr'] + b['hl'] + b['hr']), float(np.dot(a['d'], b['d'])), i, j) for i, a in enumerate(arms) for j, b in enumerate(arms)
                    if i < j and float(np.dot(a['d'], b['d'])) < -0.7), default=None)
        giving = [a for k, a in enumerate(arms) if not pair or k not in pair[3:]]; td = arms[pair[3]]['d'] if pair else None
    for a in giving:
        out.zf = a['edge']['zf']; n = rot(a['d']); u = n     # the line runs parallel to the through road, or square if that is too skew
        if td is not None and abs(float(np.dot(td, a['d']))) < 0.5: u = td if float(np.dot(td, n)) > 0 else -td
        P = max((a['coreL'], a['coreR']), key=lambda p: float(np.dot(p - a['o'], a['d'])))    # through the mouth's outer corner
        if float(np.dot(P - a['o'], a['d'])) < 0 or a['cross'] == 'zebra': P = a['o'] + a['d'] * max(a['used'], float(np.dot(P - a['o'], a['d'])))
        yP = float(np.dot(P - a['o'], n)); at = lambda y: P + u * ((y - yP) / float(np.dot(u, n))); t = a['d'] * HOLD_W
        solid = approach(a); y = solid[1] if solid else -a['hr']
        if solid: out.quad('paint', at(solid[0]), at(solid[1]), at(solid[1]) + t, at(solid[0]) + t)
        while y + GIVE_DASH <= a['hl'] + 1e-6:                # the rest of the mouth: the same line, broken
            out.quad('paint', at(y), at(y + GIVE_DASH), at(y + GIVE_DASH) + t, at(y) + t); y += 2 * GIVE_DASH

def decks(edges):
    """Decide, for each bridge, whether it rises or stays level. With flat ground there is no telling a flyover from a street
    over a cutting, so length decides: a short bridge stays level, and each road it crosses is given a node there, DECK lower."""
    for e in edges: e['dips'] = []
    for e in edges:
        i = 0
        while i < len(e['lv']):
            if e['lv'][i] <= LEVEL_DECK: i += 1; continue
            j = i
            while j < len(e['lv']) and e['lv'][j] > LEVEL_DECK: j += 1
            run = LineString(e['pts'][i:j + 1])
            if run.length < RISE_MIN:
                e['lv'][i:j] = [LEVEL_DECK] * (j - i)
                for o in edges:
                    if o is e: continue
                    x = run.intersection(LineString(o['pts']))
                    for g in getattr(x, 'geoms', [x]):
                        if g.geom_type == 'Point': o['dips'].append(np.array(g.coords[0]))
            i = j
    for o in edges:                                          # give each dipping road a node under the deck
        for q in o['dips']:
            line = LineString(o['pts']); sq = line.project(shapely.Point(q)); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o['pts'], axis=0), axis=1))])
            k = int(np.clip(np.searchsorted(S, sq), 1, len(S) - 1))
            if min(abs(S - sq)) < 0.5 or o['lv'][k - 1] > 0: continue
            o['pts'] = np.insert(o['pts'], k, q, axis=0); o['w'].insert(k, o['w'][k - 1]); o['lv'].insert(k, o['lv'][k - 1])

def heights(edges, find):
    """Each edge's height profile. The ground is flat here, so a rising deck sits DECK above it per layer, level along its
    length; a road under a level deck sits DECK below; and every other road climbs or falls to meet them no steeper than GRADE.
    (In the bake the ground's own heights take the place of 0, and say which of the two a bridge is.)"""
    H, D = defaultdict(float), defaultdict(float); k = lambda p: find(key(p))
    for e in edges:
        e['zn'] = [max(e['lv'][max(i - 1, 0)], e['lv'][min(i, len(e['lv']) - 1)]) for i in range(len(e['pts']))]
        e['dn'] = [-DECK if any(np.linalg.norm(p - q) < 0.5 for q in e['dips']) else 0.0 for p in e['pts']]
    for _ in range(200):
        changed = False
        for e in edges:
            z, d, p = e['zn'], e['dn'], e['pts']; z[0] = max(z[0], H[k(p[0])]); z[-1] = max(z[-1], H[k(p[-1])]); d[0] = min(d[0], D[k(p[0])]); d[-1] = min(d[-1], D[k(p[-1])])
            for i in list(range(1, len(p))) + list(range(len(p) - 2, -1, -1)):
                for j in (i - 1, i + 1):
                    if 0 <= j < len(p):
                        g = GRADE * np.linalg.norm(p[i] - p[j]); z[i] = max(z[i], z[j] - g); d[i] = min(d[i], d[j] + g)
            for end in (0, -1):
                if z[end] > H[k(p[end])] + 1e-3: H[k(p[end])] = z[end]; changed = True
                if d[end] < D[k(p[end])] - 1e-3: D[k(p[end])] = d[end]; changed = True
        if not changed: break
    for e in edges:
        p = e['pts']; S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); Z = np.array(e['zn'], float) + np.array(e['dn'], float)
        fine = np.linspace(0, S[-1], max(2, int(S[-1] / 2) + 1)); zs = np.interp(fine, S, Z)
        if np.abs(Z).max() > 0.05:                            # round the changes of grade, holding the ends where they are
            n = max(1, int(EASE / 2)) | 1; zs = np.convolve(np.pad(zs, n // 2, 'edge'), np.ones(n) / n, 'valid'); t = fine / S[-1]
            zs = zs + (Z[0] - zs[0]) * (1 - t) + (Z[-1] - zs[-1]) * t
        e['prof'] = (LineString(p), fine, zs, S, list(e['lv']))
        def zf(q, e=e):
            line, fine, zs, _, _ = e['prof']; u0, u1 = e['used']; L = line.length; s = min(max(line.project(shapely.Point(q)), u0), L - u1)
            return float(np.interp((s - u0) / max(L - u0 - u1, 1e-6) * L, fine, zs))      # level across each junction, then the profile
        def on_deck(q, e=e):
            line, _, _, S, lv = e['prof']; return lv[int(np.clip(np.searchsorted(S, line.project(shapely.Point(q))) - 1, 0, len(lv) - 1))] > 0
        e['zf'], e['on_deck'] = zf, on_deck
    return lambda p: H[k(p)] + D[k(p)]

def sides(e, edges):
    """An edge's footpath widths, (left, right). A lane or motorway has only a strip; a carriageway has none on its median side:
    the side where, within MEDIAN metres to the right of its traffic, the opposing carriageway runs."""
    if e['cls'] in (0, 6): return (LANE_FOOT, LANE_FOOT)
    if not e['oneway']: return (FOOT, FOOT)
    line = LineString(e['pts']); hits = 0
    for f in (0.25, 0.5, 0.75):
        p = np.array(line.interpolate(f, normalized=True).coords[0]); q = np.array(line.interpolate(min(f + 0.02, 1), normalized=True).coords[0])
        t = unit(q - p) * e['flow']; ray = LineString([p, p - rot(t) * MEDIAN])                # to the right of travel
        for o in edges:
            if o is e or not o['oneway']: continue
            x = ray.intersection(LineString(o['pts']))
            if x.is_empty: continue
            xp = np.array(x.geoms[0].coords[0] if hasattr(x, 'geoms') else x.coords[0]); ol = LineString(o['pts']); so = ol.project(shapely.Point(xp))
            ot = unit(np.array(ol.interpolate(min(so + 1, ol.length)).coords[0]) - np.array(ol.interpolate(max(so - 1, 0)).coords[0])) * o['flow']
            if float(np.dot(t, ot)) < -0.7: hits += 1; break
    if hits < 2: return (FOOT, FOOT)
    return (FOOT, 0.0) if e['flow'] == 1 else (0.0, FOOT)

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
        if max(ws[at - 1], ws[at]) > NARROW + 0.01 and not e.get('kerbs_given'):          # first try the street narrower there: its width is usually a guess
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
        k = max(1, int(2 * z)) | 1; wf = np.convolve(np.pad(wf, k // 2, 'edge'), np.ones(k) / k, 'valid')[:len(fine)]
    half = lambda s: float(np.interp(s, fine, wf)) / 2
    d0, d1 = e.get('shift', (0.0, 0.0))                     # how far the kerbs' middle lies left of the line, at each end
    hl = lambda s: half(s) + d0 + (d1 - d0) * s / max(L, 1e-6); hr = lambda s: 2 * half(s) - hl(s)
    xs = [(*e['start'], rot(unit(pts[1] - pts[0])))]
    def straight(A, sa, B):                                  # stations along a straight wherever the width is changing
        d = np.linalg.norm(B - A)
        if d < 1e-6 or abs(half(sa) - half(sa + d)) < 0.01 and abs(hl(sa) - hl(sa + d)) < 0.01: return
        u = (B - A) / d
        for x in np.arange(5.0, d - 2.5, 5.0):
            p = A + u * x; xs.append((p + rot(u) * hl(sa + x), p - rot(u) * hr(sa + x), rot(u)))
        n['tapers'] += 1
    A, sa = pts[0], 0.0; nd = needs(pts, ws, e['used'])
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]; u, v = unit(b - a), unit(c - b)
        la, lc = np.linalg.norm(b - a), np.linalg.norm(c - b); th = turn(u, v)
        if abs(th) < STRAIGHT: continue                      # only a change of width or level: no piece of its own
        la = min(la - nd[i - 1], la if i == 1 else la / 2); lc = min(lc - nd[i + 1], lc if i == len(pts) - 2 else lc / 2)    # what its neighbours leave
        t = max(0.0, min(CUT, la, lc)); R = t / math.tan(abs(th) / 2); h = hl(S[i]) if th > 0 else hr(S[i])
        if R < h + INNER:                                    # too tight for an arc: a sharp corner at the node, both kerbs mitred
            m = unit(rot(u) + rot(v)); k = min(1 / math.cos(th / 2), 2.5); straight(A, sa, b)
            xs.append((b + m * hl(S[i]) * k, b - m * hr(S[i]) * k, m)); n['mitres'] += 1; A, sa = b, S[i]; continue
        p0, p2 = b - u * t, b + v * t; straight(A, sa, p0)
        sg = 1 if th > 0 else -1; C = p0 + sg * rot(u) * R   # bend: centre C, radius R
        k = max(1, math.ceil(abs(th) / math.radians(BEND_STEP))); a0 = math.atan2(*(p0 - C)[::-1])
        for j in range(k + 1):
            f = j / k; ang = a0 + th * f; r = np.array([math.cos(ang), math.sin(ang)]); sj = S[i] - t + 2 * t * f
            xs.append((C + r * max(R - hl(sj), 0), C + r * (R + hr(sj)), -r) if sg > 0 else (C + r * (R + hl(sj)), C + r * max(R - hr(sj), 0), r))
        n['bends'] += 1; A, sa = p2, S[i] + t
    straight(A, sa, pts[-1])
    xs.append((*e['finish'], rot(unit(pts[-1] - pts[-2]))))
    return [x for i, x in enumerate(xs) if i == 0 or np.linalg.norm(x[0] - xs[i - 1][0]) + np.linalg.norm(x[1] - xs[i - 1][1]) > 1e-3]

def edge(e, out):
    fit(e); xs = sections(e, out.n); FL, FR = e['foot']; F = max(FL, FR); out.zf = zf = e['zf']
    for (l0, r0, n0), (l1, r1, n1) in zip(xs[:-1], xs[1:]):
        out.quad('road', r0, r1, l1, l0); out.n['quads'] += 1
        out.quad('footpath', l0, l1, l1 + n1 * FL, l0 + n0 * FL); out.quad('footpath', r0 - n0 * FR, r1 - n1 * FR, r1, r0)
        out.wall(l0, l1); out.wall(r0, r1)
        z0, z1 = zf((l0 + r0) / 2), zf((l1 + r1) / 2)
        deck = e['on_deck']((l0 + r0 + l1 + r1) / 4)        # a deck; or, off the ground, an embankment or a cutting held by walls
        if not deck and max(abs(z0), abs(z1)) < 0.3: continue
        under = lambda z: z - DECK_T if deck else (KERB_H if z < 0 else 0.0)
        lo0, lo1, ro0, ro1 = l0 + n0 * FL, l1 + n1 * FL, r0 - n0 * FR, r1 - n1 * FR
        for (a, b), f in (((lo0, lo1), FL), ((ro0, ro1), FR)):
            ta, tb = z0 + (KERB_H if f else 0), z1 + (KERB_H if f else 0)
            out.face((a, ta), (b, tb), (b, under(z1)), (a, under(z0)))
            if deck or min(z0, z1) > 1.0 or (max(z0, z1) < -1.0 and f): out.face((a, KERB_H), (b, KERB_H), (b, KERB_H + PARAPET), (a, KERB_H + PARAPET)) if not deck and z0 < 0 else out.face((a, ta), (b, tb), (b, tb + PARAPET), (a, ta + PARAPET))
        if deck: out.face((lo0, under(z0)), (lo1, under(z1)), (ro1, under(z1)), (ro0, under(z0))); out.n['decks'] += 1
    for (l, r, n), sign, dead in ((xs[0], -1, e['dead'][0]), (xs[-1], 1, e['dead'][1])):
        if dead:                                             # a real dead end: kerb and footpath across it
            d = np.array([n[1], -n[0]]) * sign * F
            out.wall(l, r); out.quad('footpath', l + n * FL, r - n * FR, r - n * FR + d, l + n * FL + d)
    w = min(e['w']); n = e.get('lanes') or round((w - 2 * GUTTER) / LANE); offs = []          # lane lines: where each runs, left of the centre
    if e['cls'] <= 5 and w >= 5.5:
        if e['oneway']: offs = [-w / 2 + GUTTER + k * (w - 2 * GUTTER) / n for k in range(1, n)]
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
            if poly.geom_type != 'Polygon' or poly.area < 0.02: continue
            v = np.array(poly.exterior.coords)[:-1]; idx = earcut.triangulate_float64(v, np.array([len(v)])).reshape(-1, 3)
            keep += [(v[i[0]], v[i[1]], v[i[2]], (z, z, z)) for i in idx]
    out.t['footpath'] = keep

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
    rest = view.difference(unary_union([Polygon(t[:3]) for L in ('road', 'footpath') for t in out.t[L] if max(t[3]) < 0.3]).buffer(0.02))
    V, I = [], []
    for poly in getattr(rest, 'geoms', [rest]):
        if poly.geom_type != 'Polygon' or poly.area < 0.5: continue
        rings = [np.array(poly.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in poly.interiors]
        v = np.concatenate(rings); idx = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]))
        I += (idx + len(V)).tolist(); V += [(float(x), KERB_H - 0.005, float(-y)) for x, y in v]
    return V, I

# ---- the features a contributor can change ----------------------------------------------------------------------------
def arm_ids(e, deg, find, src, cx, cy, nums):
    """Name each end of an edge that meets a junction by the OSM way under it, and give it its numbers: its bearing (which
    turns the street's last stretch into the junction) and its street's lanes (which, with no width mapped, set its width)."""
    e['arm'], e['shift'], e['name'] = [None, None], [0.0, 0.0], ''
    for end in (0, 1):
        p = e['pts']; node, nxt = (p[0], p[1]) if end == 0 else (p[-1], p[-2])
        q = node + unit(nxt - node) * min(1.0, np.linalg.norm(nxt - node) / 2)
        line, wid, name, ws = min(src, key=lambda s: s[0].distance(shapely.Point(q))); e['name'] = e['name'] or name; e['hsrc'] = ws[0]
        if deg[key(node)] < 3: continue
        jx, jy = np.array(find(key(node))) + (cx, cy); jid = f'j{jy / M_LAT + LAT0:.6f},{jx / M_LON + LON0:.6f}'
        aid = e['arm'][end] = f"{jid}/w{wid}{'+' if line.project(shapely.Point(q)) > line.project(shapely.Point(node)) else '-'}"
        d = unit(nxt - node); b0 = round(math.degrees(math.atan2(d[0], d[1])) % 360, 2); b = nums.num(aid, 'bearing', b0, 'osm:geometry')
        if abs(b - b0) > 1e-6:
            t = math.radians(b); u = np.array([math.sin(t), math.cos(t)]); k = 1 if end == 0 else len(p) - 2
            if len(p) > 2: p = p.copy(); p[k] = node + u * np.linalg.norm(nxt - node)
            else:                                            # one segment: bend it 40% of the way along, leaving the far end where it is
                p = np.insert(p, k, node + u * 0.4 * np.linalg.norm(nxt - node), axis=0); e['w'].insert(0, e['w'][0]); e['lv'].insert(0, e['lv'][0])
            e['pts'] = p
        n = nums.num(aid, 'lanes', ws[1], ws[2])
        if n != ws[1]:
            e['lanes'] = n
            if ws[0] != 'osm:width': e['w'] = [n * LANE + 2 * GUTTER] * len(e['w']); e['hsrc'] = 'lanes override'

def kerbs(a, nums):
    """An arm's kerbs, left and right of its line looking out of the junction: half the rules' width each side, unless this
    arm or the other end of its street gives them. Given kerbs hold along the whole street."""
    e, end = a['edge'], a['end']
    def given(k):                                            # an override at end k, as (left, right) of the edge
        if not e['arm'][k]: return (None, None)
        l, r = nums.over.get(e['arm'][k] + '.kerb_left'), nums.over.get(e['arm'][k] + '.kerb_right')
        return (l, r) if k == 0 else (r, l)
    own, far, vals = given(end), given(1 - end), []
    rule = {'was': round(float(a['h']), 3), 'was_from': a.get('hsrc', e['hsrc'])}
    for side in (0, 1):
        if own[side] is not None: vals.append((own[side], {'from': 'override', **rule}))
        elif far[side] is not None: vals.append((far[side], {'from': f"override at {e['arm'][1 - end]}", **rule}))
        else: vals.append((a['h'], {'from': rule['was_from']}))
    (hl, sl), (hr, sr) = vals if end == 0 else vals[::-1]
    nums.used[a['id'] + '.kerb_left'] = {'v': round(float(hl), 3), **sl}; nums.used[a['id'] + '.kerb_right'] = {'v': round(float(hr), 3), **sr}
    a['hl'], a['hr'] = float(hl), float(hr); e['wend'][end] = hl + hr; e['shift'][end] = (hl - hr) / 2 * (1 if end == 0 else -1)
    if any(x is not None for x in own + far): e['kerbs_given'] = True; e['w'] = [hl + hr] * len(e['w'])
    nums.features[a['id']] = {'kind': 'arm', 'name': a['name'], 'o': a['o'].round(3).tolist(), 'd': a['d'].round(5).tolist(), 'hl': a['hl'], 'hr': a['hr']}

# ---- one case -------------------------------------------------------------------------------------------------------
LAT0, LON0 = -33.8688, 151.2093                     # the bake's frame (shared/cities/sydney.json), for naming junctions
M_LAT = 111132.954 - 559.822 * math.cos(2 * math.radians(LAT0)) + 1.175 * math.cos(4 * math.radians(LAT0))
M_LON = 111412.84 * math.cos(math.radians(LAT0)) - 93.5 * math.cos(3 * math.radians(LAT0)) + 0.118 * math.cos(5 * math.radians(LAT0))

def build(L, title, cx, cy, half, only=None, over=None):
    """over: {'<feature>.<name>': value} replacing what the rules give. Features: a junction 'j<lat>,<lon>'; an arm, one
    street's end at it, '<junction>/w<OSM way id><+ or ->' (+ where leaving the junction runs along the way); a corner,
    '<arm>|w<way id><+ or ->' between an arm's left kerb and the next arm's right. Names: an arm's 'bearing' (degrees from
    north), 'kerb_left' and 'kerb_right' (metres from its line, looking out of the junction; they hold along its street),
    'lanes' and 'crossing' (none, signals, zebra); a corner's 'radius'."""
    nums = Numbers(over)
    clip = box(cx - half - 15, cy - half - 15, cx + half + 15, cy + half + 15)
    ways, osm, src = [], [], []
    for r in L['road']:
        if r[1] > 6 or r[4] or not r[0].intersects(clip) or (only and r[6] not in only): continue
        if r[1] == 6 and (r[9] in ('parking_aisle', 'driveway') or not (r[9] == 'alley' or r[6]) or r[16][1].get('access') == 'private'): continue   # lanes and alleys, not driveways or car parks
        g = r[0].intersection(clip)
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type != 'LineString' or part.length < 1: continue
            c = np.array(part.coords) - (cx, cy)
            ways.append((c, [width_of(r)] * (len(c) - 1), r[1], {'yes': 1, '-1': -1}.get(r[8], 0), [DECK * max(1, int(r[5]) if r[5].lstrip('-').isdigit() else 1) if r[3] else 0.0] * (len(c) - 1))); osm.append(np.round(c, 2).tolist())
            src.append((LineString(c), r[16][0], r[6], width_src(r)))
    world = (cx, cy); clip = box(-half - 15, -half - 15, half + 15, half + 15); inside = clip.buffer(-0.5)
    edges, deg = network(ways, inside)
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
    for e in edges: e['used'] = [0.0, 0.0]; e['gaps'] = []; e['dropped'] = []
    decks(edges); H = heights(edges, find)
    for e in edges:
        for end in (0, -1):                                  # leave each junction straight
            if deg[key(e['pts'][end])] < 3: continue
            p, w, lv = list(e['pts']), list(e['w']), list(e['lv'])
            while len(p) > 2 and np.linalg.norm(p[1 if end == 0 else -2] - p[end]) < CLEAR:
                if LineString([p[end], p[2 if end == 0 else -3]]).distance(shapely.Point(p[1 if end == 0 else -2])) > CLEAR_OFF: break    # a real bend: keep it
                e['dropped'].append(('near a junction', p[1 if end == 0 else -2])); del p[1 if end == 0 else -2]; del w[end]; del lv[end]
            e['pts'], e['w'], e['lv'] = np.array(p), w, lv
        arm_ids(e, deg, find, src, cx, cy, nums)
        p = e['pts']; e['wend'] = [e['w'][0], e['w'][-1]]; e['foot'] = sides(e, edges); e['dead'] = [False, False]; e['used'] = [0.0, 0.0]; e['skip'] = [2.0, 2.0]; one = len(p) == 2
        for end, (node, nxt, w) in enumerate(((p[0], p[1], e['w'][0]), (p[-1], p[-2], e['w'][-1]))):
            d = unit(nxt - node); h = w / 2
            if deg[key(node)] >= 3:
                at[find(key(node))].append({'id': e['arm'][end], 'name': e['name'], 'o': node, 'd': d, 'footL': e['foot'][end], 'footR': e['foot'][1 - end], 'flow': e['flow'], 'h': h, 'room': np.linalg.norm(nxt - node) * (0.5 if one else 0.8), 'reach': LineString(p).length * (0.45 if deg[key(p[0])] >= 3 and deg[key(p[-1])] >= 3 else 0.9), 'edge': e, 'end': end, 'cls': e['cls'], 'oneway': e['oneway'], 'node': node})
            else: e['dead'][end] = inside.contains(shapely.Point(node))     # a dead end, or where the view cuts the street
    cores, juncs = [], []
    signs = [np.array([x - cx, y - cy]) for x, y, kind, _ in L['sign'] if kind in ('stop', 'give_way') and abs(x - cx) < half + 40 and abs(y - cy) < half + 40]
    signals = [np.array([x - cx, y - cy]) for x, y, kind, _ in L['sign'] if kind == 'traffic_signals' and abs(x - cx) < half + 40 and abs(y - cy) < half + 40]
    for arms in at.values():
        for i, a in enumerate(arms):                         # a road running straight through keeps one width across the junction:
            for b in arms[i + 1:]:                           # the wider of its two arms, which the narrower then tapers to along its length
                if float(np.dot(a['d'], b['d'])) < -math.cos(OPPOSITE) and a['h'] != b['h']: a['h'] = b['h'] = max(a['h'], b['h']); a['hsrc'] = b['hsrc'] = 'rule:through road keeps one width'
        for a in arms: kerbs(a, nums)
        node = np.mean([a['o'] for a in arms], axis=0); zj = max((H(a['o']) for a in arms), key=abs); out.zf = lambda p, zj=zj: zj
        jid = a['id'].split('/')[0]; nums.features[jid] = {'kind': 'junction', 'node': node.round(3).tolist(), 'arms': [a['id'] for a in arms]}
        cores.append(junction(node, arms, out, nums, jid))
        for a in arms: a['edge']['used'][a['end']] = a['used']; a['edge']['start' if a['end'] == 0 else 'finish'] = (a['L'], a['R']) if a['end'] == 0 else (a['R'], a['L'])
        sg = any(np.linalg.norm(q - a['o']) < SIGNAL_NEAR for q in signals for a in arms); hold(node, arms, out, sg, signs, nums); juncs.append((node, sg))
    for e in edges:                                          # a square end, at a dead end or where the view cuts the street
        p = e['pts']
        for end, (node, nxt) in enumerate(((p[0], p[1]), (p[-1], p[-2]))):
            if deg[key(node)] >= 3: continue
            if e.get('kerbs_given'): e['shift'][end] = e['shift'][1 - end]      # the street holds its given kerbs to its end
            d = unit(nxt - node); sh = e['shift'][end] * (1 if end == 0 else -1); hw = e['w'][0 if end == 0 else -1] / 2
            x = (node + rot(d) * (hw + sh), node - rot(d) * (hw - sh)); e['start' if end == 0 else 'finish'] = x if end == 0 else x[::-1]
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
    uncover(out); slivers(out)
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
          mesh('ground', '#6f8f5a', *ground(clip, out))]
    n = out.n
    note = f"{len(ways)} OSM ways → {len(edges)} edges, {n['junctions']} junctions · {n['quads']} quads ({n['bends']} bends, {n['mitres']} mitred corners, {n['tapers']} tapers), {n['returns']} kerb returns, {n['links']} footway links, {n['slivers']} slivers paved, {n['uncovered']} footpath pieces trimmed off road, {n['signalled']} signalled, {n['zebras']} zebras, {n['decks']} deck quads · {len(out.t['road'])} road triangles"
    print(title, '|', note)
    return {'title': title, 'half': half, 'meshes': ms, 'kerbs': [np.round(np.concatenate(k[:2]), 2).tolist() for k in out.kerb], 'osm': osm, 'zone': [np.round(np.array(c + c[:1]), 2).tolist() for c in cores], 'note': note,
            'numbers': nums.used, 'built': nums.built, 'features': nums.features}

CASES = [('Straight · Hopetoun Street, Camperdown', -2942, -2645, 140, {'Hopetoun Street'}),
         ('Curve · Longworth Avenue, Point Piper', 4114, 346, 110, {'Longworth Avenue'}),
         ('Junction · Yeo Street and Wycombe Road, Neutral Bay', 1199, 4048, 60, None),
         ('Several junctions · Neutral Bay', 1100, 4060, 170, None),
         ('Close · Bydown Street at Cheal Lane, Neutral Bay', 1020, 4164, 40, None),
         ('Close · Yeo Street at Barry Street, Neutral Bay', 1090, 4066, 30, None),
         ('Dual carriageway · Military Road, Neutral Bay', 1130, 4180, 70, None),
         ('Bridge · Church Street over Burns Bay Road, Lane Cove', -5877, 3837, 130, None),
         ('Ramp · flyover at Burns Bay Road, Lane Cove', -5920, 3435, 160, None)]

if __name__ == '__main__':
    L = pickle.load(open(sys.argv[1], 'rb'))
    json.dump([build(L, *c) for c in CASES], open(sys.argv[2], 'w'))
