"""The Chinese Nationalist Party's building in Little Bourke Street through the years: the warehouse, Walter Burley Griffin's front of 1921 with its screens and lanterns, and the front
as it is. The states are those of tools/bake/cities/melbourne_kmt_past.py, which says what each rests on, and last of all today's; `pieces(level)` gives what trinity_college.py's does, by its means.
"""
import trinity_college as T
from cities.melbourne_kmt_past import PAST
from cities.melbourne_little_bourke import kuo_min_tang

BASE = 20.0                                 # Little Bourke Street here, m AHD, and a little under
LEVELS = (None, 'mid')
def states(): return [(y0, y1, f()) for y0, y1, f, _ in PAST] + [(PAST[-1][1], 0, kuo_min_tang())]
def pieces(level=None): paints = {}; lots = T.building('kmt', level, paints, states()); names = list(paints); return [(v, f, names[p], y0, y1, rises) for v, f, p, y0, y1, rises in lots]
