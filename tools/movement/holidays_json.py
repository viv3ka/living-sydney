"""shared/movement/<id>/holidays.json: the public holidays the present hour (server/src/movement/day.ts) takes for a holiday,
from the open downloads `holidays.py` reads (workstream C's), for this year and the next.

    python3 tools/movement/holidays_json.py            # both cities

It reads `.geo/holidays/` and asks no provider: where a file is missing it stops and says which, and `holidays.py` fetches it.
New South Wales: the nsw.gov.au page's table gives 2026 and 2027, both read here (holidays.py reads 2026 only). Victoria:
the State's "Important dates", whose PUBLIC_HOLIDAY rows run to 2027 but leave out the Friday before the AFL Grand Final
until the AFL fixes it; that day is named in `missing`.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import holidays as H  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
YEARS = (2026, 2027)


def cached(name):
    if not (H.CACHE / name).exists():
        sys.exit(f'{H.CACHE / name} is missing: run tools/movement/holidays.py once to fetch it')
    return H.fetch(name)


def nsw():
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', cached('nsw-2026.html')))
    table = text[text.find('NSW public holidays 2026 to 2027'):]
    table = table[:table.find('Retail bank branches')]
    day = r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{1,2}) ([A-Z][a-z]+) '
    out = {}
    # each row: the holiday's name, then its 2026 date and its 2027 date, either of which may be "Not applicable"
    for m in re.finditer(r"([A-Z][A-Za-z' ]+?) (?:" + day + r"2026|Not applicable) (?:" + day + r"2027|Not applicable)", table):
        name = m.group(1).strip()
        if 'Bank Holiday' in name:
            continue
        for y, d, mo in ((2026, m.group(2), m.group(3)), (2027, m.group(4), m.group(5))):
            if d:
                out[date(y, H.MONTHS[mo], int(d))] = name
    for y in YEARS:
        if sum(1 for d in out if d.year == y) < 10:
            sys.exit(f'nsw.gov.au: only {sum(1 for d in out if d.year == y)} holidays for {y}; the page has changed')
    return out, ['nsw.gov.au, "Public holidays" (the table "NSW public holidays 2026 to 2027"), read ' + date.fromtimestamp((H.CACHE / 'nsw-2026.html').stat().st_mtime).isoformat()], []


def vic():
    cached('vic-important-dates.csv')
    out = {d: n for d, n in H.holidays('vic').items() if d.year in YEARS}
    missing = [] if any('grand final' in n.lower() and d.year == 2027 for d, n in out.items()) else ['the Friday before the AFL Grand Final, 2027: not yet in the source']
    return out, ['Victorian Government, "Important dates" (data.vic.gov.au, government-dates-api-data), CC BY 4.0'], missing


for city, fn in (('sydney', nsw), ('melbourne', vic)):
    dates, sources, missing = fn()
    doc = {
        'about': 'Public holidays the present hour takes for a holiday (server/src/movement/day.ts). Made by tools/movement/holidays_json.py from the downloads tools/movement/holidays.py reads.',
        'sources': sources,
        'years': list(YEARS),
        'missing': missing,
        'dates': {d.isoformat(): n for d, n in sorted(dates.items())},
    }
    p = ROOT / 'shared' / 'movement' / city / 'holidays.json'
    p.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
    print(city, len(dates), 'dates', min(dates), 'to', max(dates), '; missing:', missing or 'none')
