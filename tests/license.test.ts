// The data licence notice: the ODbL's credit, share-alike and offer of the derived data, and where each response points to it.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { licenseLink, licenseNotice } from '../server/src/core/license.ts';

const ODBL = 'https://opendatacommons.org/licenses/odbl/1-0/';
describe('the data licence notice', () => {
  it('offers the aircraft data under the ODbL when the server keeps to adsb.lol', () => {
    const n = licenseNotice('Living Sydney', 'adsb.lol', 48);
    for (const s of ['Contains information from adsb.lol', ODBL, 'offered under the same licence', 'api/history/block', 'past 48 hours']) expect(n).toContain(s);
    expect(n).not.toContain('adsb.fi');
  });
  it('offers nothing for reuse when the aircraft may be adsb.fi\'s', () => {
    for (const p of [undefined, '', 'adsb.fi']) { const n = licenseNotice('Living Sydney', p, 48); expect(n).toContain('not offered for reuse'); expect(n).not.toContain('offered under the same licence'); }
  });
  it('is named by every response with positions, at an address that resolves under a path', () => {
    for (const p of ['/api/snapshot', '/api/stream', '/api/near', '/api/history/block']) {
      const to = /^<(.+)>; rel="license"$/.exec(licenseLink(p)!)![1];
      expect(new URL(to, 'https://x.org/living/sydney' + p).pathname).toBe('/living/sydney/api/license');
    }
    expect(licenseLink('/api/health')).toBeUndefined();
  });
  it('is linked from each city\'s About credits, with the licence', () => {
    for (const c of ['sydney', 'melbourne']) {
      const links = JSON.parse(readFileSync(new URL(`../shared/cities/${c}.json`, import.meta.url), 'utf8')).credits.filter(Array.isArray).map((x: string[]) => x[1]);
      for (const u of ['https://adsb.lol/', ODBL, 'api/license']) expect(links).toContain(u);
    }
  });
});
