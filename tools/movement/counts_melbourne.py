"""Melbourne's counts.json: every open count of people walking and riding, as the typical week the model is fitted to
(docs/ACTIVE_TRAVEL_PLAN.md, workstream C; the shape is "The counts" in its contract).

    python3 -I tools/movement/counts_melbourne.py [--fresh]

writes shared/movement/melbourne/counts.json from open downloads kept in .geo/melbourne/counts/dl/ (fetched on the first
run, or again with --fresh; about 260 MB, most of it two years of the State's bicycle counters). Five sources:

  com-pedestrian-hourly           the City of Melbourne's pedestrian counters, the last twelve months, each way
  com-transport-activity-counts   the City's count lines: people walking, riding and on e-scooters by hour, the last twelve
                                  months from the dataset's own monthly archive, whose rows carry each line's position (written
                                  with doubled braces); each line's kind from its name. Scooters are counted with riding, and
                                  kept apart in the optional `scooters`, their means by hour over the same days
  casey-pedestrian-hourly         Casey's ten street channels (Berwick, Narre Warren, Cranbourne): not its doors, occupancy or
                                  dwell channels, nor the three with wrong coordinates, which are all building channels
  dtp-bicycle-volume-speed        the State's bicycle counters, every bicycle to the second, each site's last 365 days to
                                  June 2024, when publication stopped
  com-super-tuesday-bike-counts   the City's copy of Bicycle Network's Super Tuesday counts, 7 to 9 am, each site's last year
                                  (2010 to 2017); asked for its totals only, never its counts of riders by sex

Beside the hours the file uses the contract's optional fields (its amendments of 7 December 2026): `on` (what a line or
counter stands on), `scooters`, `purpose` and `note` on a site; `asof` and `note` on a source. For the three live feeds (the
City's pedestrian counters and count lines, Casey's channels) it adds the amendment of 8 December: `byWeekday` on each site,
its weekday means for each day from Monday to Friday over the same days, and `spread` on the source, how far the feed's summed
hour ordinarily varies about its usual in each hour of the week (`_counts.spread`). The hand-over,
docs/active-travel/handoff-counts.md, gives the reasons.

Left out: Port Phillip's transport surveys (data.gov.au `transport`, CC BY 2.5 AU: riders through 24 junctions in October
2019 and people on footpaths from 2013). None of the four files places a site: `Site_geom` is empty in every row of
bikes.csv, and the others name streets only. Placing them would mean geocoding street names, which this project does not do.
"""
import csv
import gzip
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _counts as C  # noqa: E402
from holidays import holidays  # noqa: E402

CITY = 'melbourne'
D = C.dl_dir(CITY)
HOL = holidays('vic')
BOX = C.bounds(CITY)
TZ = ZoneInfo('Australia/Melbourne')
ODS = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets'
CASEY = 'https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets'
ARCHIVE = 'https://archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads'
TV = 'https://opendata.transport.vic.gov.au/dataset/7f12d75d-2da5-441e-9228-fd49f2ca5673/resource'

# The twelve months to the newest whole day the City's tables hold when this was written; --until moves it.
UNTIL = date.fromisoformat(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--until=')), '2026-12-06'))
SINCE = UNTIL - timedelta(days=364)
# The count lines' hourly table changed at 2 pm on 18 November 2026: from that hour every line, and every class on it (people,
# bicycles, cars, buses), holds about a twelfth of what it held the weeks before, while the City's pedestrian counters on
# the same streets carry on unchanged. Their twelve months therefore end on the last whole day before it.
TAC_UNTIL = min(UNTIL, date(2026, 11, 17))
TAC_SINCE = TAC_UNTIL - timedelta(days=364)
# A counter that writes no row for an hour nobody passed was working through a day if each of these blocks has a row.
DAYTIME = [range(7, 11), range(11, 15), range(15, 19)]

SOURCES = [
    {'id': 'com-pedestrian-hourly', 'name': 'City of Melbourne, pedestrian counters', 'method': 'automatic', 'licence': 'CC BY 4.0', 'asof': '2026-12',
     'note': 'Counts each way by the hour. The table writes no row for an hour nobody passed: a day counts when each block of 7 to 11 am, 11 am to 3 pm and 3 to 7 pm has a row, and its other empty hours are zero.'},
    {'id': 'com-transport-activity-counts', 'name': 'City of Melbourne, transport activity counts', 'method': 'automatic', 'licence': 'CC BY 4.0', 'asof': '2026-11',
     'note': 'Computer vision counting people walking, riding and on e-scooters across a line on a path, a crossing, a cycle lane or a road, by the hour. Riding is cyclists and e-scooters together; scooters holds the e-scooters within it, by hour. Days as for the pedestrian counters. The twelve months end on 17 November 2026: from 2 pm on 18 November every line holds about a twelfth of its usual count, while the pedestrian counters do not change.'},
    {'id': 'casey-pedestrian-hourly', 'name': 'City of Casey, pedestrian counters', 'method': 'automatic', 'licence': 'CC BY 3.0', 'asof': '2026-12',
     'note': 'Street channels in three suburban centres, from the portal\'s rolling window of about four months, rows marked Active only. Some channels count one way only, as their names say.'},
    {'id': 'dtp-bicycle-volume-speed', 'name': 'Department of Transport and Planning, bicycle counters', 'method': 'automatic', 'licence': 'CC BY 4.0', 'asof': '2024-06',
     'note': 'Every bicycle over an in-ground counter. Publication stopped on 24 June 2024; each site\'s means are its last 365 days. Rows exist only for bicycles: a day counts when each block of 6 to 11 am, 11 am to 4 pm and 4 to 9 pm has one.'},
    {'id': 'com-super-tuesday-bike-counts', 'name': 'City of Melbourne, Super Tuesday bicycle counts', 'method': 'survey', 'licence': 'CC BY 4.0', 'asof': '2017-03',
     'note': 'Volunteers\' count of riders through a junction from 7 to 9 am on one Tuesday in March, 2010 to 2017; each site\'s last year.'},
]
SRC = {s['id']: i for i, s in enumerate(SOURCES)}
count = Counter()
# The live feeds' sites, by (source, mode): (series, first day, last day, site), from which each feed's spread is made.
LIVE = defaultdict(list)


def put(sites, s, live=None):
    """Keep a site that lies on the map; `live` is (series, first day, last day) for a site with a live counter, which then
    enters its feed's spread."""
    if not C.inside(BOX, s['lat'], s['lon']):
        C.say(f'  outside the map: {s["id"]} {s["name"]}')
        count[(SOURCES[s['src']]['id'], 'outside the map')] += 1
        return False
    sites.append(s)
    count[(SOURCES[s['src']]['id'], 'sites')] += 1
    count[(SOURCES[s['src']]['id'], 'site-days')] += sum(s['days'])
    if live:
        LIVE[(SOURCES[s['src']]['id'], s['mode'])].append((*live, s))
    return True


def window(s, since=SINCE, until=UNTIL, **kw):
    return s.week(HOL, start=since, end=until, **kw)


# ---- the City's pedestrian counters ------------------------------------------------------------------------------------------

def pedestrian_counters(sites):
    rows = C.get(C.ods_url(ODS, 'pedestrian-counting-system-monthly-counts-per-hour', 'exports/csv',
                           select='location_id,sensing_date,hourday,direction_1,direction_2,pedestriancount',
                           where=f"sensing_date >= date'{SINCE}' and sensing_date <= date'{UNTIL}'", delimiter=','),
                 D / f'com-pedestrian-hourly-{SINCE}_{UNTIL}.csv', timeout=900)
    locs = json.loads(C.get(C.ods_url(ODS, 'pedestrian-counting-system-sensor-locations', 'exports/json'), D / 'com-pedestrian-sensor-locations.json'))
    series = defaultdict(lambda: C.Series(blocks=DAYTIME))
    n = 0
    for r in csv.DictReader(io.StringIO(rows.decode('utf-8-sig'))):
        n += 1
        one = int(r['direction_1']) if r['direction_1'] else None
        two = int(r['direction_2']) if r['direction_2'] else None
        series[int(r['location_id'])].add(date.fromisoformat(r['sensing_date']), int(r['hourday']), int(r['pedestriancount']), one, two)
    count[('com-pedestrian-hourly', 'rows')] = n
    by = {int(l['location_id']): l for l in locs}
    for lid, s in sorted(series.items()):
        l = by.get(lid)
        if not l:
            C.say(f'  pedestrian counter {lid} is not in the sensor list: left out')
            continue
        d1, d2 = (str(l.get('direction_1') or '').strip(), str(l.get('direction_2') or '').strip())
        directional = bool(d1 and d2 and d1 != d2)
        wk, fwd, first, last = window(s, directional=directional)
        if not first:
            C.say(f'  pedestrian counter {lid} ({l["sensor_description"]}) has no whole day in the window: left out')
            continue
        put(sites, C.site(f'com-pedestrian-hourly:{lid}', SRC['com-pedestrian-hourly'], 'walk', str(l['sensor_description']).strip(),
                          float(l['latitude']), float(l['longitude']), first, last, wk,
                          dirs=(d1.lower(), d2.lower()) if directional else None, forward=fwd,
                          byWeekday=s.by_weekday(HOL, SINCE, UNTIL),
                          note='indoors' if str(l.get('location_type')).lower() == 'indoor' else None), live=(s, SINCE, UNTIL))


# ---- the City's count lines ------------------------------------------------------------------------------------------------

def line_kind(name):
    """What a count line is drawn across, from its name (the source's CountLineName): crossing, cycle lane, road, path or
    other. Southern Cross is a place: 'S11_SouthernCrossBridge_path_bn003' is a path on the bridge, not a crossing."""
    s = re.sub(r'southern ?cross', '', name.lower())
    if re.search(r'cross|corss', s):
        return 'crossing'
    if re.search(r'cycle|bike|bicycle', s):
        return 'cycle lane'
    if re.search(r'road', s):
        return 'road'
    if re.search(r'path|promenade|trail|steps|entrance|walk|ramp|bridge', s):
        return 'path'
    return 'other'


def line_name(name):
    """'S07_LaTrobeSt_East_Crossing_bn003' -> 'La Trobe St, East, Crossing'"""
    s = re.sub(r'^[Ss]\d+_', '', name.strip())
    s = re.sub(r'_(bn|clm|com)\d+$', '', s)
    s = re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', ' ', s)
    return ', '.join(p.strip() for p in s.split('_') if p.strip()) or name


def geometry(text):
    """The archive's GeometryCollection, written with doubled braces: the line's two ends and a point beside it."""
    g = json.loads(text.replace('{{', '{').replace('}}', '}'))
    line = next(x for x in g['geometries'] if x['type'] == 'LineString')['coordinates']
    return line


def fine(x):
    """A scooter mean: three decimals below one, two below ten, one above, so a share of a quiet hour survives rounding."""
    return round(x, 3 if x < 1 else 2 if x < 10 else 1)


def archive_months():
    m, out = date(TAC_SINCE.year, TAC_SINCE.month, 1), []
    while m <= TAC_UNTIL:
        out.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    return out


def count_lines(sites):
    walk, ride = defaultdict(lambda: C.Series(blocks=DAYTIME)), defaultdict(lambda: C.Series(blocks=DAYTIME))
    scoot = defaultdict(Counter)  # line -> (day, hour) -> e-scooters
    names, where, rows = {}, {}, 0
    for m in archive_months():
        body = C.get(f'{ARCHIVE}/{m.year}/{m.year}-{m.month:02d}.csv.gz', D / 'tac' / f'{m.year}-{m.month:02d}.csv.gz')
        for r in csv.DictReader(io.TextIOWrapper(io.BytesIO(C.gunzip(body)), encoding='utf-8-sig')):
            lid = r['CountLineId']
            names[lid] = r['CountLineName']
            if r['geometry']:
                where[lid] = r['geometry']
            # the local clock time, offset and all: "2026-11-01T02:00:00+11:00"
            d, h = date.fromisoformat(r['datetime'][:10]), int(r['datetime'][11:13])
            if not (TAC_SINCE <= d <= TAC_UNTIL):
                continue
            rows += 1
            # read only people walking, riding and on scooters; the vehicle and emergency classes are not ours
            p, c, e = (int(r[k] or 0) for k in ('pedestrian', 'cyclist', 'escooter'))
            walk[lid].add(d, h, p)
            ride[lid].add(d, h, c + e)
            scoot[lid][(d, h)] += e
    count[('com-transport-activity-counts', 'rows')] = rows
    for lid in sorted(walk, key=int):
        if lid not in where:
            C.say(f'  count line {lid} has no geometry in the archive: left out')
            continue
        (lo1, la1), (lo2, la2) = geometry(where[lid])[:2]
        lat, lon = (la1 + la2) / 2, (lo1 + lo2) / 2
        kind, name = line_kind(names[lid]), line_name(names[lid])
        for mode, s in (('walk', walk[lid]), ('ride', ride[lid])):
            if mode == 'walk' and kind in ('road', 'cycle lane'):
                continue  # people crossing a line on a carriageway or in a cycle lane are not a footpath's flow
            wk, _, first, last = window(s, TAC_SINCE, TAC_UNTIL)
            days = sum(wk[k][1] for k in C.KINDS)
            if days < 7:
                continue
            total = sum(sum(v for v in wk[k][0] if v) * wk[k][1] for k in C.KINDS)
            if total / days < 1:
                continue  # fewer than one a day: the line is not drawn where this mode goes
            extra = {}
            if mode == 'ride':
                # the e-scooters within the riding means: the same days, the same hours, each mean a little finer than r1
                used = s.days(HOL, TAC_SINCE, TAC_UNTIL)
                sums = {k: [0] * 24 for k in C.KINDS}
                for d, k in used:
                    for h in range(24):
                        sums[k][h] += scoot[lid][(d, h)]
                extra['scooters'] = {k: ([fine(v / wk[k][1]) for v in sums[k]] if wk[k][1] else [None] * 24) for k in C.KINDS}
                e = sum(sum(v) for v in sums.values())
                count[('com-transport-activity-counts', 'scooters')] += e
                count[('com-transport-activity-counts', 'cyclists')] += sum(sum(v for v in s.n[d] if v) for d, _ in used) - e
            put(sites, C.site(f'com-transport-activity-counts:{lid}:{mode}', SRC['com-transport-activity-counts'], mode, name, lat, lon,
                              first, last, wk, byWeekday=s.by_weekday(HOL, TAC_SINCE, TAC_UNTIL), on=kind, **extra),
                live=(s, TAC_SINCE, TAC_UNTIL))


# ---- Casey's street channels -------------------------------------------------------------------------------------------------

STREETS = ('Berwick Village', 'Narre Warren Village', 'Cranbourne High Street')


def casey(sites):
    rows = json.loads(C.get(C.ods_url(CASEY, 'pedestrian', 'exports/json', select='date,dev_site,devicename,location_desc,dev_netid,dev_label,val_calibrated,loc_lat,loc_lng',
                                      where='dev_site in (' + ','.join(f"'{s}'" for s in STREETS) + ')'), D / 'casey-pedestrian-streets.json'))
    count[('casey-pedestrian-hourly', 'rows')] = len(rows)
    series, meta = defaultdict(C.Series), {}
    for r in rows:
        if r['dev_label'] != 'Active' or r['val_calibrated'] is None:
            continue
        t = datetime.fromisoformat(r['date']).astimezone(TZ)
        series[r['dev_netid']].add(t.date(), t.hour, r['val_calibrated'])
        meta[r['dev_netid']] = r
    for nid, s in sorted(series.items()):
        r = meta[nid]
        wk, _, first, last = s.week(HOL)
        if not first:
            continue
        name = f'{r["dev_site"]}, {r["devicename"].strip()}: {r["location_desc"].split(" - ", 1)[-1].strip()}'
        put(sites, C.site(f'casey-pedestrian-hourly:{nid}', SRC['casey-pedestrian-hourly'], 'walk', name, r['loc_lat'], r['loc_lng'], first, last, wk,
                          byWeekday=s.by_weekday(HOL)), live=(s, None, None))


# ---- the State's bicycle counters --------------------------------------------------------------------------------------------

BVS = {'2023': f'{TV}/6c61754e-e5fe-47d8-b4fe-8077a85bfe54/download/bicycle_volume_speed_2023.zip',
       '2024': f'{TV}/04816129-f379-42fd-9848-3582683cc996/download/bicycle_volume_speed_2024.zip'}
BVS_SITES = f'{TV}/7f25d12e-99a6-48b4-97ff-af6554fa7118/download/bike_site_listing.csv'
RIDE_DAYTIME = [range(6, 11), range(11, 16), range(16, 21)]


def bicycle_counters(sites):
    legs = {r['LOC_LEG']: r for r in csv.DictReader(io.StringIO(C.get(BVS_SITES, D / 'bike_site_listing.csv').decode('utf-8-sig')))}
    # (leg, day) -> the hours of the weekly file that holds that day fullest: the weekly windows overlap
    best = {}
    for y, u in BVS.items():
        z = zipfile.ZipFile(io.BytesIO(C.get(u, D / u.rsplit('/', 1)[1], timeout=1800)))
        for wname in z.namelist():
            if not re.match(r'^\d{4}-\d\d-\d\d_IND\.zip$', wname):
                continue  # one stray zip of Black Rock in 2020
            wz = zipfile.ZipFile(io.BytesIO(z.read(wname)))
            for f in wz.namelist():
                hours = defaultdict(lambda: [0] * 24)
                for r in csv.DictReader(io.TextIOWrapper(wz.open(f), encoding='utf-8-sig', errors='replace')):
                    if r.get('VEHICLE', 'CYCLE').strip() != 'CYCLE':
                        continue
                    try:
                        d = datetime.strptime(r['DATE'], '%d/%m/%Y').date()
                        h = int(r['TIME'][:2])
                    except (ValueError, TypeError):
                        continue
                    hours[(r['LOC_LEG'], d)][h] += 1
                for k, hrs in hours.items():
                    if k not in best or sum(hrs) > sum(best[k]):
                        best[k] = hrs
    count[('dtp-bicycle-volume-speed', 'bicycles')] = sum(sum(h) for h in best.values())
    byleg = defaultdict(set)
    for leg, d in best:
        byleg[leg].add(d)
    bysite = defaultdict(list)
    for leg, r in legs.items():
        bysite[r['SITE_XN_ROUTE']].append(r)
    for site, ls in sorted(bysite.items(), key=lambda x: int(x[0])):
        ls.sort(key=lambda r: int(r['LOC_LEG']))
        seen = {r['LOC_LEG']: byleg.get(r['LOC_LEG'], set()) for r in ls}
        if not any(seen.values()):
            continue
        last = max(max(v) for v in seen.values() if v)
        start = last - timedelta(days=364)
        # the legs that counted in the site's last year; a day counts only if each of them has it, or the total would
        # be one leg's
        ls = [r for r in ls if any(start <= d <= last for d in seen[r['LOC_LEG']])]
        ids = [r['LOC_LEG'] for r in ls]
        days = set.intersection(*(seen[leg] for leg in ids))
        if not days:
            continue
        two = len(ls) == 2 and ls[0]['BEARING_DESC'] != ls[1]['BEARING_DESC']
        s = C.Series(blocks=RIDE_DAYTIME)
        for d in days:
            per = [best[(leg, d)] for leg in ids]
            for h in range(24):
                a = [p[h] for p in per]
                if sum(a):
                    s.add(d, h, sum(a), a[0] if two else None, a[1] if two else None)
        wk, fwd, first, lastd = s.week(HOL, start=start, end=last, directional=two)
        if not first:
            continue
        r0 = ls[0]
        # 'ANN TRAIL NO:1 NW BD 104M SOUTH OF WHITEHORSE RD' -> 'Ann Trail No:1 104 m South Of Whitehorse Rd': the leg's bearing is in dirs
        name = re.sub(r'\s+', ' ', re.sub(r'\b[NSEW]{1,2} ?BD\b', '', r0['TFM_DESC'])).strip().title()
        name = re.sub(r'\b(\d+) ?M\b', r'\1 m', name)
        dirs = (ls[0]['BEARING_DESC'].lower().replace(' bound', 'bound'), ls[1]['BEARING_DESC'].lower().replace(' bound', 'bound')) if two else None
        put(sites, C.site(f'dtp-bicycle-volume-speed:{site}', SRC['dtp-bicycle-volume-speed'], 'ride', name, float(r0['GPS_LAT']), float(r0['GPS_LONG']),
                          first, lastd, wk, dirs=dirs, forward=fwd, on=r0['SURFACE_TYPE'].strip().lower() or None, purpose=(r0['PURPOSE'] or '').strip().lower() or None))


# ---- Super Tuesday -----------------------------------------------------------------------------------------------------------

QUARTERS = ['7_00_am', '7_15_am', '7_30_am', '7_45_am', '8_00_am', '8_15_am', '8_30_am', '8_45_am']


def super_tuesday(sites):
    # only the fields used: the records also count riders by sex, which this project never reads or keeps
    rows = json.loads(C.get(C.ods_url(ODS, 'annual-bike-counts-super-tuesday', 'exports/json',
                                      select='site_id,latitude,longitude,description,year,total,' + ','.join(f'`{q}`' for q in QUARTERS)),
                            D / 'com-super-tuesday.json'))
    newest = {}
    for r in rows:
        if r['site_id'] is None or any(r.get(q) in (None, '') for q in QUARTERS):
            continue
        if r['site_id'] not in newest or int(r['year']) > int(newest[r['site_id']]['year']):
            newest[r['site_id']] = r
    for sid, r in sorted(newest.items()):
        q = [int(r[k]) for k in QUARTERS]
        hours = [None] * 24
        hours[7], hours[8] = float(sum(q[:4])), float(sum(q[4:]))
        y = int(r['year'])
        wk = {'weekday': (hours, 1), 'saturday': ([None] * 24, 0), 'sunday': ([None] * 24, 0)}
        put(sites, C.site(f'com-super-tuesday-bike-counts:{sid}', SRC['com-super-tuesday-bike-counts'], 'ride', str(r['description']).strip(),
                          float(r['latitude']), float(r['longitude']), date(y, 3, 1), date(y, 3, 1), wk))


def main():
    sites = []
    steps = [('City of Melbourne pedestrian counters', pedestrian_counters), ('City of Melbourne count lines', count_lines), ('Casey', casey),
             ('State bicycle counters', bicycle_counters), ('Super Tuesday', super_tuesday)]
    only = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--only=')), None)
    for title, f in steps:
        if only and f.__name__ not in only:
            continue
        C.say(title)
        f(sites)
    sources = [dict(s) for s in SOURCES]
    for (src, mode), members in sorted(LIVE.items()):
        sp, ratios = C.spread(members, HOL)
        sources[SRC[src]].setdefault('spread', {})[mode] = sp
        weeks = [n for row in sp['weeks'] for n in row if n]
        sds = [x for row in sp['sd'] for x in row if x is not None]
        means = [sum(r) / len(r) for r in ratios.values() if r]
        C.say(f'  {src} {mode}: spread over {len(members)} sites, {sp["period"][0]} to {sp["period"][1]}, {min(weeks)} to {max(weeks)} weeks an hour, '
              f'sd {min(sds):.3f} to {max(sds):.3f}, mean ratio {min(means):.3f} to {max(means):.3f}')
    C.write(CITY, sources, sites)
    for (src, what), n in sorted(count.items()):
        C.say(f'  {src}: {n:,} {what}')


if __name__ == '__main__':
    main()
