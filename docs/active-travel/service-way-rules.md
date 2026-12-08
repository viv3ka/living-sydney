# Two rules for service ways: the full tables (9 December 2026)

The measurements behind "9 December 2026: two rules for service ways" in `handoff-network.md`: rule 1 (no walking on a
service way's edge where a mapped path runs beside it, 4a54ace) measured against the fourth bakes' `city4/p`, and rule 2
(a car park's drive, 2b41c4d) measured on top of rule 1. The network step ran in scratch; nothing here is baked. "A
weekday" is the walkers M's model put on the link in the third bake (`bake14-city`) and the fourth (`bake15-city4`); a dash
is a link the model's week does not hold. Places are latitude, longitude; a way's place is the middle vertex of its line.
Sides 3 and 4 are a carriageway's two edges.

## Sydney, rule 1 (a path beside)

### Places where a closed link carried 300 or more a weekday (120 places, 290 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 1,130 | 18,088 | -33.88282, 151.20483 | 1, 67 m; the busiest a street of 66.8 m | 1468422955 "Station Pickup/Dropoff", `highway=service`, `level=1` |
| 1,598 | 12,790 | -33.88065, 151.20702 | 5, 102 m; the busiest a street of 77.5 m | 173850343 "Railway Colonnade Drive", `highway=service` |
| 1,447 | 11,584 | -33.88203, 151.20599 | 2, 148 m; the busiest a street of 9.0 m | 1116730557 "Railway Colonnade Drive", `highway=service`, `level=1` |
| 7,419 | 7,795 | -33.85925, 151.20883 | 6, 121 m; the busiest a mall of 3.2 m | 1240351987 "Circular Quay West", `highway=service` |
| 1,764 | 7,419 | -33.81862, 151.00438 | 2, 10 m; the busiest a street of 8.0 m | 526980257 "Woodhouse Lane", `highway=service`, `service=alley` |
| 6,395 | 3,359 | -33.83829, 151.20792 | 6, 249 m; the busiest a street of 27.0 m | 27375929 "Denison Street", `highway=service` |
| 5,512 | 5,512 | -33.67629, 151.30568 | 1, 47 m; the busiest a street of 47.0 m (under cover) | 674387756 "Harkeith Street", `highway=service`, `tunnel=building_passage` |
| 4,521 | 4,751 | -33.76720, 150.90596 | 7, 68 m; the busiest a street of 1.8 m | 58056680 `highway=service` |
| 974 | 4,095 | -33.82672, 151.20091 | 3, 106 m; the busiest a street of 15.0 m | 6111680 "Willoughby Road", `highway=service`, `service=alley` |
| 3,897 | 3,897 | -33.87185, 150.95743 | 7, 58 m; the busiest a street of 3.0 m | 1413600084 `highway=service` |
| 2,895 | 3,897 | -33.87089, 151.19797 | 1, 29 m; the busiest a street of 28.8 m | 708174404 `highway=service`, `level=4` |
| 3,897 | 3,897 | -33.91341, 151.16187 | 1, 1 m; the busiest a street of 1.0 m | 931640006 "Gerald Street", `highway=service` |
| 1,764 | 3,897 | -33.85860, 151.20963 | 2, 136 m; the busiest a street of 50.0 m | 784968342 "Circular Quay West", `highway=service`, `access=destination` |
| 3,530 | 3,042 | -33.88942, 151.19954 | 2, 65 m; the busiest a street of 0.2 m | 173486838 "Hart Street", `highway=service` |
| 2,260 | 3,530 | -33.79510, 151.18407 | 3, 196 m; the busiest a street of 11.8 m | 207181789 "Ferguson Lane", `highway=service` |
| 2,755 | 2,895 | -33.82070, 151.19034 | 9, 180 m; the busiest a street of 0.5 m | 475247093 `highway=service` |
| 2,895 | 2,895 | -33.83107, 151.22133 | 3, 9 m; the busiest a street of 7.2 m | 985553460 "Young Street", `highway=service` |
| 1,764 | 2,755 | -33.86522, 151.20834 | 3, 39 m; the busiest a street of 10.5 m | 152583187 "Curtin Place", `highway=service` |
| 2,622 | 486 | -33.82159, 151.19098 | 1, 2 m; the busiest a street of 1.5 m | 475247094 `highway=service` |
| 2,151 | 2,375 | -33.82762, 151.20097 | 1, 19 m; the busiest a street of 19.0 m | 6111680 "Willoughby Road", `highway=service`, `service=alley` |
| 2,047 | 2,047 | -33.88829, 151.19633 | 6, 42 m; the busiest a street of 9.5 m | 3727020 "Boundary Street", `highway=service` |
| 2,047 | 1,948 | -33.79866, 151.18077 | 7, 49 m; the busiest a street of 0.5 m | 507707784 "Thomas Lane", `highway=service`, `service=alley` |
| 1,447 | 2,047 | -33.88976, 151.24025 | 4, 25 m; the busiest a street of 12.5 m | 1384472336 "Wallis Street", `highway=service` |
| 1,679 | 1,679 | -33.87800, 151.10139 | 4, 28 m; the busiest a street of 10.0 m | 1100825703 `highway=service` |
| 1,598 | 1,447 | -33.77211, 150.84459 | 1, 14 m; the busiest a street of 13.8 m | 1012953464 `highway=service` |
| 399 | 1,598 | -33.79797, 151.18356 | 3, 15 m; the busiest a street of 4.8 m | 1112253041 `highway=service` |
| 1,521 | 1,521 | -33.88895, 151.19461 | 1, 6 m; the busiest a street of 5.8 m | 382177363 "Blackwattle Creek Lane", `highway=service` |
| 1,447 | 1,447 | -33.91837, 151.03375 | 2, 104 m; the busiest a street of 46.5 m | 173989778 "Bankstown City Plaza", `highway=service` |
| 1,447 | 1,447 | -33.76740, 150.90845 | 6, 114 m; the busiest a street of 1.2 m | 1002500737 `highway=service` |
| 1,447 | 1,311 | -33.79786, 151.18530 | 7, 81 m; the busiest a street of 14.2 m | 504331828 `highway=service` |
| 688 | 1,447 | -34.04184, 150.73529 | 3, 219 m; the busiest a street of 81.8 m | 159222951 "Queen Street", `highway=service` |
| 1,447 | 1,447 | -33.76601, 151.26694 | 2, 84 m; the busiest a street of 57.8 m | 19694952 "Green Street", `highway=service` |
| 1,247 | 1,247 | -33.91856, 151.03230 | 3, 174 m; the busiest a street of 19.0 m | 173989778 "Bankstown City Plaza", `highway=service` |
| 1,247 | 1,247 | -33.83122, 151.20181 | 1, 30 m; the busiest a street of 29.8 m | 332233691 `highway=service` |
| 1,247 | 1,130 | -33.81192, 151.00343 | 1, 28 m; the busiest a street of 27.8 m | 173040004 `highway=service` |
| 44 | 1,247 | -33.73383, 150.96339 | 2, 56 m; the busiest a street of 8.5 m | 676478233 `highway=service` |
| 1,247 | 243 | -33.91849, 151.19191 | 3, 233 m; the busiest a street of 126.5 m | 288158617 "Industry Drive", `highway=service` |
| 974 | 974 | -33.74738, 150.89952 | 1, 6 m; the busiest a street of 6.2 m | 1346726468 `highway=service` |
| 926 | 882 | -34.04216, 151.12054 | 3, 25 m; the busiest a street of 2.8 m | 151553829 "Park Lane", `highway=service` |
| 882 | 163 | -33.87961, 151.19904 | 3, 134 m; the busiest a street of 2.5 m | 173158031 "Hackett Street", `highway=service`, `service=alley` |
| 798 | 839 | -33.75803, 150.71220 | 3, 61 m; the busiest a street of 53.2 m | 46751522 "Barber Avenue", `highway=service` |
| 798 | 361 | -33.69254, 151.01915 | 3, 114 m; the busiest a street of 16.5 m | 174641642 "Allen Way", `highway=service` |
| 723 | 798 | -33.88673, 151.18933 | 6, 158 m; the busiest a street of 35.2 m | 388029206 "Manning Road", `highway=service` |
| 798 | 268 | -33.89334, 151.18295 | 2, 68 m; the busiest a street of 59.5 m | 173220778 "Stephen Street", `highway=service` |
| 760 | 486 | -33.88080, 151.19972 | 1, 39 m; the busiest a street of 38.8 m | 173158031 "Hackett Street", `highway=service`, `service=alley` |
| 760 | 760 | -34.07155, 150.80167 | 7, 42 m; the busiest a street of 25.0 m | 56397346 `highway=service` |
| 723 | 7 | -33.77011, 150.90822 | 1, 36 m; the busiest a street of 36.0 m | 58023105 "Westfield Place", `highway=service` |
| 723 | 688 | -33.91899, 151.23080 | 2, 13 m; the busiest a street of 4.5 m | 45557763 "Physics Road", `highway=service` |
| 723 | 564 | -33.75447, 151.28708 | 1, 28 m; the busiest a street of 28.0 m (under cover) | 1430519125 `highway=service`, `covered=yes`, `level=1` |
| 723 | 723 | -33.79789, 151.28580 | 1, 7 m; the busiest a street of 7.2 m | 1382157014 `highway=service` |
| 688 | 688 | -33.86407, 151.08784 | 2, 49 m; the busiest a street of 5.8 m | 677395993 `highway=service` |
| 19 | 688 | -34.07611, 150.80655 | 1, 14 m; the busiest a street of 13.5 m | 428748784 `highway=service` |
| 655 | 593 | -33.90469, 151.19327 | 2, 16 m; the busiest a street of 14.0 m | 585862509 `highway=service` |
| 623 | 655 | -34.04091, 150.73476 | 2, 1 m; the busiest a street of 1.0 m | 159222951 "Queen Street", `highway=service` |
| — | 655 | -33.86002, 151.21341 | 1, 4 m; the busiest a path of 3.5 m | 1555873660 `highway=service`, `tunnel=yes` |
| 623 | 463 | -33.87681, 151.10347 | 2, 88 m; the busiest a street of 44.0 m | 61422371 "Railway Crescent", `highway=service`, `service=alley` |
| 623 | 593 | -33.83128, 151.20671 | 1, 40 m; the busiest a street of 39.8 m | 34412150 "Cassins Avenue", `highway=service`, `service=alley` |
| 163 | 623 | -33.81989, 151.19197 | 4, 174 m; the busiest a street of 59.0 m | 203966455 "Westbourne Street", `highway=service` |
| 623 | 121 | -33.82045, 151.19310 | 1, 9 m; the busiest a street of 8.8 m | 517878042 `highway=service` |
| 623 | 537 | -33.95780, 151.14128 | 4, 36 m; the busiest a street of 11.5 m | 574886450 "Rockdale Plaza Drive", `highway=service` |
| 623 | 623 | -33.77805, 151.11916 | 2, 2 m; the busiest a street of 2.2 m | 1387919984 `highway=service` |
| 623 | 140 | -33.84834, 151.21132 | 2, 94 m; the busiest a street of 88.0 m | 23059924 "Mary Wollstonecraft Lane", `highway=service` |
| 593 | 28 | -34.03257, 151.05785 | 2, 36 m; the busiest a street of 35.5 m | 995040603 `highway=service` |
| 593 | 440 | -33.86256, 151.20853 | 3, 57 m; the busiest a street of 13.5 m (under cover) | 827973991 "Underwood Street", `highway=service`, `covered=yes` |
| 593 | 593 | -33.71684, 150.31036 | 3, 40 m; the busiest a street of 20.5 m | 858175110 "Pioneer Place", `highway=service` |
| 199 | 593 | -33.82146, 151.12274 | 4, 47 m; the busiest a street of 6.0 m | 1330855492 "College Street", `highway=service` |
| 593 | 537 | -33.83718, 151.22726 | 1, 19 m; the busiest a street of 18.8 m | 1529323405 `highway=service` |
| 564 | 564 | -33.76710, 151.26736 | 3, 78 m; the busiest a street of 38.2 m (under cover) | 1253901750 `highway=service`, `covered=yes`, `indoor=yes` |
| 537 | 537 | -33.70918, 151.10616 | 1, 4 m; the busiest a street of 3.8 m | 1110687527 "Park Lane", `highway=service`, `service=alley` |
| 511 | 537 | -33.91946, 151.03166 | 2, 2 m; the busiest a street of 1.0 m | 174344119 "Chapel Road", `highway=service` |
| 344 | 537 | -33.73288, 150.96352 | 3, 0 m; the busiest a street of 0.0 m | 656529162 `highway=service` |
| 537 | 220 | -34.02917, 150.84933 | 1, 74 m; the busiest a street of 74.0 m | 624164812 `highway=service` |
| 361 | 537 | -33.86835, 151.12914 | 5, 64 m; the busiest a street of 0.5 m | 255881953 "Thompson Lane", `highway=service` |
| 537 | 537 | -33.77325, 151.11740 | 2, 76 m; the busiest a street of 45.2 m | 1298675022 "Research Park Drive", `highway=service` |
| 511 | 537 | -33.76183, 151.28015 | 2, 10 m; the busiest a street of 8.5 m | 552243717 `highway=service` |
| 511 | 511 | -34.07476, 150.79611 | 1, 4 m; the busiest a street of 4.0 m | 712161847 `highway=service` |
| 486 | 419 | -33.81044, 151.03537 | 2, 34 m; the busiest a street of 29.0 m | 676697582 `highway=service` |
| 486 | 147 | -33.91767, 151.19087 | 2, 16 m; the busiest a street of 1.0 m | 288158617 "Industry Drive", `highway=service` |
| 419 | 486 | -33.87397, 151.12706 | 2, 18 m; the busiest a street of 8.2 m | 1093327663 `highway=service` |
| 463 | 399 | -33.73813, 151.07372 | 2, 77 m; the busiest a street of 25.8 m | 676936399 `highway=service` |
| 463 | 463 | -33.90169, 151.06523 | 1, 21 m; the busiest a street of 20.8 m | 1165317241 `highway=service` |
| 399 | 463 | -33.80184, 151.00034 | 1, 7 m; the busiest a street of 6.8 m | 1178015893 "Greenup Drive", `highway=service` |
| 463 | 440 | -33.90758, 150.86639 | 2, 28 m; the busiest a street of 13.2 m | 273899181 `highway=service` |
| 440 | 463 | -33.90215, 151.16243 | 2, 61 m; the busiest a street of 44.2 m | 174405621 `highway=service` |
| 209 | 463 | -33.89130, 151.13730 | 1, 76 m; the busiest a street of 75.8 m | 168801841 "Hardie Avenue", `highway=service` |
| 463 | 399 | -33.91866, 151.22427 | 1, 206 m; the busiest a street of 206.0 m | 383957390 "Day Lane", `highway=service`, `service=alley` |
| 463 | 379 | -33.84425, 151.24165 | 2, 9 m; the busiest a street of 8.0 m | 985684585 `highway=service` |
| 440 | 255 | -33.74453, 150.89993 | 3, 16 m; the busiest a street of 4.0 m | 902272645 `highway=service` |
| 440 | 440 | -33.78715, 150.83286 | 1, 9 m; the busiest a street of 8.8 m (under cover) | 758462361 `highway=service`, `covered=yes` |
| 440 | 419 | -33.88826, 151.18614 | 2, 26 m; the busiest a street of 20.2 m | 925006588 "Regimental Crescent", `highway=service` |
| 419 | 419 | -33.83417, 151.20679 | 2, 22 m; the busiest a street of 21.8 m | 70202006 `highway=service` |
| 419 | 268 | -33.88917, 151.18918 | 1, 180 m; the busiest a street of 180.5 m | 172718165 "Fisher Road", `highway=service` |
| 419 | 60 | -33.81941, 151.19289 | 2, 4 m; the busiest a street of 2.8 m | 844436954 "Westbourne Street", `highway=service` |
| 419 | 379 | -33.99831, 150.86540 | 2, 20 m; the busiest a street of 15.5 m | 485040008 `highway=service` |
| 419 | 399 | -33.87568, 151.17857 | 3, 23 m; the busiest a street of 20.8 m | 527221600 "Maxwell Road", `highway=service`, `service=alley` |
| 399 | 327 | -34.01637, 151.01190 | 1, 8 m; the busiest a path of 8.2 m | 676968946 `highway=service` |
| 44 | 399 | -33.81747, 151.18640 | 1, 4 m; the busiest a street of 4.5 m | 223782224 "Lanceley Place", `highway=service` |
| 243 | 379 | -33.82312, 151.20166 | 1, 0 m; the busiest a street of 0.0 m | 9873150 "Zig Zag Lane", `highway=service`, `service=alley` |
| 379 | 147 | -33.76104, 150.91359 | 1, 196 m; the busiest a street of 195.8 m | 1243644195 `highway=service` |
| 209 | 379 | -33.76590, 150.82251 | 1, 86 m; the busiest a street of 86.0 m | 391451048 "Buran Close", `highway=service` |
| 361 | 379 | -33.87063, 151.11755 | 2, 5 m; the busiest a street of 0.2 m | 1197032100 `highway=service`, `access=permissive` |
| 361 | 255 | -33.84388, 151.20686 | 2, 9 m; the busiest a street of 0.2 m | 1527991900 "Railway Avenue", `highway=service` |
| 361 | 361 | -33.78643, 151.20126 | 3, 12 m; the busiest a street of 8.5 m | 1419486479 `highway=service` |
| 361 | 344 | -33.93304, 151.18877 | 1, 50 m; the busiest a street of 50.0 m | 305824874 "Ross Smith Avenue", `highway=service` |
| 361 | 361 | -33.67923, 150.86081 | 3, 8 m; the busiest a street of 3.5 m | 235454065 `highway=service` |
| 90 | 361 | -33.92518, 151.18755 | 2, 20 m; the busiest a street of 19.8 m | 1086629360 `highway=service` |
| 361 | 361 | -33.63643, 151.33032 | 2, 18 m; the busiest a street of 8.8 m (under cover) | 1355051396 `highway=service`, `covered=yes`, `access=permissive` |
| 155 | 344 | -34.07713, 150.80775 | 2, 63 m; the busiest a street of 48.5 m | 1299156589 `highway=service` |
| 344 | 268 | -33.89026, 151.12488 | 1, 13 m; the busiest a street of 13.0 m | 30100373 `highway=service` |
| 60 | 344 | -33.87595, 151.22595 | 2, 16 m; the busiest a street of 0.2 m | 220401991 "Bayswater Road", `highway=service` |
| 344 | 282 | -33.92370, 151.24388 | 4, 18 m; the busiest a street of 5.5 m | 168807655 `highway=service` |
| 296 | 327 | -33.70209, 151.09956 | 1, 24 m; the busiest a street of 24.5 m | 310928518 `highway=service` |
| 311 | 327 | -34.06596, 150.81740 | 1, 22 m; the busiest a street of 22.0 m | 961529973 `highway=service` |
| 327 | 127 | -34.06803, 150.81470 | 3, 133 m; the busiest a street of 5.2 m | 1355596762 "Carberry Lane", `highway=service` |
| 327 | 327 | -33.86470, 151.22472 | 1, 0 m; the busiest a street of 0.5 m | 1078089789 `highway=service`, `access=destination` |
| 311 | 311 | -33.93377, 151.06792 | 3, 11 m; the busiest a street of 3.2 m | 218184060 `highway=service` |
| 127 | 311 | -33.93316, 151.18703 | 1, 15 m; the busiest a street of 14.8 m | 675907566 "Ross Smith Avenue", `highway=service` |
| 311 | 311 | -34.06824, 150.72981 | 2, 11 m; the busiest a street of 11.0 m | 565142652 `highway=service` |
| 311 | 9 | -33.75895, 150.71227 | 1, 11 m; the busiest a street of 10.8 m | 128052387 `highway=service` |
| 282 | 311 | -33.82740, 151.12656 | 1, 36 m; the busiest a street of 36.5 m | 1433999447 `highway=service` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 1422583027 | -33.80414, 151.09086 | 12.6 | `highway=service` | side 3 dropped (13.0 m, a walk 0.0 m longer at most); side 4 dropped (13.0 m, a walk 0.0 m longer at most) |
| 1111935372 | -33.86190, 151.04366 | 18.2 | `highway=service` | side 3 dropped (18.8 m, a walk 2.5 m longer at most); side 4 dropped (17.8 m, a walk 30.0 m longer at most) |
| 701878540 | -33.79479, 150.78962 | 73.5 | `highway=service` | side 3 dropped (72.8 m, a walk 6.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 305824874 | -33.93303, 151.18848 | 281.5 | "Ross Smith Avenue", `highway=service` | side 3 dropped (282.5 m, a walk 1.2 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 483788854 | -33.67708, 150.28173 | 79.6 | `highway=service` | side 3 dropped (80.2 m, a walk 0.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 10828079 | -33.82028, 151.19396 | 44.2 | `highway=service` | side 3 dropped (44.8 m, a walk 0.0 m longer at most); side 4 dropped (45.0 m, a walk 0.0 m longer at most) |
| 1015907815 | -33.93461, 151.16420 | 28.3 | `highway=service` | side 3 dropped (27.2 m, a walk 6.2 m longer at most) |
| 1562669154 | -33.76372, 151.13413 | 21.5 | `highway=service` | side 3 dropped (21.5 m, a walk 2.5 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 1424304344 | -33.86407, 151.10063 | 9.1 | "John Street", `highway=service` | side 4 dropped (9.5 m, a walk 0.0 m longer at most); side 3 kept: a longer walk without it (more than 30 m) |
| 173684588 | -33.87207, 151.13929 | 248.9 | "Dobroyd Parade", `highway=service`, `service=alley` | side 3 dropped (247.8 m, a walk 1.0 m longer at most) |

### Stops, stations and wharves whose nearest walking link is closed

- Fairfield Station, Stand B (platform, -33.87189, 150.95747): a path 0.0 m from it
- Fairfield Station, Stand C (platform, -33.87181, 150.95760): a path 0.0 m from it
- Fairfield Station, Stand D (platform, -33.87169, 150.95779): a path 0.0 m from it

### Near the named places (within 350 m)

- **Seven Hills:**
  - 246336198, 4 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a longer walk without it (more than 30 m)
  - 246336197, 25 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a station, stop or wharf on it
  - 1273680729, 29 m off, `highway=service`, `tunnel=building_passage`: side 3 kept: a station, stop or wharf on it
  - 870669755, 52 m off, `highway=service`: side 3 dropped (7.5 m, a walk 4.8 m longer at most)
  - 246336200, 56 m off, `highway=service`: side 3 kept: a longer walk without it (more than 30 m)
  - 437820059, 64 m off, `highway=service`, `tunnel=building_passage`: side 3 dropped (17.5 m, a walk 0.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 437820057, 80 m off, "Terminus Road", `highway=service`: side 4 dropped (90.2 m, a walk 0.0 m longer at most); side 3 kept: a longer walk without it (more than 30 m)
- **Harkeith Street:**
  - 674387756, 1 m off, "Harkeith Street", `highway=service`, `tunnel=building_passage`: side 3 dropped (47.0 m, a walk 16.2 m longer at most)
- **Strathfield:**
  - 187583055, 100 m off, "Churchill Avenue", `highway=service`: side 3 kept: a longer walk without it (more than 30 m)
  - 1100967786, 101 m off, `highway=service`: side 3 kept: a longer walk without it (more than 30 m)
  - 187583049, 128 m off, "Albert Road", `highway=service`, `access=yes`: side 3 kept: a longer walk without it (more than 30 m)
  - 1262291299, 252 m off, `highway=service`: side 3 dropped (46.2 m, a walk 0.5 m longer at most); side 4 dropped (44.2 m, a walk 3.0 m longer at most)
- **Westmead:** nothing
- **Wanderers Way:** nothing
- **Macarthur Square:**
  - 56413221, 12 m off, `highway=service`: side 3 dropped (62.0 m, a walk 2.2 m longer at most)
  - 184235661, 234 m off, `highway=service`: side 3 dropped (41.8 m, a walk 13.8 m longer at most)
  - 712161847, 272 m off, `highway=service`: side 3 dropped (18.5 m, a walk 4.2 m longer at most)

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule. Both are counted by nearness (street links within 3.5 m of the way), so they take in a little of the ways that meet it.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 674387756 | "Harkeith Street", `highway=service`, `tunnel=building_passage` | 47.0 | 0.0 | side 3 dropped (47.0 m, a walk 16.2 m longer at most) |
| 1100968098 | `highway=service`, `tunnel=building_passage` | 53.0 | 53.0 | nothing |
| 1163744848 | `highway=service`, `tunnel=building_passage` | 33.8 | 33.8 | nothing |
| 246336198 | `highway=service`, `tunnel=building_passage` | 94.0 | 87.0 | side 3 kept: a longer walk without it (more than 30 m) |
| 246336197 | `highway=service`, `tunnel=building_passage` | 79.8 | 79.8 | side 3 kept: a station, stop or wharf on it |
| 1273680729 | `highway=service`, `tunnel=building_passage` | 37.2 | 37.2 | side 3 kept: a station, stop or wharf on it |
| 1531161054 | `highway=service`, `tunnel=building_passage` | 73.0 | 73.0 | nothing |
| 1308759364 | `highway=service`, `tunnel=building_passage` | 165.5 | 165.5 | nothing |
| 559755124 | `highway=service`, `tunnel=building_passage` | 19.8 | 19.8 | nothing |

## Melbourne, rule 1 (a path beside)

### Places where a closed link carried 300 or more a weekday (127 places, 318 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 13,439 | 13,439 | -37.82381, 144.95613 | 2, 27 m; the busiest a street of 1.2 m | 46278049 `highway=service` |
| 9,044 | 8,607 | -37.81981, 144.96158 | 3, 24 m; the busiest a street of 10.2 m | 789941182 "Queens Bridge Street", `highway=service` |
| 7,060 | 8,191 | -37.81155, 144.96846 | 4, 73 m; the busiest a street of 0.0 m | 22930652 "Corrs Lane", `highway=service` |
| 4,751 | 5,246 | -37.69943, 144.77452 | 3, 79 m; the busiest a street of 36.5 m | 910277972 `highway=service` |
| 2,151 | 4,751 | -37.81565, 144.95981 | 2, 132 m; the busiest a street of 65.8 m | 207460361 "New Chancery Lane", `highway=service` |
| 4,751 | 4,751 | -38.10034, 145.28133 | 1, 0 m; the busiest a street of 0.5 m | 1296971783 `highway=service` |
| 4,095 | 1,187 | -37.82192, 144.95825 | 4, 181 m; the busiest a street of 119.8 m | 24590330 `highway=service` |
| 623 | 3,197 | -37.77330, 144.88756 | 3, 197 m; the busiest a street of 105.5 m | 515110222 `highway=service` |
| 2,375 | 1,598 | -37.82521, 144.95992 | 4, 177 m; the busiest a street of 5.5 m (under cover) | 671543995 "Hannah Street", `highway=service`, `service=alley`, `covered=yes` |
| 2,375 | 1,854 | -37.82661, 144.99684 | 1, 0 m; the busiest a street of 0.0 m | 227167958 `highway=service` |
| 2,260 | 2,047 | -37.81202, 144.97168 | 2, 67 m; the busiest a street of 33.2 m | 52062251 "McIlwraith Place", `highway=service` |
| 2,047 | 2,047 | -37.76578, 144.73817 | 1, 82 m; the busiest a street of 81.8 m | 707209932 `highway=service` |
| 399 | 1,854 | -37.81375, 144.94458 | 1, 0 m; the busiest a street of 0.0 m | 1246199947 `highway=service` |
| 1,679 | 1,854 | -37.82512, 144.94954 | 3, 17 m; the busiest a street of 0.2 m | 789724284 `highway=service` |
| 1,854 | 1,854 | -37.79443, 144.94901 | 9, 127 m; the busiest a street of 6.8 m | 965485782 `highway=service` |
| 1,679 | 1,764 | -37.65295, 145.01849 | 2, 193 m; the busiest a street of 96.5 m | 161307590 `highway=service` |
| 1,598 | 1,311 | -37.77522, 144.96309 | 1, 8 m; the busiest a path of 7.8 m | 1513037666 `highway=service` |
| 1,598 | 1,311 | -37.80080, 144.98445 | 3, 13 m; the busiest a street of 4.8 m | 1290422077 `highway=service` |
| 1,521 | 1,311 | -37.86972, 145.24211 | 10, 152 m; the busiest a street of 10.0 m | 130278017 `highway=service` |
| 1,311 | 1,377 | -37.86426, 145.02823 | 1, 16 m; the busiest a street of 16.0 m | 165798070 "Evandale Road", `highway=service` |
| 1,311 | 1,311 | -37.78854, 144.83356 | 3, 16 m; the busiest a street of 4.5 m | 734645497 `highway=service` |
| 1,247 | 180 | -37.88336, 144.69980 | 2, 2 m; the busiest a street of 1.0 m | 139961378 `highway=service` |
| 1,187 | 1,187 | -37.78616, 144.83292 | 6, 94 m; the busiest a street of 42.8 m | 1323103801 "Clarke Street", `highway=service`, `service=alley` |
| 1,187 | 1,130 | -38.01759, 145.27066 | 4, 48 m; the busiest a street of 42.5 m | 663053019 `highway=service` |
| 926 | 1,130 | -37.82277, 145.03705 | 1, 9 m; the busiest a street of 8.8 m | 76333756 "Serpells Lane", `highway=service` |
| 511 | 1,075 | -38.03820, 145.34492 | 1, 0 m; the busiest a street of 0.0 m | 64727651 `highway=service` |
| 34 | 1,023 | -37.73916, 144.99976 | 2, 0 m; the busiest a street of 0.0 m | 840380477 `highway=service`, `covered=no` |
| 327 | 1,023 | -37.74223, 145.02777 | 3, 180 m; the busiest a street of 22.2 m | 105136827 `highway=service` |
| 974 | 688 | -37.76306, 145.16907 | 5, 38 m; the busiest a street of 9.0 m | 1316060853 `highway=service` |
| 926 | 974 | -37.95722, 145.04915 | 2, 23 m; the busiest a street of 0.0 m | 322793775 `highway=service` |
| 974 | 974 | -37.75765, 145.05940 | 2, 31 m; the busiest a street of 20.8 m | 1186664857 `highway=service`, `access=permissive` |
| 926 | 926 | -37.84307, 144.93181 | 3, 84 m; the busiest a street of 11.2 m | 970646396 `highway=service`, `access=customers` |
| 723 | 926 | -37.80568, 144.98532 | 2, 30 m; the busiest a street of 22.5 m | 1153111399 "Cambridge Street", `highway=service` |
| 926 | 688 | -37.81583, 145.19171 | 2, 1 m; the busiest a street of 0.2 m | 145889154 `highway=service` |
| 926 | 344 | -37.74036, 145.03194 | 2, 79 m; the busiest a street of 31.2 m | 434341678 `highway=service` |
| 882 | 882 | -37.90924, 145.35553 | 2, 54 m; the busiest a street of 29.8 m | 173382465 `highway=service` |
| 839 | 839 | -37.80875, 144.95920 | 1, 22 m; the busiest a street of 21.5 m | 315239269 "Benz Lane", `highway=service`, `service=alley` |
| 839 | 798 | -37.85588, 145.18320 | 2, 60 m; the busiest a street of 46.0 m | 28064076 `highway=service` |
| 839 | 133 | -37.81978, 144.97903 | 1, 0 m; the busiest a street of 0.0 m | 24531277 "Tennis Centre Access Road", `highway=service` |
| 839 | 537 | -37.76698, 145.00139 | 2, 89 m; the busiest a street of 43.8 m | 788074213 `highway=service` |
| 655 | 798 | -37.73002, 144.74397 | 2, 88 m; the busiest a street of 27.5 m | 61373417 `highway=service` |
| 419 | 798 | -38.02194, 145.30396 | 11, 172 m; the busiest a street of 0.2 m | 141183777 `highway=service` |
| 688 | 798 | -37.74103, 145.02872 | 4, 132 m; the busiest a street of 74.2 m | 105136837 `highway=service` |
| 760 | 760 | -37.79061, 145.09532 | 1, 20 m; the busiest a street of 20.0 m | 740636491 "Centre Way", `highway=service` |
| 760 | 623 | -38.01952, 145.30287 | 2, 51 m; the busiest a street of 46.8 m | 135847997 `highway=service` |
| 723 | 688 | -37.87175, 144.77602 | 1, 38 m; the busiest a street of 37.5 m | 975704539 `highway=service` |
| 723 | 27 | -37.70013, 144.77681 | 3, 80 m; the busiest a street of 72.2 m | 1083155583 `highway=service` |
| 723 | 655 | -37.87440, 144.68054 | 6, 386 m; the busiest a street of 133.2 m | 506870778 `highway=service` |
| 463 | 723 | -37.91920, 145.23616 | 2, 39 m; the busiest a street of 27.0 m | 25740743 `highway=service` |
| 379 | 723 | -37.76589, 145.04567 | 6, 61 m; the busiest a street of 0.2 m | 109352640 `highway=service` |
| 688 | 688 | -37.83640, 144.69345 | 1, 43 m; the busiest a street of 43.0 m | 705306839 `highway=service` |
| 688 | 40 | -37.78298, 145.27039 | 2, 118 m; the busiest a street of 113.2 m | 1501276683 `highway=service` |
| 688 | 379 | -37.82767, 144.99161 | 8, 158 m; the busiest a street of 28.0 m | 196949935 `highway=service` |
| 296 | 688 | -38.01926, 145.30666 | 12, 369 m; the busiest a street of 0.0 m | 1355117149 `highway=service` |
| 688 | 163 | -37.69687, 145.05804 | 3, 80 m; the busiest a street of 5.5 m | 254459746 "Dennison Mall", `highway=service` |
| 327 | 655 | -37.82466, 144.94327 | 6, 208 m; the busiest a street of 20.2 m | 975397201 `highway=service` |
| 655 | 81 | -37.77558, 144.92181 | 6, 222 m; the busiest a street of 18.8 m | 8931248 "The Crescent", `highway=service` |
| 655 | 655 | -37.81832, 145.19128 | 1, 16 m; the busiest a street of 16.0 m | 346683957 `highway=service` |
| 623 | 344 | -37.87429, 144.67908 | 2, 44 m; the busiest a street of 43.2 m | 506871099 `highway=service` |
| 623 | 57 | -37.78420, 144.94852 | 1, 54 m; the busiest a street of 54.2 m | 37520770 `highway=service` |
| 593 | 593 | -37.77682, 144.82480 | 2, 67 m; the busiest a street of 64.8 m | 24673397 `highway=service` |
| 419 | 593 | -37.81590, 145.22122 | 7, 97 m; the busiest a street of 50.8 m | 1020175939 `highway=service` |
| 537 | 593 | -38.02060, 145.30486 | 3, 30 m; the busiest a street of 0.0 m | 135859721 `highway=service` |
| 537 | 564 | -37.81247, 144.93625 | 2, 7 m; the busiest a street of 6.8 m | 56724469 `highway=service` |
| 344 | 564 | -37.63885, 144.93153 | 2, 96 m; the busiest a street of 25.2 m | 663106668 `highway=service` |
| 564 | 511 | -37.80114, 144.98288 | 2, 6 m; the busiest a street of 3.0 m | 663070501 `highway=service` |
| 537 | 282 | -37.82501, 144.94492 | 1, 70 m; the busiest a street of 70.5 m | 984811442 `highway=service` |
| 537 | 537 | -38.05331, 145.11690 | 2, 19 m; the busiest a street of 0.2 m | 1411767195 `highway=service` |
| 537 | 486 | -37.71897, 145.13811 | 1, 33 m; the busiest a street of 33.0 m | 177262692 `highway=service` |
| 537 | 537 | -37.84904, 145.22617 | 2, 22 m; the busiest a street of 18.2 m | 44161714 `highway=service` |
| 511 | 537 | -37.72458, 145.02777 | 1, 30 m; the busiest a street of 30.2 m | 1343905956 `highway=service` |
| 511 | 463 | -37.80494, 144.94818 | 1, 14 m; the busiest a street of 14.2 m | 893662865 "Victoria Street", `highway=service` |
| 511 | 511 | -37.75452, 144.91739 | 1, 41 m; the busiest a street of 41.2 m | 1576019931 `highway=service` |
| 486 | 511 | -37.88734, 145.08269 | 2, 134 m; the busiest a street of 65.8 m | 787418348 "Capital Avenue", `highway=service` |
| 511 | 361 | -37.87568, 145.04802 | 1, 14 m; the busiest a street of 14.0 m (under cover) | 1057680771 `highway=service`, `covered=yes` |
| 486 | 419 | -37.78194, 144.95734 | 1, 6 m; the busiest a street of 5.5 m | 189295683 "Old Poplar Road", `highway=service` |
| 486 | 440 | -37.87013, 145.24336 | 2, 7 m; the busiest a street of 0.2 m | 5399069 "Capital City Boulevard", `highway=service` |
| 486 | 379 | -37.80626, 145.03015 | 1, 6 m; the busiest a path of 6.0 m | 663073168 `highway=service`, `level=1` |
| 486 | 486 | -37.98144, 145.06558 | 1, 1 m; the busiest a street of 1.2 m | 1029160536 `highway=service` |
| 220 | 463 | -37.69582, 144.77266 | 5, 73 m; the busiest a street of 33.8 m | 274206148 `highway=service` |
| 463 | 0 | -37.87679, 144.67833 | 4, 55 m; the busiest a street of 36.5 m | 967464260 `highway=service`, `covered=no` |
| 463 | 463 | -37.70908, 144.88560 | 1, 18 m; the busiest a street of 18.5 m | 26786556 `highway=service` |
| 85 | 463 | -37.77534, 144.89120 | 3, 28 m; the busiest a street of 0.2 m | 136243579 `highway=service` |
| 463 | 440 | -37.67430, 145.15895 | 1, 0 m; the busiest a street of 0.0 m | 674841123 `highway=service` |
| 121 | 463 | -37.74538, 144.99831 | 4, 72 m; the busiest a street of 37.8 m | 834093648 `highway=service` |
| 463 | 463 | -37.85183, 145.04805 | 1, 0 m; the busiest a street of 0.0 m | 616568288 `highway=service` |
| 255 | 440 | -37.78744, 144.95073 | 1, 1 m; the busiest a street of 1.2 m | 42186166 `highway=service` |
| 440 | 440 | -37.71348, 144.88806 | 2, 62 m; the busiest a street of 24.8 m | 17013167 `highway=service` |
| 440 | 399 | -37.97757, 145.26041 | 1, 69 m; the busiest a street of 69.2 m | 52955393 `highway=service` |
| 440 | 311 | -38.02248, 145.30090 | 4, 41 m; the busiest a street of 5.5 m | 1350082724 "Princes Highway", `highway=service` |
| 440 | 419 | -37.76938, 145.00099 | 1, 23 m; the busiest a street of 23.0 m | 128894949 `highway=service` |
| 60 | 419 | -37.87487, 144.68240 | 5, 70 m; the busiest a street of 0.2 m | 663072754 `highway=service` |
| 31 | 419 | -37.77280, 144.92064 | 3, 221 m; the busiest a street of 111.0 m | 8931248 "The Crescent", `highway=service` |
| 419 | 419 | -37.85041, 145.09789 | 1, 23 m; the busiest a street of 23.2 m | 1546029334 `highway=service`, `access=customers` |
| 0 | 419 | -37.87644, 145.12804 | 2, 27 m; the busiest a street of 18.2 m | 32056436 `highway=service` |
| 31 | 419 | -37.86800, 145.24361 | 2, 54 m; the busiest a street of 53.8 m | 130275571 "Melbourne Street North", `highway=service` |
| 419 | 379 | -38.02455, 145.30377 | 2, 9 m; the busiest a street of 5.0 m | 1350082722 "Princes Highway", `highway=service` |
| 419 | 379 | -38.02354, 145.30237 | 1, 328 m; the busiest a street of 327.8 m | 34744313 "Princes Highway", `highway=service` |
| 419 | 189 | -37.86799, 144.98648 | 2, 21 m; the busiest a street of 3.0 m | 105689898 `highway=service` |
| 399 | 268 | -37.90492, 145.14258 | 1, 72 m; the busiest a street of 71.5 m | 274716109 `highway=service` |
| 361 | 379 | -37.78541, 144.95364 | 1, 54 m; the busiest a street of 53.8 m | 1111951608 `highway=service` |
| 85 | 379 | -37.76826, 144.92319 | 2, 114 m; the busiest a street of 57.2 m | 8742524 "Penny Lane", `highway=service` |
| 379 | 379 | -37.68511, 145.13649 | 1, 16 m; the busiest a street of 15.8 m | 372942742 `highway=service` |
| 379 | 379 | -37.75787, 145.31294 | 5, 47 m; the busiest a street of 11.8 m | 1515706546 `highway=service` |
| 379 | 344 | -37.85749, 145.02405 | 1, 12 m; the busiest a street of 12.5 m | 51632490 `highway=service` |
| 361 | 344 | -37.80526, 144.89957 | 1, 1 m; the busiest a street of 0.8 m | 630442680 `highway=service` |
| 361 | 296 | -37.78740, 144.90617 | 2, 16 m; the busiest a street of 15.2 m | 1023300147 `highway=service` |
| 180 | 361 | -37.87782, 145.09109 | 2, 13 m; the busiest a path of 7.2 m | 568371888 `highway=service` |
| 327 | 361 | -37.76190, 145.16730 | 2, 16 m; the busiest a street of 9.0 m | 197889969 `highway=service` |
| 361 | 361 | -37.97583, 145.26001 | 4, 52 m; the busiest a street of 22.5 m | 1365444185 `highway=service` |
| 189 | 361 | -38.02201, 145.30730 | 1, 45 m; the busiest a street of 45.2 m | 49654913 `highway=service` |
| 344 | 231 | -37.63996, 144.93166 | 2, 16 m; the busiest a street of 15.5 m | 58038690 `highway=service` |
| 344 | 268 | -37.78833, 144.90643 | 1, 10 m; the busiest a path of 9.5 m | 93422765 `highway=service` |
| 344 | 140 | -38.14213, 145.13000 | 1, 68 m; the busiest a street of 67.5 m | 32742494 `highway=service` |
| 344 | 344 | -38.02094, 145.29881 | 2, 9 m; the busiest a street of 8.8 m | 1350082725 "Princes Highway", `highway=service` |
| 344 | 147 | -38.01947, 145.30522 | 2, 55 m; the busiest a street of 28.5 m | 1355117147 `highway=service` |
| 296 | 344 | -38.01604, 145.30428 | 1, 27 m; the busiest a street of 27.2 m | 1136928229 `highway=service` |
| 282 | 344 | -37.70201, 145.05571 | 4, 45 m; the busiest a street of 6.8 m | 317070812 `highway=service` |
| 344 | 344 | -37.76010, 145.07480 | 2, 22 m; the busiest a street of 2.2 m | 296899526 `highway=service`, `access=customers` |
| 327 | 327 | -37.86745, 144.90529 | 2, 111 m; the busiest a street of 0.2 m | 762586102 `highway=service` |
| 327 | 311 | -37.78743, 145.12640 | 1, 2 m; the busiest a street of 1.8 m | 115809370 `highway=service` |
| 268 | 327 | -37.82060, 145.14058 | 1, 76 m; the busiest a street of 76.0 m | 45105184 "Thiele Court", `highway=service`, `service=alley` |
| 327 | 327 | -37.98527, 145.03481 | 1, 36 m; the busiest a street of 36.0 m | 132599285 "East Concourse", `highway=service` |
| 311 | 282 | -37.76027, 144.81670 | 1, 0 m; the busiest a street of 0.0 m | 194024380 `highway=service` |
| 311 | 171 | -37.71040, 144.90285 | 1, 42 m; the busiest a street of 41.8 m | 24690203 `highway=service` |
| 311 | 311 | -37.95482, 145.07770 | 2, 39 m; the busiest a street of 39.0 m | 1410427708 `highway=service` |
| 311 | 311 | -37.61586, 145.12506 | 2, 7 m; the busiest a street of 3.2 m | 1040694299 `highway=service` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 641829745 | -38.12567, 145.35416 | 33.6 | "Galveston Road", `highway=service` | side 3 dropped (34.2 m, a walk 2.0 m longer at most); side 4 dropped (33.2 m, a walk 2.2 m longer at most) |
| 977759310 | -37.78641, 144.99412 | 58.2 | "Queens Parade", `highway=service` | side 3 dropped (58.5 m, a walk 29.8 m longer at most) |
| 363873723 | -37.69646, 144.77799 | 98.8 | `highway=service` | side 3 dropped (98.5 m, a walk 13.8 m longer at most) |
| 181744560 | -38.00415, 145.26701 | 221.8 | "Spring Square", `highway=service` | side 3 dropped (224.2 m, a walk 5.0 m longer at most); side 4 kept: a longer walk without it (39.5 m) |
| 54447800 | -38.02407, 145.32652 | 114.2 | "Timbarra Way", `highway=service` | side 3 dropped (114.5 m, a walk 10.0 m longer at most); side 4 dropped (114.0 m, a walk 23.2 m longer at most) |
| 108712169 | -37.63896, 145.08591 | 144.4 | `highway=service` | side 3 dropped (143.2 m, a walk 10.0 m longer at most) |
| 1363458216 | -37.81584, 144.99293 | 6.5 | `highway=service` | side 3 dropped (7.0 m, a walk 0.0 m longer at most); side 4 dropped (7.2 m, a walk 0.0 m longer at most) |
| 1034008800 | -37.64733, 145.05418 | 211.6 | `highway=service` | side 3 dropped (213.2 m, a walk 0.0 m longer at most); side 4 dropped (210.5 m, a walk 0.0 m longer at most) |
| 11484358 | -37.85950, 145.19781 | 45.7 | `highway=service` | side 3 dropped (46.2 m, a walk 0.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m) |
| 295780720 | -37.60827, 145.10675 | 42.4 | "Cormorant Close", `highway=service` | side 4 dropped (42.8 m, a walk 0.0 m longer at most); side 3 kept: a longer walk without it (more than 30 m) |

### Stops, stations and wharves whose nearest walking link is closed

- Train Replacement Bus Stop (platform, -37.95704, 145.04912): a path 0.0 m from it
- Union Road (platform, -37.64222, 144.94366): a path 0.0 m from it
- Freight Drive (platform, -37.64469, 144.95996): a path 0.0 m from it
- Reynolds Road/Andersons Creek Road (platform, -37.76537, 145.17247): a path 0.0 m from it
- Craigieburn Station/Walters Street (Bay C) (platform, -37.60084, 144.94353): a path 1.4 m from it
- Chelsea Station/Station Street (Bay A) (platform, -38.05333, 145.11683): a path 0.0 m from it
- Platform 2 (platform, -37.81097, 144.97308): a street 1.9 m from it

### Near the named places (within 350 m)

- **Eastland:**
  - 1110929396, 65 m off, `highway=service`: side 3 dropped (10.2 m, a walk 0.0 m longer at most)
  - 110376676, 165 m off, `highway=service`: side 3 kept: a longer walk without it (more than 30 m)
  - 980784843, 226 m off, `highway=service`: side 3 dropped (20.0 m, a walk 11.2 m longer at most)
- **Doncaster:**
  - 190863083, 21 m off, `highway=service`: side 3 kept: a longer walk without it (more than 30 m)
  - 1491449012, 22 m off, `highway=service`: side 3 dropped (41.8 m, a walk 2.0 m longer at most)
  - 115809370, 251 m off, `highway=service`: side 3 dropped (42.5 m, a walk 25.8 m longer at most)
  - 39017298, 260 m off, `highway=service`: side 3 dropped (4.8 m, a walk 0.0 m longer at most); side 4 dropped (4.8 m, a walk 0.0 m longer at most)
  - 894091449, 337 m off, `highway=service`: side 3 dropped (83.5 m, a walk 2.8 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
- **Watergardens:**
  - 630920935, 29 m off, `highway=service`: side 3 dropped (110.5 m, a walk 3.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 910277972, 29 m off, `highway=service`: side 3 dropped (36.5 m, a walk 3.0 m longer at most); side 4 dropped (36.8 m, a walk 22.8 m longer at most)
  - 398278225, 38 m off, "Station Street", `highway=service`: side 3 dropped (85.2 m, a walk 4.2 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 47531893, 65 m off, `highway=service`: side 3 dropped (110.8 m, a walk 15.0 m longer at most)
  - 1083155583, 136 m off, `highway=service`: side 3 dropped (80.0 m, a walk 2.5 m longer at most); side 4 dropped (80.0 m, a walk 12.5 m longer at most)
  - 47532352, 216 m off, `highway=service`: side 3 dropped (128.0 m, a walk 0.8 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 47411312, 241 m off, `highway=service`: side 3 dropped (34.8 m, a walk 0.0 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 274206131, 294 m off, `highway=service`: side 3 dropped (139.0 m, a walk 5.8 m longer at most); side 4 kept: a longer walk without it (more than 30 m)
  - 1083155591, 306 m off, `highway=service`: side 3 dropped (31.8 m, a walk 2.0 m longer at most)
  - 274206134, 334 m off, `highway=service`: side 3 dropped (48.2 m, a walk 9.8 m longer at most)
  - 60638805, 337 m off, `highway=service`: side 3 dropped (25.2 m, a walk 3.8 m longer at most)
  - 307248424, 337 m off, `highway=service`: side 3 dropped (21.5 m, a walk 14.0 m longer at most)
- **Tanner Street:**
  - 366754633, 60 m off, "Tennyson Street", `highway=service`: side 3 kept: a longer walk without it (more than 30 m); side 4 kept: a longer walk without it (more than 30 m)
  - 1434716710, 288 m off, `highway=service`: side 3 dropped (42.5 m, a walk 0.0 m longer at most); side 4 dropped (42.0 m, a walk 1.5 m longer at most)

### The passages the earlier round left open

Metres of the way's edges walked (both sides), before and after the rule. Both are counted by nearness (street links within 3.5 m of the way), so they take in a little of the ways that meet it.

| way | tags | edge walked before, m | after | what the rule did |
|---|---|---|---|---|
| 1362381022 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 24.0 | 24.0 | nothing |
| 1362381021 | `highway=service`, `tunnel=building_passage`, `foot=yes` | 24.5 | 24.5 | nothing |
| 689027346 | "Stiebel Place", `highway=service`, `tunnel=building_passage` | 44.0 | 44.0 | nothing |
| 405464227 | "Nepean Highway", `highway=unclassified`, `tunnel=building_passage`, `sidewalk=no` | 64.2 | 64.2 | nothing |
| 1282803470 | `highway=service`, `tunnel=building_passage` | 14.5 | 14.5 | nothing |
| 132077864 | `highway=service`, `tunnel=building_passage` | 32.0 | 32.0 | nothing |

## Sydney, rule 2 (a car park's drive)

### Places where a closed link carried 300 or more a weekday (9 places, 26 links)

Links closed within 100 m of the busiest are counted with it. The way is the one the busiest link lies on: the run's own record of it where the link is still ridden (rule 2), else the nearest service way (rule 1 closes only service ways' edges and the connectors to them).

| a weekday, third bake | fourth | at | links closed there | the way |
|---|---|---|---|---|
| 5,792 | 6,086 | -33.87266, 151.09264 | 6, 91 m; the busiest a street of 15.5 m (under cover) | 1163744848 `highway=service`, `tunnel=building_passage` |
| 3,897 | 4,095 | -33.89277, 151.24585 | 1, 92 m; the busiest a street of 91.8 m (under cover) | 732571471 `highway=service`, `covered=yes` |
| 2,375 | 2,375 | -33.76705, 151.26711 | 3, 43 m; the busiest a street of 1.5 m (under cover) | 537048579 `highway=service`, `covered=yes`, `indoor=yes` |
| 1,075 | 2,260 | -33.77312, 150.93674 | 7, 224 m; the busiest a street of 11.0 m (under cover) | 246336198 `highway=service`, `tunnel=building_passage` |
| 1,075 | 1,187 | -33.77398, 150.93587 | 2, 16 m; the busiest a street of 0.5 m | 437820057 "Terminus Road", `highway=service` |
| 1,130 | 1,075 | -33.93338, 151.18150 | 1, 20 m; the busiest a street of 19.5 m (under cover) | 1017644133 "Fourth Street", `highway=service`, `covered=yes` |
| 623 | 623 | -33.90588, 151.12766 | 2, 21 m; the busiest a street of 15.2 m (under cover) | 1206590163 `highway=service`, `covered=yes` |
| 327 | 593 | -33.72993, 151.00752 | 2, 160 m; the busiest a street of 80.8 m (under cover) | 15276229 `highway=service`, `covered=yes` |
| 327 | 327 | -33.84408, 151.21715 | 2, 3 m; the busiest a street of 1.2 m (under cover) | 1534465892 `highway=service`, `covered=yes` |

### Ten at random

| way | at (its middle) | m | tags | what the rule did |
|---|---|---|---|---|
| 1273680729 | -33.77390, 150.93608 | 36.4 | `highway=service`, `tunnel=building_passage` | a car park's way under cover: walked before 37.2 m, after 0.0 m |
| 1163743990 | -33.87272, 151.09280 | 8.3 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 8.2 m, after 0.0 m |
| 1015812461 | -33.93604, 151.16441 | 42.0 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 40.2 m, after 0.0 m |
| 732571471 | -33.89279, 151.24593 | 86.7 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 91.8 m, after 0.0 m |
| 963994339 | -33.87861, 151.24315 | 76.7 | `highway=service`, `tunnel=building_passage`, `covered=yes`, `access=customers` | a car park's way under cover: walked before 80.5 m, after 0.0 m |
| 1163744848 | -33.87268, 151.09264 | 16.9 | `highway=service`, `tunnel=building_passage` | a car park's way under cover: walked before 33.8 m, after 0.0 m |
| 1100968098 | -33.87242, 151.09263 | 20.8 | `highway=service`, `tunnel=building_passage` | a car park's way under cover: walked before 41.5 m, after 0.0 m |
| 15276229 | -33.73011, 151.00737 | 89.1 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 178.8 m, after 0.0 m |
| 870653516 | -33.77542, 151.11036 | 36.2 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 72.5 m, after 0.0 m |
| 980157102 | -33.72958, 151.00773 | 13.2 | `highway=service`, `covered=yes` | a car park's way under cover: walked before 14.5 m, after 0.0 m |

### Stops, stations and wharves whose nearest walking link is closed

- Seven Hills Station, Stand A (platform, -33.77372, 150.93632): a street 1.8 m from it
- Warringah Mall, Green St (platform, -33.76706, 151.26709): a street 0.8 m from it
- Seven Hills Station, Stand B (platform, -33.77332, 150.93627): a street 2.0 m from it

### Near the named places (within 350 m)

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
  - 437820057, 80 m off, "Terminus Road", `highway=service`: not a car park's way: 88.0 m of its edges closed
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
| 437820057 | -33.77395, 150.93525 | 88.0 | "Terminus Road", `highway=service` |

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
| 1057850769 | -37.70284, 145.10098 | 9.5 | `highway=service` |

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
