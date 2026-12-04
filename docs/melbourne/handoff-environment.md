# Hand-over: workstream F, environment and the general sources

Branch `claude/melbourne-environment-a38e3b`, 4 December 2026, on top of workstream B's survey (merged into the branch at
`7e68936`). Not pushed, not merged, not deployed. This note says what was built, how it was checked, what is missing and why,
and every change outside Melbourne's own files.

## What was built

- **Melbourne's definition** (`shared/cities/melbourne.json`), from the survey's city facts: `iodaRegion` 175, six
  `networks`, YMML's two runways (which turns runway inference on), `geoidM` 5, 68 `carriers`, two `ports` (Port of Melbourne
  and Geelong), `ocean` (Bass Strait off the Heads), `harbour` (Port Phillip, with the tide settings below and Hobsons Bay as
  its inner water), `searchHint`, `credits`, and `regionWords` without "VIC" (below). `radioGrid` QF22 is confirmed: WSPR
  answered with 253 spots in an hour. `auroraKp` is left unset, since its default, 6, is the survey's value.
- **Aircraft privacy for Australia** (`server/src/adapters/air/_privacy.ts`). Withheld on every path, owner on record or not:
  Ambulance Victoria's helicopters (`HM2`, `HEMS 4`; owner Babcock Mission Critical Services), air ambulances (`AM`), the Royal
  Flying Doctor Service (`FD`; owner "Flying Doctor"), rescue helicopters (`RSCU`), police (`POL`), the RAAF (`ASY`, and any
  registration shaped like its serials, `A39-003`), Pel-Air (`PFY`), and the Victoria Police Air Wing by registration
  (VH-PVE, VH-PVO, VH-PVQ, VH-PVR). The Air Wing rule names its four aircraft rather than `VH-PV…`: VH-PVF, seen live, is a
  flying school's DA40.
- **The tide for Port Phillip** (`server/src/adapters/env/marine.ts`, `shared/city.ts`). Read inside the bay, Open-Meteo's
  tide turns about four hours early, is a third too large and scatters by an hour and a half. Read at the Heads (`tideAt`) it
  is regular, but Williamstown's high water comes 229 minutes later and its low water 260 minutes later, at 0.34 of the range.
  So the harbour may now name the point the model is read at (`tideAt`), a separate lag for low water (`tideLagLowMin`) and a
  range factor (`tideRange`); `gaugeTimes` moves each hourly high and low by its own lag and the hours between in proportion.
- **EPA Victoria** (`server/src/adapters/env/epa-vic.ts`, `where: 'AU-VIC'`): `epa-vic-airwatch-website`, the air monitors
  and low-cost sensors in the box with their past hour (and past day for particles) and EPA's category, and an activity-feed
  item when a site is worse than fair; `epa-vic-beach-report`, EPA's swimming forecast for each Port Phillip beach and Yarra
  site in the box, marked estimated, with EPA's reason in its own words.
- **Sea-temperature normals** (`shared/sea-normals/melbourne.json`, `CITY=melbourne npx tsx tools/sea-normals.ts`). BRAN2020
  has Port Phillip as land, so `ocean.near` is Bass Strait off the Heads (38.30°S to 38.70°S, 144.30°E to 145.10°E): 28 sea
  cells, 4 land, 1993–2023. The satellite the feed reads ran 0.02 °C warmer than BRAN on average over 2019–2023 (cells −0.06
  to +0.15 °C; by month −0.15 in July to +0.15 in December), as close as Sydney's (0 to +0.34), so the comparison is sound. Live:
  17.11 °C on 1 December, 0.85 °C above the normal, under the heatwave threshold of 17.33.
- **The activity feed** (`server/src/intel/rules.ts`): a tide turn is now told "in `harbour.inner.name`": "High tide in
  Hobsons Bay at about 11:51 pm." Sydney's inner water is named "the harbour", so its line is unchanged.
- **Registry**: `registry/melbourne/env.json`, `sea.json`, `air.json`, `science.json`. Every keyless source Melbourne loads is
  `integrated` with its adapter and today's probe; the keyed ones it loads name their adapter and stay `needs-key`.
- **Tests**: `tests/environment.test.ts`, 26 tests: privacy on aircraft seen over both states, no carrier of either city withheld,
  the tide against Williamstown's published turns, Sydney's tide unchanged, and EPA's two parsers on the survey's fixtures.

## How it was checked

- `npm run typecheck` clean. `npm test` with Sydney's baked city cloned in (`cp -Rpc`, as `docs/CITIES.md` says): 132 passed,
  1 skipped (Melbourne's carrier test). `CITY=melbourne npm test`: 98 passed, 35 skipped (Sydney's and New South Wales's).
- `CITY=melbourne npm run probe` on every keyless source Melbourne loads, about 17:25 AEDT: all 28 general sources and both EPA
  sources answered. Those the brief named: `openwaters` 89 vessels; `sea-state` next high water 11:51 pm against the Bureau's
  11:54 pm; `ioda` region 175, 54,442 routed /24s; `portwatch` 30 calls at the Port of Melbourne and 9 at Geelong in the week to
  27 November; `aemo-grid` VIC1 at −5 $/MWh, 72% renewable; `asos` YMML; `radiosondes` ok and empty (no sonde aloft within
  450 km; YMML launches near 10:00 and 22:00). `ripestat-bgp` saw all six networks.
- The server, `CITY=melbourne PORT=8823`, for three minutes: `api/health` ended with 30 sources ok (every keyless one) and 13
  dormant for want of a key; `ripestat-bgp` met an HTTP 500 from stat.ripe.net on its first try and answered on the retry.
  `api/snapshot` carried the tide, sea, grid, reachability, radio, air, sea temperature and runway readings, and the feed said
  "Melbourne Airport is landing on runway 16 and departing 16, judging by tracks", which the tracks bear out (JST777 on final
  from the north at 627 m, QLK1556 climbing out past the 34 threshold).
- **Aircraft from adsb.lol alone.** From a cold start (nothing cleared by adsb.fi, as with `AIRCRAFT_PROVIDER=adsb.lol`), the
  answer at 17:25 had 32 aircraft within 55 nm: **15 shown**, every one a flight of a listed carrier (Jetstar, Qantas, QantasLink,
  Virgin Australia), and **17 withheld**: 15 flying under their registrations (flying schools, private owners, a Qantas 737 with
  no callsign), Ambulance Victoria's HM2 and one with a privacy flag. A probe of the adapter itself on adsb.lol a few minutes
  later showed 17, all carriers' flights. The adapter counts what it withholds but does not report it; the counts here come from
  the same functions run over the saved answer.
- **Aircraft from adsb.fi**, the same minute: 35 within 55 nm, 33 shown (airliners, flying-school and private aircraft, a
  privately owned R66), 2 withheld (HM2, the flagged one). An earlier capture held back the police King Air POL35 (VH-PVE).
- **The tide.** Fitted on the 110 turns the Bureau of Meteorology predicted for Williamstown from 29 October to 26 November 2026
  and tried on the 59 from 27 November to 12 December: high water within **23 minutes** of the published time (s.d., at most 38),
  low water within **17 minutes** (at most 59), 53 of the 59 within half an hour; heights within **6 cm** (s.d., at most 14) once
  the datums were matched (an offset of 0.64 m). Twice Sydney's error, so the feed's "about" stays. Sydney's reading is
  unchanged: at 499 moments over 60 hours the new code gave exactly the old code's level, turns and curve.

## Stated gaps

- **The bay's sea temperature.** BRAN2020 has Port Phillip as land, so the normals, and the heatwave line, cover only the open
  sea outside the Heads.
- **The keyed EPA API** (`epa-vic-environment-monitoring-api`, `EPA_VIC_API_KEY`). Its replies are hidden from anyone without
  a key, so a client would have to guess their fields. The adapters use the keyless routes behind EPA's own map instead, which
  its terms allow: everything on the site is CC BY 4.0, the disclaimer sets no limit on automated use, and robots.txt asks only
  for two seconds between requests, which the adapters keep. With a key and one captured reply, a client can replace them.
- **Not built:** EPA's daily air forecast (`epa-vic-air-forecast`) and the Yarra reaches (`epa-vic-yarra-watch-reaches`), which
  would colour the river; only the Yarra sites' points are shown. Beach markers take the layer's colour: the client colours
  sensors by layer, not by category, so EPA's category is in the marker's text.
- **The tide is a model.** Reading the Bureau's Williamstown predictions directly (`bom-tide-predictions-williamstown`) would
  make it exact. That is the better follow-up, for Sydney's Fort Denison too.
- **`asos`** found only YMML's METAR in the box: aviationweather.gov returned none for Essendon, Moorabbin or Point Cook.
- Out of season (May to October) EPA stops its swimming forecasts, and the beach layer empties after a day and a half.

## Waiting on a key

`EPA_VIC_API_KEY` (no client yet, as above), `OPENAQ_API_KEY`, `PURPLEAIR_API_KEY`, `AISHUB_USERNAME`,
`CLOUDFLARE_RADAR_TOKEN` and `EBIRD_API_KEY`: each adapter loads and stays dormant. `.env.example` is workstream D's.

## For the integration session

- **Sydney's `carriers` keeps `TFR`.** Toll Aviation flies Ambulance Victoria's King Airs and Defence work. On adsb.lol, a Toll
  flight as `TFR…` is shown in Sydney. Melbourne leaves `TFR` out; Sydney's list is not this branch's to change.
- **GTI, CKS and PAC** (Atlas, Kalitta, Polar) fly US military charters as well as freight. Both cities keep them, as Sydney did.
- **YMML's position.** The definition has −37.6733, 144.8433; OurAirports has −37.6707, 144.8379 (workstream A's key, not
  changed here).
- **Ground objects shown as aircraft.** In Sydney's captures, three fixed transmitters (`SSM1`–`SSM3`, type and registration
  `TWR`) carry airline-shaped callsigns. adsb.lol's path drops them; adsb.fi's would show them. Not privacy, so not changed.
- **`cfa-fire-danger`** has its record in `env.json` but its adapter on workstream E's branch; mark it integrated on merge.
- **Credits** list only what this branch loads. Transit, roads, warnings and the city form add theirs.
- **`melbourne.json` merges.** My keys sit after `stateCode` (`iodaRegion`, `networks`), on the airport line (runways, moved to
  their own lines), after it (`geoidM`, `carriers`, `ports`, `ocean`, `harbour`), and before `credits` (`searchHint`).

## The activity-feed rules, read for Melbourne

Changed: the tide turn's "in the harbour" (above). Read and left alone:

- `regionWords` match as case-insensitive substrings, so "VIC" would match "service" and "device" in Cloudflare Radar's notes;
  it is left out. "Victoria" also matches "Victoria, Canada" in an earthquake's title, so a quake there could be called local.
- "The harbour is running … above the predicted tide" needs a gauge; Melbourne has none, so it cannot fire.
- The rare-aircraft line called an Aeroprakt A-32 (a recreational aircraft, 23-9555) "low near Melbourne"; its list of ordinary
  types knows no ultralights. The DC-3 it named the same minute is fair.
- The vessels, sea, power, runway and weather lines read correctly with Melbourne's names.

## Changes outside Melbourne's own files, and why none shows more for Sydney

- `server/src/adapters/air/_privacy.ts`: new reasons to withhold, none removed. On Sydney's captures the adsb.lol path is
  unchanged (35 shown of 50, 84 of 110: the carrier list decides there); adsb.fi's path now also withholds the callsigns, owners,
  RAAF serials and four registrations above. A test checks that no carrier of either city is withheld.
- `server/src/adapters/env/marine.ts`: Sydney sets none of the new settings; identical readings and label (above, and a test).
- `shared/city.ts`: three optional settings on `harbour`, documented beside `tideLagMin`.
- `server/src/intel/rules.ts`: the tide line, identical for Sydney.
- `tests/environment.test.ts`: new.
