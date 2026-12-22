# Keys, accounts and permissions

What to get so that Living Sydney can carry more data, in the order it is worth getting. Compiled on 3 December 2026 from
the registry (`registry/sydney/*.json`), where each source's record holds its endpoint, limits and licence. Keys go in `.env` under
the names below; an adapter whose key is missing stays dormant and says so in the app under Data sources.

"Ready" means the adapter is written and wakes when the key arrives. "Needs an adapter" means the key alone shows nothing.

## Free keys, in order of value

| # | Account | Sign up | `.env` name | What it adds | State |
|---|---|---|---|---|---|
| 1 | **Transport for NSW Open Data Hub** | https://opendata.transport.nsw.gov.au | `TFNSW_API_KEY` | Trains, metro, light rail, buses, ferries and alerts. On the same key, once the products are added to the application in the Hub: Trip Planner (station departure boards), Car Park (Park&Ride occupancy), Live Traffic Cameras, Live Traffic Hazards, Historical Traffic. | Held. Vehicles and alerts ready; the other products need adapters. One server per key: 5 requests a second, 60,000 a day. |
| 2 | **TomTom Developer** | https://developer.tomtom.com | `TOMTOM_API_KEY` | Road speeds across the network every 15 minutes, and incidents every 40, so that Sydney and Melbourne fit one free key. No card needed. | Ready |
| 3 | **Ticketmaster Developer** | https://developer.ticketmaster.com | `TICKETMASTER_API_KEY` | Concerts, theatre and sport for a week ahead. 5,000 calls a day. | Ready, but wants a Sydney venue list first |
| 4 | **API.NSW** | https://api.nsw.gov.au | (new) | One account, a key and secret per product. Subscribe to **WaterInsights** (dam levels: Warragamba and the rest) and **Fuel API** (FuelCheck prices; the data is CC BY-SA, share-alike). | Needs adapters |
| 5 | **eBird** | https://ebird.org/api/keygen | `EBIRD_API_KEY` | Bird sightings at public hotspots, and rare-bird notices. | Ready |
| 6 | **OpenAQ** | https://explore.openaq.org/register | `OPENAQ_API_KEY` | Reference air-quality monitors. The NSW air-quality network needs no key and is the better source; this is a fallback. | Ready |
| 7 | **SILO** (Queensland Government) | https://www.longpaddock.qld.gov.au/silo/ | (new) | Sydney Observatory Hill's daily record since 1859: normals and record highs and lows. Registration is an email address. | Needs an adapter |
| 8 | **BoM Space Weather Services** | https://sws-data.sws.bom.gov.au | (new) | Australian aurora alerts and watches, K index for the region. Read the terms shown at registration. | Needs an adapter |
| 9 | **Open Waters AIS token** | https://openwaters.io/ais/token/ | `OPENWATERS_TOKEN` | Ships already arrive without it; a personal token raises the limits. | Ready |
| 10 | **Open Charge Map** | https://openchargemap.org/site/develop/api | `OPENCHARGEMAP_API_KEY` | EV chargers with crowd-reported status. TfNSW's keyless list covers the locations. | Ready |
| 11 | **Cloudflare Radar** | https://dash.cloudflare.com (API token) | `CLOUDFLARE_RADAR_TOKEN` | Internet outages for Australia, country level. CC BY-NC. | Ready |
| 12 | **adsb.lol** | https://adsb.lol | `ADSB_LOL_API_KEY` | Aircraft under ODbL, for a public deployment (see below). Without owner or privacy data it shows only the airlines in `carriers` in `shared/cities/sydney.json`; a key halves the three minutes between its answers. The allowance (500 calls a day per address, 1,000 per key) is shared by every city on a server: set `ADSB_LOL_SHARED_BY` to their number, or they run out by evening. | Ready; Viveka getting one (7 December 2026) |
| 13 | **HERE** | https://platform.here.com | `HERE_API_KEY` | Road speeds and incidents; stands down when TomTom is set. Only if TomTom's free tier proves too small. | Ready |
| 14 | **OpenCelliD** | https://opencellid.org | (new) | Mobile towers, baked once. CC BY-SA. | Needs a bake step |

Not worth getting: **Open Electricity** (ex-OpenNEM), since the electricity reading now comes keyless from AEMO's own files. **aisstream.io** shuts down on 31 December 2026. **AISHub** is only for people who run and share an AIS
receiver. **SeatGeek** lists little in Australia. **PurpleAir** meters its API in paid points. **PredictHQ** is paid after a
trial. **NASA**, **USGS** and **NREL** keys served Boston's feeds or raise limits Sydney does not reach.

## Accounts for the bake

| Account | Where | For | Cost |
|---|---|---|---|
| **AWS** | https://aws.amazon.com | The 2019–20 NSW LiDAR point clouds sit in requester-pays S3 buckets: 604 tiles and 135 GB for the map before it grew west to Katoomba, roughly double now. A script needs credentials and pays the transfer. | Transfer charges, roughly the price of 135 GB out of S3 |
| **ELVIS** | https://elevation.fsdf.org.au | The same tiles without AWS: draw the box on the map, give an email address, receive download links. No account, but a person has to do it, in several orders. | Free |
| **ACMA** | https://www.acma.gov.au/radiocomms-licence-data | Radio and broadcast sites (Boston's FCC towers). A click-through licence before download. | Free |

## Permissions to ask for

A clean feed exists for each of these; its terms close it. A short email describing a personal, non-commercial, attributed
project is the whole cost.

| Whom | What | Why it matters |
|---|---|---|
| **City of Sydney** | The What's On event search: 1,199 events with coordinates | Would stand in for about eleven of Boston's calendars |
| **Sydney Airport** | Live security queue times and the flight board | Terms forbid automated retrieval and republishing without written permission |
| **Manly Hydraulics Laboratory** (data-request address on mhl.nsw.gov.au) | Fort Denison's observed tide, the Sydney waverider buoy, harbour webcams | The only observed water level; no licence is stated |
| **Port Authority of NSW** | Daily vessel movements and the cruise schedule | Which ship is due at the Overseas Passenger Terminal |
| **ARPANSA** | Gamma readings from the Lucas Heights probe | Republishing needs written approval |
| **ORRCA, NPWS (Wild About Whales)** | Whale sighting logs | No feed exists; ask whether one could |
| **adsb.fi** | Aircraft positions on a public site | Its licence is personal and non-commercial |
| **IODA (Georgia Tech)** | Internet outage signals on a public site | No data licence is stated |
| **ABC, City Hub, The Guardian, Concrete Playground** | Headlines and links from their RSS feeds | None states reuse terms for its feed |

## Paid, to decide

| What | Cost | Verdict |
|---|---|---|
| **Bureau of Meteorology** registered user: observations, warnings, radar | A$1,335 to set up, A$1,282 a year for FTP, more per product (radar A$1,098 a year) | The one that changes the picture: there is no other radar or official warning feed. Ask first whether a non-commercial project can be licensed for less. |
| **Airservices** NOTAM web service | A$4,020 a year and royalties | No |
| **ATDW** (tourism events) | Unpublished licence fee after a 30-day trial; key tied to one domain | Only if City of Sydney says no |
| **Geoscape Buildings** | Commercial | No; LiDAR gives the heights |
| **Open-Meteo** commercial plan | Monthly subscription (price not checked) | Only if the site becomes commercial; the free tier is non-commercial |
