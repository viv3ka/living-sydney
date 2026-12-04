#!/bin/sh
# Run once in a checkout made before each city had its own folders (docs/CITIES.md): moves Sydney's baked city, bake caches,
# history and route shapes from where they were to where they are now. Stop the server first. Running it again does nothing.
#   web/public/city          -> web/public/sydney/city
#   data/living.db*          -> data/sydney/   (unless .env sets DATA_DIR, which then keeps the history where it is)
#   data/transit-shapes.json -> data/sydney/
#   .geo/<cache>             -> .geo/sydney/<cache>   (.geo/dl and .geo/venv stay: every city shares them)
set -e
cd "$(dirname "$0")/.."
mv_if() {
  [ -e "$1" ] || return 0
  if [ -e "$2" ]; then echo "both $1 and $2 exist: left both as they are" >&2; return 0; fi
  mkdir -p "$(dirname "$2")"; mv "$1" "$2"; echo "moved $1 to $2"
}
if [ -e data/living.db ] && command -v lsof >/dev/null 2>&1 && lsof data/living.db >/dev/null 2>&1; then
  echo "data/living.db is open: stop the server, then run this again" >&2; exit 1
fi
mv_if web/public/city web/public/sydney/city
mv_if data/transit-shapes.json data/sydney/transit-shapes.json
if grep -qs '^[[:space:]]*DATA_DIR[[:space:]]*=[[:space:]]*[^[:space:]]' .env; then
  echo "DATA_DIR is set in .env, so the history stays where it points. Only one city may use it: remove the line (and run this"
  echo "again) to move Sydney's history to data/sydney, where each city keeps its own."
else
  for f in living.db living.db-wal living.db-shm server.log; do mv_if "data/$f" "data/sydney/$f"; done
fi
for f in osm overture hag ras misc i3s i3s_tiles.pkl tidal.pkl bounds bran blended; do mv_if ".geo/$f" ".geo/sydney/$f"; done
for d in .geo/box-*; do [ ! -e "$d" ] || mv_if "$d" ".geo/sydney/${d#.geo/}"; done
[ ! -e dist/index.html ] || echo "npm run build now writes dist/sydney/; the files directly in dist/ are from the old layout and can go."
echo "done"
