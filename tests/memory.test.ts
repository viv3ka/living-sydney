import { describe, expect, it } from 'vitest';
import v8 from 'node:v8';
import vm from 'node:vm';
import { Runner } from '../server/src/core/runtime.ts';
import { Store } from '../server/src/core/store.ts';
import { xmlAll, xmlText } from '../server/src/core/adapter.ts';

// A piece cut from a string (a regex match, a slice, a trim) can share the memory of the string it came from, which then
// cannot be freed while the piece lives. An event that stays listed for a week would keep the whole feed it was read from.
// What the store and the runner keep must own its strings. (After Living Boston's test of the same.)
v8.setFlagsFromString('--expose-gc');
const gc = vm.runInNewContext('gc') as () => void;
const POLLS = 5;
/** What is still held, in MB, after five downloads of 4 MB, each handed to `take` as the title and link cut from it. */
function held(take: (n: number, title: string, url: string) => void) {
  gc(); const before = process.memoryUsage().heapUsed;
  // in a function of its own, so nothing of a feed is still on the stack when memory is measured
  const poll = (n: number) => {
    const feed = `<rss><item><title>Reading group “number ${n}” at the library</title><link>https://example.org/events/${n}-0123456789abcdef</link></item><pad>${'x'.repeat(4e6)}</pad></rss>`;
    for (const { inner } of xmlAll(feed, 'item')) take(n, xmlText(inner, 'title')!, xmlText(inner, 'link')!);
  };
  for (let n = 0; n < POLLS; n++) poll(n);
  /y/.exec('y'); // the engine remembers the text of the last regex match: let that be something small
  gc(); gc(); return (process.memoryUsage().heapUsed - before) / 1e6;
}
const event = (n: number, title: string, url: string) => ({ id: 'lib:' + n, kind: 'community', source: 'lib', title, url, t: 1, severity: 0, basis: 'scheduled', props: {} }) as const;

describe('memory', () => {
  it('does not keep a feed\'s whole text alive for the sake of an event cut from it', () => {
    const s = new Store(); expect(held((n, title, url) => s.putEvent(event(n, title, url)))).toBeLessThan(4);
    expect(s.events.size).toBe(POLLS); expect(s.events.get('lib:3')!.title).toBe('Reading group “number 3” at the library');
  });
  for (const [speed, intervalMs] of [['fast', 60e3], ['slow', 6 * 3600e3]] as const) it(`nor for what a ${speed} source hands over, or what is kept of it for the next start`, () => {
    const kept: { s: Store; r: Runner }[] = [];
    expect(held((n, title, url) => {
      const s = new Store(), r = new Runner({ id: 'lib', intervalMs, poll: async () => {} }, s, null, {}); kept.push({ s, r });
      r.ctx.setEvents([event(n, title, url)]); r.ctx.env('headline', title);
      // a fast source's entities share its latest answer, but only until the next poll replaces them
      if (speed === 'slow') r.ctx.setEntities([{ id: 'v' + n, kind: 'venue', source: 'lib', lat: 0, lon: 0, t: 1, label: title, basis: 'observed', props: { url } }]);
    })).toBeLessThan(4);
    expect(kept[2].s.events.get('lib:2')!.title).toBe('Reading group “number 2” at the library');
  });
});
