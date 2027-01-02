"""The Evan Burge Building, Trinity College, as it stood before today: two states, both cut from today's model (evan_burge.py, `building(year)`), so that
what survives is the same geometry to the millimetre. Before 1995 the plot was garden, a path and the end of a tennis court.

  1996-2016, standing alone. The verandah is open on both floors, with a balustrade of thin steel bars in each of its seven upper openings and in the one at the
    north end. Rests on the photograph of 1997 (Architecture Australia) and that of 2008 (the college's timeline), each fitted with a camera and agreeing with the
    model to about 0.1 m; and on an aerial from before June 2014 for the roof. Its plant had no platform over it in the photograph of November 2016.
  2016-2026, joined to the Gateway Building by a bridge that lands in the seventh opening, which so has no balustrade (Kane Constructions' dusk
    photograph). The bridge belongs to gateway.py and is not drawn here. The platform over the roof's plant is in the point cloud of 2018; its year is not known.

The south wall before the bridge is in no photograph found: it is today's. Kosloff Architecture's refit of 2026 closed the upper verandah, and is where today's model begins.
Opened 19 April 1996. The Gateway Building opened in August 2016; the bridge's own date was not found. Dossier: history-south, 2 January 2027.
"""
from cities.trinity.evan_burge import building


def standing_alone(): return building(1996)
def with_the_bridge(): return building(2018)


PAST = [(1996, 2016, standing_alone, 'standing alone, its verandah open on both floors'), (2016, 2026, with_the_bridge, 'joined to the Gateway Building by a bridge, the upper verandah still open')]
