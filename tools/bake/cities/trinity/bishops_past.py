"""Bishops' as it was. Each version is today's model (cities/trinity/bishops.py) drawn for a year, so what survives is the same geometry; only the
differences are written there.

Before 1878 the plot was paddock.

1878-1883  Bishops' new and standing free (Frederick Wyatt; opened 17 June 1878). As today but for these:
           the north-west corner open, its old wall at b 49.9 banded like the rest, with one light to each floor;
           moulded stone caps on the four west chimneys, where today's are brick and slab;
           the panel under the tower's first-floor pair plain brick, with no tablet; no handrails, no iron S ties on the gablets; pale paint on the
           sashes, and on the louvres, which are dark in Murray's picture; the bay gable's stone quatrefoil glazed in small diamonds; no creeper.
           Sure: Charles Nettleton's photograph of 1878 (Trinity College Archives MM 000764) and J. W. Lindt's of late 1882 or early 1883 (State Library
           Victoria H2008.59/29) agree on all of it but the glazing, which is likely: Neil Murray's picture of 1945-54 shows it, and Lindt's seems to.
1883-1957  Joined to Clarke's at the north end, and under creeper, which covers the fronts below the first-floor sills and the tower to its quatrefoils. The
           creeper's edge is traced from Murray's picture (State Library Victoria H88.33/169); in 1882 there was none and by about 1888 it already
           covered the tower and the south wing, so these years are drawn at their fullest. Likely: on the south wing's long front and north of the gablets
           no sharp picture shows its edge, and it is a guess there.
1957       A wing of bathrooms filled the north-west corner (MM 003012 to 003014): today's form, near enough.

How they line up. Nettleton's camera was solved from twelve surveyed corners, which fall within about 10 pixels of 1400, or 0.3 m; Lindt's and Murray's from
about a dozen each, within 0.1 to 0.2 m. The old corner wall was placed in Nettleton's: b 49.9 from the council's footprint and the dossier, its lights'
middle at a 65.9, its corner at a 67.4, where the survey has 67.36.
That print hides the wall south of a 64.7 behind the eight-sided bay. MM 003014 of 1957 shows two more lights there, at a 62.5 on both floors and at
64.06 on the ground floor, known by one foot stone; the one over it is supposed.

Guesses: the north end, which no picture shows, is given the bands and no windows; the dates when the west chimneys' caps, the sashes' paint, the ties and the
tablet changed are not known, so the first three keep their first form until 1957 and the tablet is left off. Left out: the bell, hung by 1883, and the tall
flue that stood against the tower about 1950.
"""
from cities.trinity.bishops import bishops, WING, JOINED


def new_building(): return bishops(1878)
def creepered(): return bishops(1950)


PAST = [(1878, JOINED, new_building, "Bishops' new, standing free, its north-west corner open"), (JOINED, WING, creepered, "joined to Clarke's, under creeper, the corner still open")]
