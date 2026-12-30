"""The inventories' trees of a baked city, read back from its tiles, to stand in for the councils' files while a site is down.

  CITY=melbourne python tools/bake/cities/city_trees.py web/public/melbourne/city     keep that city's (whole, never a box's)

A bake keeps every inventory tree a city gives it (tree_hook.py), with all the bake used of it: its place to a sixteenth of a
metre, height to 0.1 m, crown to half a metre, names, source, and how its height is known. So a bake from these trees is the
bake they came from, tree for tree. What the councils gave besides is not here: their own spellings, trunks, planting years.
The trees found from the air are left out, since the bake drops those under its mask; their survey is fetched on its own.

The table is kept in the archive (tools/archive.py), with its SHA-256, and checked against it when read.
"""
import glob, json, os, sys, tempfile
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')]
import archive

INSIDE = 0.01   # metres: a place rounded onto its tile's edge is read this far inside, so that it stays in its tile


def address(city): return f'bake:{city}/council-trees'


def kept(city): return archive.find(address(city))


def table(city_dir, ids):
    """The trees of the sources `ids` in the baked city at `city_dir`, as arrays. Refuses a city with none of one of them: a
    box, or a bake that itself lacked a council's file."""
    import numpy as np, ptile
    with open(os.path.join(city_dir, 'trees.json'), encoding='utf-8') as f: J = json.load(f)
    with open(os.path.join(city_dir, 'meta.json')) as f: meta = json.load(f)
    at = np.full(1024, -1, 'i2')
    for n, s in enumerate(J['sources']):
        if s and s['id'] in ids: at[n] = ids.index(s['id'])
    parts = []
    for f in sorted(glob.glob(os.path.join(city_dir, 't', '*.bin.gz'))):
        s = ptile.read(f)[1]
        if 't' not in s or 'q' not in s: continue
        tx, ty = map(int, os.path.basename(f)[:-len('.bin.gz')].split('_')); n = len(s['t'])
        # the bake shuffles a tile's trees by a seed of its own (bake.py): put back in the order they were given
        o = np.argsort(np.random.default_rng((tx + 100) * 1000 + ty + 100).permutation(n))
        q = s['q'][o].astype('i4'); src = at[q & 1023]; m = src >= 0
        zero = np.zeros(n, 'i4')
        parts.append(np.column_stack([np.full(n, tx), np.full(n, ty), s['t'][o][:, [0, 2, 3]].astype('i4'), s.get('c', zero)[o], s.get('k', zero)[o], src, (q >> 10) & 3, (q >> 12) & 3])[m])
    a = np.concatenate(parts) if parts else np.zeros((0, 10), 'i4')
    none = [i for j, i in enumerate(ids) if not (a[:, 7] == j).any()]
    if none: raise SystemExit(f'{city_dir} has no trees of {", ".join(none)}: not a whole bake, so not kept')
    a = a[np.argsort(a[:, 7], kind='stable')]   # council by council, as they are read
    return dict(zip(('tx', 'ty', 'e', 's', 'h', 'c', 'k', 'src', 'hsrc', 'basis'), a.T.astype('i4'))) | dict(
        ids=np.array(ids), names=np.array([t['n'] if t else '' for t in J['taxa']]), commons=np.array([(t['c'] or '') if t else '' for t in J['taxa']]),
        said=np.array(f'the city {meta["v"]}, baked {meta["built"]}'))


def keep(city, city_dir, ids):
    import numpy as np
    t = table(city_dir, ids)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'trees.npz'); np.savez_compressed(p, **t); rec = archive.keep(address(city), p)
    return t, rec


def load(city, ids):
    """The kept trees as TREES gives them (cities/melbourne_trees.py), src an index into `ids`, and which bake they are from."""
    import numpy as np
    from geo import inv
    with np.load(kept(city)['path']) as z: t = {k: z[k] for k in z.files}
    was = t['ids'].tolist()
    if set(was) != set(ids): raise SystemExit(f'the kept trees are of {was}, not of {ids}')
    x = np.clip(500 + t['e'] / 16, INSIDE, 1000 - INSIDE); y = np.clip(500 - t['s'] / 16, INSIDE, 1000 - INSIDE)
    lon, lat = inv(t['tx'] * 1000.0 + x, t['ty'] * 1000.0 + y)
    out = dict(lon=lon, lat=lat, h=t['h'] / 10, crown=np.where(t['c'] > 0, t['c'] / 2, np.nan), name=t['names'].astype(object)[t['k']],
               common=t['commons'].astype(object)[t['k']], basis=t['basis'].astype('u1'), src=np.array([ids.index(i) for i in was], 'u1')[t['src']],
               hsrc=t['hsrc'].astype('u1'))
    return out, str(t['said'])


if __name__ == '__main__':
    if len(sys.argv) != 2 or os.environ.get('CITY') != 'melbourne': raise SystemExit(__doc__)
    from cities.melbourne_trees import COUNCILS
    t, rec = keep('melbourne', sys.argv[1], [c[0] for c in COUNCILS])
    print(f'kept {len(t["e"]):,} trees of {t["said"]}, {rec["bytes"] / 1e6:.1f} MB')
    for j, c in enumerate(COUNCILS): print(f'{int((t["src"] == j).sum()):9,}  {c[1]}')
