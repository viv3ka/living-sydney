"""The scales, fitted to the counts, and the test (docs/ACTIVE_TRAVEL_PLAN.md, workstream M, steps 2 and 3).

For each band of the day (five on a weekday, a Saturday and a Sunday whole) the people a site counted are set against the
model at its links:

    count[site, band] = held[site, band] + sum over fitted components  scale[component, band] * X[site, band, component]

held is what the components held to the survey put there (their scale is one); X is a fitted component's load at the site
times the share of its day in the band (stops: its alightings and boardings of the band). Two forms are fitted:

- `sum`, the plan's: the scales by non-negative least squares, each site weighted by one over the square root of its count
  (so that a busy site does not outweigh every quiet one) and by its age (a count a year older weighs a third less);
- `log`, Sevtsuk, Basu and Chancey's: log(count) = a + sum b log(1 + X), the held components as one more term.

Both are tested the same way: each site left out in turn with every site within 250 m of it (`training`), so that no
neighbour vouches for it, and the form whose left-out predictions come within a factor of two more often is kept. Sites
chosen before any fitting stay out of every fit and are scored apart (`held_out`); daily-only sites give level, never rhythm;
sites counted on fewer than 60 days are out of both. Every score carries a baseline beside it (`baseline`: the other sites'
median count, left out the same way) and the rank correlation of model and count (Spearman's).
"""
import json, os, re
import numpy as np
from scipy.optimize import nnls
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
    """Why a site is kept out of every fit, chosen before fitting (the task's list), or None."""
    src = site.src
    if src == 'casey-pedestrian-hourly': return 'far from a centre: Casey, never shown to the fit'
    if src == 'tfnsw-historic-cycle-counters': return "far from a centre: the State's old cycle counters, never shown to the fit"
    if src == 'tfnsw-bike-shed-usage': return SHED
    if src == 'com-super-tuesday-bike-counts': return CHECK
    if src == 'cos-automatic-hourly-pedestrian-counts' and site.id.endswith(':A002'): return 'one City of Sydney automatic counter, chosen before fitting'
    if src == 'com-transport-activity-counts' and xy[1] < -1700: return "a block of the City of Melbourne's count lines (Kings Domain and St Kilda Road), chosen before fitting"
    if src == 'dtp-bicycle-volume-speed' and np.hypot(*xy) > 4000: return "far from a centre: the State's counters more than 4 km out, never shown to the fit"
    return None


def dead(site):
    """A pedestrian counter recording fewer than DEAD_WALK people on an average weekday, which was not counting (Casey's
    Cranbourne High Street, 0.46; the next fewest of either city's 360 walking sites is 27). Few riders on a path are
    plausible, and are kept."""
    return site.mode == 'walk' and bool(site.weekday() < DEAD_WALK)


FEW = 'counted on too few days, in part, or not counting'
DOOR = 'a count of a doorway, a lift, a barrier or a forecourt, not of a street'
SHARED, ACROSS = Cn.SHARED_WHY, Cn.ACROSS_WHY
CROSSING_RIDERS = "riders counted where they cross a street: the street's or the lane's riders, which no crossing carries"
DOOR_WORDS = re.compile(r'\b(lifts?|elevators?|escalators?|barriers?|doors?|doorways?|forecourts?)\b', re.I)


def kept_out(site):
    """Why a site is out of the fit, the test and the correction alike, or None (the review of c82caf4, findings 4 and 5):
    - FEW: a count line of fewer than THIN_DAYS days, a cross-section counted only in part, or a counter that was not
      counting (`dead`);
    - DOOR: a count of a doorway, a lift, a barrier or a forecourt (Swanston Street's lift entrance, the Myki barriers at
      the Flinders Street underpass, Customs House forecourt), or a count line across a station's entrance (Arden
      Station's): what passes it is a building's people, not a street's;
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
                if c.fixed: self.H[:, bi] += v; self.Hf[:, bi] += vf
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


def fit_sum(T, rows, bi):
    """Scales of one band by non-negative least squares on the sites `rows` (indices)."""
    r = np.asarray(rows); y = T.y[r, bi]; r = r[np.isfinite(y) & (y > 0)]
    if len(r) < 3: return np.zeros(T.X.shape[2])
    w = 1 / np.sqrt(np.maximum(T.y[r, bi], 50.0)) * (1 - AGE_WEIGHT) ** T.age[r]
    A = T.X[r, bi] * w[:, None]; b = (T.y[r, bi] - T.H[r, bi]) * w
    if getattr(T, 'Kt', None) is not None:
        # the survey's kilometres as a constraint: the fitted components lay over the city what the survey's walkers (or
        # riders) travel less what the held components lay, weighted so that the sites cannot buy more than a percent of it
        W = KM_WEIGHT * float(np.sqrt((b ** 2).sum())) / max(T.Kt[bi], 1.0)
        A = np.vstack([A, T.K[bi] * W]); b = np.append(b, T.Kt[bi] * W)
    s, _ = nnls(A, b, maxiter=5000); return s


def fit_log(T, rows, bi):
    """Coefficients of one band's regression in logs on the sites `rows` (indices)."""
    r = np.asarray(rows); y = T.y[r, bi]; ok = np.isfinite(y) & (y > 0); r = r[ok]
    if len(r) < T.X.shape[2] + 3: return None
    w = (1 - AGE_WEIGHT) ** T.age[r]
    A = T.design(bi)[r] * w[:, None]; b = np.log(T.y[r, bi]) * w
    co, *_ = np.linalg.lstsq(A, b, rcond=None); return co


KM_WEIGHT = 100.0   # the survey's kilometres against the sites: a hundred times their whole weighted count
MIN_SITES = 8     # a band fitted on fewer sites than this borrows the other city's scales for it (the plan's step 2)


def fit_all(T, rows, borrow=None):
    """Scales (bands, fitted) by the sum form, and coefficients by band for the log form, on the rows given (bool mask).
    borrow: {band index: (sum scales, log coefficients)} for a band with fewer than MIN_SITES counted sites."""
    S = np.zeros((len(BAND_KEYS), T.X.shape[2])); LG = []
    for bi in range(len(BAND_KEYS)):
        r = np.nonzero(rows)[0]; n = int((np.isfinite(T.y[r, bi]) & (T.y[r, bi] > 0)).sum())
        if borrow is not None and bi in borrow and n < MIN_SITES:
            S[bi] = borrow[bi][0]; LG.append(borrow[bi][1])
            if getattr(T, 'Kt', None) is not None and float(S[bi] @ T.K[bi]) > 0:
                S[bi] *= T.Kt[bi] / float(S[bi] @ T.K[bi])     # the other city's mix of components, this city's survey total
            continue
        S[bi] = fit_sum(T, r, bi); LG.append(fit_log(T, r, bi))
    return S, LG


def sparse_bands(T, rows):
    """The bands with fewer than MIN_SITES counted sites among `rows`."""
    r = np.nonzero(rows)[0]
    return [bi for bi in range(len(BAND_KEYS)) if int((np.isfinite(T.y[r, bi]) & (T.y[r, bi] > 0)).sum()) < MIN_SITES]


def training(xy, rows, k, R=CLUSTER_M):
    """The sites of `rows` a fit that predicts site k may learn from: every one more than R from it."""
    return rows & (np.hypot(xy[:, 0] - xy[k, 0], xy[:, 1] - xy[k, 1]) > R)


def left_out(T, rows, borrow=None):
    """Predictions for each site of `rows` from a fit that left it out with every site within CLUSTER_M of it: {form: (over
    its hours, over every hour)}, each (sites, bands)."""
    out = {f: (np.full(T.y.shape, np.nan), np.full(T.y.shape, np.nan)) for f in ('sum', 'log')}
    for k in np.nonzero(rows)[0]:
        S, LG = fit_all(T, training(T.xy, rows, k), borrow)
        for f, args in (('sum', (S,)), ('log', (None, 'log', LG))):
            out[f][0][k] = T.predict(*args)[k]; out[f][1][k] = T.predict(*args, full=True)[k]
    return out


def baseline(y, xy, rows):
    """What knowing nothing but the other counts gives: for a site of `rows`, the median (in logs) of the counts of the
    sites of `rows` more than CLUSTER_M from it; for any other site, the median of all of `rows`."""
    ly = np.log(np.where(np.isfinite(y) & (y > 0), y, np.nan)); out = np.full(len(y), np.nan)
    allm = np.exp(np.nanmedian(ly[rows])) if np.isfinite(ly[rows]).any() else np.nan
    for k in range(len(y)):
        if rows[k]:
            t = training(xy, rows, k)
            out[k] = np.exp(np.nanmedian(ly[t])) if np.isfinite(ly[t]).any() else np.nan
        else: out[k] = allm
    return out


def scores(y, p):
    """Share within a factor of two and three of the counts that have a value, and R2 of logs."""
    ok = np.isfinite(y) & (y > 0) & np.isfinite(p)
    if not ok.any(): return {'sites': 0}
    r = np.maximum(p[ok], 1e-9) / y[ok]; f = np.maximum(r, 1 / r)
    ly, lp = np.log(y[ok]), np.log(np.maximum(p[ok], 1e-9))
    r2 = 1 - ((ly - lp) ** 2).sum() / max(((ly - ly.mean()) ** 2).sum(), 1e-9)
    rank = float(spearmanr(p[ok], y[ok])[0]) if ok.sum() > 2 else float('nan')
    return {'sites': int(ok.sum()), 'withinTwo': int((f <= 2).sum()), 'withinThree': int((f <= 3).sum()), 'r2log': round(float(r2), 3),
            'medianRatio': round(float(np.exp(np.median(np.log(r)))), 3), 'rank': round(rank, 3) if np.isfinite(rank) else None}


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
