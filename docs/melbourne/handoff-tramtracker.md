# Handoff: tramTRACKER PIDS, 30 December 2026

**No adapter was built.** The task was to add the trams missing from `tv-gtfsr-tram` from the documented tramTRACKER PIDS Web
Service. On the evening it was tried the service returned no data at all, so there was nothing to record as fixtures or to write
a parser against. The record is `tramtracker-pids` in `registry/melbourne/transit.json`, status `unavailable`.

## What the service did

17:37 to 19:10 Melbourne time, about 29 calls, one at a time, user agent `open-data-client/1.0`:

| Call | Answer |
|---|---|
| Documentation page, `?WSDL`, `Terms.aspx` (GET) | at once, throughout |
| `GetNewClientGuid` (no header needed) | a GUID four times: one not timed, one after 9 s, two after 42 s; two more were given up at 25 and 30 s |
| `GetMainRoutes` with no header | "Request Denied: Client header not defined.", after 13 s, then 42 s |
| The same with client version `abc` | refused by name after 42 s |
| The same with no `ClientType` | HTTP 500 after 122 s |
| Complete header: `GetMainRoutes`, `GetNextPredictedRoutesCollection` for stop 3001, `GetNextPredictedArrivalTimeAtStopsForTramNo` for tram 3020 (14 calls) | ten with no reply in 40 to 150 s, three HTTP 500 after 107 to 126 s, one HTTP 200 after 110 s with an empty `validationResult` and no result |
| `TestGetNextPredictedRoutesCollection`, `TestGetNextPredictedArrivalTimeAtStopsForTramNo` | an empty response element |

One of the errors came with its trace. The service failed in `GetListOfPidsClientTypes`, which by its name reads the list of client
types it accepts, and then tried to e-mail the failure to its own mail server, which did not answer. So the header check fails on
their side before our `ClientType` is judged, and much of the waiting is for that mail server. Why the list cannot be read the
trace does not say. Refusals come back in words, and none was received for a complete header.

Not known: whether `open-data-client` would be accepted, and whether this is a passing fault or a service no longer looked after.
Nobody was contacted.

## Requests an adapter would make

No method returns more than one stop or one tram, so volume is the difficulty even when the service is well. From the counts of
the same evening (129 trams in Transport Victoria's feed; 240 to 272 elsewhere), 111 to 143 trams are missing:

- asking for each missing tram once a minute is 111 to 143 requests a minute; once every five minutes, 22 to 29;
- asking at stops finds several trams a call, but how many depends on what a reply holds, which has not been seen;
- at 42 s a call through one gate, the service as found allows about 1.4 requests a minute.

## For whoever tries again

First make one `GetNextPredictedRoutesCollection` call with a complete header. If it returns rows, record them as fixtures and
choose the polling plan from them. What was read in the code for the adapter's sake, none of it changed:

- **Arrivals.** Give the adapter its own source id. `Stations.near` and `along` (`server/src/movement/stations.ts`) match a
  vehicle only to stations that list its source, and `PASS` and `CADENCE` (`arrivals.ts`) are keyed by source, so under a new id an
  estimated tram is not counted as an arrival. Under `tv-gtfsr-tram` it would be. `Fix` does not carry `basis`.
- **Thin service.** `rail-trouble` in `server/src/intel/rules.ts` counts trams per route as "reporting", with a baseline. It
  must leave out entities whose basis is `estimated`.
- **Playback.** `Db.writeFrame` stores every moving entity for `FRAME_HOURS` (48) with no basis; only the id's source prefix
  would tell an estimated tram from an observed one. The user has decided that storing and caching the data as for any other source
  is fine (30 December 2026).
- **One tram, once.** The feed's vehicle id is the fleet number (`tv-gtfsr-tram:3020`). Entity ids carry their source, so a tram
  that changes source is a new entity: the merge must drop one as it adds the other, and the client's glide between them needs
  checking.
- **Route shapes** are a bake input (`data/<id>/transit-shapes.json`); the running server does not have them today.
- **Outages.** Cache as other adapters do, but carry trams forward with the `t` of the reply they came from, `basis: 'estimated'` and
  the same `expires`. A poll of under five minutes is not kept across a restart by `Runner`; use `ctx.cacheSet`.

## Withdrawal

`WITHDRAW_SOURCES=tramtracker-pids` is built and tested ahead of the adapter (`server/src/core/withdrawn.ts`,
`tests/withdrawn.test.ts`; how to use it, what it covers and what it cannot reach: `docs/DEPLOY.md`, "Withdrawing a source"). It
works on whatever is stored under the source's id, so for it to be complete the adapter must:

- use the id `tramtracker-pids` and give every tram an entity id `tramtracker-pids:<fleet number>`, merged ones included; never add
  its fields to a `tv-gtfsr-tram` entity;
- keep caches only through `ctx.cacheSet`, not in files;
- give no `occupancy`: the people model folds it into fullness figures (`movement:` in the key store) that do not keep the source;
- stay out of `rail-trouble`'s averages, as above.
