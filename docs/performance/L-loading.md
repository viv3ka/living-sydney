# L. Loading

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

### Next

1. Find the 0.8 s task, then warm programs and budget uploads.
2. Hold `shapes.json`, `places.json` and people tiles until the first view is in; coarse first; abort stale requests.
3. A smaller `height.bin`, or a coarse one first (the bake's side is workstream B's).
4. Split the entry chunk; Brotli for the large JSON; versioned `meta.json`; the HTTP/3 note.
