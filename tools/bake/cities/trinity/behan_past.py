"""Behan as it was before today (cities/trinity/behan.py): one state, from its opening in 1935 until it was "extended slightly in 1964" (the college's
timeline, trinity-college.shorthandstories.com/timeline-150-years-of-trinity, 1935).

Until then the wing was the same both ways from its middle and ended at its southern pair of chimneys, a 24.56 m: a blank gable with a flue's shallow breast up
it under each stack and one small window near the top. The north end was as it is, but for a flue and two steel pipes added later by its eastern stack.
Before 1933 the plot was open ground (plans of 1897 and 1919, the aerial of 1923), so nothing older is drawn. It is today's own geometry (`wing`) from that end northward, without the added
5.5 m, its two-light windows, its darker slates and gutter, and the downpipe at the joint.

It rests on the college's photographs: "Newly completed Behan building from Royal Parade 1935", whose right-hand end is this gable with the chimney on it;
"MM 003058", looking north, and the magazine The Fleur-de-Lys of October 1935, from the gate, which show the gable, the breasts and the window; a view of the south chimney standing on the gable from cars parked in front,
about 1957. The place of the end is today's: the line where the slates, the gutter and the windows change, where the cloister stops, and where a buttress
stands on both fronts. The symmetry agrees with it to 0.1 m.

Estimated: how far the breasts stood out (the chimneys' own southern faces, 0.4 m), and the colours, which are today's: the copper was
brown when new, and the soot on the north-eastern chimney is later than 1935 by an unknown number of years.
"""
from cities.trinity.behan import wing, FIRST


def behan_1935(): return wing(FIRST)


PAST = [(1935, 1964, behan_1935, 'the wing as first built, ending at its southern chimneys')]
