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
| (this commit) | the orchestrator's three notes: W's figures in a file of its own and R's files as they were; Sydney's shares labelled borrowed and representative; a child plays only in sight of its group |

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
| parks with places | 10,313 | 7,230 |
| places | 41,255 | 41,624 |
| people the places hold | 82,808 | 82,976 |
| `s` tiles | 2,365 (9.2 MB) | 1,965 (7.7 MB) |
| `rest.json` | 6.3 kB (2.4 kB gzipped) | 5.7 kB (2.2 kB gzipped) |
| time, whole city | 129 s | 373 s |
| largest resident set (before the ways to play) | 4.8 GB | 3.4 GB |

The bake runs on a workstation, not the server. **The version:** `meta.v` becomes a hash of the version before the step
(kept as `v0`), the `s` tiles and `rest.json`, so a page holding old files fetches the new ones; tiles are cached for a
year by `?v=`. The bake's own formula for `v` (codec.py, paths.py) does not reproduce the live pins' versions, so I left
it alone. Melbourne: v0 4c0c5a2616, v f4b1bd9870. Sydney: v0 66bff25d64, v e99a89c677.

**Nothing else changed.** `tools/bake/compare_city.py`, the live cities (clones of Sydney 66bff25d64 and Melbourne
4c0c5a2616) against the whole-city bakes: every `b`, `f`, `g`, `l`, `m`, `p` and `t` tile the same bytes (Melbourne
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

## Touches to others' files

None in R's: `people-gl.ts` and `figures.ts` are as the plan branch has them, and `git merge-tree` of this branch with R's
7738d8c is clean. Elsewhere:

- `web/src/engine/tiles.ts`: `s` tiles fetched within the people's reach, decoded into `Rest`, dropped when evicted.
- `web/src/main.ts`: the module loaded with the people module where `meta.json` lists `s` tiles and `rest`; the click
  tries people at rest after the walkers; a park's panel reuses the link's `{t:'link'}` selection, with keys `s…`.

## What I verified

- `npx tsc --noEmit` clean; `npx vitest run`: 41 files, 645 tests pass (165 skipped, as before); `tests/rest.test.ts` 16;
  `tools/bake/tests/test_rest.py` 11 with the bake's venv (skipped without numpy, shapely and scipy).
- The builds of both cities. The main bundle grows by 1,008 bytes (798,958 to 799,966, Melbourne); the module is a chunk
  of its own, 18,726 bytes, fetched only where `s` tiles exist.
- The page under node 22's 640 MB heap (`NODE_OPTIONS=--max-old-space-size=640`), both cities, on ports 8820 and 8821:
  the server serves `s` tiles as files and holds none; the page keeps about 0.1 MB for 13 tiles.
- In the page: the figures at 12 to 60 m, the panel's words on a click, the groups clear of paths after REACH.

## After the first piece

The level (above). Then: benches (question 3); beaches, pitches and the water (the plan's "Later"); a destination
weight per park; Sydney's own survey for the rhythm (question 4); rain, which the reading's `walk.recreation` already
lowers; lawns closed for renewal, which OSM seldom maps.
