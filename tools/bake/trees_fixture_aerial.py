"""A fixture of the tree hook with a survey from the air (TREE_SOURCES kind "aerial", TREES and TREE_COVER; the tree contract's
"Two more hooks" in docs/NATURAL_WORLD_PLAN.md): invented trees in central Melbourne, in the shapes a city's reader returns,
to prove the bake before Vicmap's trees are read. Not data: no tree here was surveyed, from the ground or the air.

  CITY=melbourne BAKE_BOX=-37.86,144.88,-37.79,144.99 BAKE_TREES=trees_fixture_aerial  .geo/venv/bin/python tools/bake/bake.py ...

A council's planes stand down St Kilda Road, as in trees_fixture.py. The survey from the air found a crown 1.5 m from each
plane, which the plane replaces, and one 5 m beyond each of the first ten, which stays. An avenue of the council's elms
whose crowns the survey found 4.5 m off their trunks, each replaced by its elm, since the trunk stands under the crown and
the heights agree; a street of the council's young brush boxes, each with a tall garden tree's crown 5 m off, which stays,
since a crown of 12 m is not a 3 m sapling's. A block of crowns over the houses,
gardens and streets of South Melbourne, those over a roof or a road to be dropped by the bake's mask; and a few over Albert
Park's lawns. It reaches over a rectangle from Southbank to St Kilda Road and South Melbourne (TREE_COVER), where the bake
then places none of its own; beyond it the bake's own stay.
"""
import math
import numpy as np

TREE_SOURCES = [
    {'id': 'fixture-inventory', 'name': 'Fixture Council', 'asof': '2026', 'licence': 'test fixture, not data'},
    # a survey from the air: its asof is when it was flown, which the panel reads as "Mapped from the air in 2018"
    {'id': 'fixture-aerial', 'name': 'fixture aerial survey', 'asof': '2018', 'licence': 'test fixture, not data', 'kind': 'aerial'},
]
# where the fixture's survey reaches, (south, west, north, east)
REACHES = (-37.845, 144.945, -37.815, 144.980)
CELL = 0.001   # degrees each way, about 110 m north to south and 88 m east to west here

def _line(a, b, n):
    t = np.linspace(0, 1, n); return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

def TREES(geo, bounds):
    """Every tree as the contract has it: lon, lat, h, crown (m across), name, common, basis, src, hsrc; the survey's own
    with no name, basis 2 and hsrc 0, since it measured each one's height itself."""
    g = np.random.default_rng(11); G = []
    def add(lon, lat, h, crown, name, common, src):
        n = len(lon); G.append((lon, lat, h * np.ones(n), crown * np.ones(n), [name] * n, [common] * n, [2] * n, [src] * n, [0] * n))
    # the council's planes down St Kilda Road's west side
    lo, la = _line((144.96935, -37.8205), (144.97395, -37.8335), 46); lo = lo - .00012
    add(lo, la, 21, 15, 'Platanus × hispanica', 'London plane', 0)
    # the survey's crown of each plane, found 1.5 m east of its trunk: replaced by the plane; and ten found 5 m west: kept
    add(lo + 1.5 / 88000, la, 19.5, 14, '', '', 1); add(lo[:10] - 5 / 88000, la[:10], 11, 6, '', '', 1)
    # the council's elms down an avenue; the survey's crown of each found 4.5 m north of its trunk: replaced by the elm
    lo, la = _line((144.9480, -37.8250), (144.9520, -37.8250), 20)
    add(lo, la, 18, 16, 'Ulmus procera', 'English elm', 0); add(lo, la + 4.5 / 111000, 17, 14, '', '', 1)
    # the council's young brush boxes down a street, a tall garden tree's crown 5 m south of each: kept
    lo, la = _line((144.9480, -37.8300), (144.9520, -37.8300), 15)
    add(lo, la, 3, 2, 'Lophostemon confertus', 'brush box', 0); add(lo, la - 5 / 111000, 12, 14, '', '', 1)
    # a block of crowns over South Melbourne's houses, gardens and streets, every 9 m or so
    lo, la = np.meshgrid(np.arange(144.9560, 144.9590, 0.0001), np.arange(-37.8380, -37.8355, 0.00008)); n = lo.size
    G.append((lo.ravel() + g.normal(0, 2e-5, n), la.ravel() + g.normal(0, 2e-5, n), np.round(g.uniform(4, 14, n), 1), np.round(g.uniform(3, 9, n), 1), [''] * n, [''] * n, [2] * n, [1] * n, [0] * n))
    # a few over Albert Park's lawns
    a = g.uniform(0, 2 * math.pi, 25); d = 60 * np.sqrt(g.uniform(0, 1, 25))
    add(144.9640 + d * np.sin(a) / 88000, -37.8420 + d * np.cos(a) / 111000, 13, 10, '', '', 1)
    return {k: np.concatenate([np.asarray(x[i], object if i in (4, 5) else 'f8') for x in G]) for i, k in enumerate(('lon', 'lat', 'h', 'crown', 'name', 'common', 'basis', 'src', 'hsrc'))}

def TREE_COVER(geo, bounds):
    """Where the survey reaches, over the bounds the bake asks for: rows from north to south, columns from west to east, 1
    where the survey looked (whether or not it found a tree there) and 0 where it did not."""
    S, W, N, E = bounds; rows, cols = math.ceil((N - S) / CELL), math.ceil((E - W) / CELL)
    lat = N - (np.arange(rows) + .5) * (N - S) / rows; lon = W + (np.arange(cols) + .5) * (E - W) / cols
    s, w, n, e = REACHES
    grid = (((lat >= s) & (lat < n))[:, None] & ((lon >= w) & (lon < e))[None, :]).astype('u1')
    return {'south': S, 'west': W, 'north': N, 'east': E, 'grid': grid}
