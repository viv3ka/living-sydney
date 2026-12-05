"""Vicmap Vegetation - Tree Urban across Melbourne's map: its fetch, its points read as an aerial survey's trees, and where
the survey reaches (TREE_COVER), for the tree contract's two later hooks (docs/NATURAL_WORLD_PLAN.md, "Two more hooks").

The layer places a point at each crown that a machine-learned model found in aerial imagery of 23 October to 5 November
2019, with its height from the LiDAR canopy model flown from November 2017 to October 2018, its canopy radius, and no
species. Department of Transport and Planning, CC BY 4.0.

    python tools/bake/cities/vicmap_trees.py fetch .geo/melbourne     # the whole map, once (Viveka's approval, 5 December 2026)

The fetch asks Vicmap's GeoServer WFS for CSV, one request at a time, in tiles of TILE by TILE of melbourne_trees' cells
and pages of PAGE within a tile, and keeps each cell as melbourne_trees has always kept it: misc/vicmap-trees/{x}_{y}.json,
[[lon, lat, height m, canopy radius m, year of the LiDAR], ...]. A cell already there (fetched for the council trees'
heights from the ArcGIS FeatureServer, which serves the same points) is left as it is, so no council tree's height moves.
A tile finished is marked in misc/vicmap-tiles/, so a fetch stopped part way resumes where it stopped; misc/vicmap-trees.
record.json records what came.

trees() reads the points inside a box as the contract's trees of an aerial survey (SOURCE), heights between LOW and HIGH;
cover() derives where the survey reaches, since Vicmap publishes no extent for it: the cells holding a point and the sea,
closed, with every hole they enclose filled, less residential land and woods where its points are too few to have seen the
trees there. A crown over 30 m beside a building of its own height is left out as the building's edge. Both stop rather than read a cell never fetched as a place without trees.
What came, the window and the cover, with their reasons: docs/natural-world/handoff-vicmap-aerial.md.
"""
import csv, datetime, io, json, math, os, re, sys, time

CELL = (0.005, 0.004)          # degrees of longitude and latitude, as melbourne_trees.CELL: about 440 by 445 m
TILE = 16                      # cells a side: a tile of about 7 by 7 km, some 70,000 points, fourteen pages
PAGE = 5000                    # the WFS's largest page
PAUSE = 0.5                    # seconds between requests
WFS = 'https://opendata.maps.vic.gov.au/geoserver/wfs'
LAYER = 'open-data-platform:tree_urban'
FIELDS = 'height_m,canopy_radius_m,height_end_date,geom'
CATALOGUE = 'https://discover.data.vic.gov.au/api/3/action/package_show?id=vicmap-vegetation-tree-urban-point'
UA = {'User-Agent': 'open-data-client/1.0'}
EPS = 1e-9


def cell_of(lon, lat):
    """The melbourne_trees cell a point falls in (as cells_for and vicmap_nearest find it)."""
    return math.floor(lon / CELL[0]), math.floor(lat / CELL[1])


def cell_range(bounds):
    """The cells (x0, x1, y0, y1; the ends exclusive) that just cover `bounds` (south, west, north, east)."""
    s, w, n, e = bounds
    return (math.floor(w / CELL[0] + EPS), math.ceil(e / CELL[0] - EPS), math.floor(s / CELL[1] + EPS), math.ceil(n / CELL[1] - EPS))


def tiles(bounds, size=TILE):
    """The tiles over `bounds` as (X, Y, x0, x1, y0, y1): tile indices and the cells each covers, cut to the cells of bounds."""
    x0, x1, y0, y1 = cell_range(bounds)
    out = []
    for X in range(x0 // size, (x1 - 1) // size + 1):
        for Y in range(y0 // size, (y1 - 1) // size + 1):
            out.append((X, Y, max(x0, X * size), min(x1, (X + 1) * size), max(y0, Y * size), min(y1, (Y + 1) * size)))
    return out


def num(v):
    try: return float(v) if v not in (None, '') else None
    except ValueError: return None


def parse(text):
    """The WFS's CSV as (fid, [lon, lat, height, canopy radius, year]) pairs. The geometry is 'POINT (lat lon)' (EPSG:4326's
    axis order, as asked); a row without one is skipped."""
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        xy = re.findall(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?', r.get('geom') or '')
        if len(xy) != 2: continue
        lat, lon = float(xy[0]), float(xy[1])
        if abs(lat) > 90: lat, lon = lon, lat
        d = r.get('height_end_date') or ''
        out.append((r.get('FID'), [round(lon, 7), round(lat, 7), num(r.get('height_m')), num(r.get('canopy_radius_m')),
                                   int(d[:4]) if d[:4].isdigit() else None]))
    return out


def by_cell(points, x0, x1, y0, y1):
    """Points grouped by cell, every cell of the range present (empty where the layer has none), a point outside it dropped
    (one on a tile's edge comes in both tiles' answers and belongs to one cell)."""
    out = {(x, y): [] for x in range(x0, x1) for y in range(y0, y1)}
    for p in points:
        c = cell_of(p[0], p[1])
        if c in out: out[c].append(p)
    return out


def _get(ses, params, tries=6):
    for t in range(tries):
        try:
            r = ses.get(WFS, params=params, timeout=180)
            r.raise_for_status()
            if not r.headers.get('Content-Type', '').startswith('text/csv'): raise ValueError(f'not CSV: {r.text[:200]}')
            return r
        except Exception as e:
            if t == tries - 1: raise
            print('vicmap: retrying after', repr(e)[:200], flush=True); time.sleep(15 * 2 ** t)


def fetch(geo, bounds, pause=PAUSE):
    """Every point of the layer inside `bounds`, into misc/vicmap-trees/ (cells already there kept), resuming at the first
    tile not yet marked done; the record of the whole in misc/vicmap-trees.record.json. Returns the record."""
    import requests
    misc = os.path.join(geo, 'misc'); cache = os.path.join(misc, 'vicmap-trees'); marks = os.path.join(misc, 'vicmap-tiles')
    os.makedirs(cache, exist_ok=True); os.makedirs(marks, exist_ok=True)
    ses = requests.Session(); ses.headers.update(UA)
    rec_path = os.path.join(misc, 'vicmap-trees.record.json')
    rec = json.load(open(rec_path)) if os.path.exists(rec_path) else {}
    if 'catalogue' not in rec:   # the layer's record where it is published, read once
        c = ses.get(CATALOGUE, timeout=60).json()['result']
        rec['catalogue'] = dict(url=CATALOGUE, read=datetime.date.today().isoformat(), title=c.get('title'), licence=c.get('license_title'),
                                licence_url=c.get('license_url'), organisation=(c.get('organization') or {}).get('title'),
                                created=c.get('date_created_data_asset'), modified=c.get('metadata_modified'), notes=c.get('notes'),
                                metadata=c.get('full_metadata_url'))
        s, w, n, e = bounds
        h = ses.get(WFS, params=dict(service='WFS', version='2.0.0', request='GetFeature', typeNames=LAYER, resultType='hits',
                                     bbox=f'{s},{w},{n},{e},urn:ogc:def:crs:EPSG::4326'), timeout=120)
        rec['hits'] = int(re.search(r'numberMatched="(\d+)"', h.text).group(1))
        rec['began'] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
        json.dump(rec, open(rec_path, 'w'), indent=1)
    todo = tiles(bounds); t0 = time.time(); done_now = 0
    for k, (X, Y, x0, x1, y0, y1) in enumerate(todo):
        mark = os.path.join(marks, f'{X}_{Y}.json')
        if os.path.exists(mark): continue
        s, w, n, e = y0 * CELL[1], x0 * CELL[0], y1 * CELL[1], x1 * CELL[0]
        base = dict(service='WFS', version='2.0.0', request='GetFeature', typeNames=LAYER, outputFormat='csv', propertyName=FIELDS,
                    bbox=f'{s},{w},{n},{e},urn:ogc:def:crs:EPSG::4326', count=PAGE)
        seen, pts, start, asked, size = set(), [], 0, 0, 0
        while True:
            r = _get(ses, dict(base, startIndex=start)); asked += 1; size += len(r.content)
            rows = parse(r.content.decode('utf-8'))
            for fid, p in rows:
                if fid not in seen: seen.add(fid); pts.append(p)
            start += len(rows); time.sleep(pause)
            if len(rows) < PAGE: break
        cells = by_cell(pts, x0, x1, y0, y1); kept = new = inside = 0
        for (x, y), ps in cells.items():
            f = os.path.join(cache, f'{x}_{y}.json'); inside += len(ps)
            if os.path.exists(f): kept += 1; continue
            json.dump(ps, open(f + '.part', 'w'), separators=(',', ':')); os.replace(f + '.part', f); new += 1
        json.dump(dict(tile=[X, Y], cells=[x0, x1, y0, y1], answered=len(pts), points=inside, bytes=size, requests=asked,
                       cells_written=new, cells_kept=kept, at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')),
                  open(mark, 'w'))
        done_now += 1; el = time.time() - t0; left = sum(not os.path.exists(os.path.join(marks, f'{a}_{b}.json')) for a, b, *_ in todo)
        print(f'vicmap: tile {k + 1} of {len(todo)} ({X},{Y}): {inside} points, {size / 1e6:.1f} MB, {asked} requests; '
              f'{left} tiles left, about {el / done_now * left / 60:.0f} min', flush=True)
    return record(geo, bounds)


def record(geo, bounds):
    """What came: the tiles' marks summed, and the cells' points tallied (heights, radii, years), into the record."""
    misc = os.path.join(geo, 'misc'); marks = os.path.join(misc, 'vicmap-tiles'); rec_path = os.path.join(misc, 'vicmap-trees.record.json')
    rec = json.load(open(rec_path)) if os.path.exists(rec_path) else {}
    ms = [json.load(open(os.path.join(marks, f'{X}_{Y}.json'))) for X, Y, *_ in tiles(bounds) if os.path.exists(os.path.join(marks, f'{X}_{Y}.json'))]
    rec.update(tiles=len(ms), tiles_in_map=len(tiles(bounds)), requests=sum(m['requests'] for m in ms), bytes=sum(m['bytes'] for m in ms),
               answered=sum(m['answered'] for m in ms), points_in_map=sum(m['points'] for m in ms),
               cells_written=sum(m['cells_written'] for m in ms), cells_kept=sum(m['cells_kept'] for m in ms),
               ended=max((m['at'] for m in ms), default=None), wfs=WFS, layer=LAYER, fields=FIELDS, page=PAGE, tile_cells=TILE)
    json.dump(rec, open(rec_path, 'w'), indent=1)
    return rec


# ---- the points as trees: an aerial survey's, for TREES

SOURCE = dict(id='vicmap-tree-urban', name='Vicmap Vegetation – Tree Urban', asof='2017–19', licence='CC BY 4.0', kind='aerial')
# The heights taken for a tree, by the layer's own figures over the map (docs/natural-world/handoff-vicmap-aerial.md). Below:
# crowns seen in the 2019 imagery where the 2017-18 LiDAR found bare ground (trees planted since, or no trees) make a spike
# from 0 to 0.5 m that is gone by 0.75 m; from 1 m the counts climb steadily to the mode at 4.5 m. Above: the tail runs
# unbroken to 80.7 m, almost all of it the Dandenongs' mountain ash, then stops; the nine points beyond (92.8 to 181 m) all
# stand among the CBD's towers.
LOW, HIGH = 1.0, 81.0
WIDEST = 50.0                  # metres: no crown wider is believed (the layer's widest is 35 m), as melbourne_trees.TALLEST
EDGE = 2e-6                    # degrees, about 0.2 m: a point this near a cell's edge may be listed by both cells


def believed(h):
    """Whether a point's height (m) is a tree's: LOW to HIGH, both kept. None or NaN is not."""
    return h is not None and LOW <= h <= HIGH


def twice(points, edge=EDGE):
    """The indices of the points that repeat an earlier one: the same height and radius within `edge` degrees, near a cell's
    edge. ArcGIS answers for a cell with the points on its edges, so a point on the line between two cells it fetched is in
    both; where one cell came from ArcGIS and the next from the WFS, the two copies differ in the seventh decimal."""
    def near(v, size): f = v / size; return abs(f - round(f)) * size < edge
    cand = [i for i, p in enumerate(points) if near(p[0], CELL[0]) or near(p[1], CELL[1])]
    seen, out = {}, set()
    for i in cand:
        p = points[i]; kx, ky = round(p[0] / edge), round(p[1] / edge); hit = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in seen.get((kx + dx, ky + dy), ()):
                    q = points[j]
                    if abs(q[0] - p[0]) <= edge and abs(q[1] - p[1]) <= edge and q[2] == p[2] and q[3] == p[3]: hit = True
        if hit: out.add(i)
        else: seen.setdefault((kx, ky), []).append(i)
    return out


def home(geo):
    """The city's own cache, where the survey is fetched once for the whole map: a box bake's cache (.geo/<id>/box-*, as
    tools/bake.sh makes it) lies inside it."""
    g = os.path.normpath(geo)
    return os.path.dirname(g) if os.path.basename(g).startswith('box-') else g


def missing_cells(geo, bounds):
    """The cells over `bounds` not yet fetched."""
    cache = os.path.join(home(geo), 'misc', 'vicmap-trees'); x0, x1, y0, y1 = cell_range(bounds)
    return [(x, y) for x in range(x0, x1) for y in range(y0, y1) if not os.path.exists(os.path.join(cache, f'{x}_{y}.json'))]


def load(geo, bounds):
    """Every fetched point inside `bounds` (south, west, north, east), once, as an (n, 5) array: lon, lat, height m, canopy
    radius m, year of the LiDAR (NaN where the layer gives none). Refuses when a cell over `bounds` was never fetched, since
    a hole in the survey would read as a place without trees."""
    import numpy as np
    gone = missing_cells(geo, bounds)
    if gone: raise SystemExit(f'vicmap: {len(gone)} cells of the map not fetched (the first {gone[0]}); run: python tools/bake/cities/vicmap_trees.py fetch {geo}')
    cache = os.path.join(home(geo), 'misc', 'vicmap-trees'); x0, x1, y0, y1 = cell_range(bounds); parts = []
    for x in range(x0, x1):
        for y in range(y0, y1):
            with open(os.path.join(cache, f'{x}_{y}.json')) as f: a = json.load(f)
            if a: parts.append(np.array(a, 'f8').reshape(-1, 5))
    a = np.concatenate(parts) if parts else np.zeros((0, 5))
    s, w, n, e = bounds
    a = a[(a[:, 0] >= w) & (a[:, 0] <= e) & (a[:, 1] >= s) & (a[:, 1] <= n)]
    rep = sorted(twice(a.tolist()))
    return np.delete(a, rep, axis=0) if rep else a


def trees(geo, bounds, src):
    """The layer's points inside `bounds` whose height is believed, as the contract's arrays for an aerial survey: lon, lat,
    h, crown (twice the canopy radius; NaN where none, or wider than WIDEST), name and common empty, basis 2 (observed), src
    the survey's index in TREE_SOURCES, hsrc 0 (the survey measured the height itself). A crown over TOWER m beside a
    building of its own height (towers()) is the building's edge and is left out. The masks (roads, roofs, rail, water) and
    the council's tree that replaces a crown are the bake's."""
    import numpy as np
    a = load(geo, bounds)
    a = a[(a[:, 2] >= LOW) & (a[:, 2] <= HIGH)]   # NaN fails both
    tall = np.flatnonzero(a[:, 2] > TOWER)
    if len(tall):
        from geo import fwd
        x, y = fwd(a[tall, 0], a[tall, 1]); gone = tall[towers(np.asarray(x, 'f8'), np.asarray(y, 'f8'), a[tall, 2], *tall_buildings(geo))]
        STATS['towers'] = len(gone); STATS['tower_points'] = a[gone, :3].tolist()
        print(f'vicmap: {len(gone)} crowns over {TOWER:g} m beside a building of their own height left out', flush=True)
        a = np.delete(a, gone, axis=0)
    n = len(a); crown = 2 * a[:, 3]
    crown[~((crown > 0) & (crown <= WIDEST))] = np.nan
    return dict(lon=a[:, 0].copy(), lat=a[:, 1].copy(), h=a[:, 2].astype('f4'), crown=crown.astype('f4'), name=np.full(n, '', object),
                common=np.full(n, '', object), basis=np.full(n, 2, 'u1'), src=np.full(n, src, 'u1'), hsrc=np.zeros(n, 'u1'))


# ---- towers' edges: a tall crown beside a building as tall is the building, measured as a tree

TOWER = 30.0                   # metres: a crown taller is checked against the buildings beside it
BESIDE = 6.0                   # metres from a building's outline
LIKE = 0.25                    # the building's height within this share of the crown's
TALL = 25.0                    # metres: the buildings checked, none lower
STATS = {}                     # what the last reading left out, for the bake's log and the hand-over
_TALL = {}


def towers(x, y, h, geoms, heights, beside=BESIDE, like=LIKE):
    """Which crowns (x, y in metres, h their heights) stand within `beside` m of a building (shapely outlines in the same
    metres, with their heights) whose height is within `like` of the crown's: a boolean array. Beside the CBD's towers the
    LiDAR's canopy model caught a wall or a roof's edge, and the crown found there carries the building's height."""
    import numpy as np, shapely
    out = np.zeros(len(x), bool)
    if not len(x) or not len(geoms): return out
    pi, bi = shapely.STRtree(geoms).query(shapely.points(x, y), predicate='dwithin', distance=beside)
    ok = np.abs(np.asarray(heights, 'f8')[bi] - np.asarray(h, 'f8')[pi]) <= like * np.asarray(h, 'f8')[pi]
    out[pi[ok]] = True
    return out


def tall_buildings(geo):
    """The buildings TALL m or taller, as outlines in the bake's metres and their heights: Overture's (its height, or its
    floors at 3.3 m), and the City of Melbourne's 2023 survey (structure_max_elevation less footprint_min_elevation)."""
    import numpy as np, shapely
    if geo in _TALL: return _TALL[geo]
    from geo import fwd
    gs, hs = [], []
    path = os.path.join(home(geo), 'overture', 'building.parquet')
    if os.path.exists(path):
        import duckdb
        rows = duckdb.connect().execute(f"select coalesce(height, num_floors * 3.3) h, wkb from '{path}' where coalesce(height, num_floors * 3.3) >= {TALL}").fetchall()
        gs += list(shapely.from_wkb([bytes(r[1]) for r in rows])); hs += [r[0] for r in rows]
    path = os.path.join(home(geo), 'misc', 'com_footprints_2023.geojson')
    if os.path.exists(path):
        from shapely.geometry import shape
        for f in json.load(open(path)).get('features', []):
            p = f.get('properties') or {}
            try: h = float(p['structure_max_elevation']) - float(p['footprint_min_elevation'])
            except (KeyError, TypeError, ValueError): continue
            if h >= TALL and f.get('geometry'): gs.append(shape(f['geometry'])); hs.append(h)
    g = shapely.transform(np.array(gs, object), lambda c: np.column_stack(fwd(c[:, 0], c[:, 1]))) if gs else np.zeros(0, object)
    _TALL[geo] = (g, np.array(hs, 'f8'))
    return _TALL[geo]


# ---- where the survey reaches: TREE_COVER

COVER = 10                     # cover cells to a cell a side: 0.0005 by 0.0004 degrees, about 44 by 44 m
CLOSE = 7                      # cover cells, about 300 m: a gap narrower than twice this between the survey's points is inside it
EDGE_GAP = 45                  # cover cells, about 2 km: a stretch of the map's edge this short, between two the survey reaches


def disc(r):
    """The offsets (dy, dx) within r of the centre."""
    return [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dx * dx + dy * dy <= r * r]


def dilate(m, r):
    """A 2-D grid of booleans grown by a disc of radius r cells; nothing beyond the grid's edge counts."""
    import numpy as np
    if r <= 0: return m.copy()
    H, W = m.shape; p = np.zeros((H + 2 * r, W + 2 * r), bool); p[r:r + H, r:r + W] = m; out = np.zeros_like(m, bool)
    for dy, dx in disc(r): out |= p[r + dy:r + dy + H, r + dx:r + dx + W]
    return out


def close(m, r):
    """m closed by a disc of radius r: every gap narrower than about 2r between its cells filled. Beyond the grid's edge
    counts as closed, so the edge does not wear the result away."""
    return ~dilate(~dilate(m, r), r)


def bridge(v, longest):
    """A row of booleans with every run of False no longer than `longest` between two Trues made True; a run at either end
    stays as it is."""
    out = v.copy(); idx = [i for i, x in enumerate(v) if x]
    for a, b in zip(idx, idx[1:]):
        if 1 < b - a <= longest + 1: out[a + 1:b] = True
    return out


def fill(m, edge_gap=0):
    """m with every region of False that does not reach the grid's edge (through its four neighbours) made True. With
    `edge_gap`, a stretch of the edge that short between two Trues on it counts as closed too, as if m went on beyond."""
    import collections
    import numpy as np
    if edge_gap:
        H, W = m.shape; p = np.zeros((H + 2, W + 2), bool); p[1:-1, 1:-1] = m
        p[0, 1:-1] = bridge(m[0], edge_gap); p[-1, 1:-1] = bridge(m[-1], edge_gap)
        p[1:-1, 0] = bridge(m[:, 0], edge_gap); p[1:-1, -1] = bridge(m[:, -1], edge_gap)
        return fill(p)[1:-1, 1:-1] | m
    H, W = m.shape; out = ~m.copy(); seen = np.zeros_like(out); q = collections.deque()
    for r, c in [(0, c) for c in range(W)] + [(H - 1, c) for c in range(W)] + [(r, 0) for r in range(H)] + [(r, W - 1) for r in range(H)]:
        if out[r, c] and not seen[r, c]: seen[r, c] = True; q.append((r, c))
    while q:
        r, c = q.popleft()
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= rr < H and 0 <= cc < W and out[rr, cc] and not seen[rr, cc]: seen[rr, cc] = True; q.append((rr, cc))
    return m | (out & ~seen)


def reach(occ, wet=None, r=CLOSE, edge_gap=EDGE_GAP):
    """Where the survey reaches, from `occ` (a grid of the cells holding one of its points, rows north to south) and `wet`
    (the cells in the sea): the two together closed by a disc of r cells, then every hole filled, a hole cut by the grid's
    edge for less than `edge_gap` cells too. The sea counts as reached, so treeless land between the survey's trees and
    the shore is inside it; the sea itself comes back covered as well, where the bake places no trees anyway."""
    base = occ | wet if wet is not None else occ
    return fill(close(base, r), edge_gap)


def counts(geo, bounds, k=COVER):
    """The layer's points (all of them, believed or not) counted on the cover's grid over `bounds`: an array of rows north to
    south, and the grid's (south, west, north, east)."""
    import numpy as np
    gone = missing_cells(geo, bounds)
    if gone: raise SystemExit(f'vicmap: {len(gone)} cells of the map not fetched (the first {gone[0]}); run: python tools/bake/cities/vicmap_trees.py fetch {geo}')
    x0, x1, y0, y1 = cell_range(bounds); W, H = (x1 - x0) * k, (y1 - y0) * k; n = np.zeros((H, W), 'i4')
    cache = os.path.join(home(geo), 'misc', 'vicmap-trees')
    for x in range(x0, x1):
        for y in range(y0, y1):
            with open(os.path.join(cache, f'{x}_{y}.json')) as f: a = json.load(f)
            if not a: continue
            a = np.array([p[:2] for p in a], 'f8')
            c = np.floor((a[:, 0] / CELL[0] - x0) * k).astype(int); r = np.floor((y1 - a[:, 1] / CELL[1]) * k).astype(int)
            ok = (c >= 0) & (c < W) & (r >= 0) & (r < H)
            np.add.at(n, (r[ok], c[ok]), 1)
    return n, (y0 * CELL[1], x0 * CELL[0], y1 * CELL[1], x1 * CELL[0])


def sea(geo, edges, shape):
    """The cover cells whose middle lies in the sea, from Overture's ocean (overture/water.parquet), as the bake reads it for
    its coast; None where it is not there."""
    import numpy as np
    path = os.path.join(home(geo), 'overture', 'water.parquet')
    if not os.path.exists(path): return None
    import duckdb, shapely
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    rows = duckdb.connect().execute(f"select wkb from '{path}' where subtype = 'ocean'").fetchall()
    gs = [g if g.is_valid else g.buffer(0) for g in shapely.from_wkb([bytes(r[0]) for r in rows])]
    gs = [g for g in gs if not g.is_empty]
    if not gs: return np.zeros(shape, bool)
    s, w, n, e = edges; H, W = shape
    return rasterize([(g, 1) for g in gs], out_shape=shape, transform=Affine((e - w) / W, 0, w, 0, -(n - s) / H, n), dtype='u1').astype(bool)


# Where the survey is thin against what the bake would draw, it did not see the trees there: estates built after its imagery
# of 2019, and forest whose closed canopy it splits into few crowns (it says it misses trees in dense canopy). There the
# bake draws its own. Counted within SPARSE m of a cell, its points (believed or not) are fewer than SHARE of the trees a
# square kilometre the bake draws of its own on that land: in residential land TREE_LAND's one to 600 m² (bake.py), in a
# wood the cap of 5,200 to a tile of a square kilometre, which binds long before TREE_LAND's one to 50 m². Parks, sports
# grounds and the grassland reserves (land use 'reserve') stay covered, bare where the survey found them bare.
SPARSE = 250.0                 # metres
SHARE = 0.2                    # a fifth
DRAWN = {'residential': 1e6 / 600, 'wood': 5200.0}
# bake.py's area_order: its land-use classes, painted in this order, the later over the earlier (a test keeps them alike)
AREA_ORDER = ['residential', 'commercial', 'industrial', 'campus', 'aerodrome', 'railyard', 'cemetery', 'reserve', 'park', 'golf', 'wetland', 'wood', 'scrub', 'grass', 'beach', 'rock', 'construction', 'parking', 'apron', 'plaza', 'track', 'pitch', 'playground', 'pool']


def density(n, dy, dx, r=SPARSE):
    """Points a square kilometre within r m of each cell's middle, from n (points a cell, cells dy by dx m); only cells
    inside the grid count, so its edge does not thin it."""
    import numpy as np
    H, W = n.shape; ry, rx = int(r // dy), int(r // dx)
    offs = [(i, j) for i in range(-ry, ry + 1) for j in range(-rx, rx + 1) if (i * dy) ** 2 + (j * dx) ** 2 <= r * r]
    P = np.zeros((H + 2 * ry, W + 2 * rx)); P[ry:ry + H, rx:rx + W] = n
    O = np.zeros_like(P); O[ry:ry + H, rx:rx + W] = 1
    tot, cnt = np.zeros((H, W)), np.zeros((H, W))
    for i, j in offs: tot += P[ry + i:ry + i + H, rx + j:rx + j + W]; cnt += O[ry + i:ry + i + H, rx + j:rx + j + W]
    return tot / (cnt * dy * dx / 1e6)


def thin(n, lu, dy, dx):
    """The cells, by land use ('residential' and 'wood'), where the survey's points are fewer than SHARE of what the bake
    draws there (DRAWN): {class: boolean grid}. lu holds AREA_ORDER's index + 1 for each cell, 0 for none."""
    d = density(n, dy, dx)
    return {k: (lu == AREA_ORDER.index(k) + 1) & (d < SHARE * v) for k, v in DRAWN.items()}


def landuse(geo, edges, shape):
    """The bake's land use on the cover's grid (each cell by its middle), as bake.py reads it from osm/layers.pkl: AREA_ORDER's
    index + 1, 0 for none; None where the layers are not there."""
    import pickle
    import numpy as np, shapely
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    from geo import fwd
    path = os.path.join(home(geo), 'osm', 'layers.pkl')
    if not os.path.exists(path): return None
    with open(path, 'rb') as f: L = pickle.load(f)
    A = sorted([(p, c) for g, c, *_ in L.get('area', []) for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > 20 and c in AREA_ORDER],
               key=lambda a: (AREA_ORDER.index(a[1]), -a[0].area))
    s, w, n, e = edges; H, W = shape; X0, Y0 = fwd(w, s); X1, Y1 = fwd(e, n); X0, Y0, X1, Y1 = (float(v) for v in (X0, Y0, X1, Y1))
    if not A: return np.zeros(shape, 'u1')
    return rasterize([(p, AREA_ORDER.index(c) + 1) for p, c in A], out_shape=shape, transform=Affine((X1 - X0) / W, 0, X0, 0, -(Y1 - Y0) / H, Y1), dtype='u1')


_COVER = {}


def cover(geo, bounds):
    """TREE_COVER: where the survey reaches inside `bounds`, as the contract has it: {south, west, north, east, grid}, the
    grid of 0 and 1 (uint8), rows north to south, columns west to east, cells of 0.0005 by 0.0004 degrees: its points and
    the sea closed and filled (reach()), less the residential land and the woods where it is thin (thin()). Worked out over
    the whole map, then cut to the cells over `bounds`, so a box bakes as the whole city would."""
    import numpy as np
    from geo import CITY
    b = CITY['bounds']; whole = (b['south'], b['west'], b['north'], b['east'])
    if geo not in _COVER:
        n, edges = counts(geo, whole)
        g = reach(n > 0, sea(geo, edges, n.shape)); lu = landuse(geo, edges, n.shape)
        if lu is not None:
            from geo import fwd
            s, w, nn, e = edges; X0, Y0 = fwd(w, s); X1, Y1 = fwd(e, nn)
            dx, dy = (float(X1) - float(X0)) / n.shape[1], (float(Y1) - float(Y0)) / n.shape[0]
            th = thin(n, lu, dy, dx)
            for k, m in th.items(): STATS[f'thin_{k}_km2'] = float((g & m).sum() * dx * dy / 1e6)
            print('vicmap: the cover leaves out where the survey is thin: ' + ', '.join(f'{k} {STATS[f"thin_{k}_km2"]:.1f} km2' for k in th), flush=True)
            for m in th.values(): g = g & ~m
        _COVER[geo] = (g, edges)
    return cut_grid(*_COVER[geo], bounds)


def cut_grid(g, edges, bounds):
    """The cells of grid `g` (rows north to south over `edges`, south, west, north, east) that lie over `bounds`, as the
    contract's {south, west, north, east, grid}, the edges those of the cells kept."""
    s, w, n, e = edges; H, W = g.shape; dy, dx = (n - s) / H, (e - w) / W; S, Wb, N, E = bounds
    r0 = max(0, math.floor((n - N) / dy + EPS)); r1 = min(H, math.ceil((n - S) / dy - EPS))
    c0 = max(0, math.floor((Wb - w) / dx + EPS)); c1 = min(W, math.ceil((E - w) / dx - EPS))
    return dict(south=n - r1 * dy, west=w + c0 * dx, north=n - r0 * dy, east=w + c1 * dx, grid=g[r0:r1, c0:c1].astype('u1'))


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    if len(sys.argv) >= 3 and sys.argv[1] == 'fetch':
        b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'shared', 'cities', 'melbourne.json')))['bounds']
        print(json.dumps(fetch(sys.argv[2], (b['south'], b['west'], b['north'], b['east'])), indent=1))
    else:
        print(__doc__)
