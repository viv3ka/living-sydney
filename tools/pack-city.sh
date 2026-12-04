#!/bin/sh
# Package a baked city for a release or for copying to a server:  tools/pack-city.sh  (CITY=melbourne tools/pack-city.sh)
# Writes release/living-<id>-city-<version>.tar and pins it in deploy/cities/<id>.env. deploy/push.sh sends every pinned
# city, so committing a city's first pin is what puts it on the server (docs/CITIES.md).
set -e
cd "$(dirname "$0")/.."; R=$(pwd); . tools/city.sh
V=$(sed -n 's/.*"v":"\([0-9a-f]*\)".*/\1/p' "$CITY_BAKED/meta.json" 2>/dev/null || true); [ -n "$V" ] || { echo "no baked city in $CITY_BAKED; run CITY=$CITY npm run bake"; exit 1; }
mkdir -p release deploy/cities; F=living-$CITY-city-$V.tar
if tar --version 2>/dev/null | grep -q GNU; then tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -cf "release/$F" -C "$CITY_PUBLIC" city
# macOS has bsdtar: same order and owners, but file times stay, and its extended attributes must be kept out or Linux unpacks them as ._ files
else (cd "$CITY_PUBLIC" && find city | LC_ALL=C sort | COPYFILE_DISABLE=1 tar --no-recursion --no-xattrs --no-mac-metadata --uid 0 --gid 0 --numeric-owner -cf "$R/release/$F" -T -); fi
S=$(sha256sum "release/$F" | cut -d' ' -f1)
printf 'CITY_FILE=%s\nCITY_SHA256=%s\n' "$F" "$S" > "$CITY_PIN"
ls -lh "release/$F"; echo "pinned in $CITY_PIN"
