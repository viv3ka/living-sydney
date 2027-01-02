"""Correct the ground inside a surveyed area from a point cloud: ras/dtm10f.npy -> ras/dtm10s.npy, which bake.py draws from when it is there.

Melbourne only so far: the City of Melbourne 3D Point Cloud 2018 (CC BY 4.0, 4 GB, CoM_Point_Cloud_2018_LAS.zip on data.melbourne.vic.gov.au),
put at .geo/melbourne/survey/CoM_Point_Cloud_2018_LAS.zip. The State's open 10 m model is out by 0.4 m there, place by place, high or low.
  1. Flat spots 3 m across, in every tile: ten points or more, within 0.4 m from the 10th to the 90th in a hundred.
  2. Of those, the ones in the open: off buildings, bridges, water and piers. They choose the model they are laid over: Geoscience Australia's 5 m
     laser model, or the State's where the survey is nearer to that.
  3. Of those, the ground: within 2.5 m of the model, and with the other spots about them (0.3 m in 15 m, 0.6 m in 100 m).
  4. The surface is the model moved to the spots; between them the move is carried over from the nearest. Where the model and the State's disagree
     by 3 m or more no gap goes beyond the spots within 80 m, for the laser model saw building sites' pits and heaps. Past the survey's edge
     the correction holds 120 m and is gone by 620.
Judged on whole 60 m squares held back it is typically 0.09 m out, against 0.32 for the State's model.
  CITY=melbourne python tools/bake/survey_ground.py .geo/melbourne"""
import sys, os, glob, json, pickle, struct, zipfile
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np, shapely, shapely.geometry, rasterio
from multiprocessing import Pool
from rasterio.warp import transform
from scipy import ndimage
from geo import *
S = 3.0; N_END = (TY1 + 1) * TILE

def spots(job):
    """A tile's flat spots: x, n (the map's metres), height."""
    b = zipfile.ZipFile(job[0]).read(job[1]); off, = struct.unpack('<I', b[96:100]); n, = struct.unpack('<I', b[107:111]); size, = struct.unpack('<H', b[105:107]); sc = struct.unpack('<3d', b[131:155]); of = struct.unpack('<3d', b[155:179])
    if n < 1000: return np.zeros((0, 3))
    a = np.frombuffer(b, np.dtype({'names': ['x', 'y', 'z'], 'formats': ['<i4'] * 3, 'offsets': [0, 4, 8], 'itemsize': size}), n, off); x, y, z = (a[k] * sc[i] + of[i] for i, k in enumerate('xyz'))
    i, j = np.floor(x / S).astype('i8'), np.floor(y / S).astype('i8'); i0, j0 = i.min(), j.min(); W = int(i.max() - i0 + 1); k = (j - j0) * W + i - i0; o = np.lexsort((z, k)); z = z[o]; u, s, c = np.unique(k[o], return_index=True, return_counts=True)
    ok = c >= 10; u, s, c = u[ok], s[ok], c[ok]; flat = z[s + (c * .9).astype(int)] - z[s + (c * .1).astype(int)] < .4; u, mid = u[flat], z[s + c // 2][flat]
    e, nn = (u % W + i0 + .5) * S, (u // W + j0 + .5) * S
    g = np.array([(p, q) for p in np.linspace(x.min(), x.max(), 4) for q in np.linspace(y.min(), y.max(), 4)]); lon, lat = transform('EPSG:28355', 'EPSG:4283', g[:, 0], g[:, 1]); gx, gn = fwd(np.array(lon), np.array(lat)); m = g.mean(0)
    M = lambda d: np.column_stack([d, d[:, 0] * d[:, 1], np.ones(len(d))]); A, B = M(g - m), M(np.column_stack([e, nn]) - m)          # the map's frame against MGA's, fitted over the tile
    return np.column_stack([B @ np.linalg.lstsq(A, gx, rcond=None)[0], B @ np.linalg.lstsq(A, gn, rcond=None)[0], mid])

def sample(files, x, n):
    """Heights from rasters at points, bilinear; no data where none reaches."""
    lon, lat = inv(x, n); out = np.full(len(x), np.nan)
    for r in files:
        X, Y = map(np.array, transform('EPSG:4326', r.crs, list(lon), list(lat))); b = r.bounds; k = np.flatnonzero((X > b.left) & (X < b.right) & (Y > b.bottom) & (Y < b.top) & np.isnan(out))
        if not len(k): continue
        a = r.read(1).astype('f8'); a[(a < -50) | (a > 3000) | (a == 0)] = np.nan          # the laser model writes 0 where it has no survey
        c, w = ~r.transform * (X[k], Y[k]); c, w = c - .5, w - .5; i, j = np.clip(np.floor(c).astype(int), 0, r.width - 2), np.clip(np.floor(w).astype(int), 0, r.height - 2); u, v = c - i, w - j
        out[k] = (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
    return out

def bare(R, G, C):
    """The flat spots that are off buildings, bridges, tunnels' mouths, water and piers."""
    L = pickle.load(open(G + '/osm/layers.pkl', 'rb')); loc = lambda g: shapely.transform(shapely.make_valid(shapely.geometry.shape(g)), lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
    off = [loc(f['geometry']).buffer(1.5) for f in json.load(open(f'{G}/misc/{C.COM_FOOTPRINTS}'))['features'] if f.get('geometry')]
    off += [r[0].buffer(11) for r in L['road'] if r[3] or r[4]] + [r[0].buffer(6) for r in L['rail'] if r[2] or r[3]] + [w[0] for w in L['water']] + [p[0] for p in L['pier']]
    on = np.ones(len(R), bool); on[np.unique(shapely.STRtree(off).query(shapely.points(R[:, 0], R[:, 1]), predicate='intersects')[0])] = False; return R[on]

def window(R):
    """The part of the 10 m grid the survey touches, with room to fade out in, and its cells' middles."""
    pad = 900; r0, r1 = (int((N_END - n) / 10) for n in (R[:, 1].max() + pad, R[:, 1].min() - pad)); c0, c1 = (int((x - GX0) / 10) for x in (R[:, 0].min() - pad, R[:, 0].max() + pad))
    return r0, r1, c0, c1, *np.meshgrid(GX0 + (np.arange(c0, c1) + .5) * 10, N_END - (np.arange(r0, r1) + .5) * 10)

def at(g, w, x, n): return ndimage.map_coordinates(g, [(N_END - n) / 10 - .5 - w[0], (x - GX0) / 10 - .5 - w[2]], order=1, mode='nearest')

def cells(P, w, v, shape):
    """The median of v in each 10 m cell, and whether there is one."""
    key = ((N_END - P[:, 1]) / 10).astype(int) - w[0]; key = key * shape[1] + ((P[:, 0] - GX0) / 10).astype(int) - w[2]; o = np.lexsort((v, key)); u, s, c = np.unique(key[o], return_index=True, return_counts=True); m = np.zeros(shape); has = np.zeros(shape, bool); m.flat[u] = v[o][s + c // 2]; has.flat[u] = True; return m, has

def model(R, d10, G):
    """The ground model the survey is laid over: the laser's, but the State's where the survey is nearer to that, for the laser's has false hollows some hundreds of metres across."""
    w = window(R); old = d10[w[0]:w[1], w[2]:w[3]].astype('f8'); laser = sample([rasterio.open(f) for f in sorted(glob.glob(G + '/hag/fine_*.tif'))], w[4].ravel(), w[5].ravel()).reshape(old.shape); laser = np.where(np.isfinite(laser), laser, old)
    el, es = R[:, 2] - at(laser, w, R[:, 0], R[:, 1]), R[:, 2] - at(old, w, R[:, 0], R[:, 1]); near = (np.abs(el) < 1.6) | (np.abs(es) < 2.5); el, has = cells(R[near], w, np.abs(el[near]), old.shape); es, _ = cells(R[near], w, np.abs(es[near]), old.shape)
    wide = lambda g: ndimage.gaussian_filter(np.where(has, g, 0), 3) / np.maximum(ndimage.gaussian_filter(has * 1., 3), 1e-9); worse = has & (wide(el) > 1) & (wide(es) < .7 * wide(el)); idx = ndimage.distance_transform_edt(~has, return_distances=False, return_indices=True)
    lab, k = ndimage.label(ndimage.binary_closing(worse[idx[0], idx[1]], iterations=2)); big = np.isin(lab, 1 + np.flatnonzero(ndimage.sum(np.ones_like(old), lab, range(1, k + 1)) >= 40)); t = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(big, iterations=3) * 1., 1.5), 0, 1)
    print(f'survey ground: the State\'s model in place of the laser\'s over {big.sum() / 1e4:.2f} sq km'); return w, old, laser * (1 - t) + old * t

def ground(R, w, base):
    """Of the bare spots, those on the ground: near the model, or a whole patch of them together off it by up to 2.5 m; and with the spots about them."""
    x, n = R[:, 0], R[:, 1]; d = R[:, 2] - at(base, w, x, n); k = np.abs(d) < 2.5; R, d = R[k], d[k]; x, n = R[:, 0], R[:, 1]
    i, j = np.floor(x / 15).astype(int), np.floor(n / 15).astype(int); i -= i.min(); j -= j.min(); W, H = i.max() + 1, j.max() + 1; key = j * W + i; o = np.lexsort((d, key)); u, s, c = np.unique(key[o], return_index=True, return_counts=True)
    med = np.full(W * H, np.nan); med[u] = d[o][s + c // 2]; m = med.reshape(H, W); has = np.isfinite(m); near = ndimage.generic_filter(np.where(has, m, np.nan), lambda q: np.nanmedian(q) if np.isfinite(q).any() else 0., 7).ravel()
    return R[(np.abs(d - med[key]) < .3) & (np.abs(med[key] - near[key]) < .6)]

def surface(P, w, old, base):
    """The ground with the survey in it, over the window."""
    m, has = cells(P, w, P[:, 2] - at(base, w, P[:, 0], P[:, 1]), old.shape); num, den = np.zeros(old.shape), np.zeros(old.shape)
    for sg, k in ((.9, 1.), (2.5, .06), (7, .004), (20, .0003)): num += k * ndimage.gaussian_filter(m, sg); den += k * ndimage.gaussian_filter(has * 1., sg)
    new = base + num / np.maximum(den, 1e-12); far = ndimage.distance_transform_edt(~has) * 10
    lo, hi = ndimage.minimum_filter(np.where(has, base + m, 1e3), 17), ndimage.maximum_filter(np.where(has, base + m, -1e3), 17); held = (lo < 900) & (hi > -900) & (far < 120) & (ndimage.maximum_filter(np.abs(base - old), 3) > 3); new = np.where(held, np.clip(new, lo - .3, hi + .3), new)
    share = np.clip(1 - (far - 120) / 500, 0, 1); share = share * share * (3 - 2 * share); return old + (new - old) * share

if __name__ == '__main__':
    import importlib
    G = sys.argv[1]; Z = G + '/survey/CoM_Point_Cloud_2018_LAS.zip'; C = importlib.import_module('cities.' + os.environ['CITY'])
    with Pool(min(10, os.cpu_count())) as p: R = np.concatenate(p.map(spots, [(Z, i.filename) for i in zipfile.ZipFile(Z).infolist() if i.filename.lower().endswith('.las')], 1))
    R = bare(R, G, C); d10 = np.load(G + '/ras/dtm10f.npy'); w, old, base = model(R, d10, G); P = ground(R, w, base); new = surface(P, w, old, base); out = d10.copy(); out[w[0]:w[1], w[2]:w[3]] = new; ch = (new - old)[np.abs(new - old) > .001]
    np.save(G + '/ras/dtm10s.npy', out.astype('f4')); print(f'survey ground: {len(R)} flat spots in the open, {len(P)} on the ground; {len(ch) / 1e4:.0f} sq km changed, by', *np.percentile(ch, (5, 50, 95)).round(2), 'm')
    if len(sys.argv) > 2: np.savez(sys.argv[2], open=R, ground=P, window=w[:4], old=old, base=base, new=new)
