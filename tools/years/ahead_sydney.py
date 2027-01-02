"""Sydney's planned buildings, for bake_ahead.py: the wiki's (~/allthethings-wiki, its src/plans.ts), asked at WIKI_URL (http://127.0.0.1:8820 when unset).

The wiki holds what is known: the State's applications and construction certificates, and the heights and outlines people have read off the
published drawings. Nothing about a building is written here. What is worked out, because nobody says it, is worked out here and marked:
  shape    the wiki's own blocks where somebody has measured them. Otherwise a podium and as many towers as the floor area wants, on the site (`lot`)
  storeys  where the application does not say, from its homes and site, by what the other applications have to a site (`rough`)
  year     the wiki's `due` where there is one (`told`). Otherwise from the last thing that happened, by the middle time the other applications took to
           reach a decision and then a certificate, and the time a building so tall takes to put up (BUILD, a judgement)
Left out: consents over five years old with no certificate, which have lapsed (Environmental Planning and Assessment Act 1979, s 4.53) unless someone has written in the wiki that they stand, or work
began unseen; those that should be finished by now; and sites too large to say where on them a building goes, unless it has been measured.
"""
import datetime, json, os, re, statistics, urllib.request
import numpy as np
import shapely, shapely.affinity
from geo import to_local
from massing import from_lot, latest

WIKI = os.environ.get('WIKI_URL', 'http://127.0.0.1:8820'); SOURCE = {'name': 'NSW Planning Portal', 'url': 'https://www.planningportal.nsw.gov.au/opendata/dataset/online-da-data-api',
          'year': 'The year is worked out from how far the application has got and how tall the building is.',
          'words': {'building': 'cleared to start', 'applied': 'applied for'}}          # a certificate lets work start, and the feed does not say that it has
STAGE = {'certified': ('building', 'Construction certificate issued'), 'building': ('building', None), 'approved': ('approved', None), 'concept': ('approved', 'Concept approved, still to be designed'), 'decided': ('applied', 'Decided, which way not published'), 'applied': ('applied', None), 'proposed': ('applied', 'Proposed, not yet applied for')}
LARGE, TOWER, FEW = 25000., 1100., 3          # square metres of a site, and of a tower's floor; storeys under which a building is left out
HOMES = re.compile('resid|shop top|housing|co-living|seniors|living|boarding|mixed', re.I); BUILD = lambda storeys: min(5., 1.25 + storeys / 20)


def year_of(s): d = datetime.date.fromisoformat(s); return d.year + d.timetuple().tm_yday / 366


def plans(now, ground):
    try: d = json.load(urllib.request.urlopen(f'{WIKI}/api/sydney/plans', timeout=60))
    except OSError as e: raise SystemExit(f'the wiki does not answer at {WIKI}: start it, or set WIKI_URL ({e})')
    today = datetime.date.today(); today = year_of(today.isoformat()); P = []
    for p in d['plans']:
        f = {k: v['value'] for k, v in p['facts'].items()}; f['id'], f['by'] = p['id'], {k: v['by'] for k, v in p['facts'].items()}
        f['land'] = shapely.make_valid(to_local(shapely.union_all([shapely.make_valid(shapely.Polygon(r)) for r in f['site']]))) if f.get('site') else None; P.append(f)
    mid = lambda a, b: statistics.median(v for f in P if f.get(a) and f.get(b) for v in [year_of(f[b]) - year_of(f[a])] if v >= 0); wait, start = mid('lodged', 'decided'), mid('decided', 'certified')
    home = statistics.median(f['floors'] / f['homes'] for f in P if f.get('floors') and f.get('homes', 0) >= 10); area = lambda f: f.get('floors') or (f['homes'] * home if f.get('homes', 0) >= 10 else None)
    cover = statistics.median(f['homes'] * home / f['land'].area / f['storeys'] for f in P if f.get('homes', 0) >= 10 and f.get('storeys', 0) >= FEW and f['land'])
    print(f"{len(P)} plans in the wiki; {home:.0f} m² to a home, {cover:.2f} of a site built on, {wait:.1f} years to a decision and {start:.1f} to a certificate"); why, out = {}, []
    def skip(w): why[w] = why.get(w, 0) + 1
    for f in P:
        if f.get('stage') not in STAGE: skip(f.get('stage', 'no stage')); continue
        status, stage = STAGE[f['stage']]; st, blocks, rough = f.get('storeys'), f.get('shape'), False
        if not st and not blocks:
            if not area(f) or not f['land']: skip('no storeys, homes or floor area'); continue
            st, rough = round(area(f) / f['land'].area / cover), True
            if not st or st > 40: skip('storeys not to be told'); continue
        st = st or max(b.get('storeys', 0) for b in blocks) or round((max(b['top'] for b in blocks) - min(b['foot'] for b in blocks)) / 3.5)
        if st < FEW: skip('low'); continue
        if f.get('due'): year = f['due']
        elif f['stage'] in ('concept', 'proposed'): year = today + 1 + wait + start + BUILD(st)          # a design, about a year, and an application of its own
        elif f.get('certified'): year = max(year_of(f['certified']) + BUILD(st), year_of(f.get('certified_last', f['certified'])) + .75)
        elif f.get('decided'): year = max(year_of(f['decided']) + start, today) + BUILD(st)
        else: year = max(year_of(f['lodged']) + wait, today) + start + BUILD(st) if f.get('lodged') else today + wait + start + BUILD(st)
        if not f.get('due') and f.get('certified') and year < today: skip('should be finished'); continue
        if not f.get('certified') and f.get('decided') and f['stage'] in ('decided', 'approved') and 'edit' not in f['by']['stage'] and not f.get('due') and today - year_of(f['decided']) > 5: skip('lapsed'); continue
        legs = []
        if blocks:
            parts, legs = [(shapely.make_valid(to_local(shapely.Polygon(b['outline']))), b['foot'], b['top']) for b in blocks], []
            for g, lo, _ in parts:       # a block held up over what stays below it is given a plain core to stand on, and takes nothing away
                under = ground(g.representative_point())
                if lo > under + 6 and not any(q is not g and a < lo and b >= lo - 1 and q.intersection(g).area > .3 * g.area for q, a, b in parts):
                    legs.append((shapely.affinity.scale(g, .55, .55), under, lo))
            low = [q for q in parts if q[1] < ground(q[0].representative_point()) + 6]; takes = [q[0] for q in low]; on = shapely.union_all(takes); parts += legs
            over = [q[1] for q in parts if q not in low and q not in legs and q[1] > ground(q[0].representative_point()) + 6 and q[0].difference(on).area > .2 * q[0].area]; held = min([q[2] for q in legs] + over, default=None)
        elif not f['land'] or f['land'].area > LARGE: skip('site too large'); continue
        else:
            takes = None; g = f['land']; each = f['height'] / st if f.get('height') else (f['top'] - f['ground']) / st if f.get('top') and f.get('ground') is not None else 3.2 if HOMES.search(f.get('use', '')) else 3.8
            plate = float(np.clip((area(f) or cover * g.area * st) / st, 250, .7 * g.area)); n = min(6, max(1, round(plate / TOWER))) if st > 8 else 1; base = f.get('ground', ground(g.representative_point())); parts = []
            for i in range(n): parts += [(q, base, base + h) for q, h in from_lot(g, st, i, n, each, plate / n)]
        r = lambda k: f['by'].get(k, {}); mine = next((r(k)['source'] for k in ('shape', 'height', 'top', 'name') if 'edit' in r(k)), None); link = re.search(r'https://[^\s]+[^\s.,;)]', mine or '')
        uses = [f"{f['homes']:,} homes"] if f.get('homes', 0) >= 2 else []; uses += [f"{f['rooms']:,} hotel rooms"] if f.get('rooms') else []; uses = uses or [f['use'].split('; ')[0]] if uses or f.get('use') else []
        if 'edit' in r('use') and f['use'] not in uses: uses = [f['use'], *uses]
        name = f.get('name') or f.get('address') or f.get('application', f['id']); out.append({'id': f['id'], 'name': name, **({'at': f['address']} if f.get('name') and f.get('address') else {}), 'status': status, **({'stage': stage} if stage else {}), **({'told': 1} if f.get('due') else {}), **({'rough': 1} if rough else {}),
            'year': max(now, int(year)) if f.get('due') or f.get('certified') else max(now + 1, int(year)), 'floors': int(st), 'uses': uses, 'permit': f.get('application'), 'since': int(f['lodged'][:4]) if f.get('lodged') else None, 'parts': parts, 'lot': not blocks, **({'source': {'name': re.sub(r'[,;:\s]*https://.*$', '', mine) or link[0], 'url': link[0]}} if link else {}),
            **({'takes': shapely.union_all(takes), 'held': held} if takes is not None and held else {}), 'rank': (status == 'building', f.get('decided') or f.get('lodged') or '')})
    print(len(out), 'drawn;', sum(not p['lot'] for p in out), 'measured;', sum('rough' in p for p in out), 'with storeys worked out; left out:', why); return latest(out, lambda p: p['rank'], lambda p: None)
