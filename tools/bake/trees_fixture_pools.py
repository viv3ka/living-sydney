"""A fixture of the tree hook's pools of estimated species (TREE_SOURCES kind "map" and TREE_POOLS; the tree contract's "Two more
hooks" in docs/NATURAL_WORLD_PLAN.md), in the shape a reader of a vegetation map returns, to prove the bake before the State
Vegetation Type Map is read. Not data: the communities, their species' weights and where they stand are invented; only the
species' names are real.

  CITY=sydney BAKE_BOX=... BAKE_TREES=trees_fixture_pools  .geo/venv/bin/python tools/bake/bake.py ...

It gives no trees of its own (no TREES): every tree it names is one the bake placed. Over whatever bounds the bake asks for,
it lays the two invented communities in blocks of about a kilometre, one block in three for each, and leaves the third
block without a pool, where the bake's own stay as they were.
"""
import math
import numpy as np

# one source a community: the map in `name`, the community in `community`, kind "map"
TREE_SOURCES = [
    {'id': 'fixture-vegetation-map', 'name': 'fixture vegetation map', 'asof': '2026', 'licence': 'test fixture, not data',
     'kind': 'map', 'community': 'Fixture Sandstone Gully Forest'},
    {'id': 'fixture-vegetation-map', 'name': 'fixture vegetation map', 'asof': '2026', 'licence': 'test fixture, not data',
     'kind': 'map', 'community': 'Fixture Coastal Woodland'},
]
CELL = 0.001   # degrees each way
BLOCK = 10     # cells a block

def TREE_POOLS(geo, bounds):
    """The contract's shape: the grid's numbers name pools (0 none), pools[n] is pool n, pools[0] None; each pool's src
    indexes TREE_SOURCES and its taxa are (accepted name, common name, weight), the weights relative within the pool, with a
    fourth word where an entry names its stratum (the second pool's: a canopy tree, a small tree, and one with none)."""
    # the grid's own bounds: the ones asked for, widened to whole cells of a grid fixed on the earth, so that a box and the
    # whole city agree on every cell (the bounds a reader returns need not be the ones it was given)
    s, w, n, e = math.floor(bounds[0] / CELL), math.floor(bounds[1] / CELL), math.ceil(bounds[2] / CELL), math.ceil(bounds[3] / CELL)
    lat, lon = np.meshgrid(np.arange(n - 1, s - 1, -1), np.arange(w, e), indexing='ij')   # each cell's index; rows from the north
    grid = ((lat // BLOCK + lon // BLOCK) % 3).astype('u2')   # 0 none, 1 and 2 the pools
    pools = [None,
             {'src': 0, 'taxa': [('Eucalyptus piperita', 'Sydney peppermint', 5), ('Angophora costata', 'smooth-barked apple', 4),
                                 ('Corymbia gummifera', 'red bloodwood', 2), ('Eucalyptus punctata', 'grey gum', 1)]},
             {'src': 1, 'taxa': [('Eucalyptus haemastoma', 'scribbly gum', 3, 'canopy'), ('Banksia serrata', 'old man banksia', 2, 'small'),
                                 ('Angophora costata', 'smooth-barked apple', 1)]}]
    return {'south': s * CELL, 'west': w * CELL, 'north': n * CELL, 'east': e * CELL, 'grid': grid, 'pools': pools}
