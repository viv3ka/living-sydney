"""Federation Square's floor from the City of Melbourne's 3D Point Cloud 2018 (CC BY 4.0): writes tools/bake/cities/
melbourne_federation_square_levels.json, which cities/melbourne_federation_square.py reads.

  CITY=melbourne .geo/venv/bin/python tools/dev/square_levels.py <folder holding Tile_+016_+010.las and Tile_+016_+011.las>

The tiles come out of CoM_Point_Cloud_2018_LAS.zip (data.melbourne.vic.gov.au, city-of-melbourne-3d-point-cloud-2018), 25 to 45 MB
each packed. The survey gives every surface seen from the air, about seven points to the square metre, good to 25 cm. The floor is
the smooth surface under its lowest points: whatever stands more than a hand's breadth above it (people, umbrellas, trees, awnings)
is left out, and buildings are cut away first. There are two floors, because they meet at walls: the bluestone court by Swanston and
Flinders Streets, and the sandstone square with the terrace that climbs behind the court's wall.
"""
import glob, json, math, os, sys
import numpy as np
import shapely
from scipy.sparse import coo_matrix, vstack, diags
from scipy.sparse.linalg import spsolve
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake'))
from geo import fwd
from cities.classical import Frame
import cities.melbourne_federation_square as S


def mga(lon, lat):
    """Easting and northing in MGA zone 55 (GDA94)."""
    a, f = 6378137., 1 / 298.257222101; e2 = f * (2 - f); p, l = math.radians(lat), math.radians(lon - 147); n = a / math.sqrt(1 - e2 * math.sin(p) ** 2)
    t = math.tan(p) ** 2; ep = e2 / (1 - e2); c = ep * math.cos(p) ** 2; w = l * math.cos(p)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32) * math.sin(2 * p) + 15 * e2 ** 2 / 256 * math.sin(4 * p) - 5 * e2 ** 3 / 256 * p - 45 * e2 ** 3 / 1024 * math.sin(2 * p) + 45 * e2 ** 3 / 1024 * math.sin(4 * p) - 35 * e2 ** 3 / 3072 * math.sin(6 * p))
    return 500000 + .9996 * n * (w + (1 - t + c) * w ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * ep) * w ** 5 / 120), 1e7 + .9996 * (m + n * math.tan(p) * (w * w / 2 + (5 - t + 9 * c + 4 * c * c) * w ** 4 / 24))


def points(folder):
    """(b, a, z) of every point near the square, in the model's frame."""
    P = []
    for f in sorted(glob.glob(os.path.join(folder, '*.las'))):
        d = open(f, 'rb').read(); at, n = (int.from_bytes(d[i:i + 4], 'little') for i in (96, 107)); k = np.frombuffer(d, '<f8', 6, 131)
        size = int.from_bytes(d[105:107], 'little'); r = np.frombuffer(d, np.dtype([('x', '<i4', 3), ('_', 'u1', size - 12)]), n, at); P.append(r['x'] * k[:3] + k[3:])
    P = np.vstack(P); e, n = mga(S.LON, S.LAT); P = P[(abs(P[:, 0] - e) < 180) & (abs(P[:, 1] - n) < 150)]
    G = [(S.LON + i * .0008, S.LAT + j * .0006) for i in (-1, 0, 1) for j in (-1, 0, 1)]; one = np.ones((9, 1))
    K = np.linalg.lstsq(np.hstack([np.array([mga(*g) for g in G]) - (e, n), one]), np.array([[float(v) for v in fwd(*g)] for g in G]), rcond=None)[0]
    F = Frame(S.LON, S.LAT, S.AXIS); d = np.hstack([P[:, :2] - (e, n), np.ones((len(P), 1))]) @ K - F.O[:2]
    return np.column_stack([d @ F.B[:2], d @ F.A[:2], P[:, 2]])


def floor(Q, area, b0, a0, nb, na, s):
    """Heights at the nodes of a grid, [a][b], of the smooth surface under the points inside area."""
    Q = Q[shapely.contains_xy(area, Q[:, 0], Q[:, 1])]; cell = np.unique(np.floor(Q[:, :2]), axis=0, return_inverse=True)[1].ravel()
    low = np.full(cell.max() + 1, np.inf); np.minimum.at(low, cell, Q[:, 2]); Q = Q[Q[:, 2] < low[cell] + .6]
    x, y = (Q[:, 0] - b0) / s, (Q[:, 1] - a0) / s; ok = (x >= 0) & (y >= 0) & (x < nb - 1) & (y < na - 1); x, y, z = x[ok], y[ok], Q[ok, 2]
    i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; r = np.arange(len(z)); at = lambda i, j: j * nb + i
    A = coo_matrix((np.concatenate([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v]), (np.tile(r, 4), np.concatenate([at(i, j), at(i + 1, j), at(i, j + 1), at(i + 1, j + 1)]))), (len(z), nb * na)).tocsr()
    I, J = np.meshgrid(np.arange(nb), np.arange(na)); R = []
    for di, dj in ((1, 0), (0, 1)):
        m = (I + 2 * di < nb) & (J + 2 * dj < na); p, q = I[m], J[m]; k = np.arange(len(p))
        R.append(coo_matrix((np.concatenate([np.ones(len(p)), -2 * np.ones(len(p)), np.ones(len(p))]), (np.tile(k, 3), np.concatenate([at(p, q), at(p + di, q + dj), at(p + 2 * di, q + 2 * dj)]))), (len(p), nb * na)))
    R = vstack(R).tocsr(); w = np.ones(len(z)); h = None
    for step in range(40):
        h = spsolve((A.T @ diags(w) @ A + (3. if step < 15 else 1.) * R.T @ R).tocsc(), A.T @ (w * z)); d = z - A @ h
        w = np.where(d > 0, 1 / (1 + (d / .08) ** 4), 1 / (1 + (d / .5) ** 2)); w = np.maximum(w, 1e-4)
    good = w > .3; print('points kept', good.sum(), 'of', len(z), '; residual', np.round(np.std(d[good]), 3)); return h.reshape(na, nb)


if __name__ == '__main__':
    Q = points(sys.argv[1]); built = shapely.union_all([shapely.Polygon(q).buffer(1.0) for q in S.BUILDINGS]); out = {}
    for name, area, (b0, a0, nb, na) in (('court', S.court().buffer(-.6), (-128, -64, 23, 38)), ('square', S.stone().buffer(-.6), (-104, -64, 53, 36))):
        h = floor(Q, area.difference(built), b0, a0, nb, na, 4.0); out[name] = dict(b0=b0, a0=a0, step=4, dm=[[int(round(v * 10)) for v in r] for r in h])
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake', 'cities', 'melbourne_federation_square_levels.json')
    s = json.dumps(out).replace('], [', '],\n[').replace(', ', ',').replace('"square"', '\n"square"'); open(here, 'w').write(s + '\n'); print(len(s), 'bytes')
