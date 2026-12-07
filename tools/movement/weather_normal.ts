/** shared/movement/<id>/weather-normal.json: the divisors that set the weather's multipliers against their mean over a year
 *  (server/src/movement/conditions.ts, `Normal`), from a year of the city's hourly weather downloaded from Open-Meteo's
 *  archive (CC BY 4.0). This script reads the download and asks no provider; the download is one request, made apart:
 *
 *    curl -o .geo/<id>/weather-year.json 'https://archive-api.open-meteo.com/v1/archive?latitude=<lat>&longitude=<lon>
 *      &start_date=2025-12-01&end_date=2026-11-30&hourly=temperature_2m,apparent_temperature,precipitation,wind_speed_10m,
 *      wind_gusts_10m&wind_speed_unit=ms&timezone=<the city's time zone>'
 *    CITY=<id> npx tsx tools/movement/weather_normal.ts .geo/<id>/weather-year.json
 *
 *  (latitude, longitude and time zone from shared/cities/<id>.json: the city's centre.) */
import { readFileSync, writeFileSync } from 'node:fs';
import { CITY } from '../../shared/city.ts';
import { parameters } from '../../shared/movement/parameters.ts';
import { normalFrom } from '../../server/src/movement/conditions.ts';

const a = JSON.parse(readFileSync(process.argv[2], 'utf8')), h = a.hourly;
if (a.timezone !== CITY.timeZone) throw new Error(`the download is in ${a.timezone}, not ${CITY.timeZone}: ask for timezone=${CITY.timeZone}`);
if (a.hourly_units?.wind_speed_10m !== 'm/s') throw new Error('ask for wind_speed_unit=ms');
const P = parameters(JSON.parse(readFileSync('shared/movement/parameters.json', 'utf8')));
const hours = (h.time as string[]).map((t, i) => ({
  hour: +t.slice(11, 13),
  weather: { tempC: h.temperature_2m[i] ?? undefined, feelsC: h.apparent_temperature[i] ?? undefined, precipMmH: h.precipitation[i] ?? undefined, windMps: h.wind_speed_10m[i] ?? undefined, gustMps: h.wind_gusts_10m[i] ?? undefined },
  rain2h: i >= 2 ? (h.precipitation[i - 1] ?? 0) + (h.precipitation[i - 2] ?? 0) : undefined,
}));
const normal = { about: 'The mean of each row\'s weather multiplier over the year\'s hours at each clock hour, darkness left out (server/src/movement/conditions.ts). Made by tools/movement/weather_normal.ts.', src: `Open-Meteo's historical weather API (CC BY 4.0), ${h.time[0].slice(0, 10)} to ${h.time.at(-1).slice(0, 10)}, at ${a.latitude}, ${a.longitude}`, ...normalFrom(P, hours) };
writeFileSync(`shared/movement/${CITY.id}/weather-normal.json`, JSON.stringify(normal, null, 1) + '\n');
console.log(CITY.id, hours.length, 'hours; walking commute by hour:', normal.walk.commute.join(' '));
