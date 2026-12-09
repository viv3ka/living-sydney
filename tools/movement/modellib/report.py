"""What the hand-over shows of a run (docs/ACTIVE_TRAVEL_PLAN.md, workstream M, "Done when"): the busiest places, each
council area's walking trips against its survey, the Harbour Bridge against the State's counter, and a map of where the
model is worst at the counted sites."""
import json, os
import numpy as np
from scipy.spatial import cKDTree

from . import network as N, components as Cm


def busiest(net, idx, people, sites, stops, grid, k=10, apart=150.0):
    """The k busiest places: links by weekday people, each at least `apart` metres from one already taken, named by the
    nearest counted site or stop within 200 m."""
    o = np.argsort(-people); taken = []; out = []
    sxy = np.array([grid.fwd(s.lon, s.lat) for s in sites]) if sites else np.zeros((0, 2))
    skd = cKDTree(sxy) if len(sxy) else None; tkd = cKDTree(stops.xy)
    for j in o:
        i = idx[j]; p = net.mid[i].astype(float)
        if any(np.hypot(*(p - q)) < apart for q in taken): continue
        taken.append(p)
        name = None
        if skd is not None:
            d, a = skd.query(p)
            if d <= 200: name = f'{sites[a].name} ({d:.0f} m)'
        if name is None:
            d, a = tkd.query(p)
            if d <= 300: name = f'near {stops.name[a]} ({d:.0f} m)'
        lon, lat = grid.inv(p[0], p[1])
        out.append({'link': net.ref(i), 'kind': N.KINDS[net.kind[i]], 'people': round(float(people[j])), 'east': round(float(p[0])), 'north': round(float(p[1])),
                    'lat': round(float(lat), 5), 'lon': round(float(lon), 5), 'near': name})
        if len(out) >= k: break
    return out


HOMES = ('survey', 'walk_home')        # the held components laid from homes: each council's residents' trips


def councils(inp, comps, scales=None, form=None, infos=None):
    """Each council's walking trips by its residents on a weekday, the model's against the survey's (trips a person times the
    residents counted in the cells it holds). `model` is the components held to the survey and laid from homes, at their
    origins; `withFitted` adds, where the sum form was kept, the other walking trips: those laid from jobs and from the places
    visitors go at their laid level, and the walks between shops at their scales over a weekday (not the walks to and from
    stops, which the surveys count as legs of a trip by train, tram or bus). The log form's fitted terms are not trips, so
    there it is left out. The walks about a centre are counted where they start, as balanced (loads.balance), at their
    scale; `withoutCentre` is the same without them, so that the two can be set side by side.

    For the held components `model` against `survey` is an identity, not a test: they are laid from each cell's residents at
    the survey's trips a resident (`components.py`), so each council's ratio is one but for the cells the run's box cuts and
    the survey's rates by council against the rate the cells were given. Only `withFitted` can tell the fit from the survey."""
    from .trips import BAND_KEYS, BANDS
    rates, default = Cm.survey_rates(inp.city, 'walk', inp.root)
    res = inp.ends.a('residents'); cidx = inp.cidx; nc = len(inp.codes) + 1
    where = np.where(cidx >= 0, cidx, len(inp.codes)).ravel()
    model = np.zeros(nc); extra = np.zeros(nc); centre = np.zeros(nc)
    fitted = [c for c in comps if not c.fixed]
    for c in comps:
        if c.mode != 'walk': continue
        if c.fixed and c.origin in HOMES: model += np.bincount(where, weights=inp.origin_mass(c).ravel(), minlength=nc)
        elif c.fixed: extra += np.bincount(where, weights=inp.origin_mass(c).ravel(), minlength=nc)
        elif scales is not None and form == 'sum' and c.kind != 'stops':
            j = [f.key for f in fitted].index(c.key)
            mult = sum(scales[bi, j] * c.band_share(b) for bi, b in enumerate(BAND_KEYS) if b in BANDS)
            if getattr(c, 'balanced', False):
                by = ((infos or {}).get(c.key) or {}).get('balance', {}).get('sentByCouncil') or {}
                centre += mult * np.array([by.get(str(code), 0.0) for code in inp.codes] + [0.0])
            else: extra += mult * np.bincount(where, weights=inp.origin_mass(c).ravel(), minlength=nc)
    pop = np.bincount(where, weights=res.ravel(), minlength=nc)
    out = []
    for i, code in enumerate(inp.codes):
        if code not in rates or pop[i] < 1000: continue
        survey = rates[code][0] * pop[i]
        out.append({'code': code, 'name': str(inp.cnames[i]), 'residents': round(float(pop[i])), 'survey': round(float(survey)), 'model': round(float(model[i])),
                    'ratio': round(float(model[i] / survey), 3) if survey > 0 else None,
                    'withFitted': round(float(model[i] + extra[i] + centre[i])) if form == 'sum' else None,
                    'ratioWithFitted': round(float((model[i] + extra[i] + centre[i]) / survey), 3) if form == 'sum' and survey > 0 else None,
                    **({'withoutCentre': round(float(model[i] + extra[i])), 'ratioWithoutCentre': round(float((model[i] + extra[i]) / survey), 3) if survey > 0 else None}
                       if form == 'sum' and centre.any() else {}),
                    'basis': rates[code][1]})
    return out


def survey_km(inp, mode):
    """Kilometres a resident travels on a weekday by the mode, the survey's: walking with the walks to and from public
    transport (VISTA's walkLegs and tripLengths in Melbourne; the HTS's walk and walkLeg in Sydney), riding VISTA's."""
    V = Cm.vista(inp.root)
    if mode == 'ride':
        return V['all']['weekday']['bicycle']['perPerson'] * V['tripLengths']['bicycle']['byPurpose']['all']['meanKm'], "VISTA, bicycle trips a person times their mean length" + (", borrowed" if inp.city != 'melbourne' else '')
    if inp.city == 'melbourne':
        L = V['walkLegs']['weekday']
        return V['all']['weekday']['walk']['perPerson'] * (L['walkKm'] + L['legKm']) / L['walkTrips'], "VISTA, walking trips a person times the km walked a walking trip, legs to and from public transport included"
    T = Cm.totals(inp.city, inp.root)
    g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]; t = g['years'][y]['trips']
    return t['walk']['perPerson'] * t['walk']['km'] + t['walkLeg']['perPerson'] * t['walkLeg']['km'], f"Household Travel Survey {y}, Greater Sydney: walks and walking legs a person times their mean length"


def survey_km_bands(inp, mode):
    """The survey's kilometres by the mode in each band for the residents of the run: a weekday's by VISTA's hours for the
    mode, a Saturday's and a Sunday's each the survey's weekend day (VISTA's against its weekday where the city's survey
    has no weekend)."""
    from .trips import BAND_KEYS, BANDS
    V = Cm.vista(inp.root)
    per, _ = survey_km(inp, mode)
    m = 'walk' if mode == 'walk' else 'bicycle'
    if m == 'walk':
        L = V['walkLegs']; wd = V['all']['weekday']['walk']['perPerson'] * (L['weekday']['walkKm'] + L['weekday']['legKm']) / L['weekday']['walkTrips']
        we = V['all']['weekend']['walk']['perPerson'] * (L['weekend']['walkKm'] + L['weekend']['legKm']) / L['weekend']['walkTrips']
    else:
        wd = V['all']['weekday']['bicycle']['perPerson']; we = V['all']['weekend']['bicycle']['perPerson']
    weekend = per * we / wd
    R = float(np.where(inp.inner, inp.ends.a('residents'), 0).sum())
    sh = np.asarray(V['rhythms'][m]['weekday.all']['shares'], float); sh = sh / sh.sum()
    return np.array([per * R * sh[slice(*BANDS[b])].sum() if b in BANDS else weekend * R for b in BAND_KEYS])


def person_km(inp, net, idx, people, mode, before=None):
    """The week's kilometres walked (or ridden) on a weekday, people times the length of each link, against the survey's
    kilometres a resident times the residents of the run: for the city and for each council (on the links whose middle lies
    in it). before: {form: people (n,)} before the correction, to set beside it."""
    per, basis = survey_km(inp, mode)
    res = inp.ends.a('residents')
    R = float(np.where(inp.inner, res, 0).sum())
    L = net.length[idx].astype(np.float64) / 1000
    out = {'surveyKmAResident': round(float(per), 4), 'basis': basis, 'residents': round(R), 'surveyKm': round(per * R),
           'modelKm': round(float((people * L).sum())), 'ratio': round(float((people * L).sum() / max(per * R, 1)), 3)}
    if before:
        out['beforeCorrection'] = {f: {'modelKm': round(float((p * L).sum())), 'ratio': round(float((p * L).sum() / max(per * R, 1)), 3)} for f, p in before.items()}
    E = inp.ends
    r = np.clip(((net.mid[idx, 1] - E.n0) // E.cell).astype(int), 0, E.h - 1); c = np.clip(((net.mid[idx, 0] - E.x0) // E.cell).astype(int), 0, E.w - 1)
    ci = inp.cidx[r, c]; nc = len(inp.codes)
    km = np.bincount(np.where(ci >= 0, ci, nc), weights=people * L, minlength=nc + 1)
    pop = np.bincount(np.where(inp.cidx >= 0, inp.cidx, nc).ravel(), weights=np.where(inp.inner, res, 0).ravel(), minlength=nc + 1)
    rates, default = Cm.survey_rates(inp.city, 'walk', inp.root) if mode == 'walk' else ({}, None)
    walk_rate = (default[0] if default else None)
    out['councils'] = []
    for i, code in enumerate(inp.codes):
        if pop[i] < 1000: continue
        # the council's own rate of walking where the survey gives one, at the city's km a trip
        f = (rates[code][0] / walk_rate) if (mode == 'walk' and code in rates and walk_rate) else 1.0
        sk = per * f * pop[i]
        out['councils'].append({'code': code, 'name': str(inp.cnames[i]), 'residents': round(float(pop[i])), 'surveyKm': round(float(sk)), 'modelKm': round(float(km[i])),
                                'ratio': round(float(km[i] / sk), 3) if sk > 0 else None})
    return out


HARBOUR_BRIDGE = (-33.8523, 151.2108)


def harbour_bridge(net, grid, week_people, mode):
    """The busiest link of the mode on the Harbour Bridge's deck (links marked bridge within 300 m of mid-span)."""
    x, y = grid.fwd(HARBOUR_BRIDGE[1], HARBOUR_BRIDGE[0])
    near = np.nonzero((np.hypot(net.mid[:, 0] - x, net.mid[:, 1] - y) < 300) & ((net.flags & N.BRIDGE) > 0) & (net.walk if mode == 'walk' else net.ride))[0]
    if not len(near): return None
    v = np.array([week_people.get(int(i), 0.0) for i in near])
    j = int(np.argmax(v))
    return {'link': net.ref(near[j]), 'kind': N.KINDS[net.kind[near[j]]], 'people': round(float(v[j])), 'links': int(len(near)), '_i': int(near[j])}


def svg_map(path, net, sites, xy, ratio, title, labels=15):
    """A map of the counted sites coloured by the model over the count (left out), on the network faint behind; the worst
    labelled. Written as SVG, which any browser opens."""
    ok = np.isfinite(ratio)
    if not ok.any(): return
    x0, y0 = xy[ok].min(0) - 800; x1, y1 = xy[ok].max(0) + 800
    W = 1000; s = W / (x1 - x0); H = int((y1 - y0) * s) + 60
    X = lambda e: (e - x0) * s; Y = lambda n: (y1 - n) * s + 40
    inb = (net.mid[:, 0] > x0) & (net.mid[:, 0] < x1) & (net.mid[:, 1] > y0) & (net.mid[:, 1] < y1)
    if max(x1 - x0, y1 - y0) > 15000: inb &= (net.kind == N.K['street']) & (net.beside >= 0) & (net.beside <= 3); step = 1     # a whole city: main roads
    else: inb &= (net.kind == N.K['street']); step = 2
    lines = []
    for i in np.nonzero(inb)[0][::step]:
        L = net.line(i)
        lines.append('<polyline points="' + ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in L) + '"/>')
    def col(r):
        t = np.clip(np.log2(r) / 3, -1, 1)          # a factor of eight at either end
        if t >= 0: return f'rgb({int(255)},{int(255 * (1 - t))},{int(255 * (1 - t))})'
        return f'rgb({int(255 * (1 + t))},{int(255 * (1 + t))},255)'
    dots = []; lab = []
    order = np.argsort(-np.abs(np.log(np.where(ok, ratio, 1))))
    for j in np.nonzero(ok)[0]:
        dots.append(f'<circle cx="{X(xy[j, 0]):.1f}" cy="{Y(xy[j, 1]):.1f}" r="5" fill="{col(ratio[j])}" stroke="#222" stroke-width="0.6"><title>{_esc(sites[j].name)}: model {ratio[j]:.2f} x count</title></circle>')
    for j in order[:labels]:
        if not ok[j]: continue
        lab.append(f'<text x="{X(xy[j, 0]) + 7:.1f}" y="{Y(xy[j, 1]) + 3:.1f}">{_esc(sites[j].name[:48])} ({ratio[j]:.2f}x)</text>')
    legend = ('<g font-size="11"><text x="10" y="16">' + _esc(title) + '</text>'
              + ''.join(f'<circle cx="{15 + 78 * i}" cy="30" r="5" fill="{col(r)}" stroke="#222" stroke-width="0.6"/><text x="{23 + 78 * i}" y="34">{lab_}</text>'
                        for i, (r, lab_) in enumerate([(1 / 8, '1/8 or less'), (1 / 3, '1/3'), (1 / 2, '1/2'), (1, 'right'), (2, '2x'), (3, '3x'), (8, '8x or more')])) + '</g>')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">'
                f'<rect width="100%" height="100%" fill="white"/><g fill="none" stroke="#ccc" stroke-width="0.5">{"".join(lines)}</g>{"".join(dots)}'
                f'<g font-size="9" fill="#111">{"".join(lab)}</g>{legend}</svg>')


def _esc(t): return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
