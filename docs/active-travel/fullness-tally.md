# A week's tally of how full Sydney's vehicles are

Started 7 December 2026 at 20:55 (Sydney time); stops itself at **20:55 on Monday 14 December 2026**.

**What.** Every five minutes (on the clock's five-minute marks) one GET of `http://localhost:8800/api/snapshot` from Viveka's local server. For each Sydney date and hour, feed, kind, line (`props.line`, or `props.route` for buses, which carry a route id) and occupancy category (`NONE` where the vehicle carries none) it adds up vehicle sightings. For each poll it keeps the time and, per feed, vehicles seen and vehicles carrying an occupancy; an unanswered poll is a row with an error and no counts. No vehicle ids, labels or places are kept.

**Files** (not committed; `data/` is in `.gitignore`):
- `/Users/viveka/living-sydney/.claude/worktrees/active-travel-fullness-tally-7e0740/data/fullness-tally/tally.csv` — the hourly counts
- `.../data/fullness-tally/polls.csv` — one row per poll and feed
- `.../data/fullness-tally/started_at`, `run.pid`, `run.log`

Script: `/Users/viveka/living-sydney/.claude/worktrees/active-travel-fullness-tally-7e0740/tools/movement/fullness_tally.py`. Run every command below from the worktree.

```bash
python3 tools/movement/fullness_tally.py status
```

```bash
python3 tools/movement/fullness_tally.py stop
```

```bash
python3 tools/movement/fullness_tally.py summarise > /tmp/fullness-summary.csv
```

**After a restart of the Mac** start it again; it appends and keeps the original end time (from `started_at`):

```bash
cd /Users/viveka/living-sydney/.claude/worktrees/active-travel-fullness-tally-7e0740 && nohup python3 tools/movement/fullness_tally.py run >> data/fullness-tally/run.log 2>&1 &
```

**First two polls** (vehicles with an occupancy / seen):

| poll | buses | metro | trains (suburban + intercity) | light rail | ferries |
|---|---|---|---|---|---|
| 20:55 | 761/761 | 16/16 | 76/116 | 6/27 | 0/10 |
| 21:00 | 737/737 | 16/16 | 77/116 | 6/28 | 0/10 |
