"""Journeys to work by mode, from home zone to work zone, and their spread over cells.

zone_table() is the one place these journeys come from. The zones are the 2016 SA2s, which hold the 2016 counts of
walkers and riders by home and by workplace. While nobody has the Census's own table, it runs the gravity model
(gravity.py) between those counts and sums its flows by pair of zones: simulated. When a TableBuilder table of the same
journeys is saved in .geo/dl/ends/tablebuilder/ (tablebuilder_files), it reads that instead: observed, as the ABS
perturbs it. Either way spread() then lays each pair of zones' journeys over the units the zones are cut into: the part
of a 500 m (riding: 1 km) cell inside one zone. So nothing after zone_table() changes when the Census's table takes the
model's place.
"""
import csv, glob, os, re
import numpy as np
from . import gravity

# MTWP, Method of Travel to Work (2016 Census Dictionary): 232 Walked only, 010 Bicycle, one method each
METHODS = {'walked only': 'walk', 'bicycle': 'ride', '232': 'walk', '010': 'ride'}
BIG = 10 ** 7  # more than any number of cells or zones here


class Units:
    """The zones cut by the cells of a coarse grid: for each unit its zone, its cell (flat index on the coarse grid, row 0
    at the south), the cell's centre and the unit's walkers (or riders) by home and by workplace."""

    def __init__(self, home, work, w100, k, cell):
        W = w100 // k

        def coarse(t):
            z, c, v = t
            return z.astype(np.int64), ((c // w100) // k * W + (c % w100) // k).astype(np.int64), np.asarray(v, float)
        hz, hc, hv = coarse(home); wz, wc, wv = coarse(work)
        u, inv = np.unique(np.concatenate([hz * BIG + hc, wz * BIG + wc]), return_inverse=True)
        self.zone, self.cell = u // BIG, u % BIG
        self.home = np.bincount(inv[:len(hz)], weights=hv, minlength=len(u))
        self.work = np.bincount(inv[len(hz):], weights=wv, minlength=len(u))
        self.x, self.n = (self.cell % W + 0.5) * cell, (self.cell // W + 0.5) * cell
        self.W, self.cellm = W, cell


def group(a, b, v):
    """Sum v by the pair (a, b): returns the pairs and their sums."""
    u, inv = np.unique(np.asarray(a, np.int64) * BIG + np.asarray(b, np.int64), return_inverse=True)
    s = np.bincount(inv, weights=v, minlength=len(u))
    return u // BIG, u % BIG, s


def gravity_table(U, beta, limit):
    """The gravity model between the units, its flows summed by pair of zones; also the units' own flows, to compare."""
    oi = np.flatnonzero(U.home > 0); di = np.flatnonzero(U.work > 0)
    (r, c, T), info = gravity.model_points(U.home[oi], U.work[di], U.x[oi], U.n[oi], U.x[di], U.n[di], U.cellm, beta, limit)
    return group(U.zone[oi][r], U.zone[di][c], T), info, (oi[r], di[c], T)


def tablebuilder_files(dl, city):
    return sorted(glob.glob(os.path.join(dl, 'tablebuilder', f'{city}*.csv')))


def _norm(s):
    return re.sub(r'\s+', ' ', s.replace('–', '-').replace('—', '-')).strip().lower()


def _number(s):
    try: return float(s.replace(',', ''))
    except ValueError: return None


def _file_method(path):
    n = os.path.basename(path).lower()
    return 'walk' if 'walk' in n else 'ride' if re.search(r'bicycle|bike|ride|cycl', n) else None


def read_tablebuilder(paths, codes, names):
    """Journeys from home SA2 to work SA2 by method, from TableBuilder's CSV export. The rows hold the place of usual
    residence and then the place of work, each an SA2 by its code, its name or both; the method is the heading of a
    column (headings and counts are matched from the right, as TableBuilder may set its headings one column off), else a
    third row label, else the file's name (walk..., bicycle...). TableBuilder writes a row label only where it changes:
    blanks repeat the label above. Total rows are skipped; rows that name no SA2 of the State (no usual address, a
    workplace not stated or elsewhere) are left out and counted."""
    zone = {str(c): i for i, c in enumerate(codes)}
    zone.update({_norm(n): i for i, n in enumerate(names)})

    def zone_of(label):
        m = re.search(r'(?<!\d)(\d{9})(?!\d)', label)
        return zone.get(m.group(1)) if m and m.group(1) in zone else zone.get(_norm(label))
    out = {m: {} for m in set(METHODS.values())}
    info = {'rows': 0, 'totalRows': 0, 'peopleUnplaced': 0.0, 'labelsUnplaced': {}}
    for path in paths:
        with open(path, encoding='utf-8-sig', errors='replace') as f:
            rows = [[x.strip() for x in r] for r in csv.reader(f)]
        heads, prev, by_name = [], [], _file_method(path)
        for r in rows:
            filled = [j for j, x in enumerate(r) if x]
            text = [j for j in filled if _number(r[j]) is None or zone_of(r[j]) is not None]
            first = text[-1] + 1 if text else 0
            nums = list(range(first, filled[-1] + 1)) if filled and filled[-1] >= first else []  # the counts, blanks among them
            if not nums:
                cells = [_norm(x) for x in r if x]
                if any(x in METHODS for x in cells) and not any(zone_of(x) is not None for x in r if x): heads = cells
                continue
            labels = [x if x else (prev[j] if j < len(prev) else '') for j, x in enumerate(r[:first])]
            prev = labels
            if any(_norm(x) == 'total' for x in labels):
                info['totalRows'] += 1; continue
            label_method = next((METHODS[_norm(x)] for x in labels if _norm(x) in METHODS), None)
            if label_method: cols = [(nums[0], label_method)]
            elif heads:
                k = min(len(heads), len(nums))
                cols = [(j, METHODS.get(h)) for j, h in zip(nums[len(nums) - k:], heads[len(heads) - k:]) if METHODS.get(h)]
            else: cols = [(nums[0], by_name)] if by_name else []
            if not cols: continue
            info['rows'] += 1
            zs = [zone_of(x) for x in labels if x and _norm(x) not in METHODS]
            if len(zs) < 2 or zs[0] is None or zs[1] is None:
                for j, m in cols:
                    v = _number(r[j]) or 0.0
                    info['peopleUnplaced'] += v
                    if v:
                        k = ' / '.join(x for x in labels if x and _norm(x) not in METHODS)
                        info['labelsUnplaced'][k] = info['labelsUnplaced'].get(k, 0) + v
                continue
            h, w = zs[0], zs[1]
            for j, m in cols:
                v = _number(r[j]) or 0.0
                if v: out[m][(h, w)] = out[m].get((h, w), 0.0) + v
    tables = {}
    for m, d in out.items():
        if d:
            k = np.array(list(d.keys()), np.int64)
            tables[m] = (k[:, 0], k[:, 1], np.array(list(d.values()), float))
    info['labelsUnplaced'] = dict(sorted(info['labelsUnplaced'].items(), key=lambda kv: -kv[1])[:20])
    return tables, info


def zone_table(mode, U, beta, limit, files=(), codes=(), names=(), inbox=None):
    """Journeys to work by `mode` from each home zone to each work zone, the box's part of them: from TableBuilder where
    its table is saved (each pair by the home zone's share in the box times the work zone's, inbox = (home, work)), else
    from the gravity model. Returns (home zones, work zones, people), how they were made, and the
    model's own unit flows when it was the model."""
    if files:
        tables, info = read_tablebuilder(files, codes, names)
        if mode in tables:
            hz, wz, v = tables[mode]
            share = np.ones(len(v)) if inbox is None else inbox[0][hz] * inbox[1][wz]
            return (hz, wz, v * share), {'source': 'tablebuilder', 'files': [os.path.basename(f) for f in files],
                                         'published': float(v.sum()), 'inBox': float((v * share).sum()), **info}, None
    t, info, flows = gravity_table(U, beta, limit)
    return t, {'source': 'gravity', 'model': info}, flows


def spread(table, U, beta, limit, iters=500, tol=1e-6):
    """Lay each pair of zones' journeys over the pairs of their units: in proportion to the walkers by home in the one, by
    workplace in the other, and exp(-beta d), so that each pair of zones carries what the table says, and each unit
    sends and receives as near its own walkers as the table allows (three-way balancing). Pairs farther apart than the
    limit are left out unless a pair of zones has nothing nearer. Returns (o, d, flow) as unit indices, and a summary."""
    hz, wz, people = (np.asarray(a) for a in table)
    keys = hz.astype(np.int64) * BIG + wz
    order = np.argsort(keys); keys, people = keys[order], people[order].astype(float)
    hz, wz = keys // BIG, keys % BIG
    nt = len(keys)
    oi = np.flatnonzero((U.home > 0) & np.isin(U.zone, hz)); di = np.flatnonzero((U.work > 0) & np.isin(U.zone, wz))
    r, c = gravity.pairs(U.x[oi], U.n[oi], U.x[di], U.n[di], limit)
    pk = U.zone[oi][r] * BIG + U.zone[di][c]
    pos = np.clip(np.searchsorted(keys, pk), 0, max(nt - 1, 0))
    blk = np.where((nt > 0) & (keys[pos] == pk), pos, -1)
    ok = blk >= 0
    r, c, blk = r[ok], c[ok], blk[ok]
    covered = np.bincount(blk, minlength=nt) > 0
    far, lost = 0, 0.0
    extra = []
    for t in np.flatnonzero(~covered & (people > 0)):
        a = np.flatnonzero(U.zone[oi] == hz[t]); b = np.flatnonzero(U.zone[di] == wz[t])
        if not len(a) or not len(b):
            lost += people[t]; continue
        extra.append((np.repeat(a, len(b)), np.tile(b, len(a)), np.full(len(a) * len(b), t)))
        far += 1
    if extra:
        r = np.concatenate([r] + [e[0] for e in extra]); c = np.concatenate([c] + [e[1] for e in extra]); blk = np.concatenate([blk] + [e[2] for e in extra])
    B = people.copy()
    B[np.bincount(blk, minlength=nt) == 0] = 0.0
    d = gravity.distance_km(U.x[oi][r], U.n[oi][r], U.x[di][c], U.n[di][c], U.cellm)
    T = U.home[oi][r] * U.work[di][c] * np.exp(-beta * d)
    # each unit's walkers, scaled so that its zone's units send (receive) what the table gives the zone
    has_o = np.bincount(r, minlength=len(oi)) > 0; has_d = np.bincount(c, minlength=len(di)) > 0
    R = np.where(has_o, U.home[oi], 0.0); C = np.where(has_d, U.work[di], 0.0)

    def to_zone_totals(v, zones, side):
        zs, zi = np.unique(zones, return_inverse=True)
        si = np.searchsorted(zs, side)
        hit = (si < len(zs)) & (zs[np.minimum(si, len(zs) - 1)] == side)
        want = np.bincount(si[hit], weights=B[hit], minlength=len(zs))
        have = np.bincount(zi, weights=v, minlength=len(zs))
        return v * np.where(have > 0, want / np.where(have > 0, have, 1), 0)[zi]
    R = to_zone_totals(R, U.zone[oi], hz); C = to_zone_totals(C, U.zone[di], wz)
    inv = lambda v: np.where(v > 0, 1.0 / np.where(v > 0, v, 1), 0.0)
    rm = cm = 0.0; it = -1
    for it in range(iters):
        T *= (R * inv(np.bincount(r, weights=T, minlength=len(oi))))[r]
        T *= (C * inv(np.bincount(c, weights=T, minlength=len(di))))[c]
        T *= (B * inv(np.bincount(blk, weights=T, minlength=nt)))[blk]
        rm = np.abs(np.bincount(r, weights=T, minlength=len(oi)) - R).sum() / max(R.sum(), 1e-9) / 2
        cm = np.abs(np.bincount(c, weights=T, minlength=len(di)) - C).sum() / max(C.sum(), 1e-9) / 2
        if max(rm, cm) < tol: break
    keep = T > 1e-9
    return (oi[r][keep], di[c][keep], T[keep]), {
        'zonePairs': int(nt), 'people': float(people.sum()), 'placed': float(T.sum()), 'lost': lost, 'zonePairsBeyondReach': far,
        'unitPairs': int(len(T)), 'rowMissShare': float(rm), 'colMissShare': float(cm), 'iterations': it + 1,
        'meanKm': float((T * d).sum() / max(T.sum(), 1e-9)), 'beta': beta, 'limitM': limit, 'cellM': U.cellm}


def to_cells(U, flows):
    """Unit flows summed to the coarse cells they lie in: (o, d, flow) as flat cell indices."""
    o, d, f = flows
    return group(U.cell[o], U.cell[d], f)
