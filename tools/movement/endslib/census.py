"""Residents, jobs and the journey to work, from the Census, on the 100 m grid.

Residents are the 2021 mesh-block counts. Jobs are the 2021 Working Population Profile's employed people by place-of-work
SA2, spread inside each SA2 over the floor area of buildings in its non-residential mesh blocks, and, where a council's
block survey covers an SA2, over that survey's jobs instead. Walkers and riders to work are the 2016 counts (the last
Census before the lockdowns), each 2016 SA2's count spread over its 2016 shape by where the 2021 Census puts the employed
residents (by home) or the jobs (by workplace).
"""
import csv, io, os, sys, zipfile
import numpy as np
from . import sources
from .grid import Grid, share_by_weight
from .xlsx import sheets, rows

NONRES = {'Commercial', 'Education', 'Hospital/Medical', 'Industrial', 'Primary Production', 'Transport', 'Other'}
# The State parts of the national packs: pseudo-areas with no place (no usual address, migratory, offshore, not stated)
def is_pseudo(code): return code[1:5] in ('9999', '9797')


def log(*a): print(*a, file=sys.stderr)


def zcsv(zpath, suffix, keep):
    """Rows of the CSV in a zip whose name ends with suffix, as {key: {col: float}} for the columns in keep."""
    zf = zipfile.ZipFile(zpath)
    name = [n for n in zf.namelist() if n.endswith(suffix)][0]
    r = csv.reader(io.TextIOWrapper(zf.open(name), encoding='utf-8-sig'))
    h = next(r)
    ix = [h.index(k) for k in keep]
    return {row[0]: [float(row[i] or 0) for i in ix] for row in r}


def read_shapes(zpath, shp, where, cols):
    import duckdb, shapely
    c = duckdb.connect(); c.execute('install spatial; load spatial')
    q = f"select {', '.join(cols)}, wkb_geometry from ST_Read('/vsizip/{zpath}/{shp}', keep_wkb=true) where {where}"
    rs = c.execute(q).fetchall()
    attrs = {k: np.array([r[i] for r in rs], dtype=object) for i, k in enumerate(cols)}
    geoms = shapely.from_wkb([bytes(r[-1]) if r[-1] is not None else None for r in rs])
    return attrs, geoms


def to_local(grid, geoms):
    import shapely
    return shapely.transform(geoms, lambda c: np.column_stack(grid.fwd(c[:, 0], c[:, 1])))


def rasterize(grid, geoms, ids):
    """Fine raster of ids+1 (0 for none), row 0 at the south."""
    from rasterio.features import rasterize as rz
    shapes = [(g, int(i) + 1) for g, i in zip(geoms, ids) if g is not None and not g.is_empty]
    a = rz(shapes, out_shape=(grid.fh, grid.fw), transform=grid.fine_transform(), fill=0, dtype='int32', all_touched=False)
    return a[::-1].copy()


def read_mb_counts(dl, ste):
    """Persons and dwellings by mesh block: the national workbook's two tables for the State (Table 1 and 1.1 for NSW)."""
    out = {}
    for name, sh in sheets(sources.path(dl, 'mb_counts')).items():
        if name not in (f'Table {ste}', f'Table {ste}.1'): continue
        hdr = None
        for r in rows(sh):
            if hdr is None:
                if r and r[0] == 'MB_CODE_2021': hdr = r
                continue
            if len(r) < 6 or r[0] is None or r[5] is None: continue
            if str(int(r[5])) != ste: continue
            out[str(r[0]).split('.')[0]] = (str(r[1]), float(r[2] or 0), float(r[3] or 0), float(r[4] or 0))
    return out


class Census:
    def __init__(self, city, dl, cache):
        import shapely
        self.city, self.dl, self.cache = city, dl, cache
        self.grid = g = Grid(city)
        self.ste, self.st = sources.STATE[city]
        self.ncell = g.w * g.h
        fi = np.arange(g.fh * g.fw)
        fr, fc = fi // g.fw, fi % g.fw
        self.coarse_idx = ((fr // g.k) * g.w + fc // g.k).astype(np.int64)
        self.fine_in_box = g.fine_box_mask().ravel()
        X0, N0, X1, N1 = g.box
        self.boxpoly = shapely.box(X0, N0, X1, N1)

        log('  mesh blocks')
        a, geoms = read_shapes(sources.path(dl, 'mb_shp'), 'MB_2021_AUST_GDA2020.shp', f"STE_CODE21 = '{self.ste}'",
                               ['MB_CODE21', 'MB_CAT21', 'SA1_CODE21', 'SA2_CODE21', 'SA2_NAME21', 'SA3_CODE21', 'SA3_NAME21', 'GCC_CODE21', 'GCC_NAME21', 'AREASQKM21'])
        self.mb = a
        self.mb_geom = to_local(g, geoms)
        ok = ~shapely.is_empty(self.mb_geom) & ~shapely.is_missing(self.mb_geom)
        rep = shapely.point_on_surface(np.where(ok, self.mb_geom, shapely.Point(1e9, 1e9)))
        self.mb_x, self.mb_n = shapely.get_x(rep), shapely.get_y(rep)
        self.mb_rep_in = g.in_box(self.mb_x, self.mb_n) & ok
        self.mb_area = np.nan_to_num(np.array([v if v is not None else 0 for v in a['AREASQKM21']], float))
        self.mb_nonres = np.array([c in NONRES for c in a['MB_CAT21']])
        hit = ok & shapely.intersects(self.mb_geom, self.boxpoly)
        # the share of each block inside the box, by area: the Census's own count for the box is the blocks' counts so shared
        inter = np.zeros(len(hit))
        inter[hit] = shapely.area(shapely.intersection(self.mb_geom[hit], self.boxpoly)) / np.maximum(shapely.area(self.mb_geom[hit]), 1e-9)
        self.mb_box_share = inter
        n = len(self.mb_geom)
        log(f'  {n} mesh blocks in {self.st}, {hit.sum()} touch the box')
        r = rasterize(g, self.mb_geom[hit], np.nonzero(hit)[0]).ravel().astype(np.int64) - 1
        r[~self.fine_in_box] = -1
        self.pix_mb = r
        self.mb_npix = np.bincount(r[r >= 0], minlength=n)
        # a block too small to hold a pixel's centre is placed at its representative point
        self.mb_point = (self.mb_npix == 0) & self.mb_rep_in
        pr, pc = g.rc(self.mb_x, self.mb_n)
        self.mb_cell = np.where(pr >= 0, pr * g.w + pc, -1)

        log('  mesh block counts')
        counts = read_mb_counts(dl, self.ste)
        codes = self.mb['MB_CODE21']
        self.persons = np.array([counts.get(c, (None, 0, 0, 0))[3] for c in codes])
        self.dwellings = np.array([counts.get(c, (None, 0, 0, 0))[2] for c in codes])
        self.counts_state_persons = sum(v[3] for v in counts.values())
        self.counts_missing = sum(1 for c in codes if c not in counts)

    # -- placing values held by mesh blocks
    def place_mb(self, values):
        """A value per mesh block shared over its pixels, and at its point where it holds none; the 100 m array."""
        g = self.grid
        # a block that runs out of the box keeps only the part of its count its area in the box holds
        per = np.where(self.mb_npix > 0, values * self.mb_box_share / np.maximum(self.mb_npix, 1), 0.0)
        ok = self.pix_mb >= 0
        out = np.bincount(self.coarse_idx[ok], weights=per[self.pix_mb[ok]], minlength=self.ncell)
        p = self.mb_point & (self.mb_cell >= 0)
        out += np.bincount(self.mb_cell[p], weights=np.asarray(values, float)[p], minlength=self.ncell)
        return out.reshape(g.h, g.w)

    def pix_value(self, values):
        """A value per mesh block shared evenly over its pixels: the fine raster, flattened."""
        per = np.where(self.mb_npix > 0, values * self.mb_box_share / np.maximum(self.mb_npix, 1), 0.0)
        out = np.zeros(len(self.pix_mb))
        ok = self.pix_mb >= 0
        out[ok] = per[self.pix_mb[ok]]
        return out

    # -- residents
    def residents(self):
        a = self.place_mb(self.persons)
        box_count = float((self.persons * self.mb_box_share).sum())
        rep_count = float(self.persons[self.mb_rep_in].sum())
        return a, {'grid': float(a.sum()), 'censusBox': box_count, 'censusRepPoints': rep_count, 'stateMeshBlocks': float(self.persons.sum()),
                   'stateWorkbook': self.counts_state_persons, 'blocksWithoutCount': self.counts_missing}

    def state_g01_total(self):
        """Persons usually resident in the State, from the 2021 General Community Profile (G01, by SA1): the published count."""
        d = zcsv(sources.path(self.dl, f'gcp2021_{self.st.lower()}'), f'G01_{self.st}_SA1.csv', ['Tot_P_P'])
        return sum(v[0] for v in d.values())

    # -- employed residents, 2021, by mesh block (SA1 counts shared by persons)
    def employed_2021(self):
        d = zcsv(sources.path(self.dl, f'gcp2021_{self.st.lower()}'), f'G62_{self.st}_SA1.csv',
                 ['Tot_P', 'One_method_Walked_only_P', 'One_method_Bicycle_P', 'Worked_home_P'])
        sa1 = self.mb['SA1_CODE21']
        keys = {k: i for i, k in enumerate(sorted(set(sa1)))}
        ix = np.array([keys[s] for s in sa1])
        pers_sa1 = np.bincount(ix, weights=self.persons, minlength=len(keys))
        nmb_sa1 = np.bincount(ix, minlength=len(keys))
        tot = np.array([d.get(k, [0, 0, 0, 0])[0] for k in sorted(keys)])
        share = np.where(pers_sa1[ix] > 0, self.persons / np.maximum(pers_sa1[ix], 1e-9), 1.0 / nmb_sa1[ix])
        emp = tot[ix] * share
        totals = {k: sum(v[i] for v in d.values()) for i, k in enumerate(['employed', 'walkedOnly', 'bicycleOnly', 'workedAtHome'])}
        return emp, totals

    # -- jobs, 2021
    def floor_pixels(self, building_parquet):
        """Building floor area (footprint by storeys) at each fine pixel, each building at its centroid."""
        import duckdb, shapely
        c = duckdb.connect()
        rs = c.execute(f"select wkb, height, num_floors from '{building_parquet}'").fetchall()
        geoms = to_local(self.grid, shapely.from_wkb([bytes(r[0]) for r in rs]))
        h = np.array([r[1] if r[1] is not None else np.nan for r in rs], float)
        fl = np.array([r[2] if r[2] is not None else np.nan for r in rs], float)
        storeys = np.where(np.isfinite(fl) & (fl > 0), fl, np.where(np.isfinite(h) & (h > 0), np.maximum(1, np.round(h / 3.5)), 1))
        area = shapely.area(geoms)
        cen = shapely.centroid(geoms)
        x, n = shapely.get_x(cen), shapely.get_y(cen)
        g = self.grid
        c_ = np.floor((x - g.x0) / g.fine).astype(np.int64); r_ = np.floor((n - g.n0) / g.fine).astype(np.int64)
        ok = (c_ >= 0) & (c_ < g.fw) & (r_ >= 0) & (r_ < g.fh)
        return np.bincount((r_ * g.fw + c_)[ok], weights=(area * storeys)[ok], minlength=g.fh * g.fw), {'buildings': int(ok.sum()), 'floorArea': float((area * storeys)[ok].sum())}

    def sa2_index(self):
        codes = sorted(set(self.mb['SA2_CODE21']))
        return codes, {c: i for i, c in enumerate(codes)}

    def jobs_2021(self, floor_pix, survey=None):
        """Jobs by place of work. survey: (fine-pixel jobs from a council's block survey, name) or None."""
        wpp = zcsv(sources.path(self.dl, f'wpp2021_{self.st.lower()}'), f'W22E_{self.st}_POW_SA2.csv', ['P_Tot_Tot'])
        codes, idx = self.sa2_index()
        mb_sa2 = np.array([idx[s] for s in self.mb['SA2_CODE21']])
        total = np.array([wpp.get(c, [0])[0] for c in codes])
        nowhere = sum(v[0] for k, v in wpp.items() if k not in idx or is_pseudo(k))
        cat = self.mb['MB_CAT21']
        nonres = np.array([c in NONRES for c in cat])
        # the share of each SA2's jobs in the box: by its non-residential land, its blocks placed by their points
        land = self.mb_area * nonres
        land_all = np.bincount(mb_sa2, weights=land, minlength=len(codes))
        land_in = np.bincount(mb_sa2, weights=land * self.mb_rep_in, minlength=len(codes))
        area_all = np.bincount(mb_sa2, weights=self.mb_area, minlength=len(codes))
        area_in = np.bincount(mb_sa2, weights=self.mb_area * self.mb_rep_in, minlength=len(codes))
        inbox = np.where(land_all > 0, land_in / np.maximum(land_all, 1e-12), area_in / np.maximum(area_all, 1e-12))
        pix_sa2 = np.where(self.pix_mb >= 0, mb_sa2[np.maximum(self.pix_mb, 0)], -1)
        pix_nonres = np.where(self.pix_mb >= 0, nonres[np.maximum(self.pix_mb, 0)], False)
        w = floor_pix * pix_nonres
        # an SA2 with no non-residential floor shares its jobs over all its floor
        ok = pix_sa2 >= 0
        wsum = np.bincount(pix_sa2[ok], weights=w[ok], minlength=len(codes))
        w = np.where((pix_sa2 >= 0) & (wsum[np.maximum(pix_sa2, 0)] <= 0), floor_pix, w)
        sharpened = []
        if survey is not None:
            sjobs, sname = survey
            # where the survey holds most of an SA2's floor, its jobs are the weights (and floor elsewhere in the SA2 at the
            # survey's jobs per square metre)
            fl_all = np.bincount(pix_sa2[ok], weights=floor_pix[ok], minlength=len(codes))
            cov = sjobs > 0
            fl_cov = np.bincount(pix_sa2[ok], weights=(floor_pix * cov)[ok], minlength=len(codes))
            jobs_cov = np.bincount(pix_sa2[ok], weights=sjobs[ok], minlength=len(codes))
            frac = fl_cov / np.maximum(fl_all, 1e-9)
            use = (frac >= 0.8) & (jobs_cov > 0)
            rate = jobs_cov / np.maximum(fl_cov, 1e-9)
            u = (pix_sa2 >= 0) & use[np.maximum(pix_sa2, 0)]
            w = np.where(u, np.where(cov, sjobs, floor_pix * rate[np.maximum(pix_sa2, 0)]), w)
            sharpened = [codes[i] for i in np.nonzero(use)[0]]
        arr, placed = share_by_weight(total, pix_sa2, w, self.coarse_idx, self.ncell, inbox)
        # the jobs on each fine pixel, for the 2016 counts by workplace to be spread by
        okp = pix_sa2 >= 0
        wsum = np.bincount(pix_sa2[okp], weights=w[okp], minlength=len(codes)); nsum = np.bincount(pix_sa2[okp], minlength=len(codes))
        t = total * inbox
        self.jobs_pix = np.zeros(len(w))
        sa = pix_sa2[okp]
        self.jobs_pix[okp] = np.where(wsum[sa] > 0, w[okp] * t[sa] / np.maximum(wsum[sa], 1e-12), t[sa] / np.maximum(nsum[sa], 1))
        info = {'statePublished': float(sum(v[0] for v in wpp.values())), 'noPlace': float(nowhere), 'grid': float(arr.sum()),
                'sa2sInBox': int((inbox > 0).sum()), 'publishedInBox': float((total * inbox).sum()),
                'publishedWhollyInBox': float(total[inbox >= 0.999].sum()), 'sharpenedSA2': sharpened}
        return arr.reshape(self.grid.h, self.grid.w), info, total, codes

    # -- the journey to work, 2016 counts on 2021 places
    def sa2_2016(self):
        import shapely
        if hasattr(self, '_s16'): return self._s16
        a, geoms = read_shapes(sources.path(self.dl, 'sa2_2016_shp'), 'SA2_2016_AUST.shp', f"STE_CODE16 = '{self.ste}'", ['SA2_MAIN16', 'SA2_NAME16'])
        geoms = to_local(self.grid, geoms)
        ok = ~shapely.is_missing(geoms) & ~shapely.is_empty(geoms)
        codes = list(a['SA2_MAIN16'])
        hit = ok & shapely.intersects(np.where(ok, geoms, shapely.Point(1e9, 1e9)), self.boxpoly)
        r = rasterize(self.grid, geoms[hit], np.nonzero(hit)[0]).ravel().astype(np.int64) - 1
        r[~self.fine_in_box] = -1
        # each 2021 mesh block in the 2016 SA2 its point falls in
        tree = shapely.STRtree(np.where(ok, geoms, shapely.Point(1e9, 1e9)))
        pts = shapely.points(self.mb_x, self.mb_n)
        pi, gi = tree.query(pts, predicate='within')
        mb16 = np.full(len(pts), -1); mb16[pi] = gi
        self.sa2_2016_names = [str(x) for x in a['SA2_NAME16']]
        self._s16 = (codes, {c: i for i, c in enumerate(codes)}, r, mb16)
        return self._s16

    def journey_2016(self, by, weight_pix, weight_mb):
        """Walkers and riders to work in 2016, by home (G59, usual residence) or by workplace (W22D, place of work),
        spread over each 2016 SA2 by a 2021 weight: weight_pix on the fine pixels, weight_mb by mesh block (for each SA2's
        share in the box). Also returns, for each mode, (SA2, 100 m cell, people) wherever an SA2 and a cell meet, and each
        SA2's share in the box: the zones the journeys from home to work run between (journeys.py)."""
        codes, idx, pix16, mb16 = self.sa2_2016()
        if by == 'home':
            d = zcsv(sources.path(self.dl, f'gcp2016_{self.st.lower()}'), f'G59_{self.st}_SA2.csv', ['One_method_Walked_only_P', 'One_method_Bicycle_P', 'Tot_P'])
        else:
            d = zcsv(sources.path(self.dl, f'wpp2016_{self.st.lower()}'), f'W22D_{self.st}_SA2.csv', ['P_M1_WlkOnly_Tot', 'P_M1_Bicycle_Tot'])
            e = zcsv(sources.path(self.dl, f'wpp2016_{self.st.lower()}'), f'W22E_{self.st}_SA2.csv', ['P_Tot_Tot'])
            d = {k: v + e.get(k, [0]) for k, v in d.items()}
        ok = mb16 >= 0
        wall = np.bincount(mb16[ok], weights=weight_mb[ok], minlength=len(codes))
        win = np.bincount(mb16[ok], weights=(weight_mb * self.mb_rep_in)[ok], minlength=len(codes))
        aall = np.bincount(mb16[ok], weights=self.mb_area[ok], minlength=len(codes))
        ain = np.bincount(mb16[ok], weights=(self.mb_area * self.mb_rep_in)[ok], minlength=len(codes))
        inbox = np.where(wall > 0, win / np.maximum(wall, 1e-12), ain / np.maximum(aall, 1e-12))
        out, info, zones = {}, {}, {'inbox': inbox}
        for j, name in enumerate(['walk', 'ride', 'all']):
            tot = np.array([d.get(c, [0, 0, 0])[j] for c in codes])
            arr, placed, zones[name] = share_by_weight(tot, pix16, weight_pix, self.coarse_idx, self.ncell, inbox, by_area=True)
            out[name] = arr.reshape(self.grid.h, self.grid.w)
            info[name] = {'statePublished': float(sum(v[j] for v in d.values())), 'noPlace': float(sum(v[j] for k, v in d.items() if k not in idx or is_pseudo(k))),
                          'publishedInBox': float((tot * inbox).sum()), 'publishedWhollyInBox': float(tot[inbox >= 0.999].sum()), 'grid': float(arr.sum())}
        return out, info, zones

    def journey_2021_totals(self):
        """The 2021 counts the 2016 numbers stand in for, State-wide, so that the hand-over can show the lockdown's mark."""
        w = zcsv(sources.path(self.dl, f'wpp2021_{self.st.lower()}'), f'W22D_{self.st}_POW_SA2.csv', ['P_M1_WlkOnly_Tot', 'P_M1_Bicycle_Tot'])
        return {'walkedOnly': sum(v[0] for v in w.values()), 'bicycleOnly': sum(v[1] for v in w.values())}

    # -- council areas, for the survey's totals
    def lga_of_mb(self):
        import shapely
        a, geoms = read_shapes(sources.path(self.dl, 'lga_shp'), 'LGA_2021_AUST_GDA2020.shp', f"STE_CODE21 = '{self.ste}'", ['LGA_CODE21', 'LGA_NAME21'])
        geoms = to_local(self.grid, geoms)
        ok = ~shapely.is_missing(geoms)
        tree = shapely.STRtree(np.where(ok, geoms, shapely.Point(1e9, 1e9)))
        pi, gi = tree.query(shapely.points(self.mb_x, self.mb_n), predicate='within')
        out = np.full(len(self.mb_x), -1); out[pi] = gi
        return list(a['LGA_CODE21']), list(a['LGA_NAME21']), out


def survey_pixels(census, geoms_lonlat, jobs, floor_pix):
    """A council's jobs by block, each block's jobs shared over its buildings' floor (evenly where it has none), on the
    fine pixels; and the total placed."""
    import shapely
    g = census.grid
    geoms = to_local(g, np.asarray(geoms_lonlat, dtype=object))
    r = rasterize(g, geoms, np.arange(len(geoms))).ravel().astype(np.int64) - 1
    ok = r >= 0
    jobs = np.asarray(jobs, float)
    fsum = np.bincount(r[ok], weights=floor_pix[ok], minlength=len(jobs))
    npx = np.bincount(r[ok], minlength=len(jobs))
    out = np.zeros(len(r))
    per_f = np.where(fsum > 0, jobs / np.maximum(fsum, 1e-9), 0.0)
    per_n = np.where((fsum <= 0) & (npx > 0), jobs / np.maximum(npx, 1), 0.0)
    out[ok] = floor_pix[ok] * per_f[r[ok]] + per_n[r[ok]]
    return out, {'blocks': int(len(jobs)), 'published': float(jobs.sum()), 'placed': float(out.sum())}
