# Land animals in Sydney and Melbourne: sources

Research for the natural-world plan, 5 December 2026. Scope: birds, mammals, bats, reptiles, frogs, insects and spiders on
land, in Sydney's box (south -34.10, west 150.27, north -33.60, east 151.40) and Melbourne's (south -38.16, west 144.60,
north -37.58, east 145.40). The Atlas of Living Australia, sea and river life, plants, and seasons and satellites belong
to the other sessions; where a project publishes only through the Atlas, this report says so.

Every figure below comes from a request made on 5 December 2026 between 01:09 and 01:38 UTC, by this session or by one of
three research agents it ran with the same rules (generic User-Agent, no keys, no accounts, nothing over 20 MB). The
appendix lists the requests. "Not requested" means nobody asked. Where an agent's figure carried the recommendation, this
session repeated the request and says "re-checked".

Candidate registry records are in `animals.records.json` beside this file.

## 1. The best finds, ranked by value for effort

| # | Source | City | What it gives | Form in the app | Effort | Status |
|---|---|---|---|---|---|---|
| 1 | **Flying-fox camps**: the national census on CSIRO's portal and NSW's 2026 roost list | Both | 26 census camps and 38 roosts in Sydney's box, 3 camps in Melbourne's (Yarra Bend, Doveton, Werribee Park), quarterly counts 2012–Aug 2022, CC BY 4.0 | Baked camp layer with a count history in each panel; with Open-Meteo, a live heat watch at each camp (§3) | Small | verified |
| 2 | **iNaturalist seasonal signals** from the adapter that already runs | Both | Christmas beetles (372 in Sydney since 1 Sep), cicadas (384 in 30 days), Bogong moths (2,546 and 1,875 in a year), the first channel-billed cuckoo (9 Sep), 68 and 70 dead vertebrates in 30 days | Feed events, a roadkill-proxy layer, a monthly "what to look for" list | Small | verified |
| 3 | **BirdWeather** acoustic stations | Both | 66,308 calls of 118 species from 77 stations in Sydney in 24 h; 40,415 calls, 111 species, 46 stations in Melbourne; seconds old; no key | Env reading (calls and species heard), dawn-chorus start, rule inputs (owls at night, the koel's arrival) | Small | **restricted**: terms forbid public display without Scribe Labs' written permission |
| 4 | **eBird with a key** (adapter written) | Both | Notable birds, hotspot sightings, checklists, daily regional statistics | Entities and events (written), an env reading | Small | needs-key; terms unread (bot wall); the adapter's 30 km circle misses the west of both boxes |
| 5 | **BioNet Animal Vehicle Strike**, with Transport for NSW's combined file | Sydney | 4,160 road-strike records in the box (kangaroos, wallabies, flying-foxes, koalas, wombats, owls), mostly from wildlife rehabilitation; newest a koala on 10 Nov | Baked hexbin layer; a feed event for each new koala strike | Small | verified |
| 6 | **NSW Arbovirus data** (mosquito counts and virus detections) | Sydney | 13,312 count rows and 207 virus detections at 20+ Sydney sites; weekly in season; CC BY | Env reading (mosquito abundance), feed events (Ross River virus found at a site) | Small | verified |
| 7 | **eBird Observation Dataset on GBIF** (CC BY 4.0) | Both | 2.70 M bird records in Sydney's box and 4.81 M in Melbourne's since 2015, to 2025 | Baked "birds usually here this month" by place | Medium | verified |
| 8 | **Threatened animals of a place**: BioNet's threatened-species profiles, the Victorian Biodiversity Atlas, the national list | Both | 69 threatened animals listed for the Cumberland subregion alone; VBA 1.02 M fauna records in Melbourne's box, fresher than the registry says | Panel for a clicked place | Small to medium | verified |
| 9 | **FrogID on GBIF** | Both | 110,317 validated frog calls in Sydney's box (31 species), 44,011 in Melbourne's (16); to Nov 2024; CC BY-NC | Baked frog-chorus layer by cell and month | Small | verified (non-commercial only) |
| 10 | **Nest cameras in season**: Sea-EagleCAM (Sydney Olympic Park) and the 367 Collins Street falcons | Both | Live streams on YouTube; eggs in July (eagles) and August (falcons) | A nest marker in season that opens the stream; no stills | Small | verified (link or embed only) |
| 11 | **Melbourne's fixed places**: ibis colonies (16, Lowe 2025), shorebird roosts (14), Melbourne Water's frog census (16,652 records), City of Melbourne's surveys | Melbourne | Named places with counts or species | Baked layers and panels | Small | verified |
| 12 | **Smaller citizen feeds through GBIF**: Butterflies Australia, QuestaGame, NatureMapr | Both | Newest 23 Nov, 28 Nov, 10 Oct | Feed events, alongside iNaturalist | Medium | verified (mostly CC BY-NC) |
| 13 | **Sydney's long bird surveys on GBIF**: Wolli Creek since 1967, North Sydney Wildlife Watch, Tempe, Greenway | Sydney | 33,415 to 44,702 records each | Panel: "sixty years of birds here" | Small | verified |
| 14 | **NSW H5 bird-flu planning areas** | Sydney | Gamay Botany Bay, Sydney Olympic Park, Manly's little penguins | Baked layer with a panel | Small | verified; licence unstated |
| 15 | **Animal strikes in Victoria's crash data** (already registered) | Melbourne | Crashes coded "Struck animal" (207 of 17,502 in a sample) | A filter in the existing crash bake | Small | verified |

The first two need nothing but work. The third is the most alive thing in this report and needs one letter. The camp layer
and the heat watch together would show something no other city map does: where the flying-foxes sleep (Sydney's census camps held 140,539 in
February 2015), and on which afternoons they are in danger.

**Record ids.** Each ranked find matches these candidate ids in `animals.records.json` (S = Sydney's list, M = Melbourne's):
1 `nffmp-flying-fox-census` (S, M), `nsw-flying-fox-roosts` (S), `wsu-flying-fox-monitor` (S, M; restricted);
2 `inaturalist-seasonal`; 3 `birdweather`; 4 has no new record, only the existing `ebird` entry and Appendix A;
5 `bionet-animal-vehicle-strike`, `tfnsw-animal-vehicle-strike`; 6 `nsw-arbovirus` (S), `vic-mosquito-surveillance` (M; restricted);
7 `ebird-eod-gbif`; 8 `bionet-threatened-species` (S), `vic-vba-fauna` (M, an update to the existing record); 9 `frogid`;
10 `sea-eaglecam` (S), `falcon-cam-367-collins` (M); 11 `melbourne-ibis-colonies`, `vic-shorebird-roosts`, `mw-frog-census`,
`com-fauna-surveys`; 12 `citizen-science-gbif`; 13 `sydney-bird-surveys-gbif`; 14 `nsw-h5-planning-areas`;
15 `vic-crash-struck-animal`. Also recorded: `birdata-gbif` and `acoustic-observatory` (verified); `movebank`, `xeno-canto`,
`magpie-alert`, `vic-swooping-birds`, `atsb-wildlife-strikes`, `feralscan` and `nsw-wildlife-rehab-dashboard` (restricted);
`ecosounds`, `motus`, `nsw-fire-ant-zones`, `nsw-varroa-heat-map` and `geelong-bat-sensors` (rejected).

## 2. Each source in detail

### 2.1 Sound

#### BirdWeather

- **What and who.** Scribe Labs' BirdWeather network: BirdWeather PUC devices and BirdNET-Pi and BirdNET-Go stations that
  listen around the clock and identify calls with BirdNET (Cornell Lab and Chemnitz University of Technology). A detection
  has a species, timestamp, confidence, probability, station, coordinates and often a short sound file.
- **Endpoint.** GraphQL at `https://app.birdweather.com/graphql`, documented at `https://app.birdweather.com/api`:
  `stations`, `detections`, `counts`, `topSpecies`, `dailyDetectionCounts`, `timeOfDayDetectionCounts`, each with `ne` and
  `sw` bounding boxes and a `period`. A `newDetection` subscription exists (not requested).
- **Key.** None: every query below was answered without one.
- **Inside the boxes** (requested at 12:10 AEDT):

  | | Sydney | Melbourne |
  |---|---|---|
  | Stations with detections, 24 h | 77 | 46 |
  | Detections, 24 h | 66,308 | 40,415 |
  | Species, 24 h | 118 | 111 |
  | Detections at confidence ≥ 0.7, last hour | 3,118 | 1,861 |
  | Detections, species, stations over 7 days | 490,558; 157; 82 | 242,031; 153; 47 |
  | Bat detections over 7 days | 0 | 270, one class ("Bats") |

  Commonest in 24 h, Sydney: Bell Miner 15,666, Noisy Miner 14,023, Rainbow Lorikeet 10,007, Sulphur-crested Cockatoo
  3,563, Spotted Dove 3,461, Pacific Koel 2,301, Laughing Kookaburra 1,705, and the Southern Boobook, an owl, 1,020.
  Melbourne: Noisy Miner 10,249, Little Raven 5,163, Rainbow Lorikeet 4,830, Eurasian Blackbird 4,557, Spotted Dove 3,863,
  Australian Magpie 2,287, Common Myna 1,323. No frogs or insects appeared among the 156 and 149 species of the week.
- **Freshness.** Seconds: the newest detection (12:10:17 AEDT) was stamped within a minute of the request.
- **Threatened species and people.** No obscuring of threatened species was seen. Station coordinates are often a home,
  given to five or more decimals, and some station names carry street names ("BirdNET-Go Albert Parade"). Owners may turn on
  "Location Privacy" (FAQ). The app should use positions rounded to a kilometre at most, and never station names.
- **Licence.** The Terms of Service (last updated 22 October 2022) grant "a limited, non-transferable, non-exclusive right
  to access and make personal and non-commercial use"; users may not "publicly display … or otherwise exploit the Services
  except as expressly permitted by Scribe", nor copy or store "any significant portion of the Content". The API documentation
  gives no separate data licence. **Restricted until Scribe Labs agrees in writing.**
- **Form.** Aggregates, not points: an env reading ("Heard in Sydney in the last 24 hours: 66,308 calls of 118 species"),
  the minute the dawn chorus begins (`timeOfDayDetectionCounts`), owls and frogmouths after dark, the Pacific Koel's return in
  spring. BirdNET makes mistakes, so use a confidence floor and counts, never a single detection.
- **Effort.** Small once permitted: one query per city every 5–15 minutes.

#### Australian Acoustic Observatory (A2O)

- QUT Ecoacoustics and partners; the Acoustic Workbench API at `https://api.acousticobservatory.org` answers site and
  recording metadata without a key. The data are "freely available … under a Creative Commons license, Attribution 4.0"
  with the A2O Data Submission and Usage Terms (not read in full).
- 352 sites nationally. Four inside Sydney's box, all on the Cumberland Plain near Richmond ("Cumberland Plain Dry A/B, Wet
  A/B", positions obfuscated); none within 0.3° of Melbourne's box. 31,748 recordings at the four; the newest was recorded on
  17 April 2026, about 7½ months ago (memory cards are collected in the field). Downloading original audio answered "You do
  not have permission".
- Form: a panel that plays a published clip of the Cumberland Plain at dawn, as history. **Effort medium. Verified.**

#### Ecosounds

- Same software (`https://api.ecosounds.org`): 1,241 public sites, 13 inside Sydney's box (seven at Sydney Olympic Park's
  ponds and brickpit, others at Hornsby Heights and Glenhaven), none in Melbourne's. The newest recording at any of them is
  from 15 December 2022. **Rejected:** four years stale.

#### xeno-canto

- API v2 answers 404 ("no longer available"); v3 without a key answers 401, and keys go only to "registered XC members who
  have verified their email address". GBIF's copy (dataset licence CC BY-NC 4.0) holds 551 bird recordings in Sydney's box and
  539 in Melbourne's (newest 11 Sep and 22 Oct 2026), a handful of frogs, bats and Orthoptera. Licences per recording are
  mixed and include no-derivatives (Sydney sample of 300: BY-NC-ND 132, BY-NC-SA 114, BY-SA 54), and recordists are named.
  **Restricted** (account). Link out from a species panel instead.

### 2.2 Sightings and counts

#### iNaturalist: slices of the feed already running

The `inaturalist` adapter takes the last 48 hours. The same API (no key; each observation under its observer's licence,
mostly CC BY-NC) gives more without a new source.

| Slice | Sydney | Melbourne | Query |
|---|---|---|---|
| Verifiable observations 28 Nov–5 Dec, by group | insects 4,216, birds 1,197, spiders 895, reptiles 334, mammals 107, frogs 53 | insects 4,019, birds 1,602, spiders 847, mammals 127, reptiles 88, frogs 79 | `observations/iconic_taxa_counts` |
| Upload lag, 200 newest animal records | median 0.2 h (75th percentile 9.3 h) | median 2.5 h (20.4 h) | `order_by=created_at` |
| Obscured share of those 200 | 5.5 % | 6 % | same |
| Christmas Beetle Count project (118299) since 1 Sep; all time | 372; 4,001 | 85; 836 | `project_id=118299` |
| Great Cicada Blitz project (5188), all time | 15,805 | 0 | `project_id=5188` |
| Cicadas (Cicadoidea), last 30 days | 384 | 165 | `taxon_id=50190` |
| Bogong moth, last 12 months | 2,546 | 1,875 | `taxon_id=200008` |
| Funnel-web spiders (Atracidae), 30 days; 12 months | 8; 95 | not requested | `taxon_id=860664` |
| Grey-headed flying-fox, last 30 days | 39 | 44 | `taxon_id=40905` |
| Koala, last 12 months | 91, none obscured | not requested | `taxon_id=42983` |
| Channel-billed cuckoo, first record since 1 Aug | 9 Sep 2026 (128 since) | not requested | `taxon_id=1940&order=asc` |
| Annotated dead, all animals and plants, 30 days | 182 | 193 | `term_id=17&term_value_id=19` |
| Annotated dead, vertebrates, 30 days | 68 | 70 | plus `iconic_taxa=Mammalia,Reptilia,Amphibia,Aves` |
| "Powerful Owls of Sydney" project (252188) | 1,709 in the box, every record obscured | 0 | `project_id=252188` |
| Tree hollows project (former Hollows as Homes) | 511 | 1,016 | project `tree-hollows-and-significant-habitat-trees-in-australia` |
| Bird species ever recorded in December, research grade | 257 | 242 | `observations/species_counts?month=12` |

- **Form.** Feed events for the season's turns ("First channel-billed cuckoo of the spring reported in Sydney", "Christmas
  beetles: <n> reports this week", Bogong moth nights in Melbourne); a 30-day layer of dead vertebrates as a roadkill proxy;
  a "what to look for this month" list from `species_counts`, baked weekly.
- **Cautions.** These are reports, not surveys: counts follow people and publicity (the Christmas Beetle Count, bioblitzes).
  The "dead" annotation also covers window strikes and insects; keep to vertebrates. Same privacy rules as the adapter.
- **Effort small. Verified.**

#### eBird API: what the key unlocks

- **Who.** Cornell Lab of Ornithology; `https://api.ebird.org/v2/…`, key in the `x-ebirdapitoken` header. The Postman
  collection documents it (read).
- **Without a key** (tested): `data/obs/geo/recent`, `ref/hotspot/geo`, `ref/hotspot/AU-NSW` and `ref/region/info/AU-NSW`
  answer 403; `ref/taxonomy/ebird` answers 200 (the taxonomy is open).
- **With a key** (documented, not requested): recent and notable observations within 50 km of a point, up to 30 days back,
  only the most recent per species; observations of one species; historic observations for a region on any date since 1800;
  the recent checklists feed (up to 200) and checklists on a date; regional statistics on a date (checklists, species,
  contributors, "updated every 15 minutes"); Top 100 contributors; a region's species list; hotspots within 500 km and hotspot
  details.
- **A gap in the written adapter.** It asks for 30 km around the city centre. Sydney's box runs about 87 km west of the
  centre, so Penrith and the Blue Mountains lie outside the circle, and even the 50 km maximum would not reach them;
  Melbourne's box runs about 38 km south and east. Cover each box with several circles, or with region codes (listing
  subregions needs the key: not requested).
- **Terms.** Not read. `birds.cornell.edu` answered curl with a Cloudflare block and the page reader with 403;
  `ebird.org/about/products-access-terms-of-use` returned a bot challenge. The owner should read the eBird API Terms of Use and
  the eBird Data Access Terms of Use in a browser before switching the key on.
- **Form.** Written already: notable birds as events, hotspot sightings as entities. Add regional statistics as an env
  reading and hotspots as a baked layer. **Effort small. needs-key.**

#### eBird Observation Dataset on GBIF

- Cornell's "EOD – eBird Observation Dataset" on GBIF, licence CC BY 4.0 (dataset metadata modified 27 Oct 2026, publication
  date 1 Oct 2026). Search and facets need no key: `https://api.gbif.org/v1/occurrence/search?datasetKey=4fa7b334-ce0d-4e88-aaae-2e0c138d049e`.
- **Inside the boxes, 2015–2026:** Sydney 2,697,626 records; Melbourne 4,811,329. The newest year is 2025 (Sydney 524,414
  that year; Melbourne 784,013): the dataset is republished yearly, so it runs up to about two years behind. The ALA session
  reports a separate eBird copy in the Atlas under CC0 whose newest record is 31 August 2026.
- **Form.** The ground for baked products: birds usually present at a place in a given month, how many species a park or
  wetland holds, "this week in other years". Build from GBIF facets (species by month within a cell), not a bulk download;
  a full download would need a free GBIF account. **Effort medium. Verified.**

#### NSW BioNet

- **Who.** NSW Department of Climate Change, Energy, the Environment and Water. OData at
  `https://data.bionet.nsw.gov.au/biosvcapp/odata/`, no key. Every record read carries `"dcterms_rights": "CC-BY 4.0"`.
- **Collections.** SpeciesSightings_CoreData, _CoreDataExtended, _AdditionalMeasurementsOrFacts, _DeletedRecords;
  ThreatenedBiodiversity_Species, _Populations, _EcologicalCommunities, _KeyThreateningProcesses, _TSGeographicData,
  _TECGeographicData, _TPGeographicData; SpeciesNames; Thesaurus; SystematicFloraSurvey_SiteData; four vegetation sets;
  Mitchell landscapes. There is no systematic fauna survey collection.
- **Sightings in Sydney's box** (animals, `eventDate ge '2026-10-01'`): 72, the newest dated 10 Nov 2026, so about 25 days
  behind. By source: scientific licences 44, the I Spy Koala app 17, default sightings 11. Koalas (Endangered) are 27 of the
  72, and 236 since 1 Dec 2025. Observers appear as codes ("The observer name has been changed to a unique User ID");
  locality and remarks are withheld; sensitive species are generalised (all 72 here were "Not Sensitive").
- **Threatened species.** ThreatenedBiodiversity_Species gives each species' state and Commonwealth listing, a description and
  its distribution (as HTML). TSGeographicData lists where each occurs by bioregion subregion: 69 threatened animals for the
  Cumberland subregion alone, among them the Australasian Bittern, Bush Stone-curlew, South-eastern Glossy Black-Cockatoo,
  Eastern Pygmy-possum and Large-eared Pied Bat. Queries take 14–25 s.
- **Form.** A baked panel for a clicked place ("Threatened animals known from this part of Sydney", with status and a line of
  description); a koala layer for the south-west from I Spy Koala and licensed surveys, refreshed weekly. **Effort small to
  medium. Verified.** The record `nsw-bionet-sightings` already in the registry covers the sightings.

#### Victorian Biodiversity Atlas (VBA)

- **Who.** DEECA, on Vicmap's GeoServer (`https://opendata.maps.vic.gov.au/geoserver/wfs`), no key. DataVic lists every VBA
  dataset under "Creative Commons Attribution 4.0 International" (the high-accuracy fauna set's metadata modified 30 Nov 2026).
- **Layers in Melbourne's box:** `vba_fauna100` (DataVic: high spatial accuracy) 316,885 records; `vba_fauna25` (moderate to
  low accuracy) 707,659; `vba_restricted_1m` (sensitive species on a one-minute grid) 14,431. Dated 2025: 960 and 5,723;
  dated 2026: 299 and 577. Newest events 14 Sep 2026 and Aug 2026; snapshot dates run to 21 Nov 2026. About 2½ months behind.
- Fields: names, taxon type, counts, survey type, reliability, FFG and EPBC codes, project, and `collector`, which can hold a
  person's name (drop it). DataVic also has 1-, 5- and 10-minute grid summaries of VBA fauna (CC BY 4.0, DataShare order;
  not fetched).
- **Form.** Panel for a clicked place (threatened animals recorded nearby, by decade); a species-richness shading from the
  grid summaries. **Effort small. Verified.**

#### National list of threatened species

- DCCEEW's "Threatened Species State Lists" (data.gov.au, CSV, 694,716 bytes, extracted 3 Nov 2026, CC BY 3.0 AU): 2,223
  taxa with their national status and the states they occur in. Animals in NSW: 288 (birds 91, mammals 57, reptiles 37,
  frogs 29); in Victoria: 183 (birds 71, mammals 38). A lookup table to label threatened status consistently in both cities.
  **Small. Verified.**

#### FrogID (Australian Museum)

- GBIF dataset 47c9fee2-619a-481c-a114-386bc4748256 (from the Atlas, dr14760), licence CC BY-NC 4.0 (re-checked). Sydney's
  box 110,317 records of 31 species; Melbourne's 44,011 of 16 (re-checked). Newest 9 Nov 2024: the project releases its
  validated calls once a year (version 7 covers 10 Nov 2017 to 9 Nov 2024). Zenodo holds only versions 1–3.
- About 600 sensitive records are withheld; others are put on a 0.1° grid with 10 km uncertainty (Sydney 425 records on 16
  points: Giant Burrowing Frog, Green and Golden Bell Frog, Littlejohn's Tree Frog; Melbourne 534 on 14, Growling Grass Frog
  144). Observers are numeric ids.
- The site's terms (4.2): content is "for your personal, non-commercial use only", and users may not "prepare derivative
  works (including datasets)"; other uses go to research@frogid.net.au. The GBIF copy's CC BY-NC licence governs that copy.
- **Form.** A baked frog-chorus layer: which frogs call in each cell and month. **Small. Verified (non-commercial).**

#### BirdLife Australia

- **Birdata** on GBIF (dataset 4bf1cca8…, CC BY-NC 4.0, re-checked): Sydney's box 903,827 records (re-checked), Melbourne's
  1,572,086; newest 24 Jun 2026, so 5–6 months behind. `recordedBy` reads "Birds Australia". Birdata's own extracts come by
  request form, and "data files we provide may not be shared publicly, unless this is explicitly outlined in the terms of your
  data request". The ALA session gives the Atlas copy as CC BY-NC 3.0.
- **Aussie Bird Count.** The 2026 count (19–25 Oct) has no results yet ("Keep an eye out for the official results"); the
  statistics page needs a login. The 2025 headline: 5,014,889 birds, 63,990 participants, 153,855 surveys, 621 species; the
  top-20 lists are flipbooks; "© All rights reserved 2026". Facts only, attributed. **Restricted.**
- **Powerful Owl Project.** Records go into Birdata; no public data per site. The species stays obscured everywhere.
- **Birds in Backyards.** Entered through Birdata; four survey windows a year (Mar–Apr, Jun–Jul, Sep–Oct, Dec–Jan), usable as
  calendar prompts.

#### Smaller citizen projects

| Project | Where the data go | Licence | Sydney | Melbourne | Newest (S / M) | Verdict |
|---|---|---|---|---|---|---|
| Butterflies Australia | Atlas dr16457 → GBIF | CC BY-NC 4.0 | 2,514 | 557 | 23 Nov / 9 Oct 2026 | verified; feed events |
| QuestaGame ("Earth Guardians Weekly Feed") | Atlas dr1902 → GBIF e3ce628e | CC BY-NC 4.0 | 35,608 animals | 19,633 animals | 28 Nov / 22 Nov 2026 | verified; feed events |
| NatureMapr | Atlas dr19123 → GBIF | "CC BY 4.0" on its site | 1,107 animals | 417 animals | 10 Oct / 8 Oct 2026 | verified |
| EchidnaCSI | BioCollect (Atlas only) → GBIF | CC BY 4.0 | 311 | 761 | 2024 / 2025 | stale |
| Zoos Victoria Moth Tracker (CeRDI) | Atlas dr22371 → GBIF | CC BY-NC 4.0 | 44 | 244 | 2020 / 2022 | stale; recent seasons only on its own map |
| ClimateWatch | Atlas dr1010 → GBIF | CC BY 4.0 | 30,362 | 10,142 | ends 2017 | stale |
| Wild Pollinator Count | own tallies paused since 2021; iNaturalist project 38054 | CC BY-NC 4.0, "No AI Training" | 672 | 355 | 6 Nov / 23 Nov 2026 | verified |
| WomSAT | its own map; not on GBIF | not read | — | — | — | restricted |
| Big City Birds / Wingtags | SPOTTERON app; wingtags.com 403 | SPOTTERON forbids access "other than through our officially published current interfaces" | — | — | — | restricted |
| DigiVol / Wildlife Spotter | Atlas only | — | no expeditions in the boxes | — | — | rejected |

Butterflies Australia and NatureMapr publish usernames, QuestaGame a player link: show none. One GBIF poller, keyed by
dataset and box, could carry the three fresh ones; the ALA session reports their fresher Atlas copies.

#### Council and club surveys

- **City of Melbourne** (Opendatasoft, CC BY 4.0): BioBlitz 2014 (670 records) and 2016 (1,356), bird transects Feb–Mar 2018
  (498), butterflies 2017 (4,056 walk rows), "Little Things that Run the City" insects (1,295, park names only), bats 2010
  (10). Historical; baked layers and panels. **Verified.**
- **Melbourne Water Frog Census** (DataVic, ArcGIS `Frog_Location_OpenData/FeatureServer/0`, CC BY 4.0): 16,652 records in
  the box (31,666 in all), 1960 to 20 Dec 2018, last edited 27 May 2022. Mixed with VBA records and surveys "largely targeting
  threatened species", whose points look exact: blur them. **Verified.**
- **Sydney on GBIF** (all CC BY): WCPS Bird Survey Project 44,702 records (1967–2021), Wolli Creek Preservation Society
  33,415 (1967–2013), Wildlife Watch North Sydney 15,132 (1995–2025), Tempe birdos 4,463 (2014–24), Birdos along the Greenway
  1,654 (2016–20), Curl Curl Lagoon 811 (2017–18), City of Sydney Council Fauna Sightings 370 (2010–15); NSW Bird Atlassers
  349,003 to 2013. **Verified.**
- **City of Sydney "Wildlife watch"** is a Survey123 form whose submissions are not published ("© City of Sydney. All rights
  reserved"). **Restricted.**
- **Sydney Olympic Park** published its 2025 spring census as a news page: 101 species and 19,051 birds at 44 sites.

#### Victorian shorebird roosts

- DEECA's `shorebird_roosting_sites` on the Vicmap WFS (CC BY 4.0, metadata modified 2 Dec 2026), made for the Oil Spill
  Response Atlas: 14 sites in Melbourne's box with a name, roost class and the birds that use them. No count dates. Baked
  layer, small. The water session lists the same layer; one of us should take it.

### 2.3 Colonies and camps

#### National Flying-fox Monitoring Programme on CSIRO's portal

- The national quarterly census by McKeown, Vanderduys and Westcott (CSIRO), collection csiro:64370 v4, DOI
  10.25919/tfhg-ej16, published 26 Feb 2026. The Commonwealth viewer "was decommissioned on 25 June 2025"; the data.gov.au
  census (93d86dd9…) is restricted and the camp register inactive.
- Endpoint: `https://data.csiro.au/dap/ws/v2/collections/73482` (header `Accept: application/json`); files
  `…/73482/data/93699200` (grey-headed, 88,653 bytes), `…/93699202` (black, 102,098 bytes), `…/93699199` (little red,
  96,380 bytes). No key. Licence "Creative Commons Attribution 4.0 International Licence" (re-checked).
- One row per camp, one column per quarter. 747 camps in the grey-headed file. Sydney's box: 26 (re-checked): Avalon,
  Balgowlah, Cabramatta, Camden/Brownlow Hill, Campbelltown, Centennial Park, Clyde, two at Emu Plains, Gladesville, Gordon,
  Kareela, Kareena Park, Kurnell, Macquarie Fields, Menai, Oatley, Parramatta Park, Penrith, Ropes Creek, Sydney Botanic
  Gardens, Warriewood, Wetherill Park, Windsor, Wolli Creek, Yarramundi; black flying-foxes at 10, little reds at 3.
  Melbourne's box: Yarra Bend, Doveton, Werribee Park (re-checked).
- Last quarter, Aug 2022: Wolli Creek 12,640, Oatley 3,215, Balgowlah 1,410, Kareela 791, Avalon 690; Yarra Bend 550,
  Doveton 300, Werribee Park 0 (re-checked). Feb 2022: Yarra Bend 54,210, Doveton 13,400, Werribee Park 2,055; Sydney's
  counted camps 41,957. Sydney's box peaked at 140,539 in Feb 2015.
- **Freshness.** Columns run from Nov 2012 to Aug 2022 (May 2020 missing); the metadata's end date of 31 Dec 2023 is not
  borne out. About three years and four months old.
- The grey-headed flying-fox is listed Vulnerable, yet camps are public, council-managed places and the positions are
  published. No observer names.
- **Form.** A baked camp layer with each camp's count history in its panel. **Small. Verified.**

#### NSW flying-fox roost locations (2026)

- NSW DCCEEW on SEED: `datasets.seed.nsw.gov.au/dataset/e3334cdd-7831-4e84-858c-4b3d46189f32/…/tab-1-spatial-dataset-nsw-flying-fox-roost-locations.xlsx`
  (129,893 bytes), CC BY 4.0, resource modified 1 Sep 2026. A roost is "10 or more flying-foxes … for five or more
  consecutive days".
- 822 roosts statewide, 38 in Sydney's box (re-checked), each with name, census alternate name (a join key), coordinates,
  council, year formed and species (all 38 grey-headed, 13 black, 4 little red). No counts. Twelve are not in the national
  file, among them Hazelbrook, Lawson, Harrington Park, Narellan and Windsor Fairey Rd (formed 2025).
- It replaces the old "Grey-headed Flying-fox Camps" dataset ("no longer updated as of 25/10/16") and the 2001–08 camp
  polygons on data.gov.au (11 in the box). **Small. Verified.**

#### Australian Flying-fox Monitor and Heat Stress Forecaster (Western Sydney University)

- WSU's Lab of Animal Ecology: `flyingfoxes.info` with Shiny apps at `monitoring.flyingfoxes.info` and
  `heatstress.flyingfoxes.info`. It merges the national census with NSW, Victorian, South Australian and Queensland counts,
  and shows each camp's "Latest recorded count" and a 7-day heat alert (MEDIUM at 38 °C, HIGH at 42 °C, "mortality likely"),
  rechecked "each hour". It is the only source of counts after 2022 and of live alerts.
- No public API (Shiny over websockets; not probed). Footer badge CC BY-NC-SA 4.0; "All mapped data are either open-access
  or shared for the Monitor by the Lab of Animal Ecology". **Restricted: ask WSU.**
- NSW still counts in February, May, August and November at 476 known roosts; the data are "available upon reasonable
  request" from NSW DCCEEW (Mo & Madden 2026, *Australian Mammalogy*).

#### Melbourne's ibis colonies

- Lowe 2025, *Australian Field Ornithology* 42:72–90 (PDF, 2.36 MB): breeding sites with coordinates to 0.01° and nest counts
  by season, mostly from eBird and Birdata. 16 Australian White Ibis sites in Melbourne's box, among them Jells Park (780 nests
  in 2022–23, 300 in 2023–24), Jack Roper Reserve (450 in 2020–21), Coburg Lake (300 in 2023–24), Royal Melbourne Zoo, Kew Golf
  Club Billabong and Edithvale–Seaford Wetlands; counts to 2023–24. The PDF states no licence.
- Form: a small baked layer built from the facts, with a citation; ask BirdLife before reusing the tables whole. **Small.**
- Sydney has no open list of colonies. Searches of SEED and DataVic for ibis, egret, rookery and breeding colony found only
  inland river reports.

#### Facts for panels

- Royal Botanic Garden Sydney's 14th compliance report (Aug 2026): its camp was dispersed in 2012; "no flying-fox
  observations" in 2025–26.
- Australasian Bat Society leaflet (about 2012): a colony formed in Melbourne's Royal Botanic Gardens in 1986, grew to
  20,000–30,000 by 2003, and was moved to Yarra Bend that year.

### 2.4 Tracked animals

- **Movebank.** Finding studies needs a login (`direct-read?entity_type=study` → 401). `service/public/json` answers without
  one but only for fully public studies whose ids are known. The open Movebank Data Repository has nothing inside the boxes;
  the nearest are Far Eastern Curlews tagged at Western Port (-38.23, 145.48), just outside Melbourne's box. **Restricted.**
- **Satellite-tracked flying-foxes** (Welbergen et al. 2020, *BMC Biology*: 201 animals among 755 roosts): Dryad
  doi:10.5061/dryad.mcvdncjz2, CC0, 1.3 MB. The file API answered 401 ("must have current bearer token") and the stream 403.
  A person can download it in a browser for a historical bake of journeys between Sydney's camps.
- **Motus.** The public receiver list (9,602 deployments, 362 in Australia) has none in either box. **Rejected.**
- **Australian Bird and Bat Banding Scheme.** The public search gives species summaries: grey-headed flying-fox 20,532
  banded (last Apr 2026), 1,939 recoveries (last Jul 2026), one banded at "GORDON SYDNEY" in 1990 and recovered 27 years
  later 607 km away. Facts for a panel; anything finer on request.
- **Powerful owls tracked by GPS in Melbourne** (Deakin): papers only. Roosts of a threatened owl should never be mapped.

### 2.5 Live cameras

| Camera | Run by | Where | Terms | Season |
|---|---|---|---|---|
| Sea-EagleCAM, Newington Nature Reserve, Sydney Olympic Park | BirdLife Southern NSW, since 2009 | YouTube @SeaEagleCAM4 (confirmed by oEmbed) | "© 2022 Sea-EagleCAM Team. All Rights Reserved." Link or embed only | Eggs June–early July (2026: 3 and 6 July); fledging about mid-October |
| 367 Collins Street falcons | Victorian Peregrine Project with Mirvac | YouTube @367collinsfalcons4 | No licence published. Link or embed only | 2026: four eggs by 31 Aug; season Aug–Dec |
| Taronga and Zoos Victoria cameras | the zoos | pages 404 | — | captive animals: rejected |

Form: a nest marker that appears in season and opens the stream. No stills without permission. **Small.**

### 2.6 Rescue, roadkill and conflict

#### BioNet Animal Vehicle Strike

- DCCEEW's roadkill layer of BioNet, listed by Transport for NSW on data.nsw:
  `https://mapprod2.environment.nsw.gov.au/arcgis/rest/services/EDP/BionetSpeciesSightings_Roadkill/MapServer/0/query`
  (ArcGIS REST, no key, 1,000 records a page). Each record: `"dcterms_rights": "CC-BY 4.0"` (re-checked).
- Sydney's box 4,160 records (re-checked), 1,310 dated 2024 or later; Melbourne's 0. Eastern grey kangaroo 1,343, swamp
  wallaby 1,054, grey-headed flying-fox 279, koala 228, bare-nosed wombat 228, fox 159, powerful owl 74, fallow deer 41. By
  source: the "Wildlife Rehab Database" 3,264, scientific licences 416, default sightings 268. This layer is how NSW rescue
  records reach the public.
- Newest event 10 Nov 2026, a koala (re-checked), about 25 days. Since July the only new Sydney records are 18 koalas; the
  rehabilitation records come once a year. Observers are user ids; the 76 sensitive records in the box are rounded to 0.01°.
- **Form.** Baked hexbin layer by animal group; a feed event for each new koala strike from a weekly poll; a rule input.
  **Small. Verified.**

#### Transport for NSW Animal Vehicle Strike

- `opendata.transport.nsw.gov.au` dataset 3a056ae1…: `wvs_public_20251215.xlsx` (11.6 MB) and a 5.8 MB geodatabase, CC BY.
  Road-crew "REMOVE DEAD ANIMAL" jobs (558 in Sydney's box), BioNet rehabilitation (1,055), IFAW's dead-animal app (240),
  iNaturalist (210), crashes 2021–23 (35): 2,098 rows. A yearly snapshot; newest Sydney row 2 Sep 2025.
- The iNaturalist sheet carries `user_login`, `user_name` and per-row licences including CC BY-NC: drop them. **Medium.
  Verified for a bake.**

#### Animal strikes in Victoria's crash data

- Victoria has no roadkill dataset (DataVic: 0). The registered `vic-road-crash-data` (CC BY, modified 9 Nov 2026) codes
  crashes "Struck animal": 207 of 17,502 in a 3 MB sample, newest 23 Jan 2026 in that sample; positions are in `node.csv`;
  the combined file is 70.9 MB (not downloaded); box count not computed. Injury crashes only, no species. **Small.**

#### Rescue organisations

- NSW's wildlife rehabilitation sector: a Power BI tool "current as of 30 June 2025", updated each September; no dataset (the
  records reach BioNet, above). WIRES: yearly impact reports. Sydney Wildlife: nothing published. Wildlife Victoria:
  statewide 2025 figures only ("189,417 requests for help", "114,636 native Australian animals assisted"). **Rejected as
  feeds**; an attributed yearly figure in a panel is possible.

#### Swooping birds

- DataVic's "Map of Victoria with locations of swooping birds populated by the public" (DEECA, CC BY 4.0, records from 29 Jul
  2016, metadata modified 4 Dec 2026): every resource is a DataShare order behind a login and cart; no WFS layer or CSV.
  Melbourne count not requested. **Restricted.** It would be the best seasonal layer here (August to December) if DEECA
  published it on the WFS.
- Magpie Alert and Victoria's swooping-bird page answered curl and the page reader with Cloudflare 403: terms not read,
  nothing scraped. **Restricted.**

#### Aviation wildlife strikes

- ATSB's National Aviation Wildlife Strike Dashboard: "updated on the 3rd Friday of each month"; exports of "up to 200 rows";
  "Can I download the whole database? No"; "for general statistical purposes only". **Restricted.**

### 2.7 Pests and health

- **NSW Arbovirus data** (NSW Ministry of Health, data.nsw, "Creative Commons Attribution", modified 1 Dec 2026,
  re-checked): `mosq_counts.csv` (11.3 MB, 75,121 rows; 13,312 in Sydney's box at 20+ locations including Parramatta,
  Penrith, Ryde, Sydney Olympic Park, the Georges River and the Northern Beaches) and `mosquito_virus_detections.csv` (942
  rows; 207 in the box: Ross River, Barmah Forest, Stratford, Edge Hill, Gan Gan). The newest count is 28 Nov 2026 (inland);
  the newest Sydney row is 2 May 2026, as this season's Sydney trapping is not yet reported; the newest detection is 25 Apr
  2026. Positions are "the mid-point of sites within a broader location". The weekly PDFs forbid reuse without permission;
  the CSVs do not. Form: an env reading (mosquito abundance at the nearest Sydney site) and feed events. **Small. Verified.**
- **Victorian mosquito surveillance**: Power BI only; health.vic's copyright says "You may not publish, reproduce, adapt …
  any part of this website". **Restricted.** The Buruli ulcer areas it names (updated 21 Oct 2026: Mornington Peninsula,
  Frankston and Langwarrin, south-eastern bayside suburbs, Essendon, Moonee Ponds, Brunswick West, Pascoe Vale South,
  Strathmore; possums "a major reservoir and amplifying host") are facts we could restate in our own words with a link.
- **FeralScan**: only through the Atlas, mirrored on GBIF, CC BY-NC 4.0. Sydney's box 16,269 records (fox 10,752, rabbit
  3,337, common myna 1,209, cat 489), Melbourne's 11,416 (fox 6,593, rabbit 3,688, myna 741, cat 200); the GBIF copy ends
  Feb 2026. A baked heat layer of foxes, rabbits and mynas if non-commercial use is settled. **Restricted.**
- **Avian influenza.** NSW's "H5 Bird Flu Planning Areas" (`portal.spatial.nsw.gov.au/server/rest/services/H5_Bird_Flu_Planning_Areas/MapServer/0`,
  item modified 24 Nov 2026, no licence stated): 34 areas statewide, 3 in Sydney's box: Gamay Botany Bay, Sydney Olympic
  Park, and the Manly little penguins (endangered; show coarsely; the water session's animal). **Verified; ask the licence.**
  outbreak.gov.au lists 13 current responses, none avian influenza.
- **Red imported fire ant.** NSW's emergency zones (ArcGIS, edited 29 Oct 2026): Sydney's box touches only the statewide
  "NSW Protection Zone". NSW detections are all on the far north coast. A status line, not a layer.
- **Varroa mite.** NSW's heat map stopped on 22 Nov 2024. **Rejected.** Electric and tramp ants: Queensland and NT only.
- **Bat lyssavirus and Hendra.** Wildlife Health Australia's six-monthly "Bat Stats" give state totals (NSW 0 and Victoria 0
  in Jan–Jun 2026); Hendra's southernmost case is near Newcastle (2021). **Rejected.**

## 3. What our own effort could make

1. **A heat watch for flying-fox camps.** Camp points from the CSIRO census and NSW's roost list, the forecast maximum at each
   from Open-Meteo (one request covers every camp: tested with the three Melbourne camps, which drew 34.4, 30.5 and 24.8 °C
   for 6 December), flagged at WSU's published thresholds of 38 °C and 42 °C. Feed events (in the form "<camp>: <n> °C
   forecast <day>; flying-foxes at risk"), a rule tying it to the camps' size, and nothing that claims to be WSU's alert.
2. **Flying-foxes leaving their camps at dusk.** Camps and their last counts are measured; the fly-out is not. A
   representative animation from each camp at sunset, labelled simulated in the same way as the cars, would be honest and
   would show the city's largest nightly migration.
3. **The calendar of the living year**, from data already here: the first channel-billed cuckoo and koel (iNaturalist,
   BirdWeather if allowed), Christmas beetles and cicadas, Bogong moth nights, falcon and sea-eagle eggs (from the camera
   pages), the Birds in Backyards and Aussie Bird Count weeks, the swooping season.
4. **Birds of this place and month**, baked from eBird's GBIF dataset (CC BY 4.0) by cell and month, with the long council
   surveys (Wolli Creek since 1967) as the story for their places.
5. **A Sydney roadkill layer** from BioNet and Transport for NSW (CC BY), cleaned of observer columns and non-commercial
   rows, with koala strikes as events; a Melbourne equivalent from the crash data's "Struck animal".
6. **A frog-chorus layer** from FrogID (non-commercial) and Melbourne Water's census: who calls where in which month.
7. **Threatened animals of a place**, from BioNet's profiles and subregion lists, the VBA, and the national list, with
   sensitive species at the precision their custodians publish.
8. **Small fixed layers**: Melbourne's ibis colonies (from Lowe 2025, cited), Victoria's shorebird roosts, NSW's H5
   watch sites, the nest cameras.
9. **Facts restated for panels**: the Royal Botanic Garden's empty camp, the Botanic Gardens colony's move to Yarra Bend in
   2003, the 27-year-old banded flying-fox from Gordon, Wildlife Victoria's yearly numbers, the 2025 Aussie Bird Count totals.

## 4. Keys and permissions to ask for

| Ask | From | For |
|---|---|---|
| eBird API key, and the owner to read the API and Data Access terms in a browser | Cornell Lab (an eBird account) | The written `ebird` adapter |
| Written permission to show aggregated detections (counts by species and hour per city) and to link clips | BirdWeather, Scribe Labs | Rank 3 |
| A feed or export of each camp's latest count and heat alert, with reuse terms | WSU Lab of Animal Ecology | Counts after 2022 and the official alert |
| Quarterly counts for Sydney's roosts, 2023–26 | NSW DCCEEW | Same |
| Counts after 2022 at Yarra Bend, Doveton and Werribee Park, and the monthly fly-out series | DEECA | Same, Melbourne |
| Whether the national census will continue past Aug 2022 | DCCEEW (speciespolicy@dcceew.gov.au) | Same |
| The swooping-bird dataset on the open WFS or as GeoJSON | DEECA wildlife policy | Melbourne's swooping layer |
| Mosquito surveillance as CSV under CC BY, as NSW does | Victorian Department of Health | Melbourne mosquitoes |
| The licence of the H5 planning areas and fire-ant zones | NSW DPIRD | Rank 14 |
| The rehabilitation table as CSV (council × month × animal group × reason × fate) | NSW DCCEEW | Rescue figures |
| Monthly rescue counts by council and animal group | WIRES, Sydney Wildlife, Wildlife Victoria | Rescue figures |
| A Birdata extract we may republish; Aussie Bird Count 2026 by postcode; reuse of the AFO ibis tables; Sea-EagleCAM stills | BirdLife Australia | Birds and the camera |
| Stills from the falcon camera | Victorian Peregrine Project | The camera |
| Commercial or derivative use, if the project is commercial; the link to version 7 | FrogID (research@frogid.net.au) | Frogs |
| SPOTTERON's open-data download for Big City Birds | University of Sydney, Taronga | Tagged cockatoos and ibis |
| An extract of wombat sightings and mange reports | WomSAT | Wombats |
| Recent Moth Tracker seasons | CeRDI, Zoos Victoria | Bogong moths |
| Yearly wildlife-strike counts at Sydney, Melbourne, Avalon and Moorabbin | ATSB | Airport panels |
| Aggregated banding and recovery locations in the boxes | ABBBS (abbbs@dcceew.gov.au) | Panels |
| Permission and a seasonal export | Magpie Alert's operator | Swooping |
| Accounts, if the owner wishes: GBIF (downloads), Movebank, xeno-canto | the owner | Downloads and tracks |

## 5. Looked at and rejected

| Source | Why |
|---|---|
| Ecosounds sites in Sydney | Newest recording December 2022 |
| Motus | No receivers in either box |
| Movebank Data Repository | Nothing inside the boxes |
| data.gov.au national flying-fox census, camp register; NSW's old camps dataset; 2001–08 camp polygons | Restricted, inactive, frozen in 2016, or stale |
| Geelong's bat-camp sensors | Live, but at 144.38° E, outside Melbourne's box |
| ClimateWatch, EchidnaCSI, Moth Tracker (GBIF copies) | Stale (2017, 2024–25, 2020–22) or sparse |
| DigiVol and Wildlife Spotter | No expeditions in the boxes |
| Birds in Backyards, Powerful Owl Project | Reach the public only through Birdata |
| Aussie Bird Count statistics | Behind a login; results all rights reserved |
| xeno-canto API | Needs an account; mixed no-derivative licences |
| Zoo cameras | Captive animals; pages gone |
| WIRES, Wildlife Victoria, NSW rehabilitation dashboard as feeds | Yearly reports and dashboards, no data |
| ATSB strike dashboard | 200-row exports, no bulk |
| Magpie Alert, Victoria's swooping page | Bot wall; terms unread; nothing scraped |
| Varroa heat map; fire-ant zones; electric ants | Frozen in 2024; nothing in the box; Queensland only |
| outbreak.gov.au RSS; NSW Avian Influenza EMZ layer | No outbreak items; one empty feature |
| ABLV Bat Stats; Hendra incidents | State totals only; none near either city |
| Victorian mosquito reports; Buruli text | Copyright forbids reuse |
| eBird Status and Trends | Terms page behind a bot challenge; not requested |

## 6. Open questions

1. **Is Living Sydney a non-commercial use?** iNaturalist already runs on CC BY-NC observations. FrogID, Birdata, FeralScan,
   QuestaGame, Butterflies Australia and xeno-canto are non-commercial too, and BirdWeather's terms speak of "personal and
   non-commercial use". The answer opens or closes a third of this report.
2. **eBird's terms** could not be read by machine. Someone has to read them before the key goes in.
3. **Accounts.** GBIF downloads, Movebank studies and xeno-canto all need one. The rules here forbade making them.
4. **BirdWeather's stations sit in people's gardens.** Even with permission, should the app show anything finer than the
   city's totals?
5. **Tone for deaths.** A koala killed on a road is a real event in the feed. Should it be one, and how is it worded?
6. **Simulated fly-outs.** Is a representative dusk animation from measured camps acceptable under "What is not observed"?
7. **Overlaps.** Victoria's shorebird roosts and the Manly penguins are also the water session's; the Atlas copies of FrogID,
   Birdata, FeralScan, QuestaGame and Butterflies Australia are fresher than GBIF's (the ALA session); the national
   "Species of National Environmental Significance" public grids (data.gov.au, CC BY 4.0, metadata 2023) were found but their
   size and format were not checked.

## Appendix A. Corrections to the registry

- `vic-vba-fauna`: DataVic gives "Creative Commons Attribution 4.0 International", not CC BY 3.0 AU; snapshots run to
  21 Nov 2026 and the newest records to Sep 2026, not 2024. `vba_fauna25` is the moderate-to-low accuracy set (707,659 records
  in the box), `vba_fauna100` the high-accuracy set (316,885). Updated candidate in `animals.records.json`.
- `nsw-bionet-sightings`: every record states "CC-BY 4.0" (the registry says "not re-read"). 72 animal sightings in the box
  since 1 Oct, newest 10 Nov.
- `ebird`: the adapter's 30 km circle around the centre misses the west of Sydney's box (Penrith, the Blue Mountains) and the
  edges of Melbourne's.

## Appendix B. Request log

Times UTC, 5 December 2026. "S" and "M" are counts inside Sydney's and Melbourne's boxes. Requests by this session first;
the agents' rows follow, condensed to those behind a figure above. The full logs of agents B (120 rows) and C (375 rows) were copied to
the group's notes folder (`side-session-notes/local_281329c1…/animals-request-logs/`); agent A's is condensed below.

### This session

| UTC | Request | HTTP | Result |
|---|---|---|---|
| 01:09 | api.ebird.org/v2/data/obs/geo/recent (no key) | 403 | — |
| 01:09 | api.ebird.org/v2/ref/hotspot/geo; ref/hotspot/AU-NSW; ref/region/info/AU-NSW | 403 ×3 | — |
| 01:09 | api.ebird.org/v2/ref/taxonomy/ebird?species=succoc,ausmag2,ausibi1 | 200 | 3 taxa |
| 01:09 | birds.cornell.edu eBird API terms (curl; then page reader for three terms pages) | 403; 403, 403, bot challenge | not read |
| 01:10 | app.birdweather.com/llms.txt; /api; /terms-of-service; /faqs | 200 | docs, terms (22 Oct 2022) |
| 01:10 | BirdWeather GraphQL `stations` in Sydney's box | 200 | first 100 stations; totalCount 200 |
| 01:10 | BirdWeather GraphQL `counts`, `topSpecies`, `detections` (24 h, 1 h) | 200 ×2 | S 66,308 / 118 / 77, 3,118 in the hour; M 40,415 / 111 / 46, 1,861; newest 12:10:17 AEDT |
| 01:16 | BirdWeather GraphQL 7 days, bats | 200 ×2 | S 490,558 / 157 / 82, bats 0; M 242,031 / 153 / 47, bats 270 |
| 01:11 | api.inaturalist.org/v1/observations/iconic_taxa_counts, d1=2026-11-28 | 200 ×2 | groups as in §2.2 |
| 01:11 | iNaturalist projects search (13 queries) | 200 | project ids |
| 01:11 | iNaturalist project 118299 (since 1 Sep; all time), 252188, dead (term 17/19), Cicadoidea | 200 ×9 | S 372, 4,001; owls 1,869 project-wide; dead S 182, M 193; cicadas S 384, M 165 |
| 01:15 | iNaturalist lag sample (200 newest, each box); species_counts month=12 | 200 ×4 | median 0.2 h and 2.5 h; 257 and 242 species |
| 01:15 | iNaturalist taxa lookups; Atracidae, Bogong, cuckoo, flying-fox, koala, dead vertebrates | 200 ×15 | as in §2.2 |
| 01:11 | data.bionet.nsw.gov.au/biosvcapp/odata (collection list) | 200 | 19 collections |
| 01:12 | BioNet ThreatenedBiodiversity_Species, _TSGeographicData, SpeciesNames ($top) | 200 ×3 | CC-BY 4.0 in records |
| 01:13 | BioNet TSGeographicData, Cumberland, Animalia, $count | 200 | 69 |
| 01:13 | BioNet SpeciesSightings_CoreData, box, Animalia, since 2026-10-01 | 400, 400, 200 | 72; newest 2026-11-10 |
| 01:13 | BioNet sightings, Koala, since 2025-12-01 | 200 | 236 |
| 01:13 | Vicmap WFS `resultType=hits` for vba_fauna100, vba_fauna25, vba_restricted_1m | 200 ×3 | M 316,885; 707,659; 14,431 |
| 01:13 | Vicmap WFS sorted samples; CQL by year 2025, 2026; newest by year and month | 200 (two 400s before encoding) | 960, 5,723; 299, 577; newest 2026-09-14, 2026-08 |
| 01:14 | api.acousticobservatory.org/projects/1/sites; /regions; audio_recordings/filter | 200 | 352 sites; S 4; 31,748 recordings, newest 2026-04-17 |
| 01:14 | acousticobservatory.org/data/ | 200 | CC BY 4.0 statement |
| 01:16 | documenter.gw.postman.com eBird collection | 200 | endpoints and limits |
| 01:17 | api.gbif.org EOD (4fa7b334…) in each box, 2015–2026; dataset record | 200 ×3 | S 2,697,626; M 4,811,329; newest year 2025; CC BY 4.0 |
| 01:17 | api.ecosounds.org/sites/filter (3 pages); audio_recordings/filter | 200 | 1,241 sites; S 13; newest 2022-12-15 |
| 01:18 | discover.data.vic.gov.au package_search VBA | 200 | CC BY 4.0 International |
| 01:19 | Vicmap WFS GetCapabilities; shorebird_roosting_sites in box; DataVic record | 200 ×3 | 14; CC BY 4.0 |
| 01:20 | data.gov.au SNES search; Threatened Species State Lists CSV (694,716 B) | 200 ×2 | 2,223 taxa; NSW 288 animals, Vic 183 |
| 01:29 | data.csiro.au DAP collection 73482; grey-headed file | 200 ×2 | CC BY 4.0; 747 camps; S 26, M 3; last column 1/08/2022 |
| 01:30 | SEED roost xlsx (129,893 B) | 200 | 822 roosts; S 38 |
| 01:30 | BioNet roadkill MapServer count and newest | 200 ×2 | S 4,160; newest Koala 2026-11-10, CC-BY 4.0 |
| 01:30 | data.nsw package_search arbovirus | 200 | "Creative Commons Attribution", modified 2026-12-01 |
| 01:35 | GBIF dataset doi 10.15468/wazqft; FrogID S and M; Birdata S; dataset searches (one count with a mistyped key returned 0) | 200 | FrogID CC BY-NC, S 110,317, M 44,011, newest year 2024; Birdata S 903,827 |
| 01:38 | api.open-meteo.com/v1/forecast at three Melbourne camps, daily max, 7 days | 200 | 34.4, 30.5, 24.8 °C on 6 Dec |

### Agent A: camps, colonies, tracked animals (01:16–01:26)

| UTC | Request | HTTP | Result |
|---|---|---|---|
| 01:16 | data.gov.au package_show 93d86dd9…; camp register; camp-boundaries34415; data.nsw f6628632 | 200 | restricted; inactive; 2001–08; frozen 2016 |
| 01:16 | SEED camp-boundary ZIP | 200 | S 11, M 0 |
| 01:17 | environment.gov.au ffc-wide.jsf | 200 | "decommissioned on 25 June 2025" |
| 01:17 | SEED nsw-flying-fox-roost-locations; xlsx | 200 ×2 | S 38; newest roost 2025 |
| 01:17 | DAP collections 73482; files 93699200, 93699202, 93699199 | 200 | S 26, M 3; Aug 2022 |
| 01:18 | wildlife.vic.gov.au flying-fox pages (curl and page reader) | 403 | not read |
| 01:18 | flyingfoxes.info; monitoring and heatstress apps | 200 | shells; thresholds; CC BY-NC-SA badge |
| 01:19 | sydneyolympicpark.nsw.gov.au spring-bird-census-2025 | 200 | ibis weekly average 136 |
| 01:20 | afo.birdlife.org.au article 2366/2397 | 200 | M 16 ibis sites |
| 01:20 | movebank direct-read entity_type=study | 401 | login |
| 01:21 | Movebank Data Repository (11 searches, item bundles) | 200 | nothing in the boxes |
| 01:22 | motus.org receivers/deployments CSV | 200 | S 0, M 0 |
| 01:23 | POST abbbs-search.pl (Pteropus poliocephalus) | 200 | 20,532 banded; 1,939 recoveries |
| 01:24 | Dryad flying-fox files | 401, 403 | not fetched |
| 01:24 | botanicgardens.org.au 14th compliance report | 200 | no flying-foxes 2025–26 |
| 01:24 | connectsci AM26026 (curl 403; page reader) | 403; read | 476 roosts; data on request |
| 01:25 | Geelong bat sensors, newest | 200 | newest 01:22:25 UTC; 144.38° E |

### Agent B: rescue, roadkill, pests, health (01:16–01:27)

| UTC | Request | HTTP | Result |
|---|---|---|---|
| 01:16 | BioNet roadkill MapServer: counts, by species, by source, by sensitivity; Melbourne | 200 | S 4,160 (1,310 since 2024), M 0; newest 2026-11-10 |
| 01:16 | DataVic swooping search; Metashare; DataShare; Opendatasoft | 200, 403, 200, 401 | order only |
| 01:17 | wildlife.vic.gov.au swooping; magpiealert.com | 403 ×2 | not read |
| 01:18 | NSW DPIRD Fire_Ants_Emergency_Zones queries | 200 ×6 | S: NSW Protection Zone only |
| 01:18 | Varroa_Dynamic_Heat_Map | 200 ×3 | layers to 2024-11-22; S 59 cells |
| 01:19 | GBIF FeralScan (111e0f70…) | 200 | S 16,269, M 11,416; CC BY-NC; to Feb 2026 |
| 01:19 | health.nsw.gov.au weekly reports pages; 28 Nov PDF | 200 | no detections yet this season |
| 01:20 | data.nsw arbovirus; mosquito_virus_detections.csv; mosq_counts.csv | 200 | S 207; S 13,312; newest Sydney 2026-05-02 |
| 01:20 | health.vic mosquito page; copyright; Buruli pages | 200 (one 404) | Power BI; restrictive; areas |
| 01:21 | outbreak.gov.au; RSS; current outbreaks | 200 ×3 | no avian influenza |
| 01:22 | Wildlife Health Australia Bat Stats June 2026 PDF | 200 | NSW 0, Vic 0 in 2026 |
| 01:22 | opendata.transport.nsw.gov.au AVS package; xlsx (11.6 MB) | 200 ×2 | S 2,098; newest 2025-09-02 |
| 01:23 | ATSB dashboard page | 200 | 200-row exports |
| 01:24 | NSW rehabilitation data pages; WIRES; Wildlife Victoria | 200 | dashboards, reports, statewide figures |
| 01:25 | H5_Bird_Flu_Planning_Areas queries | 200 (one 400) | 34 statewide; S 3 |
| 01:26 | Victorian crash data HEAD; accident.csv range | 200; 206 | 70.9 MB; 207 "Struck animal" in 17,502 |

### Agent C: citizen science, city data, cameras (01:16–01:32)

| UTC | Request | HTTP | Result |
|---|---|---|---|
| 01:16 | GBIF FrogID dataset; S, M; sensitive (10 km) | 200 | S 110,317, M 44,011; S 425, M 534 generalised |
| 01:17 | zenodo FrogID versions; frogid.net.au map-and-data; terms | 200 ×3 | v1–v3; v7 text; terms 4.2 |
| 01:18 | GBIF Birdata S, M, 2026 by month | 200 ×5 | S 903,827, M 1,572,086; newest 2026-06-24 |
| 01:18 | aussiebirdcount.org.au; /statistics; /2025-results; Birdata request terms | 200 ×4 | pending; login; 2025 totals |
| 01:20 | GBIF Butterflies Australia, EchidnaCSI, Moth Tracker, NatureMapr, QuestaGame, ClimateWatch (S, M, 2026) | 200 ×24 | as in §2.2 |
| 01:21 | wingtags.com; spotteron.net terms; questagame terms; womsat map; swifft.net.au | 403; 200 | as in §2.2 |
| 01:22 | iNaturalist projects: Christmas Beetle Count, Great Cicada Blitz, Wild Pollinator Count, tree hollows, Powerful Owls (S, M) | 200 ×10 | S 4,001, 15,805, 672, 511, 1,709; M 836, 0, 355, 1,016, 0 |
| 01:24 | City of Melbourne datasets (6) | 200 ×6 | 670; 1,356; 498; 4,056; 1,295; 10 |
| 01:24 | City of Sydney catalogue; Wildlife watch map | 200 ×2 | form only |
| 01:25 | DataVic frog census; Melbourne Water FeatureServer counts and dates | 200 ×4 | M 16,652; 1960–2018-12-20 |
| 01:26 | GBIF animals in each box by dataset; 79 dataset records; per-dataset counts | 200 | council and club surveys as in §2.2 |
| 01:29 | xeno-canto API v2; v3 | 404; 401 | retired; key |
| 01:29 | GBIF xeno-canto datasets (birds, frogs, Orthoptera, bats, mammals) | 200 | S 551, M 539 birds |
| 01:30 | birdlife.org.au eagle-cam; YouTube oEmbed; sea-eaglecam.org; egg page; falcon news | 200 | channels; eggs 3 and 6 July; four eggs by 31 Aug |
| 01:31 | taronga.org.au/tarongatv; zoo.org.au zootube | 404 ×2 | gone |
| 01:32 | GBIF City of Sydney Council Fauna Sightings | 200 | 370 |
