"""Shops under one roof are one place (the review of 8 December 2026). The enclosed shopping centres of OpenStreetMap
(shop=mall, as a closed way or a multipolygon, from the city's extract `.geo/<city>/osm/city.osm.pbf`), in the bake's
metres, and the roof each 100 m cell of the trip ends' grid lies under (its middle within it). The walks between two
places under one roof are made inside it: they count toward what each place sends and draws, and are not laid
on the network (assign.run's `indoor`), so that a centre's shoppers are not walked round its service roads and car parks.

A roof is a building (the orchestrator's decision on the round at aee8348, 8 December 2026). Within a shop=mall outline,
each building (building=*, from the city's extract, half or more of its footprint within the outline), touching buildings
taken as one, is a roof, and an outline that is itself a building is one; the walks between two places under one roof are
made inside it. An enclosed centre whose mapped outline takes in its car parks (Highpoint) stays indoors; an open-air
centre's streets (Rouse Hill Town Centre's Main Street, QV's laneways) are walked outdoors like any street. The review of
e749ea1's rule, an outline one building covers half of, is gone.
"""
import os, pickle, time

import numpy as np

from . import network as N

TAG = ('shop', 'mall')
INSIDE = 0.5          # a building is a centre's where this share of its footprint lies within the outline
TOUCH_M = 0.5         # buildings this near each other touch: one roof
RULE = 'malls-3'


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


def roofs_of(M, buildings):
    """The roofs of the outlines M [(polygon, name, id, whether it is a building)]: each building of `buildings` half or more
    of whose footprint lies within an outline, and each outline that is a building, those touching (within TOUCH_M) one
    roof. [(roof, [the names of the outlines it lies in])], largest first."""
    import shapely
    if not M: return []
    polys = [m[0] for m in M]; tree = shapely.STRtree(polys); parts, names = [], []
    for m in M:
        if m[3]: parts.append(m[0]); names.append({m[1]} if m[1] else set())
    for b in buildings:
        a = b.area
        if a <= 0: continue
        ks = [k for k in tree.query(b, predicate='intersects') if b.intersection(polys[k]).area >= INSIDE * a]
        if ks: parts.append(b); names.append({M[k][1] for k in ks if M[k][1]})
    if not parts: return []
    root = list(range(len(parts)))
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    qi, pi = shapely.STRtree(parts).query(np.array(parts, dtype=object), predicate='dwithin', distance=TOUCH_M)
    for i, j in zip(qi, pi): root[find(i)] = find(j)
    groups = {}
    for i in range(len(parts)): groups.setdefault(find(i), []).append(i)
    out = [(shapely.unary_union([parts[i] for i in g]), sorted(set().union(*[names[i] for i in g]))) for g in groups.values()]
    return sorted(out, key=lambda r: -r[0].area)


def roofs(city, root=N.ROOT):
    """The city's roofs (roofs_of), from its shopping centres' outlines and the buildings over them (built.py)."""
    import shapely
    from . import built as B
    M = outlines(city, root)
    if not M: return []
    return roofs_of(M, B.buildings(city, np.array([shapely.bounds(m[0]) for m in M]), 'malls', root))


def record(city, root=N.ROOT):
    """What the city's shopping centres come to: {outlines, the outlines that are buildings, the centres (outlines that
    touch or overlap merged), the roofs, the roofs holding a cell's middle, by name the centres named in the review}."""
    from .trips import Ends
    M = outlines(city, root)
    if not M: return {'outlines': 0}
    R = roofs(city, root); unit = unit_of(R, Ends(city, root))
    held = np.bincount(unit[unit >= 0].ravel(), minlength=len(R))
    return {'outlines': len(M), 'buildings': int(sum(bool(m[3]) for m in M)), 'centres': len(_merge(M)), 'roofs': len(R),
            'roofsWithACell': int((held >= 1).sum()), 'roofsWithTwoCells': int((held >= 2).sum()), 'inside': INSIDE, 'touchM': TOUCH_M}


def _merge(M):
    import shapely
    if not M: return []
    merged = shapely.unary_union([m[0] for m in M])
    return list(merged.geoms) if hasattr(merged, 'geoms') else [merged]


def unit_of(R, ends):
    """The roof each cell of the trip ends' grid lies under (its middle within it), -1 where none: (h, w) int32."""
    import shapely
    unit = np.full((ends.h, ends.w), -1, np.int32)
    if not R: return unit
    r, c = np.mgrid[0:ends.h, 0:ends.w]
    x = ends.x0 + (c.ravel() + 0.5) * ends.cell; y = ends.n0 + (r.ravel() + 0.5) * ends.cell
    qi, mi = shapely.STRtree([g for g, _ in R]).query(shapely.points(x, y), predicate='within')
    flat = unit.ravel(); flat[qi] = mi
    return flat.reshape(ends.h, ends.w)


def cells(city, ends, root=N.ROOT):
    """(the roof each cell of the trip ends' grid lies under, -1 where none: (h, w) int32; the roofs' names)."""
    R = roofs(city, root)
    return unit_of(R, ends), ['; '.join(n) for _, n in R]


def of(xy, unit, ends, cells=False):
    """The centre each point lies in by its cell (-1 where none); with `cells`, (centre, the cell's index, -1 outside)."""
    r = np.floor((xy[:, 1] - ends.n0) / ends.cell).astype(int); c = np.floor((xy[:, 0] - ends.x0) / ends.cell).astype(int)
    inside = (r >= 0) & (r < ends.h) & (c >= 0) & (c < ends.w)
    u = np.where(inside, unit[np.clip(r, 0, ends.h - 1), np.clip(c, 0, ends.w - 1)], -1)
    return (u, np.where(inside, r * ends.w + c, -1)) if cells else u
