# Hand-over: Melbourne sources (workstream B)

Written on 4 December 2026 at the end of workstream B of `docs/MELBOURNE_PLAN.md`. Research and records only: no adapter, no
code and no existing file was changed.

## What was done

- **`docs/MELBOURNE_SOURCES.md`**: every Sydney source that runs, waits for a key or is baked, matched to its Victorian
  counterpart, with the Victoria-only sources after; the city facts for Melbourne's definition; per-source notes for each
  source an adapter will be built on.
- **`registry/melbourne/<domain>.json`**: 163 candidate records in the registry's shape, 89 verified, 28 needs-key, 20 restricted, 14 unavailable, 12 rejected.
  `registry/melbourne/_gaps.json`: 7 Sydney sources with no Melbourne counterpart.
- **`tests/fixtures/melbourne/`**: 72 trimmed real replies with capture times in its `README.md`.
- **`docs/MELBOURNE_KEYS.md`**: the keys, accounts and permissions, in order.

The survey ran from about 05:00 to 05:50 UTC (16:00 to 16:50 AEDT) on 4 December. The main session checked emergencies,
the City of Melbourne's sensors, aircraft, the national and global feeds and the city facts itself; four research agents
surveyed transit and roads, environment and water, civic life and culture, and the bake inputs, and their key claims were
requested again from the main session before they were recorded (the `KeyId` header and the `/api` prefix, the VicTraffic
feed, gtfs.zip's headers, EPA's `X-API-Key` and its website routes, the Williamstown tide, Squiggle's User-Agent rule, GA's
time fields, the Vicmap DEM tile and boundary counts, the OSM extract, the building footprints, the AusSeabed WCS, and
the City of Melbourne dataset fields, two of whose slugs and several field lists had been guessed and were corrected). Every request used a plain client named `open-data-client/1.0`; no account was made, no key used, no contact
detail sent, and no bot wall worked around.

## Not reached, and why

- **Websites that refuse a plain client**: the City of Melbourne's main site (council meetings, newsroom; CloudFront 403 on
  every page), emv.vic.gov.au, planning.vic.gov.au (PPARS), bpc.vic.gov.au (statewide building permits), transport.vic.gov.au
  (the department's copyright page, so the VicTraffic feed's terms are unknown), Yarra and Stonnington councils, Visit
  Melbourne, Arts Centre Melbourne, Museums Victoria's what's on, the Crime Statistics Agency's main site, the ABC's help
  centre. Recorded as unavailable or noted; not worked around.
- **Keyed APIs**: Transport Victoria, EPA Victoria, the PTV Timetable API and Servo Saver were not called with a key, so
  their fields are from documentation; none publishes an example reply to guests.
- **Squiggle**: no data request, because it requires a contact email in the User-Agent.
- **Not surveyed**: Sydney candidates with no obvious Victorian counterpart and little value — historical GTFS-R, on-time
  running, station facilities, myki tap data, natural disaster declarations, VICSES news, Ports Victoria notices to
  mariners and vessel movements, shark listening stations, ARPANSA's gamma network, City of Melbourne parking meters and restrictions (seen in the catalogue, not recorded).
  The static GTFS was read only in part (headers, SkyBus whole, three routes files): stops, trips and stop_times of the big
  folders sit behind tens of megabytes of shapes.
- **Bake inputs**: Overture's Melbourne buildings and water were not queried (DuckDB is not installed here); only the
  release listing was read. The Victorian LiDAR's ELVIS route could not be confirmed (land.vic.gov.au and ELVIS refuse a
  plain client). The finer bathymetry is an emailed order. Geoscience Australia's elevation services refuse a plain client.

## Surprises

1. **The City of Melbourne microclimate sensors stopped** on 22 November 2026 (six of the twelve months earlier), though the
   dataset says "every fifteen minutes".
2. **A live pedestrian layer exists**: `pedestrian-counting-system-past-hour-counts-per-minute`, 99 sensors every 15 minutes,
   48 minutes behind, while the hourly dataset the plan named runs a day behind.
3. **Transport activity counts**: 57 computer-vision sensors counting people, bikes, e-scooters and vehicle classes hourly.
   Recent rows have lost their geometry.
4. **VicEmergency's file names its staff**: each warning's `cap.contact` is a person's email address; triple-zero events
   name residential streets.
5. **CFA's developer JSON for ratings and bans is empty** (one byte), and CFA's RSS terms contradict its data.gov.au licence.
6. **The privacy rules let an air ambulance through**: Ambulance Victoria's AW139 flew as `HM4` under Babcock, which no
   current pattern catches. Workstream F should add the Victorian names (see the sources document, Air).
7. **Sydney's `carriers` includes `TFR`** (Toll Aviation), which flies Ambulance Victoria's King Airs and Defence work.
8. **The tide in Port Phillip runs four hours behind the Heads** in Open-Meteo's terms (226 min at high water, 263 at low),
   with a range about 0.6 of the open sea's. The sea-state adapter's point (harbour latitude at `ocean.near.west`) assumes
   open sea beside the harbour, which is Sydney's geography, not Melbourne's.
9. **EPA Victoria's website serves keyless JSON** for air, beaches and the Yarra under CC BY 4.0, while its API needs a key.
10. **VicTraffic's keyless back end** carries every Victorian road disruption (and some from NSW and SA), refreshed each
    minute, with no terms published.
11. **Two GTFS zips**: the copy on data.ptv.vic.gov.au is newer than the one the portal links to.
12. **Transport Victoria's OpenAPI files name the wrong key header** (`Ocp-Apim-Subscription-Key`, from a platform closed in
    September 2025); the gateway wants `KeyId`. Unplanned road disruptions need an `/api` path prefix the others lack.
13. **Geoscience Australia's `epicentral_time`** is eleven hours ahead of `origin_time` (local time labelled UTC). Sydney's
    record of the same service does not mention it.
14. **ACORN-SAT lists Sydney as 66214**, not the 66062 Sydney's record uses.
15. **Every Victorian electricity distributor forbids reuse**, and Melbourne Water forbids any reuse of its gauges.
16. **Squiggle now blocks non-compliant User-Agents** at its edge (since April 2026).
17. **aisstream.io closes on 31 December 2026** (already known for Sydney; it stays rejected).
18. **Terrarium is a surface model over central Melbourne** (the Rialto at 53 m): it cannot be the fallback there.
19. **The Vicmap DEM serves only LERC tiles**, no `exportImage`: the bake needs a LERC1 decoder.
20. **The City of Melbourne's footprints carry every tier's height in metres AHD**, so the CBD needs none of Sydney's
    building-part work; and its "street lights with emitted lux" are a 2014 grid of light readings, not lamps.
21. **OSM's coastline closes across the Yarra's mouth**: the bay is ocean, the tidal Yarra and Maribyrnong are rivers.

## For the other workstreams

- **A (city definition)**: the values are in the sources document under "City facts". `nemRegion` VIC1, `fireDistrict`
  Central, `iodaRegion` 175, `radioGrid` QF22, `geoidM` 5, `carriers` 68 codes, ports `port729` and `port383`, six AS
  numbers, YMML with runway pairs.
- **F (privacy)**: Babcock Mission Critical Services as a medical owner; `HM1`-`HM5` and `HEMS n` as medical callsigns;
  `VH-PV*` as government; keep `TFR` and `PFY` off `carriers`.
- **Adapters**: build first on keyless, verified, licence-clean sources (see the final list in the sources document's notes).
