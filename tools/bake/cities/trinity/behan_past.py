"""Behan as it stood before today (cities/trinity/behan.py), every form of it that the evidence shows, oldest first. All are `wing`, today's own geometry on the same
frame and levels, so what has survived is the same stone in the same place; each only leaves out or adds what its date requires.

1934  Half built. From one photograph (MM 000175, Trinity College Archives; the college's timeline prints it under 1935), from the drive, nearly square on. The east
      wall is up to between 52.1 and 52.5 m, measured bay by bay against the sills and the buttresses' heads, to about 0.15 m: sills alone in the three southern top windows,
      jambs in the next two, whole frames in the northern five. The cloister has its arches and its string, its parapet only from a 47.4 to 53.5 and no coping, shields or
      steps. No roof, no chimneys. A derrick stands on the walls with "SWANSON BROS. BUILDERS" along its jib, and Grant names them too; a cabin,
      poles, a boarded hoist over the southern entrance bay, two raking cross walls, and a timber gantry before the cloister.
      Estimated: everything that front hides, which is the west side's height (low, since sky shows through the upper openings), the ends, and how deep the derrick, the cross walls and the gantry
      stood. Whether the lower windows were glazed cannot be told; they are dark.
1935  Opened, the same both ways from its middle, ending at its southern pair of chimneys, a 24.56 m: a blank gable with a flue's shallow breast up it under each stack and one
      small window near the top. From "Newly completed Behan building from Royal Parade 1935"; The Fleur-de-Lys of October 1935, from the gate and from the lawn; MM 002860,
      c. 1936, the north end; MM 002626 of 1947 and MM 003055 of c. 1957, close views of the front; MM 003058, the south gable across the lawn. The line of that end is where the
      slates, the gutter and the windows change today, where the cloister stops, and where a buttress stands on both fronts. Estimated: how far the breasts
      stood out (0.4 m), and the copper, drawn green as today, which was brown when new.
1964  Lengthened over the vacation of 1963-64 by Mockridge, Stahle and Mitchell (James Grant, Perspective of a Century, 1972, pages 67 and 68; the college's timeline says 1964): 5.5 m to the south in brick behind stone corners, its western downpipe at the joint. The form of today, without the
      flue and the two steel pipes at the north-eastern chimney: they are absent about 1936 and there in a photograph of May 2010, and no source seen says when between they came.
      So the end of this version, 2010, is the latest it can be.

Before 1933 the plot was open ground (plans of 1897 and 1919, the aerial of 1923), so nothing older is drawn. Blackett and Forster's scheme of 1920, three quadrangles of which
this wing was the first two blocks, went no further and is not drawn.
"""
from cities.trinity.behan import wing, A0, FIRST


def behan_1934(): return wing(FIRST, soot_=False, site=True)
def behan_1935(): return wing(FIRST, soot_=False)
def behan_1964(): return wing(A0, flues=False)


PAST = [(1934, 1935, behan_1934, 'half built, under its derrick'),
        (1935, 1964, behan_1935, 'the wing as first built, ending at its southern chimneys'),
        (1964, 2010, behan_1964, 'lengthened to the south, before the flues at its north end')]
