"""RiderLog's rides summed by 500 m cell: which streets riders chose, 2010 to 2013, as a prior for route choice.

Each file is a shapefile of points along rides, one row per point, and every row repeats the rider's id, sex, year of
birth and age, and the SA1s the ride began and ended in. The table is read straight from the zip in blocks of rows; only
the bytes of the ride's id, its purpose and when it started are ever decoded, and the rest of each row is dropped with the
block. A cell is the count of distinct rides with a point in it; a cell with fewer than five rides is left empty, and a
split by purpose or hour is left empty wherever its part, or the one part that would give it away, is under five.
"""
import struct, zipfile
import numpy as np

WANT = ('RouteId', 'RidePurpos', 'startyear', 'starthour')
NEVER = ('RiderID', 'Gender', 'YOB', 'Age', 'SA1_start', 'SA1_end', 'Cell_SA1', 'Cell_SA2')
BANDS = ((0, 6, 'night'), (6, 10, 'morning'), (10, 15, 'middle'), (15, 19, 'afternoon'), (19, 24, 'evening'))
MIN_RIDES = 5


def dbf_fields(f):
    h = f.read(32)
    nrec, hlen, rlen = struct.unpack('<IHH', h[4:12])
    rest = f.read(hlen - 32)
    off, fields = 1, {}
    for i in range(0, len(rest) - 1, 32):
        d = rest[i:i + 32]
        if d[0] == 0x0D: break
        fields[d[:11].split(b'\0')[0].decode()] = (off, d[16])
        off += d[16]
    return nrec, rlen, fields


def shp_points(zf, name):
    b = zf.read(name)
    if struct.unpack('>i', b[:4])[0] != 9994: raise ValueError('not a shapefile')
    body = np.frombuffer(b[100:], dtype=np.uint8)
    rec = body.reshape(-1, 28)  # 8 bytes of record header, the shape type, x and y: a point each
    st = rec[:, 8:12].copy().view('<i4').ravel()
    if not (st == 1).all(): raise ValueError('RiderLog file holds a shape that is not a point')
    xy = rec[:, 12:28].copy().view('<f8').reshape(-1, 2)
    return xy[:, 0], xy[:, 1]


def read_rides(zpath, block=50000):
    """(lon, lat, ride id, purpose, year, hour) for every point, reading only the wanted columns' bytes."""
    zf = zipfile.ZipFile(zpath)
    names = zf.namelist()
    dbf = [n for n in names if n.lower().endswith('.dbf')][0]
    shp = [n for n in names if n.lower().endswith('.shp')][0]
    lon, lat = shp_points(zf, shp)
    f = zf.open(dbf)
    nrec, rlen, fields = dbf_fields(f)
    if len(lon) != nrec: raise ValueError(f'{zpath}: {len(lon)} points but {nrec} rows')
    cols = {k: fields[k] for k in WANT}
    out = {k: [] for k in WANT}
    left = nrec
    while left > 0:
        k = min(block, left)
        a = np.frombuffer(f.read(k * rlen), dtype=np.uint8).reshape(k, rlen)
        for name, (o, w) in cols.items():
            raw = np.ascontiguousarray(a[:, o:o + w]).view(f'S{w}').ravel()
            out[name].append(np.char.strip(raw).astype('S32'))
        del a
        left -= k
    v = {k: np.concatenate(x) for k, x in out.items()}
    num = lambda s: np.array([float(t) if t else np.nan for t in s.tolist()])
    return lon, lat, num(v['RouteId']).astype(np.int64), np.array([s.decode() for s in v['RidePurpos'].tolist()]), num(v['startyear']), num(v['starthour']), nrec


def suppress(total, parts):
    """Empty (NaN) every cell under MIN_RIDES, and in each published cell, if exactly one part is under it, the smallest of
    the others too, so that no small count can be had by subtraction."""
    t = np.where(total >= MIN_RIDES, total, np.nan)
    P = np.stack(parts).astype(float)
    small = P < MIN_RIDES
    out = np.where(small, np.nan, P)
    one = (small.sum(axis=0) == 1) & np.isfinite(t)
    if one.any():
        big = np.where(small, np.inf, P)
        j = np.argmin(big, axis=0)
        idx = np.nonzero(one)
        out[j[idx], idx[0], idx[1]] = np.nan
    out[:, ~np.isfinite(t)] = np.nan
    return t, list(out)


def summarise(grid, files, cell=500):
    """Distinct rides per cell for all the files, by purpose and by start-hour band."""
    k = cell // grid.cell
    w, h = grid.w // k, grid.h // k
    keys, purposes, bands, info = [], [], [], []
    for fi, path in enumerate(files):
        lon, lat, rid, purp, year, hour, nrec = read_rides(path)
        x, n = grid.fwd(lon, lat)
        r, c = grid.rc(x, n, cell)
        ok = (r >= 0) & grid.in_box(x, n) & (rid >= 0)
        cellid = r * w + c
        key = np.unique(np.column_stack([np.full(ok.sum(), fi), rid[ok], cellid[ok]]), axis=0)
        # each ride's purpose and band, from its first point
        first = {}
        for i_r, p_, hr in zip(rid.tolist(), purp.tolist(), hour.tolist()):
            if i_r not in first: first[i_r] = (p_, hr)
        keys.append(key)
        purposes.append(np.array([first[i][0] for i in key[:, 1].tolist()]))
        bands.append(np.array([_band(first[i][1]) for i in key[:, 1].tolist()]))
        yrs = year[np.isfinite(year)]
        info.append({'file': path.rsplit('/', 1)[-1], 'points': int(nrec), 'rides': int(len(np.unique(rid))), 'ridesInBox': int(len(np.unique(rid[ok]))),
                     'years': sorted({int(y) for y in np.unique(yrs)}), 'capped': nrec in (1000000, 500000, 100000),
                     'purposes': {p_: int(v) for p_, v in zip(*np.unique([first[i][0] for i in first], return_counts=True))}})
    key = np.concatenate(keys); purp = np.concatenate(purposes); band = np.concatenate(bands)
    cnt = lambda m: np.bincount(key[m, 2], minlength=w * h).reshape(h, w).astype(float)
    total = cnt(np.ones(len(key), bool))
    pnames = ['Transport', 'Recreation']
    by_purpose = [cnt(purp == p_) for p_ in pnames]
    by_band = [cnt(band == b[2]) for b in BANDS]
    t, bp = suppress(total, by_purpose)
    _, bb = suppress(total, by_band)
    return {'total': t, **{f'purpose_{p_.lower()}': a for p_, a in zip(pnames, bp)}, **{f'hours_{b[2]}': a for b, a in zip(BANDS, bb)}}, {
        'files': info, 'cell': cell, 'cellsPublished': int(np.isfinite(t).sum()), 'cellsWithAnyRide': int((total > 0).sum()),
        'rideCellsSuppressed': int(total[(total > 0) & (total < MIN_RIDES)].sum()), 'bands': {b[2]: [b[0], b[1]] for b in BANDS},
        'purposesOther': int(len(purp) - sum((purp == p_).sum() for p_ in pnames))}


def _band(hr):
    if hr is None or hr != hr: return ''
    for a, b, name in BANDS:
        if a <= hr < b: return name
    return ''
