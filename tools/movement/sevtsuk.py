"""The model's first test (docs/ACTIVE_TRAVEL_PLAN.md, workstream M, step 1): Sevtsuk, Basu and Chancey's published
parameters on central Melbourne, against the City of Melbourne's pedestrian counters, before anything is tuned.

    .geo/venv/bin/python tools/movement/sevtsuk.py [--procs 8]

Their model (PLOS ONE 16(9):e0257534, 2021; research-methods.md §1): trips within 800 m, exp(-2 d) per km (1 per km from
stations to jobs), routes up to 15% longer than the shortest; homes to jobs, amenities to amenities, jobs to food, homes and
jobs to parks, stations to jobs, tram stops to jobs and homes; a regression of each sensor's counts on the components'
loads at it. Here: the same components on the baked network round the counters, laid by tools/movement/modellib/assign.py,
and both of the paper's forms (in logs, and linear), in-sample and with each group left out in turn: groups of counters
within 250 m of one another (complete linkage). The paper's R² was about 0.53 (morning), 0.57 (midday) and 0.55 (evening).

Writes .geo/melbourne/movement/model/sevtsuk.json, the table the hand-over quotes, and prints it.
"""
import argparse, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage

from modellib import network as N, trips as T, assign as A, counts as Cn

NAMES = ['homes-jobs', 'amenities-amenities', 'jobs-food', 'homes-parks', 'jobs-parks', 'stations-jobs', 'tram stops-jobs', 'tram stops-homes']
BANDS = ['am', 'mid', 'pm', 'eve', 'saturday', 'sunday', 'weekday']


def loads(procs):
    city = 'melbourne'
    E = T.Ends(city); S = T.Stops(E)
    sites, _ = Cn.load(city)
    ped = [s for s in sites if s.src == 'com-pedestrian-hourly']
    xy = np.array([E.grid.fwd(s.lon, s.lat) for s in ped])
    x0, y0 = xy.min(0) - 1500; x1, y1 = xy.max(0) + 1500
    m = 1200 + 1100
    box = (int(np.floor((x0 - m) / 1000)), int(np.floor((y0 - m) / 1000)), int(np.floor((x1 + m) / 1000)), int(np.floor((y1 + m) / 1000)))
    net = N.load(city, box=box)
    G = A.Graph(net, 'walk', 'metric')
    Cn.match(net, ped, E.grid)
    X, Y = E.centres()
    inner = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
    outer = (X >= box[0] * 1000) & (X <= box[2] * 1000 + 1000) & (Y >= box[1] * 1000) & (Y <= box[3] * 1000 + 1000)
    res, jobs, shops, food, parks = (E.a(k) for k in ('residents', 'jobs', 'shops', 'food', 'parks_m2'))
    amen = shops + food
    O = np.column_stack([res[inner], jobs[inner], amen[inner]]); O_xy = np.column_stack([X[inner], Y[inner]])
    D = np.column_stack([jobs[outer], res[outer], amen[outer], food[outer], parks[outer]]); D_xy = np.column_stack([X[outer], Y[outer]])
    k = O.sum(1) > 0; O, O_xy = O[k], O_xy[k]
    k = D.sum(1) > 0; D, D_xy = D[k], D_xy[k]
    D_att = G.attach(D_xy)
    cols = [dict(o=0, d=0, beta=2.0, reach=800), dict(o=2, d=2, beta=2.0, reach=800), dict(o=1, d=3, beta=2.0, reach=800),
            dict(o=0, d=4, beta=2.0, reach=800), dict(o=1, d=4, beta=2.0, reach=800)]
    L1, _ = A.run(G, O_xy, G.attach(O_xy), O, D_xy, D_att, D, cols, block=1000, batch=16, procs=procs, label='cells')
    sb = (S.xy[:, 0] >= x0) & (S.xy[:, 0] <= x1) & (S.xy[:, 1] >= y0) & (S.xy[:, 1] <= y1)
    rail = (S.cls == 'rail') & sb; tram = (S.cls == 'tram') & sb
    day = S.day('alight') + S.day('board')
    Os = np.column_stack([np.where(rail, day, 0), np.where(tram, day, 0)])
    sel = sb & (Os.sum(1) > 0); Os, Os_xy = Os[sel], S.xy[sel]
    tr = S.cls[sel] != 'rail'
    att = G.attach_marked(Os_xy, np.nonzero(net.ntype == 1)[0], 400.0, k=12, fallback=dict(k=4, reach=60))
    r1 = G.attach_marked(Os_xy[~tr], np.nonzero(net.ntype == 1)[0], 400.0, k=12, fallback=dict(k=4, reach=60))
    r2 = G.attach_marked(Os_xy[tr], np.nonzero(net.ntype == 2)[0], 40.0, k=12, fallback=dict(k=4, reach=60))
    att[0][~tr], att[1][~tr] = r1; att[0][tr], att[1][tr] = r2
    cols2 = [dict(o=0, d=0, beta=1.0, reach=800), dict(o=1, d=0, beta=2.0, reach=800), dict(o=1, d=1, beta=2.0, reach=800)]
    L2, _ = A.run(G, Os_xy, att, Os, D_xy, D_att, D, cols2, block=1000, batch=16, procs=procs, label='stops')
    L = np.concatenate([L1, L2], axis=2).sum(1)
    keep = [s for s in ped if s.links]
    Xs = np.array([[Cn.value(s, L, c) for c in range(L.shape[1])] for s in keep])
    ys = {b: np.array([s.band(b) for s in keep]) for b in T.BAND_KEYS}; ys['weekday'] = np.array([s.weekday() for s in keep])
    return net.version, keep, Xs, ys, np.array([E.grid.fwd(s.lon, s.lat) for s in keep])


def ols(A_, y):
    return np.linalg.lstsq(A_, y, rcond=None)[0]


def r2(y, p):
    return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def table(keep, X, ys, xy):
    cl = fcluster(linkage(xy, 'complete'), 250, 'distance')
    out = {'sites': len(keep), 'clusters': int(cl.max()), 'zeroLoad': [s.name for s, r in zip(keep, X) if r.sum() == 0], 'bands': {}}
    for band in BANDS:
        y = ys[band]; ok = np.isfinite(y) & (y > 0); row = {'sites': int(ok.sum())}
        for form in ('log', 'linear'):
            A_ = np.column_stack([np.ones(ok.sum()), np.log1p(X[ok]) if form == 'log' else X[ok]])
            t = np.log(y[ok]) if form == 'log' else y[ok]
            b = ols(A_, t); p = A_ @ b; pc = np.zeros(ok.sum()); c = cl[ok]
            for k in np.unique(c):
                tr = c != k; pc[~tr] = A_[~tr] @ ols(A_[tr], t[tr])
            if form == 'log': ratio = np.exp(np.abs(pc - t))
            else: q = np.maximum(pc, 1); ratio = np.maximum(q / t, t / q)
            row[form] = {'r2': round(r2(t, p), 3), 'r2LeftOut': round(r2(t, pc), 3), 'withinTwo': round(float(np.mean(ratio <= 2)), 3),
                         'withinThree': round(float(np.mean(ratio <= 3)), 3), 'coefficients': dict(zip(['constant'] + NAMES, np.round(b, 5).tolist()))}
        out['bands'][band] = row
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--procs', type=int, default=8); a = ap.parse_args()
    t0 = time.time()
    version, keep, X, ys, xy = loads(a.procs)
    tab = table(keep, X, ys, xy) | {'version': version, 'paper': {'am': 0.53, 'mid': 0.57, 'pm': 0.55}}
    path = os.path.join(N.work_dir('melbourne'), 'sevtsuk.json')
    with open(path, 'w') as f: json.dump(tab, f, indent=1)
    print(f"{tab['sites']} counters in {tab['clusters']} groups of 250 m; no load at {tab['zeroLoad']}")
    print('band       sites  log: R2  left out  within 2x   linear: R2  left out  within 2x')
    for b, r in tab['bands'].items():
        print(f"{b:9s} {r['sites']:6d}  {r['log']['r2']:9.2f} {r['log']['r2LeftOut']:9.2f} {r['log']['withinTwo']:10.2f}   "
              f"{r['linear']['r2']:10.2f} {r['linear']['r2LeftOut']:9.2f} {r['linear']['withinTwo']:10.2f}")
    N.log(f'sevtsuk: {path}, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
