"""Sydney's counts.json: every open count of people walking and riding, as the typical week the model is fitted to
(docs/ACTIVE_TRAVEL_PLAN.md, workstream C; the shape is "The counts" in its contract).

    python3 -I tools/movement/counts_sydney.py [--fresh]

writes shared/movement/sydney/counts.json from open downloads kept in .geo/sydney/counts/dl/ (fetched on the first run, or
again with --fresh). Five sources, each CC BY:

  cos-walking-count-surveys               the City of Sydney's walking surveys: the counts table joined on its site id to the
                                          open sites layer (never the "summary" layer, which is all rights reserved); each
                                          site's four newest waves, 6 am to midnight, a weekday and a weekend day each
  cos-automatic-hourly-pedestrian-counts  its four automatic counters, the last 365 days before they stopped on 4 July 2025
  city-of-sydney-bicycle-counts           its bicycle counts at junctions: the six peak hours of one day, four newest waves
  tfnsw-historic-cycle-counters           Transport for NSW's cycleway counters: daily totals only, 2019 (and July 2020 to
                                          June 2021 for the pop-up cycleways), so their hours are null and the daily means
                                          go in the optional `daily`, with each direction's share where the file gives it
  tfnsw-bike-shed-usage                   entries granted at 44 station bike sheds, by the second: the rhythm of riding to
                                          stations, the twelve months to July 2026

Beside the hours the file uses the contract's optional fields (its amendments of 7 December 2026): `weekend` (a weekend
day the source does not name, with `weekendDays`), `daily` (mean people a day by kind of day, with its days and each
direction's share), and `asof` and `note` on a source. The hand-over, docs/active-travel/handoff-counts.md, gives the
reasons.
"""
import csv
import io
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _counts as C  # noqa: E402
import _xlsx  # noqa: E402
from holidays import holidays  # noqa: E402

CITY = 'sydney'
D = C.dl_dir(CITY)
HOL = holidays('nsw')
BOX = C.bounds(CITY)
ARC = 'https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services'
HUB = 'https://opendata.transport.nsw.gov.au/data/dataset'
LIC_COS, LIC_TFNSW = 'CC BY 4.0', 'CC BY'

SOURCES = [
    {'id': 'cos-walking-count-surveys', 'name': 'City of Sydney, walking count surveys', 'method': 'survey', 'licence': LIC_COS, 'asof': '2026-03',
     'note': 'Each hour is a sample: in the City\'s words, "counts are carried out for 10 minutes every hour then multiplied by 6". By hand from 2013, by video since. A weekday and a weekend day each March and October, 6 am to midnight, fair weather only; the weekend day is not named, so it is in weekend, not saturday or sunday.'},
    {'id': 'cos-automatic-hourly-pedestrian-counts', 'name': 'City of Sydney, automatic pedestrian counters', 'method': 'automatic', 'licence': LIC_COS, 'asof': '2025-07',
     'note': 'A trial of four counters in the city centre, February 2020 to 4 July 2025, when it ended. The means are the last 365 days.'},
    {'id': 'city-of-sydney-bicycle-counts', 'name': 'City of Sydney, bicycle counts', 'method': 'survey', 'licence': LIC_COS, 'asof': '2026-03',
     'note': 'Riders through a junction in the six peak hours (6 to 9 am, 4 to 7 pm) of one day each March and October. The day is not named; its peak hours are a working day\'s, so it is in weekday.'},
    {'id': 'tfnsw-historic-cycle-counters', 'name': 'Transport for NSW, cycleway counters', 'method': 'automatic', 'licence': LIC_TFNSW, 'asof': '2021-10',
     'note': 'Daily totals only, so every hour is null and the daily means are in daily, with the riders\' share heading the first of dirs where the file counts each direction. The file\'s pedestrian columns each way are their total halved on nearly every day, which says nothing of direction, so walkers have no dirs. Published to October 2021 and not since; the permanent counters\' means are 2019, the pop-up cycleways\' July 2020 to June 2021, before the lockdown of 26 June 2021.'},
    {'id': 'tfnsw-bike-shed-usage', 'name': 'Transport for NSW, station bike sheds', 'method': 'door events', 'licence': LIC_TFNSW, 'asof': '2026-07',
     'note': 'Entries granted at the door of an Opal-gated bike shed at a station: riders arriving to park, not riders passing. Refused taps and exits (rarely logged) are left out.'},
]
SRC = {s['id']: i for i, s in enumerate(SOURCES)}
count = Counter()  # sites and hours each source gave, for the hand-over


def put(sites, s):
    """Keep a site inside the map; say so of one outside it."""
    if not C.inside(BOX, s['lat'], s['lon']):
        C.say(f'  outside the map: {s["id"]} {s["name"]}')
        count[(SOURCES[s['src']]['id'], 'outside the map')] += 1
        return False
    sites.append(s)
    return True


# ---- the City's walking surveys ----------------------------------------------------------------------------------------------

WAVES = 4
HOURS = [f'Time_{h:02d}00' for h in range(6, 24)]


def walking_surveys(sites):
    rows = C.arcgis_all(f'{ARC}/Walking_count_surveys/FeatureServer/0', D / 'cos-walking-surveys.json', order='OBJECTID')
    pts = C.arcgis_all(f'{ARC}/WalkingCountSites/FeatureServer/0', D / 'cos-walking-sites.geojson.json', geojson=True, order='OBJECTID')
    where = {f['properties']['Site_ID']: f for f in pts}
    by = defaultdict(lambda: defaultdict(list))  # site -> period -> [(year, month, hours)]
    for r in rows:
        mon = {'Autumn': 3, 'Spring': 10}[r['Month']]
        by[r['SiteID']][r['Period']].append((r['Year'], mon, [r[h] for h in HOURS], r))
    unplaced, odd = [], 0
    for sid, per in sorted(by.items()):
        if sid not in where:
            newest = max(w[:2] for p in per.values() for w in p)
            unplaced.append((sid, next(iter(per.values()))[0][3]['Location'], newest))
            continue
        f = where[sid]
        lon, lat = f['geometry']['coordinates']
        name = f['properties']['Location'].strip()
        desc = (f['properties'].get('SiteDescription') or '').strip()
        months, out = [], {}
        for period in ('weekday', 'weekend'):
            waves = sorted(per.get(period, []), key=lambda w: w[:2])[-WAVES:]
            if not waves:
                out[period] = ([None] * 24, 0)
                continue
            months += [date(y, m, 1) for y, m, _, _ in waves]
            sums = [sum(w[2][i] for w in waves) for i in range(18)]
            odd += sum(1 for w in waves for v in w[2] if v % 6)
            out[period] = ([None] * 6 + [C.r1(s / len(waves)) for s in sums], len(waves))
            count[('cos-walking-count-surveys', 'hours')] += 18 * len(waves)
        wk = {'weekday': out['weekday'], 'saturday': ([None] * 24, 0), 'sunday': ([None] * 24, 0)}
        if not put(sites, C.site(f'cos-walking-count-surveys:{sid}', SRC['cos-walking-count-surveys'], 'walk', f'{name}, {desc}' if desc else name, lat, lon,
                          min(months), max(months), wk, weekend=out['weekend'][0], weekendDays=out['weekend'][1])):
            continue
        count[('cos-walking-count-surveys', 'sites')] += 1
    C.say(f'  walking surveys: {len(rows)} rows; {odd} hourly values in the waves used are not multiples of six')
    for sid, loc, newest in unplaced:
        C.say(f'  walking survey site {sid} ({loc}, newest {newest[0]}-{newest[1]:02d}) has no point in the open sites layer: left out')
    count[('cos-walking-count-surveys', 'unplaced')] = len(unplaced)
    return unplaced


# ---- the City's four automatic counters --------------------------------------------------------------------------------------

PARK_STREET_FAULT = (date(2022, 7, 3), date(2022, 11, 11))  # A004 counted about half (the dataset's description)


def automatic(sites):
    rows = C.arcgis_all(f'{ARC}/Automatic_Hourly_Pedestrian_Count/FeatureServer/0', D / 'cos-automatic-2024-2025.json',
                        where="Date >= timestamp '2024-06-01 00:00:00'", fields='Location_code,Date,Hour,TotalCount', order='Date,Location_code')
    pts = C.arcgis_all(f'{ARC}/Automatic_Walking_Count_Sites/FeatureServer/0', D / 'cos-automatic-sites.geojson.json', geojson=True, order='OBJECTID')
    series = defaultdict(C.Series)
    for r in rows:
        # Date is the local clock time with the hour in it, stored as if it were UTC
        t = datetime(1970, 1, 1) + timedelta(milliseconds=r['Date'])
        assert t.hour == r['Hour'], r
        series[r['Location_code']].add(t.date(), t.hour, r['TotalCount'])
    for f in pts:
        p = f['properties']
        s = series.get(p['SiteID'])
        if not s:
            continue
        last = max(d for d, h in s.n.items() if all(v is not None for v in h))
        skip = set(C.days_between(*PARK_STREET_FAULT)) if p['SiteID'] == 'A004' else ()
        wk, _, first, lastd = s.week(HOL, start=last - timedelta(days=364), end=last, skip=skip)
        lon, lat = f['geometry']['coordinates']
        if not put(sites, C.site(f'cos-automatic-hourly-pedestrian-counts:{p["SiteID"]}', SRC['cos-automatic-hourly-pedestrian-counts'], 'walk',
                          f'{p["Location"].strip()}, {p["SiteDescription"].strip()}', lat, lon, first, lastd, wk)):
            continue
        count[('cos-automatic-hourly-pedestrian-counts', 'sites')] += 1
        count[('cos-automatic-hourly-pedestrian-counts', 'hours')] += 24 * sum(wk[k][1] for k in C.KINDS)


# ---- the City's bicycle counts -----------------------------------------------------------------------------------------------

BIKE_HOURS = {6: 'Time_0600', 7: 'Time_0700', 8: 'Time_0800', 16: 'Time_1600', 17: 'Time_1700', 18: 'Time_1800'}


def bicycle_counts(sites):
    rows = C.arcgis_all(f'{ARC}/Twice_Yearly_Bicycle_Count_Data/FeatureServer/0', D / 'cos-bicycle-counts.json', order='ObjectId2')
    pts = C.arcgis_all(f'{ARC}/Twice_Yearly_Bicycle_Count_Locations/FeatureServer/0', D / 'cos-bicycle-sites.geojson.json', geojson=True, order='OBJECTID')
    where = {f['properties']['SiteID']: f for f in pts}
    by = defaultdict(list)
    for r in rows:
        if all(r[c] is not None for c in BIKE_HOURS.values()):
            by[r['SiteID']].append(r)
    for sid, rs in sorted(by.items()):
        f = where.get(sid)
        if not f:
            C.say(f'  bicycle count site {sid} has no point: left out')
            continue
        waves = sorted(rs, key=lambda r: (r['Year'], 3 if r['Month'] == 'March' else 10))[-WAVES:]
        hours = [None] * 24
        for h, c in BIKE_HOURS.items():
            hours[h] = C.r1(sum(r[c] for r in waves) / len(waves))
        months = [date(r['Year'], 3 if r['Month'] == 'March' else 10, 1) for r in waves]
        wk = {'weekday': (hours, len(waves)), 'saturday': ([None] * 24, 0), 'sunday': ([None] * 24, 0)}
        lon, lat = f['geometry']['coordinates']
        if not put(sites, C.site(f'city-of-sydney-bicycle-counts:{sid}', SRC['city-of-sydney-bicycle-counts'], 'ride', f['properties']['Intersection'].strip(),
                          lat, lon, min(months), max(months), wk)):
            continue
        count[('city-of-sydney-bicycle-counts', 'sites')] += 1
        count[('city-of-sydney-bicycle-counts', 'hours')] += 6 * len(waves)


# ---- Transport for NSW's cycleway counters (daily) ---------------------------------------------------------------------------

TF = {
    'csv': f'{HUB}/3b659911-e15c-430b-a82f-6baf68e847cd/resource/7fad573c-9b60-4b49-9e9b-2a86b8412d05/download/cyclecounters-oct-2019.csv',
    'daily18': f'{HUB}/3b659911-e15c-430b-a82f-6baf68e847cd/resource/535070c5-cea6-447a-8940-e1b89083d5d3/download/cycleway-counts_01jan18_11sept20.xlsx',
    'daily20': f'{HUB}/fa26939c-6203-4487-8fd2-cdf810e0d817/resource/a47f1543-3fe7-4f49-809a-bf82015b5296/download/cycleways-counts_20200703_20211010.xlsx',
    'kmz': f'{HUB}/fa26939c-6203-4487-8fd2-cdf810e0d817/resource/cfa94574-1234-43fd-ac7e-44f9ebd0ee4a/download/nsw_cycleway_counter_locations-october-2021.kmz',
}
# The pop-up file's columns that are counters of their own, each with the name of its placemark in the October 2021 KMZ.
# Left out: the Harbour Bridge, Naremburn, the Greenway (Richard Murden Reserve), Iron Cove Bridge, Meadowbank and Wigram
# Street, which are the 2018-2020 file's counters 90902, 90946, 90931, 30011, 90908 and 90955 under other names; Pitt Street
# and Henderson Road, which have no placemark; and Smith Street, which is in Wollongong. Bridge Road's two one-way columns
# give its both-ways column's share heading west (they sum to it every day); Dunning Avenue's "one direction" is half its
# both-ways column every day, so it says nothing of direction and is left out.
POPUP = {
    'Alison Rd, Centennial Park': 'Alison Road', 'Bennelong Br': 'Bennelong Bridge', 'Bridge Road (both directions)': 'Bridge Road - Westbound',
    'Dunning Ave, Zetland (both directions)': 'Dunning Ave - southbound', 'Fitzroy St': 'Fitzroy St', 'Moore Park Rd': 'Moore Park Road',
    'Sydney Park Rd': 'Sydney Park Road', 'Railway Avenue Newtown': 'Railway Avenue, Newtown', 'Cooks river': 'Cooks River Steel Park',
    'Bay run': 'Bay run', 'Airport Drive': 'Airport Drive', 'High Street': 'High Street, Randwick',
    'Bondi Cycleway - Oxford St': 'Bondi Cycleway - Oxford St', 'Bondi Cycleway - Spring St': 'Bondi Cycleway - Spring St',
}
LOCKDOWN = date(2021, 6, 26)


def _day(v):
    if isinstance(v, (int, float)):
        return _xlsx.excel_date(v).date()
    return datetime.strptime(str(v).strip(), '%d/%m/%Y').date()


def _num(v):
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def daily_means(days, first=None):
    """{date: n} -> the optional `daily` field: mean people a day by kind, and its days. `first` ({date: n}, the people
    heading the first of the site's dirs, on the days the file splits) adds each kind's share heading that way."""
    s, c, f, fs = Counter(), Counter(), Counter(), Counter()
    for d, n in days.items():
        k = C.kind_of(d, HOL)
        if k:
            s[k] += n
            c[k] += 1
            if first and d in first:
                f[k] += first[d]
                fs[k] += n
    if not sum(c.values()):
        return None
    out = {k: (round(s[k] / c[k]) if c[k] else None) for k in C.KINDS} | {'days': [c[k] for k in C.KINDS]}
    if first:
        out['forward'] = [round(f[k] / fs[k], 3) if fs[k] else None for k in C.KINDS]
    return out


def tfnsw_counters(sites):
    for k, u in TF.items():
        C.get(u, D / u.rsplit('/', 1)[1])
    where = {}
    for r in csv.DictReader(io.StringIO((D / TF['csv'].rsplit('/', 1)[1]).read_text(encoding='utf-8-sig'))):
        la, lo = r['geolocation'].split()
        where[r['station']] = (float(la), float(lo), r['shortname'].strip())
    kml = zipfile.ZipFile(D / TF['kmz'].rsplit('/', 1)[1]).read('doc.kml').decode()
    marks = {}
    for m in re.finditer(r'<Placemark>.*?<name>(.*?)</name>.*?<coordinates>\s*([^<]*?)\s*</coordinates>', kml, re.S):
        lo, la, _ = m.group(2).split(',')
        marks[m.group(1).strip()] = (float(la), float(lo))
        idm = re.search(r'<Data name="ID">\s*<value>(.*?)</value>', m.group(0), re.S)
        if idm and idm.group(1).strip().isdigit():  # the KMZ places one of the older counters, 90946, under its number
            where.setdefault(idm.group(1).strip(), (float(la), float(lo), m.group(1).strip()))

    # 2018 to September 2020: blocks of 15 columns a station, cycling then pedestrians then both, each north, east, south, west
    # and all directions; a counter fills one pair, north and south or east and west, and the pair sums to all every day. The
    # pedestrians' pair is their total halved on nearly every day, which says nothing of direction, so such a pair is not kept.
    path = D / TF['daily18'].rsplit('/', 1)[1]
    rows = list(_xlsx.rows(path, 'daily counts'))
    head = rows[0]
    stations = [(i, v) for i, v in enumerate(head) if i > 0 and isinstance(v, str) and re.match(r'^\d+ - ', v)]
    for i, title in stations:
        sid, name = title.split(' - ', 1)
        name = re.sub(r'\s*\((Cycleway|Cyc|Ped|Bicycle)[^)]*\)\s*$', '', name).strip()
        for mode, col in (('ride', i + 4), ('walk', i + 9)):
            days, ways = {}, {(0, 2): {}, (1, 3): {}}
            for r in rows[3:]:
                if not r or r[0] is None:
                    continue
                try:
                    d = _day(r[0])
                except ValueError:
                    continue
                if d.year != 2019:
                    continue
                n = _num(r[col]) if col < len(r) else None
                if n is not None:
                    days[d] = n
                    for (a, b), got in ways.items():
                        x, y = (_num(r[col - 4 + j]) if col - 4 + j < len(r) else None for j in (a, b))
                        if x is not None and y is not None and abs(x + y - n) < 0.5 and x + y > 0:
                            got[d] = x
            if not days or not sum(days.values()):
                continue
            mean = sum(days.values()) / len(days)
            if mean > 50:  # a busy path with nobody on it all day is a counter down, not an empty path
                days = {d: n for d, n in days.items() if n > 0}
            pair = max(ways, key=lambda w: len(ways[w]))
            halved = sum(abs(x - days[d] / 2) <= 0.5 for d, x in ways[pair].items() if d in days)
            dirs = (('north', 'south'), ('east', 'west'))[pair[0]] if ways[pair] and halved < 0.9 * len(ways[pair]) else None
            if ways[pair] and not dirs:
                count[('tfnsw-historic-cycle-counters', 'directions halved, not kept')] += 1
            daily = daily_means(days, ways[pair] if dirs else None)
            if sid not in where:
                C.say(f'  cycleway counter {sid} ({name}, {mode}) has no position in the counter list or the KMZ: left out')
                count[('tfnsw-historic-cycle-counters', 'unplaced')] += 1
                continue
            la, lo, _ = where[sid]
            first, last = min(days), max(days)
            if not put(sites, C.site(f'tfnsw-historic-cycle-counters:{sid}:{mode}', SRC['tfnsw-historic-cycle-counters'], mode, name, la, lo, first, last,
                              C.empty_week(), dirs=dirs, daily=daily)):
                continue
            count[('tfnsw-historic-cycle-counters', 'sites')] += 1
            count[('tfnsw-historic-cycle-counters', 'days')] += sum(daily['days'])

    # the pop-up cycleways, July 2020 to the lockdown of June 2021: one column a counter, riders a day
    path = D / TF['daily20'].rsplit('/', 1)[1]
    rows = list(_xlsx.rows(path, 'Daily Counts'))
    head = [re.sub(r'\s+', ' ', str(h or '')).strip() for h in rows[0]]
    split = {'Bridge Road (both directions)': (('westbound', 'eastbound'), head.index('Bridge Rd, Glebe (Westbound)'), head.index('Bridge Rd, Glebe (Eastbound)'))}
    for col, title in enumerate(head):
        if title not in POPUP:
            continue
        days, first = {}, {}
        dirs, a, b = split.get(title, (None, None, None))
        for r in rows[1:]:
            if not r or r[0] is None or not isinstance(r[0], (int, float)):
                continue
            d = _xlsx.excel_date(r[0]).date()
            n = _num(r[col]) if col < len(r) else None
            if d < LOCKDOWN and n is not None:
                days[d] = n
                if dirs:
                    x, y = _num(r[a]) if a < len(r) else None, _num(r[b]) if b < len(r) else None
                    if x is not None and y is not None and abs(x + y - n) < 0.5 and x + y > 0:
                        first[d] = x
        days = {d: n for d, n in days.items() if n > 0}
        if not days:
            continue
        la, lo = marks[POPUP[title]]
        slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
        daily = daily_means(days, first if dirs and first else None)
        if not put(sites, C.site(f'tfnsw-historic-cycle-counters:{slug}', SRC['tfnsw-historic-cycle-counters'], 'ride', title, la, lo, min(days), max(days),
                          C.empty_week(), dirs=dirs if first else None, daily=daily)):
            continue
        count[('tfnsw-historic-cycle-counters', 'sites')] += 1
        count[('tfnsw-historic-cycle-counters', 'days')] += sum(daily['days'])


# ---- station bike sheds ------------------------------------------------------------------------------------------------------

SHEDS = {
    '2026': f'{HUB}/8b968287-82d2-4064-9964-15165e4f245a/resource/a7a8afce-3d74-435e-b329-8997c9a31192/download/all-sheds-access-report-jan-to-july-26.xlsx',
    '2025': f'{HUB}/8b968287-82d2-4064-9964-15165e4f245a/resource/f8b04bd4-8fdb-4a21-b03b-33c77886f4ed/download/all-sheds-access-report-jan-2025-to-dec-2025.xlsx',
}
SHED_PLACES = 'https://opendata.transport.nsw.gov.au/data/dataset/c2dd41ef-e4d1-4c98-8e8f-d6c493360e5f/resource/41dd1572-f477-48bc-abb2-888ec0accb80/download/bike_lockers_sheds.geojson'
# The access report names a shed one way and the sheds list another. Matched by the station's name; these five need more:
# Sydenham has two sheds, and the report's "Sydenham 2 North Metro" is the northern plaza's by its name, so "Sydenham Metro"
# is taken to be the southern plaza's; the sheds list spells Bankstown "Bansktown".
SHED_ALIAS = {'Sydenham 2 North Metro': 'Sydenham Station, Northern Plaza', 'Sydenham Metro': 'Sydenham Station, Southern Plaza',
              'Bankstown Metro': 'Bansktown Station (North Tce)', 'Campbelltown1': 'Campbelltown Station  (Hurley St), Campbelltown',
              'Victoria Cross Metro': 'Victoria Cross Station, North Sydney'}


def bike_sheds(sites):
    places = C.get_json(SHED_PLACES, D / 'bike_lockers_sheds.geojson')
    sheds = [f for f in places['features'] if 'Shed' in str(f['properties'].get('Type'))]
    events = defaultdict(lambda: defaultdict(Counter))  # shed -> day -> hour -> entries
    seen = defaultdict(lambda: [None, None])
    for y, u in SHEDS.items():
        path = D / u.rsplit('/', 1)[1]
        C.get(u, path)
        for sheet in _xlsx.sheets(path):
            col = None
            for r in _xlsx.rows(path, sheet):
                if col is None:
                    if r and r[0] == 'Source':
                        col = {h: i for i, h in enumerate(r)}
                    continue
                if not r or not r[0] or len(r) <= max(col.values()):
                    continue
                t = _xlsx.excel_date(r[col['Local Time']])
                cat = re.sub(r'\s+', '', str(r[col['Category']]))
                name = str(r[0]).strip()
                sp = seen[name]
                sp[0] = min(sp[0] or t.date(), t.date())
                sp[1] = max(sp[1] or t.date(), t.date())
                if cat == 'UserGrantedIn':
                    events[name][t.date()][t.hour] += 1
    last = max(s[1] for s in seen.values())
    start = date(last.year - 1, last.month, 1) + timedelta(days=31)
    start = date(start.year, start.month, 1)  # the twelve whole months to the newest
    for name in sorted(events):
        loc = SHED_ALIAS.get(name)
        if loc:
            f = next(f for f in sheds if f['properties']['Location'] == loc)
        else:
            key = re.sub(r'\s*(Metro|B-line)\s*$', '', name).lower()
            f = [f for f in sheds if f['properties']['Location'].lower().startswith(key)]
            if len(f) != 1:
                raise RuntimeError(f'bike shed {name!r}: {len(f)} matches in the sheds list')
            f = f[0]
        s = C.Series(zero_fill=True)
        s.span = (max(seen[name][0], start), seen[name][1])
        for d, hrs in events[name].items():
            for h, n in hrs.items():
                s.add(d, h, n)
        wk, _, first, lastd = s.week(HOL, start=start)
        lon, lat = f['geometry']['coordinates']
        if not put(sites, C.site(f'tfnsw-bike-shed-usage:{re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")}', SRC['tfnsw-bike-shed-usage'], 'ride',
                          f'Bike shed, {f["properties"]["Location"].strip()}', lat, lon, first, lastd, wk)):
            continue
        count[('tfnsw-bike-shed-usage', 'sites')] += 1
        count[('tfnsw-bike-shed-usage', 'hours')] += 24 * sum(wk[k][1] for k in C.KINDS)


def main():
    sites = []
    C.say('City of Sydney walking surveys'); walking_surveys(sites)
    C.say('City of Sydney automatic counters'); automatic(sites)
    C.say('City of Sydney bicycle counts'); bicycle_counts(sites)
    C.say('Transport for NSW cycleway counters'); tfnsw_counters(sites)
    C.say('Station bike sheds'); bike_sheds(sites)
    C.write(CITY, SOURCES, sites)
    for (src, what), n in sorted(count.items()):
        C.say(f'  {src}: {n:,} {what}')


if __name__ == '__main__':
    main()
