# Hand-off: trees and seasons, the mechanism (workstream T)

Branch `claude/nature-tree-mechanism-2b6111`, cut from `526af2a`. Nothing pushed, merged or deployed.

A tree in a baked city can now say what it is (its taxon), how that is known (its basis) and where that came from (its
source). The bake takes those from a city's own reader, the page draws each tree from its row of the trait table, and a
click on a tree says it in words. Sydney and Melbourne each have a season of their own in their definitions; a city without
one, Boston's way, draws as before.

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

What the bake does with them: places them first; drops a tree of its own within 4 m of one; keeps them ahead of its own
under a tile's cap of 5,200 (if a city's own outnumber the cap in one tile, a spread of them is kept); numbers taxa from 1 in
the order they first appear, keeping the first non-empty common name; and resolves each taxon's `k` against
`shared/nature/trees.json` (its species' row, else its genus's, else null). A city without `TREES` bakes the same trees as
before; only `q` is added.

**Shader** (`web/src/engine/trees.ts`, `web/src/engine/species.ts`). Each tree gets one more instanced attribute (`kind`,
two normalized u16: its trait row and its crown width in centimetres). Row 0 is the old drawing, untouched; row 1 a plain
evergreen; rows from 2 the trait table's. A float texture holds five texels a row (leaf colour and how much leaf, flower
colour and how much bloom, bark colour and form style, form width/base/taper and whether the blossom is a mass, autumn
colour and how far turned); the page refills it on the CPU when the date has moved by more than a day and a half or so,
never every frame. Every form has its own shape (`open` gums lumpy, with sparse gaps up close; `tiered`, `palm`, `weeping`,
`shrub` their own styles; the rest by width, crown base and taper); every bark has its colours; a bare tree shows limbs in
its bark colour up close and a haze from afar. A tree with no row is drawn from the city's default mix by its setting:
hashed from its position, so the same tree draws the same at every load, and still representative.

Blossom follows the contract's `flower.show` (`BLOSSOM` in `species.ts`). A `"mass"` (a jacaranda) colours the whole crown:
clusters up close that blend to the flower's colour from afar, and a bare tree in flower keeps its crown. Any other
flowering tree, `"some"` or no `show` at all, shows round dots of its flower's colour up close, about a tenth of the crown
at full bloom, and from afar moves the crown's colour a tenth of the way toward the flower's at most, so that a gum in
flower stays a green tree with a pale cast.

**Foliage** is pulled toward the old trees' palette before it is drawn (`foliage()` in `species.ts`), by one constant,
`FOLIAGE_PULL` (0.7 now; 0 draws the table's colours as they are, 1 gives every row the old trees' saturation and
lightness). Each row keeps its own hue; a row already greyer than the old trees stays as grey, and only its lightness moves.
Figures are under "The look with S's table".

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
  the cap and its order, and that no hook changes nothing. With `--write` it saves the tile to `tests/fixtures/trees/`, and
  `tests/trees.test.ts` decodes the same bytes with the page's `decodeTile` and matches them section by section, then
  checks rows, crowns and every panel sentence.
- **`meta.json` and the request.** The fixture box baked again through the whole pipeline (bake, shore, codec) says
  `"trees": true` and the page asked for `trees.json` once; baked without the hook it says `false`. Old-format Sydney made
  no request for it. A test stubs `fetch` and checks the page asks only when told to.
- **The bake.** The Melbourne dev box baked without the hook gave `t` and `l` sections identical to the base commit's in all
  89 tiles; only `q` was added. After the last refactor of the tree step, a second no-hook bake was identical to the first in
  every section. Baked with `BAKE_TREES=trees_fixture`: 152 trees from the fixture, 31 of the bake's own dropped within 4 m
  of them, `trees.json` written, codec version changed.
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

- Frame rate on a phone. On this Mac the species path held 60 fps with 700–770 tiles loaded. It adds no draw calls, 4 bytes
  a tree, a texture of five texels a row, and five texel reads a vertex; the gum gaps use `discard`, but only nearer than
  0.15 m a pixel. A phone should be checked before release.
- Real council data. Everything ran on the fixture. S's table was looked at after it was merged (below).
- The LiDAR branch's setting code: neither Sydney nor Melbourne bakes from LiDAR (`HAG = None` in both), so it is Boston's
  path and was not run. It uses the same helper as the OpenStreetMap path, which was.
- The in-app browser pane: it needed an approval in the app that no one could give over Remote Control, so the look was
  taken in headless Chrome instead. Screenshots are in the scratchpad until it is cleared.
- A full rebake of either city. Only the Melbourne dev box was baked.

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
rebaked Melbourne: change `FOLIAGE_PULL` in `web/src/engine/species.ts`.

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

## What the next person must know

- **S:** the page reads `shared/nature/trees.json` as the contract has it, `flower.show` included. What draws oddly with
  the table as merged is listed under "The look with S's table", below.
- **G and F:** write `TREES` and `TREE_SOURCES` in your own file and name them in the city's rules with the one import
  line. Names go through `tools/bake/trees/names.csv` before they reach `TREES`; the bake keys each name itself. Return
  `hsrc` wherever a height is not the source's own measurement.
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
- `.claude/launch.json` in this worktree (two vite configs on ports 8812–8813) is local and not committed.
