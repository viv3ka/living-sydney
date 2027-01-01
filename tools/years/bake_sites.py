"""The landmarks with a history of their own, every stage of each in one file for the map (web/src/engine/years.ts). Run it after bake_years.py:

    CITY=melbourne PY tools/years/bake_sites.py      web/public/<id>/city/y/index.json and y/site_0.bin.gz, in seconds

index.json says when the city's years begin, and each landmark's name, place and stages (shared/history/<id>.json); a city without it has no slider.
"""
import gzip, hashlib, importlib, json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'bake')]
import numpy as np
import fine
from geo import CITY_ID
OUT = f'{ROOT}/web/public/{CITY_ID}/city/y'; HIST = json.load(open(f'{ROOT}/shared/history/{CITY_ID}.json', encoding='utf-8')); BASE = 1787
b = lambda y: 0 if not y else min(255, max(1, y - BASE))

def main():
    os.makedirs(OUT, exist_ok=True); sites = []
    for k, s in enumerate(HIST.get('sites', [])):
        if k > 3: raise SystemExit('the shader keeps four (era.ts, ERA_SITES)')
        M = importlib.import_module(s['model']); ps = M.pieces(); lo = np.min([v.min(0) for v, *_ in ps], 0); hi = np.max([v.max(0) for v, *_ in ps], 0); cx, cn = (float(round(q)) for q in (lo[:2] + hi[:2]) / 2); P, A, E, I, n = [], [], [], [], 0
        for v, f, (tint, *c), y0, y1, rises in ps:
            P.append(fine.pack(np.column_stack([v[:, 0] - cx, v[:, 2], -(v[:, 1] - cn)]), v[:, 2] - M.BASE)); A.append(np.tile(np.array([*c, tint], 'u1'), (len(v), 1)))
            E.append(np.tile(np.array([b(y0), 4 if rises else 5, b(y1), k], 'u1'), (len(v), 1))); I.append(np.asarray(f, 'u4').reshape(-1) + n); n += len(v)
        raw = struct.pack('<4sII', b'LBS1', n, sum(map(len, I))) + np.concatenate(P).astype('<i2').tobytes() + np.concatenate(A).tobytes() + np.concatenate(E).tobytes() + np.concatenate(I).astype('<u4').tobytes()
        with open(f'{OUT}/site_{k}.bin.gz', 'wb') as w: w.write(gzip.compress(raw, 9, mtime=0))
        sites.append({**{q: s[q] for q in ('name', 'from', 'to', 'view', 'stages')}, 'x': cx, 'z': -cn, 'r': float(np.hypot(*(hi[:2] - lo[:2])) / 2)}); print(s['name'], len(ps), 'lots,', n, 'points,', os.path.getsize(f'{OUT}/site_{k}.bin.gz') // 1024, 'kB')
    h = hashlib.sha256()
    for d, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs):
            if f.endswith('.bin.gz'): h.update(f.encode()); h.update(open(os.path.join(d, f), 'rb').read())
    json.dump({'from': HIST['from'], 'tall': HIST['tall']['year'], 'v': h.hexdigest()[:10], 'spans': json.load(open(f'{OUT}/spans.json')), 'sites': sites}, open(f'{OUT}/index.json', 'w'), ensure_ascii=False)

if __name__ == '__main__': main()
