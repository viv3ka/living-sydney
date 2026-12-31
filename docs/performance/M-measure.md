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

**Switches.** `?perf=?` lists every declared switch with its note, to set and reload with, or to fly the benchmark with; the report has a button to it. A switch declared in code that loads later joins the list as it comes. A name in `?perf` that no switch has is noted in the report, since a server still on an old build would otherwise pass its numbers off as the switch's.

**GPU passes.** `import { gpuScope } from './bench.ts'`, then `const done = gpuScope('bloom'); …; done();` about what is drawn. A scope inside another takes its time out of the outer one's. Even frames are timed whole and odd frames by scope. On Metal scopes are not timed at all: see GPU below, and use `tools/dev/passes.mjs cost` there.

## The same picture?

    node tools/dev/bench.mjs --pictures "http://localhost:8821/?perf=none" "http://localhost:8821/?perf=name" [--stops 3] [--hours 13,21] [--tier high] [--out folder]

It draws the flight's views with every clock stopped, the vehicles laid out afresh and the random numbers begun again, and compares them pixel by pixel, with the tiles drawn and the land's heights. The first address is loaded twice, for the control. By day the scene flickers of its own: 5,670 of 1.44 million pixels at Cape Byron, by at most 4 levels of 255; by night the control was 0. It exits with 1 when the pictures differ by more than twice the control and 20 pixels.

Tried on Byron with `start`, which should match and did, and on Sydney with `oneTri`, which should not and did not: 357 pixels against a control of 60 by day, 86 against 0 by night. It takes the place of `tools/dev/samepicture.mjs`, whose method it keeps. `tools/bake/same_picture.mjs` stays: it exchanges the tiles of two bakes on one page, which this does not do. Both addresses must serve a build with `?bench=pictures`.

## What the numbers mean

- **Full speed** is what a frame takes with frames drawn one after another as fast as they go: the longer of its script and its GPU time, or near it. At the end of each stop seven rounds are drawn, each timed as five frames less one, over four, with the GPU's queue emptied by reading a pixel back. It needs no timer queries, so it works on phones and in Safari and Firefox, and it is the number to compare devices and switches by.
- **CPU** is all script inside `Engine.frame`. Its four parts are `city.update`, the `onFrame` callbacks, shadow with reflection, and `Post.render`. The simulated feed's message once a second falls between frames, as a real one does, and shows only in the interval.
- **Frame time**, the interval between frames, is never shorter than the display's. The display's rate is measured after the flight, with nothing being drawn. Where a stop's median is at that rate and its p95 within a fifth of it, the stop is marked held, and the report leads with CPU and full speed.
- **GPU** comes from `EXT_disjoint_timer_query_webgl2`. The report says which of three it is: unavailable (Safari, Firefox); whole frames only and reading high (Chromium on a Mac, where a query spans its command buffer's life, other work and waiting included: `P-pixels.md`); or whole frames and scopes.
- **Every time here swells while other programs use the machine.** Fairy Bower Pool's GPU median was 10.3 ms in one run and 33.6 ms in the next, same code. The runner's flights take turns with each other and with `passes.mjs` (`/tmp/living-bench.lock`), but cannot see other browsers. Compare settings in one command with `--n 3` or more, and trust no difference smaller than the spread it prints.
- **Stops** are measured from when nothing in view is missing and the tile queue is empty: 1.5 s still, then circling at 8° a second. Circling brings in new tiles; the text report counts the frames drawn while some were missing. "In flight" is the 3 s of travel to each stop.
- **First view complete** is when `city.loadedOnce` turns true, the first frame with nothing in view missing. That leaves out trees and people, as the loading screen does. **First frame** is the first drawn, which under `?perf=early` is sky and sea.
- **Requests** include those the tile workers make. Each kind has megabytes over the network, nothing for what the cache held, and megabytes as sent.
- **In shader calls** is time blocked in compile, link and program queries. Drivers defer some of the work to the first draw, where it shows as CPU time.
- A run reads none of the visitor's saved settings and changes none.

## Collecting reports

"Send to the server" posts the report to `api/bench`, which appends it to `bench.jsonl` in the data directory. `GET api/bench` returns the lines to anyone. Both answer 404 unless the server runs with `BENCH=on`: it is a public write, so it is opt-in, as corrections are. A report is at most 16 kB, the file 4 MB.

The commit comes from git at build, or from the `COMMIT` variable where there is none, as in the Docker image; `deploy/test/push.sh` passes it.
