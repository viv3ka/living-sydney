"""The Summer House as it was first used, a pavilion beside the Warden's tennis court (its form of today is summer_house.py, whose walls, roof and
garden wall this shares).

It rests on two photographs of 1928-1929 in Trinity College Collections on Flickr, both solved against the surveyed roof: "The Summerhouse", MM 008388
(52716908630), and "View north towards the Summerhouse and the Warden's tenniscourts" (52716964818); on one of about 1936 from over the court, MM 002859
(24667680082); and on the history session's dossier. The stone is today's. What differs:
- The roof: tiles of two rolls in broken bond, newer and redder than today's, which is Viveka's choice (2 January 2027). The photographs of 1928-1936 read otherwise to this
  session and to the history session: about eleven flat, straight courses, shingles or flat tiles. That roof was drawn too, and is in this file's history at commit 8ed317c.
- The east opening's two leaves folded out, the room open behind a cream post, and a blind rolled up over it. The leaves' angles are read to about 10 degrees.
- The north side stood open to the court. In the picture of about 1936, its camera solved from Leeper's gables and this roof to about 0.2 m, the dark opening is today's
  doorway, and a plain leaf 0.8 m wide, half of it, is folded back against the wall to the west. Its fellow to the east is hidden by roses and supposed; that both are
  boarded is a guess from the leaf's even tone.
- Cream bargeboards, window frames and gutters of a middle tone, a timber rail along the piers, and boxes of flowers under the windows and along the garden wall.

Estimated: every colour, from sepia; the west end of the garden wall, hidden by shrubs and drawn as now. Left out: climbing plants, and the court's posts and netting.
Dates: the first year is the college's "mid 1920s", and nothing stood here on the plan of 1897. The version ends at 1970, when the
south side is seen under creeper with its window frames white (Flickr 49421625843, 49421626003); the year of any change before that is not known.
"""
from cities.trinity.summer_house import room


def summer_house_1928(): return room(old=True)


PAST = [(1925, 1970, summer_house_1928, "the pavilion beside the Warden's tennis court")]          # (first year, last year, its function, what it was), oldest first
