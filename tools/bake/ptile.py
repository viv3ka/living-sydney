"""The `p` tile: every link of the walking and riding network whose midpoint lies in one square kilometre, beside the ground
tile `g` (docs/ACTIVE_TRAVEL_PLAN.md, "The contract"). The page reads it with shared/movement/ptile.ts; both are tested on
tests/fixtures/movement/ (made by tools/bake/ptile_fixture.py).

A tile is written and read through the bake's codec (codec.py, LBT2): seven sections in the codec's types, and an eighth, f,
that a tile may hold (12 December 2026, city17).

  v  int16 x 4   every link's vertices in order: east, height and south in sixteenths of a metre from the tile's origin (its
                 centre, as for g and b tiles: tx*1000+500 east, ty*1000+500 north), and the distance along the link in
                 quarter metres (along the line in three dimensions, so up a flight of steps it is the walk, not the plan)
  n  uint16      the number of vertices of each link (two or more)
  d  uint8 x 8   each link's attributes:
                   0  kind, an index into KINDS (1 to 10; 0 is never written)
                   1  bits: 0 walking allowed, 1 riding allowed, 2 one way for riders (along the link's own direction),
                      3 lit, 4 sealed, 5 bridge, 6 tunnel, 7 riders walk their bicycles here (set
                      only with 0 and 1: a reader that ignores it sees a link riders may use)
                   2  bits 0-1 mapped (2 its own way in OpenStreetMap, 1 from a tag on the street, 0 inferred by the bake),
                      bits 2-3 crossing (an index into CROSSINGS), bits 4-5 the side of the carriageway it is beside (an index
                      into SIDES); bit 6 covered at the street (10 December 2026: a link of a way under a building or a
                      roof at the street, a building's passage or a way tagged covered or indoor, never with bit 6 of byte 1;
                      a reader that ignores it sees a link at the street, and `unpack` gives `covered` only where it is set,
                      as the page's decoder does not read it yet); bit 7 inside a station's fare gates (11 December 2026: a
                      link on a train station's paid side, behind its gates where the map's gates close it, else on its
                      platform's own walked ways; a routed walk crosses no such link; never with bit 1 of byte 1, so a riding
                      link never carries it; a reader that ignores it sees a walking link as before, and `unpack` gives `paid`
                      only where it is set)
                   3  the class of the carriageway it is beside plus one (osm_extract.ROAD: 0 motorway to 9 track), 0 if none
                   4  width in quarter metres, 255 for 63.75 m or more, 0 unknown
                   5  grade in whole per cent, signed along the link's own direction (int8, -127 to 127)
                   6  bits 0-1 what the node at the start is, bits 2-3 at the end (an index into NODES); 4-7 are 0.
                      A node city/stations.json lists is marked too, with its entry's kind, unless it had a mark
                   7  0
  e  uint32 x 2  the keys of the nodes at its start and end, the same in every tile that meets there
  u  uint32      its id, which stays the same between bakes while OpenStreetMap's way does
  w  uint8 x 4   the typical week for walking: volume, class, tide, basis and source (below)
  r  uint8 x 4   the same for riding
  f  uint8 x 4   each link's walkability features (docs/active-travel/walkability-features.md), where the bake read them
                 (every link of the tile, or the tile holds no f; a reader that knows no f ignores it):
                   0  set-back: how far the link lies from the kerb of the road beside, in half metres, 0 to 127 m (254);
                      255 for no road within 127 m
                   1  bits 0-3 that road's class plus one (osm_extract.ROAD: 0 motorway to 5 residential and living streets,
                      6 service), 0 for none; bits 4-7 its speed limit, an index into SPEEDS (0 unknown)
                   2  bits 0-2 what lies on the link's left, bits 3-5 on its right, each an index into FRONTS (0 nothing
                      read within 25 m); bits 6-7 its surface, an index into SURFACES (0 unknown: an inferred link's, or
                      untagged)
                   3  bits 0-3 canopy, the share of the link under a tree's crown in fifteenths; bits 4-6 the road beside's
                      lanes, 1 to 7, 0 unknown; bit 7 the canopy was read from the city's own trees (an inventory or a
                      survey from the air), not trees the bake placed

Volume v is 2^(v/14) - 1 people passing in both directions on an average weekday of the year (0 none, 255 about 300,000; one
step is 5%). Class indexes movement.json's classes (0 none). Tide is the share heading along the link between 6 and 10 am on a
weekday, 0 to 255, 128 even. The last byte holds the basis in bits 0-1 (BASES) and an index into movement.json's sources in
bits 2-7.

Keys and ids are below 2**31 (KEY_LIMIT): the codec writes a uint32 section as deltas between neighbours, and a delta of
2**31 or more does not survive it (tests/test_ptile.py shows it). The contract keeps the codec as it is (its amendments of
7 December 2026), so keys and ids are 31-bit hashes, and across a city those collide in the hundreds. Hence two rules:

  - Two link ends are one node only when their keys are equal AND their end vertices are the same point, in all three
    coordinates (`same_node`). The bake snaps the ends of links that meet to one point; equal keys at different points are
    two nodes whose hashes collided.
  - An id need only be unique within its tile (`sections` refuses one twice): a link is known by its tile and its id
    together.

A tile with no link is not written. The letters p, a and i are not used as sections: in every other tile they are a mesh's.
"""
import gzip, json, math, os, struct
import numpy as np
import codec

KINDS = (None, 'footpath', 'path', 'shared', 'cycleway', 'lane', 'street', 'mall', 'steps', 'crossing', 'track')
CROSSINGS = (None, 'signalised', 'marked', 'unmarked')
SIDES = (None, 'left', 'right')
NODES = (None, 'station', 'stop', 'wharf')
BASES = ('representative', 'estimated', 'tied', 'observed')   # tied: estimated and tied to a count
BESIDE_KINDS = ('footpath', 'lane', 'street')                  # the kinds that may say what carriageway they are beside
TILE, Q, QA = 1000, 16, 4                                      # tile size; sixteenths of a metre; quarter metres along
MAX_LENGTH = 500.0                                             # metres, along the line
KEY_LIMIT = 1 << 31
SECTIONS = ('v', 'n', 'd', 'e', 'u', 'w', 'r', 'f')
SPEEDS = (None, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110)              # km/h
FRONTS = (None, 'road', 'green', 'bush', 'water', 'shops', 'building', 'blank')
SURFACES = (None, 'paved', 'gravel', 'ground')


def origin(tx, ty):
    """The tile's origin in the map's frame, (east, south) in metres: its centre."""
    return tx * TILE + TILE / 2, -(ty * TILE + TILE / 2)


def along(line):
    """Distance along a line of (east, height, south) points, in three dimensions."""
    p = np.asarray(line, 'f8')[:, :3]
    return np.concatenate([[0.0], np.cumsum(np.sqrt((np.diff(p, axis=0) ** 2).sum(1)))])


def midpoint(line):
    """The point halfway along a line, (east, height, south)."""
    p = np.asarray(line, 'f8')[:, :3]; a = along(p); h = a[-1] / 2; i = min(int(np.searchsorted(a, h, 'right')) - 1, len(p) - 2)
    t = 0.0 if a[i + 1] == a[i] else (h - a[i]) / (a[i + 1] - a[i]); return p[i] + t * (p[i + 1] - p[i])


def tile_of(line):
    """The tile that holds a line's midpoint: (tx, ty), ty counting north as the tile files do."""
    e, _, s = midpoint(line); return int(math.floor(e / TILE)), int(math.floor(-s / TILE))


def grade(line):
    """Mean grade in per cent from the first point to the last, over the distance on the ground."""
    p = np.asarray(line, 'f8'); run = np.sqrt((np.diff(p[:, [0, 2]], axis=0) ** 2).sum(1)).sum()
    return 0.0 if run == 0 else (p[-1, 1] - p[0, 1]) / run * 100


def volume_code(people):
    """The byte for a volume of people a weekday: round(14 * log2(1 + people)), 0 to 255."""
    return int(min(255, max(0, round(14 * math.log2(1 + max(0.0, people))))))


def people(code):
    """People a weekday for a volume byte."""
    return 2 ** (code / 14) - 1


def _week(w):
    if not 0 <= w['source'] < 64: raise ValueError(f"source {w['source']} is not 0 to 63")
    for k in ('volume', 'class', 'tide'):
        if not 0 <= w[k] <= 255: raise ValueError(f'{k} {w[k]} is not a byte')
    return [w['volume'], w['class'], w['tide'], BASES.index(w['basis']) | (w['source'] << 2)]


def _features(f):
    """The four bytes of section f for a link's features: a dict with setback (metres or None), road (class or None), speed
    (km/h, one of SPEEDS, or None), left and right (FRONTS), surface (SURFACES), canopy (0 to 1), lanes (1 to 7 or None) and
    own (whether the canopy was read from the city's own trees)."""
    sb = f.get('setback'); road = f.get('road'); sp = f.get('speed'); ln = f.get('lanes'); c = float(f.get('canopy') or 0.0)
    if sb is not None and sb < 0: raise ValueError(f'set-back {sb}')
    if road is not None and not 0 <= road <= 14: raise ValueError(f'road class {road}')
    if sp not in SPEEDS: raise ValueError(f'speed {sp!r} is not one of SPEEDS')
    if ln is not None and not 1 <= ln <= 7: raise ValueError(f'lanes {ln}')
    if not 0 <= c <= 1: raise ValueError(f'canopy {c}')
    for k in ('left', 'right'):
        if f.get(k) not in FRONTS: raise ValueError(f'{k} {f.get(k)!r} is not one of FRONTS')
    if f.get('surface') not in SURFACES: raise ValueError(f"surface {f.get('surface')!r}")
    return [255 if sb is None or sb > 127 else min(254, int(round(sb * 2))),
            (0 if road is None else road + 1) | (SPEEDS.index(sp) << 4),
            FRONTS.index(f.get('left')) | (FRONTS.index(f.get('right')) << 3) | (SURFACES.index(f.get('surface')) << 6),
            int(round(c * 15)) | ((ln or 0) << 4) | (128 if f.get('own') else 0)]


def features_of(x):
    """A link's features from its four bytes of section f: the inverse of `_features` (set-back to the half metre, canopy
    to the fifteenth)."""
    x = [int(v) for v in x]
    return {'setback': None if x[0] == 255 else x[0] / 2, 'road': None if x[1] & 15 == 0 else (x[1] & 15) - 1,
            'speed': SPEEDS[x[1] >> 4] if x[1] >> 4 < len(SPEEDS) else None, 'left': FRONTS[x[2] & 7], 'right': FRONTS[x[2] >> 3 & 7],
            'surface': SURFACES[x[2] >> 6], 'canopy': (x[3] & 15) / 15, 'lanes': (x[3] >> 4 & 7) or None, 'own': bool(x[3] >> 7)}


def _attrs(k):
    kind = k['kind']
    if kind not in KINDS[1:]: raise ValueError(f'unknown kind {kind!r}')
    if k['mapped'] not in (0, 1, 2): raise ValueError(f"mapped is 0, 1 or 2, not {k['mapped']!r}")
    cr = k.get('crossing')
    if (kind == 'crossing') != (cr is not None): raise ValueError('a crossing says what kind of crossing it is, and only a crossing does')
    b = k.get('beside')
    if b is not None and kind not in BESIDE_KINDS: raise ValueError(f'only a {", ".join(BESIDE_KINDS)} is beside a carriageway, not a {kind}')
    if b is not None and not 0 <= b['class'] <= 254: raise ValueError(f"carriageway class {b['class']}")
    flags = sum(1 << i for i, f in enumerate(('walk', 'ride', 'oneway', 'lit', 'sealed', 'bridge', 'tunnel', 'push')) if k.get(f))
    if not k.get('walk') and not k.get('ride'): raise ValueError('a link nobody may use')
    if k.get('push') and not (k.get('walk') and k.get('ride')): raise ValueError('riders walk their bicycles only where both walking and riding are allowed')
    if k.get('covered') and k.get('tunnel'): raise ValueError('a link below the street is not covered at it')
    if k.get('paid') and (k.get('ride') or not k.get('walk')): raise ValueError("a link on a station's paid side is a walking link no one rides")
    w = k.get('width'); w = 0 if w is None else max(1, min(255, round(w * QA)))
    g = k.get('grade'); g = grade(k['line']) if g is None else g; g = int(max(-127, min(127, round(g))))
    ends = k.get('nodes') or (None, None)
    return [KINDS.index(kind), flags,
            k['mapped'] | (CROSSINGS.index(cr) << 2) | ((SIDES.index(b['side']) if b else 0) << 4) | (64 if k.get('covered') else 0)
            | (128 if k.get('paid') else 0),
            b['class'] + 1 if b else 0, w, g & 255, NODES.index(ends[0]) | (NODES.index(ends[1]) << 2), 0]


def sections(tx, ty, links):
    """The sections of a p tile for a list of links (see the module's docstring for a link's fields), checked against the
    contract: a link is in the tile that holds its midpoint, at most 500 m long, keyed below 2**31."""
    if not links: raise ValueError('a tile with no link is not written')
    ox, os_ = origin(tx, ty); V, N, D, E, U, W, R, F = [], [], [], [], [], [], [], []
    for k in links:
        p = np.asarray(k['line'], 'f8')
        if p.ndim != 2 or len(p) < 2 or p.shape[1] not in (3, 4): raise ValueError(f"link {k.get('id')}: a line is two or more (east, height, south) points")
        a = p[:, 3] if p.shape[1] == 4 else along(p)
        if a[-1] > MAX_LENGTH + 1 / QA: raise ValueError(f"link {k['id']} is {a[-1]:.1f} m long; at most {MAX_LENGTH:.0f}")
        if tile_of(p) != (tx, ty): raise ValueError(f"link {k['id']}'s midpoint is in tile {tile_of(p)}, not {(tx, ty)}")
        q = np.column_stack([np.round((p[:, 0] - ox) * Q), np.round(p[:, 1] * Q), np.round((p[:, 2] - os_) * Q), np.round(a * QA)])
        if np.abs(q).max() > 32767: raise ValueError(f"link {k['id']} reaches beyond what int16 holds from the tile's origin")
        for v in (k['id'], *k['ends']):
            if not 0 <= v < KEY_LIMIT: raise ValueError(f'key or id {v} is not 0 to 2**31 - 1: the codec cannot carry it')
        if k['id'] in U: raise ValueError(f"id {k['id']} twice in tile {tx}_{ty}: an id is unique within its tile")
        V.append(q); N.append(len(p)); D.append(_attrs(k)); E.append(k['ends']); U.append(k['id'])
        W.append(k.get('walkWeek')); R.append(k.get('rideWeek')); F.append(k.get('features'))
    week = lambda L, m: None if all(x is None for x in L) else np.array([_week(x) for x in L], 'u1') if all(x is not None for x in L) else _mixed(m)
    return {'v': np.concatenate(V).astype('<i2'), 'n': np.array(N, '<u2'), 'd': np.array(D, 'u1'), 'e': np.array(E, '<u4'), 'u': np.array(U, '<u4'),
            'w': week(W, 'walking'), 'r': week(R, 'riding'),
            'f': None if all(x is None for x in F) else np.array([_features(x) for x in F], 'u1') if all(x is not None for x in F) else _mixed_f()}


def _mixed(m): raise ValueError(f'every link has a week for {m}, or none does')
def _mixed_f(): raise ValueError('every link has its features, or none does')


def pack(path, tx, ty, links):
    """Write the p tile for tile (tx, ty) to `path` + '.gz' through the codec, as the bake writes every tile."""
    codec.write(path, {}, sections(tx, ty, links))


def read(path):
    """Read an LBT2 tile: (head, sections). The inverse of codec.enc for every type it writes (i2, u1, u2, u4), with each
    section shaped (rows, width) where its width is more than one."""
    b = gzip.open(path).read() if path.endswith('.gz') else open(path, 'rb').read()
    if b[:4] != b'LBT2': raise ValueError(f'{path}: not an LBT2 tile')
    n = struct.unpack_from('<I', b, 4)[0]; h = json.loads(b[8:8 + n]); o = 8 + n; s = {}
    for k, (off, cnt, t, w) in h.pop('s').items():
        rows, p = cnt // w, o + off
        if t == 'i2':
            cols = []
            for j in range(w):
                z = np.frombuffer(b, 'u1', rows, p + 2 * j * rows).astype('i8') | (np.frombuffer(b, 'u1', rows, p + 2 * j * rows + rows).astype('i8') << 8)
                cols.append((np.cumsum((z >> 1) ^ -(z & 1)) & 0xffff).astype('u2').view('i2'))
            a = np.column_stack(cols) if w > 1 else cols[0]
        elif t == 'u1':
            a = (np.cumsum(np.frombuffer(b, 'u1', cnt, p).reshape(w, rows).astype('i8'), axis=1) & 255).astype('u1').T
            a = a.reshape(-1) if w == 1 else np.ascontiguousarray(a)
        elif t in ('u2', 'u4'):
            nb = int(t[1]); z = sum(np.frombuffer(b, 'u1', cnt, p + i * cnt).astype('i8') << (8 * i) for i in range(nb))
            a = (np.cumsum((z >> 1) ^ -(z & 1)) & ((1 << (8 * nb)) - 1)).astype('<' + t)
            if w > 1: a = a.reshape(rows, w)
        else: raise ValueError(f'{path}: section {k} has type {t}, which the codec does not write')
        s[k] = a
    return h, s


def links(s, tx, ty):
    """The links of a p tile's sections, as dicts with the fields `sections` takes, in metres in the map's frame."""
    ox, os_ = origin(tx, ty); v, n, d, e, u = s['v'], s['n'], s['d'], s['e'], s['u']
    if not (len(n) == len(d) == len(e) == len(u)) or int(n.sum()) != len(v): raise ValueError('sections of different lengths')
    if s.get('f') is not None and len(s['f']) != len(n): raise ValueError('section f is not one row a link')
    out, at = [], 0
    for i in range(len(n)):
        q = v[at:at + int(n[i])].astype('f8'); at += int(n[i]); a = d[i]
        if not 1 <= a[0] < len(KINDS): raise ValueError(f'link {i}: kind {a[0]}')
        f = lambda bit: bool(a[1] >> bit & 1)
        L = {'id': int(u[i]), 'kind': KINDS[a[0]], 'walk': f(0), 'ride': f(1), 'oneway': f(2), 'mapped': int(a[2] & 3),
             'width': None if a[4] == 0 else int(a[4]) / QA, 'grade': int(a[5]) - 256 if a[5] > 127 else int(a[5]), 'lit': f(3), 'sealed': f(4),
             'bridge': f(5), 'tunnel': f(6), 'push': f(7),
             'beside': None if a[3] == 0 else {'class': int(a[3]) - 1, 'side': SIDES[a[2] >> 4 & 3]},
             'crossing': CROSSINGS[a[2] >> 2 & 3], 'ends': [int(e[i, 0]), int(e[i, 1])],
             'nodes': [NODES[a[6] & 3], NODES[a[6] >> 2 & 3]],
             'line': [[ox + r[0] / Q, r[1] / Q, os_ + r[2] / Q, r[3] / QA] for r in q.tolist()]}
        if a[2] >> 6 & 1: L['covered'] = True   # byte 2's bit 6, given only where set (the module's docstring)
        if a[2] >> 7 & 1: L['paid'] = True      # byte 2's bit 7, the same
        for key, sec in (('walkWeek', 'w'), ('rideWeek', 'r')):
            if s.get(sec) is not None:
                x = s[sec][i]; L[key] = {'volume': int(x[0]), 'class': int(x[1]), 'tide': int(x[2]), 'basis': BASES[x[3] & 3], 'source': int(x[3]) >> 2}
        if s.get('f') is not None: L['features'] = features_of(s['f'][i])
        out.append(L)
    return out


def same_node(a, end_a, b, end_b):
    """Whether end `end_a` (0 the start, 1 the end) of link `a` and end `end_b` of link `b` are one node: the same key and the
    same point, east, height and south. Links as `links` gives them, from one tile or two; the quantised points of tiles whose
    origins are whole metres compare exactly."""
    pa, pb = a['line'][0 if end_a == 0 else -1], b['line'][0 if end_b == 0 else -1]
    return a['ends'][end_a] == b['ends'][end_b] and tuple(pa[:3]) == tuple(pb[:3])


def unpack(path, tx=None, ty=None):
    """The links of the p tile at `path`; the tile's place comes from its name (<tx>_<ty>.bin.gz) unless given."""
    if tx is None: tx, ty = (int(x) for x in os.path.basename(path).split('.')[0].split('_'))
    return links(read(path)[1], tx, ty)
