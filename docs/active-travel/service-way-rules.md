# Two rules for service ways: the full tables (9 December 2026, second round)

The measurements behind "9 December 2026: rule 1 judged end to end" in `handoff-network.md`. Rule 1 (no walking on a
service way's edge where a mapped path runs beside it, f1d66da and 835f015) is measured against the fourth bakes'
`city4/p`, and rule 2 (a car park's drive, 2b41c4d, with b0939bf's join) is measured on top of rule 1. The network step
ran in scratch; nothing here is baked. "A weekday" is the walkers M's model put on the link in the third bake
(`bake14-city`) and the fourth (`bake15-city4`); a dash is a link the model's week does not hold. Places are latitude,
longitude; a way's place is the middle vertex of its line. Sides 3 and 4 are a carriageway's two edges.

Last round's tables (ed1a141) are in this file's history.

These are the second round's tables. The third round (cedec11, c606592, ca5f5fc) changed the building test, which now
takes 16 ways in Sydney and 18 in Melbourne, the cut-off join's reach and the joins across a track, water or a barrier.
Its figures, and the fifth bakes', are in "9 December 2026: rule 1 accepted, its last changes, and the fifth bakes" in
`handoff-network.md`.

## Sydney: the ways the building test takes, ten at random

62 ways, 4.52 km; last round rule 1 dropped 58 sides of them. The probe's points: "path in" ends inside a building's outline, "way in" starts inside one, "between" crosses one with both ends outside, "clear" crosses none.

| way | at | m | tags | last round | the probe's points |
|---|---|---|---|---|---|
| 507700594 | -33.79752, 151.18515 | 48.1 | `highway=service` | side 3 dropped | 8 way in, 7 path in, 3 clear |
| 643862931 | -33.98161, 151.07934 | 38.6 | `highway=service` | side 3 dropped | 16 way in |
| 172600801 | -33.76011, 150.71367 | 49.6 | `highway=service` | side 3 dropped; side 4 dropped | 11 clear, 10 path in |
| 1323051779 | -33.87436, 151.20263 | 4.4 | `highway=service` | side 3 dropped; side 4 kept: a longer walk without it | 2 path in |
| 699794178 | -34.05654, 151.15172 | 61.0 | `highway=service` | side 3 dropped | 19 path in, 6 clear |
| 784391848 | -33.88235, 151.20575 | 66.6 | "Station Pickup/Dropoff", `highway=service`, `level=1` | side 3 kept: a longer walk without it | 33 path in |
| 238813278 | -33.84915, 151.07164 | 102.1 | `highway=service` | side 3 dropped; side 4 kept: a longer walk without it | 34 clear, 10 path in |
| 94687382 | -33.93289, 151.17833 | 106.3 | `highway=service`, `access=permit` | side 3 dropped | 33 clear, 18 path in |
| 94687379 | -33.93265, 151.17855 | 315.2 | `highway=service` | side 3 kept: a longer walk without it | 75 clear, 46 way in, 12 path in |
| 35095116 | -33.83971, 151.20860 | 73.3 | "Hill Street", `highway=service` | side 3 dropped; side 4 kept: a longer walk without it | 24 clear, 5 path in |

## Sydney: the ways the level test takes

- 1430519125 (-33.75460, 151.28704), 27.9 m, `highway=service`, `covered=yes`, `level=1`: last round side 3 dropped

## Sydney: ways with one side dropped and the other kept for a longer walk, ten at random

181 ways. "Beyond the search": a walk from a node of the kept side would not reach a node it reached before within 280 m.

| way | at | name | dropped (side, most a walk lengthens, m) | kept (side, how much longer) |
|---|---|---|---|---|
| 701878540 | -33.79479, 150.78962 |  | side 3, 6.0 | side 4, beyond the search |
| 1298675022 | -33.77282, 151.11740 | Research Park Drive | side 3, 7.8 | side 4, beyond the search |
| 550369965 | -33.69295, 151.01917 |  | side 3, 4.2 | side 4, beyond the search |
| 365639636 | -33.86081, 150.89041 | Mimosa Road | side 3, 1.9 | side 4, 34.6 m |
| 172472409 | -33.97491, 151.23536 | Lesnie Avenue | side 3, 13.9 | side 4, beyond the search |
| 174641642 | -33.69261, 151.01907 | Allen Way | side 3, 4.9 | side 4, beyond the search |
| 1435562105 | -33.72561, 150.77744 |  | side 3, 4.0 | side 4, beyond the search |
| 9873150 | -33.82348, 151.20152 | Zig Zag Lane | side 3, 2.1 | side 4, beyond the search |
| 459015457 | -33.77349, 151.11767 | Technology Place | side 3, 5.5 | side 4, beyond the search |
| 931640006 | -33.91343, 151.16184 | Gerald Street | side 3, 3.8 | side 4, 210.3 m |

## Melbourne: the ways the building test takes, ten at random

79 ways, 5.97 km; last round rule 1 dropped 79 sides of them. The probe's points: "path in" ends inside a building's outline, "way in" starts inside one, "between" crosses one with both ends outside, "clear" crosses none.

| way | at | m | tags | last round | the probe's points |
|---|---|---|---|---|---|
| 663072754 | -37.87494, 144.68237 | 40.0 | `highway=service` | side 3 dropped; side 4 dropped | 13 path in, 6 clear |
| 970646396 | -37.84245, 144.93202 | 84.3 | `highway=service`, `access=customers` | side 3 dropped | 28 clear, 7 path in |
| 132599285 | -37.98512, 145.03484 | 45.2 | "East Concourse", `highway=service` | side 3 dropped; side 4 dropped | 11 path in, 10 clear |
| 1132332719 | -37.82546, 144.95949 | 88.9 | `highway=service` | side 3 dropped; side 4 dropped | 42 way in |
| 1310761850 | -38.03877, 145.34451 | 76.6 | `highway=service` | side 3 kept: a longer walk without it | 19 path in, 12 clear |
| 227167958 | -37.82662, 144.99684 | 47.5 | `highway=service` | side 3 dropped; side 4 dropped | 12 path in, 9 clear |
| 67143838 | -37.81184, 145.25153 | 34.1 | `highway=service` | side 3 kept: a longer walk without it | 11 path in, 3 clear |
| 48487186 | -37.86174, 145.28698 | 59.7 | "Turner Road", `highway=service` | side 3 dropped; side 4 kept: a longer walk without it | 26 path in |
| 37320022 | -37.83713, 145.18468 | 95.0 | `highway=service` | side 3 kept: a longer walk without it; side 4 dropped | 29 path in, 12 clear |
| 1160815664 | -37.81790, 145.16283 | 31.4 | `highway=service` | side 3 dropped | 11 clear, 5 way in |

## Melbourne: the ways the level test takes

- none

## Melbourne: ways with one side dropped and the other kept for a longer walk, ten at random

351 ways. "Beyond the search": a walk from a node of the kept side would not reach a node it reached before within 280 m.

| way | at | name | dropped (side, most a walk lengthens, m) | kept (side, how much longer) |
|---|---|---|---|---|
| 882605652 | -37.59609, 144.99229 | Highworth Lane | side 3, 7.4 | side 4, beyond the search |
| 1305826792 | -38.10997, 145.12602 |  | side 3, 7.0 | side 4, 109.2 m |
| 630116902 | -37.84575, 144.74092 | Sarette Retreat | side 3, 6.6 | side 4, beyond the search |
| 238462218 | -37.65568, 145.01972 |  | side 3, 1.5 | side 4, beyond the search |
| 57319643 | -37.63880, 144.93420 |  | side 3, 1.8 | side 4, 131.0 m |
| 111666981 | -37.88270, 144.61034 | Galbra Walk | side 3, 17.7 | side 4, 40.5 m |
| 1535216905 | -37.84896, 145.07668 |  | side 4, 29.5 | side 3, 54.7 m |
| 22740156 | -37.89836, 145.23125 | Darryl Street | side 4, 23.6 | side 3, 31.3 m |
| 473198364 | -37.90991, 144.75931 | Hardware Lane | side 3, 3.7 | side 4, beyond the search |
| 993202601 | -37.77734, 144.89263 | Pipemakers Road | side 3, 2.8 | side 4, 31.0 m |

## Sydney, rule 1 (a path beside)

### Places where a closed link carried 300 or more a weekday (138 places, 325 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 1,377 | 18,088 | -33.88301, 151.20447 | 4, 95 m; the busiest a street of 10.5 m | 4375367 `highway=service` |
| 7,060 | 2,622 | -33.81863, 151.00443 | 1, 12 m; the busiest a street of 12.2 m | 526980257 "Woodhouse Lane", `highway=service`, `service=alley` |
| 5,512 | 5,512 | -33.67629, 151.30568 | 1, 47 m; the busiest a street of 47.0 m (under cover) | 674387756 "Harkeith Street", `highway=service`, `tunnel=building_passage` |
| 5,246 | 4,303 | -33.88025, 151.20726 | 3, 19 m; the busiest a street of 8.5 m | 1100746875 "Railway Colonnade Drive", `highway=service` |
| 4,521 | 4,751 | -33.76720, 150.90596 | 7, 68 m; the busiest a street of 1.8 m | 58056680 `highway=service` |
| 4,521 | 4,095 | -33.85910, 151.20950 | 2, 112 m; the busiest a street of 60.0 m | 784968342 "Circular Quay West", `highway=service`, `access=destination` |
| 974 | 4,095 | -33.82672, 151.20091 | 3, 106 m; the busiest a street of 15.0 m | 6111680 "Willoughby Road", `highway=service`, `service=alley` |
| 3,897 | 3,897 | -33.91341, 151.16187 | 1, 1 m; the busiest a street of 1.0 m | 931640006 "Gerald Street", `highway=service` |
| 3,530 | 3,042 | -33.88942, 151.19954 | 2, 65 m; the busiest a street of 0.2 m | 173486838 "Hart Street", `highway=service` |
| 2,260 | 3,530 | -33.79510, 151.18407 | 3, 196 m; the busiest a street of 11.8 m | 207181789 "Ferguson Lane", `highway=service` |
| 2,755 | 2,895 | -33.82070, 151.19034 | 5, 137 m; the busiest a street of 0.5 m | 203966455 "Westbourne Street", `highway=service` |
| 2,895 | 2,895 | -33.83107, 151.22133 | 1, 7 m; the busiest a street of 7.2 m | 985553460 "Young Street", `highway=service` |
| 2,622 | 486 | -33.82159, 151.19098 | 1, 2 m; the busiest a street of 1.5 m | 475247094 `highway=service` |
| 2,151 | 2,375 | -33.82762, 151.20097 | 1, 19 m; the busiest a street of 19.0 m | 6111680 "Willoughby Road", `highway=service`, `service=alley` |
| 2,151 | 2,151 | -33.74532, 150.83522 | 3, 38 m; the busiest a path of 3.2 m | 885761006 `highway=service`, `service=driveway` |
| 2,047 | 2,047 | -33.88829, 151.19633 | 6, 42 m; the busiest a street of 9.5 m | 3727020 "Boundary Street", `highway=service` |
| 1,948 | 2,047 | -33.70561, 150.87448 | 2, 121 m; the busiest a street of 56.5 m | 135843957 `highway=service` |
| 2,047 | 1,948 | -33.79866, 151.18077 | 6, 42 m; the busiest a street of 0.5 m | 507707784 "Thomas Lane", `highway=service`, `service=alley` |
| 2,047 | 1,447 | -33.85799, 151.20972 | 2, 87 m; the busiest a street of 85.8 m | 784968342 "Circular Quay West", `highway=service`, `access=destination` |
| 1,447 | 2,047 | -33.88976, 151.24025 | 4, 25 m; the busiest a street of 12.5 m | 1384472336 "Wallis Street", `highway=service` |
| 1,679 | 1,854 | -33.94571, 151.22234 | 2, 17 m; the busiest a street of 9.2 m | 1339761385 `highway=service` |
| 1,679 | 1,679 | -33.87800, 151.10139 | 4, 28 m; the busiest a street of 10.0 m | 1100825703 `highway=service` |
| 1,447 | 1,679 | -33.87740, 151.20131 | 2, 16 m; the busiest a street of 8.0 m | 730089781 "Zollner Circuit", `highway=service` |
| 1,598 | 1,447 | -33.77211, 150.84459 | 1, 14 m; the busiest a street of 13.8 m | 1012953464 `highway=service` |
| 1,598 | 1,521 | -33.81374, 151.18375 | 4, 2 m; the busiest a street of 0.5 m | 51365498 `highway=service` |
| 399 | 1,598 | -33.79797, 151.18356 | 3, 15 m; the busiest a street of 4.8 m | 1112253041 `highway=service` |
| 1,377 | 1,521 | -33.82133, 151.19270 | 5, 164 m; the busiest a street of 95.2 m | 207844006 "Eileen Street", `highway=service` |
| 1,311 | 1,447 | -33.97039, 151.08061 | 4, 138 m; the busiest a street of 57.2 m | 236041678 "Cook Lane", `highway=service`, `service=alley` |
| 1,447 | 1,447 | -33.91837, 151.03375 | 2, 104 m; the busiest a street of 46.5 m | 173989778 "Bankstown City Plaza", `highway=service` |
| 1,447 | 1,447 | -33.76740, 150.90845 | 6, 114 m; the busiest a street of 1.2 m | 1002500737 `highway=service` |
| 1,447 | 1,447 | -33.76601, 151.26694 | 2, 84 m; the busiest a street of 57.8 m | 19694952 "Green Street", `highway=service` |
| 1,377 | 1,187 | -33.81731, 151.18808 | 1, 32 m; the busiest a street of 32.5 m | 446937694 `highway=service` |
| 1,311 | 1,247 | -33.77299, 150.93675 | 1, 11 m; the busiest a street of 10.8 m | 246336200 `highway=service` |
| 537 | 1,311 | -33.77009, 150.90822 | 1, 36 m; the busiest a street of 36.0 m | 58023105 "Westfield Place", `highway=service` |
| 1,311 | 1,311 | -34.04939, 150.75876 | 2, 11 m; the busiest a street of 11.0 m | 1487061981 `highway=service` |
| 1,247 | 1,247 | -33.91856, 151.03230 | 3, 174 m; the busiest a street of 19.0 m | 173989778 "Bankstown City Plaza", `highway=service` |
| 1,247 | 1,247 | -33.83122, 151.20181 | 1, 30 m; the busiest a street of 29.8 m | 332233691 `highway=service` |
| 1,247 | 1,130 | -33.81192, 151.00343 | 1, 28 m; the busiest a street of 27.8 m | 173040004 `highway=service` |
| 44 | 1,247 | -33.73383, 150.96339 | 2, 56 m; the busiest a street of 8.5 m | 676478233 `highway=service` |
| 1,247 | 243 | -33.91849, 151.19191 | 3, 233 m; the busiest a street of 126.5 m | 288158617 "Industry Drive", `highway=service` |
| 723 | 1,187 | -33.86897, 151.20285 | 1, 42 m; the busiest a street of 42.0 m | 1186155105 "Wheat Road", `highway=service` |
| 926 | 1,130 | -33.78704, 150.95183 | 2, 3 m; the busiest a street of 0.2 m | 319047702 "Fettler Lane", `highway=service`, `service=alley` |
| 1,023 | 1,075 | -33.87569, 151.17857 | 4, 44 m; the busiest a street of 20.2 m | 527221600 "Maxwell Road", `highway=service`, `service=alley` |
| 1,075 | 1,075 | -34.04266, 151.12029 | 7, 87 m; the busiest a street of 0.0 m | 151468038 "President Lane", `highway=service` |
| 839 | 1,023 | -33.89127, 151.18600 | 4, 165 m; the busiest a street of 3.5 m | 172718171 "Western Avenue", `highway=service` |
| 974 | 974 | -33.74738, 150.89952 | 1, 6 m; the busiest a street of 6.2 m | 1346726468 `highway=service` |
| 882 | 163 | -33.87961, 151.19904 | 5, 268 m; the busiest a street of 2.5 m | 173158031 "Hackett Street", `highway=service`, `service=alley` |
| 760 | 882 | -33.88977, 151.18568 | 3, 78 m; the busiest a street of 4.0 m | 172718171 "Western Avenue", `highway=service` |
| 798 | 839 | -33.82942, 151.20293 | 3, 83 m; the busiest a street of 2.8 m | 40949838 "Emmett Lane", `highway=service` |
| 798 | 839 | -33.75803, 150.71220 | 3, 61 m; the busiest a street of 53.2 m | 46751522 "Barber Avenue", `highway=service` |
| 798 | 839 | -33.84014, 151.21182 | 1, 116 m; the busiest a street of 116.2 m | 27463593 "Little Alfred Street", `highway=service` |
| 798 | 361 | -33.69254, 151.01915 | 3, 114 m; the busiest a street of 16.5 m | 174641642 "Allen Way", `highway=service` |
| 723 | 798 | -33.88673, 151.18933 | 6, 158 m; the busiest a street of 35.2 m | 388029206 "Manning Road", `highway=service` |
| 798 | 268 | -33.89334, 151.18295 | 1, 60 m; the busiest a street of 59.5 m | 173220778 "Stephen Street", `highway=service` |
| 760 | 486 | -33.88080, 151.19972 | 3, 78 m; the busiest a street of 38.8 m | 173158031 "Hackett Street", `highway=service`, `service=alley` |
| 623 | 760 | -33.87939, 151.20015 | 1, 42 m; the busiest a street of 42.2 m | 574900304 "Omnibus Lane", `highway=service` |
| 760 | 760 | -34.07155, 150.80167 | 7, 42 m; the busiest a street of 25.0 m | 56397346 `highway=service` |
| 760 | 760 | -33.77858, 151.11612 | 2, 48 m; the busiest a street of 42.5 m | 205340765 `highway=service` |
| 511 | 723 | -33.83904, 151.20831 | 1, 77 m; the busiest a street of 77.0 m | 173539638 "Mount Street", `highway=service` |
| 623 | 723 | -33.88818, 151.18616 | 6, 151 m; the busiest a street of 1.0 m | 925006588 "Regimental Crescent", `highway=service` |
| 723 | 623 | -33.87767, 151.21228 | 1, 17 m; the busiest a street of 17.2 m (under cover) | 1424473617 "Wemyss Lane", `highway=service`, `service=alley`, `covered=yes` |
| 723 | 723 | -33.79789, 151.28580 | 1, 7 m; the busiest a street of 7.2 m | 1382157014 `highway=service` |
| 688 | 688 | -33.86407, 151.08784 | 2, 49 m; the busiest a street of 5.8 m | 677395993 `highway=service` |
| 19 | 688 | -34.07611, 150.80655 | 1, 14 m; the busiest a street of 13.5 m | 428748784 `highway=service` |
| 655 | 593 | -33.90469, 151.19327 | 2, 16 m; the busiest a street of 14.0 m | 585862509 `highway=service` |
| 655 | 623 | -33.82855, 151.19580 | 3, 56 m; the busiest a street of 46.2 m | 1569110475 "Balfour Street", `highway=service` |
| 255 | 655 | -33.82173, 151.12305 | 1, 7 m; the busiest a street of 7.2 m | 1330855492 "College Street", `highway=service` |
| — | 655 | -33.86002, 151.21341 | 1, 4 m; the busiest a path of 3.5 m | 1555873660 `highway=service`, `tunnel=yes` |
| 623 | 463 | -33.87681, 151.10347 | 2, 88 m; the busiest a street of 44.0 m | 61422371 "Railway Crescent", `highway=service`, `service=alley` |
| 623 | 593 | -33.83128, 151.20671 | 1, 40 m; the busiest a street of 39.8 m | 34412150 "Cassins Avenue", `highway=service`, `service=alley` |
| 163 | 623 | -33.81989, 151.19197 | 4, 174 m; the busiest a street of 59.0 m | 203966455 "Westbourne Street", `highway=service` |
| 623 | 121 | -33.82045, 151.19310 | 1, 9 m; the busiest a street of 8.8 m | 517878042 `highway=service` |
| 327 | 623 | -33.92770, 150.88731 | 3, 146 m; the busiest a street of 66.8 m | 727643713 `highway=service` |
| 623 | 537 | -33.79813, 151.18526 | 3, 19 m; the busiest a street of 5.0 m | 507700597 `highway=service` |
| 623 | 537 | -33.95780, 151.14128 | 4, 36 m; the busiest a street of 11.5 m | 574886450 "Rockdale Plaza Drive", `highway=service` |
| 623 | 623 | -33.77805, 151.11916 | 2, 2 m; the busiest a street of 2.2 m | 1387919984 `highway=service` |
| 564 | 623 | -33.83648, 151.22690 | 3, 24 m; the busiest a street of 2.5 m | 1529332804 `highway=service` |
| 593 | 28 | -34.03257, 151.05785 | 1, 36 m; the busiest a street of 35.5 m | 995040603 `highway=service` |
| 593 | 593 | -33.71684, 150.31036 | 3, 40 m; the busiest a street of 20.5 m | 858175110 "Pioneer Place", `highway=service` |
| 564 | 564 | -33.91357, 151.14952 | 2, 57 m; the busiest a footpath of 7.5 m | 183499283 "Moyes Street", `highway=service` |
| 537 | 537 | -33.70918, 151.10616 | 1, 4 m; the busiest a street of 3.8 m | 1110687527 "Park Lane", `highway=service`, `service=alley` |
| 399 | 537 | -33.81675, 151.09303 | 3, 13 m; the busiest a street of 7.2 m | 1201646191 `highway=service` |
| 511 | 537 | -33.91946, 151.03166 | 2, 2 m; the busiest a street of 1.0 m | 174344119 "Chapel Road", `highway=service` |
| 344 | 537 | -33.73288, 150.96352 | 3, 0 m; the busiest a street of 0.0 m | 656529162 `highway=service` |
| 537 | 220 | -34.02917, 150.84933 | 1, 74 m; the busiest a street of 74.0 m | 624164812 `highway=service` |
| 361 | 537 | -33.86835, 151.12914 | 5, 64 m; the busiest a street of 0.5 m | 255881953 "Thompson Lane", `highway=service` |
| 537 | 537 | -33.77325, 151.11740 | 2, 76 m; the busiest a street of 45.2 m | 1298675022 "Research Park Drive", `highway=service` |
| 486 | 537 | -33.83836, 151.22781 | 6, 86 m; the busiest a street of 58.8 m | 676688362 "Iredale Lane", `highway=service`, `service=alley` |
| 511 | 537 | -33.76183, 151.28015 | 2, 10 m; the busiest a street of 8.5 m | 552243717 `highway=service` |
| 511 | 121 | -33.81082, 151.00850 | 3, 94 m; the busiest a street of 88.2 m | 245402282 `highway=service` |
| 486 | 419 | -33.81044, 151.03537 | 2, 34 m; the busiest a street of 29.0 m | 676697582 `highway=service` |
| 399 | 486 | -33.88657, 150.94257 | 1, 23 m; the busiest a street of 23.0 m | 1209958359 "Westacott Lane", `highway=service` |
| 486 | 463 | -33.68672, 150.92171 | 1, 37 m; the busiest a street of 37.2 m | 603668064 `highway=service` |
| 486 | 147 | -33.91767, 151.19087 | 2, 16 m; the busiest a street of 1.0 m | 288158617 "Industry Drive", `highway=service` |
| 399 | 486 | -33.90198, 151.16258 | 3, 49 m; the busiest a street of 3.0 m | 174405621 `highway=service` |
| 419 | 486 | -33.87397, 151.12706 | 2, 18 m; the busiest a street of 8.2 m | 1093327663 `highway=service` |
| 463 | 399 | -33.73813, 151.07372 | 1, 26 m; the busiest a street of 25.8 m | 676936399 `highway=service` |
| 463 | 463 | -33.90169, 151.06523 | 1, 21 m; the busiest a street of 20.8 m | 1165317241 `highway=service` |
| 399 | 463 | -33.80184, 151.00034 | 1, 7 m; the busiest a street of 6.8 m | 1178015893 "Greenup Drive", `highway=service` |
| 463 | 311 | -33.92773, 150.88507 | 1, 44 m; the busiest a street of 44.0 m | 727643713 `highway=service` |
| 463 | 440 | -33.90758, 150.86639 | 2, 28 m; the busiest a street of 13.2 m | 273899181 `highway=service` |
| 209 | 463 | -33.89130, 151.13730 | 1, 76 m; the busiest a street of 75.8 m | 168801841 "Hardie Avenue", `highway=service` |
| 463 | 399 | -33.91866, 151.22427 | 1, 206 m; the busiest a street of 206.0 m | 383957390 "Day Lane", `highway=service`, `service=alley` |
| 463 | 379 | -33.84425, 151.24165 | 2, 9 m; the busiest a street of 8.0 m | 985684585 `highway=service` |
| 440 | 255 | -33.74453, 150.89993 | 3, 16 m; the busiest a street of 4.0 m | 902272645 `highway=service` |
| 440 | 440 | -33.78715, 150.83286 | 1, 9 m; the busiest a street of 8.8 m (under cover) | 758462361 `highway=service`, `covered=yes` |
| 419 | 419 | -33.83417, 151.20679 | 2, 22 m; the busiest a street of 21.8 m | 70202006 `highway=service` |
| 419 | 268 | -33.88917, 151.18918 | 1, 180 m; the busiest a street of 180.5 m | 172718165 "Fisher Road", `highway=service` |
| 419 | 60 | -33.81941, 151.19289 | 2, 4 m; the busiest a street of 2.8 m | 844436954 "Westbourne Street", `highway=service` |
| 419 | 379 | -33.99831, 150.86540 | 2, 20 m; the busiest a street of 15.5 m | 485040008 `highway=service` |
| 379 | 419 | -33.76835, 150.87097 | 2, 7 m; the busiest a street of 7.2 m | 542335033 `highway=service` |
| 399 | 327 | -34.01637, 151.01190 | 1, 8 m; the busiest a path of 8.2 m | 676968946 `highway=service` |
| 399 | 399 | -33.62710, 151.33400 | 3, 5 m; the busiest a street of 2.0 m | 172480165 "Bangalley Way", `highway=service` |
| 243 | 379 | -33.82312, 151.20166 | 1, 0 m; the busiest a street of 0.0 m | 9873150 "Zig Zag Lane", `highway=service`, `service=alley` |
| 379 | 147 | -33.76104, 150.91359 | 1, 196 m; the busiest a street of 195.8 m | 1243644195 `highway=service` |
| 209 | 379 | -33.76590, 150.82251 | 1, 86 m; the busiest a street of 86.0 m | 391451048 "Buran Close", `highway=service` |
| 361 | 379 | -33.76731, 150.62288 | 2, 11 m; the busiest a street of 4.8 m | 33905980 "Commerce Lane", `highway=service` |
| 361 | 379 | -33.87063, 151.11755 | 2, 5 m; the busiest a street of 0.2 m | 1197032100 `highway=service`, `access=permissive` |
| 361 | 379 | -33.77665, 151.11919 | 1, 25 m; the busiest a street of 24.8 m | 1304798365 `highway=service` |
| 361 | 255 | -33.84388, 151.20686 | 2, 9 m; the busiest a street of 0.2 m (under cover) | 1527991898 "Railway Avenue", `highway=service`, `covered=yes` |
| 361 | 361 | -33.78643, 151.20126 | 3, 12 m; the busiest a street of 8.5 m | 1419486479 `highway=service` |
| 361 | 344 | -33.93304, 151.18877 | 1, 50 m; the busiest a street of 50.0 m | 305824874 "Ross Smith Avenue", `highway=service` |
| 361 | 361 | -33.67923, 150.86081 | 3, 8 m; the busiest a street of 3.5 m | 235454065 `highway=service` |
| 90 | 361 | -33.92518, 151.18755 | 2, 20 m; the busiest a street of 19.8 m | 1086629360 `highway=service` |
| 344 | 361 | -33.92355, 151.15634 | 3, 14 m; the busiest a street of 4.5 m | 1067441982 `highway=service` |
| 361 | 361 | -33.63651, 151.33029 | 1, 10 m; the busiest a street of 9.5 m | 1355051395 `highway=service`, `access=permissive` |
| 231 | 344 | -33.93089, 150.92853 | 1, 137 m; the busiest a street of 136.8 m | 182526166 `highway=service` |
| 155 | 344 | -34.07713, 150.80775 | 2, 63 m; the busiest a street of 48.5 m | 1299156589 `highway=service` |
| 344 | 268 | -33.89026, 151.12488 | 1, 13 m; the busiest a street of 13.0 m | 30100373 `highway=service` |
| 60 | 344 | -33.87595, 151.22595 | 2, 16 m; the busiest a street of 0.2 m | 220401991 "Bayswater Road", `highway=service` |
| 344 | 282 | -33.92370, 151.24388 | 4, 18 m; the busiest a street of 5.5 m | 168807655 `highway=service` |
| 327 | 127 | -34.06803, 150.81470 | 3, 133 m; the busiest a street of 5.2 m | 1355596762 "Carberry Lane", `highway=service` |
| 311 | 311 | -33.93377, 151.06792 | 3, 11 m; the busiest a street of 3.2 m | 218184060 `highway=service` |
| 127 | 311 | -33.93316, 151.18703 | 1, 15 m; the busiest a street of 14.8 m | 675907566 "Ross Smith Avenue", `highway=service` |
| 311 | 311 | -34.06824, 150.72981 | 2, 11 m; the busiest a street of 11.0 m | 565142652 `highway=service` |
| 311 | 9 | -33.75895, 150.71227 | 1, 11 m; the busiest a street of 10.8 m | 128052387 `highway=service` |
| 282 | 311 | -33.82740, 151.12656 | 1, 36 m; the busiest a street of 36.5 m | 1433999447 `highway=service` |
| 311 | 311 | -33.76707, 151.26736 | 2, 40 m; the busiest a street of 37.5 m (under cover) | 1253901750 `highway=service`, `covered=yes`, `indoor=yes` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 658255031 | -34.07384, 150.79303 | 32.1 | `highway=service` | side 3 dropped (32.2 m, a walk 0.0 m longer at most) |
| 888154595 | -33.74533, 150.83522 | 17.5 | `highway=service` | side 3 dropped (17.6 m, a walk 4.5 m longer at most, 1 join); side 4 dropped (17.6 m, a walk 15.0 m longer at most, 1 join) |
| 507710044 | -33.78657, 151.19392 | 90.8 | `highway=service` | side 3 dropped (89.8 m, a walk 2.2 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 285391044 | -33.84167, 151.11635 | 13.8 | `highway=service` | side 3 dropped (14.4 m, a walk 11.3 m longer at most, 1 join) |
| 172791318 | -33.72309, 150.66870 | 49.0 | `highway=service` | side 3 dropped (49.0 m, a walk 6.6 m longer at most, 2 joins); side 4 dropped (49.0 m, a walk 11.4 m longer at most, 2 joins) |
| 180109116 | -33.89460, 151.14387 | 124.7 | "McGill Street", `highway=service` | side 3 dropped (125.0 m, a walk 2.5 m longer at most, 2 joins); side 4 kept: a longer walk without it (more than 30 m) |
| 1355596767 | -34.06700, 150.81289 | 19.6 | `highway=service` | side 3 dropped (19.8 m, a walk 0.0 m longer at most); side 4 dropped (19.8 m, a walk 0.0 m longer at most) |
| 1032490772 | -34.08433, 150.80213 | 22.7 | `highway=service` | side 3 dropped (22.8 m, a walk 0.0 m longer at most); side 4 dropped (22.8 m, a walk 8.1 m longer at most) |
| 5707138 | -33.87707, 151.13318 | 186.5 | "Allum Street", `highway=service`, `service=alley` | side 3 dropped (186.6 m, a walk 11.2 m longer at most, 2 joins); side 4 dropped (186.6 m, a walk 18.6 m longer at most, 1 join) |
| 437820059 | -33.77399, 150.93591 | 16.6 | `highway=service`, `tunnel=building_passage` | side 3 dropped (17.5 m, a walk 10.5 m longer at most, 1 join); side 4 kept: a longer walk without it (more than 30 m) |

### Stops, stations and wharves whose nearest walking link is closed

- none

### Near the named places (within 350 m)

- **Central:**
  - 1468422955, 85 m off, "Station Pickup/Dropoff", `highway=service`, `level=1`: side 3 dropped (66.7 m, a walk 2.6 m longer at most)
  - 4375367, 128 m off, `highway=service`: side 3 dropped (50.6 m, a walk 29.8 m longer at most, 1 join)
  - 173850343, 187 m off, "Railway Colonnade Drive", `highway=service`: side 3 kept: a dead end without it; side 4 kept: a dead end without it
  - 1100746875, 273 m off, "Railway Colonnade Drive", `highway=service`: side 3 dropped (19.8 m, a walk 20.6 m longer at most, 3 joins)
  - 378402437, 304 m off, `highway=service`, `service=alley`: side 3 dropped (49.5 m, a walk 0.9 m longer at most); side 4 dropped (49.5 m, a walk 0.0 m longer at most)
- **Seven Hills:**
  - 246336198, 4 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a dead end without it
  - 246336197, 25 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a station, stop or wharf on it
  - 1273680729, 29 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a station, stop or wharf on it
  - 870669755, 52 m off, `highway=service`: side 3 dropped (7.5 m, a walk 8.4 m longer at most)
  - 246336200, 56 m off, `highway=service`: side 3 dropped (99.4 m, a walk 8.4 m longer at most, 1 join)
  - 437820059, 64 m off, `highway=service`, `tunnel=building_passage`: side 3 dropped (17.5 m, a walk 10.5 m longer at most, 1 join); side 4 kept: a longer walk without it (more than 30 m)
  - 437820057, 80 m off, "Terminus Road", `highway=service`: side 3 kept: a dead end without it; side 4 kept: a dead end without it
- **Harkeith Street:**
  - 674387756, 1 m off, "Harkeith Street", `highway=service`, `tunnel=building_passage`: side 3 dropped (47.1 m, a walk 21.5 m longer at most, 2 joins)
- **Strathfield:**
  - 187583055, 100 m off, "Churchill Avenue", `highway=service`: side 3 kept: a longer walk without it (81.9 m)
  - 1100967786, 101 m off, `highway=service`: side 3 kept: a dead end without it
  - 187583049, 128 m off, "Albert Road", `highway=service`, `access=yes`: side 3 dropped (64.0 m, a walk 11.1 m longer at most, 1 join)
  - 1262291299, 252 m off, `highway=service`: side 3 dropped (46.3 m, a walk 1.8 m longer at most); side 4 dropped (44.4 m, a walk 3.0 m longer at most)
- **Westmead:** nothing
- **Wanderers Way:** nothing
- **Macarthur Square:**
  - 56413221, 12 m off, `highway=service`: side 3 dropped (62.1 m, a walk 2.2 m longer at most)
  - 184235661, 234 m off, `highway=service`: side 3 dropped (41.7 m, a walk 0.0 m longer at most, 1 join)

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule. Both are counted by nearness (street links within 3.5 m of the way), so they take in a little of the ways that meet it.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 674387756 | "Harkeith Street", `highway=service`, `tunnel=building_passage` | 47.0 | 0.0 | side 3 dropped (47.1 m, a walk 21.5 m longer at most, 2 joins) |
| 1100968098 | `highway=service`, `tunnel=building_passage` | 41.5 | 41.5 | nothing |
| 1163744848 | `highway=service`, `tunnel=building_passage` | 33.8 | 33.8 | nothing |
| 246336198 | `highway=service`, `tunnel=building_passage` | 82.5 | 82.5 | side 3 kept: a dead end without it |
| 246336197 | `highway=service`, `tunnel=building_passage` | 79.8 | 79.8 | side 3 kept: a station, stop or wharf on it |
| 1273680729 | `highway=service`, `tunnel=building_passage` | 37.2 | 37.2 | side 3 kept: a station, stop or wharf on it |
| 1531161054 | `highway=service`, `tunnel=building_passage` | 67.5 | 67.5 | nothing |
| 1308759364 | `highway=service`, `tunnel=building_passage` | 154.5 | 154.5 | nothing |
| 559755124 | `highway=service`, `tunnel=building_passage` | 19.8 | 19.8 | nothing |

## Melbourne, rule 1 (a path beside)

### Places where a closed link carried 300 or more a weekday (128 places, 305 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 13,439 | 13,439 | -37.82381, 144.95613 | 2, 27 m; the busiest a street of 1.2 m | 46278049 `highway=service` |
| 9,044 | 8,607 | -37.81981, 144.96158 | 5, 46 m; the busiest a street of 10.2 m | 789941182 "Queens Bridge Street", `highway=service` |
| 7,060 | 8,191 | -37.81155, 144.96846 | 9, 105 m; the busiest a street of 0.0 m | 22930652 "Corrs Lane", `highway=service` |
| 3,897 | 5,512 | -37.80916, 144.95656 | 4, 33 m; the busiest a street of 3.8 m | 218202031 `highway=service` |
| 4,751 | 5,246 | -37.69943, 144.77452 | 3, 79 m; the busiest a street of 36.5 m | 910277972 `highway=service` |
| 2,151 | 4,751 | -37.81565, 144.95981 | 2, 132 m; the busiest a street of 65.8 m | 207460361 "New Chancery Lane", `highway=service` |
| 4,095 | 1,187 | -37.82192, 144.95825 | 3, 141 m; the busiest a street of 119.8 m | 24590330 `highway=service` |
| 623 | 3,197 | -37.77330, 144.88756 | 3, 197 m; the busiest a street of 105.5 m | 515110222 `highway=service` |
| 2,755 | 2,496 | -37.84545, 144.99385 | 5, 61 m; the busiest a street of 51.2 m | 41841516 "Barry Lane", `highway=service` |
| 2,375 | 1,598 | -37.82521, 144.95992 | 4, 177 m; the busiest a street of 5.5 m (under cover) | 671543995 "Hannah Street", `highway=service`, `service=alley`, `covered=yes` |
| 2,260 | 2,047 | -37.81202, 144.97168 | 1, 33 m; the busiest a street of 33.2 m | 52062251 "McIlwraith Place", `highway=service` |
| 2,047 | 2,047 | -37.76578, 144.73817 | 1, 82 m; the busiest a street of 81.8 m | 707209932 `highway=service` |
| 399 | 1,854 | -37.81375, 144.94458 | 1, 0 m; the busiest a street of 0.0 m | 1246199947 `highway=service` |
| 1,679 | 1,854 | -37.82512, 144.94954 | 3, 17 m; the busiest a street of 0.2 m | 789724284 `highway=service` |
| 1,854 | 1,854 | -37.79443, 144.94901 | 9, 127 m; the busiest a street of 6.8 m | 965485782 `highway=service` |
| 1,679 | 1,764 | -37.65295, 145.01849 | 1, 96 m; the busiest a street of 96.5 m | 161307590 `highway=service` |
| 1,598 | 1,311 | -37.80080, 144.98445 | 3, 13 m; the busiest a street of 4.8 m | 1290422077 `highway=service` |
| 1,447 | 1,377 | -37.84987, 144.99753 | 3, 29 m; the busiest a street of 7.8 m | 30086259 `highway=service` |
| 1,311 | 1,377 | -37.86426, 145.02823 | 1, 16 m; the busiest a street of 16.0 m | 165798070 "Evandale Road", `highway=service` |
| 1,311 | 1,311 | -37.78854, 144.83356 | 3, 16 m; the busiest a street of 4.5 m | 734645497 `highway=service` |
| 1,247 | 180 | -37.88336, 144.69980 | 2, 2 m; the busiest a street of 1.0 m | 139961378 `highway=service` |
| 1,187 | 1,187 | -37.78616, 144.83292 | 5, 93 m; the busiest a street of 42.8 m | 1323103801 "Clarke Street", `highway=service`, `service=alley` |
| 1,187 | 1,130 | -38.01759, 145.27066 | 4, 48 m; the busiest a street of 42.5 m | 663053019 `highway=service` |
| 926 | 1,130 | -37.82277, 145.03705 | 1, 9 m; the busiest a street of 8.8 m | 76333756 "Serpells Lane", `highway=service` |
| 1,075 | 44 | -37.86987, 145.24257 | 5, 115 m; the busiest a street of 54.8 m | 5399069 "Capital City Boulevard", `highway=service` |
| 511 | 1,075 | -38.03820, 145.34492 | 1, 0 m; the busiest a street of 0.0 m | 64727651 `highway=service` |
| 34 | 1,023 | -37.73916, 144.99976 | 2, 0 m; the busiest a street of 0.0 m | 840380477 `highway=service`, `covered=no` |
| 974 | 974 | -37.75765, 145.05940 | 2, 31 m; the busiest a street of 20.8 m | 1186664857 `highway=service`, `access=permissive` |
| 723 | 926 | -37.80568, 144.98532 | 2, 30 m; the busiest a street of 22.5 m | 1153111399 "Cambridge Street", `highway=service` |
| 926 | 688 | -37.81583, 145.19171 | 2, 1 m; the busiest a street of 0.2 m | 145889154 `highway=service` |
| 926 | 344 | -37.74036, 145.03194 | 2, 79 m; the busiest a street of 31.2 m | 434341678 `highway=service` |
| 882 | 882 | -37.90924, 145.35553 | 1, 30 m; the busiest a street of 29.8 m | 173382465 `highway=service` |
| 839 | 839 | -37.80875, 144.95920 | 1, 22 m; the busiest a street of 21.5 m | 315239269 "Benz Lane", `highway=service`, `service=alley` |
| 839 | 798 | -37.85588, 145.18320 | 2, 60 m; the busiest a street of 46.0 m | 28064076 `highway=service` |
| 839 | 537 | -37.76698, 145.00139 | 1, 44 m; the busiest a street of 43.8 m | 788074213 `highway=service` |
| 655 | 798 | -37.73002, 144.74397 | 2, 88 m; the busiest a street of 27.5 m | 61373417 `highway=service` |
| 419 | 798 | -38.02194, 145.30396 | 11, 169 m; the busiest a street of 0.2 m | 141183777 `highway=service` |
| 688 | 798 | -37.74103, 145.02872 | 4, 132 m; the busiest a street of 74.2 m | 105136837 `highway=service` |
| 760 | 760 | -37.79061, 145.09532 | 1, 20 m; the busiest a street of 20.0 m | 740636491 "Centre Way", `highway=service` |
| 760 | 760 | -37.87384, 145.11226 | 2, 13 m; the busiest a street of 13.0 m | 29785218 `highway=service`, `access=yes` |
| 760 | 623 | -38.01952, 145.30287 | 2, 51 m; the busiest a street of 46.8 m | 135847997 `highway=service` |
| 723 | 688 | -37.87175, 144.77602 | 1, 38 m; the busiest a street of 37.5 m | 975704539 `highway=service` |
| 723 | 27 | -37.70013, 144.77681 | 3, 80 m; the busiest a street of 72.2 m | 1083155583 `highway=service` |
| 463 | 723 | -37.91920, 145.23616 | 2, 39 m; the busiest a street of 27.0 m | 25740743 `highway=service` |
| 379 | 723 | -37.76589, 145.04567 | 4, 42 m; the busiest a street of 0.2 m | 1002178836 `highway=service` |
| 688 | 688 | -37.83640, 144.69345 | 1, 43 m; the busiest a street of 43.0 m | 705306839 `highway=service` |
| 688 | 40 | -37.78298, 145.27039 | 2, 118 m; the busiest a street of 113.2 m | 1501276683 `highway=service` |
| 688 | 379 | -37.82767, 144.99161 | 6, 155 m; the busiest a street of 28.0 m | 196949935 `highway=service` |
| 296 | 688 | -38.01926, 145.30666 | 9, 288 m; the busiest a street of 0.0 m | 1355117149 `highway=service` |
| 688 | 163 | -37.69687, 145.05804 | 3, 80 m; the busiest a street of 5.5 m | 254459746 "Dennison Mall", `highway=service` |
| 327 | 655 | -37.82466, 144.94327 | 6, 208 m; the busiest a street of 20.2 m | 975397201 `highway=service` |
| 655 | 81 | -37.77558, 144.92181 | 6, 222 m; the busiest a street of 18.8 m | 8931248 "The Crescent", `highway=service` |
| 655 | 655 | -37.81832, 145.19128 | 1, 16 m; the busiest a street of 16.0 m | 346683957 `highway=service` |
| 655 | 655 | -37.98283, 145.21169 | 3, 22 m; the busiest a street of 9.0 m | 782664455 `highway=service` |
| 623 | 623 | -37.89643, 144.75258 | 1, 40 m; the busiest a street of 40.0 m | 55893268 `highway=service` |
| 623 | 344 | -37.87429, 144.67908 | 2, 44 m; the busiest a street of 43.2 m | 506871099 `highway=service` |
| 623 | 57 | -37.78420, 144.94852 | 1, 54 m; the busiest a street of 54.2 m | 37520770 `highway=service` |
| 593 | 593 | -37.77682, 144.82480 | 2, 67 m; the busiest a street of 64.8 m | 24673397 `highway=service` |
| 593 | 593 | -37.87449, 144.68144 | 2, 67 m; the busiest a street of 28.8 m | 506835238 `highway=service` |
| 537 | 593 | -38.02060, 145.30486 | 3, 30 m; the busiest a street of 0.0 m | 135859721 `highway=service` |
| 537 | 564 | -37.81247, 144.93625 | 2, 7 m; the busiest a street of 6.8 m | 56724469 `highway=service` |
| 344 | 564 | -37.63885, 144.93153 | 2, 96 m; the busiest a street of 25.2 m | 663106668 `highway=service` |
| 564 | 511 | -37.80114, 144.98288 | 2, 6 m; the busiest a street of 3.0 m | 663070501 `highway=service` |
| 24 | 564 | -37.66608, 145.01634 | 1, 3 m; the busiest a street of 3.2 m | 31733997 `highway=service` |
| 537 | 282 | -37.82501, 144.94492 | 1, 70 m; the busiest a street of 70.5 m | 984811442 `highway=service` |
| 537 | 537 | -37.84904, 145.22617 | 2, 22 m; the busiest a street of 18.2 m | 44161714 `highway=service` |
| 511 | 537 | -37.72458, 145.02777 | 1, 30 m; the busiest a street of 30.2 m | 1343905956 `highway=service` |
| 511 | 463 | -37.80494, 144.94818 | 1, 14 m; the busiest a street of 14.2 m | 893662865 "Victoria Street", `highway=service` |
| 511 | 511 | -37.75452, 144.91739 | 1, 41 m; the busiest a street of 41.2 m | 1576019931 `highway=service` |
| 511 | 511 | -37.85566, 145.18159 | 2, 98 m; the busiest a street of 59.0 m | 23159144 `highway=service` |
| 511 | 361 | -37.87568, 145.04802 | 1, 14 m; the busiest a street of 14.0 m (under cover) | 1057680771 `highway=service`, `covered=yes` |
| 486 | 419 | -37.78194, 144.95734 | 1, 6 m; the busiest a street of 5.5 m | 189295683 "Old Poplar Road", `highway=service` |
| 463 | 486 | -37.87351, 145.11113 | 4, 75 m; the busiest a street of 60.0 m | 29785218 `highway=service`, `access=yes` |
| 486 | 379 | -37.80625, 145.03021 | 3, 14 m; the busiest a street of 3.8 m | 663073168 `highway=service`, `level=1` |
| 268 | 486 | -37.62814, 145.02789 | 3, 8 m; the busiest a street of 3.2 m | 1098463897 `highway=service` |
| 486 | 486 | -37.98144, 145.06558 | 1, 1 m; the busiest a street of 1.2 m | 1029160536 `highway=service` |
| 463 | 463 | -37.70908, 144.88560 | 1, 18 m; the busiest a street of 18.5 m | 26786556 `highway=service` |
| 85 | 463 | -37.77534, 144.89120 | 3, 28 m; the busiest a street of 0.2 m | 136243579 `highway=service` |
| 463 | 463 | -37.90460, 145.14250 | 2, 77 m; the busiest a street of 5.2 m | 274716109 `highway=service` |
| 463 | 440 | -37.67430, 145.15895 | 1, 0 m; the busiest a street of 0.0 m | 1275106883 `highway=service` |
| 463 | 463 | -37.72608, 145.02827 | 3, 15 m; the busiest a footpath of 6.8 m | 618681511 `highway=service` |
| 463 | 463 | -37.85183, 145.04805 | 1, 0 m; the busiest a street of 0.0 m | 616568288 `highway=service` |
| 255 | 440 | -37.78744, 144.95073 | 2, 2 m; the busiest a street of 1.2 m | 42186166 `highway=service` |
| 379 | 440 | -37.76287, 145.16823 | 5, 67 m; the busiest a street of 15.2 m | 1510603080 `highway=service` |
| 440 | 399 | -37.97757, 145.26041 | 1, 69 m; the busiest a street of 69.2 m | 52955393 `highway=service` |
| 440 | 311 | -38.02248, 145.30090 | 4, 41 m; the busiest a street of 5.5 m | 1350082724 "Princes Highway", `highway=service` |
| 440 | 419 | -37.76938, 145.00099 | 1, 23 m; the busiest a street of 23.0 m | 128894949 `highway=service` |
| 399 | 419 | -37.63815, 144.93469 | 6, 23 m; the busiest a street of 4.2 m | 58053208 `highway=service` |
| 31 | 419 | -37.77280, 144.92064 | 3, 221 m; the busiest a street of 111.0 m | 8931248 "The Crescent", `highway=service` |
| 0 | 419 | -37.87644, 145.12804 | 2, 27 m; the busiest a street of 18.2 m | 32056436 `highway=service` |
| 31 | 419 | -37.86800, 145.24361 | 2, 54 m; the busiest a street of 53.8 m | 130275571 "Melbourne Street North", `highway=service` |
| 419 | 379 | -38.02455, 145.30377 | 2, 9 m; the busiest a street of 5.0 m | 1350082722 "Princes Highway", `highway=service` |
| 419 | 379 | -38.02354, 145.30237 | 1, 328 m; the busiest a street of 327.8 m | 34744313 "Princes Highway", `highway=service` |
| 419 | 189 | -37.86799, 144.98648 | 2, 21 m; the busiest a street of 3.0 m | 105689898 `highway=service` |
| 379 | 419 | -37.67949, 145.06973 | 1, 0 m; the busiest a street of 0.5 m | 44626711 "Plenty Road", `highway=service` |
| 36 | 399 | -37.87692, 144.67868 | 3, 19 m; the busiest a street of 1.2 m | 327749910 `highway=service` |
| 399 | 399 | -37.88732, 145.08267 | 1, 68 m; the busiest a street of 68.2 m | 787418348 "Capital Avenue", `highway=service` |
| 399 | 399 | -38.09945, 145.27986 | 2, 7 m; the busiest a street of 7.2 m | 1413433071 `highway=service` |
| 361 | 379 | -37.78541, 144.95364 | 1, 54 m; the busiest a street of 53.8 m | 1111951608 `highway=service` |
| 85 | 379 | -37.76826, 144.92319 | 2, 114 m; the busiest a street of 57.2 m | 8742524 "Penny Lane", `highway=service` |
| 361 | 379 | -37.68671, 145.13873 | 1, 6 m; the busiest a street of 5.8 m | 498987094 `highway=service` |
| 379 | 379 | -37.75787, 145.31294 | 4, 33 m; the busiest a street of 11.8 m | 1515706546 `highway=service` |
| 379 | 344 | -37.85749, 145.02405 | 1, 12 m; the busiest a street of 12.5 m | 51632490 `highway=service` |
| 361 | 344 | -37.80526, 144.89957 | 1, 1 m; the busiest a street of 0.8 m | 630442680 `highway=service` |
| 361 | 361 | -37.80145, 144.90083 | 2, 22 m; the busiest a street of 18.0 m | 112439981 "Leeds Street", `highway=service` |
| 361 | 296 | -37.78740, 144.90617 | 2, 16 m; the busiest a street of 15.2 m | 1023300147 `highway=service` |
| 180 | 361 | -37.87782, 145.09109 | 2, 13 m; the busiest a path of 7.2 m | 1347948835 "Warrigal Road", `highway=trunk`, `foot=yes` |
| 361 | 361 | -38.11701, 145.14067 | 3, 13 m; the busiest a street of 6.5 m | 993428033 "Hartnett Drive", `highway=service` |
| 296 | 361 | -37.81590, 145.22087 | 1, 8 m; the busiest a street of 8.2 m | 1020175941 `highway=service` |
| 361 | 361 | -37.97583, 145.26001 | 1, 22 m; the busiest a street of 22.5 m | 1365444185 `highway=service` |
| 189 | 361 | -38.02201, 145.30730 | 1, 45 m; the busiest a street of 45.2 m | 49654913 `highway=service` |
| 344 | 231 | -37.63996, 144.93166 | 2, 16 m; the busiest a street of 15.5 m | 58038690 `highway=service` |
| 344 | 140 | -38.14213, 145.13000 | 1, 68 m; the busiest a street of 67.5 m | 32742494 `highway=service` |
| 344 | 344 | -38.02094, 145.29881 | 2, 9 m; the busiest a street of 8.8 m | 1350082725 "Princes Highway", `highway=service` |
| 344 | 147 | -38.01942, 145.30554 | 1, 26 m; the busiest a street of 26.5 m | 1355117148 `highway=service` |
| 296 | 344 | -38.01604, 145.30428 | 1, 27 m; the busiest a street of 27.2 m | 1136928229 `highway=service` |
| 282 | 344 | -37.70201, 145.05571 | 4, 45 m; the busiest a street of 6.8 m | 317070812 `highway=service` |
| 344 | 344 | -37.76010, 145.07480 | 2, 22 m; the busiest a street of 2.2 m | 296899526 `highway=service`, `access=customers` |
| 327 | 327 | -37.86745, 144.90529 | 2, 111 m; the busiest a street of 0.2 m | 762586102 `highway=service` |
| 327 | 327 | -37.71305, 144.88840 | 1, 37 m; the busiest a street of 37.2 m | 1101710413 `highway=service` |
| 327 | 311 | -37.78743, 145.12640 | 1, 2 m; the busiest a street of 1.8 m | 115809370 `highway=service` |
| 268 | 327 | -37.82060, 145.14058 | 1, 76 m; the busiest a street of 76.0 m | 45105184 "Thiele Court", `highway=service`, `service=alley` |
| 311 | 282 | -37.76027, 144.81670 | 1, 0 m; the busiest a street of 0.0 m | 194024380 `highway=service` |
| 66 | 311 | -37.69617, 144.77231 | 2, 34 m; the busiest a street of 16.0 m | 274206123 `highway=service` |
| 311 | 171 | -37.71040, 144.90285 | 1, 42 m; the busiest a street of 41.8 m | 24690203 `highway=service` |
| 311 | 311 | -37.95482, 145.07770 | 2, 39 m; the busiest a street of 39.0 m | 1410427708 `highway=service` |
| 311 | 311 | -37.61586, 145.12506 | 1, 3 m; the busiest a street of 3.2 m | 1040694299 `highway=service` |
| 311 | 189 | -37.79731, 144.99315 | 2, 37 m; the busiest a street of 15.8 m | 763251912 "Hoddle Street Service Road", `highway=service` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 641551882 | -37.72176, 144.59438 | 32.6 | "Gidea Place", `highway=service` | side 3 dropped (32.8 m, a walk 4.7 m longer at most, 1 join); side 4 dropped (32.8 m, a walk 4.7 m longer at most, 1 join) |
| 977476070 | -37.69480, 144.77012 | 12.0 | "Robertsons Road", `highway=service` | side 3 dropped (11.4 m, a walk 0.0 m longer at most); side 4 dropped (12.6 m, a walk 0.0 m longer at most) |
| 360681899 | -37.90339, 145.16896 | 19.6 | `highway=service` | side 3 dropped (20.5 m, a walk 0.8 m longer at most, 1 join); side 4 dropped (20.5 m, a walk 15.0 m longer at most, 1 join) |
| 179737583 | -37.96554, 145.30000 | 12.5 | `highway=service`, `service=slipway` | side 3 dropped (12.6 m, a walk 8.4 m longer at most, 1 join); side 4 dropped (12.8 m, a walk 0.0 m longer at most, 1 join) |
| 54853157 | -37.84306, 145.28695 | 25.5 | `highway=service` | side 3 dropped (25.7 m, a walk 0.0 m longer at most); side 4 dropped (25.7 m, a walk 0.0 m longer at most) |
| 105689902 | -37.86814, 144.98611 | 20.9 | `highway=service` | side 3 dropped (21.6 m, a walk 5.7 m longer at most); side 4 dropped (17.9 m, a walk 5.7 m longer at most) |
| 1386960386 | -37.63909, 144.93487 | 20.0 | `highway=service` | side 3 dropped (20.9 m, a walk 21.3 m longer at most, 1 join) |
| 1030290037 | -37.73447, 144.69837 | 31.6 | "Banff Mews", `highway=service` | side 3 dropped (31.8 m, a walk 2.4 m longer at most, 1 join); side 4 dropped (31.7 m, a walk 0.0 m longer at most) |
| 11705088 | -37.76514, 145.17261 | 101.5 | `highway=service` | side 3 dropped (102.8 m, a walk 1.4 m longer at most); side 4 dropped (100.1 m, a walk 17.1 m longer at most, 2 joins) |
| 294267719 | -37.88364, 144.68203 | 88.4 | `highway=service` | side 3 dropped (87.6 m, a walk 18.2 m longer at most, 1 join) |

### Stops, stations and wharves whose nearest walking link is closed

- Craigieburn Station/Walters Street (Bay C) (platform, -37.60084, 144.94353): a path 1.4 m from it
- Stop 64: Footscray Station (platform, -37.80132, 144.90095): a path 0.0 m from it
- Platform 2 (platform, -37.81097, 144.97308): a street 1.9 m from it

### Near the named places (within 350 m)

- **Eastland:**
  - 1110929396, 65 m off, `highway=service`: side 3 dropped (10.2 m, a walk 24.8 m longer at most, 2 joins)
  - 110376676, 165 m off, `highway=service`: side 3 dropped (123.0 m, a walk 11.5 m longer at most, 5 joins)
  - 980784843, 226 m off, `highway=service`: side 3 dropped (19.9 m, a walk 11.2 m longer at most)
- **Doncaster:**
  - 190863083, 21 m off, `highway=service`: side 3 kept: a longer walk without it (33.1 m)
  - 1491449012, 22 m off, `highway=service`: side 3 dropped (41.5 m, a walk 9.5 m longer at most, 1 join)
  - 115809370, 251 m off, `highway=service`: side 3 dropped (42.5 m, a walk 10.7 m longer at most, 2 joins)
  - 39017298, 260 m off, `highway=service`: side 3 dropped (4.7 m, a walk 0.0 m longer at most); side 4 dropped (4.7 m, a walk 0.0 m longer at most)
- **Watergardens:**
  - 630920935, 29 m off, `highway=service`: side 3 dropped (110.3 m, a walk 14.7 m longer at most); side 4 dropped (109.3 m, a walk 18.3 m longer at most, 2 joins)
  - 910277972, 29 m off, `highway=service`: side 3 dropped (36.5 m, a walk 4.8 m longer at most); side 4 dropped (36.7 m, a walk 3.4 m longer at most, 1 join)
  - 398278225, 38 m off, "Station Street", `highway=service`: side 3 dropped (85.2 m, a walk 9.3 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 47531893, 65 m off, `highway=service`: side 3 dropped (110.5 m, a walk 14.9 m longer at most, 1 join)
  - 1083155583, 136 m off, `highway=service`: side 3 dropped (80.0 m, a walk 16.2 m longer at most); side 4 dropped (80.1 m, a walk 18.5 m longer at most)
  - 47532352, 216 m off, `highway=service`: side 3 dropped (127.6 m, a walk 1.0 m longer at most); side 4 kept: a longer walk without it (57.7 m)
  - 47411312, 241 m off, `highway=service`: side 3 dropped (34.6 m, a walk 0.1 m longer at most, 1 join); side 4 kept: a dead end without it
  - 1083155591, 306 m off, `highway=service`: side 3 kept: a longer walk without it (30.8 m)
  - 274206134, 334 m off, `highway=service`: side 3 kept: a longer walk without it (31.3 m)
  - 60638805, 337 m off, `highway=service`: side 3 dropped (25.1 m, a walk 3.7 m longer at most)
  - 307248424, 337 m off, `highway=service`: side 3 dropped (21.5 m, a walk 19.1 m longer at most, 1 join)
- **Tanner Street:**
  - 366754633, 60 m off, "Tennyson Street", `highway=service`: side 3 dropped (61.5 m, a walk 3.1 m longer at most, 1 join); side 4 dropped (61.5 m, a walk 3.5 m longer at most, 1 join)
  - 1434716710, 288 m off, `highway=service`: side 3 kept: a dead end without it; side 4 kept: a dead end without it

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule. Both are counted by nearness (street links within 3.5 m of the way), so they take in a little of the ways that meet it.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 1362381022 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 15.0 | 15.0 | nothing |
| 1362381021 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 15.5 | 15.5 | nothing |
| 689027346 | "Stiebel Place", `highway=service`, `tunnel=building_passage` | 39.5 | 39.5 | nothing |
| 405464227 | "Nepean Highway", `highway=unclassified`, `tunnel=building_passage`, `sidewalk=no` | 64.2 | 64.2 | nothing |
| 1282803470 | `highway=service`, `tunnel=building_passage` | 14.5 | 14.5 | nothing |
| 132077864 | `highway=service`, `tunnel=building_passage` | 32.0 | 32.0 | nothing |

## Sydney, rule 2 (a car park's drive)

### Places where a closed link carried 300 or more a weekday (10 places, 28 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 5,792 | 6,086 | -33.87266, 151.09264 | 6, 91 m; the busiest a street of 15.5 m (under cover) | 1163744848 `highway=service`, `tunnel=building_passage` |
| 3,897 | 4,095 | -33.89277, 151.24585 | 1, 92 m; the busiest a street of 91.8 m (under cover) | 732571471 `highway=service`, `covered=yes` |
| 2,375 | 2,375 | -33.76705, 151.26711 | 4, 81 m; the busiest a street of 1.5 m (under cover) | 537048579 `highway=service`, `covered=yes`, `indoor=yes` |
| 1,075 | 2,260 | -33.77312, 150.93674 | 7, 224 m; the busiest a street of 11.0 m (under cover) | 246336198 `highway=service`, `tunnel=building_passage` |
| 1,075 | 1,187 | -33.77398, 150.93587 | 2, 16 m; the busiest a street of 0.5 m | 437820057 "Terminus Road", `highway=service` |
| 1,130 | 1,075 | -33.93338, 151.18150 | 1, 20 m; the busiest a street of 19.5 m (under cover) | 1017644133 "Fourth Street", `highway=service`, `covered=yes` |
| 723 | 564 | -33.75447, 151.28708 | 1, 28 m; the busiest a street of 28.0 m (under cover) | 1430519125 `highway=service`, `covered=yes`, `level=1` |
| 623 | 623 | -33.90588, 151.12766 | 2, 21 m; the busiest a street of 15.2 m (under cover) | 1206590163 `highway=service`, `covered=yes` |
| 327 | 593 | -33.72993, 151.00752 | 2, 160 m; the busiest a street of 80.8 m (under cover) | 15276229 `highway=service`, `covered=yes` |
| 327 | 327 | -33.84408, 151.21715 | 2, 3 m; the busiest a street of 1.2 m (under cover) | 1534465892 `highway=service`, `covered=yes` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 1253901750 | -33.76709, 151.26740 | 37.9 | `highway=service`, `covered=yes`, `indoor=yes` | a car park's way under cover: walked before 38.2 m, after 0.0 m |
| 1163743990 | -33.87272, 151.09280 | 8.3 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 8.2 m, after 0.0 m |
| 1015812461 | -33.93604, 151.16441 | 42.0 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 40.2 m, after 0.0 m |
| 732571471 | -33.89279, 151.24593 | 86.7 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 91.8 m, after 0.0 m |
| 963994339 | -33.87861, 151.24315 | 76.7 | `highway=service`, `tunnel=building_passage`, `covered=yes`, `access=customers` | a car park's way under cover: walked before 80.5 m, after 0.0 m |
| 15276229 | -33.73011, 151.00737 | 89.1 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 178.8 m, after 0.0 m |
| 1100968098 | -33.87242, 151.09263 | 20.8 | `highway=service`, `tunnel=building_passage` | a car park's way under cover: walked before 41.5 m, after 0.0 m |
| 980157102 | -33.72958, 151.00773 | 13.2 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 14.5 m, after 0.0 m |
| 963994347 | -33.87817, 151.24479 | 47.3 | `highway=service`, `tunnel=building_passage`, `covered=yes`, `access=customers` | a car park's way under cover: walked before 47.8 m, after 0.0 m |
| 1206590163 | -33.90596, 151.12755 | 20.7 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 21.0 m, after 0.0 m |

### Stops, stations and wharves whose nearest walking link is closed

- Seven Hills Station, Stand A (platform, -33.77372, 150.93632): a street 1.8 m from it
- Warringah Mall, Green St (platform, -33.76706, 151.26709): a street 0.8 m from it
- Seven Hills Station, Stand B (platform, -33.77332, 150.93627): a street 2.0 m from it

### Near the named places (within 350 m)

- **Central:** nothing
- **Seven Hills:**
  - 246336198, 4 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 82.5 m, after 0.0 m
  - 439879223, 5 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 437820060, 14 m off, "Terminus Road", `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 246336197, 25 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 79.8 m, after 0.0 m
  - 606333462, 26 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1430526658, 26 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 24.0 m, after 0.0 m
  - 1273680729, 29 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 37.2 m, after 0.0 m
  - 440183693, 42 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 437820061, 43 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 435649498, 43 m off, `highway=service`, `service=parking_aisle`, `tunnel=building_passage`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 437820059, 64 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 16.0 m, after 0.0 m
  - 437820057, 80 m off, "Terminus Road", `highway=service`: not a car park's way: 178.2 m of its edges closed
- **Harkeith Street:** nothing
- **Strathfield:**
  - 1163744848, 1 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 33.8 m, after 0.0 m
  - 1100968098, 9 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 41.5 m, after 0.0 m
  - 1163743990, 16 m off, `highway=service`, `covered=yes`: a car park's way under cover: walked before 8.2 m, after 0.0 m
  - 1163743992, 16 m off, `highway=service`, `covered=yes`: a car park's way under cover: walked before 26.0 m, after 0.0 m
  - 1163743999, 23 m off, `highway=service`, `covered=yes`: a car park's way under cover: walked before 7.8 m, after 0.0 m
  - 1163744000, 27 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163744001, 27 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743983, 34 m off, `highway=service`, `covered=yes`: a car park's way under cover: walked before 23.0 m, after 0.0 m
  - 1163743988, 36 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743991, 39 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743985, 52 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743993, 57 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743987, 63 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743994, 75 m off, `highway=service`, `covered=yes`: a car park's way under cover: walked before 10.0 m, after 0.0 m
  - 1163743986, 76 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743998, 76 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 1163743997, 92 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 23.2 m
  - 1163743996, 97 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
- **Westmead:** nothing
- **Wanderers Way:** nothing
- **Macarthur Square:** nothing

### Other ways whose edges closed (1)

Not car parks' ways: rule 1 drops these edges once rule 2 has closed the covered ways beside them, the walks they joined no longer needing them.

| way | at | m closed | tags |
|---|---|---|---|
| 437820057 | -33.77395, 150.93525 | 178.2 | "Terminus Road", `highway=service` |

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 674387756 | "Harkeith Street", `highway=service`, `tunnel=building_passage` | 0.0 | 0.0 | nothing |
| 1100968098 | `highway=service`, `tunnel=building_passage` | 41.5 | 0.0 | a car park's way under cover: walked before 41.5 m, after 0.0 m |
| 1163744848 | `highway=service`, `tunnel=building_passage` | 33.8 | 0.0 | a car park's way under cover: walked before 33.8 m, after 0.0 m |
| 246336198 | `highway=service`, `tunnel=building_passage` | 82.5 | 0.0 | a car park's way under cover: walked before 82.5 m, after 0.0 m |
| 246336197 | `highway=service`, `tunnel=building_passage` | 79.8 | 0.0 | a car park's way under cover: walked before 79.8 m, after 0.0 m |
| 1273680729 | `highway=service`, `tunnel=building_passage` | 37.2 | 0.0 | a car park's way under cover: walked before 37.2 m, after 0.0 m |
| 1531161054 | `highway=service`, `tunnel=building_passage` | 67.5 | 67.5 | nothing |
| 1308759364 | `highway=service`, `tunnel=building_passage` | 154.5 | 154.5 | nothing |
| 559755124 | `highway=service`, `tunnel=building_passage` | 19.8 | 19.8 | nothing |

## Melbourne, rule 2 (a car park's drive)

### Places where a closed link carried 300 or more a weekday (8 places, 36 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 3,709 | 3,530 | -37.82593, 144.95874 | 5, 96 m; the busiest a street of 25.2 m (under cover) | 41953800 `highway=service`, `covered=yes`, `indoor=yes` |
| 1,854 | 1,854 | -37.95835, 145.05421 | 15, 300 m; the busiest a street of 72.2 m (under cover) | 785826171 `highway=service`, `covered=yes`, `level=0` |
| 798 | 798 | -37.95909, 145.05205 | 3, 97 m; the busiest a street of 28.8 m (under cover) | 785838690 `highway=service`, `covered=yes`, `level=0` |
| 688 | 688 | -37.95966, 145.05580 | 5, 140 m; the busiest a street of 52.5 m (under cover) | 785802648 `highway=service`, `covered=yes`, `level=0` |
| 655 | 655 | -37.95898, 145.05026 | 3, 38 m; the busiest a street of 14.5 m (under cover) | 785838690 `highway=service`, `covered=yes`, `level=0` |
| 655 | 623 | -37.75618, 145.06848 | 3, 118 m; the busiest a street of 36.2 m (under cover) | 1411164955 `highway=service`, `covered=yes` |
| 327 | 81 | -37.99279, 145.17166 | 1, 5 m; the busiest a street of 4.8 m (under cover) | 1381078168 `highway=service`, `covered=yes` |
| 311 | 311 | -37.70253, 145.10229 | 1, 63 m; the busiest a street of 63.0 m (under cover) | 1116870648 `highway=service`, `covered=yes` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 1283104238 | -37.87662, 145.08290 | 102.0 | `highway=service`, `covered=yes`, `access=yes` | a car park's way under cover: walked before 204.0 m, after 0.0 m |
| 1102770744 | -37.92561, 145.13790 | 36.8 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 36.8 m, after 0.0 m |
| 785838693 | -37.95899, 145.05017 | 38.3 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 38.2 m, after 0.0 m |
| 785802648 | -37.95978, 145.05566 | 58.7 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 58.2 m, after 0.0 m |
| 785826183 | -37.95862, 145.05388 | 14.5 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 14.2 m, after 0.0 m |
| 1164610519 | -37.90188, 145.09116 | 8.6 | `highway=service`, `tunnel=building_passage` | a car park's way under cover: walked before 17.5 m, after 0.0 m |
| 810448146 | -37.95866, 145.05364 | 5.1 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 6.0 m, after 0.0 m |
| 41938292 | -37.82584, 144.95865 | 65.6 | `highway=service`, `covered=yes`, `indoor=yes` | a car park's way under cover: walked before 131.2 m, after 0.0 m |
| 785838700 | -37.95895, 145.04990 | 53.3 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 106.8 m, after 0.0 m |
| 786041741 | -37.95834, 145.05644 | 18.1 | `highway=service`, `covered=yes`, `level=0` | a car park's way under cover: walked before 36.5 m, after 0.0 m |

### Stops, stations and wharves whose nearest walking link is closed

- none

### Near the named places (within 350 m)

- **Eastland:**
  - 754803093, 0 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 46634104, 0 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 973001985, 133 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 132077864, 148 m off, `highway=service`, `tunnel=building_passage`: a car park's way under cover: walked before 32.0 m, after 0.0 m
  - 509716663, 210 m off, `highway=service`, `tunnel=yes`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 387045940, 219 m off, `highway=service`, `tunnel=yes`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
- **Doncaster:**
  - 1104771781, 173 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 988748623, 225 m off, `highway=service`, `service=parking_aisle`, `covered=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
  - 39017292, 256 m off, `highway=service`, `tunnel=yes`: a car park's way under cover: walked before 0.0 m, after 0.0 m
- **Watergardens:** nothing
- **Tanner Street:** nothing

### Other ways whose edges closed (2)

Not car parks' ways: rule 1 drops these edges once rule 2 has closed the covered ways beside them, the walks they joined no longer needing them.

| way | at | m closed | tags |
|---|---|---|---|
| 32455974 | -37.95762, 145.05411 | 22.8 | `highway=service`, `level=0` |
| 786100604 | -37.95796, 145.05683 | 48.5 | `highway=service`, `level=0` |

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 1362381022 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 15.0 | 15.0 | nothing |
| 1362381021 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 15.5 | 15.5 | nothing |
| 689027346 | "Stiebel Place", `highway=service`, `tunnel=building_passage` | 39.5 | 39.5 | nothing |
| 405464227 | "Nepean Highway", `highway=unclassified`, `tunnel=building_passage`, `sidewalk=no` | 64.2 | 64.2 | nothing |
| 1282803470 | `highway=service`, `tunnel=building_passage` | 14.5 | 14.5 | nothing |
| 132077864 | `highway=service`, `tunnel=building_passage` | 32.0 | 0.0 | a car park's way under cover: walked before 32.0 m, after 0.0 m |
