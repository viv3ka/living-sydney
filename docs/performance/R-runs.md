# R. Tiles drawn in runs, and reduced meshes

2 January 2027, branch `claude/frame-rate-graphics-perf-1965e0`, from `sydney` 079b497. Apple M1 Ultra, Chromium through ANGLE Metal, 1600x900 at 2x,
high tier unless given; the live cities, Sydney aecd309e87 and Melbourne b5cbe8db5e. Other sessions were using the Mac for much of it. Nothing was measured on a phone.

## What was found

Against the programme's last commit (825b46d) on its own tiles, Sydney is much as it was. Melbourne's middle had doubled, in millions of triangles a frame:

| view | December | 2 January |
|---|---|---|
| Opening view | 7.6 | 14.3 |
| Flinders Street | 5.6 | 12.9 |

- **Four tiles hold it.** `b` 0_-1, 0_0, -1_2 and -1_-1 went from 229,000 triangles to 3.06 million with the hand-built landmarks. Each is drawn for the picture, the shadow map and the water's mirror.
- **They are drawn in full out to about 6 km**, because the lens is 20 degrees. At the opening view a pixel is about a metre.
- **Far tiles drew what near ones cover.** Their shader threw it away a fragment at a time: 510,000 triangles in each of the three pictures, with the camera 1,500 m from Flinders Street.

## What was built

| switch | default | what it does |
|---|---|---|
| `chunks` | on | the worker puts a heavy tile's triangles in order, so that what is out of view, or under a nearer tile, is not drawn (`chunks.ts`, `runs.ts`). It also takes the marking of towers, lots and clear glass off the page's own thread |
| `detail` | 0.35 (her choice, 2 January); `detail:0` is off | landmarks drawn with reduced meshes from further back, out by no more than that much of a pixel; in the shadow map, of a texel; in the mirror, which is half the size, of one of its own |

- **The levels** are out by 0.2, 0.4, 0.8 and 1.6 m. Melbourne's heaviest tile has 50, 32, 20 and 9% of its triangles in them. They use the full mesh's own corners, so only triangles are added.
- **The worker makes them after the first view is in**, as it does the order of the triangles: 3 s of its time for that tile on this Mac, a little at a time. No rebake and no download.
- `simplify.ts` is written here because meshoptimizer is WebAssembly, which the page's security policy does not run. Allowing that would be a change to the policy.
- **How true they are**: of points sampled on the true surface at the first level, 99% lay within 0.12 m of the reduced one. Solids up to twice the error long are left out. Longer ones never are, or the Arts Centre's spire, all thin bars, goes.

## The same picture?

`bench.mjs --pictures`, `-chunks` against the defaults, six views, day and night, both cities. Up to 20 more pixels of 1.44 million differ by over 3 levels of 255 than between two loads of one page; at Luna Park, Melbourne Airport and
Fairy Bower none do. They are faces lying in one plane, where the last drawn is seen and the order between chunks has changed. A building looked at by itself and the year 1955 were compared by eye and look alike.

`detail` does change the picture: `detail/17-reduced-melbourne-opening.jpg`.

## Time

Both ways on one page, in turn, 60 pairs, the shadow map drawn every frame. Milliseconds a frame, and what is saved.

| Melbourne | whole tiles | `chunks` saves | with `detail:0.35` | with `detail:0.7` |
|---|---|---|---|---|
| high, opening view | 9.2 to 10.6 | nothing | 0.2 to 0.35 | 0.4 to 0.6 |
| high, 1,500 m | 6.4 to 7.2 | 0.6 | 0.4 to 0.5 | 0.75 to 0.8 |
| high, 420 m | 5.4 to 5.9 | 0.4 | 0.2 to 0.4 | 0.4 to 0.5 |
| mini, opening view | 2.9 to 3.4 | 0.2 | 0.3 | 0.1 to 0.3 |
| mini, 1,500 m | 2.8 to 3.3 | 0.2 to 0.3 | 0.4 | 0.3 to 0.5 |
| mini, 420 m | 2.2 to 3.3 | 0.4 | 0.5 | 0.15 to 0.7 |

Two runs, the second on the final code (one run for `detail:0.35` on mini). Sydney's opening view saves 0.25 of 6.8 with `chunks`, in one run; whole-city and regional views save nothing. The loading screen lifts no later. Tiles thrown out and fetched again five times leave as many GPU buffers each time.
In the ordinary benchmark none of this can be told from noise on this Mac, which held 60 frames a second throughout.

## What did not help

- Leaving out small solids without reducing the rest: 40 to 60% left where the reduced meshes leave 20 to 30%.
- Quadric error averaged by area, as is usual: fewer triangles, but whole thin walls folded away.
- A mesh for each chunk: 240 more draws at the opening view for nothing saved there. One mesh draws several runs instead.

## Left

- Script is up about 0.4 ms a frame in Sydney and 0.8 in Melbourne since December. It is spread over new things: unnamed trees take three draws a tile where trees took one; seats and cars near the eye.
- After landmarks the opening view's largest parts are ground (2.7 million triangles) and trees (2.0 million).
