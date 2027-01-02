# The years ahead

The years slider runs on past today. Planned buildings rise as plain shapes in the year each is likely to be finished, coloured by how far
along they are, and what stands on their ground goes the year before. A click on one says what it is.

## How it works

- `tools/years/ahead_<id>.py` reads a city's plans (Melbourne's from the council, Sydney's from the wiki); `tools/years/bake_ahead.py` finds which buildings in the baked tiles each would replace, and writes
  `city/y/ahead.json`. `tools/years.sh` runs both. No rebake, and a city without the file has the slider it always had.
- `web/src/engine/ahead.ts` raises the shapes and answers clicks; `era.ts` has the year a building goes in its third byte.
- The track gives the years ahead 30% of its length, since there are ten of them beside two hundred.

## Melbourne: 262 plans

The City of Melbourne's Development Activity Monitor (CC BY, kept up to date) lists every unfinished major project in its area. The council drew
podiums and towers for some until October 2024; the rest are made from their lots and floors. Other councils publish nothing like it.

Nobody publishes completion years. Ours come from the council's own finished projects: the time between application and completion, for buildings about as tall.
Approvals often lapse, and the list does not say which will: of the 139 projects approved in October 2024 and still listed in December 2026, 113 had not moved.

## Sydney: 918 plans, from the wiki

Nothing about a Sydney plan is written in this repository. `ahead_sydney.py` asks the wiki (`WIKI_URL`, http://127.0.0.1:8820 when unset), which holds 2,111: the State's
applications over $10 million since 2019 with their construction certificates, and what has been read off published drawings (its README, "What is planned").

- **Measured**, nine: Castlereagh Place, the two Hunter Street station towers, Cockle Bay Park, TOGA Central, Atlassian Central, Harbourside, Central Barangaroo and Waterloo South. Each block's corners
  were read off a sheet, most fitted to the lots around it to about 0.3 m. Hunter Street, Barangaroo and Waterloo South are the most that may be built; no building is designed yet.
- **From lot and storeys**, the rest: a podium and as many towers as the floor area wants.
- **Storeys worked out**, for those that give only homes or floor area: from what the other applications have to a site.
- The State says an application is "Determined", not which way. Without other evidence it was approved, it is coloured as applied for and the card says so.
- A consent with no certificate after five years is taken to have lapsed.
- A plan that is one application is one year, so all of Waterloo South rises at once; it is to take ten years or more.

## Where documents are

| Source | What it has | Terms |
|---|---|---|
| NSW Planning Portal, major projects | consents, reports and stamped drawings of every State significant development; 204 decided in the City of Sydney | readable without a login; the Department's material is CC BY, the drawings are not |
| City of Sydney, tracker and committee papers | reports and drawings of its DAs | bars "automated scripting tools" and copying without written permission |
| City of Sydney, [Development Monitoring](https://www.arcgis.com/home/item.html?id=80948a447cfa416eb3f42cded1c9d6d1) | 802 major projects as polygons with storeys and completion dates | not to be copied without written permission |
| Parramatta, North Sydney, Inner West and others | trackers of their own | not read |

On 2 January 2027 about 20 pages of the City's were fetched by script before its terms were read. The documents for 505 George Street, Halo and 56 Pitt Street were then downloaded by hand and measured from those copies (`~/allthethings-wiki/data/documents/`, not in git). The wiki holds their dimensions and where each was read, and no part of a drawing. Halo is measured from its stamped plans of 9 July 2026. 505 George Street's consent of 14 May 2020 was a deferred commencement; whether its first conditions were met in time, and whether it has since been modified, is unchecked. 56 Pitt Street is the envelope of its planning proposal of July 2024; the controls were published on 9 November 2026, and that instrument has not been read.

## Next

1. More measured plans, from the portal's other State significant developments.
2. The City of Sydney's permission, for its DAs' documents and for Development Monitoring.
3. Planned rail from OpenStreetMap: Metro West's line and stations (2032), the airport line, Parramatta Light Rail 2.
4. Melbourne's plans through the wiki too.
5. Proposals that were refused or lapsed, as a future that did not happen.
