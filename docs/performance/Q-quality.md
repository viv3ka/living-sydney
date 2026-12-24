# Q. The quality controller and pacing

## How `adapt` decides today

Every half second it takes the mean time between frames, and nothing else.

- Over 20 ms counts as slow (twice over 45 ms), under 17.6 ms as fast. The limits assume a 60 Hz display.
- Five slow counts: the scene's `scale` falls by 0.1, down to the tier's least. At the least, and over 36 ms three times, the
  tier falls by one and never comes back in that visit.
- Twenty-four fast counts (12 s): the scale rises by 0.1, or the tier by one. A rise that is followed by a fall within 9 s is
  not tried again for 3 minutes.

What is wrong with that, read from the code:

1. **A display that is not 60 Hz is misjudged.** At 30 Hz (an iPhone in low power mode) or 50 Hz every frame is "slow" on any
   device, so the scale goes to its least and stays. At 120 Hz a page that jumps between 60 and 120 frames a second looks fast.
2. **It gives up pixels whatever the cause.** When the script is what takes the time, the picture softens and nothing is gained.
3. **On the high tier a fall in scale can add work.** The scene has 2 samples a pixel above 3.3 million pixels and 4 below. At
   the full budget of 4.2 million it has 2; at a scale of 0.8, 2.7 million pixels with 4: from 8.4 million samples to 10.8.
4. **It rises by trial**, every 3 minutes, because it does not know what a rise would cost.

## What was built

Each part is behind a switch, off by default; with all of them off the loop and `adapt` run as before. The rules are in
`web/src/engine/pace.ts`, apart from the engine, so that `tests/pace.test.ts` can run them against simulated devices.
`Engine.start`, `adapt` and what follows it use them. `tools/dev/quality.mjs` watches them on a real page.

| switch | what it does |
|---|---|
| `pace` | the frame's budget is one refresh of the display, whose rate is measured. At 100 Hz and more, a device that cannot keep up draws every second refresh (or as many as leave 50 frames a second) before it gives up any picture |
| `pace:60` | the same, and never more than 60 frames a second; any number |
| `steer` | what to give up chosen by measured CPU and GPU time. It acts only when the quality setting is automatic |
| `rest:30` | 30 frames a second at rest; any number from 10 |
| `heat` | with `steer`: acts on a device that slows with heat before its frames are late |
| `keepSamples` | with today's controller: a fall in scale no longer raises the samples from 2 to 4 (fault 3 above) |

- **The rate** comes from the time between the browser's calls. A faster rate is believed when seen; a slower one only when the
  page's own work is too short to explain it.
- **CPU time** is the script of `frame`. **GPU time** comes from fences on two frames together, about twice a second when frames are late and every two
  seconds otherwise. It needs no timer queries. How much of it falls after the script tells which of the two holds the page up.
- **The GPU's ladder**: samples from 4 to 2, shadow reads from 7 to 4 (only with `shadowTaps:0`, since the number is otherwise fixed
  in the shader), then pixels by the tier's steps. It goes straight to the rung that should fit. Samples stay down while pixels are.
- **The CPU's ladder**: how far the detailed city, trees and people reach, by the lower tiers' own values, without reflections where that tier has none. No pixels.
- **B's levers** (D-detail.md): with `region:2`, a view of the whole region goes to the merged level first, whichever is late, and is held to the
  detailed one until then. Trees go to the far form at 24 px, then 40 px, once pixels are not enough, and only for the GPU and in a view with trees: they save the script nothing.
  So the GPU gives up region, samples and pixels, trees, reach; the script region, reach. `steer` sets the trees itself and needs no `treePx` or `treeShadow`.
- **Neither explains it**: nothing is given up.
- **Taking back**: only when the measured time, multiplied by the work a rise adds, is under 80% of the budget; otherwise one try after
  three minutes, and each later one after twice the wait. A step that saved nothing while frames were still late is undone.
- **A tier** goes only when the GPU is the cause, nothing else is left and frames take over 2.16 budgets, as today.
- **At rest** means: no touch, pointer or key for a second; the camera still; nothing loading or fading; and nothing at 35 m/s, a fast train, moving a CSS pixel
  between two frames. So 30 frames a second comes on beyond about 1.2 m a pixel and 10 beyond 3.5. Closer views always draw every frame.

**The heat guard.** It times the GPU at one view and quality, and once a second a fixed loop of script, each against its own best. A device found
an eighth slower for half a minute is called hot. It is then held to 75% of the budget and to 60 frames a second, gives up at most one step a minute, and takes nothing back until it has cooled.

**P's levers not used.** `bloomLevels`: P found no whole frame faster for it. `aoTaps`: fixed in the shader, so a change would compile a program in
mid-flight, for 0.5 ms at most at 6400x3600.

## Measured

24 December 2026, Apple M1 Ultra, Chromium 1228 on ANGLE Metal, a 60 Hz display, 1600x900 at 2x unless given, opening view, high tier with the
controller on, other sessions at work on the Mac. The script was slowed by DevTools; a slow GPU was stood in for by a 6400x3600 picture with 4 samples (`maxPx:24,msaa:4`).

| city, load | switches | given up | frames a second after |
|---|---|---|---|
| Sydney, script 6x slower, 2,000 vehicles | none | scale to 0.72, by 9.9 s | 38.2 |
| | `pace,steer` | reach to 0.36 by 8.0 s, no pixels | 56.5 |
| Byron, the same | `pace,steer` | nothing | 59.1 |
| Sydney, script 4x slower, 2,000 vehicles, camera swinging | none | scale to 0.72 | 50.8 |
| | `pace,steer` | reach to 0.36 by 13.4 s, no pixels | 59.2 |
| Byron, the same | `pace,steer` | nothing | 60.0 |
| Sydney, 6400x3600, camera swinging | `pace,steer` | samples to 2 and scale to 0.9, once at 2.5 s | 60.0 |
| Byron, the same | `pace,steer` | nothing | 60.0 |

No run changed anything in its last two thirds (30 s still, 80 s swinging). One flight each. In simulation, 400 devices over ten minutes at 30, 50, 60 and 90 Hz made
1.2 changes each on average after the first minute, and 8 at the most.

When the load lifts (Sydney, script 6x slower for the first 25 s, 2,000 vehicles): reach fell to 0.72 at 1.9 s and 0.5 at 5.0, and came back to 0.72 at 30.5 s and to 1 at 49.9.

`bench.mjs --pictures` finds the same pictures, tiles and vehicles under `none` and `none,pace,steer` with the tier held (Sydney, three views, 13:00 and 21:00).

The rules for taking back were made more patient after the flights in the table; the lifted load and the simulation are with the final ones.

A minute at rest. The GPU figure is frames a second times the time of a frame drawn at full speed, so it is an estimate, and no lower than the truth.

| city, view | switch | frames drawn in the minute | script, ms a second | GPU, ms a second, at most |
|---|---|---|---|---|
| Sydney, opening | none | 3,600 | 188 | 468 |
| | `rest:30` | 1,800 | 134 | 234 |
| Sydney, Greater Sydney | none | 3,600 | 473 | 570 |
| | `rest:10` | 600 | 97 | 86 |
| Byron, opening | none | 3,600 | 180 | 324 |
| | `rest:30` | 1,800 | 71 | 210 |
| Byron, Cape Byron | `rest:10` | 3,600: too close a view to rest | as without | as without |

Script time moves between runs of the same thing: Byron's Cape view without the switch gave 176 in one and 129 in another.

### B's levers, `keepSamples` and `heat`

One flight each, high tier, 1600x900 at 2x.

| city, load | switches | what happened |
|---|---|---|
| Byron, whole region, script 8x slower | `pace,steer,region:2` | the merged level at 2.1 s, nothing after; 60.0 frames a second |
| Byron, Cape Byron, script 8x slower | the same | nothing given up; 60.0 |
| Sydney, script 6x slower, 2,000 vehicles | none | scale 0.8 with 4 samples; 50.2 frames a second, a full-speed frame 7.4 ms |
| | `keepSamples` | scale 0.8 with 2 samples; 50.1, and 6.1 ms |
| Sydney, script 2x slower, 3x from 45 s | `pace,steer,heat` | called hot; scale 0.9 at 49.5 s and 0.8 at 111.1; no late frames, 60.0 |
| Byron, nothing slowed, camera swinging, 100 s | the same | never called hot; nothing given up |

**Trees.** No picture this Mac can draw was late enough to reach them, so `quality.mjs --gpu N` multiplies the GPU's measured time, and calls frames as late as that would make them. The saving of each step is
the Mac's own. GPU milliseconds as the controller read them, opening view, before each step and after it:

| city, GPU's figures | whole | pixels at 0.72 | trees at 24 px | trees at 40 px | then |
|---|---|---|---|---|---|
| Sydney, 2.5x | 31.8 | 28.5 | 25.5 | 24.7 | reach to 0.36 by 17.0 s, nothing after |
| Byron, 2.5x | 24.0 | 19.5 | 17.0 | 16.5 | reach to 0.5 by 43.5 s, nothing after |
| Sydney, 5x | 51.0 | 56.0 | 48.5 | 56.0 | reach to 0.36 by 11.3 s, the medium tier at 34.8 s, all of its own given up by 49.1 s |
| Byron, 5x | 47.5 | 38.5 | 32.0 | 33.0 | reach to 0.36 by 16.3 s, nothing after |

The first step to 24 px took 11 to 17% off, the second to 40 px 3% or nothing. One flight each, and Sydney's at 5x are too scattered to say how much any step saves.

In simulation, five made-up phones warming over half an hour were late for 14, 34.5, 13.5, 0 and 30 s without the guard and 0 with it.

`--pictures` finds the same pictures under `none` and `none,pace,steer,heat,keepSamples` in both cities, three views by day and by night, with the tier held (merged build, `c2f5fb0`).

## What did not work

- **`?bench` hung at its first stop** from `8b5586f` to `6e33101`: the loop left out the benchmark's full-speed frames, so the stop never ended. A flight was seen to finish after the mend.
- **Fences read naively.** With one fence at a time the second frame could go untimed and the next read 21.9 ms for a frame of 15. Timing two together mended it.
- **The GPU blamed for a slow script.** On a thread that is always busy a fence is not asked after until the next frame's script is done. The
  time after the script now runs only to when the fence was last asked.
- **`rest` alone under today's rules** took the longer gaps for slowness and cut the scale to 0.72. `adapt` now leaves a half second with frames left out alone.

## Not done or not known

- A display over 60 Hz was only simulated, as was one of 30 or 50. No phone, Safari or Firefox: whether their fences read true is the first thing to see. The settings panel's line gives the rate and the last reason.
- **A fall of tier starts again with nothing given up.** At 5x in Sydney the frames went from 36 ms to 49.5 when the medium tier came in at full scale, and were back at 37.5 only 14 s later. There the tier gained nothing. Carrying over
  what was given up would mend it; it is not done.
- When neither ladder is enough and the CPU is the cause, frames stay late: nothing more is given up.
- **The region lever is not live until `tiles.ts` has a field for it** (not Q's file). `engine.ts` leaves the lever out where `merged` is missing, and `region:2` then
  works as B left it. After `treeShade`: `merged = true;`. Before `const whole`: `if (!this.merged) this.region?.clear();`, and `REGION > 0 && this.merged ? this.squares(`.
  The page runs below had this patch. Sydney's baked city has no `r` level, so there the lever has nothing to do.
- No device was seen to grow hot. The guard was tried with a script slowed part way through a flight, and with made-up phones in simulation.
- The guard can act for nothing: a simulated phone that would have warmed by 40% and never been late lost some of the detailed city's reach.
- The heavier picture of 9600x5400 with 4 samples was never late on this Mac, and was timed faster than 6400x3600 had been. It is not understood, and nothing here rests on it.
