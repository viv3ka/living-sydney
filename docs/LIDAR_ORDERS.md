# Ordering Sydney's LiDAR from ELVIS

NSW's 2019–20 classified point clouds (CC BY 4.0) give the bake its building heights, trees and bridge decks. ELVIS hands
them out free, but no more than 15 GB an order, so the map is cut into the boxes below. The figures are estimates (about
56 MB a square kilometre of land, from 604 tiles weighing 135 GB): trust the size ELVIS shows before you submit.

## Each order

1. Open https://elevation.fsdf.org.au, agree to the terms, and draw a rectangle round the box by its corners.
2. In the list, tick **Point Clouds** from **NSW** only, and of those only the **newest capture** (2019 or 2020, names
   such as `Sydney202006`). Untick the DEMs and older captures: two captures of one place would both be read, and the
   first one found would win.
3. Check the total: under 15 GB. Over it, split the box in two and order each half.
4. Give your email address and submit. A link arrives with the order as one zip.
5. Download the zip and move it, still zipped, into `.geo/sydney/lidar/` in the main checkout
   (`/Users/viveka/living-sydney/.geo/sydney/lidar/`). Name it after its box (`C3.zip`) to keep track.

The next `npm run bake` converts whatever has arrived. Tiles already converted are skipped, so orders can come in over
days, and a partly covered map bakes as before outside the tiles.

## The boxes

West to east, columns A–D (and W1–W4 for the Blue Mountains); north to south, rows 1–4. Edges in degrees.

| Row | South | North |
|---|---|---|
| 1 | −33.725 | −33.60 |
| 2 | −33.85 | −33.725 |
| 3 | −33.975 | −33.85 |
| 4 | −34.10 | −33.975 |

| Column | West | East |
|---|---|---|
| W1 | 150.27 | 150.41 |
| W2 | 150.41 | 150.55 |
| W3 | 150.55 | 150.69 |
| W4 | 150.69 | 150.83 |
| A | 150.83 | 150.98 |
| B | 150.98 | 151.13 |
| C | 151.13 | 151.28 |
| D | 151.28 | 151.40 |

### First: the city (in this order, so the centre can be checked early)

- [ ] **C3** CBD, Harbour Bridge, Opera House, Bondi, Mascot (~11 GB)
- [ ] **C2** North Sydney, Chatswood, Mosman, St Ives (~11 GB)
- [ ] **B3** Strathfield, Bankstown, Burwood, Hurstville (~11 GB)
- [ ] **B2** Parramatta, Ryde, Epping, Olympic Park (~11 GB)
- [ ] **D1–D2** as one box, 151.28–151.40, −33.85 to −33.60: Manly, Dee Why, the northern beaches to Palm Beach (~7 GB; half sea)

### Second: the suburbs

- [ ] **A2** Blacktown, Seven Hills, Toongabbie (~11 GB)
- [ ] **A3** Liverpool, Fairfield, Cabramatta (~11 GB)
- [ ] **A1** Rouse Hill, Kellyville, Box Hill (~11 GB)
- [ ] **B1** Hornsby, Cherrybrook, Dural, Galston (~11 GB)
- [ ] **C1** Berowra, Ku-ring-gai Chase, Terrey Hills, Belrose (~11 GB)
- [ ] **C4** Cronulla, Kurnell, the national park's north, Botany Bay's south (~8 GB; part bay)
- [ ] **B4** Sutherland, Engadine, Menai, Lucas Heights (~11 GB)
- [ ] **A4** Holsworthy, Ingleburn, Macquarie Fields (~11 GB)
- [ ] **W4** rows 1–4 one at a time: Penrith, St Marys, Mount Druitt, Campbelltown (~10 GB each)

### Last: the Blue Mountains (mostly bush, so trees rather than buildings)

- [ ] **W3** rows 1–4: Springwood, Glenbrook, Blaxland, Emu Plains (~10 GB each)
- [ ] **W2** rows 1–2: Lawson, Hazelbrook (~10 GB each)
- [ ] **W1** rows 1–2: Katoomba, Leura, Wentworth Falls (~10 GB each)
- [ ] W1 and W2, rows 3–4: wilderness south of the towns; order only if the bush's trees are wanted there

D3 and D4 are sea and are not needed.
