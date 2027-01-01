"""What stood at Trinity College's south-west corner before today (lodges.py), in the same frame and from the same parts. Checked by .geo/trinity/tools/past.sh lodges.

1946 to 1960: the Deanery alone. It is not on the university's plan of 1919, and the Warden, Ronald Cowan, is photographed with his family in its drive in the college's timeline at 1946, the year he was
appointed. When it was built between those dates was not found, so the version begins with the year it is first known. It is drawn as it is now: no earlier view of its outside was found, and its
renovation of 2008 is recorded without saying what changed.

1960 to 2010: the Warden's Lodge, as McGlashan and Everist built it, with the Deanery beside it, and no pavilion or link. What differs from today is read from Peter Elliott's drawings of 2010:
  west wall    two openings since filled, y -0.11 to -1.36 and -6.60 to -8.70 (the plan's wall is drawn thin and hatched there), so once windows; their height is taken from the others
  south-west   the corner window ran on west to x -11.67 (the same hatching)
  entrance     closed by three leaves of upright slats, on the north elevation though gone in the college's later photograph; taken to be original
  not known    what stood in the west wall where the link's door now is (drawn as a window), and the steps to the south door before the timber ones (drawn as two of brick)
The wall along Tin Alley is assumed to be as old as the lodge.
"""
from cities.trinity.lodges import start, street_wall
from cities.trinity.lodges_warden import warden
from cities.trinity.lodges_deanery import deanery


def deanery_alone():
    k, _ = start(); deanery(k); return k.out('The Deanery')


def wardens_lodge():
    k, L = start(); warden(k, L, first=True); deanery(k); street_wall(k, L); return k.out("The Warden's Lodge and the Deanery")


PAST = [(1946, 1960, deanery_alone, 'the Deanery alone'), (1960, 2010, wardens_lodge, "the Warden's Lodge as built, before the Theological School's pavilion")]
