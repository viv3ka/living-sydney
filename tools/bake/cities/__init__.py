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
                  piece (tint 15, 16 or 17) adds its own colour as a seventh item, (red, green, blue): cities/painted.py.
  HAG             LiDAR height-above-ground source for fetch_hag.py, or None.
  fetch_dtm       optional fn(dir, (south, west, north, east)): writes bare-earth ground GeoTIFFs named *dtm*.tif into dir,
                  for a city whose LiDAR source gives no ground. Without any, the ground is Terrarium, a surface model in places.
  GROUND_RANGE    optional (lowest, highest) ground in metres that rasters.py keeps; outside it a value is taken for no data
                  and filled from Terrarium. Default (-15, 300).
  TRANSIT_SHAPES  True if server/src/adapters/transit/_shapes.ts and .geo/<id>/misc/gtfs.zip give route shapes.
  HEIGHT_POLYS    (file, property) of polygons whose property is a building's top above ground, or None.
  LIGHTS          (file, lon column, lat column) of street lights, or None.
  style           fn(hood, height, area, class, subtype, rnd) -> one of bake.py's STY names.
  LANDMARKS       [(regex, style, tint)]: named buildings that get the material they are known for.
  PITCHED         styles whose small houses get a pitched roof; HIP: share of those roofs that are hipped.
  default_height  fn(area) -> height in metres of a building nothing else gives a height for.
  fresh           fn(name) -> True for water that is never tidal. WATER_LEVELS: {name: level} for held water.
  tidal           optional fn(name, OSM tidal tag) -> True for inland water that is really the sea (a harbour inside the coastline).
  TIDAL_JOINED    optional True: low inland water (shore under 2.2 m) joined to water already found tidal is tidal too, section
                  by section, for rivers whose tidal reaches OpenStreetMap maps unnamed. Water fresh() names stops it.
  DECKS           optional [(lat, lon, radius m, deck height m)]: high bridges, for a city without LiDAR deck heights.
                  Inside a circle every road and rail bridge is raised toward that height, and a path bridge only if it
                  comes within 40 m of one of them: a walkway on the deck, not a gangway at the crossing's foot.
"""
