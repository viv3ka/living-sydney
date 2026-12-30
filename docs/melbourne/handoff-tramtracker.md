# Handoff: tramTRACKER PIDS, 30 December 2026

**No adapter was built.** The task was to add the trams missing from `tv-gtfsr-tram` from the documented tramTRACKER PIDS Web
Service. On the evening it was tried the service returned no data at all, so there was nothing to record as fixtures or to write
a parser against. The record is `tramtracker-pids` in `registry/melbourne/transit.json`, status `unavailable`.

## What the service did

17:37 to 18:33 Melbourne time, about 25 calls, one at a time, user agent `open-data-client/1.0`:

| Call | Answer |
|---|---|
| Documentation page, `?WSDL`, `Terms.aspx` (GET) | at once, throughout |
| `GetNewClientGuid` (no header needed) | a GUID four times: one not timed, one after 9 s, two after 42 s; two more were given up at 25 and 30 s |
| `GetMainRoutes` with no header | "Request Denied: Client header not defined.", after 13 s, then 42 s |
| The same with client version `abc` | refused by name after 42 s |
| The same with no `ClientType` | HTTP 500 after 122 s |
| Complete header: `GetMainRoutes`, `GetNextPredictedRoutesCollection` for stop 3001 (10 calls) | one HTTP 500 after 126 s, nine with no reply in 40 to 150 s |
| `TestGetNextPredictedRoutesCollection`, `TestGetNextPredictedArrivalTimeAtStopsForTramNo` | an empty response element |

Even calls that need no data wait 42 s, and those that do need it wait about three times that and fail. That is how a web server
behaves when it cannot reach something behind it. It is an inference, not something the service says. It does not look like a
refusal: refusals come back in words. Not known: whether it is a passing outage or a service left to decay, and whether
`ClientType` `open-data-client` would be accepted.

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
  would tell an estimated tram from an observed one. The terms are silent on storage.
- **One tram, once.** The feed's vehicle id is the fleet number (`tv-gtfsr-tram:3020`). Entity ids carry their source, so a tram
  that changes source is a new entity: the merge must drop one as it adds the other, and the client's glide between them needs
  checking.
- **Route shapes** are a bake input (`data/<id>/transit-shapes.json`); the running server does not have them today.
