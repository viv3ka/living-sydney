"""A fixture of the tree hook (tools/bake/cities/__init__.py, TREES and TREE_SOURCES): invented trees in central Melbourne, in
the shape a city's reader returns, to prove the bake before any council's data is read. Not data: no tree here was surveyed.

  CITY=melbourne BAKE_BOX=-37.86,144.88,-37.79,144.99 BAKE_TREES=trees_fixture  .geo/venv/bin/python tools/bake/bake.py ...

Each group tries one path: a species with its own trait row (planes on St Kilda Road, jacarandas in the Carlton Gardens), a
species drawn from its genus's row (river red gums in the Fitzroy Gardens), a species with no row (elms in the Treasury
Gardens), trees a council lists without a species (Birrarung Marr), and estimated trees from a second source (Yarra Park).
Their heights are known each of the three ways (hsrc): the planes', figs' and unnamed trees' measured by the council, the
gums' from the air, the jacarandas', elms' and yellow boxes' estimated.
"""
import numpy as np

TREE_SOURCES = [
    {'id': 'fixture-inventory', 'name': 'Fixture Council', 'asof': '2026', 'licence': 'test fixture, not data'},
    {'id': 'fixture-vegetation', 'name': 'fixture vegetation map', 'asof': '2026', 'licence': 'test fixture, not data'},
]

def _line(a, b, n):
    t = np.linspace(0, 1, n); return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

def _patch(c, n, r, seed):
    g = np.random.default_rng(seed); a = g.uniform(0, 2 * np.pi, n); d = r * np.sqrt(g.uniform(0, 1, n))
    return c[0] + d * np.sin(a) / 88000, c[1] + d * np.cos(a) / 111000

def TREES(geo, bounds):
    G = []   # (lon, lat, h, crown, name, common, basis, src, hsrc)
    def add(lon, lat, h, crown, name, common, basis, src, hsrc=0):
        n = len(lon); G.append((lon, lat, np.full(n, h, 'f8') if np.isscalar(h) else h, np.full(n, crown, 'f8'), [name] * n, [common] * n, [basis] * n, [src] * n, [hsrc] * n))
    # London planes down both sides of St Kilda Road (lon, lat)
    lo, la = _line((144.96935, -37.8205), (144.97395, -37.8335), 46); add(lo - .00012, la, 21, 15, 'Platanus × hispanica', 'London plane', 2, 0); add(lo + .00012, la, 20, 14, 'Platanus × hispanica', 'London plane', 2, 0)
    lo, la = _patch((144.9800, -37.8133), 18, 120, 1); add(lo, la, 24, 16, 'Eucalyptus camaldulensis', 'river red gum', 2, 0, 1)
    lo, la = _patch((144.9792, -37.8118), 3, 40, 2); add(lo, la, 19, 22, 'Ficus macrophylla', 'Moreton Bay fig', 2, 0)
    lo, la = _patch((144.9718, -37.8048), 12, 90, 3); add(lo, la, 12, 11, 'Jacaranda mimosifolia', 'jacaranda', 2, 0, 2)
    lo, la = _patch((144.9760, -37.8142), 8, 60, 4); add(lo, la, 22, float('nan'), 'Ulmus procera', 'English elm', 2, 0, 2)
    lo, la = _patch((144.9742, -37.8188), 5, 40, 5); add(lo, la, 9, float('nan'), '', '', 2, 0)
    lo, la = _patch((144.9868, -37.8168), 14, 70, 6); add(lo, la, 17, float('nan'), 'Eucalyptus melliodora', 'yellow box', 1, 1, 2)
    return {k: np.concatenate([np.asarray(g[i], object if i in (4, 5) else 'f8') for g in G]) for i, k in enumerate(('lon', 'lat', 'h', 'crown', 'name', 'common', 'basis', 'src', 'hsrc'))}
