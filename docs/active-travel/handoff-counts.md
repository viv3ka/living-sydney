# Hand-over: the counts (workstream C)

Workstream C of `docs/ACTIVE_TRAVEL_PLAN.md`, written 7 December 2026 on branch `claude/active-travel-c-counts-0c8556`
(from `94b3b05`). Commits: `3e3e5aa` Sydney's table, `5eec3e6` Melbourne's table, `0646452` the two adapters, and this
note. Nothing was pushed, merged or deployed, and no `.env*` file was touched.

## What is built

- **`shared/movement/sydney/counts.json`**: 5 sources, 322 sites, 268 KB. `npx tsx tools/movement/validate.ts` calls it a
  good counts file.
- **`shared/movement/melbourne/counts.json`**: 5 sources, 537 sites, 415 KB; good likewise.
- **`tools/movement/`**: `counts_sydney.py` and `counts_melbourne.py` write the two tables from open downloads alone;
  `_counts.py` holds what they share (cached polite downloads, ArcGIS and Opendatasoft paging, the kinds of day, the
  typical week); `_xlsx.py` reads the State's workbooks with the standard library; `holidays.py` gives each state's
  public holidays from open lists (Victoria's "Important dates", CC BY 4.0; data.gov.au's national list, CC BY 3.0 AU, to
  2025; nsw.gov.au's table for 2026). Rerun with `python3 -I tools/movement/counts_sydney.py` (or `_melbourne.py`);
  downloads are kept in `.geo/<city>/counts/dl/` and fetched again with `--fresh`. Melbourne's takes about 90 s and 260 MB
  of downloads; Sydney's less. `counts_melbourne.py --until=YYYY-MM-DD` moves its twelve months.
- **`server/src/adapters/roads/melbourne-counts.ts`**: `com-transport-activity-counts` (the City of Melbourne's count lines)
  and `casey-pedestrian-hourly` (Casey's street counters), both `where: 'melbourne'`, each with pure functions
  (`countLines`, `caseyCounters`, `linePlaces`, `lineKind`, `lineName`, `tableUsual`, `caseyUsual`) tested on real replies.
- **`web/src/live/layers.ts`**: two lines. `counters` gains `notSources: /^com-transport-activity/` (its `/count/` would
  otherwise catch the count lines first); `people` takes `/^(com-pedestrian|com-transport-activity|casey-pedestrian)/`.
  `walking`, `riding` and `active-flow` are untouched.
- **`registry/melbourne/roads.json`**: both records `integrated`, with the adapter, what the probes saw, and the fall
  described below; `replaces`, `match` and `adapterWork` dropped. `SYDNEY_SOURCES` in `tests/city.test.ts` is unchanged.
- **`tests/counts.test.ts`** (32 tests under Melbourne, the table tests under Sydney) and five fixtures in
  `tests/fixtures/melbourne/`, listed in its README.

## Beside the contract

The contract is unchanged. Where it could not say what a source gives, the tables carry fields it does not name, which
the validator ignores and nothing yet reads. I asked the orchestrating session about the first two on 7 December and had
no answer by the time of writing; they need a decision: name them in the contract, or tell me to drop them.

| Field | Where | Why |
|---|---|---|
| `daily: {weekday, saturday, sunday, days}` | Sydney, `tfnsw-historic-cycle-counters` | The State published daily totals only. Every hour is null and `days` is `[0,0,0]`, as the contract requires of an hour nobody counted; the daily means and their days are here. |
| `weekend` (24 hours) and `weekendDays` | Sydney, `cos-walking-count-surveys` | The City counts one weekend day a wave without saying whether it was a Saturday or a Sunday. Putting it under either would be invented. |
| `asof`, `note` | every source | How old the newest count behind it is, and what a reader of the numbers must know. |
| `on` | Melbourne count lines and the State's counters | What the line or loop stands on: path, crossing, cycle lane, road, other; bike path, bike lane. |
| `scooter` | Melbourne count lines, `ride` | The share of riders on e-scooters, since riding is cyclists and scooters together. |
| `purpose` | Melbourne, the State's counters | The State's own word for the site: commuter or recreational. |

## The sources, their sites and hours

Means are people an hour, by kind of day (weekday, Saturday, Sunday), public holidays left out of all three. A day enters
the means only if the counter was working through it: for sources that write a zero for an empty hour, all 24 rows; for
those that write nothing (the City of Melbourne's counters and lines, the State's bicycle loops), a row in each of three
daytime blocks, the other empty hours then being nobody; for the bike sheds, every day of each shed's span, an hour with
no door event being nobody. An hour no source counted is null, never zero.

**Sydney**

| Source | Sites | Period | Days behind each site | Hours | How old |
|---|---|---|---|---|---|
| `cos-walking-count-surveys` | 120 walk | each site's four newest waves, 2013-10 to 2026-03 | 3-4 weekdays, and 3-4 unnamed weekend days in `weekend` | 6 am to midnight | March 2026 |
| `cos-automatic-hourly-pedestrian-counts` | 4 walk | 2024-07 to 2025-07, the last 365 days | 350-353 | all 24 | July 2025, when the trial ended |
| `city-of-sydney-bicycle-counts` | 110 ride | four newest waves, 2016-03 to 2026-03 | 4 | 6-9 am and 4-7 pm | March 2026 |
| `tfnsw-historic-cycle-counters` | 37 ride, 9 walk | 2019 for the permanent counters; July 2020 to June 2021 for the pop-up cycleways | daily totals only (`daily`) | none | October 2021 |
| `tfnsw-bike-shed-usage` | 42 ride | 2025-08 to 2026-07 | 191-353 | all 24 | July 2026 |

**Melbourne**

| Source | Sites | Period | Days behind each site | Hours | How old |
|---|---|---|---|---|---|
| `com-pedestrian-hourly` | 100 walk, all by direction | 2025-12-07 to 2026-12-06 | median 351, least 157 | all 24 | December 2026 |
| `com-transport-activity-counts` | 219 lines: 219 ride, 118 walk | 2025-11-18 to 2026-11-17 | median 260, least 7 | all 24 | 17 November 2026 (see the fall) |
| `casey-pedestrian-hourly` | 9 walk | 2026-07-27 to 2026-12-07 (the portal's window) | median 81, 38-122 | all 24 | December 2026 |
| `dtp-bicycle-volume-speed` | 45 ride, 44 by direction | each site's last 365 days; 41 end June 2024 | median 346, least 91 | all 24 | June 2024, when publication stopped |
| `com-super-tuesday-bike-counts` | 46 ride | March 2017 at every site (each site's newest year) | 1 weekday | 7-9 am | March 2017 |

Left out, and why: Port Phillip's surveys (no file places a site: `Site_geom` is empty in every row, the rest name
streets, and this project does not geocode); ten of the City of Sydney's walking survey sites (123, 124, 132, 155, 215,
219, 222, 232, 235, 239) that have no point in its open sites layer; the City of Melbourne's counter 78 (rows, but not in
the sensor list); Casey's Webb Street Carpark channel (no whole day in the window); the State's Phillip Island Road
counter (off the map); 12 sites in the State's listing with no rows in 2023-24;
the Gosford and Woy Woy bike sheds (off the map); the City of Sydney's `Walking_count_sites_summary` (all rights
reserved, never read); Super Sunday (hourly totals not split by mode, and not in the brief).

## Verified, and how

- Both tables pass the validator and `tests/counts.test.ts`: the contract within each city's bounds, under a megabyte, every
  source dated, no mean for a kind of day with no days, every period no later than its source's date; Melbourne's count
  lines all end by November 2026, no walking site on a road or cycle lane line, Casey's streets only, Super Tuesday at
  7 and 8 am only; Sydney's old counters daily only.
- Each licence read live from its provider before building: all CC BY (4.0, 3.0 or unversioned "CC BY"), the holiday lists
  likewise. Nothing NC, ND or all rights reserved is read.
- The count lines' archive against the API: November's 119,922 rows match one for one, and one line's hour checked by
  value (Swanston Street path LHS, 155 people and 1 cyclist at 8 am on 2 December in both). The API's datetime is UTC, the
  archive's local with its offset; the lines' morning and evening peaks fall in the same hours as the City's pedestrian
  counters', so each row's hour is the hour that begins then.
- `CITY=melbourne npm run probe -- '^com-transport-activity-counts$'` at 10:17 UTC on 7 December: ok, 200 lines placed from
  the December archive, newest hour 7-8 pm, 1 h 18 min after it ended. `'^casey-pedestrian-hourly$'`: ok, 2 counters,
  newest hour 8-9 pm (09:00 UTC), 18 minutes after it ended if the hour is the one beginning then.
- `npm run typecheck`, `npm test` (254 passed) and `CITY=melbourne npm test` (278 passed) all pass.

## Not verified

- Whether Casey's `date` is the start or the end of its hour. The adapter and the table take it as the start; the dataset
  does not say.
- The day of the City of Sydney's bicycle counts: placed under weekday because the peak hours are a working day's.
- Which of Sydenham's two sheds is which in the door-event files (the names differ from the shed list); likewise
  Bankstown ("Bansktown"), Campbelltown and Victoria Cross, matched by name.
- Why the City of Sydney's Park Street counter (A004) counts 250-380 people an hour on weekday nights and 700-970 on
  weekend nights. It may be the Town Hall night buses; it may be a fault. Its 2022 fault (3 July to 11 November) is outside
  the window anyway.
- What the count lines' cameras call an e-scooter on a footpath (below), and the cause of the fall.

## Oddities

**The count lines fell to a twelfth on 18 November 2026.** From the 2 pm hour on 18 November every count line holds about
a twelfth of what it held the weeks before, for every class: weekdays from 23 November to 4 December against 20 October
to 17 November, by line and hour, pedestrians 0.086, cyclists 0.084, e-scooters 0.098, cars 0.087, buses 0.081. Nothing
else changed: the same lines report the same number of rows an hour, and the City's pedestrian counters, on the same
streets, counted 935,741 people on the 18th and 959,203 on the 19th. One twelfth fits each hour now holding one of its
twelve five-minute intervals (the ratio runs below a twelfth in the hours when traffic rises and above it when it falls,
as the first five minutes of an hour would); that is an inference, not verified. On the two lines I looked at hour by
hour, one hour since, 5 pm on the 19th, holds a full hour's count. What follows from it:

- Melbourne's table ends the count lines on 17 November, the last whole day before.
- The live adapter shows the feed's counts as the feed gives them, and takes its usual from the table, not from the
  feed's last eight weeks (which straddle the fall). Today a line shows 129 people walking against a usual of 1,327;
  the adapter logs the share of the usual whenever it is under 30% (8% at 7-8 pm on 7 December). Whether to show the
  count lines at all until the City answers is a decision for the orchestrating session and Viveka.
- Someone should ask the City of Melbourne. I cannot write to anyone. The registry record says the same.

**Casey is thin.** Of the ten street channels, two (both in Berwick Village) are marked Active and current on 7 December;
two stopped on 6 December and the rest between September and November. One Cranbourne channel (`807D3A947FB0`) is marked
Deactivated yet still writes plausible counts (28 to 55 people an hour that evening); they are not used. Two Cranbourne
channels share the name "High Street, Middle, East Side" at different points.

**Scooters on footpaths.** Across the count lines that count riders, weighted by riders, 3.9% are on e-scooters (median
by line 1.3%): 6.4% on paths, 4.4% at crossings, 3.2% in cycle lanes, 1.4% on roads. A few lines on footpaths and crossings are far higher:
Queens Bridge Street path 45.5% of 576 riders a day, Grattan Street path 37.9%, Elizabeth Street crossing 32.5%, Swanston
Street path LHS 27.9%. Either people ride scooters on those footpaths or the cameras call something else a scooter.

**Smaller things.**
- The City of Melbourne's hourly table holds outdoor counters only: the 34 indoor sensors in its list have no rows in
  the year. It writes no row for an hour nobody passed (one zero row in 820,894), and its missing hours are mostly 1 to
  5 am, which is why its days are judged by daytime blocks.
- The City of Sydney's walking survey hours are ten minutes counted and multiplied by six; 28 of its 98,154 values are
  not multiples of six (3 of them in the waves used).
- The count lines' portal answers `max()` without `group_by` once per row (1,185,477 times), so the adapter asks for the
  newest hour by order. An export that asks for it that way streams the whole table.
- Sydney's pop-up cycleway counters duplicate older counters in places (Pitt Street, Henderson Road, the one-way halves of
  a pair); the duplicates are left out, as is Smith Street, Wollongong.
- 23 of the count-line sites have fewer than 60 days behind them, some only the 7 days of December 2025 before their line
  stopped.

## Sites to hold out of the fit

As a test, not thrown away:

- **Casey's nine street channels.** Suburban main streets some 40 km from the City, counted by another council's sensors,
  over four months. Whether a model fitted to the centre gives Berwick's and Cranbourne's high streets their size and
  rhythm is the test of whether it travels; and nine sites, two of them live, are too few to steer the fit.
- **The State's bicycle counters beyond the inner city**: 28 of the 45 (Ann Trail, Brighton Road, the Box Hill to Ringwood
  trail and the rest; 13 of the 45 are called recreational by the State). Two to three years old, and the only riding
  counts in the suburbs: the riding model's spread from the centre should be judged against them, not fitted to them.
  The 17 within the inner city (Flemington Road, Royal Parade, Canning Street, the Capital City Trail, St Kilda Road and
  others, nearly all called commuter routes) can stay in the fit as a second riding source beside the count lines.
- **Sydney's old cycle counters, every one of them.** Daily totals only, from 2019 and from pop-up cycleways counted
  through 2020-21 in the shadow of the pandemic; nine of the sites are the walkers on shared paths. They can test the
  daily total on a route; they should not shape an hour.
- **Sydney's bike sheds, out of the fit as flows.** They count riders arriving to park at a station, not riders passing a
  point. They are the rhythm of riding to the train, a check on the trip-ends model, not a link count.
- **Super Tuesday.** Two morning hours on one day in 2017. A check on the morning peak's size at junctions, no more.
- **One of the City of Sydney's four automatic counters, and a block of Melbourne's count lines** (Southbank, say, the
  lines named `s1_` to `S4_`), chosen before fitting, as the plain test of fit where the counts are thickest.
- **The thin count-line sites** (fewer than 60 days): out of both the fit and the test.

## What the feed can say

The data supports a sentence for one counter and one hour, against its own usual: "6 people walked past the west end of
Blackburne Square in Berwick between 8 and 9 pm, against 7.9 on a usual Monday" (Casey, 7 December), or "2,176 people
passed the counter at Melbourne Central between 4 and 5 pm, as many as on a usual Friday" (the City's counters, already
live, 4 December). It does not support
a city-wide figure of people walking or riding: the counters are a sample in the centre and a few streets beyond, and no
count says how many people are out. While the fall lasts, the count lines support no sentence about their numbers.

## For the orchestrating session

- Files shared with other workstreams: `web/src/live/layers.ts` (two lines, `counters` and `people`) and
  `registry/melbourne/roads.json` (two records). Nothing else outside C's own files.
- Decisions: the contract's view of `daily` and `weekend`; whether the count lines show live while the fall lasts; who asks
  the City of Melbourne about it.
