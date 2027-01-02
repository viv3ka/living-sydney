"""The landmarks with a history of their own, every stage of each in one file for the map (web/src/engine/years.ts). Run it after bake_years.py:

    CITY=melbourne PY tools/years/bake_sites.py      web/public/<id>/city/y/index.json and y/site_0.bin.gz, in a minute or two

index.json says when the city's years begin, and each landmark's name, place and stages (shared/history/<id>.json); a city without it has no slider.
A model with LEVELS is written twice, whole and as it is seen from two kilometres (site_0_m.bin.gz), which the map shows until the camera is near.
"""
import gzip, hashlib, importlib, json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'bake')]
import numpy as np
import fine
from geo import CITY_ID
OUT = f'{ROOT}/web/public/{CITY_ID}/city/y'; HIST = json.load(open(f'{ROOT}/shared/history/{CITY_ID}.json', encoding='utf-8')); BASE = 1787
b = lambda y: 0 if not y else min(255, max(1, y - BASE))

def write(k, level, ps, cx, cn, base):
    P, A, E, I, n = [], [], [], [], 0; out = f'{OUT}/site_{k}{"_" + level[0] if level else ""}.bin.gz'
    for v, f, (tint, *c), y0, y1, rises in ps:
        P.append(fine.pack(np.column_stack([v[:, 0] - cx, v[:, 2], -(v[:, 1] - cn)]), v[:, 2] - base)); A.append(np.tile(np.array([*c, tint], 'u1'), (len(v), 1)))
        E.append(np.tile(np.array([b(y0), 4 if rises else 5, b(y1), k], 'u1'), (len(v), 1))); I.append(np.asarray(f, 'u4').reshape(-1) + n); n += len(v)
    raw = struct.pack('<4sII', b'LBS1', n, sum(map(len, I))) + np.concatenate(P).astype('<i2').tobytes() + np.concatenate(A).tobytes() + np.concatenate(E).tobytes() + np.concatenate(I).astype('<u4').tobytes()
    with open(out, 'wb') as w: w.write(gzip.compress(raw, 9, mtime=0))
    print(' ', level or 'whole', len(ps), 'lots,', n, 'points,', sum(map(len, I)) // 3, 'triangles,', os.path.getsize(out) // 1024, 'kB')


def main():
    os.makedirs(OUT, exist_ok=True); sites = []
    for k, s in enumerate(HIST.get('sites', [])):
        if k > 7: raise SystemExit('the shader keeps eight (era.ts, ERA_SITES)')
        M = importlib.import_module(s['model']); levels = getattr(M, 'LEVELS', (None,)); whole = M.pieces(); lo = np.min([v.min(0) for v, *_ in whole], 0); hi = np.max([v.max(0) for v, *_ in whole], 0); cx, cn = (float(round(q)) for q in (lo[:2] + hi[:2]) / 2)
        for level in levels: write(k, level, whole if level is None else M.pieces(level), cx, cn, M.BASE)
        sites.append({**{q: s[q] for q in ('name', 'names', 'before', 'from', 'to', 'view', 'stages') if q in s}, 'x': cx, 'z': -cn, 'r': float(np.hypot(*(hi[:2] - lo[:2])) / 2), **({'mid': 1} if len(levels) > 1 else {}), **({'pit': M.PIT} if hasattr(M, 'PIT') else {})}); print(s['name'], 'at', len(levels), 'levels')
    h = hashlib.sha256()
    for d, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs):
            if f.endswith('.bin.gz'): h.update(f.encode()); h.update(open(os.path.join(d, f), 'rb').read())
    json.dump({'from': HIST['from'], 'tall': HIST['tall']['year'], 'v': h.hexdigest()[:10], 'trees': os.path.isdir(f'{OUT}/t'), 'spans': json.load(open(f'{OUT}/spans.json')), 'sites': sites}, open(f'{OUT}/index.json', 'w'), ensure_ascii=False)

if __name__ == '__main__': main()
