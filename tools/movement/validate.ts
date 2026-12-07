/** Checks files of people on foot and on wheels against the contract (docs/ACTIVE_TRAVEL_PLAN.md; shared/movement/validate.ts):
 *    npx tsx tools/movement/validate.ts shared/movement/melbourne/counts.json
 *    npx tsx tools/movement/validate.ts --kind reading reading.json
 *    npx tsx tools/movement/validate.ts --city sydney some/where/stations.json
 *  The kind comes from the file's name (counts, stations, movement, parameters) unless --kind gives it. Sites and stations are
 *  also placed inside the city's bounds when the city is known: from --city, or from a path under shared/movement/<id>/.
 *  Prints what is wrong, one line each, and exits 1 if anything is; a counts file over 1 MB, or a site whose daily means are far
 *  from the sum of its hours, is mentioned but not failed. */
import { existsSync, readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import type { Box } from '../../shared/city.ts';
import { KINDS, countsWarnings, kindOf, validate, type Kind } from '../../shared/movement/validate.ts';

const args = process.argv.slice(2), files: string[] = [];
let kind: Kind | null = null, city: string | null = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--kind') kind = args[++i] as Kind;
  else if (args[i] === '--city') city = args[++i];
  else files.push(args[i]);
}
if (!files.length || (kind && !KINDS.includes(kind))) { console.error(`usage: npx tsx tools/movement/validate.ts [--kind ${KINDS.join('|')}] [--city <id>] <file>…`); process.exit(2); }

const bounds = (id: string | null): Box | undefined => {
  if (!id) return undefined;
  const f = fileURLToPath(new URL(`../../shared/cities/${id}.json`, import.meta.url));
  if (!existsSync(f)) { console.error(`no city ${id} in shared/cities`); process.exit(2); }
  return (JSON.parse(readFileSync(f, 'utf8')) as { bounds: Box }).bounds;
};

let failed = false;
for (const file of files) {
  const k = kind ?? kindOf(file);
  if (!k) { console.error(`${file}: cannot tell its kind from its name; pass --kind ${KINDS.join('|')}`); failed = true; continue; }
  let x: unknown;
  try { x = JSON.parse(readFileSync(file, 'utf8')); } catch (e) { console.error(`${file}: ${(e as Error).message}`); failed = true; continue; }
  const problems = validate(k, x, bounds(city ?? file.match(/shared\/movement\/([a-z-]+)\//)?.[1] ?? null));
  if (problems.length) { failed = true; for (const p of problems) console.log(`${file}: ${p}`); }
  else console.log(`${file}: a good ${k} file`);
  // the plan keeps a city's counts under about 1 MB, committed as they are; past that is worth a word, not a failure
  if (k === 'counts' && statSync(file).size > 1e6) console.log(`${file}: ${(statSync(file).size / 1e6).toFixed(1)} MB, past the plan's budget of about 1 MB a city`);
  // a site's daily means far from the sum of its hours: worth a word, not a failure
  if (k === 'counts') for (const w of countsWarnings(x)) console.log(`${file}: warning: ${w}`);
}
process.exit(failed ? 1 : 0);
