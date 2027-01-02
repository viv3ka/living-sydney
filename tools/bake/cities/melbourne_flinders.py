"""The buildings across Flinders Street from Flinders Street Station, from Swanston Street west past Elizabeth Street to Mill Place: hand-built as painted pieces
(cities/painted.py), each in a file of its own in cities/flinders/, drawn with the parts in cities/flinders/kit.py.

  Young & Jackson's, on the corner of Swanston Street (1853 to 1875), and the stone shop beside it, 222 Flinders Street
  238 Flinders Street, a stepped tower of 1932; 244, with its stepped parapet; 250, a warehouse front on the corner of Degraves Street
  The Mutual Store (Reed, Smart and Tappin, 1891), the Empire Building beside it (Nahum Barnet, 1906), and the flats of 2006 behind and above them
  The DoubleTree (1977) and Riverview House (1972) as far as Elizabeth Street
  Hosies (1955), with Richard Beck's mural, and the Rocke Tompsitt Building (1908) beyond it

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), tiles +015_+010, +015_+011, +016_+010 and +016_+011, good to about 0.25 m: every front's plane, parapet, cornice and
    roof, the awnings and the street's own levels.
  City of Melbourne, 2023 building footprints (CC BY 4.0): the plans and set-backs (structures 815722, 809217, 814052, 801339, 805487, 806304,
    813650, 814888, 814766, 816565). The council has the Mutual Store and the Empire Building as one structure.
  City of Melbourne, buildings by year (CC BY 4.0): construction years, several of them rounded.
  Photographs on Wikimedia Commons, each named in the file of the building it was used for. Their cameras are solved from the survey's corners and levels,
    and the fronts flattened to scale, so that windows, cornices and ornament are read off as from a drawing. Nothing is copied from them.

The building site over Town Hall Station, between 222 and 238 and up Swanston Street, is drawn as it stood in September 2026 (townhall.py) and will need redrawing.

Left out: tenants' names and signs, but for Young & Jackson's own gold letters and the Empire's. The night lighting (Young & Jackson's floodlit, as a
photograph shows it; shopfronts, awnings and some windows lit elsewhere) is otherwise a guess.
"""
from cities.flinders.youngjackson import youngjackson
from cities.flinders.dangerfield import dangerfield
from cities.flinders.unilodge import unilodge
from cities.flinders.pair import stepped, warehouse
from cities.flinders.mutual import mutual
from cities.flinders.empire import empire, apartments
from cities.flinders.townhall import townhall
from cities.flinders.doubletree import doubletree
from cities.flinders.riverview import riverview
from cities.flinders.hosies import hosies
from cities.flinders.rocke import rocke

ROW = {'815722', '809217', '814052', '801339', '805487', '806304', '813650', '814888', '814766', '816565',
       '900434', '901135'}              # the last two: the station builders' offices of 2023, since gone
BUILDINGS = (youngjackson, dangerfield, unilodge, stepped, warehouse, mutual, empire, apartments, townhall, doubletree, riverview, hosies, rocke)


def flinders_street_row(): return [m for f in BUILDINGS for m in f()]
