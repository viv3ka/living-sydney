# Handoff: workstream D, transit

Branch `claude/melbourne-transit-06a3c4`, 4 December 2026, with B's survey branch (`claude/melbourne-sources-8fa9b8`) merged in
first. Not pushed, not merged, not deployed. No key was held: **the live feeds are built but have never been run against a real
reply.** Everything about them below that is not marked as checked is an assumption, and the last section says how to check it.

## What was built

**Server, all `where: 'AU-VIC'` and `requires: ['TRANSPORT_VIC_KEY']`** (dormant without it, and saying so in `api/sources`):

| Adapter | File | Feed (header `KeyId`) | Every | Kind on the map |
|---|---|---|---|---|
| `tv-gtfsr-metro-train` | `server/src/adapters/transit/tv-vehicles.ts` | `/metro/vehicle-positions` | 30 s | `suburban` (replacement buses: `bus`) |
| `tv-gtfsr-tram` | the same | `/tram/vehicle-positions` | 60 s | `tram` (new) |
| `tv-gtfsr-bus` | the same | `/bus/vehicle-positions` | 30 s | `bus` |
| `tv-gtfsr-vline` | the same | `/vline/vehicle-positions` | 30 s | `intercity` |
| `tv-gtfsr-alerts` | `server/src/adapters/transit/tv-alerts.ts` | `/{metro,tram}/service-alerts`, and the undocumented `/{bus,vline}/service-alerts` | 3 min | events `transit-alert`, `elevator-outage` |

Paths are under `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1`. All Victorian requests
in a process share one gate, two a second at most; the portal allows 20 to 27 a minute per feed and caches each answer 30 s. An
undocumented alert path that fails is left for an hour, and only the documented ones failing counts as the adapter failing.
Trip updates (`tv-gtfsr-trip-updates`) were not built; their record stays a candidate.

**The timetable, `server/src/adapters/transit/_ptv.ts`.** Names come from Transport Victoria's open timetable
(`https://data.ptv.vic.gov.au/downloads/gtfs.zip`, no key, CC BY 4.0, 275 MB, a zip holding one `google_transit.zip` per mode
folder; the outer zip has zip64 records). The server keeps it in `data/<id>/ptv-gtfs/gtfs.zip` (the history folder, never the
repository), streams it to disk, asks again every twelve hours with If-Modified-Since, and waits ten minutes after a failed try.
Only a feed with its key polls, so without a key nothing is downloaded. It reads routes, trips and stops from folders 1 (V/Line),
2 (Metro Trains), 3 (tram), 4 (metropolitan and town bus), 6 (regional bus) and 11 (SkyBus), never `stop_times.txt` or
`shapes.txt`: 1,031 routes, 474,469 trips, 23,151 stops in or near the box, in 1.6 s with a peak of 285 MB in a process of its
own (measured on the 3 December build). How a vehicle is named:

| | Label (key of its track) | Title in the panel | Above it | Example |
|---|---|---|---|---|
| Metro train | line, `Frankston` | `Frankston Line` | Metro Trains | toward Flinders Street, at "Flinders Street Station" |
| Replacement bus (`-R` routes) | `Frankston Line replacement bus` | the same | Metro Trains | |
| V/Line | corridor, `Ballarat` (also the Ararat and Maryborough trains: the timetable groups them so) | `Ballarat Line` | V/Line | toward Southern Cross |
| Tram | route, `96` | `Route 96` | Tram | toward East Brunswick, at "Glenferrie Rd/Wattletree Rd (stop 45)" |
| Bus | `Route 200` (props.route is the route id, `14-200-aus-1`) | `Route 200` | Bus | toward Bulleen Terminus |
| SkyBus | `SkyBus - Melbourne Airport - Melbourne City` | the same | SkyBus | |

A vehicle is found by route id, then by trip id, then by a key that route and trip ids share (`idKey`: `aus:vic:vic-02-ALM:` and
`02-ALM--1-T2-2302` give `2:ALM`; `14-200-aus-1` and `14-200--1-MF10-200570` give `bus:14-200`; `21-695-F-aus-1` and
`21-695-F-1-Sat1-10` give `bus:21-695-F`; `11-SKY-vpt-1` and `100.T0.11-SKY-vpt-1.1.H` give `11-SKY-vpt-1`), then by a bare code
or line name in the train and tram feeds. A vehicle that still matches nothing is shown anyway, in its mode's colour with the code
from its ids, and the adapter logs how many there were. Positions older than 10 minutes or more than 0.03° outside the box are
dropped; `t` is the vehicle's own report time, or the feed's.

**Alerts.** Decoding is Sydney's, moved unchanged from `tfnsw-alerts.ts` into `_gtfs.ts` (`EFFECT`, `CAUSE`, `text`, `headline`,
`severity`), which `tfnsw-alerts.ts` now imports. Train and tram alerts are kept even when they name no line or stop (both
networks are in the city); bus and V/Line alerts only when they name a route or a stop in the city. Severity is GTFS-realtime's
`severity_level` where the feed gives one, otherwise Sydney's rule. `props.routes` holds the keys the vehicles carry
(`Frankston`, `96`), which the insight rules match alerts by.

**Route shapes, `server/src/adapters/transit/_shapes.ts`** (a Melbourne branch; Sydney's and Boston's paths are as they were).
`CITY=melbourne npx tsx server/src/adapters/transit/_shapes.ts .geo/melbourne/misc/gtfs.zip`, which `tools/bake.sh` runs when
`TRANSIT_SHAPES` is set, needs no key. It keeps the timetable in `.geo/melbourne/misc/ptv-gtfs.zip`, asks again with
If-Modified-Since each run, and writes:

- `data/melbourne/transit-shapes.json`: **777,806 bytes, 70 alignments** of 47 lines: 18 Metro Trains lines (30 alignments,
  type `suburban`, City Circle and Flemington Racecourse included), 5 V/Line corridors (7, `intercity`) and 24 tram routes (33,
  `lightrail`, so `tools/bake/shapes.py` reads their bridges and tunnels from OSM tram track, not from the City Loop's). Each
  line's shapes busiest first, clipped to the box with a 0.03° margin, near-duplicates within 70 m dropped. `data/` is ignored
  by git, as Sydney's shapes are; the bake makes the file.
- `.geo/melbourne/misc/gtfs.zip`: **15.3 MB, a flat GTFS of the 527 bus routes that enter the box** (520 metropolitan and town,
  2 regional, 5 SkyBus; 1,867 shapes, 222,419 trips), because `shapes.py` reads a city's buses from that file and cannot open a
  zip of zips. For each route and direction it keeps the four busiest shapes, as `shapes.py` chooses them, and the trips that use
  them, rows copied from the timetable.

It took 8.6 s with a peak of 1.0 GB on this machine.

**Client.** A new entity kind, `tram`, in `MOVING` and `RAIL` (`shared/model.ts`). See "What the client now draws".

**Other files.** `registry/melbourne/transit.json`: the five adapters' records name their adapter and say what is built and what is
unverified (`replaces`, `match`, `adapterWork` dropped, the survey's findings kept); `ptv-gtfs-schedule` is now `baked`, with the
whole-file read as its test. `shared/cities/melbourne.json`: `"transit": "Transport Victoria"`. `.env.example`: the
`DATA_DIR=data` line is gone (each history lands in `data/<id>`), and a Melbourne block names `MELBOURNE_PUBLIC_URL`,
`TRANSPORT_VIC_KEY` and `EPA_VIC_API_KEY` (F's), empty. `docs/ADAPTERS.md`: `line` and `service` added to the transit props.
`server/src/intel/rules.ts`: the thin-service insight says "trams" and "on Route 96" for trams; its wording for trains is as it was.

## How it was checked

- `npm run typecheck` clean. `npm test` (Sydney, with Sydney's baked city cloned from the main checkout's `web/public/city` into
  `web/public/sydney/city`): 121 passed, 4 skipped, including "loads the sources Sydney ran on 4 December 2026, and no others" and
  a new test that Sydney's layer list is exactly what it was. `CITY=melbourne npm test`: 87 passed, 38 skipped.
- `tests/vic-transit.test.ts`, on **real** timetable rows (`tests/fixtures/melbourne/ptv-gtfs.*`, cut from the download): names,
  kinds, services and track keys for 11 routes across all six folders; every fixture trip finds its route from its id alone; a zip
  of mode zips is read into one index; the bake's zip writer round-trips. Where a cached copy of the whole timetable exists
  (`.geo/melbourne/misc/ptv-gtfs.zip` or `data/melbourne/ptv-gtfs/gtfs.zip`) it also checks that **all 474,469 trips** and all
  1,031 routes find their line from the id alone (this found the `695F` ids, now handled), that no two modes share a track key,
  and the hand-checked routes below.
- The realtime tests use **constructed** feeds (`tests/fixtures/melbourne/tv-gtfsr.CONSTRUCTED.json`, labelled so in the file, the
  README and every test name): VehiclePositions and Alerts written from the GTFS-realtime reference's fields, with real ids, encoded
  to protobuf in the test. They check the mapping, not Transport Victoria's feeds.
- **By hand, against Transport Victoria's route pages** (transport.vic.gov.au, read 4 December 2026), every stop the page lists was
  found by name in the timetable, and its distance to our shape measured:

  | Route | Page | Name on the page | Stops | Distance to our shape |
  |---|---|---|---|---|
  | Frankston line | `/route/6/frankston-line` | Frankston Line | 32 of 32, Frankston to Flinders Street via the City Loop | median 1 m, worst 8 m |
  | Tram 96 | `/route/1041/96-east-brunswick-st-kilda-beach` | 96 East Brunswick - St Kilda Beach | 39 of 39 | median 2 m, worst 3 m |
  | Tram 109 | `/route/722/109-box-hill-port-melbourne` | 109 Box Hill - Port Melbourne | 55 of 55 | median 4 m, worst 7 m |
  | Tram 1 | `/route/721/1-east-coburg-south-melbourne-beach` | 1 East Coburg - South Melbourne Beach | 47 of 47 | median 3 m, worst 12 m |
  | Bus 200 | `/route/15650/200-city-queen-street-bulleen-via-kew-junction` | 200 City (Queen Street) - Bulleen via Kew Junction | 58 of 58 | median 6 m, worst 9 m |

  The names agree with ours (the timetable leaves "(Queen Street)" out of route 200's long name; the map says "Route 200"). The
  bus distances are to the shapes in the bus GTFS written for the bake.
- The bus GTFS opens with Python's `zipfile` and `csv` the way `shapes.py` reads it: 527 routes, 1,867 route, direction and shape
  combinations, no shape missing. `shapes.py` itself was not run (no bake here).
- The server ran for a few seconds on port 8821 (`CITY=melbourne PORT=8821`, `DISABLE_ADAPTERS='^(?!tv-)'` so that no other
  provider was asked anything): `api/health` 5 sources, `api/sources` and `api/snapshot` show all five as `dormant`,
  `missing: ["TRANSPORT_VIC_KEY"]`; nothing was downloaded. Stopped.
- **Not seen on screen.** There is no baked Melbourne in this worktree and no key, so no tram has been drawn yet: what the client
  draws (below) is checked by type, by the layer tests and by reading the code, not by looking.

## What waits on the key

Unverified until a key is used: that the live feeds answer at these paths with header `KeyId`; that their route and trip ids are
the timetable's (GTFS-realtime requires it, nobody here has seen it); what the bus and V/Line alert paths return; what vehicle
labels hold (shown as "Train", "Tram" or "Bus" in the panel, as given); whether trams report occupancy (the portal said in
September 2025 that it was removed "until a later date") and stop ids (only while at a stop, it said). With `TRANSPORT_VIC_KEY` in
`.env`:

```
CITY=melbourne npm run probe -- '^tv-gtfsr' 600 --full
```

The first run downloads the timetable (275 MB) into `data/melbourne/ptv-gtfs/` before any feed is read, hence the long wait.
Look for: each adapter `ok` with entities of the right kinds (`suburban`, `tram`, `bus`, `intercity`); no line saying "N of M
vehicles on no route in the timetable" (if there is one, its example shows the live id format, and `idKey` in `_ptv.ts` needs
it); the alerts adapter's events, and whether the bus and V/Line paths answered or were "not asked again for an hour". Then
record what was seen in each record's `tested` in `registry/melbourne/transit.json`.

**Checked on 7 December 2026**, with Viveka's key, a quarter past midnight on a Monday: every feed answered at these paths with
`KeyId`, and every vehicle in the box was named from the timetable (no "on no route" line). Bus route ids are bare numbers
(`907`), so buses are found by trip id; some train trip ids (`vic:02SUY:_:H:vpt._Sunbury_Z559_20261206`) are not in the
timetable, so those trains show no destination. The tram label is the class (`C1`) and the id the fleet number (`3020`): the
panel now shows the number, with the class as its fleet. The bus and V/Line alert paths answer 403 and are no longer asked.
What was seen is in each record's `tested`.

## What the client now draws

- **Trams** are their own kind, `tram`, in their own layer, **Trams** (green `#78BE20`, the train icon, offered only in
  `AU-VIC`), drawn with the `tram` model (Sydney's 33 m low-floor car) as one car in the route's own colour, on the route's track
  from the baked shapes. The panel says "Tram" above "Route 96", then Toward, the stop with its number, and the fleet number as
  "Tram". Search lists them as "Route 96 to East Brunswick".
- **Metro trains** and **V/Line** stay in the Trains layer, as single-deck trains (the `metro` model; Sydney's are double-deck):
  six cars for Metro, three for V/Line, unless a feed says otherwise. The panel names the operator, "Metro Trains" or "V/Line".
- **Buses** are Sydney's buses; SkyBus and replacement buses say so above the title.
- `Layer` gained `where` (the same places as an adapter's), so Sydney's layer list is unchanged and Melbourne's has no empty
  "Metro & light rail" (now `boston` and `AU-NSW` only). The panel's kicker reads a vehicle's `props.service` before the kind's
  default; no Sydney adapter sets it.
- Not done: no tram icon of its own (a new icon would change Sydney's icon atlas); one tram length for every class (Melbourne's
  run from about 15 to 33 m); no tram class from the fleet number, since the labels' form is unknown.

## For integration

- C's bake (`tools/bake/cities/melbourne.py`, commit `93669c1` on `claude/melbourne-bake-6e084c`) sets
  `TRANSIT_SHAPES = CITY.get('transit') == 'Transport Victoria'` and lists no `gtfs.zip` in `MISC`. The flag turns on by itself
  once this branch, which adds that key to `shared/cities/melbourne.json`, is merged; `bake.sh` then fetches and writes both files
  above. Without this branch the flag is off, and rightly: there `_shapes.ts` has no Melbourne path and, finding no `transit` key,
  would take Boston's and write the MBTA's shapes into `data/melbourne/transit-shapes.json`. With it, Melbourne is chosen by
  `stateCode` (`AU-VIC`), whatever `transit` says. Notes for C are in the shared notes folder, `transit-D.md`.
- On the server the timetable lives in the history volume (`melbourne-data`), 275 MB, replaced in place when Transport Victoria
  publishes a new one (weekly or so).
- The old `.env.example` line `DATA_DIR=data` is gone; a real `.env` that still has it keeps both cities in one folder, which the
  history's city mark refuses (`tools/migrate-checkout.sh` says what to do).
