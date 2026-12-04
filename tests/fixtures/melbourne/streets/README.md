# City of Melbourne street sensors: replies to the adapter's own queries

Captured 2026-12-04 between 06:18 and 06:33 UTC (5:18–5:33 pm in Melbourne) from the City of Melbourne's open data portal
(`https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/…/exports/json`), CC BY 4.0, © City of Melbourne.
Each file is the reply to the query `server/src/adapters/roads/melbourne-sensors.ts` sends, trimmed to a few rows. Nothing
was edited inside a row.

Pedestrians, trimmed to the six sensors in `../com-pedestrian-sensor-locations.json` (3, 5, 9, 11, 12, 14):

- `pedestrian-alive.json`: `pedestrian-counting-system-past-hour-counts-per-minute`,
  `select=location_id,max(sensing_datetime) as last&group_by=location_id`. The newest minute was 05:55 UTC.
- `pedestrian-quarter.json`: the same table summed per sensor (`sum(total_of_directions) as total_of_directions`, and so for
  `direction_1` and `direction_2`) for 05:30–05:45 UTC, the newest complete quarter-hour.
- `pedestrian-hour.json`: the same sums for 04:00–05:00 UTC (3–4 pm), the newest complete clock hour.
- `pedestrian-usual.json`: `pedestrian-counting-system-monthly-counts-per-hour`,
  `select=location_id,hourday,avg(pedestriancount) as n,count(*) as days`, `group_by=location_id,hourday`, over the eight
  Fridays before 4 December; trimmed to hours 14–16.

Parking bays, trimmed to two road segments (20141, Exhibition Street between Little Collins Street and Bourke Street;
22048) and two parking zones whose bays the register does not place on a segment (7183; 7934, whose rows had stopped
coming in the newest batch):

- `parking-sensors.json`: `on-street-parking-bay-sensors`, `select=kerbsideid,zone_number,location`.
- `parking-bays.json`: `on-street-parking-bays`, `select=kerbsideid,roadsegmentid,roadsegmentdescription`,
  `where=kerbsideid is not null`.
- `parking-recent.json`: `on-street-parking-bay-sensors`, `select=kerbsideid,status_description,status_timestamp,lastupdated`,
  `where=status_timestamp >= now(hours=-24)`, fetched at 06:33 UTC. The newest batch (`lastupdated`) was 06:31:02 UTC;
  rows behind a silent relay kept 01:15:01.
