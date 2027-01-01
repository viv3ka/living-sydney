"""A C C Farran Hall and its neighbours, Trinity College: one model of five buildings, each drawn in a module of its own with the parts in hall_parts.py.

  hall_farran.py    The dining hall: William Pritchard's timber hall of 1880, widened in stone in 1926 (Blackett and Forster), lengthened east in 1954-55, given a roof lantern in 2012, and
                    lengthened again in pale stone by Hayball with Lovell Chen, 2023-25. Broad slate roof, a slot of glass in its east gable, a clerestory 20 m long.
  hall_servery.py   The servery of 2025 in Sharwood Court: oak and glass behind two tiers of green glazed rods.
  hall_kitchens.py  The lower kitchens of 1884 (Blacket Brothers), now the cafe: two roofs, a higher one across them, a steep gable to the lawn, a ventilator. And the Kitchens, the servants' house
                    of 1891 (Arthur Blacket).
  hall_sharwood.py  The Sharwood Room, built in 1885-86 as the college's laboratory (Reed, Henderson and Smart).
  hall_past.py      What stood here from 1880 on, in eight states, drawn with the parts of these that are as old. Not on the map.

How it was measured
  The council's footprints (structures 815064, in part, and 815065, City of Melbourne 2023, CC BY 4.0) and its 3D Point Cloud 2018 (CC BY 4.0) give everything that stood in 2018: walls, ridges,
  eaves, the valley between the lower kitchens' roofs, chimneys, the old clerestory. The hall's east end, the servery and the link are newer than either. They were measured from photographs
  solved as cameras: sixteen photographs and some ninety points, solved together from surveyed corners of Leeper, Bishops' tower, the Kitchens and the Sharwood Room. Nearly all of them
  agree to within 3 pixels, and the sightlines meet Bishops' chimney, the ground and the roofs where the survey has them.
  Good to about 0.15 m: the Kitchens, the lower kitchens, the Sharwood Room, the servery's height and its bays. About 0.25 m: how far the servery stands into the court (its glass at a 57.0, its
  screen at a 59.1). The hall's east wall is at b 94.2, give or take 0.2, which agrees with the floor Hayball publishes, 305 square metres before and 410 after.

Sources, looked at and measured, never copied into the repository
  Hayball's pages on the hall, photographs by Thurston Empson (07 the east gable, 16 from the north, 09 the court at dusk, 28 and 33 inside) and Henry Lam (the court, square on; the cafe's three
    lancets from inside), and the same building in the Australian Institute of Architects' archive of awards (the court from the north-east; the hall's south side).
  Openwork, the court's landscape architects, work 057: the Kitchens' north side, the hall's entrance and the lower kitchens' gable, the court from the north-east, the Sharwood Room's north and
    east sides. Facade Industries: the court, and what stands on the servery's roof.
  The college: "Kitchens-2" (west front), "2010-Sharwood-Exterior-1" (south front), "Bulpadock" (the hall's west and south walls before 2023), and aerials of 2021 (the Sharwood Room's west side,
    the Kitchens' flat metal roof). Its story "A sense of place" has the dates and architects, A. J. Campbell's photograph of about 1900 (the lower kitchens' gable, whole, then also on the
    west), one of 1954 (the triple windows) and one of March 2012 (the lower kitchens' roofs from the west).
  Northrop, the engineers, on their page about the hall: ten photographs by Hayball and one of the site at work. Two gave what no other does: the hall from inside looking west (the spacing of its
    south windows, the far wall's corner, a glazed door to the link at b 78.5) and the court again (the shaft's top). The college's square-on photograph of Leeper's west front ("leeper-building")
    shows, at its left edge, the hall's south side with its buttresses, window frames and tracery, and the link's arched west end.
  No plan, elevation or planning drawing of the work of 2025 was found.

Two things that were supposed, and are now seen
  The link to Leeper. Its west end, flush with Leeper's front to 0.3 m, is a wall of the hall's brown stone with a glazed doorway under a low arch: the square-on photograph, and the view out through the
    hall's leaded window in Hayball's photograph 33 of 2025, so it still stands. At its east end pale stone now carries on past where its glass was (the two photographs of the hall from the
    south-east), so it is drawn to b 87.2, just out of their sight.
  The shaft hung with slates by Bishops'. Sightlines from two photographs (Facade Industries' of the court, Hayball's 09 at dusk) meet within 0.02 m, at b 58.34, a 42.29, z 55.09: 2 m south of where it was first
    drawn, and a metre taller. One corner moves about 0.15 m for a pixel.
The south windows stand 0.65 m further east than first drawn, at b 62.4, 66.15, 69.9 and 73.65: the point cloud's bright stone frames, the square-on photograph and the far wall's corner inside agree, to about 0.2 m.

Estimated
  The Kitchens' east wall either side of its gabled bay, one window to a floor (the survey has a gap where one of them would be; no photograph shows either); the lower kitchens' window north of
  their gable; the roofs between the servery, the hall and the lower kitchens, and the back of the plant screen; the south end, the south and west
  sides and the foot of the shaft by Bishops', and its slates below z 53; the link's middle and east end, behind Leeper; the clerestory's south side, drawn
  as its north. Chimney tops follow four photographs, 0.5 m above the cloud, which rounds such things off. The ventilator is as it was rebuilt by 2025, half a metre lower than in 2012.
  Which windows are lit is the app's choice; nothing is floodlit.
The hall's stones are laid by the rule of the real ones, not copied one by one. That rule for 2025 was measured on the north-east corner and the gable: courses 0.158 m high in pairs, stones 0.4, 0.6 or 0.8 m
  long, now and then one two courses deep, every corner stone in both walls. For 1926 it is read by eye from the photograph of the north side before 1954. The west wall beside Bishops' is laid the same way as far as the
  photographs show it, to a 30.15; the rest, in the gap behind Bishops', is plain. The west door and its dressings are older readings.
The stones' faces are the app's stone paints: split stone on the hall's walls and buttresses, weathered dressed stone on the dressings of 1926 and on the Kitchens' and the Sharwood Room's. The brick
  walls and stacks are its English bond, a course of stretchers and a course of headers, which photographs show brick by brick on the lower kitchens, the Kitchens and the Sharwood Room; on the chimneys
  of the past versions it is likely, and the court range of 1962 is likely stretcher bond. Plain: the sawn
  stone of 2025, which is new, the mortar, and the bluestone.
Left out: leading, slate courses, the carving in the lancets' heads, string lights, furniture, planters and paving, creeper except on the Kitchens' north side, where it covers the wall.
"""
from cities.trinity.kit import Kit
from cities.trinity.hall_farran import farran
from cities.trinity.hall_servery import servery
from cities.trinity.hall_kitchens import lower_kitchens, kitchens
from cities.trinity.hall_sharwood import sharwood

TOP, PLOT, MOST = 58.8, (57.75, 94.75, 24.05, 94.1), 65000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have


def hall():
    """Farran Hall, its servery, the lower kitchens, the Kitchens and the Sharwood Room."""
    k = Kit()
    for part in (farran, servery, lower_kitchens, kitchens, sharwood): part(k)
    return k.out('A C C Farran Hall and the Kitchens')
