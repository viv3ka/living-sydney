"""The map's water, which a trip end's far step may not cross (the orchestrator's round eleven, 9 December 2026).

The far step (assign.Graph.attach) joins a point to the main piece, or to its place, within 600 m where neither lies within
the near reach. It had sent Goat Island's 14 cells (weight 280) 253 to 439 m across the harbour to Balmain East and Blues
Point, 98% of the line over water, and Garden Island's northern tip (weight 143) 514 to 531 m to Mrs Macquaries Point. So
a far step whose straight line lies WATER_SHARE or more over the map's water is not taken, and the point keeps the piece it
stood on.

The map's water is the bake's (tools/bake/bake.py): the sea, Overture's water of subtype ocean, which runs inside the
coastline round the harbours, bays and river mouths, and OpenStreetMap's water (the bake's layer) of more than INLAND_M2,
a wastewater basin aside; less the piers the bake draws over it (more than PIER_M2, not floating), along which people walk:
Station Pier's cells lie 385 m along it from the shore, the whole line over the sea. All are read from the bake's own
inputs, `.geo/<city>/overture/water.parquet` and `.geo/<city>/osm/layers.pkl`, cached by their sizes and times.
"""
import os, pickle, time

import numpy as np

from . import network as N

WATER_SHARE = 0.5          # a far step whose line lies this share or more over water is not taken
INLAND_M2 = 250.0          # the bake draws OpenStreetMap's water larger than this
NOT_WATER = ('wastewater',)  # nor this kind of it
OCEAN = 'ocean'            # Overture's subtype for the sea
PIER_M2 = 30.0             # the bake draws a pier, a breakwater or a quay larger than this, not floating, over the water
READ = 'water-2'


def inland(rows):
    """The polygons of the bake's water layer (records (geometry, kind, ...)) the bake draws: larger than INLAND_M2, of a
    kind not among NOT_WATER."""
    return [r[0] for r in rows if r[0].area > INLAND_M2 and r[1] not in NOT_WATER]


def drawn_piers(rows):
    """The polygons of the bake's pier layer (records (geometry, kind, floating)) the bake draws over the water: larger than
    PIER_M2, not floating."""
    return [r[0] for r in rows if r[2] != 'yes' and r[0].area > PIER_M2]


class Water:
    """Water polygons in the bake's metres, the piers over them, and the share of a straight line that lies over the water
    and off the piers."""

    def __init__(self, polygons, piers=()):
        import shapely
        valid = lambda ps: np.array([shapely.make_valid(p) for p in ps if p is not None and not p.is_empty], object)
        self.polygons, self.piers = valid(polygons), valid(piers)
        self.tree = shapely.STRtree(self.polygons) if len(self.polygons) else None
        self.pier_tree = shapely.STRtree(self.piers) if len(self.piers) else None

    def share(self, a, b):
        """The share of each straight line from a[i] to b[i] (each (n, 2), metres) that lies over the water and off the
        piers, each stretch once where two polygons overlap; 0 for a line of no length."""
        import shapely
        a = np.asarray(a, float).reshape(-1, 2); b = np.asarray(b, float).reshape(-1, 2); out = np.zeros(len(a))
        if self.tree is None or not len(a): return out
        lines = shapely.linestrings(np.stack([a, b], 1)); L = shapely.length(lines)
        li, wi = self.tree.query(lines, predicate='intersects')
        pl, pi = self.pier_tree.query(lines, predicate='intersects') if self.pier_tree is not None else (np.zeros(0, int), np.zeros(0, int))
        for q in np.unique(li):
            if L[q] <= 0: continue
            wet = shapely.union_all(shapely.intersection(lines[q], self.polygons[wi[li == q]]))
            if (pl == q).any(): wet = shapely.difference(wet, shapely.union_all(self.piers[pi[pl == q]]))
            out[q] = min(1.0, float(shapely.length(wet)) / float(L[q]))
        return out

    def wet(self, a, b):
        """Whether each straight line from a[i] to b[i] lies WATER_SHARE or more over the water."""
        return self.share(a, b) >= WATER_SHARE - 1e-12

    def key(self):
        import shapely
        return N.digest(READ, WATER_SHARE, INLAND_M2, NOT_WATER, OCEAN, PIER_M2, len(self.polygons), len(self.piers),
                        *((np.round(shapely.bounds(g), 1), np.round(shapely.area(g), 0)) if len(g) else (0, 0) for g in (self.polygons, self.piers)))


def read(city, root=N.ROOT):
    """The city's water as the map draws it (the module's rule), cached by its inputs."""
    import shapely
    lp = os.path.join(root, '.geo', city, 'osm', 'layers.pkl'); op = os.path.join(root, '.geo', city, 'overture', 'water.parquet')
    for p in (lp, op):
        if not os.path.exists(p): raise SystemExit(f'no {p}: the far step\'s water is the map\'s, read from the bake\'s inputs')
    key = N.digest(*(v for p in (lp, op) for v in (os.path.getsize(p), int(os.path.getmtime(p)))), READ, INLAND_M2, NOT_WATER, OCEAN, PIER_M2)
    cache = os.path.join(N.work_dir(city, root), f'water-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: w, p_ = pickle.load(f)
        return Water(shapely.from_wkb(w), shapely.from_wkb(p_))
    import duckdb
    from .trips import Ends
    t0 = time.time(); fwd = Ends(city, root).grid.fwd
    with open(lp, 'rb') as f: L = pickle.load(f)
    inl, piers = inland(L['water']), drawn_piers(L['pier']); del L
    rows = duckdb.connect().execute(f"select wkb from '{op}' where subtype = ?", [OCEAN]).fetchall()
    sea = [shapely.transform(shapely.from_wkb(bytes(r[0])), lambda c: np.column_stack(fwd(c[:, 0], c[:, 1]))) for r in rows]
    W = Water(inl + sea, piers)
    with open(cache, 'wb') as f: pickle.dump((shapely.to_wkb(W.polygons), shapely.to_wkb(W.piers)), f)
    N.log(f'{city}: the map\'s water, {len(inl):,} inland polygons and {len(sea):,} of the sea, less {len(piers):,} piers, in {time.time() - t0:.0f} s')
    return W
