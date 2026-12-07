# Draft: two faults in the City of Melbourne's transport activity counts

A draft for Viveka to send to the City of Melbourne's open data team, through the portal's contact form or the address
on the dataset's page. Written 7 December 2026. Every figure in it was read from the City's own published data that day;
the requests are at the end. Nothing has been sent.

---

**Subject: Two faults in the dataset "Transport activity counts"**

Dear Open Data team,

I use your open data in Living Melbourne (allthethings.wiki/living/melbourne/), a free public map that shows the city as
it is at this moment. I am writing to report two faults in the dataset "Transport activity counts"
(`transport-activity-counts`). Both can be seen in the published data, and I give the requests below so that you can
see them for yourselves.

**1. Since 2 pm on Wednesday 18 November 2026 the counts are about a twelfth of what they were.**

From the hour that begins at 2 pm on 18 November (03:00 UTC), every count line reports about one twelfth of what it
reported in the weeks before, in every class. Count line 45040 (`S4_QueensBridgeSt_Path_bn003`) shows the step. On that
day it counted 429 pedestrians in the hour from 11 am, 681 in the hour from noon and 655 in the hour from 1 pm; then 23
in the hour from 2 pm, 32 from 3 pm and 46 from 4 pm.

It is the same across the dataset. I compared weekdays from 23 November to 4 December with weekdays from 20 October to
17 November, line by line and hour by hour. The later counts are 0.086 of the earlier for pedestrians, 0.084 for
cyclists, 0.098 for e-scooters, 0.087 for cars and 0.081 for buses. The lines still write the same number of rows an
hour.

The streets did not empty. Your pedestrian counting system, which stands on many of the same streets, counted 913,302
people on 17 November, 935,741 on the 18th and 959,203 on the 19th.

A twelfth is what one would see if each hourly row now held one five-minute interval where it used to hold twelve. That
is a guess from outside, and you will know better.

**2. The rows have carried no geometry since about 1 November 2026.**

In the rows the API serves, `geometry` and `geo_point_2d` are null; the newest rows on 7 December are so. The monthly
archive files that the dataset's description links to still carry a geometry on every row, but they write it with
doubled braces, `{{"type":"GeometryCollection", ...}}`, which is not valid JSON. Replacing `{{` and `}}` with single
braces makes every row parse. I suspect this is why the portal stopped reading the geometry.

**The requests**

- The step on 18 November:
  `https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/transport-activity-counts/records?select=datetime,classcounts_pedestrian&where=countlineid=45040 and datetime >= date'2026-11-18T00:00:00Z' and datetime <= date'2026-11-18T06:00:00Z'&order_by=datetime`
- The null geometry:
  `.../transport-activity-counts/records?select=countlineid,datetime,geometry,geo_point_2d&order_by=datetime desc&limit=2`
- The archive with doubled braces:
  `https://archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads/2026/2026-12.csv.gz`
- The pedestrian counters' totals:
  `.../pedestrian-counting-system-monthly-counts-per-hour/records?select=sum(pedestriancount)&where=sensing_date = date'2026-11-18'`

Until the first fault is mended I am holding these counts back from the map, since I would rather show nothing than
numbers I know to be wrong. I would be grateful to hear when it is.

Thank you for publishing this dataset. It is the only live, open count of people cycling and riding scooters that I
have found in either Melbourne or Sydney, and the map is the better for it.

Yours sincerely,

Viveka
