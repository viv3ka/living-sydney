"""Measures what the rule in shared/movement/quality.ts rests on (workstream Q of docs/ACTIVE_TRAVEL_PLAN.md), and prints every
figure its comments and docs/active-travel/handoff-quality.md quote:

    python3 -I tools/movement/quality_measure.py .geo/melbourne/counts/dl/tac .geo/melbourne/counts/dl/q/com-pedestrian-hourly-all.csv \
      [.geo/melbourne/counts/dl/casey-pedestrian-streets.json]

The first argument is a folder of the City of Melbourne's count lines' monthly archive files (YYYY-MM.csv.gz, from the
dataset's archive, archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads); the second the City's
hourly pedestrian counts (com-pedestrian-hourly: location_id, sensing_date, hourday, pedestriancount) over the years to be
measured; the third, if given, the City of Casey's street channels' rows over its portal's window (pedestrian/exports/json, the
fields the adapter asks for). The usual is the adapters' own: the counts table (shared/movement/melbourne/counts.json), the mean for the kind of
day and hour where six such days lie behind it. A public holiday is compared with a working day, as the adapters compare it
(they do not know holidays); holidays are named here (tools/movement/holidays.py) only to report them apart.

Nothing is written. The thresholds are read from the rule itself, so the figures are the rule's as it stands.
"""
import csv
import gzip
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from holidays import holidays  # noqa: E402

TZ = ZoneInfo('Australia/Melbourne')
H = 3600_000
DAY = 24 * H
KIND = {0: 'weekday', 1: 'weekday', 2: 'weekday', 3: 'weekday', 4: 'weekday', 5: 'saturday', 6: 'sunday'}
KI = {'weekday': 0, 'saturday': 1, 'sunday': 2}
FALL = int(datetime(2026, 11, 18, 14, tzinfo=TZ).timestamp() * 1000)


def rule():
    """The rule's numbers, read from shared/movement/quality.ts."""
    text = (ROOT / 'shared/movement/quality.ts').read_text()
    body = text[text.index('export const RULE = {'):]
    body = body[:body.index('} as const')]
    return {k: float(v) for k, v in re.findall(r'^\s*(\w+): ([\d.]+),', body, re.M)}


R = rule()
SITES = {s['id']: s for s in json.loads((ROOT / 'shared/movement/melbourne/counts.json').read_text())['sites']}
HOL = holidays('vic')


_kh = {}


def usual(site_id, t):
    s = SITES.get(site_id)
    if not s:
        return None
    if t not in _kh:
        d = datetime.fromtimestamp(t / 1000, TZ)
        _kh[t] = (KIND[d.weekday()], d.hour)
    k, h = _kh[t]
    v = s[k][h]
    return v if s['days'][KI[k]] >= 6 and v is not None else None


def local(t):
    return datetime.fromtimestamp(t / 1000, TZ)


def label(t):
    return local(t).strftime('%a %-d %b %Y %-I %p').replace(' AM', ' am').replace(' PM', ' pm')


def pct(x):
    return f'{x:.3f}'


# ---- the count lines ----------------------------------------------------------------------------------------------------

def read_lines(folder):
    """{hour (UTC ms): {line: (walking, riding)}} from every month in the folder."""
    hours = defaultdict(dict)
    for f in sorted(Path(folder).glob('*.csv.gz')):
        with gzip.open(f, 'rt', encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh):
                try:
                    t = int(datetime.fromisoformat(r['datetime']).timestamp() * 1000)
                    lid = str(int(r['CountLineId']))
                except (ValueError, KeyError, TypeError):
                    continue
                num = lambda k: float(r.get(k) or 0)  # noqa: E731
                hours[t][lid] = (num('pedestrian'), num('cyclist') + num('escooter'))
    return dict(hours)


def lines(folder):
    hours = read_lines(folder)
    ts = sorted(hours)
    print(f'count lines: {len(ts)} hours with rows, {label(ts[0])} to {label(ts[-1])}')
    last = {}
    feed = []        # (t, counted, usual, holiday)
    per = defaultdict(list)  # line -> [(t, n, u)] for hours it was alive in
    gaps = []
    prev = None
    for t in range(ts[0], ts[-1] + H, H):
        m = hours.get(t)
        if m is None:
            gaps.append(t)
            continue
        for lid in m:
            last[lid] = t
        counted = total = 0.0
        for lid, lt in last.items():
            if t - lt >= DAY:
                continue
            uw, ur = usual(f'com-transport-activity-counts:{lid}:walk', t), usual(f'com-transport-activity-counts:{lid}:ride', t)
            if uw is None and ur is None:
                continue
            w, r = m.get(lid, (0.0, 0.0))
            n = (w if uw is not None else 0) + (r if ur is not None else 0)
            u = (uw or 0) + (ur or 0)
            counted += n
            total += u
            per[lid].append((t, n if lid in m else None, u))
        feed.append((t, counted, total, local(t).date() in HOL))
    # whole hours with no row at all: the feed gone quiet
    runs, start = [], None
    for i, t in enumerate(gaps):
        if start is None:
            start = t
        if i + 1 == len(gaps) or gaps[i + 1] != t + H:
            runs.append((start, (t - start) // H + 1))
            start = None
    print(f'  hours with no row from any line: {len(gaps)}, in runs of', sorted(Counter(n for _, n in runs).items()))
    for s, n in runs:
        if n >= 3:
            print(f'    {n} hours from {label(s)}')

    told = [(t, c, u, hol) for t, c, u, hol in feed if u >= R['feedUsual']]
    before = [(t, c / u, hol) for t, c, u, hol in told if t < FALL]
    after = [(t, c / u, hol) for t, c, u, hol in told if t >= FALL]
    ordinary = [(t, s) for t, s, hol in before if not hol]
    holiday = [(t, s) for t, s, hol in before if hol]
    print(f'  feed hours whose usual is at least {R["feedUsual"]:.0f} people: {len(told)} ({len(before)} before the fall, {len(after)} since)')
    print(f'  before the fall, ordinary days: {len(ordinary)} hours, lowest {pct(min(s for _, s in ordinary))}, '
          f'{sum(s < 0.3 for _, s in ordinary)} under 0.3, {sum(s < R["low"] for _, s in ordinary)} under low ({R["low"]}), '
          f'{100 * sum(s >= R["up"] for _, s in ordinary) / len(ordinary):.1f}% at or above up ({R["up"]})')
    for t, s in ordinary:
        if s < 0.3:
            print(f'    under 0.3: {label(t)}  {pct(s)}')
    lo = min(holiday, key=lambda x: x[1])
    print(f'  before the fall, public holidays: {len(holiday)} hours, lowest {pct(lo[1])} ({label(lo[0])}), '
          f'{sum(s < R["low"] for _, s in holiday)} under low, {sum(s < 0.2 for _, s in holiday)} under 0.2')
    first = next((t, s) for t, s, _ in after)
    rest = [s for _, s, _ in after if s < R['up']]
    print(f'  since the fall: {len(after)} hours, first {label(first[0])} at {pct(first[1])}, median {pct(median(s for _, s, _ in after))}, '
          f'{sum(s >= R["low"] for _, s, _ in after)} at or above low, highest below up {pct(max(rest))}')
    for t, s, _ in after:
        if s >= R['up']:
            print(f'    at or above up: {label(t)}  {pct(s)}')
    near = [(t, s) for t, s, _ in after if s >= R['low']]
    print('    at or above low since the fall:', ', '.join(f'{label(t)} {pct(s)}' for t, s in near[:12]), '…' if len(near) > 12 else '')

    # each line before the fall: silences as deep as the rule's, and the same count hour after hour
    years = sum(len(v) for v in per.values()) / 8760
    print('  each line before the fall, silences by depth (a line-year):', depths({lid: [(n, u) for t, n, u in ser if t < FALL] for lid, ser in per.items()}, years))
    silences, stuck = 0, Counter()
    by = Counter()
    longest = []
    for lid, ser in per.items():
        acc, flagged, sv, sl, s0 = 0.0, False, None, 0, None
        for t, n, u in ser:
            if t >= FALL:
                break
            if not n:
                acc += u
                if acc >= R['silent'] and not flagged:
                    silences += 1
                    by[lid] += 1
                    flagged = True
            else:
                acc, flagged = 0.0, False
            if n and u >= R['stuckUsual'] and n == sv:
                sl += 1
            else:
                if sl >= 3:
                    stuck[sl] += 1
                    longest.append((sl, lid, sv, s0))
                sv, sl, s0 = (n, 1, t) if n and u >= R['stuckUsual'] else (None, 0, None)
        if sl >= 3:
            stuck[sl] += 1
            longest.append((sl, lid, sv, s0))
    print(f'  each line before the fall: {years:.1f} line-years; silences of {R["silent"]:.0f}+ usual people: {silences} '
          f'({silences / years:.1f} a line-year), {sum(n for _, n in by.most_common(10))} of them on ten of {len(per)} lines; the same count {R["stuck"]:.0f}+ hours running:',
          sum(v for k, v in stuck.items() if k >= R['stuck']), '| runs of 3+ by length', sorted(stuck.items()))
    for sl, lid, v, s0 in sorted(longest, reverse=True)[:6]:
        print(f'    line {lid}: {v:g} in each of {sl} hours from {label(s0)}')


def depths(series, years):
    """How many silences (nothing or zeros, hour after hour) reach each depth of usual people, a counter-year."""
    out = {}
    for depth in (50, 100, 200, 400):
        k = 0
        for ser in series.values():
            acc, flagged, seen = 0.0, False, False
            for n, u in ser:
                if n is None and not seen:
                    continue
                seen = True
                if not n:
                    acc += u
                    if acc >= depth and not flagged:
                        k += 1
                        flagged = True
                else:
                    acc, flagged = 0.0, False
        out[depth] = round(k / years, 1)
    return out


# ---- the pedestrian counters --------------------------------------------------------------------------------------------

def pedestrians(path):
    V = {}
    with open(path, encoding='utf-8-sig', newline='') as fh:
        for x in csv.DictReader(fh):
            d = date.fromisoformat(x['sensing_date'])
            h = int(x['hourday'])
            try:
                t = int(datetime(d.year, d.month, d.day, h, tzinfo=TZ).timestamp() * 1000)
            except ValueError:
                continue
            V[(int(x['location_id']), t)] = int(x['pedestriancount'])
    sensors = sorted({s for s, _ in V})
    ts = sorted({t for _, t in V})
    # the table's newest hours are still being written: leave its last day out
    end = ts[-1] - DAY
    # every hour by the clock of the world, so that a 2 am that does not exist is no hour; the 2 am that comes twice in April
    # has one row in the table, and its second coming is left out rather than taken for a silence
    hours = [t for t in range(ts[0], end + H, H) if not local(t).fold]
    with_usual = [s for s in sensors if f'com-pedestrian-hourly:{s}' in SITES]
    print(f'pedestrian counters: {len(sensors)} in the table, {len(with_usual)} in the counts table; '
          f'{label(ts[0])} to {label(end)}')

    # the feed: every counter that sent something in the sixteen hours up to the hour (about what the live table holds)
    last = {}
    feed = []
    for t in hours:
        c = u = 0.0
        for s in with_usual:
            n = V.get((s, t))
            if n is not None:
                last[s] = t
            if s not in last or t - last[s] >= 16 * H:
                continue
            mu = usual(f'com-pedestrian-hourly:{s}', t)
            if mu is None:
                continue
            c += n or 0
            u += mu
        if u >= R['feedUsual']:
            feed.append((t, c / u, local(t).date() in HOL))
    o = min((x for x in feed if not x[2]), key=lambda x: x[1])
    hh = min((x for x in feed if x[2]), key=lambda x: x[1])
    print(f'  the feed: {len(feed)} hours; lowest on an ordinary day {pct(o[1])} ({label(o[0])}), on a holiday {pct(hh[1])} ({label(hh[0])}); '
          f'{sum(s < R["low"] for _, s, _ in feed)} under low, {sum(s < R["up"] for _, s, _ in feed)} under up')
    for t, s, hol in sorted(feed, key=lambda x: x[1])[:5]:
        print(f'    {label(t)}{" (holiday)" if hol else ""}  {pct(s)}')

    # each counter: silences, stuck runs, and the respites between silences
    years = 0.0
    silences = Counter()
    stuck = Counter()
    respites = []
    for s in with_usual:
        first = next((t for t in hours if (s, t) in V), None)
        if first is None:
            continue
        # state: 'ok', 'down' (in a silence), or 'back' (counting again after one, for under a day so far)
        acc, flagged, sv, sl, state, good, back = 0.0, False, None, 0, 'ok', 0, 0
        for t in hours:
            if t < first:
                continue
            years += 1 / 8760
            n, mu = V.get((s, t)), usual(f'com-pedestrian-hourly:{s}', t) or 0
            if state == 'back' and t - back >= DAY:
                state = 'ok'
            if not n:
                acc += mu
                if acc >= R['silent'] and not flagged:
                    silences[s] += 1
                    flagged = True
                    if state == 'back':
                        respites.append(good)
                    state = 'down'
            else:
                acc, flagged = 0.0, False
                if state == 'down':
                    state, good, back = 'back', 0, t
                if state == 'back':
                    good += 1
            if n and mu >= R['stuckUsual'] and n == sv:
                sl += 1
            else:
                if sl >= 3:
                    stuck[sl] += 1
                sv, sl = (n, 1) if n and mu >= R['stuckUsual'] else (None, 0)
        if sl >= 3:
            stuck[sl] += 1
    print('  each counter, silences by depth (a counter-year):', depths({s: [(V.get((s, t)), usual(f'com-pedestrian-hourly:{s}', t) or 0) for t in hours] for s in with_usual}, years))
    total = sum(silences.values())
    top = silences.most_common(5)
    print(f'  each counter: {years:.1f} counter-years; silences of {R["silent"]:.0f}+ usual people: {total} ({total / years:.1f} a counter-year), '
          f'{sum(n for _, n in top)} of them on five counters {[s for s, _ in top]}')
    print(f'  the same count hour after hour (usual {R["stuckUsual"]:.0f}+), runs of 3+ by length:', sorted(stuck.items()))
    short = sum(g < R['run'] for g in respites)
    print(f'  a counter counting again within a day of a silence, then silent again: {len(respites)} times; '
          f'counting for fewer than {R["run"]:.0f} hours in {short} of them;', sorted(Counter(min(g, 24) for g in respites).items()))
    few(V, hours, with_usual)


def few(V, hours, with_usual):
    """How often a feed of k counters chosen at random, every one of them counting in the hour, holds less than `low` of its
    usual by chance: how many counters a feed needs before its share says something of the feed (RULE.feedCounters)."""
    import random
    rnd = random.Random(8)
    us = {s: {t: usual(f'com-pedestrian-hourly:{s}', t) for t in hours} for s in with_usual}
    for k in (1, 2, 3, 5, 10, 20):
        judged = low = 0
        for _ in range(40):
            pick = rnd.sample(with_usual, k)
            for t in hours:
                n = [V.get((x, t)) for x in pick]
                if any(not v for v in n):
                    continue
                u = [us[x][t] for x in pick]
                if any(v is None for v in u) or sum(u) < R['feedUsual']:
                    continue
                judged += 1
                low += sum(n) / sum(u) < R['low']
        print(f'  a feed of {k:2} counters at random, every one counting: {judged} hours judged, {low / judged:.4%} under low')


# ---- the City of Casey's street channels --------------------------------------------------------------------------------

def casey(path):
    """Casey's street channels as a feed, hour by hour over the portal's window: how many channels sum into each hour, and how
    often the feed would have stepped down were it judged by its share, as the count lines and the pedestrian counters are."""
    by = defaultdict(dict)
    for r in json.loads(Path(path).read_text()):
        if r.get('dev_site') not in ('Berwick Village', 'Narre Warren Village', 'Cranbourne High Street'):
            continue
        if r.get('dev_label') == 'Active' and r.get('val_calibrated') is not None:
            t = int(datetime.fromisoformat(r['date']).timestamp() * 1000)
            by[t][r['dev_netid']] = r['val_calibrated']
    hours = sorted(by)
    sizes, judged, fails, zeros = Counter(), 0, 0, 0
    state, run, downs, down_hours = 'counted', 0, [], 0
    for t in hours:
        c = u = n = z = 0
        for i, v in by[t].items():
            mu = usual(f'casey-pedestrian-hourly:{i}', t)
            if mu is None:
                continue
            c, u, n, z = c + v, u + mu, n + 1, z + (v == 0)
        sizes[n] += 1
        says = 'holds'
        if u >= R['feedUsual']:
            judged += 1
            says = 'fails' if c / u < R['low'] else 'qualifies' if c / u >= R['up'] else 'short'
            if says == 'fails':
                fails += 1
                zeros += z > 0
        if says == 'fails':
            if state == 'counted':
                downs.append(t)
            state, run = 'down', 0
        elif state == 'down' and says == 'short':
            run = 0
        elif state == 'down' and says == 'qualifies':
            run += 1
            if run >= R['run']:
                state, run = 'counted', 0
        down_hours += state == 'down'
    night = sum(0 <= local(t).hour < 7 for t in downs)
    print(f"Casey's street channels: {len(hours)} hours with a row marked Active, {label(hours[0])} to {label(hours[-1])}; "
          f'channels with a usual summing into an hour: {sorted(sizes.items())}')
    print(f'  judged by its share: {judged} hours told; {fails} failing, {zeros} of them with a channel counting nobody; '
          f'{len(downs)} step-downs, {night} of them between midnight and 7 am, {down_hours} hours down ({down_hours / len(hours):.1%})')
    print(f'  at most {max(sizes)} channels in an hour: under feedCounters ({R["feedCounters"]:.0f}), so the feed is judged only for want of anything new')


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    print('rule:', {k: (int(v) if v == int(v) else v) for k, v in R.items()})
    lines(sys.argv[1])
    pedestrians(sys.argv[2])
    if len(sys.argv) == 4:
        casey(sys.argv[3])
