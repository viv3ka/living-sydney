"""The Old Warden's Lodge, the Theological School's pavilion and the Deanery, Trinity College, at its south-west corner by Royal Parade and Tin Alley.

The Old Warden's Lodge (structure 815058): McGlashan and Everist, 1960, "designed in the late 1950s as a private home for the Warden and his family". Cream brick under a low slate roof
with a deep dark fascia, tall slots of glass from the soffit to the ground, and every room off a glazed corridor round a court.
The Theological School's pavilion (815059): Peter Elliott Architecture + Urban Design, 2010, with the lodge's refurbishment. A metal box framing one great window to the lawn and the chapel, two
roof lanterns, a ribbed store, a grey brick wall to Royal Parade, and a glazed link under a timber canopy.
The Deanery (815047) and its garage (815046): built in 1935 or the first weeks of 1936, renovated 2008; its architect was not found. Rough-faced sandstone with mullioned windows, slate, steep gables,
an upper floor in the roof. What stood here before today is in lodges_past.py.

Drawn in lodges_warden.py, lodges_school.py and lodges_deanery.py, each with its table of every face and the evidence for it; what they share is in lodges_parts.py.

Sources
  drawings     Peter Elliott's plan, four elevations and section, 1:200 (architectures.jidipi.com/j00032250): every opening, panel, rib and level of the lodge and the pavilion, to about 0.05 m
  cloud        City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): roofs, eaves, chimneys, walls, the boundary walls, and nearly all of the Deanery. The drawings lie on it within 0.2 m
  footprints   City of Melbourne 2023 (CC BY 4.0): plans and tiers; the Deanery's canted bay
  photographs  John Gollings' ten of the pavilion and the court, 2010 (same page); the college's OWL.jpg, taken from the north-east, about 28 m from the lodge's front; Peter Clarke's two and Kane
               Constructions' one of the Gateway Building, with the Deanery and its street wall at their edges. Four were solved for their cameras and the model drawn through them: its edges fall
               within 1 or 2 pixels in 1200 of the photographs' at the median. Where building and drawing differ (the pavilion's south window) the photograph is followed
               Trinity College Archives MM 002838 (1937) has the Deanery's north front.
  words        the history session's dossier (.geo/trinity/history/lodges); the college's pages on its buildings and its timeline of 150 years; "Historical Jeopardy" (2013) and the architects' text for the lodge's authorship

Estimated: the height of the lodge's two bathroom strips on the east; the planting and the pool's exact place in the court; most of the Deanery's windows (its table says which), its
west side under a tree; the floor of the enclosure by Royal Parade, known from the cloud alone; that only glass is lit at night.
The Deanery's stones are of the size and in the thin, irregular courses of the 1937 photograph, not traced one by one.
The brick, cream and grey, is smooth and of ordinary size: 82 to 86 mm a course in OWL.jpg, against the surveyed window. Its courses are the app's (painted.BRICK), where the checkout has that paint.
The Deanery's frames and chimney caps are in plain paint: the photographs show them evenly pale and nearly neutral, with no grain or stain, and do not settle whether they are stone or cement.
Left out: slates, the sign, lamps and loose furniture, the clipped growth along the top of the Deanery's street wall, the gate beside the Gateway Building.
"""
from cities.trinity.kit import Kit
from cities.trinity.lodges_parts import turned_frame, along
from cities.trinity.lodges_warden import warden
from cities.trinity.lodges_school import school
from cities.trinity.lodges_deanery import deanery
from cities.trinity.lodges_stone import paints

TOP, PLOT, MOST = 49.0, (-41.3, 39.2, -117.8, -82.2), 32000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def start(): k = Kit(); return k, turned_frame(k.F, -12.70, -102.0, 2.27)


def lodges():
    """The Old Warden's Lodge round its courtyard, the Theological School beside it, and the Deanery."""
    k, L = start(); warden(k, L); school(k, L); deanery(k); street_wall(k, L); return k.out("Old Warden's Lodge and the Deanery")


def street_wall(k, L, west=-21.05):
    """The cream brick wall along Tin Alley, with its piers."""
    tan, = paints(k, ('#d8c49a',), paint='BRICK'); N = L.wall(0, -13.66, 'N'); y = -.0082 * (west + 21.05)
    L.plan(tan, [(west, -13.72 + y), (13.0, -14.0), (13.0, -13.77), (west, -13.49 + y)], 38.3, 41.88); L.plan(tan, [(13.0, -14.0), (25.6, -14.1), (25.6, -13.87), (13.0, -13.77)], 38.3, 42.55)
    for x in (-15.2, -6.4, -2.8, .8, 4.4, 8.0, 11.6): along(N, -x).box(tan, -.24, .24, 38.3, 41.95, -.4, .1)
