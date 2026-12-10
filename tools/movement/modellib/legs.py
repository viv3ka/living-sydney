"""How far people walk to and from a stop: the mean walk each stops component's decay is held to (decision 2 of 8 December
2026).

Each city's walks to and from stops are held to its own survey. In Melbourne VISTA's unit records give the walking legs by
the mode they lead to, so each kind of stop takes its own mean: the weekday walking legs, in the recent waves and by the
trips' weights, next to a leg by train, by tram or by public bus; a walk between two legs of public transport (a change)
is left out, since the model's walks run between a stop and the homes, jobs and shops round it. In Sydney the Household
Travel Survey gives one mean walking leg (walk linked, Greater Sydney, its latest year), and the walks keep the published
proportion between the walk to a train and to a bus or tram (Daniels and Mulley 2013: 749 m against 480 m), scaled so that
the mean over all of them, each kind weighed by the people its stops take on and set down on a weekday, is the survey's.
Where VISTA's unit records are not on disk, Melbourne is held as Sydney is, to VISTA's mean walking leg in totals.json.

Until decision 2 the walks to trains were held to Daniels and Mulley's median from home (749 m, Sydney 2006-09) and the
walks to trams and buses to the report's mean (480 m) in both cities, which laid more walking at the stations than either
survey has.
"""
import csv, functools, glob, os, re

import numpy as np

from . import components as Cm

VISTA_PT = {'Train': 'rail', 'Tram': 'tram', 'Public Bus': 'bus'}
WAVE = re.compile(r'trips_vista_(\d{4})_(\d{4})\.csv$')     # the recent waves; the 2012-2020 file is named otherwise
VISTA_CITIES = ('melbourne',)     # the cities whose runs read VISTA's unit records (targets); the pair's key reads them for these alone


def vista_files(d):
    """The unit records vista_access reads in d, each recent wave's trips_vista_YYYY_YYYY.csv; the pair's key reads these and
    nothing else of the folder (round seventeen, mend 1)."""
    return sorted(p for p in glob.glob(os.path.join(d, 'trips_vista_*.csv')) if WAVE.search(p))


def _num(s):
    try: return float(str(s).replace(',', ''))
    except (TypeError, ValueError): return None


@functools.lru_cache(maxsize=4)
def _vista_access(d, stamp):
    out = {}
    for path, _, _ in stamp:
        with open(path, newline='', encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r.get('dayType') != 'Weekday': continue
                w = _num(r.get('trippoststratweight'))
                if not w or w <= 0 or np.isnan(w): continue
                legs = [(r.get(f'mode{i}'), _num(r.get(f'dist{i}'))) for i in range(1, 10)]
                legs = [(m, k) for m, k in legs if m and m != 'Not applicable']
                for i, (m, k) in enumerate(legs):
                    if m != 'Walking' or k is None: continue
                    pt = [VISTA_PT[legs[j][0]] for j in (i - 1, i + 1) if 0 <= j < len(legs) and legs[j][0] in VISTA_PT]
                    if not pt: continue
                    a = out.setdefault(pt[0] if len(pt) == 1 else 'change', [0.0, 0.0, 0])
                    a[0] += w; a[1] += w * k; a[2] += 1
    waves = sorted(m.group(1) + '-' + m.group(2)[2:] for m in (WAVE.search(p) for p, _, _ in stamp))
    return {c: {'meanM': round(1000 * a[1] / a[0]), 'legs': a[2], 'waves': waves} for c, a in out.items()}


def vista_access(d):
    """VISTA's weekday walking legs next to a leg by train, tram or bus (keys rail, tram, bus; a walk between two such legs
    under `change`): {class: {meanM, legs, waves}}, or None where the unit records are not in d."""
    files = vista_files(d)
    if not files: return None
    return _vista_access(d, tuple((p, os.path.getsize(p), int(os.path.getmtime(p))) for p in files))


def survey_leg(city, root):
    """The survey's mean walking leg to or from another mode, in metres, and what it is (its parenthesis left open for the
    figure)."""
    if city == 'melbourne':
        L = Cm.vista(root)['walkLegs']['weekday']
        return 1000 * L['legKm'] / L['legs'], "VISTA's mean weekday walking leg (totals.json"
    T = Cm.totals(city, root)
    g = next(a for a in T['areas'] if a['kind'] == 'gccsa'); y = sorted(g['years'])[-1]
    return 1000 * g['years'][y]['trips']['walkLeg']['km'], f"the Household Travel Survey's mean walking leg in Greater Sydney ({y}"


def targets(inp, P, root):
    """{class: (mean walk in metres, what it rests on)} for the rail, tram and bus stops of the run."""
    if inp.city in VISTA_CITIES:
        v = vista_access(os.path.join(root, '.geo', 'dl', 'ends', 'vista'))
        if v and all(c in v for c in ('rail', 'tram', 'bus')):
            w = v['rail']['waves']; w = w[0] if len(w) == 1 else f'{w[0]} to {w[-1]}'
            return {c: (v[c]['meanM'], f"VISTA {w} (Department of Transport and Planning, Victoria; CC BY 4.0): weekday walking legs "
                                       f"next to a {dict(rail='train', tram='tram', bus='bus')[c]} leg, from the unit records "
                                       f"({v[c]['legs']:,} legs; walks between two services left out)") for c in ('rail', 'tram', 'bus')}
    leg, said = survey_leg(inp.city, root)
    ratio = {'rail': P['reach']['toTrain']['median']['value'], 'tram': P['reach']['toBusTram']['mean']['value'], 'bus': P['reach']['toBusTram']['mean']['value']}
    S = inp.stops; vol = S.day('alight') + S.day('board')
    n = {c: float(vol[S.cls == c].sum()) for c in ratio}
    k = leg * sum(n.values()) / sum(n[c] * ratio[c] for c in ratio)
    return {c: (round(k * ratio[c]), f"{said}, {round(leg)} m) over all stops, with a walk to a train {ratio['rail']}/{ratio['bus']} "
                                     f"times one to a bus or tram (Daniels and Mulley 2013)") for c in ratio}
