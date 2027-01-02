"""A landmark as the map draws it from two kilometres (mid) and from six (far): what tools/bake/lod.py leaves of it. From a checkout's root:

  CITY=melbourne .geo/venv/bin/python <skill>/scripts/levels.py cities.<file>:<function> OUT_PREFIX [AZ,TILT ...] [--gain 1.3]

Writes OUT_PREFIX_mid0.png, _far0.png and so on, one for each view (290,18 and 60,18 unless given), and prints the triangles of each
level. Look at them full size: shards, windows gone blank, a roof on stubs and a building that floats are all faults, and neither
check.py nor the tests see them. A solid of 12 triangles or fewer is kept as it is; a larger one is gathered on to a grid of 1.6 m
(6 m far off) or becomes its box; one thinner than 0.8 m (4 m far off) is dropped unless it is eight times that long.
"""
import importlib, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), 'tools', 'bake'), os.path.join(os.getcwd(), 'tools', 'dev')]
import lod, model_shot

a = sys.argv[1:]; gain = float(a.pop(a.index('--gain') + 1)) if '--gain' in a else 1.3; a = [x for x in a if x != '--gain']
m, f = a[0].split(':'); ps = getattr(importlib.import_module(m), f)(); views = [tuple(float(x) for x in v.split(',')) for v in a[2:]] or [(290, 18), (60, 18)]
screen = lambda c: tuple(int(round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))) for v in (min(1, x / 255 / gain) for x in c))
os.makedirs(os.path.dirname(a[1]) or '.', exist_ok=True); print('whole:', sum(len(p[3]) for p in ps), 'triangles')
for lv in lod.LEVELS:
    q = []
    for p in ps:
        v, t = lod.level(p[2], p[3], *lod.LEVELS[lv])[:2]
        if len(t): q.append((p[0], p[1], v, t, p[4], p[5], screen(p[6]) if p[5] in (15, 17) or p[5] >= 19 else p[6]))
    print(f'{lv}:', sum(len(x[3]) for x in q), 'triangles')
    for i, (az, tilt) in enumerate(views): model_shot.render(q, az, tilt, 1.5, size=(1000, 640), sun=(215, 45)).save(f'{a[1]}_{lv}{i}.png')
