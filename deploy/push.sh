#!/bin/sh
# Deploy or update from your machine:  deploy/push.sh user@server [tunnel|caddy|none]
# Sends the committed code and every city pinned in deploy/cities/ whose version the server lacks, builds, restarts, checks
# health. Sydney is the service app; any other pinned city runs as the service named after it, which the caddy profile
# routes to with deploy/caddy/<id>.caddy (docs/CITIES.md).
# The server's settings are .env.production if you keep one (so a public server need not share your own machine's keys), else .env.
set -e
cd "$(dirname "$0")/.."; H=$1; P=${2:-tunnel}; D=${DIR:-/opt/living-sydney}; [ -n "$H" ] || { sed -n '2,6p' "$0"; exit 1; }
CITIES=$(ls deploy/cities/*.env | sed 's|.*/||; s|\.env$||'); PROFILE=$([ "$P" = none ] || echo "--profile $P"); SERVICES=app
for C in $CITIES; do
  [ "$C" != sydney ] || continue
  grep -q "^  $C:" compose.yaml || { echo "deploy/cities/$C.env is pinned, but compose.yaml has no service $C"; exit 1; }
  [ "$P" != caddy ] || [ -f "deploy/caddy/$C.caddy" ] || { echo "deploy/cities/$C.env is pinned, but deploy/caddy/$C.caddy is missing, so Caddy would not route to it"; exit 1; }
  PROFILE="$PROFILE --profile $C"; SERVICES="$SERVICES $C"
done
for R in deploy/caddy/*.caddy; do [ ! -e "$R" ] || ! grep -q "^import city" "$R" || [ -f "deploy/cities/$(basename "$R" .caddy).env" ] || echo "note: $R routes to a city that is not pinned, so its path will answer 502"; done
[ -z "$(git status --porcelain)" ] || echo "note: uncommitted changes are not deployed"
git archive HEAD | ssh "$H" "mkdir -p $D && tar -xf - -C $D"
# the archive adds and replaces but never removes: clear from the folders the code owns whatever this commit no longer has
# (file by file, since Caddy holds deploy/ open; the baked cities in web/public, .env and release/ are not the code's)
git ls-tree -r --name-only HEAD | ssh "$H" "cd $D && LC_ALL=C sort > .tracked && find server shared registry tests tools docs deploy web/src web/static web/media web/skyline -type f 2>/dev/null | LC_ALL=C sort | LC_ALL=C comm -23 - .tracked | tr '\n' '\0' | xargs -0 -r rm -fv | sed 's/^/stale: /'; rm -f .tracked; find server shared registry tests tools docs web/src web/static web/media web/skyline -type d -empty -delete 2>/dev/null || true"
E=.env.production; [ -f "$E" ] || E=.env; [ ! -f "$E" ] || scp -q "$E" "$H:$D/.env"; [ ! -f .env.tunnel ] || scp -q .env.tunnel "$H:$D/.env.tunnel"; ssh "$H" "cd $D && chmod 600 .env .env.tunnel 2>/dev/null || true"
# once: Sydney's baked city moves to where each city's is now (the running app keeps serving it until it restarts below)
ssh "$H" "cd $D && if [ -d web/public/city ] && [ ! -e web/public/sydney/city ]; then mkdir -p web/public/sydney && mv web/public/city web/public/sydney/city && echo 'moved web/public/city to web/public/sydney/city'; fi"
SENT=
for C in $CITIES; do
  CITY_FILE=; . "./deploy/cities/$C.env"; V=$(echo "$CITY_FILE" | sed 's/.*-\(.*\)\.tar/\1/')
  if ! ssh "$H" "cd $D && grep -qs '\"v\":\"$V\"' web/public/$C/city/meta.json"; then
    echo "sending $C's city ($CITY_FILE)"; [ -s "release/$CITY_FILE" ] || { echo "release/$CITY_FILE is missing: run CITY=$C tools/pack-city.sh"; exit 1; }
    ssh "$H" "mkdir -p $D/release"; rsync -P "release/$CITY_FILE" "$H:$D/release/"; ssh "$H" "cd $D && CITY=$C sh tools/get-city.sh release/$CITY_FILE && rm -f release/$CITY_FILE"
    SENT="$SENT $([ "$C" = sydney ] && echo app || echo "$C")"
  fi
done
# A running server keeps the size of every file it has served, so one whose city was just replaced must start again. Compose
# starts a service again only when its image or its settings changed, which a new pin alone does not do: a service whose
# city was sent, and whose container is still the one that ran before, is restarted here.
ssh "$H" "set -e; cd $D
  WAS=\$([ -z '$SENT' ] || docker compose $PROFILE ps -q $SENT)
  docker compose $PROFILE up -d --build --remove-orphans; docker image prune -f >/dev/null
  for S in $SENT; do
    I=\$(docker compose $PROFILE ps -q \$S); case \"\$WAS\" in *\"\${I:-none}\"*) echo \"restarting \$S: its city is new and compose left it running\"; docker compose $PROFILE restart \$S;; esac
  done"
# Caddy reads its routes when it starts; reload it for a city's route added since (deploy/caddy is a folder, so it sees new files)
[ "$P" != caddy ] || ssh "$H" "cd $D && docker compose $PROFILE exec -T caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile" ||
  echo "note: Caddy did not reload, and keeps the routes it had: docker compose logs caddy says why"
echo "waiting for health"
for S in $SERVICES; do
  ssh "$H" "cd $D && for i in \$(seq 1 24); do s=\$(docker inspect -f '{{.State.Health.Status}}' \$(docker compose $PROFILE ps -q $S)); [ \"\$s\" = healthy ] && break; sleep 5; done; echo \"$S: \$s\""
done
ssh "$H" "curl -fsS localhost:8787/api/health && echo"
