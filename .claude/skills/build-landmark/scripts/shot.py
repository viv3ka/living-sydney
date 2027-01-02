"""Pictures of a hand-built landmark aimed where you say, in the colours the app shows. Run from the root of a checkout with the
bake's Python and CITY set:

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/shot.py cities.melbourne_forum:forum OUT_PREFIX VIEW [VIEW ...]
        [--frame LON,LAT,AXIS] [--size 1400x1000] [--sun 215,45] [--grid 64]

A VIEW is az,tilt for the whole model, or az,tilt,b,a,z,span to look at a point from `az` degrees east of north of it (180 is from
the south) and `tilt` degrees above the horizon, with `span` metres of it filling the picture's height. With --frame the point is in
the model's own frame (cities/classical.py's Frame: +a along AXIS, +b to its right, z in m AHD); without it, in the map's metres
east and north.

It wraps tools/dev/model_shot.py and changes two things. That tool draws paint as it is stored, in linear light at the model's
gain, which reads darker and more saturated than the app: here floodlit and dark paint are shown as the app's screen shows them in
sun. And --grid N sets the model module's GRID to 1/N m before it is built, where it has one (melbourne_forum.py's `repeat` rounds
to it): 16 shows a bake on sixteenths of a metre, 64 one with fine.py.
"""
import argparse, importlib, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'bake')); sys.path.insert(0, os.path.join(os.getcwd(), 'tools', 'dev'))
import model_shot

ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('model'); ap.add_argument('out'); ap.add_argument('views', nargs='+')
ap.add_argument('--frame'); ap.add_argument('--size', default='1400x1000'); ap.add_argument('--sun', default='215,45'); ap.add_argument('--grid', type=float); ap.add_argument('--gain', type=float, default=1.3)
o = ap.parse_args(); mod, fn = o.model.split(':'); M = importlib.import_module(mod)
if o.grid and hasattr(M, 'GRID'): M.GRID = 1 / o.grid
screen = lambda c: tuple(int(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))) for v in (min(1, x / 255 / o.gain) for x in c))
ps = [(*p[:6], screen(p[6])) if len(p) > 6 and p[5] in (15, 17, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42) else p for p in getattr(M, fn)()]
V = np.concatenate([p[2] for p in ps]); lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2
if o.frame:
    from geo import fwd
    lon, lat, axis = (float(x) for x in o.frame.split(',')); t = math.radians(axis); O = np.array([float(x) for x in fwd(lon, lat)]); A = np.array([math.sin(t), math.cos(t)]); B = np.array([A[1], -A[0]])
size = tuple(int(x) for x in o.size.split('x')); sun = tuple(float(x) for x in o.sun.split(',')); os.makedirs(os.path.dirname(o.out) or '.', exist_ok=True)
for i, v in enumerate(o.views):
    q = [float(x) for x in v.split(',')]; az, tilt = q[:2]; zoom = cu = cv = None
    if len(q) >= 6:
        p = np.array([*(O + B * q[2] + A * q[3]), q[4]]) if o.frame else np.array(q[2:5]); a, t = math.radians(az), math.radians(tilt)
        back = np.array([math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), math.sin(t)]); right = np.array([-math.cos(a), math.sin(a), 0.]); up = np.cross(back, right)
        cu, cv, zoom = float((p - mid) @ right) / rad, float((p - mid) @ up) / rad, 1.118 * rad / (q[5] / 2)
    f = f'{o.out}_{i}.png'; model_shot.render(ps, az, tilt, zoom or 1.0, cu or 0.0, cv or 0.0, size=size, sun=sun).save(f); print(f)
