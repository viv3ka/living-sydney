"""Stations, stops and wharves as sources of people on foot: workstream S of docs/ACTIVE_TRAVEL_PLAN.md.

    python -I tools/movement/stops.py <city> fetch     download what the city's part needs into .geo/dl/movement/<city>/, once
    python -I tools/movement/stops.py <city> reduce    reduce the downloads to small tables in .geo/<city>/movement/stops-work/
    python -I tools/movement/stops.py <city> write     write shared/movement/<city>/stations.json, the trip-end arrays in
                                                       .geo/<city>/movement/ and shared/movement/<city>/ends.stops.manifest.json
    python -I tools/movement/stops.py <city> all       the three in turn

<city> is sydney or melbourne. Run it with the bake's Python (.geo/venv/bin/python: numpy and duckdb), from the repository's
root. `-I` keeps the downloads' folders off the import path; this file adds only its own folder.

The big files are fetched once and never committed: a week of Transport for NSW's Opal assignment files (about 4.5 GB) and a
year of Victoria's Train Service Passenger Counts (2.8 GB). A file already on disk at its listed size is not fetched again.
Every request is a plain GET with the project's user agent. The Opal bucket alone also gets the header its provider asks for:
each of its datasets' Data Browser pages on the Open Data Hub says "To download the files programmatically, please remember
to include referrer "https://opendata.transport.nsw.gov.au/" in the header request" (read on 7 December 2026).

Every number written says where it comes from: the provider's count, the provider's model, or this module's spreading
(shared/movement/shapes.ts, StationBasis). docs/active-travel/handoff-stations.md says what each source turned out to be.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import http.client
import io
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import Counter, defaultdict
from xml.etree import ElementTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
UA = 'open-data-client/1.0'
OPAL_BUCKET = 'https://opendata-tpa.transport.nsw.gov.au'
OPAL_REFERER = 'https://opendata.transport.nsw.gov.au/'
DAYS = ('weekday', 'saturday', 'sunday')


def dl_dir(city: str) -> str:
    return os.path.join(ROOT, '.geo', 'dl', 'movement', city)


def work_dir(city: str) -> str:
    return os.path.join(ROOT, '.geo', city, 'movement', 'stops-work')


def out_dir(city: str) -> str:
    return os.path.join(ROOT, '.geo', city, 'movement')


def shared_dir(city: str) -> str:
    return os.path.join(ROOT, 'shared', 'movement', city)


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---- fetching -------------------------------------------------------------------------------------------------------------

def _request(url: str, referer: bool = False, range_: str | None = None) -> urllib.request.Request:
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if referer:
        h['Referer'] = OPAL_REFERER
    if range_:
        h['Range'] = range_
    return urllib.request.Request(url, headers=h)


def get_bytes(url: str, referer: bool = False, tries: int = 4) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(_request(url, referer), timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if i == tries - 1:
                raise
            log(f'  {url}: {e}; again in {5 * (i + 1)} s')
            time.sleep(5 * (i + 1))
    raise RuntimeError('unreachable')


def fetch(url: str, path: str, size: int | None = None, referer: bool = False, tries: int = 8) -> str:
    """Download url to path once: skipped when path exists (at `size` bytes if that is known). Streams to path.part."""
    if os.path.exists(path) and (size is None or os.path.getsize(path) == size):
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(tries):
        try:
            t0 = time.time()
            # a broken download carries on from where it stopped, when the server honours a range
            have = os.path.getsize(path + '.part') if os.path.exists(path + '.part') else 0
            with urllib.request.urlopen(_request(url, referer, f'bytes={have}-' if have else None), timeout=300) as r:
                mode = 'ab' if have and r.status == 206 else 'wb'
                with open(path + '.part', mode) as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
            got = os.path.getsize(path + '.part')
            if size is not None and got != size:
                raise IOError(f'{got} bytes, expected {size}')
            os.replace(path + '.part', path)
            log(f'  {os.path.basename(path)}: {got / 1e6:.1f} MB in {time.time() - t0:.0f} s')
            return path
        except (urllib.error.URLError, TimeoutError, ConnectionError, IOError, http.client.HTTPException) as e:
            if i == tries - 1:
                raise
            log(f'  {url}: {e}; again in {10 * (i + 1)} s')
            time.sleep(10 * (i + 1))
    return path


def opal_listing(prefix: str) -> list[tuple[str, int]]:
    """Keys and sizes in the Opal bucket under a prefix (`BOAM/2026-11/`), from its S3 listing."""
    s = get_bytes(f'{OPAL_BUCKET}/?list-type=2&prefix={prefix}', referer=True).decode()
    root = ElementTree.fromstring(s)
    ns = {'s3': root.tag.split('}')[0].strip('{')} if root.tag.startswith('{') else {}
    q = (lambda t: f's3:{t}') if ns else (lambda t: t)
    return [(c.find(q('Key'), ns).text, int(c.find(q('Size'), ns).text)) for c in root.findall(q('Contents'), ns)]


def opal_file(kind: str, day: dt.date, sizes: dict[str, int], city: str) -> str:
    key = f'{kind}/{day:%Y-%m}/{kind}_{day:%Y%m%d}.txt'
    return fetch(f'{OPAL_BUCKET}/{key}', os.path.join(dl_dir(city), key), sizes.get(key), referer=True)


# ---- small helpers --------------------------------------------------------------------------------------------------------

def read_csv(path: str, encoding: str = 'utf-8-sig', delimiter: str = ',') -> list[dict[str, str]]:
    with open(path, newline='', encoding=encoding) as f:
        return [{(k or '').strip(): (v or '').strip() for k, v in r.items()} for r in csv.DictReader(f, delimiter=delimiter)]


def xlsx_rows(path: str, sheet: int = 1) -> list[list[str]]:
    """The cells of one sheet of an .xlsx, as text, without openpyxl (the bake's Python does not have it)."""
    z = zipfile.ZipFile(path)
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ElementTree.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])))
    rows = []
    for row in ElementTree.fromstring(z.read(f'xl/worksheets/sheet{sheet}.xml')).iter('{%s}row' % ns['m']):
        out: dict[int, str] = {}
        for c in row.findall('m:c', ns):
            ref = c.get('r', '')
            col = 0
            for ch in re.match(r'[A-Z]+', ref).group(0):
                col = col * 26 + ord(ch) - 64
            v = c.find('m:v', ns)
            if v is None:
                isn = c.find('m:is', ns)
                val = ''.join(t.text or '' for t in isn.iter('{%s}t' % ns['m'])) if isn is not None else ''
            elif c.get('t') == 's':
                val = shared[int(v.text)]
            else:
                val = v.text or ''
            out[col - 1] = val
        if out:
            rows.append([out.get(i, '') for i in range(max(out) + 1)])
    return rows


def haversine(lat1, lon1, lat2, lon2) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def norm_name(s: str) -> str:
    """A station's name reduced for matching across files: lower case, no 'station', 'railway', 'light rail', punctuation."""
    s = s.lower().replace('&', ' and ').replace("'", '').replace('’', '')
    s = re.sub(r'\b(railway station|station|light rail|lr|wharf|metro|platform \w+)\b', ' ', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def bounds(city: str) -> dict:
    with open(os.path.join(ROOT, 'shared', 'cities', f'{city}.json')) as f:
        return json.load(f)['bounds']


def in_box(b: dict, lat: float, lon: float, pad: float = 0.0) -> bool:
    return b['south'] - pad <= lat <= b['north'] + pad and b['west'] - pad <= lon <= b['east'] + pad


def day_kind(d: dt.date, holidays: set[dt.date]) -> str:
    """weekday, saturday or sunday; a public holiday keeps Sunday's rhythm (the plan, part 3)."""
    if d in holidays or d.weekday() == 6:
        return 'sunday'
    return 'saturday' if d.weekday() == 5 else 'weekday'


def count_days(first: dt.date, last: dt.date, holidays: set[dt.date]) -> dict[str, int]:
    n = {k: 0 for k in DAYS}
    d = first
    while d <= last:
        n[day_kind(d, holidays)] += 1
        d += dt.timedelta(days=1)
    return n


def round_hours(xs, nd: int = 0):
    """24 numbers rounded for the file: whole people, or `nd` places where a number is small."""
    out = []
    for x in xs:
        if x is None or (isinstance(x, float) and math.isnan(x)):
            out.append(None)
        else:
            v = round(float(x), nd)
            out.append(int(v) if nd == 0 or v == int(v) else v)
    return out


def dump_json(path: str, x, compact: bool = True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        if compact:
            json.dump(x, f, separators=(',', ':'), ensure_ascii=False)
        else:
            json.dump(x, f, indent=1, ensure_ascii=False)
        f.write('\n')


def load_json(path: str):
    with open(path) as f:
        return json.load(f)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ('sydney', 'melbourne') or argv[1] not in ('fetch', 'reduce', 'write', 'all'):
        print(__doc__)
        return 2
    city, step = argv[0], argv[1]
    part = SYDNEY if city == 'sydney' else MELBOURNE
    for s in (('fetch', 'reduce', 'write') if step == 'all' else (step,)):
        t0 = time.time()
        log(f'{city}: {s}')
        part[s]()
        log(f'{city}: {s} done in {time.time() - t0:.0f} s')
    return 0


# =========================================================================================================================
# Sydney
# =========================================================================================================================

HUB = 'https://opendata.transport.nsw.gov.au/data/dataset'
SYD_FILES = {
    # monthly entries and exits at every train, metro and light rail station (tfnsw-station-entries-exits)
    'entry_exit.csv': f'{HUB}/3977df59-a1fa-422e-91ff-cfaeac355cc9/resource/f8bb2918-0540-4bb3-9ccf-f7aef04d4249/download/entry_exit.csv',
    # a typical day in four time bands, 2016 to 2023 (tfnsw-station-typical-day): the check on the hours
    'train-station-entries-and-exits-version-2.2.xlsx': f'{HUB}/3977df59-a1fa-422e-91ff-cfaeac355cc9/resource/491763fc-82ed-4e44-9fca-8f3285db526e/download/train-station-entries-and-exits-version-2.2.xlsx',
    # entrances of 2020 (tfnsw-station-entrances-pathways)
    'stationentrances2020_v4.csv': f'{HUB}/3e875da4-5090-499f-9a1e-a566b6ef3559/resource/257179b0-aa8c-4172-8d76-9c77a1941a68/download/stationentrances2020_v4.csv',
    # Opal trips by month and line (tfnsw-opal-trips-by-line)
    'ferry.csv': f'{HUB}/519c73ae-f562-4415-9db8-f7eb5bc43cda/resource/9f572b2b-4180-4355-9223-247ed9087c7a/download/ferry.csv',
    'lightrail.csv': f'{HUB}/6641ea76-4818-4e38-864f-4e3cb6bb98ee/resource/2bb651a0-eb15-4729-8dd5-9891b3708e6d/download/lightrail.csv',
    'train.csv': f'{HUB}/a1ebe80d-442e-43cc-9ea9-e075bba96eb5/resource/7d49ca0b-1fb6-4524-81b0-68c8775b4d82/download/train.csv',
    'metro.csv': f'{HUB}/a1ebe80d-442e-43cc-9ea9-e075bba96eb5/resource/0ae59bfc-e14d-4d5b-bb27-156a67b9759a/download/metro.csv',
    'bus.csv': f'{HUB}/e63d778f-46dd-4ea1-b832-ef917876ce5a/resource/6095c2b7-8649-4244-902d-4e62c8ea87d9/download/bus.csv',
    # every station, light rail stop and wharf with its TSN, the parent stop id of TfNSW's timetables (tfnsw-location-facilities)
    'locationfacilitydata.csv': f'{HUB}/25f006fd-d0fb-4a8e-bfda-7ea4033c1aeb/resource/e9d94351-f22d-46ea-b64d-10e7e238368a/download/locationfacilitydata.csv',
    # the providers' own documentation
    'doc/roam-documentation_26apr2024.pdf': f'{HUB}/49cb2b8a-de20-44e1-ad13-419f6db0596f/resource/2eee5c32-149a-4f08-bb40-eab2582d0857/download/roam-documentation_26apr2024.pdf',
    'doc/boam-odh-metadata-documentation-v2.pdf': f'{HUB}/a0828f6b-7ad2-4f0c-890b-d0a5483a0485/resource/df8ad9af-1f56-4020-a25d-c8e049002c2f/download/boam-odh-metadata-documentation-v2.pdf',
    'doc/foam-documentation_20240826.pdf': f'{HUB}/823ac454-fd88-4a52-963e-3c7427e008ec/resource/845f4b31-c847-4683-8e8c-568db38046df/download/foam-documentation_20240826.pdf',
    'doc/loam-documentation_20240806.pdf': f'{HUB}/0454e75f-7ff9-4a34-86bd-2f92bc9b8105/resource/e0e71094-7d84-459a-9c7d-c31c93b039ee/download/loam-documentation_20240806.pdf',
    'doc/opal-patronage-documentationv2.0.pdf': f'{HUB}/5786d677-c319-48f1-b399-a17c2dc08ca0/resource/5b70e12a-f362-4f75-a848-6bbd297e7c1a/download/opal-patronage-documentationv2.0.pdf',
    'doc/open-opal-data-documentation_0_1.pdf': f'{HUB}/4789edda-acb9-4eba-acc1-327db1a13843/resource/a148d2c0-bf82-44f8-904b-124f20e8a7bb/download/open-opal-data-documentation_0_1.pdf',
}
# The Opal tap on and tap off sample weeks (tfnsw-opal-tap-on-off-samples): taps by place and quarter-hour, Monday to Sunday.
SYD_SAMPLES = {
    '2016-07-25': f'{HUB}/4789edda-acb9-4eba-acc1-327db1a13843/resource/ce1e431d-30a2-4f73-b1dd-d1944a203ca3/download/time-loc_20160725-31_2.csv',
    '2016-08-08': f'{HUB}/4789edda-acb9-4eba-acc1-327db1a13843/resource/91a8e531-b2f8-4d0f-9d82-79e45c56ce27/download/time-loc_20160808-14.csv',
    '2016-11-21': f'{HUB}/874add32-2a4e-4977-bd5d-cbdbcc2a265e/resource/c2119a0d-09a1-4a85-a49e-bcec3e84f0e0/download/time_loc_20161121-27.csv',
    '2016-12-26': f'{HUB}/874add32-2a4e-4977-bd5d-cbdbcc2a265e/resource/c0b792d8-a2f0-49dd-98fa-049b64def8e0/download/time_loc_20161226-20170101.csv',
    '2020-02-24': f'{HUB}/f3ea9e21-9fbf-45da-84cf-54e95cd7b841/resource/a8718b62-fd01-49c6-992d-0429cfee92e4/download/time-loc_24feb.csv',
    '2020-03-23': f'{HUB}/f3ea9e21-9fbf-45da-84cf-54e95cd7b841/resource/c21dffd6-99c7-4c85-82e2-e4a2fa3f2d47/download/time-loc_23mar.csv',
    '2020-08-24': f'{HUB}/f3ea9e21-9fbf-45da-84cf-54e95cd7b841/resource/36e442e0-600d-4916-bc59-af57d1fb86e8/download/time-loc_24aug.csv',
    '2020-11-16': f'{HUB}/f3ea9e21-9fbf-45da-84cf-54e95cd7b841/resource/08c548d6-551c-44a2-a6cc-8c2eb4af4a46/download/time-loc_16nov.csv',
}
# The week of the Opal assignment files: Monday 23 to Sunday 29 November 2026, a school-term week with no public holiday.
SYD_WEEK = [dt.date(2026, 11, 23) + dt.timedelta(days=i) for i in range(7)]
# The year behind the level: November 2025 to October 2026, the newest twelve months of the monthly entries and exits.
SYD_YEAR = (dt.date(2025, 11, 1), dt.date(2026, 10, 31))
# New South Wales's public holidays in that year and in the sample weeks (NSW Public Holidays Act 2010, the gazetted dates).
SYD_HOLIDAYS = {dt.date(*d) for d in [
    (2025, 12, 25), (2025, 12, 26), (2026, 1, 1), (2026, 1, 26), (2026, 4, 3), (2026, 4, 4), (2026, 4, 5), (2026, 4, 6),
    (2026, 4, 25), (2026, 6, 8), (2026, 10, 5),
    (2016, 12, 26), (2016, 12, 27), (2017, 1, 1), (2017, 1, 2),
]}
# Months of Opal Tap Data: the year behind the level, the assignment files' week, and the two sample weeks of 2020 it overlaps.
SYD_TAP_DAYS = sorted({SYD_YEAR[0] + dt.timedelta(days=i) for i in range((SYD_YEAR[1] - SYD_YEAR[0]).days + 1)} | set(SYD_WEEK)
                      | {dt.date(2020, 2, 24) + dt.timedelta(days=i) for i in range(7)} | {dt.date(2020, 11, 16) + dt.timedelta(days=i) for i in range(7)})


def syd_fetch():
    d = dl_dir('sydney')
    for name, url in SYD_FILES.items():
        fetch(url, os.path.join(d, name))
    for week, url in SYD_SAMPLES.items():
        fetch(url, os.path.join(d, 'samples', f'time-loc_{week}.csv'))
    months = sorted({(x.year, x.month) for x in SYD_TAP_DAYS + SYD_WEEK})
    sizes: dict[str, int] = {}
    for kind in ('Opal_Patronage', 'FOAM', 'LOAM', 'ROAM', 'BOAM'):
        for y, m in (months if kind == 'Opal_Patronage' else sorted({(x.year, x.month) for x in opal_days(kind)})):
            sizes.update(opal_listing(f'{kind}/{y}-{m:02d}/'))
    for day in SYD_TAP_DAYS:
        opal_file('Opal_Patronage', day, sizes, 'sydney')
        time.sleep(0.2)
    for kind in ('FOAM', 'LOAM', 'ROAM', 'BOAM'):
        for day in opal_days(kind):
            opal_file(kind, day, sizes, 'sydney')
    venue_fetch('sydney')


def opal_days(kind: str) -> list[dt.date]:
    """The files that hold the week's service days. A ferry or light rail file holds the day before it complete and its own
    day in part (FOAM_20261124.txt: all of 23 November and most of the 24th), so service day D is read from file D + 1;
    a rail or bus file holds its own day."""
    return [d + dt.timedelta(days=1) for d in SYD_WEEK] if kind in ('FOAM', 'LOAM') else list(SYD_WEEK)




# ---- OpenStreetMap: station places and entrances (both cities) ----------------------------------------------------------

def osm_stations(city: str) -> dict:
    """From the bake's extract (.geo/<city>/osm/city.osm.pbf, ODbL): stations, halts, light rail and tram stops and ferry
    terminals with their names, and entrances: nodes tagged railway=subway_entrance or train_station_entrance or
    public_transport=entrance, and entrance=* nodes that lie on a way tagged as a station (railway=station,
    public_transport=station or building=train_station). Cached in the work folder."""
    cache = os.path.join(work_dir(city), 'osm.json')
    if os.path.exists(cache):
        return load_json(cache)
    import osmium
    pbf = os.path.join(ROOT, '.geo', city, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf):
        raise SystemExit(f'no {pbf}: bake the city first (tools/bake.sh), or copy its .geo/{city}/osm/city.osm.pbf here')
    station_nodes: set[int] = set()
    station_ways: list[dict] = []

    class Ways(osmium.SimpleHandler):
        def way(self, w):
            t = w.tags
            if t.get('railway') == 'station' or t.get('public_transport') == 'station' or t.get('building') == 'train_station':
                refs = [n.ref for n in w.nodes]
                station_nodes.update(refs)
                station_ways.append({'name': t.get('name', ''), 'refs': refs, 'kind': t.get('station', t.get('railway', ''))})

    Ways().apply_file(pbf)
    places, entrances, where = [], [], {}

    class Nodes(osmium.SimpleHandler):
        def node(self, n):
            if not n.location.valid():
                return
            t, lat, lon = n.tags, n.location.lat, n.location.lon
            if n.id in station_nodes:
                where[n.id] = (lat, lon)
            rw, pt = t.get('railway', ''), t.get('public_transport', '')
            if (rw in ('station', 'halt', 'tram_stop') or pt == 'station' or t.get('amenity') == 'ferry_terminal') and t.get('name'):
                places.append({'name': t['name'], 'lat': lat, 'lon': lon, 'railway': rw, 'station': t.get('station', ''),
                               'ferry': t.get('amenity') == 'ferry_terminal', 'osm': n.id})
            if rw in ('subway_entrance', 'train_station_entrance') or pt == 'entrance' or ('entrance' in t and n.id in station_nodes):
                if t.get('entrance') in ('emergency', 'service', 'no', 'garage', 'home', 'parking'):
                    return
                entrances.append({'lat': lat, 'lon': lon, 'name': t.get('name', ''), 'ref': t.get('ref', ''), 'osm': n.id,
                                  'tag': rw or ('public_transport=entrance' if pt == 'entrance' else 'entrance=' + t.get('entrance', ''))})

    Nodes().apply_file(pbf, locations=False)
    for wy in station_ways:
        pts = [where[r] for r in wy['refs'] if r in where]
        if wy['name'] and pts:
            places.append({'name': wy['name'], 'lat': sum(p[0] for p in pts) / len(pts), 'lon': sum(p[1] for p in pts) / len(pts),
                           'railway': 'station', 'station': wy['kind'], 'ferry': False, 'osm': -1})
    out = {'places': places, 'entrances': entrances}
    dump_json(cache, out)
    return out


def nearest_entrances(osm: dict, lat: float, lon: float, reach: float = 250.0, name: str = '') -> list[dict]:
    """The OSM entrances within `reach` metres of a station's point. One whose name names another station is left out."""
    out = []
    k = norm_name(name)
    for e in osm['entrances']:
        dist = haversine(lat, lon, e['lat'], e['lon'])
        if dist > reach:
            continue
        en = norm_name(e['name'])
        if en and k and en != k and k not in en and en not in k and e['tag'] in ('subway_entrance', 'train_station_entrance'):
            continue
        out.append({'lat': round(e['lat'], 6), 'lon': round(e['lon'], 6), 'src': 'osm', 'ref': e['ref'] or e['name'], 'm': round(dist)})
    return sorted(out, key=lambda x: x['m'])


# ---- Sydney: reduce -------------------------------------------------------------------------------------------------------

# The regions of Opal Tap Data, as its documentation (opal-patronage-documentationv2.0.pdf) defines them: these stations and
# wharves, and bus stops whose TSN begins with these postcodes (a TSN is "made up of the post code of the suburb in which the
# transit stop is located and the next available sequential number", BOAM documentation v2.0).
TAP_REGIONS = {
    'Sydney CBD': {'stations': ['Central', 'Town Hall', 'Wynyard', 'Circular Quay', 'St James', 'Museum', 'Martin Place'],
                   'wharves': ['Circular Quay', 'Barangaroo'], 'postcodes': ['2000']},
    'Parramatta': {'stations': ['Parramatta'], 'wharves': ['Parramatta'], 'postcodes': ['2150']},
    'Chatswood': {'stations': ['Chatswood'], 'wharves': [], 'postcodes': ['2067']},
    'Macquarie Park': {'stations': ['Macquarie Park', 'North Ryde', 'Macquarie University'], 'wharves': [], 'postcodes': ['2113', '2109']},
    'North Sydney': {'stations': ['North Sydney', 'Milsons Point'], 'wharves': ['McMahons Point', 'Milsons Point', 'Kirribilli', 'North Sydney'], 'postcodes': ['2060', '2061']},
    'Strathfield': {'stations': ['Strathfield'], 'wharves': [], 'postcodes': ['2135']},
}
TAP_MODES = {'Train': 'train', 'Light rail': 'lightrail', 'Ferry': 'ferry', 'Bus': 'bus'}


def tap_number(v: str) -> float:
    """Opal Tap Data rounds to the nearest hundred and writes '<100' below that: taken as 50."""
    v = v.strip()
    return 50.0 if v.startswith('<') else float(v or 0)


def syd_tap_data() -> dict:
    """Opal Tap Data by mode, region, date and hour: {mode: {region: {date: [[on, off] × 24]}}}."""
    out: dict = defaultdict(lambda: defaultdict(dict))
    for day in SYD_TAP_DAYS:
        path = os.path.join(dl_dir('sydney'), f'Opal_Patronage/{day:%Y-%m}/Opal_Patronage_{day:%Y%m%d}.txt')
        if not os.path.exists(path):
            log(f'  no Opal Tap Data for {day}')
            continue
        for r in read_csv(path, delimiter='|'):
            m = TAP_MODES.get(r['mode_name'])
            if not m:
                continue
            reg = r['ti_region']
            hrs = out[m][reg].setdefault(day.isoformat(), [[0.0, 0.0] for _ in range(24)])
            h = int(r['tap_hour'])
            hrs[h][0] += tap_number(r['Tap_Ons'])
            hrs[h][1] += tap_number(r['Tap_Offs'])
    return out


def tap_profile(tap: dict, mode: str, region: str, days: list[dt.date]) -> dict:
    """The mean day of each kind in a set of days: {kind: {'on': [24], 'off': [24], 'days': n}}."""
    acc = {k: {'on': [0.0] * 24, 'off': [0.0] * 24, 'days': 0} for k in DAYS}
    for d in days:
        hrs = tap.get(mode, {}).get(region, {}).get(d.isoformat())
        if not hrs:
            continue
        a = acc[day_kind(d, SYD_HOLIDAYS)]
        a['days'] += 1
        for h in range(24):
            a['on'][h] += hrs[h][0]
            a['off'][h] += hrs[h][1]
    for a in acc.values():
        if a['days']:
            a['on'] = [x / a['days'] for x in a['on']]
            a['off'] = [x / a['days'] for x in a['off']]
    return acc


def syd_samples(week: str) -> dict:
    """One sample week of Opal taps by place and quarter-hour, summed to the hour: {mode: {loc: {date: [[on, off] × 24]}}}.
    A count the provider zeroed for privacy stays zero; time -1 ('unknown') is dropped."""
    out: dict = defaultdict(lambda: defaultdict(dict))
    path = os.path.join(dl_dir('sydney'), 'samples', f'time-loc_{week}.csv')
    with open(path, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            t = r['time'].strip()
            if not re.match(r'^\d\d:\d\d$', t):
                continue
            mode = {'lightrail': 'lightrail', 'light_rail': 'lightrail'}.get(r['mode'], r['mode'])
            day = f"{r['date'][:4]}-{r['date'][4:6]}-{r['date'][6:]}"
            hrs = out[mode][r['loc'].strip()].setdefault(day, [[0.0, 0.0] for _ in range(24)])
            hrs[int(t[:2])][0 if r['tap'] == 'on' else 1] += float(r['count'] or 0)
    return out


def sample_profile(days: dict) -> dict:
    """A place's mean day of each kind from one sample week: {kind: {'on': [24], 'off': [24], 'days': n}}."""
    acc = {k: {'on': [0.0] * 24, 'off': [0.0] * 24, 'days': 0} for k in DAYS}
    for day, hrs in days.items():
        a = acc[day_kind(dt.date.fromisoformat(day), SYD_HOLIDAYS)]
        a['days'] += 1
        for h in range(24):
            a['on'][h] += hrs[h][0]
            a['off'][h] += hrs[h][1]
    for a in acc.values():
        if a['days']:
            a['on'] = [x / a['days'] for x in a['on']]
            a['off'] = [x / a['days'] for x in a['off']]
    return acc


def station_key(name: str) -> str:
    """The key that joins a station or stop across Transport for NSW's files: 'Central Station', 'Central' and 'Central
    Station Platform 3' are all 'central'; light rail stops keep 'lr' so that Central's light rail is not its station."""
    lr = bool(re.search(r'light rail|\bLR\b', name, re.I))
    k = norm_name(re.sub(r'\bPlatform\b.*$', '', name, flags=re.I))
    k = {'convention centre': 'convention', 'central station': 'central grand concourse', 'childrens hospital': 'children s hospital'}.get(k, k) if lr \
        else {'domestic': 'domestic airport', 'international': 'international airport'}.get(k, k)
    return ('lr ' + k) if lr else k


def syd_register() -> dict:
    """Stations, light rail stops and wharves from Transport for NSW's location list: {key: {name, tsn, lat, lon, kind, modes}}."""
    reg = {}
    for r in read_csv(os.path.join(dl_dir('sydney'), 'locationfacilitydata.csv')):
        name, modes = r['LOCATION_NAME'], {m.strip() for m in r['TRANSPORT_MODE'].split(',')}
        if name.endswith(' Station') and ({'Train', 'Metro'} & modes):
            kind = 'station'
        elif name.endswith(' Light Rail'):
            kind = 'lightrail'
        elif 'Ferry' in modes and 'Wharf' in name:
            kind = 'wharf'
        else:
            continue
        key = station_key(name) if kind != 'wharf' else 'wharf ' + norm_name(name)
        reg[key] = {'name': name, 'tsn': r['TSN'], 'lat': float(r['LATITUDE']), 'lon': float(r['LONGITUDE']), 'kind': kind,
                    'modes': sorted(modes & {'Train', 'Metro', 'Light rail', 'Ferry'})}
    return reg


def syd_reduce_rail():
    """Stations and light rail stops: the year's monthly entries and exits for level, the February 2020 sample week for the
    shape of each kind of day, corrected to the year by Opal Tap Data in the provider's own regions."""
    d, w = dl_dir('sydney'), work_dir('sydney')
    tap = syd_tap_data()
    year = [SYD_YEAR[0] + dt.timedelta(days=i) for i in range((SYD_YEAR[1] - SYD_YEAR[0]).days + 1)]
    feb = [dt.date(2020, 2, 24) + dt.timedelta(days=i) for i in range(7)]
    regions = ['All - NSW', 'Other'] + list(TAP_REGIONS)
    prof = {m: {r: {'year': tap_profile(tap, m, r, year), 'feb2020': tap_profile(tap, m, r, feb), 'week': tap_profile(tap, m, r, SYD_WEEK)}
                for r in regions} for m in ('train', 'lightrail', 'ferry', 'bus')}
    dump_json(os.path.join(w, 'tap-profiles.json'), prof)
    # the days of every week the files cover, kept for the buses' calibration
    dump_json(os.path.join(w, 'tap-days.json'), {m: {r: {k: v for k, v in tap[m][r].items() if dt.date.fromisoformat(k) in SYD_WEEK}
                                                       for r in tap[m]} for m in tap})

    # level: the year's entries and exits at each station and light rail stop
    level: dict = defaultdict(lambda: {'entries': 0.0, 'exits': 0.0, 'months': set(), 'under50': 0, 'type': ''})
    for r in read_csv(os.path.join(d, 'entry_exit.csv')):
        m = dt.date.fromisoformat(r['MonthYear'][:10])
        if not (SYD_YEAR[0] <= m <= SYD_YEAR[1]):
            continue
        name = re.sub(r'\s+', ' ', r['Station']).strip()
        if name.upper() == 'UNKNOWN':
            level['UNKNOWN']['exits' if r['Entry_Exit'] == 'Exit' else 'entries'] += float(r['Trip']) if r['Trip'].isdigit() else 0
            continue
        x = level[name]
        v = r['Trip']
        if v.isdigit():
            x['exits' if r['Entry_Exit'] == 'Exit' else 'entries'] += float(v)
        else:
            x['under50'] += 1   # 'Less than 50': counted as 25, half the most it can be
            x['exits' if r['Entry_Exit'] == 'Exit' else 'entries'] += 25.0
        x['months'].add(m.isoformat())
        x['type'] = r['Station_Type']
    days = count_days(SYD_YEAR[0], SYD_YEAR[1], SYD_HOLIDAYS)

    samples = {wk: syd_samples(wk) for wk in ('2020-02-24', '2016-11-21', '2016-08-08')}
    reg = syd_register()
    # the sample weeks name stations as the location list does, and light rail stops nearly so
    def sample_of(key: str, mode: str):
        for wk in ('2020-02-24', '2016-11-21', '2016-08-08'):
            for loc, dd in samples[wk].get(mode, {}).items():
                if station_key(loc) == key:
                    return wk, loc, sample_profile(dd)
        return None

    def region_of(name: str, mode: str) -> str:
        k = station_key(name)
        for r, x in TAP_REGIONS.items():
            if mode == 'train' and any(k == norm_name(s) for s in x['stations']):
                return r
        if mode == 'lightrail' and k in {station_key(n) for n in ('Central Grand Concourse Light Rail', 'Central Chalmers Street Light Rail', 'Capitol Square Light Rail', 'Chinatown Light Rail', 'Haymarket Light Rail', 'Town Hall Light Rail', 'QVB Light Rail', 'Wynyard Light Rail', 'Bridge Street Light Rail', 'Circular Quay Light Rail', "Paddy's Markets Light Rail", 'Exhibition Centre Light Rail', 'Convention Light Rail')}:
            return 'Sydney CBD'
        return 'Other'

    rows, unmatched = [], []
    for name, lv in sorted(level.items()):
        if name == 'UNKNOWN':
            continue
        mode = 'lightrail' if lv['type'] == 'Light rail' else 'train'
        key = station_key(name)
        r = reg.get(key)
        if not r and mode == 'lightrail':
            # the city's light rail stops that the location list lacks (Central Grand Concourse, Wynyard, …): placed and
            # numbered later from OpenStreetMap and the light rail assignment file (syd_build)
            r = {'tsn': None, 'lat': None, 'lon': None, 'name': name}
        if not r:
            unmatched.append(name)
            continue
        s = sample_of(key, mode)
        rows.append({'name': name, 'key': key, 'type': lv['type'], 'mode': mode, 'tsn': r['tsn'], 'lat': r['lat'], 'lon': r['lon'],
                     'registerName': r['name'], 'entries': lv['entries'], 'exits': lv['exits'], 'months': len(lv['months']),
                     'under50': lv['under50'], 'region': region_of(name, mode),
                     'sample': None if not s else {'week': s[0], 'loc': s[1], 'profile': s[2]}})
    dump_json(os.path.join(w, 'rail.json'), {'year': [SYD_YEAR[0].isoformat(), SYD_YEAR[1].isoformat()], 'days': days,
                                             'unknown': level.get('UNKNOWN', {}).get('exits', 0) if 'UNKNOWN' in level else 0,
                                             'unmatched': unmatched, 'stations': rows}, compact=False)
    log(f'  rail: {len(rows)} stations and stops, {sum(1 for r in rows if r["sample"])} with a sample week; unmatched {unmatched}')



# ---- Sydney: the Opal assignment files, reduced to stop by hour ---------------------------------------------------------
#
# Each row of BOAM, FOAM and LOAM is one service at one stop, with the number aboard as it arrives there in a band of twenty
# ('0-20', '21-40', …). Nothing in them says who got on or off. Across a stop the load can only fall by people getting off
# and rise by people getting on, so for stop k of a trip, with m the band's middle and lo, hi its ends:
#
#   people off   ≥ max(0, lo[k] − hi[k+1])  and  ≤ hi[k]          (at the last stop, everyone aboard: lo[k] to hi[k])
#   estimate     = max(0, m[k] − m[k+1]) + β × min(m[k], m[k+1])   (the fall, plus an exchange: people off whose places others took)
#
# and the same for people on. β is one number for each service day and hour, chosen so that the people on summed over every
# stop of the mode come to Opal Tap Data's tap-ons in that hour (All - NSW): this module's spreading, held to the provider's
# count. Tap-ons, not tap-offs, because everyone taps on and some forget to tap off.

def band_sql(col: str) -> str:
    return f"try_cast(split_part({col}, '-', 1) as double)", f"try_cast(split_part({col}, '-', 2) as double)"


def assign_view(c, kind: str) -> str:
    """A view over the week's files of one kind with the columns the reducer needs: day, trip, seq, stop, name, lat, lon,
    hour, lo, hi, seats, cap, line."""
    files = [os.path.join(dl_dir('sydney'), f'{kind}/{d:%Y-%m}/{kind}_{d:%Y%m%d}.txt') for d in opal_days(kind)]
    files = [f for f in files if os.path.exists(f)]
    src = "read_csv([{}], delim='|', header=true, all_varchar=true, filename=true)".format(', '.join(f"'{f}'" for f in files))
    days = ', '.join(f"'{d.isoformat()}'" for d in SYD_WEEK)
    if kind == 'BOAM':
        lo, hi = band_sql('OCCUPANCY_RANGE')
        # replacement buses: "Additional services for replacement buses may appear and OCCUPANCY_RANGE value should be
        # ignored" (BOAM documentation v2.0); they run under rail-replacement route names. A TRIP_ID can carry two buses, each
        # with its own TRIP_CODE (its start time and the id), and now and then two depots: the three together are one bus's run
        sel = f"""select SERVICE_DATE sday, TRIP_ID || '|' || TRIP_CODE || '|' || coalesce(DEPOT, '') trip, try_cast(TRANSIT_STOP_SEQUENCE as int) seq, TRANSIT_STOP stop,
                 regexp_replace(TRANSIT_STOP_DESCRIPTION, '^\\d+ - ', '') name, try_cast(LATITUDE as double) lat,
                 try_cast(LONGITUDE as double) lon, try_cast(split_part(coalesce(ACTUAL_ARRIVE_TIME, SCHD_ARRIVE_TIME), ':', 1) as int) % 24 shr,
                 {lo} lo, {hi} hi, try_cast(SEATED_CAPACITY as double) seats, try_cast(TOTAL_CAPACITY as double) cap, ROUTE line
                 from {src} where SERVICE_DATE in ({days}) and not regexp_matches(ROUTE, '^(T|M|L|ST|SCO|BMT|CCN|HUN)\\d*[A-Z]?R?$|^RTT|replace', 'i')"""
    elif kind == 'FOAM':
        lo, hi = band_sql('OCCUPANCY_RANGE')
        sel = f"""select RUN_DATE sday, RUN_NUMBER || '|' || ROUTE_DESC || '|' || DIRECTION trip, try_cast(STOP_SEQ as int) seq, TSN stop,
                 LOCATION name, try_cast(LAT as double) lat, try_cast(LON as double) lon,
                 hour(try_cast(coalesce(ARRV_ACTUAL, ARRV_SCHEDULED) as timestamp)) shr, {lo} lo, {hi} hi,
                 try_cast(CAPACITY as double) seats, try_cast(CAPACITY as double) cap, split_part(ROUTE_DESC, ' ', 1) line
                 from {src} where RUN_DATE in ({days}) and filename like '%' || strftime(try_cast(RUN_DATE as date) + 1, '%Y%m%d') || '.txt'"""
    elif kind == 'LOAM':
        lo, hi = band_sql('OCCUPANCY_RANGE')
        sel = f"""select SERVICE_DATE sday, STOP_ID_START_TIME || '|' || ROUTE_ID trip, try_cast(STOP_SEQ as int) seq, ORIG_TSN stop,
                 ORIG_STN name, null::double lat, null::double lon,
                 hour(try_cast(coalesce(ACT_STN_DPRT_TIME, PLN_STN_DPRT_TIME, PLN_STN_ARRV_TIME) as timestamp)) shr, {lo} lo, {hi} hi,
                 try_cast(SEAT_CAPACITY as double) seats, try_cast(SEAT_CAPACITY as double) cap,
                 case when ROUTE_ID like 'IWLR%' then 'L1' when ROUTE_ID like 'NT_%' then 'NLR' else regexp_extract(ROUTE_ID, '_(L\\w+)$', 1) end line
                 from {src} where SERVICE_DATE in ({days}) and filename like '%' || strftime(try_cast(SERVICE_DATE as date) + 1, '%Y%m%d') || '.txt'"""
    elif kind == 'ROAM':
        lo, hi = band_sql('OCCUPANCY_RANGE')
        # one row per train, station and card type: 'All card types' is the train's whole load. A joined trip (NEW_TRIP_NAME)
        # runs through its segments in time order. NSW TrainLink's regional services, which Opal does not cover, are left out.
        sel = f"""select left(SERVICE_DATE, 10) sday, NEW_TRIP_NAME trip,
                 row_number() over (partition by left(SERVICE_DATE, 10), NEW_TRIP_NAME
                                    order by coalesce(ACT_STN_ARRV_TIME, PLN_STN_ARRV_TIME), try_cast(NODE_SEQ_ORDER as int)) seq,
                 ACT_STOP_STN stop, ACT_STOP_STN name, null::double lat, null::double lon,
                 hour(try_cast(coalesce(ACT_STN_ARRV_TIME, PLN_STN_ARRV_TIME) as timestamp)) shr, {lo} lo, {hi} hi,
                 try_cast(SEAT_CAPACITY as double) seats, try_cast(SEAT_CAPACITY as double) cap, REPORTING_LINE line
                 from {src} where lower(CARD_TYPE) = 'all card types' and left(SERVICE_DATE, 10) in ({days})
                   and not regexp_matches(coalesce(REPORTING_LINE, ''), 'NSW TrainLink|Southern NSW|Western NSW|North Coast NSW|North West NSW')"""
    else:
        raise ValueError(kind)
    c.sql(f'create or replace temp view {kind.lower()}_raw as {sel}')
    c.sql(f"""create or replace temp table {kind.lower()} as
        with y as (
          select *, (lo + hi) / 2 m, lead(lo) over w lo2, lead(hi) over w hi2, lead((lo + hi) / 2) over w m2,
                 row_number() over w k, count(*) over (partition by sday, trip) n
          from {kind.lower()}_raw where trip is not null and lo is not null and hi is not null and seq is not null and shr is not null
          -- the few calls a trip still lists twice under one sequence number are put in a fixed order, so a rerun gives the same
          window w as (partition by sday, trip order by seq, shr, stop, lo, hi))
        select *, k = n last, k = 1 first,
          case when n = 1 then 0 when k = n then m when k = 1 then 0 else greatest(0, m - m2) end fall,
          case when n = 1 then 0 when k = n then 0 when k = 1 then m2 else greatest(0, m2 - m) end rise,
          case when n = 1 or k = 1 or k = n then 0 else least(m, m2) end exch,
          case when n = 1 then 0 when k = n then lo when k = 1 then 0 else greatest(0, lo - hi2) end alo,
          case when n = 1 or k = 1 then 0 else hi end ahi,
          case when n = 1 then 0 when k = n then 0 when k = 1 then lo2 else greatest(0, lo2 - hi) end blo,
          case when n = 1 or k = n then 0 else hi2 end bhi
        from y""")
    return kind.lower()


def assign_fullness(c, t: str) -> dict:
    """Each line's usual load by kind of day and hour, as the shares of its arrivals at stops (the first stop of a trip left
    out, where nobody is aboard yet) in three of the feed's categories as Transport for NSW defines them for buses, Metro and
    the CBD, South East and Parramatta light rail: MANY_SEATS_AVAILABLE "50% or less than the seating capacity",
    FEW_SEATS_AVAILABLE "equal to or less than the seating capacity", STANDING_ROOM_ONLY "greater than the seating capacity".
    A band of twenty is taken as every whole number in it equally likely, and each arrival is judged against its own
    vehicle's seats. Also the mean load against seats, for lines whose categories have no meaning in people.
    {line: {'seats': median, 'reports': n, kind: {'n': [24], 'shares': [24 × [many, few, standing]], 'perSeat': [24]}}}"""
    rows = c.sql(f"""select line, sday, shr, count(*) n,
                       sum(least(1, greatest(0, (floor(seats / 2) - lo + 1) / (hi - lo + 1)))) many,
                       sum(least(1, greatest(0, (seats - lo + 1) / (hi - lo + 1)))) seated,
                       sum(m / seats) perseat, median(seats) seats
                     from {t} where seats > 0 and not first and line is not null and line <> '' group by all""").fetchall()
    kinds = {d.isoformat(): day_kind(d, SYD_HOLIDAYS) for d in SYD_WEEK}
    out: dict = {}
    for line, sday, h, n, many, seated, perseat, seats in rows:
        x = out.setdefault(line, {'seats': [], 'reports': 0, **{k: {'n': [0] * 24, 'many': [0.0] * 24, 'seated': [0.0] * 24,
                                                                       'perSeat': [0.0] * 24} for k in DAYS}})
        k = x[kinds[str(sday)[:10]]]
        k['n'][h] += n; k['many'][h] += many; k['seated'][h] += seated; k['perSeat'][h] += perseat
        x['reports'] += n
        x['seats'].append((seats, n))
    for line, x in out.items():
        ss = sorted(x['seats'])
        half, acc = sum(n for _, n in ss) / 2, 0
        for v, n in ss:
            acc += n
            if acc >= half:
                x['seats'] = v
                break
        for kd in DAYS:
            k = x[kd]
            k['shares'] = [None if not k['n'][h] else [round(k['many'][h] / k['n'][h], 3),
                                                       round((k['seated'][h] - k['many'][h]) / k['n'][h], 3),
                                                       round(1 - k['seated'][h] / k['n'][h], 3)] for h in range(24)]
            k['perSeat'] = [None if not k['n'][h] else round(k['perSeat'][h] / k['n'][h], 3) for h in range(24)]
            del k['many'], k['seated']
    return out


def assign_reduce(kind: str, mode: str) -> dict:
    """One kind of assignment file for the week, reduced to stop by kind of day by hour, with β fitted to Opal Tap Data.
    Writes <kind>.npz (arrays) and <kind>.json (stops and the fit) in the work folder."""
    import duckdb
    import numpy as np
    c = duckdb.connect()
    c.sql("set threads to 8")
    t = assign_view(c, kind)
    # the stops: the most common name and place each TSN has in the week
    # the commonest name (ties to the first in order) and the median place, which unlike a mean is the same on every run
    stops = c.sql(f"""with nm as (select stop, name, count(*) n from {t} group by all),
                          pick as (select stop, name from nm qualify row_number() over (partition by stop order by n desc, name) = 1)
                       select stop, any_value(pick.name) name, median(lat) lat, median(lon) lon, count(*) visits
                       from {t} join pick using (stop) group by stop order by stop""").fetchall()
    index = {s[0]: i for i, s in enumerate(stops)}
    agg = c.sql(f"""select sday, shr, stop, count(*) services, sum(fall), sum(rise), sum(exch), sum(alo), sum(ahi), sum(blo), sum(bhi), sum(m)
                    from {t} group by all""").fetchnumpy()
    days = [d.isoformat() for d in SYD_WEEK]
    di = np.array([days.index(str(x)[:10]) for x in agg['sday']])
    hi_ = agg['shr'].astype(int)
    si = np.array([index[x] for x in agg['stop']])
    cols = ['services', 'sum(fall)', 'sum(rise)', 'sum(exch)', 'sum(alo)', 'sum(ahi)', 'sum(blo)', 'sum(bhi)', 'sum(m)']
    v = np.stack([agg[k].astype(float) for k in cols], axis=1)
    # β for each day and hour, from the week's tap-ons in all of NSW
    taps = load_json(os.path.join(work_dir('sydney'), 'tap-days.json'))[mode]['All - NSW']
    rise = np.zeros((7, 24)); exch = np.zeros((7, 24)); fall = np.zeros((7, 24))
    np.add.at(rise, (di, hi_), v[:, 2]); np.add.at(exch, (di, hi_), v[:, 3]); np.add.at(fall, (di, hi_), v[:, 1])
    on = np.array([[taps.get(d, [[0, 0]] * 24)[h][0] for h in range(24)] for d in days])
    off = np.array([[taps.get(d, [[0, 0]] * 24)[h][1] for h in range(24)] for d in days])
    # β lies between 0 and 1: nobody can be exchanged who was not aboard on both sides of the stop. Where the rises alone pass
    # the tap-ons, or the rises and every possible exchange fall short of them, the fit stops at its bound and says so.
    beta = np.where(exch > 0, np.clip((on - rise) / np.maximum(exch, 1e-9), 0, 1), 0.0)
    b = beta[di, hi_]
    alight = v[:, 1] + b * v[:, 3]
    board = v[:, 2] + b * v[:, 3]
    # per stop, kind of day and hour: the mean over the days of that kind
    kinds = [DAYS.index(day_kind(d, SYD_HOLIDAYS)) for d in SYD_WEEK]
    ndays = np.bincount(kinds, minlength=3).astype(float)
    ki = np.array([kinds[d] for d in di])
    n = len(stops)
    out = {k: np.zeros((n, 3, 24)) for k in ('services', 'alight', 'board', 'alo', 'ahi', 'blo', 'bhi', 'load')}
    for name, col in (('services', v[:, 0]), ('alight', alight), ('board', board), ('alo', v[:, 4]), ('ahi', v[:, 5]),
                      ('blo', v[:, 6]), ('bhi', v[:, 7]), ('load', v[:, 8])):
        np.add.at(out[name], (si, ki, hi_), col)
    for name in out:
        out[name] /= ndays[None, :, None]
    np.savez_compressed(os.path.join(work_dir('sydney'), f'{kind.lower()}.npz'), **out)
    lines = assign_fullness(c, t)
    stop_lines: dict = defaultdict(dict)
    for stop, line, visits in c.sql(f"select stop, line, count(*) from {t} where line is not null group by all").fetchall():
        stop_lines[stop][line] = visits
    fit = {'days': days, 'beta': beta.round(3).tolist(), 'tapOn': on.tolist(), 'tapOff': off.tolist(),
           'board': (rise + beta * exch).round(0).tolist(), 'alight': (fall + beta * exch).round(0).tolist(),
           'fallOnly': fall.round(0).tolist(), 'riseOnly': rise.round(0).tolist()}
    fit['over'] = int(((rise > on) & (on > 0)).sum())    # day-hours where the rises alone pass the tap-ons
    fit['short'] = int(((beta >= 1) & (rise + exch < on)).sum())   # day-hours where every exchange still falls short
    dump_json(os.path.join(work_dir('sydney'), f'{kind.lower()}.json'),
              {'stops': [{'tsn': s[0], 'name': s[1], 'lat': s[2], 'lon': s[3], 'visits': s[4]} for s in stops], 'fit': fit,
               'lines': lines, 'stopLines': stop_lines})
    tot = lambda a: float(np.nansum(a))
    log(f'  {kind}: {n} stops; week boardings {tot(fit["board"]):.0f} against tap-ons {tot(on):.0f}; '
        f'alightings {tot(fit["alight"]):.0f} against tap-offs {tot(off):.0f}; falls alone {tot(fall):.0f}; '
        f'{fit["over"]} day-hours over, {fit["short"]} short')
    return {'stops': stops, 'arrays': out, 'fit': fit}


# ---- shared by both cities' tables ------------------------------------------------------------------------------------------

ASOF = '2026-12'


class Sources:
    """A file's sources, each once, in the order first used; calling it gives the index."""
    def __init__(self):
        self.list, self.ix = [], {}

    def __call__(self, id_: str, name: str, licence: str, asof: str) -> int:
        if id_ not in self.ix:
            self.ix[id_] = len(self.list)
            self.list.append({'id': id_, 'name': name, 'licence': licence, 'asof': asof})
        return self.ix[id_]


def spread_year(total: float, hours: dict, level: dict, days: dict) -> dict | None:
    """A year's total spread over the mean day of each kind. `hours` gives each kind's day by hour on any scale, `level` how a
    day of that kind stands against the days the hours came from; the result's days, times the days of each kind in the
    year, add up to the total."""
    raw = {k: [h * level[k] for h in hours[k]] for k in DAYS}
    year = sum(days[k] * sum(raw[k]) for k in DAYS)
    if year <= 0:
        return None
    f = total / year
    return {k: [h * f for h in raw[k]] for k in DAYS}


def tap_correction(tp: dict, mode: str, region: str, col: str, frm: str = 'feb2020') -> dict:
    """How the year's days stand against those of `frm` (the February 2020 sample week, or 'week', the assignment files'
    week) in Opal Tap Data for one mode and region: each kind of day's level, and each hour's share of the day. The hour's
    ratio is held between a quarter and four, so that an hour of a few rounded taps cannot swing it."""
    out = {}
    for k in DAYS:
        y, f = tp[mode][region]['year'][k], tp[mode][region][frm][k]
        if not y['days'] or not f['days'] or not sum(f[col]) or not sum(y[col]):
            y, f = tp[mode]['All - NSW']['year'][k], tp[mode]['All - NSW'][frm][k]
        ys, fs = sum(y[col]), sum(f[col])
        out[k] = {'level': ys / fs,
                  'hour': [min(4.0, max(0.25, (y[col][h] / ys) / (f[col][h] / fs))) if f[col][h] > 0 and y[col][h] > 0 else 1.0
                           for h in range(24)]}
    return out


def r1(x):
    """A number for the file: whole people from a hundred up, a tenth below."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return int(round(x)) if x >= 100 else round(float(x), 1)


def profile(days: dict, src: int, basis: str) -> dict:
    return {**{k: [r1(v) for v in days[k]] for k in DAYS}, 'src': src, 'basis': basis}


def per_service(alight: dict, services) -> dict:
    """What one service sets down in each hour: the hour's people over the services that called, null where none did."""
    return {k: [(alight[k][h] / services[i][h]) if services[i][h] > 0 else None for h in range(24)] for i, k in enumerate(DAYS)}


def entrance_list(osm: dict, lat: float, lon: float, name: str, listed: list[dict], reach: float = 250.0) -> list[dict]:
    """A station's entrances as places: the provider's list first, then OpenStreetMap's that are not within 20 m of one of
    those. Their node keys on the network are N's to give; `nodes` is left empty until then."""
    out = list(listed)
    for e in nearest_entrances(osm, lat, lon, reach, name):
        if all(haversine(e['lat'], e['lon'], x['lat'], x['lon']) > 20 for x in listed):
            out.append({'lat': e['lat'], 'lon': e['lon'], 'src': 'osm', 'name': e['ref']})
    return out


# ---- Sydney: one table of stations, stops and wharves -----------------------------------------------------------------------

SYD_INTERCITY = {'Blue Mountains Line', 'Central Coast & Newcastle Line', 'Hunter Line', 'South Coast Line', 'Southern Highlands Line'}
SYD_LR_LINES = ('L2', 'L3', 'L4')   # the light rail lines whose operators define the occupancy categories (not L1, not Newcastle)
SYD_BUS_CUT = 1500                   # bus stop groups with at least this many people off on a mean weekday go in stations.json


def syd_rail_kind(line: str) -> str:
    return 'metro' if 'Metro' in line else 'intercity' if line in SYD_INTERCITY else 'suburban'


def syd_bus_group(name: str) -> str | None:
    """Stands of one interchange share a group: 'Epping Station, Beecroft Rd, Stand F' → 'Epping Station'. Other stops stand
    alone (None)."""
    if re.search(r',\s*Stand\b', name):
        return name.split(',')[0].strip()
    return None


def syd_build():
    """stations.json for Sydney, and the trip-end arrays of every stop, from the reduced files in the work folder."""
    import numpy as np
    w = work_dir('sydney')
    box = bounds('sydney')
    rail = load_json(os.path.join(w, 'rail.json'))
    tp = load_json(os.path.join(w, 'tap-profiles.json'))
    A = {}
    for k in ('roam', 'loam', 'foam', 'boam'):
        j, z = load_json(os.path.join(w, f'{k}.json')), np.load(os.path.join(w, f'{k}.npz'))
        A[k] = {**j, **{n: z[n] for n in z.files}}
    days = rail['days']
    osm = osm_stations('sydney')
    src = Sources()
    lic = 'CC BY 4.0'
    yr = f'{rail["year"][0][:7]} to {rail["year"][1][:7]}'
    wk = f'{SYD_WEEK[0]:%-d} to {SYD_WEEK[-1]:%-d %B %Y}'
    S = {
        'sample': ('tfnsw-station-entries-exits+tfnsw-opal-tap-on-off-samples+tfnsw-opal-tap-data',
                   f"Transport for NSW: entries and exits by month, {yr}, spread over the hours of each kind of day by the "
                   f"station's Opal taps in a sample week (24 February to 1 March 2020, or a 2016 week for a station missing from 2020's), "
                   f"corrected to the year by Opal Tap Data in the provider's regions: our spreading of the provider's count", 'CC BY'),
        'roam': ('tfnsw-station-entries-exits+tfnsw-opal-assignment-models+tfnsw-opal-tap-data',
                 f"Transport for NSW: entries and exits by month, {yr}, spread over the hours by the Rail Opal Assignment Model's "
                 f"loads at the station, {wk}, read as people off and on (for a station missing from the sample weeks): our spreading", lic),
        'loam': ('tfnsw-station-entries-exits+tfnsw-opal-assignment-models+tfnsw-opal-tap-data:lr',
                 f"Transport for NSW: taps on and off by month at the stop, {yr}, spread over the hours by the Light Rail Opal "
                 f"Assignment Model's loads, {wk}, read as people off and on (for a stop missing from the sample weeks): our spreading", lic),
        'foam': ('tfnsw-opal-assignment-models+tfnsw-opal-tap-data:ferry',
                 f"Transport for NSW: the Ferry Opal Assignment Model's loads on arrival at each wharf, {wk}, in bands of twenty, "
                 f"read as people off and on (the fall in the load, and an exchange held each hour to Opal Tap Data's tap-ons), "
                 f"scaled to the year {yr} by Opal Tap Data: our spreading", lic),
        'boam': ('tfnsw-opal-assignment-models+tfnsw-opal-tap-data:bus',
                 f"Transport for NSW: the Bus Opal Assignment Model's loads on arrival at each stop, {wk}, in bands of twenty, "
                 f"read as people off and on (the fall in the load, and an exchange held each hour to Opal Tap Data's tap-ons), "
                 f"scaled to the year {yr} by Opal Tap Data: our spreading", lic),
    }
    S['mixed'] = ('tfnsw-station-entries-exits+tfnsw-opal-tap-on-off-samples+tfnsw-opal-assignment-models+tfnsw-opal-tap-data',
                  f"Transport for NSW: entries and exits (or a light rail stop's taps) by month, {yr}, spread over the hours of each "
                  f"kind of day by the station's Opal taps in a sample week where it has that day, else by the Rail or Light "
                  f"Rail Opal Assignment Model's loads there, {wk}, else by the nearest station's: our spreading", 'CC BY')
    six = {k: src(v[0], v[1], v[2], rail['year'][1][:7] if k in ('sample', 'roam', 'loam', 'mixed') else f'{SYD_WEEK[-1]:%Y-%m}') for k, v in S.items()}
    svc = {k: src(S[k][0] + '+services', re.sub(r': our spreading.*$', '', S[k][1]) + f"; over the services that called in the "
                  f"{'Rail' if k in ('sample', 'roam') else {'mixed': 'Rail or Light Rail', 'loam': 'Light Rail', 'foam': 'Ferry', 'boam': 'Bus'}[k]} Opal "
                  f"Assignment Model's week, {wk}: our spreading", S[k][2], f'{SYD_WEEK[-1]:%Y-%m}') for k in S}

    # TfNSW's list of station entrances (tfnsw-station-entrances-pathways, 2020)
    listed = defaultdict(list)
    for r in read_csv(os.path.join(dl_dir('sydney'), 'stationentrances2020_v4.csv')):
        try:
            listed[station_key(r['Train_Station'])].append({'lat': round(float(r['LAT']), 6), 'lon': round(float(r['LONG']), 6), 'src': 'tfnsw',
                'name': ' '.join(x for x in (r['Street_Name'], r['Street_Type'], r['Entrance_Type'].lower(), ('exit ' + r['Exit_Number']) if r['Exit_Number'] else '') if x)})
        except ValueError:
            pass

    roam_ix = {station_key(s['tsn']): i for i, s in enumerate(A['roam']['stops'])}
    loam_ix = defaultdict(list)
    for i, s in enumerate(A['loam']['stops']):
        loam_ix[station_key(s['name'])].append(i)

    stations, arrays, checks = [], [], {'stations': [], 'outside': [], 'shape': defaultdict(int)}

    # stations and light rail stops: the year's gate counts (or the stop's taps), spread. Each kind of day takes its hours
    # from the assignment model's week at the station where trains called there in every hour from 6 am to 9 pm that day
    # (trackwork empties some days of the week), else from the station's own sample week where
    # that is whole, else from the nearest station that has one of those; the day's size against a weekday comes from the
    # same source as its hours. The sample weeks leave out every quarter-hour of fewer than 18 taps, so a sample is whole
    # only where every hour from 6 am to 9 pm has taps in it; that holds at the busiest stations alone.
    def shapes(r, ix, M):
        mal, mbo, msv = ((M['alight'][ix].sum(0), M['board'][ix].sum(0), M['services'][ix].sum(0)) if ix else (None, None, None))
        smp = r['sample']['profile'] if r['sample'] else None
        res = {}
        for col, mcol, key in (('off', mal, 'alight'), ('on', mbo, 'board')):
            got = {}
            if mcol is not None:
                corr = tap_correction(tp, r['mode'], 'All - NSW', col, 'week')
                for i, k in enumerate(DAYS):
                    if mcol[i].sum() > 0 and all(msv[i][h] > 0 for h in range(6, 21)):
                        got[k] = ('model', list(mcol[i] / mcol[i].sum()), float(mcol[i].sum()) * corr[k]['level'])
            if smp:
                corr = tap_correction(tp, r['mode'], r['region'], col)
                for k in DAYS:
                    if all(smp[k][col][h] > 0 for h in range(6, 21)):
                        hrs = [smp[k][col][h] * corr[k]['hour'][h] for h in range(24)]
                        x = ('sample ' + r['sample']['week'], [v / sum(hrs) for v in hrs], sum(smp[k][col]) * corr[k]['level'])
                        got.setdefault(k, x)
                        got['sample ' + k] = x
            res[key] = got
        return res

    # light rail stops the location list lacks: their place from OpenStreetMap, their TSN the smallest the light rail
    # assignment file gives a stop of that name
    for r in rail['stations']:
        if r['tsn'] is None:
            k = r['key'][3:] if r['key'].startswith('lr ') else r['key']
            pl = [x for x in osm['places'] if norm_name(x['name']) == k and (x['station'] == 'light_rail' or x['railway'] == 'tram_stop')]
            ts = sorted(A['loam']['stops'][i]['tsn'] for i in loam_ix.get(r['key'], []))
            if pl and ts:
                r.update(tsn=ts[0], lat=pl[0]['lat'], lon=pl[0]['lon'], placed='osm')
            else:
                checks['outside'].append(r['name'] + ' (not placed: no light rail stop of that name in OpenStreetMap or the week)')
    rows = []
    for r in rail['stations']:
        if r['tsn'] is None:
            continue
        if not in_box(box, r['lat'], r['lon']):
            checks['outside'].append(r['name'])
            continue
        lr = r['mode'] == 'lightrail'
        M = A['loam' if lr else 'roam']
        ix = loam_ix.get(r['key'], []) if lr else ([roam_ix[r['key']]] if r['key'] in roam_ix else [])
        rows.append((r, lr, M, ix, shapes(r, ix, M)))
    # the size of a day of each kind against a weekday, where a station's own sources cannot give it: Opal Tap Data's for the mode
    allnsw = {m: {col: {k: sum(tp[m]['All - NSW']['year'][k][col]) / sum(tp[m]['All - NSW']['year']['weekday'][col]) for k in DAYS}
                  for col in ('on', 'off')} for m in ('train', 'lightrail')}
    agree = defaultdict(list)
    for r, lr, M, ix, sh in rows:
        # where a whole sample week and the model's week both have a day: how far apart their hours are (half the sum of
        # the differences in each hour's share of the day: 0 the same, 1 nothing in common)
        for key, got in sh.items():
            for k in DAYS:
                if k in got and got[k][0] == 'model' and 'sample ' + k in got:
                    agree[f'{key} {k}'].append((round(0.5 * sum(abs(a - c) for a, c in zip(got[k][1], got['sample ' + k][1])), 3), r['name']))
        out, prov = {}, {}
        for col, key in (('off', 'alight'), ('on', 'board')):
            got = sh[key]
            hours, how = {}, {}
            for k in DAYS:
                if k in got:
                    how[k], shape = got[k][0], got[k][1]
                else:   # the nearest station of the same kind that has this day in a source of its own
                    near = min((x for x in rows if x[1] == lr and k in x[4][key] and x[0] is not r),
                               key=lambda x: haversine(r['lat'], r['lon'], x[0]['lat'], x[0]['lon']))
                    how[k], shape = 'nearest ' + near[0]['registerName'], near[4][key][k][1]
                # the day's size against a weekday, from one source where it has both days, else from Opal Tap Data
                same = [s for s in ('sample', 'model') if k in got and 'weekday' in got and got[k][0].startswith(s) and got['weekday'][0].startswith(s)]
                ratio = (got[k][2] / got['weekday'][2]) if same else allnsw[r['mode']][col][k]
                hours[k] = [x * ratio for x in shape]
            out[key] = spread_year(r['exits'] if key == 'alight' else r['entries'], hours, {k: 1.0 for k in DAYS}, days)
            prov[key] = how
        hw = set(prov['alight'].values()) | set(prov['board'].values())
        how = 'sample' if all(h.startswith('sample') for h in hw) else ('loam' if lr else 'roam') if hw == {'model'} else 'mixed'
        checks['shape'][how] += 1
        msv = M['services'][ix].sum(0) if ix else None
        lines = {}
        for i in ix:
            for ln, n in M['stopLines'].get(M['stops'][i]['tsn'], {}).items():
                lines[ln] = lines.get(ln, 0) + n
        modes = ['lightrail'] if lr else sorted({syd_rail_kind(ln) for ln in lines}) or ['suburban']
        feeds = []
        if lr:
            feeds.append({'adapter': 'tfnsw-lightrail', 'ids': [r['tsn']] + sorted({M['stops'][i]['tsn'] for i in ix} - {r['tsn']}),
                          'names': sorted({r['registerName']} | {M['stops'][i]['name'] for i in ix})})
        else:
            if {'suburban', 'intercity'} & set(modes):
                feeds.append({'adapter': 'tfnsw-trains', 'ids': [r['tsn']], 'names': [r['registerName']]})
            if 'metro' in modes:
                feeds.append({'adapter': 'tfnsw-metro', 'ids': [r['tsn']], 'names': [r['registerName']]})
        s, sv = six[how], svc[how]
        st = {'id': r['tsn'], 'kind': 'stop' if lr else 'station', 'name': r['registerName'], 'modes': modes, 'feeds': feeds,
              'lat': round(r['lat'], 6), 'lon': round(r['lon'], 6), 'nodes': [], 'streetShare': 1.0,
              'alight': profile(out['alight'], s, 'spread'), 'board': profile(out['board'], s, 'spread'),
              'perService': profile(per_service(out['alight'], msv) if msv is not None else {k: [None] * 24 for k in DAYS}, sv, 'spread'),
              'shape': {'alight': prov['alight'], 'board': prov['board']},
              'entrances': [] if lr else entrance_list(osm, r['lat'], r['lon'], r['registerName'], listed.get(r['key'], [])),
              'lines': sorted(lines)}
        stations.append(st)
        checks['stations'].append({'name': r['name'], 'exits': r['exits'], 'entries': r['entries'], 'under50': r['under50'],
                                   'how': how, 'sumExits': sum(days[k] * sum(v or 0 for v in st['alight'][k]) for k in DAYS),
                                   'sumEntries': sum(days[k] * sum(v or 0 for v in st['board'][k]) for k in DAYS)})
        arrays.append({'id': r['tsn'], 'kind': st['kind'], 'name': st['name'], 'lat': r['lat'], 'lon': r['lon'], 'src': s,
                       'alight': out['alight'], 'board': out['board'], 'bounds': None, 'services': msv, 'street': 1.0})

    # wharves and bus stops: the assignment files, read as people off and on, scaled from the week to the year
    reg = syd_register()
    for kind, mode in (('foam', 'ferry'), ('boam', 'bus')):
        M = A[kind]
        lv = {col: tap_correction(tp, mode, 'All - NSW', col, 'week') for col in ('on', 'off')}
        scale_on = np.array([lv['on'][k]['level'] for k in DAYS])[:, None]
        groups: dict = defaultdict(list)
        for i, s in enumerate(M['stops']):
            if s['lat'] is None or not in_box(box, s['lat'], s['lon']):
                continue
            g = (re.sub(r'\s+Wharf\s+\d+$', ' Wharf', s['name']) if kind == 'foam' else (syd_bus_group(s['name']) or s['tsn']))
            groups[g].append(i)
            # every stop, for the arrays
            arrays.append({'id': s['tsn'], 'kind': 'wharf' if kind == 'foam' else 'stop', 'name': s['name'], 'lat': s['lat'], 'lon': s['lon'],
                           'src': six[kind], 'alight': {k: list(M['alight'][i][j] * scale_on[j, 0]) for j, k in enumerate(DAYS)},
                           'board': {k: list(M['board'][i][j] * scale_on[j, 0]) for j, k in enumerate(DAYS)},
                           'bounds': {n: M[n][i] * scale_on for n in ('alo', 'ahi', 'blo', 'bhi')}, 'services': M['services'][i]})
        # a bus group's stands must lie together: one far from the rest is its own stop
        for g, ix in list(groups.items()):
            if kind == 'boam' and len(ix) > 1:
                la = float(np.median([M['stops'][i]['lat'] for i in ix])); lo = float(np.median([M['stops'][i]['lon'] for i in ix]))
                far = [i for i in ix if haversine(la, lo, M['stops'][i]['lat'], M['stops'][i]['lon']) > 400]
                for i in far:
                    groups[g].remove(i)
                    groups[M['stops'][i]['tsn']] = [i]
        for g, ix in groups.items():
            al = M['alight'][ix].sum(0) * scale_on
            if kind == 'boam' and al[0].sum() < SYD_BUS_CUT:
                continue
            bo = M['board'][ix].sum(0) * scale_on
            sv = M['services'][ix].sum(0)
            la = float(np.mean([M['stops'][i]['lat'] for i in ix])); lo = float(np.mean([M['stops'][i]['lon'] for i in ix]))
            tsns = sorted(M['stops'][i]['tsn'] for i in ix)
            names = sorted({M['stops'][i]['name'] for i in ix})
            if kind == 'foam':
                rr = reg.get('wharf ' + norm_name(g))
                name = g
                sid = rr['tsn'] if rr else 'wharf:' + tsns[0]
                feed = {'adapter': 'tfnsw-ferries', 'ids': ([rr['tsn']] if rr else []) + tsns,
                        'names': sorted({g, re.sub(r'\s+Wharf$', '', g)} | set(names))}
                lines = sorted({ln for i in ix for ln in M['stopLines'].get(M['stops'][i]['tsn'], {})})
            else:
                name = g if not g.isdigit() else re.sub(r',\s*[A-Z][A-Z \-\']+$', '', names[0])
                sid = 'bus:' + tsns[0]
                feed = {'adapter': 'tfnsw-buses', 'ids': tsns, 'names': sorted({re.sub(r',\s*[A-Z][A-Z \-\']+$', '', n) for n in names})}
                lines = sorted({ln for i in ix for ln in M['stopLines'].get(M['stops'][i]['tsn'], {})})
            ad = {k: list(al[j]) for j, k in enumerate(DAYS)}
            stations.append({'id': sid, 'kind': 'wharf' if kind == 'foam' else 'stop', 'name': name,
                             'modes': ['ferry' if kind == 'foam' else 'bus'], 'feeds': [feed], 'lat': round(la, 6), 'lon': round(lo, 6),
                             'nodes': [], 'alight': profile(ad, six[kind], 'spread'),
                             'board': profile({k: list(bo[j]) for j, k in enumerate(DAYS)}, six[kind], 'spread'),
                             'perService': profile(per_service(ad, sv), svc[kind], 'spread'), 'entrances': [], 'lines': lines})
    checks['shape'] = dict(checks['shape'])
    checks['sampleAgainstModel'] = {k: {'stations': len(v), 'median': sorted(v)[len(v) // 2][0], 'worst': sorted(v)[-3:]}
                                    for k, v in agree.items()}
    return {'stations': stations, 'arrays': arrays, 'checks': checks, 'src': src, 'A': A, 'tp': tp, 'days': days}


# the bus networks inside the box. School routes share numbers with regular ones ('2514_161' and '2508_161'), and the bus file
# names a route by its number alone, so a number takes its school routes' ids only where it has no regular route
SYD_BUS_NETWORKS = {'Sydney Buses Network', 'Blue Mountains Buses Network', 'Temporary Buses', 'Unknown Description'}
SYD_LINE_MIN = 500   # a line's fullness is kept where the week has at least this many arrivals at stops behind it


def syd_fullness(b: dict, src: Sources) -> tuple[dict, dict]:
    """The usual fullness for stations.json, and the loads of lines whose categories mean nothing in people (kept in .geo)."""
    import numpy as np
    A = b['A']
    wk = f'{SYD_WEEK[0]:%-d} to {SYD_WEEK[-1]:%-d %B %Y}'
    defined = src('tfnsw-gtfsr-occupancy:definitions+tfnsw-opal-assignment-models',
                  "Transport for NSW's realtime documents for buses (Bus Technical Document v4.4, 1.25.1.6), Sydney Metro (M1 guide "
                  "v1.1, 1.24) and the CBD and South East and Parramatta light rail (L2, L3, L4): MANY_SEATS_AVAILABLE is 50% of the "
                  "seats or fewer aboard, FEW_SEATS_AVAILABLE the seats or fewer, STANDING_ROOM_ONLY more than the seats; the other "
                  f"four unused. Seats: the median vehicle's in the Opal assignment files of {wk}", 'CC BY 4.0', '2026-11')
    none = src('tfnsw-gtfsr-occupancy:none',
               "Transport for NSW's realtime documents: Sydney Trains' (v3.7) uses the categories without adopting their exact "
               "meaning, and Sydney Ferries', the Manly Fast Ferry's and the Inner West light rail's (L1) leave them undefined in "
               "people", 'CC BY 4.0', '2026-11')
    lsrc = src('tfnsw-opal-assignment-models:fullness',
               f"Transport for NSW: the Bus, Rail and Light Rail Opal Assignment Models' loads on arrival at each stop, {wk}, in bands "
               "of twenty, each against that vehicle's seats in the categories as defined (every number in a band taken as "
               "equally likely; a trip's first stop left out): our reading of the provider's model", 'CC BY 4.0', '2026-11')

    def seats_of(lines: dict, keep) -> float:
        pairs = sorted((x['seats'], x['reports']) for ln, x in lines.items() if keep(ln))
        half, acc = sum(n for _, n in pairs) / 2, 0
        for v, n in pairs:
            acc += n
            if acc >= half:
                return v
        return float('nan')

    box = bounds('sydney')
    in_box_lines = set()
    for i, s in enumerate(A['boam']['stops']):
        if s['lat'] is not None and in_box(box, s['lat'], s['lon']):
            in_box_lines.update(A['boam']['stopLines'].get(s['tsn'], {}))
    seats = {'bus': seats_of(A['boam']['lines'], lambda ln: ln in in_box_lines),
             'metro': seats_of(A['roam']['lines'], lambda ln: 'Metro' in ln),
             'lightrail': seats_of(A['loam']['lines'], lambda ln: ln in SYD_LR_LINES)}

    def rng(s: float):
        h = int(s // 2)
        return [None, [0, h], [h + 1, int(s)], [int(s) + 1, None], None, None, None]

    people = {k: {'range': rng(v), 'src': defined} for k, v in seats.items()}
    for k in ('suburban', 'intercity', 'ferry'):
        people[k] = {'range': [None] * 7, 'src': none}

    # the timetable's route ids for each route number (the bus feed names a line by route id, '2508_161')
    ids, school = defaultdict(list), defaultdict(list)
    with zipfile.ZipFile(os.path.join(ROOT, '.geo', 'sydney', 'misc', 'gtfs.zip')) as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt'), encoding='utf-8-sig')):
            if r['route_desc'] in SYD_BUS_NETWORKS:
                ids[r['route_short_name']].append(r['route_id'])
            elif r['route_desc'] == 'School Buses':
                school[r['route_short_name']].append(r['route_id'])
    for k, v in school.items():
        if k not in ids:
            ids[k] = v

    def entry(line: str, mode: str, x: dict) -> dict:
        def two(v):   # shares to two places that still sum to one
            a = round(min(1.0, max(0.0, v[0])), 2)
            b_ = round(min(max(0.0, v[1]), 1 - a), 2)
            return [0, a, b_, round(max(0.0, 1 - a - b_), 2), 0, 0, 0]
        # beside each cell, the arrivals it rests on, summed over the week's days of that kind (they add to the reports)
        return {'line': line, 'mode': mode, **{k: [None if v is None else two(v) for v in x[k]['shares']] for k in DAYS},
                'reports': int(x['reports']), 'src': lsrc,
                'arrivals': {k: [None if v is None else int(n) for v, n in zip(x[k]['shares'], x[k]['n'])] for k in DAYS}}

    lines, unmatched = [], []
    for ln, x in sorted(A['boam']['lines'].items()):
        if ln not in in_box_lines or x['reports'] < SYD_LINE_MIN:
            continue
        if not ids.get(ln):
            unmatched.append(ln)
            continue
        for rid in sorted(ids.get(ln, [])):
            lines.append(entry(rid, 'bus', x))
    for ln, x in A['roam']['lines'].items():
        if 'Metro' in ln:
            lines.append(entry('M1', 'metro', x))
    for ln in SYD_LR_LINES:
        if ln in A['loam']['lines']:
            lines.append(entry(ln, 'lightrail', A['loam']['lines'][ln]))
    # lines whose categories mean nothing in people: their mean load against seats, kept for the record
    kept = {'asof': ASOF, 'week': [SYD_WEEK[0].isoformat(), SYD_WEEK[-1].isoformat()],
            'what': 'mean load on arrival against seats, by kind of day and hour, from the Opal assignment files',
            'lines': {f'{kind}:{ln}': {'seats': x['seats'], 'reports': x['reports'], **{k: x[k]['perSeat'] for k in DAYS}}
                      for kind in ('roam', 'foam', 'loam') for ln, x in A[kind]['lines'].items()
                      if not (kind == 'roam' and 'Metro' in ln) and not (kind == 'loam' and ln in SYD_LR_LINES)}}
    return ({'categories': list(OCCUPANCY), 'people': people, 'lines': lines},
            {'kept': kept, 'seats': seats, 'unmatchedRoutes': unmatched})


OCCUPANCY = ('EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL',
             'NOT_ACCEPTING_PASSENGERS')


def syd_checks(b: dict) -> dict:
    """The checks the hand-over reports: totals, the samples against the model, the 2023 typical day, the six centres."""
    import numpy as np
    A, out = b['A'], {}
    st = b['checks']['stations']
    out['totals'] = {'stations': len(st), 'exits': sum(x['exits'] for x in st), 'rebuiltExits': round(sum(x['sumExits'] for x in st)),
                     'entries': sum(x['entries'] for x in st), 'rebuiltEntries': round(sum(x['sumEntries'] for x in st)),
                     'offByOverTwoPercent': [x['name'] for x in st if x['exits'] and abs(x['sumExits'] / x['exits'] - 1) > 0.02],
                     'lessThan50Months': sum(x['under50'] for x in st)}
    # the 2023 typical day, in its four bands, against our weekday
    rows = xlsx_rows(os.path.join(dl_dir('sydney'), 'train-station-entries-and-exits-version-2.2.xlsx'), 2)
    head, latest = rows[0], {}
    for r in rows[1:]:
        if len(r) >= 12 and r[0] and r[0].isdigit():
            if r[0] >= latest.get(station_key(r[1]), ('0',))[0]:
                latest[station_key(r[1])] = (r[0], r)
    bands = [(6, 10), (10, 15), (15, 19), (19, 30)]
    diffs, level = {'entries': [], 'exits': []}, []
    for s in b['stations']:
        if s['kind'] != 'station':
            continue
        x = latest.get(station_key(s['name']))
        if not x:
            continue
        r = x[1]
        for j, key, prof in ((0, 'entries', s['board']), (1, 'exits', s['alight'])):
            try:
                theirs = [float(r[2 + 2 * i + j]) for i in range(4)]
            except ValueError:
                continue
            day = [v or 0 for v in prof['weekday']]
            ours = [sum(day[h % 24] for h in range(a, z)) for a, z in bands]
            if sum(theirs) > 0 and sum(ours) > 0:
                diffs[key].append(max(abs(o / sum(ours) - t / sum(theirs)) for o, t in zip(ours, theirs)))
                if key == 'exits':
                    level.append(sum(ours) / float(r[11]) if r[11].replace('.', '').isdigit() and float(r[11]) > 0 else None)
    out['typicalDay2023'] = {'year': max(v[0] for v in latest.values()), 'stations': len(diffs['exits']),
                             'medianLargestBandShareDiff': {k: round(float(np.median(v)), 3) for k, v in diffs.items() if v},
                             'over10PointsShareDiff': {k: int(sum(1 for d in v if d > 0.10)) for k, v in diffs.items()},
                             'medianWeekdayExitsAgainst2023': round(float(np.median([v for v in level if v])), 3)}
    # the sample weeks against the model, where a sample is whole
    out['sampleAgainstModel'] = b['checks'].get('sampleAgainstModel')
    # the bus estimate in the six centres of Opal Tap Data, by the postcode that begins each stop's TSN
    taps = load_json(os.path.join(work_dir('sydney'), 'tap-days.json'))
    days = [x.isoformat() for x in SYD_WEEK]
    centres = {}
    for kind, mode in (('boam', 'bus'), ('foam', 'ferry'), ('loam', 'lightrail')):
        M = A[kind]
        res = {}
        for reg, x in TAP_REGIONS.items():
            if kind == 'boam':
                ix = [i for i, s in enumerate(M['stops']) if s['tsn'][:4] in x['postcodes']]
            elif kind == 'foam':
                names = {norm_name(w) for w in x['wharves']}
                ix = [i for i, s in enumerate(M['stops']) if norm_name(re.sub(r'\s+Wharf\s+\d+$', '', s['name'])) in names]
            else:
                ix = [i for i, s in enumerate(M['stops']) if reg == 'Sydney CBD' and s['tsn'][:4] == '2000']
            if not ix:
                continue
            on = sum(sum(h[0] for h in taps[mode][reg][dd]) for dd in days if dd in taps[mode].get(reg, {}))
            off = sum(sum(h[1] for h in taps[mode][reg][dd]) for dd in days if dd in taps[mode].get(reg, {}))
            nd = np.bincount([DAYS.index(day_kind(x_, SYD_HOLIDAYS)) for x_ in SYD_WEEK], minlength=3)[:, None]
            bo = float((M['board'][ix].sum(0) * nd).sum()); al = float((M['alight'][ix].sum(0) * nd).sum())
            res[reg] = {'stops': len(ix), 'board': round(bo), 'tapOn': on, 'alight': round(al), 'tapOff': off,
                        'boardRatio': round(bo / on, 3) if on else None, 'alightRatio': round(al / off, 3) if off else None}
        centres[mode] = res
    out['centres'] = centres
    # how wide the bus bounds are: a stop's weekday total and its bounds
    M = A['boam']
    est, lo, hi = M['alight'][:, 0].sum(1), M['alo'][:, 0].sum(1), M['ahi'][:, 0].sum(1)
    ok = est >= 50
    out['busBounds'] = {'stopsWithFiftyOrMore': int(ok.sum()),
                        'medianLowAgainstEstimate': round(float(np.median(lo[ok] / est[ok])), 3),
                        'medianHighAgainstEstimate': round(float(np.median(hi[ok] / est[ok])), 3),
                        'weekdayAlightAllStops': round(float((M['alight'][:, 0].sum()))),
                        'weekdayLowAllStops': round(float(lo.sum())), 'weekdayHighAllStops': round(float(hi.sum()))}
    out['fits'] = {k: {'beta': A[k]['fit']['beta'], 'over': A[k]['fit'].get('over'), 'short': A[k]['fit'].get('short')} for k in A}
    return out


def ends_arrays(city: str, rows: list[dict], sources: list[dict], notes: dict, made: str):
    """The trip-end arrays of every stop (.geo/<city>/movement/stops.npz, not committed) and their manifest
    (shared/movement/<city>/ends.stops.manifest.json, committed)."""
    import numpy as np
    n = len(rows)
    arr = {k: np.full((n, 3, 24), np.nan, dtype=np.float32) for k in ('alight', 'board', 'alightLo', 'alightHi', 'boardLo', 'boardHi', 'services')}
    arr['streetShare'] = np.array([np.nan if r.get('street') is None else r['street'] for r in rows], dtype=np.float32)
    for i, r in enumerate(rows):
        for j, k in enumerate(DAYS):
            if r['alight']:
                arr['alight'][i, j] = r['alight'][k]
            if r.get('board'):
                arr['board'][i, j] = r['board'][k]
        if r.get('bounds'):
            for a, bkey in (('alightLo', 'alo'), ('alightHi', 'ahi'), ('boardLo', 'blo'), ('boardHi', 'bhi')):
                arr[a][i] = r['bounds'][bkey]
        if r.get('services') is not None:
            arr['services'][i] = r['services']
    path = os.path.join(out_dir(city), 'stops.npz')
    np.savez_compressed(path, id=np.array([r['id'] for r in rows]), kind=np.array([r['kind'] for r in rows]),
                        name=np.array([r['name'] for r in rows]), lat=np.array([r['lat'] for r in rows]),
                        lon=np.array([r['lon'] for r in rows]), src=np.array([r['src'] for r in rows], dtype=np.int16),
                        basis=np.array([r.get('basis', 'spread') for r in rows]), **arr)
    kinds = defaultdict(int)
    for r in rows:
        kinds[r['kind']] += 1
    manifest = {
        'asof': ASOF, 'made': made, 'file': f'.geo/{city}/movement/stops.npz', 'rows': n, 'byKind': dict(kinds),
        'days': list(DAYS), 'hours': 'hour of the day, 0 to 23, local time',
        'arrays': {
            'id': 'the stop: a station or stop group id as in stations.json, or a stop id of the timetable',
            'kind': 'station, stop or wharf', 'name': 'the provider\'s name', 'lat': 'degrees', 'lon': 'degrees',
            'src': 'an index into sources', 'basis': 'count, model or spread, as stations.json uses them',
            'alight': '[rows, 3 kinds of day, 24 hours]: people leaving vehicles there in the hour, on the mean day of that kind',
            'board': 'the same for people boarding',
            'alightLo': 'where a row is read from loads in bands (Sydney\'s buses and wharves): the fewest who can have got off, by the bands alone',
            'alightHi': 'and the most', 'boardLo': 'the same for boarding', 'boardHi': 'and the most',
            'services': 'vehicles calling in the hour on the mean day of that kind, where a source gives them',
            'streetShare': '[rows]: the share of a station\'s people who pass its gates, the rest changing vehicles inside (1 where alight and board are gate counts already)',
        },
        'nan': 'a value no source gives', 'sources': sources, 'notes': notes}
    dump_json(os.path.join(shared_dir(city), 'ends.stops.manifest.json'), manifest, compact=False)
    log(f'  {path}: {n} stops, {os.path.getsize(path) / 1e6:.1f} MB')


def stations_file(city: str, stations: list[dict], sources: list[dict], fullness: dict | None, venues: list[dict] | None = None):
    order = {'station': 0, 'stop': 1, 'wharf': 2}
    stations = sorted(stations, key=lambda s: (order[s['kind']], 'bus' in s['modes'], s['name'], s['id']))
    x = {'asof': ASOF, 'sources': sources, 'stations': stations, **({'fullness': fullness} if fullness else {}),
         **({'venues': venues} if venues is not None else {})}
    path = os.path.join(shared_dir(city), 'stations.json')
    dump_json(path, x)
    log(f'  {path}: {len(stations)} stations, stops and wharves, {os.path.getsize(path) / 1e6:.2f} MB')


def syd_reduce():
    syd_reduce_rail()
    for kind, mode in (('LOAM', 'lightrail'), ('FOAM', 'ferry'), ('ROAM', 'train'), ('BOAM', 'bus')):
        assign_reduce(kind, mode)


# Names Sydney's live feeds gave a stop from 7:45 to 9:05 am on Tuesday 8 December 2026 that the files behind the table do not
# carry, each by the entry its vehicles were at (docs/active-travel/handoff-stations.md, 8 December): the light rail feed names
# five stops by the station beside them, and the ferry feed numbers Circular Quay's wharves. Keyed by the entry's id, with its name
# to check that a later bake still means the same stop. The feed gives a name and no id.
SYD_FEED_NAMES = {
    'tfnsw-ferries': {
        ('wharf:2000212', 'Circular Quay Wharf'): ['Circular Quay Wharf 2', 'Circular Quay Wharf 3', 'Circular Quay Wharf 4',
                                                  'Circular Quay Wharf 5'],
    },
    'tfnsw-lightrail': {
        ('2000447', 'Central Chalmers Street Light Rail'): ['Central Station'],
        ('2000458', 'Town Hall Light Rail'): ['Town Hall Station'],
        ('2000454', 'Wynyard Light Rail'): ['Wynyard Station'],
        ('2000449', 'Circular Quay Light Rail'): ['Circular Quay Station'],
        ('2145587', 'Westmead Light Rail'): ['Westmead Station'],
    },
}


def syd_feed_names(stations: list[dict]):
    """Give each entry the names the live feeds were seen to give it, and fail if a name would then stand for two entries."""
    for adapter, add in SYD_FEED_NAMES.items():
        for (sid, name), names in add.items():
            hit = [f for s in stations if s['id'] == sid and s['name'] == name for f in s['feeds'] if f['adapter'] == adapter]
            if len(hit) != 1:
                raise SystemExit(f'{adapter}: no single entry {sid} named {name!r} for {names}')
            hit[0]['names'] = sorted(set(hit[0]['names']) | set(names))
        held = Counter(n for s in stations for f in s['feeds'] if f['adapter'] == adapter for n in set(f['names']))
        twice = sorted(n for ns in add.values() for n in ns if held[n] > 1)
        if twice:
            raise SystemExit(f'{adapter}: {twice} would stand for more than one entry')


def syd_write():
    b = syd_build()
    syd_feed_names(b['stations'])
    src = b['src']
    fullness, kept = syd_fullness(b, src)
    checks = syd_checks(b)
    checks['fullness'] = {'seats': kept['seats'], 'unmatchedRoutes': kept['unmatchedRoutes'], 'lines': len(fullness['lines']),
                          'lineSeats': {f'{k}:{ln}': x['seats'] for k in ('roam', 'loam', 'foam') for ln, x in b['A'][k]['lines'].items()}}
    checks['shape'] = b['checks']['shape']
    checks['outside'] = b['checks']['outside']
    checks['busGroups'] = sum(1 for s in b['stations'] if 'bus' in s['modes'])
    dump_json(os.path.join(out_dir('sydney'), 'fullness-kept.json'), kept['kept'], compact=False)
    venues = mark_venues('sydney', b['stations'], src)
    dump_json(os.path.join(work_dir('sydney'), 'checks.json'), checks, compact=False)
    stations_file('sydney', b['stations'], src.list, fullness, venues)
    notes = {
        'stations': "A station's alight and board are its gates' exits and entries, not people changing trains inside them.",
        'buses': ("A bus stop's and a wharf's alight and board are read from the provider's loads in bands of twenty: the fall "
                  "across a stop, and an exchange fitted each hour so that the week's boardings meet Opal Tap Data's tap-ons. "
                  "alightLo and alightHi bound who can have got off by the bands alone."),
        'week': f'The assignment files are of {SYD_WEEK[0]} to {SYD_WEEK[-1]}, scaled to the year by Opal Tap Data for each kind of day.',
        'cut': f'stations.json carries every station, light rail stop and wharf, and bus stop groups with {SYD_BUS_CUT} or more people off on a mean weekday; these arrays carry every stop.',
    }
    ends_arrays('sydney', b['arrays'], src.list, notes, 'python -I tools/movement/stops.py sydney write')
    log('  checks: ' + json.dumps({k: checks[k] for k in ('totals', 'typicalDay2023', 'busBounds', 'shape')}, default=str)[:3000])


# =========================================================================================================================
# Melbourne
# =========================================================================================================================

TVP = 'https://opendata.transport.vic.gov.au/dataset'
MEL_COUNTS = 'train_service_passenger_counts_fy_2024_2025.csv'
MEL_FILES = {
    # every train at every station on every day of 2024-25, from the department's model (tv-train-service-passenger-counts)
    MEL_COUNTS: (f'{TVP}/46b559b9-1846-4bf9-8ca6-fa4458f090ba/resource/3efba881-89bc-40f9-8e82-c1b433dd1422/download/{MEL_COUNTS}', 2837419169),
    # average daily boardings by month, day of the week, kind of day and mode (tv-monthly-average-patronage-day-type)
    'monthly_average_patronage_by_day_type_and_by_mode.csv': (f'{TVP}/c2ebbb89-0098-48b0-a5a4-4af219b8bb28/resource/c2f1279b-c414-4371-a12e-e1cc5836ee1a/download/monthly_average_patronage_by_day_type_and_by_mode.csv', None),
    # station entries for 2024-25 with five time bands (tv-metro-station-entries): the check on the train counts' level
    'annual_metropolitan_train_station_entries_fy_2024_2025.csv': (f'{TVP}/2fa2cdfa-84f1-455e-b6c9-058b92774b34/resource/c9507eb5-aa48-4a43-aa09-c10a24d1f2fe/download/annual_metropolitan_train_station_entries_fy_2024_2025.csv', None),
}
# The timetable (ptv-gtfs-schedule): the bake keeps it at .geo/melbourne/misc/ptv-gtfs.zip; fetched here only if it is not.
MEL_TIMETABLE = 'https://data.ptv.vic.gov.au/downloads/gtfs.zip'


def mel_timetable() -> str:
    for p in (os.path.join(ROOT, '.geo', 'melbourne', 'misc', 'ptv-gtfs.zip'), os.path.join(dl_dir('melbourne'), 'ptv-gtfs.zip')):
        if os.path.exists(p):
            return p
    return fetch(MEL_TIMETABLE, os.path.join(dl_dir('melbourne'), 'ptv-gtfs.zip'))


def mel_fetch():
    for name, (url, size) in MEL_FILES.items():
        fetch(url, os.path.join(dl_dir('melbourne'), name), size)
    mel_timetable()
    venue_fetch('melbourne')


# ---- Melbourne: reduce ----------------------------------------------------------------------------------------------------

# The train counts' kinds of day: school holidays are weekdays, public holidays keep Sunday's rhythm (as in Sydney).
MEL_KIND_SQL = """case when Day_Type in ('Normal Weekday', 'School Holiday') then 0 when Day_Type = 'Saturday' then 1 else 2 end"""
# One day of each kind in the timetable's first full week, none of them a holiday: the services that run that day
MEL_DATES = {'weekday': dt.date(2026, 12, 9), 'saturday': dt.date(2026, 12, 12), 'sunday': dt.date(2026, 12, 13)}
# The timetable's folders: 1 V/Line, 2 Metro Trains, 3 trams, 4 metropolitan buses (server/src/adapters/transit/_ptv.ts)
MEL_FOLDERS = {'1': 'intercity', '2': 'suburban', '3': 'tram', '4': 'bus'}
MEL_ADAPTER = {'1': 'tv-gtfsr-vline', '2': 'tv-gtfsr-metro-train', '3': 'tv-gtfsr-tram', '4': 'tv-gtfsr-bus'}
MEL_BUS_KEEP = 150   # the bus stop groups with the most people off on a mean weekday that go in stations.json


def stop_label(name: str) -> str:
    """The name the Victorian vehicle adapters give a stop (_ptv.ts stopLabel): 'X Railway Station' → 'X Station',
    'Glenferrie Rd/Wattletree Rd #45' → 'Glenferrie Rd/Wattletree Rd (stop 45)'."""
    m = re.match(r'^(.*?)\s*#(\w+)$', name)
    return f'{m.group(1)} (stop {m.group(2)})' if m else re.sub(r' Railway Station$', ' Station', name)


def mel_counts():
    """The train counts streamed once: each station's boardings and alightings by kind of day and quarter-hour, the mean day
    of each kind over 2024-25, with the trains that called. A service with every count zero has, in the department's words,
    no patronage data source: it is left out, and each station's quarter-hour is scaled by the calls it stands for."""
    import duckdb
    import numpy as np
    c = duckdb.connect()
    c.sql('set threads to 8')
    src = f"read_csv('{os.path.join(dl_dir('melbourne'), MEL_COUNTS)}', header=true)"
    c.sql(f"""create temp table t as select Business_Date d, Day_Type, Mode, Train_Number, Line_Name line, Station_Name stn,
              Station_Latitude lat, Station_Longitude lon, Stop_Sequence_Number seq, {MEL_KIND_SQL} kind,
              hour(coalesce(Arrival_Time_Scheduled, Departure_Time_Scheduled)) h,
              minute(coalesce(Arrival_Time_Scheduled, Departure_Time_Scheduled)) // 15 q, Passenger_Boardings b, Passenger_Alightings a,
              Passenger_Arrival_Load al from {src}""")
    untimed = c.sql("select count(*), sum(b + a) from t where h is null").fetchall()[0]
    c.sql("delete from t where h is null")
    c.sql("""create temp table svc as select d, Mode, Train_Number, max(b + a + al) = 0 nodata, count(*) n from t group by all""")
    zero = c.sql("select Mode, count(*), count(*) filter (where nodata), sum(n) filter (where nodata), sum(n) from svc group by all").fetchall()
    ndays = dict(c.sql(f"select kind, count(distinct d) from t group by all").fetchall())
    stations = c.sql("""select stn, avg(lat), avg(lon), list(distinct Mode), list(distinct line) from t group by stn order by stn""").fetchall()
    ix = {s[0]: i for i, s in enumerate(stations)}
    agg = c.sql("""select stn, kind, h * 4 + q slot, count(*) calls, count(*) filter (where not nodata) callsData,
                   sum(b) filter (where not nodata) b, sum(a) filter (where not nodata) a
                   from t join svc using (d, Mode, Train_Number) group by all""").fetchnumpy()
    n = len(stations)
    arr = {k: np.zeros((n, 3, 96)) for k in ('board', 'alight', 'calls', 'callsData')}
    si = np.array([ix[x] for x in agg['stn']]); ki = agg['kind'].astype(int); qi = agg['slot'].astype(int)
    for k, col in (('calls', 'calls'), ('callsData', 'callsData'), ('board', 'b'), ('alight', 'a')):
        np.add.at(arr[k], (si, ki, qi), np.nan_to_num(agg[col].astype(float)))
    scale = np.where(arr['callsData'] > 0, arr['calls'] / np.maximum(arr['callsData'], 1), 1.0)
    nd = np.array([ndays.get(i, 0) for i in range(3)], dtype=float)[None, :, None]
    for k in ('board', 'alight'):
        arr[k] = arr[k] * scale / nd
    arr['calls'] = arr['calls'] / nd
    # each line's usual load arriving at each station, by kind of day and hour, for the day the feed reports fullness
    loads = c.sql("""select line, stn, kind, h, avg(al), count(*) from t join svc using (d, Mode, Train_Number)
                     where not nodata group by all""").fetchall()
    kept: dict = {}
    for line, stn, kind, h, al, cnt in loads:
        x = kept.setdefault(line, {}).setdefault(stn, {k: [None] * 24 for k in DAYS})
        x[DAYS[kind]][h] = round(al, 1)
    np.savez_compressed(os.path.join(work_dir('melbourne'), 'counts.npz'), **{k: arr[k] for k in ('board', 'alight', 'calls')})
    dump_json(os.path.join(work_dir('melbourne'), 'counts.json'), {
        'year': ['2024-07-01', '2025-06-30'], 'days': {DAYS[k]: v for k, v in ndays.items()},
        'stations': [{'name': s[0], 'lat': s[1], 'lon': s[2], 'modes': sorted(s[3]), 'lines': sorted(s[4])} for s in stations],
        'noData': [{'mode': z[0], 'services': z[1], 'zero': z[2], 'zeroCalls': z[3], 'calls': z[4]} for z in zero],
        'untimed': {'rows': untimed[0], 'people': untimed[1]}})
    dump_json(os.path.join(out_dir('melbourne'), 'fullness-kept.json'), {
        'asof': ASOF, 'year': '2024-25', 'what': ("each line's mean load arriving at each station, by kind of day and hour, from "
        "the department's train counts (services with no data source left out); Victoria's feeds give the categories no meaning "
        "in people, so these wait for the day they report fullness"), 'lines': kept}, compact=True)
    log(f'  train counts: {n} stations; services without data {zero}; days {ndays}')


def mel_unpack():
    """The timetable's train, tram and metropolitan bus folders, unpacked once into the work folder."""
    z = zipfile.ZipFile(mel_timetable())
    for f in MEL_FOLDERS:
        d = os.path.join(work_dir('melbourne'), 'gtfs', f)
        if os.path.exists(os.path.join(d, 'stop_times.txt')):
            continue
        os.makedirs(d, exist_ok=True)
        inner = zipfile.ZipFile(io.BytesIO(z.read(f'{f}/google_transit.zip')))
        for n in ('stops.txt', 'routes.txt', 'trips.txt', 'stop_times.txt', 'calendar.txt', 'calendar_dates.txt'):
            if n in inner.namelist():
                with inner.open(n) as i, open(os.path.join(d, n), 'wb') as o:
                    while True:
                        b = i.read(1 << 20)
                        if not b:
                            break
                        o.write(b)


def mel_visits():
    """Each stop's services in the timetable, by kind of day and hour (one day of each kind, MEL_DATES): calls, and calls at
    which people can board (not a trip's last stop) and alight (not its first)."""
    import duckdb
    import numpy as np
    mel_unpack()
    c = duckdb.connect()
    c.sql('set threads to 8')
    out = {}
    for f in MEL_FOLDERS:
        d = os.path.join(work_dir('melbourne'), 'gtfs', f)
        rd = lambda n: f"read_csv('{os.path.join(d, n)}', header=true, all_varchar=true)"
        parts = []
        for i, (k, day) in enumerate(MEL_DATES.items()):
            dow = day.strftime('%A').lower()
            ymd = day.strftime('%Y%m%d')
            parts.append(f"""select service_id, {i} kind from {rd('calendar.txt')} where {dow} = '1' and start_date <= '{ymd}' and end_date >= '{ymd}'
                             and service_id not in (select service_id from {rd('calendar_dates.txt')} where date = '{ymd}' and exception_type = '2')
                             union select service_id, {i} from {rd('calendar_dates.txt')} where date = '{ymd}' and exception_type = '1'""")
        c.sql(f"create or replace temp table active as {' union '.join(parts)}")
        c.sql(f"""create or replace temp table v as
                  with s as (select trip_id, stop_id, try_cast(stop_sequence as int) seq,
                                    try_cast(split_part(coalesce(nullif(departure_time, ''), arrival_time), ':', 1) as int) % 24 h
                             from {rd('stop_times.txt')}),
                       tr as (select trip_id, route_id, kind from {rd('trips.txt')} join active using (service_id)),
                       x as (select s.*, tr.route_id, tr.kind, min(seq) over (partition by s.trip_id, tr.kind) first,
                                    max(seq) over (partition by s.trip_id, tr.kind) last from s join tr using (trip_id))
                  select stop_id, kind, h, count(*) calls, count(*) filter (where seq < last) boardable,
                         count(*) filter (where seq > first) alightable from x group by all""")
        rows = c.sql('select * from v').fetchall()
        routes = c.sql(f"""select distinct st.stop_id, r.route_short_name, r.route_id from {rd('stop_times.txt')} st
                           join {rd('trips.txt')} t using (trip_id) join {rd('routes.txt')} r using (route_id)""").fetchall() if f in ('3', '4') else []
        stops = read_csv(os.path.join(d, 'stops.txt'))
        out[f] = {'rows': rows, 'routes': routes, 'stops': stops}
        log(f'  timetable folder {f}: {len(rows)} stop-hours, {len(stops)} stops')
    return out


def mel_levels() -> dict:
    """Mean daily boardings by mode for each kind of day over the latest twelve months of the monthly file. A weekday is
    199/250 a normal weekday and 51/250 a school holiday, as in the train counts' year."""
    rows = read_csv(os.path.join(dl_dir('melbourne'), 'monthly_average_patronage_by_day_type_and_by_mode.csv'))
    months = sorted({(int(r['Year']), int(r['Month'])) for r in rows})[-12:]
    acc: dict = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if (int(r['Year']), int(r['Month'])) in months:
            key = {'Normal Weekday': 'normal', 'School Holiday Weekday': 'school'}.get(r['Day_type'], r['Day_of_week'].lower())
            acc[r['Mode']][key].append(float(r['Pax_daily']))
    out = {}
    for mode, x in acc.items():
        mean = {k: sum(v) / len(v) for k, v in x.items()}
        out[mode] = {'weekday': mean['normal'] * 199 / 250 + mean.get('school', mean['normal']) * 51 / 250,
                     'saturday': mean['saturday'], 'sunday': mean['sunday']}
    return {'months': [f'{y}-{m:02d}' for y, m in (months[0], months[-1])], 'levels': out}


def mel_reduce():
    mel_counts()
    v = mel_visits()
    import pickle
    with open(os.path.join(work_dir('melbourne'), 'visits.pickle'), 'wb') as f:
        pickle.dump(v, f)


# ---- Melbourne: one table -----------------------------------------------------------------------------------------------

def mel_build() -> dict:
    import numpy as np
    import pickle
    w = work_dir('melbourne')
    box = bounds('melbourne')
    cj = load_json(os.path.join(w, 'counts.json'))
    cz = np.load(os.path.join(w, 'counts.npz'))
    with open(os.path.join(w, 'visits.pickle'), 'rb') as f:
        V = pickle.load(f)
    lv = mel_levels()
    osm = osm_stations('melbourne')
    src = Sources()
    lic = 'CC BY 4.0'
    s_counts = src('tv-train-service-passenger-counts',
                   "Department of Transport and Planning: Train Service Passenger Counts, 2024-25, every train at every station, "
                   "from the department's model (surveys, myki, barrier and conductor counts) and binned to tens: the mean day of "
                   "each kind (school holidays weekdays, public holidays Sundays); services listed without a data source left out, "
                   "their station's quarter-hour scaled up by the calls they stand for", lic, '2025-06')
    s_calls = src('tv-train-service-passenger-counts:per-train',
                  "The same counts: alightings in the hour over the trains that called", lic, '2025-06')
    mo = f"{lv['months'][0]} to {lv['months'][1]}"
    s_tram = src('tv-monthly-average-patronage-day-type+ptv-gtfs-schedule:tram',
                 f"Department of Transport and Planning: mean daily tram boardings by kind of day, {mo}, spread over the stops by "
                 f"each stop's tram services in the timetable of December 2026 (boardings at every stop but a trip's last, alightings "
                 f"at every stop but its first): our spreading", lic, lv['months'][1])
    s_bus = src('tv-monthly-average-patronage-day-type+ptv-gtfs-schedule:bus',
                f"Department of Transport and Planning: mean daily metropolitan bus boardings by kind of day, {mo}, spread over the "
                f"stops by each stop's bus services in the timetable of December 2026 (boardings at every stop but a trip's "
                f"last, alightings at every stop but its first): our spreading", lic, lv['months'][1])
    s_tt = {k: src(f'ptv-gtfs-schedule:{k}', f"The timetable of December 2026: the {k} services that called in the hour, over which "
                   f"the spread alightings are divided: our spreading", lic, '2026-12') for k in ('tram', 'bus')}

    # timetable stops: the parent stations of folders 1 and 2, their platforms and entrances; tram and bus stops
    parents, children, entr = {}, defaultdict(list), defaultdict(list)
    for f in ('1', '2'):
        for s in V[f]['stops']:
            lt = s.get('location_type', '')
            if lt == '1':
                parents[s['stop_id']] = {'name': s['stop_name'], 'lat': float(s['stop_lat']), 'lon': float(s['stop_lon']),
                                         'folders': parents.get(s['stop_id'], {}).get('folders', set()) | {f}}
            elif lt == '2' and s.get('parent_station'):
                entr[s['parent_station']].append({'lat': round(float(s['stop_lat']), 6), 'lon': round(float(s['stop_lon']), 6),
                                                  'src': 'ptv-gtfs', 'name': s['stop_name']})
            elif lt in ('', '0') and s.get('parent_station'):
                children[(s['parent_station'], f)].append(s['stop_id'])
    for p, x in parents.items():
        x['folders'] = {f for f in ('1', '2') if (p, f) in children} or x['folders']
    by_name = defaultdict(list)
    for p, x in parents.items():
        by_name[norm_name(x['name'])].append(p)

    stations, arrays, checks = [], [], {'unmatched': [], 'outside': []}
    days = cj['days']
    # the share of a station's boardings that came through its gates: the year's entries over the counts' boardings. The
    # department's boardings include people changing trains, so at Flinders Street they are more than twice the entries
    entries = {norm_name(r['Stop_name']): float(r['Pax_annual'] or 0)
               for r in read_csv(os.path.join(dl_dir('melbourne'), 'annual_metropolitan_train_station_entries_fy_2024_2025.csv'))}
    nd = np.array([days[k] for k in DAYS], dtype=float)
    for i, s in enumerate(cj['stations']):
        if not in_box(box, s['lat'], s['lon']):
            checks['outside'].append(s['name'])
            continue
        k = norm_name(s['name'])
        # 'Glenhuntly' is 'Glen Huntly', 'Jolimont' 'Jolimont-MCG' and 'St Albans' 'St Albans (St Albans)' in the timetable
        cands = by_name.get(k) or [q for nm, ps in by_name.items() if nm.replace(' ', '') == k.replace(' ', '') or nm.startswith(k + ' ')
                                   for q in ps]
        p = min(cands, key=lambda q: haversine(s['lat'], s['lon'], parents[q]['lat'], parents[q]['lon'])) if cands else None
        if not p or haversine(s['lat'], s['lon'], parents[p]['lat'], parents[p]['lon']) > 1500:
            checks['unmatched'].append(s['name'])
            p = None
        hourly = {k: cz[k][i].reshape(3, 24, 4).sum(2) for k in ('board', 'alight', 'calls')}
        al = {k: list(hourly['alight'][j]) for j, k in enumerate(DAYS)}
        bo = {k: list(hourly['board'][j]) for j, k in enumerate(DAYS)}
        modes = sorted({'suburban' if m == 'Metro Trains' else 'intercity' for m in s['modes']})
        feeds = []
        if p:
            for f in sorted(parents[p]['folders']):
                feeds.append({'adapter': MEL_ADAPTER[f], 'ids': [p] + sorted(children.get((p, f), [])), 'names': [stop_label(parents[p]['name'])]})
        lat, lon = (parents[p]['lat'], parents[p]['lon']) if p else (s['lat'], s['lon'])
        name = stop_label(parents[p]['name']) if p else s['name'] + ' Station'
        yb = float((cz['board'][i].sum(1) * nd).sum())
        street = round(min(1.0, entries[k] / yb), 3) if entries.get(k) and yb > 0 else None
        stations.append({'id': p or 'train:' + norm_name(s['name']).replace(' ', '-'), 'kind': 'station', 'name': name, 'modes': modes,
                         'feeds': feeds, 'lat': round(lat, 6), 'lon': round(lon, 6), 'nodes': [], 'streetShare': street,
                         'alight': profile(al, s_counts, 'model'), 'board': profile(bo, s_counts, 'model'),
                         'perService': profile(per_service(al, hourly['calls']), s_calls, 'model'),
                         'entrances': entrance_list(osm, lat, lon, name, entr.get(p, []) if p else []), 'lines': s['lines']})
        arrays.append({'id': stations[-1]['id'], 'kind': 'station', 'name': name, 'lat': lat, 'lon': lon, 'src': s_counts, 'basis': 'model',
                       'alight': al, 'board': bo, 'bounds': None, 'services': hourly['calls'], 'street': street})

    # trams and buses: the month's mean day of each kind spread by the timetable's services
    groups_out = {}
    for f, mode, level_key, s_x in (('3', 'tram', 'Tram', s_tram), ('4', 'bus', 'MetroBus', s_bus)):
        rows, stops = V[f]['rows'], {s['stop_id']: s for s in V[f]['stops']}
        sid = sorted({r[0] for r in rows})
        ix = {x: i for i, x in enumerate(sid)}
        n = len(sid)
        calls, bw, aw = np.zeros((n, 3, 24)), np.zeros((n, 3, 24)), np.zeros((n, 3, 24))
        for stop, kind, h, cl, b, a in rows:
            calls[ix[stop], kind, h] += cl; bw[ix[stop], kind, h] += b; aw[ix[stop], kind, h] += a
        lev = np.array([lv['levels'][level_key][k] for k in DAYS])[None, :, None]
        board = bw / bw.sum((0, 2), keepdims=True) * lev
        alight = aw / aw.sum((0, 2), keepdims=True) * lev
        routes = defaultdict(set)
        for stop, short, rid in V[f]['routes']:
            routes[stop].add(short or rid)
        groups = defaultdict(list)
        for x in sid:
            s = stops.get(x)
            if not s:
                continue
            lat, lon = float(s['stop_lat']), float(s['stop_lon'])
            if not in_box(box, lat, lon):
                continue
            groups[stop_label(s['stop_name'])].append(ix[x])
            arrays.append({'id': x, 'kind': 'stop', 'name': stop_label(s['stop_name']), 'lat': lat, 'lon': lon, 'src': s_x, 'basis': 'spread',
                           'alight': {k: list(alight[ix[x], j]) for j, k in enumerate(DAYS)},
                           'board': {k: list(board[ix[x], j]) for j, k in enumerate(DAYS)}, 'bounds': None, 'services': calls[ix[x]]})
        # one name can stand for stops far apart: a member more than 300 m from the group's middle is its own group
        for g, mem in list(groups.items()):
            if len(mem) > 1:
                la = float(np.median([float(stops[sid[i]]['stop_lat']) for i in mem])); lo = float(np.median([float(stops[sid[i]]['stop_lon']) for i in mem]))
                for i in [i for i in mem if haversine(la, lo, float(stops[sid[i]]['stop_lat']), float(stops[sid[i]]['stop_lon'])) > 300]:
                    groups[g].remove(i)
                    groups[g + '|' + sid[i]] = [i]
        kept = 0
        cut = sorted((alight[mem].sum(0)[0].sum() for mem in groups.values()), reverse=True)[MEL_BUS_KEEP - 1] if mode == 'bus' else 0
        checks['busCut'] = round(float(cut)) if mode == 'bus' else checks.get('busCut')
        for g, mem in groups.items():
            al = alight[mem].sum(0)
            if mode == 'bus' and al[0].sum() < cut:
                continue
            kept += 1
            ids = sorted(sid[i] for i in mem)
            ad = {k: list(al[j]) for j, k in enumerate(DAYS)}
            name = g.split('|')[0]
            stations.append({'id': f'{mode}:{ids[0]}', 'kind': 'stop', 'name': name, 'modes': [mode],
                             'feeds': [{'adapter': MEL_ADAPTER[f], 'ids': ids, 'names': [name]}],
                             'lat': round(float(np.mean([float(stops[sid[i]]['stop_lat']) for i in mem])), 6),
                             'lon': round(float(np.mean([float(stops[sid[i]]['stop_lon']) for i in mem])), 6), 'nodes': [],
                             'alight': profile(ad, s_x, 'spread'),
                             'board': profile({k: list(board[mem].sum(0)[j]) for j, k in enumerate(DAYS)}, s_x, 'spread'),
                             'perService': profile(per_service(ad, calls[mem].sum(0)), s_tt[mode], 'spread'), 'entrances': [],
                             'lines': sorted({r for i in mem for r in routes.get(sid[i], ())})})
        groups_out[mode] = {'stops': n, 'groups': len(groups), 'kept': kept, 'levels': lv['levels'][level_key]}
    checks['groups'] = groups_out
    checks['levelsMonths'] = lv['months']
    return {'stations': stations, 'arrays': arrays, 'checks': checks, 'src': src, 'cj': cj, 'cz': cz}


def mel_checks(b: dict) -> dict:
    """The train counts against the year's station entries (whose totals, the department says, are the entries plus a 5%
    transfer uplift), and what the services without data were."""
    import numpy as np
    cj, cz, out = b['cj'], b['cz'], {}
    days = cj['days']
    nd = np.array([days[k] for k in DAYS], dtype=float)
    boards = {s['name']: float((cz['board'][i].sum(1) * nd).sum()) for i, s in enumerate(cj['stations']) if 'Metro Trains' in s['modes']}
    ent = {}
    for r in read_csv(os.path.join(dl_dir('melbourne'), 'annual_metropolitan_train_station_entries_fy_2024_2025.csv')):
        ent[norm_name(r['Stop_name'])] = float(r['Pax_annual'] or 0)
    both = [(n, boards[n], ent[norm_name(n)]) for n in boards if norm_name(n) in ent and ent[norm_name(n)] > 0]
    tb, te = sum(x[1] for x in both), sum(x[2] for x in both)
    ratios = sorted(x[1] / x[2] for x in both)
    out['entries'] = {'stations': len(both), 'boardings': round(tb), 'entries': round(te), 'ratio': round(tb / te, 4),
                      'againstUplift': round(tb / (te * 1.05), 4), 'medianStationRatio': round(ratios[len(ratios) // 2], 3),
                      'stationsOff10pc': sum(1 for r in ratios if abs(r / 1.05 - 1) > 0.10),
                      'countsOnly': sorted(n for n in boards if norm_name(n) not in ent),
                      'entriesOnly': sorted(k for k in ent if k not in {norm_name(n) for n in boards})}
    out['noData'] = cj['noData']
    out['days'] = days
    alight = sum(float((cz['alight'][i].sum(1) * nd).sum()) for i in range(len(cj['stations'])))
    board = sum(float((cz['board'][i].sum(1) * nd).sum()) for i in range(len(cj['stations'])))
    out['network'] = {'boardings': round(board), 'alightings': round(alight)}
    return out


def mel_write():
    b = mel_build()
    src = b['src']
    none = src('tv-gtfsr:none', "Victoria's realtime feeds and their documentation (read 7 December 2026), which leave the "
               "occupancy categories undefined in people for every mode", 'CC BY 4.0', '2026-12')
    fullness = {'categories': list(OCCUPANCY), 'people': {k: {'range': [None] * 7, 'src': none} for k in ('suburban', 'intercity', 'tram', 'bus')},
                'lines': []}
    checks = mel_checks(b)
    checks.update(b['checks'])
    venues = mark_venues('melbourne', b['stations'], src)
    dump_json(os.path.join(work_dir('melbourne'), 'checks.json'), checks, compact=False)
    stations_file('melbourne', b['stations'], src.list, fullness, venues)
    notes = {
        'stations': "A station's alight and board are the department's modelled alightings and boardings, people changing trains included.",
        'trams': "Tram and bus stops carry the month's mean day by mode spread by each stop's services: our spreading.",
        'quarterHours': f'.geo/melbourne/movement/stops-work/counts.npz keeps the train counts by quarter-hour (rows as counts.json).',
        'cut': f'stations.json carries every station and tram stop group, and the {MEL_BUS_KEEP} bus stop groups with the most people off on a mean weekday by the spreading; these arrays carry every stop.',
        'streetShare': "A station's streetShare is its year's gate entries over the counts' boardings: the share of people boarding who came in from the street, the rest changing trains.",
    }
    ends_arrays('melbourne', b['arrays'], src.list, notes, 'python -I tools/movement/stops.py melbourne write')
    log('  checks: ' + json.dumps({k: checks[k] for k in ('entries', 'noData', 'network', 'groups')}, default=str)[:3000])


# ---- the large grounds and venues (both cities) ---------------------------------------------------------------------------
# For the present hour's crowds: the stations and stops that serve each city's large grounds, and each ground's capacity where
# an open source states one. The grounds are those OpenStreetMap maps as a stadium, a racecourse or an exhibition or
# convention centre and links to a Wikidata item, and the few named below that it does not link; capacities are Wikidata's
# (CC0) and nothing else, so a ground whose capacity Wikidata does not state carries null. A ground Wikidata states to hold
# fewer than VENUE_MIN is left out as small.

VENUE_MIN = 10000
# metres from a ground's mapped outline (from the station's place or its nearest entrance) within which a station serves it
VENUE_REACH = {'station': 1500, 'wharf': 1500, 'stop': 500, 'bus': 300}
# grounds OpenStreetMap does not link to Wikidata, found by their English Wikipedia title (checked 7 December 2026)
VENUE_TITLES = {
    'sydney': ['Sydney Cricket Ground', 'Randwick Racecourse', 'Sydney Showground', 'Sydney Olympic Park Tennis Centre',
               'Jubilee Stadium', 'Brookvale Oval', 'Penrith Stadium', 'Belmore Sports Ground', 'North Sydney Oval', 'Concord Oval'],
    'melbourne': ['Melbourne Park', 'Moonee Valley Racecourse', 'Caulfield Racecourse', 'Albert Park Circuit',
                  'Sidney Myer Music Bowl'],
}
WIKIDATA_API = 'https://www.wikidata.org/w/api.php'


def venue_kind(t: dict) -> str | None:
    """A mapped area's kind as a ground, or None when it is not one."""
    if t.get('leisure') == 'racecourse' or (t.get('sport') == 'horse_racing' and t.get('leisure') in ('sports_centre', 'track')):
        return 'racecourse'
    if t.get('leisure') == 'stadium' or (t.get('building') == 'stadium' and t.get('wikidata')):
        return 'stadium'
    if t.get('amenity') in ('exhibition_centre', 'conference_centre'):
        return 'exhibition centre'
    return None


def venue_osm(city: str) -> list[dict]:
    """From the bake's extract: every named area that is a ground (venue_kind) or carries a Wikidata link, with its outline
    simplified to about 5 m. Cached in the work folder."""
    cache = os.path.join(work_dir(city), 'venues-osm.json')
    if os.path.exists(cache):
        return load_json(cache)
    import osmium
    from shapely.geometry import Polygon, MultiPolygon
    pbf = os.path.join(ROOT, '.geo', city, 'osm', 'city.osm.pbf')
    out = []

    class Areas(osmium.SimpleHandler):
        def area(self, a):
            t = {k: a.tags.get(k) for k in ('name', 'wikidata', 'leisure', 'sport', 'building', 'amenity')}
            if not t['name'] or not (t['wikidata'] or venue_kind(t)):
                return
            try:
                polys = [Polygon([(n.lon, n.lat) for n in ring]) for ring in a.outer_rings()]
            except osmium.InvalidLocationError:
                return
            g = MultiPolygon([p for p in polys if p.is_valid and p.area > 0]).simplify(0.00005)
            if g.is_empty:
                return
            parts = list(g.geoms) if hasattr(g, 'geoms') else [g]
            out.append({'osm': ('w' if a.from_way() else 'r') + str(a.orig_id()), **{k: v for k, v in t.items() if v},
                        'kind': venue_kind(t), 'lat': round(g.centroid.y, 6), 'lon': round(g.centroid.x, 6),
                        'rings': [[[round(x, 6), round(y, 6)] for x, y in p.exterior.coords] for p in parts]})

    Areas().apply_file(pbf, locations=True)
    dump_json(cache, out)
    return out


def venue_fetch(city: str):
    """Wikidata's items for the grounds, once: by the ids OpenStreetMap links, and by title for VENUE_TITLES."""
    path = os.path.join(dl_dir(city), 'wikidata-venues.json')
    if os.path.exists(path):
        return
    qids = sorted({v['wikidata'] for v in venue_osm(city) if v.get('kind') and v.get('wikidata', '').startswith('Q')})
    got: dict = {}
    titled: list[str] = []
    ask = [{'ids': '|'.join(qids[i:i + 50])} for i in range(0, len(qids), 50)]
    ask.append({'sites': 'enwiki', 'titles': '|'.join(VENUE_TITLES[city]), 'redirects': 'yes'})
    for q in ask:
        url = WIKIDATA_API + '?' + urllib.parse.urlencode({'action': 'wbgetentities', 'props': 'labels|claims|sitelinks',
                                                           'languages': 'en', 'sitefilter': 'enwiki', 'format': 'json', **q})
        ents = json.loads(get_bytes(url))['entities']
        missing = [v.get('title') for k, v in ents.items() if k.startswith('-')]
        if missing:
            log(f'  wikidata: no item for {missing}')
        got.update({k: v for k, v in ents.items() if not k.startswith('-')})
        if 'titles' in q:
            titled = sorted(k for k in ents if not k.startswith('-'))
        time.sleep(7)   # Wikimedia asks for no more than about ten requests a minute
    dump_json(path, {'read': dt.date.today().isoformat(), 'titled': titled, 'entities': got})
    log(f'  wikidata: {len(got)} items for the grounds')


def wd_capacity(e: dict) -> int | None:
    """Wikidata's maximum capacity (P1083): the preferred value, else the only one, else the latest dated; a value with an end
    date is past. Several values with nothing to choose between them give None rather than a guess."""
    vals = []
    for cl in e.get('claims', {}).get('P1083', []):
        dv, q = cl['mainsnak'].get('datavalue'), cl.get('qualifiers', {})
        if not dv or cl['rank'] == 'deprecated' or 'P582' in q:
            continue
        when = max([x['datavalue']['value']['time'] for k in ('P585', 'P580') for x in q.get(k, []) if x.get('datavalue')] or [''])
        vals.append((cl['rank'] == 'preferred', when, int(float(dv['value']['amount']))))
    pool = [v for v in vals if v[0]] or vals
    if not pool:
        return None
    if len({v[2] for v in pool}) == 1:
        return pool[0][2]
    dated = sorted((v for v in pool if v[1]), key=lambda v: v[1])
    return dated[-1][2] if dated and (len(dated) == 1 or dated[-1][1] != dated[-2][1]) else None


def wd_point(e: dict) -> tuple[float, float] | None:
    c = e.get('claims', {}).get('P625', [])
    v = c[0]['mainsnak'].get('datavalue', {}).get('value') if c else None
    return (v['latitude'], v['longitude']) if v else None


def mark_venues(city: str, stations: list[dict], src: 'Sources') -> list[dict]:
    """The grounds, and on each station or stop that serves one, `venues`: [{id, m}], nearest first. Returns the grounds."""
    from shapely.geometry import MultiPolygon, Point, Polygon
    box, areas = bounds(city), venue_osm(city)
    wd = load_json(os.path.join(dl_dir(city), 'wikidata-venues.json'))
    ents = wd['entities']
    cap_src = src('wikidata:venues', "Wikidata: each ground's maximum capacity (P1083) as the item states it (the preferred "
                  f"value, else the only one, else the latest dated), read {wd['read']}", 'CC0 1.0',
                  wd['read'][:7])
    place_src = src('osm:venues', "OpenStreetMap: each ground's mapped outline and its name, from the bake's extract", 'ODbL 1.0', ASOF)
    by_qid = defaultdict(list)
    for a in areas:
        if a.get('wikidata'):
            by_qid[a['wikidata']].append(a)
    grounds = {a['wikidata'] for a in areas if a.get('kind') and a.get('wikidata', '').startswith('Q')}
    titled = set(wd['titled'])
    venues, shapes = [], {}
    for qid in sorted(grounds | titled):
        e = ents.get(qid)
        if not e:
            continue
        label = e.get('labels', {}).get('en', {}).get('value', qid)
        cap = wd_capacity(e)
        if cap is not None and cap < VENUE_MIN:
            continue
        mapped = by_qid.get(qid) or [a for a in areas if a.get('kind') and norm_name(a['name']) == norm_name(label)]
        pt = wd_point(e)
        if pt and mapped:   # a namesake far from Wikidata's point is another place
            mapped = [a for a in mapped if haversine(pt[0], pt[1], a['lat'], a['lon']) < 2000]
        if mapped:
            a = max(mapped, key=lambda a: sum(Polygon(r).area for r in a['rings']))
            geo, lat, lon, osm, name = MultiPolygon([Polygon(r) for r in a['rings']]), a['lat'], a['lon'], a['osm'], a['name']
            kind = next((m['kind'] for m in mapped if m.get('kind')), None) or 'ground'
        elif pt:
            geo, (lat, lon), osm, name, kind = Point(pt[1], pt[0]), pt, None, label, 'ground'
        else:
            log(f'  venues: {label} ({qid}) has no place')
            continue
        if not in_box(box, lat, lon):
            continue
        venues.append({'id': qid, 'name': name, **({'wikidataName': label} if label != name else {}), 'kind': kind,
                       'lat': round(lat, 6), 'lon': round(lon, 6), 'capacity': cap, 'capacitySrc': cap_src if cap else None,
                       'osm': osm, 'src': place_src if osm else cap_src})
        shapes[qid] = geo
    for s in stations:
        reach = VENUE_REACH['bus' if 'bus' in s['modes'] else s['kind']]
        pts = [(s['lat'], s['lon'])] + [(x['lat'], x['lon']) for x in s.get('entrances', [])]
        near = []
        for v in venues:
            g, k = shapes[v['id']], math.cos(math.radians(v['lat']))
            m = min(_metres(g, v['lat'], v['lon'], la, lo, k) for la, lo in pts)
            if m <= reach:
                near.append({'id': v['id'], 'm': round(m)})
        if near:
            s['venues'] = sorted(near, key=lambda x: (x['m'], x['id']))
        else:
            s.pop('venues', None)
    served = {x['id'] for s in stations for x in s.get('venues', [])}
    log(f'  venues: {len(venues)} grounds, {sum(1 for v in venues if v["capacity"])} with a stated capacity; '
        f'{sum(1 for s in stations if s.get("venues"))} stations and stops serve them; '
        f'served by none: {[v["name"] for v in venues if v["id"] not in served]}')
    return venues


def _metres(g, lat0: float, lon0: float, lat: float, lon: float, k: float) -> float:
    """Metres from a point to a shape given in degrees, in a plane about (lat0, lon0): a degree of longitude is `k`, the cosine
    of the latitude, of a degree of latitude."""
    from shapely.affinity import affine_transform
    from shapely.geometry import Point
    t = [k * 111320.0, 0, 0, 110540.0, -lon0 * k * 111320.0, -lat0 * 110540.0]
    return affine_transform(g, t).distance(affine_transform(Point(lon, lat), t))


# ---- entry ----------------------------------------------------------------------------------------------------------------
SYDNEY = {'fetch': syd_fetch, 'reduce': syd_reduce, 'write': syd_write}
MELBOURNE = {'fetch': mel_fetch, 'reduce': mel_reduce, 'write': mel_write}

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
