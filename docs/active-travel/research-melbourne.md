# Non-car movement: data sources for Melbourne and Victoria

Researched on 7 December 2026, between about 07:30 and 08:05 UTC (6:30 to 7:05 pm in Melbourne), for a model of people on foot, on bikes and scooters, and on the water, across the Melbourne map (south -38.16, west 144.60, north -37.58, east 145.40, from `shared/cities/melbourne.json`). Every source below was requested that evening by a plain client named `open-data-client/1.0`: no keys, no accounts, no logins, no contact details, and no way round a bot wall. Where a site refused that client, the refusal is recorded and the source is not described beyond it. Nothing over 20 MB was downloaded; larger files were read by range requests (the first and last bytes, or one member of a zip), and the report says so each time.

Candidate registry records were in `docs/active-travel/melbourne.records.json` (workstream A moved them into `registry/melbourne/` on 7 December 2026; `handoff-groundwork.md`), in the registry's shape: 46 records, 26 verified, 11 restricted, 5 unavailable, 4 rejected. Three of them re-state records the registry already holds (`com-transport-activity-counts`, `tv-train-service-passenger-counts`, `vic-road-crash-data`) with what changed, and one re-checks `lime-gbfs-melbourne`. The statuses mean what they mean in `docs/MELBOURNE_SOURCES.md`, with two readings fixed here: `restricted` covers data that answers but carries no licence, a non-commercial licence, or needs an account or token; `unavailable` covers data that is not published, has been withdrawn, or sits behind a bot wall.

Abbreviations for the requests:

- `COM` = `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets` (City of Melbourne, Opendatasoft)
- `TV` = `https://opendata.transport.vic.gov.au` (Transport Victoria, CKAN; resource URLs come from `TV/api/3/action/package_search?rows=200`, which answered 200 with 40 packages)
- `DV` = `https://discover.data.vic.gov.au/api/3/action` (the state's data directory, CKAN)
- `DGA` = `https://data.gov.au/data/api/3/action`
- "in the box" means inside the map bounds above.

The words *calibration count*, *temporal profile*, *network*, *generator* and *live signal* say how a source could feed the model: a measured count to scale against, the shape of a day or week, the paths people move on, a place that produces or attracts people, or something that changes the picture now.

## Corrections to what the registry already holds

1. **`tv-train-service-passenger-counts` was rejected on a misreading.** The registry says "2.8 GB a year for a yearly average". It is not an average: each row is one train at one station on one date, with the scheduled time and the people who boarded and alighted. It is the only open source of station flows by time of day for the whole network, and it includes V/Line. See section 4.
2. **`com-transport-activity-counts`: every count line's position is in the monthly archive files.** The registry says positions must be joined from older rows. The rows the API has served since 1 November 2026 still have `geometry: null`, but the dataset's own archive of monthly CSV files carries the geometry on every row, December 2026 included. The archive writes it with doubled braces (`{{"type":"GeometryCollection", … {{"type":"Point" … }}]}}`), which is not valid JSON and is the likely reason the portal stopped parsing it. See section 2.
3. **`tv-traffic-signal-volume`: the site list exists and was checked.** `victorian_traffic_signals.csv` gives every signal site its number, type and position: 5,066 sites, 4,147 in the box. See section 3.
4. **`vic-road-crash-data`: nothing reads it.** The fixture `tests/fixtures/melbourne/vic-road-crash-data.accident.csv` is the first rows of `accident.csv`; a search of `tools/`, `server/src/`, `web/src/` and `shared/` finds no code that reads the crash tables for Melbourne. (Boston has a "Past crashes" layer from its own feeds; `web/src/live/layers.ts` line 31.) The record's `adapterWork` is a plan, not a bake. The same package also has a single flat file with a latitude, a longitude, and counts of pedestrians and bicyclists for each crash, which spares the join. See section 8.
5. **`lime-gbfs-melbourne` is still right**, with one addition: Neuron runs a GBFS server, and it answers 401 without a token. See section 6.
6. **The department's bicycle counters are no longer published.** Not in the registry, but the task brief assumed a live product: the dataset's own page says "This dataset is currently not being updated", and its newest record is from 24 June 2024. See section 2.
7. **City of Melbourne's "City Activities and Planned Works"** (event bookings and road closures by permit) is still listed in the state directory but has been removed from the City's portal (`COM/city-activities-and-planned-works/records` answers 404).

## 1. Counts of people walking

### City of Melbourne pedestrian counting system (known, integrated)

Re-read only to confirm it is as recorded. `COM/pedestrian-counting-system-monthly-counts-per-hour/records?select=max(sensing_date),count(distinct location_id)&limit=1` answered 200: 1,633,469 rows, newest day 6 December 2026, 102 sensors. `COM/pedestrian-counting-system-past-hour-counts-per-minute/records?select=max(sensing_datetime),count(distinct location_id)&limit=1` answered 200: newest minute 07:04 UTC when read at 07:45 UTC (41 minutes behind), 99 sensors. The locations dataset lists 134 sites, all with status `A`, between -37.826 and -37.789 and 144.929 and 144.986; the newest was installed on 18 October 2025. The sites include Princes Bridge, Southbank Promenade, Southern Cross Station, the Flinders Street underpass at the Myki barriers, Birrarung Marr near the Federation Square bridge, Docklands' Harbour Esplanade and Waterfront City, and three RMIT buildings: there is no separate Federation Square, Docklands or campus counter to find. Licence on each dataset's page: `license: "CC BY"`, `license_url: https://creativecommons.org/licenses/by/4.0/legalcode`.

Feeds the model as: calibration count, temporal profile and live signal, for the centre only.

### City of Melbourne transport activity counts: pedestrians

The AI road survey sensors (section 2) count pedestrians as well as cyclists on every line; 81 of their lines are on paths and 24 on crossings. They add crossings and park paths (Royal Park, a trail the lines call `ICRTrail`, Southbank Promenade, by their line names) to what the pedestrian counting system covers.

### City of Casey pedestrian counts, hourly (new)

- **What:** hourly counts from the council's own sensors and cameras at seven sites: Berwick Village (4 channels), Narre Warren Village (3), Cranbourne High Street (3), and inside or beside four council buildings (Bunjil Place 21 channels, Cranbourne West Community Hub 4, Eliston Family and Community Centre 2, Orana Community Place 4).
- **Request:** `https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian/records?limit=1&order_by=date desc`, and an export grouped by `dev_site, location_desc, sub_location, val_description, loc_lat, loc_lng`. HTTP 200.
- **Result:** 108,071 rows from 27 July 2026 03:00 UTC to 7 December 2026 06:00 UTC, read at about 07:40 UTC: one to two hours behind. 41 channels. The table is a rolling window of about four months; the dataset attaches `pedestrian 2023.csv` and `pedestrian 2024.csv` (not downloaded).
- **Fields:** `location_suburb, dev_site, location_desc, sub_location, date, val_raw, val_description` (what the channel counts: "People Movements North/South", "Entries (Adults)", "Occupancy", "Dwell Times"), `val_calibrated, loc_lat, loc_lng, devicename, dayofweek`.
- **In the box:** all seven sites; the ten street channels are the useful ones. Three channels carry wrong coordinates (one Bunjil Place row at -38.452, two Cranbourne West rows at 145.4878, which is outside the box and outside Casey).
- **Licence:** the dataset's metadata says `license: "CC BY 3"`; the state directory's copy says "custom_licence_text: CC BY 3".
- **Feeds the model as:** calibration count, temporal profile and live signal for three suburban main streets, 35 to 45 km from the centre. The only live pedestrian counts found outside the City of Melbourne. Watch for: "Dwell Times" and "Occupancy" channels are not counts of people passing.

### City of Port Phillip surveys, 2013 and 2019

- **What:** manual and video surveys by a contractor (Matrix Traffic and Transport Services): pedestrians in 15-minute bins by footpath segment, bicycles by turning movement at 24 intersections, and 24-hour traffic volumes.
- **Request:** `DGA/package_show?id=transport`, then the four CSV resources. `bikes.csv` 200 (2,645,114 bytes), `bikes_march2020.csv` 200, `traffic.csv` 200; `pedestrian.csv` is 303 MB (mostly empty trailing columns) and was read by a range request for its first 200 kB only.
- **Result:** `bikes.csv` has 18,912 rows, all from October 2019, 24 sites, with `Site_Description, Approach_Name, Exit_Name, Count Start, Count End, Tally, Weather, Site_geom, Approach_Azimuth, Exit_Azimuth`. The first pedestrian rows are from 16 October 2013 ("Park Street, North Side", Miller Lane to Wells Street, 07:00 to 07:15). The pedestrian file's full date range was not read.
- **Licence:** "Creative Commons Attribution 2.5 Australia" (data.gov.au page).
- **Feeds the model as:** calibration count for South Melbourne and St Kilda streets, seven and thirteen years old. Resources last modified in 2020.

### Other councils and agencies

- **Merri-bek, Darebin and Stonnington** each run one Eco-Counter totem that counts people on foot or on bikes; see section 2.
- **Maribyrnong** describes counters at Bristow Street, Rupert and Ashley Streets and West Footscray station on its Smart City pages (found by search); the council's site answered 403 to the plain client (an Akamai error page). Not verified.
- **Port Phillip, Yarra, Darebin and the City of Melbourne's main websites** answered 429 (Vercel security checkpoint), 403 (Cloudflare challenge), 403 and 403. Nothing on those sites was read.
- **Yarra, Stonnington, Glen Eira, Bayside, Kingston, Monash, Whitehorse, Boroondara, Banyule, Hume, Whittlesea, Frankston, Greater Dandenong, Hobsons Bay, Wyndham, Brimbank, Moonee Valley, Melton, Manningham, Maroondah, Knox:** a search of data.gov.au by publisher (`DGA/package_search`, 36 publisher names, titles matched against counting, walking and cycling words) found no pedestrian or bicycle counter dataset from any of them. Yarra's "City of Yarra traffic counts" (CC BY 4.0, 2019) is vehicles only, by its description.
- **Greater Geelong** publishes live hourly Wi-Fi device counts for 25 zones (`https://www.geelongdataexchange.com.au/api/explore/v2.1/catalog/datasets/ncounter-aggregation0/records`, 200, 895,794 rows, newest 7 December 06:00 UTC, "CC BY 3"), but every zone is in central Geelong near 144.36 E, west of the map's edge at 144.60. Rejected for this map.
- **Parks Victoria and Melbourne Water trail counters** (Capital City Trail, Main Yarra Trail, Bay Trail, the Tan): none published. The state directory has no such dataset (`DV/package_search?q=trail counter` returned one, from Alpine Shire), and a web search found none. Not published is not the same as not collected: see "What is closed".
- **University campuses:** no counter data found. The City's counting system has sensors on three RMIT buildings and at Grattan Street and Swanston Street beside the University of Melbourne.

## 2. Counts of people cycling

### City of Melbourne transport activity counts (AIRS): known, with its geometry found

- **What:** computer-vision sensors that count, each hour, pedestrians, cyclists, e-scooters and eleven classes of vehicle across a line drawn on a path, a cycle lane, a crossing or a road.
- **Requests:**
  - `COM/transport-activity-counts/records?select=max(datetime),min(datetime),count(*)&limit=1` → 200: 1,185,108 rows, 6 December 2025 16:00 UTC to 7 December 2026 06:00 UTC, read at 07:35 UTC (about an hour and a half behind).
  - `COM/transport-activity-counts/exports/json?select=countlineid,countlinename,sensorid,max(datetime),min(datetime),count(*)&group_by=countlineid,countlinename,sensorid` → 200: 224 count lines in the twelve months, 200 of them reporting since 5 December. (The portal's `count(distinct)` said 220 and 196: it is approximate.)
  - `…/records?select=count(distinct countlineid),max(datetime)&where=geometry is not null` → 200: the newest row with a geometry is 31 October 2026 12:00 UTC. `…&where=datetime >= date'2026-12-05' and geometry is not null` → 0 rows.
- **Where the positions are.** Two routes, both verified:
  1. **The monthly archive (best).** The dataset description links one gzip CSV per month since January 2023: `https://archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads/2026/2026-12.csv.gz` → 200, 668,063 bytes, `Last-Modified: Sun, 06 Dec 2026 15:41:16 GMT` (apparently rebuilt nightly: it was written at 02:41 local on the 7th and runs to 01:00 that morning; November's was last written on 2 December). It held 22,290 rows from 1 December 00:00 to 7 December 01:00 (+11:00), and **every row has a geometry**: 200 distinct lines, all 200 of the lines now reporting. Columns: `CountLineId, datetime` (local time with offset), `SensorId, CountLineName, CountLineDirection, geometry, pedestrian, car, motorbike, van, cyclist, bus, rigid, emergency_van, truck, minibus, escooter, taxi, emergency_car, fire_engine`. The geometry string has doubled braces; replacing `{{` with `{` and `}}` with `}` parsed all 22,290. Each is a GeometryCollection of the count line (two points) and a point beside it.
  2. **One hour of October through the API.** `COM/transport-activity-counts/exports/json?select=countlineid,countlinename,countlinedirection,sensorid,geometry&where=datetime = date'2026-10-29T05:00:00Z' and geometry is not null` → 200, 82,670 bytes, 200 rows, one for each of the 200 lines now reporting. This will miss any line added after October.
- **In the box:** all of it, and all inside the City of Melbourne (latitude -37.845 to -37.780, longitude 144.935 to 144.987). By name, the 200 live lines are 81 on paths, 57 on roads, 30 on cycle lanes, 24 on crossings and 8 others. 195 count both ways; 5 one way.
- **How much it sees:** from 1 December to 01:00 on 7 December the archive sums to 273,617 pedestrians, 32,091 cyclists and 1,751 e-scooters.
- **A finer copy:** `COM/transport-activity-counts-copy` holds the same sensors in 5-minute bins, long form (`countlocationid, countlinename, countlocationlat, countlocationlong, from, class, count`): 3,702,051 rows, 1 January 2023 to 6 May 2026, 155 locations with a latitude and longitude each, "updated monthly through a manual refresh" and last processed on 2 November 2026. Yearly zips on S3 (2023 is 37.5 MB, 2026 is 288 MB; headers only were read).
- **Licence:** `license: "CC BY"`, `license_url: https://creativecommons.org/licenses/by/4.0/legalcode` on both datasets.
- **Feeds the model as:** the best single source for cycling and scooters: calibration count, temporal profile and near-live signal, by kind of path, with e-scooters counted apart. Its 5-minute copy gives signal-cycle-scale texture for crossings. Tell the City's open data team about the doubled braces; if they fix it the API rows will have positions again.

### Department of Transport and Planning: Bicycle Volume and Speed (permanent counters)

- **What:** every bicycle that crossed an in-ground counter, one row each: site, leg, date, time to the second, speed, wheelbase, headway, gap, direction.
- **Requests:** `TV/dataset/7f12d75d-2da5-441e-9228-fd49f2ca5673/resource/7f25d12e-99a6-48b4-97ff-af6554fa7118/download/bike_site_listing.csv` → 200, 17,641 bytes. The yearly zips are 72 to 150 MB, so the 2024 zip (`…/resource/04816129-f379-42fd-9848-3582683cc996/download/bicycle_volume_speed_2024.zip`, 72,521,483 bytes, `Last-Modified: Fri, 15 Nov 2024`) was read by range requests: its central directory, then two of its inner weekly zips.
- **Result:** the site list has 114 legs at 58 sites, 54 of them in the box (38 on bike paths, 16 on bike lanes; 22 marked commuter, 13 recreational, 3 mixed, 16 unmarked), with `LOC_LEG, SITE_XN_ROUTE, GPS_LAT, GPS_LONG, SURFACE_TYPE, TFM_DESC, BEARING_DESC, REGION, STATUS, PURPOSE`. Some legs are councils' own (Bayside 9, Darebin 6) and six are at pop-up lanes. The 2024 zip holds 41 weekly zips, `2024-01-01_IND.zip` to `2024-06-25_IND.zip`, and one stray file of Black Rock data. The week of 11 to 18 March 2024 holds 239,271 rows from 42 sites, 41 in the box; the busiest legs that week were St Kilda Road southbound south of Anzac Avenue (18,543), the Capital City Trail at Footscray Road (14,771) and Royal Parade (12,635). The last weekly file holds one site, to 24 June 2024.
- **Freshness:** stopped. The dataset page says "**NOTE:** This dataset is currently not being updated", `update_frequency: No Longer Updated`. Years 2015 to 2024 are there.
- **Licence:** "Creative Commons Attribution 4.0" (`license_title` on the Transport Victoria page; the state directory's copy says "Creative Commons Attribution 4.0 International").
- **Feeds the model as:** temporal profile (by hour, weekday, season and weather, at second resolution) and calibration count for cycling at 54 sites across the metropolitan area, including the Bay Trail, Gardiners Creek, the Capital City Trail and the main commuter roads. Two and a half years old at the newest.

### Eco-Counter totems: Merri-bek, Darebin, Stonnington

- **What:** three councils' counting totems, shown on Eco-Counter's public "Eco-Display World Map".
- **Request:** `https://eco-display-map.eco-counter.com/site/100125233` → 200, 791 kB of HTML whose embedded page data lists 584 sites worldwide.
- **Result:** three sites in the box, all reporting today:
  - Merri-bek Council, 322 Park Street, -37.77995, 144.97733 (by its position, the Capital City Trail's Park Street section): bikes and pedestrians, directional, 15-minute data, first data 15 October 2013, last data 7 December 2026 03:15 (+01:00).
  - "Melbourne - Darebin Council", -37.775917, 144.98993 (by its position, on or beside the St Georges Road path): bikes, since 22 November 2014, last data 7 December 2026 03:30 (+01:00).
  - Stonnington Council, 73 Alexandra Avenue, -37.83282, 144.99025 (by its address, beside the Main Yarra Trail): bikes, directional, since 22 April 2020, last data 7 December 2026 01:30 (+01:00).
- **What could not be had:** the counts themselves. The page offers daily, weekly and monthly charts and a PNG or PDF of a chart; its count values come from the page's own server calls, not from an address a client can ask. No documented data endpoint was found in its 28 script files, and none was guessed at.
- **Licence:** none stated on the page ("It is presenting raw data, meaning abnormal or missing data can occur" is its only caution; its legal page could not be located). Unlicensed.
- **Feeds the model as:** nothing yet. Proof that three councils hold live 15-minute bike counts on three of the busiest paths, one with pedestrians, and a reason to ask them.

### Bicycle Network Super Tuesday and Super Sunday

- **City of Melbourne's copies (open).** `COM/annual-bike-counts-super-tuesday/records?select=year,count(*),sum(total)&group_by=year` → 200: 352 rows, 2010 to 2017, 40 to 46 intersections a year, 38,041 riders in the two hours in 2017. Each row has a position, the description of each leg, every turning movement (`leg1_2` …), riders by sex, and eight 15-minute totals from 7:00 to 8:45 am. `COM/super-sunday-bike-count/…` → 200: 59 rows, 2011 to 2017, 8 or 9 sites a year, with `bicycle, walker, runner, dog, other` and four hourly totals from 9 am to noon (2017: 5,027 bikes, 10,913 walkers, 780 runners, 181 dogs). Both say `license: "CC BY"`, CC BY 4.0. Both were last processed in November 2026 but hold nothing after 2017.
- **Bicycle Network's own copies (not open).** data.gov.au lists "Bicycle Network - Super Tuesday Commuter Bike Counts (Points) 2010-2018" and "Super Sunday Recreation Bike Counts (Points) 2011-2018" for Boroondara, Brimbank, Melbourne, Monash, Moonee Valley, Moreland, Whitehorse and Yarra, licensed "CC-BY-NC-4.0", downloadable only through AURIN's data portal (the link redirects to `https://data.aurin.org.au/`; AURIN's own server did not answer the plain client). Non-commercial: outside the project's licences. Not downloaded.
- **Later years:** Bicycle Network's Super Counts page (`https://bicyclenetwork.com.au/our-services/transport-surveys-and-data/super-counts/`, 200) describes the counts as a service "for local councils" with a client data dashboard; no open download. Yarra publishes its yearly result as a PDF (found by search; Yarra's site is bot-walled).
- **Feeds the model as:** calibration count for the morning commuter peak at 46 CBD intersections with turning movements (which way riders go, which a line counter cannot say), and the only count that separates runners from walkers. Nine years old.

### RiderLog (GPS-tracked rides, 2010 to 2013)

See section 7.

## 3. Networks

### OpenStreetMap (already baked as `osm-vic-extract`)

One Overpass request counted what the box holds (`https://overpass-api.de/api/interpreter`, a list of `out count` statements over the box; the first try answered 502, the second 200, data as of 7 December 07:46 UTC):

| Feature | Count in the box |
|---|---|
| `highway=footway` ways | 207,483 (96,545 tagged `footway=sidewalk`, 31,465 `footway=crossing`) |
| `highway=cycleway` ways | 22,759 |
| `highway=path` ways | 13,166 |
| `highway=pedestrian` ways | 1,273 |
| `highway=steps` ways | 4,057 |
| `bicycle=designated` ways | 18,727 |
| roads tagged `sidewalk=both/left/right` | 4,763 |
| `highway=crossing` nodes | 155,947 (13,901 with `crossing=traffic_signals`) |
| `highway=traffic_signals` nodes | 11,398 |
| bicycle parking | 4,488 |
| drinking water | 2,014 |
| schools / universities | 1,381 / 100 |
| beaches / marinas / slipways | 109 / 18 / 61 |
| rowing features / lifeguard features | 10 / 9 |

Licence: ODbL ("The data included in this document is from www.openstreetmap.org. The data is made available under ODbL", in the reply). Feeds the model as: the network, everywhere in the box. Separately mapped footpaths are common (96,545 sidewalk ways); how evenly they cover the suburbs was not measured. Where a street has none, only 4,763 roads carry a tag saying which side has a footpath.

### Department of Transport and Planning: Bicycle Infrastructure Network

- **What:** OpenStreetMap's cycling ways for metropolitan Melbourne, Geelong, Ballarat and Bendigo, corrected by the department and sorted into eight kinds.
- **Requests:** the package lists a 32 MB GeoJSON and a 7.7 MB Parquet (not downloaded). The same data is served by the department's feature service: `https://services-ap1.arcgis.com/sRWrfkKjSushj6ql/arcgis/rest/services/Bike_Lanes/FeatureServer/10/query?where=1=1&returnCountOnly=true&f=json` → 200, 55,537 features; with the box as an envelope → 46,285.
- **Fields:** `InfraType, HwyType, Name, OsmID, DirCardinal, DirRelToWay, Width, AdjFeatures`. By kind, statewide: shared use path (off-road) 23,737; basic painted lane 19,637; shared street (sharrows) 4,548; shared bike/parking lane 3,030; protected bike lane (on-road) 1,556; intermittent or informal 1,092; buffered painted lane 975; separated path (off-road) 962.
- **Freshness:** GeoJSON dated 5 June 2025; "Ad-hoc".
- **Licence:** "Open Data Commons Open Database License 1.0" (its Transport Victoria page): share-alike, as OpenStreetMap is. The project already carries ODbL data.
- **Feeds the model as:** network, with a ready classification of how protected each cycling way is, and the OSM way id to join it to the baked streets.

### Strategic Cycling Corridors and the Principal Bicycle Network

- **Strategic Cycling Corridors:** `DV/package_show?id=strategic-cycling-corridors-scc` → 404. A search engine's copy of the state's metadata record reads "withdrawn from open data 17 February 2025"; the metadata site itself answered 403 to the plain client, so that sentence is not verified at its source. The corridors are still drawn on the department's public map (`https://www.vic.gov.au/strategic-cycling-corridors` links an ArcGIS map), and the layer behind it answers: `https://services-ap1.arcgis.com/sRWrfkKjSushj6ql/arcgis/rest/services/SCC_2020/FeatureServer/0/query?where=1=1&returnCountOnly=true&f=json` → 200, 1,404 lines, 818 of them crossing the box, each with only `CLASSIFICATION` (C1 or C2). The web map's `licenseInfo` is empty and the layer's own item is not public. **Unlicensed.**
- **Principal Bicycle Network:** `DV/package_show?id=principal-bicycle-network-pbn` → 404, and the dataset's page redirects to itself. `https://www.vic.gov.au/bicycle-network-planning` (200) still says the PBN "is also available via the Victorian Government Data Directory … in KML format", linking only the directory's front page. Not available.
- **Pop-up bike lanes:** `TV/…/popup_bike_lanes.geojson` → 200, 354 segments with road name, side, council, trial date and kind. CC BY 4.0.
- **Feeds the model as:** network weight (which routes the state means to be the main ones), if a licence can be had. Ask the department.

### City of Melbourne network datasets

All from `COM`, all 200, all `license: "CC BY"` (CC BY 4.0), all inside the City of Melbourne only.

| Dataset | Rows | What it is, and what to watch for |
|---|---|---|
| `pedestrian-network` | 85,326 lines | The routable walking network the brief asked about. It exists, but the portal's rows hold only `objectid` and `neworkid` (null on 71,060): **the link type the metadata PDF describes (footpath, long-wait crossing, short-wait crossing, zebra, tram crossing, arcade, lane, entrance connector, centroid connector) and its costs are not in the published rows.** Data from 2019. The metadata's suggested costs are worth keeping: 4 km/h, 30 s for a long-wait signal, 15 s for a short one. |
| `bicycle-network` | 130,048 lines | Routable cycling network, 2019, with `roadclass` codes (22 standard lane, 26 kerbside separated, 12 shared path, …), `oneway`, `width`, `management`. 77,624 rows are property connectors (codes 91, 92). |
| `bicycle-routes-including-informal-on-road-and-off-road-routes` | 5,517 segments | The asset register of cycle lanes: `lanetype` (15 kinds, from "Chevron" to "Kerbside Physically Separated"), `protection`, `width`, `length`. Processed 6 December 2026. |
| `footpaths` | 12,222 polygons | Footpath outlines with asset ids. 2022. |
| `footpath-steepness` | 33,585 segments | Gradient of every public footpath segment, with `gradepc`, `deltaz`, `distance`, `rlmax`, `rlmin`. |
| `street-furniture-…` | 26,273 points | 6,618 bicycle rails, 233 hoops, 3,779 seats, 338 drinking fountains, 5 bicycle maintenance stations. Processed 4 December 2026. |
| `drinking-fountains` | 338 | With condition and installation dates. |
| `self-guided-walks` | 34 | Named walking routes. |
| `bike-share-dock-locations` | 50 | The docks of Melbourne Bike Share, a scheme that has closed; `melbourne-bike-share-station-readings-2011-2017` now returns 0 rows. Rejected. |

Feeds the model as: network detail in the centre (steepness for walking and cycling speed; bicycle rails as places bikes stop).

### Traffic signals

- **Sites:** `TV/dataset/923af458-363d-469f-bc5e-84746a80b9a2/resource/1036a318-8867-4dc6-bd84-fc3bcd6cbdb9/download/victorian_traffic_signals.csv` → 200, 301,397 bytes, 5,066 sites with `SITE_NO, SITE_NAME, TYPE, MUNICIPALITY, LATITUDE, LONGITUDE`. In the box: 4,147, of which 2,773 intersections (`INT`), **1,187 pedestrian-operated signals (`POS`)** and 187 flashing pedestrian crossings (`FLASH PX`). Updated yearly (12 August 2026). CC BY 4.0. `SITE_NO` is the key of the SCATS volume files.
- **Pedestrian phases and push-button demand: not published.** The volume data counts vehicles over loops ("assigned to each traffic loop detector (per lane)"). The "Traffic Signal Configuration Data Sheets" are 27 zips of about 2 GB each; the central directory of `0-249.zip` (read by range request) lists 8,228 files: 1,086 HTML pages exported from spreadsheets, 5,604 PNG and 949 GIF images, 71 PDFs. They are operation sheets (signal groups, detector functions, phasing), drawn for people to read, not counts and not tables. Rejected.
- **Feeds the model as:** network (where people can cross under signal control; a POS marks a place people cross mid-block) and, with SCATS vehicle volumes, the wait a pedestrian meets.

### Vicmap Transport and public transport stops

- **Vicmap road network:** `https://opendata.maps.vic.gov.au/geoserver/wfs` (GetCapabilities 200, 511 layers), layer `open-data-platform:tr_road`: 1,275,540 segments statewide, 276,798 in the box, of which 22,266 are `feature_type_code = 'trail'`, 1,012 foot bridges and 4 ferry routes. (The box must be given latitude first: `BBOX(geom,-38.16,144.60,-37.58,145.40)`.) CC BY 4.0. Far thinner than OpenStreetMap for paths; useful only as a check.
- **Public transport stops:** `TV/…/public_transport_stops.geojson` → 200, 8.4 MB, 32,055 points with `STOP_ID, STOP_NAME, MODE`, rebuilt weekly (27 November 2026). In the box: 1,619 tram stops, 2,769 metropolitan train stop points, 17,167 metropolitan bus stops, 410 regional train stop points, 32 SkyBus. CC BY 4.0. The baked GTFS already has these; the file is the easy way to tram stop positions.

### Councils' path datasets

Casey's catalogue (`https://data.casey.vic.gov.au/api/explore/v2.1/catalog/exports/json`, 200, 140 datasets) lists `sharedusepaths_ply_t1eam` (3,543 shared paths with width and surface), `footpaths_ply_t1eam` (28,571), `school_crossings_pt_t1eam` (142), `drinkingfountains_pt_t1eam` (199) and `railway-station-bike-cage-ptv` (48 cages with capacity), all "CC BY 3"; only their catalogue entries were read. data.gov.au lists footpath or bicycle route layers from Maribyrnong, Brimbank, Wyndham, Moonee Valley and Melton and bicycle racks from Hobsons Bay and Brimbank (CC BY 2.5 AU or 3.0 AU); these were seen in search results and not requested.

## 4. Transit as a source of people on foot

### Train Service Passenger Counts (re-read; was rejected)

- **What:** for every timetabled train on every day, at every station it stopped at: scheduled arrival and departure, passengers boarding, passengers alighting, and the load arriving and leaving.
- **Request:** `TV/dataset/46b559b9-1846-4bf9-8ca6-fa4458f090ba/resource/3efba881-89bc-40f9-8e82-c1b433dd1422/download/train_service_passenger_counts_fy_2024_2025.csv`: HEAD 200, 2,837,419,169 bytes, `Last-Modified: Mon, 31 Aug 2026`, `accept-ranges: bytes`. Read by two range requests: the first 60 kB and the last 19 kB.
- **Fields:** `Business_Date, Day_of_Week, Day_Type` (Normal Weekday, School Holiday, …), `Mode` (Metro Trains, V/Line), `Train_Number, Line_Name, Group, Direction, Origin_Station, Destination_Station, Station_Name, Station_Latitude, Station_Longitude, Station_Chainage, Stop_Sequence_Number, Arrival_Time_Scheduled, Departure_Time_Scheduled, Passenger_Boardings, Passenger_Alightings, Passenger_Arrival_Load, Passenger_Departure_Load`.
- **Result:** first row 1 July 2024 (Alamein line), last rows 30 June 2025 (a V/Line service: 350 alighting at Tarneit at 17:22). Seven financial years, 2018-19 to 2024-25, one file each, 2.6 to 2.8 GB.
- **Freshness:** yearly; the newest day is 17 months old.
- **Caveats the page states:** a model, not a count ("derived from a model which includes source data of manual survey counts, myki ticketing data, myki barrier data and manual conductor counts"); the four passenger fields "have been aggregated into Bin sizes to protect passenger privacy" (the sample shows tens); "Services lacking a patronage data source are recorded as having zero counts"; accuracy is lower at the City Loop and other interchanges.
- **Licence:** "Creative Commons Attribution 4.0".
- **Feeds the model as:** generator and temporal profile for every station in the box: people leaving and entering each station in each quarter-hour, by weekday, Saturday, Sunday and school holiday. A bake would stream one year once and keep a few hundred kilobytes: station by day type by quarter-hour, boardings and alightings. Joined to the live timetable it says how many people each arriving train puts on the street.

### Annual station entries (known, verified)

`TV/…/annual_metropolitan_train_station_entries_fy_2024_2025.csv` → 200: 222 stations, 209 in the box, 585,350 entries on a normal weekday in the box. Besides the annual and day-type figures it has five time bands (`Pax_pre_AM_peak, Pax_AM_peak, Pax_interpeak, Pax_PM_peak, Pax_PM_late`): Flinders Street has 3,600 entries in the morning peak and 33,650 in the evening peak. Rounded to 50. The page warns that Southern Cross's figure leaves out platforms 1 to 8. A regional file is listed beside it (not downloaded). Entries only: for exits, use the service counts above.

### Patronage by mode and day type

`TV/…/monthly_average_patronage_by_day_type_and_by_mode.csv` → 200, 4,450 rows: the average daily boardings each month since January 2018 for metropolitan train, tram, metropolitan bus, regional train and regional bus, by day of the week and by day type (normal weekday, school holiday weekday, weekend). Newest month March 2026 (a Wednesday in March: 555,800 tram boardings). CC BY 4.0. Feeds the model as: the scale of tram and bus boardings and how weekdays, weekends and school holidays differ. It is the only tram and bus figure there is.

### Tram stop and bus stop boardings: not published

The portal's 40 packages include none by tram stop, bus stop or route. Nothing by stop was found in the state directory either (`DV/package_search?q=tram stop`). A model has to spread the monthly tram and bus totals over stops by the timetable's service frequency and what surrounds each stop.

### The 2018 Myki datathon set: withdrawn

Not requested: there is nothing to request. By published accounts (an academic paper, arXiv 1908.05004, and news reports found by search) it held about 1.8 billion touch-on and touch-off events from 15 million cards, July 2015 to June 2018, was taken offline on 26 September 2018, and was found by the Victorian Information Commissioner to have breached privacy. Rejected whatever copy may still circulate.

### GTFS-realtime occupancy

Not verified live (the feeds need the key, which was not used). What can be said without it: the tram fixture in the repository (`tests/fixtures/melbourne/tv-gtfsr-tram.vehicle-positions.pb`, 8 vehicles) carries only trip, position, timestamp and vehicle fields, with no `occupancy_status`; `docs/MELBOURNE_SOURCES.md` records a portal notice of 29 September 2025 that tram occupancy was removed "until a later date"; and the portal still describes vehicle positions as "including location and congestion level". The adapter already passes occupancy through when a feed sends it (`server/src/adapters/transit/tv-vehicles.ts`). Whether metropolitan trains or buses send it today is for someone with the key to read off the running server.

## 5. Demand generators and surveys

### VISTA: Victorian Integrated Survey of Travel and Activity

- **What:** the state's household travel survey, as unit records: households, persons, trips, stops (trip legs), journeys to work and to education.
- **Request:** `TV/dataset/174fbf40-bef0-434a-8af0-891c7f3d2323/resource/f8d93c74-cf02-48d7-a368-fc207c0b3c4f/download/trips_vista_2024_2025.csv` → 200, 16,280,970 bytes; the headers of the stops and persons files by range request.
- **Result:** 19,864 trips in 2024-25 (17,217 by residents of Greater Melbourne, 2,647 of Geelong). Each has `starthour, startime` (minutes after midnight), `arrtime`, origin and destination place type and purpose, `origlga, destlga`, `linkmode`, `trippurp`, `cumdist`, up to nine legs with `mode1…9, time1…9, dist1…9`, a weight, and `dayType` (weekday or weekend). `linkmode` counts: Walking 3,169, Bicycle 343, Running/jogging 42, e-Scooter 9, Train 523, Tram 163, Public Bus 146. 5,254 legs are walked, against 3,169 trips whose main mode is walking: the remainder are walking legs of trips by another main mode. Weighted, walking is 16.5% of trips and cycling 1.6%; walking trips start most often at 8 am, noon and 3 pm (about 10% each), cycling at 8 am (16%).
- **Geography: councils only.** Origins and destinations are given by LGA, homes by region. There is no SA1, SA2 or coordinate in the open files.
- **Years:** 2024-25 (published 18 February 2026), 2023-24, 2022-23, a pooled 2012-2020 file (trips 80 MB), and zips for 2007-08 and 2009-10.
- **Licence:** "Creative Commons Attribution 4.0".
- **Feeds the model as:** temporal profile by mode, purpose and day type; trip length and speed distributions for walking, running, cycling and e-scooters; how much walking is a leg of a transit trip; mode shares by council to scale against. Small samples for bikes and scooters: pool the years.

### ABS Census 2021: method of travel to work

- **Request:** `https://data.api.abs.gov.au/rest/data/ABS,C21_G62_SA2,1.0.0/232+10+_T.3..SA2.2` with `Accept: text/csv` → 200, 1,572 rows. No key. (`https://data.api.abs.gov.au/rest/dataflow/ABS?detail=allstubs` lists 1,228 dataflows; G62 exists for SA2 and up, LGA, postal area, suburb and others.)
- **Result:** 524 Victorian SA2s. Walked only: 72,430 people; bicycle: 22,256; of 3,162,928 employed people counted. The five SA2s with the most walkers are all in central Melbourne (1,739 in the first).
- **SA1:** not in the API's dataflow; in the DataPacks. `https://www.abs.gov.au/census/find-census-data/datapacks/download/2021_GCP_SA1_for_VIC_short-header.zip` → HEAD 200, 101 MB (not downloaded); the SA2 pack is 12.9 MB.
- **Origin to destination by mode, and counts by workplace (destination zone):** not in the API (no working-population or destination-zone dataflow is listed) and not in the DataPacks. They come from Census TableBuilder, which needs a registered account. Restricted; not tried.
- **Caveat (from memory, not checked here):** Census night, 10 August 2021, fell in Melbourne's sixth lockdown. The table has rows for "Worked at home" and "Did not go to work"; the walkers and riders it counts are the people who still travelled that day. Use it for where walkers and riders live relative to one another, not for how many there are.
- **Licence:** "All material presented on this website is provided under a Creative Commons Attribution 4.0 International licence" (the ABS copyright page, with exceptions for logos and microdata).
- **Feeds the model as:** generator: where walking and cycling commuters live, at SA2 or SA1.

### City of Melbourne's Census of Land Use and Employment (CLUE)

All `COM`, 200, `license: "CC BY"` (CC BY 4.0), census years 2002 to 2024, last processed 16 March 2026.

| Dataset | Newest year | What it gives |
|---|---|---|
| `employment-by-block-by-clue-industry` | 2024: 520,544 jobs over 603 blocks | Jobs by block in 20 industries. Cells for two or fewer businesses are blanked; row totals are true. |
| `floor-space-by-use-by-block` | 2024 | Square metres by block in 37 uses: office, retail shop, educational/research, entertainment, student accommodation, residential apartment, transport. |
| `cafes-and-restaurants-with-seating-capacity` (in the registry as `com-clue-cafes`) | 2024: 181,372 seats in 3,249 rows | Indoor and outdoor seats at each address. |
| `bars-and-pubs-with-patron-capacity` (`com-clue-bars`) | 2024: 88,766 patrons, 304 venues | |
| `buildings-with-name-age-size-accessibility-and-bicycle-facilities` | 2024: 55,443 bicycle spaces in 14,094 buildings | Bicycle spaces and showers for each building, with a position. |
| `blocks-for-census-of-land-use-and-employment-clue` | 603 polygons | The block outlines to join on `block_id`. "CLUE Block boundaries have been re-aligned and modified during 2025." |

The descriptions say unconfidentialised data "may be made available subject to a data supply agreement" through cityfacts@melbourne.vic.gov.au. Feeds the model as: generator, block by block, for the centre: workers by day, diners by evening, and where bikes are parked.

### Schools

- **Locations:** `https://content.vic.gov.au/DE-School-Locations%20-2026` (from `DV/package_show?id=school-locations-2026`) → 200, CSV, 2,320 schools with sector, type, address and `X, Y`. In the box: 1,224 (787 primary, 218 secondary, 139 combined, 76 special, 4 language; 790 government, 280 Catholic, 154 independent). "Creative Commons Attribution 4.0 International".
- **Enrolments:** `https://content.vic.gov.au/DE-All-Schools-Enrolments-2026` → 200: 2,319 schools with full-time-equivalent enrolments by year level in February 2026 (1,070,240 students), keyed by `School_No` to the locations. Same licence.
- **Terms and holidays:** `vic-important-dates`, already in the registry.
- **Feeds the model as:** generator with a sharp temporal profile (8:15 to 9 am, 3 to 3:45 pm, school days only), and the reason walking trips peak at 3 pm in VISTA.

### Universities, events, parkrun

- **University campuses:** no open headcount by campus was found. OpenStreetMap has 100 university features in the box; CLUE has educational floor space and student accommodation by block; the City's `tertiary-students-profile-2019` has totals for the municipality (85,100 domestic higher-education students living or studying there in 2017).
- **MCG:** `mcg-events`, already in the registry (fixtures, no terms).
- **AFL attendances:** `https://afltables.com/afl/crowds/2026.html` → 200: season attendances by club and venue, published after the games. No terms or licence on the page. Squiggle (in the registry) was not asked: it requires a contact address in the User-Agent, which this research did not send.
- **Marvel Stadium:** in the registry as restricted. **Melbourne Park:** `https://www.mopt.com.au/whats-on/` did not answer the plain client (connection failed). No attendance feed was found for any venue.
- **Event road closures:** `victraffic-disruptions` and `tv-planned-disruptions-road`, already in the registry. The City's own permit dataset has been withdrawn (correction 7); its `event-permits-2014-2018` (2,827 rows, no coordinates) remains.
- **parkrun:** `https://images.parkrun.com/events.json` → 200, 950 kB, 3,032 events worldwide; 49 in the box (47 Saturday 5 km events, 2 junior). Name and position only. The file is what parkrun's own map reads; it is undocumented and carries no licence, and `https://www.parkrun.com.au/` answered 403, so its terms were not read. Unlicensed. OpenStreetMap and Wikidata could give the same places under an open licence. Feeds the model as: a generator of a few hundred runners at each place at 8 am on Saturdays.

## 6. Micromobility

- **GBFS catalogue:** `https://raw.githubusercontent.com/MobilityData/gbfs/master/systems.csv` → 200, 1,287 systems, none in Australia (eleven in New Zealand). No row mentions Melbourne, Victoria, Neuron or Beam.
- **Lime:** `https://data.lime.bike/api/partners/v2/gbfs/melbourne/gbfs.json` → 404; `…/port_phillip/gbfs.json` → 404; the v1 path → 404. Lime's Melbourne page answered 403.
- **Neuron:** `https://gbfs.neuron-mobility.com/` → 200: `{"description":"This is the GBFS service for Neuron GCP-based", …}`. `https://gbfs.neuron-mobility.com/gbfs.json` → 401: `{"error":"INVALID_REQUEST","errorDescription":"Authorization is missing"}`. A feed exists and is kept for partners. Restricted; ask Neuron.
- **Who operates where now: not verified.** The pages that would say (Port Phillip's e-scooter page, Yarra's, Darebin's trial page, the City of Melbourne's bike hire page, Lime's) all refused the plain client. Search results, which are second-hand, say: the City of Melbourne ended its e-scooter contracts in August 2024; Lime and Neuron withdrew their scooters from Yarra in March 2025; Yarra voted on 15 July 2026 to end its shared e-bike trial; Darebin ran a trial from February to August 2026 and then voted to wind it back; Port Phillip still names Lime and Neuron as its scooter operators in an April 2026 update. Treat every item in that sentence as a lead to check, not a finding.
- **Trip data or dashboards from the trials:** none found. No council publishes trips, and the state directory has no dataset for "scooter".
- **What is measured:** the City of Melbourne's AIRS sensors count e-scooters apart from bicycles (1,751 in the first six days of December 2026 across 200 lines, against 32,091 bicycles); VISTA has e-Scooter as a mode (9 trips of 19,864 in 2024-25); the crash data has "E-scooter Rider" as a road user type. Those three are the whole of the open evidence.
- **Docked bike share:** closed; the City's dock dataset describes a scheme that no longer runs.

## 7. Crowdsourced and commercial

### RiderLog (Bicycle Network's app, 2010 to 2013)

- **What:** GPS-recorded rides from volunteers using Bicycle Network's RiderLog app, anonymised by UNSW's City Futures Research Centre: each ride is a list of 500 m grid cells it passed through.
- **Requests:** `https://citydata.ada.unsw.edu.au/api/3/action/package_search?q=riderlog` → 200, 19 datasets, four for Greater Melbourne (2010, 2011, 2012, 2013) and a 500 m grid. (The older host `citydata.be.unsw.edu.au`, which data.gov.au still links, fails certificate verification.) `https://citydata.ada.unsw.edu.au/downloads/shapefiles/greatermelbourne_vic_riderlogpublic_2013.zip` → 200, 18,270,549 bytes. The other years are 20, 46 and 33 MB (HEAD only).
- **Result (2013):** 440,055 points, 426,430 in the box, over 6,064 grid cells; 12,986 rides by 653 riders (10,544 marked Transport, 2,442 Recreation). Fields: `RouteId, RiderID, RidePurpos, Distance, Duration, AvSpeed, TopSpeed, SA1_start, SA1_end, Gender, YOB, Age, startyear, startmonth, startdate, startday, starthour, startmin, Cell_SA1, Cell_SA2, Cell_ID`.
- **Not 2014:** the Melbourne files end in 2013.
- **Licence:** each Melbourne dataset's page says "Creative Commons Attribution" (`license_id: cc-by`, `license_url: http://www.opendefinition.org/licenses/cc-by`), with no version. A search result reports that the Research Data Australia record for the national collection says CC BY-NC 4.0; that record was not read here. **The two disagree; settle it before use.** The files carry a rider id with year of birth and sex: aggregate, and keep neither.
- **Feeds the model as:** the only open evidence of *which routes* riders choose across the whole box: cell-to-cell flows to weight the cycling network, with start hour and purpose. Thirteen years old, from a self-selected group, before most of the protected lanes existed.

### Strava

- **Metro:** `https://metro.strava.com/` → 200. Its own words: "We work with urban and trail planners, outdoor recreation teams, city governments and safe-infrastructure advocates … access to Strava Metro is free of charge. Apply for a Metro Partnership". Free, but by application to an organisation of those kinds, under a partner agreement that was not read (the help-centre article redirected). Restricted.
- **Global heatmap:** covered by Strava's terms of service (`https://www.strava.com/legal/terms`, 200): "Automated access to or collection of data from the Services—by any means, including data mining, robots, screen scraping, scripts, or similar data-gathering tools … is prohibited." Not usable.

### OpenStreetMap public GPS traces

`https://api.openstreetmap.org/api/0.6/trackpoints?bbox=144.955,-37.822,144.975,-37.810&page=0` → 200, GPX, 5,000 points (the page limit) in 82 tracks, timestamps from October 2023 to 25 November 2026. No mode is recorded (walk, ride and drive are mixed), coverage is thin, and the reply states no licence; the terms under which contributors upload traces were not read. Verified as reachable; not recommended beyond a sanity check of where paths are really used.

### Others

- **Bike Citizens:** a commercial product for cities; no open data. Not requested.
- **Mobile-phone-derived movement** (DSpark, Near/Azira, Kinesso, Telstra Location Insights): commercial; noted only.
- **AURIN:** holds the Bicycle Network counts above under CC BY-NC.

## 8. Safety data usable as an exposure proxy

### Victoria road crash data

- **What the existing bake does with it:** nothing (correction 4).
- **Requests:** the package lists eleven resources. The flat file `…/resource/5df1f373-0c90-48f5-80e1-7b2a35507134/download/victorian_road_crash_data.csv` is 70,944,907 bytes (`Last-Modified: Mon, 09 Nov 2026`), so its first 3 MB and last 0.5 MB were read by range request; likewise the first 200 kB of `person.csv`.
- **Fields (flat file):** `ACCIDENT_NO, ACCIDENT_DATE, ACCIDENT_TIME, ACCIDENT_TYPE, DAY_OF_WEEK, DCA_CODE, DCA_CODE_DESCRIPTION, LIGHT_CONDITION, ROAD_GEOMETRY, SEVERITY, SPEED_ZONE, ROAD_NAME, LGA_NAME, LATITUDE, LONGITUDE, TOTAL_PERSONS, FATALITY, SERIOUSINJURY, OTHERINJURY,` **`BICYCLIST, PEDESTRIAN,`** `PED_CYCLIST_5_12, PED_CYCLIST_13_18, OLD_PED_65_AND_OVER, MOTORCYCLIST, NO_OF_VEHICLES, PT_VEHICLE, DEG_URBAN_NAME, RMA, …`. One row per crash.
- **Result:** of the 8,539 crashes in the first 3 MB (statewide, unsorted), 852 involved a bicyclist and 753 a pedestrian. The person table's `ROAD_USER_TYPE_DESC` includes "Pedestrians", "Bicyclists" and "E-scooter Rider". A count inside the box was not made (it needs the whole file). The sample's newest dates are in late 2025; the page says monthly updates "with a 7 month lag".
- **Licence:** "Creative Commons Attribution 4.0".
- **Feeds the model as:** a check, not a count. Crashes with a pedestrian or cyclist, by place and hour, show where people on foot and bikes meet traffic across the whole box, including suburbs with no counter. Use them to validate the model's spatial pattern (injuries per modelled person-kilometre should not vary wildly), not to scale it: danger varies as well as exposure. Since 2012, injury crashes only. Use the flat file; the person table holds ages and sexes and should be left alone.

## 9. Water and beach

- **Beach attendance:** Life Saving Victoria publishes none. A search found only its annual and drowning reports (totals) and a 2013 list of clubs: `DGA/package_show?id=lifesaving-locations-victoria` → 200, `lifesaving.csv` 56 clubs with addresses and no coordinates, "Creative Commons Attribution 3.0 Australia".
- **Beachsafe (Surf Life Saving Australia):** the site's own API answers without a key. `https://beachsafe.org.au/api/v4/map/beaches?neCoords[]=-37.58&neCoords[]=145.40&swCoords[]=-38.16&swCoords[]=144.60` → 200: 67 beaches, each with a position, facilities, weather, `patrol` (0, 1 or 2), `is_patrolled_today {start, end, flag}` and **an `attendance` array**. `https://beachsafe.org.au/api/v4/beach/st-kilda` → 200: St Kilda was patrolled today from 11:00 to 19:00, and its `attendances` array was empty in a reply rendered at 15:53 local, as was every beach's `attendance` in the box. So the field exists and held nothing on a cool Monday (about 16 °C at the two beaches whose weather was read); whether it fills on a hot weekend is not known. The terms of use page is drawn by script and was not read; no licence is stated in the replies. Restricted (unlicensed). Feeds the model as: at least a live signal of which beaches are patrolled and when; possibly attendance, if the field is ever filled and SLSA agrees.
- **Beach facilities and safety rating** (DEECA, CC BY 4.0): the state directory lists it, but every format is a DataShare order, which needs an email address. Not requested. It covers "ocean beaches".
- **EPA Beach Report and Yarra Watch:** already integrated (`epa-vic-beach-report`): the water quality forecast for 36 bay beaches is a daily signal of whether swimming is advised.
- **Boating Vic (Safe Transport Victoria):** the site's own API answers without a key. `https://www.boating.vic.gov.au/api/v1/facilities` → 200: 417 boat ramps and access points, 17 in the box, each with `status`, `hasActiveCams` and **`isBusy`**; ten ramps in the box had a value (all `false` at 7 pm on a Monday), among them Altona, Black Rock, Mordialloc, Patterson River, Newport and Frankston. `…/api/v1/facilityDetails/{id}` → 200: car park capacity (St Kilda Marina 80, Altona 105), ramp lanes, cameras. Two "rowing access points" are listed, on the Yarra at Boathouse Drive and on the Maribyrnong at Essendon. `…/api/v1/statistic/{id}` → 200 with an empty list. No licence or terms were found in the app. Restricted (unlicensed). Feeds the model as: a live signal of small-boat launching at the bay's ramps.
- **Rowing on the Yarra:** Rowing Victoria's calendar (`https://www.rowingvictoria.asn.au/events/calendar/download` → 200) is a PDF of the current month made on request; December 2026 lists "No events" on most days. Regatta entries are run through a separate entry system (linked, not read). No feed, no licence. Rejected. Daily club rowing (dawn, and after school in term) is not recorded anywhere open; OpenStreetMap maps the boathouses (10 rowing features).
- **Sailing races, kite surfing, paddling, open-water swimming:** nothing open was found. `https://www.sailing.org.au/` answered 200 but offers no race calendar feed that was seen. Club racing (Wednesday evenings and weekends in summer) would have to be modelled from the clubs' positions (18 marinas, 61 slipways in OpenStreetMap), the wind (already integrated) and the daylight. Yachts that carry AIS already appear through `openwaters`.
- **Swimming pools and baths:** OpenStreetMap has 86 swimming sports centres in the box. No attendance data.

## The ten most valuable sources, ranked

1. **City of Melbourne pedestrian counting system** (`com-pedestrian-hourly`, `com-pedestrian-past-hour`): 99 live sensors, 17 years of hours. The anchor for walking, though only in the centre. CC BY 4.0. Integrated.
2. **City of Melbourne transport activity counts** (`com-transport-activity-counts`): pedestrians, cyclists and e-scooters each hour on 200 lines, an hour or two behind, by kind of path. Positions solved through the monthly archive. CC BY 4.0.
3. **Train Service Passenger Counts** (`tv-train-service-passenger-counts`): people on and off every train at every station. The largest single generator of people on foot, for the whole box, by quarter-hour. CC BY 4.0. Seventeen months old at the newest; a bake.
4. **OpenStreetMap, with the department's Bicycle Infrastructure Network**: the network everywhere: 207,000 footways, 156,000 crossings, 23,000 cycleways, and each cycling way's kind. ODbL.
5. **VISTA**: the shape of the day for walking, running, cycling and scooters, by purpose and day type; trip lengths; walking as a leg of transit; mode shares by council. CC BY 4.0.
6. **Bicycle Volume and Speed** (the department's counters, 2015 to June 2024): every bicycle at 54 sites across the box, to the second. The only cycling calibration outside the centre. CC BY 4.0. Stopped.
7. **ABS Census 2021, method of travel to work** (SA2 by API, SA1 by DataPack): where walkers and riders live. CC BY 4.0. Taken during a lockdown.
8. **CLUE by block, and the state's schools with enrolments**: jobs, floor space, seats and bicycle spaces for every block of the centre; 1,224 schools in the box with their student numbers. CC BY 4.0.
9. **Station entries, patronage by day type, stops and the timetable**: the scale of tram and bus boardings (monthly, by day type) to spread over 1,619 tram stops and 17,167 bus stops by service frequency. CC BY 4.0.
10. **Victoria road crash data, flat file**: pedestrian and cyclist crashes by place and hour across the whole box, to check the model where nothing counts. CC BY 4.0.

Close behind: Casey's live street counters (the only suburban pedestrian counts), the traffic signal site list (1,187 pedestrian-operated signals), the City's Super Tuesday turning counts, and RiderLog once its licence is settled.

## What is closed, and whom one would have to ask

| What | Who holds it | State |
|---|---|---|
| Bicycle counter data after June 2024 | Department of Transport and Planning | "Currently not being updated." Ask whether the counters still run and whether publication will resume. |
| Tram stop and bus stop boardings (Myki) | Department of Transport and Planning | Never published by stop. Ask for stop-level averages by time band, as the station entries are. |
| Strategic Cycling Corridors, Principal Bicycle Network | Department of Transport and Planning (the ArcGIS items belong to `networkdata_victransport`) | Withdrawn from open data; the corridors' layer answers without a licence. Ask for a licence or the reason. |
| Pedestrian demand at signals (push-button calls, walk phases) | Department of Transport and Planning (SCATS) | Not published; only vehicle loops and drawn configuration sheets. |
| Live counts from the Eco-Counter totems | Merri-bek, Darebin and Stonnington councils | Shown on Eco-Counter's map with no licence and no data address. Ask each council for an export or an Eco-Visio public API link, and a licence. |
| Bay Trail and other council counters | Bayside (nine legs in the department's list), Yarra, Maribyrnong, Port Phillip | Bayside's and Darebin's older data is inside the department's files; nothing current is published. |
| Trail counters on the Capital City, Main Yarra and Bay trails and the Tan | Parks Victoria, Melbourne Water, City of Melbourne | Nothing published. Ask whether they exist. |
| Super Tuesday and Super Sunday counts after 2017 | Bicycle Network, and each council that paid for them | AURIN's copy to 2018 is CC BY-NC. Ask a council for its own results under CC BY, as the City of Melbourne gave its to 2017. |
| Beach attendance | Life Saving Victoria; Surf Life Saving Australia (Beachsafe) | Not published; Beachsafe's API has an empty attendance field and no licence. |
| Shared e-scooter and e-bike positions and trips | Neuron (GBFS server, token required), Lime (no Melbourne feed), and the councils that license them | Ask Neuron for a token; ask Port Phillip whether its permit requires a public feed. |
| Strava Metro | Strava | Free to planners, governments and advocates by application; a private map project may not qualify, and what may be shown publicly depends on the partner agreement. |
| Unconfidentialised CLUE | City of Melbourne (cityfacts@melbourne.vic.gov.au, named on the dataset pages) | "Subject to a data supply agreement." |
| Origin-destination by mode, workplace counts by destination zone | ABS (Census TableBuilder) | Free with a registered account; CC BY 4.0 once extracted. |
| The AIRS geometry fault | City of Melbourne open data team | Not closed, broken: tell them recent rows have null geometry because the source writes doubled braces. |
| Ramp busyness, boating facilities | Safe Transport Victoria (Boating Vic) | Served without a licence. Ask for one. |
| parkrun event list | parkrun | Served without a licence; the site refuses plain clients. |
| Event attendances | MCC, Marvel Stadium, Melbourne & Olympic Parks, the AFL | No feeds. AFL Tables posts crowds after games, with no licence. |

## Surprises

1. **The rejected train file is the best generator in the state.** Every train, every station, every day, boardings and alightings: seven years of it, open, misfiled in the registry as a yearly average.
2. **The lost geometry was sitting in the dataset's own archive**, one small file a month, with a doubled-brace fault that explains why the API lost it.
3. **The state stopped publishing its bicycle counters in mid-2024.** The one statewide, automatic, long-running measure of cycling has no open successor; the City of Melbourne's 200 camera lines now carry the whole live record, and only inside one council.
4. **The Strategic Cycling Corridors were withdrawn from open data yet are still served to anyone, unlicensed**, and the Principal Bicycle Network page still tells readers to fetch a file that is gone.
5. **Neuron runs a GBFS server.** It answers by name and asks for a token. A scooter feed for Melbourne is a permission away, not an engineering problem.
6. **Three councils' path counters reported within the hour** on Eco-Counter's world map (one counts pedestrians too), with no licence and no way to ask for the numbers.
7. **Casey, 40 km out, has live street pedestrian counters** on an open portal; no inner council but Melbourne does.
8. **Beachsafe's API has an attendance field for every beach**, empty today. If lifesavers' head counts ever flow into it, it is the only beach crowd data in the state.
9. **Boating Vic says whether each boat ramp is busy**, from its cameras.
10. **The City's routable pedestrian network has lost the one attribute that made it routable** (the link type) on the way into the portal.
11. **The crash data already knows about e-scooter riders**, and VISTA has e-scooters and running as modes of their own: the surveys have moved faster than the counters.
12. **The council and operator websites are closed to plain clients almost without exception** (Port Phillip, Yarra, Darebin, Maribyrnong, the City of Melbourne, Lime, parkrun, Development Victoria): who runs which scooter scheme tonight could not be established from a primary source.
13. **VISTA's geography is the council**, not the neighbourhood, and the 2021 Census was taken in lockdown: the two standard sources of where people walk are both blunt in Melbourne.

## Not verified, in one place

- Which shared scooter and bike operators run in which council today (bot walls; search results only).
- The withdrawal date of the Strategic Cycling Corridors (metadata site 403; search snippet only).
- Maribyrnong's counters (site 403).
- Whether GTFS-realtime carries occupancy for trains and buses (needs the key).
- The pedestrian file from Port Phillip beyond its first rows (303 MB), the regional station entries, the Bicycle Infrastructure Network's GeoJSON and Parquet files, Casey's path layers, the other councils' path layers on data.gov.au, the AURIN copies of the Super Counts, the SA1 DataPack's contents (HEAD only), the 5-minute AIRS yearly zips (HEAD only).
- A count of pedestrian and cyclist crashes inside the box (71 MB file; sampled).
- RiderLog's true licence (the dataset pages say CC BY; another record is reported to say CC BY-NC).
- The licence of OpenStreetMap's public GPS traces, Beachsafe's terms of use, Boating Vic's terms, parkrun's terms, Eco-Counter's legal page, Strava Metro's partner agreement.
- That Census night 2021 fell in lockdown (stated from memory).
