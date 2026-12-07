"""A doubly constrained gravity model: who walks or rides from which home cell to which work cell.

It stands in for the Census's own origin-destination table, which needs a TableBuilder account nobody is to open. Flows
T[i, j] = A[i] O[i] B[j] D[j] exp(-beta d[i, j]) are balanced so that each home cell sends its walkers (or riders) and each
work cell receives its own; d is the straight line between cell centres times a detour factor, and within a cell the mean
distance between two points of a square (0.5214 of its side). Pairs farther apart than a limit are left out.
"""
import numpy as np

SQUARE_MEAN = 0.5214  # mean distance between two random points of a unit square


def balance(O, D, rows, cols, f, iters=200, tol=1e-6):
    """Furness balancing on the pairs (rows[k], cols[k]) with impedance f[k]. Returns the flows and how far the last
    iteration left the row and column sums from O and D (largest relative miss). Pure numpy, so the tests can run it."""
    O = np.asarray(O, float); D = np.asarray(D, float)
    A = np.ones(len(O)); B = np.ones(len(D))
    for it in range(iters):
        rs = np.bincount(rows, weights=f * B[cols], minlength=len(O))
        A = np.where(rs > 0, O / np.where(rs > 0, rs, 1), 0)
        cs = np.bincount(cols, weights=f * A[rows], minlength=len(D))
        B = np.where(cs > 0, D / np.where(cs > 0, cs, 1), 0)
        T = A[rows] * B[cols] * f
        ro = np.bincount(rows, weights=T, minlength=len(O))
        miss = float(np.max(np.abs(ro - O) / np.maximum(O, 1e-9) * (O > 0))) if len(O) else 0.0
        if miss < tol: break
    return T, float(miss), it + 1
    # Where a cluster of cells within reach of each other holds more walkers at home than at work (a town in the mountains),
    # no balancing can meet both: the work side is met exactly and the home side as near as it allows (rowMissShare)


def pairs(xo, no, xd, nd, limit):
    """Every origin-destination pair within limit metres, by a KD-tree."""
    try:
        from scipy.spatial import cKDTree
    except ImportError:  # the tests' Python may have numpy alone: small inputs by brute force, the build's never
        if len(xo) * len(xd) > 4_000_000: raise
        r, c = np.nonzero(np.subtract.outer(np.asarray(xo, float), xd) ** 2 + np.subtract.outer(np.asarray(no, float), nd) ** 2 <= limit * limit)
        return r.astype(np.int64), c.astype(np.int64)
    t = cKDTree(np.column_stack([xd, nd]))
    lists = t.query_ball_point(np.column_stack([xo, no]), r=limit)
    rows = np.repeat(np.arange(len(lists)), [len(l) for l in lists])
    cols = np.concatenate([np.asarray(l, dtype=np.int64) for l in lists]) if len(lists) else np.zeros(0, np.int64)
    return rows.astype(np.int64), cols


def model(home, work, cell, beta, limit, detour=1.0):
    """home, work: 2-D arrays of walkers (or riders) on a grid of `cell` metres. Returns (o, d, flow) as flat cell indices
    with flows, and a summary: the totals, the share of origins whose walkers found no destination in reach, the mean
    trip length."""
    h, w = home.shape
    oi = np.flatnonzero(home > 0); di = np.flatnonzero(work > 0)
    (r, c, T), info = model_points(home.ravel()[oi], work.ravel()[di], (oi % w + 0.5) * cell, (oi // w + 0.5) * cell,
                                   (di % w + 0.5) * cell, (di // w + 0.5) * cell, cell, beta, limit, detour)
    return (oi[r], di[c], T), info


def distance_km(xo, no, xd, nd, cell, detour=1.0):
    """The straight line between two places in km; within one cell, the mean distance between two points of it."""
    d = np.hypot(xo - xd, no - nd)
    return np.where(d == 0, SQUARE_MEAN * cell, d) * detour / 1000.0


def model_points(O, D, xo, no, xd, nd, cell, beta, limit, detour=1.0):
    """The same between any origins and destinations placed at cell centres (a unit may be part of a cell): returns
    (r, c, flow) as indices into O and D, and the summary."""
    O = np.asarray(O, float); D = np.asarray(D, float)
    work_total = float(D.sum())
    # the two sides come from different tables and different edges of the box: the work side is scaled to the home side
    D = D * (O.sum() / D.sum())
    r, c = pairs(xo, no, xd, nd, limit)
    # a home with no workplace in reach (or a workplace with no home), far out in the bush, sends nothing: left out and counted
    ro_ok = np.bincount(r, minlength=len(O)) > 0; co_ok = np.bincount(c, minlength=len(D)) > 0
    lost_o, lost_d = float(O[~ro_ok].sum()), float(D[~co_ok].sum())
    O = np.where(ro_ok, O, 0); D = np.where(co_ok, D, 0); D = D * (O.sum() / D.sum())
    d = distance_km(xo[r], no[r], xd[c], nd[c], cell, detour)
    f = np.exp(-beta * d)
    T, miss, iters = balance(O, D, r, c, f)
    keep = T > 1e-6
    reached = np.bincount(r, weights=T, minlength=len(O))
    cs = np.bincount(c, weights=T, minlength=len(D))
    return (r[keep], c[keep], T[keep]), {
        'homeTotal': float(O.sum()), 'workTotal': work_total, 'workScaledBy': float(O.sum() / work_total),
        'flowTotal': float(T.sum()), 'rowMiss': miss, 'rowMissShare': float(np.abs(reached - O).sum() / max(O.sum(), 1e-9) / 2), 'colMiss': float(np.max(np.abs(cs - D) / np.maximum(D, 1e-9))), 'iterations': iters,
        'homeCellsUnreached': int((~ro_ok).sum()), 'homeUnreached': lost_o, 'workUnreached': lost_d, 'pairs': int(len(r)),
        'meanKm': float((T * d).sum() / max(T.sum(), 1e-9)), 'medianKm': float(_wmedian(d, T)),
        'beta': beta, 'limitM': limit, 'detour': detour, 'cellM': cell}


def _wmedian(x, w):
    o = np.argsort(x); cw = np.cumsum(w[o])
    return x[o][np.searchsorted(cw, cw[-1] / 2)] if len(x) else 0.0
