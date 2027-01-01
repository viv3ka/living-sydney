"""The Summer House as it was first used, a pavilion beside the Warden's tennis court (its form of today is summer_house.py, whose walls, roof and
garden wall this shares).

It rests on two photographs of 1928-1929 in Trinity College Collections on Flickr, both solved against the surveyed roof: "The Summerhouse", MM 008388
(52716908630), and "View north towards the Summerhouse and the Warden's tenniscourts" (52716964818). They show the same room, with these differences:
the east opening's two leaves folded out, the room open behind a cream post, and a blind rolled up over it; cream bargeboards; new tiles, all of a
colour; window frames and gutters of a middle tone; a timber rail along the piers where there is steel now; and boxes of flowers under the windows
and along the garden wall. The leaves' angles are read from the first photograph, to about 10 degrees.

Estimated: every colour, from sepia; the north side, which neither photograph shows, and is drawn as it is now, but without its downpipe; and the west end of
the garden wall, hidden by shrubs, also as now. Left out: the climbing plants, and the court's posts and netting. The first year is the college's "mid 1920s". When each thing was
changed is not recorded in anything found; by the centenary of the foundation stone in 1970 (Flickr 49421626003, 49421625843) the south side was under creeper and its
window frames white, so the version ends there.
"""
from cities.trinity.summer_house import room


def summer_house_1928(): return room(old=True)


PAST = [(1925, 1970, summer_house_1928, "the pavilion beside the Warden's tennis court")]          # (first year, last year, its function, what it was), oldest first
