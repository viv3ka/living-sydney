/**
 * The bird calendar of the city this process runs: shared/nature/calendar/<id>.json (tools/nature/calendar/build.py), or null
 * for a city without one. web/vite.config.ts puts the page's own city's calendar in place of this module.
 */
import { existsSync, readFileSync } from 'node:fs';
import { CITY_ID } from '../../cities/chosen.ts';

const file = new URL(`./${CITY_ID}.json`, import.meta.url);
export default (existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : null) as unknown;
