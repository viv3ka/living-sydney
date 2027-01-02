"""The gate of Luna Park, Milsons Point, through its faces since 1935: the states of tools/bake/cities/sydney_luna_park_past.py, which says what each rests on, and
last of all today's. `pieces(level)` gives what trinity_college.py's does, and by its means: what stood through a change is kept once, with the years it stood.
"""
import trinity_college as T
from cities.sydney_luna_park import gate
from cities.sydney_luna_park_past import PAST, SINCE

BASE = 3.0                                  # the boardwalk, m above the sea, and a little under: what goes up goes up from here
LEVELS = (None, 'mid')
def states(): return [(y0, y1, f()) for y0, y1, f, _ in PAST] + [(SINCE, 0, gate())]
def pieces(level=None): paints = {}; lots = T.building('luna_park', level, paints, states()); names = list(paints); return [(v, f, names[p], y0, y1, rises) for v, f, p, y0, y1, rises in lots]
