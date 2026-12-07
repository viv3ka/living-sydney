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
import urllib.request
import zipfile
from collections import defaultdict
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
    k = {'convention centre': 'convention', 'central station': 'central grand concourse', 'childrens hospital': 'children s hospital'}.get(k, k) if lr else k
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
        # ignored" (BOAM documentation v2.0); they run under rail-replacement route names
        sel = f"""select SERVICE_DATE sday, TRIP_ID trip, try_cast(TRANSIT_STOP_SEQUENCE as int) seq, TRANSIT_STOP stop,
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
          from {kind.lower()}_raw where lo is not null and hi is not null and seq is not null and shr is not null
          window w as (partition by sday, trip order by seq))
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
    stops = c.sql(f"""select stop, mode(name) name, avg(lat) lat, avg(lon) lon, count(*) visits from {t} group by stop order by stop""").fetchall()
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
    fit = {'days': days, 'beta': beta.round(3).tolist(), 'tapOn': on.tolist(), 'tapOff': off.tolist(),
           'board': (rise + beta * exch).round(0).tolist(), 'alight': (fall + beta * exch).round(0).tolist(),
           'fallOnly': fall.round(0).tolist(), 'riseOnly': rise.round(0).tolist()}
    dump_json(os.path.join(work_dir('sydney'), f'{kind.lower()}.json'),
              {'stops': [{'tsn': s[0], 'name': s[1], 'lat': s[2], 'lon': s[3], 'visits': s[4]} for s in stops], 'fit': fit,
               'lines': lines})
    fit['over'] = int(((rise > on) & (on > 0)).sum())    # day-hours where the rises alone pass the tap-ons
    fit['short'] = int(((beta >= 1) & (rise + exch < on)).sum())   # day-hours where every exchange still falls short
    tot = lambda a: float(np.nansum(a))
    log(f'  {kind}: {n} stops; week boardings {tot(fit["board"]):.0f} against tap-ons {tot(on):.0f}; '
        f'alightings {tot(fit["alight"]):.0f} against tap-offs {tot(off):.0f}; falls alone {tot(fall):.0f}; '
        f'{fit["over"]} day-hours over, {fit["short"]} short')
    return {'stops': stops, 'arrays': out, 'fit': fit}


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


# ---- entry ----------------------------------------------------------------------------------------------------------------
SYDNEY = {'fetch': syd_fetch}
MELBOURNE = {'fetch': mel_fetch}

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
