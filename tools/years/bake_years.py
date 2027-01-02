"""The year each building of a finished city was built, for the map's years slider (web/src/engine/years.ts), beside its tiles:

    CITY=melbourne sh tools/years/fetch_extent.sh                  the satellite years, once
    CITY=melbourne PY tools/years/bake_years.py [--wiki path.db]   web/public/<id>/city/y/, in about a minute; no rebake

PY is the bake's Python (.geo/venv). A building is a run of vertices in its tile that carry the same four bytes, which is how
bake.py writes them, so a tile's file is only each run's length, year and kind, and in a near tile each click record's too. It
belongs to the tiles it was made from: run this again after any bake or landmark swap.

How a year is known, the first that says:
  3  a landmark with a history of its own (shared/history/<id>.json, "sites"): its stages replace it while a slider is out
  2  a date: the landmark list in shared/history/<id>.json, else the wiki's "built" fact (OpenStreetMap's and Wikidata's dates) or
     the few ordinary buildings listed there as "known",
     else the City of Melbourne's own record (fetch_council.sh), often to the decade: many say 1900
  1  an estimate: the year the satellites first saw the ground built on (fetch_extent.sh), 1986 to 2015, or 2016 where they never had and
     there are neighbours to say it is a street and not a shed in a paddock. "Before 2000" and "after 2000" bound it
     Where they saw it built on already in 1985 and it is taller than the law allowed until the first tower over the old limit ("tall" in
     shared/history/<id>.json), that tower's year: the earliest it can be. Spires and ornamental towers were allowed, so a tall old landmark needs its year in the list
  0  not known: built on already in 1985, or nothing says. It always stands
"""
import collections, csv, glob, gzip, json, math, os, re, sqlite3, struct, sys
from multiprocessing import Pool
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools', 'bake'))
import numpy as np
import shapely
from geo import CITY_ID, LAT0, LON0, M_LAT, M_LON
from compare_city import decode

CITY = f'{ROOT}/web/public/{CITY_ID}/city'; WSF = f'{ROOT}/.geo/{CITY_ID}/wsf'
WIKI = sys.argv[sys.argv.index('--wiki') + 1] if '--wiki' in sys.argv else os.path.expanduser(f'~/allthethings-wiki/data/{CITY_ID}.db')
HIST = json.load(open(f'{ROOT}/shared/history/{CITY_ID}.json', encoding='utf-8'))
BASE = 1787                      # a year's byte is the years since; 0 is none
SIZE = dict(b=1000, m=1000, l=4000)
# the map service's colours (fetch_extent.sh) by year, each settled by asking the service for the value at five places of that colour
COLOURS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extent_colours.json')))


def read_built(v):
    """A "built" fact as (year, lowest, highest): a year alone for a date, bounds alone for before and after; None where it says neither."""
    v = str(v).strip().lower(); ys = [int(y) for y in re.findall(r'\b(1[789]\d\d|20\d\d)', v)]
    if not ys: return None
    if 'before' in v: return None, 0, ys[0] - 1
    if 'after' in v: return None, ys[0] + 1, 9999
    if re.search(r'\d0s\b', v): return ys[-1] + 5, 0, 9999      # a decade: its middle
    return ys[-1], 0, 9999                                       # a span: when it was finished


def council(db, taken):
    """The council's years as (outlines, years): each point's building is the outline it is in, else the nearest within 5 m that has none.
    Where several fall in one outline, the tallest property's. `taken`: outlines the wiki has a date for."""
    f = f'{ROOT}/.geo/{CITY_ID}/council/buildings-2025.csv'
    if not os.path.exists(f): return [], []
    R = [r for r in csv.DictReader(open(f, encoding='utf-8-sig')) if r['construction_year'].strip()]
    at = np.array([(float(r['longitude']), float(r['latitude'])) for r in R]); a, b = at.min(0) - .001, at.max(0) + .001
    q = [(n, o) for n, o in db.execute('select b.n, b.outline from box join building b using(n) where x1>=? and x0<=? and y1>=? and y0<=?', [int(v * 1e7) for v in (a[0], b[0], a[1], b[1])]) if n not in taken]
    P = shapely.transform(shapely.from_wkb([o for _, o in q]), metres); T = shapely.STRtree(P); pts = shapely.points(metres(at)); best, left = {}, set(range(len(R)))
    def claim(p, t):
        k = (int(R[p]['number_of_floors_above_ground'] or 0), -int(R[p]['construction_year'][:4]))
        if t not in best or k > best[t]: best[t] = k
    for p, t in zip(*T.query(pts, predicate='within').tolist()): claim(p, t); left.discard(p)
    full = set(best)
    for p, t in zip(*T.query_nearest(pts, max_distance=5, all_matches=False).tolist()):
        if p in left and t not in full: claim(p, t)
    print(len(R), 'council years,', len(best), 'outlines given one', flush=True)
    return [P[t] for t in best], [(-k[1], 0, 9999, True) for k in best.values()]


def metres(c): return np.column_stack([(c[:, 0] - LON0) * M_LON, (c[:, 1] - LAT0) * M_LAT])


def extent():
    """The satellite years as one grid, row 0 north, and the way to read it at metres east and north of the centre."""
    import warnings, rasterio; warnings.simplefilter('ignore')
    fs = {tuple(map(int, os.path.basename(f)[:-4].split('_'))): f for f in glob.glob(f'{WSF}/*.png')}
    if not fs: raise SystemExit(f'no satellite years in {WSF}: run CITY={CITY_ID} sh tools/years/fetch_extent.sh')
    xs, ys = sorted({k[0] for k in fs}), sorted({k[1] for k in fs}); P = 1856; G = np.zeros((P * len(ys), P * len(xs)), 'u2')
    for (x, y), f in fs.items():
        with rasterio.open(f) as d:
            a, cm = d.read(1), d.colormap(1); lut = np.zeros(256, 'u2')
            for i in np.unique(a): lut[i] = COLOURS['%d,%d,%d' % cm[int(i)][:3]]       # a colour not in the table stops the run
            r = (ys[-1] - y) * P; c = (x - xs[0]) * P; G[r:r + P, c:c + P] = lut[a]
    w, n = xs[0] * .5, (ys[-1] + 1) * .5; S = P / .5
    def cell(e, nn): return np.clip(((n - (nn / M_LAT + LAT0)) * S).astype(int), 1, G.shape[0] - 2), np.clip(((e / M_LON + LON0 - w) * S).astype(int), 1, G.shape[1] - 2)
    return G, cell


def load():
    global G, cell, TREE, DATED, MARKS, SITES, CROWD, GROUND, FLOOR; spans = {}
    G, cell = extent(); DATED, out, taken, floor = [], [], set(), []
    if os.path.exists(WIKI):
        db = sqlite3.connect(f'file:{WIKI}?mode=ro', uri=True)
        for n, v, o in db.execute("select n, f.value, b.outline from fact f join building b using(n) where f.key='built'"):
            y = read_built(json.loads(v))
            if y: DATED.append(y); out.append(shapely.transform(shapely.from_wkb(o), metres)); taken |= {n} if y[0] else set()
        for nm, (la, lo, yr) in HIST.get('known', {}).items():      # ordinary buildings the lists leave out or date by what stood before. Filled in, as a stadium's middle is a hole
            i, j = int(lo * 1e7), int(la * 1e7); hit = [(n, o) for n, o in db.execute('select b.n, b.outline from box join building b using(n) where x1>=? and x0<=? and y1>=? and y0<=?', (i, i, j, j)) if shapely.from_wkb(o).contains(shapely.Point(lo, la))]
            if not hit: print('no outline at', nm)
            for n, o in hit: DATED.append((yr, 0, 9999)); out.append(shapely.transform(shapely.union_all([shapely.Polygon(g.exterior) for g in shapely.get_parts(shapely.from_wkb(o))]), metres)); taken.add(n)
        o, y = council(db, taken); out, DATED = o + out, y + DATED             # the later in the list wins
    else: print('no wiki at', WIKI, ': dates from the landmark list alone', flush=True)
    TREE = shapely.STRtree(out); MARKS, SITES, CROWD = [], [], collections.Counter()
    sites = {n: k for k, s in enumerate(HIST.get('sites', [])) for n in s.get('names', [s['name']])}      # a site may be several landmarks, as a college is
    for f in glob.glob(f'{CITY}/b/*.bin.gz'):
        tx, ty = map(int, os.path.basename(f)[:-7].split('_')); h, s = decode(open(f, 'rb').read()); I = s['info'].reshape(-1, 7).astype('f8')
        cx, cn = tx * 1000 + 500 + (I[:, 0] + I[:, 2]) / 8, ty * 1000 + 500 + (I[:, 1] + I[:, 3]) / 8; floor.append(np.column_stack([cx, cn, I[:, 4] / 4]))
        for k, c in collections.Counter(zip((cx // 100).astype(int).tolist(), (cn // 100).astype(int).tolist())).items(): CROWD[k] += c
        # A landmark's pieces share its name; hand-built ones have shapes of their own to be clicked by. Another city's shop may share a name, so only those
        made = set(np.unique(s['hit'].reshape(-1, 7)[:, 0]).tolist()) if s.get('hit') is not None else set()
        for i in made:
            nm = h['names'][int(I[i, 6])]; x0, n0, x1, n1 = I[i, :4] / 4 + np.array([tx, ty, tx, ty]) * 1000 + 500
            if nm in sites: SITES.append((x0, n0, x1, n1, sites[nm]))
            elif nm in HIST['landmarks']: 
                MARKS.append((x0, n0, x1, n1, HIST['landmarks'][nm]))
                if nm in HIST.get('bridges', []): a = spans.setdefault(nm, [x0, n0, x1, n1]); a[:] = min(a[0], x0), min(a[1], n0), max(a[2], x1), max(a[3], n1)
    MARKS.sort(key=lambda m: (m[0] - m[2]) * (m[3] - m[1]))      # the widest first, so that of two boxes one in the other the inner says: the Polly Woodside lies inside the Exhibition Centre's
    floor = np.concatenate(floor); GROUND, FLOOR = shapely.STRtree(shapely.points(floor[:, :2])), floor[:, 2]
    # a bridge's road deck is the ground tiles', not its model's: the page leaves out decks inside a dated bridge's box before its year
    os.makedirs(f'{CITY}/y', exist_ok=True); json.dump([{'name': k, 'year': HIST['landmarks'][k], 'box': [round(x0), round(-n1), round(x1), round(-n0)]} for k, (x0, n0, x1, n1) in spans.items()], open(f'{CITY}/y/spans.json', 'w'))
    print(len(DATED), 'dated outlines,', len(MARKS), 'pieces of landmarks,', len(SITES), 'of landmarks with a history', flush=True)


def years(x0, n0, x1, n1, top, hand):
    """(year byte, kind) of boxes in metres; `top`: of each, in metres; `hand`: which are hand-built pieces."""
    k = len(x0); Y, K = np.zeros(k, 'u1'), np.zeros(k, 'u1'); cx, cn = (x0 + x1) / 2, (n0 + n1) / 2
    r, c = cell(cx, cn); v = G[r, c]
    near = np.stack([G[r + i, c + j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); some = np.where(near > 0, near, 9999).min(0)
    v = np.where(v > 0, v, np.where(some < 9999, some, 0))           # a roof in a cell the satellites missed takes its neighbours' first year
    tall = top - FLOOR[GROUND.nearest(shapely.points(cx, cn))] if k else top; lo, hi = np.zeros(k, int), np.full(k, 9999)
    if len(DATED):
        pi, ti = TREE.query(shapely.points(cx, cn), predicate='within')
        for p, t in sorted(zip(pi.tolist(), ti.tolist())):
            y, a, b, *own = DATED[t]
            if y is None: lo[p], hi[p] = a, b
            elif own and y < HIST['tall']['year'] and tall[p] > HIST['tall']['over'] + 20: K[p] = 0     # a tower behind an old front, which the council dates by the front
            else: Y[p], K[p] = np.clip(y - BASE, 1, 255), 2
    for p in np.nonzero(K == 0)[0]:
        y = int(v[p])
        if not y and sum(CROWD[(int(cx[p] // 100) + i, int(cn[p] // 100) + j)] for i in (-1, 0, 1) for j in (-1, 0, 1)) >= 25: y = 2016
        if y and y <= 1985: y = 0
        if lo[p]: y = max(y, lo[p])
        elif hi[p] < 9999 and y > hi[p]: y = int(hi[p])
        elif not y and tall[p] > HIST['tall']['over'] and hi[p] == 9999: y = HIST['tall']['year']
        if y: Y[p], K[p] = y - BASE, 1
    for boxes, kind in ((MARKS, 2), (SITES, 3)):
        for a0, b0, a1, b1, val in boxes:
            q = hand & (x0 > a0 - 2) & (n0 > b0 - 2) & (x1 < a1 + 2) & (n1 < b1 + 2); Y[q], K[q] = (val - BASE if kind == 2 else val), kind
    return Y, K


def one(a):
    kind, f = a; tx, ty = map(int, os.path.basename(f)[:-7].split('_')); S = SIZE[kind]; h, s = decode(open(f, 'rb').read())
    p, t = s['p'].reshape(-1, 4), s['a'].reshape(-1, 4); q = t.astype('u4') @ np.array([1, 256, 65536, 1 << 24], 'u4')
    at = np.concatenate([[0], np.nonzero(np.diff(q))[0] + 1]); n = np.diff(np.append(at, len(q)))
    X, N = p[:, 0] / 16 + tx * S + S / 2, -p[:, 2] / 16 + ty * S + S / 2
    Y, K = years(np.minimum.reduceat(X, at), np.minimum.reduceat(N, at), np.maximum.reduceat(X, at), np.maximum.reduceat(N, at), np.maximum.reduceat(p[:, 1], at) / 16, (t[at, 3] >= 10) | (t[at, 0] == 8))
    ry = rk = np.zeros(0, 'u1')
    if kind == 'b':
        I = s['info'].reshape(-1, 7) / 4; made = np.zeros(len(I), bool)
        if s.get('hit') is not None: made[np.unique(s['hit'].reshape(-1, 7)[:, 0])] = True
        ox, on = tx * S + S / 2, ty * S + S / 2; ry, rk = years(I[:, 0] + ox, I[:, 1] + on, I[:, 2] + ox, I[:, 3] + on, I[:, 5], made)
    b = b'LBY1' + struct.pack('<II', len(n), len(ry)) + n.astype('<u4').tobytes() + Y.tobytes() + K.tobytes() + ry.tobytes() + rk.tobytes()
    out = f'{CITY}/y/{kind}/{tx}_{ty}.bin.gz'
    with open(out + '.part', 'wb') as w: w.write(gzip.compress(b, 9, mtime=0))
    os.replace(out + '.part', out); return kind, np.bincount(rk, minlength=4), os.path.getsize(out), collections.Counter(ry[rk == 1].tolist())


if __name__ == '__main__':
    load(); [os.makedirs(f'{CITY}/y/{k}', exist_ok=True) for k in SIZE]
    jobs = [(k, f) for k in SIZE for f in glob.glob(f'{CITY}/{k}/*.bin.gz')]; tot, size, est = np.zeros(4, int), 0, collections.Counter()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(max(1, (os.cpu_count() or 4) - 2)) as P:
        for k, c, z, e in P.imap_unordered(one, jobs, 16): tot += c; size += z; est += e
    print(CITY_ID, len(jobs), 'tiles,', round(size / 1e6, 1), 'MB;', dict(zip(('unknown', 'estimated', 'dated', 'with a history'), tot.tolist())))
    print('estimates by year', {y + BASE: est[y] for y in sorted(est)})
