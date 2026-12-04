#!/bin/sh
# Check a deploy before making it, without touching what runs:  deploy/check.sh user@server
# Unpacks the committed code in a scratch folder beside the live one (DIR.check), and there shows what compose would run,
# with the server's .env, and has Caddy validate Caddyfile.path with the routes in deploy/caddy, then once more with a trial
# route for every other city, to try the route snippet before any city needs it. Removes the scratch folder at the end.
# Prints names and routes only, never the .env's values. docs/DEPLOY.md says what to look for.
set -e
cd "$(dirname "$0")/.."; H=$1; D=${DIR:-/opt/living-sydney}; T=$D.check; [ -n "$H" ] || { sed -n '2,6p' "$0"; exit 1; }
[ -z "$(git status --porcelain)" ] || echo "note: uncommitted changes are not checked"
OTHERS=$(ls shared/cities/*.json | sed 's|.*/||; s|\.json$||' | grep -vx sydney | while read -r C; do grep -q "^  $C:" compose.yaml && echo "$C"; done)
PROFILES="--profile caddy$(for C in $OTHERS; do printf ' --profile %s' "$C"; done)"
git archive HEAD | ssh "$H" "rm -rf $T && mkdir -p $T && tar -xf - -C $T"
ssh "$H" "cd $T && set -e
  echo '== compose: services, volumes (named living-sydney_<name> on the server), images'
  docker compose --env-file $D/.env $PROFILES config -q
  docker compose --env-file $D/.env $PROFILES config --services | sed 's/^/  service /'
  docker compose --env-file $D/.env $PROFILES config --volumes | sed 's/^/  volume  /'
  docker compose --env-file $D/.env $PROFILES config --images | sed 's/^/  image   /'
  echo '== volumes the server has now'; docker volume ls --format '  {{.Name}}' | grep living- || true
  echo '== ports 8787 and 8788 in use now'; (ss -ltn 2>/dev/null | grep -E ':(8787|8788) ' || true) | sed 's/^/  /'
  SITE=\$(sed -n 's/^SITE=//p' $D/.env | tail -1); SITE_PATH=\$(sed -n 's/^SITE_PATH=//p' $D/.env | tail -1)
  caddy() { docker run --rm -e SITE=\"\$SITE\" -e SITE_PATH=\"\$SITE_PATH\" -v $T/deploy/Caddyfile.path:/etc/caddy/Caddyfile:ro -v $T/deploy/caddy:/etc/caddy/cities:ro caddy:2 caddy \"\$@\" --config /etc/caddy/Caddyfile --adapter caddyfile; }
  echo \"== Caddy, as deployed (SITE=\$SITE SITE_PATH=\$SITE_PATH)\"; caddy validate
  for C in $OTHERS; do [ -f deploy/caddy/\$C.caddy ] || printf 'import city %s %s\n' \$C \"\${SITE_PATH%/*}/\$C\" > deploy/caddy/\$C.caddy; done
  echo '== Caddy, with a route for every city ($OTHERS)'; caddy validate
  caddy adapt 2>/dev/null | grep -o '\"dial\":\"[^\"]*\"\|\"path\":\[[^]]*\]\|\"strip_path_prefix\":\"[^\"]*\"' | sed 's/^/  /'"
ssh "$H" "rm -rf $T"; echo "checked; nothing deployed"
