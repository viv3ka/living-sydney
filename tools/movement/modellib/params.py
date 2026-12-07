"""The model's lines in shared/movement/parameters.json (section `model`): the decays it finds for the walks to stops, by city,
and the choices it makes that no source supports (null, with why and the fallback it uses), so that the file says what the
model rests on. Written by `python tools/movement/model.py CITY --parameters`; the stops' decays change with the network, so
rerun it after a rebake.
"""
import json, os

from . import network as N
from . import fit as F, week as W, assign as A

STOP_SRC = {
    'rail': ('reach.toTrain.median', 'median', 'Daniels and Mulley 2013\'s median walk from home to a train (reach.toTrain.median)'),
    'tram': ('reach.toBusTram.mean', 'mean', 'the report\'s mean walk to a bus or tram stop (reach.toBusTram.mean)'),
    'bus': ('reach.toBusTram.mean', 'mean', 'the report\'s mean walk to a bus or tram stop (reach.toBusTram.mean)'),
}


def assumed(fallback, why, src, unit=None, note=None):
    p = {'value': None}
    if unit: p['unit'] = unit
    p |= {'src': src, 'standing': 'assumed', 'why': why, 'fallback': fallback}
    if note: p['note'] = note
    return p


def choices():
    """The choices the model makes without a source: the same in both cities."""
    M = 'workstream M, tools/movement/modellib'
    return {
        'routeNoise': assumed([1.0, 1.0 + A.NOISE], 'Sevtsuk, Basu and Chancey enumerate every route within the detour ratio; the model draws, for each batch of origins, every link\'s cost times a factor uniform between one and the detour ratio and takes the shortest, so routes spread over the near-shortest ones. No source gives how walkers and riders choose among them',
                              f'{M}/assign.py (NOISE), bounded by reach.betweenness.detour', note='a factor of the link\'s cost'),
        'ridePreference': assumed({'kind': dict(A.RIDE_PREF), 'streetByClassBeside': {str(k): v for k, v in A.RIDE_STREET.items()}},
                                  'Broach, Dill and Gliebe 2012 value an off-street path at about a quarter less distance and a bicycle boulevard at a sixth less, read in an abstract and at second hand; the factors for busy streets are the model\'s guess',
                                  f'{M}/assign.py (RIDE_PREF, RIDE_STREET)', unit='a factor on a ride\'s time'),
        'pushAcross': assumed({'pace': A.PUSH, 'withinM': A.PUSH_M}, 'the bake opens a link to riding only where its bicycle tag says so; the model lets a rider walk a bicycle, at walking pace (four times a level ride\'s cost a metre), along any walk of up to 30 m between riding links, so that an untagged crossing or connector is no wall. No source gives how far riders will walk a bicycle',
                              f'{M}/assign.py (PUSH, PUSH_M, push_gaps)', unit='a factor on a metre ridden; metres'),
        'shoreAsPark': assumed(20, 'no survey gives how strongly a metre of shore or of walking track draws people out for recreation against a square metre of park',
                               f'{M}/components.py (walk.recreation, ride.recreation)', unit='m2 of park a metre'),
        'visitorsToFood': assumed(0.1, 'no survey follows visitors; the model sends them between the places they go and, at a tenth of a place\'s weight, to each place to eat nearby',
                                  f'{M}/components.py (walk.visitors)', unit='a place to eat against a place visitors go'),
        'visitorsInDaylight': assumed(0.5, 'half of the walks between the places visitors go are taken as walks that keep to daylight (the class\'s daylight share), since nobody has counted when visitors walk',
                                      f'{M}/components.py (walk.visitors)', unit='share'),
        'workReturn': assumed(2, 'the Census counts journeys to work on one day, one way; the model lays each as a walk or ride out before noon and one back after, the same way',
                              f'{M}/components.py (walk.work, ride.work)', unit='trips a journey'),
        'escortAsSchool': assumed('education and escort', 'VISTA\'s walks to accompany someone are laid with the walks to school, to the schools, since most escort walks on a weekday morning are to school; no source splits them by destination',
                                  f'{M}/components.py (walk.school)'),
        'correctionFade': assumed(int(W.FADE_M), 'no source gives how far along the network a count\'s correction should reach; the model fades the ratio of count to model as exp(-d / 250 m)',
                                  f'{M}/week.py (FADE_M)', unit='m'),
        'correctionReach': assumed(int(W.FADE_MAX), 'the same: the correction stops at 1 km along the network', f'{M}/week.py (FADE_MAX)', unit='m'),
        'correctionLimit': assumed(int(W.RATIO_LIMIT), 'no source; a count\'s ratio is held between a quarter and four on the links round it (its own links take it in full), and a link round it is moved toward the count and never past it', f'{M}/week.py (RATIO_LIMIT)', unit='ratio'),
        'tiedAt': assumed(W.TIED_AT, 'a link whose correction weighs at least this much is marked tied to its count rather than estimated', f'{M}/week.py (TIED_AT)', unit='weight'),
        'leaveOutTogether': assumed(int(F.CLUSTER_M), 'the plan asks that neighbours be left out together; the model takes neighbours as sites within 250 m of every other in their group (complete linkage)',
                                    f'{M}/fit.py (CLUSTER_M)', unit='m'),
        'borrowBelow': assumed(F.MIN_SITES, 'a band fitted on fewer counted sites than this takes the other city\'s scales for it (Sydney\'s weekday bicycle counts cover 6 to 9 am and 4 to 7 pm only)',
                               f'{M}/fit.py (MIN_SITES)', unit='sites'),
        'surveyKmWithin': assumed(2, 'a form of the fit is kept only if the kilometres it lays over the city on a weekday come within this factor of the survey\'s: the plan sets the survey totals as constraints and measures a fit by the factor of two',
                                  'workstream M, tools/movement/model.py (KM_WITHIN)', unit='factor'),
        'surveyKmWeight': assumed(100, 'the sum form\'s fit holds the city\'s kilometres in each band to the survey\'s, weighted at this many times the sites\' whole weighted count, so that the sites cannot buy more than about a percent of it',
                                  f'{M}/fit.py (KM_WEIGHT)', unit='times'),
        'classes': assumed({'walk': 48, 'ride': 24}, 'how finely the page\'s week tells links apart is a choice, under the contract\'s 256', 'workstream M, tools/movement/model.py (make_week)', unit='classes'),
    }


def _text(o, ind):
    """The file's own layout: a parameter on one line, the objects round it one key a line, indented by one space a level."""
    if 'standing' in o: return json.dumps(o, ensure_ascii=False)
    pad = ' ' * (ind + 1)
    return '{\n' + ',\n'.join(f'{pad}{json.dumps(k)}: {_text(v, ind + 1)}' for k, v in o.items()) + '\n' + ' ' * ind + '}'


def record(city, calib, root=N.ROOT):
    """Write the city's stops' decays and the shared choices into parameters.json's `model` section, the file's last, leaving
    every other line as it was. Returns the city's decays."""
    path = os.path.join(root, 'shared', 'movement', 'parameters.json')
    with open(path, encoding='utf-8') as f: text = f.read()
    P = json.loads(text); m = P.get('model', {})
    dec = m.setdefault('stopDecay', {}).setdefault(city, {})
    trips = m.setdefault('tripDecay', {}).setdefault(city, {})
    for key, b in calib.items():
        if key.endswith('.how'): continue
        how = calib[key + '.how']; cls = key.split('.', 1)[1]
        if cls not in STOP_SRC or not key.startswith('walk.'):
            trips[key] = {'value': round(float(b), 3), 'unit': 'per km',
                          'src': f'computed by workstream M (tools/movement/model.py --parameters): the decay exp(-beta d) at which {key}\'s trips from {city.capitalize()}\'s homes, on the baked network, have the survey\'s mean length, {how["target"]} m ({how.get("basis")}); the mean came out at {how["tries"][-1][1]} m',
                          'standing': 'computed'}
            continue
        ref, what, said = STOP_SRC[cls]
        dec[cls] = {'value': round(float(b), 3), 'unit': 'per km',
                    'src': f'computed by workstream M (tools/movement/model.py --parameters): the decay exp(-beta d) at which walks between {city.capitalize()}\'s {cls} stops and the homes and jobs round them, on the baked network, have {said}, {how["target"]} m; the {what} came out at {how["tries"][-1][1]} m',
                    'standing': 'computed'}
    m = {'stopDecay': m['stopDecay'], 'tripDecay': m['tripDecay']} | choices()
    head = text[:text.index(',\n "model": {')] if '\n "model": {' in text else text.rstrip()[:-1].rstrip()
    out = head + ',\n "model": ' + _text(m, 1) + '\n}\n'
    P2 = json.loads(out); P.pop('model', None); P2m = P2.pop('model')
    if P2 != P or P2m != m: raise ValueError('parameters.json would change outside its model section')
    with open(path, 'w', encoding='utf-8') as f: f.write(out)
    return dec
