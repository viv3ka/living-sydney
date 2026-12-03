# Sydney data sources

Researched on 3 December 2026. Every Boston source that runs live, waits for a key or is baked into the city was matched against what Greater Sydney publishes, along with the sources Boston verified but never used. Each Sydney candidate was requested that day with Sydney parameters (the box -34.10 to -33.60, 150.85 to 151.40). The candidates were first kept apart in `registry/sydney/`. Since the review of 3 December they are the registry itself: `registry/<domain>.json` holds Sydney's sources, both those that run and those waiting to be ported, and Boston's records moved to `registry/boston/`, which the server does not read. A candidate keeps the registry's own fields, plus `replaces` (the Boston ids it stands in for), `match` (same-source, equivalent, partial or new) and `adapterWork`; a record loses those three once its adapter runs. For a candidate, `verified` means the endpoint answered with the data described, and `needs-key` means the documentation was read but no key was used and no adapter is written. `DATA_SOURCES.md` lists those under "Need a key and an adapter". `ROADMAP.md` gives the order of work and `docs/KEYS.md` the keys and permissions.

## Where things stand

Boston uses 184 sources. For 89 of them Sydney has an open source that does the same job, and for 43 an open source that does part of it. 21 more need only a free key. Ten have only restricted or unavailable candidates, and 21 have nothing at all. Another 18 Sydney sources have no Boston counterpart and are worth having for their own sake.

Most of the same-source matches are global feeds that only need the new box: aircraft, satellites, space weather, iNaturalist, RIPE Atlas, OSM edits. The rest of the port is uneven, and the unevenness follows institutions rather than geography. Massachusetts published scattered municipal feeds. NSW publishes statewide ones: Live Traffic NSW, the Planning Portal, the Rural Fire Service and SES, Beachwatch and AEMO each cover the whole state with coordinates under a Creative Commons licence, and each replaces several Boston adapters at once. Boston also leaned on US federal agencies that put everything in the public domain: the National Weather Service, the FAA, NOAA's tide gauges. Their Australian counterparts are paid or closed.

### Transit and roads

Transport for NSW carries transit almost alone. Its GTFS-realtime feeds cover every mode under CC BY 4.0 with a free key, sent as `Authorization: apikey …`, and allow 5 requests a second and 60,000 a day per API. Sydney Trains, Metro and the Inner West light rail sit under `/v2/gtfs/`. Buses, ferries, the other light rail lines, NSW TrainLink and regional buses sit under `/v1/`. Alerts come only from v2. The Trip Planner's `departure_mon` stands in for MBTA predictions. The complete static GTFS is 285 MB, refreshed daily, and downloads without a key. It gives every trip a shape, but it has no `route_patterns.txt` and uses extended route types (700, 712 and 714 for buses), so `tools/bake/shapes.py` needs rework. Sydney has no public bike-share feed.

Live Traffic NSW publishes its hazards as plain GeoJSON at `livetraffic.com/traffic/hazards/{incident,roadwork,majorevent,fire,flood}.json`. It needs no key, refreshes every 30 seconds, and each file carries a rights block that points at the CC BY dataset. This one feed replaces Boston's work zones, street-use permits, traffic advisories and event closures. It arrives with coordinates, so Sydney needs no geocoder there. The site's `all-features.geojson` adds live occupancy for 32 commuter car parks and positions for 251 traffic cameras. Every camera image returned a "temporarily unavailable" page on the day of testing.

### The bake

ELVIS lists 604 LiDAR tiles over the box, flown in 2019 and 2020. They now sit in requester-pays S3 buckets, so a script needs an AWS account and pays for 135 GB of point-cloud transfer; otherwise a person orders the tiles through the ELVIS page and receives an emailed link. NSW publishes no height-above-ground product, so building and tree heights from LiDAR need a point-cloud step of our own. Two open layers ease this. NSW Spatial Services serves a 5 m elevation model through a keyless ImageServer, which is enough for the 31 m terrain grid. The Meta/WRI 1 m canopy height map (CC BY 4.0) places trees without any LiDAR.

Building heights come mostly from Overture, which gives a height for 67% of the box's 912,000 buildings. Every one of those buildings comes from Microsoft's machine-learned footprints or from OSM; Overture's other sources, Esri Community Maps and Google Open Buildings, do not reach Sydney. Microsoft's heights stop near 27 m, so the towers have to come from OSM, and there they hide in a second layer. OSM maps most CBD towers as a low podium carrying one or more building parts, and Overture publishes those parts in their own `building_part` layer, which `fetch_overture.py` now clips and the bake raises. Sydney Tower stands 309 m as a part of Westfield Sydney, whose own record has no height. Crown Sydney's tallest part reaches 271 m above a 40 m parent, and Chifley Tower's 217 m above 31 m. The box holds 2,935 parts on 1,361 buildings, with 707 of the parts in the CBD, and a bake without them would flatten the skyline. Where a building has no parts, OSM's `building:levels`, which 70% of CBD buildings carry, gives the next best height. The Opera House arrives as 12 parts with roof shapes but no heights, so it is built by hand in `tools/bake/cities/sydney_landmarks.py`.

The harbour needs a fix before anything else. OSM closes the coastline at the Heads, so Port Jackson, Middle Harbour and the Parramatta and Lane Cove rivers arrive as `river`, not `ocean`. `shore.py` and `bake.py` filter on `subtype='ocean'` and would draw the harbour as a lake. The NSW bathymetry mosaic (CC BY 4.0) gives the harbour floor. Geofabrik has no NSW extract, but openstreetmap.fr's `new_south_wales-latest.osm.pbf` (309 MB) covers the state.

### Weather, the largest hole

The Bureau of Meteorology answers our requests and refuses only default library User-Agents. Its terms, however, allow personal or in-house use only and forbid passing data on. Publishing its observations, warnings or radar requires registration as a data customer: A$1,335 to set up, A$1,282 a year for FTP access, and more for each product, radar alone A$1,098 a year. Two things are open: the river-height and rainfall bulletins (CC BY), and the tide predictions for Fort Denison and Botany Bay, which may be republished with a copyright line. Open-Meteo still serves Sydney forecasts from global models. Its BoM model has returned nulls since BoM stopped open delivery in June 2025. RainViewer shows Sydney rain, very likely drawn from BoM's radar, so it raises the same licence question. No open lightning source covers Australia. The port's first decision is whether to pay BoM, ask it for permission, or build the weather layer without it from Open-Meteo, the NSW air-quality network and the CC BY bulletins.

### Better than Boston

Several Sydney sources go further than their Boston counterparts. AEMO's NEMweb gives NSW electricity price, demand and every generator's output every five minutes, for any use with attribution. Beachwatch reports water quality and a daily pollution forecast for 95 swimming sites in the box. The Planning Portal's ePlanning API covers every council and is updated nightly, with coordinates. It lists development applications, construction certificates and complying-development certificates: 324 applications were lodged statewide between 1 and 3 December. Its records carry full street addresses, so the adapter needs Boston's residential filter. Endeavour Energy publishes live outages under ODbL at one row per premises, so the adapter must aggregate them. ARPANSA began a gamma-monitoring network in October 2025, and one of its probes stands at Lucas Heights, inside the box.

### Licence traps

Several clean feeds are closed by their terms rather than their servers.

- Sydney Airport serves live security-queue times for each terminal and the full flight board as JSON, but its site terms forbid automated retrieval.
- City of Sydney's What's On API lists 1,199 events with coordinates and would replace about eleven of Boston's calendars. It is website content rather than open data, and its rows carry organisers' emails and phone numbers.
- ARPANSA's gamma readings need written approval to republish, and its UV feed is CC BY-NC-ND.
- FuelCheck is CC BY-SA.
- Port Authority ship movements, Ausgrid outages and the Sydney Morning Herald's RSS are all rights reserved.
- The NRL draw is for personal use only.
- Manly Hydraulics Laboratory holds the only observed Fort Denison tide and the Sydney waverider buoy, but states no licence for either.
- Cesium ion's terms forbid copying or storing its data for offline or local use, so none of its global 3D content can be baked. Little is lost, since World Terrain's Sydney layer is Geoscience Australia's 5 m LiDAR model, which ELVIS serves, and World Bathymetry is a 450 m GEBCO grid off Sydney, far coarser than the NSW mosaic.
- Google's terms for its Photorealistic 3D Tiles, which ion also resells, forbid caching or extracting them, and forbid placing over them any 3D object traced or derived from them by hand or machine. The Opera House and Harbour Bridge hand models must therefore come from drawings and photographs, not from Google's city.

### What Sydney lacks

Sydney has no 311 system, and no council publishes its service requests. NSW Police and Fire and Rescue NSW publish no incident feeds, and BOCSAR publishes crime figures quarterly by council area. The FAA sources have no open counterpart. A NOTAM feed costs A$4,020 a year, Sydney's ATIS is voice only, and no pilot reports are distributed. No Sydney university publishes events through Localist or Trumba, and no major venue publishes a calendar feed. Snow emergencies, right-whale zones and the Charles River sailing flag have nothing to describe here.

## What needs a person

Several steps need a person rather than more research.

Free keys:
- the TfNSW Open Data Hub, for transit, car parks and cameras;
- API.NSW, for FuelCheck;
- BoM Space Weather Services;
- the keys Boston already listed: TomTom, HERE, Ticketmaster, OpenAQ, eBird and AIS Stream.

Permissions:
- Sydney Airport, for queue times and flights;
- City of Sydney, for What's On;
- ARPANSA, for the gamma readings;
- Manly Hydraulics Laboratory, for tides and waves;
- BoM, if the weather layer is to carry its observations.

ELVIS needs either an AWS account or an emailed order.

Three sources went untested:
- Opal tap counts, which answer 403 without a Referer header;
- the MHL API, which logs in with a public account built into its site, and which was not used without MHL's terms;
- the traffic-camera images.

The tables below list every Boston source in use and its Sydney candidates, as the survey left them on 3 December (the registry has moved on where adapters have since been ported); the Boston sources with no Sydney candidate, and the reasons, are in `registry/_gaps.json`. In each table, a Boston source with several Sydney candidates continues on the rows below it with the first column left blank.

## City and bake inputs

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Boston 3D Buildings (Existing) | [Geoscape Buildings (footprints with heights)](https://www.spatial.nsw.gov.au/news/dcs_spatial_services_secures_new_geoscape_datasets_for_whole-of-government_access) | partial | restricted | Licensed | Geoscape commercial licence | n/a |
|  | [Google Photorealistic 3D Tiles](https://developers.google.com/maps/documentation/tile/policies) | partial | restricted | Google Maps Platform API key with billi… | Google Maps Platform terms: no pre-fetching, stor… | n/a |
|  | [Vexcel 3D Cities](https://cesium.com/platform/cesium-ion/content/) | partial | restricted | Commercial licence through Cesium ion | Commercial partner licence; Cesium ion Terms of S… | n/a |
| Boston Buildings with Roof Breaks | [Geoscape Buildings (footprints with heights)](https://www.spatial.nsw.gov.au/news/dcs_spatial_services_secures_new_geoscape_datasets_for_whole-of-government_access) | partial | restricted | Licensed | Geoscape commercial licence | n/a |
| Boston park and street trees | [City of Sydney trees](https://data.cityofsydney.nsw.gov.au/) | equivalent | verified | none | CC BY 4.0 (hub item licence) | Paged ArcGIS query to CSV/GeoJSON; feed species/height into tree placement inside the LGA |
| BPDA 3D tile downloads | – | none | – | – | – | No open 3D building model or roofprints for Sydney: City of Sydney's massing model is AAM-licensed (Right to Know), NSW… |
| Cambridge buildings with heights | – | none | – | – | – | No council publishes footprints with measured heights (searched City of Sydney hub, data.nsw). Closest: OSM building:le… |
| MBTA GTFS (static) | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| Microsoft building footprints | [Overture Maps buildings (Sydney box)](https://docs.overturemaps.org/guides/buildings/) | same-source | verified | None | ODbL 1.0 (Overture buildings theme) | fetch_overture.py: change bbox to xmin 150.83, xmax 151.42, ymin -34.12, ymax -33.58, and… |
|  | [Google Open Buildings (v3 / 2.5D Temporal)](https://sites.research.google/gr/open-buildings/) | partial | rejected | none | CC BY 4.0 or ODbL 1.0 | n/a |
| Neighborhood boundaries | [NSW suburb and LGA boundaries (Administrative Boundaries Theme)](https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Administrative_Boundaries_Theme/FeatureServer) | equivalent | verified | none | CC BY 4.0 per Spatial Services web services terms… | Same bake.py HOODS loader; property 'suburbname' (title-case it) |
| OpenStreetMap (Geofabrik Massachusetts extract) | [OpenStreetMap NSW extract (openstreetmap.fr)](https://download.openstreetmap.fr/extracts/oceania/australia/) | equivalent | verified | None | ODbL 1.0, attribution required | Same osm_extract.py, new PBF URL; same size class as the Massachusetts file (312 MB) |
| Overture Maps base: water | [Overture Maps base: water (Sydney box)](https://docs.overturemaps.org/guides/base/) | same-source | verified | None | ODbL 1.0 | fetch_overture.py bbox change; shore.py and bake.py must union ocean with named estuary p… |
| Overture Maps buildings | [Overture Maps buildings (Sydney box)](https://docs.overturemaps.org/guides/buildings/) | same-source | verified | None | ODbL 1.0 (Overture buildings theme) | fetch_overture.py: change bbox to xmin 150.83, xmax 151.42, ymin -34.12, ymax -33.58, and… |
|  | [Cesium OSM Buildings](https://cesium.com/platform/cesium-ion/content/) | partial | rejected | Cesium ion account and access token | Cesium ion Terms of Service, Offline Use clause:… | n/a |
| Streetlight locations | [City of Sydney light poles and smart poles](https://data.cityofsydney.nsw.gov.au/) | partial | verified | none | CC BY 4.0 (hub item licence) | Merge Light_poles + Smart_poles into streetlights.csv (lon,lat) for bake.py |
|  | [Ausgrid - TfNSW street light locations](https://opendata.transport.nsw.gov.au/dataset/street-light-location) | partial | rejected | none | Creative Commons Attribution (per TfNSW hub) | n/a |
| Terrain Tiles (Terrarium) | [NSW 5 m Elevation ImageServer](https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_5M_Elevation/ImageServer) | equivalent | verified | none | CC BY 4.0 (Spatial Services web services terms);… | New small fetch script: tile the box into exportImage requests (EPSG:3857 or 4326, F32 TI… |
|  | [Terrain Tiles (Terrarium)](https://registry.opendata.aws/terrain-tiles/) | same-source | verified | None | Open, attribution required (sources incl. SRTM, G… | None: fill_dtm.py works unchanged once geo.py has the Sydney frame |
|  | [Cesium World Terrain](https://cesium.com/platform/cesium-ion/content/cesium-world-terrain/) | partial | restricted | Cesium ion account and access token | Cesium ion Terms of Service, Offline Use clause:… | n/a |
|  | [Cesium World Bathymetry](https://cesium.com/platform/cesium-ion/content/cesium-world-bathymetry/) | partial | rejected | Cesium ion account and access token | Cesium ion Terms of Service, Offline Use clause:… | n/a |
| USGS 3DEP LiDAR ground elevation | [NSW Spatial Services 1 m LiDAR DEM tiles (via ELVIS)](https://elevation.fsdf.org.au/) | equivalent | key | S3 Requester Pays (AWS credentials) or… | CC BY 4.0 (NSW Spatial Services) | fetch via aws s3 cp --request-payer; rasters.py already reprojects any CRS (tiles are EPS… |
|  | [NSW 5 m Elevation ImageServer](https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_5M_Elevation/ImageServer) | equivalent | verified | none | CC BY 4.0 (Spatial Services web services terms);… | New small fetch script: tile the box into exportImage requests (EPSG:3857 or 4326, F32 TI… |
|  | [Cesium World Terrain](https://cesium.com/platform/cesium-ion/content/cesium-world-terrain/) | partial | restricted | Cesium ion account and access token | Cesium ion Terms of Service, Offline Use clause:… | n/a |
| USGS 3DEP LiDAR height above ground, 2 m | [NSW Spatial Services LiDAR point clouds (via ELVIS)](https://elevation.fsdf.org.au/) | partial | key | Catalogue API: none, but CloudFront ans… | CC BY 4.0 (NSW Spatial Services; ELVIS shows CC B… | New fetch step replacing fetch_hag.py: list tiles from ELVIS catalogue (or a saved list),… |
|  | [Meta/WRI global canopy height 1 m (v1)](https://registry.opendata.aws/dataforgood-fb-forests/) | partial | verified | none | CC BY 4.0 | Use as the canopy source for bake.py tree placement (local maxima) instead of LiDAR HAG;… |
|  | [Greater Sydney Region Tree Canopy 2024/25](https://datasets.seed.nsw.gov.au/dataset/greater-sydney-region-tree-canopy-202425) | partial | restricted | none | CC BY-NC-ND 4.0 (2022 raster: 'OEH licence'); onl… | n/a unless the licence changes; Meta canopy height is the open alternative |
| USGS LiDAR MA Central Eastern 2021 | [NSW Spatial Services LiDAR point clouds (via ELVIS)](https://elevation.fsdf.org.au/) | partial | key | Catalogue API: none, but CloudFront ans… | CC BY 4.0 (NSW Spatial Services; ELVIS shows CC B… | New fetch step replacing fetch_hag.py: list tiles from ELVIS catalogue (or a saved list),… |

New for Sydney (1):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [NSW bathymetry from multibeam and marine LiDAR surveys](https://datasets.seed.nsw.gov.au/dataset/nsw-bathymetry-sourced-from-multibeam-and-marine-lidar-surveys) | NSW DCCEEW (SEED) | verified | none (download redirects to a presigned… | CC BY 4.0 | Depth DEM (AHD) mosaic: 2018 marine LiDAR over multibeam since 2005; MGA56 |

## Transit

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Amtrak live trains (Amtraker v3) | [NSW TrainLink regional trains realtime (nswtrains feeds)](https://opendata.transport.nsw.gov.au/dataset/public-transport-realtime-vehicle-positions) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | drop the Amtraker adapter; same GTFS-R decoder as tfnsw-gtfsr-vehicle-positions |
| Bluebikes GBFS | [Bike share parking (dockless e-bike bays)](https://data.cityofsydney.nsw.gov.au/) | partial | verified | none | CC BY 4.0 (hub item licence) | static layer only; Bluebikes adapter has nothing to read |
| Brockton Area Transit static | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| Massport and Logan Express schedules | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| MBTA GTFS-realtime feeds | [Public Transport - Realtime Vehicle Positions (v1 + v2)](https://opendata.transport.nsw.gov.au/dataset/public-transport-realtime-vehicle-positions-v2) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new adapter: GTFS-R protobuf decoder (Boston adapter reads MBTA JSON:API), one fetch per… |
|  | [Public Transport - Realtime Trip Update (v1 + v2)](https://opendata.transport.nsw.gov.au/dataset/public-transport-realtime-trip-update-v2) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same protobuf decoder as vehicle positions; join to baked GTFS stops |
| MBTA LAMP performance data | [Historical GTFS and GTFS Realtime API](https://opendata.transport.nsw.gov.au/dataset/historical-gtfs-and-gtfs-realtime) | partial | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | offline analysis only, like LAMP |
|  | [Buses - On-time Running (monthly)](https://opendata.transport.nsw.gov.au/dataset/buses-on-time-running) | partial | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | context panel; XLSX needs a parser |
| MBTA live vehicles | [Public Transport - Realtime Vehicle Positions (v1 + v2)](https://opendata.transport.nsw.gov.au/dataset/public-transport-realtime-vehicle-positions-v2) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new adapter: GTFS-R protobuf decoder (Boston adapter reads MBTA JSON:API), one fetch per… |
| MBTA monthly ridership by mode | [Opal Trips - All Modes (monthly)](https://opendata.transport.nsw.gov.au/dataset/opal-trips-all-modes) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new CSV loader for a context panel |
|  | [Train, Metro and Light Rail Station Entries and Exits (monthly)](https://opendata.transport.nsw.gov.au/dataset/train-station-entries-and-exits-data) | partial | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | per-station panel stat; join on station name |
| MBTA open data portal datasets | [TfNSW Open Data Hub catalogue (CKAN)](https://opendata.transport.nsw.gov.au/developers/documentation) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | none; reference for build-time lookups |
| MBTA predictions (on demand) | [Trip Planner APIs: departure_mon (stop departures)](https://opendata.transport.nsw.gov.au/dataset/trip-planner-apis) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new on-demand handler in the vehicles adapter: map stop id -> departure_mon, show route,… |
| MBTA route shapes | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| MBTA service alerts and elevator/escalator outages | [Public Transport - Realtime Alerts v2](https://opendata.transport.nsw.gov.au/dataset/public-transport-realtime-alerts-v2) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new parser (GTFS-R alerts, JSON variant avoids protobuf); stop coordinates from baked GTF… |
| MBTA stations | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
|  | [Public Transport - Location Facilities and Operators](https://opendata.transport.nsw.gov.au/dataset/public-transport-location-facilities-and-operators) | partial | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new static loader (CSV) or derive stations from baked GTFS stops with location_type=1; jo… |
| MWRTA static schedule | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| Other Massachusetts RTA and coach schedules | [TfNSW Timetables Complete GTFS (static)](https://opendata.transport.nsw.gov.au/dataset/timetables-complete-gtfs) | equivalent | verified | none for this hub download (the api.tra… | Creative Commons Attribution (TfNSW hub) | shapes.py: replace route_patterns.txt with most-frequent shape_id per route+direction, ma… |
| TransitMatters slow zones | – | none | – | – | – | No Sydney Trains speed-restriction or slow-zone data found. Open Data Hub has bus on-time running (monthly XLSX) and tr… |
| University shuttles on Passio Go | – | none | – | – | – | No separate shuttle feeds found. Private operators (Manly Fast Ferry ferries/MFF, contract buses, regionbuses/sydneysur… |

New for Sydney (1):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Opal Tap Data (hourly taps by centre, 15-minute refresh)](https://opendata.transport.nsw.gov.au/dataset/opal-patronage) | Transport for NSW | restricted | none stated | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | Daily text files: date, mode, region (Sydney CBD, Parramatta, Chatswood, ...), tap_hour,… |

## Roads

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Alternative fuel stations: EV charging | [EV Charging Locations in NSW](https://opendata.transport.nsw.gov.au/dataset/ev-charging-locations) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | replace AFDC (US-only) adapter with a CSV loader; same marker rendering |
| Bicycle and pedestrian counts | [Bicycle count surveys and sites (twice yearly)](https://data.cityofsydney.nsw.gov.au/) | equivalent | verified | none | CC BY 4.0 (hub item licence) | ArcGIS query instead of CKAN SQL; join sites |
| Boston Marathon and Patriots Day closures | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| Bridge inventory | [NSW Transport Theme - Crossing (bridges, tunnels, culverts)](https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Transport_Theme/FeatureServer) | equivalent | verified | none | Data.NSW lists 'Licence not specified' (2026); ol… | build-time bake |
| Brookline alert center | – | none | – | – | – | No council alert RSS found. Nearest statewide flag is Live Traffic's undocumented emergency-banner.json (HTTP 200, [] t… |
| Census batch geocoder | [NSW Geocoded Addressing Theme - AddressPoint](https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Geocoded_Addressing_Theme/FeatureServer) | equivalent | verified | none | Data.NSW lists 'Not Specified'; older FSDF Addres… | swap geocoder helper; normalise 'NUMBER STREET SUBURB' upper-case |
| City of Boston EV charging locations | [EV Charging Locations in NSW](https://opendata.transport.nsw.gov.au/dataset/ev-charging-locations) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | replace AFDC (US-only) adapter with a CSV loader; same marker rendering |
|  | [Electric vehicle charging bays](https://data.cityofsydney.nsw.gov.au/) | equivalent | verified | none | CC BY 4.0 (hub item licence) | optional; ArcGIS query reuse |
| City services status and snow emergencies | – | none | – | – | – | No machine-readable council service-status feed. City of Sydney hub (203 services) has none; Data.NSW 'Sydney City Coun… |
| Connected Work Zones feed (CWZ 1.0 / WZDx) | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| Daily bicycle and vehicle counts | [Bicycle count surveys and sites (twice yearly)](https://data.cityofsydney.nsw.gov.au/) | equivalent | verified | none | CC BY 4.0 (hub item licence) | ArcGIS query instead of CKAN SQL; join sites |
| Excavation, obstruction and traffic-clearance permits | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| IMPACT crash portal | [NSW Crash Data (Centre for Road Safety)](https://opendata.transport.nsw.gov.au/dataset/nsw-crash-data) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | build-time XLSX -> GeoJSON bake (clip to bbox); serve static |
| MassDOT EV stations | [EV Charging Locations in NSW](https://opendata.transport.nsw.gov.au/dataset/ev-charging-locations) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | replace AFDC (US-only) adapter with a CSV loader; same marker rendering |
| Miovision intersection counts | [NSW Roads Traffic Volume Counts (API + bulk CSV)](https://opendata.transport.nsw.gov.au/dataset/nsw-roads-traffic-volume-counts-api) | equivalent | verified | API: free key (header 'Authorization: a… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new SQL query adapter (key) for last-week hourly counts at in-box permanent stations; yea… |
| Open Charge Map | [Open Charge Map](https://openchargemap.org/site/develop/api) | same-source | key | free key (key param or X-API-Key header) | CC BY 4.0 for OCM-contributed data (as Boston) | same adapter, change bbox |
| Parking meters | [Ticket parking rates (meter tariff areas)](https://data.cityofsydney.nsw.gov.au/) | partial | verified | none | CC BY 4.0 (hub item licence) | static polygon layer |
| Police crash data | [NSW Crash Data (Centre for Road Safety)](https://opendata.transport.nsw.gov.au/dataset/nsw-crash-data) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | build-time XLSX -> GeoJSON bake (clip to bbox); serve static |
| Police crash log | [NSW Crash Data (Centre for Road Safety)](https://opendata.transport.nsw.gov.au/dataset/nsw-crash-data) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | build-time XLSX -> GeoJSON bake (clip to bbox); serve static |
|  | [Historical Traffic API (Live Traffic incidents, last 3 months)](https://opendata.transport.nsw.gov.au/dataset/historical-traffic-api) | partial | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new adapter: recent CRASH incidents in box, days not months behind |
| Public Works active work zones | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| Real-time traffic flow | [HERE Traffic API v7 flow and incidents](https://www.here.com/docs/bundle/traffic-api-v7-api-reference/page/index.html) | same-source | key | free key | HERE terms; attribution required; caching limits | same adapters, change bbox |
| Snow emergency parking and routes | – | none | – | – | – | Snow-related; Sydney has no snow emergencies. (Live Traffic alpine.json covers the Snowy Mountains only and was empty.) |
| Snow emergency status and tow routes | – | none | – | – | – | Snow-related; Sydney has no snow emergencies. (Live Traffic alpine.json covers the Snowy Mountains only and was empty.) |
| Special event and block party street use | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| Street sweeping calendar | – | none | – | – | – | No dataset: City of Sydney hub and Data.NSW search ('street sweeping', 0 results) have none; Burwood and Willoughby pub… |
| Street sweeping today | – | none | – | – | – | No dataset: City of Sydney hub and Data.NSW search ('street sweeping', 0 results) have none; Burwood and Willoughby pub… |
| Toll gantries | [NSW Toll Road Data (Transurban traffic at toll points)](https://nswtollroaddata.com/data-download/) | partial | verified | none | CC BY 4.0 (stated on the site) | build-time only |
| Traffic count stations and AADT | [NSW Roads Traffic Volume Counts (API + bulk CSV)](https://opendata.transport.nsw.gov.au/dataset/nsw-roads-traffic-volume-counts-api) | equivalent | verified | API: free key (header 'Authorization: a… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | new SQL query adapter (key) for last-week hourly counts at in-box permanent stations; yea… |
| Traffic flow vector tiles | [TomTom traffic flow tiles and incidents](https://developer.tomtom.com/traffic-api/documentation) | same-source | key | free key | TomTom terms; attribution required | same adapters, change bbox and tile range |
| Traffic incidents | [TomTom traffic flow tiles and incidents](https://developer.tomtom.com/traffic-api/documentation) | same-source | key | free key | TomTom terms; attribution required | same adapters, change bbox and tile range |
| Traffic incidents | [HERE Traffic API v7 flow and incidents](https://www.here.com/docs/bundle/traffic-api-v7-api-reference/page/index.html) | same-source | key | free key | HERE terms; attribution required; caching limits | same adapters, change bbox |
| Vision Zero crash records | [NSW Crash Data (Centre for Road Safety)](https://opendata.transport.nsw.gov.au/dataset/nsw-crash-data) | equivalent | verified | none | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | build-time XLSX -> GeoJSON bake (clip to bbox); serve static |
| Weekly traffic advisories | [Live Traffic NSW hazards (public site JSON)](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | verified | none | Each file's rights block: copyright Transport for… | one new GeoJSON adapter (6 files); coordinates included, so no geocoding; majorevent repl… |
|  | [Live Traffic Hazards API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-hazards) | equivalent | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | same adapter as the public JSON with key header; prefer this once a key exists |
| Work zone feed registry | – | none | – | – | – | WZDx is a US standard; no Australian registry. Live Traffic roadwork (statewide) is the single work-zone source. |

New for Sydney (4):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Car Park API (Park&Ride occupancy)](https://opendata.transport.nsw.gov.au/dataset/car-park-api) | Transport for NSW | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | JSON occupancy by facility, park and zone |
| [Live Traffic Cameras API](https://opendata.transport.nsw.gov.au/dataset/live-traffic-cameras) | Transport for NSW | key | free key (header 'Authorization: apikey… | CC BY 4.0 (Open Data Hub 'Data Licence' page and… | GeoJSON: image URL, position, view description |
| [Live Traffic NSW combined map layer (cameras, Park&Ride occupancy, rest areas)](https://www.livetraffic.com/) | Transport for NSW (Live Traffic NSW) | verified | none | Not stated in this file (hazard files carry the T… | GeoJSON (780 kB) mixing hazards, liveCams (title, view, direction, image href), carpark (… |
| [NSW FuelCheck Fuel API (live fuel prices)](https://api.nsw.gov.au/Product/Index/22) | NSW Department of Customer Service | key | api.nsw account: API key + secret -> OA… | Data.NSW FuelCheck listing: CC BY-SA (share-alike) | JSON stations and prices (v1 NSW, v2 NSW+TAS); /prices/new gives deltas |

## Air

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| adsb.lol API | [adsb.lol API over Sydney](https://api.adsb.lol/docs) | same-source | verified | none (free key raises limit) | ODbL 1.0 | same fallback, change point |
| AWC SIGMET JSON | [AWC international SIGMETs (Melbourne/Brisbane FIRs)](https://aviationweather.gov/data/api/) | equivalent | verified | none | US government work | same AWC client, isigmet endpoint, polygon filter |
| Callsign routes and airlines (Virtual Radar Server) | [Callsign routes (Virtual Radar Server) for Australian carriers](https://github.com/vradarserver/standing-data) | same-source | verified | none | CC0 1.0 | none; prefixes load on demand |
| clowd.io D-ATIS | – | none | – | – | – | Sydney ATIS (118.55/126.25) is voice only; airlines get D-ATIS over ACARS. atis.info and clowd.io cover US airports onl… |
| FAA airport events JSON | [Airservices WebTrak Sydney (flight tracks and noise monitors)](https://www.airservicesaustralia.com/community/environment/aircraft-noise/webtrak/) | partial | restricted | click-through Terms of Use on entry | WebTrak Terms of Use (click-through; not accepted) | none unless Airservices grants access; infer runway mode from ADS-B instead |
| FAA NAS airport status | [Airservices ATM network performance dashboard (Ground Delay Program tally)](https://www.airservicesaustralia.com/australian-aviation-network-performance) | partial | verified | none | Airservices copyright; no open licence stated | new HTML parser; poll daily; show 'yesterday at SYD: N GDP hours, M cancellations' |
| FAA operations plan | [Airservices ATM network performance dashboard (Ground Delay Program tally)](https://www.airservicesaustralia.com/australian-aviation-network-performance) | partial | verified | none | Airservices copyright; no open licence stated | new HTML parser; poll daily; show 'yesterday at SYD: N GDP hours, M cancellations' |
| FAA runways (ArcGIS) | [OurAirports airports and runways (YSSY, YSBK, YSRI, YSCN)](https://ourairports.com/data/) | same-source | verified | none | Public domain | none; runway inference uses YSSY rows |
| FAA temporary flight restrictions | [Airservices NAIPS NOTAMs / NOTAM Web Service](https://data.airservicesaustralia.com/data-product/flight-briefing-data) | partial | restricted | NAIPS account login; SOAP web service b… | Airservices subscription terms | credentialled adapter only if the user buys access |
| FAA UAS facility maps | [Drone Data Map: local drone rules (parks, marine parks, prisons)](https://www.drones.gov.au/policies-and-programs/initiatives/drone-rule-digitisation) | partial | verified | none | Not stated on the ArcGIS items; department asks d… | new ArcGIS join (rules table + CAPAD polygons); bake, not poll |
| Live aircraft positions (adsb.fi, fallback adsb.lol) | [Live aircraft positions over Sydney (adsb.fi)](https://github.com/adsbfi/opendata) | same-source | verified | none | adsb.fi: personal, non-commercial use, must cite… | same adapter; centre -33.946,151.177; runway inference against YSSY 16L/34R, 16R/34L, 07/… |
| Logan D-ATIS | – | none | – | – | – | Sydney ATIS (118.55/126.25) is voice only; airlines get D-ATIS over ACARS. atis.info and clowd.io cover US airports onl… |
| OpenSky Network states | [OpenSky Network states over Sydney](https://openskynetwork.github.io/opensky-api/rest.html) | same-source | verified | none for limited anonymous use (OAuth2… | Research and non-commercial use (OpenSky terms) | none unless used; bbox params |
| OurAirports airports and runways | [OurAirports airports and runways (YSSY, YSBK, YSRI, YSCN)](https://ourairports.com/data/) | same-source | verified | none | Public domain | none; runway inference uses YSSY rows |
| Pilot reports (PIREP) | – | none | – | – | – | AWC returned 204 (no reports) for 300 nm of YSSY over 24 h and for the whole of SE Australia over 48 h; Australian spec… |
| SondeHub radiosondes | [SondeHub radiosondes from Sydney Airport (94767) and neighbours](https://github.com/projecthorus/sondehub-infra/wiki/API-(Beta)) | same-source | verified | none | CC BY-SA 2.0 (as published by the project; not re… | same adapter; centre and radius |
| TSA typical checkpoint waits at BOS | [Sydney Airport live security wait times by terminal](https://www.sydneyairport.com.au/info-sheet/terms) | equivalent | restricted | none | SACL website terms: cl. 3.3.8 forbids automated r… | tiny JSON parser once permission is granted |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [AWC METAR/TAF for YSSY, YSRI (YSBK listed)](https://aviationweather.gov/data/api/) | NWS Aviation Weather Center (relaying B… | verified | none | US government work (BoM-originated observations) | METAR/TAF JSON |
| [Sydney Airport arrivals and departures board](https://www.sydneyairport.com.au/info-sheet/terms) | Sydney Airport Corporation (SACL) | restricted | none | Same SACL terms: no automated retrieval or republ… | JSON (undocumented) |

## Sea and harbour

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Aids to navigation discrepancies | [Transport for NSW Maritime current marine notices](https://www.nsw.gov.au/driving-boating-and-transport/using-waterways-boating-and-transport-information/restrictions-and-closures-on-nsw-waterways/marine-notices) | partial | verified | none | nsw.gov.au content CC BY 4.0 ('(c) State of New S… | New HTML scraper + gazetteer lookup for bays/points |
| AIS Stream | [aisstream.io websocket, Sydney box](https://aisstream.io/documentation) | same-source | key | free API key (server side) | Service terms; no SLA | Same adapter, bbox; likely moot |
| AISHub data exchange | [AISHub data exchange, Sydney box](https://www.aishub.net/api) | same-source | key | username for stations sharing a receiver | Member terms | Same adapter, bbox |
| Boston Harbor City Cruises | – | none | – | – | – | Private harbour operators (Manly Fast Ferry, Captain Cook Cruises etc.) not checked individually; some may be in TfNSW… |
| Boston Light, Bunker Hill and Dorchester Heights webcams | – | none | – | – | – | No public-domain harbour webcam found: Port Authority site is all-rights-reserved, Coastalwatch is commercial, MHL webc… |
| Broadcast Notices to Mariners, Sector Boston | [Transport for NSW Maritime current marine notices](https://www.nsw.gov.au/driving-boating-and-transport/using-waterways-boating-and-transport-information/restrictions-and-closures-on-nsw-waterways/marine-notices) | partial | verified | none | nsw.gov.au content CC BY 4.0 ('(c) State of New S… | New HTML scraper + gazetteer lookup for bays/points |
|  | [AMSA maritime safety information database (NAVAREA X / AUSCOAST)](https://www.amsa.gov.au/safety-navigation/navigation-systems/maritime-safety-information) | equivalent | unavailable | none | AMSA website terms (not read) | none |
| CAMNET haze cameras, Boston and Blue Hill | – | none | – | – | – | No Sydney visibility/haze camera network found; NSW AQ API visibility (NEPH) is the numeric substitute. |
| Charles River sailing flag | – | none | – | – | – | No community sailing flag feed in Sydney. Nearest: Beachwatch (water quality) and SLSA Beachsafe patrol status (API ter… |
| Drawbridge operation regulations, 33 CFR 117 | [Spit Bridge opening times](https://www.nsw.gov.au/driving-boating-and-transport/using-waterways-boating-and-transport-information/navigation-communication-maps-times-and-restrictions/spit-bridge-openings) | equivalent | verified | none | CC BY 4.0 (nsw.gov.au) | Static table in config; animate span at scheduled times |
| Harbor Islands, Cathleen Stone Island and Provincetown ferr… | [TfNSW ferries GTFS and GTFS-realtime (Sydney Ferries, private operators)](https://opendata.transport.nsw.gov.au/) | equivalent | key | free key, header 'Authorization: apikey… | TfNSW Open Data licence (CC BY 4.0) | Transit domain (GTFS-R decoder) |
| Local Notices to Mariners (Maritime Safety Information) | [Transport for NSW Maritime current marine notices](https://www.nsw.gov.au/driving-boating-and-transport/using-waterways-boating-and-transport-information/restrictions-and-closures-on-nsw-waterways/marine-notices) | partial | verified | none | nsw.gov.au content CC BY 4.0 ('(c) State of New S… | New HTML scraper + gazetteer lookup for bays/points |
|  | [AMSA maritime safety information database (NAVAREA X / AUSCOAST)](https://www.amsa.gov.au/safety-navigation/navigation-systems/maritime-safety-information) | equivalent | unavailable | none | AMSA website terms (not read) | none |
| MBTA ferries | [TfNSW ferries GTFS and GTFS-realtime (Sydney Ferries, private operators)](https://opendata.transport.nsw.gov.au/) | equivalent | key | free key, header 'Authorization: apikey… | TfNSW Open Data licence (CC BY 4.0) | Transit domain (GTFS-R decoder) |
| Open Waters AIS | [Open Waters AIS, Sydney box](https://openwaters.io/ais) | same-source | verified | none; optional token | Free personal use, beta; volunteer data CC0, aggr… | Same adapter, new bbox; ferry de-dup by name against TfNSW feed |
| PortWatch daily port calls, Boston | [IMF PortWatch daily port calls, Port Botany and Sydney](https://portwatch.imf.org/) | same-source | verified | none | IMF terms; attribute IMF PortWatch | Same adapter, two port ids |
| Right whale slow zones and seasonal speed areas | – | none | – | – | – | No dynamic vessel speed zones in NSW (approach distances are static rules). Whale sightings: ORRCA census and NPWS Wild… |
| Seaport Ferry (North Station-Fan Pier) | – | none | – | – | – | Private harbour operators (Manly Fast Ferry, Captain Cook Cruises etc.) not checked individually; some may be in TfNSW… |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Port Authority of NSW daily vessel movements and cruise schedule](https://www.portauthoritynsw.com.au/port-operations/sydney-harbour/sydney-harbour-daily-vessel-movements) | Port Authority of New South Wales | restricted | none | 'no part of any Website Content may in any form o… | server-rendered HTML table |
| [SharkSmart tagged-shark listening stations](https://www.sharksmart.nsw.gov.au/shark-activity) | NSW DPIRD (SharkSmart) | unavailable | none | not stated | detections of tagged sharks at VR4G receivers |

## Environment: weather, air, water, energy

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| 48 h forecast and 10 day history | [BoM website/app API (api.weather.bom.gov.au v1)](https://www.bom.gov.au/resources/data-services) | equivalent | restricted | none | Every response: 'This application programming int… | none (not usable) |
|  | [Open-Meteo forecast and archive, Sydney](https://open-meteo.com/en/docs) | same-source | verified | none | CC BY 4.0; free tier non-commercial | Same adapter, new lat/lon + timezone |
| AirNow monitoring sites | [NSW Air Quality Data API](https://data.airquality.nsw.gov.au/docs/index.html) | equivalent | verified | none | CC BY (data.gov.au lists CC BY 3.0 AU; SEED lists… | New POST client + parser; site list cached daily |
| Airport weather stations | [METAR, Sydney Airport (YSSY)](https://aviationweather.gov/data/api/) | same-source | verified | none | US Government work, public domain (AWC); original… | Same adapter, ids=YSSY |
| AQI, pollutants and UV | [NSW Air Quality Data API](https://data.airquality.nsw.gov.au/docs/index.html) | equivalent | verified | none | CC BY (data.gov.au lists CC BY 3.0 AU; SEED lists… | New POST client + parser; site list cached daily |
|  | [Open-Meteo air quality (CAMS), Sydney](https://open-meteo.com/en/docs/air-quality-api) | same-source | verified | none | CC BY 4.0 (CAMS via Open-Meteo) | Same adapter, new lat/lon; switch us_aqi to NSW categories |
|  | [ARPANSA real-time UV index](https://www.arpansa.gov.au/services/monitoring/ultraviolet-radiation-monitoring/ultraviolet-radation-data-information) | partial | verified | none | CC BY-NC-ND 4.0; attribution 'UV observations cou… | New small XML parser (location id=Sydney) |
| Blue Hill Observatory | [BoM 72-hour station observations (JSON)](https://www.bom.gov.au/catalogue/data-feeds.shtml) | equivalent | restricted | none | BoM copyright notice (bom.gov.au/other/copyright.… | New JSON parser (observations.data[]); only after a Registered User licence or written pe… |
| Boston daily normals and records since 1872 | [SILO station point data, Sydney Observatory Hill 066062](https://www.longpaddock.qld.gov.au/silo/api-documentation/) | equivalent | key | SILO registration: username + password;… | CC BY 4.0 (SILO, as published) | New CSV parser; compute daily normals/records |
|  | [Meteostat bulk data, Sydney Observatory Hill (94768)](https://dev.meteostat.net/bulk/) | partial | verified | none | CC BY-NC 4.0 (as commonly published; not re-read) | New CSV parser; precompute in bake |
|  | [ACORN-SAT homogenised daily temperature, Sydney 066062](https://www.bom.gov.au/climate/data/acorn-sat/) | partial | verified | none | ACORN-SAT page: 'all maps, graphs and diagrams in… | Bake-time parse; compute normals/records |
| Boston gasoline price | – | none | – | – | – | NSW FuelCheck API (API.NSW key) is the Sydney source; it is in another researcher's scope. |
| Boston Harbor PORTS current and wind | [Manly Hydraulics Laboratory real-time data (Fort Denison tide, water levels, waves, rain, webcams)](https://mhl.nsw.gov.au/Data-OceanTide) | equivalent | restricted | none | No licence on site; data.gov.au lists 'Not Specif… | New JSON client once terms are confirmed |
| Boston Harbor tide | [BoM tide predictions, Sydney (Fort Denison) and Botany Bay](https://www.bom.gov.au/oceanography/projects/ntc/nsw_tide_tables.shtml) | partial | verified | none | BoM Tidal Information Conditions of Use: publicat… | Bake-time PDF parse (pdftotext) to a JSON table; runtime cosine interpolation between hig… |
|  | [Manly Hydraulics Laboratory real-time data (Fort Denison tide, water levels, waves, rain, webcams)](https://mhl.nsw.gov.au/Data-OceanTide) | equivalent | restricted | none | No licence on site; data.gov.au lists 'Not Specif… | New JSON client once terms are confirmed |
|  | [Open-Meteo marine forecast off Sydney](https://open-meteo.com/en/docs/marine-weather-api) | same-source | verified | none | CC BY 4.0 non-commercial | Same adapter, new point |
| BuoyBarn: UMaine A01, Stone Living Lab, harbor gauges | [AODN near-real-time wave buoys: MHL Sydney waverider and IMOS Collaroy-Narrabeen](https://portal.aodn.org.au/) | equivalent | verified | none | CC BY 4.0 (netCDF license attribute); acknowledge… | New WFS client; newest per site_name |
| Buoys and coastal stations | [Manly Hydraulics Laboratory real-time data (Fort Denison tide, water levels, waves, rain, webcams)](https://mhl.nsw.gov.au/Data-OceanTide) | equivalent | restricted | none | No licence on site; data.gov.au lists 'Not Specif… | New JSON client once terms are confirmed |
|  | [AODN near-real-time wave buoys: MHL Sydney waverider and IMOS Collaroy-Narrabeen](https://portal.aodn.org.au/) | equivalent | verified | none | CC BY 4.0 (netCDF license attribute); acknowledge… | New WFS client; newest per site_name |
| Charles River flagging program | [Beachwatch beach pollution forecasts and water quality](https://www.beachwatch.nsw.gov.au/) | equivalent | verified | none | CC BY (data.gov.au lists CC BY 3.0 AU; DCCEEW pub… | New GeoJSON parser (point per site) |
| Current weather at Logan | [BoM 72-hour station observations (JSON)](https://www.bom.gov.au/catalogue/data-feeds.shtml) | equivalent | restricted | none | BoM copyright notice (bom.gov.au/other/copyright.… | New JSON parser (observations.data[]); only after a Registered User licence or written pe… |
|  | [BoM website/app API (api.weather.bom.gov.au v1)](https://www.bom.gov.au/resources/data-services) | equivalent | restricted | none | Every response: 'This application programming int… | none (not usable) |
|  | [METAR, Sydney Airport (YSSY)](https://aviationweather.gov/data/api/) | same-source | verified | none | US Government work, public domain (AWC); original… | Same adapter, ids=YSSY |
|  | [Open-Meteo forecast and archive, Sydney](https://open-meteo.com/en/docs) | same-source | verified | none | CC BY 4.0; free tier non-commercial | Same adapter, new lat/lon + timezone |
| CWOP / MADIS | – | none | – | – | – | Not tested for Australia. Home-station alternatives: Met Office WOW (API terms not found), Weather Underground (PWS-own… |
| Gamma radiation, Boston | [ARPANSA Environmental Radiation Monitoring System, latest readings](https://www.arpansa.gov.au/understanding-radiation/radmap-aus/environmental-radiation-monitoring-system-erms) | equivalent | restricted | none | ARPANSA copyright: personal, non-commercial or ed… | New ArcGIS query parser |
| IEM current ASOS values | [IEM current values, AU__ASOS network](https://mesonet.agron.iastate.edu/api/1/docs) | same-source | verified | none | Data from METAR; IEM asks for credit (as commonly… | Change network param |
| ISO New England five-minute fuel mix and load | [AEMO NEMweb 5-minute dispatch (price, demand, unit SCADA)](https://nemweb.com.au/Reports/Current/) | equivalent | verified | none | AEMO Copyright Permissions: 'general permission f… | New: list dir, fetch newest zip, unzip, parse D,DISPATCH,PRICE/REGIONSUM and UNIT_SCADA r… |
|  | [Open Electricity API v4 (ex-OpenNEM)](https://docs.openelectricity.org.au/api-reference/overview/) | equivalent | key | API key (Authorization: Bearer), platfo… | CC BY-NC 4.0 for data (platform.openelectricity.o… | New JSON client with Bearer key |
|  | [AEMO NEM dashboard JSON (visualisations.aemo.com.au)](https://aemo.com.au/energy-systems/electricity/national-electricity-market-nem/data-nem/data-dashboard-nem) | equivalent | unavailable | none | AEMO copyright permissions (as above) | none |
| KHB35 broadcast text | – | none | – | – | – | BoM runs no weather radio; marine VHF broadcasts (Marine Rescue NSW, Sydney VTS ch 13) have no text feed. |
| Local storm reports | – | none | – | – | – | No Australian local storm report feed: BoM has no public LSR equivalent; NSW SES request-for-assistance counts not publ… |
| Marine forecast | [Open-Meteo marine forecast off Sydney](https://open-meteo.com/en/docs/marine-weather-api) | same-source | verified | none | CC BY 4.0 non-commercial | Same adapter, new point |
| MRMS precipitation rate GRIB2 | [BoM radar images, Sydney (Terrey Hills IDR71x) and Rainfields](https://www.bom.gov.au/other/charges.shtml) | equivalent | restricted | none | BoM copyright page, 'Restricted content': radar i… | PNG frame georeferencing (fixed 128 km box); only after a data licence |
| MWRA sewer overflow notifications | – | none | – | – | – | Sydney Water publishes no live wet-weather overflow feed; its Northside Storage Tunnel status pages now return 404 afte… |
| NERACOOS ERDDAP | [IMOS NSW moorings (Port Hacking PH100, SYD100, SYD140, ORS065)](https://portal.aodn.org.au/) | partial | verified | none | CC BY 4.0 (IMOS) | Bake-time only, if at all |
| New England generation mix | [AEMO NEMweb 5-minute dispatch (price, demand, unit SCADA)](https://nemweb.com.au/Reports/Current/) | equivalent | verified | none | AEMO Copyright Permissions: 'general permission f… | New: list dir, fetch newest zip, unzip, parse D,DISPATCH,PRICE/REGIONSUM and UNIT_SCADA r… |
|  | [Open Electricity API v4 (ex-OpenNEM)](https://docs.openelectricity.org.au/api-reference/overview/) | equivalent | key | API key (Authorization: Bearer), platfo… | CC BY-NC 4.0 for data (platform.openelectricity.o… | New JSON client with Bearer key |
| NEXRAD composite frames | [BoM radar images, Sydney (Terrey Hills IDR71x) and Rainfields](https://www.bom.gov.au/other/charges.shtml) | equivalent | restricted | none | BoM copyright page, 'Restricted content': radar i… | PNG frame georeferencing (fixed 128 km box); only after a data licence |
|  | [RainViewer radar tiles over Sydney](https://www.rainviewer.com/api.html) | same-source | verified | none | Personal, educational and small community use onl… | Same tile code as Boston, new bbox |
|  | [Himawari-9 AHI full disk (NOAA open data on AWS)](https://registry.opendata.aws/noaa-himawari/) | partial | verified | none | Registry: NOAA has rights to distribute freely; N… | New: HSD segment decode + crop to Sydney box (or GeoTIFF pipeline in Python) |
| NOAA MRMS radar WMS | [BoM radar images, Sydney (Terrey Hills IDR71x) and Rainfields](https://www.bom.gov.au/other/charges.shtml) | equivalent | restricted | none | BoM copyright page, 'Restricted content': radar i… | PNG frame georeferencing (fixed 128 km box); only after a data licence |
|  | [Himawari-9 AHI full disk (NOAA open data on AWS)](https://registry.opendata.aws/noaa-himawari/) | partial | verified | none | Registry: NOAA has rights to distribute freely; N… | New: HSD segment decode + crop to Sydney box (or GeoTIFF pipeline in Python) |
| OpenAQ | [OpenAQ v3, Sydney bbox](https://docs.openaq.org/) | same-source | key | free API key (header X-API-Key) | per source | Same adapter, bbox |
| PhenoCam canopy cameras | – | none | – | – | – | PhenoCam Network lists no camera near Sydney (8 in Australia/NZ). TERN Cumberland Plain phenocam (33.615 S, 150.724 E)… |
| PurpleAir | [PurpleAir, Sydney box](https://api.purpleair.com/) | same-source | key | API key (points metered) | PurpleAir data license (not re-read) | Same adapter, box |
| Quabbin and Wachusett levels | [BoM Water Data Online (KiWIS)](https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm) | partial | verified | none | Per data supplier; FAQ: many suppliers use Creati… | New KiWIS client; daily poll |
|  | [WaterNSW WaterInsights API (dam levels)](https://api.nsw.gov.au/Product/Index/26) | equivalent | key | API.NSW key + OAuth token | API.NSW product terms (not read) | New OAuth client |
| RainViewer radar tiles | [RainViewer radar tiles over Sydney](https://www.rainviewer.com/api.html) | same-source | verified | none | Personal, educational and small community use onl… | Same tile code as Boston, new bbox |
| Red tide / HAB | – | none | – | – | – | No algal-bloom feed: WaterNSW Algae Alerts map and WaterInsights alerts have no documented API; NSW Food Authority shel… |
| River flood categories and forecasts | [NSW SES Hazard Watch warnings (CAP-AU)](https://data.nsw.gov.au/data/dataset/hazard-watch) | equivalent | verified | none | Creative Commons Attribution (Data.NSW 'hazard-wa… | new ArcGIS GeoJSON parser; map hw_warninglevel (Advice/Watch and Act/Emergency Warning) t… |
|  | [BoM latest river heights and rainfall bulletins (HCS products)](https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_Anonymous_FTP_Service_user_guide.pdf) | partial | verified | none | Page footer: 'Unless otherwise noted, all materia… | New HTML table parser + station lookup |
| Sensor.Community | [Sensor.Community, Sydney box](https://github.com/opendata-stuttgart/meta/wiki/EN-APIs) | same-source | verified | none | Open Database License (as commonly published; not… | Same adapter, box filter |
| Snow analysis | – | none | – | – | – | No snow in the Sydney box; not applicable. |
| Stream, reservoir and groundwater gauges | [BoM latest river heights and rainfall bulletins (HCS products)](https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_Anonymous_FTP_Service_user_guide.pdf) | partial | verified | none | Page footer: 'Unless otherwise noted, all materia… | New HTML table parser + station lookup |
|  | [BoM Water Data Online (KiWIS)](https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm) | partial | verified | none | Per data supplier; FAQ: many suppliers use Creati… | New KiWIS client; daily poll |
| Volunteer rain and snow gauges | [BoM latest river heights and rainfall bulletins (HCS products)](https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_Anonymous_FTP_Service_user_guide.pdf) | partial | verified | none | Page footer: 'Unless otherwise noted, all materia… | New HTML table parser + station lookup |
|  | [BoM Water Data Online (KiWIS)](https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm) | partial | verified | none | Per data supplier; FAQ: many suppliers use Creati… | New KiWIS client; daily poll |
| Weather watches and warnings | [NSW SES Hazard Watch warnings (CAP-AU)](https://data.nsw.gov.au/data/dataset/hazard-watch) | equivalent | verified | none | Creative Commons Attribution (Data.NSW 'hazard-wa… | new ArcGIS GeoJSON parser; map hw_warninglevel (Advice/Watch and Act/Emergency Warning) t… |
|  | [BoM NSW warnings (CAP-AU XML) on anonymous FTP](https://www.bom.gov.au/catalogue/anon-ftp.shtml) | equivalent | restricted | none | BoM copyright notice (bom.gov.au/other/copyright.… | New CAP-AU XML parser + FTP client; only after licence/permission |
|  | [NSW RFS fire danger ratings, total fire bans and major incidents](https://www.rfs.nsw.gov.au/news-and-media/stay-up-to-date/feeds) | partial | verified | none | CC BY 4.0, attribution '(c) State of New South Wa… | New XML + GeoJSON parsers |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Ausgrid outage list (embedded page JSON)](https://www.ausgrid.com.au/outages-list) | Ausgrid | restricted | none | Ausgrid disclaimer: 'None of the contents of this… | HTML with __NEXT_DATA__ JSON (initialOutages) |
| [Endeavour Energy unplanned and planned outages (live)](https://data.endeavourenergy.com.au/) | Endeavour Energy | verified | none | Open Database License (dataset metadata) | Opendatasoft JSON (one row per affected premise) |

## Civic

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| After hours construction | – | none | – | – | – | No Sydney open data for crane/hoarding/after-hours work permits (City of Sydney hub has only hoarding charge zones); st… |
| Approved building permits | [NSW Planning Portal construction certificates (Online CC API)](https://www.planningportal.nsw.gov.au/opendata/dataset/online-pcc-data-api) | equivalent | verified | none | Creative Commons Attribution (Planning Portal CKA… | same adapter as nsw-eplanning-online-da, different path |
| Arlington calendar | [Inner West Council meetings (InfoCouncil)](https://innerwest.infocouncil.biz/) | equivalent | verified | none | council website terms (not checked) | one InfoCouncil HTML scraper reusable across councils (Inner West, Waverley) |
|  | [North Sydney Council meetings](https://www.northsydney.nsw.gov.au/council-meetings) | partial | verified | none | council website terms (not checked) | tiny HTML scraper (regex on hrefs) |
| Article 80 development projects | [NSW Planning Portal Online DA data API](https://www.planningportal.nsw.gov.au/opendata/dataset/online-da-data-api) | equivalent | verified | none (no key needed) | Creative Commons Attribution (Planning Portal CKA… | new JSON adapter; headers carry paging and filters; filter by X/Y to bbox |
|  | [NSW Major Projects (state significant development) listing](https://www.planningportal.nsw.gov.au/major-projects) | partial | verified | none | NSW Government website, CC BY 4.0 unless noted | HTML scraper; geocode via project page or EPI SSD sites layer |
| Boston 311 (Analyze Boston extract) | [Snap Send Solve](https://snapsendsolve.com/terms-of-use) | partial | restricted | n/a | Terms: app free for personal use; any commercial… | none |
| Boston 311 service requests (Open311) | [Snap Send Solve](https://snapsendsolve.com/terms-of-use) | partial | restricted | n/a | Terms: app free for personal use; any commercial… | none |
| Boston City Council, School Committee, ZBA and board meetin… | [City of Sydney council and committee meetings (ModernGov web service)](https://meetings.cityofsydney.nsw.gov.au/mgWebService.asmx) | equivalent | verified | none | City of Sydney website copyright (all rights rese… | new XML adapter (ModernGov), d/m/Y dates and '5.00 pm' times |
| Boston Fire Department incident reporting | [NSW RFS current incidents (Fires Near Me)](https://www.rfs.nsw.gov.au/news-and-media/stay-up-to-date/feeds) | partial | verified | none | CC BY 4.0, attribute '(c) State of New South Wale… | new GeoJSON parser; parse description key/values; UTC pubDate |
| Boston Water and Sewer Commission news | – | none | – | – | – | Sydney Water: sydneywater.com.au/watermap is an address lookup with no documented feed; news page is HTML; outage pages… |
| BPD crime incident reports | [BOCSAR recorded criminal incidents (monthly, LGA and suburb)](https://bocsar.nsw.gov.au/statistics-dashboards/open-datasets/criminal-offences-data.html) | partial | verified | none | Creative Commons Attribution (Data.NSW 'crime-sta… | bake-time or monthly job; parse XLSM/CSV, aggregate by LGA like the Boston district counts |
| Cambridge Commonwealth Connect requests | [Snap Send Solve](https://snapsendsolve.com/terms-of-use) | partial | restricted | n/a | Terms: app free for personal use; any commercial… | none |
| Cambridge daily police log | [BOCSAR recorded criminal incidents (monthly, LGA and suburb)](https://bocsar.nsw.gov.au/statistics-dashboards/open-datasets/criminal-offences-data.html) | partial | verified | none | Creative Commons Attribution (Data.NSW 'crime-sta… | bake-time or monthly job; parse XLSM/CSV, aggregate by LGA like the Boston district counts |
| Cambridge development log | [NSW Planning Portal Online DA data API](https://www.planningportal.nsw.gov.au/opendata/dataset/online-da-data-api) | equivalent | verified | none (no key needed) | Creative Commons Attribution (Planning Portal CKA… | new JSON adapter; headers carry paging and filters; filter by X/Y to bbox |
| Cambridge excavation, crane, dumpster, tent, sign, temporar… | – | none | – | – | – | No Sydney open data for crane/hoarding/after-hours work permits (City of Sydney hub has only hoarding charge zones); st… |
| Cambridge new construction, alteration and demolition permi… | [NSW Planning Portal construction certificates (Online CC API)](https://www.planningportal.nsw.gov.au/opendata/dataset/online-pcc-data-api) | equivalent | verified | none | Creative Commons Attribution (Planning Portal CKA… | same adapter as nsw-eplanning-online-da, different path |
| City of Boston news | [City of Sydney News](https://news.cityofsydney.nsw.gov.au/) | partial | verified | none | City of Sydney website copyright: no reproduction… | new: poll sitemap or __data.json for new article slugs |
| City of Somerville news | [NSW Government ministerial media releases](https://www.nsw.gov.au/ministerial-releases) | partial | verified | none | CC BY 4.0 (nsw.gov.au copyright page) | HTML scraper for headline, date, link |
| CityScore | – | none | – | – | – | No City of Sydney performance-score dataset. |
| FEMA disaster declarations | [NSW natural disaster declarations by LGA](https://data.nsw.gov.au/data/dataset/1-5cde4ae2c7ca416487c3e485f756f40a) | partial | verified | none | Licence not specified on Data.NSW | ArcGIS query, no geometry needed |
| Food establishment and Licensing Board licences | [NSW liquor licence premises list (monthly)](https://www.nsw.gov.au/business-and-economy/liquor-and-gaming/gaming/gaming-machine-data-reports/licensed-premises-data) | partial | verified | none | nsw.gov.au content CC BY 4.0; Data.NSW copy of th… | monthly job: find newest premises-list-*.xlsx link, parse XLSX, diff by start date |
| Food truck schedule | – | none | – | – | – | No food truck schedule found in City of Sydney open data. |
| IPAWS archived alerts | [NSW SES Hazard Watch warnings (CAP-AU)](https://data.nsw.gov.au/data/dataset/hazard-watch) | equivalent | verified | none | Creative Commons Attribution (Data.NSW 'hazard-wa… | new ArcGIS GeoJSON parser; map hw_warninglevel (Advice/Watch and Act/Emergency Warning) t… |
|  | [NSW RFS current incidents CAP-AU (EDXL-DE)](https://www.rfs.nsw.gov.au/news-and-media/stay-up-to-date/feeds) | partial | verified | none | CC BY 4.0 (RFS feeds page) | CAP parser exists for IPAWS; unwrap EDXL-DE contentObject first |
| Non-weather public alerts (AMBER, evacuation, hazmat, 911 o… | [NSW SES Hazard Watch warnings (CAP-AU)](https://data.nsw.gov.au/data/dataset/hazard-watch) | equivalent | verified | none | Creative Commons Attribution (Data.NSW 'hazard-wa… | new ArcGIS GeoJSON parser; map hw_warninglevel (Advice/Watch and Act/Emergency Warning) t… |
| ODIN real-time outages (county) | [Ausgrid outages list (embedded page data)](https://www.ausgrid.com.au/outages-list) | partial | verified | none | Ausgrid website terms (not checked) | defer to env domain |
| One-time entertainment licences | [NSW liquor licence premises list (monthly)](https://www.nsw.gov.au/business-and-economy/liquor-and-gaming/gaming/gaming-machine-data-reports/licensed-premises-data) | partial | verified | none | nsw.gov.au content CC BY 4.0; Data.NSW copy of th… | monthly job: find newest premises-list-*.xlsx link, parse XLSX, diff by start date |
| Public notices | [NSW Planning Portal Online DA data API](https://www.planningportal.nsw.gov.au/opendata/dataset/online-da-data-api) | equivalent | verified | none (no key needed) | Creative Commons Attribution (Planning Portal CKA… | new JSON adapter; headers carry paging and filters; filter by X/Y to bbox |
|  | [City of Sydney 'Sydney Your Say' consultations](https://www.sydneyyoursay.com.au/) | partial | verified | none | City of Sydney website copyright (all rights rese… | HTML scraper; geocode by named park/street |
| Somerville 311 | [Snap Send Solve](https://snapsendsolve.com/terms-of-use) | partial | restricted | n/a | Terms: app free for personal use; any commercial… | none |
| Somerville meetings | [Inner West Council meetings (InfoCouncil)](https://innerwest.infocouncil.biz/) | equivalent | verified | none | council website terms (not checked) | one InfoCouncil HTML scraper reusable across councils (Inner West, Waverley) |
| Somerville permits and licences | [NSW Planning Portal complying development certificates (Online CDC API)](https://www.planningportal.nsw.gov.au/opendata/dataset/online-cdc-data-api) | partial | verified | none | Creative Commons Attribution (Planning Portal CKA… | same adapter as nsw-eplanning-online-da |
| Somerville police crime reports | [BOCSAR recorded criminal incidents (monthly, LGA and suburb)](https://bocsar.nsw.gov.au/statistics-dashboards/open-datasets/criminal-offences-data.html) | partial | verified | none | Creative Commons Attribution (Data.NSW 'crime-sta… | bake-time or monthly job; parse XLSM/CSV, aggregate by LGA like the Boston district counts |
| Special event licences | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Zoning Board of Appeal tracker | [City of Sydney council and committee meetings (ModernGov web service)](https://meetings.cityofsydney.nsw.gov.au/mgWebService.asmx) | equivalent | verified | none | City of Sydney website copyright (all rights rese… | new XML adapter (ModernGov), d/m/Y dates and '5.00 pm' times |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [NSW Food Authority penalty notices register ('name and shame')](https://data.nsw.gov.au/data/dataset/register-of-penalty-notices) | NSW Food Authority | rejected | none | Creative Commons Attribution (Data.NSW record) | HTML table, 50 rows/page (notice no., trade name, suburb, council, date, party served) |
| [NSW SES news and warnings RSS](https://www.ses.nsw.gov.au/) | NSW State Emergency Service | verified | none | not stated in feed; NSW Government sites are CC B… | RSS 2.0 |

## Culture: events, news, sport

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Arnold Arboretum events | [Multicultural NSW events (The Events Calendar REST)](https://multicultural.nsw.gov.au/events/) | partial | verified | none | not checked (NSW Government site; nsw.gov.au cont… | same Tribe adapter, new URL; geocode text venues or match venue list |
| Banker & Tradesman | – | none | – | – | – | The Urban Developer /feed and /rss 404; Screen NSW /rss 404. City of Sydney 'Filming permits issued' dataset is 2016-17… |
| Bentley University events | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| Boch Center events | [Sydney Opera House What's On](https://www.sydneyoperahouse.com/whats-on) | partial | verified | none | SOH website terms (not checked) | HTML scraper, or rely on cos-whats-on |
|  | [Ticketmaster Discovery API v2 (Australia)](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/) | same-source | key | free API key (query param apikey) | Ticketmaster API terms | same adapter, new countryCode/geoPoint; key |
| Boston Athletic Association races | [Sydney Marathon and Sydney to Hobart start](https://www.sydneymarathon.com/) | equivalent | verified | none | event website terms (not checked) | static yearly entries |
| Boston College athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Boston College events | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| Boston Lyric Opera events | [Sydney Opera House What's On](https://www.sydneyoperahouse.com/whats-on) | partial | verified | none | SOH website terms (not checked) | HTML scraper, or rely on cos-whats-on |
| Boston Public Library events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Boston Restaurant Talk | [Concrete Playground Sydney](https://concreteplayground.com/sydney) | equivalent | verified | none | publisher terms not found; remove on request | same news.ts, new URL |
| Boston University athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Brookline calendar | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Cambridge Day | [City Hub Sydney](https://cityhubsydney.com.au/) | equivalent | verified | none | publisher terms not found; remove on request | same news.ts, new URL |
| Cambridge public art | [OpenStreetMap artwork (tourism=artwork)](https://wiki.openstreetmap.org/wiki/Tag:tourism%3Dartwork) | partial | restricted | none | ODbL | read from bake output |
| City of Boston events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| City of Everett events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Curated venues | [Curated Sydney venues](https://nominatim.org/release-docs/latest/api/Search/) | same-source | verified | none | (c) OpenStreetMap contributors (ODbL); City of Sy… | same venues.ts, new list |
| Downtown Boston Alliance events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Harvard athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Harvard Gazette calendar | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| Harvard Square Business Association events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Head of the Charles | [Sydney Marathon and Sydney to Hobart start](https://www.sydneymarathon.com/) | equivalent | verified | none | event website terms (not checked) | static yearly entries |
| Hockey East schedule | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Kendall Square Association events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Longy School of Music events | [Multicultural NSW events (The Events Calendar REST)](https://multicultural.nsw.gov.au/events/) | partial | verified | none | not checked (NSW Government site; nsw.gov.au cont… | same Tribe adapter, new URL; geocode text venues or match venue list |
| Malden calendar | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| Massachusetts Film Office feed | – | none | – | – | – | The Urban Developer /feed and /rss 404; Screen NSW /rss 404. City of Sydney 'Filming permits issued' dataset is 2016-17… |
| MIT athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| MIT events calendar | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| Mount Auburn Cemetery events | [Multicultural NSW events (The Events Calendar REST)](https://multicultural.nsw.gov.au/events/) | partial | verified | none | not checked (NSW Government site; nsw.gov.au cont… | same Tribe adapter, new URL; geocode text venues or match venue list |
| National Park Service events | [Australian Tourism Data Warehouse (ATDW Atlas) events](https://developer.atdw.com.au/) | new | key | distributor key (query param key) after… | ATDW Distribution Licence Agreement; key valid fo… | new adapter if licensed |
| New England Aquarium events | [Multicultural NSW events (The Events Calendar REST)](https://multicultural.nsw.gov.au/events/) | partial | verified | none | not checked (NSW Government site; nsw.gov.au cont… | same Tribe adapter, new URL; geocode text venues or match venue list |
| Northeastern athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Northeastern events | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| Paul Revere House events | [Multicultural NSW events (The Events Calendar REST)](https://multicultural.nsw.gov.au/events/) | partial | verified | none | not checked (NSW Government site; nsw.gov.au cont… | same Tribe adapter, new URL; geocode text venues or match venue list |
| PredictHQ events | [PredictHQ events (Sydney radius)](https://docs.predicthq.com/) | same-source | key | API token (Bearer) | provider API terms | same adapter, new 'within' point |
| Rose Kennedy Greenway events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| SeatGeek API | – | none | – | – | – | SeatGeek has little Australian inventory; not tested with a key. |
| SoWa Boston events | [City of Sydney What's On event search](https://whatson.cityofsydney.nsw.gov.au/) | equivalent | verified | none | City of Sydney website copyright: content may be… | new JSON adapter; feed coordinates used directly; drop online and contact fields |
| StreetsblogMASS | [The Guardian Australia: Sydney tag](https://www.theguardian.com/australia-news/sydney) | partial | verified | none | Guardian copyright; RSS terms not re-read (Open P… | same news.ts, new URL |
| TD Garden events (Bruins, Celtics, concerts) | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
|  | [NRL draw JSON (Roosters, Rabbitohs, Eels, Tigers, Sea Eagles, Sharks, Bulldogs, Dragons)](https://www.nrl.com/draw/) | partial | restricted | none | NRL terms of use: 'personal, non-commercial use'… | new JSON adapter, off by default |
| The Sinclair events | [Ticketmaster Discovery API v2 (Australia)](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/) | same-source | key | free API key (query param apikey) | Ticketmaster API terms | same adapter, new countryCode/geoPoint; key |
| Ticketmaster Discovery API v2 | [Ticketmaster Discovery API v2 (Australia)](https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/) | same-source | key | free API key (query param apikey) | Ticketmaster API terms | same adapter, new countryCode/geoPoint; key |
| Tufts athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Tufts events | [UNSW events listing](https://events.unsw.edu.au/) | partial | verified | none | UNSW website terms (not checked) | HTML scraper; venue matching to campus buildings |
| UMass Boston athletics calendar | [Squiggle AFL API (Sydney Swans, GWS Giants)](https://api.squiggle.com.au/) | partial | verified | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no… | new JSON adapter; filter venue in Sydney list |
| Universal Hub | [City Hub Sydney](https://cityhubsydney.com.au/) | equivalent | verified | none | publisher terms not found; remove on request | same news.ts, new URL |
| WBUR news | [ABC News NSW top stories](https://www.abc.net.au/news/) | equivalent | verified | none | Feed: 'Copyright 2026, Australian Broadcasting Co… | same news.ts, new URL |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Australian Tourism Data Warehouse (ATDW Atlas) events](https://developer.atdw.com.au/) | ATDW (state tourism bodies incl. Destin… | key | distributor key (query param key) after… | ATDW Distribution Licence Agreement; key valid fo… | JSON/XML (events, attractions, with coordinates) |
| [Sydney festivals (Vivid, Sydney Festival, Mardi Gras)](https://www.vividsydney.com/) | Destination NSW / Sydney Festival / Syd… | unavailable | none | site terms (not checked) | HTML programs; Mardi Gras WordPress with The Events Calendar installed |

## Science

| Boston source | Sydney replacement | Match | State | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|
| Argo floats | [Argo floats in the Tasman Sea off Sydney](https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.html) | same-source | verified | none | open, cite Argo | same adapter, new box |
| Asteroid close approaches | [Asteroid close approaches](https://ssd-api.jpl.nasa.gov/doc/cad.html) | same-source | verified | none | US Government work, public domain | none |
| BirdCast migration | – | none | – | – | – | No Australian radar-aeroecology migration forecast exists; BirdCast is US-only. |
| Birds | [Birds (eBird)](https://documenter.getpostman.com/view/664302/S1ENwy59) | same-source | key | free API key (header X-eBirdApiToken) | eBird API terms of use | same adapter, new centre |
| Campus network visibility | [Campus and civic network visibility (USYD, UNSW, AARNet, Opera House)](https://stat.ripe.net/docs/data-api/) | same-source | verified | none | RIPEstat terms | new ASN list |
| Cloudflare Radar outages | [Cloudflare Radar outages (Australia)](https://developers.cloudflare.com/radar/) | same-source | key | free API token (Authorization: Bearer) | CC BY-NC 4.0 | location=AU |
| Data centers and the cable landing at Lynn | [Sydney data centres and exchanges](https://www.peeringdb.com/apidocs/) | same-source | verified | none | PeeringDB acceptable use | same adapter, new box |
| Earthquakes | [Geoscience Australia earthquakes (last 7 days, WFS GeoJSON)](https://earthquakes.ga.gov.au/) | equivalent | verified | none (WFS AccessConstraints NONE) | CC BY 4.0 (GA copyright page: all website materia… | new GeoJSON parser (properties differ: origin_time, preferred_magnitude, description, fel… |
|  | [USGS earthquakes around Sydney (wide radius)](https://earthquake.usgs.gov/fdsnws/event/1/) | same-source | verified | none | US Government work, public domain | same adapter, new centre; local events from GA |
| FCC license and tower downloads | [ACMA Register of Radiocommunications Licences (sites and licences)](https://www.acma.gov.au/radiocomms-licence-data) | equivalent | restricted | click-through licence before download;… | 'Licence to use the Register of Radiocommunicatio… | bake script after the user accepts the licence |
| Fireballs | [Fireballs (CNEOS)](https://ssd-api.jpl.nasa.gov/doc/fireball.html) | same-source | verified | none | US Government work, public domain | distance filter from Sydney |
| Gamma-ray burst circulars | [GCN circulars](https://gcn.nasa.gov/docs) | same-source | verified | none | US Government work, public domain | none |
| GOES-19 Lightning Mapper | – | none | – | – | – | nowCOAST GLD360 density covers the western hemisphere and GOES GLM the Americas; Himawari-9 has no lightning mapper. Bo… |
| Internet outage signals | [Internet outage signals for New South Wales](https://api.ioda.inetintel.cc.gatech.edu/v2/) | same-source | verified | none | copyright Georgia Tech, data licence unclear | entityCode 173 |
| Internet probes online | [Internet probes online in Sydney](https://atlas.ripe.net/docs/apis/rest-api-reference/) | same-source | verified | none | RIPE Atlas terms | same adapter, new box |
| Kp, aurora, flares, solar wind | [Kp, aurora oval, flares, solar wind (NOAA SWPC)](https://www.swpc.noaa.gov/content/data-access) | same-source | verified | none | US Government work, public domain | change oval check to southern cells near 151E; Kp threshold ~7 |
|  | [BoM Space Weather Services API (K/A/Dst index, aurora alert/watch/outlook)](https://sws-data.sws.bom.gov.au/api-docs) | partial | key | free API key in POST body (registration) | BoM copyright; terms given at registration (not r… | new POST client; use get-aurora-alert/watch for Sydney aurora events |
| Lightning strike density | [Blitzortung / LightningMaps lightning](https://www.blitzortung.org/en/contact.php) | equivalent | restricted | none | Raw data only for participants or those they allo… | none |
| Moon, planets, meteor showers, eclipses | [Moon, planets, meteor showers, eclipses for Sydney](https://www.imo.net/resources/calendar/) | same-source | verified | none | own computation | observer, timezone, southern-hemisphere shower filter and wording |
| NASA ISS trajectory | [NASA ISS trajectory (OEM)](https://spotthestation.nasa.gov/trajectory_data.cfm) | same-source | verified | none | US Government work, public domain | none |
| NASA NeoWs | [NASA NeoWs](https://api.nasa.gov/) | same-source | verified | DEMO_KEY or free key | US Government work, public domain | none |
| OpenCelliD | [OpenCelliD](https://wiki.opencellid.org/wiki/API) | same-source | key | token | CC BY-SA 4.0 | bake with AU (MCC 505) filter |
| OpenStreetMap edits in Boston | [OpenStreetMap edits in Sydney](https://wiki.openstreetmap.org/wiki/API_v0.6) | same-source | verified | none | ODbL | same adapter, new bbox |
| OpenStreetMap minutely diffs | [OpenStreetMap minutely diffs](https://wiki.openstreetmap.org/wiki/Planet.osm/diffs) | same-source | verified | none | ODbL | none |
| Plant phenology | – | none | – | – | – | Australian equivalent is ClimateWatch (Earthwatch Australia), whose records flow into ALA with lag; no direct API found… |
| PSK Reporter | [PSK Reporter around QF56](https://pskreporter.info/pskdev.html) | same-source | verified | none | developer page rules | none (not integrated) |
| Rocket launches visible from Boston | [Rocket launches from Australia and New Zealand](https://ll.thespacedevs.com/docs/) | same-source | verified | none | attribution (provider terms not re-read) | location__ids filter instead of Wallops/Cape regex; new visibility text |
| Satellites above Boston and ISS/Tiangong/Hubble passes | [Satellites above Sydney and ISS/Tiangong/Hubble passes](https://celestrak.org/NORAD/documentation/gp-data-formats.php) | same-source | verified | none | free, credit CelesTrak | observer -33.87,151.21; Australia/Sydney clock |
| Sea surface temperature | [MUR sea surface temperature off Sydney](https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.html) | same-source | unavailable | none | US Government work, public domain | new grid box; add fallback host |
|  | [NOAA blended SST (CoastWatch central ERDDAP)](https://coastwatch.noaa.gov/erddap/griddap/noaacwBLENDEDsstDaily.html) | equivalent | verified | none | US Government work, public domain | same ERDDAP parser, other dataset id, K to C |
| Seismic stations | [Seismic stations around Sydney (AU, S1 networks)](https://service.earthscope.org/fdsnws/station/1/) | same-source | verified | none | open (provider terms not re-read) | new box; exclude network SY; update host |
| Shortwave radio conditions | [Shortwave radio conditions, grid QF56](https://wspr.live/) | same-source | verified | none | free volunteer service | grid FN42 -> QF56 |
| Tsunami messages | [BoM NSW marine warnings RSS (includes JATWC tsunami warnings)](https://www.bom.gov.au/rss/) | equivalent | verified | none | BoM RSS: free for personal and non-commercial use… | RSS parser; match titles containing 'Tsunami' |
|  | [PTWC Pacific tsunami messages](https://www.tsunami.gov/) | partial | verified | none | US Government work, public domain | same Atom parser, PHEB feed instead of PAAQ |
| Underwater gliders | [IMOS ocean gliders (ANFOG real-time)](https://imos.org.au/facility/ocean-gliders) | equivalent | verified | none | CC BY 4.0 (IMOS data licence; not re-read) | new WFS parser: last coordinate of each in_progress trajectory |
| UNOLS ship schedules | – | none | – | – | – | CSIRO Marine National Facility (RV Investigator) publishes voyage schedules as PDFs; the Data Trawler 'latest position'… |
| Weather balloons | [SondeHub radiosondes from Sydney Airport (94767) and neighbours](https://github.com/projecthorus/sondehub-infra/wiki/API-(Beta)) | same-source | verified | none | CC BY-SA 2.0 (as published by the project; not re… | same adapter; centre and radius |
| Weston Observatory | [Riverview Observatory (St Ignatius' College), station AU.RIV](https://service.earthscope.org/fdsnws/station/1/query?sta=RIV&net=AU&level=station&format=text) | equivalent | verified | none | open | label/history text on the RIV station |
| Whale Alert | – | none | – | – | – | No live whale sighting feed: NPWS 'Wild About Whales' is an app/website; National Whale and Dolphin Sightings database… |
| Whales heard by buoys and gliders | – | none | – | – | – | No real-time acoustic whale detections off Sydney: IMOS passive acoustic recorders are archival. NSW SharkSmart listeni… |
| Where the ISS at? | [Where the ISS at?](https://wheretheiss.at/w/developer) | same-source | verified | none | not read | none |
| Wikipedia articles about Boston places, recently edited | [Wikipedia articles about Sydney places, recently edited](https://www.mediawiki.org/wiki/API:Geosearch) | same-source | verified | none | CC BY-SA 4.0 | new CENTERS grid; smaller radius in the CBD |
| Wikipedia page views | [Wikipedia page views](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/) | same-source | verified | none | CC0 | none |
| Wildlife seen in the last 48 h | [Wildlife seen in Sydney in the last 48 h](https://api.inaturalist.org/v2/docs/) | same-source | verified | none | per observation, mostly CC BY-NC | same adapter, new box |

New for Sydney (2):

| Source | Provider | State | Auth | Licence | What it adds |
|---|---|---|---|---|---|
| [Atlas of Living Australia occurrences](https://docs.ala.org.au/) | Atlas of Living Australia (CSIRO) | rejected | none for occurrence search | per record/data resource (e.g. CC BY-NC 4.0 for i… | JSON |
| [NSW BioNet Atlas species sightings](https://www.environment.nsw.gov.au/topics/animals-and-plants/biodiversity/nsw-bionet/web-services) | NSW Dept of Climate Change, Energy, the… | verified | none | CC BY 4.0 (NSW BioNet licence; not re-read) | OData JSON (Darwin Core) |
