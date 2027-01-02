#!/bin/sh
# What is planned in the City of Melbourne, from the council (all CC BY 4.0): its Development Activity Monitor (every major project, with its status),
# the shapes it has drawn of some of them, and its property boundaries, for the rest. Kept in .geo/melbourne/ahead/; remove that to fetch them anew.
#   CITY=melbourne sh tools/years/fetch_ahead.sh
set -e
cd "$(dirname "$0")/../.."; [ "${CITY:-sydney}" = melbourne ] || exit 0; OUT=.geo/melbourne/ahead; mkdir -p "$OUT"
for d in development-activity-monitor development-activity-model-footprints property-boundaries; do
  [ -s "$OUT/$d.geojson" ] && continue
  curl -fsS --retry 3 -m 300 "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/$d/exports/geojson" -o "$OUT/part"; mv "$OUT/part" "$OUT/$d.geojson"
done
