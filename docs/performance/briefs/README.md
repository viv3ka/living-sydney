# Briefs for the performance workstreams

Every session reads this file, then its own brief, then `docs/PERFORMANCE_PLAN.md` and `docs/performance/research.md`.

Living Sydney is a browser 3D live city: Three.js r187 on WebGL 2 with hand-written shaders (`web/src/engine`), moving things
(`web/src/live`), a Python bake (`tools/bake`) and a Node server (`server/src`). One repository holds several cities chosen by
`CITY` (`docs/CITIES.md`). An orchestrating session, the one that started you, merges your branch into
`claude/graphics-performance-optimization-ee946e`, deploys the test city Byron at allthethings.wiki/living/byron and reports
to Viveka.

## Rules for every session

1. Viveka alone judges looks and on-device speed. You judge only correctness (the same picture where the same is claimed, no
   errors, `npm run typecheck` and `npm test` pass) and effectiveness (measured numbers). Do not tune any look by taste. A
   change that alters the picture is an option behind a switch, default off, described and not judged.
2. Every change sits behind a switch from `web/src/engine/flags.ts`: `flag(name, default, note, old)`, read once at start-up,
   set by `?perf=` in the URL. `?perf=none` must give the page exactly as it was. A change that is pixel-identical and
   measurably better may default on.
3. Commit to your own branch in small commits, messages ending `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
   Never push, never deploy, never touch `sydney` or `main`, never edit a file another workstream owns: end your turn with
   the request instead.
4. Source lines here are long and dense, many statements a line. Keep that style, with comments in plain declarative English.
5. Testing locally. Your worktree has no baked city; link the orchestrator's, read only (workstream B does otherwise, see its
   brief): `ln -s /Users/viveka/living-sydney/.claude/worktrees/graphics-performance-optimization-ee946e/web/public web/public`.
   Sydney's city is there now; Byron's is there once `web/public/byron/city/meta.json` exists, within the hour: look again
   later and use both. Run `npm ci` if `node_modules` is missing. Build and serve with
   `CITY=sydney npm run build && CITY=sydney PORT=<your port> npm start`. There is no `.env` and you must not copy one: the
   keyed feeds stay off. `tools/dev/browser.mjs` launches headed Chromium with the real GPU through Playwright;
   `tools/dev/perf.mjs`, `load.mjs` and `soak.mjs` are earlier measuring scripts worth reading. `window.lb` exposes the engine.
   This Mac is fast, so report absolute milliseconds and also counts that carry to slow devices (taps, passes, draws,
   bytes, objects visited, allocations).
6. Write findings to `docs/performance/<letter>-<name>.md`: measurements before and after with the machine named, each
   switch and what it does, what you tried that did not help. When a mergeable piece is ready, end your turn with a short
   report: the commit, the switches, what to look for, what is next. Carry on with the next piece when continued.
