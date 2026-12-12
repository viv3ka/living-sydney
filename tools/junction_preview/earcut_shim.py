"""mapbox_earcut's one function, from shapely (GEOS's constrained Delaunay triangulation), for Pyodide, which has no
mapbox_earcut. Install it as mapbox_earcut where that is missing. The triangles differ from earcut's; they cover the same
polygon."""
import numpy as np, shapely

def triangulate_float64(v, ends):
    v = np.asarray(v, float); rings, s = [], 0
    for e in np.asarray(ends).tolist(): rings.append(v[s:e]); s = e
    tris = shapely.constrained_delaunay_triangles(shapely.Polygon(rings[0], rings[1:]))
    at = {(x, y): i for i, (x, y) in enumerate(v.tolist())}; out = []
    for t in tris.geoms:
        c = t.exterior.coords
        try: out += [at[c[0]], at[c[1]], at[c[2]]]
        except KeyError: pass                                  # a point GEOS moved: drop the triangle
    return np.array(out, np.uint32)
