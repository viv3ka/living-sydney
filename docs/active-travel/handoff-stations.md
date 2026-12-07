# Workstream S, stations and stops: hand-over

Branch `claude/active-travel-s-stations-200be7`, cut from `claude/non-car-movement-modelling-dad473` at 94b3b05. Nothing
is pushed, merged or deployed. Nothing was written outside the worktree: the downloads (4.5 GB for Sydney, 2.7 GB for
Melbourne) are in its own `.geo/dl/movement/`, and the bake caches were only read.

| Commit | What |
|---|---|
| 42bff7c | `tools/movement/stops.py` begun: the fetches, Sydney's rail and taps, the reducer for loads in bands of twenty |
| 782959f | the rail assignment file reduced too, the exchange capped at one, each line's usual fullness tallied |
| 86f3a87 | Sydney's `stations.json`, its usual fullness and the stops' trip-end arrays |
| b95debb | Melbourne's `stations.json` and trip-end arrays |
| ff8ae8b | `tests/stations.test.ts` |
| 6aaad70 | the light rail stops the location list lacks, placed from OpenStreetMap |
| 3a65c24 | the registry: what is now read, and what each source turned out to be |
| 4f303ef | the Sydney reduction made the same on every run (see "What was verified") |
| f4d3e05 | this note |
| b9627c3 | the large grounds and the stations and stops that serve them, asked for after the note was first written |

Run it again with `/Users/viveka/living-sydney/.geo/venv/bin/python -I tools/movement/stops.py <sydney|melbourne> all`,
or one step at a time with `fetch`, `reduce` and `write`. `fetch` downloads each file once and skips those already
there. `reduce` takes about 15 seconds for Sydney and 7 for Melbourne on this Mac. `write` makes the committed files from
the reduction in a few seconds. The script needs the bake's OpenStreetMap extract (`.geo/<city>/osm/city.osm.pbf`) and, for
Sydney, the bus timetable (`.geo/sydney/misc/gtfs.zip`); in this worktree both are clones of the pinned cities' caches.

## What was built

- **`tools/movement/stops.py`**, one script for both cities. Every request it makes is a plain GET with a generic
  User-Agent (`open-data-client/1.0`). A broken download resumes with a Range header. Requests to the Opal bucket also
  carry the Referer header its pages ask for. Every file it reads is downloaded data, so it runs
  under `python -I`. Its intermediate results are in `.geo/<city>/movement/stops-work/`, which is not committed.
- **`shared/movement/sydney/stations.json`** (1.46 MB, about 194 KB gzipped). It holds 364 entries:
  - 200 stations: 107 suburban, 45 intercity and suburban, 25 metro, 17 intercity, 5 on all three, 1 metro and suburban;
  - 58 light rail stops;
  - 37 wharves;
  - 69 bus stop groups, the busiest: those where 1,500 or more people get off on a weekday;
  - beside them, 22 large grounds (see "The large grounds and venues").
- **`shared/movement/melbourne/stations.json`** (2.00 MB, about 250 KB gzipped). It holds 1,328 entries:
  - 216 stations: 195 suburban, 14 intercity and suburban, 7 intercity;
  - all 962 tram stop groups;
  - the 150 busiest of 11,722 bus stop groups. The cut falls at 112 people off on a weekday;
  - beside them, 16 large grounds.
- **The trip-end arrays** for every stop, not only those in `stations.json`. They are in `.geo/<city>/movement/stops.npz`,
  which is not committed:
  - Sydney: 25,859 rows (200 stations, 25,606 stops, 53 wharves), 4.6 MB;
  - Melbourne: 18,984 rows, 1.5 MB.

  Their manifests, which are committed, are `shared/movement/<city>/ends.stops.manifest.json`. Each manifest names every
  array, the days and hours, and every source with its licence and date. The arrays are:
  - `alight` and `board`, shaped [rows, 3 kinds of day, 24 hours];
  - their bounds `alightLo`, `alightHi`, `boardLo` and `boardHi`;
  - `services`;
  - `streetShare`;
  - `src` and `basis`.
- **The usual fullness kept for later** in `.geo/<city>/movement/fullness-kept.json`, which is not committed:
  - Sydney: the mean load against seats of 30 lines whose categories have no meaning in people (trains, ferries, L1,
    Newcastle);
  - Melbourne: each of 23 lines' mean load arriving at each station, for the day Victoria's feeds report fullness.
- **The quarter-hours** of Melbourne's train counts, by station and kind of day, in
  `.geo/melbourne/movement/stops-work/counts.npz`. `stations.json` holds hours only.
- **`tests/stations.test.ts`**, nine tests that run in both cities.
- **The registry**:
  - Nine records were moved to `baked`, each with its adapter work rewritten to say what is read and what was found:
    - Sydney: `tfnsw-station-entries-exits`, `tfnsw-opal-tap-on-off-samples`, `tfnsw-opal-tap-data`,
      `tfnsw-opal-assignment-models`, `tfnsw-location-facilities` and `tfnsw-station-entrances-pathways`;
    - Melbourne: `tv-train-service-passenger-counts`, `tv-metro-station-entries` and
      `tv-monthly-average-patronage-day-type`.
  - Sydney's `tfnsw-station-typical-day` stays `verified`; it is used as a check only.
  - Sydney's `tfnsw-gtfsr-occupancy` stays `restricted`; its limitations now give the categories' meanings.
  - Melbourne's `ptv-gtfs-schedule` gains a line on what this script reads from it.
  - A new record in each city's `culture.json`, `wikidata-venue-capacity` (`baked`), says what is read from Wikidata for
    the grounds.
  - The generated `_status.json` reports were left alone.

## The contract, and where this work steps beside it

Both files validate against `shared/movement/shapes.ts` (`npx tsx tools/movement/validate.ts <file>`). The contract was
not changed. Five fields on a station, and one list beside the stations, sit outside it; the validator ignores them, and
the test file types them:

- `entrances`: each station's entrances as places (`lat`, `lon`, `src`, `name`). There are three sources:
  - Transport for NSW's entrance list (688 entrances at 195 of Sydney's 200 stations);
  - the PTV timetable's entrances (794 at 210 of Melbourne's 216);
  - OpenStreetMap's, added only where they lie more than 20 m from those and within 250 m of the station (75 in Sydney,
    15 in Melbourne).

  **`nodes` is empty everywhere**, because N's network does not exist yet. The plan asks for nodes, so N, or whoever
  first holds both, must snap these places to N's nodes.
- `lines`: the lines that call at the station or stop, as the timetable or assignment files name them.
- `streetShare`: the share of a station's people who pass its gates, from 0 to 1. Sydney's figures are gate counts
  already, so it is 1 there. Melbourne's is the year's entries over the counts' boardings; for example, Flinders Street
  is 0.41, North Melbourne 0.33 and Richmond 0.34.
- `shape` (Sydney only): for each profile and kind of day, where its hours came from. The value is `model` (the
  assignment week), `sample` (the station's own Opal week) or `nearest` (borrowed from the nearest station that has
  hours).
- `venues`, on a station or stop that serves a large ground: `[{id, m}]`, nearest first. `id` is the ground's Wikidata id
  and `m` the metres to its mapped outline. The grounds themselves are in the file's top-level `venues` (see "The large
  grounds and venues").

The contract puts the trip ends in `tools/movement/ends.py`, but that file is G's, and wave-1 workstreams do not edit each
other's files. The stops' arrays are therefore written by `stops.py`, to `.geo/<city>/movement/stops.npz`, with a
manifest in a form of my own (`ends.stops.manifest.json`), since G's manifest form was not yet merged when this was
written. Whoever merges G and S should either have `ends.py` read `stops.npz`, or fold the manifest into G's form; the
arrays need not change.

## What was verified, and how

### Sydney

- **Totals.** For each of the 258 stations and light rail stops in the box, the rebuilt year from November 2025 to
  October 2026 (the hours summed over the kinds of day, times the days of each kind) matches the published total
  within 2%. Across the box, exits are 384,769,665 published and 384,778,144 rebuilt; entries are 387,316,112 published
  and 387,312,272 rebuilt. 70 station-months say "Less than 50" and are counted as 25.
- **The hours against the 2023 typical day.** The provider's own workbook gives four time bands. I compared those bands
  with this table's weekday at the 170 stations in both:
  - in the band furthest off, the median station differs by 6 points of the day's share for entries and 5 for exits;
  - 41 stations differ by more than 10 points for entries, and 22 for exits;
  - at the median station, this weekday's exits are 0.985 of 2023's.
- **The Opal sample weeks against the assignment model's week.** The two sources disagree about the hours. At the median
  station they put about a tenth of the day's people in different hours (half the L1 distance between the two
  profiles):

  | Kind of day | Alightings | Boardings |
  |---|---|---|
  | weekday | 0.108 (116 stations) | 0.102 (100 stations) |
  | Saturday | 0.121 | 0.107 |
  | Sunday | 0.099 | 0.116 |

  The worst stations reach about 0.3: Sydenham, Padstow, St James and Pyrmont Bay. The model week is used wherever
  services ran in every hour from 6 am to 9 pm, because it is from November 2026 and the samples are from 2020 or 2016.
  The tally by station and kind of day is 1,370 from the model, 35 from a sample week and 143 borrowed from the nearest
  station.
- **The exchange fitted to the taps.** The assignment files give loads, not people getting on and off. In each hour of
  the week, the people off are the fall in the load plus a share β of the people who could have changed places without
  changing the load. β is fitted so that boardings match Opal Tap Data's tap-ons for the mode.
  - Week boardings come within 1% of tap-ons for every mode:

    | Mode | Boardings | Tap-ons |
    |---|---|---|
    | rail | 7,271,326 | 7,260,500 |
    | light rail | 967,856 | 966,400 |
    | ferry | 334,590 | 335,400 |
    | bus | 5,446,718 | 5,400,400 |

  - β stays small: at 8 am on a Tuesday it is 0.032 for rail, 0.082 for light rail, 0.012 for ferries and 0.018 for
    buses.
  - The highest weekday values are 0.389 for rail (3 am on Friday), 0.16 for light rail and 0.023 for buses. For
    ferries β reaches 1, its cap, and five ferry day-hours still fall short of the tap-ons.
  - In 8 rail, 20 light rail, 15 ferry and 53 bus day-hours, the rises in the load alone already pass the tap-ons.
- **Buses and wharves against Tap Data's centres.** Opal Tap Data gives taps for six centres. Against each, the ratio
  of this table's boardings to tap-ons is:

  | Centre | Bus | Ferry | Light rail |
  |---|---|---|---|
  | Sydney CBD | 0.92 | 0.81 | 0.83 |
  | Parramatta | 1.07 | **0.31** | |
  | Chatswood | 1.24 | | |
  | Macquarie Park | 0.91 | | |
  | North Sydney | 1.04 | 1.24 | |
  | Strathfield | 0.77 | | |

  Parramatta's wharf is the outlier, and I could not find why. The centres' edges are mine, drawn from the stops'
  suburbs, and may not be Transport for NSW's.
- **The same output on every run.** A bus TRIP_ID in the bus file can carry two buses, each with its own TRIP_CODE, and
  now and then two depots. Read as one trip, their calls interleaved in an order that changed between runs, and wharf
  and bus figures moved by up to 20 people an hour. A trip is now the id, code and depot together (ties fall from 22,163
  rows to 2,639). The ties that remain are broken in a fixed order, and a stop's place is a median, not a mean. Two runs
  now give byte-identical `stations.json` and identical arrays in both cities.

### Melbourne

- **Train counts against station entries.** I compared the counts' boardings over the year with the published entries,
  at the 222 stations in both:

  | Measure | Value |
  |---|---|
  | Boardings | 235,848,269 |
  | Entries | 178,480,700 |
  | Ratio | 1.32 |
  | Ratio after the entries' own 5% uplift | 1.26 |
  | Median station | 0.976 |
  | Stations more than 10% off | 64 |

  The gap is people changing trains: they board twice and enter once, so the gap is largest at the interchanges.
  This is why Melbourne's stations carry a `streetShare` of less than 1.
- **The network.** Boardings are 248,731,865 and alightings 248,660,047. Before summing:
  - 14,591 rows with no time at all (338,160 people) were dropped. Rows with only a departure time took it as their
    arrival.
  - Services whose counts were all zero were left out: 36,597 of 844,267 Metro services, and 1,259 of 114,293 V/Line.
    Each hour's figure is then scaled by the services that called over the services with data.
- **The days.** The year has 250 weekdays (normal and school holiday together), 51 Saturdays and 64 Sundays. Public
  holidays are counted as Sundays.
- **Names and ids.** Every station in the counts is found in the timetable, and every station has feeds.

### Both

- **Validation.** Both files validate.
- **Fixtures.** Every station and stop group the vehicle feeds' fixtures name is found:
  - Sydney: the schedule `tests/tfnsw.test.ts` builds (Central's platform, Circular Quay's wharf side), named as
    `_tfnsw.ts` names a stop;
  - Melbourne: every metro platform and every tram stop in the box in `tests/fixtures/melbourne`, by name and by id, and
    the stops of the constructed realtime file. The real tram reply of 6 December gives no stop for any of its eight
    trams, so that part of the test only binds a later reply.
- **Truth labels.** No profile is marked `count`:
  - Sydney: everything is `spread`, since it is the provider's counts spread by us;
  - Melbourne stations: `model`, since it is the department's model;
  - Melbourne trams and buses: `spread`.
- **Tests.** `npm run typecheck` passes. `npm test` passes (16 files, 248 tests, 53 skipped). `CITY=melbourne npm test`
  passes (14 files and 2 skipped, 259 tests, 42 skipped). These were run on b9627c3's files.

## What was not verified

- **Sydney's feed ids against the live feeds.** A station's `ids` are its TSN, the parent stop id in Transport for NSW's
  timetables (Town Hall is `200070`). The trains feed reports a platform's stop id, so a vehicle is matched through the
  timetable's parent or by name, as `stopName` in `_tfnsw.ts` does. Light rail stops list their platform ids, and bus
  groups list every stop id in them. None of these was checked against the keyed timetables, because no key was read
  here and only the bus bundle is cached. **The orchestrating session should check the names and ids against a day of
  live stop ids before L relies on them.**
- **Two light rail stops are not placed**, because neither OpenStreetMap nor the week knows them: Fish Market, which is
  new, and Newcastle Interchange, which is outside the box anyway.
- **Sydney's weekday is a school-term week.** The model week, 23 to 27 November 2026, is a term week, scaled to the
  year's mean weekday. School holidays are not told apart.
- **The 2016 and 2020 sample weeks** come from before the pandemic and before Metro's city section. They are used for 35
  station-days only, and the comparison with the model week is the only check on them.
- **Entrances** were taken as given. Transport for NSW's list is from 2020, so new Metro stations (Crows Nest, Victoria
  Cross) have none, nor do Chester Hill, Erskineville and Leppington. None was checked on the ground.
- **Melbourne's tram and bus stops** have no stop-level source to check against (see the next section).
- **Pulses.** Nothing here has been tried on recorded vehicle arrivals; that is L's test.
- **The grounds' capacities and reaches** were not checked against the venues' own figures or the event-day travel
  advice. The reaches are mine.
- **The feeds' categories over a week.** The plan's week of the keyed server's occupancy snapshots is the orchestrating
  session's to record, and was not attempted here.

## What each source turned out to be

### Sydney (all CC BY or CC BY 4.0)

- **Station entries and exits by month** (`tfnsw-station-entries-exits`). Monthly entries and exits at 381 stations and
  light rail stops; light rail stops count taps on and off. Small months say "Less than 50". It is the only true count
  here, but by month, not by hour. The year read is November 2025 to October 2026.
- **The Opal tap samples** (`tfnsw-opal-tap-on-off-samples`). Taps by quarter-hour at stations, wharves and light rail
  stops for eight sample weeks of 2016 and 2020. Rows with fewer than 18 taps are absent rather than zero, so a quiet
  station's day has holes. That is why a sample week is used only where every hour from 6 am to 9 pm has taps.
- **Opal Tap Data** (`tfnsw-opal-tap-data`). Daily files of taps on and off by mode, hour and region, sent with the
  Referer header. Every total read here is a multiple of 50. It gives the level of each kind of day, the β fit, and the
  six centres' check.
- **The Opal Assignment Models** (`tfnsw-opal-assignment-models`). The model's load on every vehicle arriving at every
  stop, in bands of twenty people, for rail (ROAM), light rail (LOAM), ferries (FOAM) and buses (BOAM). One pipe-separated
  file per day sits in the same bucket. The files gave much more than expected: the hours of each station, the people
  at every wharf and bus stop, the services that call, and each line's fullness. Their quirks:
  - **ROAM** has one row per train, station and card type; "All card types" is the whole load. A train that forms the
    next service runs under one NEW_TRIP_NAME and is ordered by arrival time. Regional NSW TrainLink services are left
    out.
  - **FOAM and LOAM**: file D holds all of day D−1 and part of day D, so service day D is read from file D+1. Six FOAM
    rows have no run number and are dropped.
  - **BOAM** has 10.5 million rows for the week. Rail replacement buses are left out, because the documentation says
    their occupancy "should be ignored". A TRIP_ID can carry two buses (see above), and 220 rows have no TRIP_ID.
  - A band is a range, not a count. The fall in a band's middle across a stop is only the least that can have happened.
- **Location and facilities** (`tfnsw-location-facilities`). Every station, light rail stop and wharf with its TSN and
  place. Newcastle Interchange and Fish Market are missing.
- **Station entrances** (`tfnsw-station-entrances-pathways`). `stationentrances2020_v4.csv`, as of 2020.
- **The typical day, 2016 to 2023** (`tfnsw-station-typical-day`). Four time bands a year. Used as the check above, and
  nothing else.
- **The realtime documents** (behind `tfnsw-gtfsr-occupancy`). These define the categories for buses, Metro, L2, L3 and
  L4, and for no other mode (see the next section but one).
- **The bus timetable's `routes.txt`** (from the cached bundle). It turns a route number in the bus file into the route
  ids the bus feed reports. Four networks are read: Sydney, Blue Mountains, Temporary and "Unknown Description", with
  school routes used only where a number has no other route. 39 route numbers in the box match nothing. They are rail
  replacement codes such as 71T1 and 60T8, Blue Mountains specials, and school codes; their fullness is not in the
  table.

### Melbourne (all CC BY 4.0)

- **Train Service Passenger Counts** (`tv-train-service-passenger-counts`). One row per train per station for 2024-25:
  boardings, alightings and the load arriving, from the department's model of surveys, myki and barrier counts. It is
  a model, not a count, and is labelled so. Read once, streamed, into station by kind of day by quarter-hour.
- **Metro station entries** (`tv-metro-station-entries`). Annual entries by station. Used for the check above and for
  `streetShare`.
- **Monthly average patronage by day type** (`tv-monthly-average-patronage-day-type`). The mean day's boardings by mode
  and month. A weekday here is 199/250 of a normal weekday and 51/250 of a school holiday one. The latest twelve months,
  April 2025 to March 2026, give the weekday, Saturday and Sunday levels:

  | Mode | Weekday | Saturday | Sunday |
  |---|---|---|---|
  | Trams | 450,924 | 415,445 | 291,520 |
  | Metropolitan buses | 369,902 | 200,380 | 139,825 |

- **The PTV timetable** (`ptv-gtfs-schedule`). Stop names and ids as the vehicle adapters name them, entrances, and the
  services at each stop on 9, 12 and 13 December 2026 (a weekday, a Saturday and a Sunday).
- **The realtime feeds' documentation.** It defines none of the occupancy categories for any mode.

## The quality of the bus-stop and tram-stop figures

**Sydney's bus stops are reasonable at the level of a centre and weak at the level of a stop.**

- *The centres.* Each figure comes from the model's loads on real buses in a real week, scaled to the year. All six
  centres come within 25% of the taps, from 0.77 at Strathfield to 1.24 at Chatswood.
- *A single stop.* The bands of twenty are coarse. At the median stop with 50 or more people off on a weekday, the
  least the bands allow is 0.026 of the estimate and the most is 21 times it. Across all stops, the bands allow from
  52,435 to 34,999,464 weekday alightings against an estimate of 895,864. Read a single quiet stop's figure as a rough
  share of its route's riders, not as a count. The bounds are in the arrays (`alightLo`, `alightHi`) for anyone who
  wants them.
- *Wharves* are the same reading on bigger vessels. Parramatta's is a third of its taps, so treat that wharf's figure as
  doubtful.

**Melbourne's tram and bus stops are the timetable's shape and nothing more.**

- Each mode's network total for the day is divided among the stops in proportion to their services. Within an hour and
  kind of day, every tram call sets down the same number of people, wherever it stops: Bourke Street Mall on Swanston
  Street gets 2.0 people per tram at 8 am on a weekday, the same as a suburban stop.
- So the centre is understated and the ends of lines overstated. The figures carry no knowledge of where people go.
- They are labelled `spread`, and M should give them little weight, or reweight them by G's land use, before letting
  them drive a street.
- No open source gives Victorian tram or bus boardings by stop.

## What the occupancy categories mean

| Feed | Meaning in people | Source |
|---|---|---|
| Sydney buses | MANY_SEATS_AVAILABLE: half the seats or fewer aboard; FEW_SEATS_AVAILABLE: the seats or fewer; STANDING_ROOM_ONLY: more than the seats. The other four are not to be used. | Bus Technical Document v4.4, 1.25.1.6 |
| Sydney Metro (M1) | the same three | M1 guide v1.1, 1.24 |
| Light rail L2, L3 (CBD and South East) and L4 (Parramatta) | the same three | CSELR v1.0, PLR v1.3 |
| Sydney Trains | none: the categories are used without adopting their meaning | RTTA v3.7 |
| Sydney Ferries, Manly Fast Ferry, L1, Newcastle | none given | |
| Every Victorian feed | none given | |

In `stations.json` the meanings become people through the median vehicle's seats in the assignment week. Buses have
46 seats, so MANY is 0 to 23, FEW is 24 to 46 and STANDING is 47 or more. Metro has 378 seats and light rail 96. Each
line's shares, though, were tallied against each arrival's own vehicle. An articulated bus or a double-decker has more
seats than 46, so a STANDING report from one means more people than 47; `busBody` in `_tfnsw.ts` can tell such a bus
from its model. Shares are for indices 1 to 3; the other four are always 0.

The lines with shares are:

- 818 bus route ids, as the bus feed's `route` gives them, for example `2509_333`;
- `M1`;
- `L2`, `L3` and `L4`.

Each line has 500 or more arrivals at stops in the week. **A cell may rest on very few arrivals:** about 18% of the
bus lines' filled hours rest on fewer than 40 arrivals, which is one or two buses. The file gives a count for the line,
not for the hour. If L seeds its running means from this table, it should give a seed little weight. Adding a count per
cell would be a small change to `stops.py` and an addition to the contract; I left it for the orchestrating session to
decide.

## What M and L must know

**For M**

- *Who is counted at stations.*
  - Sydney's station `alight` and `board` are gate exits and entries: people who pass the gates, with interchange inside
    the station already left out. Light rail stops are taps.
  - Melbourne's stations are boardings and alightings, interchange included. Multiply by `streetShare` to get the people
    who reach the street. It is one share for the whole year, applied to both alighting and boarding.
  - Bus stops and wharves are alightings and boardings. A change between two buses at one stop is counted at both ends.
- *Which arrays to use.* The arrays hold every stop. `stations.json` holds only the busiest bus groups, so use the arrays
  for the model:
  - Sydney's arrays add up to the assignment week scaled to the year;
  - Melbourne's bus total is the whole network's.
- *Hours and days.* Hours are 0 to 23, local time, on the mean day of each kind. NaN or null means no source gives the
  hour; it is not zero.
  - Sydney: the weekday is a school-term weekday.
  - Melbourne: the weekday mixes term and holiday days, and public holidays count as Sundays.
- *Quarter-hours.* Melbourne's train counts by quarter-hour are in `counts.npz`, if the model wants finer than hours.
- *Weight.* Give little weight to Melbourne's tram and bus stops and to quiet Sydney bus stops (see above). Give most to
  stations.
- *Entrances.* They are places, not nodes; N's nodes still have to be found for them.

**For L**

- *Matching a vehicle to a station.* Use the station's `feeds`: `adapter`, then `ids` or `names`.
  - Sydney trains report platform ids. Resolve them to the parent through the timetable, or by `stopName`.
  - Melbourne's names are as `stopLabel` in `_ptv.ts` gives them ("Flinders Street Station", "… (stop 45)").
  - Check Sydney's ids against live data first (see "What was not verified").
- *The pulse's size.* `perService` is what one vehicle usually sets down at the hour: the hour's alightings over the
  vehicles that called. Some examples:
  - Town Hall, a weekday at 8 am: 212 people per train (20,986 in the hour);
  - Flinders Street at the same hour: 132 per train;
  - Circular Quay Wharf: 61 per ferry.
- *Fullness, by city and mode.*
  - **Sydney buses, M1, L2, L3 and L4:** a report can be set against the line's usual for the hour. Route 333 at 8 am
    on a weekday is usually 55% many seats, 33% few and 12% standing; M1 is 54%, 17% and 29%.
  - **Sydney trains, ferries, L1 and Newcastle:** there is no usual in the table and no meaning in people. A "fuller than
    usual" for these can come only from the server's own running mean of the live categories, once it has four weeks.
  - **Melbourne:** there is no fullness at all, because the feeds report none. Each train's usual load at each station
    is kept in `fullness-kept.json` for the day they do.
- *Grounds.* `venues` on a station names the large grounds it serves, with the distance (see "The large grounds and
  venues"). A capacity is Wikidata's or null, and a crowd made from it is a simulation from capacity.
- *Labels.* Every station's and stop's figures are estimates. None may be shown or spoken of as a count of people on a
  street.

## The large grounds and venues

Added after the first version of this note, at the orchestrating session's request, for the present hour's crowds at the
grounds. Viveka's words on decision 6: "Crowd simulation from capacity is fine, just say that's what it is."

**Which grounds.** No venue list for Sydney or Melbourne exists in `server/src/adapters/culture/`: `_venues.ts` is Boston's,
and the registry's `venues-sydney` has not been built. The list is therefore made by rule:

- every area OpenStreetMap maps in the box as a stadium, a racecourse or an exhibition or convention centre and links to
  a Wikidata item;
- plus the grounds it does not link, found by their English Wikipedia titles (`VENUE_TITLES` in `stops.py`). Sydney has
  ten, among them the SCG, Randwick Racecourse and Sydney Showground. Melbourne has five: Melbourne Park, Moonee Valley,
  Caulfield, Albert Park Circuit and the Sidney Myer Music Bowl;
- less any that Wikidata states holds fewer than 10,000.

| City | Grounds | With a stated capacity | Stations and stops that serve one |
|---|---|---|---|
| Sydney | 22 | 16 | 64 |
| Melbourne | 16 | 7 | 113 |

**Capacities.** Each capacity is Wikidata's maximum capacity (P1083), CC0, read on 7 December 2026. The rule is the
preferred value, else the only one, else the latest dated; where several values leave nothing to choose by, it is null.
Where Wikidata states none, the capacity is null, never a figure from anywhere else. Some examples:

- the MCG, 100,024;
- Accor Stadium, 83,500;
- Marvel Stadium, 56,771 (its preferred value, of two);
- the SCG, 43,649;
- AAMI Park, 30,050;
- CommBank Stadium, 30,000;
- Rod Laver Arena, 14,820.

**Null capacities.** Allianz Stadium, every racecourse (Randwick, Rosehill, Flemington, Caulfield and the rest), Melbourne
Park as a whole, Albert Park Circuit, ICC Sydney, the Melbourne Convention and Exhibition Centre and Princes Park carry
null. Coburg City Oval comes in by the rule with null, though it is small.

**Places.** A ground's outline and name are OpenStreetMap's, so the names are the current ones ("Marvel Stadium").
Wikidata's name is kept beside it as `wikidataName` where it differs ("Docklands Stadium"). Belmore Sports Ground and
Albert Park Circuit have no linked outline and are a point from Wikidata, so their distances are to that point.

**What it leaves out.**

- Sydney Showground has neither a point nor a linked outline, and is left out.
- Brookvale Oval (named "Lottoland" in OpenStreetMap) and Leichhardt Oval are served only by buses, and none of their
  stops is among the bus groups in `stations.json`. They are listed with no stations.

**Which stations serve a ground.** A station or wharf serves a ground within 1,500 m of its outline, a light rail or tram
stop within 500 m, and a bus group within 300 m. The distance is measured from the station's place or its nearest
entrance. These reaches are mine, not a provider's: the event-day routes Transport for NSW and PTV publish were not read.
`m` is given so that L can take a shorter reach. Some examples:

| Ground | Serving stations and stops |
|---|---|
| Accor Stadium | Olympic Park station, 311 m |
| SCG | Moore Park light rail stop, 205 m |
| Allianz Stadium | Moore Park light rail stop, 465 m |
| MCG | Jolimont station, 202 m; Richmond station, 577 m; tram stops 7B and 7C, 104 m and 194 m |
| Marvel Stadium | Southern Cross station, 178 m; stop D3, 47 m |

Flinders Street reaches the MCG at 1,180 m. Central is beyond the SCG's reach, at about 2 km, though crowds do walk from
it.

**Top-level `venues`.** Each entry has these fields:

- `id`;
- `name`;
- `wikidataName`, where it differs;
- `kind`: stadium, racecourse, exhibition centre or ground;
- `lat` and `lon`;
- `capacity`;
- `capacitySrc`, which indexes `sources` to the Wikidata source, or is null;
- `osm`, the outline's OpenStreetMap id;
- `src`, which indexes OpenStreetMap's source, or Wikidata's where the place is Wikidata's point.

A crowd built from these capacities is a simulation from capacity, and must say so.

## The feed sentence the data supports

- **Sydney, station:** "About 210 people usually leave each train at Town Hall in the 8 am hour of a weekday, estimated
  from the year's gate counts spread by Transport for NSW's assignment model." A train that comes to rest there
  releases that many. Nothing in the table says whether this train is fuller than usual.
- **Sydney, bus, Metro, L2 to L4:** "This 333 is standing room only, more than its 46 or so seats. At this hour on a
  weekday, about one in eight of its buses is." The category is observed and the usual is the provider's model. The two
  can be set side by side, so a sentence like "fuller than usual" is supported.
- **Melbourne, station:** "About 130 people usually leave each train at Flinders Street at 8 am on a weekday, from the
  Department of Transport and Planning's model of 2024-25." The data supports no sentence about fullness.
- **Melbourne, tram or bus stop:** no sentence about the stop itself. The number is the network's riders shared out by
  the timetable, and saying "about 2 people leave each tram here" would state the method as if it were a finding.
