# Roadmap

Reviewed on 3 December 2026. Living Sydney now runs no Boston data. Of the 178 adapters in the code, 51 load here: 32 run with
no credentials and 19 wait for a key. The other 127 were written for Boston or for US-only services; `retired` in
`shared/city.json` keeps them out, and their registry records wait in `registry/boston/`. The registry's top level
(`registry/*.json`, 198 records) is Sydney's: what runs, what is baked, and the queue of sources found for Sydney but not yet
ported. `docs/SYDNEY_SOURCES.md` maps every Boston source to its Sydney candidate, and `docs/KEYS.md` lists the keys, accounts
and permissions to get.

What Sydney shows today: aircraft, ships, trains, metro, light rail, buses and ferries (with the Transport for NSW key);
road incidents, closures, roadwork and special events from Live Traffic NSW; bush and grass fires, the fire danger rating and
total fire bans from the Rural Fire Service; flood, storm and tsunami warnings from the State Emergency Service; the state's
electricity price, demand and generation mix from AEMO; weather,
forecast and air quality from Open-Meteo, the airport's METAR; the tide, swell and sea temperature (a model, see below);
sea-surface temperature against its normals; wildlife and marine mammals from iNaturalist; port calls at Port Botany and
Sydney; satellites, the sky and space weather; earthquakes, seismographs, weather balloons, Argo floats; internet health,
OpenStreetMap and Wikipedia edits.

What it lost with Boston's feeds and has not yet regained: road speeds, counters and crash history, civic life (permits,
meetings, service requests), events, venues, sport and news, the Bureau's weather warnings, radar, buoys, power outages, and
station departure boards. Part 1 below restores most of it from open New South Wales feeds.

## 1. Port the Sydney feeds that are open and need no key

Each line is one adapter unless it says otherwise. All were requested with Sydney parameters on 3 December and answered; the
registry record named in brackets holds the endpoint, licence and what the adapter must do.

| Order | What | Replaces in Boston | Size |
|---|---|---|---|
| 1 | **Air and water quality**: the NSW air-quality network (`nsw-air-quality-api`) and Beachwatch's 95 swimming sites with their daily pollution forecast (`beachwatch-nsw`). | AirNow, the Charles River flag | 1 day |
| 2 | **Planning**: development applications, construction and complying-development certificates from the Planning Portal (`nsw-eplanning-online-da` and its two siblings). Needs Boston's residential-address filter. | 5 permit adapters | 1–2 days |
| 3 | **Local earthquakes** (`ga-earthquakes`): Geoscience Australia sees the small NSW events USGS misses. | part of USGS | 2 hours |
| 4 | **Waves** (`aodn-wave-nrt-sydney`): the Sydney waverider buoy, to replace the modelled swell. **Outages** (`endeavour-energy-outages`): western Sydney only, one row a premises, so aggregate. | NDBC, NERACOOS, ODIN | 1 day |
| 5 | **Council meetings**: City of Sydney (`cos-moderngov-meetings`), Inner West and Waverley (`innerwest-infocouncil`). | 4 meeting adapters | 1 day |
| 6 | **News**: four RSS feeds, headline and link only, in the existing `news.ts` (`abc-news-nsw`, `city-hub-sydney`, `guardian-sydney`, `concrete-playground-sydney`). None states reuse terms for its feed; decide before switching on. | 5 news feeds | 1 hour |
| 7 | **Sport** (`squiggle-afl`): Swans and Giants fixtures and live scores. | college and league schedules | half a day |
| 8 | **Static layers, baked or loaded once**: EV chargers (`tfnsw-ev-charging-locations`), crash history (`nsw-crash-data`), bicycle counts (`city-of-sydney-bicycle-counts`), the Spit Bridge's opening times (`spit-bridge-openings`), marine notices (`tfnsw-marine-notices`, needs a gazetteer for bay names). | AFDC, crash portals, counters, drawbridge rules, notices to mariners | 2–3 days |

Done on 3 December: Live Traffic NSW (`livetraffic-hazards`), the Rural Fire Service's fires and fire danger
(`nsw-rfs-incidents`, `nsw-rfs-fire-danger`) and the SES's warnings (`nsw-ses-warnings`). Left from those feeds: the commuter
car parks and traffic cameras in Live Traffic's map file (`livetraffic-all-features-public`; the camera stills were not being
served when tested), and an observation that sets the fire danger rating beside the day's heat and wind. Done on 4 December:
the state's electricity (`aemo-grid`), which speaks in the activity feed when the price passes A$300 a megawatt-hour or falls
below zero, or when sun, wind and water pass half of what is generated. Left from it: AEMO's market notices, which announce a
lack of reserve before a shortfall, and a place in the interface to see the reading when nothing unusual is happening.

Small repairs to adapters that already run:

- **Runways.** `airport.runways` in `shared/city.json` is empty, so the runway-in-use inference is off. Fill it from
  OurAirports (YSSY 16L/34R, 16R/34L, 07/25).
- **Tsunami.** The retired adapter filtered for the US East Coast. Read the Pacific Tsunami Warning Center's Pacific feed
  (`ptwc-pacific-tsunami`) instead, and test it against an archived message that names Australia.
- **Launches.** Show launches from Australia and New Zealand as regional news, not as something to look for in the sky
  (`launch-library-sydney`).
- **Wikipedia edits.** The city-centre tile saturates at 500 articles; use more, smaller tiles.
- **Aircraft fallback.** `air/_privacy.ts` lists the carriers seen at Boston; adsb.lol needs Sydney's before a public deployment.
- **Meteor showers.** Eta Aquariids and Southern delta Aquariids are in; add the far-southern showers (alpha Centaurids,
  Puppid-Velids) if wanted.

## 2. What the keys unlock

`docs/KEYS.md` has the list. In order of what each key buys:

1. **Transport for NSW** (held). Three more products on the same key: stop departures for station boards (`/api/predictions`
   still asks the retired MBTA adapter and answers nothing), commuter car-park occupancy, and traffic cameras.
2. **TomTom.** Road speeds and incidents; the adapters are written and wait only for the key.
3. **Ticketmaster.** Concerts, theatre and sport. Needs a Sydney venue list first: `culture/_venues.ts` still holds Boston's,
   and an event at a venue it cannot place is dropped.
4. **API.NSW.** Dam levels (Warragamba, for Boston's reservoirs) and fuel prices. Two new adapters.
5. **eBird, OpenAQ.** Written; add the key.
6. **SILO.** Sydney Observatory Hill's daily record since 1859, for normals and records ("within reach of the record high").
7. **BoM Space Weather.** Australian aurora alerts, better suited than NOAA's planetary index.

## 3. Decisions and permissions

- **Weather from the Bureau of Meteorology.** Observations, warnings and radar may not be republished without a data
  agreement (about A$1,335 to set up, A$1,282 a year, more for each product). Until then: Open-Meteo, the METAR, RFS and SES
  warnings. No open radar or lightning source covers Australia; RainViewer's Sydney tiles very likely derive from the Bureau.
- **The tide.** The `sea-state` adapter takes Open-Meteo's marine model and lags it 36 minutes to stand for Fort Denison,
  which matched the Bureau's predictions to about ten minutes. The Bureau allows its tide predictions to be republished with
  an acknowledgement: a bake step that reads the yearly PDF (`bom-tide-predictions-fort-denison`) would give the published
  times and heights. Manly Hydraulics Laboratory holds the observed level and has stated no licence: ask.
- **Permissions worth asking for:** Sydney Airport (queue times, flight board), City of Sydney (What's On: 1,199 events with
  coordinates), Port Authority of NSW (ship movements, cruise schedule), ARPANSA (gamma readings), Manly Hydraulics
  Laboratory (tide, waves, webcams), adsb.fi and IODA before public hosting.

## 4. The city itself

The map runs from the coast to Katoomba: 150.27°E to 151.40°E and 34.10°S to 33.60°S, about 105 km by 55 km. It was widened
west from 150.85°E on 4 December 2026 to take in Penrith and the Blue Mountains. `tools/bake.sh` records the bounds it baked
for and refetches the inputs cut to them when they change; the ground tiles keep a fixed grid and are reused.

- **LiDAR** (ELVIS, 2019–20; 604 tiles over the map as it was before it grew west to Katoomba, so about twice that now).
  Building and tree heights; needs an AWS account or an emailed order, and a
  height-above-ground step of our own. The largest visual gain left. Check the hand-built bridge and Opera House against it.
- **Trees.** Meta's 1 m canopy height (open) places trees without LiDAR; City of Sydney publishes street trees with species.
- **Harbour floor.** The NSW bathymetry mosaic, for depth and tidal flats.
- **Street lights.** City of Sydney's light and smart poles.
- **Landmarks.** The Harbour Bridge's approach spans and the pylons' string courses; Anzac Bridge; Sydney Tower's turret.
- **Boot screen.** The loading drawing is still Boston's skyline and cable-stayed bridge.

## 5. Housekeeping the review turned up

- **Layers with no source.** Bike share, 311 requests, published safety reports and snow emergencies have nothing behind
  them in Sydney. Hide a layer when the registry has no integrated source for its kinds.
- **Spelling and names.** "Harbor & sky", "theater", "Neighborhood events" in `web/src/live/layers.ts`; the registry record
  type could carry a city-neutral wording.
- **Documents.** README, DATA_LICENSES.md and docs/DEPLOY.md still describe Boston.
- **Repository.** The About panel links a repository and its issue tracker only when `repo` is set in `shared/city.json`;
  it is unset, so nothing points at Boston's tracker. Set it when Living Sydney has a public home.
- **Retired code.** Once a Boston adapter's Sydney replacement lands, delete the Boston file and its `registry/boston`
  record; the list in `shared/city.json` should shrink to nothing.
- **History.** A server that ran Boston's feeds keeps them in its 48 hours of playback until they age out; delete
  `data/living.db` to clear it at once.

## Todo: Boston sources with no Sydney equivalent found

Searched on 3 December 2026; `registry/_gaps.json` records what was tried for each. Re-check now and then.

Nature
- **Whales heard by listening buoys, and whale-watch sighting networks.** No real-time acoustic detections off Sydney, and
  ORRCA and NPWS's Wild About Whales publish no feed. `sea-mammals` (iNaturalist) stands in. To ask: ORRCA for its sightings
  log; NPWS for the Wild About Whales data.
- **Tagged-shark detections** (SharkSmart listening stations): shown in the app and on social media only.
- **Plant phenology.** ClimateWatch's records reach the Atlas of Living Australia with a lag and no direct API. To try:
  iNaturalist's flowering and fruiting annotations for the box, summed weekly.
- **Canopy cameras.** The nearest PhenoCam-style camera (TERN, Cumberland Plain) stands just west of the map.
- **Bird migration forecasts, algal blooms.** Nothing published.

Weather and water
- **Radar, lightning, storm spotter reports, weather radio.** Licensed or absent (see Decisions).
- **Harbour currents.** No public current meter in the harbour.
- **Sewer overflows.** Sydney Water publishes none; Beachwatch's forecast is the nearest thing.
- **Home weather stations, haze cameras.** Not found.

Air
- **ATIS, pilot reports, airspace restrictions, airport delay status.** Sydney's ATIS is voice only; NOTAMs cost A$4,020 a
  year. Runway use can be inferred from the aircraft themselves.

Streets and civic
- **Service requests (311).** No council publishes them; Snap Send Solve's terms forbid it.
- **Police and fire incident logs.** Not published in NSW. BOCSAR's crime figures are quarterly by council area.
- **Street sweeping, council service status, food trucks, street-occupation permits, council alerts.** No datasets.
- **Water-main news, telecom outages.** Address lookups only.

Transit and harbour
- **Bike share.** No public feed; City of Sydney publishes the parking bays only.
- **Slow zones, university shuttles.** Nothing comparable.
- **Private harbour operators** (Manly Fast Ferry, Captain Cook): check whether the TfNSW feeds carry them.
- **Harbour webcams.** None in the public domain; Manly Hydraulics Laboratory's have no stated terms.
- **Research ships.** CSIRO's voyage schedules are PDFs.

Culture
- **Venue and institution calendars.** Twenty venues and eight institutions probed; none publishes a feed. City of Sydney's
  What's On (permission) or Ticketmaster (key) cover them.
- **University events and sport.** No Localist or Trumba calendars; no college athletics to speak of.
- **A-League, BBL, Super Rugby, NBL, NRL fixtures.** No open fixture feeds found; the NRL's is personal use only.
- **Film shoots, property news.** No feeds.

## Engineering

- Verify the renderer on Safari, Firefox and integrated GPUs, and on real phones.
- Anti-aliased ribbons for flight and vessel trails; ground in the reflection pass; temporal anti-aliasing for large displays.
- Accessibility: the scene needs a described-list alternative.
- WebGPU back end once it earns its place.

## Known weaknesses

- Vehicles run one reporting interval behind reality, by design.
- The tide is a model lagged to the harbour, not a gauge: no surge, no flood stage, heights about mean sea level.
- Flight origin and destination come from community schedules and are sometimes wrong.
- Building heights away from the city centre come from machine-learned footprints and stop near 27 m until LiDAR arrives.
- Adapters for paid or keyed services have not run against their live authenticated endpoints.
