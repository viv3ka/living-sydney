"""The bake settings of the city in shared/city.json: tools/bake/cities/<id>.py, as C."""
import importlib
from geo import CITY
C = importlib.import_module('cities.' + CITY['id'])
