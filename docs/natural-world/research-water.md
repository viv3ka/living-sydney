# Life in the water: sources for Living Sydney and Living Melbourne

Research for the natural-world plan, 5 December 2026. It covers the sea off both cities, Sydney Harbour, Botany Bay, Port Hacking,
the head of Port Phillip, the estuaries, rivers, creeks, wetlands and ponds inside the two boxes, and the animals, plants and
plankton that live in them. Land animals (frog calls among them), plants on land, the Atlas of Living Australia as a platform, and
seasons and satellite greenness belong to the other four reports.

Every figure below comes from a request made on 5 December 2026 between 01:09 and 01:55 UTC with the generic client name
`open-data-client/1.0` and no personal details. Boxes: Sydney south -34.10, west 150.27, north -33.60, east 151.40 (the sea queries
reach east to 151.60 for context); Melbourne south -38.16, west 144.60, north -37.58, east 145.40. Where I write "not requested",
I did not fetch it. Nothing larger than about 3 MB was downloaded. `docs/natural-world/water.records.json` holds the candidate
records.

## 1. The best finds, ranked by value for effort

Value is what a visitor would see and how often it changes; effort is the adapter or bake work (small: a day or less on an existing
pattern; medium: a new parser or a bake step; large: new rendering or a data agreement).

| # | Source | City | What the city would gain | Form | Fresh | Effort |
|---|---|---|---|---|---|---|
| 1 | IMOS Animal Tracking Facility: acoustic receivers and quality-controlled detections (AODN GeoServer) | Sydney strong, Melbourne thin | The listening stations under the water, and which tagged animals each has heard: bull sharks in the harbour, white sharks off Bondi, kingfish, groper, Port Jackson sharks; 55 species in Sydney's box, 18 in Melbourne's | Baked layer of stations; panel per station; yearly sentences | Receivers to 13 Oct 2026; detections six-monthly (newest 8 Nov 2025) | Medium |
| 2 | NSW Food Authority shellfish harvest area status | Sydney (Georges River zones in the box; Hawkesbury zones just north) | Estuary health as it happens: oyster zones open or shut for algal blooms, rain or sewage | Events in the feed; env reading for the Georges River | Updated 12:18 on 5 Dec 2026; a Hawkesbury zone shut for an algal bloom on 2 Dec | Small |
| 3 | DAFF H5 bird flu events in wildlife (spreadsheet) | Both | Where bird flu has been confirmed in wildlife: terns at Sydney Olympic Park and Whale Beach, gulls at Port Melbourne, seals and dolphins on the Victorian coast | Events in the feed placed at the locality; an observation when a new event touches the map | Newest sample 27 Nov 2026; page updated 4 Dec | Small |
| 4 | NOAA-20 VIIRS chlorophyll and chlorophyll anomaly (CoastWatch ERDDAP) | Both | Whether the sea off the city is greener than usual: plankton blooms, upwelling | Env reading; input to a rule beside `sea-temp` | Anomaly 4 days old; plain daily 17 days old | Small (same ERDDAP client as `sea-temp`) |
| 5 | NSW estuarine macrophytes, marine habitats and marine protected areas (Fisheries NSW ArcGIS) | Sydney | Seagrass, mangrove and saltmarsh drawn in the water and on the shore (934 ha of mangrove, 600-odd ha of seagrass in the box); the ten aquatic reserves outlined | Baked layer; panel naming the reserve and its rules | Mapped 2022-2023 | Medium |
| 6 | Reef Life Survey sites and surveys (AODN `imos:ep_*`) | Both | The fish counted by divers at named reefs: 62 sites in Sydney, 25 in Melbourne | Baked points; panel listing species and counts for the last survey | Newest survey 4 Jun 2025 (Sydney), 14 May 2026 (Melbourne) | Small to medium |
| 7 | iNaturalist water life: Australasian Fishes project, seahorses, penguins, bluebottles, platypus | Both | Seahorses at Clifton Gardens and Williamstown, penguins at St Kilda breakwater, bluebottles on the northern beaches, platypus in the Yarra's creeks | A water filter on the existing `inaturalist` adapter; panels and counts | Same day | Small |
| 8 | IMOS National Reference Station Port Hacking and the coastal stations (Bare Island, Towra Point, Hobsons Bay) | Sydney; Melbourne one station | The monthly plankton sample: what was in a litre of the Tasman Sea, one of the southern hemisphere's longest ocean records (since 2009 in this collection) | Panel; a monthly feed item; baked series | Trips to 17 Nov 2026; counted plankton to 30 Apr 2026 | Medium |
| 9 | Victorian marine sanctuaries, habitat map, shorebird roosts and Ramsar wetlands (DataVic) | Melbourne | Point Cooke, Jawbone and Ricketts Point sanctuaries outlined; 14 shorebird roosts; seagrass from the 2023 statewide map | Baked layer; panels | Parks to 26 Nov 2026; habitat map 2023 | Medium |
| 10 | EPA Victoria Port Phillip Bay water quality (monthly fixed sites) | Melbourne | Chlorophyll, oxygen, temperature and nutrients at Hobsons Bay and the bay's centre each month since 1984 | Panel; a monthly sentence | Newest 22 May 2026 | Small |
| 11 | OBIS, with Happywhale's humpback sightings | Both | A baked list of what lives in each bay; humpbacks identified by their tails off Sydney | Baked species lists; Happywhale as seasonal counts | Happywhale newest 7 Nov 2026 | Small to medium |
| 12 | VicEmergency shark sightings | Melbourne | Shark sightings Life Saving Victoria and the VFA confirm | Extend the integrated `vicemergency` adapter | Live, none on 5 Dec | Small |

What did not make the table: the SharkSmart listening stations and catch reports (the site serves our client a Cloudflare
challenge), whale-count networks (no feed), and freshwater gauges of temperature and oxygen (none open). Section 3 says what our
own effort could make of them, and section 4 whom to ask.

## 2. Each source in detail

### Sharks, rays and tracked fish

**IMOS Animal Tracking Facility: acoustic receivers.** Run by IMOS (the Animal Tracking Facility) with the AODN; the receivers
belong to research projects, many of them NSW DPIRD's. Layer `imos:acoustic_installation_summary_map` on
`https://geoserver-123.aodn.org.au/geoserver/ows` (WFS 1.1.0, GeoJSON). No key. Licence CC BY 4.0 with IMOS's acknowledgement text
("Data was sourced from Australia's Integrated Marine Observing System (IMOS) – IMOS is enabled by the National Collaborative
Research Infrastructure strategy (NCRIS)...", from the catalogue record of the detections collection).

- Sydney: HTTP 200, 302 receiver deployments since the program began, 31 active (`active: Active`): curtains off Bondi and
  across the harbour heads deployed March to July 2026, an array around Botany Bay and Kurnell deployed September 2026, and seven
  Innovasea aquaHub receivers deployed 13 October 2026 at points that match beaches: near Balmoral (151.25, -33.82), the harbour
  entrance (151.27, -33.83), Bondi (151.28, -33.89), Maroubra (151.26, -33.95), Cronulla (151.16, -34.05), Manly (151.29, -33.79)
  and Narrabeen (151.31, -33.70). aquaHub receivers report by mobile network, so these are very likely the SharkSmart beach stations;
  that is my inference from position and model, not something the layer says.
- Melbourne: HTTP 200, 41 deployments, 3 active (deployed 3 December 2025 off Williamstown, Werribee and Beaumaris).
- Fields: receiver name, type (array, curtain, single), deployment and recovery dates, status. No project name.
- Form: a baked layer of stations under the water (a small glyph on the sea floor), with the active ones marked. Small effort once
  a bake step reads WFS.

**IMOS Animal Tracking Facility: quality-controlled detections (2007 - ongoing).** Same operator, licence and endpoint; layer
`imos:animal_tracking_acoustic_qc_detection_map`, one feature per tag deployment with a MultiPoint of the places it was heard and a
link to a CSV of detections on the AODN's file server. The catalogue says the collection "is updated on a six-monthly basis"; it
also has a cloud-optimised copy in the AWS Open Data registry (`aodn_animal_acoustic_tracking_delayed_qc`, not requested).

- Sydney: HTTP 200, 885 tag deployments heard in the box, 55 species. Most: bull shark 116, bluespotted flathead 100, yellowtail
  kingfish 97, Port Jackson shark 66, eastern blue groper 57, mulloway 42, Australian bass 41, yellowfin bream 32, spotted wobbegong
  32, luderick 31, grey nurse shark 25, white shark 17, tiger shark 10. Projects: NSW DPI Coastal and Estuarine Fish Tracking 280,
  DPI Artificial Reef Network 194, DPI Movements of Coastal Sharks 108, Cabbage Tree Bay Aquatic Reserve 60, Macquarie University's
  Port Jackson sharks 42, NSW DPI Shark Meshing Program 15. Newest detection: 8 November 2025 (a grey nurse shark), so the lag is
  about 13 months at worst and six at best.
- Melbourne: HTTP 200, 165 tag deployments, 18 species: snapper 107 (Victorian Fisheries, Port Phillip), southern bluefin tuna 13,
  kingfish 11, gummy shark 7, short-finned eel 4 (a project "to crack the mystery" of eel migration). Newest 20 October 2025.
- Caveat: the box filter seems to match a tag whose detections' envelope crosses the box (tags from Queensland's Cleveland Bay
  appear in Melbourne's list). Clip by the detection points from the CSVs, or from the AWS copy, before showing anything.
- The legacy layer `imos:atf_acoustic_qc_detections_map` (2007-2017, superseded) gave 7,688 station-level rows for Sydney, newest
  16 March 2017; it names stations (Sydney Gate, Bondi Line, Cabbage Tree Bay, Bronte-Coogee) and is useful only for history.
- Form: a panel for a clicked receiver ("heard here: 4 white sharks, 31 bull sharks, ... in the last year of data") and yearly
  sentences ("bull sharks were heard in the harbour from January to April"). Medium effort: a bake step that reads the CSVs for the
  tags in the box and aggregates by station and month. The AODN web app `animaltracking.aodn.org.au/api` answers 401: it needs an
  account, which I did not create.

**SharkSmart (NSW DPIRD): tagged-shark detections, drone and helicopter sightings, SMART drumlines, nets.** The live layer we want.
`https://www.sharksmart.nsw.gov.au/` and `/shark-activity` answer HTTP 403 with a Cloudflare challenge page ("Just a moment...") to
our client; so do the annual report PDFs under `/__data/assets/` and `https://www.dpi.nsw.gov.au/fishing/sharks`. I did not try to
get past the challenge. No documented feed was found; the registry's `sharksmart-listening-stations` record stands, with today's
test added in the candidates file. Restricted for us until DPIRD offers a route.

**Shark nets: the season's catch.** NSW's Threatened Species Scientific Committee publishes a yearly review of the Shark Meshing
(Bather Protection) Program on `environment.nsw.gov.au` (HTTP 200; the 2024-25 review is a 7-page scanned PDF, 3.2 MB). Read by OCR:
"223 animals were entangled in the nets during the period from 1 September 2024 to 31 March 2025, and ... 199 (89%) were
non-target animals"; 33% were released alive. The figures are for all 51 netted beaches from Newcastle to Wollongong, many of them
in Sydney's box. The per-beach tables are in DPIRD's annual performance report, on the blocked SharkSmart site. Form: a season
summary in a panel for a netted beach, written once a year by hand. Small effort, once permission and the per-beach table exist.
Licence of the review: environment.nsw.gov.au content is the NSW Government's; its own licence page was not read for this file.

**VicEmergency shark sightings.** The Victorian Fisheries Authority says a confirmed shark hazard is published as a VicEmergency
incident with a shark icon. The integrated `vicemergency` adapter reads `osom-geojson.json` and keeps only fires, warnings and SES
calls. I fetched `https://emergency.vic.gov.au/public/events-geojson.json` (HTTP 200, 24 features statewide): no shark item today,
so the category's name is unknown. Form: keep shark items in the existing adapter as events at the beach. Small, once one has been
seen. Licence as the `vicemergency` record (an information-source licence, not an open one).

### Whales, dolphins, seals and penguins

`sea-mammals` (iNaturalist, 30 days) already runs. What else exists:

**Happywhale, through OBIS.** Happywhale publishes its humpback sightings to OBIS as "Happywhale - Humpback whale in South Pacific
Ocean" (dataset `85d91292-efc6-4938-b6d4-17131ed4388f`), licence "Creative Commons Attribution Non Commercial (CC-BY-NC) 4.0". API
`https://api.obis.org/v3/occurrence?datasetid=...&geometry=...`, no key. Sydney box: 1,805 records in all, 1,391 since 1 January
2024; the newest of the 300 returned was 7 November 2026, so the lag is weeks, not months. Months with most sightings: June,
July, September and October. Melbourne box: not in the dataset list for the box. Form: seasonal counts ("humpbacks identified off
Sydney this season: N") or entities like `sea-mammals`. Small effort; the non-commercial licence needs a decision (section 6).

**ORRCA.** `https://www.orrca.org.au/pages/census` (HTTP 200): the 27th annual whale census was a single day, 28 June 2026. No
sightings feed or published table on the site. Its result reaches the news (one report gave over 1,950 whales on the east coast,
with a changed method). Unavailable as a feed; a yearly figure we could quote with permission.

**Cape Solander whale count and NPWS's Wild About Whales.** The Cape Solander Whale Migration Study (volunteers at Kurnell, inside
the box) counts northbound humpbacks dawn to dusk through June and July and gives its tallies to NPWS; no published daily table was
found (search only, not requested). `wildaboutwhales.com.au` now serves an unrelated gambling page (HTTP 200, title "Best Bitcoin
Casinos Australia 2026"): the domain has lapsed and must not be linked.

**Little penguins.** OBIS holds "Home range and core range of little penguins in Port Phillip Bay, Victoria, Australia (2008 - 2012)"
(22,199 records in Melbourne's box, CC BY-NC 4.0): GPS tracks of St Kilda's birds, a fine baked layer of where they feed. iNaturalist
had 11 little penguin observations in Melbourne's box in the 30 days to 5 December (newest at St Kilda Harbour on 3 December) and
none in Sydney's (Manly's endangered colony is obscured or unreported). St Kilda's count is kept by Earthcare St Kilda; no
published 2025-26 figure was found.

**Seals.** iNaturalist: one Australian fur seal in Melbourne's box in 30 days (Williamstown, 5 November), none in Sydney's;
`sea-mammals` already covers this. Chinaman's Hat (the haul-out in Port Phillip) is outside the box and has no data feed (search
only). The H5 spreadsheet below has seals and dolphins.

**H5 bird flu events in wildlife (DAFF).** `https://www.agriculture.gov.au/sites/default/files/documents/H5_bird_flu_events.xlsx`
(HTTP 200, 152 KB), linked from `agriculture.gov.au/campaigns/birdflu/latest-data` (page "last updated: 04 December 2026").
Licence: "Unless otherwise specified, you can use our material under a Creative Commons Attribution (CC-BY) 4.0 International
licence" (agriculture.gov.au/about/copyright). 757 events, sampled 15 June to 27 November 2026; columns Record id, Date sampled,
Jurisdiction, Local government area, Locality, Common name, Scientific name. NSW 88, Victoria 250. In councils around Sydney 17
(ibis at Punchbowl and Rosemeadow, greater crested terns at Sydney Olympic Park, Penrith, Padstow, Whale Beach and North
Turramurra); around Melbourne 68 (gulls at Port Melbourne, terns at Parkdale and Williamstown, an Arctic jaeger at Beaumaris on 18
November). Marine mammals nationally 18, Victoria 7 (common dolphins, Australian and long-nosed fur seals). Mostly birds: the
land-animals session should see it too (a note is in the shared notes folder). Form: events in the feed placed at the locality's
centroid, an observation when a new one touches the map. Small effort; the localities need a gazetteer (OSM place names). Weekly.

### Fish, reefs and the bottom

**Reef Life Survey.** Divers' standardised counts of fish (method 1) and invertebrates and cryptic fish (method 2), published by IMOS
on the AODN GeoServer: `imos:ep_site_list_public_map`, `imos:ep_survey_list_public_map`, `imos:ep_m1_public_map` and siblings.
Licence CC BY 4.0 per IMOS (the RLS catalogue record itself was not read). Sydney: 62 sites (The Ovens, Gordons Bay, Shelly Beach,
Fairy Bower, Cape Banks, Long Reef, Old Mans Hat, Fort Denison, Bare Island, Gunnamatta Baths and more), 779 surveys, newest 4 June
2025 at Middle Head South and Blue Fish Point; 23 surveys in 2025. Melbourne: 25 sites (Point Cooke, Jawbone, Ricketts Point,
Brighton, Williamstown breakwater, Point Gellibrand...), 114 surveys, newest 14 May 2026. Fish rows: 1,515 in Melbourne's box; the
same count for Sydney timed out at 60 s (the layer is large: query by survey). One Sydney survey (Middle Head South, 4 June 2025)
listed 15 fish species, most of them eastern hulafish (63), with old wives, white-ear, snapper and a cardinalfish. Form: baked
points at the reefs, a panel listing what divers counted last time. Small to medium effort.

**Australasian Fishes and other water life on iNaturalist.** Project 9358, "Australasian Fishes" (Australian Museum and Museums
Victoria). Sydney box: 924 observations in the 30 days to 5 December, newest 4 December (eels); 94,417 in all. Melbourne box: 133
in 30 days, newest 4 December (a short-headed seahorse); 17,690 in all. Seahorses (genus Hippocampus) in the last year: 176 in
Sydney (White's seahorse at Mosman and Clifton Gardens, newest 3 December), 101 in Melbourne (newest 4 December, Williamstown).
Bluebottles (genus Physalia) in Sydney: 4 in 30 days (Warriewood 23 November, Dee Why 16 November), 156 in the year. Platypus in
the last year: 17 in Sydney (newest 5 October), 42 in Melbourne (newest 3 December). Licences per observation (mostly CC BY-NC).
Form: the existing `inaturalist` adapter shows 48 hours of everything; a water filter (the project, plus marine and freshwater
taxa) could show 30 days, like `sea-mammals`, and drive panels for a beach or a creek. Small effort.

**OBIS.** `https://api.obis.org/v3/` (no key; licences per dataset). Sydney box: 5,411,908 occurrences in 165 datasets, most of them
microbial DNA (Australian Microbiome), then the IMOS tracking detections, iNaturalist's marine subset, eBird's marine records,
the Australian Museum's collections, IMOS larval fish. Melbourne box: 381,639 in 107 datasets (eBird marine, Australian Microbiome,
iNaturalist, the penguin tracks, Museums Victoria, the Victorian Biodiversity Atlas, the Port Phillip Bay Environmental Study
1992-1996). Records since 1 June 2025: 22,989 in Sydney, 7,595 in Melbourne. Form: a baked species list per bay or reef ("over 2,000
species recorded in Botany Bay"; the number is not yet computed). Medium effort; the ALA session may cover the same ground.

**Redmap.** Sightings of fish and other sea life out of their usual range, run by IMAS (University of Tasmania). The WFS behind the
data.gov.au listings (`https://geoserver.imas.utas.edu.au/geoserver/redmap/wfs`, layer `RM_SIGHTING_VIEW_DATA`) gave 337 sightings in
Sydney's box (newest 22 August 2023) and 35 in Melbourne's (newest 8 April 2023): the export stopped in 2023. The app's API
(`www.redmap.org.au/api/`) lists 3,092 published sightings but without places or dates in the list, and is built for the app's
accounts. data.gov.au licence "notspecified". Rejected for now; ask IMAS for a fresh export.

**Fisheries.** Fish stocking: NSW DPI's pages are behind the same Cloudflare challenge as SharkSmart; the VFA's fish stocking
database (`vfa.vic.gov.au/recreational-fishing/fish-stocking`, `/db/fishstockdatabase`) and its copyright page answer 403 with a
Cloudflare challenge. Not reachable for us. Recreational catch data: not found as open data for either state (search only).
Aquaculture leases: Fisheries NSW `Aquaculture_Marine_Leases` has 228 leases in Sydney's box (HTTP 200), mostly oyster leases in the
Georges River and Botany Bay; a baked layer if wanted.

**Artificial reefs, seahorse hotels, crayweed.** The DPI Artificial Reef Network appears only through its tracked fish (194 tags in
the IMOS data). Operation Crayweed (UNSW and Sydney Institute of Marine Science) has restored crayweed at more than 20 licensed
sites from Whale Beach to Little Bay, per Crown Lands; its experimental data are on Mendeley Data (2011-2023, not requested). No
dataset was found for the Sydney Harbour seahorse hotels (search only). These suit hand-written panels with a link, not data.

### Habitat

**NSW estuarine macrophytes (seagrass, mangrove, saltmarsh).** Fisheries NSW,
`https://spatial.industry.nsw.gov.au/arcgis/rest/services/PUBLIC/Estuarine_Macrophytes/MapServer/0` (ArcGIS REST, no key; the same
data as SEED's "Estuaries (including macrophyte detail)", Creative Commons Attribution 4.0). 15,938 polygons intersect the Sydney box
(HTTP 200). Area by type (hectares, summed by the server): mangrove 934, Posidonia 308, Zostera 269, saltmarsh 167, Posidonia and
Zostera mixed 33, Halophila 12. Largest: Botany Bay mangrove 454 ha and Posidonia 223 ha; Port Jackson mangrove 206 ha; Georges River
mangrove 179 ha; Narrabeen Lagoon Zostera 49 ha. Eleven estuaries. The sample read carried photo dates of 2022-2023 (the Marine
Estate Management Strategy mapping). maxRecordCount 1,000, so a bake pages through. Form: a baked tint in the water (seagrass meadows
dark green under the surface) and on the shore (mangrove and saltmarsh), with a panel naming the estuary and the hectares. Medium
effort; the single most visible gain for the harbour and Botany Bay.

**NSW marine habitats (seabed).** `.../PUBLIC/NSW_Marine_Habitats/MapServer/0`: 3,039 polygons in the box (reef, sand, and so on;
fields Habitat, Source, Confidence, DEPTH). Not sampled further. Pairs with the bathymetry candidate `nsw-bathymetry-mosaic`.

**NSW marine protected areas.** `.../PUBLIC/Marine_Protected_Areas/MapServer/0` (copyright "Fisheries NSW"; SEED lists the dataset
as CC BY 4.0 and the polygons as those submitted to CAPAD 2018). Eleven polygons in the box: aquatic reserves at Boat Harbour,
Bronte-Coogee, Cape Banks, Long Reef, Narrabeen, North Sydney Harbour and Towra Point, sanctuaries at Cabbage Tree Bay, Shiprock and
two at Towra Point. There is no marine park in the box. Form: outlines in the water; a panel with the reserve's name and the rule
("no-take sanctuary"). Small.

**Victorian marine sanctuaries.** DataVic's `parkres` on `https://opendata.maps.vic.gov.au/geoserver/wfs` (CC BY 4.0 on DataVic):
51 marine areas statewide; in the box Point Cooke Marine Sanctuary (292 ha), Ricketts Point (121 ha) and Jawbone (30 ha), version
date 26 November 2026. Form as for NSW. Small.

**Victorian statewide marine habitat map 2023.** DEECA, 24 habitat complexes from predictive modelling and older maps (CC BY 4.0).
Only through a DataShare order, which asks for an email address; I did not place one. The VFA's estuary seagrass maps on DataVic
cover Gippsland and western inlets, not Port Phillip. Medium effort once ordered.

**Victorian shorebird roosts, Ramsar sites and wetlands.** Same WFS: `shorebird_roosting_sites` 14 in the box (Charles Bates
Reserve, Cyril Curtain Reserve, rock platforms and breakwaters, with notes such as "cormorants and small numbers of turnstones in
summer"), `ramsar25` 8 polygons (Port Phillip Bay western shoreline), `wetland_current_nvr_map` 2,105, `estuaries` 9. Baked layers
and panels. Small.

**DEA Mangroves.** Geoscience Australia's yearly mangrove canopy cover from Landsat, STAC collection
`ga_ls_mangrove_cover_cyear_3` (licence CC-BY-4.0). Nine tiles in each search for 2023-2025 (Sydney searched from 150.9 east, Melbourne the whole box); newest year 2025. Cloud-optimised GeoTIFFs
on S3 (not downloaded). It shows change (dieback, spread) where the NSW map shows extent. Melbourne's box holds little mangrove;
the area was not measured. Medium effort; overlaps the seasons and remote-sensing session.

### Plankton, chlorophyll and blooms

**IMOS National Reference Station Port Hacking and the coastal stations.** AODN layers `imos:combined_bgc_map` (trips),
`imos:nrs_derived_indices_data` (per-trip indices), `imos:bgc_phytoplankton_*` and `imos:bgc_zooplankton_*` (counts by species), CC
BY 4.0. Port Hacking (PH100): 190 trips from 23 February 2009 to 17 November 2026, monthly. Indices for the newest trips are still
empty: counted phytoplankton, zooplankton and biomass reach 30 April 2026 (about seven months behind), CTD temperature and
chlorophyll fluorescence 14 August 2026 (16.5 weeks). The coastal stations in Botany Bay, Bare Island (433 trip rows, newest 20 August
2026) and Towra Point (402, newest 25 June 2026), and in Port Phillip, Hobsons Bay (146, 23 June 2020 to 21 May 2026). A request
for Port Hacking's species counts with a year filter answered 403 twice (a web firewall); the plain layer answered. Form: a panel
at Port Hacking ("last counted sample: 318,955 phytoplankton cells a litre, 2,944 zooplankton a cubic metre, 30 April") and a monthly
feed item when a trip appears. Medium effort; the lag means it is a record of seasons, not of today.

**Other plankton layers.** `imos:bgc_larval_fish_map` 1,172 features in Sydney's box, 0 in Melbourne's. `imos:aus_phyto_db_ongoing_map`
(the Australian Phytoplankton Database) 1,123 in Sydney's, 2,292 in Melbourne's. `imos:cpr_phytoplankton_map` (the Continuous
Plankton Recorder towed behind ships) 23 in Sydney's. `aodn:phytoplankton_sydney_harbour` 11 features, all October and November
2004. All historical; useful for a baked "what lives in the water" panel.

**Satellite chlorophyll.** NOAA CoastWatch ERDDAP (`https://coastwatch.noaa.gov/erddap/griddap/`), no key; licence attribute: "The
data may be used and redistributed for free but is not intended for legal use".
- `noaacwN20VIIRSchlanomratDaily` (NOAA-20 chlorophyll anomaly against climatology, 2 km): newest 1 December 2026 (4 days); off
  Sydney 27 of 35 sampled cells valid, values -0.28 to 1.41.
- `noaacwN20VIIRSchlaDaily` (4 km): newest 18 November 2026 (17 days); off Sydney all 48 sampled cells cloud on that day; in the north of Port
  Phillip 12 of 42 valid, 0.54 to 13.9 mg/m³ (the high end is turbid water near shore).
- `noaacwS3AOLCIchlaDaily` (Sentinel-3A OLCI): newest 2 December 2026; off Sydney only 2 of 48 cells valid, at 38 and 87 mg/m³,
  which look like cloud-edge artefacts.
- `noaacwNPPN20S3ASCIDINEOF2kmDaily` (gap-filled, science quality): newest 5 November 2026 (a month).
- S-NPP VIIRS products ended on 2 November 2026; IMOS's own MODIS Aqua ocean colour (`imos:srs_oc_aqua_chl_oc3_url`) ends at 25
  December 2024.
Form: an env reading `chlorophyll` (median of valid cells over the near-ocean box, and the anomaly), and a rule that speaks when the
anomaly is high for several days ("the sea off Sydney is greener than usual: a plankton bloom or upwelling"), next to
`sea-temp`'s marine heatwave. Small effort: `sea-temp` already reads ERDDAP. Cloud makes many days empty; the gap-filled product is a
month behind.

**Algal blooms.** No feed from WaterNSW (Cloudflare on its site; `waternsw-waterinsights` needs a key) or Melbourne Water (website
terms forbid reuse). EPA Victoria's water quality alerts page now redirects to "Check air and water quality"; its alerts live in
the website's map, whose route for water alerts was not established (the script names `/api/environment/air/alerts`; water
routes beyond `water/sites` and `water/yarra` were not found in the first bundle). The NSW shellfish status below is the best open
signal of blooms in an estuary.

**NSW Food Authority shellfish harvest area status.** `https://www.foodauthority.nsw.gov.au/industry/shellfish/status` (HTTP 200, 29
KB HTML). "The information below was last updated on 5 December 2026 - 12:18pm". 93 harvest zones statewide, 63 open and 30 closed;
each has an estuary, zone, classification, status, time and reason. Georges River (Botany Bay, in the box): Quibray Bay open, Woolooware
Bay open for depuration only. Hawkesbury River (just north of the box): Coba Bay and Marramarra closed "due to algal bloom which may
result in growing area contamination" (2 December, 3 pm), Kimmerikong closed for rainfall since 28 May; three others open. Licence:
"you may copy, distribute, display, download and otherwise freely deal with the material for any purpose on the condition that you
include on all uses the copyright notice: © State of New South Wales through the NSW Food Authority". robots.txt does not disallow
the page. Form: events in the feed ("Hawkesbury oyster zones closed: algal bloom"), an env reading for the Georges River, and a
rule pairing closures with rain. Small effort: one HTML table parser; zone boundaries are in the Fisheries NSW portal (not in the
public ArcGIS services listed), so place events at the estuary.

**Bluebottles and jellyfish.** No forecast or report feed. iNaturalist's Physalia counts (above) are the only data.

### Water quality as habitat

**Beachwatch NSW** (registry candidate `beachwatch-nsw`). Retested: HTTP 200, 246 sites, 101 inside the widened box; forecasts
Unlikely 78, Possible 9, Likely 4, not available 10, stamped 19:00 UTC on 4 December; newest lab result 2 December. The website's
script also names routes for site details, enterococci, annual grade, rainfall and water temperature trends and lab-result downloads
(`/trend/watertemp`, `/explore/lab_results`); only `/public/sites/geojson` and `/public/sites/rss` are offered as data feeds, and I
did not request the others. Water temperature at each sampling would be a good habitat reading: ask DCCEEW.

**EPA Victoria Port Phillip Bay water quality.** DataVic `epa-port-phillip-bay-water-quality-data`, CC BY 4.0, yearly;
`https://apps.epa.vic.gov.au/datavic/Data_Vic/MFSN/1984_07-2026_05_Port_Phillip_Bay_Water_quality_data.xlsx` (HTTP 200, 434 KB). 2,419
samples from 19 July 1984 to 22 May 2026; columns include chlorophyll a, Secchi depth, dissolved oxygen, salinity, temperature,
turbidity, nitrogen and phosphorus. Six sites current (Hobsons Bay, Central, Patterson River, Long Reef, Dromana, Corio); on 22 May
2026 Hobsons Bay read chlorophyll 0.7 and 15.4 °C. Form: a panel at Hobsons Bay and the bay's centre; a sentence when the new year's
file lands. Small.

**Streamwatch (Greater Sydney Landcare Network).** data.nsw `streamwatch` (Creative Commons Attribution; listing modified 11
February 2026). The data file is `data_20200827.xlsx` (HTTP 200, 1.99 MB): 11,305 surveys from 7 December 1990 to 23 June 2020, with
temperature, phosphate, oxygen, pH, conductivity, turbidity, nitrate, ammonia and E. coli by site. Newer surveys go to the ALA's
BioCollect portal (the ALA session's ground). Historical; a baked creek-health panel at most.

**Melbourne Water.** Its open-data hub (ArcGIS Online organisation `services5.arcgis.com/ZSYwjtv8RKVhkXIL`, 200 services listed):
- Frog Census records, `Frog_Location_OpenData` (DataVic says CC BY 4.0; Melbourne Water's hub says CC BY-SA 4.0): 31,666 records
  from 15 January 1960 to 20 December 2018; data last edited 27 May 2022. A historical layer, not the live census.
- Healthy Waterways Strategy 2018 habitat-suitability models (CC BY-SA 4.0 on the hub): `PLATY_HSM_HWS`, 8,233 stream reaches with
  current and target platypus suitability; fish and macroinvertebrate models exist (`FISH_HSM_HWS`, `MACROS_HSM_HWS`; layer 0 was
  not found, the right layer id not requested). Baked colour on the waterways: where platypus can live.
- Not listed as open data, so not for use without asking: `Platypus_Survey_Records` (701 presence/absence points, last edited 4
  September 2017), `Riparian_birds_observations` (215,002 rows), `Water_Quality_Monitoring` (136 site points), `Marine_Water_Quality`
  (50), `Waterwatch_WQ_group_GIS_info_view` (44 groups, with contact fields that must never be shown).
- Melbourne Water's platypus eDNA program (1,800 sites, 2021-2023, per its own pages) has no open dataset that I found.

**River temperature and dissolved oxygen.** BoM Water Data Online (KiWIS) has parameter types WT and DO, but `getTimeseriesList`
returned no series for either in either box (HTTP 200, empty). Victoria's WMIS (`data.water.vic.gov.au`) is CC BY 4.0 ("All material
provided on this website is provided under a Creative Commons Attribution 4.0 international licence") but offers no documented data
API; the host its scripts name answers as a bare search index, which I did not use. WaterNSW's real-time site is a stub to our
client and the keyed API covers dams. No open live source of water temperature or oxygen in rivers was found for either city.

**HawkesburyWatch (Hornsby Shire Council with Manly Hydraulics Laboratory).** Seven telemetered water-quality stations on the
Hawkesbury estuary (Gunyah Point, Mullet Creek, Bar Island, Calabash Bay, Crosslands Reserve, Courangra Point, Wisemans Ferry) with
algal-bloom, swimming and estuary-health pages at `mhlfit.net/users/HornsbyShireCouncil/` (HTTP 200). SEED lists the dashboard as
CC BY 4.0. All seven lie north of the box (context only), and the data come through MHL, whose terms the registry already marks
restricted (`mhl-realtime`).

### Fresh water

Platypus: iNaturalist (above), Melbourne Water's suitability model (above), the unlisted survey points (above); the Great Australian
Platypus Search's results are in reports (2021, 2024 Victoria) and not as open data (search only). The data.gov.au "Platypus eDNA -
Sample results" sets are Moreton Bay's in Queensland (HTTP 200), not ours. Eels: the IMOS tracking data hold four short-finned eels
from the eel-migration project in Melbourne's box; iNaturalist had eels in Sydney on 4 December. Native fish and fishways: the NSW
`Fish_Freshwater_Threatened_Species` and `NSW_Fish_Status` services exist on the Fisheries NSW server (HTTP 200; not counted in the
box); WMIS has a fish-passage page (not requested). Wetland birds: the Western Treatment Plant and Sydney Olympic Park are eBird
hotspots (the land-animals session's; eBird needs a key); Victoria's shorebird roosts and Ramsar polygons are above.

## 3. What our own effort could make

Lawful derivations from data we can read:

- **What the receivers heard.** From the IMOS QC detection CSVs for tags in each box: species heard per station per month, kept as a
  baked table and refreshed twice a year. Gives "white sharks were heard off Bondi in August and September" and a panel per station.
  CC BY 4.0 allows it with the IMOS acknowledgement.
- **Seagrass and mangrove per bay.** From the macrophyte polygons: hectares per estuary and type (done above for Sydney's box), a
  sentence for each bay's panel, and the meadows drawn under the water.
- **A greener-sea rule.** Chlorophyll anomaly plus `sea-temp`'s anomaly plus wind: "the sea off Sydney is cooler and greener than
  usual after three days of north-easterlies: upwelling" (marked inferred).
- **Estuary closures and rain.** Shellfish zones closing after rain, joined to the rain gauges already read: a correlation sentence.
- **A whale-season index.** Weekly counts of humpbacks from Happywhale (OBIS) and iNaturalist inside the box, from May to November,
  against the same weeks of past years. Honest about being citizen reports.
- **The shark-net season.** Once DPIRD's annual report is reachable or sent: catch by beach and species for the season, as a panel
  at each netted beach. The TSSC review's statewide totals (223 animals, 89% non-target, 33% released alive in 2024-25) can be
  quoted now with a link.
- **A species list per reef and bay.** From Reef Life Survey and OBIS: the fish and invertebrates recorded at each named reef,
  counted once at bake time.
- **Bird-flu context.** H5 events by council, placed at the locality: a seabird or seal death near the map becomes a sentence
  ("H5 bird flu confirmed in a greater crested tern at Whale Beach, sampled 5 November").

Needing a request (section 4): the SharkSmart detections, the Cape Solander tallies, ORRCA's census by site, Melbourne Water's
platypus eDNA results, MHL's estuary stations, DPIRD's net and drumline tables, St Kilda's penguin count, a current Redmap export.

## 4. Keys, accounts and permissions worth asking for

| Ask | Whom | What for |
|---|---|---|
| A feed or file of tagged-shark detections at the SharkSmart listening stations (and the station list); permission to fetch sharksmart.nsw.gov.au's reports | NSW DPIRD, Shark Management Program | The live shark layer; the per-beach net and SMART drumline catch |
| Whether the seven aquaHub receivers deployed 13 October 2026 are SharkSmart's, and whether their detections can be shared sooner than six-monthly | IMOS Animal Tracking Facility (AODN) | Station names and fresher detections |
| An account on the Animal Tracking database (only if the AWS copy and the WFS fall short) | IMOS Animal Tracking Facility | Detection-level queries |
| Cape Solander daily counts and Wild About Whales' sightings (the old domain has lapsed) | NSW National Parks and Wildlife Service | A daily whale count from Kurnell in June and July |
| The census by site and the sightings log | ORRCA | Whale counts beyond iNaturalist |
| Platypus eDNA results (2021-2023) and the licence of the platypus survey and riparian bird layers | Melbourne Water, Healthy Waterways team | Platypus in Melbourne's creeks |
| Terms and a route for HawkesburyWatch and harbour water quality | Manly Hydraulics Laboratory (already asked for tides in `mhl-realtime`) | Estuary oxygen, temperature, blooms |
| A documented route for water temperature and oxygen at WMIS gauges | DEECA (WMIS team) | River habitat readings in Melbourne |
| The statewide marine habitat map 2023 (a free DataShare order needs an email address) | DEECA, via DataShare | Seagrass and reef in Port Phillip |
| A route for water quality alerts (blooms, fish deaths) | EPA Victoria | Bay and river alerts |
| An export of the fish stocking database; access past the Cloudflare challenge | Victorian Fisheries Authority; NSW DPIRD for NSW stocking | Native fish released into Melbourne's lakes and creeks |
| Water temperature and lab-result routes | NSW DCCEEW (Beachwatch) | Harbour and beach temperature at each sampling |
| A current export of sightings (the WFS stops in 2023) and a licence | Redmap (IMAS, University of Tasmania) | Range-shifting fish off Sydney |
| St Kilda little penguin counts | Earthcare St Kilda; Phillip Island Nature Parks | A yearly figure for the breakwater colony |
| Streamwatch data since 2020 | Greater Sydney Landcare Network | Creek health in Sydney |

No key is needed for anything in the top twelve.

## 5. Looked at and rejected

| Source | Why |
|---|---|
| sharksmart.nsw.gov.au, dpi.nsw.gov.au fishing pages, vfa.vic.gov.au | HTTP 403 Cloudflare challenge to a plain client; not evaded |
| wildaboutwhales.com.au | Lapsed; now an unrelated gambling page |
| IMOS satellite tags off Sydney (`imos:aatams_sattag_nrt_profile_map`) | 28 profiles, all June-July 2013 |
| IMOS passive acoustic recorders (`imos:anmn_acoustics_map`), NRS real-time bio | 0 features in either box |
| IMOS MODIS Aqua ocean colour | Ends 25 December 2024 |
| S-NPP VIIRS chlorophyll | Mission ended 2 November 2026 |
| Sentinel-3A OLCI daily chlorophyll | Mostly cloud; the two valid cells off Sydney looked like artefacts |
| `aodn:phytoplankton_sydney_harbour`, `aodn:aodn_mhl_sst_map` | 2004 only; ends 2017 |
| Legacy IMOS detections 2007-2017 | Superseded by the ongoing collection |
| Redmap WFS and app API | Export stops in 2023; the API is the app's, without places |
| BoM Water Data Online for river temperature and oxygen | No series in either box |
| WMIS search host | Not a documented API |
| data.gov.au "Platypus eDNA - Sample results" | Moreton Bay, Queensland |
| Melbourne Water platypus survey, riparian birds, water quality site layers | Not published as open data; ask |
| HawkesburyWatch | North of the box and behind MHL's terms |
| Beachsafe (Surf Life Saving Australia) | Home page HTTP 200 is a 2 KB app shell; no data feed or terms of reuse found; nothing further requested |
| Coastalwatch, Dorsal | Commercial or app-only; not requested |

## 6. Open questions

1. Is Living Sydney a non-commercial use? Happywhale's OBIS data, the penguin tracks and most iNaturalist observations are CC
   BY-NC 4.0.
2. Are the aquaHub receivers deployed on 13 October 2026 the SharkSmart beach stations? Their positions match seven beaches; the
   layer does not say.
3. What category name does VicEmergency give a shark sighting? None appeared on 5 December; the adapter should log unknown
   categories until one does.
4. How should life under the water be drawn? Stations on the sea floor, seagrass meadows under the surface and tracked species
   in a panel all need the water shader to show depth, or a cut-away view.
5. The IMOS box filter appears to match a tag's whole detection envelope. The bake should clip by detection point; the AWS
   cloud-optimised copy may make that cheaper than the per-tag CSVs. Not tested.
6. Who takes the H5 bird flu events: this report or the land-animals one? They are mostly birds, with seals and dolphins.
7. Victoria's habitat map and Melbourne Water's platypus data both wait on an order or a request; Melbourne's water layer is thin
   until they arrive.
8. Not looked at for lack of time: the Two Bays Whale Project and the Dolphin Research Institute (Burrunan dolphins), NSW's "Great
   Big Little Penguin Count", the Sydney Olympic Park bird surveys, the Western Treatment Plant counts, CAPAD's Commonwealth marine
   parks (none lies in either box, as far as the state layers show), and Western Port's EPA water quality (outside the box).
