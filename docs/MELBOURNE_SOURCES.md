# Melbourne data sources

Researched on 4 December 2026, for Living Melbourne (workstream B of `docs/MELBOURNE_PLAN.md`). Every source Sydney runs, waits for a key for, or bakes into the city was matched against what Victoria and the City of Melbourne publish, along with the Sydney candidates that have a state-specific counterpart. Each Melbourne candidate was requested that day with Melbourne's parameters (the box -38.16 to -37.58, 144.60 to 145.40) by a plain client with a generic name (`open-data-client/1.0`): no keys, no accounts, no logins, no browser identities, no contact details, and no way round a bot wall. Where a site refused such a client, the source is recorded as unavailable, not worked around.

The records are in `registry/melbourne/<domain>.json`, in the registry's own shape plus `replaces` (the Sydney ids a record stands in for), `match` (same-source, equivalent, partial or new) and `adapterWork`. The statuses mean:

- `verified`: the endpoint answered with the data described, on 4 December 2026;
- `needs-key`: the endpoint exists (most answered 401 and named the key they want) and the documentation was read, but no key was used;
- `restricted`: the data is there but the provider's terms forbid what Living Melbourne would do with it; the clause is quoted in `license`;
- `unavailable`: nothing usable answered, or the site blocks a plain client;
- `rejected`: it answers, but is stale, too large, or not worth an adapter.

No record says `integrated`: nothing has been built. `registry/melbourne/_gaps.json` lists the Sydney sources with no Melbourne counterpart and why. The tables below mark each claim **live** (a request on 4 December returned it) or **docs** (taken from documentation or terms without a data request; each such `tested.result` begins "Documentation only" or "Not requested"). Trimmed real replies for every source an adapter will be built on are in `tests/fixtures/melbourne/`, with capture times in its `README.md`. `docs/MELBOURNE_KEYS.md` lists the keys and permissions a person must get.

## Where things stand

163 Melbourne records: 89 verified, 28 needs-key, 20 restricted, 14 unavailable, 12 rejected. 136 were checked by a request on 4 December, 27 from documentation or terms alone. 60 are the same service as Sydney's with Melbourne's settings, 23 are new for Melbourne, and the rest stand in for a Sydney source. 7 Sydney sources have no Melbourne counterpart (`_gaps.json`).

| Domain | verified | needs-key | restricted | unavailable | rejected | All |
|---|---|---|---|---|---|---|
| transit | 4 | 7 |  | 1 | 1 | 13 |
| roads | 7 | 10 |  |  |  | 17 |
| civic | 12 |  |  | 7 | 1 | 20 |
| env | 19 | 4 | 11 | 2 | 1 | 37 |
| sea | 2 | 1 |  |  | 1 | 4 |
| air | 2 |  | 2 |  |  | 4 |
| science | 21 | 2 |  |  | 1 | 24 |
| culture | 7 | 3 | 6 | 3 | 1 | 20 |
| city | 15 | 1 | 1 | 1 | 6 | 24 |
| **all** | **89** | **28** | **20** | **14** | **12** | **163** |

The national and global sources carry over: the aircraft feeds, satellites, space weather, iNaturalist, RIPE Atlas, OSM and Wikipedia edits, Open-Meteo, AEMO and the Bureau's open products need only Melbourne's settings. The state-specific half divides more sharply than it did for Sydney. Victoria publishes its emergencies, its air and its beaches more openly than New South Wales, through files and website feeds that need no key; but its transit, road and environment APIs all sit behind free keys, its water and electricity companies forbid reuse, and many of its websites refuse a plain client outright. The City of Melbourne's open data portal, with live sensors on its own streets, has no counterpart in Sydney.

### Transit and roads

Transport Victoria's open data portal (`opendata.transport.vic.gov.au`, CKAN, 40 datasets, CC BY 4.0) carries every live feed behind one free key, sent as the header `KeyId`. The gateway says so itself in every 401: `www-authenticate: ApiKey … "Failed to find key field: KeyId"`. Many of the portal's OpenAPI files still name `Ocp-Apim-Subscription-Key`, a leftover from the Data Exchange Platform that closed on 30 September 2025; ignore them. GTFS-realtime vehicle positions and trip updates exist for metro trains, trams, buses (metropolitan and regional, since October 2025) and V/Line trains, at about 24 calls a minute per mode. Service alerts are documented only for metro trains and trams; the bus and V/Line alert paths answer 401, so they exist, but nothing describes them. There is no ferry feed. The PTV Timetable API fills the gaps (departures, and disruptions for buses and coaches), but its key comes by email and every request must be signed with HMAC-SHA1.

The static timetable needs no key: `data.ptv.vic.gov.au/downloads/gtfs.zip`, 275 MB, rebuilt on 3 December, is newer than the copy the portal links to. It is a zip of zips, one per mode (regional train, metro train, tram, metro bus, regional coach, regional bus, interstate, SkyBus), each with shapes. Metro trains are route type 400, and replacement buses share that type.

Roads have a keyless route as well as a keyed one. The VicTraffic map's own back end, `api.traffic.transport.vic.gov.au/disruptions`, serves 18,398 planned and unplanned disruptions as JSON, with a snapshot-then-changes protocol and closures as encoded polylines; it was found in the page's own script and security policy, answers without a key and is refreshed each minute. It publishes no terms, so the keyed portal API (Unplanned Disruptions v3, whose path needs an `/api` prefix the others lack) is the one to build on once the key is held, and the VicTraffic feed is the stand-in until then. The same key unlocks live freeway travel times every 30 seconds. SCATS signal counts, crash data and patronage are open files, days to months behind.

### Emergencies

VicEmergency publishes the whole state's emergency picture as one plain GeoJSON file, `osom-geojson.json`, rewritten about once a minute and served without a key. It does the work of three Sydney feeds: the Rural Fire Service's incidents, the SES's warnings and the fire danger file. It carries incidents from every agency (CFA, Fire Rescue Victoria, SES, DEECA, the Bureau, and triple-zero events from the state's emergency call service), warnings with their areas as polygons, last season's burnt ground, and a block of conditions: fire danger rating, total fire ban, heat health and thunderstorm asthma for each of the nine fire districts, for today and three days ahead. On 4 December it held 110 features, 14 of them incidents and 3 warnings.

Its licence is narrower than New South Wales's. The RFS and SES feeds are CC BY 4.0; VicEmergency's copyright page licenses the content "as an information source in relation to emergency incidents and activities" and sends any other use, "especially for any commercial purpose", to Emergency Management Victoria. A non-commercial live map of emergencies is that use, but the file is undocumented and EMV's own developer feed is by request, so the go-ahead is worth asking for (`docs/MELBOURNE_KEYS.md`). Two things in the file need care: each warning names the staff member who issued it, with an email address, and triple-zero events name the street, sometimes a residential court. The adapter keeps neither.

CFA's own feeds are a fallback with a clean licence: data.gov.au lists them as CC BY 3.0 AU. The incident JSON covers CFA alone. The developer JSON for ratings and bans answers with a single byte, so the ratings come from the RSS file (four days, nine districts, refreshed every few minutes, two BoM issues a day), whose own page says "personal, non-commercial use only" and forbids editing the text, or from the conditions block in the VicEmergency file. Melbourne and the whole map lie in the Central fire district.

### The city's own sensors

The City of Melbourne runs an Opendatasoft portal with 240 datasets, a documented query API, no key, 10,000 calls a day per client and CC BY 4.0 on every dataset. Of the three sensor sets named in the plan, one is live, one a day behind and one stopped:

- **Parking bay sensors** are live: 6,324 bays, the newest change two and a half minutes old. Only half report regularly (1,947 changed in the last hour, 3,148 in the last day), so a bay's state may be shown only when it is fresh.
- **Pedestrian counts per hour** are a day behind, despite the name "monthly". But a sister dataset, **counts per minute for the recent hours**, refreshes every 15 minutes and ran 48 minutes behind: 99 sensors across the centre. That is the live layer; the hourly history since 2009 is its baseline.
- **Microclimate sensors** stopped on 22 November 2026, and six of the twelve devices months before.

The catalogue also holds **transport activity counts** from 57 computer-vision sensors on 196 count lines, hourly and one to two hours behind, counting people, cyclists, e-scooters, cars, vans, buses, trucks, taxis and emergency vehicles. Sydney has nothing like it. Rows since November have lost their geometry, so positions must come from older rows. Building permits (185,210, refreshed daily, addresses but no coordinates), a development activity monitor with floors and dwellings, 82,064 trees, building footprints with the height of every tier, live music venues and the city's land-use census of bars and cafés are all there too. What the portal lacks is events, council meetings and planning applications, and the council's main website refuses a plain client on every page, so those are out of reach.

### Weather, air, water and the tide

EPA Victoria is the surprise. Its documented Environment Monitoring API needs a free key (header `X-API-Key`, 5 requests a second), but the EPA website's own map reads three keyless JSON routes under `www.epa.vic.gov.au/api/environment/`, and the site is CC BY 4.0: hourly readings from 90 air stations (eleven in the box, plus two low-cost sensors), the daily air forecast, and Beach Report and Yarra Watch for 36 bay beaches and four Yarra sites, forecast twice a day in summer. They are undocumented, so the keyed API stays the route to build on, but nothing has to wait for it.

Water is the opposite. Melbourne Water serves clean JSON for 239 rain and river gauges and its ten storages, but its terms forbid any reuse without written consent, and its open storage layer stopped in 2020. The Bureau's river-height bulletin (134 Melbourne gauges, CC BY with a supplier caveat) and Water Data Online (storages, four days behind) are the open routes. The Bureau's observations, warnings and radar are closed in Victoria as in New South Wales. All four electricity distributors forbid reuse; Jemena and AusNet nonetheless publish tidy outage JSON, and are worth asking. AEMO's VIC1 region is as open as NSW1.

The bay's tide does not behave like Sydney Harbour's. BoM publishes predictions for Williamstown (`VIC_TP003`), republishable with a copyright line, and they show a small tide (about 0.6 m range against 1 m at the Heads) running hours behind the open sea. Measured against the 54 turns BoM predicted for Williamstown from 27 November to 10 December, Open-Meteo's cell outside the Heads turns 226 minutes earlier at high water and 263 minutes earlier at low water. Sydney's single 36-minute lag cannot capture that, and the sea-state adapter's choice of point (the harbour's latitude at the west edge of `ocean.near`) would, with the values suggested here, fall on farmland west of Werribee rather than in open water. Read Williamstown's predictions directly and keep Open-Meteo for waves and sea temperature. Nine wave buoys report from the bay and Bass Strait through AODN.

### Air

The aircraft feeds need only Melbourne's settings, but the privacy rules need Victorian names. In a live answer an Ambulance Victoria AW139 flew as `HM4`, owned on record by Babcock Mission Critical Services, which neither the medical owner pattern nor the medical callsign pattern catches; on adsb.fi it would have been drawn. Victoria Police's Air Wing and RAAF Williams at Point Cook and Laverton also lie inside the map. Melbourne Airport is the only METAR station inside the box; Essendon and Moorabbin publish none through the open relays. Melbourne Airport's flight board and Airservices' WebTrak are closed by their terms, as Sydney's are.

### Civic life, culture and news

No statewide planning feed exists. The City of Melbourne's building permits and development monitor cover the centre, and the City of Casey's register is the only council planning list published as open data. Port Phillip is the one inner council on InfoCouncil. Events are the thinnest layer: the City of Melbourne's What's On forbids commercial reuse and has no feed, the big cultural institutions either block plain clients or forbid copying, and only the MCG lists its fixtures in plain HTML, without terms. Squiggle, which Sydney uses for the AFL, now demands a contact email in every User-Agent and says clients without one may be blocked at its edge; nine of the eighteen AFL clubs are Melbourne clubs, so the operator's User-Agent matters more here. ABC News Victoria, the Guardian's Victoria tag and Concrete Playground carry over as in Sydney; The Age, like the Herald, is for personal use only. Liquor licences (with patron capacity), the heritage register (104,442 places, no key) and the state's calendar of public holidays and school terms are open.

### The bake

Melbourne's bake is easier than Sydney's in the centre and much the same elsewhere. Ground comes from **Vicmap's 10 m DEM**, a keyless, CC BY 4.0, bare-earth product: decoded over the CBD it gives Eureka Tower's base at 1.75 m, Flinders Street Station at 5.2 m and Parliament House at 36.2 m, with no buildings in it. It is served only as LERC1 tiles (no `exportImage`), so the bake needs a LERC decoder, and its water is nodata. Terrarium, Sydney's fallback, is a surface model over central Melbourne (the Rialto at 53 m, Eureka's base at 19 m) and must stay out of the city. The 1 m DEM and the statewide LiDAR are licensed for a fee, and Geoscience Australia's elevation services refuse a plain client; neither is needed.

**Buildings** inside the City of Melbourne come with real heights: the city's 2023 footprints give every tier of every structure its own base and top in metres AHD (Australia 108 runs from 2.4 m to 318.9 m in seven tiers), 41,701 tiers on 19,942 structures. That spares Melbourne the building-part work Sydney's towers needed. Outside the city, Overture and OSM serve as in Sydney; their Melbourne contents were not queried, because DuckDB is not installed here. The development model footprints add what has been built since May 2023.

**Water** behaves the other way round from Sydney. OSM's coastline follows Port Phillip's shore, so the bay should arrive as ocean, but it closes across the Yarra's mouth, and the lower Yarra and the Maribyrnong arrive as rivers, though their lower reaches are tidal. The bay floor comes keyless from AusSeabed's 2026 250 m grid through a WCS subset (the bay's centre at -23 m); finer Victorian bathymetry needs an emailed DataShare order. **Trees**: the City of Melbourne lists 82,064 with species and trunk size but no height, and Vicmap's urban tree layer adds 11.3 million machine-learned trees statewide with heights and canopy radii. **Suburbs and councils** come from Vicmap Admin (412 localities and 31 councils touch the box), **OSM** from openstreetmap.fr's Victoria extract (272 MB, daily). The City of Melbourne's "street lights with emitted lux" turn out to be a 2014 grid of light readings, not lamps; only its 5,836 feature lights are positions.

Two bridges matter to the skyline. The **West Gate Bridge**'s span stands in the 2023 footprints (objectid 25323) with a top of 61.5 m AHD over the Yarra, consistent with its published 58 m clearance plus the girder. The **Bolte Bridge**'s deck is not in the footprints; its clearance is about 25 m (Wikipedia) and 28 to 29 m at the lowest tides (Melbourne Maritime Heritage Network).

### Licence traps

- **VicEmergency** licenses its content only "as an information source in relation to emergency incidents and activities"; ask EMV.
- **CFA's RSS** says "personal, non-commercial use only" and forbids editing, while data.gov.au lists the same files as CC BY 3.0 AU.
- **Melbourne Water**: "You must not use, reproduce, copy or transmit by any means any content on this website without Melbourne Water's prior written consent."
- **Jemena, AusNet, CitiPower, Powercor and United Energy** all forbid reuse of their outage maps; AusNet forbids automated access outright.
- **The VicTraffic feed** and the **EPA website routes** publish no terms of their own; the EPA site is CC BY 4.0, VicTraffic states nothing.
- **Bluetooth travel times** are CC BY-NC 4.0, unlike the rest of the transport portal.
- **Squiggle** requires a contact email in the User-Agent.
- **FixtureDownload, Marvel Stadium, the NGV, the State Library, The Age, Melbourne Airport, WebTrak and AirHealth (pollen)** forbid what we would do.
- **Ports Victoria's** live tide gauges sit in a vendor's Grafana dashboards with no licence.

### What Melbourne lacks

No ferry positions, no toll-road volumes, no traffic camera images, no off-street car park occupancy, no airport queue times, no shared bike or scooter feed, no statewide planning feed, no open council meetings for the City of Melbourne itself, no live water levels that may be republished, and no open events calendar. Victoria's fuel prices come a day late. IMOS has no mooring near Melbourne.

### What carries over without a new request

Sydney's verified national and global candidates serve Melbourne with a new box or point and were not requested again: OpenSky (box), RainViewer, Himawari-9, Launch Library, GCN, NASA's ISS and near-Earth-object feeds, Where the ISS At, JPL fireballs, PTWC tsunami messages, PSK Reporter (grid QF22), OSM minutely diffs, Wikimedia pageviews (Melbourne articles), the AWC SIGMET and TAF products (YMML), Airservices' network performance, the drone rules map, VRS standing data and IMOS gliders. Their records stay in `registry/*.json`; their restrictions (RainViewer's licence, BoM space weather's key, OpenCellID's key, Blitzortung, ACMA, ALA) are unchanged, and so are Sydney's decisions on the global 3D and map products (Cesium ion, Google's photorealistic tiles, Vexcel, Geoscape, Google Open Buildings, OpenFreeMap).

## What needs a person

Keys and permissions are listed in order in `docs/MELBOURNE_KEYS.md`. Decisions and follow-ups that are not keys:

- **Privacy rules for Victoria** (workstream F): add Babcock Mission Critical Services to the medical owners, `HM1`-`HM5` and `HEMS n` to the medical callsigns, and the `VH-PV` registrations of the police Air Wing; keep `TFR` and `PFY` off `carriers`.
- **Sydney's `carriers` keeps `TFR`.** Toll Aviation flies Ambulance Victoria's King Airs and Defence work; it deserves a second look in Sydney too.
- **Sydney's ACORN-SAT station** is now listed as 66214, not 66062.
- **The sea-state adapter** takes its point from `harbour.lat` and `ocean.near.west`; Melbourne needs an explicit point and a different tide source (see City facts, `harbour`).
- **Squiggle's User-Agent** must carry the operator's contact; Sydney's record already says to use a project URL, not a personal email.
- **The Transport Victoria key** comes with a mandatory authenticator app (TOTP) at sign-up.

## City facts for Melbourne's definition

Values for `shared/cities/melbourne.json` (workstream A names the file), each with where it came from. "Live" means read from the
service on 4 December 2026; "docs" means taken from documentation or a reference without a request.

| Setting | Value | Source |
|---|---|---|
| `id`, `place`, `region` | `melbourne`, Melbourne, Greater Melbourne | the plan |
| `state`, `regionWords` | Victoria; Melbourne, Victoria, VIC, Port Phillip, Mornington Peninsula, Dandenong Ranges, Geelong | the plan; regionWords filter earthquake, outage and news items |
| `timeZone`, `locale` | `Australia/Melbourne`, `en-AU` | IANA; AEDT is UTC+11 in summer, AEST UTC+10 from the first Sunday in April to the first Sunday in October, as Sydney |
| `center` | -37.8136, 144.9631 | the plan |
| `bounds` | south -38.16, west 144.60, north -37.58, east 145.40 | the plan |
| `airport` | Melbourne Airport, `YMML`, -37.6707, 144.8379, elevation 132 m (434 ft) | OurAirports `airports.csv` (live) |
| `airport.runways` | `["16", -37.6532, 144.8350, "34", -37.6858, 144.8410]`, `["09", -37.6607, 144.8223, "27", -37.6623, 144.8480]` | OurAirports `runways.csv` (live); Sydney leaves this empty, which turns runway inference off |
| `carriers` | 68 ICAO codes, below | Virtual Radar Server standing data, commit `dac8943` of 2 December 2026 (live) |
| `geoidM` | 5 | GeographicLib GeoidEval (live): EGM2008 4.63 m at the CBD, 5.03 m at YMML, 2.63 m at the south-west corner and 6.49 m at the north-east corner of the map (Sydney's 22 checks out at 22.36) |
| `auroraKp` | 6 | Melbourne lies about 4° of latitude further south than Sydney (7) and so closer to the auroral oval; docs, not computed |
| `radioGrid` | `QF22` | Maidenhead computed from the centre (QF22le); the map spans QF21 and QF22. WSPR answered with QF22 spots on ten bands (live) |
| `iodaRegion` | 175 | IODA `entities/query?entityType=region&search=Victoria`: `geo.netacuity.OC.AU.175` (live). New South Wales is 173, Sydney's value |
| `networks` | `AS7575` AARNet, `AS10148` University of Melbourne, `AS56132` Monash University, `AS135893` La Trobe University, `AS136247` Victoria University, `AS55304` Melbourne Airport | RIPEstat routing-status (live): each announces prefixes and is seen by 322 of 322 RIS peers. Leave out `AS55880` (a second University of Melbourne number) and `AS7569` (AARNET-VIC-RNO): they announce nothing, and the adapter would report them as vanished. RMIT and Swinburne have no Australian AS number of their own that RIPEstat or PeeringDB could find |
| `nemRegion` | `VIC1` | AEMO NEMweb DispatchIS of 15:20 NEM time, REGIONSUM VIC1: demand 4,476 MW, price -0.56 $/MWh (live) |
| `fireDistrict` | `Central` | CFA's ratings file names nine districts; every incident inside the map on 4 December carried `fireDistrict: Central` in CFA's incident JSON, and Central covers Greater Melbourne, Geelong, the Mornington Peninsula and the Yarra Ranges (live) |
| `transit` | Transport Victoria (operators: Metro Trains Melbourne, Yarra Trams, V/Line, bus operators) | docs |
| `ports` | `{ "name": "Port of Melbourne", "portwatch": "port729", "lat": -37.8282, "lon": 144.9176 }`, `{ "name": "Geelong", "portwatch": "port383", "lat": -38.0953, "lon": 144.3654 }` | PortWatch ports database (live). Geelong lies 22 km west of the map's edge; Western Port (`port1391`, -38.3074, 145.2125) lies south of it |
| `harbour` | Port Phillip at Williamstown, -37.8657, 144.9165 (BoM tide station VIC_TP003). `tideLagMin` 244 if the Open-Meteo model is kept at -38.30, 144.62: over 52 turns from 27 November to 10 December 2026 Williamstown's predicted highs came 226 min after the model's (s.d. 21) and its lows 263 min after (s.d. 18), and its range is about 0.6 of the model's. Better to read Williamstown's predictions directly (`bom-tide-predictions-williamstown`) | BoM tide tables and Open-Meteo marine (live, computed here) |
| `ocean.near` | Bass Strait off the Heads and the southern bay, roughly south -38.60, west 144.30, north -38.15, east 145.10. The sea-state adapter reads its point from `harbour.lat` and `ocean.near.west`, which here falls on land west of Werribee: give the marine point explicitly (-38.30, 144.62) | NOAA blended SST covers the bay and the Heads (1 December grid: 18.9 °C in the bay, 17.5-17.8 °C off the Heads) (live) |
| `ocean.ships` | -38.40, 144.40 to -37.80, 145.10 | the bay, the Heads and the port; Open Waters returned 83 vessels for it (live) |
| `ocean.region` | -46, 138 to -38, 150 | Argo floats: 11 in the last 15 days (live) |
| radiosondes | centre and 450 km as now | SondeHub sites (live): 94865 Laverton RAAF 19 km (00Z and 12Z), 94866 Melbourne Airport 20 km, the BoM training annex at Broadmeadows (ozonesondes); Mount Gambier 94821 and Wagga 94910 lie within 450 km. Balloons drift east and land in Gippsland |
| `asos` | AWC METAR bbox as now | YMML is the only METAR station inside the map; Avalon (YMAV) lies 12 km west of it. Essendon (YMEN), Moorabbin (YMMB) and Point Cook (YMPC) publish no METAR through AWC or IEM (live) |
| bridges | West Gate Bridge: span top 61.5 m AHD in the City of Melbourne 2023 footprints (objectid 25323, structure 809372), clearance 58 m below the main span (Wikipedia; Structurae gives at least 53.7 m, search summary only). Bolte Bridge: not in the footprints; clearance about 25 m (Wikipedia infobox), 28 to 29 m at the lowest tides (Melbourne Maritime Heritage Network, Southbank stop 16) | live (footprints, Wikipedia, MMHN); docs (Structurae) |

### Airlines (`carriers`)

The method of commit `c0bf214`: every airline whose route files in Virtual Radar Server's open route data (CC0) carry `YMML`,
less those that have stopped flying, odd single entries, and any operator that also flies ambulance, police or Defence work.
85 codes carry YMML; 68 are kept:

```
QFA VOZ JST QLK RXA ANZ QJE JTE TGW SIA UAE QTR TFX CPA MAS TMN CES XAX ETD GIA FJI CSN ALK ANO PAL UAL GTI THA AWK CSC
CCA RBA IDX ACI AIC AVN HVN MXD JAL CRK CBJ VJC UTY SQC AAR MAU THY TAX AWQ FIN CSH CXA CEB CHH CSZ CAL DKH DAL BTK LAN
PAC PHA RON AAL AHK ANG CKS BAW
```

Left out:

| Code | Operator | Why |
|---|---|---|
| TFR | Toll Aviation | Flies Ambulance Victoria's fixed-wing King Airs since March 2025, after buying Pel-Air in 2024, and Defence work. Sydney's list keeps TFR; that deserves a second look |
| PFY | Pel-Air | Air ambulance and Defence work (Sydney leaves it out too) |
| GRB | Phoenix Air Group | US government and military contract flying |
| TGG, BNZ, JSA, BAV, EAQ | Tigerair Australia, Bonza, Jetstar Asia, Bamboo Airways, Eastern Australia Airlines | No longer fly (or no longer under that code) |
| AGC, SH, TVR, GAG, HGO, MHS, ERT, LRC, DQA | one-off charters, stray or malformed entries | One or two routes each, none a scheduled Melbourne service |

On a live answer at 16:14 AEDT on 4 December (adsb.fi, 50 nm), every airline callsign seen was on the list: VOZ, JST, QFA,
QLK, RXA, ALK, MAS.

### Aircraft to keep hidden in Victoria

The aircraft adapter's privacy rules were written for Boston and pass a Victorian air ambulance. In the same live answer an
AW139, VH-YXG, flew as `HM4` with the owner "Babcock Mission Critical Services Australasia", which neither the medical owner
pattern nor the medical callsign pattern catches, and as a helicopter with an owner it was shown. What to add (workstream F):

- **Ambulance Victoria helicopters (HEMS):** five AW139s operated by Babcock from Essendon, Latrobe Valley, Bendigo and
  Warrnambool; callsigns `HM1` to `HM5`, also written `HEMS 1` to `HEMS 5` (photo captions and helis.com logs, docs). Owner
  "Babcock Mission Critical Services".
- **Ambulance Victoria fixed wing:** Beechcraft King Airs from Essendon flown by Toll Aviation since March 2025 (Ambulance
  Victoria and the Premier's release, docs); callsign not confirmed. Leaving `TFR` and `PFY` out of `carriers` hides them
  from adsb.lol; on adsb.fi they need the owner name (Toll) or registration.
- **Victoria Police Air Wing:** AW139s VH-PVO, VH-PVQ, VH-PVR and a King Air (Wikipedia, docs). The owner pattern catches
  "POLICE" when the owner is given; add the `VH-PV` registrations for when it is not.
- **Defence:** RAAF Williams at Point Cook and Laverton lies inside the map. Australian military aircraft carry the military
  flag in adsb.fi's database when known; RAAF callsigns (for example `ASY` "Aussie") are not airlines and stay off `carriers`.

## Sources by domain

One row for each Sydney source a record stands in for; a record that stands in for two appears twice. "Checked" says whether the claim rests on a live request (live) or on documentation (docs). Full fields are in `registry/melbourne/<domain>.json`.

### City and bake inputs

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `cos-light-poles` | [City of Melbourne feature lighting](https://data.melbourne.vic.gov.au/explore/dataset/feature-lighting-including-light-type-wattage-and-location/information/) | partial | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake: night accents on landmarks and lanes; ordinary street lamps drawn along roads as Sydney does where pole… |
|  | [City of Melbourne street lighting lux survey (council-owned lights)](https://data.melbourne.vic.gov.au/explore/dataset/street-lights-with-emitted-lux-level-council-owned-lights-only/information/) | partial | rejected | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | none for poles; at most a bake-time hint of where the streets are brightest |
| `cos-trees` | [City of Melbourne trees (urban forest)](https://data.melbourne.vic.gov.au/explore/dataset/trees-with-species-and-dimensions-urban-forest/information/) | equivalent | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake as cos-trees: place by species and size. |
| `elvis-nsw-dem-1m` | [Vicmap Elevation 1 m DEM and statewide LiDAR](https://metashare.maps.vic.gov.au/) | equivalent | restricted | live | token | Metashare: 'subject to licensed use. A Data Access License… | none |
| `elvis-nsw-lidar-pointcloud` | [Vicmap Elevation 1 m DEM and statewide LiDAR](https://metashare.maps.vic.gov.au/) | equivalent | restricted | live | token | Metashare: 'subject to licensed use. A Data Access License… | none |
| `google-photorealistic-3d-tiles` | [City of Melbourne 3D textured mesh (PhotoMesh) 2020](https://data.melbourne.vic.gov.au/) | partial | rejected | live | none | CC BY 4.0 (dataset metadata) | none |
| `meta-canopy-height-1m` | [Meta/WRI canopy height 1 m, Melbourne tile](https://registry.opendata.aws/dataforgood-fb-forests/) | same-source | verified | live | none | CC BY 4.0 | Same bake step if used. |
|  | [Vicmap Vegetation: urban trees with heights](https://discover.data.vic.gov.au/) | partial | verified | live | none | CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on… | Bake: trees with real heights and canopy sizes across the whole box, which neither the City of Melbourne list… |
| `nsw-5m-elevation-imageserver` | [Vicmap Elevation DEM 10 m (bare earth, tiles)](https://discover.data.vic.gov.au/dataset/vicmap-elevation-dem-10m) | equivalent | verified | live | none | CC BY 4.0 (DataVic vicmap-elevation-dem-10m and Vicmap as a… | Bake: fetch z13 or z14 tiles over the box, decode LERC1, mosaic to the terrain grid; fill nodata water from a… |
| `nsw-bathymetry-mosaic` | [AusBathyTopo 2026 (250 m), through the AusSeabed WCS](https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/151280) | partial | verified | live | none | CC BY 4.0 (GA eCat record 151280: 'Creative Commons Attribu… | Bake: one WCS request for the box, fill the DEM’s water nodata with it. |
|  | [Victorian Coastal DEM 2021 and Port Phillip bathymetry (DataShare)](https://datashare.maps.vic.gov.au/) | equivalent | needs-key | docs | an order on DataShare with an email add… | CC BY 4.0 (DataVic) | Only if 250 m proves too coarse for the bay’s channels. |
| `nsw-suburbs-lgas` | [Vicmap Admin: local government areas](https://discover.data.vic.gov.au/dataset/vicmap-admin-rest-api) | equivalent | verified | live | none | CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on… | Same bake step, layer 9. |
|  | [Vicmap Admin: localities (suburbs)](https://discover.data.vic.gov.au/dataset/vicmap-admin-rest-api) | equivalent | verified | live | none | CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on… | Bake step like nsw-suburbs-lgas, with the JSON envelope and paging by 2,000. |
| `nsw-transport-theme-crossings` | [Vicmap Transport road network (bridges)](https://discover.data.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on… | Bake: mark bridge segments for the road renderer, as the NSW crossings. |
| `osm-nsw-extract` | [BBBike Melbourne extract](https://download.bbbike.org/osm/bbbike/Melbourne/) | partial | rejected | live | none | ODbL | none |
|  | [OpenStreetMap Victoria extract](https://download.openstreetmap.fr/extracts/oceania/australia/) | equivalent | verified | live | None | ODbL 1.0, attribution required | Same bake step as osm-nsw-extract, new URL. |
| `overture-buildings-sydney` | [City of Melbourne building footprints 2023 (tiers with heights)](https://data.melbourne.vic.gov.au/explore/dataset/2023-building-footprints/information/) | partial | verified | live | none | CC BY 4.0 (dataset metadata license_url creativecommons.org… | Bake: inside the City of Melbourne extrude each tier from its own min to max elevation (AHD minus ground), re… |
|  | [Overture buildings and parts over Melbourne](https://docs.overturemaps.org/guides/buildings/) | same-source | verified | docs | None | ODbL 1.0 (Overture buildings theme) | Same bake step with the Melbourne box; skip buildings inside the City of Melbourne boundary. |
| `overture-water-sydney` | [Overture water over Melbourne](https://docs.overturemaps.org/guides/base/) | same-source | verified | docs | None | ODbL 1.0 | Same bake step; check that the bay comes through as ocean, and treat the lower Yarra and Maribyrnong as tidal… |
| `terrarium-sydney` | [Terrarium elevation tiles over Melbourne](https://registry.opendata.aws/terrain-tiles/) | same-source | rejected | live | None | Open, attribution required (sources incl. SRTM, GA, etc.) | none; vicmap-elevation-dem-10m instead |

New for Melbourne (5):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [City of Melbourne 3D point cloud 2018](https://data.melbourne.vic.gov.au/) | City of Melbourne | baked (Federation Square only) | live | none | CC BY 4.0 (dataset metadata) | none |
| [City of Melbourne development activity model footprints](https://data.melbourne.vic.gov.au/explore/dataset/development-activity-model-footprints/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (dataset metadata license_url creativecommons.org… | Bake: add buildings completed since the 2023 footprints, at bldhgt_ahd. |
| [City of Melbourne digital surface model 2018 (0.1 m)](https://data.melbourne.vic.gov.au/) | City of Melbourne | rejected | live | none | CC BY 4.0 (dataset metadata) | none |
| [Geoscience Australia elevation services (5 m DEM)](https://elevation.ga.gov.au/) | Geoscience Australia | verified (30 December 2026) | live | none | CC BY 4.0 (GA copyright) | On trial for railway cuttings: `CUTTINGS=1`, tools/bake/cuttings.py. |
| [Vicmap Elevation metropolitan contours and spot heights (1-5 m)](https://discover.data.vic.gov.au/) | Department of Transport and Planning (V… | verified | live | none | CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on… | Optional: check or sharpen the terrain grid in the centre. |

### Transit

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `city-of-sydney-bike-share-parking` | [Lime bikes and scooters in Melbourne (GBFS)](https://github.com/MobilityData/gbfs/blob/master/systems.csv) | equivalent | unavailable | live | none | n/a | none |
| `tfnsw-alerts` | [Service alerts for metro train and tram (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same Alert decoding as tfnsw-alerts; try the two undocumented paths once a key is held and record what they r… |
| `tfnsw-buses` | [Bus vehicle positions, metropolitan and regional (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same decoder; drop vehicles outside the box; join to the static bus routes (546 of type 3, 200 of type 701). |
| `tfnsw-gtfs` | [Victorian public transport timetable (static GTFS)](https://opendata.transport.vic.gov.au/dataset/gtfs-schedule) | equivalent | verified | live | none | CC BY 4.0 (portal dataset licence; Open Data Platform Terms… | Bake step like tfnsw-gtfs: download, unpack the outer zip and each inner google_transit.zip, keep folders 2,… |
| `tfnsw-gtfsr-trip-updates` | [Trip updates for metro train, tram, bus and V/Line (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same decoder as tfnsw-gtfsr-trip-updates; four requests instead of one per mode group. |
| `tfnsw-lightrail` | [Yarra Trams vehicle positions (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same decoder; trams are route_type 0 in the static GTFS. Poll each minute. |
| `tfnsw-metro` | [Metro Trains Melbourne vehicle positions (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same GTFS-R protobuf decoder as tfnsw-trains; join trip and route ids to ptv-gtfs-schedule (route ids there l… |
| `tfnsw-opal-trips-monthly` | [Monthly public transport patronage by mode](https://opendata.transport.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0 | Bake-time CSV read for a context line ("x million tram trips in June"); trim header names. |
| `tfnsw-open-data-hub-catalogue` | [Transport Victoria open data portal catalogue (CKAN)](https://opendata.transport.vic.gov.au/) | equivalent | verified | live | none | catalogue metadata; datasets CC BY 4.0 unless marked (bluet… | None at run time; use it in the bake to find the newest resource of a monthly dataset. |
| `tfnsw-regional` | [V/Line regional train positions (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same decoder; clip to the box. |
| `tfnsw-station-entries-exits` | [Annual metropolitan train station entries](https://opendata.transport.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0 | Bake: weight station markers by Pax_norm_weekday; join to GTFS stops by Stop_ID. |
| `tfnsw-trains` | [Metro Trains Melbourne vehicle positions (GTFS-R)](https://opendata.transport.vic.gov.au/dataset/gtfs-realtime) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Same GTFS-R protobuf decoder as tfnsw-trains; join trip and route ids to ptv-gtfs-schedule (route ids there l… |
| `tfnsw-trip-planner-departures` | [PTV Timetable API v3 (departures, disruptions, runs)](https://www.vic.gov.au/public-transport-timetable-api) | equivalent | needs-key | live | developer id and key, by email: the gui… | CC BY 4.0: 'The PTV Timetable API Data is licensed under a… | Small signed-request helper (HMAC-SHA1 over path+query); departures for a few stops (Flinders Street, Souther… |

New for Melbourne (1):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [Train service passenger counts](https://opendata.transport.vic.gov.au/) | Department of Transport and Planning | rejected | docs | none | CC BY 4.0 | none |

### Roads, parking and street counts

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `fuelcheck-api` | [Servo Saver Public API (Victorian fuel prices)](https://service.vic.gov.au/find-services/transport-and-driving/servo-saver/help-centre/servo-saver-public-api) | equivalent | needs-key | docs | registration with Service Victoria by a… | CC BY 4.0 (data.vic dataset servo-saver-public-api, read th… | Once registered: daily read of prices for stations in the box; a quiet "unleaded from x c/L" context line rat… |
| `here-flow` | [HERE traffic flow, Melbourne](https://docs.here.com/traffic-api/docs/flow) | same-source | needs-key | docs | free key | HERE terms; attribution required; caching limits | none: the same adapter with Melbourne’s settings |
| `here-incidents` | [HERE traffic incidents, Melbourne](https://docs.here.com/traffic-api/docs/incidents) | same-source | needs-key | docs | free key | HERE terms; attribution required; caching limits | none: the same adapter with Melbourne’s settings |
| `livetraffic-all-features-public` | [VicTraffic map feed (unplanned and planned disruptions, no key)](https://traffic.transport.vic.gov.au/) | equivalent | verified | live | none | None published: the API host has no terms page and no robot… | Keyless stand-in until the portal key arrives: fetch the snapshot at start (10 pages), then a delta each minu… |
| `livetraffic-hazards` | [VicTraffic map feed (unplanned and planned disruptions, no key)](https://traffic.transport.vic.gov.au/) | equivalent | verified | live | none | None published: the API host has no terms page and no robot… | Keyless stand-in until the portal key arrives: fetch the snapshot at start (10 pages), then a delta each minu… |
| `nsw-crash-data` | [Victoria road crash data](https://opendata.transport.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0 | Bake: crash counts by node for a quiet context layer, as nsw-crash-data. |
| `open-charge-map` | [Open Charge Map, Melbourne](https://openchargemap.org/site/develop/api) | same-source | needs-key | docs | free key | CC BY 4.0 for OCM-contributed data | none: the same adapter with Melbourne’s settings |
| `tfnsw-carpark-api` | [City of Melbourne on-street parking bay sensors](https://data.melbourne.vic.gov.au/explore/dataset/on-street-parking-bay-sensors/information/) | partial | verified | live | none | CC BY 4.0 (each dataset's metadata: license 'CC BY', licens… | New adapter: one export call every 2-5 min; aggregate to occupancy per block or street segment (or draw bays… |
| `tfnsw-live-traffic-hazards-api` | [Planned road disruptions v1 (roadworks and events)](https://opendata.transport.vic.gov.au/) | partial | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Second request alongside the unplanned feed for roadworks and events; or take both from victraffic-disruption… |
|  | [Unplanned road disruptions v3](https://opendata.transport.vic.gov.au/) | equivalent | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | GeoJSON already: page through, keep features in the box, map eventType and impactType to the hazard kinds liv… |
| `tfnsw-traffic-volume-counts` | [City of Melbourne transport activity counts (AI road survey sensors)](https://data.melbourne.vic.gov.au/explore/dataset/transport-activity-counts/information/) | partial | verified | live | none | CC BY 4.0 (each dataset's metadata: license 'CC BY', licens… | New adapter: hourly, the newest hour per count line; positions from a one-off query of count lines with geome… |
|  | [Traffic signal volume counts (SCATS, 15 minutes)](https://opendata.transport.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0 | Bake: typical 15-minute volumes by site and weekday, joined to the site list for positions; the live layer th… |
| `tomtom-flow` | [TomTom traffic flow, Melbourne](https://developer.tomtom.com/traffic-api/documentation/traffic-flow/vector-flow-tiles) | same-source | needs-key | docs | free key | TomTom terms; attribution required; check caching limits be… | none; the periods are set so that Sydney and Melbourne fit one key’s free allowance |
| `tomtom-incidents` | [TomTom traffic incidents, Melbourne](https://developer.tomtom.com/traffic-api/documentation/traffic-incidents/incident-details) | same-source | needs-key | docs | free key | TomTom terms; attribution required | none; the period is set so that Sydney and Melbourne fit one key’s 2,500 free requests a month |

New for Melbourne (4):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [City of Melbourne pedestrian counts per hour since 2009](https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-monthly-counts-per-hour/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (each dataset's metadata: license 'CC BY', licens… | Baseline for com-pedestrian-past-hour: once a day, the mean count per sensor, weekday and hour over the last… |
| [City of Melbourne pedestrian counts, per minute, recent hours](https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-past-hour-counts-per-minute/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (each dataset's metadata: license 'CC BY', licens… | New adapter: every 15 min, sum the newest complete quarter-hour per location_id, join to the sensor locations… |
| [Bluetooth travel times on arterial roads](https://opendata.transport.vic.gov.au/) | Department of Transport and Planning (T… | needs-key | live | free Transport Victoria open data key,… | CC BY-NC 4.0 (non-commercial), unlike the rest of the portal | Optional arterial layer after the freeway one; same colouring. |
| [Freeway travel times (live congestion)](https://opendata.transport.vic.gov.au/) | Department of Transport and Planning (T… | needs-key | live | free Transport Victoria open data key,… | CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'Yo… | Colour freeway segments by travel time against free flow; the open, official answer to the TomTom and HERE fl… |

### Civic and emergencies

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `bocsar-recorded-crime` | [Crime Statistics Agency recorded offences by LGA](https://www.crimestatistics.vic.gov.au/) | equivalent | verified | live | none | CC BY 4.0 (data.vic listing) | Bake: offences per LGA per year for a context layer, as bocsar-recorded-crime. |
| `cos-moderngov-meetings` | [City of Melbourne council and committee meetings](https://www.melbourne.vic.gov.au/council-meetings) | equivalent | unavailable | live | none | unknown (site unreadable) | none |
| `cos-newsroom` | [City of Melbourne newsroom](https://www.melbourne.vic.gov.au/news) | equivalent | unavailable | live | none | unknown (site unreadable) | none |
| `innerwest-infocouncil` | [City of Port Phillip council meetings (InfoCouncil)](https://portphillip.infocouncil.biz/) | equivalent | verified | live | none | council copyright; robots.txt carries content signals only,… | Reuse the InfoCouncil parser from innerwest-infocouncil with the new host. |
| `north-sydney-meetings` | [Merri-bek council meetings page](https://www.merri-bek.vic.gov.au/) | partial | verified | live | none | not read | Optional regex for the next meeting; low value. |
| `nsw-eplanning-online-cc` | [City of Melbourne building permits](https://data.melbourne.vic.gov.au/explore/dataset/building-permits/information/) | equivalent | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Daily fetch of the last week by issue_date; clean, deduplicate, geocode against street-addresses, keep non-re… |
|  | [Victorian Building and Plumbing Commission building permits (statewide, monthly)](https://discover.data.vic.gov.au/) | partial | unavailable | live | none | CC BY 4.0 (data.vic listing) | none |
| `nsw-eplanning-online-cdc` | [Victorian Building and Plumbing Commission building permits (statewide, monthly)](https://discover.data.vic.gov.au/) | partial | unavailable | live | none | CC BY 4.0 (data.vic listing) | none |
| `nsw-eplanning-online-da` | [City of Casey planning permit applications register](https://data.casey.vic.gov.au/explore/dataset/planning-permit-applications-register-only/information/) | partial | verified | live | none | Metadata says 'CC BY 3'; data.vic lists it as 'other-open' | Optional: geocode, drop residential items, clip to the box. Low value: one outer council. |
|  | [City of Melbourne development activity monitor](https://data.melbourne.vic.gov.au/explore/dataset/development-activity-monitor/information/) | partial | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake-time or daily: projects under construction as cranes on the map, applied and approved as markers; floors… |
|  | [Victorian planning permit activity reporting (PPARS)](https://www.planning.vic.gov.au/) | equivalent | unavailable | live | none | unknown (site unreadable) | none |
| `nsw-liquor-premises-list` | [Victorian liquor licences by location](https://discover.data.vic.gov.au/dataset/victorian-liquor-licences-by-location) | equivalent | verified | live | none | CC BY 4.0 (data.vic; the vic.gov.au copyright page confirms) | Bake: venues by category (late-night, on-premises) with capacity; the fixture is a CSV copy of five company-h… |
| `nsw-major-projects` | [City of Melbourne development activity monitor](https://data.melbourne.vic.gov.au/explore/dataset/development-activity-monitor/information/) | partial | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake-time or daily: projects under construction as cranes on the map, applied and approved as markers; floors… |
| `nsw-ministerial-releases` | [Premier of Victoria media releases](https://www.premier.vic.gov.au/) | equivalent | unavailable | live | none | CC BY 4.0 ('All material … provided under a Creative Common… | none |
| `nsw-rfs-fire-danger` | [CFA fire danger and total fire bans for developers (getFDRTFBJSON)](https://www.cfa.vic.gov.au/rss-feeds) | equivalent | unavailable | live | none | CC BY 3.0 AU per the data.gov.au listing of the CFA data fe… | none |
| `nsw-rfs-incidents` | [CFA incidents for developers (getIncidentJSON)](https://www.cfa.vic.gov.au/rss-feeds) | partial | verified | live | none | data.gov.au lists the CFA data feeds (this file, the incide… | Fallback only: same per-item rules as vicemergency; parse the day-first local time strings or use lastUpdated… |
|  | [VicEmergency incidents and warnings (one source, one message)](https://emergency.vic.gov.au/about-this-site/copyright) | equivalent | verified | live | none | Not an open licence. EMV copyright page: copyright 'owned b… | One fetch, two parts: incidents (feedType incident; keep vegetation fires, planned burns under way, floods, s… |
| `nsw-ses-warnings` | [VicEmergency incidents and warnings (one source, one message)](https://emergency.vic.gov.au/about-this-site/copyright) | equivalent | verified | live | none | Not an open licence. EMV copyright page: copyright 'owned b… | One fetch, two parts: incidents (feedType incident; keep vegetation fires, planned burns under way, floods, s… |
| `sydney-your-say` | [Participate Melbourne (consultations)](https://participate.melbourne.vic.gov.au/) | equivalent | rejected | live | none | platform terms | none |

New for Melbourne (4):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [City of Melbourne bars and pubs with patron capacity (land-use census)](https://data.melbourne.vic.gov.au/explore/dataset/bars-and-pubs-with-patron-capacity/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake: newest census year as a night-life layer. |
| [City of Melbourne cafés and restaurants with seating (land-use census)](https://data.melbourne.vic.gov.au/explore/dataset/cafes-and-restaurants-with-seating-capacity/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake: newest census year; outdoor seating as a summer-evening layer. |
| [Victorian important dates (public holidays, school terms, sitting days, faith calendar)](https://discover.data.vic.gov.au/) | Victorian Government (published on data… | verified | live | none | CC BY 4.0 | Bake into the calendar the city uses for "today is a public holiday" and school-term traffic. |
| [Victoria Police news](https://www.police.vic.gov.au/news) | Victoria Police | unavailable | live | none | Victoria Police copyright | none |

### Environment: weather, air, water, energy

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `aemo-grid` | [Electricity grid, Victoria (AEMO NEMweb, VIC1)](https://nemweb.com.au/Reports/Current/) | same-source | verified | live | none | AEMO Copyright Permissions: 'general permission for anyone… | none: nemRegion VIC1 in the city definition |
| `air-quality` | [Air quality and UV, Melbourne (Open-Meteo, CAMS)](https://open-meteo.com/en/docs/air-quality-api) | same-source | verified | live | none | Open-Meteo: CC BY 4.0 (CAMS data under the Copernicus licen… | none; EPA Victoria’s measured readings are the better source: epa-vic-airwatch-website now, epa-vic-environme… |
| `aodn-wave-nrt-sydney` | [AODN near-real-time wave buoys, Port Phillip and Bass Strait](https://portal.aodn.org.au/) | same-source | verified | live | none | CC BY 4.0 (netCDF license attribute); acknowledgement text… | Same WFS client as Sydney’s record with the new box; nine buoys instead of one or two. |
| `arpansa-uv` | [ARPANSA UV index, Melbourne](https://www.arpansa.gov.au/services/monitoring/ultraviolet-radiation-monitoring/ultraviolet-radation-data-information) | same-source | verified | live | none | CC BY-NC-ND 4.0; attribution 'UV observations courtesy of A… | Same parser, location id Melbourne. |
| `asos` | [Airport weather stations in the map (AWC METAR)](https://aviationweather.gov/data/api/) | same-source | verified | live | none | US Government work, public domain (AWC); original METAR fro… | none: the same adapter with Melbourne’s settings |
| `ausgrid-outages` | [AusNet power outages](https://www.ausnetservices.com.au/terms-of-use) | equivalent | restricted | live | none | Terms §4.1 forbid access 'using any robot, spider, scraper… | none |
| `ausgrid-outages-list` | [CitiPower, Powercor and United Energy outages](https://www.powercor.com.au/disclaimer) | partial | restricted | live | none | 'You must not reproduce any content on this site without fi… | none |
| `beachwatch-nsw` | [EPA Beach Report and Yarra Watch (swimming water quality)](https://www.epa.vic.gov.au/check-air-and-water-quality) | equivalent | verified | live | none | CC BY 4.0: EPA Victoria's copyright page, 'All material pro… | Read at about 10:15 and 15:15 local; parse coordinate strings; one marker per beach coloured by healthAdvice,… |
| `bom-acorn-sat-66062` | [ACORN-SAT daily temperatures, Melbourne (86338)](https://www.bom.gov.au/climate/data/acorn-sat/) | equivalent | verified | live | none | ACORN-SAT page: 'all maps, graphs and diagrams in this page… | Same bake step, station 86338. |
| `bom-app-api` | [BoM app API, Melbourne](https://www.bom.gov.au/resources/data-services) | same-source | restricted | docs | none | Every response: 'This application programming interface (AP… | none |
| `bom-hcs-river-rain` | [BoM river heights for Melbourne (IDV60201) and rainfall bulletins](https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_Anonymous_FTP_Service_user_guide.pdf) | same-source | verified | live | none | Page footer: 'Unless otherwise noted, all material on this… | Same parser as Sydney’s, new product id; a static station-to-coordinates table (from Melbourne Water’s gauge… |
|  | [Melbourne Water rainfall and river levels](https://www.melbournewater.com.au/water-and-environment/water-management/rainfall-and-river-levels/understanding-our-rainfall-and) | partial | restricted | live | none (CORS limited to melbournewater.co… | Melbourne Water copyright and disclaimer: 'You must not use… | none unless Melbourne Water agrees; then a small JSON client |
| `bom-observations-json` | [BoM observations JSON, Melbourne (Olympic Park)](https://www.bom.gov.au/catalogue/data-feeds.shtml) | same-source | restricted | live | none | BoM copyright notice (bom.gov.au/other/copyright.shtml), de… | none |
| `bom-radar-images` | [BoM radar images, Melbourne (IDR021-IDR024)](https://www.bom.gov.au/other/charges.shtml) | same-source | restricted | docs | none | BoM copyright page, 'Restricted content': radar images 'may… | none |
| `bom-tide-predictions-fort-denison` | [BoM tide predictions, Williamstown (VIC_TP003)](https://www.bom.gov.au/oceanography/projects/ntc/vic_tide_tables.shtml) | equivalent | verified | live | none | Publishable with acknowledgement: 'Any publication of Burea… | Recommended tide source for Melbourne: read the 7-day table daily, interpolate between turns (cosine), show h… |
| `bom-warnings-cap` | [BoM Victorian warnings (CAP)](https://www.bom.gov.au/catalogue/anon-ftp.shtml) | same-source | restricted | docs | none | BoM copyright notice (bom.gov.au/other/copyright.shtml), de… | none |
| `bom-water-data-online` | [BoM Water Data Online: Melbourne storages (Thomson, Upper Yarra, Cardinia)](https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm) | same-source | verified | live | none | Melbourne Water's storage data is listed on BoM's water sto… | Same KiWIS client as Sydney’s record; take the newest non-null value per series. Stands in for waternsw-water… |
| `endeavour-energy-outages` | [Jemena power outages](https://www.jemena.com.au/about-us/terms-of-use/) | equivalent | restricted | live | none | 'personal and non-commercial use only … may not copy, repro… | none unless Jemena agrees |
| `imos-sydney-moorings` | [IMOS moorings near Melbourne](https://imos.org.au/) | equivalent | unavailable | live | none | CC BY 4.0 | none |
| `meteostat-sydney` | [Meteostat bulk data, Melbourne Airport (94866)](https://dev.meteostat.net/bulk/) | equivalent | verified | live | none | CC BY 4.0 (Meteostat’s current terms, per the survey; Sydne… | Same bake step, station 94866. |
| `mhl-realtime` | [Ports Victoria port weather (tide gauges, waves, wind)](https://ports.vic.gov.au/boating-and-events/tides-waves-winds-weather/) | equivalent | restricted | live | none (anonymous viewing) | none stated; a vendor’s dashboards embedded by Ports Victor… | none unless Ports Victoria agrees |
| `nsw-air-quality-api` | [EPA AirWatch readings behind the EPA website (no key)](https://www.epa.vic.gov.au/check-air-and-water-quality) | equivalent | verified | live | none | CC BY 4.0: EPA Victoria's copyright page, 'All material pro… | Keyless stand-in until the EPA key arrives: one request every 15-60 min; filter to the box; decode entities;… |
|  | [EPA Victoria Environment Monitoring API (air quality)](https://portal.api.epa.vic.gov.au/) | equivalent | needs-key | live | free key from the developer portal (sig… | CC BY 4.0 (data.vic listing; a data.gov.au harvest says CC… | JSON client with X-API-Key; list air sites in the box, poll hourly; same output as the NSW air quality adapte… |
| `nsw-rfs-fire-danger` | [CFA total fire bans and fire danger ratings, four days](https://www.cfa.vic.gov.au/rss-feeds) | equivalent | verified | live | none | Conflicting. CFA's RSS page: 'CFA RSS feeds are protected b… | Parse the item for today and tomorrow, pull the 'Central:' lines for ban and rating with a regex, keep the ra… |
| `openaq` | [OpenAQ locations, Melbourne](https://docs.openaq.org/) | same-source | needs-key | docs | free API key | per source | none; OpenAQ relays EPA Victoria’s stations, so it is a fallback for epa-vic-airwatch-website |
| `purpleair` | [PurpleAir sensors, Melbourne](https://api.purpleair.com/) | same-source | needs-key | docs | API key | PurpleAir data license (not re-read) | none: the same adapter with Melbourne’s settings |
| `sea-state` | [Sea level and swell, Port Phillip (Open-Meteo marine)](https://open-meteo.com/en/docs/marine-weather-api) | same-source | verified | live | none | CC BY 4.0 non-commercial | The adapter places its point at harbour.lat and ocean.near.west, which assumes open sea east of the harbour a… |
| `sensor-community` | [City of Melbourne microclimate sensors](https://data.melbourne.vic.gov.au/explore/dataset/microclimate-sensors-data/information/) | partial | unavailable | live | none | CC BY 4.0 (each dataset's metadata: license 'CC BY', licens… | None until it resumes; then a gauge per device every 15 min. |
|  | [Sensor.Community citizen sensors, Melbourne](https://github.com/opendata-stuttgart/meta/wiki/EN-APIs) | same-source | verified | live | none | Open Database License (as commonly published by the provide… | none: the same adapter with Melbourne’s settings |
| `silo-station-point-66062` | [SILO station data, Melbourne Regional Office (86071)](https://www.longpaddock.qld.gov.au/silo/api-documentation/) | equivalent | needs-key | docs | SILO registration: username + password;… | CC BY 4.0 (SILO, as published) | Same as Sydney’s record, station 086071. |
| `waternsw-waterinsights` | [Melbourne Water daily storage volume (open data, ArcGIS)](https://data-melbournewater.opendata.arcgis.com/) | equivalent | rejected | live | none | CC BY 4.0 | none |
|  | [Melbourne Water storage levels](https://www.melbournewater.com.au/water-and-environment/water-management/water-storage-levels) | equivalent | restricted | live | none | Melbourne Water copyright and disclaimer: 'You must not use… | none; use bom-water-data-online |
| `weather-forecast` | [Forecast, Melbourne (Open-Meteo)](https://open-meteo.com/en/docs) | same-source | verified | live | none | Open-Meteo: CC BY 4.0; the free API is for non-commercial u… | none: the same adapter with Melbourne’s settings |
| `weather-now` | [Current weather, Melbourne (Open-Meteo)](https://open-meteo.com/en/docs) | same-source | verified | live | none | Open-Meteo: CC BY 4.0; the free API is for non-commercial u… | none: the same adapter with Melbourne’s settings |

New for Melbourne (3):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [EPA Victoria air quality forecast](https://www.epa.vic.gov.au/check-air-and-water-quality) | Environment Protection Authority Victor… | verified | live | none | CC BY 4.0: EPA Victoria's copyright page, 'All material pro… | Once a day after 5 pm local: take the Melbourne centre item as tomorrow’s air forecast line. |
| [EPA Yarra Watch river reaches](https://www.epa.vic.gov.au/check-air-and-water-quality) | Environment Protection Authority Victor… | verified | live | none | CC BY 4.0: EPA Victoria's copyright page, 'All material pro… | Bake or daily: draw the reaches, coloured with the matching Yarra site’s advice from epa-vic-beach-report. |
| [Melbourne pollen count and forecast](https://www.melbournepollen.com.au/) | AirHealth (University of Melbourne) | restricted | live | none | '© Copyright AirHealth 2024, all rights reserved'; terms fo… | none; use the asthma field of vicemergency conditions |

### Sea and bay

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `aishub` | [AISHub data exchange, Port Phillip](https://www.aishub.net/api) | same-source | needs-key | docs | username issued to stations that share… | Member terms; for stations sharing a receiver | none: the same adapter with Melbourne’s settings |
| `aisstream` | [aisstream.io, Port Phillip](https://aisstream.io/documentation) | same-source | rejected | docs | free API key (server side only) | Service terms; no SLA; keys must stay server side, no direc… | none |
| `openwaters` | [Open Waters AIS, Port Phillip](https://openwaters.io/api/ais/) | same-source | verified | live | none; optional personal token (server s… | Free personal use, beta, no SLA. Volunteer-receiver data CC… | none; ocean.ships in the city definition. Without a TfNSW-style ferry feed, Port Phillip Ferries and the West… |
| `portwatch` | [IMF PortWatch daily port calls, Melbourne and Geelong](https://portwatch.imf.org/) | same-source | verified | live | none | IMF terms; attribute IMF PortWatch | none; ports in the city definition |

### Air

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `aircraft` | [Live aircraft positions over Melbourne (adsb.fi, fallback adsb.lol)](https://github.com/adsbfi/opendata) | same-source | verified | live | none | adsb.fi: personal, non-commercial use, must cite and link a… | none in the adapter. City definition: airport YMML (-37.6707, 144.8379, 132 m), carriers (68), geoidM 5. Priv… |
| `airservices-webtrak-syd` | [Airservices WebTrak Melbourne](https://au.webtrak.aero/mel3) | same-source | restricted | live | none | 'Users may not modify, copy, distribute or reproduce in any… | none |
| `ourairports-sydney` | [OurAirports airports and runways (YMML, YMEN, YMMB, YMAV)](https://ourairports.com/data/) | same-source | verified | live | none | Public domain | none; copy the YMML pairs into airport.runways in the city definition if runway inference is wanted |
| `syd-flight-board` | [Melbourne Airport arrivals and departures board](https://www.melbourneairport.com.au/) | equivalent | restricted | live | none | Website terms forbid '(e) use or attempt to use any materia… | none |

### Culture: events, news, sport

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `abc-news-nsw` | [ABC News Victoria](https://www.abc.net.au/news/vic) | equivalent | verified | live | none | Feed: 'All Rights Reserved'; the ABC terms page blocked a p… | Same RSS adapter, new feed id 54242. |
| `atdw-events` | [Australian Tourism Data Warehouse (ATDW Atlas) events, Victoria](https://developer.atdw.com.au/) | same-source | needs-key | docs | distributor key (query param key) after… | ATDW Distribution Licence Agreement; key valid for a single… | as Sydney’s record: one key covers every state; filter by state VIC and the box |
| `city-hub-sydney` | [Broadsheet Melbourne](https://www.broadsheet.com.au/melbourne) | partial | unavailable | live | none | n/a | none |
| `concrete-playground-sydney` | [Concrete Playground Melbourne](https://concreteplayground.com/melbourne) | same-source | verified | live | none | no terms found, as Sydney’s record | Same adapter, city path melbourne. |
| `cos-whats-on` | [City of Melbourne What's On](https://whatson.melbourne.vic.gov.au/) | equivalent | restricted | live | none | 'no part may be reproduced or reused for any commercial pur… | none |
| `guardian-sydney` | [The Guardian Australia: Victoria tag](https://www.theguardian.com/australia-news/victoria) | equivalent | verified | live | none | Guardian copyright; 'personal, non-commercial' use, as Sydn… | Same RSS adapter, new tag. |
| `nrl-draw-data` | [FixtureDownload AFL fixture JSON](https://fixturedownload.com/) | equivalent | restricted | live | none | 'You may not … distribute or commercially exploit the conte… | none |
| `predicthq` | [PredictHQ events, Melbourne](https://api.predicthq.com/v1/events/?within=30km@-37.81,144.96) | same-source | needs-key | docs | API key | provider API terms | none: the same adapter with Melbourne’s settings |
| `smh-rss` | [The Age RSS (Victoria)](https://www.theage.com.au/) | equivalent | restricted | live | none | 'for personal use and only in news reader applications' | none |
| `squiggle-afl` | [Squiggle AFL API (Melbourne clubs, MCG and Marvel)](https://api.squiggle.com.au/) | same-source | verified | docs | none; asks for a descriptive User-Agent | Squiggle terms (free, attribution appreciated; no formal li… | Same adapter; filter by venue M.C.G. and Marvel (check the second string on first run). Set the operator User… |
| `sydney-annual-marquee-events` | [Visit Melbourne events](https://www.visitmelbourne.com/) | partial | unavailable | live | none | unknown (site unreadable) | none |
| `sydney-opera-house-html` | [Arts Centre Melbourne what’s on](https://www.artscentremelbourne.com.au/) | equivalent | unavailable | live | none | unknown (site unreadable) | none |
| `ticketmaster` | [Ticketmaster events, Melbourne](https://app.ticketmaster.com/discovery/v2/events.json?countryCode=AU&latlong=-37.81,144.96&radius=30&unit=km) | same-source | needs-key | docs | API key | Ticketmaster API terms | none: the same adapter with Melbourne’s settings |
| `venues-sydney` | [Marvel Stadium events](https://www.marvelstadium.com.au/) | partial | restricted | live | none | 'no part of the content … may be … used, copied, stored, pu… | none |
|  | [Melbourne Cricket Ground events](https://www.mcg.org.au/events) | partial | verified | live | none | no website terms found | Small HTML parser for date and title, a crowd marker at the ground on event days. |

New for Melbourne (5):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [City of Melbourne live music venues](https://data.melbourne.vic.gov.au/explore/dataset/live-music-venues/information/) | City of Melbourne | verified | live | none | CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'f… | Bake: venue markers to pair with event feeds. |
| [Melbourne Recital Centre events](https://www.melbournerecital.com.au/) | Melbourne Recital Centre | rejected | live | none | site terms not read | none |
| [National Gallery of Victoria exhibitions (WordPress API)](https://www.ngv.vic.gov.au/) | National Gallery of Victoria | restricted | live | none | NGV copyright: 'No image or documentation … may be reproduc… | none |
| [State Library Victoria events](https://www.slv.vic.gov.au/) | State Library Victoria | restricted | live | none | 'unaltered form for educational purposes, non-commercial re… | none |
| [Victorian Heritage Database places](https://api.heritagecouncil.vic.gov.au/) | Heritage Council of Victoria | verified | live | none ('No API key required' in the docs) | CC BY 4.0 (data.vic) | Bake: VHR places in the box as labelled landmarks (the register’s name and number), overlays as quiet context. |

### Science, sky and the internet

| Sydney source | Melbourne source | Match | State | Checked | Auth | Licence | Adapter work |
|---|---|---|---|---|---|---|---|
| `argo-floats` | [Argo floats south of Victoria](https://erddap.ifremer.fr/erddap/) | same-source | verified | live | none | open, cite Argo (as commonly published by the provider; ter… | none; ocean.region as given |
| `astronomy` | [Sun, moon and planets](https://www.imo.net/) | same-source | verified | live | none | own computation | none: the same adapter with Melbourne’s settings |
| `bom-marine-warnings-nsw` | [BoM Victorian marine warnings RSS (includes tsunami warnings)](https://www.bom.gov.au/rss/) | same-source | verified | live | none | BoM RSS: free for personal and non-commercial use only, att… | Same RSS parser, product IDZ00073; keep matching titles containing Tsunami for the tsunami line. |
| `celestrak` | [Satellites (CelesTrak)](https://celestrak.org/NORAD/documentation/gp-data-formats.php) | same-source | verified | docs | none | free, credit CelesTrak (as commonly published by the provid… | none: the same adapter with Melbourne’s settings |
| `cloudflare-radar` | [Internet outages, Australia (Cloudflare Radar)](https://developers.cloudflare.com/radar/) | same-source | needs-key | docs | free API token | CC BY-NC 4.0 (as commonly published by the provider; terms… | none; regionWords must hold Victorian words (Victoria, VIC, Melbourne) so the country-level notes are filtere… |
| `ebird` | [eBird sightings, Melbourne](https://documenter.getpostman.com/view/664302/S1ENwy59) | same-source | needs-key | docs | free API key | eBird API terms of use | none: the same adapter with Melbourne’s settings |
| `ga-earthquakes` | [Geoscience Australia earthquakes, Victoria and around](https://earthquakes.ga.gov.au/) | same-source | verified | live | none (WFS AccessConstraints NONE) | CC BY 4.0 (GA copyright page: all website material) | Same adapter with a Victorian box; read origin_time, never epicentral_time. |
| `inaturalist` | [iNaturalist observations, Melbourne](https://api.inaturalist.org/v2/docs/) | same-source | verified | live | none | per observation, mostly CC BY-NC | none: the same adapter with Melbourne’s settings |
| `ioda` | [Internet reachability, Victoria (IODA)](https://api.ioda.inetintel.cc.gatech.edu/v2/) | same-source | verified | live | none | copyright Georgia Tech, data licence unclear | none; iodaRegion 175 in the city definition |
| `jpl-close-approaches` | [Asteroid close approaches (JPL)](https://ssd-api.jpl.nasa.gov/doc/cad.html) | same-source | verified | docs | none | US Government work, public domain | none: the same adapter with Melbourne’s settings |
| `nsw-bionet-sightings` | [Victorian Biodiversity Atlas fauna records (100 m accuracy)](https://data.gov.au/data/dataset/victorian-biodiversity-atlas-fauna-records-unrestricted-for-sites-with-high-spatial-accuracy) | equivalent | verified | live | none | CC BY 3.0 AU per the data.gov.au listings of the VBA datase… | Bake-time or daily context: counts of threatened species recorded per suburb, or a panel for a clicked place;… |
| `osm-changesets` | [OpenStreetMap edits, Melbourne](https://wiki.openstreetmap.org/wiki/API_v0.6) | same-source | verified | live | none | ODbL | none: the same adapter with Melbourne’s settings |
| `peeringdb` | [Data centres and exchanges, Melbourne (PeeringDB)](https://www.peeringdb.com/apidocs/) | same-source | verified | live | none | PeeringDB acceptable use | none: the same adapter with Melbourne’s settings |
| `radiosondes` | [Weather balloons near Melbourne (SondeHub)](https://github.com/projecthorus/sondehub-infra/wiki) | same-source | verified | live | none | CC BY-SA 2.0 (as commonly published by the provider; terms… | none: the same adapter with Melbourne’s settings |
| `ripe-atlas` | [RIPE Atlas probes, Melbourne](https://atlas.ripe.net/docs/apis/) | same-source | verified | live | none | RIPE Atlas terms | none: the same adapter with Melbourne’s settings |
| `ripestat-bgp` | [Routing of Melbourne networks (RIPEstat)](https://stat.ripe.net/docs/) | same-source | verified | live | none | RIPEstat terms | none; networks in the city definition (see City facts) |
| `sea-mammals` | [Whales, dolphins and seals (iNaturalist)](https://api.inaturalist.org/v2/docs/) | same-source | verified | live | none | per observation, mostly CC BY-NC | none: the same adapter with Melbourne’s settings |
| `sea-temp` | [Sea surface temperature off Melbourne (NOAA blended SST)](https://coastwatch.noaa.gov/erddap/info/noaacwBLENDEDsstDaily/index.html) | same-source | verified | live | none | NOAA: free and open (GHRSST); normals CC BY 4.0 (BRAN2020) | Normals: run tools/sea-normals.ts for Melbourne’s ocean.near (BRAN2020 is a 0.1° global grid, so it covers Ba… |
| `seismographs` | [Seismographs in the map (EarthScope FDSN)](https://service.iris.edu/fdsnws/station/1/) | same-source | verified | live | none | open (as commonly published by the provider; terms not re-r… | none; the network names table should learn AU (Geoscience Australia), OZ (Seismology Research Centre) and S1… |
| `space-weather` | [Space weather and aurora (NOAA SWPC)](https://www.swpc.noaa.gov/products) | same-source | verified | docs | none | US Government work, public domain | none; auroraKp 6 in the city definition |
| `usgs-earthquakes` | [Earthquakes near Melbourne (USGS)](https://earthquake.usgs.gov/fdsnws/event/1/) | same-source | verified | live | none | US Government work, public domain | none: the same adapter with Melbourne’s settings |
| `wikipedia-edits` | [Wikipedia edits to Melbourne articles](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits) | same-source | verified | live | none | CC BY-SA 4.0 | none: the same adapter with Melbourne’s settings |
| `wspr` | [Amateur radio propagation, grid QF22 (WSPR)](https://wspr.live/) | same-source | verified | live | none | free, volunteer service (as commonly published by the provi… | none; radioGrid QF22 in the city definition |

New for Melbourne (1):

| Source | Provider | State | Checked | Auth | Licence | What it adds |
|---|---|---|---|---|---|---|
| [Seismology Research Centre earthquake list](https://www.src.com.au/) | Seismology Research Centre (ESS Earth S… | rejected | live | none | robots.txt: 'Disallow: /api/' | none |

## What to build first

In order of what each adds for the work it takes, preferring sources that need no key and whose licence is clean:

1. **`vicemergency`**: one keyless file replaces three Sydney adapters (incidents, warnings, fire danger) and adds heat and thunderstorm-asthma ratings. Ask EMV in parallel; `emv-cfa-incidents` and `cfa-fire-danger` are the fallbacks.
2. **`com-pedestrian-past-hour`** and **`com-parking-bay-sensors`**: live, keyless, CC BY 4.0, on the streets of the centre. Nothing in Sydney shows the city's own movement this directly.
3. **`ptv-gtfs-schedule`** (bake) and the **`tv-gtfsr-*`** feeds once the Transport Victoria key is held: trams are the city's signature, and the GTFS-R decoder already exists.
4. **`epa-vic-airwatch-website`** and **`epa-vic-beach-report`**: keyless, CC BY 4.0; swap the first for `epa-vic-environment-monitoring-api` when its key arrives.
5. **`bom-tide-predictions-williamstown`** with **`aodn-wave-nrt-port-phillip`**: the bay's own tide and nine wave buoys, in place of a lagged model.
6. **`victraffic-disruptions`**, then **`tv-unplanned-disruptions-road`** and **`tv-freeway-travel-time`** with the key.
7. **`com-transport-activity-counts`**: hourly people, bikes, e-scooters and vehicles at 57 sites; needs positions from older rows.
8. **`com-building-permits`** and **`com-development-activity-monitor`**: the city's construction, daily.

## Notes for each source an adapter will be built on

Verified and keyed sources that are not simply Sydney's with new settings. Each note is generated from the record; the fixtures named in `tests/fixtures/melbourne/README.md` show the reply.

### City and bake inputs

#### AusBathyTopo 2026 (250 m), through the AusSeabed WCS (`ausbathytopo-250m-2026`, verified)

- **Provider:** Geoscience Australia (AusSeabed). **Docs:** https://ecat.ga.gov.au/geonetwork/srv/eng/catalog.search#/metadata/151280
- **Address:** `https://warehouse.ausseabed.gov.au/geoserver/ows?service=WCS&version=2.0.1&request=GetCoverage&coverageId=ausseabed__AusBathyTopo__Australia__Bathymetry__250m_2026_OV&format=image/tiff&subset=Long(144.60,145.10)&subset=Lat(-38.40,-37.80)`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** CC BY 4.0 (GA eCat record 151280: 'Creative Commons Attribution 4.0 International Licence')
- **Changes:** 2026 edition. **Runs late by:** not measured
- **Reply:** GeoTIFF float32, metres (negative below sea level), 0.0025 degree cells; axes Lat, Long. **Coverage:** Australia, -60 to -8, 92 to 172; Port Phillip and the Heads
- **Checked (live, 2026-12-04):** GetCoverage for the bay (144.60-145.10, -38.40 to -37.80): HTTP 200, 200 x 240 cells, 200 KB (main session 05:48 UTC). Bay centre -23.2 m, the Rip -23.1 m at this resolution, land up to 309 m. The whole-country zip (2,380,292,468 bytes) holds a deflated COG that cannot be read by range.
- **Watch for:** 250 m cells smooth the Rip, much deeper in its channel than 23 m, and the shipping channels. Finer Victorian grids (VCDEM 2021, the nearshore 20 m bathymetry, Port Phillip depth contours) come only by an emailed DataShare order.
- **Adapter:** Bake: one WCS request for the box, fill the DEM’s water nodata with it. Replaces `nsw-bathymetry-mosaic` (partial).

#### City of Melbourne building footprints 2023 (tiers with heights) (`com-building-footprints-2023`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/2023-building-footprints/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/2023-building-footprints/records ; /exports/{geojson|parquet|fgb|shp}`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft, 10,000 calls a day; exports uncapped
- **Licence:** CC BY 4.0 (dataset metadata license_url creativecommons.org/licenses/by/4.0/legalcode)
- **Changes:** captured May 2023 (2020 and 2018 editions also exist). **Runs late by:** not measured
- **Reply:** one row per tier: structure_id, footprint_type (Structure, Bridge, Jetty, Tram Stop, Train Platform, Tunnel…), roof_type, footprint_min_elevation and footprint_max_elevation (the tier, metres AHD), structure_min_elevation and structure_max_elevation (the whole building), footprint_extrusion, structure_extrusion, date_captured, geo_shape. **Coverage:** City of Melbourne: 41,701 tiers on 19,942 structures; 7,050 tiers on 2,738 structures in the CBD box, every one with heights
- **Checked (live, 2026-12-04):** Australia 108 (structure 900483): 7 tiers, structure base 2.4 m and top 318.9 m AHD, 316.5 m tall (main session 05:47 UTC). OSM in the same CBD box: 2,764 buildings, 390 with height and 790 with building:levels (survey).
- **Watch for:** The City of Melbourne only (about 37 km2); outside it OSM and Overture. Heights are absolute (AHD): subtract the ground. Three years old: towers finished since May 2023 are missing (the development activity monitor lists them). The Bolte Bridge deck is not in it; the West Gate span is (objectid 25323, top 61.5 m AHD).
- **Adapter:** Bake: inside the City of Melbourne extrude each tier from its own min to max elevation (AHD minus ground), replacing OSM and Overture there; this gives the CBD towers without the building-part work Sydney needed. Replaces `overture-buildings-sydney` (partial).

#### City of Melbourne development activity model footprints (`com-development-model-footprints`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/development-activity-model-footprints/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/development-activity-model-footprints/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft defaults
- **Licence:** CC BY 4.0 (dataset metadata license_url creativecommons.org/licenses/by/4.0/legalcode)
- **Changes:** periodic (modified November 2022; the SketchUp massing of the same model was updated 17 November 2026). **Runs late by:** not measured
- **Reply:** JSON records with footprint geometry and bldhgt_ahd (building height, AHD). **Coverage:** City of Melbourne: 1,274 projects
- **Checked (live, 2026-12-04):** 1,274 records listed with heights.
- **Watch for:** Planned and recent buildings as massing; pair with com-development-activity-monitor for status.
- **Adapter:** Bake: add buildings completed since the 2023 footprints, at bldhgt_ahd. New for Melbourne.

#### City of Melbourne feature lighting (`com-feature-lighting`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/feature-lighting-including-light-type-wattage-and-location/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/feature-lighting-including-light-type-wattage-and-location/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** static (2021). **Runs late by:** not measured
- **Reply:** JSON records: assetid, description, type, lamptype, lamprating (watts), lightmounting, ownership, conditionrating, locationdescription, geo_point_2d. **Coverage:** City of Melbourne: 5,836 lights
- **Checked (live, 2026-12-04):** 5,836 records.
- **Watch for:** Decorative lighting only (river esplanades, laneways, landmarks); the city’s ordinary street lamps are not published as positions.
- **Adapter:** Bake: night accents on landmarks and lanes; ordinary street lamps drawn along roads as Sydney does where poles are unknown. Replaces `cos-light-poles` (partial).

#### City of Melbourne trees (urban forest) (`com-trees`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/trees-with-species-and-dimensions-urban-forest/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/trees-with-species-and-dimensions-urban-forest/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** irregular (last refreshed 22 September 2025). **Runs late by:** not measured
- **Reply:** JSON records: com_id, common_name, scientific_name, genus, family, diameter_breast_height, year_planted, date_planted, age_description, useful_life_expectency, located_in, precinct, latitude, longitude. **Coverage:** City of Melbourne: 82,064 trees
- **Checked (live, 2026-12-04):** 82,064 records.
- **Watch for:** A year stale; no height field (use DBH and species to size). Other councils’ inventories were not found open.
- **Adapter:** Bake as cos-trees: place by species and size. Replaces `cos-trees` (equivalent).

#### OpenStreetMap Victoria extract (`osm-vic-extract`, verified)

- **Provider:** OpenStreetMap contributors / OpenStreetMap France. **Docs:** https://download.openstreetmap.fr/extracts/oceania/australia/
- **Address:** `https://download.openstreetmap.fr/extracts/oceania/australia/victoria-latest.osm.pbf`
- **Key:** None. **Cost:** Free. **Limits:** None published
- **Licence:** ODbL 1.0, attribution required
- **Changes:** Daily (state.txt timestamp 2026-12-03T00:45Z). **Runs late by:** not measured
- **Reply:** Streets, rail, land use, water, places, POIs (PBF). **Coverage:** Victoria (Geofabrik offers only all of Australia, 979,825,116 bytes)
- **Checked (live, 2026-12-04):** HEAD 200: 271,960,830 bytes, Last-Modified 3 December 2026 00:47 GMT (main session 05:46 UTC); daily (state.txt 2026-12-03T00:45Z).
- **Adapter:** Same bake step as osm-nsw-extract, new URL. Replaces `osm-nsw-extract` (equivalent).

#### Victorian Coastal DEM 2021 and Port Phillip bathymetry (DataShare) (`vic-coastal-dem-2021`, needs-key)

- **Provider:** Department of Energy, Environment and Climate Action. **Docs:** https://datashare.maps.vic.gov.au/
- **Address:** `DataShare order (VCDEM 2021 at 10 m and 2.5 m, nearshore bathymetry 20 m, Port Phillip depth contours)`
- **Key:** an order on DataShare with an email address; it will 'send you a link by email when it is ready to download'. **Cost:** free. **Limits:** n/a
- **Licence:** CC BY 4.0 (DataVic)
- **Changes:** static (2021). **Runs late by:** not measured
- **Reply:** raster and vector downloads. **Coverage:** Victoria’s coast and bays
- **Checked (docs, 2026-12-04):** Documentation only: DataShare's About page read; it says raster downloads 'will be introduced late in 2025'. No order placed.
- **Watch for:** A person has to order it, like ELVIS for Sydney.
- **Adapter:** Only if 250 m proves too coarse for the bay’s channels. Replaces `nsw-bathymetry-mosaic` (equivalent).

#### Vicmap Elevation DEM 10 m (bare earth, tiles) (`vicmap-elevation-dem-10m`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/dataset/vicmap-elevation-dem-10m
- **Address:** `https://tiles-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_10m_DEM/ImageServer/tile/{z}/{row}/{col}`
- **Key:** none. **Cost:** free. **Limits:** ArcGIS Online tile service defaults
- **Licence:** CC BY 4.0 (DataVic vicmap-elevation-dem-10m and Vicmap as a Service)
- **Changes:** static (built 2021, item modified May 2025). **Runs late by:** not measured
- **Reply:** LERC1 tiles (content-type image/lerc, header "CntZImage"), 257 x 257 float32, Web Mercator, maxZError 0.1; data to zoom 15 (16 answers 404); no exportImage (capabilities Image, TilesOnly, Tilemap). **Coverage:** Victoria; water is nodata (a Port Phillip tile is 70 bytes, all masked). 323 tiles cover the box at z13 (about 15 m), 1,292 at z14 (about 7.5 m)
- **Checked (live, 2026-12-04):** Tile 14/10053/14789 over the CBD: HTTP 200, 40,161 bytes, image/lerc (main session 05:46 UTC; the service's capabilities read Image,TilesOnly,Tilemap). Decoded by the survey: Eureka Tower base 1.75 m, Flinders Street Station 5.2 m, Melbourne Central 18.7 m, Parliament House 36.2 m; over the CBD block median 15.3 m, max 44.2 m, and no tower heights, so it is ground, not surface.
- **Watch for:** Described as 'hydrologically enforced', vertical accuracy '5m or better'; it updates the old Vicmap DTM 10 m, a bare-earth product. Needs a LERC1 decoder in the bake (a port of Esri's LercDecode.js works). The bay must be filled from bathymetry.
- **Adapter:** Bake: fetch z13 or z14 tiles over the box, decode LERC1, mosaic to the terrain grid; fill nodata water from ausbathytopo-250m-2026. Replaces `nsw-5m-elevation-imageserver` (equivalent).

#### Vicmap Elevation metropolitan contours and spot heights (1-5 m) (`vicmap-elevation-metro-contours`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/
- **Address:** `https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Elevation_METRO_1_to_5_metre/FeatureServer (layer 0 spot heights, layer 1 contours)`
- **Key:** none. **Cost:** free. **Limits:** ArcGIS Online defaults
- **Licence:** CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on this website is provided under a Creative Commons Attribution 4.0 international licence, except: any images… and content supplied by third parties'; DataVic lists the same
- **Changes:** static. **Runs late by:** not measured
- **Reply:** ArcGIS FeatureServer. **Coverage:** metropolitan Melbourne
- **Checked (live, 2026-12-04):** 113 spot heights in the CBD box.
- **Watch for:** An optional refinement of the 10 m DEM.
- **Adapter:** Optional: check or sharpen the terrain grid in the centre. New for Melbourne.

#### Vicmap Admin: local government areas (`vicmap-lgas`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/dataset/vicmap-admin-rest-api
- **Address:** `https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Admin/FeatureServer/9/query (LGA_POLYGON; layer 10 is the topographic version); geometry as a JSON envelope {"xmin":…,"spatialReference":{"wkid":4326}} with inSR=4326 (the plain "xmin,ymin,xmax,ymax" form answers 400)`
- **Key:** none. **Cost:** free. **Limits:** ArcGIS Online defaults
- **Licence:** CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on this website is provided under a Creative Commons Attribution 4.0 international licence, except: any images… and content supplied by third parties'; DataVic lists the same
- **Changes:** weekly. **Runs late by:** not measured
- **Reply:** ArcGIS FeatureServer: lga_name ('MELBOURNE'), lga_official_name ('MELBOURNE CITY'). **Coverage:** Victoria; 31 LGAs intersect the box, including Greater Geelong and Cardinia at its edges
- **Checked (live, 2026-12-04):** Count query: 31 (main session, 05:46 UTC).
- **Adapter:** Same bake step, layer 9. Replaces `nsw-suburbs-lgas` (equivalent).

#### Vicmap Admin: localities (suburbs) (`vicmap-localities`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/dataset/vicmap-admin-rest-api
- **Address:** `https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Admin/FeatureServer/11/query (LOCALITY_POLYGON, aligned to property; layer 12 is the topographic version); geometry as a JSON envelope {"xmin":…,"spatialReference":{"wkid":4326}} with inSR=4326 (the plain "xmin,ymin,xmax,ymax" form answers 400)`
- **Key:** none. **Cost:** free. **Limits:** ArcGIS Online defaults; 2,000 features a page
- **Licence:** CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on this website is provided under a Creative Commons Attribution 4.0 international licence, except: any images… and content supplied by third parties'; DataVic lists the same
- **Changes:** weekly (layer last edited about 23 November 2026). **Runs late by:** not measured
- **Reply:** ArcGIS FeatureServer, GeoJSON out: locality_name (UPPER CASE, e.g. SOUTHBANK), gazetted_locality_name, vicnames_id, pfi, ufi; maxRecordCount 2000. **Coverage:** Victoria; 412 localities intersect the box
- **Checked (live, 2026-12-04):** Count query with the JSON envelope and inSR=4326: 412 (main session, 05:46 UTC). The survey fetched MELBOURNE, SOUTHBANK and DOCKLANDS as GeoJSON.
- **Watch for:** Names are upper case: title-case them for labels. Localities, not the looser everyday "suburbs" (Southbank and Docklands are separate localities).
- **Adapter:** Bake step like nsw-suburbs-lgas, with the JSON envelope and paging by 2,000. Replaces `nsw-suburbs-lgas` (equivalent).

#### Vicmap Transport road network (bridges) (`vicmap-transport-bridges`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/
- **Address:** `https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Transport/FeatureServer/1 (TR_ROAD)`
- **Key:** none. **Cost:** free. **Limits:** ArcGIS Online defaults
- **Licence:** CC BY 4.0: the ArcGIS items' licence text, 'Vicmap data on this website is provided under a Creative Commons Attribution 4.0 international licence, except: any images… and content supplied by third parties'; DataVic lists the same
- **Changes:** weekly. **Runs late by:** not measured
- **Reply:** road segments with construction_type codes (11 conventional bridge, 4 foot bridge, 10 viaduct…) and structure_name ('BOLTE BRIDGE'); no heights. **Coverage:** Victoria
- **Checked (live, 2026-12-04):** Queried by the survey; structure names and construction types present.
- **Watch for:** No deck or clearance heights: take the big bridges’ from the City of Melbourne footprints or by hand (see City facts).
- **Adapter:** Bake: mark bridge segments for the road renderer, as the NSW crossings. Replaces `nsw-transport-theme-crossings` (equivalent).

#### Vicmap Vegetation: urban trees with heights (`vicmap-tree-urban`, verified)

- **Provider:** Department of Transport and Planning (Vicmap). **Docs:** https://discover.data.vic.gov.au/dataset/vicmap-vegetation-tree-urban-point
- **Address:** `https://opendata.maps.vic.gov.au/geoserver/wfs typeNames=open-data-platform:tree_urban (CSV, pages of 5,000; the whole map fetched so); also https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Vegetation_Tree_Urban/FeatureServer/0/query (pages of 2,000; envelope queries over large areas answer 400)`
- **Key:** none. **Cost:** free. **Limits:** none stated; fetched one request at a time, half a second apart, without a refusal
- **Licence:** CC BY 4.0 ('Creative Commons Attribution 4.0 International' on DataVic's record, read 5 December 2026; the same in the ISO metadata and the ArcGIS items). The record names no attribution, so DataVic's default applies: '© Department of Transport and Planning, licensed for re-use under CC BY 4.0', with the changes said
- **Changes:** static (made December 2021). **Runs late by:** not measured
- **Reply:** points: height_m, canopy_radius_m, canopy_x_m, canopy_y_m, dense_canopy, source and height dates (heights from 2017-18 LiDAR, positions from 2019 imagery), ufi. **Coverage:** Victoria's urban areas: 11,344,005 trees; 6,836,772 inside Melbourne's map, on 93% of its land (no extent is published: it is derived from the points)
- **Checked (live, 2026-12-05):** the whole map fetched by the WFS as CSV: 1,435 requests, 592,655,933 bytes, 42 minutes, no retry; 6,836,772 points read once (the WFS counts 6,837,111 in the box). Heights -4.1 to 181.4 m, median 6.9 m; 98.0% between 1 and 81 m.
- **Watch for:** Machine-learned (F1 score 78% per the description): some trees missed or doubled. Heights from 2017-18, crowns from 2019. Some tall points are not trees (beside the CBD's towers, on the gorges' sides).
- **Adapter:** Bake: every tree it found, 1 to 81 m tall, as Melbourne's aerial survey, with `TREE_COVER` for where it reaches (`tools/bake/cities/vicmap_trees.py`; `docs/natural-world/handoff-vicmap-aerial.md`); heights lent to council trees within 3 m. Replaces `meta-canopy-height-1m` (partial).

### Transit

#### Victorian public transport timetable (static GTFS) (`ptv-gtfs-schedule`, verified)

- **Provider:** Department of Transport and Planning (Public Transport Victoria). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-schedule
- **Address:** `https://data.ptv.vic.gov.au/downloads/gtfs.zip (274,884,095 bytes, Last-Modified 3 Dec 2026 01:15 GMT; the portal’s CKAN download URL serves an older, larger build: 294,363,511 bytes, 28 Nov 2026)`
- **Key:** none. **Cost:** free. **Limits:** none stated; Range requests supported (Accept-Ranges: bytes)
- **Licence:** CC BY 4.0 (portal dataset licence; Open Data Platform Terms of Use clause 3.4)
- **Changes:** 'weekly or as needed' (portal); the newest build was a day old. **Runs late by:** not measured
- **Reply:** ZIP of folders, each holding its own deflated google_transit.zip (ZIP64): 1 Regional Train, 2 Metro Train, 3 Tram, 4 Metro Bus and regional town bus, 5 Regional Coach, 6 Regional Bus, 10 Interstate, 11 SkyBus. Inside each: agency, calendar, calendar_dates, routes, stops, trips, stop_times, shapes (.txt); some files start with a UTF-8 BOM. **Coverage:** every public transport service in Victoria, a rolling 30 days ahead
- **Checked (live, 2026-12-04):** HEAD and Range reads only (the zip was never kept): central directory read; folder 11 (SkyBus, 163 KB) read whole; routes.txt read from folders 2, 3 and 4 by partly inflating each member. route_type: metro train 400 (35 routes, including '-R' replacement-bus twins also typed 400), tram 0 (24), bus 3 (546) and 701 (200), SkyBus 3. Id shapes: route aus:vic:vic-02-ALM:, aus:vic:vic-03-109:, 14-200-aus-1, 11-SKY-vpt-1; trip 1.T0.11-box-vpt-1.1.H. Every mode read has shapes.txt (metro train 88 MB, tram 38 MB, bus 90 MB uncompressed). Main-session HEAD at 05:30 UTC confirmed size and date.
- **Watch for:** Nested zips: unpack twice. Not read: stops, trips and stop_times for folders 1-6 and 10 (behind tens of MB of shapes), and folders 1, 5, 6 and 10 at all; their labels are from the central directory. Replacement buses share route_type 400 with trains: tell them apart by the '-R' route id suffix. route_type 701 is not in the base GTFS spec (an extended 'regional bus' type).
- **Adapter:** Bake step like tfnsw-gtfs: download, unpack the outer zip and each inner google_transit.zip, keep folders 2, 3, 4 and 11 (plus 1 and 6 for V/Line and regional buses entering the box), clip stops to the box, build route lines from shapes. Strip BOMs. Fixtures: the SkyBus files and three routes.txt. Replaces `tfnsw-gtfs` (equivalent).

#### PTV Timetable API v3 (departures, disruptions, runs) (`ptv-timetable-api-v3`, needs-key)

- **Provider:** Department of Transport and Planning (Public Transport Victoria). **Docs:** https://www.vic.gov.au/public-transport-timetable-api
- **Address:** `https://timetableapi.ptv.vic.gov.au/v3/ (swagger: https://timetableapi.ptv.vic.gov.au/swagger/docs/v3)`
- **Key:** developer id and key, by email: the guide says to write to PTV's API key request address with the subject 'PTV Timetable API – request for key'. Every request carries devid and a signature: HMAC-SHA1 of the path and query (devid included), keyed with the key, hex upper-case, appended as &signature=. Keys unused for 3 months may be disabled. **Cost:** free. **Limits:** none published
- **Licence:** CC BY 4.0: 'The PTV Timetable API Data is licensed under a Creative Commons Attribution 4.0 International Licence', with the attribution wording given in the guide
- **Changes:** real time (estimated departures, disruptions as published). **Runs late by:** not measured
- **Reply:** JSON: departures (scheduled and estimated), disruptions by mode (including regional coach and bus, with route_id and route_gtfs_id), runs with vehicle_position for some buses and metro trains, stops, routes. **Coverage:** all Victorian public transport
- **Checked (live, 2026-12-04):** HTTP 403 text/html from awselb/2.0 without a signature. Calls, fields and licence from the guide and the swagger file (documentation only).
- **Watch for:** The key comes by email from a person, not a sign-up form, so it takes days. Signing is fiddly but documented. The newer GTFS-R feeds cover positions and trip updates; this API is worth it for bus and coach disruptions and for departures boards.
- **Adapter:** Small signed-request helper (HMAC-SHA1 over path+query); departures for a few stops (Flinders Street, Southern Cross, Melbourne Central), disruptions for all modes as the bus and coach alert source that tv-gtfsr-alerts lacks. Replaces `tfnsw-trip-planner-departures` (equivalent).

#### Service alerts for metro train and tram (GTFS-R) (`tv-gtfsr-alerts`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/metro/service-alerts and https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/tram/service-alerts`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** as the positions
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** near real time (portal). **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf (Alert entities). **Coverage:** metro trains and trams only, as documented
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages. bus/service-alerts and vline/service-alerts also answer 401, not 404: the routes exist but are not documented.
- **Watch for:** Only two modes documented. Bus, coach and V/Line disruptions come through the PTV Timetable API’s disruptions call (ptv-timetable-api-v3) until the other two alert paths are documented.
- **Adapter:** Same Alert decoding as tfnsw-alerts; try the two undocumented paths once a key is held and record what they return. Replaces `tfnsw-alerts` (equivalent).

#### Bus vehicle positions, metropolitan and regional (GTFS-R) (`tv-gtfsr-bus`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/bus/vehicle-positions`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free (the portal: data available "at no cost"). **Limits:** dataset page: '24 calls per 60 seconds' per mode; resource pages: '20-27 calls per minute', 30 s cache at the gateway
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** near real time (portal). **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf FeedMessage (VehiclePosition entities); no JSON form. **Coverage:** Every metropolitan and regional bus in Victoria (released 22 October 2025); clip to the box
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Statewide: clip to the box before anything else. Bus routes are route_type 3 and 701 in the static GTFS.
- **Adapter:** Same decoder; drop vehicles outside the box; join to the static bus routes (546 of type 3, 200 of type 701). Replaces `tfnsw-buses` (equivalent).

#### Metro Trains Melbourne vehicle positions (GTFS-R) (`tv-gtfsr-metro-train`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/metro/vehicle-positions`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free (the portal: data available "at no cost"). **Limits:** dataset page: '24 calls per 60 seconds' per mode; resource pages: '20-27 calls per minute', 30 s cache at the gateway
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** near real time (portal); poll every 30 s, the gateway caches 30 s. **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf FeedMessage (VehiclePosition entities); no JSON form. **Coverage:** Metro Trains Melbourne, the 16 suburban lines (and the City Loop)
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Positions documented, not seen. Sydney has two train feeds (Sydney Trains and Metro); Melbourne has one suburban network, so both Sydney ids map here.
- **Adapter:** Same GTFS-R protobuf decoder as tfnsw-trains; join trip and route ids to ptv-gtfs-schedule (route ids there look like aus:vic:vic-02-ALM: — whether the realtime ids match is not yet known). Header KeyId instead of TfNSW’s Authorization: apikey. Replaces `tfnsw-trains`, `tfnsw-metro` (equivalent).

#### Yarra Trams vehicle positions (GTFS-R) (`tv-gtfsr-tram`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/tram/vehicle-positions`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free (the portal: data available "at no cost"). **Limits:** dataset page: '24 calls per 60 seconds' per mode; resource pages: '20-27 calls per minute', 30 s cache at the gateway
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** 'Every 60 seconds' (portal). **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf FeedMessage (VehiclePosition entities); no JSON form. **Coverage:** Yarra Trams, 24 routes
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Yarra Trams long lacked positions; the portal now lists them. A portal news item of 29 September 2025: route_id added, occupancy removed 'until a later date', stop_id given only while a tram is at a stop (documentation only).
- **Adapter:** Same decoder; trams are route_type 0 in the static GTFS. Poll each minute. Replaces `tfnsw-lightrail` (equivalent).

#### Trip updates for metro train, tram, bus and V/Line (GTFS-R) (`tv-gtfsr-trip-updates`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/{metro|tram|bus|vline}/trip-updates`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** as the positions: about 24 calls a minute per mode, 30 s cache
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** near real time (portal). **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf (TripUpdate entities). **Coverage:** the four modes, statewide
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Metro trip updates 'doesn't include train replacement buses ... and platform information' (portal). The tram feed dropped its delay field (portal news, documentation only).
- **Adapter:** Same decoder as tfnsw-gtfsr-trip-updates; four requests instead of one per mode group. Replaces `tfnsw-gtfsr-trip-updates` (equivalent).

#### V/Line regional train positions (GTFS-R) (`tv-gtfsr-vline`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/dataset/gtfs-realtime
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1/vline/vehicle-positions`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free (the portal: data available "at no cost"). **Limits:** dataset page: '24 calls per 60 seconds' per mode; resource pages: '20-27 calls per minute', 30 s cache at the gateway
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** near real time (portal). **Runs late by:** not measured
- **Reply:** GTFS-realtime protobuf FeedMessage (VehiclePosition entities); no JSON form. **Coverage:** V/Line trains statewide, no coaches (released 7 October 2025)
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Trains only: V/Line coaches have no positions. Inside the map only the inner ends of the Geelong, Ballarat, Bendigo, Seymour, Traralgon lines show.
- **Adapter:** Same decoder; clip to the box. Replaces `tfnsw-regional` (equivalent).

#### Annual metropolitan train station entries (`tv-metro-station-entries`, verified)

- **Provider:** Department of Transport and Planning. **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `CSV resource of the station entries dataset (FY24-25)`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0
- **Changes:** annual. **Runs late by:** not measured
- **Reply:** CSV (BOM): Fin_year, Stop_ID, Stop_name, Stop_lat, Stop_long, Pax_annual, Pax_weekday, Pax_norm_weekday, Pax_sch_hol_weekday, Pax_Saturday, Pax_Sunday, and five time-of-day bands. **Coverage:** 222 metropolitan stations
- **Checked (live, 2026-12-04):** Downloaded; FY24-25, 222 stations with coordinates. A regional equivalent is listed.
- **Watch for:** Annual estimates rounded to 50.
- **Adapter:** Bake: weight station markers by Pax_norm_weekday; join to GTFS stops by Stop_ID. Replaces `tfnsw-station-entries-exits` (equivalent).

#### Monthly public transport patronage by mode (`tv-monthly-patronage-by-mode`, verified)

- **Provider:** Department of Transport and Planning. **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `CSV resource of the monthly patronage dataset (found with package_show)`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0
- **Changes:** advertised monthly with a two-month lag. **Runs late by:** newest row June 2026: about five months behind
- **Reply:** CSV: Year, Month, Month name, Metropolitan train, Metropolitan tram (trailing space in the header), Metropolitan bus, V/Line train, V/Line coach, Regional bus. **Coverage:** Victoria by mode
- **Checked (live, 2026-12-04):** Downloaded; January 2026: 14.3 million metropolitan train trips, 12.5 million tram, 7.6 million bus.
- **Watch for:** Months behind its own schedule. Header 'Metropolitan tram ' has a trailing space.
- **Adapter:** Bake-time CSV read for a context line ("x million tram trips in June"); trim header names. Replaces `tfnsw-opal-trips-monthly` (equivalent).

#### Transport Victoria open data portal catalogue (CKAN) (`tv-open-data-portal-catalogue`, verified)

- **Provider:** Department of Transport and Planning. **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `https://opendata.transport.vic.gov.au/api/3/action/package_list ; package_show?id=…`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** catalogue metadata; datasets CC BY 4.0 unless marked (bluetooth travel times are CC BY-NC 4.0)
- **Changes:** as datasets change. **Runs late by:** not measured
- **Reply:** CKAN action API JSON. **Coverage:** 40 datasets (4 December 2026)
- **Checked (live, 2026-12-04):** package_list answered 40 dataset names; package_show gave resource URLs and modified dates.
- **Watch for:** The portal’s CKAN download URL for gtfs.zip lags the data.ptv.vic.gov.au copy by days.
- **Adapter:** None at run time; use it in the bake to find the newest resource of a monthly dataset. Replaces `tfnsw-open-data-hub-catalogue` (equivalent).

### Roads, parking and street counts

#### City of Melbourne on-street parking bay sensors (`com-parking-bay-sensors`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/on-street-parking-bay-sensors/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/on-street-parking-bay-sensors/records?limit=100 (or /exports/json for all 6,324 rows in one call)`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client (X-RateLimit-Limit 10000, reset at 00:00 UTC); records endpoint pages 100 rows, exports have no cap
- **Licence:** CC BY 4.0 (each dataset's metadata: license 'CC BY', license_url creativecommons.org/licenses/by/4.0); attribute City of Melbourne
- **Changes:** dataset republished every few minutes (lastupdated 6 s before one fetch); individual bays change as cars come and go. **Runs late by:** newest status_timestamp 2.5 min before the fetch; 1,947 bays changed in the past hour, 3,148 in the past day, the rest older (the oldest 2022)
- **Reply:** JSON records: kerbsideid (int), zone_number (int), status_description (Present | Unoccupied), status_timestamp and lastupdated (ISO UTC), location {lat, lon}. **Coverage:** City of Melbourne (CBD, Southbank, Docklands, Carlton, North and West Melbourne): 6,324 in-ground sensors
- **Checked (live, 2026-12-04):** HTTP 200; 6,324 records (2,841 Present, 3,483 Unoccupied) at 16:13 AEDT; aggregate queries (group_by, count, where status_timestamp >= now(hours=-1)) work.
- **Watch for:** About half the sensors have not reported for a day or more (relay outages, removed bays): show a bay's state only when its status_timestamp is recent. Restrictions and prices are in other datasets (on-street-car-park-bay-restrictions, joined by kerbsideid or zone). Occupancy of a bay is not personal data, but no plate or duration is given either.
- **Adapter:** New adapter: one export call every 2-5 min; aggregate to occupancy per block or street segment (or draw bays as dots coloured by state), counting only bays reported within the last few hours. Fits the parking layer as a gauge per zone. Replaces `tfnsw-carpark-api` (partial).

#### City of Melbourne pedestrian counts per hour since 2009 (`com-pedestrian-hourly`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-monthly-counts-per-hour/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian-counting-system-monthly-counts-per-hour/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client (X-RateLimit-Limit 10000, reset at 00:00 UTC); records endpoint pages 100 rows, exports have no cap
- **Licence:** CC BY 4.0 (each dataset's metadata: license 'CC BY', license_url creativecommons.org/licenses/by/4.0); attribute City of Melbourne
- **Changes:** described as monthly, but processed daily (data_processed 2026-12-03T16:36Z). **Runs late by:** complete through 2 December; 3 December held only hours 0-3 when read at 16:13 AEDT on 4 December (about a day behind)
- **Reply:** JSON records: id, location_id, sensing_date, hourday (0-23), direction_1, direction_2, pedestriancount, sensor_name, location {lat, lon}. **Coverage:** City of Melbourne, 1,632,898 rows
- **Checked (live, 2026-12-04):** HTTP 200; group_by sensing_date gave 2,222 rows and 982,869 people on 2 December, 920,238 on 1 December.
- **Watch for:** A day behind: a baseline, not a live layer.
- **Adapter:** Baseline for com-pedestrian-past-hour: once a day, the mean count per sensor, weekday and hour over the last eight weeks, via an aggregate query rather than downloading rows. New for Melbourne.

#### City of Melbourne pedestrian counts, per minute, recent hours (`com-pedestrian-past-hour`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/pedestrian-counting-system-past-hour-counts-per-minute/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian-counting-system-past-hour-counts-per-minute/records?order_by=sensing_datetime%20desc&limit=100; sensor positions from https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian-counting-system-sensor-locations/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client (X-RateLimit-Limit 10000, reset at 00:00 UTC); records endpoint pages 100 rows, exports have no cap
- **Licence:** CC BY 4.0 (each dataset's metadata: license 'CC BY', license_url creativecommons.org/licenses/by/4.0); attribute City of Melbourne
- **Changes:** 'updated every 15 minutes' (dataset description); the table held 13:55-04:25 UTC, about 15 hours, 31,018 rows. **Runs late by:** newest minute 48 min before the fetch (04:25 UTC read at 05:13 UTC)
- **Reply:** JSON records: location_id, sensing_datetime (ISO UTC, minute), sensing_date, sensing_time (local HH:MM), direction_1, direction_2, total_of_directions. Locations dataset: location_id, sensor_description, sensor_name, installation_date, status (A active), direction_1/2 (North, South...), latitude, longitude. **Coverage:** 99 sensors reporting in the window, 134 sites listed, City of Melbourne
- **Checked (live, 2026-12-04):** HTTP 200; newest sensing_datetime 2026-12-04T04:25Z, 99 distinct sensors; minute rows exist only when someone passed.
- **Watch for:** Not real time: about three quarters of an hour behind. Rows exist only for minutes with a count, so a missing minute is zero, not a gap. The description warns that sensors 67, 68 and 69 duplicate rows (a 2020 note still shown). Pedestrian.melbourne.vic.gov.au draws the same counts.
- **Adapter:** New adapter: every 15 min, sum the newest complete quarter-hour per location_id, join to the sensor locations (fetched daily), show each sensor as a gauge (people per hour, both directions) and compare with the same hour in the hourly history (com-pedestrian-hourly) for an unusually busy or quiet street. New for Melbourne.

#### City of Melbourne transport activity counts (AI road survey sensors) (`com-transport-activity-counts`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/transport-activity-counts/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/transport-activity-counts/records?order_by=datetime%20desc`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client (X-RateLimit-Limit 10000, reset at 00:00 UTC); records endpoint pages 100 rows, exports have no cap
- **Licence:** CC BY 4.0 (each dataset's metadata: license 'CC BY', license_url creativecommons.org/licenses/by/4.0); attribute City of Melbourne
- **Changes:** 'updated hourly' (description); data_processed 04:28 UTC. **Runs late by:** newest hour 03:00 UTC when read at 05:13 UTC (one to two hours behind)
- **Reply:** JSON records, one per count line per hour: countlineid, countlinename (S07_WilliamSt_road_bn003), countlinedirection, sensorid, datetime (ISO UTC, hour), classcounts_pedestrian, _cyclist, _escooter, _motorbike, _car, _van, _bus, _truck, _rigid, _minibus, _taxi, _emergency_van, _emergency_car, _fire_engine, geometry (GeometryCollection of the count line and a point) and geo_point_2d. **Coverage:** City of Melbourne: 57 sensors and 196 count lines active in the last two days; 1,176,651 rows (rolling 12 months)
- **Checked (live, 2026-12-04):** HTTP 200; newest rows for 2026-12-04T03:00Z (William St: 30 cars, 7 vans, 2 rigid trucks, 1 motorbike, 1 taxi in the hour).
- **Watch for:** Rows since about 1 November 2026 have geometry and geo_point_2d null; 219 count lines carry geometry in older rows, so positions must be joined by countlineid from history. Counts by computer vision; the description says no images or personal data are kept. Emergency vehicle classes exist: show them only as hourly totals.
- **Adapter:** New adapter: hourly, the newest hour per count line; positions from a one-off query of count lines with geometry (cache for a month). Show cyclists, scooters, cars and people per line; a bike-count layer Sydney never had live. Replaces `tfnsw-traffic-volume-counts` (partial).

#### Bluetooth travel times on arterial roads (`tv-bluetooth-travel-time`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/roads/bluetooth-travel-time/v1/links_geometry and sibling paths`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** see the portal
- **Licence:** CC BY-NC 4.0 (non-commercial), unlike the rest of the portal
- **Changes:** near real time (portal). **Runs late by:** not measured
- **Reply:** JSON / GeoJSON. **Coverage:** Melbourne arterial roads
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** Non-commercial licence: acceptable for a small non-commercial experiment (as DATA_LICENSES.md treats Open-Meteo), but it must go if the site ever earns money.
- **Adapter:** Optional arterial layer after the freeway one; same colouring. New for Melbourne.

#### Freeway travel times (live congestion) (`tv-freeway-travel-time`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/roads/traffic/freeway-travel-time/v1/traffic (every 30 s) and …/v1/gis (segment geometry, every 12 h)`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** 5 calls a minute (portal)
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** 30 seconds. **Runs late by:** not measured
- **Reply:** GeoJSON. **Coverage:** Melbourne’s freeways (segments come from the gis call; not seen)
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** The documentation PDFs sit on a host that no longer resolves; fields will have to be read from the first reply.
- **Adapter:** Colour freeway segments by travel time against free flow; the open, official answer to the TomTom and HERE flow layers. New for Melbourne.

#### Planned road disruptions v1 (roadworks and events) (`tv-planned-disruptions-road`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `https://api.opendata.transport.vic.gov.au/opendata/roads/disruptions/planned/v1/?format=GeoJson (format is required: GeoJson, GeoJsonPoint or GeoJsonLine)`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** conflicting: dataset page 20 calls a minute, paged by page and limit, refreshed every 30 min; OpenAPI file 10 calls a minute, 10-minute cache, at most 1,000 records, paged by a NextPageToken request header
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** every 30 minutes (portal). **Runs late by:** not measured
- **Reply:** GeoJSON. **Coverage:** Victorian roads
- **Checked (live, 2026-12-04):** HTTP 401 without a key (application/soap+xml SOAP fault MessageBlocked, 660 bytes; www-authenticate names KeyId). Unknown paths answer 404 in the same shape, so a 401 shows the route exists. Fields and refresh below are from the portal’s dataset pages.
- **Watch for:** The documentation PDF linked from the portal answers 409 PublicAccessNotPermitted. The two paging schemes disagree; try both once a key is held.
- **Adapter:** Second request alongside the unplanned feed for roadworks and events; or take both from victraffic-disruptions without a key. Replaces `tfnsw-live-traffic-hazards-api` (partial).

#### Traffic signal volume counts (SCATS, 15 minutes) (`tv-traffic-signal-volume`, verified)

- **Provider:** Department of Transport and Planning. **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `monthly ZIP resource of the traffic signal volume dataset, holding VSDATA_YYYYMMDD.csv per day`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0
- **Changes:** advertised daily. **Runs late by:** Last-Modified 24 November; newest day 23 November: 10 days behind
- **Reply:** CSV: NB_SCATS_SITE, QT_INTERVAL_COUNT, NB_DETECTOR, V00..V95 (96 fifteen-minute counts), then totals. **Coverage:** signalised intersection detectors across Victoria
- **Checked (live, 2026-12-04):** Downloaded the monthly zip; read one day (10 November).
- **Watch for:** No coordinates in the counts: positions have to come from a separate site list (the portal lists traffic signal sites; not checked). Days behind, so a baseline, not a live layer.
- **Adapter:** Bake: typical 15-minute volumes by site and weekday, joined to the site list for positions; the live layer then shows "usual traffic now" as Sydney does from its counts. Replaces `tfnsw-traffic-volume-counts` (equivalent).

#### Unplanned road disruptions v3 (`tv-unplanned-disruptions-road`, needs-key)

- **Provider:** Department of Transport and Planning (Transport Victoria open data). **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `https://api.opendata.transport.vic.gov.au/api/opendata/roads/disruptions/unplanned/v3?page=&limit= (note the /api prefix: without it the gateway answers 404)`
- **Key:** free Transport Victoria open data key, sent as the header KeyId (the gateway's 401 says 'Failed to find key field: KeyId'; the portal writes it KeyID, the same header). Older OpenAPI files still say Ocp-Apim-Subscription-Key or ?subscription-key=: leftovers from the Data Exchange Platform, closed 30 September 2025. Ignore them. **Cost:** free. **Limits:** '20 calls per 60 seconds' (portal)
- **Licence:** CC BY 4.0. Open Data Platform Terms of Use, clause 3.4: 'You are authorised to copy, distribute and adapt the Datasets in accordance with the Creative Commons Attribution 4.0 International licence'; clause 1.3(i) forbids affecting the platform's performance. https://edge.sitecorecloud.io/stategovern4aea-multisite-production-6909/media/Project/ODATA/Open-Data-Platform---Terms-of-Use-PUBLISHED.pdf
- **Changes:** 'refreshed every 60 seconds' (portal). **Runs late by:** not measured
- **Reply:** JSON {meta, data: GeoJSON FeatureCollection of Point and LineString, links}; properties include eventType, impact {direction, impactType}, status, created, lastUpdated, nextUpdateDue, endTime, source (RID or TowAllocation), reference; parent incidents with child impacts. **Coverage:** Victorian roads
- **Checked (live, 2026-12-04):** HTTP 401 on /api/opendata/roads/disruptions/unplanned/v3 (route exists) and 404 without /api, both seen from the main session at 05:30 UTC. Fields from the OpenAPI file (documentation only).
- **Watch for:** Includes tow-truck allocations (source TowAllocation): they are crash clearances, keep only road and suburb. The keyless VicTraffic feed (victraffic-disruptions) carries the same Victorian items.
- **Adapter:** GeoJSON already: page through, keep features in the box, map eventType and impactType to the hazard kinds livetraffic-hazards uses. Replaces `tfnsw-live-traffic-hazards-api` (equivalent).

#### Victoria road crash data (`vic-road-crash-data`, verified)

- **Provider:** Department of Transport and Planning. **Docs:** https://opendata.transport.vic.gov.au/
- **Address:** `CSV tables of the road crash dataset (accident.csv, node.csv, person.csv, vehicle.csv and others)`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0
- **Changes:** monthly. **Runs late by:** about seven months behind; Last-Modified 9 November 2026
- **Reply:** CSV: accident.csv (ACCIDENT_NO, ACCIDENT_DATE, ACCIDENT_TIME, ACCIDENT_TYPE_DESC, DCA_DESC, LIGHT_CONDITION, NODE_ID, counts, SEVERITY, SPEED_ZONE...) joined to node.csv (NODE_ID, LGA_NAME, LATITUDE, LONGITUDE, POSTCODE_CRASH). **Coverage:** Victoria, reported injury crashes since 2012
- **Checked (live, 2026-12-04):** Downloaded; accident and node tables join on ACCIDENT_NO and NODE_ID.
- **Watch for:** Person and vehicle tables hold ages and sexes: use the accident and node tables only, and aggregate.
- **Adapter:** Bake: crash counts by node for a quiet context layer, as nsw-crash-data. Replaces `nsw-crash-data` (equivalent).

#### Servo Saver Public API (Victorian fuel prices) (`vic-servo-saver-api`, needs-key)

- **Provider:** Service Victoria. **Docs:** https://service.vic.gov.au/find-services/transport-and-driving/servo-saver/help-centre/servo-saver-public-api
- **Address:** `not published before registration (application form: https://service.vic.gov.au/find-services/transport-and-driving/servo-saver/help-centre/servo-saver-public-api/apply-for-servo-saver-public-api)`
- **Key:** registration with Service Victoria by application; credentials issued after approval. **Cost:** free (no cost stated). **Limits:** not published
- **Licence:** CC BY 4.0 (data.vic dataset servo-saver-public-api, read through its CKAN API)
- **Changes:** prices delayed by 24 hours (Service Victoria document, documentation only). **Runs late by:** not measured
- **Reply:** JSON (Service Victoria API document, version 1.0 of 7 October 2025, seen only as a search summary). **Coverage:** every registered service station in Victoria
- **Checked (docs, 2026-12-04):** Documentation only: data.vic package_show read: licence CC BY 4.0, one resource linking to the application form; the API itself not seen.
- **Watch for:** Prices a day old, unlike NSW FuelCheck which is live; RACV’s 2025 submission argued for real-time access. An application, not a sign-up.
- **Adapter:** Once registered: daily read of prices for stations in the box; a quiet "unleaded from x c/L" context line rather than a live layer. Replaces `fuelcheck-api` (equivalent).

#### VicTraffic map feed (unplanned and planned disruptions, no key) (`victraffic-disruptions`, verified)

- **Provider:** Department of Transport and Planning (VicTraffic). **Docs:** https://traffic.transport.vic.gov.au/
- **Address:** `https://api.traffic.transport.vic.gov.au/disruptions?baselineId=0&lastSeenId=0&cursor=0 (snapshot; follow meta.cursor until -1); ?baselineId=<state.id>&lastSeenId=<meta.lastSeen>&cursor=0 for changes since`
- **Key:** none. **Cost:** free. **Limits:** none stated; Cloudflare-cached (cf-cache-status HIT, age 8 s)
- **Licence:** None published: the API host has no terms page and no robots.txt; transport.vic.gov.au answers plain clients with a Cloudflare challenge, so the department’s site copyright page could not be read. The Victorian items are the same records the CC BY 4.0 portal APIs publish.
- **Changes:** the VicTraffic site polls every 60 s (or opens a WebSocket); Last-Modified on a 30 s boundary. **Runs late by:** snapshot baseline about 45 min old; newest change 51 s old (survey); a main-session fetch at 05:30 UTC carried Last-Modified 8 s earlier
- **Reply:** JSON {state: {ts, id, items: {key: {source, id, added (epoch ms), hash, data}}}, changes: [{type add|change|delete, sysId, id, ts}], meta: {lastSeen, cursor, total, chunkTotal}}. data: id, type, location [lon, lat], geolinesSet (encoded polylines, precision 5, longitude first), isPolygon, kind (Unplanned, Planned...), status, start, end, eventType, eventSubtype, impactType, closedRoadName, from, to, direction, description, sesRegion, localGovernmentArea, updated (ISO Z), source, orgName, orgContact, orgWebsite. **Coverage:** Victoria (sources vp-t0 planned, vu-t0 unplanned from RID and tow allocations, DPF forest-road closures) and also NSW and SA items near the borders
- **Checked (live, 2026-12-04):** HTTP 200, 428,557 bytes gzip, 2,000 items in the first page of 18,398 (meta.total) at 05:30 UTC from the main session; the survey counted 988 of 2,000 page-one items and 108 of 213 changes inside the box. Found in the VicTraffic page’s own script and its Content-Security-Policy connect-src, not by getting round any wall.
- **Watch for:** Undocumented, the site’s own back end: it may change without notice, and its terms are unknown, so prefer the keyed portal API once a key is held and ask DTP about this one. About 10 pages of 2,000 for a full snapshot, ordered oldest first; then deltas are small. 39 items have location [0, 0]: drop them. orgContact holds phone numbers: never keep. Long-running items (a fire track closed since 2024) dominate: filter by kind and recency.
- **Adapter:** Keyless stand-in until the portal key arrives: fetch the snapshot at start (10 pages), then a delta each minute; keep items in the box with a real location; decode geolinesSet (polyline precision 5, lon first) for closures; map kind, eventType and impactType to livetraffic-hazards’ categories; drop orgContact. Replaces `livetraffic-hazards`, `livetraffic-all-features-public` (equivalent).

### Civic and emergencies

#### City of Casey planning permit applications register (`casey-planning-register`, verified)

- **Provider:** City of Casey. **Docs:** https://data.casey.vic.gov.au/explore/dataset/planning-permit-applications-register-only/information/
- **Address:** `https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets/planning-permit-applications-register-only/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft default for anonymous clients
- **Licence:** Metadata says 'CC BY 3'; data.vic lists it as 'other-open'
- **Changes:** daily. **Runs late by:** newest lodged 1 December 2026
- **Reply:** Opendatasoft JSON records: application number, plnpermitaddress, description, lodged date, status; no coordinates. **Coverage:** City of Casey only (south-east, around Narre Warren and Cranbourne; the map’s south-east corner)
- **Checked (live, 2026-12-04):** 23,920 records, processed daily.
- **Watch for:** The only council planning register found as open data. No coordinates; residential applications name homes.
- **Adapter:** Optional: geocode, drop residential items, clip to the box. Low value: one outer council. Replaces `nsw-eplanning-online-da` (partial).

#### City of Melbourne building permits (`com-building-permits`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/building-permits/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/building-permits/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** daily (dataset modified 3 December 2026). **Runs late by:** newest valid issue_date 27 November 2026
- **Reply:** JSON records: council_ref, permit_number, rbs_number, permit_certificate_type, issue_date, commence_by_date, completed_by_date, address (free text), desc_of_works, estimated_cost_of_works; no coordinates. **Coverage:** building permits lodged with the City of Melbourne (some for sites outside it)
- **Checked (live, 2026-12-04):** 185,210 records. Example: council_ref BP-2026-768, "Carpark UprGround 720 Bourke Street, DOCKLANDS VIC 3008", estimated cost $23,209,018.
- **Watch for:** No coordinates: geocode the address with the city's street-addresses dataset (63,721 points). Test rows (permit_number 'TEST', 'BAMS NUMBER HERE'), 16 future-dated rows (to September 2027) and repeated permit numbers must be dropped. Permits for single dwellings name a private home: show only above a cost threshold or as a count by street.
- **Adapter:** Daily fetch of the last week by issue_date; clean, deduplicate, geocode against street-addresses, keep non-residential works or large ones as events. Replaces `nsw-eplanning-online-cc` (equivalent).

#### City of Melbourne bars and pubs with patron capacity (land-use census) (`com-clue-bars`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/bars-and-pubs-with-patron-capacity/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/bars-and-pubs-with-patron-capacity/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** per census (every two years), reprocessed March 2026. **Runs late by:** not measured
- **Reply:** JSON records: census_year, trading_name, business_address, building_address, number_of_patrons, clue_small_area, latitude, longitude. **Coverage:** City of Melbourne, census years 2002-2024
- **Checked (live, 2026-12-04):** 5,304 records.
- **Watch for:** Census snapshot, not a live register.
- **Adapter:** Bake: newest census year as a night-life layer. New for Melbourne.

#### City of Melbourne cafés and restaurants with seating (land-use census) (`com-clue-cafes`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/cafes-and-restaurants-with-seating-capacity/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/cafes-and-restaurants-with-seating-capacity/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** per census, reprocessed March 2026. **Runs late by:** not measured
- **Reply:** JSON records: census_year, trading_name, business_address, industry_anzsic4_description, seating_type (indoor or outdoor), number_of_seats, clue_small_area, latitude, longitude. **Coverage:** City of Melbourne, census years 2002-2024
- **Checked (live, 2026-12-04):** 66,356 records.
- **Watch for:** Census snapshot; the only open food-business list in Victoria found.
- **Adapter:** Bake: newest census year; outdoor seating as a summer-evening layer. New for Melbourne.

#### City of Melbourne development activity monitor (`com-development-activity-monitor`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/development-activity-monitor/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/development-activity-monitor/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** periodic (modified 16 November 2026). **Runs late by:** not measured
- **Reply:** JSON records: development_key, status (APPLIED, APPROVED, UNDER CONSTRUCTION, COMPLETED), year_completed, street_address, latitude, longitude, floors_above, resi_dwellings and dwelling mix, office/retail/industrial floor areas (_flr), hotel_rooms, student_beds, car_spaces, bike_spaces, town_planning_application, clue_small_area. **Coverage:** major developments in the City of Melbourne
- **Checked (live, 2026-12-04):** 1,448 records: 49 applied, 209 approved, 61 under construction, 1,129 completed.
- **Watch for:** A curated list of larger projects, not every application; months between updates.
- **Adapter:** Bake-time or daily: projects under construction as cranes on the map, applied and approved as markers; floors give a height for the 3D massing. Replaces `nsw-eplanning-online-da`, `nsw-major-projects` (partial).

#### CFA incidents for developers (getIncidentJSON) (`emv-cfa-incidents`, verified)

- **Provider:** Emergency Management Victoria for CFA. **Docs:** https://www.cfa.vic.gov.au/rss-feeds
- **Address:** `https://data.emergency.vic.gov.au/Show?pageId=getIncidentJSON`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** data.gov.au lists the CFA data feeds (this file, the incident RSS and the fire danger RSS) as CC BY 3.0 AU (dataset 'CFA data feeds for Incidents, Total Fire Bans & Fire Danger Ratings and latest news', metadata modified 2025-06-25). CFA's own page says access by third-party developers 'is managed by Emergency Management Victoria'.
- **Changes:** as CFA updates incidents; read with the VicEmergency feed if at all. **Runs late by:** 0.1 s; newest update 3 min before the fetch
- **Reply:** JSON {results: [...]}: incidentNo, incidentType (GRASS, STRUCTURE, OTHER, INCIDENT), incidentLocation (suburb, upper case), name (street), incidentStatus, incidentSize, territory (CFA or FRV), resourceCount, latitude, longitude, fireDistrict, municipality, category1/category2, originDateTime and lastUpdateDateTime as 'dd/mm/yyyy hh:mm:ss' local, lastUpdatedDt epoch ms. **Coverage:** CFA incidents statewide (also those inside FRV territory that CFA attends)
- **Checked (live, 2026-12-04):** HTTP 200, 10 incidents statewide, 3 inside the box (a building fire in Dandenong, a structure fire in Narre Warren, an Other in Cranbourne North), every one with fireDistrict Central.
- **Watch for:** CFA only: no SES, FRV-only, DEECA or BoM items, no warnings and no warning areas. Its CC BY listing makes it the cleanly licensed fallback if EMV objects to the VicEmergency file. Street names are given: generalise to the suburb.
- **Adapter:** Fallback only: same per-item rules as vicemergency; parse the day-first local time strings or use lastUpdatedDt. Replaces `nsw-rfs-incidents` (partial).

#### Merri-bek council meetings page (`merribek-meetings`, verified)

- **Provider:** Merri-bek City Council. **Docs:** https://www.merri-bek.vic.gov.au/
- **Address:** `council meetings page on www.merri-bek.vic.gov.au`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** not read
- **Changes:** per meeting. **Runs late by:** not measured
- **Reply:** HTML (Optimizely CMS) naming the next meeting. **Coverage:** Merri-bek (Brunswick, Coburg)
- **Checked (live, 2026-12-04):** HTTP 200: 'Wednesday 9 December 2026, 6.30 pm … Coburg Civic Centre'.
- **Watch for:** One sentence on a page, no list or feed; the licence page was not read. Yarra and Stonnington, the other inner councils, block plain clients (Cloudflare, Akamai).
- **Adapter:** Optional regex for the next meeting; low value. Replaces `north-sydney-meetings` (partial).

#### City of Port Phillip council meetings (InfoCouncil) (`portphillip-infocouncil`, verified)

- **Provider:** City of Port Phillip. **Docs:** https://portphillip.infocouncil.biz/
- **Address:** `https://portphillip.infocouncil.biz/`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** council copyright; robots.txt carries content signals only, no directives
- **Changes:** per meeting. **Runs late by:** newest meeting 2 December 2026 with minutes already posted
- **Reply:** HTML table.bpsGridMenu: meeting, date, links like RedirectToDoc.aspx?URL=Open/2026/12/ORD_02122026_AGN_AT_WEB.htm (agenda, minutes). **Coverage:** Port Phillip (St Kilda, South Melbourne, Port Melbourne, Elwood)
- **Checked (live, 2026-12-04):** HTTP 200; table parsed. Of nine Melbourne councils tried on infocouncil.biz only Port Phillip exists.
- **Watch for:** HTML parsing, as innerwest-infocouncil; agendas name residents in objections: link, never quote.
- **Adapter:** Reuse the InfoCouncil parser from innerwest-infocouncil with the new host. Replaces `innerwest-infocouncil` (equivalent).

#### Crime Statistics Agency recorded offences by LGA (`vic-csa-recorded-offences`, verified)

- **Provider:** Crime Statistics Agency Victoria. **Docs:** https://www.crimestatistics.vic.gov.au/
- **Address:** `https://files.crimestatistics.vic.gov.au/2026-09/Data_Tables_LGA_Recorded_Offences_Year_Ending_June_2026.xlsx`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0 (data.vic listing)
- **Changes:** quarterly. **Runs late by:** not measured
- **Reply:** XLSX tables by LGA, offence division and year. **Coverage:** Victoria by LGA
- **Checked (live, 2026-12-04):** HEAD 200, 22 MB; contents not downloaded. Its data.vic database copy is empty.
- **Watch for:** Tables not yet read; check sheet names before building. The CSA’s main website blocks plain clients; the file host does not.
- **Adapter:** Bake: offences per LGA per year for a context layer, as bocsar-recorded-crime. Replaces `bocsar-recorded-crime` (equivalent).

#### Victorian important dates (public holidays, school terms, sitting days, faith calendar) (`vic-important-dates`, verified)

- **Provider:** Victorian Government (published on data.vic). **Docs:** https://discover.data.vic.gov.au/
- **Address:** `CSV resource …/important-dates-october-2026.csv on data.vic (newest by package_show)`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0
- **Changes:** a few times a year. **Runs late by:** not measured
- **Reply:** CSV: date, name, type (public holiday, school term, parliament sitting, multi-faith). **Coverage:** Victoria
- **Checked (live, 2026-12-04):** Downloaded: includes Melbourne Cup Day, 3 November 2026.
- **Watch for:** Melbourne Cup Day is a holiday in metropolitan Melbourne only.
- **Adapter:** Bake into the calendar the city uses for "today is a public holiday" and school-term traffic. New for Melbourne.

#### Victorian liquor licences by location (`vic-liquor-licences`, verified)

- **Provider:** Liquor Control Victoria. **Docs:** https://discover.data.vic.gov.au/dataset/victorian-liquor-licences-by-location
- **Address:** `newest resource of package_show?id=victorian-liquor-licences-by-location on discover.data.vic.gov.au; on 4 December …/2026-10/Current_Victorian_Licences_By_Location_30_September_2026.xlsx (3.95 MB)`
- **Key:** none. **Cost:** free. **Limits:** none
- **Licence:** CC BY 4.0 (data.vic; the vic.gov.au copyright page confirms)
- **Changes:** monthly. **Runs late by:** as at 30 September 2026, published October
- **Reply:** XLSX, header on row 5: licence number, licensee, trading name, address, category, trading hours, patron capacity, latitude, longitude. **Coverage:** Victoria: 23,169 licences, 13,358 inside the box, 1,151 without coordinates
- **Checked (live, 2026-12-04):** Downloaded and read.
- **Watch for:** Some licensees are individuals: drop Licensee and the postal address, keep trading name, category and position.
- **Adapter:** Bake: venues by category (late-night, on-premises) with capacity; the fixture is a CSV copy of five company-held rows. Replaces `nsw-liquor-premises-list` (equivalent).

#### VicEmergency incidents and warnings (one source, one message) (`vicemergency`, verified)

- **Provider:** Emergency Management Victoria (State of Victoria). **Docs:** https://emergency.vic.gov.au/about-this-site/copyright
- **Address:** `https://emergency.vic.gov.au/public/osom-geojson.json`
- **Key:** none. **Cost:** free. **Limits:** none stated; served from S3 behind CloudFront with Cache-Control no-cache and an ETag, so conditional requests work
- **Licence:** Not an open licence. EMV copyright page: copyright 'owned by or licenced to the State of Victoria'; 'The Department licenses you to access the Content as an information source in relation to emergency incidents and activities'; any other use, 'especially for any commercial purpose', needs the third party's terms or EMV's clarification. EMV's emergency-data notice (author.emv.vic.gov.au/node/804, seen only in search results; emv.vic.gov.au answers 403 to a generic client) asks for a link to the notice and the time of the last update to be shown.
- **Changes:** rewritten about once a minute (x-amz-meta-lastupdated and Last-Modified 20-60 s before each fetch); read every 2 min. **Runs late by:** 0.13 s; lastUpdated 20 s before the fetch; newest ESTA event created 7 min before
- **Reply:** GeoJSON FeatureCollection (gzip always, even unasked). Top-level properties: conditions (fdr, tfb, heat, asthma by CFA fire district, with four daily forecasts), notices, lastUpdated, featureCount. Features: feedType incident | warning | burn-area; category1/category2 (Fire/Bushfire, Fire/Structure Fire, Rescue/Rescue Road Trap, Tree Down, Met/Strong Wind, Planned Burn, Burn Area, Advice/Met, Community Update/Fire); sourceOrg (VIC/CFA, VIC/ESTA, VIC/SES, VIC/DEECA, AU/BOM, EMV); status; location; created/updated (ISO with offset); warnings carry a cap block and webBody HTML; geometry Point, Polygon or GeometryCollection of point plus warning area. **Coverage:** Victoria statewide, every agency (CFA, FRV, SES, DEECA, BoM, EMV, ESTA triple-zero events); clip to the box, mention severe warnings just beyond it
- **Checked (live, 2026-12-04):** HTTP 200, 29 KB gzip / 171 KB JSON, 110 features statewide at 16:09 AEDT: 87 burn areas (DELWP polygons), 14 incidents (CFA bushfires and building fires, ESTA structure fire and two triple-zero events in Watsonia and Essendon, SES road rescue at Donnybrook and tree down, DEECA planned burns, BoM strong wind), 3 warnings (Advice: riverine flood on the Avoca; Community Information: bushfire near Woods Point). conditions.fdr gave Central NO FORECAST; tfb NO - RESTRICTIONS MAY APPLY everywhere.
- **Watch for:** Undocumented public file behind the VicEmergency map; the feed for developers (CAP-AU) is by request through EMV. Warning cap.contact holds a named staff member's email address: never keep it. webBody is HTML. ESTA triple-zero events name a street, sometimes a residential court ('St James Ct, Watsonia'): keep only the suburb and delay them, as for any incident. Road accidents carry no parties but are crashes: titled by road and suburb only. burn-area polygons are last season's burnt ground, not live fires. Times: created/updated are ISO 8601 with offset or Z.
- **Adapter:** One fetch, two parts: incidents (feedType incident; keep vegetation fires, planned burns under way, floods, storms, tree down and rescues; structure fires, triple-zero 'Other' and road accidents only as suburb-level notices or not at all) and warnings (feedType warning, by category1: Emergency Warning, Watch and Act, Advice, Community Update, with the warning area from the GeometryCollection). Strip HTML from webBody, drop cap.contact. The conditions block can also serve the fire danger reading (see cfa-fire-danger). Pure per-feature function, tested on tests/fixtures/melbourne/vicemergency-osom.json. Replaces `nsw-rfs-incidents`, `nsw-ses-warnings` (equivalent).

### Environment: weather, air, water, energy

#### ACORN-SAT daily temperatures, Melbourne (86338) (`bom-acorn-sat-86338`, verified)

- **Provider:** Bureau of Meteorology. **Docs:** https://www.bom.gov.au/climate/data/acorn-sat/
- **Address:** `ACORN-SAT station 86338 (Melbourne); site list acorn_sat_sites.csv`
- **Key:** none. **Cost:** free. **Limits:** not stated
- **Licence:** ACORN-SAT page: 'all maps, graphs and diagrams in this page are licensed under CC BY 4.0'; data files not expressly covered. BoM climate statistics page cw_066062 (means 1859-2020) carries no CC statement, so default terms.
- **Changes:** annual. **Runs late by:** not measured
- **Reply:** text daily Tmax/Tmin since 1910. **Coverage:** Observatory Hill
- **Checked (live, 2026-12-04):** acorn_sat_sites.csv lists '86338,Melbourne'. The same list now gives Sydney as 66214, not 66062: Sydney's record should be checked.
- **Watch for:** Temperature only, from 1910; licence of the data file needs confirming with BoM before publishing.
- **Adapter:** Same bake step, station 86338. Replaces `bom-acorn-sat-66062` (equivalent).

#### BoM tide predictions, Williamstown (VIC_TP003) (`bom-tide-predictions-williamstown`, verified)

- **Provider:** Bureau of Meteorology (National Tidal Centre). **Docs:** https://www.bom.gov.au/oceanography/projects/ntc/vic_tide_tables.shtml
- **Address:** `https://www.bom.gov.au/australia/tides/scripts/getTidesTable.php?type=tide&aac=VIC_TP003&date=D-M-YYYY&days=7&region=VIC&offset=false&offsetName=&tz=Australia%2FMelbourne&tz_js=AEDT ; getNextTides.php?aac=VIC_TP003&offset=false&tz=Australia%2FMelbourne ; yearly PDF /ntc/IDO59001/IDO59001_2026_VIC_TP003.pdf ; sites https://www.bom.gov.au/australia/tides/tide_prediction_sites.json`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** Publishable with acknowledgement: 'Any publication of Bureau tide predictions must acknowledge copyright in the Material in the Commonwealth of Australia represented by the Bureau of Meteorology and must include the following disclaimer'; derived products add the 'subsequently been modified' disclaimer (same terms as Sydney’s Fort Denison record)
- **Changes:** predictions; read the 7-day table once a day. **Runs late by:** not measured
- **Reply:** getNextTides: JSON served as text/html, {results: {current_time, next_high {time (epoch s), height}, next_low {…}}}. getTidesTable: HTML rows, <td data-time-utc="2026-12-04T06:47:00Z" data-time-local="…+11:00" class="localtime low-tide">5:47 pm</td><td class="height low-tide">0.33 m</td>; heights above chart datum. **Coverage:** Williamstown (-37.86569, 144.91653), a standard port; also Point Lonsdale VIC_TP009 (the Heads), Geelong VIC_TP005, Queenscliff VIC_TP007, Hovell Pile VIC_TP006, West Channel Pile VIC_TP008
- **Checked (live, 2026-12-04):** HTTP 200 for next tides (next high 0.81 m, next low 0.33 m) and for two 7-day tables (27 November and 4 December: 54 turns), main session 05:34 UTC; the survey also read Point Lonsdale. Range on 4 December: Williamstown 0.33-0.92 m, Point Lonsdale 0.46-1.47 m.
- **Watch for:** Williamstown’s tide is small (about 0.6 m range) and runs hours behind the Heads: high water 2 h 39 min to 2 h 47 min after Point Lonsdale on 4 December, low water 3 h 17 min to 3 h 49 min (a 1971 survey gives 3 h 15 min for high water, Memoirs of the National Museum of Victoria 32, doi:10.24199/j.mmv.1971.32.10). Against Open-Meteo’s cell at the Heads the lag is larger and uneven (see sea-state).
- **Adapter:** Recommended tide source for Melbourne: read the 7-day table daily, interpolate between turns (cosine), show heights above chart datum with BoM's acknowledgement. Better than Open-Meteo plus one lag here, because the bay’s lag differs between highs and lows and its range is about 0.6 of the Heads’. Replaces `bom-tide-predictions-fort-denison` (equivalent).

#### CFA total fire bans and fire danger ratings, four days (`cfa-fire-danger`, verified)

- **Provider:** Country Fire Authority. **Docs:** https://www.cfa.vic.gov.au/rss-feeds
- **Address:** `https://www.cfa.vic.gov.au/cfa/rssfeed/tfbfdrforecast_rss.xml (statewide); https://www.cfa.vic.gov.au/cfa/rssfeed/central-firedistrict_rss.xml (Central district only)`
- **Key:** none. **Cost:** free. **Limits:** none stated; Cache-Control no-cache, Last-Modified given
- **Licence:** Conflicting. CFA's RSS page: 'CFA RSS feeds are protected by copyright laws and are available for personal, non-commercial use only... you may not edit or modify the text, content or links supplied. The links back to CFA included in the feed must be displayed when used in a website.' data.gov.au lists this same file under CC BY 3.0 AU as one of the CFA data feeds. The developer JSON CFA points to is empty (emv-cfa-fdr-tfb-json).
- **Changes:** twice a day with the BoM forecasts (issue times 05:30 and 16:00 on 4 December); the file was rewritten 2 min before the fetch; read every 30 min. **Runs late by:** 0.2 s; pubDate 2 min before the fetch
- **Reply:** RSS 2.0, one item per day for four days (title 'Friday, 04 December 2026'); description is escaped HTML: a sentence on the total fire ban ('...is not currently a day of Total Fire Ban.'), 'District: NO - RESTRICTIONS MAY APPLY' per district, the BoM issue time ('Bureau of Meteorology forecast issued at: Friday, 04 December 2026 05:30 AM') and 'District: RATING' per district (NO RATING, MODERATE, HIGH, EXTREME, CATASTROPHIC). **Coverage:** Victoria, nine fire districts; Melbourne and the whole map lie in Central
- **Checked (live, 2026-12-04):** HTTP 200, 7.4 KB, four days (4-7 December). Today: no total fire ban anywhere; ratings Central NO RATING, Mallee, Northern Country and Wimmera HIGH, the rest MODERATE; the second issue of the day gave the same. The VicEmergency file's conditions block said Central 'NO FORECAST' at the same time, and EXTREME for Mallee and Wimmera on 6 December.
- **Watch for:** No machine-readable time beyond the pubDate and the issue sentence. The two sources word a low rating differently ('NO RATING' here, 'NO FORECAST' in VicEmergency). The adapter must quote the rating, not rewrite it, and link back to CFA; ask CFA or EMV which licence governs (see docs/MELBOURNE_KEYS.md).
- **Adapter:** Parse the item for today and tomorrow, pull the 'Central:' lines for ban and rating with a regex, keep the rating as a reading and raise an event only at Extreme, Catastrophic or a total fire ban (as nsw-rfs-fire-danger does). fireDistrict in the city definition: 'Central'. Alternative with the same data and no second request: properties.conditions in vicemergency (fdr, tfb, heat, asthma, forecasts[].date). Replaces `nsw-rfs-fire-danger` (equivalent).

#### EPA Victoria air quality forecast (`epa-vic-air-forecast`, verified)

- **Provider:** Environment Protection Authority Victoria. **Docs:** https://www.epa.vic.gov.au/check-air-and-water-quality
- **Address:** `https://www.epa.vic.gov.au/api/environment/air/forecasts`
- **Key:** none. **Cost:** free. **Limits:** as epa-vic-airwatch-website
- **Licence:** CC BY 4.0: EPA Victoria's copyright page, 'All material provided on this website is provided under a Creative Commons Attribution 4.0 International licence, except' images, branding and third-party content; attribute '© Copyright State Government of Victoria' (https://www.epa.vic.gov.au/copyright)
- **Changes:** daily at 5 pm ('updated daily at 5 pm'). **Runs late by:** not measured
- **Reply:** JSON array of 12 items (1.06 MB: district polygons inline): three regionType 'centre' items (Geelong, Latrobe Valley, Melbourne) with regionName, forecast ('Good'), forecastReason, since, until, lat, lng; nine districts with a geometry polygon. **Coverage:** Victoria; the Melbourne centre item serves the city
- **Checked (live, 2026-12-04):** HTTP 200, 12 items; Melbourne "Good" for 3 December 06:00 to 4 December 06:00 UTC.
- **Watch for:** Undocumented: the routes the EPA website’s own map uses (found in its script bundle). robots.txt sets Crawl-delay 2 and does not disallow /api/. It may change without notice; the keyed Environment Monitoring API is the documented route. A megabyte a read because of the polygons: fetch once a day.
- **Adapter:** Once a day after 5 pm local: take the Melbourne centre item as tomorrow’s air forecast line. New for Melbourne.

#### EPA AirWatch readings behind the EPA website (no key) (`epa-vic-airwatch-website`, verified)

- **Provider:** Environment Protection Authority Victoria. **Docs:** https://www.epa.vic.gov.au/check-air-and-water-quality
- **Address:** `https://www.epa.vic.gov.au/api/environment/air/sites`
- **Key:** none. **Cost:** free. **Limits:** none stated; Cache-Control max-age=300; robots.txt Crawl-delay 2
- **Licence:** CC BY 4.0: EPA Victoria's copyright page, 'All material provided on this website is provided under a Creative Commons Attribution 4.0 International licence, except' images, branding and third-party content; attribute '© Copyright State Government of Victoria' (https://www.epa.vic.gov.au/copyright)
- **Changes:** hourly averages. **Runs late by:** newest until 05:00 UTC at a 05:33 UTC fetch (main session); 04:00 at 05:15 (survey)
- **Reply:** JSON array of 90 sites: id (uuid), siteName, siteType (Standard | Sensor), lat, lng (numbers), region; headline healthParameter, averageValue (number), unit (HTML entities: '&micro;g/m&sup3;'), healthAdvice (Good, Fair, Poor...), since, until; parameters keyed 'PM2.5|1HR_AV', 'PM2.5|24HR_AV', 'PM10|…', 'CO|1HR_AV', 'CO|8HR_AV', 'NO2', 'O3' (ppb), 'SO2', 'Visibility' (km), 'Particles' (sensor sites), each a one-item list {since, until, averageValue (a STRING, '2.4'), unit, healthAdvice, paramName, timeSeries}; missing readings have no averageValue and healthAdvice 'No data'. **Coverage:** Victoria: 90 sites; in the box Alphington, Altona North, Box Hill, Brighton, Brooklyn, Dandenong, Footscray, Macleod, Melbourne CBD, Mooroolbark and Point Cook, plus low-cost sensors at Sunbury and Yarra Glen
- **Checked (live, 2026-12-04):** HTTP 200, 90 sites, 6 KB compressed (survey 05:15 UTC; main session 05:33 UTC).
- **Watch for:** Undocumented: the routes the EPA website’s own map uses (found in its script bundle). robots.txt sets Crawl-delay 2 and does not disallow /api/. It may change without notice; the keyed Environment Monitoring API is the documented route. Units arrive as HTML entities and numbers as strings inside parameters.
- **Adapter:** Keyless stand-in until the EPA key arrives: one request every 15-60 min; filter to the box; decode entities; parse averageValue strings; map healthAdvice to the categories the Sydney adapter uses. Replaces `nsw-air-quality-api` (equivalent).

#### EPA Beach Report and Yarra Watch (swimming water quality) (`epa-vic-beach-report`, verified)

- **Provider:** Environment Protection Authority Victoria. **Docs:** https://www.epa.vic.gov.au/check-air-and-water-quality
- **Address:** `https://www.epa.vic.gov.au/api/environment/water/sites`
- **Key:** none. **Cost:** free. **Limits:** as epa-vic-airwatch-website
- **Licence:** CC BY 4.0: EPA Victoria's copyright page, 'All material provided on this website is provided under a Creative Commons Attribution 4.0 International licence, except' images, branding and third-party content; attribute '© Copyright State Government of Victoria' (https://www.epa.vic.gov.au/copyright)
- **Changes:** 'twice a day: at 10 am … at 3 pm for the afternoon and next day forecast'; signs at beaches between November and April. **Runs late by:** every site updated 04:00 UTC (15:00 local) at a 05:15 fetch
- **Reply:** JSON array of 40 sites (36 siteType 'Bay', 4 'Yarra'): id ('Altona'), siteName, siteType, updated, lat and lng as STRINGS ('-37.871066'), healthAdvice (Good | Fair | Poor), healthAdviceReason (long text), forecast, forecastReason, links [{text, url}]. **Coverage:** 36 Port Phillip beaches (some outside the box: the southern Mornington Peninsula, Eastern Beach and The Dell in Geelong) and four Yarra sites (Healesville, Kew, Launching Place, Warrandyte)
- **Checked (live, 2026-12-04):** HTTP 200, 40 sites: 24 Good, 14 Fair, 2 Poor (Kew and Launching Place), both at the survey’s fetch and the main session’s at 05:33 UTC.
- **Watch for:** Undocumented: the routes the EPA website’s own map uses (found in its script bundle). robots.txt sets Crawl-delay 2 and does not disallow /api/. It may change without notice; the keyed Environment Monitoring API is the documented route. EPA: 'A Beach Report and Yarra Watch API may be considered in the future.' The season runs November to April; outside it the forecasts stop.
- **Adapter:** Read at about 10:15 and 15:15 local; parse coordinate strings; one marker per beach coloured by healthAdvice, as beachwatch-nsw. Replaces `beachwatch-nsw` (equivalent).

#### EPA Victoria Environment Monitoring API (air quality) (`epa-vic-environment-monitoring-api`, needs-key)

- **Provider:** Environment Protection Authority Victoria. **Docs:** https://portal.api.epa.vic.gov.au/
- **Address:** `https://gateway.api.epa.vic.gov.au/environmentMonitoring/v1/sites?environmentalSegment=air (the parameter is required: without it 404); /sites/parameters?environmentalSegment=air; per-site operations not seen`
- **Key:** free key from the developer portal (sign up at portal.api.epa.vic.gov.au/signup, subscribe to a product; 'the API keys will be available in your profile'), sent as the header X-API-Key. **Cost:** free (no cost stated). **Limits:** 'Default rate limiting is set to 5 requests/sec' (portal)
- **Licence:** CC BY 4.0 (data.vic listing; a data.gov.au harvest says CC BY 3.0 AU)
- **Changes:** hourly ('Current air quality is updated hourly'); forecasts daily at 5 pm. **Runs late by:** not measured
- **Reply:** JSON (the API reference is hidden from guests; fields not seen). **Coverage:** EPA Victoria’s air monitoring network, statewide
- **Checked (live, 2026-12-04):** HTTP 401 {statusCode 401, 'Access denied due to missing subscription key'}; WWW-Authenticate: AzureApiManagementKey … name="X-API-Key", type="header" (survey 05:12 UTC; main session again 05:33 UTC). The portal lists no APIs to anonymous visitors, so no provider example could be saved.
- **Watch for:** Field names unknown until a key is held. The keyless website feed (epa-vic-airwatch-website) gives the same readings now.
- **Adapter:** JSON client with X-API-Key; list air sites in the box, poll hourly; same output as the NSW air quality adapter (PM2.5, PM10, O3, NO2, CO, SO2 with health category). Replaces `nsw-air-quality-api` (equivalent).

#### EPA Yarra Watch river reaches (`epa-vic-yarra-watch-reaches`, verified)

- **Provider:** Environment Protection Authority Victoria. **Docs:** https://www.epa.vic.gov.au/check-air-and-water-quality
- **Address:** `https://www.epa.vic.gov.au/api/environment/water/yarra`
- **Key:** none. **Cost:** free. **Limits:** as epa-vic-airwatch-website
- **Licence:** CC BY 4.0: EPA Victoria's copyright page, 'All material provided on this website is provided under a Creative Commons Attribution 4.0 International licence, except' images, branding and third-party content; attribute '© Copyright State Government of Victoria' (https://www.epa.vic.gov.au/copyright)
- **Changes:** looks static; read daily. **Runs late by:** not measured
- **Reply:** bare JSON array of 5 GeoJSON Features (LineString), not a FeatureCollection: reaches Melbourne CBD, Kew, Warrandyte, Healesville, Launching Place; the CBD reach has healthAdvice 'illegal' (swimming is not allowed there). **Coverage:** the Yarra
- **Checked (live, 2026-12-04):** HTTP 200, 5 features.
- **Watch for:** Undocumented: the routes the EPA website’s own map uses (found in its script bundle). robots.txt sets Crawl-delay 2 and does not disallow /api/. It may change without notice; the keyed Environment Monitoring API is the documented route.
- **Adapter:** Bake or daily: draw the reaches, coloured with the matching Yarra site’s advice from epa-vic-beach-report. New for Melbourne.

#### Meteostat bulk data, Melbourne Airport (94866) (`meteostat-melbourne`, verified)

- **Provider:** Meteostat. **Docs:** https://dev.meteostat.net/bulk/
- **Address:** `Meteostat bulk hourly and normals for station 94866`
- **Key:** none. **Cost:** free. **Limits:** not stated
- **Licence:** CC BY 4.0 (Meteostat’s current terms, per the survey; Sydney’s record says CC BY-NC 4.0 "not re-read")
- **Changes:** irregular. **Runs late by:** not measured
- **Reply:** gzip CSV. **Coverage:** Station 94768
- **Checked (live, 2026-12-04):** Station 94866 Melbourne Airport answers; 95936 (Olympic Park) gives 404; 94868 stopped in 2022.
- **Watch for:** Normals only 1961-1990; daily file lags ~8 months. Non-commercial.
- **Adapter:** Same bake step, station 94866. Replaces `meteostat-sydney` (equivalent).

#### SILO station data, Melbourne Regional Office (86071) (`silo-station-point-86071`, needs-key)

- **Provider:** Queensland Government (DETSI) SILO. **Docs:** https://www.longpaddock.qld.gov.au/silo/api-documentation/
- **Address:** `SILO PatchedPoint for station 086071 (MELBOURNE REGIONAL OFFICE, -37.8075, 144.97)`
- **Key:** SILO registration: username + password; valid email required. **Cost:** free. **Limits:** not stated
- **Licence:** CC BY 4.0 (SILO, as published)
- **Changes:** daily. **Runs late by:** not measured
- **Reply:** CSV/JSON daily series (patched). **Coverage:** ~8,000 BoM stations; 066062 Observatory Hill
- **Checked (docs, 2026-12-04):** Documentation only: Station list read (086338 is not a SILO station; 086071 is). Data requests need an email address as 'username', so none was made.
- **Watch for:** Patched (gap-filled) series from 1889; records/normals must be computed. Registration needs an email.
- **Adapter:** Same as Sydney’s record, station 086071. Replaces `silo-station-point-66062` (equivalent).

### Culture: events, news, sport

#### ABC News Victoria (`abc-news-vic`, verified)

- **Provider:** Australian Broadcasting Corporation. **Docs:** https://www.abc.net.au/news/vic
- **Address:** `https://www.abc.net.au/news/feed/54242/rss.xml`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** Feed: 'All Rights Reserved'; the ABC terms page blocked a plain client, so Sydney's decision on abc-news-nsw applies
- **Changes:** through the day. **Runs late by:** newest item 53 minutes old
- **Reply:** RSS 2.0 (25 items). **Coverage:** Victoria
- **Checked (live, 2026-12-04):** HTTP 200, 25 items, newest 04:26 UTC.
- **Watch for:** Headlines and links only, as Sydney.
- **Adapter:** Same RSS adapter, new feed id 54242. Replaces `abc-news-nsw` (equivalent).

#### City of Melbourne live music venues (`com-live-music-venues`, verified)

- **Provider:** City of Melbourne. **Docs:** https://data.melbourne.vic.gov.au/explore/dataset/live-music-venues/information/
- **Address:** `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/live-music-venues/records`
- **Key:** none. **Cost:** free. **Limits:** Opendatasoft Explore API v2.1 without a key: 10,000 calls a day per client
- **Licence:** CC BY 4.0 (dataset metadata license 'CC BY'; the portal: 'free to share and adapt our data for any purpose, provided you give the appropriate credit'); attribute City of Melbourne
- **Changes:** periodic (modified 24 November 2026). **Runs late by:** not measured
- **Reply:** JSON records: venue_name, venue_address, space_type, website, lat, lon. **Coverage:** City of Melbourne: 227 venues
- **Checked (live, 2026-12-04):** 227 records.
- **Watch for:** A list of places, not gigs.
- **Adapter:** Bake: venue markers to pair with event feeds. New for Melbourne.

#### The Guardian Australia: Victoria tag (`guardian-victoria`, verified)

- **Provider:** Guardian News & Media. **Docs:** https://www.theguardian.com/australia-news/victoria
- **Address:** `https://www.theguardian.com/australia-news/victoria/rss`
- **Key:** none. **Cost:** free. **Limits:** none stated
- **Licence:** Guardian copyright; 'personal, non-commercial' use, as Sydney's record
- **Changes:** through the day. **Runs late by:** newest item about 1 h 20 min old
- **Reply:** RSS 2.0. **Coverage:** Victoria
- **Checked (live, 2026-12-04):** HTTP 200, newest 04:00 UTC.
- **Watch for:** Headline and link only.
- **Adapter:** Same RSS adapter, new tag. Replaces `guardian-sydney` (equivalent).

#### Melbourne Cricket Ground events (`mcg-events`, verified)

- **Provider:** Melbourne Cricket Club. **Docs:** https://www.mcg.org.au/events
- **Address:** `https://www.mcg.org.au/events`
- **Key:** none. **Cost:** free. **Limits:** none stated (robots.txt allows everything)
- **Licence:** no website terms found
- **Changes:** as fixtures are set. **Runs late by:** not measured
- **Reply:** HTML event list (title, date, competition). **Coverage:** the MCG: Sheffield Shield, BBL, the Boxing Day Test, AFL
- **Checked (live, 2026-12-04):** HTTP 200, 70 events listed.
- **Watch for:** HTML, and no terms could be found: ask the MCC before republishing (docs/MELBOURNE_KEYS.md), or keep it to "a match at the MCG tonight" from the fixture without copying text.
- **Adapter:** Small HTML parser for date and title, a crowd marker at the ground on event days. Replaces `venues-sydney` (partial).

#### Victorian Heritage Database places (`vic-heritage-places`, verified)

- **Provider:** Heritage Council of Victoria. **Docs:** https://api.heritagecouncil.vic.gov.au/
- **Address:** `https://api.heritagecouncil.vic.gov.au/v1/places?mun=<municipality id>&rpp=1000&page=n`
- **Key:** none ('No API key required' in the docs). **Cost:** free. **Limits:** none stated; up to 1,000 rows a page
- **Licence:** CC BY 4.0 (data.vic)
- **Changes:** as the register changes. **Runs late by:** not measured
- **Reply:** HAL JSON {_links, _embedded: {places: [{id, name, latlon ("-37.803030,145.004620" string), summary (HTML entities), heritage_authority_name, vhr_number, overlay_numbers, location, url, primary_image_url, primary_image_caption}]}, page_count, page_size, total_items, facets {municipality, architectural_style, period, ...}}. **Coverage:** Victoria: 104,442 places (Victorian Heritage Register and council heritage overlays)
- **Checked (live, 2026-12-04):** HTTP 200; 104,442 places; Abbotsford Convent (VHR H0951) first. The lga= filter is ignored: filter with mun=<id> (ids from the municipality facet).
- **Watch for:** Images are separately copyrighted: link, do not copy. Summaries carry HTML entities. Coordinates are a "lat,lon" string.
- **Adapter:** Bake: VHR places in the box as labelled landmarks (the register’s name and number), overlays as quiet context. New for Melbourne.

### Science, sky and the internet

#### Victorian Biodiversity Atlas fauna records (100 m accuracy) (`vic-vba-fauna`, verified)

- **Provider:** Victorian Department of Energy, Environment and Climate Action (DEECA). **Docs:** https://data.gov.au/data/dataset/victorian-biodiversity-atlas-fauna-records-unrestricted-for-sites-with-high-spatial-accuracy
- **Address:** `https://opendata.maps.vic.gov.au/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=open-data-platform:vba_fauna100&outputFormat=application/json&bbox=-38.16,144.60,-37.58,145.40,urn:ogc:def:crs:EPSG::4326`
- **Key:** none. **Cost:** free. **Limits:** none stated (WFS; use count and paging)
- **Licence:** CC BY 3.0 AU per the data.gov.au listings of the VBA datasets (DataVic’s own page not read)
- **Changes:** periodic snapshots (vers_date 18/10/2024 on the records read). **Runs late by:** 0.9 s; records decades old to the snapshot date
- **Reply:** GeoJSON (GeoServer WFS 2.0): record_id, sci_name, comm_name, taxon_type, surveytype, recordtype, reliability, count fields, startdate, start_year, locn_desc, ffg/epbc conservation codes, treaty, collector, vers_date; layers vba_fauna100, vba_fauna25, vba_flora100, vba_flora25, vba_restricted_1m. **Coverage:** Victoria; unrestricted records only (sensitive species are generalised to a 1-minute grid in vba_restricted_1m)
- **Checked (live, 2026-12-04):** HTTP 200; three features in the box (a red-necked stint at Cheetham Wetlands, 2007; others). GetCapabilities lists the five VBA layers.
- **Watch for:** A historical atlas, not sightings as they happen: iNaturalist covers the live side. The collector field can hold people’s names: drop it. Threatened species carry FFG/EPBC codes, and their unrestricted records are already generalised by DEECA.
- **Adapter:** Bake-time or daily context: counts of threatened species recorded per suburb, or a panel for a clicked place; never a live layer. Replaces `nsw-bionet-sightings` (equivalent).
