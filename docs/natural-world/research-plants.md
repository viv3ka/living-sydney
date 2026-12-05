# Plants, trees, vegetation and protected land: sources for Living Sydney and Living Melbourne

Research of 5 December 2026 for the natural-world plan. Scope: trees, vegetation, habitat and protected land inside the two
cities' boxes (Sydney -34.10 to -33.60, 150.27 to 151.40; Melbourne -38.16 to -37.58, 144.60 to 145.40). Seagrass, kelp,
mangroves and saltmarsh are the water session's; animals, the ALA platform, pollen and satellite greenness belong to the others.
Every figure below comes from a request made that day, with a generic client name and no key; where something was not
requested, it says so. The candidate records are in [plants.records.json](plants.records.json), in the shape of the registry's
candidates.

Today a Living City tree is a position and a height (`t` tiles, four int16 per tree) taken from canopy maxima or OpenStreetMap,
and the About panel lists tree species as "not observed". The sources below can change that in three ways: name trees one by
one where councils publish them, give the bush a likely species from the vegetation maps, and lay the protected, burnt and
threatened land over the ground.

## 1. Best finds, ranked by value for effort

| # | Find | City | What it would give the city | Form | Effort | Licence |
|---|---|---|---|---|---|---|
| 1 | **Melbourne's open council tree inventories**: Casey (live, weekly), Wyndham, Brimbank, Hobsons Bay, Manningham, Port Phillip, Glen Eira, Yarra, Geelong, plus the City of Melbourne's already in the registry | Melbourne | About 695,900 council trees with species inside the box, from ten councils across the west, the inner south and the south-east: Casey 191,547, Brimbank 122,421, Wyndham 95,280, City of Melbourne 82,064, Hobsons Bay 72,174, Manningham 60,804, Port Phillip 46,432, Yarra 20,767, Geelong 4,437; Glen Eira not counted | Baked: trees placed with species and size, basis observed | Small to medium: one reader per file, one name table (Casey writes "Eucalypt" and "Kanooka") | CC BY 2.5, 3.0 or 4.0; Casey's terms page is blank |
| 2 | **BioNet PCT species table with the State Vegetation Type Map** | Sydney | A likely species for every tree in Sydney's bush, Blue Mountains included: the map gives the community at 5 m (130,909 polygons in the box), the table its trees with frequency and cover (23,678 tree rows) | Baked: species drawn per tree, basis estimated; panel names the community | Medium | CC BY 4.0 |
| 3 | **Fire histories** (NPWS and Victoria) | Both | Years since fire for every burnt place: 4,252 fires in Sydney's box (newest 12 October 2026), 2,903 in Melbourne's (newest 2 June 2025), with wildfire, hazard-reduction or Traditional Owner burn | Baked tint of ground and canopy; panel | Small to medium | CC BY 4.0 |
| 4 | **A trait table for the commonest species**, from AusTraits 8.0.0 and other open sources, finished by hand | Both | Crown shape, deciduous or evergreen, flowering month and colour, autumn colour for the 78 commonest species, enough for jacarandas in November and plane trees bare in winter | Shipped table; renderer rule | Small to medium (a day of scripting, then 21 to 32 hours of hand work for 78 species) | AusTraits CC BY 4.0 |
| 5 | **Protected land**: NPWS estate, PARKRES and PLM25, CAPAD, World Heritage, Ramsar | Both | Names and outlines of 47 NPWS reserves in Sydney's box and 550 PARKRES parks and reserves in Melbourne's; the Blue Mountains and Carlton Gardens World Heritage areas; Towra Point and the Port Phillip Ramsar sites | Baked outlines; panel | Small | CC BY 4.0 (CAPAD "CC-BY") |
| 6 | **Threatened communities**: TECs of Greater Sydney, Victoria's FFG communities | Both | "Cumberland Plain Woodland, critically endangered" on 21,937 ha; Blue Gum High Forest, Eastern Suburbs Banksia Scrub; the western basalt grasslands | Panel; optional outline | Small | CC BY 4.0 |
| 7 | **Victoria's EVC map with the Victorian Biodiversity Atlas** | Melbourne | Estimated species for Melbourne's bush: 42,032 EVC polygons in the box, with species pools tallied from 30,717 VBA tree records (the official EVC species lists refuse a plain client) | Baked, basis estimated | Medium | CC BY 4.0 |
| 8 | **Sydney metropolitan vegetation map 2016** | Sydney | Named dominant species per polygon (82,442 in the box), sharper than item 2 where it covers | Refines item 2 | Small after item 2 | CC BY 4.0 |
| 9 | **Pre-clearing maps** (NSW 1750 PCT, Victorian 1750 EVC) | Both | A "before the city" view: 43,911 and 4,823 polygons | Toggle layer, labelled modelled | Medium (item 2's machinery) | CC BY 4.0 |
| 10 | **Permission asks for unlicensed inventories**: Parramatta 66,351 records, Boroondara 108,376, Maribyrnong 46,823, University of Melbourne 5,036 | Both | Observed species for central Parramatta and three Melbourne areas | As item 1 | Small once licensed | None stated: ask |
| 11 | **Significant-tree registers as panel text**: Yarra 232 and Boroondara's 2016 groups (open); Randwick 792, Boroondara 1,336, City of Melbourne 291 (unlicensed); City of Sydney 2,504 (all rights reserved) | Both | The stories of the cities' landmark trees | Panel | Small | Mixed; see 2.1 |

Not in the table because the registry already has them: the City of Sydney's inventory (`cos-trees`, 49,582 trees, CC BY)
and the City of Melbourne's (`com-trees`), Meta's canopy heights and Vicmap's urban tree points. Item 1 extends `com-trees`
to nine more councils; Sydney has no equivalent, which is why items 2 and 10 matter more there. What stands in the way is
listed in section 4 (asks) and section 5 (rejected).

## 2. Each source in detail

Every test below was made on 5 December 2026 with a generic client name. "Not requested" means exactly that. Counts are for the
city's box unless said otherwise: Sydney -34.10 to -33.60, 150.27 to 151.40; Melbourne -38.16 to -37.58, 144.60 to 145.40.

### 2.1 Trees one by one

Two kinds of source name trees one by one. A council inventory holds a point for each council-owned street and park tree,
usually with species and size; a significant-tree register lists a few hundred landmark trees with a story. Neither covers
private gardens. The registry already holds the City of Sydney's (`cos-trees`) and the City of Melbourne's (`com-trees`)
inventories. The City of Sydney's layer now has 49,582 trees, seven fewer than when the registry tested it, and was edited the
day before this test; it carries 785 species names, the City of Melbourne's 678. The commonest:

- City of Sydney: *Lophostemon confertus* 4,478, *Platanus acerifolia* 3,564, *Melaleuca quinquenervia* 3,454, *Tristaniopsis
  laurina* 1,913, *Jacaranda mimosifolia* 1,559, *Corymbia maculata* 1,528, *Angophora costata* 1,361.
- City of Melbourne: *Eucalyptus camaldulensis* 8,338, *Platanus × acerifolia* 5,070, *Allocasuarina verticillata* 3,452, *Ulmus
  procera* 3,291, *Eucalyptus melliodora* 3,043, *Corymbia maculata* 2,902.

Every council in each box was checked: its open-data portal or ArcGIS organisation, Data.NSW, DataVic and data.gov.au, its
website for a register or a street-tree master plan, and ArcGIS Online by name and by area. Each published layer was tested
with a count, its fields and two samples.

**Sydney's 34 councils.** Two publish a tree-by-tree inventory with species; six publish part of one; twenty-six publish
nothing found. The City of Sydney's is the only one that is both complete and openly licensed. Totals: about 89,850 council
trees with species are reachable in the Sydney box, 49,582 of them under an open licence.

| Council | Trees published | What, how many, which fields | Licence | Significant-tree register | Street-tree master plan |
|---|---|---|---|---|---|
| Sydney | **yes** | ArcGIS `Trees/FeatureServer/0`: 49,582 (35,417 street, 14,165 park), all with species; height, crown, DBH, age class; edited 2026-12-04 | CC BY 4.0 (item badge; the Data.NSW copy says "License Not Specified") | Data, 2,504 trees with statements of significance: **all rights reserved** | Data, 3,862 street sections with species per footpath (2022): **all rights reserved** |
| Parramatta | **yes** | ArcGIS `OpenSpaceTrees`: 66,351 records, 39,700 current, 37,865 with genus; DBH; heights in 42; 2015 i-Tree street survey; edited 2024-02-07 | **None stated** | None found | Newington plan PDFs (403) |
| Randwick | partial | Register 792 canopy polygons with species; cycleway 284 trees (species, height, DBH, crown, 2019); light rail 1,060 (common names, 2016) | None stated | **Data** (the 792) | Precinct polygons (16), no species; PDF not obtained |
| Ryde | partial | Public Trees 2013, 24,100 points, height only, no species | CC BY | PDF (403) | PDF (403) |
| Hornsby | partial | Plantings 440 (2025) and 2,943 (2019; staff names in a field); remnant stands 2008, 1,435 polygons with species lists | Plantings none stated; remnant stands CC BY | Not found | Not found |
| Ku-ring-gai | partial | Tree-works approvals: 35,057 parcels, 1,082 with species, weekly; parcels, not trees | None stated | "Iconic Tree Register" named; site 403 | Not found |
| Northern Beaches | partial | Iconic Tree Register, 9 trees | None stated ("test only") | The same 9 | Not found |
| Georges River | partial | Register as an HTML table: 257 trees at 16 sites with coordinates | None stated | HTML (adopted 2023) | PDF 2024 |
| Bayside | no | Map server behind a Cloudflare challenge | | Not found | Not found |
| Blacktown | no | | | Register since 1985 (search result; page 403) | Not found |
| Blue Mountains | no | | | Not found | 2010 plan (news page; PDF not requested) |
| Burwood | no | Only an Esri Australia demo of 24 trees | | Not found | Not found |
| Camden | no | | | Not found | Being drafted |
| Campbelltown | no | | | PDF 2021 (403) | Not found |
| Canada Bay | no | | | Not found | Not found |
| Canterbury-Bankstown | no | "Public Tree Explorer" is a Power BI dashboard with no data endpoint | | Not found | Not found |
| Cumberland | no | | | Not found | Urban Tree Strategy 2020 PDF |
| Fairfield | no | | | Not found | Draft 2023 PDF (403) |
| Hawkesbury | no | GIS hosts did not answer | | Not found | Not found |
| Hunters Hill | no | | | Register of 60 listings (search; page 403) | Not found |
| Inner West | no | 25 ArcGIS services, none trees | | Not found | Marrickville plan and Ashfield strategy PDFs |
| Lane Cove | no | Third-party layers need a token | | Not found | Not found |
| Lithgow City | no | | | Not found | Not found |
| Liverpool | no | Server folders need a token (499) | | Not found | Strategy PDF (403) |
| Mosman | no | | | Not found | Not found |
| North Sydney | no | | | Not found | Strategy download 202, empty |
| Penrith | no | 365,635 bare points and 6,282 work tasks on a university account; not council-published, no licence | | Not found | Not found |
| Strathfield | no | | | Register of 1995 (403) | Not found |
| Sutherland Shire | no | | | Not found | Not found |
| The Hills Shire | no | | | Not found | Not found |
| Waverley | no | | | PDF 2024 (403) | PDF 2008 (403) |
| Willoughby | no | | | Natural Heritage Register (403) | Exists per search; site 403 |
| Wollondilly | no | | | Under development | Not found |
| Woollahra | no | Server folders need a token (499) | | 1991 register, under review | PDF (403) |

The state's council layer also returns two unincorporated areas in the box, "Sydney Harbour Area" and "Botany Bay Area", which have no council. The agencies checked
(Sydney Olympic Park, the Harbour Trust, Greater Sydney Parklands, Western Sydney Parklands, Place Management NSW) publish no
inventory; Sydney Olympic Park has 539 tree grates without species. "403" means the council's site refused a plain client
(Akamai, Cloudflare or Incapsula); none was evaded.

**Melbourne's 31 councils.** Ten publish their trees one by one under an open licence, seven publish something partial,
fourteen nothing found. Most of the open ones are static files of 2018 to 2022 on data.gov.au (DataVic's search does not
list them); only Casey and the City of Melbourne are live. Open trees with species inside the box: about 695,900 (Glen Eira
uncounted). Public but unlicensed layers would add about 240,850 more, and Whitehorse's viewer another 111,739.

| Council | Trees published | What, how many, which fields | Licence | Significant-tree register | Street-tree plan by street? |
|---|---|---|---|---|---|
| Melbourne | **yes** | Opendatasoft, 82,064 with species, DBH, planting year; no height (the registry's `com-trees`). ArcGIS `trees_in_parks` 51,151 records with height and crown, edited 2026-11-05, no licence | CC BY | Exceptional Tree Register as ArcGIS layers only: 291 (2021) and 131 (2015), no licence | Planting schedules: 839 segments with years, no species |
| Casey | **yes** | Opendatasoft, 205,614 trees, 195,765 in the box, 191,547 with a species; height, DBH, crown, age; weekly | "CC BY 3" (field); portal terms "not been defined yet" | 2018 strategy PDF, about 1,000 trees | No; per-subdivision plans unpublished |
| Brimbank | **yes** (2019) | Shapefiles: 87,273 existing street and 35,148 existing park trees with a genus; classes for height, crown, DBH | CC BY 2.5 AU | PDFs (site 403) | 2016-46 strategy, 44 MB PDF (not opened); 392 planned plantings with species (no licence) |
| Hobsons Bay | **yes** (2019) | CSV, 82,100 rows, 72,174 with a genus; no height. A 2021 ArcGIS copy (89,923, with height) has no licence | CC BY 2.5 AU | None; Heritage Overlay | Species by site size, not by street |
| Manningham | **yes** (2008-18 survey) | CSV, 66,904 street trees, 60,804 real; height and DBH classes | CC BY 3.0 AU | None; 2006 heritage study | Precinct palettes (site 403) |
| Port Phillip | **yes** (2022) | CSV, 46,432, all with species; DBH, crown, height, planted | CC BY 2.5 AU | None | 2026-40 strategy, appendix street by street (species unconfirmed; site 429) |
| Glen Eira | **yes** (2020-21) | GeoJSON 22.4 MB (over the cap, not counted): species, DBH, height, spread | CC BY 2.5 AU | Classified Tree Register, web list of 160 or more | No evidence |
| Yarra | **yes** (2019) | CSV, 20,782 with species, DBH, height; plus 232 significant trees | CC BY 4.0 | The 232-tree CSV | No |
| Wyndham | **yes** (2018) | Datastore, 97,941 (95,280 in the box) with species, height, crown, DBH, age, inspection date; a 2020-21 ArcGIS layer of 18,940 has no licence | CC BY 2.5 AU | 2022 PDF of 176 trees, no coordinates | No |
| Greater Geelong | **yes** (sliver) | Opendatasoft, 193,820 trees, 4,636 in the box (Portarlington, Indented Head) | "CC BY 3" (field) | Heritage Overlay only | No |
| Boroondara | partial | ArcGIS: 108,376 trees with species; 124,211 asset records synced daily; 1,336 significant trees with height, crown, DBH | None stated (2016 file of 314 significant groups: CC BY 3.0 AU) | Data (the 1,336), no licence | No |
| Maribyrnong | partial | ArcGIS, 46,823 trees (October 2020) with species; a field names staff | None stated | PDFs, 73 trees and 3 pairs | **Yes**: Street Tree Planting Strategy 2013, section 8, species and count per street (PDF) |
| Melton | partial | ArcGIS, 116,135 trees (81,229 in the box) of the 11 commonest species only | None stated | Heritage Overlay | Plant list only |
| Whitehorse | partial | A vendor viewer's 31 MB file, 111,739 trees, species as numeric codes | None stated; not a publication | Vegetation Protection Overlay statements | No |
| Merri-bek | partial | ArcGIS, recommended species for 5,896 street segments; not an inventory; stale since 2021 | None stated | 492 trees (2021), TreePlotter map | **Yes, as data** (that layer) |
| Cardinia | partial | ArcGIS, 165 significant trees, none in the box | None stated | The same, plus 2009 and 2021 PDFs | Township policy PDF |
| Hume | partial | 2015 trees on AURIN, not retrievable | **CC BY-NC 4.0** | None found | Species list PDF |
| Banyule | no | | | Environmental Significance Overlay, 94 trees or groups | Strategy PDF, no |
| Bayside | no | | | Web tables, 105 trees at 108 locations with species | Palette per suburb, not per street |
| Darebin | no | | | None found | Palette PDF, no |
| Frankston | no | | | Web table, about 70 trees | 2006 plan, species by zone |
| Greater Dandenong | no | | | Heritage Overlay | No |
| Kingston | no | (The ArcGIS "City of Kingston" is in Ontario) | | 2015 register PDF, 87 trees | No |
| Knox | no | | | Vegetation Protection Overlay | No |
| Maroondah | no | | | Heritage Overlay and landscape overlay | No |
| Monash | no | | | Vegetation Protection Overlay | Four precincts with species |
| Moonee Valley | no | Pruning points only | | Overlay schedule, refs T1 to T470 with species (planning PDF) | None found |
| Nillumbik | no | | | Points to the National Trust | No |
| Stonnington | no | | | Size rule and Heritage Overlay | No |
| Whittlesea | no | Pruning zones only | | None found | No |
| Yarra Ranges | no | | | Heritage Overlay | No |

Agencies: Parks Victoria and Melbourne Water publish no trees; the Royal Botanic Gardens' census is offline until early
2027; the University of Melbourne publishes a 9,847-tree campus inventory (5,036 in the box) without a licence. The National
Trust's register (about 30,000 Victorian trees, by its own count) forbids copying without permission. Register and strategy
cells come from a web sweep: the pages were opened unless the site refused (403 or 429), in which case the cell rests on a
search result.

**What this means.** Sydney is poorly served: outside the City of Sydney, the only inventory with species is Parramatta's,
and it carries no licence. Melbourne is well served: ten councils publish open inventories, though most are snapshots of 2018
to 2022 that will drift from the ground. The best tree stories, the significant-tree registers, are mostly PDFs or
all-rights-reserved layers; the open ones are Yarra's 232 trees and Boroondara's 2016 list. The National Trust's Register of Significant Trees
(trusttrees.org.au) spans both cities; its "around me" page at the Royal Botanic Garden returned markers such as a Swamp
Mahogany (*Eucalyptus robusta*) listed at State level, but the site offers no data and its terms forbid copying without
permission.

Three cautions for the bake. Several layers carry personal details that must never reach a tile or panel: staff names in
Hornsby's 2019 plantings and Maribyrnong's 2020 extract, and the nominators' contact fields in a public Northern Beaches layer
(not fetched). Species fields need cleaning: Casey mixes botanic and common names, Parramatta splits genus and species and
writes cultivars into the species ("viminalis cv"), Hobsons Bay and Brimbank write "Unknown" and "Not Specified". And a
council's planting year is often a placeholder (Port Phillip's 1/01/1970).

### 2.2 Vegetation maps

**NSW State Vegetation Type Map, extant (`nsw-svtm-extant-pct`).** The state's map of plant community types (PCTs), the unit
NSW now uses for all vegetation, at 5 m. It covers the whole Sydney box, the Blue Mountains and the Cumberland Plain included.
The service `mapprod3.environment.nsw.gov.au/.../VIS/SVTM_NSW_Extant_PCT/MapServer` has the raster (layers 0 to 2) and a
polygon layer 3 with `PCTID`, `PCTName`, `vegClass` and `vegForm`. 130,909 polygons intersect the box. A page of 1,000
polygons with full geometry was 8,416,452 bytes of Esri JSON, so the box is about a gigabyte unsimplified; `f=geojson` answers
502, `f=json` works. The statewide download is a 4.7 GB zip. Licence CC BY 4.0 (SEED). Form: baked into the ground (tint by
formation) and into the trees (each tree placed in bushland takes a species from its PCT, below), and a panel naming the
community. Effort: medium. The bake would page the polygon layer with `maxAllowableOffset` of a metre or two, rasterise PCT to
the tree grid of each tile, and look up species.

**BioNet Vegetation Classification (`bionet-vegclass-pct-growthform`).** The key to species in the bush. An OData service at
`data.bionet.nsw.gov.au/biosvcapp/odata` describes every PCT: `VegetationClassification_PCTGrowthForm` lists its species with
growth form, frequency in survey plots and median cover. 1,846 PCTs are approved; the growth-form table has 197,783 rows,
23,678 of them trees. For PCT 3595, Sydney Coastal Sandstone Gully Forest, the trees are *Banksia serrata* (frequency 0.89,
cover 2), *Angophora costata* (0.86, cover 3) and *Eucalyptus piperita* (0.85, cover 3), which is the familiar Sydney gully.
`PCTDefinition` adds a prose description, the formation and the share cleared. The stratum table (heights by layer) was empty
for every new PCT tried (3110, 3592, 3595, 3619). Each record says `dcterms_rights: CC-BY 4.0`. Form: a bake input, a table
fetched once. Effort: small.

**Native Vegetation of the Sydney Metropolitan Area v3.1, 2016 (`nsw-sydney-metro-veg-2016`).** The older, finer map of the
metropolitan bush, and the only one that names the **dominant species of each polygon** (`DomSpp`), with structure, condition
and threatened-community status. 82,442 polygons in the box, 111,235 ha mapped. A Cumberland Plain sample reads
`S_GW03: Cumberland Shale Plains Woodland`, `DomSpp E.tereticornis/E.molucanna+/-E.crebra/E.eugeinioides`, `TEC_NSW Cumberland
Plain Woodland`. The largest units are Coastal Sandstone Gully Forest (18,126 ha) and Sydney South Exposed Sandstone Woodland
(14,313 ha); Blue Gum High Forest keeps 650 ha. It stops at the foot of the mountains. CC BY 4.0; download 349 MB. Form: species
pools where it covers, panel text. Effort: small once the SVTM step exists (the abbreviations need a hand-made expansion).

**Pre-clearing maps (`nsw-svtm-pre-clearing`, `vic-nv1750-evc`).** Modelled vegetation before 1788: 43,911 PCT polygons in the
Sydney box, 4,823 EVC polygons in Melbourne's. Both CC BY 4.0. Form: a derived "before the city" layer behind a toggle, always
labelled modelled. Effort: medium (the same machinery as the extant maps).

**Victoria's Ecological Vegetation Classes, 2005 (`vic-nv2005-evc`).** Victoria's equivalent of the PCT map, modelled at
1:100,000, with each EVC's bioregional conservation status. The state's open-data WFS (`opendata.maps.vic.gov.au/geoserver/wfs`,
layer `open-data-platform:nv2005_evcbcs`) serves it keyless as GeoJSON, 5,000 features a page: 42,032 polygons in the box. A
sample: Swampy Riparian Complex, Endangered, Gippsland Plain. In the first 5,000 polygons Grassy Dry Forest (2,228 ha) and
Plains Grassland (2,102 ha) lead. 500 polygons with geometry weighed 679,196 bytes, so the box is about 60 MB. CC BY 4.0. It is
older and coarser than the NSW map, and Victoria publishes no open table of species per EVC: the EVC benchmark documents that list
them answered 403 to a plain client. The species pools must come from the Victorian Biodiversity Atlas instead (below). Form and
effort as for the SVTM: medium.

**Threatened communities.** `nsw-tec-greater-sydney` maps 35 communities in 29,580 polygons in the box: Cumberland Plain Woodland
(critically endangered, 21,937 ha), Sydney Turpentine-Ironbark Forest, Blue Gum High Forest (793 ha), Eastern Suburbs Banksia
Scrub (511 ha). Victoria's `vic-ffg-communities` (22,332 polygons in the box) carries the western plains: in the first 5,000
polygons, Western (Basalt) Plains Grasslands cover 3,173 ha and Western Basalt Plains (River Red Gum) Grassy Woodland 727 ha; it
is derived from the 2005 model. Both CC BY 4.0. NSW's critically-endangered map (`nsw-ceec-v6`) is raster-only and repeats the
TEC layer. Form: a panel ("Cumberland Plain Woodland, critically endangered"), an optional outline, and an input to stories.
Effort: small.

**Biodiversity Values Map (`nsw-biodiversity-values-map`).** 23,543 polygons in the Sydney box marking land where clearing
triggers the offsets scheme. CC BY 4.0. A regulatory map; a panel at most.

**Land cover and land use.** ESA WorldCover 2021 (10 m, CC BY 4.0) covers each box with one tile: S36E150 (20 MB) for Sydney,
S39E144 (66 MB) for Melbourne. Digital Earth Australia's annual Landsat land cover (25 m, CC BY 4.0) runs 1988 to 2025, four
tiles of about 2 MB a year over each box. NVIS major vegetation groups are too coarse to help. NSW Land Use 2017 (100,887
polygons in the box) and Victoria's VLUIS 2021/22 (178,345) would only refine what OpenStreetMap already gives the ground.
Victoria's Vicmap Tree Density (21,974 polygons) and statewide forest type SVEG100 (2,112 polygons, e.g. "General eucalypts")
help fill and name forest outside the urban tree points. NSW's Woody Vegetation Extent 2021 (5 m) exists only as a 4.2 GB zip.

### 2.3 Protected and cared-for land

**NSW parks (`npws-estate`).** 47 NPWS reserves intersect the box (Agnes Banks Nature Reserve, IUCN Ia, 122.77 ha, for one);
the wider "all managed land" layer has 312 polygons. CC BY 4.0. **Victoria (`vic-parkres`, `vic-plm25`).** PARKRES has 550
polygons in the box (Yarra Bend Park, metropolitan park, Parks Victoria as committee of management, 245 ha; versioned
2026-11-26); PLM25 describes every parcel of public land, 7,495 in the box, with its on-ground use ("Parklands and gardens").
CC BY 4.0. **CAPAD 2024 (`capad-2024`)** has 42 protected areas in the Sydney box and 102 in Melbourne's (77 of them small
natural features reserves); "CC-BY" per DCCEEW. It is a snapshot at 30 June 2024; the state layers are fresher. **World
Heritage**: the Greater Blue Mountains Area, the Opera House and three convict sites in Sydney's box; the Royal Exhibition
Building and Carlton Gardens in Melbourne's. **Ramsar**: Towra Point (633 ha) in Sydney; Port Phillip Bay (Western Shoreline)
units and Edithvale-Seaford in Melbourne (and `vic-ramsar25` at 1:25,000). **Corridors**: the Cumberland subregion corridors
(70 polygons) and the SSROC Connected Corridors (8,812). **Community gardens**: the City of Sydney lists 22 (CC BY; the records
carry group email addresses, which must be dropped). Bushcare and Landcare: neither state catalogue has a dataset of sites (Data.NSW "bushcare sites" 0 results; DataVic has only Landcare group boundaries). Two council-level layers turned up on ArcGIS Online, neither with a licence: Woollahra's "Bushcare Groups" (10 points, with meeting times such as "Every Tuesday and the fourth Saturday of the month"; item modified 2022-11-18) and Melbourne Water's "Landcare Groups" for Port Phillip and Westernport (83 group areas with their network, e.g. Balcombe and Moorooduc Landcare Group, 11,251 ha; updated 2021). Good panel text; ask before use. An OpenStreetMap count of community gardens
was not requested: Overpass answered 502, at capacity. Form for all of these: outlines and names baked into the ground, and a
panel for a clicked place. Effort: small.

### 2.4 Collections

The **Botanic Gardens of Sydney** keep records of over 280,000 plants (their own figure) but publish none as data. The Garden
Explorer map service (`mapprod2.../RBG/GardenExplorerNSW`) holds only CAD lines for paths and beds (5,096 lines at the Royal
Botanic Garden, 854 at Mount Annan, 255 lines and 74 beds at Mount Tomah). GBIF holds the gardens' PlantBank seed records, not the
living collection. **Royal Botanic Gardens Victoria**'s Living Collections Census answered with a notice that it is offline
"while we undergo a comprehensive software framework upgrade" and expected back "in early 2027". The City of Melbourne's
Threatened Plant Living Collection Plan (200 species, CC BY) is a plan without positions. **Herbaria**: the NSW AVH feed has
69,844 specimens in the Sydney box, MEL 38,403 in Melbourne's (CC BY 4.0, via GBIF); the **Victorian Biodiversity Atlas** flora
layer has 366,741 records in Melbourne's box (CC BY 4.0 for its DataVic grid summaries; this layer's licence not read), with a
life form for each record (`nvis_gf`: Tree, Shrub, Tussock grass) and an origin (Introduced). Its records name their
collectors, which must be dropped. These three overlap the ALA session; for this plan they matter as the source of species
pools per EVC.

### 2.5 Disturbance

**Fire.** NSW's `npws-fire-history` holds 4,252 fire polygons in the Sydney box: 1,909 wildfires back to the 1943-44 season and
2,343 prescribed burns back to 1971-72. The newest is a wildfire on the Burns Road fire trail in Georges River National Park,
started 12 October 2026; the layer was verified on 3 November. Victoria's `vic-fire-history` has 2,903 polygons in the box,
from a 1927 bushfire of 21,020 ha to a fire at Boundary Road on 2 June 2025, including Traditional Owner burns at Wollert in May
2025; a ready-made "last burnt" overlay has 2,578. Both CC BY 4.0. NSW's fire severity maps (FESM, 2016-17 to 2024-25) add how
hard each fire burned; identify requests answered 502, the service itself 200. The RFS publishes no fire history. Form: a
derived layer of years since fire, baked as a tint of ground and canopy (black trunks and epicormic green after a recent burn),
and a panel. Effort: small to medium.

**Weeds.** NSW's Biosecurity Information System publishes weed records through GBIF: 73,618 in the Sydney box, newest January
2026 (*Asparagus aethiopicus*, *Ludwigia peruviana*), generalised to grid cells. Licence **CC BY-NC 4.0: non-commercial, the
owner's decision.** WeedWise's 300-odd profiles and the Greater Sydney priority list are web pages without an API. In Victoria,
VBA records marked Introduced are the only spatial weed data found. Form: a weed-pressure panel or story input. Effort: small,
once the licence is settled.

**Myrtle rust and dieback.** No spatial dataset in either catalogue (Data.NSW "myrtle rust": one unrelated hit; DataVic: none).
Western Sydney University's "Cumulative risk of multiple types of dieback on koala habitats" (CC BY) is a risk model aimed at
koala habitat; left to the animals session.

### 2.6 Fungi

Fungimap's observations reach GBIF under CC BY 4.0: 750 in the Sydney box and 5,885 in Melbourne's, with dates and an
uncertainty (one Sydney record of *Pycnoporus coccineus* is good to 1,000 m, another of *Psilocybe ceres* to 50 m). Too sparse to
map; enough for a seasonal story ("fungi season") or a panel. The ALA session covers the platforms that carry them.

### 2.7 Traits for drawing each species

To draw a tree as its species, the renderer needs a small table: crown form, evergreen or deciduous (and when bare), flowering
months and colour, autumn colour, a typical height, and bark and foliage colour. The fifty commonest species in each city's
inventory (section 2.1) name **78 distinct species** (48 in Sydney's list, 49 in Melbourne's, 19 shared), not the 85 first
guessed. Names were first matched to accepted names (ALA name matching against APC, Catalogue of Life, and WCVP 16 on
ChecklistBank, since POWO answered 403 behind a Cloudflare challenge). Councils' spellings need care: *Platanus acerifolia* is
*P. × hispanica*, *Acmena smithii* is *Syzygium smithii*, *Sapium sebiferum* is *Triadica sebifera*.

**Sources tested** (all 5 December 2026):

| Source | Who | Endpoint and format | Licence | What it gives |
|---|---|---|---|---|
| **AusTraits 8.0.0** (`austraits-8`) | AusTraits consortium, Zenodo record 24543275, published 2026-11-26 | `austraits-8.0.0-observed-means.csv.gz`, 20,562,032 bytes, one row per taxon and trait | CC BY 4.0 ("Individual datasets remain the copyright of their contributors"; cite each `dataset_id`) | Leaf phenology, `flowering_time` as a twelve-month y/n string, flower colour classes, height, eucalypt bark type. 74 of the 78 species have a record. Wrong on leaf phenology for 7 (it calls the London plane evergreen, from one record); heights include outliers (35 m for weeping bottlebrush) |
| **City of Sydney Tree Species List** (`cos-tree-species-list`) | City of Sydney | ArcGIS `City_of_Sydney_Tree_Species_List/FeatureServer/0`, 297 species | **CC BY-SA 4.0 (ShareAlike)** per the ArcGIS item; Data.NSW says "License Not Specified" and lists no files | `Dormancy` (Evergreen 216, Deciduous Winter 56, Deciduous Other 25), `F_Shape` (ten crown forms), nominal height and spread. All 48 Sydney species, 27 of Melbourne's |
| **Flora of Australia online** | ABRS via ALA Profiles | `profiles.ala.org.au/opus/foa/profile/{uuid}/json` | "All material CC-BY unless otherwise stated" | Prose: flowering months, flower colour, and the **only open autumn hues** (*Quercus palustris* "bronze to reddish", *Lagerstroemia* "yellow, orange then scarlet/red"). 52 of 78 species; no flame tree |
| **VicFlora** | Royal Botanic Gardens Victoria | GraphQL `vicflora.rbg.vic.gov.au/graphql` | Text CC BY 4.0; images CC BY-NC-SA (non-commercial) | Specimen phenology by month, profile text. 44 of 78 |
| **iNaturalist histograms** | iNaturalist | `api.inaturalist.org/v1/observations/histogram` with the Flowers and Colored Leaves annotations | Terms of Service; API "not data scraping", 100 requests a minute | Observed flowering by month in each city: jacaranda flowers annotated Oct 9, **Nov 15**, Dec 2 in Sydney, Nov 4, Dec 3 in Melbourne; flame tree peaks in November. Too few colour annotations to time autumn |
| **USFS Urban Tree Database** | US Forest Service | RDS-2016-0005 zip, 1,131,781 bytes | "can be used without additional permissions or fees" | DBH-to-height and crown equations, tree-type codes for 23 species: turns Melbourne's trunk diameters into heights |
| **Wikidata** | Wikimedia | SPARQL | CC0 | Sparse: foliage type for 16 rows, flower colour for 6 |
| USDA PLANTS | USDA | `plantsservices.sc.egov.usda.gov/api` | Not confirmed (the conditions PDF did not load) | Characteristics for 22 species; US seasons |
| GIFT | University of Göttingen | `gift.uni-goettingen.de/api/extended/index3.2.php` | **None stated** | Deciduousness, flower colour, flowering months of unclear hemisphere (jacaranda "Mar" to "Oct") |
| SelecTree | Cal Poly Urban Forest Ecosystems Institute | The site's own JSON | **CC BY-NC** (non-commercial) | The richest drawing data, bark colour included, for 66 species; Californian seasons |
| PlantNET | Botanic Gardens of Sydney | Web pages | **Non-commercial; "Permission must be obtained ... for altering, storing or transmitting"** | The flame tree's "bright coral-red" |
| Which Plant Where | Macquarie University | Web | **All rights reserved; no derivative works** | Not requested |
| TRY | iDiv | Request form | CC BY, but data only after registration and a request | Not requested |

**Coverage of the 48 Sydney and 49 Melbourne species from open sources:**

| Trait | Sydney | Melbourne | Notes |
|---|---|---|---|
| Evergreen or deciduous | 48 | 47 | The City of Sydney list and AusTraits; 25 species are deciduous or semi-deciduous |
| Flowering months (Australian) | 33 | 38 | AusTraits, Flora of Australia, VicFlora; gaps are mostly exotic street trees with flowers a drawing can ignore |
| Flower colour | 39 | 41 | 15 species in each city have inconspicuous flowers. The flame tree's red is only in non-commercial sources |
| Autumn colour (hue named) | 5 of 17 deciduous | 3 of 14 | Flora of Australia text only. Plane, liquidambar, Dutch elm, ginkgo, pear and ash have no open hue |
| Height | 47 | 47 | Better from the inventories themselves |
| Crown form | 48 | 31 | The City of Sydney list's `F_Shape`; 18 species need hand work |
| Bark and foliage colour | 25 (words) | 25 (words) | No open source gives colours |

**What a hand-made table would cost.** About a day of scripting turns the open sources into a CSV with provenance per cell
(the scripts exist in the scratchpad of this research), then 21 to 32 hours of hand work: leafless months for the 25 deciduous
species, a colour for each flower, autumn hues for 18 species, crown forms for 18, and bark and foliage colours for all 78
(the largest part, 8 to 13 hours; a palette of a dozen bark classes would halve it). Two licence consequences: anything taken
from the City of Sydney list makes the table ShareAlike (CC BY-SA 4.0), and anything from SelecTree, PlantNET or VicFlora's
images makes it non-commercial. Values the researcher supplied from knowledge are marked as such in the working notes and need
a citation before use.

## 3. What our own effort could make

Four products, in the order they pay off. Each is a bake step; none needs a live adapter.

**1. A species for every tree, observed where the councils say, estimated elsewhere.** Today a tree is a position and a height
(`t` tiles: four int16 per tree). Add one byte, a species index into a small trait table shipped with the city, and a second byte
for the basis: 0 representative, 1 estimated, 2 observed. Then:

- Inside a council inventory (about 745,500 openly licensed council trees with species: 49,582 in Sydney, about 695,900 in Melbourne; section 2.1), the tree is placed at the
  council's point with its species, height and crown width where given (City of Sydney, Casey, Wyndham, Port Phillip and Glen
  Eira measure both; the City of Melbourne gives trunk diameter and planting year, and Brimbank and Manningham give classes, from
  which height is estimated per species). Canopy maxima within a few metres of an inventory
  tree are dropped so it is not drawn twice. Basis: observed.
- In bushland outside them, the tree keeps its canopy-measured position and height (Meta's raster in Sydney; Vicmap's urban
  points, 6,837,111 in Melbourne's box) and draws a species from its vegetation community: in NSW from the PCT's tree list in
  BioNet, weighted by frequency times cover (Sydney Coastal Sandstone Gully Forest gives Banksia serrata, Angophora costata,
  Eucalyptus piperita), refined by the 2016 metropolitan map's named dominants where it covers; in Victoria from the VBA's 30,717
  tree records in the box, tallied per EVC, since the EVC benchmark species tables refuse a plain client. The draw is seeded by
  position, so it is stable from bake to bake. Basis: estimated. The panel must say so: "Probably a Sydney peppermint, estimated
  from the vegetation map (Sydney Coastal Sandstone Gully Forest); not surveyed."
- In streets and gardens outside the inventories, no honest species can be given. A council's street-tree master plan, where
  it names the species street by street (Maribyrnong's 2013 strategy, Merri-bek's layer; the City of Sydney's 2022 plan is all
  rights reserved), could name the street's trees (estimated, "per the council's street-tree plan");
  otherwise the tree stays representative and unnamed, as today. Do not borrow the City of Sydney's species mix for Parramatta.

Effort: large in total, but it divides: the trait table and the observed inventories first (small to medium), the bush pools
next (medium), master plans last (by hand, per council).

**2. Years since fire.** Merge each state's fire history into "newest fire per place", rasterised to the ground grid, and tint:
black trunks and fresh epicormic green for a year or two, then a fading scar. A panel names the fire and its date, and says
whether it was a wildfire, a hazard-reduction burn or a Traditional Owner burn. Refresh monthly with the bake of the ground,
or as a small static overlay. Effort: small to medium.

**3. A flowering and leaf calendar.** From the trait table (section 2.7), the renderer tints crowns by month: jacarandas purple in
November in Sydney and into December in Melbourne (as iNaturalist's flowering records show), Illawarra flame trees red in
November, golden wattle yellow from July (AusTraits), and the deciduous street trees (planes, elms, liquidambars, pin oaks)
coloured in autumn and bare through winter, on months the trait table sets. Only species-true trees take part, observed or estimated.
Effort: small in the renderer once the trait table exists; the table itself is the work.

**4. Before the city.** The pre-clearing maps of both states, drawn behind a toggle as ground tint and estimated canopy, with a
clear "modelled vegetation of about 1750" label. Effort: medium; the machinery is product 1's.

Smaller derived products: a protected-land layer (NPWS estate or PARKRES, World Heritage, Ramsar) as outlines with names; a
threatened-community outline with a panel; a weed-pressure panel (if the non-commercial licence is accepted); a fungi-season
story from Fungimap and VBA dates.

Labelling, in every case: an estimated species is never shown as observed, the panel names the map it came from, and the About
panel's "What is not observed" list (ARCHITECTURE.md) changes from "tree species" to "tree species outside council inventories
(estimated from vegetation maps where shown)".

## 4. Keys, accounts and permissions to ask for

No source in this report needs a key. What is worth asking for:

| Ask | Whom | What for |
|---|---|---|
| The Register of Significant Trees as data (CSV or GeoJSON) under CC BY | National Trust of Australia (NSW) and (Victoria) | Named, measured landmark trees in both cities; trusttrees.org.au offers no data, and its terms forbid copying without permission |
| A plant-level export of the living collections, with bed or point positions, and its licence | Botanic Gardens of Sydney | The Royal Botanic Garden, Mount Annan and Mount Tomah drawn plant by plant |
| The same, and the date the census returns | Royal Botanic Gardens Victoria | Melbourne Gardens and Cranbourne; the census is offline until early 2027 |
| EVC benchmark species tables as data | Victorian DEECA (biodiversity data) | Species pools per EVC without scraping; the website refuses a plain client |
| A licence for the 2024/25 canopy that allows derivatives, or the height-stratified layer | NSW DCCEEW (Greater Sydney canopy program) | Measured canopy across Greater Sydney; today CC BY-NC-ND |
| Whether CC BY-NC weed records may be shown | The owner first; then NSW DPIRD if needed | 73,618 weed records in Sydney's box |
| A licence for public but unlicensed tree layers | City of Parramatta (66,351 records), Boroondara (108,376 trees, and the 1,336 significant trees), Maribyrnong (46,823), Melton (116,135, eleven species), Whitehorse (111,739 in its viewer), Hobsons Bay (its 2021 layer with heights), Randwick (792 register trees), the City of Melbourne (Exceptional Tree Register, `trees_in_parks` with heights), the University of Melbourne (9,847); and the City of Sydney for its Register of Significant Trees | Observed species where the data is already public |
| An export and a licence | Councils with no open inventory (32 in Sydney, 21 in Melbourne), for example Blacktown, Canterbury-Bankstown, Northern Beaches, Sutherland Shire and The Hills; Kingston, Monash, Knox and Darebin | Observed species beyond the City of Sydney |

Trait sources need no keys either. TRY (iDiv) would need a free registration and a data request, which this research did not make; for these species it would mostly repeat AusTraits. Asking Cal Poly's Urban Forest Ecosystems Institute for SelecTree under terms that allow the project's use would supply bark colours and crown shapes for 66 species, if the project is not non-commercial.

## 5. Looked at and rejected

| Source | Why |
|---|---|
| Greater Sydney Region Tree Canopy 2022 and 2024/25 rasters | CC BY-NC-ND (2024/25) and an "OEH licence" (2022): NoDerivatives blocks baking. Its mesh-block summaries are CC BY but say nothing a tree layer does not |
| Botanic Gardens of Sydney Garden Explorer service | Paths and beds only, no plants |
| NVIS major vegetation groups | Far coarser than the state maps |
| NSW Critically Endangered Ecological Communities map | Raster-only service; the Greater Sydney TEC layer covers the same ground |
| NSW Land Use 2017, Victorian VLUIS | OpenStreetMap already drives the ground; these would add little |
| NSW Woody Vegetation Extent 2021 | 4.2 GB zip for a mask that Meta's canopy and WorldCover already give |
| National Register of Significant Trees website (trusttrees.org.au) | Terms: "No material from this website may be reproduced, broadcast, communicated or copied" without permission; no API, markers embedded in HTML. Ask instead |
| EVC benchmark PDFs | 403 to a plain client; not evaded |
| NSW Koala Tree Index, flying-fox foraging habitat, known koala habitat | Animal habitat: the land-animals session |
| Seagrass, mangrove and saltmarsh layers (Sydney Metro map units, Victorian wetland inventory) | The water session |
| RFS fire history | Not published |
| Overpass count of community gardens | 502 at capacity; the bake's own OSM extract can count them |
| "Street Trees – Penrith" and twins on a university ArcGIS account | 365,635 points with an id and nothing else; not council-published, no licence or provenance |
| Esri Australia "Tree Inventory Public View" | A solution-template demo (83 trees, 23 of them in Burwood) |
| Ku-ring-gai determined tree applications | Approved works per parcel, private ones included; no tree points |
| Ryde Public Trees 2013 | Heights without species; the canopy raster already gives positions and heights |
| City of Melbourne tree-planting zone schedules and "Tree Planting Plan DTP" | Planting years per segment, no species |
| Moonee Valley and Whittlesea "pruning" layers | Pruning months and zones, not trees |
| Canterbury-Bankstown "Public Tree Explorer" | A Power BI dashboard with no data endpoint; not probed further |
| ArcGIS "City of Kingston" `Trees1` and "Willoughby Tree Map" | Kingston, Ontario and Willoughby, Ohio |
| Whitehorse viewer file | A vendor viewer's internal 31 MB file with coded species and no terms; ask instead |
| Hume trees 2015 (AURIN) | CC BY-NC and behind the AURIN web app |
| NSW Spatial Services "Trees 3D" | 403 Authorization Error |
| POWO (Kew) API | 403 behind a Cloudflare challenge; WCVP 16 on ChecklistBank used instead |
| Which Plant Where | All rights reserved, no derivative works; part of the site needs a login |
| PlantNET as a trait source | Non-commercial, and no storing or altering without permission |
| TRY | Data only after registration and a request; would repeat AusTraits for these species |

## 6. Open questions

1. Non-commercial licences (the NSW weed records; Hume's 2015 trees, CC BY-NC 4.0 and unreachable; SelecTree, CC BY-NC; VicFlora's images, CC BY-NC-SA): the owner's call.
2. Is a species drawn from a vegetation community honest enough to show, if labelled? It will be wrong tree by tree and right
   in proportion. The alternative is to show the community name only and keep trees unnamed.
3. Should estimated species reach the far tiles, or only the near ones where a panel can explain them?
4. The trait table: who maintains it, and does it live in `shared/` (both cities) or per city? Seventy-eight distinct species cover
   the fifty commonest in each inventory; anything taken from the City of Sydney list makes the table ShareAlike.
5. The City of Melbourne's open inventory has no heights (its unlicensed `trees_in_parks` layer has them). Vicmap's urban points do; matching each council tree to the nearest Vicmap point within
   a few metres would give it a measured height. Worth testing in the bake.
6. Victoria's EVC map is a 2005 model at 1:100,000; is it fine enough for the suburbs, or should estimated species there be
   limited to mapped native vegetation in parks?
