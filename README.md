# Living Sydney

A fork of [Living Boston](https://github.com/RealMithrandir/living-boston) (MIT), being adapted to Greater Sydney.
Work in progress. The city itself is defined in one file, [`shared/cities/sydney.json`](shared/cities/sydney.json): name, centre, bounds,
time zone, locale, units, airport, harbour, saved views and water labels. No Boston data runs any more: the adapters written
for Boston say so (`where: 'boston'`) and load only there, the source registry (`registry/sydney/`, summarised in [DATA_SOURCES.md](registry/sydney/DATA_SOURCES.md)) is
Sydney's, and [ROADMAP.md](ROADMAP.md) gives what to port next and [docs/KEYS.md](docs/KEYS.md) the keys worth getting. The
rest of this README, below the line, still describes Boston. The repository is becoming home to more than one city, Melbourne
next; [docs/CITIES.md](docs/CITIES.md) says how a city is chosen (`CITY`, Sydney when unset) and where each keeps its files.

The map runs from the coast west to Katoomba (150.27°E to 151.40°E, 34.10°S to 33.60°S). `npm run bake` bakes it: the wider
map took 15 minutes here with half its ground tiles already fetched, and leaves about 2 GB of downloads and cache and a
400 MB city; before it was widened the bake peaked at 13 GB of memory, and the wider one has not been measured (needs
[uv](https://docs.astral.sh/uv/) and `osmium-tool`). Its inputs and rules are in
[`tools/bake/cities/sydney.py`](tools/bake/cities/sydney.py): OpenStreetMap, Overture buildings and building parts, NSW suburb
boundaries and NSW Spatial Services' 5 m bare-earth ground model, with Terrarium where it has gaps, and route shapes from Transport
for NSW's timetables, which need its free key (`TFNSW_API_KEY` in `.env`; without it the city bakes with no routes). There is no
LiDAR yet, so building heights come from tags and trees from OpenStreetMap and land use. `BAKE_BOX=south,west,north,east npm run bake` bakes a
small box for development.

The benches and café tables, where people sit, are a step of their own, which can also be run in seconds on a city already baked:
`CITY=melbourne .geo/venv/bin/python tools/bake/seats.py .geo/melbourne web/public/melbourne/city`.

To run a city without baking it, download the baked one: `CITY=sydney sh tools/get-city.sh` (or `CITY=melbourne`) fetches the
version pinned in `deploy/cities/` from this repository's [`city` release](https://github.com/viv3ka/living-sydney/releases/tag/city)
and checks it against the pin. The release holds the versions pinned when each was uploaded; a city packed since must be
uploaded there before another machine can fetch it ([docs/CITIES.md](docs/CITIES.md), "Bake").

---

# Living Boston

**A live, three-dimensional miniature of Greater Boston, in the browser.** Trains, buses, ships and planes move where they really are.
The harbor rises with the tide gauge. Dusk falls when the sun sets over the city.

**See it live: [boston.pja.fyi](https://boston.pja.fyi)**

![Downtown Boston, the harbor and Logan at golden hour](docs/media/skyline.jpg)

It began as a question: what would a city look like if its open data were not a dashboard but a place? Boston publishes its buildings in
3D, its trains by the second, its potholes, permits and tides. Living Boston puts them in one scene you can look at for an hour. It is
an independent experiment built with AI-assisted development.

| | |
|---|---|
| ![Back Bay after dark](docs/media/night.jpg) | ![A JetBlue A320 near Logan](docs/media/logan.jpg) |
| ![Trains in the tunnels under downtown](docs/media/underground.jpg) | ![Snow preview over Beacon Hill](docs/media/snow.jpg) |

## What it does

- **A real city.** 116,000 buildings and bridges from Boston's official 3D model, 640,000 more across the metro, raised with LiDAR.
  Two million trees stand where LiDAR saw canopy. Terrain, coast, streets and 74,000 street lamps are in their places.
- **Real motion.** 700 to 900 MBTA vehicles, aircraft, ships, ferries and shuttles on a weekday, snapped to their tracks and routes
  and moved smoothly. Follow any of them. Go underground and watch the subway.
- **Real conditions.** Sun, moon, cloud, rain, snow, visibility, wind, waves and tide shape the scene. At night the harbor
  and the Charles reflect the actual skyline, light by light.
- **A city that notices things.** A rules engine reads across sources: *"Gale warning until Mon 10:00 PM coincides with 5 fallen-tree
  reports."* Each note says whether it is observed, a correlation or an inference, and what it rests on.
- **Breadth.** About 150 sources working with no keys: transit alerts and elevators, Bluebikes, 311, permits, development, museum nights, home games,
  buoys, river gauges, whale-listening hydrophones, satellite passes, earthquakes, webcams.
- **Also:** 48 hours of playback, search, neighborhoods, saved and shareable views, weather, time and fireworks previews, ambient mode, source health.

Every item shows its source, its age, and whether it is *observed, estimated, scheduled, historical* or *simulated*.

## Run it

Needs Node 20 or newer.

```sh
git clone https://github.com/RealMithrandir/living-boston && cd living-boston
npm install
sh tools/get-city.sh     # 196 MB of baked city, checksum verified
npm run build
npm start                # http://localhost:8787
```

No keys are needed. `npm run dev` gives hot reload on port 5173.

**Rebuild the city yourself** instead of downloading it: `npm run bake`. It fetches OpenStreetMap, Overture, the City's 3D
scene layer and USGS LiDAR (about 3 GB), and takes about 15 minutes and 10 GB of memory. Needs [uv](https://docs.astral.sh/uv/).

**Deploy it** on a small server with Docker and Cloudflare: [docs/DEPLOY.md](docs/DEPLOY.md). Measured: 400 live viewers use under 7% of one
core and 120 MB of memory.

## How it works

```
 public sources ──► adapters ──► store ──► one shared stream ──► browser
                       │           ├──► rules ──► observations
                       │           └──► SQLite history
 OSM · 3D model · LiDAR ──► bake ──► 206 MB of compressed tiles ──► browser
```

Three.js with hand-written shaders, one Node process, SQLite, server-sent events. No map library, no UI framework, no external
services. Each source is one small file; adding one needs no core changes. Details: [ARCHITECTURE.md](ARCHITECTURE.md),
[writing an adapter](docs/ADAPTERS.md).

The optional volumetric cloud deck (`?clouds=shadows`, [the plan](docs/VOLUMETRIC_CLOUDS_PLAN.md)) is built on
[Cloud Lab](https://github.com/lovisdotio/cloud-lab) by Lovis Odin, under the MIT licence, vendored in
`web/src/engine/clouds/vendor/`.

## Data

430 sources were investigated and recorded, including the ones that did not work out: [DATA_SOURCES.md](registry/sydney/DATA_SOURCES.md). The main ones are the
City of Boston, MBTA, OpenStreetMap, Overture, USGS, NOAA and the National Weather Service, adsb.fi and adsb.lol, Open-Meteo,
Open Waters AIS, Bluebikes, Cambridge and Somerville, iNaturalist and WHOI. Licenses and attribution: [DATA_LICENSES.md](DATA_LICENSES.md).

Free keys add more. Copy `.env.example` to `.env`: MassDOT for work zones, TomTom for road speeds, and an MBTA key for a higher request
limit. The work zone and road speed adapters are written but have not yet run against their live services.

Privacy by design: no 311 text or photos, crime and fire records only as day-old aggregates, and no military, police, medical or
privacy-flagged aircraft.

## Using it

Drag to pan, right-drag to turn and tilt, scroll to zoom. On touch, pinch and twist. Click anything to circle it: a drag then turns about it, and a vehicle is followed as it moves, until Escape or the panel's cross lets go. Double-click a vehicle to close in on it. The figure in the bar, or G, stands you in the street at the middle of the view or at what is selected: drag to look, W A S D or a click on the ground to walk, Shift to hurry, Space to jump, scroll for a longer lens, and G or Escape to go back up.
`/` search · `L` layers · `P` places · `T` time and playback · `U` underground · `M` ambient · `H` hide interface · `?` about

## Known limits

- An alpha. Tuned on a desktop GPU and tried in Chrome on Linux and Windows and on a phone. Safari, Firefox and integrated graphics
  get lighter settings but little real testing. Settings shows which GPU and quality tier are in use. On a laptop with two GPUs, make sure the browser uses the fast one.
- Street cars, lit windows and some lamps are simulated. Tree species and small roofs outside Boston are stylized.
- MBTA vehicles run 5 to 20 seconds behind, by design. Flight routes come from community schedules and can be wrong.
- Outside Boston and Cambridge, heights date from 2013–14 LiDAR.
- Ships are heard by volunteer receivers on shore, so coverage of the harbor varies and a vessel can drop out for a while.
- No road speeds or work zones without keys, and no power outages for Boston without a better source.

More in [ROADMAP.md](ROADMAP.md).

## Development

`npm test` · `npm run typecheck` · `npm run probe -- '^mbta' 20` runs adapters against the real feeds · `npm run registry` rewrites the
source report from a running server · `tools/dev/` has screenshot, load, soak and film tools (Chromium via `npx playwright install chromium`).

Code is [MIT](LICENSE). Data keeps its own licenses. Not affiliated with or endorsed by the MBTA, the City of Boston or any data provider.
Not for navigation or safety decisions.
