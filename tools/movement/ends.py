"""The trip ends: where people live, work, learn, shop, eat, play and visit, on the 100 m grid, for one city.

    CITY=sydney    .geo/venv/bin/python tools/movement/ends.py
    CITY=melbourne .geo/venv/bin/python tools/movement/ends.py
    CITY=melbourne .geo/venv/bin/python tools/movement/ends.py --parameters   # and write the two fitted decays

Fetches what it lacks into .geo/dl/ends/ (endslib/sources.py names every file), reads the bake's OpenStreetMap extract and
Overture buildings from .geo/<id>/ (made by `CITY=<id> npm run bake`), and writes its arrays into .geo/<id>/movement/
(not committed). It commits, in shared/movement/<id>/: ends.manifest.json (each array's source, year, licence, what it is
and its total beside the published one), totals.json (the surveys' totals the model is held to) and school-days.json.
docs/active-travel/handoff-ends.md says how each part was made and what it can and cannot say.
"""
import csv, datetime, json, os, re, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from endslib import sources, journeys, osm, places, riderlog, schools, survey  # noqa: E402
from endslib.census import Census, survey_pixels, log  # noqa: E402
from endslib.grid import ROOT, Grid  # noqa: E402
from endslib.xlsx import sheets, rows  # noqa: E402

ASOF = datetime.date.today().isoformat()
OBSERVED, ESTIMATED, SIMULATED = 'observed', 'estimated', 'simulated'


class Out:
    """The arrays and the manifest that describes them."""
    def __init__(self, city, g):
        self.city, self.g = city, g
        self.dir = os.path.join(ROOT, '.geo', city, 'movement')
        os.makedirs(self.dir, exist_ok=True)
        self.arrays, self.used = {}, set()

    def put(self, name, a, unit, what, standing, srcs, year, check=None, grid='100 m', extra=None):
        a = np.asarray(a, np.float32)
        np.save(os.path.join(self.dir, name + '.npy'), a)
        self.used.update(s for s in srcs if s in sources.SOURCES)
        e = {'file': name + '.npy', 'grid': grid, 'shape': list(a.shape), 'unit': unit, 'what': what, 'standing': standing,
             'sources': srcs, 'year': year, 'licence': '; '.join(dict.fromkeys(sources.licence(s) for s in srcs)),
             'total': round(float(np.nansum(a)), 1)}
        if check: e['check'] = check
        if extra: e.update(extra)
        self.arrays[name] = e

    def put_file(self, name, file, unit, what, standing, srcs, year, total=None, check=None, extra=None):
        self.used.update(s for s in srcs if s in sources.SOURCES)
        e = {'file': file, 'grid': 'points' if file.endswith('.json') else 'pairs', 'unit': unit, 'what': what, 'standing': standing, 'sources': srcs,
             'year': year, 'licence': '; '.join(dict.fromkeys(sources.licence(s) for s in srcs))}
        if total is not None: e['total'] = round(float(total), 1)
        if check: e['check'] = check
        if extra: e.update(extra)
        self.arrays[name] = e


def check(published, what, grid_total, note=None, share=False):
    """An array's total beside a published one: their difference, or, where the published total is the State's and the box
    holds only part of it (share), the part it holds."""
    d = {'published': round(float(published), 1), 'what': what}
    if published and share: d['shareInBox'] = f'{grid_total / published * 100:.1f}%'
    elif published: d['difference'] = f'{(grid_total / published - 1) * 100:+.2f}%'
    if note: d['note'] = note
    return d


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def write_lines(path, obj):
    """JSON with each top-level key on its own line, and each item of a top-level list on its own: small enough to commit,
    and a diff shows which area changed."""
    parts = []
    for k, v in obj.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            parts.append(f' {json.dumps(k)}: [\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in v) + '\n ]')
        else:
            parts.append(f' {json.dumps(k)}: ' + json.dumps(v, ensure_ascii=False, separators=(',', ':')))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(parts) + '\n}\n')


def need(path, how):
    if not os.path.exists(path): raise SystemExit(f'{path} is missing: {how}')
    return path


def parameters():
    return json.load(open(os.path.join(ROOT, 'shared', 'movement', 'parameters.json'), encoding='utf-8'))


# ------------------------------------------------------------------ homes, jobs and the journey to work
def census_part(city, dl, out, g):
    c = Census(city, dl, None)
    res, ri = c.residents()
    g01 = c.state_g01_total()
    out.put('residents', res, 'persons', 'People counted at home in each mesh block on Census night, 10 August 2021, each block\'s count shared '
            'evenly over the 20 m squares whose centres it holds (a block too small for one, at its own point); a block that runs out of the box '
            'keeps the share its area inside holds', OBSERVED, ['mb_counts', 'mb_shp'], 2021,
            check(ri['censusBox'], 'the Census\'s count for the box: every mesh block\'s count, those on its edge by the share of their area inside', ri['grid'],
                  f"blocks whose representative point lies in the box: {ri['censusRepPoints']:.0f}; the State's blocks sum to {ri['stateMeshBlocks']:.0f} "
                  f"against {g01:.0f} persons in the State's General Community Profile (G01), which the ABS perturbs slightly"))
    emp, et = c.employed_2021()
    out.put('workers_home_2021', c.place_mb(emp), 'persons', 'Employed people by where they live, 2021 (G62 by SA1, shared among its mesh blocks by '
            'their residents); the weight the 2016 counts by home are spread by', OBSERVED, ['gcp2021_' + c.st.lower(), 'mb_counts', 'mb_shp'], 2021,
            check(et['employed'], 'employed people in the State, 2021 (G62)', float(c.place_mb(emp).sum()), share=True))
    building = need(os.path.join(ROOT, '.geo', city, 'overture', 'building.parquet'), f'run CITY={city} npm run bake (it fetches Overture\'s buildings)')
    fp, finfo = c.floor_pixels(building)
    survey_px, sinfo, sname = council_survey(city, dl, c, fp)
    jobs, ji, tot, codes = c.jobs_2021(fp, (survey_px, sname))
    out.put('jobs', jobs, 'jobs (employed people by place of work)', 'Employed people by their usual place of work, 2021 Census (WPP, W22, by place-of-work '
            'SA2), each SA2\'s count spread over the floor area of buildings (Overture: footprint by storeys, a storey of 3.5 m where only height is '
            'given) in its non-residential mesh blocks, or over all its floor where it has none; in SA2s where ' + sname + ' holds at least 80% of the '
            'floor, over that survey\'s jobs by block instead. An SA2 on the box\'s edge keeps the share of its non-residential land inside.', ESTIMATED,
            [f'wpp2021_{c.st.lower()}', 'mb_shp', 'mb_counts', 'overture_buildings'] + (['fes'] if city == 'sydney' else ['clue_jobs', 'clue_blocks']), 2021,
            check(ji['publishedInBox'], 'WPP 2021 employed people for the SA2s in the box, those on its edge by their share', ji['grid'],
                  f"SA2s wholly in the box: {ji['publishedWhollyInBox']:.0f}; the State: {ji['statePublished']:.0f}, of whom {ji['noPlace']:.0f} have no "
                  f"place of work (no fixed address, not stated, migratory)"),
            extra={'sharpenedSA2': ji['sharpenedSA2'], 'councilSurvey': {**sinfo, 'name': sname,
                   'wppForTheSameSA2s': float(sum(tot[codes.index(s)] for s in ji['sharpenedSA2']))}, 'floor': finfo})
    home, hi, hzones = c.journey_2016('home', c.pix_value(emp), emp)
    land = c.mb_area * c.mb_nonres
    work, wi, wzones = c.journey_2016('work', c.jobs_pix, np.where(land > 0, land, c.mb_area * 0.01))
    j21 = c.journey_2021_totals()
    joined = ('2016 counts (one method only: walked the whole way, or rode a bicycle the whole way) for each 2016 SA2, spread over that SA2\'s 2016 '
              'shape by where the 2021 Census puts ')
    for mode, label, col in (('walk', 'Walked to work', 'One_method_Walked_only_P'), ('ride', 'Rode a bicycle to work', 'One_method_Bicycle_P')):
        out.put(f'{mode}_home', home[mode], 'persons', f'{label} on Census day 2016, by where they live: ' + joined + 'employed residents (G62)',
                ESTIMATED, [f'gcp2016_{c.st.lower()}', 'sa2_2016_shp', f'gcp2021_{c.st.lower()}', 'mb_counts', 'mb_shp'], 2016,
                check(hi[mode]['publishedInBox'], f'G59 2016 {col} for the 2016 SA2s in the box, those on its edge by their share', hi[mode]['grid'],
                      f"the State: {hi[mode]['statePublished']:.0f}; in 2021, in lockdown, the State's count was {et['walkedOnly' if mode == 'walk' else 'bicycleOnly']:.0f}"))
        out.put(f'{mode}_work', work[mode], 'persons', f'{label} on Census day 2016, by where they work: ' + joined + 'the jobs above',
                ESTIMATED, [f'wpp2016_{c.st.lower()}', 'sa2_2016_shp', f'wpp2021_{c.st.lower()}', 'mb_shp'], 2016,
                check(wi[mode]['publishedInBox'], f'WPP 2016 (W22D) for the 2016 SA2s in the box, those on its edge by their share', wi[mode]['grid'],
                      f"the State: {wi[mode]['statePublished']:.0f}, {wi[mode]['noPlace']:.0f} with no place of work; in 2021 (W22D): "
                      f"{j21['walkedOnly' if mode == 'walk' else 'bicycleOnly']:.0f}"))
    # the journey to work: journeys from home zone to work zone (journeys.zone_table: the gravity model, or the Census's own
    # table from TableBuilder where one is saved), then laid over cells the same way whichever it was
    P = parameters()['reach']
    codes16, names16 = c.sa2_2016()[0], c.sa2_2016_names
    tb = journeys.tablebuilder_files(dl, city)
    for mode, cell, beta, limit in (('walk', 500, P['walkDecay']['work'], 5000), ('ride', 1000, P['rideDecay']['work'], 30000)):
        k = cell // g.cell
        U = journeys.Units(hzones[mode], wzones[mode], g.w, k, cell)
        (hz, wz, people), zi, model_flows = journeys.zone_table(mode, U, beta['value'], limit, tb, codes16, names16, (hzones['inbox'], wzones['inbox']))
        flows, si = journeys.spread((hz, wz, people), U, beta['value'], limit)
        o, d, f = journeys.to_cells(U, flows)
        observed = zi['source'] == 'tablebuilder'
        if model_flows is not None:
            mo, md, mf = journeys.to_cells(U, model_flows)
            a = dict(zip(zip(o.tolist(), d.tolist()), f.tolist())); b = dict(zip(zip(mo.tolist(), md.tolist()), mf.tolist()))
            si['differsFromModel'] = sum(abs(a.get(x, 0) - b.get(x, 0)) for x in set(a) | set(b)) / 2 / max(sum(b.values()), 1e-9)
        zname = f'journeys_{mode}_sa2'
        with open(os.path.join(out.dir, zname + '.csv'), 'w', newline='', encoding='utf-8') as fh:
            wr = csv.writer(fh); wr.writerow(['home_sa2_2016', 'work_sa2_2016', 'people'])
            for h_, w_, v_ in sorted(zip(hz.tolist(), wz.tolist(), people.tolist())):
                if v_ > 0: wr.writerow([codes16[h_], codes16[w_], round(v_, 3)])
        label = 'Walkers' if mode == 'walk' else 'Riders'
        src_units = list(dict.fromkeys(out.arrays[f'{mode}_home']['sources'] + [f'wpp2016_{c.st.lower()}']))  # the counts each zone is spread by
        src_zone = [f'tablebuilder_{city}'] if observed else src_units
        if observed:
            zwhat = (f'{label} to work on Census day 2016 from each home SA2 (2016) to each work SA2, from the Census\'s own table (TableBuilder: place of '
                     f'usual residence by place of work by method of travel, {"Walked only" if mode == "walk" else "Bicycle"}), as the ABS perturbs it; each '
                     'pair by the home zone\'s share in the box times the work zone\'s.')
        else:
            zwhat = (f'{label} to work from each home SA2 (2016) to each work SA2: the gravity model\'s flows (exp(-{beta["value"]} d), d the straight '
                     f'line between cell centres in km, {beta["src"]}, pairs within {limit // 1000} km, both sides balanced) summed by pair of zones. It '
                     'stands in for the Census\'s own table, which needs a TableBuilder account: a table saved in .geo/dl/ends/tablebuilder/ takes its '
                     'place (journeys.py).')
        out.put_file(zname, zname + '.csv', 'persons a day (one journey to work each)', zwhat, OBSERVED if observed else SIMULATED, src_zone, 2016,
                     total=float(people.sum()), extra={'source': zi['source'], 'zonePairs': int((people > 0).sum()),
                                                       **({'tablebuilder': zi} if observed else {'model': zi['model']})})
        name = f'od_{mode}_{cell}m'
        np.savez_compressed(os.path.join(out.dir, name + '.npz'), o=o.astype(np.int32), d=d.astype(np.int32), flow=f.astype(np.float32))
        out.put_file(name, name + '.npz', 'persons a day (one journey to work each; the way home is not in it)',
                     f'{label} to work from each {cell} m home cell to each {cell} m work cell: the journeys of {zname} laid over the parts of cells inside '
                     f'each zone, in proportion to the walkers by home in the one, by workplace in the other and exp(-{beta["value"]} d), balanced so '
                     'that each pair of zones carries what the zone table says and each part of a cell sends and receives as near its own count as the '
                     'table allows. ' + ('The pairs of zones are the Census\'s; their spread over cells is estimated. ' if observed else
                     'The pairs of zones are the gravity model\'s, so the flows are the model\'s, not the Census\'s: it stands in for the Census\'s '
                     'origin-destination table, which needs a TableBuilder account. ') + 'o and d are flat indices on a grid of '
                     f'{g.w // k} by {g.h // k} cells (row * {g.w // k} + column, row 0 the southernmost) with the 100 m grid\'s origin.',
                     ESTIMATED if observed else SIMULATED, list(dict.fromkeys(src_zone + src_units + ['sa2_2016_shp'])), 2016, total=float(f.sum()),
                     extra={'source': zi['source'], 'spread': si, **({} if observed else {'model': zi['model']})})
    return c, et, j21


def council_survey(city, dl, c, fp):
    import shapely
    if city == 'sydney':
        d = json.load(open(sources.path(dl, 'fes'), encoding='utf-8'))
        geoms = [shapely.geometry.shape(f['geometry']) for f in d['features']]
        jobs = [f['properties'].get('Total_Jobs') or 0 for f in d['features']]
        px, info = survey_pixels(c, geoms, jobs, fp)
        return px, {**info, 'year': 2022}, 'FES 2022 (City of Sydney\'s Floor Space and Employment Survey)'
    import csv
    d = json.load(open(sources.path(dl, 'clue_blocks'), encoding='utf-8'))
    rs = list(csv.DictReader(open(sources.path(dl, 'clue_jobs'), encoding='utf-8-sig')))
    y = max(int(r['census_year']) for r in rs)
    j = {r['block_id']: float(r['total_jobs_in_block'] or 0) for r in rs if int(r['census_year']) == y}
    geoms = [shapely.geometry.shape(f['geometry']) for f in d['features']]
    jobs = [j.get(str(f['properties']['block_id']), 0) for f in d['features']]
    px, info = survey_pixels(c, geoms, jobs, fp)
    return px, {**info, 'year': y, 'blocksWithoutGeometry': sorted(set(j) - {str(f['properties']['block_id']) for f in d['features']})}, \
        f'CLUE {y} (City of Melbourne\'s Census of Land Use and Employment)'


# ------------------------------------------------------------------ schools
def schools_part(city, dl, out, g, L):
    enr = schools.read_csv(sources.path(dl, 'vic_school_enrolments'))
    med = schools.median_enrolment_vic_nongov(enr)
    shares = schools.secondary_shares_vic(enr)
    if city == 'melbourne':
        pts, info = schools.vic_schools(sources.path(dl, 'vic_school_locations'), sources.path(dl, 'vic_school_enrolments'), g)
        srcs, chk = ['vic_school_locations', 'vic_school_enrolments'], None
        what = 'Every school in the box, all sectors, with its enrolment at the February 2026 census, at its published place'
    else:
        gov, oth, info = schools.nsw_schools(sources.path(dl, 'nsw_schools'), L['school'], med, g, shares)
        pts = gov + oth
        srcs = ['nsw_schools', 'vic_school_enrolments']
        what = ('NSW government schools in the box with their latest enrolment (full-time equivalent, as the master dataset gives it), at their published '
                'places; and every other school OpenStreetMap maps in the box (Catholic and independent: their true enrolments are under ACARA\'s terms, '
                'which forbid reuse, and are not read), each with an enrolment estimated from its kind and marked so. OpenStreetMap entries that are not '
                'day schools for children (by name), that sit on a government school, or that repeat one within 80 m are left out.')
        info['estimatedFrom'] = {k: {'median': v[0], 'schools': v[1]} for k, v in med.items()}
    write_json(os.path.join(out.dir, 'schools.json'), {'about': what, 'frame': 'x, n: metres east and north of the city centre, as grid.json', 'schools': pts})
    x = np.array([p['x'] for p in pts]); n = np.array([p['n'] for p in pts]); e = np.array([p['enrolment'] or 0 for p in pts])
    est = np.array([p['standing'] == 'estimated' for p in pts])
    if city == 'melbourne':
        chk = check(info['stateEnrolment'], 'enrolment of every school in Victoria, February 2026', float(e.sum()), share=True)
    else:
        allgov = sum(float(r['latest_year_enrolment_FTE'] or 0) for r in schools.read_csv(sources.path(dl, 'nsw_schools')) if re.match(r'^[0-9.]+$', r['latest_year_enrolment_FTE'] or ''))
        chk = check(allgov, 'enrolment (FTE) of every NSW government school in the master dataset', float(e[~est].sum()), 'the box\'s government schools against the State\'s', share=True)
    out.put_file('schools', 'schools.json', 'students', what, OBSERVED if city == 'melbourne' else 'observed (government) and estimated (the rest)',
                 srcs + (['osm'] if city == 'sydney' else []), 2026, total=e.sum(), check=chk,
                 extra={'schools': len(pts), 'estimated': int(est.sum()), 'estimatedStudents': round(float(e[est].sum())), 'info': info})
    out.put('school_enrolment', g.points(x, n, e), 'students', 'The schools above summed by cell (estimated enrolments included; school_enrolment_published '
            'holds only the published)', 'observed and estimated' if est.any() else OBSERVED, out.arrays['schools']['sources'], 2026)
    split_est = np.array([p['split'].startswith('estimated') for p in pts])
    for level in ('primary', 'secondary'):
        v = np.array([p[level] or 0 for p in pts], float)
        out.put(f'school_{level}', g.points(x, n, v), 'students', f'Students in {level} years at the schools above, summed by cell: '
                + ('as each school publishes them' if city == 'melbourne' else
                   'a primary or secondary school\'s all to its level; a school of both (central and community schools, schools for specific purposes, '
                   'and the combined non-government schools) split by the share of secondary students at Victoria\'s schools of the same kind and sector'),
                OBSERVED if city == 'melbourne' else 'observed and estimated', out.arrays['schools']['sources'], 2026,
                extra={'splitEstimated': round(float(v[split_est].sum()))} if split_est.any() else None)
    if est.any():
        out.put('school_enrolment_published', g.points(x[~est], n[~est], e[~est]), 'students', 'The government schools\' published enrolments alone (FTE), without the estimated non-government schools', OBSERVED, srcs[:1], 2026)
    # the days schools are open
    if city == 'sydney':
        texts = [open(sources.path(dl, k), encoding='utf-8', errors='replace').read() for k in ('nsw_terms_2026', 'nsw_terms_2027')]
        terms = schools.nsw_school_days(texts, 'E')
        days = {'about': 'Student days of NSW government schools, Eastern division (which holds Sydney), from the NSW Department of Education\'s '
                         'published calendars: the weekdays of each term\'s weeks, less the School Development Days for the Eastern division and the '
                         'public holidays the calendar lists. Non-government schools set their own terms, often a little different; a school\'s own '
                         'pupil-free days are not known.', 'sources': ['nsw_terms_2026', 'nsw_terms_2027']}
    else:
        terms = schools.vic_school_days(schools.read_csv(sources.path(dl, 'vic_dates')))
        terms = [t for t in terms if t['year'] >= 2026]
        hol_years = sorted({int(r['important_date'][-4:]) for r in schools.read_csv(sources.path(dl, 'vic_dates')) if r.get('dateType') == 'PUBLIC_HOLIDAY'})
        days = {'about': 'Student days of Victorian government schools, from the State\'s important dates: weekdays from each term\'s first student day '
                         '(Term 1 from the day the entry says students start) to its last, less the public holidays the same file lists, which it lists '
                         f'up to {hol_years[-1]}: later years have no holidays taken out. Non-government schools set their own terms.',
                'sources': ['vic_dates']}
    days['bells'] = bells_part(city, dl)
    out.used.update(sources.VISTA_KEYS)
    days.update({'urls': [sources.url(s) for s in days['sources']], 'licence': '; '.join(dict.fromkeys(sources.licence(s) for s in days['sources'])),
                 'shape': 'terms[]: year, term, first and last student day, days (student days in the term), closed (the weekdays between the first and last student day that are not student days: public holidays, and in NSW any day the calendar\'s weeks leave out)', 'terms': terms})
    write_json(os.path.join(ROOT, 'shared', 'movement', city, 'school-days.json'), days)
    out.used.update(days['sources'])


# ------------------------------------------------------------------ places
VISIT_PLACES_NSW = {  # the visitation table's institutions with one site, and the name OpenStreetMap gives that site
    'Australia Museum': 'Australian Museum', 'Art Gallery of NSW': 'Art Gallery of New South Wales',
    'State Library of NSW': 'State Library of New South Wales', 'Sydney Opera House': 'Sydney Opera House'}


VIC_HOURS = ('https://www2.education.vic.gov.au/pal/school-hours/print-all', 'Victorian Department of Education, School Hours (including variation to hours) policy')


def bells_part(city, dl):
    """When the bells ring: what each State publishes, and when VISTA's students reach school and leave it."""
    b = survey.bells(os.path.join(dl, 'vista'))
    if city == 'melbourne':
        published = {'window': ['08:30', '15:30'], 'standing': 'published', 'source': VIC_HOURS[1], 'url': VIC_HOURS[0],
                     'what': 'the school day is generally between 8:30 am and 3:30 pm; each school sets its own times (buses, nearby schools, its speed '
                             'zone), with at least 25 hours of instruction a week'}
        basis = 'estimated'
    else:
        published = {'window': None, 'standing': None, 'why': 'The NSW Department of Education publishes no school hours for the State: each school '
                                                              'sets its own bell times and posts them on its own site'}
        basis = 'representative'
    return {'about': 'When students reach school and leave it on a school day. published is what the State says; survey is when the students in '
                     'VISTA (Victoria\'s travel survey, the waves listed pooled, weighted) arrived at school and set off from it on weekdays, '
                     'by quarter hour inside the window, for those at primary and at secondary school. '
                     + ('Melbourne\'s own survey: estimated.' if city == 'melbourne' else
                        'Sydney has no open survey of its own trips by the hour, so these are Victoria\'s, borrowed as a guess: representative.'),
            'published': published, 'survey': {'basis': basis, 'source': 'vista', **b},
            'shape': 'survey.primary|secondary.arrive|leave: window, n (trips inside it), outsideWindow, median, peak (the busiest quarter hour), '
                     'quarterHours (shares of the trips in each quarter hour of the window, summing to one)'}


def places_part(city, dl, out, g, L, places_parquet):
    ov, oi = places.overture(g, places_parquet)
    osm_src = ['osm']
    for key, label in (('shops', 'shops'), ('food', 'places to eat and drink')):
        out.put(key, ov[key], 'places', f'Overture\'s {label} (top category {"shopping" if key == "shops" else "food_and_drink"}), confidence at least '
                f'{oi["minConfidence"]}, not marked closed, counted by cell: a count of businesses, not of floor or customers', OBSERVED, ['overture'],
                2026, extra={'overture': {'release': sources.OVERTURE_RELEASE, 'licences': oi['licences'][key]}})
    out.put('shops_osm', places.count_points(g, L['shop']), 'places', 'OpenStreetMap\'s shops (any shop=*, not vacant), counted by cell: a second count to set '
            'beside Overture\'s', OBSERVED, osm_src, 2026)
    out.put('food_osm', places.count_points(g, L['food']), 'places', 'OpenStreetMap\'s restaurants, cafes, fast food, bars, pubs, food courts, ice cream and beer '
            'gardens, counted by cell', OBSERVED, osm_src, 2026)
    if city == 'melbourne':
        import csv
        seats, patrons, ci = places.clue_seats(g, list(csv.DictReader(open(sources.path(dl, 'clue_cafes'), encoding='utf-8-sig'))),
                                               list(csv.DictReader(open(sources.path(dl, 'clue_bars'), encoding='utf-8-sig'))))
        out.put('food_seats', seats, 'seats', f'Seats in cafes and restaurants (indoor and outdoor), City of Melbourne, CLUE {ci["cafesYear"]}: the council\'s '
                'area only', OBSERVED, ['clue_cafes'], ci['cafesYear'], check(ci['seats'], f'every seat in the CLUE {ci["cafesYear"]} file', float(seats.sum())))
        out.put('bar_patrons', patrons, 'patrons', f'Patron capacity of bars and pubs, City of Melbourne, CLUE {ci["barsYear"]}: the council\'s area only',
                OBSERVED, ['clue_bars'], ci['barsYear'], check(ci['patrons'], f'all patron capacity in the CLUE {ci["barsYear"]} file', float(patrons.sum())))
    out.put('parks_m2', places.area_fine(g, [p[0] for p in L['park']]), 'square metres', 'Area of parks, gardens, dog parks, playgrounds, commons, recreation '
            'grounds and village greens in OpenStreetMap (their union, from 20 m squares); national parks and nature reserves are not in it (see tracks)',
            OBSERVED, osm_src, 2026)
    out.put('beaches_m2', places.area_fine(g, [b[0] for b in L['beach']]), 'square metres', 'Area of beaches (natural=beach) in OpenStreetMap', OBSERVED, osm_src, 2026)
    out.put('shore_m', places.length_cells(g, L['coast']), 'metres', 'Length of coastline (natural=coastline, which runs round the harbour and the bays) in '
            'each cell: how much shore there is to walk beside, not whether a path runs along it', OBSERVED, osm_src, 2026)
    out.put('tracks_m', places.length_cells(g, [t[0] for t in L['track']]), 'metres', 'Length of unsealed paths and tracks in OpenStreetMap (highway path, '
            'footway, bridleway or track with an unsealed surface or a hiking grade, and every highway=track)', OBSERVED, osm_src, 2026)
    if city == 'sydney':
        npws, names = places.npws_tracks(g, sources.path(dl, 'npws_tracks'))
        for k, a in npws.items():
            out.put(f'tracks_npws_class{k}_m' if k else 'tracks_npws_other_m', a, 'metres', f'Length of NPWS walking tracks of {"Class " + str(k) if k else "no class"} '
                    f'({", ".join(names[k])}): Class 1 is a wheelchair path, Class 6 an untracked route', OBSERVED, ['npws_tracks'], 2026)
    vis = L['visit']
    out.put('visitor_places', places.count_points(g, vis), 'places (a rank, not visits)', 'OpenStreetMap\'s attractions, museums, galleries, zoos, aquariums, '
            'theme parks and viewpoints, counted by cell. No source measures how many people each draws: this is a count of such places, a rank, and says '
            'nothing about how many go', OBSERVED, osm_src, 2026)
    out.put('visitor_places_notable', places.count_points(g, [v for v in vis if v[4]]), 'places (a rank, not visits)', 'The same, only those OpenStreetMap '
            'links to Wikipedia or Wikidata: a cruder rank of how widely known a place is', OBSERVED, osm_src, 2026)
    if city == 'sydney':
        sh = sheets(sources.path(dl, 'nsw_visits'))
        rs = list(rows(sh[list(sh)[0]]))
        hdr = next(r for r in rs if r and r[0] == 'Date')
        col = hdr.index('2024-25')
        named = {}
        for x, n, name, kind in L['named']:
            named.setdefault(name, (x, n))
        pts, unplaced, total = [], [], 0
        for r in rs:
            if not r or len(r) <= col or r[1] is None or not isinstance(r[col], float): continue
            inst = str(r[1]).strip()
            if inst in ('Sum', 'Average'): continue
            total += r[col]
            site = VISIT_PLACES_NSW.get(inst)
            if site and site in named:
                pts.append({'name': inst, 'site': site, 'x': named[site][0], 'n': named[site][1], 'visits': r[col], 'year': '2024-25'})
            else:
                unplaced.append({'name': inst, 'visits': r[col], 'why': 'several sites, and the table does not split the visits among them' if not site else 'not found in OpenStreetMap'})
        a = g.points(np.array([p['x'] for p in pts]), np.array([p['n'] for p in pts]), np.array([p['visits'] for p in pts]))
        write_json(os.path.join(out.dir, 'visits.json'), {'about': 'Published onsite visits to the State\'s cultural institutions, 2024-25, at the one site each has', 'places': pts, 'unplaced': unplaced})
        out.put('visits', a, 'visits a year', 'Onsite visits a year (2024-25) to the State\'s cultural institutions that have one site, at that site (OpenStreetMap\'s '
                'place for it): the Australian Museum, the Art Gallery, the State Library and the Opera House (ticketed performances, tours and Badu Gili, not '
                'the people on its forecourt). Museums of History and the Powerhouse have several sites each and are left out (visits.json lists them)',
                OBSERVED, ['nsw_visits', 'osm'], 2025, check(total, 'every institution in the table, 2024-25', float(a.sum()), 'the four placed against all six', share=True))


def riderlog_part(city, dl, out, g):
    keys = ['riderlog_sydney'] if city == 'sydney' else [f'riderlog_melbourne_{y}' for y in (2010, 2011, 2012, 2013)]
    arrs, info = riderlog.summarise(g, [sources.path(dl, k) for k in keys])
    for name, a in arrs.items():
        what = {'total': 'Distinct RiderLog rides with a point in each 500 m cell, 2010 to 2013',
                'purpose_transport': 'The same, rides their riders called Transport', 'purpose_recreation': 'The same, rides their riders called Recreation'}.get(
            name, f'The same, rides that started between {info["bands"].get(name[6:], ["", ""])[0]}:00 and {info["bands"].get(name[6:], ["", ""])[1]}:00')
        out.put(f'riderlog_{name}', a, 'rides', what + '. Empty (NaN) where fewer than five rides, and a part also where it alone would give away a '
                'small one by subtraction. A prior for which streets riders choose, from volunteers with a phone app a decade ago: not a count of riders today.',
                OBSERVED, keys, '2010-2013', grid='500 m', extra={'riderlog': info} if name == 'total' else None)
    rides = sum(f['rides'] for f in info['files'])
    out.arrays['riderlog_total']['check'] = {'published': rides, 'what': 'distinct rides in the files' + (' (the registry record and the plan give 14,313)' if city == 'sydney' else ''),
                                             'note': f"{sum(f['ridesInBox'] for f in info['files'])} of them touch the box"}


# ------------------------------------------------------------------ the surveys' totals
def totals_part(city, dl, out, c):
    codes, names, mb_lga = c.lga_of_mb()
    def by(key_of_mb):
        tot, inb = {}, {}
        for k, p, i in zip(key_of_mb, c.persons, c.mb_rep_in):
            if k is None: continue
            tot[k] = tot.get(k, 0) + p; inb[k] = inb.get(k, 0) + p * i
        return {k: (tot[k], inb[k] / tot[k] if tot[k] else 0) for k in tot}
    lga = by([codes[i] if i >= 0 else None for i in mb_lga])
    sa3 = by(list(c.mb['SA3_CODE21'])); gcc = by(list(c.mb['GCC_CODE21']))
    lga_name = dict(zip(codes, names))
    T = {'about': None, 'city': city, 'asof': ASOF, 'shape': None, 'areas': [], 'notes': []}
    if city == 'sydney':
        h = survey.hts(dl)
        for (kind, code), reg in sorted(h.items()):
            pop = {'gccsa': gcc, 'lga': lga, 'sa3': sa3}[kind].get(code)
            a = {'kind': kind, 'code': code, 'name': reg['name'], 'residents2021': round(pop[0]) if pop else None, 'inBox': round(pop[1], 4) if pop else None, 'years': {}}
            for y, v in sorted(reg['years'].items()):
                e = {'day': 'weekday', 'trips': {}, 'journeys': {}}
                if v.get('caution'): e['caution'] = True
                for m, t in v['trips'].items():
                    e['trips'][m] = {**{k: t[k] for k in ('perDay', 'km', 'min')}, 'perPerson': round(t['perDay'] / pop[0], 4) if pop else None,
                                     **({'stars': t['reliability']} if t['reliability'] else {})}
                for p, t in v['journeys'].items():
                    e['journeys'][p] = {**{k: t[k] for k in ('perDay', 'km', 'min')}, 'perPerson': round(t['perDay'] / pop[0], 4) if pop else None,
                                        **({'stars': t['reliability']} if t['reliability'] else {})}
                a['years'][y] = e
            T['areas'].append(a)
        T['about'] = ('Trips and journeys on an average weekday by the residents of each area, from the Household Travel Survey\'s published tables (Transport '
                      'for NSW): the model is held to these. perPerson is the survey\'s trips over the area\'s residents at the 2021 Census, since the survey no '
                      'longer reports population and tells its users to take the Census\'s.')
        T['shape'] = {'areas[]': 'kind (gccsa, lga, sa3), code (the ABS 2021 code), name, residents2021, inBox (the share of its residents living in the box), years',
                      'years[financial year]': 'day (weekday: the survey has no weekend), trips by mode, journeys by purpose, caution: true where the survey marks the area (^): its total trips have a relative standard error of 25% or more',
                      'trips[mode]': 'perDay (trips on an average weekday), perPerson, km and min (mean trip length and time), and the survey\'s stars where it gives them',
                      'stars': survey.RELIABILITY,
                      'journeys[purpose]': 'the same, for linked journeys by every mode',
                      'modes': {m: d for m, d in MODES.items() if m in ('walk', 'walkLeg', 'pt', 'carDriver', 'carPassenger', 'other')},
                      'purposes': list(survey.HTS_PURPOSE.values())}
        T['notes'] = ['Bicycle trips are inside "other": the published tables do not separate them.', 'No hour of the day, no weekend and no destination: '
                      'the survey\'s rhythms come only from its unit records, which are not open. Melbourne\'s totals.json carries VISTA\'s.',
                      'Mode is of unlinked trips (each leg by its own mode); purpose of linked journeys (all legs of one journey together).',
                      'Council areas 2021/22 to 2024/25 (2021/22 only some), SA3s from 2022/23, Greater Sydney from 2020/21; the survey paused from late March to early October 2020.']
        T['scooters'] = {'share': None, 'why': 'The Household Travel Survey\'s published tables put bicycles and e-scooters inside "other", and its unit '
                                              'records are not open: Sydney has no estimate of its own. The model borrows Melbourne\'s (shared/movement/'
                                              'melbourne/totals.json, scooters) as a guess and says so (scooterBasis representative).'}
        T['shape']['scooters'] = 'share null, with why: no survey separates them in Sydney'
        T['sources'] = {k: {'url': sources.url(k), 'licence': sources.licence(k), 'registry': sources.registry(k)} for k in ('hts_region', 'hts_lga', 'hts_sa3', 'mb_counts', 'lga_shp')}
        out.used.update(['hts_region', 'hts_lga', 'hts_sa3'])
    else:
        v = survey.vista(os.path.join(dl, 'vista'))
        con = v.pop('con')
        dec = survey.decays(con)
        by_name = {re.sub(r'\s*\(.*\)$', '', n).strip().lower(): code for code, n in zip(codes, names)}
        renamed = {'merri-bek': 'moreland'}  # renamed in 2022, after the 2021 boundaries
        unmatched = []
        for vname, e in sorted(v['lga'].items()):
            if vname is None: continue
            key = re.sub(r'\s*\(.*\)$', '', vname).strip().lower()
            code = by_name.get(renamed.get(key, key))
            if code is None: unmatched.append(vname)
            pop = lga.get(code)
            T['areas'].append({'kind': 'lga', 'code': code, 'name': lga_name.get(code, vname), 'vistaName': vname, 'residents2021': round(pop[0]) if pop else None,
                               'inBox': round(pop[1], 4) if pop else None, 'waves': list(survey.WAVES_NEW), **e})
        T['all'] = v['all']; T['rhythms'] = v['rhythms']; T['tripLengths'] = v['tripLengths']; T['walkLegs'] = v['walkLegs']; T['decays'] = dec
        T['fromWork'] = survey.from_work(os.path.join(dl, 'vista'))
        T['shopping'] = survey.shopping(os.path.join(dl, 'vista'))
        sc = v['scooters']
        code_of = {a['vistaName']: a['code'] for a in T['areas']}
        sc['byCouncil'] = {vname: {'code': code_of.get(vname), 'name': lga_name.get(code_of.get(vname), vname), **e} for vname, e in sc['byCouncil'].items()}
        T['scooters'] = {'about': 'The share of riding made on e-scooters: trips whose main mode is an e-scooter among those whose main mode is a bicycle '
                                  'or an e-scooter (mobility scooters and motorcycles are not riding), from the waves that ask about e-scooters (2022-23 '
                                  'to 2024-25), weighted. By the council a trip starts in, its purpose, the hour it starts and the kind of day. The '
                                  'interval is the 95% Wilson interval of the weighted share over the effective number of trips behind it (Kish: the weights make the sample worth fewer trips than it holds). Estimated: the model may give it to a riding '
                                  'class as its scooter share, scooterBasis estimated; Sydney has none of its own and borrows this one as a guess.',
                         'thin': f'thin: true where fewer than {survey.SCOOTER_THIN} e-scooter trips stand behind a share: it says little more '
                                 'than that scooters are few', **sc}
        T['about'] = ('Trips per person per day by the residents of each council area, weekday and weekend, from VISTA\'s trip files (Department of Transport and '
                      'Planning, Victoria), weighted by its own post-stratified weights and pooled over its three latest waves (2022-23 to 2024-25) as ratios of '
                      'weighted sums: the model is held to these. With them: when trips start by purpose, how long they are, how much walking is a leg of a '
                      'trip by another mode, and the two decays fitted for parameters.json. No figure rests on fewer than '
                      f'{survey.MIN_N} trips: below that a value is null or left out.')
        T['shape'] = {'areas[]': 'kind (lga), code (ABS 2021), name, vistaName, residents2021, inBox, waves, weekday and weekend: persons (in the sample) and trips by mode: perPerson, n (trips in the sample)',
                      'all': 'the same for everyone the survey covers (Greater Melbourne and Geelong)',
                      'rhythms[walk|bicycle|all]["weekday.purpose"]': '24 shares of trips by the hour they start (summing to one), n trips; walk and all from the three latest waves, bicycle from every wave since 2012',
                      'tripLengths[mode].byPurpose[purpose]': 'n, meanKm, p25, median, p75, p90 of cumdist (km along the trip); waves pooled as listed',
                      'walkLegs[weekday|weekend]': 'walkTrips and walkKm (trips made on foot), legs and legKm (walking legs of trips by another mode, a day), their shares of all walking, and by mode: legsPerTrip, legKmPerTrip',
                      'decays': 'the fits behind parameters.json reach.walkDecay.school and .visitors, and the same method on walks to work and to shops beside Iacono et al.\'s values',
                      'fromWork[weekday|weekend]': 'walks from the walker\'s own workplace to anywhere but home or other work, and back to it (where gives VISTA\'s fields): perWorker and perPerson (weighted, a day), n, meanKm, median, out and back the same, shares (24, by the hour they start), byPurpose[purpose]: n (unweighted, as the rhythms count trips) and weighted (wave-normalised weights), workers and persons (weighted)',
                      'shopping[weekday|weekend]': 'trips to buy something by every mode (where gives VISTA\'s field): perPerson (weighted, a day), n (trips in the sample), persons (weighted)',
                      'scooters': 'all, byDay[weekday|weekend], byPurpose[purpose], byHours[night|morning|middle|afternoon|evening], byCouncil[VISTA name] (with code and name): share (weighted), ci95, ridingTrips, scooterTrips, effectiveTrips; share null with why below 30 riding trips; thin where fewer than ten scooter trips',
                      'modes': MODES, 'purposes': sorted(set(survey.VISTA_PURPOSE.values()) | {'other'})}
        T['notes'] = [f'VISTA names its councils as they are now: {", ".join(unmatched) or "all"} matched to the 2021 boundaries by name (Merri-bek as Moreland).',
                      f'{v["personsWithoutWeight"]} people in the three latest waves carry no weight in the file (NaN): they and their trips are left out of the rates.',
                      'Pooled waves are weighted so that each wave\'s weights average one; the 2012-2020 file writes its weights with a thousands separator, read as numbers.',
                      'VISTA covers Greater Melbourne and Geelong; the box holds most of the former and none of Geelong.']
        T['sources'] = {k: {'url': sources.url(k), 'licence': sources.licence(k), 'registry': sources.registry(k)} for k in sources.VISTA_KEYS + ['mb_counts', 'lga_shp']}
        out.used.update(sources.VISTA_KEYS)
    out.used.update(['lga_shp'])
    write_lines(os.path.join(ROOT, 'shared', 'movement', city, 'totals.json'), T)
    return T


MODES = {'walk': 'a trip made on foot the whole way (HTS: walk only; VISTA: main mode walking)', 'walkLeg': 'walking to or from another mode (HTS: walk linked)',
         'run': 'running or jogging (VISTA)', 'bicycle': 'a bicycle the whole way (VISTA)', 'scooter': 'an e-scooter (VISTA, from 2022)',
         'pt': 'train, tram or public bus (HTS: public transport, ferry and light rail included)', 'schoolBus': 'a school bus (VISTA)',
         'carDriver': 'driving a car or other vehicle', 'carPassenger': 'a passenger in a car, taxi or rideshare', 'other': 'anything else (HTS: bicycle included)'}


def write_parameters(dec):
    """reach.walkDecay.school and .visitors in shared/movement/parameters.json: the one place G writes there."""
    path = os.path.join(ROOT, 'shared', 'movement', 'parameters.json')
    text = open(path, encoding='utf-8').read()
    waves = 'VISTA 2012-13 to 2019-20 and 2022-23 to 2024-25 (Department of Transport and Planning, Victoria; CC BY 4.0)'
    method = ('beta is one over the mean trip length, the maximum-likelihood fit of exp(-beta d), each wave\'s weights scaled to average one; '
              'fitted by workstream G with tools/movement/ends.py --parameters')
    chk = dec['check_work'], dec['check_shops']
    note_tail = (f'The same method on VISTA gives {chk[0]["beta"]:.2f} per km for walks to work and {chk[1]["beta"]:.2f} for walks to shops, where Iacono et al. '
                 f'(the other values here) give 1.68 and 2.11: Melbourne\'s walks run longer than those, so this value sits with VISTA\'s own, not Iacono\'s.')
    for key, what in (('school', 'walking trips whose destination purpose was At school'),
                      ('visitors', f'walking trips for social or recreational purposes to a {", ".join(survey.VISIT_PLACES[:-1])} or {survey.VISIT_PLACES[-1]}: '
                                   'residents\' walks to the places visitors go, since no survey follows visitors themselves')):
        f = dec[key]
        obj = {'value': round(f['beta'], 2), 'unit': 'per km', 'src': f'{waves}: {f["n"]} {what}; {method}', 'standing': 'computed',
               'note': f'95% interval {f["ci95"][0]:.2f} to {f["ci95"][1]:.2f} from resampling the {f["people"]} people; mean {f["meanKm"]:.2f} km, median '
                       f'{f["medianKm"]:.2f} km (ln 2 over the median gives {f["betaFromMedian"]:.2f}). ' + note_tail}
        line = '   "%s": %s' % (key, json.dumps(obj, ensure_ascii=False))
        text, nsub = re.subn(r'^   "%s": \{.*\}(,?)$' % key, lambda m: line + m.group(1), text, count=1, flags=re.M)
        if nsub != 1: raise SystemExit(f'reach.walkDecay.{key} not found where expected in parameters.json')
    json.loads(text)
    open(path, 'w', encoding='utf-8').write(text)
    log('  wrote reach.walkDecay.school and .visitors into shared/movement/parameters.json')


def main():
    city = os.environ.get('CITY') or 'sydney'
    if city not in sources.STATE: raise SystemExit(f'ends.py knows sydney and melbourne, not {city}')
    if os.environ.get('BAKE_BOX'): raise SystemExit('ends.py builds the whole box: unset BAKE_BOX')
    t0 = time.time()
    dl = os.path.join(ROOT, '.geo', 'dl', 'ends')
    g = Grid(city)
    out = Out(city, g)
    log(f'{city}: fetching what is missing'); sources.fetch(dl, sources.keys_for(city))
    pq = sources.fetch_places(dl, city, g.f['bounds'])
    pbf = need(os.path.join(ROOT, '.geo', city, 'osm', 'city.osm.pbf'), f'run CITY={city} npm run bake (it fetches the OpenStreetMap extract)')
    write_json(os.path.join(out.dir, 'grid.json'), g.describe())
    log(f'{city}: homes, jobs and the journey to work'); c, et, j21 = census_part(city, dl, out, g)
    L = osm.extract(pbf, g, os.path.join(out.dir, 'cache', 'osm.pkl'))
    log(f'{city}: schools'); schools_part(city, dl, out, g, L)
    log(f'{city}: places'); places_part(city, dl, out, g, L, pq)
    log(f'{city}: RiderLog'); riderlog_part(city, dl, out, g)
    log(f'{city}: the surveys\' totals'); T = totals_part(city, dl, out, c)
    if '--parameters' in sys.argv:
        if city != 'melbourne': raise SystemExit('the decays come from VISTA: run with CITY=melbourne')
        write_parameters(T['decays'])
    st = os.stat(pbf)
    srcs = {k: {'url': sources.url(k), 'file': sources.SOURCES[k][1], 'registry': sources.registry(k), 'licence': sources.licence(k), 'what': sources.SOURCES[k][4]}
            for k in sorted(out.used) if k in sources.SOURCES}
    srcs['overture'] = {'url': f's3://overturemaps-us-west-2/release/{sources.OVERTURE_RELEASE}/theme=places/type=place/', 'file': os.path.basename(pq),
                        'registry': 'overture-places', 'licence': sources.licence('overture'),
                        'what': 'Overture Maps places in the box, read over S3 with DuckDB, no key'}
    srcs['overture_buildings'] = {'file': f'.geo/{city}/overture/building.parquet', 'registry': f'overture-buildings-{city}',
                                  'licence': sources.licence('overture_buildings'), 'what': 'the bake\'s Overture buildings, for floor area'}
    tbf = journeys.tablebuilder_files(dl, city)
    if tbf:
        srcs[f'tablebuilder_{city}'] = {'file': ', '.join(os.path.relpath(f, ROOT) for f in tbf), 'registry': 'abs-census-tablebuilder-od',
                                        'licence': sources.licence(f'tablebuilder_{city}'), 'what': 'journeys to work from home SA2 to work SA2 by method, 2016, exported from TableBuilder'}
    srcs['osm'] = {'file': f'.geo/{city}/osm/city.osm.pbf', 'bytes': st.st_size, 'modified': datetime.date.fromtimestamp(st.st_mtime).isoformat(),
                   'registry': {'sydney': 'osm-nsw-extract', 'melbourne': 'osm-vic-extract'}[city], 'licence': sources.licence('osm'),
                   'what': 'the bake\'s OpenStreetMap extract of the city'}
    manifest = {'about': 'The trip ends for ' + city.capitalize() + ', made by tools/movement/ends.py into .geo/' + city + '/movement/ (not committed). Every '
                'array is float32 on the grid in grid.json unless it says otherwise; standing says whether it was observed (counted or mapped), estimated '
                '(spread or inferred from a count) or simulated (a model\'s). check sets an array\'s total beside a published one.',
                'city': city, 'built': ASOF, 'command': f'CITY={city} .geo/venv/bin/python tools/movement/ends.py', 'seconds': round(time.time() - t0),
                'grid': g.describe(), 'arrays': out.arrays, 'sources': srcs}
    write_json(os.path.join(ROOT, 'shared', 'movement', city, 'ends.manifest.json'), manifest)
    log(f'{city}: done in {time.time() - t0:.0f} s; {len(out.arrays)} arrays in {out.dir}')


if __name__ == '__main__':
    main()
