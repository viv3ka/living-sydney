# Workstream W, people at rest: hand-over

Branch `claude/active-travel-w-rest-8c422a`, cut from `claude/non-car-movement-modelling-dad473` and merged with it at
0b547a1 (Viveka's answer on children). Nothing is pushed, merged into `sydney` or deployed. Viveka's ask of 12 December
2026, "people chilling, e.g. in parks", is built for parks in both cities: the bake step, the model inside it, the
drawing and the panel. The sheets are in `docs/active-travel/sheets/rest/` and wait for her verdict.

| Commit | What |
|---|---|
| 1f34993, 57fb935 | the plan (`AT_REST_PLAN.md`); children, the calendar and the family group, after her answer |
| 25be240 | people at rest in parks, end to end: `tools/bake/rest.py`, `web/src/engine/rest*.ts`, the tests |
| 92186c3 | shade weighs less in placing; `--headroom`; the sheets and their scripts; the plan brought up to date; this note |
| 07e7118 | the orchestrator's three notes: W's figures in a file of its own and R's files as they were; Sydney's shares labelled borrowed and representative; a child plays only in sight of its group |
| b01097f, 6d18e65 | R's shared bodies merged (37ff970); children on, drawn from them; prams parked; rugs and lying shadows drawn from both sides |
| (this commit) | shade: large lone trees in the bake, places where their shade falls in the warm hours and spares in it, the shade cast from the page's sun, shade or sun by the sun's height and the air; the bake three to four times faster where it tests water and off areas; the children and shade sheet |

## What a visitor would see

Nothing changes in a city whose `meta.json` lists no `s` tiles: `main.ts` imports the module only when it does, alongside
the people module. Where it does, and while "People on foot" is on:

- **Up close, people sit and lie in the parks**: legs out leaning back on the hands, cross-legged, knees up, on the back,
  on the front, and now and then one standing in a group of three or four. Groups of one to four sit in a loose ring, or
  side by side where they face the water; some sit on a rug in one of eight muted colours. They are built of boxes as the
  walkers are and wear the walkers' palette. Farther off each is a card, banded like a walker's, lying flat for one who
  lies. They cast shadows near the eye, and at night those near a lit path take its light.
- **They are at the same spots for every visitor**, as the walkers are: each place has a rank, and a park shows the
  places whose rank is under its fill now.
- **A click** on anyone at rest selects the park, never the person. The panel: the suburb, the park's name, "Busy at
  this hour. Estimated by the model." (Steady, Quiet; "Empty at this hour." when the model gives under half a person),
  and "How this is known", which unfolds "The model gives about 33 people sitting or lying here on a Saturday at
  2:17 pm, from the homes and jobs within reach and Victoria's travel survey." Sydney's line ends "…travel survey,
  borrowed." The foot reads "Simulated · estimated" (or the park's basis). Checked in the page on Fitzroy Gardens.
- **Children**, drawn from R's bodies since 12 December evening (below): about a third of the people at rest on a
  Sunday afternoon, fewer on a weekday, a few in school hours.

## The bake

`tools/bake/rest.py`, run beside a baked city, after it:

```
CITY=melbourne python tools/bake/rest.py <geo> <city> <movement> <vista> [--box s,w,n,e ...] [--cache dir] [--kernel JSON] [--headroom h]
```

It reads the city's OSM extract (parks, gardens, reserves; off areas, buildings, water, roads; the walking links and
lamps; trees), workstream G's residents and jobs on the 100 m grid, and VISTA. It writes `s/<tx>_<ty>.bin.gz` (LBT2,
1 km, origin at the centre: places `q` and `k`, parks `z` and `u`, names in the head), `rest.json` (the rhythms, shares,
groups, kernel, calendar and the words' sources) and `meta.json`'s `tiles.s` and `rest`. It changes no other tile.

| | Melbourne | Sydney |
|---|---|---|
| parks with places | 10,313 | 7,224 |
| places | 41,322 | 42,375 |
| people the places hold | 82,827 | 84,596 |
| places by a large lone tree | 33,687 | 38,568 |
| spare places in a large lone tree's shade | 95,431 | 103,969 |
| spares left out, in a tile with none of their park's places | 1,512 | 942 |
| `s` tiles | 2,347 (2.85 MB, gzipped as served) | 1,969 (2.74 MB) |
| `rest.json` | 10.3 kB (3.9 kB gzipped; the month-by-hour warm table) | 10.5 kB (3.8 kB gzipped) |
| time, whole city | 176 s | 915 s |
| largest resident set | 4.8 GB (before shade) | about 4.2 GB (seen with `ps` while placing) |

The shade's suns, 77 in Sydney where there were 25, triple the work of `shade_share`. Two tests had been slow before:
the distance to the water, now measured only within 25 m of it (`dwithin`) and with the prepared water first, as shapely
uses it (0.03 s against 1.05 s for 50,000 points), and the off areas, now matched by their boxes and then each one
prepared (a wood's outline can have thousands of corners; 0.47 s against 7.3 s for 60,000 points). Both give the same
answers: a Melbourne bake with each change gave the same `s` tiles and `rest.json` to the byte as the one before it
(598cc661b4 both times). Sydney without them stayed at its first 2,000 parks for over twenty minutes.

The bake runs on a workstation, not the server. **The version:** `meta.v` becomes a hash of the version before the step
(kept as `v0`), the `s` tiles and `rest.json`, so a page holding old files fetches the new ones; tiles are cached for a
year by `?v=`. The bake's own formula for `v` (codec.py, paths.py) does not reproduce the live pins' versions, so I left
it alone. Melbourne: v0 4c0c5a2616, v 5a53a5a428. Sydney: v0 66bff25d64, v 303e6e87dc.

**Nothing else changed.** `tools/bake/compare_city.py`, the live cities (clones of Sydney 66bff25d64 and Melbourne
4c0c5a2616) against the whole-city bakes (Sydney 303e6e87dc, Melbourne 5a53a5a428): every `b`, `f`, `g`, `l`, `m`, `p` and `t` tile the same bytes (Melbourne
3,406, 250, 3,580, 248, 3,406, 3,769 and 3,511; Sydney 3,619, 363, 5,233, 271, 3,619, 4,364 and 5,014), every other file
the same but `meta.json`, which differs in `rest`, `v`, `v0` and `tiles.s` alone, and the new `s/` and `rest.json`.

## The model

People at rest in a park now:

`N = Kres × Pres[day](h′) + Kjob × Pjob(h)` on weekdays (the job term only then), times the reading's `walk.recreation`.

- **K, the catchment**, is each park's share of the residents (and of the jobs) of every 100 m cell within reach, Huff's
  way, in proportion to its area times `(1 + d/d₀)^−g` over its 20 m squares. Melbourne's fit to VISTA's distances to a
  park: d₀ 100 m, g 2.5, out to 30 km. Workers at lunch: d₀ 1.8 km, g 4, out to 3 km. Sydney borrows Melbourne's.
- **P, the rhythm**, is VISTA's people at a park per resident (or worker) in each quarter-hour, by day kind, with the
  evening following sunset (h′). At the peak, per 1,000 residents: weekday 2.0, Saturday 5.9, Sunday 10.2; workers 0.13.
- **The places** are laid at least 5 m apart, 2.2 m clear of roads, buildings, water, off areas and the links (half a
  link's width, at least 1.5 m), clear of trunks, on ground under 30%. The water's edge, a lawn's edge, a few metres off a
  path, and shade rank first. A park holds places for 1.6 times its busiest typical quarter-hour.

**The figures**, by the page's model over the whole-city bakes, a typical day (no reading):

| Park | ha | Sunday 2 pm | Tuesday 12:30 | 7:30 pm | 9:15 pm | places for |
|---|---|---|---|---|---|---|
| Hyde Park | 16 | 85 | 25 | 25 | 11 | 210 |
| The Domain (four precincts) | 32 | 81 | 26 | 24 | 12 | 211 |
| Bondi Park | 3 | 24 | 5 | 6 | 2 | 58 |
| Prince Alfred Park | 7 | 45 | 11 | 11 | 5 | 120 |
| Parramatta Park | 68 | 140 | 32 | 35 | 13 | 327 |
| Fitzroy Gardens | 26 | 62 | 18 | 19 | 11 | 154 |
| Flagstaff Gardens | 7 | 72 | 18 | 20 | 11 | 177 |
| Catani Gardens | 6 | 14 | 3 | 4 | 2 | 38 |
| Birrarung Marr | 8 | 18 | 6 | 6 | 3 | 48 |
| Edinburgh Gardens | 17 | 46 | 10 | 12 | 6 | 108 |

**The level is low**, and the sheets show it: from 400 m a park's people are a few specks. A city park on a fine Sunday,
or Hyde Park at a weekday lunch, holds many more. Three reasons, each for after the first piece:

1. **No visitors.** K counts residents and workers within reach; tourists, shoppers and people from farther off are not
   in it. The plan's "visitors to the city as a component" is the remedy.
2. **Size alone draws.** A park draws by its area; Bondi, the Domain or the Fitzroy Gardens draw from far beyond their size.
   A destination weight per park, from counts or from a park's own visitor figures, is the remedy.
3. **Lunch on the lawn is seldom a trip.** A worker who buys lunch and eats it on the grass records a trip to a shop, if
   any. So the job term is a tenth of what a city lawn shows at 12:30.

A council's or a park trust's visitor figures would set the level. Until one comes, Viveka could choose a factor (the
sheets' forced section shows five times the places, every one filled): question 5 in the plan.

## The sheets

`docs/active-travel/sheets/rest/index.html`. For each park: from 400 m, the live city's look, then the model on a Sunday
at 2 pm, a Tuesday at 12:30, 7:30 pm and 9:15 pm; from 45 m with every place filled; and, **forced for the look**, a
clone baked with `--headroom 8` (five times the places), every place filled, from 400 m, 150 m and 45 m. A photograph of
the park beside each, linked from Wikimedia Commons with its author and licence. No children are drawn. They
were drawn from the bake before the ways to play (v 079d1486a5 and 990461a3f0), whose places are the same to the byte:
the rebake changed only the flags' bits 4 to 7 and rest.json's `parameters`.

They are made by `tools/dev/rest-sheet.mjs` (the shots, in a headed Chromium; `LB_CHROME` names one when Playwright's own
is not installed) and `tools/dev/rest-sheet-page.py` (the page). The figures come from the page's own model, run over a
city's `s` tiles by `tools/dev/rest-figures.ts` (bundled with esbuild, since node cannot strip the types of
`shared/movement/ptile.ts`).

## Children, from R's bodies

The orchestrating session settled the split on 12 December: **R owns a child's proportions and the pram**, **W adds only
the sitting and lying poses and the play on the spot**, in files of its own that import R's, so the two branches never
change the same lines. R's shared bodies (37ff970) are merged here (b01097f), and the children are on (`KIDS`).

- **R's.** `figures.ts` `BODIES` (adult, school, underFive, baby: every part a share of the standing height, and the
  heights drawn, from WHO's growth standards and references: under five 0.76 to 1.08 m, school age 1.10 to 1.50 m, a
  baby 0.50 to 0.80 m), `BODY_KIND` (W's `KIND` is the same numbers, the baby added) and `PRAM`; `people-gl.ts` `BODY`
  (`body(k)`, `pramBox`) and the colours `kidCloth` and `pram`. R's hand-over, `handoff-drawing.md`, "The bodies", has
  the numbers and the recipe.
- **W's.** `rest-gl.ts` `J` gives each pose's joints for an adult 1.72 m tall. Every figure is built by R's recipe: each
  bone keeps the adult pose's direction and takes its length from the body, its share times the person's height; the
  hip at the body's seat (lying, at its depth; standing, on its legs); half-thicknesses the body's. So an adult is
  drawn as before (its legs a little thicker, as R draws them), and a child sitting is as tall as its own body
  puts it. The one change from the recipe: an ankle is kept no lower than the adult pose's, for the height, since a
  shorter shin on the adult's line can reach into the ground. Each person carries its height in metres (`Person.tall`,
  a hash between R's least and most for its kind) and its kind (`iB.z`). A pram is a person of pose 7 at its handle:
  R's five boxes, the figure's other five folded to a point; the child in it is under the hood and not drawn.
  `rest-figures.ts` keeps `restGeometry` and `palette()`, now seven of R's colours; the stand-ins `CHILD` are gone.
- **Clothes.** Children are dressed as the walkers' children (`kidCloth` top, its legs `kidCloth` or bare), a baby all
  of a piece, and a child's skin is near its family's first adult's (0.7 of it), as R's under-fives are.
- **The groups.** Member 0 is never a child, and no child is alone. An under-five is a baby on the rug (a fifth, where
  there is one), in a pram parked at its place with the handle toward the group (about one in seven with a rug, one in
  three without; one pram to a group), sitting beside an adult (about a third) or standing 1.5 to 3 m off. A school-age child plays only along a way the bake
  found clear (rest.py `play_ways`): 15 ways about each place, and a way is clear where the line from the place to 10 m
  crosses no road (at its width and half a metre), water or building and every point from 1.5 m to 10 m is in the park.
  The way is stored in the place's flags (bits 4 to 7, 1 + k for 2πk/15, 0 for none), drawn from its own random numbers
  so that the places are where they were. Where no way is clear, the child sits with the group, and a toddler stands
  within 1.5 m instead of 1.5 to 3. Built and tested with the rest: the shares by band of the day from the calendar,
  families first within 40 m of a playground, a baby on the rug, an under-five beside an adult.
- **Sydney's shares are borrowed.** VISTA is Victoria's survey: Sydney's children's shares, rhythms and kernel are
  Melbourne's, labelled `representative` with `borrowed: true` in `rest.json`'s `parameters`, as Sydney's bell times are
  in `school-days.json` (`bells.survey`). Melbourne's are `estimated`; the groups, the headroom and the gap are `assumed`,
  and the school-age share in school hours is Viveka's `decision`.

## Shade

The orchestrating session passed on Viveka's rule on 12 December: "On hot days (pretty much three seasons out of four,
in Australia), people prefer to sit in the shade of a large tree (though not usually in a forest)". `AT_REST_PLAN.md`,
"Shade", has the rule, the thresholds and their sources; in short:

- **The bake** (`rest.py` `lone_trees`, the constants by `BIG_H`) marks the large lone trees among the baked `t` trees:
  10 m or taller, no more than two other trees within 15 m, and outside OSM's woods, scrub, heath and forest. A first
  try, four within 10 m, passed 1.33 million of Melbourne's 1.59 million tall trees: a closed canopy of big crowns has
  as few neighbours that near as a row does. Places gather where a tree's shade falls when people want it (`sun_ways`,
  `shade_share`: weight 25 times the share of the warm hours that a spot is in shade, each month's middle day at each
  clock hour with the sun 20° up or more, weighed by that hour's share of days at 26 °C or warmer in `rest-climate.json`;
  24 more candidates round each tree; 3.5 m between places in shade), in place of the old 0.8 under any crown. Before
  the weighing, the suns were 9 am to 5 pm by the sun on three warm days, all alike; weighing them alone moved the
  share of places in shade at 3 pm from 6% to 7% on a test lawn, so it is there for its sense, not its effect.
  The first try, all round each tree out to the crown and half the height, left fewer than one place in a hundred in
  shade at 3 pm in Fitzroy Gardens, since the shade lies on one side only. Each place keeps its two nearest within the crown's radius and
  1.5 times the height: new sections `r` (the trees) and `w` (each place's two). A crown's radius is half its measured
  width where the `t` tile has one (its `c` section; 1,463 of 3,123 trees in tile 1_0 of Melbourne), else 0.37 of the
  height and at most 6.4 m. The `q`, `k`, `z` and `u` sections are as they were in layout.
- **Spare places** (`rest.py` `SPARE`, `SPARE_SH`; section `x`). The first Sydney sheet showed the Domain on a 31 °C
  afternoon with none of its 22 people in shade, a group lying in the sun two metres from a shadow: its 27 places sit by
  trees of 10 to 15 m with no measured crown (radius 3.7 to 5.6 m), whose 3 pm shadows are small patches 6 m east of
  the trunks, and no place lay in one. The cause is the count: a park's places are about 1.6 times its busiest hour's
  groups, and a shadow at one hour covers a tenth or so of the ground it sweeps. So the bake now adds up to three times
  as many spares round the large lone trees, outside the park's people (`z` 4-5), with draws of their own so the places
  are as they were. On a test lawn of forty 10 to 15 m trees (27 places): people in shade at 11 am, 3 pm and 5:30 pm in
  December, 76%, 84% and 65%; twelve big trees for 60 places, about half, the shade scarce for so many. Drawn by the
  shade's weight (the first try), the spares gathered where the early afternoon's shadows overlap: 90% at 3 pm but 10%
  at 5:30 pm, none of them in the long shadows; drawn evenly where the shade lies 3% or more of the warm hours, they
  cover the day. The page (`tileNow`) counts a spare only while people seek shade and fills it only in shade now;
  `shadeSplit` takes the places in the sun apart from those in shade, since with spares the two can pass one.
- **The page** (`rest-plan.ts` `shadeOf`, `shadeSplit`, `shadeWanted`; `rest.ts` passes `U.uSunDir` and the clock's
  weather) casts each crown's shadow from the sun it lights the map with and fills a park's places in shade twelve
  times as readily as those in the sun, or a twelfth as readily, with as many people either way. The crown's shadow
  (`CROWN`: centred at 0.8 of the height, a quarter of it deep, 0.7 of the radius wide) is fitted by eye to the drawn
  shadows of two trees, Edinburgh Gardens' 17.5 m and Fitzroy Gardens' 21 m, at full quality, by drawing the ellipses
  over the page; my first guess, 0.65 of the height and the whole radius, put a rug group in shade that the map drew in
  the sun. At odds of four, the first try, only 8 of Fitzroy's 53 people sat in shade at 31 °C.
- **A weak device** draws only some of a tile's trees (`tiles.ts`, by quality: my browser pane, at its lowest tier,
  drew 1,924 of 3,123 in one tile), so a group there may sit in the shade of a tree it does not draw. A group never moves; the
  places in shade change with the sun. `Person.shade` and the tile's `shade` array mark who is in shade, for the sheets.
- **When:** the shade with the sun 35° up or more (the clear-sky UV index 3) or the air 26 °C or warmer (Klemm et al.
  2017); the sun otherwise; the open under an overcast sky (seven eighths). The live reading's temperature when the
  clock is at now; otherwise the month's share of warm hours at that hour, from `shared/movement/<id>/rest-climate.json`
  (`tools/bake/rest_climate.py`: Open-Meteo's Historical Weather API, ERA5, CC BY 4.0, 2016 to 2025, the city's centre).
  rest.json carries it all in `shade`, and `parameters.shade` says what each number rests on.
- **Sources read:** Klemm's thesis (Wageningen 2018, doi:10.18174/453958), chapter 3 in full, for the 26 °C; the Cancer
  Council's "UV Index" page for the index 3; McKenzie's NIWA note (2026), Figure 2, for the 35°, read from the curve.
  A formula for the UV index from the sun's height that I knew of but could not find written down is not used.

**The children and shade sheet**, `docs/active-travel/sheets/rest/kids/index.html` (Sydney 303e6e87dc, Melbourne
5a53a5a428): seven parks on a 31 °C December afternoon beside a 15 °C July one, aimed alike, and a family. Made by
`tools/dev/rest-kids-sheet.mjs` and `tools/dev/rest-kids-page.py`; each park's large lone trees counted by
`tools/dev/rest-park-trees.py`. The sheet's window is on someone's screen, so its page ignores keys, the wheel and the
pointer: before that, now and then a shot kept the camera of the one before it. And it draws every tree, so that a group
in shade sits in a drawn tree's shade (at the window's own quality, one family sat on bright lawn, in the shade of a
tree not drawn). In each park, of the people shown near where the camera looks:

| Park | Large lone trees | Their crowns over | Hot afternoon: in shade | Cool afternoon: in shade |
|---|---|---|---|---|
| The Domain | 77 in 7.9 ha | 6% | 10 of 13 | 0 of 15 |
| Bondi Park | 21 in 3.2 ha | 4% | 17 of 23 | 0 of 16 |
| Hyde Park | 190 in 16 ha | 34% | 73 of 79 | 0 of 59 |
| Prince Alfred Park | 55 in 7.3 ha | 23% | 25 of 25 | 0 of 33 |
| Fitzroy Gardens | 128 in 26 ha (887 as tall) | 4.5% | 45 of 50 | 0 of 54 |
| Birrarung Marr | 15 in 7.6 ha | 1.5% | 8 of 14 | 0 of 10 |
| Edinburgh Gardens | 171 in 17 ha | 12% | 35 of 37 | 0 of 40 |

By the trees the map has, Bondi Park is not short of shade: 21 large lone trees in 3.2 ha. The park with few is
Birrarung Marr, and there more sit in the sun. No one sits under a shelter: shelters are not modelled.

## Touches to others' files

None in R's: `people-gl.ts` and `figures.ts` are as the plan branch has them, and `git merge-tree` of this branch with R's
7738d8c is clean. Elsewhere:

- `web/src/engine/tiles.ts`: `s` tiles fetched within the people's reach, decoded into `Rest`, dropped when evicted.
- `web/src/main.ts`: the module loaded with the people module where `meta.json` lists `s` tiles and `rest`; the click
  tries people at rest after the walkers; a park's panel reuses the link's `{t:'link'}` selection, with keys `s…`; the
  rest layer reads the clock's weather (`rest.weather`).

## What I verified

- `npx tsc --noEmit` clean; `npx vitest run`: 42 files, 665 tests pass (165 skipped, as before); `tests/rest.test.ts` 22;
  `tools/bake/tests/test_rest.py` 15 with the bake's venv (skipped without numpy, shapely and scipy).
- The builds of both cities. The main bundle grows by 1,036 bytes (798,958 to 799,994, Melbourne; Sydney 798,981); the
  module is a chunk of its own, 22,526 bytes, fetched only where `s` tiles exist. The build is one city's at a time
  (`CITY=melbourne`), and a running server keeps the page it started with: rebuild both and restart before a sheet.
- The page under node 22's 640 MB heap (`NODE_OPTIONS=--max-old-space-size=640`), both cities, on ports 8820 and 8821:
  the server serves `s` tiles and `rest.json` as files and holds none; `rest-climate.json` is the bake's alone.
- In the page: the figures at 12 to 60 m, the panel's words on a click, the groups clear of paths after REACH.

## After the first piece

The level (above). Then: benches (question 3); beaches, pitches and the water (the plan's "Later"); a destination
weight per park; Sydney's own survey for the rhythm (question 4); rain, which the reading's `walk.recreation` already
lowers; lawns closed for renewal, which OSM seldom maps.
