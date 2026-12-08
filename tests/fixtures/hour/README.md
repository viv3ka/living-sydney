# The present hour's fixtures

Cut by `tools/movement/hour_fixtures.ts` for `tests/hour.test.ts` (workstream L), the last as said in its row. Nothing was
fetched to make them but the last, which a short run of the server fetched from its providers as any server does.

| File | Cut from | What was kept |
|---|---|---|
| `sydney-rail-0800.json.gz` | `sydney-history-2026-12-07-0800.json.gz`, the orchestrating session's recording of Sydney's server from 8 am on Monday 7 December 2026 (in `.geo/recorded/` of the plan's worktree) | the first 60 frames (15 minutes), and in them only the rows of `tfnsw-trains`, `tfnsw-metro` and `tfnsw-lightrail` within 2.5 km of Town Hall |
| `melbourne-rail-tram-0800.json.gz` | `melbourne-history-2026-12-07-0800.json.gz`, the same for Melbourne | the first 60 frames, and only the rows of `tv-gtfsr-metro-train` and `tv-gtfsr-tram` within 2 km of Flinders Street |
| `sydney-trains-ends-0800.json.gz`, `sydney-trains-ends-1700.json.gz` | `sydney-history-2026-12-07-0800.json.gz` and `-1700.json.gz`, the same recordings, of the hours from 8 am and 5 pm | all 240 frames of each, and in them only the rows of `tfnsw-trains` and `tfnsw-metro` within 4 km of Central, Bondi Junction and Cronulla stations, where Sydney Trains gives a train a new id |
| `sydney-trains-snapshots-0745.json.gz` | `sydney-snapshots-2026-12-08-0745.jsonl.gz`, the orchestrating session's snapshots of Sydney's store from 7:45 to 9:05 am on Tuesday 8 December 2026, a frame every 20 s (in `.geo/recorded/` of the plan's worktree) | all 240 frames, and in them every `tfnsw-trains` entity, of each its id, kind, label, place, report time and `props.line`: each report once, with the first and last frame it stood in (`trainFrames` in `tests/hour-round4.test.ts` reads the frames back) |
| `com-pedestrian-hourly-2026-09-25.csv` | the City of Melbourne's hourly pedestrian counts (`com-pedestrian-hourly`, CC BY 4.0), 7 December 2025 to 6 December 2026, as workstream C downloaded them (`.geo/melbourne/counts/dl/` of C's worktree) | the rows of 25 September 2026, the Friday before the AFL Grand Final, a public holiday with the parade through the city in the morning |
| `melbourne-2026-12-07-2300.json.gz` | the store of a local Melbourne server started on a spare port (8811) at 12:40 am on Tuesday 8 December 2026 and stopped soon after, as this workstream read it at 12:42 am (`/api/snapshot`): the City of Melbourne's pedestrian counters (CC BY 4.0) with their hour from 11 pm on Monday 7 December, its count lines, the City of Casey's street counters, and the weather (`weather-now`: the airport's METAR and Open-Meteo, CC BY 4.0) | the counters' entities with `props.quality` alone (no readings, no status words), and the weather reading; for `tests/hour.test.ts` and `tools/movement/sentence_examples.ts` |

A frame is `{t, rows}` as `server/src/core/db.ts` writes history: each row `[id, kind, lat, lon, alt, heading, speed, label,
color]`, with no props and no report time, and a speed of 0 where the feed gives none. Nothing in a kept row was changed.
The recordings carry vehicles' places only: no person, no fare card, nothing about who is aboard.
