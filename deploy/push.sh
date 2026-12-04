#!/bin/sh
# Deploy or update from your machine:  deploy/push.sh user@server [tunnel|caddy|none]
# Sends the committed code, sends the city if the server lacks this version, builds, restarts, checks health.
# The server's settings are .env.production if you keep one (so a public server need not share your own machine's keys), else .env.
set -e
cd "$(dirname "$0")/.."; H=$1; P=${2:-tunnel}; D=${DIR:-/opt/living-sydney}; [ -n "$H" ] || { sed -n '2,3p' "$0"; exit 1; }
. deploy/city.env; PROFILE=$([ "$P" = none ] || echo "--profile $P")
[ -z "$(git status --porcelain)" ] || echo "note: uncommitted changes are not deployed"
git archive HEAD | ssh "$H" "mkdir -p $D && tar -xf - -C $D"
E=.env.production; [ -f "$E" ] || E=.env; [ ! -f "$E" ] || scp -q "$E" "$H:$D/.env"; [ ! -f .env.tunnel ] || scp -q .env.tunnel "$H:$D/.env.tunnel"; ssh "$H" "cd $D && chmod 600 .env .env.tunnel 2>/dev/null || true"
if ! ssh "$H" "cd $D && [ -f web/public/city/meta.json ] && grep -q '\"v\":\"$(echo "$CITY_FILE" | sed 's/.*-\(.*\)\.tar/\1/')\"' web/public/city/meta.json"; then
  echo "sending the city ($CITY_FILE)"; ssh "$H" "mkdir -p $D/release"; [ -s "release/$CITY_FILE" ] || { echo "release/$CITY_FILE is missing: run tools/pack-city.sh"; exit 1; }; rsync -P "release/$CITY_FILE" "$H:$D/release/"; ssh "$H" "cd $D && sh tools/get-city.sh release/$CITY_FILE && rm -f release/$CITY_FILE"
fi
ssh "$H" "cd $D && docker compose $PROFILE up -d --build --remove-orphans && docker image prune -f >/dev/null"
echo "waiting for health"; ssh "$H" "cd $D && for i in \$(seq 1 24); do s=\$(docker inspect -f '{{.State.Health.Status}}' \$(docker compose ps -q app)); [ \"\$s\" = healthy ] && break; sleep 5; done; curl -fsS localhost:8787/api/health && echo"
