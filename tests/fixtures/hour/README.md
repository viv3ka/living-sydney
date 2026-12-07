# The present hour's fixtures

Cut by `tools/movement/hour_fixtures.ts` for `tests/hour.test.ts` (workstream L). Nothing was fetched to make them.

| File | Cut from | What was kept |
|---|---|---|
| `sydney-rail-0800.json.gz` | `sydney-history-2026-12-07-0800.json.gz`, the orchestrating session's recording of Sydney's server from 8 am on Monday 7 December 2026 (in `.geo/recorded/` of the plan's worktree) | the first 60 frames (15 minutes), and in them only the rows of `tfnsw-trains`, `tfnsw-metro` and `tfnsw-lightrail` within 2.5 km of Town Hall |
| `melbourne-rail-tram-0800.json.gz` | `melbourne-history-2026-12-07-0800.json.gz`, the same for Melbourne | the first 60 frames, and only the rows of `tv-gtfsr-metro-train` and `tv-gtfsr-tram` within 2 km of Flinders Street |
| `com-pedestrian-hourly-2026-09-25.csv` | the City of Melbourne's hourly pedestrian counts (`com-pedestrian-hourly`, CC BY 4.0), 7 December 2025 to 6 December 2026, as workstream C downloaded them (`.geo/melbourne/counts/dl/` of C's worktree) | the rows of 25 September 2026, the Friday before the AFL Grand Final, a public holiday with the parade through the city in the morning |

A frame is `{t, rows}` as `server/src/core/db.ts` writes history: each row `[id, kind, lat, lon, alt, heading, speed, label,
color]`, with no props and no report time, and a speed of 0 where the feed gives none. Nothing in a kept row was changed.
The recordings carry vehicles' places only: no person, no fare card, nothing about who is aboard.
