#!/bin/sh
# The year each building in the City of Melbourne was built, from the council's yearly land-use census ("Building information", CC BY 4.0):
# one point to a property. Kept in .geo/melbourne/council/. Other cities have nothing of the kind, and this does nothing for them.
#   CITY=melbourne sh tools/years/fetch_council.sh
set -e
cd "$(dirname "$0")/../.."; [ "${CITY:-sydney}" = melbourne ] || exit 0; OUT=.geo/melbourne/council; mkdir -p "$OUT"; [ -s "$OUT/buildings-2025.csv" ] && exit 0
curl -fsS --retry 3 -m 300 -G 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/buildings-with-name-age-size-accessibility-and-bicycle-facilities/exports/csv' \
  --data-urlencode "where=census_year=date'2025'" --data-urlencode 'delimiter=,' -o "$OUT/part"; mv "$OUT/part" "$OUT/buildings-2025.csv"
