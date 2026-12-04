#!/bin/sh
# Install a baked city (about 400 MB) into web/public/<id>/city, from a release or a local file. CITY picks the city (sydney
# when unset), and deploy/cities/<id>.env pins its version:
#   tools/get-city.sh                        download the version pinned for the city
#   tools/get-city.sh path/to/city.tar       use a file you already have
#   CITY=melbourne tools/get-city.sh ...     another city
set -e
cd "$(dirname "$0")/.."; . tools/city.sh
[ -f "$CITY_PIN" ] || { echo "$CITY_PIN is missing: no packed city is pinned for $CITY. Bake one with CITY=$CITY npm run bake."; exit 1; }
. "./$CITY_PIN"
case "$CITY_FILE" in living-$CITY-city-*) ;; *) [ -n "${1:-}" ] || { echo "$CITY_PIN pins $CITY_FILE, which is not a $CITY city. Bake one with npm run bake, or pass a file."; exit 1; };; esac
BASE=${CITY_URL:-https://github.com/viv3ka/living-sydney/releases/download/city}
T=${1:-}; if [ -z "$T" ]; then mkdir -p release; T=release/$CITY_FILE; [ -s "$T" ] || { echo "downloading $BASE/$CITY_FILE"; curl -fL --retry 3 -o "$T.part" "$BASE/$CITY_FILE"; mv "$T.part" "$T"; }; fi
echo "$CITY_SHA256  $T" | sha256sum -c - || { echo "checksum mismatch"; exit 1; }
# unpack beside the city in place and swap it in at the end, so a failed unpack leaves the last one working
P=$CITY_PUBLIC; mkdir -p "$P"; rm -rf "$P/city.new"; mkdir "$P/city.new"; tar -xf "$T" -C "$P/city.new" --strip-components=1
rm -rf "$P/city.old"; [ -d "$P/city" ] && mv "$P/city" "$P/city.old"; mv "$P/city.new" "$P/city"; rm -rf "$P/city.old"
chmod -R a+rX "$P"; echo "city $CITY_FILE installed in $P/city"
