"""What is planned, for the years slider past today (web/src/engine/ahead.ts): web/public/<id>/city/y/ahead.json. Run it after bake_years.py, whose tiles it reads:

    CITY=melbourne sh tools/years/fetch_ahead.sh                 the council's lists, once
    CITY=melbourne PY tools/years/bake_ahead.py [--list]         in about half a minute; no rebake

A city's plans come from tools/years/ahead_<id>.py: plans(now, ground) gives a list of
  {id, name, at, status: building | approved | applied, year, floors, uses, permit, since, earlier, lot: shaped here from its lot, parts: [(polygon, base, top)], 
   takes, held: the ground it clears, and the height of what it holds up over the rest, where it does}
in metres east and north of the city's centre and above the sea. A city without that file has no future on its slider.

What stands there now goes the year before, if the plan covers most of it: `gone` names those buildings by their tile and their place in it, as
bake_years.py counts them, so this too must be run again after any bake or landmark swap. A hand-built landmark never goes. A plan whose
building the city already has, and one on a landmark's ground, are left out.
"""
import collections, datetime, glob, gzip, importlib, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(ROOT, 'tools', 'bake')]
import numpy as np
import shapely
from geo import CITY_ID
from compare_city import decode

CITY = f'{ROOT}/web/public/{CITY_ID}/city'; SIZE = dict(b=1000, m=1000, l=4000); LAST = 1787 + 255
MOST = .5              # of a building's ground that a plan must cover to replace it
BUILT = .85            # of a plan's height that what stands there must have for the plan to be finished


def runs(kind, f):
    """A tile's buildings, as bake_years.py counts them: (outline of their points, top, hand-built) and the click records' boxes."""
    tx, ty = map(int, os.path.basename(f)[:-7].split('_')); S = SIZE[kind]; h, s = decode(open(f, 'rb').read()); p, t = s['p'].reshape(-1, 4), s['a'].reshape(-1, 4)
    q = t.astype('u4') @ np.array([1, 256, 65536, 1 << 24], 'u4'); at = np.concatenate([[0], np.nonzero(np.diff(q))[0] + 1]); end = np.append(at[1:], len(q))
    X, N = p[:, 0] / 16 + tx * S + S / 2, -p[:, 2] / 16 + ty * S + S / 2; I = s['info'].reshape(-1, 7) / 4 if kind == 'b' else np.zeros((0, 7)); ox, on = tx * S + S / 2, ty * S + S / 2
    return X, N, p[:, 1] / 16, at, end, (t[at, 3] >= 10) | (t[at, 0] == 8), np.column_stack([I[:, 0] + ox, I[:, 1] + on, I[:, 2] + ox, I[:, 3] + on, I[:, 4], I[:, 5]]) if len(I) else np.zeros((0, 6))


def clears(p, top):
    """Whether a plan clears all it stands over of a building this tall: a tower held up over an old building leaves it, but not its own half-built frame."""
    return 'takes' not in p or top > p['held'] + 6


def main():
    src = f'ahead_{CITY_ID}'
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), src + '.py')): print('no plans for', CITY_ID); return
    M = importlib.import_module(src); now = datetime.date.today().year; floor = []
    for f in glob.glob(f'{CITY}/b/*.bin.gz'):
        r = runs('b', f)[6]; floor.append(np.column_stack([(r[:, 0] + r[:, 2]) / 2, (r[:, 1] + r[:, 3]) / 2, r[:, 4]]))
    floor = np.concatenate(floor); G = shapely.STRtree(shapely.points(floor[:, :2]))
    def ground(p): near = G.query(p.buffer(60)); return float(np.percentile(floor[near, 2], 20)) if len(near) else float(floor[G.nearest(p), 2])
    P = M.plans(now, ground); T = shapely.STRtree([p['ground'] for p in P]); hits, built, kept = [], {}, {}
    for kind in SIZE:
        for f in glob.glob(f'{CITY}/{kind}/*.bin.gz'):
            tx, ty = map(int, os.path.basename(f)[:-7].split('_')); S = SIZE[kind]
            if not len(T.query(shapely.box(tx * S - 200, ty * S - 200, tx * S + S + 200, ty * S + S + 200))): continue
            X, N, Y, at, end, hand, rows = runs(kind, f); lo = np.column_stack([np.minimum.reduceat(v, at) for v in (X, N)]); hi = np.column_stack([np.maximum.reduceat(v, at) for v in (X, N)]); key = f'{kind}{tx}_{ty}'
            for i, k in zip(*T.query(shapely.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])).tolist()):
                a, b = at[i], end[i]; hull = shapely.MultiPoint(np.column_stack([X[a:b], N[a:b]])).convex_hull; g = P[k]['ground']
                if hull.geom_type != 'Polygon' or hull.area < 4: continue
                on = hull.intersection(g).area; top = float(Y[a:b].max()); want = max(q[2] for q in P[k]['parts'])
                if hand[i]:
                    if kind == 'b' and on > .3 * g.area: kept[k] = 'a landmark'
                    continue
                # finished already, if something as tall stands on a fair part of it
                base = min(q[1] for q in P[k]['parts'])
                if kind == 'b' and top - base >= BUILT * (want - base) and want - base > 12 and on > (.25 if on >= MOST * hull.area else .5) * g.area: built[k] = top - base, want - base
                if (on if clears(P[k], top) else hull.intersection(P[k]['takes']).area) < MOST * hull.area: continue
                hits.append((key, 'run', int(i), k, len(at)))
            for i, k in zip(*T.query(shapely.box(*rows[:, :4].T)).tolist()) if len(rows) else []:
                b = shapely.box(*rows[i, :4])
                if b.area and b.intersection(P[k]['ground'] if clears(P[k], rows[i, 5]) else P[k]['takes']).area >= MOST * b.area: hits.append((key, 'row', int(i), k, len(at)))
    # where one being built stands on ground with something taller, that is what it replaces; about its own height, it is the building itself
    out = set(kept) | {k for k, (top, want) in built.items() if P[k]['status'] != 'building' or top / want < (1.4 if P[k]['lot'] else 1.1)}; print('on a landmark\'s ground:', [P[k]['name'] for k in kept]); print('already as tall:', [(P[k]['name'], P[k]['status'], *map(round, built[k]), 'left out' if k in out else 'kept') for k in built])
    gone = collections.defaultdict(lambda: {'n': 0, 'run': {}, 'row': {}})
    for key, what, i, k, n in hits:
        if k in out: continue
        q = gone[key]; q['n'] = n; y = max(P[k]['year'], now + 1) - 1; q[what][i] = min(y, q[what].get(i, 9999))
    flat = lambda d: [v for i in sorted(d) for v in (i, d[i])]; plans = []
    for k, p in enumerate(P):
        if k in out: continue
        if p['year'] > LAST: p['year'] = LAST
        parts = [[round(b, 1), round(t, 1), *[[round(v, 1) for x, n in list(r.coords)[:-1] for v in (x, -n)] for r in (q.exterior, *q.interiors)]] for g, b, t in p['parts'] for q in shapely.get_parts(shapely.simplify(g, .15)) if q.geom_type == 'Polygon']
        plans.append({**{q: p[q] for q in ('id', 'name', 'status', 'year', 'floors', 'uses', 'permit', 'since', 'earlier', 'at', 'stage', 'told', 'rough', 'source') if p.get(q)}, **({'lot': 1} if p['lot'] else {}), 'parts': parts})
    plans.sort(key=lambda p: (p['year'], p['id'])); d = {'made': now, 'to': max(now + 5, *(p['year'] for p in plans)), 'source': M.SOURCE, 'plans': plans, 'gone': {k: {'n': q['n'], 'run': flat(q['run']), 'row': flat(q['row'])} for k, q in sorted(gone.items())}}
    b = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode(); open(f'{CITY}/y/ahead.json', 'wb').write(b); open(f'{CITY}/y/ahead.json.gz', 'wb').write(gzip.compress(b, 9, mtime=0))
    print(len(plans), 'plans,', dict(collections.Counter(p['status'] for p in plans)), 'by year', dict(sorted(collections.Counter(p['year'] for p in plans).items()))); print('buildings that go:', sum(len(q['row']) for q in gone.values()), ';', len(b) // 1024, 'kB,', os.path.getsize(f'{CITY}/y/ahead.json.gz') // 1024, 'gzipped')
    if '--list' in sys.argv:
        for p in sorted(plans, key=lambda p: -p['floors']): print(p['year'], p['status'], p['floors'], 'floors', round(max(q[1] for q in p['parts']) - min(q[0] for q in p['parts'])), 'm', p['name'], p.get('permit'), 'from its lot' if p.get('lot') else '', p.get('earlier', ''))

if __name__ == '__main__': main()
