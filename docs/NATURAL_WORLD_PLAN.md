# The natural living world: the plan

Goal: Living Sydney and Living Melbourne show as much of the living world as open data and our own work can truthfully give:
the trees as their species, the bush as its communities, the animals where they were seen, heard or counted, the life in the
harbour, the bay and the rivers, and the turn of the seasons. Written 5 December 2026 on the branch
`claude/natural-world-dataset-enrichment-905960`, which sits on `sydney` at `1d2e645`.

**Status.** All five research reports are in (the Atlas, water, seasons, land animals, plants) and the headline figures of
each were checked again against the live services. The session that wrote this plan orchestrates the build from this
branch: every workstream's worktree is cut from it, and its checked work comes back to it. Viveka asked for Melbourne's
trees first, so the order below is not the order of starting: T, S and the first item of G began together on 5 December
2026, ahead of A, to the contract set out after S. None of the three waits on a decision at the end. The first of those,
whether the sites are non-commercial, was answered the same day and is written into decision 4.

## What the cities know of the living world today

| | Sydney | Melbourne |
|---|---|---|
| Sightings | `inaturalist` (48 hours), `sea-mammals` (30 days) | the same two |
| Birds | `ebird`, written, waits for its key | the same |
| Sea | `sea-temp` against its normals, `sea-state` (a model) | the same, read at the Heads |
| Trees | placed from OpenStreetMap and a scatter by land use; no species | the same |
| Ground | OpenStreetMap land use: park, wood, scrub, wetland, reserve, grass, beach, rock | the same |
| Found earlier, not built | `nsw-bionet-sightings`, `cos-trees`, `meta-canopy-height-1m`, `beachwatch-nsw`, `nsw-bathymetry-mosaic` | `vic-vba-fauna`, `com-trees`, `vicmap-tree-urban`, `meta-canopy-height-1m` |

One rule speaks of nature (`whales` in `server/src/intel/rules.ts`), and it is Boston's: it looks for right whales.

### A fault found while reading the code

Every tree in both cities is drawn as a Boston tree. `phenology()` in `web/src/engine/sky.ts` is Boston's curve moved half a
year, and the tree shader (`web/src/engine/trees.ts`) treats all but a hashed 14% of trees as deciduous. So from about May
to September the canopy of Sydney and of Melbourne will stand bare, and in April it will turn red and orange. The code says
as much ("Evergreen canopy, such as Sydney's eucalypts, is not modelled here"). In December it does not show. Workstream T
mends it.

## Where the living world can enter the app

Eight doors. Each names the files, what passes through today, and what would have to change.

1. **Trees** (`tools/bake/bake.py`, the `t` tiles; `web/src/engine/trees.ts`). A tree is four 16-bit numbers: east, ground
   height, south, and its height in tenths of a metre. There is no room for what kind of tree it is. To do: a class for each
   tree, a species or a kind, and its basis (representative, estimated or observed), in two more bytes or the spare high
   bits of the height; and a small table the shader reads: crown form, evergreen or deciduous, leaf colour, the colour and
   months of flowering, autumn colour. The class comes from a council's inventory where one exists (observed, as of the
   survey), from the vegetation map elsewhere (estimated), and from a default mix otherwise (representative, as now).
2. **Ground** (`MAT` in `tools/bake/bake.py`, colours in `web/src/engine/ground.ts`, rules in `tools/bake/cities/<id>.py`).
   Forty-one materials, all from OpenStreetMap. A vegetation map can add rainforest, wet and dry forest, heath, grassland,
   mangrove and saltmarsh, and under the water seagrass, kelp and reef. Each is a colour, a rule and, for trees, a density
   and a mix of classes.
3. **Season** (`phenology()` in `web/src/engine/sky.ts`, used in `web/src/main.ts`). One curve for the world. To do: a
   season of each city's own in `shared/cities/<id>.json`, evergreen unless a tree's class says otherwise, and grass that
   follows measured greenness where a source gives it, the calendar where none does.
4. **Living things on the map** (entities of kind `wildlife`; the layer "Wildlife sightings" in `web/src/live/layers.ts`,
   off by default; group Nature). To do: a kind for fixed living places (a camp, a colony, a roost, a reef site, a
   sanctuary), and layers by theme, so that a flying-fox camp is not lost among two thousand sightings. A fixed place needs
   no new machinery: an adapter that polls once a day keeps its last result in SQLite.
5. **Events in the feed** (kind `wildlife`). A rare bird, a whale seen, a first of the season, an oyster zone shut for a
   bloom.
6. **Readings** (`ctx.env(key, value)`; shown by `web/src/ui/clock.ts` and the panels). Today `wildlife` holds a count by
   group. To do: readings the scene and the interface can use: soil, greenness, chlorophyll, what is usually about this week.
7. **A place's nature** (a click on the ground asks `/api/near` for what lies within 320 m). To do: tables made ahead of
   time, by suburb, park and cell: the vegetation community, the reserve, the trees by species, the species recorded there
   over the years. Static, so a click costs the server a file and costs no provider anything.
8. **Rules** (`RULES` in `server/src/intel/rules.ts`; observations of kind `nature`, marked observed, correlation or
   inferred, with their evidence). To do: retire the right-whale rule here, and write the rules the reports support.

Two things bound the work: a source slower than five minutes keeps its last result in SQLite, so slow nature sources cost
little; and an adapter's live payload stays in the hundreds of items, so archives are baked or summarised, never streamed.

## Decisions

1. **Both cities, one mechanism.** Everything general works from a city's bounds; everything tied to a state says so with
   `where`. A source that exists for one city only is recorded as a gap in the other's `_gaps.json`.
2. **The truth labels carry the weight.** A tree's species from an inventory is observed as of its survey; from a vegetation
   map, estimated; a calendar built from past years, historical; a rule's sentence, inferred. Nothing derived is shown as
   seen. A count of records is called records, never animals: every archive here measures looking as much as living.
3. **Never sharpen what a provider has blurred.** Threatened species, nests, roosts and dens stay at the provider's
   precision or coarser, and a threatened species is "recorded in this suburb", never a point. The Atlas publishes the list
   of taxa each state generalises (NSW 220, Victoria 137, BirdLife 72); workstream A turns it into one guard every adapter
   and bake step passes through. No observer's name is stored or shown.
4. **Licences decide the form, and everything in the wiki may be reused for money.** Viveka's answer of 5 December 2026:
   the sites will be a free geowiki under whichever Creative Commons licence serves the ecosystem best, and she may build
   paid tools on top that read from it and write to it. A paid tool cannot read non-commercial data, and a non-commercial
   record cannot be offered again under the wiki's licence. So the wiki takes only what allows commercial reuse and
   derivatives: CC0, CC BY, and data with terms as open; and, since her word of 6 December 2026, CC BY-SA wherever it is
   found, with what derives from it marked ShareAlike. Non-commercial, NoDerivatives, personal-use and unlicensed sources
   stay out of it, record by record where a source mixes licences (iNaturalist, the Atlas), until their owners give
   written permission that names both uses. Counts made from a whole archive (records a week, species a month) are
   statistics about it and stay in, credited; that reading is ours and wants a second opinion before launch.
5. **Indigenous seasonal knowledge is asked for, not taken.** The D'harawal, Dharug and Eastern Kulin calendars are
   published, and each needs its custodians' permission for a use like this (`research-seasons.md`, section 2.6). Until that
   is given the app's seasons stay Western and say so, each city acknowledges Country in the words the land councils use,
   and the calendars are linked by their own titles. No season names, no computed "current season", no matching of
   sightings to indicators, no Country boundaries drawn.
6. **One calendar.** The Atlas (twenty years, strong in birds) and iNaturalist (flowering, calling and life stage, by week)
   both answer "what is usually about this week". They feed one table with one way of dividing by effort, owned by one
   workstream (D).
7. **A click never reaches a provider.** The place panel reads tables made ahead of time. The Atlas answered 429 at about
   140 requests a minute and sends no cache headers; an on-demand route waits until the Atlas has said what rate it accepts.
8. **Rules come last, from one hand.** Every rule lives in one file, so one workstream (H) writes them after the readings
   exist. The others say in their hand-over what rule their data can support.
9. **Sydney and Melbourne are live.** No workstream deploys, and none changes what either city loads except on purpose:
   `SYDNEY_SOURCES` in `tests/city.test.ts` is edited by the workstream that adds a source, in the same commit.
10. **Research is kept.** The reports stay in `docs/natural-world/`; their candidate records move into `registry/<city>/`
    in workstream A, the rejected ones too, with the reason.

## What the research found

Reports and candidate records are in `docs/natural-world/`. Read the report before building from it: each gives the exact
request behind every figure.

### The Atlas of Living Australia (`research-ala.md`, 19 + 18 records)

The verdict of 3 December stands: as a live layer it is iNaturalist six days late (99.6% of the last 30 days). Its worth is
depth: about ten million records in each box, a century deep, from contributors with no open interface of their own
(BirdLife's Birdata, FrogID, the museums and herbaria), and a fast copy of BioNet and of the Victorian atlas.

| Find | Form | Effort |
|---|---|---|
| Weekly baseline, 2006 to 2025: records per species for each week of the year (week 49: 6,050 taxa in Sydney, 5,451 in Melbourne). 52 requests a city | made ahead; the calendar | medium |
| First-of-season baselines (the koel's fifth Sydney record falls between 22 August and 4 September every year since 2012) | rule input | small after the baseline |
| Species per suburb (343 in Sydney's box), council and protected area, one request each | the place panel | medium |
| Species cards: common name, state and national status, migratory listing, a picture chosen by its own licence | made ahead for taxa recorded since 2016 | medium |
| Threatened, migratory, pest and sensitive lists | the guard of decision 3; rule input | small |
| Records per 0.01° cell, one request | "where people look", shown as effort | small |
| Records new to the Atlas that are not iNaturalist's or eBird's (about 70 a day in Sydney, 8 in Melbourne) | a few feed events a day | small |

Not worth building: the live layer, BioCollect, the Atlas's national spatial layers as ground (take the originals).
Traditional names: the Atlas holds none in a language of either city.

### Life in the water (`research-water.md`, 26 + 21 records)

| Find | City | Form | Effort |
|---|---|---|---|
| IMOS acoustic receivers (31 active in Sydney's box, 3 in Melbourne's) and what they heard: 55 tagged species in Sydney, bull sharks first; detections six to thirteen months late | both | stations on the map; a table of species by station and month; yearly sentences | medium |
| NSW Food Authority shellfish harvest status: oyster zones shut for blooms, rain or sewage, updated through the day | Sydney | feed events; a reading for the Georges River | small |
| H5 bird flu in wildlife (a weekly federal spreadsheet; 17 events around Sydney, 68 around Melbourne) | both | feed events at the locality | small |
| Chlorophyll and its anomaly from NOAA-20 (four days late) | both | reading beside `sea-temp`; rule input | small |
| Seagrass, mangrove and saltmarsh (15,938 polygons; 934 ha of mangrove), seabed habitats, ten aquatic reserves | Sydney | baked into shore and water; outlines; panels | medium |
| Marine sanctuaries, 14 shorebird roosts, Ramsar wetlands | Melbourne | outlines and fixed places | small |
| Reef Life Survey: 62 reefs in Sydney, 25 in Melbourne, with the divers' last count | both | fixed places with a panel | small to medium |
| iNaturalist's water life over 30 days: fishes, seahorses, penguins, bluebottles, platypus | both | a second window on the existing adapter | small |
| Port Hacking's monthly plankton sample (since 2009); EPA Victoria's monthly bay sites (since 1984) | each | a panel; a sentence when a new sample lands | medium; small |
| Happywhale's humpbacks through OBIS (weeks late); penguin tracks off St Kilda | each | seasonal counts; a baked layer. Both non-commercial | small |
| Shark sightings in VicEmergency | Melbourne | keep them in the adapter that already reads the file | small |

Closed: SharkSmart (its site answers a plain client with a Cloudflare challenge, and was not pushed), the whale counts (no
feed; the Wild About Whales address has lapsed to a gambling page and must not be linked), river temperature and oxygen
(nothing open), fish stocking, Redmap (stops in 2023). Victoria's 2023 marine habitat map needs a free order with an email
address.

### Seasons (`research-seasons.md`, 25 + 24 records)

| Find | City | Form | Effort |
|---|---|---|---|
| iNaturalist by week of the year: what flowers, fruits, calls and flies this week, from all past years; the peaks agree with the literature for wattle, bogong moths, cicadas, Christmas beetles, fungi and humpbacks | both | the calendar | small |
| Sentinel-2 greenness from Digital Earth Australia: 10 m, about 3.5 hours after each pass, free, CC BY | both | a value for each park; a ground tint | medium |
| A 26-year MODIS normal at any point | both | "greener than usual", made ahead for each park | small |
| Soil temperature and moisture, evapotranspiration and vapour pressure deficit, in the Open-Meteo call the app already makes | both | reading; rule input | small |
| The Cumberland Plain canopy camera (same-day images and greenness) and flux tower (carbon and water since 2014, five months late): both now inside Sydney's map | Sydney | a camera; "the forest's breath" by week of the year | small; medium |
| The Bureau's radar archive is open (CC BY, 18 hours late), and a ten-year study tracked Yarra Bend's flying-fox fly-out on it. The roadmap's "no open radar" is wrong for yesterday's sky | both | "last night aloft" | large |
| Thunderstorm-asthma rating, already inside the file `vicemergency` fetches | Melbourne | reading in season | small |
| Satellite hotspots, 22 minutes after a pass | both | live points; rule input | small |
| NSW mosquito trap counts, weekly, 27 sites | Sydney | weekly points | small |
| Fractional cover and fuel moisture | both | further tints | small after greenness |

Closed: every pollen count (AirHealth's terms forbid it; Google's forbid a non-Google map); no flux tower or canopy camera
near Melbourne; no migration forecast for Australia. The report's table of candidate rules, each with its published
evidence and how far it can be trusted, is the brief for workstream H.

### Land animals (`research-animals.md`, 27 + 22 records)

| Find | City | Form | Effort |
|---|---|---|---|
| Flying-fox camps: CSIRO's national census (26 camps in Sydney's box, 3 in Melbourne's; quarterly counts from 2012 to August 2022, CC BY) and NSW's 2026 roost list (38 roosts, no counts) | both | fixed places with each camp's count history | small |
| BirdWeather's listening stations: 66,308 calls of 118 species from 77 stations in Sydney in a day, 40,415 of 111 from 46 in Melbourne, seconds old, no key. Its terms forbid public display without written permission | both | a reading (calls and species heard), the minute the dawn chorus starts, owls after dark | small, after a letter |
| Slices of the iNaturalist feed already running: Christmas beetles, cicadas, bogong moths, the first cuckoo, dead vertebrates as a proxy for roadkill | both | feed events; a 30-day layer | small |
| eBird with its key. The adapter as written asks for 30 km round the centre and misses Penrith, the Blue Mountains and Melbourne's edges | both | as written, with the box covered by several circles | small |
| BioNet's animal vehicle strikes: 4,160 in Sydney's box, mostly from wildlife carers, CC BY; the newest a koala on 10 November | Sydney | a baked layer by cell; an event for a new koala strike | small |
| NSW mosquito counts and virus detections, weekly in season, CC BY | Sydney | a reading; events | small |
| Threatened animals of a place: BioNet's profiles by subregion (69 for the Cumberland Plain), the Victorian atlas (1.02 million fauna records, fresher than the registry says), the national list | both | the place panel | small to medium |
| FrogID's validated calls: 110,317 in Sydney's box, 44,011 in Melbourne's, to November 2024, non-commercial | both | which frogs call where in which month | small |
| Nest cameras in season: the sea-eagles at Sydney Olympic Park, the falcons at 367 Collins Street | each | a marker that opens the stream; no stills | small |
| Melbourne's ibis colonies (16, from a 2025 paper), Melbourne Water's frog census, City of Melbourne's surveys; Sydney's long bird surveys (Wolli Creek since 1967) | each | fixed places and panels | small |
| NSW's H5 bird-flu watch areas (licence unstated); animal strikes in Victoria's crash data | each | a baked layer; a filter in the crash bake | small |

Closed or needing a letter: counts at the camps after 2022 and the heat alert (Western Sydney University's monitor, no feed);
Victoria's swooping-bird map (behind an order form); Magpie Alert (bot wall, not pushed); Big City Birds; Movebank (login);
xeno-canto (account, mixed licences); rescue organisations (yearly reports only). eBird's terms could not be read by machine:
a person must read them before the key goes in. eBird's history comes through the Atlas (CC0, to August 2026), so D uses that
copy and not GBIF's, which stops at 2025.

### Plants and vegetation (`research-plants.md`, 46 + 44 records)

The two cities differ. Melbourne's councils publish their trees; Sydney's, the City of Sydney apart, do not. So Melbourne's
trees can mostly be observed, and Sydney's must mostly be estimated from the vegetation map, which is far better in NSW.

| Find | City | Form | Effort |
|---|---|---|---|
| Ten councils' tree inventories under open licences: about 695,900 trees with species inside the box (Casey 191,547, Brimbank 122,421, Wyndham 95,280, City of Melbourne 82,064, Hobsons Bay 72,174, Manningham 60,804, Port Phillip 46,432, Yarra 20,767, Geelong 4,437; Glen Eira not counted) | Melbourne | trees placed with species and size, observed | small to medium |
| The City of Sydney's 49,582 trees: the only complete, open inventory among 34 councils. Six more publish part of one; Parramatta's 66,351 records carry no licence | Sydney | the same, for one council | small |
| The State Vegetation Type Map (5 m; 130,909 polygons in the box) with BioNet's table of each community's trees by frequency and cover. Sydney Coastal Sandstone Gully Forest gives *Banksia serrata*, *Angophora costata*, *Eucalyptus piperita* | Sydney | a likely species for every tree in the bush, estimated; ground tint by formation; the panel names the community | medium |
| The 2016 metropolitan vegetation map, which names each polygon's dominant species | Sydney | sharpens the estimate east of the mountains | small after the above |
| Victoria's vegetation classes (a 2005 model at 1:100,000; 42,032 polygons) with species pools tallied from the Victorian atlas's 30,717 tree records, since the official species lists refuse a plain client | Melbourne | estimated species for the bush, coarser than Sydney's | medium |
| Fire histories: 4,252 fires in Sydney's box (newest 12 October 2026), 2,903 in Melbourne's, each a wildfire, a hazard reduction or a Traditional Owner burn | both | years since fire, as a tint and a panel | small to medium |
| Traits for the 78 species that make up the fifty commonest in each city: open sources give evergreen or deciduous for nearly all and flowering months for most, but autumn colour for a handful and bark colour for none | both | the table the shader reads; about a day of scripting and 21 to 32 hours of hand work | small to medium |
| Protected land (47 NPWS reserves; 550 Victorian parks and reserves; World Heritage; Ramsar) and threatened communities (Cumberland Plain Woodland on 21,937 ha; the western basalt grasslands) | both | outlines, names and panels | small |
| Pre-clearing vegetation of both states | both | "before the city", behind a toggle, labelled modelled | medium, later |

Closed: the Greater Sydney canopy rasters (NoDerivatives); both botanic gardens' living collections (Sydney publishes none;
Victoria's census is offline until early 2027); the National Trust's significant-tree register (terms forbid copying);
Victoria's lists of species by vegetation class (bot wall, not pushed). No bushcare or landcare sites are published by
either state.

### What the reports agree on

- **The non-commercial question** decided more than any key, and decision 4 now answers it: Birdata's and FrogID's
  history, Happywhale and the penguin tracks stay out until their owners agree, BirdWeather's letter must name the paid
  tools, and iNaturalist is read by the licence on each record. In the 30 days to 5 December 2026, 2,580 of 43,746
  observations in Sydney's map (6%) and 4,213 of 47,354 in Melbourne's (9%) were CC0 or CC BY: about 85 and 140 a day,
  still enough for a live layer. Four in five were non-commercial. Open-Meteo's data is CC BY but its free service is for
  non-commercial use: right for the free sites, and not something a paid tool should lean on.
- **Fresh and open are rarely the same source.** What is live is thin (iNaturalist, shellfish zones, hotspots, the canopy
  camera); what is deep is months late (eBird through the Atlas, tag detections, plankton, flux). So the city shows the
  present against the usual: that is what the calendar, the normals and the first-of-season rule are for.
- **Requests would open the best closed data**: the listening stations' birdsong, tagged sharks, the camps' counts since
  2022, the Cape Solander count, platypus DNA, the radar's display, and the tree inventories that Parramatta, Boroondara
  and Maribyrnong already show the public without a licence. They cost a letter each.
- **The reports overlap** where the living world does: Victoria's shorebird roosts, the mosquito counts, bird flu, FrogID
  and Birdata each appear in two files. Workstream A keeps one record for each.

## Workstreams

Three waves, with integration and deploying alongside them. A wave starts when what it needs has finished and been
checked. Each lettered workstream is one session's job, in its own worktree, cut from this branch.

### Wave 1

**A. Groundwork.** Everything the others would otherwise collide on. Small; alone; first.

- The candidate records from `docs/natural-world/*.records.json` moved into `registry/<city>/`, statuses as researched:
  one record for a source that two reports found, and the corrections to `vic-vba-fauna`, `nsw-bionet-sightings` and `ebird`
  in the animals report's Appendix A.
- The kind for fixed living places, and the Nature layers, in `shared/model.ts` and `web/src/live/layers.ts`. Proposed:
  Wildlife sightings (as now), Water life, Camps, colonies and roosts, Reefs and sanctuaries, Listening stations, Animal
  and water health, Greenness. Each offered only where a source feeds it.
- The guard of decision 3: the Atlas's sensitive list made into `shared/nature/sensitive.json` by a script in
  `tools/nature/`, and one function every wildlife adapter calls before it places anything.
- Where tables made ahead of time live and how the page gets them: small ones (under about 1 MB a city) committed under
  `shared/nature/<id>/`, as the sea normals are; larger ones in the baked city. One route or static path, documented.
- The right-whale rule switched off outside Boston.
- Decision 4 applied to what already runs: the `inaturalist` and `sea-mammals` adapters ask only for records under CC0 or
  CC BY (`license=cc0,cc-by`), and one function says whether a record's licence admits it, for B, C and D to use on
  iNaturalist's and the Atlas's records. This thins a layer both live cities show, on purpose; it is named in the hand-over,
  and Viveka is told before it is deployed.
- Done when both cities typecheck and pass their tests, each loads exactly what it loaded before, and
  `docs/natural-world/handoff-groundwork.md` names the kinds, layers, paths and the guard for the others to use.

### Wave 2 (in parallel, each cut from A)

**B. Land animals.** In order of value for effort:

1. Camps: the national census joined to NSW's roost list by its census name, as fixed places with each camp's counts and
   their dates. The last count is from August 2022 and is shown as that.
2. The iNaturalist slices, beside the adapter that runs: the season's turns as feed events, and dead vertebrates over 30
   days (vertebrates only: the annotation also covers insects and window strikes).
3. `ebird` made to cover the whole box; regional statistics as a reading. Dormant until its key.
4. Sydney's vehicle strikes as a baked layer by cell, with a weekly poll for new koala strikes; Victoria's "Struck animal"
   crashes through the existing crash bake. No observer columns, no non-commercial rows.
5. Health: NSW mosquito counts and virus detections; H5 bird flu in wildlife (the federal spreadsheet from the water
   report, placed at the locality) and NSW's watch areas once their licence is known.
6. Fixed places and panels: the nest cameras in season (a link, never a still), Melbourne's ibis colonies (the facts, cited),
   the long bird surveys, threatened animals by subregion for D's place tables.
7. Left out under decision 4, each waiting on a letter: FrogID's calls by cell and month, Birdata's history, and the small
   citizen feeds (all non-commercial).
8. Written and left dormant until Scribe Labs agrees: BirdWeather, as city totals only. The stations stand in people's
   gardens, so no station is ever placed or named.

**C. Water.** In order of value for effort:

1. Small adapters: shellfish harvest status; chlorophyll and its anomaly (in `science/ocean.ts`, beside `sea-temp`);
   iNaturalist water life over 30 days (beside `sea-mammals`); shark items kept in `vicemergency`, logging categories it
   does not know until one is seen.
2. Fixed places: acoustic receivers, Reef Life Survey reefs with their last count, NSW aquatic reserves, Victorian
   sanctuaries, shorebird roosts and Ramsar outlines.
3. Tables made ahead: what each receiver heard by species and month (clip by detection point: the service's box filter
   matches a tag's whole range); hectares of seagrass and mangrove by estuary; Port Hacking's plankton and EPA Victoria's
   bay sites as series.
4. Seagrass, mangrove and saltmarsh into Sydney's bake as ground materials (door 2), in a file of their own for T to wire
   in. How to draw what lies under the water is this workstream's to propose, not to build.
5. Left out under decision 4, each waiting on a letter: Happywhale's seasonal counts and the penguin tracks (both
   non-commercial).

**D. The Atlas and the calendar.**

1. The calendar (decision 6): iNaturalist's week-of-year counts for flowering, fruiting, calling, adult insects and about
   twenty signature species, and the Atlas's weekly baseline, both divided by the week's share of all records; written by a
   script in `tools/nature/` and refreshed yearly (the Atlas part) and weekly (the iNaturalist part). A reading, "usually
   about this week", and a panel.
   **Built for birds, 22 December 2026** (`tools/nature/calendar/build.py`, `shared/nature/calendar/`, the "Birds this
   week" drawer): eBird alone, since survey archives mixed in put aviary finches and one moth's survey first. Still to come:
   iNaturalist's part (flowering, calling, insects).
   **Birdsong from the trees**, the same day (`web/src/live/birdsong.ts`, `tools/nature/birdsong/build.py`): when the view is
   within about a kilometre and trees stand near its middle, birds call from them, drawn by how often each is reported that
   week, bush birds only among many trees and owls only after dark. Recordings are iNaturalist's CC0, CC BY and CC BY-SA ones.
2. First-of-season baselines for a named list of species, using the fifth record, not the first, and day-precise dates.
   Day-precise means `startDayOfYear` equal to `endDayOfYear`: `datePrecision:DAY` drops 92% of Sydney's eBird records,
   because the Atlas calls a checklist with a start and an end time a `DAY_RANGE`.
3. The place tables (decision 7): species by suburb, council and protected area, cut down to counts by group, the commonest
   species and the number of threatened ones; records per cell as a measure of looking.
4. Species cards for taxa recorded since 2016. Pictures only as Viveka decides (below); trust an image's own `license`
   field, not the service's summary of it.
5. A daily adapter for records new to the Atlas from contributors other than iNaturalist and eBird: a few events a day.
6. Credits: the Atlas's acknowledgement and each contributor's, in the city's `credits` and `DATA_LICENSES.md`.

Keep under one request a second, pages of 100 at most, and cache on our side: the Atlas sends no cache headers.

**E. Sky, soil and satellites.**

1. Small: soil and evapotranspiration added to the Open-Meteo call; the thunderstorm-asthma rating read from the file
   `vicemergency` already has; satellite hotspots, with fixed industrial heat masked; the Cumberland Plain camera, dormant
   until its TERN key.
2. Greenness: for a list of named parks, the median Sentinel-2 value over the last clear passes, set against a MODIS normal
   made once for each park. A reading `greenness` that also carries an image of the box for T's tint to use: the image's
   address, its bounds and its date.
3. The forest's breath: Cumberland Plain's carbon and water by week of the year, with the latest measured value and its
   date.
4. Not now: the radar archive (large, and the Bureau should confirm display first); a pollen estimate of our own.

**T. Trees and seasons, the mechanism.** Doors 1, 2 and 3, with no new source.

- Each city's season in its definition; evergreen by default; the present curve kept only for species that are deciduous,
  bare in the months S's table gives.
- A species and a basis for each tree in the `t` tiles, through the codec to the shader, which draws from S's table: crown
  form, leaf and bark, flowering by month, autumn colour. Until S and the bakes arrive, a default mix for each city from
  what is already known (eucalypt, fig, paperbark, plane, jacaranda), marked representative.
- A click on a tree says what it is and how that is known: "London plane, from the council's inventory of 2026", or
  "probably a Sydney peppermint, estimated from the vegetation map; not surveyed", or nothing.
- New ground materials wired from the city's bake rules; C's shore habitats as the first use.
- Grass and canopy able to follow E's `greenness` image where there is one, the calendar where there is not.
- Done when a tree's species and basis survive the codec and reach the shader and the panel; on a July date the eucalypts
  of both cities are in leaf and a plane tree is bare; a jacaranda is purple in November; and `ARCHITECTURE.md` records the
  tile format's change and its new list of what is not observed.

**S. The trait table.** One table for both cities in `shared/nature/`, a row for each of the 78 species and a source for
every cell: accepted name (councils' spellings differ: *Platanus acerifolia* is *P. × hispanica*), common name, crown form
from a fixed set of about ten, evergreen or the months it stands bare, flowering months and colour, autumn colour, typical
height, a bark class from a palette of about a dozen, foliage colour. From AusTraits, the Flora of Australia and
iNaturalist's flowering records by month; AusTraits is wrong about some (it calls the London plane evergreen), so each
deciduous species is checked. Nothing from a non-commercial source, nothing from the City of Sydney's species list unless
Viveka accepts ShareAlike for the table (below), and no value from memory without a citation. Its columns are fixed in the
contract that follows.

#### The tree contract

T, S, G and F build to this, so that they can work at the same time. A change to it goes to the orchestrating session, not
from one workstream to another.

**What a tree carries.** In the `t` tiles each tree gains a taxon (an index into the city's own list; 0 for none), a basis
(0 representative, 1 estimated, 2 observed) and a source (an index into the city's list of tree sources; 0 for none). T
chooses the bytes. The bake writes both lists into the baked city as `trees.json`, beside `places.json`:

```json
{ "sources": [null, { "id": "com-trees", "name": "City of Melbourne", "asof": "2025", "licence": "CC BY 4.0" }],
  "taxa": [null, { "n": "Platanus × hispanica", "c": "London plane", "k": "platanus-x-hispanica" }] }
```

`n` is the accepted botanical name, `c` the common name, and `k` the key of the row in the trait table the tree is drawn
from: its species' row, else its genus's row, else none. A tree with no row is drawn from the city's default mix and still
named in the panel. So a city can name every tree in an inventory while the trait table stays small, and a tile never
depends on the table's order.

**The trait table.** `shared/nature/trees.json` is S's file, and the page reads it:

```json
{ "forms": ["round", "…"], "barks": ["mottled", "…"],
  "rows": [{ "key": "platanus-x-hispanica", "rank": "species", "name": "Platanus × hispanica", "common": "London plane",
    "form": "round", "evergreen": false, "bare": [6, 7, 8], "flower": null,
    "autumn": { "months": [4, 5], "colour": "#b8862b" }, "height": 22, "bark": "mottled", "foliage": "#5d7a3a",
    "src": { "name": "…", "form": "…", "bare": "…", "autumn": "…", "height": "…", "bark": "…", "foliage": "…" } }] }
```

(The values shown are for shape only.)

- `key` is the accepted name in lower case, ASCII, with hyphens; the genus alone for a genus row (`eucalyptus`). `rank` is
  `species` or `genus`. The 78 species each have a row, and so does every genus common in either city's inventories, so
  that an uncommon eucalypt still draws as a eucalypt.
- Months are numbers, 1 to 12, as observed in south-eastern Australia. Where the two cities differ by a month or more, a
  `cities` object beside `months` gives each its own: `{ "sydney": [10, 11], "melbourne": [11, 12] }`.
- `flower` is `{ months, colour }` for a tree a source says flowers, and may carry `show`: `"mass"` where the blossom
  colours the whole crown from a distance (a jacaranda), `"some"` or nothing otherwise. Only a `mass` is drawn as a crown of
  its flower's colour; the rest show flecks up close. Added on 5 December 2026, after the first look with the real table:
  37 of its 59 flowering rows are white, and river red gums in December were drawn as white trees. `autumn` is null for an
  evergreen and for a deciduous tree whose colour no open source gives. `bare` is empty for an evergreen.
- `semi`, added on 5 December 2026 at S's proposal, is for a semi-deciduous tree: `"evergreen": null, "bare": [],
  "semi": { "months": [6, 7, 8] }`. Its crown thins in those months and does not stand bare. The Chinese elm, Melbourne's
  eighth commonest tree, is one.
- `src` gives, for each cell, where the value comes from: the source and the place in it. A cell nobody can source is null,
  not a guess, and the shader falls back to its form's default.
- Forms: `round`, `oval`, `columnar`, `conical`, `tiered` (a Norfolk Island pine), `spreading`, `vase`, `weeping`, `open`
  (a gum: a high, open crown on a clean trunk), `palm`, `shrub`. T draws each, or folds two into one shape; the table keeps
  the words.
- Barks: `smooth-white`, `smooth-grey`, `smooth-salmon`, `mottled`, `fibrous`, `stringy`, `ironbark`, `papery`,
  `furrowed-grey`, `furrowed-brown`, `rough-dark`, `ringed` (a palm). T gives each its colours.
- T may ask for a column to be added. Nobody removes one.

Until S's table is merged, T works from a few rows of its own in the same shape, marked as placeholders in `src`.

**What a city hands the bake.** A city's rules may give `TREE_SOURCES`, a list of `{ id, name, asof, licence }` whose `id`
is the registry's, and `TREES`, a function that returns arrays of one length: `lon`, `lat`, `h` (metres, always a number),
`crown` (metres, or NaN), `name` (the accepted botanical name, or empty), `common`, `basis` and `src` (an index into
`TREE_SOURCES`). Since 5 December 2026 it may also return `hsrc`, how each height is known: 0 the source's own measurement
(a number, or the middle of its class), 1 another survey's measurement of that tree (an aerial LiDAR point), 2 estimated
(an equation, a fit or a median). Only 43% of Melbourne's council trees have a measured height, and the panel must not
show an estimate as a measurement. T builds the bake to take exactly this: these trees are placed first and kept ahead of scattered ones
under a tile's cap, a scattered tree within a few metres of one is dropped, `k` is resolved against the trait table, and
the lists are written out. The tree step of `tools/bake/bake.py` is T's alone. G and F write the function, in files of
their own (`tools/bake/cities/melbourne_trees.py`), and touch the city's rules only to name it.

**Names.** One table for both cities, begun by G and added to by F: `tools/bake/trees/names.csv`, from a council's spelling
to the accepted name and the common name, with how the match was made. A row that is not a plant's name ("Unknown", "Not
Specified", "Vacant site") maps to nothing, and a tree whose name maps to nothing is placed, observed, without a taxon.

**Two more hooks**, added on 5 December 2026 when Viveka approved Vicmap's download and estimated species for Sydney's
bush. T builds both; G and F supply them.

*An aerial survey.* A source in `TREE_SOURCES` may say `kind: "aerial"` (an inventory is the default): crowns found from
the air, each with a place, a height and a crown, and no species. `TREES` returns them as it returns any tree, `name`
empty, `basis` 2, `hsrc` 0. The bake treats them differently in three ways. It applies its own masks to them (roads,
roofs, rail, water), since a crown found from the air is centred wherever it overhangs. An inventory's tree within 3 m
replaces one, so a named tree is drawn once; so does one whose trunk stands inside the crown's own radius (to 8 m at
most) where the crown's height lies between half and one and a half times the tree's, since a crown is often centred off
its trunk (116,354 of Melbourne's council trees have their nearest Vicmap point 3 to 5 m away). And the panel says the tree was mapped from the air, when, that its species
is not recorded, and that it is drawn as one of the trees common there; its height is measured. With it a city may give
`TREE_COVER(geo, bounds)`, where the survey reaches: `{ south, west, north, east, grid }`, the grid a 2-D array of 0 and
1, rows from north to south and columns from west to east over those bounds. The bake places none of its own trees in a
covered cell.

*Pools for estimated species.* A city may give `TREE_POOLS(geo, bounds)`: `{ south, west, north, east, grid, pools }`, the
grid a 2-D array of pool numbers laid out the same way (0 for none), and `pools` a list by number of `{ src, taxa }`,
`src` an index into `TREE_SOURCES` and `taxa` a list of `(name, common, weight)`. A source for a pool says
`kind: "map"`, names the map in `name` and the community in `community`. Each tree of the bake's own that stands in a
cell with a pool takes a taxon from it, drawn by weight with a hash of its position, so that bakes agree; its basis is
1, estimated, and its source the pool's. Its place and height stay the bake's own, and the panel says neither: "Probably
a Sydney peppermint, estimated from the State Vegetation Type Map (Sydney Coastal Sandstone Gully Forest); not surveyed."
The taxon is kept in the tile, though the page could draw it from the pool for a third of the bytes (28 MB against 8.5
over Sydney): one place says what a tree is, for the drawing and the panel alike.

Since 6 December 2026 a pool's entry may carry a fourth word, its stratum: `(name, common, weight, stratum)`, `canopy`,
`small` or `mangrove`. A pooled tree had kept the height the bake drew for its land use, so Sydney's Christmas bush stood
10 to 19 m tall in the canopy and its grey mangroves at a median of 13 m. The bands live once in the hook: a `small` tree
is drawn between 3 and 10 m and a `mangrove` between 2 and 10 m, by a second hash of its position and never taller than
the bake drew it; a `canopy` tree, or an entry with no word, keeps the bake's height. A pool names a band, never metres.
F's finding and what stays wrong after it (a canopy's height follows the land use, not the community) are in
`docs/natural-world/handoff-sydney-bush.md`, "A height for a pooled tree". Live since the eighth deploy, 6 December
2026 (`sydney` at `57a1891`, Sydney `735496ff8a`): 2,270,288 small trees stand at a mean of 6.5 m where they stood at
14.4, the 39,706 grey mangroves at a median of 6.0 m where they stood at 13.2, and nothing else in the city changed.

Built by T on 5 December 2026 and supplied the same night: G fetched Vicmap's layer (6,836,772 points in the map, 593 MB
over the wire as CSV; 6,699,457 kept between 1 and 81 m) with a cover over 93% of the map's land
(`docs/natural-world/handoff-vicmap-aerial.md`), and F made 177 pools over 264,852 hectares of Sydney's bush from the
State Vegetation Type Map and BioNet's plots (`docs/natural-world/handoff-sydney-bush.md`).

### Wave 3 (in parallel, cut from wave 2 merged)

**F. Sydney's trees and vegetation.** Into `tools/bake/cities/sydney.py` and the bake:

1. The City of Sydney's inventory: each tree at the council's point with its species, height and crown, observed; canopy
   maxima within a few metres dropped so no tree is drawn twice.
2. The bush: the State Vegetation Type Map paged with simplified outlines (unsimplified, the box is about a gigabyte), each
   tree drawing a species from its community's table, weighted by frequency and cover and seeded by position so that bakes
   agree; the 2016 metropolitan map's named dominants where it reaches. Estimated. Ground tinted by formation.
3. Streets and gardens outside the City of Sydney stay representative. Do not lend one council's mix to another.
4. Years since fire as a tint with a panel; NPWS reserves, World Heritage and Ramsar outlines; threatened communities in the
   panel; the community, reserve and trees by species into D's place tables.

**G. Melbourne's trees and vegetation.** The same shape, with the weights reversed:

1. Ten councils' inventories, one reader each and one table of names (Casey writes "Eucalypt" and "Kanooka"). Where a
   council gives no height (the City of Melbourne gives trunk diameter), take it from the nearest of Vicmap's measured tree
   points, or from the diameter by species. Casey's portal states CC BY 3 on the dataset and nothing on its terms page:
   record it so.
2. The bush: Victoria's vegetation classes with species pools from the Victorian atlas's tree records. The map is coarse,
   so estimate species only inside mapped native vegetation in parks and reserves, and say so.
3. Fire history, parks and reserves, the Flora and Fauna Guarantee communities, and the place tables, as for Sydney.

Later, for either city: the pre-clearing maps behind a toggle; street-tree master plans, council by council, by hand.

**H. The rules.** From the table in `research-seasons.md`, section 3, and the hand-overs of B to E. Expected: flying-fox
fly-out and a heat watch at each camp from the forecast maximum (needs B's camps; 42 °C is the threshold the literature
supports, and nothing may read as Western Sydney University's own alert), the dawn chorus, shorebirds at the roosts near high tide (needs C's roosts), cicada
and Christmas-beetle nights, Melbourne's frog choruses, fungi after autumn rain, first of the season (needs D), greener or
browner than usual (needs E), the sea greener than usual, oyster zones shut after rain. Each marked inferred or correlation
with what it rests on, at the certainty the report gives it; the rules the report rejects stay out.

### Integration and deploying, piece by piece

Viveka gave two standing permissions on 5 December 2026, to the orchestrating session and not to the workstreams: to merge
each workstream's branch into this branch once it has been checked, and to deploy when something is ready. So there is no
single last wave. A piece is deployed when it stands on its own; the first is expected to be each city's own seasons (no
rebake needed), and the second Melbourne's trees.

**Deployed so far.** 5 December 2026, `sydney` at `946597c` (not pushed to GitHub): T's mechanism and S's trait table,
with both cities still on the tiles they had (Sydney `5e2f970947`, Melbourne `e7f2015ecb`). What a visitor gets: trees in
leaf through winter, a panel on a click that says a tree is representative, a Winter preview, and grass on each city's own
hand-set curve. No tree has a species until its city is rebaked. Not verified: frame rate on a phone. A second deploy
the same day (`75444d2`) carried three fixes of T's: sourced foliage pulled toward the old palette by one constant,
`FOLIAGE_PULL`, which Viveka judges on the rebaked Melbourne; no request for `trees.json` in a city whose `meta.json` does
not say it has one; and the trait table's citations kept out of what the page downloads (343 kB down to 26 kB).

**Melbourne's council trees are live** since the third deploy of 5 December 2026 (`sydney` at `0384ffc`, Melbourne
`8277e68cd9`; Sydney still on `5e2f970947`). 701,880 trees from ten councils stand where the councils list them: 84.7%
named to species, 8.2% to genus, 7.1% unnamed; 71% with the council's own height, 11% with Vicmap's, 18% estimated, and
the panel says which. Against the city it replaced, nothing outside the trees changed (`tools/bake/compare_city.py`).
The trait table has 100 species and 68 genera, so 86% of the named trees draw from a row of their own. In surveyed
parks the bake's own trees give way within 20 m of a council's; no tree a city gives is dropped for the cap.

A second bake went live the same evening (`sydney` at `58d28c8`, Melbourne `a2ecdff0b5`): a height lent by Vicmap is kept
only between half and 1.25 times what the tree's trunk predicts (27,506 trees became estimates, 3.6 m lower at the
median); 54 genera gained a common name from sources the wiki can carry; and semi-deciduous trees (the Chinese elm, the
nettle tree) thin from June to August without standing bare.

Known and not yet mended: tree density steps at a council's border, since an unsurveyed suburb has only the scatter (Vicmap
would close it); `FOLIAGE_PULL` awaits Viveka's eye; frame rate on a phone is unmeasured.

**What the trees cost to draw** was measured by T that night (`docs/natural-world/handoff-trees-mechanism.md`): on one
fast Mac the new tiles cost up to 19% more a frame in a laptop's window and up to 34% in a phone's where the councils'
trees stand, all of it from their number (one and a half to three times as many in the centres), none from the species
path. The mesh had been drawn unindexed, 240 vertices for a crown of 42 corners; drawn indexed it gives the same pixels
and the new tiles cost within a few per cent of the old. Live since the sixth deploy (`sydney` at `59bc612`). The
measurement also found two faults in the quality governor, older than this work and not mended: a browser that holds
frames to 30 a second has its render scale cut to the floor for nothing, and a window throttled for under a minute
without being marked hidden falls to the lowest tier and stays there for the visit.

**Sydney's first named trees** (F, item 1) went live in the fifth deploy of 5 December 2026 (`sydney` at `15e9c83`,
Sydney `8f05875406`, Melbourne `aced79d971`): the City of Sydney's 49,564 trees, all but 21 named, with the council's own
heights and crowns, by the same reader, bake, comparison and pin (`docs/natural-world/handoff-sydney-trees.md`). Against
the city it replaced only the trees changed. Two decisions were made for it.

Outside a survey, a city's default mix holds only evergreen rows whose blossom is not a mass, so that bare winters and
purple Novembers appear only where a tree is observed. Sydney's mix had been set from one council's streets and would
have drawn a fifth of the region's scattered trees as planes.

A species takes the common name its councils give it most often, each city its own councils' where they differ, and the
Atlas's only otherwise (`docs/natural-world/handoff-common-names.md`). The Atlas's vernacular had Hyde Park's figs as
"Figwood" and the river red gum as "Red Gum"; 173 species changed name in Melbourne and 102 in Sydney, and fifteen slips
in the councils' own files were mended by hand. Melbourne's mix still carries planes and elms, about a third of it, which the ten councils' tally roughly
bears out for streets (26% of their named trees are deciduous); it should be reset from that tally, not from the City of
Melbourne's alone.

**Vicmap Tree Urban** would put Melbourne's other trees in their true places: 6.84 million measured points in the map
under CC BY 4.0, ten times the councils' count, with heights and no species (G's assessment, in its handoff). It is one
download of about 1.6 GB, which Viveka approved on 5 December 2026; G fetches it and T builds the bake's part (the
contract's hook for an aerial survey).

**Both went live in the seventh deploy**, early on 6 December 2026 (`sydney` at `118a406`). Melbourne `08eb3f2b17`:
7,332,268 trees, 5,331,499 of them from Vicmap's survey at their own places and heights, the councils' 701,880 unchanged,
1,298,889 the bake's own where the survey does not reach or is thin; the step in density at council borders is gone.
Sydney `c9d40c528a`: 15,301,448 of the bake's own trees carry a likely species from 161 communities' pools; the
council's trees and everything outside the bush as before. Against the cities they replaced only the trees changed.
Known and not mended: a pooled tree keeps the bake's own height, so Towra Point's mangroves stand 13 m tall; frame rate
with Melbourne's extra trees is unmeasured on a phone (T measured at most 18% more frame time in a phone's window).

**The look of the trees is not right yet.** Viveka, on sheets of Melbourne's trees at four strengths of `FOLIAGE_PULL`
(6 December 2026): "None have the genuine blue-green of eucalypts, and the geometry is wrong - native Australian trees
don't look like popsicles." Every tree was one ball on one stick, `open` only a lumpier ball; and 14 of the 23 eucalypt
rows carried a yellow-green or dark green from the floras' bare word "green". In hand: T redraws the forms (a gum as a
tall pale trunk forking into limbs that carry clumps of foliage) and draws a crown so that its lit mid-tone lands on its
row's colour; S measures foliage from photographs, the eucalypts first. She judges the result on before-and-after sheets
before it is deployed.

She then asked T for procedural trees with levels of detail, EUCLID's guide to eucalypt habit as the reference: each
form grown from a seed and drawn whole only near the eye, as clumps further off and as discs beyond
(`web/src/engine/arbor.ts`, on T's branch from `84efc81`; sheets in `docs/natural-world/sheets/trees-grown/`, not
committed). On colour she chose, in S's session, "Measured; light adds blue": a row keeps the colour S measured in
sunlight (the eucalypts came out olive-grey, `#7a806b` for their "green"), and the side of a crown the sky lights takes a
blue cast, since photographs show a crown blue-green only where a clear sky, not the sun, lights the side in view. T
drew it (`SKY_CAST` 0.3 on the eucalypts' faces turned from the sun; grey under cloud; faded out as the sun falls from
30° to 10°): a river red gum's shaded side at 2 pm on a clear day measures hue 138°, inside the 120° to 150° of S's
photographs. Her verdict on those sheets, the same day: "Excellent colours and light treatment."

On the forms S took from the City of Sydney's species list (CC BY-SA, decision 8) she judged a sheet of eight street
trees before and after: "The after trees are mostly better, except for the Hills fig, Illawarra flame tree and NSW
Christmas bush - for those three the Before is better", which was `oval` for all three; and of the flower dots on a
crown part in flower, "the spotty texture as shown on Christmas Bush and Water gum is no good - eliminate it altogether."
So a broadleaf takes no conifer's form from the list (S, `dbfab69`), no dots are drawn and a crown in flower that is not
a `mass` takes an even faint tint (T, `a1d6b8f`), and Hill's fig is set `oval` on her verdict against the list's
'Spreading'.

**The redraw went live in the ninth deploy**, 6 December 2026, on her word that the trees were looking good (`sydney`
at `e789ae1`, merged from T's branch at `095a608`, which holds all of S's table): trees grown from a seed and drawn whole
for the nearest 600, as clumps beyond and as discs in the distance; the colours S measured from photographs; the sky's
cast; the forms above; and T's mend for near trees that were chosen and never drawn (`e847b8c`). No bake file changed,
so the cities stay Sydney `735496ff8a` and Melbourne `08eb3f2b17`. Checked before and after: typecheck, 218 tests for
Sydney and 215 for Melbourne, the bake's tree hooks, and both live cities at 2 pm in headless Chrome (60 frames a
second at the high tier in Royal Park, St Kilda Road, Lane Cove and Hyde Park; the panels read as before). Not measured:
frame rate on a phone since the redraw (T's figures on a Mac: up to 4% more frame time in a laptop's window, up to 18%
in a phone-sized one). Open, and hers: a jacaranda or flame tree part in bloom shows square patches of leaf among the
flowers up close, which T can blend away in one line if she reads them as spotty.

That deploy drew Hill's fig `spreading`, not as she chose: the sheet she judged drew it `oval` from a scratch build,
and the table still followed the list. Found on checking the live table against her verdict; S gave the build a
per-row override that holds her words, the date and the sheet (`rules.json` `form_verdicts`, `35a1fd3`), which moves
only `ficus-microcarpa` and leaves the genus row `spreading`. **Tenth deploy**, the same evening (`sydney` at
`bc3d92b`): the fig `oval`, seen in Hyde Park on the live site; cities unchanged. Before deploying a look she approved
on a sheet, check that the merged code draws what the sheet showed.

**Sydney's bush** (F, item 2) began the same evening, on her word that estimated species are good for now: each tree of
the bake's own in mapped native vegetation takes a likely species from its community's table (the contract's hook for
pools), labelled estimated. On her phone the live sites ran well that evening, after the indexed mesh.

Checked means: the handoff read against the diff, the contract kept, typecheck and the tests of both cities passing, and
what the handoff claims seen again by the orchestrating session.

Ready to deploy means, further: this branch brought up to date with `sydney`; each city the piece touches looked at in a
browser, in summer and in a July preview; and, where tiles changed, the city rebaked, compared with its last bake so that
only what was meant has changed, packed and pinned in `deploy/cities/`. Then this branch is merged into `sydney` in the main
checkout and `deploy/push.sh living-sydney caddy` is run from there, and each live city is checked before and after. Nothing
is pushed to GitHub without her word. What a deploy changes that a visitor would notice (the wildlife layer thinned by
decision 4, say) is told to her before it goes, not after.

## Rules for every workstream

- Work in your own worktree and commit to your own branch. Do not push, do not merge into `sydney`, do not deploy, do not
  connect to the server, and do not touch any `.env*` file. The main checkout at `/Users/viveka/living-sydney` runs Viveka's
  local Sydney on port 8800: leave its files and its server alone. Its bake caches may be read or cloned, never changed.
- Do not create accounts or keys, place orders, or write to anyone. What needs a key is built to lie dormant without it and
  is listed in `docs/KEYS.md` or `docs/MELBOURNE_KEYS.md`.
- Read `docs/ADAPTERS.md`. No scraping behind logins, no browser identities, no contact details in requests, nothing made
  up; `t` is the provider's time. Each adapter exports a pure per-item function tested on samples in the feed's real shape.
- Decisions 2 to 5 bind every adapter and every bake step.
- Quirks the research met: the AODN's WFS returns nothing for a box unless it ends `,EPSG:4326`; DEA's hotspots want
  latitude first; DEA's WMS draws 512 pixels a side at most and its dates are local; its STAC gives 50 items a page; the
  Atlas refuses pages above 100 and some gateway paths work only on its older hosts.
- A second running server asks the same providers the first one does. Use a spare port (8810 and up), keep runs short, stop
  it.
- This Mac: port 8787 belongs to another app; `grep` is ugrep; quote globs under zsh; run `npm ci` first in a new worktree;
  the baked-city tests need a baked city in `web/public`; Docker is not installed.
- Finish with `docs/natural-world/handoff-<workstream>.md`: what was built, what was verified and how, what was not, which
  keys and permissions it waits on, what rule its data can support, and anything the next person must know.

## What Viveka will need to decide or supply

Decisions:

1. **Are the sites non-commercial?** Answered on 5 December 2026: a free geowiki, with paid tools that may read from it and
   write to it. Decision 4 above draws the consequence: nothing non-commercial enters the wiki. One choice remains open
   within it. The free sites could still show non-commercial records (four in five of iNaturalist's) as a layer that is
   looked at and not part of the wiki, never reaching its licence, its downloads or a paid tool. The plan does not do this:
   it is a second kind of data to keep apart for ever. Say if you want it.
2. **Photographs.** CC0 only, as now (about 12,000 Sydney records have one), or CC BY with the creator's name under the
   picture (about 275,000)?
3. **Which nature layers are on** when a visitor first arrives.
4. **Indigenous calendars:** whether to begin the requests. They take weeks and may carry a consultation fee; the report
   lists whom to ask for each Country.
5. **Deaths in the feed.** A koala killed on a road is a real event. Should it appear, and in what words?
6. **A simulated fly-out.** The camps and their counts are measured; the flight at dusk is not. A representative stream of
   flying-foxes leaving each camp after sunset, labelled simulated as the cars are, is possible. Wanted?
7. **Estimated species.** A tree in the bush given a species from its vegetation community will be wrong tree by tree and
   right in proportion. The plan shows it, labelled estimated wherever it can be clicked. The alternative is to name the
   community and leave its trees unnamed. Answered on 5 December 2026: the estimate "is good for now", for Sydney.
8. **ShareAlike.** The City of Sydney's species list (crown form and dormancy for 297 species) is CC BY-SA: using it makes
   the trait table ShareAlike. The plan leaves it out until you say, and the answer follows the next decision: it can come
   in only if the wiki's own licence is CC BY-SA. Answered in part on 6 December 2026, in the trait table's session, of
   the photographs foliage is measured from: "CC BY-SA is fine, I'm happy to share our copies of the photos or derivative
   works from them under those conditions." So S now measures from CC BY-SA photographs too (still nothing
   non-commercial or NoDerivatives) and marks those cells ShareAlike in `DATA_LICENSES.md`. Answered in full the same
   day, to the orchestrating session: "Cc-by-SA as a license is fine wherever you find it." So the City of Sydney's
   species list may be used, and so may any other CC BY-SA source; what is made from one is shared alike and says so
   where it sits. It bears on decision 9: a table holding ShareAlike cells is offered under CC BY-SA, whatever the rest
   of the wiki's data carries, and GBIF, OpenStreetMap and Wikidata cannot take it back.
9. **The wiki's own licence.** Nothing in flight waits on it. Three layers already have theirs: the city tiles are under
   the Open Database License because they hold OpenStreetMap's and Overture's data; each source keeps its own licence and
   credit; the code is MIT. What is open is the licence on what the wiki's contributors and tools write. CC0 flows
   everywhere (Wikidata takes nothing else, and OpenStreetMap takes it freely) and asks no credit. CC BY 4.0 is what most
   Australian public data carries; it flows into the Atlas and GBIF, into OpenStreetMap only with a waiver, and not into
   Wikidata. CC BY-SA 4.0 is Wikipedia's and keeps every derivative open, but GBIF, OpenStreetMap and Wikidata cannot take
   it. All three allow your paid tools. The plan's suggestion: CC BY 4.0 for data, and CC BY-SA 4.0 for prose only if you
   want to exchange text with Wikipedia. Worth a lawyer's reading before launch.

Keys and accounts (all free): eBird (already listed; its terms must be read in a browser first, since they refused every
machine); a TERN account for the canopy camera; optionally an Atlas account, for downloads that carry a citable DOI, a GBIF
account, and a DataShare order for Victoria's marine habitat map.

Letters worth writing, in order of what they would open:

| To | For |
|---|---|
| Scribe Labs (BirdWeather) | written permission to show each city's totals of calls and species heard, on a free wiki that paid tools may read |
| Australian Museum (FrogID); BirdLife Australia (Birdata); Happywhale; the penguin tracks' owners | the same permission for data they publish as non-commercial |
| NSW DPIRD, Shark Management | tagged-shark detections at the beach listening stations; the nets' and drumlines' catch by beach |
| Western Sydney University, Lab of Animal Ecology; NSW DCCEEW; DEECA | the camps' counts since 2022, and the heat alert |
| DEECA, wildlife policy | the swooping-bird map as open data |
| Parramatta, Boroondara, Maribyrnong, Melton, Whitehorse; then the councils that publish nothing | a licence for tree inventories already public; an export from the rest (32 councils in Sydney, 21 in Melbourne) |
| National Trust (NSW and Victoria); the two botanic gardens; DEECA | the significant-tree registers; the living collections; species by vegetation class as data |
| Atlas of Living Australia support | the request rate it accepts from a public site, and whether it would rather we used a key |
| Bureau of Meteorology (the radar archive's contact) | confirmation that the open archive may be displayed |
| NSW National Parks and Wildlife Service | the Cape Solander daily whale count |
| Melbourne Water | platypus DNA results, and the licence of its survey layers |
| Western Sydney University (through TERN) | recent data from the Cumberland Plain tower |
| ORRCA; Earthcare St Kilda; Redmap | census by site; the penguin count; a current export |

Each report's own section on permissions lists the rest. No session writes to anyone: the letters are Viveka's to send or
to ask for as drafts. The go-ahead to merge and to deploy was given on 5 December 2026, as the section on integration
records.
