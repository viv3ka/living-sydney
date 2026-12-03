#!/bin/sh
# Install the baked city (about 200 MB), from a release or a local file:
#   tools/get-city.sh                        download the version pinned in deploy/city.env
#   tools/get-city.sh path/to/city.tar       use a file you already have
set -e
cd "$(dirname "$0")/.."; . deploy/city.env
ID=$(sed -n 's/^ *"id": *"\([a-z0-9-]*\)".*/\1/p' shared/city.json | head -1)
case "$CITY_FILE" in living-$ID-city-*) ;; *) [ -n "${1:-}" ] || { echo "deploy/city.env pins $CITY_FILE, which is not a $ID city. Bake one with npm run bake, or pass a file."; exit 1; };; esac
BASE=${CITY_URL:-https://github.com/RealMithrandir/living-boston/releases/download/city}
T=${1:-}; if [ -z "$T" ]; then mkdir -p release; T=release/$CITY_FILE; [ -s "$T" ] || { echo "downloading $BASE/$CITY_FILE"; curl -fL --retry 3 -o "$T.part" "$BASE/$CITY_FILE"; mv "$T.part" "$T"; }; fi
echo "$CITY_SHA256  $T" | sha256sum -c - || { echo "checksum mismatch"; exit 1; }
mkdir -p web/public; rm -rf web/public/city.new; mkdir web/public/city.new; tar -xf "$T" -C web/public/city.new --strip-components=1
rm -rf web/public/city.old; [ -d web/public/city ] && mv web/public/city web/public/city.old; mv web/public/city.new web/public/city; rm -rf web/public/city.old
chmod -R a+rX web/public/city; echo "city $CITY_FILE installed"
