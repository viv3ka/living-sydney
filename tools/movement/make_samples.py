"""Writes the small valid and invalid samples of each file in the contract into tests/fixtures/movement/samples, which
tests/movement.test.ts checks shared/movement/validate.ts against. Every value is invented for shape, not data.
    python tools/movement/make_samples.py tests/fixtures/movement/samples"""
import json, sys, base64
out = sys.argv[1]
def w(name, x):
    with open(f'{out}/{name}', 'w') as f: f.write(json.dumps(x, indent=1) + '\n')
N = [None] * 24
peak = [None]*7 + [310, 420, 280] + [None]*6 + [260, 390, 300] + [None]*5
hours = [3, 1, 1, 0, 1, 4, 20, 90, 210, 140, 110, 130, 160, 150, 120, 130, 190, 240, 150, 90, 60, 40, 20, 8]
fwd = [0.5]*7 + [0.7, 0.72, 0.66] + [0.5]*6 + [0.35, 0.3, 0.38] + [0.5]*5
w('counts.valid.json', {
  'sources': [
    {'id': 'com-pedestrian-hourly', 'name': 'City of Melbourne', 'method': 'automatic', 'licence': 'CC BY 4.0'},
    {'id': 'example-survey', 'name': 'An example survey', 'method': 'manual', 'licence': 'CC BY 4.0'}],
  'sites': [
    {'id': 'com-pedestrian-hourly:4', 'src': 0, 'mode': 'walk', 'name': 'An example counter', 'lat': -37.81, 'lon': 144.96,
     'period': ['2025-12', '2026-11'], 'weekday': hours, 'saturday': hours, 'sunday': hours, 'days': [250, 52, 52],
     'dirs': None, 'forward': N},
    {'id': 'example-survey:7', 'src': 1, 'mode': 'ride', 'name': 'An example survey site', 'lat': -37.80, 'lon': 144.97,
     'period': ['2026-03', '2026-03'], 'weekday': peak, 'saturday': N, 'sunday': N, 'days': [1, 0, 0],
     'dirs': ['north', 'south'], 'forward': [None if v is None else f for v, f in zip(peak, fwd)]}]})
bad_hours = list(hours); bad_hours[3] = -1
w('counts.invalid.json', {
  'sources': [{'id': 'com-pedestrian-hourly', 'name': 'City of Melbourne', 'method': 'automatic', 'licence': 'CC BY-NC 4.0'}],
  'sites': [
    {'id': 'pedestrian:4', 'src': 0, 'mode': 'run', 'name': 'An example counter', 'lat': -33.87, 'lon': 151.21,
     'period': ['2026-11', '2025-12'], 'weekday': bad_hours, 'saturday': hours[:23], 'sunday': hours, 'days': [250, 0, 52],
     'dirs': None, 'forward': fwd},
    {'id': 'pedestrian:4', 'src': 3, 'mode': 'walk', 'name': 'Its twin', 'lat': -37.81, 'lon': 144.96,
     'period': ['2025-12', '2026-11'], 'weekday': N, 'saturday': N, 'sunday': N, 'days': [10, 0, 0], 'dirs': ['east', 'east'], 'forward': N}]})

prof = lambda src, basis, h: {'weekday': h, 'saturday': h, 'sunday': N, 'src': src, 'basis': basis}
cats = ['EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL', 'NOT_ACCEPTING_PASSENGERS']
share = [0.1, 0.5, 0.3, 0.1, 0, 0, 0]
w('stations.valid.json', {
  'asof': '2026-12',
  'sources': [{'id': 'example-entries', 'name': 'An example of station counts', 'licence': 'CC BY 4.0', 'asof': '2025'}],
  'stations': [{'id': '2000', 'kind': 'station', 'name': 'An example station', 'modes': ['suburban', 'metro'],
                'feeds': [{'adapter': 'tfnsw-trains', 'ids': ['2000', '200060'], 'names': ['Example Station']}],
                'lat': -33.88, 'lon': 151.21, 'nodes': [12, 2147483647],
                'alight': prof(0, 'count', hours), 'perService': prof(0, 'spread', [v / 10 for v in hours])}],
  'fullness': {'categories': cats,
               'people': {'suburban': {'range': [[0, 0], [1, 400], [400, 700], [700, 900], [900, 1200], None, None], 'src': 0}},
               'lines': [{'line': 'T1', 'mode': 'suburban', 'weekday': [share] * 24, 'saturday': [None] * 24, 'sunday': [None] * 24,
                          'reports': 1200, 'src': 0}]}})
w('stations.invalid.json', {
  'asof': '2026-12',
  'sources': [{'id': 'example-entries', 'name': 'An example of station counts', 'licence': 'CC BY 4.0', 'asof': '2025'}],
  'stations': [{'id': '2000', 'kind': 'platform', 'name': 'An example station', 'modes': [],
                'feeds': [{'adapter': 'tfnsw-trains', 'ids': ['2000'], 'names': ['Example Station']}],
                'lat': -33.88, 'lon': 151.21, 'nodes': [4294967295],
                'alight': {**prof(0, 'guess', hours)}, 'perService': prof(2, 'spread', hours)}],
  'fullness': {'categories': cats[:6],
               'people': {'suburban': {'range': [[400, 1], None, None, None, None, None, None], 'src': 0}},
               'lines': [{'line': 'T1', 'mode': 'suburban', 'weekday': [[0.5, 0.6, 0, 0, 0, 0, 0]] + [share] * 23, 'saturday': [None] * 24,
                          'sunday': [None] * 24, 'reports': 1200, 'src': 0}]}})

day = [v / sum(hours) for v in hours]
day[-1] += 1 - sum(day)
tidal = [0]*6 + [1, 1, 1, 0.5] + [0]*6 + [-0.5, -1, -1, -0.5] + [0]*4
cls = {'key': 'walk-centre-weekday', 'mode': 'walk', 'weekday': day, 'saturday': day, 'sunday': day,
       'level': {'saturday': 0.8, 'sunday': 0.6}, 'tidal': tidal, 'daylight': 0.0, 'weather': 'utility'}
w('movement.valid.json', {
  'asof': '2026-12', 'volume': {'per': 14},
  'sources': [None, {'id': 'model', 'kind': 'model', 'name': 'The model'},
              {'id': 'com-pedestrian-hourly', 'kind': 'count', 'name': 'City of Melbourne', 'asof': '2026', 'licence': 'CC BY 4.0'},
              # a source judged apart from the fit, with its own test (the orchestrator's decision 5 of 8 December 2026)
              {'id': 'model:walks-for-their-own-sake', 'kind': 'model', 'name': 'walks for their own sake',
               'fit': {'sites': 6, 'withinTwo': 1, 'withinThree': 2, 'median': 0.13, 'how': "The model lays the walkers on these paths from the walks for recreation that Victoria's household travel survey records, and keeps the counts on them apart from its fit, as a test."}}],
  'classes': [None, cls, {**cls, 'key': 'ride-centre-weekday', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.12, 'scooterBasis': 'observed'}],
  # `how` is the sentence a visitor reads, `terms` the record's terms, which the page does not show; a mode without a
  # sentence (riding until its round) carries no `how` (the contract's amendment of 8 December 2026, the round on the words)
  'fit': {'walk': {'sites': 40, 'withinTwo': 31, 'withinThree': 37, 'bands': [{'under': 100, 'sites': 12, 'withinTwo': 7}],
                   'how': 'The model is fitted to walking counted on streets in the City of Melbourne.', 'terms': 'Within two: between half and twice the count.'},
          'ride': {'sites': 20, 'withinTwo': 9, 'withinThree': 14, 'bands': [{'under': 300, 'sites': 20, 'withinTwo': 9}], 'terms': 'Within two: between half and twice the count.'}}})
w('movement.invalid.json', {
  'asof': '2026-12', 'volume': {'per': 10},
  'sources': [{'id': 'model', 'kind': 'model', 'name': 'The model'},
              {'id': 'model:apart', 'kind': 'model', 'name': 'walks apart', 'fit': {'sites': 6, 'withinTwo': 3, 'withinThree': 2, 'median': -0.5, 'how': ''}}],
  'classes': [None, {**cls, 'weekday': [v * 2 for v in day], 'tidal': [2] + tidal[1:], 'daylight': 1.5, 'weather': 'shopping', 'scooter': 0.3},
              {**cls, 'mode': 'run'}, {**cls, 'key': 'ride-centre-weekday', 'mode': 'ride', 'scooter': 1.5, 'scooterBasis': 'observed'}],
  'fit': {'walk': {'sites': 40, 'withinTwo': 38, 'withinThree': 37, 'bands': [], 'how': 'held out one site in five', 'terms': ''}, 'ride': {}}})

# What a class may carry since Viveka's answers of 7 December 2026 (workstream R): `children`, a walking class's share of children
# at each hour of a school day (answer 4), and `scooterBasis` beside a riding class's `scooter` share (answer 5).
kids = [0]*8 + [0.35, 0.1] + [0]*5 + [0.3, 0.12] + [0]*7
w('movement.optional.valid.json', {
  'asof': '2026-12', 'volume': {'per': 14}, 'sources': [None, {'id': 'model', 'kind': 'model', 'name': 'The model'}],
  'classes': [None, {**cls, 'key': 'walk-school', 'children': kids},
              {**cls, 'key': 'ride-lane-counted', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.04, 'scooterBasis': 'observed'},
              {**cls, 'key': 'ride-path-survey', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.07, 'scooterBasis': 'estimated'},
              {**cls, 'key': 'ride-street-guess', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.038, 'scooterBasis': 'representative'}],
  'fit': {'walk': {}, 'ride': {}}})
w('movement.optional.invalid.json', {
  'asof': '2026-12', 'volume': {'per': 14}, 'sources': [None, {'id': 'model', 'kind': 'model', 'name': 'The model'}],
  'classes': [None, {**cls, 'key': 'walk-school', 'children': kids[:23]},
              {**cls, 'key': 'walk-school-2', 'children': [1.2] + kids[1:]},
              {**cls, 'key': 'ride-children', 'mode': 'ride', 'weather': 'commute', 'children': kids},
              {**cls, 'key': 'ride-no-basis', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.04},
              {**cls, 'key': 'ride-basis-guessed', 'mode': 'ride', 'weather': 'commute', 'scooter': 0.04, 'scooterBasis': 'guess'},
              {**cls, 'key': 'ride-basis-alone', 'mode': 'ride', 'weather': 'commute', 'scooterBasis': 'observed'}],
  'fit': {'walk': {}, 'ride': {}}})

b = lambda n, v=0: base64.b64encode(bytes([v] * n)).decode()
w('reading.valid.json', {
  't': 1796000000000, 'day': 'weekday', 'school': True, 'sun': [6.1, 19.9],
  'walk': {'commute': 0.95, 'utility': 0.8, 'recreation': 0.55, 'why': 'rain, 3 mm an hour'}, 'ride': {},
  'field': {'walk': {'x0': -2000, 'z0': -1500, 'cell': 250, 'w': 4, 'h': 3, 'ratio': b(12, 128), 'trust': b(12, 40), 'from': b(12, 1)}},
  'pulses': [{'station': '2000', 't': 1796000000000, 'n': 420, 'full': 1.3, 'why': 'an example train, fuller than usual'}]})
w('reading.invalid.json', {
  't': 1796000000000, 'day': 'tuesday', 'school': 'yes', 'sun': [19.9, 6.1],
  'walk': {'commute': -1, 'shopping': 0.8}, 'ride': {},
  'field': {'walk': {'x0': -2000, 'z0': -1500, 'cell': 250, 'w': 4, 'h': 3, 'ratio': b(11, 128), 'trust': 'not base64!', 'from': b(12, 3)}},
  'pulses': [{'station': '2000', 't': 1796000000000, 'n': 420}]})

# What a counts file may carry beside the hours (workstream C, the amendments of 7 December 2026): a weekend day the source does
# not name, daily means where it gives no hours (with each direction's share), the e-scooters within a riding site's means, and words on sources and sites.
day_sum = sum(hours)
scoot = [None if v is None else round(v * 0.05, 2) for v in peak]
w('counts.optional.valid.json', {
  'sources': [
    {'id': 'example-survey', 'name': 'An example survey', 'method': 'manual', 'licence': 'CC BY 4.0', 'asof': '2026-03',
     'note': 'Each hour is ten minutes counted and multiplied by six.'},
    {'id': 'example-counter', 'name': 'An example counter', 'method': 'automatic', 'licence': 'CC BY', 'asof': '2021'}],
  'sites': [
    {'id': 'example-survey:1', 'src': 0, 'mode': 'walk', 'name': 'A weekday and an unnamed weekend day', 'lat': -37.81, 'lon': 144.96,
     'period': ['2024-10', '2026-03'], 'weekday': hours, 'saturday': N, 'sunday': N, 'days': [4, 0, 0], 'dirs': None, 'forward': N,
     'weekend': hours, 'weekendDays': 4},
    {'id': 'example-counter:2', 'src': 1, 'mode': 'ride', 'name': 'Daily totals only', 'lat': -37.82, 'lon': 144.97,
     'period': ['2019-01', '2019-12'], 'weekday': N, 'saturday': N, 'sunday': N, 'days': [0, 0, 0], 'dirs': ['north', 'south'], 'forward': N,
     'daily': {'weekday': 540, 'saturday': 610, 'sunday': None, 'days': [240, 50, 0], 'forward': [0.52, 0.47, None]}, 'on': 'shared path'},
    {'id': 'example-counter:3', 'src': 1, 'mode': 'walk', 'name': 'Hours and daily means that agree', 'lat': -37.82, 'lon': 144.98,
     'period': ['2019-01', '2019-12'], 'weekday': hours, 'saturday': N, 'sunday': N, 'days': [200, 0, 0], 'dirs': None, 'forward': N,
     'daily': {'weekday': day_sum, 'saturday': None, 'sunday': None, 'days': [200, 0, 0]}},
    {'id': 'example-counter:4', 'src': 1, 'mode': 'walk', 'name': 'Hours and daily means far apart: a warning, not a failure', 'lat': -37.83, 'lon': 144.98,
     'period': ['2019-01', '2019-12'], 'weekday': hours, 'saturday': N, 'sunday': N, 'days': [200, 0, 0], 'dirs': None, 'forward': N,
     'daily': {'weekday': day_sum * 2, 'saturday': None, 'sunday': None, 'days': [200, 0, 0]}},
    {'id': 'example-survey:5', 'src': 0, 'mode': 'ride', 'name': 'Riders, with the scooters among them', 'lat': -37.80, 'lon': 144.97,
     'period': ['2026-03', '2026-03'], 'weekday': peak, 'saturday': N, 'sunday': N, 'days': [1, 0, 0], 'dirs': None, 'forward': N,
     'scooters': {'weekday': scoot, 'saturday': N, 'sunday': N}, 'on': 'cycle lane', 'purpose': 'commuter', 'note': 'An example.'}]})
too_many = list(scoot); too_many[8] = 500
w('counts.optional.invalid.json', {
  'sources': [{'id': 'example-survey', 'name': 'An example survey', 'method': 'manual', 'licence': 'CC BY 4.0', 'asof': 'spring 2026', 'note': ''}],
  'sites': [
    {'id': 'example-survey:1', 'src': 0, 'mode': 'walk', 'name': 'A weekend beside a Saturday', 'lat': -37.81, 'lon': 144.96,
     'period': ['2024-10', '2026-03'], 'weekday': hours, 'saturday': hours, 'sunday': N, 'days': [4, 4, 0], 'dirs': None, 'forward': N,
     'weekend': hours, 'weekendDays': 4},
    {'id': 'example-survey:2', 'src': 0, 'mode': 'walk', 'name': 'A weekend counted on no day', 'lat': -37.81, 'lon': 144.96,
     'period': ['2024-10', '2026-03'], 'weekday': hours, 'saturday': N, 'sunday': N, 'days': [4, 0, 0], 'dirs': None, 'forward': N,
     'weekend': hours, 'weekendDays': 0},
    {'id': 'example-survey:3', 'src': 0, 'mode': 'ride', 'name': 'Daily means that break the rules', 'lat': -37.82, 'lon': 144.97,
     'period': ['2019-01', '2019-12'], 'weekday': N, 'saturday': N, 'sunday': N, 'days': [0, 0, 0], 'dirs': None, 'forward': N,
     'daily': {'weekday': None, 'saturday': 0, 'sunday': -3, 'days': [240, 0, 50], 'forward': [0.5, 1.2, None]}},
    {'id': 'example-survey:4', 'src': 0, 'mode': 'ride', 'name': 'Counted on no day at all', 'lat': -37.82, 'lon': 144.97,
     'period': ['2019-01', '2019-12'], 'weekday': N, 'saturday': N, 'sunday': N, 'days': [0, 0, 0], 'dirs': None, 'forward': N},
    {'id': 'example-survey:5', 'src': 0, 'mode': 'walk', 'name': 'Scooters on foot, and more of them than riders', 'lat': -37.80, 'lon': 144.97,
     'period': ['2026-03', '2026-03'], 'weekday': peak, 'saturday': N, 'sunday': N, 'days': [1, 0, 0], 'dirs': None, 'forward': N,
     'scooters': {'weekday': [0.5] + too_many[1:7] + [None] + too_many[8:], 'saturday': N, 'sunday': N}, 'on': ''}]})

# A live counter's weekday means by day of the week, and its feed's spread (workstream C, the amendment of 8 December 2026).
r1 = lambda x: round(x, 2 if x < 10 else 1)
by = {'monday': [r1(v * 0.9) for v in hours], 'tuesday': hours, 'wednesday': hours, 'thursday': hours, 'friday': [r1(v * 1.1) for v in hours],
      'days': [10, 10, 10, 10, 10]}
row = lambda d: [round(0.08 + 0.01 * d + (0.1 if h < 6 else 0), 3) for h in range(24)]
spread = {'mean': [[1.0] * 24 for _ in range(7)], 'sd': [row(d) for d in range(7)], 'weeks': [[50] * 24 for _ in range(5)] + [[51] * 24, [49] * 24], 'period': ['2025-12-07', '2026-12-06']}
w('counts.weekdays.valid.json', {
  'sources': [{'id': 'example-counter', 'name': 'An example of a live counter', 'method': 'automatic', 'licence': 'CC BY 4.0', 'asof': '2026-12',
               'spread': {'walk': spread}}],
  'sites': [
    {'id': 'example-counter:1', 'src': 0, 'mode': 'walk', 'name': 'Quieter on Mondays, busier on Fridays', 'lat': -37.81, 'lon': 144.96,
     'period': ['2025-12', '2026-12'], 'weekday': hours, 'saturday': hours, 'sunday': hours, 'days': [50, 51, 49], 'dirs': None, 'forward': N,
     'byWeekday': by}]})
off = dict(by, monday=list(by['monday']), days=[10, 10, 10, 10, 9]); off['monday'][8] = 400
lone = [None] * 24; lone[3] = 2
gaps = [None] * 24; gaps[8] = 210
bad_spread = {'mean': [[1.0] * 24 for _ in range(7)], 'sd': [row(d) for d in range(6)], 'weeks': [[50] * 24 for _ in range(7)], 'period': ['2026-12-06', '2025-12-07']}
null_sd = {'mean': [[1.0] * 24 for _ in range(7)], 'sd': [row(d) for d in range(7)], 'weeks': [[50] * 24 for _ in range(7)]}
null_sd['sd'][0] = [None] + row(0)[1:]; null_sd['weeks'][6] = [1] + [49] * 23
null_sd['mean'][1] = [None] + [1.0] * 23; null_sd['mean'][2] = [-0.5] + [1.0] * 23
w('counts.weekdays.invalid.json', {
  'sources': [{'id': 'example-counter', 'name': 'An example of a live counter', 'method': 'automatic', 'licence': 'CC BY 4.0', 'asof': '2026-12',
               'spread': {'walk': null_sd, 'ride': bad_spread, 'swim': spread}}],
  'sites': [
    {'id': 'example-counter:1', 'src': 0, 'mode': 'walk', 'name': 'Days that do not sum to the weekdays', 'lat': -37.81, 'lon': 144.96,
     'period': ['2025-12', '2026-12'], 'weekday': hours, 'saturday': hours, 'sunday': hours, 'days': [50, 51, 49], 'dirs': None, 'forward': N,
     'byWeekday': off},
    {'id': 'example-counter:2', 'src': 0, 'mode': 'walk', 'name': 'A Monday far from the weekdays, and a Friday counted on no day', 'lat': -37.81, 'lon': 144.96,
     'period': ['2025-12', '2026-12'], 'weekday': gaps, 'saturday': N, 'sunday': N, 'days': [40, 0, 0], 'dirs': None, 'forward': N,
     'byWeekday': {'monday': [None] * 8 + [400] + [None] * 15, 'tuesday': lone[:8] + [210] + lone[9:], 'wednesday': gaps, 'thursday': gaps, 'friday': gaps,
                   'days': [10, 10, 10, 10, 0]}}]})
