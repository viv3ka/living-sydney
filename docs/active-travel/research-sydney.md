# Active travel in Sydney: what is measured, and what may be used

Researched on 7 December 2026 for the plan to model movement that is not by car: people walking, running, cycling, riding e-bikes and scooters, and on the water in small craft. Every source below was requested that day, between 07:30 and 08:15 UTC, without a key, an account or a login, from a client that named itself only as a generic research client. The box is the one in `shared/cities/sydney.json`: 150.27°E to 151.40°E, 34.10°S to 33.60°S.

Three rules shape the page. A source is called verified only if a request for it answered that day, and the request is given. The licence is the one the dataset's own page states, in its words. Whatever could not be checked says so.

The candidate registry records were in `docs/active-travel/sydney.records.json`; workstream A moved them into `registry/sydney/` on 7 December 2026 (`docs/active-travel/handoff-groundwork.md`).

## The short version

Sydney measures walking and cycling well in one council and poorly everywhere else, and what the State measures it mostly keeps in dashboards.

- **Open and good.** The City of Sydney's twice-yearly walking counts (120 sites, every hour from 6 am to midnight, a weekday and a weekend day, 2013 to March 2026) and its bicycle counts. Transport for NSW's bicycle network for the whole State. Station entries and exits by month, and Opal taps by station and quarter-hour for eight sample weeks. The Household Travel Survey by council area. The Census by SA2. All CC BY.
- **Open, and a surprise.** The Opal tap files that answered 403 on 3 December open with one header, and the bucket behind them lists itself. It also holds the load of every train, bus, ferry and tram at every stop, two days behind.
- **Measured but closed.** Transport for NSW counts cyclists at 240 sites and walkers at 123, by the hour, refreshed daily. The counts appear only in two Power BI dashboards whose page reserves copyright. Shared e-bike trips go to a State platform that only councils and the State can open.
- **Not measured, or not published.** Live pedestrian counts anywhere in Sydney (the City's four counters stopped in July 2025). Pedestrian demand at traffic signals. Beach attendance. Anything about paddlers, swimmers or dinghies.

The model will therefore have observed walking only inside the City of Sydney and at a few Liverpool cameras, observed cycling at the City's 110 survey junctions and at about fifty counters whose open history ends in 2021, and everywhere else an estimate built from transit taps, the travel survey, the Census, schools, jobs and the network. The labels must say so.

## 1. Counts of people walking

### City of Sydney walking count surveys

The best open pedestrian data in NSW. Twice a year, in March and October, the City counts walkers at about 120 places on one weekday and one weekend day, from 6 am to midnight.

- **Requests.** `https://services1.arcgis.com/cNVyNtjGVZybOQWZ/arcgis/rest/services/Walking_count_surveys/FeatureServer/0/query?where=1%3D1&outFields=*&f=json` (the counts, a table) and `.../WalkingCountSites/FeatureServer/0/query?where=1%3D1&outFields=*&f=geojson` (the places). HTTP 200 for both.
- **What came back.** 5,453 rows over 48 survey waves, from Spring 2013 to Autumn 2026; the newest wave has 125 rows for the weekday and 125 for the weekend. 120 sites, all in the box. The table was last edited on 5 May 2026; the October 2026 count is not yet in it.
- **Fields.** `SiteID, Location, Description, Period (weekday or weekend), Year, Month (Autumn or Spring), TotalCount, Time_0600 … Time_2300`. Sites: `Site_ID, Location, SiteDescription`, a point.
- **Resolution and lag.** Hourly, 18 hours, two days a wave, two waves a year. About two months from count to publication.
- **Licence.** The hub's page gives `CC-BY-4.0`, "Attribution 4.0 International". Data.NSW lists the same datasets as "License Not Specified"; the City's own hub is the dataset's page.
- **Use.** Calibration count and temporal profile. It gives the shape of a weekday and a weekend day at each of 120 streets, and thirteen years of level. It covers one council area; the State's bicycle network names 36 in the box.
- **Trap.** A sibling layer, `Walking_count_sites_summary`, carries the same counts already joined to the points, but its item says "All rights reserved" and that it "may not be copied, harvested, or redistributed". Join the two CC BY layers instead.

### City of Sydney automatic hourly pedestrian counts (ended)

Four counters in the city centre, every hour for five years.

- **Request.** `.../Automatic_Hourly_Pedestrian_Count/FeatureServer/0/query` with statistics grouped by `Location_code`; sites from `.../Automatic_Walking_Count_Sites/FeatureServer/0`. HTTP 200.
- **What came back.** 188,720 hourly rows. Four sites: A001 Bridge Street, A002 Elizabeth Street, A003 Market Street, A004 Park Street. Each runs from 14 February 2020 to 4 July 2025 (13:00 UTC). Mean hourly counts from 300 (Elizabeth) to 1,338 (Park).
- **Fields.** `Location_code, Location_Name, Date, Hour, TotalCount, Day, DayNo, Week, LastWeek, LastYear, Previous4DayTimeAvg, Previous52DayTimeAvg`.
- **Licence.** `CC-BY-4.0` on the hub.
- **Use.** Temporal profile only, and a good one: 47,000 consecutive hours a site show how the centre's footfall bends with the day of the week, the season, rain, holidays and the pandemic. The description says the trial "has now come to an end". Park Street counted about half the true number from 3 July to 11 November 2022.
- **Not a live signal.** Sydney has no equivalent of Melbourne's `com-pedestrian-past-hour`.

### Transport for NSW walking counts (dashboard only)

- **Request.** `https://www.transport.nsw.gov.au/projects/programs/walking-and-cycling-program/walking-and-cycling-counts` (HTTP 200) frames `https://adas.prod.cds.transport.nsw.gov.au/Home/Index/588f5d76-0213-483b-82ed-d454c8f8027c`, a Power BI report. Opened in a browser, it rendered.
- **What it showed** (read off the rendered page). 123 monitored sites; 86,887,173 counts over 362 days (8 December 2025 to 7 December 2026); 1,951 a site a day on average. By council: Waverley 7,405 a site a day, Sydney 4,203, Randwick 2,427, Inner West 837, Willoughby 667, Blacktown 535, Wollongong 503, Parramatta 211, Canada Bay 66. Two hourly profiles, working and non-working days. "Deployed data last updated on 7/12/2026". The last two weeks of the weekly series fall away sharply, so the newest days are incomplete.
- **Access.** None as data. The page fetches an embed token from `/embedinfo/getembedinfo?reportId=…` for each visitor. That token was not used to query Power BI: it is an undocumented channel, and the page says "TfNSW will retain copyright over the above material and information provided."
- **Status.** Restricted. This is the largest body of pedestrian counts in NSW and it is not open. The Open Data Hub's `cycling-count` dataset links to the dashboard under a CC BY label, which does not license what the dashboard page reserves.
- **Whom to ask.** The Open Data program at Transport for NSW (`opendataprogram@transport.nsw.gov.au`, printed in the Opal Tap Data documentation) for hourly counts by site with site coordinates.

### Liverpool City Council: people, bicycle and vehicle counts from cameras

- **Request.** `https://data.liverpool.nsw.gov.au/api/explore/v2.1/catalog/datasets/ncounter/records` with `select`, `group_by` and `where` clauses. HTTP 200. The catalogue (`/api/explore/v2.1/catalog/datasets?limit=100`) lists 21 datasets.
- **What came back.** 532,674 rows. Fourteen CCTV cameras fitted with a counting model (one unnamed), hourly, from January 2023 to 19 September 2024, with one stray hour of zeros on 13 February 2026. Four Wi-Fi device counters, about every ten minutes, to 12 April 2024. In 2023 the cameras logged 13,001,344 in the `new` field, 151,885 bicycles and 13,493,164 vehicles. Each camera row fills one of `new`, `bicycle_counter` or `vehicle_counter`; the people count appears to be `new`, which the dataset does not define for cameras.
- **Fields.** `device_name, dev_id, device_type, datetime, new, current, left, total, left_avg_mins, hist_1…8, vehicle_counter, bicycle_counter, geolocation, year, month, dayofweek, organisation, skip_record_flag`.
- **Licence.** None stated (the licence field is empty, while other datasets on the portal say CC BY). Unlicensed.
- **Use.** If the council states a licence: a calibration count and a temporal profile for a western centre, which nothing else gives. The description warns that a person crossing a camera's view twice is counted twice, and that bicycles and motorbikes are not told apart. Rate limit 5,000 calls a day (`X-RateLimit-Limit`).
- **Whom to ask.** Liverpool City Council, for a licence and for whether the cameras still count.

### Two dead feeds listed on the Open Data Hub

- **Smart Pedestrian Project** (Liverpool, University of Wollongong): `https://pavo.its.uow.edu.au/api/Sensors/GetSensors/visual` does not resolve (NXDOMAIN). Unavailable. Liverpool's own portal, above, carries what survives.
- **Smart Cities Macquarie Park** (Macquarie University, City of Ryde; monthly CSVs December 2018 to June 2020): `http://smartcity-api.science.mq.edu.au/static/downloads/June2020.csv` timed out after 25 s, as did the site root. Unavailable.

### Looked for and not found

No open pedestrian counts from Parramatta (its 2017 pedestrian strategy proposed permanent counters; no data found), Randwick, Northern Beaches, Sydney Olympic Park, Barangaroo, Darling Harbour, Centennial Parklands or the national parks. Search of Data.NSW (`package_search` for "pedestrian count", "people counter", "visitor count park") returned only the City of Sydney, Liverpool and Macquarie Park entries above. Guessed council hub addresses were not real sites and are not reported. Precinct totals exist only as annual figures (section 5).

## 2. Counts of people cycling

### City of Sydney bicycle counts (in the registry)

`city-of-sydney-bicycle-counts` stands as recorded: 2,838 rows, 110 sites, the six peak hours, newest March 2026, `CC-BY-4.0` on the hub. Re-requested today: HTTP 200, last edited 11 May 2026.

### Transport for NSW cycling counts (dashboard only)

- **Request.** `https://adas.prod.cds.transport.nsw.gov.au/Home/Index/e7d70973-10d2-4ec5-819d-82f7ef5c4899`, rendered in a browser.
- **What it showed** (read off the rendered page). 240 monitored sites; 27,816,640 counts over 362 days; 320 a site a day. By council: Randwick 704, Sydney 656, Waverley 394, Ryde 373, Northern Beaches 304, Inner West 263, Sutherland 219, North Sydney 164, Willoughby 156. Hourly profiles for working and non-working days, the first with two commuting peaks. Updated 7 December 2026.
- **Status.** Restricted, for the same reasons as the walking dashboard. Ask the same people.

### Transport for NSW historic cycle counters (open)

What the State did publish, before the dashboards.

- **Requests.** From `https://opendata.transport.nsw.gov.au/data/api/3/action/package_show?id=cycling-count` and `…id=sydney-region-pop-cycleway`: `cyclecounters-oct-2019.csv` (HTTP 200, 7 kB), `cycleway-counts_01jan18_11sept20.xlsx` (200, 2.3 MB), `cycleways-counts_20200703_20211010.xlsx` (200, 142 kB), `nsw_cycleway_counter_locations-october-2021.kmz` (200, 5 kB).
- **What came back.** (a) 26 permanent counters, all in the box, with coordinates, average daily counts by year 2007 to 2019 and by month October 2018 to September 2019; 19 marked active. Sydney Harbour Bridge averaged 1,464 a day in 2019, Anzac Bridge 1,090. (b) Daily counts at 31 stations from 1 January 2018 to 11 September 2020, split by direction, and by cyclist and pedestrian where the counter tells them apart. (c) Daily counts in 26 columns of sites from 11 July 2020 to 11 October 2021, the pop-up cycleways and a dozen permanent paths (Bay Run, Cooks River, Greenway, Bondi cycleways), with a sheet of weather and events.
- **Resolution and lag.** Daily, not hourly. Ends October 2021.
- **Licence.** The dataset pages give "Creative Commons Attribution" (CKAN id `cc-by`).
- **Use.** Calibration count for cycling across the middle ring, where the City's surveys do not reach, and for walkers on a few shared paths. Too old for level without a growth factor; sound for the ranking of sites and for weekday against weekend.

### Bike shed access events

- **Request.** `https://opendata.transport.nsw.gov.au/data/dataset/8b968287-82d2-4064-9964-15165e4f245a/resource/a7a8afce-3d74-435e-b329-8997c9a31192/download/all-sheds-access-report-jan-to-july-26.xlsx`. HTTP 200, 4.0 MB.
- **What came back.** 133,955 door events at 44 station bike sheds, 1 January to 31 July 2026, each with the shed and a time to the second: 114,720 entries granted, 11,494 refused. Entries peak between 7 and 9 am (27,118) and between 5 and 7 pm (24,380). Earlier years are separate files (2020 to January 2021, 2023, 2024, 2025).
- **Fields.** `Source` (the shed), `Local Time`, `AM/PM`, `Category`.
- **Licence.** "Creative Commons Attribution". Updated quarterly.
- **Use.** Temporal profile for cycling to stations, observed, at 44 named places; a small calibration count for bike-and-ride.

### Looked for and not found

- **Eco-Counter public pages.** No public page for a Sydney counter was found; none is reported.
- **Bicycle Network Super Tuesday and Super Sunday.** The point dataset on data.gov.au (`package_show?id=1eeb2fbe-87f4-4840-acc9-8ea97742cfec`, HTTP 200) is `CC-BY-NC-4.0` and lists only Victorian and Northern Territory councils. Rejected on both grounds.
- **Traffic Volume Counts.** The station list (`road_traffic_counts_station_reference.csv`, HTTP 200, 1,783 stations) holds tube, loop and TIRTL vehicle counters only; no station is a path or cycleway. It does not count bicycles.
- **Harbour Bridge.** Transport for NSW's page gives "1.3 million pedestrians and 400,000 bicyclists annually" (HTTP 200). On the Hub's forum in July 2021 a reply written for the Hub told someone asking for hourly bridge counts that it held no pedestrian count data.

## 3. Networks

| Source | Verified request (all HTTP 200) | In the box | Newest | Licence as stated |
|---|---|---|---|---|
| **TfNSW bicycle network** | `…/dataset/14f72d42-…/download/existing_bicycle_network.zip` (12.9 MB shapefile, NSW Lambert GDA2020) | 31,738 of 55,222 segments in 36 council areas: 2,462 km shared path, 1,355 km mixed traffic, 133 km quietway, 79 km bicycle path, 70 km bicycle lane, 14 km separated path | edited 25 Nov 2026; file dated 30 Nov | "Creative Commons Attribution" |
| **OpenStreetMap** (already baked) | Overpass count query over the box | 156,608 footways, 16,429 paths, 18,900 cycleways, 10,081 flights of steps, 1,449 pedestrian streets, 75,665 crossing nodes, 12,614 signal nodes, 12,506 ways with a `sidewalk` tag, 3,012 bicycle parking, 2,527 drinking water, 310 beaches | 7 Dec 2026 | "made available under ODbL" |
| **City of Sydney separated cycleways** | `…/Separated_cycleway_network/FeatureServer/0` | 121 lines: role, facility type, street, side, year completed | 16 Jun 2026 | `CC-BY-4.0` |
| **City of Sydney cycling map** | `…/Bicycle_Wayfinding/FeatureServer/1` | 1,806 lines by route type | 16 Jun 2026 | `CC-BY-4.0` |
| **NSW Transport Theme, road segments** | `https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Transport_Theme/FeatureServer/5/query` with `classsubtype=6` | 22,745 pathway segments; 238 segments on stairs | not read | The item's licence field holds only links named "Terms of Service" and "Copyright"; the second leads to the NSW Government website's CC BY 4.0 notice. Not stated on the dataset itself |
| **NPWS track sections** | `https://datasets.seed.nsw.gov.au/…/infrastructure_npws_tracksection.zip` (9.9 MB) | 1,168 of 7,011 sections: 764 walking tracks, 272 footpaths, 65 walking routes, each with its track class (1 all access to 6 unmarked) and length | 13 Aug 2026 | "Creative Commons Attribution" (Data.NSW) |
| **Traffic lights** | `…/traffic-lights-location-data-june-2026.xlsx` | 3,464 of 4,575 sites; 337 are of type `Pedestrian` (presumably signalled crossings away from junctions; the file does not say) | June 2026 | "Creative Commons Attribution" |
| **Waverley streets** | `…/footpathdata_5.zip` and siblings on the Open Data Hub | 4,081 footpath segments with width, plus crossings, stairs, kerb ramps, seats, bike stands | May 2021 | "Creative Commons Attribution" |
| **City of Sydney stairs, lifts, routes, bubblers** | `…/Stairs`, `/Lifts`, `/Navability_routes`, `/Drinking_fountains` FeatureServers | 523 stairs with step counts; 66 lifts and escalators; 483 wheelchair route segments graded by effort; 273 drinking fountains | 2021 to 2024 | `CC-BY-4.0` |
| **Bicycle parking** | City: `…/Bicycle_parking/FeatureServer/0`; TfNSW: `…/bike_lockers_sheds.geojson` | City 1,761 racks; TfNSW 147 of 177 sheds and locker sites, with capacity | 5 Dec 2026; Aug 2026 | `CC-BY-4.0`; "Creative Commons Attribution" |
| **Station entrances and pathways** | `…/stationentrances2020_v4.csv`; `…/pathways_0.txt` | 807 of 1,074 entrances at 351 stations; 3,151 GTFS pathways (stairs, lifts, escalators, gates) with traversal times, for selected stations | 2020; undated | "Creative Commons Attribution" |

Addresses in the table are shortened; each full request is in the JSON records.

How they feed the model. OpenStreetMap stays the walking graph: nothing official maps footpaths across the box. The TfNSW bicycle network is the cycling graph's authority: it says which roads are mixed traffic, which carry a lane, where a shared path crosses at signals, a zebra or a refuge (4,184 crossing segments carry an `infra` type), and it is refreshed monthly. Stairs, lifts and track classes set speeds and who can pass.

**Signals and pedestrian demand.** The Open Data Hub has no SCATS data. `package_search` for "SCATS", "push button" and "signal phase" each returned nothing. Pedestrian phases and button presses are not published. Signal positions are.

The Cycleway Finder itself was not requested. The bicycle network above is the State's published cycle network, and the Hub lists no other feed of it.

## 4. Transit as a source of people on foot

Every public transport trip begins and ends on foot. This group is the model's best estimate of walking outside the City of Sydney.

### Opal Tap Data: hourly taps by centre (a correction to the registry)

The registry holds this as restricted after a 403. It is open.

- **Request.** `curl -H "Referer: https://opendata.transport.nsw.gov.au/" https://opendata-tpa.transport.nsw.gov.au/Opal_Patronage/2026-12/Opal_Patronage_20261205.txt`. HTTP 200, 29 kB. Without the header: 403. No key. The user agent does not matter.
- **Finding the files.** The bucket lists itself: `https://opendata-tpa.transport.nsw.gov.au/?list-type=2&prefix=Opal_Patronage/2026-12/` returns S3 XML with every key, size and modification time. Files are `Opal_Patronage/YYYY-MM/Opal_Patronage_YYYYMMDD.txt`, from January 2020.
- **What came back.** 684 rows for Saturday 5 December 2026, pipe-separated: `trip_origin_date|mode_name|ti_region|tap_hour|Tap_Ons|Tap_Offs`. Four modes. Ten regions: All NSW, Sydney CBD, Parramatta, Chatswood, Macquarie Park, North Sydney, Strathfield, Newcastle, Wollongong, Other. Values rounded to the nearest 100, with `<100` for small ones. Trains in the Sydney CBD that day: 19,800 tap-offs in the hour from 11 am, 19,300 tap-ons in the hour from 10 pm.
- **Lag, observed.** The documentation says the last two days refresh every 15 minutes. They did not today. At 07:55 UTC on 7 December (6:55 pm in Sydney) the newest file was for 5 December, written at 21:06 UTC on the 6th, and nothing had changed in twenty minutes. Each file is rewritten once more four days later, at 23:04 UTC. Treat it as two days behind.
- **Licence.** "Creative Commons Attribution".
- **Use.** The nearest thing to a live signal of people in six centres, and an observed temporal profile by hour, mode and centre for every day since 2020. It can drive a "the city is busier than usual" correction on the day before yesterday's evidence, not on today's.

### Opal assignment models: the load of every service at every stop

Found in the same bucket. Four daily files give each service's passenger load at each stop.

- **Requests.** Listing `…/?list-type=2&prefix=ROAM/2026-12/` (and `BOAM`, `FOAM`, `LOAM`): HTTP 200. `FOAM_20261204.txt` (1.6 MB) and `LOAM_20261205.txt` (6.5 MB) downloaded whole; the first 60 kB of `ROAM_20261204.txt` (350 MB) and `BOAM_20261204.txt` (404 MB) by range request, HTTP 206. All need the Referer header.
- **What came back.** One row for a service at a stop: scheduled and actual arrival and departure, capacity, and `OCCUPANCY_RANGE`, the number aboard in bands of twenty (`0-20`, `21-40`, …), which the bus documentation says "is based on arrivals at the stop". Ferries: 6,917 rows, 40 wharves, 12 routes, with wharf coordinates and vessel names. Light rail: 33,460 rows, 64 stops. Buses carry stop id, coordinates and suburb. Trains carry station, line, set type and card type.
- **Lag.** Two days: the files for 4 December were written on 6 December at 08:01 UTC; light rail for 5 December on the 7th at 07:00. History from July 2019 (rail), November 2019 (ferry), January 2020 (bus), May 2021 (light rail).
- **Licence.** "Creative Commons Attribution".
- **Use.** A generator, estimated: the fall in load across a stop bounds the people who got off there, to within a band of twenty. It is also the observed timetable of where vehicles actually stopped. It does not give boardings or alightings directly. The rail and bus files are far too large to read live; a nightly job would reduce them to stop-by-hour tables.

### Station entries and exits

- **Monthly** (`tfnsw-station-entries-exits`, in the registry). Re-requested: HTTP 200, 18,744 rows, 383 stations and stops, newest October 2026, updated 15 November. It covers train, metro and light rail stops (3,188 light rail rows). Counts under 50 are withheld.
- **Typical day, by time band.** `…/train-station-entries-and-exits-version-2.2.xlsx`: HTTP 200, 2,330 rows. Entries and exits at each station in four bands (6 to 10 am, 10 am to 3 pm, 3 to 7 pm, 7 pm to 6 am) and over 24 hours, for 2016 to 2023 without 2021. Marked no longer updated. "Creative Commons Attribution".

### Opal tap on and tap off by place and quarter-hour (sample weeks)

- **Requests.** `…/dataset/f3ea9e21-…/download/location_16nov.csv` (HTTP 200, 380 kB), `time_24feb.csv` (200), and the head of `time-loc_16nov.csv` (206).
- **What came back.** For four weeks of 2020 (24 February, 23 March, 24 August, 16 November) and four of 2016: taps on and off by day and place; by day and quarter-hour; and by day, quarter-hour and place. Places are 264 stations, 37 wharves, 48 light rail stops, and for buses 402 postcodes or named city stops. Wednesday 18 November 2020: 53,554 tap-ons at Town Hall, 6,323 at Circular Quay wharf. The 2020 release adds origin and destination by travel zone.
- **Licence.** "Creative Commons Attribution", and the page adds that the data is "subject to specific terms and conditions". The linked terms file now answers 404, so those terms could not be read. Treat as CC BY with an open question.
- **Use.** The temporal profile of every station, wharf and stop at 15 minutes, observed, though from 2016 and 2020. Only the February 2020 week predates the pandemic. Scaled by the current monthly entries and exits it gives an estimate of people leaving each station in each quarter-hour today.

### Ferry, light rail and bus totals

`opal-trips-ferry` (`ferry.csv`, HTTP 200, 12,847 rows, monthly by line and card type from July 2016, updated 15 November 2026), with the same for light rail by line, train by line and bus by contract region. No monthly figure exists by wharf or by bus stop. "Creative Commons Attribution".

### Occupancy in the realtime feeds

Not verified live: the feeds need the key, which was not used for this research. The published extension (`gtfs-realtime_1007_extension.proto`, HTTP 200) defines `occupancy_status` on a vehicle position, the same for each carriage of a train, and a predicted carriage occupancy on trip updates. The app's `server/src/adapters/transit/_tfnsw.ts` already reads the vehicle field. Which feeds fill it is for a keyed test.

## 5. Demand generators and surveys

### Household Travel Survey

- **Requests.** `…/data-by-lga-2020_21-to-2024_25.xlsx`, `…/data-by-sa3-…xlsx`, `…/data-by-region-…xlsx`. HTTP 200 each.
- **What came back.** Trips on an average weekday by where people live. 45 council areas for 2021/22 to 2024/25; 58 SA3s for 2022/23 to 2024/25. Modes: vehicle driver, vehicle passenger, public transport, walk only, walk linked, other. For each: trips, share, total distance, mean distance and mean time. A second sheet by purpose. Greater Sydney, 2024/25: 3,616,000 walk-only trips a weekday, averaging 0.8 km and 12.7 minutes, and 3,071,000 walks to or from another mode, averaging 0.6 km.
- **What is missing.** Cycling is inside "Other" (355,000 trips, with everything else). No time of day. No weekend. No destination. Estimates with a relative standard error over 25% are starred.
- **Licence.** "Creative Commons Attribution". Revised February 2026.
- **Use.** The total the model must reproduce: walks a weekday for each council area, and how long they are.

### Census 2021, method of travel to work

- **Request.** `https://data.api.abs.gov.au/rest/data/ABS,C21_G62_SA2/232+10+_T.3..SA2.1?dimensionAtObservation=AllDimensions` with `Accept: text/csv`. HTTP 200, no key.
- **What came back.** 644 NSW SA2s, each with people who walked only, cycled, and all employed. Greater Sydney: 56,206 walked only and 8,990 cycled. The same table exists by suburb (`C21_G62_SAL`), council area and postcode. SA1 is not in the API (404) but is in the DataPack `2021_GCP_SA1_for_NSW_short-header.zip` (HEAD 200, 125 MB, not downloaded). Counts by place of work by SA2 are in `2021_WPP_SA2_for_NSW_short-header.zip` (HEAD 200, 10 MB).
- **Not verified.** Origin to destination by mode, and anything by destination zone, need TableBuilder, which opens on a login page (`https://tablebuilder.abs.gov.au/`, HTTP 200). The TfNSW journey-to-work tables stop at 2016 and its page asks users to delete the 2016 travel-zone release.
- **Caveat, from general knowledge and not from a request today.** The Census was taken on 10 August 2021, when Greater Sydney was locked down. Its commuting counts are low and unlike a normal day. The 2016 tables (`ABS_C16_G59_SA`) are in the same API.
- **Licence.** The ABS site says its material is "provided under a Creative Commons Attribution 4.0 International licence".
- **Use.** Where walkers and riders to work live, as shares between small areas rather than as levels.

### Schools

- **Government schools.** `https://data.nsw.gov.au/data/dataset/78c10ea3-…/download/master_dataset.csv`: HTTP 200, 2,210 schools, 911 in the box with 454,186 full-time-equivalent enrolments, coordinates, level, and whether the school opens late. Extracted 2 October 2026, monthly. The page says the Department's data "is licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence" and excludes the ACARA items in the file (ICSEA), which fall under the My School terms. Use the enrolments and positions; leave ICSEA.
- **All schools, including Catholic and independent.** ACARA's School Profile 2025 (HEAD 200, 2.1 MB) is offered "under the My School terms of use", which forbid commercial reproduction without permission. Restricted.
- **Positions of all schools, campuses and hospitals.** Spatial Services' `NSW_FOI_Education_Facilities` and `NSW_FOI_Health_Facilities` FeatureServers: 943 primary schools, 132 combined, 366 high schools, 42 TAFE sites, 37 university points and 152 hospitals in the box. Same licence gap as the Transport Theme. The older `NSW_POI` service now answers "Token Required".

### Jobs and floor space

City of Sydney, Floor Space and Employment Survey 2022: `…/FES2022_Block_Data/FeatureServer/0`, HTTP 200, 1,116 city blocks with full-time and part-time jobs, businesses and internal floor area. `CC-BY-4.0`. Only this council has it. A generator for lunchtime and commuting walks in the centre.

### Parks and precincts: annual totals only

- **National parks.** The NPWS visitation survey for 2024-25 (PDF, HTTP 200, 2.2 MB) estimates visits by park from a telephone survey of 17,072 people: Blue Mountains 7,828,608; Royal 4,907,255; Ku-ring-gai Chase 4,302,126; Lane Cove 2,399,260; Sydney Harbour 2,208,696; Kamay Botany Bay 1,405,052; Garigal 1,388,905; Georges River 963,684. It gives seasons by branch and says most walks last one to four hours. The report states only "© 2026 State of NSW and Department of Climate Change, Energy, the Environment and Water"; no licence. No track counter data is published.
- **Cultural institutions.** `annual-visitation-dciths-cultural-institutions.xlsx` (HTTP 200): yearly visits to six institutions to 2024-25, among them the Art Gallery (2,369,750) and the Australian Museum (1,022,034). "Creative Commons Attribution". Its notes give the Opera House grounds as 10 million a year.
- **Sydney Olympic Park.** A ministerial release of 2 October 2026 (HTTP 200) gives 12.3 million visitors in 2025-26. No dataset.
- **Darling Harbour, The Rocks, Barangaroo, Centennial Parklands.** Figures appear in annual reviews and press reports. Not verified, and no counter data found.

### Events

- **Live Traffic major events** (already read by `server/src/adapters/roads/livetraffic.ts`). `https://www.livetraffic.com/traffic/hazards/majorevent.json`: HTTP 200, 52 events, 42 in the box, each with start, end, roads closed and periods. On the day: concerts at Circular Quay and Olympic Park, New Year's Eve closures. Its `rights` block names Transport for NSW and links the CC BY hazards dataset. A live signal for crowds and for streets given over to people.
- **parkrun.** `https://images.parkrun.com/events.json`: HTTP 200, 3,032 events worldwide, 37 in the box, name and point only. No licence is stated on the file and parkrun's terms were not read. Unlicensed. Every Saturday at 8 am is public knowledge; attendance is on each event's results pages, which were not requested.
- **School terms and public holidays.** `school-and-public-holidays` on the Hub: the CSV ends in 2023 and the school-day file is marked not to be used. Take dates from the Department of Education instead (not requested).

## 6. Micromobility

- **No public feed of shared bikes.** `https://data.lime.bike/api/partners/v2/gbfs/sydney/gbfs.json` answered 404 (as did `v1` and `melbourne`), while `…/brussels/gbfs.json` answered 200. MobilityData's `systems.csv` (HTTP 200, 1,287 systems) has no row with country code AU. HelloRide and Ario appear in no catalogue; no endpoint of theirs was requested.
- **The State now collects the data and keeps it.** Since 14 August 2026 shared e-bike operators need State approval and must report under the NSW Micromobility Data Implementation Specification (PDF, HTTP 200, 824 kB). It adopts the Mobility Data Specification 2.0.2, with telemetry no more than five minutes old, sent to the Shared Mobility Management Platform. The platform's page says Transport for NSW, councils and land managers use it. The specification does not mention GBFS, and nothing public comes out. Restricted.
- **Whom to ask.** Transport for NSW's sharing schemes team for aggregated trips by area and hour; the City of Sydney, which answers for most of the fleet's streets.
- **Parking bays.** `city-of-sydney-bike-share-parking` stands (370 bays).
- **Bike Share Patronage** on the Hub is Bykko in Newcastle, monthly from May 2018 to January 2023. Outside the box and ended.
- **E-scooter trials.** No trip data published. Council pages report totals (Wollongong, outside the box). Kogarah's trial has ended; no figures found. Not verified beyond search results.

## 7. Crowdsourced and commercial

- **RiderLog, 2010 to 2013 (open).** `https://citydata.ada.unsw.edu.au/api/3/action/package_show?id=greatersydney_nsw_riderlog_2010to2013` (HTTP 200) and its shapefile (HTTP 200, 17 MB, unpacking to 844 MB). 454,819 points, 428,773 in the box, tracing 14,313 rides by 1,164 riders. Each point is the centre of a 500 m cell and repeats the ride's attributes: purpose (transport or recreation), distance, duration, speeds, start year, month, weekday, hour and minute, rider's age and sex. CKAN gives "Creative Commons Attribution"; cite Leao and Pettit (2017). The address on the TfNSW page (`citydata.be.unsw.edu.au`) serves an expired certificate and redirects here; the GeoServer behind it answered 502. Use: a route-choice prior for riders, which roads and paths they favoured, at 500 m. Old, volunteer, and mostly keen commuters.
- **OpenStreetMap GPS traces.** `https://api.openstreetmap.org/api/0.6/trackpoints?bbox=151.20,-33.87,151.22,-33.855&page=0`: HTTP 200, 5,000 points a page, timestamps from 2019 to January 2026. The first trace was the Manly ferry. Mode is not recorded, and neither the API nor the wiki's Planet.gpx page states a licence for traces. Licence unclear; not usable as a count in any case.
- **Strava Metro.** Free, but its terms admit only "organizations that plan, own, or maintain active transportation" infrastructure, and say a partner "shall not publicly distribute any Strava Data". Restricted: the project cannot be a partner and a partner could not hand the data on.
- **Strava global heatmap.** Strava's terms say "The Services are for your personal use only" and forbid automated collection. Rejected.
- **AllTrails, Komoot.** AllTrails' terms forbid scraping and commercial use without written consent; Komoot's allow export only through its own function. Rejected. Bike Citizens was not checked.
- **Phone-derived movement (DSpark, Near).** Commercial products. Not tested; no open tier found. `https://dspark.com.au/` now redirects to a page at ncs.co, which refused this client (403).

## 8. Crashes as a sign of exposure

`nsw-crash-data` is in the registry. Added today: the traffic-unit table (`nsw_road_crash_data_2021-2025_traffic_unit.xlsx`, HTTP 200, 6.6 MB) has 173,190 units in crashes across NSW from 2021 to 2025, of which 5,290 are pedestrians and 3,961 pedal cycles, each joined by `Crash ID` to the crash table. The crash table (23 MB, not downloaded) carries latitude, longitude and a two-hour time slot, by the data manual. "Creative Commons Attribution". Updated yearly.

Use with care. A crash map shows where walkers and riders meet danger, which is partly where they are many and partly where the road is bad. It can check that the model puts people where crashes say they are; it cannot calibrate a volume.

## 9. Water and beach

Very little is measured, and less is open.

- **Beachsafe (Surf Life Saving Australia).** `https://beachsafe.org.au/api/v4/map/beaches?neCoords[]=-33.85&neCoords[]=151.30&swCoords[]=-33.93&swCoords[]=151.24`: HTTP 200, 38 beaches and rock platforms between Coogee and Vaucluse, each with patrol status (Bondi, Bronte, Tamarama and Clovelly open, 6 or 7 am to 7 pm), water temperature and weather. An `attendance` field exists and was empty for every beach. The whole box returned exactly 100, which looks like a cap. Undocumented. The linked terms say visitors "must not copy, reproduce, modify, distribute" site content without written consent. Restricted.
- **Beach attendance.** No dataset found from Waverley, Randwick, Northern Beaches or Sutherland. Surf Life Saving NSW reports attendance by branch in annual reports, by search result only; not verified.
- **Beachwatch** (`beachwatch-nsw`, in the registry) gives the 95 swimming sites in the box and a pollution forecast, which is a reason not to swim, not a count of swimmers.
- **Boat ramps and public wharves.** `boating_ramps.geojson` (HTTP 200): 70 of 701 ramps in the box, with lanes and trailer spaces. `maritime_public_wharf.geojson` (HTTP 200): 149 of 269. "Creative Commons Attribution". Launch points for small craft.
- **Boat registrations and licences.** `trp-rm-15-…20261202.xlsx` (HTTP 200): by postcode, monthly. Powered boats, so a weak proxy for paddlers.
- **Marine notices** (`tfnsw-marine-notices`, in the registry) announce regattas, swims and exclusion zones. This is the only structured signal of events on the water. Not re-requested today.
- **Maritime web cameras.** 23 in NSW, none in the box.
- **Rowing, dinghy racing, ocean swims.** Club and event calendars only. None requested; no feed known.
- **Pools.** City of Sydney lists its six aquatic centres (`…/SwimmingPools/FeatureServer/0`, `CC-BY-4.0`); no attendance.

Paddlers, swimmers and surfers will be simulated from place, season, hour, weather and water temperature, and labelled so. Patrol hours, if Surf Life Saving agrees, would at least say when a beach is flagged.

## The ten most valuable sources

1. **City of Sydney walking count surveys.** The only open, current, hourly counts of walkers at many places. Calibration and profile. CC BY.
2. **Station entries and exits, monthly, with the 15-minute Opal tap samples.** Level from one, shape from the other, at every station, wharf and tram stop. The best generator of walkers across the whole box. CC BY.
3. **Opal Tap Data.** Hourly taps in six centres, two days behind, every day since 2020. The nearest thing to a live pulse. CC BY.
4. **TfNSW bicycle network, over OpenStreetMap.** The graph. CC BY and ODbL.
5. **Household Travel Survey by council area and SA3.** The totals to reproduce: walk-only and walk-linked trips, their length and time. CC BY.
6. **City of Sydney bicycle counts with TfNSW's historic daily cycle counters.** Cycling calibration inside and beyond the City. CC BY.
7. **City of Sydney automatic hourly pedestrian counts, 2020 to 2025.** Five unbroken years of hours: the response to weekday, season and weather. CC BY.
8. **Opal assignment models.** Loads at every stop for every service, two days behind. Heavy, coarse and unique. CC BY.
9. **Generators: government schools with enrolments, the Census by SA2, City of Sydney jobs by block.** CC BY.
10. **RiderLog and the bike shed events.** Where riders chose to ride, and when they reach stations. CC BY.

Just outside: NPWS tracks and park visits for bushwalkers; crash units as a check; Live Traffic major events as a live crowd signal already in the app.

## What is closed, and whom to ask

| What | Who holds it | What to ask for |
|---|---|---|
| Hourly counts at 123 walking and 240 cycling sites | Transport for NSW, Active Transport and the Open Data program (`opendataprogram@transport.nsw.gov.au`; the Hub's forum) | The site list with coordinates and hourly counts as a file or API under the Hub's CC BY |
| Shared e-bike trips and parked bikes | Transport for NSW's sharing schemes team; councils with access to the platform | Trips by area and hour, aggregated; or a public GBFS as a condition of approval |
| Pedestrian phases and button presses at signals | Transport for NSW (SCATS) | Pedestrian calls by site and hour |
| Liverpool's camera counts | Liverpool City Council | A stated licence; whether counting continues |
| A new City counter programme | City of Sydney | Whether automatic counters will return; permission for the "summary" layers |
| Beach attendance and patrol data | Waverley, Randwick, Northern Beaches and Sutherland councils; Surf Life Saving NSW | Daily attendance by beach; written consent to show patrol status |
| Park and precinct counters | Greater Sydney Parklands, Sydney Olympic Park Authority, Placemaking NSW, NPWS | Counter data by gate or track |
| Origin to destination by mode and small area | ABS TableBuilder (account) | A table by SA2 or destination zone |
| Non-government school enrolments | ACARA | Permission beyond the My School terms |
| Terms for the Opal tap samples | Transport for NSW | The terms file the page links, which is gone |
| Strava Metro | Strava; only infrastructure owners qualify | Nothing the project can receive directly |

## Surprises

1. **The Opal bucket is open and lists itself.** One Referer header turns 403 into 200, and a plain listing request shows every file. The same bucket holds the load of every service at every stop.
2. **"Every 15 minutes" was two days.** Opal Tap Data had nothing for the last two days when asked on a Monday evening.
3. **The State counts at 363 places and publishes none of it as data.** The open cycling dataset stops in 2021; the dashboards run to today.
4. **Sydney's only automatic pedestrian counters were switched off in July 2025.** Melbourne has 99 reporting.
5. **One ArcGIS account, two licences.** The City's walking counts are CC BY in one layer and all rights reserved in the layer beside it. Data.NSW calls every City of Sydney dataset "License Not Specified".
6. **Liverpool counted 13 million people by camera in 2023 and published it by the hour without a licence.** Both older feeds the Hub lists for such counts are dead.
7. **Bike sheds publish each door opening to the second.**
8. **The travel survey hides the bicycle** inside "Other", and has no hour of day.
9. **Shared bikes went from unregulated to regulated in August 2026, and from no data to closed data.** The specification is MDS, not GBFS.
10. **Nothing counts people on the water.** Beachsafe carries an attendance field with nothing in it.

## Corrections to records already in the registry

- `tfnsw-opal-tap-data`: change from restricted to verified. Give the Referer header, the listing request, the file pattern, the pipe separator, the rounding and the observed two-day lag. A replacement record is in the JSON.
- `tfnsw-station-entries-exits`: it covers light rail stops as well as stations; the typical-day workbook has four time bands.
- `nsw-crash-data`: the traffic-unit table is 6.6 MB and identifies pedestrians and pedal cycles.
- `city-of-sydney-bike-share-parking`: Lime's 404 and the empty catalogue were confirmed again; add the August 2026 regulation.
- `tfnsw-traffic-volume-counts`: it has no bicycle or path stations.
- `city-of-sydney-bicycle-counts`: stands. The automatic pedestrian counts it mentions hold data to 4 July 2025.
