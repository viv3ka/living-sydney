#!/bin/sh
# restart the local API server by port; CITY picks the city (sydney when unset), and each city needs its own PORT
cd "$(dirname "$0")/.." || exit 1
. tools/city.sh
P=${PORT:-8787}
pid=$(ss -ltnpH "sport = :$P" | sed -n 's/.*pid=\([0-9]*\).*/\1/p' | head -1)
[ -n "$pid" ] && kill "$pid" && sleep 2
mkdir -p "$CITY_DATA"
NODE_ENV=production nohup npx tsx server/src/main.ts > "${LOG:-$CITY_DATA/server.log}" 2>&1 &
