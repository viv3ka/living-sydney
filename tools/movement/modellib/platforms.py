"""Each train station's platforms, whose middle a rider walks from to the door they leave by (round nineteen, item 2: the
orchestrator's decision on its measure, 11 December 2026: a door costs the straight line from the platforms' middle times
the detour ratio, loads.stop_joins).

Melbourne's are the timetable's: Transport Victoria's GTFS schedule (`.geo/melbourne/misc/ptv-gtfs.zip`, CC BY 4.0), the
stops of location type 0 with a platform code in the regional and metropolitan trains' feeds (its folders 1 and 2), a
replacement bus's left out, one row a stop id; a station's are those whose id or parent station is among the ids of its
feeds in S's stations.json. Only the metropolitan feed gives platform codes (the regional feed's stops.txt has no such
column, December 2026), so every middle is the metropolitan trains' platforms' and a station only V/Line serves has none
(round twenty-one, item 4: the review of round twenty, 7b). Sydney's are the map's: OpenStreetMap's stop positions
(`.geo/sydney/osm/city.osm.pbf`, ODbL 1.0), each node tagged railway=stop for a train or a metro (train=yes or
subway=yes, a tram's or a light rail's left out) that a stop area (public_transport=stop_area) lists in the role `stop`,
and that carries a name or a ref (the timetable's stop id): the map draws the stations of Sydney Metro West, being
built, with stop positions bare of both, and on the extract of city10 they are the only ones so (Hunter Street's two,
217 m from Wynyard, would have moved its middle 72 m, and North Strathfield's metro). A stop area's stops belong to the
rail station nearest their mean within AREA_M, a wharf never. Transport for NSW's train timetable is read only through
S's adapter, with a key, and the map stands in for it.

Each source's platforms are cached in the city's model folder by the file's size, its time to the nanosecond and READ;
which station they belong to is found on every run.
"""
import csv, io, json, os, time, zipfile
import numpy as np

from . import network as N

SOURCES = {'melbourne': 'ptv-gtfs', 'sydney': 'osm'}
FILES = {'ptv-gtfs': 'misc/ptv-gtfs.zip', 'osm': 'osm/city.osm.pbf'}       # under .geo/CITY
PTV_PARTS = ('1', '2')          # the regional and the metropolitan trains' feeds, read for stops with a platform code: only the metropolitan's give one
AREA_M = 400.0                  # a stop area's stops belong to the station nearest their mean within this (the stations' rule's reach)
READ = 'p2'


def source_path(city, root):
    """The file a city's platforms are read from, and its source's name (None, None for a city without one)."""
    s = SOURCES.get(city)
    return (os.path.join(root, '.geo', city, FILES[s]), s) if s else (None, None)


def _cached(city, root, path, src, how):
    st = os.stat(path); key = N.digest(st.st_size, st.st_mtime_ns, READ, src)
    cache = os.path.join(N.work_dir(city, root), f'platforms-{key}.json')
    if os.path.exists(cache):
        with open(cache, encoding='utf-8') as f: return json.load(f)
    t0 = time.time(); got = how(path)
    with open(cache, 'w', encoding='utf-8') as f: json.dump(got, f)
    N.log(f'{city}: the platforms of {path}, {len(got):,} {"platforms" if isinstance(got, dict) else "stop areas"}, in {time.time() - t0:.0f} s')
    return got


def read_ptv(path):
    """The timetable's platforms: {stop id: [lat, lon, parent station]}, the stops with a platform code in the regional and
    metropolitan trains' feeds; only the metropolitan feed gives codes."""
    out = {}
    with zipfile.ZipFile(path) as Z:
        for part in PTV_PARTS:
            with zipfile.ZipFile(io.BytesIO(Z.read(f'{part}/google_transit.zip'))) as z:
                for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt'), encoding='utf-8-sig')):
                    code = (r.get('platform_code') or '').strip()
                    if (r.get('location_type') or '0') not in ('', '0') or not code or code.lower() == 'replacement bus': continue
                    out.setdefault(r['stop_id'], [float(r['stop_lat']), float(r['stop_lon']), r.get('parent_station') or ''])
    return out


def read_osm(path):
    """The map's stop areas: [[relation id, [[lat, lon] of each train or metro stop position it lists as a stop, named or
    with a ref]]], those listing at least one."""
    import osmium
    stops, areas = {}, []
    for o in osmium.FileProcessor(path, osmium.osm.NODE | osmium.osm.RELATION).with_filter(osmium.filter.KeyFilter('railway', 'public_transport')):
        t = o.tags
        if o.is_node():
            if t.get('railway') == 'stop' and (t.get('train') == 'yes' or t.get('subway') == 'yes') and not any(t.get(k) == 'yes' for k in ('tram', 'light_rail')) \
                    and ('name' in t or 'ref' in t) and o.location.valid():
                stops[o.id] = [o.location.lat, o.location.lon]
        elif t.get('public_transport') == 'stop_area':
            areas.append((o.id, [m.ref for m in o.members if m.type == 'n' and m.role == 'stop']))
    out = []
    for rid, refs in areas:
        got = [stops[r] for r in dict.fromkeys(refs) if r in stops]
        if got: out.append([rid, got])
    return out


def platforms(city, root, stops, feeds, fwd):
    """Each rail station's platforms, in the bake's metres: {stop index: (n, 2)}. `stops` S's stops (inp.stops); `feeds`
    {station id: the ids of its feeds}; `fwd` the grid's (lon, lat) -> (x, y). A city whose source file is missing stops
    the run."""
    path, src = source_path(city, root)
    if src is None: return {}
    if not os.path.exists(path): raise SystemExit(f'no {path}: a station\'s platforms are read from it (platforms.py)')
    rail = np.nonzero(np.asarray(stops.cls) == 'rail')[0]
    kind = np.asarray(getattr(stops, 'kind', np.full(len(stops.cls), 'station')))
    out = {}
    if src == 'ptv-gtfs':
        P = _cached(city, root, path, src, read_ptv)
        for i in rail:
            ids = set(feeds.get(str(stops.id[i]), ())) | {str(stops.id[i])}
            ll = [v[:2] for k, v in sorted(P.items()) if k in ids or v[2] in ids]
            if ll: out[int(i)] = np.column_stack(fwd(*np.array(ll, float)[:, ::-1].T))
    else:
        st = rail[kind[rail] == 'station']
        if not len(st): return out
        from scipy.spatial import cKDTree
        tree = cKDTree(np.asarray(stops.xy, float)[st]); got = {}
        for rid, ll in _cached(city, root, path, src, read_osm):
            xy = np.column_stack(fwd(*np.array(ll, float)[:, ::-1].T))
            d, j = tree.query(xy.mean(0), k=1, distance_upper_bound=AREA_M)
            if np.isfinite(d): got.setdefault(int(st[j]), []).extend(map(tuple, ll))
        for i, ll in got.items(): out[i] = np.column_stack(fwd(*np.array(list(dict.fromkeys(ll)), float)[:, ::-1].T))
    return out


def middle(xy):
    """The platforms' middle: their mean."""
    return np.asarray(xy, float).mean(0)
