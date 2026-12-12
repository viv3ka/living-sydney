# Walking along carriageways and tracks in the live bake28: the worst links

Measured on 12 December 2026 by workstream N (the network) on the live cities (city16 from 6ab09fa, bake28's weeks), read from a clone of M's `bake28-live`. People-km a weekday = walkers a weekday on the link (its `w` volume) times its length (for tracks, the length along the track). `w` is the OpenStreetMap way the link is matched to; `u` the link's id in its p tile. Scripts: `$SP/n35/load35.py`, `cw35.py`, `cw36.py`, `tables35.py`.

## Sydney

### Edge walked where a sidewalk tag says no footpath on that side, with a footpath alongside (a fault): 10374 links, 49,310 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 634 | 11,025 | 58 | York Lane | w1285106463 | 6 | left | no | -33.865916, 151.205302 | -1_0, u581629862 |
| 598 | 8,191 | 73 | (unnamed) | w338902448 | 6 | left | no | -33.872356, 151.206431 | -1_-1, u1754718875 |
| 408 | 6,719 | 61 | Talavera Road | w1513448057 | 3 | right | no | -33.774544, 151.120266 | -9_10, u193561785 |
| 331 | 4,992 | 66 | Hickson Road | w1068769830 | 4 | left | no | -33.861657, 151.202828 | -1_0, u199893685 |
| 316 | 4,303 | 74 | Railway Parade | w333556996 | 3 | left | no | -33.968603, 151.104713 | -10_-12, u1898073754 |
| 288 | 8,607 | 34 | Day Street | w196473786 | 3 | left | no | -33.874254, 151.203286 | -1_-1, u1449818987 |
| 269 | 3,197 | 84 | Railway Parade | w338586989 | 3 | left | no | -33.968654, 151.105504 | -10_-12, u1097411176 |
| 256 | 926 | 276 | Church Street | w173000759 | 5 | right | no | -33.857999, 151.039561 | -16_1, u800943997 |
| 248 | 723 | 343 | Park Parade | w48749591 | 4 | right | no | -33.811417, 150.993414 | -20_6, u1310613500 |
| 248 | 723 | 343 | Park Parade | w48749591 | 4 | right | no | -33.814001, 150.995428 | -20_6, u1168490382 |

### Edge walked where a sidewalk tag says no footpath on that side, with no footpath alongside (legitimate, at a cost): 15552 links, 48,394 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 1,023 | 6,395 | 160 | Railway Lane | w173141665 | 5 | left | no | -33.898432, 151.180132 | -3_-4, u318494799 |
| 595 | 5,792 | 103 | York Lane | w179724734 | 6 | right | no | -33.867192, 151.205479 | -1_0, u598680499 |
| 488 | 4,751 | 103 | York Lane | w179724734 | 6 | left | no | -33.867194, 151.205453 | -1_0, u2100472219 |
| 421 | 9,044 | 46 | York Lane | w1285106463 | 6 | left | no | -33.866382, 151.205366 | -1_0, u898677976 |
| 408 | 2,895 | 141 | Darling Drive | w339061900 | 4 | left | no | -33.879782, 151.201478 | -1_-2, u136092013 |
| 323 | 2,755 | 117 | Railway Parade | w338586989 | 3 | left | no | -33.968658, 151.107234 | -10_-12, u710203503 |
| 258 | 5,512 | 47 | York Lane | w1285106463 | 6 | right | no | -33.866385, 151.205341 | -1_0, u1302068483 |
| 256 | 4,992 | 51 | Eveleigh Street | w3726784 | 5 | left | no | -33.891256, 151.198723 | -1_-3, u518795528 |
| 248 | 3,530 | 70 | Railway Parade | w338586989 | 3 | left | no | -33.968659, 151.106272 | -10_-12, u1538063221 |
| 242 | 1,447 | 167 | Railway Parade | w382645670 | 3 | left | no | -33.969135, 151.121180 | -9_-12, u1277218422 |

### Edge of a service road with no sidewalk tag, with a footpath alongside (a fault): 16563 links, 36,808 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 1,692 | 12,172 | 139 | Railway Colonnade Drive | w228775945 | 6 | right | none | -33.881491, 151.206451 | -1_-2, u1309261145 |
| 1,089 | 7,795 | 140 | Railway Colonnade Drive | w228775945 | 6 | left | none | -33.881505, 151.206471 | -1_-2, u1136533004 |
| 898 | 11,584 | 78 | Railway Colonnade Drive | w173850343 | 6 | left | none | -33.880645, 151.207009 | -1_-2, u2056237108 |
| 677 | 20,985 | 32 | (unnamed) | w449133887 | 6 | left | none | -33.797795, 151.181478 | -3_7, u1962197048 |
| 654 | 6,086 | 108 | Ferguson Lane | w207181789 | 6 | right | none | -33.795297, 151.183466 | -3_8, u2086500793 |
| 608 | 7,795 | 78 | Railway Colonnade Drive | w173850343 | 6 | right | none | -33.880654, 151.207034 | -1_-2, u1457154154 |
| 551 | 19,007 | 29 | Station Pickup/Dropoff | w784391848 | 6 | left | none | -33.882247, 151.205847 | -1_-2, u1499016773 |
| 451 | 20,985 | 22 | (unnamed) | w504331339 | 6 | left | none | -33.797695, 151.181266 | -3_7, u1141343779 |
| 340 | 5,792 | 59 | Circular Quay West | w784968342 | 6 | left | none | -33.859123, 151.209518 | 0_1, u2069487104 |
| 313 | 3,897 | 80 | Reserve Road | w203966457 | 6 | right | none | -33.819673, 151.189549 | -2_5, u522714127 |

### Edge of a service road with no sidewalk tag, with no footpath alongside (legitimate, at a cost): 97272 links, 203,766 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 636 | 2,260 | 281 | Cowdery Lane | w19236994 | 6 | right | none | -33.871463, 151.096844 | -11_-1, u1877315662 |
| 604 | 14,122 | 43 | (unnamed) | w1512103073 | 6 | left | none | -33.798101, 151.181879 | -3_7, u1700733717 |
| 603 | 2,375 | 254 | (unnamed) | w663146167 | 6 | left | none | -33.854724, 151.076390 | -13_1, u1984888286 |
| 580 | 5,246 | 110 | Grosvenor Lane (alley) | w944146791 | 6 | left | none | -33.891524, 151.249080 | 3_-3, u1709545591 |
| 549 | 9,503 | 58 | Brougham Lane (alley) | w247989968 | 6 | right | none | -33.874790, 151.221809 | 1_-1, u885889856 |
| 517 | 6,719 | 77 | Druitt Place (alley) | w3987252 | 6 | left | none | -33.872461, 151.204567 | -1_-1, u1847979698 |
| 497 | 1,764 | 282 | Cowdery Lane | w19236994 | 6 | left | none | -33.871484, 151.096839 | -11_-1, u1333140928 |
| 445 | 5,512 | 81 | Hillview Lane (alley) | w24434579 | 6 | left | none | -33.791117, 151.080833 | -12_8, u1846697937 |
| 444 | 8,191 | 54 | Valentine Street | w173171743 | 6 | left | none | -33.881775, 151.203759 | -1_-2, u989698506 |
| 435 | 1,764 | 247 | Sophia Street | w173802601 | 6 | left | none | -33.884536, 151.209960 | 0_-2, u1341216021 |

### Mapped footways lying 1 m or more inside the drawn carriageway: 1133 links, 27,929 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 2,566 | 19,971 | 128 | 1.5 | 15.1 | York Street | w324785049 | 4 | -33.870077, 151.206263 | -1_-1, u600199162 |
| 1,386 | 8,607 | 161 | 1.0 | 19.0 | Harris Street | w181381589 | 2 | -33.882987, 151.201720 | -1_-2, u1342475748 |
| 1,254 | 14,838 | 84 | 2.1 | 15.1 | York Street | w324785049 | 4 | -33.869122, 151.206148 | -1_-1, u1258434181 |
| 768 | 8,607 | 89 | 1.3 | 9.6 | Cross City Tunnel | w244269360 | 0 | -33.874571, 151.218662 | 0_-1, u1867715084 |
| 755 | 18,088 | 42 | 3.8 | 16.6 | Broadway | w280415585 | 1 | -33.883996, 151.201824 | -1_-2, u1768317192 |
| 669 | 36,178 | 18 | 2.7 | 9.6 | Cross City Tunnel | w142598667 | 0 | -33.872923, 151.207297 | -1_-1, u1952020935 |
| 646 | 8,607 | 75 | 2.7 | 9.6 | Cross City Tunnel | w50887066 | 0 | -33.873977, 151.214929 | 0_-1, u1022938221 |
| 578 | 12,172 | 48 | 1.0 | 22.5 | Pacific Highway | w514957460 | 2 | -33.825260, 151.198578 | -1_4, u1171729991 |
| 565 | 8,191 | 69 | 2.2 | 9.6 | Cross City Tunnel | w50887066 | 0 | -33.874118, 151.215860 | 0_-1, u1708270952 |
| 428 | 6,719 | 64 | 1.3 | 25.3 | Elizabeth Street | w408466895 | 3 | -33.877704, 151.209482 | 0_-1, u231512535 |

### Implied crossings lying along a carriageway, 1 m or more inside it: 15139 links, 3,177 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 141 | 13,439 | 10 | 4.0 | 12.0 | Erskine Street | w527690683 | 4 | -33.866641, 151.205799 | -1_0, u966569095 |
| 38 | 3,359 | 11 | 2.5 | 9.0 | (unnamed) | w148331278 | 5 | -33.881820, 151.194678 | -2_-2, u398666306 |
| 33 | 3,042 | 11 | 2.5 | 9.0 | (unnamed) | w168668005 | 5 | -33.881378, 151.210844 | 0_-2, u1603973348 |
| 30 | 2,895 | 10 | 2.1 | 8.3 | (unnamed) | w172123002 | 4 | -33.817994, 151.188479 | -2_5, u1214112043 |
| 25 | 2,260 | 11 | 2.2 | 8.3 | (unnamed) | w172035901 | 4 | -33.877612, 151.216504 | 0_-1, u1725441123 |
| 24 | 2,260 | 11 | 2.5 | 9.0 | (unnamed) | w168668005 | 5 | -33.881251, 151.210847 | 0_-2, u1793606420 |
| 24 | 1,447 | 16 | 4.0 | 8.3 | (unnamed) | w174372873 | 4 | -33.769723, 150.819488 | -37_10, u979710224 |
| 23 | 2,047 | 11 | 2.5 | 9.0 | (unnamed) | w171217255 | 5 | -33.940539, 151.237093 | 2_-8, u1593376879 |
| 21 | 1,130 | 19 | 3.2 | 8.3 | (unnamed) | w1456123166 | 3 | -33.971755, 150.859438 | -33_-12, u169459869 |
| 21 | 1,854 | 11 | 2.2 | 8.3 | (unnamed) | w172035901 | 4 | -33.877477, 151.216535 | 0_-1, u208792250 |

### Joins and laid paths lying along a carriageway, 1 m or more inside it: 11181 links, 1,350 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 25 | 3,709 | 7 | 4.4 | 12.0 | Beecroft Road | w316339582 | 2 | -33.773892, 151.082408 | -12_10, u526947264 |
| 20 | 3,042 | 6 | 1.7 | 12.0 | Balmoral Street | w733697584 | 2 | -33.768763, 150.904213 | -29_11, u246746796 |
| 14 | 2,895 | 5 | 1.1 | 9.0 | Kirketon Road | w24833871 | 5 | -33.875529, 151.221212 | 1_-1, u2108241166 |
| 14 | 8,191 | 2 | 4.4 | 9.0 | The Esplanade | w27703041 | 5 | -33.887767, 151.125094 | -8_-3, u2061811320 |
| 14 | 2,622 | 5 | 1.9 | 9.6 | Cross City Tunnel | w26027694 | 0 | -33.875485, 151.221182 | 1_-1, u1398961682 |
| 13 | 3,359 | 4 | 1.1 | 8.6 | Loftus Street | w351060031 | 5 | -33.862851, 151.210471 | 0_0, u1603292641 |
| 13 | 1,447 | 9 | 2.8 | 15.5 | New South Head Road | w569707103 | 2 | -33.878774, 151.236029 | 2_-2, u825057308 |
| 11 | 486 | 24 | 4.3 | 23.8 | Victoria Road | w1337057286 | 1 | -33.846892, 151.151905 | -6_2, u1057593518 |
| 11 | 1,854 | 6 | 4.5 | 9.0 | Palmer Street | w97336304 | 5 | -33.879496, 151.216087 | 0_-2, u2122667509 |
| 10 | 1,075 | 9 | 2.0 | 4.4 | (unnamed) | w708174403 | 6 | -33.870810, 151.197779 | -2_-1, u1909236712 |

### Walking links within 3 m of a tram or light rail track, along it: 264 links, 20,132 people-km along

| people-km along | walkers a weekday | m along | kind | mapped | track | street near | at | tile, link |
|---|---|---|---|---|---|---|---|---|
| 1,321 | 13,439 | 98.3 | mall | 2 | light_rail |  | -33.862804, 151.207544 | -1_0, u192668229 |
| 1,080 | 25,581 | 42.2 | footpath | 2 | light_rail | Bond Street | -33.864580, 151.207482 | -1_0, u1946810861 |
| 988 | 13,439 | 73.5 | mall | 0 | light_rail |  | -33.880005, 151.205169 | -1_-2, u1664518680 |
| 894 | 25,581 | 35.0 | path | 2 | light_rail |  | -33.873864, 151.206847 | -1_-1, u2067930447 |
| 822 | 9,044 | 90.9 | mall | 2 | light_rail |  | -33.865914, 151.207252 | -1_0, u800686368 |
| 749 | 23,169 | 32.3 | path | 2 | light_rail |  | -33.873272, 151.206927 | -1_-1, u346297537 |
| 733 | 25,581 | 28.7 | footpath | 2 | light_rail |  | -33.874143, 151.206804 | -1_-1, u321171459 |
| 568 | 3,897 | 145.8 | mall | 2 | light_rail |  | -33.811512, 151.004176 | -19_6, u948191268 |
| 472 | 5,512 | 85.6 | footpath | 2 | light_rail | Devonshire Street | -33.887341, 151.210036 | 0_-3, u1562911530 |
| 450 | 9,985 | 45.1 | path | 2 | light_rail | Cahill Expressway | -33.861549, 151.209727 | 0_0, u1127726077 |

## Melbourne

### Edge walked where a sidewalk tag says no footpath on that side, with a footpath alongside (a fault): 5110 links, 13,014 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 324 | 3,897 | 83 | Collins Street | w215318654 | 4 | left | no | -37.814646, 144.969623 | 0_-1, u287596472 |
| 311 | 1,764 | 176 | Munro Street | w1127446610 | 5 | left | no | -37.827825, 144.948858 | -2_-2, u245787162 |
| 178 | 1,948 | 91 | Whiteman Street | w43747579 | 5 | right | no | -37.826220, 144.956217 | -1_-2, u1537164622 |
| 169 | 3,897 | 43 | Victoria Street | w711611138 | 2 | left | no | -37.806081, 144.958818 | -1_0, u1034225384 |
| 108 | 3,359 | 32 | McNab Avenue | w28615601 | 5 | left | no | -37.802027, 144.901709 | -6_1, u655572808 |
| 95 | 974 | 97 | Queens Parade | w191520882 | 2 | left | no | -37.789209, 144.989872 | 2_2, u2033004063 |
| 78 | 7,795 | 10 | (unnamed) | w249648594 | 5 | left | no | -37.822700, 144.951826 | -1_-2, u1592073291 |
| 78 | 379 | 204 | Matthews Avenue | w201741295 | 3 | right | no | -37.731387, 144.889851 | -7_9, u999490739 |
| 77 | 361 | 214 | Derby Crescent | w51128496 | 5 | right | no | -37.879927, 145.045344 | 7_-8, u1565771486 |
| 75 | 440 | 171 | Beatty Avenue | w20973147 | 5 | right | no | -37.851585, 145.014890 | 4_-5, u1004884643 |

### Edge walked where a sidewalk tag says no footpath on that side, with no footpath alongside (legitimate, at a cost): 6946 links, 15,377 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 572 | 10,492 | 54 | Flinders Court (alley) | w12476842 | 6 | right | no | -37.817569, 144.964233 | 0_-1, u1550510177 |
| 544 | 9,985 | 54 | Flinders Court (alley) | w12476842 | 6 | left | no | -37.817565, 144.964246 | 0_-1, u106856110 |
| 530 | 11,584 | 46 | Flinders Court (alley) | w12476842 | 6 | left | no | -37.817986, 144.964447 | 0_-1, u1114154125 |
| 339 | 7,419 | 46 | Flinders Court (alley) | w12476842 | 6 | right | no | -37.817990, 144.964435 | 0_-1, u2074274016 |
| 182 | 2,622 | 70 | Hampshire Road | w24673683 | 3 | left | no | -37.788230, 144.831787 | -12_2, u1217751156 |
| 146 | 2,375 | 62 | Elizabeth Street | w783079774 | 2 | left | no | -37.803605, 144.958184 | -1_1, u263404813 |
| 141 | 2,755 | 51 | Little Queen Street | w1436306455 | 5 | right | no | -37.814958, 144.959442 | -1_-1, u267815229 |
| 138 | 1,130 | 122 | Elizabeth Street | w582018440 | 2 | left | no | -37.805372, 144.959004 | -1_0, u44441004 |
| 136 | 2,151 | 63 | Harwood Place | w10583547 | 6 | right | no | -37.810959, 144.971733 | 0_0, u2102057274 |
| 135 | 2,496 | 54 | Crombie Lane | w13366706 | 6 | left | no | -37.814851, 144.956161 | -1_-1, u1199287667 |

### Edge of a service road with no sidewalk tag, with a footpath alongside (a fault): 28262 links, 21,608 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 374 | 7,795 | 48 | Presgrave Place | w16863222 | 6 | left | none | -37.814989, 144.965558 | 0_-1, u453282545 |
| 305 | 5,512 | 55 | Punch Lane | w22894281 | 6 | left | none | -37.810521, 144.970998 | 0_0, u1069213081 |
| 273 | 3,709 | 74 | Bullens Lane | w22820288 | 6 | right | none | -37.812281, 144.967373 | 0_0, u763901481 |
| 241 | 2,496 | 96 | (unnamed) | w161307590 | 6 | right | none | -37.652949, 145.018462 | 4_17, u992928341 |
| 183 | 2,496 | 74 | Bullens Lane | w22820288 | 6 | left | none | -37.812273, 144.967399 | 0_0, u2021651253 |
| 165 | 1,679 | 98 | (unnamed) | w784332105 | 6 | left | none | -37.986229, 145.218876 | 22_-20, u2806949 |
| 156 | 4,095 | 38 | Gurners Lane (alley) | w207831530 | 6 | left | none | -37.816987, 144.959496 | -1_-1, u1711134969 |
| 154 | 926 | 167 | Tin Alley | w82121687 | 6 | right | none | -37.796098, 144.959274 | -1_1, u422165330 |
| 119 | 564 | 210 | (unnamed) | w36903829 | 6 | right | none | -37.921582, 145.123225 | 14_-12, u1683591389 |
| 119 | 2,260 | 52 | (unnamed) | w275959310 | 6 | right | none | -37.739671, 145.029365 | 5_8, u1776420764 |

### Edge of a service road with no sidewalk tag, with no footpath alongside (legitimate, at a cost): 151243 links, 197,099 people-km

| people-km | walkers a weekday | m | road | way | class | side | its tag | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 709 | 16,383 | 43 | Gills Alley (alley) | w14720233 | 6 | left | none | -37.815245, 144.962719 | -1_-1, u51852108 |
| 578 | 5,792 | 100 | George Parade (alley) | w22931111 | 6 | left | none | -37.815000, 144.970259 | 0_-1, u1082558447 |
| 336 | 3,709 | 90 | Downie Street | w14664542 | 6 | left | none | -37.820282, 144.955761 | -1_-1, u85635811 |
| 313 | 6,086 | 52 | Ryrie Lane | w13813230 | 6 | right | none | -37.817549, 144.962321 | -1_-1, u541248321 |
| 313 | 3,197 | 98 | Caledonian Lane | w17033695 | 6 | left | none | -37.812218, 144.964519 | 0_0, u1592774545 |
| 311 | 3,709 | 84 | (unnamed) (alley) | w28775672 | 6 | right | none | -37.809837, 144.960533 | -1_0, u189197559 |
| 307 | 3,042 | 101 | Irving Place (alley) | w488157044 | 6 | left | none | -37.802443, 144.898413 | -6_1, u1682721184 |
| 297 | 12,790 | 23 | Louden Place | w17034006 | 6 | right | none | -37.812790, 144.964836 | 0_0, u427114262 |
| 289 | 4,095 | 70 | (unnamed) | w583056456 | 6 | right | none | -37.819230, 144.955911 | -1_-1, u1120866405 |
| 278 | 5,512 | 50 | Market Street | w41841461 | 6 | left | none | -37.845963, 144.993419 | 2_-4, u2023989070 |

### Mapped footways lying 1 m or more inside the drawn carriageway: 1662 links, 13,743 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 731 | 7,419 | 98 | 1.2 | 13.0 | King Street | w963120895 | 1 | -37.815904, 144.955343 | -1_-1, u894262112 |
| 454 | 6,719 | 68 | 1.9 | 9.0 | Fanning Street | w32772533 | 5 | -37.821692, 144.967034 | 0_-1, u1811535586 |
| 434 | 7,060 | 62 | 1.8 | 13.0 | King Street | w711989785 | 1 | -37.815155, 144.955002 | -1_-1, u437729076 |
| 343 | 7,419 | 46 | 1.3 | 13.0 | King Street | w207516091 | 1 | -37.818695, 144.956637 | -1_-1, u1920232643 |
| 333 | 11,025 | 30 | 1.4 | 8.3 | Bourke Street | w711989783 | 4 | -37.815642, 144.957874 | -1_-1, u1619218140 |
| 328 | 9,044 | 36 | 2.0 | 13.0 | King Street | w711989785 | 1 | -37.814741, 144.954813 | -1_-1, u88865015 |
| 297 | 4,521 | 66 | 1.0 | 8.3 | Flinders Street | w550361772 | 3 | -37.819869, 144.958672 | -1_-1, u495849834 |
| 278 | 4,992 | 56 | 1.0 | 13.0 | King Street | w207516091 | 1 | -37.819127, 144.956834 | -1_-1, u355280535 |
| 227 | 1,764 | 129 | 1.3 | 7.2 | Chapel Street | w23024198 | 5 | -37.827367, 144.996782 | 2_-2, u2133608427 |
| 201 | 4,521 | 44 | 1.3 | 13.0 | King Street | w569443032 | 1 | -37.812803, 144.953937 | -1_0, u1608644771 |

### Implied crossings lying along a carriageway, 1 m or more inside it: 35383 links, 1,875 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 25 | 1,130 | 22 | 5.7 | 12.0 | B29 | w1537359267 | 2 | -37.819782, 145.153033 | 16_-1, u1246670516 |
| 19 | 1,023 | 18 | 2.5 | 9.0 | Geographe Street | w27462419 | 5 | -37.819412, 144.945229 | -2_-1, u397387952 |
| 18 | 1,130 | 16 | 2.2 | 8.3 | St Andrews Place | w958993594 | 4 | -37.811802, 144.974716 | 1_0, u771464877 |
| 15 | 839 | 18 | 2.5 | 9.0 | Mirls Street | w29060574 | 5 | -37.842146, 144.879900 | -8_-4, u1272848693 |
| 14 | 688 | 20 | 4.0 | 12.0 | (unnamed) | w59341465 | 2 | -37.827123, 144.971432 | 0_-2, u528575328 |
| 14 | 926 | 15 | 2.6 | 9.0 | (unnamed) | w206998063 | 5 | -37.846189, 145.046704 | 7_-4, u292745969 |
| 13 | 1,075 | 12 | 2.7 | 9.0 | Gregory Court | w75059322 | 5 | -38.078788, 145.263772 | 26_-30, u1631313285 |
| 11 | 1,130 | 10 | 2.5 | 9.0 | Palmer Street | w21132963 | 5 | -37.802234, 144.989897 | 2_1, u1863048595 |
| 10 | 593 | 17 | 2.5 | 9.0 | Miles Street | w32656673 | 5 | -37.828301, 144.965905 | 0_-2, u1614846291 |
| 10 | 723 | 14 | 6.5 | 16.6 | Dandenong Road | w760270669 | 1 | -37.875973, 145.045011 | 7_-7, u1540827124 |

### Joins and laid paths lying along a carriageway, 1 m or more inside it: 50791 links, 2,591 people-km

| people-km | walkers a weekday | m | inside the kerb, m | drawn width, m | road | way | class | at | tile, link |
|---|---|---|---|---|---|---|---|---|---|
| 48 | 7,060 | 7 | 6.4 | 13.0 | City Road | w1132329209 | 1 | -37.821311, 144.966867 | 0_-1, u1821761089 |
| 46 | 5,246 | 9 | 2.2 | 8.6 | Franklin Street | w62106231 | 5 | -37.808612, 144.958720 | -1_0, u22467829 |
| 44 | 7,060 | 6 | 2.6 | 8.5 | Toorak Road | w1156523524 | 2 | -37.839071, 144.992149 | 2_-3, u521697903 |
| 24 | 2,755 | 9 | 6.0 | 15.1 | Smith Street | w177788834 | 4 | -37.801457, 144.983862 | 1_1, u234184390 |
| 24 | 3,359 | 7 | 2.7 | 8.3 | Chapel Street | w1178505139 | 4 | -37.846748, 144.994176 | 2_-4, u1133324074 |
| 21 | 2,260 | 10 | 2.2 | 13.3 | West Gate Freeway | w312190208 | 0 | -37.826812, 144.949845 | -2_-2, u848424136 |
| 19 | 2,496 | 8 | 6.1 | 15.1 | Smith Street | w177788834 | 4 | -37.801525, 144.983816 | 1_1, u802454147 |
| 15 | 1,854 | 8 | 4.5 | 12.0 | Victoria Street | w1051737706 | 2 | -37.810043, 144.995816 | 2_0, u780060949 |
| 13 | 1,598 | 8 | 2.8 | 8.3 | Brunswick Street | w1292984612 | 4 | -37.802744, 144.977732 | 1_1, u2005651710 |
| 12 | 2,260 | 5 | 5.6 | 12.0 | Elizabeth Street | w1175843102 | 2 | -37.801910, 144.957292 | -1_1, u620100112 |

### Walking links within 3 m of a tram or light rail track, along it: 2150 links, 8,156 people-km along

| people-km along | walkers a weekday | m along | kind | mapped | track | street near | at | tile, link |
|---|---|---|---|---|---|---|---|---|
| 2,027 | 11,584 | 175.0 | mall | 2 | tram |  | -37.813783, 144.964750 | 0_-1, u900255682 |
| 246 | 16,383 | 15.0 | mall | 2 | tram |  | -37.814103, 144.963660 | 0_-1, u1379314402 |
| 148 | 12,172 | 12.1 | mall | 2 | tram | Elizabeth Street | -37.814188, 144.963371 | 0_-1, u1153465387 |
| 130 | 12,790 | 10.1 | mall | 2 | tram | Swanston Street | -37.813544, 144.965565 | 0_0, u568980905 |
| 127 | 11,584 | 10.9 | mall | 2 | tram | Swanston Street | -37.813519, 144.965649 | 0_0, u609566540 |
| 107 | 9,044 | 11.9 | path | 2 | tram | Victoria Parade | -37.808222, 144.976434 | 1_0, u1513037933 |
| 101 | 839 | 120.0 | footpath | 0 | tram | Coldblo Road | -37.858584, 145.027610 | 5_-5, u894494247 |
| 89 | 10,492 | 8.5 | shared | 2 | tram | Swanston Street | -37.815695, 144.966578 | 0_-1, u928164274 |
| 85 | 9,985 | 8.5 | shared | 2 | tram | Wurundjeri Way | -37.821851, 144.951516 | -2_-1, u1763312556 |
| 82 | 3,709 | 22.0 | path | 2 | tram | Elizabeth Street | -37.815939, 144.963896 | 0_-1, u1331267201 |

