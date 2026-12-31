# P. Pixels (port 8823)

Files: `web/src/engine/post.ts`; `web/src/engine/env.ts` (`shadowAt`, `cloudShadow`, `fog`, the shared uniforms); in
`web/src/engine/engine.ts` only `setShadow`, `shadow`, `reflect`, `apply`, `resize` (M adds marked hooks to `frame` and
`start`; `adapt` is left alone in wave 1); the `SETTINGS` table in `web/src/engine/device.ts`; `web/src/engine/water.ts`.
Not yours: ground, building, tree and people shaders (ask), tiles, the bake.

The audit (verify each): every lit fragment pays 7 rotated PCF taps with a per-fragment sin and cos, plus 3 cloud-noise taps,
and traffic pixels on the ground call `lit()` twice. The scene target is RGBA16F with 4x MSAA and 32-bit depth at up to 4.2
million pixels. `setShadow` gives the shadow target a default RGBA8 colour attachment nothing reads (64 MB at 4096²). The
half-resolution reflection target is allocated on tiers with reflections off. There are 13 full-screen passes a frame (15
with ambient occlusion), each a whole `renderer.render(scene, camera)` of a `PlaneGeometry`. The 11-pass bloom chain runs on
every tier, even where its weight is zero. Water costs about 35 texture taps a fragment.

GPU time: Chromium exposes `EXT_disjoint_timer_query_webgl2`. M will export `gpuScope`; do not wait: write a small
timer-query wrapper for per-pass timings now and move to M's when merged. Measure each tier at the opening view and a wide
view, by day and at night, on both cities, and also at a fixed large internal resolution.

1. Free wins, each behind a switch, shown pixel-identical by screenshot difference at fixed views, then default on: a
   depth-only shadow target; no reflection target where reflections are off; passes skipped where their result is multiplied
   by zero; full-screen passes drawn as one triangle through a minimal path instead of a scene render;
   `invalidateFramebuffer` after resolves; no per-frame state churn.
2. Options that change the picture slightly, each its own switch, default off, with its measured saving and one line on
   what differs to the eye: shadow taps by tier (7, 4, hardware 2x2 only), with the sin and cos replaced by a small rotation
   texture or interleaved gradient noise; cloud shadow read from a low-resolution texture drawn when the weather changes;
   `R11F_G11F_B10F` targets where alpha is unused; MSAA samples by tier against FXAA (SMAA only if cheap); ambient occlusion
   with fewer taps or at lower resolution with a depth-aware upsample; EASU and RCAS (FSR 1) in place of the bilinear upscale
   and CAS, with the internal pixel budget as a switch value so lower internal resolutions can be compared; distant water
   with fewer noise taps.
3. For wave 2's quality controller: the measured cost of each tier's features in milliseconds at a fixed resolution.

First hand-back: per-pass GPU timings of the present chain in `docs/performance/P-pixels.md`, and item 1 behind switches
with screenshot differences and measured savings, typecheck and tests passing, committed.
