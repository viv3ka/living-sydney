# Junction editor: drawing with the bake's own geometry

The mockup (`mockup.html`) draws Yeo Street and Wycombe Road with its own small geometry. The editor has to show what the
bake would build from the same numbers. This note measures three ways of getting the bake's geometry into the page as a
handle is dragged, recommends one, and describes the prototype built on it (`preview.html`).

Everything here was measured on 2026-12-12 on Viveka's Mac (Apple silicon, CPython 3.12, Node 26, the in-app Chromium),
against a snapshot of the roads spike's generator.

## The generator, taking per-feature numbers

`tools/junction_preview/build_snapshot.py` is the roads spike's `tools/roads_spike/build.py` as it stood at 13:00 on
2026-12-12 (sha1 `e271192`). `tools/junction_preview/build.py` is that file with the patch applied. The patch is
`per-feature-numbers.patch`; `per-feature-numbers.on-13-11.patch` is the same change rebased onto the spike's 13:11
version (`35af488`). With no overrides, both patched files build byte-identical meshes to the files they patch.

What the patch adds (+140, −37 lines):

- **`Numbers`**, a recorder. Where a rule produces a value, it calls `nums.num(feature, name, value, source)`. An override
  keyed `<feature>.<name>` replaces the value. Every number is recorded in `.used` with where it came from: `rule:KERB_R`,
  `osm:lanes`, `osm:width`, `osm:geometry`, `rule:through road keeps one width`, `override`, and so on. Under an override,
  the record keeps what the rules gave (`was`, `was_from`). `.built` records each value the geometry clamped (a radius
  with no room), with the limit that clamped it.
- **Feature names that survive a rebuild.**
  - A junction is `j<lat>,<lon>`.
  - An arm (one street's end at a junction) is `<junction>/w<OSM way id><+|->`. The sign is `+` where leaving the junction
    runs along the way's direction.
  - A corner is `<arm>|w<way id><+|->`: the corner between one arm's left kerb and the next arm's right kerb.
  - `arm_ids()` names each edge end from the OSM way under it. `build()` keeps a list of the source ways for this
    (`layers.pkl` carries way ids but no node ids).
- **The numbers each feature can carry:**
  - an arm's `bearing` (degrees from north): turns the street's last stretch into the junction
  - its `kerb_left` and `kerb_right` (metres from the street's line, looking out of the junction): these hold along the
    whole street, so the arm at the street's other end reports `override at <arm>`
  - its `lanes`: sets the width where OSM maps none, and the count of lane lines
  - its `crossing`: `none`, `signals` or `zebra`, per arm, where the rules decide one for the whole junction
  - a corner's `radius`
- **Kerbs either side of the line.** Every half-width `h` became `hl` and `hr`, in `junction()`, `hold()`, `approach()`
  and `sections()` (straights, tapers, bends, mitres). The edge carries a `shift` at each end, interpolated along it.
  `fit()` no longer narrows a street whose kerbs are given.
- `build(..., over=None)` returns `numbers`, `built` and `features` along with what it returned before. A feature
  record carries what a handle needs: an arm's origin, direction and kerbs; a corner's kerb-line crossing `K`, bisector
  and angle.

## Three routes, measured

The case is the spike's `CASES[2]`: a 150 m square around the junction. It holds 9 OSM ways, 10 edges and 3 junctions
(Yeo Street at Wycombe Road, at Barry Lane and at Military Lane), and builds 1,226 shown triangles.

| | Server endpoint | Pyodide in the browser | TypeScript port |
|---|---|---|---|
| Changed number → new geometry | **111 ms median** round trip from the page (104 min, 117 p90); the build is 107 of that | **~300 ms** (297 min, 316 median), in Node's V8 | junction() alone: **7 µs** (Python: 308 µs). A whole rebuild: est. 60–150 ms, most of it polygon booleans |
| Cost to load | nothing beyond the page (aerial 358 KB) and 69 KB per answer; the server reads `layers.pkl` once (3.3 s) | ~10 MB compressed (wasm 3.5, stdlib 2.5, numpy 2.9, shapely 0.85); start ~1.8 s from cache, ~4 s on first visit | the port itself, plus a polygon library (JSTS ~0.5 MB) |
| What it needs | numpy, shapely, mapbox_earcut, as the bake has | numpy 2.4.6 and shapely 2.1.2 are in Pyodide 314.0.8; **mapbox_earcut is not**. `earcut_shim.py` replaces it with GEOS's constrained Delaunay triangulation: the same areas to 0.2 m², a few different triangles, 106 ms native | every function rewritten, and `uncover`, `slivers` and `ground` on JSTS, which ran their union and close in 65 ms where shapely takes 13 ms (same result, 8.89 m²) |
| Staying in step with the bake | the server imports the bake's own module. A record names the generator version it was made on, so the wiki can replay it | the same `.py` file is served to the page; in step, except for triangulation, unless the bake also adopts the shim | a second implementation of rules that change daily: needs a shared corpus of cases compared on every change |

Notes on the measurements:

- **Where the server's 107 ms goes.** From a profile of one build: `uncover` 39 ms, `slivers` 34 ms, `ground` 28 ms,
  the edges 30 ms. These overlap, since the profile slows every call. Shapely's unions take most of it. The
  `ground` mesh is display only, and the editor draws the photograph instead, so leaving it out would save about a
  quarter.
- **A smaller view is faster: 61 ms at a 40 m half-width, 29 ms at 25 m (one junction).** But the view changes the
  junction. `reach` and `room` are fractions of the street's length *inside the view*, so a tighter view cuts the
  streets, shortens them and clamps the corners differently. At 40 m the junction even loses its second signalled arm.
  The editor must use the same view as the bake until the generator stops depending on it (see below).
- **The TypeScript port.** `port/junction.ts` ports `junction()` (the core, kerb returns, stubs and the footpath round
  them). Given the same arms as the Python, it builds the same 36 road and 52 footpath triangles, every point within
  4e-15 m. The pieces themselves are cheap in JavaScript. The cost is in the clean-ups that need polygon booleans, and
  in keeping a second copy of every rule.

## Recommendation: the server endpoint

Use a server that runs the bake's own `build.py` with the contributor's overrides:

- **It is the bake.** It imports the module the bake runs, with the same libraries and triangulation. A record names
  the generator version it was drawn with, and that version is the one the server ran.
- **It is fast enough to drag.** A redraw takes about 110 ms. With one request in flight and only the latest queued,
  dragging gives about nine redraws a second. A Sydney server adds 10–30 ms for Sydney contributors.
- **It costs the visitor nothing.** Pyodide costs 10 MB and a few seconds before the first handle moves, and then each
  redraw takes three times as long.
- **It costs the server about 0.1 s of CPU per redraw while someone drags.** That is about one core per contributor
  dragging at that moment, and none otherwise. If that grows to matter, the generator can rebuild only the edited
  junction's neighbourhood (29 ms for one junction), once the view stops changing the junction.

Keep the other two for later. Pyodide is the offline route, and a fallback if server load ever matters; it needs the
bake to adopt the triangulation shim, or to accept a few different triangles. The TypeScript port only makes sense as
an instant preview of `junction()` under the cursor, followed by the server's drawing. It is not worth a second copy of
the rules while they change daily.

## The prototype

`docs/geowiki-tool/preview.html` is a copy of the mockup whose drawing comes from the generator:

- **Drawing.** Road, footpath and paint are the generator's own meshes, viewed from above. The kerb lines are its kerbs.
- **Handles.** Each corner's handle sits at the middle of its kerb return as built. Each arm has handles on both kerbs,
  and a bearing handle in "Correct what is there". Dragging one sends the override to `POST /build` and draws what
  comes back. Sliders and the crossing menu work the same way.
- **Provenance.** Each number shows where it came from (a rule, OSM, a correction, a proposal). An overridden number
  shows what the rules gave. A clamped number shows the value actually built and which limit clamped it (asked 16 m,
  built 13.86 m: the reach of Yeo Street east). "Every number the generator used here" lists them all.
- **The two modes.** "Redesign it" draws the as-built junction (the generator with the corrections) dashed, under the
  proposal.
- **Measures.** Crossing distances, turn speeds and carriageway area are computed from the generator's output.
- **Dropped from the mockup.** Kerb extensions, refuge islands and raised crossings are not in the generator yet, so
  the preview leaves them out.

Run it:

```
G=/Users/viveka/living-sydney/.claude/worktrees/deploy-sydney-live-1ecdbe/.geo
$G/venv/bin/python tools/junction_preview/serve.py $G/sydney/osm/layers.pkl 8932
open http://localhost:8932/preview.html
```

The server serves `docs/geowiki-tool` and answers `POST /build` with `{"case": 2, "over": {...}}`. Run the TypeScript
check with `node tools/junction_preview/port/junction.ts tools/junction_preview/port/yeo-wycombe-arms.json`: the arms
the Python `junction()` received for this junction, and what it built from them.

Checked in the in-app browser:

- The page loads and draws from the generator.
- Dragging the south-east corner and a kerb of Yeo Street east redraws the junction, and the panel shows the override,
  the rule's value and the clamp.
- The crossing menu and "Redesign it" work.
- There are no console errors.

## What the roads session would need to change

1. **Adopt the patch** (or its rebased copy), or the same idea in its own words: one place where a rule's number is
   decided, which an override can replace and which records the source.
2. **Stop the view changing a junction.** `reach` and `room` should come from the whole street, not the part inside
   the clip. Then the editor can rebuild one junction and its arms in about 30 ms, and a correction made in a small
   view holds in the city's bake.
3. **Junctions by OSM node id.** `layers.pkl` keeps way ids but not node ids. The patch names a junction by its
   position to 1e-6°, which moves if the node is moved in OSM.
4. **The pieces the mockup has and the generator lacks:** kerb extensions, refuge islands, raised crossings, and
   footpath width per arm.
5. **Per-arm rules where the generator decides for the whole junction** (signals, the through road). The patch makes
   the crossing per arm; the junction counts as signalled if any arm has signals.
