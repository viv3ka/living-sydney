# Melbourne fixtures

Trimmed real replies from the sources in `registry/melbourne/`, for testing adapters before they run. Every file was fetched
on 4 December 2026 by a plain client (`open-data-client/1.0`) with no key, account or contact details, and cut to a handful
of items; nothing else in a value was changed except where the table says a field was blanked. Times are UTC, taken from the
reply's `Date` header where one was kept, otherwise from the moment of the request. Personal details were removed: VicEmergency's
`cap.contact` (a staff member's email) and VicTraffic's `orgContact` (phone numbers). The organisational addresses in the ABC
feed's channel and the VicEmergency hotline number (1800 226 226) are public and kept.

The three `tv-…` files dated 6 December 2026 were fetched later, with Viveka's Transport Victoria key, which is sent in a header and
appears in no reply. For the other keyed sources (EPA Victoria's API, the PTV Timetable API, Servo Saver) no provider publishes an example
reply to guests, so there is no documentation sample; the EPA files show what an unkeyed request gets. Restricted sources have no
fixture: their terms forbid copying.

The licence of each file is the licence of its source, given in its record. The news feeds are copyright of their publishers and are
kept to three items for testing only.

| File | Record | Source | Captured (UTC) | Trimming |
|---|---|---|---|---|
| `vicemergency-osom.json` | `vicemergency` | https://emergency.vic.gov.au/public/osom-geojson.json | 2026-12-04T05:14:31Z | One feature for each kind seen (12 of 110), conditions forecasts cut to two days. `cap.contact` (a staff member's email address) blanked to `""`. Compact JSON, otherwise unchanged. |
| `emv-cfa-incidents.json` | `emv-cfa-incidents` | https://data.emergency.vic.gov.au/Show?pageId=getIncidentJSON | 2026-12-04T05:14:31Z | 5 of 10 results, those inside the map first. |
| `cfa-tfb-fdr-forecast.xml` | `cfa-fire-danger` | https://www.cfa.vic.gov.au/cfa/rssfeed/tfbfdrforecast_rss.xml | 2026-12-04T05:14:13Z | Whole file (four days). |
| `com-parking-bay-sensors.json` | `com-parking-bay-sensors` | Explore API v2.1 `on-street-parking-bay-sensors/records?limit=6&order_by=status_timestamp desc` | 2026-12-04T05:14:13Z | 6 of 6,324 rows. |
| `com-pedestrian-past-hour.json` | `com-pedestrian-past-hour` | `pedestrian-counting-system-past-hour-counts-per-minute/records?limit=6&order_by=sensing_datetime desc` | 2026-12-04T05:14:13Z | 6 of 31,018 rows. |
| `com-pedestrian-hourly.json` | `com-pedestrian-hourly` | `pedestrian-counting-system-monthly-counts-per-hour/records?limit=6&order_by=sensing_date desc,hourday desc` | 2026-12-04T05:14:13Z | 6 of 1,632,898 rows. |
| `com-pedestrian-sensor-locations.json` | `com-pedestrian-past-hour` | `pedestrian-counting-system-sensor-locations/records?limit=6` | 2026-12-04T05:14:13Z | 6 of 134 sites. |
| `com-transport-activity-counts.json` | `com-transport-activity-counts` | `transport-activity-counts/records?limit=5&order_by=datetime desc` | 2026-12-04T05:14:13Z | Newest 5 rows; note `geometry: null` on recent rows. |
| `com-transport-activity-counts-with-geometry.json` | `com-transport-activity-counts` | same, `where=geometry is not null` | 2026-12-04T05:14:13Z | 4 older rows (31 October) showing the count-line geometry the newer rows lack. |
| `com-transport-activity-counts-hour.json` | `com-transport-activity-counts` | `transport-activity-counts/exports/json?select=countlineid,countlinename,datetime,classcounts_pedestrian,classcounts_cyclist,classcounts_escooter&where=datetime = date'2026-12-07T08:00:00Z'` | 2026-12-07T10:12Z | 7 of 186 rows: a path, a crossing, a cycle lane, two roads (one with nothing counted), the Southbank promenade and Swanston Street. Fetched by workstream C. |
| `com-transport-activity-counts-alive.json` | `com-transport-activity-counts` | same dataset, `select=countlineid,max(datetime) as last&where=datetime >= now(hours=-24)&group_by=countlineid` | 2026-12-07T10:12Z | The same lines, and Royal Park North, alive in the day with no row in that hour. |
| `com-transport-activity-counts-archive.csv` | `com-transport-activity-counts` | archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads/2026/2026-12.csv.gz | 2026-12-07T09:54Z | Header and the newest row of each of those eight lines, geometry with its doubled braces as written. |
| `com-transport-activity-counts-before.json` | `com-transport-activity-counts` | archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads/2026/2026-11.csv.gz | 2026-12-07T09:54Z | The same eight lines' rows for 7-8 pm on Monday 16 November 2026, two days before the fall, written as the API writes them: its field names, the time in UTC, an empty class as null. Counts unchanged. The hour the lines are shown again on. |
| `casey-pedestrian-streets.json` | `casey-pedestrian-hourly` | data.casey.vic.gov.au `pedestrian/exports/json`, the street channels' rows from 05:00 to 10:00 UTC on 7 December | 2026-12-07T10:13Z | Whole reply (21 rows), fields as the adapter asks for them. |
| `casey-pedestrian-usual.json` | `casey-pedestrian-hourly` | same dataset, `avg(val_calibrated)` and `count(*)` per `dev_netid`, Active rows, 09:00 UTC on the eight Mondays before | 2026-12-07T10:13Z | Whole reply (8 rows). |
| `casey-pedestrian-last-active.json` | `casey-pedestrian-hourly` | data.casey.vic.gov.au `pedestrian/exports/json?select=dev_netid,max(date) as last&where=dev_label = 'Active' and dev_site in (…the three streets)&group_by=dev_netid` | 2026-12-07T11:58:18Z | Whole reply (10 rows): each street channel's newest row marked Active, asked once a day by the adapter for since when a silent channel has been silent. Fetched by workstream Q. |
| `casey-pedestrian-night.json` | `casey-pedestrian-hourly` | data.casey.vic.gov.au `pedestrian/exports/json`, the street channels' rows over the portal's whole window (fetched by workstream C, kept in `.geo/melbourne/counts/dl/casey-pedestrian-streets.json`) | 2026-12-07T10:03Z | The street channels' rows, every label, from 10:00 UTC on 23 August to 00:00 UTC on 24 August 2026 (8 pm Sunday to 10 am Monday in Melbourne): 133 rows, ten channels. Judged by its share, the feed stepped down at midnight, its hours to 3 am holding 5 to 6% of the usual with eight or nine channels counting, three to six of them nobody. Cut by workstream Q for its review of 8 December (finding 5). |
| `count-lines-feed.json` | `com-transport-activity-counts` | archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads, every month from 2025-11 to 2026-12 (fetched by workstream C) | 2026-12-07T09:54Z | Not the rows but what the adapter makes of them (workstream Q): for each hour from 1 October 2026 to the archive's newest (`fall`), and from 20 to 24 February 2026 (`gap`), the people counted by the lines that sent a row in the day before, in the modes the counts table has a usual for, and that usual summed, `[counted, usual]` to a tenth, or `null` for an hour no line sent a row in. Cut by `tools/movement/quality_replay.ts --write` through the adapter's own `lineHours` and `feedHour`. |
| `count-lines-fall.csv` | `com-transport-activity-counts` | the same archive, 2026/2026-11.csv.gz | 2026-12-07T09:54Z | Every row from 11 am to 3:59 pm (+11:00) on 18 November 2026, the afternoon of the fall, with six of the archive's columns (`CountLineId`, `datetime`, `CountLineName`, `pedestrian`, `cyclist`, `escooter`); values as written. Cut by the same tool. |
| `count-lines-places.json` | `com-transport-activity-counts` | the same archive, every month | 2026-12-07T09:54Z | Where each line in `count-lines-fall.csv` is, as the adapter's `linePlaces` reads it from the newest row with geometry: `{line: [lat, lon, name]}`. |
| `count-line-58256-stuck.csv` | `com-transport-activity-counts` | the same archive, 2026/2026-10.csv.gz | 2026-12-07T09:54Z | Line 58256 (La Trobe St, a road) from 2 pm to 10:59 pm (+11:00) on Saturday 10 October 2026, the evening its cyclists were counted at 44 five hours running; the same six columns. |
| `com-pedestrian-silent-56.json` | `com-pedestrian-past-hour` | `pedestrian-counting-system-monthly-counts-per-hour/exports/csv?select=location_id,sensing_date,hourday,pedestriancount` (fetched by workstream Q), and the sensor list `pedestrian-counting-system-sensor-locations` (fetched by workstream C) | 2026-12-07T11:02Z, 2026-12-07T09:53Z | Every counter marked `A` with a usual in the counts table, by the hour from 2 pm on 10 July to 3:59 am on 12 July 2026 (+10:00), `null` where the table has no row; counter 56 (Lonsdale St - Elizabeth St North) wrote nothing from 11 am to 8:59 pm on the 11th. With the sensor list's rows for those counters, nine of its fields. Cut by the same tool. |
| `com-microclimate-sensors.json` | `com-microclimate-sensors` | `microclimate-sensors-data/records?limit=4&order_by=received_at desc` | 2026-12-04T05:14:13Z | The feed has stalled (newest row 22 November); kept for its shape only. |
| `portwatch-daily-melbourne-geelong.json` | `portwatch` | Daily_Ports_Data FeatureServer, `portid IN ('port729','port383') AND date >= '2026-11-20'` | 2026-12-04T05:16:32Z | 6 of 16 features. |
| `abc-news-vic.xml` | `abc-news-vic` | abc.net.au/news/feed/54242/rss.xml | 2026-12-04 05:19:13 | 3 of 25 items; the channel’s two organisational ABC addresses kept. |
| `aemo-grid.csv` | `aemo-grid` | NEMweb PUBLIC_DISPATCHIS_202612041520 | 2026-12-04 05:20:43 | Header and VIC1 rows. |
| `aodn-wave-nrt-port-phillip.geojson` | `aodn-wave-nrt-port-phillip` | AODN WFS aodn_wave_nrt_v2_timeseries_map, bay box | 2026-12-04 05:24:00 | The newest reading of each of the nine buoys. |
| `arpansa-uv.xml` | `arpansa-uv` | ARPANSA uvvalues.xml | 2026-12-04 05:26:16 | The Melbourne location only. |
| `ausbathytopo-250m.hobsons-bay.tif` | `ausbathytopo-250m-2026` | AusSeabed WCS GetCoverage, 144.80-144.95, -37.95 to -37.83 | 2026-12-04 05:48:46 | A small box over Hobsons Bay (60 x 48 cells, float32 GeoTIFF); the bake asks for the whole bay the same way. |
| `bom-acorn-sat-86338.sites.csv` | `bom-acorn-sat-86338` | ACORN-SAT acorn_sat_sites.csv | 2026-12-04 05:25:21 | Header and the Melbourne row. |
| `bom-hcs-river-rain.html` | `bom-hcs-river-rain` | bom.gov.au/cgi-bin/wrap_fwo.pl?IDV60201.html | 2026-12-04 05:18:08 | The table rows for the Yarra catchment. |
| `bom-marine-warnings-vic.xml` | `bom-marine-warnings-vic` | bom.gov.au/fwo/IDZ00073.warnings_marine_vic.xml | 2026-12-04 05:36 | Whole file (one item). |
| `bom-tide-predictions-point-lonsdale.table.html` | `bom-tide-predictions-williamstown` | getTidesTable.php, aac VIC_TP009 | 2026-12-04 05:19:2x | Turns for 3-5 December (8). |
| `bom-tide-predictions-williamstown.next.json` | `bom-tide-predictions-williamstown` | getNextTides.php, aac VIC_TP003 | 2026-12-04 05:19:18 | Whole reply. |
| `bom-tide-predictions-williamstown.pdfs.json` | `bom-tide-predictions-williamstown` | getPdfs.php, VIC_TP003 | 2026-12-04 05:19:2x | Whole reply. |
| `bom-tide-predictions-williamstown.sites.json` | `bom-tide-predictions-williamstown` | tide_prediction_sites.json | 2026-12-04 05:19:2x | Four Victorian sites, Williamstown among them. |
| `bom-tide-predictions-williamstown.table.html` | `bom-tide-predictions-williamstown` | getTidesTable.php, aac VIC_TP003 | 2026-12-04 05:19:2x | Turns for 3-5 December (7). |
| `bom-water-data-online.tslist.json` | `bom-water-data-online` | KiWIS getTimeseriesList, Storage Volume | 2026-12-04 05:27:03 | Melbourne storages only. |
| `bom-water-data-online.values.json` | `bom-water-data-online` | KiWIS getTimeseriesValues ts_id 289300010 | 2026-12-04 05:27:07 | Four days, 28 November to 1 December (the last null). |
| `casey-planning-register.json` | `casey-planning-register` | data.casey.vic.gov.au Explore API records | 2026-12-04 05:14:15 | A few rows. |
| `com-building-footprints.records.json` | `com-building-footprints-2023` | Explore API `2023-building-footprints/records` | 2026-12-04 05:19:34 | Two tiers of Australia 108 and the West Gate Bridge span. |
| `com-building-permits.json` | `com-building-permits` | Explore API `building-permits/records` | 2026-12-04 05:12:22 | A few rows. |
| `com-clue-bars.json` | `com-clue-bars` | Explore API `bars-and-pubs-with-patron-capacity/records` | 2026-12-04 05:12:30 | A few rows. |
| `com-clue-cafes.json` | `com-clue-cafes` | Explore API `cafes-and-restaurants-with-seating-capacity/records` | 2026-12-04 05:12:30 | A few rows. |
| `com-development-activity-monitor.json` | `com-development-activity-monitor` | Explore API `development-activity-monitor/records` | 2026-12-04 05:12:32 | A few rows. |
| `com-live-music-venues.json` | `com-live-music-venues` | Explore API `live-music-venues/records` | 2026-12-04 05:12:13 | A few rows. |
| `com-trees.json` | `com-trees` | Explore API `trees-with-species-and-dimensions-urban-forest/records` | 2026-12-04 05:12:30 | A few rows. |
| `concrete-playground-melbourne.xml` | `concrete-playground-melbourne` | concreteplayground.com/melbourne/feed | 2026-12-04 05:22:25 | 3 items. |
| `epa-vic-air-forecast.json` | `epa-vic-air-forecast` | epa.vic.gov.au/api/environment/air/forecasts | 2026-12-04 05:15:01 | The three centre items; district polygons dropped. |
| `epa-vic-airwatch-website.json` | `epa-vic-airwatch-website` | epa.vic.gov.au/api/environment/air/sites | 2026-12-04 05:15:01 | 5 of 90 sites. |
| `epa-vic-beach-report.json` | `epa-vic-beach-report` | epa.vic.gov.au/api/environment/water/sites | 2026-12-04 05:15:01 | 6 of 40 sites. |
| `epa-vic-environment-monitoring-api.401.headers.txt` | `epa-vic-environment-monitoring-api` | gateway.api.epa.vic.gov.au/environmentMonitoring/v1/sites?environmentalSegment=air | 2026-12-04 05:12:42 | The 401 headers: what an unkeyed request gets. No provider example exists to guests. |
| `epa-vic-environment-monitoring-api.401.json` | `epa-vic-environment-monitoring-api` | as above | 2026-12-04 05:12:42 | The 401 body. |
| `epa-vic-yarra-watch-reaches.json` | `epa-vic-yarra-watch-reaches` | epa.vic.gov.au/api/environment/water/yarra | 2026-12-04 05:15:01 | Whole reply (5 features). |
| `ga-earthquakes-vic.json` | `ga-earthquakes` | earthquakes.ga.gov.au WFS, Victorian box | 2026-12-04 05:21:40 | A few features; shows the `epicentral_time` eleven-hour error. |
| `guardian-victoria.xml` | `guardian-victoria` | theguardian.com/australia-news/victoria/rss | 2026-12-04 05:22:24 | 3 items. |
| `mcg-events.html` | `mcg-events` | mcg.org.au/events | 2026-12-04 05:23:30 | Two event cards from the list, as served. |
| `meteostat-melbourne.station.json` | `meteostat-melbourne` | Meteostat station metadata, 94866 | 2026-12-04 05:25:40 | Whole record. |
| `portphillip-infocouncil-meetings.html` | `portphillip-infocouncil` | portphillip.infocouncil.biz | 2026-12-04 05:15:43 | The meetings table. |
| `ptv-gtfs.11-skybus.agency.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | Folder 11 (SkyBus): the first five rows of each file. |
| `ptv-gtfs.11-skybus.calendar.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.11-skybus.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.11-skybus.shapes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.11-skybus.stop_times.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.11-skybus.stops.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.11-skybus.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | as above |
| `ptv-gtfs.2-metro-train.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | Folder 2 routes.txt, whole (35 routes; note the BOM and route_type 400, and the -R replacement-bus twins). |
| `ptv-gtfs.3-tram.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | Folder 3 routes.txt, whole (24 routes, route_type 0). |
| `ptv-gtfs.4-metro-bus.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, Range reads | 2026-12-04 about 05:14 | Folder 4 routes.txt, first 11 of 746 routes (route_type 3 and 701). |
| `ptv-gtfs.1-vline.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 1 (V/Line trains) routes.txt, whole (13 routes; route_short_name is the corridor, "Ballarat" for the Ararat and Maryborough routes too). |
| `ptv-gtfs.1-vline.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 1 trips.txt: the first trip of each route, rows unchanged. |
| `ptv-gtfs.2-metro-train.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 2 trips.txt: the first trip of each route that has trips (26 of 35), rows unchanged; includes the -R replacement buses. |
| `ptv-gtfs.2-metro-train.stops.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 2 stops.txt: Flinders Street, the parent station and its first three platforms, rows unchanged. |
| `ptv-gtfs.3-tram.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 3 trips.txt: the first trip of each of the 24 routes, rows unchanged. |
| `ptv-gtfs.3-tram.stops.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 3 stops.txt: the first three stops with a stop number (#45 and so on), rows unchanged. |
| `ptv-gtfs.3-tram.places.json` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole on 24 December 2026 | 2026-12-31 | Folder 3 stops.txt: name, latitude and longitude of the stops with a stop number. |
| `tramtracker.stops.json` | `tramtracker-web` | GetStopsByRouteAndDirection.ashx | 2026-12-31 | The numbers and names of the stops of routes 1, 5 and 72, one way each. |
| `tramtracker.next-3001.json` | `tramtracker-web` | none: made up in the shape of a reply | 2026-12-31 | Three rows: a tram with a position, one without, and one with no fleet number. |
| `ptv-gtfs.4-metro-bus.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 4 trips.txt: the first trip of each route in `ptv-gtfs.4-metro-bus.routes.txt`, rows unchanged. |
| `ptv-gtfs.6-regional-bus.routes.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 6 (regional bus) routes.txt: the first 5 of 208 routes. |
| `ptv-gtfs.6-regional-bus.trips.txt` | `ptv-gtfs-schedule` | data.ptv.vic.gov.au/downloads/gtfs.zip, downloaded whole (Last-Modified 2026-12-03 01:15 GMT) | 2026-12-04 | Folder 6 trips.txt: the first trip of each of those routes, rows unchanged. |
| `tv-gtfsr.CONSTRUCTED.json` | `tv-gtfsr-*` | **Constructed, not captured.** No key was held, so no reply was seen | written 2026-12-04 | Vehicle positions and alerts written by hand from the GTFS-realtime reference's documented fields, with real route and trip ids from the files above; tests/vic-transit.test.ts encodes them to protobuf. Its `note` says what was assumed. |
| `sea-state.open-meteo-heads.json` | `sea-state` | marine-api.open-meteo.com at -38.30, 144.62 | 2026-12-04 05:24:18 | 24 hours of hourly values, with the current block. |
| `sea-temp.csv` | `sea-temp` | NOAA CoastWatch ERDDAP blended SST, cells around the Heads | 2026-12-04 05:25:51 | One time step (1 December 12:00 UTC), 196 cells around the Heads and the southern bay. |
| `silo-station-point-86071.near.txt` | `silo-station-point-86071` | SILO station list near 086071 | 2026-12-04 05:24:34 | The 45 stations nearest 086071. No data request (it needs an email address). |
| `tv-gtfsr-tram.vehicle-positions.pb` | `tv-gtfsr-tram` | .../gtfs/realtime/v1/tram/vehicle-positions, with a key | 2026-12-06 13:17:11 | Whole reply: eight trams, a quarter past midnight in Melbourne. Binary protobuf, unchanged. |
| `tv-planned-disruptions-road.json` | `tv-planned-disruptions-road` | .../roads/disruptions/planned/v1/?format=GeoJson, with a key, following NextPageToken | 2026-12-06 13:19:50 to 13:23:25 | 6 of 10,951 features from 22 pages: an Active night closure, a Pending permit already open, two major-projects (MTIA) records, and two Active records for one place and shift. `nextPageDetails` cut to `hasMoreRecords: false` (its token dropped). Compact JSON, otherwise unchanged. |
| `tv-unplanned-disruptions-road.json` | `tv-unplanned-disruptions-road` | .../api/opendata/roads/disruptions/unplanned/v3?page=1&limit=100, with a key (pages 1 to 3) | 2026-12-06 13:17:28 to 13:18:46 | 5 of 283 features: two marked Reopened, an emergency-access track, a closure for an event, a road shut for works. `meta` and `links` are page 1's. Compact JSON, otherwise unchanged. |
| `tv-metro-station-entries.csv` | `tv-metro-station-entries` | Transport Victoria portal CSV (FY24-25) | 2026-12-04 05:19:41 | First rows (BOM kept). |
| `tv-monthly-patronage-by-mode.csv` | `tv-monthly-patronage-by-mode` | Transport Victoria portal CSV | 2026-12-04 05:19:41 | First rows. |
| `tv-traffic-signal-volume.VSDATA_20261110.csv` | `tv-traffic-signal-volume` | Transport Victoria portal monthly ZIP, one day file | 2026-12-04 about 05:23 | First rows of 10 November. |
| `vic-heritage-places.json` | `vic-heritage-places` | api.heritagecouncil.vic.gov.au/v1/places?rpp=2&lga=MELBOURNE | 2026-12-04 05:14:52 | Two places with the facets (note: `lga=` is ignored; use `mun=`). |
| `vic-important-dates.csv` | `vic-important-dates` | data.vic important-dates-october-2026.csv | 2026-12-04 05:14:52 | A few rows. |
| `vic-liquor-licences.csv` | `vic-liquor-licences` | data.vic XLSX of 30 September 2026 | 2026-12-04 05:13:48 | CSV copy of the header row and five company-held rows, values unchanged. |
| `vic-road-crash-data.accident.csv` | `vic-road-crash-data` | Transport Victoria portal, accident.csv | 2026-12-04 about 05:22 | First rows. |
| `vic-road-crash-data.node.csv` | `vic-road-crash-data` | Transport Victoria portal, node.csv | 2026-12-04 about 05:22 | First rows. |
| `vicmap-elevation-dem-10m.z14-y10053-x14789.lerc` | `vicmap-elevation-dem-10m` | Vicmap_10m_DEM ImageServer tile 14/10053/14789 | 2026-12-04 05:18:21 | One whole LERC1 tile over the CBD (binary; decode with LercDecode). |
| `vicmap-localities.geojson` | `vicmap-localities` | Vicmap_Admin FeatureServer layer 11, GeoJSON | 2026-12-04 05:15:21 | Three localities: MELBOURNE, SOUTHBANK, DOCKLANDS. |
| `vicmap-tree-urban.geojson` | `vicmap-tree-urban` | Vicmap_Vegetation_Tree_Urban FeatureServer layer 0 | 2026-12-04 05:35:37 | Three trees. |
| `victraffic-disruptions.changes.json` | `victraffic-disruptions` | the same with baselineId and lastSeenId from the snapshot | 2026-12-04 05:17:43 | 6 of 213 changes; `orgContact` blanked. |
| `victraffic-disruptions.json` | `victraffic-disruptions` | api.traffic.transport.vic.gov.au/disruptions?baselineId=0&lastSeenId=0&cursor=0 | 2026-12-04 05:16:28 | 6 of 2,000 items in the first page (18,398 in all); `orgContact` (phone numbers) blanked to `""`. |
