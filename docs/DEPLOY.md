# Deploying

One small VPS, Docker, and Cloudflare in front. The server makes an outbound tunnel to Cloudflare, so no web ports are open and HTTPS
needs no certificates on the machine.

## What it needs (measured)

| | Idle | 400 viewers | 200 people arriving at once, no CDN |
|---|---|---|---|
| CPU, one core | 3 to 4% | under 7% | brief 100%, tiles still 1 ms median |
| Memory | 120 to 230 MB (360 MB in the first minute) | 120 MB | 155 MB |
| Outbound | ~0 | 9 Mbps | 22 MB each, once (cached by Cloudflare afterward) |

The table was measured on Living Boston, which ran three times as many sources. Sydney's server, with 51 sources and the map out to
Katoomba, held 435 MB in its first seconds and 270 MB a minute later (4 December 2026); it has not been load-tested.

Disk: 400 MB image, 407 MB city (381 MB packed, needed twice over while it unpacks), up to 350 MB of history (48 h of frames, 30 days
of events). A viewer streams about 10 MB an hour. The image is built on the server; the build step peaked near 320 MB on a Mac, and
installing the packages there is unmeasured.
**1 vCPU and 1 GB is enough. 2 GB is comfortable**, since an update builds the new image while the old one is still serving.

Rendering happens in the visitor's browser, so picture quality does not depend on the server. What a bigger server or a CDN buys is
faster first loads for many visitors at once: put Cloudflare in front and the tiles are served from its edge.

## Server

**Vultr Cloud Compute, Sydney region**, Ubuntu 24.04 LTS, billed by the hour with no commitment. From Vultr's plan list on
4 December 2026, in US dollars before tax:

| Plan | | A month | An hour |
|---|---|---|---|
| `vc2-1c-2gb` (regular) | 1 vCPU, 2 GB, 55 GB SSD, 2 TB transfer | $10 | $0.014 |
| `vhp-1c-2gb-amd` (high performance) | 1 vCPU, 2 GB, 50 GB NVMe, 3 TB transfer | $12 | $0.016 |
| `vc2-1c-1gb` (regular) | 1 vCPU, 1 GB, 25 GB SSD, 1 TB transfer | $5 | $0.007 |

Sydney keeps the server close to both its visitors and the New South Wales feeds it polls. Add your SSH key when you create it:
Vultr's images log in as `root`. Any Ubuntu or Debian machine works; where the login is another user, use it in place of `root`
below and run `setup.sh` with `sudo`.

## Steps

1. Create the server with your SSH key, then set it up once:
   ```sh
   scp deploy/setup.sh root@SERVER_IP: && ssh root@SERVER_IP 'sh setup.sh'
   ```
   It installs Docker, closes every port but SSH, turns off password logins once it finds your key, adds 1 GB of swap and
   switches on automatic security updates.
2. Put the domain on Cloudflare (Free plan): add the site, then change the name servers at your registrar to the two it shows.
3. Cloudflare dashboard, **Zero Trust → Networks → Tunnels → Create a tunnel → Cloudflared**. Name it, choose Docker, and copy the
   token (the long string after `--token`). Add a public hostname: your domain or subdomain, type `HTTP`, URL `app:8787`.
   Cloudflare creates the DNS record.
4. On your machine, in the repository:
   ```sh
   cp .env.example .env.production   # the server's settings, kept apart from your own machine's .env
   echo 'TUNNEL_TOKEN=paste-it-here' > .env.tunnel
   tools/pack-city.sh                # after a bake: packs the city into release/ and pins it in deploy/cities/sydney.env (commit the pin)
   deploy/push.sh root@SERVER_IP
   ```
   In `.env.production` set `PUBLIC_URL=https://your.domain`, `TRUST_PROXY=cloudflare` and `AIRCRAFT_PROVIDER=adsb.lol` (adsb.fi's
   licence is for personal use, not a public site; with more than one city on the server, also `ADSB_LOL_SHARED_BY` to their number,
   since they share its daily allowance), and give the server its own `TFNSW_API_KEY`: Transport for NSW limits each key,
   so two servers sharing one will both run short. `push.sh` deploys the last commit, so run it again to update; the city is sent
   only when the server lacks the pinned version, and its service then starts again to serve it.
5. Cloudflare dashboard, for the domain:
   - **Caching → Cache Rules**: when URI path *starts with* `/city/` or `/assets/` or `/media/` or `/api/history/block`:
     Eligible for cache, Edge TTL *Use cache-control header*.
   - **Speed → Optimization**: Rocket Loader off. **Scrape Shield**: Email obfuscation off. Both inject scripts the page blocks.
   - **SSL/TLS**: Always Use HTTPS on.

Check it: `curl -sN -H 'accept-encoding: gzip' https://your.domain/api/stream --max-time 5 | gunzip 2>/dev/null | head -c 80` should print
`retry: 3000` and `event: s`. If the stream arrives late or garbled through a proxy, set `STREAM_GZIP=0`.

### Without Cloudflare

Point an A record at the server, open ports 80 and 443 (`sudo ufw allow 80,443/tcp`), set `SITE=your.domain` and
`TRUST_PROXY=proxy` in `.env.production`, and run `deploy/push.sh root@SERVER_IP caddy`. Caddy fetches its own certificate
once the record resolves.

### Under a path

To serve at `https://your.domain/living/sydney/` instead of the domain's root, also set `SITE_PATH=/living/sydney` (no trailing
slash) and end `PUBLIC_URL` with the same path. Caddy strips the path before the app sees a request, and the page asks for
everything relative to its own address, so the app needs no other setting. Everything outside the path is the site's own front
page: the static files in `deploy/site`, which go out with each push.

### More than one city

Other cities are served beside Sydney under paths of their own, each by its own service, image and history volume: Melbourne at
`/living/melbourne/` by the service `melbourne`. `docs/CITIES.md` says how a city goes live: its packed city's pin in
`deploy/cities/<id>.env`, its route in `deploy/caddy/<id>.caddy`, and `MELBOURNE_PUBLIC_URL` in `.env.production`; `push.sh`
then sends, builds and starts it. Each city's server needs its own memory (Sydney's: 270 to 435 MB) and disk (an image, and a city
of about 400 MB, twice over while it unpacks), so check `free -m` and `df -h /` first. Behind Cloudflare Tunnel instead of Caddy,
give the city a public hostname of its own in the tunnel, URL `<id>:8787`.

### Accounts

`deploy/caddy/account.caddy` sends `/account/` to the site's accounts, a service of the wiki's repository with a compose project of its own
(`docs/ACCOUNTS.md` there, "Launching"). Deploy that service first: until it runs, `/account/` answers 502. The same file tells browsers that no other
page on the site may ask for a passkey; to take the accounts away, remove the route and keep that.

### Graffiti from the wiki

The walls' graffiti comes from the wiki (wiki.allthethings.wiki, a project of its own). Each city's server asks it once a minute, and the page offers to paint only where there is one to ask. In the server's settings:

```sh
WIKI_URL=http://wiki:8820                          # where the cities reach it, on their own network
WIKI_PUBLIC_URL=https://wiki.allthethings.wiki     # where a visitor does
```

Deploy the wiki first, from a commit that has `src/graffiti.ts`. Until then its answer is "not found", the walls are bare and the painter's page is missing.

### Before the first deploy with cities in their own folders

The commits that gave each city its own folders change how Sydney is built and where its files are. Nothing in them has been run
against the server, or through Docker at all. Before the first `deploy/push.sh` that includes them, from the repository:

```sh
deploy/check.sh living-sydney
```

It unpacks the commit in `/opt/living-sydney.check` on the server, checks there without touching what runs, prints names and
routes (never the `.env`'s values), and removes the folder. Look for:

- **compose:** no error from `config -q`; services `app`, `caddy` and `melbourne`; volumes `data`, `melbourne-data` and `caddy`, and
  among the server's own volumes `living-sydney_data` and `living-sydney_caddy`, the two Sydney uses now (`data` and `caddy` in
  compose.yaml are those, as the project is still `living-sydney`); images `living-sydney`, `living-melbourne` and `caddy:2`.
- **ports:** nothing but Sydney's app on 8787 (and nothing on 8788, which Melbourne takes later).
- **Caddy:** `Valid configuration` twice, first as deployed (no other city), then with a trial route for Melbourne; the routes
  then show `app:8787` for `/living/sydney/*` and `melbourne:8787` for `/living/melbourne/*`, each with its path stripped.

Then `deploy/push.sh living-sydney caddy` as always. On that first run it moves Sydney's baked city on the server from
`web/public/city` to `web/public/sydney/city` (the running app keeps serving it meanwhile), so the city is not sent again;
rebuilds Sydney's image, now built with `CITY=sydney`; and recreates the `app` container (as any update does) and the `caddy`
container (once, because it now mounts `deploy/caddy`): a few seconds' pause, with the same volumes and certificates. On its first
start the app marks the history in `living-sydney_data` as Sydney's. Afterwards:

```sh
curl -fsS https://allthethings.wiki/living/sydney/api/health      # ok, and sources out of 51
ssh living-sydney 'cd /opt/living-sydney && docker compose logs app | grep "adapters,"'   # Living Sydney: 51 adapters, 198 registry records
curl -fsSI https://allthethings.wiki/ | head -1                   # the holding page, as before
```

To roll back to a commit from before this layout, move the city back first
(`ssh living-sydney 'cd /opt/living-sydney && mv web/public/sydney/city web/public/city'`), or that commit's `push.sh` sends it again.

## Day to day

| | |
|---|---|
| Logs | `docker compose logs -f app` (Sydney; `melbourne` for Melbourne; rotated at 5 × 10 MB; a status line every 10 minutes; visitor addresses are never logged) |
| Health | `curl localhost:8787/api/health` (Sydney), `curl localhost:8788/api/health` (Melbourne) |
| Update | commit, then `deploy/push.sh root@SERVER_IP` (`deploy/check.sh root@SERVER_IP` first tries it without deploying) |
| Roll back | `git checkout <commit>` and push again |
| Back up history | `docker run --rm -v living-sydney_data:/d -v "$PWD":/b alpine tar czf /b/history.tgz -C /d .` (stop the app first; Melbourne's volume is `living-sydney_melbourne-data`) |
| Allow more viewers | `MAX_CLIENTS=1500` in `.env.production`, then push. The default is 400, the largest audience measured. Past the cap a visitor still gets the city and waits for a live seat. |
| Switch a source off | `DISABLE_ADAPTERS=^ioda$,^osm-` in `.env.production`, then push. Its recorded history is still served |
| Stop using a source, history and all | `WITHDRAW_SOURCES=tramtracker-web` in `.env.production`, then push: see below |

### Withdrawing a source

For when a publisher asks us to stop using its data. Nothing sets this but an operator: a source that is only down backs off, what
it last gave stays until it expires, and it is asked again.

1. Put its exact registry id in `WITHDRAW_SOURCES` in `.env.production` (several with commas between them; not patterns) and push.
   `.env.production` serves every city, so this withdraws it from each. The log says `withdrawn: <id> is neither called nor served`,
   or, for a misspelt id, that nothing was withdrawn.
2. In Cloudflare, purge the cache (**Caching → Configuration → Purge Everything**). Playback blocks are cached there for up to a day.
   The page asks for them at a new address once a source is withdrawn, but the old addresses would still answer.

From then on the source is not called, and nothing stored of it is served: its live entities, its cache (which a restart would
otherwise bring back), its vehicles in playback and in the timeline's counts, its events and readings, and any sentence that names
it among its sources, even beside others. Other sources are untouched. The data stays on disk, unserved, until it ages out (48 hours
for vehicles, 30 days for the rest); taking the id out of the setting and pushing brings back what is left.

What it cannot reach: pages open since before the push keep the playback they have already loaded until they are reloaded; copies people have saved;
backups of the history; and figures that mixed sources without naming them, such as the insight engine's running averages. An adapter
that may have to be withdrawn must therefore keep its data out of those, and give its entities ids that begin with its own id, as
`tramtracker-web` does: withdrawn, its trams go, and those of Transport Victoria's feed stay.

To delete what is stored as well, a separate step that cannot be undone, stop the server and, with the setting still in place
(for Melbourne; `app` for Sydney):

```sh
docker compose stop melbourne
docker compose run --rm melbourne node --import tsx server/src/purge.ts tramtracker-web         # says what is there
docker compose run --rm melbourne node --import tsx server/src/purge.ts tramtracker-web --yes   # deletes it
docker compose up -d melbourne
```

Crashes restart by themselves, a stalled process is killed and restarted by its watchdog, sources back off and recover on their own, and slow
sources are restored from disk so a restart neither blanks the city nor re-polls everyone.
