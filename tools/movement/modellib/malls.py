"""Shops under one roof are one place (the review of 8 December 2026). The enclosed shopping centres of OpenStreetMap
(shop=mall, as a closed way or a multipolygon, from the city's extract `.geo/<city>/osm/city.osm.pbf`), in the bake's
metres, and the centre each 100 m cell of the trip ends' grid lies in (its middle inside the centre's outline). The walks
between two places of one centre are made inside it: they count toward what each place sends and draws, and are not laid
on the network (assign.run's `indoor`), so that a centre's shoppers are not walked round its service roads and car parks.

Under one roof only (the review of e749ea1, 8 December 2026): an outline is a centre where it is a building itself
(building=* on the shop=mall outline) or one building covers COVER or more of it; an open-air centre, its shops along
streets of its own (Rouse Hill Town Centre's Main Street), is walked outdoors like any street.
"""
import os, pickle, time

import numpy as np

from . import network as N

TAG = ('shop', 'mall')
COVER = 0.5           # an outline one building covers this much of is under one roof
RULE = 'malls-2'


def covered(poly, building, buildings):
    """Whether an outline is shops under one roof: it is a building, or one of `buildings` covers COVER or more of it."""
    if building: return True
    a = poly.area
    return a > 0 and any(b.intersection(poly).area >= COVER * a for b in buildings)


def outlines(city, root=N.ROOT):
    """[(polygon, name, OpenStreetMap id, whether the outline is a building)] of the city's shopping centres (shop=mall),
    cached by the extract's size and time."""
    pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): raise SystemExit(f'no {pbf}: the shopping centres are read from the city\'s extract')
    key = N.digest(os.path.getsize(pbf), int(os.path.getmtime(pbf)), RULE)
    cache = os.path.join(N.work_dir(city, root), f'malls-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: return pickle.load(f)
    import osmium, shapely
    from .trips import Ends
    g = Ends(city, root).grid; t0 = time.time(); out = []
    fp = (osmium.FileProcessor(pbf).with_areas(osmium.filter.TagFilter(TAG))
          .with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)).with_filter(osmium.filter.TagFilter(TAG)))
    for a in fp:
        polys = []
        try:
            for outer in a.outer_rings():
                ring = lambda r: np.column_stack(g.fwd(*np.array([(n.lon, n.lat) for n in r], float).T))
                polys.append(shapely.Polygon(ring(outer), [ring(inner) for inner in a.inner_rings(outer)]))
        except osmium.InvalidLocationError:
            continue
        if not polys: continue
        poly = shapely.make_valid(shapely.MultiPolygon(polys) if len(polys) > 1 else polys[0])
        out.append((poly, a.tags.get('name', ''), ('w' if a.from_way() else 'r') + str(a.orig_id()), a.tags.get('building', 'no') != 'no'))
    with open(cache, 'wb') as f: pickle.dump(out, f)
    N.log(f'{city}: {len(out):,} shopping centres\' outlines (shop=mall) from {pbf} in {time.time() - t0:.0f} s')
    return out


def roofs(city, M, root=N.ROOT):
    """For each outline of M, the share of it that the building covering most of it covers (0 where none), from the
    buildings of the city's extract (building=*, not building=no), cached by the extract and the outlines."""
    import shapely
    pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    key = N.digest(os.path.getsize(pbf), int(os.path.getmtime(pbf)), RULE, [m[2] for m in M])
    cache = os.path.join(N.work_dir(city, root), f'roofs-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: return pickle.load(f)
    import osmium
    from .trips import Ends
    g = Ends(city, root).grid; t0 = time.time()
    polys = [m[0] for m in M]; tree = shapely.STRtree(polys); best = np.zeros(len(M)); seen = 0
    lo = np.array([g.inv(*shapely.bounds(p)[:2]) for p in polys]); hi = np.array([g.inv(*shapely.bounds(p)[2:]) for p in polys])
    lltree = shapely.STRtree(shapely.box(lo[:, 0] - 1e-4, lo[:, 1] - 1e-4, hi[:, 0] + 1e-4, hi[:, 1] + 1e-4))
    fp = (osmium.FileProcessor(pbf).with_areas(osmium.filter.KeyFilter('building'))
          .with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)).with_filter(osmium.filter.KeyFilter('building')))
    for a in fp:
        if a.tags.get('building') == 'no': continue
        try:
            rings = [np.array([(n.lon, n.lat) for n in r], float) for r in a.outer_rings()]
        except osmium.InvalidLocationError:
            continue
        if not rings: continue
        allr = np.concatenate(rings); bx = shapely.box(*allr.min(0), *allr.max(0))
        if not len(lltree.query(bx)): continue
        seen += 1
        try:
            ring = lambda r: np.column_stack(g.fwd(*np.array([(n.lon, n.lat) for n in r], float).T))
            ps = [shapely.Polygon(ring(o), [ring(i) for i in a.inner_rings(o)]) for o in a.outer_rings()]
        except osmium.InvalidLocationError:
            continue
        b = shapely.make_valid(shapely.MultiPolygon(ps) if len(ps) > 1 else ps[0])
        for k in tree.query(b, predicate='intersects'):
            if polys[k].area > 0: best[k] = max(best[k], b.intersection(polys[k]).area / polys[k].area)
    with open(cache, 'wb') as f: pickle.dump(best, f)
    N.log(f'{city}: {seen:,} buildings over the shopping centres\' outlines, from {pbf} in {time.time() - t0:.0f} s')
    return best


def kept(city, root=N.ROOT):
    """The outlines that are shops under one roof (covered), and what was kept: {outlines, buildings, covered, left, the
    centres before the rule and after it (outlines that touch or overlap merged), the names of the centres left out}."""
    M = outlines(city, root)
    if not M: return [], {'outlines': 0}
    best = roofs(city, M, root)
    keep = [bool(m[3] or best[k] >= COVER) for k, m in enumerate(M)]
    K = [m for m, k in zip(M, keep) if k]
    out = {'outlines': len(M), 'buildings': int(sum(bool(m[3]) for m in M)), 'covered': int(sum(k and not m[3] for m, k in zip(M, keep))), 'cover': COVER,
           'centresBefore': len(_merge(M)), 'centres': len(_merge(K)),
           'leftOut': sorted({m[1] for m, k in zip(M, keep) if not k and m[1]} - {m[1] for m in K})}
    return K, out


def _merge(M):
    import shapely
    if not M: return []
    merged = shapely.unary_union([m[0] for m in M])
    return list(merged.geoms) if hasattr(merged, 'geoms') else [merged]


def centres(city, root=N.ROOT):
    """The centres as one outline each: the outlines under one roof (kept), those that touch or overlap one centre (a
    centre mapped as its site and as its building, or in parts, as Chadstone and Westfield Parramatta are). [(outline, names)]."""
    import shapely
    M = kept(city, root)[0]
    if not M: return []
    parts = _merge(M)
    tree = shapely.STRtree([m[0] for m in M])
    return [(g, sorted({M[i][1] for i in tree.query(g, predicate='intersects') if M[i][1]})) for g in parts]


def cells(city, ends, root=N.ROOT):
    """(the centre each cell of the trip ends' grid lies in, -1 where none: (h, w) int32; the centres' names)."""
    import shapely
    M = centres(city, root)
    unit = np.full((ends.h, ends.w), -1, np.int32)
    if not M: return unit, []
    r, c = np.mgrid[0:ends.h, 0:ends.w]
    x = ends.x0 + (c.ravel() + 0.5) * ends.cell; y = ends.n0 + (r.ravel() + 0.5) * ends.cell
    tree = shapely.STRtree([m[0] for m in M])
    qi, mi = tree.query(shapely.points(x, y), predicate='within')
    flat = unit.ravel(); flat[qi] = mi
    return flat.reshape(ends.h, ends.w), ['; '.join(m[1]) for m in M]


def of(xy, unit, ends, cells=False):
    """The centre each point lies in by its cell (-1 where none); with `cells`, (centre, the cell's index, -1 outside)."""
    r = np.floor((xy[:, 1] - ends.n0) / ends.cell).astype(int); c = np.floor((xy[:, 0] - ends.x0) / ends.cell).astype(int)
    inside = (r >= 0) & (r < ends.h) & (c >= 0) & (c < ends.w)
    u = np.where(inside, unit[np.clip(r, 0, ends.h - 1), np.clip(c, 0, ends.w - 1)], -1)
    return (u, np.where(inside, r * ends.w + c, -1)) if cells else u
