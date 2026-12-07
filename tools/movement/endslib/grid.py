"""The 100 m grid the trip ends are laid on: the bake's frame (tools/bake/geo.py), its tiles cut ten by ten.

Cell (r, c) covers x from x0 + 100c to x0 + 100(c + 1) and n from n0 + 100r to n0 + 100(r + 1), in metres east and north of
the city's centre; row 0 is the southernmost. The grid starts at the bake's first tile, so a cell never straddles a tile.
Shapes are laid on a fine grid of 20 m first (five by five to a cell) and summed, so that a mesh block a few cells wide is
shared among them by how much of it each holds.
"""
import json, math, os
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TILE = 1000


def frame(city):
    """The bake's frame for a city, as tools/bake/geo.py computes it (tests hold the two together)."""
    with open(os.path.join(ROOT, 'shared', 'cities', city + '.json'), encoding='utf-8') as f: c = json.load(f)
    lat0, lon0 = c['center']['lat'], c['center']['lon']
    p = math.radians(lat0)
    m_lat = 111132.954 - 559.822 * math.cos(2 * p) + 1.175 * math.cos(4 * p)
    m_lon = 111412.84 * math.cos(p) - 93.5 * math.cos(3 * p) + 0.118 * math.cos(5 * p)
    S, W, N, E = (c['bounds'][k] for k in ('south', 'west', 'north', 'east'))
    X0, N0 = (W - lon0) * m_lon, (S - lat0) * m_lat
    X1, N1 = (E - lon0) * m_lon, (N - lat0) * m_lat
    return dict(lat0=lat0, lon0=lon0, m_lat=m_lat, m_lon=m_lon, bounds=(S, W, N, E), box=(X0, N0, X1, N1),
                tiles=(math.floor(X0 / TILE), math.floor(N0 / TILE), math.floor(X1 / TILE), math.floor(N1 / TILE)))


class Grid:
    def __init__(self, city, cell=100, fine=20):
        f = frame(city)
        self.city, self.f, self.cell, self.fine = city, f, cell, fine
        tx0, ty0, tx1, ty1 = f['tiles']
        self.x0, self.n0 = tx0 * TILE, ty0 * TILE
        self.w, self.h = (tx1 - tx0 + 1) * TILE // cell, (ty1 - ty0 + 1) * TILE // cell
        self.k = cell // fine
        self.fw, self.fh = self.w * self.k, self.h * self.k
        self.box = f['box']

    def fwd(self, lon, lat):
        f = self.f
        return (np.asarray(lon, float) - f['lon0']) * f['m_lon'], (np.asarray(lat, float) - f['lat0']) * f['m_lat']

    def inv(self, x, n):
        f = self.f
        return np.asarray(x, float) / f['m_lon'] + f['lon0'], np.asarray(n, float) / f['m_lat'] + f['lat0']

    def in_box(self, x, n):
        X0, N0, X1, N1 = self.box
        x, n = np.asarray(x), np.asarray(n)
        return (x >= X0) & (x < X1) & (n >= N0) & (n < N1)

    def rc(self, x, n, cell=None):
        """Row and column of each point on a grid of `cell` metres (this grid's by default); -1 where off the grid."""
        cell = cell or self.cell
        w, h = self.w * self.cell // cell, self.h * self.cell // cell
        c = np.floor((np.asarray(x, float) - self.x0) / cell).astype(np.int64)
        r = np.floor((np.asarray(n, float) - self.n0) / cell).astype(np.int64)
        ok = (c >= 0) & (c < w) & (r >= 0) & (r < h)
        return np.where(ok, r, -1), np.where(ok, c, -1)

    def points(self, x, n, weights=None, cell=None):
        """Sum weights (or count points) into cells; points outside the box are left out."""
        cell = cell or self.cell
        w, h = self.w * self.cell // cell, self.h * self.cell // cell
        r, c = self.rc(x, n, cell)
        ok = (r >= 0) & self.in_box(x, n)
        wt = np.ones(len(r)) if weights is None else np.asarray(weights, float)
        return np.bincount((r * w + c)[ok], weights=wt[ok], minlength=w * h).reshape(h, w)

    def coarsen(self, a, k):
        """Sum k by k blocks: a 100 m array to 500 m with k = 5."""
        h, w = a.shape
        return a.reshape(h // k, k, w // k, k).sum(axis=(1, 3))

    def box_mask(self):
        """True for cells whose centre lies in the city's box."""
        xs = self.x0 + (np.arange(self.w) + 0.5) * self.cell
        ns = self.n0 + (np.arange(self.h) + 0.5) * self.cell
        X, Nn = np.meshgrid(xs, ns)
        return self.in_box(X, Nn)

    def fine_transform(self):
        """The affine transform of the fine grid for rasterio, north up (row 0 at the north; flip to store)."""
        from affine import Affine
        return Affine(self.fine, 0, self.x0, 0, -self.fine, self.n0 + self.fh * self.fine)

    def fine_box_mask(self):
        xs = self.x0 + (np.arange(self.fw) + 0.5) * self.fine
        ns = self.n0 + (np.arange(self.fh) + 0.5) * self.fine
        X0, N0, X1, N1 = self.box
        return ((ns >= N0) & (ns < N1))[:, None] & ((xs >= X0) & (xs < X1))[None, :]

    def describe(self):
        lon0, lat0 = self.inv(self.x0, self.n0)
        lon1, lat1 = self.inv(self.x0 + self.w * self.cell, self.n0 + self.h * self.cell)
        return {'cell': self.cell, 'x0': self.x0, 'n0': self.n0, 'w': self.w, 'h': self.h,
                'rows': 'row 0 is the southernmost; cell (r, c) covers x0 + cell*c to x0 + cell*(c + 1) east and n0 + cell*r to n0 + cell*(r + 1) north',
                'frame': f'metres east and north of the city centre ({self.f["lat0"]}, {self.f["lon0"]}), as tools/bake/geo.py',
                'lonlat': {'southwest': [round(float(lon0), 6), round(float(lat0), 6)], 'northeast': [round(float(lon1), 6), round(float(lat1), 6)]},
                'box': {'south': self.f['bounds'][0], 'west': self.f['bounds'][1], 'north': self.f['bounds'][2], 'east': self.f['bounds'][3],
                        'note': 'cells outside the box hold nothing'}}


def spread_to_cells(values, pix_owner, npix, coarse_idx, ncell):
    """Share each owner's value evenly over the fine pixels it holds and sum them by cell.

    values[i] is owner i's total; pix_owner[p] the owner of fine pixel p (-1 for none); npix[i] how many pixels owner i has;
    coarse_idx[p] the cell of pixel p. An owner with no pixel adds nothing here (its caller places it).
    """
    per = np.where(npix > 0, values / np.maximum(npix, 1), 0.0)
    ok = pix_owner >= 0
    return np.bincount(coarse_idx[ok], weights=per[pix_owner[ok]], minlength=ncell)


def share_by_weight(total_by_area, area_of_pix, weight_of_pix, coarse_idx, ncell, inbox_share=None, by_area=False):
    """Share each area's total over its pixels in proportion to a weight; an area whose pixels weigh nothing is shared evenly.

    total_by_area[a]: the count for area a; area_of_pix[p]: area of pixel p (-1 none); weight_of_pix[p] >= 0.
    inbox_share[a]: the part of area a's count that falls in the box (1 where the area lies wholly in it).
    Returns the cells' sums and, for each area, the part of its count placed; with by_area, also (area, cell, value) for
    each cell and area that meet, so that a cell cut by two areas keeps each one's part.
    """
    na = len(total_by_area)
    ok = area_of_pix >= 0
    a = area_of_pix[ok]
    wsum = np.bincount(a, weights=weight_of_pix[ok], minlength=na)
    nsum = np.bincount(a, minlength=na).astype(float)
    even = wsum <= 0
    share = np.ones(na) if inbox_share is None else np.asarray(inbox_share, float)
    tot = np.asarray(total_by_area, float) * share
    per_w = np.where(even, 0.0, tot / np.where(wsum > 0, wsum, 1))
    per_n = np.where(even & (nsum > 0), tot / np.maximum(nsum, 1), 0.0)
    pv = weight_of_pix[ok] * per_w[a] + per_n[a]
    placed = np.bincount(a, weights=pv, minlength=na)
    cells = np.bincount(coarse_idx[ok], weights=pv, minlength=ncell)
    if not by_area: return cells, placed
    key = a.astype(np.int64) * ncell + coarse_idx[ok]
    u, inv = np.unique(key, return_inverse=True)
    v = np.bincount(inv, weights=pv, minlength=len(u))
    m = v > 0
    return cells, placed, (u[m] // ncell, u[m] % ncell, v[m])
