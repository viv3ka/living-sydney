"""What a vessel may lie against, for the server to turn the ones that report no heading (server/src/adapters/sea/_berths.ts):

  CITY=sydney .geo/venv/bin/python tools/bake/berths.py .geo/sydney shared/berths/sydney.json

From the city's OpenStreetMap extract (osm/city.osm.pbf): every pier, pontoon, quay and breakwater near the sea, drawn as an area or as a
line (a marina's walkways and fingers are mostly lines, which the bake leaves out), and the shore of the sea and of the tidal
water joined to it. Coordinates are decimetres in the city's frame (x east, z south), each point after a path's first as its
step from the one before."""
import sys, os, json
import numpy as np, osmium, shapely, duckdb
from shapely import wkb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import to_local, fwd, CITY

KINDS = ('pier', 'quay', 'breakwater')
NEAR = 30.0        # metres of the sea a pier must come within
JOIN = 15.0        # a water polygon this near the sea, or near one so joined, is part of it (gaps at bridges and mapping seams)
SIMPLE = 0.7       # metres the outlines are simplified to: less than a yacht's beam


def read(pbf):
    fab, piers, water = osmium.geom.WKBFactory(), [], []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        t = o.tags
        if o.is_way() and t.get('man_made') in KINDS and not (o.is_closed() and t.get('area') != 'no'):
            try: piers.append((to_local(wkb.loads(fab.create_linestring(o), hex=True)), t.get('floating') == 'yes'))
            except Exception: pass
        elif o.is_area():
            pier, wet = t.get('man_made') in KINDS, t.get('natural') == 'water' or t.get('waterway') in ('riverbank', 'dock')
            if not (pier or wet): continue
            try: g = to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
            except Exception: continue
            g = g if g.is_valid else g.buffer(0)
            if pier: piers.append((g, t.get('floating') == 'yes'))
            elif g.area > 2000 and t.get('water') not in ('wastewater', 'reservoir', 'pond', 'basin'): water.append(g)
    return piers, water


def joined(ocean, water):
    """The sea and every water polygon that reaches it, one through another."""
    sea, left = [g if g.is_valid else g.buffer(0) for g in ocean], list(water)
    edge = list(sea)
    while edge and left:
        tree = shapely.STRtree(edge); hit = set(tree.query(np.array(left, dtype=object), predicate='dwithin', distance=JOIN)[0].tolist())
        edge = [left[i] for i in sorted(hit)]; left = [g for i, g in enumerate(left) if i not in hit]; sea += edge
    return shapely.union_all(sea)


def steps(c):
    """A path's points (east, north) as decimetre integers in the app's frame (z south), stepwise."""
    q = np.round(np.column_stack([c[:, 0], -c[:, 1]]) * 10).astype(int)
    q = q[np.concatenate([[True], np.any(np.diff(q, axis=0) != 0, axis=1)])]
    return np.vstack([q[:1], np.diff(q, axis=0)]).ravel().tolist() if len(q) > 1 else None


def paths(g):
    parts = shapely.get_parts(g)
    for p in parts:
        if p.geom_type == 'Polygon': yield from (shapely.get_coordinates(r) for r in [p.exterior, *p.interiors])
        elif p.geom_type in ('LineString', 'LinearRing'): yield shapely.get_coordinates(p)


def main(geo, out):
    piers, water = read(f'{geo}/osm/city.osm.pbf')
    rows = duckdb.connect().execute(f"select wkb from '{geo}/overture/water.parquet' where subtype = 'ocean'").fetchall()
    sea = joined([to_local(shapely.from_wkb(bytes(r[0]))) for r in rows], water); shapely.prepare(sea)
    b = CITY['ocean']['ships']; (x0, x1), (n0, n1) = fwd([b['west'], b['east']], [b['south'], b['north']]); box = shapely.box(x0, n0, x1, n1)
    near = [(g, f) for g, f in piers if shapely.dwithin(g, sea, NEAR) and g.intersects(box)]
    solid = shapely.union_all([g for g, _ in near if g.area > 0] or [shapely.Polygon()])
    # the shore alone: the sea's outline, without the cuts at the data's own edge (Overture's tiles and the extract's box)
    shore = shapely.line_merge(shapely.intersection(shapely.simplify(sea, SIMPLE).boundary, shapely.box(*[v + s for v, s in zip(box.bounds, (5, 5, -5, -5))])))
    d = {'source': '© OpenStreetMap contributors, ODbL', 'piers': [], 'pontoons': [], 'shore': []}
    for g, f in near:
        for c in paths(shapely.simplify(g, SIMPLE / 2)):
            s = steps(c)
            if s: d['pontoons' if f else 'piers'].append(s)
    for c in paths(shore):
        s = steps(c)
        if s: d['shore'].append(s)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    print(out, os.path.getsize(out), 'bytes;', {k: (len(v), sum(len(p) // 2 for p in v)) for k, v in d.items() if k != 'source'}, 'pier m2', round(solid.area))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
