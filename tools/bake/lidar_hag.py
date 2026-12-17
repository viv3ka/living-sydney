"""Turn classified LiDAR point clouds into the 2 m height-above-ground rasters rasters.py mosaics (for a city whose survey
publishes no such product, as NSW's does not).
  lidar_hag.py SRC OUT [--epsg N]
SRC holds .laz/.las tiles, or the zips ELVIS orders arrive as, left zipped (tiles inside, or zips of tiles inside); OUT gets
<tile>_hag.tif, float32 metres, nodata NaN, in the tile's own CRS. A tile already converted is skipped.

Surface: the highest point in each 2 m cell, leaving out noise (ASPRS classes 7 and 18). Ground: the mean of ground and
water points (2, 9) in the cell, and where there are none (under buildings, bridge decks, dense canopy), a linear surface
across the cells around. Height above ground is the one less the other, as USGS 3DEP's product is for Boston.
--epsg gives the CRS when a tile's header names none (NSW's 2019-20 tiles are MGA zone 56: 7856 on GDA2020, 28356 on GDA94).
"""
import os, sys, glob, zipfile, tempfile, argparse, numpy as np
from concurrent.futures import ProcessPoolExecutor

RES = 2.0
NOISE = (7, 18)
GROUND = (2, 9)
CHUNK = 4_000_000

def grid_of(h):
    x0, y0 = np.floor(h.mins[0] / RES) * RES, np.floor(h.mins[1] / RES) * RES
    x1, y1 = np.ceil(h.maxs[0] / RES) * RES, np.ceil(h.maxs[1] / RES) * RES
    return x0, y1, max(1, int(round((x1 - x0) / RES))), max(1, int(round((y1 - y0) / RES)))

def rasterise(path):
    """(surface max, ground mean, x0, y1, crs) of one LAS/LAZ file."""
    import laspy
    with laspy.open(path) as f:
        h = f.header; x0, y1, w, ht = grid_of(h)
        top = np.full(w * ht, -np.inf); gs = np.zeros(w * ht); gn = np.zeros(w * ht)
        try: crs = h.parse_crs()
        except Exception: crs = None
        for p in f.chunk_iterator(CHUNK):
            x, y, z, c = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z), np.asarray(p.classification)
            col = np.clip(((x - x0) / RES).astype(np.int64), 0, w - 1); row = np.clip(((y1 - y) / RES).astype(np.int64), 0, ht - 1)
            i = row * w + col
            keep = ~np.isin(c, NOISE)
            np.maximum.at(top, i[keep], z[keep])
            g = np.isin(c, GROUND)
            gs += np.bincount(i[g], z[g], w * ht); gn += np.bincount(i[g], None, w * ht)
    top = np.where(np.isfinite(top), top, np.nan).reshape(ht, w)
    with np.errstate(invalid='ignore', divide='ignore'): ground = np.where(gn > 0, gs / gn, np.nan).reshape(ht, w)
    return top, ground, x0, y1, crs

def fill(ground):
    """Ground across the cells that have none: linear between the cells around, nearest beyond them."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    known = np.isfinite(ground)
    if known.all() or not known.any(): return ground
    rr, cc = np.nonzero(known); pts = np.column_stack([rr, cc]); val = ground[known]
    # the interpolation only needs known cells that border a gap; the rest are kept as they are
    from scipy import ndimage
    edge = known & ndimage.binary_dilation(~known, iterations=2)
    er, ec = np.nonzero(edge)
    if len(er) < 3: er, ec = rr, cc
    ep, ev = np.column_stack([er, ec]), ground[er, ec]
    out = ground.copy(); gr, gc = np.nonzero(~known); q = np.column_stack([gr, gc])
    v = LinearNDInterpolator(ep, ev)(q) if len(ep) >= 3 else np.full(len(q), np.nan)
    miss = ~np.isfinite(v)
    if miss.any(): v[miss] = NearestNDInterpolator(pts, val)(q[miss])
    out[gr, gc] = v
    return out

def write(las, name, out, epsg):
    import rasterio
    from rasterio.transform import from_origin
    dst = f'{out}/{name}_hag.tif'
    top, ground, x0, y1, crs = rasterise(las)
    if crs is None:
        if not epsg: return 'no CRS in the header: give --epsg'
        crs = f'EPSG:{epsg}'
    hag = (top - fill(ground)).astype('f4')
    ht, w = hag.shape
    with rasterio.open(dst + '.part', 'w', driver='GTiff', width=w, height=ht, count=1, dtype='float32', nodata=np.nan, crs=crs,
                       transform=from_origin(x0, y1, RES, RES), compress='deflate', predictor=3, tiled=True) as r:
        r.write(hag, 1)
    os.replace(dst + '.part', dst)
    v = hag[np.isfinite(hag)]
    return f'{w}x{ht}, {np.isfinite(hag).mean():.0%} covered, top {np.percentile(v, 99.9) if len(v) else 0:.0f} m'

def stem(n): return os.path.splitext(os.path.basename(n))[0]
def done(name, out): return os.path.exists(f'{out}/{name}_hag.tif')

def jobs(src, out):
    """One job a tile: a file on disk, or a member of a zip. An ELVIS order arrives as one zip that may hold a zip a tile;
    those inner zips are opened in the job, so nothing is unpacked beside the order."""
    js = []
    for f in sorted(glob.glob(src + '/**/*', recursive=True)):
        lf = f.lower()
        if lf.endswith(('.laz', '.las')): js.append((f, None))
        elif lf.endswith('.zip'):
            with zipfile.ZipFile(f) as z:
                js += [(f, n) for n in z.namelist() if n.lower().endswith(('.laz', '.las', '.zip'))]
    return [j for j in js if not (j[1] or j[0]).lower().endswith(('.laz', '.las')) or not done(stem(j[1] or j[0]), out)]

def convert(args):
    path, member, out, epsg = args
    if member is None: return stem(path), write(path, stem(path), out, epsg)
    tmp = tempfile.mkdtemp(dir=out)
    try:
        with zipfile.ZipFile(path) as z: f = z.extract(member, tmp)
        if not f.lower().endswith('.zip'): return stem(member), write(f, stem(member), out, epsg)
        msgs = []
        with zipfile.ZipFile(f) as z:
            for n in z.namelist():
                if not n.lower().endswith(('.laz', '.las')) or done(stem(n), out): continue
                g = z.extract(n, tmp); msgs.append(f'{stem(n)} {write(g, stem(n), out, epsg)}'); os.remove(g)
        return stem(member), '; '.join(msgs) or 'kept'
    finally:
        import shutil; shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--epsg', type=int); a.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2))
    o = a.parse_args(); os.makedirs(o.out, exist_ok=True)
    js = jobs(o.src, o.out)
    print('lidar tiles to convert', len(js), flush=True)
    with ProcessPoolExecutor(o.jobs) as ex:
        for k, (n, msg) in enumerate(ex.map(convert, [(f, m, o.out, o.epsg) for f, m in js])): print(f'{k + 1}/{len(js)} {n}: {msg}', flush=True)
