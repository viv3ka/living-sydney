"""Outdoor seats -> seats.json beside the baked city's tiles (web/src/engine/seats.ts draws them and the people on them).
  seats.py GEO OUT     GEO is the bake's inputs (osm/city.osm.pbf, osm/layers.pkl, overture/), OUT the baked city (…/city)
Run after codec.py, which rewrites meta.json: this adds meta.seats, the hash the page asks for the file by. It takes seconds and
reads only what the bake already has, so it can be run on a city already baked.

Where the seats are:
  benches and picnic tables     each where OpenStreetMap has it (amenity=bench, leisure=picnic_table), facing as `direction` says, else
                                toward the nearest path
  outdoor seating areas         leisure=outdoor_seating (or amenity): an outline is filled with tables, a point gets four
  cafés, restaurants and bars   those tagged outdoor_seating=yes (or only) and with no such area mapped near: a row of tables along the
                                front of the building, on the side of the nearest street. That the venue has tables outside is
                                mapped; how many, and just where, is an estimate (ROW)
  a council's own lists         where one publishes them (COUNCIL), fetched once into GEO/seats. Its benches and picnic tables come first, and
                                OpenStreetMap's only where the council has none beside them (another owner's). Its census of cafés says how
                                many seats each venue has outside, so its tables are that many over four, as far as there is room: first in
                                the venue's mapped seating area, then in rows along its front. Its own position is the property's, so a venue
                                OpenStreetMap knows by the same name stands where that has it
  the city's own                its module's SEATS, for tables a hand-built model draws itself (kind 'drawn': people sit, nothing is added)
None is laid in a building, on a carriageway or, but for a mapped bench or table, within a metre of another. How many sit at each, and when,
is the page's business: a venue's opening hours go with its tables where the map has them."""
import gzip, hashlib, json, math, os, pickle, re, sys, time, urllib.parse, urllib.request
import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import CITY_ID, TILE, X0, N0, X1, N1, fwd, to_local

KINDS = ('bench', 'picnic', 'table', 'drawn', 'metal', 'flat', 'metalflat')   # the last three: a metal bench, one with no back, and both
BENCHES = ('bench', 'metal', 'flat', 'metalflat')
TRADES = ('public', 'cafe', 'meal', 'bar')
TRADE = {'cafe': 'cafe', 'ice_cream': 'cafe', 'restaurant': 'meal', 'fast_food': 'meal', 'food_court': 'meal', 'bar': 'bar', 'pub': 'bar', 'biergarten': 'bar'}
ROW = {'cafe': 4, 'meal': 5, 'bar': 6}     # tables along a venue's front: an estimate
PITCH = 2.2                                # metres between tables in an area, and along a front
OFF = 1.0                                  # metres from a building's front to the middle of its tables
AREA_MOST = 40                             # tables in one area, where nobody has counted them
PER_TABLE = 4                              # seats at a table
SPAN, DEEP = 36, 4                         # a counted venue's tables: metres either way along its front, and rows out from it, at most
SAME = 8                                   # metres within which a council's bench and OpenStreetMap's are one
COVER = 60                                 # metres from a counted venue within which the census is taken to have counted every one
_OD = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/'
COUNCIL = {'sydney': dict(   # the City of Sydney's own seats: where each is and its number, and nothing of what it is like
    furniture='https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/Seats/FeatureServer/0/query?' + urllib.parse.urlencode({
        'where': '1=1', 'outFields': 'Central_Asset_ID', 'outSR': 4326, 'f': 'geojson'})), 'melbourne': dict(
    furniture=_OD + 'street-furniture-including-bollards-bicycle-rails-bins-drinking-fountains-horse-/exports/json?' + urllib.parse.urlencode({
        'where': 'type="Seat" or type="Picnic Setting"', 'select': 'assetid,type,description,locationdescription,longitude,latitude'}),
    venues=_OD + 'cafes-and-restaurants-with-seating-capacity/exports/json?' + urllib.parse.urlencode({
        'where': 'seating_type="Seats - Outdoor" and census_year>=date\'2025-01-01\'',
        'select': 'census_year,base_property_id,building_address,trading_name,business_address,industry_anzsic4_description,number_of_seats,longitude,latitude'}))}
DAYS = ('Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su')


def hours(text):
    """OpenStreetMap's opening_hours as [weekday opens, closes, Saturday's two, Sunday's two] in hours (closing past midnight is over
    24), -1 and -1 for a day it is closed, or None where the text says more than this reads. Wednesday stands for the weekdays,
    and a day with a break in it counts as open through."""
    if not text: return None
    text = text.strip()
    if text == '24/7': return [0, 24] * 3
    day = {d: None for d in DAYS}
    for rule in re.split(r'\s*;\s*', text):
        if not rule or rule.startswith(('PH', 'SH', '"')): continue
        m = re.fullmatch(r'((?:Mo|Tu|We|Th|Fr|Sa|Su)[A-Za-z,\- ]*?)?\s*(off|closed|\d{1,2}:\d\d.*)', rule)
        if not m: return None
        which = []
        for part in re.split(r'\s*,\s*', (m[1] or 'Mo-Su').strip()):
            if part == 'PH': continue
            e = [p.strip() for p in part.split('-')]
            if any(p not in DAYS for p in e) or len(e) > 2: return None
            i, j = DAYS.index(e[0]), DAYS.index(e[-1]); which += [DAYS[k % 7] for k in range(i, (j if j >= i else j + 7) + 1)]
        if m[2] in ('off', 'closed'): span = None
        else:
            spans = re.findall(r'(\d{1,2}):(\d\d)\s*-\s*(\d{1,2}):(\d\d)', m[2])
            if not spans or re.sub(r'\d{1,2}:\d\d\s*-\s*\d{1,2}:\d\d|[\s,+]', '', m[2]): return None
            t = [(int(a) + int(b) / 60, int(c) + int(d) / 60) for a, b, c, d in spans]; t = [(a, b if b > a else b + 24) for a, b in t]
            span = (min(a for a, _ in t), max(b for _, b in t))
        for d in which: day[d] = span
    if not any(day.values()): return None
    return [round(v, 2) for d in ('We', 'Sa', 'Su') for v in (day[d] or (-1, -1))]


def bearing(dx, dn): return round(math.degrees(math.atan2(dx, dn))) % 360
def compass(t):
    """A bench's `direction`: degrees, or a compass point."""
    v = (t.get('direction') or '').strip().upper(); P = ('N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW')
    if v in P: return round(P.index(v) * 22.5) % 360
    try: return round(float(v)) % 360
    except ValueError: return None
def outdoors(t):
    """Whether a thing's tags leave it in the open at the street: not indoors, underground, or up on a roof or a floor above."""
    if t.get('indoor') not in (None, 'no') or t.get('location') in ('underground', 'indoor', 'roof', 'rooftop'): return False
    try: return all(float(v) == 0 for v in re.split(r'[;,]', t.get('level', '0')))
    except ValueError: return True


def bench_kind(description):
    """A council's bench, from its words: its stuff and whether it has a back."""
    d = description.lower(); metal = ('metal' in d or 'steel' in d) and 'timber' not in d and 'wood' not in d; flat = 'bench' in d
    return ('metalflat' if flat else 'metal') if metal else 'flat' if flat else 'bench'
def mapped_kind(t):
    """A mapped bench, from its tags, as bench_kind; the usual timber one with a back where they do not say."""
    metal = t.get('material') in ('metal', 'steel', 'stainless_steel', 'aluminium', 'iron', 'cast_iron'); flat = t.get('backrest') == 'no'
    return ('metalflat' if flat else 'metal') if metal else 'flat' if flat else 'bench'
def rows(d):
    """A council's list as rows, whether it came as such or as GeoJSON points."""
    if isinstance(d, list): return d
    if d.get('exceededTransferLimit') or (d.get('properties') or {}).get('exceededTransferLimit'): raise SystemExit("seats: a council's list came cut short")
    return [{'type': 'Seat', 'description': '', **f['properties'], 'longitude': f['geometry']['coordinates'][0], 'latitude': f['geometry']['coordinates'][1]} for f in d['features'] if f.get('geometry')]
COMMON = {'the', 'and', 'bar', 'cafe', 'restaurant', 'melbourne', 'co', 'pty', 'ltd', 'kitchen', 'coffee', 'eatery', 'hotel', 'by', 'of', 'at'}
def words(name): return re.sub(r"[^a-z0-9 ]", '', name.lower().replace('&', ' and ').replace('-', ' ')).split()
def same_name(a, b):
    """Whether two names are one venue's: the same words, or all the telling ones of the shorter in the longer."""
    a, b = words(a), words(b)
    if a == b: return bool(a)
    x, y = set(a) - COMMON, set(b) - COMMON; both = x & y
    return bool(both) and len(both) == min(len(x), len(y)) and max(map(len, both)) > 3
def upstairs(address):
    """Whether an address is all on an upper floor, a roof or below ground: its seats outside are not on the street."""
    return bool(re.search(r'\b(level [1-9]|lvls? [1-9]|rooftop|basement)', address.lower())) and 'ground' not in address.lower()
def counted(rows, venues, near=250):
    """A council's census rows, each with the mapped venue of its name nearest by: [(name, seats, trade, point, tags, the venue's index or None)],
    each venue given once, the closest pairs first."""
    P = [Point(*map(float, fwd(float(r['longitude']), float(r['latitude'])))) for r in rows]; tree = STRtree([p for _, p in venues]); pairs = []
    for i, (r, p) in enumerate(zip(rows, P)):
        for k in tree.query(p, predicate='dwithin', distance=near) if len(venues) else ():
            if same_name(r['trading_name'], venues[k][0].get('name', '')): pairs.append((venues[k][1].distance(p), i, int(k)))
    got, used = {}, set()
    for _, i, k in sorted(pairs):
        if i not in got and k not in used: got[i] = k; used.add(k)
    out = []
    for i, (r, p) in enumerate(zip(rows, P)):
        k = got.get(i); t, p = (venues[k][0], venues[k][1]) if k is not None else ({}, p); what = r['industry_anzsic4_description']
        trade = TRADE.get(t.get('amenity')) or ('bar' if 'Pubs' in what else 'cafe' if 'Bakery' in what or re.search(r'caf|coffee|espresso|bak(e|ery)', r['trading_name'].lower()) else 'meal')
        out.append((r['trading_name'], int(r['number_of_seats']), trade, p, t, k))
    return out


def read(pbf):
    """The benches, tables, seating areas and venues of an extract, in the map's frame: [(what, tags, geometry)]."""
    import osmium
    out = []
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter('amenity', 'leisure')):
        t = o.tags; a, l = t.get('amenity'), t.get('leisure')
        what = 'bench' if a == 'bench' else 'picnic' if l == 'picnic_table' else 'area' if 'outdoor_seating' in (a, l) else 'venue' if a in TRADE else None
        if not what: continue
        if o.is_node(): g = Point(*map(float, fwd(o.location.lon, o.location.lat)))
        elif o.is_way():
            try: c = [tuple(map(float, fwd(n.lon, n.lat))) for n in o.nodes]
            except osmium.InvalidLocationError: continue
            if len(c) < 2: continue
            g = shapely.make_valid(shapely.Polygon(c)) if o.is_closed() and len(c) > 3 else LineString(c)
        else: continue
        out.append((what, dict(t), g))
    return out


class Ground:
    """What seats keep off (buildings, carriageways) and face (paths)."""
    def __init__(s, buildings, roads, paths, water=(), piers=(), bridges=()):
        """buildings: polygons; roads: [(line, width)]; paths: lines; water, piers: polygons; bridges: [(line, width)]."""
        s.wet, s.pier, s.bridge = STRtree(list(water)), STRtree(list(piers)), STRtree([g.buffer(w / 2) for g, w in bridges])
        s.b, s.r, s.w, s.p = list(buildings), [g for g, _ in roads], [w for _, w in roads], list(paths); s.bt, s.rt, s.pt = STRtree(s.b), STRtree(s.r), STRtree(s.p)
        s.half = max(s.w, default=0) / 2; s.taken = {}
    def afloat(s, p):
        """What holds up a thing over water: None on land, else 'pier', 'bridge' or 'nothing'."""
        if not len(s.wet.query(p, predicate='within')): return None
        return 'pier' if len(s.pier.query(p, predicate='within')) else 'bridge' if len(s.bridge.query(p, predicate='within')) else 'nothing'
    def indoors(s, p, clear=0.): return any(s.b[k].distance(p) <= clear for k in s.bt.query(p.buffer(clear + .01)))
    def on_road(s, p, clear=0.):
        """The carriageway a point is on (or within `clear` of), as (its line, its half width), or None."""
        for k in s.rt.query(p.buffer(s.half + clear)):
            if s.r[k].distance(p) < s.w[k] / 2 + clear: return s.r[k], s.w[k] / 2
    def near(s, p, reach):
        """The nearest path within reach, as the bearing toward it."""
        k = s.pt.query_nearest(p, max_distance=reach) if len(s.p) else []
        if not len(k): return None
        q = s.p[k[0]].interpolate(s.p[k[0]].project(p)); return bearing(q.x - p.x, q.y - p.y) if q.distance(p) > .05 else None
    def take(s, p, room):
        """Whether nothing has been laid within `room` of a point, which is then taken."""
        i, j = math.floor(p.x / 4), math.floor(p.y / 4)
        if any(math.hypot(q[0] - p.x, q[1] - p.y) < room for a in (-1, 0, 1) for b in (-1, 0, 1) for q in s.taken.get((i + a, j + b), ())): return False
        s.taken.setdefault((i, j), []).append((p.x, p.y)); return True


def front(G, p, n, rows=1, span=None):
    """Places for n tables along the front of the building a venue is in, the first choice first: (point, bearing of the row), more of them than n,
    since some may be taken. The front is where the way from the venue to the nearest street or path leaves the building. `rows` out from it, and
    `span` metres either way along it, round its corners. The rows beyond the first keep off the middle of a path."""
    best = None
    for tree, L in ((G.rt, G.r), (G.pt, G.p)):
        if not len(L): continue
        k = tree.query_nearest(p, max_distance=60)
        if len(k):
            g = L[k[0]]; q = g.interpolate(g.project(p))
            if best is None or q.distance(p) < best.distance(p): best = q
    if best is None or best.distance(p) < .5: return
    home = G.bt.query(p, predicate='dwithin', distance=6) if len(G.b) else []
    if not len(home): home = G.bt.query_nearest(p, max_distance=30) if len(G.b) else []   # a kiosk, or a point out on its terrace
    if not len(home): return
    b = min((G.b[k] for k in home), key=lambda g: g.distance(p)); b = max(shapely.get_parts(b), key=lambda g: g.area); cut = b.exterior.intersection(LineString([p, best]))
    door = Point(max(shapely.get_coordinates(cut), key=lambda c: math.hypot(c[0] - p.x, c[1] - p.y))) if not cut.is_empty else b.exterior.interpolate(b.exterior.project(p))
    solid = shapely.Polygon(b.exterior); most = int((span or 1.5 * n * PITCH) / PITCH); rings = [solid.buffer(OFF + row * PITCH, join_style='mitre').exterior for row in range(rows)]
    spots = [(row, k) for row in range(rows) for k in range(2 * most + 1)]
    for row, k in sorted(spots, key=lambda s: s[1] / 2 + 3 * s[0]):   # from the door outward, either way by turns, a further row once the nearer is a few long
        r = rings[row]; along = (k + 1) // 2 * PITCH * (1 if k % 2 else -1)
        if abs(along) > r.length / 2 - PITCH / 2: continue   # all the way round
        at = r.project(door) + along; q, a, z = r.interpolate(at % r.length), r.interpolate((at - .3) % r.length), r.interpolate((at + .3) % r.length)
        if G.indoors(q, .5) or G.on_road(q, .3) or (row and len(G.pt.query(q, predicate='dwithin', distance=1.2))): continue
        yield q, bearing(z.x - a.x, z.y - a.y)


def lay(things, G, own=(), census=(), furniture=()):
    """The seats: [(x, n, height or None, kind, bearing, trade, hours)], and a count of where they came from. `census` and `furniture` are a council's
    rows, as it publishes them."""
    from collections import Counter
    out, tally = [], Counter()
    def put(p, kind, turn, trade, hrs, room, src, h=None):
        over = G.afloat(p) if kind != 'drawn' else None   # a bench may stand on a bridge; a café's tables, only on land or a pier
        if over == 'nothing' or (over == 'bridge' and kind == 'table'): tally['left out, over water'] += 1; return False
        if over: h = 'deck'
        if not G.take(p, room): tally['left out, on another'] += 1; return False
        out.append((p.x, p.y, h, kind, turn, trade, hrs)); tally[src] += 1; return True
    for x, n, h, turn, trade in own: put(Point(x, n), 'drawn', turn, trade, None, .1, "the city's models")
    mapped = [(w, t, g if g.geom_type == 'Point' else g.interpolate(.5, normalized=True) if g.geom_type == 'LineString' else g.centroid)
              for w, t, g in things if w in ('bench', 'picnic') and outdoors(t)]
    # a council's come first, each taking the direction of the mapped one it is
    mine = [('picnic' if 'Picnic' in r['type'] else bench_kind(r['description']), Point(*map(float, fwd(float(r['longitude']), float(r['latitude']))))) for r in furniture if r.get('longitude')]
    tree = STRtree([p for _, _, p in mapped]); twin = {}
    for d, i, k in sorted((p.distance(mapped[k][2]), i, int(k)) for i, (_, p) in enumerate(mine) for k in tree.query(p, predicate='dwithin', distance=SAME) if (mapped[k][0] == 'picnic') == (mine[i][0] == 'picnic')):
        if i not in twin and k not in twin.values(): twin[i] = k
    gone = set(twin.values()); tally['mapped ones that are the council\'s'] = len(gone)
    said = [bool(r['description']) for r in furniture if r.get('longitude')]   # one the council says nothing of looks as the mapped one does
    items = [(w if said[i] or w == 'picnic' else mapped_kind(mapped[twin[i]][1] if i in twin else {}), mapped[twin[i]][1] if i in twin else {}, p, True) for i, (w, p) in enumerate(mine)]
    items += [(w if w == 'picnic' else mapped_kind(t), t, p, False) for k, (w, t, p) in enumerate(mapped) if k not in gone]
    for what, t, p, council in items:
        if G.indoors(p): tally['left out, in a building'] += 1; continue
        r = G.on_road(p, .4)
        if r:   # a carriageway drawn wider than it is: the bench steps back to its kerb
            q = r[0].interpolate(r[0].project(p)); d = q.distance(p)
            if d < .3: tally['left out, on a road'] += 1; continue
            k = (r[1] + .6) / d; p = Point(q.x + (p.x - q.x) * k, q.y + (p.y - q.y) * k)
            if G.indoors(p) or G.on_road(p, .3): tally['left out, on a road'] += 1; continue
        d = compass(t)
        if d is None: d = G.near(p, 12)
        if d is None: d = int(abs(p.x * 7 + p.y * 13)) % 360
        put(p, what, d if what in BENCHES else (d + 90) % 360, 'public', None, .8, ("the council's " if council else 'mapped ') + ('benches' if what in BENCHES else 'picnic tables'))
    venues = [(t, g if g.geom_type == 'Point' else g.representative_point()) for w, t, g in things if w == 'venue' and outdoors(t)]; vt = STRtree([p for _, p in venues])
    served = set(); census = counted([r for r in census if r.get('longitude')], venues); by = {c[5]: c for c in census if c[5] is not None}; left = {id(c): math.ceil(c[1] / PER_TABLE) for c in census}
    near = STRtree([c[3] for c in census])
    for what, t, g in things:
        if what != 'area' or not outdoors(t): continue
        k = vt.query_nearest(g, max_distance=20) if len(venues) else []; v = venues[k[0]][0] if len(k) else {}
        if len(k): served.add(int(k[0]))
        held = by.get(int(k[0])) if len(k) else None
        trade = TRADE.get(v.get('amenity'), 'cafe'); hrs = hours(t.get('opening_hours') or v.get('opening_hours')); spots = []
        if g.geom_type in ('Polygon', 'MultiPolygon') and g.area > 4:
            c = shapely.get_coordinates(shapely.minimum_rotated_rectangle(g)); u = c[1] - c[0]; w = c[2] - c[1]; lu, lw = np.hypot(*u), np.hypot(*w)
            if min(lu, lw) > .5:
                u, w = u / lu, w / lw; nu, nw = max(1, int(lu / PITCH)), max(1, int(lw / PITCH)); inner = g.buffer(-.4)
                spots = [(q, bearing(*u)) for i in range(nu) for j in range(nw) if inner.contains(q := Point(*(c[0] + u * (i + .5) * lu / nu + w * (j + .5) * lw / nw)))][:max(1, left[id(held)]) if held else AREA_MOST]
        else: p = g if g.geom_type == 'Point' else g.centroid; spots = [(Point(p.x + a, p.y + b), 0) for a in (-1.1, 1.1) for b in (-1.1, 1.1)]
        for q, turn in spots:
            if G.indoors(q, .2) or G.on_road(q, .2): tally['left out, in a building or a road'] += 1; continue
            if put(q, 'table', turn, trade, hrs, 1.4, 'tables in mapped seating areas') and held: left[id(held)] -= 1
    def along(p, n, trade, t, src, **how):
        """Up to n tables along a venue's front; how many there was room for."""
        got = 0
        for q, turn in front(G, p, n, **how):
            if got >= n: break
            got += put(q, 'table', turn, trade, hours(t.get('opening_hours')), 1.4, src)
        return got
    for c in sorted(census, key=lambda c: (c[1], c[0])):   # the smallest first, so that a big one does not take its neighbours' fronts
        name, seats, trade, p, t, k = c; n = left[id(c)]; tally['counted venues'] += 1; tally['counted seats'] += seats
        if n > 0: left[id(c)] -= along(p, n, trade, t, "tables along counted venues' fronts", rows=min(DEEP, 1 + (n > 5) + (n > 14) + (n > 30)), span=min(SPAN, 12 + n * PITCH / 2))
        tally['counted seats with no room found'] += max(0, left[id(c)]) * PER_TABLE
    for i, (t, p) in enumerate(venues):
        if i in served or i in by or t.get('outdoor_seating') in (None, 'no'): continue
        if len(census) and len(near.query(p, predicate='dwithin', distance=COVER)): tally['mapped venues the census has no seats for'] += 1; continue
        trade = TRADE[t['amenity']]; got = along(p, ROW[trade], trade, t, "tables along other venues' fronts"); tally['other venues with tables along their front' if got else 'other venues with no room found'] += 1
    return out, tally


def pack(seats):
    """-> the file: a list of opening hours, and by tile seven whole numbers a bench or table: centimetres east and north of the tile's
    south-west corner, the height it stands at in centimetres (-1: the ground, as the page has it; -2: the deck there), kind, bearing, trade, and its
    hours' place in the list (-1: not known)."""
    hrs, tiles = [], {}
    for x, n, h, kind, turn, trade, open_ in sorted(seats, key=lambda s: (s[0], s[1])):
        if open_ is not None and open_ not in hrs: hrs.append(open_)
        tx, ty = math.floor(x / TILE), math.floor(n / TILE)
        tiles.setdefault(f'{tx}_{ty}', []).extend((int((x - tx * TILE) * 100), int((n - ty * TILE) * 100), -1 if h is None else -2 if h == 'deck' else round(h * 100), KINDS.index(kind),
                                                  int(turn) % 360, TRADES.index(trade), -1 if open_ is None else hrs.index(open_)))
    return {'hours': hrs, 'tiles': tiles}


def fetch(path, url):
    """A council's list, kept at path; one kept already is used as it is."""
    if not os.path.exists(path):
        for wait in (0, 10, None):
            if wait is None: raise SystemExit(f'seats: {urllib.parse.urlsplit(url).netloc}: {why}')
            time.sleep(wait)
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'city-bake/1.0'}), timeout=60) as r: raw = r.read()
                if not rows(json.loads(raw)): raise ValueError('an empty answer')
                with open(path + '.part', 'wb') as f: f.write(raw)
                os.replace(path + '.part', path); break
            except (OSError, ValueError) as e: why = e
    return json.load(open(path, encoding='utf-8'))
def write(path, raw):
    """Whole files swapped in, so a page never reads half of one."""
    for p, b in ((path, raw), (path + '.gz', gzip.compress(raw, 9, mtime=0))):
        with open(p + '.part', 'wb') as f: f.write(b)
        os.replace(p + '.part', p)


def main(geo, out):
    import duckdb
    from rules import C
    import underground
    from roadwidth import carriageway
    L = pickle.load(open(f'{geo}/osm/layers.pkl', 'rb')); roads, paths, bridges = [], [], []
    for g, c, link, br, tn, ly, name, ln, ow, svc, ref, sw, hw, ms, _tl, *more in L['road']:
        if tn: continue
        w = carriageway(c, link, ln, ow, svc, hw, more[0] if more else {})[0]
        if c <= 6: roads.append((g, w))
        else: paths.append(g)
        if br: bridges.append((g, w + 3))   # and its footways
    wkb = duckdb.connect().execute(f"select wkb from '{geo}/overture/building.parquet'").fetchall()
    sea = [g if g.is_valid else g.buffer(0) for g in (to_local(shapely.from_wkb(bytes(r[0]))) for r in duckdb.connect().execute(f"select wkb from '{geo}/overture/water.parquet' where subtype = 'ocean'").fetchall())]
    built = np.array([g if g.is_valid else g.buffer(0) for g in (to_local(shapely.from_wkb(bytes(r[0]))) for r in wkb)]); built = built[~underground.below(built, L.get('underground', []))]   # a park over a station's concourse is not indoors
    G = Ground(built, roads, paths, [r[0] for r in L['water'] if r[0].area > 250] + sea, [g for g, _, floating in L['pier'] if floating != 'yes' and g.area > 30], bridges)
    things = [t for t in read(f'{geo}/osm/city.osm.pbf') if X0 < (q := t[2].centroid).x < X1 and N0 < q.y < N1]
    own = getattr(C, 'SEATS', None) or []; cut = shapely.union_all(getattr(C, 'CUT', None) or [])
    if own: things = [t for t in things if t[0] in ('bench', 'picnic') or not cut.contains(t[2].centroid)]   # a model that draws its own tables has the venues' there
    lists = {}
    if CITY_ID in COUNCIL:
        os.makedirs(f'{geo}/seats', exist_ok=True); inside = lambda r: r.get('longitude') and X0 < (q := fwd(float(r['longitude']), float(r['latitude'])))[0] < X1 and N0 < q[1] < N1
        lists = {k: [r for r in rows(fetch(f'{geo}/seats/{k}.json', u)) if inside(r)] for k, u in COUNCIL[CITY_ID].items()}
    skip = getattr(C, 'SEATED', ()); venues = [r for r in lists.get('venues', ()) if r['trading_name'] not in skip]; street = [r for r in venues if not upstairs(r['business_address'])]
    seats, tally = lay(things, G, own, street, lists.get('furniture', ())); tally['counted venues upstairs'] = len(venues) - len(street)
    floors = [(a, f) for a, _, f in getattr(C, 'RAISED', None) or [] if f]   # on a raised deck the ground the page has is not what one stands on
    for i, s in enumerate(seats):
        if s[2] is None:
            for a, f in floors:
                if shapely.contains_xy(a, s[0], s[1]): seats[i] = (*s[:2], float(f(np.array([s[0]]), np.array([s[1]]))[0]), *s[3:])
    raw = json.dumps(pack(seats), separators=(',', ':')).encode(); write(f'{out}/seats.json', raw)
    m = json.load(open(f'{out}/meta.json', encoding='utf-8')); m['seats'] = hashlib.sha256(raw).hexdigest()[:10]
    write(f'{out}/meta.json', json.dumps(m, separators=(',', ':')).encode())
    print(f'seats: {len(seats)} benches and tables, {sum(1 for s in seats if s[6])} with opening hours, {len(raw) // 1000} kB;', dict(tally))
if __name__ == '__main__': main(*sys.argv[1:3])
