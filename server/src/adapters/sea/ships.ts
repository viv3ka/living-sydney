import { defineAdapter } from '../../core/adapter.ts';
import { setting } from '../../../../shared/city.ts';
import { lookup, ships } from './_ships.ts';

/** Reference records for the ships the AIS feeds name: Wikidata finds a ship by its IMO number (or its MMSI and name), English
 *  Wikipedia and Wikimedia Commons add a summary and a photo. Small private boats are never looked up: the feeds keep their
 *  numbers back. Each ship is looked up once and kept for weeks, so once the ships in port are known this asks only about new
 *  arrivals. Requests are spaced to fit Wikimedia's limits (see `spacing`), so a full harbour takes a quarter of an hour. */
export default defineAdapter({
  id: 'wikidata-ships',
  intervalMs: 30e3,
  staleAfterMs: 30 * 60e3,
  async poll(ctx) {
    setting('ocean'); // a city that names no ocean has no ships to ask about
    ships.attach(ctx);
    const batch = ships.next(40); if (!batch.length) return;
    ships.record(batch, await lookup(ctx, batch));
  },
});
