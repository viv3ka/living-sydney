# L. Loading

## Third piece, 24 December 2026: `hold` and `coarse` timed again on the merged branch, and the warm-up

On 067020d, with C's `peopleLean` in. Same machine; medians (least to most) in milliseconds from the page's first byte. "Default" is that branch's page with `-warm`.

### Two mistakes in the measuring, mended

- **Refused tiles.** The server allows one visitor 2,500 files at once and 60 a second after. A run asks for about 950, so from the third run or so on, tiles were refused, and the page asks again after 2 s: lifts fell into two groups 2 s apart, in every variant.
  Each run is now a visitor of its own (start the server with `TRUST_PROXY=proxy`) and `startup.mjs` says if any were refused. Of the tables below only the first piece's Sydney full link had any (10 of some 900 at most). `bench.mjs` flights from one address can meet the same limit.
- **"Blocked" missed work.** Chromium's long-task report leaves out work done in a promise's callback, as `Fleet.load`'s is. "Lost" below is counted from the frames instead: waits of 80 ms or more, less 50 ms each. The second piece's figures for blocking after the lift are therefore too low by `Fleet.load`, about 0.3 s, wherever `hold` was on without C's change to it.

### `hold` and `coarse` again

| | Sydney lift, full link | Sydney lift, 4G | whole, 4G | holes, 4G | Byron lift, 4G | whole, 4G | holes, 4G |
|---|---|---|---|---|---|---|---|
| default | 1491 (1436-1500) | 13263 (13227-13270) | 22730 | 18 | 7632 (7589-8334) | 9348 | 9 |
| `start,early` | 1425 (1404-1438) | | | | | | |
| `start,early,coarse` | 1417 (1387-1437) | 12695 (12601-12734) | 21800 | 0 | 6893 (6750-6901) | 8118 | 0 |
| `start,early,hold` | 757 (738-795) | 10828 (10735-10836) | 18745 | 18 | 6740 (6604-6779) | 7963 | 9 |
| `start,early,hold,coarse` | 736 (735-759) | 10870 (10863-10889) | 18152 | 0 | 6776 (6709-6792) | 7541 | 0 |
| with `warm` too | 675 (666-679) | 10863 (10860-10912) | | 0 | | | |

Byron on the full link: default 749 (738-808), `start,early` 667 (666-704), four 582 (576-595), five 505 (503-530). Sydney at /4 on the full link: default 5996 (5955-6278), `start,early` 5870 (5847-5992), four 2355 (2223-2359), five 2272 (2235-2297).

What `hold` costs now: one wait of 0.30 s between frames just after the lift in Sydney, all of it `Fleet.load` (none in Byron, which has no lines). In a scratch copy with `Fleet.load` taking its lines from `City.shapes()`, the longest wait after the lift was 0.1 s. The two seconds the second piece warned of are gone.

**Recommended:**
- `start`, `early` and `coarse` on by default together. The final picture is the same, the drawing lifts no later on any profile timed on this branch, and it lifts on no holes. Left off here, because they change the order things arrive in, and that is for the orchestrator to settle.
- `hold` is the largest single gain (half Sydney's lift on the full link, 2 s on 4G), but **Viveka should choose**: names, people and the lines vehicles run on come only once the first view is whole. Better after C's change to `Fleet.load`.

### `warm`, default on

Every program a tile, a vehicle, a mark or the weather is drawn with starts compiling at once (`compileAsync`; side by side where the browser has `KHR_parallel_shader_compile`), those of tiles, sky and sea before the first frame and the rest once what uses them is made. The first frame waits until the first lot are
ready, or 6 s; meanwhile tiles are asked for and built. P's `Cover.prepare` already does this for the full-screen passes. Nothing about the picture or the order of arrival changes, so it is on.

| | lift | ms waiting on programs after the first frame, to the lift | waits between frames before the lift ("lost") | longest |
|---|---|---|---|---|
| Sydney, full link, `-warm` | 1541 (1500-1550) | 86 | 305 | 355 |
| `warm` alone | 1391 (1388-1412) | 38 | 257 | 307 |
| `start,early,hold,coarse`, -warm, main thread /4 | 2355 (2223-2359) | 83 | 1003 | 911 |
| and `warm`, main thread /4 | 2272 (2235-2297) | 37 | 90 | 101 |

At /4 on its own it changes nothing measurable (5866 against 5887). Part of the fall in "lost" is that the first frame now comes after the page's own scripts have run, so a wait that stood between two frames stands before the first.

In M's benchmark (three stops, one run each, the four other switches on): programs compiled at the first view 12, then 31; in all 33, then 46; time in shader calls 537 ms, then 183. The longest task does not shrink (245 and 252 ms): it is the page's modules being
run, below. The 13 more programs are ones this flight never draws. The people's are still compiled when first drawn: their materials are not given out by `people.ts` (C).

**A first draw with each program was not added.** Each program's first draw was logged against the frames, and no wait followed one. That is Metal; Direct3D, where compiling is slower and the gain should be greater, was not tested, nor any phone.

### What is left on the main thread before the lift

About 250 ms (at full speed) running the page's modules, before anything is drawn: ship models about 50 (C), the engine 54, the near trees' meshes 30, the rest three.js and the UI. Then `RoadIndex`, 45 (`lanes.ts`, unowned).

Checked: `bench.mjs --pictures`, `perf=none` against the new default and against all five switches, both cities, three views by day and night: the same pictures. `npm run typecheck` and `npm test` pass.

Next: Brotli and versioned `meta.json`, then the HTTP/3 note; then splitting the entry chunk, for those 250 ms.

## Second piece, 24 December 2026: what blocks the page, what the first view can wait for, coarse first

Same machine and method as the first piece, below. Cities: Sydney 37b4dc7c9f, Byron 0bbd169873. All of it is behind switches that are **off by
default**, since each changes the order things arrive; the one to try is `?perf=start,early,hold,coarse`.

Seconds from the page's first byte, medians of three interleaved runs (full ranges in brackets for the lift). "Holes": far tiles in view not yet there when the
drawing lifts.

| city, profile | | drawing lifts | holes | first view whole | longest task before the lift | blocked before the lift |
|---|---|---|---|---|---|---|
| Sydney, 4G | `none` | 13.7 (13.4-13.7) | 18 | 22.7 | 0.80 | 1.5 |
| | `start,early` | 13.6 (13.5-13.9) | 18 | 22.5 | 0.79 | 1.6 |
| | `start,early,hold` | 10.8 (10.7-10.8) | 18 | 18.7 | 0.29 | 0.3 |
| | all four | 10.9 (10.8-10.9) | 0 | 18.1 | 0.27 | 0.2 |
| Sydney, 4G, main thread /4, phone size | `none` | 20.8 (19.6-20.9) | 8 | 30.3 | 3.46 | 8.1 |
| | all four | 11.8 (11.8-11.8) | 0 | 13.8 | 1.06 | 1.1 |
| Sydney, full link | `none` | 3.6 (3.4-3.8) | 0 | 3.6 | 0.83 | 1.9 |
| | all four | 0.9 (0.9-1.7) | 0 | 0.9 | 0.30 | 0.3 |
| Sydney, full link, main thread /4 | `none` | 12.3 (12.0-12.4) | 18 | 22.8 | 3.51 | 9.0 |
| | all four | 3.0 (2.9-3.1) | 0 | 3.0 | 1.18 | 1.3 |
| Byron, 4G | `none` | 7.6 (7.6-7.6) | 9 | 9.3 | 0.25 | 0.2 |
| | `start,early` | 6.8 (6.7-6.9) | 9 | 8.4 | 0.26 | 0.2 |
| | all four | 6.8 (6.7-6.8) | 0 | 7.6 | 0.26 | 0.2 |
| Byron, full link | `none` | 0.87 (0.86-0.90) | 0 | 0.87 | 0.25 | 0.2 |
| | all four | 0.65 (0.65-0.67) | 0 | 0.65 | 0.27 | 0.3 |

With the main thread slowed the page may also step its quality tier down while it loads, so the "whole" view there can be of a lower tier; the lift is the surer number.

### The blocked main thread, piece by piece

`node tools/dev/blocked.mjs` takes a V8 profile and cuts it into tasks (from an unminified build, else the names are lost). Sydney, `?perf=none` to the lift: nine
tasks of 50 ms or more, 3.7 s in them with the profiler's own cost.

| ms | what | whose |
|---|---|---|
| 1935 | `People.schoolOf`: every walking stream against every school in the city, on each people tile as it is built. **This is most of the 0.8 s task.** Only a school within 400 m changes the answer | C (`people.ts`); fix sent |
| about 300 | the rest of building people tiles (`plan`, `peakOf`, densities) | C |
| 293 | `Fleet.load`: `shapes.json` parsed, 217 of it in `busLine` | C (`fleet.ts`); helper below |
| 298 | the page's modules as they are first run: ship models about 100, the engine 53, the near trees' meshes 30 | C, and mine to split |
| 133 | `Fleet.liftDecks`, with 67 in `City.deck` | C |
| 113 | first use of programs (uniform queries, which wait for the link) | mine, the warm-up |
| 65 | the heights, off the thread with `start` | done |
| 44 | `RoadIndex` | unowned (`lanes.ts`) |

At /4 the same shape: `schoolOf` 5.7 of 11.8 s.

**Holding the people back moves that work, it does not remove it.** With all four switches on the full link, blocking after the lift, during the opening flight, rises from 0.6 s to 2.0 s
(longest task 0.13 s to 0.62 s). In a scratch copy with C's two files changed as below, it fell to 0.08 and 0.43 s in two runs, and before the lift it stayed at 0.3 s. A
third run was thrown out: another program had answered on its port. **So C's fix should be merged before, or with, `hold` being made the default.**

For C, in `Fleet.load`: `const d = await this.en.city.shapes()` gives `rail` and `bus` with each line's points ready (`p`, `dir`, `kerb`), fetched, parsed, despiked and
rounded in a tile worker (`web/src/engine/shapes.ts`). Make a `Path` of each and set its `kerb`; the rest of `load` stands. `tests/shapes.test.ts` holds it to
`Fleet.load`'s own result, to the bit, over Sydney's file. Nothing calls it yet.

### The switches

- `hold`: `shapes.json`, then `places.json`, then the people's code, files and tiles, are asked for one after another once the first view is whole, or after 30 s if it is not. Until then vehicles have no lines
  to run on, places no names, and nobody walks; on 4G that is some seconds after the drawing lifts. **Something a visitor can see**, for Viveka to judge.
- `coarse`: every far tile in view is asked for before any near one; near ones by distance, those near the middle of the screen sooner. Where the full buildings are wanted the middle level is no longer fetched too. A download nothing has wanted for 30 frames is stopped.
  Tiles out of view are fetched at low priority; the relay's server shows no effect from that, and what the live proxy does with it is not known.

### What each takes off the path (Sydney, 4G, requests begun by then)

| | to the lift | to the first whole view |
|---|---|---|
| `none` | 14.8 MB, 80 requests | 24.4 MB, 233 requests |
| `start,early` | the same bytes; the shore no longer waits for the heights, the tiles no longer wait for either, nor for their worker's script: three waits in a row fewer | the same |
| `hold` | -3.0 MB, -8 (shapes 1.26, people 1.07, places 0.82, less what comes in their place) | -4.0 MB, -25 |
| `coarse` | +0.4 MB, +1: far tiles in place of near ones, so no holes | -0.2 MB, -15 (middle buildings -0.76, a wider far ring +0.36) |

What is left to the lift is 12.2 MB, of which `height.bin` is 4.9.

### Checked

The picture against `?perf=none`, at three views of each city with the clock stopped: the same tiles drawn, and pixels no more different than two loads of the old page (Sydney's 60 km view had 6 pixels off
by up to 10 where the old page had none). 24 jumps across Sydney with every tile delayed 0.7 s stopped 297 downloads, and a second such run 494: none failed, none was lost.
`npm run typecheck` and `npm test` pass.

### Next, as it stood then

1. Brotli for what the server sends. Measured at quality 11 against today's gzip: `shapes.json` 1.26 to 0.70 MB, `meta.json` 0.40 to 0.22, `shore.bin` 0.32 to 0.15, `places.json` 0.82 to 0.62, `height.bin` 4.92 to 4.57; tiles about a tenth. zstd at 19 is behind Brotli on every file.
2. `height.bin` is the largest thing left: a coarse grid first and the fine one after, or a better predictor in the bake (B).
3. Versioned `meta.json`; the HTTP/3 note.

## First piece, 24 December 2026: the start-up files together, heights in a worker

Machine: Apple M1 Ultra, 128 GB, macOS, Chromium 1228 (Playwright) headed through ANGLE Metal, 1600×900 at 1x unless said.
Other sessions were working on the same machine, so runs are interleaved and the least and most are given with each median.
Cities: Sydney 37b4dc7c9f and Byron 9d8ec0e93a, all live feeds off.

### How it is measured

`node tools/dev/startup.mjs [--net=4g] [--cpu=4] [--runs=5] [--until=lift|complete|settled] [variant ...]`: a fresh browser and an empty
cache each run, reached over HTTP/2 as the live site is, through a relay in the script that shapes the whole connection.
Chromium's own network throttle was not used, because it is set per target and tiles are fetched in workers. `4g` is 9 Mbit/s with a 170 ms
round trip. `--cpu=4` slows the main thread fourfold and **not** the workers, so it flatters work moved to a worker.

- **first**: first draw to the canvas (under the loading drawing). **land**: first city tile built.
- **lift**: the loading drawing goes: the first view whole, or 6.5 s passed and 45 tiles in (15 s after start-up at most).
- **complete**: the first view whole. **blocked**: main-thread task time over 50 ms, summed, before the lift.

### Baseline (the page at 1457eac, unchanged) and the two switches

Milliseconds from the page's first byte, median (least to most). `base` is the untouched code on its own server; `?perf=none` on the new
build was run beside it on the full link and matched it (lift 4328 against 4310, first 1262 against 1237, there from navigation).

| city, profile | variant | first | land | lift | blocked |
|---|---|---|---|---|---|
| Sydney, full link, 5 runs | base | 502 (492-514) | 974 (633-984) | 3511 (3440-3555) | 1884 |
| | `start` | 481 (469-504) | 563 (553-578) | 3492 (3457-3624) | 1856 |
| | `start,early` | 333 (322-346) | 586 (578-599) | 3600 (3520-3660) | 1988 |
| Sydney, full link, main thread /4, 3 runs | base | 1974 (1887-2071) | 4014 (3664-4030) | 11954 (11421-12134) | 8609 |
| | `start` | 1747 (1633-1799) | 1936 (1809-1981) | 11973 (11419-12456) | 8924 |
| | `start,early` | 1267 (1253-1306) | 1877 (1817-1899) | 8450 (8416-8709) | 6092 |
| Sydney, 4G, 4 runs | base | 6250 (6242-6281) | 9000 (8973-9055) | 13250 (13235-13263) | 1536 |
| | `start` | 6038 (6005-6061) | 7429 (7217-7726) | 13344 (13294-13474) | 1568 |
| | `start,early` | 1098 (1082-1112) | 7307 (6618-7977) | 13821 (13474-14083) | 1684 |
| Sydney, 4G, /4, 390×844 at 3x, 3 runs | base | 7421 (7339-7522) | 11418 (11269-11563) | 19964 (19103-20536) | 7739 |
| | `start` | 7015 (7009-7174) | 10680 (10498-10792) | 19543 (19353-20097) | 8383 |
| | `start,early` | 1933 (1912-1935) | 9430 (8544-10693) | 20709 (12763-21063) | 7592 |
| Byron, full link, 3 runs | base | 519 (515-553) | 631 (626-654) | 877 (872-902) | 256 |
| | `start` | 484 (476-505) | 565 (558-588) | 807 (774-839) | 256 |
| | `start,early` | 325 (323-328) | 596 (575-596) | 790 (762-793) | 306 |
| Byron, 4G, 3 runs | base | 5966 (5960-5982) | 6456 (6441-6475) | 7663 (7565-7710) | 241 |
| | `start` | 5749 (5744-5762) | 6063 (6026-6213) | 7226 (7053-7255) | 236 |
| | `start,early` | 918 (878-924) | 5916 (5905-5921) | 6842 (6780-6899) | 288 |

On the full link the first view is whole when the drawing lifts. On 4G it is whole later: Sydney base 22665 (22661-22671); Byron base 9244
(9215-9280), `start` 8892 (8686-8972), `start,early` 8416 (8263-8424). Sydney's `start` was not timed that far after its last change.
Sydney's base, to the end of the opening flight on the full link, moves 55 MB in 954 requests.

**What the visitor sees is the lift.** Byron's comes sooner with each switch, 0.8 s with both on 4G. Sydney's does not move with `start`
(0.1 s later on 4G, small but in every run); `start,early` brings it 3.5 s sooner with the main thread slowed and 0.6 s later on 4G. The land is
ready sooner in every case.

### The switches

- `start`, **default off**, though it gives the same picture: ahead for Byron, even for Sydney, 0.1 s behind there on 4G. `height.bin`, `shore.bin` and `trees.json` are asked for as soon as the script runs, not after `meta.json` and,
  for the shore, after the heights. The server writes the city's version and grid into the page (`<meta name="city-start">`) so their
  addresses are known; if `meta.json` then names another version they are asked for again by that one. The heights are decoded in a tile worker into the texture's own half floats
  and transferred. In Node on this machine the decode takes about 55 ms the old way and 45 ms the new (one old run took 267 ms); what matters is that it is off the main thread.
- `early`, **default off**, since it changes the order things are asked for, and it is behind for Sydney on 4G. The frame loop starts at once, so the sky, sea and post
  programs compile while files arrive, and tiles are asked for as soon as `meta.json` is read. Nothing is built and the drawing cannot
  lift until the land is in.

Checked: `tools/dev/samepicture.mjs` stops the clock and compares three views. Heights, height texture and shore are the same bytes, the same
tiles are drawn, and the pixels differ no more than two loads of the old page differ from each other (a few hundred of 921,600 at
most; the largest difference seen was 24 levels of 255, on 107 pixels at 60 km, where the old page differed from itself on 104 by up to 15). `tests/heights.test.ts` holds the worker's half floats to three.js's for every int16.

### The audit, checked

- True: the four fetches in turn, the heights walked on the main thread, the loop started last, no abort, `shapes.json` parsed on the page.
- The `meta.json` preload is used: one request, not two, although the fetch is `no-cache`.
- 27 programs link by the end on the full link and 22 before the lift, not 40. Time inside the GL compile and query calls is only
  about 130 to 190 ms, yet one task of 0.8 s (3.4 s at /4) follows the first tiles. Its cause is not yet known. Byron's longest is 0.25 s.

### What holds the lift

- **On 4G, bytes.** 14.8 MB arrive before it, which is 13 s at 9 Mbit/s: `height.bin` 4.9, ground 2.8, `shapes.json` 1.3, people 1.1,
  buildings 1.0, `places.json` 0.8, far ground 0.7. Reordering start-up cannot help; sending less before the lift can. `shapes.json` and
  `places.json` are 2.1 MB, nearly 2 s, and the first view needs neither to be whole.
- **On a fast link, the main thread**: 1.8 s of blocking (8.6 s at /4) in the 3 s before it.

### Tried, and changed

Fetching `height.bin` inside the worker: its request waited on the worker's own script, about 0.5 s later on 4G. The page fetches it now
and hands the bytes over. Then making the workers only when the heights had come: the decode waited a round trip for the script, and
the lift was 0.6 s later on 4G. The workers now begin with the fetches.

`npm test` has two failures that the untouched code has too: `byron.json` has no share card or poster (tests/city.test.ts) and no bird
calendar (tests/calendar.test.ts).
