# Hand-over: Melbourne's roads, warnings and street sensors (workstream E)

Written on 4 December 2026 at the end of workstream E of `docs/MELBOURNE_PLAN.md`, on branch
`claude/melbourne-roads-warnings-75beec` (not pushed), which starts from workstream B's survey.

## What was built

Six adapters, all marked for Victoria or Melbourne, so Sydney loads none of them (the city test's list of Sydney's sources
is unchanged and passes):

| Adapter | File | Where | Key | What it gives |
|---|---|---|---|---|
| `vicemergency` | `server/src/adapters/civic/vicemergency.ts` | AU-VIC | none | fires in vegetation, warnings, the Bureau's warnings, calls for SES help |
| `cfa-fire-danger` | `server/src/adapters/env/cfa-fire-danger.ts` | AU-VIC | none | the `fireDanger` reading; events for a total fire ban or an Extreme or Catastrophic rating |
| `tv-unplanned-disruptions-road` | `server/src/adapters/roads/vic-disruptions.ts` | AU-VIC | `TRANSPORT_VIC_KEY` | crashes, hazards, closures, towing jobs |
| `tv-planned-disruptions-road` | same file | AU-VIC | `TRANSPORT_VIC_KEY` | roadworks and events, with tonight's shift as start and end |
| `com-pedestrian-past-hour` | `server/src/adapters/roads/melbourne-sensors.ts` | melbourne | none | 99 pedestrian counters: newest quarter-hour, each way, last hour, the usual |
| `com-parking-bay-sensors` | same file | melbourne | none | free and occupied bays per block |

Each exports a pure per-item function (`incident`, `warning`, `bureau`, `calls`, `day`/`danger`, `unplanned`, `planned`,
`recurrence`, `timetable`, `pedestrians`, `parking`), tested in `tests/vic.test.ts` (30 tests, run with `CITY=melbourne`).

### VicEmergency

One file (`emergency.vic.gov.au/public/osom-geojson.json`) every two minutes, into the kinds Sydney's fire, flood and storm
feeds use, so the Weather alerts layer and the rules take them as they are:

- **Incidents:** fires in vegetation (bush, grass, scrub, forest, haystack, crop, stubble, burn-off) and planned burns inside
  the map. Fires that are out ("Safe"), and fires in houses, buildings, vehicles and rubbish, road accidents, rescues and
  other triple-zero calls are left out. Title `Grass fire, Watsonia (going)`; severity 1 while going.
- **Warnings** whose area touches the map, at the Australian Warning System's level (Advice 1, Watch and Act 2, Emergency
  Warning 3, community information 0), kind `flood`, `emergency-alert` or `weather-alert`. A bushfire or grassfire warning
  at Watch and Act or above within 75 km of the map's edge is mentioned without a position, measured from the edge as
  `nsw-warnings.ts` does: `Watch and act: bushfire, Warburton, 62 km east of Melbourne (prepare to leave)`.
- **The Bureau's warnings** that VicEmergency carries, when their area touches the map, as weather alerts.
- **Calls for SES help** (fallen trees, building damage, flooding, storm damage, landslide) counted by suburb and kind:
  `Fallen trees: 4 calls to the SES, Brighton`, severity 1 from five calls. Each call is someone's address, so none is
  placed on its own.

Privacy, as the brief asked: anything from a triple-zero call or an SES request is named by its suburb and placed to two
decimal places (about a kilometre), never its street; `cap.contact` (a named staff member's email address) is never read;
phone numbers and email addresses are cut from warning text (`hush`, which also catches 1800 and 13 numbers). The tests
check each of these on the sample's own features.

### CFA fire danger

`https://www.cfa.vic.gov.au/cfa/rssfeed/tfbfdrforecast_rss.xml`, every 30 minutes, for `fireDistrict` = `Central` (added to
`shared/cities/melbourne.json`). The reading (`fireDanger`: district, today's and tomorrow's rating, bans) and the events
have the shapes `nsw-rfs-fire-danger` gives Sydney: a ban today (severity 2) or tomorrow (1), an Extreme or Catastrophic
rating today (2 or 3) or tomorrow (1). Its time is the Bureau forecast the ratings were made from; older than 30 hours, it
throws.

**Why this form:** CFA lists this file, with the per-district files, on data.gov.au in the dataset "CFA data feeds for
Incidents, Total Fire Bans & Fire Danger Ratings and latest news", published by the Country Fire Authority under CC BY 3.0
AU. That is the form the licence covers. Its feeds page asks for links back to CFA, so every event links to CFA's ratings
page, and the ratings are quoted, not reworded. VicEmergency's `conditions` block carries the same ratings without a
licence of that kind, so it is not used for them.

### Transport Victoria road disruptions (dormant until the key is set)

Both adapters stay dormant without `TRANSPORT_VIC_KEY` (sent as the header `KeyId`; the unplanned path needs its `/api`
prefix). No reply has been seen, so they are built from the two OpenAPI files and from the wording of the keyless VicTraffic
file, which shows the same register's records; the tests say so. Conventions as Sydney's Live Traffic: a crash is `Crash`
by road, cross street and suburb, and its description keeps only the sentences that name no party (person, rider, driver,
truck, car and so on); a towing job keeps road and suburb, placed to about 100 m; an unplanned closure is severity 2 for
its first two days, 1 after, 0 for an emergency-access track. Planned work is severity 0 unless it shuts a carriageway (not
a ramp) during the shift under way, and while a shift is under way its start and end are that shift's. The shift comes from
the timetable the registers write into descriptions ("during the following times: Weekdays 8:00 PM to 5:00 AM", seen in
the VicTraffic file), else from the `recurrences` fields read by their names, else from the overall dates.

**Check on the first keyed run:** that `eventType`, `eventSubType`, `impact.impactType` and `status` use the words the
VicTraffic file uses; what `daysDuration` and `duration` mean in a recurrence (the documentation PDF answers 409); which
paging the planned feed uses (the adapter follows `nextPageDetails` when it is there and page numbers otherwise); whether
`limit` above 100 is allowed on the unplanned feed.

**Checked on 7 December 2026** with Viveka's key (the records' `tested` say more). The words match VicTraffic's. Unplanned: three
pages of 100, Melbourne times without a zone, status Active or Reopened; a Reopened record is over though its impact still says
lanes closed. Planned: 22 pages of 500, paged only by the `NextPageToken` header, oldest first, so the old cap of ten pages
missed the newest work; status Pending (a permit, 10,149) or Active (work started, 802). Read as before, the permits put 1,170
roads "closed" at midnight; now only Active work is under way, a Pending record shows only before its start, a closure of many
months with no shifts is severity 0, segments repeated in the same words show once, and only a job's busiest road is lifted to
severity 1 (13 closures at midnight that night, from 13 jobs, where the segments alone gave 46).

### City of Melbourne street sensors

Both from the City's Opendatasoft portal (CC BY 4.0), asked for sums and filters rather than rows.

- **Pedestrian counters** (layer "Pedestrian counters", Streets group, note "delayed"): each sensor's newest complete
  quarter-hour (both ways and each way), its newest complete clock hour, and the usual for that hour: the mean over the same
  weekday in the last eight weeks from the hourly history (`com-pedestrian-hourly`, one aggregate query a day), shown only
  when at least six of the eight days counted. The table is loaded in batches 40 to 55 minutes behind, cut at any minute,
  so only quarters and hours it holds every minute of are used, and the entity's time is the end of the quarter. The item
  panel read, for Melbourne Central at 5:38 pm: `4:45–5 pm 561 people; Heading north 258; Heading south 303; 4–5 pm 2176;
  Usual, Fridays 4–5 pm 2176`. A sensor with no counts in the table's sixteen hours is left off.
- **Parking bays** (the existing "EV charging & parking" layer, a P with a ring for the share of bays free): per block, the
  road segment from the bay register ("Exhibition Street between Little Collins Street and Bourke Street") or, for bays the
  register does not place, the parking zone on the signs. A bay counts only if its status changed in the last day **and**
  its row came in the newest batch: `lastupdated` turned out to be the batch a row came in, not the dataset's refresh, and
  rows behind a relay that has stopped keep their last state with an older batch time (235 rows last came on 10 November).
  A block is shown only when at least half its bays report, so a ring never stands for one bay in twenty. Never bay by bay.

Both can be shown truthfully, so both are on the map; neither needed the "reading without display" fallback. Not seen in
the browser: Melbourne has no baked city on this branch, so the layer, glyphs and panel were checked through the API and
the tests, and the two new glyphs drawn on their own.

## How it was verified

- `npm run typecheck` passes; `npm test` (Sydney, with Sydney's baked city cloned per `docs/CITIES.md`) passes 109 tests,
  29 skipped; `CITY=melbourne npm test` passes 100, 38 skipped. The registry test still lists Melbourne's records without
  adapters as a to-do, as before.
- **Live, on port 8822** (`CITY=melbourne`, only these six adapters, 06:38 to 06:44 UTC, restarted once):
  `vicemergency` ok, 2 events (`Fallen trees: 1 call to the SES, Bentleigh East`; `… Brighton`), no warning touched the
  map; `cfa-fire-danger` ok, 0 events, reading Central "no rating" today and tomorrow, no bans, forecast issued 05:30 AEDT;
  `com-pedestrian-past-hour` ok, 99 counters, newest quarter ending 06:00 UTC; `com-parking-bay-sensors` ok, 237 blocks
  (190 road segments, 47 zones) from 2,967 reporting bays, 1,516 free and 1,451 occupied (262 blocks before the half rule,
  which was added after the first run showed a block with 1 of 20 reporting); both `tv-…` adapters `dormant`, missing
  `TRANSPORT_VIC_KEY`. Stopped at 06:44 UTC.
- Read for sense: the two SES events, the CFA reading, four pedestrian counters and four parking blocks (above).
- Privacy scan of everything these sources published (363 items in the first run, 338 in the second): no email address,
  no phone number. The only street numbers
  are in the City's own names for its counters, which are mounted on buildings (`Pedestrian counter, 368 Elizabeth
  Street`); no event names a street from a triple-zero call or an SES request.

## Choices for Viveka

1. **VicTraffic's keyless file** (`api.traffic.transport.vic.gov.au/disruptions`, record `victraffic-disruptions`, left
   `verified`). It carries the same records as the keyed APIs, unplanned and planned, for Victoria and the neighbouring
   states, with no key, but publishes no terms. Building on it would give Melbourne its road layer today without waiting
   for the key. As briefed, nothing was built on it. If Transport Victoria confirm it may be used, an adapter is a small
   change: the per-item functions here already speak its vocabulary.
2. **EMV's go-ahead for VicEmergency.** The copyright page licenses the content "as an information source in relation to
   emergency incidents and activities", which this is; EMV's emergency-data notice asks for a link to the notice and the
   time of the last update to be shown. Each event links to VicEmergency and carries its time; the notice link is not in
   the About panel yet. Asking EMV (or requesting the CAP-AU feed for developers) would settle it.
3. **The parking layer's default.** It sits in "EV charging & parking", off by default as in Sydney. Melbourne has 237
   blocks of live parking and (so far) no EV source; switching the layer on by default for Melbourne would need a per-city
   default, which I did not add.

## Changes outside this workstream's own files

- `web/src/live/layers.ts`: an optional `cities?: string[]` on `Layer`, one Melbourne-only layer ("Pedestrian counters",
  sources `/^com-pedestrian/`) right after `counters`, and one line after the list that removes layers meant for other
  cities. Sydney's layer list is unchanged (a test checks it has no `people` layer).
- `web/src/live/world.ts`: two icons appended at the end of `ICONS` (`walk`, `P`; every existing icon keeps its place in the
  atlas, still four rows), and for entities of kind `parking` the P icon, a smaller mark and a ring for the share free.
  No Sydney or Boston adapter makes `parking` entities.
- `server/src/intel/rules.ts`: the storm rule also counts calls for SES help (`props.sesCalls` on emergency alerts in the
  last 12 hours, from three calls): `Windy coincides with 4 calls for help to the SES.` Sydney has no such events, so its
  storms read as before. Workstream F changed a different line of the same file (the tide turn).
- `shared/cities/melbourne.json`: only `"fireDistrict": "Central"`, after `nemRegion`.
- `registry/melbourne/env.json` (F's file) holds `cfa-fire-danger`: left `verified` here. **On merge, mark it
  `integrated` with `adapter: server/src/adapters/env/cfa-fire-danger.ts`** and drop `replaces`, `match`, `adapterWork`.
- New fixtures in `tests/fixtures/melbourne/streets/` with their own README (replies to the adapter's own queries), so
  B's README is untouched.

## Registry

`registry/melbourne/civic.json`: `vicemergency` integrated. `registry/melbourne/roads.json`: `com-pedestrian-past-hour`,
`com-pedestrian-hourly` (as the usual) and `com-parking-bay-sensors` integrated; `tv-unplanned-disruptions-road` and
`tv-planned-disruptions-road` needs-key with `activation: TRANSPORT_VIC_KEY`. Each names its adapter and has lost
`replaces`, `match` and `adapterWork`, as `docs/ADAPTERS.md` asks. `victraffic-disruptions` is unchanged.

## Not done, and worth doing next

- VicEmergency's `conditions` block also gives heat health warnings and thunderstorm asthma by district; their vocabulary
  ("Not Declared", "Minor") was only seen at rest, so they are not read.
- `com-transport-activity-counts` (the City's hourly counts of cyclists, scooters, cars and people by computer vision) is
  the natural third street sensor; its newest rows have no geometry, so positions must be joined from older rows.
- The keyed road adapters need one run with the key to confirm the field words (above).
