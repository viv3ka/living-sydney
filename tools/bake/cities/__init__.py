"""Per-city bake settings. CITY picks tools/bake/cities/<id>.py (sydney when unset); tools/bake/rules.py loads it as `C`.

A city module names its inputs and the rules that read them. Every input beyond OpenStreetMap, Overture and the Terrarium
terrain is optional: a city without an official 3D model, LiDAR heights or transit shapes leaves them out and bakes without.

  OSM             [(url, (south, west, north, east) or None), ...]: extracts, smallest first; the first that covers the
                  bounds is used (None covers everything). OSM_CLIP: clip it to the bounds with osmium-tool first.
  MISC            {file: url}: plain downloads into .geo/<id>/misc.
  fetch_hoods     optional fn(path, (south, west, north, east)): writes hoods.geojson when no URL in MISC gives it.
  hood_name       fn(properties) -> neighbourhood name.
  I3S             True if the city has an official I3S 3D model (fetch_i3s.py and i3s_split.py read it).
  MODELS          optional fn() -> [(name, kind, vertices, faces, style, tint)]: hand-built meshes of landmarks no open
                  model covers, vertices in the local frame. The bake treats them as part of the official model. A painted
                  piece (tint 15 to 21, or 23) adds its own colour as a seventh item, (red, green, blue): cities/painted.py.
  HAG             LiDAR height-above-ground source, or None: a USGS 3DEP name for fetch_hag.py, or 'laz' for classified point
                  clouds placed by hand in .geo/<id>/lidar (an ELVIS order), which lidar_hag.py turns into rasters. With
                  'laz' and no tiles there the city bakes as it would with None.
  HAG_TOP         optional metres above ground beyond which a LiDAR height is taken for no data. Default 260.
  LIDAR_FIRST     optional True: a building's LiDAR height wins over its tagged one (for machine-learned tags).
  fetch_dtm       optional fn(dir, (south, west, north, east)): writes bare-earth ground GeoTIFFs named *dtm*.tif into dir,
                  for a city whose LiDAR source gives no ground. Without any, the ground is Terrarium, a surface model in places.
  GROUND_RANGE    optional (lowest, highest) ground in metres that rasters.py keeps; outside it a value is taken for no data
                  and filled from Terrarium. Default (-15, 300).
  TRANSIT_SHAPES  True if server/src/adapters/transit/_shapes.ts and .geo/<id>/misc/gtfs.zip give route shapes.
  TUNNELS         optional {type of line: [(place, lat, lon, 'below' or 'level', metres, metres each side)]}: published depths of
                  its stations and tunnels, which tunnels.py lays its rails by. Without them a tunnel is 12 m down, and a
                  metro's or subway's no higher than 3 m above the sea.
  HEIGHT_POLYS    (file, property) of polygons whose property is a building's top above ground, or None.
  LIGHTS          (file, lon column, lat column) of street lights, or None.
  style           fn(hood, height, area, class, subtype, rnd) -> one of bake.py's STY names.
  LANDMARKS       [(regex, style, tint)]: named buildings that get the material they are known for.
  PITCHED         styles whose small houses get a pitched roof; HIP: share of those roofs that are hipped.
  default_height  fn(area) -> height in metres of a building nothing else gives a height for.
  fresh           fn(name) -> True for water that is never tidal. WATER_LEVELS: {name: level} for held water.
  fetch_banks     optional fn(path, (south, west, north, east)): writes a survey's river outlines, as polygons in GeoJSON, to path.
                  A river's bank follows them where they lie within banks.REACH of OpenStreetMap's (banks.py).
  tidal           optional fn(name, OSM tidal tag) -> True for inland water that is really the sea (a harbour inside the coastline).
  TIDAL_JOINED    optional True: low inland water (shore under 2.2 m) joined to water already found tidal is tidal too, section
                  by section, for rivers whose tidal reaches OpenStreetMap maps unnamed. Water fresh() names stops it.
  DECKS           optional [(lat, lon, radius m, deck height m)]: high bridges, for a city without LiDAR deck heights.
                  Inside a circle every road and rail bridge is raised toward that height, and a path bridge only if it
                  comes within 40 m of one of them: a walkway on the deck, not a gangway at the crossing's foot.
  deck_level      optional fn(OpenStreetMap way id or None for a railway, class, points, heights, ground) -> heights or None: a
                  bridge deck whose height is known better than the bake can guess it. None leaves the deck as it was.
  carried         optional fn(points) -> not None where a line runs along the deck of a bridge that MODELS builds: the bake lays
                  the road and footways there, with no parapets, girders or posts of its own.
  approaches      optional fn() -> [(polygon, fn(points) whether a line there is on it, fn(x, n, ground) -> heights)]: ground past
                  such a bridge's ends where its road stands higher than the ground as drawn (paths.py asks it too).
  RAISED          optional [(polygon, level, floor)]: decks people walk on that the ground model looks beneath (a square over a railway).
                  The polygon is in the local frame, and level(x, n) gives heights for arrays; the bake lifts the nodes of its
                  ground inside to that level where they are lower. Those nodes are 31 m apart, so level keeps under the
                  deck all round each; floor(x, n) is the deck's own height, where paths, walkers, trees and lamps stand.
                  A floor of None only lifts the ground, where the terrain model lies under a better survey.
  PITS            optional [([(lon, lat), ...], water level or None)]: ground that lies below the sea's level (a quarry). All other land is
                  kept 1.15 m above it, since the app draws the sea under the whole city and leaves it out only where the ground is
                  lower than that (web/src/engine/water.ts). The level is that of any lake there over half a hectare.
  CUT             optional [polygon]: ground taken out of the near tiles, in the local frame, because a model in MODELS draws it at
                  its own level (a wharf under a retaining wall). Give the same polygon a floor in RAISED, so people stand on it.
                  A model's pieces of kind 'Ground' are such surfaces: trees may stand on them, as they may not on a building.
  SEATS           optional [(x, n, height, bearing, trade)]: tables with a bench each side that a model in MODELS draws, for people to sit at
                  (seats.py): the bearing is the table's long way, and the trade one of seats.py's TRADES.
  SEATED          optional names of the venues those tables are, as a council's census has them, for which no more are laid
  NOT_THERE       optional [(lat, lon)]: a point inside each building outline that is false (machine-drawn, with nothing standing
                  there in the city's own survey and aerials). The bake builds no Overture outline that holds one.
  CLEAR           optional fn() -> [polygon in the local frame]: open ground a hand-built model stands on, where the bake
                  plants none of its own trees (the city's own surveyed trees are kept). A city without it bakes as before.
  HAND_DRAWN      optional {way id}: decks a model in MODELS draws. The bake lays none for them, and keeps trees off them.
  PAINTED_WAYS    optional {way id: [(width, pattern, metres to its left)]}: lines painted along a path, in junctions.py's
                  patterns (a cycle path's centre line, a bicycle crossing).
  OVER_ROAD       optional {way id}: paths laid over the edge of a road that is drawn wider than it is.
  TREE_SOURCES    optional [{id, name, asof, licence, kind, community}]: where the city's own trees come from; `id` is the
                  registry's. A tree panel reads `name` in a sentence ("From the City of Melbourne's tree inventory, as of
                  2025"; "Probably a yellow box, estimated from the State Vegetation Type Map; not surveyed"), and puts "the"
                  before a name that begins City, Shire, Town, Municipality, Borough, State, National, Victorian or NSW, or ends
                  "map". Up to 1,023. `kind` is "inventory" (left out, the default: trees surveyed where they stand), "aerial"
                  (crowns found from the air, each with a place, height and crown but no species; `asof` is when it was flown:
                  "Mapped from the air in 2018") or "map" (a vegetation map, which gives no tree but the species likely in a
                  place: TREE_POOLS, below; `community` names the plant community it maps, one source a community: "Probably a
                  Sydney peppermint, estimated from the State Vegetation Type Map (Sydney Coastal Sandstone Gully Forest); not
                  surveyed", and the panel gives no height or crown, since those are the bake's own).
  TREES           optional fn(geo, (south, west, north, east)) -> dict of equal-length sequences, one entry per tree:
                    lon, lat   WGS84 degrees
                    h          height in metres, always a number (estimate it where the source gives none)
                    crown      the crown's width in metres, or NaN
                    name       the accepted botanical name (tools/bake/trees/names.csv), or '' when the source names no plant
                    common     its common name, or ''
                    basis      2 observed (an inventory), 1 estimated (a vegetation map), 0 representative; or those words
                    src        the index of its source in TREE_SOURCES, from 0
                    hsrc       optional: how its height is known. 0 its source measured it (a number, or the middle of a
                               class); 1 another survey measured that tree (an aerial LiDAR point); 2 estimated (an
                               equation, a fit or a median). Left out, every height is taken as its source's own. The panel
                               shows a 1 as measured from the air and never shows a 2 as a measurement.
                  `geo` is the city's input folder (.geo/<id>, or the BAKE_BOX one), so a reader finds its MISC files in
                  geo + '/misc'. The bake keeps every one of these trees, however many a tile holds; drops a tree of its
                  own within 4 m of one, or in a park or the bush within 20 m of one that stands in a park or the bush
                  too; fills what is left under a tile's cap with its own; numbers their taxa and resolves each to a row of the trait
                  table (shared/nature/trees.json: its species' row, else its genus's, else none), and writes the sources and
                  taxa into the baked city as trees.json. tools/bake/tree_hook.py does the work; tools/bake/trees_fixture.py is an
                  example, and BAKE_TREES=trees_fixture bakes with it in place of the city's own.
                  A source of kind "aerial" returns its trees here like any other: `name` and `common` '', `basis` 2, `hsrc` 0,
                  `crown` its width (twice a radius). The bake treats them in three ways apart: it drops one wherever it drops a
                  tree of its own (roofs, roads, rail, water), since a crown found from the air is centred wherever it overhangs;
                  an inventory's tree replaces one, so a named tree is drawn once: one within 3 m of it, and beyond that one
                  whose trunk stands inside the crown's own radius (to 8 m at most) where the crown's height is between half and
                  one and a half times the tree's, each crown going to the nearest such tree and each tree taking one crown at
                  most (one that took a crown within 3 m takes no other); the tree keeps its own height and crown. The rest it
                  keeps, however many, as it keeps an inventory's. A tree of the bake's own is dropped within 4 m of one, but
                  the 20 m reach in a park or the bush is an inventory's alone.
  TREE_COVER      optional fn(geo, (south, west, north, east)) -> {south, west, north, east, grid}: where the survey from
                  the air reaches. `grid` is a 2-D array of 0 and 1 (a numpy array, u1 or bool, for memory), rows from north to
                  south and columns from west to east over its own south, west, north and east, which need not be the bounds
                  asked for. The bake places none of its own trees in a cell of 1, OpenStreetMap's mapped trees included.
  TREE_POOLS      optional fn(geo, (south, west, north, east)) -> {south, west, north, east, grid, pools}: the species
                  likely in each place, from a vegetation map. `grid` is laid out as TREE_COVER's and holds pool numbers, 0
                  for none (a numpy array of u1 or u2). `pools` is a list by number, so pools[0] is None and pool n is
                  pools[n]: {src, taxa}, `src` an index into TREE_SOURCES of a source of kind "map", from 0, and `taxa` a list
                  of (accepted name, common name, weight[, stratum]), weights above 0 and relative within the pool. Each tree
                  of the bake's own that stands in a cell with a pool takes a taxon from it, by weight, drawn with a hash of
                  where it stands (tree_hook.unit), so every bake draws the same; its basis is estimated (1), its source the
                  pool's, its height estimated (hsrc 2), and its place stays the bake's own. Its height does too, unless the
                  entry names a stratum: `small` or `mangrove` draws it within that stratum's band (tree_hook.STRATA: 3 to
                  10 m and 2 to 10 m) by a second hash of its place, never taller than the bake drew it; `canopy`, or no
                  fourth word, keeps the bake's. A city's own trees keep theirs. The bake refuses a grid that names a pool
                  the list lacks, a pool whose source is not a map, a taxon with no name, a weight that is not above 0 and a
                  stratum it does not know, each with a message that says so.
"""
