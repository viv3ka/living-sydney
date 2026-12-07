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
| Whole hours with no row from any line | 33 hours from 11 pm on 21 February 2026; three single hours | The feed is missing from the second; after the 33 it counts again on the third whole hour (1.01, 0.95, 1.15), at 10 am on 23 February. A single hour without a row does nothing, as in the poll. |
| Silences of 100 usual people, a counter-year | pedestrian counters 9.4 (1,833 in 195.6 counter-years; 1,246 on five counters with nightly gaps: 37, 140, 161, 48, 142); count lines before the fall 11.5 (1,765 in 153.9 line-years; 648 on ten of 216 lines) | Each steps that counter down until it counts three hours running. At 50, 200 and 400 people: pedestrian counters 13.5, 6.6, 4.0; lines 19.5, 7.4, 4.6. |
| The same count hour after hour, where 10 or more usually pass | pedestrian counters: runs of 4 eleven times, never 5; count lines: 6 × 1 (line 44864), 5 × 44 (58256, its cyclists), 5 × 1 (46418) | `stuck` 5 catches the three lines and none of the pedestrian counters. |
| A counter counting again within a day of a silence, then silent again | 1,034 times; under three hours in 110 (71 one hour, 39 two) | `run` 3 keeps those 110 down. The many that count half a day between nightly gaps still come back each day. |

Replayed through the adapter (`CITY=melbourne npx tsx tools/movement/quality_replay.ts …`), the archive gives:

- **The feed:** counted from 1 November 2025; missing at midnight on 22 February 2026, since 11 pm on the 21st; counted
  at 10 am on 23 February; impaired from 2 pm on 18 November 2026, since then, to the archive's newest hour, 1 am on 7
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
- **A recovery:** after February's 33 hours without a row the feed counts again on the third whole hour and not on the
  first two (replay and test).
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
> Status: Not a count: the usual for this hour, the past year's mean. The City of Melbourne's count lines: Impaired since
> 2 pm on 18 November: the hour from 9 pm held 9% of the usual count, too little to be true.
> **Estimated** · 1 h ago · City of Melbourne transport activity counts (AI road survey sensors)

Before, the lines were not shown at all.

For a pedestrian counter that has gone silent:

> Usual, Saturdays 3–4 pm: … people
> Status: Not a count: the usual for this hour, the past year's mean. Missing: no count since 11 am, when about 4,368
> people would usually have passed.

After a day the count of people is dropped: "Missing: no count since 5 am on 10 November."

**In the Sources panel**, for the count lines: "ok: Impaired since 2 pm on 18 November: the hour from 9 pm held 9% of the
usual count, too little to be true. Each line shows its usual for the hour, not a count, until three hours running hold
at least 40% of the usual." Before, it was an error, and the lines were withheld.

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
