"""Assemble the sheets for people at rest from tools/dev/rest-sheet.mjs's shots.

  python tools/dev/rest-sheet-page.py <shots> <figures> <photos> <out dir>

<shots> holds mel/, syd/ (the model's bake) and mel-x/, syd-x/ (a clone baked with --headroom 8); <figures> holds mel.json
and syd.json (each park's people at the sheet's moments by the page's model); <photos> is picks.json (a Commons photograph
for each park: thumb, page, title, artist, licence, date). Writes <id>-model.jpg and <id>-forced.jpg for each park and
index.html. The photographs are linked from Wikimedia Commons, not copied.
"""
import datetime, html, json, os, re, subprocess, sys

SHOTS, FIGS, PICKS, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
figs = {**json.load(open(f'{FIGS}/mel.json')), **json.load(open(f'{FIGS}/syd.json'))}
photos = json.load(open(PICKS))

PARKS = [  # id, city folder, title, regex of the names the park goes by in OpenStreetMap, a note
    ('hyde', 'syd', 'Hyde Park, Sydney', r'^Hyde Park', ''),
    ('domain', 'syd', 'The Domain, Sydney', r'Domain', 'OpenStreetMap divides the Domain into four precincts; the figures are their sum.'),
    ('bondi', 'syd', 'Bondi Park, Sydney', r'^Bondi Park', ''),
    ('princealfred', 'syd', 'Prince Alfred Park, Sydney', r'^Prince Alfred Park', ''),
    ('parramatta', 'syd', 'Parramatta Park, Sydney', r'^Parramatta Park', ''),
    ('fitzroy', 'mel', 'Fitzroy Gardens, Melbourne', r'^Fitzroy Gardens$', ''),
    ('flagstaff', 'mel', 'Flagstaff Gardens, Melbourne', r'^Flagstaff Gardens', ''),
    ('catani', 'mel', 'Catani Gardens, St Kilda', r'^Catani Gardens', ''),
    ('birrarung', 'mel', 'Birrarung Marr, Melbourne', r'^Birrarung Marr', ''),
    ('edinburgh', 'mel', 'Edinburgh Gardens, Fitzroy North', r'^Edinburgh Gardens', ''),
]
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
num = lambda n: WORDS[n] if 0 <= n < 10 else f'{n:,}'


def grid(rows, out, cell):
    """Tile PNGs into a JPEG: rows of files, each cell `cell` pixels wide."""
    args = ['magick']
    for r in rows:
        args += ['(', *[a for f in r for a in (f, '-resize', f'{cell}x')], '+append', ')']
    subprocess.run(args + ['-append', '-strip', '-quality', '80', out], check=True)


def taken(p):
    m = re.match(r'(\d{4})-(\d\d)-(\d\d)(?: (\d\d):(\d\d))?', p['date'] or '')
    if not m: return 'Date not recorded'
    d = datetime.date(*map(int, m.group(1, 2, 3)))
    s = f'{d:%A} {d.day} {d:%B %Y}'
    if m.group(4): h, mi = int(m.group(4)), int(m.group(5)); s += f', {h % 12 or 12}:{mi:02d} {"am" if h < 12 else "pm"}'
    return s


sections = []
for pid, city, title, rx, note in PARKS:
    rows = [v for k, v in figs.items() if re.search(rx, k.split('#')[0])]
    f = {w: sum(r[w] for r in rows) for w in ('sun', 'noon', 'eve', 'dusk', 'cap')}
    area = sum(r['area_ha'] for r in rows)
    s, x = f'{SHOTS}/{city}', f'{SHOTS}/{city}-x'
    grid([[f'{s}/{pid}-before.png', f'{s}/{pid}-sun.png', f'{s}/{pid}-noon.png'], [f'{s}/{pid}-eve.png', f'{s}/{pid}-dusk.png', f'{s}/{pid}-full-near.png']], f'{OUT}/{pid}-model.jpg', 520)
    grid([[f'{x}/{pid}-full.png', f'{x}/{pid}-full-mid.png', f'{x}/{pid}-full-near.png']], f'{OUT}/{pid}-forced.jpg', 520)
    p = photos[pid]; thumb = p['thumb'].split('?')[0]
    words = (f'The model gives {num(f["sun"])} people at rest here on a Sunday at 2 pm, {num(f["noon"])} on a Tuesday at 12:30, '
             f'{num(f["eve"])} at 7:30 pm and {num(f["dusk"])} at 9:15 pm, over {area:.0f} hectares. The bake laid places for '
             f'{num(f["cap"])} people, 1.6 times its busiest typical quarter-hour.')
    sections.append(f'''<h2>{html.escape(title)}</h2>
<p class="note">{words} {html.escape(note)}</p>
<div class="row"><div><img src="{pid}-model.jpg" alt="{html.escape(title)}: six views by the model">
<p class="note">Top, from 400 m: as the live city draws it; the model on a Sunday at 2 pm; a Tuesday at 12:30. Bottom: a Tuesday at 7:30 pm
and at 9:15 pm, both from 400 m; and from 45 m with every place filled, where the park's places are thickest.</p>
<img src="{pid}-forced.jpg" alt="{html.escape(title)}: forced, five times the places, from 400 m, 150 m and 45 m" style="margin-top:8px">
<p class="note forced">Forced for the look: a clone baked with five times the places, every one filled, from 400 m, 150 m and 45 m.</p></div>
<div><figure style="margin:0"><img src="{html.escape(thumb)}" alt="{html.escape(p['title'])}"><figcaption>{html.escape(taken(p))}.
<a href="{html.escape(p['page'])}">{html.escape(p['title'])}</a>, {html.escape(p['artist'])}, {html.escape(p['licence'])}.</figcaption></figure></div></div>''')

page = f'''<!doctype html><meta charset="utf-8"><title>People at rest: sheets</title>
<style>body{{font:15px/1.45 -apple-system,Helvetica,sans-serif;margin:24px auto;max-width:1500px;color:#222;background:#faf9f6}}h1{{font-weight:600}}h2{{margin-top:48px;font-weight:600}}.row{{display:flex;gap:16px;align-items:flex-start}}.row>div:first-child{{flex:3}}.row>div:last-child{{flex:1.2}}img{{width:100%;display:block}}figcaption,.note{{font-size:13px;color:#555;margin-top:6px}}.forced{{color:#7a3d0b}}</style>
<h1>People at rest: sheets</h1>
<p class="note">Workstream W, for Viveka to judge: people sitting and lying in ten parks, five in each city, drawn by the page from the
bake on branch <code>claude/active-travel-w-rest-8c422a</code> over the live cities' tiles (Sydney 66bff25d64, Melbourne
4c0c5a2616, which it leaves unchanged). Each moment is a typical day, with no reading: Sunday 13 December 2026 at 2 pm, and Tuesday
15 December, a school day in both states, at 12:30, 7:30 pm and 9:15 pm. The walkers on the paths are R's, as live. <b>Every person
drawn is simulated.</b> No children are drawn yet: they wait on R's figure of a child, so that the two layers draw one kind. Each
photograph is linked from Wikimedia Commons, with its author and licence; its day and hour are not the sheet's.</p>
<p class="note"><b>The model's level is low.</b> Its people come from the trips to parks that the travel surveys record, from the
homes and jobs within reach. It has no visitors from farther away, a park draws by its size alone, and a lunch on a city lawn is
seldom a trip of its own in a survey. Seen from 400 m, its people are a few specks. The second image of each park is forced, so that
the drawing can be judged at a crowd.</p>
{"".join(sections)}
'''
open(f'{OUT}/index.html', 'w').write(page)
print('wrote', OUT)
