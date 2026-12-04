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
   tools/pack-city.sh                # after a bake: packs the city into release/ and pins it in deploy/city.env (commit the pin)
   deploy/push.sh root@SERVER_IP
   ```
   In `.env.production` set `PUBLIC_URL=https://your.domain`, `TRUST_PROXY=cloudflare` and `AIRCRAFT_PROVIDER=adsb.lol` (adsb.fi's
   licence is for personal use, not a public site), and give the server its own `TFNSW_API_KEY`: Transport for NSW limits each key,
   so two servers sharing one will both run short. `push.sh` deploys the last commit, so run it again to update; the city is sent
   only when the server lacks the pinned version.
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

## Day to day

| | |
|---|---|
| Logs | `docker compose logs -f app` (rotated at 5 × 10 MB; a status line every 10 minutes; visitor addresses are never logged) |
| Health | `curl localhost:8787/api/health` |
| Update | commit, then `deploy/push.sh root@SERVER_IP` |
| Roll back | `git checkout <commit>` and push again |
| Back up history | `docker run --rm -v living-sydney_data:/d -v "$PWD":/b alpine tar czf /b/history.tgz -C /d .` (stop the app first) |
| Allow more viewers | `MAX_CLIENTS=1500` in `.env.production`, then push. The default is 400, the largest audience measured. Past the cap a visitor still gets the city and waits for a live seat. |
| Switch a source off | `DISABLE_ADAPTERS=^ioda$,^osm-` in `.env.production`, then push |

Crashes restart by themselves, a stalled process is killed and restarted by its watchdog, sources back off and recover on their own, and slow
sources are restored from disk so a restart neither blanks the city nor re-polls everyone.
