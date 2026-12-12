"""The counts against the model, and the test (docs/ACTIVE_TRAVEL_PLAN.md, workstream M, steps 2 and 3).

For each band of the day (five on a weekday, a Saturday and a Sunday whole) the people a site counted are set against the
model at its links:

    count[site, band] = held[site, band] + sum over fitted components  scale[component] * X[site, band, component]

held is what the components held to the survey put there (laid from homes at the survey's trips a resident, scale one); X
is a fitted component's load at the site times the share of its day in the band (stops: its alightings and boardings of the
band). The walks to and from stops lie outside the survey's budget and stand at their laid level, scale one. The others
(walking: from work to lunch, between shops, between the places visitors go; riding: every component) may be scaled by the
counts, one scale each over the whole week, so that a component's hours are its rhythm's, between a quarter and four times
its laid level (RATIO_LIMIT). The misses are measured in logs, each site weighing alike. The city's kilometres against the
survey's are reported beside each form, not held: a street count sees walkers the survey of residents does not.

Three forms, simplest first (FORMS): the model as laid; its scalable components at one level; each at its own. With the
walks about a centre (decision 9), four (CENTRE_FORMS): the model as laid without them; the walks between shops at one
level without them; the walks about a centre at one scale, the walks between shops folded into them; the two beside each
other, each at its own scale. Each is
tested the same way: each site left out in turn with every site within 250 m of it (`training`), so that no neighbour vouches
for it. A form is written only if it beats every simpler one there, with more sites within two and a smaller root mean
square of the misses in logs (`choose`). Beside them stand the yardsticks (`guesses`): the flat guess (the other sites'
median count, left out the same way), a line in logs on distance from the centre, and each source's level with that slope.
Sites chosen before any fitting stay out of every fit and are scored apart (`held_out`); daily-only sites give level, never
rhythm; sites kept out (`kept_out`) are in neither.

The review of c82caf4 (decision 1) found the earlier fit, a least squares in people by band with the survey's kilometres
held, worse at the sites it was not shown than the model as laid: it took the walks to trains in Melbourne down to a tenth
to answer a few stations' crossings.
"""
import json, os, re
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import spearmanr

from . import counts as Cn
from .trips import BANDS, BAND_KEYS

THIN_DAYS = 60
CLUSTER_M = 250.0
AGE_WEIGHT = 1 / 3          # a count a year older weighs this much less
DEAD_WALK = 10.0            # people an average weekday: a pedestrian counter recording fewer was not counting
FULL_YEARS = 1.0            # a count made within this many years of the newest corrects the week in full
SHED = 'a bike shed counts bicycles parked, not a flow'     # never fitted, never compared (the plan's held-out list)
CHECK = 'Super Tuesday 2017: a check, never shown to the fit'


def held_out(site, city, xy):
    """Why a site is kept out of every fit, chosen before fitting (the task's list), or None. A site near a station the
    model lacks (`near_missing`) is held out after every other reason."""
    src = site.src
    if src == 'casey-pedestrian-hourly': return 'far from a centre: Casey, never shown to the fit'
    if src == 'tfnsw-historic-cycle-counters': return "far from a centre: the State's old cycle counters, never shown to the fit"
    if src == 'tfnsw-bike-shed-usage': return SHED
    if src == 'com-super-tuesday-bike-counts': return CHECK
    if src == 'cos-automatic-hourly-pedestrian-counts' and site.id.endswith(':A002'): return 'one City of Sydney automatic counter, chosen before fitting'
    if src == 'com-transport-activity-counts' and xy[1] < -1700: return "a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting"
    if src == 'dtp-bicycle-volume-speed' and np.hypot(*xy) > 4000: return "far from a centre: the State's counters more than 4 km out, never shown to the fit"
    if getattr(site, 'missing', None): return MISSING_WHY
    return None


MISSING_WHY = 'near a station the model lacks'
SENSOR_M = 100.0        # a sensor's line within this of one of its lines within the reach is held with it (the orchestrator's word on round fifteen)


def near_missing(sites, stations, grid, reach):
    """Mark each site whose point, or any point of its count line, lies within `reach` metres of an entrance of a station
    the model lacks (`stations`: parameters.json's stationsMissing, each {station, reason, entrances: [[lat, lon]]}), so
    that `held_out` holds it out of the fit and the knots (MISSING_WHY), a reason chosen before it standing (the
    orchestrator's word after round fourteen, 10 December 2026: Parkville's, Arden's and Anzac's riders are in the counts
    round them, and the model, which lacks the stations, laid a median of 0.37 of those counts). It is tested as its own
    set and corrects the week as any count. A sensor's line within SENSOR_M of one of its lines within the reach is held
    with it, marked with that line's station (round fifteen, mend 5: Grattan Street's camera at Swanston Street has lines
    at 399.94, 400.05 and 400.22 m); a line of the sensor farther off is another place, judged on its own (the
    orchestrator's word on round fifteen: sensor 10720 counted Grattan Street and, in the same month, a line 1.5 km off).
    Lines are measured between their points and count lines; a line held only with another holds none. Run on the count
    lines as loaded, each by its own point and line, before matching joins lines into sections (hold_sections). Returns
    every site held: [{id, name, mode, station, metres (its own), sensor, heldWith (the line within reach it is held
    with, None for one within reach)}]."""
    ent = [(st['station'], np.array(grid.fwd(lon, lat), float)) for st in stations for lat, lon in st['entrances']]
    if not ent or not sites: return []
    names = [n for n, _ in ent]; P = np.stack([p for _, p in ent])
    dist, near, pts = [], [], []
    for s in sites:
        q = np.array([grid.fwd(s.lon, s.lat)] + [grid.fwd(lo, la) for lo, la in (getattr(s, 'line', None) or [])], float)
        d = np.hypot(q[:, None, 0] - P[None, :, 0], q[:, None, 1] - P[None, :, 1]).min(0)
        k = int(np.argmin(d)); dist.append(float(d[k])); near.append(names[k]); pts.append(q)
    sensor = [getattr(s, 'sensor', None) or s.id for s in sites]
    within = {}                     # each sensor's lines within reach
    for i, q in enumerate(sensor):
        if dist[i] <= reach: within.setdefault(q, []).append(i)
    apart = lambda i, j: float(np.hypot(pts[i][:, None, 0] - pts[j][None, :, 0], pts[i][:, None, 1] - pts[j][None, :, 1]).min())
    out = []
    for i, s in enumerate(sites):
        if dist[i] <= reach: by = None
        else:
            d = [(apart(i, j), j) for j in within.get(sensor[i], [])]
            d = [x for x in d if x[0] <= SENSOR_M]
            if not d: continue
            by = min(d)[1]
        s.missing = near[i if by is None else by]
        out.append({'id': s.id, 'name': s.name, 'mode': s.mode, 'station': s.missing, 'metres': round(dist[i], 1), 'sensor': sensor[i],
                    'heldWith': None if by is None else sites[by].id})
    return out


def hold_sections(sites, held):
    """A section of count lines matched as one site (counts.match: `members`) is held where any of its lines is (`held`,
    near_missing's rows)."""
    by = {r['id']: r['station'] for r in held}
    for s in sites:
        if getattr(s, 'missing', None): continue
        hit = [by[i] for i in (getattr(s, 'members', None) or []) if i in by]
        if hit: s.missing = hit[0]


def dead(site):
    """A pedestrian counter recording fewer than DEAD_WALK people on an average weekday, which was not counting (Casey's
    Cranbourne High Street, 0.46; the next fewest of either city's 360 walking sites is 27). Few riders on a path are
    plausible, and are kept."""
    return site.mode == 'walk' and bool(site.weekday() < DEAD_WALK)


FEW = 'counted on too few days, in part, or not counting'
DOOR = "a count of a doorway, a lift, a barrier, a forecourt or a car park's crossing, not of a street"
SHARED, ACROSS = Cn.SHARED_WHY, Cn.ACROSS_WHY
CROSSING_RIDERS = "riders counted where they cross a street: the street's or the lane's riders, which no crossing carries"
DOOR_WORDS = re.compile(r'\b(lifts?|elevators?|escalators?|barriers?|doors?|doorways?|forecourts?|car\s*park\s+crossings?)\b', re.I)


def kept_out(site):
    """Why a site is out of the fit, the test and the correction alike, or None (the review of c82caf4, findings 4 and 5):
    - FEW: a count line of fewer than THIN_DAYS days, a cross-section counted only in part, or a counter that was not
      counting (`dead`);
    - DOOR: a count of a doorway, a lift, a barrier, a forecourt or a car park's crossing (Swanston Street's lift entrance,
      the Myki barriers at the Flinders Street underpass, Customs House forecourt, 114 Flinders Street's car park
      crossing, which counted 5,348 a weekday where the footpath beside it is the street's), or a count line across a
      station's entrance (Arden Station's): what passes it is a building's people, not a street's;
    - SHARED, ACROSS: set by matching (`counts.shared`, `counts.match`);
    - CROSSING_RIDERS: the City of Melbourne's count lines of riders on a crossing (a median 11% of the walkers on the
      same line, their share in the commuting peaks 0.42 where road lines' riders are 0.47 and the crossings' walkers
      0.35): they are the street's or its lane's riders, counted where the street crosses, and stay out until each is set
      against the riding link that runs through beside the crossing."""
    if getattr(site, 'part', False) or dead(site): return FEW
    if sum(site.days or [0, 0, 0]) < THIN_DAYS and site.src not in ('cos-walking-count-surveys', 'city-of-sydney-bicycle-counts', 'com-super-tuesday-bike-counts', 'tfnsw-historic-cycle-counters'):
        return FEW
    name = getattr(site, 'name', '') or ''
    if DOOR_WORDS.search(name) or (site.src == 'com-transport-activity-counts' and re.search(r'\bstation\b', name, re.I) and re.search(r'\bentrance\b', name, re.I)):
        return DOOR
    if getattr(site, 'kept', None): return site.kept
    if site.mode == 'ride' and getattr(site, 'on', None) == 'crossing' and site.src == 'com-transport-activity-counts': return CROSSING_RIDERS
    return None


APART = 'on the paths walked for their own sake (more than half of its links): tested apart, never in the fit'
ON_PATHS = 0.5      # a count is on the paths when more than half of its links are; half is a tie, and the tie is the street's


def on_paths(sites, paths):
    """The share of each site's links that are paths walked for their own sake (`paths`: leisure.paths' mask). The paths'
    record is by the link, not by the count's name (the review of 8 December 2026): a count named for a park may stand on a
    street beside it, and a count named for a street may stand on a park's path."""
    return np.array([float(np.mean([paths[i] for i, _ in s.links])) if s.links else 0.0 for s in sites])


def sets(sites, xy, city, paths, mode):
    """Each site's part in the test, the same before the loads are laid (the knots of decision 10) and after (fit_mode):
    (why held out or None, thin, apart, in the fit). A walking count on the paths walked for their own sake is the walk for
    its own sake's test, apart from the streets'; riding has no such record."""
    why = np.array([held_out(s, city, p) for s, p in zip(sites, xy)], object)
    few = np.array([thin(s) for s in sites], bool)
    shown = np.array([w is None for w in why], bool) & ~few
    # more than half: a count half on the paths is a street's, as a count named for a street is (the orchestrator's decision on
    # the round at aee8348, 8 December 2026: Elizabeth Street beside Redfern Park, one link of two on a park's path)
    apart = shown & (on_paths(sites, paths) > ON_PATHS) if mode == 'walk' else np.zeros(len(sites), bool)
    return why, few, apart, shown & ~apart


def thin(site):
    """Out of the fit, the test and the correction alike (`kept_out`)."""
    return kept_out(site) is not None


def age_years(site, asof='2026-12'):
    p = (site.period or [None, None])[-1] or site.asof
    if not p: return 0.0
    y, m = (int(x) for x in p[:7].split('-')); Y, M = (int(x) for x in asof.split('-'))
    return max(0.0, (Y - y) + (M - m) / 12)


def strength(site, city, xy, asof):
    """How strongly a count corrects the week (model.py, make_week): nothing where the fit would refuse it (`thin`, a bike
    shed, the check); otherwise its weight in the fit by its age, a third less a year, counted from FULL_YEARS before the
    newest count (`asof`, the inputs' month), and at most one. A site held out of the fit for the test is a count all the
    same, and corrects as any other."""
    if thin(site) or held_out(site, city, xy) in (SHED, CHECK): return 0.0
    return float(min(1.0, (1 - AGE_WEIGHT) ** (age_years(site, asof) - FULL_YEARS)))


def band_hours(b):
    """(day index, hours) of a band: a weekday band's hours, or a Saturday's or Sunday's whole day."""
    if b in BANDS: return 0, np.arange(*BANDS[b])
    return (1 if b == 'saturday' else 2), np.arange(24)


def site_hours(s):
    """A site's counts as (3 days, 24 hours), NaN where nobody counted; a weekend the source does not split stands for both."""
    H = np.vstack([s.wd, s.sa, s.su]).astype(float)
    if s.we is not None:
        for d in (1, 2):
            if not np.isfinite(H[d]).any(): H[d] = s.we
    return H


class Table:
    """Sites of one mode against the components, over the hours each site counted: y (sites, bands) counted, H (sites,
    bands) held, X (sites, bands, fitted components). A band counts where at least two of its hours were counted (twelve of
    a weekend day's); its model is summed over the same hours. Hf and Xf are the same over every hour, for the daily test of
    sites that give only a daily mean."""

    def __init__(self, sites, comps, loads, infos, grid, profiles):
        self.sites = [s for s in sites if s.links]
        self.comps = comps
        fitted = [c for c in comps if not c.fixed]; fixed = [c for c in comps if c.fixed]
        self.fitted, self.fixed = fitted, fixed
        n, B = len(self.sites), len(BAND_KEYS)
        self.hours = np.array([site_hours(s) for s in self.sites]).reshape(n, 3, 24)
        known = np.isfinite(self.hours)
        self.y = np.full((n, B), np.nan); self.known = np.zeros((n, 3, 24), bool)
        for bi, b in enumerate(BAND_KEYS):
            d, hs = band_hours(b); k = known[:, d][:, hs]; need = 2 if b in BANDS else 12
            ok = k.sum(1) >= need
            self.y[ok, bi] = np.nansum(self.hours[:, d][:, hs], 1)[ok]
            self.known[np.ix_(ok, [d], hs)] = k[ok][:, None, :]
        self.daily_count = np.array([float(s.daily['weekday']) if s.daily and s.daily.get('weekday') is not None else np.nan for s in self.sites])
        self.H = np.zeros((n, B)); self.X = np.zeros((n, B, len(fitted)))
        self.Hf = np.zeros((n, B)); self.Xf = np.zeros((n, B, len(fitted)))
        self.Hk = {c.key: (np.zeros((n, B)), np.zeros((n, B))) for c in fixed}      # each held component's part of H and Hf
        idx = [np.array([i for i, w in s.links], np.int64) for s in self.sites]; wt = [np.array([w for i, w in s.links]) for s in self.sites]
        val = lambda L, col: np.array([float((wt[k] * (np.asarray(L[idx[k], 0, col], np.float64) + np.asarray(L[idx[k], 1, col], np.float64))).sum()) for k in range(n)])
        for c in comps:
            L = loads[c.key]; info = infos[c.key]
            for bi, b in enumerate(BAND_KEYS):
                d, hs = band_hours(b); kn = self.known[:, d][:, hs]
                if c.kind == 'stops':
                    v, vf = np.zeros(n), np.zeros(n)
                    for what in ('alight', 'board'):
                        prof = profiles[c.cls][what][d][hs]; tot = prof.sum()
                        sh = (kn * prof[None]).sum(1) / tot if tot > 0 else kn.mean(1)
                        lv = val(L, info['columns'].index(f'{b}.{what}')); v += lv * sh; vf += lv
                else:
                    w = c.hour_weights()[d][hs]; lv = val(L, 0)
                    v = lv * (kn * w[None]).sum(1); vf = lv * w.sum()
                if c.fixed: self.H[:, bi] += v; self.Hf[:, bi] += vf; self.Hk[c.key][0][:, bi] = v; self.Hk[c.key][1][:, bi] = vf
                else: self.X[:, bi, fitted.index(c)] = v; self.Xf[:, bi, fitted.index(c)] = vf
        self.xy = np.array([grid.fwd(s.lon, s.lat) for s in self.sites]).reshape(-1, 2)
        self.age = np.array([age_years(s) for s in self.sites])

    def day(self, Pf):
        """The model's people on an average weekday at each site, every hour of it (Pf, over every hour, by band)."""
        return Pf[:, [BAND_KEYS.index(b) for b in BANDS]].sum(1)

    def weekday(self, P, Pf):
        """The test's weekday pair for each site, (counted, model): over the weekday bands it counted, or its daily mean
        against the model's whole day where it gives only that."""
        wb = [BAND_KEYS.index(b) for b in BANDS]
        has = np.isfinite(self.y[:, wb])
        y = np.where(has.any(1), np.nansum(np.where(has, self.y[:, wb], 0), 1), self.daily_count)
        p = np.where(has.any(1), np.sum(np.where(has, P[:, wb], 0), 1), Pf[:, wb].sum(1))
        return np.where(np.isfinite(y) & (y > 0), y, np.nan), p

    def predict(self, scales, form='sum', logfit=None, full=False):
        H, X = (self.Hf, self.Xf) if full else (self.H, self.X)
        if form == 'sum': return H + np.einsum('nbc,bc->nb', X, scales)
        out = np.full(H.shape, np.nan)
        for bi in range(len(BAND_KEYS)):
            co = logfit[bi]
            if co is None: continue
            out[:, bi] = np.exp(self.design(bi, full) @ co)
        return out

    def design(self, bi, full=False):
        H, X = (self.Hf, self.Xf) if full else (self.H, self.X)
        return np.column_stack([np.ones(len(self.sites)), np.log1p(H[:, bi]), np.log1p(X[:, bi])])


RATIO_LIMIT = 4.0   # a fitted component's scale lies between a quarter and four times its laid level
FORMS = ('laid', 'level', 'fit')       # simplest first
# with the walks about a centre (the orchestrator's decision 9 of 8 December 2026): the model as laid without them, the walks
# between shops at one level without them, the walks about a centre at one scale with the walks between shops folded into
# them, and the two beside each other, each at its own scale; simplest first
CENTRE_FORMS = ('laid', 'level', 'centre', 'beside')
FORM_WORDS = {'laid': 'the model as laid: every component at scale one',
              'level': 'the model as laid, the components the counts may scale taken together at one level',
              'fit': 'each component the counts may scale at its own level',
              'centre': 'the walks about a centre at one scale fitted to the counts, the walks between shops folded into them',
              'beside': 'the walks about a centre beside the walks between shops, each at its own scale'}
WITHOUT = ', without the walks about a centre'


def centre(T):
    """Which of the fitted components is the walks about a centre at the scale the counts set."""
    return np.array([getattr(c, 'key', '').endswith('.centre') for c in T.fitted], bool)


def centre_one(T):
    """Which is the walks about a centre laid at one walk a person present, where the counts do not reach (decision 10)."""
    return np.array([getattr(c, 'part', None) == 'one' for c in T.fitted], bool)


KNOT_Z = 0.6744897501960817      # the standard normal's upper quartile


def centre_knots(sites, grid, city, paths, present, ends):
    """The knots of the walks about a centre's scale (the orchestrator's decision 10 of 8 December 2026), read from the
    walking fit's sites and nothing else: the people present within 800 m (loads.Inputs.present_within) at the least of
    them and at their lower quartile. The scale is the fitted one at or above the quartile, one at or below the least, and
    runs in a straight line against the logarithm of the people present between them (Inputs.centre_share).

    The quartile is a log-normal's, fitted to the logarithms of the people present at the places: exp(mean - KNOT_Z sd),
    the sd of a sample (the orchestrator's round twelve, 10 December 2026). It keeps the knot's meaning, the quieter end
    of the counted evidence, and spans least of the lower quartiles tried over the reviewer's 2,000 resamplings of the
    places (Melbourne 46% of its value, Sydney 36%; the places' plain quartile 87% and 32%): Melbourne's places are sparse
    at the low end. The plain quartile is kept beside it (`placesQuartile`).

    Each place counts once (the orchestrator's round twelve, 10 December 2026): a place is a cell of the trip ends' grid,
    where the people present are read, and the fit's sites in one cell (count lines of one camera, Grattan Street's three
    and Leveson Street's three in Melbourne's) are one value among the knots' values, not one for each site."""
    W = [s for s in sites if s.mode == 'walk' and s.links]
    xy = np.array([grid.fwd(s.lon, s.lat) for s in W]).reshape(-1, 2)
    fitset = sets(W, xy, city, paths, 'walk')[3]
    r = xy[fitset]
    row = np.floor((r[:, 1] - ends.n0) / ends.cell).astype(int); col = np.floor((r[:, 0] - ends.x0) / ends.cell).astype(int)
    ok = (row >= 0) & (row < ends.h) & (col >= 0) & (col < ends.w)
    cells = np.unique(np.column_stack([row[ok], col[ok]]), axis=0).reshape(-1, 2)
    rho = present[cells[:, 0], cells[:, 1]]
    if len(rho) < 3: raise SystemExit('too few places among the walking sites in the fit to read the knots of the walks about a centre from')
    L = np.log(np.maximum(np.asarray(rho, np.float64), 1e-9))
    return {'least': round(float(rho.min()), 1), 'quartile': round(float(np.exp(L.mean() - KNOT_Z * L.std(ddof=1))), 1), 'estimator': 'log-normal',
            'placesQuartile': round(float(np.percentile(rho, 25)), 1), 'sites': int(ok.sum()), 'places': int(len(rho)),
            'median': round(float(np.median(rho)), 1), 'most': round(float(rho.max()), 1)}


def forms(T):
    """The forms tried for a table's mode, simplest first."""
    return CENTRE_FORMS if centre(T).any() else FORMS


def form_words(T, f):
    return FORM_WORDS[f] + (WITHOUT if f in ('laid', 'level') and centre(T).any() else '')


def free(T):
    """The fitted components the counts may scale: all but the walks to and from stops, which stand at their laid level
    (S's alightings and boardings at the street share), outside the survey's budget and not fitted, and the walks about a
    centre laid at one where the counts do not reach (decision 10)."""
    return np.array([c.kind != 'stops' and getattr(c, 'part', None) != 'one' for c in T.fitted], bool)


def spec(T, form):
    """What a form does with each fitted component: 'laid' (scale one: the walks to stops always), 'off' (left out: the
    walks about a centre in the forms without them, the walks between shops when folded into them), or the index of the
    scale fitted for it (components sharing an index share a scale). The walks about a centre laid at one go with the
    walks about a centre: left out in the forms without them, at one in the forms with them."""
    fr, ce, one = free(T), centre(T), centre_one(T); out = []
    k = 0
    for j in range(len(T.fitted)):
        if one[j]: out.append('off' if form in ('laid', 'level') else 'laid'); continue
        if not fr[j]: out.append('laid'); continue
        if form == 'laid': out.append('off' if ce[j] else 'laid')
        elif form == 'level': out.append('off' if ce[j] else 0)
        elif form == 'centre': out.append(0 if ce[j] else 'off')
        elif form in ('fit', 'beside'): out.append(k); k += 1
        else: raise ValueError(form)
    return out


def scales(T, form, x=(1.0,)):
    """Scales (bands, fitted) of a form: the free components as `spec` says, at x (one level, or one each), the same in every
    band: a component's hours are its rhythm's."""
    S = np.ones((len(BAND_KEYS), len(T.fitted))); x = np.ravel(np.asarray(x, float))
    for j, s in enumerate(spec(T, form)):
        if s == 'off': S[:, j] = 0.0
        elif s != 'laid': S[:, j] = x[s] if s < len(x) else x[0]
    return S


# a count where the whole model at a scale of one lays under a fiftieth of what was counted over the weekday is a place the
# model's walkers do not reach (a path joined to nothing, a station missing from the stops, a count matched beside the
# routes, a rule: docs/active-travel/handoff-model.md, "Round eight"); no scale mends that, and in logs its miss pulls every
# scale toward it. It takes no part in the fit of the scale and stays in the left-out score as the miss it is (the
# orchestrator's decision 1 on round eight, 9 December 2026). Judged on the weekday's total, not on a band (the mend of the
# same day: by a band, a count whose quietest hours the model lays little on left the fit, the Harbour Bridge's south end at
# x8.2 under over its weekday, and the list moved with the seed); where a site counted no weekday, on the band it counted most.
NEXT_TO_NOTHING = 50.0


def _judged(T):
    """What far_under judges each site on: (count, the whole model at one, the band's index or -1 for the weekday). The
    weekday's total is the weekday bands it counted (a count of nought is no band counted) against the model over them, or
    its daily mean against the model's whole weekday; with neither, the band it counted most."""
    wb = [BAND_KEYS.index(b) for b in BANDS]; tot = T.H + T.X.sum(2); totf = T.Hf + T.Xf.sum(2)
    ok = np.isfinite(T.y) & (T.y > 0); has = ok[:, wb]
    daily = np.asarray(getattr(T, 'daily_count', None) if getattr(T, 'daily_count', None) is not None else np.full(len(T.y), np.nan), float)
    y = np.where(has.any(1), np.where(has, T.y[:, wb], 0.0).sum(1), np.where(np.isfinite(daily) & (daily > 0), daily, np.nan))
    p = np.where(has.any(1), np.where(has, tot[:, wb], 0.0).sum(1), totf[:, wb].sum(1))
    band = np.full(len(y), -1)
    for k in np.nonzero(~np.isfinite(y) & ok.any(1))[0]:
        b = int(np.argmax(np.where(ok[k], T.y[k], -1.0))); y[k], p[k], band[k] = T.y[k, b], tot[k, b], b
    return y, p, band


def far_under(T):
    """The counts the whole model at a scale of one (every component, held and fitted) lays under 1/NEXT_TO_NOTHING of, over
    the weekday they counted, or in the band they counted most where they counted no weekday (_judged)."""
    y, p, _ = _judged(T); ok = np.isfinite(y)
    return ok & (p * NEXT_TO_NOTHING < np.where(ok, y, 0.0))


def in_scale(T, rows):
    """The sites of `rows` (a mask) that the scale is fitted to: all but those far_under marks."""
    return np.asarray(rows, bool) & ~far_under(T)


def far_under_record(T, rows):
    """Each site of `rows` far_under marks, for the report: its name and source, what it was judged on (the weekday, or the
    band it counted most), the band where the model lays least of its count, the count and the whole model at one there,
    and the same over the weekday it counted (None where it counted no weekday)."""
    tot = T.H + T.X.sum(2); y, p, jb = _judged(T); ok = np.isfinite(T.y) & (T.y > 0); out = []
    for k in np.nonzero(np.asarray(rows, bool) & far_under(T))[0]:
        b = int(np.argmin(np.where(ok[k], tot[k] / np.where(ok[k], T.y[k], 1.0), np.inf)))
        out.append({'name': T.sites[k].name, 'src': T.sites[k].src, 'judgedOn': 'weekday' if jb[k] < 0 else BAND_KEYS[jb[k]],
                    'band': BAND_KEYS[b], 'count': round(float(T.y[k, b]), 1), 'modelAtOne': round(float(tot[k, b]), 1),
                    'weekday': {'count': round(float(y[k])), 'modelAtOne': round(float(p[k]))} if jb[k] < 0 else None})
    return out


def fit_form(T, rows, form):
    """A form's scales from the sites `rows` (indices) but those far_under marks: each band a site counted set against the
    model over the same hours, the miss measured in logs, each site weighing alike whatever bands it counted (less by its
    age), the scales within RATIO_LIMIT of one."""
    sp = spec(T, form); groups = sorted({s for s in sp if not isinstance(s, str)})
    if not groups: return scales(T, form)
    r = np.asarray(rows, np.int64); r = r[~far_under(T)[r]]; y = T.y[r]; ok = np.isfinite(y) & (y > 0); r, y, ok = r[ok.any(1)], y[ok.any(1)], ok[ok.any(1)]
    if len(r) < 3: return scales(T, 'laid')
    one = np.array([s == 'laid' for s in sp], bool)
    base = T.H[r] + T.X[r][:, :, one].sum(2)
    Xf = np.stack([T.X[r][:, :, [j for j, s in enumerate(sp) if s == g]].sum(2) for g in groups], 2)
    w = np.broadcast_to((((1 - AGE_WEIGHT) ** T.age[r]) / np.sqrt(ok.sum(1)))[:, None], y.shape)[ok]
    yy, bb, XX = y[ok], base[ok], Xf[ok]
    lim = np.log(RATIO_LIMIT)
    res = lambda lx: w * (np.log1p(bb + XX @ np.exp(lx)) - np.log1p(yy))
    sol = least_squares(res, np.zeros(XX.shape[1]), bounds=(-lim, lim), xtol=1e-12, ftol=1e-12, gtol=1e-12)
    return scales(T, form, np.exp(np.clip(sol.x, -lim, lim)))


def _at(T, S, k, full=False):
    H, X = (T.Hf, T.Xf) if full else (T.H, T.X)
    return H[k] + np.einsum('bc,bc->b', X[k], S)


def left_out(T, rows, form, at=None):
    """Each site of `rows` (or of `at`, sites never in the fit) predicted by the form fitted on the sites of `rows` but it
    and every site within CLUSTER_M of it: (over its hours, over every hour), each (sites, bands)."""
    P, Pf = np.full(T.y.shape, np.nan), np.full(T.y.shape, np.nan)
    for k in np.nonzero(rows if at is None else at)[0]:
        S = fit_form(T, np.nonzero(training(T.xy, rows, k))[0], form)
        P[k], Pf[k] = _at(T, S, k), _at(T, S, k, True)
    return P, Pf


BOUND_EPS = np.log(1.1)     # a scale within a tenth of its bound (under 1.1 quarters, over four divided by 1.1) stands at it: the
                            # orchestrator's round eighteen, 10 December 2026, after bake24 wrote Melbourne's riding by scales 0.1% inside


def at_bound(T, form, S):
    """The fitted components whose scale in S stands at its bound (a quarter or four times its laid level) or within a tenth
    of it (BOUND_EPS): the counts wanted more than the form allows, so the component is not found by them (the orchestrator's
    decision on the round at aee8348, 8 December 2026, and its round eighteen). A component left out or folded in, or at its
    laid level by the form, is not fitted."""
    lim = np.log(RATIO_LIMIT)
    return [c.key for j, (c, s) in enumerate(zip(T.fitted, spec(T, form)))
            if not isinstance(s, str) and abs(np.log(max(float(S[0, j]), 1e-12))) >= lim - BOUND_EPS]


def beats(a, b):
    """A form beats another at the sites left out if more of them come within two and its misses in logs are smaller."""
    return a.get('withinTwo', 0) > b.get('withinTwo', 0) and a.get('rmsLog', np.inf) < b.get('rmsLog', np.inf)


def choose(sc, bound=None):
    """The form written: the most elaborate that beats every simpler one at the sites left out with their neighbours; the
    model as laid if none does. sc: {form: scores}, simplest first. A form any of whose scales stands at its bound (`bound`:
    {form: [components at it]}) is not written, and the others are compared without it."""
    bound = bound or {}
    order = [f for f in sc if not bound.get(f)]; best = order[0] if order else 'laid'
    for i, f in enumerate(order[1:], 1):
        if all(beats(sc[f], sc[g]) for g in order[:i]): best = f
    return best


def guesses(T, y, rows, apart=None):
    """Three yardsticks beside the model, each predicting a site from the sites of `rows` more than CLUSTER_M from it (a
    site not of `rows`, from all of them, but a site tested `apart`, which leaves its neighbours out as the fit's do): the
    flat guess (`baseline`); a line in logs on distance from the centre; and each source's level with that line's slope (a
    source with no site to learn from takes the line). {name: (sites,)}."""
    xy = np.asarray(T.xy, float); km = np.hypot(xy[:, 0], xy[:, 1]) / 1000.0
    near = rows if apart is None else (rows | apart)
    src = np.array([s.src for s in T.sites], object); ly = np.log(np.where(np.isfinite(y) & (y > 0), y, np.nan))
    out = {'flat': baseline(y, xy, rows, apart), 'distance': np.full(len(y), np.nan), 'sourceDistance': np.full(len(y), np.nan)}
    for k in range(len(y)):
        t = (training(xy, rows, k) if near[k] else rows) & np.isfinite(ly)
        if t.sum() < 3: continue
        A = np.column_stack([np.ones(int(t.sum())), km[t]]); co = np.linalg.lstsq(A, ly[t], rcond=None)[0]
        out['distance'][k] = np.exp(co[0] + co[1] * km[k])
        us = sorted(set(src[t])); D = np.column_stack([(src[t] == u).astype(float) for u in us] + [km[t]])
        cs = np.linalg.lstsq(D, ly[t], rcond=None)[0]
        out['sourceDistance'][k] = np.exp((cs[us.index(src[k])] if src[k] in us else co[0]) + cs[-1] * km[k])
    return out


def training(xy, rows, k, R=CLUSTER_M):
    """The sites of `rows` a fit that predicts site k may learn from: every one more than R from it."""
    return rows & (np.hypot(xy[:, 0] - xy[k, 0], xy[:, 1] - xy[k, 1]) > R)


def baseline(y, xy, rows, apart=None):
    """What knowing nothing but the other counts gives: for a site of `rows` (or tested `apart`), the median (in logs) of
    the counts of the sites of `rows` more than CLUSTER_M from it; for any other site, the median of all of `rows`."""
    ly = np.log(np.where(np.isfinite(y) & (y > 0), y, np.nan)); out = np.full(len(y), np.nan)
    allm = np.exp(np.nanmedian(ly[rows])) if np.isfinite(ly[rows]).any() else np.nan
    near = rows if apart is None else (rows | apart)
    for k in range(len(y)):
        if near[k]:
            t = training(xy, rows, k)
            out[k] = np.exp(np.nanmedian(ly[t])) if np.isfinite(ly[t]).any() else np.nan
        else: out[k] = allm
    return out


def scores(y, p):
    """Share within a factor of two and three of the counts that have a value, R2 of logs, the median of model over count,
    the root mean square of the misses in logs as the fit measures them (log of model plus one over count plus one, so a
    site where the model lays nobody is a miss of the log of its count), and Spearman's rank."""
    ok = np.isfinite(y) & (y > 0) & np.isfinite(p)
    if not ok.any(): return {'sites': 0}
    r = np.maximum(p[ok], 1e-9) / y[ok]; f = np.maximum(r, 1 / r)
    ly, lp = np.log(y[ok]), np.log(np.maximum(p[ok], 1e-9))
    r2 = 1 - ((ly - lp) ** 2).sum() / max(((ly - ly.mean()) ** 2).sum(), 1e-9)
    rank = float(spearmanr(p[ok], y[ok])[0]) if ok.sum() > 2 else float('nan')
    return {'sites': int(ok.sum()), 'withinTwo': int((f <= 2).sum()), 'withinThree': int((f <= 3).sum()), 'r2log': round(float(r2), 3),
            'medianRatio': round(float(np.exp(np.median(np.log(r)))), 3), 'rmsLog': round(float(np.sqrt(np.mean((np.log1p(np.maximum(p[ok], 0)) - np.log1p(y[ok])) ** 2))), 4),
            'rank': round(rank, 3) if np.isfinite(rank) else None}


VOLUME_BANDS = (300, 1000, 3000, 10000, 30000, 1e12)   # people an average weekday: the bands of volume the test is given in


def by_volume(y, p, v):
    """The test by band of volume: under, sites, within two, within three, over-stated. A site's band is v, the people on
    an average weekday the page will show on its busiest link: what the page knows of a link, and looks its record up by.
    Within two sets the count y against the model p over the hours the site counted. A site where the model lays nobody
    (v or p nought) is in the lowest band, a miss (the review of c82caf4: such sites were in no band, 20 of Melbourne
    riding's 159, every one a miss)."""
    out = []; lo = 0
    for u in VOLUME_BANDS:
        ok = np.isfinite(y) & (y > 0) & np.isfinite(p) & np.isfinite(v) & ((v > lo) | (lo == 0)) & (v <= u)
        if ok.any():
            f = np.maximum(p[ok] / y[ok], y[ok] / np.maximum(p[ok], 1e-9))
            out.append({'under': int(u) if u < 1e12 else None, 'sites': int(ok.sum()), 'withinTwo': int((f <= 2).sum()), 'withinThree': int((f <= 3).sum()),
                        'overstated': int((p[ok] > y[ok]).sum())})
        lo = u
    return out
