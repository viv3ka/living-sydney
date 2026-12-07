# First p tiles, for R (workstream N, 7 December 2026)

**Replaced the same evening by the whole cities.** Both cities are now baked whole with `tools/bake.sh` in this worktree, at
the same paths (`web/public/<city>/city/p/`, listed in `meta.json`'s `tiles.p`): Sydney `v` `cc98eb8ec4`, 2,398,405 links in
4,364 tiles; Melbourne `v` `d869a81180`, 4,123,952 links in 3,769 tiles. `docs/active-travel/handoff-network.md` has what
was checked. The boxes below are kept as a record of the first tiles.

Real `p` tiles of the walking and riding network for a central box of each city, baked by `tools/bake/paths.py` on the
pinned cities (Sydney `acfe1dcf21`, Melbourne `b83ba1c6b2`) and left beside their other tiles, with `meta.json` naming them
in `tiles.p`. Nothing else in either city differs from the pinned one (`tools/bake/compare_city.py`: only `p` is new, and
of `meta.json` only `v` and the `p` list differ).

| City | Box (south, west, north, east) | Tiles (tx, ty) | Links | Absolute path | meta.json `v` |
|---|---|---|---|---|---|
| Sydney | −33.882, 151.198, −33.843, 151.222: Town Hall to Circular Quay, the Opera House and the whole Harbour Bridge to Milsons Point | tx −2 to 1, ty −2 to 2 (20 tiles) | 55,515 | `/Users/viveka/living-sydney/.claude/worktrees/active-travel-n-network-1808fa/web/public/sydney/city/p/` | `c65918eb92` |
| Melbourne | −37.832, 144.948, −37.805, 144.990: the Hoddle grid, Southbank, Birrarung Marr and across to the MCG | tx −2 to 2, ty −3 to 0 (20 tiles) | 77,030 | `/Users/viveka/living-sydney/.claude/worktrees/active-travel-n-network-1808fa/web/public/melbourne/city/p/` | `41699af646` |

Each tile is `p/<tx>_<ty>.bin.gz`, as the contract and `tools/bake/ptile.py` give it; read it with
`shared/movement/ptile.ts` (or `ptile.unpack` in Python). The city's own `meta.json` and `meta.json.gz` beside them list the
tiles in `tiles.p`.

What to know in using them:

- **They are a box, not the city.** The network was built from the roads within 500 m of the box's tiles, so links near the
  outer edge of the outermost tiles stop short or hang loose. The full bake (to come) replaces them.
- **They will change.** These are the first tiles that pass the checks below; ids and keys follow from OpenStreetMap's ways
  and the points, so most stay, but anything that depends on how lines are cut (ids of links on a way that gains a
  junction) can move.
- **Checked so far.** Routes on the tiles against routes on OpenStreetMap's own ways (`tools/bake/paths_check.py`): Town Hall
  station to the Opera House forecourt, 2,060 m against 2,071 m; across the Harbour Bridge on its eastern walkway, 2,134 m
  against 2,105 m; riding across on its western cycleway, 1,724 m against 1,718 m; Flinders Street Station to the MCG over
  William Barak Bridge, 1,482 m against 1,475 m. Every link lies within 0.19 m of the ground or deck it is drawn on, except
  those that rise to meet a deck the bake draws apart from them (325 in Sydney's box, 242 in Melbourne's). In each box over
  90% of the walking length is one connected network; the rest is mostly cut off by the box's edge.
- **The weeks are placeholders.** Every link has `w` and `r` with basis 0 (representative), class 0, an even tide and source
  0, from a small table of defaults by kind and land use in `tools/bake/paths.py` (`DEFAULT_WEEK`). They are there so the page
  has people to draw; workstream M replaces them.
- **Node kinds.** An end whose node is a station entrance (or a station with no entrance mapped near it), a stop (bus, tram,
  light rail) or a wharf says so in the `d` byte 6.
