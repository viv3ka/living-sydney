import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import type { SourceRecord } from '../../../shared/model.ts';
import { belongsHere, isPlace, type Adapter } from './adapter.ts';
import { CITY } from '../../../shared/city.ts';
import { ROOT } from './paths.ts';

export { ROOT };

/** Every .ts under adapters/ that default-exports adapters is picked up. Files starting with _ are helpers.
 *  Adapters that belong elsewhere (`where`: another city, state or country) are left out unless `all` is set. */
export async function loadAdapters(only?: RegExp, { all = false } = {}): Promise<Adapter[]> {
  const dir = join(ROOT, 'server/src/adapters'), out: Adapter[] = [], seen = new Set<string>();
  for (const f of readdirSync(dir, { recursive: true }) as string[]) {
    if (!f.endsWith('.ts') || /(^|[\\/])_|\.test\.ts$/.test(f)) continue;
    try {
      const m = await import(pathToFileURL(join(dir, f)).href);
      for (const a of [m.default].flat().filter(Boolean) as Adapter[]) {
        if (seen.has(a.id)) { console.error(`duplicate adapter id ${a.id} in ${f}`); continue; }
        seen.add(a.id);
        for (const p of [a.where ?? []].flat()) if (!isPlace(p)) console.error(`adapter ${a.id}: where '${p}' is not a city id, state code or country code`);
        if ((only && !only.test(a.id)) || (!all && !belongsHere(a))) continue;
        out.push(a);
      }
    } catch (e) { console.error(`adapter ${f} failed to load:`, e); }
  }
  return out;
}

/** The records of a city's sources, registry/<id>/*.json: this city's by default. `registry/boston` keeps the records of the
 *  city the code came from. A city with no folder yet has no records. */
export function loadRegistry(city = CITY.id): SourceRecord[] {
  const dir = join(ROOT, 'registry', city), out: SourceRecord[] = [];
  if (!existsSync(dir)) return out;
  for (const f of readdirSync(dir).filter((x) => x.endsWith('.json') && !x.startsWith('_')).sort()) {
    try { out.push(...(JSON.parse(readFileSync(join(dir, f), 'utf8')) as SourceRecord[])); } catch (e) { console.error(`registry ${f}:`, e); }
  }
  return out;
}
