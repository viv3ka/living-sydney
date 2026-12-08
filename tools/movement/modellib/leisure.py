"""The paths people walk for their own sake, and the points the walk reaches them at (the orchestrator's decision of 8
December 2026 on the second review of the model: choose the paths by the path, from OpenStreetMap's tags and names, not by
a cell).

A walking link is such a path (`paths`) when one of these holds. Crossings and a street's carriageway never are; the rules
read the bake's own OpenStreetMap layers (`.geo/<city>/osm/layers.pkl`) and the coastline from the city's extract
(`.geo/<city>/osm/city.osm.pbf`), in the bake's metres.

1. Park. A way of its own (the bake's kinds path, shared path, cycleway, track, steps and mall) whose middle lies in a park,
   garden, dog park, recreation ground or village green, a nature reserve, or on a beach: OpenStreetMap's leisure=park,
   garden, dog_park and nature_reserve, landuse=recreation_ground and village_green, natural=beach, sand and shingle (the
   bake's areas `park`, `reserve` and `beach`). Pitches, golf courses, playgrounds, grass and woods are not parks here. A
   street's footpath is the park's too where the whole of it lies in one, its middle and both ends (a drive through a
   park, as Centennial Park's), not where it runs along a park's edge (the review of 8 December 2026).
2. Shore. Any walking link of those kinds or a street's footpath, not on a bridge, whose middle lies within SHORE_M of the
   shore: the coastline (natural=coastline, which in both cities runs round the harbours, bays and river mouths), the edge
   of a river, lake, lagoon, bay or harbour mapped as water and of WATER_M2 or more (natural=water untyped or of those
   types, waterway=riverbank: not reservoirs, ponds, basins, pools or drains), or a beach.
3. Promenade. Any walking link of those kinds or a street's footpath, not on a bridge, within NAME_M of a way whose name
   calls it a promenade, an esplanade, a foreshore, a boardwalk, a beach, a coastal walk or a bay run (PROMENADE), and
   running along it (within 30 degrees). The named way must be a path by its kind as well as its name (OpenStreetMap's
   highway=pedestrian, footway, cycleway, path, steps or track: NAMED_KINDS): a street named so (Beach Road, an estate's
   Saltwater Promenade or Boardwalk Boulevard, Port Botany's Foreshore Road, Thames Promenade's ramp) is a street (the
   review of 8 December 2026).

The points (`points`): the paths' links gathered by 100 m cell, each cell's point at the middle of its paths weighted by
length, its weight the metres of path in it; a point joins the network at the paths' own nodes (each node given to its
nearest point), so a walk to it ends on the path, not on the street beside. The cell only gathers paths already chosen.
"""
import os, pickle, re, time

import numpy as np

from . import network as N

SHORE_M = 25.0        # metres: a path this near the shore is on the foreshore
NAME_M = 15.0         # metres: a link this near a promenade's way, and along it, is on it
WATER_M2 = 10000.0    # square metres: water smaller than a hectare is a pond, whose paths are a park's if any
WATER_TYPES = ('', 'river', 'lake', 'lagoon', 'bay', 'harbour', 'lagoon,_lake')
AREAS = ('park', 'reserve', 'beach')
OWN = ('path', 'shared', 'cycleway', 'track', 'steps', 'mall')      # ways of their own
BESIDE = ('footpath',)                                              # a street's footpath
PROMENADE = re.compile(r'\b(promenade|esplanade|foreshore|boardwalk|beach|coastal walk|bay run)\b', re.I)
NAMED_KINDS = ('pedestrian', 'footway', 'cycleway', 'path', 'steps', 'track')     # the kinds of way a promenade's name may name
RULE = 'leisure-2'
CELL = 100.0


def coastline(city, root=N.ROOT):
    """The coastline's ways (natural=coastline) from the city's extract, in the bake's metres, cached by the extract's size
    and time."""
    pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): raise SystemExit(f'no {pbf}: the shore rule needs the coastline from the city\'s extract')
    key = N.digest(os.path.getsize(pbf), int(os.path.getmtime(pbf)), 'coast1')
    cache = os.path.join(N.work_dir(city, root), f'coast-{key}.pkl')
    if os.path.exists(cache):
        with open(cache, 'rb') as f: return pickle.load(f)
    import osmium
    from .trips import Ends
    g = Ends(city, root).grid; t0 = time.time(); lines = []
    for o in osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.TagFilter(('natural', 'coastline'))):
        try: c = np.array([(n.lon, n.lat) for n in o.nodes], float)
        except osmium.InvalidLocationError: continue
        if len(c) < 2: continue
        x, y = g.fwd(c[:, 0], c[:, 1]); lines.append(np.column_stack([x, y]).astype(np.float64))
    with open(cache, 'wb') as f: pickle.dump(lines, f)
    N.log(f'{city}: {len(lines):,} coastline ways from {pbf} in {time.time() - t0:.0f} s')
    return lines


def paths(net, city, root=N.ROOT):
    """(mask over the network's links: the paths walked for their own sake, {rule: mask} each rule's own), cached by the
    network's version, the layers and the extract."""
    lp = os.path.join(root, '.geo', city, 'osm', 'layers.pkl'); pbf = os.path.join(root, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(lp): raise SystemExit(f'no {lp}: the paths walked for their own sake are chosen from the bake\'s layers')
    key = N.digest(net.version, os.path.getsize(lp), int(os.path.getmtime(lp)), os.path.getsize(pbf) if os.path.exists(pbf) else 0, RULE,
                   SHORE_M, NAME_M, WATER_M2, WATER_TYPES, AREAS, OWN, BESIDE, PROMENADE.pattern, NAMED_KINDS)
    cache = os.path.join(N.work_dir(city, root), f'leisure-{key}.npz')
    if os.path.exists(cache):
        z = np.load(cache); return z['any'], {k: z[k] for k in ('park', 'shore', 'promenade')}
    import shapely
    t0 = time.time()
    with open(lp, 'rb') as f: L = pickle.load(f)
    areas = [a[0] for a in L['area'] if a[1] in AREAS]
    edges = [shapely.linestrings(c) for c in coastline(city, root)]
    edges += [w[0].boundary for w in L['water'] if w[1] in WATER_TYPES and w[0].area >= WATER_M2]
    edges += [a[0] for a in L['area'] if a[1] == 'beach']
    ways = [r[0] for r in L['road'] if r[6] and PROMENADE.search(r[6]) and not r[4] and r[12] in NAMED_KINDS]
    del L
    park, shore, prom = choose(net, areas, edges, ways)
    any_ = park | shore | prom
    np.savez_compressed(cache, any=any_, park=park, shore=shore, promenade=prom)
    km = lambda m: float(net.length[m].sum()) / 1000
    N.log(f'{city}: paths walked for their own sake: {int(any_.sum()):,} links, {km(any_):,.0f} km (park {km(park):,.0f}, shore {km(shore):,.0f}, '
          f'promenade {km(prom):,.0f}) in {time.time() - t0:.0f} s')
    return any_, {'park': park, 'shore': shore, 'promenade': prom}


def choose(net, areas, edges, ways):
    """The three rules over the network's links: (park, shore, promenade) masks. areas: the parks', reserves' and beaches'
    polygons; edges: the shore's lines and the beaches; ways: the lines of the ways named a promenade and the like."""
    import shapely
    walk = net.walk; kind = net.kind; bridge = (net.flags & N.BRIDGE) > 0
    own = walk & np.isin(kind, [N.K[k] for k in OWN]); beside = walk & np.isin(kind, [N.K[k] for k in BESIDE])
    pts = shapely.points(net.mid[:, 0], net.mid[:, 1])
    park = np.zeros(len(kind), bool)
    if areas:
        tree = shapely.STRtree(areas); cand = np.nonzero(own)[0]
        qi, _ = tree.query(pts[cand], predicate='within'); park[cand[np.unique(qi)]] = True
        # a street's footpath whose middle and both ends lie in one park
        cand = np.nonzero(beside)[0]
        qi, ai = tree.query(pts[cand], predicate='within')
        if len(qi):
            ends = np.array([net.line(cand[q])[[0, -1]] for q in qi])
            inside = np.array([areas[a].contains(shapely.Point(*e[0])) and areas[a].contains(shapely.Point(*e[1])) for a, e in zip(ai, ends)], bool)
            park[cand[np.unique(qi[inside])]] = True
    shore = np.zeros(len(kind), bool); cand = np.nonzero((own | beside) & ~bridge)[0]
    if edges:
        tree = shapely.STRtree(edges); qi, _ = tree.query(pts[cand], predicate='dwithin', distance=SHORE_M); shore[cand[np.unique(qi)]] = True
    prom = np.zeros(len(kind), bool)
    if ways:
        tree = shapely.STRtree(ways); qi, wi = tree.query(pts[cand], predicate='dwithin', distance=NAME_M)
        for q, w in zip(qi, wi):
            i = cand[q]
            if prom[i]: continue
            ln = net.line(i); u = ln[-1] - ln[0]; u = u / (np.hypot(*u) or 1.0)
            g = ways[w]; s = g.project(shapely.Point(*net.mid[i]))
            a = np.array(g.interpolate(max(s - 5, 0)).coords[0]); b = np.array(g.interpolate(min(s + 5, g.length)).coords[0])
            v = b - a; v = v / (np.hypot(*v) or 1.0)
            if abs(float(u @ v)) >= np.cos(np.radians(30)): prom[i] = True
    return park, shore, prom


def points(net, P):
    """The points the walk reaches the paths at: (xy (n, 2), metres of path (n,), the paths' nodes)."""
    i = np.nonzero(P)[0]
    if not len(i): return np.zeros((0, 2)), np.zeros(0), np.zeros(0, np.int64)
    m = net.mid[i]; w = net.length[i].astype(np.float64)
    key = np.floor(m[:, 0] / CELL).astype(np.int64) * 1_000_003 + np.floor(m[:, 1] / CELL).astype(np.int64)
    u, inv = np.unique(key, return_inverse=True)
    tot = np.bincount(inv, weights=w)
    xy = np.column_stack([np.bincount(inv, weights=w * m[:, 0]), np.bincount(inv, weights=w * m[:, 1])]) / np.maximum(tot, 1e-9)[:, None]
    nodes = np.unique(np.concatenate([net.a[i], net.b[i]])).astype(np.int64)
    return xy, tot, nodes
