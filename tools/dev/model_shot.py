"""Pictures of a hand-built landmark without baking the city: a small software renderer for the pieces a MODELS function returns.

  .geo/pv/bin/python tools/dev/model_shot.py cities.sydney_qvb:qvb shots/qvb  [az,tilt[,zoom[,u,v]] ...]  [--size 1400x900] [--sun az,alt]

Each view looks at the model's middle from `az` degrees east of north (the camera stands there: 180 is from the south) and
`tilt` degrees above the horizon; zoom 2 fills the frame with the middle half, and u, v (each -1 to 1) move the middle of the
picture across the model's width and height. With no views it draws the four sides, the four corners and one from above.
Painted pieces show their own colour (cities/painted.py), window glass a little sky; other pieces a flat colour for their tint
or style. The light is the afternoon sun from the north-west unless --sun says otherwise. What the app adds (floodlights, lit
windows, fog, the ground and the neighbours) is not here: this is for checking form, proportion and colour against photographs.
"""
import importlib, math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake'))
STYLE = dict(stone=(184, 171, 148), structure=(158, 153, 145), brick=(125, 70, 52), civic=(178, 168, 148), concrete=(160, 155, 145), glass=(60, 80, 95))
TINT = {10: (232, 230, 217), 11: (158, 128, 107), 12: (40, 32, 28), 13: (87, 92, 99), 14: (181, 168, 143)}
SKY, GROUND = np.array([196, 212, 228.]), np.array([122, 128, 112.])


def render(pieces, az, tilt, zoom=1.0, cu=0.0, cv=0.0, size=(1400, 900), sun=(315, 38), ss=2):
    W, H = size[0] * ss, size[1] * ss
    V = np.concatenate([p[2] for p in pieces]); lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2
    a, t = math.radians(az), math.radians(tilt)
    back = np.array([math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), math.sin(t)])          # from the model toward the camera
    right = np.array([-math.cos(a), math.sin(a), 0.]); up = np.cross(back, right)
    mid = mid + right * cu * rad + up * cv * rad
    dist = rad * 3.2; eye = mid + back * dist; f = 1.7 * zoom * dist / rad * H / 2 / 1.9
    sa, sl = math.radians(sun[0]), math.radians(sun[1]); L = np.array([math.sin(sa) * math.cos(sl), math.cos(sa) * math.cos(sl), math.sin(sl)])
    img = np.empty((H, W, 3), 'f4'); zb = np.full((H, W), np.inf, 'f4')
    img[:] = SKY
    # the ground: a flat plane at the model's lowest point
    ys, xs = np.mgrid[0:H, 0:W]; d = ((xs - W / 2)[..., None] * right + (H / 2 - ys)[..., None] * up) / f - back; tg = (lo[2] - eye[2]) / np.minimum(d[..., 2], -1e-6)
    hit = d[..., 2] < -1e-4; g = eye + d * tg[..., None]; chk = ((np.floor(g[..., 0] / 10) + np.floor(g[..., 1] / 10)) % 2) * 6
    img[hit] = (GROUND + chk[..., None])[hit]; zb[hit] = tg[hit]
    for p in pieces:
        v, fc, style, tint = p[2], p[3], p[4], p[5]
        col = np.array(p[6] if len(p) > 6 else TINT.get(tint, STYLE.get(style, (170, 165, 155))), 'f4')
        if tint == 23 and tuple(p[6][::2]) == (1, 255): col = np.array((96, 84, 78), 'f4')          # a picture (tools/bake/pictures.py), which only the app draws
        c = v - eye; x, y, z = c @ right, c @ up, -(c @ back); ok = z > 1.0; z = np.where(ok, z, 1.0); px = W / 2 + f * x / z; py = H / 2 - f * y / z
        tri = v[fc]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ln = np.linalg.norm(n, axis=1); n = n / np.maximum(ln, 1e-12)[:, None]
        n = np.where(((tri.mean(1) - eye) * n).sum(1)[:, None] > 0, -n, n)                          # two-sided, as the app draws buildings
        shade = .56 + .12 * n[:, 2] + .50 * np.clip(n @ L, 0, 1)
        if tint == 18: cols = (col * .55 + SKY * .25)[None] * (.75 + .25 * shade[:, None])
        elif tint == 16: cols = np.repeat(col[None] * 1.0, len(fc), 0)
        else: cols = col[None] * shade[:, None]
        X, Y, Z = px[fc], py[fc], z[fc]; good = ok[fc].all(1) & (ln > 1e-10)
        x0 = np.clip(np.floor(X.min(1)).astype(int), 0, W - 1); x1 = np.clip(np.ceil(X.max(1)).astype(int), 0, W - 1)
        y0 = np.clip(np.floor(Y.min(1)).astype(int), 0, H - 1); y1 = np.clip(np.ceil(Y.max(1)).astype(int), 0, H - 1)
        good &= (X.max(1) >= 0) & (X.min(1) < W) & (Y.max(1) >= 0) & (Y.min(1) < H)
        for k in np.nonzero(good)[0]:
            (ax, bx, cx), (ay, by, cy) = X[k], Y[k]; den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9: continue
            gy, gx = np.mgrid[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1]; gx = gx + .5; gy = gy + .5
            w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den; w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den; w2 = 1 - w0 - w1
            iz = w0 / Z[k, 0] + w1 / Z[k, 1] + w2 / Z[k, 2]; zz = 1 / np.maximum(iz, 1e-9)
            sub = zb[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1]; m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4) & (zz < sub)
            if m.any(): sub[m] = zz[m]; img[y0[k]:y1[k] + 1, x0[k]:x1[k] + 1][m] = cols[k]
    out = img.reshape(size[1], ss, size[0], ss, 3).mean((1, 3))
    return Image.fromarray(np.clip(out, 0, 255).astype('u1'))


def main():
    np.seterr(all='ignore')
    args = sys.argv[1:]; opt = {}
    while '--size' in args or '--sun' in args:
        k = next(i for i, a in enumerate(args) if a in ('--size', '--sun')); opt[args[k]] = args[k + 1]; del args[k:k + 2]
    mod, fn = args[0].split(':'); out = args[1]; views = [tuple(float(x) for x in a.split(',')) for a in args[2:]]
    pieces = getattr(importlib.import_module(mod), fn)()
    tris = sum(len(p[3]) for p in pieces); V = np.concatenate([p[2] for p in pieces])
    print(f'{len(pieces)} pieces, {tris} triangles, from {np.round(V.min(0), 1)} to {np.round(V.max(0), 1)}')
    size = tuple(int(x) for x in opt.get('--size', '1400x900').split('x')); sun = tuple(float(x) for x in opt.get('--sun', '315,38').split(','))
    named = not views
    if named: views = [(180, 12), (270, 12), (0, 12), (90, 12), (225, 28), (315, 28), (45, 28), (135, 28), (200, 70)]
    names = ['south', 'west', 'north', 'east', 'sw', 'nw', 'ne', 'se', 'above']
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    for i, vw in enumerate(views):
        f = f'{out}_{names[i] if named else i}.png'; render(pieces, *vw, size=size, sun=sun).save(f); print(f)


if __name__ == '__main__': main()
