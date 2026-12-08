"""The travel surveys' totals the model is held to, and the two walking decays no source gave.

Sydney: the Household Travel Survey's published tables (Transport for NSW): trips on an average weekday by mode for the
households of each council area, SA3 and Greater Sydney, and journeys by purpose. Bicycle is inside "Other"; no hour.
Melbourne: VISTA's trip files (Department of Transport and Planning), weighted: trips per person per day by mode for each
council area, weekday and weekend; when trips start, by purpose; how long they are; how much walking is a leg of a trip by
another mode. VISTA's unit records are only ever summed: no figure here rests on fewer than MIN_N trips.
"""
import re
import numpy as np
from .xlsx import sheets, rows

MIN_N = 30
HTS_MODE = {'Walk only': 'walk', 'Walk linked': 'walkLeg', 'Public transport': 'pt', 'Vehicle driver': 'carDriver',
            'Vehicle passenger': 'carPassenger', 'Other': 'other'}
HTS_PURPOSE = {'Commute': 'commute', 'Work related business': 'workBusiness', 'Education/childcare': 'education', 'Shopping': 'shopping',
               'Personal business': 'personalBusiness', 'Social/recreation': 'socialRecreation', 'Serve passenger': 'servePassenger', 'Other': 'other'}
VISTA_MODE = {'Walking': 'walk', 'Running/jogging': 'run', 'Jogging': 'run', 'Bicycle': 'bicycle', 'e-Scooter': 'scooter', 'Train': 'pt', 'Tram': 'pt',
              'Public Bus': 'pt', 'School Bus': 'schoolBus', 'Vehicle Driver': 'carDriver', 'Vehicle Passenger': 'carPassenger', 'Taxi': 'carPassenger',
              'Rideshare Service': 'carPassenger', 'Motorcycle': 'other', 'Mobility Scooter': 'other', 'Plane': 'other', 'Other': 'other'}
VISTA_PURPOSE = {'Work Related': 'work', 'Education': 'education', 'Buy Something': 'shopping', 'Social': 'social', 'Recreational': 'recreation',
                 'Personal Business': 'personalBusiness', 'Pick-up or Drop-off Someone': 'escort', 'Accompany Someone': 'escort',
                 'Pick-up or Deliver Something': 'delivery', 'Change Mode': 'changeMode'}
WAVES_NEW = ('2022_2023', '2023_2024', '2024_2025')


RELIABILITY = {'*': 'relative standard error 25 to 50%: use with caution', '**': 'relative standard error over 50%: too unreliable for general use'}


def reliability(label):
    """The survey's stars on a label: '**', '*' or None."""
    if label.endswith('**'): return '**'
    if label.endswith('*'): return '*'
    return None


def hts(dl):
    """{(kind, code): {'name', 'years': {year: {'trips': {mode: {...}}, 'journeys': {purpose: {...}}}}}} from the three workbooks."""
    out = {}
    specs = (('hts_region.xlsx', 'Region by Mode', 'Region by Purpose', 'gccsa'), ('hts_lga.xlsx', 'Data by Mode', 'Data by Purpose', 'lga'),
             ('hts_sa3.xlsx', 'SA3 by Mode', 'SA3 by Purpose', 'sa3'))
    for f, msheet, psheet, kind in specs:
        sh = sheets(f'{dl}/{f}')
        for sheetname, part in ((msheet, 'trips'), (psheet, 'journeys')):
            rs = list(rows(sh[sheetname]))
            h = rs[0]
            for r in rs[1:]:
                if not r or r[0] is None: continue
                d = dict(zip(h, r))
                rid = int(d[h[1]])
                code = {'gccsa': {1: '1GSYD'}.get(rid), 'lga': '1' + f'{rid:04d}', 'sa3': str(rid)}[kind]
                if code is None: continue  # Hunter and Illawarra lie outside the box
                name = re.sub(r'\s*\^$', '', str(d[h[2]]).strip())
                caution = str(d[h[2]]).strip().endswith('^')
                lab = str(d[h[3]]).strip()
                base = lab.rstrip('*').strip()
                key = (HTS_MODE if part == 'trips' else HTS_PURPOSE).get(base)
                if key is None: continue
                reg = out.setdefault((kind, code), {'name': name, 'years': {}})
                y = reg['years'].setdefault(str(d['FINANCIAL_YEAR']), {'trips': {}, 'journeys': {}, **({'caution': True} if caution else {})})
                if part == 'trips':
                    y['trips'][key] = {'perDay': d['TRIPS_BY_MODE'], 'km': d['TRIP_AVG_DISTANCE'], 'min': d['TRIP_AVG_TIME'], 'reliability': reliability(lab)}
                else:
                    y['journeys'][key] = {'perDay': d['JOURNEYS_BY_MODE'], 'km': d['JOURNEY_AVG_DISTANCE'], 'min': d['JOURNEY_AVG_TIME'], 'reliability': reliability(lab)}
    return out


# -- VISTA
def _vista_view(con, d):
    """One view over every wave's trips: wave, ids, day type, hour, mode and purpose, length, legs, and its weight scaled so
    that each wave's weights average one (so that pooled waves count by their trips, not by their weighting schemes)."""
    parts = []
    legs_new = ', '.join(f"mode{i}, try_cast(replace(dist{i}, ',', '') as double) dist{i}" for i in range(1, 10))
    for w in WAVES_NEW:
        parts.append(f"""select '{w}' wave, tripid, persid, hhid, dayType daytype, try_cast(replace(starthour, ',', '') as int) hr, linkmode, trippurp, destpurp1, destpurp2,
            destplace1, destplace2, try_cast(replace(cumdist, ',', '') as double) km, try_cast(replace(trippoststratweight, ',', '') as double) w, {legs_new},
            origpurp2, origlga, try_cast(replace(startime, ',', '') as int) t0, try_cast(replace(arrtime, ',', '') as int) t1
            from read_csv_auto('{d}/trips_vista_{w}.csv', all_varchar=true)""")
    parts.append(f"""select '2012_2020' wave, tripid, persid, hhid, case when try_cast(replace(wdtripwgt_LGA, ',', '') as double) > 0 then 'Weekday' else 'Weekend' end daytype,
        try_cast(replace(starthour, ',', '') as int) hr, linkmode, trippurp, destpurp1, destpurp2, destplace1, destplace2, try_cast(replace(cumdist, ',', '') as double) km,
        coalesce(try_cast(replace(wdtripwgt_LGA, ',', '') as double), 0) + coalesce(try_cast(replace(wetripwgt_LGA, ',', '') as double), 0) w, {legs_new},
        origpurp2, origLGA origlga, try_cast(replace(startime, ',', '') as int) t0, try_cast(replace(arrtime, ',', '') as int) t1
        from read_csv_auto('{d}/trips_vista_2012_2020_lga_v1.csv', all_varchar=true)""")
    # Numbers are read as text and cleaned first: the 2012-2020 file writes large weights with a thousands separator
    # ("1,675.90"), which a plain cast would silently turn into nothing. A table, not a view, so the files are read once.
    con.execute('create or replace table raw as ' + ' union all '.join(parts))
    con.execute("create or replace table trips as select *, w / avg(w) over (partition by wave) wn from raw where w > 0")


def _students(con, d):
    """Whether each person is at primary or secondary school (VISTA's studying), every wave; persid carries its wave."""
    parts = [f"select persid, studying from read_csv_auto('{d}/person_vista_{w}.csv', all_varchar=true)" for w in WAVES_NEW]
    parts.append(f"select persid, studying from read_csv_auto('{d}/persons_vista_2012_2020_lga_v1.csv', all_varchar=true)")
    con.execute('create or replace table stud as ' + ' union all '.join(parts))


def wilson(k, n, z=1.96):
    """The 95% Wilson interval of k in n (k and n may be weighted: a share times an effective sample size, and that size)."""
    if n <= 0: return [0.0, 1.0]
    p = k / n; den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den; half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(float(max(0.0, mid - half)), 4), round(float(min(1.0, mid + half)), 4)]


SCOOTER_THIN = 10


def scooters(con):
    """The share of riding (trips whose main mode is a bicycle or an e-scooter) made on e-scooters: overall, by day, by
    purpose, by the hour the trip starts and by the council it starts in, from the waves that ask about e-scooters
    (2022-23 on), weighted. Each share comes with the riding and scooter trips behind it and a 95% interval from those
    weighted share over the trips' effective number (Kish); null below MIN_N riding trips, and thin where fewer than SCOOTER_THIN scooter trips stand behind it."""
    from .riderlog import BANDS
    P = _purpose_case()
    rs = con.execute(f"""select origlga, {P} p, hr, daytype, linkmode = 'e-Scooter' s, wn from trips
        where wave <> '2012_2020' and linkmode in ('Bicycle', 'e-Scooter') order by all""").fetchall()
    lga = np.array([r[0] or '' for r in rs], object); pur = np.array([r[1] for r in rs], object)
    hr = np.array([r[2] if r[2] is not None else -1 for r in rs]); day = np.array([r[3] for r in rs], object)
    sc = np.array([bool(r[4]) for r in rs]); w = np.array([r[5] for r in rs], float)

    def share(m):
        n, k = int(m.sum()), int((m & sc).sum())
        e = {'ridingTrips': n, 'scooterTrips': k}
        if n < MIN_N: return {'share': None, **e, 'why': f'fewer than {MIN_N} riding trips in the sample'}
        p = float(w[m & sc].sum() / w[m].sum()); neff = float(w[m].sum() ** 2 / (w[m] ** 2).sum())  # Kish's effective sample size
        e = {'share': round(p, 4), 'ci95': wilson(p * neff, neff), **e, 'effectiveTrips': round(neff, 1)}
        if k < SCOOTER_THIN: e['thin'] = True
        return e
    allm = np.ones(len(rs), bool)
    return {'waves': list(WAVES_NEW), 'all': share(allm),
            'byDay': {d.lower(): share(day == d) for d in ('Weekday', 'Weekend')},
            'byPurpose': {p: share(pur == p) for p in sorted(set(pur))},
            'byHours': {b[2]: share((hr >= b[0]) & (hr < b[1])) for b in BANDS},
            'byCouncil': {v: share(lga == v) for v in sorted(set(lga)) if v}}


def _hhmm(m):
    m = int(round(m)); return f'{m // 60:02d}:{m % 60:02d}'


BELL_WINDOWS = {'arrive': (6 * 60, 11 * 60), 'leave': (13 * 60, 18 * 60)}


def bells(d):
    """When primary and secondary students reach school and leave it on weekdays, by quarter hour: VISTA's trips to school
    (destination purpose At school, by arrival time) and from it (origin purpose At school, by start time) of people at
    primary or secondary school, every wave pooled, weighted."""
    import duckdb
    con = duckdb.connect()
    _vista_view(con, d); _students(con, d)
    out = {'waves': [w[0] for w in con.execute("select distinct wave from trips order by 1").fetchall()]}
    for level in ('Primary', 'Secondary'):
        e = out[level.lower()] = {}
        for what, col, cond in (('arrive', 't1', "destpurp2 = 'At school'"), ('leave', 't0', "origpurp2 = 'At school'")):
            lo, hi = BELL_WINDOWS[what]
            x = con.execute(f"""select {col}, wn from trips join stud using (persid) where studying = '{level}' and daytype = 'Weekday' and {cond}
                and {col} is not null order by all""").fetchall()
            t = np.array([r[0] for r in x], float); w = np.array([r[1] for r in x], float)
            m = (t >= lo) & (t < hi)
            if m.sum() < MIN_N:
                e[what] = {'n': int(m.sum()), 'why': f'fewer than {MIN_N} trips'}; continue
            bins = np.arange(lo, hi + 1, 15)
            h = np.histogram(t[m], bins, weights=w[m])[0]
            peak = int(bins[np.argmax(h)])
            e[what] = {'window': [_hhmm(lo), _hhmm(hi)], 'n': int(m.sum()), 'outsideWindow': int((~m).sum()), 'median': _hhmm(_wq(t[m], w[m], [0.5])[0]),
                       'peak': [_hhmm(peak), _hhmm(peak + 15)], 'quarterHours': [round(float(v), 4) for v in h / h.sum()]}
    return out


def _wq(x, w, qs):
    o = np.argsort(x); x, w = x[o], w[o]
    c = np.cumsum(w) - w / 2; c /= w.sum()
    return [float(np.interp(q, c, x)) for q in qs]


def _mode_case(col='linkmode'):
    return 'case ' + ' '.join(f"when {col} = '{k}' then '{v}'" for k, v in VISTA_MODE.items()) + " else 'other' end"


def _purpose_case(col='trippurp'):
    return 'case ' + ' '.join(f"when {col} = '{k}' then '{v}'" for k, v in VISTA_PURPOSE.items()) + " else 'other' end"


def vista(d):
    import duckdb
    con = duckdb.connect()
    _vista_view(con, d)
    M, P = _mode_case(), _purpose_case()
    out = {}
    # trips per person per day, by council area of home, from the three recent waves pooled (ratio of weighted sums)
    hh = ' union all '.join(f"select hhid, homelga from read_csv_auto('{d}/household_vista_{w}.csv', all_varchar=true)" for w in WAVES_NEW)
    pp = ' union all '.join(f"select persid, hhid, dayType daytype, try_cast(replace(perspoststratweight, ',', '') as double) w from read_csv_auto('{d}/person_vista_{w}.csv', all_varchar=true)" for w in WAVES_NEW)
    con.execute(f'create or replace table hh as {hh}')
    # a few people carry no weight (NaN in the file): they and their trips are left out of the rates
    con.execute(f'create or replace table pp as select * from ({pp}) where w is not null and not isnan(w)')
    persons = con.execute("select homelga, daytype, sum(w), count(*) from pp join hh using (hhid) group by all order by all").fetchall()
    trips = con.execute(f"""select homelga, raw.daytype, {M} m, sum(raw.w), count(*) from raw join hh using (hhid) join pp using (persid)
        where wave <> '2012_2020' group by all order by all""").fetchall()
    unweighted_persons = con.execute(' + '.join(f"(select count(*) from read_csv_auto('{d}/person_vista_{w}.csv', all_varchar=true) where perspoststratweight ilike 'nan')" for w in WAVES_NEW).join(['select ', ''])).fetchone()[0]
    per = {}
    for lga, dt, wsum, n in persons:
        per[(lga, dt)] = (wsum, n)
    lgas = {}
    for lga, dt, m, wsum, n in trips:
        pw, pn = per.get((lga, dt), (0, 0))
        if pw <= 0: continue
        e = lgas.setdefault(lga, {}).setdefault(dt.lower(), {'persons': pn, 'trips': {}})
        e['trips'][m] = {'perPerson': round(wsum / pw, 4), 'n': n} if n >= MIN_N else {'perPerson': None, 'n': n, 'why': f'fewer than {MIN_N} trips in the sample'}
    out['lga'] = lgas
    out['personsWithoutWeight'] = unweighted_persons
    # the same for everyone the survey covers
    tot = {}
    for dt in ('Weekday', 'Weekend'):
        pw = sum(v[0] for k, v in per.items() if k[1] == dt)
        rs = con.execute(f"select {M} m, sum(raw.w), count(*) from raw join pp using (persid) where wave <> '2012_2020' and raw.daytype = '{dt}' group by all order by all").fetchall()
        tot[dt.lower()] = {m: {'perPerson': round(s / pw, 4), 'n': n} for m, s, n in rs if n >= MIN_N}
    out['all'] = tot

    # when trips start, by purpose: walking (recent waves), bicycle (all waves pooled), every mode (recent waves)
    rh = {}
    for label, where in (('walk', f"{M} = 'walk' and wave <> '2012_2020'"), ('bicycle', f"{M} = 'bicycle'"), ('all', "wave <> '2012_2020'")):
        rs = con.execute(f"select daytype, {P} p, hr, sum(wn), count(*) from trips where {where} and hr between 0 and 23 group by all order by all").fetchall()
        acc = {}
        for dt, p, hr, s, n in rs:
            for key in (p, 'all'):
                a = acc.setdefault((dt.lower(), key), [np.zeros(24), 0])
                a[0][hr] += s; a[1] += n
        rh[label] = {f'{dt}.{p}': {'shares': [round(float(v), 4) for v in a / a.sum()], 'n': n} for (dt, p), (a, n) in sorted(acc.items()) if n >= MIN_N}
    out['rhythms'] = rh

    # how long trips are, by mode and purpose
    tl = {}
    for label, where in (('walk', f"{M} = 'walk' and wave <> '2012_2020'"), ('run', f"{M} = 'run'"), ('bicycle', f"{M} = 'bicycle'"), ('scooter', f"{M} = 'scooter'")):
        x = con.execute(f"select km, wn, {P} p from trips where {where} and km > 0 order by all").fetchall()
        km = np.array([r[0] for r in x]); wn = np.array([r[1] for r in x]); pur = np.array([r[2] for r in x])
        res = {}
        for p in ['all'] + sorted(set(pur)):
            m = np.ones(len(km), bool) if p == 'all' else pur == p
            if m.sum() < MIN_N: continue
            q = _wq(km[m], wn[m], [0.25, 0.5, 0.75, 0.9])
            res[p] = {'n': int(m.sum()), 'meanKm': round(float((km[m] * wn[m]).sum() / wn[m].sum()), 3), 'p25': round(q[0], 3), 'median': round(q[1], 3),
                      'p75': round(q[2], 3), 'p90': round(q[3], 3)}
        waves = con.execute(f"select distinct wave from trips where {where}").fetchall()
        tl[label] = {'waves': sorted(w[0] for w in waves), 'byPurpose': res}
    out['tripLengths'] = tl

    # walking as a leg of a trip by another mode (recent waves): legs, their length, and the share of all walking they make
    legs = ' + '.join(f"(mode{i} = 'Walking')::int" for i in range(1, 10))
    legkm = ' + '.join(f"case when mode{i} = 'Walking' then coalesce(dist{i}, 0) else 0 end" for i in range(1, 10))
    rs = con.execute(f"""select daytype, {M} m, sum(w), sum(w * ({legs})), sum(w * ({legkm})), sum(w * km), count(*) from raw
        where wave <> '2012_2020' group by all order by all""").fetchall()
    wl = {}
    for dt, m, w, nl, kl, kt, n in rs:
        e = wl.setdefault(dt.lower(), {'walkTrips': 0, 'walkKm': 0, 'legs': 0, 'legKm': 0, 'byMode': {}})
        if m == 'walk':
            e['walkTrips'] += w; e['walkKm'] += kt or 0
        else:
            e['legs'] += nl or 0; e['legKm'] += kl or 0
            if n >= MIN_N: e['byMode'][m] = {'trips': w, 'legsPerTrip': round((nl or 0) / w, 3), 'legKmPerTrip': round((kl or 0) / w, 3), 'n': n}
    for dt, e in wl.items():
        e['legShareOfWalkingTrips'] = round(e['legs'] / (e['legs'] + e['walkTrips']), 4)
        e['legShareOfWalkingKm'] = round(e['legKm'] / (e['legKm'] + e['walkKm']), 4)
        for k in ('walkTrips', 'walkKm', 'legs', 'legKm'): e[k] = round(e[k])
        for v in e['byMode'].values(): v['trips'] = round(v['trips'])
    out['walkLegs'] = wl
    out['scooters'] = scooters(con)
    out['con'] = con
    return out


# -- the decays of walks to school and of visitors' walks
SCHOOL_WHERE = "destpurp2 = 'At school'"
VISIT_PLACES = ('Tourist Place', 'Gallery or Museum', 'Theatre', 'Lookout')
VISIT_WHERE = f"destplace2 in {VISIT_PLACES} and destpurp1 in ('Social', 'Recreational')"
CHECKS = {'work': ("destpurp1 = 'Work Related' and destpurp2 = 'Own Workplace'", 1.68), 'shops': ("destpurp1 = 'Buy Something'", 2.11)}


def fit_beta(km, w, persons=None, boot=1000, seed=7):
    """The decay beta of exp(-beta d) by maximum likelihood (one over the weighted mean length), with a 95% interval from
    resampling people (or trips where no person is given)."""
    km = np.asarray(km, float); w = np.asarray(w, float)
    beta = float(w.sum() / (w * km).sum())
    rng = np.random.default_rng(seed)
    if persons is None: persons = np.arange(len(km))
    u, inv = np.unique(persons, return_inverse=True)
    sw = np.bincount(inv, weights=w, minlength=len(u)); swd = np.bincount(inv, weights=w * km, minlength=len(u))
    bs = []
    for _ in range(boot):
        pick = rng.integers(0, len(u), len(u))
        bs.append(sw[pick].sum() / swd[pick].sum())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    med = _wq(km, w, [0.5])[0]
    return {'beta': beta, 'ci95': [float(lo), float(hi)], 'n': int(len(km)), 'people': int(len(u)), 'meanKm': float((w * km).sum() / w.sum()),
            'medianKm': med, 'betaFromMedian': float(np.log(2) / med) if med > 0 else None}


def decays(con):
    def get(where):
        x = con.execute(f"select km, wn, wave || ':' || persid from trips where linkmode = 'Walking' and km > 0 and {where} order by all").fetchall()
        return np.array([r[0] for r in x]), np.array([r[1] for r in x]), np.array([r[2] for r in x])
    res = {}
    for k, where in (('school', SCHOOL_WHERE), ('visitors', VISIT_WHERE)):
        res[k] = fit_beta(*get(where))
    for k, (where, iacono) in CHECKS.items():
        f = fit_beta(*get(where)); f['iacono'] = iacono; res['check_' + k] = f
    res['waves'] = [w[0] for w in con.execute("select distinct wave from trips order by 1").fetchall()]
    return res


# -- walks from work and back to it (the orchestrator's decision 7 of 8 December 2026: lunch held to the survey)
SHOPPING = 'Buy Something'     # VISTA's destination purpose for a trip to a shop (VISTA_PURPOSE: shopping)
FROM_WORK = {'out': "origpurp2 = 'Own Workplace' and destpurp1 not in ('At Home', 'Work Related')",
             'back': "destpurp2 = 'Own Workplace' and origpurp1 not in ('At Home', 'Work Related')"}


def from_work(d):
    """Walks from the walker's own workplace to somewhere other than home or other work, and back to it from such a place
    (lunch, a coffee, an errand in the working day), in the three latest waves: a worker a day (VISTA's weighted trips over
    its weighted people with any work, as the rates by council are made), their length (cumdist), the hours they start,
    and the purposes VISTA gives them, unweighted as `purpose_share` counts them, so that the purposes laid from homes can
    leave them out. A walk from work to another place and on (work, a cafe, a shop) counts only its first and last legs."""
    import duckdb
    con = duckdb.connect()
    M, P = _mode_case(), _purpose_case()
    tr = ' union all '.join(f"""select '{w}' wave, persid, dayType daytype, try_cast(replace(starthour, ',', '') as int) hr, linkmode, trippurp, origpurp1,
        origpurp2, destpurp1, destpurp2, try_cast(replace(cumdist, ',', '') as double) km, try_cast(replace(trippoststratweight, ',', '') as double) w
        from read_csv_auto('{d}/trips_vista_{w}.csv', all_varchar=true)""" for w in WAVES_NEW)
    pp = ' union all '.join(f"""select persid, dayType daytype, anywork, try_cast(replace(perspoststratweight, ',', '') as double) w
        from read_csv_auto('{d}/person_vista_{w}.csv', all_varchar=true)""" for w in WAVES_NEW)
    con.execute(f"create table pp as select * from ({pp}) where w is not null and not isnan(w)")
    con.execute(f"""create table t as select *, w / avg(w) over (partition by wave) wn,
        case when {FROM_WORK['out']} then 'out' when {FROM_WORK['back']} then 'back' end leg from ({tr}) where w > 0""")
    out = {}
    for dt in ('Weekday', 'Weekend'):
        workers, persons = con.execute(f"select sum(w) filter (where anywork = 'Yes'), sum(w) from pp where daytype = '{dt}'").fetchone()
        e = {}
        for leg in ('out', 'back', None):
            cond = f"leg = '{leg}'" if leg else 'leg is not null'
            s, n = con.execute(f"""select sum(t.w), count(*) from t join pp using (persid) where t.daytype = '{dt}' and {M} = 'walk' and {cond}""").fetchone()
            x = con.execute(f"select km, wn from t where daytype = '{dt}' and {M} = 'walk' and {cond} and km > 0").fetchall()
            km = np.array([r[0] for r in x]); wn = np.array([r[1] for r in x])
            one = {'perWorker': round(s / workers, 4), 'perPerson': round(s / persons, 4), 'n': n} if n >= MIN_N else {'perWorker': None, 'n': n,
                   'why': f'fewer than {MIN_N} trips in the sample'}
            if len(km) >= MIN_N: one |= {'meanKm': round(float((km * wn).sum() / wn.sum()), 3), 'median': round(_wq(km, wn, [0.5])[0], 3)}
            if leg: e[leg] = one
            else: e |= one
        if e['n'] >= MIN_N:
            rs = con.execute(f"select hr, sum(wn) from t where daytype = '{dt}' and {M} = 'walk' and leg is not null and hr between 0 and 23 group by 1").fetchall()
            a = np.zeros(24)
            for hr, s in rs: a[hr] = s
            e['shares'] = [round(float(v), 4) for v in a / a.sum()]
        # the purposes VISTA gives them, counted as the rhythms count trips (unweighted, starting in a known hour)
        rs = con.execute(f"""select {P} p, count(*), sum(wn) from t where daytype = '{dt}' and {M} = 'walk' and leg is not null and hr between 0 and 23
            group by 1 order by 2 desc""").fetchall()
        e['byPurpose'] = {p: {'n': n, 'weighted': round(float(s), 1)} for p, n, s in rs}
        e['workers'] = round(workers); e['persons'] = round(persons)
        out[dt.lower()] = e
    out['where'] = FROM_WORK
    return out


def shopping(d):
    """Trips to buy something, by every mode, a person a day, in the three latest waves (VISTA's weighted trips whose
    destination purpose is Buy Something over its weighted people, as the rates by council are made): how many visits the
    shops and places to eat take a day, for the walks about a centre (the model's walk.centre, which counts a shop or a
    place to eat as the visits a day the survey's shopping trips give it)."""
    import duckdb
    con = duckdb.connect()
    tr = ' union all '.join(f"""select persid, dayType daytype, destpurp1, try_cast(replace(trippoststratweight, ',', '') as double) w
        from read_csv_auto('{d}/trips_vista_{w}.csv', all_varchar=true)""" for w in WAVES_NEW)
    pp = ' union all '.join(f"""select persid, dayType daytype, try_cast(replace(perspoststratweight, ',', '') as double) w
        from read_csv_auto('{d}/person_vista_{w}.csv', all_varchar=true)""" for w in WAVES_NEW)
    con.execute(f"create table pp as select * from ({pp}) where w is not null and not isnan(w)")
    con.execute(f"create table t as select * from ({tr}) where w > 0")
    out = {}
    for dt in ('Weekday', 'Weekend'):
        persons, = con.execute(f"select sum(w) from pp where daytype = '{dt}'").fetchone()
        s, n = con.execute(f"""select sum(t.w), count(*) from t join pp using (persid) where t.daytype = '{dt}' and t.destpurp1 = '{SHOPPING}'""").fetchone()
        out[dt.lower()] = {'perPerson': round(s / persons, 4), 'n': n, 'persons': round(persons)} if n >= MIN_N else {'perPerson': None, 'n': n}
    out['where'] = f"destpurp1 = '{SHOPPING}', every mode"
    return out
