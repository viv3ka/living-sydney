# Q. Falling back and stepping up: hand-over

Workstream Q of `docs/ACTIVE_TRAVEL_PLAN.md`, on branch `claude/active-travel-q-quality-3b14c5` (from `148a584`). Nothing
is pushed, merged or deployed. Sydney is unchanged.

A count that is missing or impaired is no longer shown as a count. The counter keeps its place and shows the usual for
the hour from the counts table, labelled as the usual, with why and since when. It shows its counts again by itself once
three hours running have qualified. C's withholding of the count lines gives way to this: the lines stay on the map,
each as its usual, and the Sources panel says the feed is impaired and since when, without the source failing.

## What was built

- **`shared/movement/quality.ts`**, the judgement, pure (no clock, no network):
  - `step(prev, verdict)`: a standing (`counted`, `impaired`, `missing`; since, why, run) moves on by one hour.
    - A failing hour steps it down at once.
    - Three hours running that qualify step it up.
    - An hour of a feed between the two thresholds (`short`) breaks the run.
    - An hour too quiet to tell (`holds`) leaves everything as it was.
    - An hour judged twice counts once.
  - `judgeCounter(hours)`, for one counter:
    - It fails when it has sent nothing (missing) or zeros (impaired) through hours whose usual adds to 100 people.
    - It also fails, impaired, when it has counted the same number five hours running where at least 10 usually pass.
    - It is never judged by how far below its usual it is. That was tried, and it stepped good counters down 17 to 67
      times a counter-year: the means of event places (Birrarung Marr, the river's bridges) swing too far.
  - `judgeFeed(hour)`, for a whole feed, by its hour's share of the usual summed over its counters:
    - It fails under 12.5% (missing at 0), qualifies at 40%, and falls short between.
    - It holds when the usual adds to fewer than 100 people.
    - `staleFeed` is a feed with nothing newer than it should have.
  - `whyWords`, `standingWords`, `when`: the words, in the city's clock ("Impaired since 2 pm on 18 November: …").
  - `shownAs(counter, feed)`: a counter is shown as its feed while the feed is down.
  - `forField(entities)`: for L (below).
  - `RULE` carries the thresholds, with the measured figures beside each.
- **`server/src/adapters/roads/_quality.ts`**, what the three adapters share:
  - the usual from `counts.json` (`tableUsual`, `countsTable`);
  - the standings kept between runs (`kept`, `keep`: the adapter's SQLite store, key `quality`, thirty days);
  - `usualEntity`, the entity a counter becomes while it is not counted;
  - `feedNote`, the words for the Sources panel.
  - The city's kind of day and hour are now remembered by the hour: `cityOffsetMs` formats with `Intl` on every call,
    and a replay asks millions of times.
- **The count lines** (`melbourne-counts.ts`):
  - `judgeLines` judges the feed and every line each hour; `stepLines` steps the standings without making entities.
  - The feed sums the lines that sent a row in the day before.
  - A line is judged by the modes it has a usual for. A road line with a usual for riding only is judged by its riders:
    line 58256's cyclists stuck at 44 while its walkers varied.
  - A server starting without its store replays the archive (this month and last) to know when a fault began, through
    `replayLines`. Two months replay in about 1.4 s; reading them takes about as long again. Each line's geometry is now
    parsed once, not once per row.
  - The live poll judges its newest hour. Three hours with nothing newer is the feed gone quiet (missing); the replay
    finds it so at the second hour without a row, as the poll would.
  - `holdBack`, `shareOfUsual` and `HOLD` are gone.
- **Casey's street counters** (`judgeCasey`):
  - The feed is the channels with an Active row this hour.
  - A channel the table knows keeps its place while it sends nothing.
  - A channel whose newest row is Deactivated leaves the map, as before.
  - Once a day the adapter asks for each channel's newest row marked Active, so that a channel silent for weeks says
    since when.
- **The City's pedestrian counters** (`judgePedestrians` in `melbourne-sensors.ts`):
  - Each counter and the feed are judged on the newest clock hour.
  - A table two hours behind no longer fails the source: every counter shows its usual, missing since the table's newest
    minute.
  - A counter silent longer than the table's window (about sixteen hours) is said to be silent "since at least" the
    window's oldest hour.
- **The Sources panel:**
  - `SourceHealth.note` (`shared/model.ts`) and `ctx.note()` (`core/adapter.ts`).
  - The runtime keeps the note with a slow source's last output, so a restart shows it at once.
  - The page knows no `note` yet, so `/api/sources` gives it in `error` while the source succeeds (`main.ts`,
    `sourceHealth`). The panel then reads "ok: Impaired since …".
- **`registry/melbourne/roads.json`**: the three records' limitations describe the step down and up.
- **Tools:**
  - `tools/movement/quality_measure.py` prints every figure below from the archives.
  - `tools/movement/quality_replay.ts` (run with `CITY=melbourne`) replays the archive through the adapter, checks what
    Q was asked to show, and with `--write` cuts the fixtures.
- **Tests:**
  - `tests/quality.test.ts` (41), on fixtures cut from the real archives: `count-lines-feed.json`,
    `count-lines-fall.csv`, `count-lines-places.json`, `count-line-58256-stuck.csv`, `com-pedestrian-silent-56.json`
    and `casey-pedestrian-last-active.json`, each marked in `tests/fixtures/melbourne/README.md`.
  - C's hold-back tests in `tests/counts.test.ts` are kept in their new form: the feed steps down on the same hour, the
    lines go on as their usual, the Sources panel's words fit in 220 characters, a whole hour shows the lines again from
    a cold start, and one whole hour after the fall is not enough.

## The rule, and what it rests on

Measured with `python3 -I tools/movement/quality_measure.py .geo/melbourne/counts/dl/tac
.geo/melbourne/counts/dl/q/com-pedestrian-hourly-all.csv`. The sources:

- the count lines' monthly archive, November 2025 to 7 December 2026: 9,590 hours, 224 lines;
- the City's hourly pedestrian table, 7 December 2024 to 5 December 2026: 102 counters, 100 of them in the counts table;
- the usual as the adapters take it: `counts.json`'s mean for the kind of day and hour, where six such days lie behind it.

| | Figure | What the rule does with it |
|---|---|---|
| Count lines, ordinary days before the fall | 8,810 hours; lowest 0.236; 7 under 0.30; 99.2% at or above 0.40 | `low` 0.125 steps none of them down. The 7 hours under 30% are all quiet times: 1 am on 17 November 2025, 8 am on 31 December and 2 January, 11 pm on 2 March, 8 pm on 11 July, and 8 am and 2 pm on 25 October. They fall short and do nothing while the feed is counted. |
| Count lines, public holidays before the fall | 336 hours; lowest 0.140 (8 am on New Year's Day 2026); 5 under 0.20 | No holiday steps the feed down, so the adapters need no list of holidays: a holiday is compared with a working day. |
| Pedestrian counters as a feed, two years | lowest 0.271 on an ordinary day, 0.163 on a holiday (8 am on New Year's Day 2025) | The same. The second 2 am of April, which the hourly table leaves without a row of its own, is left out. |
| Count lines since the fall | 444 hours; the first (2 pm on 18 November) 0.089; median 0.077; 36 hours at or above 0.125 | Steps down on the first. The 36 fall short and keep it down. |
| Hours since the fall at 30% or more | 1.053 (5 pm, Thursday 19 November), 0.326 (11 pm, Friday 4 December), 1.043 (10 am, Saturday 5 December) | Two qualify and one falls short, never three running: the feed stays down. |
| Whole hours with no row from any line | 33 hours from 11 pm on 21 February 2026; three single hours | The feed is missing from the second; after the 33 it counts again on the first whole hour (1.01), at 8 am on 23 February, as it was only late (the review of 8 December, finding 6). A single hour without a row does nothing, as in the poll. |
| Silences of 100 usual people, a counter-year | pedestrian counters 9.4 (1,833 in 195.6 counter-years; 1,246 on five counters with nightly gaps: 37, 140, 161, 48, 142); count lines before the fall 11.5 (1,765 in 153.9 line-years; 648 on ten of 216 lines) | Each steps that counter down until it counts three hours running. At 50, 200 and 400 people: pedestrian counters 13.5, 6.6, 4.0; lines 19.5, 7.4, 4.6. |
| The same count hour after hour, where 10 or more usually pass | pedestrian counters: runs of 4 eleven times, never 5; count lines: 6 × 1 (line 44864), 5 × 44 (58256, its cyclists), 5 × 1 (46418) | `stuck` 5 catches the three lines and none of the pedestrian counters. |
| A counter counting again within a day of a silence, then silent again | 1,034 times; under three hours in 110 (71 one hour, 39 two) | `run` 3 keeps those 110 down. The many that count half a day between nightly gaps still come back each day. |

Replayed through the adapter (`CITY=melbourne npx tsx tools/movement/quality_replay.ts …`), the archive gives:

- **The feed:** counted from 1 November 2025; missing at midnight on 22 February 2026, since 11 pm on the 21st; counted
  at 8 am on 23 February; impaired from 2 pm on 18 November 2026, since then, to the archive's newest hour, 1 am on 7
  December.
- **Each line before the fall:** 1,805 step-downs (1,714 silent, 88 counting nobody, 3 stuck) and 1,784 step-ups.
- **At the newest hour:** 196 lines counted on their own and 23 down on their own, all shown as their usual while the
  feed is down.

## Verified, and how

- **October to December 2026:** the feed first steps down on the hour from 2 pm on 18 November and is impaired since
  then at every hour to 7 December. That hour is judged at the first poll after it (the lines come about 1 h 18 min after
  their hour ends). Before it, the feed never stepped down. Checked twice:
  - in the replay tool, through the adapter's own `replayLines`, on the whole archive;
  - in `tests/quality.test.ts`, on the feed's hours cut from it.
- **A recovery:** after February's 33 hours without a row the feed counts again on the first whole hour, as it was only
  late (replay and test; the run of three before the review of 8 December).
- **The afternoon of the fall, through the adapter on every line's real rows:**
  - at 1 pm the feed is counted and over 150 lines may bend the field;
  - at 2 pm the feed is impaired and every line shows only its usual, with the words below;
  - `forField` gives every line trust 0 and names the feed.
- **A stuck line:** line 58256 steps down on the fifth hour of 44, at 9 pm on 10 October 2026, stuck since 5 pm.
- **One counter alone:** pedestrian counter 56 (Lonsdale St – Elizabeth St North) sent nothing from 11 am to 8:59 pm on
  Saturday 11 July 2026.
  - It steps down at 11 am, missing.
  - Every counter that wrote through those hours stays counted, and so does the feed.
  - It steps up at 11 pm, the third hour it counted again, and not at 9 or 10 pm.
- **Quiet feeds:** a table gone quiet shows every pedestrian counter as its usual, and a count-line feed gone quiet shows
  every line so. The counters keep their own standings meanwhile.
- **Kept between runs:** the standings round-trip through the store; a store that cannot be read starts afresh.
- **Tests:** `npm run typecheck` is clean. `npm test` passes 278 with 77 skipped, and `CITY=melbourne npm test` 330
  with 46 skipped. `SYDNEY_SOURCES` in `tests/city.test.ts` is unchanged.
- **Probes**, once each, on the evening of 7 December 2026 (`CITY=melbourne npm run probe -- '^id$'`), all ok:
  - `com-transport-activity-counts`: started without a store, read the archive and found the feed "Impaired since 2 pm
    on 18 November". All 200 lines are shown as their usual (basis `estimated`).
  - `com-pedestrian-past-hour`: 100 counters, all counted.
  - `casey-pedestrian-hourly`: two channels counted. Five that the table knows are shown as their usual:
    - Web Street South since 5 am on 10 November;
    - Westpac Bank since 11 pm on 17 November;
    - Cranbourne High Street, Middle East Side, since 2 am on 8 October;
    - Rebound Ct since at least 10 pm on 5 December;
    - Comm Bank, "no count for this hour yet".
  - The daily since-query was added after the first Casey probe and run once more live through the same poll; that is
    where the five sinces come from.

## Not verified

- **Whether a line's silence is a fault or a quiet street.** The usual is a mean, and a line whose mean is lifted by
  rare events can count nobody on an ordinary evening while its mean says 100 people would have passed. The rates above
  (9.4 and 11.5 a year) are what the rule does, not how many were faults.
- **Whether a count line with no row counted nobody or sent nothing.** C read it as nobody. Q's words say "no count
  since …", true either way. Such a line is shown as missing, not impaired.
- **The cold start on the server:** about 3 MB downloaded and a few seconds of work, once, when the store is empty.
  Timed on this Mac only.
- **The Sources panel's "ok: Impaired since …":** read from the page's code, not seen in a browser.
- **The repeated 2 am in April:** the live pedestrian table is by the minute, and whether it has the same gap in that
  hour is not known.
- **Holidays:** compared with a working day. On the count lines' public-holiday hours before the fall, 0.140 is the
  lowest, close above 0.125. A holiday quieter than any in the archive could step the feed down for a day; it would
  come back three hours after the streets fill.
- **Sydney:** its adapters were not changed, so nothing there was replayed.

## What a visitor sees differently

**On the map:** nothing new. A counter that is not counted stands where it stood, with the same walking icon.

**In its panel**, for a count line while the feed is down:

> **Count line, Queens Bridge St, Path**
> Usual walking, weekdays 9–10 pm: 286 people · Usual riding, weekdays 9–10 pm: 23.7 people · On: path
> Status: The usual for this hour, the mean of 184 weekdays. The City of Melbourne's count lines have been impaired since
> 2 pm on 18 November: the hour from 9 pm held 9% of the usual count.
> **Estimated** · 1 h ago · City of Melbourne transport activity counts (AI road survey sensors)

Before, the lines were not shown at all.

For a pedestrian counter that has gone silent:

> Usual, Saturdays 3–4 pm: … people
> Status: The usual for this hour, the mean of 48 Saturdays. Missing: no count since 11 am, a span that usually sees
> about 4,368 people.

After a day the count of people is dropped: "Missing: no count since 5 am on 10 November."

**In the Sources panel**, for the count lines: "Impaired since 2 pm on 18 November: the hour from 9 pm held 9% of the
usual count. Each line shows its usual for the hour until three hours running reach 40% of it." Before, it was an
error, and the lines were withheld. (These are the words since the site's words of 8 December and the review below.)

## Words the contract should gain

Proposed for `shared/movement/shapes.ts` and `validate.ts`, which Q did not edit.

- **`CounterQuality`, the counter entity's `props.quality`:**

  ```ts
  { state: 'counted' | 'impaired' | 'missing'; since?: number; why?: string;
    walk?: [count: number | null, usual: number | null]; ride?: [...];
    feed: { id: string; name: string; state: …; since?: number; why?: string } }
  ```

  - The count is null whenever the counter is not counted; the usual is `counts.json`'s for the hour.
  - The contract should say a counter entity whose `basis` is not `observed` carries no count in its readings: only
    readings named "Usual …".
- **`SourceHealth.note`:** words on a source that succeeds but whose data is impaired or missing; shown beside its state.
- **In `counts.json`, a low quantile beside each hour's mean** (say the 10th percentile of the days behind it). A silence
  could then be judged against what a quiet day sees rather than the mean, which events lift. That is the measured
  weakness above.
- **For a feed of vehicles (Sydney):** `FeedHour` takes `counted` as the vehicles reporting fullness and `usual` as the
  number that usually report.
  - No vehicle reporting is `missing` with reason `none`; too few is `impaired` with reason `low`.
  - Nothing else is needed in `quality.ts`. The thresholds would have to be measured on Sydney's own archive.

## What L must do

- Call `forField(entities)` on the counter entities in the store. It returns:
  - `counters`: each counter by mode, with its place, count, usual and `trust`. Trust is 1 when counted with a count and
    a usual; otherwise 0, with no count.
  - `down`: each feed that has stepped down, with its id, name, state, since and why.
- Only trust 1 bends the field. A cell near a counter with trust 0 follows the typical week, and the reading may say the
  counts nearby are impaired.
- The reading's sentence for a feed that is down could be: "The City of Melbourne's count lines have been impaired since
  2 pm on 18 November; near them, walking and riding are shown as on a usual weekday." Its why can follow in full, or be
  left to the panel.

## What R must do

- **Sources panel:** read `health.note` and show it beside the state. Then the shim in `server/src/main.ts`
  (`sourceHealth`) can give the health as it is.
- **Nothing new to draw.** A counter that is not counted could be drawn hollow or greyed if Viveka wishes; its `basis`
  is `estimated` and its `props.quality.state` says why.
- **The panel already says** "Estimated", the status in words, and readings named "Usual …". Nothing on it reads as a
  count.

## What feed sentence it supports

For the reading and the Sources panel, from `standingWords` and `feedNote`:

- "The City of Melbourne's count lines: impaired since 2 pm on 18 November 2026, because the hour from 9 pm held 9% of
  the usual count, too little to be true. Each line shows its usual for the hour, not a count, until three hours running
  hold at least 40% of the usual."
- If the table stops: "The City of Melbourne's pedestrian counters: missing since 1 am, with nothing newer than 1 am."
- For one counter: "Missing: no count since 11 am, when about 4,368 people would usually have passed."

## The review of 8 December

An independent review stopped the first deploy of Melbourne's counters: on production's memory the count lines' cold
start killed the server. Production runs node 22 with `--max-old-space-size=640` in a 1 GB container, and a watchdog
kills a server blocked for 60 s. The orchestrating session passed on its findings; each is mended in its own commit on
this branch, after merging the plan branch at `d3d4eb7`. What the review found sound is left as it was: Sydney loads the
same 52 adapters, `ctx.note` changes nothing for other adapters, the city's clock holds across both changes, an hour
judged twice counts once, no path puts a count on an `estimated` entity, and the requests are modest.

Every test named here is in `tests/quality-review.test.ts` (41 tests), under the finding's number. Each new test was run
against the code before its commit: it fails there, except where said.

At the end: `npm run typecheck` is clean; `npm test` passes 374 with 88 skipped; `CITY=melbourne npm test` passes 449
with 46 skipped. `SYDNEY_SOURCES` is unchanged.

### 1. The cold start ran out of memory (`104b816`)

**Changed.** A month of the archive is no longer parsed whole by `csv()`, which builds every field a character at a time
and costs about 8 KB a row; a month is 85,000 to 133,000 rows.

- `_csvrows.ts` (new): `CsvRows` reads the text a chunk at a time and hands each row on and forgets it. `readCsv`
  gunzips as a stream, stops past 150 MB of text, and yields to the event loop every 15 ms.
- `ArchiveRows` keeps only what the adapter needs: each line's place once (its geometry parsed only when it changes),
  and, for a cold start, each hour's sums by line. Ids are interned and kept fields are copied, so that no slice holds a
  chunk alive.
- The replay is a generator, stepped by `replayLinesAsync`, which yields as it goes.
- A month that fails part way adds nothing.

**Tested.** `tools/movement/quality_cold.ts` (new) runs the whole poll, `pollLines`, on the real archive files under
production's heap, with the API's answers cut from the same files, and reports the heap the poll added at its peak, the
longest the event loop was blocked, and the time. Four runs each, on the final code, with
`NODE_OPTIONS='--max-old-space-size=640 --expose-gc'` (V8 reports a limit of 772 MB, the young generation included):

| Scenario | Heap added at peak | Longest block | Time | Downloaded |
|---|---|---|---|---|
| Cold, 3:30 am on 7 December (December so far and November) | 58 to 83 MB | 26 to 37 ms | 1.05 to 1.11 s | 3.1 MB |
| Cold, 11 pm on 31 October (October and September, the two largest months) | 65 to 99 MB | 25 to 33 ms | 1.8 to 1.9 s | 9.1 MB |
| The daily read of places, a store present (October whole) | 9 MB | 5 to 6 ms | 0.33 s | 4.6 MB |

The peak varies with when the collector runs. The standings kept come to 80 to 97 KB. The rows read by `CsvRows`
equal `csv()`'s on both fixtures, cut into chunks of 1, 7, 64 and 1,000 characters, with quoted fields, doubled quotes,
line breaks inside quotes, CRLF and a last row without a line break. A gzip that decompresses past its bound is
stopped. `quality_replay.ts` gives the same steps for the count lines' feed and lines as before (above, with February
now counted at 8 am). That tool is for measuring, never run by the server: it holds fourteen months of lines and two years
of the pedestrian table at once, and under a 640 MB heap it runs out of memory in its pedestrian part, after the count
lines' results; it is run with node's default heap.

**Not measured:** the server's own heap with all of Melbourne's adapters running, to which the poll's peak adds. Running
the server here would poll every provider for the whole city, so it was not done; the poll alone stays under 100 MB.

### 3. A cold start was kept only if the whole poll succeeded (`70ce1a4`)

**Changed.** The replay's standings are kept the moment they exist, before the API is asked for the hour's rows, so a
request that fails after it costs no second replay. The standings are also held in memory for the life of the process
(a `WeakMap` by context); the store is read only when a process starts. Where there is no store, the log says once: "no
store: the standings are kept in memory, and a restart judges the counts afresh". A restart is then the only thing that
starts an adapter cold.

**Tested.** A poll whose rows request fails after the replay leaves the standings in the store, and the next poll
downloads nothing; with no store, three polls replay once and say so once.

### 2. An hour was judged at first sight and could not be bettered (`69e0182`)

**Changed.** The newest hour may be judged again while its rows still come in. The standing remembers the newest hour's
verdict and the standing before it (`was`). The same hour judged again with a verdict as good or better (fails, short,
holds, qualifies, in that order) is judged afresh from the standing before it; a worse one is ignored, since rows only
come in. An older hour that fails still steps down, and ends the newest hour's second look. A counter with no row this
hour keeps the hours it had, so that its row landing late finds them.

**Tested.** Six tests of `step`, all failing on the old one: a partial hour that fails then qualifies; one that falls
short then qualifies; a worse look ignored; a qualifying hour judged twice counted once, as before; the run of three
reached across a hour judged again; and an older failing hour. Late rows through each adapter: the count lines (two
quiet lines' rows first, every line's later, from the API fixture), the pedestrian counters (a counter's minutes
landing after the hour was first judged) and Casey's channels.

*Since the second review (its finding 3, below):* the later look replaces the earlier whatever it says, and the hour is
judged once more, whole, when a newer one comes.

### 6. A late table cost three hours of real counts (`06ec0d9`)

**Changed.** A feed down only because nothing new came (`stale`) is marked `late`. It steps up at its first whole hour
(`RULE.afterLate`, 1), and an hour too quiet to tell steps it up too. A feed whose counts were wrong keeps the run of
three, and so does a late feed that was wrong before it went quiet. An empty reply from any of the three portals now
fails the poll, as a failed request, rather than marking the feed stale. While a feed is late its note says "Each line
shows its usual for the hour until the counts come again."

February's 33 hours without a row now count again at 8 am on 23 February, the first whole hour after, not at 10 am.

**How often each portal has run late:** the archives cannot tell. They keep each row under the hour it counts, not when
it was published, so a table late by two hours and then filled looks the same as one on time. All they show is gaps
never filled: the count lines' 33 hours in February 2026, the only whole-feed gap longer than an hour; the pedestrian
table's two single hours, which look like the clock changes; and none in Casey's window.

**Tested.** Late then whole steps up at once; late then too quiet steps up; wrong then late keeps the run of three;
late then wrong loses `late`. Through the count lines' poll: three hours behind, every line shows its usual; at the
first whole hour after, every line counts again and the note goes. An empty reply fails the poll and changes nothing.

### 7. A silent count line with no usual was published as observed zeros (`41ede94`)

**Changed.** No entity is `observed` without a row for the hour it speaks of.

- A counted line with no row this hour is shown as its usual, missing for this hour ("No count for this hour."), its
  counts null; with no usual it leaves the map for the hour.
- The same for a pedestrian counter with no minute in the hour. Its quarter-hour and hour readings are given only
  where minutes exist.
- Casey already showed a counted channel with no row as its usual ("no count for this hour yet").

A count line sends no row for an hour it counted nobody in: October's archive has no row of all zeros, and at 3 am about
141 of 195 lines send one. So a line without a row has counted nobody or sent nothing, and the archive cannot say which.
Either way it is no count.

**Tested.** Through each adapter: a counted line with no row and a usual is shown as its usual, its counts null; one
with no usual is left off; a pedestrian counter with no minutes is its usual. C's test that read a line with no row as
observed zeros is inverted (`tests/counts.test.ts`). One property test (an hour with no rows at all, in the fall) passes
on the old code too, as every line was already its usual there, so it is not a check of this mend.

### 4. The words outlasted their truth (`5b1a2d5`)

**Changed.** While a standing steps up again, its words say so, once:

- a counter: "Missing from 11 am; counting again since 9 pm."
- a feed's share: "Impaired from 2 pm on 18 November; recovering since 10 am."
- a feed beside a counter's usual: "The City of Melbourne's count lines were impaired from 2 pm on 18 November and have
  been recovering since 10 am."

A feed whose newest hour falls short says that hour, in place of an older reason, and is impaired: "Impaired since 2 pm
on 18 November: the hour from 10 am held 30% of the usual count." The words keep the site's register: no disclaimer, no
"no X has Y".

**Tested.** The words at each hour of counter 56's return on 11 July 2026, from the hourly table; a feed stepping up
after a share and after a silence; the newest short hour.

### 5. Casey's feed of two channels (`7e52a8d`)

**Measured** on Casey's window (`quality_measure.py`'s `casey`, nineteen weeks): judged by its share, the feed steps down
32 times, 26 of them between midnight and 7 am, and is down 286 hours (8.9%). In each of its 67 failing hours a channel
counted nobody. At most nine channels count in an hour. In the City's pedestrian table, a feed of k counters drawn at
random, every one counting, falls under 12.5% of its usual in 0.33% of hours at k = 2, 0.066% at 3, 0.0145% at 5,
0.0057% at 10 and 0.0017% at 20.

**Changed.** A feed is judged by its share only when ten counters or more with a usual sum into the hour
(`RULE.feedCounters`); with fewer, the hour holds. Casey's channels are then judged one by one, by the counter rule. The
count lines (about 190) and the pedestrian counters (about 100) are unaffected; tests whose fixtures keep seven or eight
of an hour's rows judge them with `feedCounters` 1.

**Tested.** A night of 23 and 24 August 2026 from Casey's portal, whose share fell to 5% with eight or nine channels
counting: the feed stays counted, and only channels silent through a busy span step down. On the old rule the feed
steps down.

### 8. The lower findings (`0d8553f`)

- **a. A row dated in the future moved `at` ahead.** The count lines ask for the newest hour that has ended; Casey drops
  rows dated after now; a pedestrian minute dated ahead does not move the newest hour, and its counter is taken as seen
  at the table's newest minute; a kept `at` more than an hour ahead is forgotten. Tested through each poll and on the
  store.
- **b. The archive down after midnight failed the poll.** The places in memory serve, the log says so, and the archive
  is asked again an hour later. Tested.
- **c. A line silent since before the 1st left the map.** The places are the union of every day's read and are kept in
  the store (key `places`), so a restart while the archive is down places the lines from the store. A cold start still
  needs the archive, as it replays it. The union grows only by lines the City adds. Tested.
- **d. `countsTable()` failed open and silently.** It throws, with the reason, when the table cannot be read or has no
  sites. Tested.
- **e. `kept()` validated only `counters`.** It keeps a standing only if it is one (a known state, a reason where it is
  down, numbers where numbers go) and hours only if they are hours. Tested on malformed values: no throw, no NaN.
- **f. Casey's usual stepped by 7 × 24 h.** It takes the same clock hour on each week before (`sameHourBefore`). Tested
  across 4 October and 5 April 2026.
- **g. "the past year's mean".** Neither that nor the review's "one to five months" holds for every counter: the counts
  table's weekday means rest on 7 to 251 days (Casey's on 28 to 85). The words now name the days: "the mean of 184
  weekdays", or "the mean of 38 to 50 Saturdays" for a line whose two modes differ. Tested.
- **h. `newestObservation` advanced while a feed was stale.** A counter shown as its usual while its feed is stale is as
  of the feed's newest count. Tested through the count lines' poll.

### Where I differ from the review, or answer it

- **A relapse whose first hour is between 12.5% and 40% is published as observed.** Kept as it is. Since the fall, 34
  of 444 hours lay in that band, and the longest run without a failing hour was seven. Before the fall, the only runs in
  the band were real quiet days: Sunday 25 October (twelve hours, when the pedestrian counters were quiet too) and Cup
  Day, 3 November (three hours). Stepping down on the band would have stepped the feed down on both. The cost is a
  relapse shown for up to a few hours until an hour under 12.5%. If that cost is judged too high, a narrower mend is a
  probation: a feed that stepped up within the past day steps down again on a short hour. Not built; the choice is the
  orchestrator's.
- **The pedestrian quarter-hour comes from an hour not yet judged.** Kept. The quarter is at most 45 minutes newer than
  the judged hour, is shown only on a counter shown as counted, and only from minutes that exist (finding 7). A fault
  that begins inside it shows for at most those minutes.
- **The lateness the review asks to measure** cannot be told from the archives (6, above).
- **This hand-over's "What R must do"** still describes the server's stand-in for `note` in `main.ts`. R has since
  removed it, and `web/src/ui/sources.ts` reads the note; the plan's list for R says the same.

## The second review of 8 December

The orchestrating session merged the first round at `e5f8de5`. A second independent review of it found nothing that
should stop a deploy, and left five lesser findings. This branch merged the plan branch at `13f0688` (a fast-forward) and
mended each in its own commit. Tests are in `tests/quality-review.test.ts` under "II." and the finding's number. Each was
run against the code before its commit, where it fails, except where said.

At the end: `npm run typecheck` is clean; `npm test` passes 379 with 91 skipped; `CITY=melbourne npm test` passes 466
with 46 skipped.

### 1. A feed that was only late still waited three hours in two ordinary cases (`371850c`)

**Changed.**

- **A late feed's hour that holds nothing at all is the outage still.** The pedestrian table came back after six hours
  with its lost minutes never filled in, and the first hour judged (1 to 2 am) held nothing. That hour now leaves the
  feed late, with its words ("Missing: nothing since 7:59 pm on 11 July."), and its counters are not judged on it. The
  first hour that holds counts steps it up.
- **The hour judged before is judged again, whole, once a newer hour comes.** A count-line feed six hours late whose
  first hour back is first seen in part (two lines of eight, 4% of the usual) is impaired by that look. When the next
  hour arrives, the first is fetched again and judged afresh from the standing before it: late, and whole now, it
  qualifies, and the feed is counted.
  - This costs one more request an hour for the count lines and one for the pedestrian counters.
  - Casey's rows are all in hand, so it costs Casey nothing.
- **A stale verdict no longer moves the newest hour judged ahead.** A late feed catching up sends hours older than the
  one that should have come, and those were set aside as already judged. They are now judged.

**Tested.**

- **Pedestrian table, minutes lost.** `com-pedestrian-silent-56.json` is played as the per-minute table, 36 minutes
  behind, stopping after 7:59 pm on 11 July and back at 2 am, and polled hourly at 40 past.
  - Up to 1:40 am: late.
  - At 2:40 am: still late on the empty hour.
  - At 3:40 am: counted, with 75 to 80 of the 80 counters that counted between 2 and 3 am shown as counts.
- **Pedestrian table, minutes filled in.** Counted at 2:40 am. This is the control; it passed before too.
- **Count lines.** Through `pollLines` on the API fixture: impaired on the part, counted at the next poll.
- **The rule.** A late standing catching up on an older hour.

### 3. A look that holds outranked one that fails, though more rows can turn the one into the other (`81e2cb8`)

**Changed.**

- **The later look wins.** The same hour judged again is judged afresh from the standing before it, whatever the later,
  fuller look says. The first round's order (fails, short, holds, qualifies) is gone.
- **An open look steps nothing up.** A feed hour now carries the usual of the counters that may still join its sum with
  a row (`more`, `moreN`). For the count lines, these are lines silent for more than a day that sent a row in the week
  before. A verdict they could worsen, were each of them to count nobody, is `open`:
  - an hour with too few counters to tell, which they would make one to judge;
  - an hour that qualifies only while they are left out.

  An open look steps nothing up, a late feed included. It also closes nothing: the hour is judged again as its rows come
  in, and whole when a newer hour comes. The replay's hours, and an hour judged again whole, are never open. A look that
  fails or falls short steps nothing up, so it needs no mark; a later look replaces it either way.

**Tested.**

- **The reviewer's case, through `pollLines`.** The count lines are thirty hours unpublished, then back at a twelfth.
  - The first look holds two lines; the feed stays late, and nothing is observed.
  - The look five minutes later holds every line, at 9% of the usual: impaired.
  - Before the change, the first look stepped the feed up, and the whole hour was set aside.
- **The first round's "a worse look ignored".** This test is inverted.

### 2. An empty reply failed the poll, and the pedestrian table does drain to empty (`3456f0d`)

**Changed.**

- An empty list from any of the three portals is now its answer: nothing new. The feed is late, every counter the counts
  table knows shows its usual, and the feed steps up at its first whole hour after.
- A request that fails, or a body that is not a list, still fails the poll.
- Each adapter keeps when its newest count came (`newest` in its store), so its words can say since when. A server that
  has never seen a count says "Missing: nothing new."
- Casey's channels take their places from the counts table when the portal answers empty. The tenth channel
  (`807D3A945AD4`) is not in the table, so it has no place without a row and leaves the map.

**What a visitor sees, through this morning's half hour.** This is played on the July fixture, 39 minutes behind, the
table empty from 1:58 am and holding its counters again by 2:43 am, newest minute 2:04. The test
"II.2 … a server running" walks through it.

| Time | The pedestrian counters' panels | The Sources panel |
|---|---|---|
| Before 1:58 am | Counted: over 80 counters show their counts. | Nothing. |
| From 1:58 am, the table empty (2 am, 2:16, 2:30) | No counter shows a count. Every counter the counts table knows (over 95) shows its usual, labelled "Usual", with "The usual for this hour, the mean of N Sundays. The City of Melbourne's pedestrian counters are missing: nothing since 1:05 am." | "Missing: nothing since 1:05 am. Each counter shows its usual for the hour until the counts come again." The source is not in error. |
| A server started cold at 2:16 am | The same, every counter as its usual. | "Missing: nothing new. Each counter shows its usual for the hour until the counts come again." |
| 2:43 am, the table back | The hour from 1 am is whole and the feed was only late, so it is counted at once: over 80 counters show counts. Those with no minute in that hour show their usual and "No count for this hour." | Nothing. |

On the live site that morning, the source was in error from 1:58 am. With the first round's mending, a cold server at
2:16 showed no pedestrian counter at all.

Casey and the count lines are tested the same way, with an empty answer and a body that is not a list.

### 4. A stored reason's numbers were not checked (`3c6fd34`)

**Changed.** `sound()` checks each reason by its code:

- `since` and `expected` for a silence or zeros;
- `since`, `value` and `hours` for a stuck count;
- `at` and `share` for a low or short hour;
- `at` for an empty one;
- a number or nothing for a stale feed's `since`.

A standing whose reason fails these checks is dropped and judged afresh.

**Tested.** On each code's missing numbers.

### 5. The lower findings (`ddbd167`)

- **a. Words.** A feed impaired for weeks that then goes quiet stays impaired, since when it was: "Impaired since 2 pm on
  18 November: nothing since 3 am." It recovers in those words: "Impaired from 2 pm on 18 November; recovering since 10
  am." What was impaired recovers, and what was missing counts again. So the stuck line 58256 now reads "Impaired from 5
  pm; recovering since 10 pm." A late feed, missing only for want of anything new, is unchanged. Tested.
- **b. Casey's feed.** Casey's channels are never judged together by their share, however many report. This rests on the
  measure, not on the table knowing nine of the ten: judged by share, the feed stepped down 32 times in 19 weeks, and
  every failing hour was one channel counting nobody, which the counter rule finds. Tested with a tenth channel given a
  usual.
- **c. A cold start with this month's file unread.** It now logs: "archive: this month's file unread, 2026-12 (…); the
  past replayed from last month alone, so a fault that began this month is dated from this start". Tested.
- **d. A plain body cut short.** It now throws when it ends part way through a row. A whole archive file ends with a
  line break; the local copies all do. A gzip cut short throws too.
  - Can the plain case reach production? Only if the host sends the `.csv.gz` content-encoded, in which case node's
    fetch would hand on a plain body. The local copies are gzip, as served.
  - A cut that falls exactly at a row's end still reads as a shorter month. `Http.buffer` does not compare the body
    with its Content-Length.

  Tested.

### The night counters, for Viveka to judge

A pedestrian counter that counted nobody in an hour now shows its usual and "No count for this hour". The per-minute table
has no row for a minute without a count, so an hour without one is an hour the counter sent nothing for.

| Hour | Counters with no minute, mean of those that counted that day (about 99) | 90th percentile |
|---|---|---|
| 12 am | 8 | 13 |
| 1 am | 13 | 19 |
| 2 am | 17 | 23 |
| 3 am | 19.5 | 26 |
| 4 am | 18 | 23 |
| 5 am | 9 | 13 |
| 6 am | 3 | 7 |
| 7 am to 6 pm | about 1 | 1 to 2 |
| 11 pm | 6 | 9 |

These are from the City's hourly table over the past year. On the fixture's nights, 9 to 20 of 99 counters had no count
in an hour between midnight and 5 am.

On the live site such a counter is not shown at all: 81 of about 100 at 2:43 am on 8 December. Here it keeps its place,
shown as its usual, and says nothing it does not know.

### Measured under production's limits

`tools/movement/quality_cold.ts`, three runs each, with `NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`.

On node 22.23.1, production's version (Homebrew's `node@22`; V8 reports a limit of 721 MB):

| Scenario | Heap added at peak | Longest block | Time |
|---|---|---|---|
| Cold in December | 17 MB | 27 to 32 ms | 1.3 s |
| Cold in October | 16 to 18 MB | 28 to 31 ms | 2.4 s |
| Daily read of places | 8 to 14 MB | 6 ms | 0.4 s |

On node 26, the default here:

| Scenario | Heap added at peak | Longest block | Time |
|---|---|---|---|
| Cold in December | 50 to 82 MB | 26 to 32 ms | 1.1 s |
| Cold in October | 65 to 87 MB | 26 to 32 ms | 1.9 s |
| Daily read of places | 9 to 10 MB | 5 to 6 ms | 0.3 s |

The cold poll now includes the hour before the newest being judged again, whole. The standings kept come to 81 to 97 KB.
`quality_replay.ts` (node 22, its default heap) gives the same steps as before: February counted again at 8 am on 23
February, the fall impaired from 2 pm on 18 November, 1,805 step-downs and 1,784 step-ups of lines before it.

### Where I differ, or answer

- **A late feed's first look in part that fails** (1b) still steps it down, impaired with that look's share, until a
  fuller look or the whole hour, at most an hour. I did not hold every late feed's failing look until its hour is whole:
  a feed that comes back wrong should say so, and the counters show their usual either way. Only a look that more rows
  could worsen is held (3).
- **The order of verdicts** (3) is gone rather than mended: the later look is the fuller, so it replaces the earlier.
  The finding's own case shows that no order can stand.
- **An empty answer** (2) is taken as nothing new at once, not after two hours. A table that answers empty holds no count
  to show; the late feed's step up at its first whole hour means it costs nothing when the table comes back.
- **The first round's section "2."** above describes the order of verdicts; it is superseded here.

## The third review of 8 December

A third independent review of the second round (`13f0688..2ea1f3b`) found faults that round brought in, and the
orchestrating session confirmed the first three. This round mends each finding in its own commit. The orchestrating
session also asked for tests that drive each adapter's `poll` through what a portal can do and check the rules
themselves. Those tests found four more faults of one kind, mended in two commits.

Tests are in `tests/quality-third.test.ts` under "III." and the finding's number, and in `tests/quality-portal.test.ts`.
Each finding's tests were run against the code before its commit, where they fail.

At the end (`7c98bf8`): `npm run typecheck` is clean; `npm test` passes 385 with 99 skipped; `CITY=melbourne npm test`
passes 541 with 46 skipped. The reviewer's scripts (`casey-gap`, `ped-gap`, `ped-short`, `lines`, `fuzz`, `csvcut`,
`share`) give the results below.

### 1. Casey threw at every poll after two days without one (`ea1fc9a`)

**Changed.** The hour judged before is looked at again only where it lies in the hours asked for, and a channel is judged
only on those hours. A store whose hour was more than two days old had made the second look judge an hour with no rows in
hand, and `judgeCounter([])` threw before the store was kept, so every later poll threw too.

**Tested.** Gaps of 3, 30, 47, 50, 72 and 504 hours. The reviewer's `casey-gap` runs without a throw, counted throughout.

### 2. A second look that came back with less stepped a sound feed down (`e96c50e`)

**Changed.**

- **A later look that holds less is set aside.** Each verdict now carries what its look held (`held`): the rows for the
  count lines and Casey, the people counted for the pedestrian counters. Rows only come in, so a later look at the same
  hour that holds less is the portal failing. It changes neither the feed nor its counters (`fewer`).
- **The hour before is looked at again only while the portal still answers for it.** That means within a day for the
  count lines, within the per-minute table's sixteen hours for the pedestrian counters, and within the hours asked for
  for Casey.

**Tested.** `fewer` in `step`, pedestrian polls stopped for 20 hours, and the reviewer's lines S3 and S4. The reviewer's
`ped-gap` B and `lines` S3 and S4 now stay counted.

### 3. A late feed silent longer than a week was counted on a part (`c6c67b0`)

**Changed.**

- **The count lines.** For a feed that was only late, the lines alive are asked for from a day before its newest count,
  forty days back at most. So after nine days unpublished, the lines that were counting when it went quiet are still to
  come (`more`), and a first look of two lines leaves it late.
- **The pedestrian counters.** The counters the store had counting, and not yet back in the table, are still to come.
- **Too few to tell.** An hour of fewer than ten counters (`few`) leaves a late feed late. An hour too quiet to tell
  still steps it up.

**Tested.** The reviewer's `lines` S1 is late on its first look and impaired once whole, at 9%.

**One consequence, in the archive's replay** (`00e1ea1`). February's outage of 33 hours ends with an hour of four lines,
8 am on 23 February. The feed is now counted again at 9 am, which holds 72 lines, not at 8 am. 68 fewer lines step down
silent before the fall: round 2 stepped 104 down on the four-line hour, and 36 step down now at 9 am, the lines with no row
in it. The replay's check now expects the first hour with lines enough to judge.

### 4. A pedestrian table away under two hours, its minutes lost, waited three hours (`aafbeee`)

**Changed.** An hour that holds nothing, while later hours come (`none`), is a gap in what was published. It makes a
counted or late feed late, as nothing new does, and the first hour with counts steps it up. A feed already down for
wrong counts keeps its run of three.

**Tested.** The reviewer's `ped-short` F: away 80 minutes by day, minutes lost, late at 2 pm and counted again at 2:40.

### 5. The lesser findings (`93312f8`)

- **a. A feed down since a time not known.** A cold server answered empty had no since, and its words gave the old
  reason while it stepped up. A feed only late kept the time it went quiet as when its counts went wrong. Both now step
  down from the hour that failed.
- **b. Dating a cold server's estimates.** A server without its store, answered empty, now learns when the newest count
  came:
  - the count lines from the archive's newest hour;
  - Casey from its channels' newest rows marked Active.

  The words say since when, and the estimates are dated by it, not by the hour due.
  - **The pedestrian counters cannot do this.** Their per-minute table is the only record of the newest count. When it
    answers empty to a server with no store, nothing says when the newest count came, and the hourly table runs a day
    behind. Their estimates are then dated by the hour due, and the words say "Missing." with no since.
- **c. Casey's last Active rows.** An empty answer to them is asked again at the next poll, not kept for the day.

### 6. Words (`42a3ad6`)

Each thing is said once:

| Before | Now |
|---|---|
| Missing: nothing new. | Missing. |
| Missing: nothing since 1:05 am. | Missing since 1:05 am. |
| The City of Melbourne's pedestrian counters are missing: nothing since 1:05 am. | The City of Melbourne's pedestrian counters have been missing since 1:05 am. |
| Impaired since 7 pm: the hour from 7 pm held 9% of the usual count. | Impaired: the hour from 7 pm held 9% of the usual count. |
| Impaired since 2 pm on 18 November: nothing since 3 am. | Impaired since 2 pm on 18 November, and silent since 3 am. |
| …the hour from 2:05 am held nothing. | …the hour from 2:05 am was empty. |
| csv: the file was cut short part way through a row | csv: the file ends part way through a row |

The hour that failed is named once. Where it is the hour the feed stepped down, the since goes: the hour says when.

### The rules, driven through each poll (`0c31fe8`, `7c98bf8`)

**The simulated portals.** `tests/portals.ts` simulates the three portals from the counts table's usual. Every counter
counts its usual for the hour, give or take 15%, so every hour of the world is sound unless a move makes it otherwise.
Each portal is published as the real one is:

- **The count lines.** An hour's rows come an hour and a quarter after it ends. The API answers for the newest hour, an
  hour's rows, and the lines alive over a span. The archive, as gzipped CSV, holds the hours before the day began.
- **The pedestrian counters.** A per-minute table, 36 minutes behind and holding sixteen hours. Each counter's minutes
  land in order, and only minutes with someone in them are rows.
- **Casey.** Ten channels, each sending a row an hour, which lands an hour to an hour and a half after the hour ends.

**What the portal does.**

- It is away for 1 hour, 3 hours, 20 hours, 3 days, 9 days or 40 days, and its hours are filled in afterwards or never.
- Every 37th request is answered empty.
- A first look comes in part: a tenth of an hour's rows first, the rest 20 minutes later.
- For the pedestrian counters, a tenth, and then nine tenths, of the counters run 70 minutes behind the rest.
- One hour is never filled.
- The server is down for an hour to forty days, then starts afresh on its store.

**The rules,** checked after every poll:

1. A poll never throws on a well-formed answer.
2. No counter is shown as counted on an hour whose whole look fails.
3. The feed steps down only on an hour whose whole look fails. Late, for want of anything new, is not a step down.
4. A feed that was only late steps up by its first whole sound hour.
5. Whatever is stored, `sound()` reads back unchanged.
6. Nothing the portal does in passing steps a counter down. In passing means a first look in part, an empty answer, an
   outage whose hours are filled in afterwards, a restart, or counters behind the rest.

There are 59 tests, which take about two and a half minutes.

**What they found.** Each fault was a look taking what had not yet come as nobody.

- **The count lines, a first look in part.** The lines alive with no row yet were summed as nobody, so the feed stepped
  down for a poll (rule 3). In two days, 501 lines stepped down silent for a poll on such looks, and 53 on empty answers
  (rule 6).
- **Casey, a portal as it should be.** Its channels' rows land up to half an hour apart. In two days, 60 channels stepped
  down silent for a poll.
- **The pedestrian counters, a tenth of them 70 minutes behind.** 277 counters stepped down silent. With nine tenths
  behind, the feed stepped down on every first look.

**Changed** (`60dcf45`, `8317e02`). A look judges what it holds, and takes nothing as nobody until the hour is whole,
that is, once the hour before is looked at again after a newer one has come.

- On a first look, a line, channel or counter with nothing yet in the hour is not judged.
- In the feed's sum it is still to come (`more`), so the look cannot fail for it.
- A pedestrian counter whose newest minute is before the hour's last is treated the same way.
- Where the feed is counted but the hour as it stands would fail if it were whole, the hour is not yet the feed's to
  show. Every line or counter then shows its usual, with the words "This hour's counts are still coming in." Nothing
  steps for it.

**How much the tests catch.** The final 59 were run against earlier code. One failure in each run below is only the
check that the new words appear.

- **Round 2's code (`2ea1f3b`): 17 fail.**
  - Rule 3 fails five ways: the count lines on a first look in part and on empty answers; the pedestrian counters on
    empty answers, with nine tenths behind, and on a restart after 20 hours down.
  - Rule 6 fails eleven ways: the pedestrian counters with a tenth behind, and Casey in ten tests, a portal as it should
    be among them.
- **This morning's code before these two commits (`42a3ad6`): 15 fail.**
  - Rule 3 fails twice: the count lines on a first look in part, and the pedestrian counters with nine tenths behind.
  - Rule 6 fails twelve ways: the count lines on empty answers, the pedestrian counters with a tenth behind, and Casey's
    ten.
- **On `0c31fe8`, before the pedestrian fix,** the nine-tenths move steps the feed down.

**Two artefacts of the world, mended in it.** At first the simulated table decided a counter's lag hour by hour, so its
later minutes could land before its earlier ones. It also spread each count one person a minute over the hour's first
minutes, so a look cut at minute 54 read 54 every hour and looked stuck. Both are mended in `tests/portals.ts`: minutes
land in order, and each count is spread over minutes chosen by lot.

### Second looks: what they cost, what they give, and the simpler rule

**What second looks are.** The same hour is looked at again as its rows come in, and judged afresh from the standing
before it (`was`). The hour before the newest is looked at again, whole, once a newer one has come. Together they let the
site show the newest hour from its first rows.

**What they gave.**

- **Count lines.** The newest hour shows from an hour and a quarter after it ends, so what is shown is 1¼ to 2¼ hours
  behind the end of its hour.
- **Casey.** The newest hour shows from an hour to an hour and a half after it ends: 1 to 2½ hours behind.
- **Pedestrian counters.** The past hour shows 36 minutes after it ends: 36 to 51 minutes behind.

**What they cost.** Most of the faults found in three reviews and in these tests lay in what a look that is not whole may
conclude:

- the second round's 1b and 3;
- this round's 1, 2 and 3;
- the four faults the rule tests found.

The machinery is `was`, `held` and `fewer`, `open`, `more` and `few`, the pending display, and each adapter's look at the
hour before, each with its window.

**My reading.** The tests do not show that second looks cost more than they give. Every fault they found was mended by
the same principle, and all six rules now hold under every move for all three adapters. The principle fits in one
sentence, and the tests check it: a look judges what it holds, and takes nothing as nobody until the hour is whole.

**The simpler rule, should you or Viveka weigh it otherwise: judge and show whole hours only.**

- Count lines and Casey would show the hour before the newest.
- The pedestrian counters would show the hour before the newest complete one.

It would drop `was`, `held` and `fewer`, `open` and `more`, the pending display and the first-look guards. It would keep
late and stale, `few` and `none`.

What it costs:

- Every count is an hour staler: the count lines 2¼ to 3¼ hours behind, Casey 2 to 3½, and the pedestrian counters'
  "past hour" would be the hour before it, 1½ to 2 hours behind.
- A feed that falls is seen an hour later.
- A late feed steps up an hour later.

I recommend keeping second looks, with the rule tests as their guard, and taking the simpler rule if a fourth review
finds another edge in them.

### Measured under production's limits

`tools/movement/quality_cold.ts` was run three times per scenario on node 22.23.1 (Homebrew's `node@22`, production's
version), with `NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`. V8 reports a limit of 721 MB.

| Scenario | Heap added at peak | Longest block | Time | Kept |
|---|---|---|---|---|
| Cold in December | 16 to 17 MB | 26 to 30 ms | 1.2 s | 80 KB |
| Cold in October | 16 to 17 MB | 25 to 33 ms | 2.1 s | 97 KB |
| Daily read of places | 8 to 9 MB | 5 ms | 0.4 s | 27 KB |

These are the same as in the second round, measured at `7c98bf8`. `quality_replay.ts` (node 22, its default heap) gives the following:

- The fall is impaired from 2 pm on 18 November, and has not stepped up since.
- Before the fall the feed never stepped down.
- February is missing from 11 pm on 21 February, and counted again at 9 am on 23 February (see 3 above).
- Before the fall, lines took 1,737 step-downs (1,646 silent, 3 stuck, 88 nobody) and 1,716 step-ups.

### Where I differ, or answer

- **A late feed's first look in part.** The second round's accepted difference was that such a look "marks a late feed
  impaired". This round supersedes it. A first look cannot fail for what it does not yet hold, so a late feed's partial
  first look stays late. Only a look whose known counters fail steps anything down.
- **Finding 4** is mended, not argued.
- **Unchanged, as accepted.** Casey's channel without a usual leaves the map on an empty answer, and a plain body cut at
  a row's end is read as a shorter month.
- **Not tested here.** Casey's feed is never judged by its share, so rule 2's falling feed is tested for the count lines
  and the pedestrian counters only.
- **Not covered by the moves.** Rows that land more than an hour after their hour, past the look at the hour before,
  are judged as they stand then. For the pedestrian counters the tests show this holds with counters 70 minutes behind.
