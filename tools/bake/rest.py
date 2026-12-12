"""People at rest (docs/active-travel/AT_REST_PLAN.md): a city's parks as areas, places in each for a group to sit, lie or
stand, and how many people are at rest in each at each hour of a typical week. Written as `s` tiles and rest.json into a
baked city beside the tiles it already has, none of which it changes; meta.json gains `tiles.s` and `rest`.

  CITY=<id> python tools/bake/rest.py <geo> <city> <ends> <vista> [--box south,west,north,east ...] [--cache <dir>] [--kernel <json>]

  geo    the bake's sources for the city (.geo/<id>: osm/city.osm.pbf, osm/layers.pkl, overture/)
  city   a baked city with p and t tiles (web/public/<id>/city, or a clone of one): written into
  ends   the trip ends (.geo/<id>/movement: residents.npy, jobs.npy, grid.json; tools/movement/ends.py)
  vista  VISTA's unit records, 2022-23 to 2024-25 (trips, persons and households; workstream G's download)
  --box  places only in parks that reach this box (development; may be given more than once); the catchments are still
         the whole city's
  --kernel the residents' kernel as JSON, {"d0":..,"g":..,"reach":..}, in place of fitting one (Sydney borrows Melbourne's)
  --cache where the parks read from OpenStreetMap are kept between runs (default: <geo>/rest)

The `s` tile (one a square kilometre; a place belongs to the tile that holds it), through the bake's codec:

  q  int16 x 4   each place: east, height and south in sixteenths of a metre from the tile's origin (its centre, as for g and
                 p tiles), and its heading in 1/65536 of a turn (int16, so -32768 to 32767), the way the group faces
  k  uint8 x 4   each place: 0 bits 0-2 the group's size (1 to 4), bits 3-7 a seed for its poses; 1 its rank (0 to 255: the
                 place shows its group while rank / 256 is under its park's fill now); 2 its park, an index into the tile's
                 parks; 3 flags: bit 0 a rug, bit 1 lit (a lit path within 20 m), bit 2 within 40 m of a playground, bit 3 the
                 group faces the water (within 25 m), and sits side by side; bits 4-7 where a child may play: 0 nowhere,
                 or 1 + k for the way 2 pi k / 15 (east 0, a quarter turn north), along which 1.5 to 10 m from the place
                 stays in the park and crosses no road, water or building
  z  uint8 x 8   each park with a place in the tile: 0 residents' catchment and 1 workers', each as a link's volume byte
                 (2^(v/14) - 1 people); 2 kind (1 park); 3 bits 0-1 basis (BASES), bits 2-7 an index into rest.json's sources;
                 4-5 the people its places hold across every tile (uint16, little end first); 6-7 its area in hundreds of
                 square metres (uint16)
  u  uint32      each park's id: a 31-bit hash of its OpenStreetMap id, the same in every tile it reaches
  r  int16 x 4   the large lone trees the tile's places sit by (lone_trees), each: east and south in sixteenths of a metre
                 from the tile's origin (a tree may stand in the next tile), its crown's radius and its height, sixteenths
  w  uint16 x 2  each place: its two nearest large lone trees within a tree's reach (its crown's radius and 1.5 times its height), as
                 1 + an index into r, 0 for none; the page finds each tree's shade from the sun now (rest-plan.ts shadeOf)
  x  uint8       each place: 1 a spare place in a large lone tree's shade, 0 one of the park's places. A spare is not in the
                 people the park's places hold (z 4-5); the page fills it only while people seek the shade and it is in shade
                 now, with people from the park's places in the sun, as many either way. Its rank orders the spares alone.
                 Written where the tile has a spare; a tile holds no spare of a park none of whose places it holds

and in the head, `names`: each park's name or null. A tile with no place is not written. The letters p, a and i are not
used as sections (codec.py, ptile.py).

How many are at rest in park a now (the page works it out; rest.json holds what it needs):

  N(a) = K_res(a) * P_res[day](h') + K_job(a) * P_job(h) on a weekday, times the reading's walk.recreation

where K is the catchment (residents or workers whose park visits go to a, Huff's way: in proportion to the park's area and a
kernel of the straight distance, fitted to VISTA's trip lengths), P the people at rest in parks per resident (or worker) at
each quarter-hour of a kind of day from VISTA's trips to a park, each trip weighted by how much of its purpose is spent at rest
(REST), and h' the hour following daylight for residents (people-plan.ts sunHour, daylight 1), the clock for workers.
"""
import sys, os, json, gzip, math, time, pickle, argparse, hashlib, collections, csv
import numpy as np, shapely
from shapely import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import fwd, to_local, CITY_ID, S as BS, W as BW, N as BN, E as BE
import codec
from conform import tri

t0 = time.time()
def log(*a): print(f'[{time.time() - t0:6.1f}]', *a, flush=True)

TILE, Q = 1000, 16
BASES = ('representative', 'estimated', 'tied', 'observed')
# what part of the time spent in a park on each errand VISTA names is spent at rest (sitting, lying, standing about), rather
# than walking, running or playing: a guess, the model's weakest number (AT_REST_PLAN.md, "The model"); anything unnamed 0.5
REST = {'Other recreational (eg. exercise)': 0.2, 'Walked the dog': 0.3, 'Recreational (NEC)': 0.6, 'Accompanied someone': 0.7,
        'Social (NEC)': 0.9, 'Ate or drank': 1.0, 'Met/waited for someone': 0.9, 'Participated in sport': 0.2, 'Watched sport': 0.9,
        'Visited someone': 0.9, 'Someone picked-up or dropped-off': 0.3, 'Personal Business (NEC)': 0.5}
# a group's size: a guess, stated as one (rest.json carries it); the mean is 2.0
GROUPS = (0.35, 0.40, 0.15, 0.10)
HEADROOM = 1.6          # a park holds places for this many times its busiest typical quarter-hour
GAP = 5.0               # metres between places
# a large lone tree, whose shade people at rest seek on a warm day (Viveka, 12 December 2026; AT_REST_PLAN.md, "Shade"): at
# least BIG_H m tall, with no more than LONE_N other trees within LONE_R m, and not in a wood, scrub, heath or forest that
# OpenStreetMap maps. A tree alone on a lawn passes, and one in a row whose trees stand 7.5 m apart or more; one in a grove
# or a thicket does not (a grove of big crowns 12 m apart gives each tree four within 15 m). Of the trees 10 m or taller
# within 250 m of a park's middle, about half pass in the Domain and Hyde Park, a fifth in Fitzroy Gardens and a quarter at
# Bondi and Birrarung Marr. Its crown's radius is half the width the tree tile measures, where it does, as trees.ts draws
# it; else the one trees.ts draws on average, 0.37 of its height and at most 6.4 m.
BIG_H, LONE_R, LONE_N = 10.0, 15.0, 2
# whether people at rest seek the shade or the sun now (rest-plan.ts shadeWanted): the shade while the sun is UV_SUN degrees
# up or more, or the air is warmC or warmer (rest-climate.json; Klemm et al. 2017); the sun otherwise, and the open under an
# overcast sky (cloud cover OVERCAST or more, seven eighths); neither with the sun below the trees. UV_SUN is where the clear-sky UV index
# reaches 3 for a typical ozone column of 300 DU (McKenzie, NIWA, "Calculation of UVI for Smartphone Apps", 2026, Figure 2,
# read from the curve), the index at which Australia's sun protection times begin and the Cancer Council's five steps,
# shade among them, apply (cancer.org.au, "UV Index"). A place in shade is SHADE_ODDS times as likely to hold its group as
# one in the sun when people seek shade, and as much less when they seek the sun: a guess, stated as one. At four, with about
# one place in twenty in shade at 3 pm in Fitzroy Gardens, fewer than one in six of its people sat in shade on a 31 C day
SHADE_ODDS, UV_SUN, OVERCAST = 12.0, 35.0, 0.875
# a crown's shadow as the page casts it (rest-plan.ts CROWN): centred at this share of the tree's height, this share of the
# crown's radius wide and this share of the height deep each way; a place is in it within SHADE_IN of the ellipse
CROWN_AT, CROWN_R, CROWN_D, SHADE_IN = 0.8, 0.7, 0.25, 0.9
SHADE_GAP = 3.5         # metres between two places in a tree's shade: groups sit closer under a tree than on a lawn
# spare places in a large lone tree's shade, up to SPARE times a park's places, drawn evenly over the ground where the shade
# lies SPARE_SH or more of the warm hours (sun_ways): a park's places are about one and a half times its busiest hour's
# groups, and a tree's shadow at any one hour covers a tenth or so of the ground it sweeps over the warm hours, so without
# spares a hot afternoon found few places in shade (the Domain, 3 pm in December: none of 27). Drawn by the shade's weight
# instead, they gathered where the early afternoon's shadows overlap and none lay in the long shadows after 5 pm
SPARE, SPARE_SH = 3, 0.03
WOODS = {'natural=wood', 'natural=scrub', 'natural=heath', 'landuse=forest'}
REACH = 2.2             # metres a group spreads from its place (a ring of four, one lying feet out): kept off a path, a road or a bed
CIRCUITY = 1.3          # VISTA's distances are along the trip; the kernel's are straight
PARKS = {('leisure', 'park'), ('leisure', 'garden'), ('leisure', 'dog_park'), ('landuse', 'recreation_ground'), ('landuse', 'village_green')}
# what no one sits on, inside a park: (key, value) of an area, value None for any
OFF = {('leisure', 'pitch'), ('leisure', 'playground'), ('leisure', 'swimming_pool'), ('leisure', 'track'), ('leisure', 'sports_centre'),
       ('leisure', 'stadium'), ('leisure', 'golf_course'), ('leisure', 'water_park'), ('leisure', 'fitness_station'),
       ('landuse', 'flowerbed'), ('landuse', 'construction'), ('landuse', 'garages'), ('landuse', 'reservoir'), ('landuse', 'basin'),
       ('amenity', 'parking'), ('amenity', 'toilets'), ('amenity', 'shelter'), ('natural', 'wood'), ('natural', 'scrub'),
       ('natural', 'wetland'), ('natural', 'water'), ('natural', 'beach'), ('natural', 'sand'), ('natural', 'bare_rock'),
       ('natural', 'heath'), ('landuse', 'forest')}
# buildings and water come from Overture (the bake's own sources for them), roads from the bake's layers, paths from the p tiles
SEATS = {('amenity', 'bench'), ('leisure', 'picnic_table'), ('amenity', 'bbq'), ('amenity', 'shelter'), ('leisure', 'bleachers')}
ROAD_W = {0: 16, 1: 14, 2: 12, 3: 10, 4: 9, 5: 8, 6: 5}   # metres across a carriageway of each class (osm_extract.ROAD), kerb to kerb


def smooth(v, sd=2.0):
    """A day's 96 quarter-hours smoothed round the clock (a Gaussian of `sd` quarter-hours): the survey's trips are few."""
    k = np.exp(-0.5 * (np.minimum(np.arange(96), 96 - np.arange(96)) / sd) ** 2); k /= k.sum()
    return np.real(np.fft.ifft(np.fft.fft(v) * np.fft.fft(k)))


def h31(s):
    """A 31-bit hash of a string, the same in every run (the codec loses a uint32 delta of 2^31 or more: ptile.py)."""
    return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=4).digest(), 'little') & 0x7fffffff


def vcode(people): return int(min(255, max(0, round(14 * math.log2(1 + max(0.0, people))))))
def vpeople(code): return 2 ** (code / 14) - 1


# ------------------------------------------------------------------------------------------------------------ the sun
def sun_times(lat, lon, doy, tz):
    """Sunrise and sunset, local clock hours, for a day of the year (NOAA's approximation; a minute or two)."""
    g = 2 * math.pi / 365 * (doy - 1)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    la = math.radians(lat); ha = math.degrees(math.acos(math.cos(math.radians(90.833)) / (math.cos(la) * math.cos(dec)) - math.tan(la) * math.tan(dec)))
    noon = 720 - 4 * lon - eq + tz * 60
    return (noon - 4 * ha) / 60, (noon + 4 * ha) / 60


def sun_ways(lat, lon, tz, warm):
    """The ways to the sun (east, north, up) when people want shade, and how much each counts: on the middle day of each month,
    at each hour of the clock where the sun stands 20 degrees or more, weighed by the share of that hour in that month at
    26 C or warmer (warm, rest-climate.json's [month][hour] by the clock of time zone tz). The sun by Spencer's declination
    and equation of time."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    la, out, wt = math.radians(lat), [], []
    for m in range(12):
        day = datetime(2026, m + 1, 15, 12, tzinfo=ZoneInfo(tz)); off = day.utcoffset().total_seconds() / 3600
        g = 2 * math.pi * (day.timetuple().tm_yday - 1) / 365
        dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
               - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
        eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g)) / 60
        for h in range(24):
            w = warm[m][h] or 0.0
            if w <= 0: continue
            H = math.radians(15 * (h - off + lon / 15 + eot - 12))
            e, n = -math.cos(dec) * math.sin(H), math.cos(la) * math.sin(dec) - math.sin(la) * math.cos(dec) * math.cos(H)
            u = math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(H)
            if u >= math.sin(math.radians(20)): out.append((e, n, u)); wt.append(w)
    return np.array(out), np.array(wt)


def shade_share(P, T, R, H, suns, wt=None):
    """For each point P (east, north), the share of the sun's ways `suns` (weighed by wt) in which it is in the shadow of the
    tree at T of crown radius R and height H (one tree to a point; arrays alike), as the page casts it (rest-plan.ts shadeOf)."""
    if not len(P): return np.zeros(0)
    e, n, u = suns[:, 0][None], suns[:, 1][None], suns[:, 2][None]; hl = np.hypot(e, n); ax, an = e / hl, n / hl
    hc, r, c = (CROWN_AT * H)[:, None], (CROWN_R * R)[:, None], (CROWN_D * H)[:, None]
    dx = P[:, :1] - (T[:, :1] - e / u * hc); dn = P[:, 1:] - (T[:, 1:] - n / u * hc)
    along, across = dx * ax + dn * an, -dx * an + dn * ax; A = np.sqrt(r * r * u * u + c * c * (1 - u * u)) / u
    inside = (along / A) ** 2 + (across / r) ** 2 <= SHADE_IN ** 2
    return inside.mean(axis=1) if wt is None else inside @ wt / wt.sum()


def sun_hour(hour, sun):
    """people-plan.ts sunHour with daylight 1: the hour of a rhythm kept in daylight's terms (sunrise 6:30, sunset 18:30)."""
    a, b = sun; day = b - a
    if hour >= a and hour <= b: w = 6.5 + (hour - a) / day * 12
    elif hour > b: w = 18.5 + (hour - b) / (24 - day) * 12
    else: w = 18.5 + (hour + 24 - b) / (24 - day) * 12
    return w % 24


MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def melbourne_sun(month):
    """Sunrise and sunset in Melbourne in the middle of a month, on the clock VISTA's times are in (daylight saving from the
    first Sunday of October to the first Sunday of April)."""
    m = MONTHS.index(month); doy = [15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349][m]
    return sun_times(-37.814, 144.963, doy, 11 if m in (0, 1, 2, 9, 10, 11) else 10)


# ------------------------------------------------------------------------------------------------------- VISTA's parks
def vista(d):
    """From VISTA's trips to a park: people at rest in parks per resident (from anywhere but work) at each quarter-hour of a
    weekday, a Saturday and a Sunday, in daylight's hours; per worker (from work) on a weekday, by the clock; the children's
    shares; the distances; and what lies behind each."""
    years = ('2022_2023', '2023_2024', '2024_2025'); month, who, day, pw, workers = {}, {}, {}, collections.defaultdict(float), 0.0
    for y in years:
        for r in csv.DictReader(open(f'{d}/household_vista_{y}.csv')): month[r['hhid']] = r['travmonth']
        for r in csv.DictReader(open(f'{d}/person_vista_{y}.csv')):
            w = float(r['perspoststratweight'] or 0); w = w if w == w else 0.0
            dw = r['travdow']; k = 'saturday' if dw == 'Saturday' else 'sunday' if dw == 'Sunday' else 'weekday'
            a = r['agegroup']; who[r['persid']] = 'under5' if a.startswith('0->') else 'school' if a.startswith(('5->', '10->')) else 'adult'
            day[r['persid']] = k; pw[k] += w
            if k == 'weekday' and r['anywork'] == 'Yes': workers += w
    res = {k: np.zeros(96) for k in ('weekday', 'saturday', 'sunday')}; job = np.zeros(96)
    n = collections.Counter(); dist = []; jdist = []; kids = collections.defaultdict(lambda: collections.defaultdict(float))
    for y in years:
        for r in csv.DictReader(open(f'{d}/trips_vista_{y}.csv')):
            if not (r['destplace1'] == 'Outdoor feature' and r['destplace2'] == 'Park'): continue
            p = r['persid']; k = day.get(p)
            try: a = int(r['arrtime']); du = int(r['duration']); w = float(r['trippoststratweight'] or 0)
            except ValueError: continue
            if k is None or not (0 < du <= 720) or w != w or w <= 0: continue
            rest = REST.get(r['destpurp2'], 0.5); work = r['origpurp1'] == 'Work Related' and k == 'weekday'
            try: (jdist if work else dist).append((float(r['cumdist']), w))
            except ValueError: pass
            sun = melbourne_sun(month.get(r['hhid'], 'March'))
            # the stay, a quarter-hour at a time, onto the rhythm's own hours
            for q in range(a // 15, (a + du - 1) // 15 + 1):
                lo, hi = max(a, q * 15), min(a + du, q * 15 + 15)
                if hi <= lo: continue
                f = (hi - lo) / 15 * w * rest; clock = (q * 15 + 7.5) / 60 % 24
                if work: job[int(clock * 4) % 96] += f
                else: res[k][int(sun_hour(clock, sun) * 4) % 96] += f
                band = 'free' if k != 'weekday' else 'school' if 9 <= clock < 15 else 'after' if 15.5 <= clock < 18 else None
                if band: kids[band][who.get(p, 'adult')] += f
            n['work' if work else k] += 1
    out ={'residents': {k: (smooth(v) / pw[k]).clip(0) for k, v in res.items()}, 'workers': (smooth(job) / workers).clip(0)}
    def q(L, fs=(0.25, 0.5, 0.75, 0.9)):
        L = sorted(L); t = sum(w for _, w in L); c = 0; r = {}
        for x, w in L:
            c += w
            for f in fs:
                if f not in r and c >= f * t: r[f] = x
        return r
    shares = {b: {g: v[g] / sum(v.values()) for g in ('under5', 'school')} for b, v in kids.items()}
    return out, {'trips': dict(n), 'dist': q(dist), 'jobDist': q(jdist), 'children': shares}


# ------------------------------------------------------------------------------------------------ the parks, from OSM
def extract(pbf):
    """Parks (id, name, polygon), the areas no one sits on (what, polygon) and the seats (x, n, what), from the bake's extract."""
    import osmium
    from shapely import wkb
    fab = osmium.geom.WKBFactory(); keys = sorted({k for k, _ in PARKS | OFF | SEATS})
    parks, off, seats = [], [], []
    inb = lambda lon, lat: BW - 0.01 < lon < BE + 0.01 and BS - 0.01 < lat < BN + 0.01
    fp = osmium.FileProcessor(pbf).with_locations().with_areas(osmium.filter.KeyFilter(*keys)).with_filter(osmium.filter.KeyFilter(*keys))
    for o in fp:
        t = o.tags
        if o.is_node():
            what = next((f'{k}={v}' for k, v in SEATS if t.get(k) == v), None)
            if what and inb(o.location.lon, o.location.lat):
                x, y = fwd(o.location.lon, o.location.lat); seats.append((float(x), float(y), what))
            continue
        if not o.is_area(): continue
        park = any(t.get(k) == v for k, v in PARKS); bad = next((f'{k}={t.get(k)}' for k, v in OFF if t.get(k) == v), None)
        if not (park or bad): continue
        try: g = wkb.loads(fab.create_multipolygon(o), hex=True)
        except Exception: continue
        b = g.bounds
        if b[2] < BW - 0.01 or b[0] > BE + 0.01 or b[3] < BS - 0.01 or b[1] > BN + 0.01: continue
        g = to_local(g); g = g if g.is_valid else g.buffer(0)
        if g.is_empty: continue
        oid = ('w' if o.from_way() else 'r') + str(o.orig_id())
        if park and t.get('access') not in ('private', 'no'): parks.append((oid, t.get('name'), g))
        elif bad: off.append((bad, g))
    return parks, off, seats


def one_each(parks):
    """One park where two overlap: a park lying 70% or more inside a larger one belongs to it; otherwise the larger's part is
    cut out of the smaller. Parks under 150 m^2 are dropped."""
    parks = sorted([p for p in parks if p[2].area >= 150], key=lambda p: -p[2].area)
    tr = STRtree([p[2] for p in parks]); kept = [None] * len(parks)
    for i, (oid, name, g) in enumerate(parks):
        big = [kept[j] for j in tr.query(g, predicate='intersects') if j < i and kept[j] is not None]
        if big:
            u = shapely.union_all(big); ov = g.intersection(u).area
            if ov > 0.7 * g.area: continue
            if ov > 0: g = g.difference(u)
        if g.area >= 150: kept[i] = g
    return [(p[0], p[1], g) for p, g in zip(parks, kept) if g is not None]


def near_parks(geoms, park_tree, d=0.0):
    """Those of `geoms` that touch a park (or come within d metres of one)."""
    if not len(geoms): return []
    G = np.array(geoms, dtype=object)
    hit = park_tree.query(G, predicate='dwithin', distance=d) if d else park_tree.query(G, predicate='intersects')
    return list(G[np.unique(hit[0])])


def overture(geo, kind, park_tree):
    """Overture's buildings or water touching a park, as polygons in the local frame (the bake's own sources for both)."""
    import duckdb
    w = "where subtype not in ('physical')" if kind == 'water' else ''
    rows = duckdb.connect().execute(f"select wkb from '{geo}/overture/{kind}.parquet' {w}").fetchall()
    g = to_local(shapely.from_wkb([bytes(r[0]) for r in rows])); g = np.where(shapely.is_valid(g), g, shapely.make_valid(g))
    return near_parks(list(g), park_tree)


# ----------------------------------------------------------------------------------------------------- the catchments
def raster(parks, grid, fine=20):
    """Each park's square metres in each cell of the trip ends' grid, from a 20 m raster: (cell, park, m^2) rows, and the
    total park area in each cell (rows south to north, as the grid's)."""
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    c, x0, n0, W, H = grid['cell'], grid['x0'], grid['n0'], grid['w'], grid['h']; k = int(c // fine)
    T = Affine(fine, 0, x0, 0, fine, n0)
    r = rasterize([(p[2], i + 1) for i, p in enumerate(parks)], out_shape=(H * k, W * k), transform=T, dtype='int32')
    rr, cc = np.nonzero(r); pi = r[rr, cc] - 1; cell = (rr // k) * W + cc // k
    u, cnt = np.unique(cell.astype('i8') * len(parks) + pi, return_counts=True)
    trip = np.column_stack([u // len(parks), u % len(parks), cnt * fine * fine])
    M = np.zeros(H * W); np.add.at(M, trip[:, 0], trip[:, 2])
    return trip, M.reshape(H, W)


def kernel(cell, d0, g, reach):
    """(1 + d / d0)^-g out to `reach` metres, centred, on a grid of `cell` metres."""
    r = int(reach // cell); y, x = np.mgrid[-r:r + 1, -r:r + 1]; d = np.hypot(x, y) * cell
    return np.where(d <= reach, (1 + d / d0) ** -g, 0.0)


def implied(R, M, K, cell, at):
    """The share of visits the kernel K sends no farther (straight) than each distance in `at`."""
    from scipy.signal import fftconvolve
    D = fftconvolve(M, K, mode='same'); ok = D > 1e-6 * D.max(); r = K.shape[0] // 2; y, x = np.mgrid[-r:r + 1, -r:r + 1]; d = np.hypot(x, y) * cell
    return [float((R[ok] * fftconvolve(M, np.where(d <= a, K, 0.0), mode='same')[ok] / D[ok]).sum() / R[ok].sum()) for a in at]


def coarse(A):
    H, W = A.shape; A = np.pad(A, ((0, H % 2), (0, W % 2))); return A.reshape(A.shape[0] // 2, 2, A.shape[1] // 2, 2).sum((1, 3))


def fit_kernel(R, M, cell, target):
    """d0 and g of the kernel that sends visits as far as VISTA says they go: its quartiles and ninth decile, made straight."""
    at = [target[f] * 1000 / CIRCUITY for f in (0.25, 0.5, 0.75, 0.9)]; want = np.array([0.25, 0.5, 0.75, 0.9]); best = None
    Rc, Mc = coarse(R), coarse(M)
    for d0 in (50, 100, 200, 400, 700, 1000, 1500, 2500):
        for g in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.5, 6.0):
            got = np.array(implied(Rc, Mc, kernel(cell * 2, d0, g, 30000), cell * 2, at)); e = float(((got - want) ** 2).sum())
            if best is None or e < best[0]: best = (e, d0, g, got.tolist())
    return {'d0': best[1], 'g': best[2], 'reach': 30000, 'at': [round(v) for v in at], 'shares': [round(v, 3) for v in best[3]], 'error': round(best[0], 5)}


def catchments(trip, R, M, K, n):
    """Each park's catchment: the sum over its cells of its area there times ((R / D) ⊛ K) there, where D = M ⊛ K."""
    from scipy.signal import fftconvolve
    D = fftconvolve(M, K, mode='same'); A = np.where(D > 1e-6 * D.max(), R / np.maximum(D, 1e-12), 0.0)
    C = np.maximum(fftconvolve(A, K, mode='same'), 0).reshape(-1)
    out = np.zeros(n); np.add.at(out, trip[:, 1], trip[:, 2] * C[trip[:, 0]]); return out


# --------------------------------------------------------------------------------------------------------- the places
def height_grid(city, meta):
    """The ground's heights as the bake draws them, metres, rows south to north (bake.py HG)."""
    b = gzip.open(f'{city}/height.bin.gz').read(); gh, gw = meta['gh'], meta['gw']
    if b[:4] != b'LBH2': return np.frombuffer(b, '<i2').reshape(gh, gw).astype('f4') / Q
    n = gh * gw; z = np.frombuffer(b, 'u1', n, 4).astype('i8') | (np.frombuffer(b, 'u1', n, 4 + n).astype('i8') << 8)
    d = (np.cumsum((z >> 1) ^ -(z & 1)) & 0xffff).astype('u2').view('i2').astype('i4').reshape(gh, gw)
    return np.cumsum(d, axis=1).astype('f4') / Q


def p_links(city, tiles, park_tree):
    """The links of the p tiles named that come within 20 m of a park, as shapely lines in the map's frame (east, north), with
    each one's width in metres (1.5 where unknown) and whether it is lit; none in a tunnel. Read from the sections whole."""
    import ptile
    L, W, LIT = [], [], []
    for tx, ty in tiles:
        p = f'{city}/p/{tx}_{ty}.bin.gz'
        if not os.path.exists(p): continue
        _, s = ptile.read(p); v, n, d = s['v'].astype('f8'), s['n'].astype('i8'), s['d']
        ox, on = tx * TILE + 500, ty * TILE + 500
        xy = np.column_stack([ox + v[:, 0] / Q, on - v[:, 2] / Q]); idx = np.repeat(np.arange(len(n)), n)
        ln = shapely.linestrings(xy, indices=idx); k = np.unique(park_tree.query(ln, predicate='dwithin', distance=20.0)[0])
        k = k[(d[k, 1] >> 6 & 1) == 0]
        L.append(ln[k]); W.append(np.where(d[k, 4] > 0, d[k, 4] / 4, 1.5)); LIT.append((d[k, 1] >> 3 & 1) == 1)
    if not L: return np.zeros(0, object), np.zeros(0), np.zeros(0, bool)
    return np.concatenate(L), np.concatenate(W), np.concatenate(LIT)


def t_trees(city, tiles, crowns=False):
    """The baked trees of the tiles named: places (east, north) and heights in metres, and with `crowns` their crowns' widths
    in metres where the tile measures them (its c section, half-metres), 0 where not."""
    from compare_city import decode
    P, H, C = [], [], []
    for tx, ty in tiles:
        p = f'{city}/t/{tx}_{ty}.bin.gz'
        if not os.path.exists(p): continue
        _, s = decode(open(p, 'rb').read()); t = s['t'].astype('f8'); ox, on = tx * TILE + 500, ty * TILE + 500
        P.append(np.column_stack([ox + t[:, 0] / Q, on - t[:, 2] / Q])); H.append(t[:, 3] / 10)
        C.append(s['c'].astype('f8').reshape(-1)[:len(t)] * 0.5 if 'c' in s else np.zeros(len(t)))
    out = (np.concatenate(P), np.concatenate(H), np.concatenate(C)) if P else (np.zeros((0, 2)), np.zeros(0), np.zeros(0))
    return out if crowns else out[:2]


def lone_trees(TP, TH, woods, TC=None):
    """The large lone trees among the baked trees TP (east, north) of heights TH and measured crowns' widths TC (0 for none),
    outside the woods (an STRtree or None): their places, crowns' radii and heights."""
    from scipy.spatial import cKDTree
    big = np.flatnonzero(TH >= BIG_H)
    if not len(big): return np.zeros((0, 2)), np.zeros(0), np.zeros(0)
    n = np.array([len(x) - 1 for x in cKDTree(TP).query_ball_point(TP[big], LONE_R)]); ok = n <= LONE_N
    if woods is not None: ok[woods.query(shapely.points(TP[big]), predicate='intersects')[0]] = False
    sel = big[ok]; R = np.minimum(TH[sel] * 0.37, 6.4)
    if TC is not None: R = np.where(TC[sel] > 0, TC[sel] / 2, R)   # a measured crown, as trees.ts draws it
    return TP[sel], R, TH[sel]


def place(g, need, rng, env, spares=None):
    """Up to `need` places in park g, best first: candidates in the park off everything no one sits on, each weighted by what
    draws people (a large lone tree's shade, a seat, the water, a path a few metres off), drawn in the order of those weights with
    chance (Efraimidis and Spirakis's keys) and kept at least GAP apart. Returns [(x, n, heading, size, flags)], the flags as
    the k section's byte 3. Given a list `spares`, adds to it up to SPARE * need spare places in a large lone tree's shade,
    drawn evenly among the rest where the shade lies SPARE_SH or more of the warm hours; their draws are env['rng_spare']'s,
    so the places are as they would be without them."""
    x0, n0, x1, n1 = g.bounds; m = int(min(max(10 * need, 60), g.area / 3, 30000))
    shapely.prepare(g); P = np.zeros((0, 2))
    for _ in range(8):
        c = rng.uniform((x0, n0), (x1, n1), (max(m, 64) * 2, 2)); P = np.concatenate([P, c[shapely.contains_xy(g, c[:, 0], c[:, 1])]])
        if len(P) >= m: break
    P = P[:m]
    big = env.get('big')
    if big is not None:   # more to choose from round each large lone tree in the park, where its shade falls
        near = big.query_ball_point([(x0 + x1) / 2, (n0 + n1) / 2], math.hypot(x1 - x0, n1 - n0) / 2 + 20)
        if near:
            near = np.array(near); near = rng.choice(near, 2000, replace=False) if len(near) > 2000 else near
            R, H = env['bigR'][near], env['bigH'][near]; k = 24
            a = rng.uniform(0, 2 * math.pi, (len(near), k)); d = np.sqrt(rng.random((len(near), k))) * (R + 1.2 * H)[:, None]
            c = (env['bigP'][near][:, None, :] + np.stack([np.cos(a) * d, np.sin(a) * d], -1)).reshape(-1, 2)
            P = np.concatenate([P, c[shapely.contains_xy(g, c[:, 0], c[:, 1])]])
    if not len(P): return []
    pts = shapely.points(P); bad = np.zeros(len(P), bool)
    if env['off'] is not None:   # by the boxes, then each area prepared (a wood's outline can have thousands of corners)
        i, j = env['off'].query(pts)
        if len(i): bad[i[shapely.intersects(env['off'].geometries[j], pts[i])]] = True
    if env['links'] is not None: bad[env['links'].query(pts, predicate='intersects')[0]] = True
    if env['trees'] is not None: bad |= env['trees'].query(P, k=1)[0] < 0.9
    bad |= env['slope'](P[:, 0], P[:, 1]) > 0.3
    P, pts = P[~bad], pts[~bad]
    if not len(P): return []
    w = np.ones(len(P)); fl = np.zeros(len(P), 'u1'); sh = np.zeros(len(P))
    # a large lone tree's shade draws people on a warm day, and the shade goes round the tree with the sun: places where it
    # falls in the warm hours (sun_ways), the more the longer it lies there; the page chooses among them by the sun now
    # (rest-plan.ts). A lawn in the sun is full on a mild day, and the map is seen from above
    if big is not None:
        d, j = big.query(P, k=1); ok = d < env['bigR'][j] + 1.5 * env['bigH'][j]
        sh[ok] = shade_share(P[ok], env['bigP'][j[ok]], env['bigR'][j[ok]], env['bigH'][j[ok]], *env['suns'])
        # the shade sweeps a band on the side away from the sun, and few spots in it are in shade for more than a third of
        # the warm hours: so many places there, most of them empty at any one hour, as under a real tree
        w += 25.0 * sh
    if env['seats'] is not None: w += 1.0 * (env['seats'].query(P, k=1)[0] < 8)
    near = lambda tree, dist: np.isin(np.arange(len(P)), tree.query(pts, predicate='dwithin', distance=dist)[0]) if tree is not None else np.zeros(len(P), bool)
    fam = near(env['play'], 40.0); w += 0.3 * fam; fl |= np.where(fam, 4, 0).astype('u1')
    fl |= np.where(near(env['lit'], 20.0), 2, 0).astype('u1'); w += 0.6 * near(env['paths'], 12.0)
    dw = np.full(len(P), np.inf)
    if env['water'] is not None:   # the distance only where it is under 25 m, the one that counts (the water is prepared)
        cl = shapely.dwithin(env['water'], pts, 25.0)   # the prepared one first, as shapely uses it
        if cl.any(): dw[cl] = shapely.distance(pts[cl], env['water'])
        w += 0.8 * ((dw > 2) & (dw < 25))
    order = np.argsort(-(rng.random(len(P)) ** (1 / w))); grid, keep, spare, at = {}, [], [], 0
    gap2 = lambda q, k: SHADE_GAP ** 2 if sh[q] > 0.1 and sh[k] > 0.1 else GAP * GAP
    def fits(k):
        cx, cy = int(P[k, 0] // GAP), int(P[k, 1] // GAP)
        if any((P[q, 0] - P[k, 0]) ** 2 + (P[q, 1] - P[k, 1]) ** 2 < gap2(q, k) for ax in (-1, 0, 1) for ay in (-1, 0, 1) for q in grid.get((cx + ax, cy + ay), ())): return False
        grid.setdefault((cx, cy), []).append(k); return True
    for at, k in enumerate(order):
        if fits(k): keep.append(k)
        if len(keep) >= need: break
    if spares is not None and big is not None:
        for k in env['rng_spare'].permutation(order[at + 1:][sh[order[at + 1:]] >= SPARE_SH]):
            if len(spare) >= SPARE * need: break
            if fits(k): spare.append(k)

    def groups(C, rng, play_rng):
        size = rng.choice(4, len(C), p=GROUPS) + 1; head = rng.uniform(-math.pi, math.pi, len(C))
        wet = dw[C] < 25   # a group within 25 m of the water faces it
        if wet.any():
            e = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(pts[C][wet], env['water']), 1))
            head[wet] = np.arctan2(e[:, 1] - P[C][wet][:, 1], e[:, 0] - P[C][wet][:, 0])
        rug = (size >= 2) & (rng.random(len(C)) < 0.35); play = play_ways(g, P[C], env.get('barrier'), play_rng)
        return [(float(P[k, 0]), float(P[k, 1]), float(head[j]), int(size[j]), int(fl[k]) | (1 if rug[j] else 0) | (8 if wet[j] else 0) | (int(play[j]) << 4))
                for j, k in enumerate(C)]
    if spare: spares += groups(np.array(spare), env['rng_spare'], env['rng_spare'])
    return groups(np.array(keep), rng, env.get('rng_play', rng))


WAYS, PLAY = 15, (1.5, 10.0)   # the ways a child may go from the group, and how near and far (a toddler 1.5 to 3 m, a child playing 4 to 10)


def play_ways(g, P, barrier, rng):
    """For each place in P, a way a child may go from the group and still be in sight of it (the orchestrating session, 12
    December 2026: not across a road or water): 1 + k for the way 2 pi k / WAYS, chosen at random among those along which
    the line from the place to PLAY[1] m crosses no road, water or building and the stretch from PLAY[0] m stays in the park;
    0 where none does."""
    if not len(P): return np.zeros(0, 'u1')
    th = 2 * math.pi * np.arange(WAYS) / WAYS; d = np.stack([np.cos(th), np.sin(th)], 1)
    ok = np.ones((len(P), WAYS), bool)
    for r in np.linspace(PLAY[0], PLAY[1], 6):   # in the park, every 1.7 m from 1.5 to 10
        q = P[:, None, :] + r * d[None]; ok &= shapely.contains_xy(g, q[..., 0], q[..., 1])
    if barrier is not None:
        segs = shapely.linestrings(np.stack([np.broadcast_to(P[:, None, :], (len(P), WAYS, 2)), P[:, None, :] + PLAY[1] * d[None]], 2).reshape(-1, 2, 2))
        hit = barrier.query(segs, predicate='intersects')[0]; ok.flat[hit] = False
    pick = np.argmax(np.where(ok, rng.random(ok.shape), -1.0), 1)
    return np.where(ok.any(1), pick + 1, 0).astype('u1')


def parameters(city):
    """rest.json's `parameters`: for each value the page reads, its basis (BASES, or assumed for a guess no source supports,
    or decision for Viveka's), its source and why. VISTA is Victoria's survey: Melbourne's values from it are estimated,
    Sydney's borrowed and representative, the way Sydney's bell times are."""
    own = city == 'melbourne'
    vista = {'basis': 'estimated' if own else 'representative', 'source': 'vista', 'borrowed': not own}
    why = {} if own else {'why': "VISTA is Victoria's survey; no survey of Sydney's trips to parks by the quarter-hour and by age has been found open to use, so Sydney takes Melbourne's, as it takes its bell times"}
    return {
        'rhythms': {**vista, **why},
        'children': {**vista, **why, 'except': {'school.school': {'basis': 'decision', 'value': 0.02, 'why': "Viveka's 'a few' (12 December 2026): VISTA gives the month and not the date, so it cannot tell a school day in term from a holiday"}}},
        'kernel': {**vista, **why, 'fit': "the residents' and workers' distances to a park in VISTA"},
        'groups': {'basis': 'assumed', 'why': 'a guess at how many sit together, no source counts it; the mean is 2.0'},
        'headroom': {'basis': 'assumed', 'why': "places for this many times a park's busiest typical quarter-hour, so that a busy day has room"},
        'gap': {'basis': 'assumed', 'why': 'the least distance between two groups'},
        'shade': {'basis': 'decision', 'why': "Viveka (12 December 2026): on hot days, three seasons of four in Australia, people sit in a large tree's shade, though not in a forest",
                  'warmC': {'basis': 'estimated', 'source': 'Klemm, Van Hove, Lenzholzer and Kramer 2017, Urban Forestry & Urban Greening 21: 134-145 (reprinted in Klemm 2018, doi:10.18174/453958, chapter 3)', 'why': 'resting park visitors prefer the sun below 26 C and the shade above (11,048 visitors, two Dutch parks, July 2013)'},
                  'sunUp': {'basis': 'estimated', 'source': 'McKenzie, NIWA, Calculation of UVI for Smartphone Apps (2026), Figure 2; Cancer Council Australia, UV Index', 'why': 'the clear-sky UV index reaches 3 at about 35 degrees for 300 DU of ozone, read from the figure; at 3 or above Australians are told to protect their skin, shade among the five steps'},
                  'warm': {'basis': 'estimated', 'source': 'open-meteo-era5', 'why': "the share of hours at or over warmC at the city's centre, 2016 to 2025"},
                  'odds': {'basis': 'assumed', 'why': 'how much likelier a place in shade is to hold its group than one in the sun: a guess'},
                  'overcast': {'basis': 'assumed', 'why': "seven eighths of the sky: no shadow to sit in, and the UV index about halved (McKenzie, NIWA); on a cool or overcast day people take the sun (the orchestrator's reading of Viveka's rule)"}},
    }


def version(C, old):
    """A new version for meta.json: the city's version before this step, hashed with the s tiles and rest.json. A page that
    has the city's files cached by the old version fetches the new; a run that writes the same files gives the same version."""
    import glob
    H = hashlib.sha256(str(old).encode())
    for f in sorted(glob.glob(f'{C}/s/*.gz')) + [f'{C}/rest.json']: H.update(open(f, 'rb').read())
    return H.hexdigest()[:10]


def main():
    global HEADROOM
    ap = argparse.ArgumentParser(); ap.add_argument('geo'); ap.add_argument('city'); ap.add_argument('ends'); ap.add_argument('vista')
    ap.add_argument('--box', action='append'); ap.add_argument('--cache'); ap.add_argument('--kernel', help='a residents\' kernel to use, as JSON (Sydney borrows Melbourne\'s)')
    ap.add_argument('--headroom', type=float, help=f'places for this many times a park\'s busiest typical quarter-hour (default {HEADROOM}); more only to look at a fuller park'); a = ap.parse_args()
    HEADROOM = a.headroom or HEADROOM
    meta = json.load(open(f'{a.city}/meta.json')); grid = json.load(open(f'{a.ends}/grid.json'))
    cache = a.cache or f'{a.geo}/rest'; os.makedirs(cache, exist_ok=True)

    # the survey
    rhythm, rec = vista(a.vista)
    log('VISTA', rec['trips'], 'at rest at the peak per 1,000 residents', {k: round(float(v.max()) * 1000, 2) for k, v in rhythm['residents'].items()},
        'per 1,000 workers', round(float(rhythm['workers'].max()) * 1000, 3), 'distances', rec['dist'], rec['jobDist'], 'children', rec['children'])

    # the parks
    pk = f'{cache}/osm.pkl'
    if os.path.exists(pk) and os.path.getmtime(pk) > os.path.getmtime(f'{a.geo}/osm/city.osm.pbf'): parks, off, seats = pickle.load(open(pk, 'rb'))
    else: parks, off, seats = extract(f'{a.geo}/osm/city.osm.pbf'); pickle.dump((parks, off, seats), open(pk, 'wb'), protocol=5)
    log('parks', len(parks), 'areas no one sits on', len(off), 'seats', len(seats))
    parks = one_each(parks); log('parks kept', len(parks), 'km²', round(sum(p[2].area for p in parks) / 1e6, 1))

    # the catchments
    R = np.load(f'{a.ends}/residents.npy').astype('f8'); J = np.load(f'{a.ends}/jobs.npy').astype('f8'); cell = grid['cell']
    trip, M = raster(parks, grid)
    kres = json.loads(a.kernel) if a.kernel else fit_kernel(R, M, cell, rec['dist'])
    jd = rec['jobDist'].get(0.5, 0.6) * 1000 / CIRCUITY; kjob = {'d0': round(jd), 'g': 4.0, 'reach': 3000}
    log('kernel, residents', kres, 'workers', kjob)
    Kr = catchments(trip, R, M, kernel(cell, kres['d0'], kres['g'], kres['reach']), len(parks))
    Kj = catchments(trip, J, M, kernel(cell, kjob['d0'], kjob['g'], kjob['reach']), len(parks))
    log('catchments: residents', round(Kr.sum()), 'of', round(R.sum()), 'workers', round(Kj.sum()), 'of', round(J.sum()))
    pr = np.max([rhythm['residents'][k] for k in rhythm['residents']], axis=0).max(); pj = rhythm['workers'].max()
    peak = Kr * pr + Kj * pj
    log('people at rest at the peaks, summed over parks', round(peak.sum()))

    # which parks get places, and how many
    sel = list(range(len(parks)))
    if a.box:
        B = []
        for b in a.box:
            s_, w_, n_, e_ = (float(v) for v in b.split(',')); (bx0, bn0), (bx1, bn1) = [tuple(float(v) for v in fwd(lo, la)) for lo, la in ((w_, s_), (e_, n_))]
            B.append(shapely.box(bx0, bn0, bx1, bn1))
        B = shapely.union_all(B); sel = [i for i in sel if parks[i][2].intersects(B)]
    want = {i: int(math.ceil(peak[i] * HEADROOM / 2.0)) for i in sel}
    want = {i: (max(v, 1) if parks[i][2].area >= 400 else v) for i, v in want.items() if v > 0 or parks[i][2].area >= 400}
    log('parks with places', len(want), 'places wanted', sum(want.values()))

    # what keeps people off, near those parks
    park_tree = STRtree([parks[i][2] for i in want]); HG = height_grid(a.city, meta)
    ground = lambda x, n: tri(HG, meta['cell'], meta['gx0'], meta['gn0'], x, n)
    slope = lambda x, n: np.maximum(np.abs(ground(x + 2, n) - ground(x - 2, n)), np.abs(ground(x, n + 2) - ground(x, n - 2))) / 4
    offg = near_parks([g for _, g in off], park_tree); blds = overture(a.geo, 'building', park_tree); wat = overture(a.geo, 'water', park_tree)
    L = pickle.load(open(f'{a.geo}/osm/layers.pkl', 'rb'))
    rds = [(r[0], r[1]) for r in L['road'] if r[1] in ROAD_W and not r[4]]; del L
    near_r = park_tree.query(np.array([g for g, _ in rds], dtype=object), predicate='dwithin', distance=12.0)[0]
    roads = [rds[k][0].buffer(ROAD_W[rds[k][1]] / 2 + REACH) for k in np.unique(near_r)]
    OFF_ = [g.buffer(REACH) for g in offg + blds + wat] + roads; play = [g for k, g in off if k == 'leisure=playground']
    # what a child at play does not cross: the roads as wide as they are, the water and the buildings
    BAR = [rds[k][0].buffer(ROAD_W[rds[k][1]] / 2 + 0.5) for k in np.unique(near_r)] + list(wat) + list(blds)
    water = shapely.union_all(wat) if wat else None
    if water is not None: shapely.prepare(water)
    tiles = sorted({(tx, ty) for i in want for tx in range(int(parks[i][2].bounds[0] // TILE), int(parks[i][2].bounds[2] // TILE) + 1)
                    for ty in range(int(parks[i][2].bounds[1] // TILE), int(parks[i][2].bounds[3] // TILE) + 1)})
    PL, PW, PLIT = p_links(a.city, tiles, park_tree)
    TP, TH, TC = t_trees(a.city, tiles, crowns=True)
    from scipy.spatial import cKDTree
    woods = near_parks([g for k, g in off if k in WOODS], park_tree); BP, BR, BH = lone_trees(TP, TH, STRtree(woods) if woods else None, TC)
    # a path is drawn at least 3 m wide where its width is unknown or narrower (the ground's paths are drawn wider than mapped)
    if OFF_: shapely.prepare(np.array(OFF_, dtype=object))
    shared = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')   # when people want shade, by the clock
    warm = json.load(open(f'{shared}/movement/{CITY_ID}/rest-climate.json'))['warm']; city_tz = json.load(open(f'{shared}/cities/{CITY_ID}.json'))['timeZone']
    env = {'off': STRtree(OFF_) if OFF_ else None, 'links': STRtree(shapely.buffer(PL, np.maximum(PW, 3.0) / 2 + REACH)) if len(PL) else None,
           'paths': STRtree(PL) if len(PL) else None, 'lit': STRtree(PL[PLIT]) if PLIT.any() else None,
           'trees': cKDTree(TP) if len(TP) else None, 'crowns': np.minimum(TH * 0.37, 6.4),
           'seats': cKDTree(np.array([(x, y) for x, y, _ in seats])) if seats else None, 'play': STRtree(play) if play else None,
           'water': water, 'slope': slope, 'barrier': STRtree(BAR) if BAR else None,
           'rng_play': np.random.default_rng(13),   # its own draws, so the places are where they were without it
           'rng_spare': np.random.default_rng(17),  # and the spares theirs
           'big': cKDTree(BP) if len(BP) else None, 'bigP': BP, 'bigR': BR, 'bigH': BH, 'suns': sun_ways(meta['lat0'], meta['lon0'], city_tz, warm)}
    log('large lone trees', len(BP), 'of', int((TH >= BIG_H).sum()), 'as tall; woods', len(woods))
    log('off: areas', len(offg), 'buildings', len(blds), 'water', len(wat), 'roads', len(roads), '; links', len(PL), 'lit', int(PLIT.sum()), '; trees', len(TP), '; tiles', len(tiles))
    rng = np.random.default_rng(7); placed, spared = {}, {}
    for c, (i, need) in enumerate(sorted(want.items())):
        sp = []; pl = place(parks[i][2], need, rng, env, sp)
        if pl: placed[i] = pl; spared[i] = sp
        if c % 2000 == 0: log('placing', c, '/', len(want))
    log('placed', sum(len(v) for v in placed.values()), 'places in', len(placed), 'parks, for', sum(g for v in placed.values() for *_, g, _ in v), 'people;',
        sum(len(v) for v in spared.values()), 'spare in the shade')

    # each place's two nearest large lone trees within a tree's reach: its crown's radius and one and a half times its
    # height, about as far as the crown's shade falls with the sun 28 degrees up (rest-plan.ts shadeOf, CROWN)
    refs = {}
    if len(BP):
        reach = float((BR + 1.5 * BH).max()); last = len(BP) - 1
        for i, pl in placed.items():
            pl = pl + spared.get(i, [])
            d, j = env['big'].query(np.array([(x, n) for x, n, *_ in pl]), k=2, distance_upper_bound=reach); jj = np.minimum(j, last)
            refs[i] = np.where((j <= last) & (d <= BR[jj] + 1.5 * BH[jj]), j, -1)
    log('places by a large lone tree', sum(int((v[:len(placed[i]), 0] >= 0).sum()) for i, v in refs.items()), 'of', sum(len(v) for v in placed.values()))

    # the s tiles
    basis = BASES.index('estimated' if CITY_ID == 'melbourne' else 'representative') | ((0 if CITY_ID == 'melbourne' else 1) << 2)
    by_tile = collections.defaultdict(list)
    for i, pl in placed.items():
        cap, sp = min(65535, sum(g for *_, g, _ in pl)), spared.get(i, [])   # the people its places hold: the spares are not in it
        for r, (x, n, hd, g, fl) in enumerate(pl + sp):
            rank, of, spare = (r, len(pl), 0) if r < len(pl) else (r - len(pl), len(sp), 1)   # the spares ranked among themselves
            by_tile[(int(math.floor(x / TILE)), int(math.floor(n / TILE)))].append((i, rank, of, cap, x, n, hd, g, fl, tuple(int(t) for t in refs[i][r]) if i in refs else (-1, -1), spare))
    import shutil; shutil.rmtree(f'{a.city}/s', ignore_errors=True)   # the s tiles are this step's alone: none left from a run before
    os.makedirs(f'{a.city}/s', exist_ok=True); written = []; seed = np.random.default_rng(11)
    dead = 0
    for (tx, ty), rows in sorted(by_tile.items()):
        mains = {r[0] for r in rows if not r[10]}; n0 = len(rows); rows = [r for r in rows if not r[10] or r[0] in mains]
        dead += n0 - len(rows)   # a spare in a tile with none of its park's places: the page would never fill it
        if not rows: continue
        ox, on = tx * TILE + 500, ty * TILE + 500; ids = sorted({r[0] for r in rows}); at = {i: j for j, i in enumerate(ids)}
        if len(ids) > 255: raise SystemExit(f'tile {tx}_{ty}: {len(ids)} parks, more than a byte indexes')
        X = np.array([r[4] for r in rows]); Nn = np.array([r[5] for r in rows]); hgt = ground(X, Nn)
        q = np.column_stack([np.round((X - ox) * Q), np.round(hgt * Q), np.round(-(Nn - on) * Q),
                             (np.round(np.array([r[6] for r in rows]) / (2 * math.pi) * 65536).astype('i8') + 32768) % 65536 - 32768]).astype('<i2')
        k = np.array([[r[7] | (int(seed.integers(0, 32)) << 3), min(255, int(256 * (r[1] + 0.5) / r[2])), at[r[0]], r[8]] for r in rows], 'u1')
        caps = {r[0]: r[3] for r in rows}
        z = np.array([[vcode(Kr[i]), vcode(Kj[i]), 1, basis, caps[i] & 255, caps[i] >> 8, min(65535, round(parks[i][2].area / 100)) & 255, min(65535, round(parks[i][2].area / 100)) >> 8] for i in ids], 'u1')
        u = np.array([h31(parks[i][0]) for i in ids], '<u4')
        sec = {'q': q, 'k': k, 'z': z, 'u': u}; T = sorted({t for r in rows for t in r[9] if t >= 0})
        if T:   # the large lone trees its places sit by
            at_t = {t: j for j, t in enumerate(T)}
            sec['r'] = np.array([[round((BP[t, 0] - ox) * Q), round(-(BP[t, 1] - on) * Q), round(BR[t] * Q), round(BH[t] * Q)] for t in T], '<i2')
            sec['w'] = np.array([[at_t[t] + 1 if t >= 0 else 0 for t in r[9]] for r in rows], '<u2')
        if any(r[10] for r in rows): sec['x'] = np.array([r[10] for r in rows], 'u1')
        codec.write(f'{a.city}/s/{tx}_{ty}.bin', {'names': [parks[i][1] for i in ids]}, sec)
        written.append((tx, ty))
    log('s tiles', len(written), '; spares left out, in a tile with none of their park\'s places:', dead)

    # rest.json and meta.json
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared', 'movement', CITY_ID)
    sd = json.load(open(f'{here}/school-days.json')); hol = json.load(open(f'{here}/holidays.json')); clim = json.load(open(f'{here}/rest-climate.json'))
    r7 = lambda v: [round(float(x), 7) for x in v]; kid = rec['children']
    doc = {
        'asof': time.strftime('%Y-%m'),
        'about': 'People at rest in parks (docs/active-travel/AT_REST_PLAN.md): what the page needs to work out how many sit, lie or stand about in each park now. The s tiles hold the parks and their places.',
        'sources': [{'id': 'vista', 'name': "Victoria's travel survey", 'licence': 'CC BY 4.0', 'basis': 'estimated'},
                    {'id': 'vista-borrowed', 'name': "Victoria's travel survey, borrowed", 'licence': 'CC BY 4.0', 'basis': 'representative'},
                    {'id': clim['source']['id'], 'name': clim['source']['name'], 'licence': clim['source']['licence'], 'basis': 'estimated'}],
        'rhythms': {'residents': {d: r7(v) for d, v in rhythm['residents'].items()} | {'daylight': 1}, 'workers': {'weekday': r7(rhythm['workers']), 'daylight': 0}},
        'per': "people at rest in parks per resident (per worker), each quarter-hour from midnight; the residents' in daylight's hours (people-plan.ts sunHour, daylight 1), the workers' by the clock",
        'children': {'free': kid.get('free'), 'after': kid.get('after'), 'school': {'under5': round(kid.get('school', {}).get('under5', 0.09), 4), 'school': 0.02},
                     'how': "VISTA's people at rest in parks by age group; on a school day from 9 to 3 the school-age share is Viveka's 'a few', since VISTA gives the month and not the date"
                            + ('' if CITY_ID == 'melbourne' else ". VISTA is Victoria's survey: Sydney takes Melbourne's shares, as it takes its bell times")},
        'groups': list(GROUPS), 'rest': REST, 'headroom': HEADROOM, 'gap': GAP,
        'shade': {'odds': SHADE_ODDS, 'sunUp': UV_SUN, 'warmC': clim['warmC'], 'overcast': OVERCAST, 'warm': clim['warm'],
                  'how': "People at rest seek a large lone tree's shade while the sun is sunUp degrees up or more (the clear-sky UV index 3) or the air is warmC or warmer, and the sun otherwise; the open under an overcast sky. warm: the share of hours at or over warmC by month and local hour, 2016 to 2025, for when there is no live reading"},
        'kernel': {'residents': kres, 'workers': kjob, 'circuity': CIRCUITY},
        'terms': [[t['first'], t['last'], t.get('closed', [])] for t in sd['terms']], 'holidays': sorted(hol['dates']),
        'trips': rec['trips'], 'distances': {'residents': rec['dist'], 'workers': rec['jobDist']},
        'how': "From the homes and jobs within reach and Victoria's travel survey" + ('.' if CITY_ID == 'melbourne' else ', borrowed.'),
        # where each of the values above comes from, and how it stands, in this city: Sydney's from VISTA are borrowed, and
        # representative, as its bell times are (shared/movement/sydney/school-days.json, bells.survey)
        'parameters': parameters(CITY_ID),
    }
    json.dump(doc, open(f'{a.city}/rest.json', 'w'), separators=(',', ':'))
    open(f'{a.city}/rest.json.gz', 'wb').write(gzip.compress(open(f'{a.city}/rest.json', 'rb').read(), 9, mtime=0))
    meta['tiles']['s'] = codec.tile_lists({'s': written})['s']; meta['rest'] = 'rest.json'
    meta['v0'] = meta.get('v0', meta.get('v')); meta['v'] = version(a.city, meta['v0'])
    json.dump(meta, open(f'{a.city}/meta.json', 'w'), separators=(',', ':'))
    if os.path.exists(f'{a.city}/meta.json.gz'): open(f'{a.city}/meta.json.gz', 'wb').write(gzip.compress(open(f'{a.city}/meta.json', 'rb').read(), 9, mtime=0))
    log('done')


if __name__ == '__main__': main()
