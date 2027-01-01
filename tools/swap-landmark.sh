#!/bin/sh
# Put a changed hand-built landmark into a finished city without baking the rest again (about two minutes; tools/bake/swap.py):
#   tools/swap-landmark.sh "Sydney Opera House" ["another" ...] [--check] [--anyway] [--city DIR] [--geo DIR]
# CITY names the city (sydney when unset). The landmark is called what MODELS calls it, or any part of that which fits one alone.
# --check   compares only, and changes nothing
# --anyway  swaps even where something other than the landmark differs from the finished city
# --city    the finished city (web/public/<id>/city); --geo: the bake's inputs (.geo/<id>), those the city was baked from
set -e
cd "$(dirname "$0")/.."; . tools/city.sh
GEO=$CITY_GEO; P=; for A in "$@"; do [ "$P" != --geo ] || GEO=$A; case $A in --geo=*) GEO=${A#--geo=};; esac; P=$A; done
for PY in "$GEO/../venv/bin/python" .geo/venv/bin/python "$(git rev-parse --git-common-dir 2>/dev/null)/../.geo/venv/bin/python"; do [ ! -x "$PY" ] || break; done
[ -x "$PY" ] || { echo "the bake's Python is missing: tools/bake.sh makes it, in .geo/venv" >&2; exit 1; }
exec "$PY" tools/bake/swap.py --geo "$CITY_GEO" --city "$CITY_BAKED" "$@"
