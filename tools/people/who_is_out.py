"""Who is on foot, by kind of place, day and time, from the Victorian Integrated Survey of Travel and Activity (VISTA), the
waves of 2022-23 to 2024-25: minutes walked, weighted, including the walks to and from trains, trams and buses.

    python3 tools/people/who_is_out.py <folder with trips_vista_*.csv and person_vista_*.csv>  > web/src/engine/folk/out.json

CC BY 4.0, Department of Transport and Planning, Victoria. tools/movement/endslib/sources.py says where the files come from.
No record of any person leaves here, only shares of groups."""
import collections as C, csv, json, sys

WAVES = ('2022_2023', '2023_2024', '2024_2025')
#: the parts of the day, by the hour each begins
PARTS = [5, 7, 9, 12, 14, 16, 19, 22]
PLACES = ('centre', 'shops', 'park', 'homes')
#: who: somebody at work or on the way; a child with an adult of the household, or without; an adult with such a child, under 60 or
#: over; and everybody else by age
WHO = ('worker', 'childWith', 'childAlone', 'parent', 'grandparent', 'youth', 'adult', 'middle', 'old')
def num(s):
    try: return float(s.replace(',', ''))
    except (ValueError, AttributeError): return 0.0  # "Not applicable", "Missing"


def main(d):
    people, trips = {}, []
    for w in WAVES:
        for r in csv.DictReader(open(f'{d}/person_vista_{w}.csv', encoding='utf-8-sig')): people[r['persid']] = r
        t = list(csv.DictReader(open(f'{d}/trips_vista_{w}.csv', encoding='utf-8-sig')))
        mean = sum(num(r['trippoststratweight']) for r in t) / len(t)
        for r in t: r['w'] = num(r['trippoststratweight']) / mean
        trips += t
    age = lambda p: int(people[p]['agegroup'].split('-')[0].rstrip('+')) if p in people and people[p]['agegroup'][0].isdigit() else None
    together = C.defaultdict(list)  # the household's people who set out at the same minute for the same kind of place
    for r in trips: together[(r['hhid'], r['startime'], r['destplace1'], r['dayType'])].append(r['persid'])
    cell = {(p, day, k): (C.Counter(), C.Counter()) for p in PLACES for day in ('Weekday', 'Weekend') for k in range(len(PARTS))}
    kids, ages = C.Counter(), {'centre': C.Counter(), 'else': C.Counter()}
    for r in trips:
        if 'MELB' not in r['homesubregion_ASGS'] and r['homeregion_ASGS'] != 'Greater Melbourne': continue
        a, t = age(r['persid']), num(r['startime'])
        if a is None: continue
        ends, stages = (r['origplace1'], r['destplace1']), [(r[f'mode{i}'], num(r[f'time{i}'])) for i in range(1, 10)]
        mates = [age(p) for p in together[(r['hhid'], r['startime'], r['destplace1'], r['dayType'])] if p != r['persid']]
        grown, small = [x for x in mates if x is not None and x >= 20], [x for x in mates if x is not None and x < 15]
        work = r['trippurp'] == 'Work Related' or 'Place of work' in ends
        who = ('childWith' if grown else 'childAlone') if a < 15 else 'grandparent' if small and a >= 60 else 'parent' if small and a >= 20 else 'worker' if work else 'youth' if a < 25 else 'adult' if a < 45 else 'middle' if a < 65 else 'old'
        city = [r['origlga'] == 'Melbourne (C)', r['destlga'] == 'Melbourne (C)']
        on_foot = [i for i, (m, _) in enumerate(stages) if m == 'Walking']
        at = t
        last = max((i for i, (m, x) in enumerate(stages) if x > 0), default=0)
        for i, (m, mins) in enumerate(stages):
            if m == 'Walking' and mins > 0:
                h = ((at + mins / 2) / 60) % 24; k = next((j for j in range(len(PARTS) - 1, -1, -1) if h >= PARTS[j]), len(PARTS) - 1)
                # a walk that is part of a longer journey is near that journey's start or its end
                near = [0, 1] if last == 0 else [0] if i == 0 else [1] if i == last else []
                places = set()
                for e in near:
                    if city[e]: places.add('centre')
                    elif ends[e] in ('Retail venue', 'Personal services', 'Entertainment venue'): places.add('shops')
                    elif ends[e] == 'Accommodation': places.add('homes')
                    if ends[e] in ('Outdoor feature', 'Sport and Recreation venue'): places.add('park')
                if not last and r['trippurp'] == 'Recreational' and ends == ('Accommodation', 'Accommodation'): places.add('park')
                for p in places:
                    c, n = cell[(p, r['dayType'], k)]; c[who] += r['w'] * mins; n[who] += 1
                if who == 'worker': ages['centre' if 'centre' in places else 'else']['youth' if a < 25 else 'adult' if a < 45 else 'middle' if a < 65 else 'old'] += r['w'] * mins
                if a < 10: kids['with' if grown else 'without'] += r['w'] * mins
            at += mins
    out = {'source': 'VISTA 2022-23 to 2024-25, Department of Transport and Planning, Victoria, CC BY 4.0', 'parts': PARTS, 'who': WHO, 'places': {}}
    for p in PLACES:
        out['places'][p] = {}
        for day in ('Weekday', 'Weekend'):
            rows, ns, busy = [], [], []
            whole = C.Counter()
            for k in range(len(PARTS)): whole.update(cell[(p, day, k)][0])
            W = sum(whole.values())
            for k in range(len(PARTS)):
                c, n = cell[(p, day, k)]; N, s = sum(n.values()), sum(c.values())
                # a cell with few walks behind it leans on the same place's whole day, by as much as thirty walks would weigh
                rows.append([round(100 * ((c[w] / s if s else 0) * N + 30 * whole[w] / W) / (N + 30), 1) for w in WHO]); ns.append(N)
                busy.append(s / ((PARTS[k + 1] if k + 1 < len(PARTS) else 29) - PARTS[k]))
            out['places'][p][day.lower()] = {'shares': rows, 'walks': ns, 'busy': [round(b / max(busy), 2) for b in busy]}
    out['under10WithHouseholdAdult'] = round(kids['with'] / sum(kids.values()), 3)
    out['workers'] = {p: [round(100 * c[k] / sum(c.values()), 1) for k in ('youth', 'adult', 'middle', 'old')] for p, c in ages.items()}
    # one line a row
    import re
    print(re.sub(r'\[\s+([^\[\]]+?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m[1]) + ']', json.dumps(out, indent=1)))
    for p in PLACES:
        for day in ('weekday', 'weekend'):
            print(f'\n{p}, {day}\n{"":8}' + ''.join(f'{w:>12}' for w in WHO) + '  walks', file=sys.stderr)
            o = out['places'][p][day]
            for k, h in enumerate(PARTS): print(f'{h:>5}h  ' + ''.join(f'{x:>12}' for x in o['shares'][k]) + f'{o["walks"][k]:>7}', file=sys.stderr)


main(sys.argv[1])
