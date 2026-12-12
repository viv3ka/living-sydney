"""The large lone trees of parks, as the people-at-rest bake marks them (tools/bake/rest.py lone_trees): how many stand in
each park, per hectare, and the share of the park their crowns cover. For the shade sheet's labels.

  python tools/dev/rest-park-trees.py <city> <cache> <name regex> ...

  city   a baked city with t tiles (.geo/<id>/city-w)
  cache  the bake's cache, with osm.pkl (.geo/<id>/rest)

Each regex picks the largest park whose name it matches."""
import math, os, pickle, re, sys
import numpy as np, shapely
from shapely import STRtree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake')); import rest as R

city_dir, cache, wanted = sys.argv[1], sys.argv[2], sys.argv[3:]
parks, off, seats = pickle.load(open(f'{cache}/osm.pkl', 'rb'))
for pat in wanted:
    g = max((p for p in parks if p[1] and re.search(pat, p[1])), key=lambda p: p[2].area)[2]
    x0, n0, x1, n1 = g.bounds
    tiles = [(tx, ty) for tx in range(int((x0 - 100) // 1000), int((x1 + 100) // 1000) + 1) for ty in range(int((n0 - 100) // 1000), int((n1 + 100) // 1000) + 1)]
    TP, TH, TC = R.t_trees(city_dir, tiles, crowns=True)
    woods = [w for k, w in off if k in R.WOODS and w.intersects(g.buffer(100))]
    BP, BR, BH = R.lone_trees(TP, TH, STRtree(woods) if woods else None, TC)
    inside = shapely.contains_xy(g, BP[:, 0], BP[:, 1]); tall = shapely.contains_xy(g, TP[:, 0], TP[:, 1]) & (TH >= R.BIG_H)
    ha = g.area / 1e4; crowns = float((math.pi * BR[inside] ** 2).sum()) / g.area
    print(f'{pat}\t{ha:.1f} ha\t{int(inside.sum())} large lone trees ({inside.sum() / ha:.1f} a hectare) of {int(tall.sum())} as tall'
          f'\ttheir crowns over {100 * crowns:.1f}% of the park\tmedian height {np.median(BH[inside]) if inside.any() else 0:.1f} m, crown radius {np.median(BR[inside]) if inside.any() else 0:.1f} m')
