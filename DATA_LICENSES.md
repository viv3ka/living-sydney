# Data licenses and attribution

The MIT license covers the code in this repository. It does not cover data. Every source keeps its own terms; the full record for each
is in `registry/<id>/*.json` and summarized, for Sydney, in [DATA_SOURCES.md](registry/sydney/DATA_SOURCES.md).

## The baked city

The downloadable city tiles combine several datasets. Because they include OpenStreetMap and Overture data, **the tile package is
offered under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/)**. Keep this attribution with it.

Sydney (`tools/bake/cities/sydney.py`):

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL): streets, rail, land use, inland water, places, and
  building heights and levels where mapped. Extracts from [OpenStreetMap France](https://download.openstreetmap.fr/) and
  [BBBike](https://download.bbbike.org/osm/)
- [World Settlement Footprint Evolution](https://geoservice.dlr.de/web/datasets/wsf_evo) (© DLR, CC BY 4.0): the year each 30 m square was first built on,
  1985 to 2015, read at each building for the years slider (`tools/years/`). Recorded dates there are OpenStreetMap's (ODbL) and Wikidata's (CC0), by way of the wiki
- Trees on the years slider (`tools/years/tree_growth.py`, `bake_trees.py`): growth rates and ages fitted from the USFS Urban Tree Database (a US Government
  work) and the City of Port Phillip's trees (2022, CC BY 2.5 AU); planting years and trunks from the councils' inventories listed here; the dates of
  documented avenues from Wikipedia, each with its page in `shared/history/<id>.json`.
- [Overture Maps Foundation](https://overturemaps.org/) (ODbL): building footprints and heights, coastline
- Suburb and locality boundaries: © State of New South Wales (Spatial Services, Department of Customer Service),
  [NSW Administrative Boundaries, Suburb](https://data.nsw.gov.au/data/dataset/nsw-foundation-spatial-data-framework-administrative-boundaries-suburb),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Ground: © State of New South Wales (Spatial Services, Department of Customer Service),
  [NSW Foundation Spatial Data Framework – Elevation and Depth – Digital Elevation Model](https://data.nsw.gov.au/data/dataset/nsw-foundation-spatial-data-framework-elevation-and-depth-digital-elevation-model),
  the 5 m bare-earth model from stereo imagery, read from the public
  [NSW_5M_Elevation](https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_5M_Elevation/ImageServer) image service.
  Its data.nsw record gives the licence as Creative Commons Attribution, without a version (read 2026-12-03)
- Terrain Tiles (Mapzen, AWS Open Data): ground where the NSW model has gaps, mostly open water. In Australia they include the DEM of
  Australia derived from LiDAR 5 Metre Grid, © Commonwealth of Australia (Geoscience Australia) 2017, CC BY 4.0
- The Opera House and the Harbour Bridge are modelled by hand (`tools/bake/cities/sydney_landmarks.py`); no open 3D model of either
  exists. Only measurements are taken: positions from NSW Spatial Services imagery and OpenStreetMap, profiles from photographs,
  and the bridge pylons from J. J. C. Bradfield's pylon drawing in the
  [University of Sydney Library](https://digital.library.sydney.edu.au/nodes/view/15445). The Opera House's form is a trade mark
  of the Sydney Opera House Trust, which matters only for commercial use
- The Harbour Bridge's cycleway ramp at Milsons Point, its stairs and the station's viaduct are modelled by hand
  (`tools/bake/cities/sydney_cycle_ramp.py`): the course, piers and things at the landing from OpenStreetMap (ODbL), measures
  from Transport for NSW's published design map and fact sheet, proportions and colours read off its drawings and photographs.
  Its levels are not published; the file says how they were worked out
- The Walsh Bay wharves (Pier One, 2/3, 4/5, 6/7 and 8/9), their shore sheds and piles are modelled by hand
  (`tools/bake/cities/sydney_walsh_bay.py`), and again only measurements are taken: outlines from OpenStreetMap (ODbL), the
  aprons' edge from Overture Maps, ridges and monitors from NSW Spatial Services' orthophoto, the posts' spacing from Wikipedia,
  and the rest read off photographs on Wikimedia Commons, which are named in that file and not reproduced. No heights are
  published: they are estimates, scaled from the posts, and the file says how good each is
- Old Government House and St Patrick's Cathedral, Parramatta, are modelled by hand (`tools/bake/cities/sydney_old_government_house.py`,
  `sydney_st_patricks.py`), and again only measurements are taken: outlines from OpenStreetMap (ODbL), roofs from NSW Spatial Services'
  orthophoto, dates from Wikipedia, and the rest read off photographs on Wikimedia Commons, which are named in those files and not
  reproduced. No heights are published: they are worked out from the photographs, and the files say how good each is
- The Mint, Macquarie Street, is modelled by hand (`tools/bake/cities/sydney_mint.py`), and again only measurements are taken: outlines from
  OpenStreetMap (ODbL), roofs from NSW Spatial Services' orthophoto, ground from its elevation model, columns, openings and the 2004
  buildings from FJMT's drawings as published on ArchDaily, dates from Wikipedia, and the rest read off photographs on Wikimedia Commons
  and the architects' own. All are named in that file and none is reproduced. No heights are published: the file says how good each is
- The Brickpit Ring, Sydney Olympic Park, is modelled by hand (`tools/bake/cities/sydney_brickpit_ring.py`), and again only measurements are taken:
  the ring and its bridges from OpenStreetMap, the deck, roofs and boxes from NSW Spatial Services' imagery, the pit from the State's ground
  model, heights and colours from two photographs on Wikimedia Commons, "Homebush Bay Brick Pit.JPG" (J Bar, CC BY 3.0) and "Brickpit Ring Walk
  Bicentenial Park (401739071).jpg" (aussiegall, CC BY 2.0), and the legs' slope from the architects' published section. No photograph or
  drawing is copied.
- Luna Park in each city, its entrance, buildings and rides, is modelled by hand too (`tools/bake/cities/sydney_luna_park.py`,
  `melbourne_luna_park.py`, drawn with `rides.py`). Outlines and track lines are OpenStreetMap's, kept beside the models in
  `sydney_luna_park.json` and `melbourne_luna_park.json` (© OpenStreetMap contributors, ODbL). Otherwise only measurements are taken: from
  NSW Spatial Services' imagery and, for the spacing of Melbourne's towers, Vicmap Basemap (© State of Victoria, CC BY 4.0); the height of
  Sydney's towers from the park's Conservation Management Plan; and levels, proportions and colours from photographs on Wikimedia Commons.
  No photograph is copied, and nothing is traced from anyone's 3D model or 3D tiles. Each file lists its sources and says which figures are
  estimates
- The five faces Luna Park's gate had in Sydney before that, 1935 to 1973, are modelled by hand (`tools/bake/cities/sydney_luna_park_past.py`) from black and white photographs
  gathered in two charts, "The many faces of Luna Park Sydney" and one credited to the Daily Telegraph, and a print of the first. Only proportions are taken; no photograph is
  copied or shown
- Luna Park's gate in Sydney is drawn for 1973 to 1988 with Martin Sharp's face, and for 1973 to 1982 with his painting of an eye in the sun on its
  back (`tools/bake/cities/sydney_luna_park_past.py`, `web/static/pictures/sydney.webp`). Both are redrawn by hand from pictures of his work, not copied
  from them; the designs are Martin Sharp's (1942 to 2013) and remain in copyright, which no open licence here covers. The gate at that time is checked against
  "View of Luna Park from Dawes Point (30685305256)" (Michael Cassimaty) and "Luna Park Sydney circa 1982", both on Wikimedia Commons
- Seven of Melbourne's bridges over the Yarra (Princes, Queens, Sandridge with its Travellers, Evan Walker, Seafarers, Webb and
  Morell) are modelled by hand (`tools/bake/cities/melbourne_princes_bridge.py`, `melbourne_bridges.py`), and again only
  measurements are taken: plans from OpenStreetMap (ODbL), top heights from the City of Melbourne's 2023 building footprints
  (CC BY 4.0), published dimensions from Wikipedia, and the rest read off photographs on Wikimedia Commons, which are named in
  those files and not reproduced. The Travellers are likenesses of Nadim Karam's sculptures, not copies of their outlines.
- Melbourne's Shrine of Remembrance, Government House, Parliament House and Royal Exhibition Building, and their neighbours
  Melbourne Museum, St Patrick's Cathedral, the Princess Theatre, the Hotel Windsor and the Old Treasury, Flinders
  Street Station, the State Library, St Paul's Cathedral, Federation Square and Federation Wharf, are modelled by hand
  (`tools/bake/cities/melbourne_shrine.py`, `melbourne_government_house.py`, `melbourne_parliament.py`,
  `melbourne_exhibition.py`, `melbourne_museum.py`, `melbourne_cathedral.py`, `melbourne_spring_street.py`,
  `melbourne_station.py`, `melbourne_library.py`,
  `melbourne_st_pauls.py`, `melbourne_acdc_lane.py`, `melbourne_federation_square.py`, `melbourne_arts_centre.py`, `melbourne_forum.py`, `melbourne_regent.py`, `melbourne_princess.py`, `melbourne_her_majestys.py`, `melbourne_comedy.py`, `melbourne_athenaeum.py`, `melbourne_capitol.py`, `melbourne_palais.py`, `melbourne_chinatown_gates.py`, `melbourne_cohen_place.py`, `melbourne_little_bourke.py`, `melbourne_kmt_past.py`, `melbourne_epiphany.py`, `melbourne_chinese_museum.py`, `melbourne_trinity.py` with `trinity/`, `melbourne_flinders.py` with `flinders/`, `melbourne_polly_woodside.py`, `melbourne_south_wharf.py`, `melbourne_convention_centre.py`, `melbourne_exhibition_centre.py`, `melbourne_ngv.py`, `melbourne_princes_bridge_station.py`, `melbourne_princes_bridge_platforms.py`, `melbourne_princes_gate.py`, and those `melbourne_corners.py` names (`melbourne_manchester_unity.py`, `melbourne_gpo.py`, `melbourne_gaol.py`, `melbourne_customs_house.py`, `melbourne_town_hall.py`, `melbourne_century.py`, `melbourne_nicholas.py`, `melbourne_tandg.py`, `melbourne_bank_australasia.py`, `melbourne_national_mutual.py`, `melbourne_mail_exchange.py`, `melbourne_mitchell_house.py` and `melbourne_argus.py`)): plans and main heights from the City of Melbourne's 2023 building footprints (CC BY 4.0),
  Federation Square's floor levels, walls, outlines and roofs from its 3D Point Cloud 2018 (CC BY 4.0, `tools/dev/square_levels.py` and `square_roofs.py`), the levels of the river bank and its wall and the Arts Centre's spire, skirt and roofs and Forum Melbourne's walls, tower, minarets and roofs and the Regent Theatre's and Her Majesty's fronts, canopies and roofs from the same, paving and roof details from Vicmap Basemap's imagery (© State of Victoria, CC BY 4.0), other proportions and colours read off photographs on
  Wikimedia Commons, from which only measurements are taken
- The pictures worn by Melbourne's hand-built landmarks (`web/static/pictures/melbourne.webp`, drawn by `tools/bake/pictures.py` from the tracings beside the models in
  `tools/bake/cities/melbourne_chinatown_gate.png`, `melbourne_cohen_place.png`, `melbourne_cohen_place.json` `melbourne_little_bourke.png`, `melbourne_chinese_museum.png`, `melbourne_princess.png`, `melbourne_comedy.png` and `melbourne_epiphany.png`) are traced from photographs on Wikimedia Commons and are
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): "Chinese Arch Little Bourke St Melbourne" by Ev Brown (CC BY 2.0), "Chinatown Melbourne" by Misaochan2 (CC BY-SA 3.0),
  "Chinese Museum, Melbourne - www.joyofmuseums.com - exterior" by Joyofmuseums (CC BY-SA 4.0), "Dr. Sun Yat Sen Statue" by Debra Widdicombe (CC BY-SA 4.0), "The entrance of the Chinese Museum, Melbourne" by Azoma (CC BY-SA 4.0), "Melbourne Princess Theatre Feb 2013" by Donaldytong (CC BY-SA 3.0),
  "ComedyTheatreMelbournefresco1" by AshGreen (CC BY-SA 3.0), "Little Bourke St, Melbourne 20230219 2" by DXR (CC BY-SA 4.0),
  "Num Pon Soon Melbourne" by Kensarlance (public domain), "Chinese Mission Church" by Sgroey (CC BY-SA 4.0) and "Chinatown Melbourne CBD May 23, 2025 202505231101 IMG 0790" by ウィ貴公子 (CC BY-SA 4.0)
- Route shapes: Transport for NSW timetables (GTFS), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the
  [Open Data Hub Terms](https://opendata.transport.nsw.gov.au/data-licence); credit Transport for NSW
- Trees inside the City of Sydney (`tools/bake/cities/sydney_trees.py`; each tree's panel names the council): City of Sydney,
  [Trees](https://data.cityofsydney.nsw.gov.au/datasets/cityofsydney::trees), the council's street and park trees with their
  species, height, canopy spread and trunk, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by the layer's own
  licence field (read 5 December 2026), which credits "City of Sydney" and asks no wording of its own. The trees are changed:
  18 listed twice are dropped, names are matched to accepted names by the sources listed under Melbourne below, and the few
  heights the council gives beyond any tree's are estimated (`docs/natural-world/handoff-sydney-trees.md`). Nothing is read
  from the City's Tree Species List (CC BY-SA), its register of significant trees or its street tree master plan
- The likely species of the bake's own trees in the bush (`tools/bake/cities/sydney_bush.py`; each such tree's panel says it is
  estimated and names the map and its plant community): © NSW Department of Climate Change, Energy, the Environment and
  Water, [NSW State Vegetation Type Map (Extant)](https://datasets.seed.nsw.gov.au/dataset/nsw-state-vegetation-type-map),
  release C2.0.M2.2, and the [BioNet Vegetation Classification](https://www.environment.nsw.gov.au/topics/animals-and-plants/biodiversity/nsw-bionet/about-bionet-vegetation-classification)
  (plant community types and their species by growth form, read 5 December 2026), both
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): the map by its SEED record and BioNet by each record's
  `dcterms_rights` (read 5 December 2026); neither asks for wording of its own beyond BioNet's citation, "BioNet Vegetation
  Classification" with the date read. They are changed: the map's polygons are simplified to about 3 m and traced onto a
  grid of 1/10,000 of a degree, and each community's trees in BioNet's plots are weighted by frequency and cover, the rarest
  cut and the names matched to accepted names (`docs/natural-world/handoff-sydney-bush.md`). Each species is an estimate
  for a tree the bake placed; none is surveyed. Whether such a tree grows small, as a mangrove or in the canopy (which sets
  the band of its height) is read from BioNet's stratum records and community descriptions (read 6 December 2026, the same
  licence and citation) and from **AusTraits 8.0.0**'s observed growth forms and heights
  ([doi:10.5281/zenodo.24543275](https://doi.org/10.5281/zenodo.24543275), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)),
  with the doubtful taxa decided by hand (`tools/bake/trees/sydney-bush-strata-decided.csv`)

Melbourne (`tools/bake/cities/melbourne.py`). Its city form is credited in its About panel (`credits` in
`shared/cities/melbourne.json`): © OpenStreetMap contributors and the Overture Maps Foundation (ODbL), the City of Melbourne's
surveyed buildings and, for the years slider, its record of when each was built
([Building information](https://data.melbourne.vic.gov.au/explore/dataset/buildings-with-name-age-size-accessibility-and-bicycle-facilities/), matched to outlines; both CC BY 4.0), Vicmap's ground, river banks and suburbs (© State of Victoria, CC BY 4.0), the ground in the council's area corrected to its [3D Point Cloud 2018](https://data.melbourne.vic.gov.au/explore/dataset/city-of-melbourne-3d-point-cloud-2018/) (CC BY 4.0) over Geoscience Australia's 5 m laser model (CC BY 4.0; `tools/bake/survey_ground.py`) and Geoscience Australia's sea
floor (CC BY 4.0). Its trees (`tools/bake/cities/melbourne_trees.py`, from a rebake with them; each tree's panel names its
council) come from ten councils' open tree inventories. They are changed: trees no longer standing and trees two files both
list are dropped, names are matched to accepted names, and heights are estimated where a council gives none
(`docs/natural-world/handoff-melbourne-trees.md`). None of the councils' records asks for wording of its own, so each is
credited with its title, its licence and a link, as the licence asks:

Planned buildings (`tools/years/bake_ahead.py`, `city/y/ahead.json`): in Melbourne the City of Melbourne's
[Development Activity Monitor](https://data.melbourne.vic.gov.au/explore/dataset/development-activity-monitor/information/),
[Development Activity Model Footprints](https://data.melbourne.vic.gov.au/explore/dataset/development-activity-model-footprints/information/) and
[Property boundaries](https://data.melbourne.vic.gov.au/explore/dataset/property-boundaries/information/) (CC BY 4.0); in Sydney the wiki's plans (`~/allthethings-wiki`): the
NSW Planning Portal's [development applications](https://www.planningportal.nsw.gov.au/opendata/dataset/online-da-data-api) and
[construction certificates](https://www.planningportal.nsw.gov.au/opendata/dataset/online-pcc-data-api) (CC BY), property boundaries from NSW Spatial Services (CC BY), and heights and
outlines read off the documents each plan names. Those drawings are their architects' and no part of them is copied. The City of Sydney's Development Monitoring layer is not open and is not used.

- City of Melbourne, [Trees, with species and dimensions (Urban Forest)](https://data.melbourne.vic.gov.au/explore/dataset/trees-with-species-and-dimensions-urban-forest/information/),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- City of Casey, [City of Casey owned Trees](https://data.casey.vic.gov.au/explore/dataset/council_trees_pt_t1eam/information/),
  "CC BY 3" as the portal's metadata gives it, with no version or link (its terms page is blank)
- Brimbank City Council, [Brimbank Street Trees](https://data.gov.au/data/dataset/brimbank-street-trees) and
  [Brimbank Open Space Trees](https://data.gov.au/data/dataset/brimbank-open-space-trees) (2019),
  [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)
- Hobsons Bay City Council, [Street and Park Trees in Hobsons Bay City Council](https://data.gov.au/data/dataset/hbcc-street-and-park-trees)
  (2019), [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)
- Manningham City Council, [Manningham Street Trees](https://data.gov.au/data/dataset/manningham-streettrees) (surveys 2008
  to 2018), [CC BY 3.0 AU](https://creativecommons.org/licenses/by/3.0/au/)
- City of Port Phillip, [City of Port Phillip Trees](https://data.gov.au/data/dataset/city-of-port-phillip-trees) (2022),
  [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)
- Glen Eira City Council, [Park and Street Trees](https://data.gov.au/data/dataset/park-and-street-trees) (surveyed 2020–21),
  [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)
- City of Yarra, [City of Yarra street and park trees](https://data.gov.au/data/dataset/yarra-street-park-trees) (2019),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Wyndham City Council, [Wyndham Tree and latest inpection data](https://data.gov.au/data/dataset/wyndham-tree-and-latest-inpection-data)
  (2018), [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)
- City of Greater Geelong, [Trees](https://www.geelongdataexchange.com.au/explore/dataset/plaprodplacestreepoints_prod/information/),
  "CC BY 3" as the portal's metadata gives it, with no version or link (its terms page is blank)

What gives a tree its height or its name, where its council does not:

- Heights where a council gives none, from the nearest measured tree point within 3 m: Vicmap Vegetation – Tree Urban,
  "Copyright (c) The State of Victoria, Department of Energy, Environment and Climate Action", as its
  [DataVic record](https://discover.data.vic.gov.au/) gives it,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Only heights and crown widths are taken, for trees the councils list
- Heights from trunk diameter, for genera the councils' own measurements cannot fit: the **USFS Urban Tree Database**
  (McPherson, van Doorn and Peper 2016, [doi:10.2737/RDS-2016-0005](https://doi.org/10.2737/RDS-2016-0005)), a US
  Government work that "can be used without additional permissions or fees"
- Accepted names: the **Atlas of Living Australia**'s name matching, whose plant names are the **Australian Plant Census**'s
  (Council of Heads of Australasian Herbaria); the Atlas's [terms of use](https://www.ala.org.au/terms-of-use/) ask that data
  providers be acknowledged. For planted species the Atlas does not hold, the **GBIF Backbone Taxonomy**: GBIF Secretariat
  (2023), [doi:10.15468/39omei](https://doi.org/10.15468/39omei), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Only the names are kept, in `tools/bake/trees/names.csv`
- Common names for 43 genera that neither the Atlas nor the councils name, from GBIF's vernacular names, each row of
  `tools/bake/trees/genus-common.csv` naming its sources: the **Catalogue of Life** (Bánki et al. 2026, Catalogue of Life
  Foundation, [doi:10.48580/dgyy9](https://doi.org/10.48580/dgyy9), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/));
  the **Integrated Taxonomic Information System** (ITIS, [doi:10.5066/f7kh0kbk](https://doi.org/10.5066/f7kh0kbk)) and
  **GRIN Taxonomy** (US National Plant Germplasm System, [doi:10.15468/ao14pp](https://doi.org/10.15468/ao14pp)), both
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Only those three of GBIF's sources are read

Benches, picnic tables and tables outside cafés, restaurants and bars (`tools/bake/seats.py`), in every city: ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Where a venue is only tagged as having seats outside, the
number of its tables and their places are estimates. The people sitting at them are simulated
In the City of Melbourne the council's [Street furniture](https://data.melbourne.vic.gov.au/explore/dataset/street-furniture-including-bollards-bicycle-rails-bins-drinking-fountains-horse-/information/)
(its seats and picnic settings) and [Cafés and restaurants, with seating capacity](https://data.melbourne.vic.gov.au/explore/dataset/cafes-and-restaurants-with-seating-capacity/information/)
(seats outdoors, 2025), both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed: seats become tables of four laid
along each venue's walls, those with no room at street level are left out, and a seat's shape is judged from its description.
In the City of Sydney the council's [Seats](https://data.cityofsydney.nsw.gov.au/datasets/25fe6ed6b4644ddc8216566f82f8887b)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) stand for the mapped benches beside them; which way each faces and what it
looks like are OpenStreetMap's or an estimate

Boston, the upstream city (`tools/bake/cities/boston.py`):

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL): streets, rail, land use, inland water, places
- [Overture Maps Foundation](https://overturemaps.org/) (ODbL): building footprints outside Boston, coastline
- City of Boston Planning Department (PDDL): 3D building and bridge models, neighborhood boundaries, street lights
- City of Cambridge GIS: building heights
- USGS 3D Elevation Program (public domain): terrain, building heights and tree positions from LiDAR
- Terrain Tiles (Mapzen, AWS Open Data): terrain in the outer suburbs
- MBTA and MassDOT: route shapes, used under the MassDOT developers license

## Live feeds with conditions

| Source | Condition |
|---|---|
| adsb.lol (aircraft, on the public site) | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains information from [adsb.lol](https://adsb.lol), made available here under the Open Database License. The aircraft data this server makes from it, live and past, is a derived database offered under the same licence; `/api/license` on a running server says how to get it and what was changed, and `server/src/adapters/air/` is the code that changes it. A public server must set `AIRCRAFT_PROVIDER=adsb.lol`. |
| adsb.fi (aircraft, on private copies) | Personal, non-commercial use, with citation and link. The default provider; never mix it into data offered under the ODbL. |
| AussieGRASS (monthly pasture growth) | © The State of Queensland (Long Paddock / AussieGRASS), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by the website's footer and its [copyright statement](https://www.qld.gov.au/legal/copyright). A 2016 metadata guide still says "for single use only from requesting groups"; we read that as left over from supply on request, which Queensland has not confirmed (the reasoning is in the registry record). Only modelled figures are used, not the Bureau of Meteorology's observations beneath them. The daily FTP grids are offered "on application" and are not used. |
| Open-Meteo (weather model) | CC BY 4.0, free tier is non-commercial |
| Transport for NSW (trains, metro, light rail, buses, ferries, alerts; route shapes in the Sydney city package) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [Open Data Hub Terms](https://opendata.transport.nsw.gov.au/data-licence); credit Transport for NSW. Needs a free key (`TFNSW_API_KEY`), which allows 5 requests a second and 60,000 a day. |
| MBTA | MassDOT developers license; no use of MBTA marks or implied endorsement |
| Open Waters AIS (ships) | Free for personal use; commercial use by arrangement. Credit Open Waters AIS (openwaters.io/ais) and, for partner data, AISHub (aishub.net). Volunteer-receiver data is CC0 and the aggregate ODbL. Not for navigation. |
| Wikidata, Wikipedia and Wikimedia Commons (a ship's More info) | Wikidata is CC0. Wikipedia's opening sentences are CC BY-SA 4.0, shown with a link to the article and the licence. Each Commons photo keeps its own free licence; its author and licence are in the caption, linked to the file page. Wikimedia asks automated clients for an informative User-Agent (`USER_AGENT`). |
| iNaturalist | Observations carry their observers' licenses; only facts and links are shown |
| Venue coordinates | Partly from OpenStreetMap (ODbL) |

## Derived data kept in this repository

- `shared/sea-normals/sydney.json`: sea-temperature normals computed from BRAN2020, the CSIRO Bluelink ocean reanalysis, under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit CSIRO Bluelink, as the About panel does. Rebuild it
  with `npx tsx tools/sea-normals.ts`.
- `shared/nature/calendar/<city>.json`: how many eBird records each bird has in each week of the year, 2006 to 2025, inside
  the city's bounds, counted by the **Atlas of Living Australia** from **eBird Australia** (Cornell Lab of Ornithology, Atlas
  resource dr2009, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)). Counts only; no records, places or
  observers are kept. Credit eBird and the Atlas, as the drawer and the About panel do. Rebuild it with
  `tools/nature/calendar/build.py`.
- `shared/nature/birdsong/clips/*.m4a`: recordings of birds by contributors to **iNaturalist**, each under the licence its
  recordist gave it, CC0 1.0, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `songs.json` beside them names each clip's recordist,
  licence and observation, and the "Birds this week" panel shows them. Changed from the originals: cut to eight seconds or
  less, background turned down, levelled. A clip made from a CC BY-SA recording is CC BY-SA 4.0 itself. NC and ND recordings
  are never taken. Rebuild with `tools/nature/birdsong/build.py`.
- `shared/nature/trees.json`: the tree trait table (form, leaf fall, flowering, autumn colour, height, bark and foliage for
  153 species and 81 genera), built by `tools/nature/trees/` (`fetch.py`, then `photos.py`, then `build.py`). Every filled
  cell names its source and the place in it in the row's `src`; credit those sources with the table:
  - **AusTraits 8.0.0** (Wenk, Falster, Gallagher et al. 2026), [doi:10.5281/zenodo.24543275](https://doi.org/10.5281/zenodo.24543275),
    [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each cell drawn from it cites the AusTraits `dataset_id`s
    it rests on; those datasets are their contributors' and are credited through AusTraits.
  - **Flora of Australia online** (Australian Biological Resources Study, through the Atlas of Living Australia's Profiles),
    CC BY: passages quoted from species, genus and family descriptions.
  - **VicFlora** (Royal Botanic Gardens Victoria), text only, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
    VicFlora's images are licensed non-commercially and are not used.
  - **iNaturalist**: observation counts by month from the public histogram API, under iNaturalist's terms. Counts only; no
    records, photographs or observers' details are kept.
  - **Wikidata** (CC0) for foliage type and common names; the **USFS Urban Tree Database** (McPherson, van Doorn
    and Peper 2016, [doi:10.2737/RDS-2016-0005](https://doi.org/10.2737/RDS-2016-0005)), a US Government work, for tree type.
  - Measured heights and common names from the **City of Sydney** and **City of Melbourne** tree inventories (CC BY 4.0) and
    the **City of Port Phillip** trees (2022, [CC BY 2.5 AU](https://creativecommons.org/licenses/by/2.5/au/)).
  - Which species are planted, and how many trees of each, to choose the rows and to weigh a genus's species: the City of
    Sydney's inventory and Melbourne's ten council inventories as `docs/natural-world/melbourne-tree-taxa.csv` counts them
    (City of Melbourne, Casey, Brimbank, Hobsons Bay, Manningham, Port Phillip, Glen Eira, Yarra, Wyndham and Greater
    Geelong, each under CC BY 2.5 AU, 3.0 or 4.0 as `registry/melbourne/trees.json` records). Their names are the Atlas of
    Living Australia's, matched in `tools/bake/trees/names.csv`. Only counts are taken.
  - Names checked against the **Australian Plant Census** (through the ALA's name matching) and the **World Checklist of
    Vascular Plants** (Royal Botanic Gardens, Kew, on ChecklistBank), both CC BY.
  - Autumn colours, a flower colour that no text gives, how much of a crown its blossom covers, and the colour of a
    crown's foliage in daylight, measured from **Wikimedia Commons photographs**, each CC0, public domain, CC BY or
    CC BY-SA by its own file page; each cell measured so names its photographs, their licences and authors, and only the
    measurement is kept. Since 6 December 2026, when Viveka allowed ShareAlike photographs, the foliage colours are
    derived in part from CC BY-SA photographs: directly where a row is measured, and through the measured palettes and
    the genus rows' middles elsewhere. So the `foliage` values and their `src` are shared under
    [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with the attributions `src.foliage` gives; the
    other columns keep their sources' terms, except as the next item says.
  - Crown form and leaf fall from the **City of Sydney Tree Species List** (City of Sydney,
    [ArcGIS item 2aad56707de6411baa30819cc3128455](https://www.arcgis.com/home/item.html?id=2aad56707de6411baa30819cc3128455),
    [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), used since Viveka allowed any CC BY-SA source on
    6 December 2026: its `F_Shape` gives a row's `form` where the floras give none, and its `Dormancy` votes on `evergreen`
    where the other sources leave it open. Each cell that rests on it, and each `bare`, `autumn` or genus cell that rests on
    such a cell, names the list and its licence in its `src`; those cells are shared under CC BY-SA 4.0. Its other columns
    are not used.
  Nothing in it comes from SelecTree, PlantNET, Which Plant Where, GIFT or VicFlora's images. Rebuild it as
  `tools/nature/trees/build.py` describes.
- `shared/movement/<city>/visitors.json`: the places visitors go and how many go to each a year, for the walking model,
  built by `tools/movement/visitors.py`. The places are **OpenStreetMap**'s ([ODbL 1.0](https://www.openstreetmap.org/copyright)).
  The counts are **Wikidata**'s visitors per year ([P1174](https://www.wikidata.org/wiki/Property:P1174), CC0), and in
  Sydney the State's onsite visits to its cultural institutions (**Data.NSW**, "Annual Visitation (DCITHS Cultural
  Institutions)", Creative Commons Attribution as the dataset page states it, no version given; attribute NSW Government).
  Each place names the source of its count in `src`.

## Feeds whose terms are not stated or are unclear

Included because they are openly published and this is a small non-commercial experiment. Any can be switched off with
`DISABLE_ADAPTERS`, and we will remove one on request from its publisher (`WITHDRAW_SOURCES`, which also stops its stored data being served).

- **IODA** (Georgia Tech): no data license found
- **tramTRACKER** (Yarra Trams), the data behind its website, for the trams missing from Transport Victoria's open feed: no terms
  found there; the terms of Yarra Trams' main website forbid redistribution without consent. Not affiliated with or endorsed by
  Yarra Trams. `WITHDRAW_SOURCES=tramtracker-web` stops its use and withholds what is stored of it
- **WHOI Robots4Whales**, **MWRA CSO and reservoir pages**: public pages with no stated data terms
- **Passio GO** shuttle feeds: listed publicly on Transitland, no terms found
- **TransitMatters** slow zones, **atis.info** (Logan ATIS), **Bluebikes** GBFS: public feeds, data terms not stated or not read
- **data.boston.gov**: robots.txt asks crawlers to skip `/api/`; the documented open-data API is polled every 3 to 12 hours

## Not used

Sources whose terms or access controls rule this use out are recorded as `restricted` in the registry and are not contacted. Adapters for
Amtrak, MLB and NHL exist but stay off until an operator confirms permission.

Living Boston is an independent experiment, not affiliated with or endorsed by the MBTA, the City of Boston or any data provider.
Names and marks belong to their owners.
