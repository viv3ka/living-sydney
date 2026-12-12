# The bake's loose joins across a track or water: the full lists (9 December 2026)

The lists behind "Loose joins across a track or water" in `handoff-network.md`, from the fifth bakes' states with the
car park rule on, as the bake runs: the loose joins `join_loose` laid in `city5` that cross a railway or tram track or
water on the ground. Places are latitude, longitude of the loose end; "the ends" are the line with the loose end and
the line it joins, each as kind (its source: `w` a mapped way, `f` a footpath the bake lays beside a street, `x` a
crossing, `r` a street's edge, `j`, `k`, `c`, `s` the bake's other lines; then the way's OSM id and highway tag).

## Across water: every one

Each with the distance from where it crosses to the nearest bridge or culvert that carries a road or path over water,
or pier, quay or breakwater (`water_crossings`), and whether either end stands inside a water area. Kept within
WATER_NEAR (10 m); refused beyond it (ce0fbe8).

### Sydney: 104 joins, 54 kept, 50 refused

| at | join, m | crosses | bridge, culvert or pier, m | an end in water | the ends | |
|---|---|---|---|---|---|---|
| −33.84953, 151.13146 | 7.6 | stream, water | 0.0 | — | path (w 332205853, footway); path (w 332205847, footway) | kept |
| −33.92972, 151.03475 | 9.2 | drain, water | 0.0 | joined end | shared (w 344168814, cycleway); shared (w 1010453414, cycleway) | kept |
| −33.86379, 151.20077 | 3.5 | water | 0.0 | joined end | steps (w 875408782, steps); path (w 875408776, footway) | kept |
| −33.82968, 150.99977 | 8.2 | drain | 0.0 | — | path (w 890555548, footway); path (w 890555546, footway) | kept |
| −33.81884, 151.00832 | 9.6 | drain | 0.0 | — | path (w 933012005, footway); path (w 933012006, footway) | kept |
| −33.92969, 151.03466 | 9.2 | drain, water | 0.0 | loose end | shared (w 1010453414, cycleway); shared (w 344168814, cycleway) | kept |
| −33.80519, 150.67286 | 4.2 | drain | 0.0 | — | path (w 1038163008, footway); path (w 1038163009, footway) | kept |
| −33.80523, 150.67291 | 4.0 | drain | 0.0 | — | path (w 1038163009, footway); path (w 1038163008, footway) | kept |
| −33.84393, 151.20017 | 5.1 | water | 0.0 | loose end | path (w 1226442723, footway); track (w 1549258951, path, Boatbuilders Walk) | kept |
| −33.81187, 150.99153 | 10.0 | stream | 0.0 | — | path (w 1231870716, footway); path (w 1231870715, footway) | kept |
| −33.85585, 151.27349 | 6.2 | stream | 0.0 | — | path (w 1245951740, footway); path (w 1245951738, footway) | kept |
| −33.84490, 151.28153 | 1.9 | water | 0.0 | loose end | path (w 1245973662, footway); steps (w 1245973660, steps) | kept |
| −33.85358, 151.20812 | 3.7 | water | 0.0 | joined end | steps (w 1252275248, steps); path (w 1252275250, footway) | kept |
| −33.79975, 151.28375 | 3.9 | water | 0.0 | loose end | path (w 1493851159, footway); path (w 153266806, footway, Manly to Spit Bridge Walk) | kept |
| −33.84248, 151.21692 | 2.9 | water | 0.0 | — | path (w 1495790086, footway); street (r 1238527676, service) | kept |
| −33.84236, 151.21681 | 4.0 | water | 0.0 | loose end | path (w 1495790086, footway); path (w 1238527677, footway) | kept |
| −33.87625, 151.20234 | 6.7 | water | 0.0 | — | path (w 1562490901, footway); path (w 1562490900, footway) | kept |
| −33.71598, 150.45258 | 6.6 | stream | 0.1 | — | footpath (f 913388808, residential, Oaklands Road); path (w 952213835, path) | kept |
| −33.92427, 151.03294 | 4.8 | stream | 0.1 | — | crossing (j 23628854, secondary, Macauley Avenue); path (w 1435554762, footway) | kept |
| −34.06985, 150.73122 | 3.9 | drain | 0.1 | — | crossing (j 564845385, residential, Greenberg Street); shared (w 1101711234, cycleway) | kept |
| −33.84989, 151.13188 | 9.5 | stream, water | 0.1 | — | path (w 332205859, footway); path (w 332205850, footway) | kept |
| −33.85265, 151.27866 | 9.8 | stream | 0.1 | — | path (w 1245957325, footway); path (w 1065039790, footway) | kept |
| −33.92400, 151.15553 | 8.9 | water | 0.2 | — | footpath (f 173058092, secondary, Richardsons Crescent); path (w 596125425, footway) | kept |
| −33.78743, 150.69281 | 10.0 | stream | 0.4 | — | path (w 422749270, path); path (w 762122602, path) | kept |
| −33.99141, 151.11721 | 8.1 | drain, water | 0.4 | — | path (w 857981520, footway); path (w 857981519, footway) | kept |
| −33.93823, 151.04437 | 9.5 | stream | 0.9 | — | footpath (f 23318910, secondary, Wiggs Road); path (w 1096863644, footway) | kept |
| −33.87427, 151.12745 | 8.8 | water | 1.2 | loose end | crossing (x 580900438, trunk, Parramatta Road); footpath (w 1182395171, footway) | kept |
| −33.87239, 151.20174 | 8.3 | water | 1.5 | — | path (w 176345592, footway); path (w 176345595, footway) | kept |
| −33.87232, 151.20176 | 8.3 | water | 1.5 | — | path (w 176345595, footway); path (w 176345592, footway) | kept |
| −33.99934, 151.06889 | 4.9 | stream | 1.6 | — | steps (w 1088971337, steps); steps (w 1088971256, steps) | kept |
| −33.72140, 151.07777 | 5.4 | water | 1.7 | joined end | path (w 201525139, path); footpath (f 15090441, residential, Wild Ash Way) | kept |
| −33.73203, 150.90663 | 8.9 | drain | 1.8 | — | path (w 52433713, path); path (w 52433715, path) | kept |
| −33.87407, 151.16954 | 8.8 | water | 2.0 | joined end | footpath (f 172324181, residential, Brenan Street); street (r 172324181, residential, Brenan Street) | kept |
| −33.64321, 150.27747 | 5.1 | stream | 2.0 | — | path (w 958091418, path); footpath (f 856545644, tertiary, Megalong Road) | kept |
| −33.87000, 151.22889 | 3.3 | water | 2.4 | loose end | steps (w 1284590670, steps); path (w 271380038, footway) | kept |
| −33.90581, 151.09115 | 9.9 | drain | 2.6 | — | path (w 558479202, footway); path (w 558479200, footway) | kept |
| −33.84090, 151.17234 | 2.5 | water | 2.6 | loose end | steps (w 1507697372, steps); path (w 568651264, footway) | kept |
| −33.84434, 151.21555 | 5.5 | fence, water | 3.4 | loose end | footpath (f 4331545, residential, Bradly Avenue); path (w 23286830, footway) | kept |
| −33.74203, 151.24739 | 9.6 | stream | 3.8 | — | street (r 176906129, residential, Wearden Road); footpath (f 1363799367, residential, Wearden Road) | kept |
| −33.85323, 151.18836 | 4.6 | water | 4.1 | loose end | footpath (f 22931079, residential, Yeend Street); path (w 586139553, footway) | kept |
| −33.70721, 150.59595 | 9.5 | stream | 4.1 | — | footpath (f 994872446, residential, Sun Valley Road); street (r 25302362, residential, Sun Valley Road) | kept |
| −33.70713, 150.59590 | 9.5 | stream | 4.1 | — | street (r 25302362, residential, Sun Valley Road); footpath (f 994872446, residential, Sun Valley Road) | kept |
| −33.84936, 151.17235 | 8.0 | water | 4.5 | loose end | path (w 1284733088, footway); path (w 569149916, footway) | kept |
| −33.70715, 150.59604 | 9.5 | stream | 4.8 | — | footpath (f 994872446, residential, Sun Valley Road); street (r 25302362, residential, Sun Valley Road) | kept |
| −33.70709, 150.59597 | 9.5 | stream | 4.8 | — | street (r 25302362, residential, Sun Valley Road); footpath (f 994872446, residential, Sun Valley Road) | kept |
| −33.74197, 151.24741 | 9.6 | stream | 4.8 | — | street (r 176906129, residential, Wearden Road); footpath (f 1363799367, residential, Wearden Road) | kept |
| −33.68602, 150.90454 | 8.8 | drain | 4.8 | — | path (w 1019951766, footway); footpath (w 1019672592, footway) | kept |
| −33.84414, 151.20021 | 9.9 | water | 5.4 | — | path (w 1486282384, footway); path (w 1226442717, path) | kept |
| −33.98711, 151.24463 | 9.9 | drain | 5.9 | — | track (w 1469316645, track); path (w 1469316649, path) | kept |
| −33.72798, 150.41345 | 8.1 | stream | 6.0 | — | path (w 194251834, path); steps (w 1342040436, steps) | kept |
| −33.83570, 151.16062 | 5.0 | water | 6.2 | loose end | footpath (f 173058454, residential, Alexandra Street); path (w 562637723, footway) | kept |
| −33.83574, 151.16061 | 5.3 | water | 6.6 | joined end | path (w 562637723, footway); footpath (f 173058454, residential, Alexandra Street) | kept |
| −34.05438, 150.68933 | 7.9 | stream | 8.2 | — | track (w 45760287, track); track (w 45760292, track) | kept |
| −34.06993, 150.73119 | 6.2 | drain | 9.4 | — | crossing (x 564845385, residential, Greenberg Street); shared (w 1011968861, cycleway) | kept |
| −34.04986, 151.09255 | 7.6 | water | 12.2 | loose end | steps (w 1356721228, steps); steps (w 245281047, steps) | refused |
| −33.84244, 151.22141 | 8.3 | water | 12.4 | loose end | path (w 1514949292, footway); path (w 1514949289, footway) | refused |
| −34.04975, 151.09252 | 7.0 | water | 13.6 | loose end | steps (w 1356721227, steps); steps (w 245281047, steps) | refused |
| −33.85566, 151.19086 | 7.1 | water | 15.8 | loose end | steps (w 1496100397, steps); path (w 1105198884, footway) | refused |
| −33.85344, 151.18447 | 3.3 | water | 16.9 | loose end | steps (w 1496130507, steps); shared (w 325098926, path) | refused |
| −34.07583, 150.80347 | 7.6 | stream, water | 20.5 | — | path (w 38099898, footway); path (w 38418249, footway) | refused |
| −34.07582, 150.80337 | 9.3 | stream, water | 22.0 | — | path (w 38418249, footway); path (w 38099898, footway) | refused |
| −33.85373, 151.18476 | 5.7 | water | 23.2 | loose end | steps (w 1496130505, steps); shared (w 325098927, path) | refused |
| −33.80567, 151.24674 | 9.4 | water | 28.6 | loose end | steps (w 1557471664, steps); footpath (w 246595713, footway) | refused |
| −34.02874, 151.04183 | 9.3 | water | 29.2 | loose end | steps (w 1553628299, steps); path (w 255316920, footway) | refused |
| −33.86527, 151.19175 | 9.2 | water | 31.3 | loose end | steps (w 1495753349, steps); shared (w 1042083407, cycleway) | refused |
| −33.86252, 151.19548 | 7.6 | water | 31.5 | loose end | steps (w 1270364016, steps); shared (w 173164628, cycleway, Pyrmont Park harbour walkway) | refused |
| −33.91420, 150.84107 | 5.7 | stream | 31.7 | — | crossing (x 555225072, residential, Merlin Terrace); footpath (f 245484531, residential, Hugh Terrace) | refused |
| −33.92808, 151.03480 | 8.3 | drain, water | 39.8 | — | shared (w 48848673, cycleway); shared (w 1010453412, cycleway) | refused |
| −33.92804, 151.03487 | 8.3 | drain, water | 39.8 | — | shared (w 1010453412, cycleway); shared (w 48848673, cycleway) | refused |
| −33.87011, 151.22975 | 2.5 | water | 46.8 | loose end | steps (w 1230947877, steps); path (w 271380039, footway) | refused |
| −33.71710, 150.45057 | 7.8 | stream | 50.9 | — | footpath (f 203083117, residential, Park Road); path (w 952213835, path) | refused |
| −33.81875, 151.19665 | 6.2 | drain | 54.3 | — | crossing (x 24042533, residential, Mitchell Street); footpath (f 10844134, residential, Waters Road) | refused |
| −33.85327, 151.08228 | 5.8 | water | 65.6 | loose end | path (w 1295098022, footway); shared (w 230320251, cycleway, Powells Creek shared path) | refused |
| −33.86256, 151.19591 | 8.8 | water | 71.5 | loose end | steps (w 1270364017, steps); shared (w 173164628, cycleway, Pyrmont Park harbour walkway) | refused |
| −33.90159, 151.23446 | 5.0 | water | 75.9 | loose end | steps (w 1434969896, steps); steps (w 1434969901, steps) | refused |
| −33.85428, 151.19333 | 5.1 | water | 84.5 | loose end | steps (w 1496100380, steps); shared (w 600391174, path) | refused |
| −33.85428, 151.19344 | 10.0 | water | 85.9 | joined end | shared (w 600391174, path); steps (w 1496100380, steps) | refused |
| −33.60045, 151.12479 | 7.1 | water | 103.7 | loose end | footpath (f 176111919, primary, Berowra Waters Road); path (s n30832152) | refused |
| −33.60051, 151.12477 | 7.1 | water | 103.7 | joined end | path (s n30832152); footpath (f 176111919, primary, Berowra Waters Road) | refused |
| −33.72085, 151.09750 | 6.7 | drain | 106.7 | — | footpath (f 264270912, residential, Denman Parade); shared (w 206043747, path) | refused |
| −33.87159, 151.25639 | 2.7 | water | 114.1 | loose end | steps (w 813587096, steps); footpath (w 102757067, footway) | refused |
| −34.03038, 150.77916 | 9.5 | stream | 116.1 | — | path (w 1349205923, path); footpath (f 600033215, residential, Minnamurra Drive) | refused |
| −33.86279, 151.19312 | 5.6 | water | 118.1 | loose end | steps (w 1295234587, steps); shared (w 4334056, cycleway) | refused |
| −33.95722, 151.02218 | 5.3 | water | 124.0 | loose end | footpath (f 24330038, residential, Centaur Street); shared (w 45257219, cycleway, Little Salt Pan Creek Shared Path) | refused |
| −33.70898, 150.93026 | 7.3 | stream | 127.5 | — | track (w 1359807758, path); track (w 1359807759, path) | refused |
| −33.70903, 150.93030 | 7.3 | stream | 127.5 | — | track (w 1359807759, path); track (w 1359807758, path) | refused |
| −33.87234, 151.25991 | 2.8 | water | 131.3 | loose end | steps (w 813587092, steps); footpath (w 102757067, footway) | refused |
| −33.86296, 151.19275 | 5.8 | water | 140.3 | loose end | steps (w 1295234586, steps); shared (w 4334056, cycleway) | refused |
| −33.66180, 151.15891 | 2.3 | water | 151.9 | loose end | steps (w 770612215, steps); path (w 171527239, footway) | refused |
| −33.84377, 151.21400 | 9.2 | drain, fence, water | 160.7 | — | track (w 1533222491, track); footpath (f 4331545, residential, Bradly Avenue) | refused |
| −33.66278, 151.15790 | 3.5 | water | 161.5 | — | path (w 525077839, footway); path (w 171527239, footway) | refused |
| −33.87207, 151.25812 | 2.5 | water | 263.2 | loose end | steps (w 813587094, steps); footpath (w 102757067, footway) | refused |
| −33.96222, 150.96817 | 7.3 | stream | 312.1 | — | path (w 1339445599, path); path (w 1339445603, path) | refused |
| −33.96226, 150.96810 | 7.3 | stream | 312.1 | — | path (w 1339445603, path); path (w 1339445599, path) | refused |
| −33.85127, 151.14568 | 7.9 | water | 349.8 | loose end | steps (w 1498418837, steps); path (w 182089382, footway) | refused |
| −34.03160, 151.03729 | 7.9 | ditch | 406.3 | — | footpath (f 175352692, residential, The Crescent); crossing (x 175352693, residential, The Crescent) | refused |
| −34.03155, 151.03721 | 7.7 | ditch | 407.1 | — | footpath (f 175352693, residential, The Crescent); crossing (x 175352692, residential, The Crescent) | refused |
| −33.75854, 151.29433 | 5.9 | drain | 509.4 | — | footpath (f 12541069, residential, Cassia Street); path (w 758453262, path) | refused |
| −33.87071, 151.01478 | 7.6 | water | 793.7 | — | path (w 979448176, path); path (w 979448177, path) | refused |
| −33.87066, 151.01485 | 7.6 | water | 793.7 | — | path (w 979448177, path); path (w 979448176, path) | refused |
| −33.60302, 151.31754 | 6.6 | water | 815.1 | loose end, joined end | footpath (f 243540535, service); footpath (f 243540535, service) | refused |
| −33.60305, 151.31760 | 6.6 | water | 815.1 | loose end, joined end | footpath (f 243540535, service); footpath (f 243540535, service) | refused |
| −34.06956, 151.11116 | 4.7 | water | 1173.8 | loose end | steps (w 1364220564, steps); steps (w 298272819, steps) | refused |
| −33.63096, 150.33439 | 4.9 | stream | 1816.8 | — | track (w 271443821, path, Blue Gum Forest Track); track (w 54780355, path, Rodriguez Pass Walking Track) | refused |

### Melbourne: 42 joins, 34 kept, 8 refused

| at | join, m | crosses | bridge, culvert or pier, m | an end in water | the ends | |
|---|---|---|---|---|---|---|
| −37.79740, 145.14277 | 8.0 | stream | 0.0 | — | track (w 337974208, track); track (w 792425545, track) | kept |
| −37.79733, 145.14282 | 8.0 | stream | 0.0 | — | track (w 792425545, track); track (w 337974208, track) | kept |
| −37.59819, 145.14100 | 8.1 | water | 0.0 | — | path (w 1116164580, path); path (w 1116164579, path) | kept |
| −38.13254, 145.15322 | 5.9 | stream | 0.0 | — | path (w 1433211407, path); path (w 1548010322, path) | kept |
| −38.13442, 145.15445 | 5.3 | stream | 0.0 | — | path (w 1548010316, path); path (w 837262592, path) | kept |
| −38.13209, 145.14976 | 5.8 | stream | 0.0 | — | path (w 1548010318, path); path (w 1432225802, path) | kept |
| −38.13257, 145.15314 | 5.1 | stream | 0.0 | — | path (w 1548010322, path); path (w 1433211407, path) | kept |
| −38.13355, 145.16051 | 6.1 | stream | 0.0 | — | path (w 1548010325, path); path (w 837271829, path) | kept |
| −37.89216, 144.66169 | 2.2 | water | 0.8 | loose end | crossing (x 1587360208, secondary, Tarneit Road); shared (w 128237757, cycleway) | kept |
| −37.82314, 144.95689 | 6.1 | water | 1.2 | loose end | path (w 1106851802, footway); path (w 991043344, footway) | kept |
| −37.82296, 144.95720 | 8.6 | water | 1.2 | loose end | path (w 1106851803, footway); steps (w 991043348, steps) | kept |
| −37.81983, 144.96606 | 7.3 | water | 1.9 | loose end | path (w 991682085, footway); path (w 24590317, footway) | kept |
| −37.81967, 144.96717 | 8.9 | fence, water | 2.1 | loose end | path (s n6176046760); path (w 1463878160, footway) | kept |
| −37.81993, 144.96542 | 5.4 | water | 2.4 | loose end | path (w 991682084, footway); path (w 1019071578, footway) | kept |
| −37.57609, 144.68838 | 4.7 | stream | 3.2 | — | crossing (x 172473271, primary, Gap Road); footpath (f 786562119, primary, Gap Road) | kept |
| −37.81980, 144.96270 | 9.0 | water | 4.0 | loose end | steps (w 1333030883, steps); path (w 972303148, footway) | kept |
| −37.87818, 145.37365 | 4.5 | stream | 4.1 | — | footpath (f 1155941532, secondary, Perrins Creek Road); street (r 732627803, secondary, Perrins Creek Road) | kept |
| −37.87822, 145.37365 | 4.5 | stream | 4.1 | — | street (r 732627803, secondary, Perrins Creek Road); footpath (f 1155941532, secondary, Perrins Creek Road) | kept |
| −37.78253, 145.40976 | 3.5 | stream | 4.5 | — | footpath (f 150009852, primary, Clegg Road); footpath (f 395042907, primary, Clegg Road) | kept |
| −37.78253, 145.40972 | 3.5 | stream | 4.5 | — | footpath (f 395042907, primary, Clegg Road); footpath (f 150009852, primary, Clegg Road) | kept |
| −37.87818, 145.37377 | 9.0 | stream | 4.5 | — | footpath (f 1155941532, secondary, Perrins Creek Road); street (r 732627803, secondary, Perrins Creek Road) | kept |
| −37.87825, 145.37372 | 9.0 | stream | 4.5 | — | street (r 732627803, secondary, Perrins Creek Road); footpath (f 1155941532, secondary, Perrins Creek Road) | kept |
| −37.78263, 145.40975 | 3.2 | stream | 4.6 | — | footpath (f 150009852, primary, Clegg Road); footpath (f 395042907, primary, Clegg Road) | kept |
| −37.78263, 145.40971 | 3.2 | stream | 4.6 | — | footpath (f 395042907, primary, Clegg Road); footpath (f 150009852, primary, Clegg Road) | kept |
| −37.81994, 144.96189 | 6.4 | water | 4.8 | loose end | steps (w 972303146, steps); street (r 789941181, service, Banana Alley) | kept |
| −37.69907, 145.36439 | 1.8 | stream | 5.1 | — | footpath (f 758630236, secondary, Macintyre Lane); footpath (f 395163353, secondary, Macintyre Lane) | kept |
| −37.69906, 145.36437 | 1.8 | stream | 5.1 | — | footpath (f 395163353, secondary, Macintyre Lane); footpath (f 758630236, secondary, Macintyre Lane) | kept |
| −37.69898, 145.36441 | 1.9 | stream | 5.1 | — | footpath (f 758630236, secondary, Macintyre Lane); footpath (f 395163353, secondary, Macintyre Lane) | kept |
| −37.69897, 145.36439 | 1.9 | stream | 5.1 | — | footpath (f 395163353, secondary, Macintyre Lane); footpath (f 758630236, secondary, Macintyre Lane) | kept |
| −37.82302, 145.17335 | 8.7 | stream | 5.1 | — | crossing (x 30679785, residential, Sugargum Court); footpath (f 46819175, residential, Sugargum Court) | kept |
| −37.60792, 145.27014 | 8.3 | stream | 5.3 | — | footpath (f 38283717, residential, Proctor Street); footpath (f 271924486, residential, Proctor Street) | kept |
| −37.99637, 144.62471 | 8.9 | ditch | 5.3 | — | footpath (f 514091114, unclassified, Two Hundred and Eighty South Road); footpath (f 743245360, unclassified, Two Hundred and Eighty South Road) | kept |
| −37.64146, 145.06876 | 8.2 | stream | 5.3 | loose end, joined end | shared (w 1527452951, cycleway); path (w 1527452952, footway) | kept |
| −37.64153, 145.06880 | 8.2 | stream | 5.3 | loose end, joined end | path (w 1527452952, footway); shared (w 1527452951, cycleway) | kept |
| −37.63827, 145.03445 | 4.6 | ditch | 30.7 | — | footpath (f 68002697, secondary, Findon Road); footpath (f 1160679632, secondary, Findon Road) | refused |
| −37.71208, 144.92932 | 8.5 | water | 35.8 | — | path (w 835369695, path); path (w 835369696, path) | refused |
| −37.71206, 144.92941 | 8.5 | water | 35.8 | — | path (w 835369696, path); path (w 835369695, path) | refused |
| −38.07216, 145.13803 | 4.5 | water | 48.2 | joined end | path (w 1025057246, footway); footpath (f 48162929, living_street) | refused |
| −37.76626, 145.35680 | 3.5 | water | 61.0 | loose end | track (w 322660764, track); path (w 1348432958, footway) | refused |
| −37.81322, 145.01531 | 8.8 | water | 113.2 | loose end | steps (w 907682138, steps); steps (w 1526672033, steps) | refused |
| −37.82522, 144.97596 | 6.4 | water | 226.7 | — | path (w 984998688, footway); path (w 972298703, footway) | refused |
| −37.82524, 144.97601 | 6.3 | water | 228.0 | — | path (w 984998687, footway); path (w 972298703, footway) | refused |

## Across a track: a dozen of each kind, at random

Sorted as asked: tram and light rail in a street are left; across heavy rail, metro or light rail in its own corridor, a
join is "a mapped crossing within 5 m" where a `railway=crossing` or `level_crossing` node, or a mapped way on the ground
that crosses the same track, lies within 5 m of where it crosses ("near", m); else "an end on a structure" where either
end's line is on a bridge or deck, or its way has a `layer` or `level` other than 0, or either end stands inside a
`building=train_station` outline; else "the rest".

### Sydney: a mapped crossing within 5 m (13)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −33.89794, 151.17956 | 4.2 | rail | 0.0 | layer -1, level -1, station building | path (w 423945696, footway); path (w 506473297, footway) |
| −33.95444, 150.80803 | 3.1 | rail | 3.4 | level -1 | path (w 985386702, footway); path (w 983102402, footway) |
| −33.87948, 151.14731 | 9.6 | light_rail | 2.8 | — | path (w 597933630, footway); path (s n2746819433) |
| −33.80994, 151.00501 | 4.4 | light_rail | 2.8 | — | street (r 1107013057, service); footpath (c 1107013058, unclassified, Market Street) |
| −33.88443, 151.20624 | 2.2 | rail | 4.2 | layer -2, level -2, level 1 | path (w 1541145897, footway); path (w 1247517871, footway) |
| −33.90480, 151.22774 | 1.0 | light_rail | 1.1 | — | crossing (j 302595361, primary, Alison Road); crossing (w 923226844, footway) |
| −33.95447, 150.80802 | 3.1 | rail | 3.3 | level -1 | path (w 983102402, footway); path (w 985386702, footway) |
| −33.87957, 151.14723 | 5.5 | light_rail | 3.5 | — | path (s n2746819433); path (w 597933629, footway) |
| −33.89344, 151.14378 | 3.0 | light_rail | 3.7 | — | path (s w1458695291); path (s w1458695292) |
| −33.88466, 151.20592 | 5.2 | rail | 0.2 | layer -2, level -1;-2, level -2 | path (w 1247517885, footway); steps (w 1247517878, steps) |
| −33.91718, 151.08832 | 7.7 | subway | 0.0 | — | path (w 1377960039, footway); path (w 236398200, footway) |
| −33.76961, 150.82006 | 6.6 | rail | 3.3 | level 0;1, station building | path (w 1007905981, footway); steps (w 1007905982, steps) |

### Sydney: an end on a structure (187)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −33.90738, 151.18086 | 5.6 | rail | 1046.4 | level -1 | path (w 1206769700, footway); shared (w 1243133578, footway) |
| −33.76953, 150.81995 | 6.8 | rail | 7.1 | layer -1 | path (w 1007530436, footway); path (w 1007530434, footway) |
| −33.83681, 150.99233 | 5.1 | rail | 2172.4 | level 1 | path (s n1886255310); path (w 995149920, footway) |
| −33.77256, 151.08196 | 3.5 | rail | 5990.2 | station building | path (w 1133747111, footway); path (w 657137426, footway) |
| −33.87719, 151.10413 | 7.4 | rail | 2394.7 | layer 1, level 1 | path (w 669623071, footway); path (w 669623072, footway) |
| −34.01590, 151.06465 | 6.5 | rail | 2680.3 | level -1 | path (w 1066292727, footway); path (s n6620600145) |
| −33.83159, 151.01018 | 8.7 | rail | 561.0 | bridge, layer 1 | footpath (f 904363659, residential); footpath (f 904363659, residential) |
| −33.87725, 151.18729 | 10.0 | light_rail | 9.9 | level 1 | path (w 1546889156, footway); path (w 597936088, footway) |
| −33.89218, 151.19805 | 6.9 | rail | 204.7 | level -1 | path (w 1205125078, footway); path (w 1205125077, footway) |
| −34.07198, 150.79707 | 6.5 | rail | 1257.1 | station building | path (w 669605024, footway); path (w 669605025, footway) |
| −33.76834, 150.90724 | 7.2 | rail | 168.8 | layer 1, level 1 | path (w 1002500827, footway); path (w 989067713, footway) |
| −33.95443, 150.80779 | 9.0 | rail | 25.3 | level -1 | path (w 983102395, footway); path (w 983102394, footway) |

### Sydney: the rest (185)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −33.87216, 151.09532 | 9.5 | rail | 3134.8 | — | path (w 415720597, footway); footpath (w 679682645, footway) |
| −33.89879, 151.14015 | 5.4 | light_rail | 21.3 | — | path (s n5692088709); path (w 538376290, footway) |
| −33.96288, 151.13254 | 7.4 | rail | 5002.2 | — | path (w 1061275705, footway); path (w 1061275719, footway) |
| −33.89498, 150.93892 | 8.6 | rail | 3629.7 | — | path (w 669608842, footway); path (w 997644820, footway) |
| −33.92478, 150.92739 | 7.6 | rail | 162.4 | — | path (w 653003625, footway); path (w 653003626, footway) |
| −33.80130, 150.95614 | 7.1 | rail | 3180.1 | — | path (w 996545240, footway); path (w 669622263, footway) |
| −33.60864, 150.78793 | 5.3 | rail | 19.9 | — | path (w 1005981827, footway); path (s n1886255291) |
| −33.83593, 151.01712 | 6.7 | rail | 193.9 | — | path (w 656134249, footway); path (w 656134248, footway) |
| −33.95213, 151.13676 | 7.6 | rail | 4424.6 | — | path (w 656220761, footway); path (w 656220762, footway) |
| −33.97115, 151.08101 | 8.5 | rail | 309.3 | — | path (w 1067464875, footway); path (w 788234194, footway) |
| −33.88771, 151.12550 | 7.5 | rail | 22.5 | — | path (w 669623838, footway); path (w 669623837, footway) |
| −33.79440, 151.04114 | 9.0 | light_rail | 33.2 | — | path (s n60024116); shared (w 316895303, cycleway, Parramatta Light Rail Trail) |

### Sydney: light rail in a street (63)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −33.92484, 151.22860 | 6.8 | light_rail | — | — | crossing (x 702196070, primary, Anzac Parade); path (w 822366752, footway) |
| −33.80332, 151.00568 | 4.9 | light_rail | — | — | crossing (j 1107013051, residential, Church Street); crossing (j 581006937, residential, Church Street) |
| −33.87986, 151.20602 | 8.2 | light_rail | — | — | footpath (w 1117152862, footway); footpath (w 1117115808, footway, Hay Street) |
| −33.86360, 151.20750 | 8.7 | light_rail | — | — | mall (w 83074980, pedestrian, George Street); footpath (f 702243205, secondary, Grosvenor Street) |
| −33.88808, 151.21180 | 5.6 | light_rail | — | — | path (s w740047982); footpath (w 687896439, footway, Devonshire Street) |
| −33.86226, 151.20774 | 3.5 | light_rail | — | — | crossing (x 3997119, residential, Essex Street); mall (w 83074980, pedestrian, George Street) |
| −33.92541, 151.22943 | 7.0 | light_rail | — | — | footpath (f 702196070, primary, Anzac Parade); path (w 1226131014, footway) |
| −33.87944, 151.20380 | 7.0 | light_rail | — | — | crossing (x 815806505, unclassified, Hay Street); footpath (w 356907802, footway) |
| −33.81676, 151.01057 | 7.6 | light_rail | — | layer -1 | footpath (f 3816229, unclassified, Macquarie Street); footpath (w 1327162037, footway, Macquarie Street) |
| −33.92529, 151.22977 | 6.3 | light_rail | — | — | crossing (x 787341863, primary, Anzac Parade); path (w 822366748, footway) |
| −33.80747, 150.98768 | 8.6 | light_rail | — | — | path (s w1238600925); footpath (f 48749599, residential, Hawkesbury Road) |
| −33.87721, 151.18745 | 7.9 | light_rail | — | — | path (s w1234780895); footpath (f 269727555, residential, Lower Avon Street) |

### Melbourne: a mapped crossing within 5 m (10)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −37.84511, 144.88361 | 7.0 | rail | 4.9 | — | path (w 1358966827, footway); path (w 1358966826, footway) |
| −37.88288, 145.29576 | 4.2 | rail | 3.4 | — | crossing (x 203450249, secondary, Alpine Street); crossing (x 10841180, secondary, Alpine Street) |
| −37.84509, 144.88353 | 7.0 | rail | 4.9 | — | path (w 1358966826, footway); path (w 1358966827, footway) |
| −37.70451, 144.91735 | 2.6 | rail | 4.5 | layer -1, level -1, station building | path (w 1436332011, footway); path (w 1436332003, footway) |
| −37.84718, 144.88172 | 4.6 | rail | 4.5 | — | path (w 1358962418, footway); path (w 1358962427, footway) |
| −37.71890, 144.96100 | 2.0 | rail | 1.7 | — | crossing (x 68312961, secondary, Boundary Road); footpath (c 179391106, secondary, Boundary Road) |
| −37.70450, 144.91742 | 4.2 | rail | 4.4 | layer -1, level -1, station building | path (w 1436332012, footway); path (w 1436332003, footway) |
| −37.84764, 144.87981 | 4.4 | rail | 2.1 | — | path (w 1358962430, footway); path (w 1358962429, footway) |
| −37.66642, 145.01725 | 7.7 | rail | 2.2 | — | footpath (f 228097234, tertiary, Paschke Crescent); crossing (x 35684380, tertiary, Paschke Crescent) |
| −37.92095, 145.40558 | 9.0 | fence, narrow_gauge | 0.5 | — | path (w 47805520, footway); path (w 196852195, path) |

### Melbourne: an end on a structure (109)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −38.06557, 145.12017 | 8.2 | rail | 621.7 | level -1 | path (w 1382712176, footway); path (w 1382712175, footway) |
| −37.75917, 144.81061 | 7.4 | rail | 868.6 | level 0;-1 | path (w 1436848433, footway); path (w 1436848437, footway) |
| −37.80607, 144.94005 | 7.2 | rail | 40.7 | bridge, layer 1 | footpath (f 13859277, primary, Dynon Road); footpath (f 13859277, primary, Dynon Road) |
| −37.82199, 145.10211 | 8.4 | rail, retaining_wall | 34.2 | layer -1, level -1 | path (w 1463607310, footway); shared (w 1228254831, cycleway) |
| −37.88971, 145.04227 | 4.4 | rail | 5.2 | layer -1, level -1, station building | path (w 1463555484, footway); path (w 1463555469, footway) |
| −37.81861, 144.96626 | 6.7 | rail | 406.2 | layer -1, level -1 | path (w 1159871380, footway); path (w 1159871377, footway) |
| −37.86937, 144.99359 | 7.8 | rail | 814.6 | layer 1, level 1 | path (w 1423785824, footway); path (w 1423785826, footway) |
| −37.76590, 144.91929 | 4.9 | rail | 72.7 | layer -1 | path (w 1418658850, footway); path (s n1874241161) |
| −37.81851, 144.96570 | 6.8 | rail | 454.3 | layer -1, level -1 | path (w 1159871382, footway); path (w 1388936527, footway) |
| −38.03658, 145.10767 | 8.2 | rail | 254.0 | level -1 | path (w 1409979249, footway); path (w 1409979250, footway) |
| −37.81658, 144.98441 | 7.3 | rail | 731.3 | layer -1, level -1 | path (w 1315004588, footway); path (w 1315004589, footway) |
| −37.73068, 144.92812 | 8.3 | rail | 24.0 | layer -1 | path (w 270344804, footway); path (w 1467499856, footway) |

### Melbourne: the rest (164)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −37.85931, 145.05830 | 8.0 | fence, rail | 73.2 | — | path (w 1494848891, footway); footpath (w 1115084758, footway) |
| −37.82754, 145.00760 | 5.9 | rail | 817.4 | — | path (w 1388697741, footway, Platform 3); path (w 1384248968, footway, Platform 2) |
| −37.76888, 145.04545 | 7.2 | rail | 174.9 | — | path (s n30226371); path (w 1132432587, footway) |
| −37.77839, 145.03117 | 7.3 | rail | 133.7 | — | path (w 1425803228, footway); path (s n1874062750) |
| −37.68028, 145.01427 | 8.4 | rail | 192.4 | — | path (w 1311663709, footway); path (w 1333654884, footway) |
| −37.83151, 145.06961 | 7.0 | rail | 134.3 | — | path (w 1432432642, footway); path (w 1432432643, footway) |
| −37.86652, 144.82336 | 7.1 | fence, rail | 14.8 | — | crossing (j 198240093, residential, Railway Street South); crossing (j 504654013, residential, Railway Street North) |
| −37.85159, 145.08048 | 7.9 | rail | 72.1 | — | path (w 1428929403, footway); path (s n29764104) |
| −37.84416, 145.07557 | 8.9 | rail | 73.8 | — | path (w 1502370947, footway); footpath (f 634643187, residential, Georgina Parade) |
| −37.80150, 144.90200 | 8.8 | rail | 1142.9 | — | path (w 1392028873, footway); path (w 636860684, footway) |
| −37.88159, 145.29520 | 4.4 | rail | 64.0 | — | path (w 1482733878, footway); path (s n1763919351) |
| −37.72839, 145.00278 | 8.9 | rail | 73.4 | — | path (s n7884459955); path (w 220485251, footway) |

### Melbourne: tram (578)

| at | join, m | crosses | near, m | structure | the ends |
|---|---|---|---|---|---|
| −37.81800, 144.96488 | 8.4 | tram | — | — | path (w 218675575, footway); mall (w 208793252, pedestrian, Elizabeth Street) |
| −37.81955, 145.00843 | 5.8 | tram | — | — | crossing (j 132600520, primary, Bridge Road); crossing (j 579318237, primary, Bridge Road) |
| −37.81143, 145.01023 | 9.9 | tram | — | — | path (s w214689133); path (s w214689604) |
| −37.81823, 144.97598 | 6.3 | tram | — | — | path (s n252588293); path (s w413591737) |
| −37.81779, 144.94621 | 7.7 | tram | — | — | path (s n3947038095); path (w 97790703, footway) |
| −37.81861, 144.96795 | 5.9 | tram | — | — | crossing (j 46829235, secondary, Swanston Street); path (w 71076610, footway) |
| −37.83082, 144.96527 | 7.1 | tram | — | — | footpath (f 217272589, tertiary, Sturt Street); crossing (w 979797339, footway) |
| −37.76537, 144.99216 | 5.9 | tram | — | — | crossing (j 794423098, trunk, St Georges Road); path (w 374511403, footway) |
| −37.73510, 144.88939 | 8.6 | tram | — | — | path (s w211816744); path (s w211816745) |
| −37.81258, 144.95677 | 5.9 | tram | — | — | path (w 931253075, footway); path (w 931253076, footway) |
| −37.81074, 145.06317 | 8.4 | tram | — | — | crossing (j 27749426, residential, Campbell Road); footpath (c 27749426, residential, Campbell Road) |
| −37.86384, 145.02192 | 7.4 | tram | — | — | path (s n3991484621); path (s n2272409765) |

## "An end on a structure" by a level alone: a dozen in each city

The structures where no end's line is on a bridge or in a tunnel, no end's way has a `layer` other than the track's,
and neither end stands in a station building's outline: only a `level` makes them structures. A level is counted
within a building, so a platform in a cutting is `level=-1` at the track's height. The orchestrator's false join at
−33.92279, 151.06795 is one of these. "Along" gives the angle in degrees between each end's way and the track where
they meet the join (`-` where the end is the bake's own line).

### Sydney (92)

| at | join, m | crosses | levels and layers | ends' ways against the track | the ends |
|---|---|---|---|---|---|
| −33.91033, 151.13234 | 8.0 | subway | level -1 | across the track | path (w 1063813042, footway); path (w 1063813043, footway) |
| −33.81587, 151.09006 | 5.5 | rail | level 1 | across the track | path (w 669627339, footway); path (s n6544860724) |
| −33.83681, 150.99233 | 5.1 | rail | level 1 | across the track | path (s n1886255310); path (w 995149920, footway) |
| −33.90494, 151.13893 | 9.8 | light_rail | level -1 | both along the track | path (w 1109143174, footway); path (w 287232396, footway) |
| −33.98479, 150.87890 | 8.5 | rail | level 1 | across the track | path (s n1886265363); path (w 650900398, footway) |
| −33.95435, 150.80781 | 9.0 | rail | level -1 | across the track | path (w 983102394, footway); path (w 983102395, footway) |
| −33.83779, 151.19751 | 7.2 | rail | layer -1, level -1 | across the track | path (w 656625616, footway); path (w 656625615, footway) |
| −33.94511, 151.14068 | 7.0 | rail | layer 1, level 1 | across the track | path (w 992973736, footway); path (w 992973734, footway) |
| −33.83197, 151.19171 | 7.7 | rail | level -1 | across the track | path (w 304966871, footway); path (w 445875225, footway) |
| −33.94502, 151.14044 | 7.0 | rail | layer 1, level 1 | across the track | path (w 992973735, footway); path (w 992973734, footway) |
| −33.91030, 151.13227 | 8.0 | subway | level -1 | across the track | path (w 1063813043, footway); path (w 1063813042, footway) |
| −33.89175, 151.19843 | 8.8 | rail | level -1 | across the track | path (w 944470624, footway); path (w 372817204, footway) |

### Melbourne (45)

| at | join, m | crosses | levels and layers | ends' ways against the track | the ends |
|---|---|---|---|---|---|
| −37.82193, 145.10205 | 7.9 | rail | layer -1, level -1 | across the track | path (w 1463607311, footway); path (w 1463607309, footway) |
| −37.80671, 144.94150 | 6.7 | rail | layer -1, level -1 | across the track | path (w 1423772035, footway); path (w 1423772036, footway) |
| −37.90426, 145.03948 | 8.2 | rail | layer -1, level -1 | across the track | path (s n10038597433); path (w 1472565067, footway) |
| −37.82288, 145.10054 | 7.5 | rail | layer -1, level -1 | across the track | path (w 1463607339, footway); path (w 1463607341, footway) |
| −37.91715, 145.03714 | 7.0 | rail | layer -1, level -1 | across the track | path (w 1435815507, footway); path (w 1431075976, footway) |
| −37.82658, 145.05845 | 6.2 | rail | layer -1, level -1 | across the track | path (w 1386008551, footway, Platform 2); path (w 1386008549, footway, Platform 3) |
| −37.70467, 144.91748 | 6.8 | rail | layer -1, level -1 | across the track | path (w 1436332010, footway); path (w 1436332009, footway) |
| −37.80743, 144.94226 | 7.0 | rail | layer -1, level -1 | across the track | path (w 55951764, footway); path (w 55951835, footway) |
| −37.70468, 144.91740 | 6.8 | rail | layer -1, level -1 | across the track | path (w 1436332009, footway); path (w 1436332010, footway) |
| −37.94946, 145.15364 | 5.0 | rail | level 0;-1 | both along the track | path (s w910464860); path (w 1412097336, footway) |
| −37.78817, 144.93927 | 6.1 | rail | layer 1, level 1 | across the track | path (s w448787960); shared (w 1492971876, footway) |
| −37.82188, 145.10199 | 7.9 | rail | layer -1, level -1 | across the track | path (w 1463607309, footway); path (w 1463607311, footway) |
