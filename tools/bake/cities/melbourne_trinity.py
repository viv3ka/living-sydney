"""Trinity College, Royal Parade, Parkville: the college's buildings round the Bulpadock, hand-built as painted pieces
(cities/painted.py), each in a file of its own in cities/trinity/, drawn with the parts in cities/trinity/kit.py.

  Leeper (Leonard Terry, 1870-72), first the Warden's lodge: two gabled ranges of brown sandstone side by side, a wing to the east, bays at
    the foot of its gables, and a chimney that climbs the whole west front.
  Bishops' (1878): dark brick banded in red and cream, a bell tower under a tall slate cap with iron cresting, a gable with a two-storey bay,
    two gablets and an eight-sided corner bay.
  Clarke's (Edmund Blacket, 1883-87): dark brick and pale stone under a double roof, a cloister all along the south front, broken by a gabled entrance.
  Behan (1933-35): three floors of Barrabool sandstone under a steep roof, six chimneys, and a cloister of nine arches to the east.
  The Horsfall Chapel (Alexander North, 1911-17): red brick, tapering as it rises; six turrets with stone spirelets, a great window sunk in
    rings of moulded brick over a stone porch, a low vestry to the north, and a green copper fleche.
  A C C Farran Hall (the 1880 hall, widened in 1925 and 1954, rebuilt by Hayball with Lovell Chen, 2025) with the servery behind its green
    rods, the lower kitchens, the Kitchens and the Sharwood Room; the Summer House.
  Cowan (1963-65), Jeopardy (1958), the Evan Burge Building (1995-96), Gourlay (2007), the Gateway Building (McIldowie Partners, 2016) and the
    Dorothy Jane Ryall Building (Hayball, 2020); the Old Warden's Lodge round its courtyard, the Theological School beside it, and the Deanery.

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), tiles +014_+015 and +014_+016, good to about 0.25 m: every ridge, eave, parapet, chimney,
    turret and spire of what stood then, and the ground beside each building.
  City of Melbourne, 2023 building footprints (CC BY 4.0): the plans, and the Ryall Building, which is newer than the cloud (structures 815064,
    815060, 815054, 815049, 815048, 815053, 815055, 819215, 815059, 815058, 815047, 815056, 815065, 901430). Structure 903261, a gabled tent 30 m
    long on the lawn in 2023, is taken to be the dining hall's stand-in while that was rebuilt, and is left out.
  Photographs on Wikimedia Commons: "Parkville - University of Melbourne (Trinity College Chapel)", "Trinity College Theological School, Melbourne"
    and "Trinity College Chapel Entrance, University of Melbourne ... (4598337617)" (the chapel's west front); "Trinity College's Church" (its
    north side); "Trinity College Behan Building ... (4598955422)"; "Trinity College Clarke's Building ... (4598333909)"; "Trinity college university
    of melbourne" and "Trinity College'" (Bishops'); "Trinity College Leeper Building Window Detail (4598952950)".
  The college's page "Trinity and buildings", Hayball's on the hall and McIldowie Partners' north elevation of the Gateway Building (on
    ArchDaily), looked at for composition, levels and colour; nothing is copied from them. Dates and names are the college's and Wikipedia's.

Read off photographs, to about 0.4 m: windows, arches, string courses. Estimated: the spacing of the cloister and windows on Clarke's, the
backs of Clarke's, Bishops' and Behan, the chapel's south side and east window, how far the hall of 2025 reaches east and how deep the
servery is, all the walls of Gourlay, Evan Burge and the Deanery, which no photograph found shows,
the low common room at the Ryall Building's south end, and which windows are lit. Nothing is
floodlit: no night photograph was found. Left out: creepers on the walls, leading, carving, the cloisters' furniture, and the bull.
"""
from cities.trinity.chapel import chapel
from cities.trinity.behan import behan
from cities.trinity.clarkes import clarkes
from cities.trinity.bishops import bishops
from cities.trinity.leeper import leeper
from cities.trinity.hall import hall
from cities.trinity.summer_house import summer_house
from cities.trinity.cowan import cowan
from cities.trinity.jeopardy import jeopardy
from cities.trinity.evan_burge import evan_burge
from cities.trinity.gourlay import gourlay
from cities.trinity.gateway import gateway
from cities.trinity.ryall import ryall
from cities.trinity.lodges import lodges
from cities.trinity.kit import LON, LAT, AXIS

COLLEGE = {'815064', '815060', '815054', '815049', '815048', '815053', '815055', '819215', '815059', '815058', '815047', '815056', '815065', '901430', '903261', '815046'}
BUILDINGS = (chapel, behan, clarkes, bishops, leeper, hall, summer_house, cowan, jeopardy, evan_burge, gourlay, gateway, ryall, lodges)


def trinity_college(): return [m for f in BUILDINGS for m in f()]
