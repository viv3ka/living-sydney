"""The Summer House as it was first used, a pavilion beside the Warden's tennis court (its form of today is summer_house.py, whose walls, roof and
garden wall this shares).

It rests on two photographs of 1928-1929 in Trinity College Collections on Flickr, both solved against the surveyed roof: "The Summerhouse", MM 008388
(52716908630), and "View north towards the Summerhouse and the Warden's tenniscourts" (52716964818); on one of about 1936 from over the court, MM 002859
(24667680082); and on the history session's dossier. The stone is today's. What differs:
- The roof, which is the first of two: eleven flat, straight, thick-edged courses a side, with a plain roll along the ridge and up each verge. They are shingles or
  flat tiles; no photograph tells which.
- The east opening's two leaves folded out, the room open behind a cream post, and a blind rolled up over it. The leaves' angles are read to about 10 degrees.
- The north side stood open to the court. In the picture of about 1936, its camera solved from Leeper's gables and this roof to about 0.2 m, the dark opening is today's
  doorway, and a plain leaf 0.8 m wide, half of it, is folded back against the wall to the west. Its fellow to the east is hidden by roses and supposed; that both are
  boarded is a guess from the leaf's even tone.
- Cream bargeboards, window frames and gutters of a middle tone, a timber rail along the piers, and boxes of flowers under the windows and along the garden wall.

Estimated: every colour, from sepia; the west end of the garden wall, hidden by shrubs and drawn as now. Left out: climbing plants, and the court's posts and netting.
Dates: the first year is the college's "mid 1920s", and nothing stood here on the plan of 1897. By February 1970 (Flickr 49421625843, 49421626003) the roof had its present
ribbed tiles; in the picture of about 1936 it did not. When between them it changed is not known, so the version ends at 1970, the latest it can have.
"""
from cities.trinity.summer_house import room


def summer_house_1928(): return room(old=True)


PAST = [(1925, 1970, summer_house_1928, "the pavilion beside the Warden's tennis court")]          # (first year, last year, its function, what it was), oldest first
