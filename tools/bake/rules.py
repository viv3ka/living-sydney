"""The bake settings of the city CITY names (shared/cities/<id>.json): tools/bake/cities/<id>.py, as C."""
import importlib
from geo import CITY
C = importlib.import_module('cities.' + CITY['id'])
