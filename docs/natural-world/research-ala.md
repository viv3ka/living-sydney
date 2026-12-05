# The Atlas of Living Australia for Living Sydney and Living Melbourne

Research for the natural-world plan, 5 December 2026. Every figure here comes from a request made that day between 01:08 and
01:26 UTC (12:08–12:26 AEDT): 701 logged requests, of which 687 answered 200, five 503 (page sizes above 100), three 403,
three 400, two 429 (rate limit) and one 401; the OpenAPI specs, terms pages and a header check were fetched alongside.
Requests carried the generic client name `open-data-client/1.0` and nothing else about us. No account was created and no key used. The full request log (time, name, status, duration, size,
URL) is in the shared notes folder as `ala-request-log.txt`; the queries behind each figure are listed at the end.

The boxes are the maps' own:

- **Sydney** `POLYGON((150.27 -34.10,151.40 -34.10,151.40 -33.60,150.27 -33.60,150.27 -34.10))`
- **Melbourne** `POLYGON((144.60 -38.16,145.40 -38.16,145.40 -37.58,144.60 -37.58,144.60 -38.16))`

The verdict of 3 December stands: the Atlas is no live sightings layer. In the 30 days to 5 December, 29,279 of Sydney's 29,402
dated records (99.6%) and 31,199 of Melbourne's 31,208 came from iNaturalist, and the Atlas's newest iNaturalist record was still
29 November, as it was on 3 December. What the Atlas does give is depth: about ten million records in each box, two thirds
(Sydney) to four fifths (Melbourne) of them birds, reaching back a century, from contributors that have no open interface of their own. That makes it the source for
what is *usual* — the baseline against which the live feeds can say what is early, late, rare or new.

## 1. Best finds, ranked by value for effort

| # | Find | What the app gets | Form | Effort | Tested |
|---|---|---|---|---|---|
| 1 | **Weekly seasonality baseline** (`ala-seasonality-weekly`) | "What is usually about this week": records per species for each week of the year, 2006–2025. Week 49 alone: 6,050 taxa from 139,453 records in Sydney, 5,451 taxa from 152,151 in Melbourne. | Baked product; input to a rule that compares the live feed to it | Medium: 52 requests a city, under 1 s and about 1.6 MB each | Yes |
| 2 | **First-of-season baselines** (from the same bake) | Usual arrival dates: the koel's fifth Sydney record falls between 22 Aug and 4 Sep in every year 2012–2025, Melbourne's between 14 Sep and 9 Nov; the first Sydney greengrocer cicada 5 Sep–16 Oct; the first humpback in the box 17 Apr–12 Jun. With live iNaturalist (and eBird once keyed), a rule can say "the first koel of the season, a week earlier than usual". | Rule input | Small once #1 exists | Yes |
| 3 | **Place panel** (`ala-place-panel`, `ala-spatial-intersect`) | Click a place: species recorded within 1 km since 2016 by group, the commonest species, and what the place is (protected area, bioregion, vegetation group, council). Lane Cove: 1,340 species, Pittwater subregion, eucalypt woodland. | On-demand panel, cached | Small to medium; 3 calls, 0.4–1.8 s each, behind a cache because of the rate limit | Yes |
| 4 | **Species cards** (`ala-species-profiles`, `ala-images`, `ala-conservation-lists`) | Common name, NSW or Victorian status and EPBC status, migratory-agreement listing, a picture whose own licence allows it, traditional names where held. | Baked lookup for taxa recorded since 2016; server cache for the rest | Medium | Yes |
| 5 | **Species lists per suburb, council and protected area** (`ala-area-species-lists`) | 343 ABS SA2 areas, 36 councils and 42 protected areas in Sydney's box, each one request of 0.8–1.6 s. | Baked; panel for a clicked suburb or park | Medium | Yes |
| 6 | **Threatened, migratory and pest species per box** | Sydney: 520 species with a NSW status (408 recorded since 2016), 421 with an EPBC status; Melbourne: 664 with a Victorian status (359), 250 EPBC. Migratory-bird agreements, weeds of national significance, notifiable pests. | Rule input; panel | Small | Yes |
| 7 | **Bird history without a key** (`ala-ebird-history`, `ala-birdata`) | eBird Australia (CC0) and BirdLife's Birdata, 4.8 M records in Sydney's box and 8.0 M in Melbourne's. Birdata has no public API: the Atlas is the open route to it. | Input to #1 and #2 | None beyond #1 | Yes |
| 8 | **New to the Atlas, not from iNaturalist** (`ala-recent-non-inat`) | Records loaded in the last 30 days with events in the last 90, eBird and iNaturalist aside: 2,103 in Sydney (BioNet 1,540, NSW weeds 349, Butterflies Australia 67…), 253 in Melbourne (VBA 214…). | A few events a day in the feed | Small | Yes |
| 9 | **Where people look** (`ala-record-density`) | Records per 0.01° cell in one request: 5,297 cells in Sydney, 4,455 in Melbourne. | Baked overlay, labelled as observation effort | Small | Yes |
| 10 | **Sensitive-species rules** (`ala-sensitive-data-service`) | Which taxa are generalised, by whom and to what distance (NSW 220 taxa, Victoria 137, BirdLife 72). | Rule input: never place a sensitive species more precisely | Small | Yes |

Not worth building: a live layer from the Atlas, BioCollect project listings, traditional names for these cities (the Atlas holds
none), the Atlas's spatial layers as baked ground (section 8).

## 2. The platform, service by service

### The gateway

Every service sits behind `https://api.ala.org.au/<service>/`, an AWS API Gateway. The documentation (docs.ala.org.au) says:
"The majority of the API endpoints across all published ALA services do not require authentication and are open to public
access", while "For API endpoints that provide write access and read access to sensitive or private data, the requestor (user or
machine) needs to be authenticated" with a JWT from the Atlas's OpenID service. A separate set of "Common" endpoints for the
`galah` packages needs an API key from ALA Support, "not used for authentication but rather for usage tracking, monitoring, and
rate limiting".

What the gateway did in practice:

- **Rate limit.** None is documented and no rate headers come back. After about 140 requests in one minute (01:22 UTC) two
  searches returned HTTP 429 with a 51-byte body; 23 seconds later requests succeeded again. Budget well under one request a second.
- **Page size.** Occurrence search with `pageSize` 101, 150, 200 or 500 returned HTTP 503; 100 works. Use facets for anything
  bigger, or the offline download.
- **Caching.** Responses carry `cache-control: no-cache, no-store` and no validators, so our conditional requests save nothing;
  cache on our side.
- **The spec and the gateway disagree.** Some paths marked open answer 403 "Missing Authentication Token" through the gateway
  (`spatial-service/intersect`, `data-quality/.../activeProfile`) but work on the older hosts (`spatial.ala.org.au/ws`,
  `biocache-ws.ala.org.au/ws`, `biocollect.ala.org.au/ws`). One path marked locked, the full occurrence record
  `/occurrences/occurrences/{uuid}`, answered 200 without a token. Of the 15 OpenAPI specs read, the open operations were:
  occurrences 72 of 90, species 11 of 15, lists 24 of 34, images 29 of 50, metadata 7 of 14, namematching, sensitive, spatial
  and fieldguide all, surveys 2 of 12, ecodata 2 of 25, profiles none, common none.

### Services

| Service | Endpoint tested | Key | Result on 5 Dec | What a city can use it for |
|---|---|---|---|---|
| Occurrence search (biocache) | `GET /occurrences/occurrences/search?q=*:*&wkt=…&fq=…&facets=…&flimit=-1&fl=…&sort=…` | none | 200, 0.1–10 s; 583 indexed fields (`/occurrences/index/fields`, 134 KB) | Everything in sections 3–5: counts, facets by any field, records of 100 at a time, `lat`/`lon`/`radius` searches |
| Facet counts | `GET /occurrences/occurrences/facets?facets=species&flimit=0` | none | 200, 0.4 s: distinct values (29,010 species in Sydney) | Distinct counts; note the path is `occurrences/occurrences/facets` (the singular `occurrence/facets` gave 403) |
| Explore | `GET /occurrences/explore/groups`, `/explore/group/{group}` | none | 200, 0.4–6.6 s | Species and counts for an area or radius: the place panel |
| Full record | `GET /occurrences/occurrences/{uuid}` | none in practice | 200, 0.2 s, 34 KB | Raw and processed values, assertions; not needed for products |
| Grid fields | `point-1`, `point-0.1`, `point-0.02`, `point-0.01`, `point-0.001`, `point-0.0001` | none | facets 200 (`point001`, as written in records, gives 400) | Counts per cell |
| Contextual fields | `cl11170` councils 2023, `cl11178` SA2, `cl11033` CAPAD 2020, `cl1049` IBRA subregions, `cl2124` NVIS subgroups… | none | 200; `cl11014` (councils 2025) and `cl11019` (CAPAD 2024) are only partly indexed | Lists per suburb, council, park |
| Species (BIE) | `GET /species/species/{guid}` | none | 200, 0.1 s, 12 KB | Names, traditional names with language code, conservation status per jurisdiction, preferred image |
| Name matching | `GET /namematching/api/search?q=`, `/searchByVernacularName` | none | 200, 0.08 s typically; one request took 60.2 s | Turning iNaturalist and eBird names into the Atlas's taxon IDs |
| Species lists | `GET /specieslist/v2/speciesList?isAuthoritative=true`, `/v2/speciesListItems/{id}?pageSize=500` | none (CSV download needs a token) | 200; 59 authoritative lists of 4,068; 500 items in 0.25 s | EPBC (dr656), NSW (dr650), Victoria (dr655), sensitive lists, migratory agreements, pests, weeds |
| Images | `GET /images/ws/image/{id}`; files at `images.ala.org.au/store/…/original` and `image/proxyImageThumbnail?imageId=` | none | 200, 0.17 s | A picture per species with its own licence and creator |
| Spatial | `https://spatial.ala.org.au/ws/layers`, `/ws/intersect/{fields}/{lat}/{lon}`, `/ws/shape/geojson/{pid}`; gateway `/spatial-service/fields`, `/distributions` | none | 200; 203 layers; intersect 0.8–1.8 s; Lane Cove's outline 221 KB | What a place is; outlines of parks |
| Sensitive data | `GET /sensitive/ws/species`, `/ws/zones`, `/ws/categories`, `/api/sensitiveDataFields` | none | 200; 6,508 taxa, 2.8 MB | The rules that generalise positions |
| Metadata (collectory) | `GET /metadata/ws/dataResource/{uid}`, `/metadata/ws/dataResource` | none | 200, 0.16 s; 8,311 data resources (980 KB) | Licence, citation and description of each contributor |
| Offline download | `GET /occurrences/occurrences/offline/download?…&email=&mintDoi=true` | an email address | not requested | Per-record extracts and a DOI to cite |
| DOI | `GET /doi/api/doi` | none | 200 | DOIs of downloads (prefix 10.26197/ala.) |
| BioCollect | `https://biocollect.ala.org.au/ws/project/search` | none there; 401 through the gateway | 200 | Rejected (section 8) |
| Events (GraphQL) | `GET /event/graphql?query=…` | none | 400: blocked as possible CSRF without a content-type or Apollo header | Not pursued |
| Ecodata, Profiles, Alerts, Fieldguide, Data quality | specs read | mostly token | Data quality's `activeProfile` 403 | Nothing for a city |

**Quality filters.** The API applies none by default: totals with `disableAllQualityFilters=true` equal the defaults. With the
Atlas's general profile (`qualityProfile=ALA`) Sydney's box falls from 9,781,257 to 8,570,043 records and Melbourne's from
10,988,350 to 8,922,527. Bakes should use the profile, or filter `occurrenceStatus:PRESENT` and `spatiallyValid:true` at least.

**Indigenous ecological knowledge.** Species pages carry traditional names as common names with status `traditionalKnowledge`,
an AUSTLANG language code and the source list. Of 20 common city species sampled, 10 had such names (the koel 11, the echidna
20), all from four lists: Gamilaraay, Yuwaalaraay and Yuwaalayaay names (dr13266, CC BY-NC 4.0), south-east Arnhem Land
(dr17886, CC BY 4.0), Noongar-Nyoongar (dr23462, CC BY-NC 4.0) and Noongar-Wudjari (dr17880, CC BY-NC 4.0). None is a language
of Sydney or Melbourne. List titles searched for Dharug, Darug, Woiwurrung, Wurundjeri, Boonwurrung, Kulin, Gadigal and Eora
returned nothing; "Dharawal" returned five 33-row lists titled as species lists (contents not requested).

## 3. What is in the two boxes

### Totals

| Figure | Sydney | Melbourne |
|---|---:|---:|
| Records | 9,781,257 | 10,988,350 |
| Records under the Atlas's general quality profile | 8,570,043 | 8,922,527 |
| Data resources | 308 | 254 |
| Distinct species (facet count of `species`) | 29,010 | 19,841 |
| Species in `explore/groups` (`ALL_SPECIES`) | 30,191 | 21,134 |
| Records matched to a species (`explore/groups`) | 9,089,077 | 10,343,804 |
| Records with an image | 1,298,388 (13.3%) | 1,408,166 (12.8%) |
| Records with a sound | 11,508 (0.12%) | 10,001 (0.09%) |
| Records with a video | 179 | 77 |
| Located to 100 m or better | 2,696,752 (27.6%) | 1,950,105 (17.7%) |
| Located to 1 km or better | 3,524,193 (36.0%) | 2,604,163 (23.7%) |
| Any coordinate uncertainty stated | 4,093,587 (41.9%) | 3,035,667 (27.6%) |
| Absence records (`occurrenceStatus:ABSENT`) | 360,523 | 1,134,858 |
| Generalised by the Atlas / already generalised by the provider | 30,105 / 20,791 | 18,666 / 5,345 |
| Records of species with a state status / a national status | 302,231 / 175,917 | 206,802 / 87,140 |
| Suspected duplicates: associated / representative | 2,022,215 / 1,094,912 | 1,971,812 / 1,288,248 |
| Event in the last 7 days (of which iNaturalist) | 3,060 (3,058) | 2,342 (2,342) |
| Event in the last 30 days (of which iNaturalist) | 29,402 (29,279) | 31,208 (31,199) |
| Event in the last 365 days | 851,861 | 995,171 |
| First loaded in the last 30 days (of which eBird) | 795,614 (732,379) | 995,844 (942,123) |

Uncertainty was not broken down by resource. eBird's points are checklist locations, and the eBird record sampled carried no
uncertainty and the assertion `COORDINATE_UNCERTAINTY_METERS_INVALID`; with 3.9 M eBird records in Sydney's box against 5.7 M
records with no stated uncertainty, eBird probably makes up much of the gap, and the low share located to 100 m then says more
about eBird than about the cities.

### By basis of record

| Basis | Sydney | Melbourne |
|---|---:|---:|
| Human observation | 8,946,096 (91.5%) | 10,111,100 (92.0%) |
| Preserved specimen | 452,248 (4.6%) | 167,350 (1.5%) |
| Machine observation | 164,000 (1.7%) | 26,768 (0.2%) |
| Occurrence | 146,173 | 277,617 |
| Material sample | 37,275 | 9,510 |
| Observation | 33,867 | 388,737 |
| Living specimen | 1,520 | 255 |
| Material citation | 66 | 7,010 |
| Fossil specimen | 12 | 3 |

Sydney's 164,000 machine observations are close in number to the IMOS acoustic-tag detections in the box (164,086 records,
2007–2021); the two were not matched record by record.

### By licence (record level)

| Licence | Sydney | Melbourne |
|---|---:|---:|
| CC0 | 3,969,621 | 6,565,595 |
| CC BY (all versions) | 3,396,911 | 1,457,325 |
| CC BY-SA 4.0 | 24,082 | 23,614 |
| CC BY-NC (2.5, 3.0, 4.0, unversioned) | 2,284,042 | 2,885,390 |
| CC BY-NC-SA 4.0 | 15,073 | 19,775 |
| CC BY-NC-ND 4.0 | 11,258 | 14,221 |
| CC BY-ND 4.0 | 78 | 38 |
| Unspecified, "at record level" or custom | 80,192 | 22,392 |
| **Non-commercial, all kinds** | **2,310,373 (23.6%)** | **2,919,386 (26.6%)** |
| **No-derivatives, all kinds** | **11,336 (0.12%)** | **14,259 (0.13%)** |

Images have their own licences, and they are stricter than the records: of Sydney's 1,298,388 records with images, 910,737 carry
CC BY-NC 4.0 images, 229,896 CC BY 4.0, 22,438 CC BY-SA 4.0, 21,441 CC BY-NC-ND 4.0, 18,000 CC BY-NC-SA 4.0, 11,862 CC0 and
9,555 CC BY 3.0. Melbourne's 1,408,166: 1,068,018 CC BY-NC 4.0, 178,950 CC BY-NC-SA 4.0, 77,497 CC BY 4.0, 23,451 CC0, 10,464
CC BY-NC-ND 4.0, 7,948 CC BY-SA 4.0, 2,041 CC BY 3.0. About 275,000 Sydney records and 111,000 Melbourne records have an image
under CC0, CC BY or CC BY-SA. iNaturalist supplies 1,140,338 and 1,357,948 of the records with images, and all but a handful of
the sounds.

### By data resource: the top 30, with the age of their newest record

"Newest event" is the latest event date not in the future; "Loaded" is when that record first reached the Atlas; the last column
is the latest load of any record from that resource. Ages are counted to 5 December 2026.

**Sydney** (9,781,257 records)

| # | Data resource | uid | Records | Share | Newest event | Loaded | Newest event is … days old | Last load of any record |
|---|---|---|---:|---:|---|---|---:|---|
| 1 | eBird Australia | dr2009 | 3,919,528 | 40.1% | 2026-08-31 | 2026-11-18 | 96 | 2026-11-18 |
| 2 | NSW BioNet Atlas | dr368 | 2,217,742 | 22.7% | 2026-11-13 | 2026-11-17 | 22 | 2026-11-24 |
| 3 | iNaturalist Australia | dr1411 | 1,190,317 | 12.2% | 2026-11-29 | 2026-11-29 | 6 | 2026-11-29 |
| 4 | BirdLife Australia, Birdata | dr359 | 907,356 | 9.3% | 2026-06-25 | 2026-08-06 | 163 | 2026-08-06 |
| 5 | New South Wales Bird Atlassers | dr1089 | 349,048 | 3.6% | 2013-02-17 | 2021-06-26 | 5039 | 2026-03-24 |
| 6 | Australian Museum provider for OZCAM | dr340 | 183,452 | 1.9% | 2026-10-20 | 2026-11-05 | 46 | 2026-11-05 |
| 7 | IMOS - Animal Tracking Facility - Acoustic Tracking - Quality Controlled Detections (2007 -2021) | dr9942 | 164,086 | 1.7% | 2021-05-12 | 2022-04-04 | 2033 | 2022-04-04 |
| 8 | FrogID | dr14760 | 110,694 | 1.1% | 2024-11-09 | 2026-09-14 | 756 | 2026-09-14 |
| 9 | NSW Biosecurity Information System - Weeds | dr27665 | 73,618 | 0.8% | 2026-11-26 | 2026-11-29 | 9 | 2026-11-29 |
| 10 | NSW AVH feed | dr15861 | 71,145 | 0.7% | 2026-06-07 | 2026-08-10 | 181 | 2026-08-10 |
| 11 | NSW DPI Biosecurity Collections | dr22311 | 70,203 | 0.7% | 2023-04-22 | 2023-09-08 | 1323 | 2023-09-08 |
| 12 | First Bird Atlas | dr571 | 52,152 | 0.5% | 1981-12-31 | 2021-06-26 | 16410 | 2021-06-26 |
| 13 | WCPS Bird Survey Project | dr5018 | 44,758 | 0.5% | 2021-02-28 | 2021-06-26 | 2106 | 2026-11-23 |
| 14 | Earth Guardians Weekly Feed | dr1902 | 43,804 | 0.4% | 2026-11-28 | 2026-11-29 | 7 | 2026-11-29 |
| 15 | Wolli Creek Preservation Society Bird Survey | dr686 | 33,415 | 0.3% | 2013-07-06 | 2013-07-15 | 4900 | 2013-07-15 |
| 16 | ClimateWatch | dr1010 | 30,457 | 0.3% | 2017-12-13 | 2021-06-26 | 3279 | 2021-06-26 |
| 17 | Wildlife Watch NSC | dr16778 | 20,222 | 0.2% | 2026-11-16 | 2026-11-23 | 19 | 2026-11-23 |
| 18 | Historical Bird Atlas | dr570 | 19,532 | 0.2% | 1976-12-30 | 2012-02-29 | 18237 | 2012-02-29 |
| 19 | ALA species sightings and OzAtlas | dr364 | 17,120 | 0.2% | 2026-08-02 | 2026-08-11 | 125 | 2026-08-11 |
| 20 | FeralScan | dr19813 | 16,386 | 0.2% | 2026-02-22 | 2026-02-23 | 286 | 2026-02-23 |
| 21 | Marine sediment microbial communities in the presence of macrophytes | dr22519 | 15,655 | 0.2% | 2015-04-01 | 2024-12-17 | 4266 | 2024-12-17 |
| 22 | Museums Victoria provider for OZCAM | dr342 | 14,535 | 0.1% | 2016-12-16 | 2023-10-05 | 3641 | 2026-08-08 |
| 23 | Centre for Australian National Biodiversity Research (CANB) AVH data | dr15860 | 13,020 | 0.1% | 2026-01-25 | 2026-10-19 | 314 | 2026-10-19 |
| 24 | National Herbarium of Victoria (MEL) AVH data | dr376 | 12,872 | 0.1% | 2026-04-13 | 2026-07-16 | 236 | 2026-09-14 |
| 25 | Microbial communities in estuarine sediments | dr22509 | 11,798 | 0.1% | 2011-03-01 | 2024-12-17 | 5758 | 2024-12-17 |
| 26 | Reef Life Survey: Global reef fish dataset | dr7969 | 11,783 | 0.1% | 2016-12-29 | 2017-10-13 | 3628 | 2017-10-13 |
| 27 | The Australian Phytoplankton Database (1844 onwards) | dr9966 | 9,073 | 0.1% | 2015-06-17 | 2018-12-11 | 4189 | 2023-09-07 |
| 28 | IMOS - Larval Fish Sub-Facility - Database of Marine Larval Fish Assemblages (1983 - ongoing) | dr9928 | 8,937 | 0.1% | 2019-11-19 | 2023-09-07 | 2573 | 2023-09-07 |
| 29 | Jervis Bay Marine Ecological Studies (JBMES) 1988-1991 | dr9947 | 7,105 | 0.1% | 1990-12-01 | 2018-12-11 | 13153 | 2023-09-07 |
| 30 | Bathing Birds - National Parks Association NSW and Birdlife Australia | dr4638 | 7,011 | 0.1% | 2017-01-30 | 2021-06-26 | 3596 | 2021-06-26 |

**Melbourne** (10,988,350 records)

| # | Data resource | uid | Records | Share | Newest event | Loaded | Newest event is … days old | Last load of any record |
|---|---|---|---:|---:|---|---|---:|---|
| 1 | eBird Australia | dr2009 | 6,442,719 | 58.6% | 2026-08-31 | 2026-11-18 | 96 | 2026-11-18 |
| 2 | BirdLife Australia, Birdata | dr359 | 1,572,979 | 14.3% | 2026-06-25 | 2026-08-06 | 163 | 2026-08-06 |
| 3 | iNaturalist Australia | dr1411 | 1,398,988 | 12.7% | 2026-11-29 | 2026-11-29 | 6 | 2026-11-29 |
| 4 | Victorian Biodiversity Atlas | dr1097 | 1,108,693 | 10.1% | 2026-09-16 | 2026-11-10 | 80 | 2026-11-10 |
| 5 | Museums Victoria provider for OZCAM | dr342 | 76,606 | 0.7% | 2026-07-13 | 2026-08-08 | 145 | 2026-08-08 |
| 6 | First Bird Atlas | dr571 | 60,581 | 0.6% | 1986-03-19 | 2021-06-26 | 14871 | 2021-06-26 |
| 7 | FrogID | dr14760 | 44,140 | 0.4% | 2024-11-09 | 2026-09-14 | 756 | 2026-09-14 |
| 8 | National Herbarium of Victoria (MEL) AVH data | dr376 | 38,416 | 0.3% | 2026-06-14 | 2026-09-14 | 174 | 2026-09-14 |
| 9 | Historical Bird Atlas | dr570 | 27,002 | 0.2% | 1976-12-31 | 2012-02-29 | 18236 | 2012-02-29 |
| 10 | Earth Guardians Weekly Feed | dr1902 | 22,494 | 0.2% | 2026-11-22 | 2026-11-29 | 13 | 2026-11-29 |
| 11 | Home range and core range of little penguins in Port Phillip Bay (2008 - 2012) | dr23136 | 22,199 | 0.2% | 2012-12-06 | 2023-09-07 | 5112 | 2023-09-07 |
| 12 | BowerBird | dr893 | 16,470 | 0.1% | 2019-05-19 | 2020-07-30 | 2757 | 2021-06-26 |
| 13 | Port Phillip Bay Environmental Study Data 1992-1996 - benthic records | dr16814 | 15,345 | 0.1% | 1972-11-02 | 2020-11-29 | 19756 | 2023-09-07 |
| 14 | The Australian Phytoplankton Database (1844 onwards) | dr9966 | 14,015 | 0.1% | 2014-07-22 | 2018-12-11 | 4519 | 2023-09-07 |
| 15 | FeralScan | dr19813 | 11,423 | 0.1% | 2026-02-23 | 2026-02-23 | 285 | 2026-02-23 |
| 16 | ClimateWatch | dr1010 | 10,148 | 0.1% | 2017-12-15 | 2021-06-26 | 3277 | 2021-06-26 |
| 17 | ALA species sightings and OzAtlas | dr364 | 9,194 | 0.1% | 2024-02-16 | 2024-02-19 | 1023 | 2026-02-20 |
| 18 | Melbourne Water Frog Census | dr737 | 7,876 | 0.1% | 2021-06-27 | 2022-02-03 | 1987 | 2022-02-03 |
| 19 | Fungimap | dr711 | 5,885 | 0.1% | 2022-05-05 | 2024-10-31 | 1675 | 2024-10-31 |
| 20 | Australian Museum provider for OZCAM | dr340 | 5,371 | 0.0% | 2022-11-09 | 2025-08-06 | 1487 | 2026-11-05 |
| 21 | Centre for Australian National Biodiversity Research (CANB) AVH data | dr15860 | 5,348 | 0.0% | 2024-11-03 | 2026-01-20 | 762 | 2026-10-19 |
| 22 | NatureShare | dr635 | 4,413 | 0.0% | 2019-10-06 | 2021-06-26 | 2617 | 2021-06-26 |
| 23 | The University of Melbourne Herbarium (MELU) AVH data | dr13282 | 4,004 | 0.0% | 2023-09-17 | 2024-09-16 | 1175 | 2025-06-17 |
| 24 | IMOS - Animal Tracking Facility - Acoustic Tracking - Quality Controlled Detections (2007 -2021) | dr9942 | 3,987 | 0.0% | 2015-12-29 | 2022-04-04 | 3994 | 2022-04-04 |
| 25 | Pl@ntNet automatically identified occurrences | dr22512 | 3,826 | 0.0% | 2022-12-09 | 2025-02-03 | 1457 | 2025-02-03 |
| 26 | SARDI Molecular surveillance for invasive marine species | dr31925 | 3,398 | 0.0% | 2022-02-22 | 2025-07-09 | 1747 | 2025-07-09 |
| 27 | NSW AVH feed | dr15861 | 3,088 | 0.0% | 2025-03-03 | 2025-07-07 | 642 | 2026-08-10 |
| 28 | AD AVH Data | dr15865 | 2,823 | 0.0% | 2010-02-03 | 2021-06-26 | 6149 | 2026-05-21 |
| 29 | Australian National Insect Collection | dr130 | 2,710 | 0.0% | 2020-12-20 | 2025-10-22 | 2176 | 2026-11-30 |
| 30 | Port Phillip Bay Environmental Study Data 1992-1996 - trawl records | dr16816 | 2,558 | 0.0% | 1990-04-09 | 2020-11-29 | 13389 | 2023-09-07 |

**By decade and recent year**

| Period | Sydney | Melbourne |
|---|---:|---:|
| before 1900 | 26,096 | 14,645 |
| 1900–1949 | 115,669 | 40,985 |
| 1950–1979 | 250,031 | 143,476 |
| 1980–1999 | 623,126 | 536,151 |
| 2000–2009 | 979,349 | 842,709 |
| 2010–2019 | 2,586,751 | 2,753,076 |
| 2020–2026 | 4,966,218 | 6,491,640 |
| 2016 | 241,165 | 254,312 |
| 2017 | 286,888 | 329,681 |
| 2018 | 365,744 | 425,528 |
| 2019 | 383,385 | 448,905 |
| 2020 | 505,298 | 683,154 |
| 2021 | 625,365 | 840,772 |
| 2022 | 579,535 | 788,298 |
| 2023 | 704,898 | 937,840 |
| 2024 | 810,373 | 1,129,275 |
| 2025 | 957,102 | 1,210,845 |
| 2026 | 783,647 | 901,456 |
| no year | 234,017 | 165,668 |

**By group** (records from `speciesGroup`; species from `explore/groups`)

| Group | Sydney records | Sydney species | Melbourne records | Melbourne species |
|---|---:|---:|---:|---:|
| All (records matched to a species) | 9,089,077 | 30,191 | 10,343,804 | 21,134 |
| Birds | 6,216,213 | 926 | 8,723,721 | 738 |
| Mammals | 442,046 | 185 | 94,137 | 142 |
| Reptiles | 113,054 | 203 | 23,453 | 87 |
| Amphibians | 188,271 | 68 | 77,678 | 35 |
| Fishes | 292,090 | 1,176 | 40,675 | 370 |
| Insects | 277,376 | 9,545 | 320,934 | 7,233 |
| Crustaceans | 15,244 | 1,027 | 12,469 | 411 |
| Molluscs | 80,717 | 2,224 | 24,477 | 643 |
| Arthropods | 334,272 | 11,663 | 375,446 | 8,197 |
| Flowering plants | 1,280,127 | 7,014 | 840,133 | 5,328 |
| Ferns and allies | 40,453 | 225 | 19,998 | 149 |
| Conifers, Cycads | 5,165 | 83 | 1,842 | 66 |
| Bryophytes | 7,248 | 516 | 13,414 | 372 |
| Fungi | 48,085 | 2,628 | 75,663 | 2,119 |
| Algae | 8,588 | 879 | 11,200 | 930 |
| Chromista | 5,187 | 422 | 6,251 | 299 |
| Bacteria | 937 | 173 | 284 | 42 |

The bird count is lopsided: birds are 65% of Sydney's records but 926 of its 30,191 species; insects are 4.5% of records and
9,545 species. In Melbourne birds are 81% of records and 738 of 21,134 species.

## 4. What the Atlas brings that iNaturalist does not

The Atlas's own value for these cities is the contributors behind it. The table gives each one's records in the boxes, its newest
event date, and how old its records were when they reached the Atlas: the median of (first loaded − event date) over the 100
records most recently loaded in each box (S Sydney, M Melbourne). A large median means a batch of old records was loaded
recently, not necessarily a slow feed: eBird's latest batch (18 November) carried records up to 31 August.

| Contributor | uid | Sydney records | newest event (S) | Melbourne records | newest event (M) | Median age on arrival | Licence (collectory) | Own open interface |
|---|---|---:|---|---:|---|---|---|---|
| eBird Australia | dr2009 | 3,919,528 | 2026-08-31 | 6,442,719 | 2026-08-31 | S 296.5 d; M 302 d | CC0 | Yes: eBird API 2.0 (key; adapter `ebird` written, waits for it) |
| BirdLife Australia, Birdata | dr359 | 907,356 | 2026-06-25 | 1,572,979 | 2026-06-25 | S 204 d; M 219.5 d | CC-BY-NC 3.0 (Int) | No public API found; extracts by request form (BirdLife). GBIF also carries it. |
| FrogID | dr14760 | 110,694 | 2024-11-09 | 44,140 | 2024-11-09 | S 1659.5 d; M 1503 d | CC-BY-NC 4.0 (Int) | No API found; yearly dataset release on the FrogID site. |
| NSW BioNet Atlas | dr368 | 2,217,742 | 2026-11-13 | 125 | 2025-10-16 | S 929.5 d | CC-BY 4.0 (Int) | Yes: BioNet OData (`nsw-bionet-sightings`, ~29 s a query) |
| Victorian Biodiversity Atlas | dr1097 | 139 | 1986-10-08 | 1,108,693 | 2026-09-16 | M 656 d | CC-BY 4.0 (Int) | Yes: VBA WFS (`vic-vba-fauna`) |
| Australian Museum provider for OZCAM | dr340 | 183,452 | 2026-10-20 | 5,371 | 2022-11-09 | S 2031 d | CC-BY 3.0 (Au) | Not checked |
| Museums Victoria provider for OZCAM | dr342 | 14,535 | 2016-12-16 | 76,606 | 2026-07-13 | M 186 d | CC-BY | Not checked |
| NSW AVH feed | dr15861 | 71,145 | 2026-06-07 | 3,088 | 2025-03-03 | S 1193.5 d | not stated | AVH (avh.chah.org.au) runs on the same platform: same source |
| National Herbarium of Victoria (MEL) AVH data | dr376 | 12,872 | 2026-04-13 | 38,416 | 2026-06-14 | M 155 d | CC-BY 4.0 (Int) | As above |
| NSW Biosecurity Information System - Weeds | dr27665 | 73,618 | 2026-11-26 | 0 | — | S 11 d | CC-BY-NC 4.0 (Int) | GBIF copy; NSW DPI has a public ArcGIS layer `WAP_Weeds` (found, not requested) |
| Earth Guardians Weekly Feed | dr1902 | 43,804 | 2026-11-28 | 22,494 | 2026-11-22 | S 20 d; M 21 d | CC-BY-NC 4.0 (Int) | None found (QuestaGame) |
| Butterflies Australia | dr16457 | 2,524 | 2026-11-26 | 557 | 2026-10-09 | S 17 d; M 157.5 d | CC-BY-NC 4.0 (Int) | None found |
| Wildlife Watch NSC | dr16778 | 20,222 | 2026-11-16 | 0 | — | S 31 d | CC-BY 3.0 (Au) | None found |
| TurtleSAT | dr26141 | 1,628 | 2026-11-05 | 532 | 2026-11-03 | S 19.5 d; M 11 d | CC-BY 4.0 (Int) | Not checked |
| cPlatypus | dr7973 | 30 | 2026-09-10 | 278 | 2026-11-14 | M 4 d | CC-BY-NC 2.5 (Int) | Not checked |
| Australian Platypus Conservancy | dr8128 | 108 | 2026-06-02 | 956 | 2026-08-30 | M 49 d | CC-BY 4.0 (Int) | Not checked |
| NatureMapr | dr19123 | 1,498 | 2026-10-10 | 614 | 2026-10-08 | not sampled | CC-BY 3.0 (Au) | Not checked |
| FeralScan | dr19813 | 16,386 | 2026-02-22 | 11,423 | 2026-02-23 | not sampled | CC-BY-NC 4.0 (Int) | Not checked |
| Streamwatch - Hawkesbury-Nepean Catchment | dr22116 | 192 | 2026-11-13 | 0 | — | S 9 d | other | Not checked |
| Greater Sydney Koala Habitat Restoration Project | dr21968 | 397 | 2026-10-11 | 0 | — | S 5 d | other | Not checked |
| Happywhale - Humpback whale in South Pacific Ocean | dr29610 | 705 | 2024-11-15 | 1 | 2007-06-10 | not sampled | CC BY-NC | Not checked |
| Xeno-canto - Bird sounds from around the world | dr29617 | 421 | 2024-11-05 | 366 | 2024-10-20 | not sampled | CC BY-NC | Xeno-canto has its own API (not tested here) |
| IMOS - Animal Tracking Facility - Acoustic Tracking - Quality Controlled Detections (2007 -2021) | dr9942 | 164,086 | 2021-05-12 | 3,987 | 2015-12-29 | not sampled | CC-BY | IMOS/AODN (water researcher) |
| Home range and core range of little penguins in Port Phillip Bay (2008 - 2012) | dr23136 | 0 | — | 22,199 | 2012-12-06 | not sampled | CC-BY-NC | Not checked |
| ClimateWatch | dr1010 | 30,457 | 2017-12-13 | 10,148 | 2017-12-15 | not sampled | CC-BY 4.0 (Int) | None found (registry `_gaps.json`) |
| Reef Life Survey: Global reef fish dataset | dr7969 | 11,783 | 2016-12-29 | 600 | 2016-01-30 | not sampled | CC-BY | RLS publishes through the AODN portal (water researcher); not checked here |
| Fungimap | dr711 | 750 | 2022-04-04 | 5,885 | 2022-05-05 | not sampled | CC-BY 4.0 (Int) | Not checked |
| Melbourne Water Frog Census | dr737 | 54 | 2021-05-09 | 7,876 | 2021-06-27 | not sampled | CC-BY | Not checked |
| Waterbug Census | dr3368 | 0 | — | 1,303 | 2018-10-28 | not sampled | CC-BY | Not checked |
| Zoos Victoria Moth Tracker | dr22371 | 45 | 2020-12-02 | 244 | 2022-04-27 | not sampled | CC-BY-NC 4.0 (Int) | Not checked |
| Entangled Wildlife Australia | dr21370 | 1,678 | 2025-12-02 | 16 | 2025-11-21 | not sampled | other | Not checked |
| Wildlife Road Tolls | dr19072 | 0 | — | 120 | 2023-02-12 | not sampled | other | Not checked |
| New South Wales Bird Atlassers | dr1089 | 349,048 | 2013-02-17 | 0 | — | not sampled | CC-BY | Not checked |
| WCPS Bird Survey Project | dr5018 | 44,758 | 2021-02-28 | 0 | — | not sampled | CC-BY 3.0 (Au) | Not checked |
| Tempe birdos | dr15083 | 6,092 | 2026-10-09 | 0 | — | S 262 d | CC-BY 3.0 (Au) | Not checked |
| Bathing Birds - National Parks Association NSW and Birdlife Australia | dr4638 | 7,011 | 2017-01-30 | 1,817 | 2015-04-06 | not sampled | CC-BY 4.0 (Int) | Not checked |
| BowerBird | dr893 | 2,052 | 2019-05-05 | 16,470 | 2019-05-19 | not sampled | Creative Commons - license at record level | Closed project |
| ALA species sightings and OzAtlas | dr364 | 17,120 | 2026-08-02 | 9,194 | 2024-02-16 | not sampled | CC-BY | ALA itself (being retired in favour of iNaturalist) |

What stands out:

- **Birds.** eBird (CC0) and Birdata (CC BY-NC 3.0) together are 49% of Sydney's records and 73% of Melbourne's. eBird has its
  own API but needs a key; Birdata has none (data by request form to BirdLife), so the Atlas is the open way in. Both are months
  behind: eBird's newest record is 31 August, Birdata's 25 June. The First Bird Atlas (1977–81) and Historical Bird Atlas give a
  baseline forty to a hundred years back (CC BY-NC).
- **State atlases.** The Atlas's copies of BioNet (2.2 M records in Sydney, newest event 13 November) and the VBA (1.1 M in
  Melbourne, newest 16 September) answer in a fraction of a second, where BioNet's own service took 29 s on 3 December. They are
  the same data and carry the same generalisation of sensitive species.
- **Frogs.** FrogID's validated calls arrive in a yearly release: the newest is 9 November 2024, loaded 14 September 2026.
  Seasonal, not current. The sound files are not attached in the Atlas.
- **Museums and herbaria.** The Australian Museum (183,452 Sydney records; newest 20 October 2026) and Museums Victoria (76,606
  Melbourne records) publish through OZCAM; herbaria through AVH, which runs on the same platform. DigiVol's transcriptions return
  to these collections rather than appearing as resources of their own (only "DigiVol Fish Image Tags" exists).
- **Small, current, local.** NSW weed detections (73,618 records, median 11 days old on arrival), Butterflies Australia (median
  17 days in Sydney), QuestaGame (the "Earth Guardians Weekly Feed"; its images are stored at `questagame-prod`), North Sydney
  Council's Wildlife Watch, Streamwatch waterbug samples, TurtleSAT freshwater turtles, cPlatypus (median 4 days in Melbourne),
  the Greater Sydney Koala Habitat Restoration Project (median 5 days). Together a few hundred records a month.
- **Stale in the Atlas.** ClimateWatch (newest event December 2017, last load June 2021), Reef Life Survey (December 2016),
  BowerBird (2019; closed), NatureShare (2019), Melbourne Water Frog Census (2021), Waterbug Census (2018).
- **For other sessions.** IMOS acoustic tag detections (164,086 in Sydney's box, 2007–2021, CC BY) and Happywhale humpbacks (705
  in Sydney's box, newest November 2024, CC BY-NC) belong to the water research; little penguin tracking in Port Phillip Bay
  (22,199, 2008–2012, CC BY-NC) too.

## 5. What our own effort could make

Each idea was tried against the live service.

### Species lists and richness per suburb, park or cell

- **Per area.** `fq=cl11178:"<SA2 name>"` (suburbs), `cl11170` (councils), `cl11033` (CAPAD 2020 protected areas) with
  `facets=taxonConceptID&flimit=-1` gives the area's species and record counts in one request. Lane Cove protected area: 3,603
  taxa from 69,585 records since 2006 (1.6 s, 968 KB). Blue Mountains council: 10,796 taxa (1.4 s, 2.9 MB). City of Melbourne:
  5,997 taxa (1.3 s, 1.6 MB). Fitzroy SA2: 353 taxa from 1,750 records (0.8 s). Sydney's box holds 343 SA2 areas and 36
  councils; at 2 s apart the suburbs take about 20 minutes and well under 343 × 3 MB. Feasible.
- **Per cell.** Records per 0.01° cell for the whole box in one request (5,297 cells, 0.9 s, 631 KB in Sydney). Species per
  cell needs one request per cell: a 0.1° cell (72 in Sydney, 63 in Melbourne) took 6.3 s and 594 KB for 4,538 species. For
  0.01° cells (5,297 requests) use an offline download instead.
- **Caveat.** Richness follows effort: the busiest Sydney cell (centred on -33.9, 151.23, which takes in Centennial Park) holds 209,450 records. Present
  it as species recorded, with the record count beside it.

### Seasonality: what is usually about this week

- **Per species by month**, 2006–2025, one request each: the koel in Sydney 26,734 records, from 3,902 in January to 7 in July and
  7,150 in October; in Melbourne 2,029 records, peaking in November. Humpbacks in Sydney's box 1,334, from 57 in May to 312 in
  October. The greengrocer cicada in Sydney 1,379, nothing June to August, 552 in November.
- **Per week for every species**: `fq=startDayOfYear:("337" OR … "343")` with `facets=taxonConceptID&flimit=-1`. Week 49 took
  0.7 s and 1.67 MB in Sydney (6,050 taxa), 0.8 s and 1.52 MB in Melbourne (5,451 taxa). A whole year is 52 such requests per
  city: about 85 MB, a few minutes at a polite pace. By month it is 12 requests of up to 2.9 MB and 10 s each (December 2006–2025
  in Sydney: 10,582 taxa from 577,434 records).
- **What it needs**: normalise each species by the week's total so that eBird's effort does not decide the answer; exclude
  absence records; keep taxa with enough records to mean something.

### First-of-season detection

Per year, `facets=startDayOfYear` for one species over the season gives the first, fifth and twentieth record days in one 0.2 s
request:

| Species, box | Years | First record, range | Typical fifth record | Note |
|---|---|---|---|---|
| Koel, Sydney | 2012–2025 | 16 Jul – 30 Aug | 22 Aug – 4 Sep | 401–3,180 records a season |
| Koel, Melbourne | 2012–2025 | 30 Jul – 8 Nov | 14 Sep – 9 Nov | 39–256 records a season |
| Greengrocer, Sydney | 2016–2025 | 5 Sep – 16 Oct (3rd record 13 Sep – 31 Oct) | — | 27–455 records; almost all iNaturalist |
| Humpback, Sydney box | 2016–2025 | 17 Apr – 12 Jun (3rd record 16 May – 24 Jun) | — | 15–177 records; Happywhale, BioNet, iNaturalist |

Two cautions. The first record is often a straggler, so use the fifth or a few days in a row. And Birdata's survey records span
a range of days and all start on the 1st of a month: of 18 Sydney koel records on day 244 (31 Aug or 1 Sep) in 2012–2025, 10
were day ranges and 14 were Birdata's. Filter `datePrecision:DAY` for timing. The current season cannot come from the Atlas:
in 2026 it held only 131 Sydney koel records after 15 July, because eBird and Birdata had not arrived. Detection belongs to the
live feeds; the Atlas supplies the baseline.

### A species card

From one taxon ID: the species page (0.1 s) for names, traditional names and statuses; the lists for the status wording; an
image chosen by its own licence. Tested on 20 species. Three snags:

- The page's preferred image need not be usable: the koel's carried no licence at all (`license: ""`, from QuestaGame). Choose
  instead from records with `multimediaLicense` CC BY or CC0 (123 such koel records in Sydney's box).
- The image service's `recognisedLicence` can be wrong. For one iNaturalist photo it said CC BY-NC 4.0 while the image's own
  `license` said CC BY 4.0; iNaturalist confirmed CC BY. Trust `license`.
- Statuses on the page follow the lists and can miss a listing: the Koala shows NSW, ACT and Queensland Endangered but no national
  status. Read the EPBC list directly.

### A panel for a clicked place

`explore/groups` and `explore/group/ALL_SPECIES` with `lat`, `lon`, `radius=1` and `fq=year:[2016 TO *]`, plus one spatial
intersect, answer in 0.4–1.8 s each. Lane Cove (-33.795, 151.150): 31,522 records, 1,340 species (226 birds, 27 mammals, 607
plants), Rainbow Lorikeet first; in Lane Cove protected area, Pittwater subregion, Ryde council, eucalypt woodland. Dandenong
Ranges (-37.86, 145.35): Dandenong Ranges protected area, Highlands-Southern Fall subregion, Yarra Ranges, eucalypt open
forest. Feasible as a server route with a cache keyed on a rounded point; a public panel must not pass every click to the Atlas.

### A slower adapter of records that did not come from iNaturalist

Feasible but thin. Excluding iNaturalist and eBird, records first loaded in the last 30 days with events in the last 90: 2,103 in
Sydney, 253 in Melbourne. With events in the last 30 days, excluding iNaturalist only: 123 and 9. Sydney's are mostly BioNet
(threatened-plant monitoring, koala sightings), NSW weed detections, butterflies, North Sydney's wildlife watch, waterbug samples
and turtles. A daily poll that emits a few dated events is the right size: not a layer.

### Spatial layers worth baking

None from the Atlas. Its 203 layers are national: NVIS vegetation groups, CAPAD protected areas, IBRA bioregions, Ramsar wetlands,
the 2019–20 fire extent, ABS boundaries, climate grids. They answer "what is this place" at a point well; for the ground, take
the originals at their own resolution from their publishers. One licence forbids it outright: National Dynamic Land Cover says
"No permission to distribute de[rivatives]".

## 6. Constraints

### Attribution and citation

The Atlas's terms of use bind anyone who uses its content to "acknowledge, reference or attribute the relevant Data Provider
(using any specific attribution wording they may have provided) in any derived information product, work or publication that is
based on the relevant Content", to "comply with any Data Provider Terms … eg personal use only, non-commercial use, not make
derivatives etc", and to "respect any restrictions regarding the availability of the data, such as sensitive data". Where the
terms conflict, "the Data Provider Terms will prevail".

The Atlas's citation page asks for "We acknowledge the use of the Atlas of Living Australia, ( https://ror.org/018n2ja79 )" in
general, and a DOI for occurrence data; it notes that "Tools returning results directly from the ALA search API will not assign
DOIs", and recommends the offline download with `mintDoi=true`. So: an About entry crediting the Atlas and each contributor whose
records a product uses (the metadata service gives the wording), and, for the yearly bake, a download with a DOI.

### Licences per record

Non-commercial licences cover 23.6% of Sydney's records and 26.6% of Melbourne's; no-derivatives 0.12% and 0.13%. The
non-commercial resources that matter here: iNaturalist (record-level, mostly CC BY-NC), Birdata (CC BY-NC 3.0), FrogID, the
First and Historical Bird Atlases, Butterflies Australia, QuestaGame, NSW weeds, FeralScan, Happywhale, Xeno-canto, cPlatypus,
the little penguin study, and three of the four traditional-name lists. Whether Living Sydney and Living Melbourne count as
non-commercial is the owner's decision. Two ways remain open whatever it is: build only from CC0 and CC BY resources (eBird,
BioNet, VBA, museums, most herbaria), or ask the NC contributors. Counts and lists derived from records are facts more than
content, but the terms still ask for attribution.

### Sensitive and threatened species

The Atlas generalises positions by list: NSW's 220 taxa to 10 km (141) or 1 km (78) or withheld (1); Victoria's 137 to 1 km;
BirdLife's 72 nationally to 10 km. Providers generalise further (NSW categories, DEECA's 1-minute grid). Raw positions need a
token with special roles. Rules for us: never place a sensitive taxon more precisely than its record already is, never name a
locality for it, and show threatened species as "recorded within this suburb" rather than at a point.

### Observers' names

`recordedBy` holds people's names or usernames in most resources: iNaturalist usernames, collectors' names in museum, herbarium,
BioNet and VBA records, observers in local surveys. eBird and NSW weeds records carry none; FrogID uses numbers. The terms allow
personal information to be used only "to verify the details of that record and/or to acknowledge them as the relevant creator".
Drop `recordedBy`, `collector` and `rightsHolder` from everything we publish. The one tension: a CC BY image must credit its
creator, who is a person. The iNaturalist adapter shows only CC0 photos for this reason; the owner may keep that rule or allow
credits under images.

## 7. Keys, accounts and permissions to ask for

| What | From whom | Why | Needed for |
|---|---|---|---|
| An Atlas account with an email address the owner chooses | Atlas of Living Australia (self-service sign-up) | Offline downloads with a DOI; per-record extracts for 0.01° richness | Citable yearly bake; optional |
| An API key for the "Common" endpoints | ALA Support (support@ala.org.au) | Tracked, rate-limited access; a name for our traffic | The place panel if it goes public |
| Guidance on request rate | ALA Support | 429 at about 140 a minute; no published limit | Before the panel goes public |
| Permission for commercial use, if the owner decides the site is commercial | BirdLife Australia (Birdata), Australian Museum (FrogID), iNaturalist observers (not practical), NSW DPI (weeds), and the others in section 6 | CC BY-NC | Only if commercial |
| eBird API key (already listed) | Cornell Lab of Ornithology | The live side of bird seasons | Live first-of-season for birds |
| Traditional names in Sydney's and Melbourne's languages | The language communities, through whatever arrangement the owner judges right | The Atlas holds none | A species card with local names |

## 8. Looked at and rejected

- **A live sightings layer from the Atlas.** 99.6% of the last 30 days is iNaturalist, six days old; we already read iNaturalist
  directly. The 3 December verdict stands.
- **BioCollect projects near the city.** The polygon filter returned 853 projects for Sydney's box, among them worldwide online
  projects; `q=sydney` matched 897. Project records carry contact names. Their survey records reach the Atlas anyway.
- **The species page's preferred image** without checking its licence; **`recognisedLicence`** from the image service.
- **Traditional names for these cities**: none held (section 2).
- **Expert distributions** (`/spatial-service/distributions`): ignored the `wkt` filter and returned all 9,366 ranges (9.3 MB,
  mostly CSIRO marine fish). Ranges are coarse in any case.
- **The Atlas's spatial layers as baked ground**: national scale; take the originals.
- **`cl11014` and `cl11019`** (councils 2025, CAPAD 2024) for facets: partly indexed. Use `cl11170` and `cl11033`.
- **ClimateWatch and Reef Life Survey through the Atlas**: nothing since 2017 and 2016.
- **Events (GraphQL), Profiles, Alerts, Fieldguide, Ecodata**: survey datasets, secured collections, email alerts, PDF field
  guides, project management. Nothing a city needs; GraphQL not pursued past its CSRF guard.
- **WMS density tiles**: not requested; the `point-0.01` facet gives the same counts as numbers.

## 9. Open questions

- What request rate will the Atlas accept from a public site, and would it rather we used a key?
- Does the Atlas load iNaturalist weekly? Its newest iNaturalist record was 29 November on both 3 and 5 December.
- Is eBird's three-month delay steady? One load (18 November, records to 31 August) is all we saw.
- Non-commercial licences: does the owner treat the site as non-commercial?
- Image credits: CC0 only, or credit CC BY creators by name?
- Duplicates: 2.0 M records in each box are flagged as associated duplicates (shared eBird checklists, the same specimen in two
  collections). Should the seasonality bake count only representative records? Not tested.
- NSW AVH feed (dr15861) states no licence in its metadata; check with the herbaria before using it.
- The NSW `WAP_Weeds` ArcGIS layer (found while checking the weeds feed, not requested) may be fresher than the Atlas's copy: for
  the plants researcher.

## Appendix: the queries

`OCC` is `https://api.ala.org.au/occurrences/occurrences/search?q=*:*&wkt=<box>`; all with `pageSize=0` unless shown.

| Figures | Query |
|---|---|
| Totals; by resource, year, group, basis, media, licence, status, sensitivity, duplicates, conservation | `OCC&facets=dataResourceUid,year,speciesGroup,basisOfRecord,multimedia,license,occurrenceStatus,sensitive,kingdom,stateConservation,countryConservation,dataGeneralizations,duplicateStatus&flimit=-1` |
| Quality profile | `OCC&qualityProfile=ALA`; `OCC&disableAllQualityFilters=true` |
| Distinct species | `https://api.ala.org.au/occurrences/occurrences/facets?q=*:*&wkt=<box>&facets=species&flimit=0` |
| Species per group | `https://api.ala.org.au/occurrences/explore/groups?q=*:*&wkt=<box>` |
| Precision | `OCC&fq=coordinateUncertaintyInMeters:[0 TO 100]`; `[0 TO 1000]`; `coordinateUncertaintyInMeters:*` |
| Newest record per resource | `OCC&pageSize=1&fq=dataResourceUid:<uid>&fq=eventDate:[* TO NOW]&sort=eventDate&dir=desc&fl=eventDate,firstLoadedDate` |
| Latest load per resource | `OCC&pageSize=1&fq=dataResourceUid:<uid>&sort=firstLoadedDate&dir=desc&fl=eventDate,firstLoadedDate` |
| Age on arrival | `OCC&pageSize=100&fq=dataResourceUid:<uid>&fq=eventDate:[* TO NOW]&sort=firstLoadedDate&dir=desc&fl=eventDate,firstLoadedDate` |
| Recent records | `OCC&facets=dataResourceUid&flimit=40&fq=eventDate:[NOW-30DAYS TO NOW]` (also 7 and 365 days; `firstLoadedDate:[NOW-30DAYS TO *]`) |
| Non-iNaturalist recent | `OCC&facets=dataResourceUid,speciesGroup&fq=-dataResourceUid:dr1411&fq=-dataResourceUid:dr2009&fq=firstLoadedDate:[NOW-30DAYS TO *]&fq=eventDate:[NOW-90DAYS TO NOW]` |
| Images and sounds by licence | `OCC&fq=multimedia:Image&facets=multimediaLicense,dataResourceUid&flimit=20` (and `multimedia:Sound`) |
| Lists in the box | `OCC&fq=speciesListUid:<dr>` and the facets URL with the same `fq` (and `fq=year:[2016 TO *]`) |
| Monthly seasonality | `OCC&fq=taxonConceptID:"<guid>"&fq=year:[2006 TO 2025]&fq=occurrenceStatus:PRESENT&facets=month,dataResourceUid&flimit=-1` |
| Weekly seasonality | `OCC&fq=startDayOfYear:("337" OR … OR "343")&fq=year:[2006 TO 2025]&fq=occurrenceStatus:PRESENT&facets=taxonConceptID&flimit=-1` |
| First of season | `OCC&fq=taxonConceptID:"<guid>"&fq=eventDate:[<year>-07-15T00:00:00Z TO <year>-12-31T23:59:59Z]&fq=occurrenceStatus:PRESENT&facets=startDayOfYear&flimit=-1` (humpback 1 Apr–31 Aug; greengrocer 1 Aug–31 Dec) |
| Areas | `OCC&facets=cl11170` (also `cl11178`, `cl11033`, `cl11014`, `cl11019`, `cl1049`, `cl2124`); per area `OCC&fq=cl11178:"<name>"&fq=year:[2006 TO *]&fq=occurrenceStatus:PRESENT&facets=taxonConceptID&flimit=-1` |
| Cells | `OCC&fq=year:[2006 TO 2025]&facets=point-0.01&flimit=-1`; per cell `fq=point-0.1:"-33.8,151.2"&facets=species&flimit=-1` |
| Place panel | `https://api.ala.org.au/occurrences/explore/groups?lat=-33.795&lon=151.150&radius=1&fq=year:[2016 TO *]`; `/explore/group/ALL_SPECIES?…&pageSize=15&sort=count` |
| Intersect | `https://spatial.ala.org.au/ws/intersect/cl2125,cl2124,cl11019,cl11016,cl11014,cl11004,cl10955,cl11220/-33.795/151.150` |
| Species pages | `https://api.ala.org.au/namematching/api/search?q=<name>` then `https://api.ala.org.au/species/species/<guid>` |
| Images | `https://api.ala.org.au/images/ws/image/<id>`; cross-check `https://api.inaturalist.org/v1/observations/204510844` |
| Lists | `https://api.ala.org.au/specieslist/v2/speciesList?isAuthoritative=true&pageSize=200`; `?title=<word>`; `/v2/speciesListItems/<dr>?pageSize=500` |
| Sensitive | `https://api.ala.org.au/sensitive/ws/species` |
| Contributors | `https://api.ala.org.au/metadata/ws/dataResource/<uid>`; `https://api.ala.org.au/metadata/ws/dataResource` |
| Observer fields | `OCC&fq=dataResourceUid:<uid>&facets=recordedBy&flimit=50` (classified by form only; no names kept) |
