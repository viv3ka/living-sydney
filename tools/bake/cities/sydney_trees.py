"""Sydney's council trees: the City of Sydney's open inventory as one table for the bake (the tree contract in
docs/NATURAL_WORLD_PLAN.md), on the framework in tree_inventory.py that Melbourne's ten councils use.

cities/sydney.py names `TREE_SOURCES` and `TREES` from here. The City of Sydney publishes its trees as an ArcGIS feature
layer (`cos-trees` in registry/sydney/city.json), CC BY 4.0 by the layer's own licence field; the Hub's one-file export is
made on demand and first answers that it is still being made, so `fetch_cos()` pages the layer itself, 2,000 trees a
request, once, into .geo/sydney/misc/trees-cos.geojson. Nothing is read from the City's Tree Species List (ShareAlike), its
significant-tree register or its street-tree master plan (all rights reserved).

`TREES(geo, bounds)` reads the cached file, keeps the standing trees inside the map, names each through
tools/bake/trees/names.csv, drops one of any pair listed twice, and gives every tree a height: the council's own (`hsrc` 0),
else a fit of height on trunk diameter genus by genus from the council's trees that give both, else the median of its genus
among them, else a fit of all of them together, else their median (`hsrc` 2). Heights are got over the whole map first and
the trees cut to `bounds` after, so a box bakes its trees as the whole city would.

  python tools/bake/cities/sydney_trees.py .geo/sydney   fetch what is missing and print what TREES() makes of it

No personal detail is carried: of each row only its place, its names and its measures are read.
"""
import collections, json, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cities.tree_inventory import (Tree, num, clean, key, load_names, with_common, genus, dedupe, fit_heights, fitted, cut)

UA = {'User-Agent': 'open-data-client/1.0'}
LAYER = 'https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/Trees/FeatureServer/0/query'
FIELDS = 'TreeType,SpeciesName,CommonName,TreeHeight,TreeCanopyNS,Tree_Status,Tree_Age,DBH_in_cm'
FILE = 'trees-cos.geojson'
TALLEST = 60.0                 # metres: no height or crown above this is believed
THICKEST = 400.0               # cm: no trunk wider than this is believed


def fetch_cos(misc, limit=100):
    """The City of Sydney's trees, a page of 2,000 at a time in OBJECTID order, one request after another, written to
    misc/trees-cos.geojson as one FeatureCollection with the fields the reader uses. Refuses past `limit` requests."""
    import requests
    path = os.path.join(misc, FILE)
    if os.path.exists(path) and os.path.getsize(path): return 0
    os.makedirs(misc, exist_ok=True)
    s = requests.Session(); s.headers.update(UA); feats, off, asked = [], 0, 0
    while True:
        if asked >= limit: raise SystemExit(f'cos-trees: more than {limit} requests; fetch it on purpose')
        for t in range(5):
            try:
                r = s.get(LAYER, params=dict(where='1=1', outFields=FIELDS, returnGeometry='true', outSR=4326, orderByFields='OBJECTID',
                                             resultOffset=off, resultRecordCount=2000, f='geojson'), timeout=120)
                asked += 1; r.raise_for_status(); d = r.json()
                if 'error' in d: raise ValueError(d['error'])
                break
            except Exception as e:
                if t == 4: raise
                print('cos-trees retrying:', e, flush=True); time.sleep(10 * (t + 1))
        fs = d.get('features') or []
        feats += fs; off += len(fs)
        if not fs or (not d.get('exceededTransferLimit') and not (d.get('properties') or {}).get('exceededTransferLimit') and len(fs) < 2000): break
        time.sleep(0.5)
    json.dump(dict(type='FeatureCollection', fetched=time.strftime('%Y-%m-%d'), features=feats), open(path + '.part', 'w'))
    os.replace(path + '.part', path)
    print(f'cos-trees: {len(feats)} trees in {asked} requests', flush=True)
    return asked


def cos_row(f):
    """One feature of the City of Sydney's layer (GeoJSON, WGS84) as a Tree, or why it is dropped. Height and crown are the
    council's own, in whole metres for nearly every tree; the crown is its north-south spread (`TreeCanopyNS`), read as the
    crown's diameter; the trunk is in cm. A `Z_` before a few names (seven river red gums, a rose) is dropped from the
    spelling, which is otherwise kept as written."""
    p = f.get('properties') or {}; g = f.get('geometry') or {}
    c = g.get('coordinates') if g.get('type') == 'Point' else None
    if not c or c[0] is None or c[1] is None: return 'no position'
    if (p.get('Tree_Status') or 'Tree') != 'Tree': return 'not a standing tree'
    s = clean(p.get('SpeciesName'))
    if s.startswith('Z_'): s = s[2:]
    h = num(p.get('TreeHeight'))
    return Tree(float(c[0]), float(c[1]), s, clean(p.get('CommonName')), h=h, hhow='measured' if h else '',
                crown=num(p.get('TreeCanopyNS')), dbh=num(p.get('DBH_in_cm')))


def _features(misc): return json.load(open(os.path.join(misc, FILE), encoding='utf-8'))['features']


# (registry id, name, as of, licence, [(file, reader of rows, row function)]), as in melbourne_trees.py
COUNCILS = [('cos-trees', 'City of Sydney', '2026', 'CC BY 4.0', [(FILE, _features, cos_row)])]
TREE_SOURCES = [dict(id=i, name=n, asof=a, licence=l) for i, n, a, l, _ in COUNCILS]
HSRC = {'measured': 0}


def read(misc, box=None):
    """The council's standing trees inside `box` (south, west, north, east), with the file each came from, and a count of
    what was dropped and why, by source id (the shape match_names.py and melbourne_trees.read give)."""
    trees, src, files = [], [], []
    drops = collections.defaultdict(collections.Counter); total = collections.Counter()
    for i, (sid, _, _, _, parts) in enumerate(COUNCILS):
        for fname, rows, fn in parts:
            for raw in rows(misc):
                total[sid] += 1
                t = fn(raw)
                if isinstance(t, str): drops[sid][t] += 1; continue
                if box and not (box[0] <= t.lat <= box[2] and box[1] <= t.lon <= box[3]): drops[sid]['outside the map'] += 1; continue
                trees.append(t); src.append(i); files.append(fname)
    return trees, src, files, drops, total


def named(misc, box):
    """The standing trees inside `box` (south, west, north, east), each named through names.csv as (name, common, rank),
    with heights, crowns and trunks beyond any tree's unbelieved and one of any pair listed twice dropped: what build()
    measures, and what tools/bake/trees/common_names.py counts the councils' common names on."""
    trees, src, files, drops, total = read(misc, box)
    names = load_names(); missing = collections.Counter()
    nm = []
    for t in trees:
        k = key(t.spelling)
        if k not in names: missing[t.spelling] += 1
        nm.append(names.get(k, ('', '', '')))
    gen = [genus(n[0]) for n in nm]
    # a height, crown or trunk beyond any tree's is a slip (812 m, 4,438 cm): not believed, so the next way is tried
    taller = collections.Counter()
    for i, t in enumerate(trees):
        if t.h and t.h > TALLEST: trees[i] = t = t._replace(h=None, hhow=''); taller['height'] += 1
        if t.crown and t.crown > TALLEST: trees[i] = t = t._replace(crown=None); taller['crown'] += 1
        if t.dbh and t.dbh > THICKEST: trees[i] = t._replace(dbh=None); taller['trunk'] += 1
    prio = [2 if t.hhow == 'measured' else 0 for t in trees]
    gone, across, within = dedupe(trees, files, gen, prio)
    for i, why in gone.items(): drops[COUNCILS[src[i]][0]][why] += 1
    keep = [i for i in range(len(trees)) if i not in gone]
    trees = [trees[i] for i in keep]; src = [src[i] for i in keep]; nm = [nm[i] for i in keep]; gen = [gen[i] for i in keep]
    return trees, src, drops, total, nm, gen, missing, taller, across, within


def build(geo=None, fetch=True, check=False):
    """The trees inside the map, named and measured, as the contract's arrays, and a report of how they were got, in the
    shape melbourne_trees.build gives (taxa.py reads either). `check` asks nothing more here: there is no second survey to
    set beside the council's heights."""
    import numpy as np
    from geo import CITY
    b = CITY['bounds']   # the whole map, also in a BAKE_BOX bake
    geo = geo or sys.argv[1]; misc = os.path.join(geo, 'misc')
    asked = fetch_cos(misc) if fetch else 0
    trees, src, drops, total, nm, gen, missing, taller, across, within = named(misc, (b['south'], b['west'], b['north'], b['east']))
    # a species' common name as the councils of this city, or of both, give it most often (common_names.py)
    nm = with_common(nm, CITY['id'])

    h = [t.h for t in trees]; how = [t.hhow for t in trees]; crown = [t.crown for t in trees]
    # the few with no height believed: a fit of height on trunk, genus by genus, from the council's own trees; else the
    # genus's median among them; else a fit of all of them together; else the median of all
    fit_i = [i for i in range(len(trees)) if how[i] == 'measured' and trees[i].dbh and gen[i]]
    fits = fit_heights([(gen[i], trees[i].dbh, h[i]) for i in fit_i])
    by_genus = collections.defaultdict(list)
    for i in range(len(trees)):
        if how[i] == 'measured' and gen[i]: by_genus[gen[i]].append(h[i])
    med = {g: statistics.median(v) for g, v in by_genus.items() if len(v) >= 5}
    allmed = statistics.median([h[i] for i in range(len(trees)) if how[i] == 'measured'])
    every = fit_heights([('*', trees[i].dbh, h[i]) for i in fit_i]).get('*')
    for i, t in enumerate(trees):
        if h[i] is not None: continue
        if t.dbh and gen[i] in fits: h[i], how[i] = fitted(fits[gen[i]], t.dbh), 'fit'
        elif gen[i] in med: h[i], how[i] = med[gen[i]], 'genus median'
        elif every and t.dbh: h[i], how[i] = fitted(every, t.dbh), 'fit of all'
        else: h[i], how[i] = allmed, 'median of all'
    out = dict(lon=np.array([t.lon for t in trees], 'f8'), lat=np.array([t.lat for t in trees], 'f8'), h=np.array(h, 'f4'),
               crown=np.array([c if c else np.nan for c in crown], 'f4'), name=np.array([n[0] for n in nm], object),
               common=np.array([n[1] for n in nm], object), basis=np.full(len(trees), 2, 'u1'), src=np.array(src, 'u1'),
               hsrc=np.array([HSRC.get(w, 2) for w in how], 'u1'))
    rep = dict(total=total, drops=drops, across=across, within=within, missing=missing, asked=asked, refused=0,
               heights=collections.Counter(how), heights_by=collections.Counter((COUNCILS[s][0], w) for s, w in zip(src, how)),
               rank=collections.Counter(n[2] or 'none' for n in nm), rank_by=collections.Counter((COUNCILS[s][0], n[2] or 'none') for s, n in zip(src, nm)),
               utd=collections.Counter(), spellings=collections.Counter(key(t.spelling) for t in trees), taller=taller,
               kept=collections.Counter(COUNCILS[s][0] for s in src), fits=sorted(fits), genus_medians=med, all_median=allmed,
               crowns=sum(1 for c in crown if c))
    return out, rep


def TREES(geo, bounds):
    """The tree contract's hook (tools/bake/tree_hook.py): lon, lat, h (m), crown (m across, or NaN), name (accepted botanical
    name, or ''), common, basis (2, observed), src (0, the City of Sydney) and hsrc (0 the council's own height, 2 estimated)
    for every council tree inside `bounds` (south, west, north, east). Heights are got over the whole map first, so a box bakes
    the trees it holds as the whole city would."""
    t, rep = build(geo)
    out = cut(t, bounds)
    print('trees from the City of Sydney', len(out['lon']), 'of', len(t['lon']), 'in the map;', dict(rep['heights']), flush=True)
    return out


if __name__ == '__main__':
    t, rep = build(sys.argv[1])
    print(json.dumps({k: (dict(v) if isinstance(v, collections.Counter) else {a: dict(b) for a, b in v.items()} if k == 'drops' else v)
                      for k, v in rep.items() if k not in ('genus_medians', 'missing', 'heights_by', 'rank_by', 'utd', 'spellings', 'fits')}, indent=1, default=str))
    print('trees', len(t['lon']), 'not in names.csv', sum(rep['missing'].values()), 'spellings', len(rep['missing']))
