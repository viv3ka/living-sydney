"""Leeper's past: the Provost's Lodge of 1872, and the Warden's Lodge of 1878 to 1965. Both are drawn by leeper.lodge(year), so every stone that
survives is the very stone of today's model, in the same place.

The building has hardly changed outside: its outline on the Board of Works' plan of 1897 fits today's within 0.25 m, and every window of the west front in
the State Library's photograph of about 1888 is there now. What has changed is its doors, its creeper, and what stood against its north wall.

1872 to 1878. The lodge alone in a paddock. One west door, at a 6.58, as the college's photograph of 1876 shows it: a four-centred arch in a square frame,
  panelled doors standing in it. No creeper: the walls of 1876 are clean. The north wall bare to the ground.
  Sure: the door, its arch, shields and label; the clean walls; that there was no second door (The Argus, 14 June 1878, reports it made). A guess: what stood
  where the second door is now. No picture from before 1878 was found; a single light like its two neighbours is drawn.
1878 to 1965. Frederick Wyatt's door for the principal, at a 12.09, filled by a pair of leaves to the head of its arch, with no light over them
  as now. The west front under creeper as the State Library's H11701 shows it about 1888, up to the gutter at either end and up the great stack, its edge
  traced from that picture. At the back the creeper is that of 1902 to about 1936 (Trinity College Archives, MM 002974 and MM 002859), to the sills of
  the upper windows; how far it had grown there in 1888 is not known. The creeper on the south gable is left off: no picture of these years shows enough
  of it. Ends in 1965, likely but not sure: the old door was open in 1947 (MM 002602) and glazed by February 1970 (MM 007213),
  and The Fleur-de-Lys of November 1965 reports a renovation that put the college's new arms in the south window and speaks of the main door as past.
Both: no roof vent, soil pipes or lantern; the circles of both bays all leaded in diamonds, as the photograph of 1902 shows one of them; a second small
  window low in the north wall, seen in 1954 (MM 003262). Left out: an arched door near it, which may belong to the kitchen built against that wall. That kitchen, the
  Warden's own of about 1891, and the timber link to the hall, both gone by 1955, stand on the hall's plot and are the hall's to draw. The stacks were rebuilt in 2012, to the forms of 1888.

Sources, with their pictures, are in the history session's dossier of 2 January 2027.
"""
from cities.trinity.leeper import lodge


def provosts_lodge(): return lodge(1875, "Provost's Lodge")
def wardens_lodge(): return lodge(1888, "Warden's Lodge")


PAST = [(1872, 1878, provosts_lodge, "the lodge alone, with one west door and clean walls"), (1878, 1965, wardens_lodge, "two west doors, under creeper")]
