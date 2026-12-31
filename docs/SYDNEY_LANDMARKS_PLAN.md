# Sydney's landmarks by hand: the plan

Goal: the Sydney buildings in the Royal Australian Institute of Architects' 3D Warehouse set that are worth having, modelled by
hand from open sources, as the Opera House and the Harbour Bridge are. Written 30 December 2026.

**Already done:** Aurora Place and Macquarie Apartments (`tools/bake/cities/sydney_aurora_place.py`, 22 December 2026, on
`main`), one of some two dozen Sydney landmarks there. None of the other buildings below is modelled on any local branch.

The RAIA models themselves cannot be used: the
[General Model License](https://3dwarehouse.sketchup.com/tou#license) (section 2) rules out use "in a mapping or geographic
application or service". We make our own, so there is no need of a licence from the Institute, and none
is being asked for (Viveka, 31 December 2026).

## Rules

- The RAIA list gave us names and nothing else. No model is opened, measured, traced or looked at while modelling, so ours stay
  independent of theirs.
- Only measurements are taken, from the sources `DATA_LICENSES.md` already allows: OpenStreetMap, NSW Spatial Services' imagery
  and ground model, openly licensed photographs, published documents. No Google or Apple 3D.
- Each file lists its sources and says which figures are estimates.

## Recent buildings

Recent buildings are modelled on the same footing as old ones. Viveka decided this on 30 December 2026: making models of
buildings without permission is established practice, and a model in the map replaces neither the building nor its architect's
drawings.

## The buildings

"In the data" is what the bake's OpenStreetMap and Overture inputs hold now.

### Old buildings

| Building | Date and designer | In the data | What to model |
|---|---|---|---|
| **Walsh Bay wharves** | 1906–22, H. D. Walsh, Sydney Harbour Trust | Long shed outlines of 224 × 34, 197 × 27, 197 × 26 and 147 × 28 m; 3 storeys tagged; one has a false height of 3.9 m | Double-gabled roofs with clerestories, timber-framed walls in bays (posts at 6.1 m), piles and aprons over the water, brick shore sheds on Hickson Road |
| **Old Government House, Parramatta** | 1799–1818; John Watts, the portico attributed to Francis Greenway | 33 × 16 m outline; height 2.4 m, which is false | Two-storey centre, two single-storey pavilions and their links, roofs with deep eaves, the portico |
| **The Mint, Macquarie Street** | 1811–16, designer unknown; coining factory 1853–55, Ward and Trickett | Front wing 43 × 14 m, 2 storeys; the rear buildings separately | The front wing with its two-tier verandah on three sides, and the stone factory ranges round the court |
| **Woodford Academy** | from about 1830, with wings of 1840, 1860 and about 1900 | 29 × 13 m, 1 storey | Gabled stone ranges, verandah, the later two-storey brick wing |

### Recent buildings

| Building | Date and designer | In the data | Worth modelling? |
|---|---|---|---|
| **Brickpit Ring**, Sydney Olympic Park | 2005, Durbach Block | The ring and its two bridges, as paths | Yes: a ring walkway about 20 m over the pit |
| **St Patrick's Cathedral, Parramatta** | Church of 1936 with an 1880 tower, burnt 1996; new cathedral 2003, Romaldo Giurgola | 39 × 17 m with a false height of 4.1 m; neighbours without names | Tower, spire and old church first |
| **Sydney Hilton** | Rebuilt 2005 | Tower part of 131 m, 43 storeys | Low: the tower is already about right |
| **Cove Apartments** | About 2003 | Outline only | Low: needs a height more than a model |

### Left out

The Art Gallery's Asian galleries (a small part of a building that would need modelling whole), Canopy Apartments, the Art Wall
and Sherman Studio (small, and private homes or offices). The later work at Walsh Bay and the Mint is modelled with
the buildings it belongs to.

## The work

0. **Fix the false heights.** Old Government House (2.4 m) and St Patrick's (4.1 m) carry heights too low for what they are. The
   bake doubts a height only when tagged storeys disagree with it, and these have none, so theirs stand. (The Walsh Bay
   shed's 3.9 m should already be corrected from its 3 storeys.) This helps at once and needs no models.
1. **A base branch.** Start `sydney-landmarks` in its own worktree from `main`, which has the Sydney landmarks and
   `cities/heritage.py`, what the old sandstone ones share. `cities/classical.py` and the latest `cities/painted.py` are still
   only on `melbourne-landmarks`; merge that if it has not landed (`tools/bake/bake.py` conflicts in one small place).
2. **Walsh Bay**: done 30 December 2026 and merged into local `main` (`tools/bake/cities/sydney_walsh_bay.py`), pushed, not in a
   full bake yet. All its heights are estimates.
3. **Old Government House** and **St Patrick's Cathedral**, both in Parramatta: done 31 December 2026 and merged into
   local `main`, pushed, not in a full bake yet. The cathedral of 2003 beside the old church is modelled too. This also mends their false heights.
4. **The Mint**: done 31 December 2026 (`cities/sydney_mint.py`), merged into `main`.
5. **Brickpit Ring**: done 31 December 2026 (`cities/sydney_brickpit_ring.py`) on the branch `brickpit-ring`, with the pit under it at its
   true depth (`PITS` in `cities/sydney.py`). The app has to be released with, or before, a city baked this way: an older one draws the
   sea across the pit.
6. **Woodford Academy**.

Each building gets its own file, `tools/bake/cities/sydney_<name>.py`, listed in `sydney.py`'s `HERITAGE` or `MODERN`, with its note in
`DATA_LICENSES.md`.

**Repeated parts are evenly spaced.** Stair treads, louvres, fence bars and slats are drawn with `Plan.evenly`, or take their heights
from `courses` (both in `tools/bake/cities/plan.py`), never placed one by one: the bake rounds every point to its grid, which leaves
separately placed pieces askew. `tests/test_plan.py` holds the two to it.

**A flight's side is one surface.** Solid steps, whose treads touch, go through `flight` (or `Plan.flight`), which draws the whole flight as one solid with
flat sides, never a block for each step. Faces meant to be flush should not nearly miss: overlap them, or make them one piece.

**An arc is a simple extrusion.** An arch's ring, a curved rail or a hoop is one `band` along its curve, raised with one `Wall.relief`, never a beam
for each piece of the curve. One that does not lie flat on a wall, such as a dome's rib, is a `rail`, whose pieces are mitred to meet. The older
landmarks were redrawn by these rules on 31 December 2026.

**Hand-built models have finer points.** They keep theirs to 1/64 m, where the rest of the city keeps 1/16 (`tools/bake/fine.py`). The app has
to be released before, or with, a city baked this way.

**Done, for each:** solids closed and wound outward, position and top height within the tolerance its sources support, tested as in
`test_melbourne_landmarks.py`; a box bake compared with the one before; then looked at in the app by day and night, near and far.

## What is missing

- **Heights.** Sydney has no LiDAR in the bake, where Melbourne's models had a council survey. Until the ELVIS order
  ([LIDAR_ORDERS.md](LIDAR_ORDERS.md)), heights come from photographs scaled by known widths, with perhaps a metre of doubt.
  Ordering the tiles over these sites first would remove most of it.
- **Published dimensions.** None found yet for any of the old buildings. The state heritage pages were down (503) on 30
  December 2026; retry them, and look for the 1996 Old Government House conservation plan and the 2000 one for Pier 2/3.
- **Photographs.** Not yet gathered. A building with no openly licensed view square to its front waits.
- **Dates.** From Wikipedia except the recent buildings', which are from memory or passing mentions.
