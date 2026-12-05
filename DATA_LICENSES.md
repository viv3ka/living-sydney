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
- Luna Park's entrance in each city (the face, its towers, Sydney's Ferris wheel, Melbourne's Scenic Railway) is modelled by hand
  too (`tools/bake/cities/sydney_landmarks.py`, `melbourne_landmarks.py`), and again only measurements are taken: positions from
  OpenStreetMap and the two states' orthophotos (NSW Spatial Services; Vicmap Basemap, © State of Victoria, CC BY 4.0), heights
  from the park's Conservation Management Plan in Sydney, and proportions and colours read off photographs on Wikimedia Commons.
  Nothing is traced from anyone's 3D model or 3D tiles. Each file lists its sources and says which figures are estimates
- Route shapes: Transport for NSW timetables (GTFS), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the
  [Open Data Hub Terms](https://opendata.transport.nsw.gov.au/data-licence); credit Transport for NSW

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
| adsb.fi (aircraft) | Personal, non-commercial use, with citation and link. `AIRCRAFT_PROVIDER=adsb.lol` switches to ODbL data. |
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
- `shared/nature/trees.json`: the tree trait table (form, leaf fall, flowering, autumn colour, height, bark and foliage for
  100 species and 68 genera), built by `tools/nature/trees/` (`fetch.py`, then `photos.py`, then `build.py`). Every filled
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
  - Autumn colours, a flower colour that no text gives, and how much of a crown its blossom covers, measured from
    **Wikimedia Commons photographs**, each CC0, public domain or CC BY by its own file page; each cell measured so names
    its photographs, their licences and authors, and only the measurement is kept.
  Nothing in it comes from SelecTree, PlantNET, Which Plant Where, GIFT, VicFlora's images or the City of Sydney's Tree
  Species List. Rebuild it as `tools/nature/trees/build.py` describes.

## Feeds whose terms are not stated or are unclear

Included because they are openly published and this is a small non-commercial experiment. Any can be switched off with
`DISABLE_ADAPTERS`, and we will remove one on request from its publisher.

- **IODA** (Georgia Tech): no data license found
- **WHOI Robots4Whales**, **MWRA CSO and reservoir pages**: public pages with no stated data terms
- **Passio GO** shuttle feeds: listed publicly on Transitland, no terms found
- **TransitMatters** slow zones, **atis.info** (Logan ATIS), **Bluebikes** GBFS: public feeds, data terms not stated or not read
- **data.boston.gov**: robots.txt asks crawlers to skip `/api/`; the documented open-data API is polled every 3 to 12 hours

## Not used

Sources whose terms or access controls rule this use out are recorded as `restricted` in the registry and are not contacted. Adapters for
Amtrak, MLB and NHL exist but stay off until an operator confirms permission.

Living Boston is an independent experiment, not affiliated with or endorsed by the MBTA, the City of Boston or any data provider.
Names and marks belong to their owners.
