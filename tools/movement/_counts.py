"""What the two count scripts (counts_sydney.py, counts_melbourne.py) share: polite cached downloads, ArcGIS and Opendatasoft
paging, the kinds of day, the typical week of a site from its days, and writing counts.json in the contract's shape
(docs/ACTIVE_TRAVEL_PLAN.md, "The counts"; shared/movement/shapes.ts, CountsFile).

Every download is kept under `.geo/<city>/counts/dl/`, which git ignores, and read from there on the next run; `--fresh` (or
deleting the folder) asks the providers again. Requests name no one: the shared generic client name only.
"""
import gzip
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UA = 'open-data-client/1.0'
KINDS = ('weekday', 'saturday', 'sunday')
FRESH = '--fresh' in sys.argv


def say(*a):
    print(*a, file=sys.stderr, flush=True)


def dl_dir(city):
    p = ROOT / '.geo' / city / 'counts' / 'dl'
    p.mkdir(parents=True, exist_ok=True)
    return p


def get(url, path, headers=None, timeout=300, tries=3):
    """The bytes at `url`, kept at `path` and read from there after."""
    path = Path(path)
    if path.exists() and not FRESH:
        return path.read_bytes()
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + '.part')
            tmp.write_bytes(body)
            tmp.replace(path)
            say(f'  fetched {len(body):,} bytes  {url[:140]}')
            return body
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            say(f'  retry {i + 1} after {e}: {url[:120]}')
            time.sleep(5 * (i + 1))


def get_json(url, path, **kw):
    return json.loads(get(url, path, **kw))


def arcgis_all(layer, path, where='1=1', fields='*', order=None, page=2000, geojson=False):
    """Every row of an ArcGIS FeatureServer layer, paged by resultOffset, kept as one JSON list of attribute dicts (or of
    GeoJSON features)."""
    path = Path(path)
    if path.exists() and not FRESH:
        return json.loads(path.read_text())
    out, off = [], 0
    while True:
        q = {'where': where, 'outFields': fields, 'resultOffset': off, 'resultRecordCount': page, 'f': 'geojson' if geojson else 'json'}
        if order:
            q['orderByFields'] = order
        url = f'{layer}/query?{urllib.parse.urlencode(q)}'
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            d = json.loads(r.read())
        if 'error' in d:
            raise RuntimeError(f'{layer}: {d["error"]}')
        rows = d['features'] if geojson else [f['attributes'] for f in d['features']]
        out += rows
        off += len(rows)
        if not rows or not (d.get('exceededTransferLimit') or d.get('properties', {}).get('exceededTransferLimit')):
            break
    say(f'  fetched {len(out):,} rows  {layer}')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out))
    return out


def ods_url(base, dataset, kind='exports/json', **q):
    return f'{base}/{dataset}/{kind}?{urllib.parse.urlencode(q)}'


def kind_of(d, holidays):
    """'weekday', 'saturday', 'sunday', or None for a public holiday, which is none of the three."""
    if d in holidays:
        return None
    return ('weekday', 'weekday', 'weekday', 'weekday', 'weekday', 'saturday', 'sunday')[d.weekday()]


def month(d):
    return f'{d.year:04d}-{d.month:02d}'


def days_between(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def r1(x):
    """A mean as written: one decimal, or two below ten, so that a quiet hour keeps its shape."""
    return None if x is None else round(x, 2 if x < 10 else 1)


class Series:
    """Hourly counts of one site, by day: `add(day, hour, n, one, two)`, where one and two are the counts each way (or None).

    Which days enter the typical week depends on how the source writes an hour nobody passed:
      - by default it writes a row with zero, so a day counts only if all 24 hours have a row;
      - `blocks` (lists of hours): it writes no row, so a day counts if each block has at least one row (the counter was
        working through the day), and its other hours without a row are nobody passing;
      - `zero_fill`: every day of `span` counts, and an hour without a row is nobody passing (door events).
    A day that does not count is left out, never read as zero."""

    def __init__(self, zero_fill=False, blocks=None):
        self.n = defaultdict(lambda: [None] * 24)
        self.one = defaultdict(lambda: [None] * 24)
        self.two = defaultdict(lambda: [None] * 24)
        self.zero_fill = zero_fill
        self.blocks = blocks
        self.span = None  # (first, last) day the source covers for this site, for zero_fill

    def add(self, d, h, n, one=None, two=None):
        a = self.n[d]
        a[h] = (a[h] or 0) + n
        if one is not None:
            self.one[d][h] = (self.one[d][h] or 0) + one
        if two is not None:
            self.two[d][h] = (self.two[d][h] or 0) + two

    def days(self, holidays, start=None, end=None, skip=()):
        """The days that count: whole days, not holidays, within [start, end], not in skip."""
        ds = list(days_between(*self.span)) if self.zero_fill and self.span else sorted(self.n)
        out = []
        for d in ds:
            if (start and d < start) or (end and d > end) or d in skip:
                continue
            k = kind_of(d, holidays)
            if k is None:
                continue
            hrs = self.n.get(d)
            if hrs is None:
                if not self.zero_fill:
                    continue
            elif self.blocks:
                if not all(any(hrs[h] is not None for h in b) for b in self.blocks):
                    continue
            elif not self.zero_fill and any(v is None for v in hrs):
                continue
            out.append((d, k))
        return out

    def week(self, holidays, start=None, end=None, skip=(), directional=False):
        """{kind: (24 means, days)}, the forward share by hour (or None), and the first and last day used."""
        use = self.days(holidays, start, end, skip)
        sums = {k: [0.0] * 24 for k in KINDS}
        cnt = {k: 0 for k in KINDS}
        f1 = [0.0] * 24
        ft = [0.0] * 24
        for d, k in use:
            cnt[k] += 1
            hrs = self.n.get(d) or [0] * 24
            for h in range(24):
                sums[k][h] += hrs[h] or 0
            if directional:
                o, t = self.one.get(d), self.two.get(d)
                for h in range(24):
                    a, b = (o[h] or 0) if o else 0, (t[h] or 0) if t else 0
                    f1[h] += a
                    ft[h] += a + b
        wk = {k: ([r1(s / cnt[k]) for s in sums[k]] if cnt[k] else [None] * 24, cnt[k]) for k in KINDS}
        fwd = [round(f1[h] / ft[h], 3) if ft[h] > 0 else None for h in range(24)] if directional else None
        first = min((d for d, _ in use), default=None)
        last = max((d for d, _ in use), default=None)
        return wk, fwd, first, last

    def by_weekday(self, holidays, start=None, end=None, skip=()):
        """The weekday means split by day of the week, over the very days `week` makes `weekday` of (whole days, holidays
        out): the contract's `byWeekday`, {'monday': 24 means or None, ..., 'friday': ..., 'days': [five counts]}."""
        sums, cnt = [[0.0] * 24 for _ in WEEKDAYS], [0] * len(WEEKDAYS)
        for d, k in self.days(holidays, start, end, skip):
            if k != 'weekday':
                continue
            w = d.weekday()
            cnt[w] += 1
            hrs = self.n.get(d) or [0] * 24
            for h in range(24):
                sums[w][h] += hrs[h] or 0
        out = {name: ([r1(s / cnt[w]) for s in sums[w]] if cnt[w] else [None] * 24) for w, name in enumerate(WEEKDAYS)}
        out['days'] = cnt
        return out


WEEKDAYS = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday')
WEEK = WEEKDAYS + ('saturday', 'sunday')


def week_means(site):
    """A site's usual for each day of the week, Monday first, as the table writes it: `byWeekday` for Monday to Friday where
    the site has it (else `weekday`), then `saturday` and `sunday`."""
    b = site.get('byWeekday')
    return [b[k] if b else site['weekday'] for k in WEEKDAYS] + [site['saturday'], site['sunday']]


def spread(members, holidays):
    """How far a live feed's summed hour ordinarily varies, for one mode: the contract's `spread` on a source.

    `members` is one (Series, first day, last day, site) for each of the feed's sites of that mode in the table, the days
    being those its means were made from. For every day that is no public holiday and every hour, the ratio is the people the
    sites that counted that day counted in the hour, summed, over the sum of those sites' usual for that day of the week and
    hour (`week_means`, the table's own rounded means). For each of the 168 hours of the week (Monday first, then the hour from
    midnight) `mean` is that ratio's mean over the weeks, `sd` its standard deviation about that mean (n − 1 below), null with
    fewer than two, and `weeks` how many weeks lie behind them. The mean is one where the same sites count every week, and
    strays where sites come and go and the hour is quiet; `period` is the first and last day any site counted. Returns that and the ratios themselves,
    by (day of the week, hour), for the hand-over's checks."""
    num, den = defaultdict(lambda: [0.0] * 24), defaultdict(lambda: [0.0] * 24)
    for s, first, last, site in members:
        means = week_means(site)
        for d, _ in s.days(holidays, first, last):
            m, hrs = means[d.weekday()], s.n.get(d) or [0] * 24
            n, u = num[d], den[d]
            for h in range(24):
                if m[h] is None:
                    continue
                n[h] += hrs[h] or 0
                u[h] += m[h]
    ratios = defaultdict(list)
    for d in sorted(num):
        for h in range(24):
            if den[d][h] > 0:
                ratios[(d.weekday(), h)].append(num[d][h] / den[d][h])

    def sd(xs):
        if len(xs) < 2:
            return None
        m = sum(xs) / len(xs)
        return round(math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)), 3)
    days = sorted(num)
    mean = lambda xs: round(sum(xs) / len(xs), 3) if xs else None
    out = {'mean': [[mean(ratios[(w, h)]) for h in range(24)] for w in range(7)],
           'sd': [[sd(ratios[(w, h)]) for h in range(24)] for w in range(7)],
           'weeks': [[len(ratios[(w, h)]) for h in range(24)] for w in range(7)]}
    if days:
        out['period'] = [days[0].isoformat(), days[-1].isoformat()]
    return out, ratios


def site(id, src, mode, name, lat, lon, first, last, wk, dirs=None, forward=None, **extra):
    """One site in the contract's shape. `wk` is {kind: (24 means or None, days)}. `extra` carries the contract's optional
    fields (`daily`, `weekend` and `weekendDays`, `scooters`, `byWeekday`, `on`, `purpose`, `note`), left out where None."""
    s = {
        'id': id, 'src': src, 'mode': mode, 'name': name, 'lat': round(lat, 6), 'lon': round(lon, 6),
        'period': [month(first), month(last)],
        'weekday': wk['weekday'][0], 'saturday': wk['saturday'][0], 'sunday': wk['sunday'][0],
        'days': [wk['weekday'][1], wk['saturday'][1], wk['sunday'][1]],
        'dirs': list(dirs) if dirs else None,
        'forward': forward if (dirs and forward) else [None] * 24,
    }
    s.update({k: v for k, v in extra.items() if v is not None})
    return s


def empty_week():
    return {k: ([None] * 24, 0) for k in KINDS}


def write(city, sources, sites):
    """counts.json, one source and one site to a line, sites in source order then by id."""
    order = {s['id']: i for i, s in enumerate(sources)}
    sites = sorted(sites, key=lambda s: (s['src'], s['id']))
    assert all(s['src'] < len(sources) for s in sites)
    out = ROOT / 'shared' / 'movement' / city / 'counts.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    line = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    text = '{"sources":[\n' + ',\n'.join(line(s) for s in sources) + '\n],\n"sites":[\n' + ',\n'.join(line(s) for s in sites) + '\n]}\n'
    out.write_text(text)
    say(f'wrote {out.relative_to(ROOT)}: {len(sources)} sources, {len(sites)} sites, {len(text.encode()):,} bytes')
    return out


def gunzip(b):
    return gzip.decompress(b)


def haversine(lat1, lon1, lat2, lon2):
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    return 2 * r * math.asin(math.sqrt(math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))


def bounds(city):
    c = json.loads((ROOT / 'shared' / 'cities' / f'{city}.json').read_text())
    return c['bounds']


def inside(b, lat, lon):
    return b['south'] <= lat <= b['north'] and b['west'] <= lon <= b['east']
