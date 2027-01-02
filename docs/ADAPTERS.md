# Writing a data source adapter

1. Add a record to a file in `registry/<city>/` (type `SourceRecord` in `shared/model.ts`), or take the candidate record already
   there: set its `status` to `integrated` (or `needs-key`), name the `adapter`, and drop `replaces`, `match` and `adapterWork`.
2. Add `server/src/adapters/<domain>/<name>.ts` that default-exports `defineAdapter({ id, intervalMs, poll })`
   (or an array of adapters). It is discovered automatically; no core changes. Files starting with `_` are helpers.
3. Say where it belongs, unless it works for any city from the city's bounds and settings: `where: 'AU-VIC'` on the adapter, or
   `defineAdapter([...], 'AU-VIC')` for a whole file. A place is a city id (`melbourne`), a state's ISO 3166-2 code (`AU-NSW`) or
   a country's ISO 3166 code (`AU`), or a list of them; an adapter loads only in a city whose `id`, `stateCode` or `country`
   matches. Unset means everywhere, Sydney included, and `tests/city.test.ts` fails if Sydney's sources change.
4. `npm run probe -- '^your-id$'` runs it once against the real endpoint and prints what it produced (`CITY=melbourne npm run
   probe ...` for another city). Add `--full` for more samples. `npm run typecheck` must stay clean.

Adapters written for Boston stay in the code as models and say `where: 'boston'`, so no city here loads them; their records are
in `registry/boston/`. When an adapter replaces one, delete the Boston adapter and its record. docs/CITIES.md has the rest.

See `server/src/adapters/transit/tfnsw-vehicles.ts` for a complete example and `server/src/core/adapter.ts` for the contract
and shared helpers (`csv`, `ical`, `xmlAll`, `plain`, `redact`, `ts`, `cityTime`, `distM`, `bearing`…).

## Rules

- **Never fabricate.** No invented endpoints, positions, times or sample data. If a feed is down, throw.
- `t` is the provider's timestamp, not the fetch time (unless the provider gives none).
- Set `basis` truthfully: observed / estimated / scheduled / historical / simulated.
  A published crime report is `historical`. A concert listing is `scheduled`.
- IDs are stable across polls: `${sourceId}:${nativeId}`. The prefix is all that recorded frames keep of a vehicle's origin, and
  what `WITHDRAW_SOURCES` goes by (`docs/DEPLOY.md`).
- Be a polite client: poll no faster than the data changes or the limits allow. Fetchers do conditional requests for you.
- Use documented or clearly public endpoints, within their terms. No scraping behind logins, no key extraction, no bot-wall
  evasion, no spoofed browser identities. If terms prohibit it, record it as `restricted` and move on.
- Never put any personal details or contact addresses in requests. The shared generic User-Agent is enough.
- Secrets come only from `ctx.secret()`; declare them in `requires`/`optional`. Without `requires` the adapter is dormant.
- Privacy: no personal information; `redact()` any public-written free text, or better, do not publish it.
  Sensitive incidents (crime, fire, EMS) are delayed and generalized to roughly block/neighborhood level; nothing medical.
- Keep `props` small and display-ready: short keys, human-readable values. Plain text only, no HTML.
- Clip to the city's bounds (`inBounds`, from `shared/cities/<id>.json`) unless it is sky/sea context.
- Titles are sentence case, concise, and specific: "Orange Line: delays of about 15 minutes", not "ALERT: DELAY".
- Keep each adapter's live payload bounded (hundreds of items, not tens of thousands). Aggregate or window if necessary.

## Props the renderer understands

| kind | props |
|---|---|
| any | `color` (hex), `status`, `url`, `image` (https still image URL), `layer` (override layer grouping) |
| transit | `route`, `line` (the panel's title), `service` (the operator or service named above it, where the kind's default is wrong), `to`, `stop`, `occupancy`, `cars`, `dir` |
| aircraft | `callsign`, `type` (ICAO type code), `typeName`, `category` (ADS-B A1..C3), `onGround`, `vr` (m/s), `squawk`, `from`, `to` |
| vessel | `class`: cargo·container·tanker·tug·passenger·cruise·ferry·fishing·sailing·pleasure·pilot·research·other; `length`, `beam`, `dest`, `status`; `lies`: swinging·berthed when its heading is worked out, not reported; `rig` of a big sailing vessel |
| bikeshare | `bikes`, `ebikes`, `docks`, `capacity` |
| gauge/buoy/sensor | `readings: [{ name, value, unit }]` |
| venue | `venue` key; events refer to it via `props.venue` |
| camera | `image` |
| roadsegment | `path: [[lat,lon],…]`, `ratio` (current ÷ free-flow), `mph` |
| event with extent | `path` or `polygon: [[lat,lon],…]` |
