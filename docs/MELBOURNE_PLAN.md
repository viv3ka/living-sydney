# Living Melbourne: the plan

Goal: a second city, **Living Melbourne**, served at `https://allthethings.wiki/living/melbourne/` beside Living Sydney, from the
same server and the same repository. Written 4 December 2026. Each numbered workstream below is one session's job.

## Decisions already made

1. **One repository, many cities.** Sydney was made by forking Boston, and every fix since has had to be made in one place only
   because Boston was left behind. Two live cities cannot work that way. This repository learns to hold several cities and to
   build and run any one of them, chosen by a setting (`CITY`). Sydney is the default: with nothing set, everything behaves
   exactly as it does today.
2. **Sydney is live and must not change.** `https://allthethings.wiki/living/sydney/` is public. No workstream deploys, and no
   workstream may alter what Sydney shows or loads. Deployment is the last step and is done from the integration session.
3. **Same server.** Melbourne runs as a second app container on the existing Vultr machine (2 GB; Sydney's app holds about
   300 MB), behind the same Caddy, which already strips a path before the app sees a request (`deploy/Caddyfile.path`). The page
   asks for everything relative to its own address, so the app needs no knowledge of `/living/melbourne`.
4. **The map.** Start from these bounds: south −38.16, west 144.60, north −37.58, east 145.40 (about 70 km by 64 km): Werribee
   to the Dandenong Ranges, Tullamarine to Frankston, with the head of Port Phillip. Centre on the city (−37.8136, 144.9631).
   The bake workstream may move an edge for a stated reason; it is one file.
5. **Names.** City id `melbourne`; files `shared/cities/melbourne.json`, `tools/bake/cities/melbourne.py`,
   `registry/melbourne/`; environment variable `CITY=melbourne`. The foundation workstream owns the mechanism and may refine these
   names, and says so in `docs/CITIES.md`, which every later workstream reads first.

## What was checked on 4 December 2026

| Source | Answer |
|---|---|
| VicEmergency incidents and warnings, `emergency.vic.gov.au/public/osom-geojson.json` | open, no key |
| CFA fire danger ratings and total fire bans, `cfa.vic.gov.au/cfa/rssfeed/tfbfdrforecast_rss.xml` | open, no key |
| City of Melbourne open data (hourly pedestrian counters, parking bay sensors, microclimate sensors), `data.melbourne.vic.gov.au/api/explore/v2.1` | open, no key |
| Timetables for every mode, `data.ptv.vic.gov.au/downloads/gtfs.zip` | open, no key, 275 MB, refreshed the day before |
| Transport Victoria GTFS-realtime and road disruptions, `api.opendata.transport.vic.gov.au` | answers 401: needs a free key |
| EPA Victoria air monitoring, `gateway.api.epa.vic.gov.au` | answers 401: needs a free key |
| OpenStreetMap extract (BBBike Melbourne), Vicmap services (ArcGIS) | reachable |

Nothing else here is verified. Each workstream confirms its own sources against the live service before building on them.

## What Sydney runs, and what Melbourne needs in its place

Sydney loads 51 sources. They fall into three kinds:

- **Tied to New South Wales, to be replaced:** `tfnsw-trains`, `tfnsw-metro`, `tfnsw-lightrail`, `tfnsw-buses`, `tfnsw-ferries`,
  `tfnsw-alerts`, `livetraffic-hazards`, `nsw-rfs-incidents`, `nsw-rfs-fire-danger`, `nsw-ses-warnings`.
- **General, but steered by the city's settings, to be given Melbourne's:** `aircraft` (airport, `carriers`), `sea-state`
  (harbour, tide lag), `sea-temp` (normals in `shared/sea-normals.json`), `portwatch` (`ports`), `aemo-grid` (`nemRegion`, here
  `VIC1`), `ioda` (`iodaRegion`), `ripestat-bgp` (`networks`), `wspr` (`radioGrid`), `asos`, `radiosondes`, `peeringdb`.
- **General, working from the bounds alone:** weather, air quality, `sensor-community`, `inaturalist`, `sea-mammals`,
  `openwaters`, `osm-changesets`, `wikipedia-edits`, the sky and space sources, and those waiting on keys (TomTom, HERE, OpenAQ,
  eBird, Ticketmaster, PredictHQ, PurpleAir, Open Charge Map, Cloudflare Radar).

Melbourne also has things Sydney lacks, worth having because they are open and live: trams (about 500 of them), the City of
Melbourne's pedestrian counters and parking bay sensors, and the council's own open building heights.

## Workstreams

Two waves, then integration. A wave starts when the one before it has finished and been checked.

### Wave 1 (in parallel)

**A. Foundation: one repository, many cities.** The mechanism, and proof that Sydney is untouched by it.

- A city is chosen by `CITY`, at build time for the page, at run time for the server, and in the bake. Unset means Sydney.
- Each city has its own definition (`shared/cities/<id>.json`), bake settings, source registry (`registry/<id>/`), baked city,
  bake caches, history database and route shapes, so two cities can be built and run on one machine without touching each other.
- Adapters say where they belong, so that adding a city never means editing another city's list. Today Sydney's definition
  carries a `retired` list of 127 of Boston's adapters; a third city must not need a longer one.
- Tests run for either city (`npm test`, `CITY=melbourne npm test`); tests that speak of Sydney's places run only for Sydney.
- The Docker image is built for one city; the compose file runs Sydney as it does now (same service, volume and image names, so
  the live deployment carries on) and can add Melbourne beside it; Caddy routes `/living/<city>/` to each; `deploy/push.sh`
  sends each city's packed city file. None of this is run against the server.
- A skeleton `shared/cities/melbourne.json` from the facts in this plan and in workstream B's list, enough to typecheck, build
  the page and start the server with `CITY=melbourne` and no baked city.
- `docs/CITIES.md`: how the mechanism works and how to add a city.
- Done when: with nothing set, typecheck and all 100 tests pass and the built page and server behave as before, including under
  a path prefix; with `CITY=melbourne` the server starts on a spare port, answers `/api/health`, and loads no adapter tied to
  New South Wales or Boston.

**B. Sources: what Victoria publishes.** Research and records, no adapters.

- For every source Sydney runs, the Melbourne or Victorian equivalent, checked against the live service: address, key or none,
  licence and terms, how often it changes, and what a reply looks like. Plus the Melbourne-only sources named above, and any
  others found.
- `docs/MELBOURNE_SOURCES.md`, in the form of `docs/SYDNEY_SOURCES.md`; candidate records in `registry/melbourne/<domain>.json`
  in the registry's own shape; `registry/melbourne/_gaps.json` for what has no equivalent; trimmed sample replies in
  `tests/fixtures/melbourne/` for the adapter workstreams to test against.
- `docs/MELBOURNE_KEYS.md`: the keys, accounts and permissions Viveka needs to obtain, in order of what they unlock.
- A list of city facts for the definition: airport and its airlines (the method is in the commit that set Sydney's `carriers`),
  fire district, electricity region, port ids, tide station, internet region and networks, radio grid, geoid height, time zone.
- Done when a reader can build each adapter from the document and the samples without repeating the research.

### Wave 2 (in parallel, each cut from A's branch with B's files merged in)

**C. The city's form: the bake.** `tools/bake/cities/melbourne.py` and a baked Melbourne.

- OpenStreetMap and Overture as for Sydney; suburb boundaries from Vicmap; a bare-earth ground model (Sydney's lesson: a
  surface model puts the city centre on a hill of its own towers); the tidal waters named (Port Phillip, Hobsons Bay, the lower
  Yarra and Maribyrnong); deck heights for the West Gate and Bolte bridges; route shapes from the open timetable.
- Judge the City of Melbourne's open building heights as a source for the centre, and whether any landmark needs a model by hand
  (Sydney needed two; Melbourne's skyline is mostly towers, which building parts already give).
- Views and water labels in the city's definition.
- Done when `CITY=melbourne npm run bake` produces a city that renders: the centre, the bay shore, the airport and the ranges
  checked on screen, with the bake's time, memory and size recorded.

**D. Transit: trains, trams, buses and V/Line.** Transport Victoria's GTFS-realtime and alerts, on the pattern of
`server/src/adapters/transit/tfnsw.ts`, dormant until its key is set and tested on sample replies until then.

**E. Roads and warnings.** Road disruptions (Transport Victoria; a keyless public feed if one exists), VicEmergency incidents
and warnings, CFA fire danger and total fire bans, following the conventions set for Sydney's (below).

**F. Air, sea, sky and the city's own sensors.** Melbourne's settings for the general sources (airlines, ports, tide lag
calibrated against published predictions for Williamstown, sea temperature normals or an honest gap, electricity region,
networks); EPA Victoria air quality behind its key; City of Melbourne pedestrian counters and parking sensors as new layers or
entities, if they can be shown truthfully; the rules that speak in the activity feed checked for Melbourne's names.

### Wave 3 (integration session, with Viveka's go-ahead)

Merge the branches into `sydney`, run both cities' tests, bake, look at Melbourne in a browser, then deploy: second container,
Caddy route, `Thing 2` on the holding page. Sydney is checked before and after.

## Rules for every workstream

- Work in your own worktree and commit to your own branch. Do not push, do not merge into `sydney`, do not deploy, do not
  connect to the server, and do not touch DNS or any `.env*` file. The main checkout at `/Users/viveka/living-sydney` runs
  Viveka's local Sydney on port 8800: leave its files and its server alone. Its bake caches may be read or cloned
  (`cp -Rpc`), never changed.
- Do not create accounts or keys. What needs one is built to lie dormant without it and is listed in `docs/MELBOURNE_KEYS.md`.
- Sydney's behaviour with nothing set is the test of every change outside Melbourne's own files.
- Sources: read `docs/ADAPTERS.md`. No scraping behind logins, no browser identities, no contact details in requests, nothing
  made up; `t` is the provider's time. Each adapter exports a pure per-item function tested on samples in the feed's real shape.
  Crashes are titled without their parties; fire feeds are cut to vegetation fires; routine planned closures stay out of the
  activity feed; private, medical, police and military aircraft are never shown.
- A second running server asks the same providers the first one does. Use a spare port (8810 and up), keep runs short, stop it.
- This Mac: port 8787 belongs to another app; `grep` is ugrep; quote globs under zsh; run `npm ci` first in a new worktree; the
  seven baked-city tests need a baked city in `web/public`; Docker is not installed, so nothing Docker can be run here.
- Finish with `docs/melbourne/handoff-<workstream>.md`: what was built, what was verified and how, what was not, which keys it
  waits on, which settings it added to the city's definition, and anything the next person must know.

## What Viveka will need to supply

- A Transport Victoria open data key (free; trains, trams, buses, road disruptions).
- An EPA Victoria key (free; air quality).
- The go-ahead to merge and deploy at the end.
