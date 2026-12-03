# Roadmap

Reviewed on 3 December 2026. Living Sydney now runs no Boston data. Of the 173 adapters in the code, 46 load here: 27 run with
no credentials and 19 wait for a key. The other 127 were written for Boston or for US-only services; `retired` in
`shared/city.json` keeps them out, and their registry records wait in `registry/boston/`. The registry's top level
(`registry/*.json`, 198 records) is Sydney's: what runs, what is baked, and the queue of sources found for Sydney but not yet
ported. `docs/SYDNEY_SOURCES.md` maps every Boston source to its Sydney candidate, and `docs/KEYS.md` lists the keys, accounts
and permissions to get.

What Sydney shows today: aircraft, ships, trains, metro, light rail, buses and ferries (with the Transport for NSW key);
weather, forecast and air quality from Open-Meteo, the airport's METAR; the tide, swell and sea temperature (a model, see
below); sea-surface temperature against its normals; wildlife and marine mammals from iNaturalist; port calls at Port Botany and
Sydney; satellites, the sky and space weather; earthquakes, seismographs, weather balloons, Argo floats; internet health,
OpenStreetMap and Wikipedia edits.

What it lost with Boston's feeds and has not yet regained: everything on the streets (closures, roadwork, crashes, counters),
civic life (permits, meetings, service requests), events, venues, sport and news, weather warnings, radar, buoys, power, and
station departure boards. Part 1 below restores most of it from open New South Wales feeds.

## 1. Port the Sydney feeds that are open and need no key

Each line is one adapter unless it says otherwise. All were requested with Sydney parameters on 3 December and answered; the
registry record named in brackets holds the endpoint, licence and what the adapter must do.

| Order | What | Replaces in Boston | Size |
|---|---|---|---|
| 1 | **Live Traffic NSW hazards** (`livetraffic-hazards-public`): incidents, roadwork, major events, fires and floods on the roads, with coordinates, every 30 s. Fills the closures, roadwork and event layers at once. Its map file adds occupancy for 32 commuter car parks. | 8 road adapters and the geocoder | 1 day |
| 2 | **Fire and flood warnings**: Rural Fire Service incidents and fire danger ratings (`nsw-rfs-major-incidents`, `nsw-rfs-fire-danger`), SES Hazard Watch (`nsw-ses-hazard-watch`). The weather-alert layer and the storm rule already accept them. It is fire season. | NWS alerts, IPAWS, fire incidents | 1 day |
| 3 | **Electricity** (`aemo-nemweb-dispatch`): NSW price, demand and every generator's output each five minutes. The zip reader in `transit/_gtfs.ts` already exists. | ISO-NE, EIA | 1 day |
| 4 | **Air and water quality**: the NSW air-quality network (`nsw-air-quality-api`) and Beachwatch's 95 swimming sites with their daily pollution forecast (`beachwatch-nsw`). | AirNow, the Charles River flag | 1 day |
| 5 | **Planning**: development applications, construction and complying-development certificates from the Planning Portal (`nsw-eplanning-online-da` and its two siblings). Needs Boston's residential-address filter. | 5 permit adapters | 1–2 days |
| 6 | **Local earthquakes** (`ga-earthquakes`): Geoscience Australia sees the small NSW events USGS misses. | part of USGS | 2 hours |
| 7 | **Waves** (`aodn-wave-nrt-sydney`): the Sydney waverider buoy, to replace the modelled swell. **Outages** (`endeavour-energy-outages`): western Sydney only, one row a premises, so aggregate. | NDBC, NERACOOS, ODIN | 1 day |
| 8 | **Council meetings**: City of Sydney (`cos-moderngov-meetings`), Inner West and Waverley (`innerwest-infocouncil`). | 4 meeting adapters | 1 day |
| 9 | **News**: four RSS feeds, headline and link only, in the existing `news.ts` (`abc-news-nsw`, `city-hub-sydney`, `guardian-sydney`, `concrete-playground-sydney`). None states reuse terms for its feed; decide before switching on. | 5 news feeds | 1 hour |
| 10 | **Sport** (`squiggle-afl`): Swans and Giants fixtures and live scores. | college and league schedules | half a day |
| 11 | **Static layers, baked or loaded once**: EV chargers (`tfnsw-ev-charging-locations`), crash history (`nsw-crash-data`), bicycle counts (`city-of-sydney-bicycle-counts`), the Spit Bridge's opening times (`spit-bridge-openings`), marine notices (`tfnsw-marine-notices`, needs a gazetteer for bay names). | AFDC, crash portals, counters, drawbridge rules, notices to mariners | 2–3 days |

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

- **LiDAR** (ELVIS, 604 tiles, 2019–20). Building and tree heights; needs an AWS account or an emailed order, and a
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
