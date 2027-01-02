# Cities

One repository holds several cities. Each has its own definition, sources, baked city and history, and the variable `CITY`
says which one a command works on. With `CITY` unset everything is Sydney, exactly as before there was a choice.

## Choosing a city

`CITY` holds a city's id, the name of its definition in `shared/cities/`: `sydney` (the default) or `melbourne`. Each part of
the code chooses at its own moment:

| | When | Where it is chosen |
|---|---|---|
| Server | at start | `shared/cities/chosen.ts`, which `shared/city.ts` re-exports as `CITY`, `CITY_ID` and `DEFAULT_CITY` |
| Page | at build | `web/vite.config.ts` swaps `chosen.ts` for the chosen definition, so a built page holds its own city and no other |
| Tests | at start | as the server (`vitest` loads `shared/city.ts`) |
| Shell tools | when run | `tools/city.sh`, which `bake.sh`, `get-city.sh`, `pack-city.sh` and `restart.sh` source |
| Bake | when run | `tools/bake/geo.py` |

```sh
npm start                          # Sydney
CITY=melbourne npm start           # Melbourne
```

Set `CITY` in the environment, never in `.env`: the city is chosen before `.env` is read, so the server ignores a `CITY` line
there and says so. An id that is not lowercase letters, digits and hyphens, or that has no definition, stops everything at once
with its name in the message.

## Where each city's files are

`<id>` is the city's id. Everything a city owns is under a folder or file of that name, so two cities can be built, baked and run
on one machine without touching each other.

| What | Where | Made by | In git |
|---|---|---|---|
| Definition: names, bounds, airport, harbour, views | `shared/cities/<id>.json` | hand | yes |
| Source registry | `registry/<id>/<domain>.json`, `registry/<id>/_gaps.json` | hand | yes |
| Registry reports | `registry/<id>/_status.json`, `registry/<id>/DATA_SOURCES.md` | `CITY=<id> npm run registry` | yes |
| Sea-temperature normals | `shared/sea-normals/<id>.json` | `CITY=<id> npx tsx tools/sea-normals.ts` | yes |
| Bake rules | `tools/bake/cities/<id>.py` | hand | yes |
| Share card and dusk poster | `web/media/<id>/social.jpg` (1280 by 640, lettered), `web/media/<id>/poster.jpg`, served at `media/` | rendered from the baked city | yes |
| Skyline the loading screen draws | `web/skyline/<id>.svg` | hand | yes |
| Pin of the packed city | `deploy/cities/<id>.env` | `CITY=<id> tools/pack-city.sh` | yes |
| Caddy route (not Sydney's) | `deploy/caddy/<id>.caddy` | hand | yes |
| Baked city | `web/public/<id>/city/`, served at `city/` | `CITY=<id> npm run bake`, or `tools/get-city.sh` | no |
| Built page | `dist/<id>/` | `CITY=<id> npm run build` | no |
| Bake caches | `.geo/<id>/` (and `.geo/<id>/box-*` for `BAKE_BOX` bakes) | the bake | no |
| Shared bake downloads and Python | `.geo/dl/`, `.geo/venv/` | the bake | no |
| Copies of published files, for when their site is down | `.geo/archive/` in the main checkout, or `LIVING_ARCHIVE` | the bake, `tools/archive.py` | no |
| Melbourne's council trees as last baked, for while a council's file can't be had | the same archive | `CITY=melbourne python tools/bake/cities/city_trees.py web/public/melbourne/city` | no |
| History | `data/<id>/living.db`, or `DATA_DIR` if set | the server | no |
| Route shapes (a bake input) | `data/<id>/transit-shapes.json` | the bake | no |
| Server log | `data/<id>/server.log` | `tools/restart.sh` | no |
| Packed city | `release/living-<id>-city-<version>.tar` | `CITY=<id> tools/pack-city.sh` | no |

`server/src/core/paths.ts` names the server's paths and `tools/city.sh` the shell tools'. Boston is an archive, not a city:
`registry/boston/` keeps its records and `tools/bake/cities/boston.py` its bake rules, but with no `shared/cities/boston.json` it
cannot be chosen.

A history knows whose it is. The server marks its database with the city's id on first start and refuses to write another city's
history into it ("this history is sydney's, not melbourne's: give each city its own DATA_DIR"); it then runs without history. A
database from before the mark that already holds frames is taken to be Sydney's. So leave `DATA_DIR` unset on a machine that runs
more than one city, or give each its own.

A checkout made before cities had their own folders has Sydney's files in the old places (`web/public/city`, `data/living.db`,
`.geo/osm` and so on). Stop its server and run `tools/migrate-checkout.sh` once: it moves each to its new place, keeps `.geo/dl`
and `.geo/venv` where every city shares them, and leaves the history where it is if `.env` sets `DATA_DIR`. The live server is
moved by `deploy/push.sh` (below).

## Which sources a city runs

An adapter says where it belongs with `where`: a city's id (`'boston'`), a state's ISO 3166-2 code (`'AU-NSW'`), a country's ISO
code (`'US'`), or a list of them. An adapter without one runs everywhere. A file whose adapters all belong to one place says it once:
`export default defineAdapter([...], 'boston')`. A city's own places are its `id`, `stateCode` and `country`
(`server/src/core/adapter.ts`, `HERE`), so a Victorian adapter written with `where: 'AU-VIC'` runs in Melbourne and in any other
Victorian city added later, and no city lists what it does not run. `DISABLE_ADAPTERS` still switches any off, and
`WITHDRAW_SOURCES` also stops what is stored of a source being served (`docs/DEPLOY.md`, "Withdrawing a source").

Today 40 adapters run everywhere, 1 in Australia (`aemo-grid`), 10 in New South Wales, 2 in the United States and 125 in Boston.
Sydney loads 51, the same 51 as before; Melbourne loads 41, none of them New South Wales's or Boston's.

The registry describes the adapters. `tests/city.test.ts` holds that every adapter is described in the registry of a place it
belongs to, that a city keeps no record of an adapter that belongs elsewhere, and, for cities in its `PUBLIC` list (Sydney), that
every adapter the city loads has a record. For a city not yet public a missing record is a `todo`, not a failure. A record with no
adapter yet is a source waiting to be written, and is fine anywhere.

## Settings a city may not have yet

Some settings in the definition are optional, so that a new city can start with what is known (`shared/city.ts` says what each
is). A source that needs one asks for it with `setting('harbour')`, and until it is filled in that source fails with
`no harbour in shared/cities/<id>.json` and retries; the page and the activity feed leave out what is unset.

| Setting | Without it |
|---|---|
| `harbour` | `sea-state` (tides, waves) fails; harbour stories are left out |
| `ocean` | `sea-temp`, `argo-floats`, `aisstream`, `aishub` and `openwaters` fail; sea-temperature stories are left out |
| `pasture` | `aussiegrass` fails; pasture stories are left out |
| `iodaRegion` | `ioda` fails |
| `geoidM` | aircraft that report only GPS height are drawn with none taken off |
| `carriers` | `adsb.lol` shows no aircraft when it has no owner data (adsb.fi, the default provider, is not affected) |
| `ports` | `portwatch` fails ("no ports are listed for this city") |
| `hulks` | `hulks` fails ("no museum ships are listed for this city") |
| `pools` | public pools stay as the bake paints them, flat blue shapes with no walls, bed or labels |
| `transit`, `form`, `searchHint`, `buildingCredits` | the About panel and search box leave those words out |
| `nemRegion`, `auroraKp`, `repo`, `squares`, `runways` (empty) | as `shared/city.ts` says for each |

## Build, test and run

```sh
npm run typecheck                         # the same for every city
npm test                                  # Sydney
CITY=melbourne npm test                   # Melbourne
CITY=melbourne npm run build              # writes dist/melbourne/
CITY=melbourne PORT=8811 npm start        # serves dist/melbourne/ and web/public/melbourne/city/
CITY=melbourne PORT=8811 npm run dev      # the dev page proxies to the server on PORT
```

Two cities on one machine need two ports and nothing else: their pages, cities, caches and histories are apart. Each server
polls the providers its city uses, and the two share the keys in `.env`, so a provider that limits a key counts both.

Tests that speak of one city's facts run only for that city: `it.runIf(CITY.id === 'sydney')`, `describe.runIf(HERE.has('AU-NSW'))`
for New South Wales's feeds, and the baked-city tests only where `web/public/<id>/city/` exists. Everything else runs for every
city, and the `city definitions` tests check every file in `shared/cities/`.

## Bake

```sh
CITY=melbourne npm run bake               # needs tools/bake/cities/melbourne.py; writes web/public/melbourne/city/
CITY=melbourne tools/pack-city.sh         # release/living-melbourne-city-<version>.tar, pinned in deploy/cities/melbourne.env
CITY=melbourne tools/get-city.sh          # installs the pinned version (or a file given as the argument)
gh release upload city release/living-melbourne-city-<version>.tar   # publishes it: get-city.sh downloads a pin from the `city` release
CITY=melbourne npx tsx tools/sea-normals.ts   # needs `ocean` in the definition; writes shared/sea-normals/melbourne.json
```

### One landmark

```sh
tools/swap-landmark.sh "Sydney Opera House"           # puts the model as it is now into web/public/sydney/city/, in about two minutes
CITY=melbourne tools/swap-landmark.sh forum --check   # compares only; Melbourne takes about five minutes, nearly all of it loading
```

A hand-built landmark that has changed, is new, or is gone from the code goes into a finished city without a whole bake. The command bakes the
building tiles the landmark stands on and the far views over them, and compares them with the city's. It stops, changing nothing, where
anything but the landmark and the footprints it covers or uncovers differs (`--anyway` overrides that). So the city must be the one to
build on (`tools/get-city.sh` installs the pinned one), and the inputs in `.geo/<id>/` those it was baked from; `--city` and `--geo` name
others. The ground, the roads and bridge decks, the walking network, the routes and the seats stay as they are: a model that changes those
wants `npm run bake`. The city gets a new version, so `tools/pack-city.sh` and a deploy follow as after a bake.

### The street list

The streets the search box finds are in `places.json`, by the rule in `tools/bake/streets.py`: every named street, lane, alley and mall, without
footpaths, tracks, parking aisles and drive-throughs. A change of the rule goes into a finished city in seconds, from the inputs it was baked from:

```sh
.geo/venv/bin/python tools/bake/streets.py --geo .geo/melbourne --city web/public/melbourne/city   # then pack and deploy
```

### Berths

What vessels lie against (piers, pontoons, the shore) is a committed file the server reads, made from the same OpenStreetMap extract.
Without it a city's still vessels all face the wind, even in a marina:

```sh
CITY=melbourne .geo/venv/bin/python tools/bake/berths.py .geo/melbourne shared/berths/melbourne.json
```

### The years

```sh
CITY=melbourne tools/years.sh      # half a minute, after any bake or landmark swap and before packing
```

The slider that shows the city in an earlier year, and the one on a landmark with a history of its own, read `city/y/`, which this writes beside
the finished tiles without changing them. `shared/history/<id>.json` lists the landmarks' years, the bridges whose road decks go with them, and under `sites` each landmark
with stages: their years and captions, and the module in `tools/years/` that models them (`melbourne_station.py` is the first; `trinity_college.py` is a whole college, whose `names` are the landmarks it is made of, taken from their models' past versions). Recorded dates come from the
wiki's database where it is on this machine (`--wiki path`), then, in central Melbourne, from the council's own record (`fetch_council.sh`); the rest are estimated from satellites, and towers older than those from their height, since none over `tall.over` metres
could stand before `tall.year` in `shared/history/<id>.json`; `tools/years/bake_years.py` says how each is chosen.
The files belong to the tiles they were made from: where the two disagree the page says so in the console and draws that tile as not dated. A city without them has no slider.

## Deploy

Each city is a compose service (`compose.yaml`) built for its city (`build.args.CITY`), with its own image, its own history
volume, its own port on the server's loopback and its own `PUBLIC_URL`; `.env` is shared. Sydney is the service `app` with image
`living-sydney`, volume `living-sydney_data` and port 8787, served at `SITE_PATH`, as it always was. Melbourne is the service
`melbourne` with image `living-melbourne`, volume `living-sydney_melbourne-data`, port 8788 and `MELBOURNE_PUBLIC_URL`, and runs
only with the compose profile `melbourne`.

`deploy/push.sh` deploys every city pinned in `deploy/cities/`. For each one other than Sydney it adds that city's profile, and
with Caddy it requires the city's route, `deploy/caddy/<id>.caddy`, which `deploy/Caddyfile.path` imports. It sends each city's
packed file when the server lacks that version, restarts a service whose city it sent if compose left it running (a running
server keeps the sizes of the files it has served), and reloads Caddy after starting the services. Committing a city's pin and route
is therefore what puts it on the server. To put Melbourne live once its city is baked:

```sh
CITY=melbourne tools/pack-city.sh
printf 'import city melbourne /living/melbourne\n' > deploy/caddy/melbourne.caddy
# in .env.production (or the .env push.sh sends): MELBOURNE_PUBLIC_URL=https://allthethings.wiki/living/melbourne
git add deploy/cities/melbourne.env deploy/caddy/melbourne.caddy && git commit -m "Put Melbourne live at /living/melbourne"
deploy/check.sh living-sydney
deploy/push.sh living-sydney caddy
```

`deploy/check.sh` tries all this on the server in a scratch folder without touching what runs; `docs/DEPLOY.md` says what to look
for in what it prints, and what to check before the first deploy of this layout.

## Adding a city

1. **Definition.** Copy `shared/cities/melbourne.json` to `shared/cities/<id>.json` and fill in what is known for certain; leave
   out optional settings rather than guess. The `city definitions` tests say what is missing or malformed.
2. **Sources.** Records in `registry/<id>/<domain>.json`, in the registry's shape (`docs/ADAPTERS.md`). Adapters already written
   for the city's state or country run without being asked; a new adapter for the city says `where: '<id>'`, or its state's or
   country's code if it serves more than the city.
3. **Tests.** Guard tests of the city's own places with `CITY.id === '<id>'`. Add the id to `PUBLIC` in `tests/city.test.ts` when
   the city goes public, so that every source it loads must have a record. Run `CITY=<id> npm test`.
4. **Bake.** `tools/bake/cities/<id>.py` (`tools/bake/cities/__init__.py` lists what it may set), then `CITY=<id> npm run bake`.
5. **Share card.** `web/media/<id>/social.jpg` and `poster.jpg`, rendered from the city's own bake: a link preview shows the
   card, and the page falls back to the poster where it cannot run. A test fails until both exist, so that no city goes out
   under another's picture. Set `blurb` in the definition to what the preview may truthfully say.
6. **Skyline.** `web/skyline/<id>.svg`, the outline the loading screen draws while the city loads. Copy `melbourne.svg` and
   redraw it: one path to a landmark inside `<g id="line">`, the water in `<path id="sea">`, in the same 560 by 150 frame. Draw
   the skyline as one line from edge to edge, each path starting where the last one ends, with no wall dropping to the ground
   between buildings. The file opens on its own in a browser, which is the quickest way to see it. The build stops without it.
7. **Deploy.** Copy the `melbourne` service in `compose.yaml` under the new id: its own `profiles`, `build.args.CITY`, `image`
   (`living-<id>`), `CITY`, `PUBLIC_URL` variable, history volume (also listed under `volumes:`), loopback port and
   `web/public/<id>` mount. Then pack, add the route and deploy as above.

The default city is named in four places, which change only if the default does: `shared/cities/chosen.ts`, `tools/city.sh`,
`tools/bake/geo.py` and `web/vite.config.ts`.
