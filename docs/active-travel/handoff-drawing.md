# Workstream R, the drawing: hand-over

Branch `claude/active-travel-r-drawing-ece9a8`, cut from `claude/non-car-movement-modelling-dad473` at 94b3b05. Nothing is
pushed, merged or deployed. Viveka's answers of 7 December (decisions 2 to 6 and 11, relayed by the orchestrating session
with the contract's amendments at 614e844) are built: see "Her answers, as built". Most of the work was done on a **stand-in network** of my own, since N's tiles had not
arrived. N's first tiles came at 21:29 on 7 December (`docs/active-travel/n-first-tiles.md` on N's branch, e11b0a5): 20
tiles of each city's centre, with placeholder weeks. The check that no one stands off their link, the cost and four of
the five sheets are on N's tiles. The fifth sheet, Fitzroy, lay outside N's box and was on the stand-in; since 8 December it
is on N's full bake, and so is the cost ("After wave 1", at the end).

| Commit | What |
|---|---|
| f02d1ea | people on foot and on wheels, drawn where a city has `p` tiles: the plan, the shaders, the module, the layers, the click |
| 9af46fb | a slot is one float; streams, pieces and stretches live in two float textures a tile (102 MB for 40 Melbourne tiles became 25 MB) |
| c70436d | pulses from stations' nodes, the flow layer's colours, the drawer's line on marks, ARCHITECTURE |
| 4ab3138 | one piece for a stream's whole link, the shader finding the stretch; shadows only where they show |
| 7f04152, c543ec5 | marks and shadows drawn as points, then as quads again: points cost 17 times as much (under "Cost") |
| e209187 | each tile's slots kept in cells with their own bounds and stride; no shadow under a person under 4 px |
| c3afb25 | a far tile whose cells all take the same coarser stride drawn as one mesh, not sixteen |
| 7246222 | a place's stretch found by halving, so a link of any number of stretches (to 4,096) keeps its people on it |
| 2dca7c8 | the next densities worked out a tile a frame into copies and shown together; none while nothing is drawn |
| 61a1be0 | with the layers off, the people's group hidden whole and nothing done a frame |
| 70a64bb | the flow layer's ribbons wound face up: until then every one was culled, and the layer drew nothing |
| 98e5b1f | Viveka's answers of 7 December: a walking class's `children` and a riding class's `scooterBasis` in the contract's types, the validator and its samples; children by the class's share; scooters with how their share is known; the panel that unfolds; crowds said to be simulated |
| (this note's commit) | this note, ARCHITECTURE, the sheets with a sample section; the panel's time is the drawing's moment; the day's figure to two places |

`npm run typecheck`, `npm test` and `CITY=melbourne npm test` pass (numbers under "What I verified").

## What a visitor sees

- **In a city without `p` tiles, nothing changes.** `main.ts` imports the people module only when `meta.json` lists `p`
  tiles, and `live/people-layers.ts` takes the three layers out of `LAYERS` otherwise. The main bundle grows by 2.5 kB
  (781,706 to 784,200 bytes, Sydney): the loader, the link's panel and the drawer's line. The module is a chunk of its
  own, 67 kB, fetched only where it is used. `style.css` is untouched. With the layers off, or in such a city, the frame
  is the base's to within the noise, with the same triangles and draw calls (under "Cost").
- **In a city with `p` tiles**, "People on foot" and "People riding" are on under Moving, and "Walking and riding,
  estimated" is off under Streets (decision 2). Up close, people are figures. Walkers, runners and children have a gait and
  vary in height, build and dress. Riders sit on bicycles or scooters, wear helmets, keep left, and carry a white lamp
  ahead and a red one behind at night. Further off they are cards a person tall. Further still one card stands for 4
  people, then for 16, and the drawer says so under both layers: "Far off, a mark stands for 4 people; farther, for 16."
  (decision 3). People take the street lamps' light at night and cast shadows by day.
- **A click** on a link or on anyone on it selects the link, never a person (`People.pick`). The panel says what is known
  of its flow, in its basis's words, and its foot reads "Simulated · <the basis>":
  - observed: the count;
  - tied: a range, with how well the model fits the count;
  - estimated: busy, steady or quiet, and no number (decision 11): "Busy riding at this hour. Estimated by the model.",
    with "How this is known", which unfolds (below);
  - representative: "Not yet modelled: the people on foot follow a default for a footpath."

  On a riding link whose class carries a `scooter` share, a line says it and how it is known: "About 4% of the riders
  here are on scooters, counted by the city on links of this kind" (observed), "from the travel survey" (estimated), or
  "a guess from another city's counts" (representative). Where a crowd from a station is drawn on the link now: "A
  crowd here now: <the pulse's why>." `describeLink` in `people-plan.ts` writes these, and tests hold them. These are
  the words since Viveka's verdict of 8 December (4c86fa5, under "After wave 1"): each says a thing once, with no
  disclaimer after it.
- **The flow layer** colours every link by its people an hour now, on a log scale from 1 to 10,000, in one blue. The blue
  runs light to dark over the day's pale ground and dark to light over the night's (the dataviz skill's sequential ramp;
  the stops are in `people.ts`). Ribbons are at least 2.4 px wide. It is built for a tile the first time the layer is
  turned on.

## The files

R's own files:

- `web/src/engine/people-plan.ts`: pure, no three.js. It holds the five decision flags, the plan of a tile and the
  densities, and `placeAt`, the TypeScript mirror of the shader's lattice, which the tests use. The plan turns links into
  streams (a link, a way, a kind, a speed, a gap), pieces (up to 32 slots of a stream) and stretches. It also holds
  pulses, the panel's words (`describeLink`) and the hash.
- `web/src/engine/people-gl.ts`: the shaders. These are the lattice, marks, figures, shadows and the flow layer's ribbons.
- `web/src/engine/people.ts`: the module, holding `People`, `Near` (the figures up close), pulses, the flow layer, the
  click and the panel's words for app.ts. three.js is handed in (`init`), so the chunk carries no copy of it.
- `web/src/engine/figures.ts`: the figures' boxes and wheels, and the quad marks and shadows are drawn on.
- `web/src/live/people-layers.ts`: offers the three layers where `meta.json` lists `p` tiles.
- `tests/people.test.ts`: 29 tests.

Lines changed in others' files, each as small as it could be:

- `web/src/live/layers.ts`: the `walking`, `riding` and `active-flow` lines only. `where: []` is gone (see "For A").
- `tests/movement.test.ts` (A's): two lines. The test of those three lines no longer expects `where: []`, and "offer none
  of them" now calls `offerPeopleLayers` with a city without `p` tiles first. **A should look at this.**
- `tests/vic-transit.test.ts` (Victoria's transit, merged before this plan): its list of Sydney's layers gains `walking`,
  `riding` and `active-flow`, with a comment. They are in `LAYERS` now, and the page takes them out where `meta.json`
  lists no `p` tiles. Sydney's `npm test` failed on this until 2dca7c8.
- `web/src/engine/tiles.ts`:
  - `CityMeta` gains `tiles.p`, `movement` and `stations` (the last proposed: see "For N and S");
  - `City.people` is new;
  - a `p` tile is fetched within `PEOPLE` metres (2,200 × quality) only when `people` is set;
  - `p` tiles are handed to `People.add`, told `see` each frame and `drop`ped on eviction;
  - `people.update` runs after the city's own update.
- `web/src/main.ts`: loads the module, `movement.json` and the stations' nodes in one go. It passes the Kit (three.js
  classes the main bundle already holds; `DataTexture` added), the schools from `places.json` for the bell, and the
  reading `movement` from `clock.env('movement')` every frame. The click finds a link if it is nearer than the building or
  tree.
- `web/src/ui/app.ts`: a `link` selection and its panel; `layerHints`, a small line under a layer's name in the drawer.
- `ARCHITECTURE.md`: a paragraph on how people are drawn, under the renderer; "What is not observed" names them.
- `shared/movement/shapes.ts` and `shared/movement/validate.ts` (A's), the movement part only, for `children` and
  `scooterBasis` alone, as the orchestrating session allowed (C's counts part untouched):
  - `MovementClass` gains `scooterBasis?: ScooterBasis` and `children?: Hours`; `ScooterBasis` and `SCOOTER_BASES` are new;
  - the validator wants a basis with every riding class's `scooter` share, a share with every basis, one of the three
    words, and `children` only on a walking class, 24 values from 0 to 1.
- `tools/movement/make_samples.py` and `tests/fixtures/movement/samples/` (A's): the valid and invalid samples' riding
  classes with a scooter share gain `scooterBasis: 'observed'`, so their expected errors are as before; a new pair,
  `movement.optional.valid.json` (children on a walking class, one riding class for each basis) and
  `movement.optional.invalid.json` (six errors), is written after them. **A should look at this.**

## How a person is placed

The plan's part 4, as built:

- **Streams and the lattice.** Each way of a walking link carries walkers: one stream, or two at two speeds where the
  link is busy. Runners get a stream of their own where there are enough to be seen. Each way of a riding link (one way,
  if the link is one way) carries riders the same way. Each stream is a lattice of places a fixed gap apart, sliding
  at the stream's speed. The lattice repeats every hour by the wall clock (N places an hour, N a multiple of 16), so every
  visitor sees the same people in the same places, and the hour wraps with no jump. A place holds a person when a hash of
  the place falls under the stream's density. The density is the one at the moment the place came onto the link, so a
  person never appears or vanishes mid-link: they fade over the link's last metres (1.5 m on foot, 4 m riding, never more
  than a quarter of the link). Nothing is remembered between frames.
- **The density** comes from the link's week:
  - the hour's share of its volume, on its rhythm, with the tide splitting the two ways;
  - the reading `movement`: its multipliers, its field and its pulses, or NO_READING when there is none;
  - the speed, by Tobler's rule on the grade;
  - the bell near a school (decision 4) and the scooter share (decision 5).

  It is worked out twice a minute, a tile a frame into copies that are shown together, so every tile follows one moment
  and no frame works out all of them (12 to 16 ms for N's 20 first tiles on the M1 Ultra). It is worked out at once
  when the layers are turned on, the clock jumps or the reading changes, and not at all while nothing is drawn.
- **Slots and textures.** A slot is one float, piece × 32 + j. Per tile there are two RGBA32F textures:
  - static, holding the streams, the pieces and the stretches (the link's shape, in metres from the tile's centre);
  - dynamic, holding each stream's density, slope, kind and lamp, and its pulse.

  `people-plan.ts`'s `Plan` doc gives the layout.
- **Strides.** Slots are laid out three times, at every place, every fourth and every sixteenth. The coarser places are
  the finer ones', so changing stride changes nothing on screen.
- **Cells.** Each tile's slots are kept in 4 × 4 cells, by where each piece lies. Each cell has its own bounds and picks
  its own stride by its nearest point: every place while someone in it may be over 3 px tall, then every fourth, then
  every sixteenth. A cell out of view is culled. Shadows are drawn for cells within three focus distances whose nearest
  person is at least 4 px tall (`SHADOW_PX`).
- **Figures** are drawn for the nearest places. Their number and reach go by the tier's quality, as the trees' nearest
  are, and they are chosen on the CPU whenever the eye moves a fiftieth of the radius. A piece is cut where its stretches
  meet and copied into the near textures in the map's frame. The marks leave out the places the figures draw, with a
  hashed band so the edge does not show.

## What I verified, and how

- **Tests** (`tests/people.test.ts`, 29):
  - the fixture's slots at every stride;
  - **no one more than 0.5 m off their link**: every place on the fixture at every stride, with everyone present, at five
    moments of the hour, no further across from the link's line than half its width and 0.5 m, and at the line's height
    to 1 cm;
  - the same on a made-up link of 400 vertices and 133 stretches, past the 64 the shader once stopped at;
  - every place covered once;
  - the hour wraps without a jump;
  - strides 4 and 16 draw exactly stride 1's places;
  - densities add up to each link-way's flow;
  - children only at the bell, scooters at the class's share;
  - children at a walking class's `children` share for the hour, between the hours, and none when the reading says
    school is out; until a model gives a share, children only near a school at the bell;
  - the class's share and basis taken from `movement.json`;
  - the validator passing the new optional sample and finding each of the six errors in the bad one;
  - the hash's 24-bit seeds;
  - a pulse's 300 people all leave along the one link from the station's node, at most 0.85 to a place, for at least
    90 s;
  - the figures stand where the marks they replace would, to the millimetre;
  - the cells hold every slot once, within their bounds;
  - no densities worked out while nothing is drawn, and the next shown only when every tile has them;
  - every triangle of the flow layer's ribbons face up, and each link with volume on the scale;
  - three.js's constants;
  - the layers offered only with `p` tiles;
  - each decision a one-line flag;
  - the panel's words for each basis; the unfolded lines for an estimate, with the band of volume it falls in; the three
    scooter bases' words; a crowd's words; and `crowdsOn`, which finds the crowds on a link at a moment.
- `npm run typecheck`, `npm test` (273 passed, 48 skipped) and `CITY=melbourne npm test` (279 passed, 42 skipped) pass.
- **The fixture tile draws** (A's 20 hand-made links): screenshots at 260 m and 900 m by day and at night, in headless
  Chrome on the GPU (ANGLE on Metal, M1 Ultra).
- **N's first tiles draw, with no one off their link.** I read all 40 (20 a city) with `readPTile`, planned each, set
  every place full, and put every place at stride 1 at two moments of the hour against its link: 609,205 places. None is
  further across than half the link's width; the worst is 2.8 cm inside the edge. Against the nearest point of the line
  in three dimensions, 516 places (0.08%) stand more than 1 cm above or below it, at most 0.28 m. The dozen worst in each
  city are at a bend in a short link that climbs, where a place set across from its own stretch lies nearer the next. The
  most stretches on any link is 26. A tile's plan takes 0.1 to 32 ms (52 ms for the first, before the JIT warms), and
  its texture 16 to 992 kB. The scratch script is not committed: the tiles are N's, in N's worktree, so the test of this
  stays the fixture's.
- **Both cities' central boxes draw on N's tiles**: Pitt Street Mall at 80 m, 260 m and 900 m, then the sheets.
- **Before N's tiles, both cities' central boxes drew on a stand-in network**: 55 tiles in Sydney (53,192 links) and
  56 in Melbourne (77,227 links). These are `p` tiles written by a scratch script (not committed) from the pinned
  cities' own OSM layers and ground:
  - footpaths inferred along both sides of every street;
  - riders along each carriageway's left edge;
  - mapped paths, cycleways, steps and malls as links of their own, cut at 120 m;
  - bridges' decks straight between their ends, tunnels left out;
  - volumes a crude default by kind and street class, five times as many within 1.5 km of the origin.

  They are clones of the pinned cities (Sydney acfe1dcf21, Melbourne b83ba1c6b2) with `p` tiles added; the pinned cities
  were only read. **This is not N's network and not data.** The Fitzroy sheet rests on it, and so did the cost until
  N's tiles came (the earlier figures are not given here).
- **The look was compared build against build** with a still wall clock and figures off. Marks and shadows from 4ab3138
  and from e209187 are the same people, in the same places and shapes, by day, at low sun and at night.
- **Pulses** were tested on the lattice only (the test above), with a hand-made reading and a hand-made station node. I
  did not see them on screen, since no reading `movement` and no station nodes exist yet.

## What I could not verify

- **N's full bake.** The first tiles are a box, and their weeks are placeholders (every link representative, from
  `DEFAULT_WEEK` by kind and land use). M's volumes will change how many places hold a person, but not how many slots
  there are, and the cost goes by the slots. A larger area adds tiles, which the cells cull and stride. Rerun the cost on
  the full bake before deploying; `npm test` will not. (Done on 8 December: "After wave 1", at the end.)
- **A real phone.** The phone figures are a phone's window (390 × 844 at 3×, the tier's own pixel ratio, mobile and touch)
  on the M1 Ultra's GPU, not a phone's GPU. A phone's GPU is slower at both the city and the people. Which one it is
  slower at, and so whether the share holds, only a phone can say. Checking needs the deployed page and a phone; the
  orchestrating session can ask her.
- **The reading `movement`** (L's) and **station nodes** (N's, see below): both absent. With no reading the page uses
  NO_READING (every multiplier one, no field, no pulses), as the contract says.
- **Children, scooters and the unfolded panel on real classes.** No `movement.json` exists yet, so they are shown on a
  sample of my own (under "The sheets"). The lamps on riders at night are seen there too, on N's tiles; on N's own
  placeholder weeks too few ride at night to see one.
- Whether the figures read as people is **hers to judge** from the sheets.

## Cost

Measured in headless Chrome on the GPU (ANGLE over Metal, M1 Ultra), by a scratch harness after the trees' (`ppair.mjs`,
not committed). The base build (94b3b05) and R's build each run in a page of their own, on the same tiles: clones of the
pinned cities with N's first `p` tiles. The pages take turns in blocks. Frames are drawn by hand in runs, each closed by
a `readPixels`, and the frame time is wall time over frames: the p10 of the runs is given, in ms. "On" is walking and
riding drawn; "off" is both layers off in the same page; "share" is (on − off) over on. "Base − base" is a second page
of the base build, which says how far two pages of one build differ.

- **Views**: near, 260 m over the centre; mid, 1,100 m; open, the whole box (4.3 km in Sydney, 5.2 km in Melbourne).
- **Windows**: a laptop's (1,440 × 900 at 2×) and a phone's (390 × 844 at 3×, mobile and touch), each tier at its own
  pixel ratio. The phone's window runs on the M1 Ultra's GPU, not a phone's (under "What I could not verify").
- **Tiers**: all four. Phones start at low or mini (`guessTier`).

The machine was shared with other sessions, among them N's bake at full CPU: the load average ran from 6 to 39. The
tables are the runs at the lowest load, on 2dca7c8 (61a1be0 changes only what is done with the layers off).

**Sydney, a laptop's window** (load 9 to 15)

| View | Tier | Base | On | Off | People (on − off) | Share | Off − base | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.76 | 2.82 | 2.77 | +0.04 | +2% | +0.02 | 133,256 | 6,468 |
| near | medium | 2.33 | 2.37 | 2.33 | +0.04 | +2% | +0.01 | 133,256 | 4,658 |
| near | low | 1.42 | 1.46 | 1.42 | +0.04 | +3% | -0.00 | 133,256 | 3,275 |
| near | mini | 1.05 | 1.09 | 1.06 | +0.03 | +3% | +0.01 | 131,414 | 1,548 |
| mid | high | 3.37 | 3.41 | 3.37 | +0.04 | +1% | +0.01 | 158,325 | 0 |
| mid | medium | 2.82 | 2.84 | 2.81 | +0.03 | +1% | -0.01 | 158,325 | 0 |
| mid | low | 1.79 | 1.84 | 1.79 | +0.04 | +2% | +0.00 | 158,325 | 0 |
| mid | mini | 1.27 | 1.32 | 1.28 | +0.04 | +3% | +0.01 | 140,542 | 0 |
| open | high | 4.07 | 3.94 | 3.91 | +0.03 | +1% | -0.16 | 167,255 | 0 |
| open | medium | 3.70 | 3.66 | 3.64 | +0.02 | +1% | -0.06 | 167,255 | 0 |
| open | low | 2.13 | 2.47 | 2.40 | +0.07 | +3% | +0.27 | 167,255 | 0 |
| open | mini | 1.21 | 1.32 | 1.33 | -0.01 | -1% | +0.13 | 50,377 | 0 |

**Melbourne, a phone's window, low and mini** (load 12 to 20)

| View | Tier | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|
| near | low | 1.16 | 1.25 | 1.22 | +0.02 | +2% | +0.06 | -0.02 | 99,748 | 2,585 |
| near | mini | 1.02 | 1.06 | 1.01 | +0.05 | +5% | -0.01 | +0.00 | 99,748 | 991 |
| mid | low | 1.17 | 1.23 | 1.34 | -0.10 | -8% | +0.17 | +0.04 | 116,824 | 0 |
| mid | mini | 1.23 | 1.23 | 1.21 | +0.02 | +1% | -0.02 | -0.03 | 116,824 | 0 |
| open | low | 1.27 | 1.34 | 1.37 | -0.03 | -2% | +0.10 | +0.05 | 116,824 | 0 |
| open | mini | 0.95 | 0.92 | 0.93 | -0.00 | -0% | -0.02 | +0.00 | 0 | 0 |

**Sydney, a phone's window, low and mini** (load 8 to 10)

| View | Tier | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|
| near | low | 0.93 | 0.98 | 0.96 | +0.02 | +2% | +0.03 | +0.01 | 133,256 | 3,275 |
| near | mini | 0.85 | 0.87 | 0.85 | +0.01 | +2% | +0.00 | +0.01 | 131,414 | 1,548 |
| mid | low | 1.04 | 1.11 | 1.24 | -0.13 | -12% | +0.20 | +0.05 | 143,347 | 0 |
| mid | mini | 0.89 | 0.92 | 0.97 | -0.05 | -6% | +0.09 | -0.01 | 129,893 | 0 |
| open | low | 1.03 | 1.09 | 1.06 | +0.03 | +2% | +0.03 | -0.01 | 138,823 | 0 |
| open | mini | 0.83 | 0.84 | 0.84 | -0.01 | -1% | +0.02 | +0.01 | 64,685 | 0 |

**The phone's window at high and medium**, run by run, the people's cost (on − off):

| City | Build | Load | near high | near medium | mid high | mid medium | open high | open medium | Base − base, most |
|---|---|---|---|---|---|---|---|---|---|
| Sydney | 7246222 | 7–17 | +0.04 (+1%) | +0.01 (+0%) | +0.15 (+4%) | +0.12 (+4%) | +0.24 (+7%) | +0.07 (+3%) | not run |
| Sydney | 7246222 (control) | 9–12 | +0.17 (+8%) | – | −0.03 (−1%) | – | +0.05 (+2%) | – | 0.16 |
| Sydney | 2dca7c8 | 20–33 | +0.30 (+11%) | −0.19 (−6%) | −1.26 (−25%) | +0.19 (+5%) | +0.08 (+3%) | +0.21 (+8%) | 0.36 |
| Melbourne | 7246222 | 12–21 | +0.23 (+9%) | +0.15 (+7%) | +0.21 (+7%) | +0.04 (+1%) | −0.10 (−3%) | +0.10 (+3%) | not run |
| Melbourne | 2dca7c8 | 30–34 | +0.09 (+4%) | +0.15 (+7%) | +0.04 (+2%) | +0.14 (+5%) | −0.45 (−14%) | +0.44 (+13%) | 0.17 |

**Melbourne in the laptop's window** ran only at load 22 to 39. At 22 to 27 (7246222) the people's cost was −0.10 to
+0.14 ms in every cell, at most 8% (near, mini). At 28 to 39 (2dca7c8) the cells ran from −1.52 to +0.04 ms, noise.

What this says:

- **In the laptop's window the people cost 0.02 to 0.07 ms, 1 to 3% of the frame**, at every view and tier (Sydney); in
  Melbourne at most 8%.
- **In the phone's window at low and mini, where phones start, at most 0.05 ms, 5%**, in both cities.
- **In the phone's window at high, the near view is at the edge**: 1, 8, 11, 9 and 4% across five runs, 0.04 to 0.30 ms.
  It is the one view with figures up close (6,468 in Sydney, 6,771 in Melbourne); I did not measure how much of the cost
  is theirs. If a real phone at high shows more, `cap` in `people.ts` (6,000 × the tier's quality) is the line to lower.
  In the runs at load under 21 every other cell is within a tenth but one: Sydney's near view at low, 14.8% (0.31 ms)
  in one run, which two reruns put at −0.7% and +2%. The other cells over a tenth (13% and over) are all in runs at
  load 20 to 34, where two pages of the base build differ by up to 0.36 ms.
- **With the layers off the frame is the base's, to within the noise.** In the laptop's window off − base was within
  ±0.07 ms at the near and mid views in every run at low load, as two pages of the base build are. In the phone's it
  reached +0.20 ms (mid, low), in cells where off was slower than on, which puts the noise in off itself. In the open
  view it has run from −0.16 to +0.35 ms between runs, with no steady sign. Draw calls are the base's. Triangles are
  too, or differ by under 0.25%, either way from run to run, which I take to be the city's own tiles. Since 61a1be0 nothing is worked out and the people's group is hidden whole while the
  layers are off, so a frame's CPU time is the base's at the near view (0.9 ms against 0.9) and within 0.1 to 0.2 ms
  at mid and open.
- **Twice a minute** the next densities are worked out, a tile a frame (2dca7c8). Before, all 20 tiles' took one frame:
  12 to 16 ms on the M1 Ultra.
- **On the card**, the people take 17 MB in Sydney with 19 of N's tiles loaded (Pitt Street Mall at 900 m): textures of
  16 to 992 kB a tile, and the slots.
- **The flow layer**, measured alone on 70a64bb (walking and riding off, the ribbons on against off, the same harness,
  Sydney, high and low, load 6 to 9), costs −0.05 to +0.06 ms, at most 3%, in both windows. In the phone's window at
  the near view it adds 69,000 triangles and 5 draw calls. Before 70a64bb it drew nothing, so no earlier figure
  covers it.
- **The earlier stand-in network**, measured on c3afb25 in Sydney's laptop window, gave shares of up to 9% (near, mini).
  Its numbers are left out, since N's tiles replace it.

## The sheets

`docs/active-travel/sheets/index.html` holds the five scenes, each beside a photograph of the place from Wikimedia
Commons (shown from Commons, with its author, licence and page). Each scene is drawn by day, at dusk and at night, from
260 m, 900 m and 3 km, at half size, then a third of each 260 m view at full size where its people are. The flow layer
follows. The sheets in this folder are small (JPEG at 72), to keep them near 2 MB in all (2.1 MB with the sample's three). Full-size grids are in the
orchestrating session's notes folder under `sheets-R/`. Every shot is the laptop's window (1,440 × 900 at 2×) at high,
in headless Chrome on the GPU, with the clock set to the scene's moment and the labels off.

| Scene | City, place | Day, dusk, night | Network |
|---|---|---|---|
| A mall at lunchtime | Sydney, Pitt Street Mall | weekday 12:45, 20:15, 22:30 | N's first tiles |
| A foreshore path on a Sunday morning | Sydney, Farm Cove | Sunday 9:00, 20:15, 22:30 | N's first tiles |
| A suburban street | Melbourne, Fitzroy | weekday 17:30, 20:54, 23:00 | N's full bake (since 8 December; my stand-in before) |
| A station at the evening peak | Melbourne, Flinders Street | weekday 17:45, 20:54, 23:00 | N's first tiles |
| A bridge with riders | Melbourne, Princes Bridge | weekday 8:15, 20:54, 23:00 | N's first tiles |

What the sheets show, and what they do not:

- **How many people stand where is not the model's yet.** N's first weeks are placeholders, a default by kind and land
  use. They fall away after the evening peak: in Melbourne the mean density over every stream is 0.16 at 17:45, 0.03 at
  20:54 and 0.014 at 23:00, so dusk and night are thin in every scene. Farm Cove is sparse on a Sunday morning for the
  same reason.
- **Princes Bridge stands empty.** Its footpaths and cycleways carry about a hundred people a day in N's placeholder
  weeks: one place every 272 m on the footpath, on a link of 115 m, so fewer than one person is on the bridge at a time.
  I checked this in the page and not by eye. The bridge's six streams are planned, their pieces are chosen for figures up
  close, and their density at 8:15 is 0.25 to 0.26. Even with every stream forced to 0.3, no one is on the bridge, as
  the gap says. The riders the scene was chosen for are not there; with M's volumes they should be. Its strip shows
  Southbank instead.
- **No crowd leaves Flinders Street.** Pulses need the station's nodes, which no tile has yet ("For N").
- **The mall's crowd keeps to a 5 m band**, the width N gives its link ("For N").
- **The flow layer drew nothing until 70a64bb.** I found this on these sheets. Every ribbon was wound clockwise seen from
  above, so three.js culled them all as back faces. Nothing failed: the meshes were built and coloured, and every test
  passed. A test now holds every triangle of a tile's ribbons face up, and fails on the old winding. The sheet's flow
  grid is from after the fix. Its cost is under "Cost".
- **Two things in the shots are the city's, not R's.** These are the dashes under the Yarra's surface below Princes
  Bridge, and the blue path-shaped bands across Federation Square and Fitzroy's streets at dusk and night. Both are still
  there with the three layers off from the page's load.
- **The sheets' tooling** (`compose.py`, `index.py`, the shot lists) is in my scratchpad, not committed, like the cost
  harness.

**The sample section** shows what her answers add, which no model can show yet. It is drawn from a `movement.json` of my
own, invented and marked as a sample on the sheet: five classes (a walking class near schools with a `children` share at
the bell, a plain walking class, and three riding classes with a scooter share of each basis), a fit with made-up bands,
and one source named "a sample model invented for these sheets, not data". It sits on a clone of N's first Melbourne
tiles in my scratchpad, with walking links within 300 m of a school raised to at least 20,000 people a day and cycleways
and bicycle lanes to at least 8,000. Nothing of the sample is committed but the three pictures.

- **Children** (`sample-children.jpg`): the footpath by South Melbourne Primary School at 8:30 on a Tuesday and a Saturday.
  On the Tuesday about 0.38 of its walkers are drawn smaller; on the Saturday none, and fewer walk. Nothing forced.
- **Scooters** (`sample-scooters.jpg`): a Southbank cycleway at 8:15 and 22:00. Forced for the look, and the sheet says
  so: half of each riding stream within 250 m on scooters (the sample's share there is 4%, too few to see), and at 22:00
  every riding stream's density held at 0.9. Riders carry their lamps at night.
- **The panel unfolded** (`sample-panels.jpg`): a cycleway (observed scooters), a shared path (estimated), a street
  (representative) and the school's footpath, each with "How this is known" open.

## Viveka's decisions: the lines

She answered on 7 December: 2 and 3 as proposed; 4, 5, 6 and 11 as under "Her answers, as built". Each is still one line,
so a later change of mind is one edit. The test "keep each of Viveka's open decisions to one line" holds them.

- **2, what a visitor sees first**: `web/src/live/layers.ts`, the `walking` and `riding` lines (`on: true`, and their
  `name`), and `active-flow` (`on: false`).
- **3, one mark for several**: `web/src/engine/people-plan.ts` `GROUP = true` (`false` lets people thin out and vanish with
  distance instead) and `GROUPS = [1, 4, 16]`. The drawer's line, `LAYER_HINT` in `people.ts`, follows `GROUP`.
- **4, children at the bell**: `people-plan.ts` `CHILDREN = true`.
- **5, scooters**: `people-plan.ts` `SCOOTERS = true` (`false` draws every rider on a bicycle).
- **11, words where nothing is counted**: `people-plan.ts` `NUMBERS_EVERYWHERE = false` (`true` gives the number and its
  range everywhere).

## Her answers, as built

- **4, children at the bell.** A walking class may carry `children`, 24 shares of a school day. The page draws that share
  of the class's walkers smaller, interpolated between the hours, and none on a day the reading says `school: false`
  (or, with no reading, a day that is not a weekday). A class without the share keeps the stand-in: near a school, at the
  bell (`childShare` in `people-plan.ts`). The panel does not mention children; a line could, if she wants one.
- **5, scooters in both cities.** A riding class's `scooter` share comes with `scooterBasis`, and the panel says which
  (words under "What a visitor sees"), on a tap on the link or on a rider on it, since a tap on anyone selects their link.
- **6, crowds.** A crowd off a train is the pulse L sends; the page draws it on the links leaving the station's nodes
  and, while it is on a link, the panel adds "A crowd here now: <the pulse's why>." Since her verdict of 8 December
  the line carries no disclaimer, so the `why` must say what the crowd is. The contract has no pulse for an event, so
  the page can only say what a pulse's `why` says (see "For L").
- **11, a word and no number where nothing is counted.** An estimated link says busy, steady or quiet. "How this is
  known" unfolds three things. She asked for four; the fourth, "No count has checked this one.", went by her verdict of
  8 December:
  1. the model's figure with its range: "The model gives 780 to 1,600 people an hour riding on a weekday at 8:15 am,
     and about 8,200 across an average weekday." (the hour's range a factor of √2 each side; the day to two significant
     places);
  2. what it rests on: "the homes, jobs, shops and stations within reach, and how the network leads people past this
     cycleway (<source's name>)";
  3. the model's record at counted streets in that band of volume, from `movement.json`'s `fit`: "At 5 of 7 counted
     streets carrying 500 to 100,000 people a day, kept out of its fit, the model came within a factor of two." With no
     `fit` for the mode: "The model is not yet tested against counts of people riding."

  The unfolding is a button in the panel (`aria-expanded`), "How this is known" and "Less", shown only where there is
  something to unfold. A representative link has no figure to unfold, and says that it follows a default. The panel's
  "at 8:15 am" is the drawing's moment (a still's, on the sheets), not the wall clock's.

## For the other workstreams

- **N (the network).**
  - The page reads N's tiles through A's `readPTile` and nothing else of N's.
  - Two things are needed beyond the tile. First, **station nodes for pulses**: S's `stations.json` is 1.45 to 2 MB and
    its `nodes` are empty. I propose the bake write `city/stations.json`, `[{ id, nodes: number[] }]`, nothing else, named
    in `meta.json` as `stations` (`StationNodes` in `people.ts`; `CityMeta.stations` in `tiles.ts`). Until then no pulse
    draws. Second, **`movement.json` beside the tiles**, named by `meta.json`'s `movement` (`true` for that name).
  - Links up to 500 m are fine: a piece covers a stream's whole link, cut into pieces of at most 32 slots, and the shader
    finds the stretch by halving (up to 4,096 stretches a link; N's first tiles have at most 26).
  - Each link's `d[4]` width decides where across it people keep, and how wide its ribbon is. With no width, the kind's
    default in `WIDTH` (`people-plan.ts`) is used. Pitt Street Mall's link (1953383123) is 5 m wide in N's tiles, so its
    crowd keeps to a band 5 m wide down the middle of a mall about three times that. If the bake can give a mall the
    width between its shopfronts, the crowd will fill it.
  - Heights at sharp bends: see "What I verified". It is the line's own height that people stand at; if a link's
    vertices sit on the ground, so do they, to within 0.28 m at the worst bend.
- **M (the model).** The page uses a link's week as the contract gives it: volume, class, tide, basis, source. It also
  uses the rhythms from `movement.json`, falling back to `parameters.json`'s defaults. A riding class's `scooter` share
  and `scooterBasis` draw scooters and word them (decision 5); a walking class's `children` draws children (decision 4).
  The panel reads `fit` and a source's `name`. **I read a fit band's `under` as people a day on an average weekday**, the
  same unit as a link's volume, and match a link to the first band whose `under` is above its day; if M means something
  else, `fitWords` in `people-plan.ts` is the one place to change. Nothing else of M's is read.
- **L (the present hour).**
  - The page reads `clock.env('movement')` every frame and applies its multipliers, field and pulses.
  - A pulse's `n` should be people reaching the street: for Melbourne, apply S's `streetShare` (Flinders Street 0.41)
    before sending it, since the page does not.
  - A pulse whose station has no nodes is ignored.
  - The page shares a pulse's people equally between the links that leave the station's nodes, and between the streams
    on each.
  - It spreads a crowd over more than 90 s when 90 s cannot hold it at 0.85 a place.
  - **The panel quotes a pulse's `why`** while its crowd is on a link: "A crowd here now: <why>." No disclaimer
    follows it (her rules for the site's words), so word `why` for a visitor and let it say what the crowd is ("a train
    from Frankston, fuller than usual"). The contract has no pulse for an event; if L sends one at a station for a game
    or a concert, its `why` should name the fixture and say it is simulated from the ground's capacity (decision 6), in
    those few words.
- **S (stations).** As for N: the page needs only each station's id and its nodes, small, in a file of its own.
- **A (groundwork).** A's note asked the drawing workstream to fill `where` on the three layers. I took `where: []` out
  and offer the layers from `meta.json` instead (`people-layers.ts`): a city gains people when its bake writes `p` tiles,
  with no edit to the layers. This changed two lines of A's test. For her answers I added `children` and
  `scooterBasis` to `shapes.ts` and the movement part of `validate.ts`, and two samples (under "The files").
- **C (counts).** Nothing of C's part of `shapes.ts` or `validate.ts` was touched.

## Choices the plan left to R

- **Marks or ribbons.** The plan asked R to measure both and keep one. One piece now covers a stream's whole link, so a
  ribbon a piece would draw as many primitives as the marks do, and could not become a figure in place as simply. I kept
  instanced marks without building ribbons.
- **Points.** I drew marks and shadows as one point a place instead of a quad, to work out the lattice once a place
  instead of four times. On ANGLE over Metal it cost 2.3 ms a frame against 0.13 for the quads, whatever the points'
  size, so I reverted it (c543ec5).
- **Shadows under small people.** A shadow under a person under 4 px tall is no longer drawn (it faded out from 3 px to
  1.2 px before). It barely showed, and it cost as much as one that does.

## After wave 1 (8 December 2026)

The orchestrating session merged R into the plan branch (0497710) and set three short things under "After wave 1" in the
plan, with a question. I brought this branch up to the plan branch first (b9c26e4, a fast-forward) and read "Amendments
from wave 1". Later the same night the plan branch took Viveka's verdict on the panels' words; I merged it again
(378c784, in f4050b5) before touching the words, and read "The site's words" under the amendments. Nothing is pushed,
merged or deployed.

| Commit | What |
|---|---|
| 0930035 | the Sources panel reads a source's `note`, folded and unfolded; the server's stand-in for it gone |
| c867ac5 | Fitzroy's sheet on N's full bake of Melbourne; no one drawn on a link in a tunnel |
| 2f1e389 | the cost on the full bake, and this section |
| f4050b5 | the plan branch merged again (378c784): her words for the panels (4c86fa5) and for a counter's standing (7e2a38a) |
| 6fec370 | the panel's lines quoted as they now read, here and in the sheets' note |
| 07f5c3b | a counter that counts keeps its mark over one shown as its usual (`World.put`, through `Cells`) |
| (this commit) | how many of Melbourne's counters have no mark, and how a visitor reaches them |

`npm test` gives 355 passed and 68 skipped (`people.test.ts` now 30, `sources-note.test.ts` 5); with `CITY=melbourne`,
402 passed and 42 skipped. The typecheck is clean. The same after the second merge (f4050b5).

### The Sources panel and a source's note

- **Folded**, a source whose data is impaired or missing while it answers carries the word "impaired" (or "missing",
  when the note begins so) beside its age, and its dot becomes an amber ring. An error is a red dot, ok a green one, a
  stale source an amber dot, so a visitor can tell the three apart by shape and word as well as colour. Such a row sorts
  after the failing ones and before ok, and the panel's first line counts it: "37 live (1 with data impaired or
  missing), 0 failing, …".
- **Unfolded**, Status gives the state, any error, then the note: "ok. Impaired since 2 pm on 18 November: the hour from
  10 pm held 9% of the usual count. Each line shows its usual for the hour until three hours running reach 40% of it."
  (Q's words as reworded under her rules in 7e2a38a; when I ran it they still ended "too little to be true. Each line
  shows …"). A source that fails while a note stands
  reads "stale: fetch failed. Impaired since …", since the runtime keeps the last note.
- `healthWords` in `web/src/ui/sources.ts` (new) writes both; `app.ts` and `style.css` gain a few words each.
- **Q's stand-in is gone.** `sourceHealth` in `server/src/main.ts`, which put the note in `error` for a page that did not
  know it, is removed with its import, and `/api/sources` gives the health as it is (`health: h ?? null`). `error`
  means an error again.
- **Tests**: `tests/sources-note.test.ts`, five: a health with a note, folded and unfolded; "missing"; no note and an
  error as before; an error with a note; and the server no longer putting the note in `error`.
- **Against the real thing**: `CITY=melbourne PORT=8813 npm start` in this worktree, at 23:58 on 7 December, run for a
  few minutes and stopped. `/api/sources` gave the City of Melbourne's count lines (`com-transport-activity-counts`) as
  state ok, no error, and the note above. The page, in headless Chrome against that server, showed the row folded as
  "impaired · 48s" with the ring, first in the list after nothing failing, and unfolded as above.
- **Not mine to change**: Q's hand-over (`handoff-quality.md`, its lines on `sourceHealth` and "ok: Impaired since …")
  and the plan's line under the quality work still describe the stand-in and its wording. The panel now reads
  "ok. Impaired since …", with a full stop where the stand-in had a colon.

### The panel's words, by her verdict of 8 December

Viveka's verdict on the sheets' panels changed their words (4c86fa5, by another session, merged into the plan branch
in 48f92a0 with 0930035 and c867ac5). Her rules, under "The site's words" in the plan, bind every string a visitor
reads: a thing is said once, with no disclaimer after it; no "no X has Y" and no "nothing does X"; no needless "own";
"Simulated" alone at the panel's foot. So the estimate's line ends at "Estimated by the model."; "How this is known"
unfolds three things, not four, without "No count has checked this one."; the scooters' lines lose "not counted here"
and "nothing counts scooters here"; a default reads "Not yet modelled: …"; a crowd reads "A crowd here now: <why>.",
so the pulse's `why` must say what the crowd is. I have quoted the lines as they now read under "What a visitor sees",
"Her answers, as built" and "For L", and in the sample's note in `sheets/index.html`. The sample panels on the sheets
were shot before the verdict and still show the old words; the next sheets will be made from the new ones.

My other strings a visitor reads hold to the rules as they stand: the Sources panel's "impaired" or "missing", its
"ok. <note>" and its "37 live (1 with data impaired or missing), …"; the drawer's "Far off, a mark stands for 4
people; farther, for 16."; the layers' names; "Nobody is drawn here." and "No longer drawn.". Q's note for the City of
Melbourne's count lines, which the Sources panel shows, was reworded under the rules in 7e2a38a; the panel shows it as
it comes.

### Fitzroy on N's full bake

- **The clones**: N's full bakes, copied with `cp -cR` at 00:00 on 8 December, before any rebake for the malls:
  Melbourne `v` d869a81180 (3,769 `p` tiles), Sydney `v` cc98eb8ec4 (4,364). Neither yet names `stations` or
  `movement` in `meta.json`.
- **The sheet** (`suburb-grid.jpg`, `suburb-near.jpg`; full size in the notes folder) replaces the stand-in's, with its
  note in `sheets/index.html`. Its strip is now the right of the middle row, a park, where the one person by day is.
- **Fitzroy is nearly empty, and that is the placeholder weeks, not the drawing.** I checked in the page, as for
  Princes Bridge. Within 300 m of the view's centre lie 4,588 walking streams and 552 riding. Their median link carries
  99 people a day (from 10 to 3,042), so the lattice puts one place every 295 m at the busiest hour. With every place
  in the 300 m forced full, 624 people would stand there, most of them on the few busy streets; a footpath of 87 m holds
  less than one person even then. The footpaths lie within 6 cm of the ground. A shot along one mapped footpath, forced
  full, with and without the figures up close, shows it as empty as the gap says. With M's volumes it should fill.

### No one on a link in a tunnel

The amendments from wave 1 put a link in a tunnel at the height of the ground above it, carrying the tunnel bit, and
say the page draws no one on it. The plan made streams of such links, so people would have walked on the ground over a
tunnel. Now the plan makes no stream of a link with the tunnel bit, and the flow layer and the click pass it by
(`people-plan.ts`, `people.ts`). A test sets the bit on a third of the fixture's links and finds none of them planned.

### The cost on the full bake

Measured as under "Cost": the same harness, windows, views and tiers, now on clones of N's full bakes (the `v`s above),
three blocks a run. The base build is 3e26add, the plan branch just before R's merge; the people's build is c867ac5. Two
columns are new: the load average when the row ran, and the draw calls the people add (on − off). The machine was
shared again: N's bake, Spotlight indexing the 1.2 GB clones, another session's jobs. I waited for the load to fall
under 10 before each window and reran the ones that ran high. Each table is the run at the lowest load.

**Sydney, a laptop's window** (load 4 to 5)

| View | Tier | Load | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Draw calls added | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 5 | 2.81 | 2.85 | 2.82 | +0.04 | +1% | +0.00 | -0.01 | 27 | 130,434 | 6,538 |
| near | medium | 5 | 2.36 | 2.40 | 2.35 | +0.05 | +2% | -0.00 | -0.02 | 27 | 130,434 | 4,718 |
| near | low | 5 | 1.46 | 1.52 | 1.46 | +0.06 | +4% | +0.00 | +0.01 | 28 | 130,434 | 3,215 |
| near | mini | 5 | 1.05 | 1.11 | 1.06 | +0.06 | +5% | +0.00 | +0.00 | 28 | 128,542 | 1,336 |
| mid | high | 4 | 3.44 | 3.47 | 3.43 | +0.04 | +1% | -0.01 | -0.02 | 70 | 216,902 | 0 |
| mid | medium | 5 | 2.85 | 2.87 | 2.86 | +0.02 | +1% | +0.01 | -0.02 | 67 | 216,902 | 0 |
| mid | low | 5 | 1.81 | 1.86 | 1.82 | +0.05 | +3% | +0.00 | +0.00 | 59 | 216,902 | 0 |
| mid | mini | 4 | 1.29 | 1.33 | 1.29 | +0.04 | +3% | +0.00 | +0.01 | 46 | 149,122 | 0 |
| open | high | 4 | 3.98 | 4.01 | 3.98 | +0.03 | +1% | -0.01 | -0.00 | 70 | 218,604 | 0 |
| open | medium | 4 | 3.42 | 3.45 | 3.40 | +0.04 | +1% | -0.01 | -0.00 | 27 | 218,604 | 0 |
| open | low | 4 | 1.95 | 2.00 | 1.97 | +0.03 | +2% | +0.02 | +0.02 | 6 | 218,604 | 0 |
| open | mini | 4 | 1.22 | 1.23 | 1.22 | +0.01 | +1% | -0.00 | -0.01 | 3 | 80,840 | 0 |

**Sydney, a phone's window** (load 13 to 21)

| View | Tier | Load | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Draw calls added | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 20 | 1.67 | 1.91 | 1.79 | +0.12 | +6% | +0.12 | +0.04 | 21 | 130,434 | 6,538 |
| near | medium | 20 | 2.03 | 2.21 | 1.96 | +0.25 | +11% | -0.06 | -0.03 | 21 | 130,434 | 4,718 |
| near | low | 19 | 1.13 | 1.12 | 1.05 | +0.07 | +6% | -0.08 | -0.01 | 21 | 130,434 | 3,215 |
| near | mini | 18 | 1.01 | 1.00 | 0.98 | +0.02 | +2% | -0.04 | -0.04 | 21 | 128,542 | 1,336 |
| mid | high | 19 | 2.51 | 2.22 | 2.16 | +0.06 | +3% | -0.35 | -0.11 | 40 | 199,125 | 0 |
| mid | medium | 19 | 2.27 | 2.84 | 2.36 | +0.48 | +17% | +0.10 | -0.01 | 40 | 199,125 | 0 |
| mid | low | 18 | 1.13 | 1.27 | 1.23 | +0.04 | +3% | +0.10 | +0.00 | 37 | 199,125 | 0 |
| mid | mini | 16 | 1.05 | 1.06 | 1.09 | -0.03 | -3% | +0.05 | -0.01 | 36 | 146,307 | 0 |
| open | high | 13 | 2.82 | 2.39 | 2.67 | -0.29 | -12% | -0.15 | +0.07 | 42 | 201,784 | 0 |
| open | medium | 16 | 2.74 | 2.94 | 2.69 | +0.25 | +9% | -0.05 | -0.03 | 22 | 201,784 | 0 |
| open | low | 20 | 1.38 | 1.81 | 1.64 | +0.16 | +9% | +0.26 | +0.11 | 4 | 201,784 | 0 |
| open | mini | 21 | 1.02 | 1.14 | 1.11 | +0.02 | +2% | +0.09 | -0.04 | 2 | 80,840 | 0 |

**Melbourne, a laptop's window** (load 13 to 58)

| View | Tier | Load | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Draw calls added | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 13 | 2.92 | 2.95 | 2.92 | +0.03 | +1% | +0.00 | +0.00 | 30 | 221,384 | 6,790 |
| near | medium | 14 | 2.44 | 2.47 | 2.44 | +0.03 | +1% | +0.00 | +0.01 | 30 | 221,384 | 4,896 |
| near | low | 14 | 1.53 | 1.58 | 1.57 | +0.01 | +1% | +0.04 | -0.01 | 31 | 221,384 | 2,563 |
| near | mini | 15 | 1.12 | 1.11 | 1.11 | +0.01 | +1% | -0.01 | -0.01 | 30 | 144,342 | 997 |
| mid | high | 15 | 4.72 | 3.68 | 5.15 | -1.47 | -40% | +0.43 | +0.03 | 80 | 365,013 | 0 |
| mid | medium | 21 | 5.67 | 5.95 | 6.23 | -0.28 | -5% | +0.56 | +0.34 | 72 | 365,013 | 0 |
| mid | low | 41 | 8.38 | 8.64 | 9.62 | -0.99 | -11% | +1.25 | +0.66 | 66 | 235,775 | 0 |
| mid | mini | 58 | 5.00 | 4.53 | 4.18 | +0.35 | +8% | -0.82 | -0.25 | 56 | 153,905 | 0 |
| open | high | 45 | 9.38 | 8.10 | 8.78 | -0.68 | -8% | -0.60 | -0.06 | 83 | 242,488 | 0 |
| open | medium | 36 | 6.75 | 6.56 | 6.42 | +0.14 | +2% | -0.33 | -0.11 | 33 | 242,488 | 0 |
| open | low | 33 | 3.43 | 3.34 | 3.39 | -0.05 | -2% | -0.04 | -0.05 | 0 | 124,202 | 0 |
| open | mini | 29 | 1.98 | 2.12 | 2.11 | +0.01 | +0% | +0.14 | +0.13 | 0 | 0 | 0 |

**Melbourne, a phone's window** (load 7 to 19)

| View | Tier | Load | Base | On | Off | People (on − off) | Share | Off − base | Base − base | Draw calls added | Slots | Figures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 7 | 1.50 | 1.60 | 1.50 | +0.10 | +6% | +0.00 | +0.01 | 24 | 209,675 | 6,790 |
| near | medium | 7 | 1.35 | 1.46 | 1.36 | +0.10 | +7% | +0.02 | +0.02 | 24 | 209,675 | 4,896 |
| near | low | 7 | 1.09 | 1.08 | 1.09 | -0.01 | -1% | +0.00 | -0.00 | 24 | 209,675 | 2,563 |
| near | mini | 10 | 0.96 | 0.99 | 0.99 | +0.01 | +1% | +0.03 | +0.01 | 24 | 144,342 | 997 |
| mid | high | 11 | 1.66 | 1.89 | 1.67 | +0.22 | +12% | +0.02 | +0.00 | 44 | 292,503 | 0 |
| mid | medium | 10 | 1.57 | 1.62 | 1.58 | +0.04 | +2% | +0.01 | +0.01 | 44 | 292,503 | 0 |
| mid | low | 11 | 1.10 | 1.10 | 1.10 | +0.00 | +0% | +0.00 | -0.02 | 40 | 281,511 | 0 |
| mid | mini | 14 | 0.98 | 1.02 | 0.99 | +0.04 | +4% | +0.01 | +0.03 | 38 | 146,353 | 0 |
| open | high | 15 | 2.22 | 2.29 | 2.24 | +0.05 | +2% | +0.02 | +0.01 | 27 | 186,452 | 0 |
| open | medium | 14 | 2.12 | 2.15 | 2.20 | -0.06 | -3% | +0.09 | +0.04 | 4 | 186,452 | 0 |
| open | low | 16 | 1.27 | 1.25 | 1.25 | +0.00 | +0% | -0.02 | -0.02 | 0 | 186,452 | 0 |
| open | mini | 19 | 1.05 | 1.00 | 1.00 | +0.01 | +1% | -0.05 | -0.06 | 0 | 0 | 0 |

**The phone's window at high and medium**, run by run, the people's cost (on − off):

| City | Run | Load | near high | near medium | mid high | mid medium | open high | open medium | Base − base, most |
|---|---|---|---|---|---|---|---|---|---|
| Sydney | 1 | 5–195 | +0.20 (+13%) | +0.03 (+2%) | −1.66 (−63%) | +0.06 (+2%) | +0.03 (+2%) | −0.01 (−1%) | 0.40 |
| Sydney | 2 (above) | 13–21 | +0.12 (+6%) | +0.25 (+11%) | +0.06 (+3%) | +0.48 (+17%) | −0.29 (−12%) | +0.25 (+9%) | 0.11 |
| Sydney | 3 | 24–28 | +0.18 (+8%) | +0.21 (+8%) | −0.03 (−1%) | +0.38 (+13%) | −0.04 (−1%) | +0.26 (+8%) | 0.16 |
| Melbourne | 1 | 25–39 | +0.25 (+10%) | +0.15 (+6%) | −0.02 (−1%) | +0.36 (+12%) | −0.69 (−24%) | −0.03 (−1%) | 0.24 |
| Melbourne | 2 (above) | 7–19 | +0.10 (+6%) | +0.10 (+7%) | +0.22 (+12%) | +0.04 (+2%) | +0.05 (+2%) | −0.06 (−3%) | 0.06 |

What this says:

- **In the laptop's window the people cost 0.01 to 0.06 ms, 1 to 5% of the frame**, at every view and tier in Sydney,
  at load 4 to 5, the quietest runs yet. That is what they cost on N's first tiles. In Melbourne the near view is 1% at
  every tier. Melbourne's mid and open views never ran clean, in three runs at load 11 to 58. At mid and high, on was
  faster than off and faster than the base in all three, by 1.3 to 4.5 ms. Something else moved those frames; I did
  not find what.
- **In the phone's window, the near view at high and medium costs 0.10 to 0.25 ms, 6 to 13%, in every run.** On N's
  first tiles it was 1 to 11%. It is still the one view with figures up close (6,538 in Sydney, 6,790 in Melbourne).
- **The mid view at medium cost 0.36 to 0.48 ms, 12 to 17%, in three runs of five**, and 0.04 to 0.06 in the other
  two. The open view at medium cost 0.25 ms (8 and 9%) in two of Sydney's three runs.
- **At low and mini, where phones start, the runs at load 7 to 21 give at most 0.07 ms, 6%**, but for Sydney's open
  view at low, 0.16 ms (9%), where off − base was +0.26. The runs at load 24 to 39 give 11 to 22% at the mid view
  (0.25 to 0.48 ms), more than two pages of the base build differ there (0.16 and 0.24). So the cost under load is
  not all noise.
- **Where it comes from**, as far as I can tell: the far tiles' cells. A cell is a mesh of its own, for each layer,
  marks and shadows; a tile is drawn whole only when all its cells draw the same stride. At the mid view the people add
  36 to 44 draw calls in the phone's window and 46 to 80 in the laptop's, against 21 to 31 at the near view. The
  time `frame()` takes on the main thread rises with them: 0.1 to 0.5 ms at mid, 0.0 to 0.2 at near (on − off, the
  mean). In the laptop's window the GPU's larger work hides that time; in the phone's, with a third to a half of the
  pixels, the frame waits on it. A busy CPU makes it longer, which is what the runs under load show. I did not separate the draw
  calls from the rest of `People.update`. The full bake has more slots in view at mid: 199,000 to 217,000 in Sydney
  against 143,000 to 158,000 on N's first tiles, and 281,000 to 365,000 in Melbourne against 117,000.
- **What a phone may need**: draw a far tile's cells as a few meshes rather than one each; or let a far tile draw
  whole at a coarser stride sooner; or lower `cap`. I have done none of these. The phone's window runs on the M1
  Ultra, whose CPU is faster than a phone's, so these figures may flatter a phone at the mid view. A real phone should
  say whether the change is needed before a deploy.
- **With the layers off the frame is the base's**, where the run was quiet: off − base within ±0.02 ms in Sydney's
  laptop window, ±0.09 in Melbourne's phone window.

### Playback and the light preview

The orchestrating session's question: the time panel's light preview moves the sun and not the people; does playback
move `clock.now()`, and the people with it?

- **The light preview moves only the light, the people's included.** It sets `clock.lightOffset`; the sun, the sky and
  `uHour` follow `clock.lightTime()`. The people's numbers follow `clock.now()`, which the preview does not touch, so a
  lunchtime crowd stays a lunchtime crowd under a preview of midnight. Their light does follow the preview: shadows,
  night shading, the street lamps' light and the riders' own lamps read the scene's (`uSunDir`, `uNight`, `uLamps`). The season and weather preview
  changes nothing of them either: rain previewed does not thin the crowd, since the people's weather comes from L's
  reading, not the preview. That matches the panel's own words, "Preview: lighting only. Vehicles and events stay live."
- **Playback moves `clock.now()`, and the people's numbers with it.** `clock.seek` leaves live, and `now()` returns the
  playback time, which runs at 1×, 10× (the default) or 60×. The page hands the people `clock.now()` (`people.now` in
  `main.ts`), so their hour, kind of day and school day are the playback's, and their reading is `clock.env('movement')`,
  which in playback is the server's past env at that time (`api/history/context`), if the server keeps L's reading
  there; else none, and every multiplier one.
- **Their pace does not follow it.** The lattice slides by the wall clock (`uPT` from `live.now()`), so people walk at
  their own speed while the vehicles run at 10× or 60×. I take this to be right: people at 60× would scurry, and they
  are not observed, so there is nothing to replay; their numbers are what playback has to show.
- **A cost in playback, not yet mended.** The page rewrites every tile's densities at once when the clock "jumps": when
  the clock has moved more than 120 s further than the wall since the last write. Playback at 10× crosses that every
  13 s of wall time, at 60× every 2 s, so the work meant to be spread a tile a frame lands in one frame each time (12 to
  16 ms for 20 tiles on the M1 Ultra, more for the full bake, where 15 to 36 tiles were near in the Fitzroy shots, and more on a phone): a stutter
  every 2 s at 60×. The fix is small and mine: call it a jump only when one frame's clock step is out of line with the
  wall's (a seek), and start the next copies when the clock, not only the wall, has moved 30 s. I have not made it,
  since it was not asked; it waits on a word.

### A counter that counts keeps its mark

An independent review of the page's diff, for the orchestrating session, found one thing in the live layer, and I mended
it in 07f5c3b, a commit of its own. `World.put` (`web/src/live/world.ts`) draws one mark to a layer in each 6 m cell and
drops the rest. Melbourne's "Walking and riding counters" now hold the City's pedestrian counters, its count lines (several
to a site, all shown as their usual while the feed is impaired) and Casey's counters. So a line shown as its usual could
take a cell from a pedestrian counter that was counting, whichever came first.

- **The rule**: in a cell, a sensor whose basis is observed takes its layer's mark from one that is not, at the same
  place in the cell's stack. Among equals the first keeps it, as before. The selected mark is drawn whatever holds the
  cell, and one that counts is drawn beside it. Events never take a mark.
- **The change**: the decision moves into `Cells` (`web/src/live/cells.ts`, new, 20 lines) so that it can be tested.
  `world.ts` changes in two places: the import (line 9) and `put` (lines 42 and 43).
- **Sydney is as it was.** On Sydney's live snapshot (`/api/snapshot` on the server, 01:12 on 8 December; 604 entities
  and events with a place), the old rule and the new give the same 479 marks at the same lifts. That holds with nothing
  selected and with each of the 604 selected in turn. No layer-cell there holds an entity that counts beside one that
  does not, which is the only place the rule acts.
- **Melbourne, on its live feeds** (`CITY=melbourne PORT=8813 npm start` in this worktree, 01:14 on 8 December, a few
  minutes, stopped): 307 counters in the layer. All 200 lines were shown as their usual; 98 of the 100 pedestrian
  counters and 2 of Casey's 7 were counting. In the order the server gave them, the old rule left pedestrian counters
  167 (La Trobe St's crossing), 68 and 69 (Flinders Ln at Degraves St) without a mark, behind lines shown as their usual;
  the new rule leaves none. In the page, 167 and 68 carry the marks; 69 shares its cell with 67, both counting, and the
  first keeps it, as before. With the line at La Trobe St selected, both draw, the counter stacked above it.
- **Tests**: `tests/marks-cells.test.ts`, seven, on entities in the shape the three adapters make. They cover either
  order, a counting line over a pedestrian counter shown as its usual, equals, the stack's lifts and selection. One
  compares the old rule on random marks of one basis. One, in Melbourne only, uses the two mixed sites' places and
  shows the old rule losing a counting counter's mark.

**Melbourne's counters with no mark.** The change decides which mark a cell keeps, not how many, so the number is as
the review counted. By the places in `shared/movement/melbourne/counts.json`, 26 of 328 counters (100 pedestrian
counters, 219 lines, 9 of Casey's) have no mark, in 21 shared cells. Before the lines and Casey's joined the layer, it
was 2 of 100. On the live feeds it was 26 of 307. In each shared cell one is drawn and the rest are left out:

- 2 pedestrian counters, one of each pair that share a cell: 114 Flinders Street car park, footpath and crossing (117,
  118), and Flinders Ln at Degraves St, south and crossing (67, 69);
- 4 lines at the two mixed sites, where the counter now keeps the mark: La Trobe St's crossing (58254), and Flinders
  Ln's crossing, road and path (60975, 60977, 60978);
- 20 lines where lines stand several to a site: 2 of Royal Park's three paths, 3 of the ICR Trail's four arms, and one
  of each pair at Swanston St (three places), Grattan St (two), Queens Bridge St, Drummond St, William St and La Trobe
  St, Powlett Park, Albert St, the Capital City Trail, Rathdowne St, Elizabeth St, Arden St and Leveson St.

How a visitor reaches them:

- **Search finds every one**, by its label ("Count line, Flinders Ln, road", "Pedestrian counter, …"), since it searches
  every entity. Selecting one draws its mark whatever holds the cell.
- **"Nearby" does not list them.** Among entities it lists only stations, venues, cameras, gauges, bike share and art
  (`extra` in `app.ts`), so from a counter's panel the others at its site cannot be reached.

**One mark for a site's several lines** (described, not built: it changes what a visitor sees, so it goes to Viveka
first). The mark that holds a cell would keep the ids of the layer's sensors it stands for there, which `Cells` meets as
it drops them. Its panel would end with a short list headed "Here too", a button for each by its label and
whether it counts or shows its usual: "Count line, Flinders Ln, road · usual". A button selects that line, as Nearby's
buttons do. Nothing on the map changes. The words would follow her rules for the site: a heading of two words and no
disclaimer. The other way, adding `sensor` to Nearby's kinds, is one word, but it would fill a city-centre panel with
counters from 320 m around and still show at most four.

**Two things the review noted, for the record.** A source that had a note and then fails shows the flag word beside a
red or amber dot, with "error: <message>. <note>" unfolded; that is as it should be. And `lb.layers` in local storage is
shared by both cities on the one origin, so a toggle in one city rewrites the other's saved choices. That was so before
this plan, and the orchestrating session has told Viveka.

## After the third bake (8 December 2026)

The orchestrating session merged N's third round into the plan branch and set three changes for the page, with the
contract's "Amendments from wave 2" in `docs/ACTIVE_TRAVEL_PLAN.md` as the authority. I brought this branch up to the plan
branch first (6006c80, a fast-forward: the plan branch already held 0f2ed42), and read N's "8 December 2026: the third
bake", the model's "What R must know" (`claude/active-travel-m-model-9ebb9c`, e618d52) and L's hand-over on `until`
(`claude/active-travel-l-hour-652391`, 8facaf8). Each change is a commit of its own with a test that fails before it.
Nothing is pushed, merged or deployed, and nothing here reaches a visitor until Viveka has seen the sheets.

| Commit | What |
|---|---|
| 8d17694 | bit 7: riders walk their bicycles, at a walker's pace, on foot beside the bicycle; the panel and a click read it |
| cd7d095 | a pulse starts at any marked node an entry of `stations.json` lists: a stop's and a wharf's as well as a station's |
| e5730cc | a reading past its end (`until`) is no reading |
| (this commit) | the cost on the third bakes, and this section |

`npm test` gives 419 passed and 91 skipped; with `CITY=melbourne`, 586 passed and 42 skipped (both counts include the
plan branch's own tests, which grew with the merge). The typecheck is clean.

### Riders who walk their bicycles (8d17694)

The bake sets bit 7 of byte 1 with the riding bit on 360,118 links in Sydney (1,309.5 km) and 586,176 in Melbourne
(1,983.8 km). With it the riding bit means a rider on foot. `people-plan.ts` and `people.ts` are the page's readers of the
riding bit, and both now read bit 7 with it.

- **Pace.** A riding stream on a marked link is a rider pushing (`KIND.pushing`, 3): one stream each way at a walker's
  pace (the walking mean, spread by the link's hash, by Tobler's function on its grade), or a climber's on steps. The
  same link unmarked is ridden at a rider's pace, as before.
- **Drawn walking the bicycle: done, and cheap.** Up close, the riders' figure (the same geometry, the same draw call) stands
  the person upright on the bicycle's left, a hand on its near grip, the other arm swinging, the legs walking at a walker's
  stride; the bicycle rolls beside them with its lamps. Far off, the mark is the rider's (a person and a bicycle on one
  card), and the shadow is the rider's. A rider pushing is never drawn on a scooter. No new mesh, texture or geometry: a
  few branches in the figure shader. The picture is in the notes folder (`sheets-R/push-near.jpg`, Upper Fort Street at
  the Harbour Bridge's south end, with every marked link given riders for the picture).
- **Shown with the riding layer.** The shader shows kinds over 1.5 with "People riding", so riders pushing come and go
  with that layer, as riders.
- **Where the week has none, nobody.** The third bakes give every marked link a riding week of none, so today no rider is
  drawn on one. A tile with no weeks (a bake from before the contract) gets no default riders on a marked link either.
- **The panel.** Only where the riding week has riders: estimated, "Some riders walk their bicycles here at this hour.
  Estimated by the model." (many, some or a few, by the riding thresholds); a count, "About 30 people an hour walking
  their bicycles on a weekday at 8:15 am, as … counted here."; corrected, "Between … and … people an hour walking their
  bicycles …"; unfolded, "The model gives … people an hour walking their bicycles …" and, where the riding fit is
  untested, "The model is not yet tested against counts of riders." No scooter line. A marked link whose riding week is
  none says nothing of riding or bicycles: its title is its kind ("Footpath", "Pedestrian crossing").
- **Never a way to ride.** The flow layer draws a marked link as a walking ribbon (it has the walking bit) and colours it
  by the people on it. A click finds a marked link in the riding layer alone only where riders are drawn on it. The page
  draws no riding network and counts no length of ways to ride, so nothing else leaves them out.
- **Tests**: `tests/people-push.test.ts`, five, on the fixture's link 20 (12.75 m, marked, riding week none) with a
  riding week written in where a test needs riders.

### Pulses from every marked node (cd7d095)

`leaving()` started a pulse only at a node marked 1 (a station's). The third bakes mark every node `stations.json` lists
with its entry's kind, and a pulse may start at any of them. It now takes any marked node the entry lists. On the third
bakes, the entries with a walking link drawn from a listed node:

| | Sydney | Melbourne |
|---|---|---|
| entries | 364 | 1,327 |
| before (nodes marked 1 only) | 198 | 215 |
| after (any mark) | 362 | 1,327 |
| link ends at a listed node, by mark: station, stop, wharf | 1,479, 880, 69 | 1,651, 4,156, 0 |

Sydney's two without are Mount Kuring-gai and Victoria Cross: every link from their nodes is in a tunnel, where no one is
drawn (the amendments from wave 1). Nothing of the page's is keyed by a link id, so the renumbering leaves it alone.
Tests: `tests/people-stops.test.ts`, two (the fixture's station, stop and wharf nodes; a node no entry lists).

### A reading past its end (e5730cc)

L's reading will carry `until`, two of the present hour's periods (30 s) after it is made; L's server withdraws the last
at its end where none can be made. `People.readingAt(t)` gives the reading at a moment, or none from `until` on, and
everything the people draw reads through it: the day and school, the multipliers, the field and the pulses, the panel's
figures and crowds. A reading with no `until` (made before L's change) stands as before. Read without touching
`shared/movement/shapes.ts`, which L's branch changes.

- The end is judged at the moment drawn, not at the minute the densities' slope looks ahead to; otherwise every
  reading would pull the people towards the typical week for the last 30 s of its life.
- When the reading ends, every tile's densities are worked out at once, as when a new reading comes, not at the next
  half minute.
- The clock compared is the page's (`clock.now()`, the server's time by the stream's skew), or the playback's moment.
- Tests: `tests/people-reading-end.test.ts`, three.

One thing I saw and did not change: every new reading object is "the reading changes", and works out every tile's
densities in one frame (12 to 16 ms for 20 of N's tiles on the M1 Ultra, more on a phone). L's server sends one every
15 s, so on a live server the page would do that four times a minute. Folding a new reading into the staggered rewrite
(a tile a frame) unless its multipliers move by more than a few per cent would mend it; it waits on a word, with the
playback stutter.

### The cost on the third bakes

Measured as under "Cost" and "The cost on the full bake": the same harness, windows, views and tiers, now on clones of N's
third bakes (Sydney `c2e598723d`, Melbourne `9a69060edf`, no weeks of the model's). The base build is 3e26add, as before;
the people's build is e5730cc, so bit 7 is read. I ran every window twice, three blocks a pass, with the load average at 4
to 9 throughout. The tables give both passes' people (on − off), p10 of the frame time in ms.

On these bakes no rider is drawn on a marked link (their riding week is none), so reading bit 7 adds and removes no stream:
the slots are within 1% of the second bake's (Sydney's near view 130,012 against 130,434). To stand for the riders the model
will write there, a fourth page, "pushing", gives every marked link 200 riders an average weekday (volume 107) as its tiles
load. That adds 12 to 18% to the slots (4% in Melbourne's open view at low) and 3 to 12% to the figures up close.

What the runs say:

- **Up close, the people cost −0.08 to +0.15 ms of GPU time in every row of both passes but one**: the phone's window in
  Melbourne at medium, +0.22 and +0.15 ms (11% and 7%). On the second bake under load 13 to 39 the phone's near view cost 6
  to 13% at high and medium in every run; now it is −4 to +11%.
- **The mid view at medium on the phone's window**, 12 to 17% in three of five runs on the second bake, is −0.06 to +0.04 ms
  in all four runs now. It was the load.
- **With people on, the frame is faster than with them off** at high: at the open view in all eight runs (−0.14 to
  −1.83 ms), at the mid view in five of eight (Melbourne's laptop −0.97 and −1.71), while base − base stays within
  0.12 ms in those rows. It is not noise between pages. It is still unexplained; my guess, not tested, is that the GPU
  raises its clock under the people's extra draw calls.
- **The main thread**: `frame()` takes up to 0.3 ms more with people on up close and in the phone's window, and up to
  0.6 ms at the laptop's mid and open views at high (the median of a pass, to a tenth of a millisecond).
- **Riders on every marked link** cost what the people cost without them, within the same spread (the phones' near view at
  high, +0.14 to +0.17 ms against +0.10 to +0.15), and the same main-thread time within 0.1 ms.
- **The GPU ran slower than on the second bake in every page**, base included, at the same triangles: Sydney's open view
  at high took 5.9 and 6.2 ms against 4.0, Melbourne's near view at high 4.2 against 2.9. Something else was using the GPU,
  I take it; the load average does not show it. Sydney's laptop open view at high and medium (+1.20 in one pass, −1.83 in another) is not
  to be read.

Not mended, as before: the far tiles' cells, each a mesh of its own (21 to 83 draw calls added), and a real phone is still
needed before that is worth doing.

**Sydney, a laptop's window** (load 4 to 8)

| View | Tier | Base | People, 1st | People, 2nd | Share, 1st | Pushing, 1st | Pushing, 2nd | `frame()` added | Draw calls added | Slots | Slots, pushing | Figures | Figures, pushing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.79 | +0.04 | +0.08 | +1% | +0.04 | +0.06 | 0.2 to 0.2 | 27 | 130,012 | 145,958 | 6,573 | 7,177 |
| near | medium | 2.33 | +0.03 | +0.03 | +1% | +0.05 | +0.00 | 0.2 to 0.2 | 27 | 130,012 | 145,958 | 4,724 | 5,186 |
| near | low | 1.44 | +0.04 | +0.01 | +3% | +0.05 | +0.00 | 0.1 to 0.2 | 28 | 130,012 | 145,958 | 3,238 | 3,590 |
| near | mini | 1.06 | +0.05 | +0.03 | +4% | +0.04 | +0.08 | 0.1 to 0.1 | 28 | 128,167 | 143,755 | 1,387 | 1,553 |
| mid | high | 3.42 | +0.03 | -0.34 | +1% | +0.03 | -0.40 | 0.3 to 0.3 | 70 | 216,095 | 245,727 | 0 | 0 |
| mid | medium | 2.86 | +0.01 | -0.28 | +0% | +0.00 | +0.12 | 0.2 to 0.3 | 67 | 216,095 | 245,727 | 0 | 0 |
| mid | low | 1.82 | +0.04 | +0.03 | +2% | +0.05 | +0.03 | 0.2 to 0.3 | 59 | 216,095 | 245,727 | 0 | 0 |
| mid | mini | 1.29 | +0.02 | +0.02 | +2% | +0.01 | +0.03 | 0.2 to 0.3 | 46 | 149,239 | 168,731 | 0 | 0 |
| open | high | 5.93 | -1.83 | -0.36 | -35% | -1.25 | -0.35 | 0.4 to 0.6 | 70 | 218,004 | 247,992 | 0 | 0 |
| open | medium | 6.60 | +1.20 | -0.06 | +15% | +0.17 | +0.06 | 0.2 to 0.6 | 27 | 218,004 | 247,992 | 0 | 0 |
| open | low | 3.03 | +0.04 | +0.02 | +2% | -0.04 | -0.06 | 0.1 to 0.3 | 6 | 218,004 | 247,992 | 0 | 0 |
| open | mini | 1.37 | +0.03 | +0.01 | +2% | +0.01 | +0.10 | 0.0 to 0.1 | 3 | 80,623 | 94,775 | 0 | 0 |

**Sydney, a phone's window** (load 5 to 9)

| View | Tier | Base | People, 1st | People, 2nd | Share, 1st | Pushing, 1st | Pushing, 2nd | `frame()` added | Draw calls added | Slots | Slots, pushing | Figures | Figures, pushing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 1.35 | +0.10 | +0.15 | +6% | +0.14 | +0.17 | 0.1 to 0.2 | 21 | 130,012 | 145,958 | 6,573 | 7,177 |
| near | medium | 1.56 | -0.06 | -0.02 | -4% | -0.02 | -0.01 | 0.1 to 0.1 | 21 | 130,012 | 145,958 | 4,724 | 5,186 |
| near | low | 0.97 | +0.02 | +0.03 | +2% | +0.03 | +0.06 | 0.1 to 0.1 | 21 | 130,012 | 145,958 | 3,238 | 3,590 |
| near | mini | 0.88 | +0.02 | +0.02 | +2% | +0.02 | +0.04 | 0.1 to 0.1 | 21 | 128,167 | 143,755 | 1,387 | 1,553 |
| mid | high | 2.45 | -0.28 | -0.15 | -13% | -0.40 | -0.20 | 0.1 to 0.2 | 40 | 198,266 | 225,860 | 0 | 0 |
| mid | medium | 2.50 | -0.06 | +0.04 | -2% | +0.07 | +0.04 | 0.2 to 0.3 | 40 | 198,266 | 225,860 | 0 | 0 |
| mid | low | 1.37 | -0.04 | -0.06 | -3% | +0.02 | -0.09 | 0.1 to 0.2 | 37 | 198,266 | 225,860 | 0 | 0 |
| mid | mini | 0.90 | -0.11 | +0.01 | -11% | +0.03 | +0.02 | 0.1 to 0.1 | 36 | 146,271 | 166,277 | 0 | 0 |
| open | high | 2.52 | -0.14 | -0.14 | -6% | -0.19 | -0.14 | 0.1 to 0.3 | 42 | 201,219 | 229,141 | 0 | 0 |
| open | medium | 2.38 | +0.03 | +0.03 | +1% | +0.04 | +0.03 | 0.2 to 0.2 | 22 | 201,219 | 229,141 | 0 | 0 |
| open | low | 1.04 | +0.06 | +0.02 | +5% | -0.02 | +0.02 | 0.0 to 0.1 | 4 | 201,219 | 229,141 | 0 | 0 |
| open | mini | 0.87 | +0.01 | +0.00 | +1% | +0.01 | -0.01 | 0.0 to 0.0 | 2 | 80,623 | 94,775 | 0 | 0 |

**Melbourne, a laptop's window** (load 4 to 7)

| View | Tier | Base | People, 1st | People, 2nd | Share, 1st | Pushing, 1st | Pushing, 2nd | `frame()` added | Draw calls added | Slots | Slots, pushing | Figures | Figures, pushing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 4.19 | +0.00 | +0.11 | +0% | +0.10 | -0.02 | 0.2 to 0.2 | 32 | 221,638 | 255,668 | 6,790 | 7,470 |
| near | medium | 3.83 | -0.00 | +0.02 | -0% | +0.00 | +0.16 | 0.2 to 0.2 | 32 | 221,638 | 255,668 | 4,896 | 5,324 |
| near | low | 2.37 | +0.10 | +0.02 | +4% | +0.02 | +0.06 | 0.2 to 0.3 | 33 | 221,638 | 255,668 | 2,563 | 2,651 |
| near | mini | 1.48 | -0.08 | -0.02 | -6% | -0.07 | -0.09 | 0.1 to 0.2 | 32 | 144,870 | 165,876 | 1,037 | 1,117 |
| mid | high | 5.98 | -0.97 | -1.71 | -20% | -1.33 | -1.46 | 0.5 to 0.5 | 82 | 364,742 | 423,230 | 0 | 0 |
| mid | medium | 4.34 | +0.07 | -0.10 | +2% | -0.01 | +0.09 | 0.4 to 0.5 | 73 | 364,742 | 423,230 | 0 | 0 |
| mid | low | 2.80 | +0.05 | -0.06 | +2% | +0.15 | +0.05 | 0.3 to 0.3 | 67 | 235,963 | 272,413 | 0 | 0 |
| mid | mini | 1.85 | +0.04 | +0.06 | +2% | +0.04 | +0.08 | 0.2 to 0.3 | 56 | 154,642 | 177,028 | 0 | 0 |
| open | high | 6.68 | -0.79 | -0.58 | -12% | -0.53 | -0.18 | 0.4 to 0.6 | 83 | 242,563 | 279,421 | 0 | 0 |
| open | medium | 6.33 | -0.04 | +0.14 | -1% | -0.20 | +0.16 | 0.3 to 0.3 | 33 | 242,563 | 279,421 | 0 | 0 |
| open | low | 3.47 | +0.05 | -0.03 | +1% | -0.16 | +0.03 | 0.0 to 0.1 | 0 | 124,126 | 128,616 | 0 | 0 |
| open | mini | 2.00 | +0.00 | +0.01 | +0% | -0.01 | -0.02 | 0.0 to 0.0 | 0 | 0 | 0 | 0 | 0 |

**Melbourne, a phone's window** (load 5 to 7)

| View | Tier | Base | People, 1st | People, 2nd | Share, 1st | Pushing, 1st | Pushing, 2nd | `frame()` added | Draw calls added | Slots | Slots, pushing | Figures | Figures, pushing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.12 | +0.11 | +0.12 | +5% | +0.14 | +0.14 | 0.1 to 0.1 | 24 | 210,073 | 242,373 | 6,790 | 7,470 |
| near | medium | 2.00 | +0.22 | +0.15 | +11% | +0.18 | +0.16 | 0.1 to 0.2 | 23 | 210,073 | 242,373 | 4,896 | 5,324 |
| near | low | 0.98 | +0.04 | -0.01 | +4% | +0.12 | -0.03 | 0.1 to 0.2 | 24 | 210,073 | 242,373 | 2,563 | 2,651 |
| near | mini | 0.89 | +0.03 | +0.03 | +3% | +0.02 | +0.03 | 0.1 to 0.1 | 24 | 144,870 | 165,876 | 1,037 | 1,117 |
| mid | high | 2.35 | +0.12 | +0.11 | +6% | +0.07 | +0.15 | 0.3 to 0.3 | 46 | 292,874 | 339,034 | 0 | 0 |
| mid | medium | 2.18 | -0.02 | +0.02 | -1% | +0.00 | -0.03 | 0.2 to 0.2 | 46 | 292,874 | 339,034 | 0 | 0 |
| mid | low | 1.03 | -0.10 | -0.10 | -10% | -0.05 | -0.07 | 0.2 to 0.2 | 41 | 281,924 | 304,134 | 0 | 0 |
| mid | mini | 0.90 | +0.01 | +0.03 | +1% | +0.00 | -0.01 | 0.1 to 0.2 | 39 | 147,084 | 168,472 | 0 | 0 |
| open | high | 2.99 | -0.17 | -0.22 | -6% | -0.28 | -0.21 | 0.1 to 0.2 | 27 | 187,114 | 215,352 | 0 | 0 |
| open | medium | 3.08 | -0.03 | +0.02 | -1% | -0.02 | -0.01 | 0.0 to 0.1 | 4 | 187,114 | 215,352 | 0 | 0 |
| open | low | 1.50 | -0.01 | -0.01 | -1% | -0.02 | +0.03 | 0.0 to 0.0 | 0 | 187,114 | 215,352 | 0 | 0 |
| open | mini | 0.98 | -0.07 | -0.01 | -7% | -0.05 | -0.01 | 0.0 to 0.0 | 0 | 0 | 0 | 0 | 0 |


## The recompute spread (8 December 2026)

The orchestrating session's word on the finding above: a new reading, a reading's end and playback should take the
staged path, and only the first draw and a real jump of the clock should work out every tile at once. I brought this
branch up to the plan branch first (6cbb72e, a fast-forward: it holds `sydney` a72977d's selection outline and the
counters' dots, `dot: 0.7` on the people layer in `layers.ts`, which stays). One commit, with a test that fails before it.
Nothing is pushed, merged or deployed.

### When the densities are worked out

- **At once, in one frame:** when the people are first drawn (or drawn again after every layer was off), when the school
  list changes (once, when it loads), and on a jump of the clock: a frame whose clock moves more than a minute further
  (or less far) than its wall, or the still's time (`People.at`) changing. A seek, or going live from a moment more than
  a minute back, is such a frame. Playback at 60× is not: a frame of 17 ms moves its clock a second, and only a frame of
  over a second would count. Live, the clock and the wall are the same (`live.now()`), so a live page never jumps.
- **In a pass, a tile a frame** (more while they fit in a millisecond) into copies shown together once every tile has
  them, as before: when a new reading comes or the reading ends, and whenever the clock is half a minute past the moment
  shown. The half minute is now the clock's, not the wall's, so playback at 10× or 60× gets a pass every 30 s of its own
  time, back to back at 60×, where the old rule gave it a pass every 30 s of wall time and a rewrite of every tile in one
  frame every 2 s (the stutter under "Playback and the light preview"). A new reading or a reading's end restarts a pass
  under way, so the people never show a reading that has been replaced.
- The bullet under "A reading past its end" that the end works out every tile at once no longer holds: the end takes a
  pass like a new reading.

Tests: `tests/people-staged.test.ts`, four, all failing before (a new reading a tile a frame and shown together; a
reading's end the same; playback at 60× for 400 frames never all at once and never more than half a minute and a pass
behind; a seek forward, a seek back of 90 s and the still's time each all at once). Two older tests moved the clock by
setting `People.at`, which is now a jump: the densities test in `tests/people.test.ts` and the third test in
`tests/people-reading-end.test.ts` now move the clock as it runs (`People.now`), and test what they tested before.

`npm test` gives 424 passed and 91 skipped; with `CITY=melbourne`, 590 passed and 43 skipped. The typecheck is clean.

### A pass's length, and the cost before and after

Measured by a scratch harness of the same kind as under "Cost" (`pstaged.mjs`, not in the repository): one headless
Chrome on the GPU (ANGLE over Metal, the M1 Ultra), the build before (6cbb72e) and after (this commit) each in its own page on clones of N's third
bakes (Sydney `c2e598723d`, Melbourne `9a69060edf`), people on, the views and tiers of the earlier cost runs, the laptop's
window and the phone's. The harness drives the page's clock, wall and reading (`clock.env('movement')`) itself, frame by
frame, 16.7 ms of wall a frame. In each view and tier, three times: 60 frames steady, then a new reading, and the frames
until the people show it. Then the reading gone and 480 frames of playback at 60× (8 s of wall, 8 minutes of playback).
For a phone's slower processor the phone's window ran with Chrome's CPU slowed 4× (`Emulation.setCPUThrottlingRate`), a
stand-in, not a phone. Other sessions kept the machine busy: the load average was 8 to 30, so the milliseconds are high,
the slowed ones most, and the frame counts are what to go by. "Work" is the time in `writeTile`; "longest frame" is
`frame()` on the main thread.

**Sydney, a laptop's window** (load 8 to 11)

| View | Tier | Tiles | A new reading, before: longest frame | its work | After: frames to show | most work in a frame | longest frame | Playback at 60×, longest frame | frames with over 8 ms of work, of 480 | furthest behind (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 15 | 23.5 | 17.7 | 11 | 2.6 | 7.2 | 19.5 → 7.2 | 3 → 0 | 123 → 38 |
| near | medium | 15 | 19.6 | 15.9 | 11 | 2.5 | 6.1 | 18.8 → 5.7 | 3 → 0 | 123 → 38 |
| near | low | 15 | 19.9 | 16.6 | 11 | 2.7 | 4.4 | 16.3 → 4.3 | 3 → 0 | 123 → 38 |
| near | mini | 14 | 18.3 | 15.9 | 11 | 2.6 | 3.9 | 15.8 → 4.0 | 3 → 0 | 123 → 38 |
| mid | high | 30 | 34.3 | 30.9 | 20 | 2.8 | 4.9 | 28.5 → 6.8 | 3 → 0 | 123 → 49 |
| mid | medium | 30 | 34.3 | 31.2 | 22 | 3.6 | 5.8 | 29.0 → 5.2 | 3 → 0 | 123 → 49 |
| mid | low | 30 | 33.9 | 31.1 | 21 | 3.6 | 5.3 | 31.4 → 4.4 | 3 → 0 | 123 → 49 |
| mid | mini | 15 | 22.0 | 19.7 | 13 | 2.9 | 4.2 | 18.6 → 4.2 | 3 → 0 | 123 → 41 |
| open | high | 30 | 36.1 | 31.1 | 20 | 3.0 | 7.3 | 30.8 → 7.2 | 3 → 0 | 123 → 48 |
| open | medium | 30 | 34.3 | 30.6 | 20 | 3.1 | 5.8 | 28.3 → 5.8 | 3 → 0 | 123 → 47 |
| open | low | 30 | 31.5 | 29.8 | 20 | 2.9 | 4.4 | 26.1 → 4.2 | 3 → 0 | 123 → 47 |
| open | mini | 7 | 12.9 | 11.7 | 8 | 2.8 | 3.9 | 10.3 → 4.3 | 3 → 0 | 123 → 35 |

**Sydney, a phone's window, the CPU slowed 4×** (load 9 to 27)

| View | Tier | Tiles | A new reading, before: longest frame | its work | After: frames to show | most work in a frame | longest frame | Playback at 60×, longest frame | frames with over 8 ms of work, of 480 | furthest behind (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 15 | 93.3 | 73.4 | 15 | 8.8 | 25.2 | 79.8 → 35.2 | 3 → 5 | 123 → 43 |
| near | medium | 15 | 279.2 | 233.8 | 16 | 51.4 | 135.5 | 343.7 → 110.6 | 3 → 171 | 123 → 44 |
| near | low | 15 | 382.7 | 327.4 | 16 | 49.9 | 88.3 | 344.3 → 90.4 | 3 → 149 | 123 → 44 |
| near | mini | 14 | 330.2 | 290.2 | 15 | 40.2 | 65.2 | 287.5 → 53.5 | 3 → 141 | 123 → 43 |
| mid | high | 25 | 227.0 | 207.8 | 26 | 10.7 | 23.4 | 170.5 → 24.7 | 3 → 23 | 123 → 54 |
| mid | medium | 25 | 184.7 | 169.8 | 25 | 11.1 | 21.4 | 132.1 → 25.5 | 3 → 28 | 123 → 53 |
| mid | low | 25 | 141.3 | 129.9 | 26 | 9.9 | 19.5 | 126.8 → 23.9 | 3 → 8 | 123 → 53 |
| mid | mini | 14 | 103.2 | 92.8 | 15 | 10.7 | 18.4 | 91.6 → 18.0 | 3 → 3 | 123 → 43 |
| open | high | 24 | 147.1 | 134.2 | 24 | 23.9 | 34.7 | 128.7 → 25.9 | 3 → 26 | 123 → 52 |
| open | medium | 24 | 151.2 | 136.6 | 24 | 11.0 | 21.8 | 126.7 → 25.8 | 3 → 18 | 123 → 53 |
| open | low | 24 | 180.7 | 169.4 | 24 | 11.8 | 20.8 | 160.0 → 28.1 | 3 → 74 | 123 → 52 |
| open | mini | 7 | 81.8 | 73.1 | 8 | 11.4 | 19.4 | 75.2 → 22.3 | 3 → 34 | 123 → 36 |

**Melbourne, a laptop's window** (load 14 to 30)

| View | Tier | Tiles | A new reading, before: longest frame | its work | After: frames to show | most work in a frame | longest frame | Playback at 60×, longest frame | frames with over 8 ms of work, of 480 | furthest behind (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 18 | 58.0 | 49.5 | 19 | 7.8 | 10.9 | 45.4 → 12.0 | 3 → 0 | 123 → 47 |
| near | medium | 18 | 53.1 | 47.1 | 19 | 9.2 | 11.9 | 46.7 → 11.0 | 3 → 0 | 123 → 47 |
| near | low | 18 | 65.2 | 59.4 | 19 | 7.4 | 9.2 | 45.7 → 8.6 | 3 → 0 | 123 → 46 |
| near | mini | 13 | 34.7 | 30.1 | 14 | 5.2 | 7.2 | 29.0 → 7.5 | 3 → 0 | 123 → 42 |
| mid | high | 33 | 75.7 | 71.8 | 34 | 12.5 | 15.2 | 80.5 → 14.5 | 3 → 14 | 123 → 64 |
| mid | medium | 33 | 107.5 | 101.7 | 34 | 15.0 | 18.3 | 96.6 → 16.9 | 3 → 15 | 123 → 64 |
| mid | low | 20 | 88.3 | 81.9 | 21 | 18.3 | 21.2 | 75.5 → 18.3 | 3 → 15 | 123 → 49 |
| mid | mini | 15 | 67.9 | 62.0 | 16 | 5.8 | 9.7 | 55.3 → 10.2 | 3 → 0 | 123 → 44 |
| open | high | 27 | 100.3 | 95.9 | 27 | 6.2 | 10.5 | 82.0 → 17.6 | 3 → 1 | 123 → 55 |
| open | medium | 27 | 105.4 | 101.8 | 27 | 6.5 | 10.3 | 88.3 → 14.6 | 3 → 1 | 123 → 55 |
| open | low | 16 | 48.7 | 46.5 | 16 | 5.1 | 7.7 | 40.1 → 8.0 | 3 → 0 | 123 → 44 |
| open | mini | 0 | 3.0 | 0.0 | 2 | 0.0 | 2.0 | 2.2 → 2.3 | 0 → 0 | 123 → 30 |

**Melbourne, a phone's window, the CPU slowed 4×** (load 18 to 22)

| View | Tier | Tiles | A new reading, before: longest frame | its work | After: frames to show | most work in a frame | longest frame | Playback at 60×, longest frame | frames with over 8 ms of work, of 480 | furthest behind (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 17 | 249.1 | 212.6 | 18 | 28.4 | 40.4 | 177.4 → 43.3 | 3 → 104 | 123 → 46 |
| near | medium | 17 | 275.3 | 244.5 | 18 | 31.9 | 42.3 | 210.4 → 38.6 | 3 → 108 | 123 → 46 |
| near | low | 17 | 236.8 | 215.8 | 18 | 28.9 | 37.0 | 209.7 → 33.1 | 3 → 110 | 123 → 46 |
| near | mini | 13 | 179.7 | 161.8 | 14 | 16.0 | 29.1 | 143.4 → 35.5 | 3 → 91 | 123 → 42 |
| mid | high | 25 | 336.3 | 313.1 | 26 | 46.2 | 57.1 | 307.6 → 58.4 | 3 → 215 | 123 → 54 |
| mid | medium | 25 | 377.5 | 354.5 | 26 | 46.4 | 55.7 | 278.1 → 49.7 | 3 → 196 | 123 → 54 |
| mid | low | 24 | 345.6 | 329.9 | 25 | 44.4 | 53.0 | 274.9 → 46.9 | 3 → 174 | 123 → 53 |
| mid | mini | 14 | 164.8 | 149.9 | 15 | 15.4 | 24.3 | 133.6 → 28.2 | 3 → 88 | 123 → 43 |
| open | high | 19 | 256.2 | 240.8 | 20 | 16.9 | 27.6 | 191.0 → 34.1 | 3 → 207 | 123 → 48 |
| open | medium | 19 | 268.7 | 257.2 | 20 | 18.0 | 28.1 | 195.9 → 30.1 | 3 → 216 | 123 → 48 |
| open | low | 19 | 255.4 | 248.1 | 20 | 16.8 | 24.2 | 193.7 → 24.9 | 3 → 188 | 123 → 48 |
| open | mini | 0 | 12.0 | 0.0 | 2 | 0.0 | 7.0 | 8.6 → 11.1 | 0 → 0 | 123 → 30 |

What the runs say:

- **A pass takes at most a frame a tile, and one more**, on any machine: the budget is a millisecond, and a frame works
  out at least one tile. The one more is the frame in which the page hands the reading to the people (`main.ts` sets
  `people.reading` after they are drawn). On the third bakes the people's tiles near were 7 to 33 (none in Melbourne's
  open view at mini), and a pass took 8 to 34 frames: Sydney's tiles often two to a frame on the laptop, Melbourne's one.
  That is under 0.6 s at 60 frames a second and under 1.2 s at 30. A pass would outlast L's 15 s only on a page drawing
  fewer than 2.3 frames a second, so **the page is never more than one reading behind**: it shows each reading a second
  or less after it comes.
- **A new reading, before:** one frame worked out every tile, 12 to 31 ms of work in Sydney's laptop window and 30 to
  102 ms in Melbourne's (load 14 to 30), 73 to 355 ms slowed. **After:** no frame did more than one tile's work, or two
  small ones: 2.5 to 3.6 ms in Sydney's laptop window, 5 to 18 ms in Melbourne's, 9 to 51 ms slowed. A pass's longest frame
  was 4 to 21 ms on the laptop and 18 to 136 ms slowed, against 13 to 108 ms and 82 to 383 ms before; beside a tile's work,
  the frame that shows a pass copies every tile's densities, uploads them and rebuilds the figures up close.
- **Playback at 60×, before:** every tile at once whenever the clock ran 120 s ahead of the wall, every 2 s: three
  frames in the 480, of 10 to 97 ms on the laptop and 75 to 344 ms slowed, and the people up to 123 s of playback behind
  the clock. **After:** the longest frame is 4 to 18 ms on the laptop and 18 to 111 ms slowed, and the people are 35 to
  64 s behind, about the minute that the densities' slope looks ahead.
- **The price in playback:** at 60× the passes run back to back (a new one is due 30 frames after the last began), so a
  tile's work falls in many frames. On the laptop no frame in Sydney had over 8 ms of it, and up to 15 of 480 in
  Melbourne; slowed, 3 to 216 of 480 did. On a phone's processor at 60× that is a steady lower cost in place of a
  stutter. Should it show, playback's passes could be paced by the wall (one a second, say), and the people would fall
  further behind; that waits on a word.
- **Between readings** the frame costs the same before and after: `frame()`'s median moved by −0.5 to +0.5 ms on the
  laptop and −2.2 to +1.5 ms slowed.


## Room on the ways out, a ground's crowd, and pulses found by node (8 December 2026)

Before building the page's half of L's ground's crowd (`claude/active-travel-l-hour-652391`, 33ba407: `Pulse.span`) I
checked what of it the page could draw. On the model's written third bakes, the links leaving a ground's stations could
show 0.2 to 69% of a Sydney ground's crowd in its 35 minutes and 3.6 to 38% of a Melbourne one's: each link's places are
spaced for its ordinary week (`STATION_HEADROOM` 3.5 beside a station), and a ground's day is not ordinary. Ordinary
pulses met the same limit: a train's 300 people fitted at the median station 13% in Sydney and 2% in Melbourne in the
page's 90 s, the rest stretched into a trickle and cut at 15 minutes. The orchestrating session's word: the page's own
mend, for every pulse; a ground's crowd the simple way; a route on to the ground and a rebuild of tiles when a pulse comes
both put off until people are first on the live site. Timing the crowd then found that pulses as a whole cost a tile's
pass seconds with a reading like L's; that is mended too. Nothing is pushed, merged or deployed.

| Commit | What |
|---|---|
| 899a9c0 | the way out of a marked node has room for the people who leave by it |
| 97ed9ac | a ground's crowd over its span, in the streams' density |
| 1c9da5a | a pulse's ways out found by node, not by walking every tile's streams |
| (this commit) | this section |

`npm test` gives 434 passed and 91 skipped; with `CITY=melbourne`, 600 passed and 43 skipped. The typecheck is clean.

### Room on the way out of a marked node (899a9c0)

- A walking stream whose way starts at a node the bake marks in byte 6 (a station's, a stop's or a wharf's) has places at
  most the smallest gap apart (1.6 m for walkers, 3 m for runners), along its way and across the band its people keep in,
  shared between the streams of one kind, whatever its week. Across: as many lanes as fit 1.6 m apart in the band
  (`band()`, now one function for the plan and the data texture), so one on a footpath of 1.8 m and five on a 10 m mall.
- It is built when a tile's plan is made, for every marked node, listed in `stations.json` or not. The way in, and every
  other link, keep the gap their week gives them. The people an hour are what they were; each place holds fewer of them.
- Tests: `tests/people-room.test.ts`, three, two failing before (the gaps, and a tram's 60 people held in 90 s where the
  week alone stretched them over 26 minutes; the third, that the way in keeps its gap, guards).

**What it adds.** The bake marks every bus and tram stop: 53,000 to 56,000 walking streams start at a marked node in
Sydney, 36,000 to 53,000 in Melbourne (the model's bakes and N's). Over every tile of
N's third bakes (no weeks), the slots go from 5,847,036 to 7,517,887 in Sydney (+28.6%) and from 9,951,291 to 10,911,070
in Melbourne (+9.6%); on the model's written third bakes, +37.1% and +13.5%. In the views measured, +8 to +14%. Making a
tile's plan takes what it took: median 0.25 ms in Sydney and 0.9 ms in Melbourne, 2.2 and 3.9 ms at the 90th percentile,
before and after.

**The cost**, measured as under "The cost on the third bakes" (the same harness, windows, views and tiers, on N's third
bakes), the people's build before (5457e9b) and after (899a9c0) each in a page of its own beside two base pages (3e26add):
one pass of every view, a second of the near view, and the people on − off, p10 of the frame time in ms. Other sessions
kept the load at 7 to 28 for the first passes. The figures up close are as many as their slot cap allows, so where the
room puts more slots near the eye, the figures reach less far.

**Sydney, a laptop's window** (load 7 to 28; up close, a second pass after the slash)

| View | Tier | Base | Base − base | People | Room | Share, people | Share, room | `frame()` added, people → room | Slots | Figures up close | Their reach (m) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.83 | -0.01 | +0.05 / +0.05 | +0.04 / +0.26 | +2% / +1% | +1% / +5% | 0.3 → 0.2 | 130,012 → 144,326 | 6,573 → 6,446 | 346 → 307 |
| near | medium | 2.35 | -0.00 | +0.04 / +0.15 | +0.05 / -0.04 | +2% / +3% | +2% / -1% | 0.2 → 0.2 | 130,012 → 144,326 | 4,724 → 4,686 | 293 → 273 |
| near | low | 1.51 | +0.14 | +0.00 / +0.05 | +0.03 / +0.08 | +0% / +2% | +2% / +3% | 0.2 → 0.2 | 130,012 → 144,326 | 3,238 → 3,272 | 241 → 234 |
| near | mini | 1.58 | +0.16 | -0.03 / +0.12 | +0.04 / -0.01 | -2% / +7% | +2% / -0% | 0.2 → 0.1 | 128,167 → 142,072 | 1,387 → 1,418 | 174 → 174 |
| mid | high | 8.10 | -0.53 | +0.61 | +0.53 | +8% | +7% | 0.5 → 0.7 | 216,095 → 246,540 | 0 | – |
| mid | medium | 4.30 | -0.01 | -0.16 | +0.06 | -4% | +1% | 0.5 → 0.3 | 216,095 → 246,540 | 0 | – |
| mid | low | 2.63 | +0.05 | +0.04 | +0.10 | +1% | +4% | 0.2 → 0.3 | 216,095 → 246,540 | 0 | – |
| mid | mini | 1.53 | +0.17 | +0.06 | +0.04 | +3% | +2% | 0.1 → 0.2 | 149,239 → 166,078 | 0 | – |
| open | high | 6.69 | +0.29 | -0.80 | +0.37 | -12% | +5% | 0.8 → 0.5 | 218,004 → 240,844 | 0 | – |
| open | medium | 7.61 | +0.06 | -0.20 | +0.38 | -3% | +5% | 0.4 → 0.5 | 218,004 → 240,844 | 0 | – |
| open | low | 3.65 | +0.02 | +0.05 | +0.11 | +1% | +3% | 0.1 → -0.1 | 218,004 → 240,844 | 0 | – |
| open | mini | 1.75 | +0.09 | +0.00 | -0.01 | +0% | -1% | 0.0 → 0.0 | 80,623 → 89,280 | 0 | – |

**Sydney, a phone's window** (load 7 to 14; up close, a second pass after the slash)

| View | Tier | Base | Base − base | People | Room | Share, people | Share, room | `frame()` added, people → room | Slots | Figures up close | Their reach (m) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.17 | -0.04 | +0.18 / +0.17 | +0.15 / +0.16 | +8% / +8% | +7% / +8% | 0.1 → 0.2 | 130,012 → 144,326 | 6,573 → 6,446 | 346 → 307 |
| near | medium | 2.20 | +0.02 | +0.06 / -0.02 | -0.03 / -0.02 | +3% / -1% | -1% / -1% | 0.1 → 0.1 | 130,012 → 144,326 | 4,724 → 4,686 | 293 → 273 |
| near | low | 0.94 | +0.00 | -0.00 / +0.02 | +0.03 / +0.01 | -0% / +2% | +3% / +1% | 0.1 → 0.1 | 130,012 → 144,326 | 3,238 → 3,272 | 241 → 234 |
| near | mini | 0.88 | -0.01 | +0.01 / +0.01 | +0.03 / +0.02 | +1% / +1% | +3% / +2% | 0.1 → 0.1 | 128,167 → 142,072 | 1,387 → 1,418 | 174 → 174 |
| mid | high | 2.27 | +0.08 | -0.21 | -0.30 | -11% | -16% | 0.3 → 0.3 | 198,266 → 223,186 | 0 | – |
| mid | medium | 2.25 | -0.06 | +0.06 | +0.01 | +2% | +1% | 0.5 → 0.3 | 198,266 → 223,186 | 0 | – |
| mid | low | 1.07 | +0.09 | -0.13 | +0.05 | -11% | +4% | 0.2 → 0.2 | 198,266 → 223,186 | 0 | – |
| mid | mini | 0.87 | +0.01 | -0.05 | -0.08 | -6% | -8% | 0.1 → 0.1 | 146,271 → 162,350 | 0 | – |
| open | high | 2.89 | +0.09 | -0.28 | -0.32 | -11% | -13% | 0.3 → 0.4 | 201,219 → 222,357 | 0 | – |
| open | medium | 2.89 | -0.02 | +0.09 | +0.06 | +3% | +2% | 0.2 → 0.3 | 201,219 → 222,357 | 0 | – |
| open | low | 1.42 | +0.01 | +0.01 | +0.04 | +0% | +3% | 0.1 → 0.1 | 201,219 → 222,357 | 0 | – |
| open | mini | 0.85 | +0.00 | -0.01 | -0.01 | -1% | -1% | 0.0 → 0.0 | 80,623 → 89,280 | 0 | – |

**Melbourne, a laptop's window** (load 7 to 11; up close, a second pass after the slash)

| View | Tier | Base | Base − base | People | Room | Share, people | Share, room | `frame()` added, people → room | Slots | Figures up close | Their reach (m) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 5.19 | -0.15 | -0.21 / +0.05 | +0.53 / +0.02 | -4% / +1% | +10% / +0% | 0.3 → 0.3 | 221,638 → 241,132 | 6,790 → 6,566 | 383 → 329 |
| near | medium | 4.08 | -0.07 | +0.03 / +0.12 | -0.11 / -0.02 | +1% / +3% | -3% / -0% | 0.3 → 0.2 | 221,638 → 241,132 | 4,896 → 4,671 | 332 → 272 |
| near | low | 2.35 | +0.08 | +0.06 / +0.05 | +0.03 / +0.04 | +2% / +2% | +1% / +2% | 0.2 → 0.1 | 221,638 → 241,132 | 2,563 → 3,163 | 241 → 211 |
| near | mini | 1.57 | +0.05 | -0.02 / -0.01 | -0.07 / -0.08 | -1% / -1% | -5% / -5% | 0.1 → 0.2 | 144,870 → 160,388 | 1,037 → 1,199 | 174 → 174 |
| mid | high | 5.70 | +0.04 | -1.27 | -1.17 | -24% | -25% | 0.4 → 0.4 | 364,742 → 395,727 | 0 | – |
| mid | medium | 5.13 | -0.20 | -0.04 | -0.21 | -1% | -4% | 0.2 → 0.5 | 364,742 → 395,727 | 0 | – |
| mid | low | 3.11 | -0.08 | +0.08 | -0.29 | +3% | -9% | 0.3 → 0.4 | 235,963 → 256,511 | 0 | – |
| mid | mini | 2.06 | +0.10 | +0.05 | +0.02 | +2% | +1% | 0.3 → 0.3 | 154,642 → 171,321 | 0 | – |
| open | high | 8.68 | +0.49 | -0.07 | +0.04 | -1% | +0% | 0.6 → 0.4 | 242,563 → 264,054 | 0 | – |
| open | medium | 7.63 | +0.35 | +0.12 | -0.23 | +2% | -3% | 0.3 → 0.2 | 242,563 → 264,054 | 0 | – |
| open | low | 3.81 | -0.18 | -0.12 | +0.04 | -3% | +1% | 0.1 → 0.2 | 124,126 → 134,699 | 0 | – |
| open | mini | 2.22 | -0.01 | -0.01 | +0.00 | -0% | +0% | 0.0 → 0.0 | 0 → 0 | 0 | – |

**Melbourne, a phone's window** (load 6 to 9; up close, a second pass after the slash)

| View | Tier | Base | Base − base | People | Room | Share, people | Share, room | `frame()` added, people → room | Slots | Figures up close | Their reach (m) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| near | high | 2.49 | -0.09 | +0.18 / +0.15 | +0.08 / +0.08 | +7% / +6% | +3% / +3% | 0.2 → 0.2 | 210,073 → 228,169 | 6,790 → 6,566 | 383 → 329 |
| near | medium | 2.09 | +0.11 | +0.08 / +0.18 | +0.17 / +0.18 | +4% / +7% | +7% / +7% | 0.1 → 0.2 | 210,073 → 228,169 | 4,896 → 4,671 | 332 → 272 |
| near | low | 1.00 | +0.02 | +0.05 / +0.02 | +0.13 / +0.14 | +4% / +2% | +9% / +11% | 0.2 → 0.1 | 210,073 → 228,169 | 2,563 → 3,163 | 241 → 211 |
| near | mini | 0.89 | +0.03 | +0.07 / -0.01 | +0.10 / +0.00 | +7% / -1% | +9% / +0% | 0.2 → 0.2 | 144,870 → 160,388 | 1,037 → 1,199 | 174 → 174 |
| mid | high | 2.64 | +0.12 | +0.00 | -0.19 | +0% | -9% | 0.2 → 0.2 | 292,874 → 315,447 | 0 | – |
| mid | medium | 2.40 | +0.05 | +0.01 | -0.07 | +1% | -3% | 0.4 → 0.3 | 292,874 → 315,447 | 0 | – |
| mid | low | 1.28 | +0.10 | +0.03 | +0.11 | +2% | +7% | 0.2 → 0.3 | 281,924 → 303,516 | 0 | – |
| mid | mini | 0.92 | +0.10 | -0.05 | +0.02 | -5% | +1% | 0.2 → 0.2 | 147,084 → 162,685 | 0 | – |
| open | high | 3.33 | -0.07 | -0.04 | -0.33 | -1% | -11% | 0.2 → 0.2 | 187,114 → 206,640 | 0 | – |
| open | medium | 3.11 | -0.05 | -0.01 | -0.11 | -0% | -4% | 0.1 → 0.1 | 187,114 → 206,640 | 0 | – |
| open | low | 1.54 | +0.08 | -0.01 | -0.02 | -1% | -1% | 0.1 → 0.1 | 187,114 → 206,640 | 0 | – |
| open | mini | 1.03 | +0.07 | -0.09 | +0.02 | -8% | +2% | 0.0 → 0.0 | 0 → 0 | 0 | – |

**Melbourne, a phone's window, up close, at load 4 to 5: two more passes, with the two cuts**

| Tier | Base | People | Room | Stations and wharves only | Stops at 3.2 m | Slots: people, room, stations and wharves, stops at 3.2 m | Reach (m): the same |
|---|---|---|---|---|---|---|---|
| high | 1.50 | +0.09 / +0.11 (+6%) | +0.10 / +0.09 (+6%) | +0.10 / +0.10 (+6%) | +0.09 / +0.10 (+6%) | 210,073, 228,169, 212,992, 219,362 | 383, 329, 380, 360 |
| medium | 1.26 | +0.15 / +0.13 (+11%) | +0.15 / +0.15 (+11%) | +0.15 / +0.14 (+10%) | +0.14 / +0.13 (+10%) | 210,073, 228,169, 212,992, 219,362 | 332, 272, 332, 317 |
| low | 0.95 | +0.02 / +0.02 (+2%) | +0.02 / +0.03 (+2%) | +0.02 / +0.01 (+2%) | +0.03 / +0.02 (+3%) | 210,073, 228,169, 212,992, 219,362 | 241, 211, 241, 241 |
| mini | 0.89 | -0.00 / +0.02 (-0%) | +0.02 / +0.02 (+2%) | +0.01 / +0.03 (+1%) | +0.03 / +0.02 (+3%) | 144,870, 160,388, 147,526, 152,839 | 174, 174, 174, 174 |

What the runs say:

- **Up close, over two passes in each window, the room cost −0.11 to +0.53 ms and the people without it −0.21 to +0.18
  ms.** Two rows reached a tenth of the frame: Melbourne's laptop window at high (+0.53 ms, 10%), which was +0.02 ms in
  the second pass, and its phone window at low (+0.13 and +0.14 ms on a 1 ms frame, 9 and 11%), which was +0.02 and
  +0.03 ms, as the people without the room, in two more passes at a quieter load (4 to 5). At the mid and open views every
  row is 7% or less. Against the plan's budget, a tenth of the frame, no cut is needed for the cost.
- **Melbourne's phone window up close at medium is just over the budget's line with or without the room**: in the quiet
  passes +0.13 to +0.15 ms of 1.26, 10 to 12%, the people before and after alike (in the first pass, at a heavier load,
  +0.08 to +0.18 ms of 2.09, 4 to 7% in the table), as on the third bake (+0.22 and +0.15). It is the people's own, not
  the room's, and was so before today.
- **The price is the figures' reach up close.** Their slot cap fills nearer the eye: in Melbourne's centre their reach
  falls from 383 to 329 m at high, 332 to 272 m at medium and 241 to 211 m at low (12 to 18%); in Sydney's, 346 to 307 m,
  293 to 273 m and 241 to 234 m. Beyond it the people are marks, as before.
- **The two cuts the orchestrating session named**, measured on Melbourne's phone window up close: stations and wharves
  only adds 0.3 to 0.4% of the slots over each city and keeps the reach (380, 332, 241 m), but leaves every bus and tram
  stop as it was, including the tram stops that are Lakeside Stadium's only stations and half of the MCG's and AAMI
  Park's; stops at one lane 3.2 m apart add 14.1% in Sydney and 4.8% in Melbourne over the city and keep more of the reach
  (360, 317, 241 m). Neither changes the frame time measurably. I would keep the room whole; if the shorter reach matters
  on the sheets, the second cut halves it.

**What is drawn now**, on the model's written third bakes (their weeks failed review, so the figures are rough), at 0.85
to a place at most, the stream's own people left out (a few hundredths of a place beside a station):

| | Sydney, before | after | Melbourne, before | after |
|---|---|---|---|---|
| A tram's or bus's 100 in 90 s, median station | 38% | all | 5% | all |
| A train's 300 in 90 s, median station (quartiles) | 13% (5 to 31%) | 82% (42% to all) | 2% (1 to 4%) | 63% (42 to 88%) |
| A train's 300 in 10 minutes, median station | 64% | all | 12% | all |
| Stations where a train's 300 fit in 90 s | 7 of 360 | 101 of 360 | 1 of 1,277 | 127 of 1,277 |

| A ground's crowd in its 35 minutes | before | after | | before | after |
|---|---|---|---|---|---|
| Accor Stadium (83,500; one station) | 1.2% | 15% | Melbourne Cricket Ground (100,024) | 9.4% | 62% |
| Sydney Cricket Ground (43,649) | 16% | 37% | Marvel Stadium (56,771) | 23% | 94% |
| CommBank Stadium (30,000) | 31% | 74% | AAMI Park (30,050) | 7.1% | 78% |
| Belmore Sports Ground (25,000) | 0.2% | 18% | Lakeside Stadium (15,000) | 3.6% | 90% |
| ENGIE Stadium (25,000) | 3.9% | 48% | Rod Laver Arena (14,820) | 28% | 97% |
| Jubilee Oval (24,000) | 15% | 83% | John Cain Arena (10,300) | 32% | all |
| Ocean Protect Stadium (22,000) | 1.7% | 12% | Sidney Myer Music Bowl (10,000) | 38% | all |
| the 14 Sydney grounds with a station | 0.2 to 69% | 12% to all | the 7 Melbourne ones | 3.6 to 38% | 62% to all |

Accor Stadium and Ocean Protect Stadium stay low: each has one station for its whole crowd (19 and 6 ways out). Two
counts went past the whole (Tennis Centre 109%, Wentworth Park 102%): a link both of whose ends are one station's nodes
takes its share of a pulse each way. That is older than today, small, and left as it is.

### A ground's crowd (97ed9ac)

- A pulse with a `span` (read as `until` was, until the contract's type has it) is people leaving the station from its
  time for that many seconds: no `PULSE_DELAY`, since L's time is when they leave. They are added to the density of each
  stream leaving the station's nodes while the span lasts, at the moment the densities are worked out for and at the
  minute their slope looks ahead to, so the crowd comes onto a link over a minute at the pass that begins it and leaves the
  same way at its end.
- As many as the stream holds at 0.85 to a place with its own people, and no more: the span is not stretched to fit.
- Not skipped at 900 s past its time while the span lasts. No pulse of its own on the stream: a train's pulse keeps the
  slot, and its people come out among the crowd.
- The panel names the crowd (its `why`) on a link it leaves by while the span lasts and its people walk the link.
- Tests: `tests/people-crowd.test.ts`, five, four failing before (the fifth, that a train keeps the slot, guards).
- Cost: nothing in a frame; in the densities' pass, a pass over the 7 tiles around the MCG's 16 stations with a train at
  each takes 12.1 ms, and 10.6 ms with the ground's crowd at each as well (11.3 ms with no pulse), after 1c9da5a.

### Pulses found by node (1c9da5a)

Every pulse walked every stream of every loaded tile to find the links leaving its station's nodes, and did so again for
every tile written. My earlier measurements used readings with no pulses, and missed it. With a reading like L's (400
pulses at stations across the city, the last ten minutes' vehicles), a pass over the tiles around each centre took:

| | Tiles | No pulse | 400 pulses, before | 400 pulses, after |
|---|---|---|---|---|
| Sydney | 24 | 21 to 23 ms | 15.1 s (0.63 s a tile) | 23 ms (0.95 ms a tile) |
| Melbourne | 25 | 47 to 53 ms | 53.5 s (2.1 s a tile) | 47 ms (1.7 ms a tile) |

Each tile now keeps its ways out of a marked node by node when it loads, and a pulse none of whose nodes is in the tile
being written is passed over at once. No page has drawn pulses from a live reading yet, so no visitor has met it; the
staged passes measured earlier today stand, since a reading's pulses now add nothing to a tile's work. Test:
`tests/people-pulse-index.test.ts`, two (the first fails before: 15,862 visits to streams where at most 462 are allowed).

## Stops at one lane, a link left both ways counted once, and paths walked for their own sake (8 December 2026)

The orchestrating session took the cut for stops (the reach up close is the look Viveka has seen and liked, and a tram's
or a bus's people fit a lane), asked that a link left both ways at one station take its share once, and asked for the
panel's words on paths walked for their own sake, which carry a source of their own in movement.json with a record of
its own. Nothing is pushed, merged or deployed.

| Commit | What |
|---|---|
| e7e9b93 | a stop's way out has one lane at 3.2 m; a station's and a wharf's keep the full room |
| 42c5f27 | a link both of whose ends are one station's nodes takes its share of a pulse once, split between its ways |
| 7735da8 | on a path walked for its own sake, no word of how busy: people come here to walk, and the model draws too few |
| (this commit) | this section |

`npm test` gives 443 passed and 91 skipped; with `CITY=melbourne`, 609 passed and 43 skipped. The typecheck is clean.

### Stops at one lane (e7e9b93)

- Out of a node the bake marks as a stop (byte 6, mark 2) the places are twice the smallest gap apart (3.2 m for walkers,
  6 m for runners) in one lane, whatever the way's width; out of a station or a wharf they stay as close as the smallest
  gap, along and across (899a9c0). A busy way's week may space its places closer still, as before.
- Tests: `tests/people-room.test.ts` has a new test, failing before (the stop's gap was 0.50 of this). Its tram test now
  says what holds at the fixture's stop, which has one way out: a bus's 30 come out in the page's 90 s and a tram's 60 in
  160 s, where the week alone took 26 minutes.

**The reach up close**, Melbourne's and Sydney's phone windows at their centres (the views of "The cost" above), the
people's build without the room (5457e9b), the room whole (899a9c0) and the cut (e7e9b93), one pass at load 6 to 7:

| Tier | Melbourne: without, whole, cut (m) | Slots | Sydney: without, whole, cut (m) | Slots |
|---|---|---|---|---|
| high | 383, 329, 360 | 210,073, 228,169, 219,362 | 346, 307, 323 | 130,012, 144,326, 137,389 |
| medium | 332, 272, 317 | the same | 293, 273, 280 | the same |
| low | 241, 211, 241 | the same | 241, 234, 237 | the same |
| mini | 174, 174, 174 | 144,870, 160,388, 152,839 | 174, 174, 174 | 128,167, 142,072, 135,307 |

In Melbourne the cut gives back 57 to 75% of the reach the room took at high and medium, and all of it at low; in
Sydney 35 to 43% at each tier. What is left is the stations' and wharves' room. In the same pass the people cost the
same with or without the room or the cut, tier by tier (p10, people on − off: Melbourne +0.08 to +0.12 ms at high,
+0.15 to +0.16 at medium, +0.02 to +0.04 lower; Sydney +0.21 to +0.23 at high, −0.04 to −0.02 at medium, −0.00 to
+0.03 lower). Sydney's high tier
was 13 to 15% of a 1.34 ms frame in this pass for all three builds: the people's own cost at that load, not the room's
(+0.15 to +0.18 ms, 7 to 8%, in the passes above).

**What is drawn at the stops** (entries of stations.json whose every way out is a stop's: Sydney 125 of 364, Melbourne
1,062 of 1,327), on the model's written third bakes, at 0.85 to a place at most, each link counted once (42c5f27):

| In the page's 90 s | Sydney: without the room, whole, cut | Melbourne: without the room, whole, cut |
|---|---|---|
| A bus's 30, median stop | 97%, all, all | 14%, all, all |
| A tram's or bus's 100, median stop (quartiles with the cut) | 61%, all, all (78% to all) | 4%, all, 78% (62% to all) |
| 300, median stop | 25%, 95%, 72% | 1%, 56%, 31% |
| Stops where 30 come out wholly | 57, 125, 124 of 125 | 31, 1,061, 997 of 1,062 |
| Stops where 100 come out wholly | 20, 110, 82 of 125 | 7, 852, 294 of 1,062 |
| Ways out of a stop, median (quartiles) | 4 (2 to 8) | 2 (2 to 4) |

A stop's one lane holds about 33 people a way out in 90 s (3.2 m apart at 1.4 m/s, 0.85 to a place), so a Melbourne tram
stop's two ways hold about 65. The stations are as with the room whole: a train's 300 at the median station, 83% in
Sydney and 93% in Melbourne (Sydney's 198 stations and Melbourne's 215, stops left out).

**The grounds**, in their 35 minutes, the room whole and with the cut, each link counted once:

| Sydney | whole | cut | Melbourne | whole | cut |
|---|---|---|---|---|---|
| Accor Stadium (83,500) | 15% | 15% | Melbourne Cricket Ground (100,024) | 62% | 51% |
| Sydney Cricket Ground (43,649) | 37% | 37% | Marvel Stadium (56,771) | 93% | 72% |
| CommBank Stadium (30,000) | 74% | 57% | AAMI Park (30,050) | 73% | 65% |
| Belmore Sports Ground (25,000) | 18% | 18% | Lakeside Stadium (15,000) | 90% | 66% |
| ENGIE Stadium (25,000) | 48% | 48% | Rod Laver Arena (14,820) | 97% | 87% |
| Jubilee Oval (24,000) | 83% | 78% | John Cain Arena (10,300) | all | 93% |
| Ocean Protect Stadium (22,000) | 12% | 12% | Sidney Myer Music Bowl (10,000) | all | all |
| Tennis Centre (10,000), Wentworth Park (10,000) | all | all | | | |

Counted once, the room whole gives a little less than the table under "What is drawn now" above (AAMI Park 73% for 78%,
Marvel Stadium 93% for 94%), and Tennis Centre and Wentworth Park are all of their crowd, not 109% and 102%. With the cut
the grounds served by tram stops lose a tenth to a quarter of their crowd's share; Sydney's grounds are served by
stations, but for CommBank Stadium's and Jubilee Oval's stops.

### A link left both ways counted once (42c5f27)

A link both of whose ends are one station's nodes (a platform's two ends, a stop's two sides) is a way out each way.
Each way took the link's whole share of a pulse, so the link drew twice its people. Its share is now split between its
ways, for a vehicle's people and a ground's crowd alike. Test: `tests/people-pulse-both-ends.test.ts`, three, two
failing before (200 people drawn for a train's 100, 600 for a crowd's 300; the third, that both ways are ways out,
guards). In Sydney 34 of the 125 listed stops and 15 of the 198 stations have such a link; in Melbourne 33 of 1,062 stops and 23 of 215 stations.

### Paths walked for their own sake (7735da8)

On a link whose walking week is estimated and whose source in movement.json carries a record of its own (M's round:
`fit` with `sites`, `withinTwo` and `median`, model over count; read in the page by `sourceFit` until the contract's
type has it, as `span` and `until` were), the panel gives no word of busy, steady or quiet. A draft for Viveka, under her
rules (also in the notes folder, `own-sake-words-R.md`, with two other ways to say the line):

- The line: "People come here to walk. The model draws too few."
- "How this is known" unfolds, as a street's: the model's figure and range; "It rests on the travel survey's walks for
  recreation, from homes to the nearest park, foreshore or promenade path (*the source's name*)."; and the record: "At 1
  of 6 counted paths like this one the model came within a factor of two; typically it gave about an eighth of the
  count." (Sydney, M's median 0.13; Melbourne's 6 of 16 and 0.41 read "about two fifths".) The share is a fraction of
  three tenths or fewer where one comes within 6%, else a percentage, or "about 1.6 times" over the count.
- Riders on such a path, a counted or corrected walk, and a source with no record keep the words they had.
- Test: `tests/people-own-sake.test.ts`, five, three failing before (the line, what unfolds, the share in words; the two
  others guard what keeps its words). Built against a fixture; the weeks follow M's review. Whether the figures drawn on
  these paths should be marked too (nothing, by default) is for the sheet.

## How it is known, unfolded, and the record as M writes it (8 December 2026)

The orchestrating session asked that the `how` M now writes in movement.json be shown under "How this is known", and that
`sourceFit` be checked against M's field names. Nothing is pushed, merged or deployed.

| Commit | What |
|---|---|
| cce4500 | on an estimated link, the `how` that applies to it (the source's own where the source carries a `fit`, else the mode's `fit.<mode>.how`) a line of its own, last, once; nothing where it is absent or empty; the source's record read as M's `shapes.ts` writes it |
| (this commit) | this section |

Tests: Sydney 447 passed (91 skipped), Melbourne 613 passed (43 skipped), typecheck clean.

- **The how.** Under "How this is known" on an estimated walk or ride, after the model's record: the mode's `fit.walk.how`
  or `fit.ride.how`, or on a path walked for its own sake the source's own `fit.how` and not the mode's. Capitalised and
  given a full stop where M's sentence has none; the same sentence twice on one link is given once. A counted or
  corrected link unfolds nothing, as before.
- **The record as M writes it.** M's `shapes.ts` (branch at b148327) has `fit?: SourceFit` on a source, `SourceFit` being
  `{ sites, withinTwo, withinThree, median: number | null, how }`. The names the page read (`sites`, `withinTwo`,
  `median`) are M's; two things differed and are mended: `median` may be null (the page fell back to busy, steady or
  quiet; it now gives the line and the record without "typically"), and a source with a record of no sites gave the
  same fall-back (it now gives the line and no record). `withinThree` is read and not said. After M merges, the page's
  local `SourceFit` can give way to the contract's.
- **The share in words.** M's third bake moved Sydney's median from 0.13 to 0.289, which read "about two sevenths of the
  count". A fraction of two or three parts (two fifths, three tenths) now comes only in thirds, quarters, fifths or tenths: 0.289 reads "about three tenths
  of", 0.43 "about 43% of". Melbourne's 0.507 reads "about half".
- Tests: `tests/people-own-sake.test.ts` has four more, all failing before (the share's fractions; M's record with a null
  median and with no sites; the mode's how on a street and riding's beside it; the source's own how, not the mode's), and
  a fifth guarding the absent, empty, counted and corrected cases.

**What the panel unfolds with M's third bake** (b148327's `bake9-city`, read and not written; the fixture's link at 40 an
hour):

- A street in Sydney: the model's figure; what it rests on; "At 2 of 5 counted streets carrying under 300 people a day,
  kept out of its fit, the model came within a factor of two."; then M's sentence, "In Sydney's centres the model lays
  more walking than the New South Wales Household Travel Survey records, adding 45% to the city's walking by the
  survey's measure, because the street counts find more people on foot there." Melbourne's says 156%.
- A path walked for its own sake: "At 1 of 6 counted paths like this one the model came within a factor of two;
  typically it gave about three tenths of the count." (Melbourne: 7 of 16, about half), then the source's `fit.how`. In
  bake9 that is still the test's own note ("the model at the counts named for a park, a foreshore or a promenade, never
  in the fit, … not sound by the rule: …; set before the test"), not a sentence for a visitor, and `fit.ride.how` is the
  test's method in four terse sentences. The panel shows what the file says; the visitor's sentences are M's to write.

## The walking sheets from the model's weeks, and the panel said once (8 December 2026)

The orchestrating session asked for the line on a path walked for its own sake to follow its record, for that panel to
say each thing once under Viveka's rules, and for the walking-only sheets of both cities from M's new weeks. Nothing is
pushed, merged or deployed.

| Commit | What |
|---|---|
| e298bf1 | "The model draws too few" only where the source's median is under 0.9 ("People come here to walk." at 0.9 or more, or where it cannot be taken); the how before the record it explains; the source not named again where it is the model or the walks for their own sake; counts under ten in words; a record where the model missed every count says so |
| e4354a7 | what the walks rest on said once: the source's own sentence where it has one (bake11's says the model lays these walkers from the survey's walks for recreation), else the page's |
| 84a6a46 | where no neighbourhood holds a link (the Harbour Bridge, over water), its panel opens with the title alone, not "Path" and then "Path" |
| (this commit) | this section |

Tests on e4354a7: Sydney 450 passed (91 skipped), Melbourne 616 passed (43 skipped), typecheck clean. 84a6a46 is in the
panel's markup, which no test builds: checked by rendering the bridge's panel again (it now reads "Path" once).

**The panels as they read with bake11**, top to bottom, Sydney on Thursday at 12:30 pm (the sheets' panels; "How this
is known" unfolded where there is one; "·" separates the panel's lines):

- **A path walked for its own sake** (East Esplanade Park, Manly Cove): Manly · Path · Mapped in OpenStreetMap, 1.8 m
  wide. · People come here to walk. The model draws too few. · *How this is known:* The model gives 120 to 240 people an
  hour on foot on a weekday at 12:30 pm, and about 2,300 across an average weekday. · The model lays the walkers on
  these paths from the walks for recreation that the household travel surveys of New South Wales and Victoria record,
  and keeps the counts on them apart from its fit, as a test. · At three of seven counted paths like this one the model
  came within a factor of two; typically it gave about two fifths of the count. · Simulated · estimated
- **A street, estimated** (Milsons Point): Milsons Point · Footpath · Mapped in OpenStreetMap, 1.8 m wide, 12% grade. ·
  Steady on foot at this hour. Estimated by the model. · *How this is known:* The model gives 92 to 180 people an hour
  on foot on a weekday at 12:30 pm, and about 2,200 across an average weekday. · It rests on the homes, jobs, shops and
  stations within reach, and on how the network leads people past this footpath. · The model is fitted to walking
  counted on streets in the City of Sydney and two other councils, where the counts find more people on foot than the
  New South Wales Household Travel Survey records: it lays one short walk a day about a centre for each person who
  comes to it to work, to shop or eat, or off public transport, as many as the counts bear out where they are made and
  an assumption elsewhere. Over the whole city the model walks 1.6 times the kilometres the survey records. · At 15 of
  27 counted streets carrying 1,000 to 3,000 people a day, kept out of its fit, the model came within a factor of two.
  · Simulated · estimated
- **A street, counted** (the Harbour Bridge's path, with 84a6a46): Path · Mapped in OpenStreetMap, 1.8 m wide, on a
  bridge. · About 568 people an hour on foot on a weekday at 12:30 pm, as City of Sydney, walking count surveys counted
  here (2026-03). · Simulated · observed
- **A path, tied** (the Opera House forecourt, tied by bake11's rule): Sydney · Path · Mapped in OpenStreetMap, 1.8 m wide. ·
  Between 5,000 and 9,900 people an hour on foot on a weekday at 12:30 pm: the model, corrected to City of Sydney,
  walking count surveys nearby. At 80 of 119 counted streets the model comes within a factor of two. · Simulated ·
  estimated, tied to a count

Melbourne's read the same way with its own numbers and M's sentences (St Kilda: "Victoria's household travel survey",
"At six of 27 counted paths like this one … about three tenths of the count"). Sydney's sentence names the surveys of
New South Wales and Victoria, Melbourne's Victoria's alone: M's to check.

The record is said once on the path. The reviewer's reading was of the plan tip, where the page's "It rests on the
travel survey's walks for recreation …" and M's sentence both said what the walks are laid from, and in bake9 and
bake10 M's `how` was the test's note about the counts kept out of the fit. Since e4354a7 the page's line gives way to
M's sentence, and since e298bf1 the record follows it. M's sentence says the counts are kept apart as a test; the
record gives that test's result. What is still said twice, for the orchestrating session to weigh:

- On a street, the page's "It rests on the homes, jobs, shops and stations within reach" and M's "comes to it to work,
  to shop or eat, or off public transport" say the same thing in different words. Once bake12's sentence is written
  (its figures of walks a person change), the page's line can keep only what M's does not say ("It follows how the
  network leads people past this footpath"). Held until then.
- "Estimated by the model." in the line and "estimated" in the foot. The foot is on every panel and every basis.
- A counted street names its source as the registry writes it, "as City of Sydney, walking count surveys counted
  here". The comma is in the source's name.

**The sheets** are in the orchestrating session's notes folder, `sheets-R/walking/index.html`, not committed (6.7 MB).
Walking only, the riding layer off; Thursday 10 December 2026 at 12:30 pm and 9:00 pm; the laptop's window at 2×, high
tier, headless Chrome on the GPU; drawn from M's bake11 (Sydney v 8aee41f352, Melbourne v 7d3daa594c), whose tiles and
weeks are bake10's to the byte (only movement.json's sentences differ: the clean views were drawn on bake10's files, the
panels on bake11's); the page at e4354a7. Each sheet says so.

| Scene | Sydney | Melbourne |
|---|---|---|
| The centre, 1.5 km and 220 m | Pitt Street Mall | Bourke Street Mall |
| Counted beside estimated, panels unfolded | the Harbour Bridge's pedestrian path (counted at its south end) and a footpath at Milsons Point, North Sydney, 500 m on | Lonsdale Street at Spring Street (the City's counter) and a footpath in Fitzroy, City of Yarra, 670 m on |
| A path walked for its own sake, panel unfolded | a path in East Esplanade Park on Manly Cove | St Kilda foreshore by Luna Park's entrance |
| A suburban centre, 1.2 km, 250 m and a panel | Parramatta, Church Street's mall | Box Hill's mall |
| The Opera House forecourt, marked waiting on the 10.9 million visitors a year | 600 m, 250 m and a panel | |

What choosing them found:

- **The places first named for the path walked for its own sake are tied, not estimated.** Glebe Foreshore, Hyde Park,
  Southbank Promenade and Birrarung Marr lie where the councils' counts reach, so their walking is tied to a count and
  their panels give a corrected range; the paths' source is named only where no count reaches. Sydney's busiest such
  path is at Manly Wharf, about 16,000 a day, where the ferry's passengers walk under the panel's "People come here to
  walk".
- **No estimated street lies beside a counted one in either centre**: every link there is counted or tied, and the
  estimated links within 150 m of a counted one carry under 30 people a day (Sydney) or are stubs a few metres long
  (Melbourne). Each pair is drawn across a council line.
- **The Opera House.** Sydney's busiest walking link (about 88,000 a day, tied) is a path the map puts in a tunnel under
  the podium, and no one is drawn in a tunnel, so the busiest figure is never seen. The forecourt's open-air links carry
  4,500 to 9,000 people an hour at 12:30 pm (tied to the count on Circular Quay East, 250 m off) and are drawn as a
  dense stream along each link's line from the Quay to the steps, not across the plaza. The forecourt's mall links also
  carry riders (about 19 a day), and the panel speaks of every mode on a link whatever the layers, so the sheet's panel
  is the open-air path beside them, which carries none.
- The panel describes riders on a link with the riding layer off. On these sheets the Opera House's mall and Manly
  Beach's promenade (a shared path, first chosen for Sydney's path walked for its own sake) would have shown it, so each
  sheet takes a link without riders; whether the panel should follow the layers is a question for the plan, not done
  here.

### For bake12

The orchestrating session holds the final render for M's next bake: the week moves (the Opera House forecourt's
visitors laid once, about 58,000 a day for 88,204; `tied` where the counts carry at least half of a link's correction,
not a tenth; street footpaths in pocket parks off the paths walked for their own sake, the Bay Trail beside Beach Road
back on them), and walking's sentence changes. Everything is drawn again from bake12; the scenes stand, with these
additions, chosen on bake11 and to be checked on bake12:

- **A street tied to a count**, a third panel beside the counted and the estimated. Melbourne: a footpath 54 m from
  the Lonsdale Street–Spring Street counter, in the counted panel's own view (`p0_0` link 3262, about 8,200 a day).
  Sydney: The Rocks, where the tied links nearest the bridge are, 120 to 140 m from a count (`p-1_1` link 1494, about
  5,500 a day, or 224, about 3,900); the City's tied links between the bridge's count and Milsons Point carry under
  150 a day.
- **The Opera House forecourt** becomes estimated, so its panel unfolds "How this is known".
- **The Bay Trail at Brighton** (Melbourne). It is a shared path. In bake11 it carries 700 to 1,300 riders a day and
  50 to 250 walkers, partly already from the walks for their own sake. Its panel speaks of the riders whatever the
  layers, as Manly Beach's promenade does ("Quiet riding at this hour. …"). The view can be drawn with the riding
  layer off; its panel cannot leave the riders out.

## The panel follows the layers, a count as a citation, the page for Viveka, and the forecourt's room (8 December 2026)

The orchestrating session moved the final render to M's bake13 and asked for four things meanwhile. Nothing is pushed,
merged or deployed.

| Commit | What |
|---|---|
| aaf70e4 | a link's panel describes only the modes the map draws; a count is a sentence and its source a citation after it, with the month in words |
| (this commit) | this section |

Tests on aaf70e4: Sydney 461 passed (91 skipped), Melbourne 627 passed (43 skipped), typecheck clean.

### The panel follows the layers (aaf70e4)

`describeLink` takes the modes shown, and `linkWords` passes `walk: on.walk || on.flow, ride: on.ride || on.flow`: a
mode whose layer is off is not described, and under the flow layer, which colours a link by everyone on it, both are. A
crowd is people on foot, so it goes with walking. The basis at the foot is that of what is described (a counted walk
beside an estimated ride reads "estimated" with walking off). With neither layer on the panel says "Nobody is drawn
here." The panel refreshes every 0.9 s and the page sets `people.on` from the layers every frame, so a panel left open
follows a switch within a second. On a walking-only sheet a shared path's panel now speaks of the walkers alone, so
Manly Beach's promenade and the Bay Trail at Brighton can be shown with their panels.

### A count as a citation (aaf70e4)

- Counted: "About 568 people an hour on foot on a weekday at 12:30 pm. Counted here: City of Sydney, walking count
  surveys, March 2026." With a source but no date, the name alone; with no source, "…, counted here."
- Tied: "Between 4,900 and 9,900 people an hour on foot on a weekday at 12:30 pm: the model, corrected to the counts.
  Counted nearby: City of Sydney, walking count surveys, March 2026. At 80 of 119 counted streets the model comes within
  a factor of two." With no source, "…corrected to counts nearby."
- An estimate that rests on a count source would end its "It rests on …" sentence and cite the source after it
  ("Counted nearby: …"). In bake11 no estimated week in either city has a count source, so this is never seen.
- `asofWords`: "2026-03" is "March 2026", "2026" itself, anything else as written. Every source in both cities is dated
  year-month.

Tests: `tests/people-panel-words.test.ts`, eleven, ten failing before (the guard, both layers on as before, passing).
Six tests elsewhere read the old shapes and now read the new (`people.test.ts` three, `people-push.test.ts` one,
`people-own-sake.test.ts` two).

### The forecourt's room

What the page knows of a link's room is in the tile: its kind, its width (byte 4, quarter metres; 0 for unknown, then
the kind's default), and whether it is mapped, lit, on a bridge or in a tunnel. Nothing marks a link as lying in a
plaza. The forecourt's open-air paths (`p0_1` links 252 to 255) are `path`, 1.75 m wide: the bake's default for a
footway (`PATH_W` 1.8, to the quarter metre), not a tag. Walkers on a link under 6 m wide that is not a mall or a
crossing keep within 0.4 of its width, a quarter of the width left of its line (`band` in people-plan.ts): 0.7 m here.
Hence the column.

The bake already widens a pedestrian street (`highway=pedestrian`) inside a plaza area to its share of the area
(paths.py: cross-sections every 2 m, halfway to each other line crossing the area, twice the nearer side, at most
63.75 m). The forecourt's mall link 121 is 15.25 m wide, and its walkers spread over 0.7 of that. The footpaths across
the forecourt are not given a share.

Two ways to spread them:

- **From N's bake** (the better): give a footway or path lying mostly inside a plaza area the same share a pedestrian
  street gets. The tile's width carries it. The page spreads walkers on anything 6 m wide or more over 0.7 of its
  width, with more lanes and the same people, and needs no change. Sampled from the ground tile `g/0_1`, the paving under
  link 255's middle reaches 160 m to one side and 25 m to the other, so its share would be some tens of metres, less
  what the forecourt's other paths take.
- **From the ground, in the page**: the ground tile's overlay triangles carry each area's class (plaza, footpath paving,
  park), and the page could look, when it builds a tile's people, how far the same paving reaches either side of each
  walking link and widen the band to it. That needs the ground tile's arrays on the CPU when the plan is built (the
  page frees them once the GPU has them, `once` in tiles.ts), a plan built again when the ground tile arrives after the
  people's, and a rule for which classes are open ground (a street's footpath paving is the same class as the
  forecourt's). It is more work, and it guesses what the bake knows.

No change is made until the orchestrating session and N choose.

### The page for Viveka

`sheets-R/walking/index.html` in the notes folder is now written to her: what each sheet shows and what she is asked
to judge, a list of what is known to be wrong and being mended at its head (the orchestrating session's four so far,
the final list with bake13), each panel's words copied under its pictures, and the bake and the page's commit once at
the foot. Its words are in `sheets-R/walking-src/scenes.json`, and the composer beside it leaves out a row until its
pictures are drawn: each pair's footpath corrected to the counts, Manly Beach's promenade and the Bay Trail at Brighton
come with bake13. The pictures on it now are bake11's, with the page at e4354a7; everything is drawn again from bake13.

## Up to the plan branch, and the contract's SourceFit (8 December 2026)

The orchestrating session merged the model into the plan branch (6d6267f, on N's car park rule a2dc55a and this
branch's d01194a) and asked that the page's own `SourceFit` give way to the contract's when this branch next came up to
the plan branch. Nothing is pushed, merged elsewhere or deployed.

| Commit | What |
|---|---|
| a7cfc4f | the plan branch at 7e78429 merged into this branch, with no conflict (of the files this branch touches, only `shared/movement/shapes.ts` came in changed, and this branch never edited it; `package.json` unchanged) |
| a704119 | `sourceFit` returns the contract's `SourceFit` (`shared/movement/shapes.ts`); the page's own interface is gone. The reader still checks the record's fields and gives a median of 0 or none as null, and fills `withinThree` and `how` where a file written before the contract lacks them |
| (this commit) | this section |

Tests after the merge, on a704119: Sydney 619 passed (123 skipped), Melbourne 777 passed (82 skipped), typecheck clean;
the plan branch brings its own tests.

The contract's fields are those the page read (`sites`, `withinTwo`, `median`), with `withinThree` and `how` required
there where the page took them as optional. Nothing else differed.

The page's list of what is known to be wrong now also says St Kilda's foreshore and the Bay Trail at Brighton are drawn
nearly empty, and that Manly's Corso is drawn too quiet. The sheets' bake moves the paths again: a path is walked for
its own sake only where less than half its walking is on its way to a stop or a place visitors go, so the Opera House
forecourt, Manly wharf's forecourt and the station's ramp at Milsons Point will read as streets do, while Manly Cove's
park path keeps "People come here to walk." The scenes stand; their panels are drawn again from that bake.

## The walking sheets from bake13 (8 December 2026)

The orchestrating session named M's bake13 the sheets' bake (Sydney 045d297668, Melbourne 841dd670d5, in M's worktree,
read only). The sheets are drawn from it with the page at cfdce11. Nothing is pushed, merged elsewhere or deployed.

| Commit | What |
|---|---|
| cfdce11 | on a path walked for its own sake, the page's line on what the walks rest on stays beside the source's sentence: bake13's `how` says only that the counts on such paths are kept apart from the fit as a test, so e4354a7's rule (the source's sentence in place of the page's line) would have dropped what the walks rest on. Test red first |
| (this commit) | this section |

Tests on cfdce11: Sydney 619 passed (123 skipped), Melbourne 777 passed (82 skipped), typecheck clean.

The page is `sheets-R/walking-bake13/index.html` in the notes folder, with its 56 pictures beside it; its words, the
composer and the shot lists are in `sheets-R/walking-bake13-src/`. It opens with what she is asked to judge and what is
known to be wrong and being mended, then each city's scenes by day (12:30 pm) and at 9 pm, each panel's words under its
pictures, and the bake and the page's commit once at the foot.

### The links drawn

| Scene | Sydney | Melbourne |
|---|---|---|
| counted | p0_1:131, the bridge's path (City of Sydney walking count) | p0_0:3503, Lonsdale Street at Spring Street (City of Melbourne counter) |
| corrected to the counts | p-1_1:1494, a footpath in The Rocks | p0_0:3262, a footpath 100 m from the counter |
| estimated | p0_2:1764, a footpath at Milsons Point | p1_0:3093, a footpath in Fitzroy |
| walked for its own sake | p6_7:487, Manly Cove by the wharf (about 1,600 a day); p7_7:944, Manly Beach's promenade | p1_-6:1936, beside Luna Park; p1_-11:94, the Bay Trail at Brighton |
| suburban centre | p-19_5:2069, a path across Parramatta Square | p14_-1:1486, Box Hill's mall |
| forecourt | p0_1:255, the forecourt's busiest path in the open (about 40,000 a day; p0_1:424, about 56,000, runs under the podium) | |

bake13 moved two of bake11's own-sake picks to the model (Manly's p7_7:1060 and St Kilda's p1_-6:2062 now read as
streets do), so p6_7:487 and p1_-6:1936 replace them: the busiest links nearby that still name the walks' source.

### What the render found

- **Parramatta's near view looked into a tower** at azimuth 24, as it did on bake11's draft. It is now drawn from
  `[-18890, -5803, 300, 200, 70]`. Six poses were tried; this one shows the square and its walkers.
- **The link is not Church Street's mall.** OpenStreetMap puts it on an unnamed `highway=pedestrian` way (941166989)
  inside Parramatta Square's area (722370772), by the station. The scene now says "A path across Parramatta Square".
- **Parramatta Square has the forecourt's trouble.** The way is mapped 5 m wide, so its walkers keep to a band of
  3.5 m, on plaza ground that reaches 23 m to one side and 35 m to the other. The page's list now names the square with
  the forecourt. The forecourt's paths take the 1.75 m default; this way has a mapped width, so whether the network's
  next build gives it the square's room is for N to say.
- **Melbourne's corrected footpath stood in tower shadow** at azimuth 0. It is now drawn from
  `[744, -434, 220, 90, 55]`, which shows the footpath and its walkers in the open.
- **No outline marks the selected link** in any panel picture. bake11's sheets have none either: the harness selects
  through `lb.app.select`. Not chased.

### The panels as drawn

No panel speaks of riders (the one match for "rid" is "on a bridge"). The forecourt's panel reads as estimated ("Busy
on foot at this hour. Estimated by the model."). Every panel for a path walked for its own sake unfolds to four
sentences. A path and a street, top to bottom, at 12:30 pm:

> **Manly · Path** — Mapped in OpenStreetMap, 1.8 m wide, lit. — People come here to walk. The model draws too few. —
> *How this is known:* The model gives 110 to 220 people an hour on foot on a weekday at 12:30 pm, and about 1,600
> across an average weekday. It rests on the travel survey's walks for recreation, from homes to the nearest park,
> foreshore or promenade path. The counts on paths through parks and along the shore are kept apart from the model's
> fit, as a test. At all four counted paths like this one the model missed by more than a factor of two; typically it
> gave about a seventh of the count. — Simulated · estimated

> **Milsons Point · Footpath** — Mapped in OpenStreetMap, 1.8 m wide, 12% grade. — Steady on foot at this hour.
> Estimated by the model. — *How this is known:* The model gives 93 to 190 people an hour on foot on a weekday at
> 12:30 pm, and about 2,200 across an average weekday. It rests on the homes, jobs, shops and stations within reach,
> and on how the network leads people past this footpath. The model is fitted to walking counted on streets in the
> City of Sydney and two other councils. […] Over the whole city the model walks 1.6 times the kilometres the survey
> records. At 15 of 28 counted streets carrying 1,000 to 3,000 people a day, kept out of its fit, the model came
> within a factor of two. — Simulated · estimated

Melbourne's record on such paths reads "At six of 22 counted paths like this one the model came within a factor of
two; typically it gave about 27% of the count."

### Two lines of the page made true of what the model lays (8 December 2026, night)

The orchestrating session read the bake13 sheets and found two of the page's own lines untrue of what the model lays.
5d8c5d3 changes both, tests red first (four failed before the change):

- **On every estimated link** the list now names the places people visit: "It rests on the homes, jobs, shops,
  stations and places people visit within reach, and on how the network leads people past this footpath." On the
  Opera House forecourt the places people visit lay 98% of the walking (the House's 10.9 million visitors a year, in
  M's `shared/movement/sydney/visitors.json`).
- **On a path walked for its own sake** the line is the street's, with the strolls added: "It rests on the homes, jobs,
  shops, stations and places people visit within reach, on how the network leads people past this path, and on the
  travel survey's walks for recreation to the nearest park, foreshore or promenade path." The model's reviewer measured
  recreation at about a third of the walking on the links that name the paths' source; the rest is the same walks as
  any street's. One test pins it as the street's line with the strolls added.

Tests on 5d8c5d3: Sydney 619 passed (123 skipped), Melbourne 777 passed (82 skipped), typecheck clean.

On a shared path with both layers on, the riders' line and the walkers' now open alike, and the walkers' adds the
strolls; each is under its own mode's figure. The sheets show walking alone, so she does not see the pair.

The panel shots are drawn again at 5d8c5d3 (the estimated, the paths', Parramatta's, the forecourt's, Box Hill's,
both cities, day and evening). The views without a panel stand from cfdce11, which differs only in the panels' words.
The forecourt's scene now says, in its own words, that nearly all its walkers are the Opera House's visitors, laid from
10.9 million a year.

**Parramatta Square's twenty marks are the flow, one mark a person.** A mark stands for four only once a figure would be
under 3 px tall; at 300 m one is about 14 px. At 1,700 to 3,400 people an hour, walking at 1.34 m a second, the 27 m
link holds 10 to 20 at a time, one person every 1.5 to 3 m. In the near view about fifteen walkers lie along some 36 m
of the line, where the flow gives about 18. The scene now says so.

### The reviewer's findings on the page (8 December 2026, night)

bake13 passed its review. The page's list of what is known to be wrong now carries what the reviewer found, in words
only; no picture changed. The additions: busy paths that still say "People come here to walk. The model draws too few."
where the model fills them with a centre's walkers (Orrs Walk at South Wharf, 12,790 a day; the pocket parks at Smith
and Arthur Streets; Yarra Park's avenues; about 2 km of such paths carry 3,000 or more a day); a footpath whose words
change from one stretch to the next where the walking to a station crosses half of what it carries (Olympic Drive at
Bradfield Park); Fitzroy, Box Hill, Parramatta and Manly as estimates the counts do not reach (all 128 of Melbourne's
counts in the City of Melbourne, 109 of Sydney's 114 in the City of Sydney). Manly's Corso now has its figures (3,359 a
day mid-mall against 18,088 at the wharf), and St Kilda's foreshore and the Bay Trail theirs (20 to 540 and four to 220
a day, with a few stretches saying "Quiet" in place of the path's words). The forecourt's busiest link is given as
56,489 a weekday. Manly's sheet asks her whether a path should say "People come here to walk. The model draws too few."
only where the model's word would be Quiet or Steady, and read as a street does where the model already draws it Busy.

Of these figures, those this branch could place in bake13 agree: 18,088 on the wharf forecourt's busiest path, 3,359 on
a footpath of the Corso, about 540 and 120 a day on the St Kilda and Brighton links drawn.

## The walking sheets from bake17 (9 December 2026, afternoon)

The sheets are drawn again from the model's `bake17-city4` (seed 1; Sydney `v` 232776a50a, Melbourne 77185546d1; N's
fourth network with the plaza rule), copied out of M's worktree into the scratchpad, never written there. The branch was
brought up to the plan branch at 11da592 first (a fast-forward), so the page that draws them is the page that would
deploy; the plan branch changed nothing under `web/` since 75fc2cf. Page:
`sheets-R/walking-bake17/index.html` in the notes folder (64 pictures, half size); sources beside it in
`sheets-R/walking-bake17-src/` (`scenes17.json`, `compose17.py`, `syd17.json`, `mel17.json`).

| commit | what |
|---|---|
| 5a1d4ce | Riders off the road keep within 1.5 m of a link's line (`band`, RIDE_LAT), as on a link 6 m wide. Test first (`tests/people-band.test.ts`). |

Tests at 11da592: Sydney 620 passed (139 skipped), typecheck clean. Melbourne 825 passed and one timed out at 120 s:
Q's `quality-portal` (an empty answer at each poll of an hour), run while Chrome drew the sheets and Q's reviewer ran six
mutation workers on the same file with a 600 s timeout. No page code is in it.

**Same scenes, same cameras and hours** (12:30 pm and 9 pm on Thursday 10 December). Four panels' links have new ids on
the fourth network and are picked by place: Sydney's counted path `p0_1:129` (was 131), the forecourt's `p0_1:253`
(255), Melbourne's counted footpath `p0_0:3498` (3503) and tied footpath `p0_0:3257` (3262). Each has the same line,
kind and length as before.

**What changed that a visitor would notice, set beside the 8 December picture with a line:**

- *Milsons Point at 9 pm* reads Quiet where it read Steady: about 1,700 a weekday against 2,200, 37 to 74 an hour.
- *Manly Cove:* the bake13 sheet's path `p6_7:487` lies in the wharf's forecourt, now 20 m wide, and half or more of its
  walking is on the way to a stop or a place visitors go, so its source is the street's: Steady, about 3,500 a weekday.
  The sheet adds the next path along (`p6_7:485`, 970 a weekday), which still says "People come here to walk. The model
  draws too few." The forecourt's walkers spread over its 20 m. A view from above (scratch, not on the page) shows about
  13 people across the forecourt against bake13's eight, none under the wharf's roof; the box holds 33 expected at 12:30
  against 35.
- *The Opera House forecourt:* its paths have the forecourt's room (`p0_1:253` 15.5 m, the shared path 5.5 m), so the
  walkers spread where they filed in a line, still along the one route mapped across it. Its panel says 15.5 m wide.
  The figures stand: 56,489 a weekday under the podium (`p0_1:423`, in a tunnel, not drawn), 39,944 on the panel's path.

Melbourne's scenes look as they did; its panels keep their words, with new figures and "1.5 short walks" for 1.6. The
paths' sentence is "The counts on these paths are kept apart from the model's fit, as a test." Parramatta Square is
unchanged: its link keeps the 5 m it is mapped at (38,014 a weekday) in a square 58 m across, so its walkers still keep
a line; the scene says so, in place of the plaza item on the list.

**The list, brought up to date and checked on bake17:** Aird Street still 36,178 a weekday (`p-20_5:586`); Orrs Walk
14,122; paths walked for their own sake carrying 3,000 or more: 0.87 km in Melbourne and 1.14 km in Sydney; Olympic
Drive's own-sake stretch `p0_2:2480` meets `p0_2:2481`, a street's; St Kilda's path by Luna Park about 650 a day and the
Bay Trail at Brighton about 110 (the panels drawn; the reviewer's ranges are not recomputed); the Corso 3,042 mid-mall
against 19,007 at the wharf; the fit's counts 128 in Melbourne and 115 in Sydney (M's eight-seed table, seed 1; Hyde
Park's count in the fit on that seed, so 110 of 115 in the City of Sydney). Eastland's ramp is no longer walked, so the
car park item is gone; the network's next build (N's fifth) is named for the service lanes' edges and a few joins.

**The questions** are the four she has not answered, each asked once at the top: the look at each distance, the three
kinds of panel, the unfolded sentences (and whether one of the two that say what an estimate rests on should go), and
where a path should say "People come here to walk. The model draws too few." The scenes carry no questions of their own.

**Faults on this bake:**

- *Riders 5 m off a wide shared path's line* (mine; 5a1d4ce): N's plaza rule widened 376 shared links in Sydney and 412
  in Melbourne. Not on the sheets, which draw walking alone.
- *"Mapped in OpenStreetMap, 20.0 m wide"* on a path across a plaza: the width is the plaza's room, which N's rule works
  out from the mapped plaza, not a width mapped on the path. N raised it; a tile cannot say which a width is, so it is
  the orchestrator's call.
- No console error: the only messages are the harness's own 404s for `/api/`, ten in each city as on bake13.

**The Metro Tunnel's stations** (added on the orchestrator's word, from M's hand-over). The list now says that the model
lays the walkers of the lines that now run through Melbourne's Metro Tunnel at the City Loop's stations, not at the
tunnel's five (Arden, Parkville, State Library, Town Hall, Anzac), its train figures being the counts of 2024-25, from
before the tunnel opened. Of the Melbourne scenes, only the centre's view from 1.5 km takes in a street by one of them,
by the camera's own projection of each station's entrance (scratch `proj17.json`): Swanston Street at State Library
near the top and at Town Hall (City Square) to the lower right; that scene's words say so. The view from 220 m, the
east edge and Fitzroy, Box Hill, St Kilda and Brighton show none of them. No picture changed.

## The width line, and the list's two lines (9 December 2026, after the sheets went to Viveka at 3:41 pm)

On the orchestrator's word, after merging the plan branch at da99de3 (4e406ce; nothing under `web/` changed):

| commit | what |
|---|---|
| 12315cc | A link's width is the width it is drawn: "Mapped in OpenStreetMap, drawn 15.5 m wide, lit, 5% grade." and "From a tag on the street in OpenStreetMap, drawn 1.5 m wide." It is true whether the width was mapped or is the room a forecourt gives a path across it, which a tile cannot tell apart. On a link the map draws itself, "drawn" is said once: "Not mapped: drawn along the street by this map, 2.0 m wide." Four tests in `tests/people-panel-words.test.ts`, written red first. |

- `npm run typecheck` passes. `npm test` gives 626 passed and 165 skipped; `CITY=melbourne npm test` gives 858 passed and 82 skipped (852 on the plan branch, plus the riders' cap's two tests and these four).
- The page's source, `sheets-R/walking-bake17-src/scenes17.json` in the notes folder, ends its list "Known to be wrong, and being mended" with the orchestrator's two lines, as in the copy sent to Viveka: the forecourt's width line, and a footpath's word changing where its figure crosses a line (about one in ten that read Steady or Busy).
- The page itself is not drawn again; nothing is rendered until Viveka answers the four questions.
- Once 12315cc is merged, the first of those two lines describes the old wording. At the next render it should go, or say that the panel now reads "drawn".
- 5a1d4ce, the riders' cap, is still waiting for the orchestrator's merge, together with 12315cc.

## Ready for the sheets from bake28 on city16 (11 December 2026, night)

On the orchestrator's word (plan 6071a05, frozen at bake28): the branch is brought up to the plan branch at 6071a05 (a fast
forward; it already held 5a1d4ce and 12315cc). Nothing under `web/` changed for this round.

**The page and city16's `corridors.json`,** tried on N's `melbourne/city16-trial419`, the one city16 build with the file so far
(read only, through the scratch harness's route interception, so no port and no server):
- The page loads the city, never asks for `corridors.json`, and logs nothing but the harness's `/api/` 404s.
- **Below the street,** a corridor carries the tunnel flag (LEVEL_BURIED, BELOW_FLAG), and the page draws nobody on a
  flagged link and no ribbon (`people.ts`, byte 1 bit 6), so its walkers are hidden; a click cannot select it.
- **Inside a building,** at any floor, a corridor is laid at the ground's height (the tiles hold no floor), so its walkers
  walk at street level inside the building and its walls and roof hide them: Melbourne Central, Dandenong's concourse and
  Chadstone show only roofs. A click selects the building, since a link is picked only when nearer than the building hit
  (`main.ts`). Nothing is drawn floating: a corridor is lifted only where the map tags it a bridge.
- **Where the city draws no building over a mapped corridor,** its walkers walk in the open at street level. Measured on
  the trial against the city's own building meshes (b and m tiles, a roof 2 m or more above the link):
  - Melbourne's centres: 10.4 of 34.9 km of corridor in the open; the airport 1.3 of 4.4 km; stations 0.3 of 3.6 km;
    other buildings 0.1 of 7.7 km.
  - The most open: Westfield Doncaster 2.7 km, Fountain Gate 1.2 km, Southland 1.2 km.
  - At Westfield Doncaster the city draws the west half of the centre as open car park. The map gives the centre as a
    building relation with building parts; why the city draws no building there is for the buildings' owner to say.
- The tiles mark every corridor with byte 2's bit 6, "covered at the street", which the page does not read. That mark is
  the plan's "covered bit, to Viveka first".
- In Sydney no city16 build has `corridors.json` yet. On city15's buildings, Westfield Mt Druitt is drawn as a building
  over all 21 of the map's corridor and lift ways there, so its walkers will be hidden at 9 pm.

**The scenes.** bake17's scenes and cameras, each picture beside its bake17 picture, and four new ones:
- Victoria Cross's north entrance (Miller Street at McLaren Street) at 12:30 pm, looking east, since a tower hides it from
  the south;
- Westfield Mt Druitt at 9 pm;
- Dandenong's doors at 12:30 pm;
- Westfield Doncaster at 9 pm, with the panel of its nearest corridor in the open. Chadstone at 9 pm shows only a roof.

**The scripts,** in the notes folder's `sheets-R/walking-bake28-src/`:
- `run28.sh <sydney bake> <melbourne bake>` copies the bakes, relinks the panel probes and picks Doncaster's corridor.
  It then renders both cities and composes the page into `sheets-R/walking-bake28/`.
- City16 renumbers links in a tile, so `relink.mts` matches each old link by kind and line, and `mk28.py` refuses a match
  more than 1 m off.
- `verify28.sh` reads the old list's figures on the new bake.
- A dry run on N's city15 (Sydney) and city16 trial (Melbourne) gave 63 shots, the page with 121 pictures, none missing,
  and nothing in the console.

## The sheets from bake28 on city16 (12 December 2026)

Rendered from M's seed 1 (Sydney `v` 7946b4262e, Melbourne 36ac523336), copied into the scratchpad; nothing written in
M's worktree. The page is `sheets-R/walking-bake28/index.html` in the notes folder, its source in
`sheets-R/walking-bake28-src/`.

- 63 new shots beside 58 of bake17's: 121 pictures, none missing, every one 1,440 by 900, nothing in the console.
- The render harness's `look.mjs` had gone from the scratchpad; the copy in the source folder was put back.
- **Doncaster's panel.** The nearest corridor in the open carried no walk ("Nobody is drawn here"). `corrpick.mts` now
  wants a walk, and with `BUSY=<m>` takes the busiest corridor in the open within that reach. The panel is of
  p14_2:2017, 4,521 people a weekday, Steady at 9 pm, rendered alone (`w28c-mel-only.json`).
- **Changed scenes,** each with a line above its pictures:
  - Parramatta Square's path: 28,000 people a weekday, where it was 38,000. Its note now says seven to 14 people at a
    time on the 28 m the panel describes.
  - The Opera House forecourt: bake17's busiest way, 56,489 a weekday under the podium, now carries nothing. The ways
    under the podium carry 180 a day at most, and the busiest path in the open (the panel's) about 42,000.
  - Fitzroy's panel: Melbourne's walks now come to "2.1 times" the survey's kilometres, where bake17 said "twice". Box
    Hill's and Doncaster's panels show it too; the line is given once.
- **The list,** the plan's items and bake17's, with bake28's figures:
  - Mended and dropped: Aird Street (no walk on the lane), the service lanes' edges (rule 1), the width line (12315cc).
  - Parliament, Campbelltown and Box Hill are dropped on N's dd2ea45. Parramatta's platform 4 has its own line.
  - Doors: Parliament's n1128383762 is 6.6 m from its platforms in a straight line and 161.5 m by its escalators. 120
    doors in Sydney and 133 in Melbourne walk 50 m or more beyond their straight line (`stations.json`).
  - Own-sake paths at 3,000 or more a day: Sydney 1.75 km, Melbourne 0.54 km (bake17: 1.14 and 0.87). Orrs Walk
    4,095 a day.
  - Corso 2,151 against the wharf's 14,122. St Kilda's path 688, the Bay Trail 104. Olympic Drive's two stretches still
    differ (1,679 own-sake against 2,622).
  - Councils: the counts named by the bake's own sentence ("the City of Sydney and two other councils"), not counted.
  - Metro Tunnel and West Tarneit: `stations.json` has the same 1,327 entries and ids as bake17.
  - Words between seeds (`flip28.mts`, Melbourne's seed 1 against seed 2, the page's thresholds at 12:30 pm): 4.3% of
    Steady or Busy footpaths read another word, "about one in 25". Sydney's seed 2 was still being written.
  - The Docklands door: no figure. City16 gives Southern Cross four more doors (0 to 9 m from its platforms), and
    M's 21.7% predates them.

## Under-fives among the walkers (12 December 2026, afternoon)

Viveka's answer of today: "Children under 5 should be in all the places children go, and families should have
children in parks outside school hours, in holidays and a few outliers". The plan's rule ("What stays out", 0b547a1)
came in with the merge d336ace. This piece draws the under-fives who walk the streets with an adult. Families at rest,
school-age children with them in parks, and the outliers are W's.

### The share, and where it comes from

- **Source.** VISTA, the Victorian Integrated Survey of Travel and Activity (Department of Transport and Planning,
  CC BY 4.0; the registry's `vista-travel-survey`): the person and trip records of 2012–20 and of 2022–23, 2023–24
  and 2024–25, read from M's download (`.geo/dl/ends/vista/` in M's worktree). An under-five is a person aged 0 to 4.
  Each walking leg's minutes are laid on the hours they fall in, weighted by the trip's weight for its kind of day;
  the share is the under-fives' minutes over everyone's, hour by hour, smoothed 1:2:1 over the three hours about each.
  910 under-fives walk in the records. The scripts are `vista_u5.py` and `vista_u5b.py` in
  `sheets-R/under-fives-src/` in the notes folder.
- **By the hour** (`YOUNG_SHARE`). On a weekday none from midnight to 5 am, 1.4% of the people on foot at 7 am, 3.9%
  at 8, 6.5% at 9, 7.1% at 10, 5.3% at noon, 4.5 to 4.9% through the afternoon, 3.4% at 6 pm and 1.5% at 8 and 9 pm.
  At the weekend later and flatter: 3.7% at 9 am, 6.1 to 6.7% from 11 to 1, 5.1% at 4 pm, 1.4 to 1.8% from 8 to
  10 pm. A holiday is read as a Sunday, as the rest of the drawing reads it.
- **The central city** (`YOUNG_CENTRE`). Legs to or from the City of Melbourne against the rest: 0.29 at a weekday's
  peaks (7 to 10 am, 4 to 7 pm), 0.45 between them, 0.79 at the weekend. A link counts as central within 1.5 km of
  the map's origin and not from 3 km, with a smooth step between: the origin is the CBD's middle in Melbourne and
  Town Hall in Sydney, and the distance stands in for the City of Melbourne's boundary.
- **Parks** (`YOUNG_PARK`). Legs to outdoor and recreational places from 7 am to 7 pm against all walking: 1.57 on a
  weekday, 0.80 at the weekend, when more adults walk there without children. It applies where people walk for
  recreation: a class whose weather row is recreation, the park's rhythm (paths, tracks and shared paths without a
  class), and a walk the model estimates on the source for paths walked for their own sake. The live pins have eight
  recreational walking classes in Sydney and 28 in Melbourne.
- **Sydney** takes Melbourne's figures. The census counts as many under-fives in each state (ABS 2021 General
  Community Profile, G01, CC BY 4.0: 5.80% of New South Wales's people, 5.78% of Victoria's).
- **Not split out yet.** VISTA gives shops 4.6% at midday and stations 0.5% at the morning peak. The drawing has no
  class for either, and a street's figure by day is close to the shops'. M can give a class's share later, as the
  school `children` share works.

At the sheets' places the share drawn is: Bondi Junction, Chapel Street and Acland Street 7.1% at 10:30 on a
weekday (one person on foot in 14), 5.7% at 11 on a Saturday, 3.9% at 8:30 am and 1.5% at 9 pm; Glebe Point Road
(partly central) 5.5%, 5.3%, 2.8% and 1.1%; Darling Harbour and Southbank (central) 3.2%, 4.5%, 1.1% and 0.7%.
Darling Harbour's two recreational classes take half as many again on a weekday; Southbank's promenade is classed
with the streets (walk.utility.14).

### How it is drawn

- `people-plan.ts` `youngShare(stream, moment)` gives the share y for walkers, none for runners and riders.
  `writeDensity` writes the adults' density (the stream's people × (1 − y)) and, in the spare channel of the stream's
  second texel (sd.w, `dyn[o + 7]`), the share of adults with a child, y / (1 − y). Adults and children together are
  the link's number of people.
- The shader (`people-gl.ts`, `lattice`) gives an adult walker a child when hash 11 falls under sd.w, and its form by
  hash 12: a pram 0.47, carried 0.13, walking 0.40 (`YOUNG_FORMS`). Hash 13 mixes the child's skin with the adult's.
  Runners, school children (decision 4) and riders never have one. `placeAt` mirrors it (`family`).
- **Never alone.** The child is drawn as part of an adult's figure and mark, so none can appear without one.
- **The forms** are R's judgement on the census's even spread of ages: a baby in its first year in a pram (seven in
  ten) or carried; a one-year-old in a pram (six in ten), carried or walking; a child of two to four walking (six in
  ten), in a pram, now and then carried. No open source gives how under-fives go.
- `YOUNG = false` draws none.

### The figure, for W

Parts 6 to 10 of the walker's figure (`figures.ts`, `walkerGeometry`: 11 boxes, 88 vertices; the five collapse to
nothing for an adult with no child). `fFam` is 1 for a pram, 2 carried, 3 walking. The figure's frame: x forward,
y up, z to the left, in metres for an adult 1.72 m tall, scaled with the adult; a box runs from a to b with
half-widths hw (across, and along z).

| fFam | part | what | a | b | hw |
|---|---|---|---|---|---|
| 1 | 6 | push bar and frame down to the rear wheels | (.42, 1.00, 0) | (.67, .22, 0) | (.018, .24) |
| 1 | 7 | body | (.58, .50, 0) | (1.12, .50, 0) | (.17, .24) |
| 1 | 8 | hood, over the back of the seat | (.50, .97, 0) | (.88, .84, 0) | (.09, .26) |
| 1 | 9 | rear wheels | (.62, .10, 0) | (.74, .10, 0) | (.10, .27) |
| 1 | 10 | front wheels | (1.00, .08, 0) | (1.10, .08, 0) | (.08, .25) |
| 2 | 6 | torso, at the adult's chest | (.20, 1.00, 0) | (.21, 1.30, 0) | (.085, .11) |
| 2 | 7 | head | (.22, 1.31, 0) | (.22, 1.46, 0) | (.075, .075) |
| 2 | 8 | legs | (.24, .86, 0) | (.21, 1.02, 0) | (.05, .11) |
| 3 | 6 | torso, on the adult's right | (0, .41, −.45) | (0, .71, −.45) | (.07, .10) |
| 3 | 7 | head | (.01, .72, −.45) | (.01, .92, −.45) | (.075, .075) |
| 3 | 8, 9 | legs, 0.41 m, swinging ±0.45 rad at a 0.8 m stride | (0, .42, −.45 ± .045) | | (.05 to .04, .045) |
| 3 | 10 | arm up to the adult's hand | (0, .68, −.37) | (.06, .86, −.36) | (.035, .035) |

- **The adult's arms.** Both hands on the pram's bar at (.42, 1.00, ±.20); both about a carried child, hands at
  (.26, 1.02, ±.06); the right hand down to a walking child's at (.06, .86, −.36).
- **Colours.** `kidCloth(h)`, brighter than adults' clothes (navy, grey, mid blue, red, ochre, green, cream, black);
  `pram(h)`, mostly black and charcoal, some navy, stone and olive.
- **Far away** (the mark). The card widens by the child's room on the side the eye sees it on: 0.75 m for a pram
  ahead, 0.34 m for a child walking on the right, 0.12 m for one carried in front. The fragment draws the child in
  metres up the card: a pram's wheels, body, hood and bar; a walking child's legs, top and head; a carried child's
  top and head at 0.92 to 1.44 m. Under seven pixels it is a block of the child's height. A mark standing for four or
  sixteen people draws none.
- **Shadow.** Widened and moved toward a pram or a walking child.
- **Checked against photographs.** A man pushing a pram (Wikimedia Commons, "West Hollywood, Los Angeles, California
  - man pushing pram on sidewalk, July 2024"), measured against his height: the bar about 1.05 m up and 0.4 m ahead,
  the wheels 0.7 to 1.2 m ahead, the hood over the back of the seat about 1.1 m up. The first drawing had the hood
  rising toward the front like an open lid; it now sits over the back. A walking child is 0.92 m tall, the mean of
  the walking under-fives' heights by WHO's growth standards (0.78 m at one, 0.87 at two, 0.96 at three, 1.03 at
  four), weighted by the forms above.
- **For W.** The parts are one GLSL function in `people-gl.ts`, `UNDER_FIVE`:
  `underFive(part, fam, t, x, ph, h1, h2, h3, hs, sk, out a, out b, out hw, out col)`, which needs `kidCloth`, `pram`,
  `skin` and `hair` (in `LATTICE`). A family at rest takes it with the same fam and the adult's frame: a pram parked
  beside a bench is fam 1 with the adult's hands elsewhere; a child standing is fam 3 with x held still (the legs
  straight). `FAMILY` and `YOUNG_FORMS` in `people-plan.ts` give the forms and their mix.
- **Cost.** A near walker has 88 vertices where it had 48; up to 6,000 near figures is 528,000 vertices where it was
  288,000. Not timed. The processor holds nothing new (the channel was there), so the server's heap is untouched.

### The sheets

`sheets-R/under-fives/index.html` in the notes folder, its source in `sheets-R/under-fives-src/`. Rendered on the live
pins (Sydney 66bff25d64, Melbourne 4c0c5a2616, unpacked from `release/` into the scratchpad), Thursday 10 December
and Saturday 12 December 2026.

- 44 pictures and eleven enlargements, none missing, nothing in the console: 18 views before (`YOUNG = false`) and
  after, and eight close-ups of the figures.
- Views: each place from 70 m at 10:30 on a weekday and from 130 m at 11 on a Saturday; close up at Bondi Junction and
  Southbank; Darling Harbour and Southbank at 8:30 am, Glebe Point Road and Chapel Street at 9 pm.
- **The same people before and after.** The lattice's clock follows the wall's (`People.wall`); the shots hold it at
  the simulated moment, so both renders place the same adults. A few adults are gone in the after, giving way to the
  children; the cars still move.
- **Where the children are.** `famprobe.js` runs the lattice's placing (placeAt's) in the page on the tile plans as
  written, and projects each child to the screen. Between none and three are on the paths in view in each shot; the
  page enlarges those that show (a crop is kept only where the pixels changed: a child behind a building or a tree,
  or in a mark standing for several people, does not show).
- **The figures close up** come from a scratch build where every adult walker has a child (`debug2.sh`; the source
  is put back after the build). Seen there and mended: the pram's hood rose toward the front like an open lid, and
  now sits over the back of the seat; the wheels are smaller; a walking child is 0.92 m where it was 0.88 m. The
  park factor at first reached only the defaults' park rhythm, which the live pins' classes leave almost unused; it
  now reaches every recreational class.

## The bodies (12 December 2026, evening)

W (people at rest) draws children too: sitting on a rug, a baby lying, a child standing near an adult, a child in a parked
pram, school-age children with the group and playing near it. So that the map draws one kind of child, R owns the child's
proportions and the pram, and W poses them in its own files.

### Where they are

- `web/src/engine/figures.ts`: `Body` (the shape), `BODIES` (`adult`, `school`, `underFive`, `baby`), `BODY_KIND` (0 adult,
  1 under five, 2 school age, 3 baby: rest-gl.ts's kinds, with the baby after), `Box` and `PRAM`.
- `web/src/engine/people-gl.ts`: `BODY`, the same numbers in GLSL, written from figures.ts and in the lattice's text:
  `Body body(int k)` (a struct, members named as in `Body`) and `void pramBox(int i, out vec3 a, out vec3 b, out vec2 hw)`
  (0 frame, 1 body, 2 hood, 3 rear wheels, 4 front wheels). `UNDER_FIVE` has the walkers' use of them: `underFive` and
  `kidHand`.

### The numbers

Each body is a share of its standing height h: a part is h × its share long. Standing, foot + shin + thigh + torso + neck
+ head = 1 (the adult's 0.994: its crown is 1.71 m at 1.72). The half-thicknesses are [front to back, side to side] (the
torso's side to side at the hips, then at the shoulders; a thigh's and a shin's front to back at the top, at the bottom,
then side to side).

| | adult | school | underFive | baby |
|---|---|---|---|---|
| height drawn, m | 1.62 to 1.84 | 1.1 to 1.5 | 0.76 to 1.08 | 0.5 to 0.8 |
| foot | 0.0233 | 0.0231 | 0.0217 | 0.0182 |
| shin | 0.2558 | 0.2462 | 0.2174 | 0.1818 |
| thigh | 0.2442 | 0.2385 | 0.2120 | 0.1818 |
| torso | 0.3081 | 0.3077 | 0.3261 | 0.3712 |
| neck | 0.0174 | 0.0154 | 0.0109 | 0.0076 |
| head | 0.1453 | 0.1692 | 0.2120 | 0.2394 |
| seat | 0.0698 | 0.0654 | 0.0543 | 0.0530 |
| shoulderDrop | 0.0174 | 0.0169 | 0.0196 | 0.0212 |
| shoulderOut | 0.1163 | 0.1115 | 0.1087 | 0.1212 |
| hipOut | 0.0494 | 0.0477 | 0.0489 | 0.0545 |
| upperArm | 0.1802 | 0.1769 | 0.1630 | 0.1515 |
| forearm (with the hand) | 0.1802 | 0.1769 | 0.1630 | 0.1515 |
| torsoHw | 0.0610, 0.0872, 0.1047 | 0.0554, 0.0808, 0.0962 | 0.0761, 0.1000, 0.1087 | 0.1000, 0.1212, 0.1258 |
| headHw | 0.0581, 0.0494 | 0.0723, 0.0623 | 0.0902, 0.0815 | 0.1106, 0.0939 |
| thighHw | 0.0436, 0.0360, 0.0378 | 0.0454, 0.0369, 0.0392 | 0.0543, 0.0467, 0.0489 | 0.0697, 0.0545, 0.0606 |
| shinHw | 0.0337, 0.0291, 0.0378 | 0.0346, 0.0292, 0.0369 | 0.0457, 0.0402, 0.0457 | 0.0500, 0.0424, 0.0455 |
| armHw | 0.0262, 0.0233 | 0.0262, 0.0231 | 0.0380, 0.0348 | 0.0455, 0.0394 |

- **The adult** is the walker as drawn since the first figures (at 1.72 m: hip joint 0.9 m, torso's top 1.43, crown 1.71,
  arm 0.62, shoulders 0.2 out), so moving the walker onto `body(0)` changed no adult. Its seat (0.12 m) and its thigh and
  shin (0.42, 0.44) are W's seated and standing poses.
- **Heights** are the WHO medians for the ages each body covers (both sexes; the growth standards to five, the 2007
  references after): a baby from birth (0.50 m) to about fifteen months; an under-five from walking, about one year
  (0.76 m), to five (1.08 m), mean 0.92 m; a school-age child from five (1.10 m) to twelve (1.50 m). A figure's height is a
  hash between the least and the most.
- **The head** against the height follows the old proportion of heads tall: about four and a half for a baby, five for a
  child of two or three, six and a half at about eight, seven and a half grown. The head drawn runs from the chin to the
  crown with a little of the neck, so its share is about a tenth more than the face-and-skull alone.
- **The legs** are the shorter part of the height the younger the child: sitting on the ground (seat + torso + neck + head),
  the crown is 0.54 of the height for the adult, 0.56 school age, 0.60 under five, 0.67 a baby. That is the way the growth
  references' sitting-height curves run (about two thirds at birth, falling to about a half grown). I could not get their
  tables (Fredriks et al. 2005 gives them only as charts), so these are the bodies' own numbers, to be checked against
  photographs of children sitting.

**W's stand-ins, and what replaces them.** rest-plan.ts `CHILD` gives heights as shares of an adult's 1.72 m:
`under5: [0.5, 0.58]` becomes `BODIES.underFive.tall` / 1.72 = [0.442, 0.628]; `school: [0.67, 0.87]` becomes [0.640,
0.872]; `baby: 0.38` becomes [0.291, 0.465] (a hash between, or 0.378 for the mean, 0.65 m). `head: 1.35` (the head against
an adult's) becomes the body's head share over the adult's: 1.46 under five, 1.16 school age, 1.65 a baby. Better than
scaling the adult: build a child's pose from its own body, as below.

**Posing a body.** W's poses (rest-gl.ts `J`) give an adult's joints. For a body of height h, keep each bone's direction
from the adult's pose and give it the body's length: the hip joint at the pose's place (seated, h × seat above the ground);
knee = hip + dir(hip→knee) × thigh × h; ankle = knee + dir(knee→ankle) × shin × h, the foot below it; torso's top = hip +
dir(hip→top) × torso × h; the head from there, neck × h then head × h along the same line; shoulder = torso's top −
shoulderDrop × h down the torso, shoulderOut × h to each side; elbow = shoulder + dir × upperArm × h; hand = elbow + dir ×
forearm × h. Hips are hipOut × h to each side. Half-thicknesses are the shares × h. A seated child's crown is then where its
body puts it, not where an adult's scaled down would.

**The pram** (`PRAM`), in its own frame: x forward from the handle, y up, z to its left, metres. Five boxes, each from a to b
with half-thicknesses [across the line a–b, side to side]: frame (0, 1, 0)→(0.25, 0.22, 0), 0.018 × 0.24; body (0.16,
0.5)→(0.7, 0.5), 0.17 × 0.24; hood (0.08, 0.97)→(0.46, 0.84), 0.09 × 0.26; rear wheels (0.2, 0.1)→(0.32, 0.1), 0.1 × 0.27;
front wheels (0.58, 0.08)→(0.68, 0.08), 0.08 × 0.25. Pushed, its handle is `PRAM.ahead` (0.42 m) before the adult, the
hands on it at 1 m. Parked it stands the same, nothing on it moving: put it beside the adult with its handle toward them.
Its colours are people-gl.ts `pram(h)` (body; the hood is 0.7 of it; frame 0.03, wheels 0.02). The child in it is under
the hood and not drawn.

### What changed in the walkers

- The adult walker and the runner are drawn from `body(0)`: the same as before.
- **School-bell children** are drawn from `body(2)`, 1.10 to 1.50 m. Before, they were the adult's figure at 0.68 of an
  adult's height (1.10 to 1.25 m) with a head a quarter wider; now the head is longer as well as wider and the legs shorter
  for the height, and the stride is as long as the legs allow. This changes a figure that is live: it is on the bodies sheet.
- **A carried child** is a baby (`body(3)`, 0.50 to 0.80 m; before, a child of about 0.8 m), its height by its own hash
  (salt 14); **a child walking** is `body(1)` at 0.76 to 1.08 m by the same hash, where all were 0.92 m. The child's hand
  meets the adult's (`kidHand`) wherever its height puts it. The far mark draws each from the same numbers.
- **The pram** is the same shape; its numbers moved into `PRAM`. Its far mark runs the pram's full length from the adult's
  edge (0.93 m; it was 0.75).
