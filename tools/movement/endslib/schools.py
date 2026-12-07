"""Schools with their enrolments, and the days they are open.

Victoria publishes every school, all sectors, with its place and its enrolment. New South Wales publishes its government
schools with theirs; the enrolments of the rest are under ACARA's terms, which forbid reuse, and are not read. Their
positions come from OpenStreetMap, and each gets an enrolment estimated from its kind: the median enrolment of Victoria's
non-government schools of the same kind, marked estimated.
"""
import csv, datetime as dt, re
import numpy as np

KINDS = ('primary', 'secondary', 'combined', 'special')
VIC_KIND = {'Primary': 'primary', 'Secondary': 'secondary', 'Pri/Sec': 'combined', 'Special': 'special', 'Language': 'language'}
NSW_KIND = {'Primary School': 'primary', 'Infants School': 'primary', 'Secondary School': 'secondary', 'Central/Community School': 'combined',
            'Schools for Specific Purposes': 'special'}
# OpenStreetMap's amenity=school also marks what is not a school day place for children: left out by name
NOT_A_SCHOOL = re.compile(r'\b(tafe|universit|preschool|pre-school|kindergarten|kindy|child ?care|early (learning|education)|dance|swim|music|'
                          r'driving|language centre|english (college|language)|tutor|coaching|academy of (dance|music)|ballet|martial|karate|'
                          r'cooking|beauty|hairdress|college of (business|technology|management)|institute|sunday school|playgroup|'
                          r'out of school|oshc|vacation care|surf school|art school)\b', re.I)


def kind_from_name(name, tags):
    """A school's level from its OpenStreetMap tags or, failing them, its name: primary, secondary, special or combined."""
    lv = (tags.get('isced:level') or tags.get('school:level') or '').replace(' ', '')
    if lv:
        has_p = any(v in lv.split(';') for v in ('1', 'primary')) or lv.startswith('1')
        has_s = any(v in lv.split(';') for v in ('2', '3', 'secondary')) or '2' in lv or '3' in lv
        if has_p and has_s: return 'combined'
        if has_p: return 'primary'
        if has_s: return 'secondary'
    n = name.lower()
    if re.search(r'special|specific purpose|\bssp\b', n): return 'special'
    if re.search(r'primary|infants|junior school|\bpublic school\b', n): return 'primary'
    if re.search(r'high school|secondary|senior (college|school)', n): return 'secondary'
    return 'combined'


def median_enrolment_vic_nongov(rows):
    """Median enrolment of Victoria's Catholic and Independent schools by kind: what an unknown non-government school is given."""
    by = {k: [] for k in KINDS}
    for r in rows:
        if r['Education_Sector'] in ('Catholic', 'Independent'):
            k = VIC_KIND.get(r['School_Type'])
            if k in by and float(r['Grand Total'] or 0) > 0: by[k].append(float(r['Grand Total']))
    return {k: (float(np.median(v)), len(v)) for k, v in by.items() if v}


def secondary_shares_vic(rows):
    """The share of students in secondary years at Victoria's combined and special schools, government and not: how a NSW
    school of the same kind is split when only its total is known."""
    acc = {}
    for r in rows:
        k = VIC_KIND.get(r['School_Type'])
        if k not in ('combined', 'special'): continue
        g = 'government' if r['Education_Sector'] == 'Government' else 'non-government'
        a = acc.setdefault((g, k), [0.0, 0.0, 0])
        a[0] += float(r['Primary Total'] or 0); a[1] += float(r['Secondary Total'] or 0); a[2] += 1
    return {key: (a[1] / (a[0] + a[1]), a[2]) for key, a in acc.items() if a[0] + a[1] > 0}


def split(school, shares, group):
    """Add primary and secondary to a school: all of it to its one level, or by Victoria's share for a school of both."""
    e = school['enrolment'] or 0.0
    k = school['kind']
    if k == 'primary': school.update(primary=e, secondary=0.0, split='by its level')
    elif k == 'secondary': school.update(primary=0.0, secondary=e, split='by its level')
    else:
        sh, n = shares[(group, k)]
        school.update(primary=round(e * (1 - sh), 1), secondary=round(e * sh, 1),
                      split=f"estimated: {sh:.1%} secondary, as at Victoria's {n} {group} {k} schools (2026)")
    return school


def read_csv(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        rd = csv.reader(f)
        h = [c.strip().strip('"') for c in next(rd)]
        return [dict(zip(h, r)) for r in rd]


def vic_schools(loc_path, enr_path, grid):
    loc = {(r['Education_Sector'], r['School_No']): r for r in read_csv(loc_path)}
    enr = read_csv(enr_path)
    out, missing = [], 0
    for r in enr:
        l = loc.get((r['Education_Sector'], r['School_No']))
        if l is None or not l.get('X'):
            missing += 1; continue
        x, n = (float(v) for v in grid.fwd(float(l['X']), float(l['Y'])))
        if not grid.in_box(x, n): continue
        out.append({'id': f"vic-{r['Education_Sector'][:3].lower()}-{r['School_No']}", 'name': r['School_Name'], 'sector': r['Education_Sector'],
                    'kind': VIC_KIND.get(r['School_Type'], 'combined'), 'x': round(x, 1), 'n': round(n, 1), 'enrolment': float(r['Grand Total'] or 0),
                    'primary': float(r['Primary Total'] or 0), 'secondary': float(r['Secondary Total'] or 0), 'split': 'published',
                    'standing': 'published', 'year': int(r.get('Year') or 0)})
    return out, {'unplaced': missing, 'stateEnrolment': sum(float(r['Grand Total'] or 0) for r in enr), 'stateSchools': len(enr)}


def nsw_schools(master_path, osm_schools, medians, grid, shares):
    rows = read_csv(master_path)
    gov, skipped = [], {}
    for r in rows:
        if r.get('Distance_education', 'N') != 'N' or r['Level_of_schooling'] == 'Environmental Education Centre' or not r.get('Latitude'):
            skipped[r['Level_of_schooling']] = skipped.get(r['Level_of_schooling'], 0) + 1; continue
        x, n = (float(v) for v in grid.fwd(float(r['Longitude']), float(r['Latitude'])))
        if not grid.in_box(x, n): continue
        try: e = float(r['latest_year_enrolment_FTE'])
        except ValueError: e = None
        gov.append(split({'id': f"nsw-gov-{r['School_code']}", 'name': r['School_name'], 'sector': 'Government',
                          'kind': NSW_KIND.get(r['Level_of_schooling'], 'combined'), 'x': round(x, 1), 'n': round(n, 1), 'enrolment': e,
                          'standing': 'published' if e is not None else 'unknown'}, shares, 'government'))
    gx = np.array([s['x'] for s in gov]); gn = np.array([s['n'] for s in gov])
    gnames = [_tokens(s['name']) for s in gov]
    others, dropped = [], {'notASchool': 0, 'government': 0, 'unnamed': 0, 'duplicate': 0}
    seen = []
    for x, n, name, ref, tags in osm_schools:
        if not grid.in_box(x, n): continue
        if not name:
            dropped['unnamed'] += 1; continue
        if NOT_A_SCHOOL.search(name):
            dropped['notASchool'] += 1; continue
        d = np.hypot(gx - x, gn - n) if len(gx) else np.array([])
        near = np.nonzero(d < 400)[0] if len(d) else []
        tk = _tokens(name)
        if any(d[i] < 60 or len(tk & gnames[i]) >= max(1, min(len(tk), len(gnames[i])) - 1) for i in near) or \
           re.search(r'public school|high school\b(?!.*(college|grammar|christian|anglican|catholic|adventist|islamic|jewish|steiner|montessori))', name, re.I) \
           and (tags.get('operator:type') in (None, 'government', 'public')) and not re.search(r'college|grammar|christian|anglican|catholic|adventist|islamic|steiner|montessori|st\.? |saint|our lady|sacred|marist', name, re.I):
            dropped['government'] += 1; continue
        if any(abs(sx - x) < 80 and abs(sn - n) < 80 for sx, sn in seen):
            dropped['duplicate'] += 1; continue
        seen.append((x, n))
        k = kind_from_name(name, tags)
        m = medians.get(k, medians.get('combined'))
        others.append(split({'id': f'osm-{ref}', 'name': name, 'sector': 'Non-government', 'kind': k, 'x': round(x, 1), 'n': round(n, 1),
                             'enrolment': m[0], 'standing': 'estimated',
                             'how': f"median enrolment of Victoria's {m[1]} Catholic and Independent {k} schools (2026); its kind from "
                                    + ('its OpenStreetMap tags' if tags.get('isced:level') or tags.get('school:level') else 'its name')},
                            shares, 'non-government'))
    return gov, others, {'governmentSkipped': skipped, 'osmDropped': dropped}


def _tokens(name):
    stop = {'school', 'public', 'high', 'primary', 'college', 'the', 'of', 'and', 'campus', 'infants', 'secondary', 'nsw', 'sydney'}
    return {w for w in re.findall(r'[a-z]+', name.lower()) if w not in stop and len(w) > 2}


# -- school days
def _weekdays(a, b):
    d = a
    while d <= b:
        if d.weekday() < 5: yield d
        d += dt.timedelta(days=1)


def ics_events(text):
    """(summary, first day, last day) of each all-day event in an iCalendar file."""
    text = re.sub(r'\r?\n[ \t]', '', text)
    out = []
    for ev in re.findall(r'BEGIN:VEVENT(.*?)END:VEVENT', text, re.S):
        s = re.search(r'^SUMMARY[^:]*:(.*)$', ev, re.M)
        a = re.search(r'^DTSTART[^:]*:(\d{8})', ev, re.M)
        b = re.search(r'^DTEND[^:]*:(\d{8})', ev, re.M)
        if not (s and a): continue
        d0 = dt.datetime.strptime(a.group(1), '%Y%m%d').date()
        d1 = dt.datetime.strptime(b.group(1), '%Y%m%d').date() - dt.timedelta(days=1) if b else d0
        out.append((s.group(1).strip(), d0, max(d0, d1)))
    return out


NSW_HOLIDAYS = ("New Years' Day", "New Year's Day", 'Australia Day', 'Good Friday', 'Easter Saturday', 'Easter Sunday', 'Easter Monday',
                'ANZAC Day', "King's Birthday Holiday", "King's Birthday", 'Labour Day', 'Christmas Day', 'Boxing Day')


def nsw_school_days(ics_texts, division='E'):
    """Student days of NSW government schools in one division (E, the eastern, holds Sydney): weekdays of the calendar's term
    weeks, less its School Development Days for that division (or for both) and the public holidays it lists. closed is every
    weekday between a term's first and last student day that is not one: a holiday, or a day the calendar's weeks leave out
    (they leave out Easter)."""
    terms, sdd, hol = {}, set(), set()
    for text in ics_texts:
        for s, a, b in ics_events(text):
            m = re.match(r'Term (\d) Week (\d+)', s)
            if m:
                key = (a.year, int(m.group(1)))
                terms.setdefault(key, []).extend(_weekdays(a, b))
            elif s.startswith('School Development Day'):
                tag = re.search(r'\((E|W)\)', s)
                if tag is None or tag.group(1) == division: sdd.update(_weekdays(a, b))
            elif s in NSW_HOLIDAYS:
                hol.update(_weekdays(a, b))
    out = []
    for (y, t), days in sorted(terms.items()):
        ds = sorted(d for d in set(days) if d not in sdd and d not in hol)
        if ds:
            on = set(ds)
            out.append({'year': y, 'term': t, 'first': ds[0].isoformat(), 'last': ds[-1].isoformat(), 'days': len(ds),
                        'closed': [d.isoformat() for d in _weekdays(ds[0], ds[-1]) if d not in on]})
    return out


def vic_school_days(rows):
    """Victoria's terms from the State's important dates: weekdays from each term's start to its end, less its public
    holidays; Term 1 from the day students start where the entry says so."""
    starts, ends, hol = {}, {}, set()
    for r in rows:
        if r.get('dateType') == 'PUBLIC_HOLIDAY':
            hol.add(dt.datetime.strptime(r['important_date'], '%d/%m/%Y').date())
        if r.get('dateType') != 'SCHOOL_TERM': continue
        m = re.match(r'Term (\d) (\d{4}) - (Start|End) date', r['name'])
        if not m: continue
        d = dt.datetime.strptime(r['important_date'], '%d/%m/%Y').date()
        key = (int(m.group(2)), int(m.group(1)))
        if m.group(3) == 'Start':
            st = re.search(r'students start (\d+) (\w+)', r['name'])
            if st: d = dt.datetime.strptime(f'{st.group(1)} {st.group(2)} {m.group(2)}', '%d %B %Y').date()
            starts[key] = d
        else: ends[key] = d
    out = []
    for key in sorted(starts):
        if key not in ends: continue
        days = list(_weekdays(starts[key], ends[key]))
        ds = [d for d in days if d not in hol]
        out.append({'year': key[0], 'term': key[1], 'first': ds[0].isoformat(), 'last': ds[-1].isoformat(), 'days': len(ds),
                    'closed': sorted(d.isoformat() for d in days if d in hol)})
    return out
