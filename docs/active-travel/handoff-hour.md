# L. The present hour: hand-over

Workstream L of `docs/ACTIVE_TRAVEL_PLAN.md`, on branch `claude/active-travel-l-hour-652391` (from `7df8bfb`). Nothing is
pushed, merged or deployed.

| Commit | What |
|---|---|
| 4b77988 | `server/src/movement/`, the three lines in `main.ts`, holidays, the tools, the fixtures and `tests/hour.test.ts` |
| c3f2ce3 | this hand-over |
| 1ff0fca to f1fc65b | the review of 8 December, a finding to a commit (the last section) |
| 9ea414a | every sentence the reading says, on one page for Viveka (`docs/active-travel/sentences.html`) |
| d9dbd2c to be37882 | the review of b459dba, a finding to a commit, and this hand-over brought up to it |
| 8c483b0 to 1a97fea | the recording from 7:45 am on 8 December: two faults it showed, a real fuller example on the sheet (the section of that name) |
| f7981e3, 9f3cccb | the plan branch merged in (C's counts follow-up, Q's third and fourth rounds); the counters' sentence read from C's fields |
| cd64575 to b342cc5, and c581cd6 | round 4: the plan branch at b1467a2 merged in, a finding to a commit, the ground's span, the sheet |
| 9900638 to 1a1d860, and this hand-over | round 5: the plan branch at ba7adfc merged in; the hold, history's gap, the fuller sentence's usual, the ground's end, the sheet (the last section) |

Where the baked city's `meta.json` names its typical week (M's `movement.json`, which neither pinned city names yet), the
server sets the env reading `movement` every 15 s (`PERIOD`); elsewhere the present hour lies dormant. The reading is to the contract (`MovementReading` in
`shared/movement/shapes.ts`, checked by `validateReading` before it is sent; a reading that breaks the contract is not sent and
the log says why). It reads the store and the tables and nothing else. It adds no adapter and no request to any provider, so
`SYDNEY_SOURCES` is unchanged.

## What was built

All of it is in `server/src/movement/`, pure where it can be.

- **`day.ts`: the day.**
  - The kind of day: a public holiday where `shared/movement/<id>/holidays.json` names the date, else weekday, Saturday or
    Sunday. The tables take a holiday as a Sunday, as the page does.
  - School: a weekday within a term of C's `school-days.json`, and not a holiday or a day the term closes.
  - Sunrise and sunset, from `_astro.ts`, to the minute.
  - Whether it is dark now (the sun more than 6° down, civil twilight over), and **how often this clock hour is dark across
    the year** (`darkShares`). The usual of an hour is a mean over dark days and light ones, so darkness is set against that
    share (see "Weather").
- **`holidays.json`, both cities, 2026 and 2027**, made by `tools/movement/holidays_json.py` from the downloads C's
  `holidays.py` reads (cloned into this worktree's `.geo/holidays/`, nothing fetched). NSW's Bank Holiday is left out, as C
  leaves it. Victoria's source has not yet got the Friday before the 2027 Grand Final; the file says so under `missing`.
- **`conditions.ts`: the weather's multipliers**, each row of `parameters.json`'s `weather` whose condition holds, multiplied
  together by row, from the env reading `weather`:
  - walking: rain by band, the hour after rain (dry now, 0.5 mm or more in the last two hours, kept by `RainMemory` in the
    history's kv), heat in dry hours from 10 am to 7 pm, darkness;
  - riding: light and heavy rain (the bands' fallbacks, 0.1 and 2 mm), wind from 40 to 62 km/h (the middle of each range the
    parameters give), darkness, and apparent temperature (`rideTemperature`, recreation at 1.65 times the commuter's k, the
    middle of 1.3 to 2).
  - Each mode's `why` names what applied ("rain at 3.0 mm an hour: 35% fewer for commuting and errands").
- **`arrivals.ts` and `stations.ts`: arrivals.** A vehicle comes to rest at a station, stop or wharf in one of four ways,
  depending on what its feed reports:
  - `status`: STOPPED_AT with the stop's name, matched against S's `feeds[].names` (Sydney Metro, light rail and ferries).
    A name S does not carry is counted, and the server's log lists them once an hour.
    - Sydney's buses report no stop and no status (their props are route, occupancy, vehicle, fleet and colours), so they,
      like the trains, are found by place and speed.
    - A light rail vehicle at a stop whose timetable parent is a railway station reports the station's name ("Town Hall
      Station", "Central Station"), which S holds only under `tfnsw-trains`. A name this feed does not carry but another
      does is matched to this feed's nearest stop on the vehicle's line. It is counted as unmatched only when no such stop is
      near, and then marked "(another feed's name, no stop of this feed near)", so that S's missing names and the feed's
      odd ones are told apart. Once S's light rail stops carry those names, they match directly.
  - `speed`: under 0.5 m/s within reach of a stop (Sydney's buses, Metro, light rail, ferries).
  - `hold`: no speed (Sydney's and Victoria's trains). The place has stood in the feed 45 s from the look that first
    showed it (`SEEN_HOLD`, every train feed of both cities since round 5), the arrival at the report's time.
  - `pass`: Victoria's trams and buses report a place once a minute and trains every 30 s, too seldom to see one stand. The
    stretch between two places passes a stop on the vehicle's line, slowly enough (10 m/s or less) that it could have stopped.
    This one is inferred, and the pulse says so.
  - Lines are matched where the label is the line as S names it: buses, trams, light rail, ferries and Metro Trains
    Melbourne's lines; Sydney's trains and Metro by the feed's line name (`Stations.linesOf`). V/Line's trains are not:
    their label is the run, where S names the corridor.
- **`pulses.ts`: pulses.**
  - `n` is S's `perService` for the station at this hour of this kind of day, times the vehicle's fullness against its usual
    where there is one, times `streetShare` (applied here, not by the page).
  - `t` is in seconds.
  - A pulse is kept four minutes; the reading carries the two newest at each station, **oldest first**, since the page draws
    the last pulse it reads on each stream. At most 400 go out. A ground's crowd is outside both counts.
  - Where the bake has written `city/stations.json`, only stations with nodes are sent; until then, all of them.
  - The `why` is what the link's panel quotes after "A crowd here now:", above a foot that says "Simulated". Under
    Viveka's rules for the site's words (8 December 2026) it says what the crowd is, once, in few words, and states no
    number of people:
    - "off the 8:59 am M1 Metro at Sydenham Station", "off the 7:45 am route 392X bus at Chifley Tower, Bent St, which
      reported standing room only",
      "off the 8:59 am route 333 bus at Bondi Beach", "off the 8:59 am F4 ferry at Milsons Point Wharf";
    - "off the route 96 tram at South Melbourne Station/Light Rail (stop 127), about 5:59 pm": "about" before the time
      marks an arrival inferred from places a minute apart (`pass`), the one word that carries it;
    - "which reported …" where the vehicle reported its fullness, in a visitor's words (`REPORTED`: "many seats free",
      "standing room only"), set against nothing; `full` carries the ratio to the line's usual, and `n` with it.
    - Sydney's intercity codes are named (BMT is "Blue Mountains train"); buses and trams numbered are "route 333 bus",
      "route 86 tram".
    - Where the size comes from (S's `perService`, the provider, `streetShare`) is no longer in the `why`; the first
      version said it at length ("about 46 people usually leave each one here at this hour on a weekday, from Transport
      for NSW's figures"), which her rules rule out. Melbourne's tram and bus stops, whose figures are the network's riders
      shared by the timetable, now state no figure at all, which keeps S's warning.
- **Grounds.**
  - A fixture of kind sports, concert, festival or theatre, among the store's events, at one of S's grounds with a capacity
    (by place within 400 m, or by name).
  - Starting within 45 minutes, it releases the capacity, shared among the stations that serve the ground: a pulse timed
    45 minutes before the start with a `span` of 35 minutes, the time its people take to leave the station, sent until its
    span ends and five minutes more.
  - Its `why` names the fixture and what the crowd is simulated from: "going to Collingwood v Carlton at the MCG, 7:30 pm,
    from the ground's capacity" (the panel's foot says "Simulated"; 976e176). A ground with no capacity releases nothing.
    `groundPulses` returns each pulse with its fixture, which the feed's sentence groups by.
- **`fullness.ts`: a line's usual fullness.**
  - It is a running mean of the categories, by line, kind of day and hour, as the rules keep their baselines: a step of
    1/(n+1), never under 2%. It is kept in the history's kv every five minutes.
  - It is seeded from S's `fullness.lines`. A seed weighs the arrivals behind its cell (`arrivals`, merged here on
    8 December 2026; see the section of that date below), else nothing.
  - No vehicle is called fuller or emptier than usual where fewer than 40 arrivals lie behind the cell.
  - A line with no seed has no usual until its first report is four weeks old.
  - A category becomes people only where the provider defines it (Sydney's buses, M1, L2 to L4): the middle of its range,
    or its least where it has no top (standing room: 47 or more on a bus).
  - Trains, ferries and L1 get no fullness, and Melbourne's feeds report none.
- **`field.ts`: the field.**
  - Each source is a point with a ratio, a trust and a reach, laid on 250 m cells. A cell's trust is 1 − Π(1 − wᵢ), with
    wᵢ = trustᵢ · exp(−(d/reach)²) cut at twice the reach. Its ratio is the trust-weighted mean in logs.
  - Counters win a cell where their trust there is at least the vehicles'.
  - Counters:
    - Only counted counters with a count and a usual count, through Q's `forField`.
    - The ratio is (count + 10) / (usual + 10), so a quiet counter's few cannot bend the field.
    - The reach is 300 m walking and 700 m riding.
    - A counter keeps full trust for two hours from the start of its hour, and loses half each hour after.
  - Vehicles:
    - The fullness ratio is laid on the stop each vehicle came to rest at, walking only. Each arrival gives a trust of 0.2,
      a vehicle cell at most 0.4, reach 300 m, kept 45 minutes.
  - The grid covers the evidence within 10 km of its densest place. How many counters it leaves out is said in `why`.
- **`hour.ts`: `PresentHour`**, which ties these together, sets the env reading, and puts the sentences (below) in the store
  as observations. `loadTables()` reads the tables; a city without `stations.json` gets no reading.
- **`main.ts`, three lines of mine**: line 20 `import { PERIOD, presentHour } from './movement/hour.ts';`, line 43
  `const present = presentHour(store, db);` and line 53, the timer every `PERIOD` (15 s), set only where there is a present
  hour. In `server/src/core/`, `db.ts` gained `historyOf` (ebb94e3, the history section below); nothing else there changed.
- **Tools** (`tools/movement/`), none of which asks a provider:
  - `_recorded.ts`: reads either kind of recording: history (`[{t, rows}]`, no props) or snapshots (`{"t", "up"}` a line,
    the vehicles whole with their props).
  - `hour_replay.ts`: arrivals found against the timetable over a recording. The usual weighs each hour the frames fall in
    by the local clock, unless `--hour` names one.
  - `reading_replay.ts`: the whole reading over a recording: arrivals by kind and by how they were seen, pulses and how many
    carry a fullness, the field, the sentences, the stop names no station carries, and the reading's size.
  - Both take `--stations <file>` to read another stations.json in place of this branch's
    (`git show <branch>:shared/movement/sydney/stations.json > <file>`).
  - `field_day.ts`: the counters' field on a recorded day of the City of Melbourne's counts.
  - `hour_cost.ts`: the reading's cost under production's limits (see "8 December 2026: under production's limits").
  - `hour_fixtures.ts`: cuts the fixtures.
  - `holidays_json.py`: the holidays files.
  - `weather_normal.ts`: the weather's yearly divisors from a download (see "Still owed").

## How it was verified

**On real recordings: arrivals.** I ran `hour_replay.ts` on the four recorded hours (8 am and 5 pm, Monday 7 December
2026), with `--hour` naming the hour. Without it, the usual weighs the hour each frame falls in, and Melbourne's buses at
8 am come out at 0.88. For each kind of station it sets arrivals found against S's usual services (alightings over `perService`):

| Stations served by | Sydney 8 am | Sydney 5 pm | | Stations served by | Melbourne 8 am | Melbourne 5 pm |
|---|---|---|---|---|---|---|
| suburban trains | 0.96 | 0.93 | | suburban trains | 0.96 | 0.93 |
| suburban and intercity | 0.91 | 0.92 | | suburban and V/Line | 0.74 | 0.78 |
| Metro | 0.96 | 1.03 | | V/Line only | 0.62 | 0.64 |
| buses | 0.76 | 0.82 | | buses | 0.90 | 0.93 |
| light rail | 0.71 | 0.72 | | trams | 0.56 | 0.51 |
| ferries | 0.73 | 0.68 | | | | |

- Sydney's suburban stations: median 1.00, with the middle half from 0.88 to 1.07.
- Melbourne's trams are found at about the share of the fleet the feed carries. At 8 am it showed about 218 trams at a time,
  where the timetable's calls imply about 400 in service.
- Sydney's light rail and ferries are under, probably because a recording keeps no stop status and they are found by
  speed alone. Live, STOPPED_AT should add to them.
- Buses pass stops where no one waits, so fewer arrivals than timetabled calls are expected.
- Two numbers were tuned, each on these recordings:
  - A hold of 30 s found too many trains and 60 s too few, each timed from the report; since round 5 it is 45 s from the
    look that first showed the place (the last section).
  - Without the 10 m/s limit, Melbourne's express trains were counted at every station they ran through (suburban 1.27).

**On real recordings: the whole reading.** `reading_replay.ts` ran every frame of all four hours through `PresentHour`:

- Every reading kept the contract.
- 7,300 to 15,500 pulses were made in an hour.
- The reading was 72 to 99 KB with the first, long `why`s. With the words of 8 December it is 25 to 26 KB on average in
  Sydney (31 to 32 KB at most) and 47 to 48 KB in Melbourne (49 KB at most, where the 400-pulse cap holds).
- There was no field, since a recording keeps no fullness.

**On real recordings: the fixtures.** `tests/hour.test.ts` checks, against the timetable, the arrivals in two 15-minute cuts
(`tests/fixtures/hour/README.md`):

- Sydney, held trains: Town Hall 21 against 24.7, Central 43 against 44.6. Metro by speed at Barangaroo.
- Melbourne: trams passing the Collins Street stops at 0.9 to 1.0 of the timetable, and Flinders Street by held and passed
  trains.

**On a real recorded day: the counters' field.** `field_day.ts` made the City of Melbourne's counts for a day into the
entities the live adapter makes and ran each hour through `PresentHour`:

- **25 September 2026**, the Friday before the Grand Final, a holiday, against Sunday's usual. The 98 counters ran ×1.61 at
  9 am, the parade, and ×1.4 to ×1.9 in the evening. (The review of 8 December found the usual was in truth a working
  day's, while the page multiplied Sunday's: since then the counters stay out of the field on a public holiday. See the
  last section.)
- **3 November**, Melbourne Cup. ×0.71 to ×0.82 through the day; the crowd was at Flemington, not in the city.
- **10 November**, an ordinary Tuesday. ×0.88 to ×1.26.
- At each counter the field lay on the same side of one as the counter in 81 to 98% of hours. Its median distance from the
  counter's own ratio was ×1.06 to ×1.16.
- The grid was 22 by 19 cells; the reading without pulses was 2 KB.
- The 25 September cut is a fixture, and the test checks that the field is from counters alone and over one at Bourke
  Street Mall.

**Made-up entities**, in the adapters' shapes, because no recording keeps props and no event source runs in either city:

- STOPPED_AT with a known and an unknown stop name.
- A stopping, an express and a passing train.
- Standing-room buses at Bondi Beach on route 333. Their pulse is about ×1.9 its usual, the field is from vehicles alone
  with trust at most 0.4, and the "fuller than usual" sentence appears. The usual is S's table as merged, `arrivals` and all.
- A stepped-down feed.
- A fixture at a ground with a capacity, and one at a ground without.
- A made-up year of weather for the yearly divisors.

**Live, Melbourne, for about four minutes.** Port 8811, history in a scratch folder, only `weather-now` and the three
counter feeds enabled, no key read:

- The reading came out with `walk.why` "the field is from 100 live counters alone" (the words then; now "field from 100
  counters").
- The City of Melbourne's count lines were named as impaired since 2 pm on 18 November.
- Riding was at ×0.94 for 13 °C apparent.
- The sentence: "76 pedestrian counters counted 10,242 people on foot in their last hour, 28% fewer than their usual …"
  (the words then; see "The sentences the reading supports" for now).
- The run showed three faults, all fixed since:
  - a usual printed with a decimal;
  - a plural name with a singular verb;
  - a grid 153 by 111 cells (68 KB), because two of the City of Casey's counters lie 40 km out.
- I meant the run to last two and a half minutes. `timeout` ended `npx` but not its node child, so I stopped it by hand
  after about four.

`npm run typecheck`, `npm test` (385 passed) and `CITY=melbourne npm test` (434 passed) are clean.

## What was not verified

- **Sydney's live vehicles, and Melbourne's.** Neither feed answers without a key, so I have read them only as the
  orchestrating session recorded them from 7:45 to 9:05 am on 8 December, whole with their props: stop status and names,
  fullness, and each vehicle's own report time (the last section). No live server of mine has read them.
- **Unmatched stop names.** Listed from that recording (the last section). The server logs them once an hour
  ("movement: stop names no station carries…").
- **The field from vehicles on real reports.** Read from that recording (the last section), not live.
- **Grounds on a real fixture.** Neither city has an event source that names fixtures.
- **The page.** `city/stations.json` is not baked yet, so no pulse is drawn, and I have not looked at the page.

## What the orchestrating session must run against the keyed feeds, and how

1. **Sydney, an hour with the key.** Run the server on a spare port as usual.
   - Read the reading:
     `curl -s --compressed localhost:<port>/api/snapshot | jq '.env[] | select(.key=="movement") | .value | {day, school, sun, walk, ride, pulses: (.pulses|length)}'`.
   - Check that Metro, light rail and ferries arrive by `status`: `reading_replay.ts` on a snapshots recording of the
     hour prints arrivals by kind and how ("metro status …").
   - After the hour, take the log's "stop names no station carries" line to S.
   - Check that buses with occupancy give pulses with `full`, and a `field.walk` whose `walk.why` says "field from the
     fullness of …". A line and hour under 40 arrivals in S's table gives none until live reports bring
     it to 40.
   - `npx tsx tools/movement/hour_replay.ts` on a recording of that hour gives the arrival table again, and
     `reading_replay.ts` the reading, from history or from snapshots with props.
2. **Melbourne, the same**, for trains, trams and buses. No fullness is expected.
3. **The weather's yearly divisors**, one request per city (Open-Meteo's archive, CC BY 4.0). The exact request is at the top
   of `tools/movement/weather_normal.ts`. Then run `CITY=<id> npx tsx tools/movement/weather_normal.ts <download>` and commit
   `shared/movement/<id>/weather-normal.json`. The reading uses it as soon as it exists.

## Decisions taken here, for the orchestrating session or Viveka

- **The reading's size.** With the short `why`s it is about 25 KB every 15 s in Sydney and 48 KB in Melbourne, to every
  page, before the stream deflates it (`core/stream.ts`): the review measured 5.5 to 7.9 KB a reading as sent. (It was 72
  to 99 KB with the first words; this hand-over said wrongly that the stream is not compressed.) Most pulses are one to six people at
  bus and tram stops. Two ways to cut it further: send only pulses of three or more people, or send every 30 s. Neither is
  done.
- **The site's words** (Viveka, 8 December 2026), as I applied them to what the reading writes:
  - A pulse says what the crowd is and nothing about the method; the panel's "Simulated" carries the label.
  - "about" before the time is the one word for an arrival inferred from places (`pass`). Status, speed and hold arrivals
    give the time bare.
  - Each mode's `why` says each weather condition once with what it does to each row ("rain, 3 mm an hour: 35% fewer for
    commuting and errands, 59% fewer for leisure"); then "field from 100 counters" or "field from the fullness of 25 bus
    arrivals"; then a feed stepped down. Where there is no
    field the `why` says nothing of it (it used to say "no field: nothing live to set against the usual").
  - A feed stepped down is said in my own words, not Q's (`standingWords`, which the plan says have not been passed
    over): "the City of Melbourne's count lines impaired since 2 pm on 18 November";
    "silent" where nothing arrives. The name is Q's `PEDESTRIANS.name`.
  - The feed's sentences drop "a model's estimate … not a count" and "a simulation rather than …": the feed shows the
    mark beneath each ("Coincidence in the data", "Inferred"), so the words say what is so.
  - `tests/hour.test.ts` (`plain`) holds every pulse, `why` and sentence the tests make to the rules: no "not counted",
    "no count", "nothing", "no X has Y", "own", "a simulation", "rather than"; and no pulse states a number of people.
- **Where the reading names stepped-down feeds and the field's source.** The contract has no field for them, so they go in
  `walk.why` and `ride.why`, without changing the contract.
- **Riding on a holiday is not applied.** The page takes a holiday's usual from Sunday's, and the parameters' 0.25 and 1.37
  are against a working weekday.
- **Darkness is set against how often the clock hour is dark** (in Melbourne a dark 6 pm is ×0.74 and a light one ×1.19,
  against a usual that is dark on 42% of the year's days). The parameters' 0.62 and 0.72 are applied to the rows they name, all three.
- **Events.** A ground's crowd arriving before the start is drawn. Its emptying after the end is not: a pulse carries people
  out of a station, and the contract has nothing for people walking to one. Street closures carrying people are not
  done either.
- **Fullness in people.** A standing-room report is taken as its least, 47 on a bus, so a fuller bus is if anything
  understated. The running mean steps by 1/(n+1), so a seed of n arrivals keeps its weight
  (the 2% floor it had until the review of 8 December let it forget its seed after about 50 reports).
- **Measured numbers.**
  - The arrival rule: still 0.5 m/s, hold 45 s and two reports, a pass reach of 30 m for trams and buses and 80 m for
    trains, at 10 m/s at most.
  - The field: reaches 300 and 700 m, the shrink of 10, the trust 0.4 for vehicles. The field day backs these, but they
    are mine.
- **Contract gaps, read without changing it.** `Station` has no `lines`, `streetShare` or `venues`, and `StationsFile` has
  no `venues`; S's file has them, and `stations.ts` (`StationMore`) and `pulses.ts` (`Ground`) read them where present.

## What a visitor would notice

- Once the baked city names its typical week (`movement` in its `meta.json`) and its stations' nodes (`stations`), crowds
  leave stations and stops as trains, trams, buses and ferries come in. A link's panel says "A crowd here now: off the
  8:00 am T3 train at Central Station", above its "Simulated"; a Sydney bus, Metro, light rail or train that reported its
  fullness adds it (", which reported standing room only"). Until the
  baked city names both, the reading lies dormant.
- In rain, dark or heat, fewer people walk and ride than on a dry, mild day at that hour.
- In central Melbourne, while the City's counters are counting, the streets near counters that are busier than usual carry
  more people, and quieter ones fewer.
- In Sydney the same happens round stops where buses, Metro and light rail come in fuller or emptier than their line's
  usual.

## The sentences the reading supports

Every sentence the reading says, with when it is said, its label today and the one proposed, and an example from 7 or 8
December, Melbourne and Sydney apart, is on one page for Viveka: `docs/active-travel/sentences.html` (made by `tools/movement/sentence_examples.ts`). The
words are those of the review of 8 December, under her rules for the site's words:

| Sentence | Label today (proposed) | Example |
|---|---|---|
| Counters against their usual | observed (observed) | "76 pedestrian counters counted 10,242 people from 11 pm to midnight, 62% fewer than the usual 27,073 for that hour on a Friday." (Melbourne's counts of 11 pm on 7 December moved to the Friday) |
| A feed of counters stepped down | observed (inferred where impaired, observed where silent) | "The City of Melbourne's count lines impaired since 2 pm on 18 November." (the same hour) |
| The weather's effect on what the map draws | inferred (simulated) | "The map draws 35% fewer people walking for commuting and errands, and 59% fewer for leisure. Rain, 3 mm an hour." (made-up rain) |
| A line's vehicles reporting standing room only, beside the feed's own usual | observed, not said until the feed's tally exists (observed) | "Route 616X: in the last 20 minutes, 6 of 13 buses reported standing room only; usually 6% do at this hour on a weekday." (8:40 am on 8 December, S's model's share standing in for the tally) |
| A ground's crowd | inferred (simulated) | "Home v Away at Accor Stadium, 7:30 pm: crowds simulated from the ground's capacity, arriving at the station nearby." (a made-up fixture) |

"Simulated" is not a label the feed has (`Observation.certainty` is observed, correlation or inferred); the sheet asks
Viveka whether it should be. No sentence or `why` gives an estimate as a count: a pulse states no number of people (`n`
carries it), and a vehicle's fullness appears only as the vehicle reported it.

## 8 December 2026: the arrivals behind each cell of the usual fullness

S's `arrivals` are in the plan branch at ccff2e5, and merged here at dc86355. Each line of `fullness.lines` in Sydney's
`stations.json` carries, for each kind of day, the arrivals behind each hour's cell of shares, null exactly where the cell
is null.

**What the reading does with them.** `fullness.ts` already read `arrivals` in the shape S wrote, so the code changed only in
its type (S's `LineFullness` now types it) and its comment:

- A cell's seed weighs its arrivals as S gives them. One live report is one arrival too (one vehicle reaching one stop, the
  same unit) and adds one.
- "Fuller than usual" or "emptier than usual" is said of no line and hour whose cell rests on fewer than 40 arrivals,
  seed and live reports together. Neither is a vehicle's pulse given a `full`, nor its fullness laid in the field, nor
  counted toward the feed's sentence.
- Each route id keeps its own cells, so the ids of one route number, which repeat S's figures, never have their arrivals
  added together.
- One change came of it: the feed's sentence on a line fuller than usual now gathers a bus route's ids under the route
  a visitor knows ("Route 333"), so two ids of one route number make one sentence, not two alike. Its id is now
  `movement:full:Route-333` and, since bee34bb, the block of 20 minutes it is of (`movement:full:Route-333:2026-12-08T08:20`).

**What S's hand-over says that bears on it** (docs/active-travel/handoff-stations.md, "Each cell of the usual fullness
carries its arrivals"):

- The arrivals are summed over the days of that kind in the provider's week of 23 to 29 November 2026: five for a
  weekday cell, one for a Saturday or Sunday. The seed weighs them as summed, as the amendment says. So a weekend cell
  weighs about a fifth of the matching weekday's and falls under 40 three times as often, which is what the rule should
  do with a mean taken from one day.
- 40 arrivals on a long bus route is one or two buses.
- Of Sydney's 23,450 filled cells, 2,717 (11.6%) rest on fewer than 40, most of them buses at weekends and from midnight
  to 6 am.

**What the seed's weight changes, and what it does not.** The running mean steps by 1/(n+1), never under 2%. A seed of 49
or more arrivals is therefore moved by each live report as much as the floor allows, whatever its size. (The review of 8
December removed the floor: see the last section.) The weight decides
the 40-arrival rule and the first few dozen reports on a thin cell. The median bus cell rests on 165.

**Verified on S's table, as merged** (`tests/hour.test.ts`, "the usual fullness on S's table"):

- Every filled cell of every line is seeded with exactly its arrivals.
- A standing-room report is set against no cell under 40. Between 10% and 13% of filled cells are under 40, which agrees
  with S's 11.6%, and more than 80% of all cells give a comparison.
- Thirty reports on one route id of a route number leave its sibling's cell at its seed.
- The 380 at Bondi Beach at 5 am on a Saturday rests on 33 arrivals, and its usual is all "many seats". Seven standing-room
  buses there in a row give pulses with no `full` and no "fuller". The eighth finds 40 behind the usual, and its pulse
  reads "…route 380 bus at Bondi Beach, fuller than usual". This is a made-up Saturday on the real table.
- The Bondi Beach 333 test now runs on the real table. Its seed is the 3,184 arrivals behind the weekday 8 am cell, and it
  gives the same ×1.7 to ×2 as before, because the 2% floor governs either way.

`npm run typecheck`, `npm test` (385 passed) and `CITY=melbourne npm test` (434 passed) are clean. Melbourne has no lines
in `fullness`, so none of this reaches it.

## 8 December 2026: under production's limits

The rule (docs/ACTIVE_TRAVEL_PLAN.md, "Production is smaller than this Mac"): node 22,
`NODE_OPTIONS=--max-old-space-size=640`, a container of 1 GB, a watchdog that kills a server blocked for 60 s.

**How it was measured.** `tools/movement/hour_cost.ts` ran under node 22.23.1 (`/opt/homebrew/opt/node@22/bin/node
--max-old-space-size=640 --expose-gc --import tsx`). V8 reported a heap limit of 688 MB.
- It loads the tables as the server does (`loadTables`: Sydney's `stations.json` 1.8 MB, Melbourne's 2 MB, with
  parameters, holidays, school days).
- It builds `PresentHour` and streams a recorded peak hour into a store one frame at a time, as the server's store holds
  it. The frames are the 8 am and 5 pm hours of 7 December, every 15 s: Sydney 2,800 to 3,500 entities, Melbourne about
  1,900. Melbourne's store also held the 99 City of Melbourne counters of a recorded hour (counted, with counts.json's
  usual), so the counters' field ran every tick.
- It ticks once a frame, as the 15 s timer does. Sydney ran twice: on the recording as it is, and with made-up
  occupancy on its buses, Metro and light rail (`--occupancy`, since the history keeps none), so the fullness path and
  the vehicles' field ran too.
- The history's kv and observations were a stand-in that serialises as `core/db.ts` does. better-sqlite3 in this worktree
  is built for this Mac's node 26 and does not load in 22, and I did not rebuild it.
- The 640 MB cap applied to the whole process, the tool's streaming included.
- A history recording is one 67 MB JSON array, so it is first split a frame a line, without the cap
  (`hour_cost.ts --split`). The snapshots of 8 December are already a frame a line.

| | Sydney 8 am | Sydney 5 pm | Sydney 8 am, made-up occupancy | Melbourne 8 am, with counters | Melbourne 5 pm, with counters |
|---|---|---|---|---|---|
| Tables loaded (once, at start) | 13 ms, 5.3 MB retained | 14 ms, 5.3 MB | 14 ms, 5.3 MB | 16 ms, 4.6 MB | 16 ms, 4.6 MB |
| `PresentHour` built | 1.6 ms, 0.8 MB | 1.6 ms, 0.8 MB | 1.5 ms, 0.8 MB | 3.1 ms, 2.1 MB | 3.2 ms, 2.1 MB |
| A tick: median, 95th percentile | 4.8, 9.4 ms | 4.6, 9.1 ms | 10.2, 14.7 ms | 6.6, 13.7 ms | 6.6, 15.2 ms |
| Longest tick (the first) | 179 ms | 178 ms | 184 ms | 161 ms | 160 ms |
| Longest tick after the first (a second run) | 13.5 ms | 14.9 ms | 19.8 ms | 22.5 ms | 26.3 ms |
| Heap used, the most seen after a tick (whole process, garbage included) | 143 MB | 126 MB | 146 MB | 104 MB | 105 MB |
| Retained after the hour (whole process, after a full collection) | 18.3 MB | 17.8 MB | 20.0 MB | 18.4 MB | 18.2 MB |
| What the hour's running added to the tables and `PresentHour` | 2.6 MB | 2.5 MB | 4.0 MB | 3.1 MB | 3.1 MB |
| The reading written to the history's env table | 35 KB a minute | 36 KB | 62 KB | 49 KB | 49 KB |

**How often, and what it loops over.**
- The reading runs every 15 s (`main.ts`, line 57).
- Each tick goes over every entity in the store twice: once to pick out the vehicles, once in `forField`. That is
  2,000 to 3,500 entities, and it is within the 5 to 15 ms above.
- It reads no file after start. The tables are read once by `loadTables` (13 to 16 ms).
- Every five minutes it writes the usual fullness the live reports have touched, and the rain of the last two hours, to
  the history's kv. After an hour with occupancy that was 49 KB.

**The longest stretch that blocks the event loop** is the first tick, 160 to 184 ms.
- Of that, 142 to 147 ms is `darkShares`: how often each clock hour is dark, from the sun on every day of the year. It
  is made at start and again once a year.
- After the first tick, the 95th percentile was at most 15.5 ms and the longest tick 13.5 to 26.3 ms.
- At its worst the usual fullness has every cell touched (all 23,450 of Sydney's, after weeks of live reports on every
  line):
  - its kv is 2.2 MB, serialised in 11 to 13 ms every five minutes and read back at start in 15 to 16 ms;
  - it holds 8.2 MB more heap.
- Nothing comes near the 60 s watchdog, and nothing comes near 640 MB: the reading's own retained heap is about 6 to 7 MB
  over the server's, and 15 MB with a full book.

**What the measure found that is not the reading's heap: the history's env table.**
- `core/db.ts` `writeEvents` runs once a minute. It inserts every env reading under (key, t), and `prune` keeps them
  `EVENT_DAYS`, 30 days.
- The reading's `t` changes every tick, so a row of it is kept every minute: 35 to 62 KB, of which 64 to 99% is pulses.
- That is 49 to 87 MB a day, and 1.5 to 2.6 GB over the 30 days the table keeps, for each city's server.
- Changed in the review of 8 December, on the orchestrating session's decision (the last section): the reading goes to
  history without its pulses, once a five-minute block. Before that, the ways to cut it were:
  - leave the reading's pulses out of the row written to history (about 1% to 36% of the bytes remain);
  - write `movement` to history less often than the other env readings;
  - prune `movement`'s rows after 48 hours, as the frames are.
- The same 35 to 62 KB also goes to every page every 15 s, deflated by the stream to a fraction of it (see "The reading's
  size" above).

To run it again:
```bash
CITY=sydney npx tsx tools/movement/hour_cost.ts --split <history.json.gz> <frames.jsonl.gz>
```
```bash
CITY=sydney /opt/homebrew/opt/node@22/bin/node --max-old-space-size=640 --expose-gc --import tsx tools/movement/hour_cost.ts <frames.jsonl.gz> --occupancy --fill-book
```
For Melbourne, add `--counters tests/fixtures/hour/com-pedestrian-hourly-2026-09-25.csv --date 2026-09-25 --hour 9`.

## 8 December 2026: what the reading takes from the counters' judgement

The review found faults in the counters' judgement (`shared/movement/quality.ts` and the Melbourne count adapters), and they
are being mended in workstream Q. Which counters have trust, and when, will change. The reading is built so that it
follows the change without a change of its own:

- **It reads `forField` and nothing else of the judgement.**
  - From `counters` it takes each counter's `trust`, `count`, `usual`, `mode`, `source` and place.
  - From `down` it takes each feed's `id`, `name`, `state` and `since`.
  - It holds no copy of the rule. Its own additions are:
    - the trust lost with the age of a report (`ageTrust`: full for two hours, then halving each hour);
    - a counter with no usual left out of the field;
    - a usual of 20 or more for the counters' sentence.
- **A silent count line with no usual**, which the review found published as observed zeros, never reaches the field or
  the sentences, since both need a usual.
- **A standing's words.** The reading stopped using Q's words for a feed that is down (`why`, from `standingWords`) on
  8 December, under the site's words, so words that outlast their truth do not reach it. It says the state and since when
  in its own words.
- **The tests rest on no hour at which a standing steps.**
  - They give the standing directly: `quality({ state: 'counted', run: 0 }, …)`, or `{ state: 'impaired', run: 3,
    since }`.
  - The test of a feed that has stepped down now asks `forField` which counters keep trust, and expects a field exactly
    when some do.
  - `tests/hour.test.ts`, `tools/movement/field_day.ts` and `tools/movement/hour_cost.ts` call `quality()` from
    `server/src/adapters/roads/_quality.ts` to make counter entities. If its signature changes, those calls change with
    it.
- When the mended judgement is merged, I will run `field_day.ts` on Grand Final Friday, Cup day and the Tuesday again,
  and set the field's agreement with the counters beside the 81 to 98% above.


## 8 December 2026: the review of 1950dfa

An independent review found the branch sound to build on and not ready to merge. The branch was first brought up to the
plan branch at c96ca1b (230604c, with Q's first mending, e5f8de5), then mended a finding to a commit, each with a test in
`tests/hour-review.test.ts` unless named otherwise. I reverted the change and saw its test fail for findings 2, 3 and 8 and
for the restart, the rounding and the sun in 9. For the others the test asks for words or behaviour the old code could not
give, and I did not run it against the old code. `npm run typecheck` is clean; `npm test` passes 444 with 98 skipped, and
`CITY=melbourne npm test` 516 with 59 skipped.

1. **Dormant unless named** (1ff0fca). `loadTables` gives nothing unless the baked city's `meta.json` names `movement`
   (M's typical week) and the file is there: then there is no timer, no reading, no history and no sentence. Pulses go
   only to stations with nodes in the `stations` file the meta names; where it names none, there are no pulses. **Neither
   pinned city names `movement` yet, so a deploy of this branch leaves the present hour dormant in both cities** until
   M's `movement.json` is baked in and named.
2. **No file stops the server** (ab3fdf6, `server/src/movement/tables.ts`). Each table is parsed and checked for the shape
   the reading uses. What is wrong is said once in the log, naming the file ("shared/movement/melbourne/holidays.json
   cannot be read (…): every day is taken by its weekday, with no public holidays"). Without `stations.json` or
   `parameters.json` the reading lies dormant; without the rest it goes without them; a station, ground or line it cannot
   read is dropped and counted. A reading that throws is logged once and not sent, and the next tick tries again. Nineteen
   bad files are tested.
3. **History** (ebb94e3), on the orchestrating session's decision. `core/db.ts` gains `historyOf(key, { every, form })`, a
   reading's own say over its history: the reading registers `movement` to be written once a five-minute block, without its
   pulses. Every other env reading has no entry and is written as before; a test on a real `Db(':memory:')` checks both.
   **A month's growth after it**, measured on disk through `writeEvents` over the recorded hours of 7 December: Sydney about
   210 MB (23.6 KB a row, nearly all of it the field from buses, Metro and light rail reporting occupancy, made up on the
   recording), Melbourne about 40 MB (4.6 KB a row, its counters' field). Before, it was 1.5 to 2.6 GB. `hour_cost.ts`
   gives 21.8 KB a row and 184 MB over 30 days for Sydney's 8 am hour with occupancy. Under node 22 with a 640 MB heap the
   ticks after the first took 10.9 ms at the median, 19.7 ms at the 95th percentile and 35 ms at most; the heap peaked at
   149 MB, and the reading kept about 20 MB. *Measured again in the third round (below): the month is the field's, and
   depends on the occupancy made up; 167 MB and 19 MB, the review's figures, are right for its inputs.*
4. **Public holidays in Melbourne** (6a941c2). The counts table's usual is a working day's, while the reading and the page
   take a holiday as a Sunday. On a holiday the counters now stay out of the field and the sentence, and the `why` says so
   ("{N} counters left out on a public holiday, their usual a working day's"). Every sentence names the kind of day its usual
   is of ("for a weekday", "for a Sunday"), the day the page multiplies. Tested on Grand Final Friday (counters out), Friday
   2 October (a field, ×1.09, and no sentence) and Sunday 27 September ("for a Sunday"). The next holiday is 25 December.
5. **The fuller sentence** (a0958e7). Each vehicle counts once, by its latest report in the last 20 minutes; one category
   is counted and named exactly; the model's share is S's table as it stands, never the running mean, and must rest on 40
   arrivals or more. The label is a correlation: two facts set side by side. The running mean lost its 2% floor and now steps
   by 1/(n+1), so a seed keeps its weight: sixty standing-room reports move route 333's 8 am usual, behind which lie 3,184
   arrivals, by under 3%.
6. **A silent weather feed** (8e9ea33). A weather reading older than 100 minutes (`WEATHER_AGE`) is none. The rain of the
   last two hours is known only where 1 h 55 min of it is: a sample holds five minutes at most, so a gap is not read as dry.
7. **`why` counts after the 10 km cut** (237fdd8, `tests/hour.test.ts`): "field from 98 counters; 2 counters beyond 10 km
   left out".
8. **Grounds** (f6ca41c). A fixture is at the ground its place names, else the nearest within 400 m among all the grounds;
   a ground with no capacity draws no crowd and lends none to a neighbour (Allianz Stadium lies 300 m from the Sydney
   Cricket Ground).
9. **Lesser.**
   - **Restart** (8f8d4e2): a vehicle at rest where it was first seen takes its station without arriving, so a restart
     sends no burst. Over the recorded 8 am hour this lowered Sydney's buses from 0.76 to 0.70 of the timetable, its
     suburban trains from 0.96 to 0.92, and its five stations of suburban, intercity and Metro trains together (Central
     among them) from 0.98 to 0.79; Central alone fell from 0.99 to 0.60 (176 to 107 of 178), and Bondi Junction's and
     Cronulla's trains to none. Melbourne moved less than 3%. *Wrong for Sydney, and mended in the third round (finding 1,
     below): Sydney Trains gives a train a new id at Central and at a line's end, so a new id first seen at rest there is
     usually a train arriving unseen.*
   - **Pulses** (579980f) carry their people to the hundredth, not rounded up to one: their people now sum to within 1% of
     the table's (the review found Melbourne's bus stops at ×3.4).
   - **The sun** (f3c2025) is read on the local clock: on 4 October 2026 and 4 April 2027 sunrise and sunset are within
     0.1 h of the next day's.
   - **Tables past their years** (ca096a0): once a year the log says "shared/movement/sydney/holidays.json covers 2026, 2027:
     2028's public holidays are taken as ordinary days", and the same for school terms.
   - **The stream** is deflated (`core/stream.ts`): this hand-over said otherwise, and is corrected above.
10. **Words** (f1fc65b), to Viveka's rules. The weather is said once, as what the map draws ("The map draws fewer people
    walking. Rain, 3 mm an hour: …", inferred); the counters say what they counted and nothing of the weather, so the
    sentence that set the two side by side is gone; "(a correlation)", "shown as a usual weekday" and "Fewer people walking
    than usual" are gone; darkness reads "light, where this hour is dark on 16% of days" (Sydney, 5 pm on 7 December; *since
    b6b8867, "lighter than usual at this time of day", and never in the sentence*). The test's list of words never said
    grows to match.
11. **For Viveka** (9ea414a): `docs/active-travel/sentences.html`, every sentence the reading says, Melbourne and Sydney
    apart, each with its label and an example from 7 December. The real ones are the pulses' words from the recordings of 8
    and 5, and Melbourne's counters' sentence and count lines' feed from its store for the hour from 11 pm (kept as
    `tests/fixtures/hour/melbourne-2026-12-07-2300.json.gz`; a test pins them word for word). The recordings keep no
    occupancy, weather or event, so the fuller sentence, the weather's and the ground's are made on real lines and grounds,
    with the made input said beside each. Four questions for her close the page.

Still to do, when told: the replays on the 7:45 snapshots (which keep occupancy, and so can give the fuller sentence a real
example), with the stop names no station carries; and `field_day.ts` on Grand Final Friday, Cup day and the Tuesday once
Q's mended judgement merges.

## 8 December 2026: the review of b459dba

A third review found b459dba safe to merge and to lie dormant, and not fit to wake, with eight findings. Each is mended in a
commit of its own with tests in `tests/hour-round3.test.ts`, and I ran each finding's tests against the commit before it
and saw them fail (finding 8's test of the kept cells, against the code with the check taken out). `npm run typecheck` is
clean; `npm test` passes 485 with 107 skipped, and `CITY=melbourne npm test` 557 with 67 skipped.

1. **A new train id at rest is a train arriving** (d9dbd2c). The restart mend held back every vehicle first seen at rest;
   Sydney Trains gives a train a new id at Central and at a line's end, mostly as it comes in. Now only what is at rest on a
   feed's first look (a start, a restart, a feed back after a long silence) is held back. A new id at rest later is counted,
   unless another id's arrival there was counted in the 15 minutes before and that id ended as the new one began (last seen
   from two minutes before to a minute after): one train under two ids, counted once. Over the recorded hours of 7
   December, Central 159 of 178 at 8 am (0.89) and 156 of 177 at 5 pm (0.88), against 176 and 172 before the restart mend,
   which counted 14 trains twice; Bondi Junction 14 and 18, Cronulla 5 and 4; the five interchange stations together 0.79
   to 0.92, buses 0.70 to 0.72; Melbourne within 1.5%. `tests/hour.test.ts` holds Central within 0.85 to 1.0 on both hours
   and the two ends above none, on two new fixtures of the trains near them; the burst test is kept.
2. **The counted hour's day** (0939513). A counter's entity is timed at the end of the hour it counted; its day and
   holiday are now that hour's, not now's, and the sentence names the hour ("from 11 pm to midnight").
3. **The counters' sentence against that hour of the week** (3ac38eb), as the orchestrating session decided. The usual is
   the mean of that hour on that day of the week, and the sentence is said only 15% or more from it and beyond twice that
   hour of the week's spread. `Tables.week` (`tables.ts` `CountsWeek`: `mean(id, mode, weekday, hour)` and
   `spread(feed, mode, weekday, hour)`) is what it reads; it is null until C's counts table carries the two fields, and
   while it is null nothing is said. Filling it is left until C's hand-over names the fields.
4. **The weather's sentence is the weather's** (b6b8867). Light is part of the hour's usual: the share of the hour around
   now that is dark, today from its civil dawn and dusk and across the year as the mean of every day's, both taken the same
   way. "Light, where this hour is dark on 100% of days" came from the year's share taken at the clock hour's middle (7:30,
   light on every day) and today's at the instant (7:00, dark on 25 March). The largest change in five minutes from light
   alone, over both solstices and both clock changes in both cities, is now ×1.048 (it was ×1.61 at every dawn and dusk).
   The sentence is said only on a weather reading no older than 100 minutes, sourced to it, from the weather's clauses
   alone, and "fewer" only of the purposes the map draws fewer for. The `why` says "darker|lighter than usual at this time
   of day".
5. **What cannot be read costs itself** (aef61d0). Each vehicle, arrival, event and counter is read on its own; the tables
   are checked for values against bounds stated in `tables.ts` (`BOUNDS`), each well beyond today's; what fails is left out
   or gone without, said once naming the file. The reading carries `until`, two periods on; where none can be made, the
   last is withdrawn at its end, so the page draws its usual. **R is to ignore a reading past its `until`.**
6. **Each hour's sentence its own** (bee34bb). The counters' sentence's id carries the hour it counted
   (`movement:counters:walk:2026-12-07T23:00`), a ground's the start of its fixture, a line's fuller sentence its block of 20
   minutes: each is timed when first said, leaves the feed 90 s after it stops being said, and has its own row in history.
7. **A ground's sentence while its crowd is sent** (976e176). It counted the pulses held, not those sent. It now counts the
   pulses the reading carries (the stations the map draws, the newest at each), and is said from 45 minutes before the
   start to 19, as they are; the sheet says so. The crowd's words end "from the ground's capacity".
8. **Lesser** (ae0402f, be37882, and this hand-over).
   - `stations.json` missing is said once. `movement.json` must be there, read and pass `validateMovement` to wake the
     reading; a named file that is missing is said to be missing, by name. `holidays.json` with no `years` covers the years
     its dates fall in.
   - A line's fuller sentence is not said on a public holiday (it said "on a Sunday" on Christmas Day).
   - **Whether tallying every category from standing room up was meant:** for a table that gives people for the fuller
     categories, and today's gives none; where one did, the feed's code was printed ("crushed_standing_room_only"). It now
     counts standing room only, the category it has words for.
   - The history's kept cells (`fullness.ts`) are tested one malformed field at a time.
   - This hand-over said the reading runs in both cities and that nothing in `server/src/core/` changed; both are corrected
     above.
   - The sheet (`docs/active-travel/sentences.html`) has the new words: the hour counted named, "for that hour on a
     Monday" (made on a made-up week, since the table has no Monday), the feed stepped down without "since", "under 1%"
     (route 199), "services", the light's words in `why`, the ground's minutes. Its questions: three kept, the Monday night
     one dropped (finding 3 answers it), and two added: whether "Inferred" is the right mark for the weather's and the
     ground's sentences, which say what the map draws, and whether the feed should have a mark "Simulated" for them.

**Under production's limits, again** (node 22.23.1, `--max-old-space-size=640`, the review's own `cost.mts` on the 8 am
recordings: Sydney with made-up fullness, Melbourne with the counters of the hour from 11 pm; a baked city of M's
`movement.json` and N's `stations.json`, 364 and 1,327 stations drawn; four runs of each):

| | Sydney now | Sydney b459dba | Melbourne now | Melbourne b459dba |
|---|---|---|---|---|
| `loadTables` | 24 to 27 ms | 18 to 20 ms | 26 to 28 ms | 20 to 21 ms |
| The first reading | 64 to 67 ms | 156 to 165 ms | 59 to 66 ms | 154 to 176 ms |
| A reading, median | 8.5 to 9.1 ms | 7.8 to 8.3 ms | 6.3 to 7.0 ms | 6.1 to 7.2 ms |
| A reading, longest after the first | 12.5 to 15.2 ms | 12.5 to 13.3 ms | 17.7 to 20.8 ms | 15.9 to 19.2 ms |
| Peak RSS, whole process | 251 to 258 MB | 236 to 251 MB | 228 to 236 MB | 218 to 230 MB |

What the checks added: 6 to 7 ms to `loadTables`, and about 4 MB of RSS there that is not kept (the heap after a full
collection is 12 to 13 MB either way); about 12 MB of peak RSS over the hour in Sydney and 7 MB in Melbourne, between the
middles of the runs, against a spread of 24 MB between runs of the same code (b459dba's Melbourne, 215 to 239 MB, over six
runs). The review measured 231 to 255 MB at b459dba. Reading one entity at a time had cost 2 to 3 ms a reading at
the median (Melbourne 9.3 to 10.4 ms), mostly the city's clock read for each counter's hour three times a reading; be37882
takes it back. The first reading is 100 ms shorter (`darkYear`).

**History, a month.** The review's 167 MB (Sydney) and 19 MB (Melbourne) are right for its inputs, and so were mine for
mine: the row is the field, and the field is what the made-up input makes it. On the current code, 12 rows an hour: Sydney
167 to 175 MB with the review's occupancy (a tenth standing room only), 184 to 190 MB with `hour_cost.ts`'s (a quarter);
with none, 2 to 4 MB. Melbourne 19 to 20 MB with the counters of the hour from 11 pm; my 40 MB was the counters of 9 am on
25 September, more of them counted. No recording keeps a real feed's occupancy, so the real month waits on the 7:45
snapshots.

**Seen, not mended: a ground's crowd is drawn for about three minutes.** The page starts a pulse's people 40 s after its
time and takes them away when the reading drops it (`web/src/engine/people.ts`), and the reading keeps a pulse four minutes
after its time (`KEEP`), so a ground's crowd, timed 22 minutes before the start, is drawn from 22 to 18½ minutes before:
Accor Stadium's 83,500 leave Olympic Park in three minutes and a third. A ground's pulse could be kept as long as its
crowd takes to leave; that is R's and mine together, and not done.

Still to do, when told: the replays on the 7:45 snapshots (unmatched stop names, a real fuller example, and the real
month's history), and `field_day.ts` on Grand Final Friday, Cup day and the Tuesday once Q's mended judgement merges.

## 8 December 2026: the recording from 7:45 am

The orchestrating session recorded both cities' vehicles every 20 seconds from 7:45 to 9:05 am on Tuesday 8 December, 240
frames a city, each the store's vehicle entities whole with their props (`.geo/recorded/<city>-snapshots-2026-12-08-0745.jsonl.gz`
in the plan's worktree; Sydney from the local server, Melbourne from the live site). I ran every frame through the watch and
the reading as the server would run them. Nothing asked a provider; no key was read.

**Central's arrivals, the rule of d9dbd2c beside b459dba's** (`hour_replay.ts`'s method: the usual weighs each hour by the
frames in it, a quarter of 7 am, all of 8 and a twelfth of 9; the usual is the station's, all its modes):

| Station | Usual | Found now | Found at b459dba |
|---|---|---|---|
| Central (suburban, intercity, Metro) | 230 | 225 (0.98): 185 trains, 40 Metro | 157 (0.68): 117 trains, 40 Metro |
| Lidcombe | 65 | 58 (0.90) | 53 (0.82) |
| Bondi Junction | 43 | 24 (0.56) | 1 (0.02) |
| Cronulla | 14 | 6 (0.44) | 0 |
| Town Hall, Wynyard, Redfern, Strathfield, Parramatta, Chatswood, Hornsby, Circular Quay | 40 to 149 each | 0.95 to 1.14, the same under both | |

- By the kinds a station serves: suburban and intercity 1.06 (b459dba 1.03, its lowest tenth from 0.60 to 0.85 now); the
  interchanges with Metro 1.06 (0.93); suburban alone 1.10 (1.08); Metro 0.97; light rail 0.83; buses 0.72 (0.71); ferries
  0.72 (0.68). Melbourne moves by 1% or less (trams 0.63, buses 0.93, suburban 1.10), but for the stations V/Line alone
  serves, 1.06 to 1.10: two arrivals of 66.
- On these snapshots the old rule lost more at Central than on the history of 7 December (0.68 against 0.79). I have not
  established why.
- Redfern is over (1.14) under both rules, so the new rule is not what lifts it. Bondi Junction and Cronulla, line ends,
  stay low under both; not looked into.

**Stop names no station carries**, every sighting over the 240 frames against this branch's stations.json (S's as merged),
not only those at STOPPED_AT:

- Sydney ferries, carried by no station:

  | Name | Sightings | At STOPPED_AT | Ferries |
  |---|---|---|---|
  | Circular Quay Wharf 4 | 427 | 85 | 10 |
  | Circular Quay Wharf 5 | 383 | 120 | 12 |
  | Circular Quay Wharf 2 | 190 | 48 | 2 |
  | Rose Bay Wharf | 154 | 31 | 2 |
  | Circular Quay Wharf 3 | 87 | 6 | 3 |

  S's Circular Quay Wharf carries "Circular Quay" and "Circular Quay Wharf", so the four numbered wharves want adding to
  its names. Rose Bay has no wharf in stations.json at all: it wants a station, not a name. Meanwhile the watch finds those
  ferries by their speed where they stop within reach of a wharf it knows.
- Sydney light rail, carried only by a station of another feed: Central Station (355 sightings, 22 vehicles), Town Hall
  Station (264, 20), Wynyard Station (237, 20), Circular Quay Station (163, 20) and Westmead Station (40, 10). Every
  sighting was IN_TRANSIT_TO; none was at STOPPED_AT. At the stop itself the vehicles give the light rail stop's own name,
  which S carries ("Central Grand Concourse Light Rail" 116 times, "Westmead Hospital Light Rail" 25). The watch reads a
  name only at STOPPED_AT, so these five cost no arrival; were one given there, the vehicle's own nearest stop is taken.
  Westmead Station is not in the list from one frame.
- Sydney Metro: every name carried. Sydney's buses and trains give no stop name.
- Melbourne: no vehicle gives a stop name (0 of 2,220: trains, trams, buses, V/Line).

**A real fuller sentence.** Three lines said one that morning, and no other: route 180X from 8:14 am, 379 from 8:30, 616X
from 8:39. The sheet now shows 379's and 616X's in place of route 333's made one; the "under 1%" example stays made (route
199), since no line whose model has under 1% reported standing room only. A line's counts move from look to look as reports
come and go (379: 5 of 10, 5 of 9, 4 of 8, 5 of 10 within ten minutes). The pulses' "fuller than usual" and "emptier than
usual" on the sheet are real too (route 420 at Campsie, M1 at Gadigal and Tallawong, L4 at Fennell Street).

The recording showed two faults, each mended with a test that failed before:

- **8c483b0.** At each change of the 20-minute block a line's sentence stood twice in the feed for up to 90 s, the earlier
  block's kept beside the later's in the same words (616X from 8:40:01 to 8:41:01). The earlier now leaves the feed as the
  later is first said, and the same for the counters' sentence of each mode as the next hour's counts arrive. History keeps
  a row of each.
- **bf781b9.** The walking `why` read "34 bus and Metro arrivals" and later "2068 Metro and bus arrivals": the kinds came in
  the order they first appeared among the vehicles kept. Now the most numerous come first.

**Fullness on real reports.** 5,721 of the 11,034 pulses carried a fullness. Arrivals reporting occupancy: bus 5,144,
suburban 2,242, Metro 1,168, light rail 289, intercity 86. Sydney Trains report it, but S's table gives their categories no
meaning in people, so the field is from buses and Metro alone: "field from the fullness of 2112 bus and Metro arrivals" at
9:04 am, a grid of 76 by 73 cells, in 239 of the 240 readings.

**The reading's size with a real field.** Sydney: 60 KB a reading on average and 64.5 KB at most, as JSON; 8.8 KB and 9.5 KB
deflated as the stream sends it. The field is 21 KB of it, 1.8 KB deflated. Melbourne: 48 KB, 7.9 KB deflated (the 400-pulse
cap holds). "The reading's size" under the decisions above was written on 25 KB, Sydney without fullness: with it the
reading is two and a half times that as JSON, and as sent it is above the review's 5.5 to 7.9 KB.

**History, a month, on real occupancy** (`Db` on a scratch file, the reading's rows through `writeEvents`): 16 rows over
the 80 minutes, 21.1 KB a row, of which the field is 20.9 KB. A month of rows like this morning's is 187 MB: between the
review's 167 MB and my 210 MB, a little nearer the review's. Whether nights are smaller no recording here shows. Melbourne,
whose vehicles report no occupancy: 0.2 KB a row from them alone (2 MB a month), 2.1 KB with the counters of the hour from
11 pm (19 MB).

**A ground's crowd: what each side must do.** Today the reading sends a ground's pulse from 45 to 19 minutes before the
start: its time is 22½ minutes before, and it is kept four minutes after (`KEEP`). The page starts its people 40 s after its
time and spreads them over 90 s or what the crowd needs at 0.85 to a place, whichever is longer; but each time it draws, it
clears every stream and draws only the pulses in the reading, and skips one more than 900 s past its start
(`web/src/engine/people.ts`, `pulses`). So Accor Stadium's 83,500 are drawn for 3⅓ minutes, however long their span.

- **The reading (L).**
  - Give a ground's pulse the span over which its crowd arrives, in seconds, on the pulse. I propose from 45 minutes before
    the start to 10 minutes before (35 minutes), with the pulse's time at the span's start.
  - Keep the pulse in the reading until its span ends and a margin after for the walk off the first link, which the reading
    cannot know (five minutes).
  - Keep it out of `PER_STATION`'s count and `MOST`'s cut, so trains arriving at the same station do not push it out.
  - The ground's sentence is said while its pulses are sent, so it follows the span with no further change.
  - The contract's `Pulse` gains an optional `span`, with a bound in `validate.ts`: a change to `shapes.ts` for the
    orchestrating session to decide.
- **The page (R).**
  - Read `span` where a pulse gives one: spread its people over it, and over no less than the crowd needs at 0.85 to a place.
  - Do not skip such a pulse at 900 s past its time while its span lasts.
  - Let a ground's crowd and a vehicle's people share a stream: today a stream holds one pulse, the last, so the next train
    into Olympic Park would replace the crowd on every link it shares. The crowd needs a slot of its own, or the two summed.
  - `crowdsOn` already reads a stream's span, so it quotes the ground's words while its people are on the link once the two
    above are done.
  - Ignore a reading past its `until` (asked before).
- Sending the crowd as a chain of short pulses instead would need no change to the contract, but each would replace the one
  before on a shared stream and be replaced by the next train's, so it does not spare the page its change.


## 8 December 2026: the counters' sentence on C's table

The plan branch is merged in (f7981e3: C's counts follow-up at b32b046, Q's third and fourth rounds at b4a03f4, and what
the plan branch merged since); it merged with no conflict, and both cities' tests passed on it before anything of mine
changed.

**What the sentence reads** (9f3cccb, `tables.ts` `soundWeek`). `readTables` reads `shared/movement/<id>/counts.json` and
makes `Tables.week` of it:

- A live counter's mean for that day of the week and hour: Monday to Friday its site's `byWeekday`, the weekend its
  `saturday` and `sunday`.
- A feed's `sd` for the mode and hour of the week, from `sources`, as C's hand-over says to read it. It is taken as it
  is, measured from one as C measures it: the whole feed's, over every site, while the sentence takes counters with a usual
  of 20 or more (the same to 0.001 for the City's pedestrian counters and the count lines' walking, 0.016 wider at the
  median for their riding, up to 0.23 for Casey's). The sheet's "said when" says so.
- **The ids.** The store's entity for the City's counter 3 is `com-pedestrian-past-hour:3`; the table's site is
  `com-pedestrian-hourly:3`, and a count line has a site for each mode (`…:<id>:walk`). `soundWeek` finds a counter's site
  as `melbourne-sensors.ts` and `melbourne-counts.ts` do (`LIVE_FEED`, and the mode after the id where the table keeps
  one). A test checks that every live counter in the recorded store of 12:42 am finds its site and its feed's spread.
  Without this every lookup missed, and nothing would ever have been said.
- A counter whose means are not means, or a feed's spread that is not one, is left out and said once naming the file.
  Sydney's table, which has no live counter, gives no week and says nothing.

**What it says.** At 11 pm to midnight on Monday 7 December it says nothing. The 67 counters with a Monday mean of 20 or
more counted 9,996 people against 7,746, 29% more, where that hour's spread (0.355) asks for 71%. Against the weekday
mean the same night had been 28% fewer: Monday nights are quiet, as the review said. The same counts moved to a Friday
are said: "76 pedestrian counters counted 10,242 people from 11 pm to midnight, 62% fewer than the usual 27,073 for that
hour on a Friday." That is the sheet's example now, beside the real Monday's silence.

What the spread asks of the City's pedestrian counters, twice its `sd` and never under 15%, by hour of the week:

| | Weekdays | Weekends |
|---|---|---|
| midnight to 6 am | 34% (21 to 86%) | 42% (36 to 96%) |
| 6 to 9 am | 31% (19 to 40%) | 71% (37 to 118%) |
| 9 am to 6 pm | 24% (18 to 39%) | 32% (22 to 47%) |
| 6 to 9 pm | 38% (27 to 59%) | 51% (38 to 63%) |
| 9 pm to midnight | 70% (35 to 184%) | 75% (44 to 101%) |

So the sentence is mostly a daytime one: from 9 pm to midnight on a weekday a fall must be more than 70% at the median to
be said. C measured that an ordinary hour passes in about 5% of hours.

**Its cost** (node 22.23.1, `--max-old-space-size=640`, the review's `cost.mts`, three runs of each, against f7981e3):
Melbourne's `loadTables` takes 35 to 36 ms (27 to 28 before) and keeps 0.9 MB more heap (13.2 to 13.4 MB); a reading's
median is 6.7 to 7.1 ms (6.5 to 6.8); peak RSS 230 to 257 MB (233 to 247), within the spread between runs. Sydney's
`loadTables` reads its counts.json and finds no week: 26.5 to 30.6 ms (26.0 to 26.4), the same heap.

**`field_day.ts` on Q's merged judgement** (C's download of the City's hourly counts, read in place):

- 10 November, a Tuesday: in each hour from 7 am to 10 pm the field lay on the counter's side of one at 81 to 95% of
  counters (median 87%), its median distance from the counter's own ratio ×1.06 to ×1.12. It is the same hour for hour as
  at b459dba, before Q's rounds: on a day every counter counts, the mended judgement changes nothing here.
- 25 September (the Friday before the Grand Final) and 3 November (Melbourne Cup) are public holidays, and since 6a941c2
  the counters are left out of the field on one (their usual is a working day's): there is no field to set beside the 81
  to 98% of the first runs, which were made before that.

`sentence_examples.ts` gives the counters' example on the real table (the same counts moved to the Friday); its
argument parsing, which dropped the first file when `--live` was not given, is mended in the same commit.

My half of a ground's crowd for as long as it takes to leave is done in round 4 (the next section); the page's is R's.

## 8 December 2026: round 4

The plan branch at b1467a2 is merged in (cd64575): `sydney` at a72977d, S's names from the live feeds (6685a22), the
drawing's three changes (6cbb72e) and the fallback's sixth review. Each finding is a commit with a test that fails before it
(checked by putting back the files the commit changes). At b342cc5 both cities' suites pass (Sydney 549, Melbourne 711)
and the typecheck is clean. Nothing is pushed or merged; no key or `.env*` file was read; nothing asked a provider.

| Commit | What |
|---|---|
| 5b976b3 | A. A train counted only at a station on its line; its hold timed from the look that first showed its place |
| 74a9c76 | B. The fuller sentence counts every vehicle the feed showed on the line, and is said only past chance |
| 492081c | C. The counters' sentence id carries the counted hour's start |
| ecf1d79 | D. A history row ends at its block's end and one period more |
| f86d84d | A pulse gives the vehicle's report of its fullness, set against nothing |
| fc629f7 | The weather's figures are what the map draws |
| 3128ae3 | The fuller and the ground's sentences name their sources |
| 6bf6882 | The hour on the nights the clocks change |
| d841db4 | A new train id is taken for an ended one only where the two have as many cars |
| 3ed23a4 | A restart writes no second history row for its block; no reading runs past midnight |
| 33ba407 | The ground's crowd: `Pulse.span`, and outside `PER_STATION` and `MOST` |
| b342cc5 | The sheet (`sentences.html`) and `sentence_examples.ts` |

**A. Trains counted at stations they pass.** A train is counted at a station only where the station's entry lists its
line, or lists none (`Stations.linesOf`: a T1 by the lines beginning "T1 ", a Blue Mountains train by the feed's line,
"Blue Mountains Line", the Metro by its line less its label). Its hold is met once its place has stood in the feed 30 s
from the look that first showed it (`SEEN_HOLD`); the arrival keeps the report's time. When the watch first sees a train's
report it is 24, 50 and 144 s old (tenth, half, ninetieth), so a hold timed from the report met 45 s on the second look at
the same report. A report stands in the feed 20, 20, 40, 60 and 100 s (tenth to ninetieth); 30 s from the first look asks
that the place stand through two looks after it, which one stale report seldom does.

On the recording, 7:45 to 9:05 am on 8 December, against the timetable over the same minutes:

| | Arrivals, of timetabled | By station: 10th / 25th / 50th / 75th / 90th | At 1.5 times or more |
|---|---|---|---|
| The 166 stations trains alone serve, before (ced776d) | 3,748 of 3,447 | 0.87 / 0.97 / 1.05 / 1.20 / 1.44 | 15 (Macdonaldtown 54 against 14.6) |
| The same, now | 3,452 of 3,447 | 0.85 / 0.95 / 1.01 / 1.08 / 1.21 | 2: Homebush 38 against 20.8, Mortdale 21 against 13.7 |
| All 172 stations trains serve, now | 3,796 of 4,030 | 0.81 / 0.94 / 1.01 / 1.08 / 1.20 | the same two |

These are a test (finding A in `tests/hour-round4.test.ts`), on the recording's trains cut to a fixture
(`tests/fixtures/hour/sydney-trains-snapshots-0745.json.gz`, 345 KB, each report once with the frames it stood in).

- **Two reports at the place** are not asked. A train's next report lay within 10 m of its last in 798 of 17,454, so a
  train at a platform seldom gives two there: asking two leaves 111 arrivals of the 3,447 timetabled. At stations with
  short dwells it costs nearly every arrival.
- **What the transit adapters would need to give to settle it.** The trains' feed as `tfnsw-vehicles.ts` passes it on has
  no stop status, no trip and no vehicle id. Any one of these would do:
  - STOPPED_AT with the platform's stop id, as the Metro and light rail give: the arrival becomes a fact, and the hold is
    needed no longer;
  - the trip id, with the timetable's stop pattern: the stations it calls at, so none it runs through;
  - the vehicle or consist id (`vehicle.label`, which the adapter withholds for trains): the twin rule would go.
- **Melbourne** is left timed from the report, for you to decide. On its snapshots of 8 December (Metro Trains and V/Line,
  208 stations):

  | Rule | Arrivals, of timetabled | 10th / 25th / 50th / 75th / 90th | At 1.5 or more |
  |---|---|---|---|
  | As it stands | 5,046 of 4,929 | 0.69 / 0.90 / 1.05 / 1.20 / 1.45 | 19 |
  | 30 s from the look, as Sydney's | 4,378 of 4,929 | 0.58 / 0.72 / 0.92 / 1.04 / 1.30 | 9 |

  At the 19, 471 of 593 arrivals are Metro trains' holds, 111 passes, 11 V/Line's. They lie where trains run express past
  stations: Hawksburn, Toorak, Malvern; East Richmond, Hawthorn, Auburn, Canterbury; Middle and West Footscray, Seddon,
  Albion, Ginifer, St Albans, Ardeer. I take the tail to be trains held at signals by stations they run through, but I
  have not established it. Timing from the look halves the tail and loses a tenth of the arrivals: Victoria's trains
  report every 30 s, so a stop of less than that is then found only by passing. A stop status or the trip's stop pattern
  would settle it here too. (`meltrains.mts` in my scratchpad; not committed.)

**B. The fuller sentence's k of n.** `n` is every vehicle the feed showed on the line with a fullness in the last 20
minutes, at a stop or between stops, each once by its latest report; `k` is those at standing room only. Before, `n` held
only those that came to rest at one of the 69 bus stops in stations.json: route 616X at 8:40 am read "4 of 4" where the
feed showed 13 buses, 6 at standing room. It is said (`FULLER`) of 8 vehicles or more, where `k/n` is 30 percentage
points or more above the model's share, and where the chance that so many of `n` draws at the model's share (0.5% at
least) report standing room is 1% or less (`atLeast`). The comparison stays share against share.

Over the recording, a sentence for each line and block of 20 minutes:

| Rule | Said | Lines |
|---|---|---|
| Any count and margin (the model's share 15% or less over 40 arrivals, one vehicle or more at standing room) | 452 | 148 |
| 8 vehicles or more, any margin | 267 | 86 |
| 8, chance 1%, no margin | 25 | 12 |
| 8, 20 points, chance 1% | 16 | 8 |
| **8, 30 points, chance 1% (the rule)** | **8** | **5** |
| 8, 30 points, chance 0.1% | 6 | 3 |
| 8, 40 points, chance 1% | 4 | 2 |
| 10 or 12, 30 points, chance 1% | 5 | 2 |
| 5, 30 points, chance 1% | 26 | 15 |
| 3, 30 points, chance 1% | 29 | 17 |

The rule says it 8 times on 5 lines: 616X in each of the four blocks (first said at 8:16, 8:20, 8:40 and 9:00 am), 165X
at 7:56, 180X at 8:03, 379 at 8:24, 747 at 8:43. At 5 to 7 vehicles one vehicle moves the share by 14 to 20 points, half
the margin, so 8 is the least. On this recording the chance binds nowhere the margin does not (8 vehicles and 30 points
alone give the same 8); it binds where the model's share is near 15% and `n` is small: 4 of 8 at 15%, 35 points above,
comes 2.1% of the time by chance, and is not said.

**C. The counters' sentence id** is `movement:counters:<mode>:<the counted hour's start>`. The hour counted ends at the
last whole hour of the city's clock at or before the entity's time. A pedestrian counter is timed at its newest
quarter's end, so the old id, the entity's time less an hour, said the same words under T14:00, T14:15, T14:30 and
T14:45. The test times the recorded counters of 11 pm at each quarter and reads one id, T23:00.

**D. History rows.** A row written to history ends at its block's end and one period more, where it ended 30 s after
it was made; the store's reading still ends two periods after it is made. A reading, and its row, end at the city's
midnight at the latest, so the reading of 23:59:50 no longer says Friday until 00:00:20; and a server started again
within a block writes no second row for it (`historyOf` starts from the newest row's block).

What is left: `writeEvents` writes every 60 s at the phase the server started at, and a block's row is the reading of
the first write in it, made up to 45 s into the block, where the row before ends 15 s in. Where the server's minute falls
40 or 55 s into a block, playback finds no reading for 14 or 29 s once in each block; at 0, 5 or 20 s, none. An `until`
of the block's end, the write's minute and a period would close it. I kept to the rule as you gave it.

**The words.**

- A pulse gives the vehicle's report in a visitor's words, after "which reported" (`REPORTED`): almost no one aboard,
  many seats free, few seats free, standing room only, little standing room left, being full, taking no passengers.
  "Reported" marks it as the vehicle's, observed; nothing sets it against the usual. "Fuller than usual" or "emptier than
  usual" had been on 4,185 of the 5,805 pulses with a fullness on the morning of 8 December, 72%. Only three categories
  appeared that morning: many seats free, few seats free, standing room only.
- The weather's sentence gives the figures the map draws, the reading's multipliers, for the purposes the weather lowers,
  and is said only where one of them is 15% fewer or more; what holds follows without figures, the light named where it
  is not the hour's usual. At 5:55 am in 1 mm an hour it had said 23% fewer for commuting and errands where the map drew 4%.
- The fuller sentence's sources are its vehicles' feeds (`tfnsw-buses`); the ground's, the feed that gave the fixture,
  with the fixture as what it is based on. The model's share and the ground's capacity are named in the words.
- The hour as the clocks go forward reads "in the hour from 1 am" (it read "from 1 to 3 am"); as they go back, "in the
  hour from 2 am daylight saving time", then "in the hour from 2 am standard time" (the first read "from 2 to 2 am").
- Marks: the sheet gives each sentence its mark today and the one I propose. The fuller sentence: Observed (today
  Coincidence in the data). A feed impaired: Inferred (today Observed); silent, Observed. The weather's and the ground's:
  Simulated (today Inferred), which the feed has no mark for (`Observation.certainty`): the question is on the sheet for
  Viveka.

**The lesser findings.**

- The twin rule paired a new train id with one that ended anywhere in the station: 23 new ids stood a minute or more at
  Central uncounted, each taken for a train that ended on another platform. Pairing by platform cannot be asked: a train's
  reports at a station are signalling places along its platform, and a new id first stood within a metre of where an ended
  one last stood for 3 of 118 (most 50 to 230 m off). The feed gives each train's cars, and two trains of another length
  are two trains (d841db4): 9 new ids now stand uncounted at Central, which reads 233 arrivals against 229 timetabled (223
  before). A recording of history keeps no cars, and pairs by station as before.
- A restart and the reading at midnight: under D.

**The ground's crowd** (33ba407, my half). The contract's `Pulse` gains an optional `span`, in seconds, the time its
people take to leave the station from `t`; `validate.ts` bounds it at 1 to 7,200 s. A ground's pulse is timed 45 minutes
before the start with a span of 35 minutes (its people leave from 45 to 10 minutes before), and the reading sends it
until its span ends and five minutes more, to 5 minutes before the start, where it stopped at 19. It is outside
`PER_STATION` and `MOST`: two trains arriving at a ground's station after the crowd's time had pushed it out of the
reading. The page does not yet read `span`; that half is R's.

**Stations.** Rose Bay Wharf still has no entry in stations.json: its ferries were at STOPPED_AT there 31 times in the
recording, each an arrival lost. That is S's table.

**The sheet.** `sentences.html` is brought up to all of the above, each example rerun at b342cc5 and real where the
recording gives one: three real fuller sentences (616X, 379, and 747 at under 1%, so the made route 199 is gone), five
real pulses with a report, the weather's figures with a made dawn where the light lifts what the rain lowers, the ground's
crowd timed 6:45 pm with its span, the clock-change hours, each sentence's sources, and the marks.

**Under production's limits** (node 22.23.1, `--max-old-space-size=640`, the review's `cost.mts` on the snapshots of 8
December, real fullness in Sydney, the counters of 11 pm in Melbourne's store; the baked cities of the earlier rounds, M's
`movement.json` and N's `stations.json`, 364 and 1,327 stations drawn; three runs each, against cd64575, the round's start):

| | Sydney now | Sydney before | Melbourne now | Melbourne before |
|---|---|---|---|---|
| `loadTables` | 25 to 27 ms | 27 to 28 ms | 33 to 36 ms | 33 to 35 ms |
| The first reading | 68 to 73 ms | 66 to 69 ms | 61 to 67 ms | 64 to 69 ms |
| A reading, median | 12.6 to 13.5 ms | 11.7 to 12.4 ms | 9.2 to 9.8 ms | 8.9 to 9.5 ms |
| A reading, 95th percentile | 15.3 to 15.6 ms | 13.8 to 14.3 ms | 16.0 to 17.4 ms | 16.2 to 17.1 ms |
| A reading, longest after the first | 17.2 to 20.4 ms | 15.2 to 15.6 ms | 20.7 to 23.1 ms | 19.4 to 20.1 ms |
| Peak RSS | 153 to 167 MB | 152 to 161 MB | 168 to 179 MB | 168 to 172 MB |
| Peak heap used | 50 to 59 MB | 52 to 53 MB | 53 to 54 MB | 48 to 51 MB |
| The reading, mean | 63.9 KB | 60.6 KB | 49.9 KB | 49.9 KB |
| Pulses, most | 361 | 376 | 400 | 400 |

Sydney's reading takes about a millisecond more at the median: every fix with a fullness now feeds the fuller sentence's
reports, not only arrivals. It is 3 KB larger for the reports' words on more pulses, and carries fewer pulses for the
trains not counted off their lines. Melbourne's moves within the spread between runs.

**For the orchestrating session.** Whether Melbourne's trains' hold is timed from the look (A); whether D's `until`
should take in the write's minute; R's half of the span; Rose Bay Wharf for S; and the sheet to Viveka once this round is
reviewed.

## 8 December 2026: round 5

The plan branch at ba7adfc is merged in (9900638; here it changes `docs/ACTIVE_TRAVEL_PLAN.md` alone). Each mend is a
commit with a test that fails before it; the weather's, mended in round 4, has a test that fails where it is undone. At 1a1d860 both cities' suites pass (Sydney 569, Melbourne 726) and the typecheck is clean. Nothing
is pushed or merged; no key or `.env*` file was read; nothing asked a provider.

| Commit | What |
|---|---|
| 98fda5a | The weather's 15% taken on what the map draws, now tested |
| 03151cc | 1. The hold: 45 s from the first look, every train feed of both cities |
| a8d198b | 2. History's gap: a row kept ends two blocks and a period after its own block |
| 52a6547 | 3. The fuller sentence against the feed's own usual, and not said without it |
| b609a41 | 4. The ground's sentence leaves the feed with its crowd, 5 minutes before the start |
| 1a1d860 | 4. The sheet |

**The weather's 15%** (98fda5a). Drizzle of 0.2 mm an hour at 5:30 pm on 16 June 2027 is said: the rain alone takes 7% for
commuting and errands and 13% for leisure, and the dark brings what the map draws past 15%. The same drizzle at 8:30 am, in
the light, is not. The test fails where the 15% is taken on the weather's rows alone (`weather.walk.rows[k]`).

**1. The hold** (03151cc). Every train feed of both cities (`tfnsw-trains`, `tv-gtfsr-metro-train`, `tv-gtfsr-vline`) holds a
train's place 45 s from the look that first showed it. It is met at 45 s where the server looks every 15 s, and at 60 s
where the snapshots look every 20. At the stations trains alone serve, against the timetable over the same minutes:

| City | Recording (looks) | Arrivals, of timetabled | At 1.5 times or more |
|---|---|---|---|
| Sydney | 7 December, 8 am (15 s) | 2,333 of 2,564 (0.91) | 2 |
| Sydney | 7 December, 5 pm (15 s) | 2,326 of 2,586 (0.90) | 6 |
| Sydney | 8 December, 7:45 am (20 s) | 2,715 of 3,447 (0.79) | 0 |
| Melbourne | 7 December, 8 am (15 s) | 3,523 of 3,833 (0.92) | 8 |
| Melbourne | 7 December, 5 pm (15 s) | 3,083 of 3,390 (0.91) | 6 |
| Melbourne | 8 December, 7:45 am (20 s) | 3,295 of 4,929 (0.67) | 3 |

Where the server looks, a tenth of arrivals are missed and none invented: the count stays under the timetable's on every
recording. The 30 s of round 4 left 12 stations at 1.5 times or more on each of Sydney's recordings of 7 December (Homebush
39 against 15.7, Macdonaldtown 22 against 11.3), and fitted to the snapshots' 20 s looks it was met at 40 s there. The test
(`tests/hour-round5.test.ts`) pins all six counts, each with its interval between looks, from five new fixtures of the
trains alone (`tests/fixtures/hour/*-trains-*.json.gz`, about 1 MB, cut by `hour_fixtures.ts`).

**The tail that stays** is trains held by stations they run through: Homebush in Sydney; Malvern, West Footscray and Middle
Footscray in Melbourne on every recording; and Beaconsfield, which has no arrival at all, its trains placed 530 m from the
station's place, beyond its reach. All of it wants the trip's stop pattern, later work, not built here. What it needs on a
train's entity:

- From `server/src/adapters/transit/tfnsw-vehicles.ts` (`tfnsw-trains`) and `tv-vehicles.ts` (`tv-gtfsr-metro-train`,
  `tv-gtfsr-vline`): `props.calls`, the stations the train's trip stops at, as S's `stations.json` ids them (Sydney's
  parent stop ids, `214010` for Homebush; Melbourne's `vic:rail:BFD` for Beaconsfield). Each adapter reads the trip id
  (`v.trip`), looks it up in the timetable's `trips.txt` for the headsign (`to`), and drops it. The stop pattern is that
  trip's rows in `stop_times.txt` of the same GTFS, each stop where the train picks up or sets down (`pickup_type` or
  `drop_off_type` other than 1), taken to its parent station. Neither adapter reads `stop_times.txt` today (`_tfnsw.ts`,
  `_ptv.ts`): reading it for the train trips alone asks no provider anything more, but its memory under production's 640 MB
  is to be measured. On the snapshots of 8 December `to` was found on every report of Sydney's trains (47,828) and of
  V/Line's (4,444) and on 46,887 of Melbourne's Metro trains' 48,767, so their trip ids are the timetable's.
- Neither feed gives a train's stop or status: not one train report of either city on the snapshots carried one. The
  pattern is then the only way to tell a station a train calls at from one it runs through; the trip updates would be
  another request to each provider.
- Its size: a few dozen ids a train, at most 209 trains at once on Sydney's snapshots and 232 on Melbourne's. Kept off the
  frames sent to the page, or each frame grows by tens of KB.
- The reading then counts a held train only at a station in its `calls` (`Stations.linesOf` narrows the same way by line
  today), and may reach further for a station the trip calls at, which Beaconsfield's 530 m wants.

**2. History's gap** (a8d198b), the reviewer's way a. A row history keeps (`historyOf`'s `form`) ends two blocks and a
period after its own block: `until` is (the block's start + 3 blocks) + `PERIOD`, and its pulses are left out. Playback asks
for the context at the block's start (`/api/history/context`, `db.envAt`) and asks again only when it has moved more than 5
minutes from where it asked (`web/src/ui/clock.ts`), so the row it holds may be one block old when asked and five minutes
older when it asks again; it now always has a reading, at most about a quarter of an hour old (the reviewer's
`history-gap.mts`: drawn throughout, the oldest 879 s). Core and the page are unchanged. The test goes through the context
call as the page makes it, for each phase of the server's minute and of playback's start.

One trade: a row still ends at the city's midnight, as the reading does, because the page takes the kind of day from the
reading (`reading.day`), and a row of 11:55 pm carried past midnight would draw the day before's profile into the new day.
Once a night, then, playback just after midnight has no reading for up to about 10 minutes, until it next asks at five
past midnight or later and finds the new day's first rows.

**3. The fuller sentence** (52a6547) is said against what the feed itself usually reports for the line at that hour and kind
of day, as the counters' sentence is said against their usual, and is not said until a tally of that exists. It reads an
optional table, `shared/movement/<id>/feed-fullness.json` (`soundFeedFullness` in `tables.ts`; a row it cannot read is left
out and said once; without the file nothing is said, and nothing is logged). The shape the tally is to give:

```json
{ "from": "2026-12-08", "to": "2026-12-14", "sources": ["tfnsw-buses", "tfnsw-trains", "tfnsw-metro", "tfnsw-lightrail"],
  "rows": [ { "kind": "bus", "line": "616X", "day": "weekday", "hour": 8, "seen": 214, "standing": 31, "days": 5 } ] }
```

- `kind`: the vehicle's kind in the store (bus, suburban, intercity, metro, lightrail, tram, ferry).
- `line`: a bus's route number, its route id after the operator's prefix (`2504_616X` is `616X`, as the sentence groups a
  route's ids); any other vehicle's route id (`T2`, `M1`, `L4`, `BMT`).
- `day`: weekday, saturday or sunday by the city's clock, public holidays left out; `hour`: 0 to 23 by the city's clock.
- `seen`: in each block of 20 minutes from the hour (:00, :20, :40), every vehicle the feed showed on the line with a word
  of its fullness, once; summed over the hour's three blocks and every day of that kind the tally covers. This is how the
  sentence counts its `n`.
- `standing`: those of `seen` whose latest word in the block was `STANDING_ROOM_ONLY` (the sentence's `k`).
- `days`: the days of that kind on which the line was seen at that hour.
- `from`, `to` and `sources` are for the reader; the reading does not use them.

The rule once the table is there: 8 vehicles or more on the line in the last 20 minutes; `k` of `n` 30 points or more above
`standing` / `seen`; 1% or less the chance of so many at that share (0.5% at least); the usual over 3 days and 40
vehicles or more (`FULLER`). A week's tally gives weekdays only: its one Saturday and one Sunday are a day each, so the
weekend waits for a third week. The model's 15% cap is gone (a line whose vehicles usually report standing room 30% of the
time is said at 11 of 13), and so is the filter by the categories' meaning in people: a train that reports its fullness
counts as a bus does, where the tally has its line. Both facts are the feed's own words, so the sentence is marked
Observed, as the counters' are; it was Coincidence in the data while it set them beside the model. One line in `hour.ts`
if Viveka would rather it stayed so.

The words, proposed on the sheet: "Route 616X: in the last 20 minutes, 6 of 13 buses reported standing room only; usually
6% do at this hour on a weekday." "under 1%" and "none" as the share is. The older tests take a made-up usual at the model's
shares they were written against (`madeUpFullness` in `tests/_week.ts`).

**4. The ground's end** (b609a41). The ground's sentence was kept 90 s after the last reading that said it, as every
sentence is, so it stood in the feed to 3¼ minutes before the start while its crowd ended at 5 (the reviewer's
`span.mts`). It now expires at its pulses' end, the sheet's 5 minutes before the start; the test looks every 15 s from an
hour before and finds the sentence at exactly the looks whose reading carries the crowd.

**The sheet** (1a1d860). The fuller sentence is marked not said yet, with why: the model's share is our reading of
computed loads against seats, not what the vehicles report of themselves, so a count above it could be the feed's habit
and not the day's. Its examples are the snapshots of 8 December in the proposed words, made by `sentence_examples.ts`
(`liveFuller`) with S's model's shares standing in for the tally: the same 8 sentences on 5 lines as before. Route 747's
model has 0 at 8 am, which the old words gave as "under 1%"; the new give "none". Melbourne's row says the sentence is never
said there while no vehicle reports its fullness. A question asks Viveka whether the words read right.

**For the orchestrating session.** The trip's stop pattern, as above; the week's tally in the shape above, written to
`shared/movement/sydney/feed-fullness.json` (Melbourne's feeds report no fullness); the fuller sentence's mark, if Viveka
answers question 4 otherwise.
