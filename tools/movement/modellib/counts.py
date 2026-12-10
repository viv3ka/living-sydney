"""The counts (shared/movement/<city>/counts.json, workstream C) as what the model is fitted to and tested on, each site matched
to the links it counts.

What a site counts, on the network:
- a pedestrian counter (City of Melbourne, Casey; the City of Sydney's automatic counters) stands on one footpath: the nearest
  walking link that is not a crossing, with those beside it (below);
- a count line (City of Melbourne's transport activity counts; C ends their twelve months on 17 November 2026, since from
  2 pm on 18 November every line holds about a twelfth of its usual count, handoff-counts.md, "The count lines fell to a
  twelfth": a rerun on counts past that day must keep the cut or learn why) is drawn across what its `on` says: a path, a crossing, a cycle
  lane or a road. Walkers are counted on the walking links of any kind that cross the source's own line (count-lines.json)
  at 45 degrees or more, the line stretched 1.5 m at each end, the bake's connectors and tunnels left out; a line that
  crosses none is kept out, why named (the orchestrator's round eleven, 9 December 2026: the nearest link of the kind was
  wrong at 7 of the 11 count lines a reader judged, the source's own line at 2; round twelve, 10 December 2026: of the 17
  count lines a blind reader found carried, four named a path are crossings, and links of any kind set 9 of them right
  where the record's kind set 3, giving none of the 18 uncarried a link). Riders: the lines of one place
  on a street are summed into its cross-section and set against every riding link across the street there (`sections`);
  a section that leaves part of the street uncounted is kept out; riders on a crossing are counted on the crossing, and
  where they have none and the crossing nearest their point is walked, not ridden, the report says so (`walked_crossings`);
- a survey site of the City of Sydney (cos-walking-count-surveys) is named for a street between two others ("Harris Street,
  Between Allen Street and Fig Street"): the count is taken here to cover both footpaths, so it is matched to the walking links
  that a short line across the street at that point crosses, crossings aside. Nothing the City publishes says whether a site
  counts one footpath or both; that is the model's reading, named in the hand-over. A survey of one named side ("St James
  Road, North side, ...") takes the footway on that side within 8 m of the point, anchored on the link there that runs
  most nearly along the street (round eleven);
- a bicycle count at a junction (City of Sydney, Super Tuesday) counts riders through the junction: its arms, the riding
  links that cross a ring of 30 m round it, each a half for every time it crosses (a rider crosses the ring twice, in and
  out), so that however the network cuts the junction each rider is counted once (`arms`);
- the State's riding counters count one path or road both ways, as a count line on a road does.

A walking counter or count line takes one piece of each walking line along its side of the street within 8 m of its
point, parallel to the nearest and of its kind (footway, crossing or carriageway): the network can hold two alignments of
one footway, a mapped path beside an inferred footpath, and the routes keep to one of them (the fault of 8 December,
below). One piece of each (`one_piece`): the bake cuts a line at every node, and the pieces before and after the point
carry the same people again (the fault found in the look at three count lines, 8 December); a line broken at the point,
running on past it, still counts, by its piece nearest the point. A survey's line across the
street and a riding section take one piece of each line the same way; a junction's arms were never summed along a line,
since a piece is taken only where it crosses the ring.

Every site is matched only to links on a through-route of its mode (`on_routes`, `through`): the network its routes run on,
with its dead-end spurs pruned away, its largest part. Given the mode's graph, that network is the graph's: of two links
joining the same two nodes it keeps the cheaper and routes nothing along the other, and for riding it holds the short walks
a rider pushes a bicycle along, so a cycleway closed at one end by a few metres of crossing is no spur. A counter counts
people passing; a spur carries only those bound for its end, an island none, and a merged twin none (the fault of 8
December: sixteen of Melbourne's walking sites had been matched to such links, among them a count line on Swanston Street
of 17,437 a day and the Southern Cross Bridge's of 17,033, and the model laid nothing on them; and, once riders could
push across the Harbour Bridge's south end, the whole cycleway still counted as a spur, so its counters were set against
the streets beside it). Since 9 December a count may stand on a merged twin, and is set against the twin that carries the
pair (`carriers`): before, it was set against whatever link of its kind lay next.

Where a reader judged the rules wrong for a count (the 41 looked at blind on 9 December 2026), its right sections are kept
in count-sections.json, each by its OpenStreetMap way and a point on it, and set in place of what the rules give
(`kept_sections`): the walking link along that way, on its level, nearest the point; a count no walking link carries is
kept out. A count the file names a second count of a stream another count takes on its link is kept out with no link
(`seconds`).

Each site carries its hours by kind of day (people an hour; None where nobody counted), its source, its days and its age.
"""
import json, os, re
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from . import network as N, ways as Wy
from .trips import BANDS, DAYS

WALK_ON = {'path': ('path', 'shared', 'footpath', 'mall', 'steps', 'track', 'street'), 'crossing': ('crossing',),
           None: ('footpath', 'path', 'shared', 'mall', 'steps', 'track', 'street'), 'other': ('footpath', 'path', 'shared', 'mall', 'steps', 'track', 'street', 'crossing')}
RIDE_ON = {'road': ('street', 'lane'), 'cycle lane': ('lane', 'cycleway', 'street'), 'path': ('path', 'shared', 'cycleway', 'footpath', 'track'),
           'bike path': ('path', 'shared', 'cycleway', 'track'), 'bike lane': ('lane', 'cycleway', 'street'), 'crossing': ('crossing',),
           'other': ('street', 'lane', 'cycleway', 'shared', 'path', 'footpath', 'mall', 'crossing', 'track'), None: ('street', 'lane', 'cycleway', 'shared', 'path', 'track')}


PREFER = 8.0   # metres: a footpath this much farther than the nearest link is still taken for a pedestrian counter's


def _hours(v): return np.array([np.nan if x is None else float(x) for x in v]) if v is not None else np.full(24, np.nan)


class Site:
    def __init__(self, s, src):
        self.id, self.mode, self.name, self.src = s['id'], s['mode'], s.get('name', ''), src['id']
        self.lat, self.lon, self.on = s['lat'], s['lon'], s.get('on')
        self.period = s.get('period'); self.days = s.get('days', [0, 0, 0]); self.asof = src.get('asof')
        self.wd, self.sa, self.su = (_hours(s.get(k)) for k in DAYS)
        self.we = _hours(s.get('weekend')) if s.get('weekend') is not None else None
        self.daily = s.get('daily'); self.dirs = s.get('dirs'); self.forward = _hours(s.get('forward')) if s.get('forward') is not None else None
        self.links = []; self.dist = np.inf; self.way = None
        self.line = None              # a count line's own geometry, [(lon, lat), ...], where the source draws it (count-lines.json)
        self.sections = None          # its kept sections, where a reader judged the rules wrong (count-sections.json)
        self.second = None            # where it is a second count of a stream another count takes (count-sections.json)

    def band(self, b):
        """People in a band of a weekday (its hours summed), or a Saturday's or Sunday's whole day; NaN where any hour of it
        was not counted. A weekend day the source does not name (`weekend`) stands for both."""
        if b in BANDS:
            h0, h1 = BANDS[b]; v = self.wd[h0:h1]; return float(v.sum()) if np.isfinite(v).all() else np.nan
        v = self.sa if b == 'saturday' else self.su
        if not np.isfinite(v).all() and self.we is not None: v = self.we
        return float(v.sum()) if np.isfinite(v).all() else np.nan

    def weekday(self):
        """People on an average weekday: the 24 hours summed, or the daily mean where only that is known; NaN otherwise."""
        if np.isfinite(self.wd).all(): return float(self.wd.sum())
        if self.daily and self.daily.get('weekday') is not None: return float(self.daily['weekday'])
        return np.nan

    def hours_known(self): return np.isfinite(self.wd)


def load(city, root=N.ROOT):
    with open(os.path.join(root, 'shared', 'movement', city, 'counts.json'), encoding='utf-8') as f: d = json.load(f)
    sites = [Site(s, d['sources'][s['src']]) for s in d['sites']]
    lines = os.path.join(root, 'shared', 'movement', city, 'count-lines.json')
    if os.path.exists(lines):
        with open(lines, encoding='utf-8') as f: L = json.load(f)
        for s in sites:
            if s.src == L['source']['id'] and s.mode == 'walk' and s.id.split(':')[1] in L['lines']: s.line = L['lines'][s.id.split(':')[1]]
            if s.src == L['source']['id'] and s.id.split(':')[1] in (L.get('sensors') or {}): s.sensor = f"{s.src}:sensor:{L['sensors'][s.id.split(':')[1]]}"
    kept = os.path.join(root, 'shared', 'movement', city, 'count-sections.json')
    if os.path.exists(kept):
        with open(kept, encoding='utf-8') as f: KK = json.load(f)
        K, K2 = KK['counts'], KK.get('secondCounts') or {}
        ids = {s.id for s in sites}
        stray = sorted(set(K) - ids) + sorted(set(K2) - ids) + sorted({x['of'] for x in K2.values()} - ids)
        if stray: raise SystemExit(f'{kept} names counts that match no count in counts.json: ' + ', '.join(stray))
        for s in sites:
            if s.id in K: s.sections = K[s.id]
            if s.id in K2: s.second = K2[s.id]
    return sites, d['sources']


# A count line (the orchestrator's round eleven, 9 December 2026). The City of Melbourne draws each of its count lines; a
# walking count line is set against the links that cross that line, as the source draws it stretched LINE_STRETCH_M at each
# end, where they meet it at 45 degrees or more (CROSS_SIN), the bake's connectors left out (`connector`). The reader of
# the 41 counts judged this right at 9 of the 11 count lines among them, where the lists made on the links' chords and
# along the way the source names were right at fewer.
LINE_STRETCH_M = 1.5
CROSS_SIN = float(np.sin(np.radians(45.0)))
LINE_WHY = 'its own line crosses no link it may count'
# The count lines' rule and its variants, held behind switches for scoring (the orchestrator's round twelve, 10 December
# 2026): a line takes a walking link of any kind (`any`, chosen on the blind reader's verdicts on 35 count lines), or only
# of its record's `on` (`record`, round eleven's rule); and its line is stretched 1.5 m at each end, or 3 m (which gave
# three of the 18 lines no walking link carries a link, and Batman Avenue's path a second). `match(lines=...)` takes them.
LINES = {'kinds': 'any', 'stretch': LINE_STRETCH_M}
LINE_KINDS = ('record', 'any')
# A kept section (the orchestrator's round eleven): where the reader of the 41 counts judged the rules wrong, the right
# section is kept in shared/movement/<city>/count-sections.json, named by its OpenStreetMap way and a point on it, so that
# it outlives a rebake's new ids. The network's links carry no way, so the way is read from the bake's extract
# (`ways.section_ways`), and a section takes only a walking link lying along it, every vertex within WAY_M of the way's
# line, on its level (a tunnel's or a bridge's way a tunnel's or a bridge's link, a way on the ground a link on the ground):
# of those, the one whose drawn line passes nearest the point, within KEPT_M (round twelve, 10 December 2026: the point
# alone found the link, and four of the fifteen points lay within 2 m of another link). A count whose sections are none is
# one no walking link carries, kept out. The report lists every section whose point lies within NEAR_ANOTHER_M of another
# walking link, and every section whose way the extract lacks.
KEPT_M = 2.0
WAY_M = 0.5
NEAR_ANOTHER_M = 1.5
KEPT_WHY = 'no walking link carries what it counts'
# A second count (the orchestrator's mend 2 on the review of round twelve, 10 December 2026): two of round twelve's
# sections put a count on a link another count already took, and the sharing rule (`shared`) then kept both out, so that
# bake22 wrote Grattan Street's footpath 4,095 a weekday tied where bake21 wrote 11,025 observed, and Arden's east branch
# 70 tied where bake21 wrote 1,075 observed. Grattan Street's 61216 is one stream with 61215, counted by a second camera;
# Arden's split2 is the other branch of the path whose east branch split1's line crosses. Each is named in the file's
# `secondCounts` with the count that takes the link (`of`), and stays out with no link.
SECOND_WHY = 'a second count of the stream another count takes on this link'
# why a riding count on a crossing has no link where the crossing nearest its point is not ridden (the orchestrator's round
# thirteen, 10 December 2026): La Trobe Street East's riders cross where walkers do; city5 had matched them to a ridden
# crossing 39.5 m off, and city7 has none within reach
WALKED_WHY = 'the crossing it counts is walked, not ridden'


def connector(net, links):
    """Which links are connectors the bake laid: paths and malls it drew itself (mapped 0), joining a way to another."""
    links = np.asarray(links, int)
    return (net.mapped[links] == 0) & np.isin(net.kind[links], [N.K['path'], N.K['mall']])


def stretched(pts, m=LINE_STRETCH_M):
    """A polyline (metres) longer by m at each end, along its end segments."""
    pts = np.array(pts, np.float64)
    for a, b in ((0, 1), (-1, -2)):
        v = pts[a] - pts[b]; n = float(np.hypot(*v))
        if n > 0: pts[a] = pts[a] + v / n * m
    return pts


def crosses_line(net, links, pts, sin=CROSS_SIN):
    """Of the links, those whose drawn line crosses the polyline pts (metres) where the two meet at an angle whose sine is
    sin or more, sorted. Two pieces that meet the line only at the node they share cross it once: the smaller id takes it."""
    P, PQ = pts[:-1], pts[1:] - pts[:-1]; lpq = np.hypot(*PQ.T)
    took, at = [], {}
    for i in links:
        L = net.line(i).astype(np.float64); A, AB = L[:-1], L[1:] - L[:-1]; lab = np.hypot(*AB.T)
        inner = False; ends = set()
        for a, ab, la in zip(A, AB, lab):
            if la <= 0: continue
            den = ab[0] * PQ[:, 1] - ab[1] * PQ[:, 0]; ok = (np.abs(den) >= sin * la * lpq - 1e-9) & (lpq > 0)
            if not ok.any(): continue
            w = P[ok] - a; dn = den[ok]
            t = (w[:, 0] * PQ[ok, 1] - w[:, 1] * PQ[ok, 0]) / dn; u = (w[:, 0] * ab[1] - w[:, 1] * ab[0]) / dn
            hit = (t >= -1e-9) & (t <= 1 + 1e-9) & (u >= -1e-9) & (u <= 1 + 1e-9)
            for tt in t[hit]:
                q = a + tt * ab
                ea, eb = L[0], L[-1]
                if np.hypot(*(q - ea)) < 1e-6: ends.add(int(net.a[i]))
                elif np.hypot(*(q - eb)) < 1e-6: ends.add(int(net.b[i]))
                else: inner = True
        if inner: took.append(int(i))
        else:
            for n in ends: at.setdefault(n, []).append(int(i))
    for n, ii in at.items():
        took.append(min(ii, key=lambda i: int(net.id[i])))
    return sorted(set(took))


def none_crossed(net, cand, near, pts, on, kinds):
    """Why a count line's own line crosses no link it may count: `cand` the links it may count (on a through-route, of its
    kind, no tunnel), `near` every walking link near it, `pts` its line stretched."""
    any_ = crosses_line(net, near, pts, sin=1e-6)
    if not any_:
        import shapely
        ln = shapely.LineString(pts); dd = [shapely.distance(ln, shapely.LineString(net.line(i))) for i in near]
        return f'no walking link crosses its line; the nearest lies {min(dd):.1f} m from it' if dd else 'no walking link within 300 m'
    steep = crosses_line(net, any_, pts)
    if not steep: return 'only links meeting it under 45 degrees cross its line'
    kname = np.array(N.KINDS, object); why = []
    if any(str(kname[net.kind[i]]) not in kinds for i in steep): why.append(f"links of another kind than its record's ({on})")
    if any(i not in set(cand.tolist()) and str(kname[net.kind[i]]) in kinds for i in steep): why.append('spurs, tunnels or links no route takes')
    if any(connector(net, [i])[0] for i in steep): why.append('connectors the bake laid')
    return 'only ' + ', '.join(why) + ' cross its line'


def _seg_dist(net, links, p):
    """Distance from point p to each link's line, and the bearing (unit east, north) of the nearest segment."""
    out = np.full(len(links), np.inf); bear = np.zeros((len(links), 2))
    for k, i in enumerate(links):
        L = net.line(i).astype(np.float64)
        a, b = L[:-1], L[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
        q = a + t[:, None] * ab; d = np.hypot(*(p - q).T); j = int(np.argmin(d)); out[k] = d[j]
        n = np.hypot(*ab[j]); bear[k] = ab[j] / n if n > 0 else (1, 0)
    return out, bear


SPAN_TOL = 1.0      # metres: a piece spans a site's point if its extent along the way reaches within this of it
LINE_M = 1.5        # metres: pieces end to end whose offsets across the way differ by no more than this are pieces of one line


def _across(t, s):
    """A link's offset across the way where it comes nearest the point along the way (t, s: its vertices' coordinates along
    and across the way, from the point)."""
    for k in range(len(t) - 1):
        if t[k] * t[k + 1] <= 0:
            return float(s[k]) if t[k] == t[k + 1] else float(s[k] + (s[k + 1] - s[k]) * (-t[k]) / (t[k + 1] - t[k]))
    k = int(np.argmin(np.abs(t))); return float(s[k])


def one_piece(net, links, p, u, tol=SPAN_TOL, keep_short=False):
    """Of the parallel links round a point p, one piece of each line. Pieces are of one line when they lie end to end along
    the way (bearing u), overlapping by no more than tol, and either share a node or lie within LINE_M of each other across
    it; a line never overlaps itself, so lines side by side (both footways of a street, a road and its lane, a mapped
    path beside an inferred footpath) are kept each. Of each line the piece that holds the point is taken; a point on the
    node between two pieces takes the one further east (further north on a way running due north); a line broken at the
    point, with pieces on both sides of it (a footway cut by a crossing of a side street or by a gap in the mapping), takes
    its piece nearest the point along the way; a line that ends short of the point is not taken. The choice rests on the
    geometry and the links' ids, not on the order of the links in the file. With keep_short a line that ends short of the
    point is taken too, by its piece nearest it (a cross-section's lines, `sections`).

    The fault found in the look at three count lines (8 December): the bake cuts a line into pieces at every node, and a
    site took every parallel link within reach of its point, so the pieces before and after the point were summed as if
    side by side and the people passing were counted once on each (the Swanston Street crossing three times, Little
    Bourke Street's south footpath six). The first mend kept only pieces that reached the point, and so dropped a line
    broken there (George Street between Park and Bathurst Streets kept its two emptiest paths)."""
    u = np.asarray(u, np.float64); u = u / (np.hypot(*u) or 1.0)
    if u[0] < -1e-9 or (abs(u[0]) <= 1e-9 and u[1] < 0): u = -u
    v = np.array([-u[1], u[0]])
    links = sorted(set(int(i) for i in links), key=lambda i: int(net.id[i]))
    if not links: return []
    lo, hi, off, mid, gap = [], [], [], [], []
    for i in links:
        L = net.line(i).astype(np.float64) - p; t, s = L @ u, L @ v
        lo.append(t.min()); hi.append(t.max()); off.append(_across(t, s)); mid.append(float(t.mean()))
        gap.append(max(t.min(), -t.max(), 0.0))
    n = len(links); ends = [{int(net.a[i]), int(net.b[i])} for i in links]
    over = lambda a, b: min(hi[a], hi[b]) - max(lo[a], lo[b])
    group = list(range(n)); members = {k: [k] for k in range(n)}
    def root(k):
        while group[k] != k: group[k] = group[group[k]]; k = group[k]
        return k
    # pieces joined at a node first, then the nearest in offset; a merge that would make a line overlap itself is refused
    pairs = sorted(((not ends[a] & ends[b], abs(off[a] - off[b]), max(-over(a, b), 0.0), int(net.id[links[a]]), int(net.id[links[b]]), a, b)
                    for a in range(n) for b in range(a + 1, n)
                    if over(a, b) <= tol and (ends[a] & ends[b] or abs(off[a] - off[b]) <= LINE_M)))
    for *_, a, b in pairs:
        ra, rb = root(a), root(b)
        if ra == rb or any(over(x, y) > tol for x in members[ra] for y in members[rb]): continue
        group[rb] = ra; members[ra] += members.pop(rb)
    best = {}
    for k, i in enumerate(links):
        g = root(k); key = (round(gap[k], 6), -round(mid[k], 6), int(net.id[i]))
        if g not in best or key < best[g][0]: best[g] = (key, i)
    passes = lambda g: keep_short or (min(lo[k] for k in members[g]) <= tol and max(hi[k] for k in members[g]) >= -tol)
    return sorted(i for g, (_, i) in best.items() if passes(g))


def through(net, use):
    """Links on a through-route of the mode: in the 2-core of its network (every node left has two or more links, once the
    dead-end spurs are pruned, leaf by leaf) and in that core's largest part."""
    n = len(net.nkey); live = use.copy(); live &= net.a != net.b
    while True:
        i = np.nonzero(live)[0]
        deg = np.bincount(np.r_[net.a[i], net.b[i]], minlength=n)
        leaf = live & ((deg[net.a] < 2) | (deg[net.b] < 2))
        if not leaf.any(): break
        live &= ~leaf
    i = np.nonzero(live)[0]
    if not len(i): return live
    _, lab = connected_components(coo_matrix((np.ones(len(i)), (net.a[i], net.b[i])), shape=(n, n)), directed=False)
    big = np.bincount(lab[net.a[i]]).argmax()
    return live & (lab[net.a] == big)


def on_routes(net, graphs=None):
    """The links each mode's counts may be set against: those on a through-route of the network its routes run on. Given
    the mode's graph, that network is the graph's links: the walks a rider pushes a bicycle along are in it (so a cycleway
    closed at one end by a few metres of crossing is no spur: the Harbour Bridge's), and a link the graph merged into a
    cheaper one between the same two nodes is not, since no route takes it. A count is set only against links its mode may
    use: a rider pushing is not counted as riding. A twin the graph merged into its twin at exactly one cost is a place a
    count may stand all the same, set against the twin that carries (`carriers`)."""
    out = {'walk': through(net, net.walk), 'ride': through(net, net.ride)}
    for mode, G in (graphs or {}).items():
        kept = np.zeros(len(net.id), bool); kept[G.link] = True
        cb = getattr(G, 'carried_by', None)
        if cb is not None: kept[cb >= 0] = True
        out[mode] = through(net, kept) & (net.walk if mode == 'walk' else net.ride)
    return out


def _along(bear, d, ids, u0, cos0, reach=np.inf):
    """Of the candidates within reach, those running along the way u0 (all of them where the source gives no way), and the
    nearest of them (the smaller id of two as near); (mask, None) where none does."""
    ok = d <= reach if u0 is None else (np.abs(bear @ u0) >= cos0) & (d <= reach)
    if not ok.any(): return ok, None
    k = np.nonzero(ok)[0]
    return ok, int(k[np.lexsort((ids[k], d[k]))[0]])


def line_rule(lines=None):
    """The count lines' rule: LINES, with what `lines` changes ('kinds': 'record' or 'any'; 'stretch': metres)."""
    r = dict(LINES, **(lines or {}))
    if set(r) != set(LINES) or r['kinds'] not in LINE_KINDS or not float(r['stretch']) >= 0:
        raise ValueError(f'a count line rule is kinds {LINE_KINDS} and a stretch in metres: {lines}')
    return {'kinds': r['kinds'], 'stretch': float(r['stretch'])}


def match(net, sites, grid, reach=40.0, graphs=None, streets=None, lines=None, ways=None):
    """Give each site its links (indices into net) and how far its point lies from them. Sites with no link within reach keep
    none. Each runs along the way its source gives (`ways.way`: the street it names, the directions it counts, the streets
    it lies between), the nearest link's only where the source says nothing; `s.way` says which. `lines` the count lines'
    variant (`line_rule`); `ways` the kept sections' ways (`ways.section_ways`)."""
    kd = cKDTree(net.mid.astype(np.float64)); kname = np.array(N.KINDS, object)
    on_route = on_routes(net, graphs); rule = line_rule(lines)
    for s in sites:
        p = np.array(grid.fwd(s.lon, s.lat), float)
        cand = np.array(kd.query_ball_point(p, 300.0), int)
        if len(cand): cand = cand[on_route[s.mode][cand]]
        routed = cand
        if s.mode == 'walk':
            kinds = WALK_ON.get(s.on, WALK_ON[None])
            if s.src == 'cos-walking-count-surveys': kinds = WALK_ON[None]
        else:
            kinds = RIDE_ON.get(s.on, RIDE_ON[None])
        if len(cand): cand = cand[np.isin(kname[net.kind[cand]], kinds) & ~net.tunnel[cand]]
        if s.mode == 'walk' and getattr(s, 'line', None) is not None:
            # a count line the source draws: the links that cross it (above); none, and it is kept out, why named
            pts = stretched([grid.fwd(lon, lat) for lon, lat in s.line], rule['stretch'])
            if rule['kinds'] == 'any': cand, kinds = routed[~net.tunnel[routed]] if len(routed) else routed, tuple(N.KINDS)
            took = crosses_line(net, cand[~connector(net, cand)], pts) if len(cand) else []
            s.way = 'the links that cross its own line, as the source draws it' + (f", stretched {rule['stretch']:g} m" if rule['stretch'] != LINE_STRETCH_M else '') \
                + ("; links of its record's kind" if rule['kinds'] == 'record' else '')
            if not took:
                near = np.array(kd.query_ball_point(pts.mean(0), 300.0), int); near = near[net.walk[near]] if len(near) else near
                s.none = none_crossed(net, cand, near, pts, s.on, kinds); s.kept = LINE_WHY; s.way += '; ' + s.none; continue
            s.links = [(i, 1.0) for i in took]; s.dist = float(_seg_dist(net, took, p)[0].min())
            continue
        if not len(cand): continue
        d, bear = _seg_dist(net, cand, p)
        u0, cos0, s.way, q, side = Wy.way(s, p, streets)
        nominal = u0 is not None and s.way.startswith(Wy.NOMINAL)          # a compass direction: among the ways at the point
        within = min(reach, float(d.min()) + Wy.NOMINAL_M) if nominal else reach
        along, j = _along(bear, d, net.id[cand], u0, cos0, within)
        if j is None:                                    # nothing of its kind runs that way here: its nearest link after all
            if nominal: s.way += f'; none of the ways at its point runs so, so its nearest link'
            elif u0 is not None: s.way += f'; no link of its kind runs that way within {reach:.0f} m, so its nearest link'
            along, j = _along(bear, d, net.id[cand], None, None)
        if s.mode == 'walk' and s.on is None and s.src != 'cos-walking-count-surveys':
            # a counter stands on a footpath: a minor path or a street's edge nearer by a few metres is passed over
            pref = along & np.isin(net.kind[cand], [N.K['footpath'], N.K['mall'], N.K['shared']]) & (d <= d[j] + PREFER)
            if pref.any(): k = np.nonzero(pref)[0]; j = int(k[np.lexsort((net.id[cand[k]], d[k]))[0]])
        s.dist = float(d[j])
        if s.dist > reach: continue
        junction = s.src in ('city-of-sydney-bicycle-counts', 'com-super-tuesday-bike-counts')
        if u0 is not None and not nominal and not junction and abs(float(bear[j] @ u0)) < np.sqrt(1 - cos0 ** 2):
            # the way its source names (a street, or across it for a crossing) runs across its link: it counts the cross
            # way. A compass label is nominal (a trail's or a bridge's counter "north and south" however it runs) and
            # says nothing of that (the second review: three of the State's trail counters were kept out by it)
            s.kept = ACROSS_WHY; s.way += '; its link runs across that way'
        if junction:
            # a junction's riders: its arms, the links that cross a ring round it, each one crossing it counted crossing
            # the ring twice
            s.links = arms(net, cand[d <= RING_M], p) or [(int(cand[j]), 1.0)]; s.junction = True
        elif (s.mode == 'ride' and s.on in ('road', 'cycle lane', 'bike lane', None)) or s.src == 'cos-walking-count-surveys':
            # across the carriageway: one piece of each line parallel to the nearest, within the street's width. A City of
            # Sydney survey is named for the street it counts first: "George Street, Between ..." and "George Street,
            # Intersection of George Street and Wynyard Street" alike count George Street's walkers there (the second
            # review: set against the junction's arms, two of three were over-stated as laid)
            if s.mode == 'walk' and side is not None:
                # a side named (the orchestrator's round eleven): the link within SIDE_M on that side running most nearly
                # along the street anchors it (St James Road's kerbside path lies 33 degrees off the street as mapped,
                # and the nearest link along the street was a scrap on an island across it)
                ok = (d <= SIDE_M) & ((net.mid[cand] - q) @ side > 0) & (net.kind[cand] != N.K['crossing'])
                if not ok.any(): s.way += f'; no walking link on its side within {SIDE_M:.0f} m'; s.dist = np.inf; continue
                k = np.nonzero(ok)[0]; j = int(k[np.lexsort((net.id[cand[k]], d[k], -np.round(np.abs(bear[k] @ u0), 3)))[0]])
                s.dist = float(d[j])
            par = np.abs((bear * bear[j]).sum(1)) > 0.9
            width = (25.0 if side is None else SIDE_M) if s.mode == 'walk' else 15.0          # a side named: its footway alone
            pick = cand[(d <= width) & par]
            if s.mode == 'walk': pick = pick[net.kind[pick] != N.K['crossing']]
            if side is not None: pick = pick[(net.mid[pick] - q) @ side > 0]          # the side of the street it names
            s.links = [(i, 1.0) for i in one_piece(net, pick, p, bear[j])] or [(int(cand[j]), 1.0)]
        elif s.mode == 'walk':
            # one side of the street: one piece of each walking line parallel to the nearest and within SIDE_M of the point,
            # of the nearest's kind of way (a carriageway only where the nearest is one). The network can hold
            # two alignments of one footway (a mapped path beside an inferred footpath), and the routes keep to one of them
            par = np.abs((bear * bear[j]).sum(1)) > 0.9
            street, crossing = net.kind[cand] == N.K['street'], net.kind[cand] == N.K['crossing']
            same = (street == street[j]) & (crossing == crossing[j])
            pick = cand[(d <= SIDE_M) & par & same]
            s.links = [(i, 1.0) for i in one_piece(net, pick, p, bear[j])] or [(int(cand[j]), 1.0)]
        else:
            s.links = [(int(cand[j]), 1.0)]
    walked_crossings(net, sites, grid, kd, reach)
    kept_sections(net, sites, grid, kd, ways)
    seconds(sites)
    return carriers(sections(net, sites, grid, on_route['ride'], streets), graphs)


def walked_crossings(net, sites, grid, kd, reach):
    """Each riding count on a crossing left with no link whose nearest crossing within `reach` of its point is not ridden
    (walked, or a rider's bicycle pushed) says so (WALKED_WHY). A count with a link keeps it."""
    for s in sites:
        if s.mode != 'ride' or getattr(s, 'on', None) != 'crossing' or s.links: continue
        p = np.array(grid.fwd(s.lon, s.lat), float)
        near = np.array(kd.query_ball_point(p, 300.0), int)
        if len(near): near = near[(net.kind[near] == N.K['crossing']) & net.walk[near] & ~net.tunnel[near]]
        if not len(near): continue
        d = _seg_dist(net, near, p)[0]; k = int(np.lexsort((net.id[near], d))[0]); j = int(near[k])
        if d[k] > reach or net.ride[j]: continue
        s.none = WALKED_WHY
        s.way = (f'{s.way}; ' if s.way else '') + f'{WALKED_WHY} (link {net.ref(j)}, {float(d[k]):.1f} m)'


def seconds(sites):
    """Each count the file names a second count (count-sections.json's `secondCounts`) kept out with no link
    (SECOND_WHY), so that the count it names (`of`) takes the link alone."""
    for s in sites:
        x = getattr(s, 'second', None)
        if x is None: continue
        s.links = []; s.kept = SECOND_WHY; s.none = None; s.dist = np.inf; s.way = f"kept out: a second count of {x['of']}"


def kept_sections(net, sites, grid, kd=None, ways=None):
    """Each site with kept sections (count-sections.json) set against them in place of what the rules gave: for each
    section, of the walking links lying along its OpenStreetMap way (`ways`: {way: (line, bridge, tunnel)}) on its level,
    the one whose drawn line passes nearest its point, within KEPT_M, a tunnel's or a spur's alike (the sections are
    judged); none found, or the way not in the extract, and the site has no link, the section named in its `way`. A site
    whose sections are none is kept out (KEPT_WHY). Each section's look (`s.kept_look`): the link taken, and every other
    walking link within NEAR_ANOTHER_M of its point."""
    import shapely
    kd = kd if kd is not None else cKDTree(net.mid.astype(np.float64)); ways = ways or {}
    bridge = (net.d[:, 1] & N.BRIDGE) > 0
    for s in sites:
        K = getattr(s, 'sections', None)
        if K is None: continue
        s.kept = None; s.none = None; s.links = []; s.kept_look = []
        if not K['sections']: s.kept = KEPT_WHY; s.way = f"kept: {K['reason']}"; continue
        got, lost = [], []
        for x in K['sections']:
            q = np.array(grid.fwd(*x['point']), float); look = {'way': int(x['way']), 'link': None}; s.kept_look.append(look)
            near = np.array(kd.query_ball_point(q, 300.0), int); near = near[net.walk[near]] if len(near) else near
            dd = _seg_dist(net, near, q)[0] if len(near) else np.zeros(0)
            w = ways.get(int(x['way']))
            if w is None: look['found'] = False; lost.append(f"{x['way']} (not in the extract)"); continue
            line, on_bridge, in_tunnel = w; look['found'] = True; wl = shapely.LineString(line)
            along = np.array([bool(net.tunnel[i]) == in_tunnel and bool(bridge[i]) == on_bridge
                              and shapely.distance(wl, shapely.points(net.line(i).astype(np.float64))).max() <= WAY_M for i in near], bool)
            ok = along & (dd <= KEPT_M); taken = -1
            if ok.any():
                k = np.nonzero(ok)[0]; taken = int(near[k[np.lexsort((net.id[near[k]], dd[k]))[0]]]); got.append(taken)
                look.update(link=net.ref(taken), metres=round(float(dd[near == taken][0]), 2))
            else: lost.append(str(x['way']))
            look['others'] = [{'link': net.ref(int(near[m])), 'metres': round(float(dd[m]), 2), 'alongTheWay': bool(along[m])}
                              for m in np.argsort(dd, kind='stable') if dd[m] <= NEAR_ANOTHER_M and int(near[m]) != taken]
        if lost: s.way = f"its kept sections; none within {KEPT_M:.0f} m of the point along OpenStreetMap way {', '.join(lost)}"; continue
        s.links = [(i, 1.0) for i in sorted(set(got))]; s.way = 'its kept section' + ('s' if len(s.links) > 1 else '') + ' (count-sections.json)'
        p = np.array(grid.fwd(s.lon, s.lat), float); s.dist = float(_seg_dist(net, [i for i, _ in s.links], p)[0].min())


def sections_or_stop(city, sites, root=N.ROOT):
    """Stop the run, before anything is laid or written, where a kept section cannot be set (the orchestrator's mend 3 on
    the review of round twelve): the bake's layers (`.geo/<city>/osm/layers.pkl`), which hold the sections' ways, not on
    disk, or a section's way not among them, or found with no walking link along it within KEPT_M of its point (mend 4 of
    round fourteen). A run went on writing with those counts dropped. Names the sections."""
    named = [s for s in sites if getattr(s, 'sections', None) and s.sections['sections']]
    if not named: return
    path = os.path.join(root, '.geo', city, 'osm', 'layers.pkl')
    if not os.path.exists(path):
        raise SystemExit(f"{city}: the kept sections' ways are read from {path}, which is not on disk; the sections: "
                         + '; '.join(f"{s.name} ({s.id}, way {', '.join(str(x['way']) for x in s.sections['sections'])})" for s in named))
    lost = [(s, look['way']) for s in named for look in (getattr(s, 'kept_look', None) or []) if not look.get('found', True)]
    if lost: raise SystemExit(f"{city}: the bake's extract lacks the ways of kept sections: " + '; '.join(f'{s.name} ({s.id}, way {w})' for s, w in lost))
    far = [(s, look['way']) for s in named for look in (getattr(s, 'kept_look', None) or []) if look.get('found', True) and look.get('link') is None]
    if far: raise SystemExit(f"{city}: kept sections with no walking link along its way within {KEPT_M:g} m of its point: "
                             + '; '.join(f'{s.name} ({s.id}, way {w})' for s, w in far))


def kept_look(sites):
    """For the report: every kept section whose point lies within NEAR_ANOTHER_M of another walking link, and every one whose
    way the bake's extract lacks."""
    out = {'sections': 0, 'within': NEAR_ANOTHER_M, 'nearAnother': [], 'wayNotFound': []}
    for s in sites:
        for look in getattr(s, 'kept_look', None) or []:
            out['sections'] += 1; row = {'id': s.id, 'name': s.name} | look
            if not look.get('found', True): out['wayNotFound'].append(row)
            elif look.get('others'): out['nearAnother'].append(row)
    return out


def carriers(sites, graphs=None):
    """A count on one twin set against both (the orchestrator, 9 December 2026): of a piece drawn twice the graph routes the
    pair's walkers (or riders) along one twin (`assign.Graph.carried_by`), so each link of a count that the graph merged
    into its twin gives way to the twin that carries, once, at the greater of the two weights where the count held both."""
    for s in sites:
        G = (graphs or {}).get(s.mode); cb = getattr(G, 'carried_by', None)
        if cb is None or not s.links: continue
        out = {}
        for i, w in s.links:
            j = int(cb[i]) if cb[i] >= 0 else int(i); out[j] = max(out.get(j, 0.0), w)
        s.links = list(out.items())
    return sites


RING_M = 30.0       # metres: a junction's arms are the riding links that cross a ring of this radius round its point
ACROSS_WHY = 'counts across the link it stands on'
SHARED_WHY = 'shares its link with another count, and is not one of its two halves'
SIDES = re.compile(r'\b(lhs|rhs|left|right)\b', re.I)


def shared(sites, skip=lambda s: False):
    """Sites of one mode that share a link (the review of c82caf4, finding 4: count lines of one camera 2 to 15 m apart,
    which the nearest link cannot tell apart; 46 of Melbourne's 227 walking sites and 53 of its 186 riding sites shared a
    link with another, Swanston Street's path LHS, 28,167 a day, and RHS, 17,437, one footpath, and six of the Shrine's
    paths one link). No link is corrected by two counts as if each were the whole: two sites of one source and period
    whose names differ only in their side (LHS and RHS, left and right) are its two halves, and are summed into one site;
    any other site sharing a link is kept out of the fit, the test and the correction (SHARED_WHY). Junctions' arms, and
    sites `skip` names (already out), are left aside. Returns the sites, the halves merged."""
    use = [k for k, s in enumerate(sites) if s.links and not getattr(s, 'junction', False) and not skip(s)]
    up = {k: k for k in use}
    def root(k):
        while up[k] != k: up[k] = up[up[k]]; k = up[k]
        return k
    owner = {}
    for k in use:
        for i, _ in sites[k].links:
            o = owner.setdefault((sites[k].mode, int(i)), k)
            if o != k: up[root(k)] = root(o)
    groups = {}
    for k in use: groups.setdefault(root(k), []).append(k)
    gone = set()
    stem = lambda s: re.sub(r'[\s,]+', ' ', SIDES.sub('', s.name or '')).strip().lower()
    for g in groups.values():
        if len(g) < 2: continue
        ms = [sites[k] for k in sorted(g)]
        sides = [SIDES.search(m.name or '') for m in ms]
        if (len(ms) == 2 and all(sides) and sides[0].group(1).lower() != sides[1].group(1).lower() and ms[0].src == ms[1].src
                and ms[0].period == ms[1].period and stem(ms[0]) == stem(ms[1])):
            a, b = ms
            a.name = f"{a.name.rsplit(',', 1)[0].strip()}, 2 count lines ({sides[0].group(1)}, {sides[1].group(1)})" if ',' in a.name else f'{a.name} and {b.name}'
            a.id = f'{a.id}+{b.id}'
            for f in ('wd', 'sa', 'su'): setattr(a, f, np.sum([getattr(a, f), getattr(b, f)], axis=0))
            a.we = None if a.we is None or b.we is None else a.we + b.we
            a.days = [min(x, y) for x, y in zip(a.days, b.days)]; a.members = [a.id]
            a.links = sorted(set(a.links) | set(b.links)); a.dist = min(a.dist, b.dist)
            gone.add(sorted(g)[1])
        else:
            for m in ms: m.kept = SHARED_WHY
    return [s for k, s in enumerate(sites) if k not in gone]


def arms(net, links, p, R=RING_M):
    """A junction's arms: each link whose line crosses the ring of radius R round p, weighing a half for each time it does,
    since a rider through the junction crosses the ring twice, into it and out. However the network cuts the junction (its
    ways meeting at one node, split short of it or beyond the ring, or one way running through without a node), each
    rider is counted once. Returns [(link, weight)]."""
    out = []
    for i in links:
        L = net.line(int(i)).astype(np.float64) - p
        a, b = L[:-1], L[1:]; v = b - a
        A = (v * v).sum(1); B = 2 * (a * v).sum(1); C = (a * a).sum(1) - R * R
        disc = B * B - 4 * A * C; ok = (A > 0) & (disc > 0)
        sq = np.sqrt(np.where(ok, disc, 0.0))
        n = 0
        for t in ((-B - sq) / np.where(ok, 2 * A, 1.0), (-B + sq) / np.where(ok, 2 * A, 1.0)):
            n += int((ok & (t >= 0) & (t < 1)).sum())
        if n: out.append((int(i), 0.5 * n))
    return out


SIDE_M = 8.0        # metres: a walking counter's links, those along its side of the street within this of its point
SECTION_M = 30.0    # metres: count lines of one street this near one another, counted in one period, are one cross-section
ACROSS_M = 15.0     # metres: the riding links across a street, parallel to it, within this of a line's point
PART = {'street': 'road', 'lane': 'lane', 'cycleway': 'lane path', 'shared': 'path', 'path': 'path', 'footpath': 'path', 'track': 'path', 'mall': 'path'}
ON_PART = {'road': 'road', 'cycle lane': 'lane', 'bike lane': 'lane', 'path': 'path', 'bike path': 'path'}


def _street(name): return name.split(',')[0].strip().lower()


def sections(net, sites, grid, ride_ok=None, streets=None):
    """The City of Melbourne's riding count lines as cross-sections of a street (the fault found on 8 December: a line counts
    one part of a street, the road or its bicycle lane or its path, while the network carries a street's riders on whichever
    of its parallel links they route by, so a line alone set against one link compared unlike things). Lines on the same
    street within SECTION_M of one another, counted in the same period, are summed into one site; its links are, for each of
    its lines, one piece of each riding line parallel to the street within ACROSS_M of it (`one_piece`). A section whose lines leave a part of the street
    uncounted that the network has a link for (the road counted but not the separated lane beside it) is marked `part` and
    kept out of the fit and the test alike. Crossing lines and lines `on` other stay as they were."""
    lines = [k for k, s in enumerate(sites) if s.mode == 'ride' and s.src == 'com-transport-activity-counts' and s.on in ON_PART]
    if not lines: return sites
    xy = np.array([grid.fwd(sites[k].lon, sites[k].lat) for k in lines], float)
    group = list(range(len(lines)))
    def root(a):
        while group[a] != a: group[a] = group[group[a]]; a = group[a]
        return a
    for a in range(len(lines)):
        for b in range(a + 1, len(lines)):
            sa, sb = sites[lines[a]], sites[lines[b]]
            if np.hypot(*(xy[a] - xy[b])) <= SECTION_M and _street(sa.name) == _street(sb.name) and sa.period == sb.period:
                group[root(b)] = root(a)
    kd = cKDTree(net.mid.astype(np.float64)); out = [s for k, s in enumerate(sites) if k not in set(lines)]
    for g in sorted(set(root(a) for a in range(len(lines)))):
        members = [a for a in range(len(lines)) if root(a) == g]; ms = [sites[lines[a]] for a in members]
        links = set(); ways = []
        for a, s in zip(members, ms):
            cand = np.array(kd.query_ball_point(xy[a], 120.0), int)
            ok = net.ride if ride_ok is None else ride_ok
            cand = cand[ok[cand] & ~net.tunnel[cand]] if len(cand) else cand
            if not len(cand): continue
            d, bear = _seg_dist(net, cand, xy[a])
            u0, cos0, s.way, _, _ = Wy.way(s, xy[a], streets)
            _, j = _along(bear, d, net.id[cand], u0, cos0, 40.0)
            if j is None:
                if u0 is not None: s.way += '; no link of its kind runs that way within 40 m, so its nearest link'
                _, j = _along(bear, d, net.id[cand], None, None)
            if d[j] > 40.0: continue
            par = np.abs((bear * bear[j]).sum(1)) > 0.9
            ok = (d <= ACROSS_M) & par & (net.kind[cand] != N.K['crossing'])
            # as a site matched alone: where no line passes the point (a line drawn just past a path's end), its nearest piece
            got = one_piece(net, cand[ok], xy[a], bear[j])
            if not got and ok.any(): k = np.nonzero(ok)[0]; got = [int(cand[k[np.lexsort((net.id[cand[k]], d[k]))[0]]])]
            links |= set(got); ways.append(bear[j])
        if len(ms) > 1 and links:
            # one piece of each line for the section, not one for each of its count lines: lines a few metres apart along
            # the street took pieces in series of one line (8 of 52 sections, the review of c82caf4)
            links = set(one_piece(net, sorted(links), xy[members].mean(0), ways[0], keep_short=True))
        s0 = ms[0]
        if len(ms) > 1:
            s0.name = f"{s0.name.split(',')[0].strip()}, {len(ms)} count lines ({', '.join(m.on for m in ms)})"
            s0.id = '+'.join(m.id for m in ms)
            for k in ('wd', 'sa', 'su'):
                setattr(s0, k, np.sum([getattr(m, k) for m in ms], axis=0))      # NaN where any line was not counted
            s0.days = [min(m.days[i] for m in ms) for i in range(3)]
            s0.members = [m.id for m in ms]
        s0.links = [(i, 1.0) for i in sorted(links)]
        s0.dist = min(m.dist for m in ms)
        counted = set(p for m in ms for p in ON_PART[m.on].split())
        s0.part = any(not (set(PART.get(N.KINDS[net.kind[i]], 'path').split()) & counted) for i in links)
        out.append(s0)
    return out


def unmatched(sites):
    """The sites matched to no link, for the report: id, name, source, mode, how far the nearest link of a kind they
    could count lay (None where there was none within 300 m, or where the site's own line or kept section decided), and
    why where the rules say (a count line whose own line crosses no link it may count; a count no walking link carries)."""
    return [{'id': s.id, 'name': s.name, 'src': s.src, 'mode': s.mode, 'metres': round(float(s.dist), 1) if np.isfinite(s.dist) else None}
            | ({'why': w} if (w := getattr(s, 'none', None) or getattr(s, 'kept', None)) else {})
            for s in sites if not s.links]


def value(s, loads, col):
    """A site's model value: the sum over its links of a load column (both ways)."""
    return sum(w * float(loads[i, col]) for i, w in s.links)
