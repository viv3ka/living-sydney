# Hand-over: homes, jobs and places (workstream G)

Branch `claude/active-travel-g-ends-51d897`, cut from `claude/non-car-movement-modelling-dad473` at `94b3b05`.
Written 7 December 2026, and extended the same day for Viveka's decisions 4 (children at the bell), 5 (scooters) and 9
(TableBuilder). Nothing was pushed, merged or deployed, no `.env*` file was read or touched, no account or key
was made, and every request went out without a key and without contact details.

## What was built

`tools/movement/ends.py` builds every trip end for one city from open downloads:

```
CITY=sydney    .geo/venv/bin/python tools/movement/ends.py
CITY=melbourne .geo/venv/bin/python tools/movement/ends.py [--parameters]
```

The first run downloads about 1.0 GB into `.geo/dl/ends/` and reads each city's OpenStreetMap extract from the bake's
cache. Later runs take about 90 seconds a city, half of it laying the journeys to work over the cells. `--parameters` (Melbourne only) writes the two decays into
`shared/movement/parameters.json`. The code is in `tools/movement/endslib/`:

- `grid.py`: the 100 m grid and the bake's frame.
- `census.py`: mesh blocks, jobs, and the journey to work.
- `gravity.py`: the origin and destination model.
- `journeys.py`: the journeys to work by pair of zones, from the gravity model or from TableBuilder's table, and their
  spread over the cells.
- `schools.py`: schools and school days.
- `places.py`: shops, food, parks, tracks and visits.
- `osm.py`: one pass over the extract.
- `riderlog.py`
- `survey.py`: HTS and VISTA.
- `sources.py`: every download with its URL, registry record and licence.
- `xlsx.py`: a reader for spreadsheets that needs only the standard library.

**Committed:**

- `shared/movement/<id>/ends.manifest.json`: every array with its unit, standing, sources, year, licence, total and
  check, and every source with its URL, file, registry record and licence.
- `shared/movement/<id>/totals.json`: the surveys' totals.
- `shared/movement/<id>/school-days.json`
- `shared/movement/parameters.json`: two values, `reach.walkDecay.school` and `.visitors`.

**Not committed:** the arrays themselves, in `.geo/<id>/movement/` (89 MB for Sydney, 64 MB for Melbourne).

The registry now marks as `baked` the records that `ends.py` reads, each with what was read and what came out: 15 in
Sydney (three of them new) and 13 in Melbourne. Where the record's earlier plan for the model is not done, it stays after "Still to come (the model)".
Sydney gains three records:

- `nsw-school-calendars`
- a Sydney copy of `vic-school-locations-enrolments`, because Sydney's non-government schools are sized and split
  from it;
- a Sydney copy of `vista-travel-survey`, for the bell times Sydney borrows.

`abs-census-tablebuilder-od` stays `restricted` in both cities. Its `adapterWork` now says that the reader is built,
which table to export and where to save it.

`registry/sydney/DATA_SOURCES.md` was not regenerated. It dates from 3 December and lists 198 of the 273 records, and
regenerating it needs a city's server running (port 8787 is another app's).

**Tests.**

- `tools/movement/tests/test_ends.py` (22 tests, standard library and numpy) covers:
  - the grid against `tools/bake/geo.py`;
  - spreading and balancing;
  - the journeys: units, the spread giving back the gravity model's flows, a table unlike the model kept pair by pair,
    and TableBuilder's CSV read from a synthetic export;
  - the split of a school between primary and secondary;
  - the Wilson interval;
  - RiderLog's reader on a synthetic file with personal columns;
  - suppression;
  - both calendars;
  - the decay fit;
  - the xlsx reader.
- `tests/movement-ends.test.ts` (24 tests) runs those tests and checks both cities' committed files, whichever city the
  suite runs as.
- `tests/movement.test.ts` is workstream A's file. Two expectations there assumed the decays were still pending, so I
  changed them: they now expect computed values, and the check of the pending rule uses a value made pending inside
  the test.

`npm run typecheck`, `npm test` (259 passed) and `CITY=melbourne npm test` (270 passed) all pass. The tests' Python
has numpy but not scipy, so `gravity.pairs` finds pairs by brute force there for small inputs; the build uses the
bake's Python and its KD-tree. The validator accepts
`parameters.json`. Two Melbourne rebuilds in a row give byte-identical `totals.json`.

## For Viveka: the TableBuilder table

The Census's own table of journeys to work, by home and workplace, takes the gravity model's place once it is saved.
Nothing else needs to change. Make one table a city, in one sitting:

1. **Dataset.** Choose the 2016 Census dataset that counts employed people by place of work. I could not see
   TableBuilder's list without an account, so I cannot give its exact name. It should begin "2016 Census" and mention
   place of work. Use 2016, not 2021: the 2021 Census day fell in lockdown, when walkers to work in NSW fell by a third
   and riders by more than half. The build also matches the 2016 SA2s.
2. **Rows, outer: home.** Take the Statistical Area Level 2 (SA2) of place of usual residence, 2016 boundaries, from
   the Main Statistical Area Structure.
   - Sydney: Greater Sydney's 312 SA2s (GCCSA `1GSYD`), plus Helensburgh, which reaches into the box from the south.
   - Melbourne: Greater Melbourne's 309 SA2s (`2GMEL`), plus Portarlington and Clifton Springs, which reach into the
     box across the bay.
3. **Rows, inner: workplace.** Take the SA2 of place of work, 2016, nested under home, with the same SA2s as the
   rows.
4. **Columns: Method of Travel to Work (MTWP).** Take two categories:
   - `232` Walked only;
   - `010` Bicycle, which means one method, the bicycle the whole way.
   These are the categories the build's counts by home (G59) and by workplace (W22D) use. If TableBuilder adds a
   total column or total rows, leave them in: the reader skips them.
5. **Count.** Use the default summation, persons.
6. **Export** as CSV (comma-separated values), not Excel or SDMX. If the table comes as a zip, unpack it.
7. **Save** it as `.geo/dl/ends/tablebuilder/sydney.csv` or `.geo/dl/ends/tablebuilder/melbourne.csv` in the checkout
   that runs the build. If you split it by method, save several files, such as `sydney-walk.csv` and
   `sydney-bicycle.csv`. The reader takes the method from a column heading, else from a row label, else from the
   file's name. It takes SA2s by name, by nine-digit code, or both.
8. **Rebuild** with `CITY=sydney .geo/venv/bin/python tools/movement/ends.py`, and the same for Melbourne.

**Size.** Each city's table has about 97,000 pairs of home and workplace, with three cells each. The ABS asks users
not to cross every SA2 in Australia with every other, and one city's SA2s on both sides keep the table well inside
that.

**What changes when it is saved.**

- `journeys_walk_sa2` and `journeys_ride_sa2` become observed, as the ABS perturbs them.
- `od_walk_500m` and `od_ride_1000m` become estimated: the Census's pairs, spread over the cells.
- The manifest names the file under the source `tablebuilder_<city>`, with the registry record
  `abs-census-tablebuilder-od`.
- Under `tablebuilder`, the manifest reports:
  - the rows read;
  - the people whose home or workplace named no SA2 in the State, such as "POW not stated" or "No usual address";
  - the twenty largest such labels. If a name failed to match, it shows up there.
- Each pair is scaled by two shares: the share of its home SA2's walkers (or riders) who live in the box, and the
  share of its work SA2's who work there.

**Perturbation.** TableBuilder adjusts every cell a little so that no one can be singled out. A pair of one or two
people may come out as 0 or 3, and the cells do not add up exactly to the totals. The reader sums the cells and
ignores the totals.

## What the model (M) must know to read the arrays

**The grid.**

- Every `.npy` is float32 with shape `(h, w)`: Sydney 560 × 1050, Melbourne 650 × 710. RiderLog's are the exception
  (below).
- Cells are 100 m. Cell `(r, c)` covers `x0 + 100c` to `x0 + 100(c + 1)` east and `n0 + 100r` to `n0 + 100(r + 1)`
  north, in the bake's frame of metres from the city centre (`tools/bake/geo.py`).
- Row 0 is the southernmost row.
- `x0` and `n0` sit on the 1 km tile corners: Sydney (-87000, -26000), Melbourne (-32000, -39000). A tile `(tx, ty)`
  is therefore the 10 × 10 block at rows `10(ty - TY0)` and columns `10(tx - TX0)`.
- Cells outside the box hold 0.
- NaN appears only in the RiderLog arrays, where it means "suppressed", not "none".
- `grid.json` beside the arrays repeats all this.

**Standings.** Each array is observed (counted or mapped), estimated (a count spread or inferred) or simulated (a
model's). The manifest says which. Nothing estimated or simulated may be shown as counted.

**Homes and jobs.**

- `residents`: people on Census night, 10 August 2021.
- `workers_home_2021`: employed people by where they live.
- `jobs`: employed people by usual place of work, 2021, estimated below SA2.

**The journey to work.**

- `walk_home`, `walk_work`, `ride_home` and `ride_work` are people who walked the whole way, or rode the whole way, to
  work on one winter Tuesday in 2016. Each is spread from SA2s, so each is estimated.
- A count by workplace includes people who live outside the box. Scale it to the count by home before pairing the
  two, as the gravity model does.

**The journeys to work, from home zone to work zone.**

- `journeys_walk_sa2.csv` and `journeys_ride_sa2.csv` give people a day by pair of 2016 SA2s (`home_sa2_2016`,
  `work_sa2_2016`, `people`), the box's part of them. Every journey array after them is made from this one table
  (`journeys.zone_table`).
- Until a TableBuilder table is saved, the pairs are the gravity model's flows summed by pair of zones: `source`
  `gravity`, simulated. Once it is saved, they are the Census's: `source` `tablebuilder`, observed.
- `od_walk_500m.npz` and `od_ride_1000m.npz` hold `o`, `d` and `flow`. They lay the zone table over units: each unit
  is a 500 m (riding: 1 km) cell cut by SA2. The flows are in proportion to walkers by home, walkers by workplace and
  exp(-βd), balanced three ways: by unit sent, by unit received and by pair of zones (`spread` in the manifest). With
  the gravity model's table they give back the model's own flows, within 0.08% (walking) and 0.003% (riding) in
  Sydney and within 0.05% and 0.002% in Melbourne (`spread.differsFromModel`). They are simulated with the model's
  table and estimated with TableBuilder's.
- `o` and `d` are flat indices `row * W + column` on a 500 m or 1 km grid with the same origin. W is 210 (500 m) and
  105 (1 km) for Sydney, 142 and 71 for Melbourne.
- `flow` is people a day each making one journey to work. The journey home is not in it, so count it separately.
- Both sides are met. The model's report is in the manifest under `model`, and the spread's under `spread`.
- Distance is the straight line between cell centres, never the network. The model drops pairs further apart than
  5 km (walking) or 30 km (riding). A TableBuilder table may pair two zones that far apart; the spread then keeps every
  pair of their units (`spread.zonePairsBeyondReach`).
- While it is the model's, it stands in for the Census's table of origin and destination by mode. That table needs a
  TableBuilder account, which Viveka will open (above).

**Schools.**

- `school_enrolment` includes the estimated non-government schools in Sydney.
- `school_enrolment_published` holds only the government schools.
- `school_primary` and `school_secondary` hold the students in primary and in secondary years, summed by cell.
  Together they make `school_enrolment`.
  - Victoria publishes both figures for each school.
  - In NSW, a primary or a secondary school counts wholly to its level. A school that teaches both levels is split by
    the share of secondary students at Victoria's schools of the same kind and sector. Such schools are the
    government central and community schools, the schools for specific purposes, and OpenStreetMap's combined and
    special non-government schools. The shares are:

    | Sector | Combined | Special |
    |---|---|---|
    | Government | 55.6% (81 schools) | 45.1% (87) |
    | Non-government | 59.6% (170) | 94.3% (32) |

    The splits are estimated. They hold 112,505 primary and 164,133 secondary students in Sydney (`splitEstimated`),
    and each school's `split` in `schools.json` says how it was split.
- `school-days.json` gives the bell times under `bells`:
  - `published` is what the State says. Victoria publishes one general school day, 8:30 am to 3:30 pm, and each
    school sets its own times. NSW publishes none, so Sydney's is null, with `why`.
  - `survey` comes from VISTA: weekday trips by students at primary and at secondary school. Arrivals are trips to
    school between 06:00 and 11:00; departures are trips from school between 13:00 and 18:00. All four waves are
    pooled and weighted. Each entry gives the median, the busiest quarter hour, shares by quarter hour, and `n`.

    | | Arrive: median | Arrive: busiest | Leave: median | Leave: busiest |
    |---|---|---|---|---|
    | Primary | 08:40 (4,511 trips) | 08:45–09:00 | 15:30 (4,453) | 15:30–15:45 |
    | Secondary | 08:30 (3,189) | 08:30–08:45 | 15:20 (3,142) | 15:15–15:30 |

  - Melbourne's survey times are estimated. Sydney's are the same figures, borrowed as a guess and labelled
    representative.
- `schools.json` gives each school as a point (`x`, `n`) with `standing` published or estimated, and `how` for an
  estimate.
- `shared/movement/<id>/school-days.json` gives each term's first and last student day, its days, and `closed`: the
  weekdays between those two days that are not student days.
- Victoria's file lists public holidays only up to 2028, so terms after that have none taken out.
- Non-government schools keep their own terms, which are not known.

**Places.** Each weight is a plain measure with its unit, never a score.

- `shops` and `food`: Overture places with confidence 0.7 or more. `shops_osm` and `food_osm` are OpenStreetMap's
  counts beside them.
- `parks_m2`, `beaches_m2`, `shore_m` and `tracks_m` come from OpenStreetMap.
- `tracks_npws_class1_m` to `class6_m` and `tracks_npws_other_m` (Sydney): the class says who a track suits.
- `visits` (Sydney): visits a year at four institutions.
- `food_seats` and `bar_patrons` (Melbourne) cover the City of Melbourne alone, so they must not be compared with
  `food` outside it.
- `visitor_places` and `visitor_places_notable` are counts of such places: a rank, not a number of people.

**RiderLog.**

- `riderlog_total`, `riderlog_purpose_transport` and `riderlog_purpose_recreation`, and `riderlog_hours_night`,
  `_morning` (6–10), `_middle` (10–15), `_afternoon` (15–19) and `_evening` (19–24).
- They sit on a 500 m grid with the same origin: 112 × 210 in Sydney, 130 × 142 in Melbourne. Row `r`, column `c`
  covers the 100 m rows `5r` to `5r + 4` and columns `5c` to `5c + 4`.
- Each cell holds the distinct rides with a point in it, so a ride is counted once in each cell it touches.
- Empty where fewer than five rides, and a part is also empty where it alone would give away a small one by
  subtraction.
- It is a prior for which streets riders choose, from volunteers in 2010 to 2013, not a count of riders.

**Licences.** Every array lists its licences in the manifest.

- What derives from OpenStreetMap is a derived database under ODbL 1.0 (share-alike, with attribution):
  - `jobs`, through the bake's Overture buildings;
  - the `_osm` counts;
  - parks, beaches, shore, tracks and visitor places;
  - Sydney's non-government schools.
- Overture's Foursquare rows are Apache-2.0, and their notice must be kept.
- Everything else is CC BY 4.0 or CC BY. Nothing is NC, ND or unlicensed.

## Each array's total beside the published one

Totals are for each city's box. Where a published total exists only for the whole State, the share in the box is
given instead of a difference.

| Array | Sydney | Published (Sydney) | Melbourne | Published (Melbourne) | Against |
|---|---|---|---|---|---|
| `residents` | 4,785,147 | 4,785,147 | 4,308,731 | 4,308,746 | mesh block counts for the box, edge blocks by area (0.00%) |
| (same) | | 8,069,912 / 8,072,460 | | 6,502,955 / 6,503,324 | the State's blocks / G01 for the State |
| `workers_home_2021` | 2,232,271 | 3,684,205 (State) | 2,159,036 | 3,162,789 (State) | G62; 60.6% and 68.3% in the box |
| `jobs` | 2,231,068 | 2,231,068 | 2,213,740 | 2,213,740 | WPP 2021 W22E for the box's SA2s, edge SA2s by share (0.00%) |
| (council survey) | 519,796 | 522,714 | 520,544 | 464,053 | FES 2022 / CLUE 2024 against WPP 2021 for the same 14 SA2s |
| `walk_home` | 88,510 | 88,510 | 59,313 | 59,313 | G59 2016 for the box's 2016 SA2s (0.00%) |
| `walk_work` | 87,650 | 87,650 | 58,147 | 58,147 | W22D 2016 (0.00%) |
| `ride_home` | 15,991 | 15,991 | 29,215 | 29,215 | G59 2016 (0.00%) |
| `ride_work` | 15,815 | 15,815 | 28,815 | 28,815 | W22D 2016 (0.00%) |
| `od_walk_500m` | 88,509 a day | `walk_home` | 59,313 a day | `walk_home` | rows meet the homes; 0.75% and 0.49% of homes had no workplace within 5 km and were dropped |
| `od_ride_1000m` | 15,991 a day | `ride_home` | 29,215 a day | `ride_home` | both sides met |
| `school_enrolment_published` | 453,426 | 772,482 (State) | | | NSW master dataset, FTE: 58.7% in the box |
| `school_enrolment` | 786,295 | (332,869 estimated) | 702,828 | 1,070,240 (State) | Victoria's enrolment census, Feb 2026: 65.7% in the box |
| `shops` / `shops_osm` | 30,939 / 12,402 | none | 31,519 / 17,465 | none | |
| `food` / `food_osm` | 22,567 / 10,160 | none | 21,939 / 11,235 | none | |
| `food_seats` | | | 181,372 | 181,372 | every seat in CLUE 2024 |
| `bar_patrons` | | | 88,766 | 88,766 | all patron capacity in CLUE 2024 |
| `visits` | 6,515,709 | 7,604,490 | | | the table's six institutions, 2024-25: 85.7% placed |
| `riderlog_total` (rides) | 13,585 | 14,313 | 77,013 | 77,921 | distinct rides in the files; those that touch the box |

The RiderLog arrays' own sums (292,061 and 1,923,289) count each ride once in every 500 m cell it touches, so they
are not numbers of rides. Parks (169 and 283 km²), beaches, shore and tracks have no published total to set
against them. Sydney's NPWS tracks run 7,144 m in Class 1, 35,958 in Class 2, 206,597 in Class 3, 125,659 in Class 4,
38,163 in Class 5, 17,458 in Class 6 and 31,275 with no class.

## How 2016 and 2021 were joined

The 2021 Census was taken in lockdown (10 August 2021):

| | Walked only | Cycled |
|---|---|---|
| New South Wales, 2016 | 131,034 | 23,324 |
| New South Wales, 2021 | 88,968 | 10,438 |
| Victoria, 2016 | 87,819 | 33,884 |
| Victoria, 2021 | 69,432 | 18,830 |

So the numbers of walkers and riders come from 2016, and their places within an area from 2021.

1. **Levels.** These are 2016 counts of people who used one method only:
   - G59 by usual residence and W22D by place of work, for each 2016 SA2;
   - an SA2 on the box's edge keeps the share of its weight inside.
2. **Places.** Each 2016 SA2 is laid on the same 20 m grid from its own 2016 shape (ASGS 2016). Its count is spread
   over the 2021 weights that fall inside that shape:
   - for counts by home: employed residents (G62 by SA1, shared among the SA1's mesh blocks by their residents);
   - for counts by workplace: the 2021 jobs below.
   Where a shape holds no weight, the count is spread evenly. So the 2016 boundaries hold the 2016 counts, and no
   count crosses from one 2016 area to another.
3. **Jobs** come from 2021, not 2016. The 2021 Census counted people who worked at home on the day at their usual
   workplace:
   - in Sydney (North) - Millers Point, 221,209 of 290,697 worked at home that day;
   - in New South Wales, 1,147,878 worked at home in 2021 against 163,422 in 2016;
   - the State's jobs are 3,672,203 against 3,358,122.
   So W22E 2021 is a fair count of jobs, and later than 2016. Within an SA2, jobs are spread over:
   - building floor area (Overture footprints by storeys, 3.5 m a storey where only height is given) in
     non-residential mesh blocks, or over all its floor where it has none;
   - in the 14 SA2s where the council's survey holds at least 80% of the floor, the survey's jobs by block (FES 2022
     in Sydney, CLUE 2024 in Melbourne).
4. **The gravity model** pairs homes and workplaces. Before balancing, the workplace total is scaled to the home
   total, which is a little higher:
   - Sydney, walking 1.0098 and riding 1.0112;
   - Melbourne, walking 1.0200 and riding 1.0139.
   This is because the box's workplaces draw some people from outside it, and some homes send people outside.

## The shape of `totals.json`

Each file says its own shape under `shape`, one area to a line.

**Sydney (Household Travel Survey, published tables).**

- `areas[]` holds 103 areas: Greater Sydney (`gccsa`, code `1GSYD`), 45 council areas (`lga`, ABS 2021 codes) and 57
  SA3s (`sa3`).
- Each area has:
  - `name`;
  - `residents2021`;
  - `inBox`: the share of its residents living in the box;
  - `years`, keyed by financial year (2021/22 to 2024/25; SA3s from 2022/23).
- Each year has:
  - `day`: always `weekday`;
  - `trips` by mode: `walk`, `walkLeg`, `pt`, `carDriver`, `carPassenger` and `other`, with bicycles inside `other`;
  - `journeys` by purpose: `commute`, `workBusiness`, `education`, `shopping`, `personalBusiness`,
    `socialRecreation`, `servePassenger` and `other`;
  - `caution: true` where the survey marks the area.
- Each entry has `perDay`, `perPerson`, `km`, `min`, and `stars` (`*` or `**`) where the survey gives them.
- `perPerson` is the survey's trips over the 2021 Census residents, because the survey no longer reports population.
- The published tables give no hours, no weekend and no destinations.

**Melbourne (VISTA, unit records, weighted).**

- `areas[]` holds 48 council areas. Each has `code`, `name`, `vistaName`, `residents2021`, `inBox`, `waves`, and
  `weekday` and `weekend`. Each of those two has `persons` (the sample) and `trips` by mode (`walk`, `run`, `bicycle`,
  `scooter`, `pt`, `schoolBus`, `carDriver`, `carPassenger`, `other`) with `perPerson` and `n`.
- `all`: the same for everyone the survey covers.
- `rhythms[walk|bicycle|all]["weekday.purpose"]`: 24 hourly shares with `n`.
- `tripLengths[mode].byPurpose[purpose]`: `n`, `meanKm`, `p25`, `median`, `p75` and `p90` of the distance along the
  trip.
- `walkLegs[weekday|weekend]`: walking as a leg of trips by another mode.
- `scooters`: the share of riding made on e-scooters. Riding here means trips whose main mode is a bicycle or an
  e-scooter. The share comes from the three waves that ask about e-scooters (2022-23 to 2024-25), weighted.
  - It is given as `all`, and by `byDay`, `byPurpose`, `byHours` (RiderLog's five bands) and `byCouncil` (the
    council the trip starts in, with `code` and `name`).
  - Each figure has `share`, `ci95`, `ridingTrips`, `scooterTrips` and `effectiveTrips`. The interval is the Wilson
    interval of the weighted share over Kish's effective number of trips.
  - `share` is null, with `why`, below 30 riding trips. `thin` marks a share with fewer than ten scooter trips behind
    it.
  - Sydney's `scooters.share` is null, with `why`: the Household Travel Survey's tables keep bicycles and scooters
    inside "other", and the survey's unit records are not open.
- `decays`: the fits behind `parameters.json`, with the same method on walks to work and to shops set beside
  Iacono's values.
- No figure rests on fewer than 30 trips: below that, `perPerson` is null with `why`.
- Waves are pooled with each wave's weights scaled to average one:
  - rates come from the three latest waves (2022-23 to 2024-25);
  - the bicycle's rhythms and lengths come from every wave since 2012.

## What was verified, and how

- **Residents.** The grid's total equals the mesh block count for the box, which is the summed area share of every
  block (0.00% in both cities). Counting the blocks whose representative point lies in the box gives 4,785,235 and
  4,310,009. Each State's blocks come within 0.03% and 0.01% of G01, which the ABS perturbs. The brief's 1% is met
  with room.
- **Jobs and commuters.** Each array's total equals the published total for its SA2s, edge SA2s by share. The council
  surveys place their own totals exactly. FES 2022 is 0.6% below WPP 2021 for the same SA2s. CLUE 2024 is 12% above
  it; CLUE counts three years later, and the difference was not analysed.
- **The gravity model** meets both margins: the share of homes left unmatched is under 1%, and every workplace is
  matched.
  - Riding: the mean straight-line ride to work is 6.74 km in Sydney and 6.73 in Melbourne, against VISTA's 6.70 km
    for rides to work along the route. The two agree.
  - Walking: the mean straight-line walk to work is 1.47 km in Sydney and 1.53 in Melbourne, against VISTA's 1.02 km
    along the route (median 0.55). The walking model sends people too far. Why was not measured: balancing toward the
    workplaces in the centre may lengthen the walks, and Iacono's 1.68 per km, fitted to trips in Minnesota, may not
    suit these cities. M should test a steeper decay against VISTA's lengths before using these flows.
- **The spread of the journeys** gives back the gravity model's flows when it is given the model's table (figures
  above).
  - Riding balances in four rounds.
  - Walking stops at its limit of 500 rounds. By then 0.16% of Sydney's walkers by home and 0.02% of Melbourne's are
    still not met.
- **TableBuilder's reader** was tested on a synthetic export built to the shape of the ABS's CSV:
  - title lines;
  - method headings one column off;
  - blank cells for repeated labels;
  - a total row and a total column;
  - a workplace not stated;
  - codes in place of names.
  The whole build was then run with a synthetic export. It held the model's own Sydney pairs, written by SA2 name in
  TableBuilder's layout, with a "POW not stated" row and a total row. All 5,384 rows matched an SA2, the total row
  was skipped, and the 45 people with no workplace were counted as unplaced. The journeys came out observed and the
  cells estimated, under the source `tablebuilder_sydney`. The file was then deleted and both cities rebuilt without
  it. No real export has been seen.
- **Scooters.** The sample is thin:
  - 28 e-scooter trips among 1,050 riding trips: 2.5% weighted (1.6% to 3.9%);
  - weekdays: 3.3% (28 of 804);
  - weekends: none in 246.
  Only four figures rest on ten or more scooter trips: all trips, weekdays, journeys to work (7.0%, 3.8% to 12.5%,
  12 of 209) and the morning band (3.0%, 10 of 342). Most councils have fewer than 30 riding trips, so their share
  is null. The nine with a share are all thin, with four scooter trips at most. M should use the share for all of
  Melbourne, by purpose or by hour at most, and never a council's.
- **Bells.** The survey times are when students' trips end or begin, not when the bell rings. Students who arrive
  early or stay late spread them out. A few trips fall outside the windows: 124 to 191 of them, against 3,142 to
  4,511 inside. The medians fall within Victoria's published day; two of them, 08:30 and 15:30, fall on its edges.
- **The decays** come from VISTA by maximum likelihood, with intervals from resampling people:
  - walks to school: 0.99 per km (0.93 to 1.05, 1,527 trips);
  - walks to the places visitors go: 1.05 (0.89 to 1.25, 120 trips: residents' walks to tourist places, galleries,
    theatres and lookouts, since no survey follows visitors).
  The same method gives 1.19 for walks to work and 1.29 for walks to shops, where Iacono gives 1.68 and 2.11.
  Melbourne's walks run longer than those values, so `parameters.json` keeps VISTA's values for these two.
- **Schools.**
  - In Victoria every school in the enrolment file was placed (1,224 in the box).
  - In NSW, OpenStreetMap's non-government schools were cleared of entries that were:
    - on or beside a government school (931);
    - not day schools for children, by name (21);
    - unnamed (23);
    - repeats within 80 m (18).
    This leaves 528, each sized by the median Victorian Catholic or independent school of its kind:
    - primary 246;
    - secondary 945.5;
    - combined 850;
    - special 56.9.
  - Victoria's medians are the only open enrolments for such schools: ACARA's, which cover NSW, are under terms that
    forbid reuse and were not read.
- **School days.** NSW's 2026 and 2027 terms were checked against the department's calendar pages for the Eastern
  division. 2026 Term 1 runs 2 February to 2 April, 44 days; Good Friday and Easter Monday 2027 fall inside Term 1 and
  are listed as closed. Victoria's come from the State's important dates, Term 1 from the day the entry says students
  start.
- **Surveys.** HTS gives Greater Sydney 3,616,000 walk-only trips a weekday in 2024/25: 0.69 a resident, 0.8 km on
  average, the figure the registry recorded on testing. VISTA gives a weekday's walking at 0.46 trips a person, cycling
  0.042 and running 0.005. Walking legs of trips by other modes are 47% of weekday walking trips and 34% of their
  distance, and a public transport trip has 1.98 walking legs (0.98 km).
- **RiderLog.**
  - Rides counted: 14,313 in Sydney, as the registry and the plan give, and 77,921 in Melbourne.
  - Cells of five or more rides: 3,650 in Sydney and 6,968 in Melbourne.
  - The reader decodes only the bytes of four columns (ride id, purpose, year, start hour). The rider's id, year of
    birth, age and sex are never read into memory, and a test proves it on a file that carries them.

## What could not be verified, or was not done

- **Pairs of home and workplace.** No observed origin and destination by mode can be read until Viveka saves the
  TableBuilder table, so the gravity model's pairs are checked only against both of their sides and against VISTA's
  trip lengths.
- **Primary and secondary in NSW.** Schools that teach both levels are split by Victoria's shares, which may not suit
  NSW. A NSW central school is not the same as a Victorian P–12 school.
- **Sydney's bell times** are Victoria's. No open source gives Sydney's.
- **NSW non-government enrolments** are estimates from Victoria's medians and cannot be checked against the true
  figures, which are not to be read.
- **Jobs inside an SA2** outside the council surveys rest on floor area, unchecked. Floor area counts a warehouse's
  floor like an office's.
- **Overture places** have no size. Duplicates and closed businesses remain. The confidence threshold of 0.7 was not
  checked against the ground.
- **Visits** are known for four institutions only. Museums of History NSW (951,919) and the Powerhouse (136,862) have
  several sites and are left out. The Opera House counts ticketed performances, tours and Badu Gili, not the people on
  its forecourt.
- **RiderLog's 2011 Melbourne file** stops at exactly 1,000,000 points, so it is probably cut short. Its rides are
  kept as read.
- **Sydney's surveys** give no hour of the day and no weekend; only VISTA's rhythms exist.
- **Downloads.** The mesh block shapes (228 MB) were not among the large downloads the brief named; I downloaded them
  because the residents cannot be placed without them.

Only the TableBuilder table waits on an account, and Viveka will open it.

## A sentence for the feed

The school calendars support an observed sentence about today, stated from the department's calendar and marked so:

> Last day of Term 4 for NSW government schools: the walk to school stops until 3 February.

Its inferred companion, which needs M and should say so:

> School holidays: fewer people on foot near schools this morning than on a school day.

The surveys support context, never a count of people now:

> On an average weekday in 2024/25 the Household Travel Survey estimates 3.6 million walking trips by Greater Sydney's
> residents.

That sentence must give the survey and its year.

Nothing in these arrays supports a number of people on a street at this hour.
