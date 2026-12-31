# P. Pixels: findings

Measured 24 December 2026 on an Apple M1 Ultra (64-core GPU), macOS, Chromium 1228 through ANGLE's Metal back end, Sydney's
city, no keyed feeds; pictures also on Byron's. Four sibling sessions shared the machine, so small differences are given
with an interval. This GPU is far faster than most: the counts (passes, GL calls, bytes) carry to other devices, the
milliseconds do not.

## Every option in one table

What each option saves of a whole frame, in ms, and what it takes from the picture. All are off by default; put `?perf=` before the name.
Sorted by the mean saving over the tiers it was timed on, a dash counting as nothing.

| option | high | medium | low, enlarged | mini, enlarged | what the eye loses |
|---|---|---|---|---|---|
| *whole frame, for scale* | *5.3* | *4.5* | *7.4* | *5.5* | |
| `maxPx:1` | -2.05 | -1.61 | -3.38 | -1.46 | much softer; small windows merge into patterns, thin lines break up |
| `maxPx:1,fsr` | -1.77 | -1.39 | -2.65 | -0.84 | as above, but long edges are smooth and continuous; small windows run into strokes |
| `maxPx:1.5` | -1.67 | -1.25 | -1.79 | its own | softer, the same losses in a smaller degree |
| `maxPx:2,fsr` | -0.98 | not timed | | | a little softer; long edges smoother, fine grain sharper |
| `msaa:0` | -0.62 | -0.98 | -1.30 | its own | edges step like stairs; trunks, railings and masts break up; tree crowns fade by a dither |
| `maxPx:2` | -1.21 | -0.71 | | | a little softer |
| `maxPx:1.5,fsr` | not timed | -0.89 | not timed | | softer; long edges smoother, fine grain sharper |
| `shadowTaps:1,cloudTile` | -0.62 | -0.50 | -1.01 | -0.90 | shadow edges harder, stepped close up; cloud shadows lose their finest mottling |
| `shadowTaps:1` | -0.65 | -0.41 | -0.73 | -0.86 | shadow edges harder and cleaner, stepped close up |
| `msaa:0,fxaa` | -0.38 | -0.90 | -0.59 | see `fxaa` | long edges stay smooth; small windows and road markings blur, thin lines break up |
| `msaa:2` | its own | -0.56 | its own | +1.30 | medium: edges step a little more. Mini gains smoother edges |
| `maxPx:3` | -0.49 | its own | | | slightly softer |
| `shadowTaps:4,shadowIgn,cloudTile` | - | - | -0.63 | -0.47 | shadow edges grainier, in a regular weave; cloud shadows lose their finest mottling |
| `smallFloat:2` | - | - | -0.38 | - | a little darker and yellower; smooth skies may band (not checked) |
| `shadowTaps:4` | - | - | - | -0.24 | shadow edges a little grainier |
| `shadowIgn` | - | - | - | - | the grain in shadow edges is a regular weave |
| `cloudTile` | - | - | - | - | cloud shadows lose their finest mottling |
| `bloomLevels:4`, `:3` | - | - | - | - | the glow about lights is narrower and stronger close in |
| `aoTaps:6`, `:4` | - | - | no occlusion | no occlusion | shade in corners slightly mottled |
| `aoRes:4`, alone or with `aoTaps:6` | - | - | no occlusion | no occlusion | shade is coarser: smudges on ribbed walls and tower edges |
| `smallFloat:1` | - | - | - | - | as `smallFloat:2`, fainter |
| `waterFar:4`, `:8` | - | - | - | - | far water loses its fine ripples |
| `waterSkip`, `invalidate`, `oneTri` | - | - | - | - | nothing meant to show |
| `rainClamp`, timed in rain | - | - | - | - | nothing lost: it mends the dark dashes along the rain |
| `fsr`, at the tier's own `maxPx` | +0.41 | +0.51 | about +0.7 | about +0.6 | costs time. Long edges smoother, fine grain sharper |
| `fxaa`, over the tier's own samples | +0.34 | - | +0.69 | +0.72 | costs time. Edges smoothest; small windows and road markings blur |
| `msaa:4` | +0.68 | its own | +1.28 | not timed | costs time. Edges and thin lines smoother |

- **Reading it.** The number is the mean of two separate runs' `lone` change, a frame drawn by itself, given only where both runs' 95% intervals were
  clear of zero on the same side. A dash means it could not be told from nothing: under about 0.2 ms, or up to 0.4 where the runs were noisier. An
  option that changes nothing (`bloomLevels:6`) was timed among them and came out as a dash on every tier. "Its own" is what the tier already does.
- **Low and mini are timed at 4800x2700, not at their own sizes, so compare them with each other and not with high and medium**, which are at their
  own sizes on a 3200x1800 canvas. At its own size low's frame takes 3.3 ms here and mini's 2.4, and nearly every option there is lost in the noise. A phone, whose GPU
  is far slower, should gain more than this Mac does at those sizes; how much is not known. Low's and mini's `maxPx` rows keep the same share of the
  tier's pixels as the name does at its own size (`maxPx:1` is 1 of low's 2.1 million, 1 of mini's 1.5).
- `fsr` on low and mini is the difference between the `maxPx:1` rows with and without it, since by itself it enlarges nothing at that size.
- `shadowTaps:0` gives each tier its own number: nothing changes on high, medium and low are as `:4`, and mini as `:1`. It was not timed.
- Dashes with something behind them. Drawn back to back, `smallFloat:2` also saved 0.28 on medium, `shadowTaps:4` 0.29 on low, and the
  three together (`shadowTaps:4,shadowIgn,cloudTile`) 0.17 on high; `bloomLevels:4` and `:3` were 0.17 *slower* on medium.
  At 6400x3600 on medium `aoRes:4,aoTaps:6` saved 0.51.
- Two options save memory as well: on medium `smallFloat:2` about 65 MB and `msaa:2` about 69 MB.
- Savings of options chosen together do not simply add; only the pairs shown were timed. All of this is the opening view of Sydney at 13:00 on one Mac (M1 Ultra);
  shadows at the wide view are in their own section below. Earlier single runs in the sections below differ a little from this table.
- To run it again: `passes.mjs ab --short --rounds=16`, with `--size=3200x1800 --perf=maxPx:13` for the enlarged tiers.

## How it is measured

`tools/dev/passes.mjs` (its head lists the modes). `LB_CHROME` names a Chromium when Playwright's own is not installed.

- **Timer queries cannot time a pass on a Mac.** On ANGLE's Metal back end a query spans its command buffer's life, other passes
  included: the passes added up to 120 ms in a frame that took 8. `gpuScope` will have the same fault there. `cost` drains the
  queue, draws one pass many times with a tiny target between the repeats, and takes the slope.
- `ab` turns a switch off and on by turns on one page and reports the median change with a 95% interval. Runs that change
  nothing still give an interval clear of zero now and then, so a change counts only if it repeats.
- `diff` compares pictures at a fixed instant. The scene itself is not repeatable: two drawings of one frame, with every callback
  frozen, differ by 0 to 30 pixels by day and up to about 2,700 of 5.76 million at night, by 4 levels in 255 at most. It did so
  before this work. For full-screen passes `diff` therefore also holds one drawing of the scene and repeats the passes over it,
  where the control is exactly 0.
- The server keeps the old page after a build: restart it. `diff` and `ab` stop if the page lacks the switch.

## What each pass costs (`?perf=none`)

Milliseconds each time it is drawn, lower quartile. The shadow map is drawn when the view or sun changes, else every 24th frame;
the reflection every second frame. `frame` is measured separately, so it is not the sum of the row. Opening view, then the
24 km view; 13:00 / 21:00.

| tier, internal size, MSAA | view | scene | shadow | reflect | ao + blur | bloom, 11 passes | grade | final | frame |
|---|---|---|---|---|---|---|---|---|---|
| high, 2733x1537, 2x | opening | 6.03 / 4.31 | 0.75 / - | 0.73 / 0.69 | 0.16 / 0.13 | 0.61 / 0.60 | 0.10 / 0.09 | 0.06 / 0.06 | 5.60 / 5.49 |
| | wide | 4.36 / 3.86 | 0.12 / - | 0.30 / 0.34 | 0.21 / 0.16 | 0.75 / 0.62 | 0.12 / 0.12 | 0.07 / 0.06 | 4.27 / 3.72 |
| medium, 2309x1299, 4x | opening | 5.69 / 4.77 | 0.41 / - | 0.87 / 0.89 | 0.15 / 0.16 | 0.63 / 0.66 | 0.08 / 0.06 | 0.06 / 0.07 | 4.76 / 4.31 |
| | wide | 4.64 / 3.66 | 0.09 / - | 0.10 / 0.11 | 0.14 / 0.13 | 0.64 / 0.71 | 0.07 / 0.09 | 0.06 / 0.07 | 3.82 / 3.69 |
| low, 1932x1087, 2x | opening | 2.96 / 2.92 | 0.31 / - | - | - | 0.63 / 0.65 | 0.06 / 0.06 | 0.06 / 0.06 | 2.62 / 2.66 |
| | wide | 3.19 / 2.94 | 0.09 / - | - | - | 0.66 / 0.64 | 0.06 / 0.07 | 0.06 / 0.06 | 3.04 / 2.69 |
| mini, 1633x919, none | opening | 1.89 / 1.96 | 0.24 / - | - | - | 0.65 / 0.68 | 0.06 / 0.05 | 0.06 / 0.06 | 2.17 / 1.84 |
| | wide | 2.76 / 1.86 | 0.09 / - | - | - | 0.68 / 0.69 | 0.06 / 0.06 | 0.06 / 0.06 | 2.94 / 2.02 |
| high at 6394x3597, 2x | opening | 14.79 | 0.66 | 1.12 | 0.92 | 1.00 | 0.71 | 0.29 | 13.44 |
| | wide | 11.02 | 0.14 | 0.34 | 0.93 | 1.01 | 0.68 | 0.30 | 13.69 |

- The scene is most of the frame everywhere. The passes after it are about 1 ms at the tiers' own sizes.
- **Bloom is the dearest thing after the scene, and its cost is the number of passes, not pixels**: about 0.06 ms a pass at any
  size up to the high tier's. On mini it is 0.65 ms of a 2 ms frame, for a result added at a weight of 0.012 by day. Fewer
  bloom levels is the obvious option to offer next.

## The audit, checked

- True: 7 shadow taps with a sine and cosine a fragment, 3 cloud taps, about 37 texture taps in open water; the shadow map's unread
  64 MB; 13 full-screen passes, 15 with ambient occlusion.
- **Not true: the reflection target on tiers without reflections.** three allocates a target when it is first drawn to, so on low
  and mini it never exists. Nothing to win, and no switch was made.
- **Not true: bloom multiplied by zero on some tiers.** Its weight is 0.012 to 0.042 on every tier; nothing sets `bloomOn` false.
- The high tier multisamples 4x only up to 3.3 million pixels; at its full budget it is 2x.
- three already invalidates multisampled colour after a resolve; it kept the multisampled depth.

## Switches

| switch | default | what it does | picture | saving |
|---|---|---|---|---|
| `depthShadow` | on | the shadow map has no colour texture | as the control | 64 MB of 250 on high, 16 of 99 on low (targets, not counting depth textures); no time |
| `triPass` | on | full-screen passes go straight to GL, not through a scene render | 0 pixels | script 0.035 to 0.043 -> 0.013 to 0.017 ms a frame; passes 0.02 to 0.05 ms less; GL calls for the 15 passes 185 -> 152 |
| `keepSize` | on | a resize that changes nothing keeps the targets and canvas | the same targets | 18 allocations, about 185 MB, a redundant resize on high; 15 on low |
| `skipZero` | on | bloom passes left out when its weight is 0 | 0 pixels, bloom on or off | nothing today; about 0.6 ms once something turns `bloomOn` off, as wave 2's controller could |
| `invalidate` | **off** | tells the GPU not to keep multisampled depth or the reflection's depth, nor fetch back what a full-screen pass covers | as the control | none found here: -0.10 ms in one run, +0.07 in another. Meant for phones' tile memory; try `?perf=invalidate` on one |
| `oneTri` | **off** | one triangle in place of two for each pass | **differs**: 0.8 to 1% of pixels, by up to 4 levels | none found |

`triPass`, `depthShadow` and `invalidate` were checked at the opening and wide views, 13:00 and 21:00, on high, low and mini
(not medium); `skipZero` on high and mini and `keepSize` on high, at the opening view; `triPass` and `invalidate` with a building selected
 by day and at night and in wireframe mode, and the depth read under the pointer. "As the control" means no more pixels
differ than between two drawings with nothing changed (exactly 0 at the wide view by day).

Checked again after Byron's bake, all four default-on switches, at the opening and wide views. **Byron**: 0 pixels of 5.76 million
differ on high (13:00 and 21:00) and medium, and 0 of 3.24 million on mini (13:00); its scene repeated exactly in those runs, so the
test was exact (in two later runs on medium by day the control itself was 1,400 to 3,500 pixels, on `none` too). **Medium on Sydney**, 13:00 and 21:00: as the control everywhere, and exactly 0 at the wide view by day and in every test
that holds the scene.

## Options that change the picture (all off by default)

Try them at `?perf=name:value`, several joined by commas; `?perf=none` is the page as it was. With the options off, the shaders
draw what the original text draws: compared on every lit material on high and mini at two views, 0 pixels differ where the scene repeats.

**Shadows and clouds.** The scene's change in ms, drawn alone at 4800x2700 on mini (no MSAA) at 13:00, with its 95% interval.

| switch | reads a lit fragment | opening view (4.5 ms) | wide view (5.3 ms) | what differs to the eye |
|---|---|---|---|---|
| `shadowTaps:4` | 4 shadow, not 7 | -0.23 [-0.27, -0.20] | -0.28 [-0.30, -0.23] | the soft edge of a shadow is grainier |
| `shadowTaps:1` | 1 shadow, no random turn | -0.68 [-0.70, -0.67] | -0.80 [-0.80, -0.77] | shadow edges are harder and cleaner, and step with the shadow map's texels close up |
| `shadowTaps:0` | the tier's own: high 7, medium and low 4, mini 1 | as the row for its number | | as the row for its number |
| `shadowIgn` | 7, turned without a sine or cosine | -0.05 [-0.15, 0.55] | 0.00 [-0.03, 0.02] | the grain in shadow edges is a regular weave, not random |
| `cloudTile` | 1 for cloud, not 3 | -0.05 [-0.08, -0.02] | -0.02 [-0.05, 0.02] | cloud shadows lose their finest mottling, under about 180 m; at most 6 levels in 255 |
| `shadowTaps:4,shadowIgn,cloudTile` | 5, not 10 | -0.33 [-0.43, -0.30] | -0.42 [-0.45, -0.37] | the three together |
| `shadowTaps:1,cloudTile` | 2, not 10 | -0.72 [-1.15, -0.47] | -0.88 [-0.88, -0.87] | the two together |

- The number of shadow reads is what counts. `shadowIgn` and `cloudTile` alone save nothing sure on this GPU; both take work
  out of every lit fragment, so a phone may differ.
- `shadowTaps:0` chooses by a branch in the shader; its mapping is a first guess, in `SETTINGS` (`device.ts`), for her to set. Its
  own cost was not timed.
- The cloud pattern repeats every ten units of its noise (182 km), so `cloudTile` holds all of it in one 2048x2048 texture (5.3 MB
  with its mips), drawn once at the start. Wind moves where it is read and cover is a threshold on what is read, so a change of
  weather does not redraw it. The clouds drawn in the sky from far off are untouched.

**Bloom levels.** `bloomLevels:N`, 2 to 6 (6 is the page as it was). Fewer levels are weighted up to add as much light in all. To the
eye, the glow about bright things is narrower and stronger close in; most of the picture shifts by a level or two, and by
up to 19 (4 levels) or 31 (3 levels) of 255 about lights at night. The passes' change in ms at each tier's own size:

| | passes | high | medium | low | mini | mini at 4800x2700 |
|---|---|---|---|---|---|---|
| `bloomLevels:4` | 7, not 11 | -0.25 | -0.22 | -0.22 | -0.23 | -0.12 |
| `bloomLevels:3` | 5, not 11 | -0.37 | -0.34 | -0.33 | -0.34 | -0.10 |

- **This did not make a whole frame faster on this Mac.** Frames drawn back to back came out 0.3 to 0.6 ms *slower* on high and
  medium, in every run (a null change, 6 to 6, showed no bias), and frames drawn one at a time, as a display paces them, did not
  change. I have not found the cause; how the driver overlaps one frame with the next is a guess. Judge this one on the device it is meant for.

**Antialiasing.** `msaa:N` sets the scene's samples a pixel (0, 2 or 4; the default -1 leaves the tier's own: high and medium 4, or 2
above 3.3 million pixels; low 2; mini 0). `fxaa` smooths edges in the finished picture before the sharpening, with the shader that
ships with three. Change in ms at 13:00, opening view; `lone` is a whole frame drawn by itself, `frame` one of many back to back.

| tier and size | switch | scene | passes | frame | lone |
|---|---|---|---|---|---|
| low at 4800x2700, from 2x (frame 9.0) | `msaa:0` | -1.38 | none | -1.15 | -1.43 |
| | `msaa:0,fxaa` | -1.32 | +0.67 | -0.68 | -0.81 |
| | `fxaa` | none | +0.80 | +0.80 | +0.59 [-0.08, 1.63] |
| | `msaa:4` | +1.05 | none | +1.68 | +1.30 |
| medium at 2309x1299, from 4x (frame 4.6) | `msaa:2` | -0.63 | -0.05 | -0.57 | -0.76 |
| | `msaa:0` | -0.95 | none | -1.30 | -1.18 |
| | `msaa:0,fxaa` | -0.93 | +0.07 | -0.82 | -0.84 |
| mini at 4800x2700, from none (frame 6.1) | `fxaa` | none | +0.79 | +0.60 | +0.64 |

- Unlike the options above, these shorten the whole frame on this Mac, however it is measured.
- Memory by arithmetic: the samples take 12 bytes each, so medium's 4x holds 137 MB and `msaa:2` gives back 69 of it; low's 2x holds
  48 MB. `fxaa` adds one target of 4 bytes a pixel, 8 to 16 MB at the tiers' sizes.
- To the eye. `msaa:2` for 4: edges step a little more. `msaa:0`: edges step like stairs, thin lines (trunks, railings, masts) break up,
  and tree crowns fade by a dither. `msaa:0,fxaa`: long edges are smooth, but small windows and road markings blur and thin lines are
  still broken. `fxaa` over the tier's own samples: edges smoothest, with the same blurring of small detail.

**Ambient occlusion** (high and medium only). It was already traced at half size and blurred along depth. `aoTaps:N` looks at N depths
about each point, not 10; `aoRes:4` traces at a quarter of the size and spreads that to half size along depth. All of it costs
1.1 ms at 6400x3600 on medium (a 17 ms frame). Change in ms there:

| switch | passes | frame | lone | what differs to the eye |
|---|---|---|---|---|
| `aoTaps:6` | -0.19 [-0.35, -0.12] | -0.15 [-0.35, 0.32] | -0.13 [-0.63, 0.29] | slightly mottled shade in corners; at most 18 levels in 255 |
| `aoTaps:4` | -0.45 [-0.62, -0.37] | -0.23 [-0.53, -0.17] | -0.16 [-0.49, 0.26] | the same, more so; at most 25 levels |
| `aoRes:4` | -0.41 [-0.49, -0.33] | -0.38 [-0.52, -0.12] | -0.35 [-0.65, 0.61] | shade is coarser: smudges on finely ribbed walls and along the edges of towers |
| `aoRes:4,aoTaps:6` | -0.50 [-0.61, -0.42] | -0.48 [-0.85, 0.23] | -0.51 [-0.73, -0.28] | the two together |

At medium's own size `aoTaps:6` and `aoRes:4` save nothing that could be measured here. With these options off, the occlusion pass
draws 0 pixels differently from its text before them.

**Pixel budget and upscaling.** `maxPx:N` draws the scene at N million pixels, 0 for the tier's own (high 4.2, medium 3, low 2.1,
mini 1.5). `fsr` enlarges the graded picture with AMD's EASU and then sharpens it at full size with RCAS (`web/src/engine/fsr.ts`,
MIT), in place of the one pass that does both by bilinear reads. Change in ms at 13:00, opening view, each tier at its own size.

| tier, canvas | switch | scene | passes | frame | lone |
|---|---|---|---|---|---|
| medium, 3200x1800 (frame 4.2) | `maxPx:2` | -0.72 | none | -0.75 | -0.58 |
| | `maxPx:1.5` | -0.98 | none | -0.95 | -0.91 |
| | `maxPx:1` | -1.40 | none | -1.43 | -1.29 |
| | `fsr` | none | +0.07 | +0.27 | +0.34 |
| | `maxPx:1.5,fsr` | -1.03 | +0.08 | -0.82 | -0.75 |
| low, 2400x1350 (frame 2.8) | `maxPx:1.5` | -0.35 | none | -0.35 | -0.08 [-0.28, 0.00] |
| | `maxPx:1` | -0.58 | none | -0.57 | -0.43 |
| | `maxPx:1,fsr` | -0.57 | +0.08 | -0.57 | -0.34 |
| mini, 4800x2700 (frame 1.7) | `fsr` | +0.15 | +0.60 | +0.85 | +1.08 |

- `fsr` costs by the size of the canvas, not of the scene: seventeen reads for each pixel shown, against five, and one more target
  (22 MB at 3200x1800).
- To the eye. `maxPx` lower: the whole picture is softer, small windows merge into patterns, thin lines break up. `fsr`: long edges are
  smoother and more continuous; fine grain and small bright points are sharper, and at a low `maxPx` small windows run together into
  strokes.
- Against the same view drawn at full size, `fsr` came within 0.3 dB of the present way at each budget (PSNR 25 to 29), so
  that measure does not separate them. Traffic and rain had moved between those pictures, which makes it a rough one.

**Smaller light targets.** `smallFloat:1` keeps the glow's targets in `R11F_G11F_B10F`, `smallFloat:2` the scene's as well. The
volumetric clouds need the scene's alpha, so with them on the scene keeps its old format.

| tier at 4800x2700 | switch | scene | passes | frame | lone |
|---|---|---|---|---|---|
| mini, no MSAA (frame 5.4) | `smallFloat:1` | none | -0.05 | -0.03 | -0.09 |
| | `smallFloat:2` | none | -0.19 | -0.15 | -0.18 |
| low, 2x (frame 7.4) | `smallFloat:2` | -0.27 | -0.19 | -0.45 | -0.41 |

- To the eye: a little darker and yellower. The format rounds towards zero here and keeps fewer bits of blue: red and green fall by about
  half a level to one level in 255 and blue by 1.3 to 2.6 (0.2 to 0.4, and 0.3 to 1, with `smallFloat:1`). Smooth skies may band; the
  views checked look down and show little sky.
- Memory on medium at its own size, targets but not depth textures: 201 MB, and 136 with `smallFloat:2`.

**Distant water.** `waterFar:N` draws the waves from their longest swell alone where a pixel covers N metres of water or more, fading
the two shorter octaves and the sun's sparkle out from 0.7 N. `waterSkip` does not read the noise for foam and whitecaps where they
are multiplied by zero. **Neither saves anything here.** All the water there is costs 0.4 to 1.0 ms at 4800x2700 on mini, found by
hiding it, and these take reads out that the GPU was not waiting for. The reads left inside a branch need their gradients given,
which may cost what the branch saves.

| mini at 4800x2700, frame, back to back | all water hidden | `waterSkip` | `waterFar:8` | `waterFar:4` | `waterSkip,waterFar:4` |
|---|---|---|---|---|---|
| Sydney, opening (5.5 ms) | -0.62 | +0.03 [-0.03, 0.03] | +0.05 | +0.05 | +0.05 |
| Sydney, wide (6.2 ms) | -0.42 | +0.05 [0.00, 0.08] | +0.12 | -0.08 | -0.07 |
| Byron, opening (4.7 ms) | -0.72 | -0.03 [-0.10, 0.02] | +0.07 | +0.03 [-0.02, 0.05] | +0.02 [0.00, 0.07] |

- On medium at its own size, where the water also mirrors the city, `waterSkip` and `waterFar:4` save nothing either.
- To the eye, `waterFar`: water far off loses its fine ripples and broken highlights and is smoother. `waterSkip`: nothing meant to
  show; a few hundred pixels move by up to 4 levels in 255, so it is not identical and stays off.
- Worth one try on a phone, whose texture reads may be the limit; both switches stay until Viveka has tried them on one.

## Rain that darkens

`rainClamp`, off by default because it changes the page as it was. A rain streak's opacity is 1 at its middle and 0 at its edges. A streak
is thinner than a pixel, so multisampling can work the opacity out at a centre beyond the edge, where it is below zero, and the streak then
darkens what is behind it. The switch keeps it from going below zero. On mini, which has no multisampling, it changes no pixel, which
bears the cause out; on medium it changes about a sixth of the pixels in rain, by up to 64 levels. To the eye: the dark dashes beside and
along the streaks go, and the light ones stay. Before and after, over dark glass and over water, on medium at 13:00: `rain-clamp.jpg`
beside this file. It adds one `max` to the rain's shader, and no time that could be measured on any tier.

## What did not help

- One large triangle for each pass, as the brief had it. It interpolates the texture coordinate a hair differently, which moves
  samples that fall on texel edges. `triPass` therefore draws the same two triangles as three's plane.
- `depthShadow`, `triPass` and `invalidate` do not change whole-frame time measurably on this GPU.

## Not done

Any device but this Mac. Low and mini at their own sizes, beyond the noise. The cause of the bloom option's slower frames.
