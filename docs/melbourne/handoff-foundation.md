# Handoff: workstream A, the foundation

Branch `claude/melbourne-foundation-835405`, cut from `8bbf13d` on `sydney`, 4 December 2026. Not pushed, not merged, not
deployed. `docs/CITIES.md` is the reference for the mechanism; this note says what was done, how it was checked, and what the
next workstreams need to know.

## What was built

- **City selection.** `CITY` picks a city by id; unset is Sydney. One definition per city in `shared/cities/<id>.json`
  (Sydney's moved there from `shared/city.json` with `git mv`, its content changed only by the new `stateCode` and the removal of
  `retired`). `shared/city.ts` is still the single import for `CITY`. The page is built for one city: a Vite plugin puts only that
  city's definition into it.
- **Per-city files.** Registry `registry/<id>/` (Sydney's moved from `registry/*.json`, and `DATA_SOURCES.md` with its
  `_status.json` beside it), baked city `web/public/<id>/city/`, built page `dist/<id>/`, bake caches `.geo/<id>/` (downloads and
  the Python venv still shared in `.geo/dl` and `.geo/venv`), history `data/<id>/` unless `DATA_DIR` is set, route shapes
  `data/<id>/transit-shapes.json`, sea normals `shared/sea-normals/<id>.json`, pin `deploy/cities/<id>.env`. Paths are named in
  `server/src/core/paths.ts` (server) and `tools/city.sh` (shell tools). A history database is marked with its city and refuses
  another. `tools/migrate-checkout.sh` moves an older checkout's files once.
- **Adapters say where they belong.** `where` on an adapter (a city id, an ISO 3166-2 state code, an ISO country code, or a list),
  or a second argument to `defineAdapter` for a whole file; unset is everywhere. Sydney's `retired` list is gone. Counts: 40
  everywhere, 1 `AU`, 10 `AU-NSW`, 2 `US`, 125 `boston`.
- **Optional settings.** `iodaRegion`, `geoidM`, `ocean`, `harbour`, `transit`, `form`, `searchHint` and `buildingCredits` may be
  left out; a source that needs one uses `setting('<name>')` and fails with "no <name> in shared/cities/<id>.json" until it is set.
- **Tests for either city.** Sydney's own facts only for Sydney, New South Wales's feeds only in New South Wales, baked-city tests
  only with a baked city; new tests for every definition in `shared/cities/` and for the history mark.
- **Melbourne's skeleton,** `shared/cities/melbourne.json`: names, Victoria (`AU-VIC`), the plan's centre and bounds, Melbourne
  Airport (YMML, −37.6733, 144.8433, 132 m, no runways), `Australia/Melbourne`, `en-AU`, metric, `VIC1`, `networks: {}`, empty
  `views` and `waters`, and an opening view over the city centre with Sydney's distance, bearing and tilt (4300, 20°, 24°).
  Three choices of mine for F to confirm or change: `regionWords` `["Melbourne", "Victoria"]`; `radioGrid` `QF22`, computed from
  the centre (the same computation gives Sydney's `QF56`); and `credits` listing only the sources Melbourne already loads with no
  key (adsb.fi and adsb.lol, Open-Meteo, AEMO) and Living Boston.
- **Deployment, written and not run.** `Dockerfile` builds one city (`--build-arg CITY`, Sydney by default; `npm ci` comes
  before the argument so cities share that layer). `compose.yaml` keeps Sydney as service `app`, image `living-sydney`, volume
  `data` (`living-sydney_data`), port 8787, and adds `melbourne` under profile `melbourne`: image `living-melbourne`, volume
  `melbourne-data`, port 8788, `PUBLIC_URL` from `MELBOURNE_PUBLIC_URL`. `deploy/Caddyfile.path` keeps Sydney's route and imports
  other cities' routes from `deploy/caddy/<id>.caddy` (none committed). `deploy/push.sh` deploys every pinned city, moves the
  server's `web/public/city` to `web/public/sydney/city` once, and reloads Caddy. `deploy/check.sh` tries a commit on the server
  in a scratch folder without touching what runs.
- **Docs.** `docs/CITIES.md`; `docs/DEPLOY.md` (more than one city; what to check before the first deploy of this layout);
  `docs/ADAPTERS.md` (`where`); paths updated in README, ARCHITECTURE, ROADMAP, KEYS and DATA_LICENSES.

## What was verified, and how

With nothing set:

- `npm run typecheck`: no errors. `npm test`: 6 files, 107 tests passed (100 before, plus the new ones), with Sydney's baked city
  cloned into this worktree (`cp -Rpc`).
- `npm run build` writes `dist/sydney/`. After the first commit the page was byte-identical to the base commit's build (index.html,
  JavaScript and file list). At the end it differs only in the definition it carries (`stateCode` added, `retired` gone) and in
  four guards for unset settings, which give Sydney the same text; checked by diffing the two builds token by token.
- Server on port 8810, a few seconds, then stopped: page 200, `api/health` 200 (`ok` once sources answered), `api/sources` 200 with
  198 records, `city/meta.json` 200, `city/b/0_0.bin.gz` 200, the page's script 200. Log: "Living Sydney: 51 adapters, 198 registry
  records". The 51 adapter ids are the same as before the change (listed before and after with `loadAdapters`, and pinned in
  `tests/city.test.ts`).
- Under a path prefix: the existing test "asks for nothing by a path from the site root, so it can be served under one" passes.
- `tools/pack-city.sh` packed Sydney's city to a file with the same SHA-256 as the committed pin, and `tools/get-city.sh` installed
  it into `web/public/sydney/city`. Bad or unknown ids are refused by every shell tool.
- `tools/migrate-checkout.sh` on a scratch copy of the old layout: moves everything, keeps the history when `.env` sets
  `DATA_DIR`, and does nothing the second time. Not run on the main checkout.
- `tools/bake/geo.py` loads Sydney's definition with `CITY` unset or `sydney` and refuses a bad id (with the main checkout's venv,
  read only). No bake was run.

With `CITY=melbourne`:

- typecheck clean; `CITY=melbourne npm test`: 69 passed, 37 skipped (Sydney's and New South Wales's), 1 todo (Melbourne's
  sources have no registry records yet).
- `CITY=melbourne npm run build` writes `dist/melbourne/`. Its script holds "Living Melbourne", YMML and `Australia/Melbourne`,
  and no "Living Sydney", YSSY or Harbour Bridge; Sydney's page holds none of Melbourne's.
- Server on port 8811, a few seconds, then stopped, with no baked city: page 200, `api/health` 200 and `ok`, `api/sources` an
  empty list, `city/meta.json` 404. Log: "Living Melbourne: 41 adapters, 0 registry records". The 41: aemo-grid, air-quality,
  aircraft, aishub, aisstream, argo-floats, asos, astronomy, celestrak, cloudflare-radar, ebird, here-flow, here-incidents,
  inaturalist, ioda, jpl-close-approaches, open-charge-map, openaq, openwaters, osm-changesets, peeringdb, portwatch, predicthq,
  purpleair, radiosondes, ripe-atlas, ripestat-bgp, sea-mammals, sea-state, sea-temp, seismographs, sensor-community,
  space-weather, ticketmaster, tomtom-flow, tomtom-incidents, usgs-earthquakes, weather-forecast, weather-now, wikipedia-edits,
  wspr. None is New South Wales's or Boston's. `openwaters`, `sea-state` and `ioda` failed at once with "no ocean / harbour /
  iodaRegion in shared/cities/melbourne.json", as intended.

## What was not verified

- **Nothing Docker.** Docker is not installed here and the server was not contacted. The Dockerfile, `compose.yaml` (it uses a YAML
  merge key, `<<: *city`, which compose supports; no YAML parser was at hand to check it here), the Caddy snippet and import, and
  `push.sh` and `check.sh` have not been run at all. `docs/DEPLOY.md`, "Before the first deploy with cities in their own folders",
  says what to run and look for; `deploy/check.sh living-sydney` does it without touching the live service.
- No bake, of either city. `tools/sea-normals.ts` and `npm run registry` were not run.
- `.env.example` still says `DATA_DIR=data` (the plan forbids touching `.env*` files). With cities that line should go, so each
  history lands in `data/<id>`; and `MELBOURNE_PUBLIC_URL` belongs there for the server. Whoever may edit it should.
- The main checkout (`/Users/viveka/living-sydney`) still has the old layout. After merging, stop its server and run
  `tools/migrate-checkout.sh` there once; if its `.env` sets `DATA_DIR`, read what the script prints.

## For the next workstreams

- **B (sources).** Put records in `registry/melbourne/<domain>.json` and `registry/melbourne/_gaps.json`; the folder did not exist
  on this branch, and the loader reads whatever is there (`loadRegistry`, `server/src/core/load.ts`). Records with no adapter are
  fine. A record whose id is an adapter that belongs elsewhere (a New South Wales or Boston adapter) fails the test "keeps no record
  of an adapter that belongs elsewhere": give such a record its own id. Report: `CITY=melbourne npm run registry`.
- **C (bake).** `tools/bake/cities/melbourne.py`, then `CITY=melbourne npm run bake`: caches in `.geo/melbourne/`, the city in
  `web/public/melbourne/city/`, route shapes in `data/melbourne/transit-shapes.json`. `CITY=melbourne tools/pack-city.sh` writes
  `deploy/cities/melbourne.env`; commit it only when Melbourne should go live, since `push.sh` deploys every pinned city. Views
  and water labels go in `shared/cities/melbourne.json` (`views`, `waters`, and refine `opening`).
- **D, E, F (adapters).** A Melbourne-only adapter says `where: 'melbourne'`; a Victorian one `where: 'AU-VIC'`; a whole file
  `defineAdapter([...], 'AU-VIC')`. Tests of Melbourne's own places: `it.runIf(CITY.id === 'melbourne')`, or
  `describe.runIf(HERE.has('AU-VIC'))` (import `HERE` from `server/src/core/adapter.ts`). Settings to add to the definition
  (F): `harbour` (with `tideLagMin` from the Williamstown calibration), `ocean`, `iodaRegion`, `geoidM`, `carriers`, `ports`,
  `fireDistrict` if a Victorian fire feed needs one, `transit`, `form`, `searchHint`, `buildingCredits`, `networks`; then
  `CITY=melbourne npx tsx tools/sea-normals.ts` for `shared/sea-normals/melbourne.json`. Add `melbourne` to `PUBLIC` in
  `tests/city.test.ts` when every source it loads has a record.
- **Integration and deploy.** `docs/CITIES.md`, "Deploy", has the commands: pin, `deploy/caddy/melbourne.caddy` holding
  `import city melbourne /living/melbourne`, `MELBOURNE_PUBLIC_URL` in the server's env file, `deploy/check.sh living-sydney`,
  `deploy/push.sh living-sydney caddy`. The holding page (`deploy/site/index.html`) was not touched.
