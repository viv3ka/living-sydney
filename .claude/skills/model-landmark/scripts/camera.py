"""Solve a photograph's camera from surveyed points, doubt it, then measure in the photograph. Needs only numpy and scipy.

  python camera.py solve POINTS.json [--save CAMERA.json]        fit, every point's residual, then the fit without each point in turn
  python camera.py lay CAMERA.json U,V b=12.5                    the pixel (U, V) laid on the plane b = 12.5 (or a=..., z=...): prints b, a, z
  python camera.py see CAMERA.json B,A,Z                         where a point of the model's frame falls in the photograph

POINTS.json, everything in the model's own frame (b, a, z in metres) and the photograph's pixels from its top left corner:
  {"image": [3200, 2133],
   "upright": true,             verticals are upright in the picture (a shift lens, or corrected): no tilt, the centre is solved
   "cropped": false,            a tilted picture that may be a crop of its negative (most old prints): the centre is solved too, and wants 12 points or more
   "start": {"at": [-44, 112, 43.3], "yaw": 150, "f": 2000},     roughly where the camera stood, the bearing it looked along (degrees clockwise from +a), focal length in pixels
   "unknowns": {"string": 45.3},                                 heights or places nobody surveyed but the picture shows, with a first guess
   "points": [{"name": "north-west parapet", "px": [606, 50], "at": [-31.35, 81.85, 53.0]},
              {"name": "string course at the corner", "px": [822, 243], "at": [-26.05, 81.85, "string"]}, ...]}

A level band (a string course, a sill line) goes in as two or more points that share one unknown height: it ties the horizon down.
Spread the points over the whole face, ground to roof and end to end. A camera fitted to wrong points still fits them well, so read
the second table: a point whose own miss, when it is left out, is several times the others' is wrong, or the points beside it are.
"""
import json, sys
import numpy as np
from scipy.optimize import least_squares


def axes(yaw, pitch, roll):
    y, p, r = np.radians([yaw, pitch, roll]); F = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)])
    R = np.array([np.cos(y), -np.sin(y), 0.]); U = np.cross(R, F); return F, R * np.cos(r) + U * np.sin(r), U * np.cos(r) - R * np.sin(r)


def see(c, X):
    F, R, U = axes(*c[3:6]); d = np.asarray(X, float) - c[:3]; w = d @ F; return np.array([c[7] + c[6] * (d @ R) / w, c[8] - c[6] * (d @ U) / w])


def lay(c, px, axis, value):
    F, R, U = axes(*c[3:6]); d = F + R * (px[0] - c[7]) / c[6] + U * (c[8] - px[1]) / c[6]; i = 'baz'.index(axis); return c[:3] + d * (value - c[i]) / d[i]


def solve(job, skip=None):
    W, H = job['image']; st = job['start']; names = list(job.get('unknowns', {})); pts = [p for i, p in enumerate(job['points']) if i != skip]
    upright, cropped = job.get('upright', False), job.get('cropped', False)
    free = [0, 1, 2, 3, 6] + ([7, 8] if upright else [4, 5] + ([7, 8] if cropped else [])); c0 = np.array([*st['at'], st['yaw'], 0, 0, st['f'], W / 2, H / 2], float)
    def unpack(x): c = c0.copy(); c[free] = x[:len(free)]; return c, dict(zip(names, x[len(free):]))
    def at(p, u): return [u[v] if isinstance(v, str) else v for v in p['at']]
    def res(x): c, u = unpack(x); return np.concatenate([see(c, at(p, u)) - p['px'] for p in pts])
    if 2 * len(pts) < len(free) + len(names): sys.exit(f'{len(pts)} points cannot fix {len(free) + len(names)} unknowns')
    x = least_squares(res, np.r_[c0[free], [job['unknowns'][n] for n in names]], x_scale='jac').x; c, u = unpack(x); return c, u, res(x).reshape(-1, 2), at


if __name__ == '__main__':
    what, a = sys.argv[1], sys.argv[2:]
    if what == 'solve':
        job = json.load(open(a[0])); c, u, r, at = solve(job); e = np.linalg.norm(r, axis=1); rms = float(np.sqrt((e ** 2).mean()))
        print('camera at b %.2f a %.2f z %.2f, looking %.1f, tilt %.2f, roll %.2f, f %.0f px, centre %.0f %.0f' % tuple(c)); [print(f'  {k} = {v:.2f}') for k, v in u.items()]
        print(f'{len(e)} points, rms {rms:.1f} px'); [print(f'  {q:6.1f} px  ({d[0]:+.1f}, {d[1]:+.1f})  {p["name"]}') for p, q, d in zip(job['points'], e, r)]
        print('without each point in turn: its own miss, how far the camera moved, and what else moved')
        for i, p in enumerate(job['points']):
            try: ci, ui, _, _ = solve(job, i)
            except SystemExit: print('  too few points to leave one out'); break
            miss = np.linalg.norm(see(ci, at(p, {**u, **ui})) - p['px']); moved = '; '.join(f'{k} {ui[k] - u[k]:+.2f}' for k in ui if abs(ui[k] - u[k]) > .05)
            print(f'  {miss:6.1f} px  camera {np.linalg.norm(ci[:3] - c[:3]):.2f} m  {p["name"]}{"  <- LOOK AT THIS ONE" if miss > max(3 * rms, 6) else ""}{"  [" + moved + "]" if moved else ""}')
        if '--save' in a: json.dump({'camera': c.tolist(), 'unknowns': u, 'rms': rms, 'points': a[0]}, open(a[a.index('--save') + 1], 'w'), indent=1)
    elif what == 'lay':
        c = np.array(json.load(open(a[0]))['camera']); k, v = a[2].split('='); print('b %.2f a %.2f z %.2f' % tuple(lay(c, [float(x) for x in a[1].split(',')], k, float(v))))
    elif what == 'see':
        c = np.array(json.load(open(a[0]))['camera']); print('%.1f %.1f' % tuple(see(c, [float(x) for x in a[1].split(',')])))
    else: sys.exit(__doc__)
