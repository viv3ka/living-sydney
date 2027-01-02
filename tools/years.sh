#!/bin/sh
# The years slider's files for a finished city, in web/public/<id>/city/y: what year each building went up (tools/years/bake_years.py), and each tree (bake_trees.py, from the
# councils' files in .geo/<id>/misc), and the
# landmarks that have a history of their own (bake_sites.py), and what is planned (bake_ahead.py). Half a minute; run it after a bake or a landmark swap, before packing.
#   CITY=melbourne tools/years.sh [--wiki ~/allthethings-wiki/data/melbourne.db]
set -e
cd "$(dirname "$0")/.."; export CITY=${CITY:-sydney}; PY=${PY:-.geo/venv/bin/python}; [ -x "$PY" ] || { echo "no $PY: set PY to the bake's Python"; exit 1; }
sh tools/years/fetch_extent.sh > /dev/null; sh tools/years/fetch_council.sh; "$PY" tools/years/bake_years.py "$@"; "$PY" tools/years/bake_trees.py; "$PY" tools/years/bake_sites.py; sh tools/years/fetch_ahead.sh; "$PY" tools/years/bake_ahead.py; CITY=$CITY node tools/brotli-city.mjs
