"""The year each tree of a finished city was planted and how fast its kind grows, for the map's years slider (web/src/engine/era.ts), beside its tiles:

    CITY=melbourne PY tools/years/bake_trees.py      web/public/<id>/city/y/t/, in about a minute; no rebake

A tile's file, LBT1, is the number of trees and then, in the tile's own order, a byte each of: the year planted, since 1787, or 0 for a tree that always
stands; the power of its age that its height goes by, in 200ths (tree_growth.py); and how the year is known:
  4  with its avenue, whose planting is documented: shared/history/<id>.json, "plantings", a box (south, west, north, east), the names its trees begin with, the
     least trunk that is of that planting and not a later one, and the year
  5  dealt from its park's history: shared/history/<id>.json, "parks", an outline and the shares of its trees planted between two years. For the trees no council
     lists, whose heights are the bake's guess and say nothing of their age; the taller are taken as the older. The first outline a tree is in counts
  3  the council's planting year, where the trunk could be that young. The City of Melbourne's 1900 means none, and some of its years are of a later survey
  2  estimated from the council's trunk width, 1 from the height drawn. Half of such ages are within 28% of the council's from a trunk, 38% from a height; those of trees past
     80 years rest on four avenues
  0  always there: a tree in the bush, which stood before the city did, though these trees may not have; or one older than the slider
A tree has the numbers of its genus, else those of all genera together. The councils' files are in .geo/<id>/misc, where the bake left them; a city with no council trees needs none.
"""
import collections, glob, gzip, json, math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [os.path.join(ROOT, 'tools', 'bake')]
import numpy as np
from geo import CITY_ID, LAT0, LON0, M_LAT, M_LON
from compare_city import decode
import slim
CITY = f'{ROOT}/web/public/{CITY_ID}/city'; MISC = f'{ROOT}/.geo/{CITY_ID}/misc'; BASE = 1787
G = json.load(open(f'{HERE}/tree_growth.json'))
HIST = json.load(open(f'{ROOT}/shared/history/{CITY_ID}.json', encoding='utf-8')); FROM = HIST['from']
NOW = int(json.load(open(f'{CITY}/meta.json'))['built'][:4])
WILD = {'Eucalyptus', 'Angophora', 'Allocasuarina', 'Casuarina', 'Banksia', 'Acacia'}     # genera that may have stood here before the city: a council's tree of any other was planted
BUSH, SAME = 1, .25            # the hook's setting (tools/bake/tree_hook.py); metres within which a council's tree is the tile's

def could(trunk, age):
    """Whether a tree `age` years old may have a trunk so wide, in cm: nine in ten of Port Phillip's are under 2 cm a year and 10 over."""
    return trunk <= 10 + 2 * age

def guess(what, genus, size):
    """A tree's likely age from its `trunk` in cm or its `height` in metres."""
    m, c = G[what].get(genus, G[what]['*']); a = math.exp(m * math.log(size) + c); lo, hi, old = G['old']
    return a * (1 + (old - 1) * min(1, max(0, (size - lo) / (hi - lo)))) if what == 'trunk' else a

def planted(genus, height, trunk=None, year=0, before=NOW):
    """(year, how it is known) of a cultivated tree; `year` is the council's, 0 for none, `before` the latest it may be otherwise."""
    if year and (not trunk or could(trunk, NOW - year)): return min(year, NOW - 1), 3
    a = guess('trunk', genus, trunk) if trunk else guess('height', genus, max(height, .5))
    return min(round(NOW - a), year or before, NOW - 1), 2 if trunk else 1

def inside(X, around):
    """Which points, in metres, are within an outline of (latitude, longitude)."""
    P = np.array([((lo - LON0) * M_LON, (la - LAT0) * M_LAT) for la, lo in around]); got = np.zeros(len(X), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if y0 != y1: got ^= ((X[:, 1] > y0) != (X[:, 1] > y1)) & (X[:, 0] < x0 + (X[:, 1] - y0) * (x1 - x0) / (y1 - y0))
    return got

def deal(heights, eras):
    """A planting year for each tree of a park, the tallest the oldest: `eras` are (first year, last, share of the trees), in order, each planted evenly."""
    n = len(heights); at = np.empty(n); at[np.argsort(-np.asarray(heights), kind='stable')] = (np.arange(n) + .5) / max(n, 1)
    share = np.concatenate([[0], np.cumsum([e[2] for e in eras])]); i = np.clip(np.searchsorted(share, at * share[-1], 'right') - 1, 0, len(eras) - 1)
    a, b = np.array([e[:2] for e in eras], float).T; return np.floor(a[i] + (at * share[-1] - share[i]) / (share[i + 1] - share[i]) * (b[i] - a[i] + 1)).astype(int)

def councils():
    """{source id: (tree of its places in metres, trunks, years, latest years)}."""
    from scipy.spatial import cKDTree
    got = collections.defaultdict(list)
    def add(sid, t, before=NOW):
        if t.dbh and t.dbh <= 300 or t.planted: got[sid].append(((t.lon - LON0) * M_LON, (t.lat - LAT0) * M_LAT, t.dbh if t.dbh and t.dbh <= 300 else 0, t.planted, before))
    if CITY_ID == 'melbourne':
        from cities import melbourne_trees as M
        trees, src, *_ = M.read(MISC)
        for t, s in zip(trees, src):
            sid = M.COUNCILS[s][0]; t = t._replace(dbh=None) if sid in M.NO_DBH else t
            add(sid, t, 2004 if sid == 'com-trees' and not t.planted else NOW)        # its years begin in 2005, and the rest say 1900
    elif CITY_ID == 'sydney':
        from cities import sydney_trees as S
        for t in S.read(MISC)[0]: add('cos-trees', t)
    return {k: (cKDTree(np.array(v)[:, :2]), *np.array(v)[:, 2:].T) for k, v in got.items()}

def one(f):
    tx, ty = map(int, os.path.basename(f)[:-7].split('_')); s = slim.whole(*decode(open(f, 'rb').read()), slim.land(CITY), 't', tx, ty)[1]       # in the page's order
    if 't' not in s: return None
    t = s['t'].reshape(-1, 4); n = len(t); q = s['q'].astype(int) if 'q' in s else np.zeros(n, int); k = s['k'] if 'k' in s else np.zeros(n, int); h = t[:, 3] / 10
    X = np.column_stack([t[:, 0] / 16 + tx * 1000 + 500, -t[:, 2] / 16 + ty * 1000 + 500]); trunk, year, before = np.zeros(n), np.zeros(n, int), np.full(n, NOW); met = collections.Counter()
    for sid, (tree, d, y, b) in COUNCILS.items():
        w = np.nonzero(np.isin(q & 1023, [i for i, x in enumerate(T['sources']) if x and x['id'] == sid]))[0]
        if not len(w): continue
        r, i = tree.query(X[w], distance_upper_bound=SAME); ok = r <= SAME; w, i = w[ok], i[ok]; trunk[w], year[w], before[w] = d[i], y[i], b[i]; met[sid] += int(ok.sum())
    ave = np.zeros(n, int)
    for p in HIST.get('plantings', []):
        S, W, N, E = p['box']; ins = (X[:, 0] > (W - LON0) * M_LON) & (X[:, 0] < (E - LON0) * M_LON) & (X[:, 1] > (S - LAT0) * M_LAT) & (X[:, 1] < (N - LAT0) * M_LAT) & (trunk >= p['over'])
        ave[ins & (year == 0) & np.array([NAMES[v].startswith(tuple(p['tree'])) for v in k], bool)] = p['year']
    park, free = np.zeros(n, int), (q & 1023 == 0) & (trunk == 0) & (year == 0)
    for p in HIST.get('parks', []):
        w = np.nonzero(free & inside(X, p['around']))[0]; park[w] = deal(h[w], p['eras']); free[w] = False
    Y, B, K = (np.zeros(n, 'u1') for _ in range(3)); bush = (q >> 14) & 3 == BUSH; at = {}
    for i in range(n):
        g = GENUS[k[i]]; B[i] = RATE.get(g, RATE['*'])
        if park[i]:
            if park[i] > FROM: Y[i], K[i] = min(park[i], NOW - 1) - BASE, 5
            continue
        if bush[i] and not trunk[i] and not year[i]: continue      # a council's own tree there keeps its year
        key = (g, h[i], trunk[i], year[i], before[i]); v = at.get(key)
        if v is None: v = at[key] = planted(g, h[i], trunk[i] or None, int(year[i]), int(before[i]))
        if trunk[i] and g not in WILD: v = max(v[0], HIST['planted']['from']), v[1]
        if ave[i]: v = ave[i], 4
        if v[0] > FROM: Y[i], K[i] = v[0] - BASE, v[1]
    out = f'{CITY}/y/t/{tx}_{ty}.bin.gz'
    with open(out + '.part', 'wb') as w: w.write(gzip.compress(b'LBT1' + struct.pack('<I', n) + Y.tobytes() + B.tobytes() + K.tobytes(), 9, mtime=0))
    os.replace(out + '.part', out); return np.bincount(K, minlength=6), met, os.path.getsize(out), np.bincount(Y[K > 0], minlength=256)

if __name__ == '__main__':
    from multiprocessing import get_context
    from cities.tree_inventory import genus
    fs = glob.glob(f'{CITY}/t/*.bin.gz')
    if not fs or not os.path.exists(f'{CITY}/trees.json'): print('no trees of its own: none dated'); raise SystemExit
    T = json.load(open(f'{CITY}/trees.json', encoding='utf-8')); NAMES = [x['n'] if x else '' for x in T['taxa']]; GENUS = [genus(x['n']) if x else '*' for x in T['taxa']]; RATE = {g: max(1, min(255, round(b * 200))) for g, b in G['b'].items()}
    COUNCILS = councils(); os.makedirs(f'{CITY}/y/t', exist_ok=True); known, met, size, ys = np.zeros(6, int), collections.Counter(), 0, np.zeros(256, int)
    with get_context('fork').Pool(max(1, (os.cpu_count() or 4) - 2)) as P:
        for r in P.imap_unordered(one, fs, 16):
            if r: known += r[0]; met += r[1]; size += r[2]; ys += r[3]
    if not known.sum(): raise SystemExit('the tiles hold no trees')
    have = collections.Counter({k: len(v[1]) for k, v in COUNCILS.items()})
    print(CITY_ID, int(known.sum()), 'trees,', round(size / 1e6, 1), 'MB;', dict(zip(('always there', 'by height', 'by trunk', 'by the council', 'with its avenue', 'with its park'), known.tolist()))); print('found in the tiles, of those with a trunk or a year', {k: f'{met[k]} of {have[k]}' for k in have})
    print('planted by decade', {d: int(ys[max(0, d - BASE):d - BASE + 10].sum()) for d in range(1830 if FROM > 1800 else 1780, NOW, 10)})
