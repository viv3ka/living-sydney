"""What a baked city's tiles weigh, kind by kind and section by section, before and after a change to the bake or its codec.

  python tools/bake/tile_stats.py web/public/<id>/city [another city folder ...] [--kinds bml]

disk     bytes of the .gz files, which is what a visitor downloads
decoded  bytes of the sections as the worker hands them over; for a mesh, what the GPU holds
shaded   vertices worked out to draw each mesh once, through a first-in first-out cache of 16 (weld.misses)
packed   each section's planes gzipped alone as LBT2 packs them, so that sections can be compared; they do not add up to disk
"""
import collections, glob, gzip, os, sys
from multiprocessing import Pool
import numpy as np
import codec, slim, weld
from compare_city import content

NAMES = {'g': 'ground', 'f': 'far ground', 'b': 'buildings', 'm': 'mid buildings', 'l': 'far buildings', 't': 'trees', 'p': 'paths'}


def one(f):
    k = os.path.basename(os.path.dirname(f)); _, s = content(open(f, 'rb').read(), '/'.join(f.split('/')[-2:]), slim.land(os.path.dirname(os.path.dirname(f)))); c = collections.Counter({(k, '', 'tiles'): 1, (k, '', 'disk'): os.path.getsize(f)})
    for n, a in s.items():
        c[k, n, 'decoded'] += a.nbytes; c[k, '', 'decoded'] += a.nbytes; c[k, n, 'packed'] += len(gzip.compress(codec.enc(np.ascontiguousarray(a)), 9)); c[k, n, 'rows'] += len(a)
        if n[-1] == 'i' and n[:-1] + 'p' in s:
            m = weld.misses(np.asarray(a, 'i8')); c[k, n, 'shaded'] += m; c[k, '', 'shaded'] += m; c[k, '', 'triangles'] += len(a) // 3; c[k, '', 'vertices'] += len(s[n[:-1] + 'p'])
    return c


if __name__ == '__main__':
    args = sys.argv[1:]; kinds = NAMES
    if '--kinds' in args: at = args.index('--kinds'); kinds = args[at + 1]; del args[at:at + 2]
    for C in args:
        with Pool(8) as p: tot = sum(p.imap_unordered(one, [f for k in kinds for f in glob.glob(f'{C}/{k}/*.gz')], 4), collections.Counter())
        print(f'\n{C}\n{"":15s}{"tiles":>7s}{"disk":>12s}{"decoded":>12s}{"vertices":>11s}{"triangles":>11s}{"shaded":>11s}')
        for k, name in NAMES.items():
            if not tot[k, '', 'tiles']: continue
            print(f'{name:15s}{tot[k, "", "tiles"]:7d}' + ''.join(f'{tot[k, "", x]:{w}d}' for x, w in (('disk', 12), ('decoded', 12), ('vertices', 11), ('triangles', 11), ('shaded', 11))))
            for n in sorted({n for q, n, _ in tot if q == k and n}): print(f'     {n:5s} rows {tot[k, n, "rows"]:10d}  decoded {tot[k, n, "decoded"]:10d}  packed {tot[k, n, "packed"]:10d}')
