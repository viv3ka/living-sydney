# Workstream A, groundwork: hand-over

Branch `claude/active-travel-a-groundwork-7392dd`, cut from `claude/non-car-movement-modelling-dad473` at 7d22d1a (which sits
on `sydney`). Nothing is pushed, merged or deployed. Five commits build the work, the sixth is this note, and two more
(4a6ee73 and the commit that adds the last section) carry out the orchestrating session's answers of the same evening. Read
"After the answers of 7 December", at the end, for what changed since the sections before it were written.

| Commit | What |
|---|---|
| eb5c88b | the candidate records moved into `registry/sydney/` and `registry/melbourne/` |
| bbadd1b | the `p` tile in code, Python and TypeScript, with a fixture both read |
| 6f564e5 | `shared/movement/parameters.json`, its type and loader |
| 8cece94 | the layers |
| a2acd45 | the shapes of the contract's files and one validator |

Both cities typecheck and pass their tests. Each loads exactly the adapters it loaded before: nothing under `server/`
changed, and `SYDNEY_SOURCES` in `tests/city.test.ts` is untouched and still passes. The fixture tile round-trips in Python
and in TypeScript. `tools/bake/bake.py`, `tools/bake/codec.py` and `web/src/engine/` are untouched, so no existing tile
changes.

## The files

### Registry (eb5c88b)

- `registry/sydney/{city,civic,env,roads,science,sea,transit}.json` and the same files in `registry/melbourne/`: the
  records from `docs/active-travel/{sydney,melbourne,national}.records.json`, statuses as researched, in the existing domain
  files. A record's category decides its file. Counts and safety go to `roads`; network and generator to `city`; survey to
  `civic`; transit and micromobility to `transit`; crowdsourced to `science`; water to `sea`; weather to `env`.
- Sydney went from 203 records to 273 (70 added, 1 merged). Melbourne went from 174 to 237 (63 added, 4 merged).
- **A national record sits in both registries as two copies under the same id**, as `weather-now` and `osm-changesets`
  already do. The registry has no shared folder, and `loadRegistry(city)` reads one city's folder only. A shared file would
  have meant changing the loader, and with it what every city's Sources drawer lists. The cost is that a later edit must be
  made twice. A test could hold the copies equal if that ever matters.
- The five ids that already had records were merged, not duplicated:
  - `tfnsw-opal-tap-data`: restricted becomes verified, with the access details. Its limitations keep the earlier status
    and decision 8: quote the portal's instruction on the Referer header before anyone builds an adapter.
  - `com-transport-activity-counts`: keeps its name and its measured `rateLimit`. The monthly archive linked from the
    dataset's description is added to the endpoint, and its limitations and adapter work are rewritten.
  - `tv-train-service-passenger-counts`: rejected becomes verified. Its limitations keep the history: "Rejected on 4
    December 2026 from its documentation alone…".
  - `lime-gbfs-melbourne`: adds that Neuron answers 401, and points to `com-transport-activity-counts`.
  - `vic-road-crash-data`: the flat-file endpoint is added beside the older tables. The category becomes `safety`, with a
    note to read totals only, never the age-band columns.
- The corrections the reports made to existing records are applied: Sydney's `tfnsw-station-entries-exits`,
  `nsw-crash-data`, `city-of-sydney-bike-share-parking`, `tfnsw-traffic-volume-counts` and
  `city-of-sydney-bicycle-counts`, and Melbourne's `tv-traffic-signal-volume`.
- `docs/active-travel/*.records.json` are deleted, and the pointer lines in the three research reports now name the
  registry.
- **The registry reports were not regenerated.** `tools/registry-report.ts` first asks the server at `localhost:8787`, which
  is another app's port on this Mac, and only then falls back to local files. A run from local files would replace Sydney's
  `DATA_SOURCES.md`, measured live on 3 December 2026, with one that has no measurements. Melbourne has no reports. Whoever
  next runs Sydney's server can regenerate them.

### The `p` tile (bbadd1b)

- `tools/bake/ptile.py` packs and unpacks the sections `v n d e u w r` through `codec.write`. It holds the constants
  (`KINDS`, `CROSSINGS`, `SIDES`, `NODES`, `BASES`), `volume_code` and `people`, `sections()`, which refuses links that break
  the contract, `pack`, and `read` and `unpack`, a reader of its own for LBT2. Its docstring gives the byte layout of `d`,
  which the contract left open:
  - 0 is the kind, 1 to 10.
  - 1 holds bits for walk, ride, one way, lit, sealed, bridge and tunnel.
  - 2 holds mapped (bits 0–1), crossing (2–3) and side (4–5).
  - 3 is the carriageway's class plus one, 0 for none.
  - 4 is the width in quarter metres: 0 unknown, 255 for 63.75 m or more.
  - 5 is the grade in whole per cent, as an int8.
  - 6 holds the start node's kind (bits 0–1) and the end node's (bits 2–3).
  - 7 is 0.

  The tile's head is `{}`.
- `shared/movement/ptile.ts` mirrors it: `readPTile(sections, tx, ty)` gives a `PTile` with typed `PLink`s. **How shared/
  reaches the decoder:** it doesn't. It takes the sections that `web/src/engine/codec.ts`'s `decodeTile` already gives, as
  the page's tile worker posts them, so neither shared/ nor the page's loading changes. The test decodes the fixture with
  the page's own `decodeTile`.
- `tools/bake/ptile_fixture.py` writes `tests/fixtures/movement/p/0_0.bin.gz` and `expected.json`. The tile holds 20
  hand-made links, invented, not data, with every kind, crossing, node and basis in it. It also has a bridge, a tunnel,
  steps at 40%, a mall 20 m wide, an unsealed track, a link running into the next tile, and the largest id and key allowed.
- `tools/bake/tests/test_ptile.py` (8 tests) and the `p tiles` block of `tests/movement.test.ts` read the same fixture
  and agree with `expected.json` on every field of every link.

### Parameters (6f564e5)

- `shared/movement/parameters.json` comes from the "Recommended defaults" table in `research-methods.md` and the plan's
  parameter table. It has 104 values, each with `src` and a standing: 55 F, 3 A, 4 S, 1 X, 29 computed and 12 assumed.
- Fourteen are null, each with `why` and a `fallback`. The ten from memory or without a source: `speed.walk.limits` (X),
  `speed.walk.pram`, `speed.run.sd`, `speed.run.limits`, `speed.ride.cyclewaySd`, `speed.scooter.cruise`,
  `reach.toTrain.limit`, `reach.toBusTram.limit`, `reach.toMetroFerry` (falls back to `toTrain`) and
  `arrival.throughStation`.
- **Four fallbacks are groundwork's own choice, not any source's**, and each says so in its `note`:
  - walking in heat of 36 °C and over, ×0.87 (`weather.10`), where the report's ×0.59 rests on two days beside a public
    holiday;
  - riding's light and heavy rain from 0.1 and 2 mm an hour;
  - Melbourne's signal cycle of 90 s, which is Sydney's.
- `shared/movement/parameters.ts` gives the type, `checkParameters`, `parameters`, `loadParameters` (a dynamic import, so
  the page bundles the file apart), `use` and `isFallback`. `use` returns the value or the fallback, and `isFallback` says
  which.

### Layers (8cece94)

In `web/src/live/layers.ts`:

- `walking`, "People on foot": group Moving, on, note `simulated`, `where: []`.
- `riding`, "People riding": group Moving, on, note `simulated`, `where: []`.
- `active-flow`, "Walking and riding, estimated": group Streets, off, note `estimated`, `where: []`.

`where: []` hides a layer in every city, so none of the three is offered until a city has `p` tiles.

**The one visible change: Melbourne's "Pedestrian counters" layer is now called "Walking and riding counters".** It is
otherwise identical: the same id (`people`), sources, kinds, colour, icon and note. `tests/vic.test.ts` expects the new
name. I loaded the old and new files side by side: Sydney's 35 layers are identical, and Melbourne's 36 differ in that name
only.

### Shapes and the validator (a2acd45)

- `shared/movement/shapes.ts` types `counts.json`, `stations.json` with the usual fullness, `movement.json` and the reading
  `movement`, as the contract gives them, plus `NO_READING`, what the page assumes with no reading.
- `shared/movement/validate.ts` gives `validateCounts`, `validateStations`, `validateMovement`, `validateReading`,
  `validate(kind, x, bounds?)` and `kindOf(path)`. Parameters go through `checkParameters`. Each returns one line for each
  problem and an empty list for a good file. They check:
  - shapes and the 24-hour lengths;
  - null, never zero, for hours nobody counted: a kind of day with `days` 0 must be all null;
  - shares within 0 to 1, and summing to one where they must;
  - that indexes point at something;
  - `sources[0]` and `classes[0]` null, at most 64 sources and 256 classes;
  - `volume.per` of 14;
  - fit counts within their sites;
  - that a site's id begins with its source's id;
  - no NC, ND or "all rights reserved" licence;
  - with a city given, sites and stations inside its bounds;
  - for the reading, that base64 grids decode to `w × h` bytes.
- The command line:

  ```bash
  npx tsx tools/movement/validate.ts shared/movement/melbourne/counts.json
  ```

  It takes the kind from the file's name, or from `--kind`. It takes the city from `--city` or from a path under
  `shared/movement/<id>/`. It prints each problem and exits 1 if there are any. It also mentions a counts file over
  1 MB, without failing it.
- `tools/movement/make_samples.py` writes `tests/fixtures/movement/samples/{counts,stations,movement,reading}.{valid,invalid}.json`,
  invented for shape. The `validator` block of `tests/movement.test.ts` holds the validator to the exact list of problems
  each bad sample has. The same block runs the command line, and checks that `OCCUPANCY` matches the feeds'.

## What I verified, and how

- `npm run typecheck` is clean. `tools/` is outside `tsconfig.json`, so I also typechecked
  `tools/movement/validate.ts` with a throwaway config that extends it.
- `npm test` (Sydney): 15 files, 232 passed, 57 skipped. `CITY=melbourne npm test`: 13 files passed and 2 skipped, with
  243 tests passed and 46 skipped.
- The Python bake tests pass under the bake's venv (149 tests, 1 skipped before this work, `test_tree_pools_is_quick`)
  and under the system's python3, which `tests/bake-python.test.ts` runs. `test_ptile.py` needs numpy, and both have it.
- The fixture packs to the same bytes again. The test compares bytes after decompression, because the gzip header's OS
  byte differs between Python 3.12 and newer.
- The registry tests pass in both cities: unique ids, required fields, and no record claiming an integration without an
  adapter.
- I compared the layer lists for both cities between the old and new `layers.ts` (above).

## What I could not verify

- **The baked-city tests did not run**, because there is no `web/public/<id>/city` in this worktree. They are `baked city`
  (2 tests), `Sydney's baked city` (7) and `Melbourne's baked city` (2) in `tests/city.test.ts`. Nothing here touches a
  baked tile, but a `p` tile beside real tiles has never been decoded. N's first real tile is the test of that.
- `the whole Victorian timetable (cached copy)` (4 tests, Melbourne) skipped for want of the cached timetable, as before.
  The rest of the skips are the other city's tests.
- Nothing has been drawn: no layer is offered, and no page has read a `p` tile in a browser.
- The licences of the records were not reopened. I moved them as researched (below).

## The contract: what is awkward or wrong

These need the orchestrating session's decision. I changed nothing in the contract. (All ten are answered: see "After the
answers of 7 December".)

1. **The codec cannot carry a uint32 above 2^31.** `codec.py` writes a u4 section as deltas between neighbours and
   truncates the zigzag value to 32 bits, so a delta of 2^31 or more is lost: 4,000,000,000 comes back as 1,852,516,352
   (`test_codec_cannot_carry_a_32_bit_key` shows it). The contract's `e` keys and `u` ids are hashes in uint32, so as built
   **keys and ids must be below 2^31** (`KEY_LIMIT`, refused by `ptile.py` and by the validator for station nodes). Two
   ways out:
   - Keep 31-bit hashes. N must then check for collisions: across about a million links, 31 bits collide in the hundreds.
   - Fix the codec: wrap `d` to signed 32-bit for width 4, as it already does for width 2. That is a one-line change, but
     it changes the bake's codec, and so must go through `compare_city.py`.
2. **The `d` byte layout** is groundwork's, since the contract fixed the fields and not their packing. The plan asks that the
   packing be recorded in `ARCHITECTURE.md`. I left that entry to N, who writes the first real tile. The layout is in
   `ptile.py`'s docstring.
3. **`stations.json` has no example in the plan.** Its shape in `shapes.ts` is my proposal:
   - each number says whether it is a `count`, the provider's `model` or our `spread`;
   - `board` is optional;
   - fullness is shares over the feeds' seven occupancy categories, with each category's meaning in people from the
     provider's own definition, null where there is none.

   S should build to it or say what's wrong with it.
4. **`fit.withinTwo` and `withinThree`** I read as numbers of sites, so the share is `withinTwo / sites`, because the
   example shows only zeros.
5. **The reading's `ratio` and `trust` bytes** have no mapping to numbers in the contract. L and R must agree one, for
   example ratio = 2^((b − 128) / 32) and trust = b / 255.
6. **Scooters have no mode.** The contract's modes are `walk` and `ride`. `parameters.json` carries scooter speeds and caps
   under `speed.scooter`, but nothing in the tile or the reading can say a link carries scooters.
7. **`along` is three-dimensional**, so up a flight of steps it is the walk, not the plan. The contract says only
   "distance along the link"; I chose 3D and the docstring says so.
8. **parameters.json gives no distance decay for school trips or visitors**, though the trip ends include school
   enrolments and the places visitors go. G will need one or a stated fallback.
9. The plan's line 347 still says the candidate records are in `docs/active-travel/`. They are in the registries now.
10. The codec's `.gz` bytes, and so `meta.json`'s `v`, vary with the Python version through the gzip header. This is
    harmless for the page, but `compare_city.py` should compare decompressed sections if it doesn't already.

## The registry: what to look at

Moved as researched; not resolved, because resolving them means judging the research. (Settled the same evening: see "After
the answers of 7 December".)

- **The same source under different ids:**
  - census travel to work: national `abs-census-travel-to-work-api`, Sydney's `abs-census-2021-travel-to-work` and
    Melbourne's `abs-census-2021-g62`;
  - the TableBuilder origin–destination records;
  - the Strava records;
  - `parkrun-terms` and `parkrun-events`;
  - `osm-active-travel-tags` and each city's OSM network records;
  - `eco-counter-api` and `eco-display-melbourne`;
  - `gbfs-systems-catalogue` and the `lime-gbfs-*` records.
- **`osm-gps-traces` disagrees with itself.** Melbourne's record marks it verified with a licence it calls unclear. Sydney's
  record and the national `osm-gps-traces-api` mark it restricted. Under the licence rule, a source whose licence is unclear
  cannot be used, so Melbourne's status looks wrong.
- **Verified records whose licences look doubtful:**
  - `npws-park-visitation-survey`: © only;
  - `nsw-transport-theme-pathways`;
  - `nsw-foi-education-health`;
  - `tfnsw-opal-tap-on-off-samples`: its terms link answers 404;
  - `riderlog-melbourne`: possibly CC BY-NC;
  - `open-meteo-archive`: the free API is for non-commercial use only.

## Notes for the workstreams after this

- **R:** `renderLayers` in `web/src/ui/app.ts` greys out any layer with nothing in it, except `traffic` and `radar`. R
  must add `walking`, `riding` and `active-flow` to that list, or give them a count, and set each layer's `where` when a
  city has `p` tiles.
- **C:** the layer `counters` (sources `/count/`) comes before `people` in the list, so
  `com-transport-activity-counts`'s entities would land in "Bike & traffic counters", not in "Walking and riding
  counters", unless C names them otherwise.
- **N:** `sections()` in `ptile.py` refuses what breaks the contract, so use it rather than building sections by hand. A
  tile with no link is not written. Either every link in a tile has a week for a mode or none does.
- **Everyone:** run `npx tsx tools/movement/validate.ts <file>` before committing a `counts.json`, `stations.json` or
  `movement.json`. It mentions a counts file over 1 MB, the plan's budget, without failing it.

## After the answers of 7 December

The orchestrating session checked the work, answered the ten points, and amended the contract (the plan on
`claude/non-car-movement-modelling-dad473` at 2a5c91c, "Amendments of 7 December 2026"). This branch carries out what the
answers asked of it, in two commits: 4a6ee73 for the contract, and the commit that adds this section for the registry.

### The contract (4a6ee73)

- **One node is one key at one point.** Keys and ids stay 31-bit hashes; the codec is not touched. `ptile.py`'s docstring
  and `ptile.ts` say that two link ends are one node only when their keys are equal and their end vertices are the same
  point in all three coordinates, and that an id is unique only within its tile. `same_node` (Python) and `sameNode`
  (TypeScript) apply the rule; `linkRef(tx, ty, id)` names a link across tiles; `sections()` refuses an id twice in one
  tile.
- **The fixture changed in one link.** The shared path (id 11) now climbs to the footbridge's deck at 14.5 m. Before, it
  ended 4.5 m below the deck while sharing its key, which under the new rule made two nodes, not one. Its grade byte went
  from −2 to 2; nothing else in `expected.json` moved. Both sides test the rule on the fixture: every key that link ends
  share is one point, and the same key moved under the deck is another node.
- **The reading's bytes.** `shared/movement/shapes.ts` has `ratioOf(b) = 2^((b − 128) / 32)`, `ratioByte(r)`,
  `trustOf(b) = b / 255` and `trustByte(t)`, for L and R alike. The test reads every byte back and checks the ends.
- **Scooters.** `MovementClass` has an optional `scooter`, the share of a riding class's riders on scooters. The validator
  refuses it on a walking class or outside 0 to 1. `movement.valid.json` has a riding class with a share of 0.12;
  `movement.invalid.json` has one on a walking class and a share of 1.5.
- **Decay for walks to school and for visitors.** `reach.walkDecay.school` and `.visitors` are null with a new standing,
  `pending`, and `fitBy: "G"`, and no fallback. The `why` says G fits them from VISTA's trip lengths by purpose. The rule
  that every null has a fallback now excepts a pending value, which must have `why` and `fitBy` and must not have a
  fallback; `use()` gives null for it, and `isPending()` says so. `isFallback()` is now true only where there is a
  fallback.
- `Fit`'s comment now cites the amendment for `withinTwo` and `withinThree` as numbers of sites. Points 2, 3, 7, 9 and 10
  needed nothing here.

### The registry

Sydney goes from 273 records to 269 and Melbourne from 237 to 233, no id twice in either.

- **Restricted**, each with the reason first in its limitations ("the project takes no unlicensed data"): Sydney's
  `npws-park-visitation-survey` (a copyright notice only), `nsw-transport-theme-pathways` and `nsw-foi-education-health`
  (no licence stated on the dataset); Melbourne's `osm-gps-traces` (licence unclear, now agreeing with Sydney's and with
  `osm-gps-traces-api`) and `riderlog-melbourne` (CC BY on its pages, reported CC BY-NC on the national collection's).
- **Still verified, caveat kept:** `tfnsw-opal-tap-on-off-samples` (its further terms link is dead) and
  `open-meteo-archive`, whose limitations now say in so many words that a paid tool must not lean on the free service.
- **One id for one source, the same record in both cities:**
  - `abs-census-travel-to-work-api` folds Sydney's `abs-census-2021-travel-to-work` and Melbourne's
    `abs-census-2021-g62`: each state's CSV query, the SA1 DataPacks and the place-of-work pack, Victoria's coverage, and
    each city's test results are in it.
  - `abs-census-tablebuilder-od` folds `abs-tablebuilder-od` (Sydney) and `abs-tablebuilder-journey-to-work`
    (Melbourne), with Sydney's finding that TfNSW withdrew its 2016 travel-zone release.
  - `strava-metro` folds both cities' `strava-metro` and the Metro half of `strava-metro-and-heatmap`.
  - `strava-heatmap` folds Sydney's `strava-global-heatmap`, Melbourne's `strava-heatmap` and the heatmap half of
    `strava-metro-and-heatmap`. **Its status was my call**: Sydney's research had it rejected and Melbourne's restricted;
    it is now rejected in both, since Strava's terms forbid automated access and derivative works and offer no way to
    permission. Change it back if restricted was meant.
  - `parkrun-events` folds both cities' `parkrun-events` and `parkrun-terms`: the terms as read, the events file, and
    each city's count of events in its box.
  - Each folded record says in its limitations what it folds and when.
- **The Opal files.** `tfnsw-opal-tap-data` and `tfnsw-opal-assignment-models` now quote the provider's instruction to
  send the referrer, as read on 7 December 2026, and say that decision 8 is answered and the files may be used. The tap
  data's sentence that decision 8 was open is gone.

One thing for the orchestrating session to look at: **`riderlog-sydney-2010-2013` is still verified, as CC BY.** It
appears to come from the same RiderLog collection as `riderlog-melbourne`: both records name UNSW's
`citydata.be.unsw.edu.au` as its old host. If the CC BY-NC report that Melbourne's research found is true, it would apply
here too. Sydney's research did not look into it. I left it as researched.

### Checks, again

`npm run typecheck` is clean. `npm test` (Sydney): 15 files, 235 passed, 57 skipped. `CITY=melbourne npm test`: 13 files
passed and 2 skipped, 246 passed and 46 skipped. The bake's Python tests pass under its venv (one skipped, as before) and
`test_ptile.py` under the system's python3. The validator passes every good sample and `parameters.json`, and exits 1 on
a bad one. The baked-city tests still could not run here, for the same reason as before.

### RiderLog, last

The orchestrating session read the sources itself. UNSW's catalogue gives CC BY (`license_id cc-by`) on all eleven RiderLog
ride datasets. Research Data Australia's one RiderLog record, owned by Transport for NSW, is marked "Open Licence". The
CC BY-NC report could not be found. So `riderlog-melbourne` is verified again, its licence as the catalogue states it, and
both it and `riderlog-sydney-2010-2013` carry those two findings in their limitations. Both keep the rule that rider id,
year of birth, age and sex are never read or kept.

One point follows from the rule on unlicensed data, and it is mine: the eight 500 m grid files carry no licence field, so
both records say they are not taken (the rides' own `Cell_ID` places them), and Melbourne's endpoint marks its grid file
so. `strava-heatmap` stays rejected in both cities. Typecheck and both cities' tests pass again.
