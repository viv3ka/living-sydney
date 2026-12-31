/** Delete everything a withdrawn source left in this city's history, for good. A separate step from withdrawing it
 *  (WITHDRAW_SOURCES, docs/DEPLOY.md), which only stops it being served. Stop the server first.
 *    node --import tsx server/src/purge.ts <source-id>          says what is there
 *    node --import tsx server/src/purge.ts <source-id> --yes    deletes it                                          */
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { CITY, DEFAULT_CITY } from '../../shared/city.ts';
import { Db } from './core/db.ts';
import { loadEnv } from './core/env.ts';
import { dataDir } from './core/paths.ts';
import { withdrawnSources } from './core/withdrawn.ts';

loadEnv();
const id = process.argv[2] ?? '', yes = process.argv.includes('--yes'), file = join(dataDir(), 'living.db');
const stop = (why: string): never => { console.error(why); process.exit(1); };
if (!/^[\w.-]+$/.test(id) || id.startsWith('-')) stop('usage: node --import tsx server/src/purge.ts <source-id> [--yes]');
if (!withdrawnSources().has(id)) stop(`${id} is not in WITHDRAW_SOURCES: withdraw it first, or the server goes on filling the history with it`);
if (!existsSync(file)) stop(`no history at ${file}`);
const db = new Db(file); db.claim(CITY.id, DEFAULT_CITY);
const n = db.purge(id, yes);
console.log(`${file}: ${yes ? 'deleted' : 'would delete'} ${n.vehicles} vehicle rows in ${n.frames} frames, ${n.events} events, ${n.env} readings, ${n.obs} sentences, ${n.kv} cached values of ${id}${yes ? '' : '\nnothing was changed: add --yes to delete them'}`);
db.close();
