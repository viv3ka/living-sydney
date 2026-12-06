# Hand-off: trees and seasons, the mechanism (workstream T)

Branch `claude/nature-tree-mechanism-2b6111`, cut from `526af2a`. Nothing pushed, merged or deployed.

A tree in a baked city can now say what it is (its taxon), how that is known (its basis) and where that came from (its
source). The bake takes those from a city's own reader, the page draws each tree from its row of the trait table, and a
click on a tree says it in words. Sydney and Melbourne each have a season of their own in their definitions; a city without
one, Boston's way, draws as before. Since 5 December the bake also takes trees found from the air, and the species a
vegetation map suggests for its own trees ("Two more hooks", below).

## What was built

**Seasons** (`shared/city.ts`, `shared/cities/{sydney,melbourne}.json`, `web/src/engine/sky.ts`, `web/src/main.ts`). A city
may give `season: { grass, mix, note }`. With it, a tree keeps its leaves unless its trait row says it is deciduous, and
then it is bare, flowers and turns in that row's months; the grass follows the city's own twelve monthly values. Without
it, everything runs as before: `phenology()` is Boston's curve alone, and it no longer shifts by half a year for a southern
city, since both southern cities now have seasons of their own. The preview chips (spring, summer, autumn, winter) show the
middle of the city's own season, and a Winter chip appears only for a city with a season. `lb.clock.seasonAt = <ms>` in the
console sets the season's date alone, for checks.

**Tile format: the final bytes** (`tools/bake/tree_hook.py`). Section `t` is unchanged: four int16 a tree (east, ground and south
in sixteenths of a metre, height in tenths). Beside it, index for index, up to three new optional sections:

| section | type | meaning |
|---|---|---|
| `k` | u16 | taxon: an index into `trees.json`'s `taxa`; 0 none |
| `q` | u16 | bits 0–9 source (an index into `trees.json`'s `sources`; 0 none; up to 1,023); bits 10–11 how its height is known (0 the source measured it, or gave a class whose middle it takes; 1 another survey measured that tree, an aerial LiDAR point; 2 estimated: an equation, a fit or a median); bits 12–13 basis (0 representative, 1 estimated, 2 observed); bits 14–15 where the tree stands, for the default mix (0 not recorded, 1 bush, 2 park, 3 street or garden) |
| `c` | u8 | the crown's width in half metres; 0 unknown |

A section of zeros is left out. Every tree tile the new bake writes has `q`, since each tree's setting is recorded (from the
land use under it; none counts as street or garden). So a tile with no `q` was baked before this, and the page draws it as it
always did. Taxa have room for 65,535.

Bits 10–11 of `q` were the top of the source's until 5 December 2026. Every `q` written before then had a source of 0 to 2,
so it reads as heights of the source's own, as does a tile with no `q`. They cost nothing: `q` is there for every tree
already. The crown's byte had one bit to spare, too few for three values, and taking two would have cost the crown its
half metres; sources go from 4,095 to 1,023, still room for every council of both cities several times over.

`trees.json` sits beside `places.json` in the baked city, exactly in the contract's shape, and is written only when a city
gives `TREES`. `codec.py` hashes it into the city's version and gzips it with the rest. The bake says in `meta.json` whether
it wrote one (`"trees": true` or `false`), and the page asks for `city/trees.json` only when it says `true`. A `meta.json`
baked before says nothing, so a city baked before asks for nothing: both live cities had answered a 404 on every visit.

Cost, measured on the Melbourne dev box (89 tree tiles, 81,086 trees, after the codec): the tree tiles were 492,466 bytes;
the setting bits alone, with no hook, make them 535,166 (+42,700, about half a byte a tree, 0.26% of the 16.6 MB box city);
with the fixture's 152 trees added (k, q and c), 537,607.

**The bake hook** (`tools/bake/tree_hook.py`, its use in `tools/bake/bake.py`, documented in `tools/bake/cities/__init__.py`).
The exact signature:

```python
TREE_SOURCES = [{'id': str, 'name': str, 'asof': str, 'licence': str}, ...]   # at most 1,023

def TREES(geo: str, bounds: tuple[float, float, float, float]) -> dict:
    """bounds is (south, west, north, east) in degrees. Returns equal-length sequences, one entry per tree:
         lon, lat   WGS84 degrees
         h          height in metres, always a number (estimate it where the source gives none)
         crown      the crown's width in metres, or NaN
         name       the accepted botanical name (tools/bake/trees/names.csv), or '' when the source names no plant
         common     its common name, or ''
         basis      2 observed (an inventory), 1 estimated (a vegetation map), 0 representative; or those words
         src        the index of its source in TREE_SOURCES, counted from 0
         hsrc       optional: how its height is known. 0 its source measured it (a number, or the middle of a class);
                    1 another survey measured that tree (an aerial LiDAR point); 2 estimated (an equation, a fit or a
                    median). Left out, every height is taken as the source's own."""
```

`geo` is the city's input folder (`.geo/<id>`, or the `BAKE_BOX` one), so a reader finds its `MISC` downloads in
`geo + '/misc'`. The bake calls `TREES` once, in the parent process, before the tile pool starts. It raises `ValueError` with
the reason if a column is missing, the lengths differ, a height is not a number, a basis is not 0–2, a `src` falls outside
`TREE_SOURCES`, or an `hsrc` is not a whole 0, 1 or 2.

For G's reader, whose `Tree.hhow` says how each height was got: 'measured' and 'class' are 0, Vicmap's LiDAR point is 1,
and the USFS equation, the genus median and the median of all are 2. Trees outside the bounds are dropped; heights are held to 0.5–120 m.

For the Melbourne session (G), in a file of its own:

```python
# tools/bake/cities/melbourne_trees.py
import csv, math
TREE_SOURCES = [{'id': 'com-trees', 'name': 'City of Melbourne', 'asof': '2025', 'licence': 'CC BY 4.0'}]

def TREES(geo, bounds):
    S, W, N, E = bounds
    out = {k: [] for k in ('lon', 'lat', 'h', 'crown', 'name', 'common', 'basis', 'src')}
    for r in csv.DictReader(open(geo + '/misc/<the file MISC names>', encoding='utf-8')):
        lon, lat = float(r['<lon column>']), float(r['<lat column>'])
        if not (S <= lat <= N and W <= lon <= E): continue
        name, common = ...   # the council's spelling through names.csv; ('', '') when it names no plant
        out['lon'].append(lon); out['lat'].append(lat)
        out['h'].append(...)   # metres; an estimate where the inventory gives none
        out['crown'].append(... or math.nan)
        out['name'].append(name); out['common'].append(common)
        out['basis'].append(2); out['src'].append(0)
    return out
```

and in `tools/bake/cities/melbourne.py`, the one line the contract allows (city modules import their siblings as `cities.`):

```python
from cities.melbourne_trees import TREES, TREE_SOURCES
```

Then bake as usual (`CITY=melbourne sh tools/bake.sh`, or `bake.py <geo> <out>` with `BAKE_BOX` for a dev box). Before
naming it in `melbourne.py`, `BAKE_TREES=cities.melbourne_trees` bakes with it in place of the city's own;
`BAKE_TREES=trees_fixture` bakes with the fixture. The bake logs `trees from the city N taxa N with a trait row N sources N`.

What the bake does with them: keeps every one, however many a tile holds; drops a tree of its own within 4 m of one, and,
where its own stands in a park or the bush, within 20 m of one that stands in a park or the bush too; fills what is left
under a tile's cap of 5,200 with its own; numbers taxa from 1 in the order they first appear, keeping the first non-empty
common name; and resolves each taxon's `k` against `shared/nature/trees.json` (its species' row, else its genus's, else
null). A city without `TREES` bakes the same trees as before; only `q` is added. How the 20 m was chosen, and what it does
to Melbourne's parks, is under "The bake's own trees beside a council's".

**Shader** (`web/src/engine/trees.ts`, `web/src/engine/species.ts`). Each tree gets one more instanced attribute (`kind`,
two normalized u16: its trait row and its crown width in centimetres). Row 0 is the old drawing, untouched; row 1 a plain
evergreen; rows from 2 the trait table's. A float texture holds five texels a row (leaf colour and how much leaf, flower
colour and how much bloom, bark colour and form style, form width/base/taper and whether the blossom is a mass, autumn
colour and how far turned); the page refills it on the CPU when the date has moved by more than a day and a half or so,
never every frame. Every form has its own shape (`open` gums lumpy, with sparse gaps up close; `tiered`, `palm`, `weeping`,
`shrub` their own styles; the rest by width, crown base and taper); every bark has its colours; a bare tree shows limbs in
its bark colour up close and a haze from afar. A tree with no row is drawn from the city's default mix by its setting:
hashed from its position, so the same tree draws the same at every load, and still representative.

Blossom follows the contract's `flower.show` (`BLOSSOM` in `species.ts`). A `"mass"` (a jacaranda) colours the whole
crown: clusters up close that blend to the flower's colour from afar, and a bare tree in flower keeps its crown. Any
other flowering tree, `"some"` or no `show` at all, moves the whole crown's colour a tenth of the way toward the
flower's at most, as the eye sees it, the same near and far, so that a gum in flower stays a green tree with a pale cast.
It showed round dots of its flower's colour up close until Viveka found them spotty (6 December 2026); see "No more
dots" below. "The blossom from afar" tells how the dots and the tint were matched while there were dots.

**Semi-deciduous rows** (the contract's `semi`, S's proposal of 5 December for the Chinese elm). A row may give
`"semi": { "months": [6, 7, 8] }`, or a plain list, with `cities` as the other month cells have; the page reads it as
tolerantly as `bare`. In those months the crown thins without standing bare: at their depth it holds `SEMI_THIN` of its
leaf less (`species.ts`, 0.5 now, half a deciduous tree's loss as S proposed, since no source gives a share), each tree up
to 0.15 more or less than its fellows. The shader draws the loss as irregular gaps
where clumps of leaves have gone (smooth noise in two octaves, about as much of the crown open as the loss), the tree's limbs
showing through them up close; from afar the crown lets through four fifths of the loss, and its shadow is thinned by
seven tenths of it, as a deciduous crown's is. The leaves that stay
keep their colour: no browning toward bark, which is a deciduous tree's falling leaves. An `autumn` on such a row turns the
crown through its months and into the first `semi` month, as it does into a deciduous tree's first bare month; without one,
a faint dull turn (0.6 × `SEMI_THIN` at most, 0.3 now, against a deciduous row's 0.6). New leaves after the `semi` months
get a deciduous tree's flush times `SEMI_THIN`. A row with `bare` months follows them and ignores `semi`; a row with `evergreen: true` keeps its leaves
whatever `semi` says. The texture marks a semi row with 2 in texel 3's alpha, beside the 1 that marks a mass of blossom.

**Foliage** is drawn so that a crown's lit mid-tone at noon lands on the row's colour, hue included (`foliage()` in
`species.ts`). Until 6 December it was pulled toward the old trees' palette by `FOLIAGE_PULL`, which is gone; why, and
the figures, are under "Trees drawn as their forms".

**The trait table** (`shared/nature/trees.json`) is S's, and stays whole as the record. The page carries a cut of it made at
build time (`web/src/engine/trait-table.ts`, called by a plugin in `web/vite.config.ts`): the rows without their `src`
citations and their typical `height`, which nothing draws from. The table's chunk went from 343 kB (43 kB gzipped) to 26 kB
(3.9 kB). Being made from the file at each build, the cut cannot drift from it; a test sets the texture and every row's look
in every half month from both the whole table and the cut, for both cities, and finds them equal. The page reads the table
tolerantly: a row without a key is skipped; a null or unknown cell falls back (form to round, bark and foliage to defaults,
missing months to none); `flower.cities` and `bare`/`autumn` as `{ months, cities }` are both read.

**Panel** (`web/src/ui/app.ts`, `Species.describe`). A click within about 3 m a pixel finds the nearest drawn crown the ray
passes through, unless a building is nearer. It says, from the tile and `trees.json` alone:

- observed with a taxon: title "London plane", *Platanus × hispanica*, "From the City of Melbourne’s tree inventory, as of
  2025.", height and crown when known, "Observed · City of Melbourne";
- observed without one: "Listed in … tree inventory, as of …, which does not give its species.";
- estimated: "Probably a yellow box, estimated from the State Vegetation Type Map; not surveyed.";
- representative: "Drawn to stand for the trees here. It is not a surveyed tree, so neither its kind nor its size is
  known." (height and crown left out, since a representative tree's are not known).

The height line (`heightWords` in `species.ts`) says how the height is known, from `q`'s bits 10–11: the source's own,
"about 21 m"; another survey's, "about 24 m, measured from the air"; an estimate, "not measured; drawn at about 22 m". An
estimate is never shown as a measurement, and the source line below ("Observed · City of Melbourne") stays the source of
the tree, not of its height. A representative tree still shows no height. If a city ever gives `hsrc` 1 from a survey that
is not aerial, the words "measured from the air" must change with it.

**ARCHITECTURE.md** records the sections, the hook, `trees.json`, the trees renderer, and the new list of what is not
observed.

## What was verified, and how

- **Codec, both sides.** `tools/bake/test_trees.py` runs the fixture through `Hook`, `merge` and `sections`, writes a tile
  with the bake's own `codec.write`, reads it back with a Python decoder, and checks taxa, `q` bits, crowns, the 4 m drop,
  the 20 m reach between park and bush trees (and that a street tree's or an unknown setting's is 4 m), a city tree across a
  tile's edge, 9,400 of a city's trees in one tile all kept, the cap filled after them, and that no hook changes nothing. With `--write` it saves the tile to `tests/fixtures/trees/`, and
  `tests/trees.test.ts` decodes the same bytes with the page's `decodeTile` and matches them section by section, then
  checks rows, crowns and every panel sentence.
- **`meta.json` and the request.** The fixture box baked again through the whole pipeline (bake, shore, codec) says
  `"trees": true` and the page asked for `trees.json` once; baked without the hook it says `false`. Old-format Sydney made
  no request for it. A test stubs `fetch` and checks the page asks only when told to.
- **The bake.** The Melbourne dev box baked without the hook gave `t` and `l` sections identical to the base commit's in all
  89 tiles; only `q` was added. After the last refactor of the tree step, a second no-hook bake was identical to the first in
  every section. Baked with `BAKE_TREES=trees_fixture`: 152 trees from the fixture, 31 of the bake's own dropped within 4 m
  of them, `trees.json` written, codec version changed. After the merge's change for parks and the cap (5 December), the
  same box baked without a hook from HEAD's code and from the change gave the same `t` and `q` in all 89 tree tiles, so
  the land use read beyond each tile's edge changes no tree's setting.
- **In a browser.** Headless system Chrome (Playwright, GPU on), serving the built page and the baked city from disk, at
  60 fps in every shot. On the fixture-baked Melbourne: 15 July, gums and figs in leaf, St Kilda Road's planes bare to their
  limbs; 15 January, planes in leaf; 28 April, planes gold; 15 November, the Carlton Gardens jacarandas purple. Clicks
  showed "London plane / Platanus × hispanica / From Fixture Council’s tree inventory, as of 2026. / Height about 20 m /
  Crown 14 m across / Observed · Fixture Council", the yellow box's estimated sentence, and the representative sentence.
- **How heights are known, end to end** (5 December). The fixture gives every `hsrc`: the planes', figs' and unnamed trees'
  heights the council's, the river red gums' from the air, the jacarandas', elms' and yellow boxes' estimated. The bake's
  test checks the bits, that a reader leaving `hsrc` out gets 0 for every tree, and that 3, 0.5 or a short array is
  refused; the fixture tile, written by the bake's codec, is decoded by the page's in `tests/trees.test.ts`, which checks
  each taxon's bits and every height line. On the fixture box baked again and clicked in headless Chrome: a plane "about
  20 m"; a river red gum "about 24 m, measured from the air"; an English elm and a jacaranda "not measured; drawn at about
  22 m" and "… 12 m", each under "Observed · Fixture Council"; a yellow box "not measured; drawn at about 17 m" under
  "Estimated"; a tree the council lists without a species "about 9 m"; and a representative tree no height.
- **Semi-deciduous rows** (5 December). `tests/trees.test.ts` takes a row of its own in S's shape, `semi` June to August
  with the elm's autumn, and checks in both cities: half its leaf in mid-July and none of its turn left; turned 0.9 and in
  full leaf in mid-May; full in January; a plain list read like the object; Sydney's own months under `cities`; a row with
  `bare` months following them; an evergreen row in leaf; no autumn, a faint turn; a smaller flush than a deciduous row's; and
  the texture's flags (2 semi, 1 mass, 3 both). In headless Chrome, with a temporary, uncommitted edit giving S's proposed
  cells to `ulmus-parvifolia`, on the Royal Park box bake at 15 July: in West Melbourne, where four of the City of
  Melbourne's Chinese elms stand within 30 m of two English elms and 23 evergreens, the Chinese elms are green crowns open in
  irregular gaps with limbs showing through, the English elms bare limbs and the evergreens full; a click named a Chinese elm
  ("Chinese Elm, *Ulmus parvifolia* … not measured; drawn at about 9 m"). A first pattern of round holes on a grid read as
  polka dots and was replaced by the noise.
- **Old-format city.** The local Sydney (baked before this) built with this branch: it loads, its panel says
  representative, and in July its trees stay in leaf. Against the base commit's own build, the mean colour of a block of
  trees and of a block of grass agree within half a level of 255.
- **Boston's defaults.** No Boston definition is on this branch, so a temporary copy of Sydney's without `season` (never
  committed) was built with this branch and compared with the base commit's build at the same view: the same tree and grass
  colours to within 0.1 of a level in two views; the remaining pixel differences sit on crown edges and moving cars.
- `npm run typecheck`; `npx vitest run` and `CITY=melbourne npx vitest run` (all pass; the season tests run for both
  cities); `test_trees.py` passes. It resolves names against the placeholder's five keys, not the live table, so that it
  and the committed fixture stand whatever the table comes to hold; it had begun failing once S's table was merged.

## What was not verified

- Frame rate on a phone. Measured on 5 December only on this Mac standing in for one, which bounds a phone but does not
  settle it ("What the trees cost to draw", below). Before that: on this Mac the species path held 60 fps with 700–770
  tiles loaded. It adds no draw calls, 4 bytes
  a tree, a texture of five texels a row, and five texel reads a vertex; the gum gaps use `discard`, but only nearer than
  0.15 m a pixel. A phone should be checked before release.
- Real council data. At first everything ran on the fixture; S's table was looked at after it was merged, and since then
  Melbourne's council trees, Vicmap's points and F's pools have run in boxes (below).
- The LiDAR branch's setting code: neither Sydney nor Melbourne bakes from LiDAR (`HAG = None` in both), so it is Boston's
  path and was not run. It uses the same helper as the OpenStreetMap path, which was.
- The in-app browser pane: it needed an approval in the app that no one could give over Remote Control, so the look was
  taken in headless Chrome instead. Screenshots are in the scratchpad until it is cleared.
- A full rebake of either city. Only boxes were baked: Melbourne's dev box with the fixtures, the box from the CBD to Royal
  Park with Melbourne's own trees, the box of central Melbourne with Vicmap's points, and a box of the North Shore with F's
  pools. What the whole of each would hold with the two new hooks is estimated, not baked.
- A phone. The cost of the trees from the air was measured on this Mac standing in for one, as before.

## The look with S's table (5 December 2026)

After the merge of S's table (137 rows) and the change to blossom above, in headless Chrome as before, at 5 December and at
15 July, at the fixture-baked Melbourne box and at the old-format Sydney. S's table has no `show` yet, so the jacaranda's
case was checked by giving its row `"show": "mass"` in a local edit used for one build and then undone; it is not committed.

- **Queen Victoria Gardens, 5 December.** No tree is drawn white. The river red gums and the other gums in flower, a third
  of the representative trees there, are green with fine cream dots up close and a faint pale cast from across the park.
  At 15 July the planes stand bare, the gums in leaf, and the spotted gums, which the table has flowering in July, the same
  faint dots.
- **Fitzroy Gardens up close, 5 December.** The dots are round on every face of the crown. (A first try with a finer 2D
  grid drew streaks like rain on the large faces of big crowns; the dots replace it.)
- **Carlton Gardens, 5 December, with the local `mass` edit.** The jacarandas are purple whole crowns, as before.
- **Overview, 5 December.** No crown reads white or as another colour from 2.6 km.
- **Old-format Sydney (Hyde Park), 5 December and 15 July.** Unchanged: the old trees, in leaf in both, and the
  representative sentence on a click. A tile with no `q` never reads the table, so blossom cannot reach it.
- Frame rate stayed at 60 fps throughout.

**The sourced foliage colours did not sit quietly beside the old palette**, so they are now pulled toward it (decided by
the orchestrating session, 5 December; figures after the pull follow). S's foliage comes from a word palette in its
`rules.json`: "green" is `#4b6b2f` (16 rows, the river red gum and spotted gum among them) and "dark green" `#2f4a24` (16
rows, the English elm among them). Lit in the shader, in the 5 December screenshot of Queen Victoria Gardens, a vivid crown
of the first measures about rgb(96,139,43), saturation 0.5 in HSL, and a dark one of the second about rgb(63,111,38), 0.49;
crowns of Sydney's old-format city measure 0.2 to 0.36. Beside the yellow box's
grey-green (`#718169`, rendered 0.16), Melbourne's parks read greener and more varied than the old city, and the gums,
whose leaves are dull and grey-green to the eye, read as the most vivid trees in a park. Rows with no foliage (91 of 137)
fall back to `#5d7040`, close to the old palette.

After the pull (`FOLIAGE_PULL` 0.7), on a fresh bake of the fixture box through the whole pipeline, at the same view:

| | before | after |
|---|---|---|
| "green" `#4b6b2f` (red gum, spotted gum) as drawn from | s 0.39, l 0.30 | `#5d7746`, s 0.26, l 0.37 |
| "dark green" `#2f4a24` (English elm) | s 0.35, l 0.22 | `#4f6d42`, s 0.24, l 0.34 |
| yellow box `#718169` | s 0.10, l 0.46 | `#677560`, s 0.10, l 0.42 |
| no colour of its own (`#5d7040`; a fig, a plane) | s 0.27, l 0.35 | `#66774c`, s 0.22, l 0.38 |
| crown pixels, Queen Victoria Gardens, 5 December: saturation 25th/50th/90th percentile, mean lightness | 0.30 / 0.39 / 0.52, 0.32 | 0.25 / 0.31 / 0.40, 0.35 |
| the same, 15 July | 0.27 / 0.38 / 0.55, 0.32 | 0.25 / 0.31 / 0.40, 0.35 |
| a vivid crown sampled on screen | rgb(96,139,43), s 0.53 | rgb(119,149,73), s 0.34 |
| old-format Sydney's crowns (Hyde Park), for comparison | | 0.28 / 0.31 / 0.48, 0.34 |

(Saturation and lightness are HSL in sRGB; "crown pixels" are those darker than the grass with green the strongest
channel.) The parks now sit at the old city's median saturation and lightness, the gums no longer the most vivid trees,
while the yellow boxes stay grey-green, the elms darker, and the rows visibly apart. The amount is Viveka's to judge on the
rebaked Melbourne: change `FOLIAGE_PULL` in `web/src/engine/species.ts`. (On 6 December the pull gave way to drawing each
row's colour as lit; see "Trees drawn as their forms".)

**Other rows that draw badly, for S** (nothing in the table was changed):

- 22 rows have `evergreen: null` and no bare months, and so draw in leaf all year. Among them are the genus rows of
  deciduous genera, `acer`, `celtis`, `fraxinus`, `quercus`, `tilia` and `ulmus`, which every maple, hackberry, ash, oak,
  lime and elm without a row of its own falls back to; and `celtis-australis` and `ulmus-parvifolia`. An elm that is not
  an English elm stands in full leaf in July.
- `brachychiton-acerifolius`, the Illawarra flame tree, has no `flower`, so its red blossom is never drawn.
- Candidates for `"show": "mass"`, if a source says so. S has since marked the golden wattle (`acacia-pycnantha`) and the
  jacaranda (species and genus); still without: the other wattles in flower (`acacia-dealbata`, `acacia-mearnsii`), the
  bottlebrush (`callistemon-viminalis`), the silky oak (`grevillea-robusta`) and, once it has a `flower`, the Illawarra
  flame tree. Without `show` they draw as dots, which is safe. With S's `mass`, and no local edit, the Carlton Gardens
  jacarandas are purple crowns on 15 November.
- 81 rows have no `form` and draw as `round`, among them the London plane, the jacaranda and the brush box; 89 have no
  `bark`. Both fall back quietly, and none of it looks wrong, only plainer than it could.
- The rows' `height` (the river red gum's 9 m, the plane's 13 m) is low for mature trees, but nothing draws from it: a tree
  takes its height from its tile.

## The bake's own trees beside a council's (5 December 2026)

G's bake of central Melbourne showed the scatter standing among surveyed trees (516 of the bake's own beside the council's
1,206 around Fitzroy Gardens; a click aimed at a 2.5 m council tree there selected a 16.6 m invented one 7.6 m away), and
the cap of 5,200 cutting 8,659 council trees from four tiles around Royal Park. Two changes to the merge
(`tree_hook.merge`, `Hook.tile`, `Hook.around`):

- **Every tree a city gives is kept**, however many a tile holds. The bake's own fill only what is left under the cap, so
  a tile with 5,200 or more of the city's trees has none of its own.
- **In a park or the bush, the reach is 20 m.** A tree of the bake's own is dropped within 4 m of one of the city's, as
  before; where it stands in a park or the bush (bits 14–15 of `q`), also within 20 m of one of the city's that stands in
  a park or the bush too. In a street or garden the 4 m stands, since a council lists its streets but not the gardens
  behind them. The city's trees across a tile's edge count too (`Hook.around`), so the bake reads land use 20 m beyond each
  tile (`area_classes(x0, n0, EDGE)` in `bake.py`) to know where they stand.

**How the distance was chosen.** A box from the CBD to Royal Park (`BAKE_BOX=-37.83,144.92,-37.77,144.99`, 49 tiles, the
whole map's inputs cloned from G's worktree, Vicmap fetching barred) was baked with the old 4 m rule, and the bake's own
trees left in each park were counted against every reach, the parks' outlines taken from OpenStreetMap. The bake's own
trees inside each park, with any council tree counting:

| park | council trees | 4 m | 15 m | 20 m | 25 m | 40 m |
|---|---|---|---|---|---|---|
| Fitzroy Gardens, 26 ha | 1,461 | 594 | 7 | 0 | 0 | 0 |
| Treasury Gardens | 249 | 337 | 2 | 0 | 0 | 0 |
| Carlton Gardens, 16.5 ha | 650 | 296 | 47 | 32 | 23 | 6 |
| Flagstaff Gardens | 241 | 138 | 16 | 2 | 2 | 0 |
| Queen Victoria Gardens | 186 | 171 | 14 | 2 | 0 | 0 |
| Kings Domain | 1,014 | 587 | 60 | 35 | 23 | 12 |
| Royal Botanic Gardens (no council survey) | 24 | 2,153 | 2,071 | 2,016 | 1,957 | 1,862 |
| Edinburgh Gardens (no council survey) | 0 | 385 | 363 | 349 | 327 | 291 |

Fitzroy and Treasury Gardens empty at 20 m, and Flagstaff and Queen Victoria Gardens come down to 2. Past 20 m little more
goes from the surveyed parks, and more goes from the edges of the unsurveyed ones. **Carlton Gardens cannot be emptied by
a distance**: its last trees stand on open lawns, 25 of the 32 at 20–30 m from a council tree and the farthest 62 m. Of
Kings Domain's 35, 28 stand on the Sidney Myer Music Bowl's lawn.

**Where this departs from the decision as written.** Edinburgh Gardens has no council tree in it, yet at 20 m it lost 36
of its 385 to council street trees along its fence, and the Botanic Gardens lost 137. A street tree outside a
park says nothing of whether the park was surveyed, so the reach is measured only to the city's trees that stand in a park
or the bush themselves. In the surveyed parks this changes nothing but Queen Victoria Gardens (4 left, not 2). The
unsurveyed parks keep nearly all their trees: Edinburgh Gardens 384 of 385, Gosch's Paddock 118 of 118, the Melbourne
General Cemetery 749 of 756. To return to the rule as written, measure `park` in `merge` against every one of `near`.

**The final bake of the same box**, with this rule, against one with HEAD's merge:

- All 81,046 council trees in the box are kept; the old merge kept 72,387, the 8,659 G counted having fallen to the cap.
  Every council tree the old tiles held is in the new ones, and the street lights are unchanged.
- The bake's own fall from 20,793 to 17,400. Only one tile, the Botanic Gardens', gains any it did not have: 116 that the
  old cap had cut, now with room.
- Fitzroy and Treasury Gardens, Argyle, University and Murchison Squares, J.J. Holland Park and three reserves hold the
  council's trees alone. Carlton Gardens keeps 32 of the bake's own, Kings Domain 36, Flagstaff, Lincoln Square and
  Docklands Park 2 each, Queen Victoria Gardens 4. Parks no council lists keep their scatter: the Botanic Gardens 2,209,
  Yarra Park 917, Edinburgh Gardens 384, Darling Gardens 293.
- G's case: the 2.5 m council tree in Fitzroy Gardens, clicked in headless Chrome, now names itself ("Laurestinus,
  *Viburnum tinus* … not measured; drawn at about 3 m"); both 16.6 m trees beside it are gone.

**The edge of Royal Park.** The City of Melbourne lists Royal Park whole: 25,161 trees in its 206 ha, the ovals and the
grassland left open. 203 of its hectares lie in the four tiles past the cap (9,350, 7,358, 6,808 and 5,943 council
trees), so none of the bake's own stand there, in the park or in the Parkville and North Melbourne gardens those tiles
cover. That was so before this change too, when the city's trees filled the cap. Inside its outline the bake's own stand
only in two slivers outside those tiles: 7 in half a hectare of bush on its western edge by the Moonee Ponds Creek, 1 at
its southern tip.

**Parks the council lists in part.** Carlton Gardens and Kings Domain, above: where a lawn or a stretch of grounds lies
more than 20 m from any listed tree, the scatter stays there, as it would in a park nobody listed. Where a listed park
meets an unlisted one, as Kings Domain meets the Botanic Gardens, a 20 m strip of the unlisted one along the boundary loses
its scatter. A rule by the park rather than by distance would empty Carlton Gardens: in this box the parks a council
surveyed hold 33 to 514 of its trees a hectare (Carlton Gardens 39, Fitzroy Gardens 56), the ones it did not under 1. The
bake would need each park's outline and the city's trees inside it before the tiles are cut. Not built; it is the
orchestrating session's call.

**A tile of 9,350 trees** (Royal Park's, `t/-2_2`), checked in headless Chrome on this Mac (high tier, 1280 × 800, timer
queries around one render of the scene):

- It draws: all 9,350 at near range, at 60 fps with the render scale held at 1. On 15 July the park's natives keep their
  leaves while the street trees along Flemington Road stand bare.
- It picks: a click on a Blackwood in it gave "Blackwood, *Acacia melanoxylon*, from the City of Melbourne's tree
  inventory … not measured; drawn at about 4 m". A click aimed at a red gum selected the yellow box whose crown stood in
  front of it, "about 14 m, measured from the air", as picking does anywhere. A pick takes 0.14–0.19 ms there against
  0.06–0.10 ms over Fitzroy Gardens, once a click.
- What it costs: 73,626 bytes gzipped, the largest tree tile (the median is 13,236), about 7.9 bytes a tree; 0.13 ms to
  decode against 0.02–0.03 ms for an ordinary tree tile; 12 bytes a tree on the GPU and 13 kept for picking, about 230 kB
  in all. On the GPU, 90 triangles a tree up close, 841,500 for the tile. Overlooking Royal Park from 350 m, 24,583 trees
  in four tiles took 2.6–2.8 ms a render, 1.0 ms without the three dense tiles and 0.9 ms with no trees at all; from
  1,100 m, 38,566 trees took 3.5–4.0 ms, 1.35 ms without the four dense tiles. Over Fitzroy Gardens from 1,100 m, 15,316
  trees took 2.4 ms. Trees cost about 0.07 ms per thousand drawn on this Mac, wherever they stand; the dense tiles cost
  more only because they hold more. A phone has not been tried. *These render times came from the GPU's timer queries,
  which on this Mac do not time a frame truly; "What the trees cost to draw", below, measures again and supersedes them.*

## What the trees cost to draw (5 December 2026)

Measured once both cities were live on new tiles, Sydney's `8f05875406` and Melbourne's `aced79d971`, against the tiles
they replaced, `5e2f970947` and `e7f2015ecb`: the same code, the same views, 2 pm on 5 December.

**In short.** On this Mac the new tiles cost 0–19% more a frame on a laptop's window where people look (Hyde Park, St
Kilda Road, Royal Park), 2–34% more on a phone's, and next to nothing in the far views. All of it is the trees, and all
of that is their number: the councils' street trees put one and a half to three times as many trees in those views, and
a tree costs no more than it did. The crowns' true widths, the gum gaps' `discard` and picking cost little or nothing.
What the new tiles added grows with the trees, not the pixels, and the larger part of a tree's cost is its vertices: the
mesh was drawn unindexed, so the vertex shader ran 240 times for a crown of 42 corners, reading the species' texels each
time. Drawn indexed, the same mesh gives the same pixels, bit for bit, and takes back most of what the new tiles added:
they now cost within a few per cent of the old. That change is committed here. On a phone the GPU, not the CPU, sets the
frame, so the same savings count ten times over or more; what a person should expect is estimated at the end, and should
be read off a phone.

**How it was measured.** Headless Chrome 158 on this Mac (Apple M1 Ultra, 64 GPU cores), drawing through ANGLE on Metal,
with vsync and Chrome's frame-rate limit off. The page is this branch's build, before and after the change below; the
tiles are the release tars, unpacked into the scratchpad and served by request interception. The old tars have no
`trees.json`, so their trees draw the old way, in leaf, with the old crowns. Each page stands at a view and waits until
every tile is in, the far terrain and skyline too, which the page keeps fetching in the background at medium and high
for a while after the first view. Then it draws by hand: runs of 60 frames back to back (20 at a phone's size), each run
closed by reading back a pixel, so the time is wall time over frames and holds everything a frame does: the shadow map
every 24th frame, the water's mirror every other, the scene and the post chain. The pages being compared are open side
by side in one browser and take turns, trees on and then off, in alternating blocks; a page not being timed draws
nothing. Two windows: a laptop's (1440 × 900 at 2×) and a phone's (390 × 844 at 3×, touch, as an iPhone 13–15 reports
itself). The harness and every run's results are in the orchestrating session's notes folder, `trees-perf-harness/`,
since the scratchpad they ran in may be cleared.

Four things nearly spoiled it, and the next person to measure should know them:

- **This Mac's GPU timer cannot be trusted per frame.** Timer queries (`EXT_disjoint_timer_query_webgl2`) around each
  frame read a high-tier frame at 13–18 ms that throughput puts at 3–4 ms. They also read light frames as slower than
  heavy ones: a scene without trees at 11–15 ms against 1.9–3.4 ms with them, on the same page, alternating, with
  nothing else running. An Apple GPU lowers its clock when work arrives in short bursts, and ANGLE's Metal timer appears
  to time whole command buffers, idle time included. The timings earlier in this hand-off that came from timer queries
  (the 9,350-tree tile's "0.07 ms per thousand") are superseded by these.
- **macOS's own background work** (`mediaanalysisd`, the Photos analysis, which uses the GPU; Spotlight; iCloud) ran
  throughout, at a load average of 3.5 to 52. Runs one after another could not be compared: Melbourne's old tiles went
  from 13 to 300 ms a frame in the middle of one. Runs side by side in one browser can, since the load falls on both.
- **The background fetch** of far terrain and skyline, two tiles a frame, put uploads into frames being timed until the
  wait covered it.
- **The page does not repeat itself.** Two loads of one build, drawn at the same pinned time, differ in 8–16% of their
  pixels, and one page drawn twice differs more the longer between: something in it reads the wall clock or draws random
  numbers. Pixels can be compared only within one page with `performance.now`, `Date.now` and `Math.random` held fixed.

**What changed in the tiles.** Counted from the tars:

| | trees | with a crown width | most in a tile | crowns' area (estimated) |
|---|---|---|---|---|
| Sydney `5e2f970947` | 17,646,430 | 0 | 5,200 | 1,506 km² |
| Sydney `8f05875406` | 17,687,950 | 49,564 | 5,200 | 1,509 km² |
| Melbourne `e7f2015ecb` | 4,580,647 | 0 | 5,200 | 318 km² |
| Melbourne `aced79d971` | 5,124,377 | 339,467 | 9,350 | 325 km² |

The crowns' area sums each tree's crown as the page draws it, without a row's own width. Across a whole city the new
tiles hold a little more: 0.2% more trees in Sydney and 12% in Melbourne, and 0.2% and 2% more crown. But the trees they
add stand where people look, in the councils' streets in the centres. Sydney's tile over Surry Hills went from 387 trees
to 2,779, Melbourne's over South Melbourne from 477 to 3,857, and Royal Park's from 5,200 to 9,350. The true crowns are
not wider on the whole: Royal Park's tile held 0.44 km² of crown under the old scatter and holds 0.21 km² of the
council's.

**Old tiles against new, before and after the remedy.** Three pages side by side: the old tiles and the new with the
code as it was, and the new tiles with the tree's mesh indexed (below). Milliseconds a frame, the fastest tenth of the
runs (the machine was busier than in the first runs, and the fastest tenth is what it disturbs least); a frame at 60 fps
has 16.7 ms. The trees' share is the frame with trees less the frame without.

A laptop's window, 1440 × 900 at 2×:

| view | tier | internal pixels | old tiles | new tiles | new, mesh indexed | trees' share: old | new | new, indexed | trees drawn, old → new |
|---|---|---|---|---|---|---|---|---|---|
| Hyde Park | high | 2592 × 1620 | 4.12 | 4.61 (+12%) | 4.25 (+3%) | 0.49 | 0.78 | 0.57 | 6,525 → 17,837 |
| Hyde Park | medium | 2191 × 1369 | 3.37 | 3.61 (+7%) | 3.47 (+3%) | 0.31 | 0.54 | 0.45 | 5,316 → 14,349 |
| Hyde Park | low | 1833 × 1146 | 2.01 | 2.18 (+9%) | 2.03 (+1%) | 0.18 | 0.37 | 0.26 | 4,288 → 11,232 |
| Hyde Park | mini | 1549 × 968 | 1.25 | 1.48 (+18%) | 1.41 (+13%) | 0.03 | 0.20 | 0.15 | 3,542 → 8,805 |
| Harbour, far | high | 2592 × 1620 | 5.62 | 5.83 (+4%) | 5.66 (+1%) | 0.17 | 0.58 | 0.25 | 18,421 → 30,314 |
| Harbour, far | medium | 2191 × 1369 | 5.73 | 5.81 (+2%) | 5.88 (+3%) | 0.52 | 0.00 | 0.25 | 6,357 → 14,763 |
| Harbour, far | low | 1833 × 1146 | 3.66 | 3.52 (−4%) | 3.51 (−4%) | 0.40 | 0.10 | 0.01 | 2,438 → 7,433 |
| Harbour, far | mini | 1549 × 968 | 2.16 | 2.15 (−1%) | 2.01 (−7%) | 0.00 | 0.10 | 0.00 | 663 → 2,867 |
| St Kilda Road | high | 2592 × 1620 | 6.12 | 6.77 (+11%) | 5.86 (−4%) | 0.45 | 1.29 | 0.28 | 13,958 → 21,630 |
| St Kilda Road | medium | 2191 × 1369 | 5.04 | 5.06 (0%) | 5.03 (0%) | 0.63 | 0.57 | 0.54 | 11,320 → 17,452 |
| St Kilda Road | low | 1833 × 1146 | 2.50 | 2.80 (+12%) | 2.56 (+2%) | 0.18 | 0.49 | 0.21 | 8,909 → 13,697 |
| St Kilda Road | mini | 1549 × 968 | 1.61 | 1.72 (+7%) | 1.63 (+1%) | 0.13 | 0.28 | 0.18 | 7,148 → 10,949 |
| Royal Park | high | 2592 × 1620 | 4.58 | 4.96 (+8%) | 4.57 (0%) | 0.94 | 1.32 | 0.85 | 12,013 → 27,389 |
| Royal Park | medium | 2191 × 1369 | 3.59 | 4.04 (+13%) | 3.74 (+4%) | 0.56 | 1.08 | 0.74 | 9,966 → 22,745 |
| Royal Park | low | 1833 × 1146 | 2.14 | 2.52 (+18%) | 2.16 (+1%) | 0.41 | 0.85 | 0.48 | 8,214 → 18,633 |
| Royal Park | mini | 1549 × 968 | 1.39 | 1.65 (+19%) | 1.45 (+4%) | 0.24 | 0.52 | 0.33 | 6,989 → 15,648 |
| Melbourne, far | high | 2592 × 1620 | 7.12 | 7.53 (+6%) | 7.09 (−1%) | 0.49 | 0.80 | 0.35 | 20,439 → 45,910 |
| Melbourne, far | medium | 2191 × 1369 | 6.30 | 6.49 (+3%) | 6.39 (+1%) | 0.17 | 0.30 | 0.00 | 9,869 → 20,485 |
| Melbourne, far | low | 1833 × 1146 | 3.92 | 3.60 (−8%) | 3.74 (−5%) | 0.36 | 0.10 | 0.06 | 4,843 → 9,095 |
| Melbourne, far | mini | 1549 × 968 | 2.73 | 2.54 (−7%) | 2.52 (−8%) | 0.12 | 0.08 | 0.00 | 2,070 → 3,216 |

A phone's window, 390 × 844 at 3×:

| view | tier | internal pixels | old tiles | new tiles | new, mesh indexed | trees' share: old | new | new, indexed | trees drawn, old → new |
|---|---|---|---|---|---|---|---|---|---|
| Hyde Park | mini | 585 × 1266 | 1.21 | 1.28 (+6%) | 1.24 (+2%) | 0.18 | 0.28 | 0.26 | 3,230 → 7,343 |
| Hyde Park | low | 585 × 1266 | 1.35 | 1.54 (+14%) | 1.41 (+4%) | 0.19 | 0.38 | 0.26 | 3,836 → 9,108 |
| Hyde Park | medium | 780 × 1688 | 2.37 | 2.71 (+15%) | 2.45 (+4%) | 0.16 | 0.59 | 0.31 | 4,699 → 11,444 |
| Hyde Park | high | 780 × 1688 | 2.28 | 2.76 (+21%) | 2.45 (+7%) | 0.24 | 0.74 | 0.42 | 5,734 → 14,105 |
| Harbour, far | mini | 585 × 1266 | 0.97 | 1.05 (+8%) | 1.24 (+27%) | 0.00 | 0.00 | 0.01 | 461 → 1,736 |
| Harbour, far | low | 585 × 1266 | 1.51 | 1.56 (+3%) | 1.56 (+3%) | 0.03 | 0.05 | 0.02 | 1,714 → 4,429 |
| Harbour, far | medium | 780 × 1688 | 2.81 | 2.85 (+1%) | 2.86 (+2%) | 0.01 | 0.07 | 0.07 | 4,078 → 8,469 |
| Harbour, far | high | 780 × 1688 | 3.15 | 3.02 (−4%) | 2.91 (−8%) | 0.28 | 0.22 | 0.04 | 8,668 → 14,771 |
| St Kilda Road | mini | 585 × 1266 | 0.92 | 0.93 (+2%) | 0.93 (+1%) | 0.01 | 0.05 | 0.05 | 6,903 → 10,251 |
| St Kilda Road | low | 585 × 1266 | 1.00 | 1.17 (+17%) | 1.18 (+18%) | 0.03 | 0.21 | 0.19 | 8,461 → 12,423 |
| St Kilda Road | medium | 780 × 1688 | 1.81 | 2.17 (+20%) | 1.89 (+4%) | 0.15 | 0.51 | 0.19 | 10,630 → 15,489 |
| St Kilda Road | high | 780 × 1688 | 1.92 | 2.39 (+25%) | 2.00 (+5%) | 0.15 | 0.71 | 0.29 | 13,008 → 18,927 |
| Royal Park | mini | 585 × 1266 | 0.87 | 0.93 (+7%) | 0.92 (+6%) | 0.00 | 0.05 | 0.02 | 4,499 → 11,161 |
| Royal Park | low | 585 × 1266 | 0.97 | 1.30 (+34%) | 1.12 (+16%) | 0.02 | 0.33 | 0.16 | 5,357 → 13,423 |
| Royal Park | medium | 780 × 1688 | 1.87 | 2.17 (+16%) | 1.87 (0%) | 0.36 | 0.66 | 0.39 | 6,565 → 16,532 |
| Royal Park | high | 780 × 1688 | 1.98 | 2.46 (+24%) | 1.97 (−1%) | 0.41 | 0.97 | 0.47 | 7,926 → 19,922 |
| Melbourne, far | mini | 585 × 1266 | 1.26 | 1.35 (+7%) | 1.38 (+9%) | 0.00 | 0.05 | 0.03 | 1,981 → 2,895 |
| Melbourne, far | low | 585 × 1266 | 1.74 | 1.76 (+1%) | 1.70 (−2%) | 0.05 | 0.06 | 0.05 | 4,048 → 6,682 |
| Melbourne, far | medium | 780 × 1688 | 3.42 | 3.37 (−2%) | 3.34 (−2%) | 0.26 | 0.21 | 0.17 | 7,196 → 12,740 |
| Melbourne, far | high | 780 × 1688 | 4.03 | 4.15 (+3%) | 3.92 (−2%) | 0.54 | 0.56 | 0.33 | 14,443 → 27,779 |

At the views people look at (Hyde Park, St Kilda Road, Royal Park) the new tiles cost 0–19% more than the old on the
laptop's window and 2–34% more on the phone's, the most at a phone's medium and high, where its frame is the GPU's work.
Indexed, they cost within 4% of the old on the laptop's window but for Hyde Park at mini (+13%), and within 7% on the
phone's but for St Kilda Road and Royal Park at low (+16–18%, 0.15–0.2 ms, in a frame this Mac's CPU sets: below). The
trees' share falls back to near the old tiles' at every view and tier. The far views barely change: there a few thousand
trees take at most a few tenths of a millisecond, and the differences are within the runs' noise. An earlier pair of
runs, old tiles against new only, at a quieter hour, agreed (medians): on the laptop's window +6–14% at Hyde Park and
Royal Park, −5 to +7% at St Kilda Road, −2 to +3% far away; on the phone's, +8–35% at medium and high near by, at most
7% at mini and low.

**Where the cost goes.** Each suspect was switched off in turn in the new tiles' page, and the trees' share measured
again (laptop's window; on a busier machine than the tables above, so the absolute figures run higher; the fastest
tenth):

| view | tier | trees drawn | as drawn | fragments discarded at once | no crown widths | every tree on row 0, Boston's | no gum gaps | at most 5,200 a tile | the mesh indexed |
|---|---|---|---|---|---|---|---|---|---|
| Hyde Park | high | 17,837 | 0.96 | 0.33 | 0.99 | 0.76 | 0.75 | 1.00 | 0.61 |
| Hyde Park | low | 11,232 | 0.61 | 0.35 | 0.46 | 0.34 | 0.50 | 0.50 | 0.25 |
| Harbour, far | high | 30,314 | 0.80 | 0.46 | 0.51 | 0.42 | 0.73 | 0.56 | 0.44 |
| Harbour, far | low | 7,433 | 0.30 | 0.16 | 0.02 | 0.00 | 0.00 | 0.08 | 0.07 |
| St Kilda Road | high | 21,630 | 0.88 | 0.33 | 0.69 | 0.47 | 0.93 | 0.79 | 0.51 |
| St Kilda Road | low | 13,697 | 0.54 | 0.39 | 0.36 | 0.25 | 0.42 | 0.42 | 0.20 |
| Royal Park | high | 27,389 | 1.20 | 0.70 | 0.91 | 0.87 | 1.15 | 0.81 | 0.85 |
| Royal Park | low | 18,633 | 0.79 | 0.59 | 0.71 | 0.47 | 0.81 | 0.47 | 0.50 |

- *Vertices, not pixels.* With every tree fragment thrown away at its start, so that little but the vertices is left, a
  third to three quarters of the trees' share remains. The pixel sweep says the same from the other side: at Hyde Park,
  high, the new tiles' trees cost a fixed 0.35 ms plus 0.04 ms for every million pixels; the old tiles' 0.09 ms plus
  0.04. At Royal Park, the new tiles' trees cost a fixed 0.76 ms and nothing measurable for each million pixels; the old
  tiles' 0.07 ms and 0.09. What grew is the fixed part, the vertices of two to three times as many trees; what each
  pixel costs did not.
- *The crowns' widths:* drawing every council tree at the size its height gives instead of its measured width saves 0 to
  0.3 ms, about what these runs vary by. Council trees at their true widths, up to 35 m across, do not overdraw more
  than the scatter did: their crowns are no wider on the whole (above).
- *The texel reads:* sending every tree to row 0 of the trait texture, so that all read the same texels and all look
  like Boston's tree, saves 0.2–0.4 ms. The reads are the species path itself, five a vertex, so they are part of the
  vertex cost, and the indexed mesh cuts them with the rest.
- *The gaps' `discard`:* nothing measurable. It acts only nearer than 0.15 m a pixel.
- *The count:* holding each tile to 5,200 trees saves what the trees removed would have cost, no more; it would cut
  council trees out of the parks, so it is no remedy.
- *Picking:* 0.004–0.23 ms of the CPU's time once a click (0.31 ms at a phone's size), against 0.006–0.12 ms on the old
  tiles. Nothing a frame.
- *The CPU:* with Chrome's CPU slowed fourfold, a phone-sized frame took 1.7–2.9 ms with old and new tiles alike, and
  the trees' share stayed within the runs' noise (−0.2 to +0.3 ms). The page's own work for a tree each frame is a count
  per tile, not per tree.

**The remedy: the tree's mesh indexed** (`web/src/engine/trees.ts`, `tiles.ts`). three's icosahedron lists every corner
again in each face that meets there, bit for bit, and the old mesh copied that: 240 vertices for the near crown and 30
for its trunk, 60 for the far tree, every one of them through the vertex shader, which is where a tree's cost lies. The
mesh now keeps each distinct corner once with an index over them: 42 and 12 for the near tree, 12 for the far one, the
same 90 and 20 triangles in the same order. Every value the vertex shader computes comes from the position and the
tree's instance data, so a shared corner gives the same result in every face. The trunk is still told apart by
`gl_VertexID`, which in an indexed draw is the index, so its test now starts at vertex 42, not 240.

It draws the same pixels. In one page, with the clock and random numbers held, each view was drawn with the indexed
mesh, then with the old flat mesh and the old trunk test, then indexed again: Hyde Park from 650 m and 160 m and the
harbour from 4.3 km, Royal Park, St Kilda Road from 160 m and Melbourne from 4.2 km, at high and at mini, 2880 × 1800
and 2160 × 1350 pixels. Ten of the twelve frames were identical to the bit. In the other two, at Royal Park, the page
itself did not repeat exactly (7 and 60 pixels differed by at most 3 levels in 255 between two draws of the same mesh),
and the old mesh against the new differed by as little (2 and 75 pixels, at most 3 levels). As a control the comparison
must catch, the flat mesh under the new trunk test changed from 16,000 pixels (Melbourne from 4.2 km at mini, where
trees are specks) to 3.4 million. A test in `tests/trees.test.ts` checks that the indexed mesh expands to the old one's
triangles exactly.

What it saves is in the tables above: 0.1–0.5 ms of this Mac's frame at the views near by, a third to a half of the new
tiles' trees, at every tier but a phone's mini and low, where this Mac's GPU does not set the frame. The shadow map,
which draws the near trees again every 24th frame, gains the same way, and is inside those timings. Nothing else
changes: the instance data, the draw calls and the triangles are as they were.

**Stand-ins for a weaker device, and what each does and does not show.**

- *A phone's window* (390 × 844 CSS pixels at 3×, touch). It shows what the page asks of a phone: its starting tier, the
  internal size at each tier (585 × 1266 at mini and low, 780 × 1688 at medium and high), and how many trees it draws
  (in the tables above). Timed on this Mac it shows little more: at mini and low a frame takes 0.9–1.8 ms with old tiles
  and new, the trees' share at most 0.4 ms, and the indexed mesh changes little, because at that size this Mac's frame
  waits mostly on its CPU (the page's own work and Chrome's, turning WebGL into Metal) while the GPU idles. At medium
  and high the GPU begins to count, and there the new tiles cost 0.1–0.55 ms more than the old, and indexed 0.0–0.2 ms.
- *Fewer pixels and more* (the same view at 0.1, 1, 4.2 and 9 million internal pixels, capped by each tier's own size).
  It splits a frame into what grows with pixels and what does not, and so shows that what the new tiles added does not
  grow with pixels (under "Where the cost goes"). A phone's smaller screen will not shrink the trees' cost; only fewer
  trees or cheaper ones will.
- *A smaller GPU, by ratio.* No setting slows this Mac's GPU. An iPhone's GPU is the same design with 4 to 6 cores
  against 64, at much the same clock, and 34–51 GB/s of memory bandwidth against 800: 10–16 times narrower, 16–24 where
  memory is the limit, and it slows further when it warms. Multiplying this Mac's GPU time by that gives an estimate,
  and is said as one below. For frames as short as these it errs high, since work this small does not fill 64 cores. No
  ratio here is trusted for Android phones, whose GPUs are of other designs.
- *A phone's CPU* (Chrome's CPU throttle at 4×, its "mid-tier mobile"). It slows the page's main thread, not the GPU or
  Chrome's GPU process. A phone-sized frame then took 1.7–2.9 ms, the same with old tiles and new, and the trees' share
  stayed within the noise: the page's own work per frame is not where a phone will struggle.
- *Software rendering* (SwiftShader, Chrome's CPU rasteriser, which the page normally refuses and shows a film for), at
  a phone's window and mini. A device far slower than any phone: 355 ms a frame on Sydney's old tiles and 416 on the new
  at Hyde Park, 370 and 436 at Royal Park, the trees 53 → 112 and 107 → 189 ms, the same per tree as before. The indexed
  mesh saved 0 and 24% of the trees' share in the two views, with too few runs to say which is nearer. Its proportions
  are a CPU's, where pixels cost more than vertices, not a phone GPU's.

**How the governor decides** (`Engine.adapt`, every half second, from the frame interval alone). A half second averaging
over 20 ms is slow, over 45 ms twice slow, under 17.6 ms fast. Five slow marks take 0.1 off the render scale, down to
the tier's floor (high 0.72, medium 0.70, low 0.65, mini 0.55). A whole tier goes only at the floor, when frames still
take over 36 ms, on the third such step, and the tier it left becomes the ceiling. Going back up takes 24 fast half
seconds in a row, 12 s: the scale first, then a tier, never above the ceiling. Nothing is judged while more than six
tiles are still loading, or for 2.5 s after a change. A phone starts at `low` when it reports an Apple GPU, or an Adreno
730 or newer, Immortalis or Xclipse with 6 GB; any other phone starts at `mini`.

**Which tier it settles on, and how soon** (the page's own loop for 75 s from a fresh load, frames unthrottled unless
said):

| case | old tiles | new tiles |
|---|---|---|
| laptop's window, Sydney, Hyde Park | high from the start, scale 1, 3.3 ms | high from the start, scale 1; frames from 3.3 ms to 25 over 70 s, and the scale to 0.8 at 72 s |
| laptop's window, Melbourne, Royal Park | high; the scale to 0.72 by 18 s and back to 0.82 at 39 s, while frames went from 42 ms to 9 | high from the start, scale 1, frames from 22 ms to 5.5 |
| phone's window, Sydney, Hyde Park | mini at the start, low at 14 s, medium at 28, high at 42, scale 1; 2.3 ms | the same steps; 2.9 ms |
| phone's window, Melbourne, Royal Park | the same steps; 2.3 ms | the same steps; 3.4 ms |
| laptop's window, frames held to 30 a second | high; the scale to its floor, 0.72, by 12 s, and there it stays | the same, to the half second |
| laptop's window, frames held to 4 a second | down a tier every 14 s, through every scale step: mini at 45 s | the same, to the half second |
| software rendering, phone's window | — | mini; the scale to its floor, 0.55, by 19–26 s; 4–5 fps |

On this Mac the tiles make no difference to the tier: the laptop's window settles at high at once, and the phone's
climbs from mini (this Mac does not report a phone's GPU) to high in 42 s, a tier each 14 s, with old tiles and new
alike. The two laptop traces whose frames drifted, by a factor of three to seven over a minute with nothing loading,
drifted with the machine's own background work, which this design cannot keep out. Each drift ran across two traces in a
row, rising through one browser and falling through the next, and the new tiles' trace happened to fall in the rising
half both times it was run. Old and new pages of one browser taking turns, ten seconds each for three minutes, settled
it: 5.7–6.8 ms and 6.3–7.4 ms, moving together as macOS's photo analysis came and went, with the pages' GPU memory and
heap unchanged. The new tiles do not slow a page over time.

Two things in the governor showed up that have nothing to do with trees, and are the orchestrating session's to weigh:

- **A browser that holds frames to 30 a second costs sharpness for nothing.** At 30 frames a second every half second
  reads slow (33 ms a frame against the 20 ms line), so the scale falls to its floor in 12 s, and the frames come no
  faster, since the cap, not the work, sets them. The tier survives only because the frames stay under the 36 ms line
  (35.7 ms in this trace, whose cap adds a little of its own); a few late frames would take the tier too. Safari is
  reported to hold pages to 30 frames a second in Low Power Mode; that was not checked here.
- **A short spell of throttled frames lowers the ceiling for the whole visit.** At 4 frames a second (what a browser
  gives a window it is not showing but has not marked hidden) the page fell from high to mini in 45 s, and every tier it
  fell through became the ceiling, which nothing but a reload or the Settings drawer raises. The page stops judging
  while `document.hidden`, so a hidden tab is safe; a pane or window whose frames are throttled without the page being
  told it is hidden is not, and comes back at mini, looking like a weak device's page.

**What a person on an ordinary phone should expect.** An estimate, from this Mac's GPU scaled to a phone's by the ratio
above; the only measurement that settles it is a phone's own (the last point).

- *An iPhone* (Safari reports "Apple GPU") starts at `low`: 585 × 1266 pixels drawn and scaled up to its screen, 2×
  antialiasing, no ambient occlusion, no reflections. There this Mac takes 1.0–1.8 ms a frame, much of it CPU, the
  page's and Chrome's, so 10–16 times that, 10–29 ms, is the most an iPhone's GPU could need; the part that grows with
  pixels, 0.2–0.35 ms here, comes to 2–6 ms there (up to 8 if memory is the limit). An iPhone most likely holds 60 fps
  at low; the estimate cannot rule out frames over 16.7 ms at the busiest views.
- *Its trees at low.* Their cost does not shrink with the screen, so this Mac's GPU time for them is read from the
  laptop's window and the pixel sweep, by the number drawn. At Royal Park, the densest view, that is 0.3–0.6 ms with the
  mesh as it was, 0.2–0.35 ms indexed and 0.1–0.3 ms for the old tiles' trees: roughly 3–10, 2–6 and 1–5 ms of an
  iPhone's frame. At Hyde Park and St Kilda Road, about half that.
- *If it holds 60 fps at low it tries medium after 12 s, then high*: 780 × 1688, 4× antialiasing, ambient occlusion and
  reflections. There this Mac takes 1.3–2.8 ms a frame at the views near by, most of it GPU: perhaps 5–25 ms on an
  iPhone, so this Mac cannot say whether it holds 60 fps there. If not, the governor lowers the render scale toward 0.7,
  which softens the picture, and keeps the tier unless frames pass 36 ms. At medium and high the new tiles' trees added
  0.1–0.6 ms to this Mac's frame with the mesh as it was, 1–10 ms of an iPhone's, enough to decide whether it stays at
  60 fps; indexed, 0.0–0.2 ms, 0–3 ms of an iPhone's.
- *An Android phone* starts at `mini` unless it reports an Adreno 730 or newer, an Immortalis or an Xclipse, with 6 GB:
  the same 585 × 1266 without antialiasing, a shorter reach of detailed tiles, and three fifths of a tile's trees.
  There, on this Mac, the trees' share was 0.0–0.3 ms in every view, old tiles and new. No ratio here is trusted for
  Android GPUs, which are of other designs; this says only that the trees are a small part of what the page asks of one.
- *In short:* with the mesh as it was, the new tiles would cost an iPhone a few milliseconds a frame more at the parks
  and the council streets at low, and at medium and high enough to decide whether it keeps 60 fps. With the mesh
  indexed, as on this branch, they cost about what the old tiles did. The live sites draw the unindexed mesh until this
  branch is merged and deployed.
- *To settle it:* open Royal Park (`#-1500,-2500,900,340,40`) on a phone, leave it untouched for two minutes, and read
  the small grey line in the Settings drawer that names the GPU: the tier and whether it is automatic, the size drawn
  against the screen's, and the frame rate. Two minutes give the governor time to make all its steps.

## Two more hooks: trees found from the air, and species a map suggests (5 December 2026)

The orchestrating session asked for two more hooks, both approved by Viveka on 5 December: Vicmap's trees for Melbourne,
found from the air, and pools of the species likely in Sydney's bush, from the State Vegetation Type Map. The contract is
"Two more hooks" at the end of the tree contract in `docs/NATURAL_WORLD_PLAN.md`. Both are built to it; where it had to be
read one way or another, the reading is under "Where the contract bends", items 9 to 15. A city that gives neither bakes
exactly as before.

### What the bake does with them

**A survey from the air.** A source in `TREE_SOURCES` may say `kind: "aerial"`. Its trees come through `TREES` with the
city's others, with no name, basis 2 and `hsrc` 0, and the bake treats them differently in three ways:

- **They pass through the bake's own mask**, the one its own trees are placed under (`bm` in `osm_trees`: the buildings,
  dilated by a cell, and the roads, rail, water and runways). A crown found from the air is centred wherever it overhangs,
  so one over a roof or a carriageway is dropped, where an inventory's street tree, whose trunk was surveyed, is kept beside
  the kerb. The mask is read per tile, in the worker that bakes it (`tree_hook.mask_at`).
- **An inventory's tree within 3 m replaces one** (`REPLACE`), wherever the two stand, across a tile's edge too, so a
  named tree is drawn once, with its name. Beyond 3 m, a tree whose trunk stands inside the crown's radius (to 8 m)
  replaces the crown when their heights agree, one crown to a tree, since a crown found from the air may be centred
  metres from its trunk (settled on 5 December; see "A council's tree under a crown from the air"). This is done once,
  over the whole city, when the hook is read.
- **The rest are kept**, however many a tile holds, as an inventory's are.

A tree of the bake's own is dropped within 4 m of one, as near any city tree. The 20 m reach in a park or the bush stays an
inventory's alone, as the contract asks.

**Where the survey reaches.** `TREE_COVER` gives a grid of 0 and 1. In a cell of 1 the bake places none of its own trees:
neither its scatter nor OpenStreetMap's mapped trees, which the bake also places as its own. Outside, it places them as
before.

**Pools of estimated species.** `TREE_POOLS` gives a grid of pool numbers and the pools. Once the bake has merged a tile's
trees and cut its own to the cap, each of its own that stands in a cell with a pool takes a taxon from it: a number in
[0, 1) from a hash of where the tree stands, in sixteenths of a metre in the bake's frame (`tree_hook.unit`, SplitMix64's
finaliser, its values pinned by a test), picks the taxon by the pool's weights. The tree takes basis 1, the pool's source
and `hsrc` 2, since its height is the bake's own; its place, height and setting stay as the bake made them. The city's own
trees, an inventory's or a survey's, keep their own taxa in a pool's cell too. A place gives the same taxon at every bake,
on any machine.

**What the page draws.** A tree from the air has no taxon, so the page draws it as it draws a tree an inventory lists
without a species: from the city's default mix by its setting (`q`'s bits 14–15), at its own height and crown. A tree a
pool names is drawn from its taxon's row, the species' or else the genus's, as any named tree is, at the bake's height.

**What the panel says.** Clicked, the three kinds of source read:

| tree | sentence | height and crown | footer |
|---|---|---|---|
| found from the air | Mapped from the air in 2018. Its species is not recorded, so it is drawn as one of the city's common trees. | "Height about 10 m, measured from the air", "Crown 7 m across" | Observed · the survey's name |
| named by a pool | Probably a Sydney peppermint, estimated from the State Vegetation Type Map (Sydney Coastal Sandstone Gully Forest); not surveyed. | neither: both are the bake's own | Estimated · State Vegetation Type Map |
| an inventory's, for comparison | From the City of Melbourne's tree inventory, as of 2025. | as before | Observed · City of Melbourne |

The year is the source's `asof`. A tree from the air that a reader did name would read "Mapped from the air in 2018." alone,
under its name. "Listed in an inventory" is never said of these.

### The signatures, with an example for G and for F

```python
TREE_SOURCES = [{'id', 'name', 'asof', 'licence', 'kind', 'community'}, ...]
    # kind: 'inventory' (left out, the default), 'aerial' or 'map'; community: a map source's plant community

def TREES(geo, bounds) -> dict        # as before; a survey's trees: name '', common '', basis 2, src its index, hsrc 0
def TREE_COVER(geo, bounds) -> dict   # {'south', 'west', 'north', 'east', 'grid'}: grid 0/1, numpy u1 or bool
def TREE_POOLS(geo, bounds) -> dict   # {'south', 'west', 'north', 'east', 'grid', 'pools'}: grid numpy u1 or u2
```

`bounds` is (south, west, north, east) in degrees, as for `TREES`. Each grid is a 2-D array, rows from north to south and
columns from west to east, over its own south, west, north and east, which need not be those asked for: snapping them
outward to whole cells of a grid fixed on the earth makes a box and the whole city agree cell for cell. Row r spans the
latitudes `north − (r + 1)·Δ` to `north − r·Δ`, where Δ is `(north − south) / rows`, and columns likewise from the west.
A place outside the grid has no cover and no pool. Both functions are called once, in the parent process, before the tile
pool starts, and the workers share what they return through fork; a numpy array keeps that small (a list of lists works,
at some thirty times the memory). `pools[0]` is `None` and pool n is `pools[n]`: `{'src': an index into TREE_SOURCES,
from 0, of a source of kind "map", 'taxa': [(accepted name, common name, weight), ...]}`, the weights above 0 and relative
within the pool. Names go through `names.csv` before they reach the pools, as before they reach `TREES`; the bake keys each
itself and numbers the pools' taxa after the city's.

The bake raises `ValueError` saying what is wrong when: a source's `kind` is none of the three; a grid's bounds are not
numbers, or south is not below north or west not west of east; a grid is not 2-D, holds a number that is not whole or is
below 0, or a cover holds anything but 0 and 1; `pools[0]` is not `None`; the grid names a pool the list lacks; a pool is
not `{src, taxa}`, its `src` falls outside `TREE_SOURCES` or names a source that is not a map; a taxon is not three items,
has no name, or weighs 0, less or not a number; a pool the grid names has no taxa; or the taxa pass 65,535.

The bake logs, after `trees from the city …`: `of them from the air N after N gave way to an inventory's within 3.0 m
and N to one under the crown`, `the survey from the air covers N of N cells` and `pools N over N of N cells`.

**For G** (Vicmap Tree Urban), beside the councils in `tools/bake/cities/melbourne_trees.py`. G's cache keeps each point
as `[lon, lat, height m, canopy radius m, year]`; Vicmap's crown is a radius, the contract's a width.

```python
TREE_SOURCES = [<the ten councils, as now>,
    {'id': 'vicmap-tree-urban', 'name': 'Vicmap Tree Urban', 'asof': '2019', 'licence': 'CC BY 4.0', 'kind': 'aerial'}]
VICMAP = len(TREE_SOURCES) - 1

def TREES(geo, bounds):
    out = <the councils' trees, as now, each with its hsrc>
    S, W, N, E = bounds
    for lon, lat, h, radius, year in <every cached point, once (a point on a cell's edge comes back from both cells)>:
        if not (S <= lat <= N and W <= lon <= E) or not <h within the height window>: continue
        out['lon'].append(lon); out['lat'].append(lat); out['h'].append(h); out['crown'].append(2 * radius)
        out['name'].append(''); out['common'].append(''); out['basis'].append(2); out['src'].append(VICMAP); out['hsrc'].append(0)
    return out

CELL = (0.005, 0.004)   # the cache's cells, degrees east and north

def TREE_COVER(geo, bounds):
    S, W, N, E = bounds
    s, w, n, e = math.floor(S / CELL[1]), math.floor(W / CELL[0]), math.ceil(N / CELL[1]), math.ceil(E / CELL[0])
    grid = np.zeros((n - s, e - w), 'u1')
    for x, y in <the cells where the survey looked>:
        if w <= x < e and s <= y < n: grid[n - 1 - y, x - w] = 1   # cell (x, y) spans x·0.005 to (x+1)·0.005 east, y·0.004 north
    return {'south': s * CELL[1], 'west': w * CELL[0], 'north': n * CELL[1], 'east': e * CELL[0], 'grid': grid}
```

Two choices are G's. *The year*: the panel reads `asof` as when the tree was mapped; the crowns were placed from imagery
of October and November 2019 and their heights measured by LiDAR flown in 2017–18, so "2019" or "2017–19" both read
truthfully. *Where the survey looked*: a cell fetched is not a cell surveyed. Vicmap covers Victoria's urban areas, so a
cell fetched over farmland or the ranges, which holds no point, must stay 0, or the bake will leave it treeless. A cell
holding a point is surely in; a cell with none inside the urban area (a sports ground, an industrial estate) is better in
than out, since otherwise the scatter fills it. Cells with a point, closed by a cell and with their holes filled
(`scipy.ndimage.binary_closing`, `binary_fill_holes`), or the layer's own extent if Vicmap publishes one, would serve. The
first full bake's log says how many cells the cover holds.

**For F** (the State Vegetation Type Map). F's `TREE_POOLS` on `claude/nature-sydney-bush-644c05` (`28549c2`) already
has the shape: one source of kind "map" a community after the City of Sydney's inventory, `pools[i]` naming source i, a u2
grid of 1/10,000 of a degree. Run through this branch's hook unchanged (below), it passes every check. In outline:

```python
TREE_SOURCES = [<the City of Sydney's inventory>] + [
    {'id': 'nsw-svtm-extant-pct', 'name': 'State Vegetation Type Map', 'asof': '2025', 'licence': 'CC BY 4.0',
     'kind': 'map', 'community': c['name']} for c in COMMUNITIES]

def TREE_POOLS(geo, bounds):
    grid = <the traced map, cut to bounds snapped outward to whole cells; each cell's community as its pool number, 0 none>
    pools = [None] + [{'src': i, 'taxa': [(accepted, common, weight), ...]} for i, c in enumerate(COMMUNITIES, 1)]
    return {'south': s, 'west': w, 'north': n, 'east': e, 'grid': grid.astype('u2'), 'pools': pools}
```

The fixtures, `tools/bake/trees_fixture_aerial.py` and `tools/bake/trees_fixture_pools.py`, are the same in full, with
invented trees and communities; `BAKE_TREES=trees_fixture_aerial` or `BAKE_TREES=trees_fixture_pools` bakes with either.

### What was verified

- **A city with neither hook bakes as before.** The Melbourne dev box, baked from HEAD's code and from this change, gave
  the same tree tiles, byte for byte unzipped, in all 89, both with no hook and with `trees_fixture`; `trees.json` was the
  same. The Melbourne box below, baked with the councils' trees alone, gave a `trees.json` identical to the live city's
  (the same 1,006 taxa and ten sources), and in each of the 94 of its 112 tiles whose tree counts match the live city's,
  every tree's place, height, taxon, source, basis, setting and crown matched to the sixteenth of a metre; only the ground
  differs, the box having its own terrain. The other 18 lie at the box's edge, where its land use and roads stop.
- **The hooks, both sides of the codec.** `tools/bake/test_trees.py` checks, beside what it checked before: that with
  neither hook `Hook.merge` gives what `merge` gave, with a mask or without; for the survey, the sources' kinds in
  `trees.json`, `q`'s bits, the 46 crowns replaced by the planes 1.5 m from them and the 10 kept 5 m off, no crown left
  within 3 m of an inventory's tree, a replacement across a tile's edge, the mask dropping crowns but never an inventory's
  tree, the 4 m drop applying to a crown and the 20 m reach not, 6,000 crowns in one tile all kept past the cap, the cover
  read against the grid in degrees, a 2 × 2 grid's orientation, and each refusal; for the pools, every pooled tree's taxon
  against the grid read in degrees, its setting kept, each pool's shares over more than 5,000 draws within 0.02 of its
  weights, the same taxa from a new hook and among other trees, `unit`'s values pinned, a city tree in a pool's cell keeping its own taxon,
  and each refusal. It writes a tile with both hooks through the bake's codec to `tests/fixtures/trees-hooks/`, and
  `tests/trees.test.ts` decodes it with the page's `decodeTile` and checks the kinds, each tree's row (a crown from the air
  from the mix, a pooled tree from its species' or genus's row) and every sentence above, the contract's own sentence
  included, word for word.
- **Baked and clicked.** The fixtures baked over the Melbourne dev box and looked at in headless Chrome: the panels read as
  the table above. Inside the fixture's cover stood 501 trees, none of the bake's own. Pooled trees fell 0.419, 0.332,
  0.168 and 0.081 to weights of 5, 4, 2 and 1 (0.417, 0.333, 0.167, 0.083), and 0.504, 0.332 and 0.164 to 3, 2 and 1; trees
  outside a pool kept the representative sentence.
- **On Vicmap's own points.** A box of central Melbourne (`BAKE_BOX=-37.865,144.915,-37.775,145.02`, 112 tiles from the
  CBD to Prahran and Royal Park, 352 cells of Vicmap fetched into this worktree's copy of G's cache, 353 requests in five
  minutes, one at a time, a generic client name) was baked with the councils' trees alone and again with Vicmap as a
  survey from the air, its cover every fetched cell. The 81 tiles wholly inside the cover hold none of the bake's own trees:
  122,258 of the councils' and 97,550 from the air.
- **On F's pools.** F's `TREE_POOLS` at `28549c2`, read from a scratch copy, passed through the hook as it is: 178 sources,
  177 pools, 205 taxa (157 with a row in the trait table), the whole map's grid of 5,000 × 11,300 cells read in 0.4 s.
  Baked with it, a box of the North Shore and its bush (`BAKE_BOX=-33.80,151.12,-33.76,151.18`, 42 tree tiles, 19 s) drew
  its gullies as peppermints, red gums, blackbutts and turpentines, the eucalypts in flower in December, and a click at
  Lindfield read "Sydney Peppermint / *Eucalyptus piperita* / Probably a Sydney Peppermint, estimated from the State
  Vegetation Type Map (Sydney Coastal Sandstone Gully Forest); not surveyed. / Estimated · State Vegetation Type Map",
  with no height or crown; one at Killara, a turpentine of Sydney Enriched Sandstone Moist Forest.
- `npm run typecheck`, `npx vitest run`, `CITY=melbourne npx vitest run` and `test_trees.py` pass.

### What they cost: Melbourne with Vicmap's trees

**The box.** The councils' 130,425 trees inside it; Vicmap's 244,847 points; 40,468 of those gave way to a council's tree
within 3 m (a council tree in three found one), and of the 164,998 left the mask took 53,237 (32%), leaving 111,761 in
the tiles. The bake took 55.4 s and 5.78 GB at its peak with the survey, 53.7 s and 5.77 GB without.

| the box's tiles | trees before | trees after | bytes before | bytes after |
|---|---|---|---|---|
| all 112 | 206,134 | 257,481 | 1,676,982 | 2,188,856 (+31%) |
| the 81 inside the cover | 174,260 | 219,808 | 1,408,097 | 1,857,356 (+32%) |

A tree costs 8.1 bytes before and 8.5 after. Where the scatter stood among houses, a tile went from 500–2,000 trees to
2,000–3,600. In the bush along the Yarra at Yarra Bend and Studley Park, where the scatter stood at the cap of 5,200, three
tiles fell to 1,400–2,000, the survey's alone. The tiles around Royal Park, which the City of Melbourne surveys and where
the bake had placed none of its own, kept all 5,900–9,400 of the council's trees each and gained 900–1,200 crowns from the
air (see "What may be doubled", below).

**What a view loads.** The tree tiles around each view (3 × 3 around Royal Park and around Prahran, 7 × 7 for the far
view), all inside the box:

| view | trees | tree tiles |
|---|---|---|
| Royal Park | 38,566 → 46,889 | 309 → 397 kB |
| Prahran, scatter before | 7,292 → 20,215 | 54 → 154 kB |
| Melbourne, far | 118,470 → 153,766 | 986 → 1,324 kB |

**What a frame costs.** The live city with the box's 112 tree tiles in place of its own, each tree set on the live city's
ground so the two differ only in their trees, drawn with this branch's page (the indexed mesh) and measured as under "What
the trees cost to draw": two pages side by side in headless Chrome on this Mac, taking turns, trees on and off, the fastest
tenth of the runs. Milliseconds a frame; the trees' share is the frame with trees less the frame without. Prahran
(`#3500,3500,900,340,40`) is a suburb where the scatter stood; Royal Park (`#-1500,-2500,900,340,40`) and the far view
(`#79,544,4200,325,24`) as before. Every tile these views draw lies inside the box.

A laptop's window, 1440 × 900 at 2×:

| view | tier | scatter | from the air | trees' share | trees drawn |
|---|---|---|---|---|---|
| Royal Park | high | 2.87 | 2.99 (+4%) | 0.63 → 0.74 | 27,389 → 33,443 |
| Royal Park | medium | 2.43 | 2.52 (+4%) | 0.58 → 0.66 | 22,745 → 27,732 |
| Royal Park | low | 1.58 | 1.66 (+5%) | 0.40 → 0.47 | 18,633 → 22,639 |
| Royal Park | mini | 1.15 | 1.18 (+3%) | 0.29 → 0.34 | 15,648 → 18,901 |
| Prahran | high | 2.51 | 2.72 (+8%) | 0.07 → 0.28 | 5,424 → 15,283 |
| Prahran | medium | 2.15 | 2.33 (+9%) | 0.05 → 0.24 | 4,486 → 12,651 |
| Prahran | low | 1.37 | 1.47 (+7%) | 0.05 → 0.15 | 3,611 → 10,354 |
| Prahran | mini | 0.98 | 1.07 (+9%) | 0.02 → 0.11 | 2,934 → 8,673 |
| far | high | 4.72 | 4.82 (+2%) | 0.38 → 0.48 | 45,910 → 55,176 |
| far | medium | 4.03 | 4.08 (+1%) | 0.14 → 0.17 | 20,485 → 24,402 |
| far | low | 2.29 | 2.31 (+1%) | 0.04 → 0.04 | 9,095 → 10,800 |
| far | mini | 1.52 | 1.51 (−1%) | 0.02 → 0.01 | 3,216 → 3,642 |

A phone's window, 390 × 844 at 3× (mini and low draw 585 × 1266, medium and high 780 × 1688):

| view | tier | scatter | from the air | trees' share | trees drawn |
|---|---|---|---|---|---|
| Royal Park | high | 1.94 | 2.17 (+12%) | 0.34 → 0.57 | 19,922 → 24,021 |
| Royal Park | medium | 1.79 | 1.88 (+4%) | 0.39 → 0.48 | 16,532 → 19,893 |
| Royal Park | low | 1.02 | 1.02 (0%) | 0.08 → 0.08 | 13,423 → 16,070 |
| Royal Park | mini | 0.89 | 0.92 (+3%) | 0.00 → 0.05 | 11,161 → 13,274 |
| Prahran | high | 1.14 | 1.33 (+18%) | 0.03 → 0.22 | 3,942 → 11,227 |
| Prahran | medium | 1.12 | 1.29 (+15%) | 0.02 → 0.19 | 3,253 → 9,277 |
| Prahran | low | 0.94 | 0.95 (+1%) | 0.00 → 0.01 | 2,582 → 7,531 |
| Prahran | mini | 0.89 | 0.90 (+1%) | 0.01 → 0.02 | 2,076 → 6,282 |
| far | high | 2.43 | 2.67 (+10%) | 0.17 → 0.33 | 27,779 → 32,221 |
| far | medium | 2.09 | 2.18 (+4%) | 0.01 → 0.11 | 12,740 → 14,484 |
| far | low | 1.26 | 1.26 (0%) | 0.02 → 0.03 | 6,682 → 7,542 |
| far | mini | 1.03 | 1.03 (0%) | 0.00 → 0.01 | 2,895 → 3,186 |

The phone's first runs were spoiled by macOS's photo analysis, which took the load average from 4 to 46 halfway through;
Royal Park, Prahran and the far view were run again, at twice the blocks, once it had passed, and those runs are the ones
above. Every run's results are in the orchestrating session's notes folder, `trees-perf-harness/hooks/`.

**In short.** On this Mac the survey from the air costs at most 9% of a laptop's frame and 18% of a phone's, the most where
the scatter stood thinnest, in suburbs like Prahran, where it puts three times as many trees in view. A tree costs what it
did, 0.01–0.02 ms a thousand on this Mac at high with the indexed mesh; the change is in their number. By the ratio under
"What a person on an ordinary phone should expect", Prahran's extra 0.2 ms at medium and high would come to 2–3 ms of an
iPhone's frame, and nothing at low, where an iPhone starts. A view loads about a third more tree bytes, three times as
many where the scatter was thin.

**The whole city, estimated.** Live Melbourne's tree tiles hold 5,124,377 trees (701,880 of the councils', 4,422,497 of
the bake's own) in 35.6 MB. Vicmap places 6,837,111 points inside the map (G's count). If a council tree in three takes
one's place, as in the box, about 218,000 give way; if the mask takes a third of the rest, as in the box, where roofs and
roads cover more ground than in the outer suburbs, about 4.5 million remain, and if a quarter, about 5.0 million. The
cover takes most of the bake's own. Vicmap's points were counted in 300 tree tiles drawn at random by how many of the
bake's own each holds (265 tiles, one count query each), and only 12% of those trees, give or take 2%, stand in tiles with
no point: about 530,000 would stay, and more if the cover leaves out the bush and farmland inside the tiles the survey
touches. Where the survey reaches, it finds fewer trees than the scatter placed: in the sampled tiles that hold a point,
the bake's own outnumber Vicmap's points by 1.6 to 1 at the median, most of all in the bush at the cap, where Vicmap
says it misses trees in dense, overlapping canopy. In all, about 5.7 to 6.5 million trees against 5.1 million today, and
at the 8.5 bytes a tree of the box's tiles, some 45 to 55 MB of tree tiles against 35.6 MB: a quarter to a half more. G's
first full bake's log gives the true figures.

**What may be doubled.** A crown from the air is centred on its crown and a council's tree on its trunk, and 3 m does not
always cover the difference. In the box, 6.4% of the crowns kept have a council's trunk under them (within their radius),
against 1.4% if they stood at random in their tiles: some 4,000 of the 80,690 crowns kept in tiles that also hold a
council's trees are likely those trees drawn twice. Of the 5,141 with a trunk under them, 2,546 stand in streets and
gardens, 2,146 in parks and 449 in the bush. A rule that a council tree under a crown replaces it would take those; it is
the contract's to change, not the bake's. The orchestrating session changed it on 5 December, and the rule is built; see
"A council's tree under a crown from the air", where the counts come from G's reader.

### What they cost: Sydney's pools

**The tiles.** Sydney's live tree tiles (`8f05875406`) hold 17,687,950 trees, 17,638,386 of the bake's own and 16,452,083 of
those in the bush, in 116.2 MB. Each tile was decoded, re-encoded by the bake's codec as it was (which gives back every
byte), and encoded again with F's pools at `28549c2` applied to the bake's own trees exactly as `Hook.pool` applies them.
15,301,414 trees take a taxon: 15,199,695 in the bush, 54,167 in parks and 47,552 in streets and gardens, where the map
shows native vegetation. The `k` section they need, and the sources and basis they change in `q`, add 27.9 MB, a quarter of
what the tiles held, 1.8 bytes a pooled tree. The map's communities change every few cells and a tile's trees are in no
order, so each tree's taxon is near random against its neighbour's, and that is what the bytes pay for.

| how the taxon is carried | added | per pooled tree |
|---|---|---|
| as built: `k` and `q` | 27.9 MB (+24%) | 1.82 B |
| `k` coded without its delta (a change to the codec, both sides) | 22.4 MB (+19%) | 1.46 B |
| `q` alone: the pool's source in the tile, the taxon drawn by the page with the same hash | 8.5 MB (+7%) | 0.56 B |

The first is what the contract asks and what is built. The last would put the draw in the page: `trees.json` would carry
the pools, the page would compute `unit` in 64 bits (or the hash would be changed now to one of 32, while no city uses
it), and a tile would say only which pool a tree took from. That would be a change to the contract. The orchestrating
session weighed it on 5 December and kept the taxa in the tile, as built. Sorting a tile's trees by taxon, which would
compress the section to almost nothing, is ruled out: the page draws a prefix of each tile's trees with distance
(`tiles.ts`, `instanceCount`), so a sorted tile would lose whole species at a distance.

**The bake.** The hook reads F's whole map in 0.4 s. The grid is 113 MB of u2, and the parent's peak memory rose by 300
MB in all, F's reading of its cache included; the workers share it through fork. (A first count of which pools the grid
names took a 450 MB copy of it; it now counts in bands of 256 rows.) With a grid of the same size and 250 invented
communities, a tile of 5,200 trees took 0.28 ms to merge with pools (0.4 ms at the 90th percentile) against 0.04 ms
without: about one second of work across Sydney's 5,014 tree tiles. The page draws the same trees from the same instance
data (two u16 a tree, `Species.instances`), so a frame costs what it did; only the rows they read change.

## A council's tree under a crown from the air (5 December 2026)

The orchestrating session settled both of the choices that had been left open. Pooled taxa stay in the tile, as the
contract has them and as they were built, so nothing changed for them. A council's tree more than 3 m from a crown from
the air now also replaces it when the crown could be the tree's own: when the tree's trunk stands inside the crown's own
radius, to 8 m at most, and the crown's height lies between half and one and a half times the tree's. So a plane's crown
found 4 m off its trunk goes, and a tall garden tree whose crown overhangs a council's sapling stays.

### The rule as built

`tree_hook.replace` takes the crowns and the inventories' trees and returns the crowns that each rule removes. The 3 m
rule runs first, as before: every crown within 3 m of an inventory's tree goes. The second rule then takes the crowns
that are left whose radius is more than 3 m, since a smaller crown cannot cover a trunk more than 3 m off. For each one
it finds the inventories' trees inside the crown's radius, capped at 8 m (`UNDER`), and keeps the pairs whose heights
agree (`HEIGHTS`, 0.5 to 1.5). It then matches crowns to trees one to one, the nearest pair first. A crown goes to the
nearest tree that fits; a tree takes one crown at most; a tree that took a crown within 3 m takes no other. Where two
pairs are the same distance apart, the lower index wins, crown before tree, so every bake removes the same crowns. The
tree keeps its own height and crown, and takes nothing from the crown. Like the 3 m rule, the second rule runs once over
the whole city, when the hook is read, so it works across a tile's edge. The log line now reads `of them from the air N
after N gave way to an inventory's within 3.0 m and N to one under the crown`.

### How many go

This count uses G's reader as merged: source `vicmap-tree-urban`, named "Vicmap Vegetation – Tree Urban", as of
"2017–19", heights 1 to 81 m. It covers the central box used above (`-37.865,144.915,-37.775,145.02`) and is taken
before the mask:

| crowns from the air in the box | |
|---|---|
| read | 200,991 |
| gone to a council's tree within 3 m | 39,800 |
| gone to one under the crown | 5,582 |
| kept | 155,609 |

The councils list 130,425 trees in the box. The 3 m count differs from the 40,468 under "What they cost", which came
from this worktree's own reading of Vicmap's cache, before G's reader and its height window were merged.

The second rule's crowns went mostly to the big street trees. By genus: planes 1,893, elms 854, eucalypts 528, corymbias
401, brush boxes 270, oaks 198 and ashes 152. A crown stood 3.1 m from its tree at the tenth percentile, 3.7 m at the
median and 5.2 m at the ninetieth. Its height was 0.86, 1.10 and 1.38 times the tree's at the same points.

After the 3 m rule, 8,190 of the 161,191 crowns kept had a council's trunk inside their radius. After both rules, 2,608
of 155,609 do. Of those 2,608, 2,371 stand more than one and a half times their tree's height: these are the garden
canopy over a young street tree, which the rule is meant to keep. Another 31 stand at less than half. The last 206 agree
in height, but their tree either took a nearer crown or stands more than 8 m from the crown's centre.

**The whole map.** All of Melbourne holds 701,880 council trees and 6,699,457 crowns from the air. Of the crowns,
272,385 go within 3 m and 20,446 under the crown, leaving 6,406,626 before the mask. The hook was read in 11.5 s.
`replace` took 3.7 s of that, against 2.5 s with the 3 m rule alone. The run's peak memory was 4.2 GB.

**G's 116,354.** G counted 116,354 council trees whose nearest crown lies 3 to 5 m away. For 46,306 of them, that crown
had already gone to another tree by the 3 m rule. Of the other 70,048, the second rule removes the crown in 20,854
cases: 17,778 times to that tree, and 3,076 times to another council tree that fits better. In the remaining 49,194 the
crown stays. In 37,820 of those, the trunk stands outside the crown's radius (the median radius is 3.77 m); in 11,374,
the heights are too far apart.

### Two kinds of street

The orchestrating session asked for a look at a street of large planes or elms and at a street of young trees under
garden canopy, to check that neither is thinned wrongly. The streets below are in the City of Yarra, inside the box. For
each one, the table counts the crowns from the air within 10 m of the street's council trees of that kind, after the 3 m
rule and after both rules, and what became of each crown that lies over one of those trunks.

| street | the council's trees | crowns near them | crowns over a trunk |
|---|---|---|---|
| Rae Street, Fitzroy North | 62 planes and elms of 15 m or more (median 16 m) | 47 → 32 | all 15 go, each to the tree under it |
| Gipps Street | 31 planes and elms (median 15 m) | 25 → 8 | every one goes but a crown of 14.2 m over an elm of 16 m |
| Bendigo Street | 29 planes and elms (median 16 m) | 18 → 8 | every one goes; one covered two planes and went to the nearer |
| Pigdon Street, Princes Hill | 136 trees of 5 m or less (median 3 m) | 53 → 37 | the crowns over 6 saplings go, each to a council plane of 14–15 m standing 3.7–6 m from the crown |
| Gibdon Street, Burnley | 93 trees of 5 m or less (median 3 m) | 19 → 12 | 3 crowns go, to corymbias of 13 and 14 m and a eucalypt of 10 m; one of them covered five saplings |
| Park Street | 156 trees of 5 m or less (median 4 m) | 75 → 70 | none go; 2 stay, of 17.4 and 14.5 m |
| Brunswick Street | 185 trees of 5 m or less (median 4 m) | 53 → 52 | none go; 2 stay, of 17.9 and 10.9 m |

Along the plane streets, the crowns that go stand 3.1 to 7 m from their trunks and are 0.8 to 1.2 times the trees'
heights: each is the tree's own crown, found off its trunk, as the contract describes. Along the young streets, no crown
goes to a sapling. The few that go belong to the council's tall trees nearby, whose trunks stand inside the crown, and
the garden crowns stay. Across the whole box, the councils list 62,982 trees of 5 m or less. Crowns from the air lie
over their trunks 2,397 times. In 1,670 of those, the crown stays. In 556, it goes to another council tree that fits; in
171, it goes to the young tree itself, whose height is then at least two thirds of the crown's.

**The look.** A small box of Fitzroy North and Princes Hill (`BAKE_BOX=-37.795,144.957,-37.775,144.986`) was baked with
G's reader twice, once with the second rule and once without (`UNDER` set to 0). There were 15,889 crowns from the air,
3,449 went within 3 m both times, 631 went under the crown, and the cover held all 2,958 cells. That left 21,450 of the
city's trees in the tiles with the rule against 22,081 without. Each bake was viewed in headless Chrome from 140 m, at
the same spots:

- **Rae Street**, a plane of 16 m whose crown from the air, 13.2 m high and 10 m across, stood 3.6 m off and goes to it.
  The views differ only by a sliver of shadow at the plane's edge. The crown from the air lay almost wholly inside the
  plane's own, so it had been drawn twice where the eye could not see it. The street looks the same, with one tree
  fewer.
- **Pigdon Street**, a lemon-scented gum of 3 m under a crown 11.7 m high and 13.5 m across. The crown goes to a plane
  of 15 m that stands 5.3 m from the crown's centre. The sapling stays, and the plane's own crown covers the place where
  the other one was drawn. The views differ only at a few edges.
- **Bowen Crescent**, a Callery pear of 5 m under a garden crown 8.4 m high and 9.1 m across, 1.69 times its height.
  Both stay, and the views differ only in the shimmer of edges from one render to the next.

The pairs, the scripts and the counts are in the orchestrating session's notes folder,
`trees-perf-harness/hooks/under/`.

### The fixture and the tests

`trees_fixture_aerial.py` adds an avenue of 20 English elms of 18 m, each with a crown found 4.5 m north of its trunk,
17 m high and 14 m across. Each elm replaces its crown. It also adds a street of 15 young brush boxes of 3 m, each with
a garden crown 5 m south, 12 m high and 14 m across. Those crowns stay. `test_trees.py` checks the counts (46 within 3
m, 20 under the crown), that no elm's crown is left, and that all 15 garden crowns are. It then checks `replace` case by
case:
- a tree that took a crown within 3 m takes no other;
- one crown goes to one tree, the nearest;
- one tree takes one crown;
- two trees each take their nearest crown that fits, and `who` says which tree took which;
- the height bounds hold at half and one and a half;
- the trunk must stand inside the crown's radius;
- the radius is capped at 8 m;
- a sapling under a tall crown keeps it;
- a crown with no width takes no part.

The hooks' tile in `tests/fixtures/trees-hooks/` was written again with the new trees.

## The blossom from afar (5 December 2026)

The Sydney session baked the whole city with F's pools (`c9d40c528a`). It found Lane Cove's bush pale on 5 December, a
third of its crowns being angophoras in flower, and olive again by 20 January. The orchestrating session read this as a
hump in the middle distance: flecks blurring into a pale crown before the far tint took over. It asked that the blossom
of a tree that is not a `mass` never read stronger at any distance than its far tint, and that a jacaranda and a flame
tree stay as they are.

### What was wrong

There was no hump. The crowns were measured on the Sydney bake at Lane Cove (`#-5552,-8685,d,20,50`, 2 pm). They were
viewed from 200, 400, 700, 1,200 and 2,000 m on 5 December and 20 January. Each frame was drawn as it is, with the
blossom off, with flecks at every distance and with the far tint at every distance, and once more as a mask of the
flowering crowns. The crowns' colour rose from 200 m to 400 m and then held flat to 2 km. From 400 m out, every crown in
flower was drawn wholly in the far tint, since a pixel there spans more than the 0.2 m at which the tint had taken over.
The pale hillside at 700 m was the far tint itself.

That tint was the fault. It mixed a tenth of the flower's light into the crown's. But a tenth of the light of a cream
flower over a dark green crown is far more than a tenth of the way as the eye sees it. The crowns were measured against
the same crowns drawn wholly in the flower's colour. The tint moved them 21% of the way there. The flecks themselves,
which cover about a tenth of a crown at full bloom, moved them 8 to 9%. Those flecks are the tenth the page promised.

### The change

`trees.ts` now draws a tree in flower that is not a `mass` in three steps:

- **From afar,** its crown moves `BLOSSOM.some.far` (0.1) of the way toward the flower's colour in display values, not
  in light: the two colours are mixed after raising each to 1/2.2 and the result taken back. For a cream flower over the
  table's greens, that adds 3 to 7% of the flower's light, not 10%. The shader calls that share `k`.
- **Up close,** its dots are as they were: a dot in 0.48 of the cells of a grid 16 by 26 by 16 across the crown, which
  covers about a tenth of it.
- **As the dots shrink** from three pixels to one, fewer are drawn, until their light is `k` too. Between 0.6 and 1.2 of
  the grid's cells to a pixel, the tint then takes over from them. Both ramps are counted in cells to a pixel (`cpp`,
  taken where every fragment of a quad takes the same path), not in metres, so a large crown keeps its dots further off
  than a small one. `k` is held to the dots' own light, so the dots up close never give less than the tint from afar.

`BLOSSOM.dot` (0.2) is the share of the flower's light the dots give for each unit of that 0.48. Each dot is a ball of
radius √0.14 in its cell, so on the crown's faces it covers 0.217 of the cell, mixed 0.92 to the flower's colour. The
shader's arithmetic, sampled over the near crown's faces, gives 0.104 of a crown covered at full bloom. A `mass`, a
jacaranda or a flame tree, takes the same path as before, word for word.

### Before and after

The flowering crowns' mean colour, in sRGB, over the pixels the mask marks, eroded by 2 px. After each colour, the share
of the way their light moved toward the flower's (luminance, in linear light, which is how the eye averages dots too
small to see), from the same crowns with no blossom.

| Lane Cove | no blossom | 5 Dec, before | 5 Dec, after | 20 Jan, after |
|---|---|---|---|---|
| 200 m | (111, 132, 63) | (125, 141, 83), 0.067 | (120, 138, 74), 0.053 | (112, 132, 64), 0.005 |
| 700 m | (116, 136, 66) | (136, 147, 97), 0.083 | (124, 141, 79), 0.043 | (116, 135, 66), 0.000 |
| 2 km | (120, 139, 70) | (140, 151, 100), 0.086 | (132, 146, 88), 0.048 | (120, 139, 70), 0.000 |

At 400 m the share went from 0.082 to 0.049, and at 1,200 m from 0.085 to 0.048. The angophoras' months end with
December, so on 20 January their crowns are the olive of crowns with no blossom, before and after alike.

At Royal Park (`#-1500,-2500,d,20,50`), on G's full bake of Melbourne (`8b737dd5cc`), the river red gums flower in
December, January and February, so they are in flower on both days:

| Royal Park | no blossom | 5 Dec, before | 5 Dec, after | 20 Jan, before | 20 Jan, after |
|---|---|---|---|---|---|
| 200 m | (94, 114, 70) | (99, 117, 75), 0.020 | (97, 116, 73), 0.012 | (101, 119, 78), 0.012 | (100, 118, 76), 0.008 |
| 700 m | (93, 122, 57) | (108, 129, 76), 0.043 | (100, 125, 65), 0.023 | (114, 132, 83), 0.056 | (104, 128, 69), 0.030 |
| 2 km | (105, 130, 69) | (118, 136, 87), 0.046 | (116, 137, 81), 0.036 | (123, 140, 91), 0.051 | (117, 138, 83), 0.030 |

The share is the crowns' own, before or after, against those crowns with no blossom; on 20 January it is measured
against January's crowns with no blossom.

**What reads at each distance.** At 700 m, Lane Cove's flowering crowns were whole pale crowns and are now olive crowns
with fine cream flecks. At 2 km the bush is close to its January colour. Up close the dots are as they were. The crowns
read no paler in the middle distance than from afar (at 400 m, 0.049 against 0.048, the same within the measure, and the
crowns in view differ from one distance to the next). Mostly they read a little fainter there: 0.043 at 700 m against
0.048 at 2 km at Lane Cove, and at Royal Park in December 0.023 to 0.024 at 700 m and 1,200 m against 0.036 at 2 km. The
thinned dots' light is matched to the tint's before the light and the grade, and after the grade a bright dot gives a
little less than its share. The dots up close at 200 m (0.053) give slightly more light than the tint (0.048), as the
dots of a tenth of the crown should.

**The jacarandas and the flame trees.** Two views of the Sydney bake hold both trees: jacarandas around `-2107,3738` and
flame trees around `-107,4027`. Each was shot from 200 m and 700 m on 5 December, before and after. The crowns of `mass`
rows, a jacaranda's and a flame tree's, have the same mean colour before and after, to a tenth of a level in 255. For
example, the jacarandas at 200 m are (110.6, 98.7, 149.9) before and (110.6, 98.8, 150.0) after; the few pixels that
differ lie at the edges, which sway between frames.

**What was not measured.** The frame's cost. The shader now takes two derivatives for every tree fragment and six powers
for each fragment of a crown in flower that is not a `mass`. This is likely too little to see, but it was not timed. A
phone at 3× was not looked at either. There a pixel spans less, so the dots last further off before they thin.

**Tests.** `tests/trees.test.ts` checks that the `mass` path is the old one, word for word. It checks that `BLOSSOM.dot`
is the share a ball of radius √0.14 fills, mixed 0.92. It checks that the dots up close give about a tenth of the
flower's light. For every flowering row of the table that is not a `mass`, it works out `k` as the shader does. It
requires `k` to lie between 3 and 7% for a cream flower, and never above the dots' own light. The harness, the shot
lists, the masks' arithmetic and the before-and-after sheets are in the orchestrating session's notes folder,
`trees-perf-harness/blossom/`.

## Trees drawn as their forms, and their colour as lit (6 December 2026)

(The same day the forms' shapes gave way to trees grown from a seed, under "Trees grown from a seed, the nearest drawn
whole"; the colour as lit stands, and S's colours measured from photographs have since come in, under "S's colours, and
where a crown's lit colour lands".)

Viveka looked at the trees on leaf-colour sheets at four values of `FOLIAGE_PULL`. "None have the genuine blue-green of
eucalypts," she wrote, "and the geometry is wrong - native Australian trees don't look like popsicles." Every tree was one
ball on one stick, and `open`, the form of 21 of the table's 23 eucalypt rows, was that ball made lumpy. The orchestrating
session asked for real silhouettes in the page's faceted manner, a crown lit so that its mid-tone lands on its row's
colour, the cost held to about what a tree cost before, and sheets before and after for her to judge. S is measuring the
foliage from photographs; the table's colours are S's, and the drawing is this.

### The shapes

Photographs on Wikimedia Commons were looked at before drawing, in the browser only: a river red gum, a spotted gum, a
Sydney red gum, an ironbark, a river she-oak, a broad-leaved paperbark and a Moreton Bay fig, and both cities as the page
drew them.

A tree is now a trunk, three limbs and four clumps of foliage (`treeGeometry()` in `trees.ts`). The trunk and the limbs
are strips that turn to face the eye; each limb runs from the fork to the centre of its clump. Three clumps stand at the
ends of the limbs, a third of a turn apart and jittered, and the fourth stands near the top by the trunk. Up close a
clump is an icosahedron, its corners jittered; from afar it is a disc facing the eye, rounded and lit as a ball in the
fragment shader. Each vertex carries its part in a `part` attribute: 0 the trunk, 1 to 3 the limbs, 4 to 7 the clumps up
close, 8 to 11 from afar.

Where the clumps stand, how big and how flat they are, how far the trunk runs bare and how thick it is, all come from the
tree's form (`FORMS` in `species.ts`), written to the shader as four constant arrays indexed by the form's place in
`FORM_KEYS` (texel 2's alpha). A form is ten numbers, documented at `Form`:

- `open`, a gum: a trunk bare for 0.44 of the tree's height, forking into limbs that reach 0.44 to 0.6 of the crown's
  radius, each carrying a clump of 0.37 to 0.45 of it, at heights spread through the crown, with the sky let through
  the clumps up close. The crown is open, uneven, often wider at the top than below.
- `spreading`, a fig or an angophora: a short thick trunk, low limbs reaching wide, broad clumps that close into a dome.
- `weeping`, a she-oak, a peppermint or a pepper tree: small clumps at the ends of long limbs, each a low cap over sides
  that fall to a ragged hem, with sky between them.
- `round` and `oval`, a plane, an elm, a brush box: a full crown whose clumps overlap, on a trunk bare for 0.3 of the
  height; `vase`, limbs rising in a V; `conical`, `columnar` and `tiered`, clumps piled up the trunk in order, a point on
  the top clump of the first two and flat tiers on the last; `palm`, a tall bare trunk with a head of fronds, each clump's
  upper corners drawn out to their tips and each tip down or up as it falls; `shrub`, clumps sitting on the ground with no
  trunk.

Two rules hold for every broadleaf form, those that do not pile their clumps (`trees.ts`, at the top of `main`). A young
tree carries its crown lower and fuller: below 15 m the trunk's bare share shrinks, to 0.55 of the form's at 5 m, and
below 16 m its clumps grow, to a fifth larger and rounder at 6 m, so that a young street gum is not a disc on a stick. And a crown is no
deeper than 1.9 times its radius over the form's `width`, so a tall narrow gum carries its clumps at the top of a long
bare trunk instead of strung down it, and a spreading crown is broader than it is deep.

The bark colours and a eucalypt's pale smooth bark were already in the table and are drawn on the trunk and limbs as
before. Row 0, a tree with no row, draws as `BALL` (a round crown on a stick, the old look), or `conical` for the one in
seven that was a cone before. `pickTree()` still finds a tree by a ball at 0.6 of its height; a click lands where it did.

**A row with no form.** 96 of the table's rows give none, and by trees they are many: in Sydney 1.33 million trees fall to
formless rows, beside the brush boxes, paperbarks and water gums of the mix; in Melbourne 305,000, beside the planes. Such
a row takes its genus row's form if that has one (`formOf()`); else a deciduous row is `round` and an evergreen one
`oval`. The fallback is not a gum's form: most of the formless rows are street and garden trees, planes, brush boxes,
water gums, lilly pillies, pears, and an `oval` broadleaf is right for most of them and harmless for the rest, where an
`open` crown on a plane would be wrong. The rows that would gain most from a form of their own are S's to give: the
she-oaks (`weeping`), banksias and acacias, *Tristaniopsis*, *Syzygium* and *Lophostemon* (`oval`), *Platanus* (`round`),
*Pyrus* (`oval`), *Ficus* (`spreading`), *Cupressus* (`columnar` or `conical`), *Pinus* (`conical`), *Agonis* and
*Callistemon* (`weeping`). No column is needed for any of this: a form already carries its trunk's bare share and its
openness.

### The colour as lit

A eucalypt's leaves are dull and waxy and hang edge-on, so its crown takes its light more from the sky than from the sun.
The three genera with that sheen (`hasSheen()`: *Eucalyptus*, *Corymbia*, *Angophora*) are lit so (`litTree()` in
`trees.ts`): the sun's light on them is softened toward an even 0.25 to 0.75, the sky's light is given back at
`SHEEN_SKY` (0.12) of its colour, more at the crown's rim than facing the eye, and the glow of the sun through the leaves
is cut by three quarters.

A row's foliage is then drawn so that a crown's lit mid-tone at noon lands on it, hue included (`foliage()` in
`species.ts`). The page's grade by day, AgX with its toe and saturation and the warm tint, is copied in `grade()` and
inverted by Newton's method in `ungrade()`, which gives the light a pixel must carry to show the row's colour. A crown's
lit pixels were measured at noon on 5 December in Royal Park, 48 crowns of four forms in three greys, as the median of
the sunlit, unshadowed crown pixels from 300 m at a tilt of 30°. Their light is the albedo times a factor plus an offset,
one pair for a plain crown and one for a eucalypt's (`LIT`). The albedo drawn is the light wanted less the offset, over
the factor, held between 0.002 and 0.9. Autumn colours go through the same. A eucalypt's sheen falls as its foliage
darkens, so that a dark row is not lifted by the sky into a grey it does not have (`sheenOf()`).

How far off it was, measured the same way on the old drawing (`fd3334d`, `FOLIAGE_PULL` 0.7) and the new, 48 trees of one
row in Royal Park at noon:

| row | table | old lit mid-tone | new lit mid-tone |
|---|---|---|---|
| river red gum | `#4b6b2f`, (75, 107, 47), hue 92°, lightness 30% | (117, 150, 67), hue 84°, 43% | (78, 110, 49), hue 91°, 31% |
| English elm | `#2f4a24`, (47, 74, 36), hue 103°, 22% | (96, 141, 63), hue 95°, 40% | (46, 73, 35), hue 103°, 21% |
| brush box (no foliage in the table, so `#5d7040`) | (93, 112, 64), hue 84°, 35% | (127, 145, 73), hue 75°, 43% | (103, 122, 73), hue 83°, 38% |

The old drawing showed every row 12 to 18 points lighter and 8 or 9 degrees yellower than the table said. The new lands
the gum and the elm within a point and a degree. The brush box is 3 points light: the clumps of the forms as finally
drawn are lit a little differently from those `LIT` was measured on, and a fresh measurement would take that up.

**`FOLIAGE_PULL` is gone.** It pulled the table's colours toward the old trees' palette, which was a guess at how a crown
should look from colours never meant as daylight colours. Once a row's colour is what its crown looks like in daylight,
as S's measured colours will be, the inversion shows it as it is, and a pull could only move it away. Until those colours
come, the rows whose foliage the floras gave as plain "green" (14 of the 23 eucalypt rows, hue 92 to 103°) show as that
yellow-green: darker and duller than before, but no bluer. The blue-green Viveka asked for is in the table's hands now,
not the drawing's.

### What it costs

Every form draws the same mesh, so every form costs the same: 61 vertices and 85 triangles up close, 15 vertices and 5
triangles from afar, indexed. The old ball cost 54 and 90 up close and 12 and 20 from afar. A form that does not draw its
limbs (the conifers, the palm) draws them as nothing at the fork; a shrub draws its trunk as nothing; their vertices are
still run.

Measured as before (`perf/pair.mjs`, frames closed by a readback, the old build and the new on the same tiles, one
after the other in each run), a laptop's window at the device's pixel ratio of 2 and a phone's (390 × 844 at 3), the
milliseconds a frame at the "high" tier, and the trees' share (trees on less trees off):

| view | device | frame, old → new (ms) | trees' share, old → new (ms) | triangles a frame |
|---|---|---|---|---|
| Royal Park, 220 m | laptop | 2.85 → 2.90 | 0.78 → 0.83 | 4.31 → 4.12 M |
| Royal Park, 900 m | laptop | 3.10 → 3.08 | 0.82 → 0.77 | 3.76 → 3.59 M |
| Prahran, 900 m | laptop | 3.16 → 2.78 | 0.33 → 0.35 | 1.94 → 1.88 M |
| Hyde Park, 650 m | laptop | 4.00 → 3.93 | 0.63 → 0.53 | 2.70 → 2.61 M |
| Lane Cove, 300 m | laptop | 4.89 → 4.87 | 1.07 → 1.02 | 2.40 → 2.29 M |
| Royal Park, 220 m | phone | 3.08 → 3.08 | 1.06 → 1.16 | 3.96 → 3.78 M |
| Royal Park, 900 m | phone | 1.81 → 1.86 | 0.59 → 0.57 | 2.82 → 2.69 M |
| Hyde Park, 650 m | phone | 3.08 → 2.65 | 0.82 → 0.52 | 2.17 → 2.10 M |
| Lane Cove, 300 m | phone | 2.82 → 2.81 | 0.65 → 0.86 | 2.20 → 2.09 M |

The other tiers tell the same: the two drawings cost the same within the runs' noise, which is about a tenth either
way, and the new draws 3 to 9% fewer triangles. Two rows are not to be read: Prahran at the "mini" tier on the laptop
(8.5 → 17.6 ms), where one run of the pair stalled, and the phone's Melbourne runs at "mini" and "low", made while the
machine was loaded (the load average reached 152 during them). The full tables are in the notes folder's
`trees-look-shapes/cost.md`.

From afar the trunk is one triangle as wide at its foot as up close and twice as tall, its tip in the crown where the
limbs would be, and each clump a disc of the clump's own size at its own place, lit as the clump is. Drawn both ways at
700 m in Royal Park, a tree changes from facets to a smooth outline and loses its limbs, but its clumps do not move and
its size does not change.

### The sheets

Sheets before and after, at 2 pm on 5 December and on 15 July, are in the shared notes folder under
`trees-look-shapes/` (`README.md` there says what each shows): Royal Park's gums at 220 m and 700 m, St Kilda Road's
planes beside Queen Victoria Gardens and from above, Prahran's scattered trees, Hyde Park's figs, Lane Cove's bush, one
tree of each form close up, and the near and far meshes side by side at 700 m. Viveka judges them; nothing is deployed.

### What was not done

- The blossom's dots (`BLOSSOM.dot`, "The blossom from afar") were calibrated on the old crown's faces; on the clumps
  they cover a crown a little differently. They were looked at, not measured again.
- `LIT` was measured on the forms as they stood before the last changes of shape; the brush box above shows the
  difference it makes (3 points). A remeasurement needs only `zoo-cal` and `calfit.py` (the scratch scripts) again.
- The palm reads as a palm's head of fronds, not yet as a Canary Island palm's dense ball of them. The tiered form is
  four tiers, which reads as a Norfolk Island pine from afar but sparse up close.

## Trees grown from a seed, the nearest drawn whole (6 December 2026)

Viveka, on seeing the forms: "Let's make procedural trees; they'll end up too detailed for efficient rendering at large
scale but we can use them with a level-of-detail hierarchy." Her reference was EUCLID, the eucalypts' key
(apps.lucidcentral.org/euclid), whose introduction sorts a eucalypt's habit: a tree is single-stemmed, its crown on a
trunk; a mallee is many-stemmed from the ground; a mallet's branches rise steeply; a marlock's spread and are leafy
almost to the ground. Photographs of river red gums on Wikimedia Commons were looked at in the browser while drawing.

### The trees grown

`arbor.ts` grows four drawings, variants, of each form from a seed. A variant is a trunk in three pieces, a little out of
true, that forks into limbs; each limb divides into branches and those into twigs, every piece wandering from straight
at its joints and bending up or down as it grows; at each twig's end hangs a mass of one to four clumps of foliage, each
an icosahedron with its corners jittered and its rim pulled down. The habits (`HABITS`) set the numbers:

- `open`, a gum: a trunk to 0.4 of the height, three to five limbs leaving it at 42 to 68° from upright and curving up,
  two levels of branches, and masses of two or three drooping clumps at the twigs and partway along them, with sky and
  limbs between the masses.
- `spreading`, a fig: a short thick trunk, four to six limbs low and wide, broad clumps along them that close into a dome.
- `weeping`, a she-oak or a pepper tree: limbs that arch out, twigs that bend down, and each clump a bell, a low cap over
  a skirt that hangs open below it.
- `round`, `oval`, `vase`: many limbs and clumps, fuller and rounder; `vase` from a low fork, rising.
- `conical`, `columnar`, `tiered`: a leader to the top with whorls of short branches, shorter toward the top for a cone,
  flat for a Norfolk Island pine.
- `palm`: a trunk and a head of fronds arching down. `shrub`: five stems from the ground, leafy along their length.

A variant is fitted to the tree: its top is the tree's height, and nine of its clumps in ten fall within the tree's crown
radius across (`grow()`, at the end). Which variant a tree is, and its bearing, come from a sum over its place in its tile
(`treeHash()`), done in integers so that the page and the shader agree to the bit; a test checks the two sums against
each other.

### Three levels

- **Whole**, the nearest: up to 600 trees within 260 m, scaled as the tiles' other distances are, by the tier and the
  camera's field of view (20° up and down), which comes to 600 trees within 737 m at "high", 432 within 531 m at
  "medium", 300 within 369 m at "low" and 216 within 265 m at "mini". In a park the cap is reached long before the
  distance. `NearTrees` in `trees.ts` finds them among the trees the tiles draw, the nearest first, and draws them one
  instanced mesh per form and variant (`arborMaterial`). It chooses again when the eye has moved a fiftieth of the radius
  or the tiles have changed; choosing takes about 1.1 ms of the page's time with 120,000 trees in reach.
- **Clumps**, the middle distance, as since the forms: a trunk, three limbs and four clumps (`treeMaterial`). But the four
  clumps are now the variant's foliage gathered into four (`summary()`, a k-means over its clumps), read from a small
  texture (`arborTexture`, nine texels a variant), so that a tree's masses stand where the whole tree's did. Each reaches
  to the edge of its group's furthest clump. A gum's or a weeping tree's (`sparse` in `HABITS`), whose masses leave sky
  between them, reaches to the edge of four in five, since drawn to the furthest its clumps were fuller than the tree they
  stand for; drawn so, a plane's or an elm's were thin umbrellas against its full crown.
- **Discs**, from afar (beyond `TREE1`), unchanged: each clump a disc facing the eye.

The same rules fit both near levels to the tree: its fork moved to its height (`fitY`), a young tree's crown lower and
fuller, a crown no deeper than its width allows. A variant is stretched to the tree's height and to its crown's width
apart, but a clump, whole or gathered, is not: it moves with its centre, and its height is midway (the geometric mean)
between what the crown's width and what its height would make it (`cy`, which takes the variant's own height over its
width, the summary's fourth number), and no taller than a third again of what the stretch would make it. Stretched with
the crown, a narrow street tree's clumps were drawn as needles and a clump below the fork drawn out; sized by the width
alone, a tall narrow crown's were flat discs strung up it.

**The hand-over.** Over the last 30 m of the radius the whole tree gives way to its clumps a piece at a time: each of its
four groups of clumps, with the branches that lead to them, and its trunk, passes at its own distance in the band
(`whole()` in the shaders). The choice is made per vertex, in both levels alike, so a piece is drawn by one level or the
other and never both. A first try faded pixel by pixel, which in a still view drew the trees in the band as a halftone;
that is gone. A tree in the band shows some of its masses whole and some as clumps, and since a clump stands where its
masses stood, it reads as one crown. Each small clump of a whole tree is also lit partly as the clump of its group, so the
group reads as one mass, as it does further off. The shadow map follows the same choice.

What the middle level now takes from `FORMS` in `species.ts`: the limbs' showing (`limbs`), the conifers' piling
(`stack`), the palm's and the weeping forms' shapes (`droop`, `star`, `point`) and the gum's open clumps from afar
(`holes`). Its `fork`, `base`, `trunk`, `reach`, `rise`, `size` and `flat` no longer reach the shader: the variants
stand in for them. They are kept so that the forms' drawing can be brought back from commit `b8d14b4` if Viveka prefers
it. A tree of row 0 is a cone, one in seven, by its number (`coneOf()`) rather than by its old random.

### What it costs

Measured as the forms were (`perf/pair.mjs`, frames closed by a readback), the forms' build (`b8d14b4`) against this one
on the same tiles, one after the other in each run; this one as it stood before the middle level's clumps were resized
(`9a2abc4`, `4ea36ca`), which added no vertices; the full tables are in the notes folder, `trees-look-grown/cost.md`.
At the "high" tier, the milliseconds a frame, the trees' share (trees on less trees off), and the triangles a frame:

| view | device | frame, forms → grown (ms) | trees' share (ms) | triangles a frame |
|---|---|---|---|---|
| Royal Park, 120 m | laptop | 3.02 → 3.08 | 0.85 → 0.88 | 3.74 → 4.94 M |
| Royal Park, 220 m | laptop | 2.92 → 2.98 | 0.82 → 0.90 | 4.12 → 5.28 M |
| St Kilda Road by the gardens, 300 m | laptop | 2.84 → 2.92 | 0.42 → 0.51 | 2.84 → 3.96 M |
| Royal Park, 900 m | laptop | 3.01 → 3.05 | 0.70 → 0.79 | 3.59 → 4.65 M |
| Hyde Park, 260 m | laptop | 4.75 → 4.60 | 1.04 → 0.94 | 2.46 → 3.39 M |
| Lane Cove, 300 m | laptop | 3.98 → 3.99 | 0.93 → 0.95 | 2.29 → 2.93 M |
| Royal Park, 120 m | phone | 2.40 → 2.75 | 0.70 → 1.13 | 3.40 → 4.30 M |
| Royal Park, 220 m | phone | 2.34 → 2.67 | 0.97 → 1.28 | 3.78 → 4.74 M |
| St Kilda Road by the gardens, 300 m | phone | 2.02 → 2.23 | 0.33 → 0.57 | 2.53 → 3.55 M |
| Hyde Park, 260 m | phone | 2.42 → 2.45 | 0.45 → 0.54 | 2.05 → 2.71 M |
| Lane Cove, 300 m | phone | 2.90 → 2.77 | 0.92 → 0.80 | 2.09 → 2.48 M |

On the laptop the frame is 1 to 4% longer in Melbourne and the same within the runs' noise in Sydney, whose runs began
while another job was finishing (load average 24 falling to 10). In the phone's
window it is 10 to 15% longer in Melbourne's parks at "high" (a third of a millisecond), since with fewer pixels to fill
the vertices weigh more; at "low" and "mini", where a phone usually runs, 5 to 9% or nothing. "Phone" is this Mac drawing
a phone's window, not a phone: a phone's GPU, slower at vertices, would feel the whole trees more, and that is the
first thing to measure on one. The first phone run for Melbourne was made while another job loaded the machine (load
average 59) and was run again; the second is the one given. The 600 whole trees add 0.6 to 1.2 million triangles at "high" (a whole tree is 350 to 2,800,
the forms' 85) and 13 to 27 draw calls (one for each form and variant in view, and again for the shadow). The lower tiers
draw fewer and nearer, and add less. Choosing the trees costs the page about 1.1 ms each time it runs (measured apart, on
120,000 trees in reach), which on a flight is every few frames.

### The sheets

The sheets for Viveka are in the shared notes folder under `trees-look-grown/`, with a README. Each sets the page as it
was on 5 December (`fd3334d`, one ball on one stick in the old palette) beside the trees grown from a seed, drawn with
S's colours (below), at 2 pm on 5 December and on 15 July: Royal Park from 220 m and 700 m, St Kilda Road by Queen
Victoria Gardens and from above, Prahran, Hyde Park and Lane Cove. `portraits.jpg` has one tree of each form drawn whole,
close; `handover.jpg` four trees drawn back through the hand-over, with the clumps alone beside them for comparison;
`cost.md` the tables of what it costs. The forms in between are under `trees-look-shapes/`.

### S's colours, and where a crown's lit colour lands

S's foliage measured from photographs (`47854d1`, trait table, fifth pass) is merged into this branch (`cbf88e2`), so that
the sheets show the trees' shapes and lighting with the colours Viveka asked for: 17 species rows measured from
photographs of their crowns, 61 read through palettes anchored to those measurements, 25 genus rows the weighted middle of
their species. The eucalypts are olive-grey, paler and greyer than the floras' "green" they replace.

One test changed with it (`f22e0f3`): the blossom's tint from afar was held to 3 to 7% of a cream flower's light, which
the old palette's dark greens gave; over the paler crowns it is up to 8%. It now holds what the drawing promises rather
than a colour from the table: for a flower paler than its crown in every channel, a tenth of the way as seen is less than
a tenth of the light, and the shader holds any tint to the dots' light up close, as it must for the firewheel tree's red
over its pale leaves (11%, held to 9.6%).

Where a crown's lit mid-tone lands against its row's colour, measured as the colour as lit was (48 trees of the row in
Royal Park at noon on 5 December, from 300 m at a tilt of 30°, the median of the sunlit, unshadowed crown pixels), drawn
whole and as clumps:

| row | table (S) | drawn whole | drawn as clumps |
|---|---|---|---|
| river red gum | `#949881`, (148, 152, 129), hue 70°, lightness 55% | (144, 148, 124), hue 70°, 53% | (152, 156, 132), hue 70°, 56% |
| spotted gum | `#7a806b`, (122, 128, 107), hue 77°, 46% | (118, 124, 103), hue 77°, 45% | (127, 132, 111), hue 74°, 48% |
| yellow box | `#76765c`, (118, 118, 92), hue 60°, 41% | (114, 114, 88), hue 60°, 40% | (123, 122, 96), hue 58°, 43% |

Whole, each lands on its row within 2 points of lightness and a degree of hue, a little dark; as clumps, 1 to 3 points
light and within 3 degrees. Saturation is the row's within 0.01. The two levels differ by 3 or 4 points of lightness, so in
the hand-over a tree's masses drawn whole may read a shade darker than those drawn as clumps; why the clumps take more
light was not looked into. `LIT` was measured on the forms' clumps, before the trees were grown; a measurement on each
level of the grown trees could bring the two within a point of their row and of each other.

### What was not done

- All the eucalypt rows share `open`. EUCLID's mallee, mallet and marlock would each be a habit of their own, and a row
  would need to say which it is: a column of the trait table, which waits on the orchestrating session.
- The whole trees sway as the clumps do, as one; their branches do not move on their own.
- No bark is drawn on the whole tree beyond the row's bark colour; no leaves beyond the clumps.
- The variants were judged on one tree of each form close up and on the city views; the forms most seen in the two
  cities (the gums, the planes and elms, the brush boxes) were looked at most.

## The sky's cast on a eucalypt's shaded side (6 December 2026)

Viveka chose how the eucalypts should be coloured, in the trait table's session, and the orchestrating session passed it
on: "Measured; light adds blue". A row keeps the colour S measured in sunlight (olive-grey), and the side of a crown the
sky lights, not the sun, takes a blue cast, so that blue-green shows where it does in life: on the shaded side, on clear
days. S's evidence is in `handoff-trait-table.md`, "Fifth pass": eucalypts read hue 120 to 150° in photographs only where
a clear sky lights the side in view (a swamp mahogany out of the sun, 126 to 141°; bangalays against a clear sky, 120°
and 149°), and olive under overcast (73° and 97°). S's branch is merged as of `57963e2` (`43228e3`).

**What is drawn** (`litTree()` in `trees.ts`, `5eac8b7` and `9dae54f`). On a crown with a eucalypt's sheen, the faces
turned from the sun give back the sky's light as its own colour, `uSkyCol`, the colour `sky.ts` already gives the sky's
light for the hour and the weather: `SKY_CAST` (0.3, `species.ts`) of it, times how far the face looks up at the sky
(`N.y*.5+.5`) and the crown's occlusion. The cast is full where the face turns from the sun by 0.25 or more (the dot of
its normal with the sun's direction) and none from 0.15 toward the sun, so it adds nothing to a face the sun lights as
`LIT` was measured (0.2 and above), and the sunlit side still lands on the row's colour. Under a clear sky `uSkyCol` is
a pale blue; under overcast `sky.ts` turns it grey and lighter, so the cast is grey; at night it is next to nothing. The
cast also fades as the sun falls from 30° to 10° above the horizon: at dusk the page's own light already turns every
shade slate-blue, and the cast on top of it drew the shaded sides a vivid blue (a render before `9dae54f`); S's
photographs are of daylight. At 2 pm on 5 December the sun stands at 71°.

**Which trees.** The cast is the eucalypts' alone: the three genera `hasSheen()` already names (*Eucalyptus*,
*Corymbia*, *Angophora*), in proportion to `sheenOf()`, which takes it away from a row so dark that the sky's light would
be more than half its mid-tone. It is not given to every tree, nor to all of S's sclerophyll group (which adds *Acacia*,
*Banksia*, *Callistemon*, *Melaleuca*, *Lophostemon* and others). What it rests on: the blue-green crowns in S's
photographs are all eucalypts, and the other trees' 106 photographs are greener and more saturated with no blue reported;
and the cause the page already draws for eucalypts is their leaves, hanging edge-on with a waxy bloom, which give back the
sky's light as the sky's colour, where a matte leaf gives it back through its own green. Every tree already takes the
sky's light through its own leaf on its shaded side (the ambient term), which makes that side a little bluer than its
sunny one. No column is needed. Should another genus show the cast in photographs, it is one word in `SHEEN`
(`species.ts`); a cast that differs by row rather than by genus would want a column, which is the orchestrating
session's to grant.

**What a crown's shaded side measures.** 48 river red gums in Royal Park at 2 pm on 5 December under a clear sky
(cloud 0), seen from 300 m at a tilt of 12° looking north-west, toward the sun: the median of the crown pixels whose faces
turn from the sun (the dot of normal and sun below -0.05), the trunks left out.

| | side turned from the sun | sunlit side |
|---|---|---|
| without the cast | (57, 68, 54), hue 107°, saturation 0.11, lightness 24% | (141, 146, 124), hue 74°, saturation 0.09, lightness 53% |
| with the cast, clear | (71, 81, 74), hue 138°, saturation 0.07, lightness 30% | (141, 146, 124), hue 74°, saturation 0.09, lightness 53% |
| with the cast, overcast | (84, 91, 85), hue 129°, saturation 0.04, lightness 34% | (105, 115, 103), hue 110°, saturation 0.06, lightness 43% |

Clear, the shaded side lands at 138°, in the middle of S's 120 to 150°: `SKY_CAST` was set by trying 0.15, 0.3, 0.5 and
0.8 (125°, 138°, 153° and 169°), and a second run of the same build gave 142°. It is greyer than the sunlit side
(saturation 0.07 against 0.09) and darker (30% against 53%); S found a crown's shaded half darker within one photograph,
and gives no saturation for the blue-green ones. Under overcast both sides are grey, at saturations of 0.04 to 0.06, where
S counts a hue as unstable (below 0.12); the shaded side is no longer blue. The table's colour for the river red gum is
`#949881` (hue 70°, saturation 0.10, lightness 55%); the sunlit side seen in this view, looking toward the sun, is 2 points
darker and 4° greener, and measured as before (noon, from the south-south-west) it lands where it did:

| row | table (S) | drawn whole, noon | drawn as clumps, noon |
|---|---|---|---|
| river red gum | `#949881`, hue 70°, lightness 55% | (144, 147, 124), hue 68°, 53% | (152, 156, 132), hue 70°, 56% |
| spotted gum | `#7a806b`, hue 77°, 46% | (118, 124, 103), hue 77°, 45% | (127, 132, 111), hue 74°, 48% |
| yellow box | `#76765c`, hue 60°, 41% | (114, 114, 88), hue 60°, 40% | (123, 123, 96), hue 60°, 43% |

**The sheets** are in the notes folder under `trees-look-grown/`, beside the others: `cast-<view>.jpg` for the seven
views, without the cast and with it, clear and overcast at 2 pm on 5 December; and `cast-gums-sides.jpg`, Royal Park's
gums from 160 m from the sunny side (looking south-east) and the shaded side (looking north-west), clear, overcast and at
dusk, each without and with the cast. From above, as in most city views, a crown shows mostly its sunlit top, and the
cast shows little; it shows where the eye looks toward the sun. The before-and-after sheets beside them were drawn with
S's table as of `47854d1`; the cast sheets with it as of `57963e2`. The harness took a cloud setting for these
(`bloom.mjs` and `zoo.mjs` set `clock.weather` to the shot's cloud and let the sky settle for six seconds).

## The City of Sydney list's crown forms, and S's ShareAlike colours (6 December 2026)

S's `fa22ff9` (foliage measured from CC BY-SA photographs too: 42 species measured, up from 24) and `4b9da03` (crown
form and leaf fall from the City of Sydney Tree Species List, CC BY-SA 4.0) are merged into this branch (`7f85c57`). All
217 tests pass. The assertion S saw fail is its branch's copy of an old one, which expected the river red gum to draw
as the old palette's `#4b6b2f`; this branch replaced it in `84efc81` with what the drawing promises for every row: a
crown's lit mid-tone lands on its row's colour, and the sheen goes to the eucalypt genera. It holds no colour from the
table, so S's table passes it.

**What the list changed for the drawing.** 88 rows gained a form of their own (59 species, 29 genus): `round` 37, `oval`
17, `spreading` 14, `columnar` 11, `conical` 4, `vase` 4, `open` 1. No row that had a form lost it or changed it. 22 of
the 88 draw as before, since the page already fell to the same form (`formOf()`: a row's own, else its genus's, else
`round` for a deciduous row and `oval` for an evergreen one). The other 66 (43 species, 23 genus) change: to `round`
28, `spreading` 14, `columnar` 11, `oval` 4, `conical` 4, `vase` 4, `open` 1. Counted over the baked tiles (Melbourne
`8b737dd5cc`, Sydney `c9d40c528a`), each tree by the row it draws from: 122,036 of Melbourne's 7,332,268 trees change
form (1.7%), and 1,295,652 of Sydney's 17,687,950 (7.3%), most in the bush. The largest:

| row | change | Melbourne | Sydney |
|---|---|---|---|
| water gum | oval to round | 18,367 | 266,783 |
| black she-oak | oval to round | 2,450 | 218,662 |
| brush box | oval to round | 24,316 | 216,659 |
| NSW Christmas bush (and its genus row) | oval to columnar | 14 | 212,426 (and 76,018) |
| black wattle | oval to round | | 97,956 |
| swamp oak | oval to open | 1,722 | 70,825 |
| Callery pear | round to oval | 27,069 | 235 |
| pin oak (and the oak genus row) | round to spreading | 6,536 (and 3,924) | |
| jacaranda | round to spreading | 2,039 | 1,564 |
| Hill's fig | oval to spreading | 1,301 | 822 |
| Illawarra flame tree | oval to conical | 1,245 | 967 |

The commonest street trees: the London plane keeps `round` (its own form, from the floras); the broad-leaved paperbark
keeps `oval` (the list gives it none); the brush box becomes `round`, a little fuller; the jacaranda `spreading`, wider
and lower; Hill's fig `spreading`, a dome on a short trunk. The colours moved more than the forms where the streets are
seen: 73 rows' foliage changed with the ShareAlike photographs, and the London plane, which had none and drew in the
page's dark default `#5d7040`, is now measured, `#869662` (hue 78°, saturation 0.21, lightness 0.49), so St Kilda Road's
planes are lighter and yellower.

**A concern for Viveka's eye.** `conical` and `columnar` were drawn for conifers and narrow street trees: a leader to
the top with whorls of short branches, and a column of stacked clumps. The list puts seven broadleaf species in
them (rules.json `cos_list`: Pyramidal to `conical`, and Conical, Columnar or Upright to `columnar` for any tree not a
conifer): the Illawarra flame tree, now a tiered cone like a fir; the NSW Christmas bush, now a topiary column across
212,000 trees of Sydney's bush (and 76,000 coachwoods with it, by the genus row: see the next section); and, as columns, the firewheel tree, the tulip tree, the lemon-scented myrtle, the
native frangipani and the Eumundi quandong. Two conifers became `conical` too, which suits them: the Queensland kauri,
and the hoop pine, from its genus's `tiered`. Either the list's words for a broadleaf could map to a narrow broadleaf habit (an `oval` drawn
narrow, say), which is S's mapping and a new habit here, or Viveka may judge the drawing acceptable; it is her call on
the look, and nothing is changed for it yet. `forms-street-trees.jpg` shows eight of them before and after.

**Sheets**, in the notes folder's `trees-look-grown/`: `forms-qvg-300.jpg` and `forms-stkilda-420.jpg` (St Kilda Road),
`forms-prahran-300.jpg`, `forms-hyde-260.jpg`, `forms-lanecove-300.jpg`, each S's table at `57963e2` beside it at
`4b9da03`, 2 pm on 5 December under a clear sky with the sky's cast; and `forms-street-trees.jpg`, the brush box,
jacaranda, Callery pear, Hill's fig, Illawarra flame tree, NSW Christmas bush, water gum and tuckeroo drawn whole, before
and after (their heights and crowns illustrative). Of each view's pixels, 6 to 13% change in Melbourne's views, 11% at
Lane Cove and 33% in Hyde Park (by more than 24 levels in a channel), mostly by colour.

## The list's broadleaves made oval, and the Christmas bush in the bush (6 December 2026)

S's `dbfab69`, merged at `2156930`: a broadleaf the City of Sydney list calls Conical, Columnar, Upright or Pyramidal is
now `oval`, and only a conifer takes `conical` or `columnar` (rules.json `cos_list.forms`). Twelve rows changed, all to
`oval`: the Illawarra flame tree (from `conical`), and from `columnar` the tulip tree, lemon-scented myrtle, NSW Christmas
bush, firewheel tree, Eumundi quandong and native frangipani, and the genus rows Backhousia, Ceratopetalum, Hymenosporum,
Liriodendron and Stenocarpus. The two conifers keep `conical`. No code changed here; all 217 tests pass.

**The count was two species.** The 288,000 "Christmas bush" of the section before counted every tree drawn from a
`ceratopetalum` row. 212,426 are *Ceratopetalum gummiferum*, NSW Christmas bush, on its own row; 76,018 are *C. apetalum*,
coachwood, which has no row and draws from the genus row (`columnar` at `4b9da03`, `oval` now). Nearly all of both are
pooled trees in the bush: setting bush, basis estimated, the State Vegetation Type Map's community as source.

**Their heights are the bake's, not the species'.** Both species draw at the same heights, 10.1 m at the tenth percentile,
14.4 m at the middle, 18.9 m at the ninetieth, and every one is marked estimated (q's hsrc 2): the bake's own heights,
which the pools leave alone by design (`handoff-sydney-bush.md`, "The mangroves are too tall"). For coachwood, a rainforest
tree, that is fair. For the Christmas bush it is not: its row's height is 4 m, AusTraits' geometric mean of 26 records,
the largest 15 m. The pools take it as a tree because BioNet's growth form for it is 'Tree (TG)', and weight it by cover
among the bake's trees, which the bush handoff takes as crowns found from the air.

**How `oval` reads in the bush** (Blue Mountains, -33.7309, 150.3263, the densest tiles, and Ku-ring-gai, -33.6840,
151.1628). As a column the Christmas bush was a topiary pillar among the gums, and where it is densest, one tree in five,
the bush looked planted. As an oval it reads as an ordinary broadleaf tree, its crown of dark clumps with pink flecks on a
bare stem, mixed through the canopy at the pool's spacing: no longer a plantation. What is untrue is its size and habit:
it stands as tall as the gums beside it, a canopy tree on a clean stem, where the species is a small tree or tall shrub
under them.

Two scratch experiments, built and rendered and never committed: a pooled Christmas bush's estimated height scaled by
4/14.4 (its row's height over the pool's middle, the bake's spread kept: 2.8 to 5.3 m between the tenth and ninetieth
percentiles), drawn `oval` and drawn `shrub`. At about 4 m the `oval` is a sapling on a stick, which looks newly planted;
the `shrub`, five stems from the ground leafy almost to it, reads as understorey. Both leave a gap in the canopy where the
bake put a crown, and at that size the December flecks hardly show.

**What would be truer**, for the orchestrator and Viveka to decide; nothing here changes for it:

1. A crown in the canopy drawn as a canopy species. Where the bake's tree is taller than a species grows, the pool would
   weight that species down for it (the row's height, or AusTraits' largest, against the tree's), so a 14 m crown is
   rarely a Christmas bush. That is the pools' and the hook's (`tools/bake/tree_hook.py`), with the bush workstream.
2. Where a Christmas bush is drawn, at about its row's height in the `shrub` habit, not `oval`: the row's form set to
   `shrub` (S's table), and a height for an estimated tree from its row (the "height by taxon" the bush handoff names
   as a later step). The row's form changes every Christmas bush drawn, the few in streets and parks too; `shrub` suits
   a planted one as well.

**Sheets**, in the notes folder's `trees-look-grown/`: `oval-hyde-260.jpg` and `oval-lanecove-300.jpg`, each with
`-crops.jpg` (the four patches that changed most, enlarged), cones and columns at `4b9da03` beside oval at `2156930`, 2 pm
on 5 December, clear; `oval-street-trees.jpg`, the flame tree and the Christmas bush drawn whole before the list, as cone
and column, and as oval; `oval-bush.jpg`, `oval-bush-bluemountains-160.jpg` and `oval-bush-kuringgai-110.jpg`, the bush in
four columns: cones and columns, oval now, and the two experiments. Within 350 m of the Hyde Park view stand 25 flame trees,
23 tulip trees, 15 firewheel trees, 9 Eumundi quandongs and 5 lemon-scented myrtles, and no Christmas bush; of Lane Cove's,
37 Christmas bushes (median 13.2 m), 3 coachwoods and 2 flame trees.

## No more dots, and Viveka's verdict on the street trees' forms (6 December 2026)

Viveka, on `forms-street-trees.jpg` (eight street trees before the City of Sydney list's forms and after): "The after
trees are mostly better, except for the Hills fig, Illawarra flame three and NSW Christmas bush - for those three the
Before is better. Also, the spotty texture as shown on Christmas Bush and Water gum is no good - eliminate it altogether."

**The dots are gone** (`a1d6b8f`). A crown in flower whose blossom is not a `mass` drew round dots of its flower's colour
up close and an even tint from afar. It now takes the tint at every distance: its colour moved `BLOSSOM.some.far` (a
tenth) of the way toward the flower's as the eye sees it. Up close a crown is a little lighter or pinker than its leaves
and has no pattern; from afar it is as it was. `BLOSSOM` loses `some.near` and `dot`, the shader its `FLECK` grid; the test
now holds the even tint and that no dots are drawn. All 217 tests pass. A `mass` (a jacaranda, a flame tree in flower) is
unchanged: the flower's colour over the whole crown, which up close at part bloom leaves square patches of leaf among the
flowers. They are not dots, but if Viveka reads them as the same spottiness, the mass can take its far blend at every
distance too, a one-line change.

**The three forms.** Before the list all three drew `oval`, the page's default for an evergreen row. The flame tree and
the Christmas bush are `oval` again since S's `dbfab69`. Hill's fig (`ficus-microcarpa`) is still `spreading`, from the
list's F_Shape 'Spreading' for *Ficus microcarpa* 'Hillii'; S's rules have no way to set one species' form against the
list, so that change belongs in S's table (an override with her verdict as its source). It is not made here. The
street-tree sheet draws the fig `oval` in a scratch build only, to show the three as she chose them.

**Sheets**, in the notes folder's `trees-look-grown/` and in `docs/natural-world/sheets/trees-grown/` (untracked):
`street-trees-now.jpg` (the eight street trees before the list's forms, after, and now: no dots, the three oval, the fig
in scratch); `nodots-melbourne.jpg` (Royal Park at 220 m and its gums at 160 m, Queen Victoria Gardens at 300 m),
`nodots-sydney.jpg` (Hyde Park, Lane Cove, Ku-ring-gai), each with dots at `2156930` beside without at `a1d6b8f`;
`nodots-lanecove-crops.jpg` and `nodots-royal-crops.jpg`, the patches that changed most, enlarged.

**Near trees missing in the Blue Mountains**: found and mended the same day, under "Chosen trees that were never drawn",
below.

## Chosen trees that were never drawn (6 December 2026)

The Blue Mountains view (-81700,-15300, 160 m, tilt 35) sometimes left out trees near the eye. The orchestrating session
asked whether the cause was the cap of 600, the tiles' order, the hand-over band or the view's place near the map's edge.
It was none of them. NearTrees chose the right trees every time, and some of its parts did not draw all they were given.

**The cause.** The nearest trees are drawn as 48 instanced meshes, one per form and variant. Each part's instance buffers
began at room for 16 trees and were made anew, twice as large, whenever a choice needed more. three.js (0.187) sets an
instanced geometry's `_maxInstanceCount` from its instanced attributes the first time it draws it, and only then
(`setupVertexAttributes`, where it is still undefined); only disposing the geometry clears it. So a part never drew more
trees than it had room for at its first draw, and the far level does not draw any tree inside the near radius, so the
others were drawn neither whole nor as clumps. Measured in a failing run (the probe reads each part's `instanceCount` and
`_maxInstanceCount` after the frame is drawn): 600 trees chosen, 346 drawn. The four `oval` parts held 63 to 77 trees each
in room first drawn at 30 to 42, and the four `open` parts held 42 to 54 each, first drawn at room for 16.

**Why only sometimes, and why there.** A part is first drawn while the first view's tiles are still loading, so the room
it had then depends on how far the loading had got, which differs from run to run. Of the 600 trees nearest the eye in the Blue
Mountains, 468 are `oval` or `open`, so those two forms need far more room there than in the parks that came before. Lane Cove
was cut too in that run (the `open` parts held 70 to 79 trees each and drew 16), but the trees it lost were out of view:
the nearest trees are chosen in a sphere about the eye, and at 300 m and a low tilt most of that sphere lies behind and
below the camera. Its renders match the mended page's to within 1,500 pixels. Even the runs of the Blue Mountains that looked right drew fewer
trees than the mended page does (`diag3` against `diag31` in the scratch folder `shape/`). The shadow pass draws through the same geometries, so it must
have lost the same trees; the first note of this fault said their shadows stayed, which was never checked.

**The mend** (`e847b8c`). Each part's buffers are made once, in the constructor, with room for every tree the cap allows,
since all of them may be of one form and variant: 48 parts of 600 trees, 576 KB. A choice uploads only the trees it wrote
(`addUpdateRange`), as `live/world.ts` does for the map's marks. `room` keeps the cap the parts were made with; `cap`, which
the tiers lower, cannot raise it. No other instanced geometry in the page grows its buffers after its first draw (the
far trees' are made per tile, the marks' once at their maximum, and `InstancedMesh` is exempt from the rule). The new test
copies three.js's rule: the first tree alone in reach, then all 100. It fails on the old code (92 of 100 drawn) and passes
now; all 218 tests pass.

**Checked in the page.** Four runs of the failing order (Hyde Park, Lane Cove, Blue Mountains) with the mend: 600 chosen,
600 drawn, no part cut, every tree inside the radius chosen. The four Blue Mountains renders agree to within 10,500 pixels
(old runs differed by up to 106,000), Hyde Park's and Lane Cove's to within 6,300. A run that came to the Blue Mountains
first draws the same trees.

**Sheets drawn with the fault.** Any render made before `e847b8c` may lack near trees, and which ones depends on the
run. Each no-dots sheet's renders were drawn again with the mend and compared view by view (pixels changed by more than 28
in a channel, the UI bands cut off). In `nodots-sydney.jpg`, Hyde Park and Lane Cove are as they should be (1,460 to 1,741
pixels from the mended renders, the noise between runs), and so are the Lane Cove crops. The Ku-ring-gai row lacked a
whole stand of trees in both columns, the nearest of them standing at the lens (448,000 and 457,000 pixels); mended, the
view looks out through that tree's crown. Melbourne's sheet is unaffected in view: its renders differ from the mended by
671 to 19,218 pixels, spread thin over the frame as sway and traffic spread them. Counted in cells of 40 pixels, a quarter
or more changed in 338 and 340 cells of the Ku-ring-gai renders, in none of Hyde Park's or Lane Cove's, and in one of
Queen Victoria Gardens', where a car had moved.

Sheets, in the notes folder's `trees-look-grown/` and `docs/natural-world/sheets/trees-grown/` (untracked):
`nodots-sydney-mended.jpg` (Hyde Park, Lane Cove, the Blue Mountains and Ku-ring-gai, with dots at `2156930` and without
at `e847b8c`, both with the mend; the with-dots build is `2156930` exported with only the mend applied);
`nodots-kuringgai-mended-crops.jpg` (the patches that changed most there); `near-trees-mended.jpg` (Ku-ring-gai and the
Blue Mountains as drawn before the mend and after, no dots). No Melbourne sheet is drawn again.

## Where the contract bends, and why

1. **Two additions to the bytes the contract left to T.** `c` keeps each tree's crown width, which `TREES` already hands
   over and which an inventory knows. Bits 14–15 of `q` keep where a tree stands, so a tree with no row draws from the bush,
   park or street mix ("by land use if cheap": half a byte a tree).
2. **`src` counts from 0** in what `TREES` returns, as a Python index into `TREE_SOURCES`; the bake adds 1 when it writes,
   since `sources[0]` in `trees.json` is the null that means none. G and F should not add 1 themselves.
3. **A city baked before this draws as before.** The brief asks for that ("looks as before apart from winter canopy"), so
   a tile with no `q` is drawn the old way, held in leaf in a city with its own season, rather than from the default mix.
   Such a city shows no species until it is rebaked.
4. **The page prefers the species' own row by name.** It looks the taxon's name up first (its species' key), then the
   bake's `k`, then the name's genus. A city baked against a smaller table then finds rows added since without a rebake:
   the fixture city, baked against the placeholder, draws its river red gums from S's `eucalyptus-camaldulensis` row, not
   the `eucalyptus` row its `trees.json` names.
5. **`trees.json` only with a hook.** A city without `TREES` writes none, and the page treats it as empty.
6. **Representative trees get a panel.** The brief allowed nothing or a sentence; a sentence is clearer than a click that
   does nothing.
7. **The grass curve is set by hand** in each city's definition, and its note says so, until E's measured greenness
   replaces it. The default mixes' street and park weights are the councils' commonest species by count
   (`research-plants.md` 2.1); the park's fig and the bush weights are representative, and the note says that too.
8. **"the" before a source's name** comes from a rule in `species.ts`: a name that begins City, Shire, Town, Municipality,
   Borough, State, National, Victorian or NSW, or ends in "map". A source whose name needs something else should be named
   to fit, or the rule widened.
9. **`pools[0]` is `None`.** "A list by number" is read as pool n at `pools[n]`, so that the number in the grid and the
   index in the list are one; since 0 means none, `pools[0]` holds nothing. The bake refuses a list whose first entry is
   a pool, rather than guess whether it began at 1. F's reader already gives `None` there.
10. **"One of the city's common trees"**, not "the trees common there". A tree with no species is drawn from the city's
    default mix by its setting, and the mixes are the city's, not the place's: Melbourne's has no park list, so its park
    trees draw from the street list. "There" would claim more than the mix knows.
11. **An inventory's tree replaces every crown within 3 m**, not only the nearest: a large crown the survey split in two is
    one tree, and a council's tree stands once.
12. **The cover takes OpenStreetMap's mapped trees too.** The bake places them as its own (representative, no source), and
    the survey from the air saw the same trees.
13. **A pooled tree's height is marked estimated** (`hsrc` 2), since it is the bake's own; the panel shows no height for it
    in any case.
14. **`TREE_POOLS` alone turns the hook on** and writes `trees.json`, so a city may give pools with no trees of its own.
    `TREE_COVER` alone is applied but writes nothing, since it adds no tree.
15. **What the taxa cost.** The contract puts each pooled tree's taxon in the tile, which adds a quarter to Sydney's tree
    tiles. A cheaper way, with the page drawing the taxon, is under "What they cost: Sydney's pools"; the orchestrating
    session kept the taxa in the tile on 5 December.
16. **A crown under a council's tree goes to one tree, the nearest that fits.** The contract says a tree replaces a
    crown that could be its own; it does not say what happens when two trees fit one crown, or two crowns one tree. The
    bake matches them one to one, the nearest pair first, so an avenue's crowns are not all taken by its first tree, and
    a crown over two trunks is replaced once.
17. **A tree that took a crown within 3 m takes no other under the second rule.** It has its crown from the air already;
    a second one nearby, if the heights agree, is more likely a neighbour's, or a tree the council does not list.

## What the next person must know

- **S:** the page reads `shared/nature/trees.json` as the contract has it, `flower.show` and `semi` included. A `semi` row
  needs no other change: `evergreen: null` and `bare: []` as proposed, `autumn` where the row has one. What draws oddly with
  the table as merged is listed under "The look with S's table", below.
- **G and F:** write `TREES` and `TREE_SOURCES` in your own file and name them in the city's rules with the one import
  line. Names go through `tools/bake/trees/names.csv` before they reach `TREES`; the bake keys each name itself. Return
  `hsrc` wherever a height is not the source's own measurement. G: bake again on the merge's change; a full bake should
  show every council tree kept (701,880 in the map) and, against your first full bake, fewer of the bake's own in the
  parks the councils list.
- **G, Vicmap:** add the survey to `TREE_SOURCES` with `kind: "aerial"`, its points to `TREES` (crown twice the radius,
  `hsrc` 0) and `TREE_COVER` where it looked, as under "Two more hooks". Choose the year and the cover with care: a cell
  fetched but never surveyed must stay 0. The bake keeps every crown, so no height window is the bake's; drop what you
  do not believe before handing it over. The first full bake's log gives the trees from the air, the crowns that gave
  way within 3 m and under the crown, and the cells covered (on the whole map, expect some 272,000 and 20,000); against
  today, expect some 0.6 to 1.4 million more trees and a quarter to a half more tile bytes, and fewer trees than now in
  the bush at the city's edge (the estimate is under "What they cost").
- **F, pools:** nothing to change; F's `TREE_POOLS` at `28549c2` bakes and reads as the contract has it. Common names come
  from `names.csv` capitalised, so the panel reads "Probably a Sydney Peppermint" and "Probably a Turpentine", where the
  contract's example has "Sydney peppermint". The page prints names as the table gives them; a lower-case rule would need
  to know Sydney and Port Jackson from peppermint and turpentine, which the table is the place for.
- **The orchestrating session:** both of its choices are settled and built. Pooled taxa travel in the tile (+24% to
  Sydney's tree tiles). A council tree under a crown from the air, beyond 3 m, replaces it, one crown to a tree (5,582
  crowns in the box of central Melbourne, 20,446 in the whole map). The contract's paragraph states the rule but not the
  one-to-one matching or the tree already used at 3 m; both are under "Where the contract bends", 16 and 17.
- **The Sydney session:** the pale bush of `c9d40c528a` is mended in the page alone; the city needs no rebake. A city
  shipped with the page as it was keeps the strong far tint until the page with this change goes out with it.
- **The module's name.** The hook's module was `tools/bake/trees.py`, beside G's folder `tools/bake/trees/` (its scripts and
  `names.csv`). `import trees` found the module only while the folder had no `__init__.py`; one added there would have
  silently replaced the hook with an empty package and broken the bake. On 5 December the module became
  `tools/bake/tree_hook.py`, the name `bake.py` already used for it; only T's files and their references changed, and the
  folder, its scripts and `names.csv` stay where the contract puts them. Nothing of G's imported the module.
- **Crowns are not yet told apart the same way.** G's reader takes Vicmap's crown where a council gives none, and the panel
  shows "Crown 14 m across" under the council's name for those too. If that matters, a second field like `hsrc` for the
  crown would take the crown byte's spare bit (aerial or not), since no crown is estimated today.
- **Integration:** both live cities are old-format, so after this merges they look as they do now, in leaf all year, with
  the grass on their own curves, until each is rebaked. A rebake with no hook gives every tree a setting and draws the ones
  without a row from the city's mix; Sydney's `any` list (its street trees) then serves streets and anywhere the bake found
  no land use, its `park` and `bush` lists the rest. Melbourne gives `any` and `bush` only. Neither live city's `meta.json`
  has `trees`, so neither asks for `trees.json`; a rebake with a hook writes both.
- **Instanced geometries in three.js** draw no more instances than their instanced attributes held at their first draw
  (`_maxInstanceCount`, set once). Make the buffers once at their largest, as `NearTrees` and `live/world.ts` do, or
  dispose the geometry when they grow; "Chosen trees that were never drawn" tells what happened when they were not.
- **The frame's cost** with the new tiles, and the indexed tree mesh that takes it back, are under "What the trees cost to
  draw". Measure with runs of frames closed by a readback, never this Mac's GPU timer. Two findings there are about the
  governor, not trees, and wait on the orchestrating session: a browser capped at 30 fps loses sharpness for nothing, and
  a spell of throttled frames lowers the tier's ceiling for the rest of the visit.
- **The look waits on Viveka.** The forms and the colour as lit, and the trees grown from a seed (6 December), are
  committed to this branch only, with S's measured foliage (to `57963e2`) merged into it, and the sky's cast on a
  eucalypt's shaded side, as she chose. The sheets for her are in the shared notes folder under `trees-look-shapes/` and
  `trees-look-grown/` (the latter drawn with S's colours, the `cast-` sheets with the cast). On the cast sheets she
  wrote, on 6 December, "Excellent colours and light treatment": the colour and the light are judged. The shapes (the
  trees grown from a seed) wait on her word; nothing of this is to be deployed until she has given it.
- **S, forms and foliage:** a row's `form` now decides its silhouette, and a row with none falls to its genus row's, else
  `round` or `oval` (under "Trees drawn as their forms"). The formless genera that would gain most from a form are listed
  there. A row's `foliage` is now drawn as what its crown looks like in daylight, so a colour measured from photographs
  goes in as measured; no constant in the page pulls it.
- **Changing a form's shape** is a line in `HABITS` (`arbor.ts`), documented at `Habit`; the variants, the whole trees
  and the clumps further off all follow from it. `FORMS` (`species.ts`) still gives what the clumps take beyond their
  places (under "Trees grown from a seed"). Look at one tree of the form from 80 m, at the city from 220 m and 700 m, and
  at a tree drawn back through the hand-over, before showing anyone.
- `.claude/launch.json` in this worktree (two vite configs on ports 8812–8813) is local and not committed.
