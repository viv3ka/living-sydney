"""The components of the typical week (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2): one reason people are on the street
each, with its trip ends, its decay and reach, its rhythm, and whether its scale is fitted to the counters or held to the
travel survey.

Two kinds of component:

- held to the survey (`fixed`): trips made by the residents of each council area, in the number the travel survey gives
  for that area (VISTA for Melbourne's councils, the Household Travel Survey for Sydney's), shared among purposes as VISTA's
  walking (or riding) trips are; walking to work instead takes the Census's own walkers to work, there and back. Their
  scale is one: the counters do not move them, and each council area's walking trips are its survey's by construction
  (the work part aside, which is the Census's).
- held to the survey from jobs (`walk.lunch`, the orchestrator's decision 7 of 8 December 2026): the walks VISTA records
  from the walker's workplace to anywhere but home or other work, and back (`from_work`), a worker a weekday, laid from
  the Census's jobs, at the survey's mean length. Those walks are left out of the purposes laid from homes
  (`purpose_share`), so that none is laid twice.
- fitted (`fitted`): trips whose number no survey gives by place: walking to and from stations and stops (their masses are
  S's alightings and boardings, people; they stand at their laid level), visitors (from each place's visitors a year:
  visitors.py; they stand at their laid level), shops to shops, and the walks about a centre (`walk.centre`, the
  orchestrator's decision 9 of 8 December 2026: the walking a household survey misses about a centre, between one thing and
  the next, by people present there; balanced at both ends, loads.balance). The last two are the walks the counts scale,
  one scale each over the week (fit.py), and the left-out rule says which of them is written.

A rhythm is 24 shares of a day for a weekday, a Saturday and a Sunday, with the Saturday's and Sunday's level against a
weekday's. A fixed component's rhythm is the survey's for its purposes; a fitted component's rhythm only shapes the hours
inside a band, since the band's scale is fitted.
"""
import json, os
import numpy as np

from . import network as N
from .trips import BANDS, BAND_KEYS, DAYS

WALK_PURPOSES = {        # VISTA's purposes of walking trips, shared among the components held to the survey
    'walk.school': ('education', 'escort'),
    'walk.errands': ('shopping', 'personalBusiness', 'social', 'delivery', 'other'),
    'walk.recreation': ('recreation',),
}
RIDE_PURPOSES = {
    'ride.errands': ('shopping', 'personalBusiness', 'social', 'escort', 'education', 'delivery', 'other'),
    'ride.recreation': ('recreation',),
}


VISITOR_PATH_WEIGHT = 0.001     # a metre of the paths walked for their own sake, as a share of one place visitors go (an assumption)
# Visitors a year at a place no open count reaches, by OpenStreetMap's kind of place (the orchestrator's decision 8 of 8
# December 2026: a stated default, a guess): most of the kind are small, a lookout or a gallery that sells pictures.
VISITORS_BY_KIND = {'attraction': 10000, 'museum': 20000, 'gallery': 5000, 'viewpoint': 2000, 'zoo': 100000, 'aquarium': 100000, 'theme_park': 200000}
VISITOR_WALKS = 2.0             # walks a visit: to the place and away from it (an assumption); a weekday is a year's 365th
NEAREST_PATHS = 100.0           # per km: a walk for its own sake goes to the nearest of those paths (one 10 m further weighs e times less)
# The walks about a centre (decision 9): one walk a day, at scale one, for each person present a weekday, who is one of a cell's
# jobs, one of the people set down by a train, tram or bus whose walk from the stop ends there (round sixteen), or one of the
# visits its shops and places to eat take (the survey's trips to shop
# a person times the box's residents, over the box's shops and places to eat: shop_visits). The decay and reach are the walks
# between shops' (Sevtsuk et al. 2021: amenities to amenities).


def _param(P, path):
    v = P
    for k in path.split('.'): v = v[k]
    return v


def parameters(root=N.ROOT):
    with open(os.path.join(root, 'shared', 'movement', 'parameters.json'), encoding='utf-8') as f: return json.load(f)


def totals(city, root=N.ROOT):
    with open(os.path.join(root, 'shared', 'movement', city, 'totals.json'), encoding='utf-8') as f: return json.load(f)


def vista(root=N.ROOT):
    """Melbourne's totals.json: VISTA's rhythms and purposes, which Sydney borrows (its survey publishes neither)."""
    return totals('melbourne', root)


class Comp:
    """One component. kind: 'cells' (origins on the 100 m grid, aggregated to `res` metres), 'stops' (S's stops of `cls`),
    'pairs' (G's journeys to work by pair of units). dest: [(array name, weight)] summed into one destination weight; the
    name 'paths' is the paths walked for their own sake (leisure.py), weighed by their metres. stroll: each trip carries on
    from where it reaches those paths to other points of them, for the rest of the survey's length (loads.stroll).
    rhythm: {day: 24 shares}; level: {saturday, sunday} against a weekday (fixed components). tidal: 'outback' (out before
    noon, back after: work, school), 'stops' (alighting away from the stop, boarding toward it) or None (both ways alike).
    weather: the row of multipliers it takes. daylight: how far its rhythm follows the sun. school: its walkers are
    children (the school component). balanced: the trips are held at both ends, each origin sending no more than its mass and
    each destination drawing no more than its share of all of them (loads.balance). indoor: the walks between two places of
    one shopping centre count in what each sends and draws and are made inside it, not laid (malls.py, assign.run). part:
    which of the walks about a centre's two parts it lays from one balance, 'fit' at the scale the counts set or 'one' at
    one walk a person present (loads.Inputs.centre_share)."""

    def __init__(self, key, mode, kind, fixed, dest, beta, reach, rhythm, level=None, tidal=None, weather='utility', daylight=0.0,
                 school=False, res=100, origin=None, cls=None, pair=None, why='', stroll=False, balanced=False, indoor=False, part=None):
        self.key, self.mode, self.kind, self.fixed, self.dest, self.stroll, self.balanced = key, mode, kind, fixed, dest, stroll, balanced
        self.indoor, self.part = indoor, part
        self.beta, self.reach, self.rhythm, self.level, self.tidal = beta, reach, rhythm, level or {'saturday': 1.0, 'sunday': 1.0}, tidal
        self.weather, self.daylight, self.school, self.res, self.origin, self.cls, self.pair, self.why = weather, daylight, school, res, origin, cls, pair, why

    def band_share(self, band, day=None):
        """The share of the component's day that falls in a band: a weekday band's hours, or a whole Saturday or Sunday
        times its level."""
        if band in BANDS:
            h0, h1 = BANDS[band]; return float(np.sum(self.rhythm['weekday'][h0:h1]))
        return float(self.level[band])

    def hour_weights(self):
        """(3 days, 24 hours): the share of the component's weekday mass in each hour of a weekday, a Saturday and a Sunday
        (a weekend day's shares times its level)."""
        return np.vstack([np.asarray(self.rhythm['weekday'], float), self.level['saturday'] * np.asarray(self.rhythm['saturday'], float),
                          self.level['sunday'] * np.asarray(self.rhythm['sunday'], float)])

    def describe(self):
        return {k: getattr(self, k) for k in ('key', 'mode', 'kind', 'fixed', 'beta', 'reach', 'tidal', 'weather', 'daylight', 'school', 'res', 'cls', 'why')} | {
            'dest': self.dest, 'level': self.level} | ({'stroll': True} if self.stroll else {}) | ({'balanced': True} if self.balanced else {}) | ({'indoor': True} if self.indoor else {}) | ({'part': self.part} if self.part else {})


def _norm(v):
    v = np.asarray(v, float); s = v.sum(); return (v / s) if s > 0 else np.full(24, 1 / 24)


def survey_rhythm(V, mode, purposes):
    """VISTA's hourly shares for a set of purposes, weighted by their trips (n), weekday and weekend."""
    R = V['rhythms']['walk' if mode == 'walk' else 'bicycle']
    out = {}
    for day in ('weekday', 'weekend'):
        acc = np.zeros(24); n = 0
        for p in purposes:
            r = R.get(f'{day}.{p}')
            if r and r.get('n'): acc += np.asarray(r['shares']) * r['n']; n += r['n']
        out[day] = _norm(acc) if n else None
        out[day + '_n'] = n
    return out


def purpose_share(V, mode, purposes, day='weekday', less_work=False):
    """The share of a mode's trips (VISTA, unweighted trips in the sample) made for the purposes given; with `less_work`
    (the walks laid from homes), less the walks from work and back to it (VISTA's fromWork, counted the same way), which
    walk.lunch lays from jobs. The purpose `work` is never laid from homes by its share: walk.work is the Census's."""
    R = V['rhythms']['walk' if mode == 'walk' else 'bicycle']
    tot = R.get(f'{day}.all', {}).get('n') or 0
    n = sum((R.get(f'{day}.{p}') or {}).get('n') or 0 for p in purposes)
    if mode == 'walk' and less_work:
        fw = ((V.get('fromWork') or {}).get(day) or {}).get('byPurpose') or {}
        n -= sum((fw.get(p) or {}).get('n') or 0 for p in purposes)
    return n / tot if tot else 0.0


def from_work_rate(city, root=N.ROOT):
    """Walks from work and back to it a worker a weekday, and what the figure rests on: VISTA's (fromWork); in Sydney the
    same times the Household Travel Survey's walks a person over VISTA's, as the purposes laid from homes take the HTS's
    rate and VISTA's shares."""
    V = vista(root); fw = V['fromWork']['weekday']
    r = fw['perWorker']; basis = f"VISTA's walks from work and back, {fw['n']} trips: {r:.4f} a worker a weekday"
    if city != 'melbourne':
        T = totals(city, root); g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]
        f = g['years'][y]['trips']['walk']['perPerson'] / V['all']['weekday']['walk']['perPerson']; r *= f
        basis += f", times the Household Travel Survey {y}'s walks a person over VISTA's ({f:.3f})"
    return r, basis


def shop_visits(city, root=N.ROOT):
    """Trips to shop a person a weekday by every mode, and what the figure rests on: VISTA's (shopping) in Melbourne, the
    Household Travel Survey's journeys to shop in Greater Sydney, its latest year."""
    if city == 'melbourne':
        s = vista(root)['shopping']['weekday']
        return s['perPerson'], f"VISTA's trips to buy something by every mode, {s['n']} trips: {s['perPerson']:.4f} a person a weekday"
    T = totals(city, root); g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]
    r = g['years'][y]['journeys']['shopping']['perPerson']
    return r, f"the Household Travel Survey {y}'s journeys to shop by every mode, Greater Sydney: {r:.4f} a person a weekday"


def weekend_level(V, mode, purposes, less_work=False):
    """A weekend day's trips for the purposes against a weekday's: VISTA's weekend trips a person by the mode times the
    purposes' share of them, over the same on a weekday."""
    m = 'walk' if mode == 'walk' else 'bicycle'
    pp = V['all']
    wd = pp['weekday'][m]['perPerson'] * purpose_share(V, mode, purposes, 'weekday', less_work)
    we = pp['weekend'][m]['perPerson'] * purpose_share(V, mode, purposes, 'weekend', less_work)
    return we / wd if wd > 0 else 0.0


def components(city, root=N.ROOT):
    """The components of both modes for a city, with what each stands on."""
    P = parameters(root); V = vista(root)
    R = P['rhythms']
    commuter = {'weekday': _norm(R['commuter']['weekday']['value']), 'saturday': _norm(R['commuter']['weekend']['value']), 'sunday': _norm(R['commuter']['weekend']['value'])}
    retail = {'weekday': _norm(R['retail']['weekday']['value']), 'saturday': _norm(R['retail']['weekend']['value']), 'sunday': _norm(R['retail']['weekend']['value'])}
    out = []
    # ---- walking, held to the survey
    for key, purposes in WALK_PURPOSES.items():
        sr = survey_rhythm(V, 'walk', purposes)
        we = sr['weekend'] if sr['weekend'] is not None else sr['weekday']
        lvl = weekend_level(V, 'walk', purposes, less_work=True)
        rh = {'weekday': sr['weekday'], 'saturday': we, 'sunday': we}
        if key == 'walk.school':
            dest = [('school_enrolment', 1.0)]; beta = _param(P, 'reach.walkDecay.school.value'); reach = 3000; lvl = 0.0
            out.append(Comp(key, 'walk', 'cells', True, dest, beta, reach, rh, {'saturday': 0.0, 'sunday': 0.0}, tidal='outback', weather='utility',
                            school=True, res=100, origin='survey', why='residents to schools; VISTA purposes education and escort; decay VISTA (reach.walkDecay.school)'))
        elif key == 'walk.errands':
            dest = [('shops', 1.0), ('food', 1.0)]; beta = V['decays']['check_shops']['beta']
            out.append(Comp(key, 'walk', 'cells', True, dest, beta, 2500, rh, {'saturday': lvl, 'sunday': lvl}, weather='utility', res=100, origin='survey',
                            why="residents to shops and food; VISTA purposes shopping, personal business, social, delivery, other; decay fitted by G to VISTA's walks to shops"))
        else:
            # walking for its own sake (the orchestrator's decision of 8 December 2026): from home to the paths of a park, a
            # foreshore, a promenade or a beach, chosen by the path (leisure.py), then along them; the survey's trips and length
            dest = [('paths', 1.0)]; beta = NEAREST_PATHS
            out.append(Comp(key, 'walk', 'cells', True, dest, beta, 4000, rh, {'saturday': lvl, 'sunday': lvl}, weather='recreation', daylight=1.0, res=200, origin='survey',
                            stroll=True,
                            why="residents to the nearest paths of parks, foreshores, promenades and beaches (leisure.py: OpenStreetMap's tags and "
                                "names), then on to other points of them by the shortest way for the rest of the survey's mean length; VISTA purpose recreation"))
    sr = survey_rhythm(V, 'walk', ('work',))
    out.append(Comp('walk.work', 'walk', 'pairs', True, [('walk_work', 1.0)], V['decays']['check_work']['beta'], 4000,
                    {'weekday': sr['weekday'], 'saturday': commuter['saturday'], 'sunday': commuter['sunday']},
                    {'saturday': weekend_level(V, 'walk', ('work',)) or 0.1, 'sunday': weekend_level(V, 'walk', ('work',)) or 0.1}, tidal='outback', weather='commute', res=100,
                    origin='walk_home', pair='walk',
                    why="the Census's walkers to work (2016, by home), there and back, to work by G's journeys between 500 m units (gravity until TableBuilder's table is saved)"))
    # ---- walking, fitted
    for key, cls in (('walk.rail', 'rail'), ('walk.tram', 'tram'), ('walk.bus', 'bus')):
        reach = 2000 if cls == 'rail' else 1000
        out.append(Comp(key, 'walk', 'stops', False, [('jobs', 1.0), ('residents', 1.0)], None, reach, retail, tidal='stops', weather='commute', cls=cls,
                        why=f"{'stations and wharves' if cls == 'rail' else 'tram and light rail stops' if cls == 'tram' else 'bus stops'}: S's alightings and boardings, to and from homes and jobs"))
    fw = V['fromWork']['weekday']; lv = weekend_level(V, 'walk', ('work',)) or 0.1
    lunch = {'weekday': _norm(fw['shares']), 'saturday': _norm(fw['shares']), 'sunday': _norm(fw['shares'])}
    out.append(Comp('walk.lunch', 'walk', 'cells', True, [('food', 1.0), ('shops', 1.0)], 2.0, 2500, lunch, {'saturday': lv, 'sunday': lv}, weather='utility', res=100,
                    origin='from_work', indoor=True,
                    why="workers from their workplace to food and shops and back: VISTA's walks from work to anywhere but home or other work, and back, a "
                        "worker a weekday (from_work_rate), laid from the Census's jobs, their decay found for the survey's mean length; their hours "
                        "VISTA's, a weekend day's level walk.work's (too few walks from work on weekends to stand alone)"))
    out.append(Comp('walk.amenity', 'walk', 'cells', False, [('shops', 1.0), ('food', 1.0)], 2.0, 800, retail, weather='utility', res=100, origin='amenity', indoor=True,
                    why='shops and food to shops and food within 800 m (Sevtsuk et al. 2021: amenities to amenities)'))
    out.append(Comp('walk.centre', 'walk', 'cells', False, [('centre_draw', 1.0)], 2.0, 800, retail, weather='utility', res=100, origin='centre',
                    balanced=True, indoor=True, part='fit',
                    why="the walks about a centre between one thing and the next (shop to shop, office to food, stop to door), which a household "
                        "survey records too few of: one a day for each person present a weekday (a cell's jobs, the people set down whose walk from the stop ends there, "
                        "the visits its shops and places to eat take by the survey's trips to shop), to the places to go round it (shops and "
                        "places to eat by those visits, a place to eat by its seats where the City of Melbourne counts them; a place visitors go "
                        "draws by walk.visitors alone, a visit laid once), within 800 m at the walks between shops' decay, held at both ends (loads.balance); one scale, fitted, where the counts "
                        "reach (decision 10: Inputs.centre_share)"))
    out.append(Comp('walk.centre.one', 'walk', 'cells', False, [('centre_draw', 1.0)], 2.0, 800, retail, weather='utility', res=100, origin='centre',
                    balanced=True, indoor=True, part='one',
                    why="the walks about a centre laid at one walk a person present, the stated assumption, where fewer people are present "
                        "within 800 m than at the counted streets (decision 10): all of a cell's walks at or below the least of the fit's places, "
                        "none at or above their lower quartile (a log-normal's), between the two in a straight line against the logarithm of the people present "
                        "(Inputs.centre_share)"))
    out.append(Comp('walk.visitors', 'walk', 'cells', True, [('visitor_places', 1.0), ('food', 0.1), ('paths', VISITOR_PATH_WEIGHT)], V['decays']['visitors']['beta'], 2000, retail,
                    weather='recreation', daylight=0.5, res=100, origin='visitors',
                    why="from each place visitors go, two walks a visit (its visitors a year, visitors.json: the State's count or Wikidata's, else "
                        "its kind's default, a guess), to the other places, to food nearby and to the paths walked for their own sake (a tenth of a "
                        "place's weight for each place to eat, a place's weight for each kilometre of path: assumptions); decay VISTA "
                        "(reach.walkDecay.visitors); at its laid level, not fitted"))
    # ---- riding: all fitted, their masses from the survey and the Census
    sr = survey_rhythm(V, 'ride', ('work',))
    out.append(Comp('ride.work', 'ride', 'pairs', False, [('ride_work', 1.0)], _param(P, 'reach.rideDecay.work.value'), 15000,
                    {'weekday': sr['weekday'], 'saturday': commuter['saturday'], 'sunday': commuter['sunday']}, tidal='outback', weather='commute', res=500,
                    origin='ride_home', pair='ride',
                    why="the Census's riders to work (2016, by home), there and back, by G's journeys between 1 km units"))
    for key, purposes in RIDE_PURPOSES.items():
        sr = survey_rhythm(V, 'ride', purposes); we = sr['weekend'] if sr['weekend'] is not None else sr['weekday']
        rh = {'weekday': sr['weekday'], 'saturday': we, 'sunday': we}
        if key == 'ride.errands':
            out.append(Comp(key, 'ride', 'cells', False, [('shops', 1.0), ('food', 1.0)], _param(P, 'reach.rideDecay.shops.value'), 8000, rh, weather='utility', res=500,
                            origin='survey', why='residents to shops and food by bicycle; VISTA purposes; decay Iacono et al. 2008 (cycle to shops)'))
        else:
            out.append(Comp(key, 'ride', 'cells', False, [('parks_m2', 1.0), ('beaches_m2', 1.0), ('shore_m', 20.0), ('tracks_m', 20.0)], _param(P, 'reach.rideDecay.recreation.value'),
                            15000, rh, weather='recreation', daylight=1.0, res=500, origin='survey',
                            why='residents to parks, shore and tracks by bicycle; VISTA purpose recreation; decay Iacono et al. 2008 (cycle for recreation)'))
    return out


def visitor_places(city, root=N.ROOT):
    """The places visitors go with their visitors a year and what each rests on (visitors.py's visitors.json, the default
    by kind where no open count reaches): [(lon, lat, visitors a year, basis, place)]."""
    with open(os.path.join(root, 'shared', 'movement', city, 'visitors.json'), encoding='utf-8') as f: V = json.load(f)
    out = []
    for p in V['places']:
        if p.get('visitors') is not None: out.append((p['lon'], p['lat'], float(p['visitors']), p['src'], p))
        elif p['kind'] in VISITORS_BY_KIND: out.append((p['lon'], p['lat'], float(VISITORS_BY_KIND[p['kind']]), 'default', p))
    return out


def trip_length(city, comp, root=N.ROOT):
    """The survey's mean trip length (metres) for a cells component's purposes, and what it rests on: VISTA's trips by
    purpose weighted by their number; in Sydney the same scaled by the Household Travel Survey's mean walk against VISTA's
    (the HTS gives no lengths by purpose), riding VISTA's as it stands."""
    V = vista(root)
    m = 'walk' if comp.mode == 'walk' else 'bicycle'
    purposes = (WALK_PURPOSES if comp.mode == 'walk' else RIDE_PURPOSES).get(comp.key)
    bp = V['tripLengths'][m]['byPurpose']
    if comp.origin == 'from_work':
        fw = V['fromWork']['weekday']; km = fw['meanKm']; basis = f"VISTA's walks from work and back: {fw['n']} trips, mean {km:.3f} km"
    elif not purposes: return None, None
    else:
        n = sum(bp[p]['n'] for p in purposes if p in bp); km = sum(bp[p]['n'] * bp[p]['meanKm'] for p in purposes if p in bp) / max(n, 1)
        basis = f"VISTA's {m} trips for {', '.join(purposes)}: {n} trips, mean {km:.3f} km"
    if city != 'melbourne' and comp.mode == 'walk':
        T = totals(city, root); g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]
        f = g['years'][y]['trips']['walk']['km'] / bp['all']['meanKm']; km *= f
        basis += f", times the Household Travel Survey {y}'s mean walk over VISTA's ({f:.3f})"
    return km * 1000, basis


def survey_rates(city, mode, root=N.ROOT):
    """Trips a person a weekday by the mode, for each council area the survey gives (code -> (rate, basis, n)), and the
    rate for anywhere else. Melbourne: VISTA by council, else VISTA's whole; Sydney walking: the Household Travel Survey's
    latest year by council, else Greater Sydney's; Sydney riding: VISTA's whole, borrowed (the HTS keeps bicycles inside
    `other`)."""
    T = totals(city, root); V = vista(root)
    m = 'walk' if mode == 'walk' else 'bicycle'
    out = {}
    if city == 'melbourne':
        for a in T['areas']:
            t = a['weekday']['trips'].get(m) or {}
            if t.get('perPerson') is not None: out[a['code']] = (t['perPerson'], 'VISTA by council', t.get('n'))
        default = (V['all']['weekday'][m]['perPerson'], "VISTA's whole survey")
    else:
        default = None
        if mode == 'walk':
            for a in T['areas']:
                ys = sorted(a.get('years', {}))
                for y in reversed(ys):
                    t = a['years'][y]['trips'].get('walk') or {}
                    if t.get('perPerson') is not None:
                        if a['kind'] == 'lga': out[a['code']] = (t['perPerson'], f'Household Travel Survey {y}', None)
                        if a['kind'] == 'gccsa' and default is None: default = (t['perPerson'], f'Household Travel Survey {y}, Greater Sydney')
                        break
        if default is None: default = (V['all']['weekday'][m]['perPerson'], "VISTA's whole survey, borrowed from Melbourne")
    return out, default
