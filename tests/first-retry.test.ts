import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { Runner } from '../server/src/core/runtime.ts';
import { Store } from '../server/src/core/store.ts';
import { HttpError } from '../server/src/core/adapter.ts';

// One dropped connection left a source blank for two minutes. It is asked again soon, once; a source that says no, or stays
// away, is still left alone for longer and longer. (After Living Boston's pull request 39.)
const down = () => new TypeError('fetch failed', { cause: Object.assign(new Error('x'), { code: 'ETIMEDOUT' }) });
describe('asking a source again', () => {
  beforeEach(() => { vi.useFakeTimers(); vi.spyOn(console, 'warn').mockImplementation(() => {}); });
  afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });
  /** The seconds at which a source is asked, when its nth poll fails with fail(n). */
  const run = async (fail: (n: number) => unknown, seconds: number) => {
    const at: number[] = [], t0 = Date.now(), r = new Runner({ id: 'x', intervalMs: 300e3, poll: async () => { at.push(Math.round((Date.now() - t0) / 1000)); const e = fail(at.length); if (e) throw e; } }, new Store(), null, {});
    r.start(); await vi.advanceTimersByTimeAsync(seconds * 1000); r.stop(); return { at, health: r.health };
  };
  it('comes back within seconds from one dropped connection, or one that timed out', async () => {
    for (const e of [down(), new DOMException('The operation was aborted due to timeout', 'TimeoutError'), new TypeError('terminated')]) {
      const { at, health } = await run((n) => n === 1 && e, 30); expect(at).toHaveLength(2); expect(at[1]).toBeGreaterThanOrEqual(12); expect(health.state).toBe('ok');
    }
  });
  it('does so once: a source that stays away is not pressed', async () => { expect((await run(down, 200)).at).toHaveLength(2); });
  it('gives a source that answered with an error the full wait, however the adapter words it', async () => {
    for (const e of [new HttpError(503, 'https://x.example/'), new Error('TomTom HTTP 429'), new TypeError('x is not iterable')]) expect((await run(() => e, 90)).at).toHaveLength(1);
  });
});
