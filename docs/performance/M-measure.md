# M. Measure: the benchmark

`?bench` flies a fixed route and ends on a report. The code is `web/src/engine/bench.ts` (flight, timings, simulated fleet), `web/src/ui/bench.ts` (panel, text) and `tools/dev/bench.mjs` (runner). Without `?bench` the page behaves as before: `BENCH` is null, and the hooks in `Engine.frame` are null checks.

## Using it

| address | does |
|---|---|
| `?bench` | the opening view and seven others spread, in ratio, from the nearest to the furthest; the device's guessed tier, held; 500 vehicles; about two minutes |
| `?bench=stops:3,hold:5` | three stops of five seconds: about 40 s. `stops:all` flies every view |
| `?bench=fleet:2000` | that many vehicles; `fleet:0` for none |
| `?bench=tier:low` | that tier, held |
| `?bench=auto` | the quality controller left on, its changes listed |
| `?bench=hour:20` | that hour of 18 March 2026; 10 unless given |

These combine with commas, and with `?perf=`: `?bench=tier:high,fleet:2000&perf=-name`.

    node tools/dev/bench.mjs "http://localhost:8821/?bench=stops:3,hold:5" --text
    node tools/dev/bench.mjs "http://localhost:8821/?bench&perf=none" "http://localhost:8821/?bench&perf=name" --n 3 --uncapped

In code: `lb.bench.report` is the report once the panel shows, `lb.bench.text` the same as text.

**GPU passes.** `import { gpuScope } from './bench.ts'`, then `const done = gpuScope('bloom'); …; done();` about what is drawn. A scope inside another takes its time out of the outer one's. Timer queries cannot overlap, so at the stops even frames are timed whole and odd frames by scope. `shadow`, `reflection` and `picture` (all of `Post.render`) are there already.

## What the numbers mean

- **Frame time** is the interval between frames, so on a 60 Hz display it is never below 16.7 ms. To see a gain above 60 fps use CPU and GPU time, or `--uncapped` and the interval. Uncapped, frames queue on the GPU and its time counts the queue (80 ms was read in a 16 ms frame), so leave the GPU column alone there.
- **CPU** is all script inside `Engine.frame`. Its four parts are `city.update`, the `onFrame` callbacks, shadow with reflection, and `Post.render`. The simulated feed's message once a second falls between frames, as a real one does, and shows only in the interval.
- **GPU** comes from `EXT_disjoint_timer_query_webgl2`, in effect Chromium only.
- **GPU time includes waiting for other programs' use of the GPU.** With the five sessions at work on this Mac (M1 Ultra), Fairy Bower Pool's median was 10.3 ms in one run and 33.6 ms in the next, same code. The runner makes its own flights take turns (`/tmp/living-bench.lock`), but it cannot see other browsers. Compare two settings in one alternating command with `--n 3` or more, and trust no difference smaller than the spread it prints.
- **Stops** are measured from when nothing in view is missing and the tile queue is empty: 2 s still, then circling at 8° a second. Circling brings in new tiles; the text report counts the frames drawn while some were missing. "In flight" is the 3 s of travel to each stop.
- **First view complete** is when `city.loadedOnce` turns true, the first frame with nothing in view missing. That leaves out trees and people, as the loading screen does.
- **Requests** include those the tile workers make. Each kind has megabytes over the network, nothing for what the cache held, and megabytes as sent.
- **In shader calls** is time blocked in compile, link and program queries. Drivers defer some of the work to the first draw, where it shows as CPU time.
- A run reads none of the visitor's saved settings and changes none.

## Collecting reports

"Send to the server" posts the report to `api/bench`, which appends it to `bench.jsonl` in the data directory. `GET api/bench` returns the lines to anyone. Both answer 404 unless the server runs with `BENCH=on`: it is a public write, so it is opt-in, as corrections are. A report is at most 16 kB, the file 4 MB.

## What a deploy must pass

The image is built without git, so the commit comes from the `COMMIT` variable; without it the report says `unknown`.

- `Dockerfile`, build stage, after `ARG CITY=sydney`: `ARG COMMIT=`; and the build line `RUN CITY=$CITY COMMIT=$COMMIT npm run build && npm prune --omit=dev`.
- `deploy/test/compose.yaml`: `args: { CITY: "${CITY}", COMMIT: "${COMMIT:-}" }`, and `BENCH: "on"` under `environment`.
- `deploy/test/push.sh`: `COMMIT=$REV` in the `export CITY=$C …` line.
