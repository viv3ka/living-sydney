import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { CITY } from '../../../shared/city.ts';

/** Where this city's files are (docs/CITIES.md). Each city keeps its own, so two can be built and run on one machine. */
export const ROOT = fileURLToPath(new URL('../../../', import.meta.url));
/** Source records: registry/<id>/*.json, and the reports `npm run registry` writes beside them. */
export const REGISTRY = join(ROOT, 'registry', CITY.id);
/** Files served beside the page that no build makes: web/public/<id>/city/ is the baked city (tools/bake.sh,
 *  tools/get-city.sh), served at city/. */
export const PUBLIC = join(ROOT, 'web/public', CITY.id);
export const BAKED = join(PUBLIC, 'city');
/** The page built for this city (npm run build). */
export const DIST = join(ROOT, 'dist', CITY.id);
/** History: data/<id>, or DATA_DIR if set. A function, so a DATA_DIR from .env counts once loadEnv has run. */
export const dataDir = () => resolve(ROOT, process.env.DATA_DIR || join('data', CITY.id));
/** Route shapes from the timetable, which tools/bake.sh fetches and bakes into the city: always in data/<id>, whatever DATA_DIR
 *  says, and never read by the server. */
export const SHAPES = join(ROOT, 'data', CITY.id, 'transit-shapes.json');
/** Sea-temperature normals (tools/sea-normals.ts), for the sea-temp feed; a city without them has none. */
export const SEA_NORMALS = join(ROOT, 'shared/sea-normals', CITY.id + '.json');
