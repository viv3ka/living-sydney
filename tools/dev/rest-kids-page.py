"""Assemble the children's and shade sheet for people at rest from tools/dev/rest-kids-sheet.mjs's shots.

  python tools/dev/rest-kids-page.py <shots> <out dir> <bake v, Sydney> <bake v, Melbourne>
  python tools/dev/rest-kids-page.py - - - - --moments     prints the moments, for rest-kids-sheet.mjs's fourth argument

<shots> holds mel/ and syd/, each with the PNGs and report.json of the moments in MOMENTS. Writes <id>.jpg for each park,
three rows of two: from 50 m, looking toward the sun, and from 170 m, a hot Sunday afternoon in December beside a
cool one in July, aimed alike at the tree with the most people in its shade on the hot one; then a family from 12 m on the hot Sunday beside one after
school (or the park from above, where after school has no family). And index.html with each park's counts.
"""
import html, json, os, subprocess, sys

SHOTS, OUT, V_SYD, V_MEL = sys.argv[1:5]
PARKS = [  # id, city folder, title, its large lone trees (tools/dev/rest-park-trees.py, on the bake the sheet shows)
    ('domain', 'syd', 'The Domain, Sydney', '77 large lone trees in 7.9 ha, their crowns over 6% of it'),
    ('bondi', 'syd', 'Bondi Park, Bondi Beach', '21 large lone trees in 3.2 ha, their crowns over 4% of it'),
    ('hyde', 'syd', 'Hyde Park, Sydney', '190 large lone trees in 16 ha, their crowns over a third of it'),
    ('princealfred', 'syd', 'Prince Alfred Park, Sydney', '55 large lone trees in 7.3 ha, their crowns over 23% of it; a playground'),
    ('fitzroy', 'mel', 'Fitzroy Gardens, Melbourne', '128 large lone trees in 26 ha, of 887 as tall, the rest in rows and groups; their crowns over 4.5% of it'),
    ('birrarung', 'mel', 'Birrarung Marr, Melbourne', '15 large lone trees in 7.6 ha, their crowns over 1.5% of it'),
    ('edinburgh', 'mel', 'Edinburgh Gardens, Fitzroy North', '171 large lone trees in 17 ha, their crowns over 12% of it'),
]
# the moments, as given to rest-kids-sheet.mjs: the weather the people at rest go by is the moment's (hot, cool) or the
# month's typical (after)
MOMENTS = {
    'hot': {'when': '2026-12-13T15:00:00+11:00', 'sky': {'tempC': 31, 'cloud': 0.1}, 'shots': ['shade', 'wide', 'family'], 'shady': True},
    'cool': {'when': '2026-07-12T14:00:00+10:00', 'sky': {'tempC': 15, 'cloud': 0.2}, 'shots': ['shade', 'wide'], 'fixed': True},
    'after': {'when': '2026-12-15T15:30:00+11:00', 'shots': ['top', 'family']},
}
if sys.argv[5:6] == ['--moments']: print(json.dumps(MOMENTS)); sys.exit()
os.makedirs(OUT, exist_ok=True)
WHEN = {'hot': 'Sunday 13 December 2026, 3 pm, 31 °C and clear', 'cool': 'Sunday 12 July 2026, 2 pm, 15 °C and clear',
        'after': 'Tuesday 15 December, a school day, 3:30 pm, a typical December afternoon'}
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
num = lambda n: WORDS[n] if 0 <= n < 10 else f'{n:,}'


def seek(s):
    if s is None or abs(s) < 0.05: return 'prefer neither shade nor sun'
    return 'seek the shade' if s > 0.95 else 'seek the sun' if s < -0.95 else 'lean to the shade' if s > 0 else 'lean to the sun'


rep = {r['id']: r for c in ('mel', 'syd') if os.path.exists(f'{SHOTS}/{c}/report.json') for r in json.load(open(f'{SHOTS}/{c}/report.json'))}


def grid(rows, out, cell):
    """Tile PNGs into a JPEG: rows of files, each cell `cell` pixels wide."""
    args = ['magick']
    for r in rows:
        args += ['(', *[a for f in r for a in (f, '-resize', f'{cell}x')], '+append', ')']
    subprocess.run(args + ['-append', '-strip', '-quality', '82', out], check=True)


def counts(c):
    kids = c['under5'] + c['school'] + c['babies'] + c['prams']; allp = c['adults'] + kids
    share = round(100 * kids / allp) if allp else 0
    shade = round(100 * c['inShade'] / c['people']) if c['people'] else 0
    of = lambda n, one, many: f'{num(n)} {one if n == 1 else many}'   # 'one adult', 'two adults', 'no adults'
    none = lambda n: 'none' if n == 0 else num(n)
    if not allp: return f'The sun {c["sunUp"]:.0f}° up; people {seek(c["seek"])}. No one at rest in sight.'
    kinds = [f'{none(c["school"])} of school age' + (f' ({num(c["playing"])} playing)' if c['playing'] else ''),
             f'{none(c["under5"])} under five' + (f' ({num(c["standingUnder5"])} standing)' if c['standingUnder5'] else '')]
    if c['babies']: kinds.append(f'{of(c["babies"], "baby", "babies")} on a rug')
    if c['prams']: kinds.append(f'{num(c["prams"])} in {"a pram" if c["prams"] == 1 else "prams"}')
    return (f'The sun {c["sunUp"]:.0f}° up; people {seek(c["seek"])}. {of(allp, "person", "people").capitalize()}, '
            + (('in a large tree\'s shade' if c['inShade'] else 'in the sun') if c['people'] == 1 else
               'none of them in a large tree\'s shade' if not c['inShade'] else 'all of them in a large tree\'s shade' if c['inShade'] == c['people']
               else f'{shade}% of them in a large tree\'s shade') + '; '
            + f'{of(c["adults"], "adult", "adults")}' + (f' and {of(kids, "child", "children")} ({share}%): ' + ', '.join(kinds[:-1]) + ' and ' + kinds[-1] + '.' if kids else ', no children.'))


sections = []
for pid, city, title, why in PARKS:
    s = f'{SHOTS}/{city}'
    if pid not in rep: continue
    r = rep[pid]; f = lambda w, k: f'{s}/{pid}-{w}-{k}.png'
    rows = [[f('hot', 'shade'), f('cool', 'shade')], [f('hot', 'wide'), f('cool', 'wide')]]
    after = f('after', 'family') if os.path.exists(f('after', 'family')) else f('after', 'top')
    if os.path.exists(f('hot', 'family')): rows.append([f('hot', 'family'), after])
    grid(rows, f'{OUT}/{pid}.jpg', 760)
    words = ''.join(f'<p class="note"><b>{WHEN[w]}</b>. {html.escape(counts(r[w]))}</p>' for w in MOMENTS)
    sections.append(f'''<h2>{html.escape(title)}: {html.escape(why)}</h2>
{words}
<img src="{pid}.jpg" alt="{html.escape(title)}: a hot afternoon beside a cool one, from 50 m toward the sun and from 170 m, and a family on the Sunday and after school">''')

page = f'''<!doctype html><meta charset="utf-8"><title>People at rest: children and shade</title>
<style>body{{font:15px/1.45 -apple-system,Helvetica,sans-serif;margin:24px auto;max-width:1540px;color:#222;background:#faf9f6}}h1{{font-weight:600}}h2{{margin-top:44px;font-weight:600}}img{{width:100%;display:block;border-radius:3px}}.note{{color:#444;max-width:1100px;margin:6px 0}}</style>
<h1>People at rest: children and shade</h1>
<p class="note">Workstream W, for the orchestrating session and Viveka: seven of the ten parks, drawn by the page from the bake on
branch <code>claude/active-travel-w-rest-8c422a</code> (Sydney {V_SYD}, Melbourne {V_MEL}, over the live cities' tiles, which it
leaves unchanged). In each park's picture the top two rows are a hot afternoon in December, left, beside a cool one in July,
right, aimed alike at the large tree with the most people in its shade on the hot afternoon: from 50 m, looking toward
the December sun so that the shade under the crowns shows, then from 170 m.
The bottom row is a family from 12 m on the hot Sunday, left, and after school on a December school day, right (the park
from above where no family was out). <b>Every person drawn is simulated.</b></p>
<p class="note"><b>Shade.</b> Viveka's rule: "On hot days (pretty much three seasons out of four, in Australia), people prefer to
sit in the shade of a large tree (though not usually in a forest)". The bake marks the large lone trees: 10 m or taller,
with no more than two other trees within 15 m, outside mapped woods, scrub, heath and forest. Places gather where their
shade falls in the warm hours, and round them up to three times as many spare places that fill only while people seek
the shade, so that some lie in it at any hour; most are empty at any hour. The page casts each crown's shadow from the sun it lights the map with, and fills the places in shade twelve
times as readily as those in the sun when people seek shade, and a twelfth as readily when they seek the sun, with the
park's people as many either way. People seek the shade when the sun stands 35° or more (where the clear-sky UV index
reaches 3, from which Australians are told to seek shade; McKenzie, NIWA, 2026; the Cancer Council) or the air is 26 °C or
warmer (Klemm, Van Hove, Lenzholzer and Kramer 2017: below 26 °C resting park visitors sat in the sun, above it in the
shade); the sun otherwise, and the open under an overcast sky. Without a live reading, the month's share of hours at or
over 26 °C at that hour (Open-Meteo, ERA5, 2016–2025) sets how far they lean. On the July afternoon the sun stands under
35° and the air is cool, so people take the sun.</p>
<p class="note"><b>Children.</b> Each child is drawn from workstream R's bodies (<code>figures.ts</code> <code>BODIES</code>, commit
37ff970): each bone of W's sitting, lying or standing pose keeps the adult's direction and takes its length from the
child's body. Prams are R's, parked with the handle toward the group; the child in one is under the hood. The shares come
from Victoria's travel survey: of the people at rest in parks, about one in eight is under five, and a little over one in
five is of school age at a weekend or in the holidays, one in four after school. Sydney borrows Melbourne's. Near a
playground the families come first. Member 0 of a group is never a child, and no child is alone; a child playing stays
within 10 m of its group, on a way clear of roads, water and buildings.</p>
{"".join(sections)}
'''
open(f'{OUT}/index.html', 'w').write(page)
print('wrote', OUT)
