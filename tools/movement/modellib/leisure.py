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
   street's footpath is the park's too where it is a drive's through parkland (Centennial Park's, Albert Park's, Art
   Gallery Road between the Domain's precincts): the whole of the footpath lies in one parkland, its middle and both ends,
   the street's carriageway lies in it too (the point of the nearest carriageway within DRIVE_M of the footpath's middle:
   a road of the bake's classes motorway to service, not in a tunnel), and the parkland is DRIVE_PARK_M2 or more. A
   parkland is the parks with the gaps between them closed up to twice CLOSE_M wide (a road between two parks, as Art
   Gallery Road between the Domain's Crescent and Yurong precincts, mapped apart). A street along a park's edge or through
   a small park is a street (the review of e749ea1, 8 December 2026: Smith Street's footpath at a pocket park, Lincoln
   Lane's at Milsons Point, Victoria Avenue's at Chatswood, Elizabeth Street's beside Redfern Park).
2. Shore. A walking link of those kinds or a street's footpath, not on a bridge, whose middle lies within SHORE_M of the
   shore. A way of its own other than a mall (a path, shared path, cycleway, track or steps) farther out, up to
   SHORE_PATH_M, as a foreshore trail beside the beach road (the Bay Trail beside Beach Road, 50 to 100 m from the water:
   the review of e749ea1), but only where nothing built stands between it and the water: the straight line from the
   link's middle to the nearest point of the shore crosses no building (building=*, from the city's extract), no
   carriageway (as above) and no railway (the bake's rail layer, not in a tunnel), as the Quay's forecourt has the
   station and its viaduct between it and Sydney Cove and the Bay Trail has the beach (the orchestrator's decision on the
   round at aee8348, 8 December 2026). A crossing is never a trail. The way may bring a stretch in, never put one out
   (the orchestrator's decision on the review of 5bce7be, 8 December 2026): a link that passes by itself is the
   foreshore's whatever its way; a trail within SHORE_PATH_M that fails only the clear line is the foreshore's where at
   least WAY_SHARE of its way's length passes (the clear line alone cut the Bay Trail at Brighton behind a beach car
   park); a link beyond SHORE_PATH_M never is (deciding a way whole put out 981 m of the Hobsons Bay Coastal Trail and
   brought in Skeleton Creek Trail a kilometre from the water). Its way is the OpenStreetMap way of the bake's road
   layer, a path by its class, that the link's middle lies on, within WAY_M (`ways_of`); a link on no such way, and a
   street's footpath, are decided by themselves. The
   shore: the coastline (natural=coastline, which in both cities runs round the harbours, bays and river mouths), the
   edge of a river, lake, lagoon, bay or harbour mapped as water and of WATER_M2 or more (natural=water untyped or of
   those types, waterway=riverbank: not reservoirs, ponds, basins, pools or drains), or a beach (natural=beach, sand or
   shingle) that touches that water, within SAND_TOUCH_M, and is not in a golf course: a bunker is no beach (the review
   of e749ea1: most of both cities' sand is a golf course's), and a sandpit is no beach (the review of aee8348: Young
   Street's count stood apart by 83 m2 of sand 262 m from the water, Elizabeth Street's footway at the Queen Victoria
   Market was a foreshore path by 42 m2 of sand 1.5 km from it). A path across sand anywhere is still on a beach for
   the park rule.
3. Promenade. Any walking link of those kinds or a street's footpath, not on a bridge, within NAME_M of a way whose name
   calls it a promenade, an esplanade, a foreshore, a boardwalk, a beach, a coastal walk or a bay run (PROMENADE), and
   running along it (within 30 degrees). The named way must be a path by its kind as well as its name (OpenStreetMap's
   highway=pedestrian, footway, cycleway, path, steps or track: NAMED_KINDS): a street named so (Beach Road, an estate's
   Saltwater Promenade or Boardwalk Boulevard, Port Botany's Foreshore Road, Thames Promenade's ramp) is a street (the
   review of 8 December 2026).

Those three choose the paths by the path. A link they choose leaves the paths walked for its own sake only where the
walking on its way to or from a stop or a place visitors go (ON_THE_WAY: the walks to rail, which holds the wharves,
tram and bus, and the visitors') is ON_THE_WAY_AT or more of the walking laid on it, every component at scale one, and
ON_THE_WAY_FLOOR people a weekday or more: the Opera House's forecourt, Manly wharf's forecourt and the ramp to Milsons
Point station are walked on the way somewhere (the review of aee8348, 8 December 2026), and a quiet track with a few
visitors' walks to the path itself keeps its place (the floor: the review of 5bce7be). That test reads laid loads (`walked`, model.paths_walked), so the walks for recreation are
laid along the rules' paths, and the links walked for their own sake are the rules' less those on the way: they name
the paths' source, and they decide which counts are apart.

The points (`points`): the paths' links gathered by 100 m cell, each cell's point at the middle of its paths weighted by
length, its weight the metres of path in it; a point joins the network at the paths' own nodes (each node given to its
nearest point), so a walk to it ends on the path, not on the street beside. The cell only gathers paths already chosen.
"""
import os, pickle, re, time

import numpy as np

from . import network as N

SHORE_M = 25.0        # metres: a street's footpath or a mall this near the shore is on the foreshore
SHORE_PATH_M = 100.0  # metres: a way of its own this near the shore is on the foreshore (the Bay Trail: 81% within 100 m, median 78)
SAND_TOUCH_M = 1.0    # metres: sand this near the water touches it (most beaches share the coastline's line; Melbourne's sand lies at 0 m or past 10 m)
WAY_M = 1.0           # metres: a link's middle this near an OpenStreetMap way lies on it
WAY_SHARE = 0.5       # a trail the clear line keeps off is the foreshore's where at least this share of its way's length passes
ON_THE_WAY = ('walk.rail', 'walk.tram', 'walk.bus', 'walk.visitors')     # the walks to and from a stop or a place visitors go
ON_THE_WAY_AT = 0.5   # a link is on the way somewhere where this share of its walking, or more, is on its way to one
ON_THE_WAY_FLOOR = 100  # people a weekday at scale one: and as many on their way, or more
DRIVE_M = 25.0        # metres: a footpath's carriageway is the nearest within this of its middle
DRIVE_PARK_M2 = 1e5   # square metres: a parkland of ten hectares or more has drives (the Domain 67 ha; Redfern Park 4.6, Bradfield Park 5.0)
CLOSE_M = 10.0        # metres: parks this near each other, a gap up to twice this between them, are one parkland
CARRIAGEWAY = 6       # the bake's road classes up to this are carriageways (motorway 0 to service 6; pedestrian 7, paths 8, track 9)
NAME_M = 15.0         # metres: a link this near a promenade's way, and along it, is on it
WATER_M2 = 10000.0    # square metres: water smaller than a hectare is a pond, whose paths are a park's if any
WATER_TYPES = ('', 'river', 'lake', 'lagoon', 'bay', 'harbour', 'lagoon,_lake')
AREAS = ('park', 'reserve', 'beach')
OWN = ('path', 'shared', 'cycleway', 'track', 'steps', 'mall')      # ways of their own
BESIDE = ('footpath',)                                              # a street's footpath
ROADWAY = ('street', 'lane')                                        # a riding link on the carriageway (ride_drives)
PROMENADE = re.compile(r'\b(promenade|esplanade|foreshore|boardwalk|beach|coastal walk|bay run)\b', re.I)
NAMED_KINDS = ('pedestrian', 'footway', 'cycleway', 'path', 'steps', 'track')     # the kinds of way a promenade's name may name
RULE = 'leisure-8'        # 8: a way of no length brings nothing in (the review of b24c1c4)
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
                   SHORE_M, SHORE_PATH_M, SAND_TOUCH_M, WAY_M, WAY_SHARE, DRIVE_M, DRIVE_PARK_M2, CLOSE_M, CARRIAGEWAY, NAME_M, WATER_M2, WATER_TYPES, AREAS, OWN, BESIDE, PROMENADE.pattern, NAMED_KINDS)
    cache = os.path.join(N.work_dir(city, root), f'leisure-{key}.npz')
    if os.path.exists(cache):
        z = np.load(cache); return z['any'], {k: z[k] for k in ('park', 'shore', 'promenade')}
    import shapely
    t0 = time.time()
    with open(lp, 'rb') as f: L = pickle.load(f)
    coast = [shapely.linestrings(c) for c in coastline(city, root)]
    park, shore, prom, info = rules(net, L, coast, lambda edges: shore_buildings(net, city, edges, root))
    del L
    any_ = park | shore | prom
    np.savez_compressed(cache, any=any_, park=park, shore=shore, promenade=prom)
    km = lambda m: float(net.length[m].sum()) / 1000
    tr = trails(net)
    N.log(f'{city}: paths walked for their own sake: {int(any_.sum()):,} links, {km(any_):,.0f} km (park {km(park):,.0f}, shore {km(shore):,.0f}, '
          f'promenade {km(prom):,.0f}) in {time.time() - t0:.0f} s; the trails matched to a way {km(tr & (info["wayOf"] >= 0)):,.0f} km of {km(tr):,.0f}, '
          f'the sands touching the water {info["sandsKept"]:,} of {info["sands"]:,}')
    return any_, {'park': park, 'shore': shore, 'promenade': prom}


def rules(net, L, coast, buildings):
    """The three rules from the bake's layers `L` ({'area', 'water', 'road', 'rail'}), the coastline's lines `coast` and
    `buildings(edges)`, the buildings near the trails the shore's wider reach may take: (park, shore, promenade, {'wayOf':
    each link's way, 'sands': the beaches, 'sandsKept': those touching the water}). The shore's edges take only the sand
    that touches the water; the clear line is kept by the buildings, the carriageways and the railways not in a tunnel; a
    blocked trail is brought in by its way."""
    beaches = sands(L['area'])
    areas = [a[0] for a in L['area'] if a[1] in AREAS and a[1] != 'beach'] + beaches
    water = [w[0] for w in L['water'] if w[1] in WATER_TYPES and w[0].area >= WATER_M2]
    kept = shore_sands(beaches, water, coast)
    edges = list(coast) + [w.boundary for w in water] + kept
    ways = promenade_ways(L['road']); roads = carriageways(L['road']); rails = railways(L['rail']); way_of = ways_of(net, L['road'])
    park, shore, prom = choose(net, areas, edges, ways, roads, built=rails + list(buildings(edges)), way_of=way_of)
    return park, shore, prom, {'wayOf': way_of, 'sands': len(beaches), 'sandsKept': len(kept)}


def sands(A):
    """The beaches among the bake's areas (its class `beach`: natural=beach, sand and shingle), those in or touching a golf
    course (leisure=golf_course) left out: a bunker is no beach."""
    import shapely
    golf = [a[0] for a in A if a[1] == 'golf']; t = shapely.STRtree(golf) if golf else None
    return [a[0] for a in A if a[1] == 'beach' and (t is None or not len(t.query(a[0], predicate='intersects')))]


def shore_sands(S, water, coast):
    """The beaches that are the shore: those of `S` (sands' beaches) touching the water, within SAND_TOUCH_M of a water
    polygon (`water`: of WATER_M2 or more, of WATER_TYPES) or of the coastline (`coast`, lines). A sandpit or a dune far
    from the water is no shore."""
    import shapely
    W = list(water) + list(coast)
    if not S or not W: return []
    q, _ = shapely.STRtree(W).query(np.array(S, dtype=object), predicate='dwithin', distance=SAND_TOUCH_M)
    return [S[i] for i in np.unique(q)]


def ways_of(net, R):
    """Each link's OpenStreetMap way, as its row in the bake's road layer `R`, for the ways of their own (OWN) on the
    walking network: the way of a path's class (above CARRIAGEWAY: pedestrian, paths, track) whose line passes within WAY_M
    of the link's middle, the nearest; -1 for every other link and a link on no such way."""
    import shapely
    out = np.full(len(net.kind), -1, np.int64)
    c = np.nonzero(net.walk & np.isin(net.kind, [N.K[k] for k in OWN]))[0]
    rows = [k for k, r in enumerate(R) if r[1] > CARRIAGEWAY]
    if not len(c) or not rows: return out
    q, e = shapely.STRtree([R[k][0] for k in rows]).query_nearest(shapely.points(net.mid[c, 0], net.mid[c, 1]), max_distance=WAY_M, all_matches=False)
    out[c[q]] = np.asarray(rows)[e]
    return out


def walked(P, day):
    """The links of `P` walked for their own sake: all but those on which the walking on its way to or from a stop or a
    place visitors go (ON_THE_WAY) is ON_THE_WAY_AT or more of the walking laid, every component at scale one (`day`:
    {component: each link's weekday both ways}), and ON_THE_WAY_FLOOR people or more."""
    return np.asarray(P, bool) & walked_by(*on_the_way(day))


def on_the_way(day):
    """Each link's walking on its way to or from a stop or a place visitors go (ON_THE_WAY) and all its walking, people a
    weekday at scale one (`day`, as `walked` reads it): (way, tot)."""
    tot = way = 0.0
    for k, v in day.items():
        v = np.asarray(v, np.float64); tot = tot + v
        if k in ON_THE_WAY: way = way + v
    return np.broadcast_to(np.asarray(way, np.float64), np.shape(tot)).copy(), np.asarray(tot, np.float64)


def walked_by(way, tot):
    """Which links `walked` keeps, from on_the_way's (way, tot)."""
    return ~((way >= ON_THE_WAY_FLOOR) & (way >= ON_THE_WAY_AT * tot))


def promenade_ways(R):
    """The lines of the ways a promenade's rule follows, from the bake's road layer: named a promenade, an esplanade and the
    like (PROMENADE), a path by its kind (NAMED_KINDS), not in a tunnel."""
    return [r[0] for r in R if r[6] and PROMENADE.search(r[6]) and not r[4] and r[12] in NAMED_KINDS]


def railways(R):
    """The lines of the railways, tramways and light rail, from the bake's rail layer, not in a tunnel."""
    return [r[0] for r in R if not r[3]]


def trails(net):
    """The ways of their own other than a mall, not on a bridge: the links the shore's wider reach is for."""
    bridge = (net.flags & N.BRIDGE) > 0
    return net.walk & np.isin(net.kind, [N.K[k] for k in OWN if k != 'mall']) & ~bridge


def shore_buildings(net, city, edges, root=N.ROOT):
    """The buildings near the trails the shore's wider reach may take (between SHORE_M and SHORE_PATH_M of the shore), from
    the city's extract (built.py)."""
    import shapely
    from . import built as B
    c = np.nonzero(trails(net))[0]
    if not len(c) or not edges: return []
    qi, _ = shapely.STRtree(edges).query(shapely.points(net.mid[c, 0], net.mid[c, 1]), predicate='dwithin', distance=SHORE_PATH_M)
    m = net.mid[c[np.unique(qi)]]
    return B.buildings(city, np.column_stack([m - SHORE_PATH_M, m + SHORE_PATH_M]), 'shore', root)


def carriageways(R):
    """The lines of the streets' carriageways, from the bake's road layer: its classes motorway to service, not in a tunnel."""
    return [r[0] for r in R if r[1] <= CARRIAGEWAY and not r[4]]


def parklands(areas):
    """The parklands of DRIVE_PARK_M2 or more: the parks (`areas`) with the gaps between them closed up to twice CLOSE_M wide."""
    import shapely
    U = shapely.unary_union(shapely.buffer(np.array(areas, dtype=object), CLOSE_M)).buffer(-CLOSE_M)
    return [g for g in (U.geoms if hasattr(U, 'geoms') else [U]) if g.area >= DRIVE_PARK_M2]


def on_drives(net, cand, pts, lands, roads):
    """The drive test: the links of `cand` (indices; `pts`, every link's middle) whose middle and both ends lie in one
    parkland of `lands` (parklands), and the nearest carriageway (`roads`) to whose middle, within DRIVE_M, lies in that
    parkland too. Returns those links' indices."""
    import shapely
    qi, ai = shapely.STRtree(lands).query(pts[cand], predicate='within') if lands else (np.zeros(0, int), np.zeros(0, int))
    if not (len(qi) and roads): return np.zeros(0, int)
    ends = np.array([net.line(cand[q])[[0, -1]] for q in qi])
    A_ = np.array(lands, dtype=object)[ai]
    inside = shapely.contains_xy(A_, ends[:, 0, 0], ends[:, 0, 1]) & shapely.contains_xy(A_, ends[:, 1, 0], ends[:, 1, 1])
    rt = shapely.STRtree(roads); p = pts[cand[qi]]
    near = rt.query_nearest(p, max_distance=DRIVE_M, all_matches=False)
    on = np.zeros(len(qi), bool)
    if near.shape[1]:
        q_, r_ = near
        foot = shapely.get_coordinates(shapely.shortest_line(p[q_], np.array(roads, dtype=object)[r_]))[1::2]
        on[q_] = shapely.contains_xy(A_[q_], foot[:, 0], foot[:, 1])
    return cand[np.unique(qi[inside & on])]


def ride_drives(net, areas, roads):
    """The riding links on a drive through a parkland: the drive test (on_drives) applied to the riding link on the
    carriageway itself, a street or a lane marked on one (ROADWAY), not in a tunnel; a mask over the network's links
    (the orchestrator's decision on round twenty-one, plan f1841c9: Boathouse Drive's riders in Alexandra Gardens)."""
    import shapely
    out = np.zeros(len(net.kind), bool)
    if not areas: return out
    cand = np.nonzero(net.ride & np.isin(net.kind, [N.K[k] for k in ROADWAY]) & ((net.flags & N.TUNNEL) == 0))[0]
    out[on_drives(net, cand, shapely.points(net.mid[:, 0], net.mid[:, 1]), parklands(areas), roads)] = True
    return out


def drives(net, city, root=N.ROOT):
    """ride_drives over the city's network, from the bake's layers (the park rule's areas, the carriageways), cached by the
    network's version and the layers."""
    lp = os.path.join(root, '.geo', city, 'osm', 'layers.pkl')
    if not os.path.exists(lp): raise SystemExit(f'no {lp}: the drives through parks are read from the bake\'s layers')
    key = N.digest(net.version, os.path.getsize(lp), int(os.path.getmtime(lp)), DRIVE_M, DRIVE_PARK_M2, CLOSE_M, CARRIAGEWAY, AREAS, ROADWAY)
    cache = os.path.join(N.work_dir(city, root), f'drives-{key}.npz')
    if os.path.exists(cache): return np.load(cache)['drive']
    t0 = time.time()
    with open(lp, 'rb') as f: L = pickle.load(f)
    areas = [a[0] for a in L['area'] if a[1] in AREAS and a[1] != 'beach'] + sands(L['area'])       # the park rule's (rules)
    out = ride_drives(net, areas, carriageways(L['road'])); del L
    np.savez_compressed(cache, drive=out)
    N.log(f'{city}: riding links on a drive through a parkland: {int(out.sum()):,}, {float(net.length[out].sum()) / 1000:,.1f} km, in {time.time() - t0:.0f} s')
    return out


def choose(net, areas, edges, ways, roads=None, built=None, way_of=None):
    """The three rules over the network's links: (park, shore, promenade) masks. areas: the parks', reserves' and beaches'
    polygons; edges: the shore's lines and the beaches that touch the water; ways: the lines of the ways named a promenade
    and the like; roads: the carriageways' lines (a street's footpath is a park's only beside a carriageway in the park);
    built: the buildings and railways, which with the carriageways keep a trail beyond SHORE_M off the shore where they
    stand between it and the water; way_of: each link's way (ways_of), by which a trail they keep off is brought in where
    at least WAY_SHARE of its way's length passes."""
    import shapely
    walk = net.walk; kind = net.kind; bridge = (net.flags & N.BRIDGE) > 0
    own = walk & np.isin(kind, [N.K[k] for k in OWN]); beside = walk & np.isin(kind, [N.K[k] for k in BESIDE])
    pts = shapely.points(net.mid[:, 0], net.mid[:, 1])
    park = np.zeros(len(kind), bool)
    if areas:
        tree = shapely.STRtree(areas); cand = np.nonzero(own)[0]
        qi, _ = tree.query(pts[cand], predicate='within'); park[cand[np.unique(qi)]] = True
        # a drive's footpath (on_drives)
        park[on_drives(net, np.nonzero(beside)[0], pts, parklands(areas), roads)] = True
    shore = np.zeros(len(kind), bool); cand = np.nonzero((own | beside) & ~bridge)[0]
    if edges:
        trail = trails(net); tree = shapely.STRtree(edges)
        c0 = np.nonzero((trail | beside | (kind == N.K['mall'])) & walk & ~bridge)[0]
        qi, _ = tree.query(pts[c0], predicate='dwithin', distance=SHORE_M); shore[c0[np.unique(qi)]] = True
        # the wider reach, a trail's: only where nothing built stands between it and the water
        c1 = np.nonzero(trail & ~shore)[0]; qi, _ = tree.query(pts[c1], predicate='dwithin', distance=SHORE_PATH_M); c1 = c1[np.unique(qi)]
        if len(c1):
            q, e = tree.query_nearest(pts[c1], all_matches=False)
            lines = shapely.shortest_line(pts[c1[q]], np.array(edges, dtype=object)[e])
            block = list(built or []) + list(roads or []); clear = np.ones(len(q), bool)
            if block:
                li, _ = shapely.STRtree(block).query(lines, predicate='intersects'); clear[np.unique(li)] = False
            shore[c1[q[clear]]] = True
            blocked = np.zeros(len(kind), bool); blocked[c1[q[~clear]]] = True
            if way_of is not None and blocked.any():    # the way brings a blocked trail in, never puts a passing one out
                g = np.nonzero(walk & np.isin(kind, [N.K[k] for k in OWN]) & ~bridge & (np.asarray(way_of) >= 0))[0]
                if len(g):
                    u, inv = np.unique(np.asarray(way_of)[g], return_inverse=True); ln = net.length[g].astype(np.float64)
                    tot = np.bincount(inv, ln, len(u)); ok = np.bincount(inv, ln * shore[g], len(u))
                    shore[g] |= blocked[g] & ((tot > 0) & (ok >= WAY_SHARE * tot))[inv]      # a way of no length has no half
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
