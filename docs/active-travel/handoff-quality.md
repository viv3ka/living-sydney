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

## The fourth review of 8 December

The fourth review of `913a0e3` found the server safe and the real fall caught, and four things to mend before the deploy.
One principle covers the first three, as the orchestrating session put it: an answer that cannot be right is a failed
poll. Nothing is judged from it and nothing is shown from it; the list a visitor has stays as it was; `staleFeed` deals
with a portal that goes on failing. Where a mend could remove a path instead of adding a state, it does.

Each mend is its own commit, with tests that fail on the code before it. The rule tests came first (`1c063de`), red where
findings 1 and 2 said they would be.

At the end (`3967ec6`): `npm run typecheck` is clean; `npm test` passes 391 with 100 skipped; `CITY=melbourne npm test`
passes 563 with 46 skipped. The reviewer's scripts for findings 1 to 4, run against this worktree at `3967ec6`, give what
they should (below, under each finding).

### 5. The rule tests read the visitor's list (`1c063de`)

The poll-driven tests in `tests/quality-portal.test.ts` now keep the visitor's list and the Sources note across a poll
that fails, as the runtime does, and allow a failure only where an answer came back empty (or where a test says so).

- **Rules 3 and 4 read the list.** A feed whose every hour is sound and published is shown counted at every poll, late
  included; a feed back from an outage is shown counted by its first whole sound hour.
- **Rule 6 reads the list.** Counters the list shows down on their own count beside those the store has down.
- **Two new rules.** A fallen feed is shown impaired; a counted feed shows every count the portal holds for the hour shown.
- **The worlds.** The pedestrian world can cut its sums to a share for a span (rows going from an hour already seen
  whole), and says what its table holds at a time.

The review's two mutants now fail: the count lines never stepped down (a fallen feed not shown impaired), and no
pedestrian count ever shown while the feed is counted (counts held but not shown, 577 polls). At `1c063de` three tests
failed, as findings 1 and 2 said: under every 37th request answered empty the count lines were shown missing in 9 polls
and Casey's channels in 10, and the pedestrian counters showed none of the counts held in 48 polls.

### 1. A look set aside as the portal failing was still shown (`c3f9bea`, `3967ec6`)

**Changed.** Where a look at the hour shown holds less than the look before it (`fewer`), each judge throws (`Unsound`),
and the poll fails. Nothing is judged from it, and the list stays as it was. The paths that judged nothing but showed the
look anyway are gone.

**The look again at the hour before is set aside, not failed.** Once a newer hour has come, the hour before is looked at
again, whole. Where that look holds less, it is set aside: it judges nothing, and its list is never shown, because only the
newest hour's list is. Failing the poll on it would hold every poll until that hour left the window (the pedestrian
table's sixteen hours, the count lines' day) were the portal to have rewritten the hour for good. The hour shown moves on
within the hour, or the feed goes stale, so a failing look at it holds the list no longer than that.

**Tested.** Every sum of the pedestrian table at 30% and at 8% of what it holds for half an hour, the hour shown read
whole before: six failed polls, the list as it was, and no count shown under half the hour's (before: 594 and 588
counter-polls under half). The count lines' and Casey's hour shown answered with a third of its rows for half an hour:
two failed polls each, and every count held shown.

The reviewer's `odd-rows` G2c, every sum of the pedestrian table at 30% and at 8% for half an hour: six failed polls
each, and no count shown under half of what was counted (before: 582 counter-polls in six polls). `rounds` B gives the
same (before: 582 counter-polls shown wrong). G2b, all but 8% of an hour's line rows gone: two failed polls, and a count
shown at every poll (before: no count shown in two polls).

**A row answered twice is one line's (`3967ec6`).** The same script, run on the words' commit, showed what this mend
cost the count lines: they measured a look by its rows, so in G1b, every row answered twice on an hour's first looks and
once after, 41 of 56 polls failed, though every answer held every line's count. A look at the count lines now holds the
lines that sent a row; a row gone still fails the poll. G1b fails none. Casey's look already held channels. A test in
`tests/quality-portal.test.ts` drives G1b; on the code before, its first look again at an hour failed the poll.

### 2. One empty answer left a sound feed missing for up to an hour (`c08461a`)

**Changed, at both ends.**

- **An empty answer fails the poll.** An empty answer to the newest-count request, to the hour's sum, or to Casey's two
  days, from a portal that holds years of counts, cannot be right. The poll fails and the list stays as it was, as before
  round 2. This reverses round 2's `3456f0d` for its first ten minutes.
- **Ten minutes of them is the feed gone quiet.** The adapter keeps when the empty answers began (`empty` in its store,
  read by `sound()`). Once they have gone on for ten minutes (`EMPTY_FOR`), the poll takes round 2's path: every counter
  the counts table knows shows its usual, and the feed is missing since its newest count. A table two hours behind (the
  pedestrian counters) or three (the count lines, Casey) is stale at once, as before.
- **A late feed steps up at its first sound look, whichever hour that look is of.** After a short spell, the first look
  is often at the hour it judged before going quiet, which `step` had refused as judged already.

**After how many failed polls the nightly emptying shows every counter on its usual.**

| Polled | Pedestrian counters (every 5 minutes) | Count lines and Casey (every 15 minutes) |
|---|---|---|
| At the interval alone | the third poll, 10 minutes in | the second poll, 15 minutes in |
| With the runtime's retries after a failure (2, 4, 8 minutes, each ±20%) | the fourth poll, 11 to 17 minutes in | the fourth poll, 11 to 17 minutes in |

Until then the map keeps the counts it had, all of them read whole before the table emptied. The runtime's own
`staleAfterMs` (90 minutes for the pedestrian counters, 4 hours for the others) comes long after.

**What a visitor sees through the morning of 8 December**, played on the July fixture (test "II.2 … a server running"):

| Time | The pedestrian counters' panels | The Sources panel |
|---|---|---|
| Before 1:58 am | Counted: over 80 counters show their counts. | Nothing. |
| 2 am, the first empty answer | The poll fails; the counts stay on show as they were. | Nothing. |
| 2:16 and 2:30, ten minutes and more of empty answers | No counter shows a count. Every counter the counts table knows shows its usual: "The usual for this hour, the mean of N Sundays. The City of Melbourne's pedestrian counters have been missing since 1:05 am." | "Missing since 1:05 am. Each counter shows its usual for the hour until the counts come again." |
| 2:43 am, the table back | Counted at once, over 80 counters with counts. | Nothing. |

A server started cold while the table is empty shows nothing for ten minutes, then every counter on its usual, "Missing."

**Tested.**

- One empty answer to the newest-count request at each poll of an hour in turn, for each adapter: that poll fails, the
  list is as it was, the feed is shown counted.
- The portal answering every request empty for 45 minutes, for each adapter, polled at its interval and with the
  runtime's retries, with a restart inside the ten minutes: the polls fail for ten minutes, then every counter shows its
  usual and the feed is missing, and the first poll after is counted with counts shown.
- Half an hour empty, the hour shown the same before and after (lines, pedestrian counters): missing after ten minutes,
  counted at the first poll after.
- `step` on a late feed and an older sound hour (`tests/quality.test.ts`).
- Ten older tests that asserted round 2's rule (late at the first empty answer) now assert this one.

The reviewer's `empty-once`, one empty answer to each adapter's newest-count request at 1:02, 1:22 and 1:47 pm: that
poll fails, and the feed is counted throughout (before: the pedestrian counters not counted for 15 to 50 minutes, the
count lines and Casey for 15 to 30). `empty-37`, every 37th request answered empty: the feed never late, and a count
shown at every poll, for each adapter (before: the count lines late in 9 polls and Casey in 10; no count shown in 15, 48
and 10 polls). `rounds` A: one failed poll each, the feed counted throughout (before: not counted in 6 polls and in 3).
In `odd-rows` G3b, every pedestrian counter's newest minute dated an hour ahead for an hour, the hour's sum answers empty:
two polls fail, then the feed is missing for ten (before: missing for twelve, from the first). In `late-dead`, the
pedestrian table back after its minutes were lost answers the hour's sum empty twice, and those two polls fail; the feed
was missing already, and is counted again when it was in round 3.

### 3. An empty answer to the lines alive stepped sound lines down (`5146aba`)

**Changed.** Where the lines-alive answer is empty and the store holds a line's count from the days it asked over, the
answer cannot be right: the poll fails, as with an empty hour, and ten minutes of it is the feed gone quiet.

**Tested.** A new move, `nobody`, lets a line count nobody, and send no row, in an hour. With the quiet lines (a usual
under 10 people) counting nobody from 1 to 6 am, as many do on a real night, the lines-alive answer was emptied once at
each poll from 2 to 7 am in turn. Before the mend, 12 to 64 sound lines stepped down silent at each poll that looked
again at the hour before. Now that poll fails, the list is as it was, and no line steps down. The feed falling to 5%, its
first look in part, and the lines alive empty at the first poll that holds the fallen hour: before, two lines were shown
as counted on an hour whose whole look fails; now none.

The reviewer's `alive-empty` A, the real archive with the lines-alive answer emptied at 5:22 am and at 3:22 pm on 10
November: no line steps down (before: 53, not back within 14 hours, and 2). B, the fall to 8% with the lines alive empty
at its first look: that poll fails, and no line is shown as a count on the fallen hour (before: 5). `alive-empty2`: 72
line-polls down in all, as with no empty answer (before: 976).

### 4. Words (`b3bc630`)

| The review found | Now |
|---|---|
| Two sinces that disagree: "Missing since 2 pm on 16 November: no count since at least 4 pm on 16 November, a span that usually sees about 1,414 people." | "Missing: no count since 2 pm on 16 November." A standing down already that fails again, with no hour counted between, keeps its spell's start (`still`) where the newer look sees less of the spell. The people a span usually sees are named within sixteen hours of its start, the pedestrian table's reach, not a day: past it the span is seen in part, and its people are not known whole though its start is (before, sixteen hours on, the number fell to about half). |
| "Impaired since 2 pm on 16 November: only zeros since at least 3 pm on 16 November." (Casey) | "Impaired: only zeros since at least 2 pm on 16 November." |
| "Impaired since 5 am: 444 counted in each of 8 hours since 6 am." | "Impaired: 444 counted in each of 9 hours since 5 am." |
| Casey two days in: "Missing since 2 pm: no count since 1 pm", an hour early | A channel whose last row marked Active is the hour before the hours asked for counted in that hour; its silence begins at the first of them, and is not "at least". |
| "This hour's counts are still coming in." | "The counts for this hour so far are too few to show." What the look holds, not what will happen. |
| Casey's "Missing: no count for this hour yet." beside "No count for this hour." | "No count for this hour." for all three. A counted Casey channel with no row and no usual for the hour leaves the map, as a line or a pedestrian counter does. |
| "The usual for this hour is unknown. Missing: no count for this hour yet." | A counter with no usual for the hour shows its words alone. |
| "Impaired since 12 pm: the hour from 3 pm held 22% of the usual count. Each line shows its usual for the hour until the counts come again." | A feed only late whose hour back falls short is impaired from that hour, and its note says what steps it up: "Impaired: the hour from 3 pm held 22% of the usual count. Each line shows its usual for the hour until an hour in which the lines together count 40% of their usual." It stays late, as before: such an hour may hold only what came after a portal's gap. |
| "until three hours running reach 40% of it" | "until the lines (the counters) together count 40% of their usual three hours running". Casey's feed is never judged by its share, so its note has the late feed's words only. |
| The count lines' Status ends without a full stop | It ends with one. (A Status of one clause, as Casey's and the pedestrian counters' are, ends without one across the site.) |
| A failed poll's message, which the Sources panel shows after "stale:": "pedestrian counts: the table answered empty, 0 min after the first empty answer" | "pedestrian counts: the table answered empty", then "… answered empty again, 5 minutes after the first time". |
| `registry/melbourne/roads.json` | No file or workstream named; the pedestrian record says what a minute with no row is, how a failed poll and a quiet table show, and how a long silence is dated; no "(not verified)" after a claim. |

**Tested.** Seven tests in `tests/quality.test.ts` ("the fourth review of 8 December, finding 4") and the span's sixteen
hours, Casey's counted channel with no row, the count lines' Status, and a fifth of the pedestrian counters silent from
2 pm for a day, driven through `poll`: one since throughout, and the people named exact while they are named (before:
from sixteen hours on the reason's since slid past the standing's, and the number fell to about half).

The reviewer's `strings`, every sentence the three feeds give through sound, fallen, late, recovering, dead and empty
portals: each reads as the table's right-hand column says, and none says "still", "yet" or "unknown" or names two sinces
for one spell. Its `late-dead`, a portal away three hours with 70% of the lines or counters dead from its start, gives the
late feed's short hour back: "Impaired: the hour from 3 pm held 22% of the usual count. Each line shows its usual for the
hour until an hour in which the lines together count 40% of their usual." Every time it gives for a feed counted again
is round 3's.

**Two mends the rule tests turned back.**

- *Dating a pedestrian counter's silence from its last count kept*, once the table no longer holds it, would have named
  the span's people exactly for a day. But a portal outage whose minutes are lost then counts as the counter's silence:
  the counters stepped down after the pedestrian table came back from 3 to 960 hours away. Reverted; the people are named
  within sixteen hours instead.
- *Making a late feed's short hour back impaired and not late* would have removed a state. But the first whole hour after
  an outage whose minutes are lost holds only what came after it (31% in the tests), and the feed then stayed impaired
  for three hours for a gap the portal made. Kept late, with its own sentence.

### What a day's log of each pedestrian poll would need

The orchestrating session means to decide on second looks for the pedestrian counters from a day's log of each poll. To
tell how the per-minute table fills an hour, each line of the log would hold:

- the time of the poll, and how long each request took;
- each answer's kind: a list, an empty list, a body that is not a list, an error and its status;
- the newest minute by counter (the `max(sensing_datetime)` answer, whole);
- the hour's sum and its number of minutes by counter, for the hour judged and for the hour before it, and the
  quarter-hour's sum;
- which hour was judged, the feed's standing after, and whether the poll failed.

At one poll every five minutes and 99 counters that is about 288 lines a day, a megabyte or two as JSON lines. It would
show how far behind each counter's minutes run and whether they land in order, whether an hour's sum ever falls between
two looks (rows going), when the table drains and for how long, and how often an answer is empty. Nothing in this round
writes it.

### Measured under production's limits

`tools/movement/quality_cold.ts` was run three times per scenario on node 22.23.1 at `3967ec6`, with
`NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`. V8 reports a limit of 721 MB.

| Scenario | Heap added at peak | Longest block | Time | Kept |
|---|---|---|---|---|
| Cold in December | 16 to 17 MB | 30 to 33 ms | 1.1 to 1.2 s | 80 KB |
| Cold in October | 17 to 19 MB | 26 to 28 ms | 2.1 to 2.2 s | 97 KB |
| Daily read of places | 9 MB | 5 to 6 ms | 0.4 s | 27 KB |

These are within two megabytes and three milliseconds of round 3. `quality_replay.ts` gives what it gave then: the fall
impaired from 2 pm on 18 November and not stepped up since, the feed never down before it, February missing from 11 pm on
21 February and counted again at 9 am on 23 February, and before the fall 1,646 silent, 3 stuck and 88 nobody step-downs
by line, with 1,716 step-ups.

### Where I differ, or answer

- **Beyond the words.** Finding 4 changed what is shown in two places, each to make the words true rather than to say
  more: a counted Casey channel with no row and no usual for the hour leaves the map, and the people a silent span usually
  sees are named for sixteen hours, not a day. `still` changes no standing's state, only its reason.
- **Minutes loaded twice.** In the reviewer's `odd-rows` G1c the pedestrian table's sums are doubled from 2 pm to 3 pm,
  then right. The right look holds less, so the seven polls from 3:02 fail and the doubled counts stay on show until
  3:37, when the hour from 2 pm is shown. In round 3 the right counts were shown from 3:02, by finding 1's fault. Summed,
  minutes loaded twice look like rows going; the number of minutes each counter holds tells them apart, and the day's log
  above would show whether either happens.
- **One number for three portals.** `EMPTY_FOR` is ten minutes for each. The pedestrian table's nightly emptying of 45
  minutes is the only real one measured.
- **Not this round, as asked:** the quarter-hour (finding 7), a counter running behind the rest (4), what "whole" means
  for the count lines (5), a first look in part (6), Casey's three-hour window, and the clock changes.

## The fifth review of 8 December

The fifth review passed round 4 as safe to deploy, and Melbourne's counters went live at 9:06 am on 8 December. It filed
five things as later work, and asked for a day's log of the three portals to settle what it could not settle blind. This
round takes them in turn. Each mend is its own commit, with a test that fails on the code before it. The test through the
runtime came first (`1b89711`), red where finding 1 said it would be.

At the end (`83a5a1a`): `npm run typecheck` is clean; `npm test` passes 391 with 104 skipped; `CITY=melbourne npm test`
passes 569 with 46 skipped. The reviewer's r4 scripts, run against this worktree, give what they should
(below).

### 5. A test through the runtime's Runner and Store (`1b89711`)

The poll-driven tests keep a failed poll's list for ever. The runtime keeps it until it expires, forty minutes for a
pedestrian counter, and asks again 2, 4, 8 and 15 minutes after a failure. That is why finding 1's gap passed them.

`tests/quality-service.test.ts` runs the pedestrian adapter with the runtime's `Runner` (its schedule, its retries, its
health) and `Store` (its sweep of what has expired), on a clock moved a minute at a time, and reads what a visitor's map
holds every minute. The database is a map with core/db.ts's expiry; the portal is tests/portals.ts's simulated one. A
process can be stopped and started again on the same database.

At `1b89711` both of its first two tests fail, as finding 1 says:

- **The sums doubled from 2 to 3 pm, then right.** The map is empty from 3:36 to 3:43, and the doubled counts are on it
  from 3:16 to 3:35.
- **One counter's hour revised down by one person**, twenty minutes after each hour is first shown. The map is empty for
  eight minutes of every hour, 80 minutes in all, and the feed fails 44 minutes running, 441 minutes in eleven hours.

The three test drivers that gave each poll a fresh context now give an adapter one context per process, as the runtime
and the reviewer's driver do (`208609c`, below).

### 1. A lesser look that is the right one was refused until the hour moved on (`6e6829d`)

**Changed.** A look at the hour shown that holds less than the look before it still fails the poll, but only until such
looks have stood ten minutes (`EMPTY_FOR`, the number used for empty answers). Then it is the portal's answer, an hour
revised down. It is judged afresh from the standing before the hour was first judged, and what it holds is the measure of
the next look (`lesser` in `_quality.ts`). The adapter keeps when lesser looks began (`Kept.lesser`, kept by
`lesserFailed` as the poll fails) and forgets it at the first look that holds no less. The look again at the hour before
is set aside as before, unless lesser looks at that hour have already stood ten minutes.

**What a visitor sees**, under the reviewer's driver (`r4/failed-polls.mts`):

| The review's case | Round 4 | Now |
|---|---|---|
| 1a. Sums doubled from 2 to 3 pm, then right | 5 failed polls; doubled counts to 3:35, nothing on the map 3:36 to 3:43; "stale" 44 minutes | 3 failed polls (3:00, 3:02, 3:06); the right counts from 3:14; never nothing; "stale" 14 minutes |
| 1b. One answer doubled at 2:40 | 6 failed polls; nothing on the map 23 minutes; "stale" 59 minutes | 3 failed polls; the right counts from 2:59; never nothing; "stale" 14 minutes |
| 1c. One counter revised down by one person each hour | 42 failed polls; nothing on the map 48 minutes; "stale" 236 of 331 minutes | 26 failed polls; never nothing; "stale" 74 of 331 minutes |
| 1d. Every hour revised down 3%, half an hour after it is first shown | 4 failed polls; "stale" 29 minutes | 3 failed polls; "stale" 14 minutes |
| 1e, 1f. The count lines' newest hour loses three lines' rows for good (1f: and no newer hour comes) | 5 and 8 failed polls; "stale" 44 and 89 minutes | 3 failed polls each; "stale" 14 minutes; the three lines shown on their usual from 3:59 |
| 1g. A Casey channel's row turns from Active to Offline | 2 failed polls, then the hour moved on | the same |

In service each lesser run costs about fourteen minutes of "stale" in the Sources panel: the fourth poll, 2, 6 and 14
minutes after the first, is the first at ten minutes or more.

**The cost.** A portal that answers short for ten minutes or more is now believed. In round 4 each of these failed its
polls until the sums came back or the hour moved on, and showed nothing wrong:

| The review's case (`odd-rows`, `rounds` B) | Round 4 | Now |
|---|---|---|
| G2c. Every pedestrian sum at 30% for half an hour from 4 pm | 6 failed polls | 2 failed polls, then the low sums shown as counts in 4 polls, 4:12 to 4:27 (Melbourne Central 563 for the hour from 2 pm; it counted 1,877) |
| G2c. The same at 8% | 6 failed polls | 2 failed polls, then the feed shown impaired in 4 polls, 4:12 to 4:27; counted again at 4:32 |
| G2b. The count lines' 2 pm hour seen whole, then all but 8% of its rows gone for good | 2 failed polls | 1 failed poll; at 5:07 every line still coming in, then from 5:22 to 7:22 the feed impaired from 2 pm, as G2 (the hour rewritten to 8%) always was |

**Tested.** The two tests through the runtime pass. The portal tests of round 4's finding 1 now say the bounded rule: a cut
of nine minutes fails its polls and keeps the list; a cut of half an hour is taken at the poll ten minutes in, and the
hour is judged afresh when the rows come back (the count lines and Casey at their second poll, fifteen minutes in). Five tests fail
on the code before.

### 2. A lines-alive answer cut short stepped sound lines down (`b298ebf`)

**Changed.** The lines-alive answer is checked against the lines the store knows. One that leaves out a line whose row the
store holds from the days asked over is the API answering short. That is a failed poll, as an empty answer is (round 4's
finding 3, which is now the case of every line left out), until it has gone on for ten minutes. The poll says so: "count
lines: the lines alive left out 50 lines with a row in the days asked over".

**Tried and turned back.** I tried merging the store's lines into the answer, so that no poll fails. On a cold start the
store has not seen the hours between the archive's newest and the first hour judged. In the simulated world three lines
whose rows fell in that gap stepped down when the answer was empty.

**Tested.** Round 4's two tests of an empty lines-alive answer now cut the answer to its first ten lines as well. That poll
fails, the list is as it was, the feed is shown counted, no line steps down, and no line is shown as counted on an hour
whose whole look fails. On the code before, the ten-line cut steps ten lines down.

**Caught on the way.** My own cold measure (`quality_cold.ts`) cut the lines-alive answer from the archive wrongly: it
left out every line with a row in the newest hour, where the API's `datetime <` the newest hour answers each such line
with its hour before. The check failed that poll, as it should; the tool now answers as the API does (`83a5a1a`). Would
the real archive ever hold a line the real answer leaves out, failing every poll? The archive's copy and the day's log
name the same 200 lines over the eight days before 8 am on 8 December, none missing either way.

The reviewer's `r4/alive-part.mts`, the real archive of 10 November with the answer cut at 5:22 am: one failed poll and no
line down, cut to 10, 100 or 180 lines (before: 852, 796 and 328 line-polls down). `alive-empty` A: no line down. B: that
poll fails, and no line is shown as a count on the fallen hour. `alive-empty2`: 72 line-polls down, as with no empty answer.
All three are as in round 4.

### 3. When empty answers began outlived a stop of the server (`208609c`)

**Changed.** The two marks of a run of failed polls, when empty answers began (`empty`) and when lesser looks began
(`lesser`), are kept in memory only. `keep` stores the standings without them, and `sound` no longer reads them. A run begun
before a stop is not the new process's, and its ten minutes start again.

**What a visitor sees.** The review's R5 (`r4/lines-rows.mts`) has one empty answer at 2 pm, the server down until 5 pm,
then one more empty answer. Before, the feed was "missing since 1:18 pm" at once. Now the two polls at 5:00 and 5:02 fail
and counts are shown from 5:06. The list kept from before the stop has expired, so the map is empty from 5:00 to 5:05.

In the review's `ten-minutes` N2 and T4, a restart (its store kept) just after the first empty answer, the polls that
fail and the minute the usual is shown are as in round 4; only the words "again, 2 minutes after the first time" now
count from the restart.

**Tested.** `tests/quality-service.test.ts` drives the same case through the runtime: the feed is never shown gone quiet.
The three tests of a 45-minute drain with a restart at its second poll (round 4's finding 2) count their ten minutes from
the restart. All four fail on the code before.

### 4. Words (`cd6c140`)

| The review found | Now |
|---|---|
| "pedestrian counts: the hour from 2026-11-16T02:00:00.000Z holds 75638 people, fewer than when it was last read" | "pedestrian counts: the hour from 1 pm holds 75,638 people, fewer than when it was last read". The hour is said as every other sentence says it (`when`). The count lines' and Casey's messages follow the same form. |
| "… again, 1 minutes after the first time" | "… again, 1 minute after the first time" |
| The count lines' caveat names shared/movement/melbourne/counts.json | "The counts table ends on 17 November." |
| The pedestrian caveat: a failed poll means "the map keeps what it had" | "… the map keeps what it had for forty minutes." It also says that an hour holding fewer people for ten minutes is the City revising it, and is judged again. |

**Tested.** `tests/quality-service.test.ts` reads the failed poll's words through the runtime's health, calls `emptyAnswer`
seventy seconds apart, and reads the three caveats. It is red on the code before. The reviewer's `strings` gives exactly
what it gave in round 4, and `r4/words2` runs clean.

### The day's log (`5137c02`, `6dca038`, `6c2494b`)

`tools/movement/quality_log.ts` asks the three portals what the adapters ask, at their pace: the pedestrian table every
five minutes, the count lines and Casey every fifteen. It uses no key, sends the runtime's generic user agent and does not
retry. Each poll is one line of JSON in `.geo/quality-log/log.jsonl`. It records:

- **Pedestrian table.** Each counter's newest and oldest minute and its rows. For the hour shown, the hour before it and
  the newest hour: each counter's sum both ways and each way, its rows, and its first and last minute.
- **Count lines.** The newest hour the API names, its rows and the hour before's by line, and the lines alive.
- **Casey.** Every row of the two days asked for.
- **Every request.** Answered, answered empty or failed, with its status and time.

It started at 9:15 am on 8 December and runs to 9:15 am on 9 December, so it covers the night's emptying. It is held awake
by `caffeinate` while it runs. `tools/movement/quality_log_summary.ts` answers the review's questions from it; the summary
follows once the log is whole.

### The reviewer's scripts at the head

Every script of the review's round 4, run against this worktree and set beside the reviewer's own logs:

- **The same as round 4:** `dups`, `late-step`, `ped-away`, `ped-short4`, `empty-37`, `empty-once`, `alive-empty2`,
  `late-dead`, `dead`, `clocks`, `ped-partial`, `real-october`, `fall-real`, `strings`, `words2`. `alive-empty` B now names
  the answer that was empty ("the lines alive answered empty").
- **Changed as the mends mean:** `failed-polls` and `odd-rows` G1c (finding 1, above); `alive-part` (finding 2);
  `lines-rows` R5 (finding 3); the costs of finding 1 in `odd-rows` G2b and G2c and `rounds` B (above). In
  `impaired-parts` P2, where a tenth of the counters run 70 minutes behind and the simulated table drops their rows from
  an hour already read, 10 polls fail (was 22): two at each such hour, then the third is taken. The feed is impaired from
  3:37 pm, as before.
- **`ten-minutes`:** the same polls fail and the same minutes are shown; after a restart the words count again from it.
- **`restart`:** a process restarted on its store at every poll now differs from one running throughout in three
  pedestrian cases, 13, 6 and 8 polls of 239 (round 4: none). That is finding 3: a new process starts its ten minutes again,
  so one restarted every five minutes never reaches them, and goes on failing its polls where the one running throughout
  takes the lesser look or shows the usual. The count lines and Casey do not differ. A real server is not restarted every
  five minutes.
- **`states`:** this round changes nothing in `shared/`. Its numbers differ from the reviewer's log, which was written at
  6:36 am, before round 4's last three commits to `shared/movement/quality.ts`.
- **`fail-memory`, node 22.23.1 at 640 MB, run alone**, 3,000 failing polls each: heap after collection within 0.6 MB of
  where it began, peak 36 MB, the store's standings 72 KB at most, as in round 4. A pedestrian hour holding fewer people
  takes 1.9 ms a poll (round 4: 0.85), because each such failed poll now keeps when lesser looks began, writing the
  standings (36 KB) once more.

### Measured under production's limits

`tools/movement/quality_cold.ts` was run three times per scenario on node 22.23.1 at `83a5a1a`, with
`NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`. V8 reports a limit of 721 MB.

| Scenario | Heap added at peak | Longest block | Time | Kept |
|---|---|---|---|---|
| Cold in December | 16 to 17 MB | 26 to 28 ms | 1.2 to 1.3 s | 80 KB |
| Cold in October | 16 to 20 MB | 28 to 33 ms | 2.1 to 2.2 s | 97 KB |
| Daily read of places | 8 to 9 MB | 5 to 6 ms | 0.4 s | 27 KB |

These are within a megabyte and three milliseconds of round 4. `quality_replay.ts` gives what it gave then: the same
steps of the feed, and before the fall 1,646 silent, 3 stuck and 88 nobody step-downs by line, with 1,716 step-ups.

### Where I differ, or answer

- **Finding 2 is a check, not a merge.** The reasons are above. A line the store has not seen in the days asked over (the
  cold start's gap) is still taken on the answer's word, but an answer that leaves it out almost always leaves out lines
  the store has seen as well, and so fails.
- **Finding 3 empties the map after a long stop.** A server stopped longer than its lists last comes back to an empty map
  until its first sound poll. Before, a second empty answer showed every counter's usual at once, under a since that was
  wrong.
- **An outage of errors empties the map too.** The review's case 2, the portal answering HTTP 503 for five hours, leaves
  nothing on the pedestrian map from forty minutes in until the portal answers (278 minutes), and nothing on the count
  lines' or Casey's from 2:46 pm. That is the runtime's expiry, as before this round, and nothing here changes it.
- **Not this round, as asked:** whole hours only, the quarter-hour, and Casey's window, which wait for the log and for
  Viveka.

## The night mend of 8 December (the sixth review, A)

The sixth review did not pass round 5 for the live site: round 4 stays live. It asked for one mend tonight, on its own,
before the pedestrian table empties at about 2 am. Both rounds have the fault, and it is on the live site now.

**The fault.** The day's log shows the table emptying from 1:58 to 2:43 am on 8 December and coming back holding nothing
older than 1:10 am, growing from there through the day; at 9:14 am it held 7.9 hours, not sixteen. The adapter took a
counter with nothing in the table as silent since fourteen hours before the newest minute (`seenFrom: newest - 14 *
HOUR`). Played back (the review's `night-real.mts`), eleven sound counters that had counted nobody since 1:10 am read
"Missing: no count since at least 2 pm on 16 November, a span that usually sees about 2,159 people" at 3:39 am (New
Quay), 2,880 counter-minutes in all. On the live site at 10:37 am two counters read "Missing: no count since at least 8 pm
on 7 December". A counter that had been silent since 8 pm read worse: "Missing since 8 pm on 16 November: no count since
at least 2 pm on 16 November".

### The tree

At `a9c627c`, mergeable without round 5's ten-minute bound and lines-alive check:

| Commit | What |
|---|---|
| `5121db1`, `5c24796` | Revert the lines-alive check (`b298ebf`) and the ten-minute bound (`6e6829d`). Finding 3's in-memory mark and finding 4's words, which came after, are kept through the conflicts |
| `d97d25f` | Drop the two runtime tests that assert the bound, and the caveat's clause that says it ("an hour holding fewer people for ten minutes is the City revising it") |
| `04789ea` | The night, played through the runtime: red |
| `a9c627c` | The mend |

Kept from round 5: `208609c` (finding 3), `cd6c140` (finding 4), the log's tools and `83a5a1a`. Beside round 4
(`2b5039e`) the code differs only by those two findings and the mend.

### The mend (`a9c627c`)

The lines-alive request asks each counter's oldest minute as well (`min(sensing_datetime) as first`). The day's log asks the
real API the same and has had an answer at every poll, the table's oldest minute 1:10 am each time. A counter's silence is
dated:

1. from its newest minute in the table, as before;
2. with nothing of it left in the table, from its newest minute as the table last showed it. That minute is kept with the
   counter's standing (`seen`, in the store), and trusted only while the table as last seen (`k.newest`) reached back as
   far as where the table now begins, so that nothing between went unseen; otherwise it is forgotten;
3. else from the table's oldest minute: "since at least" its hour.

The span "that usually sees about N people" is the span from there. I chose the kept minute over the store's last counted
hour: an hour remembered says only that the counter was seen at or after it, and a counter that counted at 1:05 am, lost
when the table emptied, would have been dated from 1 am. A table whose answer gives no oldest minute is taken to hold
fourteen hours, as before, and no minute is kept: that is every simulated table but `tests/portals.ts`, the reviewer's
included.

The caveat's last sentence now reads: "A counter with nothing left in the table keeps the since the server found while its
last count was in it; one the server never saw count is said to be silent since at least the table's oldest hour."

### Tested

`tests/portals.ts`'s table can now hold less than sixteen hours (`oldest`), and answers each counter's oldest minute where
it is asked for. `tests/quality-service.test.ts` plays the night through the runtime's `Runner` and `Store` on 17
November: empty from 1:58 to 2:43 am, back holding from 1:10 am, the thirteen counters quiet until their real first minutes
(12, 85, 123, 136, 140, 188, 87, 124, 137, 138, 180, 76, 130), and one more counter silent since 8 pm the evening before.
Again with the server stopped from 2:30 to 3 am and started on its store. At `04789ea` both fail, with the review's words
(New Quay, 2,159 people, at 3:39). At `a9c627c` no counter is dated before 1 am, and the one silent since 8 pm reads
"Missing: no count since 8 pm on 16 November, a span that usually sees about …" every hour, before and after the table
empties.

**The reviewer's scripts.**

- **`r5/night-real.mts`**, its simulated table answering each counter's oldest minute as the real API does: no sound
  counter is called missing on its own (was 11 at once, 2,880 counter-minutes). The copy is in
  `/private/tmp/claude-501/s/439898888363/scratchpad/review-r6/`; `sim.mts` differs from the reviewer's in that one answer
  only. With the table as the reviewer has it, answering no oldest minute, the adapter takes fourteen hours, as before, and
  night-real gives what it gave.
- **`r5/real-morning.mts`** on the log's real answers, given the oldest minutes the log holds: at 9:39 am I-Hub Southern
  Cross Station - Bourke Street Entrance - North reads "Missing: no count since at least 2 am, a span that usually sees
  about 940 people". It read "since at least 8 pm on 7 December … about 2,790 people".
- **`r5/upgrade.mts`**: round 4's copy runs to 9:39 am and saves its store; this tree takes over at 9:40. No poll fails,
  and from 9:40 the map is the same as this tree's run alone in all 70 minutes.

`npm run typecheck` is clean; `npm test` passes 391 with 104 skipped; `CITY=melbourne npm test` passes 567 with 46
skipped (two fewer than round 5: the reverted check's two cut-short cases and the bound's two tests go, the night's two
come).

### Measured under production's limits

`tools/movement/quality_cold.ts`, three runs per scenario on node 22.23.1 at `a9c627c`, with
`NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`:

| Scenario | Heap added at peak | Longest block | Time | Kept |
|---|---|---|---|---|
| Cold in December | 16 to 17 MB | 29 to 37 ms | 1.1 to 1.2 s | 80 KB |
| Cold in October | 16 to 21 MB | 26 to 30 ms | 2.2 to 2.4 s | 97 KB |
| Daily read of places | 9 MB | 6 ms | 0.4 s | 27 KB |

The reviewer's `measure5.mts`: cold in December adds 37 MB resident (peak 237 MB), in October 55 MB (peak 337 MB); the
daily read 3 MB; the hourly read nothing. `fail-memory`: heap after collection within 1.7 MB of where it began, peak 48 MB;
the pedestrian standings 38 KB, 2 KB more than round 4 for each counter's kept minute. `quality_replay.ts` gives what it
gave in round 4.

A correction to round 5's section: there I put a pedestrian failed poll's 1.9 ms (against 0.85) down to one more write of
the standings. The same case takes 1.9 ms here without that write, and the reviewer's own round-4 run gave 1.74 ms. The time
per poll varies from run to run; it was not a cost.

### Every reviewer script, twice

Every script of the reviewer's rounds 4 and 5 ran at `a9c627c` twice: with the simulated tables as the reviewer has them,
which answer no oldest minute, and with the copy that answers it. All exit 0. The logs are in
`/private/tmp/claude-501/s/439898888363/scratchpad/r6/plain/` and `r6/first/`.

**Without the oldest minute**, set beside the reviewer's round-4 logs with finding 4's words set aside: the same in
`alive-*`, `clocks`, `cost`, `dead`, `dups`, `empty-*`, `failed-polls`, `fail-memory`, `fall-real`, `impaired-parts`,
`late-*`, `night-real`, `odd-rows`, `ped-*`, `purge`, `real-*`, `rounds`, `slow-drain`, `strings` and `words2`.
`slow-drain` is round 4's block line for line: round 5's 44 minutes of wrong counts went with the bound. `states` differs
from its 6:36 am log by round 4's last commits, as in round 5. The rest differ by finding 3, the empty mark kept in memory:

- **`ten-minutes`** N2, the server restarted at 2:03 am: the message counts the empty answers afresh from 2:03 ("answered
  empty", then "again, 2 minutes after the first time" at 2:05). The same polls fail and the map is the same.
- **`lines-rows`** R5: two more failed polls, and the map empty from 5:00 to 5:05 pm, as round 5's section says.
- **`restart`**: a process restarted on its store at every poll differs from one running throughout in 6 and 8 polls of
  239, where the table stops and where it empties; 5 and 7 with the words "again, N minutes after the first time" set
  aside. Restarted at every poll, it never reaches a second empty answer and keeps failing. Where the table stops, the map
  is the same and only the poll fails (5:12 to 5:32 pm). Where it empties, the map keeps the old counts from 2:12 to 2:42
  pm, where the running process shows the feed missing since 1:20 pm.

**With the oldest minute**, as the real API answers it, six change:

- **`night-real`** and **`real-morning`**: as above.
- **`cost`** C4 and C5, the night: without it, counters stay on their usual all morning; with it, none is on its usual
  from 6:39 am to 7:14. In C5, looked at closely, they are four sound counters that read "Missing: no count since at least
  2 pm on 16 November" at 5 am and are still on their usual at 7 am (Birrarung Marr East, COM Pole 2837 - Boyd Park, RMIT
  Building 51, Pumping Station No.2); with it, none is called missing.
- **`ten-minutes`** N4, the table back holding only the minutes from 2:07 am: with it, no counter is on its usual from
  5:39 am; without it, some still are at 5:43, where the span ends.
- **`fail-memory`**: its heap figures only.
- **`late-dead`**: the mend's cost, below.

**The cost: a dead counter after a long stop.** In `late-dead` the table stops for a time, loses its minutes, and comes
back with 30% or 70% of the counters dead for good. When it comes back, its oldest minute is the first after the stop, and
the server never saw the minutes between. So each counter's kept minute is forgotten, and a dead counter is silent "since
at least" the table's return. A quiet counter's usual since then stays under 100 people for hours. Until it reaches 100,
the counter is counted with nothing in the table, and off the map (round 4's rule). Dead counters off the map, with the
oldest minute answered (in brackets, without it):

| Stop | Dead of 99 | 1½ hours after the table is back | 7½ hours after |
|---|---|---|---|
| 3 hours | 31 or 67 | none (none) | none (none) |
| 30 hours | 31 | 4 (none) | 2 (none) |
| 30 hours | 67 | 10 (none) | 6 (none) |
| 9 days | 31 | 1 (none) | none from 3½ hours (none) |
| 9 days | 67 | 3 (1) | 1 (none) |

The other dead counters are called missing, or shown on their usual with the feed down. The sound counters called down on their own are the same in number with and without it. The probe is
`/private/tmp/claude-501/s/439898888363/scratchpad/r6/late-dead-probe.mts`.

I left it. The night empties the table every night; a stop that loses the table's minutes has not been seen in the log.
The way to mend it is to keep a counter's minute across a span in which the server watched the table hold nothing
newer, so that a dead counter reads "no count since" its last minute before the stop. The risk is `ten-minutes` N4's case:
a table that comes back having lost minutes the server never saw would date a counter that counted in them from before
them. Which to prefer is yours.

### Left as it was

- **The look again** at the hour before is still asked only while that hour is within fourteen hours of the newest
  minute. After the table empties, the hour judged before it is no longer whole in the table; its look holds fewer people
  and is set aside, as round 4 sets it aside.
- **A counted counter with nothing in the table** is off the map until its minutes come (round 4's rule). In the review's
  night-real, 14 were off the map at 2:44 am and none at 8:49 am.
- B, C and D of the sixth review are round six, after this; E waits for the log.

## The quiet counters at night (the seventh review, 1)

The seventh review passed the night mend for tonight and found its cost wider than my account. A counted counter with
nothing in the table was left off the map (`melbourne-sensors.ts:154`, round 4's rule). The review's `night-map.mts` put
the thirteen quiet counters off the map for 1,933 counter-minutes every night, from the table's return until each counts
again (round 4: 1,164 off the map and 795 with false words). The same held after a long stop that loses the table's
minutes, and after a start with no store: a counter dead from 8 pm was off the map from 3 am to 9:39 am. Decided: while
the counts table knows such a counter, it is shown on its usual, named as the usual, with the plain fact for its words
("No count for this hour."), and its standing does not move until the rule for missing is met.

### The mend (`9455aef`)

One condition. A counted counter with no count for the hour judged is off the map now only where the counts table has no
usual for the hour; with nothing in the table it is shown as one with no minute in the hour always was: on its usual,
"No count for this hour.", or "The counts for this hour so far are too few to show." while the hour's minutes are still
landing and it would fail as it stands. Its
standing was already moved only by the rule: a counter with nothing in the table is judged only on a whole look, over the
hours since its kept minute or since the first whole hour the table holds, and called missing when they usually see 100
people. Nothing else changes: the feed's judgement, what is stored, and the words of a counter called missing.

### Tested

`tests/quality-service.test.ts`, through the runtime's `Runner` and `Store`, red at `79a2dc2` and green at `9455aef`:

- **The night** (and the night with the server stopped from 2:30 to 3 am) now also asks that, from the table's return, the
  thirteen and the counter silent since 8 pm are on the map at every minute it holds anything, each either a count or on
  its usual named as the usual with "No count for this hour.", the hour still loading, or "Missing: no count since …".
  Red: 2,420 and 2,220 counter-minutes off the map.
- **A start with no store at 3 am**, after the table is back: the same of the fourteen from the first look; the silent
  counter reads "No count for this hour." until the rule is met and then "Missing: no count since at least 2 am, a span
  that usually sees about … people" (2 am is the first whole hour the table holds). Red: 2,500 counter-minutes off the map,
  and the plain fact never shown.
- **The table stopped for 30 hours and its minutes lost**, a third of the counters dead from an hour before: each dead
  counter on the map throughout, and more than half of them called missing eight hours after the table is back. Red: 3,966
  counter-minutes off the map.

`npm run typecheck` is clean; `npm test` passes 411 with 106 skipped; `CITY=melbourne npm test` passes 588 with 47 skipped
(the plan branch's tests included).

**The reviewer's scripts.**

- **`r6/night-map.mts`**: the thirteen quiet counters off the map 0 counter-minutes (was 1,933), on their usual with "No
  count for this hour." 1,947, called missing 13 (as before). Counter 134, dead before any look, reads "No count for this
  hour." until it is called missing (was off the map). With one row's oldest minute dated 1970 or three days back, the same
  for the thirteen.
- **`r6/store.mts`**: started with no store at 3 am, counter 56 (dead from 8 pm) reads "No count for this hour." until
  9:39 am and 134 until 7:39 am (both were off the map). In four of the other five starts, 134 reads "No count for this
  hour." until 4:39 pm, where it was off the map; the rest is as it was.
- **The `late-dead` probe**: no dead counter off the map at any hour, with the oldest minute answered or not (was up to 10
  of 67).

**The whole suite**, from a copy of the reviewer's folder (`/private/tmp/claude-501/s/439898888363/scratchpad/r7/rq/`, so
that nothing is written into theirs), at `9455aef`: every script of rounds 4 to 6, once with the table answering no oldest
minute (`NOFIRST=1`) and once answering it, 82 runs, all exit 0. Set beside the runs at `a9c627c` (theirs where they ran
it, mine otherwise), every difference is a counter now on its usual where it was off the map; no poll fails that did not,
no count changes, and no counter is called missing that was not:

- `night-real`, `first-field`: most off the map after 1 am 14, now 0, in every form of `first`; with it answered, still no
  sound counter called missing; without it, the fallback's 11 as before.
- `cost` C4 and C5: 7 counters on their usual at 2:44 am, where they were off the map.
- `ten-minutes` N4 and N5: 12 and 62 on their usual at 3:39 and 2:49 am, where they were off the map.
- `late-dead`: the dead counters at the first looks after the table's return, up to 31 at once, with "No count for this
  hour." where they were off the map.
- `real-morning`, `real-restart`, `log-replay`: counters 124 and 134 on their usual with "No count for this hour." from
  9:14 to 9:38 am on the log's real answers, where they were off the map. (The reviewer's `real-morning` passes no oldest
  minute; my copy that passes the log's gives the same with it, and 134 then "since at least 2 am" at 9:39.)
- `takeover-log`: the same as the review's, 0 polls failed.

The lines, Casey and every other script: the same.

### Measured under production's limits

On node 22.23.1 with `NODE_OPTIONS='--max-old-space-size=640 --expose-gc'`, at `9455aef`. The pedestrian poll on the log's
real answers (the review's `ped-poll.mts`, three runs): 6.3 to 6.4 ms a poll, slowest 7.1 to 8.4 ms, heap 12.6 MB before
and 13.1 MB after 2,000 polls, peak 29 to 30 MB; the review gave 6.3 to 6.5 ms, heap 12.0 to 12.5 MB and peak 29 MB
at `a9c627c`.
`fail-memory`: the pedestrian cases' heap after collection within 0.6 MB of where it began, the standings 38 KB.
`quality_cold.ts` and `measure5.mts` read the count lines' adapter, which this does not touch: cold in December 16 to 17
MB and 30 to 32 ms, cold in October 18 to 22 MB and 32 to 35 ms, the daily read 16 to 20 MB and 6 to 7 ms (9 MB at
`a9c627c`; the same code, so the run's own variation); `measure5` resident 44 MB, 54 MB, 5 MB and nothing. `quality_replay.ts`
as before.

### Left for round six

The caveat says nothing of a counter on its usual with "No count for this hour."; its words come with D. Counter 134 after
the take-over still reads round 4's "since at least 8 pm on 7 December", and a stray old `first` still widens a never-seen
counter's "at least" (to "since at least 3 pm on 8 November" in `night-map` with one row dated 1970): both are the
review's point 3, with B, C and D.

## B, C, D and the two lesser things (the seventh review, 2 and 3)

On `40209e9` (item 1, which is on the plan branch's `fb7d67e`). B is built and tested, and is not to be live before the
day's log is whole (9:15 am on 9 December); C, D and 3 do not wait on it.

| Commit | What |
|---|---|
| `54fa874`, `e06b62d` | B, the both-ways bound: tests (red), then the code |
| `01ba25a`, `d4df68d` | C, the lines-alive check's ten-minute bound, and the count lines' Sources words |
| `69913c1`, `960fcf4` | 3a and 3b: tests (red), then the code |
| `fc4fa3a`, `a660892` | D, the pedestrian caveat |

### B, the both-ways bound (`e06b62d`)

Round 5's ten-minute bound (`6e6829d`) comes back in the review's both-ways form. A look at the hour shown that holds
fewer people (or rows from fewer lines) than when it was last read fails the poll, the list as it was, until such looks
have stood ten minutes, as in round 5. Then the look is taken, so that the polls stop failing, and its hour is marked as
fallen (`fell`). While that hour is the one shown, a look at it is judged as it stands: shown as counts if it qualifies
against the usual (40%), else every counter shows its usual for the hour, with "The counts for this hour so far are too
few to show.", and no standing moves, the feed's or the counters'. The whole look again at that hour is set aside. The
mark is kept with the feed's standing, and so survives a restart; the marks of the failing run (`lesser`, `empty`) stay
in memory only, as finding 3 has them. Casey's counters are not judged by share, so for Casey the bound only takes the
look and sets aside the look again.

**Tested**, red at `40209e9` and green at `e06b62d`:

- `tests/quality-portal.test.ts`, the pedestrian cut at 8%, 12.5%, 20%, 30%, 35% and 60% for half an hour, and at 8% and
  30% for nine minutes: two failed polls; no count under half the hour's shown; the feed never shown impaired; every
  counter on its usual at each poll after the take while the cut lasts below 40%, and none at 60%; counts again after it.
- The count lines' third and Casey's: one failed poll; at the taken poll every line on its usual (a third of the lines is
  short of the usual), Casey's counters shown as they stand.
- `tests/quality-service.test.ts`, through the runtime: every sum at 30% from 4 pm to 4:30, and again with the server
  stopped from 4:20 to 4:25 and started on its store. The fallen hour is never shown as counts, the feed never impaired,
  and the map is current from the take. With `fell` left out of the store, the restart case shows 495 counts under half
  the hour's.

**The band, 12.5% to 40%.** The review's `cost.mts`, its pedestrian cuts swept over shares of 8% to 60% (my copy,
`r7/rq/r5/cost-band.mts`), at `40209e9` and at `e06b62d`, minutes from 3:50 pm:

| Every sum at | Before B (C1, C2, C3) | B, C1: half an hour | B, C2: that hour for good | B, C3: 100 minutes |
|---|---|---|---|---|
| 8%, 12.5% | 5 failed polls, 44 minutes stale, 8 with nothing on the map; C3 impaired 175 | usual 20 | usual 25 | usual 25, then impaired 180 |
| 20% to 39% | the same; C3 wrong 60 minutes | usual 20 | usual 25 | usual 25, then **wrong 65** |
| 42% | the same; C3 wrong 60 | **wrong 20** | **wrong 25** | **wrong 90** |
| 60% | the same | right | right | right |

With B: 3 failed polls, 14 minutes stale, and the map never empty. "Wrong" is the review's measure: a count under half
the hour's whole count, here on 97 counters. Two kinds remain:

- **A fall to between 40% of the usual and half the count** is shown as counts, as decided: at 42%, Melbourne Central
  shows 788 for an hour it counted 1,877, 20 minutes in C1. Before B the polls failed for 44 minutes instead.
- **A first look at an hour in the band** (C3, the hour after the fall, read at 20% to 39% when the hour turns at 4:36)
  is `short`, and round 4's rule shows it as counts; B does not touch it. Before B: 60 minutes; with B, 65, since B's
  polls succeed when the hour turns, where round 4's were still failing.

**The slow drain**, the review's `slow-drain.mts` (70% from 1:18 am, 40% from 1:28, 15% from 1:38, 5% from 1:48; empty
1:58 to 2:43): before B, 7 failed polls, no wrong counts, impaired 169 minutes, counts again at 4:38; with B, 7 failed
polls, **44 minutes of wrong counts**, as round 5, missing 25, counts again at 2:43. Traced minute by minute
(`slow-drain-probe.mts`):

- 1:34 to 1:39: the hour from 11 pm taken at 5,968 people of the 14,930 first read, which qualifies against the usual; 77
  of 95 counters under half their count. The first kind above.
- 1:39 to 2:18: the hour from 12 am first read at 714 people, `short`, shown as counts by round 4's rule (58 under half);
  kept on the map while the polls failed (the hour falling to 234, then the table empty) until the feed was taken as
  missing at 2:18. The second kind. Round 4 shows none of it only because the runtime's backoff had its polls failing from
  1:20 to 1:49, and the first look it took at 12 am held 5%.

Of the 44 minutes, 39 come from a first look at an hour in the band. Whether such a look should show counts is a decision
the review has not made; tonight's log says how the real table drains (E). The review's C4 and C5 (the night draining
over 20 minutes, and emptying at once) show no wrong counts, before or with B. The count lines' C6 to C8: no wrong
counts; with B, all but 8% of an hour's rows gone puts every line on its usual for 30 minutes (C6) and 15 (C8), where
before the list stayed as it was with the Sources panel stale for 44 and 29 minutes.

### C, the lines-alive check's ten-minute bound (`d4df68d`)

Round 5's check (`b298ebf`) had no bound: one line gone from the answer for good put the whole feed on "Missing since …"
for forty days. Now a line left out of the lines alive whose row the store holds from the days asked over fails the poll,
the list as it was, until that line has been left out for ten minutes; when each line was first left out is kept in
memory only, as the empty answer's mark is. Then it is that line's absence: the answer is taken, the line is taken as
last counting in its newest row the store holds, and the others keep their counts. So a retired line is dated from its
last row, "Missing: no count since 12 pm", where round 4 says "since at least" eight days back. A restart begins the ten
minutes again: while a retired line's newest row is within the eight days asked over, each restart costs one failed
poll. An empty list is the API answering empty, as in round 4.

The failed polls' words are now a visitor's: "count lines: the list of lines that counted since 11 am on 8 November
leaves out 3 lines that did, as it has for 4 minutes"; "count lines: the list of lines that counted since … answered
empty"; "count lines: the hour from 1 pm answered empty" (round 4: "the newest hour's rows, or the lines alive, answered
empty").

**Tested**, red at `e06b62d`:

- The two tests of the fourth review's finding 3 again cut the list to ten lines as well as emptying it (round 5's): that
  poll fails with the words above, the list as it was, the feed counted, no line down.
- One and three of 40 lines taken out of the API for good at 2 pm (a line retired and its rows purged), the server
  restarted on its store at 9 am the next day, nine days in all: the polls fail at 2 pm and at the restart and at no other
  time; the feed counted throughout; no other line down; each line taken out is shown down with "no count since 12 pm"
  through the nine days, also after its rows leave the eight days asked over. Red: the words, and 356 and 1,068
  counter-polls with "since at least" eight days back.

**The reviewer's scripts**: `r5/purge.mts`, one and three of 60 lines out for good over 45 days: 1 failed poll in 4,337,
some line shown as a count 100% of the time. `r4/alive-part.mts`, the list cut to 10, 100 and 180 lines at 5:22 am: 1
failed poll, no line down, as round 5.

### 3a. A since round 4 had dated is dated again (`960fcf4`)

How far back the server has followed the table without a gap is kept with the standings (`reach`): the oldest minute
the table has shown since the server last lost sight of it (a poll whose table begins after the last one ended). A
counter down for a silence said to have begun "at least" at an hour before `reach` is dated again: from when it stepped
down, where that is later than its reason's since (a count the server saw), else from where the table reaches; to its
oldest minute in the table, or to now where it has none. If those hours are not enough to call it missing, it is
counted. A table that answers no oldest minute keeps no `reach`, and nothing is dated again.

**Tested** (`tests/quality-service.test.ts`, red at `d4df68d`): the morning after the night of 17 November, the table
answering no oldest minute until 9:40 am as round 4 asked it, the server then restarted on its store. Before the restart
a counter dead three days reads "Missing: no count since at least 4 am on 16 November" and one silent since 8 pm "Missing
since 8 pm on 16 November: no count since at least 2 pm on 16 November". From the restart they read "Missing: no count
since at least 2 am, …" and "Missing: no count since 8 pm on 16 November, …", and none of the thirteen that counted again
is shown down two hours after its first minute. Red: 282 counter-minutes with an "at least" before 2 am after the restart.

### 3b. What one counter's oldest minute may say (`960fcf4`)

One counter's oldest minute is where its own rows begin; a stray old row says nothing of where the table does. The
table's oldest minute is now the third oldest of the counters' (the newest of them where fewer than three answer). On
the day's log the third oldest was the oldest at every one of the 55 polls so far. **Tested**: a start with no store at
3 am, one counter's oldest minute answered as 1 January 1970, a year back and three days back: a counter dead three days
reads "No count for this hour." and then "Missing: no count since at least 2 am", in each. Red: "since at least 2 am on 9
November" (the eight-day cap) and "at least 4 am on 14 November".

### D, the words (`fc4fa3a`, `a660892`)

The pedestrian caveat's last sentences now read: "An answer that cannot be right (an empty one, or an hour holding fewer
people than when it was last read) is a failed poll, and the map keeps what it had for forty minutes. An hour still
holding fewer people ten minutes on is shown as it stands if the counters together count 40% of their usual, and by every
counter's usual if not. A table two hours behind, or answering empty for ten minutes, is the feed gone quiet, every
counter shown by its usual. A counter with nothing left in the table is dated from its last count the server saw; one the
server never saw count is said to be silent since at least the table's oldest hour." Before them, after the counter
judged down: "A counter with no count for the hour shown and not called missing shows its usual the same way, saying 'No
count for this hour.'" Round 5's "the City revising it" is not brought back. The count lines' Sources words are under C.

### Tested, all together

`npm run typecheck` is clean; `npm test` passes 411 with 112 skipped; `CITY=melbourne npm test` passes 602 with 47
skipped (14 more than at `40209e9`: B's 8, C's 2, 3's 4).

**The whole suite**, from my copy of the reviewer's folder (`/private/tmp/claude-501/s/439898888363/scratchpad/r7/rq/`),
at `91edd36`: every script of rounds 4 to 6, once with the table answering no oldest minute and once answering it, 82 runs,
all exit 0. Beside the runs at `9455aef` (item 1), every difference is B's, C's or 3a's:

- **B.** A cut costs 3 failed polls where it cost 5, and no minute with nothing on the map (`failed-polls`: 8, 23 and 48
  minutes before). A fallen hour short of the usual is shown by every counter's usual where the polls failed (`rounds`,
  `odd-rows`: "no count shown" in 4 polls; `lines-rows` 3 failed polls where 5). `failed-polls` 1c, one counter's hour
  lowered by one person for good twenty minutes after each hour is first shown: 26 failed polls and 74 minutes stale,
  where it was 42, 236 and 48 minutes with nothing on the map; the lowered hour qualifies and is shown as counts.
  `impaired-parts` P2: 10 polls fail where 22 did. `cost` and `slow-drain` as above.
- **B's cost on restarts.** `restart`: a process restarted on its store at every poll differs from one running throughout
  in 13 of 239 polls (was 0): the mark of the failing run is in memory only, so each start begins the ten minutes again,
  and it keeps failing where the other takes the look. Round 5 had the same (6 and 8 polls).
- **C.** `alive-part`: 1 failed poll and no line down, where item 1 had 852, 796 and 328 line-polls down with "Missing: no
  count since at least 3 am on 2 November". `purge` and `alive-empty`: the words.
- **3a, with the oldest minute answered.** `takeover-2`, on the log's real answers: 134 reads "Missing: no count since at
  least 2 am, …" from the take-over at 12:00, where it read "since at least 8 pm on 7 December". `store`, the server down
  from 1:30 or from 11 pm to 3:10 am, across the emptying: the table now begins after the last minute the server saw, so
  it has not followed the table without a gap, and 134's "since at least 1 am on 16 November" is dated again. It reads "No
  count for this hour." from the start to 7:39 am, then "Missing: no count since at least 2 am". `late-dead`, after the
  30-hour and 9-day stops that lose the table's minutes: at the first look after the return, 6 and 3 counters read "No
  count for this hour." where they were down "since at least" a time before the stop.
- The store's standings are 22 bytes larger (`reach`).

Everything else is the same, the Casey scripts included.

### Measured under production's limits

Node 22, heap limit 721 MB, at `91edd36`, beside item 1's run at `9455aef`:

- `fail-memory`, 3,000 failed polls a millisecond apart, so the ten minutes never pass. Pedestrian, an hour holding fewer
  people: 2.31 ms a poll where it was 1.16, longest block 122 ms where 60. Count lines, the hour holding fewer lines:
  4.40 ms where 2.23, longest block 235 ms where 125. What is new on that path is B's mark of the failing run, set
  through the standings, which are copied and written at every failed poll (38 KB and 72 KB); the empty answers, which
  do not set it, take no longer. In the runtime a failing run now lasts ten minutes, two or three polls. Heap after collection +0.6 MB and +1.8 MB (item 1: +0.6, +2.6). The empty answers and
  Casey's as before: 1.69, 3.37 and 0.09 ms.
- `quality_cold`, three runs each: cold in December, peak heap added 15 to 17 MB, longest block 28 to 31 ms, 1.3 to 1.4 s
  (item 1: 16 to 17 MB, 30 to 32 ms, 1.5 s); cold in October 18 to 21 MB, 29 to 31 ms, 2.4 to 2.5 s (18 to 22 MB, 32 to
  35 ms, 2.7 to 2.9 s); the daily read 16 to 17 MB, 6 to 7 ms, 0.4 s (16 to 20 MB, the same). Resident added (`measure5`):
  32, 49, 7 and 0 MB, cold December, cold October, daily and hourly (44, 54, 5 and 0).
- `ped-poll`, 2,000 sound polls: 6.44 to 6.57 ms a poll (item 1: 6.3 to 6.4), slowest 7.8 to 16 ms, heap 12.6 to 13.1 MB,
  peak 28.6 to 29.8 MB, standings 34,003 bytes.
- `quality_replay`, the count lines' fourteen months: the same, step for step.

### Left

- **Whether a first look at an hour in the band should show counts.** Round 4's rule shows a first-read `short` hour as
  counts; with B it is 39 of the slow drain's 44 minutes of wrong counts, and C3's 65. Yours to decide; tonight's
  emptying (E) says how the real table drains.
- **B is not to be live before 9:15 am on 9 December.** C, D and 3 sit after B on the branch and touch the same files, so
  taking them without B is not a clean pick.
- **What a restart costs.** B's mark of the failing run is in memory, as finding 3 has it: a restart begins the ten
  minutes again (`restart`: 13 of 239 polls). C's marks likewise: while a retired line's newest row is within the eight
  days asked over, each restart costs one failed poll.
- **A saving not made.** B writes the standings at every failed poll, though the mark changes only at the first; it
  could write only then. Not done, since the suite ran at `91edd36`.
- **E**, when the log is whole at 9:15 am: its summary, tonight's emptying, whether every answer carried `first`, what it
  says for the second looks, the table's reach, and whether the third oldest first is still the oldest.

## Round seven: the four mends and the two decisions on round six

On `cd66d79`. Like round six, it is not to be live before the day's log is whole (9:15 am on 9 December). Its commits
and tests name the five items "the seventh review, 1" to "5", in the order of the message that asked for them; two of
round six's tests carry "the seventh review, 3" for the review before.

| Commit | What |
|---|---|
| `78acdb2`, `493665b` | 1, B's and C's marks kept in the store: tests (red), then the code |
| `df3aef5` | 2, the whole look of a fallen hour: a test, red with that look judged |
| `50bcd57`, `7de1cb3` | 3, a counter down keeps its standing when its since is dated again |
| `5ef1a16`, `de9eb41` | 4, the band: the hours after a fallen hour, and the nine tenths |
| `e6a4dd3`, `ec26d2c` | 5, the words of an hour that fell |
| `08d27ab` | 4, the two-hour bound: a test |

### 1. B's and C's marks in the store (`493665b`)

When the looks at the hour shown began to hold fewer (`lesser`), and when each line was first left out of the lines alive
(`left`), are kept with the standings in the store; `sound()` keeps each where it is not after now. The empty answer's
mark (`empty`) stays in memory. The first failed poll of a run alone writes the mark (`lesserFailed` wrote the standings
at every failed poll).

**Tested**, a minute at a time through the runtime (`tests/quality-service.test.ts`, red on `cd66d79`'s code):

- the pedestrian cut at 30% from 4 pm, the server restarted on its store at 4:05 and at 4:13: no stale minute from 4:15,
  as with no restart. Red: stale at 4:15, 4:16, 4:17 …
- one count line of 40 taken out of the API for good at 2 pm, with no restart and restarted at 5 pm: no stale minute from
  2:45, the feed counted, no other line down. Red: failed polls at 5:14, 5:15 and 5:16 pm after the restart.
- `tests/quality-portal.test.ts`, the retired lines restarted the next morning: the polls fail at 2 pm only (was 2 pm and
  the restart).

**The reviewer's `restart-bc`** at `de9eb41`: B1 (restart at 4:05) 4 failed polls and 11 minutes stale, B2 (4:13) 3 and
13, as no restart (3 and 14) — at `cd66d79` 19 and 27; B4 (down 4:05 to 4:25) 2 failed polls and 5 minutes; B9 11
minutes; C1 19 minutes; C2 and C3 no failed poll at the restart (were three). **A start with no store is unchanged**: C4
14 minutes with no count lines on the map and the error in the Sources panel, and B5 25 minutes of wrong counts (a first
look at an hour in the band, shown by round 4's rule as decided). With no store there is no mark to keep; the ten
minutes there guard a list cut short as they do elsewhere.

### 2. The whole look of a fallen hour (`df3aef5`)

`tests/quality-portal.test.ts`: every sum at 8% (and, with 4, 30%) for 100 minutes from 4 pm, past the turn of the hour
shown at 4:36: the feed's standing never down for the hour that fell (2 pm). With the reviewer's m8 (the `o.whole` branch
of `fell` removed) it is red, 24 polls with the feed down for the hour that fell, and no other test fails; so too at
`de9eb41`.

### 3. A counter down keeps its standing when dated again (`7de1cb3`)

A counter with no minute in the table whose silence is dated again stays down: its since is dated from where the server
can date it and its words change; it leaves missing when it counts. It is dated as its own judgement of the hour dates
it: where the hour judged is before the first whole hour the table holds, from that hour. (Dated from the first whole
hour, the next look at the hour before it widened the since again and the one after took that as a count the server saw,
dropping "at least".) A counter with a minute in the table is counted, as before, if the hours before that minute are not
enough to call it missing.

**Tested** (red on `df3aef5`'s code): the night of 17 November, a counter dead before any look, (a) the table back at
2:43 am holding only the minutes from 2:07, (b) the server stopped from 1:30 to 3:10 am and the table back from 1:10:
missing before the emptying, and after it "Missing: no count since at least …" at every minute. Red: 240 and 150 minutes
of "No count for this hour.".

**The reviewer's `night-map-keep`**, the table back from 2:07 (`KEEPMIN=127`): 134 reads "No count for this hour." only
before the server first calls it missing on the 16th; after the emptying "Missing: no count since at least 2 am" to 4:38
and "… at least 3 am" after (at `cd66d79`, "No count for this hour." to 7:38). The thirteen quiet counters as before (706
counter-minutes missing, 1,254 "No count for this hour.").

### 4. The band (`de9eb41`)

**The hours after a fallen hour.** The fallen hour keeps its mark (`fell`), so its look again, whole, is set aside however
long the hold lasts. A first look at an hour after it, while every hour since it has been held back, is held to its test:
shown as counts only if it qualifies against the usual, else every counter on its usual and no standing moved; the newest
so held is kept (`hold`, stored). The hours held back are never looked at whole: the feed's last hour judged stays the one
that fell. An hour after it that qualifies ends the hold, as does a gap of an hour. **I bound the hold at two hours after
the hour that fell**, the span after which a table with nothing newer is taken as gone quiet: unbounded, a real failure of
most counters just after a portal cut would never step the feed down. The reviewer's src66b moved the mark itself to the
next hour; then the fallen hour's look again was judged: at 8% past the turn "Impaired: the hour from 2 pm held 8%" from
4:44 for an hour (its own run of `cost.mts` C3). Yours to confirm or change, the bound especially.

**The nine tenths.** The fallen hour's look, once taken, is shown as counts only if it qualifies against the usual and
holds nine tenths of the most it held before it fell (`fellFrom`, stored). Pedestrians only: a count line's look holds
lines, each line's row whole or none, so a fallen hour shows no line's count short; held to nine tenths it would put
true counts on their usual. Casey's channels are never judged together, as before.

**Tested** (red on `7de1cb3`'s code): the pedestrian cut for half an hour at 42% and 60% now on every counter's usual (were
counts), 95% shown; the cut past the turn at 8% and 30%: no count under half its hour's, the feed never down (were 12 polls
each, impaired and wrong); the table draining by degrees before it empties, through the runtime: no count under half its
hour's (red: 44 minutes).
The bound (`08d27ab`): every sum at 8% from 4 pm for good, most counters failing just after the hour shown fell: the
feed never down for the hour that fell or the two held after it, and impaired at every poll from 7 pm. With the bound
lifted, the feed is never shown impaired.

**Measured** (`cost.mts`, `cost-band.mts`, `slow-drain.mts`, `failed-polls.mts` at `de9eb41`):

| | `cd66d79` | `de9eb41` |
|---|---|---|
| C1 (half an hour), 8% to 39% | usual 20, wrong 0 | the same |
| C1 at 42% | wrong 20 | usual 20 |
| C1 at 60% | right | usual 20 |
| C2 (that hour for good), 8% to 39% | usual 25 | the same |
| C2 at 42% | wrong 25 | usual 25 |
| C3 (100 minutes, past the turn), 8% to 12.5% | usual 25, then impaired 180 | usual 90, never impaired |
| C3, 20% to 39% | usual 25, then **wrong 65** | usual 90 |
| C3 at 42% | wrong 90 | **wrong 65** |
| C3 at 60% | right | usual 25 |
| the slow drain | **wrong 44**, missing 25 | wrong 0; "too few" 39, missing 30; counts again at 2:43 |
| C4, C5 (the night) | no wrong counts | the same |
| lines C6 to C8 | no wrong counts | the same |

Failed polls 3 and 14 minutes stale in each cut, as round six. **One case left**: a cut that holds every sum at 42% past
the turn shows the hours after the fallen one as counts, 65 minutes, for they qualify against the usual (40%) and are not
held to the nine tenths, having held nothing before. Holding them to nine tenths of the fallen hour's share of its usual
before it fell would end it; not done, as not decided.

**What the nine tenths does in `failed-polls`.** In 1c (one counter's hour lowered by one person for good twenty minutes
after each hour is first shown), nothing: the lowered hour holds far more than nine tenths and qualifies, and is shown as
counts as in round six: 26 failed polls, 74 minutes stale, counts throughout. 1d (every hour revised down 3%): 3 failed
polls, counts throughout. **It costs where an answer too high is put right.** In 1a (every sum doubled from 2 pm to 3 pm,
then right) the hour from 1 pm, read doubled and then put right, holds half of what it held, and every counter shows its
usual with the new words for 25 minutes (3:14 to 3:39 pm) where round six showed the true counts; in 1b (one answer
doubled, at the poll nearest 2:40 pm) for 40 minutes (2:59 to 3:39). The server cannot tell an hour put right from an
hour cut. `odd-rows` G1c is 1a again (5 polls).

### 5. The words of an hour that fell (`ec26d2c`)

A counter on its usual for the fallen hour says "The counts for this hour fell after they were first shown."; for an hour
after it held back, as for an hour whose counts so far would fail, "The counts for this hour so far are too few to show."
The caveat now reads: "An hour still holding fewer people ten minutes on is shown as it stands if the counters together
count 40% of their usual and nine tenths of what the hour held. If not, every counter shows its usual, saying 'The counts
for this hour fell after they were first shown.' For two hours after it, an hour short of 40% of the usual is shown by
every counter's usual too."

**Tested** (red on `de9eb41`'s code): the band at 42% and 60% and the cut past the turn at 8% and 30% give the fallen hour
the new words and the hours after it the old; the caveat in the registry carries the new sentence; the new words are not
the old and say nothing of counts still to come.

### Checked

- Typecheck clean; `npm test` 412 passed (one more), `CITY=melbourne npm test` 615 passed (thirteen more).
- **The whole suite** at `ec26d2c`, the scripts of rounds 4 to 7 (49), each with and without the table's oldest minute,
  set beside round six's run at `cd66d79`: every difference is one of the five.
  - 1: `restart`, a server restarted on its store at every poll, differs from one running throughout in 0 polls of 239
    (was 13).
  - 3: counter 134, dead before any look, in `store all`: "No count for this hour." only until 4:39 pm on the 16th,
    before the server first calls it missing, then missing throughout (was "No count for this hour." again after the
    emptying, to 7:39 am). `late-dead`, the table stopped 30 hours with 70% of the counters dead: six more called missing
    at the return. `stop30`: 3,480 counter-minutes of "No count for this hour." on dead counters (3,900 at `cd66d79`).
  - 4: `cost` and `slow-drain` as in the table above; in `rounds` and `odd-rows` the fallen hours of B and G2c on every
    counter's usual, and G1c, which is `failed-polls` 1a, 5 polls on the usual.
  - 5: the new words, wherever a fallen hour is held back (`cost`, `failed-polls`, `odd-rows`, `rounds`, `restart-bc`,
    and `slow-drain`, 5 minutes before the hour after it reads "…too few to show.").
  - Timing only in `ped-poll` and `fail-memory`, run beside the mutants; measured apart below.
  - The round-seven scripts: `restart-bc`, `casey-words` and `night-map-keep` as at `de9eb41` but for the words;
    `night-map-stray`, all five cases, as the reviewer's run at `cd66d79`; `unknown-counter`, `takeover-log7`
    both ways, and `stop30` but for item 3, as at `cd66d79`.
- **Mutants**, each a copy of `ec26d2c` with one thing put back, against the five quality test files: all thirteen caught.
  Round six's: m1 (the lesser look never taken) 15 tests, m3 (the fallen hour shown) 15, m4 (a line left out never
  taken) 4, m6 (the oldest of one row) 3, m8 (the fallen hour's whole look judged) 1. This round's: `lesser` not stored
  16, `left` not stored 6, a re-dated counter un-called 2, no hours held after 3, no nine tenths 3, the words of a fallen
  hour as "…too few to show." 9, `fell` not stored 12; the hold unbounded passed every test, and fails the bound's test
  (`08d27ab`).
- **Node 22 at 640 MB** (as round six's measures): a failed poll that sets B's mark 1.35 ms for pedestrians and 2.48 ms
  for lines (2.31 and 4.40 when every failed poll wrote the standings); a pedestrian poll 5.9 ms (6.5); the cold starts,
  the daily download and the replay as before. The cold October download's peak heap spreads 104 to 119 MB over six runs
  at this tree and 104 to 109 MB over three at `cd66d79`, interleaved: within what collection's timing moves, as far as
  three runs tell.
- **Seen in passing, as at `cd66d79`**: with no oldest minute in the answer, the take-over on round 4's store
  (`takeover-log7`) ends with Southern Cross North reading "Missing since 2 am: no count since at least 11 pm on 7
  December, …"; with it, "Missing: no count since at least 2 am, …". The day's log says whether every answer carries it (E).

### Left, and yours

- **The two-hour bound** on the hours held after a fallen hour (item 4): mine, tested, to confirm or change.
- **The nine tenths for pedestrians only**: a count line's row is whole or none, so the lines keep round six's rule.
- **What it costs**: an answer too high put right is held back as a cut (`failed-polls` 1a, 25 minutes; 1b, 40).
- **C3 at 42%**: the hours after the fallen one, 65 minutes of wrong counts, since they qualify and held nothing before.
- **A start with no store** (`restart-bc` C4 and B5) as before: 14 minutes with no count lines on the map, 25 minutes of
  wrong counts.
- **E**, when the log is whole (9:15 am on 9 December).

## Round eight: the five things of round seven's review

On `95e3af1`. Like rounds six and seven, it is not to be live before the day's log is whole (9:15 am on 9 December).
Its commits and tests name the five items "the eighth review, 1" to "5", in the order of the message that asked for them.

| Commit | What |
|---|---|
| `b3a17b2`, `9ce72ce` | 1, the look again at the turn taken at once: a test (red), then the code |
| `daf4932`, `ffe6f16` | 2, the hours after held only while the fallen hour's last look failed |
| `2914e0d`, `add5c66` | 3, the end of the hold dated from the first hour held that failed |
| `fe73a6a` | 4, three tests: two runs, slow steps, the lines not held to nine tenths |
| `edf9dd6`, `9e76986` | 4, a gap no longer ends the hold: a test (red), then the code. **Yours to keep or revert** |
| `a50cf70`, `8e3d704` | 5, the words of the hours held after a fallen hour, and both caveats |

### 1. A cut that begins in the ten minutes before the turn (`9ce72ce`)

The look again at the hour shown, whole, once a newer hour has come, holding fewer than the look before it, is taken at
once, its hour marked as fallen (`lesser`, `whole`), however long such looks have stood; for the pedestrian counters, the
count lines and Casey's channels. Before, it was taken only once such looks had stood ten minutes, and the look again comes
once, at the turn: a cut that began in the ten minutes before it was never taken and the hours after were not held.

**Tested** (`tests/quality-service.test.ts`, through the runtime a minute at a time, red on `95e3af1`): every sum at 30% for
100 minutes from 4:34, 4:30 and 4:27 pm (the hour shown turns at 4:36): no count under half the hour's, never impaired,
counts again after. Red: 100, 95 and 95 minutes of counts under half the hour's.

### 2. The hours after held only while the fallen hour failed its test (`ffe6f16`)

The fallen hour's look, first or again whole, is tested as before (it qualifies and, for pedestrians, holds nine tenths
of the most it held); whether its last look passed is kept in the store (`fellPassed`). One that passed is a revision: the
hours after it are judged as with no fall before them. Item 1 needs this: taken at once, a harmless revision in the ten
minutes before the turn would otherwise hold the next two hours.

**Tested** (`tests/quality-portal.test.ts`, red on `9ce72ce`): one person taken off the hour from 2 pm for good at 4:00
pm (its look taken at 4:10 and shown as counts) or at 4:31 (in the ten minutes before it turns, found by the look again at
4:40), then (a) a true failure from the hour of 3 pm, 8% of the usual for good, or (b) the hour from 3 pm truly quiet, at
30%: from ten minutes after the revision every poll as with no revision; from 4:40 to 5:35 pm, in (a) the feed impaired
since 3 pm, in (b) counts. Red: held as too few from 4:40 to 6:35 pm, then impaired since 5 pm.

### 3. The end of the hold dated from the first hour held that failed (`add5c66`)

When the hours held after a fallen hour end on an hour that fails, the feed steps down dated from the first hour held that
failed (`holdFailed`), which the server read failing and held back. The date is kept at each later look at that hour while
it is the newest judged (`ended`), for each look at an hour is judged afresh from its first. Both marks are in the store.

**Tested** (red on `ffe6f16`): the bound's test (every sum at 8% from 4 pm for good) now asks the feed down since 3 pm, the
first hour held; the cut at 30% for 100 minutes past the turn with the hours from 3 pm truly at 8%: first impaired at 5:40
pm, when the hour from 2 pm, read whole again with the cut over, passes and ends the hold: "Impaired since 3 pm: the hour
from 4 pm held 8% of the usual count.", every down standing since 3 pm. Red: dated
from 5 pm and from 4 pm.

### 4. What no test held (`fe73a6a`, `edf9dd6`, `9e76986`)

Each test fails on its mutant and passes on the code:

- **The mark of a failing run forgotten** (x9): every sum at 30% from 4 pm for eight minutes, then again from 5:49 to 5:54:
  the polls at 4:00, 4:05 and 5:50 fail and nothing is taken.
- **The most it held, not the last look** (x3): the hour from 2 pm, first read at 3:40 and 3:45, losing 4% of what it
  first held every 12 minutes from 3:50: taken at 4:00 at 96% and shown as counts, taken at 4:15 at 88% and held back,
  never shown under nine tenths. (Begun at 3:40, as the reviewer's `slow-steps`, the hour is first read already at 96%, and 88% is 92% of
  that; the test starts the drain after the first look.)
- **Nine tenths for the lines too** (x7): the hour from 1 pm answered from 3:20 pm with the rows of 21 lines of its 40, for
  good: one failed poll (3:30), taken at 3:45 and shown as counts.
- **A gap of an hour ending the hold** (x4). Writing its test showed the rule doing harm, so I took the rule out, in a
  commit of its own (`9e76986`); the hold mark (`hold`) stays in the store, read by nothing now, so that the commit
  reverts alone. The test (`edf9dd6`, red at `fe73a6a`): every sum at 30% from 4 pm to 7 pm, the server stopped from
  4:30 to 5:40 pm and started on its store, so the hour from 3 pm is never read: from 5:40 to 6:35 pm no count shown.
  Red: 12 polls showing counts under half the hour's from 5:40. My probe (`gap.mts`, the reviewer's runtime a minute at
  a time), with the rule and without:

  | | with the gap rule (`fe73a6a`) | without (`9e76986`) |
  |---|---|---|
  | (a) the cut to 7 pm | **wrong counts 80 minutes** (5:40 to 7 pm) | "too few" 60 minutes, then wrong counts 20 (6:40 to 7 pm, past the two hours) |
  | (b) the cut ended at 4:30, the hours from 3 pm truly at 8% | impaired at 5:40, since 4 pm | the same |
  | (c) the cut to 7 pm, the hours from 3 pm truly at 8% | impaired at 5:40, since 4 pm | "too few" 60 minutes, then impaired at 6:40, since 4 pm |

  The rule ended the hold at the first hour read after a gap, which a portal still cut shows as counts; without it, a
  real failure across a gap is shown an hour later, each counter on its usual meanwhile, labelled. In (b) the look again
  at the hour from 2 pm, read whole at 5:40, passes its test and ends the hold either way (item 2). **Yours**: keep it,
  or revert `9e76986` and `edf9dd6` together.

### 5. The words (`8e3d704`)

A counter or line on its usual for an hour held after a fallen hour says "The counts for this hour are too few to show,
after an hour whose counts fell."; "…so far are too few to show." stays for an hour whose counts so far would fail. The
pedestrian caveat now reads: "An hour still holding fewer people ten minutes on is shown as it stands if the counters
together count 40% of their usual and nine tenths of the most the hour held. If not, every counter shows its usual,
saying 'The counts for this hour fell after they were first shown.' An hour read again once a newer hour has come,
holding fewer people than before, is held to the same test at once. For two hours after an hour that fails the test, an
hour short of 40% of the usual is shown by every counter's usual too, saying 'The counts for this hour are too few to
show, after an hour whose counts fell.'" The count lines' caveat, after the sentence on each line, adds: "An hour
holding rows from fewer lines than when it was last read is a failed poll; still so ten minutes on, it is shown as it
stands if the lines together count 40% of their usual. If not, every line shows its usual, saying 'The counts for this
hour fell after they were first shown.' An hour read again once a newer hour has come, holding rows from fewer lines
than before, is held to the same test at once. For two hours after an hour that fails the test, an hour short of 40% of
the usual is shown by every line's usual too, saying 'The counts for this hour are too few to show, after an hour whose
counts fell.'"

**Tested** (`a50cf70`, red on `9e76986`): the cut past the turn at 8% and 30% gives the hours after the new words; a unit
test of the count lines on the afternoon of the fall, the hour from 2 pm as the fallen hour and as an hour after it; both caveats in
the registry; the new words differ from the other two and say nothing of counts still to come.

### Checked

- Typecheck clean; `npm test` 412 passed, `CITY=melbourne npm test` 628 passed (thirteen more).
- **The whole suite** at `8e3d704`, the scripts of rounds 4 to 7, each with and without the table's oldest minute, set
  beside round seven's run at `ec26d2c`: every script the same but the timing in `ped-poll` and `fail-memory` (measured
  apart below); `takeover-log7` (phase 2) the same. None of them holds a cut that begins in the ten minutes before the turn,
  a fallen hour that passes, or a hold that ends failing; and they print both sentences of an hour on its usual as "too
  few to show", so item 5 does not show in them (the tests hold it).
- **The round-eight review's scripts** at `8e3d704`, beside the reviewer's runs at `95e3af1`; every difference is one of
  the five, every other case the same:

  | | `95e3af1` | `8e3d704` |
  |---|---|---|
  | `hold` H6, every sum at 30% for 100 minutes from 4:34, 4:30, 4:27 pm (1) | **wrong 100, 95, 95** | wrong 0; "too few" 100, 95, 95 |
  | `hold` H4, a true failure from 3 pm after a half-hour cut, or after one person taken off (2) | "too few" 120 (4:39 to 6:39 pm), then impaired since 5 pm | impaired from 4:39 pm, since 3 pm |
  | `hold` H5, a true quiet hour after the same (2) | "too few" 60 | "too few" 0, counts |
  | `fall-real-cut`, the hour from 1 pm cut to 8% of its rows at 3:35 pm for good (3) | impaired at 6:22 pm, "Impaired: the hour from 4 pm held 8% …" | impaired at 6:22 pm, "Impaired since 2 pm: …" |
  | `fall-real-cut`, one line in fifty taken off the hour from 1 pm (2) | impaired at 6:22 pm, on the hour from 4 pm | impaired at 4:22 pm on the hour from 2 pm, as it happened |

  `hold` H9 and HA the same figures at both; HA, every sum at 42% for four hours, shows 205 minutes of wrong counts (the
  share rule, not now). `two-runs`, `slow-steps` and `store-size` as at `95e3af1`; `share-steps` the same figures.
  `gap` as in item 4.
- **Mutants**, each a copy of `8e3d704` with one thing put back or taken out, against the five quality test files: 30 of
  31 caught. Round six's: m1 25 tests, m3 18, m4 4, m5 4, m6 3, m8 3. Round seven's: n1 26, n2 6, n3 2, n4 10, n5 4, n6 1,
  n7 11, n8 20; x2 19, x3 1, x5 5, x6 1, x7 1, x9 1; the gap rule put back (x4 reversed) 1. Round eight's: the whole look
  waiting ten minutes 3; a passed fall holding the hours after 5, `fellPassed` not stored 13; the end not dated 2, dated
  at its first look only 2, `ended` not stored 4, `holdFailed` not stored 4, dated from the last hour held 1; the hours
  after saying "…so far are too few to show." 3. **x8 survives** (the mark written at every failed poll, as round six
  did): it changes only how often the store is written, which `store-size` shows (once in three failed polls) and the
  time a failed poll takes. x1 (`hold` not stored) is no longer a mutant: nothing reads `hold` now.
- **Node 22 at 640 MB**, as round seven's measures: a failed poll that sets B's mark 1.29 ms for pedestrians and 2.44 ms
  for lines (1.35 and 2.48 at `ec26d2c`); a pedestrian poll 5.8 to 6.0 ms over three runs (5.9 to 6.0); the cold starts, the
  daily download, the counts table (1.6 MB of heap, 5 ms to read) and the replay as before. The cold October download's
  peak heap 120 MB in one run, beside 104 to 119 MB over six at `ec26d2c`.

### Left, and yours

- **The gap** (`9e76986`): a server away across the turn no longer ends the hold. Revert it to have the hold end there.
- **The rule comparing an hour's share of its usual with the fallen hour's** (past the turn at 42%): waits for the log.
- **E**, when the log is whole (9:15 am on 9 December).

## Round nine: the four things of round eight's review

On `c860d46`. Like rounds six to eight, it is not to be live before the day's log is whole (9:15 am on 9 December) and the
reader prints nothing against it. Its commits and tests name the items "the ninth review, 1" to "3", in the order of the
message that asked for them.

| Commit | What |
|---|---|
| `3c871b6`, `6cbf41a` | 1, a fall dated from before a long stop: a test (red), then the code |
| `65a77d6` | 2, a test for each of the four mutants no test caught |
| `a605f05`, `4951510`, `b59c223`, `35af088` | 3, an hour that fell before it was shown: two tests (red), the code, both caveats |
| `b2cd50b` | 3, a count lines hour shown as counts, then fallen, says so: a test |

**The gap is decided**: `9e76986` stays, the rule stays out. The reviewer's cases put its cost at one hour of true counts
on the usual, or a real failure called an hour late, against an hour of wrong counts with the rule in; no hold fails to
end.

### 1. A fall dated from before a long stop (`6cbf41a`)

The hour that ends the hours held after a fallen hour, failing, is dated from the first hour held that failed only where
it is the hour next after the last held (`hold`, or the fallen hour where none was). Across an hour never read, the server
away, it cannot say the failure ran on, and the hour is dated from itself.

I did not take the reviewer's sketch (dated where the hour is within three hours of the fall): a stop inside those three
hours is a gap all the same. In case (b) below the hour from 5 pm is the third after the fall, and the sketch dates it
since 3 pm, across the hour from 4 pm, which was never read and in truth was sound. The cost of the rule: a failure that
truly ran on across the hours never read is dated from the first hour read after them, later than it began.

**Tested** (`tests/quality-portal.test.ts`, red on `c860d46`, "Impaired since 3 pm" in each): the hour from 2 pm falls
(every sum at 8% from 4 pm) and the hour from 3 pm is held failing; then (a) the server away from 5 pm to 9 am and a real
failure from 7 am: first down at 9:00 am, "Impaired: the hour from 7 am held 8% of the usual count."; (b) the cut ended
at 4:45, the server away from 4:45 to 6:40 pm and a real failure from 5 pm: first down at 6:40 pm, "Impaired: the hour
from 5 pm held 8% …". The reviewer's `gap` G5 at 9:00 am now reads "Impaired: the hour from 7 am held 8% of the usual
count.", then "Impaired since 7 am"; it read "Impaired since 3 pm on 16 November".

### 2. Four mutants no test caught (`65a77d6`)

A test for each, each failing on its mutant:

- **The count lines' look again at the turn waiting ten minutes** (y10a): every hour answered with the rows of 12 lines of
  its 40 from 4:10 pm to 6:40 pm. The hour from 1 pm, read again whole at 4:15, is taken at once; no poll fails, and no
  count is shown from 4:15 until the two hours end at 6:15; the hours after say "…too few to show, after an hour whose
  counts fell."
- **The count lines' end not dated** (y11) and **the lines never marking a held hour failing** (y12): the hour from 1 pm
  answered with the rows of 3 lines of its 40 from 3:35 pm for good, the lines truly at 8% from the hour of 2 pm. The hour
  from 2 pm is held as failing; first down at 6:15 pm, "Impaired since 2 pm: the hour from 4 pm held …% of the usual
  count.", since 2 pm.
- **Dated from the first hour held, whether it failed or not** (y6): every sum at 30% for 100 minutes from 4 pm, the
  counters truly at 8% from the hour of 4 pm. The hour from 3 pm is held short of 40% but not failing; first down at
  5:40 pm, "Impaired: the hour from 4 pm held 8% …", since 4 pm.

### 3. Two things from reading the code

**An hour first read on the usual and then fallen said "first shown" of counts never shown. It can arise, and is mended.**
While the feed is counted, an hour whose counters (or lines) have minutes (rows) still to land, and which as it stands
would fail, is shown by every counter's usual, saying "…so far are too few to show." Its looks still record what they
held, so a later look holding fewer is taken as a fall, and the hour said its counts "fell after they were first shown".

- Pedestrians (red at `a605f05`): 88 of the 99 counters send nothing from 2 pm for good (for all the server knows their
  minutes are still to land), and the 11 smallest still counting hold 2% of the hour's usual. From 3:40 pm the hour from
  2 pm is shown on the usual as too few so far; every sum at 30% from 4:00 pm; the look is taken at 4:10 and the hour
  said "fell after they were first shown" to 4:35.
- Count lines (red at `4951510`): the hour from 1 pm answered with the rows of its 4 smallest lines of 40, shown from 3:15
  pm on the usual as too few so far, then with the rows of 3 from 3:35 pm. The look is taken at 4 pm, and the hour said
  "fell after they were first shown".

The mend (`b59c223`): `shown` marks the newest hour a look at which was shown as counts (the feed counted, the look
neither held back nor pending, and not a look again whole). The pedestrian counters and the count lines set it, and it is
kept in the store. A fallen hour says "The counts for this hour fell after they were first shown." only where `shown` is
its hour; otherwise every counter says "The counts for this hour so far are too few to show." (`heldWords`). Both caveats
now say the fallen hour's sentence is shown "if the hour's counts had been shown" (`35af088`). Casey's fallen hour always
passes its test, so it is never held, and Casey has no such sentence. The look again at an hour, whole, sets no mark: the
count lines' look again only steps the standings (`stepLines`), and the pedestrian counters' is kept from it (`!input.whole`).

The count lines setting `shown` had no test (the mutant without it passed every test): item 2's test of three lines now
asks, too, that the hour from 1 pm, shown as counts at 3:15 and 3:30 pm and fallen at 4 pm, has every line at 4 pm say
"The counts for this hour fell after they were first shown." (`b2cd50b`, red on the mutant).

**An hour that cannot be judged held as "too few". It cannot arise with the counts table whole, and is not mended.** The
hours after a fall are held unless the hour as it stands qualifies. An hour cannot be judged where fewer than 10 counters
are judged or their usual sums under 100 people. As it stands, the hour is summed over every counter alive in the table
with a usual (for the count lines, every line alive in the day before). The counts table's smallest hourly usual is 1,129
people for the pedestrian counters (a weekday at 4 am) and 712 for the count lines (a weekday at 3 am). At a weekday's
3 am, the 51 smallest of the 100 counters with a usual count under 100 people between them, and the 160 smallest of the
216 lines. So the hour cannot be judged only if, within two hours of a fall, the biggest 49 counters (or 56 lines) have
all left the table, and more at any other hour. If it did arise, holding
is the safer reading, and "too few to show" is true of too few counters.

### 4. The slip

Round eight said `hold` H9 and HA had no run at `95e3af1`. They had, with the same figures; corrected there.

### Checked

- At `b2cd50b`: typecheck clean; `npm test` 412 passed, `CITY=melbourne npm test` 635 passed (seven more).
- **The reviewer's round-nine scripts** at `35af088` beside their runs at `c860d46`: `gap` the same in every case but G5
  (item 1); `first-failed`, `words`, `words-lines` and `night-lines` the same.
- **Mutants**, each a copy of `35af088` with one thing put back or taken out, against the five quality test files (249
  tests): 47 of 55 caught; at `b2cd50b`, 48. Round six's: m1 32 tests, m3 20, m4 4, m5 4, m6 3, m8 5. Round seven's: n1
  32, n2 6, n3 2, n4 15, n5 4, n6 3, n7 11, n8 27; x2 26, x3 1, x5 7, x6 2, x7 1, x9 1; the gap rule put back 1. Round
  eight's: the whole look waiting ten minutes 4; a passed fall holding the hours after 6, `fellPassed` not stored 13; the
  end not dated 3, dated at its first look only 2, `ended` not stored 5, `holdFailed` not stored 8, dated from the last
  hour held 2; the hours after saying "…so far are too few to show." 4. The reviewer's of round eight: y2 4, p4 3, y10c 3,
  y13 2, y14 2; item 2's y10a, y11, y12 and y6 1 each. `hold` not stored (x1) is a mutant again, for item 1 reads `hold`:
  12. Round nine's: dated across an hour never read 2, the sketch's three hours 1; "fell" said of counts never shown 3,
  `shown` set while pending 1 for the counters and 2 for the lines, `shown` not stored 84, never set by the counters 10,
  never set by the lines 1 (at `b2cd50b`; none at `35af088`). All by a test's assertion; none timed out.
- **Survive**, at `b2cd50b` too: x8, as before (how often the store is written); y1, y3, y4, y10b and y16, as in the
  reviewer's run at `c860d46`, which asked tests of item 2's four; and the counters' look again setting `shown`: the look
  again's entities are never shown, and the hour it marks is older than every hour shown after it, so the mark would
  change the words only if the table's newest minute went back into that hour.
- `shown` adds one number to the store, which is written at every poll already: about 22 bytes, and no more writes.

### Left, and yours

- **The rule comparing an hour's share of its usual with the fallen hour's** (HA, every sum at 42% for four hours, 205
  minutes of wrong counts): waits for the log.
- **E**, when the log is whole (9:15 am on 9 December).

## Round ten: a second take of the fallen hour

On `c5f469f`. Like rounds six to nine, it is not to be live before the day's log is whole (9:15 am on 9 December) and the
reader prints nothing against it.

| Commit | What |
|---|---|
| `5e2c077` | a test (red) |
| `5d57dc1` | the line |

While the hours after a fallen hour are held, the feed stays on the fallen hour, and every poll reads it again whole.
Where such a look holds fewer, it is taken again at once, and every take cleared `hold` and `holdFailed`; so a table still
draining during the hold lost the date the hold's end is impaired from, which came out an hour or two late, never early.
This was the survivor y16, and a visitor could see it. Now a second take of the hour already fallen keeps both marks; a
take of any other hour clears them as before (the reviewer's sketch).

**Tested** (`tests/quality-portal.test.ts`, red at `5e2c077`): every sum at 8% from 4 pm for good, and the hour from 2 pm
read with one person fewer from 5:50 pm (the hour from 4 pm shown) or from 6:36 pm (as the hold ends): first down at
6:40 pm, "Impaired since 3 pm: the hour from 5 pm held 8% of the usual count.". Red: "Impaired since 4 pm" and "Impaired:
the hour from 5 pm". At 6:40 pm the look again comes first in the poll that ends the hold, so the second take shows only
in the date.

### Checked

- At `5d57dc1`: typecheck clean; `npm test` 412 passed, `CITY=melbourne npm test` 637 passed (two more).
- **The reviewer's round-ten scripts**, run here at `c5f469f` (the same as the reviewer's runs there) and at `5d57dc1`:
  `retake` now "Impaired since 3 pm" in all three cases (it read "since 3 pm", "since 4 pm" and "Impaired: the hour from
  5 pm"); `gap2`, `hold`, `first-failed` and `fall-real-cut` the same.
- **Mutants of the take**, each a copy of `5d57dc1` with one thing changed, against the five quality test files (251
  tests): four of eight caught, each by an assertion. Every take clearing `hold` and `holdFailed` (the line put back) 2
  tests; a second take clearing `holdFailed` 2; a second take clearing `hold` 1 (the 6:36 pm case: the end then compares
  with the fallen hour, not the last held); `fellFrom` forgotten on a second take 1 (the hour losing 4% every 12 minutes, the eighth review, 4).
  Four survive:
  - **A take of another hour keeping the old marks** (no take clears them; and y16 as the reviewer wrote it, which keeps
    `ended` too). A take is only of the hour the feed last judged (`fewer`), and the hours held after a fallen hour do not
    step the feed, so while the marks are held the feed's hour is the fallen one. I found no way to such a take; I have
    not proved there is none.
  - **A second take keeping `ended`**: equivalent. `ended` is set only where the hold ends, after `fell` is cleared, and
    the first take clears it.
  - **A second take keeping `fellPassed`**: equivalent. Each adapter calls `fell` on the same hour straight after
    `lesser`, and `fell` sets or clears `fellPassed` at every look at the fallen hour.

## E: the day's log

The log ran undisturbed from 9:14 am on 8 December to 9:14 am on 9 December (`.geo/quality-log/log.jsonl`, 483 records:
289 polls of the pedestrian table, 97 of the count lines, 97 of Casey's counters). Read with
`tools/movement/quality_log_summary.ts` and round seven's reader (`log-against.mts`), and replayed through the adapters
at `6392487` and at the live `d405cc4`.

### The night's emptying

At 2:04 am the pedestrian table's request failed, 404, "The requested dataset
pedestrian-counting-system-past-hour-counts-per-minute does not exist."; from 2:09 to 2:29 it answered with no counter
(five answers). At 2:34 it was back with 81 counters (98 before), 583 rows from 1:10 am, its newest minute 2:03. The
newest minute seen before it emptied was 1:25, so the server followed it without a gap. From 2:34 to 3:29 the hour from
midnight answered with no counter at every poll (twelve): the table holds nothing before 1:10. The table held 12.4 hours
at the median (0.9 to 24.3); its oldest minute was 1:10 am on 8 December until it emptied, then 1:10 am on 9 December.

### What E asked

- **Every answer carried `first`**: 27,181 rows of counters alive, none without an oldest minute.
- **The third oldest equals the oldest** at every poll with counters in it (283).
- **The second looks**: of 25 hours first shown and looked at again, one was short when first shown, the hour from 11 am
  (49,787 of 49,794 people at 12:34 pm, one counter short; whole at 12:49). The only hour shown that fell is the hour from
  midnight: 4,087 people at 1:59 am, none from 2:34. Hours shown held 55.9% to 121.0% of the usual; none in the band.
- **The count lines**: 200 lines alive at every poll but one; no poll left out a line an earlier poll's rows held. At
  3:14 am the API named the hour from 5 pm on 21 July its newest (one poll, 187 lines alive over the week before it); at
  3:29 the hour from 1 am answered with rows from no line where it had held 101; at 3:44, 101 again. All day the lines
  held 5% to 13% of their usual, impaired as since their fall.
- **Casey**: nothing.
- **For the rule left with you** (HA, an hour's share against the hour before): sound hours' shares fell below two thirds
  of the hour before's once (the hour from midnight at 87.7%, the hour from 1 am at 55.9%, the first after the emptying)
  and of the hour two before's once (9 pm at 102.9%, 11 pm at 64.4%).

### What the reader prints

Thirteen things: twelve are the hour from midnight, looked at again from 2:34 to 3:29, holding no one where it held 4,087;
the thirteenth is the count lines' hour from 1 am at 3:29, holding rows from no line where it held 101. The reader says
each would be taken as a fall. On the log as it ran, none is:

- **Pedestrians** (the reviewer's `log-timeline.mts`, which answers the 404 as an empty table): the poll fails at 2:04,
  2:06 and 2:10; from 2:18 every counter shows its usual, "Missing since 1:25 am", for 35 minutes; counts again at 2:53.
  The feed gone missing has forgotten its last look, so the hour from midnight is never looked at again. The same, minute
  for minute, at `d405cc4`.
- **Count lines** (`lines-night.mts`: the log's answers poll by poll, the simulated archive for the lines' places): the
  July answer takes the feed as silent and forgets its last look, so at 3:29 the hour from 1 am is not looked at again.
  The same at `d405cc4`. For those 15 minutes every line and the Sources panel said the lines had been "silent since 6 pm on
  21 July" (impaired since 7 am on 8 December in this replay, which starts cold at 9:14 am; since 2 pm on 18 November on the
  server). That is live already; it is not of rounds six to ten, and is mended below (round eleven).

A shorter emptying would be taken, by rounds six to ten and not by the live code:

- **Pedestrians**, the table back after one empty answer (the records from 2:09 to 2:29 replaced by the one of 2:34): the
  look again at the hour from midnight is asked at 2:10, holds no one, and is taken. With the hour from 1 am as the log has
  it (55.9%), it qualifies and ends the hold in the same poll, and nothing shows. With the hour from 1 am at 30%, it is
  held, and every counter says "The counts for this hour are too few to show, after an hour whose counts fell." from 2:10
  to 3:34; the hour from midnight did not fall, it left the table. `d405cc4` shows the hour from 1 am as counts from 2:10.
- **Count lines**, the July answer left out (the 3:14 poll answered as at 2:59): the look again at 3:29 is taken, and the
  feed's hour stays the hour from 1 am, held 9%, for the next two hours. What a visitor would see after 3:29 the log cannot
  say: the adapter then asks for the hour from 1 am again, which the log holds only as of 3:29. `d405cc4` moves to the hour
  from 2 am at 3:29.

**A mend for the pedestrians, not made**: look again only at an hour the table still holds whole, `k.feed.at >= holds`
(the table's oldest minute) in `again` in `melbourne-sensors.ts`. In a copy of `6392487`, the construct at 30% then shows
counts from 2:10, as `d405cc4` does, and the whole log replays the same, minute for minute. The count lines have no
oldest minute; for them a look again answered with no rows at all could be the API answering empty, as the newest hour's is.

### Run here

- `npx tsx tools/movement/quality_log_summary.ts` and `QW=$PWD CITY=melbourne npx tsx …/rq/r8/log-against.mts
  .geo/quality-log/log.jsonl`, at `6392487`.
- The replays, with their outputs beside them, under `/private/tmp/claude-501/s/439898888363/scratchpad/r7/`:
  `rq/r10/log-timeline.mts` (the reviewer's, its `r6/log-replay.mts` as the reviewer has it now), `rq/e/night.mts` (the
  feed as kept, poll by poll), `rq/e/lines-night.mts`; the constructs `rq/r6/log-short.jsonl`, `log-short-low.jsonl`
  and `log-nojuly.jsonl`; `e-*.txt`.

## Round eleven: a newest reading older than one already read

On the plan branch at `f3644c0`, merged in (`3080d29`); one commit on it: the mend, its tests, the log's three answers as
a fixture, and this section.

At 3:14 am on 9 December the count lines' API named the hour from 5 pm on 21 July its newest (six rows for it, 184 for the
hour before, 187 lines alive), and the feed was taken as silent since then. Rows only come in, so a newest reading older
than one already read is the portal failing (`wentBack` in `_quality.ts`). Nothing is taken from such an answer: the newest
reading kept (`k.newest`) does not go back, the poll fails in words that say what the portal gave, and the list a visitor
has stands. Once the newest reading read is too old to show, the feed has nothing newer than it and is dated from it, as
with a portal naming nothing newer.

- **The count lines** fail until the end of the newest hour read is three hours past, their bound for going quiet. The
  lines a visitor has last three hours from the poll that made them, an hour and more after that hour ended.
- **Casey's counters**, the same to four hours, their bound. Before, an older newest hour was taken as the feed silent
  since then past four hours, and nearer was judged as the newest hour, the newest kept going back.
- **The pedestrian counters**, where the newest minute is also two hours old, the table's bound for going quiet: the poll
  fails for ten minutes, as on an empty answer (`emptyAnswer`), then the feed is missing since the newest minute read.
  Their counters last forty minutes, so the table cannot be waited out as the lines are. The table empties each night and
  comes back (E); one coming back with minutes hours old would, before, have been taken as silent since then. Nearer, the
  answer is read as before: an ordinary answer's newest minute can step back a few minutes where counters are published in
  part, which lag changing from hour to hour. Two tests of the suite have it so (3:56 am, then 3:53 am), and failed with the
  rule unbounded. On the day's log the newest minute never stepped back (283 answers), nor Casey's newest hour (97).

**The takeover.** No mark is added to the store: each adapter kept `newest` already, the live code as the new, with the same
meaning (the end of the newest hour for the count lines and Casey's, the table's newest minute for the pedestrians). A store
with no `newest`, the first poll's, has nothing to compare.

### Sentences a visitor can read

New: the words of the failed poll, in the Sources panel, where the runtime puts "stale:" before them and the feed's note
as it was after them. The first as the log's 3:14 answer gives it; the others as the test worlds do:

- "stale: count lines: the API's newest hour is the hour from 5 pm on 21 July, older than the hour from 1 am it gave
  before. Impaired since 2 pm on 18 November: the hour from 1 am held 9% of the usual count. Each line shows its usual for
  the hour until the lines together count 40% of their usual three hours running."
- "stale: Casey's counters: the portal's newest hour is the hour from 5 am, older than the hour from 11 am it gave before."
- "stale: pedestrian counts: the table's newest minute is 8:23 am, older than the minute it gave before, 1:18 pm."

Past the bound, the feed's note is the one already said of a portal with nothing newer ("Missing since 12 pm. Each line
shows its usual for the hour until the counts come again.").

### Tested

`tests/quality-portal.test.ts`, "a newest reading older than one already read", eight tests, with `CITY=melbourne`:

- **Once**, for the count lines (July), the pedestrian table (as it stood three hours before) and Casey's portal (six hours
  before): the poll fails in its words, the list a visitor has is the one before it, no words name July, the newest kept
  never goes back, the feed counted throughout. The pedestrian table as it stood forty minutes before: read as before, no
  poll failing.
- **Four hours** of such answers, each feed: the polls fail until the bound, then the feed is missing since the newest
  reading kept, which does not move; with the portal back, counted again.
- **The log's own answers** at 2:59, 3:14 and 3:29 (`tests/fixtures/melbourne/count-lines-log-0314.json`, the three
  records as the logger wrote them): the poll at 3:14 fails in the words above, the newest hour kept stays the hour from
  1 am, and the answer at 3:29 is taken (the hour from 2 am).

Seven fail on `3080d29`; the forty-minute one passes there, as it should. All eight pass with the mend. Typecheck clean; `npm test`
611 passed, `CITY=melbourne npm test` 830 passed.

### Checked

- **The log through the count lines** (the reviewer's `lines-replay.mts`): 99 polls, four failed (3:14, and the runner's
  retries at 3:16, 3:20 and 3:28, each still given the 3:14 answer), the first sentence above in the Sources panel for
  those fifteen minutes; every line on its usual for 1,441 minutes, none as a count, nothing on the map never. At `3080d29`:
  97 polls, none failed, the same minutes, and "silent since 6 pm on 21 July" at 3:14.
- **The takeover** (`lines-takeover.mts`): the live code (`d405cc4`) ran the log to 2:59 and kept its store; the mend read
  that store from 3:00. The poll at 3:00 was taken (the newest hour kept, the hour from 1 am), the polls from 3:15 to 3:29
  failed in the words above, and the one at 3:44 was taken (the hour from 2 am).
- **Four hours of older answers through the Runner and the Store** (`spell.mts`, the test worlds, from 2 pm): something
  on the map at every minute. The count lines: seven polls failed, to 2:59 pm, then "Missing since 12 pm" from 3:14 pm,
  counts again at 6:14 pm. Casey's: eleven failed, to 3:59 pm, then missing from 4:14 pm, counts at 6:14 pm. The
  pedestrians: three failed, to 2:06 pm, then "Missing since 1:18 pm" from 2:14 pm, counts at 6:04 pm.
- **The pedestrian log, whole** (`log-timeline.mts`, 289 polls): line for line as at `6392487` (E); the table's newest
  minute never went back.

### What the mend lets through: the hour from 1 am at 3:29

The July answer, taken as silence, kept the count lines from the API's next answer. At 3:29 the API named the hour from
2 am its newest and answered the hour from 1 am, looked at again, with rows from no line (101 at 2:59, 101 again at 3:44).
With the July answer failed instead, the feed keeps its last look at the hour from 1 am, and the look again is taken as the
hour falling. Replayed, the Sources panel and every line say "the hour from 1 am held 9% of the usual count" from 3:43 to
5:43, where `3080d29` said the hours from 2, 3 and 4 am; it is what `VARIANT=no-july` shows of `3080d29` (3:29 to 5:29),
fourteen minutes later for the retries. From 4:43 the adapter asks again for the hour from 1 am, which the log holds only as
of 3:29, so what follows is not known from the log. Every line is on its usual either way, the feed impaired since
18 November.

The mend E names for the count lines (a look again answered with no rows at all taken as the API answering empty, nothing
judged from it) would be one condition in `pollLines`. Not made: it changes what rounds six to ten decided of a whole look.
Yours.

### Run here

- `npx tsc --noEmit -p .`, `npm test`, `CITY=melbourne npm test`.
- `CITY=melbourne npx vitest run tests/quality-portal.test.ts -t "a newest reading older"`, here and on `3080d29`.
- Under `/private/tmp/claude-501/s/439898888363/scratchpad/r7/`: `rq/r11/lines-replay.mts` (the reviewer's, copied;
  `r11-lines-mend2.txt`, `r11-lines-merged.txt`), `rq/r11/lines-takeover.mts` (`write 03:00` at `d405cc4`, `read 03:00 04:30
  t-d405cc4` here; `r11-takeover-*.txt`), `rq/r11/spell.mts` (`r11-spell.txt`), `rq/r10/log-timeline.mts`
  (`r11-timeline-mend.txt`).

## Round twelve: the list's life, a look again with no rows, the newest minute kept

On the plan branch at `cb2752b`, merged in (`b63b67b`). One commit a mend, each with its tests: `6db987a` and `955c03c`
(1), `fa55479` (2), `05afcfb` (3), `f037897` and `687c274` (4), `e7e8a42` (5); this section in the last. Nothing is added to
the store, and nothing more is polled.

### 1. A poll fails on an older answer only while what a visitor has stands

Casey's counters failed such polls until the newest hour read was four hours old, an hour past the three hours their list
stands. On Casey's answers from the day's log, the portal answering as it stood six hours before from 12:20 am for five
hours, nothing of Casey's was on the map from 3:15 to 4:12 am.

The bound is now the list's life. `SHOWN_FOR`, three hours, sets each count line's and Casey channel's `expires`; a poll
given an older newest hour fails while what a visitor has would still stand at the next poll (`failsBack`), that is while
the newest hour read ended under `SHOWN_FOR` less `RETRY_AT_MOST` before. `RETRY_AT_MOST`, 18 minutes, is the longest the
runtime waits after a failed poll of a feed polled every fifteen minutes (fifteen minutes and a fifth, `core/runtime.ts`;
a test drives the Runner through twelve failed polls and measures it). The list was set by a poll no earlier than the end
of the newest hour read, for both portals publish an hour once it has ended, so the bound holds wherever the polls fall.
After it the feed has nothing newer than that hour and is dated from it: 2 hours 42 minutes after the hour ended, for the
count lines and Casey's counters alike.

The reviewer's sketch, three hours, holds on the log, where Casey's hours came within a quarter of an hour of their end. A
portal that publishes an hour as it ends, polled on the hour, sets the list the minute the hour ends; three hours later the
next poll can come fourteen minutes after the list has gone. Through the Runner and the Store, a minute at a time, in such
a world: on `5e5a00e` the count lines' map was bare for 13 minutes and Casey's for 73, with the sketch Casey's for 13, with
the mend never. The count lines had three hours too and have the same bound now; on the log their hours came half an hour
or more after they ended. The pedestrian counters fail for ten minutes (`EMPTY_FOR`) and their counters stand forty: the
poll that takes the feed as gone quiet comes nineteen minutes after the last list, 22 at most with the runtime's jitter.
Left as they are.

### 2. A look again that answers no rows is not judged

Your decision, made. At 3:29 am on 9 December the count lines' look again at the hour from 1 am answered no rows, between
answers of 101 rows at 2:59 and at 3:44; taken as the hour falling, it held "the hour from 1 am held 9%" for two hours. On a
counted feed running thin (30% of its usual, the reviewer's `empty-again.mts`) it hid every count for two hours under "The
counts for this hour are too few to show, after an hour whose counts fell." Now `pollLines` does not judge a look again
that answers no rows at all. What it gives up: an hour whose every row is withdrawn for good is no longer marked as fallen.

- **The pedestrian counters** do the same with a sum over the hour that holds no counter (`empty-again-other.mts`, the
  table answering the sum over the hour from 1 pm empty at its look again at 3:40 pm): the thin feed showed that sentence
  for 120 minutes, and an impaired one (9%) said "the hour from 1 pm held 9%" for 160 minutes. Mended the same way. With
  it, both show their counts or their hours as without the empty answer, once or for good.
- **Casey's counters** look again at the hour from the same answer as the newest hour, and their channels are never judged
  together: a look again holding nothing is set aside already (`fell` throws `Unsound` on a whole look that fell), and no
  mark is left. With the portal answering only its newest hour from 3 to 4 pm, or for good, the counts were shown at
  every minute. Left as they are.

### 3. The pedestrian counters' newest minute kept only goes forward

A table that steps back less than two hours is read as before, and put its older minute in the store: frozen from 2:30 pm
as it stood at 1:11 pm, the feed read "Missing since 12:34 pm" where the newest minute read was 1:48 pm. One line in the
poll: the newest minute kept is now the newest read. Once the frozen table is two hours behind, its minute is older than
that one, the polls fail for ten minutes as on an empty answer (2:35, 2:37 and 2:41 pm), and the feed is missing since
1:48 pm from 2:49 pm. The counts read at 2:30 stay on the map those ten minutes.

### 4. Mutants

The four that lived on `5e5a00e` now die: a step back of exactly one hour, once, fails the poll (the count lines; Casey's
portal answering every hour but the newest it gave before); the pedestrian table as it stood 100 minutes before, once,
fails it (the rule begins at two hours); and round eleven's four-hour spells run again with the server restarted on its
store twenty minutes in, where the polls must still fail. The restart was first put an hour in, past the count lines'
bound, and the mutant lived; moved (`687c274`). The pedestrians' ten minutes are counted in memory, as an empty answer's
are, and run again after a restart.

Sixteen mutants of this round's code (`rq/r12/mutants12q.py`), against the five quality test files: fourteen die. Two of
the bound (a quarter of an hour short, and "under" read as "at most") lived until the bound was pinned (`955c03c`); both
die now. The two that live are two of the three redundant conditions:

- `&& !older` on the count lines' judging branch is gone: `older` is part of `behind`, and that branch needs it, for
  between the bound and three hours an older answer is past failing and not yet behind.
- The guard on the pedestrians' block that keeps the table's reach stays. Every older answer goes through `emptyAnswer`,
  which reads the store afresh and so drops what the block would keep; the guard says where the answer is read that
  nothing is taken from it.
- Casey's `stale` stays reckoned from `last`, the newest hour read: past `older` it is the portal's newest, and it dates the
  feed two lines below.

### 5. Sentences a visitor can read

In the Sources panel at a failed poll, where the runtime puts "stale:" before the words and the feed's note after them. The
first as the log's 3:14 answer gives it, the others as the test worlds do; a day other than today, and a year other than
this one, are named:

- "stale: count lines: the API's newest hour is the hour from 5 pm on 21 July, older than the hour from 1 am read before.
  Impaired since 2 pm on 18 November: the hour from 1 am held 9% of the usual count. Each line shows its usual for the hour
  until the lines together count 40% of their usual three hours running."
- "stale: Casey's counters: the portal's newest hour is the hour from 6 am, older than the hour from 12 pm read before"
- "stale: pedestrian counts: the table's newest minute is 10:53 am, older than the 1:48 pm read before"

"Read before" is true after a start with no store too, where the count lines' newest hour kept comes from the archive.

Past the bound, in the Sources panel and on each counter:

- "ok. Missing since 1 pm. Each line shows its usual for the hour until the counts come again." / "The City of
  Melbourne's count lines have been missing since 1 pm."
- "ok. Missing since 12 am. Each counter shows its usual for the hour until the counts come again." / "The City of Casey's
  street counters have been missing since 12 am."
- "ok. Missing since 1:48 pm. Each counter shows its usual for the hour until the counts come again." / "The City of
  Melbourne's pedestrian counters have been missing since 1:48 pm."

### Known, left as they are

A start with no store while the bad answer is being given has no newest reading to compare, and a store in which the live
code has already taken the bad answer holds it as its newest: both read the July date until the API recovers. Measured
(`takeover.mts`): the live code's store taken over after it took the answer (3:20 am on the log; 2:40, 2:36 and 2:40 pm in
the July and Casey worlds) reads "since 6 pm on 21 July", "since 5:06 pm on 21 July" and "since 7 am" until the portal
answers again, as the live code does.

### Tested

With `CITY=melbourne`:

- `tests/quality-service.test.ts`, "a newest reading older than one already read, as the server runs it": the bound, and
  each feed through the Runner and the Store a minute at a time, each portal publishing an hour as it ends and polled on
  the hour, something of the feed on the map every minute.
- `tests/quality-portal.test.ts`: round eleven's spells at the new bound, and again with a restart; the step back of one
  hour, and of 100 minutes; the frozen pedestrian table; the log's 3:29 answer, its look again not judged and no hour
  marked fallen; "a look again answering no rows", the count lines and the pedestrian counters, each a counted feed at 30%.

Red on `5e5a00e`: the count lines and Casey a minute at a time, the 3:29 answer, both thin feeds, the frozen table.

### Checked

- **The day's log, whole, through each feed** (the reviewer's `lines-replay12.mts`, `casey-replay.mts` and my
  `log-timeline.mts`, on this code, `5e5a00e` and the live code `3080d29`, the same as `f3644c0` in `server/` and
  `shared/`):
  - The count lines: four polls failed (3:14, and retries at 3:16, 3:20 and 3:28), the first sentence above in the panel.
    From 3:43 the log reads as the live code's, each hour fourteen minutes later for the retries ("the hour from 2 am held
    13%" at 3:43, where the live code said it at 3:29). `5e5a00e` said "the hour from 1 am held 9%" to 5:43 and asked the
    hour from 1 am again five times. Before 3:14 all three are line for line the same.
  - Casey's counters: line for line the same on all three (97 polls, none failed, never a step back). As it stood six
    hours before from 12:20 am for five hours: here eleven failed, nothing bare, "Missing since 12 am" from 2:43 am;
    `5e5a00e` seventeen failed and 58 minutes bare; the live code "Missing since 6 pm on 8 December" from 12:29 am.
  - The pedestrian counters: line for line the same on all three (289 polls, three failed on the night's empty table).
- **The takeover** (`takeover.mts`): this code on stores the live code wrote, at nine stops. Before the bad answer it
  fails in the words above and dates the feed from the newest reading read ("since 1:48 pm", "since 1 pm"); after it, as
  under Known.
- Typecheck clean; `npm test` 611 passed, `CITY=melbourne npm test` 843 passed.

### Run here

- `npx tsc --noEmit -p .`, `npm test`, `CITY=melbourne npm test`.
- `CITY=melbourne npx vitest run tests/quality-service.test.ts -t "twelfth review"`, and `tests/quality-portal.test.ts -t
  "twelfth review"`.
- Under `/private/tmp/claude-501/s/439898888363/scratchpad/r7/`: `rq/r12/` (the reviewer's round-twelve scripts, copied,
  and mine: `empty-again-other.mts`, `mutants12q.py`, `ped-note.mts`, `words-past.mts`); `r12-replays.sh` and
  `r12-takeover.sh` write `r12-out/`; `r12-mutants.txt`; `r12-empty-again-*.txt`, `r12-ped-more-m3.txt`,
  `r12-sentences-m5.txt`, `r12-words-past.txt`.

### After the review of 25ddc10

On the plan branch at `6e09003`, merged in (`cd6cada`). Two mends, a commit each with its tests.

**Casey's adapter takes no row of an hour that has not ended** (`2ef28d5`). The bound in 1 rests on the list having been
set no earlier than the end of the newest hour read, and the section above says both portals publish an hour once it has
ended. The count lines' request guarantees it (`datetime <= ` an hour ago); Casey's adapter took any row dated up to now,
and a row's date is the start of its hour. With the portal publishing an hour twenty minutes into it and then answering as
it stood six hours before, Casey's counters were off the map in 8 of the reviewer's 39 spells, 15 minutes at worst, and
the feed was dated from the end of a part-counted hour ("Missing since 3 pm" for a spell from 2:31). Now a row of the hour
under way is none yet, as the count lines ask for none: no part-counted hour is shown as a count, and the bound holds. The
newest Active row from which a server that has never seen a count dates the feed is likewise of an hour that has ended.
Never seen: on the day's log Casey's newest hour had ended 15 to 60 minutes before every one of 97 polls.

- Tests: that world through the Runner and the Store a minute at a time (no count of an hour that has not ended, something
  of the feed on the map every minute, "Missing since 2 pm"); the fixture at 1:20 am UTC with a row of the hour from 1 am
  added; the seed. All three fail on `25ddc10` (13 minutes bare, 5:31 to 5:43 pm).
- The reviewer's `on-the-hour.mts`, rows twenty minutes into their hour, the minute it ends, and as the log has them: no
  spell bare, for Casey or the count lines, in any of the three.
- The day's log through Casey, whole, and with the portal as it stood six hours before from 12:20 am: line for line as on
  `25ddc10`.

**The edge of none** (`2e53854`). A look again holding one row (the count lines) or one counter (the pedestrian counters)
is judged: on the thin feed it is taken at once, as a look again is, and the hour marked as fallen. The reviewer's mutants
a3 and a4, which widen the guard to at most one, now fail.

**Known and accepted**:

- Where the hours after a withdrawn hour are served at between 12.5% and 40% of what was truly counted, `25ddc10` shows them
  at once.
  `5e5a00e` held them back 120 minutes, then showed them.
- The frozen pedestrian table's last counts stand fourteen minutes longer: the price of the right date.

**Checked**: typecheck clean; `npm test` 611 passed, `CITY=melbourne npm test` 848 passed. Mutants (`rq13/r13/mutants13q.py`,
the reviewer's with four added, on this code, against the five quality test files): a3 and a4 fail the new tests of the
edge; taking the hour under way back (f1) fails the Runner test and the fixture's, and the seed from it (f2) the seed's.

**Run here**: `CITY=melbourne npx vitest run tests/quality-service.test.ts -t "twenty minutes into it"`,
`tests/quality-review.test.ts -t "a. Casey"`, `tests/quality-portal.test.ts -t "is judged, and the hour marked"`. Under
`/private/tmp/claude-501/s/439898888363/scratchpad/r7/`: `rq13/` (the reviewer's round-thirteen scripts and harness,
copied); `r13-out/` (Casey's log, and `on-the-hour-t13-final.txt`); `r13-mutants.txt`.
