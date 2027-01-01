"""What stood at Trinity College's south-west corner before today (lodges.py), in the same frame and from the same parts. Checked by .geo/trinity/tools/past.sh lodges.

Researched by the history session: .geo/trinity/history/lodges/DOSSIER.md.

1935 to 1960: the Deanery and its garage alone. Before it, the college's drive crossed this ground. The Dean "moved into the new Deanery" shortly after marrying late in 1935 (Fleur-de-Lys, November
1936). Its north front is read from a photograph of 1937, and it is today's but for two
things that photograph shows: the porch open and dark, where the cloud of 2018 has glazed doors, and the garage's roof slated, now pale sheet. When either changed is not known, so the lodge's version below
has them as they are today. No other alteration outside is recorded; the renovation of 2008 is, without saying what changed.

1960 to 2010: the Warden's Lodge, as McGlashan and Everist built it (begun late in 1959: Fleur-de-Lys, November 1959), with the Deanery beside it, and no pavilion or link. What differs from today is read from Peter Elliott's drawings of 2010:
  west wall    two openings since filled, y -0.11 to -1.36 and -6.60 to -8.70 (the plan's wall is drawn thin and hatched there), so once windows; their height is taken from the others
  south-west   the corner window ran on west to x -11.67 (the same hatching)
  entrance     closed by three leaves of upright slats, on the north elevation though gone in the college's later photograph; taken to be original
  not known    what stood in the west wall where the link's door now is (drawn as brick), and the steps to the south door before the timber ones (drawn as two of brick)
Nothing was built on this ground before 1935: the plans of 1897 and 1919 show the college's gate and drive crossing it, but not what the gate looked like, so neither is drawn.
The wall along Tin Alley is assumed to be as old as the lodge.
"""
from cities.trinity.lodges import start, street_wall
from cities.trinity.lodges_warden import warden
from cities.trinity.lodges_deanery import deanery


def deanery_alone():
    k, _ = start(); deanery(k, first=True); return k.out('The Deanery')


def wardens_lodge():
    k, L = start(); warden(k, L, first=True); deanery(k); street_wall(k, L); return k.out("The Warden's Lodge and the Deanery")


PAST = [(1935, 1960, deanery_alone, 'the Deanery alone'), (1960, 2010, wardens_lodge, "the Warden's Lodge as built, before the Theological School's pavilion")]
