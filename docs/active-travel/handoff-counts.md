# Hand-over: the counts (workstream C)

Workstream C of `docs/ACTIVE_TRAVEL_PLAN.md`, written 7 December 2026 on branch `claude/active-travel-c-counts-0c8556`
(from `94b3b05`). Commits: `3e3e5aa` Sydney's table, `5eec3e6` Melbourne's table, `0646452` the two adapters, `b1f7b95`
the first hand-over, and the one after it that brings `daily`, `weekend`, the notes and the scooters into the contract.
Nothing was pushed, merged or deployed, and no `.env*` file was touched.

## What is built

- **`shared/movement/sydney/counts.json`**: 5 sources, 322 sites, 269 KB. `npx tsx tools/movement/validate.ts` calls it a
  good counts file, with no warning.
- **`shared/movement/melbourne/counts.json`**: 5 sources, 537 sites, 497 KB; good likewise.
- **`docs/active-travel/scooter-shares.md`**: the share of riders on e-scooters across the count lines by kind of line, time
  of day and weekday against weekend, written by `tools/movement/scooter_shares.py` from Melbourne's table (below).
- **`tools/movement/`**: `counts_sydney.py` and `counts_melbourne.py` write the two tables from open downloads alone;
  `_counts.py` holds what they share (cached polite downloads, ArcGIS and Opendatasoft paging, the kinds of day, the
  typical week); `_xlsx.py` reads the State's workbooks with the standard library; `holidays.py` gives each state's
  public holidays from open lists (Victoria's "Important dates", CC BY 4.0; data.gov.au's national list, CC BY 3.0 AU, to
  2025; nsw.gov.au's table for 2026). Rerun with `python3 -I tools/movement/counts_sydney.py` (or `_melbourne.py`);
  downloads are kept in `.geo/<city>/counts/dl/` and fetched again with `--fresh`. Melbourne's takes about 90 s and 260 MB
  of downloads; Sydney's less. `counts_melbourne.py --until=YYYY-MM-DD` moves its twelve months.
- **`server/src/adapters/roads/melbourne-counts.ts`**: `com-transport-activity-counts` (the City of Melbourne's count lines)
  and `casey-pedestrian-hourly` (Casey's street counters), both `where: 'melbourne'`, each with pure functions
  (`countLines`, `caseyCounters`, `linePlaces`, `lineKind`, `lineName`, `tableUsual`, `caseyUsual`, `holdBack`) tested on
  real replies. The count lines are held back while the feed is at a twelfth (below).
- **`web/src/live/layers.ts`**: two lines. `counters` gains `notSources: /^com-transport-activity/` (its `/count/` would
  otherwise catch the count lines first); `people` takes `/^(com-pedestrian|com-transport-activity|casey-pedestrian)/`.
  `walking`, `riding` and `active-flow` are untouched.
- **`registry/melbourne/roads.json`**: both records `integrated`, with the adapter, what the probes saw, and the fall
  described below; `replaces`, `match` and `adapterWork` dropped. `SYDNEY_SOURCES` in `tests/city.test.ts` is unchanged.
- **`tests/counts.test.ts`** (41 tests under Melbourne, the table and sample tests under Sydney) and six fixtures in
  `tests/fixtures/melbourne/`, listed in its README; the two `counts.optional` samples in `tests/fixtures/movement/samples/`.

## In the contract since its amendments of 7 December

The fields the first tables carried beside the contract are now in it (the orchestrating session's answers of 7 December,
recorded in the plan's amendments, `614e844` on `claude/non-car-movement-modelling-dad473`). C owns the counts part of
`shared/movement/shapes.ts` and `shared/movement/validate.ts`, and changed nothing else in either file.

| Field | Where | What the validator holds it to |
|---|---|---|
| `daily: {weekday, saturday, sunday, days}` | Sydney, `tfnsw-historic-cycle-counters` | A mean is null exactly where its `days` is 0, never zero for a day not counted; a site with only `daily` keeps every hour null and `days` `[0,0,0]`. Where a site has both hours and `daily`, `countsWarnings` warns (never fails) when a kind's daily mean is more than a tenth from the sum of its 24 hours. |
| `daily.forward: [weekday, saturday, sunday]` | Sydney, 24 of the State's riding counters and Bridge Road | The share of each kind of day's riders heading the first of `dirs`, 0 to 1, null where the kind has no mean; only on a site with `dirs`. The daily form of `forward`, so the State's directions are not lost (see below). |
| `weekend` (24 hours) and `weekendDays` | Sydney, `cos-walking-count-surveys` | The City counts one weekend day a wave without saying whether a Saturday or a Sunday. `saturday` and `sunday` stay null with their days 0; a site has `weekend` or `saturday` and `sunday`, never both; counts exactly where `weekendDays` is above 0. |
| `scooters: {weekday, saturday, sunday}` | Melbourne count lines, `ride` | The e-scooters within the riding means, hour by hour over the same days: only on a riding site, null exactly where the riding hour is null, never more than the riders (a hundredth of slack for rounding). |
| `asof`, `note` on a source | every source | `asof` a month or a year; `note` what a reader of the numbers must know, in the provider's words where it gives them. The walking surveys' note quotes the City of Sydney: "counts are carried out for 10 minutes every hour then multiplied by 6". No other source's hours are samples, as far as its page says. |
| `on`, `purpose`, `note` on a site | Melbourne count lines (`on`), the State's counters (`on`, `purpose`) | Words: what the line or loop stands on (path, crossing, cycle lane, road, other; bike path, bike lane), and the State's own word for the site, commuter or recreational. |

A site must be counted on some day: hours for some kind of day, or `weekend`, or `daily`. Good and bad samples:
`tests/fixtures/movement/samples/counts.optional.valid.json` and `.invalid.json`, written by `tools/movement/make_samples.py`
(which still writes the other samples byte for byte as before). `tools/movement/validate.ts` prints `countsWarnings` after
"a good counts file"; that one line and its import are the only change outside C's part of the contract.

**Directions in Sydney's old counters.** The State's 2018-20 workbook gives every counter each way (north and south, or east
and west) beside all directions, and the pair sums to the total on every day of 2019. For riders the split is real; for
pedestrians it is the total halved on nearly every day (at all eleven counters with walkers), which says nothing of
direction, so the walkers keep no `dirs`. The pop-up file splits Bridge Road, Glebe the same way (westbound plus eastbound
is the both-ways column every day); its Dunning Avenue "one direction" is the both-ways column halved, every day, and is
left out. I kept the riders' split as `daily.forward` on the one site rather than as two half-sites: two sites at one
place, each with half the riders, would read to the fit as two counts of the same path.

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
| `tfnsw-historic-cycle-counters` | 37 ride (25 each way), 9 walk | 2019 for the permanent counters; July 2020 to June 2021 for the pop-up cycleways | daily totals only (`daily`) | none | October 2021 |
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
  lines all end by November 2026, no walking site on a road or cycle lane line, every riding line with its scooters hour
  by hour, null where riding is and never more than the riders; Casey's streets only, Super Tuesday at 7 and 8 am only;
  Sydney's old counters daily only, a direction on riders alone; the walking surveys' weekend never under Saturday or
  Sunday, and their note in the City's words.
- Rebuilding for the amendments changed nothing but what was meant: every Melbourne site keeps its id and means, and each
  riding line's share from its new `scooters` is within 0.0015 of the old `scooter`; in Sydney, beside two sources'
  notes, only the 25 riding counters with a direction changed (`dirs` and `daily.forward`), their daily means the same.
- The State's direction columns checked against its totals: each pair sums to all directions on every day of 2019, at
  every counter; the pedestrians' pair is the total halved on 359 of 362 days at Ridge Street and as many elsewhere.
- Each licence read live from its provider before building: all CC BY (4.0, 3.0 or unversioned "CC BY"), the holiday lists
  likewise. Nothing NC, ND or all rights reserved is read.
- The count lines' archive against the API: November's 119,922 rows match one for one, and one line's hour checked by
  value (Swanston Street path LHS, 155 people and 1 cyclist at 8 am on 2 December in both). The API's datetime is UTC, the
  archive's local with its offset; the lines' morning and evening peaks fall in the same hours as the City's pedestrian
  counters', so each row's hour is the hour that begins then.
- `CITY=melbourne npm run probe -- '^com-transport-activity-counts$'` at 10:17 UTC on 7 December: ok, 200 lines placed from
  the December archive, newest hour 7-8 pm, 1 h 18 min after it ended. `'^casey-pedestrian-hourly$'`: ok, 2 counters,
  newest hour 8-9 pm (09:00 UTC), 18 minutes after it ended if the hour is the one beginning then.
- `npm run typecheck`, `npm test` (258 passed) and `CITY=melbourne npm test` (287 passed) all pass; `tests/movement.test.ts`
  is unchanged and passes, and `make_samples.py` writes its samples byte for byte as before.

## Not verified

- Whether Casey's `date` is the start or the end of its hour. The adapter and the table take it as the start; the dataset
  does not say.
- The day of the City of Sydney's bicycle counts: placed under weekday because the peak hours are a working day's.
- Which of Sydenham's two sheds is which in the door-event files (the names differ from the shed list); likewise
  Bankstown ("Bansktown"), Campbelltown and Victoria Cross, matched by name.
- Why the City of Sydney's Park Street counter (A004) counts 250-380 people an hour on weekday nights and 700-970 on
  weekend nights. It may be the Town Hall night buses; it may be a fault. Its 2022 fault (3 July to 11 November) is outside
  the window anyway.
- What the count lines' cameras call an e-scooter on a footpath (below), how often they mistake a bicycle for a scooter
  or the reverse, and the cause of the fall.
- Which way the State's "North" and "East" columns mean (heading north, or on the north side); `dirs` keeps its words.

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
- The live adapter shows no count line while the feed is at a twelfth (the next section), and takes its usual from the
  table, not from the feed's last eight weeks, which straddle the fall.
- The City of Melbourne should be asked. Viveka will be told of the fall, and the letter is hers to send.

**Casey is thin.** Of the ten street channels, two (both in Berwick Village) are marked Active and current on 7 December;
two stopped on 6 December and the rest between September and November. One Cranbourne channel (`807D3A947FB0`) is marked
Deactivated yet still writes plausible counts (28 to 55 people an hour that evening); they are not used. Two Cranbourne
channels share the name "High Street, Middle, East Side" at different points.

**Scooters, and the river.** The full table is `docs/active-travel/scooter-shares.md`; observed, all of it, by the City's
cameras. Across 219 riding count lines, November 2025 to November 2026, 3.8% of the riders counted were on e-scooters
(671,911 of 17.6 million): weekdays 3.8%, weekends 3.7%. By line: paths 6.5%, crossings 3.1%, cycle lanes 3.2%, roads
1.1%, the eleven lines whose names say no kind 9.2%. By time of day the share is highest at weekday midday (6.1%, 10 am to
4 pm) and weekend mornings (6.0%, 6 to 10 am), where cyclists are fewest against scooters, and lowest in the evening and at
night (1.7% to 2.6%); the commuting peaks sit near the mean (3.7% and 3.2% on weekdays). Every cell has 219 lines and at
least 230,000 riders behind it, so the all-lines shares are not thin; by kind of line, only the weekend morning in cycle
lanes and most of the "other" lines' cells are too thin to carry a share, one line holding most of their scooters.

The share is the river's more than the kind of line's. Half of all scooters pass seven lines, all on or beside the Yarra:
Queens Bridge Street path (13.6% of every scooter counted, 45.5% of its own riders, 262 scooters a day), Princes Walk,
Yarra Promenade East and West, Southbank Promenade, and the Capital City Trail's path and cycle lane. The middle line's
share is 1.3% across all lines, 2.0% on paths, 0.5% at crossings, 1.4% in cycle lanes and 0.0% on roads. For a class's
`scooter` in the model, the middle line is nearer a street away from the river than the weighted share is. Either people
ride scooters on those riverside paths in those numbers, or the cameras call something else a scooter there; nothing
here tells which. No Sydney source in `counts.json` tells scooters from bicycles (the City's counts and the State's
counters give riders, cyclists or totals only), so a Sydney share can only be a guess from Melbourne's, and should say so.

**Smaller things.**
- The City of Melbourne's hourly table holds outdoor counters only: the 34 indoor sensors in its list have no rows in
  the year. It writes no row for an hour nobody passed (one zero row in 820,894), and its missing hours are mostly 1 to
  5 am, which is why its days are judged by daytime blocks.
- The City of Sydney's walking survey hours are ten minutes counted and multiplied by six (by hand from 2013, by video
  now, the City says); 28 of its 98,154 values are not multiples of six (3 of them in the waves used).
- The count lines' portal answers `max()` without `group_by` once per row (1,185,477 times), so the adapter asks for the
  newest hour by order. An export that asks for it that way streams the whole table.
- Sydney's pop-up cycleway counters duplicate older counters in places; the duplicates are left out, as are Pitt Street
  and Henderson Road (no placemark) and Smith Street, Wollongong.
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

## The count lines held back while the feed is at a twelfth

Since replaced by Q's judgement of a feed (`shared/movement/quality.ts`): the adapter no longer holds the lines back but
shows each as its usual, labelled, with the reason in the Sources panel. The measurements below still hold.

At the orchestrating session's word (7 December): a count known to be a twelfth of the truth is not published as
observed, with or without a note, nor scaled up, nor greyed. So `com-transport-activity-counts` holds every line back
while the newest hour holds less than 30% of its usual, summed over the lines that have a usual. It then publishes no
entity (clearing the last hour's, which the scheduler would otherwise keep) and fails with a reason the Sources panel
shows: "The City of Melbourne's count lines have reported about a twelfth of their usual counts since 18 November 2026
and are held back until they recover (this hour: 8% of usual)." The scheduler retries within 15 minutes, so the lines
come back by themselves with the first hour at 30% or more. If no line has a usual (the table missing), the lines are
held back as unchecked. The threshold and both messages are `HOLD` in the adapter, the one place for them.

The sum, not the median line's share, because it is the steadier. Measured on every hour of the archive, November 2025
to 7 December 2026, against Melbourne's table: before the fall the sum was under 30% in 7 of 8,810 ordinary hours (the
median line's in 48), and in 21 of 336 public-holiday hours, mostly early mornings (Christmas, New Year's Day, Good
Friday, Easter Monday, King's Birthday, Cup Day); since the fall it is under 30% in 441 of 444 hours (the median line's
in 442). Of the three hours above, two are whole hours, as noted above (5 pm on 19 November, 10 am on 5 December), and
are rightly shown; the third, 11 pm on 4 December, holds 33% by the sum though the median line holds 15%, and would have
been shown. A public holiday is compared with a working day, as the adapter knows no holidays, and is held back only if
it too falls under 30%; so is any hour the whole centre truly empties, which is the price of not showing a faulty feed.

Tests: the fixture hour of 7 December (9% across its eight lines) is held back and the poll clears the lines and fails with the reason; a real hour two
days before the fall (7-8 pm on 16 November, the same eight lines from the archive, written in the API's shape:
`com-transport-activity-counts-before.json`) holds 95% and is shown; scaled to just above and just below 30% it is shown
and held back. `counts.json` is unchanged: its lines still end on 17 November. The registry record says the adapter
withholds while the fault lasts, from 2 pm on 18 November 2026.

## 8 December 2026: each live counter's usual by day of the week, and each feed's spread

Why: an independent review of the present hour (L, round 2) found that a sentence set against the weekday mean is said in
38% of an ordinary week's hours for walking and 54% for riding, and on Monday and Friday nights in 88 to 98% of weeks.
The orchestrating session decided to set it against that day of the week's usual and say it only beyond two standard
deviations of what that hour ordinarily varies by. Melbourne's table now carries both. Sydney has no live counter, and
its table is unchanged.

**`byWeekday`**, on each of the 446 sites of the three live feeds (the City's 100 pedestrian counters, 118 walking and
219 riding count-line sites, Casey's 9 channels): the mean people an hour on Mondays, Tuesdays, Wednesdays, Thursdays
and Fridays, with the days behind each. `Series.by_weekday` in `_counts.py` takes its days from `Series.days`, the same
call that makes `weekday`: whole days by the table's rules, public holidays out, the same window. So the five, averaged by
their days, give back `weekday` to rounding; `validate.ts` checks that for every site and hour, and that the five days sum
to `days[0]`. Days behind each weekday: the City's counters 22 to 52 (96 of 100 have 40 or more of every weekday); the
count lines 1 to 52 (23 thin sites have fewer than 4 of some weekday); Casey 4 to 18.

**`spread`**, on each live source, for each mode it counts: `mean`, `sd` and `weeks`, each seven rows from Monday to
Sunday of 24 hours from midnight, and `period`. Exactly how it is made (`_counts.spread`):

1. Take every site of that feed and mode in the table.
2. For each day that is not a public holiday, the sites that counted that day are those for which it is a whole day
   within the window their means were made from.
3. For each hour of that day, the ratio is the people those sites counted in the hour, summed, over the sum of the same
   sites' usual for that day of the week and hour: `byWeekday` from Monday to Friday, `saturday` and `sunday` at the
   weekend, rounded as the table writes them. Every such site counts, however quiet.
4. For each of the 168 hours of the week, `mean` is that ratio's mean over the weeks, `sd` its standard deviation about
   that mean (n − 1 below; null with fewer than two weeks), and `weeks` how many lie behind them.

A line for the page, with the numbers for the hour filled in: "The usual is the mean for this hour on Fridays over the 49
weeks to 5 December 2026, public holidays aside; this hour ordinarily varies by 16% either way." (For 8 pm on Fridays, the
City's counters' `weeks` is 49 and `sd` 0.16.)

The weeks behind each:

| feed, mode | days behind it | weeks an hour |
|---|---|---:|
| City's pedestrian counters, walking | 7 December 2025 to 5 December 2026 | 48 to 52 |
| count lines, walking and riding | 18 November 2025 to 17 November 2026 | 48 to 52 |
| Casey's channels, walking | 28 July to 6 December 2026 | 18 to 19 |

Nothing after the count lines' cut of 17 November enters a mean or a spread. A test holds the period to that day.

What came out:

| feed, mode | sd, 9 am to 6 pm: median (range) | sd, midnight to 6 am: median | mean ratio, range |
|---|---|---:|---|
| City's counters, walking | 0.127 (0.089 to 0.235) | 0.192 | 0.999 to 1.002 |
| count lines, walking | 0.163 (0.119 to 0.399) | 0.369 | 0.973 to 1.056 |
| count lines, riding | 0.203 (0.135 to 0.353) | 0.489 | 0.981 to 1.074 |
| Casey, walking | 0.439 (0.274 to 1.603) | 1.031 | 0.521 to 1.245 |

- The mean ratio is one where the same sites count every week. The count lines stray a few percent because lines come
  and go over the year.
- Casey strays far, so `mean` is written beside `sd`. Its nine channels have spans of 38 to 122 days, and at night their
  summed usual is under one person an hour, so the ratio jumps between 0 and 6. Casey's spread is wide for that reason,
  and a sentence on Casey's sum will rarely be said.
- On the year itself (in sample, so a new year will pass a little more often), an ordinary hour is more than two `sd`
  from one in 5.1% of hours for the City's counters, 5.3% for the count lines' walking, 5.1% for their riding and 5.5%
  for Casey. Against the same day-of-week usual at a flat 15%, the share is 30%, 44%, 50% and 76%.
- The sentence takes only counters whose usual is 20 or more. Over those, the daytime `sd` is the same to 0.001 for the
  City's counters and the count lines' walking. For riding it is 0.016 wider at the median (up to 0.038), and for Casey up
  to 0.23 wider. If L wants the spread of exactly its own sum, a second field over those counters is a small change.
- A sentence that sums two feeds (the City's counters with Casey's) has the spread of that sum, not of either. Casey
  carries 1.6% of the walking sum at noon on weekdays, so the City's spread stands for it.

Checked against the review's independent working. Its `dow.py`, run unchanged on the new table, still finds its 2,230
weekday means matching. Its day-of-week means equal `byWeekday` at every one of the 53,520 site, day and hour means
after rounding, with the same days behind each. From the table's fields alone, the review's table of ordinary days comes
back: the same 21 weekday hours past 15% for walking (Monday 6 pm to midnight ×0.85 down to ×0.56, Friday 7 pm to
midnight ×1.25 up to ×1.87, and the rest), and riding's ×1.18 at 8 am on Tuesdays and ×0.68 at 8 am on Fridays.

The new table equals the old with `byWeekday` and `spread` removed; an unchanged rebuild beforehand gave the old table
byte for byte. Melbourne's table grows from 496,571 to 825,438 bytes (313 KB of `byWeekday`, 10 KB of spreads). The
server reads it in `countsTable()` (`server/src/adapters/roads/_quality.ts`). Run on node 22.23.1 with
`--max-old-space-size=640`, the read keeps 2.0 to 2.4 MB of heap (1.5 MB before), adds at most 5.0 MB while reading
(2.2 MB before) and blocks for 5 to 6 ms (3 to 7 ms before). `countsTable()` keeps only the sites, so whoever uses a
feed's `spread` reads it from `sources`. That is for L and the adapters' round; nothing under `server/` or
`shared/movement/quality.ts` was touched, and no panel shows anything new.

Tests: eight in `tests/counts.test.ts` ("each live counter's usual by day of the week ..."), seven of which fail on the
code before. The good sample passed before, because the old validator ignores fields it does not know. Five in
`tools/movement/tests/test_counts.py`, worked by hand on invented days (a holiday, a day short an hour, a site counting
on some days only), all failing before. Two samples, `counts.weekdays.valid.json` and `counts.weekdays.invalid.json`, are
appended by `make_samples.py`; the other samples are unchanged. Typecheck is clean; `npm test` passes 382 for Sydney and
457 for Melbourne.

## 10 December 2026: the Southern Cross Bridge line is on a path

`com-transport-activity-counts:49131` (ride and walk) was written `on: crossing`. The City's own record says path: its
`countlinename` is `S11_SouthernCrossBridge_path_bn003` (sensor 943, the sensor's only line), read again on
10 December from the live dataset and from the archive's months. Over the live dataset's twelve months the line has
3,277,001 pedestrians, 19,665 cyclists, 1,638 e-scooters and 1,737 motorbikes, with no car, van, bus, truck, taxi or
minibus. `line_kind` in `counts_melbourne.py` took the "Cross" of Southern Cross for a crossing. It now drops
"Southern Cross" before reading the name. Of the archive's 224 lines, this one alone changes. The rebuilt table equals
the old one except for `on` on those two counts.

The live adapter's own `lineKind` (`server/src/adapters/roads/melbourne-counts.ts`) had the same rule. At the
orchestrating session's word it is mended in the same way, and the two now agree on all 224 lines. On the line's panel
the row "On: crossing" becomes "On: path". When the line is counted, its status becomes "Counted by computer vision
across a line on a path, …" in place of "… on a crossing, …". Shown as its usual, as while the feed is at a twelfth,
its status names no kind and does not change.

## What the feed can say

The data supports a sentence for one counter and one hour, against its own usual: "6 people walked past the west end of
Blackburne Square in Berwick between 8 and 9 pm, against 7.9 on a usual Monday" (Casey, 7 December), or "2,176 people
passed the counter at Melbourne Central between 4 and 5 pm, as many as on a usual Friday" (the City's counters, already
live, 4 December). It does not support
a city-wide figure of people walking or riding: the counters are a sample in the centre and a few streets beyond, and no
count says how many people are out. While the fall lasts, the count lines support no sentence about their numbers.

## For the orchestrating session

- Files shared with other workstreams: `web/src/live/layers.ts` (two lines, `counters` and `people`),
  `registry/melbourne/roads.json` (two records), the counts part of `shared/movement/shapes.ts` and
  `shared/movement/validate.ts` (the new `countsWarnings` is exported beside `validateCounts`), one line and an import in
  `tools/movement/validate.ts` (it prints the warnings), and four samples appended to `tools/movement/make_samples.py`
  (two on 7 December, two on 8 December). Nothing else outside C's own files; `tools/movement/tests/test_counts.py` is
  C's own.
- Settled 7 December: `daily.forward` kept; the State's pedestrian directions dropped (said on the source's note); the
  count lines held back while the feed is at a twelfth; the letter to the City of Melbourne is Viveka's.
