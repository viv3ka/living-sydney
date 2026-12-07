"""Weights for the places people walk to that are not homes, jobs or schools, on the 100 m grid.

Each weight is a plain measure with its unit, never a score: a count of businesses, seats, square metres of park or beach,
metres of shore or track, published visits. Where nothing measures how much a place draws (a museum with no published
visits), the weight is a count of such places and the manifest says it is a rank, not a measure of people.
"""
import numpy as np


def count_points(grid, pts, weights=None):
    if not len(pts): return np.zeros((grid.h, grid.w))
    x = np.array([p[0] for p in pts], float); n = np.array([p[1] for p in pts], float)
    return grid.points(x, n, weights)


def area_fine(grid, geoms):
    """Square metres of the union of polygons in each cell, from the fine grid (20 m pixels whose centres they hold)."""
    from rasterio.features import rasterize
    if not len(geoms): return np.zeros((grid.h, grid.w))
    a = rasterize([(g, 1) for g in geoms if g is not None and not g.is_empty], out_shape=(grid.fh, grid.fw),
                  transform=grid.fine_transform(), fill=0, dtype='uint8')[::-1]
    a = a.astype(float) * grid.fine * grid.fine
    a[~grid.fine_box_mask()] = 0
    return grid.coarsen(a, grid.k)


def length_cells(grid, lines, step=5.0, weights=None):
    """Metres of line in each cell: each line cut into pieces of at most `step` metres, each piece counted at its middle."""
    import shapely
    xs, ns, ws = [], [], []
    for i, g in enumerate(lines):
        if g is None or g.is_empty: continue
        for part in shapely.get_parts(g):
            c = shapely.get_coordinates(shapely.segmentize(part, step))
            if len(c) < 2: continue
            mid = (c[1:] + c[:-1]) / 2
            ln = np.hypot(*(c[1:] - c[:-1]).T)
            xs.append(mid[:, 0]); ns.append(mid[:, 1]); ws.append(ln * (1 if weights is None else weights[i]))
    if not xs: return np.zeros((grid.h, grid.w))
    return grid.points(np.concatenate(xs), np.concatenate(ns), np.concatenate(ws))


def overture(grid, parquet, min_conf=0.7):
    """Overture's places in the box by top category, those with confidence of at least min_conf and not marked closed."""
    import duckdb
    c = duckdb.connect()
    rs = c.execute(f"""select lon, lat, hier[1] as top, basic_category, lic from '{parquet}'
        where confidence >= {min_conf} and coalesce(operating_status, 'open') not in ('permanently_closed', 'temporarily_closed', 'closed')""").fetchall()
    lon = np.array([r[0] for r in rs]); lat = np.array([r[1] for r in rs])
    x, n = grid.fwd(lon, lat)
    top = np.array([r[2] or '' for r in rs]); lic = np.array([r[4] or '' for r in rs])
    out, lics = {}, {}
    for key, cat in (('shops', 'shopping'), ('food', 'food_and_drink')):
        m = top == cat
        out[key] = grid.points(x[m], n[m])
        inb = m & grid.in_box(x, n)
        u, k = np.unique(lic[inb], return_counts=True)
        lics[key] = {str(a): int(b) for a, b in zip(u, k)}
    total = c.execute(f"select count(*) from '{parquet}'").fetchone()[0]
    return out, {'release': parquet.rsplit('_', 1)[-1].replace('.parquet', ''), 'placesInFile': int(total), 'minConfidence': min_conf, 'licences': lics}


def clue_seats(grid, cafes_rows, bars_rows):
    """The City of Melbourne's seats in cafes and restaurants and its bars' patron capacity, in the latest CLUE year."""
    def latest(rows, val):
        y = max(int(r['census_year']) for r in rows)
        pts = [(float(r['longitude']), float(r['latitude']), float(r[val] or 0)) for r in rows
               if int(r['census_year']) == y and r.get('longitude') and r.get('latitude')]
        lon, lat, w = (np.array(v) for v in zip(*pts))
        x, n = grid.fwd(lon, lat)
        return grid.points(x, n, w), y, float(w.sum()), len(pts)
    seats, ys, ts, ns = latest(cafes_rows, 'number_of_seats')
    patrons, yb, tb, nb = latest(bars_rows, 'number_of_patrons')
    return seats, patrons, {'cafesYear': ys, 'seats': ts, 'seatRows': ns, 'barsYear': yb, 'patrons': tb, 'bars': nb}


def npws_tracks(grid, zpath):
    """NPWS walking tracks in the box, metres by class (the track class standard's Class 1 to 6 and the rest)."""
    import duckdb, shapely, re
    c = duckdb.connect(); c.execute('install spatial; load spatial')
    rs = c.execute(f"select d_AssetTyp, wkb_geometry from ST_Read('/vsizip/{zpath}/NPWS_TrackSection.shp', keep_wkb=true)").fetchall()
    geoms = shapely.from_wkb([bytes(r[1]) for r in rs])
    geoms = shapely.transform(geoms, lambda cc: np.column_stack(grid.fwd(cc[:, 0], cc[:, 1])))
    cls = []
    for r in rs:
        m = re.match(r'Class (\d)', r[0] or '')
        cls.append(int(m.group(1)) if m else 0)
    cls = np.array(cls)
    out = {}
    for k in sorted(set(cls)):
        out[k] = length_cells(grid, geoms[cls == k])
    names = {}
    for r, k in zip(rs, cls): names.setdefault(int(k), set()).add(r[0] or "unnamed")
    return out, {int(k): sorted(v) for k, v in names.items()}
