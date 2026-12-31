# Cape Byron Lighthouse

A hand-built model for Byron's bake: `tools/bake/cities/byron_lighthouse.py`, handed to the bake by `MODELS()` in
`tools/bake/cities/byron.py`. Views are from a box bake of 24 December 2026 (`BAKE_BOX=-28.690,153.575,-28.590,153.660`:
a box narrower than about 5 km round the cape lies wholly in the engine's mist at the edge of the map).

## Views

| | |
|---|---|
| ![from the sea](1-from-the-sea.jpg) From the sea, looking west, morning | ![from the car park](2-from-the-car-park.jpg) From the car park side, looking east, afternoon |
| ![the lantern](3-lantern.jpg) The lantern and gallery | ![from above](4-from-above.jpg) From above |
| ![dusk](5-dusk.jpg) Dusk, the lens lit | ![the west front](6-west-front.jpg) The west front and porch |
| ![the turrets](7-turrets.jpg) The turrets and their caps, from the south-west | |

## Photographs and the drawing to compare with

- The 1899 contract drawing (plans, three elevations, section; public domain):
  https://commons.wikimedia.org/wiki/File:Cape_Byron_Light_-_tower_with_annexe_elevation_and_details,_1899.jpg
- The lantern, gallery and cove from below: https://commons.wikimedia.org/wiki/File:Top_of_Cape_Byron_Lighthouse.jpg
- The west front, square on: https://commons.wikimedia.org/wiki/File:Lighthouse_-_Cape_Byron.jpg
- From the north-west, with the blue base course: https://commons.wikimedia.org/wiki/File:Cape_Byron_Lighthouse._-_Flickr_-_Bernard_Spragg.jpg
- From the air: https://commons.wikimedia.org/wiki/File:Aerial_view_of_Cape_Byron_Lighthouse,_Cape_Byron_State_Conservation_Area.jpg
- The turrets' caps and corbels, close to: https://commons.wikimedia.org/wiki/File:Light_house_Byron.jpg
- The roof door's turrets, from the north: https://commons.wikimedia.org/wiki/File:Byron_Bay_Lighthouse_Northern_view.jpg

## Dimensions and where each came from

DRG is the 1899 drawing; "written" is a figure lettered on it, "scaled" is measured off its elevations (13.3 pixels to the
foot of the scan, good to about 0.15 m). HMP is AMSA's Heritage Management Plan 2020 (legislation.gov.au, F2020L01271).

| What | Model | Source |
|---|---|---|
| Place of the tower | 153.63637 E, 28.63856 S | OpenStreetMap's rectangle (the middle of its east side); NSW orthophoto. OSM's own circle is 3 m too far south |
| Bearing of the annexe's long side | 7.7 degrees | OpenStreetMap |
| Floor (the apron) | 98.0 m AHD | NSW 5 m elevation model has 98.7 m; the bake's drawn ground peaks at 97.9 m |
| Annexe, plan | 13.08 by 6.60 m | DRG scaled (42.9 by 21.7 ft); OSM 13.4 by 6.7 m; orthophoto 13.8 by 7.4 m over the cornice |
| Porch | 2.96 m wide, 2.13 m out | DRG scaled; the passage 6 ft 0 in written |
| Tower's centre | 0.17 m inside the east wall's face | DRG scaled |
| Shaft, across | 5.45 m at the foot, 5.14 m under the roll | DRG written: 11 ft 10 1/2 in inside, walls 3 ft 0 in and 2 ft 6 in |
| Base course (blue) | 0.75 m | DRG scaled; colour from photographs |
| Cornice | 4.69 to 5.00 m | DRG scaled |
| Parapet, merlons | 5.61 m, 6.07 m; merlons 0.57 m wide, 1.26 m apart | DRG scaled |
| Turrets | 1.03 m across, corbelled from 2.9 m, caps to 6.4 m | DRG scaled; the caps low and rounded under a slab, from "Light house Byron" (DRG draws pyramids) |
| Roll moulding | 12.8 m | DRG scaled |
| Gallery floor | 14.7 m | DRG scaled (48.2 ft); HMP "13.5 metres from base to balcony" |
| Balustrade | 6.32 m across inside, 0.23 m thick, top at 15.7 m | DRG written (20 ft 9 in, 9 in); top scaled |
| Balustrade's bays | 16, two panels each, 0.34 m square and sunk 0.1 m | counted on "Top of Cape Byron Lighthouse": estimated |
| Paved ground kept clear of trees | 1,500 m2 with 3 m beyond the rail | traced from the NSW orthophoto, to about a metre |
| Cove's lip | 7.0 m across | DRG scaled; orthophoto 6.5 to 7.2 m |
| Lantern | 4.0 m across outside | DRG scaled (13.1 ft); HMP 12 ft inside (its appendix: 13 ft) |
| Glazing | 17.0 to 19.8 m, three tiers, 16 bays | DRG scaled; tiers HMP; bays estimated |
| Catwalk and rail | 0.5 m wide, rail 1 m | photographs: estimated |
| Dome, ventilator | 22.0 m, 22.4 m | DRG scaled; HMP and Lighthouses of Australia "22 m" |
| Vane | to 23.2 m | photographs: estimated |
| Lens | 0.92 m radius | HMP (920 mm focal radius) |
| Focal plane | about 98 + 18.4 = 116.4 m in the model | published 118 m (HMP); the model's floor is 0.7 m under the elevation model's |
| Colours | all | photographs, by eye |

Left out or simplified: block joints, downpipes, the date panel, steps, the catwalk's brackets, the lightning conductor;
the shaft's three widths are one even taper; the panes are left open so the lit lens shows.

## Checks

- A bake of the small box (`BAKE_BOX=-28.650,153.620,-28.628,153.645`) with and without the model and its clear ground, both
  on the merged performance branch: 49 files each, and only these differ: `b/2_0` 4,095 to 13,265 bytes, `m/2_0` 2,256 to
  10,951, `l/0_0` 2,714 to 7,381, `t/2_0` 25,352 to 25,316 (no trees on the paved ground), and `meta.json` (the version).
- `CLEAR` in `tools/bake/bake.py` is opt-in. Sydney, which has none, baked over `BAKE_BOX=-33.875,151.205,-33.855,151.225`
  before and after the change: 83 files, byte for byte the same, version 0703e1064b both times.
- Clicked in the app: "Cape Byron Lighthouse", height 23 m, ground 98 m.
- The bake's Python tests (469 with the lighthouse's four) and `npm test` (739) pass.

## For Viveka to judge, and what is not right yet

- The terrace. The bake draws ground on a 31 m grid, so this hilltop is a pyramid falling about 3 m across the building. The
  apron is drawn level at the floor and its sides run down, so it stands about 4 m proud on the seaward side.
- The trachyte's colour is set darker than the stone (#2b241d) because the app's daylight shows dark paint about 2.5 times
  lighter; it is matched by eye to "Light house Byron" and "Top of Cape Byron Lighthouse" in sun.
- Trees still stand on the grass outside the rail, where the photographs show open grass on the seaward slopes.
- The keepers' cottages are left to OpenStreetMap's outlines.

## To rebake Byron with it

    CITY=byron npm run bake
