"""Public holidays in New South Wales and Victoria, from open downloads, so that a holiday is not taken for a weekday.

    holidays('nsw') -> {date: name}     holidays('vic') -> {date: name}

Victoria: the State's "Important dates" (data.vic.gov.au, `government-dates-api-data`, CC BY 4.0), its PUBLIC_HOLIDAY rows,
2019 to 2026. New South Wales: data.gov.au's "Australian Public Holidays Dates Machine Readable Dataset" (CC BY 3.0 AU), its
`nsw` rows for 2019 to 2025, and for 2026 the table on nsw.gov.au's public holidays page, read for the dates of 2026 only.
NSW's Bank Holiday (the first Monday in August, in both sources) is left out: the page says it "is not a declared public
holiday".

Each file is fetched once into `.geo/holidays/` and read from there after.
"""
import csv
import io
import re
import urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / '.geo' / 'holidays'
UA = 'open-data-client/1.0'
DGA = 'https://data.gov.au/data/dataset/b1bc6077-dadd-4f61-9f8c-002ab2cdff10/resource'
SOURCES = {
    'vic-important-dates.csv': 'https://discover.data.vic.gov.au/dataset/a8bc540d-181b-4fb5-8110-5fe52a04f6a7/resource/caaa47de-8626-46a6-aa28-3d948c15c5d9/download/important-dates-october-2026.csv',
    'au-2019.csv': f'{DGA}/bda4d4f2-7fde-4bfc-8a23-a6eefc8cef80/download/australian_public_holidays_2019.csv',
    'au-2020.csv': f'{DGA}/c4163dc4-4f5a-4cae-b787-43ef0fcf8d8b/download/australian_public_holidays_2020.csv',
    'au-2021-2025.csv': f'{DGA}/33673aca-0857-42e5-b8f0-9981b4755686/download/australian-public-holidays-combined-2021-2025.csv',
    'nsw-2026.html': 'https://www.nsw.gov.au/about-nsw/public-holidays',
}
MONTHS = {m: i + 1 for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'])}


def fetch(name):
    p = CACHE / name
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(SOURCES[name], headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            p.write_bytes(r.read())
    return p.read_text(encoding='utf-8-sig', errors='replace')


def _nsw_2026(page):
    """The 2026 column of the page's table: each "<Weekday> <d> <Month> 2026" after a holiday's name."""
    text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', page))
    table = text[text.find('NSW public holidays 2026 to 2027'):]
    table = table[:table.find('Retail bank branches')]
    out = {}
    for m in re.finditer(r"([A-Z][A-Za-z' ]+?) (?:\d )?(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{1,2}) ([A-Z][a-z]+) 2026", table):
        name = m.group(1).strip()
        if 'Bank Holiday' in name:
            continue
        out[date(2026, MONTHS[m.group(4)], int(m.group(3)))] = name
    if len(out) < 10:
        raise RuntimeError(f'nsw.gov.au: found only {len(out)} holidays for 2026; the page has changed')
    return out


def holidays(state):
    out = {}
    if state == 'vic':
        for r in csv.DictReader(io.StringIO(fetch('vic-important-dates.csv'))):
            if r['dateType'] == 'PUBLIC_HOLIDAY':
                out[datetime.strptime(r['important_date'], '%d/%m/%Y').date()] = r['name']
    elif state == 'nsw':
        for f in ('au-2019.csv', 'au-2020.csv', 'au-2021-2025.csv'):
            for r in csv.DictReader(io.StringIO(fetch(f))):
                if r.get('Jurisdiction', '').strip().lower() == 'nsw' and 'Bank Holiday' not in r['Holiday Name']:
                    out[datetime.strptime(r['Date'].strip(), '%Y%m%d').date()] = r['Holiday Name']
        out.update(_nsw_2026(fetch('nsw-2026.html')))
    else:
        raise ValueError(state)
    return out


if __name__ == '__main__':
    for s in ('nsw', 'vic'):
        h = holidays(s)
        print(s, len(h), min(h), max(h))
        for d in sorted(h):
            if d.year == 2026:
                print('  ', d, d.strftime('%a'), h[d])
