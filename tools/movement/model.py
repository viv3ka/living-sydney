"""The typical week of people on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, workstream M; docs/active-travel/handoff-model.md).

    python tools/movement/model.py CITY [--city-dir DIR] [--box] [--stage loads|fit|week|write|all] [--procs N] [--parameters] [--seed S]

Reads the baked city's p tiles (web/public/CITY/city by default), G's trip ends and S's stops (.geo/CITY/movement), C's
counts and the surveys' totals (shared/movement/CITY), lays every component's trips on the network (cached), fits the scales
to the counts and tests them, makes each link's week, and with --stage write (or all) replaces the `w` and `r` sections of
every p tile, writes movement.json beside them and names it in meta.json. --box runs the centre only (the counters' box),
for development: it never writes tiles. --seed draws every route afresh (loads.draws): its loads, decays, fit and report are
its own, named for it where the seed is not the first.
"""
import argparse, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np

from modellib import network as N, components as Cm, loads as Ld, counts as Cn, fit as F, week as W, assign as A, legs as Lg, ways as Wy, leisure as Le
from modellib import platforms as Pf
from modellib.trips import BAND_KEYS, BANDS


def centre_box(city, inp_grid, margin=1500, net_margin=5000):
    """The counters' box: every walking counter of the centre with a margin (origins), and the network round it."""
    sites, _ = Cn.load(city)
    keep = [s for s in sites if s.mode == 'walk' and s.src in ('com-pedestrian-hourly', 'cos-walking-count-surveys', 'cos-automatic-hourly-pedestrian-counts')]
    xy = np.array([inp_grid.fwd(s.lon, s.lat) for s in keep])
    x0, y0 = xy.min(0) - margin; x1, y1 = xy.max(0) + margin
    box = tuple(int(v) for v in (np.floor((x0 - net_margin) / 1000), np.floor((y0 - net_margin) / 1000), np.floor((x1 + net_margin) / 1000), np.floor((y1 + net_margin) / 1000)))
    return (float(x0), float(y0), float(x1), float(y1)), box


def run_loads(inp, comps, calib):
    loads, infos = {}, {}
    for c in comps:
        beta = calib.get(c.key, c.beta)
        loads[c.key], infos[c.key] = Ld.load(inp, c, beta=beta)
    return loads, infos


def calibrations(inp, comps, root=N.ROOT):
    """Decays found so that each component's trips have the survey's or the published lengths: the walks to and from stops, and
    the trips of the components held to the survey (and riding's to shops and for recreation). Each is cached by the inputs
    it rests on (a riding decay by the riding graph's rule as well), so that a change to riding leaves walking's decays be."""
    P = Cm.parameters(root)
    T = Lg.targets(inp, P, root) if any(c.kind == 'stops' for c in comps) else {}
    out = {}
    for c in comps:
        if not calibrated(c): continue       # its key would read its mass: the walks about a centre's rests on the stops' decays
        held = T.get(c.cls) if c.kind == 'stops' else None
        key = [inp.stamp(), Ld.inputs_key(inp, c.mode), c.describe(), P.get('reach'), Ld.mass_key(inp, c), Ld.draws(inp, c)] + ([list(held), 'c5'] if held else ['c4'])     # a stops decay by its target
        key += Ld.joins_key(inp, c) if c.kind == 'stops' else []        # a rail stop's own doors (round nineteen, item 1)
        path = os.path.join(N.work_dir(inp.city, root), f'calibration-{c.key}-' + N.digest(*key) + '.json')
        if os.path.exists(path):
            with open(path) as f: out |= json.load(f)
            continue
        one = calibrate(inp, c, P, root, T)
        with open(path, 'w') as f: json.dump(one, f, indent=1)
        out |= one
    return out


def calibrated(c):
    """Whether a component's decay is found (calibrate): the walks to and from stops, and the trips the surveys measure from
    the cells (but walking for its own sake)."""
    return c.kind == 'stops' or (c.kind == 'cells' and c.origin in ('survey', 'from_work') and not c.stroll)


def calibrate(inp, c, P, root, T=None):
    """One component's decay: {key: beta, key.how: what it was held to and the tries}, or {} if it is not calibrated. A stops
    component's walks are held to the mean walk of its kind in the city's survey (legs.targets)."""
    if c.kind == 'stops':
        target, basis = (T or Lg.targets(inp, P, root))[c.cls]
        b, tries = Ld.calibrate_stops(inp, c, target, 'mean')
        return {c.key: b, c.key + '.how': {'target': target, 'what': 'mean', 'tries': tries, 'basis': basis}}
    if calibrated(c):      # the trips the surveys measure: their mean length is the survey's
        # (walking for its own sake goes to the nearest paths and takes the rest of the length on from them: loads.stroll)
        target, basis = Cm.trip_length(inp.city, c, root)
        if target is None: return {}
        b, tries = Ld.calibrate_cells(inp, c, target)
        return {c.key: b, c.key + '.how': {'target': round(target), 'what': 'mean', 'tries': tries, 'basis': basis}}
    return {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('city'); ap.add_argument('--city-dir'); ap.add_argument('--box', action='store_true')
    ap.add_argument('--stage', default='fit', choices=('loads', 'fit', 'week', 'write', 'all'))
    ap.add_argument('--procs', type=int, default=10); ap.add_argument('--mode', default='walk,ride')
    ap.add_argument('--parameters', action='store_true', help="write the stops' decays and the model's choices into shared/movement/parameters.json")
    ap.add_argument('--seed', type=int, default=Ld.SEED, help='the seed every route is drawn from (loads.draws)')
    ap.add_argument('--ends-at-doors', action=argparse.BooleanOptionalAction, default=True,
                    help="the joins rule (modellib/doors.py): a walk's ends join where people come out; on unless --no-ends-at-doors (every bake runs with it)")
    ap.add_argument('--count-lines', metavar='KINDS,METRES', help="a variant of the count lines' rule (counts.LINES, any,1.5), held for scoring: 'any' walking kind or only the 'record''s, and the stretch at each end, e.g. record,3")
    ap.add_argument('--refit-classes', metavar='REASON', help="fit the week's classes afresh on this bake and keep them (shared/movement/CITY/classes.json); the reason goes into the file")
    a = ap.parse_args()
    lines = None
    if a.count_lines:
        k, m = a.count_lines.split(','); lines = {'kinds': k, 'stretch': float(m)}
    run(a.city, a.city_dir, a.box, a.stage, a.procs, a.mode.split(','), a.parameters, a.seed, ends_at_doors=a.ends_at_doors, refit=a.refit_classes, count_lines=lines)


def run(city, city_dir=None, box_only=False, stage='all', procs=10, modes=('walk', 'ride'), parameters=False, seed=Ld.SEED, ends_at_doors=True, refit=None, count_lines=None):
    if parameters and seed not in PARAMETER_SEEDS:
        raise SystemExit(f'parameters.json records the bakes of the first two seeds ({PARAMETER_SEEDS[0]} and {PARAMETER_SEEDS[1]})')
    if parameters and seed == PARAMETER_SEEDS[0] and stage != 'fit':      # round fourteen, mend 3: its words would judge its own figure
        raise SystemExit(f'seed {PARAMETER_SEEDS[0]} with --parameters only fits (--stage fit); write it again without --parameters once seed '
                         f'{PARAMETER_SEEDS[1]} with --parameters has judged the kept figure, then seed {PARAMETER_SEEDS[1]} again without '
                         f"--parameters, so that both pages' kilometres take the pair's")
    lines = Cn.line_rule(count_lines)
    if lines != Cn.line_rule() and (parameters or stage in ('write', 'all')):
        raise SystemExit("a variant of the count lines' rule is held for scoring: it writes nothing")
    if refit is not None and (not str(refit).strip() or box_only or set(modes) != {'walk', 'ride'} or stage not in ('week', 'write', 'all')):
        raise SystemExit('a refit of the kept classes says why, and runs both modes to the week on the whole city')
    if stage in ('write', 'all') and not box_only and set(modes) != {'walk', 'ride'}:
        raise SystemExit('a write replaces w and r together, their classes numbered as one list: run both modes')
    if parameters or stage in ('write', 'all'):   # round eighteen, item 1: a run that writes stops on a parameters file the contract refuses
        from modellib import params as Pm
        Pm.check_contract(Pm.path_of(N.ROOT), 'shared/movement/parameters.json, which this run writes into,')       # with validate.ts (round nineteen)
    key = pair_key(city, ends_at_doors)          # round sixteen, item 3: read before anything the run reads, the key of what it reads
    from modellib.trips import Ends
    from modellib import report as R
    t0 = time.time()
    E = Ends(city)
    inner, box = centre_box(city, E.grid) if box_only else (None, None)
    inp = Ld.Inputs(city, box=box, inner=inner, city_path=city_dir, procs=procs, seed=seed, **({'ends_at_doors': True} if ends_at_doors else {}))
    inp._pair_key = {'network': inp.net.version, 'city': inp.net.bake} | key
    if parameters and seed != Ld.SEED:          # the second seed completes the first's: its own figure must be recorded
        from modellib import params as Pm
        s1 = Pm.figure_seeds(city, getattr(inp, 'root', None) or N.ROOT).get(str(Ld.SEED)) or {}
        if {k: s1.get(k) for k in figure_bake(inp, city)} != figure_bake(inp, city):
            raise SystemExit(f"parameters.json holds no figure of the first seed on {pair_words(figure_bake(inp, city))}: run seed {Ld.SEED} with --parameters first")
        written = Pm.pair_written(city, getattr(inp, 'root', None) or N.ROOT)       # round fifteen, mend 4: a pair is closed once written
        if written:
            raise SystemExit(f"the pair is written (seed{'s' * (len(written) > 1)} {' and '.join(map(str, written))}): to judge again, run both seeds "
                             f"afresh, seed {Ld.SEED} with --parameters --stage fit, then seed {PARAMETER_SEEDS[1]} with --parameters")
    N.log(f'{city}: {len(inp.net.id):,} links, network {inp.net.version} (city {inp.net.bake})' + (f', box {box}' if box else ''))
    comps = [c for c in Cm.components(city) if c.mode in modes]
    calib = calibrations(inp, comps)
    if 'walk' in modes:     # the people the stops set down are present where their walks from the stop end (round sixteen, item 1)
        inp.stop_walks = {c.cls: (c, calib[c.key]) for c in comps if c.kind == 'stops' and c.mode == 'walk'}
    # the sites first: the walks about a centre's scale reaches as far as the fit's sites do (decision 10), and its knots
    # are read from them before any load is laid
    sites, _ = Cn.load(city)
    from modellib import params as Pm
    stations, reach = Pm.stations_missing(city, getattr(inp, 'root', None) or N.ROOT)     # held out of the fit and the knots
    held = F.near_missing(sites, stations, E.grid, reach) if stations else []          # each count line by its own point, a sensor whole
    ways = Wy.section_ways(city, [x['way'] for s in sites if s.sections for x in s.sections['sections']], getattr(inp, 'root', None) or N.ROOT)
    sites = Cn.match(inp.net, sites, E.grid, graphs={m: inp.graph(m) for m in modes}, streets=Wy.load(city, sites, E.grid, inp.root), lines=lines, ways=ways)
    Cn.sections_or_stop(city, sites, getattr(inp, 'root', None) or N.ROOT)    # a section's way missing stops the run
    F.hold_sections(sites, held)
    missing = {'reach': reach, 'sensorWithin': F.SENSOR_M, 'stations': [s['station'] for s in stations], 'sites': held} if stations else None
    sites = Cn.shared(sites, skip=lambda s: F.kept_out(s) is not None)      # two halves of a path summed; other sharers kept out
    if any(c.part for c in comps):          # first from the rules' paths, again from the walked set once the loads are laid
        inp.centre_knots = F.centre_knots(sites, E.grid, city, inp.leisure()[0], inp.present_within(), inp.ends)
        N.log(f"{city}: the walks about a centre at the fitted scale where {inp.centre_knots['quartile']:,.0f} or more people are present within 800 m "
              f"(the log-normal lower quartile of the {inp.centre_knots.get('places')} places of the {inp.centre_knots['sites']} fit sites'), at one where {inp.centre_knots['least']:,.0f} or fewer (the least)")
    loads, infos = run_loads(inp, comps, calib)
    if 'walk' in modes:
        loads, infos = walked_and_knots(inp, comps, calib, loads, infos,
                                        lambda P: F.centre_knots(sites, E.grid, city, P, inp.present_within(), inp.ends))
    if parameters and not box_only and seed == Ld.SEED:          # the decays and the choices are the first seed's
        from modellib import params as Pm
        N.log(f'{city}: wrote into parameters.json the decays {Pm.record(city, calib, root=getattr(inp, "root", None) or N.ROOT, strolls={c.key: infos[c.key].get("legs") or {} for c in comps if c.stroll}, centre={'shopVisits': inp.shop_visits(), 'eatPlaces': inp.eat_places()[1], 'knots': getattr(inp, 'centre_knots', None)} if any(c.balanced for c in comps) else None, ends_at_doors=getattr(inp, 'ends_at_doors', False))}')
    if stage == 'loads': return
    tag = ('box-' if box_only else '') + inp.net.version + seed_tag(seed)
    wd = N.work_dir(city)
    marked = bool(inp.net.pushed.any())          # where riders walk their bicycles: the bake's marks, else the model's rule
    gaps = {'by': 'bake' if marked else 'model', 'links': int(A.gaps(inp.net).sum())}
    N.log(f'{city}: riders walk their bicycles on {gaps["links"]:,} links, ' + ('those the bake marks' if marked else 'found by the model\'s rule (the bake marks none)'))
    rep = {'city': city, 'version': inp.net.version, 'bake': inp.net.bake, 'box': box, 'pushGaps': gaps, 'components': [c.describe() | {'load': {k: infos[c.key].get(k) for k in LOAD_KEYS}} for c in comps],
           'calibration': calib, 'centreKnots': getattr(inp, 'centre_knots', None), 'setDown': getattr(inp, 'set_down_rec', None), 'countLines': lines, 'stationsMissing': missing, 'modes': {},
           'draws': {'seed': inp.seed, 'scheme': A.SCHEME, 'joins': A.JOINS, 'k': {g: k for g, k in sorted(inp.k.items())}, 'others': 1} | ({'ends': inp.joins_rule()} if 'walk' in modes and getattr(inp, 'ends_at_doors', False) else {})}
    if 'walk' in modes:
        rep['pathsWalked'] = inp.paths_rec
        rep['paidSides'] = A.paid_record(inp.net, inp.graph('walk') if (inp.net.walk & inp.net.paid).any() else None)        # item 5: what the walking graph leaves out
        N.log(f"{city}: inside stations' fare gates, {rep['paidSides']['links']:,} walking links ({rep['paidSides']['km']} km) left out of every walk, "
              f"{rep['paidSides']['inside']:,} nodes only they meet; {rep['paidSides']['cutOff']:,} nodes ({rep['paidSides']['cutOffKm']} km) cut off by them")
    if any(c.indoor for c in comps):
        from modellib import malls as Ml
        rep['malls'] = Ml.record(city, inp.root)
        N.log(f"{city}: shops under one roof: {rep['malls']['roofs']:,} roofs, {rep['malls']['roofsWithACell']:,} holding a cell's middle, in "
              f"{rep['malls']['centres']:,} centres ({rep['malls']['outlines']:,} outlines, {rep['malls']['buildings']:,} of them buildings)")
    fits = {}; under = {}; pending = {}
    for mode in modes:
        T, S, lo, fitset, why, thin, chosen, forms = fit_mode(city, mode, comps, loads, infos, inp, sites, E)
        fc = fit_councils(inp, T.xy[F.in_scale(T, fitset)])
        form, LG = 'sum', [None] * len(BAND_KEYS)          # the week is laid from scales (the chosen form's)
        um = unmatched_counts(sites, mode, city, E.grid)
        rows, unseen, pu, every = test_table(T, lo, form, fitset, why, thin, S, LG, um)
        carried = carried_over(city, mode, T, comps, seed)
        fits[mode] = (T, S, LG, form, fitset, why, thin, unseen, pu, lo, um)
        if parameters and not box_only:         # the model under each count, recorded for the pair (round fourteen, mend 2)
            under[mode] = list(zip([s.id for s in T.sites], site_day_one(T, [c for c in comps if c.mode == mode], loads, infos, S, inp.profiles()).tolist()))
        if T.apart.any():
            ya, pa = T.weekday(*T.lo_apart); unseen = np.where(T.apart, ya, unseen); pu = np.where(T.apart, pa, pu)
        rep['modes'][mode] = {'form': chosen, 'formWords': F.form_words(T, chosen), 'forms': forms, 'test': rows, 'testAll': every, 'carried': carried,
                              'apart': forms.get('apart'), 'fitCouncils': fc,
                              'scales': {c.key: dict(zip(BAND_KEYS, np.round(S[:, i], 5).tolist())) for i, c in enumerate(T.fitted)},
                              'sites': {'matched': len(T.sites), 'fit': int(fitset.sum()), 'apart': int(T.apart.sum()), 'heldOut': int(sum(w is not None for w in why)), 'thin': int(thin.sum()),
                                        'underAFiftieth': len(forms['underAFiftieth']), 'keptOut': kept_out_list(T.sites)}, 'bandsBy': 'model',
                              'unmatched': Cn.unmatched([s for s in sites if s.mode == mode]), 'keptSections': Cn.kept_look([s for s in sites if s.mode == mode])}
        if mode == 'walk': rep['modes'][mode]['nearTheHalf'] = near_the_half(T, inp, fitset, T.apart)
        rate = centre_rate(forms, infos.get('walk.centre') or {})
        if mode == 'walk' and rate: rep['modes'][mode]['centreRate'], pending['figure'] = sentence_figure(city, rate, inp, parameters and not box_only, record=False)
        if mode == 'walk' and rate and stage != 'fit' and rep['modes'][mode]['centreRate']['written'] is None:
            raise SystemExit(f"the words take the kept figure, and {city} has none: run seed {PARAMETER_SEEDS[0]} with --parameters --stage fit, "
                             f"then seed {PARAMETER_SEEDS[1]} with --parameters")
        ks = rep['modes'][mode]['keptSections']
        for k in ks['wayNotFound']: print(f"{mode}: a kept section's way is not in the bake's extract: {k['name'][:50]} (way {k['way']})")
        for k in ks['nearAnother']: print(f"{mode}: a kept section's point lies within {ks['within']} m of another walking link: {k['name'][:50]} (way {k['way']}: " + ', '.join(f"{o['link']} {o['metres']} m{' along the way' if o['alongTheWay'] else ''}" for o in k['others']) + ')')
        for u in rep['modes'][mode]['unmatched']: print(f"{mode}: matched to no link: {u['name'][:60]} ({u['src']}; " + (u['why'] if u.get('why') else f"nearest {u['metres']} m") + ')')
        print(f'{mode}: wrote {F.form_words(T, chosen)}; test:')
        for r in rows + [every]: print(f"   {r['set'][:70]:70s} {r.get('sites', 0):4d} sites, within 2x {r.get('withinTwo', 0)}, 3x {r.get('withinThree', 0)}; "
                                       f"baseline {r.get('baseline', {}).get('withinTwo')}, {r.get('baseline', {}).get('withinThree')}; rank {r.get('rank')}")
        ratio = np.where(np.isfinite(unseen), pu / unseen, np.nan)
        # every site the fit was not shown, worst first: what the hand-over names and the map labels
        kn = np.array(N.KINDS, object); sites_out = []
        Z = np.zeros((len(BAND_KEYS), len(T.fitted))); held = T.weekday(T.predict(Z), T.predict(Z, full=True))[1]
        one = {}
        for j, c in enumerate(T.fitted):
            E1 = Z.copy(); E1[:, j] = 1.0; one[c.key] = T.weekday(T.predict(E1), T.predict(E1, full=True))[1] - held
        heldby = {key: T.weekday(*hk)[1] for key, hk in T.Hk.items()}
        on_paths = sites_on_paths(T, inp, mode)
        for k in np.argsort(-np.abs(np.log(np.clip(np.where(np.isfinite(ratio), ratio, 1.0), 1e-3, None))), kind='stable'):
            if not np.isfinite(ratio[k]): continue
            s = T.sites[k]
            sites_out.append({'name': s.name, 'src': s.src, 'on': s.on, 'set': 'left out' if fitset[k] else ('apart' if T.apart[k] else why[k]), 'count': round(float(unseen[k])),
                              'model': round(float(pu[k])), 'ratio': round(float(ratio[k]), 3), 'east': round(float(T.xy[k, 0])), 'north': round(float(T.xy[k, 1])),
                              'links': [str(kn[inp.net.kind[i]]) for i, w in s.links][:6], 'beside': [int(inp.net.beside[i]) for i, w in s.links][:6], 'dist': round(float(getattr(s, 'dist', -1)), 1),
                              'held': round(float(held[k])), 'heldBy': {c: round(float(v[k])) for c, v in heldby.items()},
                              'atScaleOne': {c: round(float(v[k])) for c, v in one.items()}, 'onPaths': round(float(on_paths[k]), 2)})
        rep['modes'][mode]['unseen'] = sites_out
        R.svg_map(os.path.join(wd, f'worst-{mode}-{tag}.svg'), inp.net, T.sites, T.xy, ratio,
                  f'{city}, {mode}: the model over the count at each site it was not shown (left out with its neighbours, or held out)')
        near = np.hypot(T.xy[:, 0], T.xy[:, 1]) < 4000
        if near.sum() < near.size:
            R.svg_map(os.path.join(wd, f'worst-{mode}-centre-{tag}.svg'), inp.net, T.sites, T.xy, np.where(near, ratio, np.nan),
                      f'{city} within 4 km of the centre, {mode}: the model over the count at each site it was not shown')
    from modellib import params as Pm
    root = getattr(inp, 'root', None) or N.ROOT
    # a seed's records after its fit, the figure and the pulls together; the second seed's only where the first seed's model
    # under the counts was recorded for this bake and these very counts (round fifteen, mend 4: else it judged and moved the
    # kept figure, then stopped for want of the pulls' pair)
    if under and inp.seed != Ld.SEED:
        for m, rows in sorted(under.items()):
            if not Pm.under_seed(city, Ld.SEED, figure_bake(inp, city), m, [i for i, _ in rows], root):
                raise SystemExit(f"parameters.json holds no {m} model under these counts from seed {Ld.SEED} on {pair_words(figure_bake(inp, city))}, "
                                 f"and seed {inp.seed} records its figure and its pulls together or neither: run seed {Ld.SEED} with --parameters "
                                 f"--stage fit, then seed {PARAMETER_SEEDS[1]} with --parameters")
    if pending.get('figure'): pending['figure']()
    if under: Pm.record_under(city, inp.seed, under, figure_bake(inp, city), root, first=Ld.SEED)
    with open(os.path.join(wd, f'fit-{tag}.json'), 'w') as f:
        json.dump({m: {'form': rep['modes'][m]['form'], 'scales': rep['modes'][m]['scales']} for m in modes}, f, indent=1)
    if stage == 'fit':
        _save(wd, tag, rep); return rep
    # every count's pull from the first two seeds' model under it, so that the seeds written take the same pulls
    pairs = {m: Pm.under_pair(city, figure_bake(inp, city), m, [s.id for s in fits[m][0].sites], root) for m in modes}
    if stage in ('write', 'all') and not box_only and any(p is None for p in pairs.values()):
        raise SystemExit(f"a write takes each count's pull from the first two seeds' model under it, and parameters.json holds no pair on "
                         f"{pair_words(figure_bake(inp, city))}: run seed {PARAMETER_SEEDS[0]} with --parameters "
                         f"--stage fit, then seed {PARAMETER_SEEDS[1]} with --parameters")
    sources = Sources(city); classes = [None]; weeks = {}; waiting = {}; befores = {}; baked = {}; refitted = {}
    paths_src = sources.paths(city, rep['modes']['walk'].get('apart')) if 'walk' in fits else None
    shares = scooter_shares()
    for mode in modes:
        T, S, LG, form, fitset, why, thin, unseen, pu, lo, um = fits[mode]
        out, idx_all, cls, summary, vol, lab, before, waiting[mode] = make_week(city, mode, comps, loads, infos, inp, T, S, LG, form, why, sources, len(classes) - 1,
                                                                              paths_src if mode == 'walk' else None, refit=refit, under=pairs[mode])
        first = len(classes)
        for c, kinds in cls:
            if mode == 'ride' and kinds is not None: c['scooter'], c['scooterBasis'] = class_scooter(kinds, city, shares)     # a kept class has its own
            classes.append(c)
        if refit: refitted[mode] = summary.pop('_kept') | {'classes': classes[first:]}
        weeks[mode] = (idx_all, out)
        rep['modes'][mode]['week'] = summary; befores[mode] = before; baked[mode] = summary.pop('_baked')
        # the test again, each site in the band of what the page will show on its busiest link with its count withheld
        rows, _, _, every = test_table(T, lo, form, fitset, why, thin, S, LG, um, v_page=summary.pop('_vPage'))
        rep['modes'][mode]['test'], rep['modes'][mode]['testAll'] = rows, every; rep['modes'][mode]['bandsBy'] = 'page'
    if refit:           # the classes kept from now on (week.KEPT): every later bake gives each link the nearest of them
        W.save_kept(city, {'fittedOn': {'network': inp.net.version, 'city': inp.net.bake, 'seed': inp.seed,
                                        'written': os.path.basename(os.path.normpath(city_dir)) if city_dir else None},
                           'reason': str(refit)} | refitted, root=getattr(inp, 'root', None) or N.ROOT)
        N.log(f"{city}: kept the classes fitted on this bake ({W.kept_path(city, getattr(inp, 'root', None) or N.ROOT)})")
    added = place_own(weeks, classes, waiting, {m: rep['modes'][m]['week'] for m in weeks})
    N.log(f'{city}: {added} classes of their own for counted sites; {len(classes) - 1} classes in all')
    from modellib import observed as Ob
    for mode in modes:        # mend 3's measure (9 December 2026): each observed site as written; the rule is unchanged
        seen_ = rep['modes'][mode]['week'].pop('_seen', None)
        if seen_ is not None: rep['modes'][mode]['week']['observedSites'] = Ob.observed_measure(observed_rows(fits[mode][0], seen_, weeks[mode][1], classes))
    for mode in modes:
        T = fits[mode][0]; idx_all, out = weeks[mode]; before = befores.pop(mode)
        people = 2 ** (out[:, 0] / 14) - 1
        # the summary as written
        wk, kept = rep['modes'][mode]['week'], ~baked[mode]
        wk['clustered'] = wk['classes']; wk['classes'] = int(len(np.unique(np.r_[out[kept, 1], [0] * bool((~kept).any())])))
        wk['peopleWeekday'] = float(people[kept].sum())
        for c_ in rep['modes'][mode]['week']['countOnly']: print(f"{mode}: {c_['why']} at {c_['name'][:60]} ({c_['modelAtScaleOne']:g}); its links carry its count, {c_['count']}")
        rep['modes'][mode]['km'] = R.person_km(inp, inp.net, idx_all, people, mode, before)
        alone = before[fits[mode][3]]; del before          # the kept form's people a weekday before any count corrects them
        rep['modes'][mode]['busiest'] = R.busiest(inp.net, idx_all, people, [s for s in T.sites], inp.stops, E.grid)
        if city == 'sydney':
            hb = R.harbour_bridge(inp.net, E.grid, dict(zip(idx_all.tolist(), people.tolist())), mode)
            if hb:      # the year's average day as well, the State's figures being a year's over 365
                row = int(np.searchsorted(idx_all, hb.pop('_i')))
                lv = (classes[int(out[row, 1])] or {}).get('level') or {'saturday': 1.0, 'sunday': 1.0}
                week = (5 + lv['saturday'] + lv['sunday']) / 7
                hb['averageDay'] = round(hb['people'] * week)
                hb['state'] = ({'figure': 1464, 'what': 'cycleway, average day of 2019 (TfNSW permanent counter; research-sydney.md)'} if mode == 'ride' else
                               {'figure': round(1.3e6 / 365), 'what': 'walkway: "1.3 million pedestrians" a year (TfNSW page; research-sydney.md), over 365 days'})
                # the model alone beside what the page shows, each against the State's (the review of c82caf4, finding 8)
                hb['modelAlone'] = {'weekday': round(float(alone[row])), 'averageDay': round(float(alone[row]) * week)}
                hb['ofState'] = {'shown': round(hb['averageDay'] / hb['state']['figure'], 2), 'modelAlone': round(hb['modelAlone']['averageDay'] / hb['state']['figure'], 2)}
                hb['what'] = ('people and averageDay: the week as written, which the page shows, corrected by the counts near the bridge; modelAlone: the '
                              'model before any count corrects it; both average days by the written class\'s weekend levels')
            del alone
            rep['modes'][mode]['harbourBridge'] = hb
    if 'walk' in fits: rep['councils'] = R.councils(inp, comps, fits['walk'][1], fits['walk'][3], infos)
    if 'walk' in rep['modes'] and (rep['modes']['walk'].get('km') or {}).get('ratio') is not None:       # the kilometres' words (round twenty-one, item 2)
        rep['modes']['walk']['km'] |= km_pair(city, inp, rep['modes']['walk']['km']['ratio'])
    movement = {'asof': inputs_asof(city), 'volume': {'per': 14}, 'sources': sources.list, 'classes': classes,
                'fit': {m: fit_json(rep['modes'][m], city) if m in rep['modes'] else {} for m in ('walk', 'ride')}}
    # every figure a visitor reads is one the report bears, as the thing the words name (the review of e749ea1)
    figures_or_stop(city, rep, movement, infos, inp, box, lambda: _save(wd, tag, rep))
    with open(os.path.join(wd, f'movement-{tag}.json'), 'w') as f: json.dump(movement, f, separators=(',', ':'))
    np.savez_compressed(os.path.join(wd, f'weeks-{tag}.npz'), **{f'{m}_idx': weeks[m][0] for m in weeks}, **{f'{m}_bytes': weeks[m][1] for m in weeks},
                        **{f'{m}_baked': baked[m] for m in weeks})
    _save(wd, tag, rep)
    if stage in ('write', 'all') and not box_only:
        from modellib import write as Wr
        if 'walk' in rep['modes'] and (rep['modes']['walk'].get('km') or {}).get('ratio') is not None:     # for the seed written after it
            Pm.record_km(city, inp.seed, rep['modes']['walk']['km']['ratio'], figure_bake(inp, city), root)
        Pm.mark_written(city, inp.seed, figure_bake(inp, city), root)       # the pair is closed from here (round fifteen, mend 4)
        net = inp.net; tiles = {}
        for mode, (idx_all, out) in weeks.items():
            sec = 'w' if mode == 'walk' else 'r'
            key = net.tx[idx_all].astype(np.int64) * 100000 + net.ty[idx_all].astype(np.int64)
            o = np.argsort(key, kind='stable'); key = key[o]; cuts = np.nonzero(np.diff(key))[0] + 1
            for st, en in zip(np.r_[0, cuts], np.r_[cuts, len(o)]):
                rows = o[st:en]; i0 = idx_all[rows[0]]; t = tiles.setdefault((int(net.tx[i0]), int(net.ty[i0])), {})
                keep = baked[mode][rows]                       # a path left as baked keeps the bake's week
                if keep.any(): t.setdefault('keep', {})[sec] = net.idx[idx_all[rows[keep]]]
                if (~keep).any(): t[sec] = (net.idx[idx_all[rows[~keep]]], out[rows[~keep]])
        proof = Wr.write(inp.net_path, tiles, movement, procs=procs)
        rep['written'] = proof
        print('written:', json.dumps(proof)[:600])
        _save(wd, tag, rep)
        Wr.require(proof)
    N.log(f'{city}: done in {time.time() - t0:.0f} s')
    return rep


def seed_tag(seed):
    """What names a run's files after the network: nothing for the first seed, '-seedS' for another."""
    return '' if seed == Ld.SEED else f'-seed{seed}'


def _save(wd, tag, rep):
    with open(os.path.join(wd, f'report-{tag}.json'), 'w') as f: json.dump(rep, f, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))


def kept_out_list(sites):
    """The sites kept out of the fit, the test and the correction (fit.kept_out), by why: {why: [names]}."""
    out = {}
    for s in sites:
        w = F.kept_out(s)
        if w: out.setdefault(w, []).append(s.name)
    return out


SURVEY_NAME = {'melbourne': "Victoria's household travel survey", 'sydney': 'the New South Wales Household Travel Survey'}


SMALL = ('nought', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')


def number_words(x, places=1):
    """A number as a visitor reads it (Viveka's rules for the site's words): whole and under ten at the places shown, in
    words; else in figures, to those places."""
    r = round(float(x), places)
    if r == int(r) and 0 <= r < 10: return SMALL[int(r)]
    return f'{r:.{places}f}' if places else f'{int(r):,}'


def km_words(k):
    """The model's walking kilometres against the survey's, as a visitor reads them."""
    r = round(float(k), 1)
    if r == 1: return 'as many kilometres as the survey records'
    if r == 2: return 'twice the kilometres the survey records'
    return f'{number_words(k)} times the kilometres the survey records'


PATHS_WORDS = "The counts on these paths are kept apart from the model's fit, as a test."


def paths_words(city):
    """What a visitor reads of the paths walked for their own sake: only what is so (the orchestrator's decisions on the
    reviews of aee8348 and 5bce7be, 8 December 2026), the page giving the record of the test apart from its numbers. It
    shows on the walked set alone, the links naming the paths' source, and the counts it speaks of are those of that set:
    a count on a park's or the shore's path that is on the way somewhere is in the fit. Nothing of what the walkers there
    are laid from. The same in both cities."""
    return PATHS_WORDS


def fit_councils(inp, xy):
    """The councils the fit's sites lie in, most sites first: [{name, sites}]."""
    v = Ld.at_cells(inp.cidx, xy, inp.ends, -1)
    n = np.bincount(v[v >= 0], minlength=len(inp.codes))
    return [{'name': str(inp.cnames[i]), 'sites': int(n[i])} for i in np.argsort(-n, kind='stable') if n[i] > 0]


def council_words(fc, city):
    """Where the counts are, as a visitor reads it: the council with most sites (the City of X where it bears the city's
    name) and how many others."""
    if not fc: return None
    clean = lambda n: re.sub(r'\s*\((Vic\.|NSW)\)$', '', n)
    first = clean(fc[0]['name']); first = f'the City of {first}' if first.lower() == city.lower() else first
    k = len(fc) - 1
    return first if k == 0 else f"{first} and {number_words(k, 0)} other council{'s' if k > 1 else ''}"


def centre_rate(forms, info):
    """The walks about a centre laid a person present where the counts' scale holds in full (the cells whose people present
    within 800 m are at or above the knots' lower quartile), as the written form lays them: the scale times the walks laid
    there on the network at scale one, over the people present there (loads.load's `rate`); and the walks the balance sends
    a person there, beside it. `forms` as fit_mode returns them ({chosen, forms: {name: {scales}}}). None where the
    written form leaves the centre out."""
    form = (forms.get('forms') or {}).get(forms.get('chosen')) or {}
    s = (form.get('scales') or {}).get('walk.centre'); r = info.get('rate')
    if not s or not r or not r.get('present'): return None
    med = (((forms.get('forms') or {}).get('laid') or {}).get('leftOut') or {}).get('medianRatio')       # "more" or "fewer" than the survey (centre_words)
    return {'walksAPerson': round(s * r['laid'] / r['present'], 3), 'sentAPerson': round(r['sent'] / r['present'], 3), 'scale': s, 'laidMedian': med,
            'cells': r['cells'], 'present': r['present'], 'laidAtOne': r['laid'], 'sentAtOne': r['sent'],
            'what': 'the walks about a centre laid a person present a weekday where the counts\' scale holds in full: the scale times the walks laid '
                    'there on the network (not those made inside a shopping centre), over the people present there; sentAPerson, the walks the balance sends a person there'}


def rate_faults(rate, inp):
    """The rate's cells and people present read a second way (the review of aee8348: a rate taken over every cell would
    read "five for every ten" and pass a check that read the same report): from the grids, the cells inside the city with
    people present whose people present within 800 m are at or above the knots' lower quartile, against the load's record
    (loads.rate_record). Returns the faults."""
    if not rate: return []
    m = np.where(np.asarray(inp.inner, bool), np.asarray(inp.centre_mass(), np.float64), 0.0)
    full = (m > 0) & (np.asarray(inp.present_within(), np.float64) >= float(inp.centre_knots['quartile']))
    cells, present = int(full.sum()), float(m[full].sum())
    out = []
    if cells != int(rate.get('cells', -1)): out.append(f"walk: the rate's cells read {rate.get('cells')} in the load, {cells} from the grids")
    if abs(present - float(rate.get('present') or 0.0)) > 0.05 + 1e-6 * present:
        out.append(f"walk: the rate's people present read {rate.get('present')} in the load, {present:.1f} from the grids")
    return out


def refuse(city, bad, save):
    """Stop the bake on a fault in a sentence, the report saved first for the reading (`save`)."""
    if not bad: return None
    save(); raise SystemExit(f'{city}: a figure in a sentence the report does not bear: {bad}')


def how_faults(modes, movement):
    """Each `how` in movement.json read back from the report (check_how), and walking's sentence present wherever the walks
    about a centre are written: ({where: figures}, [faults])."""
    hows = [(m, movement['fit'][m].get('how')) for m in ('walk', 'ride') if m in modes and m in movement['fit']] + \
           [(s['id'], s['fit'].get('how')) for s in movement['sources'] if s and s.get('fit') and s['fit'].get('how')]
    figs = {k: read_figures(h) for k, h in hows if h}
    bad = [f'{k}: {e}' for k, h in hows if h for e in check_how(modes.get(k) or modes.get('walk') or {}, h)]
    w = modes.get('walk') or {}; t = w.get('forms') or {}
    if (((t.get('forms') or {}).get(t.get('chosen')) or {}).get('scales') or {}).get('walk.centre') and not movement['fit'].get('walk', {}).get('how'):
        bad.append('walk: the walks about a centre are written and their sentence is missing')
    return figs, bad


def rate_words(x):
    """The walks laid a person present, as a visitor reads them, by what a person present is (loads.centre_mass: a job, a
    visit to a shop or a place to eat, an arrival by public transport; the review of aee8348: "for each person" counted one
    commuter three times): 'eight short walks a day about a centre for every ten jobs, visits to shops and places to eat,
    and arrivals by public transport there' under one, 'one short walk … for every job there, every visit to a shop or
    place to eat and every arrival by public transport' at one, '1.7 short walks …' above; rounded to a tenth."""
    r = round(float(x), 1)
    if r < 1:
        k = int(round(r * 10))
        return f"{SMALL[k]} short walk{'' if k == 1 else 's'} a day about a centre for every ten {PRESENT_TEN}"
    return f"{number_words(r)} short walk{'' if r == 1 else 's'} a day about a centre for every {PRESENT_ONE}"


# the sentence's figure is kept (the orchestrator's round eleven, 9 December 2026): Melbourne's bake20 laid 1.469 walks a
# person on seed 1 and 1.448 on seed 2, and the words read 1.5 on one and 1.4 on the other. parameters.json keeps each
# city's figure; a bake writes it unless the figure it finds lies beyond the kept figure's rounding cell (FIGURE_CELL) by
# more than FIGURE_SLACK of the cell. From bake23 (the orchestrator's round thirteen, 10 December 2026) the figure a bake
# finds is the mean of its first two seeds' own figures, each run with --parameters, and only the run that completes the
# two moves the kept figure; until then the first seed's own moved it alone, and two seeds' figures differed by about as
# much as the slack (bake22: Melbourne 1.603 and 1.534)
FIGURE_CELL = 0.1         # the sentence gives the walks a person to a tenth (rate_words)
FIGURE_SLACK = 1 / 3
PARAMETER_SEEDS = (Ld.SEED, Ld.SEED + 1)     # the seeds whose bakes parameters.json records: the decays the first's alone


# The pair's key (the orchestrator's round fifteen, mend 3, 10 December 2026): what the seeds ran, read from the code's and
# the inputs' content, not their text. Round fourteen's digest of model.py's and modellib's bytes changed with a comment, a
# blank line, a docstring or a stray file, and missed the compiled sums, the grid, the tiles' reader, the counts, the kept
# classes, the totals, parameters.json and the city's frame.
CODE_ROOTS = ('movement', 'bake')       # under tools/: the model's modules, and the bake's tiles' reader and codec
C_SOURCES = ('modellib/_accum.c',)      # the draws and sums assign.py compiles and loads
WORDS = ('why', 'src', 'unit', 'note')  # the words of a parameters.json line
PAIR_FILES = ('stations.json', 'counts.json', 'count-sections.json', 'count-lines.json', W.KEPT, 'totals.json', 'visitors.json', 'ends.manifest.json', 'ends.stops.manifest.json')
# The files of shared/movement every city's run reads, whichever city they belong to (round seventeen, mend 2): Melbourne's
# totals.json (VISTA's rhythms and purposes, components.vista) and counts.json (the count lines' share of riders on
# scooters, scooter_shares, which every city's riding classes take)
EVERY_CITY_READS = (('melbourne', 'totals.json'), ('melbourne', 'counts.json'))


def pair_files(city):
    """The files of shared/movement a city's run reads, as (city they belong to, name): its own PAIR_FILES and EVERY_CITY_READS."""
    return sorted({(city, f) for f in PAIR_FILES} | set(EVERY_CITY_READS))


def code_files(here=HERE):
    """The model's code: model.py and every module it imports, at any depth (an import inside a function counts, since a run
    may take it), found under tools/movement and tools/bake, with each package's __init__; and the C the model compiles
    (C_SOURCES). Sorted by path. A file no module imports (a note left in modellib, a test) is not among them."""
    import ast
    roots = [os.path.join(os.path.dirname(here), r) for r in CODE_ROOTS]

    def find(mod):
        for r in roots:
            for f in (os.path.join(r, *mod.split('.')) + '.py', os.path.join(r, *mod.split('.'), '__init__.py')):
                if os.path.isfile(f): return f
        return None
    seen = {}; todo = [('model', os.path.join(here, 'model.py'))]
    while todo:
        name, path = todo.pop()
        if path in seen: continue
        seen[path] = name
        with open(path, encoding='utf-8') as fh: tree = ast.parse(fh.read())
        pkg = name if path.endswith('__init__.py') else name.rpartition('.')[0]
        for n in ast.walk(tree):
            if isinstance(n, ast.Import): mods = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                base = (pkg.split('.')[:len(pkg.split('.')) - (n.level - 1)] if pkg else []) if n.level else []
                b = '.'.join(base + ([n.module] if n.module else []))
                mods = [b] + [f'{b}.{a.name}' if b else a.name for a in n.names]
            else: continue
            for m in mods:
                parts = m.split('.')
                for i in range(1, len(parts) + 1):
                    f = find('.'.join(parts[:i]))
                    if f and f not in seen: todo.append(('.'.join(parts[:i]), f))
    return sorted(list(seen) + [os.path.join(here, c) for c in C_SOURCES if os.path.isfile(os.path.join(here, c))])


def code_text(path, text):
    """A file of the code as the key reads it. A Python module: its syntax tree, without docstrings, and with the words of
    a parameters.json line left out (params.assumed's why and src and its unit and note, a dict's value under WORDS, and a
    module text named *_SRC or *_UNIT), so that a comment, a blank line, a docstring or a line's words change nothing. C:
    without its comments and blank lines, each line's spaces run together."""
    import ast
    if path.endswith('.c'):
        text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S); text = re.sub(r'//[^\n]*', '', text)
        return '\n'.join(' '.join(line.split()) for line in text.splitlines() if line.strip())
    words = lambda v: ast.Constant('words') if isinstance(v, ast.JoinedStr) or (isinstance(v, ast.Constant) and isinstance(v.value, str)) else v

    class Plain(ast.NodeTransformer):
        def generic_visit(self, n):
            body = getattr(n, 'body', None)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body and isinstance(body[0], ast.Expr) \
                    and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                n.body = body[1:] or [ast.Pass()]
            return super().generic_visit(n)

        def visit_Call(self, n):
            self.generic_visit(n)
            f = n.func; name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if name == 'assumed':
                n.args = n.args[:1] + [words(a) for a in n.args[1:]]
                for k in n.keywords:
                    if k.arg in WORDS: k.value = words(k.value)
            return n

        def visit_Dict(self, n):
            self.generic_visit(n)
            n.values = [words(v) if isinstance(k, ast.Constant) and k.value in WORDS else v for k, v in zip(n.keys, n.values)]
            return n

        def visit_Assign(self, n):
            self.generic_visit(n)
            if len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id.endswith(('_SRC', '_UNIT')): n.value = words(n.value)
            return n
    return ast.dump(Plain().visit(ast.parse(text)))


def code_version(here=HERE):
    """The model's code, for the pair of seeds (round fifteen, mend 3): a digest of each of its files (code_files), by its
    path under tools/ and as code_text reads it, and of the Python that reads them (a syntax tree's form is its version's).
    A bake runs from a git archive, which keeps no record of its commit."""
    import hashlib
    h = hashlib.sha256(); h.update(f'python {sys.version_info[0]}.{sys.version_info[1]}'.encode()); tools = os.path.dirname(here)
    for f in code_files(here):
        with open(f, encoding='utf-8') as fh: body = code_text(f, fh.read())
        h.update(os.path.relpath(f, tools).replace(os.sep, '/').encode()); h.update(b'\0'); h.update(body.encode()); h.update(b'\0')
    return 'sha256:' + h.hexdigest()[:12]


def inputs_version(city, root=None):
    """The inputs the pair is read on beside the network (round fifteen, mend 3): the city's frame (shared/cities/CITY.json's
    centre and bounds, from which the cells are laid), the files in shared/movement the run reads, whichever city they belong
    to (pair_files: its own and Melbourne's totals and counts), each by its content (None where it is not there), and parameters.json's
    settings (params.settings), not the records the pair writes. A digest."""
    import hashlib
    from modellib import params as Pm
    root = root or N.ROOT; h = hashlib.sha256()

    def put(name, obj): h.update(name.encode()); h.update(b'\0'); h.update(json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()); h.update(b'\0')

    def read(*p):
        f = os.path.join(root, 'shared', *p)
        if not os.path.exists(f): return None
        with open(f, encoding='utf-8') as fh: return json.load(fh)
    c = read('cities', city + '.json') or {}
    put('frame', {'center': c.get('center'), 'bounds': c.get('bounds')})
    for cc, f in pair_files(city): put(f'{cc}/{f}', read('movement', cc, f))
    put('parameters.json', Pm.settings(root))
    return 'sha256:' + h.hexdigest()[:12]


# The files of .geo a run reads beside the network and the trip ends' folder (round sixteen, item 3): under .geo/CITY the
# bake's OpenStreetMap layers, the city's extract and Overture's water; under .geo/dl the councils' outlines, and for the
# cities whose runs read them (legs.VISTA_CITIES) VISTA's recent waves of trips, the files legs.vista_files lists
GEO_FILES = ('osm/layers.pkl', 'osm/city.osm.pbf', 'overture/water.parquet')
# what of a component's load the report gives: a rail component's stations joined by the 400 m rule, those priced from their
# point and each station's split among its doors (round nineteen, items 1 and 2) among them
LOAD_KEYS = ('origins', 'trips', 'lost', 'unjoined', 'withoutDoors', 'doorsLeftOut', 'fromPoint', 'fromMiddle', 'doorsOnFragments', 'doors', 'meanKm', 'medianM', 'pairs', 'legs', 'balance', 'indoor',
             'indoorCell', 'rate')
DL_FILES = ('ends/LGA_2021_AUST_GDA2020_SHP.zip',)
ENDS_FILES = ('.npy', '.npz', '.csv')       # in .geo/CITY/movement, with grid.json: what Ends and Stops read (trips.py)
_DIGESTS = {}           # a file's content digest, kept for this process by its path, size and times


def file_digest(path):
    """A file's content, as a sha256 digest (None where it is not there, or is a folder: a folder is never read whole, a
    .DS_Store or a note in it being nothing the run reads; round seventeen, mend 1)."""
    import hashlib
    if not os.path.isfile(path): return None
    st = os.stat(path); tag = (path, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino)
    if tag not in _DIGESTS:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
        _DIGESTS[tag] = h.hexdigest()
    return _DIGESTS[tag]


def geo_version(city, root=None):
    """The files of .geo a run reads beside the network (round sixteen, item 3), each by its content: the trip ends' arrays
    and S's stops (grid.json and every .npy, .npz and .csv in .geo/CITY/movement, which Ends and Stops read; their
    manifests hold no hashes), the bake's OpenStreetMap layers, the extract and Overture's water (GEO_FILES), the
    councils' outlines (DL_FILES), the file a station's platforms are read from where it is not among them (platforms.py:
    Melbourne's timetable; round nineteen, item 2), and VISTA's waves of trips where the city's run reads them (round
    seventeen, mend 1: the folder's other files, a .DS_Store or a note, are nothing the run reads). A file not there
    counts as such; the caches
    the run writes (in model/) and the files it does not read are not read. A digest."""
    import hashlib
    root = root or N.ROOT; g = os.path.join(root, '.geo'); mv = os.path.join(g, city, 'movement'); h = hashlib.sha256()
    ends = sorted(f for f in os.listdir(mv) if f == 'grid.json' or f.endswith(ENDS_FILES)) if os.path.isdir(mv) else []
    vista = [f'dl/ends/vista/{os.path.basename(p)}' for p in Lg.vista_files(os.path.join(g, 'dl', 'ends', 'vista'))] if city in Lg.VISTA_CITIES else []
    plat = [f'{city}/{f}' for f in sorted({Pf.FILES[s] for s in [Pf.SOURCES.get(city)] if s} - set(GEO_FILES))]      # a station's platforms (round nineteen)
    for rel in [f'{city}/movement/{f}' for f in ends] + [f'{city}/{f}' for f in GEO_FILES] + [f'dl/{f}' for f in DL_FILES] + vista + plat:
        h.update(rel.encode()); h.update(b'\0'); h.update((file_digest(os.path.join(g, rel)) or 'none').encode()); h.update(b'\0')
    return 'sha256:' + h.hexdigest()[:12]


def environment():
    """What the code runs on (round sixteen, item 3): Python's, NumPy's and SciPy's versions, and the C compiler assign.py
    compiles the draws and sums with (CC, else cc), by the first line of its --version ('no compiler' where it does not
    run: the sums are then numpy's)."""
    import platform, subprocess, scipy
    cc = os.environ.get('CC', 'cc')
    try: v = (subprocess.run([cc, '--version'], capture_output=True, text=True, timeout=60).stdout or '').strip().splitlines()[0].strip()
    except Exception: v = 'no compiler'        # noqa: BLE001
    return f'Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}, {cc}: {v}'


def pair_key(city, ends_at_doors, root=None):
    """The pair's key but the network (figure_bake): the model's code (code_version), its inputs in shared/ (inputs_version)
    and in .geo (geo_version), the environment and the joins rule (round sixteen, item 3: every bake runs with it on)."""
    root = root or N.ROOT
    return {'code': code_version(), 'inputs': inputs_version(city, root), 'geo': geo_version(city, root), 'environment': environment(),
            'endsAtDoors': bool(ends_at_doors)}


def figure_bake(inp, city=None):
    """What a seed's figure and its pulls are recorded with and the pair matched by: the network, the city and pair_key's
    (the code, the inputs, the files of .geo, the environment and the joins rule), read once a run, which run reads first."""
    k = getattr(inp, '_pair_key', None)
    if k is None:
        k = {'network': inp.net.version, 'city': inp.net.bake} | pair_key(city or getattr(inp, 'city', None), getattr(inp, 'ends_at_doors', False),
                                                                           getattr(inp, 'root', None) or N.ROOT)
        try: inp._pair_key = k
        except AttributeError: pass
    return dict(k)


def pair_words(k):
    """The pair's key in a message."""
    return (f"network {k['network']} (city {k['city']}), code {k['code']}, inputs {k['inputs']} and {k.get('geo')} in .geo, "
            f"{k.get('environment')}, the joins rule {'on' if k.get('endsAtDoors') else 'off'}")


def kept_figure(own, kept):
    """The figure the sentence writes, from the bake's own walks a person present (`own`) and the kept figure (`kept`,
    None where there is none): (written, beyond). Beyond where its own lies outside the kept figure's rounding cell by more
    than FIGURE_SLACK of the cell, and then the words take its own figure, to a tenth."""
    if kept is not None and abs(float(own) - float(kept)) <= FIGURE_CELL / 2 + FIGURE_CELL * FIGURE_SLACK + 1e-9: return float(kept), False
    return round(float(own), 1), True


def sentence_figure(city, rate, inp, move, record=True):
    """The walks about a centre's rate (centre_rate) with the figure the sentence writes beside the bake's own: the kept
    figure before this bake (`kept`, parameters.json), the figure the bake finds (`found`: the mean of the first two
    seeds' own figures where both are recorded on this network and city with this code, else this seed's own), whether
    the figure found lies beyond the kept one (`beyondKept`), whether this run judged the kept figure (`judged`) and the
    figure the words take (`written`). With `move` (a bake of the first or second seed run with --parameters) the seed's
    own figure is recorded, with its centre scale and its laid form's median. The clause on where fewer are about is
    judged on the scale beside them (`clauseScale`, to four places): the mean of the first two seeds' centre scales
    where both are recorded for this bake, else this seed's own (round twenty, item 3: the orchestrator's decision on
    the review of bake25, 11 December 2026). "More" or "fewer" people than the survey records is judged on
    `surveyMedian`, the laid form's median ratio at the sites left out, the mean of the first two seeds' where both are
    recorded, else this seed's own (round twenty-one, item 2: the orchestrator's decision on the review of bake26). Only
    the second seed's run with --parameters judges: the kept figure stays unless the mean lies beyond it (kept_figure),
    and what it writes is kept from now on, the mean recorded beside it. Every other run's words take the kept figure,
    None where the city has none (round fourteen, mend 3). With `record` False, the records are left to the caller:
    returns (the rate, a function that makes them, or None without `move`), so that a run records the figure and the
    pulls together (round fifteen, mend 4)."""
    from modellib import params as Pm
    root = getattr(inp, 'root', None) or N.ROOT
    kept = Pm.kept_figure(city, root); own = rate['walksAPerson']; scale = rate.get('scale'); med = rate.get('laidMedian')
    bake = figure_bake(inp, city); seed = int(getattr(inp, 'seed', Ld.SEED))
    seeds = Pm.seeds_with(city, seed, own, bake, root, first=Ld.SEED, scale=scale, median=med) if move else Pm.figure_seeds(city, root)
    match = [seeds[str(q)] for q in PARAMETER_SEEDS if str(q) in seeds and {k: seeds[str(q)].get(k) for k in bake} == bake]
    pair = [float(s['figure']) for s in match]; scales = [s.get('centreScale') for s in match]; meds = [s.get('laidMedian') for s in match]
    two = len(pair) == len(PARAMETER_SEEDS); both = two and all(x is not None for x in scales); bothm = two and all(x is not None for x in meds)
    found = float(np.mean(pair)) if two else float(own)
    judged = bool(move and two)          # only the second seed's run can complete the pair: the first begins it afresh
    figure, beyond = kept_figure(found, kept)
    written = figure if judged else (float(kept) if kept is not None else None)
    out = rate | {'kept': kept, 'found': round(found, 4), 'foundFrom': "the mean of the first two seeds' own figures" if two else "this seed's own figure",
                  'written': written, 'beyondKept': beyond, 'judged': judged,
                  'clauseScale': round(float(np.mean(scales) if both else scale), 4) if both or scale is not None else None,     # to four places, as each seed's is recorded (round twenty-one, item 6)
                  'clauseFrom': "the mean of the first two seeds' centre scales" if both else "this seed's own scale",
                  'surveyMedian': round(float(np.mean(meds)), 4) if bothm else med,          # "more" or "fewer" than the survey (round twenty-one, item 2)
                  'surveyMedianFrom': "the mean of the first two seeds' medians" if bothm else "this seed's own median"}

    def put():
        Pm.record_seed(city, seed, own, bake, root, first=Ld.SEED, scale=scale, median=med)
        if judged:
            Pm.record_figure(city, written, found, bake | {'seeds': list(PARAMETER_SEEDS)}, root)
            N.log(f"{city}: the sentence's figure kept {written} (the mean of the first two seeds' own figures {found:.3f}, the figure kept before {kept})")
        else:
            N.log(f"{city}: recorded seed {seed}'s own figure {own:.3f}; the kept figure ({kept}) moves only on the first two seeds' mean")
    if not record: return out, (put if move else None)
    if move: put()
    return out


# the sentence says the walks about a centre lay fewer (or more) where fewer are about only where the centre's scale is clear
# of one by more than the fit can tell: at or beyond x1.25, or at or under x0.8. The scale's standard error by leaving a site
# out is 13% to 14% in both cities (13.5% in Melbourne, 13.2% in Sydney on seed 1 with the counts under a fiftieth out of
# it: handoff-model.md, "Round eight"); the orchestrator's decision 3 on round eight
CLEAR_OF_ONE = 1.25


def km_ratio(m):
    """The walking kilometres over the survey's that the sentence writes: the pair's (km.sentenceRatio, km_pair) where the
    report gives it, else the run's own (km.ratio)."""
    km = m.get('km') or {}
    return km.get('sentenceRatio', km.get('ratio'))


def km_pair(city, inp, own):
    """The kilometres' words' ratio (`sentenceRatio`, beside `sentenceRatioFrom`): the mean of the first two seeds' walking
    kilometres over the survey's, this run's own (`own`, km.ratio) and the other's as its write recorded it on this bake's
    key (params.record_km), else this run's own. The ratio is made at the write, after both fits, so a bake's chain ends by
    writing seed 2 again from its loads without --parameters: seed 1's write then has seed 2's, seed 2's again seed 1's,
    and both pages take the mean (round twenty-one, item 2: the orchestrator's decision on the review of bake26, 11
    December 2026; Melbourne's seeds found 2.035 and 2.038, and the words turn at 2.05)."""
    from modellib import params as Pm
    root = getattr(inp, 'root', None) or N.ROOT; seed = int(getattr(inp, 'seed', Ld.SEED)); bake = figure_bake(inp, city)
    seeds = Pm.figure_seeds(city, root)
    other = [seeds[str(q)].get('kmRatio') for q in PARAMETER_SEEDS if q != seed and str(q) in seeds and {k: seeds[str(q)].get(k) for k in bake} == bake]
    if seed in PARAMETER_SEEDS and len(other) == len(PARAMETER_SEEDS) - 1 and all(x is not None for x in other):
        return {'sentenceRatio': round(float(np.mean([float(own)] + [float(x) for x in other])), 4), 'sentenceRatioFrom': "the mean of the first two seeds' writes"}
    return {'sentenceRatio': own, 'sentenceRatioFrom': "this seed's own write"}


def centre_words(m, city):
    """What a visitor reads under "How this is known" for walking when the walks about a centre are written: where the
    counts the model is fitted to are, what they find there, the walks the model lays a person present where the counts'
    scale holds in full (centreRate: computed from the loads, the scale times the walks laid over the people present), that
    the rate is assumed where fewer people are about than at any street the model was fitted to, and the whole of the
    model's walking as written against the survey's (km.ratio). Every figure is one check_how reads back from the report
    (the review of e749ea1, 8 December 2026). A person present in a visitor's words: one who comes to a centre to work, to
    shop or eat, or off public transport, counted as jobs, visits and arrivals (rate_words). None where the written form
    leaves the centre out or the report lacks a figure."""
    t = m.get('forms') or {}; f = (t.get('forms') or {}).get(t.get('chosen')) or {}
    s = (f.get('scales') or {}).get('walk.centre'); where = council_words(m.get('fitCouncils'), city)
    c = (m.get('centreRate') or {}).get('clauseScale') or s          # the clause's scale: the seeds' mean, as the figure (round twenty, item 3)
    cr = m.get('centreRate') or {}; x = cr.get('written', cr.get('walksAPerson')); k = km_ratio(m)
    if not s or not where or x is None: return None
    laid = cr['surveyMedian'] if 'surveyMedian' in cr else (((t.get('forms') or {}).get('laid') or {}).get('leftOut') or {}).get('medianRatio')     # the pair's, as the figure (round twenty-one, item 2)
    more = 'more' if laid is None or laid < 1 else 'fewer'
    survey = SURVEY_NAME.get(city, 'the household travel survey')
    shift = f"it lays {'fewer' if c > 1 else 'more'} where fewer are about, and " if c >= CLEAR_OF_ONE - 1e-9 or c <= 1 / CLEAR_OF_ONE + 1e-9 else ''
    a = (f"The model is fitted to walking counted on streets in {where}. Where as many people are about as on most of those "
         f"streets, the counts find {more} people on foot than {survey} records, and the model lays {rate_words(x)}; "
         f"{shift}where fewer are about than on any street it was fitted to, the rate is an assumption.")
    return a + (f" Over the whole city the model walks {km_words(k)}." if k else '')


NUMBER_WORDS = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?|nought|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
                          r"twenty|hundred|thousand|million|half|halves|quarter|third|twice|thrice|double|treble|triple)(?![\w])", re.I)


def _figures(h):
    """({councils, walksAPerson, kmRatio}: the figures `how` names, as numbers; [the numbers left that it does not name])."""
    word = lambda w: float(SMALL.index(w.lower())) if w.lower() in SMALL else float(w.replace(',', ''))
    out, rest = {}, h
    for rx, key, val in ((r'and (\S+) other councils?\b', 'councils', lambda g: int(word(g[0]))),
                         (r'lays (\S+) short walks? a day about a centre for every ten jobs', 'walksAPerson', lambda g: round(word(g[0]) / 10, 1)),
                         (r'lays (\S+) short walks? a day about a centre for every job', 'walksAPerson', lambda g: word(g[0])),
                         (r'as many kilometres as', 'kmRatio', lambda g: 1.0),
                         (r'twice the kilometres', 'kmRatio', lambda g: 2.0),
                         (r'(\S+) times the kilometres', 'kmRatio', lambda g: word(g[0]))):
        mm = re.search(rx, rest)
        if mm and key not in out:
            out[key] = val(mm.groups()); rest = rest[:mm.start()] + ' ' + rest[mm.end():]
    return out, [w for w in NUMBER_WORDS.findall(rest)]


def read_figures(h):
    """The figures walking's `how` names, as numbers: {councils (the other councils), walksAPerson, kmRatio}."""
    return _figures(h or '')[0]


def check_how(m, h):
    """Each figure in a `how` read back from the report it was written from (the review of e749ea1, 8 December 2026): the
    other councils the fit's sites lie in (fitCouncils), the walks laid a person where the scale holds in full
    (centreRate.walksAPerson, to a tenth) and walking's kilometres over the survey's (km.ratio, to a tenth). Returns the
    faults: a figure the report does not bear, or a number the check cannot name."""
    named, rest = _figures(h or '')
    fc = m.get('fitCouncils') or []; cr = m.get('centreRate') or {}; x = cr.get('written', cr.get('walksAPerson'))
    want = {'councils': len(fc) - 1 if fc else None,
            'walksAPerson': round(float(x), 1) if x is not None else None,
            'kmRatio': round(float(km_ratio(m)), 1) if km_ratio(m) is not None else None}
    out = [f'{k}: the words say {v}, the report {want.get(k)}' for k, v in named.items() if want.get(k) is None or abs(float(v) - float(want[k])) > 1e-9]
    return out + [f'a number the check cannot name: {w}' for w in rest]


PRESENT_ONE = 'job there, every visit to a shop or place to eat and every arrival by public transport'     # a person present (loads.centre_mass)
PRESENT_TEN = 'jobs, visits to shops and places to eat, and arrivals by public transport there'


TERMS = ('Counted sites kept out of the fit, each with every counted site within 250 m. Within two: between half and twice the '
         'count, over the hours counted. Under: the model\'s people on an average weekday. Baseline: the median of the other '
         'counts, scored the same way. Rank: Spearman\'s, of the model against the counts.')


def fit_json(m, city=None):
    """movement.json's `fit` for a mode: every site the fit was not shown (left out with every site within 250 m of it, or
    held out before fitting), by band of the model's volume, with the baseline beside it (the other sites' median count,
    scored the same way) and the rank correlation of model and count over them all. `how` is the sentence a visitor reads
    (walking's on the walks about a centre where they are written, centre_words), absent where there is none, as riding's;
    `terms` the record's terms, which the page does not show (the contract's amendment of 8 December 2026)."""
    sites = wt = w3 = 0; bands = {}
    for r in m['test']:
        sites += r.get('sites', 0); wt += r.get('withinTwo', 0); w3 += r.get('withinThree', 0)
        for b in r.get('bands', []):
            u = b['under'] if b['under'] is not None else 300000
            x = bands.setdefault(u, [0, 0]); x[0] += b['sites']; x[1] += b['withinTwo']
    a = m.get('testAll') or {}
    return {'sites': sites, 'withinTwo': wt, 'withinThree': w3, 'bands': [{'under': u, 'sites': v[0], 'withinTwo': v[1]} for u, v in sorted(bands.items())],
            'baseline': {k: (a.get('baseline') or {}).get(k, 0) for k in ('withinTwo', 'withinThree')}, 'rank': a.get('rank'),
            # a visitor reads `how` (the plan's "The site's words": said once, short and plain); the hand-over says the rest
            **({'how': h} if (h := centre_words(m, city) if city else None) else {}), 'terms': TERMS}


def melbourne_fit(mode, seed=Ld.SEED):
    """Melbourne's latest fit of the same seed (seed_tag)."""
    d = N.work_dir('melbourne'); t = seed_tag(seed)
    fs = sorted((f for f in os.listdir(d) if f.startswith('fit-') and not f.startswith('fit-box') and (f.endswith(t + '.json') if t else '-seed' not in f)),
                key=lambda f: os.path.getmtime(os.path.join(d, f)))
    if not fs: return None, None
    with open(os.path.join(d, fs[-1])) as f: return json.load(f).get(mode), fs[-1]


def carried_over(city, mode, T, comps, seed=Ld.SEED):
    """Sydney's sites scored with Melbourne's fit before any of them is let into Sydney's (the plan's step 2)."""
    if city != 'sydney': return None
    mf, name = melbourne_fit(mode, seed)
    if not mf: return {'why': "no fit of Melbourne's yet"}
    fs = [name]
    S = np.array([[(mf['scales'].get(c.key) or {}).get(b, 0.0) for c in T.fitted] for b in BAND_KEYS])     # a component Melbourne's fit lacks is absent from it
    P, Pf = T.predict(S), T.predict(S, full=True); y, p = T.weekday(P, Pf)
    return {'from': fs[-1], 'form': mf.get('form'), **F.scores(y, p), 'bands': F.by_volume(y, p, T.day(Pf))}


SOUND_IF = ('the written form, at the counts on the paths walked for their own sake, each predicted by the fit on the streets\' '
            'counts without it and its neighbours, beats the flat guess and the line on distance (more within two and a smaller root '
            'mean square of the misses in logs), and its median ratio lies between a half and two; set before the test')


def walked_and_knots(inp, comps, calib, loads, infos, knots_of, lay=None):
    """The paths walked for their own sake, read from the walking laid (paths_walked, into inp.walked and inp.paths_rec),
    and the knots of the walks about a centre read again from the fit they leave (`knots_of(paths)`); where the knots move,
    the walks about a centre are laid again (`lay`, run_loads) and the set read once more for the log, the first kept: the
    centre's two parts sum to the same at scale one whatever the knots. Returns (loads, infos)."""
    lay = lay or run_loads
    inp.walked, inp.paths_rec = paths_walked(inp, day_at_one(inp, comps, loads, infos))
    inp.on_the_way = inp.paths_rec.pop('_way')
    N.log(f"{inp_city(inp)}: the paths walked for their own sake: {inp.paths_rec['walked']['links']:,} links, {inp.paths_rec['walked']['km']:,} km; "
          f"{inp.paths_rec['onTheWay']['links']:,} links, {inp.paths_rec['onTheWay']['km']:,} km of the rules' on the way somewhere")
    if any(getattr(c, 'part', None) for c in comps):
        knots = knots_of(walked_paths(inp))
        if knots != inp.centre_knots:
            N.log(f"{inp_city(inp)}: the knots read again from the fit the paths walked leave: {inp.centre_knots} to {knots}; the walks about a centre laid again")
            inp.centre_knots = knots; loads, infos = lay(inp, comps, calib)
            again = paths_walked(inp, day_at_one(inp, comps, loads, infos))[0]
            N.log(f"{inp_city(inp)}: the paths walked from the loads laid again: {int((again != inp.walked).sum()):,} links differ (the first set kept)")
    return loads, infos


def inp_city(inp):
    return getattr(inp, 'city', 'the city')


def sites_on_paths(T, inp, mode):
    """Each site's share of its links on the paths walked for their own sake (walked_paths); riding has none."""
    onp = walked_paths(inp) if mode == 'walk' else np.zeros(len(inp.net.id), bool)
    return np.array([np.mean([onp[i] for i, _ in s.links]) if s.links else 0.0 for s in T.sites])


# a counted site is in a park where this share of its links or more are the park rule's (sites_in_parks; round
# twenty-one, the orchestrator's amendment of 11 December 2026: plan 8ff0846)
PARK_SHARE = 0.5


def sites_in_parks(T, inp, mode='walk'):
    """Each site's share of its links in a park, garden or reserve: the park rule's links (leisure.py, rule 1: a way of its
    own, a path, shared path, cycleway, track, steps or mall that walking may use, whose middle lies in the bake's areas
    `park`, `reserve` or `beach`, from OpenStreetMap's leisure=park, garden, dog_park and nature_reserve,
    landuse=recreation_ground and village_green, and natural=beach, sand and shingle; and a street's footpath along a drive
    through ten hectares of parkland), and for riding also a riding link on such a drive's carriageway (leisure.drives,
    inp.drives; the orchestrator's decision, plan f1841c9). It reads the network and the bake's layers alone, never a
    seed's loads, as sites_on_paths does through the paths walked."""
    park = np.asarray(inp.leisure()[1]['park'], bool)
    if mode == 'ride': park = park | np.asarray(inp.drives(), bool)
    return np.array([np.mean([park[i] for i, _ in s.links]) if s.links else 0.0 for s in T.sites])


# the counts the report lists as near the half: their share of the walking on its way within this of leisure.ON_THE_WAY_AT,
# where a draw may move a count between the fit and the paths' test (the orchestrator's decision 2 on round eight)
NEAR_THE_HALF = 0.1


def near_the_half(T, inp, fitset, apart):
    """Every count shown to the model (in the fit or apart) with more than half its links on the rules' paths whose share
    of the walking on its way (the mean of its links' there, from the paths walked's reading, inp.on_the_way) lies within
    NEAR_THE_HALF of leisure.ON_THE_WAY_AT, nearest first: its name, source, share, people on their way and its place."""
    w = getattr(inp, 'on_the_way', None)
    if w is None: return []
    idx, way, tot = w; P = np.asarray(inp.leisure()[0], bool); out = []
    for k in np.nonzero(np.asarray(fitset, bool) | np.asarray(apart, bool))[0]:
        ii = [int(i) for i, _ in T.sites[k].links]; on = [i for i in ii if P[i]]
        if not 2 * len(on) > len(ii): continue
        j = np.searchsorted(idx, on); sh = float(np.mean(way[j] / np.maximum(tot[j], 1e-9)))
        if abs(sh - Le.ON_THE_WAY_AT) <= NEAR_THE_HALF + 1e-9:
            out.append({'name': T.sites[k].name, 'src': T.sites[k].src, 'share': round(sh, 3), 'onTheWay': round(float(np.mean(way[j]))),
                        'set': 'apart' if apart[k] else 'fit'})
    return sorted(out, key=lambda r: abs(r['share'] - Le.ON_THE_WAY_AT))


def week_sources(basis, who, site_src, inp, idx, paths_src):
    """The source each link of `idx` names (link_sources), the paths' source on the paths walked for their own sake."""
    return link_sources(basis, who, site_src, walked_paths(inp)[idx] if paths_src else None, paths_src)


def paths_record(inp, net, idx_all, out, people, paths_src):
    """The paths walked for their own sake as written (make_week's summary['paths']): their links, kilometres and people a
    weekday, each rule's among them, the rules' paths before, what left as on the way, their bases and the links naming
    the paths' source."""
    P, parts = inp.leisure()[:2]; Wk = np.asarray(walked_paths(inp), bool); on = Wk[idx_all]
    km = lambda m: round(float(np.asarray(net.length)[idx_all[m]].sum()) / 1000, 1)
    return {'links': int(on.sum()), 'km': km(on), 'peopleWeekday': float(people[on].sum()),
            'byRule': {k: {'links': int((np.asarray(m, bool) & Wk)[idx_all].sum()), 'km': km((np.asarray(m, bool) & Wk)[idx_all])} for k, m in parts.items()},
            'byTheRules': {'links': int(np.asarray(P, bool)[idx_all].sum()), 'km': km(np.asarray(P, bool)[idx_all])},
            'onTheWay': (getattr(inp, 'paths_rec', None) or {}).get('onTheWay'),
            'basis': {b: int(((out[on, 3] & 3) == i).sum()) for i, b in enumerate(('representative', 'estimated', 'tied', 'observed'))},
            'source': paths_src, 'naming': int(((out[on, 3] >> 2) == paths_src).sum()) if paths_src else 0,
            'what': 'the paths walked for their own sake (leisure.py: the rules\' paths less those on the way somewhere, leisure.walked), '
                    'written like any other link; byRule, each rule\'s among them; byTheRules, the rules\' paths before'}


def figures_or_stop(city, rep, movement, infos, inp, box, save):
    """Every figure a visitor reads read back from the report (how_faults, into rep['howFigures']) and the rate read a
    second way from the grids (rate_faults, a whole city's run); a fault stops the bake, the report saved first (refuse)."""
    rep['howFigures'], bad = how_faults(rep['modes'], movement)
    if 'walk' in rep['modes'] and box is None: bad = bad + rate_faults(infos.get('walk.centre', {}).get('rate'), inp)
    N.log(f"{city}: the figures in each how, read back from the report: {rep['howFigures']}" + (f'; faults {bad}' if bad else ''))
    refuse(city, bad, save)


def walked_paths(inp):
    """The paths walked for their own sake as model.run read them (`inp.walked`), else the rules' (leisure.paths)."""
    w = getattr(inp, 'walked', None)
    return inp.leisure()[0] if w is None else w


def day_at_one(inp, comps, loads, infos):
    """f(idx) -> {walking component: each link's weekday at scale one}, from the loads as the week lays them (week.hourly)."""
    cm = [c for c in comps if c.mode == 'walk']; profiles = inp.profiles()
    ones = np.ones((len(BAND_KEYS), len([c for c in cm if not c.fixed])))

    def day_of(idx):
        _, part = W.hourly(np.asarray(idx), cm, loads, infos, ones, profiles, parts=True)
        return {k: v.sum(1, dtype=np.float64) for k, v in part.items()}
    return day_of


def paths_walked(inp, day_of):
    """The paths walked for their own sake (the orchestrator's decision on the review of aee8348, 8 December 2026): the
    rules' paths (leisure.paths) less each on which half or more of the walking laid, every component at scale one
    (`day_of`, as day_at_one), is on its way to or from a stop or a place visitors go, where that is a hundred people a
    weekday or more (leisure.walked, ON_THE_WAY_FLOOR). The one set names the paths' source and decides which counts are
    apart. Returns (mask, record)."""
    L = inp.leisure(); P = np.asarray(L[0], bool); idx = np.nonzero(P)[0]; way, tot = np.zeros(len(idx)), np.zeros(len(idx))
    for a in range(0, len(idx), CHUNK):
        way[a:a + CHUNK], tot[a:a + CHUNK] = Le.on_the_way(day_of(idx[a:a + CHUNK]))
    keep = Le.walked_by(way, tot)
    out = P.copy(); out[idx] = keep; off = idx[~keep]
    km = lambda i: round(float(np.asarray(inp.net.length)[i].sum()) / 1000, 1)
    rec = {'byTheRules': {'links': int(len(idx)), 'km': km(idx)}, 'walked': {'links': int(keep.sum()), 'km': km(idx[keep])},
           'onTheWay': {'links': int(len(off)), 'km': km(off), 'at': Le.ON_THE_WAY_AT, 'floor': Le.ON_THE_WAY_FLOOR, 'components': list(Le.ON_THE_WAY)},
           'what': 'the rules\' paths (leisure.paths); those of them walked for their own sake; those on which half or more of the walking laid, '
                   'every component at scale one, is on its way to or from a stop or a place visitors go, where that is a hundred people a weekday or more '
                   '(leisure.walked)'}
    if len(L) > 1:
        rec['onTheWay']['byRule'] = {k: {'links': int(np.asarray(m, bool)[off].sum()), 'km': km(off[np.asarray(m, bool)[off]])} for k, m in L[1].items()}
    rec['_way'] = (idx, way, tot)          # each of the rules' paths' walking on its way and in all (near_the_half), not recorded
    return out, rec


def fit_mode(city, mode, comps, loads, infos, inp, sites, E, verbose=True):
    """The counts against the model (fit.py): each form, simplest first, fitted on the sites in the fit and tested at each
    left out with its neighbours and at the sites held out before fitting, with the yardsticks beside them and each form's
    kilometres over the city on a weekday against the survey's (reported, not held). Returns (T, the chosen form's scales,
    its left-out predictions as {'sum': (P, Pf)}, fitset, why, thin, the chosen form, the table of forms)."""
    cm = [c for c in comps if c.mode == mode]
    T = F.Table([s for s in sites if s.mode == mode], cm, loads, infos, E.grid, inp.profiles())
    # the counts on the paths walked for their own sake are the walk for its own sake's test, apart from the streets'
    why, thin, apart, fitset = F.sets(T.sites, T.xy, city, walked_paths(inp), mode)
    ho = np.array([w is not None and w != F.SHED for w in why]) & ~thin
    wd = [bi for bi, b in enumerate(BAND_KEYS) if b in BANDS]
    if inp.box is None:          # the survey's kilometres, beside each form (a box has no survey of its own)
        from modellib import report as R
        T.K, T.Kh = Ld.band_km(inp, cm, loads, infos); T.Ksurvey = R.survey_km_bands(inp, mode)
    forms, fitted, aparts, table = {}, {}, {}, {}
    for f in F.forms(T):
        S = F.fit_form(T, np.nonzero(fitset)[0], f); lo = F.left_out(T, fitset, f)
        y1, p1 = T.weekday(*lo); y2, p2 = T.weekday(T.predict(S), T.predict(S, full=True))
        aparts[f] = F.left_out(T, fitset, f, at=apart); ya, pa = T.weekday(*aparts[f])
        fr = F.free(T)
        forms[f] = {'words': F.form_words(T, f), 'leftOut': F.scores(np.where(fitset, y1, np.nan), p1), 'heldOut': F.scores(np.where(ho, y2, np.nan), p2),
                    'apart': F.scores(np.where(apart, ya, np.nan), pa),
                    'scales': {c.key: round(float(S[0, j]), 4) for j, c in enumerate(T.fitted) if fr[j]}, 'atBound': F.at_bound(T, f, S)}
        if getattr(T, 'K', None) is not None:
            forms[f]['kmRatio'] = round(float(sum(S[bi] @ T.K[bi] + T.Kh[bi] for bi in wd) / max(T.Ksurvey[wd].sum(), 1.0)), 3)
        fitted[f] = (S, lo, p1, p2)
    chosen = F.choose({f: forms[f]['leftOut'] for f in F.forms(T)}, {f: forms[f]['atBound'] for f in F.forms(T)})
    # the yardsticks, left out the same way: the counts' own levels, and the whole model as laid times one level fitted in
    # logs (which moves the held components off the survey, so is never written)
    L1 = F.scales(T, 'laid'); y, p_laid = T.weekday(T.predict(L1), T.predict(L1, full=True)); g = F.guesses(T, y, fitset, apart)
    lr = np.log(np.where(np.isfinite(y) & (y > 0) & (p_laid > 0), y / np.maximum(p_laid, 1e-9), np.nan)); whole = np.full(len(y), np.nan)
    for k in range(len(y)):
        t = (F.training(T.xy, fitset, k) if (fitset[k] or apart[k]) else fitset) & np.isfinite(lr)
        if t.any(): whole[k] = p_laid[k] * np.exp(np.mean(lr[t]))
    g['wholeLevel'] = whole
    yards = {n: {'leftOut': F.scores(np.where(fitset, y, np.nan), p), 'heldOut': F.scores(np.where(ho, y, np.nan), p),
                 'apart': F.scores(np.where(apart, y, np.nan), p)} for n, p in g.items()}
    S, lo = fitted[chosen][0], fitted[chosen][1]
    T.apart, T.lo_apart = apart, aparts[chosen]
    ap = forms[chosen]['apart']; fl, di = yards['flat']['apart'], yards['distance']['apart']
    sound = bool(ap.get('sites', 0) and F.beats(ap, fl) and F.beats(ap, di) and 0.5 <= ap.get('medianRatio', 0) <= 2.0)
    table['apart'] = {'rule': F.APART, 'sites': int(apart.sum()), 'written': ap, 'flat': fl, 'distance': di, 'sound': sound,
                      'soundIf': SOUND_IF, 'names': [T.sites[k].name for k in np.nonzero(apart)[0]]} if apart.any() else None
    if getattr(T, 'K', None) is not None:      # each fitted component's kilometres a weekday as written, the held ones', the survey's
        table['km'] = {'byComponent': {c.key: round(float(sum(S[bi, j] * T.K[bi, j] for bi in wd))) for j, c in enumerate(T.fitted)},
                       'held': round(float(T.Kh[wd].sum())), 'survey': round(float(T.Ksurvey[wd].sum()))}
    table['underAFiftieth'] = F.far_under_record(T, fitset)       # out of the scale's fit, in its left-out score (decision 1)
    table.update({'forms': forms, 'yardsticks': yards, 'chosen': chosen,
             'how': 'a form is written if, at the sites left out with their neighbours, it beats every simpler form: more within two and '
                    'a smaller root mean square of the misses in logs; the model as laid if none does. A form any of whose scales stands at '
                    'its bound (a quarter or four times) is not written, and the others are compared without it'})
    if verbose:
        print(f'{mode}: {len(T.sites)} sites matched, {fitset.sum()} in the fit, {sum(w is not None for w in why)} held out, {thin.sum()} kept out')
        for u in table['underAFiftieth']:
            j = u['weekday'] if u['judgedOn'] == 'weekday' else {'count': u['count'], 'modelAtOne': u['modelAtOne']}
            print(f"  out of the scale's fit, the model at one under a fiftieth of the count: {u['name'][:60]} ({u['judgedOn']}: {j['count']:,.0f} counted, {j['modelAtOne']:,.1f} at one)")
        for f in F.forms(T):
            a = forms[f]['leftOut']; h = forms[f]['heldOut']
            print(f"  {f:7s} left out {a.get('withinTwo')} ({a.get('withinThree')}) of {a.get('sites')}, rms log {a.get('rmsLog')}, median {a.get('medianRatio')} | "
                  f"held out {h.get('withinTwo')} of {h.get('sites')} | km x{forms[f].get('kmRatio')} | {forms[f]['scales']}" +
                  (f" | at its bound: {forms[f]['atBound']}" if forms[f]['atBound'] else ''))
        for n, v in yards.items():
            a = v['leftOut']; print(f"  {n:14s} left out {a.get('withinTwo')} ({a.get('withinThree')}) of {a.get('sites')}, rms log {a.get('rmsLog')}, median {a.get('medianRatio')}")
        print(f'  chosen: {chosen}')
        if table['apart']:
            a = table['apart']
            print(f"  apart ({a['sites']} counts on the paths walked for their own sake): written {ap.get('withinTwo')} ({ap.get('withinThree')}) of {ap.get('sites')}, "
                  f"rms log {ap.get('rmsLog')}, median {ap.get('medianRatio')} | flat {fl.get('withinTwo')}, rms {fl.get('rmsLog')} | distance {di.get('withinTwo')}, "
                  f"rms {di.get('rmsLog')} | sound: {sound}")
    return T, S, {'sum': lo}, fitset, why, thin, chosen, table


# ------------------------------------------------------------------ the week
CHUNK = 250000
KIND_GROUP = {'path': ('path', 'shared', 'cycleway', 'footpath', 'track', 'mall', 'steps'), 'cycle lane': ('lane',), 'road': ('street',), 'crossing': ('crossing',)}


DAILY_DAYS = ((1, 'saturday'), (2, 'sunday'))    # a site that gives daily means only: the weekend days it gives


def site_model(T, comps, loads, infos, scales, logfit, form, profiles):
    """The model at each site, as the week will have it, by kind of day (sites, 3): the sum over its links of their hours,
    over the hours it counted that day (nan for a day it did not count; the whole day for a site that gives a daily mean
    for it, as the State's counters do)."""
    out = np.full((len(T.sites), 3), np.nan)
    for k, s in enumerate(T.sites):
        idx = np.array([i for i, w in s.links], np.int64); wt = np.array([w for i, w in s.links])
        H = W.hourly(idx, comps, loads, infos, scales, profiles)
        if form == 'log': H = W.to_log_form(H, idx, comps, loads, infos, logfit, profiles)
        h = (H.sum(3) * wt[:, None, None]).sum(0)                    # (3, 24)
        kn = T.known[k]
        if not kn.any():
            dl = getattr(s, 'daily', None) or {}; out[k, 0] = h[0].sum()
            for d, key in DAILY_DAYS:
                if dl.get(key) is not None: out[k, d] = h[d].sum()
            continue
        for d in range(3):
            if kn[d].any(): out[k, d] = h[d][kn[d]].sum()
    return out


def sig_figures(x, n=4):
    """x to n significant figures (the model under a count runs from a hundred-thousandth of a walk to thousands)."""
    return float(f'{float(x):.{n}g}')


def site_day_one(T, comps, loads, infos, scales, profiles):
    """The model under each site: its links' whole weekday at scale one (the sum form, every fitted scale one), weighed as
    the site weighs its links, by which its pull fades in (week.pull_weight)."""
    one = np.ones_like(np.asarray(scales, float)); out = np.zeros(len(T.sites))
    for k, s in enumerate(T.sites):
        if not s.links: continue
        idx = np.array([i for i, w in s.links], np.int64); wt = np.array([w for i, w in s.links])
        out[k] = float((W.hourly(idx, comps, loads, infos, one, profiles)[:, 0].sum((1, 2)) * wt).sum())
    return out


def site_counts(T):
    """Each site's count by kind of day (sites, 3), over the hours it counted that day (nan for a day it did not count; its
    daily means for a site that gives only those, the State's counters a weekday, a Saturday and a Sunday)."""
    out = np.full((len(T.sites), 3), np.nan)
    for k in range(len(T.sites)):
        kn = T.known[k]
        if not kn.any():
            dl = getattr(T.sites[k], 'daily', None) or {}; out[k, 0] = T.daily_count[k]
            for d, key in DAILY_DAYS:
                if dl.get(key) is not None: out[k, d] = float(dl[key])
            continue
        for d in range(3):
            if kn[d].any(): out[k, d] = np.nansum(T.hours[k][d][kn[d]])
    return out


def site_links_weekday(T, comps, loads, infos, scales, logfit, form, profiles):
    """Each site's model link by link, both ways: over the weekday hours it counted (its whole weekday where it counted
    none), weighed as the site weighs its links, and over the whole weekday, unweighed (what the page would show on the
    link): [((links,), (links,)), ...]."""
    out = []
    for k, s in enumerate(T.sites):
        idx = np.array([i for i, w in s.links], np.int64); wt = np.array([w for i, w in s.links])
        if not len(idx): out.append((np.zeros(0), np.zeros(0))); continue
        H = W.hourly(idx, comps, loads, infos, scales, profiles)
        if form == 'log': H = W.to_log_form(H, idx, comps, loads, infos, logfit, profiles)
        h = H[:, 0].sum(2)                                             # (links, 24): the weekday
        kn = T.known[k][0]
        out.append(((h * wt[:, None])[:, kn].sum(1) if kn.any() else (h * wt[:, None]).sum(1), h.sum(1)))
    return out


WITHHELD_BANDS = (100, 250, 500, 1000, 1e12)      # metres to the nearest other count that corrects the week


def withheld(T, city, pairs, nl, y3, pm3, st, weight, pre3, per_link, asof, pull=None):
    """What a visitor is shown at a counted site if its own count is withheld: the week corrected by every other count, on
    a weekday over the hours the site counted, against its count; beside the model alone, by distance to the nearest other
    count that corrects the week. Sites the model laid nothing on, bike sheds and thin sites are left aside; `y3` gives no
    count where it carries only itself, and `pull` each count's pull (week.pull_weight). Returns that,
    and for every site the people on an average weekday the page would show on its busiest link with its count withheld
    (the band the test puts it in; nan for a site with no link)."""
    k_, i_, d_, o_ = pairs
    ok = np.isfinite(y3) & (y3 > 0) & (pm3 > 0) & (st[:, None] > 0)
    xy = np.asarray(T.xy, float); corrects = ok.any(1)
    rows = []; v_page = np.full(len(T.sites), np.nan)
    for k, s in enumerate(T.sites):
        v, vday = per_link[k]
        if not len(vday): continue
        links = np.array([i for i, _ in s.links], np.int64)
        m = np.isin(i_, links) & (k_ != k)
        f = W.correct_days((k_[m], i_[m], d_[m], o_[m]), nl, T.sites, y3, pm3, st, weight, pre3, pull=pull)[0][links, 0]
        v_page[k] = float((vday * f).max())
        kn = T.known[k][0]
        if not kn.any() or F.thin(s) or F.held_out(s, city, xy[k]) == F.SHED: continue
        y = float(np.nansum(T.hours[k][0][kn]))
        if not (y > 0) or v.sum() <= 0: continue
        others = np.nonzero(corrects & (np.arange(len(T.sites)) != k))[0]
        dist = float(np.hypot(*(xy[others] - xy[k]).T).min()) if len(others) else float('inf')
        rows.append((y, float(v.sum()), float((v * f).sum()), dist))
    if not rows: return None, v_page
    y, p, c, dist = (np.array(x) for x in zip(*rows))
    out = {'what': 'the week corrected by every count but the site\'s own, a weekday over its counted hours, against its count',
           'model': F.scores(y, p), 'corrected': F.scores(y, c), 'byDistance': []}
    lo = 0
    for hi in WITHHELD_BANDS:
        m = (dist >= lo) & (dist < hi)
        if m.any():
            out['byDistance'].append({'from': lo, 'under': None if hi >= 1e12 else hi, 'sites': int(m.sum()),
                                      'model': F.scores(y[m], p[m]).get('withinTwo'), 'corrected': F.scores(y[m], c[m]).get('withinTwo')})
        lo = hi
    return out, v_page


LEFT_OUT = 'left out with their neighbours'


def test_table(T, lo, form, fitset, why, thin, S, LG, unmatched=(), v_page=None):
    """The test: fitted sites each left out with every site within 250 m, and held-out sites from the fit on every fitted
    site; by band of volume, with the baseline (the other sites' median count, left out the same way) and the rank
    correlation. Returns (rows by set, the counts the fit was not shown, the model there, the row for them all).

    A site's band is the people the page will show on its busiest link if its own count is withheld (`v_page`, from the
    week: the review of c82caf4 found 59 of Melbourne's 187 walking sites in the same band both ways when the band was the
    model's whole weekday summed over the site's links); before the week is made, the model's whole weekday there.
    `unmatched`: [(set, count)] for the sites matched to no link, which the test counts as misses in its lowest band (the
    model lays nobody where it has no link), their baseline scored all the same."""
    y_lo, p_lo = T.weekday(*lo[form]); v_lo = T.day(lo[form][1])
    P = T.predict(S) if form == 'sum' else T.predict(None, 'log', LG)
    Pf = T.predict(S, full=True) if form == 'sum' else T.predict(None, 'log', LG, full=True)
    y_ho, p_ho = T.weekday(P, Pf); v_ho = T.day(Pf)
    if v_page is not None: v_lo = v_ho = np.asarray(v_page, float)
    rows = []
    sets = [(LEFT_OUT, fitset, y_lo, p_lo, v_lo)]
    for w in sorted(set(x for x in why if x and x != F.SHED) | set(w for w, _ in unmatched if w != LEFT_OUT)):     # a bike shed is not a flow: never compared
        m = (why == w) & ~thin; sets.append((w, m, y_ho, p_ho, v_ho))
    base = F.baseline(np.where(fitset | (why != None), y_lo, np.nan), T.xy, fitset)  # noqa: E711
    lf = np.log(np.where(fitset & np.isfinite(y_lo) & (y_lo > 0), y_lo, np.nan)); allm = float(np.exp(np.nanmedian(lf))) if np.isfinite(lf).any() else np.nan
    keys = ('sites', 'withinTwo', 'withinThree', 'medianRatio')
    for name, m, y, p, v in sets:
        um = np.array([c for w, c in unmatched if w == name and np.isfinite(c) and c > 0], float)
        yy = np.r_[np.where(m, y, np.nan), um]; pp = np.r_[p, np.zeros(len(um))]; vv = np.r_[v, np.zeros(len(um))]
        b = F.scores(yy, np.r_[base, np.full(len(um), allm)])
        rows.append({'set': name, **F.scores(yy, pp), 'baseline': {k: b.get(k) for k in keys}, 'bands': F.by_volume(yy, pp, vv),
                     'unmatched': len(um)})
    shed = why == F.SHED
    unseen = np.where(fitset, y_lo, np.where(~thin & ~shed & (why != None), y_ho, np.nan)); pu = np.where(fitset, p_lo, p_ho)  # noqa: E711
    um = np.array([c for _, c in unmatched if np.isfinite(c) and c > 0], float)
    b = F.scores(np.r_[unseen, um], np.r_[base, np.full(len(um), allm)])
    every = {'set': 'every site the fit was not shown', **F.scores(np.r_[unseen, um], np.r_[pu, np.zeros(len(um))]),
             'baseline': {k: b.get(k) for k in keys}, 'unmatched': len(um)}
    return rows, unseen, pu, every


def unmatched_counts(sites, mode, city, grid):
    """The sites of a mode matched to no link that the test would take, as [(set, count over its weekday hours)]: the set
    is the fit's left-out set, or the held-out set it belongs to; sites kept out (fit.kept_out) and bike sheds aside."""
    out = []
    for s in sites:
        if s.mode != mode or s.links or F.kept_out(s): continue
        w = F.held_out(s, city, np.array(grid.fwd(s.lon, s.lat), float))
        if w == F.SHED: continue
        h = s.wd[np.isfinite(s.wd)]
        c = float(h.sum()) if len(h) >= 2 else (float(s.daily['weekday']) if getattr(s, 'daily', None) and s.daily.get('weekday') is not None else np.nan)
        out.append((w or LEFT_OUT, c))
    return out


ONLY_NOTHING = 'the model laid nothing over the hours it counted'
ONLY_UNDER = f'under {W.PULL_FROM:g} a weekday of the model at scale one'
UNDER_PAIR = "the mean of the first two seeds' model under each count (parameters.json, model.pullUnder)"
UNDER_OWN = "this seed's own model under each count"


def make_week(city, mode, comps, loads, infos, inp, T, S, LG, form, why, sources, cls_offset, paths_src=None, refit=None, under=None):
    """Every link's four bytes for the mode, and the mode's classes. Returns (bytes (nlinks, 4) uint8 for the links the mode
    may use, mask of them, classes, summary). A link tied to a count or observed names the count's source; a walking link of
    the paths walked for their own sake names `paths_src` (Sources.paths); every other link names the model. `under`, the
    first two seeds' mean model under each count (params.under_pair), gives each count's pull and whether it carries only
    itself; without it, the seed's own (round fourteen, mend 2)."""
    net = inp.net; profiles = inp.profiles(); cm = [c for c in comps if c.mode == mode]
    allowed = net.walk if mode == 'walk' else net.ride
    idx_all = np.nonzero(allowed)[0]; n = len(idx_all)
    N.log(f'{mode}: the week of {n:,} links ({form} form)')
    # the correction toward the counts
    pm3 = site_model(T, cm, loads, infos, S, LG, form, profiles); y3 = site_counts(T)   # by kind of day: each corrects its own
    daily = ~T.known.any((1, 2))          # a daily mean only: its weekday stands for it where one figure is wanted (W.lay)
    pm = np.where(daily, pm3[:, 0], np.nansum(pm3, 1)); y = np.where(daily, y3[:, 0], np.nansum(y3, 1)); y[np.isnan(y3).all(1)] = np.nan
    asof = inputs_asof(city)
    st = np.array([F.strength(s, city, xy, asof) for s, xy in zip(T.sites, T.xy)])     # only counts the fit takes, by age
    weight = np.array([(1 - F.AGE_WEIGHT) ** F.age_years(s, asof) for s in T.sites])   # the fit's weight by age: ties on a link
    # the model under each count at scale one: under week.PULL_FROM a count carries only itself (W.lay, below), and its pull
    # on the links round it fades in up to week.PULL_FULL (the orchestrator's mend 1 on the review of round twelve)
    own = site_day_one(T, cm, loads, infos, S, profiles); one = own if under is None else np.asarray(under, float)
    pull = W.pull_weight(one); alone = W.alone(one)
    mine = (lambda k: {}) if under is None else (lambda k: {'thisSeed': sig_figures(own[k])})
    y3 = np.where(alone[:, None], np.nan, y3)               # no ratio for a count that carries only itself
    G = inp.graph(mode)
    pairs = W.reach(net, G, T.sites, [k for k in range(len(T.sites)) if st[k] > 0 and (np.isfinite(y3[k]) & (y3[k] > 0) & (pm3[k] > 0)).any()])
    site_src = np.array([sources.index_of(s.src) for s in T.sites] + [1])
    # pass 1: features for the classes
    vol = np.zeros(n); vol3 = np.zeros((n, 3)); feats = np.zeros((n, 74), np.float32); shape = np.zeros((3, 24, 2))     # shape: the mode's week, every link
    before = {'sum': np.zeros(n), 'log': np.zeros(n)}       # each form's weekday people before the correction, for the survey's km
    for a in range(0, n, CHUNK):
        idx = idx_all[a:a + CHUNK]
        Hs = W.hourly(idx, cm, loads, infos, S, profiles)
        Hl = W.to_log_form(Hs, idx, cm, loads, infos, LG, profiles) if any(x is not None for x in LG) else Hs
        before['sum'][a:a + CHUNK] = Hs[:, 0].sum((1, 2)); before['log'][a:a + CHUNK] = Hl[:, 0].sum((1, 2))
        H = Hl if form == 'log' else Hs
        vol3[a:a + CHUNK] = H.sum((2, 3)); vol[a:a + CHUNK] = vol3[a:a + CHUNK, 0]
        feats[a:a + CHUNK] = W.features(H); shape += H.sum(0, dtype=np.float64)
        del Hs, Hl
    pre3 = np.zeros((len(net.id), 3)); pre3[idx_all] = vol3
    factor, wt, who, counted = W.correct_days(pairs, len(net.id), T.sites, y3, pm3, st, weight, pre3, pull=pull)   # each day by its counts
    held_back, v_page = withheld(T, city, pairs, len(net.id), y3, pm3, st, weight, pre3,
                                 site_links_weekday(T, cm, loads, infos, S, LG, form, profiles), asof, pull=pull)
    vol = vol * factor[idx_all, 0]; feats = W.relevel(feats, vol3, factor[idx_all])     # each link's class on its corrected week
    # a counted site whose links the model laid nothing on, or under week.PULL_FROM at scale one, carries its count all the
    # same, in the mode's shape (W.lay)
    zero = [k for k in range(len(T.sites)) if st[k] > 0 and np.isfinite(y[k]) and y[k] > 0 and (not pm[k] > 0 or alone[k])]
    laid = {}
    for i, week in W.lay(T.sites, T.known, y, st, shape, zero).items():
        r = int(np.searchsorted(idx_all, i))
        if r < n and idx_all[r] == i: laid[r] = week.astype(np.float32)
    junction = np.array([bool(getattr(s, 'junction', False)) for s in T.sites])
    for k in zero:
        for i, _ in T.sites[k].links: who[i] = k; wt[i] = max(wt[i], st[k]); counted[i] |= st[k] >= 1.0 and not junction[k]
    if mode == 'ride': counted &= ~net.pushed           # riders walking their bicycles are never said to be counted there (W.basis)
    # the counted sites whose links may be written observed (observed.py): their rows, judged once the classes are made
    seen = {}
    for k in range(len(T.sites)):
        if junction[k] or not (st[k] >= 1.0) or not any(counted[i] for i, _ in T.sites[k].links): continue
        rr = np.searchsorted(idx_all, [i for i, _ in T.sites[k].links])
        if (rr < n).all() and (idx_all[np.minimum(rr, n - 1)] == [i for i, _ in T.sites[k].links]).all(): seen[k] = rr
    keep_h = {int(r) for rr in seen.values() for r in rr}; Hc = {}
    if laid:
        rr = np.array(sorted(laid)); X = np.stack([laid[r] for r in rr]); vol[rr] = X[:, 0].sum((1, 2)); feats[rr] = W.features(X)
    if refit:           # the kept classes fitted afresh, on purpose (--refit-classes REASON): k-means as before the mend
        C, lab = W.classes(feats, vol, 48 if mode == 'walk' else 24); kept, allk = None, None
    else:               # every other bake: each link the nearest kept class (week.KEPT), its week the named bake's
        allk = W.kept_or_stop(city, getattr(inp, 'root', None) or N.ROOT); kept = allk[mode]; C = np.asarray(kept['centroids'], float)
        if C.shape[1] != feats.shape[1]: raise SystemExit(f'{city}: the kept {mode} classes have {C.shape[1]} features, the week {feats.shape[1]}')
        lab = W.nearest(feats, C)[0]
    msq = W.mean_square(feats, vol, C, lab)
    K = len(C); del feats
    # pass 2: bytes and the classes' sums
    out = np.zeros((n, 4), np.uint8)
    day = np.zeros((K, 3, 24)); num = np.zeros((K, 24)); den = np.zeros(K); school = np.zeros((K, 24)); wd = np.zeros((K, 24))
    light = np.zeros(K); wsum = np.zeros((K, 3)); tot = np.zeros(K); kinds = np.zeros((K, len(N.KINDS)))
    rows = ('commute', 'utility', 'recreation')
    for a in range(0, n, CHUNK):
        idx = idx_all[a:a + CHUNK]; lb = lab[a:a + CHUNK]
        Hs, parts = W.hourly(idx, cm, loads, infos, S, profiles, parts=True)
        H = W.to_log_form(Hs, idx, cm, loads, infos, LG, profiles) if form == 'log' else Hs
        H = H * factor[idx][:, :, None, None].astype(np.float32)
        here = [r for r in laid if a <= r < a + CHUNK]
        if here: H[np.array(here) - a] += np.stack([laid[r] for r in here])
        v = H[:, 0].sum((1, 2))
        for r in [r for r in keep_h if a <= r < a + CHUNK]: Hc[r] = H[r - a].sum(-1).astype(np.float64)
        tb, am = W.tide_byte(H)
        out[a:a + CHUNK, 0] = W.volume_byte(v); out[a:a + CHUNK, 1] = (lb + 1 + cls_offset).astype(np.uint8); out[a:a + CHUNK, 2] = tb
        basis = W.basis(counted[idx], wt[idx], net.pushed[idx] if mode == 'ride' else None)
        src = week_sources(basis, who[idx], site_src, inp, idx, paths_src)
        out[a:a + CHUNK, 3] = (basis | (src << 2)).astype(np.uint8)
        Td = H.sum(3).astype(np.float64)
        np.add.at(day, lb, Td)
        hs = H[:, 0].astype(np.float64); share = np.where(hs.sum(2) > 0, hs[:, :, 0] / np.maximum(hs.sum(2), 1e-9), 0.5)
        dev = am - 0.5
        np.add.at(num, lb, v[:, None] * (share - 0.5) * dev[:, None]); np.add.at(den, lb, v * dev ** 2)
        sp = Hs[:, 0].sum(2).astype(np.float64)                           # the sum form's weekday hours, for the parts' shares
        if 'walk.school' in parts: np.add.at(school, lb, parts['walk.school'])
        np.add.at(wd, lb, sp)
        for c in cm:
            pc = parts[c.key].sum(1); np.add.at(light, lb, c.daylight * pc); np.add.at(wsum, (lb, np.full(len(lb), rows.index(c.weather))), pc)
        np.add.at(tot, lb, sp.sum(1))
        np.add.at(kinds, (lb, net.kind[idx]), v)
    classes = []
    for k in range(K):
        dsum = day[k].sum(1)
        sh = [(day[k, d] / dsum[d]) if dsum[d] > 0 else np.full(24, 1 / 24) for d in range(3)]
        sh = [np.round(x / x.sum(), 5) for x in sh]
        tid = np.clip(num[k] / den[k], -1, 1) if den[k] > 0 else np.zeros(24)
        row = rows[int(np.argmax(wsum[k]))]
        c = {'key': f'{mode}.{row}.{k + 1:02d}', 'mode': mode, 'weekday': sh[0].tolist(), 'saturday': sh[1].tolist(), 'sunday': sh[2].tolist(),
             'level': {'saturday': round(float(dsum[1] / max(dsum[0], 1e-9)), 4), 'sunday': round(float(dsum[2] / max(dsum[0], 1e-9)), 4)},
             'tidal': np.round(tid, 3).tolist(), 'daylight': round(float(np.clip(light[k] / max(tot[k], 1e-9), 0, 1)), 3), 'weather': row}
        if mode == 'walk':
            c['children'] = np.round(np.clip(school[k] / np.maximum(wd[k], 1e-9), 0, 1), 4).tolist()
        classes.append((c, kinds[k]))
    if kept is not None:      # the named bake's classes as it wrote them: their hours, levels and the rest
        classes = [(dict(c), None) for c in kept['classes']]
        if len(classes) != K: raise SystemExit(f'{city}: {len(classes)} kept {mode} classes for {K} centroids')
    waiting, check, every = observe(T, mode, seen, Hc, lab, out, [c for c, _ in classes], cls_offset, parks=sites_in_parks(T, inp, mode))
    baked = np.zeros(n, bool)          # no path keeps the bake's week (the orchestrator's decision of 8 December 2026)
    people = 2 ** (out[:, 0] / 14) - 1
    summary = {'links': int(n), 'classes': K, 'observed': int((out[:, 3] & 3 == 3).sum()), 'tied': int((out[:, 3] & 3 == 2).sum()),
               'peopleWeekday': float(people.sum()),
               'countOnly': [{'name': T.sites[k].name, 'src': T.sites[k].src, 'count': round(float(y[k]), 1), 'modelAtScaleOne': sig_figures(one[k])} | mine(k)
                             | {'why': ONLY_NOTHING if not pm[k] > 0 else ONLY_UNDER} for k in zero],
               'pullFading': {'from': W.PULL_FROM, 'full': W.PULL_FULL, 'modelUnder': UNDER_OWN if under is None else UNDER_PAIR,
                              'counts': [{'id': T.sites[k].id, 'name': T.sites[k].name, 'src': T.sites[k].src, 'modelAtScaleOne': sig_figures(one[k])} | mine(k)
                                         | {'pull': round(float(pull[k]), 4)} for k in sorted(set(pairs[0].tolist())) if pull[k] < 1.0]},
               'withheld': held_back, 'observedCheck': check, '_vPage': v_page, '_baked': baked, '_seen': seen,
               'classesKept': ({'fittedOn': allk.get('fittedOn'), 'reason': allk.get('reason'), 'meanSquare': {'fitted': kept['meanSquare'], 'thisBake': round(msq, 6)}}
                               if kept is not None else {'refit': refit, 'meanSquare': {'fitted': round(msq, 6), 'thisBake': round(msq, 6)}})}
    if refit: summary['_kept'] = {'centroids': C, 'meanSquare': msq}
    # the links a tenth would have tied (the rule before the orchestrator's decision on the review of e749ea1), beside it
    summary['tiedAtATenth'] = summary['tied'] + int((((out[:, 3] & 3) == 1) & (np.asarray(wt)[idx_all] >= 0.1)).sum())
    if mode == 'walk':
        summary['paths'] = paths_record(inp, net, idx_all, out, people, paths_src)
    return out, idx_all, classes, summary, vol, lab, before, (waiting, every)


def link_sources(basis, who, site_src, on_paths=None, paths_src=None):
    """The source each link names in its byte: a link tied to a count or observed names the count's (`who`, the site
    correcting it most; `site_src`, each site's source); a path walked for its own sake names `paths_src` (Sources.paths);
    every other link names the model (1)."""
    src = np.where((basis >= 2) & (who >= 0), site_src[np.maximum(who, 0)], 1)
    return np.where((basis < 2) & on_paths, paths_src, src) if paths_src else src


def observe(T, mode, seen, Hc, lab, out, cls, cls_offset, parks=None):
    """Steps 1 and 2 of observed.py for each counted site whose links carry its count (`seen`: site -> rows): kept in the
    classes the clustering gave, or put in another of the mode's, its volumes scaled to its count over the hours it counted;
    a site that gives only daily means is written tied. Changes `out` in place. Returns the sites that wait for a class of
    their own (observed.own_classes), the counts of each outcome, with the page's weekday hours against the counted hours
    before and after, and every site with hours, waiting or not, whose counts find the sites that share a class. `parks`,
    each site's share of its links in a park (sites_in_parks), gives a waiting site in a park recreation's weather row."""
    from modellib import observed as O
    waiting = []; every = []; check = {'sites': len(seen), 'kept': 0, 'reclassed': 0, 'dailyOnly': 0, 'waiting': 0,
                           'hoursBefore': [0, 0, 0], 'hoursAfter': [0, 0, 0], 'weekendAfter': [0, 0, 0]}   # hours tested, within 25%, within two
    mine = [(g, c) for g, c in enumerate(cls)]
    for k, rows in seen.items():
        y = np.array(T.hours[k], float); rows = np.asarray(rows)
        vol = np.array([Hc[int(r)][0].sum() for r in rows])
        V0 = 2 ** (out[rows, 0] / 14.0) - 1
        p0 = sum(O.page_day(v, cls[int(lab[r])]) for v, r in zip(V0, rows))
        _tally(check['hoursBefore'], y[0], p0)
        if not np.isfinite(y).any():
            out[rows, 3] = (out[rows, 3] & ~np.uint8(3)) | np.uint8(2); check['dailyOnly'] += 1; continue
        park = parks is not None and float(parks[k]) >= PARK_SHARE
        every.append({'key': (mode, k), 'mode': mode, 'y': y, 'H': sum(Hc[int(r)] for r in rows), 'src': T.sites[k].src, 'name': T.sites[k].name, 'park': park})
        res = O.try_classes(y, [cls[int(lab[r])] for r in rows], vol, mine)
        if res is None:
            waiting.append(every[-1] | {'k': k, 'rows': rows, 'vol': vol})
            check['waiting'] += 1; continue
        how, gi, Vs, _, _ = res
        if park:            # a site in a park held by a kept class keeps that class's word (the report lists it)
            kc = cls[gi] if how == 'reclassed' else cls[int(lab[rows[0]])]
            check.setdefault('parksKept', []).append({'site': T.sites[k].name, 'class': kc.get('key'), 'weather': kc.get('weather')})
        out[rows, 0] = W.volume_byte(Vs)
        if how == 'reclassed': out[rows, 1] = np.uint8(gi + 1 + cls_offset)
        check[how] += 1
        V1 = 2 ** (out[rows, 0] / 14.0) - 1
        for d, key in ((0, 'hoursAfter'), (1, 'weekendAfter'), (2, 'weekendAfter')):
            _tally(check[key], y[d], sum(O.page_day(v, cls[int(out[r, 1]) - 1 - cls_offset], d) for v, r in zip(V1, rows)))
    # a class of its own takes its tidal, daylight, weather, children and scooter from the kept class nearest the site's
    # counted hours, which no seed moves; its first link's class did, and four of Melbourne's classes and six of Sydney's
    # took another word on each of bake26's seeds (round twenty-one, item 3: the orchestrator's decision on the review of
    # bake26, 11 December 2026)
    # its weather row, though, is recreation's where its links are in a park, garden or reserve (sites_in_parks): runners
    # come early and after work, as commuters do, so the week's shape cannot tell a park's path from a street (the
    # orchestrator's amendment, plan 8ff0846: Royal Park, the Garden of Appreciation and Jubilee Park lost recreation)
    for w, (g, how) in zip(waiting, O.bases(waiting, mine, every)):
        w['base'] = cls[g]; w['baseHow'] = how; w['weather'] = 'recreation' if w['park'] else cls[g]['weather']
    return waiting, check, every


def _tally(acc, y, p):
    m = np.isfinite(y) & (y >= 20.0)
    acc[0] += int(m.sum()); acc[1] += int((np.abs(p[m] - y[m]) <= 0.25 * y[m]).sum())
    acc[2] += int((np.maximum(p[m] / y[m], y[m] / np.maximum(p[m], 1e-9)) <= 2.0).sum())


def observed_rows(T, seen, out, classes):
    """Each counted site of `seen` (site -> rows) whose links are all written observed, as the page reads it back
    (observed.as_written): its links' volumes from their bytes, in their classes."""
    from modellib import observed as O
    rows = []
    for k, rr in seen.items():
        rr = np.asarray(rr)
        if not ((out[rr, 3] & 3) == 3).all(): continue
        rows.append(O.as_written(T.sites[k].name, T.sites[k].src, np.asarray(T.hours[k], float), 2 ** (out[rr, 0] / 14.0) - 1,
                                 [classes[int(out[r, 1])] for r in rr]))
    return rows


def place_own(weeks, classes, waiting, summaries):
    """Step 3 of observed.py over both modes (`waiting`: mode -> (the waiting sites, every site with hours), as observe
    returns them): the waiting sites' classes of their own, in the room left under 256, the sites that share one found
    from every site's counts, each taking its other fields from the base observe found its first waiting member (the kept
    class nearest its counted hours), which the report names (observedCheck.ownBases); a site its class still fails is
    written tied. Changes the weeks' bytes, the classes and the summaries in place."""
    from modellib import observed as O
    room = 255 - (len(classes) - 1)
    allw = [w for m in waiting for w in waiting[m][0]]; every = [e for m in waiting for e in waiting[m][1]]
    took = []; new, res = O.own_classes(allw, room, every=every, took=took)       # each waiting site's base: observe's (O.bases)
    first = len(classes)
    for c in new: classes.append(c | {'key': f"{c['mode']}.counted.{len(classes) - first + 1:02d}"})
    for c, t in zip(classes[first:], took):          # each class of its own's base, in the report (observedCheck.ownBases)
        summaries[c['mode']]['observedCheck'].setdefault('ownBases', []).append({'class': c['key']} | t)
    for w, (g, Vs, _) in zip(allw, res):
        out = weeks[w['mode']][1]; rows = w['rows']; ck = summaries[w['mode']]['observedCheck']
        if g is None:
            out[rows, 3] = (out[rows, 3] & ~np.uint8(3)) | np.uint8(2); ck['tied'] = ck.get('tied', 0) + 1; continue
        out[rows, 0] = W.volume_byte(Vs); out[rows, 1] = np.uint8(first + g); ck['ownClass'] = ck.get('ownClass', 0) + 1
        V1 = 2 ** (out[rows, 0] / 14.0) - 1
        for d, key in ((0, 'hoursAfter'), (1, 'weekendAfter'), (2, 'weekendAfter')):
            _tally(ck[key], w['y'][d], sum(O.page_day(v, classes[first + g], d) for v in V1))
    for m in weeks:
        out = weeks[m][1]; summaries[m]['observed'] = int((out[:, 3] & 3 == 3).sum()); summaries[m]['tied'] = int((out[:, 3] & 3 == 2).sum())
        summaries[m]['peopleWeekday'] = float((2 ** (out[:, 0] / 14) - 1).sum())
    return len(new)


def inputs_asof(city, root=N.ROOT):
    """The month the model's inputs are as of: the latest of the count sources' months, so that movement.json, and with it
    the city's version, changes only when they do."""
    with open(os.path.join(root, 'shared', 'movement', city, 'counts.json'), encoding='utf-8') as f: srcs = json.load(f)['sources']
    return max(s['asof'][:7] for s in srcs if s.get('asof'))


class Sources:
    """movement.json's sources: none, the model, then each count source that a site ties links to."""

    def __init__(self, city):
        import json as _j
        with open(os.path.join(N.ROOT, 'shared', 'movement', city, 'counts.json'), encoding='utf-8') as f: srcs = _j.load(f)['sources']
        self.list = [None, {'id': 'model', 'kind': 'model', 'name': 'the model', 'asof': inputs_asof(city)}]     # a panel prints it in brackets
        for s in srcs:
            e = {'id': s['id'], 'kind': 'count', 'name': s.get('name') or s['id']}
            if s.get('asof'): e['asof'] = s['asof']
            if s.get('licence'): e['licence'] = s['licence']
            self.list.append(e)

    def paths(self, city, apart):
        """The source the paths walked for their own sake name where no count ties them (the orchestrator's decision 5 of 8
        December 2026): the model's figure, with the record of its test apart at the counts on those paths, so that the page
        can say what that figure is worth, and how it is made in a visitor's words (paths_words). Returns its index."""
        e = {'id': 'model:walks-for-their-own-sake', 'kind': 'model', 'name': 'walks for their own sake', 'asof': inputs_asof(city)}
        w = (apart or {}).get('written') or {}
        if w.get('sites'):
            e['fit'] = {'sites': int(w['sites']), 'withinTwo': int(w['withinTwo']), 'withinThree': int(w['withinThree']), 'median': w.get('medianRatio'),
                        'how': paths_words(city)}
        self.list.append(e)
        return len(self.list) - 1

    def index_of(self, sid):
        for i, s in enumerate(self.list):
            if s and s['id'] == sid: return i
        return 1


def scooter_shares(root=N.ROOT):
    """The City of Melbourne's count lines' share of riders on scooters, by what the line is drawn across (observed)."""
    with open(os.path.join(root, 'shared', 'movement', 'melbourne', 'counts.json'), encoding='utf-8') as f: d = json.load(f)
    acc = {}
    for s in d['sites']:
        sc = s.get('scooters')
        if not sc or s['mode'] != 'ride': continue
        on = s.get('on') or 'other'
        r = sum(x for x in (s.get('weekday') or []) if x is not None); q = sum(x for x in (sc.get('weekday') or []) if x is not None)
        a = acc.setdefault(on, [0.0, 0.0]); a[0] += r; a[1] += q
        a = acc.setdefault('all', [0.0, 0.0]); a[0] += r; a[1] += q
    return {k: (v[1] / v[0] if v[0] > 0 else None) for k, v in acc.items()}


def class_scooter(kinds, city, shares):
    """A riding class's scooter share and how it is known: the count lines' share on links of its commonest kind."""
    names = np.array(N.KINDS, object); top = names[int(np.argmax(kinds))] if kinds.sum() > 0 else 'street'
    on = next((k for k, ks in KIND_GROUP.items() if top in ks), 'all')
    v = shares.get(on) if shares.get(on) is not None else shares.get('all')
    return round(float(v), 4), ('observed' if city == 'melbourne' else 'representative')


if __name__ == '__main__':
    main()
