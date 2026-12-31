"""Measure a building from open survey data before modelling it by hand. Run from the root of a checkout, with the bake's Python
and CITY set (the map's frame is the city's):

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/survey.py feet   --at LON,LAT --axis DEG [--geo CACHE] [--near 60]
  CITY=melbourne .geo/venv/bin/python <skill>/scripts/survey.py cut    --las FILE_OR_FOLDER --at LON,LAT --axis DEG --out DIR [--reach 70]
  ...                                                                   views  --out DIR --box b0,b1,a0,a1 [--z 9,62]
  ...                                                                   tops   --out DIR --box b0,b1,a0,a1
  ...                                                                   turned --out DIR --at b,a [--r 4] [--z 30,60] [--step .5]
  ...                                                                   relief --out DIR --box b0,b1,a0,a1 [--z 13,42] [--step .25]

Write a value that starts with a minus with an equals sign: --box=-18.4,18.8,-27.75,28 --at=-16.7,-26.7

Everything is in the frame cities/classical.py's Frame(lon, lat, axis) draws in: +a runs along `axis` (degrees east of north), +b to
its right, heights in metres AHD. So a number read here goes straight into the model.

  feet    the City of Melbourne's 2023 footprints near a point (misc/com_footprints_2023.geojson in a bake cache): each structure's
          id, and its tiers' outlines and levels. The id goes into melbourne_com.py's HAND_BUILT.
  cut     the points of a LAS file (the City of Melbourne's 3D Point Cloud 2018 tiles, format 2 with colour) within `reach` of the
          point, saved as DIR/points.npy: b, a, z, red, green, blue.
  views   pictures of those points with a grid every 5 m: the plan coloured by height, the plan in its own colours, and the four
          elevations (each drawn from the points within 9 m of that side of the box).
  tops    how high each wall of the box stands, every 2 m along it, and the roof's height on a 4 m grid.
  turned  a tower's, dome's or minaret's size at each level about a point: its radius, and half its width if it is square.
  relief  what stands out of each wall of the box, `step` (0.5 m) at a time along it: where columns, piers, balconies and awnings are,
          and at 0.25 m whether a pier is square or eight-sided.

The cloud is about seven points to the square metre and good to about 0.25 m. It misses thin things (finials, flagpoles) and
knows nothing under an awning. A tier's top in the footprints is often short of a slender top, a dome's or a spire's.
"""
import argparse, glob, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'bake'))


def mga(lon, lat, zone=55):
    """Easting and northing in MGA (GDA94) for a zone: 55 for Melbourne, 56 for Sydney."""
    a, f = 6378137., 1 / 298.257222101; e2 = f * (2 - f); p, l = math.radians(lat), math.radians(lon - (zone * 6 - 183)); n = a / math.sqrt(1 - e2 * math.sin(p) ** 2)
    t = math.tan(p) ** 2; ep = e2 / (1 - e2); c = ep * math.cos(p) ** 2; w = l * math.cos(p)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - 35 * e2 ** 3 / 3072 * math.sin(6 * p))
    return 500000 + .9996 * n * (w + (1 - t + c) * w ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * ep) * w ** 5 / 120), 1e7 + .9996 * (m + n * math.tan(p) * (w * w / 2 + (5 - t + 9 * c + 4 * c * c) * w ** 4 / 24))


def axes(axis): t = math.radians(axis); A = np.array([math.sin(t), math.cos(t)]); return np.array([A[1], -A[0]]), A          # B (to the right), A (along)
def pair(s): return tuple(float(x) for x in s.split(','))


def feet(o):
    import shapely
    from shapely.geometry import shape, Point
    from geo import fwd, to_local
    lon, lat = pair(o.at); B, A = axes(o.axis); c = np.array([float(v) for v in fwd(lon, lat)])
    geo = o.geo or next(iter(sorted(glob.glob(f'.geo/{os.environ.get("CITY", "melbourne")}/box-*')) + [f'.geo/{os.environ.get("CITY", "melbourne")}']))
    by = {}
    for f in json.load(open(os.path.join(geo, 'misc', 'com_footprints_2023.geojson')))['features']:
        if not f.get('geometry'): continue
        by.setdefault(f['properties']['structure_id'], []).append((f['properties'], to_local(shape(f['geometry']))))
    by = {k: ts for k, ts in by.items() if min(g.distance(Point(*c)) for _, g in ts) < o.near}          # every tier of each structure that comes near
    for sid, ts in sorted(by.items(), key=lambda kv: min(g.distance(Point(*c)) for _, g in kv[1])):
        u = shapely.union_all([g for _, g in ts]); m = np.array(u.centroid.coords[0]) - c; r = shapely.minimum_rotated_rectangle(u); rc = np.asarray(r.exterior.coords)[:4]; e = rc[1] - rc[0]
        print(f'structure {sid}: {len(ts)} tiers, {u.area:.0f} m2, middle at b {m @ B:.1f} a {m @ A:.1f}, {np.hypot(*e):.1f} x {np.hypot(*(rc[2] - rc[1])):.1f} m, a side at {math.degrees(math.atan2(e[0], e[1])) % 90:.2f} degrees (add 90s)')
        for p, g in sorted(ts, key=lambda t: -t[1].area):
            for q in shapely.get_parts(g):
                pts = (np.asarray(q.exterior.coords)[:-1] - c) @ np.column_stack([B, A])
                print(f'    {p.get("roof_type") or "":8s} {p["footprint_min_elevation"]:6.1f} to {p["footprint_max_elevation"]:6.1f} m AHD  {q.area:7.1f} m2  ' + ' '.join(f'({b:.1f}, {a:.1f})' for b, a in pts))


def cut(o):
    from geo import fwd
    lon, lat = pair(o.at); B, A = axes(o.axis); e, n = mga(lon, lat, o.zone); P = []
    for f in sorted(glob.glob(os.path.join(o.las, '*.las')) if os.path.isdir(o.las) else [o.las]):
        d = open(f, 'rb').read(); at, cnt = (int.from_bytes(d[i:i + 4], 'little') for i in (96, 107)); k = np.frombuffer(d, '<f8', 6, 131); size = int.from_bytes(d[105:107], 'little'); fmt = d[104]
        colour = {2: 20, 3: 28}.get(fmt); r = np.frombuffer(d, np.dtype([('x', '<i4', 3), ('_', 'u1', size - 12)]), cnt, at); q = r['x'] * k[:3] + k[3:]; m = (abs(q[:, 0] - e) < o.reach) & (abs(q[:, 1] - n) < o.reach)
        rgb = np.frombuffer(d, np.dtype([('_', 'u1', colour), ('c', '<u2', 3), ('__', 'u1', size - colour - 6)]), cnt, at)['c'][m].astype('f8') if colour else np.full((int(m.sum()), 3), 200.)
        print(os.path.basename(f), cnt, 'points, format', fmt, '; near the building', int(m.sum())); P.append(np.column_stack([q[m], rgb / (257 if rgb.size and rgb.max() > 255 else 1)]))
    P = np.vstack(P); G = [(lon + i * .0008, lat + j * .0006) for i in (-1, 0, 1) for j in (-1, 0, 1)]          # the map's frame is linear in degrees: fit MGA to it round the building
    K = np.linalg.lstsq(np.hstack([np.array([mga(*g, o.zone) for g in G]) - (e, n), np.ones((9, 1))]), np.array([[float(v) for v in fwd(*g)] for g in G]), rcond=None)[0]
    xy = np.hstack([P[:, :2] - (e, n), np.ones((len(P), 1))]) @ K - np.array([float(v) for v in fwd(lon, lat)])
    os.makedirs(o.out, exist_ok=True); np.save(os.path.join(o.out, 'points.npy'), np.column_stack([xy @ B, xy @ A, P[:, 2:]])); print('saved', len(P), 'points to', os.path.join(o.out, 'points.npy'))


def load(o): P = np.load(os.path.join(o.out, 'points.npy')); return P[:, 0], P[:, 1], P[:, 2], P[:, 3:6]


def views(o):
    from PIL import Image, ImageDraw
    b, a, z, rgb = load(o); b0, b1, a0, a1 = pair(o.box); z0, z1 = pair(o.z) if o.z else (math.floor(np.quantile(z, .02)) - 1, math.ceil(z[(b > b0) & (b < b1) & (a > a0) & (a < a1)].max()) + 3)
    def draw(x, y, col, x0, x1, y0, y1, key, name, ppm=18, dot=2):
        W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm); im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
        for g in np.arange(math.ceil(x0 / 5) * 5, x1, 5): d.line([((g - x0) * ppm, 0), ((g - x0) * ppm, H)], fill=(60, 60, 90)); d.text(((g - x0) * ppm + 2, 2), '%g' % g, fill=(150, 150, 255))
        for g in np.arange(math.ceil(y0 / 5) * 5, y1, 5): d.line([(0, (y1 - g) * ppm), (W, (y1 - g) * ppm)], fill=(60, 60, 90)); d.text((2, (y1 - g) * ppm + 2), '%g' % g, fill=(150, 150, 255))
        for i in np.argsort(key):
            px, py = (x[i] - x0) * ppm, (y1 - y[i]) * ppm
            if 0 <= px < W and 0 <= py < H: d.rectangle([px - dot / 2, py - dot / 2, px + dot / 2, py + dot / 2], fill=tuple(int(c) for c in col[i]))
        im.save(os.path.join(o.out, name)); print(os.path.join(o.out, name), im.size)
    t = np.clip((z - z0) / (z1 - z0), 0, 1); hue = np.column_stack([255 * np.clip(1.5 - abs(4 * t - 3), 0, 1), 255 * np.clip(1.5 - abs(4 * t - 2), 0, 1), 255 * np.clip(1.5 - abs(4 * t - 1), 0, 1)]); bright = np.clip(rgb * 1.6 + 30, 0, 255)
    m = (b > b0 - 6) & (b < b1 + 6) & (a > a0 - 6) & (a < a1 + 6)
    draw(b[m], a[m], hue[m], b0 - 6, b1 + 6, a0 - 6, a1 + 6, z[m], 'plan_height.png', dot=3); draw(b[m], a[m], bright[m], b0 - 6, b1 + 6, a0 - 6, a1 + 6, z[m], 'plan_colour.png', dot=3)
    for side, m, x, key, lo, hi in (('S', (a < a0 + 9) & (a > a0 - 4), b, -a, b0 - 6, b1 + 6), ('N', (a > a1 - 9) & (a < a1 + 4), -b, a, -b1 - 6, -b0 + 6), ('E', (b > b1 - 9) & (b < b1 + 4), a, b, a0 - 6, a1 + 6), ('W', (b < b0 + 9) & (b > b0 - 4), -a, -b, -a1 - 6, -a0 + 6)):
        draw(x[m], z[m], bright[m], lo, hi, z0, z1, key[m], f'elevation_{side}.png', ppm=20)          # each as someone facing that side sees it: u runs to their right, as on a Wall


def tops(o):
    b, a, z, _ = load(o); b0, b1, a0, a1 = pair(o.box)
    for name, m, t, t0, t1 in (('south wall (a near %.1f) by b' % a0, abs(a - a0) < .9, b, b0, b1), ('north wall (a near %.1f) by b' % a1, abs(a - a1) < .9, b, b0, b1), ('west wall (b near %.1f) by a' % b0, abs(b - b0) < .9, a, a0, a1), ('east wall (b near %.1f) by a' % b1, abs(b - b1) < .9, a, a0, a1)):
        print(name)
        for s in np.arange(math.floor(t0), t1, 2.0):
            k = m & (t >= s) & (t < s + 2)
            if k.sum() > 4: print('   %6.1f  top %5.1f  98%% %5.1f  lowest %5.1f  (%d points)' % (s, z[k].max(), np.quantile(z[k], .98), z[k].min(), k.sum()))
    print('roof: median height on a 4 m grid, rows from the highest a down, columns from b %.0f' % b0)
    for s in np.arange(math.floor(a1) - 4, a0 - 4, -4):
        row = [(lambda k: '%5.1f' % np.median(z[k]) if k.sum() > 4 else '   . ')((b >= c) & (b < c + 4) & (a >= s) & (a < s + 4) & (z > np.quantile(z, .3))) for c in np.arange(b0, b1, 4)]; print('   a %5.0f  ' % s + ' '.join(row))
    for name, m, t in (('ground south of it, by b', (a < a0 - 6) & (a > a0 - 12), b), ('ground east of it, by a', (b > b1 + 6) & (b < b1 + 12), a), ('ground north of it, by b', (a > a1 + 6) & (a < a1 + 12), b), ('ground west of it, by a', (b < b0 - 6) & (b > b0 - 12), a)):
        row = ['%.0f: %.1f' % (s, np.quantile(z[m & (t >= s) & (t < s + 10)], .05)) for s in np.arange(math.floor(t[m].min() / 10) * 10, t[m].max(), 10) if (m & (t >= s) & (t < s + 10)).sum() > 20] if m.any() else []; print(name, ' '.join(row))


def turned(o):
    b, a, z, rgb = load(o); cb, ca = pair(o.at); z0, z1 = pair(o.z) if o.z else (z.min(), z.max() + 1); m = (np.hypot(b - cb, a - ca) < o.r) & (z >= z0) & (z < z1)
    k = m & (z > z0 + (z1 - z0) / 2); cb, ca = (np.median(b[k]), np.median(a[k])) if k.sum() > 8 else (cb, ca); m = (np.hypot(b - cb, a - ca) < o.r) & (z >= z0) & (z < z1)          # centred on its upper half
    print('about b %.2f a %.2f; highest point %.2f' % (cb, ca, z[m].max() if m.any() else float('nan')))
    for s in np.arange(z0, z1, o.step):
        k = m & (z >= s) & (z < s + o.step)
        if k.sum() < 4: continue
        r = np.hypot(b[k] - cb, a[k] - ca); sq = np.maximum(abs(b[k] - cb), abs(a[k] - ca)); c = rgb[k].mean(0)
        print('   z %5.1f  radius: half %.2f, most %.2f, all %.2f   half width if square %.2f   b %.1f..%.1f  a %.1f..%.1f   colour %3d %3d %3d  (%d)' % (s, np.median(r), np.quantile(r, .9), r.max(), np.quantile(sq, .9), b[k].min(), b[k].max(), a[k].min(), a[k].max(), *c, k.sum()))


def relief(o):
    b, a, z, _ = load(o); b0, b1, a0, a1 = pair(o.box); z0, z1 = pair(o.z) if o.z else (np.quantile(z, .05) + 8, z.max())
    for name, t, out, t0, t1 in (('south', b, a0 - a, b0, b1), ('north', b, a - a1, b0, b1), ('west', a, b0 - b, a0, a1), ('east', a, b - b1, a0, a1)):
        print(name, 'wall: how far the points stand out of it (most, and how many beyond 0.2 m), between %.1f and %.1f m AHD' % (z0, z1)); row = []
        for s in np.arange(math.floor(t0), t1, o.step):
            k = (out > -.5) & (out < 2.5) & (t >= s) & (t < s + o.step) & (z > z0) & (z < z1); row.append('%6.1f: %4.2f/%-3d' % (s, out[k].max() if k.any() else 0, (out[k] > .2).sum()))
        print('  ' + '\n  '.join(' '.join(row[i:i + 8]) for i in range(0, len(row), 8)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('what', choices=['feet', 'cut', 'views', 'tops', 'turned', 'relief'])
    for k, kw in (('--at', {}), ('--axis', dict(type=float, default=0.)), ('--geo', {}), ('--near', dict(type=float, default=60.)), ('--las', {}), ('--out', {}), ('--reach', dict(type=float, default=70.)), ('--zone', dict(type=int, default=55)),
                  ('--box', {}), ('--z', {}), ('--r', dict(type=float, default=4.)), ('--step', dict(type=float, default=.5))): ap.add_argument(k, **kw)
    o = ap.parse_args(); dict(feet=feet, cut=cut, views=views, tops=tops, turned=turned, relief=relief)[o.what](o)
