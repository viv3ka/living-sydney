"""Where people come out (the orchestrator's round on joins, 9 December 2026). A cell's trip ends joined the walking network
at the nodes nearest the cell's middle, whatever they were: Westfield Parramatta's cell (10,106 jobs) joined a piece of five
nodes no walk can leave and the end of Aird Street, a lane behind the centre, which 36,178 walked a weekday; Melbourne
Airport's terminal cell joined only the forecourt's footpaths, a piece cut off from the rest. Now:

- a trip end joins the walking network's main piece (assign.Graph.main: the largest set of nodes each of which a walk can
  reach from every other) where it lies within reach, and joins a place of its own (assign.Graph.places: a piece of 25 km
  of links or more, the Bellarine, or one holding a wharf beyond the near reach of the main piece, Cockatoo and Scotland
  Islands) only where its own nearest node lies on that place, as before the rule; a fragment, every other piece off the
  main one, only where the main piece lies beyond both reaches;
- a cell whose middle lies in a large building (a footprint of BUILDING_M2 or more, from the city's extract) joins at the
  building's doors: each entrance mapped on its outline (entrance=*, but not an emergency exit, a service door, a garage, a
  car park's, an entrance=no or one that is also amenity=parking_entrance), at the node of the main piece nearest it within
  DOOR_REACH_M, at a cost of the walk from the cell's middle to the door and on to the node, in straight lines;
- where a large building has no such door, or its nearest such door lies beyond the near reach of the cell's middle (its
  doors plainly incomplete for it: round eleven, The Glen's cells joined one door 380 m off), the nodes that stand in for
  its doors are the nearest of the main piece that are not on a service way's edges alone (a lane, a drive or an alley
  behind it: assign.Graph.lane_only), else the nearest of the main piece;
- every other point joins the main piece's nearest nodes, as before;
- where the main piece (or a point's own place) lies beyond reach and within the far reach (600 m), a point joins its
  nearest node there before a fragment (the orchestrator's word, 9 December 2026: 0.35% of Sydney's trip ends' weight and
  0.49% of Melbourne's joined only a piece the main one lay 150 m or more from; then the places, for Cockatoo Island, whose
  28 cells the step sent 300 m and more across the harbour; then a place for its own points alone, for Garden Island,
  whose cells on a fragment the step sent to Fort Denison, 469 m across the water); but never across water: a far step
  whose straight line lies half or more over the map's water (water.py) is not taken, and the point keeps the piece it
  stood on (round eleven: Goat Island's cells had been sent 253 to 439 m across the harbour);
- a stop joins its marked nodes (assign.Graph.attach_marked) on the main piece, or on the place its own nearest node lies
  on, where any lie within reach, else that pool as a cell joins it, within 60 m, else its nearest node within 600 m, else
  its marked nodes as before: with the main piece alone, Showgrounds Station and 95 stops whose marked nodes lie off it
  lost their walks.

Riding joins as before: a rider leaves a bicycle at a rack, not a door.
"""
import os, pickle, time

import numpy as np

from . import network as N, assign as A

BUILDING_M2 = 2500.0     # a large building: its footprint a quarter of a 100 m cell or more, where a cell's middle may lie
DOOR_ON_M = 1.5          # an entrance is a building's door where it lies this near the building's outline
DOOR_REACH_M = 30.0      # a door joins the main piece at its nearest node within this
NOT_DOORS = ('emergency', 'service', 'garage', 'parking', 'no')    # entrance=* values that are not where people come out
NOT_AMENITIES = ('parking_entrance',)                               # nor an entrance that is also one of these amenities
RULE = 'doors-7'
READ = 'doors-3'         # what reading the extract rests on (read's cache)


def describe():
    return (f'{RULE}: the main piece, or a place of its own (a piece of {A.PLACE_M / 1000:.0f} km or more, or one with a wharf beyond '
            f'{A.PLACE_NEAR_M:.0f} m of the main piece) where the nearest node lies on it, within reach, else the nearest node within 600 m, '
            f'of the main piece or that place, else of any piece, by a line less than half over the map\'s water, else none; in a building of {BUILDING_M2:.0f} m2 or more, at '
            f'its doors (within {DOOR_ON_M} m of its outline, not {", ".join(NOT_DOORS)}, nor amenity={", ".join(NOT_AMENITIES)}) joined within '
            f'{DOOR_REACH_M:.0f} m where the nearest lies within reach (150 m) of the cell, else at the nearest nodes off its lanes; the stops at their marked nodes on the main piece or their place where any lie '
            f'within reach, else as a cell joins within 60 m')


class Doors:
    """The large buildings and their doors, in the bake's metres: buildings [polygon], xy (n, 2) of the doors, on (n,) the
    building each door is on."""

    def __init__(self, buildings, xy, on):
        import shapely
        self.buildings = list(buildings); self.xy = np.asarray(xy, float).reshape(-1, 2); self.on = np.asarray(on, np.int64)
        self.tree = shapely.STRtree(self.buildings) if self.buildings else None

    @classmethod
    def of(cls, polygons, entrance_xy, entrance_values, amenities=None):
        """From every building's footprint and every entrance: the large buildings, and each entrance that is one of their
        doors (on the outline of one, within DOOR_ON_M, its value not among NOT_DOORS, its amenity, where `amenities` gives
        them, not among NOT_AMENITIES)."""
        import shapely
        polys = [p for p in polygons if p.area >= BUILDING_M2]
        exy = np.asarray(entrance_xy, float).reshape(-1, 2); val = np.array(list(entrance_values), object)
        ok = ~np.isin(val, NOT_DOORS) if len(val) else np.zeros(0, bool)
        if amenities is not None and len(val): ok &= ~np.isin(np.array(list(amenities), object), NOT_AMENITIES)
        xy, of = np.zeros((0, 2)), np.zeros(0, np.int64)
        if polys and ok.any():
            pts = shapely.points(exy[ok]); tree = shapely.STRtree(shapely.boundary(np.array(polys, object)))
            pi, bi = tree.query(pts, predicate='dwithin', distance=DOOR_ON_M)
            d = shapely.distance(pts[pi], shapely.boundary(np.array(polys, object))[bi])
            first = np.ones(len(pi), bool)
            if len(pi):           # an entrance on two outlines is the door of the one it lies nearest
                o = np.lexsort((d, pi)); pi, bi = pi[o], bi[o]; first[1:] = pi[1:] != pi[:-1]
            xy, of = exy[ok][pi[first]], bi[first]
        return cls(polys, xy, of)

    def key(self):
        import shapely
        return N.digest(RULE, BUILDING_M2, DOOR_ON_M, DOOR_REACH_M, NOT_DOORS, NOT_AMENITIES, np.round(self.xy, 2), self.on,
                        np.round(shapely.bounds(np.array(self.buildings, object)), 1) if self.buildings else 0)


def read_extract(src, fwd):
    """The doors of an extract (`src`, any file osmium reads), its points carried into metres by fwd(lon, lat)."""
    import osmium, shapely
    polys = []
    fp = (osmium.FileProcessor(src).with_areas(osmium.filter.KeyFilter('building'))
          .with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)).with_filter(osmium.filter.KeyFilter('building')))
    ring = lambda r: np.column_stack(fwd(*np.array([(n.lon, n.lat) for n in r], float).T))
    for a in fp:
        if a.tags.get('building') == 'no': continue
        try:
            ps = [shapely.Polygon(ring(o), [ring(i) for i in a.inner_rings(o)]) for o in a.outer_rings()]
        except osmium.InvalidLocationError:
            continue
        if not ps: continue
        p = shapely.MultiPolygon(ps) if len(ps) > 1 else ps[0]
        if p.area < BUILDING_M2 * 0.9: continue          # (made valid below, which may grow a bow-tie a little)
        p = shapely.make_valid(p)
        if not p.is_empty: polys.append(p)
    exy, val, am = [], [], []
    for n in osmium.FileProcessor(src, osmium.osm.NODE).with_filter(osmium.filter.KeyFilter('entrance')):
        x, y = fwd(n.location.lon, n.location.lat); exy.append((float(x), float(y))); val.append(n.tags.get('entrance')); am.append(n.tags.get('amenity'))
    return Doors.of(polys, np.array(exy).reshape(-1, 2), val, am)


def read(city, root=N.ROOT):
    """The city's large buildings and their doors, from its extract (`.geo/<city>/osm/city.osm.pbf`), cached by the extract
    and the rule."""
    pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): raise SystemExit(f'no {pbf}: the doors are read from the city\'s extract')
    key = N.digest(os.path.getsize(pbf), int(os.path.getmtime(pbf)), READ, BUILDING_M2, DOOR_ON_M, NOT_DOORS, NOT_AMENITIES)
    cache = os.path.join(N.work_dir(city, root), f'doors-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: b, xy, on = pickle.load(f)
        return Doors(b, xy, on)
    from .trips import Ends
    t0 = time.time(); D = read_extract(pbf, Ends(city, root).grid.fwd)
    with open(cache, 'wb') as f: pickle.dump((D.buildings, D.xy, D.on), f)
    N.log(f'{city}: {len(D.buildings):,} buildings of {BUILDING_M2:.0f} m2 or more, {len(D.xy):,} doors on them, from {pbf} in {time.time() - t0:.0f} s')
    return D


def join(G, xy, D, k=6, reach=150.0, far=600.0):
    """The nodes each point joins the walking graph G at, and their costs in metres (the module's rule): (nodes (n, k), -1
    where none; costs (n, k), inf where none)."""
    import shapely
    xy = np.asarray(xy, float).reshape(-1, 2)
    nodes, cost = G.attach(xy, k=k, reach=reach, far=far, among='reached')
    if D.tree is None or not len(xy): return nodes, cost
    pi, bi = D.tree.query(shapely.points(xy), predicate='within')
    if not len(pi): return nodes, cost
    o = np.argsort(pi, kind='stable'); pi, bi = pi[o], bi[o]; keep = np.ones(len(pi), bool); keep[1:] = pi[1:] != pi[:-1]
    pi, bi = pi[keep], bi[keep]                               # a point in two buildings (one within another): the first
    dn, dd = G.nearest(D.xy, 1, DOOR_REACH_M, 'reached') if len(D.xy) else (np.zeros((0, 1), np.int64), np.zeros((0, 1)))
    door_ok = dn[:, 0] >= 0
    by = {}
    for j in np.nonzero(door_ok)[0]: by.setdefault(int(D.on[j]), []).append(j)
    front = []
    for p, b in zip(pi.tolist(), bi.tolist()):
        js = by.get(b)
        if not js: front.append(p); continue
        js = np.array(js); walk = np.hypot(*(D.xy[js] - xy[p]).T)
        if walk.min() > reach: front.append(p); continue          # its doors plainly incomplete for it (round eleven)
        c = walk + dd[js, 0]; n = dn[js, 0]
        o = np.lexsort((G.node_keys()[n], c)); n, c = n[o], c[o]
        first = np.ones(len(n), bool); seen = set()
        for q in range(len(n)):
            first[q] = int(n[q]) not in seen; seen.add(int(n[q]))
        n, c = n[first][:k], c[first][:k]
        nodes[p] = -1; cost[p] = np.inf; nodes[p, :len(n)] = n; cost[p, :len(n)] = c
    if front:
        front = np.array(front); fn, fc = G.nearest(xy[front], k, reach, 'front')
        has = fn[:, 0] >= 0
        nodes[front[has]] = fn[has]; cost[front[has]] = fc[has]
    return nodes, cost
