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

- **The rate** comes from the time between the browser's calls. A faster rate is believed when seen; a slower one only when the
  page's own work is too short to explain it.
- **CPU time** is the script of `frame`. **GPU time** comes from fences on two frames together, about twice a second when frames are late and every two
  seconds otherwise. It needs no timer queries. How much of it falls after the script tells which of the two holds the page up.
- **The GPU's ladder**: samples from 4 to 2, shadow reads from 7 to 4 (only with `shadowTaps:0`, since the number is otherwise fixed
  in the shader), then pixels by the tier's steps. It goes straight to the rung that should fit. Samples stay down while pixels are.
- **The CPU's ladder**: how far the detailed city, trees and people reach, by the lower tiers' own values, without reflections where that tier has none. No pixels.
- **Neither explains it**: nothing is given up.
- **Taking back**: only when the measured time, multiplied by the work a rise adds, is under 80% of the budget; otherwise one try after
  three minutes, and each later one after twice the wait. A step that saved nothing while frames were still late is undone.
- **A tier** goes only when the GPU is the cause, nothing else is left and frames take over 2.16 budgets, as today.
- **At rest** means: no touch, pointer or key for a second; the camera still; nothing loading or fading; and nothing at 35 m/s, a fast train, moving a CSS pixel
  between two frames. So 30 frames a second comes on beyond about 1.2 m a pixel and 10 beyond 3.5. Closer views always draw every frame.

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

## What did not work

- **Fences read naively.** With one fence at a time the second frame could go untimed and the next read 21.9 ms for a frame of 15. Timing two together mended it.
- **The GPU blamed for a slow script.** On a thread that is always busy a fence is not asked after until the next frame's script is done. The
  time after the script now runs only to when the fence was last asked.
- **`rest` alone under today's rules** took the longer gaps for slowness and cut the scale to 0.72. `adapt` now leaves a half second with frames left out alone.

## Not done or not known

- **`speed` needs one line in `city.ts`**, which is not Q's file: without it `rest` takes 35 m/s for the fastest thing, so played-back time and falling rain or snow would
  step: `en.speed = () => (weather.rain > 0 ? Infinity : 35 * Math.max(1, fleet.playback));`, with snow if `weather` tells of it.
- A display over 60 Hz was only simulated, as was one of 30 or 50. No phone, Safari or Firefox: whether their fences read true is the first thing to see. The settings panel's line gives the rate and the last reason.
- Tiers were not seen to change on a real page under `steer`, only in simulation.
- When neither ladder is enough and the CPU is the cause, frames stay late: nothing more is given up.
- The guard against slow warming (item 4) is not begun. `steer` already answers a GPU that slows with heat by giving up pixels when frames turn late; what is missing is acting before they do.
