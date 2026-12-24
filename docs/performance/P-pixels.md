# P. Pixels: findings

Measured 24 December 2026 on an Apple M1 Ultra (64-core GPU), macOS, Chromium 1228 through ANGLE's Metal back end, Sydney's
city, no keyed feeds. Byron's city was not baked yet. Four sibling sessions shared the machine, so small differences are given
with an interval. This GPU is far faster than most: the counts (passes, GL calls, bytes) carry to other devices, the
milliseconds do not.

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

## What did not help

- One large triangle for each pass, as the brief had it. It interpolates the texture coordinate a hair differently, which moves
  samples that fall on texel edges. `triPass` therefore draws the same two triangles as three's plane.
- `depthShadow`, `triPass` and `invalidate` do not change whole-frame time measurably on this GPU.

## Not done

Byron, and any device but this Mac. The options of the brief's item 2, and the per-feature costs of item 3 beyond the table above.
