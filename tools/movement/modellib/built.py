"""What is built, from the city's extract (`.geo/<city>/osm/city.osm.pbf`), in the bake's metres: the buildings
(building=*, not building=no) near the places a rule asks about, read once for each rule and cached. The shore's rule asks
whether anything built stands between a trail and the water (leisure.py); the shops' rule takes each building within a
shopping centre's outline for a roof (malls.py)."""
import os, pickle, time

import numpy as np

from . import network as N

PAD_DEG = 2e-4        # degrees: a box in longitude and latitude is padded by this (some 20 m) against the grid's turn


def buildings(city, boxes, why, root=N.ROOT):
    """[polygon] of the buildings whose bounds meet any of `boxes` ((n, 4): x0, y0, x1, y1 in the bake's metres), from the
    city's extract, cached by the extract, `why` and the boxes."""
    import shapely
    boxes = np.asarray(boxes, float).reshape(-1, 4)
    if not len(boxes): return []
    pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): raise SystemExit(f'no {pbf}: the buildings are read from the city\'s extract')
    key = N.digest(os.path.getsize(pbf), int(os.path.getmtime(pbf)), why, np.round(boxes, 1).tobytes())
    cache = os.path.join(N.work_dir(city, root), f'built-{why}-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: return pickle.load(f)
    import osmium
    from .trips import Ends
    g = Ends(city, root).grid; t0 = time.time()
    corners = np.stack([np.column_stack(g.inv(boxes[:, i], boxes[:, j])) for i, j in ((0, 1), (2, 1), (0, 3), (2, 3))], 1)
    lo, hi = corners.min(1) - PAD_DEG, corners.max(1) + PAD_DEG
    lltree = shapely.STRtree(shapely.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1]))
    xytree = shapely.STRtree(shapely.box(boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]))
    out = []; seen = 0
    fp = (osmium.FileProcessor(pbf).with_areas(osmium.filter.KeyFilter('building'))
          .with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)).with_filter(osmium.filter.KeyFilter('building')))
    for a in fp:
        if a.tags.get('building') == 'no': continue
        seen += 1
        try:
            rings = [np.array([(n.lon, n.lat) for n in r], float) for r in a.outer_rings()]
            if not rings: continue
            allr = np.concatenate(rings)
            if not len(lltree.query(shapely.box(*allr.min(0), *allr.max(0)))): continue
            ring = lambda r: np.column_stack(g.fwd(*np.array([(n.lon, n.lat) for n in r], float).T))
            ps = [shapely.Polygon(ring(o), [ring(i) for i in a.inner_rings(o)]) for o in a.outer_rings()]
        except osmium.InvalidLocationError:
            continue
        b = shapely.make_valid(shapely.MultiPolygon(ps) if len(ps) > 1 else ps[0])
        if not b.is_empty and len(xytree.query(b)): out.append(b)
    with open(cache, 'wb') as f: pickle.dump(out, f)
    N.log(f'{city}: {len(out):,} buildings of {seen:,} near the places {why} asks about, from {pbf} in {time.time() - t0:.0f} s')
    return out
