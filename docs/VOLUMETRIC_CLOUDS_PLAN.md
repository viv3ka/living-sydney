# Volumetric clouds: the plan

Goal: the cities' clouds become real volumes, lit by the same sun and moon as the city, shaped by the weather the
adapters already observe, and casting the shadows they appear to cast. The clouds are an option, switched on where the
GPU can afford them and switched off again when it cannot. Without them the city looks as it does today. Written 21
December 2026 on `corrections` at `5843420`. Phase 0, the spike, is built and measured ("Phase 0: what it cost"). On its
result Viveka chose shadows and stills over live volumes; those are built too ("Built: shadows and stills").

The source is [Cloud Lab](https://github.com/lovisdotio/cloud-lab) by Lovis Odin (MIT), a WebGL 2 volumetric cloud
renderer of about 35 KB of JavaScript and 19 KB of GLSL, read at its December 2026 head.

## What Cloud Lab is

- **A formation, not a sky.** One seeded cloud of eight families (cumulus, cumulonimbus, cirrus, lenticular, mammatus,
  stratocumulus, supercell, "sea of clouds") in a box 12 to 24 km across. Units are kilometres, Y up.
- **Four stages a frame.** The CPU builds a 112 × 80 × 112 distance field of ellipsoids from the seed. A GPU pass carves it
  into a 160 × 112 × 160 density volume (RG8, mipmapped) with tileable 3D noise (`cells.dat`, 96³ RGBA8, 3.5 MB). A second
  pass builds a 96 × 72 × 96 light cache (optical depth to the sun, upper and lower sky visibility, illuminated mass). A
  full-screen ray march then integrates extinction, forward scattering and approximate multiple scattering.
- **Cost.** The march takes fixed steps of 23, 45 or 62 m (quality 2, 1, 0), up to 1024 of them, through clear air as well
  as cloud, so as not to miss thin backlit wisps. Detail comes from temporal accumulation, which it throws away whenever
  the camera, light or appearance changes.
- **When it rebuilds.** The density volume on a new seed or erosion; the light cache on any change of sun bearing,
  elevation or density. Wind, shear, lift and swirl are a time-varying warp in the shader and cost no rebuild.
- **What it owns.** Its own WebGL 2 context and canvas. Its output is opaque, tone-mapped, with bloom, grain and lens shafts
  already applied. Its light comes from seven fixed rigs (`gold`, `storm`, `moon` …) of linear RGB colours.

## What Living Cities draws today

- **Clouds** (`web/src/engine/weather.ts`): five transparent planes from 1500 to 2020 m, shaded by 2D noise
  (`cloudAt()` in `env.ts`), drifting with the observed wind. They fade in only when the camera is more than 12 km out and
  are fully drawn from 38 km. Closer than that there are no clouds at all.
- **Cloud shadow** (`cloudShadow()` in `env.ts`): the same 2D noise, offset along the sun, darkens the ground and buildings
  by up to half. It does not match anything visible, since the planes that would cast it are hidden at the distances
  where the shadows show.
- **Sky** (`sky.ts`, the background quad in `engine.ts`): ephemeris sets the sun and moon; observed cloud fraction,
  precipitation and visibility grey and dim the light (`uSunCol`, `uSkyCol`, `uHorizon`, `uZenith`, `uFogCol`, `uCloud`).
- **Pipeline** (`post.ts`): the scene renders in HDR with depth at an internal resolution set by the tier and the frame-time
  governor; AO, bloom, depth of field and the grade follow; a sharpening pass resamples to the display.
- **Camera** (`camera.ts`): an orbit from 220 m to about 130 km, tilted 12° to 89°. The opening pose (6.4 km at 42°)
  puts the eye about 4.3 km up. **For most of the views people use, the camera is above any real cloud base.**
- **Weather the server already has** (`server/src/adapters/env/weather.ts`): total cover, cover by low, middle and high
  band, METAR layers with base heights, wind speed and direction, gusts, precipitation, visibility, thunder. Only the
  total reaches the shader today; `cloudLow`, `cloudMid` and `cloudHigh` reach the client, and the layer bases stop at
  the server.

## Why it cannot be dropped in as it is

1. **Its own context.** Copying a second WebGL canvas into Three.js every frame costs a cross-context copy, has no depth,
   and arrives tone-mapped, so it would be graded twice. The shaders must run inside the city's renderer.
2. **One formation against a city 55 km wide.** A deck over the city needs the tiling families (stratocumulus and sea,
   which already wrap with mirrored repeat) or several formations placed across it.
3. **The camera looks down through the deck.** A truthful overcast at 1 km would hide the city from the opening view. The
   miniature must stay readable; see "The clouds and the view" below.
4. **Depth.** Fog and low stratus come down among the towers. The march has to stop at the scene's depth.
5. **The sun moves every frame.** Cloud Lab rebuilds its light cache on any change of sun angle; ours changes continuously,
   and fast at the clock's higher speeds.
6. **Fixed lighting rigs.** Ours is computed from ephemeris and weather; the rigs must give way to `sky.ts`.
7. **A camera that never rests.** Follow mode and the eased orbit move the camera nearly every frame, so history that
   resets on movement would never accumulate. Reprojection is needed.

## The approach: port the engine, keep our pipeline

Vendor Cloud Lab's `engine/` as `web/src/engine/clouds/` with its MIT licence beside it and a credit in the README
(`DATA_LICENSES.md` covers data, and this is code). Keep the GLSL close to upstream so fixes can be carried across,
and put our changes in a few clearly marked places.

1. **One context.** Run the two bake passes with raw WebGL 2 calls on `renderer.getContext()`, followed by
   `renderer.resetState()`; they are already written that way and use four-layer MRT, which Three's 3D render targets do
   not offer. Run the march as a Three `ShaderMaterial` pass inside `Post`.
2. **Where in the frame.** After the scene renders into `rt` (HDR and depth), before AO, bloom and the grade:
   - march at a fraction of the internal resolution (half on `high`, a quarter otherwise), from the eye to the nearer of
     the scene depth and the deck's far side, writing linear radiance and transmittance;
   - accumulate over frames with reprojection from the previous view, rejecting history where depth or colour disagrees;
   - upsample with a depth-aware filter and composite into `rt` before bloom, so the city's single tone map, bloom and
     depth of field act on the clouds too;
   - drop Cloud Lab's finish pass (tone map, grain, bloom, lens shafts). Its shafts can return later as an input to our
     grade.
3. **Light from the sky we already compute.** Feed the march `uSunDir` and `uMoonDir` (whichever lights), and build its
   `zenith`, `horizon`, `below`, `direct`, `sky` and `bounce` from `uZenith`, `uHorizon`, `uGndCol`, `uSunCol`, `uSkyCol`.
   Convert Cloud Lab's bearing (from +Z towards +X) to ours (+X east, +Z south) in one function with a test.
4. **A light cache that keeps up.** Quantise the sun to steps of about 0.25°, double-buffer the cache, and build the next
   one a few slices a frame (it bakes four Z slices a draw already), swapping when complete. The density volume only
   rebuilds when the weather changes the form.
5. **Metres, not kilometres.** One scale at the boundary (×1000) and a deck origin placed on the city's `SPAN`.

## From weather to clouds

| Observed | Drives |
|---|---|
| `cloudLow`, `cloudMid` (and METAR layer bases, once sent to the client) | which decks exist, their base heights and their density |
| total cover in 0…1 | erosion and density: broken cells at 0.3, a closed deck above 0.85 |
| `wx`: `thunder`, heavy `precipMmH` | a cumulonimbus or supercell cell placed upwind of the centre, with `lift` and `swirl` raised |
| `wx`: `cloudy` with low cover high | stratocumulus or "sea" deck |
| `windMps`, `windDir`, `gustMps` | `shear`, drift direction and time scale (`wind`), as the planes drift now |
| `cloudHigh` | stays a cheap 2D shell (cirrus at 8 km is thin and far; a volume buys little) |
| visibility, `fog` | haze, and whether the low deck touches the ground |
| clear | no volume, nothing marched: the pass costs nothing |

The seed comes from the hour and the city, so a visitor who returns within the hour sees the same sky, and the form changes
when the weather does, eased over a minute or so rather than popped. A form change is a density rebuild, so it waits for a
quiet frame. Sending the METAR layer bases needs one field on the server (`layers: { amount, baseM }[]`); until then the
bands give 1.2 km, 3.5 km and 8 km.

## Shadows that match

Once the light cache exists it knows the optical depth to the sun at every cell. Project it once per rebuild into a 2D
transmittance map along the sun, and have `cloudShadow()` read that map in place of the noise when the volumes are on.
Ground, buildings, trees and water then darken under the clouds a visitor can see. This is the most visible gain at the
zoom most people use, and it is cheap: one texture read in shaders that already call `cloudShadow()`.

## The clouds and the view

A truthful overcast would hide the city from above. Three ways to keep the miniature readable; they can be combined:

- **A clearing over the focus.** Thin the clouds in a soft-edged column around the line from the eye to the point being
  looked at, so the city shows through a hole in the cloud, as from an aircraft. Cheap (a factor in the march), and the
  rest of the deck stays honest.
- **Fade by altitude.** As today, but per deck: full when the camera is far above or below it, thinned while the eye
  passes through.
- **Low views get the sky.** At tilts under about 25° and short distances the eye is under the base looking out: no
  clearing is needed, and this is where the volumes look their best.

The clearing is the recommendation. Wireframe mode turns the clouds off.

## Switchable, and how it falls back

- **Setting** `clouds`: `off` | `flat` (today's planes and noise) | `volumetric`. Kept in `localStorage` as
  `lb.clouds`, like the other preferences, with `?clouds=volumetric` for testing and screenshots. Default `flat` everywhere.
- **Offered** on `high`, and on `medium` by choice. Not offered on `low` or `mini`, nor on phones.
- **Loaded only when chosen.** The module and `cells.dat` come by dynamic import, so the default page gains nothing. If
  3.5 MB is too much, `noise.mjs` can generate the tile in a worker, or a 64³ tile can be tried.
- **The governor gives the clouds up first.** When frames run slow, the march steps down before the city's resolution
  does: quality 1 → 0, then half → quarter resolution, then back to `flat`, remembered for the session. A visitor who chose
  volumetric is told once, in a line, that the clouds were simplified to keep the city smooth.
- **Stills always can.** Posters and social images (`pxBudget`) can render the volumes at quality 2 with Cloud Lab's
  `still()` accumulation, on any machine, because time does not matter there.

## Budget

To be measured in phase 0, but the targets are: under 3 ms a frame for the march and composite on an Apple M-series or a
mid-range discrete GPU at half the `high` internal resolution; GPU memory under 20 MB (density about 6 MB with mips, light
cache about 3 MB, noise 3.5 MB, two history targets). If phase 0 shows the march cannot meet 3 ms at quarter resolution
on an M1, the right answer is shadows and stills only, with the flat clouds kept on screen.

## Phase 0: what it cost (21 December 2026)

Measured on an Apple M5 (ANGLE Metal, Chrome-based app browser), at the `high` tier's internal resolution, 2560 × 1600
with 2× MSAA, through the city's own `Post` pipeline. The page (`web/clouds-bench.html`, on the dev server) draws a ground
plane under today's 15:00 sun from `sky.ts`, with the city's camera rig at four poses. It does not load the city, which
was not on this machine, so the figures are what the clouds add, not a whole frame of Sydney. Each figure is the median
of 40 frames, each waited for on the GPU, with the clouds on minus the same frame with them off. The page ran in a
background window, which can only make the figures higher. Cloud Lab's stratocumulus, seed 18, base at 1200 m.

| Pose | Quarter px, Cloud Lab as is (q1) | Quarter px, q1, march only the deck's heights | Quarter px, q0 | Sixteenth px, q1 | Sixteenth px, q0 |
|---|---|---|---|---|---|
| Opening (4.3 km out, 24° tilt: the eye is inside the deck) | 37.8 ms | 34.5 | 9.3 | 10.3 | 3.4 |
| Opening, higher (6.4 km, 42°: just above it) | 45.2 | 44.4 | 13.5 | 14.9 | 5.2 |
| Street, 900 m, 12° (under the base, all ground) | 3.8 | 0.6 | 0.6 | 0.5 | 0.8 |
| Regional (40 km, 50°) | 7.4 | 7.1 | 3.7 | 2.3 | 1.4 |

"Quarter px" marches a quarter of the internal pixels (1280 × 800), "sixteenth px" a sixteenth (640 × 400). q1 and q0
are Cloud Lab's live and motion qualities. The density volume bakes in about 1 ms, once per form. **Rebuilding the
light cache costs about 1.6 ms** each time the sun moves a step.

What this says:

- **As Cloud Lab ships it, the march is far too dear for the live view: 35 to 45 ms on a current Apple GPU wherever the
  camera is near the deck, ten to fifteen times the 3 ms budget.** By the rule set above, phase 0 is a no-go for live
  volumes at quarter pixels.
- **The cost is the shading inside cloud, not the empty air.** Marching only the heights the deck can occupy saves little
  from above, though it makes views from under the deck almost free. Quality 0, which drops the fine erosion noise,
  is three to four times cheaper. That noise is the single dearest thing in the frame.
- **The cheapest setting, q0 at a sixteenth of the pixels, comes in at 3 to 5 ms on this GPU.** An M1 is perhaps
  two and a half to three times slower, so 8 to 15 ms: still over budget there. Without history it is also visibly noisy
  and soft. Temporal accumulation (phase 2) is what would make that setting look acceptable, and it costs time too.
- **The opening view sits inside a 1200 m deck.** Sydney opens 4.3 km out at 24°, with the eye at about 1.75 km. "The
  clouds and the view" is not a corner case.
- What works: the passes run in Three's context with raw WebGL and a state reset; the march stops at the scene's depth;
  the deck composites into the HDR picture before the grade; our sun and sky light it believably. Two traps were found:
  the scene's framebuffer has its depth attached, so compositing must go through a framebuffer of our own (otherwise
  WebGL drops the draw in silence); and Cloud Lab fades its deck into a dark lower-hemisphere colour at distance, which is
  wrong seen from above (turned off in the spike; our own fog should replace it).

**Recommendation.** Do not build the live volumes as planned. Build the parts that phase 0 shows are cheap: the bakes and
the light cache (the cache's ~1.6 ms rebuild spread across frames), **cloud shadows from the volumes (phase 4)**, and
**stills** at full quality. Keep `flat` clouds on screen. Live volumes then become a `high`-only experiment at q0 and a
sixteenth of the pixels with history, to be tried only after it is measured on an M1 and a mid-range discrete GPU. This
spike has only been measured on an M5.

Not measured: an M1, an Intel Iris Xe, a discrete GPU; the real city underneath (`?clouds=volumetric` in the app turns
the spike on, but the baked city was not on this machine); the cost of history and reprojection.

## Built: shadows and stills (21 December 2026)

What phase 0 recommended, built behind a switch and measured on the same M5 through the same page
(`web/clouds-bench.html`). The code is `web/src/engine/clouds/clouds.ts`; Cloud Lab's files are vendored unchanged in
`web/src/engine/clouds/vendor/`, with the commit they came from.

- **The switch.** `?clouds=` in the address, else the stored preference `lb.clouds`: `flat` (the default, the city as
  before), `shadows` (the deck shades the city and the flat clouds are drawn from it) or `volumetric` (also the live march,
  the experiment phase 0 priced). Nothing is loaded for `flat`: the module and the 3.5 MB noise tile come by dynamic import.
  There is no control on the page yet (decision 2).
- **The cloud map.** A 512² texture over the city and 20 km about it (about 265 m a texel for Sydney). For each point at sea
  level it holds the sunlight through the deck, as Cloud Lab's light cache measures it, and the cloud cover straight
  above. It uses the same advected and thinned density the march uses, with the coarse field only and none of the fine
  erosion. `cloudShadow()` in `env.ts` reads it, offset along the sun by the point's height, so ground, buildings, trees,
  water and people are all shaded by it. Overcast is still left to `sky.ts`, which greys the light, as before.
  `cloudCover()` reads it for the flat cloud planes in `weather.ts`. With the map off, both are what they were.
- **Its cost.** The whole map takes 3.9 ms to draw, so it is drawn one band of 16 a frame, 0.5 ms each and the whole every
  quarter second. The clouds drift far more slowly than that. With shadows on, a frame at the opening costs 3.3 ms against 2.9 ms
  without. A first version at 1024², with the fine erosion, took 46 ms whole. (Timing it means waiting on the map's own
  framebuffer: reading back the canvas did not wait for it and reported 0.1 ms.)
- **Thinned to the weather.** The deck is thinned by a bias on Cloud Lab's density before its mask, looked up from the
  observed cover (`thinFor`). The table was fitted by sweeping the bias and reading back the share of the map under
  cloud, and now that share equals the cover to within a percentage point from 0 to 1. The march's skip through empty
  air honours the same bias, or a thickened deck would show holes. Cloud Lab's light cache is still baked from the
  unthinned field, which matters only in stills.
- **Stills.** `lb.clouds.still = n` marches the next frame at every pixel, `n` times with fresh jitter, and averages.
  At 2560 × 1600, 8 samples take 1.1 s at quality 1 and 1.5 s at quality 2. `CLOUDS=8 node tools/dev/stills.mjs` lays the deck
  over the city and does this in every still saved from the canvas, with the flat clouds hidden. Where marched cloud lies
  in front of the scene, the grade now lets less ambient occlusion and depth of field through (the composite writes
  the cloud's transmittance into the picture's alpha). Without marched cloud the grade is unchanged.
- **Checked.** In the benchmark page: the shadows have the shapes of the clouds and fall beside them, away from the sun, from
  40 km out at 15:00 and from 12 km at 18:00; the map's cover follows the observed cover; the shared shaders compile.
  `tests/clouds.test.ts` holds the thinning table to its range and order.
- **Not checked.** Any of it over the real city: the baked city is not on this machine, so the app itself was not run
  with `?clouds=shadows`. Any GPU but the M5. The deck's drift still runs along Cloud Lab's x axis (east), not with the
  observed wind; its base stays at 1200 m and its form is always stratocumulus (phase 3).

## Phases

0. **Spike** (go or no-go). Cloud Lab's stratocumulus, unchanged, marched in the city's context at quarter resolution
   with depth, composited before the grade, at the opening pose. Measure on an M1, an M-series Pro, an Intel Iris Xe and a
   mid-range discrete GPU. Write the numbers here.
1. **Port.** Vendor the engine; raw-GL bakes with state reset; the march as a `Post` pass; metres; one static deck over
   `SPAN`; our sky colours in. No history yet.
2. **History.** Reprojection, rejection, depth-aware upsample. Done when follow mode and a slow orbit look stable.
3. **Weather.** The table above, the eased form changes, the light cache built across frames; layer bases sent from the
   server.
4. **Shadows.** The projected transmittance map read by `cloudShadow()`. Built, with stills (above).
5. **The view.** The clearing over the focus, altitude fades, wireframe off.
6. **The switch.** Setting, lazy load, the governor's order, stills, credits, a note in `ARCHITECTURE.md`.

Phases 1–2 are one person's careful week; 3–6 each a few days. Phase 4 alone gives most of the visible gain, and could
ship behind the switch before phase 5 is done, with the volumes visible only in stills.

## Tests

- Unit (vitest): bearing and unit conversions; weather → scene parameters; the seed for an hour and city; the governor's
  order of retreat.
- In the browser (Playwright, as the active-travel sheets were made): fixed-time stills at three poses under clear,
  broken, overcast and thunder, with and without volumes; frame times logged at the opening pose.
- The flat path must be unchanged pixel for pixel when the setting is `flat`.

## Risks

- **The march is too dear on the GPUs we target.** Phase 0 says so before anything else is built; shadows and stills
  remain worth having.
- **Ghosting.** Fast camera moves under reprojection smear thin cloud. Mitigation: reject harder at speed and accept noise
  for a moment, as Cloud Lab's quality 0 does.
- **Drivers.** Rendering into 3D texture layers fails on some devices (Cloud Lab throws). Catch it and fall back to `flat`.
- **Upstream drift.** Cloud Lab is new and changes. Pin a commit and note it in the vendored folder.

## Decisions for Viveka

1. Is the clearing over the focus acceptable, or should the camera's view of the city simply win (fade by altitude only)?
2. Where does the switch live: in the clock or details panel for everyone, or hidden behind the display-options control
   like the wireframe mode, until it has earned its place?
3. ~~Ship cloud shadows from the volumes before the volumes themselves are drawn live?~~ Yes (21 December 2026): built,
   with stills.
