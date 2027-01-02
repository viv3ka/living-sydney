#!/bin/sh
# Rebuild the city CITY names (sydney when unset; shared/cities/<id>.json) from public sources, into web/public/<id>/city.
# Its inputs and rules are in tools/bake/cities/<id>.py. Inputs are cached in .geo/<id>/; the downloads in .geo/dl and the
# Python environment in .geo/venv are shared by every city.  CITY=melbourne npm run bake
# Needs: uv (or python3.12 + pip), curl, osmium-tool when the city clips a larger extract. Boston: ~3 GB disk, ~10 GB RAM, ~15 min.
# Sydney (no LiDAR yet), as far west as Katoomba: ~2 GB disk, ~20 min from nothing (most of it the NSW ground model's slow
# server), a few minutes with inputs cached. The narrower map it began as peaked at ~13 GB RAM across 18 workers.
# BAKE_BOX=south,west,north,east bakes a smaller box for development; its inputs are cached apart, in .geo/<id>/box-*.
# BAKE_SLIM=1 packs the city smaller, its buildings' vertices joined (weld.py) and its ground and trees in LBT3 (slim.py); the page
# must be one that reads LBT3. With it, BAKE_SHUFFLE=1 packs the trees smaller again, and BAKE_ORDER=1 orders dense models' triangles.
# BAKE_REGION=1 adds the level drawn in views of the whole region (region.py), for a page asked for it.
set -e
cd "$(dirname "$0")/.."; ROOT=$(pwd); . tools/city.sh
D=$ROOT/.geo; OUT=$ROOT/$CITY_BAKED; SHAPES=$CITY_DATA/transit-shapes.json
G=$ROOT/$CITY_GEO; [ -z "$BAKE_BOX" ] || G=$G/box-$(printf %s "$BAKE_BOX" | tr -c '0-9.-' _)
mkdir -p "$D/dl" "$G/osm" "$G/overture" "$G/hag" "$G/ras" "$G/misc" "$ROOT/$CITY_PUBLIC" "$ROOT/$CITY_DATA"
[ -x "$D/venv/bin/python" ] || { uv venv -q --python 3.12 "$D/venv"; uv pip install -q --python "$D/venv/bin/python" -r tools/bake/requirements.txt; }
PY=$D/venv/bin/python
get() { [ -s "$2" ] || { curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
eval "$("$PY" tools/bake/inputs.py env)"
# Inputs cut to the bounds are stale once the bounds change: the clipped extract, Overture, the neighbourhoods, the rasters and
# the route shapes. The state extract in dl/ and the ground tiles, which keep a fixed grid, are not. A cache made before this
# check has no record of its bounds, so it is rebuilt once.
if [ "$(cat "$G/bounds" 2>/dev/null)" != "$BOUNDS" ]; then
  echo "bake: bounds are now $BOUNDS; dropping the inputs cut to the old ones"
  rm -rf "$G/osm" "$G/overture" "$G/ras"; rm -f "$G/misc/hoods.geojson" "$G/misc/banks.geojson" "$G/tidal.pkl"
  mkdir -p "$G/osm" "$G/overture" "$G/ras"; printf %s "$BOUNDS" > "$G/bounds"
  [ -n "$BAKE_BOX" ] || SHAPES_STALE=1
fi
get "$OSM_URL" "$D/dl/$OSM_FILE"; PBF=$D/dl/$OSM_FILE
if [ "$OSM_CLIP" = 1 ]; then
  [ -s "$G/osm/city.osm.pbf" ] || osmium extract -b "$CLIP_BOX" -s smart -O -o "$G/osm/city.osm.pbf" "$PBF"; PBF=$G/osm/city.osm.pbf
fi
"$PY" tools/bake/inputs.py misc "$G/misc"
[ -s "$G/overture/building_part.parquet" ] || "$PY" tools/bake/fetch_overture.py "$G/overture"
if [ "$I3S" = 1 ]; then
  mkdir -p "$G/i3s"; [ -s "$G/i3s/nodes.json" ] || "$PY" tools/bake/fetch_i3s.py "$G/i3s"
  [ -s "$G/i3s_tiles.pkl" ] || "$PY" tools/bake/i3s_split.py "$G/i3s" "$G/i3s_tiles.pkl"
fi
# LiDAR heights: USGS 3DEP fetched (Boston), or point clouds a person ordered and placed in $G/lidar (Sydney's ELVIS order),
# converted once; tiles added later are converted on the next bake
if [ "$HAG" = laz ]; then
  if ls "$G/lidar" 2>/dev/null | grep -qiE '\.(laz|las|zip)$'; then
    "$PY" -c 'import laspy, lazrs' 2>/dev/null || uv pip install -q --python "$PY" 'laspy[lazrs]'
    "$PY" tools/bake/lidar_hag.py "$G/lidar" "$G/hag"
  fi
elif [ -n "$HAG" ]; then ls "$G/hag" | grep -q hag || "$PY" tools/bake/fetch_hag.py "$G/hag"; fi
"$PY" tools/bake/inputs.py dtm "$G/hag"
# extract the layers again when the extractor has changed since (it keeps more than it did)
[ -s "$G/osm/layers.pkl" ] && [ "$G/osm/layers.pkl" -nt tools/bake/osm_extract.py ] || "$PY" tools/bake/osm_extract.py "$PBF" "$G/osm/layers.pkl"
# rebuild the rasters when they are missing or older than the last file added to .geo/hag
[ -s "$G/ras/dtm10f.npy" ] && [ "$G/ras/dtm10f.npy" -nt "$G/hag" ] || { "$PY" tools/bake/rasters.py "$G/hag" "$G/ras"; "$PY" tools/bake/fill_dtm.py "$G/ras"; }
# the ground corrected inside a surveyed area (survey_ground.py says where the survey comes from); without the survey, none of an old one's
if [ -s "$G/survey/CoM_Point_Cloud_2018_LAS.zip" ]; then [ "$G/ras/dtm10s.npy" -nt "$G/ras/dtm10f.npy" ] && [ "$G/ras/dtm10s.npy" -nt tools/bake/survey_ground.py ] || "$PY" tools/bake/survey_ground.py "$G"
else rm -f "$G/ras/dtm10s.npy"; fi
# bake beside the current city and swap it in at the end, so a failed bake leaves the last one working
FIN=$OUT; OUT=$FIN.new; rm -rf "$OUT"; mkdir -p "$OUT"
"$PY" tools/bake/bake.py "$G" "$OUT"
"$PY" tools/bake/shore.py "$G" "$OUT"
# route shapes; Sydney's also bring the bus timetable into misc/ and need TFNSW_API_KEY in .env. Without them the city bakes
# with no routes, which is all a server without the key needs, since it shows no vehicles to put on them.
if [ "$TRANSIT" = 1 ]; then
  # shapes cut to old bounds are fetched again; if that fails (no key), the old ones are better than none
  { [ -z "$SHAPES_STALE" ] && [ -s "$SHAPES" ] && [ -s "$G/misc/gtfs.zip" ]; } || npx tsx server/src/adapters/transit/_shapes.ts "$G/misc/gtfs.zip" ||
    echo 'bake: no transit shapes could be fetched; baking with the routes already here, if any' >&2
fi
if [ "$TRANSIT" = 1 ] && [ -s "$SHAPES" ]; then "$PY" tools/bake/shapes.py "$G" "$SHAPES" "$OUT"
else echo '{"rail":{},"bus":{}}' > "$OUT/shapes.json"; fi
"$PY" tools/bake/codec.py "$OUT"
# benches and café tables, beside the tiles; the city bakes without them if they fail
"$PY" tools/bake/seats.py "$G" "$OUT" || echo 'bake: no outdoor seats could be laid; baking without them' >&2
rm -rf "$FIN.old"; [ ! -d "$FIN" ] || mv "$FIN" "$FIN.old"; mv "$OUT" "$FIN"; rm -rf "$FIN.old"
echo "City baked into $FIN"
