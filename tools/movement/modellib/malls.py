"""Shops under one roof are one place (the review of 8 December 2026). The enclosed shopping centres of OpenStreetMap
(shop=mall, as a closed way or a multipolygon, from the city's extract `.geo/<city>/osm/city.osm.pbf`), in the bake's
metres, and the centre each 100 m cell of the trip ends' grid lies in (its middle inside the centre's outline). The walks
between two places of one centre are made inside it: they count toward what each place sends and draws, and are not laid
on the network (assign.run's `indoor`), so that a centre's shoppers are not walked round its service roads and car parks.
"""
import os, pickle, time

import numpy as np

from . import network as N

TAG = ('shop', 'mall')
RULE = 'malls-1'


def outlines(city, root=N.ROOT):
    """[(polygon, name, OpenStreetMap id)] of the city's enclosed shopping centres, cached by the extract's size and time."""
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
        out.append((poly, a.tags.get('name', ''), ('w' if a.from_way() else 'r') + str(a.orig_id())))
    with open(cache, 'wb') as f: pickle.dump(out, f)
    N.log(f'{city}: {len(out):,} enclosed shopping centres (shop=mall) from {pbf} in {time.time() - t0:.0f} s')
    return out


def centres(city, root=N.ROOT):
    """The centres as one outline each: outlines that touch or overlap are one centre (a centre mapped as its site and as
    its building, or in parts, as Chadstone and Westfield Parramatta are). [(outline, names)]."""
    import shapely
    M = outlines(city, root)
    if not M: return []
    merged = shapely.unary_union([m[0] for m in M])
    parts = list(merged.geoms) if hasattr(merged, 'geoms') else [merged]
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


def of(xy, unit, ends):
    """The centre each point lies in by its cell (-1 where none)."""
    r = np.floor((xy[:, 1] - ends.n0) / ends.cell).astype(int); c = np.floor((xy[:, 0] - ends.x0) / ends.cell).astype(int)
    inside = (r >= 0) & (r < ends.h) & (c >= 0) & (c < ends.w)
    return np.where(inside, unit[np.clip(r, 0, ends.h - 1), np.clip(c, 0, ends.w - 1)], -1)
