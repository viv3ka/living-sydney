# Keys, accounts and permissions for Melbourne

What to get so that Living Melbourne can carry more data, in the order it is worth getting. Compiled on 4 December 2026 from
`registry/melbourne/*.json` and `docs/MELBOURNE_SOURCES.md`; nothing here was signed up for, and no key was used. The `.env`
names are suggestions for whoever writes the adapters; the keys Sydney already holds are in `docs/KEYS.md`.

"Needs an adapter" means the key alone shows nothing. "Stand-in" names the keyless source that can run until the key arrives.

## Free keys, in order of value

| # | Account | Sign up | `.env` name | What it adds | State |
|---|---|---|---|---|---|
| 1 | **Transport Victoria open data** | https://opendata.transport.vic.gov.au (Login, then "Sign up"; email check and a mandatory authenticator app; the key is under Profile, "API tokens") | `TRANSPORT_VIC_KEY` (sent as the header `KeyId`) | One key for every live feed on the portal: GTFS-realtime positions and trip updates for metro trains, trams, buses and V/Line; alerts for metro trains and trams; unplanned (v3) and planned (v1) road disruptions; freeway travel times every 30 s; Bluetooth travel times (CC BY-NC). The portal says the data is available "at no cost". | **Held** since 7 December 2026, in `.env.production`. Vehicles for all four modes, train and tram alerts, and both road disruption feeds run on it (checked against real replies; see each record's `tested`). The bus and V/Line alert paths answer it 403. Freeway and Bluetooth travel times and trip updates still need adapters. About 24 calls a minute per transit mode, 20 for road disruptions, 5 for freeway times. |
| 2 | **EPA Victoria API portal** | https://portal.api.epa.vic.gov.au/signup, then subscribe to a product | `EPA_VIC_API_KEY` (header `X-API-Key`) | The documented Environment Monitoring API: air quality from EPA's stations, hourly, and forecasts. 5 requests a second. | Needs an adapter. Stand-in: the EPA website's keyless routes, the same readings. |
| 3 | **PTV Timetable API** | By email, as the guide at https://www.vic.gov.au/public-transport-timetable-api says: to PTV's API key request address, subject "PTV Timetable API – request for key" | `PTV_DEV_ID`, `PTV_API_KEY` | Departure boards, and disruptions for buses and regional coaches, which the GTFS-R alerts lack. Every request is signed (HMAC-SHA1). Keys left unused for three months may be disabled. | Needs an adapter. A person answers, so allow days. |
| 4 | **Keys Sydney already lists** (TomTom, Ticketmaster, eBird, OpenAQ, Open Waters, Open Charge Map, Cloudflare Radar, adsb.lol, HERE) | as in `docs/KEYS.md` | as in `docs/KEYS.md` | The same services with Melbourne's box. Open Charge Map matters more here: Victoria publishes no list of charging sites. | Ready where Sydney's adapter is. One key may serve both cities if both run from one server; check each provider's daily allowance first (TomTom's and Ticketmaster's are per key). |
| 5 | **Servo Saver Public API** (Service Victoria) | Application form: https://service.vic.gov.au/find-services/transport-and-driving/servo-saver/help-centre/servo-saver-public-api/apply-for-servo-saver-public-api | (new) | Fuel prices for every registered Victorian station, CC BY 4.0, a day late. | An application, not a sign-up; needs an adapter. Low priority. |
| 6 | **SILO** (Queensland Government) | https://www.longpaddock.qld.gov.au/silo/ | (new) | Melbourne Regional Office (086071) daily record: normals and records. Registration is an email address. | As Sydney's: needs an adapter. |
| 7 | **ATDW** (tourism events) | https://atlas.atdw-online.com.au | (new) | Victorian events from the tourism warehouse; one key covers every state. | Same terms and cost question as in `docs/KEYS.md`. |

Not worth getting for Melbourne: the keys `docs/KEYS.md` already rules out (aisstream.io closes on 31 December 2026; AISHub,
PurpleAir, PredictHQ, SeatGeek), and Victoria adds none to that list.

## Accounts for the bake

None is needed: the ground (Vicmap DEM tiles), buildings (City of Melbourne footprints, Overture), bathymetry (AusSeabed WCS), suburbs, trees and OSM all download without an account.

| Optional | Where | For | Cost |
|---|---|---|---|
| **DataShare order** (an email address) | https://datashare.maps.vic.gov.au | Victorian Coastal DEM 2021 and Port Phillip bathymetry finer than 250 m | Free |
| **Vicmap Elevation licence** (DALA) | Department of Transport and Planning | The 1 m DEM and LiDAR | Licence fees; not needed |

## Permissions to ask for

A clean feed exists for each of these; its terms close it or say nothing. A short email describing a personal,
non-commercial, attributed project is the whole cost. In order of value:

| Whom | What | Why it matters |
|---|---|---|
| **Emergency Management Victoria** | Use of the VicEmergency `osom-geojson.json` file on a public map, or access to its developer feed (CAP-AU) | The one source for every agency's incidents, warnings and fire danger. Its copyright page licenses the content only "as an information source in relation to emergency incidents and activities" and refers other uses to EMV. |
| **Country Fire Authority** | Which licence governs the fire danger RSS: its page's "personal, non-commercial use only" or data.gov.au's CC BY 3.0 AU | The fallback for fire danger and bans if EMV says no |
| **Melbourne Water** | The rainfall and river-level API (239 gauges) and storage levels | Terms forbid reuse without written consent; the open alternatives are coarser or days late |
| **Ports Victoria** | The port weather dashboards (Breakwater Pier at Williamstown, Point Lonsdale, Fawkner Beacon) | The only observed tide and wind in the bay; no licence is stated |
| **Jemena and AusNet** | Their outage feeds (`all-outages.json`; `outagetrackerservice` `combinedoutage`) | Clean JSON with areas and customer counts; both terms forbid reuse, AusNet's any automated access |
| **Department of Transport and Planning** | Use of the VicTraffic map feed (`api.traffic.transport.vic.gov.au/disruptions`) | Keyless and live, but no terms are published; unnecessary once the open data key is held |
| **Melbourne Cricket Club** | The MCG events page | 70 fixtures including the Boxing Day Test; no website terms could be found |
| **City of Melbourne** | The What's On events, and a way to read council meeting agendas | What's On forbids commercial reuse and has no feed; the council website refuses a plain client on every page |
| **Melbourne Airport** | The flight board | Terms forbid using its material to create a website; robots.txt disallows `/api` |
| **adsb.fi, IODA, ABC, The Guardian, Concrete Playground** | as in `docs/KEYS.md` | The same questions as for Sydney; one answer covers both cities |

## Paid, to decide

| What | Cost | Verdict |
|---|---|---|
| **Bureau of Meteorology** registered user: observations, warnings, radar | As in `docs/KEYS.md` (A$1,335 to set up, A$1,282 a year for FTP, more per product) | The same decision as Sydney's. Ask whether one registration covers both cities. Victoria's open products (river heights, tide predictions, Water Data Online) cover more than NSW's. |
| **ATDW** | As in `docs/KEYS.md` | Only if no event source opens up |
