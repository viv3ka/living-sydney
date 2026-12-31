# Hand-over: Melbourne's bake (workstream C)

Written on 4 December 2026 at the end of workstream C of `docs/MELBOURNE_PLAN.md`, on branch `claude/melbourne-bake-6e084c`
(not pushed). `CITY=melbourne npm run bake` now bakes Melbourne from nothing, and the city renders.

## What was built

- **`tools/bake/cities/melbourne.py`**: Melbourne's inputs and rules. OpenStreetMap's Victoria extract clipped to the bounds;
  Overture's buildings, parts and water; Vicmap's localities (412) as suburbs; the ground from Vicmap's 10 m bare-earth DEM
  over AusBathyTopo; the City of Melbourne's 2023 footprints as models; styles by suburb, a list of landmarks and their
  materials, the tidal waters, and the decks of the two high bridges.
- **`tools/bake/cities/melbourne_com.py`**: the council's footprints as models. The council surveyed every structure in its
  area in May 2023 as a stack of tiers, each with its lowest and highest elevation in metres AHD, the ground model's datum.
  Each tier becomes a prism from one to the other, a gable, hip or pyramid tier gets its roof, and a structure takes its name
  and the class its style follows from the Overture outline it overlaps most. The Arts Centre spire, one thin tier from 52 m
  to 159.5 m, is drawn as a cone. Bridges, jetties, platforms, tram stops, ramps and tunnels are left to OpenStreetMap.
- **`tools/bake/cities/melbourne_bridges.py`**, with `melbourne_princes_bridge.py` and `bridge_parts.py`: seven bridges over the
  Yarra. Their decks follow the models (`deck_level`, `carried`), and the roads that lead to them are raised to meet them
  (`approaches`), because the ground as drawn, 31 m between points, dips behind each abutment. Spencer Street, Kings, Charles
  Grimes, Swan Street and Hoddle bridges are still the bake's own.
- **`tools/bake/cities/melbourne_landmarks.py`**: the West Gate and Bolte bridges. Their deck profiles become `DECKS` (a chain
  of 180 small circles along each carriageway), and the parts no footprint holds are modelled by hand: the West Gate's two
  102 m pylons with five backstays and seven forestays each, and the Bolte's two free-standing 140 m towers. The figures are
  published ones, cited in the file: the West Gate's deck at 61 m over its 336 m main span (58 m clearance and a 4 m girder;
  the council's footprint tops out at 61.5 m), falling to 50 m at the ends of the steel girder; the Bolte's at 33 m mid-river
  (about 25 m clearance; the council's top is 34.5 m).
- **`tools/bake/lerc1.py`**: a decoder for Esri's LERC1 tiles, the only form in which Vicmap's DEM is served without a key.
  A port of the LERC1 part of Esri's `LercDecode.js`, checked against the survey's values (Eureka Tower's base 1.75 m,
  Flinders Street 5.20 m, Parliament 36.4 m).
- **`shared/cities/melbourne.json`**, my keys only: `opening`, 20 `views`, 11 `waters`, `form` and `buildingCredits`.
  `bounds` is unchanged. `form` sits after `credits`, not after `nemRegion`, so that it does not meet E's `fireDistrict` or
  F's `searchHint` in a merge.
- **`registry/melbourne/city.json`**: seven sources marked `baked`, each with what the bake found: the OSM extract, Overture's
  buildings and water, the Vicmap DEM, AusBathyTopo, the localities, and the council's footprints. Terrarium stays
  `rejected` as a ground source, with a note on what the shared fill still takes from it.

### Shared bake code, changed only where Melbourne needed it

- `tools/bake/rasters.py` reads an optional `GROUND_RANGE` from the city's rules, default `(-15, 300)` as before. Melbourne
  sets `(-15, 1000)`: under the old fixed limit of 300 m the Dandenong Ranges, which reach 633 m, would have been dropped
  and refilled from Terrarium.
- `tools/bake/bake.py` gains an optional `TIDAL_JOINED`. OpenStreetMap maps the tidal reaches of the Yarra and Maribyrnong as
  unnamed `water=river` sections, of which only the mouth touches the coastline. With the flag set, low water (shore under
  2.2 m) that touches water already found tidal is tidal too, section by section; water the city calls fresh stops it.
  Off unless a city sets it; only Melbourne does.
- `tools/bake/cities/__init__.py` documents both settings.

Sydney is unaffected. `rasters.py` from this branch, run with `CITY` unset on the main checkout's ground tiles (read only,
output to a scratch folder), gives a `dtm10.npy` identical value for value with the main checkout's own. No city but
Melbourne sets either new setting, and Sydney's tests pass against its baked city cloned from the main checkout.

## What the bake found

### Heights: the council's survey over Overture in the centre

Inside the City of Melbourne the council's tiers are better than anything Overture has. Overture holds 19,732 buildings
there, nearly all from OpenStreetMap (19,691; 41 Microsoft), but only 3,479 carry a height and 942 more only a floor count.
Of the council's 1,336 structures over 20 m, 908 have an Overture height, and they differ from the council's by a median 8 m.
Among the 30 tallest the median difference is 1.2 m, but the misses are large: the Rialto is 20 m in Overture and 249 m
surveyed; 120 Collins (266 m) and 101 Collins (260 m) count their masts; Aspire, Melbourne Grand and one unnamed tower have
no height. The council's tiers also give each tower its setbacks, the MCG its bowl and Flinders Street Station its form,
which a single Overture height cannot. So inside the council's area its 19,362 structures (40,979 tiers) are the buildings,
and Overture's outlines beneath them are hidden. Elsewhere Overture's 1,575,606 footprints are the buildings, as in Sydney.

### The ground

Vicmap's DEM is bare earth (the survey found no tower in it), and it covers all but 0.009% of the box's land at 10 m. The
gaps are slivers at the shore, filled from the nearest ground. Vicmap has no data on water; AusBathyTopo (250 m) fills that
down to -15 m and Terrarium below. That matters little, because `bake.py` draws the ground under water from the nearest
shore. Heights read back from the baked `height.bin.gz` (31.25 m cells):

| Place | Baked ground | Known |
|---|---|---|
| Flinders Street Station | 4.9 m | Vicmap tile 5.2 m |
| Eureka Tower's base | 1.8 m | Vicmap tile 1.75 m |
| Parliament House | 35.7 m | Vicmap tile 36.4 m |
| Melbourne Airport, runway 16 end | 131.7 m | aerodrome elevation 132 m |
| Mount Dandenong | 619.3 m (the grid's highest cell 620.8 m) | 633 m summit |

Mount Dandenong comes out 13 m low because the 31.25 m grid is smoothed; the 10 m ground before smoothing reaches 621.6 m.

### Water

Both sources bring Port Phillip through as sea: OpenStreetMap's coastline runs round the bay, so Overture gives it as
subtype `ocean`, and again as a named physical bay. The rivers are the problem. The coastline closes across the Yarra's mouth,
and the lower Yarra and Maribyrnong arrive as unnamed river sections, which would have been drawn as fresh water standing at
their banks' height. `TIDAL` in `cities/melbourne.py` names the waters the tide reaches (Port Phillip, Hobsons Bay, the Yarra
and Maribyrnong, Victoria Harbour, the Swanson, Appleton, Webb, Dukes and Alfred Graving docks, Burnley Harbour, the Moonee
Ponds, Stony, Kororoit, Mordialloc and Kananook creeks, the Werribee and Patterson rivers and Patterson Lakes), and
`TIDAL_JOINED` carries the tide up the unnamed sections. The full bake took 47 inland polygons as sea: 25 that touch it or
are named, and 22 joined to those. `fresh()` keeps lakes, reservoirs, wetlands, ponds, basins, billabongs and dams out.

### Landmarks

None of the city's buildings needs a hand-built model: the council's tiers already give the MCG, Flinders Street Station, the
Shrine, Eureka Tower, Australia 108 and the Royal Exhibition Building their shapes. Only the bridges' towers and the Arts
Centre spire are built by hand, and they are small. Left for later, and not needed for a city that renders: a wheel for the
Melbourne Star (now an Overture structure in white), Southern Cross Station's wave roof, and the Webb Bridge.

**Since then:** seen close to, the council's tiers are plain blocks, so the classical landmarks are being modelled by hand as
Sydney's are, each in its own file from the parts in `cities/classical.py` (columns, pediments, balustrades, framed windows).
So far: the Shrine of Remembrance (`melbourne_shrine.py`), Government House (`melbourne_government_house.py`), Parliament
House (`melbourne_parliament.py`) and the Royal Exhibition Building (`melbourne_exhibition.py`). The buildings that fill the views of
them follow: Melbourne Museum (`melbourne_museum.py`), St Patrick's Cathedral (`melbourne_cathedral.py`), and the Princess Theatre,
the Hotel Windsor and the Old Treasury (`melbourne_spring_street.py`). Then Flinders Street Station (`melbourne_station.py`), with its
platform roofs on posts so that trains show beneath them, and the State Library (`melbourne_library.py`). Across the road from the station, St Paul's Cathedral
(`melbourne_st_pauls.py`) and Federation Square (`melbourne_federation_square.py`), which carries its own deck: the ground model has
the railway's level there, 4 to 9 m, and the square's floor climbs from 10 m by Swanston Street to 16 m, with a
wall 5 m high where its terrace ends above a sunken court. Its heights are the council's 2018 point cloud, read by
`tools/dev/square_levels.py` into `cities/melbourne_federation_square_levels.json`. The bake's ground has a node every 31 m and cannot follow
that, so the city's `RAISED` gives both what the ground is lifted to, hidden under the deck, and the floor itself, which paths, people,
trees and lamps stand on. The council's 2023 survey still has the shed the Metro
Tunnel's builders worked under at the square's corner (814434); the square replaces it with Town Hall station's entrance, whose shape is
an estimate. A paint's colour is taken as linear light, so one read off a photograph must be made linear first or it comes out
pale: `Paint(seen=1.4)` in `cities/painted.py` does it for
a whole model, and the landmarks before the station use that; the station and the two after it give their colours already made linear.
`HAND_BUILT` in `melbourne_com.py` lists the council structures they replace; add to it with every new model.
The same deck carries Russell Street and a terrace that runs east over the railway to about 250 m from the square; the terrain model has
only the tracks below, so the model draws the street there and leaves the tracks at their own level. `tools/dev/square_roofs.py` reads the
buildings' outlines and the flat facets of their roofs out of the same survey, into `cities/melbourne_federation_square_roofs.json`. A `RAISED` entry
whose floor is None only lifts nodes of the ground that lie under the survey.

South of the square the river bank has two levels, and `melbourne_federation_wharf.py` draws both: Princes Walk at 10 to 5 m, and under its
wall of vaults the wharf at 4 to 1 m. The ground model cannot hold a step like that, so the city names the lower one in `CUT`: the bake takes
that ground, and the path ribbons on it, out of the near tiles (the far ones keep them), and `RAISED` gives the level people stand on. Pieces of kind
'Ground' do not keep trees off, as a building's do. The oval building in the garden was mapped in 2026 and is in neither the 2018 survey nor the
aerial, so its height and look are a guess.

## What was verified, and how

- **The bake.** From an empty city cache (the 272 MB Victoria extract was already in the shared `.geo/dl`), the first run
  fetched every input and then failed in `fill_dtm.py`, when Terrarium's server reset a connection. That step fetches with
  12 threads and no retry, and it is shared code, so I left it alone. The second run carried on from the cached inputs.
  Altogether: **373 s** (209 s and 164 s), **peak memory 5.44 GB** in one process (`/usr/bin/time -l`, maximum resident
  set), output **320 MB** in 14,004 files (3,580 ground tiles, 3,406 building tiles), caches 1.1 GB in `.geo/melbourne`.
  Counts: 19,362 council structures and 1,575,606 Overture footprints, 412 suburbs, 537,667 road pieces, 5,021 rail lines,
  108,322 land-use areas, 6,176 bridges. No errors in the bake's own log. After a last fix to the rule for fresh water (whole words, so that Moonee Ponds
  Creek is not a pond), the bake ran again on the cached inputs in 131 s. A box bake of the centre
  (`BAKE_BOX="-37.86,144.88,-37.79,144.99"`) takes 92 s.
- **Rendering.** `CITY=melbourne npm run build`, then the server on port 8820 for a few minutes, stopped afterwards. The app's
  browser pane needed approval in the Claude app and nobody was at the computer, so the screenshots came from headless
  Chromium: Playwright's cached Chrome for Testing 1228 through `executablePath`, with the camera moved by
  `window.lb.e.rig.snap` and 10–12 s allowed for tiles. No console errors. What the screenshots show:
  - **Centre (the opening view, looking north-west over Southbank):** the CBD grid of towers, Eureka Tower and Australia 108
    rising out of Southbank, the Arts Centre's white spire, the Yarra curving past Birrarung Marr to the tennis centre, and
    Marvel Stadium and Docklands at the left edge. The labels for suburbs, places and the Yarra River are in place.
  - **Bay shore (St Kilda):** the beach, the pier and its kiosk running out into the bay, Luna Park, Catani Gardens and the
    Esplanade's streets, the sea to the shore.
  - **West Gate Bridge:** the deck rising over the Yarra between the two pylons and their stays, Scienceworks and
    Spotswood's tanks on the west bank, Westgate Park on the east.
  - **The airport:** both runways, the taxiways, the terminals in a row, the car parks and the freeway to the
    terminals.
  - **The ranges:** from the south-west, the forested Dandenongs rising behind Boronia and Ferntree Gully, with Olinda,
    Sassafras and Kallista on them; from above Mount Dandenong, the ridge falling west to the plain.
  - Also checked: the Bolte Bridge (two towers in mid-river, the CityLink deck between), the MCG (its bowl, Rod Laver, Margaret
    Court and John Cain arenas), Docklands, Flinders Street, the Botanic Gardens and the Shrine, Carlton, Albert Park Lake,
    Brighton, Williamstown, the port and Box Hill. Every view in the definition except Greater Melbourne was looked at.
    Greater Melbourne showed mostly cloud: on a cloudy day the page draws cloud between the camera and the ground.
- **Tests.** `npm run typecheck` passes. `npm test` passes, 107 of 107, with Sydney's city cloned from the main checkout
  (`cp -Rpc /Users/viveka/living-sydney/web/public/city web/public/sydney/city`), so Sydney's baked-city tests ran.
  `CITY=melbourne npm test`: 72 passed, 35 skipped (Sydney's own), including the baked-city checks that every listed tile
  exists and decodes inside its bounds.

## Not done, or not right yet

- **Flecks at the quays.** Close to low quays (Docklands, South Wharf, the river at Southbank) the water shows small black
  specks, white from a distance, along the edge. They are the water's reflection: with `window.lb.e.post.reflOn = false` they
  vanish. Sydney's quays at the same distance show none. Melbourne's water stands at 0 m, having no tide yet, and its quay
  ground at about 1.2–2 m; the reflection pass then draws something black near the edge. The fix belongs to the renderer
  (`web/src/engine/`), not the bake, so I did not attempt it. F's tide will move the water surface: look again after
  integration.
- **The southern and eastern edges.** Frankston is 2 km inside the southern bound (-38.16) and fades into the edge of the
  baked area, so it has no view. Moving the south bound to about -38.20, and rebaking, would bring it in. Mount Dandenong is
  4 km inside the eastern bound, so a view looking east from the city sees the end of the box beyond the ranges.
- **Route lines.** None in this bake. `TRANSIT_SHAPES` in `cities/melbourne.py` turns itself on when the definition names
  Melbourne's network (`"transit": "Transport Victoria"`, which D's branch adds along with Melbourne's path in `_shapes.ts`).
  So with D's branch merged, the next bake fetches PTV's timetable and draws the routes, with no change here; D's tram routes
  are typed `lightrail`, which `shapes.py` already reads. On this branch alone the flag stays off, because `_shapes.ts` would
  otherwise fetch Boston's routes. No `gtfs.zip` goes in `MISC`: PTV's is a zip of zips.
- **Credits.** `credits` is not my key, but the city form now rests on Vicmap (State of Victoria), the City of Melbourne and
  Geoscience Australia (all CC BY 4.0) besides OpenStreetMap and Overture. Integration should add them, as Sydney's begin
  "City form: © OpenStreetMap contributors, Overture Maps Foundation".
- **Age.** The council's survey is from May 2023; towers finished since are missing or short. The council's development
  activity model lists them.
- **Unused sources.** Vicmap's urban trees, the council's trees and feature lighting (`LIGHTS = None`), and the council's 2018
  surface model and point cloud.
- **Melbourne's own baked-city tests.** Sydney has tests of its city centre's buildings, its ground and its suburb names;
  Melbourne has none yet. Its heights at Flinders Street and Parliament, Australia 108's 316.5 m and the McKinnon spelling
  would make good ones.

## How integration reproduces the bake

```bash
CITY=melbourne npm run bake
```

On a checkout with this branch merged, from nothing, this downloads: the Victoria extract (272 MB, into the shared
`.geo/dl`), Overture's buildings, parts and water for the bounds (DuckDB over S3), 1,480 Vicmap tiles (47 MB), one
AusBathyTopo coverage (361 KB), the 412 localities, the council's footprints (28 MB) and Terrarium's tiles. On this Mac it
took about six minutes and 5.4 GB at the most, plus the extract's download. A failed fetch can simply be run again: every
input is cached in `.geo/melbourne`, and the bake carries on from what it has. With D's branch merged, the same
command adds the route lines. To save the downloads, the caches in this worktree's
`.geo/melbourne` may be cloned (`cp -Rpc`); `.geo/melbourne.first` beside them is an older copy and can be deleted.
Packing and pinning the city (`deploy/cities/melbourne.env`) is integration's.
