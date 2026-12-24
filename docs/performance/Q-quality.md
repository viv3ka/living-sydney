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

## What changes

Each part is behind a switch, off by default. The rules are in `web/src/engine/pace.ts`, apart from the engine, so that
`tests/pace.test.ts` can run them against simulated devices.

- **`pace`**: the refresh rate is measured from the time between the browser's calls, and the budget is one refresh. On a display
  of 90 Hz or more a device that cannot keep up draws every second refresh before it gives up any picture. `pace:60` never draws faster than that.
- **`steer`**: CPU time is the frame's script; GPU time is read from fences, which need no timer queries. The larger one that
  explains the late frames decides. GPU: samples, shadow reads, then pixels. CPU: how far the detailed city reaches. Neither:
  nothing. It rises only when the measured time, scaled up by the work a rise adds, still fits. A step that saves nothing is undone.
- **`rest:N`**: with the camera still and nothing moving a pixel between two frames, N frames a second.
