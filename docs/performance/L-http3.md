# HTTP/3 through Caddy

Written 24 December 2026. Nothing here has been done: it changes the live deploy, which every city shares, and is Viveka's to decide.

## Where things stand

- **The site offers HTTP/3 and cannot serve it.** Caddy has HTTP/3 on by default, so every answer from allthethings.wiki carries `alt-svc: h3=":443"; ma=2592000`: use HTTP/3 on UDP port 443, and remember it for thirty days. `compose.yaml` publishes 443 for TCP only.
- **Visitors get HTTP/2.** Chromium, visiting three times in a row, used `h2` each time (152 ms, then 75 and 73, from this Mac). Made to use HTTP/3 and nothing else, it failed after 4 s.
- No harm was seen: nothing in those visits waited for the attempt. What Safari and Firefox do with the offer was not tested.

## What it would bring

A new connection opens in one round trip where TCP with TLS takes two, and a lost packet holds up only the file it belongs to, not every file on the connection. Both matter most on a phone: a round trip on 4G is taken as 170 ms in our timings, and the first view is some
70 to 240 files on one connection. From Sydney on a fixed line, 6 ms from the server, there is little to win.

It does not make anything smaller. Sydney's wait on 4G is 11 to 13 MB of files, and stays so. **I expect about one round trip off a first visit, and more only where packets are lost; neither is measured.** `startup.mjs` cannot show it: its relay speaks HTTP/2 and loses nothing.

## What it needs

1. **`compose.yaml`**, the `caddy` service: `ports: ["80:80", "443:443", "443:443/udp"]`, as Caddy's own Compose example has it. No line of either Caddyfile changes; to our Node server Caddy goes on speaking as it does.
2. **The firewalls.** UDP 443 must be let in by the host's own firewall at Vultr, if one is attached to the server; I cannot see that from here. `docs/DEPLOY.md` has `sudo ufw allow 80,443/tcp`: add `sudo ufw allow 443/udp`. (Docker's published ports normally pass ufw by; the line keeps the rule true all the same.)
3. **Larger UDP buffers on the host**, not in the container: `net.core.rmem_max=7500000` and `net.core.wmem_max=7500000`, in a file under `/etc/sysctl.d/` so that they outlast a restart. quic-go, the library Caddy uses, asks for them: Linux's own limit is small, and packets that do not fit are dropped. It works without, more slowly.
4. **Caddy's container made anew**, since a port cannot be added to a running one: every city and the front page are gone for the few seconds that takes.

## What to check after

- `docker compose --profile caddy logs caddy` for a warning about the UDP buffer.
- That it is used: Chrome's network panel, Protocol column, says `h3` from the second visit. Or Chromium started with `--origin-to-force-quic-on=allthethings.wiki:443`, which now fails.
- **That each visitor is still told apart.** The rate limits go by the address Caddy sees. If Docker hands UDP on in a way that hides it, all HTTP/3 visitors would share one allowance and be refused tiles. Visit from two networks and compare the addresses in Caddy's log before leaving it on.
- That `/api/stream` still arrives line by line, and that the page keeps it when a phone moves from Wi-Fi to 4G.
- Caddy's memory, against its limit of 256 MB: HTTP/3 is done in Caddy itself, not in the kernel, and costs it more.

To undo it, take the UDP port out and make the container anew.

## If it is not wanted

Then the offer should stop, so that no browser tries a door that is shut. At the head of the Caddyfile in use:

    {
    	servers {
    		protocols h1 h2
    	}
    }

Caddy's page documents the option but gives no example of just this, so run `caddy validate` before reloading. Browsers already told go on knowing for up to thirty days.

## Recommended

Turn it on, first thing at a quiet hour, with the check on visitors' addresses, and time the live site on a phone on 4G before and after. It is one line and a restart, and the site already promises it. But it comes after what makes the files fewer and smaller.

## Sources

- Caddy: global options, https://caddyserver.com/docs/caddyfile/options; running with Compose, https://caddyserver.com/docs/running; `reverse_proxy`, https://caddyserver.com/docs/caddyfile/directives/reverse_proxy (server-sent events are passed on at once)
- quic-go on buffers: https://github.com/quic-go/quic-go/wiki/UDP-Buffer-Sizes
- `Alt-Svc`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Alt-Svc
- The number of round trips, how Docker and ufw meet, and what QUIC costs a server are from general knowledge, not from these pages.
