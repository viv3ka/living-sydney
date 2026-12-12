"""Assemble the children's sheet for people at rest from tools/dev/rest-kids-sheet.mjs's shots.

  python tools/dev/rest-kids-page.py <shots> <out dir>

<shots> holds mel/ and syd/, each with the PNGs and report.json. Writes <id>.jpg for each park (the park from 70 m and a
family from 12 m, on a Sunday at 2 pm and on a school day at 3:30 pm) and index.html with each park's counts.
"""
import html, json, os, subprocess, sys

SHOTS, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
PARKS = [  # id, city folder, title
    ('princealfred', 'syd', 'Prince Alfred Park, Sydney'), ('parramatta', 'syd', 'Parramatta Park, Sydney'), ('hyde', 'syd', 'Hyde Park, Sydney'),
    ('edinburgh', 'mel', 'Edinburgh Gardens, Fitzroy North'), ('fitzroy', 'mel', 'Fitzroy Gardens, Melbourne'), ('catani', 'mel', 'Catani Gardens, St Kilda'),
]
WHEN = {'sun': 'Sunday 13 December 2026, 2 pm', 'after': 'Tuesday 15 December, a school day, 3:30 pm'}
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
num = lambda n: WORDS[n] if 0 <= n < 10 else f'{n:,}'
rep = {r['id']: r for c in ('mel', 'syd') for r in json.load(open(f'{SHOTS}/{c}/report.json'))}


def grid(rows, out, cell):
    """Tile PNGs into a JPEG: rows of files, each cell `cell` pixels wide."""
    args = ['magick']
    for r in rows:
        args += ['(', *[a for f in r for a in (f, '-resize', f'{cell}x')], '+append', ')']
    subprocess.run(args + ['-append', '-strip', '-quality', '82', out], check=True)


def counts(c):
    kids = c['under5'] + c['school'] + c['babies'] + c['prams']; allp = c['adults'] + kids
    share = round(100 * kids / allp) if allp else 0
    return (f'{num(allp)} people: {num(c["adults"])} adults and {num(kids)} children ({share}%): {num(c["school"])} of school age '
            f'({num(c["playing"])} playing), {num(c["under5"])} under five ({num(c["standingUnder5"])} standing), {num(c["babies"])} '
            f'{"baby" if c["babies"] == 1 else "babies"} on a rug and {num(c["prams"])} in {"a pram" if c["prams"] == 1 else "prams"}.')


sections = []
for pid, city, title in PARKS:
    s = f'{SHOTS}/{city}'; r = rep[pid]
    rows = [[f'{s}/{pid}-{w}-park.png', f'{s}/{pid}-{w}-family.png'] for w in WHEN if os.path.exists(f'{s}/{pid}-{w}-family.png')]
    grid(rows, f'{OUT}/{pid}.jpg', 760)
    words = ' '.join(f'<b>{WHEN[w]}</b>: {html.escape(counts(r[w]))}' for w in WHEN)
    sections.append(f'''<h2>{html.escape(title)}</h2>
<p class="note">{words}</p>
<img src="{pid}.jpg" alt="{html.escape(title)}: the park from 70 m and a family from 12 m, on a Sunday and after school">
<p class="note">Left, from 70 m where the park's people are thickest; right, from 12 m, the family nearest there with the most kinds of
body in it. Top, the Sunday; below, the school day after school.</p>''')

page = f'''<!doctype html><meta charset="utf-8"><title>People at rest: children</title>
<style>body{{font:15px/1.45 -apple-system,Helvetica,sans-serif;margin:24px auto;max-width:1540px;color:#222;background:#faf9f6}}h1{{font-weight:600}}h2{{margin-top:44px;font-weight:600}}img{{width:100%;display:block;border-radius:3px}}.note{{color:#444;max-width:1100px}}</style>
<h1>People at rest: children</h1>
<p class="note">Workstream W, for the orchestrating session and Viveka: children among the people at rest in six of the ten parks,
three in each city, drawn by the page from the bake on branch <code>claude/active-travel-w-rest-8c422a</code> (Sydney e99a89c677,
Melbourne f4b1bd9870, over the live cities' tiles, which it leaves unchanged). Each child is drawn from workstream R's bodies
(<code>figures.ts</code> <code>BODIES</code>, commit 37ff970): each bone of W's sitting, lying or standing pose keeps the adult's direction
and takes its length from the child's own body, so a seated child sits as tall as its body puts it. Prams are R's, parked
with the handle toward the group; the child in one is under the hood. Each moment is a typical day, with no reading. <b>Every
person drawn is simulated.</b></p>
<p class="note">The shares come from Victoria's travel survey: of the people at rest in parks, about one in eight is under five,
and a little over one in five is of school age at a weekend or in the holidays, one in four after school. Sydney borrows
Melbourne's. Near a playground the families come first, so a view there holds more children than the park does. Member 0 of a
group is never a child, and no child is alone; a child playing stays within 10 m of its group, on a way clear of roads, water
and buildings.</p>
{"".join(sections)}
'''
open(f'{OUT}/index.html', 'w').write(page)
print('wrote', OUT)
