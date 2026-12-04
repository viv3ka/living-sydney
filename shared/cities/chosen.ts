/**
 * The definition of the city this process runs: shared/cities/<id>.json, where <id> is the environment's CITY (default
 * sydney), read once at start. Import CITY from shared/city.ts rather than this module.
 *
 * The page is built for one city: web/vite.config.ts puts that city's definition in place of this module, so a built page
 * carries its own definition and no other. docs/CITIES.md describes the whole mechanism.
 */
import { readFileSync } from 'node:fs';

/** The city chosen when CITY is unset. tools/city.sh, tools/bake/geo.py and web/vite.config.ts say the same. */
export const DEFAULT_CITY = 'sydney';
export const CITY_ID = process.env.CITY || DEFAULT_CITY;
if (!/^[a-z][a-z0-9-]*$/.test(CITY_ID)) throw new Error(`CITY=${CITY_ID} is not a city id (lowercase letters, digits and hyphens)`);

let definition: unknown;
try { definition = JSON.parse(readFileSync(new URL(`./${CITY_ID}.json`, import.meta.url), 'utf8')); } catch (e) {
  throw new Error(`CITY=${CITY_ID}: shared/cities/${CITY_ID}.json cannot be read: ${(e as Error).message}`);
}
if ((definition as { id?: string }).id !== CITY_ID) throw new Error(`shared/cities/${CITY_ID}.json has id ${(definition as { id?: string }).id}, not ${CITY_ID}`);
export default definition;
