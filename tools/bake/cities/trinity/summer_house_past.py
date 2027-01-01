"""Every state of the Summer House that a dated photograph shows, oldest first. Today's is summer_house.py, as it was on 18 September 2025.

All share today's frame, and the very same walls, stones, openings and roof shape: they are one function, `room`, given a year. Before about 1925 nothing stood here (the Board of
Works plan of 1897 shows a bare garden, with a tennis court beginning 2 m to the north).

It was built by the two Wynnes, father and son, of stone from Newman College and St Paul's Cathedral (James Grant's history of the college, 1972, page 181), after March 1920,
when Sydney Wynne was first employed, and in the "mid-1920s" by the college's own page; 1925 stands for that here.

1928, the pavilion beside the Warden's tennis court. From two photographs of 1928-1929 in Trinity College Collections on Flickr, both solved against the surveyed roof: "The
  Summerhouse", MM 008388 (52716908630), and "View north towards the Summerhouse and the Warden's tenniscourts" (52716964818); and one of about 1936 from over the court, MM 002859
  (24667680082). The east opening's two leaves are folded out (their angles read to about 10 degrees) from a cream post, the room open behind and a blind rolled up over it. The doorway
  to the court is today's, to 0.2 m, with a plain leaf 0.8 m wide folded back; its fellow is hidden by roses and supposed, and that both are boarded is a guess. Cream bargeboards,
  a timber rail on the piers, boxes of flowers. Every colour is estimated from sepia.
  Its roof: tiles of two rolls in broken bond is Viveka's choice (2 January 2027). The photographs read otherwise to this session and to the history session: about eleven flat,
  straight courses, shingles or flat tiles, still to be seen at the edge of a picture of 1946 (Flickr 32389790462). `summer_house_1928_flat` is that reading, kept beside it.
1970, under creeper. From three photographs of February 1970, at the centenary of the college's foundation stone (Flickr 49421625843, 49421626003, 49422089046): the present tiles,
  cleaner; creeper over the whole south side; white window frames; a pale gutter. So it was roofed anew between 1946 and 1970. Those
  photographs show two rolls to a tile and broken joints; the tiles are drawn flat and in line here because it is the same roof as today's, where Viveka chose that. Not seen, and supposed: the north and east sides, drawn shut with
  the leaves of 1928 painted white; the timber rail, as in 1928; bargeboards still cream.
2009, the office. From the college's Summerhouse.jpg, taken on 12 October 2009: today's doors, black joinery, gutter and downpipe, and no rail on the piers. The south and east sides are not
  seen and are drawn as in 2025.
2025, today: a steel rail on the piers. The last pier to the west, seen in 2009, is hidden in 2025 behind the new hall, and is kept.
No photograph was found between 1970 and 2009, nor any of the west end at any date.
"""
from cities.trinity.summer_house import room


def summer_house_1928(): return room(1928)
def summer_house_1928_flat(): return room(1928, flat=True)
def summer_house_1970(): return room(1970)
def summer_house_2009(): return room(2009)


PAST = [(1925, 1970, summer_house_1928, "the pavilion beside the Warden's tennis court"), (1970, 2009, summer_house_1970, 'under creeper, newly tiled'),
        (2009, 2025, summer_house_2009, 'the office, before the rail on its piers')]          # (first year, last year, its function, what it was), oldest first
