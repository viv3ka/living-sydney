#!/bin/sh
# Deploy a test city from this checkout's HEAD, beside the live cities and without touching their code:
#   deploy/test/push.sh user@server byron [/living/byron]
# The code goes to /opt/living-test-<id> on the server and runs as its own compose project (deploy/test/compose.yaml) on the
# live cities' network; the live Caddy gets one route file, deploy/caddy/<id>.caddy, and is reloaded only when that file is
# new or changed. A live deploy (deploy/push.sh) clears route files its commit lacks, so this script puts the route back each
# time. The baked city is sent when the server lacks the version baked here (web/public/<id>/city/meta.json), with the Brotli
# files tools/brotli-city.mjs writes beside its tiles; a server that has the version but not those is sent them alone.
set -e
cd "$(dirname "$0")/../.."; H=$1; C=$2; [ -n "$H" ] && [ -n "$C" ] || { sed -n '2,3p' "$0"; exit 1; }
P=${3:-/living/$C}; L=${LIVE_DIR:-/opt/living-sydney}; D=/opt/living-test-$C
[ -f "shared/cities/$C.json" ] || { echo "there is no shared/cities/$C.json"; exit 1; }
[ ! -f "deploy/cities/$C.env" ] || { echo "$C is a live city (deploy/cities/$C.env): deploy it with deploy/push.sh"; exit 1; }
[ -z "$(git status --porcelain)" ] || echo "note: uncommitted changes are not deployed"
V=$(sed -n 's/.*"v":"\([0-9a-f]*\)".*/\1/p' "web/public/$C/city/meta.json" 2>/dev/null || true); [ -n "$V" ] || { echo "no baked city in web/public/$C/city: run CITY=$C npm run bake"; exit 1; }
REV=$(git rev-parse --short HEAD)
# Brotli beside each .gz, for those that lack it; without it the city is served as gzip, so a failure here stops nothing
CITY=$C nice node tools/brotli-city.mjs || echo "note: Brotli was not made for every file; those without it go out as gzip"
ssh "$H" "rm -rf $D/code.new && mkdir -p $D/code.new $D/web/public/$C"
git archive HEAD | ssh "$H" "tar -xf - -C $D/code.new"
# the code is replaced whole; the baked city stays outside it
ssh "$H" "cd $D && rm -rf code.old && { [ ! -d code ] || mv code code.old; } && mv code.new code && rm -rf code.old"
if ! ssh "$H" "grep -qs '\"v\":\"$V\"' $D/web/public/$C/city/meta.json"; then
  echo "sending $C's city ($V)"
  (cd "web/public/$C" && find city ! -name '*.part' | LC_ALL=C sort | COPYFILE_DISABLE=1 tar --no-recursion --no-xattrs --no-mac-metadata --uid 0 --gid 0 --numeric-owner -cf - -T -) |
    ssh "$H" "cd $D/web/public/$C && rm -rf city.new && mkdir city.new && tar -xf - -C city.new --strip-components=1 && rm -rf city.old && { [ ! -d city ] || mv city city.old; } && mv city.new city && rm -rf city.old && chmod -R a+rX ."
  RESTART=1
else
  # the same version, so the same tiles: only the Brotli files it lacks. The server uses one only while it is as old as its
  # .gz (server/src/main.ts, brotli), and a city baked twice alike has other times here than there, so each is given its .gz's
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; (cd "web/public/$C/city" && find . -name '*.br' | LC_ALL=C sort) > "$T/here"
  ssh "$H" "cd $D/web/public/$C/city && find . -name '*.br' | LC_ALL=C sort" > "$T/there"
  LC_ALL=C comm -23 "$T/here" "$T/there" > "$T/lacks"
  if [ -s "$T/lacks" ]; then
    echo "sending $(wc -l < "$T/lacks" | tr -d ' ') Brotli files the server lacks"
    (cd "web/public/$C/city" && COPYFILE_DISABLE=1 tar --no-recursion --no-xattrs --no-mac-metadata --uid 0 --gid 0 --numeric-owner -cf - -T "$T/lacks") | ssh "$H" "cd $D/web/public/$C/city && tar -xf - && chmod -R a+rX ."
    ssh "$H" "cd $D/web/public/$C/city && while read -r f; do if [ -f \"\${f%.br}.gz\" ]; then touch -r \"\${f%.br}.gz\" \"\$f\"; else rm -f \"\$f\"; fi; done" < "$T/lacks"
    RESTART=1
  fi
fi
ssh "$H" "set -e; cd $D/code/deploy/test
  SITE=\$(sed -n 's/^SITE=//p' $L/.env | tail -1); TP=\$(sed -n 's/^TRUST_PROXY=//p' $L/.env | tail -1)
  export CITY=$C COMMIT=$REV LIVE_DIR=$L TEST_DIR=$D TEST_PUBLIC_URL=https://\$SITE$P TRUST_PROXY=\${TP:-proxy}
  WAS=\$(docker compose ps -q city 2>/dev/null || true)
  docker compose up -d --build; docker image prune -f >/dev/null
  I=\$(docker compose ps -q city); [ -z '$RESTART' ] || [ \"\$I\" != \"\$WAS\" ] || { echo 'restarting: the city has new files and compose left the server running'; docker compose restart city; }
  R=$L/deploy/caddy/$C.caddy; LINE='import city $C $P'
  if [ \"\$(cat \$R 2>/dev/null)\" != \"\$LINE\" ]; then
    printf '%s\n' \"\$LINE\" > \$R
    cd $L && docker compose --profile caddy exec -T caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 &&
      docker compose --profile caddy exec -T caddy caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile && echo \"route: \$LINE\" ||
      { rm -f \$R; echo 'Caddy refused the route; it is removed and the live routes are as they were'; exit 1; }
  fi
  cd $D/code/deploy/test; for i in \$(seq 1 24); do s=\$(docker inspect -f '{{.State.Health.Status}}' \$(docker compose ps -q city)); [ \"\$s\" = healthy ] && break; sleep 5; done; echo \"$C: \$s\""
echo "deployed $REV with city $V at $P"
