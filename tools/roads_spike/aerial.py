"""NSW Spatial Services' aerial photograph (CC BY 4.0) under each case, north up, in the cases' own metres.

  python aerial.py OUTDIR      -> OUTDIR/aerial-<n>.jpg, one per case in build.CASES, covering the case's box
"""
import sys, io, os, math, numpy as np, requests
from PIL import Image
from build import CASES

R = 6378137.0; O = math.pi * R
TILES = 'https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/{z}/{y}/{x}'
LAT0, LON0 = -33.8688, 151.2093                     # the bake's frame (shared/cities/sydney.json, tools/bake/geo.py)
_p = math.radians(LAT0)
M_LAT = 111132.954 - 559.822 * math.cos(2 * _p) + 1.175 * math.cos(4 * _p)
M_LON = 111412.84 * math.cos(_p) - 93.5 * math.cos(3 * _p) + 0.118 * math.cos(5 * _p)
def merc(x, n):
    lon, lat = np.asarray(x) / M_LON + LON0, np.asarray(n) / M_LAT + LAT0
    return R * np.radians(lon), R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))

s = requests.Session(); s.headers['User-Agent'] = 'roads-spike'
for i, (title, cx, cy, half, _) in enumerate(CASES):
    if os.path.exists(f'{sys.argv[1]}/aerial-{i}.jpg'): continue
    h = half + 15; z = 21 if half <= 70 else 20; res = 2 * O / (256 * 2 ** z)
    (mx0, mx1), (my0, my1) = merc([cx - h, cx + h], [cy - h, cy + h])
    tx0, tx1 = int((mx0 + O) / (res * 256)), int((mx1 + O) / (res * 256)); ty0, ty1 = int((O - my1) / (res * 256)), int((O - my0) / (res * 256))
    mosaic = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            r = s.get(TILES.format(z=z, y=ty, x=tx), timeout=60); r.raise_for_status()
            mosaic.paste(Image.open(io.BytesIO(r.content)).convert('RGB'), ((tx - tx0) * 256, (ty - ty0) * 256))
    m = np.asarray(mosaic); n = min(2048, int(2 * h / 0.08))
    xs = np.linspace(cx - h, cx + h, n); ns = np.linspace(cy + h, cy - h, n); X, N = np.meshgrid(xs, ns); mx, my = merc(X, N)
    px = np.clip(((mx - (tx0 * res * 256 - O)) / res).astype(int), 0, m.shape[1] - 1); py = np.clip((((O - ty0 * res * 256) - my) / res).astype(int), 0, m.shape[0] - 1)
    Image.fromarray(m[py, px]).save(f'{sys.argv[1]}/aerial-{i}.jpg', quality=88)
    lon, lat = cx / M_LON + LON0, cy / M_LAT + LAT0
    print(f'{title}: {lat:.6f}, {lon:.6f}  ({(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} tiles at z{z})')
