"""Melbourne's planned buildings, for bake_ahead.py: every project in the council's Development Activity Monitor that is not finished.

Where each thing comes from:
  status, floors, uses, permit   the monitor (fetch_ahead.sh), which the council keeps up to date
  shape    the council's own model of the project, podium and towers with their heights, where it has drawn one (it stopped in October 2024).
           Otherwise one made here from the project's lot and floors: a podium and a tower no broader than the council's usual one
  year     nobody publishes one. The permit's number holds the year it was applied for, and the monitor says when hundreds of earlier projects were
           finished. So: of those about as tall that took longer than this one already has, the middle one's time; and never
           sooner than such a building can be put up from where it stands now (SOONEST)

Where two designs are for the same ground the later is kept, and says what it would replace; one already being built is kept before any other.
"""
import collections, json, os, re
import numpy as np
import shapely
from shapely.geometry import shape
from geo import to_local
from massing import from_lot, latest

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', '..', '.geo', 'melbourne', 'ahead')
SOURCE = {'year': 'The year is worked out from how long finished buildings of this size took.', 'name': 'City of Melbourne, Development Activity Monitor', 'url': 'https://data.melbourne.vic.gov.au/explore/dataset/development-activity-monitor/information/'}
STATUS = {'UNDER CONSTRUCTION': 'building', 'APPROVED': 'approved', 'APPLIED': 'applied'}
CLASSES = (0, 5, 10, 20, 40, 999)                                                     # floors: projects are compared with others in their class
SOONEST = {'building': (1, 1, 1, 2, 2), 'approved': (2, 2, 3, 4, 5), 'applied': (3, 3, 4, 5, 6)}      # years from now, a judgement
USES = (('resi_dwellings', 'home', 'homes'), ('student_beds', 'student bed', 'student beds'), ('student_apartments', 'student apartment', 'student apartments'), ('hotels_serviced_apartments', 'hotel room', 'hotel rooms'),
        ('office_flr', 'm² of offices', 'm² of offices'), ('retail_flr', 'm² of shops', 'm² of shops'), ('education_flr', 'm² for education', 'm² for education'), ('hospital_flr', 'm² of hospital', 'm² of hospital'))


def read(name): return json.load(open(f'{SRC}/{name}.geojson', encoding='utf-8'))['features']
def applied(permit): m = re.search(r'(?:19|20)\d\d', permit or ''); return int(m[0]) if m else None
def size(floors): return next(i for i in range(5) if floors < CLASSES[i + 1])
def root(permit): return (permit or '').split('/')[0].strip()
def revision(permit): return (applied(permit) or 0, root(permit), (permit or '').partition('/')[2])


def address(a):
    """'93-119 Kavanagh Street SOUTHBANK VIC 3006' as '93-119 Kavanagh Street, Southbank'."""
    a = re.sub(r',?\s*(VIC)?\s*,?\s*\d{4}\s*$', '', a.strip()); a = re.sub(r',?\s*VIC\s*$', '', a); a = re.sub(r'\s+', ' ', a)
    m = re.match(r"^(.*?[a-z)\d]),?\s+([A-Z][A-Z' ]+)$", a); return f'{m[1]}, {m[2].title()}' if m else a


def lags(M):
    """Years from application to completion of the finished projects, by size."""
    L = collections.defaultdict(list)
    for p in M:
        a = applied(p['town_planning_application'])
        if p['status'] == 'COMPLETED' and p['year_completed'] and a and int(p['year_completed']) >= a: L[size(p['floors_above'] or 0)].append(int(p['year_completed']) - a)
    return L


def expected(L, status, since, floors, now):
    k = size(floors); least = now + SOONEST[status][k]
    left = sorted(v for v in L[k] if since and since + v >= least); return max(least, since + left[len(left) // 2] if left else least)


def plans(now, ground):
    """The plans, each a dict (bake_ahead.py says what of). ground: metres above the sea at a point."""
    M = [f['properties'] for f in read('development-activity-monitor')]; L = lags(M); drawn = collections.defaultdict(list); S = []
    for f in read('development-activity-model-footprints'):
        p = f['properties']; g = shapely.make_valid(to_local(shape(f['geometry']))); h = p['bldhgt_ahd'] - p['base_ahd']
        if p['shape_type'] == 'tower' and p['num_floors'] and h > 30 and 2.6 < h / p['num_floors'] < 4.5: S.append(h / p['num_floors'])
        if h > 2: drawn[p['dev_key']] += [(q, p['base_ahd'], p['bldhgt_ahd']) for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > 20]
    storey = float(np.median(S)); lots = {}
    for f in read('property-boundaries'):
        if f['geometry']: lots.setdefault(str(f['properties']['property_id']), []).append(f['geometry'])
    todo = [p for p in M if p['status'] in STATUS and (p['floors_above'] or 0) > 0]; ids = lambda p: [str(p[k]) for k in ('property_id', *(f'property_id_{i}' for i in range(2, 6))) if p[k] and str(p[k]) in lots]
    share = collections.defaultdict(list)
    for p in todo:
        if p['development_key'] not in drawn and ids(p): share[ids(p)[0], p['town_planning_application']].append(p['development_key'])
    out, lost = [], []
    for p in todo:
        k, fl, permit = p['development_key'], p['floors_above'], p['town_planning_application']; st = STATUS[p['status']]; since = applied(permit)
        if k in drawn: parts = drawn[k]
        elif ids(p):
            lot = shapely.make_valid(shapely.union_all([to_local(shapely.make_valid(shape(g))) for i in ids(p) for g in lots[i]])); n = share[ids(p)[0], permit]; base = ground(lot.centroid)
            parts = [(g, base, base + h) for g, h in from_lot(lot, fl, n.index(k), len(n), storey)]
        else: lost.append(p['street_address']); continue
        uses = [f'{p[c]:,} {one if p[c] == 1 else many}' for c, one, many in USES if (p[c] or 0) > 0 and not (c == 'student_apartments' and p['student_beds'])]
        out.append({'id': k, 'name': address(p['street_address']), 'status': st, 'year': expected(L, st, since, fl, now), 'floors': fl, 'uses': uses, 'permit': permit, 'since': since, 'parts': parts, 'lot': k not in drawn})
    print(len(out), 'plans;', sum(p['lot'] for p in out), 'shaped from their lots at', round(storey, 2), 'm a floor;', 'no lot for', lost or 'none')
    return latest(out, lambda p: (p['status'] == 'building', revision(p['permit'])), lambda p: p['name'])
