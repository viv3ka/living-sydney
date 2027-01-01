#!/bin/sh
# The year each 30 m square of a city was first seen built on, 1985 to 2015: DLR's World Settlement Footprint Evolution (CC BY 4.0),
# from its map service, whose picture has one colour for each year (extent_colours.json). Kept in .geo/<id>/wsf/. The download server the
# data is published on refused connections on 2 January 2027; its files are the same grid.
#   CITY=melbourne sh tools/years/fetch_extent.sh
set -e
cd "$(dirname "$0")/../.."; ID=${CITY:-sydney}; OUT=.geo/$ID/wsf; mkdir -p "$OUT"
URL='https://geoservice.dlr.de/eoc/land/wms?service=WMS&version=1.1.1&request=GetMap&layers=WSF_Evolution&styles=&srs=EPSG:4326&format=image/png'
node -e '
const c = JSON.parse(require("fs").readFileSync(`shared/cities/${process.argv[1]}.json`)).bounds, S = 0.5, m = 0.02, px = 1856;   // half-degree squares at the data’s own 0.00026949 degrees
for (let y = Math.floor((c.south - m) / S); y * S < c.north + m; y++) for (let x = Math.floor((c.west - m) / S); x * S < c.east + m; x++) console.log(`${x}_${y} ${x * S},${y * S},${(x + 1) * S},${(y + 1) * S} ${px}`);
' "$ID" | while read -r k box px; do
  [ -s "$OUT/$k.png" ] || { curl -fsS --retry 3 -m 120 "$URL&bbox=$box&width=$px&height=$px" -o "$OUT/$k.part"; mv "$OUT/$k.part" "$OUT/$k.png"; }
  echo "$OUT/$k.png"
done
