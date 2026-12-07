#!/usr/bin/env python3
"""A week's tally of how full Sydney's public transport vehicles are.

One GET of the local server's snapshot every five minutes; keeps counts only
(no ids, labels or places). Standard library only.

  python3 tools/movement/fullness_tally.py run        # the loop (resumes, appends; stops 7 days after first start)
  python3 tools/movement/fullness_tally.py status
  python3 tools/movement/fullness_tally.py stop
  python3 tools/movement/fullness_tally.py summarise  # table by feed, line, kind of day, hour
"""
import collections, csv, datetime, gzip, json, os, signal, sys, time, urllib.request
from zoneinfo import ZoneInfo

URL = "http://localhost:8800/api/snapshot"
INTERVAL = 300
WEEK = 7 * 86400
KINDS = {"bus", "suburban", "intercity", "metro", "lightrail", "ferry"}
CATS = ["EMPTY", "MANY_SEATS_AVAILABLE", "FEW_SEATS_AVAILABLE", "STANDING_ROOM_ONLY",
        "CRUSHED_STANDING_ROOM_ONLY", "FULL", "NOT_ACCEPTING_PASSENGERS", "NONE"]
SYD = ZoneInfo("Australia/Sydney")
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "fullness-tally")
DIR = os.path.normpath(DIR)
TALLY, POLLS, START, PID, LOG = (os.path.join(DIR, n) for n in
    ("tally.csv", "polls.csv", "started_at", "run.pid", "run.log"))


def log(msg):
    print(f"{datetime.datetime.now(SYD):%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def append(path, header, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def poll():
    t = datetime.datetime.now(SYD)
    try:
        req = urllib.request.Request(URL, headers={"Accept-Encoding": "gzip"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
        if body[:2] == b"\x1f\x8b":
            body = gzip.decompress(body)
        up = json.loads(body)["up"]
    except Exception as e:
        append(POLLS, ["time", "feed", "seen", "with_occupancy", "error"],
               [[t.isoformat(timespec="seconds"), "", 0, 0, type(e).__name__]])
        log(f"gap: {e!r}")
        return
    counts = collections.Counter()
    feeds = collections.defaultdict(lambda: [0, 0])
    for e in up:
        if e.get("kind") not in KINDS:
            continue
        p = e.get("props") or {}
        src = e.get("source") or ""
        line = p.get("line") or p.get("route") or ""
        occ = p.get("occupancy") or "NONE"
        counts[(src, e["kind"], line, occ)] += 1
        feeds[src][0] += 1
        feeds[src][1] += occ != "NONE"
    d, h = t.strftime("%Y-%m-%d"), t.hour
    append(TALLY, ["date", "hour", "feed", "kind", "line", "occupancy", "sightings"],
           [[d, h, *k, n] for k, n in sorted(counts.items())])
    ts = t.isoformat(timespec="seconds")
    append(POLLS, ["time", "feed", "seen", "with_occupancy", "error"],
           [[ts, f, s, o, ""] for f, (s, o) in sorted(feeds.items())])
    log("poll: " + ", ".join(f"{f} {o}/{s}" for f, (s, o) in sorted(feeds.items())))


def alive():
    try:
        pid = int(open(PID).read())
        os.kill(pid, 0)
        return pid
    except Exception:
        return None


def run():
    os.makedirs(DIR, exist_ok=True)
    if alive():
        sys.exit("already running")
    open(PID, "w").write(str(os.getpid()))
    if not os.path.exists(START):
        open(START, "w").write(str(time.time()))
    end = float(open(START).read()) + WEEK
    log(f"run; ends {datetime.datetime.fromtimestamp(end, SYD):%Y-%m-%d %H:%M}")
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    try:
        while time.time() < end:
            poll()
            time.sleep(INTERVAL - time.time() % INTERVAL)
        log("week done")
    finally:
        os.remove(PID)


def status():
    pid = alive()
    print("running, pid", pid if pid else "", "" if pid else "not running")
    if os.path.exists(START):
        s = float(open(START).read())
        print("started", datetime.datetime.fromtimestamp(s, SYD), "ends", datetime.datetime.fromtimestamp(s + WEEK, SYD))
    if os.path.exists(POLLS):
        rows = list(csv.DictReader(open(POLLS)))
        times = {r["time"] for r in rows}
        print(len(times), "polls,", sum(1 for r in rows if r["error"]), "gaps; last:")
        for r in rows:
            if r["time"] == rows[-1]["time"]:
                print(" ", r)


def stop():
    pid = alive()
    if pid:
        os.kill(pid, signal.SIGTERM)
        print("stopped", pid)
    else:
        print("not running")


def summarise():
    polls = collections.Counter()  # (daykind, hour) -> polls
    seen = set()
    for r in csv.DictReader(open(POLLS)):
        if r["error"] or r["time"] in seen:
            continue
        seen.add(r["time"])
        t = datetime.datetime.fromisoformat(r["time"])
        polls[("weekend" if t.weekday() >= 5 else "weekday", t.hour)] += 1
    agg = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(TALLY)):
        dk = "weekend" if datetime.date.fromisoformat(r["date"]).weekday() >= 5 else "weekday"
        agg[(r["feed"], r["line"], dk, int(r["hour"]))][r["occupancy"]] += int(r["sightings"])
    w = csv.writer(sys.stdout)
    w.writerow(["feed", "line", "day", "hour", "sightings", "polls"] + [c.lower() for c in CATS])
    for k in sorted(agg):
        c = agg[k]; n = sum(c.values())
        w.writerow([*k, n, polls[(k[2], k[3])]] + [f"{c[x] / n:.3f}" for x in CATS])


if __name__ == "__main__":
    {"run": run, "status": status, "stop": stop, "summarise": summarise}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
