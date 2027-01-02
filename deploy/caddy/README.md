Routes for cities other than Sydney, which `deploy/Caddyfile.path` imports (Caddy sees this folder as `/etc/caddy/cities`).
Each city gets one file, `<id>.caddy`, holding one line: its compose service and the path it is served at, as in

    import city melbourne /living/melbourne

Add a city's file in the same commit as its first pin in `deploy/cities/<id>.env`: `deploy/push.sh ... caddy` refuses to
start a pinned city that Caddy has no route for. `account.caddy` is no city: it is the site's accounts, which are deployed
from the wiki's repository. `wiki.site` sends the wiki's first address, wiki.allthethings.wiki,
to the site's own; `deploy/Caddyfile.path` imports it outside the site's. Only files ending in `.caddy` or `.site` are read. See `docs/CITIES.md`.
