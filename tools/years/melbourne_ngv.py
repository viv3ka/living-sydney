"""The National Gallery of Victoria through the years: the hall of Wirth's Park that stood on its plot, the building of it, the gallery of 1968 about its open
courts, and the gallery as it was rebuilt in 2003. The states are those of tools/bake/cities/melbourne_ngv_past.py, which says what each rests on, and last of all
today's. `pieces(level)` gives what trinity_college.py's does, and by its means: what stood through a change is kept once, with the years it stood.
"""
import trinity_college as T
from cities.melbourne_ngv import ngv
from cities.melbourne_ngv_past import PAST

BASE = 8.0                                  # the forecourt, m AHD, and a little under: what goes up goes up from here
LEVELS = (None, 'mid')
def states(): return [(y0, y1, f()) for y0, y1, f, _ in PAST] + [(PAST[-1][1], 0, ngv())]
def pieces(level=None): paints = {}; lots = T.building('ngv', level, paints, states()); names = list(paints); return [(v, f, names[p], y0, y1, rises) for v, f, p, y0, y1, rises in lots]
